"""Post-activation startup and rollback tests using disposable installations."""
import sys
from unittest.mock import Mock

import pytest
from spikeling_gui.updates import activation, health, transaction as tx, worker
from test_update_activation import ready, merged, assert_data_preserved


@pytest.fixture
def activated(ready):
    root, binary, transaction, _ = merged(ready)
    activation.activate_executable(transaction)
    directory = transaction.lock_dir / worker.WORKER_DIR
    directory.mkdir()
    return root, binary, transaction, directory


def start_ack(monkeypatch, binary, transaction, directory):
    def launch(target, owner, token):
        assert target == binary and owner == transaction
        monkeypatch.setattr(sys, "frozen", True, raising=False)
        monkeypatch.setattr(sys, "executable", str(binary))
        context = health.startup_context([transaction.id, token], "v99")
        health.acknowledge_startup(context)
        return Mock(poll=Mock(return_value=None))
    monkeypatch.setattr(health, "_launch", launch)


def test_confirm_commits_and_preserves_backup(activated, monkeypatch):
    root, binary, transaction, directory = activated
    start_ack(monkeypatch, binary, transaction, directory)
    assert health.launch_and_confirm(transaction, timeout=1, stability=0) == 0
    assert transaction.read()["state"] == "COMMITTED"
    assert tx.inspect_transaction(root).state == "COMMITTED"
    assert binary.read_bytes() == b"replacement application"
    assert (transaction.lock_dir / activation.BACKUP).read_bytes() == b"previous application"
    assert_data_preserved(root)
    assert worker._read(directory / "startup-request.json") == worker._read(directory / "startup-confirmed.json")


@pytest.mark.parametrize("failure", ["launch", "exit", "early_after_ack"])
def test_failed_launch_or_early_exit_restores_original(activated, monkeypatch, failure):
    root, binary, transaction, directory = activated
    def launch(target, owner, token):
        if failure == "launch":
            raise OSError("cannot launch")
        if failure == "early_after_ack":
            worker._publish_authorisation(directory / "startup-confirmed.json",
                                          worker._read(directory / "startup-request.json"))
            return Mock(poll=Mock(side_effect=[None, 1, 1]))
        return Mock(poll=Mock(return_value=1))
    monkeypatch.setattr(health, "_launch", launch)
    assert health.launch_and_confirm(transaction, timeout=1, stability=0) == 1
    assert transaction.read()["state"] == "ROLLED_BACK"
    assert binary.read_bytes() == b"previous application"
    assert_data_preserved(root)


@pytest.mark.parametrize("wrong_marker", [False, True])
def test_live_unconfirmed_replacement_is_never_killed(activated, monkeypatch, wrong_marker):
    root, binary, transaction, directory = activated
    process = Mock(poll=Mock(return_value=None))
    def launch(*args):
        if wrong_marker:
            worker._publish_authorisation(directory / "startup-confirmed.json", {"id": "wrong"})
        return process
    monkeypatch.setattr(health, "_launch", launch)
    assert health.launch_and_confirm(transaction, timeout=0, stability=0) == 1
    assert transaction.read()["state"] == "RECOVERY_REQUIRED"
    assert binary.read_bytes() == b"replacement application"
    assert (transaction.lock_dir / activation.BACKUP).read_bytes() == b"previous application"
    process.terminate.assert_not_called()
    process.kill.assert_not_called()
    assert_data_preserved(root)


@pytest.mark.parametrize("invalid", ["version", "token", "source", "binary"])
def test_startup_rejects_mismatched_context(activated, monkeypatch, invalid):
    _, binary, transaction, directory = activated
    token = "a" * 32
    worker._publish_authorisation(directory / "startup-request.json", {
        "id": transaction.id, "token": token, "version": "v99",
        "binary": activation._metadata(transaction.read())["new"],
    })
    monkeypatch.setattr(sys, "frozen", invalid != "source", raising=False)
    monkeypatch.setattr(sys, "executable", str(binary))
    if invalid == "binary":
        binary.write_bytes(b"corrupt")
    with pytest.raises(tx.TransactionError):
        health.startup_context([transaction.id, "b" * 32 if invalid == "token" else token],
                               "v98" if invalid == "version" else "v99")
    assert not (directory / "startup-confirmed.json").exists()


def test_existing_launch_claim_cannot_trigger_rollback(activated, monkeypatch):
    _, binary, transaction, directory = activated
    worker._publish_authorisation(directory / "startup-request.json", {"existing": True})
    launch = Mock()
    monkeypatch.setattr(health, "_launch", launch)
    with pytest.raises(FileExistsError):
        health.launch_and_confirm(transaction)
    launch.assert_not_called()
    assert transaction.read()["state"] == "ACTIVATED"
    assert binary.read_bytes() == b"replacement application"


def test_corrupted_backup_retained_after_startup_failure(activated, monkeypatch):
    _, binary, transaction, _ = activated
    backup = transaction.lock_dir / activation.BACKUP
    backup.write_bytes(b"corrupt")
    monkeypatch.setattr(health, "_launch", Mock(side_effect=OSError("cannot launch")))
    assert health.launch_and_confirm(transaction) == 1
    assert transaction.read()["state"] == "RECOVERY_REQUIRED"
    assert binary.read_bytes() == b"replacement application"
    assert backup.read_bytes() == b"corrupt"


def test_launch_uses_internal_flag_and_reset_environment(activated, monkeypatch):
    _, binary, transaction, _ = activated
    popen = Mock()
    monkeypatch.setattr(health.subprocess, "Popen", popen)
    health._launch(binary, transaction, "a" * 32)
    assert popen.call_args.args[0] == [str(binary), health.STARTUP_FLAG, transaction.id, "a" * 32]
    assert popen.call_args.kwargs["env"]["PYINSTALLER_RESET_ENVIRONMENT"] == "1"
    assert popen.call_args.kwargs["cwd"] == str(transaction.install_dir)
