# Step measurements and response curves

The Step Summary view groups measurements from reviewed sweeps of a single electrophysiology recording. It supports excitability experiments, current-clamp input–output relationships and voltage-clamp current measurements. Begin with [Alignment and averaging](alignment-and-averaging.md), [Spike detection](spike-detection.md) and [Recording formats](csv-format.md). This reference describes the source at [`2f6d4c7`](https://github.com/OpenSourceNeuro/Spikeling/tree/2f6d4c7); it is not a new experimental acceptance record.

## Prepare a measurement

1. Load a compatible CC or VC recording and inspect its source, units, timing and command channels.
2. In Align & Average, select the individual-step workflow. Choose the alignment input and detection or manual timing method, then preview the candidate steps.
3. Set baseline, recovery and late measurement windows. Inspect clipping, step edges, the response and any exclusion reason. Exclude unsuitable sweeps before calculating the summary.
4. Choose the neuron and response signal (voltage or current). For spike-based measurements, run voltage-threshold detection. Main-neuron spike metrics are not offered in the VC Step Summary.
5. Open Step Summary, select the input axis, input tolerance, protocol and measurement. Inspect individual points and export the summary and contributing sweeps.

The input used to find step edges need not be the same quantity used as the summary's horizontal axis. Changing the summary axis does not re-extract the original sweeps. Inspect the alignment when switching axes. Use [Average step traces](alignment-and-averaging.md) to review the shape of the response as well as scalar measurements.

## Define the measurement windows

For onset $t_0$, offset $t_1$, actual reviewed baseline start $b$ and requested late duration $L$, the baseline is $[b,t_0)$, active step is $[t_0,t_1)$, and late window is $[\max(t_0,t_1-L),t_1)$. Recovery is outside the active measurement. The baseline and recovery can be clipped by recording boundaries and adjacent steps. Onset is included and offset excluded, with a small numerical tolerance of one millionth of the nominal sample interval in the sample lookup.

```mermaid
flowchart TD
    A[Reviewed sweep] --> B{Included and no step issue?}
    B -->|No| C[Exclude from summary]
    B -->|Yes| D[Check input and response windows]
    D --> E[Calculate available response metrics]
    D --> F[Identify input and protocol group]
    E --> G[Group statistics and individual points]
    F --> G
    G --> H[Inspect sweep and export results]
```

The numerical `window_available` check requires at least one sample, finite signal values, no gap flags within the window and no gap flag immediately after the window unless it ends at the recording boundary. A clipped window is not automatically rejected; an available shortened baseline can still contribute a measurement. Inspect its actual length. The active response must pass the window check before the late response is calculated, even if the late portion alone is finite. Metrics can be missing independently, and a sweep with a step issue produces no measurements.

## Voltage and current response metrics

Let $x_i$ be the selected response, $B$ its arithmetic baseline mean, $A$ the active samples and $W$ the late samples. With a valid baseline and active response, define $d_i=x_i-B$.

| GUI measurement | Calculation | Interpretation |
| --- | --- | --- |
| Baseline | $B=\operatorname{mean}_{i\in[b,t_0)}x_i$ | Absolute pre-step level |
| Peak change | $d_{i^*}$, where $i^*=\arg\max_{i\in A}\lvert d_i\rvert$ | Largest absolute excursion, retaining sign; first maximum in a tie |
| Peak inward ΔI | $\min_{i\in A}d_i$ | Minimum change in current, in nA when recording is VC |
| Peak outward ΔI | $\max_{i\in A}d_i$ | Maximum change in current, in nA when recording is VC |
| Late response / late mean current | $\operatorname{mean}_{i\in W}x_i$ | Absolute late level, not baseline-subtracted |
| Late change | $\operatorname{mean}_{i\in W}x_i-B$ | Baseline-subtracted late level |

The inward/outward options are exposed for VC current responses, including synaptic current channels; only the main-neuron clamp-current response with the command-voltage axis is designated an I–V curve by the view. The extrema are not constrained to opposite signs, do not isolate channel-specific currents and may include transients. They are extrema of sampled values, with no interpolation of the peak, smoothing or fitted kinetic model. A late mean is not a proof of steady state. The arithmetic means are sample-weighted, not time-weighted integrals on irregular grids.

A missing baseline prevents baseline-subtracted peak and late-change calculations but does not by itself prevent an absolute late mean. A missing active response prevents peak and late measurements. The spike calculation uses voltage validity separately from the selected response signal.

### Worked current example

Suppose a valid baseline contains values -0.2 and -0.2 nA, and the active current samples are -1.2, -2.2, -0.7 and +0.3 nA. If the last two samples form the late window, the baseline is -0.2 nA; peak change and peak inward change are -2.0 nA, peak outward change is +0.5 nA, absolute late mean is -0.2 nA, and late change is 0 nA. These are synthetic arithmetic examples, not measurements from a device. Choose the late window from the actual response kinetics and retain the same definition across conditions.

## Spike-based response metrics

The underlying detector uses the crossing rule in [Spike detection](spike-detection.md). It counts events with indices in the active sample interval only, provided the active voltage window is valid. For $N$ events in a step of duration $T=t_1-t_0$ in ms,

$$
f_{\mathrm{step}}=1000N/T,\qquad
\lambda=\max(0,t_{\mathrm{first}}-t_0).
$$

The count-based rate differs from the reciprocal-ISI trace in the Recording view. A valid 200 ms step containing 5 events gives 25 Hz. A valid silent step has count and rate zero; first-spike latency is undefined. A sweep with invalid voltage has no count or rate rather than a zero count. First-spike latency is a sample-resolution observation, not a sub-sample threshold estimate. The mean latency at an input level is conditional on sweeps with a defined first spike.

For firing probability, each sweep with a defined count contributes 100 if it contains at least one spike and 0 otherwise. Its group mean is $100n_{\mathrm{spiking}}/n_{\mathrm{defined}}$ percent. Report the denominator; excluded or invalid sweeps do not become failures. The optional silent-sweeps filter retains only points whose defined count is zero. It changes the population and should not be used to estimate unconditional firing probability or F–I curves. These are model-neuron events; see the backend event caveats in [GUI features](../gui/features.md).

## Choose the input axis

| Axis | Input level used in the summary | Units |
| --- | --- | --- |
| Recorded stimulus change | Reviewed step amplitude, or measured active median minus baseline median when switching from a command alignment | % (percentage points of stimulus scale) |
| Command current | Median of active command samples | a.u. |
| Command voltage | Median of active command samples | mV |

For a command axis the baseline and active command windows must both pass the availability check, and each window's peak-to-peak command range must not exceed the input tolerance. The median baseline command supplies the holding level. A sweep with unstable or unavailable command is skipped for this summary axis. For scheduled board voltage-command sweeps with accepted board metadata, the settled-command path trims the first and last floor(n/4) samples from each baseline and active command window before computing stability and medians. It does not trim the response metrics. Do not equate this plateau estimate with the instantaneous membrane voltage or a calibrated analogue input. Other source types and unscheduled steps do not receive that particular trimming rule.

The view initialises the command tolerance to 0.05 in the selected command units. For the stimulus axis it uses the stored edge tolerance if available through the settings lookup, otherwise 0.001. Check the displayed value after changing axis. The tolerance controls both command stability and grouping, not the uncertainty of the measurement instrument. Recorded stimulus percentage is not a physical current or voltage calibration. The emulator CC command-current field describes patch plus direct stimulus, not the entire synaptic, noise and photoreceptor drive; see [CSV format](csv-format.md).

## Protocol and input-level grouping

The summary first sorts sweeps by duration and holding level and groups them when duration differs from the first sweep in the candidate group's duration by no more than one nominal sample interval, and the holding-level range remains within the input tolerance. Scheduled duration is preferred when present; otherwise observed offset minus onset is used. Stimulus-axis points have no measured holding level, so grouping on that axis does not ensure identical holding conditions.

Within the selected protocol, levels are sorted and grouped so that the difference from the smallest level in the group does not exceed the input tolerance (with a tiny numerical epsilon). This is not single-linkage clustering: with levels 0, 0.04 and 0.08 and tolerance 0.05, the first two form a group and the third forms another. The plotted group level is the arithmetic mean of all input levels in that group, including points whose chosen response metric is undefined.

A protocol group does not enforce equal noise, drugs, presynaptic drive, recovery interval or numerical model state. Keep those conditions fixed independently. Do not pool incompatible conditions merely because their command and duration match.

## Group statistics and dispersion

For each input-level group the view reports the total included points `n`, number of defined measurements `defined`, mean and sample standard deviation (`sd`). For $m$ defined scalar measurements $y_k$,

$$
\bar y=\frac{1}{m}\sum_{k=1}^m y_k,\qquad
s=\sqrt{\frac{1}{m-1}\sum_{k=1}^m(y_k-\bar y)^2}.
$$

The mean is missing if $m=0$ and the standard deviation is missing if $m<2$. The plot shows individual points with small horizontal offsets for readability, a line joining group means and mean ± one sample SD for defined groups other than firing probability. Horizontal offsets are not measured differences in command. The probability metric is shown without SD bars; the exported group statistics can still contain the SD of its individual 0/100 values. The bars are not SEM or confidence intervals. The view does not perform significance testing or fit an F–I or I–V model. Repeated sweeps within one recording are not necessarily independent biological replicates.

For example, counts 0, 2 and 4 over identical 100 ms steps correspond to rates 0, 20 and 40 Hz, mean 20 Hz and sample SD 20 Hz. If a fourth sweep lacks a valid voltage window but remains in the input group, `n=4`, `defined=3`. Firing probability is 2/3 (about 66.7%), not 2/4. Use the individual-points file to inspect the missing value.

## Scientific interpretation

### F–I relationships

Use CC and an available command-current axis, hold the neuron preset, other drives and step durations constant, and choose firing rate or count. The current is in the recorded model units. If only stimulus percentage is available, label the result stimulus–response rather than a calibrated F–I curve. The first tested level that elicits a spike depends on duration, noise and history; the summary does not fit rheobase or gain. Inspect silent trials, latency and adaptation as complementary measures. See [Excitability and threshold](../experiments/excitability-and-threshold.md).

### I–V relationships

Use VC, main-neuron current response and the recorded command-voltage axis. Select a single holding-level and duration group. Choose absolute late current or a defined baseline-relative metric and label it accordingly. Actual Vm can differ from command because of access resistance, solver dynamics and other limitations; inspect both before interpreting conductance or reversal potential. Peak changes can combine capacitive, leak and active components. A slope from a modelled I–V plot is not automatically a measured biological membrane conductance. See [Patch-clamp-style labs](../experiments/patch-clamp-style-labs.md) and [Neuron Interface](../user-guide/neuron-interface.md). Keep control and virtual drug recordings separately; comparative subtraction is a distinct workflow.

## Export and reproducibility

The reviewed-sweep export uses `<recording>_<neuron>_<vm-or-current>_sweeps.csv` and includes all candidate rows, inclusion/exclusion, baseline and recovery clipping, timing, protocol position, settings, threshold and available metrics. Excluded measurements are empty. Step Summary exports `<recording>_<neuron>_<metric>_step_summary.csv` (group statistics) and `<recording>_<neuron>_<metric>_step_points.csv` (per-point input level, holding level, onset, duration and metric). Both retain recording identity, condition, settings, selected response, axis, tolerance, protocol and silent filter. Undefined values are left blank. The summary export only includes the selected metric, not every possible measurement; export each required metric separately. Keep derived outputs separate from original recordings. Reusing an output name can overwrite earlier results; use separate folders or rename exports before changing settings.

## Proposed numerical acceptance cases

These are regression specifications, not executed tests or physical acceptance records.

| ID | Input or condition | Expected result |
| --- | --- | --- |
| SM-01 | Worked current example above | Signed extrema, absolute late and late change as stated |
| SM-02 | Missing baseline, valid active and late response | Absolute late defined; peak and late change missing |
| SM-03 | Gap inside active window | Affected active response metrics absent; no invented zeros |
| SM-04 | 200 ms step, five detected events | Count 5, rate 25 Hz; offset event excluded |
| SM-05 | Valid silent step and invalid voltage step | Silent count/rate 0, latency absent; invalid count/rate absent |
| SM-06 | Input levels 0, 0.04, 0.08, tolerance 0.05 | Two level groups, no chaining |
| SM-07 | Distinct holding levels or durations beyond tolerances | Separate protocol groups |
| SM-08 | Command range exceeds tolerance | Skip point for command-axis summary |
| SM-09 | Rates 0, 20, 40 Hz plus one missing measurement | n=4, defined=3, mean=20, sample SD=20 Hz |
| SM-10 | Two spiking, one silent, one invalid | Probability 66.7% among defined measurements |
| SM-11 | Main-neuron VC current vs command voltage | I–V designation; no main-neuron spike metrics |
| SM-12 | Inspect and export a filtered group | Points, settings, missing values and group statistics agree |

## Source references

- [Sweep extraction and measurement](https://github.com/OpenSourceNeuro/Spikeling/blob/2f6d4c7/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/features/electrophysiology_data_analysis/sweep_analysis.py)
- [Step summary calculations](https://github.com/OpenSourceNeuro/Spikeling/blob/2f6d4c7/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/features/electrophysiology_data_analysis/step_summary.py)
- [Step Summary view and export](https://github.com/OpenSourceNeuro/Spikeling/blob/2f6d4c7/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/features/electrophysiology_data_analysis/step_summary_view.py)
- [Sweep review controller](https://github.com/OpenSourceNeuro/Spikeling/blob/2f6d4c7/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/features/electrophysiology_data_analysis/sweep_view.py)

Further reading: [Alignment and averaging](alignment-and-averaging.md), [Spike detection](spike-detection.md), [Data analysis overview](index.md).
