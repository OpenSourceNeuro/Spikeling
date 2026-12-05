"""Record-start approvals must survive acquisition, not be refreshed at save."""
from pathlib import Path
from unittest.mock import Mock

import pytest

from spikeling_gui.recording_publication import RecordingDestination, confirm_destination
from spikeling_gui.recording_metadata import RecordingMetadata, metadata_path, write_recording


@pytest.mark.parametrize("suffixes", [(".metadata.json",), ("_frames.csv", "_meta.json"), ("_meta.json",)])
def test_sidecar_only_requires_confirmation(tmp_path, suffixes):
    path = tmp_path / "capture.csv"
    sidecar = path.with_name(path.stem + suffixes[-1])
    sidecar.write_bytes(b"existing sidecar")
    deny = Mock(return_value=False)
    assert confirm_destination(path, suffixes, deny) is None
    deny.assert_called_once_with([sidecar.name])
    assert not path.exists()
    assert sidecar.read_bytes() == b"existing sidecar"


def test_all_outputs_listed_and_preserved(tmp_path):
    path = tmp_path / "capture.csv"
    suffixes = ("_frames.csv", "_meta.json")
    outputs = (path, *(path.with_name(path.stem + s) for s in suffixes))
    for output in outputs:
        output.write_bytes(b"original")
    yes = Mock(return_value=True)
    destination = confirm_destination(path, suffixes, yes)
    yes.assert_called_once_with([p.name for p in outputs])
    assert destination.outputs == outputs
    assert destination.verify() == destination.expected
    assert all(p.read_bytes() == b"original" for p in outputs)


def test_new_output_does_not_prompt(tmp_path):
    yes = Mock()
    destination = confirm_destination(tmp_path / "capture.csv", (".metadata.json",), yes)
    yes.assert_not_called()
    assert destination.expected == (None, None)


@pytest.mark.parametrize("operation", ["modify", "delete", "create_sidecar", "replace"])
def test_change_while_confirmation_open_is_refused(tmp_path, operation):
    path = tmp_path / "capture.csv"
    path.write_bytes(b"original")
    sidecar = metadata_path(path)
    def confirm(names):
        assert names == [path.name]
        if operation == "modify":
            path.write_bytes(b"modified recording")
        elif operation == "delete":
            path.unlink()
        elif operation == "create_sidecar":
            sidecar.write_bytes(b"other metadata")
        else:
            other = path.with_name("other.csv")
            other.write_bytes(b"replacement")
            other.replace(path)
        return True
    with pytest.raises(FileExistsError, match="changed since confirmation"):
        confirm_destination(path, (".metadata.json",), confirm)


def metadata():
    return RecordingMetadata("emulator", "CC", .1, "integration", "test")


@pytest.mark.parametrize("output", ["csv", "metadata"])
def test_file_created_during_acquisition_is_preserved(tmp_path, output):
    path = tmp_path / "capture.csv"
    destination = RecordingDestination.capture(path, (".metadata.json",))
    other = path if output == "csv" else metadata_path(path)
    other.write_bytes(b"unapproved recording")
    with pytest.raises(FileExistsError):
        write_recording(path, {"Time (ms)": [0]}, metadata(), destination=destination)
    assert other.read_bytes() == b"unapproved recording"
    assert not (metadata_path(path) if output == "csv" else path).exists()
    assert not list(tmp_path.glob(".spikeling-recording-*"))


def test_changed_approved_file_preserved_and_explicit_retry(tmp_path):
    path = tmp_path / "capture.csv"
    path.write_bytes(b"original")
    first = confirm_destination(path, (".metadata.json",), lambda _: True)
    path.write_bytes(b"changed by another process")
    with pytest.raises(FileExistsError):
        write_recording(path, {"Time (ms)": [0]}, metadata(), destination=first)
    assert path.read_bytes() == b"changed by another process"
    assert confirm_destination(path, (".metadata.json",), lambda _: False) is None
    retry = confirm_destination(path, (".metadata.json",), lambda _: True)
    write_recording(path, {"Time (ms)": [0]}, metadata(), destination=retry)
    assert path.read_text().startswith("Time (ms)")
    assert metadata_path(path).is_file()


def test_approval_is_bound_to_exact_file_set(tmp_path):
    path = tmp_path / "capture.csv"
    destination = RecordingDestination.capture(path, ("_meta.json",))
    with pytest.raises(ValueError, match="approved file set"):
        write_recording(path, {"Time (ms)": [0]}, metadata(), destination=destination)
    assert not path.exists()
    destination = RecordingDestination.capture(path, (".metadata.json",))
    different = tmp_path / "different.csv"
    with pytest.raises(ValueError, match="approved file set"):
        write_recording(different, {"Time (ms)": [0]}, metadata(), destination=destination)
    assert not different.exists()


def test_nonregular_sidecar_refused_before_prompt(tmp_path):
    path = tmp_path / "capture.csv"
    metadata_path(path).mkdir()
    confirm = Mock()
    with pytest.raises(OSError, match="Not a regular recording file"):
        confirm_destination(path, (".metadata.json",), confirm)
    confirm.assert_not_called()
    assert metadata_path(path).is_dir()
