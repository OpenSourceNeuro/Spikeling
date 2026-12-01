# Comparative experimental analysis

Use **Compare** in Spikeling Data Analysis to examine two experimental conditions with comparable stimulus protocols. This reference describes the desktop implementation at [`2f6d4c7`](https://github.com/OpenSourceNeuro/Spikeling/tree/2f6d4c7), not a new experimental acceptance record. The signals originate from model neurons, not biological tissue. Read [Recording formats](csv-format.md), [Spike detection](spike-detection.md), [Alignment and averaging](alignment-and-averaging.md) and [Step measurements](step-measurements.md) first.

## Define the conditions and analysis recipe

Load a reference and a comparison CSV, or assign reviewed sweeps from the current recording. Give each condition a distinct name and choose its model-time interval. Intervals from the same recording identity must not overlap. Both conditions must have the same clamp mode. CC pharmacology requires CC and VC pharmacology requires VC. Reviewed sweeps are reused for step comparisons only if the selected input source matches the reviewed source; changing the input can cause new detection instead.

| Preset | Input evidence | Response and metrics |
| --- | --- | --- |
| CC pharmacology | Recorded stimulus or command current | Vm; count, step firing rate, first-spike latency, spiked (%) |
| VC pharmacology | Recorded stimulus or command voltage | Main clamp current; peak inward/outward change, late mean, signed peak change |
| STP paired pulse | Recorded presynaptic events or stimulus-pulse proxy | Selected Vm or current; responses 1 and 2, paired-pulse ratio |
| STP train | Recorded presynaptic events or stimulus-pulse proxy | Selected Vm or current; amplitude, detected-response probability, successful-response amplitude |

Select the same neuron, response quantity, input provenance, measurement windows and detector settings for both conditions. A current response is in a.u. in CC or nA in VC; voltage is in mV. Do not mix these units. The input baseline used for stimulus detection is not the response baseline used to measure changes. Trace display limits are not automatically the measurement limits.

Inspect individual trials and acquisition metadata. Control model parameters, holding command, stimulus waveform, noise, other inputs, STP and release state, pharmacology, prior stimulation and recovery. Matching recorded command levels does not establish that the board applied all GUI settings, that actual Vm matched command voltage, or that hardware and emulator dynamics agree.

## Protocol matching

The step-comparison code uses reviewed steps, recorded schedules where available, or detection on the selected input. Candidate trials must fit within the selected condition interval, including their required baseline. Step issues exclude candidates. The matched key for CC/VC contains input amplitude relative to holding, duration (scheduled duration when available) and holding level. Command holding is estimated from baseline samples. For scheduled voltage steps, stable measured holding and active command plateaux are required; the board-specific settled-window trim is described in [Step measurements](step-measurements.md). The scheduled stimulus level can supply amplitude for an unreviewed stimulus schedule.

| Preset | Matching key |
| --- | --- |
| CC / VC | Input change, duration, holding |
| CC / VC with history matching | Above plus exact pulse position and preceding off interval; trials lacking either are excluded |
| Paired pulse, event source | Interpulse interval |
| Paired pulse, stimulus proxy | Interval, both amplitudes, both pulse durations |
| Train, event source | Exact train pulse count and probe presence; all consecutive onset intervals |
| Train, stimulus proxy | Above plus all pulse amplitudes and durations |

Amplitude and time tolerances are expressed in the respective input units and model milliseconds. Within each condition, sorted keys are grouped using bounds on the full range of each key component, not a chain of successive nearest neighbours. For a cross-condition match, the combined bounds must satisfy the same tolerances. A match is accepted only if each group has exactly one compatible counterpart in the other condition. Unmatched and ambiguous groups remain separate. This does not require equal sweep counts and does not pair individual sweeps.

```mermaid
flowchart TD
    A[Reference condition] --> C[Extract trials and matching keys]
    B[Comparison condition] --> C
    C --> D[Group within each condition]
    D --> E{Unique compatible group on both sides?}
    E -->|Yes| F[Overlay and compare defined measurements]
    E -->|No| G[Report unmatched or ambiguous group]
    F --> H[Export trials and summary]
```

A wide tolerance can merge scientifically different protocols. A narrow tolerance can discard valid comparisons if commands differ by quantisation or timing uncertainty. Report the tolerance and rejected counts; inspect matched input traces. History matching is a limited proxy for previous stimulation, not a reconstructed synaptic or neuronal state.

## CC and VC comparison metrics

Individual CC and VC step metrics follow [Step measurements](step-measurements.md). The active window includes onset and excludes offset. Response baselines are local pre-step means; late means use the final requested window clipped to the step. Undefined measurements are omitted from metric summaries rather than treated as zero. For CC, the proportion of sweeps with at least one spike uses only defined spike counts.

For a metric $m$, the reported scalar difference is

$$
\Delta m=\overline{m}_{\mathrm{comparison}}-\overline{m}_{\mathrm{reference}}.
$$

Each mean uses the defined measurements in its own group. Sample SD uses $n-1$ degrees of freedom and is undefined for fewer than two observations. These are descriptive statistics. Repeated sweeps within one file are not independent biological replicates; no paired statistical test or confidence interval is computed. For example, reference values 4 and 6 nA and comparison values 2, 3 and 4 nA yield means 5 and 3 nA and a difference of -2 nA, not three paired differences.

## Voltage-clamp difference traces

Select VC pharmacology and enable the difference display. Read the selected minuend and subtrahend labels, especially when using virtual channel blockers. For comparison minus reference,

$$
I_{\mathrm{diff}}(\tau)=\frac{1}{n_C}\sum_{j=1}^{n_C} I_{C,j}(\tau)
-\frac{1}{n_R}\sum_{j=1}^{n_R} I_{R,j}(\tau).
$$

The implementation aligns traces relative to each onset and restricts the common grid to the intersection of their time ranges. The grid interval is the largest nominal sample interval among the trials. It inserts breaks at flagged gaps and interpolates linearly only within finite contiguous segments. Ordinary means (not missing-value-skipping means) propagate a missing contribution, so a difference at a grid point requires every contributing trace to have support there. No extrapolation across missing spans is performed. Display-window changes can alter the plotted range; the difference I–V calculation uses its own full trial traces.

No automatic per-sweep baseline subtraction, leak correction, access-resistance correction or compensation for command mismatch is performed. With inward-negative currents, if control is -5 nA and the blocked condition is -1 nA at the same time, blocked minus control is +4 nA. Control minus blocked is -4 nA. Neither is proof of an isolated channel current: other simulated currents and state changes may differ. Verify the direction, command, actual Vm, holding, solver and other drug settings before attributing a difference to a mechanism.

### Difference I–V measurement

The difference I–V option requires the recorded voltage-command source and difference mode. For each matched group the x coordinate is the mean absolute command level (holding plus change) across both conditions. The y coordinate is the signed minimum of the difference current in the selected non-negative relative-time window:

$$
I_{\min}=\min_{\tau\in[t_a,t_b]} I_{\mathrm{diff}}(\tau).
$$

The routine checks endpoint coverage to within its sample-grid tolerance and requires all selected grid values to be finite. It includes grid points within both window bounds (with a small floating-point tolerance). Unsupported windows produce undefined values. It reports the time of the minimum. The plotted connecting line is restricted to distinct command levels with compatible holding and duration and complete group measurements; otherwise inspect individual points. The minimum need not be inward, and reversing direction changes the minimum into the negative of the previous maximum, not necessarily the negative of the previous minimum.

A difference of per-trial peaks, a peak of a mean difference trace, and a difference of late means answer different questions. Do not interchange them. The generic comparison summary always exports comparison minus reference for scalar metrics, independent of the selected trace-subtraction direction.

## Presynaptic event provenance

Prefer recorded event channels when their meaning is established. The numbered event channels use the decoder described in [Spike detection](spike-detection.md): emulator `sample_flag` metadata selects rising-edge interpretation, while otherwise positive finite rows are treated as events. The generic unnumbered event channel in Compare uses a transition from non-positive to positive between finite adjacent samples, excluding flagged gaps. These pathways are not interchangeable. In particular, a voltage-high flag is not necessarily a native numerical reset or a physical TTL edge.

Stimulus pulses used as proxies are detected departures from the selected input baseline. They are commands, not proof that presynaptic spikes occurred or that a release event took place. Keep questionable pulse candidates in the sequence for review: dropping them could turn an actual train into an apparent pair. Record the chosen event source in every comparison.

## Paired-pulse responses

Consecutive events are partitioned where the onset-to-onset interval exceeds the maximum pair interval. Only groups of exactly two events qualify. The algorithm requires both pulses to be free of step issues and the baseline/response interval to fit within the condition and avoid adjacent groups. The response window must not exceed the interpulse interval. A zero-length or invalid baseline makes the associated measurement undefined.

For each pulse $p$, measure the signed greatest absolute change relative to its own immediate pre-pulse mean $B_p$:

$$
A_p=x_{i^*}-B_p,\qquad i^*=\arg\max_{i\in W_p}|x_i-B_p|.
$$

The second baseline starts no earlier than the end of the first response window. This avoids including that measurement window but cannot remove residual synaptic current or adaptation. Compare equivalent baseline choices and response windows. A response may include intrinsic spikes or other currents; it is not automatically an isolated postsynaptic potential/current.

The per-pair ratio is $\mathrm{PPR}=A_2/A_1$ when both amplitudes are defined and $|A_1|$ meets the positive ratio floor. No absolute value is taken in the quotient. A small or missing first response gives an undefined ratio, not zero or infinity. For -2 and -3 nA the ratio is 1.5; for -2 and +3 nA it is -1.5. A value above one with same-polarity responses can indicate facilitation in this protocol; below one can indicate depression. Sign reversals, nonlinear excitability and response overlap complicate interpretation. The group mean is the mean of defined per-pair ratios, not the ratio of group means.

## Train responses and recovery probes

The train detector partitions events at gaps exceeding the maximum within-train interval (with a small numerical tolerance). A train must contain at least three pulses. An optional recovery probe is a singleton in the immediately following event group, within the configured maximum recovery gap; the GUI requires that maximum to exceed the within-train gap. A probe is not part of the train pulse count. Train keys retain every onset interval and, for stimulus proxies, every pulse level and duration.

The full input interval must have valid continuous support so missing samples cannot silently change the observed pulse count. Each pulse uses a local baseline starting no earlier than the preceding response-window end. The measurement window is clipped at the next pulse; an overlapping requested response window is marked undefined rather than measured on a shorter interval. Missing response or baseline samples also give undefined measurements.

For a valid pulse the same signed peak-change definition as above gives $A_p$. A response is classified as detected when $|A_p|\geq q$, where $q$ is a positive response threshold in response units. The three train metrics are:

| Metric | Contribution from each pulse |
| --- | --- |
| Response amplitude | All defined signed amplitudes, including subthreshold responses |
| Response probability (%) | 100 for detected, 0 for valid undetected, undefined for unmeasurable |
| Successful response amplitude | Signed amplitude only when detected |

For example, amplitudes -2, -0.2, undefined and -1 nA at a threshold of 0.5 nA yield two detections among three valid observations (66.7%), a mean amplitude of about -1.067 nA and a successful-response mean of -1.5 nA. The denominator for probability excludes the unmeasurable observation. A detected response is a signal-level criterion, not a direct observation of vesicle release. Noise, intrinsic firing, residual responses and the threshold influence the apparent probability.

The view presents individual trial measurements and pulse-position means. Do not infer a synaptic time constant or fit an STP model merely from the connecting line. To study recovery, vary the probe interval in separate matched protocols while controlling train history. Report how many pulses or probes have defined measurements. The paired-pulse and train workflows can help distinguish changes in response probability from changes in amplitude conditional on detection, but neither proves a particular presynaptic or postsynaptic mechanism.

## Export and reproducibility

| Output | Contents |
| --- | --- |
| `Spikeling_comparison_trials.csv` | Matched and unmatched/ambiguous trials, condition identity and interval, matching key, settings, review, measurement values; per-pulse rows for trains |
| `Spikeling_comparison_summary.csv` | Per matched group and metric (and pulse for trains), counts of sweeps/defined values/recordings, means, sample SD and comparison-minus-reference scalar difference |
| `Spikeling_difference_iv.csv` | When enabled, command and holding levels, duration, subtraction direction, group counts, window, minimum difference and its time |

Keep raw source files and metadata with exports. The export does not include every rejected candidate or a full difference waveform; retain exclusion counts, reviewed-sweep decisions and plots or independently reconstruct the trace when needed. Use a new export directory for each recipe because the filenames are fixed. The comparison trial export carries settings but is not a complete simulator checkpoint. Preserve stimulus and neuron CSVs and independent notes on hardware, firmware, GUI version, experimental interventions and timing evidence.

## Proposed numerical and interactive acceptance

The following are proposed regression cases, not test results from this documentation audit. Use deterministic synthetic inputs first and then test actual recorded protocols independently.

| ID | Case | Expected result |
| --- | --- | --- |
| CMP-01 | Two conditions from one file with overlapping time intervals | Rejected |
| CMP-02 | Unequal repeat counts with uniquely compatible keys | Group accepted; no individual pairing |
| CMP-03 | One reference group compatible with two comparison groups | Ambiguous; no accepted match |
| CMP-04 | Different holding or pulse history beyond tolerance | Separate unmatched groups when relevant matching enabled |
| CMP-05 | Reference -5 nA and comparison -1 nA on shared grid | +4 nA comparison minus reference; reverse gives -4 nA |
| CMP-06 | Gap in one of several aligned traces | Undefined difference at unsupported grid points |
| CMP-07 | Difference values -3, +2, -1 nA in valid window | Minimum -3 nA; reversed minimum -2 nA |
| CMP-08 | Incomplete difference measurement window | Undefined minimum and time |
| CMP-09 | Pair responses -2, -3 nA above floor | Ratio 1.5; below-floor first response makes ratio undefined |
| CMP-10 | Three closely spaced events in paired-pulse mode | Rejected as a pair |
| CMP-11 | Train with overlapping response window | Affected pulse retained with undefined measurement |
| CMP-12 | Train example with two detected, one undetected, one missing | Probability 2/3, not 2/4 |
| CMP-13 | Train with qualifying singleton recovery probe | Separate probe position and recovery interval in key |
| CMP-14 | Export scalar summary after reversing trace subtraction | Scalar difference remains comparison minus reference |

!!! warning "Translated difference I–V view"
    At the reviewed revision, `compare_view.py` builds difference I–V rows with the stable English key `Command voltage (mV)` but the plotting code reads it through `tr(...)`. If the translation changes this key, a valid difference I–V dataset can raise a missing-key error in the translated view. This is a source-level defect candidate; the translated GUI was not exercised in this documentation audit. Use the English view as a workaround if affected, and test the translated plotting path after a separate software fix. Numerical table fields and display labels should be kept separate.

## Source references

- [Comparison and matching algorithms](https://github.com/OpenSourceNeuro/Spikeling/blob/2f6d4c7/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/features/electrophysiology_data_analysis/comparison.py)
- [Train detection and response measurements](https://github.com/OpenSourceNeuro/Spikeling/blob/2f6d4c7/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/features/electrophysiology_data_analysis/train_analysis.py)
- [Compare view and exports](https://github.com/OpenSourceNeuro/Spikeling/blob/2f6d4c7/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/features/electrophysiology_data_analysis/compare_view.py)
- [Synapses and inputs](../experiments/synapses-and-inputs.md) and [Patch-clamp-style labs](../experiments/patch-clamp-style-labs.md) for experimental context.

This is a source-reviewed description of the audited implementation. Numerical regression, localisation checks, runtime acceptance and scientific validation remain separate activities.
