# SPDX-License-Identifier: GPL-3.0-or-later
"""Opt-in BDG/AA 5C diagnostic codec; no serial side effects.

The caller must integrate the frame into the existing multiplexed parser,
match requests to the current connection and handle timeout as unavailable.
Never treat counters as host-delivery acknowledgements or sample timestamps.
"""
from dataclasses import dataclass
import struct

HEADER = b"\xaa\x5c"
VERSION = 1
FIELDS = (
    "sample_full_return", "sample_zero_return", "sample_short_return",
    "status_full_return", "status_zero_return", "status_short_return",
    "status_capacity_skipped", "solver_omitted", "vc_periods_skipped",
    "syn1_counter_overflow", "syn2_counter_overflow",
)
PAYLOAD = struct.Struct("<11Q")
FRAME_SIZE = 5 + PAYLOAD.size


def crc8(data):
    crc = 0
    for byte in data:
        crc ^= byte
        for _ in range(8):
            crc = ((crc << 1) ^ (0x07 if crc & 0x80 else 0)) & 0xff
    return crc


def request_command(request_id):
    if type(request_id) is not int or not 0 <= request_id <= 255:
        raise ValueError("request ID must be an integer in [0, 255]")
    return f"BDG {request_id}\n"


@dataclass(frozen=True)
class AcquisitionSnapshot:
    request_id: int
    values: tuple

    def as_dict(self):
        return dict(zip(FIELDS, self.values))


def decode_frame(frame):
    """Decode one complete, CRC-validated frame or return None."""
    if (len(frame) != FRAME_SIZE or frame[:2] != HEADER or
            frame[2] != VERSION or crc8(frame[2:-1]) != frame[-1]):
        return None
    values = PAYLOAD.unpack_from(frame, 4)
    if any(v > 0xffffffff for v in values[-2:]):
        return None
    return AcquisitionSnapshot(frame[3], values)


def counter_delta(start, end):
    """Conditional deltas, only for snapshots known to share a boot/session.

    Return None on a counter decrease or saturation. Even monotonic values
    cannot prove that the board has not rebooted between observations.
    """
    limits = (0xffffffffffffffff,) * 9 + (0xffffffff,) * 2
    if any(b < a or b == limit for a, b, limit in zip(start.values, end.values, limits)):
        return None
    return dict(zip(FIELDS, (b-a for a, b in zip(start.values, end.values))))
