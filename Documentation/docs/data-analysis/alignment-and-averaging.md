# Alignment and averaging

Repeated stimulation permits a distinction between the mean response to a protocol and the variation between individual responses. The desktop electrophysiology analysis workspace supports alignment to repeated trigger cycles and extraction of individual stimulus steps. Neither operation creates new independent experimental observations.

This reference describes the implementation at [`2f6d4c7`](https://github.com/OpenSourceNeuro/Spikeling/tree/2f6d4c7). It is a source review, not a new numerical or hardware acceptance record. Start with [Recording formats and integrity](csv-format.md) and [Spike detection](spike-detection.md). Imaging and extracellular sessions use different processing methods.

## Choose the alignment method

| Analysis | Reference time | Scientific purpose |
| --- | --- | --- |
| Stimulus cycles | Recorded trigger onset | Repeated periodic signals or complete repeated protocols |
| Detected or scheduled steps | Individual input-step onset | Separate responses by input amplitude and duration |
| Manual step timing | Entered schedule relative to trigger or first anchor | Known protocols without reliable automatic step edges |
| Average step traces | Step onset, grouped by protocol and input level | Estimate a mean response while retaining per-lag sample coverage |

Use the Recording workspace to inspect the input, trigger, voltage, current, units, acquisition metadata and gaps. Detect spikes before averaging if firing-rate or raster outputs are required. Open **Align & Average**, choose cycles or steps, and inspect the resulting alignment before interpreting the mean. GUI captions may vary by version or language.

## Repeated stimulus cycles

### Trigger interpretation and repetition period

`trigger_onsets` identifies a transition into the exact value 1 when the preceding trigger is finite, is not 1, and no identified gap separates the samples. A legacy first-sample marker is included only when the first two values are 1 and 0 without a gap. A trigger is a protocol marker, not necessarily a stimulus edge or spike.

For successive observed trigger times $t_k$, calculate $d_k=t_{k+1}-t_k$. In the ordinary cycle path, at least two onsets are required. The implementation sorts these intervals and identifies the most supported interval neighbourhood within one nominal sample interval $h$ on either side. If the equally best-supported candidate periods span more than $h$, the period is ambiguous and alignment fails. Otherwise the median interval within the selected neighbourhood defines cycle duration $T$.

Two triggers can provide a period estimate, but cannot demonstrate repeatability. Inspect the original trigger intervals and stimulus traces rather than relying solely on the reported duration. Missing markers, nested triggers or an irregular protocol may lead to an inappropriate period.

### Verified custom stimulus timing

A separate path can match a recorded board protocol to a saved custom stimulus CSV. It requires accepted board metadata describing exactly one identifiable custom protocol (name, sample count and nominal step interval), a matching file under `Data/Stimuli/`, finite stimulus values and a single nonzero trigger at the first row. The protocol must contain nonzero constant-level pulses with sufficient recovery at the end.

The observed pulses are checked against the expected pulse count, onset and offset positions, level and continuity. The implementation allows 2 ms onset differences and 3 ms falling-edge differences, and compares the middle portion of each pulse with the expected level within 0.5 percentage points. The resulting matched cycles use the protocol duration, not a newly inferred period. These are implementation tolerances, not instrument accuracy specifications. A filename match is not cryptographic proof that a stimulus file is the original; retain the exact protocol file separately. If matching fails, the ordinary trigger-based cycle path is used.

### Shared relative-time grid

For an accepted onset $t_k$, let $\tau=t-t_k$. With nominal sample interval $h$ and cycle duration $T$, the implementation defines

$$
M=\max(1,\operatorname{round}(T/h)),\qquad
\tau_j=jT/M,\quad j=0,\ldots,M-1.
$$

The endpoint $T$ is excluded so the next cycle's first sample is not counted twice. The output grid interval can differ slightly from $h$ due to rounding. In the ordinary path, cycles followed by an interval differing from $T$ by more than $h$ are rejected. The code checks the recording end, overlap with subsequent onsets and identified gaps within the selected sample span. The final observed sample can support at most one nominal interval. The last cycle may be used without a subsequent trigger if its window fits these checks.

Verified protocol cycles can have an earlier effective end than the planned grid; unsupported positions are masked. The number of excluded cycles is relative to the onset list used for alignment, so the verified-protocol path does not necessarily count all unmatched original triggers as exclusions.

```mermaid
flowchart TD
    A[Inspect recording and trigger] --> B{Verified custom timing available?}
    B -->|Yes| C[Use matching protocol and cycles]
    B -->|No| D[Estimate period from trigger intervals]
    C --> E[Check cycle windows and continuity]
    D --> E
    E --> F[Construct common relative-time grid]
    F --> G[Resample signals and preserve event times]
    G --> H[Mean traces and raster]
```

### Resampling and averaging

| Quantity | Cycle alignment behaviour |
| --- | --- |
| Stimulus | Hold previous recorded value |
| Voltage and current | Linear interpolation, with out-of-range values undefined |
| Reciprocal-ISI rate | Hold previous recorded rate; undefined rates remain undefined |
| Spike events | Retain original event times relative to trigger; no voltage interpolation to estimate spike time |

A held value is the value at the latest sample at or before the target time, with a small numerical tolerance. Linear interpolation between two finite samples $x_a,x_b$ at $t_a,t_b$ gives

$$
x(t)=x_a+(x_b-x_a)\frac{t-t_a}{t_b-t_a}.
$$

The cycle path checks identified time gaps, but does not independently segment every trace by finite-value support as the step-average path does. Missing values can therefore affect interpolation and coverage. Inspect individual repetitions. Neither interpolation nor a regular recorded time axis reconstructs lost upstream board packets.

The displayed mean is computed independently at each aligned time for each signal:

$$
n_j=\sum_k \mathbf{1}_{\mathrm{finite}}(x_{kj}),\qquad
\bar{x}_j=\frac{1}{n_j}\sum_{k:\,x_{kj}\ \mathrm{finite}}x_{kj}.
$$

If $n_j=0$, the result is undefined. The GUI overlays individual repetitions and their mean; it does not calculate a confidence band. The mean of defined reciprocal-ISI rates is not an exposure-normalised PSTH or total spike count divided by trial duration. See [Spike detection](spike-detection.md) for those distinctions.

## Individual steps and sweep review

### Automatic detection

The step detector uses an input baseline $B$ and positive tolerance $\epsilon$. Samples above $B+\epsilon$ are positive excursions, below $B-\epsilon$ negative excursions, and all other finite samples baseline. Nonfinite samples are separate invalid states. Boundaries are created at changes of state, detected gaps and trigger onsets. Both positive and negative steps can therefore be detected.

A candidate is measured as the median departure from baseline. Its onset is considered known when it coincides with a trigger or follows an observed baseline sample without a gap; a known offset requires return to baseline without a gap. Complete candidates shorter than the minimum duration are omitted. Incomplete edges, a peak-to-peak departure greater than $2\epsilon$, or duration disagreement greater than one sample interval with an entered expected duration are flagged. Flagged steps cannot be included in the standard sweep analysis.

The detector is designed for plateaux. A ramp or sine wave can produce an excursion without a stable plateau; do not interpret this as a calibrated current or voltage step.

### Recorded schedules and measured edges

The automatic preview first attempts the recorded step schedule when available for stimulus intensity or command voltage. It checks valid scheduled levels and positive integer durations in samples. For an intensity schedule, an observed rise within approximately 2 ms of the marker may refine the start if pulse width agrees within 3 ms and level agrees within the larger of the entered tolerance or 0.5 percentage points. Baseline-level steps may still be represented by the schedule. The recorded window must be available; a direct voltage schedule additionally checks command agreement within 0.005 mV.

For command voltage, the preview uses recorded holding and active command samples to determine the change from holding. A scheduled level is not evidence that the actual membrane voltage equals that command. When a compatible board custom stimulus file can be verified and no usable intensity schedule exists, the preview can use matched observed pulse edges. Otherwise it detects excursions on the selected input. These paths preserve distinct alignment provenance in the settings.

### Manual timing

A known protocol can be entered as first-step offset, on-time, off-time and steps per series. Detected trigger times serve as series anchors when available. Without triggers, specify a first anchor within the recording and a series pause. For zero-based step index $p$, first-step offset $a$, on-time $T_{\mathrm{on}}$, and off-time $T_{\mathrm{off}}$, the proposed onset is

$$
t_p=t_{\mathrm{anchor}}+a+p(T_{\mathrm{on}}+T_{\mathrm{off}}).
$$

Without triggers, the series repetition interval includes the first offset, the entered number of on/off pairs and the pause. The code checks bounds, continuity and available input samples. Manual timing is a proposed schedule, not proof of actual input transitions; inspect the original recording and exclude invalid candidates.

### Baseline, active step and recovery

For a step from $t_{\mathrm{on}}$ to $t_{\mathrm{off}}$, the requested pre-step and post-step windows are clipped by the recording bounds and the neighbouring steps. The active interval is half-open: onset is included, offset excluded. The code uses a small numerical tolerance at time boundaries. A clipped baseline or recovery is reported independently of a step's own validity.

| Region | Purpose |
| --- | --- |
| Baseline | Pre-step state and reference measurements |
| Active step | Response to the selected input |
| Recovery | Return towards baseline, after-effects and adaptation |

Review every candidate in the overview and aligned plots. Retain inclusion/exclusion choices and the reasons for exclusion. A missing baseline may invalidate a baseline-dependent metric without invalidating every other measurement. Do not silently substitute zero for missing observations.

## Average step traces

The step-summary controller groups included sweeps by protocol duration and, when applicable, measured holding level, then groups by input level using the selected tolerance. The mean input level is the arithmetic mean of the grouped input levels. Grouping and step measurements are distinct from waveform averaging. The optional silent-sweep filter retains only sweeps with a defined detected spike count of zero; missing counts are not treated as silence.

The relative grid is spaced by the nominal sample interval, extending from the requested baseline (rounded down to whole sample intervals) through the longest selected active step and requested recovery. The implementation accumulates the selected input and response separately:

1. Divide each sweep into baseline, active and recovery regions.
2. Split each signal within each region at missing samples and identified gaps.
3. Interpolate only inside the finite segment's observed time support (with a small floating-point tolerance). Both input and response use linear interpolation here.
4. Accumulate sums and contributing sweep counts independently for each signal and lag.
5. Divide by the local count, leaving undefined values where no sweep contributes.

There is no automatic baseline subtraction in these average traces. Baseline-dependent scalar measurements are separate operations. The average may have changing coverage, especially in clipped windows, and the number of contributing sweeps can differ between input and response. The averaged step waveform is not a single observed trial.

### Numerical example: varying coverage

| Relative time (ms) | Sweep A (mV) | Sweep B (mV) | Sweep C (mV) | Mean (mV) | Contributors |
| ---: | ---: | ---: | ---: | ---: | ---: |
| -1 | -65 | -67 | unavailable | -66 | 2 |
| 0 | -60 | -62 | -64 | -62 | 3 |
| 1 | -50 | unavailable | -54 | -52 | 2 |
| 2 | unavailable | unavailable | unavailable | undefined | 0 |

This arithmetic example is illustrative, not a recording or execution of the application. A grand mean must not treat unavailable values as zero. For uncertainty estimates, preserve individual sweeps and the experimental unit; repeated sweeps from the same model or board are not independent biological replicates.

## Exports and reproducibility

| Output | Contents and limits |
| --- | --- |
| `<neuron>_means.csv` | Mean cycle stimulus, selected voltage and current, optional mean rate; total included cycles, but no per-lag contributor count |
| `<neuron>_cycles.csv` | Included sweep numbers, trigger times and estimated duration |
| `<neuron>_rasterplot.csv` | Relative spike times and sweep numbers when spike detection was performed; empty sweeps require the cycle list to identify |
| `<recording>_step_averages.csv` | Protocol, input level, selected neuron, total sweeps, relative time, mean input/response and separate input/response contributor counts |

Cycle exports include recording identity and acquisition context when available. Step-average exports include grouping context and counts but are not a complete record of analysis settings or raw samples. Keep original files, sidecars, stimulus files, selected input and response, alignment method, thresholds, windows, grouping tolerances, exclusion decisions and GUI commit or version. Save derived data separately and avoid accidental reuse of export filenames. Inspect saved numerical data, not only plots.

## Proposed numerical acceptance cases

These are proposed regression specifications; the source audit does not claim that they have been executed.

| ID | Constructed input | Expected result |
| --- | --- | --- |
| AA-01 | Triggers at 0, 10, 20 ms on a 0.1 ms grid; first marker is a one-sample pulse | Period 10 ms and 100 relative samples per complete cycle |
| AA-02 | Competing trigger intervals with equally supported, separated periods | Ambiguity reported rather than silently selecting a period |
| AA-03 | Incomplete final cycle or a gap inside a cycle | Invalid cycle excluded |
| AA-04 | Target between samples with changing stimulus and voltage | Held stimulus; interpolated voltage in cycle alignment |
| AA-05 | Positive and negative stable steps with return to baseline | Both polarities detected with signed amplitude |
| AA-06 | Nonfinite sample or missing onset/offset | Incomplete candidate flagged or unsupported region excluded |
| AA-07 | Scheduled zero-intensity step and compatible recorded window | Retain schedule-defined step despite absent distinct excursion |
| AA-08 | Two adjacent steps with overlapping requested pre/post windows | Clip baseline/recovery at neighbouring step boundaries |
| AA-09 | Multiple sweeps with different finite support | Local signal-specific contributor counts and finite-only means |
| AA-10 | Step edge and a missing interval on the relative grid | No interpolation across region boundaries or missing samples in step averages |
| AA-11 | No detected spikes versus undefined count | Silent filter retains only defined zero counts |
| AA-12 | Cycle and step average exports | Relative time, grouping and included counts agree with the reviewed analysis |

## Source references

Immutable source snapshot at `2f6d4c7`:

- [Cycle alignment and trigger interpretation](https://github.com/OpenSourceNeuro/Spikeling/blob/2f6d4c7/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/features/electrophysiology_data_analysis/recording.py)
- [Step detection and sweep review](https://github.com/OpenSourceNeuro/Spikeling/blob/2f6d4c7/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/features/electrophysiology_data_analysis/sweep_analysis.py)
- [Sweep controller](https://github.com/OpenSourceNeuro/Spikeling/blob/2f6d4c7/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/features/electrophysiology_data_analysis/sweep_view.py)
- [Step grouping and average traces](https://github.com/OpenSourceNeuro/Spikeling/blob/2f6d4c7/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/features/electrophysiology_data_analysis/step_summary.py)
- [Step summary and export controller](https://github.com/OpenSourceNeuro/Spikeling/blob/2f6d4c7/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/features/electrophysiology_data_analysis/step_summary_view.py)
- [Cycle display and exports](https://github.com/OpenSourceNeuro/Spikeling/blob/2f6d4c7/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/features/electrophysiology_data_analysis/page.py)

Related documentation: [Common workflows](../user-guide/common-workflows.md), [Stimulus recipes](../experiments/stimulus-recipes.md), [Recording and export](../user-guide/recording-and-export.md) and [Data analysis overview](index.md).
