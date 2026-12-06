"""Phase 3F.1 binary indicator status and stream isolation tests."""
import struct
from collections import deque
from types import SimpleNamespace
from unittest.mock import Mock

from PySide6.QtCore import QMutex
from spikeling_gui.hardware.serial_manager import (
    SerialPortManager, indicator_status_crc, decode_indicator_status,
)


def status_frame(request=7, flags=3):
    payload = bytes((1, request, flags))
    return b"\xaa\x57" + payload + bytes((indicator_status_crc(payload),))


def fake_manager():
    return SimpleNamespace(_buffer=bytearray(), _mutex=QMutex(),
                           _data_buffer=deque(), _last_valid_data=None,
                           indicator_status_received=Mock(), sample_received=Mock(),
                           data_received=Mock(), error_occurred=Mock())


def test_crc_and_validated_status():
    assert indicator_status_crc(b"123456789") == 0xF4
    for flags in range(4):
        assert decode_indicator_status(status_frame(255, flags)) == (255, bool(flags & 1), bool(flags & 2))
    bad = bytearray(status_frame())
    bad[-1] ^= 1
    assert decode_indicator_status(bytes(bad)) is None
    assert decode_indicator_status(status_frame(flags=4)) is None
    assert decode_indicator_status(status_frame()[:5]) is None


def test_fragmented_mixed_stream_isolation():
    # Include a header-like byte pair inside an intact scientific payload.
    payload = struct.pack("<8h", -6500, 1, 0x57AA, -6400, 0, -6300, 0, 1)
    cc = b"\xaa\x55" + payload
    vc = b"\xaa\x56" + payload + struct.pack("<h", -7000)
    fake = fake_manager()
    stream = cc + status_frame(4, 1) + vc + status_frame(5, 2)
    for byte in stream:
        fake._buffer.append(byte)
        SerialPortManager.read_and_process_data(fake)
    assert len(fake._buffer) == 0
    assert fake.data_received.emit.call_count == 2
    assert fake.sample_received.emit.call_args_list[0].args[1] is None
    assert fake.sample_received.emit.call_args_list[1].args[1] == -70.0
    assert [c.args for c in fake.indicator_status_received.emit.call_args_list] == [(4, True, False), (5, False, True)]
    assert len(fake._data_buffer) == 2
    fake.error_occurred.emit.assert_not_called()


def test_bad_status_does_not_swallow_following_sample():
    fake = fake_manager()
    bad = bytearray(status_frame())
    bad[-1] ^= 1
    fake._buffer.extend(b"garbage" + bad + b"\xaa\x55" + struct.pack("<8h", *range(7), 1))
    SerialPortManager.read_and_process_data(fake)
    fake.indicator_status_received.emit.assert_not_called()
    assert fake.data_received.emit.call_count == 1
    assert not fake._buffer
    fake.error_occurred.emit.assert_not_called()
