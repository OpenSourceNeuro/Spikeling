"""Exercise executable replacement and rollback on synthetic files only."""
import hashlib
import json
import zipfile

import pytest
from spikeling_gui.updates import activation, data_merge, installer, transaction as tx


@pytest.fixture
def ready(tmp_path, monkeypatch):
    monkeypatch.setattr(installer, "is_frozen", lambda: True)
    monkeypatch.setattr(installer, "host_platform_key", lambda: "Windows")
    root = tmp_path / "install"
    root.mkdir()
    binary = root / "Spikeling.exe"
    binary.write_bytes(b"previous application")
    data = root / "Data/Recordings/session.csv"
    data.parent.mkdir(parents=True)
    data.write_bytes(b"experiment")
    archive = tmp_path / "release.zip"
    with zipfile.ZipFile(archive, "w") as bundle:
        bundle.writestr("Spikeling.exe", b"replacement application")
        bundle.writestr("Data/Recordings/session.csv", b"distributed")
        bundle.writestr("Data/Neurons/new.csv", b"new data")
    contents = archive.read_bytes()
    transaction, plan = installer.prepare_verified_update(
        tx.VerifiedArchive(archive, hashlib.sha256(contents).hexdigest(), len(contents), "v99"), root)
    return root, binary, transaction, plan


def merged(ready):
    root, binary, transaction, plan = ready
    data_merge.merge_verified_data(transaction)
    return root, binary, transaction, plan


def assert_data_preserved(root):
    assert (root / "Data/Recordings/session.csv").read_bytes() == b"experiment"
    assert (root / "Data/Neurons/new.csv").read_bytes() == b"new data"


def test_requires_completed_merge(ready):
    _, binary, transaction, _ = ready
    with pytest.raises(tx.TransactionError):
        activation.activate_executable(transaction)
    assert binary.read_bytes() == b"previous application"
    assert transaction.read()["state"] == "STAGED"


def test_activate_and_explicit_rollback(ready):
    root, binary, transaction, _ = merged(ready)
    activation.activate_executable(transaction)
    assert binary.read_bytes() == b"replacement application"
    backup = transaction.lock_dir / activation.BACKUP
    assert backup.read_bytes() == b"previous application"
    assert transaction.read()["state"] == "ACTIVATED"
    assert tx.inspect_transaction(root).state == "ACTIVATED"
    assert_data_preserved(root)
    activation.rollback_executable(transaction)
    assert binary.read_bytes() == b"previous application"
    assert backup.read_bytes() == b"previous application"
    assert transaction.read()["state"] == "ROLLED_BACK"
    assert_data_preserved(root)
    events = [json.loads(line)["event"] for line in (transaction.lock_dir / activation.LOG).read_text().splitlines()]
    assert events == ["prepared", "activated", "rolled_back"]
    with pytest.raises(tx.TransactionError):
        transaction.abandon_preparation()


def test_staged_executable_tampering(ready):
    _, binary, transaction, plan = merged(ready)
    (plan.payload_dir / binary.name).write_bytes(b"tampered")
    with pytest.raises(tx.TransactionError):
        activation.activate_executable(transaction)
    assert binary.read_bytes() == b"previous application"
    assert transaction.read()["state"] == "DATA_MERGED"
    assert not (transaction.lock_dir / activation.BACKUP).exists()


def test_backup_copy_failure_keeps_original(ready, monkeypatch):
    _, binary, transaction, _ = merged(ready)
    original = activation._copy_verified
    def fail(source, destination, expected):
        if destination.name == activation.BACKUP:
            destination.write_bytes(b"incomplete")
            raise OSError("disk full")
        return original(source, destination, expected)
    monkeypatch.setattr(activation, "_copy_verified", fail)
    with pytest.raises(OSError):
        activation.activate_executable(transaction)
    assert binary.read_bytes() == b"previous application"
    assert transaction.read()["state"] == "DATA_MERGED"
    assert (transaction.lock_dir / activation.BACKUP).read_bytes() == b"incomplete"


def test_replace_failure_rolls_back_without_overwrite(ready, monkeypatch):
    root, binary, transaction, _ = merged(ready)
    original = activation.os.replace
    def fail(source, target):
        if target == binary:
            raise PermissionError("locked executable")
        return original(source, target)
    monkeypatch.setattr(activation.os, "replace", fail)
    with pytest.raises(PermissionError):
        activation.activate_executable(transaction)
    assert binary.read_bytes() == b"previous application"
    assert transaction.read()["state"] == "ROLLED_BACK"
    assert_data_preserved(root)


def test_post_swap_journal_failure_restores_old_binary(ready, monkeypatch):
    root, binary, transaction, _ = merged(ready)
    original = tx.PreparationTransaction.transition
    def fail(self, state, **fields):
        if state == "ACTIVATED":
            raise OSError("journal failure")
        return original(self, state, **fields)
    monkeypatch.setattr(tx.PreparationTransaction, "transition", fail)
    with pytest.raises(OSError):
        activation.activate_executable(transaction)
    assert binary.read_bytes() == b"previous application"
    assert transaction.read()["state"] == "ROLLED_BACK"
    assert_data_preserved(root)


def test_corrupt_backup_refuses_rollback(ready):
    _, binary, transaction, _ = merged(ready)
    activation.activate_executable(transaction)
    (transaction.lock_dir / activation.BACKUP).write_bytes(b"corrupt")
    with pytest.raises(tx.TransactionError):
        activation.rollback_executable(transaction)
    assert binary.read_bytes() == b"replacement application"
    assert transaction.read()["state"] == "RECOVERY_REQUIRED"


def test_unknown_executable_refuses_rollback(ready):
    _, binary, transaction, _ = merged(ready)
    activation.activate_executable(transaction)
    binary.write_bytes(b"unrecognised application")
    with pytest.raises(tx.TransactionError):
        activation.rollback_executable(transaction)
    assert binary.read_bytes() == b"unrecognised application"
    assert transaction.read()["state"] == "RECOVERY_REQUIRED"
    assert (transaction.lock_dir / activation.BACKUP).read_bytes() == b"previous application"


def test_missing_active_executable_restored(ready):
    _, binary, transaction, _ = merged(ready)
    activation.activate_executable(transaction)
    binary.unlink()
    activation.rollback_executable(transaction)
    assert binary.read_bytes() == b"previous application"
    assert transaction.read()["state"] == "ROLLED_BACK"


def test_worker_claim_is_not_stolen(ready):
    _, binary, transaction, _ = merged(ready)
    claim = transaction.lock_dir / activation.CLAIM
    claim.mkdir()
    with pytest.raises(tx.TransactionError):
        activation.activate_executable(transaction)
    assert claim.is_dir()
    assert binary.read_bytes() == b"previous application"


def test_rollback_retry_after_replace_failure(ready, monkeypatch):
    _, binary, transaction, _ = merged(ready)
    activation.activate_executable(transaction)
    original = activation.os.replace
    def fail(source, target):
        if target == binary:
            raise PermissionError("locked executable")
        return original(source, target)
    with monkeypatch.context() as context:
        context.setattr(activation.os, "replace", fail)
        with pytest.raises(PermissionError):
            activation.rollback_executable(transaction)
    assert transaction.read()["state"] == "RECOVERY_REQUIRED"
    assert binary.read_bytes() == b"replacement application"
    activation.rollback_executable(transaction)
    assert transaction.read()["state"] == "ROLLED_BACK"
    assert binary.read_bytes() == b"previous application"
