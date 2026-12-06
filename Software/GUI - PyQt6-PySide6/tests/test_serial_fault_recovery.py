"""Command stream fault handling and explicit recovery."""

from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from PySide6.QtWidgets import QApplication

from spikeling_gui.hardware.serial_manager import SerialPortManager
from spikeling_gui.hardware.connection_supervisor import (
    ConnectionState,
    SpikelingConnectionSupervisor,
)
from spikeling_gui.features.neuron_interface import scope


@pytest.fixture(scope="module")
def app():
    return QApplication.instance() or QApplication([])


@pytest.fixture
def supervisor(app):
    manager = Mock()
    manager.command_stream_uncertain = False
    manager.is_open = False

    service = SpikelingConnectionSupervisor(manager)
    service._poll_timer.stop()

    yield service, manager

    service.stop()
    service.deleteLater()


def board():
    return SimpleNamespace(
        port_name="COM7",
        serial_number="board-123",
    )


def test_recovery_requires_closed_port():
    port = Mock()
    port.isOpen.return_value = True

    manager = SimpleNamespace(
        _serial_port=port,
        command_stream_uncertain=True,
        control_write_revision=4,
        noise_amplitude_known=True,
    )

    assert not SerialPortManager.acknowledge_board_reset(manager)
    assert manager.command_stream_uncertain


def test_acknowledged_reset_clears_fault():
    port = Mock()
    port.isOpen.return_value = False

    manager = SimpleNamespace(
        _serial_port=port,
        command_stream_uncertain=True,
        control_write_revision=4,
        noise_amplitude_known=True,
    )

    assert SerialPortManager.acknowledge_board_reset(manager)
    assert not manager.command_stream_uncertain
    assert not manager.noise_amplitude_known
    assert manager.control_write_revision == 5
    assert not SerialPortManager.acknowledge_board_reset(manager)
    port.write.assert_not_called()


def test_fault_blocks_connection_start(supervisor):
    service, manager = supervisor
    manager.command_stream_uncertain = True

    assert not service.start(board())
    assert service.state is ConnectionState.IDLE
    assert not service._poll_timer.isActive()
    manager.open_port.assert_not_called()


def test_fault_stops_supervision(supervisor):
    service, manager = supervisor

    service._state = ConnectionState.CONNECTED
    service._selected_port = board()
    service._open_in_flight = True
    service._probationary = board()
    service._poll_timer.start()
    service._handshake_timer.start(10000)

    generation = service._attempt_generation
    manager.command_stream_uncertain = True
    manager.is_open = True

    disconnected = Mock()
    service.disconnected.connect(disconnected)

    service._on_command_stream_fault("injected partial write")

    assert service.state is ConnectionState.IDLE
    assert not service._poll_timer.isActive()
    assert not service._handshake_timer.isActive()
    assert not service._open_in_flight
    assert service._probationary is None
    assert service._attempt_generation > generation
    assert manager.command_stream_uncertain
    manager.close.assert_called_once()
    manager.write.assert_not_called()
    disconnected.assert_called_once_with("injected partial write")


def test_locked_poll_does_not_attempt_reconnection(supervisor):
    service, manager = supervisor

    service._state = ConnectionState.LOST
    manager.command_stream_uncertain = True

    service._poll()

    manager.open_port.assert_not_called()


def test_pending_open_blocked_after_fault(supervisor):
    service, manager = supervisor

    service._state = ConnectionState.SEARCHING
    service._open_in_flight = True
    manager.command_stream_uncertain = True

    service._attempt_open(board(), service._attempt_generation)

    manager.open_port.assert_not_called()


def test_fault_during_restoration_prevents_promotion(supervisor):
    service, manager = supervisor
    service._state = ConnectionState.SEARCHING
    service._probationary = board()

    connected = Mock()
    service.connected.connect(connected)

    def first_restore():
        manager.command_stream_uncertain = True

    second_restore = Mock()
    service.register_state_restorer(first_restore)
    service.register_state_restorer(second_restore)

    service._on_packet_received([])

    second_restore.assert_not_called()
    manager.write.assert_not_called()
    connected.assert_not_called()
    assert service.state is ConnectionState.SEARCHING


def test_fault_during_final_handshake_write(supervisor):
    service, manager = supervisor
    service._state = ConnectionState.SEARCHING
    service._probationary = board()

    connected = Mock()
    service.connected.connect(connected)

    def fail(_command):
        manager.command_stream_uncertain = True
        return False

    manager.write.side_effect = fail

    service._on_packet_received([])

    manager.write.assert_called_once_with("VCSTRM\n")
    connected.assert_not_called()
    assert service.state is ConnectionState.SEARCHING


def test_locked_stream_cannot_promote_from_samples(supervisor):
    service, manager = supervisor
    service._state = ConnectionState.SEARCHING
    service._probationary = board()

    restore = Mock()
    service.register_state_restorer(restore)
    manager.command_stream_uncertain = True

    service._on_packet_received([])

    restore.assert_not_called()
    manager.write.assert_not_called()


def test_stale_fault_notification_does_not_stop_session(supervisor):
    service, manager = supervisor
    service._state = ConnectionState.CONNECTED

    manager.command_stream_uncertain = False
    service._on_command_stream_fault("stale notification")

    assert service.state is ConnectionState.CONNECTED
    manager.close.assert_not_called()


def test_recording_termination_reason_on_transport_fault(monkeypatch):
    manager = SimpleNamespace(command_stream_uncertain=True)
    monkeypatch.setattr(scope, "serial_manager", manager)

    graph = SimpleNamespace(
        ui=SimpleNamespace(Spikeling_ConnectButton=Mock()),
        supervisor=SimpleNamespace(state=ConnectionState.CONNECTED),
        record_flag=True,
        _diagnostic_stop_pending=False,
        stop_recording=Mock(),
        timer=Mock(),
        parent=SimpleNamespace(SerialFlag=True),
    )

    scope.SpikelingGraph.on_connection_changed(graph, False)

    graph.stop_recording.assert_called_once_with(
        reason="Serial command stream uncertain"
    )
    assert not graph.parent.SerialFlag
    graph.timer.stop.assert_called_once()


def test_ordinary_disconnect_preserves_existing_reason(monkeypatch):
    manager = SimpleNamespace(command_stream_uncertain=False)
    monkeypatch.setattr(scope, "serial_manager", manager)

    graph = SimpleNamespace(
        ui=SimpleNamespace(Spikeling_ConnectButton=Mock()),
        supervisor=SimpleNamespace(state=ConnectionState.CONNECTED),
        record_flag=True,
        _diagnostic_stop_pending=False,
        stop_recording=Mock(),
        timer=Mock(),
        parent=SimpleNamespace(SerialFlag=True),
    )

    scope.SpikelingGraph.on_connection_changed(graph, False)

    graph.stop_recording.assert_called_once_with(
        reason="Connection lost"
    )
