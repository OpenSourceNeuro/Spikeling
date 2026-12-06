"""Phase 3F.2 ownership snapshot and sample-stream isolation."""
import struct
from collections import deque
from types import SimpleNamespace
from unittest.mock import Mock

from PySide6.QtCore import QMutex
from spikeling_gui.hardware.serial_manager import (
    SerialPortManager, indicator_status_crc, decode_ownership_status,
    describe_ownership, OWNERSHIP_FIELDS, DEFAULT_OWNERSHIP_FIELDS,
)


def ownership_frame(request=9, mask=0, context=0):
    payload = struct.pack("<BBHB", 1, request, mask, context)
    return b"\xaa\x58" + payload + bytes((indicator_status_crc(payload),))


def indicator_frame():
    payload = bytes((1, 5, 3))
    return b"\xaa\x57" + payload + bytes((indicator_status_crc(payload),))


def fake_manager():
    return SimpleNamespace(_buffer=bytearray(), _mutex=QMutex(),
                           _data_buffer=deque(), _last_valid_data=None,
                           indicator_status_received=Mock(), ownership_status_received=Mock(),
                           sample_received=Mock(), data_received=Mock(), error_occurred=Mock())


def test_all_ownership_combinations():
    for mask in range(4096):
        assert decode_ownership_status(ownership_frame(255, mask, 0)) == (255, mask, 0)
        state = describe_ownership(mask, 0)
        for bit, field in enumerate(OWNERSHIP_FIELDS):
            expected = "host" if mask & (1 << bit) else ("default" if field in DEFAULT_OWNERSHIP_FIELDS else "physical")
            assert state[field] == expected
    for context in range(24):
        state = describe_ownership(0, context)
        assert state["clamp"] == ("VC" if context & 1 else "CC")
        assert state["stimulus"] == ("custom" if context & 2 else "built-in")
        assert state["vc_backend"] == ("active" if context & 4 else "passive")
        assert state["vc_pathway"] == ("holding+input", "direct", "step")[context >> 3]


def test_invalid_frames():
    for frame in (ownership_frame(mask=0x1000), ownership_frame(context=24),
                  ownership_frame(context=32), ownership_frame()[:-1]):
        assert decode_ownership_status(frame) is None
    bad = bytearray(ownership_frame())
    bad[-1] ^= 1
    assert decode_ownership_status(bad) is None


def test_mixed_fragmented_stream():
    payload = struct.pack("<8h", -6500, 1, 0x58AA, -6400, 0, -6300, 0, 1)
    cc = b"\xaa\x55" + payload
    vc = b"\xaa\x56" + payload + struct.pack("<h", -7000)
    fake = fake_manager()
    stream = cc + ownership_frame(9, 0xA55, 3) + indicator_frame() + vc + ownership_frame(10, 0, 0)
    for byte in stream:
        fake._buffer.append(byte)
        SerialPortManager.read_and_process_data(fake)
    assert not fake._buffer
    assert [c.args for c in fake.ownership_status_received.emit.call_args_list] == [(9, 0xA55, 3), (10, 0, 0)]
    fake.indicator_status_received.emit.assert_called_once_with(5, True, True)
    assert fake.sample_received.emit.call_count == 2
    assert fake.sample_received.emit.call_args_list[1].args[1] == -70.0
    assert fake.data_received.emit.call_count == 2
    assert len(fake._data_buffer) == 2
    fake.error_occurred.emit.assert_not_called()


def test_invalid_status_followed_by_sample():
    fake = fake_manager()
    bad = bytearray(ownership_frame())
    bad[-1] ^= 1
    fake._buffer.extend(b"garbage" + bad + b"\xaa\x55" + struct.pack("<8h", *range(7), 1))
    SerialPortManager.read_and_process_data(fake)
    fake.ownership_status_received.emit.assert_not_called()
    fake.data_received.emit.assert_called_once()
    fake.error_occurred.emit.assert_not_called()
    assert not fake._buffer
