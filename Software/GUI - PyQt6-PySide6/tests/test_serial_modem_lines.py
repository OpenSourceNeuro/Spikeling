"""Regression checks for native-USB versus USB-UART modem-line policy."""
from types import SimpleNamespace
from unittest.mock import Mock, call

import pytest

from spikeling_gui.hardware.serial_manager import SerialPortManager
from spikeling_gui.hardware.spikeling_discovery import SpikelingPort


def port(vendor_id, confidence):
    return SpikelingPort("COM7", "COM7", "Spikeling", "", "123", vendor_id, None, confidence)


@pytest.mark.parametrize("vendor_id,confidence,expected", [
    (0x303A, 2, True), (0x303A, 1, True),
    (0x10C4, 0, False), (0x1A86, 0, False),
    (0x0403, 0, False), (0x067B, 0, False),
    (0x10C4, 2, False), (None, 0, False),
    (None, 2, True),
])
def test_open_port_policy(vendor_id, confidence, expected):
    fake = SimpleNamespace(configure_port=Mock(return_value=True),
                           open=Mock(return_value=True), _serial_port=Mock(),
                           clear_buffer=Mock())
    assert SerialPortManager.open_port(fake, port(vendor_id, confidence))
    fake.configure_port.assert_called_once_with("COM7")
    fake.open.assert_called_once_with(assert_dtr=expected)
    assert fake._identity == "123"
    fake.clear_buffer.assert_called_once_with()


@pytest.mark.parametrize("assert_dtr", [True, False])
def test_open_applies_selected_policy_once(assert_dtr):
    serial = Mock()
    serial.open.return_value = True
    fake = SimpleNamespace(
        _port_name="COM7", _serial_port=serial, _buffer=bytearray(b"old"),
        control_write_revision=0, noise_amplitude_known=True,
        connection_changed=Mock(), error_occurred=Mock(),
    )
    assert SerialPortManager.open(fake, assert_dtr=assert_dtr)
    serial.setDataTerminalReady.assert_called_once_with(assert_dtr)
    serial.setRequestToSend.assert_called_once_with(False)
    assert [c for c in serial.method_calls if c[0] in
            ("setDataTerminalReady", "setRequestToSend")] == [
        call.setRequestToSend(False), call.setDataTerminalReady(assert_dtr)
    ]
    assert fake._buffer == b""
    assert fake.control_write_revision == 1
    assert not fake.noise_amplitude_known
    fake.connection_changed.emit.assert_called_once_with(True)


def test_open_port_explicit_override_and_failed_open():
    fake = SimpleNamespace(configure_port=Mock(return_value=True),
                           open=Mock(return_value=False))
    assert not SerialPortManager.open_port(fake, port(0x303A, 2), assert_dtr=False)
    fake.open.assert_called_once_with(assert_dtr=False)
    assert not hasattr(fake, "_identity")
