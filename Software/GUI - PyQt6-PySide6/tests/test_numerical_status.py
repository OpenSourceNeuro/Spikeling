"""Numerical status wire format and mixed-stream isolation."""
import struct
from collections import deque
from types import SimpleNamespace
from unittest.mock import Mock
from PySide6.QtCore import QMutex
from spikeling_gui.hardware.serial_manager import (
    SerialPortManager, decode_numerical_status, indicator_status_crc, NUMERICAL_FIELDS,
)


def frame(group, request=9, values=None, step_us=200, model_id=-1):
    if values is None:
        values = tuple(i / 4 - 1 for i in range(9 if group == 0 else 11))
    payload = bytes((1, request)) + struct.pack("<9f" if group == 0 else "<11f", *values)
    if group == 1:
        payload += struct.pack("<Ih", step_us, model_id)
    return bytes((0xAA, 0x5A + group)) + payload + bytes((indicator_status_crc(payload),))


def fake_manager():
    return SimpleNamespace(_buffer=bytearray(), _mutex=QMutex(), _data_buffer=deque(),
                           _last_valid_data=None, indicator_status_received=Mock(),
                           ownership_status_received=Mock(), pharm_status_received=Mock(),
                           numerical_status_received=Mock(), sample_received=Mock(),
                           data_received=Mock(), error_occurred=Mock())


def test_numerical_payloads():
    for group in (0, 1):
        request, decoded_group, state = decode_numerical_status(frame(group))
        assert (request, decoded_group) == (9, group)
        assert tuple(state) == NUMERICAL_FIELDS[group]
        assert tuple(state.values())[:9] == tuple(i / 4 - 1 for i in range(9))
    for model in range(-1, 20):
        state = decode_numerical_status(frame(1, model_id=model))[2]
        assert state['model_id'] == model and state['step_us'] == 200


def test_invalid_numerical():
    for group in (0, 1):
        bad = bytearray(frame(group)); bad[-1] ^= 1
        assert decode_numerical_status(bad) is None
        assert decode_numerical_status(frame(group)[:-1]) is None
        for value in (float('nan'), float('inf'), -float('inf')):
            values = [0.] * (9 if group == 0 else 11); values[0] = value
            assert decode_numerical_status(frame(group, values=values)) is None
    assert decode_numerical_status(frame(1, model_id=20)) is None
    assert decode_numerical_status(frame(1, step_us=0)) is None


def test_mixed_fragmented_stream():
    p = struct.pack('<8h', -6500, 1, 0x5AAA, -6400, 0, -6300, 0, 1)
    cc = b'\xaa\x55' + p
    vc = b'\xaa\x56' + p + struct.pack('<h', -7000)
    ind = bytes((1, 5, 3)); own = struct.pack('<BBHB', 1, 9, 0xA55, 3)
    ph = struct.pack('<BBBBhh', 1, 1, 2, 0xF0, 100, -200)
    xor = 0
    for byte in ph: xor ^= byte
    stream = (cc + frame(0) + b'\xaa\x57' + ind + bytes((indicator_status_crc(ind),))
              + vc + b'\xaa\x58' + own + bytes((indicator_status_crc(own),))
              + b'\xaa\x59' + ph + bytes((xor,)) + frame(1))
    m = fake_manager()
    for byte in stream:
        m._buffer.append(byte)
        SerialPortManager.read_and_process_data(m)
    assert not m._buffer and len(m._data_buffer) == 2
    assert m.sample_received.emit.call_count == 2
    assert m.sample_received.emit.call_args_list[1].args[1] == -70.0
    assert m.numerical_status_received.emit.call_count == 2
    assert m.indicator_status_received.emit.call_count == 1
    assert m.ownership_status_received.emit.call_count == 1
    assert m.pharm_status_received.emit.call_count == 1
    m.error_occurred.emit.assert_not_called()


def test_corrupt_numerical_then_sample():
    m = fake_manager(); bad = bytearray(frame(0)); bad[-1] ^= 1
    m._buffer.extend(b'junk' + bad + b'\xaa\x55' + struct.pack('<8h', *range(7), 1))
    SerialPortManager.read_and_process_data(m)
    assert not m._buffer
    m.numerical_status_received.emit.assert_not_called()
    m.sample_received.emit.assert_called_once()
    m.error_occurred.emit.assert_not_called()
