"""Detection, review and measurement of individual stimulus steps."""

from dataclasses import dataclass, replace

import numpy as np

from spikeling_gui.stimulus_schedule import VOLTAGE_RANGE

from .translation import AnalysisError
from .recording import trigger_onsets


@dataclass(frozen=True)
class Step:
    number: int
    onset_ms: float
    offset_ms: float
    amplitude: float | None
    series: int | None
    position: int | None
    preceding_off_ms: float | None = None
    issue: str = ""
    nominal_duration_ms: float | None = None

    @property
    def grouping_duration_ms(self):
        if self.nominal_duration_ms is not None:
            return self.nominal_duration_ms
        return self.offset_ms - self.onset_ms


@dataclass(frozen=True)
class Sweep:
    step: Step
    baseline_start_ms: float
    recovery_end_ms: float
    baseline_clipped: bool
    recovery_clipped: bool


def detect_steps(recording, baseline, tolerance, minimum_ms, expected_ms=None):
    """Detect plateaux departing from the stated baseline in either direction."""
    signal = recording.stimulus
    time = recording.time_ms
    interval = recording.nominal_step_ms
    delta = signal - baseline
    state = np.where(delta > tolerance, 1, np.where(delta < -tolerance, -1, 0))
    state[~np.isfinite(signal)] = 2
    onsets = trigger_onsets(recording)
    changes = np.flatnonzero((state[1:] != state[:-1]) | recording.gap_before[1:]) + 1
    boundaries = np.unique(np.r_[0, changes, onsets, len(time)])
    starts = set(onsets)
    candidates = []
    positions = {}
    for start, stop in zip(boundaries[:-1], boundaries[1:]):
        if state[start] not in (-1, 1):
            continue
        start_known = start in starts or (
            start > 0 and state[start - 1] == 0 and not recording.gap_before[start]
        )
        stop_known = stop < len(time) and state[stop] == 0 and not recording.gap_before[stop]
        onset = float(time[start])
        offset = float(time[stop] if stop_known else time[stop - 1] + interval)
        duration = offset - onset
        epsilon = interval * 1e-6
        if duration + epsilon < minimum_ms and start_known and stop_known:
            continue
        amplitude = float(np.median(delta[start:stop]))
        series_index = int(np.searchsorted(onsets, start, side="right"))
        positions[series_index] = positions.get(series_index, 0) + 1
        issue = ""
        if not start_known or not stop_known:
            issue = "Incomplete or unobserved edge"
        elif np.ptp(delta[start:stop]) > 2 * tolerance:
            issue = "Stimulus is not a stable plateau"
        elif expected_ms is not None and abs(duration - expected_ms) > interval + epsilon:
            issue = "Duration differs from expected"
        candidates.append(Step(
            len(candidates) + 1, onset, offset, amplitude, series_index or None,
            positions[series_index] if series_index else None, issue=issue,
        ))
    return with_preceding_intervals(candidates)


def scheduled_steps(recording, baseline, tolerance, minimum_ms, expected_ms, *, voltage=False):
    """Measure recorded steps using the saved schedule and nearby stimulus edges."""
    channels = recording.extra_channels
    direct = voltage and "voltage_step_onset" in channels
    prefix = "voltage_" if direct else ""
    onset_key, level_key, duration_key = (prefix + key for key in ("step_onset", "step_level", "step_duration"))
    if not all(key in channels for key in (onset_key, level_key, duration_key)):
        return None
    starts = np.flatnonzero(channels[onset_key] == 1)
    if not len(starts):
        return None

    time = recording.time_ms
    period = recording.nominal_step_ms
    signal = channels["command_voltage"] if direct else recording.stimulus
    active = np.isfinite(signal) & (np.abs(signal - baseline) > tolerance)
    changes = np.diff(np.r_[False, active, False].astype(np.int8))
    rises = np.flatnonzero(changes == 1)
    falls = np.flatnonzero(changes == -1)
    rise_times = time[rises]
    triggers = (np.flatnonzero(channels["voltage_loop_start"] == 1)
                if direct and "voltage_loop_start" in channels else trigger_onsets(recording))
    steps = []
    positions = {}
    for scheduled, limit in zip(starts, np.r_[starts[1:], len(time)]):
        level = channels[level_key][scheduled]
        count = channels[duration_key][scheduled]
        low, high = VOLTAGE_RANGE if direct else (-100, 100)
        if (not low <= level <= high or not np.isfinite(count)
                or count < 1 or count != int(count)):
            continue
        duration = float(count * period)
        if duration + period * 1e-6 < minimum_ms:
            continue
        if expected_ms is not None and abs(duration - expected_ms) > period + period * 1e-6:
            continue

        # A transition from baseline can refine the host/emulator timestamp.
        # Baseline-level steps and steps without a distinct edge use the schedule.
        start = scheduled
        delta = float(level - baseline)
        if not direct and abs(delta) > tolerance:
            nearby = np.searchsorted(rise_times, [time[scheduled] - 2, time[scheduled] + 2],
                                     side="left")
            for rise, fall in zip(rises[nearby[0]:nearby[1]], falls[nearby[0]:nearby[1]]):
                if rise >= limit:
                    continue
                if abs((fall - rise) * period - duration) > 3:
                    continue
                observed = np.median(signal[rise:fall]) - baseline
                if abs(observed - delta) <= max(tolerance, 0.5):
                    start = rise
                    break

        onset = float(time[start])
        offset = onset + duration
        planned_end = time[scheduled] + duration
        left, right = sample_bounds(recording, onset, offset)
        issue = ""
        if (planned_end > time[limit - 1] + period * 1.000001
                or offset > time[limit - 1] + period * 1.000001
                or not window_available(recording, left, right, signal)):
            issue = "Incomplete scheduled step or missing data"
        elif direct and not np.allclose(signal[left:right], level, atol=0.005, rtol=0):
            issue = "Recorded command differs from scheduled voltage"
        series = int(np.searchsorted(triggers, scheduled, side="right"))
        positions[series] = positions.get(series, 0) + 1
        steps.append(Step(len(steps) + 1, onset, offset, delta, series or None,
                          positions[series], issue=issue, nominal_duration_ms=duration))
    return with_preceding_intervals(steps)


def manual_steps(recording, baseline, first_offset, on_ms, off_ms, count, anchor, pause):
    """Repeat the entered schedule at cycle markers or an explicit first anchor."""
    time = recording.time_ms
    interval = recording.nominal_step_ms
    tolerance = interval * 1e-6
    recording_end = time[-1] + interval
    onsets = trigger_onsets(recording)
    if onsets.size:
        anchors = time[onsets]
    else:
        if not time[0] <= anchor < recording_end:
            raise AnalysisError("First series anchor must lie within the recording.")
        period = first_offset + (on_ms + off_ms) * count + pause
        series_count = int(np.ceil((recording_end - anchor) / period))
        if series_count * count > len(time) * 2:
            raise AnalysisError("The entered schedule is shorter than the sampling interval.")
        anchors = anchor + np.arange(series_count) * period
    if on_ms < interval - tolerance:
        raise AnalysisError("Step on-time must cover at least one sample.")
    candidates = []
    for series, base in enumerate(anchors, 1):
        next_anchor = anchors[series] if series < len(anchors) else recording_end
        for position in range(1, count + 1):
            onset = float(base + first_offset + (position - 1) * (on_ms + off_ms))
            if onset >= next_anchor - tolerance:
                break
            offset = onset + on_ms
            left, right = sample_bounds(recording, onset, offset)
            samples = recording.stimulus[left:right]
            complete = offset <= next_anchor + tolerance and onset >= time[0] - tolerance
            issue = ""
            if not complete or not window_available(recording, left, right, recording.stimulus):
                issue = "Incomplete step or missing data"
            amplitude = float(np.median(samples) - baseline) if samples.size and np.isfinite(samples).all() else None
            candidates.append(Step(
                len(candidates) + 1, onset, offset, amplitude, series, position, issue=issue,
            ))
    return with_preceding_intervals(candidates)


def with_preceding_intervals(steps):
    result = []
    previous = None
    for step in steps:
        interval = None
        if previous is not None and not previous.issue:
            interval = max(0.0, step.onset_ms - previous.offset_ms)
        result.append(replace(step, preceding_off_ms=interval))
        previous = step
    return result


def review_windows(recording, steps, pre_ms, post_ms):
    time = recording.time_ms
    end = time[-1] + recording.nominal_step_ms
    epsilon = recording.nominal_step_ms * 1e-6
    sweeps = []
    for index, step in enumerate(steps):
        earlier = steps[index - 1].offset_ms if index else time[0]
        later = steps[index + 1].onset_ms if index + 1 < len(steps) else end
        desired_start = step.onset_ms - pre_ms
        desired_end = step.offset_ms + post_ms
        start = min(step.onset_ms, max(time[0], earlier, desired_start))
        stop = max(step.offset_ms, min(end, later, desired_end))
        sweeps.append(Sweep(
            step, start, stop, start > desired_start + epsilon, stop < desired_end - epsilon,
        ))
    return sweeps


def sample_bounds(recording, start, end):
    # A tiny tolerance keeps boundaries stable when manual timing is added to
    # decimal CSV timestamps. Active windows include onset and exclude offset.
    eps = recording.nominal_step_ms * 1e-6
    return tuple(np.searchsorted(recording.time_ms, [start - eps, end - eps]))


def command_windows(recording, sweep, command, *, baseline_start=None, settled=False):
    """Get measured holding and active command samples for a reviewed sweep."""
    step = sweep.step
    start = sweep.baseline_start_ms if baseline_start is None else baseline_start
    left, on = sample_bounds(recording, start, step.onset_ms)
    _, stop = sample_bounds(recording, step.onset_ms, step.offset_ms)
    if not (window_available(recording, left, on, command)
            and window_available(recording, on, stop, command)):
        return None
    before, active = command[left:on], command[on:stop]
    if settled and step.nominal_duration_ms is not None and (recording.acquisition or {}).get("source") == "board":
        # The board filters edges and the preceding step can extend into the baseline.
        baseline_trim = len(before) // 4
        active_trim = len(active) // 4
        before = before[baseline_trim:len(before) - baseline_trim]
        active = active[active_trim:len(active) - active_trim]
    return before, active


def window_available(recording, left, right, signal):
    return (
        right > left and np.isfinite(signal[left:right]).all()
        and not recording.gap_before[left:right].any()
        and (right == len(signal) or not recording.gap_before[right])
    )


def measure_sweep(recording, sweep, neuron, signal, spikes, late_ms):
    step = sweep.step
    lo, hi = sample_bounds(recording, step.onset_ms, step.offset_ms)
    baseline_lo, _ = sample_bounds(recording, sweep.baseline_start_ms, step.onset_ms)
    late_start = max(step.onset_ms, step.offset_ms - late_ms)
    late_lo, _ = sample_bounds(recording, late_start, step.offset_ms)
    metrics = {}
    if step.issue:
        return metrics
    if window_available(recording, baseline_lo, lo, signal):
        metrics["baseline"] = float(np.mean(signal[baseline_lo:lo]))
    if window_available(recording, lo, hi, signal):
        active = signal[lo:hi]
        if "baseline" in metrics:
            changes = active - metrics["baseline"]
            metrics["peak"] = float(changes[np.argmax(np.abs(changes))])
            metrics["peak_inward"] = float(np.min(changes))
            metrics["peak_outward"] = float(np.max(changes))
        if window_available(recording, late_lo, hi, signal):
            metrics["late"] = float(np.mean(signal[late_lo:hi]))
    if spikes is not None and window_available(recording, lo, hi, recording.voltage[neuron]):
        events = spikes.indices[neuron]
        first, last = np.searchsorted(events, [lo, hi])
        count = int(last - first)
        metrics["count"] = count
        metrics["rate"] = count * 1000 / (step.offset_ms - step.onset_ms)
        if count:
            metrics["latency"] = max(0.0, float(recording.time_ms[events[first]] - step.onset_ms))
    return metrics


def matching_sweeps(sweeps, selected, amplitude_tolerance, time_tolerance):
    """Return the selected condition's amplitude and duration group."""
    step = selected.step
    return [
        candidate for candidate in sweeps
        if step.amplitude is not None and candidate.step.amplitude is not None
        and abs(candidate.step.amplitude - step.amplitude) <= amplitude_tolerance
        and abs(
            candidate.step.grouping_duration_ms - step.grouping_duration_ms
        ) <= time_tolerance
    ]
