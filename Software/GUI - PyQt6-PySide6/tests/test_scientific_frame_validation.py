"""Defensive scientific validation without claiming stream integrity."""

from collections import deque
from types import SimpleNamespace
from unittest.mock import Mock
import struct

import pytest
from PySide6.QtCore import QMutex

from spikeling_gui.hardware.serial_manager import (
    SerialPortManager,
    indicator_status_crc,
)

from spikeling_gui.recording_metadata import RecordingMetadata


def manager():
    return SimpleNamespace(
        _buffer=bytearray(),
        _mutex=QMutex(),
        _data_buffer=deque(),
        _last_valid_data=None,
        scientific_candidates_rejected=0,
        indicator_status_received=Mock(),
        ownership_status_received=Mock(),
        pharm_status_received=Mock(),
        numerical_status_received=Mock(),
        acquisition_diagnostics_received=Mock(),
        sample_received=Mock(),
        data_received=Mock(),
        error_occurred=Mock(),
    )


def frame(vm=-6500, trigger=1, extended=False, values=None):
    if values is None:
        values = (vm, 0, 0, -6500, 0, -6500, 0)

    payload = struct.pack("<8h", *values, trigger)

    if extended:
        return b"\xaa\x56" + payload + struct.pack("<h", -7000)

    return b"\xaa\x55" + payload


def decode(m, data):
    m._buffer.extend(data)
    return SerialPortManager.read_and_process_data(m)


@pytest.mark.parametrize("trigger", [0, 1])
@pytest.mark.parametrize("extended", [False, True])
def test_valid_trigger_preserved(trigger, extended):
    m = manager()

    decode(m, frame(trigger=trigger, extended=extended))

    assert len(m._data_buffer) == 1
    assert m._data_buffer[0][-1] == trigger
    assert m.scientific_candidates_rejected == 0

    expected_command = -70.0 if extended else None

    assert (
        m.sample_received.emit.call_args.args[1]
        == expected_command
    )

    m.error_occurred.emit.assert_not_called()


@pytest.mark.parametrize("trigger", [-32768, -1, 2, 32767])
@pytest.mark.parametrize("extended", [False, True])
def test_invalid_trigger_rejected(trigger, extended):
    m = manager()

    decode(
        m,
        frame(trigger=trigger, extended=extended)
        + frame(-5500),
    )

    assert m.scientific_candidates_rejected == 1
    assert len(m._data_buffer) == 1
    assert m._data_buffer[0][0] == -55.0

    m.sample_received.emit.assert_called_once()
    m.data_received.emit.assert_called_once()
    m.error_occurred.emit.assert_called_once()


def test_original_truncation_fault_recovered():
    m = manager()

    a = frame(-6500)
    b = frame(-5500)
    c = frame(-4500)

    decode(m, a[:-1] + b + c)

    assert [sample[0] for sample in m._data_buffer] == [
        -55.0, -45.0
    ]
    assert m.scientific_candidates_rejected == 1
    assert all(
        sample[-1] in (0, 1)
        for sample in m._data_buffer
    )


@pytest.mark.parametrize("extended", [False, True])
def test_fragmented_valid_frame(extended):
    m = manager()
    packet = frame(extended=extended)

    for value in packet:
        decode(m, bytes((value,)))

    assert len(m._data_buffer) == 1
    assert m.scientific_candidates_rejected == 0
    assert not m._buffer

    m.error_occurred.emit.assert_not_called()


@pytest.mark.parametrize("extreme", [-32768, 32767])
def test_other_signed_int16_fields_are_not_restricted(extreme):
    m = manager()

    decode(m, frame(values=(extreme,) * 7))

    assert len(m._data_buffer) == 1
    assert m._data_buffer[0][1] == float(extreme)
    assert m.scientific_candidates_rejected == 0


def test_header_like_bytes_inside_valid_payload():
    m = manager()

    values = (
        -6500, 0, 0x55AA, 0x56AA,
        0x57AA, 0x58AA, 0x59AA,
    )

    decode(m, frame(values=values))

    assert len(m._data_buffer) == 1
    assert m.scientific_candidates_rejected == 0

    m.sample_received.emit.assert_called_once()


def test_invalid_sample_followed_by_status_and_sample():
    m = manager()

    payload = bytes((1, 5, 3))
    status = (
        b"\xaa\x57"
        + payload
        + bytes((indicator_status_crc(payload),))
    )

    decode(
        m,
        frame(trigger=7) + status + frame(-5500),
    )

    assert len(m._data_buffer) == 1
    assert m.scientific_candidates_rejected == 1

    m.indicator_status_received.emit.assert_called_once_with(
        5, True, True
    )


def test_rejected_frame_does_not_replace_last_valid_sample():
    m = manager()

    decode(m, frame(-6500))
    original = list(m._last_valid_data)

    decode(m, frame(-5500, trigger=7))

    assert m._last_valid_data == original
    assert len(m._data_buffer) == 1
    assert m.scientific_candidates_rejected == 1


def test_rejection_counter_accumulates_across_reads():
    m = manager()

    decode(m, frame(trigger=7))
    decode(m, frame(trigger=8))
    decode(m, frame())

    assert m.scientific_candidates_rejected == 2
    assert len(m._data_buffer) == 1


def test_complete_frame_loss_remains_undetectable():
    m = manager()

    # The middle scientific frame is absent from the stream.
    decode(m, frame(-6500) + frame(-4500))

    assert len(m._data_buffer) == 2
    assert m.scientific_candidates_rejected == 0


def metadata():
    return RecordingMetadata(
        "board", "CC", 0.1,
        "nominal_sample_index",
        "board application unverified",
    )


@pytest.mark.parametrize("start,stop,delta", [
    (0, 0, 0),
    (10, 13, 3),
    (10, 9, None),
    (10, None, None),
])
def test_decoder_metadata_boundaries(start, stop, delta):
    m = metadata()

    assert m.begin_host_decoder_tracking(start)

    m.finish(
        "Stopped", 100,
        decoder_rejections=stop,
    )

    report = m.document(
        "checksum", 100, {}
    )["host_decoder_integrity"]

    assert report["rejected_candidate_delta"] == delta
    assert not report["continuity_verified"]
    assert not report["exact_missing_sample_count_known"]


def test_decoder_metadata_preserved_on_save_retry():
    m = metadata()

    m.begin_host_decoder_tracking(10)

    m.finish(
        "Connection lost", 100,
        decoder_rejections=12,
    )

    original = dict(m.host_decoder_integrity)

    assert not m.finish(
        "Stopped", 100,
        decoder_rejections=50,
    )

    assert m.host_decoder_integrity == original


def test_legacy_metadata_can_omit_decoder_tracking():
    m = metadata()
    m.finish("Stopped", 100)

    assert "host_decoder_integrity" not in m.document(
        "checksum", 100, {}
    )
