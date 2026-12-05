"""Reanalyse saved Spikeling broadband with the checkout's offline engine.

Use --create-demo for a deterministic artificial CAR cancellation fixture,
not a recording of a model or hardware experiment. Requires Python 3.12+,
NumPy, SciPy and the Spikeling GUI source tree (no Qt runtime).
"""
from argparse import ArgumentParser
from dataclasses import replace
from hashlib import sha256
from pathlib import Path
from uuid import uuid4
import csv
import json
import sys

import numpy as np
import scipy


def load_engine(root):
    root = root.resolve()
    if not (root / "spikeling_gui/features/extracellular/offline_analysis.py").is_file():
        raise ValueError("--gui-root must name the checkout's GUI source directory")
    sys.path.insert(0, str(root))
    from spikeling_gui.features import extracellular
    if Path(extracellular.__file__).resolve().parent != root / "spikeling_gui/features/extracellular":
        raise ValueError("A different Spikeling package is already imported")
    return root


def create_demo(path):
    """Construct an artificial identical-contact session with the real writer."""
    from spikeling_gui.features.extracellular.acquisition import (
        Acquisition, AcquisitionBlock, BroadbandBlock, Capture, Clock, Epoch,
        Event, InputBlock, ProcessedBlock, SampleSpan, CONTACTS,
    )
    from spikeling_gui.features.extracellular.session_writer import SessionWriter
    from spikeling_gui.features.extracellular.session_reader import SessionReader

    if path.suffix != ".spikeling" or path.exists() or not path.parent.is_dir():
        raise ValueError("Choose a new .spikeling directory under an existing folder")
    acq = Acquisition(uuid4(), "emulator", 1)
    n = 8000
    span = SampleSpan(acq, 0, 0, 10, n, 110, Clock.EMULATOR_TICK,
                      host_observed_ns=123456)
    time_ms = np.arange(110, 110 + n, dtype=float) / 10
    common = 2 * np.sin(2 * np.pi * 50 * np.arange(n) / 10000)
    anchors = (1000, 3000, 5000, 7000)
    flags = np.zeros(n, dtype=np.uint8)
    events = []
    for row in anchors:
        common[row:row+4] -= 40
        common[row+4:row+8] += 10
        flags[row] = 1
        group = Event("grouped_detection", span, span.first_index + row,
                      None, "artificial_fixture")
        events.append(group)
        events.extend(Event("contact_crossing", span, span.first_index + row,
                            contact, "artificial_fixture", group.id) for contact in CONTACTS)
    values = np.repeat(common[:, None], 4, axis=1)
    settings = (
        ("source", (False, (False, False), (False, False, False), "artificial fixture")),
        ("synthetic", ("template", ((25, 25, 25, 25),) * 3, (), 0.0)),
        ("processing", (False, None, None, None)),
        ("detection", (-15, .6, .4, -20, 3)),
        ("pacing", ("emulator", 1)),
    )
    inputs = InputBlock(span, np.full((n, 3), -65.), np.zeros(n), np.zeros(n),
                        time_ms, None, (False, False, False), False)
    block = AcquisitionBlock(inputs, BroadbandBlock(span, values),
                             ProcessedBlock(span, values.copy(), -15, flags, 0),
                             tuple(events), Epoch(0, 0, 10, settings, (),
                                                  "Artificial teaching fixture; no model run"))
    writer = SessionWriter(path, Capture(uuid4(), acq, 10))
    try:
        if not writer.offer(block):
            raise RuntimeError(writer.error or "Demo block rejected")
    finally:
        writer.stop("Artificial teaching fixture")
        if not writer.wait(20) or writer.status != "complete":
            raise RuntimeError(writer.error or "Demo session did not finish")
    return SessionReader(path)


def csv_write(path, header, rows):
    with path.open("x", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(header)
        writer.writerows(rows)


def counts(agreement):
    if agreement is None:
        return None
    return {"matched": len(agreement.pairs), "left_only": len(agreement.left_only),
            "right_only": len(agreement.right_only), "ambiguous_right": len(agreement.ambiguous_right)}


def run(args):
    root = load_engine(args.gui_root)
    from spikeling_gui.features.extracellular.acquisition import CONTACTS
    from spikeling_gui.features.extracellular.session_reader import SessionReader
    from spikeling_gui.features.extracellular.offline_processing import Processing, MAX_ANALYSIS_ROWS
    from spikeling_gui.features.extracellular.offline_detection import Detector
    from spikeling_gui.features.extracellular.waveform_analysis import WaveformSettings
    from spikeling_gui.features.extracellular.offline_analysis import (
        Recipe, analyse, compare, compare_source, export_analysis,
    )
    from spikeling_gui.features.extracellular.analysis_measurements import measure, spectrum
    from spikeling_gui.features.extracellular.analysis_comparison import validate_tolerance
    from spikeling_gui.version import __version__

    session, output = args.session.resolve(), args.output.resolve()
    if output.is_relative_to(session) or (args.create_demo and session.is_relative_to(output)):
        raise ValueError("Keep the session and derivative output directories separate")
    if output.exists() or not output.parent.is_dir():
        raise ValueError("Choose a new output directory under an existing folder")
    validate_tolerance(args.tolerance_ms)
    detector = Detector(args.threshold_uv, args.refractory_ms, args.grouping_ms)
    detector.validate()
    processing = Processing(bandpass=tuple(args.bandpass) if args.bandpass else None,
                            notch_hz=args.notch)
    recipe_a = Recipe(processing, detector, WaveformSettings())
    recipe_b = replace(recipe_a, processing=replace(processing, reference="car"))
    if session.suffix != ".spikeling":
        raise ValueError("Select a completed .spikeling session directory (not a partial session)")
    processing.design(10000)
    reader = create_demo(session) if args.create_demo else SessionReader(session, strict_partial=True)
    start = reader.first_index if args.start is None else args.start
    stop = reader.end_index if args.count is None else start + args.count
    if not reader.first_index <= start < stop <= reader.end_index or stop - start > MAX_ANALYSIS_ROWS:
        raise ValueError(f"Select 1–{MAX_ANALYSIS_ROWS:,} accepted rows using --start and --count; "
                         f"available interval [{reader.first_index}, {reader.end_index})")
    a, b = [analyse(reader, start, stop, recipe) for recipe in (recipe_a, recipe_b)]
    agreement, excluded_a, excluded_b = comparison = compare(a, b, args.tolerance_ms)
    source_a, source_b = [compare_source(reader, result, args.source, args.tolerance_ms)
                          if args.source else None for result in (a, b)]
    baseline = None
    if args.baseline:
        first, count = args.baseline
        if count < 2:
            raise ValueError("Baseline requires at least two accepted samples")
        baseline = (first, first + count)
    measurements = measure(a, b, baseline)
    if baseline is not None and not measurements["baseline_available"]:
        raise ValueError("Baseline must be inside one common settled block")
    spectral = spectrum(a, b, CONTACTS.index(args.spectrum_contact))
    # Verify the default demonstration's analytic prediction before publishing.
    if (args.create_demo and start == reader.first_index and stop == reader.end_index
            and args.threshold_uv == -15 and args.refractory_ms == .6
            and args.grouping_ms == .4 and not args.bandpass and args.notch is None):
        if len(a.groups) != 4 or b.groups or len(agreement.left_only) != 4:
            raise RuntimeError("Artificial CAR fixture did not reproduce expected cancellation")
    engine = root / "spikeling_gui/features/extracellular"
    files = sorted(engine.glob("*.py")) + [root / "spikeling_gui/version.py"]
    provenance = {
        "example": "extracellular-car-comparison-v1",
        "example_sha256": sha256(Path(__file__).read_bytes()).hexdigest(),
        "artificial_fixture_created_this_run": args.create_demo,
        "session_directory_name": session.name,
        "session_stop_reason": reader.manifest.get("stop_reason"),
        "application_source_version": __version__,
        "engine_source_sha256": {str(p.relative_to(root)).replace("\\", "/"):
                                 sha256(p.read_bytes()).hexdigest() for p in files},
        "python": sys.version, "numpy": np.__version__, "scipy": scipy.__version__,
        "accepted_interval": [start, stop], "broadband_sha256": a.samples_sha256,
        "analysis_ids": {"a": a.id, "b": b.id},
        "group_counts": {"a": len(a.groups), "b": len(b.groups)},
        "agreement": counts(agreement), "excluded_from_common_comparison": {"a": excluded_a, "b": excluded_b},
        "matching_tolerance_ms": args.tolerance_ms,
        "source_stream": args.source, "spectrum_contact": args.spectrum_contact,
        "spectrum_interval": None if spectral is None else list(spectral[:2]),
        "measurements": measurements,
    }
    output.mkdir(exist_ok=False)
    export_analysis(output / "reference_a.json", reader.directory, a,
                    tolerance_ms=args.tolerance_ms, source=source_a)
    export_analysis(output / "comparison.json", reader.directory, b, a,
                    args.tolerance_ms, comparison, source_b, measurements=measurements)
    def rows():
        for left, right in zip(a.runs, b.runs):
            for i, t in enumerate(left.time_ms):
                yield (left.first + i, left.segment, left.epoch, left.tick + i, t,
                       i < left.warmup, i < right.warmup,
                       *left.values_uV[i], *right.values_uV[i])
    csv_write(output / "processed.csv", ["sample", "segment", "epoch", "tick", "time_ms",
              "warmup_a", "warmup_b", *[f"{name}_{c}_uV" for name in ("a", "b") for c in CONTACTS]], rows())
    if spectral is not None:
        _, _, frequency, power_a, power_b = spectral
        csv_write(output / "spectrum.csv", ["frequency_hz", "a_uV2_per_hz", "b_uV2_per_hz"],
                  zip(frequency, power_a, power_b))
    with (output / "provenance.json").open("x", encoding="utf-8") as handle:
        json.dump(provenance, handle, indent=2, allow_nan=False, ensure_ascii=False)
        handle.write("\n")
    return provenance


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("session", type=Path, help="Existing .spikeling directory, or new demo destination")
    parser.add_argument("--gui-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--create-demo", action="store_true", help="Create a labelled artificial session instead of opening one")
    parser.add_argument("--start", type=int, help="Accepted acquisition-row index, not elapsed milliseconds")
    parser.add_argument("--count", type=int, help="Number of accepted rows (max 40,000)")
    parser.add_argument("--threshold-uv", type=float, default=-15.)
    parser.add_argument("--refractory-ms", type=float, default=.6)
    parser.add_argument("--grouping-ms", type=float, default=.4)
    parser.add_argument("--tolerance-ms", type=float, default=2.)
    parser.add_argument("--bandpass", type=float, nargs=2, metavar=("LOW", "HIGH"))
    parser.add_argument("--notch", type=int, choices=(50, 60))
    parser.add_argument("--source", choices=("waveform_launch", "native_model_spike"))
    parser.add_argument("--baseline", type=int, nargs=2, metavar=("START", "COUNT"))
    parser.add_argument("--spectrum-contact", choices=("E1", "E2", "E3", "E4"), default="E1")
    args = parser.parse_args()
    result = run(args)
    print(json.dumps({key: result[key] for key in ("group_counts", "agreement", "spectrum_interval")}, indent=2))


if __name__ == "__main__":
    main()
