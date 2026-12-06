"""Introductory independent reader for Spikeling electrophysiology CSV recordings.

Not the GUI loader; checks the required core schema and selected sidecar fields.
No spike detection, interpolation or modification of input files.
"""
import argparse
from hashlib import sha256
from io import BytesIO, StringIO
import csv
import json
from pathlib import Path
import platform

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

TIME = "Time (ms)"
STIM = "Stimulus (%)"
TRIGGER = "Trigger"
VM = ("Spikeling Vm (mV)", "Synapse 1 Vm (mV)", "Synapse 2 Vm (mV)")


def load_recording(path):
    """Return validated core columns, gap flags and descriptive provenance."""
    path = Path(path)
    raw = path.read_bytes()
    digest = sha256(raw).hexdigest()
    header = next(csv.reader(StringIO(raw.decode("utf-8-sig"))), [])
    if len(set(header)) != len(header):
        raise ValueError("Duplicate CSV column names")
    frame = pd.read_csv(BytesIO(raw))
    cc = "Total Current Input (a.u.)"
    vc = "Clamp current (nA)"
    if cc in frame and vc in frame:
        raise ValueError("Ambiguous clamp-mode headers")
    mode = "VC" if vc in frame else "CC"
    unit = "nA" if mode == "VC" else "a.u."
    currents = (vc if mode == "VC" else cc,
                f"Synapse 1 Input ({unit})", f"Synapse 2 Input ({unit})")
    required = (TIME, STIM, TRIGGER, *VM, *currents)
    missing = [c for c in required if c not in frame]
    if missing:
        raise ValueError(f"Missing required columns: {missing}")
    for name in required:
        frame[name] = pd.to_numeric(frame[name], errors="raise").astype(float)
        if np.isinf(frame[name].to_numpy()).any():
            raise ValueError(f"Infinite values in {name}")
    t = frame[TIME].to_numpy()
    dt = np.diff(t)
    if len(t) < 2 or not np.isfinite(t).all() or not (dt > 0).all():
        raise ValueError("Require at least two finite strictly increasing timestamps")
    step = float(np.median(dt))
    gaps = np.r_[False, dt > 1.5 * step]
    sidecar = path.with_suffix(".metadata.json")
    metadata = None
    status = "absent; acquisition provenance unknown"
    if sidecar.exists():
        metadata = json.loads(sidecar.read_text(encoding="utf-8"))
        if (not isinstance(metadata, dict) or metadata.get("schema_version") != 1
                or metadata.get("csv_sha256") != digest
                or metadata.get("sample_count") != len(t)
                or metadata.get("clamp_mode") != mode):
            raise ValueError("Unsupported or mismatched metadata; inspect the original pair")
        if (metadata.get("source") not in ("board", "emulator")
                or not isinstance(metadata.get("timebase"), dict)
                or not isinstance(metadata["timebase"].get("kind"), str)
                or not isinstance(metadata.get("settings_at_sample"), list)):
            raise ValueError("Incomplete acquisition metadata")
        status = "core sidecar checks passed; not full schema validation"
    summary = {
        "input_file": path.name, "csv_sha256": digest,
        "metadata_status": status, "clamp_mode": mode,
        "acquisition_source": metadata["source"] if metadata else None,
        "timebase": metadata["timebase"]["kind"] if metadata else None,
        "sample_count": len(t), "start_ms": float(t[0]), "end_ms": float(t[-1]),
        "timestamp_span_ms": float(t[-1] - t[0]), "median_interval_ms": step,
        "nominal_rate_hz_from_timestamps": 1000 / step,
        "apparent_gap_boundaries": int(gaps.sum()),
        "missing_values_by_required_column": {c: int(frame[c].isna().sum()) for c in required},
        "main_current_column": currents[0],
        "versions": {"python": platform.python_version(), "numpy": np.__version__,
                     "pandas": pd.__version__, "matplotlib": matplotlib.__version__},
    }
    return frame, gaps, summary


def plot_recording(frame, gaps, summary, destination):
    """Break the displayed line at detected time gaps; NaNs remain missing."""
    t = frame[TIME].to_numpy()
    fig, axes = plt.subplots(3, 1, sharex=True, figsize=(10, 7), constrained_layout=True)
    cuts = np.flatnonzero(gaps)
    columns = (VM[0], STIM, summary["main_current_column"])
    for ax, name in zip(axes, columns):
        y = frame[name].to_numpy()
        for indices in np.split(np.arange(len(t)), cuts):
            ax.plot(t[indices], y[indices], color="C0", linewidth=0.9)
        ax.set_ylabel(name)
        ax.grid(alpha=0.2)
    axes[-1].set_xlabel("Recorded model time (ms)")
    fig.suptitle(f"{summary['input_file']} — {summary['clamp_mode']}")
    fig.savefig(destination, dpi=150)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("recording", type=Path)
    parser.add_argument("--output", type=Path, required=True,
                        help="New directory for derived results; must not exist")
    args = parser.parse_args()
    frame, gaps, summary = load_recording(args.recording)
    args.output.mkdir(parents=True, exist_ok=False)
    plot_recording(frame, gaps, summary, args.output / "overview.png")
    (args.output / "summary.json").write_text(
        json.dumps(summary, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
