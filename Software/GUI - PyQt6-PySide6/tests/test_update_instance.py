"""Installation lease and transaction handover tests; no GUI or real binaries."""
import hashlib
from contextlib import contextmanager
from pathlib import Path
import subprocess
import sys
from unittest.mock import Mock

import pytest
from spikeling_gui.updates import activation, health, instance, transaction as tx, worker


@pytest.fixture
def staged(tmp_path):
    root = tmp_path / "install"
    root.mkdir()
    binary = root / "Spikeling.exe"
    binary.write_bytes(b"old")
    archive = tmp_path / "release.zip"
    archive.write_bytes(b"archive")
    transaction = tx.PreparationTransaction.begin(
        root, tx.VerifiedArchive(archive, hashlib.sha256(b"archive").hexdigest(), 7, "v2"), "v1")
    transaction.transition("STAGED", plan={"executable_name": binary.name,
                                          "binary_sha256": hashlib.sha256(b"new").hexdigest()})
    return root, binary, transaction


def set_state(transaction, state, **fields):
    # Synthetic recovery fixtures, not a bypass of production transitions.
    record = transaction.read()
    record.update(state=state, **fields)
    tx._write_journal(transaction.lock_dir, record)


def test_exclusive_lease_and_persistent_sentinel(tmp_path):
    with instance.acquire_gui(tmp_path):
        with pytest.raises(instance.InstanceError):
            instance.acquire_gui(tmp_path)
        with pytest.raises(instance.InstanceError):
            instance.acquire_instance(tmp_path)
    sentinel = tmp_path / tx.WORKSPACE / instance.INSTANCE_NAME
    before = sentinel.stat()
    with instance.acquire_gui(tmp_path):
        assert sentinel.is_file()
    assert sentinel.stat().st_ino == before.st_ino


def test_independent_installations(tmp_path):
    a, b = tmp_path / "a", tmp_path / "b"
    a.mkdir()
    b.mkdir()
    with instance.acquire_gui(a), instance.acquire_gui(b):
        pass


def test_process_death_releases_lock(tmp_path):
    root = Path(instance.__file__).resolve().parents[2]
    code = ("import sys,time;sys.path.insert(0,sys.argv[1]);"
            "from spikeling_gui.updates.instance import acquire_gui;"
            "lease=acquire_gui(sys.argv[2]);print('ready',flush=True);time.sleep(60)")
    process = subprocess.Popen([sys.executable, "-c", code, str(root), str(tmp_path)],
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    try:
        # Poll for the sentinel rather than block indefinitely on pipe readline.
        import time
        deadline = time.monotonic() + 10
        sentinel = tmp_path / tx.WORKSPACE / instance.INSTANCE_NAME
        while time.monotonic() < deadline:
            if process.poll() is not None:
                pytest.fail(process.communicate()[1])
            if sentinel.exists():
                try:
                    lease = instance.acquire_instance(tmp_path)
                except instance.InstanceError:
                    break
                else:
                    lease.close()
            time.sleep(0.02)
        else:
            pytest.fail("Child did not acquire the instance lock")
        with pytest.raises(instance.InstanceError):
            instance.acquire_gui(tmp_path)
        process.kill()
        process.wait(timeout=10)
        with instance.acquire_gui(tmp_path):
            assert sentinel.exists()
    finally:
        if process.poll() is None:
            process.kill()
        process.communicate(timeout=10)


@pytest.mark.parametrize("state", ["PREPARING", "STAGED", "FAILED", "COMMITTED", "ROLLED_BACK", "ABORTED"])
def test_non_mutating_or_terminal_recovery_allows_normal_gui(staged, state):
    root, _, transaction = staged
    set_state(transaction, state)
    with instance.acquire_gui(root):
        pass


@pytest.mark.parametrize("state", ["MERGING", "DATA_MERGED", "MERGE_FAILED", "ACTIVATING",
                                    "ACTIVATED", "ROLLING_BACK", "RECOVERY_REQUIRED"])
def test_unresolved_mutation_blocks_ordinary_gui(staged, state):
    root, _, transaction = staged
    set_state(transaction, state)
    with pytest.raises(instance.InstanceError):
        instance.acquire_gui(root)
    # Rejection releases the OS lease; recovery worker can still own it.
    with instance.acquire_instance(root):
        pass


def test_worker_claim_blocks_handover_gap(staged):
    root, _, transaction = staged
    (transaction.lock_dir / worker.WORKER_DIR).mkdir()
    with pytest.raises(instance.InstanceError):
        instance.acquire_gui(root)
    with instance.acquire_instance(root):
        pass


def test_corrupt_journal_fails_closed(staged):
    root, _, transaction = staged
    (transaction.lock_dir / tx.JOURNAL_NAME).write_text("invalid")
    with pytest.raises(instance.InstanceError):
        instance.acquire_gui(root)
    assert (transaction.lock_dir / tx.JOURNAL_NAME).read_text() == "invalid"


def test_redirected_sentinel_rejected(tmp_path):
    root = tx._workspace(tmp_path, create=True)
    target = tmp_path / "unrelated"
    target.write_bytes(b"untouched")
    try:
        (root / instance.INSTANCE_NAME).symlink_to(target)
    except OSError:
        pytest.skip("Symbolic link creation is not permitted")
    with pytest.raises(instance.InstanceError):
        instance.acquire_gui(tmp_path)
    assert target.read_bytes() == b"untouched"


def startup_fixture(staged):
    root, binary, transaction = staged
    old = activation._regular_digest(binary)
    binary.write_bytes(b"new")
    new = activation._regular_digest(binary)
    set_state(transaction, "ACTIVATED", activation={"old": old, "new": new})
    directory = transaction.lock_dir / worker.WORKER_DIR
    directory.mkdir()
    return root, binary, transaction, directory, new


def test_authenticated_replacement_takes_lease(staged):
    root, _, transaction, directory, new = startup_fixture(staged)
    token = "a" * 32
    worker._write_once(directory / "startup-request.json", {
        "id": transaction.id, "token": token, "version": "v2", "binary": new})
    with pytest.raises(tx.TransactionError):
        instance.acquire_gui(root, (transaction, "b" * 32, "v2"))
    with instance.acquire_gui(root, (transaction, token, "v2")):
        with pytest.raises(instance.InstanceError):
            instance.acquire_instance(root)
        with pytest.raises(instance.InstanceError):
            instance.acquire_gui(root)
    set_state(transaction, "COMMITTED")
    with instance.acquire_gui(root):
        pass


def test_worker_cannot_mutate_under_competing_lease(staged, monkeypatch):
    root, binary, transaction = staged
    directory = transaction.lock_dir / worker.WORKER_DIR
    directory.mkdir()
    token = "a" * 32
    expected = activation._regular_digest(binary)
    activation._copy_verified(binary, directory / binary.name, expected)
    worker._write_once(directory / "request.json", {
        "id": transaction.id, "owner_pid": transaction.read()["owner_pid"],
        "token": token, "worker_digest": expected})
    worker._write_once(directory / "authorised.json", {"id": transaction.id, "token": token})
    @contextmanager
    def exited(pid):
        yield lambda timeout: True
    monkeypatch.setattr(worker, "_owner_waiter", exited)
    merge = Mock()
    monkeypatch.setattr(worker.data_merge, "merge_verified_data", merge)
    with instance.acquire_instance(root):
        assert worker.run_worker(transaction, token, confirm_startup=False) == 1
    merge.assert_not_called()
    assert binary.read_bytes() == b"old"
    assert transaction.read()["state"] == "STAGED"


def test_health_never_rolls_back_under_live_lease(staged, monkeypatch):
    root, binary, transaction, _, _ = startup_fixture(staged)
    monkeypatch.setattr(health, "_launch", Mock(side_effect=OSError("failed launch")))
    rollback = Mock()
    monkeypatch.setattr(activation, "rollback_executable", rollback)
    with instance.acquire_instance(root):
        assert health.launch_and_confirm(transaction) == 1
    rollback.assert_not_called()
    assert binary.read_bytes() == b"new"
    assert transaction.read()["state"] == "RECOVERY_REQUIRED"


def test_worker_holds_lease_only_for_mutations(staged, monkeypatch):
    root, binary, transaction = staged
    directory = transaction.lock_dir / worker.WORKER_DIR
    directory.mkdir()
    token = "a" * 32
    expected = activation._regular_digest(binary)
    activation._copy_verified(binary, directory / binary.name, expected)
    worker._write_once(directory / "request.json", {
        "id": transaction.id, "owner_pid": transaction.read()["owner_pid"],
        "token": token, "worker_digest": expected})
    worker._write_once(directory / "authorised.json", {"id": transaction.id, "token": token})
    @contextmanager
    def exited(pid):
        yield lambda timeout: True
    monkeypatch.setattr(worker, "_owner_waiter", exited)
    calls = []
    def merge(owner):
        with pytest.raises(instance.InstanceError):
            instance.acquire_instance(root)
        calls.append("merge")
    def activate(owner):
        with pytest.raises(instance.InstanceError):
            instance.acquire_instance(root)
        calls.append("activate")
    def relaunch(owner):
        with instance.acquire_instance(root):
            calls.append("relaunch")
        return 0
    monkeypatch.setattr(worker.data_merge, "merge_verified_data", merge)
    monkeypatch.setattr(activation, "activate_executable", activate)
    monkeypatch.setattr(health, "launch_and_confirm", relaunch)
    assert worker.run_worker(transaction, token) == 0
    assert calls == ["merge", "activate", "relaunch"]


def test_rollback_holds_lease_and_restores_old_binary(staged, monkeypatch):
    root, binary, transaction, _, _ = startup_fixture(staged)
    (transaction.lock_dir / activation.BACKUP).write_bytes(b"old")
    monkeypatch.setattr(health, "_launch", Mock(side_effect=OSError("failed launch")))
    actual_rollback = activation.rollback_executable
    def rollback(owner):
        with pytest.raises(instance.InstanceError):
            instance.acquire_instance(root)
        actual_rollback(owner)
    monkeypatch.setattr(activation, "rollback_executable", rollback)
    assert health.launch_and_confirm(transaction) == 1
    assert transaction.read()["state"] == "ROLLED_BACK"
    assert binary.read_bytes() == b"old"
    with instance.acquire_gui(root):
        pass
