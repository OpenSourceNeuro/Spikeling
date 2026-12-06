"""Recording termination metadata and capture lifecycle tests."""

from datetime import datetime
import hashlib
import json
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from spikeling_gui.recording_metadata import (
    RecordingMetadata,
    metadata_path,
    read_metadata,
    write_recording,
)
from spikeling_gui.features.neuron_interface import scope


def metadata():
    return RecordingMetadata(
        "board", "CC", 0.1,
        "nominal_sample_index",
        "board application unverified",
    )


@pytest.mark.parametrize("reason,identifier,normal", [
    ("Stopped", "user_stopped", True),
    ("Disconnected", "user_disconnected", False),
    ("Connection lost", "connection_lost", False),
    ("Serial command stream uncertain", "transport_uncertain", False),
    ("Window closed", "application_closed", False),
    ("Clamp mode/model changed", "operating_state_changed", False),
    ("completed", "completed", True),
    ("recording_error", "recording_error", False),
    ("unexpected reason", "unknown", False),
])
def test_termination_identifiers(reason, identifier, normal):
    m = metadata()

    assert m.finish(reason, 12)

    termination = m.document("checksum", 12, {})["termination"]

    assert termination["reason"] == identifier
    assert termination["completed_normally"] is normal
    assert termination["samples_recorded"] == 12

    timestamp = datetime.fromisoformat(
        termination["host_detection_time_utc"]
    )
    assert timestamp.utcoffset().total_seconds() == 0


def test_first_termination_preserved():
    m = metadata()

    assert m.finish("Connection lost", 12)
    original = dict(m.termination)

    assert not m.finish("Stopped", 12)
    assert m.termination == original


def test_finalisation_interruption_separate():
    m = metadata()
    m.finish("Stopped", 12)

    original = dict(m.termination)

    assert m.note_finalisation_interruption("Connection lost")

    assert all(
        m.termination[key] == value
        for key, value in original.items()
    )

    assert m.termination["finalisation_interruption"]["reason"] == (
        "connection_lost"
    )

    assert not m.note_finalisation_interruption("Window closed")


def test_finalisation_requires_prior_termination():
    m = metadata()
    assert not m.note_finalisation_interruption("Connection lost")
    assert m.termination is None


@pytest.mark.parametrize("sample_count", [-1, 1.5, True])
def test_invalid_termination_count(sample_count):
    m = metadata()

    with pytest.raises(ValueError):
        m.finish("Stopped", sample_count)


def test_inconsistent_export_count_rejected():
    m = metadata()
    m.finish("Stopped", 12)

    with pytest.raises(ValueError, match="sample count"):
        m.document("checksum", 11, {})


def test_legacy_metadata_without_termination():
    m = metadata()

    document = m.document("checksum", 2, {})

    assert "termination" not in document
    assert document["schema_version"] == 1


@pytest.mark.parametrize("finished", [False, True])
def test_recording_round_trip(tmp_path, finished):
    path = tmp_path / "recording.csv"
    m = metadata()

    frame = {
        "Time (ms)": [0.0, 0.1],
        "Spikeling Vm (mV)": [-65., -64.],
    }

    if finished:
        m.finish("Serial command stream uncertain", 2)

    write_recording(path, frame, m)

    checksum = hashlib.sha256(path.read_bytes()).hexdigest()

    loaded, error = read_metadata(path, checksum, 2, "CC")

    assert error == ""
    assert loaded is not None
    assert loaded["csv_sha256"] == checksum

    if finished:
        assert loaded["termination"] == m.termination
    else:
        assert "termination" not in loaded

    assert path.read_text().splitlines()[0] == (
        "Time (ms),Spikeling Vm (mV)"
    )


def graph():
    m = metadata()
    m.acquisition_integrity = scope.recording_integrity(
        scope.unavailable("not_requested"),
        scope.unavailable("not_requested"),
    )

    g = SimpleNamespace(
        record_flag=True,
        _recording_save_pending=False,
        _diagnostic_stop_pending=False,
        _recording_metadata=m,
        _recording_stop_reason="",
        _recording_error="injected save failure",
        _recording_result=None,
        _current_save_path=Path("recording.csv"),
        spikeling_data=[[], *[[-65., -64.] for _ in range(8)]],
        acquisition_monitor=Mock(),
        recording_status_timer=Mock(),
        _set_recording_ui=Mock(),
        _render_recording_result=Mock(),
        _recording_message=Mock(),
        export_data_to_csv=Mock(return_value=False),
        ui=SimpleNamespace(
            Spikeling_DataRecording_Record_label_2=Mock()
        ),
        tr=lambda text: text,
    )

    g.acquisition_monitor.ready.return_value = True
    g._diagnostic_boundary = Mock()
    return g


def test_forced_stop_preserves_termination_on_save_retry():
    g = graph()

    assert not scope.SpikelingGraph.stop_recording(
        g, reason="Serial command stream uncertain"
    )

    original = dict(g._recording_metadata.termination)

    assert original["reason"] == "transport_uncertain"
    assert original["samples_recorded"] == 2

    assert not g.record_flag
    assert g._recording_save_pending

    g.export_data_to_csv.return_value = True

    assert scope.SpikelingGraph.stop_recording(g)

    assert g._recording_metadata.termination == original
    assert not g._recording_save_pending


def test_diagnostic_wait_records_capture_stop_immediately():
    g = graph()

    assert scope.SpikelingGraph._stop_with_diagnostics(g) is False

    original = dict(g._recording_metadata.termination)

    assert original["reason"] == "user_stopped"
    assert original["samples_recorded"] == 2
    assert original["completed_normally"]
    assert g._diagnostic_stop_pending
    assert not g.record_flag

    g.export_data_to_csv.assert_not_called()

    g.export_data_to_csv.return_value = True

    assert scope.SpikelingGraph.stop_recording(g)

    assert g._recording_metadata.termination == original
    assert not g._diagnostic_stop_pending


def test_connection_loss_during_diagnostic_wait():
    g = graph()

    scope.SpikelingGraph._stop_with_diagnostics(g)

    original = dict(g._recording_metadata.termination)

    g.export_data_to_csv.return_value = True

    assert scope.SpikelingGraph.stop_recording(
        g, reason="Connection lost"
    )

    final = g._recording_metadata.termination

    assert final["reason"] == "user_stopped"
    assert final["host_detection_time_utc"] == (
        original["host_detection_time_utc"]
    )

    assert final["finalisation_interruption"]["reason"] == (
        "connection_lost"
    )

    assert not g._diagnostic_stop_pending
