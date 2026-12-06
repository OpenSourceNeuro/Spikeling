"""Playback completion, restoration and event provenance."""

from datetime import datetime
from types import SimpleNamespace
from unittest.mock import Mock, call

import pytest

from spikeling_gui.recording_metadata import RecordingMetadata
from spikeling_gui.features.neuron_interface import page, scope


def metadata():
    return RecordingMetadata(
        "board", "CC", 0.1,
        "nominal_sample_index",
        "board application unverified",
    )


def recording_graph():
    g = SimpleNamespace(
        record_flag=True,
        _diagnostic_stop_pending=False,
        _recording_metadata=metadata(),
        spikeling_data=[[], [0.0] * 100],
    )

    g.note_playback_event = lambda event, **fields: (
        scope.SpikelingGraph.note_playback_event(
            g, event, **fields
        )
    )

    return g


def fixture(monkeypatch, accepted=True, voltage=False, locked=False):
    serial = Mock()
    serial.is_open = True
    serial.command_stream_uncertain = locked
    serial.write.return_value = accepted

    monkeypatch.setattr(page, "serial_port", serial)

    graph = recording_graph()

    toggle = Mock()
    toggle.isChecked.return_value = False

    c = SimpleNamespace(
        running=True,
        voltage=voltage,
        board_output_unverified=False,
        board_output_state=None,
        last_output_stimulus=None,
        _playback_context_guard=None,
        command_timer=Mock(),
        _set_apply_checked=Mock(),
        _unlock_normal_controls=Mock(),
        _refresh_controls=Mock(),
        filename="protocol",
        last_sent_value=-70.0 if voltage else 50,
        index=10,
        completed_loops=1,
        requested_loops=1,
        _set_status=Mock(),
        _show_status=Mock(),
        host=SimpleNamespace(
            spikeling_graph=graph,
            patch_clamp_binding=SimpleNamespace(value=-65),
        ),
        ui=SimpleNamespace(
            PatchClamp_toggleButton=toggle
        ),
    )

    c.stop = lambda **kwargs: (
        page.CustomStimulusController.stop(c, **kwargs)
    )

    return c, serial, graph


def last_event(graph):
    return graph._recording_metadata.playback_events[-1]


@pytest.mark.parametrize("voltage,command", [
    (False, "SC0\n"),
    (True, "PC0\n"),
])
def test_unsuccessful_restoration_not_reported_as_completion(
    monkeypatch, voltage, command
):
    c, serial, graph = fixture(
        monkeypatch, accepted=False, voltage=voltage
    )

    c.stop(completed=True)

    serial.write.assert_called_once_with(command)

    assert not c.running
    assert c.board_output_unverified
    assert c.board_output_state == "unverified_after_custom_abort"

    event = last_event(graph)

    assert event["reason"] == "restoration_failed"
    assert event["host_waveform_completed"] is True
    assert event["restore_command_accepted"] is False
    assert not event["board_output_verified"]

    c._set_status.assert_called_once_with(
        "Stopped: board restoration could not be confirmed"
    )


@pytest.mark.parametrize("voltage", [False, True])
def test_successful_enqueue_is_not_verified_restoration(
    monkeypatch, voltage
):
    c, serial, graph = fixture(
        monkeypatch, accepted=True, voltage=voltage
    )

    c.stop(completed=True)

    assert not c.running
    assert c.board_output_unverified
    assert c.board_output_state == "restoration_requested"

    event = last_event(graph)

    assert event["reason"] == "completed"
    assert event["host_waveform_completed"] is True
    assert event["restore_command_accepted"] is True
    assert event["restoration_status"] == "accepted_unverified"
    assert not event["board_output_verified"]

    c._set_status.assert_called_once_with(
        "{file} — host waveform completed; board restoration requested",
        file="protocol",
    )


def test_voltage_override_restoration_command(monkeypatch):
    c, serial, graph = fixture(
        monkeypatch, voltage=True
    )

    c.ui.PatchClamp_toggleButton.isChecked.return_value = True

    c.stop()

    serial.write.assert_called_once_with("PC1 -65\n")

    assert last_event(graph)["restore_command"] == "PC1 -65"


def test_locked_transport_suppresses_restoration(monkeypatch):
    c, serial, graph = fixture(
        monkeypatch, locked=True
    )

    c.stop(completed=True)

    serial.write.assert_not_called()

    event = last_event(graph)

    assert event["reason"] == "transport_uncertain"
    assert event["restoration_status"] == "unavailable"
    assert event["restore_command_accepted"] is None
    assert c.board_output_unverified


def test_disconnected_port_suppresses_restoration(monkeypatch):
    c, serial, graph = fixture(monkeypatch)
    serial.is_open = False

    c.stop()

    serial.write.assert_not_called()

    event = last_event(graph)

    assert event["reason"] == "restoration_failed"
    assert event["restoration_status"] == "unavailable"


def test_fault_during_restoration_reclassifies_stop(monkeypatch):
    c, serial, graph = fixture(monkeypatch)

    def fail(_command):
        serial.command_stream_uncertain = True
        return False

    serial.write.side_effect = fail

    c.stop(completed=True)

    event = last_event(graph)

    assert event["reason"] == "transport_uncertain"
    assert event["restore_command_accepted"] is False
    assert c.board_output_unverified


@pytest.mark.parametrize("reason", [
    "serial_write_failed",
    "voltage_confirmation_timeout",
    "operating_state_changed",
    "connection_lost",
    "transport_uncertain",
    "user_disconnected",
])
def test_abort_does_not_restore_commands(monkeypatch, reason):
    c, serial, graph = fixture(monkeypatch)

    c.stop(send=False, reason=reason)

    serial.write.assert_not_called()

    event = last_event(graph)

    assert event["reason"] == reason
    assert event["restore_command_accepted"] is None
    assert event["restoration_status"] == "not_requested"

    assert not c.running
    assert c.board_output_unverified


def test_failed_waveform_write_does_not_retry_restoration(monkeypatch):
    c, serial, graph = fixture(
        monkeypatch, accepted=False, voltage=True
    )

    assert not page.CustomStimulusController._write(
        c, "VCMD -70.00\n"
    )

    serial.write.assert_called_once_with("VCMD -70.00\n")

    assert last_event(graph)["reason"] == "serial_write_failed"
    assert c.board_output_unverified


def test_voltage_confirmation_timeout_does_not_restore(monkeypatch):
    c, serial, graph = fixture(
        monkeypatch, voltage=True
    )

    page.CustomStimulusController.voltage_command_timeout(c)

    serial.write.assert_not_called()

    assert last_event(graph)["reason"] == (
        "voltage_confirmation_timeout"
    )


def test_idle_timeout_is_noop(monkeypatch):
    c, serial, graph = fixture(
        monkeypatch, voltage=True
    )
    c.running = False

    page.CustomStimulusController.voltage_command_timeout(c)

    serial.write.assert_not_called()
    assert not graph._recording_metadata.playback_events


def test_repeated_stop_does_not_duplicate_event(monkeypatch):
    c, serial, graph = fixture(monkeypatch)

    c.stop()
    c.stop()
    c.stop(send=False, reason="connection_lost")

    assert len(graph._recording_metadata.playback_events) == 1
    assert c.board_output_unverified

    serial.write.assert_called_once()


def test_start_and_stop_events_survive_same_settings_interval(
    monkeypatch
):
    c, serial, graph = fixture(monkeypatch)

    page._note_playback_event(
        c,
        "playback_start_requested",
        reason="user_started",
    )

    page._note_playback_event(
        c,
        "playback_started",
        reason="initial_commands_accepted",
    )

    c.stop(completed=True)

    m = graph._recording_metadata
    m.finish("Stopped", 100)

    events = m.document("checksum", 100, {})["playback_events"]

    assert [event["event"] for event in events] == [
        "playback_start_requested",
        "playback_started",
        "playback_stopped",
    ]

    assert all(
        event["samples_received_at_detection"] == 100
        for event in events
    )

    for event in events:
        timestamp = datetime.fromisoformat(
            event["host_detection_time_utc"]
        )
        assert timestamp.utcoffset().total_seconds() == 0


def test_event_can_follow_frozen_capture_boundary(monkeypatch):
    c, serial, graph = fixture(monkeypatch)

    m = graph._recording_metadata

    m.finish("Serial command stream uncertain", 100)
    original = dict(m.termination)

    c.stop(send=False, reason="transport_uncertain")

    event = last_event(graph)

    assert event["capture_already_ended"]
    assert m.termination == original


def test_event_cannot_exceed_capture_boundary():
    m = metadata()
    m.finish("Stopped", 100)

    with pytest.raises(ValueError, match="capture boundary"):
        m.note_playback_event("playback_stopped", 101)


def test_idle_recording_does_not_receive_playback_event(monkeypatch):
    c, serial, graph = fixture(monkeypatch)

    graph.record_flag = False

    c.stop()

    assert not graph._recording_metadata.playback_events


def test_pending_diagnostics_allow_finalisation_event(monkeypatch):
    c, serial, graph = fixture(monkeypatch)

    graph.record_flag = False
    graph._diagnostic_stop_pending = True
    graph._recording_metadata.finish("Stopped", 100)

    c.stop(send=False, reason="connection_lost")

    assert last_event(graph)["capture_already_ended"]


def test_connection_loss_records_event_before_save(monkeypatch):
    c, serial, graph = fixture(monkeypatch)

    monkeypatch.setattr(scope, "serial_manager", serial)

    graph.ui = SimpleNamespace(
        Spikeling_ConnectButton=Mock()
    )

    graph.supervisor = SimpleNamespace(
        state=scope.ConnectionState.CONNECTED
    )

    graph.parent = SimpleNamespace(
        custom_stimulus_controller=c,
        SerialFlag=True,
    )

    graph.timer = Mock()

    def save(reason):
        assert reason == "Connection lost"
        assert last_event(graph)["reason"] == "connection_lost"

    graph.stop_recording = Mock(side_effect=save)

    scope.SpikelingGraph.on_connection_changed(
        graph, False
    )

    graph.stop_recording.assert_called_once()
    serial.write.assert_not_called()
    assert not c.running


def test_previous_output_identity_survives_loading_new_file(
    monkeypatch
):
    c, serial, graph = fixture(monkeypatch)

    c.stop(send=False, reason="operating_state_changed")
    c.filename = "different-protocol"

    combo = Mock()
    combo.currentData.return_value = 2

    graph._recording_mode_at_start = (False, "")
    graph.parent = SimpleNamespace(
        custom_stimulus_controller=c
    )
    graph.ui = SimpleNamespace(
        Spikeling_NeuronModeComboBox=combo
    )

    settings = scope.SpikelingGraph._recording_settings(graph)

    assert settings["stimulus"]["last_custom_stimulus"] == (
        "protocol"
    )


def test_requested_restoration_remains_unverified_in_settings(
    monkeypatch
):
    c, serial, graph = fixture(monkeypatch)

    c.stop()

    combo = Mock()
    combo.currentData.return_value = 2

    graph._recording_mode_at_start = (False, "")
    graph.parent = SimpleNamespace(
        custom_stimulus_controller=c
    )
    graph.ui = SimpleNamespace(
        Spikeling_NeuronModeComboBox=combo
    )

    settings = scope.SpikelingGraph._recording_settings(graph)

    assert settings["stimulus"]["kind"] == (
        "unverified_after_custom_stop"
    )

    assert not settings["stimulus"]["board_output_verified"]


def test_legacy_recording_can_omit_playback_events():
    m = metadata()
    m.finish("Stopped", 100)

    assert "playback_events" not in m.document(
        "checksum", 100, {}
    )
