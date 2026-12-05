"""Exercise the data-only merge in disposable installations; never launch a GUI."""
import hashlib
import json
import zipfile

import pytest
from spikeling_gui.updates import data_merge as merge, installer, transaction as tx


@pytest.fixture
def staged(tmp_path, monkeypatch):
    monkeypatch.setattr(installer, "is_frozen", lambda: True)
    monkeypatch.setattr(installer, "host_platform_key", lambda: "Windows")
    root = tmp_path / "install"
    root.mkdir()
    (root / "Spikeling.exe").write_bytes(b"old")
    for name in ("Data/Recordings/session.csv", "Data/Neurons/model.csv",
                 "Data/Stimuli/input.csv", "Data/Tutorials/lesson.csv",
                 "Neurons/legacy.csv"):
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(b"user")
    archive = tmp_path / "release.zip"
    with zipfile.ZipFile(archive, "w") as bundle:
        for name in ("Data/Recordings/session.csv", "Data/Neurons/model.csv",
                     "Data/Stimuli/input.csv", "Data/Tutorials/lesson.csv",
                     "Neurons/legacy.csv", "Data/Neurons/new.csv",
                     "Data/Stimuli/late.csv"):
            bundle.writestr("release/" + name, b"distributed")
        bundle.writestr("release/Data/Tutorials/empty/", b"")
        bundle.writestr("release/Spikeling.exe", b"new")
    contents = archive.read_bytes()
    transaction, plan = installer.prepare_verified_update(
        tx.VerifiedArchive(archive, hashlib.sha256(contents).hexdigest(), len(contents), "v99"), root)
    return root, transaction, plan


def events(transaction):
    return [json.loads(line) for line in (transaction.lock_dir / merge.MERGE_LOG).read_text().splitlines()]


def test_preparation_retains_complete_data(staged):
    root, transaction, plan = staged
    assert not plan.preserved
    assert (plan.payload_dir / "Data/Recordings/session.csv").read_bytes() == b"distributed"
    assert (root / "Data/Recordings/session.csv").read_bytes() == b"user"
    content = (transaction.lock_dir / merge.INVENTORY).read_bytes()
    assert transaction.read()["plan"]["data_inventory_sha256"] == hashlib.sha256(content).hexdigest()
    assert not (root / "Data/Neurons/new.csv").exists()


def test_add_only_merge_preserves_all_existing_data(staged):
    root, transaction, plan = staged
    before = {p.relative_to(root): p.read_bytes() for directory in (root / "Data", root / "Neurons")
              for p in directory.rglob("*") if p.is_file()}
    merge.merge_verified_data(transaction)
    for path, data in before.items():
        assert (root / path).read_bytes() == data
    assert (root / "Spikeling.exe").read_bytes() == b"old"
    assert (root / "Data/Neurons/new.csv").read_bytes() == b"distributed"
    assert (root / "Data/Tutorials/empty").is_dir()
    assert transaction.read()["state"] == "DATA_MERGED"
    assert tx.inspect_transaction(root).state == "DATA_MERGED"
    assert any(e["event"] == "excluded" and e["path"] == "Data/Recordings/session.csv" for e in events(transaction))
    assert any(e["event"] == "added" and e["path"] == "Data/Neurons/new.csv" for e in events(transaction))
    with pytest.raises(tx.TransactionError):
        transaction.abandon_preparation()
    with pytest.raises(tx.TransactionError):
        merge.merge_verified_data(transaction)


def test_recording_created_after_staging_preserved(staged):
    root, transaction, _ = staged
    path = root / "Data/Stimuli/late.csv"
    path.write_bytes(b"late user data")
    merge.merge_verified_data(transaction)
    assert path.read_bytes() == b"late user data"


def test_file_created_at_publication_is_not_overwritten(staged, monkeypatch):
    root, transaction, _ = staged
    original_link = merge.os.link
    def concurrent(source, target):
        if target.name == "new.csv":
            target.write_bytes(b"concurrent")
        return original_link(source, target)
    monkeypatch.setattr(merge.os, "link", concurrent)
    merge.merge_verified_data(transaction)
    assert (root / "Data/Neurons/new.csv").read_bytes() == b"concurrent"


@pytest.mark.parametrize("conflict", ["file_at_directory", "directory_at_file", "case_alias"])
def test_structural_conflict_before_writes(staged, conflict):
    root, transaction, _ = staged
    if conflict == "file_at_directory":
        (root / "Data/Tutorials/empty").write_bytes(b"user")
    elif conflict == "directory_at_file":
        (root / "Data/Stimuli/late.csv").mkdir()
    else:
        (root / "Data/Stimuli/LATE.csv").write_bytes(b"user")
    with pytest.raises(tx.TransactionError):
        merge.merge_verified_data(transaction)
    assert not (root / "Data/Neurons/new.csv").exists()
    assert transaction.read()["state"] == "STAGED"


def test_redirected_parent_rejected(staged, tmp_path):
    root, transaction, _ = staged
    outside = tmp_path / "outside"
    outside.mkdir()
    folder = root / "Data/Tutorials/empty"
    try:
        folder.symlink_to(outside, target_is_directory=True)
    except OSError:
        pytest.skip("Directory symlinks unavailable")
    with pytest.raises(tx.TransactionError):
        merge.merge_verified_data(transaction)
    assert not list(outside.iterdir())
    assert not (root / "Data/Neurons/new.csv").exists()


@pytest.mark.parametrize("tamper", ["contents", "extra_file", "missing_file", "inventory"])
def test_modified_staging_rejected(staged, tamper):
    root, transaction, plan = staged
    path = plan.payload_dir / "Data/Neurons/new.csv"
    if tamper == "contents":
        path.write_bytes(b"tampered")
    elif tamper == "extra_file":
        path.with_name("extra.csv").write_bytes(b"extra")
    elif tamper == "missing_file":
        path.unlink()
    else:
        (transaction.lock_dir / merge.INVENTORY).write_text("[]")
    with pytest.raises(tx.TransactionError):
        merge.merge_verified_data(transaction)
    assert not (root / "Data/Neurons/new.csv").exists()
    assert transaction.read()["state"] == "STAGED"


def test_publication_failure_keeps_previous_additions_and_recovery(staged, monkeypatch):
    root, transaction, _ = staged
    original = merge.os.link
    def fail(source, target):
        if target.name == "late.csv":
            raise OSError("simulated publication failure")
        return original(source, target)
    monkeypatch.setattr(merge.os, "link", fail)
    with pytest.raises(OSError):
        merge.merge_verified_data(transaction)
    assert (root / "Data/Neurons/new.csv").read_bytes() == b"distributed"
    assert not (root / "Data/Stimuli/late.csv").exists()
    assert (root / "Data/Recordings/session.csv").read_bytes() == b"user"
    assert transaction.read()["state"] == "MERGE_FAILED"
    assert any(e["event"] == "intent" and e["path"] == "Data/Stimuli/late.csv" for e in events(transaction))
    with pytest.raises(tx.TransactionError):
        transaction.abandon_preparation()


def test_journal_failure_after_publish_retains_file(staged, monkeypatch):
    root, transaction, _ = staged
    original = merge._event
    def fail(log, entry, event):
        if entry["path"] == "Data/Neurons/new.csv" and event == "added":
            raise OSError("simulated journal failure")
        return original(log, entry, event)
    monkeypatch.setattr(merge, "_event", fail)
    with pytest.raises(OSError):
        merge.merge_verified_data(transaction)
    assert (root / "Data/Neurons/new.csv").read_bytes() == b"distributed"
    assert transaction.read()["state"] == "MERGE_FAILED"
    assert any(e["event"] == "intent" and e["path"] == "Data/Neurons/new.csv" for e in events(transaction))


def test_staged_file_changed_during_copy_is_not_published(staged, monkeypatch):
    root, transaction, plan = staged
    original = merge._digest
    def change(path, output=None):
        if output is not None and path.name == "new.csv":
            path.write_bytes(b"modified")
        return original(path, output)
    monkeypatch.setattr(merge, "_digest", change)
    with pytest.raises(tx.TransactionError):
        merge.merge_verified_data(transaction)
    assert not (root / "Data/Neurons/new.csv").exists()
    assert transaction.read()["state"] == "MERGE_FAILED"
