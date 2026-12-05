# Spike detection and timing

This reference describes offline electrophysiology analysis of recordings from Neuron Interface and Neuron Emulator. It covers detection from sampled membrane potential, reciprocal interspike-interval rates, trial-aligned timing and spike-triggered stimulus averages (STA). These are model-system signals, not measured biological action potentials. For the input contract, see [Recording schemas](csv-format.md); for acquisition, see [Recording and export](../user-guide/recording-and-export.md).

!!! note "Implementation scope"
    Source-reviewed against desktop revision [`2f6d4c7`](https://github.com/OpenSourceNeuro/Spikeling/tree/2f6d4c7). The mathematical definitions below describe the audited algorithms, not all possible electrophysiology methods. No new hardware acceptance, performance benchmark or biological validation accompanies this reference.

## Thresholding

### Sampled voltage detector

The Recording analysis uses `detect_spikes` from `features/electrophysiology_data_analysis/recording.py`. A single finite voltage threshold $\theta$ (mV) is applied independently to each of the three voltage channels. Let $v_i$ denote the sample at recorded model time $t_i$. A spike candidate is detected at index $i$ if

$$
v_{i-1}\leq\theta,\qquad v_i>\theta,
$$

and both voltages are finite and `gap_before[i]` is false. Index zero cannot be detected by this rule because it has no preceding sample. The threshold is inclusive on the previous sample and exclusive on the current one. The event time is $t_i$, not an interpolated crossing or a waveform peak.

A plateau above threshold generates only one crossing. A subsequent drop to or below threshold permits another crossing, including one caused by noise or subthreshold oscillations. There is no refractory-period suppression, hysteresis, peak search or minimum-width test in this detector. Inspect the trace and select a threshold appropriate to the waveform and the scientific question. A threshold of -30 mV is an illustrative starting point for a visibly spiking CC trace, not a universal biological threshold or a guarantee of correct counts. Keep the chosen threshold and source channel fixed across comparable conditions, unless the threshold itself is the experimental variable.

!!! warning "Different event definitions"
    A sampled voltage crossing, a firmware numerical reset, a recorded presynaptic flag, an inferred optical event and an extracellular contact detection are different observations. The conventional emulator flag is evaluated after reset and is not guaranteed to identify the reset tick; see the [backend parity audit](../gui/features.md) and [Concepts](../user-guide/concepts.md). Do not use the detector threshold to define the intrinsic firing threshold of a model or claim biological spike ground truth.

For somatic voltage-clamp recordings, a voltage-command transition can cross a threshold without representing a somatic action potential. Analyse the clamp current and command instead; the STA interface excludes the main neuron for VC recordings. The generic voltage detector itself does not impose this exclusion.

### Worked example

For the following illustrative samples with $\theta=-30$ mV, the detected zero-based indices are 2 and 6.

| Index | Model time (ms) | Vm (mV) | Detected crossing |
| ---: | ---: | ---: | --- |
| 0 | 0.0 | -65 | No |
| 1 | 0.1 | -30 | No |
| 2 | 0.2 | -29 | Yes |
| 3 | 0.3 | 20 | No |
| 4 | 0.4 | -65 | No |
| 5 | 0.5 | -30 | No |
| 6 | 0.6 | -25 | Yes |

These are deliberately short numerical test vectors, not realistic firing rates or a recommended stimulation protocol. The 0.4 ms event interval illustrates why a detector without a refractory rule can report closely spaced events.

### Recorded presynaptic events

`presynaptic_event_indices` examines a named optional event channel. Normally it returns all finite positive samples. If valid recording metadata identifies the source as `emulator` and the channel descriptor specifies `encoding: sample_flag`, it instead extracts low-to-high transitions: the previous sample must be finite and not positive, the new sample positive and the boundary free of recorded gaps. This legacy decoding excludes an initially high sample. Without the matching metadata descriptor, consecutive positive samples are interpreted separately; preserve the sidecar and inspect the encoding before comparing older recordings. The routine returns sample indices, not multiplicities for values greater than one.

In the STA view, auxiliary channels use their respective `Presynaptic events 1` or `Presynaptic events 2` columns when present and fall back to voltage threshold detection otherwise. The main neuron uses voltage detection in CC. The threshold field is disabled when recorded flags are selected. Do not equate event flags with independently verified reset events or substitute a generic trigger for a presynaptic event.

## Filtering and smoothing

No smoothing or bandpass filter is applied by the audited electrophysiology voltage detector. Rendering, trace visibility and zoom do not change the analysed samples. Extracellular analysis has a distinct causal filter and downward crossing detector; [Extracellular analysis](extracellular-analysis.md) describes that modality separately.

Optional external preprocessing is a separate analysis decision. Save the original recording unchanged, declare the filter and parameters, account for phase delay and edge transients, and do not bridge missing intervals. Smoothing may change apparent crossing times, remove short events or introduce artefacts. Validate the detection against representative unsmoothed traces and report the settings with derived results.

### Gaps and invalid samples

The loader requires finite strictly increasing time and at least two samples. It estimates the nominal step $\widehat{\Delta t}$ as the median of consecutive time differences and flags a gap before a sample when its preceding interval exceeds $1.5\widehat{\Delta t}$. Signal values may be missing (`NaN`); infinite values are rejected. The detector excludes edges that touch missing voltage or cross a flagged gap. A regular nominal board time axis is not evidence that no upstream telemetry was lost: it can be reconstructed from received row indices rather than device timestamps.

### Interspike intervals and reciprocal-ISI rate

For successive detected event indices $a,b$ within the same contiguous valid voltage segment, define

$$
\mathrm{ISI}=t_b-t_a,\qquad r=\frac{1000}{t_b-t_a}\;\mathrm{Hz},
$$

with time in milliseconds. The Recording view assigns $r$ on sample indices $[a,b)$ and leaves all other positions undefined (`NaN`). In particular, no rate is assigned before the first event, after the final event, or across an invalid edge between events. Zero is not a synonym for undefined rate. An ISI of 20 ms gives 50 Hz; an ISI of 50 ms gives 20 Hz. This reciprocal-ISI estimate is distinct from a spike count divided by exposure or a kernel-smoothed rate. Do not average it without specifying the weighting and treatment of missing intervals.

## Event alignment and spike timing

### Raster plots and observed support

The Spike Timing view is shared by the aligned sweep and comparison workflows. Each row represents a selected sweep and its own onset; event times are expressed as $\tau=t-t_{\mathrm{onset}}$. A row can have zero events and still contribute observed time. The implementation splits finite voltage observations into segments at nonconsecutive rows or flagged gaps. Each segment contributes its observed interval, clipped to the sweep window; the last sample contributes at most one nominal interval and never beyond the next recorded timestamp. This is model-time support, not proof of hardware continuity.

### Exposure-normalised PSTH

Let $B_j=[b_j,b_{j+1})$ be a bin on the onset-aligned axis and let $S_r$ denote the union of observed intervals for trial $r$. The code counts events in half-open bins (the last right edge is excluded) and computes

$$
N_j=\sum_r\#\{\tau_{r,k}\in B_j\},\qquad E_j=\sum_r |B_j\cap S_r|,
$$

$$
R_j=\frac{1000N_j}{E_j}\;\mathrm{Hz}.
$$

Here $E_j$ is in milliseconds. The number of contributing sweeps counts sweeps with positive observed duration in that bin (numerical tolerance $10^{-9}$ ms). A bin without exposure has undefined rate, not zero. With four complete 10 ms trial bins and four events, $E_j=40$ ms and $R_j=100$ Hz. If one trial contributes no time, the same count gives $E_j=30$ ms and $R_j\approx133.3$ Hz. This correction assumes the observed intervals are meaningful support; it does not repair non-random missingness or unobserved board losses.

The timing view can show spike count instead of rate. Compare conditions using the same bin edges and report exposure and contributing sweeps. Short bins give temporal resolution but noisy rates; long bins can conceal latency and within-step changes. The implementation constructs bin edges at multiples of the selected width around onset and rejects requests exceeding 10,000 bins.

### ISI histogram and sequence

The spike timing code computes ISIs only between events inside the active step, $[t_{\mathrm{onset}},t_{\mathrm{offset}})$, within each observed continuous segment. It does not join intervals across gaps, sweep boundaries or conditions. Interval numbering starts again at one in each segment; the sequence plot is not a globally numbered spike train. The histogram uses counts, not probability density. Its bin-width limit is also 10,000 bins. Compare distributions with declared bin widths and numbers of valid intervals; a short step or one-spike trial contributes no complete ISI.

The export produces `Spikeling_timing_psth.csv`, `Spikeling_timing_spikes.csv` and `Spikeling_timing_isi.csv`. The first includes counts, observed sweep-time, contributing sweeps and rates. Event and ISI tables retain condition, sweep, recording ID, onset, neuron and threshold. A zero-event sweep is retained as a row with an empty event time. Retain the source recordings and selection settings separately.

## Spike-triggered stimulus averaging (STA)

### Estimator and eligibility

The STA view averages a recorded input preceding eligible detected events. Inputs are `Stimulus (%)` and, when available, the optional command-current or command-voltage channels. These describe different quantities; the stimulus percentage is not generally the total current or actual membrane voltage. For auxiliary neurons with recorded event columns, the event source is selected as described above.

For nominal step $\Delta t$, requested look-back $L$ and history length $h=\operatorname{round}(L/\Delta t)$, the returned lag grid runs from $-h\Delta t$ to zero inclusive. Let $s_i$ be the selected input and $K$ the eligible event indices. Then

$$
\mathrm{STA}[\ell]=\frac{1}{|K|}\sum_{k\in K}s_{k+\ell},\qquad \ell=-h,\ldots,0.
$$

The history includes the event sample. The implementation rejects a history if it runs off the start of the recording, contains a nonfinite input or crosses an irregular time interval (gap or interval not close to the nominal step with relative tolerance 1% and absolute tolerance $10^{-9}$ ms). It does not interpolate discrete input samples. Voltage validity away from the event is not itself a separate STA history eligibility test; examine source quality when using recorded event flags. The look-back must be at least one nominal sample and shorter than the recording. The view reports both total events and events used; an empty eligible set is an error.

For example, input histories `[0, 10, 20]` and `[10, 20, 40]` at 0.1 ms spacing yield an STA of `[5, 15, 30]` at lags `[-0.2, -0.1, 0]` ms. This is a simple arithmetic test vector, not a biological result.

### Circular-shift controls

The optional control uses a seeded NumPy random generator. Eligible end positions form contiguous spans. For each shuffle, all events in an occupied span of length greater than one receive the same random nonzero circular shift within that span. This preserves the number of windows per span and the cyclic event pattern within it, while changing alignment to the input. Events in length-one spans cannot shift and remain in the control. If no events can shift, no control is computed.

The output includes the mean and pointwise 2.5% and 97.5% quantiles of shuffled averages, the shuffle count and the number of shiftable events. The numerical function defaults to 20 shuffles and seed 0; the interface allows 0 to disable the control, up to 200 shuffles, and integer seeds from 0 to 4294967295. The calculation rejects requests for which history width times eligible event count times (1 + shuffles) exceeds 200 million. This is a workload bound, not a memory guarantee.

!!! warning "Interpretation of the control"
    The pointwise shuffle envelope is not a confidence interval on the STA, a simultaneous significance band or a corrected hypothesis test. Periodic, nonstationary and correlated inputs can create structure even under circular shifts. Few eligible or shiftable events limit interpretation. Record the seed, shuffle count, event source, input, look-back and selected recording. An STA is an association of input history with detected events, not proof of a causal receptive field or a recovered synaptic kernel.

A controlled binary-noise stimulus can be useful for exploring input history and excitability. Keep experimental conditions and model time consistent, check that the input varies sufficiently, and inspect exclusion counts before comparing STAs. See [Stimulus recipes](../experiments/stimulus-recipes.md) and [Common workflows](../user-guide/common-workflows.md).

## Reproducible checks

The following checks are proposed numerical regression cases. They are not new acceptance results for the application.

| ID | Input or condition | Expected result |
| --- | --- | --- |
| B1 | Example threshold vector above | Events at indices 2 and 6; equality on the new sample does not count |
| B2 | Initially high trace and sustained high plateau | No initial event; at most one event per subsequent low-to-high crossing |
| B3 | Upward crossing across `NaN` or a gap | No event at the invalid edge |
| B4 | Valid events 20 ms apart | 50 Hz on the interval; undefined outside it |
| B5 | Two events separated by an invalid voltage edge | No reciprocal-ISI rate connecting those events |
| B6 | Four events, 40 ms versus 30 ms exposure | 100 versus approximately 133.33 Hz; zero exposure gives undefined rate |
| B7 | ISI pair straddling a gap or active-step boundary | Excluded from active-step ISI measurements |
| B8 | STA histories `[0,10,20]`, `[10,20,40]` | `[5,15,30]`, with the event sample at lag zero |
| B9 | Missing stimulus or irregular sample interval in a look-back | Affected history excluded; report events found and used |
| B10 | Fixed shuffle seed, identical input and settings | Reproducible control within the same numerical environment; zero shuffles disables it |

Preserve the complete original recording, recording ID, software version, threshold, event provenance, analysis window and all derived tables. Establish tolerances before testing. The [developer notes](../gui/developer-notes.md) describe regression and hardware acceptance as separate levels of evidence.

## Source references

Immutable source snapshot at `2f6d4c7`:

- [Recording loader, detector and event decoding](https://github.com/OpenSourceNeuro/Spikeling/blob/2f6d4c7/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/features/electrophysiology_data_analysis/recording.py).
- [Spike timing algorithms](https://github.com/OpenSourceNeuro/Spikeling/blob/2f6d4c7/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/features/electrophysiology_data_analysis/spike_timing.py) and [timing view/export](https://github.com/OpenSourceNeuro/Spikeling/blob/2f6d4c7/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/features/electrophysiology_data_analysis/timing_view.py).
- [STA estimator and controls](https://github.com/OpenSourceNeuro/Spikeling/blob/2f6d4c7/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/features/electrophysiology_data_analysis/sta.py) and [STA view](https://github.com/OpenSourceNeuro/Spikeling/blob/2f6d4c7/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/features/electrophysiology_data_analysis/sta_view.py).

Return to [Data analysis](index.md) for the other modalities and [CSV format](csv-format.md) for recording integrity and provenance.
