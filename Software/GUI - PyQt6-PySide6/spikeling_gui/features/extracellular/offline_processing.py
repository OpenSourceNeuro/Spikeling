"""Deterministic offline referencing and causal filtering of saved broadband."""
from dataclasses import dataclass
from math import ceil, isfinite, log

import numpy as np
from scipy.signal import butter, iirnotch, sos2zpk, sosfilt, tf2sos

from .acquisition import CONTACTS
from .session_reader import SessionReader

ALGORITHM = "spikeling-extracellular-offline-v2"
NOTCH_Q = 30.0
MAX_ANALYSIS_ROWS = 40_000
WARMUP_MS = 10.0
POLE_DECAY = 0.01


class ProcessingError(ValueError):
    def __init__(self, template, *values):
        super().__init__(template.format(*values))
        self.template = template
        self.values = values


def contacts_valid(contacts, minimum):
    return (isinstance(contacts, tuple) and len(contacts) >= minimum
            and contacts == tuple(contact for contact in CONTACTS if contact in contacts))


@dataclass(frozen=True)
class Processing:
    reference: str = "none"
    reference_contacts: tuple = CONTACTS
    bandpass: tuple | None = (300.0, 3000.0)

    notch_hz: int | None = None

    def validate_reference(self):
        if self.reference == "single" and not (
            contacts_valid(self.reference_contacts, 1) and len(self.reference_contacts) == 1
        ):
            raise ValueError("Choose one reference contact.")
        if self.reference == "car" and not contacts_valid(self.reference_contacts, 2):
            raise ValueError("CAR requires at least two distinct reference contacts in E1–E4 order.")
        if self.reference not in ("none", "car", "single"):
            raise ValueError("Choose a supported reference method.")

    def design(self, rate):
        self.validate_reference()
        sections = []
        if self.notch_hz is not None:
            if self.notch_hz not in (50, 60) or self.notch_hz >= rate / 2:
                raise ValueError("Choose 50 Hz or 60 Hz below the Nyquist frequency.")
            sections.append(tf2sos(*iirnotch(self.notch_hz, NOTCH_Q, fs=rate)))
        if self.bandpass is not None:
            low, high = self.bandpass
            if not (isfinite(low) and isfinite(high) and 0 < low < high < rate / 2):
                raise ProcessingError("Bandpass limits must satisfy 0 < low < high < {0:g} Hz.", rate / 2)
            sections.append(butter(3, self.bandpass, btype="bandpass", fs=rate, output="sos"))
        if not sections:
            return None
        sos = np.vstack(sections)
        if not np.isfinite(sos).all() or _pole_radius(sos) >= 1:
            raise ValueError("The selected filter cannot be represented as a stable causal filter.")
        return sos


def _pole_radius(sos):
    _, poles, _ = sos2zpk(sos)
    return float(np.max(np.abs(poles)))


def warmup_rows(sos, rate):
    """Use the Scope minimum and extend it for slowly settling filters."""
    if sos is None:
        return 0
    radius = _pole_radius(sos)
    settle = ceil(log(POLE_DECAY) / log(radius)) if radius > 0 else 0
    return max(ceil(WARMUP_MS * rate / 1000), settle)


@dataclass(frozen=True)
class ProcessedRun:
    first: int
    segment: int
    epoch: int
    tick: int
    clock: str
    time_ms: np.ndarray
    values_uV: np.ndarray
    native_available: np.ndarray
    warmup: int

    @property
    def end(self):
        return self.first + len(self.time_ms)


def apply_reference(values, config):
    """Return an independent array in µV, retaining the E1–E4 order."""
    values = np.asarray(values, dtype=np.float64)
    if values.ndim != 2 or values.shape[1] != len(CONTACTS) or not np.isfinite(values).all():
        raise ValueError("Expected finite samples in E1–E4 order.")
    config.validate_reference()
    if config.reference == "none":
        return values.copy()
    indices = [CONTACTS.index(contact) for contact in config.reference_contacts]
    return values - values[:, indices].mean(axis=1, keepdims=True)


def process_interval(reader, start, stop, config, cancel=None, digest=None):
    """Yield runs split at scientific boundaries, continuing across file chunks."""
    if not isinstance(reader, SessionReader):
        raise ValueError("Offline processing requires a validated broadband session.")
    if not reader.first_index <= start < stop <= reader.end_index or stop - start > MAX_ANALYSIS_ROWS:
        raise ProcessingError("Select 1–{0:,} accepted rows inside the session.", MAX_ANALYSIS_ROWS)
    rate = reader.manifest["nominal_model_rate_hz"]
    sos = config.design(rate)
    warmup = warmup_rows(sos, rate)
    parts, times, availability = [], [], []
    first_span = previous = None

    def complete():
        values = np.concatenate(parts)
        time = np.concatenate(times)
        native = np.concatenate(availability)
        for array in (values, time, native):
            array.setflags(write=False)
        return ProcessedRun(first_span["first_index"], first_span["segment"], first_span["epoch"],
                            first_span["first_tick"], first_span["clock"], time, values, native,
                            min(warmup, len(time)))

    for first, _, time, values, spans in reader.iter_interval("broadband", start, stop, with_spans=True):
        if digest is not None:
            digest.update(values.astype("<f8", copy=False).tobytes(order="C"))
        for span in spans:
            if cancel is not None and cancel.is_set():
                return
            if previous is None or not _continuous(previous, span):
                if previous is not None:
                    yield complete()
                parts, times, availability = [], [], []
                first_span = span
                zi = None if sos is None else np.zeros((len(sos), 2, len(CONTACTS)))
            offset = span["first_index"] - first
            section = slice(offset, offset + span["count"])
            signal = apply_reference(values[section], config)
            if sos is not None:
                signal, zi = sosfilt(sos, signal, axis=0, zi=zi)
            parts.append(signal)
            times.append(time[section])
            availability.append(np.broadcast_to(span["native_available"], (len(signal), 3)))
            previous = span
    if previous is not None:
        yield complete()


def _continuous(previous, following):
    return (previous["first_index"] + previous["count"] == following["first_index"]
            and previous["first_tick"] + previous["count"] == following["first_tick"]
            and all(previous[key] == following[key] for key in ("segment", "epoch", "clock")))
