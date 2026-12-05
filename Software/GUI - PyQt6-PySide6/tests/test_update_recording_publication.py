"""Fault injection against the shared synchronous recording publisher."""
import hashlib
import json
from pathlib import Path

import pytest

from spikeling_gui import recording_publication as pub
from spikeling_gui.recording_metadata import RecordingMetadata, metadata_path, write_recording


def plan(root, stage, existing):
    files = tuple((stage / f"staged-{i}", root / f"output-{i}") for i in range(len(existing)))
    for i, (src, dst) in enumerate(files):
        src.write_bytes(f"new-{i}".encode())
        if existing[i]:
            dst.write_bytes(f"old-{i}".encode())
    return files


@pytest.mark.parametrize("existing", [(False, False), (True, True), (True, False, True)])
def test_publish_success(tmp_path, existing):
    with pub.recording_stage(tmp_path) as stage:
        files = plan(tmp_path, stage, existing)
        pub.publish_recording(stage, files)
    assert not stage.exists()
    assert [dst.read_bytes() for _, dst in files] == [f"new-{i}".encode() for i in range(len(files))]


@pytest.mark.parametrize("existing", [(False, False), (True, True), (True, False, True), (False, True, False)])
def test_final_publication_failure(tmp_path, monkeypatch, existing):
    replace, new = pub.os.replace, pub._publish_new
    def fail_last(src, dst, operation):
        if src.name == f"staged-{len(existing)-1}":
            raise OSError("final publication failure")
        return operation(src, dst)
    monkeypatch.setattr(pub.os, "replace", lambda s, d: fail_last(s, d, replace))
    monkeypatch.setattr(pub, "_publish_new", lambda s, d: fail_last(s, d, new))
    with pytest.raises(pub.PublicationRolledBack):
        with pub.recording_stage(tmp_path) as stage:
            files = plan(tmp_path, stage, existing)
            pub.publish_recording(stage, files)
    assert not stage.exists()
    for i, (_, dst) in enumerate(files):
        if existing[i]:
            assert dst.read_bytes() == f"old-{i}".encode()
        else:
            assert not dst.exists()


def test_failed_rollback_retains_backups_and_manifest(tmp_path, monkeypatch):
    replace = pub.os.replace
    def fail(src, dst):
        if src.name in ("staged-2", "restore-1"):
            raise OSError("injected failure")
        return replace(src, dst)
    monkeypatch.setattr(pub.os, "replace", fail)
    with pytest.raises(pub.PublicationRecoveryRequired, match="Recovery files are in") as exc:
        with pub.recording_stage(tmp_path) as stage:
            files = plan(tmp_path, stage, (True, True, True))
            pub.publish_recording(stage, files)
    assert str(stage) in str(exc.value)
    assert [ (stage / "previous" / str(i)).read_bytes() for i in range(3)] == [b"old-0", b"old-1", b"old-2"]
    assert json.loads((stage / "publication.json").read_text())["files"][1]["destination"] == "output-1"
    assert files[0][1].read_bytes() == b"old-0"  # Continue rollback after one failure.
    assert files[1][1].read_bytes() == b"new-1"


def test_destination_change_since_confirmation(tmp_path):
    with pytest.raises(FileExistsError):
        with pub.recording_stage(tmp_path) as stage:
            files = plan(tmp_path, stage, (True, False))
            expected = pub.target_identities(dst for _, dst in files)
            files[1][1].write_bytes(b"external capture")
            pub.publish_recording(stage, files, expected=expected)
    assert files[0][1].read_bytes() == b"old-0"
    assert files[1][1].read_bytes() == b"external capture"


def test_new_destination_created_at_publication_not_overwritten(tmp_path, monkeypatch):
    new = pub._publish_new
    def concurrent(src, dst):
        if src.name == "staged-1":
            dst.write_bytes(b"external capture")
        return new(src, dst)
    monkeypatch.setattr(pub, "_publish_new", concurrent)
    with pytest.raises(pub.PublicationRolledBack) as exc:
        with pub.recording_stage(tmp_path) as stage:
            files = plan(tmp_path, stage, (False, False))
            pub.publish_recording(stage, files)
    assert not files[0][1].exists()
    assert files[1][1].read_bytes() == b"external capture"
    assert exc.value.restored_identities == (None, None)


def test_external_change_during_rollback_preserved(tmp_path, monkeypatch):
    replace = pub.os.replace
    def concurrent(src, dst):
        if src.name == "staged-1":
            files[0][1].write_bytes(b"external capture")
            raise OSError("failure")
        return replace(src, dst)
    monkeypatch.setattr(pub.os, "replace", concurrent)
    with pytest.raises(pub.PublicationRecoveryRequired):
        with pub.recording_stage(tmp_path) as stage:
            files = plan(tmp_path, stage, (True, True))
            pub.publish_recording(stage, files)
    assert files[0][1].read_bytes() == b"external capture"
    assert (stage / "previous/0").read_bytes() == b"old-0"


def test_backup_failure_precedes_mutation(tmp_path, monkeypatch):
    def fail(*args):
        raise OSError("backup failed")
    monkeypatch.setattr(pub.shutil, "copy2", fail)
    with pytest.raises(OSError, match="backup failed"):
        with pub.recording_stage(tmp_path) as stage:
            files = plan(tmp_path, stage, (True, True))
            pub.publish_recording(stage, files)
    assert [dst.read_bytes() for _, dst in files] == [b"old-0", b"old-1"]
    assert not stage.exists()


def test_actual_csv_metadata_success(tmp_path):
    path = tmp_path / "test.csv"
    metadata = RecordingMetadata("emulator", "CC", .1, "integration", "test")
    write_recording(path, {"Time (ms)": [0, .1], "Vm": [-60, -59]}, metadata)
    document = json.loads(metadata_path(path).read_text())
    assert document["csv_sha256"] == hashlib.sha256(path.read_bytes()).hexdigest()
    assert document["sample_count"] == 2


@pytest.mark.parametrize("existing", [False, True])
def test_actual_csv_metadata_failure(tmp_path, monkeypatch, existing):
    path = tmp_path / "test.csv"
    sidecar = metadata_path(path)
    if existing:
        path.write_bytes(b"old csv")
        sidecar.write_bytes(b"old json")
    replace, new = pub.os.replace, pub._publish_new
    def fail(src, dst, operation):
        if dst == sidecar:
            raise OSError("metadata publication failed")
        return operation(src, dst)
    monkeypatch.setattr(pub.os, "replace", lambda s, d: fail(s, d, replace))
    monkeypatch.setattr(pub, "_publish_new", lambda s, d: fail(s, d, new))
    metadata = RecordingMetadata("board", "CC", .1, "integration", "test")
    with pytest.raises(pub.PublicationRolledBack):
        write_recording(path, {"Time (ms)": [0, .1]}, metadata)
    if existing:
        assert path.read_bytes() == b"old csv"
        assert sidecar.read_bytes() == b"old json"
    else:
        assert not path.exists()
        assert not sidecar.exists()


def test_destination_changed_during_serialization(tmp_path, monkeypatch):
    path = tmp_path / "test.csv"
    sidecar = metadata_path(path)
    metadata = RecordingMetadata("emulator", "CC", .1, "integration", "test")
    original = metadata.document
    def concurrent(*args):
        sidecar.write_bytes(b"external metadata")
        return original(*args)
    monkeypatch.setattr(metadata, "document", concurrent)
    with pytest.raises(FileExistsError):
        write_recording(path, {"Time (ms)": [0, .1]}, metadata)
    assert not path.exists()
    assert sidecar.read_bytes() == b"external metadata"


def test_nonregular_destination_refused(tmp_path):
    path = tmp_path / "test.csv"
    path.mkdir()
    with pytest.raises(OSError, match="Not a regular recording file"):
        write_recording(path, {"Time (ms)": [0]},
                        RecordingMetadata("board", "CC", .1, "integration", "test"))
    assert path.is_dir()
    assert not metadata_path(path).exists()
