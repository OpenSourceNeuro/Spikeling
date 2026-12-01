"""Independent CC spike timing and isolated rectangular-step example.

Keep inspect_recording.py beside this script. This is a conservative teaching
example, not a replacement for GUI protocol reconstruction or sweep review.
"""
import argparse
import json
from pathlib import Path

from inspect_recording import load_recording, TIME, STIM, VM
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

COMMAND = "Command current (a.u.)"
EVENT_COLS = ["sample_index", "time_ms", "preceding_isi_ms", "reciprocal_isi_hz"]
STEP_COLS = ["step", "onset_ms", "offset_ms", "input_level", "active_samples",
             "duration_ms", "spike_count", "rate_hz", "first_latency_ms",
             "baseline_vm_mv", "peak_change_mv", "mean_active_vm_mv",
             "status", "alignment_status"]
GROUP_COLS = ["group", "input_level", "active_samples", "duration_ms", "steps",
              "mean_rate_hz", "sd_rate_hz", "response_fraction", "aligned_steps"]
AVG_COLS = ["group", "input_level", "active_samples", "relative_time_ms",
            "mean_vm_mv", "sd_vm_mv", "contributing_steps"]


def spike_timing(t, vm, gaps, threshold):
    """GUI-style upward crossings, timestamped at the later sample."""
    edges = np.isfinite(vm[:-1]) & np.isfinite(vm[1:]) & ~gaps[1:]
    ids = np.flatnonzero(edges & (vm[:-1] <= threshold) & (vm[1:] > threshold)) + 1
    rows = []
    last = None
    for i in ids:
        isi = float(t[i] - t[last]) if last is not None and edges[last:i].all() else None
        rows.append((int(i), float(t[i]), isi, 1000 / isi if isi is not None else None))
        last = i
    return ids, pd.DataFrame(rows, columns=EVENT_COLS)


def analyse(frame, gaps, summary, *, threshold=-20., axis="stimulus",
            baseline=0., tolerance=.05, pre_ms=10., post_ms=20.):
    """Measure complete isolated steps; do not interpolate or bridge gaps."""
    if summary["clamp_mode"] != "CC":
        raise ValueError("This introductory spike/step example requires current clamp")
    if not all(np.isfinite(v) for v in (threshold, baseline, tolerance, pre_ms, post_ms)):
        raise ValueError("Settings must be finite")
    if tolerance <= 0 or pre_ms <= 0 or post_ms < 0:
        raise ValueError("Require positive tolerance and pre-window, nonnegative post-window")
    if axis not in ("stimulus", "command-current"):
        raise ValueError("Unknown input axis")
    column = STIM if axis == "stimulus" else COMMAND
    if column not in frame:
        raise ValueError(f"Missing {column}; do not substitute total current for command current")
    x = pd.to_numeric(frame[column], errors="raise").to_numpy(dtype=float)
    if np.isinf(x).any():
        raise ValueError(f"Infinite values in {column}")
    t, vm = (frame[c].to_numpy(dtype=float) for c in (TIME, VM[0]))
    dt = summary["median_interval_ms"]
    pre = max(1, int(np.floor(pre_ms / dt + .5)))
    post = int(np.floor(post_ms / dt + .5))
    if pre > len(t) or post > len(t):
        raise ValueError("Requested window exceeds recording length")
    ids, events = spike_timing(t, vm, gaps, threshold)
    # Classify positive/negative departures, baseline and missing input.
    state = np.where(~np.isfinite(x), 2, np.where(x > baseline + tolerance, 1,
                     np.where(x < baseline - tolerance, -1, 0)))
    cuts = np.r_[0, np.flatnonzero((state[1:] != state[:-1]) | gaps[1:]) + 1, len(t)]
    rows, aligned = [], {}

    def regular(lo, hi):
        # Verify the actual grid, not just absence of a flagged gap.
        if lo < 0 or hi > len(t) or hi <= lo:
            return False
        clock = t[lo:hi]
        return (not gaps[lo+1:hi].any() and
                np.allclose(clock - clock[0], np.arange(len(clock))*dt,
                            rtol=0, atol=max(1e-8, .01*dt)))

    for lo, hi in zip(cuts[:-1], cuts[1:]):
        if state[lo] not in (-1, 1):
            continue
        count = int(hi-lo)
        level = float(np.median(x[lo:hi]))
        row = dict(step=len(rows)+1, onset_ms=float(t[lo]),
                   offset_ms=float(t[hi]) if hi < len(t) else None,
                   input_level=level, active_samples=count,
                   duration_ms=None, spike_count=None, rate_hz=None,
                   first_latency_ms=None, baseline_vm_mv=None, peak_change_mv=None,
                   mean_active_vm_mv=None, status="included", alignment_status="not eligible")
        rows.append(row)
        if lo == 0 or hi == len(t) or state[lo-1] != 0 or state[hi] != 0 or gaps[lo] or gaps[hi]:
            row["status"] = "incomplete or interrupted step"
            continue
        if np.ptp(x[lo:hi]) > 2*tolerance + 1e-9:
            row["status"] = "unstable input plateau"
            continue
        if not regular(lo-pre, hi+1) or not np.all(state[lo-pre:lo] == 0):
            row["status"] = "unsupported pre-window or irregular time grid"
            continue
        if not np.isfinite(vm[lo-pre:hi]).all():
            row["status"] = "missing voltage in baseline or active window"
            continue
        duration = float(t[hi]-t[lo])
        selected = ids[(ids >= lo) & (ids < hi)]
        b = float(np.mean(vm[lo-pre:lo]))
        delta = vm[lo:hi] - b
        row.update(duration_ms=duration, spike_count=len(selected), rate_hz=len(selected)*1000/duration,
                   first_latency_ms=float(t[selected[0]]-t[lo]) if len(selected) else None,
                   baseline_vm_mv=b, peak_change_mv=float(delta[np.argmax(np.abs(delta))]),
                   mean_active_vm_mv=float(np.mean(vm[lo:hi])))
        if (regular(lo-pre, hi+post) and np.all(state[hi:hi+post] == 0)
                and np.isfinite(vm[lo-pre:hi+post]).all()):
            aligned[row["step"]] = vm[lo-pre:hi+post].copy()
            row["alignment_status"] = "included"
        else:
            row["alignment_status"] = "unsupported or nonbaseline recovery window"

    # Group by exact sample duration and bounded level span; no chaining.
    groups = []
    for row in sorted((r for r in rows if r["status"] == "included"),
                      key=lambda r: (r["active_samples"], r["input_level"], r["step"])):
        if (not groups or groups[-1][0]["active_samples"] != row["active_samples"]
                or row["input_level"] - groups[-1][0]["input_level"] > tolerance + 1e-9):
            groups.append([])
        groups[-1].append(row)
    summaries, average_rows = [], []
    for number, group in enumerate(groups, 1):
        rate = np.array([r["rate_hz"] for r in group])
        level = float(np.mean([r["input_level"] for r in group]))
        n = group[0]["active_samples"]
        traces = [aligned[r["step"]] for r in group if r["step"] in aligned]
        summaries.append(dict(group=number, input_level=level, active_samples=n,
                              duration_ms=float(np.mean([r["duration_ms"] for r in group])),
                              steps=len(group), mean_rate_hz=float(rate.mean()),
                              sd_rate_hz=float(rate.std(ddof=1)) if len(rate)>1 else None,
                              response_fraction=float(np.mean(rate>0)), aligned_steps=len(traces)))
        if traces:
            arr = np.stack(traces)
            mean = arr.mean(axis=0)
            sd = arr.std(axis=0, ddof=1) if len(arr)>1 else np.full(len(mean), np.nan)
            for i, (m, s) in enumerate(zip(mean, sd)):
                average_rows.append((number, level, n, (i-pre)*dt, m, s, len(arr)))
    settings = dict(threshold_mv=threshold, input_column=column, input_baseline=baseline,
                    input_tolerance=tolerance, requested_pre_ms=pre_ms, requested_post_ms=post_ms,
                    pre_samples=pre, post_samples=post, grid_tolerance_ms=max(1e-8,.01*dt),
                    event_rule="previous <= threshold and current > threshold; finite adjacent Vm, no gap",
                    recorded_spike_count=len(ids), included_steps=sum(r["status"]=="included" for r in rows),
                    candidate_steps=len(rows), aligned_steps=len(aligned))
    return (events, pd.DataFrame(rows, columns=STEP_COLS),
            pd.DataFrame(summaries, columns=GROUP_COLS),
            pd.DataFrame(average_rows, columns=AVG_COLS), settings)


def plot_results(groups, averages, settings, path):
    fig, axes = plt.subplots(2, 1, figsize=(9, 7), constrained_layout=True)
    for n, rows in groups.groupby("active_samples"):
        axes[0].plot(rows.input_level, rows.mean_rate_hz, "o-", label=f"{n} active samples")
    for n, rows in averages.groupby("group"):
        axes[1].plot(rows.relative_time_ms, rows.mean_vm_mv,
                     label=f"Group {n}: {rows.input_level.iloc[0]:g}")
    axes[0].set(xlabel=settings["input_column"], ylabel="Mean active spike rate (Hz)")
    axes[1].set(xlabel="Time from step onset (ms)", ylabel="Mean Vm (mV)")
    for ax in axes:
        ax.grid(alpha=.2)
        if ax.lines:
            ax.legend()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("recording", type=Path)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--threshold", type=float, default=-20.)
    p.add_argument("--axis", choices=("stimulus", "command-current"), default="stimulus")
    p.add_argument("--baseline", type=float, default=0.)
    p.add_argument("--tolerance", type=float, default=.05)
    p.add_argument("--pre-ms", type=float, default=10.)
    p.add_argument("--post-ms", type=float, default=20.)
    args = p.parse_args()
    frame, gaps, summary = load_recording(args.recording)
    events, steps, groups, averages, settings = analyse(
        frame, gaps, summary, threshold=args.threshold, axis=args.axis,
        baseline=args.baseline, tolerance=args.tolerance, pre_ms=args.pre_ms, post_ms=args.post_ms)
    args.output.mkdir(parents=True, exist_ok=False)
    for name, table in zip(("spikes", "steps", "step_summary", "aligned_means"),
                           (events, steps, groups, averages)):
        table.to_csv(args.output / f"{name}.csv", index=False)
    plot_results(groups, averages, settings, args.output / "responses.png")
    provenance = {"recording": summary, "analysis": "standalone CC steps v1", "settings": settings}
    (args.output / "provenance.json").write_text(json.dumps(provenance, indent=2, allow_nan=False)+"\n", encoding="utf-8")
    print(json.dumps(settings, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
