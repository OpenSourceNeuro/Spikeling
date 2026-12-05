"""Offline recovery regression; synthetic executables and actual OS locks."""
import hashlib
from pathlib import Path

import pytest
from spikeling_gui.updates import activation, instance, recovery, transaction as tx


@pytest.fixture
def activated(tmp_path):
    binary = tmp_path / "Spikeling.exe"
    binary.write_bytes(b"new")
    archive = tmp_path / "asset.zip"
    archive.write_bytes(b"archive")
    transaction = tx.PreparationTransaction.begin(
        tmp_path, tx.VerifiedArchive(archive, hashlib.sha256(b"archive").hexdigest(), 7, "v2"), "v1")
    transaction.transition("STAGED", plan={"executable_name": binary.name,
                                             "binary_sha256": hashlib.sha256(b"new").hexdigest()})
    transaction.transition("MERGING")
    transaction.transition("DATA_MERGED")
    backup = transaction.lock_dir / activation.BACKUP
    backup.write_bytes(b"old")
    transaction.transition("ACTIVATING", activation={"old": activation._regular_digest(backup),
                                                       "new": activation._regular_digest(binary)})
    transaction.transition("ACTIVATED")
    return tmp_path, binary, transaction


def test_archive_commit_retains_everything_and_allows_next(activated):
    root, binary, transaction = activated
    transaction.transition("COMMITTED")
    recording = root / "recording.csv"
    recording.write_bytes(b"experiment")
    stage = transaction.lock_dir.parent / "stage-test"
    stage.mkdir()
    history = recovery.archive_terminal(root, transaction.id)
    assert history.name == f"transaction-{transaction.id}"
    assert (history / activation.BACKUP).read_bytes() == b"old"
    assert (history / tx.JOURNAL_NAME).is_file()
    assert binary.read_bytes() == b"new" and recording.read_bytes() == b"experiment"
    assert stage.is_dir()
    assert (history.parent / instance.INSTANCE_NAME).is_file()
    assert (history.parent / instance.WORKER_LOCK_NAME).is_file()
    assert recovery.recovery_report(root).state == "NONE"
    archive = root / "asset.zip"
    another = tx.PreparationTransaction.begin(root, tx.VerifiedArchive(
        archive, hashlib.sha256(b"archive").hexdigest(), 7, "v3"), "v2")
    assert another.id != transaction.id


def test_restore_and_archive(activated):
    root, binary, transaction = activated
    recovery.restore_previous(root, transaction.id)
    assert binary.read_bytes() == b"old"
    assert transaction.read()["state"] == "ROLLED_BACK"
    assert recovery.archive_terminal(root, transaction.id).is_dir()


@pytest.mark.parametrize("lease", [instance.acquire_instance, instance.acquire_worker])
def test_busy_lease_vetoes_recovery(activated, lease):
    root, binary, transaction = activated
    with lease(root):
        with pytest.raises(instance.InstanceError):
            recovery.restore_previous(root, transaction.id)
    assert binary.read_bytes() == b"new"
    assert transaction.read()["state"] == "ACTIVATED"


@pytest.mark.parametrize("fault", ["target", "backup", "collision", "claim", "id"])
def test_archive_refuses_untrusted_state(activated, fault):
    root, binary, transaction = activated
    transaction.transition("COMMITTED")
    identifier = transaction.id
    if fault == "target":
        binary.write_bytes(b"unexpected")
    elif fault == "backup":
        (transaction.lock_dir / activation.BACKUP).write_bytes(b"corrupt")
    elif fault == "collision":
        (transaction.lock_dir.parent / f"transaction-{identifier}").mkdir()
    elif fault == "claim":
        (transaction.lock_dir / activation.CLAIM).mkdir()
    else:
        identifier = "0" * 32
    with pytest.raises(tx.TransactionError):
        recovery.archive_terminal(root, identifier)
    assert transaction.lock_dir.is_dir()


def test_nonterminal_and_corrupt_journal_retained(activated):
    root, _, transaction = activated
    with pytest.raises(tx.TransactionError):
        recovery.archive_terminal(root, transaction.id)
    journal = transaction.lock_dir / tx.JOURNAL_NAME
    journal.write_text("invalid json", encoding="utf-8")
    assert recovery.recovery_report(root).state == "UNRECOGNISED"
    with pytest.raises((ValueError, tx.TransactionError)):
        recovery.archive_terminal(root, transaction.id)
    assert journal.read_text() == "invalid json"


@pytest.mark.parametrize("claimed", [False, True])
def test_abandon_unclaimed_only(tmp_path, claimed):
    archive = tmp_path / "archive.zip"
    archive.write_bytes(b"a")
    transaction = tx.PreparationTransaction.begin(tmp_path, tx.VerifiedArchive(
        archive, hashlib.sha256(b"a").hexdigest(), 1, "v2"), "v1")
    if claimed:
        (transaction.lock_dir / "worker.claim").mkdir()
        with pytest.raises(tx.TransactionError):
            recovery.abandon_preparation(tmp_path, transaction.id)
        assert transaction.read()["state"] == "PREPARING"
    else:
        history = recovery.abandon_preparation(tmp_path, transaction.id)
        assert history.is_dir()
        assert tx.inspect_transaction(tmp_path).state == "NONE"


def test_worker_lease_precedes_request(monkeypatch, activated):
    from spikeling_gui.updates import worker
    root, _, transaction = activated
    def check(*args, **kwargs):
        with pytest.raises(instance.InstanceError):
            instance.acquire_worker(root)
        return 0
    monkeypatch.setattr(worker, "_run_worker", check)
    assert worker.run_worker(transaction, "unused") == 0
    with instance.acquire_worker(root):
        pass


def test_failed_archive_rename_retains_lock(activated, monkeypatch):
    root, binary, transaction = activated
    transaction.transition("COMMITTED")
    original = Path.rename
    def fail(source, destination):
        if source == transaction.lock_dir:
            raise PermissionError("simulated locked worker executable")
        return original(source, destination)
    monkeypatch.setattr(Path, "rename", fail)
    with pytest.raises(PermissionError):
        recovery.archive_terminal(root, transaction.id)
    assert transaction.read()["state"] == "COMMITTED"
    assert binary.read_bytes() == b"new"
    assert (transaction.lock_dir / activation.BACKUP).read_bytes() == b"old"


def test_worker_lease_prevents_terminal_archive(activated):
    root, _, transaction = activated
    transaction.transition("COMMITTED")
    with instance.acquire_worker(root):
        with pytest.raises(instance.InstanceError):
            recovery.archive_terminal(root, transaction.id)
    assert transaction.lock_dir.is_dir()
    assert recovery.archive_terminal(root, transaction.id).is_dir()
