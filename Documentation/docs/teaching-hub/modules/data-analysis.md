# Neural-data analysis

!!! info "Curriculum status"
    All eight DAT modules are source-reviewed pilot teaching specifications with independently checked synthetic examples. Classroom delivery, installed GUI comparisons and release-ready resources still require local pilots.

[Return to the module catalogue](index.md)


**Family source cluster:** \[T5 Chs.1–4; T6 Chs.7,10–11; O1; O5; G4, G9\]

## Shared preparation and data integrity

Complete [FND-04](foundations.md#fnd-04) and the [EPH-04 timing gateway](electrophysiology.md#eph-04). Read [recording contracts](../../data-analysis/csv-format.md), [Python quickstart](../../data-analysis/python-quickstart.md) and [practical Python examples](../../data-analysis/example-notebooks.md). Use a separate analysis environment (Python, NumPy, pandas and Matplotlib; Jupyter optional). The standalone analysis scripts are also used in the draft D8J teaching notebooks. See [Teaching resources](../teaching-resources.md) for dataset provenance and notebook execution requirements. For a common introductory input use the bundled synthetic `Software/GUI - PyQt6-PySide6/Data/Tutorials/tutorial_CC_spikes.csv` with its provenance README, or an instructor-reviewed local CC recording and its original metadata sidecar. The tutorial is an independent simulation without an acquisition sidecar; its stimulus percentages are not calibrated currents. Do not mix it with device acquisitions or treat its detected spikes as independently labelled truth. Prepare a checked local copy before class. The synthetic D8J current-clamp clean/QC pair is an additional numerical teaching resource; neither fixture establishes a hardware or emulator acquisition pilot.

Keep raw files immutable, including their companion metadata and stimulus definitions. Record source, revisions, mode, units, clock, protocol, condition labels and acquisition-integrity evidence before calculating results. Save scripts, parameters, exclusions, figures and derivative tables in a separate unused directory. Use [experimental acceptance](../experimental-acceptance.md) to distinguish source review, numerical exercises, production tests and local pilot evidence. A valid silent observation has a zero count; missing or excluded observations are undefined. Never fill gaps with zero, bridge invalid samples or infer a calibrated physical timebase from an evenly spaced nominal CSV. Imaging and extracellular sessions require their own contracts.

## DAT-01 — Import, data structure and metadata { #dat-01 }

| **Teaching intent** | Establish an explicit recording contract, validate import and document provenance before analysing data. |
| --- | --- |
| **Audience / prerequisites** | Undergraduate; FND-04, EPH-04. |
| **Logistics** | 45 min; 1–2 learners per computer; zero or one compatible board; Python, optional Jupyter and GUI; prepared tutorial or locally acquired recording. |
| **Mode / stages** | Python/Jupyter analysis; stages 6–12. |
| **Spikeling relationship** | 5 — Recorded-dataset analysis; 3 — Hybrid board + Jupyter. |

**Learning outcomes.** By the end, learners can:

- Identify the acquisition modality and required companion files; distinguish CC, VC, imaging and extracellular schemas.
- Import the exact required electrophysiology columns and identify their units, optional fields, missing values and timebase.
- Check the original CSV hash, sidecar status, sample count, mode and timestamp validity using an explicit import policy.
- Produce a provenance record and distinguish successful import from verified acquisition, completeness or biological validity.

**Instructor preparation.** Follow the [Python quickstart](../../data-analysis/python-quickstart.md). Download `inspect_recording.py` and place it in a separate analysis directory. Prepare the tutorial CC file and, if available, one actual recording with its matching `.metadata.json`. Use disposable copies for negative tests. The introductory script checks core sidecar fields, not every metadata field or optional channel. Its fail-closed behaviour for an existing invalid sidecar differs from GUI legacy fallback; document the policy actually used. Do not fabricate missing metadata or edit a hash to force acceptance.

**Teaching activity (45 min).**

1. **Identify the contract (5 min).** Classify `run.csv` + `run.metadata.json` (electrophysiology), `run.csv` + `run_frames.csv` + `run_meta.json` (imaging), and an entire `run.spikeling/` directory (versioned extracellular). A file suffix alone is not a schema.
2. **Inspect (10 min).** Run the command below in the analysis environment, using actual input and unused output paths. Open the CSV read-only and compare `summary.json` against the source. List all nine required columns, identify optional command/event/schedule columns separately and retain missing data. Compare `Total Current Input (a.u.)` with `Clamp current (nA)` and their mode-specific synapse units; the loader rejects conflicting main-current headers. `Trigger` is a protocol marker, not a spike counter.
3. **Integrity and timing (15 min).** Check `csv_sha256`, row count and clamp mode when a sidecar exists; identify `source`, `timebase.kind`, `timebase.sample_interval_ms` and settings provenance. With no sidecar mark acquisition provenance unknown; for the bundled tutorial retain its independent simulation description separately. Calculate the median positive timestamp interval and flag intervals greater than 1.5 times the median. Compare declared and observed intervals; record the reason for discrepancies if known. A board's `nominal_sample_index` timebase may conceal dropped telemetry; a regular grid is not proof of completeness. Settings snapshots are not a full state history.
4. **Negative controls (10 min).** On a disposable copy, duplicate a timestamp or remove a required header and confirm rejection. If a valid paired recording is available, alter one CSV byte without changing the sidecar and confirm the digest mismatch is rejected by the inspection script. Keep the original unchanged. If a test cannot be run, mark it not tested rather than assume success.
5. **Assessment (5 min).** Submit the schema dictionary and import log. Explain why a matching SHA-256 digest establishes byte agreement, not authenticity, successful physical timing or scientific validity.

```powershell
python inspect_recording.py tutorial_CC_spikes.csv --output dat01-inspection
```

The script creates `overview.png` and `summary.json`. Record input basename and SHA-256, mode, sample count, timestamp span, median interval, apparent gap count, missing counts, metadata check status, source/timebase (or unknown), condition label, interpreter/dependency versions and actual command. Add provenance not represented in the summary as a separate note. Timestamp span is not eligible exposure when there are gaps. Do not interpret optional channels until their source-specific encodings are checked.

**Inputs → outputs.** Original recording and provenance, core inspection script, schema reference; validated import or explicit rejection, column/unit dictionary and source/QC log. A rejected file remains available for diagnosis, not analysis. For a board-free session the documented tutorial is sufficient; demonstrate sidecar mismatch only on a verified local pair or instructor-prepared artificial pair, clearly labelled.

**Assessment evidence.** Correct modality and mode, explicit units and unknown fields, reproducible import and negative-test evidence, distinction between nominal and verified clock, no edits to originals.

**Sources / connections / priority.** Sources: \[T5 Chs.1–4; T6 Chs.7,10–11; O1; O5; G4, G9\]. Natural follow-ons: DAT-02, MET-06. Development priority: Core module. Boundary: Do not infer missing units or sample interval from column names alone.

## DAT-02 — Plotting and quality control { #dat-02 }

| **Teaching intent** | Inspect raw signals and record endpoint-specific inclusion decisions before extracting features. |
| --- | --- |
| **Audience / prerequisites** | Undergraduate; DAT-01, EPH-04 for timing. EPH-05 is optional enrichment after this introductory QC module, not an entry requirement. |
| **Logistics** | 45 min; 1–2 learners per computer; zero or one compatible board; GUI and Python plotting; DAT-01 recording and integrity summary. |
| **Mode / stages** | Python/Jupyter analysis; stages 6–12. |
| **Spikeling relationship** | 5 — Recorded-dataset analysis; 3 — Hybrid board + Jupyter. |

**Learning outcomes.** By the end, learners can:

- Visualise Vm, stimulus, main current and relevant synaptic channels on the same recorded time coordinate with separate units.
- Identify apparent gaps, missing samples, baseline variability, stimulus-marker disagreement, clipping or suspicious saturation, and record which are directly observed versus inferred.
- Calculate baseline mean and sample SD over a declared eligible window and compare comparable conditions without silently discarding valid silence or unexpected responses.
- Apply endpoint-specific QC: distinguish usable descriptive traces from eligible timing, rate or amplitude measurements.

**Instructor preparation.** Use the [recording inspection](../../data-analysis/python-quickstart.md), [Recording and export](../../user-guide/recording-and-export.md) and [EPH-06](electrophysiology.md#eph-06). Prepare one controlled CC example and the DAT-03 artificial fixture (below) for missing/gap exercises. The existing script plots Vm, stimulus and main current with breaks at apparent gaps and NaN; inspect synaptic and Trigger columns in the GUI or separate plots/tables if needed. No automatic artifact classifier or verified clipping detector is assumed. Choose the baseline and endpoint-specific acceptance rules before inspecting outcome differences.

**Teaching activity (45 min).**

1. **Overview (10 min).** Open the inspection figure and the GUI Recording view if available. Identify the original mode and plot axis, retain complete data, examine a full trial and zoom an onset. Plot channels with separate y-axes/panels, not a shared numerical scale for mV and a.u. Inspect stimulus and trigger evidence alongside the observed response; a scheduled event does not establish delivered timing.
2. **Time and validity (10 min).** Mark every apparent time gap and NaN on a copy or derivative plot; do not draw a line across them. Record interval boundaries and affected channels. Check a baseline and active region for complete finite observations and sufficient preceding samples for crossing detection. A nominal regular board time axis still requires separate acquisition evidence; do not label it verified solely by inspection.
3. **Baseline and artefacts (10 min).** Select two nonoverlapping quiet, finite, gap-free 100 ms model-time windows where the recording permits, before the stimulus and with the same effective settings. Record actual sample count, mean and sample SD of Vm and main current. Use SD only with at least two samples; spiking or drift in an intended quiet window is a flagged observation, not data to erase. Inspect repeated boundary values or flat tops, distinguishing model reset markers and configured bounds from instrument clipping; verify electrical calibration before claiming the latter. If a recording is shorter, state that the baseline exercise is not assessable and use a suitable local recording.
4. **Decision (10 min).** Complete the log below for at least one usable and one flagged/excluded interval. An isolated missing sample in one channel need not invalidate every other endpoint, but a timing-dependent estimate may be unsupported even when the voltage plot looks plausible. Retain the actual observation and the rule used. Never silently interpolate, rescale or filter the input; any derivative preprocessing belongs in a separate file with its own settings.
5. **Assessment (5 min).** Submit the annotated raw-signal figure and QC log, including a reason why one visually plausible trace could still be unsuitable for latency or rate estimation.

| Source / trial | Channel and window (model ms) | Observed issue / evidence | Endpoint | Decision (eligible / flagged / excluded) | Reason and retained derivative |
| --- | --- | --- | --- | --- | --- |
| | | | | | |

Use half-open windows and report actual coverage. A baseline SD is a descriptive variability estimate, not the physical ADC noise floor or a measure of internal Gaussian noise unless the appropriate isolated pathway has been established. A flat trace is not automatically missing; a spike marker is not automatically clipping. For quantitative comparisons use the [step measurement definitions](../../data-analysis/step-measurements.md) and document the analysis window independently of display zoom.

**Inputs → outputs.** DAT-01 recording, inspection figure and metadata; annotated raw-channel overview, baseline summary, endpoint-specific accept/flag/exclude record. If GUI acquisition is unavailable, the locally prepared tutorial and artificial fixture support the visual/QC activity but do not validate physical acquisition.

**Assessment evidence.** Axes and units are correct, gaps and missing values preserved, baseline statistic reproducible, observed and inferred issues distinguished, exclusions justified before comparing outcomes.

**Sources / connections / priority.** Sources: \[T5 Chs.1–4; T6 Chs.7,10–11; O1; O5; G4, G9\]. Natural follow-ons: DAT-03, EPH-06, MET-04. Development priority: Core module. Boundary: A visually plausible trace can still have timing or metadata errors.

## DAT-03 — Spike detection and validation { #dat-03 }

| **Teaching intent** | Test a defined voltage-crossing detector against independent labels and report errors and timing sensitivity. |
| --- | --- |
| **Audience / prerequisites** | Undergraduate; DAT-02, EPH-05; EPH-04 for timing. |
| **Logistics** | 60 min; 1–2 learners per computer; zero or one compatible board; GUI and Python; DAT-01 CC recording and artificial fixture below. |
| **Mode / stages** | Python/Jupyter analysis; stages 6–12. |
| **Spikeling relationship** | 5 — Recorded-dataset analysis; 3 — Hybrid board + Jupyter; 6 — GUI simulation workflow. |

**Learning outcomes.** By the end, learners can:

- Implement the audited upward-crossing rule, including equality, finite samples, gap exclusions and sampled event time.
- Distinguish voltage crossings, numerical resets, presynaptic flags and stimulus markers, and explain why the same threshold is not valid for every modality or VC soma trace.
- Match detected events to independent synthetic labels using a declared one-to-one tolerance, calculate TP, FP, FN, precision and recall and identify undefined denominators.
- Select and report a threshold using representative training traces and inspect it on separate observations; retain event timing and failures rather than present a single unqualified accuracy value.

**Instructor preparation.** Read [Spike detection](../../data-analysis/spike-detection.md) and [CC analysis example](../../data-analysis/example-notebooks.md#current-clamp-spike-timing-and-isolated-steps). The audited electrophysiology detector uses $v_{i-1}\leq\theta$ and $v_i>\theta$ on finite adjacent samples, no gap before $i$, and event time $t_i$. There is no refractory suppression, smoothing, hysteresis or interpolation in this detector. An optional peak or refractory method is a separate external algorithm and must be labelled. Do not apply a somatic spike interpretation to voltage-command crossings in VC. Presynaptic flag encoding must be established separately from sidecar metadata and waveform proxies.

**Independent numerical teaching fixture.** These 20 artificial samples deliberately contain two labelled waveform onsets (indices 2 and 17), one noise excursion (index 6), a gap (before index 11) and a missing voltage (index 13). The labels are assigned by construction, independently of the detector; they are not biological spikes, numerical resets or a realistic firing train. This example uses only the Python standard library and does not invoke the production GUI. The script can write a nine-column artificial CC CSV for GUI import; the sidecar is deliberately absent and acquisition provenance unknown. Save in a new directory and keep the label vector with the derived analysis, not as a fabricated device field.

```python
import csv
import math
from statistics import median
from pathlib import Path

t = [0, .1, .2, .3, .4, .5, .6, .7, .8, .9, 1,
     1.3, 1.4, 1.5, 1.6, 1.7, 1.8, 1.9, 2, 2.1]
v = [-65, -65, -25, 20, -65, -65, -20, -65, -65, -65,
     -65, 20, -65, math.nan, 10, -65, -65, -20, 20, -65]
truth = [2, 17]  # constructed waveform onsets, zero-based
intervals = [b-a for a, b in zip(t, t[1:])]
gap = [False] + [dt > 1.5*median(intervals) for dt in intervals]
assert [i for i, flag in enumerate(gap) if flag] == [11]

def detect(theta):
    return [i for i in range(1, len(v))
            if not gap[i] and math.isfinite(v[i-1])
            and math.isfinite(v[i]) and v[i-1] <= theta < v[i]]

def score(found, tolerance=1):
    # Fixture only: anchors are isolated; allow at most one adjacent tick.
    # Never match across an invalid edge. General crowded event trains need
    # a separately specified one-to-one matching algorithm.
    unused = set(found)
    matches = []
    for r in truth:
        eligible = [i for i in unused if abs(i-r) <= tolerance
                    and all(not gap[k] and math.isfinite(v[k-1])
                            and math.isfinite(v[k])
                            for k in range(min(i, r)+1, max(i, r)+1))]
        if eligible:
            i = min(eligible, key=lambda x: (abs(t[x]-t[r]), x))
            matches.append((r, i))
            unused.remove(i)
    tp, fp, fn = len(matches), len(unused), len(truth)-len(matches)
    return tp, fp, fn, [(r, i, t[i]-t[r]) for r, i in matches]

for threshold in (-30, -10, 25):
    found = detect(threshold)
    print(threshold, found, score(found))
assert detect(-30) == [2, 6, 17]
assert detect(-10) == [3, 18]
assert detect(25) == []
assert score(detect(-30))[:3] == (2, 1, 0)
assert score(detect(-10))[:3] == (2, 0, 0)
assert score(detect(25))[:3] == (0, 0, 2)

# Optional GUI fixture: refuse overwrite; leave original source untouched.
out = Path('dat03-artificial.csv')
with out.open('x', newline='', encoding='utf-8') as f:
    w = csv.writer(f)
    w.writerow(['Time (ms)', 'Spikeling Vm (mV)', 'Stimulus (%)',
                'Total Current Input (a.u.)', 'Synapse 1 Vm (mV)',
                'Synapse 1 Input (a.u.)', 'Synapse 2 Vm (mV)',
                'Synapse 2 Input (a.u.)', 'Trigger'])
    for ti, vi in zip(t, v):
        w.writerow([ti, vi if math.isfinite(vi) else '', 0, 0, 0, 0, 0, 0, 0])
```

| Threshold (mV) | Detected indices | TP / FP / FN | Precision | Recall | Matched timing error (ms) |
| ---: | --- | --- | ---: | ---: | --- |
| -30 | 2, 6, 17 | 2 / 1 / 0 | 2/3 | 1 | 0, 0 |
| -10 | 3, 18 | 2 / 0 / 0 | 1 | 1 | +0.1, +0.1 |
| +25 | none | 0 / 0 / 2 | undefined | 0 | undefined |

These are independently executed arithmetic reference values using one adjacent tick of tolerance, not GUI performance results. With exact-index matching the -10 mV case has zero TP, two FP and two FN; declare tolerance before comparing thresholds. Precision is $TP/(TP+FP)$ and recall is $TP/(TP+FN)$ when their respective denominators are positive. Report signed timing error separately; a higher precision can accompany delayed detection. A gap or missing edge is not a confirmed negative observation. Do not compute specificity or overall accuracy without defining an appropriate non-event observation unit.

**Teaching activity (60 min).**

1. **Predict (5 min).** Mark the two constructed waveform onsets and the noise excursion without using the detector output; predict crossings, including the gap and missing edges. Explain why the first sample cannot be a crossing.
2. **Execute and inspect (15 min).** Run the fixture in a new directory. Check all three event lists and the assertions, and vary matching tolerance from one tick to zero. If the installed GUI accepts the artificial CSV, use the Recording threshold control and compare event positions against the reference; record observed differences rather than assume parity. Retain the original CSV and labels. The fixture is deliberately too short and irregular for rate or step physiology.
3. **Apply (20 min).** Open the DAT-01 CC recording. Use the GUI voltage detector, inspect individual events against the raw trace and export or retain the event list when supported; independently use the existing `analyse_electrophysiology.py` example for compatible CC recordings (follow its documented invocation and use a new output directory). Review at least two candidate thresholds in a training segment, then freeze the rule and inspect another nonoverlapping segment. Manually reviewed waveform annotations are proxy references, not independent reset truth. Do not claim a confusion matrix against ground truth if such labels are absent.
4. **Compare (15 min).** Report event counts and timing differences for the same valid intervals. For an optional external refractory or peak-based rule, state exact criteria, retain both raw and filtered/unfiltered detector outputs, and check close events and gap boundaries. Use a fixed threshold and method across subsequent comparable conditions unless detection itself is the experiment. No new GUI detector or automatic calibration is implied.
5. **Assessment (5 min).** Submit the labelled fixture results, selected threshold and rationale, real/tutorial trace audit, event provenance, matching policy, exclusions and held-out review. Explain why zero detections in invalid data are not evidence of silence.

**Inputs → outputs.** DAT-01/QC-reviewed CC file, labelled artificial fixture, existing analysis examples; reproducible detection settings, event list and fixture performance table, threshold sensitivity and acquisition limitations. No prepared validated experimental ground-truth recording or release-ready notebook is claimed.

**Assessment evidence.** Exact fixture crossings and valid-edge rules reproduced; one-to-one matching and timing errors reported; zero denominators handled; applied detector limitations and separate review interval documented.

**Sources / connections / priority.** Sources: \[T5 Chs.1–4; T6 Chs.7,10–11; O1; O5; G4, G9\]. Natural follow-ons: DAT-04, IMG-05, EXT-04. Development priority: Core module. Boundary: Detected events are algorithm outputs; retain uncertainty and ground-truth checks where available.

## DAT-01–03 pilot acceptance

The following checks are pending local teaching execution. Numerical fixture results do not close production or acquisition checks. Record each intended pathway separately in the [experimental acceptance register](../experimental-acceptance.md).

| ID | Proposed check | Evidence | Status |
| --- | --- | --- | --- |
| DAT-P01 | Correct modality, headers, units, source and timebase identified | Schema dictionary and import log | Pending |
| DAT-P02 | Negative import checks and sidecar policy demonstrated | Test copies, actual output and original digest | Pending |
| DAT-P03 | Raw plots preserve gaps and missing data; endpoint-specific QC decisions recorded | Figure, windows and exclusion log | Pending |
| DAT-P04 | Baseline statistics reproduced on comparable eligible observations | Individual sample counts, means and SD | Pending |
| DAT-P05 | Artificial fixture crossings, one-to-one matching and timing reproduced | Code/output and label table | Pending local learner pilot |
| DAT-P06 | Installed GUI and external script compared where applicable; reviewed thresholds and limitations documented | Version, raw trace, event table and settings | Pending |
| DAT-P07 | Learner outputs reproducible from preserved sources; no unsupported ground-truth or timing claim | Instructor review and artefacts | Pending |

## DAT-04 — Firing rate and interspike intervals { #dat-04 }

| **Teaching intent** | Compare count/exposure, reciprocal-ISI and binned rate estimators without treating missing observation as silence. |
| --- | --- |
| **Audience / prerequisites** | Undergraduate; DAT-03, EPH-04. |
| **Logistics** | 60 min; 1–2 learners per computer; zero or one compatible board; GUI and Python/Jupyter; reviewed CC recording and the artificial event example below. |
| **Mode / stages** | Python/Jupyter analysis; stages 6–12. |
| **Spikeling relationship** | 5 — Recorded-dataset analysis; 3 — Hybrid board + Jupyter. |

**Learning outcomes.** Define an eligible observation window and event provenance; calculate count-based rate and complete ISIs; compare rate estimators and histogram choices; distinguish model time from wall time, silence from unavailable exposure, and a sampled crossing from a verified reset.

### Teaching sequence (60 min)

| Time | Activity |
| ---: | --- |
| 0–10 min | Review DAT-03 event table, timing and signal QC; predeclare a half-open analysis interval and contiguous support. |
| 10–25 min | In Data Analysis → Recording review the selected CC voltage channel and threshold crossings; inspect the reciprocal-ISI trace and export the available results. |
| 25–40 min | Compute count/exposure rate and complete ISIs for the same eligible interval in Python; reproduce the independent example. |
| 40–50 min | Compare nonoverlapping 20 and 40 ms bins in the artificial example, then choose widths suitable for the actual recording. Inspect ISI histograms at two declared widths. |
| 50–60 min | Report estimator definitions, units, count, duration and exclusions; explain any discrepancy with the GUI. |

Use [Spike detection and timing](../../data-analysis/spike-detection.md) and the [current-clamp Python example](../../data-analysis/example-notebooks.md#current-clamp-spike-timing-and-isolated-steps). Review the waveform and keep the DAT-03 threshold fixed for comparable records. A main-neuron VC command crossing is not an action potential. Recorded auxiliary event flags require their validated encoding; do not substitute `Trigger` for an event channel. If working with actual stimulus steps, use the reviewed active boundaries from [Step measurements](../../data-analysis/step-measurements.md). Do not use the wall-clock acquisition duration as the model-time denominator.

For disjoint valid observed intervals $S$ inside the analysis window, define $T=|S|$ in model ms, $N$ as the count of eligible events in $S$, and $f=1000N/T$ Hz. For a strict complete-step analysis reject a step with invalid support rather than silently shortening it; if using partial exposure, report the support explicitly. For consecutive events $t_i,t_{i+1}$ in the same contiguous span and trial, $\mathrm{ISI}_i=t_{i+1}-t_i$ and $r_i=1000/\mathrm{ISI}_i$. The reviewed Recording view displays this reciprocal value over $[t_i,t_{i+1})$, leaving earlier, later and invalid intervals undefined. A histogram of ISIs counts complete intervals, not spikes or time. Zero events in positive valid exposure yield zero count-based rate but no ISIs; zero exposure gives undefined rate. Do not equate the unweighted mean of reciprocal ISIs with count/exposure rate.

### Independent event-table exercise (also used in DAT-05–06)

These are deliberately constructed event times and continuous observation intervals in model ms, not GUI recordings or simulated neuronal trajectories. The times in each trial are already relative to its verified onset (zero); the active horizon is [0,100) ms. Adjacent spans have already been merged; the gap in B is intentionally retained. D is missing entirely. Valid silent trial C is retained. The following self-contained Python example uses only the standard library. The support and event definitions are supplied, not inferred from a CSV or threshold; real support must be established by QC, including the preceding valid edge for a crossing at a window boundary.

```python
from statistics import mean

trials = {
    "A": ([(0, 100)], [5, 12, 19, 55, 85]),
    "B": ([(0, 40), (60, 100)], [8, 18, 68]),
    "C": ([(0, 100)], []),
    "D": ([], []),
}

def exposure(support, lo, hi):
    return sum(max(0, min(b, hi) - max(a, lo)) for a, b in support)

def events_in(events, lo, hi):
    return [t for t in events if lo <= t < hi]

def rate(count, duration_ms):
    return 1000 * count / duration_ms if duration_ms > 0 else None

def intervals(support, events):
    result = []
    for a, b in support:
        e = events_in(events, a, b)
        result.extend(y - x for x, y in zip(e, e[1:]))
    return result

for name, (support, events) in trials.items():
    t = exposure(support, 0, 100)
    isi = intervals(support, events)
    print(name, t, len(events), rate(len(events), t), isi,
          mean(1000 / x for x in isi) if isi else None)

assert intervals(*trials["A"]) == [7, 7, 36, 30]
assert intervals(*trials["B"]) == [10]
assert rate(3, 80) == 37.5 and rate(0, 100) == 0
assert rate(0, 0) is None
```

| Trial | Exposure (ms) | Count | Count/exposure rate (Hz) | Complete ISIs (ms) | Mean reciprocal ISI (Hz) |
| --- | ---: | ---: | ---: | --- | ---: |
| A | 100 | 5 | 50 | 7, 7, 36, 30 | 86.71 |
| B | 80 | 3 | 37.5 | 10 | 100 |
| C | 100 | 0 | 0 | None | Undefined |
| D | 0 | Undefined | Undefined | None | Undefined |

The code prints zero stored events for D, not a measured zero count. The 50 ms interval between 18 and 68 in B crosses a gap and is excluded. The pooled observed rate for A–C is $1000(5+3+0)/280=28.57$ Hz; the unweighted mean of the three defined trial rates is 29.17 Hz. Neither estimates between-animal variability. An exposure-weighted estimate is not a correction for non-random missing observations. For a binned rate use each bin's own exposure and label its edges; an optional kernel-smoothed estimate is a separate estimator requiring a declared kernel, bandwidth, edge/support treatment and no interpolation through gaps. Do not smooth merely to hide trial variation. See DAT-06 for the pooled onset-aligned implementation.

**Inputs → outputs.** Source recordings, accepted event table, support intervals and selected windows → count/exposure rate panel, ISI histogram and sequence, estimator comparison and reproducible settings/exclusion log. Report the number of contributing trials and intervals; preserve a zero-event trial even when it yields no ISI. Evaluate with the DAT-P08–14 checks below.

**Sources / connections / priority.** Sources: \[T5 Chs.1–4; T6 Chs.7,10–11; O1; O5; G4, G9\]. Natural follow-ons: DAT-05, STA-01. Development priority: Core module. Boundary: Rates depend on estimator/window; validated time units are mandatory.

## DAT-05 — Latency, adaptation and burst features { #dat-05 }

| **Teaching intent** | Convert observed spike trains into explicit, reproducible protocol-dependent feature measurements. |
| --- | --- |
| **Audience / prerequisites** | Advanced undergraduate; DAT-03, DAT-04. |
| **Logistics** | 60 min; 1–2 per computer; zero or one compatible board; GUI, Python/Jupyter; reviewed matched CC step recordings and DAT-04 exercise. |
| **Mode / stages** | Python/Jupyter analysis; stages 6–12. |
| **Spikeling relationship** | 5 — Recorded-dataset analysis; 3 — Hybrid board + Jupyter. |

**Learning outcomes.** Calculate first-spike latency, early/late count rates, adaptation index and short-ISI candidate bursts; handle censoring, invalid windows and zero denominators; test measurement sensitivity; interpret features as operational summaries, not identities of biological mechanisms.

### Teaching sequence (60 min)

| Time | Activity |
| ---: | --- |
| 0–10 min | Review NPH-06/NPH-07 and the actual stimulus onset, offset, event detector and eligibility rules. |
| 10–25 min | Inspect matched steps in Align & Average and Step Summary; export onset, count, rate and first latency where supported. |
| 25–40 min | Compute early/late rates, adaptation and complete short-ISI runs with the example below. |
| 40–50 min | Repeat with alternate early/late windows and 5, 10 and 15 ms ISI cutoffs; retain contrary or ambiguous classifications. |
| 50–60 min | Produce a per-trial feature table, individual traces, eligibility counts and interpretation. |

Follow [Adaptation and firing patterns, Parts B and C](../../experiments/adaptation-and-firing-patterns.md) and [Step measurements](../../data-analysis/step-measurements.md). Prefer the matched quiet-baseline, 1500 ms direct-drive adaptation protocol (first/last 200 ms) for adaptation, and the 500 ms preset panel for pattern comparisons; actual command and model-time windows must be reviewed. Use one fixed event rule throughout; retain backend-specific parameters (notably preset 5). A first event exactly at onset has latency zero if its crossing is valid; events at or after offset do not count as active responses. If complete active support or onset is missing, latency is undefined even if a later detected event is available. If an eligible step is silent, latency is undefined but count is zero. Compare latency only among eligible responders and report their fraction.

Define $AI=(f_{early}-f_{late})/f_{early}$ for fully eligible windows with $f_{early}>0$. Positive means a decline, negative means acceleration; late silence yields 1. This is not a fixed recovery parameter. Do not replace missing or zero early rate by a small number to force a ratio. Whole-step rate in Step Summary and the reciprocal-ISI trace are not early/late count rates. The GUI is not claimed to automatically compute the following burst classifier.

A candidate burst is a maximal chain of at least three eligible events with all intervening ISIs at most a predeclared cutoff (pilot 10 ms inclusive). Split at gaps and longer intervals, not at arbitrary plot boundaries. Report number of runs, their sizes and duration (last minus first), fraction of eligible events in runs (undefined for no events), and possible censoring where a full quiet flank of cutoff duration is not observed. Dense sustained firing can form one candidate run without representing a discrete burst. On a verified regular grid compare integer ticks or document numerical tolerance. Inspect the trace and repeat with 5 and 15 ms.

### Independent feature exercise

Continue the DAT-04 cell. The 40 ms early/late windows below are specific to this short artificial fixture, not the experimental windows specified above. The helper uses full-window support and already reviewed event times; integer times avoid rounding ambiguity. The two event-free boundary flanks of a candidate run must be checked within its contiguous span, not across a gap. Partial trials may contribute descriptive observed runs but cannot establish full-step burst absence or full-step fraction.

```python
from math import isclose

def full_window(support, lo, hi):
    return hi > lo and isclose(exposure(support, lo, hi), hi - lo,
                               rel_tol=0, abs_tol=1e-9)

def window_rate(support, events, lo, hi):
    if not full_window(support, lo, hi):
        return None
    return rate(len(events_in(events, lo, hi)), hi - lo)

def adaptation(early, late):
    return 1 - late / early if early is not None and early > 0 and late is not None else None

def first_latency(support, events, lo, hi):
    e = events_in(events, lo, hi)
    return e[0] - lo if full_window(support, lo, hi) and e else None

def burst_runs(support, events, cutoff=10, minimum=3):
    out = []
    for a, b in support:
        groups = []
        for t in events_in(events, a, b):
            if not groups or t - groups[-1][-1] > cutoff:
                groups.append([t])
            else:
                groups[-1].append(t)
        for g in groups:
            if len(g) >= minimum:
                out.append((g, g[-1] - g[0],
                            g[0] - a < cutoff or b - g[-1] <= cutoff))
    return out

for name, (support, events) in trials.items():
    early = window_rate(support, events, 0, 40)
    late = window_rate(support, events, 60, 100)
    print(name, first_latency(support, events, 0, 100),
          early, late, adaptation(early, late), burst_runs(support, events))

s, e = trials["A"]
assert first_latency(s, e, 0, 100) == 5
assert isclose(adaptation(75, 25), 2/3)
assert burst_runs(s, e, 10) == [([5, 12, 19], 14, True)]
assert burst_runs(s, e, 5) == []
assert burst_runs(s, e, 15) == [([5, 12, 19], 14, True)]
assert first_latency(*trials["B"], 0, 100) is None
assert adaptation(0, 0) is None and adaptation(10, None) is None
assert adaptation(20, 0) == 1 and adaptation(10, 20) == -1
# Two three-event chains separated by missing support must remain separate.
assert len(burst_runs([(0, 20), (22, 40)], [5, 10, 15, 23, 28, 33])) == 2
```

| Trial | First latency (ms) | Early / late rates (Hz) | AI | Observed candidate runs at 10 ms |
| --- | ---: | --- | ---: | --- |
| A | 5 | 75 / 25 | 0.667 | 1 (3 events, 14 ms, left flank censored) |
| B | Undefined | 50 / 25 | 0.5 | 0 observed; incomplete active support |
| C | Undefined | 0 / 0 | Undefined | 0; valid silence |
| D | Undefined | Undefined / undefined | Undefined | Undefined |

B has valid early and late windows, even though its whole-step count and latency are not assessable under the complete-step policy. A has a candidate-run fraction of 3/5; the 5 ms cutoff produces no run. The example is not evidence that these times came from a particular preset or real neuron.

**Inputs → outputs.** Accepted step/event tables, actual input and timing, preset/version, selected cutoff and window definitions → individual count/rate/latency/AI/run measurements with reasons for undefined values, sensitivity comparison and trace annotations. Summarise only defined features, with attempted/eligible counts and sample SD where at least two eligible repeats exist. Never treat repeated model trials as independent biological units.

**Sources / connections / priority.** Sources: \[T5 Chs.1–4; T6 Chs.7,10–11; O1; O5; G4, G9\]. Natural follow-ons: CMP-03, STA-03. Development priority: High-priority extension. Boundary: Feature thresholds must be justified and sensitivity-checked.

## DAT-06 — Trial alignment, rasters and PSTHs { #dat-06 }

| **Teaching intent** | Align repeated trials to verified onsets and estimate time-resolved event rates using observed exposure. |
| --- | --- |
| **Audience / prerequisites** | Advanced undergraduate; DAT-01, DAT-03, EPH-04. |
| **Logistics** | 60 min; 1–2 per computer; zero or one compatible board; GUI and Python/Jupyter; repeated reviewed CC stimuli or prepared synthetic teaching input. |
| **Mode / stages** | Python/Jupyter analysis; stages 6–12. |
| **Spikeling relationship** | 5 — Recorded-dataset analysis; 3 — Hybrid board + Jupyter. |

**Learning outcomes.** Select and validate alignment anchors; retain trial identity and observed support; construct rasters, aligned mean waveforms and exposure-normalised PSTHs; distinguish within-trial spike timing from trial-to-trial variability and assess bin-width dependence.

### Teaching sequence (60 min)

| Time | Activity |
| ---: | --- |
| 0–10 min | Inspect recording, stimulus and trigger evidence, define trial intervals and anchor semantics. |
| 10–25 min | Use Align & Average for repeated cycles or reviewed individual steps; inspect every candidate and contributor count. |
| 25–40 min | Use the Spike Timing view and export PSTH, event and ISI tables. Reproduce the artificial event calculation below independently. |
| 40–50 min | Compare two bin widths with identical conditions and anchor definitions; inspect silent and incomplete trials and pointwise waveform coverage. |
| 50–60 min | Produce raster, aligned mean, PSTH with exposure and trial-exclusion report. |

Read [Alignment and averaging](../../data-analysis/alignment-and-averaging.md) and [Spike detection and timing](../../data-analysis/spike-detection.md). Use the bundled tutorial's two 35% pulses only as a minimal introductory matched example after checking duration and support; the 55% pulse is a different condition. A larger locally acquired repeated-step panel with at least five eligible trials per condition is a proposed pilot, not a validated dataset. Start with one repeated positive plateau and a fixed pre/active/post window; use the appropriate trigger-cycle or individual-step mode. A trigger indicates a protocol marker, not necessarily every step onset or a delivered current transition. The ordinary cycle path requires at least two trigger onsets and rejects ambiguous period estimates; even two anchors do not establish repeatability. Inspect the actual command, waveform, marker pattern and timing; do not align different durations or levels without labelling them. Scheduled or manually entered onset requires validation against observed delivery. A stimulus onset estimate is not a physical spike time. Exclude unrecoverable timing or overlapping windows; preserve raw IDs and all rejected candidates.

Relative time is $\tau=t-t_{onset}$. The raster has one row per trial; draw missing regions separately from fully observed silent spans. Aligned mean voltage is not a firing rate: retain the number of valid contributing samples/trials at each lag, report the alignment method, and avoid pooling distinct conditions. Do not fill missing Vm with zero or equate an average across changing contributor counts with a complete-case average. The external isolated-step example requires complete regular-grid windows for aligned means; this is stricter than some GUI workflows. Compare only equivalent selections and definitions.

For PSTH bin $B_j=[b_j,b_{j+1})$ and trial support $S_r$, use the reviewed GUI convention

$$
N_j=\sum_r \#\{\tau_{r,k}\in B_j\},\qquad
E_j=\sum_r |B_j\cap S_r|,\qquad R_j=1000 N_j/E_j.
$$

The contributor count is the number of trials with positive observed duration in the bin (the audited GUI uses a $10^{-9}$ ms tolerance). No exposure means undefined rate; positive exposure with zero count means zero. Counts are not automatically rates. The observed-support correction cannot recover lost hardware packets or guarantee unbiased estimates if missingness depends on firing. For actual recordings use the source-defined finite-voltage segments, split at gaps/nonconsecutive rows; a last sample contributes at most one nominal interval, clipped to next timestamp and trial limits. Never assume each trial contributes a full bin when observations are missing. The audited GUI constructs onset-relative bin edges at multiples of the selected width and caps the number of bins; compare identical edges. Report counts, exposure, contributor counts and per-trial coverage. The last right edge is excluded.

### Independent PSTH exercise

Continue DAT-04. This example operates on pre-established disjoint support and reviewed events. The final short bin is clipped to the specified horizon; for comparison to the GUI use identical actual exported bin edges (the GUI may extend its edge grid). Do not apply this helper directly to raw samples without constructing valid observed support first.

```python
def psth(trials, edges):
    result = []
    for lo, hi in zip(edges, edges[1:]):
        n = 0
        times = []
        for support, events in trials.values():
            times.append(exposure(support, lo, hi))
            n += sum(lo <= t < hi for t in events)
        duration = sum(times)
        result.append((lo, hi, n, duration,
                       sum(t > 1e-9 for t in times), rate(n, duration)))
    return result

bins20 = psth(trials, [0, 20, 40, 60, 80, 100])
bins40 = psth(trials, [0, 40, 80, 100])
for row in bins20:
    print(row)
assert bins20 == [(0, 20, 5, 60, 3, 1000*5/60),
                  (20, 40, 0, 60, 3, 0),
                  (40, 60, 1, 40, 2, 25),
                  (60, 80, 1, 60, 3, 1000/60),
                  (80, 100, 1, 60, 3, 1000/60)]
assert sum(row[2] for row in bins20) == 8
assert sum(row[3] for row in bins20) == 280
assert psth({"missing": trials["D"]}, [0, 20])[0][-1] is None
# Exactly on a bin boundary is counted once, at the later bin.
assert [r[2] for r in psth({"edge": ([(0, 40)], [20])}, [0, 20, 40])] == [0, 1]
```

| Bin (ms) | Events | Observed exposure (ms) | Contributing trials | Rate (Hz) |
| --- | ---: | ---: | ---: | ---: |
| 0–20 | 5 | 60 | 3 | 83.33 |
| 20–40 | 0 | 60 | 3 | 0 |
| 40–60 | 1 | 40 | 2 | 25 |
| 60–80 | 1 | 60 | 3 | 16.67 |
| 80–100 | 1 | 60 | 3 | 16.67 |

The 40–60 ms bin would be underestimated as 16.67 Hz if incorrectly divided by 3 complete 20 ms trials. Including D as a silent fourth trial makes that bias worse. At 40 ms bin width the rates are 41.67 Hz (0–40), 20 Hz (40–80) and 16.67 Hz (80–100, final 20 ms bin). The same event count and total exposure yield different apparent temporal detail. No variance estimate or statistical significance is implied by these four constructed trials.

**Inputs → outputs.** Source recordings and verified onsets, event tables, bin settings and eligible support → per-trial raster, aligned waveform with contributor counts, PSTH with counts/exposure/rates and exclusions. Retain the GUI's `Spikeling_timing_psth.csv`, `Spikeling_timing_spikes.csv` and `Spikeling_timing_isi.csv` where generated, as well as recording/sweep identity, threshold and settings. Compare independent calculations against identical exported trial selections. A raster or PSTH is descriptive, not evidence of direct connectivity or independent biological replication.

**Sources / connections / priority.** Sources: \[T5 Chs.1–4; T6 Chs.7,10–11; O1; O5; G4, G9\]. Natural follow-ons: SEN-05, STA-03. Development priority: High-priority extension. Boundary: Trigger alignment and sample timing must be validated; PSTH bin width changes interpretation.

## DAT-04–06 pilot acceptance

Source-reviewed numerical exercises are independent of installed GUI and hardware acceptance. Record each local pathway in the [experimental acceptance register](../experimental-acceptance.md).

| ID | Proposed check | Evidence | Status |
| --- | --- | --- | --- |
| DAT-P08 | Count/exposure, complete ISI and reciprocal-rate estimates compared using consistent event definition and model-time support | Event and support tables, estimator output | Pending |
| DAT-P09 | Silent, missing and gap-containing observations handled explicitly; no interval bridged | Artificial exercise and actual QC log | Pending local learner pilot |
| DAT-P10 | Latency, early/late rates and AI reproduced; undefined and acceleration cases retained | Window boundaries, per-trial results and unit checks | Pending |
| DAT-P11 | Short-ISI chains and cutoff sensitivity reviewed without merging invalid intervals or equating dense firing with a burst | Candidate runs, censoring and trace evidence | Pending |
| DAT-P12 | Actual alignment reference, trial identity, condition and duration checked; waveform coverage preserved | Raw stimulus/trigger evidence, selection and contributor counts | Pending |
| DAT-P13 | PSTH count, exposure and rate reproduced on matching bins; silent versus missing trials and boundary events distinguished | GUI exports and independent calculations | Pending |
| DAT-P14 | Learner output reproducible from preserved sources; no unsupported biological, timing or statistical conclusion | Versioned script/notebook, raw files, exclusions and instructor review | Pending |

## DAT-07 — Correlation, cross-correlation, phase and synchrony { #dat-07 }

| **Teaching intent** | Quantify relationships on a verified common timebase and distinguish temporal association from causal coupling. |
| --- | --- |
| **Audience / prerequisites** | Master’s; DAT-04, NET-06, EPH-04. |
| **Logistics** | 60 min; 1–2 learners per computer; Python/Jupyter; prepared paired recordings or the constructed examples below; optional compatible board(s), or emulator with feedforward connections. |
| **Mode / stages** | Python/Jupyter analysis; stages 6–12. |
| **Spikeling relationship** | 5 — Recorded-dataset analysis; 3 — Hybrid board + Jupyter; 4 — Multi-board implementation; 8 — External computational comparison. |

**Learning outcomes.** Establish paired observation support and a lag convention; calculate zero-lag and lagged correlation with overlap counts; compare circular phase concentration and direction; evaluate common-drive and coupling controls without interpreting association as connectivity.

### Teaching sequence (60 min)

| Time | Activity |
| ---: | --- |
| 0–10 min | Review source clocks, event definitions, missing samples and the common stimulus; predict effects of lag and common drive. |
| 10–25 min | Compute the lag curve for the artificial signal example; check the sign convention and valid-pair counts. |
| 25–40 min | Review a paired recording, or use the numerical phase reference in NET-06; compare conditions and phase distributions. |
| 40–50 min | Evaluate zero-gain, shared-input or surrogate controls; consider drift, autocorrelation and multiple tested lags. |
| 50–60 min | Export a relationship plot, observation counts, control comparison and limitations. |

Read [NET-06](networks.md#net-06), [Network with two units](../../experiments/network-two-units.md) (Part K), [Spike detection and timing](../../data-analysis/spike-detection.md) and EPH-04. The desktop emulator provides a shared model clock for the main and connected auxiliary neurons, but cannot create reciprocal loops. Physical boards have independent clocks; a receiver's incoming Vm is a waveform proxy rather than a received-edge timestamp. Do not subtract independent CSV timestamps. External common-clock measurements require compatible interfaces and are in wall time unless a validated conversion is established. If timing is unsupported, report separate rates and mark lag/phase unavailable.

For an actual paired analysis, use fixed settings, comparable conditions, observed timing and documented input history. Keep a single continuous, regularly spaced, gap-free paired interval for the basic lag sweep; if multiple valid spans are used, compute separately or aggregate eligible within-span pairs with an explicitly declared estimator. Never concatenate separated spans. Do not resample or interpolate events across gaps. The standard CC file provides Vm observations and model currents; use native presynaptic flags where available and applicable, and distinguish them from threshold crossings, numerical resets and trigger markers. Use the same event definition within a comparison. Remove or account for common periodic stimulation, and compare zero-gain, one-direction and coupled controls where the topology supports them. Correlation may also reflect shared stimulus, slow drift, similar independent rhythms or common acquisition artefacts.

### Independent lag-correlation exercise

For regularly sampled signals, define $r_{xy}(k)$ as the Pearson correlation of eligible pairs $(x_i,y_{i+k})$ at integer lag $k$, recomputing both means and variances on those pairs. Positive lag means that the second signal follows the first. Convert $k$ to model ms only using a verified sampling interval. This is a lag-dependent Pearson coefficient, not an unnormalised cross-covariance, a spike-train correlogram or a calibrated propagation delay. Retain the number of paired samples at every lag. A constant signal, too few pairs or an unsupported lag is undefined. For real data set a meaningful minimum overlap and lag range before inspecting peaks; the short artificial example uses a minimum of four pairs only for arithmetic illustration.

```python
from math import sqrt
from statistics import mean

def lag_pearson(x, y, lag, minimum=4):
    pairs = [(a, y[i+lag]) for i, a in enumerate(x)
             if 0 <= i+lag < len(y)
             and a is not None and y[i+lag] is not None]
    n = len(pairs)
    if n < minimum:
        return n, None
    a, b = zip(*pairs)
    da = [v-mean(a) for v in a]
    db = [v-mean(b) for v in b]
    scale = sqrt(sum(v*v for v in da)*sum(v*v for v in db))
    return n, sum(p*q for p, q in zip(da, db))/scale if scale else None

# Two readouts of one constructed driver; there is no x-to-y connection.
driver = [2, -1, 4, 0, -3, 5, 1, -2, 3, -4, 2, 0]
x = driver[:]
y = [None]*3 + driver[:-3]  # 3-sample delayed common-driver readout
curve = [(k, *lag_pearson(x, y, k)) for k in range(-4, 5)]
for row in curve:
    print(row)
assert lag_pearson(x, y, 3) == (9, 1.0)
assert lag_pearson(y, x, -3) == (9, 1.0)
assert lag_pearson([1]*12, y, 3) == (9, None)
assert lag_pearson(x, y, 12) == (0, None)
```

This toy vector uses `None` for unavailable observations; real nonfinite samples must be excluded and real gaps split into contiguous spans before using an analogous calculation. At lag +3, all nine paired values agree perfectly, although the two readouts have no direct connection. For a hypothetical 1 ms common grid this is +3 ms, but neither a measured delay nor evidence of causal influence. Plot the whole lag curve and overlap counts, then reverse the order of the signals and check the lag sign. Do not choose a lag merely because it maximises the coefficient. For advanced analysis, assess surrogate distributions with a declared null: e.g. shuffle independent matched trial partners within condition or circularly shift within complete stationary segments where appropriate. Preserve relevant autocorrelation and stimulus structure, never shift across missing intervals, and distinguish a descriptive control from a formal test accounting for searched lags. The short deterministic example is not suitable for a significance test.

### Phase comparison and event-based alternatives

Use complete half-open reference cycles $[a_i,a_{i+1})$ and target events $b_j$ on the same supported clock. Compute $\phi_j=2\pi(b_j-a_i)/(a_{i+1}-a_i)$, mean resultant length $R=|\sum_j e^{i\phi_j}/m|$ and direction from the argument of the mean resultant. Require valid complete cycles on both channels; retain counts of zero, one and multiple target events per cycle. The NET-06 arithmetic example (reference events 0, 50, 100, 150, 200 ms) gives $R=1$ for both targets at 0, 50, 100, 150 ms and targets at 25, 75, 125, 175 ms; their directions differ by 180 degrees. A uniform four-phase set gives $R=0$ and undefined direction. No eligible events means undefined concentration. High concentration alone does not establish one-to-one locking, and similar rates do not establish phase locking. Compare phase histograms, raster and phase slips across repeats; inspect controls for shared periodic input. For spike-train cross-correlograms as an extension, define lag direction, bin width, event-pair counts, exposure and normalisation separately rather than reuse continuous Vm correlation without explanation.

**Inputs → outputs.** Paired source files, clock and support review, stimulus and coupling settings, declared lag range/minimum overlap, event definition → lag curve and overlap table, phase summary/histogram with contributor counts, control comparison and reproducible analysis script. Compare only like conditions. External calculations are proposed teaching activities, not a claim that the GUI implements correlation fitting, surrogate tests or cross-board synchronisation.

**Sources / connections / priority.** Sources: \[T5 Chs.1–4; T6 Chs.7,10–11; O1; O5; G4, G9\]. Natural follow-ons: STA-06, EPI-03. Development priority: Advanced specialised module. Boundary: Correlation and synchrony do not establish direct connectivity or causation.

## DAT-08 — Encoding, decoding and reproducible analysis pipeline { #dat-08 }

| **Teaching intent** | Separate descriptive encoding analysis from prediction of held-out stimulus conditions, using a reproducible and leakage-aware pipeline. |
| --- | --- |
| **Audience / prerequisites** | Master’s; DAT-05 or DAT-06, STA-02. |
| **Logistics** | 60 min; 1–2 learners per computer; Python/Jupyter; constructed feature table or instructor-prepared repeated CC recordings from independent acquisition runs; no board required during analysis. |
| **Mode / stages** | Python/Jupyter inference module; stages 6–12. |
| **Spikeling relationship** | 5 — Recorded-dataset analysis; 8 — External computational comparison. |

**Learning outcomes.** Define a stimulus label and a response feature using reviewed trials; distinguish encoding (response conditional on stimulus) from decoding (stimulus prediction from response); split by acquisition group before fitting; compare to a baseline and assess held-out classification errors; record assumptions, exclusions, uncertainty and reproducibility information.

### Teaching sequence (60 min)

| Time | Activity |
| ---: | --- |
| 0–10 min | Specify target labels, observation windows, independent acquisition groups and an intended generalisation claim. |
| 10–25 min | Use DAT-05/06 to obtain a trial-level feature table; review counts, missingness and stimulus/response separation. |
| 25–40 min | Fit the simple classifier below, using training groups only; perform leave-one-training-group-out validation. |
| 40–50 min | Freeze the rule and evaluate the held-out acquisition group; compare confusion matrix, balanced accuracy and baseline. |
| 50–60 min | Save pipeline, feature dictionary, split manifest, results and model card; describe leakage and remaining uncertainties. |

Read [Python examples](../../data-analysis/example-notebooks.md), [Step measurements](../../data-analysis/step-measurements.md), [DAT-05](#dat-05), [DAT-06](#dat-06) and [SEN-05](sensory-neuroscience.md#sen-05). A proposed local panel uses two verified stimulus levels, repeated in multiple separate CC acquisition runs with both levels represented in each run, balanced or counterbalanced order, fixed preset, detector, duration and other drives. Choose one supported response window per trial (e.g. 200 ms after verified onset), with full finite observation and a reviewed event rule. Retain valid silence as count zero; flag missing/excluded trials rather than replace them with zero. Use actual stimulus labels from verified protocol evidence, not from response amplitude. The bundled three-pulse tutorial alone cannot support grouped predictive validation. More independent recordings and appropriate groups are required for an actual generalisation claim; the constructed table below is arithmetic only.

For encoding, plot per-trial response features versus known stimulus level, with individual points, group identity and descriptive variation. For decoding, predict the label from the neural response alone. A label, stimulus command/trigger amplitude, filename or acquisition identifier used as a predictor can leak the answer; do not include them as features. Define eligibility and features before looking at held-out performance. Keep all trials/windows/augmentations derived from the same raw recording in the same split; group by board/session/person as appropriate to the intended generalisation, especially when recordings share histories. Never randomly split adjacent samples or overlapping windows and describe the resulting scores as generalisation. Fit scaling, imputation (if scientifically defensible), feature selection, hyperparameters and classifier only within training folds. Keep the final test group untouched until the rule is frozen; if it is used for model selection, it is no longer an independent test. Report groups, class counts, exclusions, and undefined metrics when a class is absent. Repeated trials of one board do not establish biological replication.

### Independent grouped-decoding exercise

Each row below represents an eligible artificial 200 ms trial, with count as the only response feature. The four groups are constructed acquisition labels, not actual recordings. A one-feature classifier predicts the higher stimulus (class 1) when the count is at least the midpoint of the two training-class means. Its direction is predeclared for this toy problem; actual inhibition or nonmonotone response may violate it. No fitted transform is needed. The classifier is deliberately simple; no scientific significance or probability calibration is implied.

```python
from statistics import mean

# (group, true class, event count)
rows = [(g, label, n) for g, low, high in [
    ('G1', [1, 2], [5, 6]), ('G2', [2, 3], [6, 7]),
    ('G3', [1, 3], [4, 6]), ('G4', [3, 5], [4, 7])]
    for label, counts in enumerate((low, high)) for n in counts]
train = [r for r in rows if r[0] != 'G4']
test = [r for r in rows if r[0] == 'G4']
assert not ({r[0] for r in train} & {r[0] for r in test})

def fit(data):
    return mean([mean([n for _, y, n in data if y == label])
                 for label in (0, 1)])

def evaluate(data, threshold):
    cm = [[0, 0], [0, 0]]  # rows true, columns predicted
    for _, y, n in data:
        cm[y][int(n >= threshold)] += 1
    rates = [cm[i][i]/sum(cm[i]) if sum(cm[i]) else None for i in (0, 1)]
    return cm, mean(rates) if None not in rates else None

for group in sorted({r[0] for r in train}):
    inner = [r for r in train if r[0] != group]
    validation = [r for r in train if r[0] == group]
    print(group, evaluate(validation, fit(inner)))
threshold = fit(train)
cm, score = evaluate(test, threshold)
print(threshold, cm, score)
assert abs(threshold-23/6) < 1e-12
assert cm == [[1, 1], [0, 2]] and score == 0.75
assert evaluate([('G', 0, 2)], threshold)[1] is None
```

| Evaluation | Eligible trials | Balanced accuracy |
| --- | ---: | ---: |
| G1 validation (trained on G2, G3) | 4 | 1.00 |
| G2 validation (trained on G1, G3) | 4 | 1.00 |
| G3 validation (trained on G1, G2) | 4 | 1.00 |
| G4 held out (trained on G1–G3) | 4 | 0.75 |

The final threshold is $23/6\approx3.833$ events. On the held-out group the confusion matrix has true negatives 1, false positives 1, false negatives 0 and true positives 2. Accuracy is 3/4; balanced accuracy is the mean of the two class recalls (0.5 and 1). A constant-class baseline has balanced accuracy 0.5 when both classes are present. Four artificial trials are far too few to establish robust generalisation. Do not tune the threshold to correct the held-out error. Report training-fold results separately from final evaluation; a high validation score may reflect the constructed feature distribution rather than robust decoding. For real grouped data report per-group performance and uncertainty at the appropriate independent-group level, not confidence intervals treating all samples as independent.

### Reproducible output and model card

Save raw file references and digests, code or notebook with dependency versions, feature definitions/units, trial IDs, labels, group assignments, split manifest, exclusions and fitted threshold. Save per-trial predictions, confusion matrix, class supports and metrics separately. Re-run from immutable inputs in a fresh environment. The model card should state intended use, source/backend, protocol, population of acquisition groups, training and evaluation separation, baseline, error cases and scope of generalisation. The example is not a packaged notebook or validated decoder; a release-ready notebook and reviewed dataset belong to the resource-development stage. A successful prediction of two model stimulus levels is not evidence that a biological neuron represents a percept, that a mechanism has been identified, or that the classifier transfers to another board or protocol.

**Inputs → outputs.** Reviewed trial and feature tables, labels and source provenance → re-runnable analysis, grouped split manifest, training-only validation and held-out predictions, metric table, confusion matrix, model card and limitations.

**Sources / connections / priority.** Sources: \[T5 Chs.1–4; T6 Chs.7,10–11; O1; O5; G4, G9\]. Natural follow-ons: MET-06, EPI-03. Development priority: Advanced specialised module. Boundary: Performance can reflect confounds, leakage or repeated samples; biological coding claims require restraint.

## DAT-07–08 pilot acceptance

The numerical exercises are independent teaching references. Record local validation in the [experimental acceptance register](../experimental-acceptance.md).

| ID | Check | Evidence | Status |
| --- | --- | --- | --- |
| DAT-P15 | Paired common-time support and event definitions verified; no unsupported cross-board timing | Clock/provenance and QC review | Pending |
| DAT-P16 | Lag sign, valid-pair counts, constant/undefined cases and common-driver example reproduced | Code, curve and overlap table | Pending local learner pilot |
| DAT-P17 | Phase direction/concentration and common-drive controls interpreted without causal inference | Raster, phase histogram, repeats and control review | Pending |
| DAT-P18 | Target, response features and eligibility declared before evaluation; missing trials distinguished from silence | Feature dictionary, trial and exclusion tables | Pending |
| DAT-P19 | Independent acquisition groups remain separated; all fitted preprocessing/selection restricted to training folds | Split manifest and fitting code | Pending |
| DAT-P20 | Held-out predictions, confusion matrix, balanced accuracy, class support and baseline reproduced | Per-trial outputs and metrics | Pending local learner pilot |
| DAT-P21 | End-to-end reproducibility and scope of generalisation documented | Script/notebook, provenance and model card, instructor review | Pending |
