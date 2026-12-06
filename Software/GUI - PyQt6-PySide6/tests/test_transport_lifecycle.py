"""Transport fault lifecycle and scientific capture boundaries."""

from collections import deque
from types import SimpleNamespace
from unittest.mock import Mock
import struct

import pytest

from PySide6.QtCore import QMutex
from PySide6.QtSerialPort import QSerialPort

from spikeling_gui.hardware.serial_manager import SerialPortManager
from spikeling_gui.recording_metadata import RecordingMetadata
from spikeling_gui.features.neuron_interface import scope


def manager():
    port = Mock()
    port.isOpen.return_value = True
    port.bytesToWrite.return_value = 0
    port.write.side_effect = len
    port.errorString.return_value = "injected error"

    m = SimpleNamespace(
        _serial_port=port,
        command_stream_uncertain=False,
        _command_write_in_progress=False,
        _closing_port=False,
        control_write_revision=10,
        operating_context_revision=20,
        scientific_candidates_rejected=3,
        noise_amplitude_known=True,
        command_stream_fault=Mock(),
        error_occurred=Mock(),
        connection_changed=Mock(),
        device_lost=Mock(),
    )

    m._mark_command_stream_uncertain = (
        lambda reason:
        SerialPortManager._mark_command_stream_uncertain(m, reason)
    )

    m.close = lambda: SerialPortManager.close(m)
    return m


@pytest.mark.parametrize("command", [
    "DT 500",
    "BOW 1",
    "SC1 50",
    "TR",
    "DT 500\nNEU 3",
])
def test_unterminated_command_rejected_without_state_change(command):
    m = manager()

    assert not SerialPortManager.write(m, command)

    m._serial_port.write.assert_not_called()

    assert m.control_write_revision == 10
    assert m.operating_context_revision == 20
    assert not m.command_stream_uncertain
    assert m.noise_amplitude_known


def test_terminated_batch_preserved():
    m = manager()

    assert SerialPortManager.write(m, "CON\nDT 500\n")

    m._serial_port.write.assert_called_once_with(
        b"CON\nDT 500\n"
    )


def test_asynchronous_write_error_latches_fault():
    m = manager()

    assert SerialPortManager.write(m, "DT 500\n")

    SerialPortManager._on_serial_error(
        m, QSerialPort.SerialPortError.WriteError
    )

    assert m.command_stream_uncertain

    m.command_stream_fault.emit.assert_called_once()

    assert not SerialPortManager.write(m, "CON\n")
    assert m._serial_port.write.call_count == 1


def test_reentrant_write_error_invalidates_full_enqueue():
    m = manager()

    def injected_write(payload):
        assert m._command_write_in_progress

        SerialPortManager._on_serial_error(
            m, QSerialPort.SerialPortError.WriteError
        )

        return len(payload)

    m._serial_port.write.side_effect = injected_write

    assert not SerialPortManager.write(m, "NOA 25\n")

    assert m.command_stream_uncertain
    assert not m.noise_amplitude_known
    assert not m._command_write_in_progress


def test_fatal_error_with_pending_outbound_commands():
    m = manager()
    m._serial_port.bytesToWrite.return_value = 5

    SerialPortManager._on_serial_error(
        m, QSerialPort.SerialPortError.ResourceError
    )

    assert m.command_stream_uncertain

    m.device_lost.emit.assert_not_called()
    m._serial_port.close.assert_not_called()
    m.command_stream_fault.emit.assert_called_once()


def test_fatal_error_during_write_latches_fault():
    m = manager()

    def injected_write(payload):
        SerialPortManager._on_serial_error(
            m, QSerialPort.SerialPortError.ResourceError
        )
        return len(payload)

    m._serial_port.write.side_effect = injected_write

    assert not SerialPortManager.write(m, "DT 500\n")
    assert m.command_stream_uncertain
    assert not m._command_write_in_progress

    m.device_lost.emit.assert_not_called()


def test_fatal_error_with_empty_queue_preserves_device_loss():
    m = manager()

    SerialPortManager._on_serial_error(
        m, QSerialPort.SerialPortError.ResourceError
    )

    assert not m.command_stream_uncertain

    m._serial_port.close.assert_called_once()
    m.device_lost.emit.assert_called_once()
    m.command_stream_fault.emit.assert_not_called()


@pytest.mark.parametrize("pending", [0, 5])
def test_explicit_close_checks_pending_commands(pending):
    m = manager()
    m._serial_port.bytesToWrite.return_value = pending

    SerialPortManager.close(m)

    assert m.command_stream_uncertain is bool(pending)

    m._serial_port.close.assert_called_once()
    m.connection_changed.emit.assert_called_once_with(False)


def test_unknown_outbound_queue_state_is_conservative():
    m = manager()
    m._serial_port.bytesToWrite.side_effect = RuntimeError(
        "queue unavailable"
    )

    SerialPortManager.close(m)

    assert m.command_stream_uncertain


def test_repeated_error_does_not_repeat_fault_notification():
    m = manager()

    for _ in range(3):
        SerialPortManager._on_serial_error(
            m, QSerialPort.SerialPortError.WriteError
        )

    m.command_stream_fault.emit.assert_called_once()


def sample_frame():
    return b"\xaa\x55" + struct.pack(
        "<8h", -6500, 0, 0, -6500, 0, -6500, 0, 1
    )


def decoder():
    m = manager()
    m._buffer = bytearray()
    m._mutex = QMutex()
    m._data_buffer = deque()
    m._last_valid_data = None
    m.sample_received = Mock()
    m.data_received = Mock()
    return m


def test_latched_decoder_discards_pending_samples():
    m = decoder()
    m.command_stream_uncertain = True
    m._buffer.extend(sample_frame())

    SerialPortManager.read_and_process_data(m)

    assert not m._buffer
    assert not m._data_buffer
    m.sample_received.emit.assert_not_called()
    m.data_received.emit.assert_not_called()


def test_fault_mid_decode_blocks_following_frames():
    m = decoder()
    m._buffer.extend(sample_frame() * 3)

    def first_sample(*args):
        m.command_stream_uncertain = True

    m.sample_received.emit.side_effect = first_sample

    SerialPortManager.read_and_process_data(m)

    assert len(m._data_buffer) == 1
    assert not m._buffer
    assert m.sample_received.emit.call_count == 1


def metadata():
    m = RecordingMetadata(
        "board", "CC", 0.1,
        "nominal_sample_index",
        "board application unverified",
    )

    m.begin_host_decoder_tracking(1)

    m.acquisition_integrity = scope.recording_integrity(
        scope.unavailable("not_requested"),
        scope.unavailable("not_requested"),
    )

    return m


def graph():
    return SimpleNamespace(
        record_flag=True,
        _recording_metadata=metadata(),
        _experiment_stop_pending=None,
        spikeling_data=[[], *[[0.0] * 100 for _ in range(8)]],
        stop_recording=Mock(),
    )


def test_fault_freezes_capture_metadata_immediately(monkeypatch):
    m = manager()
    m.command_stream_uncertain = True

    monkeypatch.setattr(scope, "serial_manager", m)

    g = graph()

    scope.SpikelingGraph._on_command_stream_fault(g, "injected")

    original = dict(g._recording_metadata.termination)

    assert original["reason"] == "transport_uncertain"
    assert original["samples_recorded"] == 100

    assert (
        g._recording_metadata.host_decoder_integrity[
            "rejected_candidate_delta"
        ] == 2
    )

    g.stop_recording.assert_not_called()

    # Delayed finalisation must not move the original boundary.
    m.scientific_candidates_rejected = 5

    scope.SpikelingGraph._on_command_stream_fault(g, "repeated")

    assert g._recording_metadata.termination == original


def test_fault_does_not_replace_earlier_clamp_termination(monkeypatch):
    m = manager()

    monkeypatch.setattr(scope, "serial_manager", m)

    g = graph()

    g._recording_metadata.finish(
        "Clamp mode/model changed", 100
    )

    original = dict(g._recording_metadata.termination)

    scope.SpikelingGraph._on_command_stream_fault(g, "later fault")

    assert g._recording_metadata.termination == original


def test_idle_capture_does_not_create_termination():
    g = graph()
    g.record_flag = False

    scope.SpikelingGraph._on_command_stream_fault(g, "injected")

    assert g._recording_metadata.termination is None


def test_graph_rejects_samples_while_fault_latched(monkeypatch):
    m = manager()
    m.command_stream_uncertain = True

    monkeypatch.setattr(scope, "serial_manager", m)

    g = graph()
    g.databuffers = [[] for _ in range(8)]

    scope.SpikelingGraph.on_data_received(
        g, [-65.0, 0.0, 0.0, -65.0, 0.0, -65.0, 0.0, 1.0]
    )

    assert len(g.spikeling_data[1]) == 100
    assert not any(g.databuffers)


def test_stop_does_not_request_diagnostics_after_fault(monkeypatch):
    m = manager()
    m.command_stream_uncertain = True

    monkeypatch.setattr(scope, "serial_manager", m)

    g = graph()

    scope.SpikelingGraph._stop_with_diagnostics(g)

    g.stop_recording.assert_called_once_with(
        reason="Serial command stream uncertain"
    )


@pytest.mark.parametrize("fault_before_dialog", [True, False])
def test_recording_start_rechecks_fault_latch(
    monkeypatch, fault_before_dialog
):
    m = manager()
    m.is_open = True
    m.command_stream_uncertain = fault_before_dialog

    monkeypatch.setattr(scope, "serial_manager", m)

    def select_path():
        m.command_stream_uncertain = True
        return SimpleNamespace(path="unused.csv")

    g = SimpleNamespace(
        record_flag=False,
        _recording_save_pending=False,
        _diagnostic_stop_pending=False,
        supervisor=SimpleNamespace(
            state=scope.ConnectionState.CONNECTED
        ),
        _set_recording_ui=Mock(),
        _recording_message=Mock(),
        _recording_path=Mock(side_effect=select_path),
        tr=lambda text: text,
    )

    scope.SpikelingGraph.start_recording(g)

    assert not g.record_flag
    assert not hasattr(g, "_recording_metadata")

    g._recording_message.assert_called_once()

    assert g._recording_path.call_count == (
        0 if fault_before_dialog else 1
    )
