"""Serial command enqueueing and uncertain-stream regression tests."""

from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from spikeling_gui.hardware.serial_manager import SerialPortManager


def manager(accepted=None, opened=True):
    port = Mock()
    port.isOpen.return_value = opened

    if accepted is None:
        port.write.side_effect = len
    else:
        port.write.return_value = accepted

    m = SimpleNamespace(
        _serial_port=port,
        _port_name="COM7",
        control_write_revision=10,
        noise_amplitude_known=True,
        command_stream_uncertain=False,
        error_occurred=Mock(),
        command_stream_fault=Mock(),
        connection_changed=Mock(),
    )

    m._mark_command_stream_uncertain = (
        lambda reason:
        SerialPortManager._mark_command_stream_uncertain(m, reason)
    )
    return m


def write(m, command):
    return SerialPortManager.write(m, command)


@pytest.mark.parametrize("command", [
    "DT 500\n",
    "BST 1\n",
    "BOW 2\n",
    "BNV 3 1\n",
    "PHS2 4\n",
    "BDG 5\n",
    "CON\nVCSTRM\n",
])
def test_complete_write(command):
    m = manager()
    assert write(m, command) is True
    assert not m.command_stream_uncertain
    m._serial_port.write.assert_called_once_with(command.encode("utf-8"))
    m.command_stream_fault.emit.assert_not_called()


def test_zero_acceptance():
    m = manager(accepted=0)
    assert write(m, "DT 500\n") is False
    assert not m.command_stream_uncertain
    m.command_stream_fault.emit.assert_not_called()


@pytest.mark.parametrize("accepted", [1, 6, -1])
def test_uncertain_acceptance_latches_fault(accepted):
    m = manager(accepted=accepted)
    assert write(m, "DT 500\n") is False
    assert m.command_stream_uncertain
    assert not m.noise_amplitude_known
    assert m.control_write_revision > 10
    m.command_stream_fault.emit.assert_called_once()


def test_exception_latches_fault():
    m = manager()
    m._serial_port.write.side_effect = OSError("injected fault")
    assert write(m, "DT 500\n") is False
    assert m.command_stream_uncertain
    m.command_stream_fault.emit.assert_called_once()


@pytest.mark.parametrize("command", [
    "BDG 1\n",
    "BST 1\n",
    "BOW 1\n",
    "BNV 1 1\n",
    "PHS2 1\n",
])
def test_partial_observational_request(command):
    m = manager(accepted=1)
    assert write(m, command) is False
    assert m.command_stream_uncertain
    assert m.control_write_revision > 10
    assert not m.noise_amplitude_known


def test_partial_multi_command_payload():
    m = manager(accepted=4)
    assert write(m, "CON\nDT 500\n") is False
    assert m.command_stream_uncertain


def test_further_commands_blocked_without_retry():
    m = manager(accepted=1)
    assert write(m, "DT 500\n") is False
    assert write(m, "CON\n") is False
    assert write(m, "BDG 1\n") is False
    assert m._serial_port.write.call_count == 1
    m.command_stream_fault.emit.assert_called_once()


def test_latch_precedes_fault_notification():
    m = manager(accepted=1)

    def on_fault(_reason):
        assert m.command_stream_uncertain
        assert write(m, "CON\n") is False

    m.command_stream_fault.emit.side_effect = on_fault

    assert write(m, "DT 500\n") is False
    assert m._serial_port.write.call_count == 1


def test_ordinary_reopen_cannot_clear_latch():
    m = manager(accepted=1)
    assert write(m, "DT 500\n") is False

    m._serial_port.isOpen.return_value = False

    assert SerialPortManager.open(m) is False
    assert m.command_stream_uncertain
    m._serial_port.open.assert_not_called()


def test_complete_noise_command():
    m = manager()
    assert write(m, "NOA 25\n") is True
    assert m.noise_amplitude_known


def test_partial_noise_command():
    m = manager(accepted=2)
    assert write(m, "NOA 25\n") is False
    assert not m.noise_amplitude_known
    assert m.command_stream_uncertain


def test_complete_observation_preserves_revision():
    m = manager()
    assert write(m, "BOW 1\n") is True
    assert m.control_write_revision == 10


def test_complete_mutating_command_increments_revision():
    m = manager()
    assert write(m, "DT 500\n") is True
    assert m.control_write_revision == 11


@pytest.mark.parametrize("command", ["", " ", "\n", None])
def test_empty_command_rejected(command):
    m = manager()
    assert write(m, command) is False
    m._serial_port.write.assert_not_called()


def test_disconnected_port():
    m = manager(opened=False)
    assert write(m, "DT 500\n") is False
    m._serial_port.write.assert_not_called()
    assert not m.command_stream_uncertain
