"""Standalone teaching example for schema-2 Spikeling imaging recordings.

Uses optical camera frames, not model Vm, calcium or event flags, for analysis.
Model sample time and stimulus/trigger are used only for trial alignment.
"""
import argparse
import csv
from hashlib import sha256
from io import BytesIO, StringIO
import json
from pathlib import Path
import platform

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import scipy
from scipy.signal import find_peaks

F = tuple(f"F{i} (a.u.)" for i in range(1, 4))
DFF = tuple(f"DF/F0 {i} (%)" for i in range(1, 4))
FLAGS = tuple(f"Calcium event {i}" for i in range(1, 4))
SAMPLES = ("Time (ms)", "Stim", "Trigger", *(f"Vm{i} (mV)" for i in range(1, 4)),
           *(f"Ca{i} (uM)" for i in range(1, 4)), *F, "FrameIdx", "FrameTime (ms)", *FLAGS)
FRAMES = ("FrameIdx", "FrameTime (ms)", "NearestSampleIdx", *F, "SourceSampleTime (ms)", *DFF)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def numeric_csv(raw, columns):
    header = next(csv.reader(StringIO(raw.decode("utf-8-sig"))), [])
    require(len(set(header)) == len(header), "Duplicate CSV headers")
    table = pd.read_csv(BytesIO(raw))
    require(set(columns) <= set(table.columns), "Missing imaging CSV columns")
    values = table[list(columns)].apply(pd.to_numeric, errors="raise")
    require(not np.isinf(values.to_numpy(dtype=float)).any(), "Infinite CSV values")
    return values


def clock(table, name):
    t = table[name].to_numpy(dtype=float)
    require(np.isfinite(t).all() and np.all(np.diff(t) > 0), f"Invalid clock: {name}")
    return t


def indices(series, lower, upper):
    x = series.to_numpy(dtype=float)
    require(np.isfinite(x).all() and np.all(x == np.floor(x)) and
            np.all((x >= lower) & (x < upper)), "Invalid frame/sample indices")
    return x.astype(np.int64)


def gaps(t, interval):
    return np.r_[False, np.diff(t) > 1.5 * interval + 1e-8] if len(t) else np.zeros(0, bool)


def load_recording(path):
    """Return validated optical arrays, timing, stimulus and integrity summary."""
    path = Path(path)
    if path.name.endswith("_frames.csv"):
        path = path.with_name(path.name[:-11] + ".csv")
    elif path.name.endswith("_meta.json"):
        path = path.with_name(path.name[:-10] + ".csv")
    require(path.suffix.lower() == ".csv", "Choose a member of an imaging triplet")
    paths = (path, path.with_name(path.stem + "_frames.csv"), path.with_name(path.stem + "_meta.json"))
    raw = [p.read_bytes() for p in paths]
    digests = [sha256(b).hexdigest() for b in raw]
    meta = json.loads(raw[2])
    require(isinstance(meta, dict) and meta.get("schema_version") == 2, "Expected imaging schema 2")
    require(meta.get("source") in ("spikeling", "emulator"), "Unknown imaging acquisition source")
    rate = float(meta["imaging_params"]["frame_rate"])
    step = float(meta["sample_interval_ms_fallback"])
    require(np.isfinite([rate, step]).all() and min(rate, step) > 0, "Invalid nominal clocks")
    require(meta["columns"]["samples_csv"] == list(SAMPLES) and
            meta["columns"]["frames_csv"] == list(FRAMES), "Invalid schema column declarations")
    hashes = meta.get("file_sha256")
    if hashes is not None:
        require(isinstance(hashes, dict) and all(isinstance(hashes.get(k), str) and
                hashes[k].lower() == d for k, d in zip(("samples_csv", "frames_csv"), digests)),
                "CSV checksum mismatch or incomplete declared hashes")
    samples, frames = numeric_csv(raw[0], SAMPLES), numeric_csv(raw[1], FRAMES)
    ns, nf = len(samples), len(frames)
    require(ns >= 2 and nf >= 3, "Need at least two model samples and three acquired frames")
    require(meta.get("n_samples") == ns and meta.get("n_frames") == nf, "Metadata counts disagree")
    st, ft = clock(samples, "Time (ms)"), clock(frames, "FrameTime (ms)")
    fi = indices(frames["FrameIdx"], 0, nf)
    si = indices(frames["NearestSampleIdx"], 0, ns)
    held = indices(samples["FrameIdx"], -1, nf)
    require(np.array_equal(fi, np.arange(nf)) and np.all(np.diff(si) > 0), "Invalid frame ordering")
    require(np.allclose(frames["SourceSampleTime (ms)"], st[si], rtol=0, atol=1e-6) and
            np.array_equal(held[si], fi), "Frame/source cross-reference mismatch")
    associated = held >= 0
    require(np.allclose(samples.loc[associated, "FrameTime (ms)"], ft[held[associated]],
                        rtol=0, atol=1e-6), "Held frame timestamps disagree")
    require(np.isin(samples[list(FLAGS)].to_numpy(), [0, 1]).all(), "Invalid calcium event flags")
    sg, fg = gaps(st, step), gaps(ft, 1000 / rate)
    summary = {"input_sha256": dict(zip((p.name for p in paths), digests)),
               "declared_csv_hashes_verified": hashes is not None, "source": meta["source"],
               "indicator": meta.get("indicator_name"), "model_samples": ns, "camera_frames": nf,
               "nominal_frame_rate_hz": rate, "nominal_sample_interval_ms": step,
               "sample_gaps": int(sg.sum()), "frame_gaps": int(fg.sum()),
               "timing_interruptions": meta.get("timing_interruptions", [])}
    return (st, ft, samples["Stim"].to_numpy(), samples["Trigger"].to_numpy(), sg, fg,
            frames[list(F)].to_numpy(), frames[list(DFF)].to_numpy(), summary)


def segments(valid, gap_before):
    idx = np.flatnonzero(valid)
    return [p for p in np.split(idx, np.flatnonzero((np.diff(idx) != 1) |
                                                   gap_before[idx[1:]]) + 1) if p.size]


def analyse(recording, percentile=20., background=0., prominence=5., separation_ms=150.,
            pre_ms=100., post_ms=500., source="trigger", stim_threshold=0.):
    st, ft, stim, trigger, sg, fg, raw, recorded, summary = recording
    require(np.isfinite([percentile, background, prominence, separation_ms, pre_ms, post_ms,
                         stim_threshold]).all() and 0 <= percentile <= 100 and
            min(prominence, separation_ms, pre_ms) >= 0 and post_ms > 0, "Invalid analysis settings")
    require(source in ("trigger", "stimulus"), "Invalid anchor source")
    dt = 1000 / summary["nominal_frame_rate_hz"]
    before, after = int(np.floor(pre_ms / dt)), int(np.floor(post_ms / dt))
    require(3 <= before + after + 1 <= 20000, "Choose an alignment grid of 3–20,000 points")
    grid = np.arange(-before, after + 1) * dt
    anchor_signal = trigger if source == "trigger" else stim
    active = anchor_signal >= .5 if source == "trigger" else anchor_signal > stim_threshold
    edges = np.isfinite(anchor_signal[:-1]) & np.isfinite(anchor_signal[1:]) & ~sg[1:]
    anchors = st[np.flatnonzero(edges & ~active[:-1] & active[1:]) + 1]
    dff = np.full(raw.shape, np.nan)
    f0 = np.full(raw.shape, np.nan)
    events, trials, means, warnings = [], [], [], []
    for k in range(3):
        for idx in segments(np.isfinite(raw[:, k]), fg):
            corrected = raw[idx, k] - background
            base = float(np.percentile(corrected, percentile))
            if not np.isfinite(base) or base <= 1e-10:
                warnings.append(f"Channel {k+1}: nonpositive baseline; {len(idx)} frames excluded")
                continue
            f0[idx, k] = base
            y = 100 * (corrected - base) / base
            dff[idx, k] = y
            peaks, props = find_peaks(y, height=0, prominence=prominence)
            chosen = []
            for i in sorted(range(len(peaks)), key=lambda i: (-props["prominences"][i], peaks[i])):
                row = int(idx[peaks[i]])
                if all(abs(ft[row] - ft[other]) >= separation_ms for other, _ in chosen):
                    chosen.append((row, i))
            events.extend((k+1, row, ft[row], dff[row, k], props["prominences"][i])
                          for row, i in sorted(chosen))
        optical_runs = segments(np.isfinite(dff[:, k]), fg)
        model_runs = segments(np.isfinite(anchor_signal), sg)
        accepted = []
        for a in anchors:
            targets = a + grid
            # Require coverage of the entire requested window, not merely the rounded grid.
            start, stop = a - pre_ms, a + post_ms
            run = next((idx for idx in optical_runs if ft[idx[0]] <= start and ft[idx[-1]] >= stop), None)
            covered = any(st[idx[0]] <= start and st[idx[-1]] >= stop for idx in model_runs)
            valid = run is not None and covered
            trials.append((k+1, a, valid, "" if valid else "incomplete_or_interrupted_window"))
            if valid:
                accepted.append(np.interp(targets, ft[run], dff[run, k]))
        n = len(accepted)
        mean = np.mean(accepted, axis=0) if n else np.full(len(grid), np.nan)
        sd = np.std(accepted, axis=0, ddof=1) if n > 1 else np.full(len(grid), np.nan)
        means.extend(zip([k+1]*len(grid), grid, mean, sd, [n]*len(grid)))
    frames = pd.DataFrame({"FrameTime (ms)": ft, "gap_before": fg})
    for k in range(3):
        frames[F[k]], frames[DFF[k]] = raw[:, k], recorded[:, k]
        frames[f"F0 corrected {k+1} (a.u.)"] = f0[:, k]
        frames[f"Empirical DF/F0 {k+1} (%)"] = dff[:, k]
    return (frames, pd.DataFrame(events, columns=["neuron", "frame_index", "peak_ms", "peak_dff_percent", "prominence_pp"]),
            pd.DataFrame(trials, columns=["neuron", "anchor_ms", "included", "exclusion"]),
            pd.DataFrame(means, columns=["neuron", "relative_ms", "mean_dff_percent", "sd_percent", "n"]), warnings)


def plot_results(frames, events, means, path):
    fig, axes = plt.subplots(3, 2, figsize=(11, 8), layout="constrained")
    t = frames["FrameTime (ms)"].to_numpy()
    for k in range(3):
        y = frames[f"Empirical DF/F0 {k+1} (%)"].to_numpy()
        for idx in segments(np.isfinite(y), frames["gap_before"].to_numpy()):
            axes[k, 0].plot(t[idx], y[idx], color="C0")
        ev = events[events.neuron == k+1]
        axes[k, 0].scatter(ev.peak_ms, ev.peak_dff_percent, s=12, color="C1")
        avg = means[means.neuron == k+1]
        axes[k, 1].plot(avg.relative_ms, avg.mean_dff_percent)
        axes[k, 1].axvline(0, color="grey", linestyle="--")
        axes[k, 0].set_ylabel(f"N{k+1} ΔF/F0 (%)")
        axes[k, 1].set_title(f"N{k+1} mean, n={int(avg.n.iloc[0])}")
    axes[0, 0].set_title("Empirical fluorescence and optical peaks")
    axes[-1, 0].set_xlabel("Camera time (ms)")
    axes[-1, 1].set_xlabel("Time from anchor (ms)")
    fig.savefig(path, dpi=150)
    plt.close(fig)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("recording", type=Path)
    p.add_argument("--output", type=Path, required=True)
    for name, default in (("percentile", 20.), ("background", 0.), ("prominence", 5.),
                          ("separation-ms", 150.), ("pre-ms", 100.), ("post-ms", 500.),
                          ("stim-threshold", 0.)):
        p.add_argument("--" + name, type=float, default=default)
    p.add_argument("--source", choices=("trigger", "stimulus"), default="trigger")
    args = p.parse_args()
    settings = {k: v for k, v in vars(args).items() if k not in ("recording", "output")}
    rec = load_recording(args.recording)
    frames, events, trials, means, warnings = analyse(rec, **settings)
    args.output.mkdir(parents=True, exist_ok=False)
    for name, table in zip(("processed_frames", "transients", "trials", "aligned_means"),
                           (frames, events, trials, means)):
        table.to_csv(args.output / (name + ".csv"), index=False)
    plot_results(frames, events, means, args.output / "imaging.png")
    provenance = {"analysis": "standalone imaging v1", "recording": rec[-1], "settings": settings,
                  "warnings": warnings, "model_reference_used_for_analysis": False,
                  "versions": {"python": platform.python_version(), "numpy": np.__version__,
                               "pandas": pd.__version__, "scipy": scipy.__version__,
                               "matplotlib": matplotlib.__version__}}
    (args.output / "provenance.json").write_text(json.dumps(provenance, indent=2, allow_nan=False)+"\n", encoding="utf-8")


if __name__ == "__main__":
    main()
