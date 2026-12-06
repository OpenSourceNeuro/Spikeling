"""Check that PHS responses never become scientific samples."""
import struct
from collections import deque
from types import SimpleNamespace
from unittest.mock import Mock

from PySide6.QtCore import QMutex
from spikeling_gui.hardware.serial_manager import (
    SerialPortManager, decode_pharm_status, indicator_status_crc,
)


def frame(receptor1=1, receptor2=2, flags=0xC3, gain1=125, gain2=-250):
    payload = struct.pack("<BBBBhh", 1, receptor1, receptor2, flags, gain1, gain2)
    check = 0
    for byte in payload:
        check ^= byte
    return b"\xaa\x59" + payload + bytes((check,))


def manager():
    return SimpleNamespace(_buffer=bytearray(), _mutex=QMutex(),
                           _data_buffer=deque(), _last_valid_data=None,
                           indicator_status_received=Mock(), ownership_status_received=Mock(),
                           pharm_status_received=Mock(), sample_received=Mock(),
                           data_received=Mock(), error_occurred=Mock())


def test_pharm_payload_and_flags():
    for r1 in range(3):
        for r2 in range(3):
            for flags in range(256):
                assert decode_pharm_status(frame(r1, r2, flags, -32768, 32767)) == (
                    r1, r2, flags, -327.68, 327.67)
    assert decode_pharm_status(frame()) == (1, 2, 0xC3, 1.25, -2.5)


def test_reject_invalid_pharm_status():
    bad = bytearray(frame())
    bad[-1] ^= 1
    assert decode_pharm_status(bad) is None
    assert decode_pharm_status(frame(3)) is None
    assert decode_pharm_status(frame()[:-1]) is None
    assert decode_pharm_status(b"\xaa\x56" + frame()[2:]) is None
    bad = bytearray(frame())
    bad[2] = 2
    bad[-1] ^= 3
    assert decode_pharm_status(bad) is None


def test_fragmented_mixed_stream():
    m = manager()
    # Include AA59 inside an intact scientific payload.
    payload = struct.pack("<8h", -6500, 1, 0x59AA, -6400, 0, -6300, 0, 1)
    cc = b"\xaa\x55" + payload
    vc = b"\xaa\x56" + payload + struct.pack("<h", -7000)
    indicator = bytes((1, 5, 3))
    ownership = struct.pack("<BBHB", 1, 9, 0xA55, 3)
    stream = (cc + frame() + b"\xaa\x57" + indicator + bytes((indicator_status_crc(indicator),))
              + vc + b"\xaa\x58" + ownership + bytes((indicator_status_crc(ownership),))
              + frame(0, 1, 0x40, 0, 100))
    for byte in stream:
        m._buffer.append(byte)
        SerialPortManager.read_and_process_data(m)
    assert not m._buffer
    assert [c.args for c in m.pharm_status_received.emit.call_args_list] == [
        (1, 2, 0xC3, 1.25, -2.5), (0, 1, 0x40, 0.0, 1.0)]
    m.indicator_status_received.emit.assert_called_once_with(5, True, True)
    m.ownership_status_received.emit.assert_called_once_with(9, 0xA55, 3)
    assert m.sample_received.emit.call_count == 2
    assert m.sample_received.emit.call_args_list[1].args[1] == -70.0
    assert len(m._data_buffer) == 2
    m.error_occurred.emit.assert_not_called()


def test_invalid_pharm_followed_by_sample():
    m = manager()
    bad = bytearray(frame())
    bad[-1] ^= 1
    m._buffer.extend(b"junk" + bad + b"\xaa\x55" + struct.pack("<8h", *range(7), 1))
    SerialPortManager.read_and_process_data(m)
    m.pharm_status_received.emit.assert_not_called()
    m.sample_received.emit.assert_called_once()
    m.error_occurred.emit.assert_not_called()
    assert not m._buffer
