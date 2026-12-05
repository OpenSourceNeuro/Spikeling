"""Updater transaction preparation only: never launch an executable."""
import hashlib
import json
import zipfile

import pytest
from spikeling_gui.updates import installer, transaction as tx


def verified(path, version="v99.0.0"):
    data = path.read_bytes()
    return tx.VerifiedArchive(path, hashlib.sha256(data).hexdigest(), len(data), version)


@pytest.fixture
def installation(tmp_path, monkeypatch):
    monkeypatch.setattr(installer, "is_frozen", lambda: True)
    monkeypatch.setattr(installer, "host_platform_key", lambda: "Windows")
    install = tmp_path / "install"
    install.mkdir()
    (install / "Spikeling.exe").write_bytes(b"old")
    recording = install / "Data/Recordings/a.csv"
    recording.parent.mkdir(parents=True)
    recording.write_bytes(b"private")
    archive = tmp_path / "release.zip"
    with zipfile.ZipFile(archive, "w") as bundle:
        bundle.writestr("release/Spikeling.exe", b"new")
        bundle.writestr("release/Data/Recordings/a.csv", b"distributed")
    return install, verified(archive)


def test_prepare_records_digest_and_preserves_installation(installation):
    install, archive = installation
    transaction, plan = installer.prepare_verified_update(archive, install)
    record = transaction.read()
    assert record["state"] == "STAGED"
    assert record["archive"]["sha256"] == archive.sha256
    assert record["archive"]["version"] == archive.version
    assert record["current_version"] == installer.__version__
    assert (transaction.lock_dir / record["snapshot"]).read_bytes() == archive.path.read_bytes()
    assert (plan.payload_dir / plan.executable_name).read_bytes() == b"new"
    assert record["plan"]["binary_sha256"] == hashlib.sha256(b"new").hexdigest()
    assert tx.inspect_transaction(install) == tx.RecoveryState("STAGED", transaction.id)
    assert (install / "Spikeling.exe").read_bytes() == b"old"
    assert (install / "Data/Recordings/a.csv").read_bytes() == b"private"


def test_second_attempt_blocked_and_owner_checked(installation):
    install, archive = installation
    first = tx.PreparationTransaction.begin(install, archive, "v1")
    with pytest.raises(tx.TransactionError):
        tx.PreparationTransaction.begin(install, archive, "v1")
    impostor = tx.PreparationTransaction(install, "0" * 32)
    with pytest.raises(tx.TransactionError):
        impostor.abandon_preparation()
    assert first.read()["state"] == "PREPARING"


def test_abandon_retains_journal_and_allows_next_attempt(installation):
    install, archive = installation
    first, _ = installer.prepare_verified_update(archive, install)
    history = first.abandon_preparation()
    assert json.loads((history / tx.JOURNAL_NAME).read_text())["state"] == "ABORTED"
    assert (history / "verified.zip").is_file()
    assert tx.inspect_transaction(install).state == "NONE"
    second = tx.PreparationTransaction.begin(install, archive, "v1")
    assert second.id != first.id
    with pytest.raises(tx.TransactionError):
        first.transition("FAILED")


@pytest.mark.parametrize("change", ["digest", "size"])
def test_archive_changed_after_download(installation, change):
    install, archive = installation
    data = archive.path.read_bytes()
    archive.path.write_bytes((b"X" + data[1:]) if change == "digest" else data + b"X")
    with pytest.raises(installer.InstallError):
        installer.prepare_verified_update(archive, install)
    assert tx.inspect_transaction(install).state == "FAILED"
    assert (install / "Spikeling.exe").read_bytes() == b"old"


def test_bad_zip_records_failed_state(installation):
    install, archive = installation
    archive.path.write_bytes(b"not a zip")
    with pytest.raises(installer.InstallError):
        installer.prepare_verified_update(verified(archive.path), install)
    assert tx.inspect_transaction(install).state == "FAILED"


@pytest.mark.parametrize("contents", [None, "not json", '{"schema": 99}'])
def test_unrecognised_recovery_state_preserved(installation, contents):
    install, archive = installation
    lock = install / tx.WORKSPACE / tx.LOCK_NAME
    lock.mkdir(parents=True)
    if contents is not None:
        (lock / tx.JOURNAL_NAME).write_text(contents)
    assert tx.inspect_transaction(install).state == "UNRECOGNISED"
    installer.cleanup_staging(install)
    assert lock.is_dir()
    with pytest.raises(tx.TransactionError):
        tx.PreparationTransaction.begin(install, archive, "v1")


def test_atomic_journal_failure_retains_previous_state(installation, monkeypatch):
    install, archive = installation
    first = tx.PreparationTransaction.begin(install, archive, "v1")
    def fail(*args):
        raise OSError("simulated journal replacement failure")
    monkeypatch.setattr(tx.os, "replace", fail)
    with pytest.raises(OSError):
        first.transition("FAILED", error="test")
    assert first.read()["state"] == "PREPARING"
    assert not list(first.lock_dir.glob(".journal-*"))


def test_illegal_transition_rejected(installation):
    install, archive = installation
    first, plan = installer.prepare_verified_update(archive, install)
    with pytest.raises(tx.TransactionError):
        first.transition("PREPARING")
    with pytest.raises(installer.InstallError):
        installer.launch_installer(plan)
    assert first.read()["state"] == "STAGED"


def test_exclusive_lock_across_processes(installation):
    import concurrent.futures
    import subprocess
    import sys
    from pathlib import Path

    install, archive = installation
    code = """
import sys
from pathlib import Path
from spikeling_gui.updates.transaction import PreparationTransaction, VerifiedArchive, TransactionError
try:
    PreparationTransaction.begin(Path(sys.argv[1]), VerifiedArchive(Path(sys.argv[2]), sys.argv[3], int(sys.argv[4]), 'v99.0.0'), 'v1')
except TransactionError:
    print('BLOCKED')
else:
    print('ACQUIRED')
"""
    args = [sys.executable, "-c", code, str(install), str(archive.path), archive.sha256, str(archive.size)]
    def run():
        return subprocess.run(args, cwd=Path(tx.__file__).resolve().parents[2],
                              capture_output=True, text=True, timeout=20, check=True).stdout.strip()
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        a, b = pool.submit(run), pool.submit(run)
        assert sorted((a.result(), b.result())) == ["ACQUIRED", "BLOCKED"]
    assert tx.inspect_transaction(install).state == "PREPARING"
