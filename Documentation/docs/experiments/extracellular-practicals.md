# Extracellular electrophysiology practicals

!!! warning "Pilot practical — simulated extracellular signals"
    EXT-01 through EXT-05 are source-reviewed teaching protocols with independent numerical reference calculations. Local GUI reproduction and instructor acceptance remain pending. A physical Spikeling supplies neuronal activity, not biological electrode measurements. This page describes the live template and gated derivative Scope at the audited `72d9e07e4717ccd79084392f06b6968ccee2a1bc` development baseline, not the morphology-derived spatial bank.

## Learning objectives and preparation

Allow 45–60 minutes for a pilot with two or three students. For Parts A–C, read [Extracellular recording simulation](../user-guide/extracellular-simulation.md), [Experimental protocol standards](index.md), [Extracellular analysis](../data-analysis/extracellular-analysis.md) and the [EXT-01](../teaching-hub/modules/extracellular-recording.md#ext-01) and [EXT-02](../teaching-hub/modules/extracellular-recording.md#ext-02) curriculum entries.

Students should distinguish Vm, inferred waveform launches, contact voltage and detector events; predict distance-dependent amplitude; and recognise that geometry-dependent waveform mixtures do not by themselves establish neuronal identity.

| Setting | Proposed starting condition |
| --- | --- |
| Source | Neuron Emulator preferred; compatible physical Spikeling optional |
| Neuron | Tonic Spiking, CC; main neuron only |
| Patch current | Start at +8 a.u., adjust to obtain isolated repeatable events |
| Other neuronal inputs | Zero noise, zero synaptic and photo drive, stimulus off, virtual drugs cleared |
| Extracellular waveform | Template |
| Spatial fall-off | 1.2 |
| Independent/shared noise and 50 Hz pickup | All zero; explicitly enable overrides where necessary |
| Reference and bandpass | Both off; confirm effective recipe |
| Recording format | Versioned `.spikeling` session |
| Observation | At least 1,000 ms of settled model time; at least 10 isolated launches per condition; three separate trials where feasible |

Confirm the auxiliary sources are inactive; a zero-valued presynaptic Vm trace alone does not prove a disconnected source. Keep model speed fixed. Record settings, source provenance and geometry with each acquisition. Prefer a new capture for each geometry or waveform mode; stop and finalise before changing settings. Keep all files inside each session directory intact. The saved broadband stage includes any configured noise and is before referencing/filtering. Inspect it offline to avoid attributing display-stage processing effects to the forward model.

## Part A — EXT-01: from Vm to extracellular waveform

1. Start the neuronal source, then connect Extracellular Scope to the selected source. Verify visible Vm activity and contact data. Use current clamp; main-neuron launches are suppressed when clamped.
2. Select Template; confirm reference and bandpass are off and noise overrides are zero. Do not rely on defaults: CAR may be enabled in the live UI.
3. Fix a geometry with an observable nonzero main-source contribution at each contact. Record one silent baseline at neutral Patch and a separate tonic-spiking condition. Confirm source activity rather than assuming the current setting produces the required rate.
4. Save a versioned session. Enable optional native-event truth capture only where supported and appropriate; keep waveform-launch events as the actual forward-model reference. Inspect the event stream and broadband waveform in the saved recording. Compare an isolated main-source launch to Vm, and inspect all four contacts on the same voltage scale.
5. Repeat with gated dV/dt mode, matching source activity and geometry. Do not compare waveform shapes if launch counts, source activity or effective settings differ substantially. Record whether the waveform differs rather than presupposing which peak is larger.

A launch is inferred from an upward Vm crossing (`previous < -20 mV`, `current >= -20 mV`), with a 3 ms refractory interval per source. The native emulator event evidence, if supplied, is separate from launch timing. The template is emitted causally beginning at the launch row: the nominal template coordinate starts at -0.6 ms, not an actual negative time relative to launch. No earlier recorded samples are retroactively modified. The gated derivative is another reduced proxy, not a reconstruction of membrane current or a physical extracellular transfer function.

### Independent template reference

The stored waveform is sampled on the nominal 0.1 ms grid from -0.6 to +1.6 ms. Before peak normalisation it is

$$
w_0(t)=-\exp[-t^2/(2\,0.18^2)]+0.55\exp[-(t-0.32)^2/(2\,0.28^2)].
$$

Normalisation sets the maximum absolute sampled value to 120 µV. An independent NumPy reconstruction gives 23 samples, minimum -120.000 µV, maximum +74.538 µV and peak-to-peak amplitude 194.538 µV. The minimum occurs 0.6 ms after launch and maximum 1.0 ms after launch on the nominal grid. These are isolated source-template values before projection, noise and processing, not hardware measurements. For the worksheet, use peak absolute amplitude and peak-to-peak amplitude separately; do not confuse either with the negative peak alone.

Measure a complete, isolated waveform from launch through the final template sample, using a local quiet pre-launch baseline (e.g. 2 ms). Exclude overlapping templates, other-source launches, missing or interrupted data and windows without adequate quiet baseline. Count valid isolated launches and report per-contact mean and sample SD of amplitude, peak-to-peak amplitude and time to negative extremum. For gated dV/dt inspect a sufficiently long complete window rather than assuming the template duration. Do not estimate individual TTL edge times or sub-grid latencies from nominal timestamps.

## Part B — EXT-02: distance-dependent attenuation

Keep template mode and all other settings unchanged. Open the tetrode geometry editor. Identify the main source and E1–E4, and inspect their three-dimensional distances. Choose three geometries that move the contacts farther from the main source, targeting a measured distance near 25, 50 and 100 µm for one selected contact if the editor allows it. Exact coordinates depend on the available controls; record actual distances rather than replacing them with targets. Use the same contact throughout the sweep. If positions cannot be entered precisely, calculate predictions using the actual reported distance.

The active coordinate-based forward model uses positive weights

$$
g_{ik}=\operatorname{clip}\left(G_i\left(\frac{25}{\max(d_{ik},5)}\right)^{\alpha},0,6\right),
$$

with distance in µm, default alpha 1.2, and relative source gains 1, 0.9 and 0.8 for main, auxiliary 1 and auxiliary 2 respectively. The clean single-source contact waveform is the source template multiplied by this gain. With one isolated main-source template, neither sign nor shape changes with distance in this model.

| Distance (µm) | Gain | Absolute peak (µV) | Peak-to-peak (µV) |
| ---: | ---: | ---: | ---: |
| 5 | 6.0000 | 720.000 | 1167.226 |
| 10 | 3.0028 | 360.337 | 584.160 |
| 25 | 1.0000 | 120.000 | 194.538 |
| 50 | 0.4353 | 52.233 | 84.677 |
| 100 | 0.1895 | 22.736 | 36.858 |

These are independently calculated predictions, not required hardware calibration points. The 5 µm case illustrates clipping and is not a recommended experimental pose. Do not fit the exponent using clipped or distance-floored values. Within the unclipped range, doubling distance scales amplitude by $2^{-1.2}$, about 0.4353. As an optional separate comparison change only the fall-off exponent and recompute predictions at the actual distances.

## Part C — Four-contact geometry and amplitude fingerprints

Compare a symmetric configuration (similar distances to one source) against a laterally displaced source or tetrode. Retain the same template, source activity and processing. The following mathematical example uses four coplanar contacts with 25 µm square spacing. It is an illustrative coordinate fixture; the actual editor may arrange or number contacts differently.

| Contact | x (µm) | y (µm) | z (µm) |
| --- | ---: | ---: | ---: |
| E1 | -12.5 | -12.5 | 0 |
| E2 | +12.5 | -12.5 | 0 |
| E3 | -12.5 | +12.5 | 0 |
| E4 | +12.5 | +12.5 | 0 |

| Main-source position (µm) | E1 peak abs (µV) | E2 | E3 | E4 | Largest/smallest |
| --- | ---: | ---: | ---: | ---: | ---: |
| (0, 0, 25) | 94.086 | 94.086 | 94.086 | 94.086 | 1.000 |
| (0, 0, 50) | 48.669 | 48.669 | 48.669 | 48.669 | 1.000 |
| (25, 0, 25) | 56.590 | 94.086 | 56.590 | 94.086 | 1.663 |

The distances at the first pose are 30.619 µm, not 25 µm. At the second pose they are 53.033 µm. At the third pose E1/E3 are 46.771 µm away and E2/E4 are 30.619 µm away. The exact contact identities and distances should be checked in the installed geometry editor. Rotating a symmetric arrangement around a centred source need not change amplitudes; a change in orientation matters only insofar as it changes the distance matrix in the live point-gain model.

Calculate a four-contact vector of baseline-relative absolute peak or peak-to-peak amplitudes for each complete isolated launch. Use the same metric throughout. Optionally normalise the vector by its largest component, provided that component is positive. Compare its shape between geometries. Do not divide by zero or substitute a zero amplitude for a missing measurement. Add a second active auxiliary source only after the single-source checks pass; overlapping source waveforms can change the amplitude pattern and shape. A spatial amplitude fingerprint is not a verified unit label or spike-sorting result.

## Student results and interpretation

| Capture / pose | Launches eligible / excluded | Contact and distance (µm) | Predicted abs peak (µV) | Measured abs peak mean ± SD (µV) | Measured peak-to-peak (µV) | Timing and notes |
| --- | --- | --- | --- | --- | --- | --- |
| Silent reference | | | | | | |
| Template reference | | | | | | |
| Gated dV/dt | | | | | | |
| Distance near 25 µm | | | | | | |
| Distance near 50 µm | | | | | | |
| Distance near 100 µm | | | | | | |
| Symmetric / displaced | | | | | | |

Discuss why all contacts can observe the same event with different amplitudes; why a positive gain projection cannot reverse the isolated waveform polarity; why equal signals might disappear under common average reference (tested in the next practical); and why distinct amplitude patterns do not prove distinct biological units. If expected behaviour is absent, verify source launches, actual distance matrix, reference, filter, noise and the versioned broadband data before altering the neuronal model.

A physical field model instead sums contributions of signed transmembrane currents, and may exhibit geometry-dependent cancellation and changes of shape or polarity. The research spatial-field bank and source–sink development are separate from this live Scope pilot. Do not substitute their numerical predictions for those of the active positive-gain model or claim a validated biological recording.

## Part D — EXT-03: noise, interference and referencing

Allow another 45–60 minutes for Parts D–F. Begin with the single-source Template configuration in Part A; keep neuronal noise zero. First record a silent source with the three extracellular noise controls set explicitly to zero, then repeat with the following independent interventions. Use at least 1,000 ms of settled, event-free model time for baseline measurements (10,000 rows at nominal cadence), and finalise each versioned session before changing noise or geometry. For recipe comparisons reprocess the **same saved broadband interval** in Extracellular Data Analysis; new live captures are not paired noise realisations. Pin an unreferenced, unfiltered recipe as Reference A; change one processing parameter and run Comparison B. Use only a common settled interval for quantitative comparisons, not filter-start samples. Keep raw source directories intact.

| Capture | Independent noise SD (µV) | Shared noise SD (µV) | 50 Hz pickup peak (µV) | Purpose |
| --- | ---: | ---: | ---: | --- |
| Quiet | 0 | 0 | 0 | Zero reference |
| Independent | 2 | 0 | 0 | Contact-specific fluctuations |
| Shared | 0 | 2 | 0 | Common fluctuations |
| Mixed | 2 | 2 | 0 | Default noise terms, controlled source |
| Equal hum | 0 | 0 | 10 | Identical sinusoidal interference |
| Unequal hum | 0 | 0 | 10 | Contact amplitudes in ratio 1:0.75:0.5:0.25 |

Confirm the available slider ranges and effective overrides; these are pilot values. Noise is added to broadband before processing. For independent zero-mean contact noise with variance $v_i$ (the same for each contact) and shared noise variance $v_s$, the unreferenced channel variance is $v_i+v_s$ and pairwise covariance is $v_s$. With four-contact common average reference (CAR), shared noise cancels exactly, and each residual contact has variance $3v_i/4$; distinct residual contacts have covariance $-v_i/4$. Thus independent noise becomes anticorrelated after CAR. Correlation is undefined when either variance is zero.

| Noise condition | Expected unreferenced RMS (µV) | Expected CAR RMS (µV) | Pair correlation before / after CAR |
| --- | ---: | ---: | --- |
| Independent only | 2.000 | 1.732 | 0 / -1/3 |
| Shared only | 2.000 | 0 | 1 / undefined |
| Mixed | 2.828 | 1.732 | 0.5 / -1/3 |

These are population predictions for quiet zero-mean observations, not exact finite-sample RMS values. Measure RMS as the square root of the mean squared samples, without subtracting DC; separately calculate correlation if needed using the same continuous baseline samples. Compare measured values and departures from prediction; do not choose a favourable short segment after inspecting the result. Equal hum cancels under full CAR; the unequal 10 µV peak vector (10, 7.5, 5, 2.5) becomes the signed coefficient vector (3.75, 1.25, -1.25, -3.75) µV multiplying the same sinusoid. Compare the 50 Hz spectral feature on the same settled data. In the offline spectrum view the longest common settled block is used, with at least 0.5 model seconds, a Hann periodogram and constant detrending; a 1 s block gives 1 Hz bin spacing. Spectral leakage and finite observations are not proof of additional sources.

### Neural signal cancellation is not noise removal alone

Record the symmetric and laterally displaced single-source geometries of Part C with noise, hum and live processing off. For each saved capture compare no reference against full CAR, keeping filter off and all analysis settings fixed. For an isolated identical template shape at the four contacts, CAR replaces its gain vector by the vector minus its mean. A symmetric geometry with exactly equal gains cancels completely (verify actual distances); approximate symmetry leaves a residual.

For the illustrative displaced geometry with absolute negative peak magnitudes (56.590, 94.086, 56.590, 94.086) µV, the **signed negative-peak sample** after CAR is (+18.748, -18.748, +18.748, -18.748) µV. The ratio of summed squared waveform amplitudes after and before CAR is approximately 0.05832 (5.83%). This energy ratio assumes one common template, no clipping of recorded voltage and no noise. Positive residuals do not indicate a reversal of the source current. A low residual may reflect reference geometry, not absence of neuronal activity. Optional: compare a single-contact reference or selected-contact CAR in the offline analysis, recording which contacts form the reference; these are not additional live Scope reference modes.

## Part E — EXT-03: causal filtering and waveform distortion

On one saved unreferenced, noise-free Template capture compare the following offline bandpass recipes independently, keeping geometry, interval, reference and detection settings fixed. Disable notch for the initial comparison. Then optionally use the 50 Hz notch on the unequal-hum capture with bandpass off; compare the same broadband data with/without notch. The offline notch uses Q=30 and precedes the bandpass. Both operations are causal; use the actual settled interval and compare with unfiltered data. Do not equate filter cutoff frequencies with firing rates.

| Bandpass (Hz) | Independent reference warm-up at 10 kHz (ms) | Negative minimum (µV) | Positive maximum (µV) | Negative minimum after launch (ms) |
| --- | ---: | ---: | ---: | ---: |
| Off | 0 | -120.000 | 74.538 | 0.6 |
| 300–3,000 | 10.0 | -54.988 | 115.432 | 0.6 |
| 100–4,750 | 14.8 | -91.609 | 104.307 | 0.5 |
| 1–300 | 1,470.9 | -23.913 | 11.065 | 1.3 |

Independent SciPy calculations use the Part A template at unit projection gain, preceded by zeros in an already-settled filter and followed by 500 ms of zeros. The third-order Butterworth bandpass prototype produces six poles and is implemented in second-order sections. Offline warm-up is the larger of 10 ms and the integer sample count needed for the largest pole magnitude raised to that count to reach 0.01; when both notch and bandpass are disabled, the offline filter warm-up is zero (crossing detection still needs a priming sample). These are implementation estimates, not guaranteed waveform recovery times. The 1–300 Hz filter needs a particularly long settled baseline; use a longer capture/selected interval (e.g. at least 3 s, within the offline row limit) or omit it if the required comparison is unsupported. Real recordings may contain residual responses from earlier events; use isolated events or explicitly describe overlap. No filtering operation recovers unavailable samples or guarantees unchanged amplitude, polarity or event timing.

## Part F — EXT-04: detection and multichannel waveform features

Start with a displaced geometry, stable isolated main-source events, Template mode and a saved versioned capture. Acquire a second capture with moderate independent/shared noise (2 µV each) and a separate quiet noise-only baseline. Use the same broadband interval for each recipe sweep; begin with no reference and no bandpass, then repeat with the spike band or full CAR as a distinct comparison. Inspect actual amplitudes before choosing thresholds; values below are proposed starting settings, not detection performance targets.

| Detector parameter | Initial setting / sweep |
| --- | --- |
| Polarity | Negative (offline positive/both as separate comparisons) |
| Threshold | -15 µV; compare -5, -30 and -60 µV |
| Per-contact refractory | 0.6 ms; optionally 0.2 or 1.0 ms |
| Grouping interval | 0.4 ms; optionally 0 or 0.8 ms |
| Waveform window | 1 ms before, 2 ms after first crossing; enlarge if waveform incomplete |
| Displayed snippets | 16 maximum initially; mean uses all valid selected windows |

The negative detector accepts a crossing when the previous processed sample is above the negative threshold and the current sample is at or below it. Refractory is per contact and is applied to accepted crossings; a trace already beyond threshold at a run boundary is not a new crossing. After warm-up, the first eligible sample primes the detector and only subsequent samples can produce a crossing. Contact crossings at the same tick are grouped together, including for grouping interval zero. Otherwise a group is anchored at its earliest crossing: a crossing at or beyond the grouping interval from that anchor starts a new group. This is not transitive clustering, and a group is not a sorted neuronal unit.

As an independent arithmetic fixture, suppose accepted crossings on E1, E2, E3 and E4 occur at model ticks 100, 102, 103 and 104 (0.1 ms per tick). At 0.4 ms grouping the first three form one group and E4 starts a second group. Grouping of 0.5 ms gives one group, while zero gives four groups. With two simultaneous crossings at one tick, zero still gives one group for that tick. A single physical or simulated event can yield multiple groups; overlapping sources may also yield one group. Compare counts of contact crossings and groups, not just apparent spikes on the Scope.

For each recipe use the same group selection rule. Extract all four processed channels around the earliest crossing, with the same window and no extra peak alignment. A 1 ms pre / 2 ms post window gives 31 samples including the anchor at 10 kHz. Exclude windows outside a run or crossing the warm-up boundary; record the number of eligible and excluded groups. The mean waveform uses all valid windows selected, not only the displayed subset. Measure the peak-to-peak value of the mean waveform per contact; this is not the mean of individual peak-to-peak amplitudes. Use longer windows or an independently justified baseline if needed, without changing settings between recipe conditions. A threshold crossing time is not necessarily the negative peak or the original waveform-launch time. Do not infer conduction delay or biological spike identity from these differences.

| Recording / recipe | Baseline RMS E1–E4 (µV) | Crossing count | Group count | Valid / excluded snippets | Mean waveform peak-to-peak E1–E4 (µV) | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| No reference / filter off | | | | | | |
| CAR / filter off | | | | | | |
| No reference / spike band | | | | | | |
| Threshold sweep (one row per value) | | | | | | |
| Refractory/grouping sweep | | | | | | |

Discuss false detections in quiet/noise-only intervals, missing detections in active recordings, and the distinction between four-contact groups and source-event counts. Do not estimate precision or recall simply by dividing group counts by launch counts; a one-to-one event comparison with observable coverage and explicit tolerance is required (Part G below). The mean waveform and contact amplitude pattern are descriptive features, not validated spike sorting. Compare against source launches rather than assuming a group's source identity; even the separately stored native emulator flags are not independently recorded biological spikes.

## Part G — EXT-04: offline recipe comparison and event agreement

Allow 60–90 minutes for Parts G–I after Parts D–F. Use the same finalised versioned recording throughout each A/B comparison. Begin with a main-source-only, isolated-event Template capture with displaced geometry and moderate contact noise; make a separate quiet capture and, if possible, a symmetric noise-free capture for the cancellation control. Native emulator reference events are optional and must be captured explicitly. Source comparison against waveform launches is available independently of native reference capture. A legacy processed CSV lacks the broadband stage and cannot support this experiment as specified.

1. In Extracellular Data Analysis, open the `.spikeling` directory, inspect its manifest status, accepted-row interval, gaps, epochs, source capabilities and recorded processing. Retain the complete directory, not just individual chunks or the processed CSV. A recovered `.partial` prefix is a separate, explicitly labelled analysis case, not a completed acquisition.
2. Select a contiguous, fixed-settings interval with sufficient settling, quiet baseline and isolated launches. Enter accepted-row indices, not wall-clock milliseconds. The offline selection is limited to 40,000 rows (4 s at the nominal 10 kHz rate); use separate bounded intervals for a longer acquisition and keep their identities. Review boundaries before comparing windows.
3. Set Reference A to no reference, no notch, no bandpass, negative threshold -15 µV, refractory 0.6 ms, grouping 0.4 ms and waveform window 1/2 ms. Run and pin A. Choose all four detection contacts. Adjust the starting threshold on a separate development capture if the pilot requires it.
4. Change only one variable for Comparison B: full CAR, spike band 300–3,000 Hz, or a more negative threshold (e.g. -30 µV). Return to A's settings between interventions. Keep the same source, selected interval, contact selection and waveform window. Record the IDs and full recipes. Do not compare a newly acquired realisation of the noise as if it were the same broadband data.
5. Compare using a predeclared 2 ms matching tolerance (permitted 0–5 ms). Inspect warm-up-only exclusions, matched pairs, A-only and B-only groups and ambiguous B events. Repeat at 0.5 and 1 ms as a sensitivity check, not to choose the tolerance giving the most favourable result. Inspect the actual signed lag distribution and representative unmatched groups.
6. Request source comparison separately, selecting `waveform_launch` first. Only if native reference data were captured, repeat with `native_model_spike` and record availability and eligible rows. Do not substitute A for source truth. Repeat the fixed recipes on a separate evaluation capture without tuning thresholds on its reference results.

Offline analysis recomputes from synthetic broadband using zero-initialised causal filters at each run boundary. The stored live processed trace may have a different filter initial state, even with the same nominal settings. A and B must share the same capture/acquisition identity, selected half-open accepted interval, broadband digest and scientific boundaries. Comparison excludes groups before the larger warm-up of the two recipes plus the sample needed to prime crossing detection, separately in each run. Report those exclusions separately from unmatched events. Baseline RMS and spectra require common settled observations; a filter warm-up cannot be counted as a quiet negative observation.

### Matching is an agreement operation, not spike sorting

The extracellular matcher works separately within matching segment/epoch keys. It maximises the number of ordered one-to-one pairs and then minimises the sum of absolute tick errors. Tolerance is inclusive. A B event with more than one eligible A candidate is flagged ambiguous, even if the optimiser chooses a unique assignment. The matcher does not use waveform similarity, source identity or biological conduction delays. In contrast, the imaging inference validator uses a greedy nearest-first assignment; do not generalise its behaviour to this module.

Use these independently calculated examples (one continuous run, 0.1 ms ticks):

| Left event times (ms) | Right event times (ms) | Tolerance (ms) | Expected ordered matches | Left only / right only |
| --- | --- | ---: | --- | --- |
| 10, 30, 50, 70 | 10.2, 29.8, 90 | 0.5 | (10, 10.2), (30, 29.8) | 2 / 1 |
| 10, 10.4 | 10.3, 10.7 | 0.4 | (10, 10.3), (10.4, 10.7) | 0 / 0 |
| 10, 10.4 | 10.3 | 0.4 | (10.4, 10.3) | 1 / 0 |
| 10 | 10.5 | 0.5 | (10, 10.5) | 0 / 0 |

The second case has two ordered matches; accepting the closest pair first (10.4, 10.3) would give only one. The second and third cases each have one ambiguous right event. The fourth tests the inclusive tolerance boundary. A pair with identical times but different segment/epoch keys must not match.

For A/B results use the labels matched, A-only and B-only. A detection removed by CAR may be a genuine launch-associated signal; a new crossing may be noise or a processing-induced waveform change. Neither recipe is truth. For a separately requested source comparison, put the eligible reference events on the left and detector groups on the right. Within the declared coverage let TP be matched pairs, FP right-only, and FN left-only. Then

$$
P=\frac{TP}{TP+FP},\quad R=\frac{TP}{TP+FN},\quad F_1=\frac{2TP}{2TP+FP+FN}.
$$

Use undefined precision or recall when its denominator is zero; for this worksheet report F1 only when both precision and recall are defined (zero if both are zero). Do not assign true negatives or specificity to unlabelled samples. With partial native-event availability, the engine includes groups where at least one source has native evidence and eligible events only for sources with evidence. Unmatched groups may belong to another source: do not call their ratio biological false-positive rate or claim exhaustive precision. Prefer the main-only fully observed emulator reference for the teaching score and label the reference stream and coverage. Waveform launches are inferred Vm events that drive the reduced forward model, not biological truth; native flags and launches can differ in timing and count. Signed timing error is right time minus left time; report median signed error and median absolute error over matched pairs only.

For the first arithmetic example, if the left list is eligible source events, TP=2, FP=1, FN=2, precision=2/3, recall=1/2, F1=4/7, median signed error=0 ms and median absolute error=0.2 ms. If the left list is A, these counts measure agreement only. Inspect waveform and launch provenance before interpreting a mismatch. A quiet source with no launches can support a false-detection count per observed duration, not a recall estimate.

| Capture / interval / recipe | Reference type | Eligible left / right | Matched | Left-only / right-only | Ambiguous right | Warm-up / coverage exclusions | Median signed / absolute error (ms) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| A vs B: CAR | A groups | | | | | | |
| A vs B: bandpass | A groups | | | | | | |
| A vs B: threshold | A groups | | | | | | |
| B vs waveform launches | Eligible launches on left | | | | | | |
| B vs native events (if available) | Eligible native events on left | | | | | | |

## Part H — EXT-05: waveform features and limits of unit separation

Read [EXT-05 — Clustering, spike sorting and quality metrics](../teaching-hub/modules/extracellular-recording.md#ext-05). This is a feature-space pilot, not a validated sorter. In the emulator, establish two active sources at distinguishable positions only if the corresponding source controls and geometry are supported. Keep the main neuron and one auxiliary active and isolate each source in a separate training capture first; clear unintended synaptic drive to the main neuron. Use a constant template, unreferenced unfiltered data, zero extracellular noise first, and fixed geometry. Adjust drive to obtain isolated launches. Save separate one-source and combined captures, with known geometry and source-event provenance. Exclude overlapping templates and incomplete or unsettled windows from the labelled feature example; keep their counts. Add noise or change reference in a separate intervention. Do not infer identity merely from the largest contact.

For each complete group-centred multichannel waveform, calculate four peak-to-peak amplitudes using the same sample window. The production mean-waveform view is descriptive; the following manual or offline feature extraction is an extension, not a claim that the GUI implements automatic clustering. Plot E1 against E4 peak-to-peak amplitude and optionally normalise by the largest amplitude if positive. Compare the labelled isolated-source examples with held-out combined captures; do not assign overlapping or ambiguous events to a known class. Normalisation removes common amplitude scale and may make distinct sources with proportional gain vectors indistinguishable. Reference and filter changes can move points even when source identity is unchanged.

For an independent idealised fixture, two otherwise identical sources with four-contact gain vectors (0.8, 0.4, 0.8, 0.4) and (0.4, 0.8, 0.4, 0.8) yield the following features using the Part A template peak-to-peak value 194.538 µV:

| Source / observation | E1 p-p (µV) | E2 | E3 | E4 | Normalised vector |
| --- | ---: | ---: | ---: | ---: | --- |
| Source A | 155.6304 | 77.8152 | 155.6304 | 77.8152 | (1, 0.5, 1, 0.5) |
| Source B | 77.8152 | 155.6304 | 77.8152 | 155.6304 | (0.5, 1, 0.5, 1) |
| A, full CAR | 38.9076 | 38.9076 | 38.9076 | 38.9076 | (1, 1, 1, 1) |
| B, full CAR | 38.9076 | 38.9076 | 38.9076 | 38.9076 | (1, 1, 1, 1) |

The unreferenced E1/E4 features separate these ideal patterns, but CAR makes their peak-to-peak vectors identical because their signed residuals are opposite. This is a synthetic gain-vector example, not a guaranteed pair of available GUI geometries. Actual source gains and distances must be recorded. A polarity-preserving waveform feature may distinguish the residuals, but no feature guarantees biological identity. Clustering quality, contamination, completeness and refractory-violation analysis require a defined unit assignment, appropriate reference data and adequate observations. Do not report those quantities for the pooled threshold groups or claim that this worksheet validates biological sorting.

## Part I — Export provenance and independent replay

Save each analysis JSON under a new name outside the original session. Retain acquisition identity, selected accepted interval, broadband digest, rate, run boundaries, recovered-prefix status, recipes, warm-up, event groups/crossings, waveform exclusion counts, match tolerance and reference availability. Retain measurements and comparison direction. The GUI derivative JSON is not a broadband session and does not contain full processed traces or spectral arrays; keep the original data. Use the analysis ID and matching settings when comparing repetitions of the same offline procedure. A hash identifies the selected broadband bytes, not a scientific guarantee about source spikes or upstream hardware continuity. Verify source hashes before and after the exercise; do not edit the capture or overwrite derivative output.

The existing [Python examples](../data-analysis/example-notebooks.md) include `analyse_extracellular.py`, which imports the checkout's offline engine and can create an artificial identical-contact session. The source interface was checked at the audited revision, but execution with the complete production package remains a local acceptance requirement. The example uses Python 3.12+ as documented in its header, NumPy and SciPy. Run from the repository root in the analysis environment; choose a fresh parent folder for each attempt:

```powershell
$gui = Join-Path (Get-Location) 'Software\GUI - PyQt6-PySide6'
$script = Join-Path (Get-Location) 'Documentation\docs\assets\downloads\python\analyse_extracellular.py'
$work = Join-Path $env:TEMP ('spikeling-ext-pilot-' + [guid]::NewGuid().ToString())
New-Item -ItemType Directory -Path $work | Out-Null
python $script (Join-Path $work 'demo.spikeling') --gui-root $gui --output (Join-Path $work 'analysis') --create-demo --baseline 10 1000
```

This is an artificial 8,000-row fixture, accepted interval [10, 8010), with four negative excursions and a shared 50 Hz sine of 2 µV peak. It is not a recorded Izhikevich run and intentionally has no waveform-launch or native reference evidence. With default unfiltered negative threshold -15 µV, A (no reference) should yield four groups, B (full CAR) zero, with four A-only and no B-only groups. Over the first 1,000 accepted rows the baseline RMS is approximately 1.414 µV in A and zero in B; the spectrum of the 8,000-row block has 1.25 Hz bin spacing. These expected values were independently checked with arrays, not by executing the full example. The example writes `reference_a.json`, `comparison.json`, `processed.csv`, `provenance.json` and `spectrum.csv` when supported; check the actual complete set and hashes. Do not calculate recall from artificial group counts without an eligible reference stream. If the script errors, retain the traceback and report a failed pilot rather than treating the independent fixture as production acceptance.

For a real session, remove `--create-demo`, select the existing completed directory and use a new derivative output folder. Use `--start` and `--count` for the same selected accepted interval as the GUI; `--baseline START COUNT` must lie inside a common settled block. Source-stream options are `--source waveform_launch` or `--source native_model_spike` (only when available). Compare identical recipes; the example specifically compares no reference with full CAR, not all GUI reference modes. Record Python/package versions, script and engine hashes, acquisition hashes, outputs and deviations. Export independently repeated results to distinct paths; publication is not a crash-atomic transaction. Preserve any error and incomplete output separately.

## Proposed instructor acceptance checks

| ID | Pilot check | Required evidence |
| --- | --- | --- |
| EXT-P01 | Quiet baseline | No unintended waveform launches; noise-free broadband near zero after settling |
| EXT-P02 | Isolated template | Launch evidence and complete waveform; measured amplitudes compatible with projected template |
| EXT-P03 | Gated dV/dt | Matched geometry and source activity, recorded mode and interpreted shape differences |
| EXT-P04 | Distance sweep | Actual distance matrix and amplitude estimates; compare unclipped gain ratios against prediction |
| EXT-P05 | Four contacts | Symmetric and displaced poses, contact-wise amplitude vectors and documented deviations |
| EXT-P06 | Acquisition integrity | Finalised versioned sessions with broadband and event stream; no unsupported windows used |
| EXT-P07 | Interpretation | Students distinguish source events, launches, contact observations and detector groups, and do not claim biological validation |
| EXT-P08 | Noise separation | Quiet, independent, shared and mixed conditions; common settled baseline RMS and correlation compared with predictions |
| EXT-P09 | Hum and referencing | Equal and unequal pickup compared before/after CAR on identical broadband; residual and spectral feature documented |
| EXT-P10 | Neural cancellation | Symmetric and displaced geometries; pre/post CAR waveform energy and signed contact pattern |
| EXT-P11 | Filter comparison | Same interval, reference and source; actual warm-up, extrema and peak timing; filter tail limitations |
| EXT-P12 | Detection settings | Threshold, polarity, refractory and grouping recipe; contact crossings and grouped detections reported separately |
| EXT-P13 | Waveform windows | Complete settled windows, exclusion counts, mean-waveform peak-to-peak and displayed subset distinguished |
| EXT-P14 | Interpretation | No unsupported source identity, detection accuracy or latency claims; broadband and recipe provenance retained |
| EXT-P15 | Saved session comparison | Same interval and digest, A/B IDs and recipes, common coverage and excluded groups |
| EXT-P16 | Temporal matching | Ordered one-to-one matches, tolerance sensitivity and ambiguity; separate recipe agreement from source comparison |
| EXT-P17 | Reference coverage | Reference stream, eligibility, missing/unavailable source evidence and defined/undefined agreement metrics |
| EXT-P18 | Feature-space exercise | Four-contact features, isolated labelled training cases, ambiguous/overlapping cases excluded, no unsupported sorting claim |
| EXT-P19 | Derivative integrity | Separate output paths, retained source session and hashes, full analysis settings and comparison provenance |
| EXT-P20 | Independent replay | Run the existing CLI demo with the production engine; verify four versus zero groups, baseline RMS and output set; preserve failures |

All checks remain pending until run in the target application. Independent numerical references above were checked using the template equation, Euclidean distances, CAR algebra, SciPy causal filtering and arithmetic detector and ordered-matching fixtures, not the production Scope or physical acquisition pipeline. See [Extracellular analysis](../data-analysis/extracellular-analysis.md) for recording inspection; keep derived output separate from original sessions.
