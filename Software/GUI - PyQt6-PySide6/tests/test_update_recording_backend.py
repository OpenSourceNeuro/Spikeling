"""Exercise production recording stop functions with isolated UI doubles and real files."""
import json
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from spikeling_gui.features.imaging import scope as imaging
from spikeling_gui.features.emulator import scope as emulator
from spikeling_gui.recording_publication import RecordingDestination
from spikeling_gui.recording_metadata import RecordingMetadata, metadata_path, stream_digest


@pytest.fixture
def image_capture(tmp_path, monkeypatch):
    graph = SimpleNamespace(
        record_flag=True, _save_pending=False, _rec_meta={}, parent=Mock(),
        _recording_path=tmp_path / "imaging.csv",
        _samples=[tuple(range(len(imaging.SAMPLE_COLUMNS)))],
        _frames=[tuple(range(len(imaging.FRAME_COLUMNS)))],
        ui=Mock(), _set_record_status=Mock(), _update_record_button=Mock(),
        _drain_hardware=Mock(),
    )
    graph._recording_destination = RecordingDestination.capture(graph._recording_path, imaging.SIDECAR_SUFFIXES)
    graph._export_csv = lambda: imaging.ImagingGraph._export_csv(graph)
    monkeypatch.setattr(imaging, "themed_message_box", Mock())
    monkeypatch.setattr(imaging, "tr", lambda text, **kw: text.format(**kw))
    return graph


@pytest.fixture
def emulator_capture(tmp_path, monkeypatch):
    window = SimpleNamespace(
        recordflag=True, _emulator_save_pending=False, ui=Mock(),
        EmulatorData=[[]] + [[float(i)] for i in range(8)],
        Emulator_RecordingPath=tmp_path / "emulator.csv",
        _emulator_recording_vc=False,
        _emulator_recording_channels=[[0.0] for _ in range(6)],
        _emulator_recording_metadata=RecordingMetadata(
            "emulator", "CC", 0.1, "emulator_integration_step", "test"),
    )
    window._emulator_recording_destination = RecordingDestination.capture(window.Emulator_RecordingPath, (".metadata.json",))
    monkeypatch.setattr(emulator, "style_recording_button", Mock())
    monkeypatch.setattr(emulator, "show_popup", Mock())
    monkeypatch.setattr(emulator, "RefreshRecordingText", Mock())
    # Scheduled protocol encoding is outside this save-state test.
    monkeypatch.setattr(emulator, "save_step_channels", Mock())
    return window


def test_imaging_success_real_export(image_capture):
    g = image_capture
    assert imaging.ImagingGraph.stop_recording(g)
    assert not g.record_flag and not g._save_pending
    assert not g._samples and not g._frames
    meta = json.loads(g._recording_path.with_name("imaging_meta.json").read_text())
    assert meta["n_samples"] == meta["n_frames"] == 1
    for name, file in [("samples_csv", g._recording_path),
                       ("frames_csv", g._recording_path.with_name("imaging_frames.csv"))]:
        with file.open("rb") as handle:
            assert meta["file_sha256"][name] == stream_digest(handle)


@pytest.mark.parametrize("error", [OSError, TypeError, RuntimeError])
def test_imaging_failure_retains_samples_and_retry(image_capture, error):
    g = image_capture
    export = g._export_csv
    samples, frames = list(g._samples), list(g._frames)
    def fail():
        assert g._save_pending and not g.record_flag
        raise error("injected failure")
    g._export_csv = fail
    if error is RuntimeError:
        with pytest.raises(error):
            imaging.ImagingGraph.stop_recording(g)
    else:
        assert not imaging.ImagingGraph.stop_recording(g)
    assert g._save_pending and g._samples == samples and g._frames == frames
    g._export_csv = export
    assert imaging.ImagingGraph.stop_recording(g)
    assert not g._save_pending and not g._samples and not g._frames


def test_imaging_nested_drain_failure_does_not_retry(image_capture):
    g = image_capture
    g._export_csv = Mock(side_effect=OSError("injected"))
    g._drain_hardware.side_effect = lambda: imaging.ImagingGraph.stop_recording(g, "Clamp mode changed", drain=False)
    assert not imaging.ImagingGraph.stop_recording(g, "Window closed")
    g._export_csv.assert_called_once_with()
    assert g._save_pending and g._samples and g._frames
    assert g._rec_meta["stop_reason"] == "Clamp mode changed"


def test_imaging_frames_without_samples_refused(image_capture):
    g = image_capture
    g._samples.clear()
    assert not imaging.ImagingGraph.stop_recording(g)
    assert g._save_pending and g._frames
    assert not g._recording_path.exists()


def test_emulator_success_real_export(emulator_capture):
    w = emulator_capture
    assert emulator.FinishRecording(w)
    assert not w.recordflag and not w._emulator_save_pending
    assert not any(w.EmulatorData) and not any(w._emulator_recording_channels)
    meta = json.loads(metadata_path(w.Emulator_RecordingPath).read_text())
    assert meta["sample_count"] == 1
    with w.Emulator_RecordingPath.open("rb") as handle:
        assert meta["csv_sha256"] == stream_digest(handle)


@pytest.mark.parametrize("error", [OSError, RuntimeError])
def test_emulator_failure_retains_samples_and_retry(emulator_capture, monkeypatch, error):
    w = emulator_capture
    export = emulator.write_recording
    samples = [list(row) for row in w.EmulatorData]
    def fail(*args, **kwargs):
        assert w._emulator_save_pending and not w.recordflag
        raise error("injected failure")
    monkeypatch.setattr(emulator, "write_recording", fail)
    if error is RuntimeError:
        with pytest.raises(error):
            emulator.FinishRecording(w)
    else:
        assert not emulator.FinishRecording(w)
    assert w._emulator_save_pending and w.EmulatorData == samples
    # An attempted direct start must not reset pending command/event buffers.
    channels = w._emulator_recording_channels
    w.ui.Emulator_DataRecording_Record_pushButton.isChecked.return_value = True
    emulator.UpdateRecordingState(w)
    assert w._emulator_recording_channels is channels and not w.recordflag
    monkeypatch.setattr(emulator, "write_recording", export)
    assert emulator.FinishRecording(w)
    assert not w._emulator_save_pending and not any(w.EmulatorData)


def test_emulator_misaligned_channels_refused(emulator_capture):
    w = emulator_capture
    w.EmulatorData[1].clear()
    assert not emulator.FinishRecording(w)
    assert w._emulator_save_pending and any(w.EmulatorData)
    assert not w.Emulator_RecordingPath.exists()


def test_emulator_ui_failure_retains_pending(emulator_capture):
    w = emulator_capture
    w.ui.Emulator_DataRecording_Record_pushButton.setChecked.side_effect = RuntimeError("UI error")
    with pytest.raises(RuntimeError):
        emulator.FinishRecording(w)
    assert not w.recordflag and w._emulator_save_pending and any(w.EmulatorData)


@pytest.mark.parametrize("suffix", [".csv", "_frames.csv", "_meta.json"])
def test_imaging_destination_change_retains_capture(image_capture, suffix):
    g = image_capture
    competing = g._recording_path.with_name(g._recording_path.stem + suffix)
    competing.write_bytes(b"unapproved recording")
    samples, frames = list(g._samples), list(g._frames)
    assert not imaging.ImagingGraph.stop_recording(g)
    assert g._save_pending and g._samples == samples and g._frames == frames
    assert competing.read_bytes() == b"unapproved recording"
    # The retry button must provide a fresh approval, not a save-time snapshot.
    g._recording_destination = RecordingDestination.capture(g._recording_path, imaging.SIDECAR_SUFFIXES)
    assert imaging.ImagingGraph.stop_recording(g)
    assert not g._save_pending


@pytest.mark.parametrize("output", ["csv", "metadata"])
def test_emulator_destination_change_retains_capture(emulator_capture, output):
    w = emulator_capture
    competing = w.Emulator_RecordingPath if output == "csv" else metadata_path(w.Emulator_RecordingPath)
    competing.write_bytes(b"unapproved recording")
    samples = [list(row) for row in w.EmulatorData]
    assert not emulator.FinishRecording(w)
    assert w._emulator_save_pending and w.EmulatorData == samples
    assert competing.read_bytes() == b"unapproved recording"
    w._emulator_recording_destination = RecordingDestination.capture(w.Emulator_RecordingPath, (".metadata.json",))
    assert emulator.FinishRecording(w)
    assert not w._emulator_save_pending


@pytest.mark.parametrize("output", ["csv", "metadata"])
def test_board_destination_change_refuses_export(tmp_path, monkeypatch, output):
    from spikeling_gui.features.neuron_interface import scope as board

    path = tmp_path / "board.csv"
    graph = SimpleNamespace(
        spikeling_data=[[]] + [[float(i)] for i in range(8)],
        _recording_mode_at_start=(False, ""), _command_voltage=[],
        _scheduled_step_channels=[[], [], []], _voltage_step_channels=[[], [], []],
        _voltage_loop_starts=[],
        _recording_metadata=RecordingMetadata("board", "CC", .1, "nominal_sample_index", "test"),
        _recording_destination=RecordingDestination.capture(path, (".metadata.json",)),
    )
    monkeypatch.setattr(board, "save_step_channels", Mock())
    competing = path if output == "csv" else metadata_path(path)
    competing.write_bytes(b"unapproved recording")
    assert not board.SpikelingGraph.export_data_to_csv(graph, path)
    assert graph.spikeling_data[1] == [0.0]
    assert competing.read_bytes() == b"unapproved recording"
    graph._recording_destination = RecordingDestination.capture(path, (".metadata.json",))
    assert board.SpikelingGraph.export_data_to_csv(graph, path)


def test_board_requests_complete_file_set(tmp_path, monkeypatch):
    from spikeling_gui.features.neuron_interface import scope as board

    path = tmp_path / "board.csv"
    destination = RecordingDestination.capture(path, (".metadata.json",))
    graph = SimpleNamespace(parent=Mock(), ui=Mock())
    editor = graph.ui.Spikeling_DataRecording_File_lineEdit
    editor.text.return_value = "board.csv"
    prepare = Mock(return_value=destination)
    monkeypatch.setattr(board, "prepare_recording", prepare)
    assert board.SpikelingGraph._recording_path(graph) is destination
    prepare.assert_called_once_with(graph.parent, "board.csv", (".metadata.json",))
    editor.setText.assert_called_once_with("board")
