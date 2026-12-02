# **Excitability and threshold**

This experiment teaches the core electrophysiology idea of **excitability**: a neuron can switch abruptly from **silent** to **spiking** when input drive crosses a threshold-like boundary.

In Spikeling, you will reproduce this using a current-clamp style workflow:

- control input drive (DC injection, steps, stimulus strength)
- observe **Vm** and **spikes**
- quantify the transition point and how it depends on neuron mode, noise, and stimulus waveform

If you need background first, see: **[Concepts → Threshold and excitability](../user-guide/concepts.md#threshold-and-excitability-why-spiking-starts)**.

---

## **Learning goals**

By the end of this experiment, students should be able to:

- define excitability in terms of **input–output transformation**
- locate an approximate **threshold** for spiking under current clamp
- explain why threshold can be **state dependent** (history and adaptation)
- predict how **noise** alters threshold and spike probability
- compare excitability across different **neuron modes**

---

## **What you need**

- Spikeling hardware (or **Emulator mode**)
- Spikeling GUI
- Optional: second unit for synaptic threshold comparisons

Recommended signals to display:

- **Vm**
- **Total input current** (Itot / Input Current, if available)
- **Stimulus** (if using stimulus protocols)

---

## **Practical notes**

- Start with **small** currents/stimulus strengths.
- Keep **noise off** for the first pass (you will add it later).

---

## **Part A — Threshold with direct DC injection (fastest demonstration)**

**Question:** At what input does the selected model first produce a detectable spike, and does it continue to fire? This is the pilot for [NPH-03 — Threshold and operational rheobase](../teaching-hub/modules/neurophysiology.md#nph-03). Allow about 60 minutes for Parts A–C together, in groups of two to four. These are source-reviewed proposed settings, not an accepted hardware or emulator dataset.

### Three different meanings of threshold

| Quantity | Operational meaning | Units |
| --- | --- | --- |
| Detector threshold | Analysis voltage used to identify an upward crossing | mV |
| First-spike input threshold | Smallest tested input meeting a predefined occurrence criterion for a specified duration and initial condition | Model-current a.u. or stimulus % |
| Sustained-firing threshold | Smallest tested input meeting a separately defined repetitive-firing criterion over a specified long window | Same input units |

A numerical reset voltage is not the detector threshold or an experimentally established biological spike-initiation voltage. A finite-duration first-spike threshold is not automatically rheobase. The latter is the limiting stimulus strength for excitation under sufficiently long stimulation; its value and even its useful definition depend on the protocol and model. A sustained-firing threshold can differ from a first-spike threshold. Do not equate any of these with a fixed biological membrane voltage.

### Configuration and control of input

Complete the [introductory practical](../teaching-hub/lab-handouts/lab-01-getting-started.md) and the [current-clamp laboratory](patch-clamp-style-labs.md) first. Use a compatible V3 board or the desktop emulator; check legacy firmware capabilities independently. Keep the preset, CC mode, model speed, noise, virtual drugs, other drives and recovery history fixed. Start with **Tonic Spiking**; use a different preset only in a separate experiment. Set noise to zero explicitly and verify that the reference trace is quiet. Disconnect unrelated physical signal inputs, set photogain and synaptic gains to zero, disable auxiliary routes and clear drugs. Record the effective settings rather than merely the slider positions.

=== "Physical Spikeling"

    Centre the physical Patch knob, connect in Neuron Interface, select CC and enable the GUI Patch override. Set Injected Current to zero. Increase the command in small increments (for example 1 a.u.) from zero until a spike is visible; pause at each level, note the command, and return to zero. Repeat a descending series as a separate observation. Confirm that Vm and total current update. Return the knob to a suitable position before relinquishing GUI ownership.

=== "Neuron Emulator"

    Select CC and Tonic Spiking, start the emulator, enable Patch and set Injected Current to zero. Use the same exploratory command increments and check for single versus repetitive spikes. Return to zero between explorations. Disabling Patch returns the software default, not a physical knob.

Record the approximate command and whether firing is sustained. A manual ramp changes the state as it proceeds; do not use the first visible spike as a calibrated rheobase or its apparent latency as a precise time measurement. In the next part, define durations and recovery with a repeatable waveform rather than a stopwatch or manual slider timing.

---

## **Part B — Threshold with a step protocol (more measurable)**

**Hypothesis:** For a fixed initial state, a sufficiently depolarising pulse can trigger a model spike, and changing the pulse duration can change the smallest effective input. Test the hypothesis with scheduled stimulus steps and repeated trials.

### B1 — Define and acquire a fixed-duration threshold series

Use **Stimulus Generator → intensity steps**, not voltage steps. Save the original generator CSV and use the Custom Stimulus controls. Durations are in model milliseconds on the 0.1 ms playback grid; the stimulus level is a signed whole percentage, not a current in amperes.

| Setting | Proposed starting value |
| --- | --- |
| Patch command | 0 a.u. throughout |
| Pre-stimulus and post-stimulus | 300 ms each at 0% |
| First level / increment / number of levels | +14% / +2 percentage points / 9 (14–30%) |
| Active duration | 100 ms |
| Between steps | 300 ms at 0% |
| Loops | 3 |
| Detector | Main Vm upward crossing, initially try -30 mV, inspect against actual spikes and fix before comparisons |
| Outcome | At least one accepted crossing in the active window |

The pilot levels are not guaranteed to bracket threshold. Start with a brief unrecorded check, reduce amplitudes if the response is excessively driven or clips, and adjust the range or recovery before the final series. Repeat the reference level to verify recovery; lengthen the gap if the late baseline or firing behaviour has not recovered. Record the final chosen settings. The ascending family is a convenient screening order, not a randomised design; a repeated ascending series may retain history. For confirmation, use isolated levels or reversed/interleaved series with the same recovery and keep order as a recorded factor.

=== "Physical Spikeling"

    In compatible V3 hardware, use the verified TRS connection **Stimulus Output → Current-In** (see [Controls and I/O](../user-guide/controls-and-io.md)). Begin with neutral stimulus and permit Current-In to establish its electrical zero before playback. Do not connect outputs together. Keep CC and Patch at zero, load the saved intensity-step file, set three loops, start a new recording and enable Apply Stimulus. Check that the stimulus and actual total-current traces respond; a changing stimulus trace alone does not establish delivery. Stop recording only after playback and recovery finish. Verify that returning to periodic/physical control leaves the stimulus neutral.

=== "Neuron Emulator"

    In CC select the main cell's direct current stimulus route, disable light and auxiliary routes, load the same intensity-step file and set three loops. Start a new recording before applying the stimulus. Retain the command-current channel when present. The virtual Current-In path has a dead zone and command conditioning: compare actual command plateaux as well as requested stimulus levels. Stop recording after recovery and restore neutral input.

At the nominal speed x0.05, 100 ms of model time takes about 2 s of wall time; actual throughput can differ. Keep speed fixed for comparisons. See [Neuron Interface](../user-guide/neuron-interface.md), [Emulator mode](../user-guide/emulator-mode.md) and [Recording and export](../user-guide/recording-and-export.md). Keep the recording CSV, optional matching sidecar and stimulus definition together. Hardware timing and delivery must be verified; do not assume perfect correspondence between scheduled, delivered and recorded edges.

### B2 — Review trials and define the threshold estimate

1. Load the recording in Neuron Data Analysis and check the timebase, source, clamp mode and all relevant traces. Use **Align & Average → individual steps** with the recorded stimulus source and available step schedule. Preview candidate steps, verify actual onset, duration, recovery and delivery, and exclude unsuitable sweeps before measuring. A schedule marker is not a spike or proof of command execution.
2. Use a 100 ms pre-step baseline, a 100 ms recovery inspection window and the main Vm channel. Inspect the active interval for finite samples, gaps and artefacts; reject incomplete trials, unexpected baseline spikes or changed conditions. An apparent absence of spikes in an interrupted recording is not a silent trial. For very short pulses, verify that the delivered current reached a measurable level; retain the nominal duration and delivery limitation separately.
3. Detect spikes using the fixed threshold and source described in [Spike detection](../data-analysis/spike-detection.md): $V_{i-1}\leq\theta<V_i$, with both samples finite and no identified gap. Inspect representative raw traces. Count events in $[t_0,t_1)$ (onset included, offset excluded). A spike after offset is a separate recovery response, not an active-window success. Report sample-resolution latency only when the onset and crossing are supported.
4. In Step Summary, inspect count and firing probability for each input level at the selected duration. Export per-sweep and summary results. Use the recorded stimulus axis for hardware lacking a command-current column; use the recorded command-current axis where valid, with stable baseline and active command plateaux and a stated tolerance. A total-current trace is not a substitute for an independent command. If command conditioning prevents a stable plateau, retain the stimulus axis and report delivery limitations rather than silently dropping the short-pulse condition.

For $n$ eligible trials and $k$ trials containing at least one active-window event, the observed response fraction is $k/n$ (undefined when $n=0$). First-spike latency is conditional on responding trials; silence is not zero latency.

For the deterministic introductory protocol, require at least three eligible trials at each tested level and all three (or all eligible trials if more are collected) to respond before classifying a level as reliably spiking. This is a finite-sample criterion, not proof of response probability one. Report the lowest tested reliable level and the nearest lower tested non-reliable level as a bracket only if the observed responses are consistent with a monotonic transition. If none respond reliably, report the threshold as unbracketed above the tested range (conditional on the monotonic hypothesis); if all respond reliably, report it as unbracketed at or below the lowest tested level. If levels are missing or outcomes are non-monotonic, report the observed pattern and do not claim a unique bracket. Refine the bracket using additional levels and repeats, not by interpolating across untested inputs.

| Duration (ms) | Input level and units | Eligible / attempted | Responded | Response fraction | Median first-spike latency (ms; responders only) | Exclusions / notes |
| ---: | --- | --- | ---: | ---: | ---: | --- |
| 100 | | | | | | |
| 100 | | | | | | |
| 100 | | | | | | |

For example, at 100 ms, three valid silent trials at 16% and three responding trials at 18% bracket the tested reliable threshold in (16%, 18%] if the monotonicity check holds. If a fourth trial at 18% has an invalid voltage window, keep it in the attempted count and the exclusion log; do not count it as a failure. This is an invented arithmetic example, not measured Spikeling data. See [Step measurements and response curves](../data-analysis/step-measurements.md) for definitions and exports.

### B3 — Strength–duration relationship and operational rheobase

Generate separate intensity-step files for 20, 50, 100 and 200 ms active durations; optionally extend to 500 ms or longer. Keep the stimulus levels, baseline, recovery, preset, detector, other inputs and response criterion fixed. Repeat each duration three times, using a fresh filename and the same playback route. For a shorter pulse, the effective command may not settle; inspect recorded delivery and state this explicitly. Do not compare a manual slider pulse with a scheduled pulse as if the waveform were identical.

For each duration report the threshold bracket or censoring/unresolved status. Plot the lowest tested reliable stimulus level versus duration, with brackets shown rather than treating the selected grid level as an exact threshold. If a valid, stable command-current axis is available, a separate plot may use model-current a.u.; never relabel stimulus % as pA, nA or model-current a.u. For the emulator, the virtual Current-In steady mapping is nonlinear with a dead zone and the waveform is conditioned, so a nominal stimulus % cannot be assumed proportional to current across the tested range.

An optional descriptive model for *constant-current* excitation is the Lapicque strength–duration relation

$$
I_{\mathrm{th}}(T)=I_{\mathrm{rh}}\left(1+\frac{t_c}{T}\right),
$$

where $I_{\mathrm{rh}}$ is the long-duration asymptote and $t_c$ (chronaxie) is the duration at twice that asymptotic current. This is a classical approximation, not the Izhikevich solver equation. Do not fit it to uncalibrated stimulus percentages or transient/nonconstant command waveforms. Fit only if the stable-current observations span sufficiently short and long durations, bracket the transition and support the assumed curve; show residuals and uncertainty and label the estimate as model- and protocol-specific. The current GUI does not fit rheobase or chronaxie automatically. If data lack an asymptote, report the longest-duration tested threshold and do not infer a limiting rheobase. A single evoked spike does not establish sustained firing.

Expected tendencies for a suitable tonic-spiking regime are depolarisation below threshold and more reliable spiking at sufficient drive. Shorter pulses can require a larger input. Non-monotonic outcomes, history effects and absent or unresolved responses are legitimate results, not evidence to discard a trial without a predefined quality criterion.

---

## **Part C — Threshold is not always a fixed number (state dependence)**

Choose one input level near the bracket from Part B and fix the pulse duration. Use three or more eligible trials per condition. In the reference condition allow the agreed recovery interval; in a separate conditioning condition apply a sustained spiking drive (pilot 200 ms of model time), restore the reference input for a predefined interval (pilot 50 ms), then apply the same probe pulse. Construct the sequence using reproducible scheduled waveforms where possible; preserve the stimulus file, command and actual timing. Repeat with a longer recovery interval (pilot 300 ms). Do not change the preset, detector or probe level between conditions. If the conditioning train cannot be verified or the input has not returned to its defined level, reject the trial or report the deviation rather than pooling it with the intended protocol.

Compare active-window response fraction, first-spike latency conditional on response, and baseline Vm before the probe. A recent spike train may increase or decrease excitability depending on state and preset. Baseline voltage recovery alone does not guarantee identical internal recovery state. A separate extension uses a small constant depolarising bias; record the bias and report probe increment separately from the total command. Do not treat a shift in the required increment as direct measurement of membrane resistance.

### Pilot acceptance record

| ID | Check | Evidence to retain |
| --- | --- | --- |
| C1-01 | Quiet reference, verified control ownership and fixed preset | Settings and baseline trace |
| C1-02 | Scheduled pulse and recovery match recorded model-time windows | Stimulus file, command/drive and onset review |
| C1-03 | Crossing detector agrees with visible CC spikes on representative traces | Threshold, event table and annotated trace |
| C1-04 | Valid silent trials distinguished from invalid trials | Per-sweep count and exclusion log |
| C1-05 | At least one duration has a valid threshold bracket or explicit unbracketed result | Response table and bracket/status plot |
| C1-06 | Strength–duration comparison preserves input units and records delivery limitations | Duration-specific data and settings |
| C1-07 | Conditioning and recovery histories are verified separately | Reference and conditioned probe data |

Record pass/fail/not executed for each backend separately, with board revision, firmware, GUI revision and deviations. These are proposed acceptance checks, not completed experimental validation.

---

## **Part D — Noise makes threshold probabilistic**

**Question:** At fixed input, how does Gaussian model-current noise change the fraction of trials with a spike, the number of spikes and the distribution of their times? A spike in a noisy trial need not be caused by the probe. Compare with matched no-probe observations before attributing a response to stimulation. Allow 45–75 minutes for a small pilot after Parts A–B; use the longer matrix below as a separate quantitative laboratory. These settings are proposed, not accepted measurements.

### D1 — Understand and isolate the noise source

In baseline CC, the main-neuron noise contribution is an approximately zero-centred Gaussian draw per model step, added to the other current inputs. In the reviewed V3 firmware the sampler uses Xorshift32 and a Box–Muller transform, normally seeded from the hardware RNG at startup. Zero amplitude returns zero without advancing that sampler. The desktop emulator uses NumPy's independent normal draws for the three neurons. Neither implementation exposes a replayable Gaussian-noise seed through the ordinary Noise control. A synaptic release seed controls a separate random mechanism; it does not seed this current noise. The input is discrete model-current noise, not a calibrated physical noise spectrum or a diffusion process rescaled by the square root of the integration step.

For the V3 host Noise setting $L$ (0–100), the nominal standard deviation in model-current units is

$$
\sigma_I=\frac{L}{100}\frac{25}{4095}(4095-273)\times0.5
=\frac{L}{100}\frac{35}{3}.
$$

The main desktop emulator uses the equivalent nominal scale $L(25/100)(14/15)(0.5)$. This equality does not imply matching random sequences, measured board noise or identical scaling of auxiliary-neuron controls. The physical board knob has its own ADC filtering and dead zone; use the enabled GUI override for reproducible settings. Turning the override off can restore a nonzero knob setting. At $L=0$, explicitly check the remaining input pathways.

| GUI Noise setting | Nominal main-neuron SD (a.u.) |
| ---: | ---: |
| 0 | 0 |
| 10 | 1.167 |
| 25 | 2.917 |
| 50 (optional) | 5.833 |

Use the source-reviewed mapping as a prediction, not as the observed SD. With Patch and other drives held constant, record at least 500 ms of model time at each noise level without a probe. Calculate the mean and sample SD of the recorded **Total Current Input (a.u.)** over a verified stable, finite window; also retain the sample count and observed duration. In this isolated configuration it should approximately reflect the commanded constant drive plus noise. If another input remains active or telemetry is incomplete, do not call total-current variability an isolated noise measurement. Do not compute variance from Vm in place of current, or assume zero expected noise mean guarantees identical finite-window means or mean Vm. Repeat or lengthen an adequate recording to assess sampling variability. Do not require exact numerical equality between a finite-window SD and the nominal sigma.

### D2 — Controlled near-threshold probe experiment

Use CC, Tonic Spiking and the threshold bracket obtained in Part B. Disable auxiliary routes, photogain, synaptic gains, probabilistic release and STP, and clear virtual drugs. Fix the Patch bias, speed and other settings across all noise conditions. Recheck effective ownership after applying a preset or reconnecting. Use the same verified board loopback or emulator direct-current route as Part B. Start with a low noise setting and verify that the intended protocol still produces interpretable, unclipped traces.

| Setting | Proposed starting configuration |
| --- | --- |
| Bias | Fixed documented Patch setting, initially 0 a.u. |
| Probe levels | One silent, one near the deterministic bracket, one reliably responsive level from Part B |
| Probe duration | 100 ms of model time |
| Pre- / post-stimulus | 300 ms each at 0% |
| Inter-probe interval | 500 ms at 0%; increase identically across conditions if needed |
| Noise settings | 0, 10, 25; 50 optional after pilot |
| Trial count | 10 per level and noise setting for screening; aim for at least 20 for a refined comparison |
| Pre-probe observation | Final 100 ms before onset |
| Response window | Entire 100 ms active step, onset included and offset excluded |
| Detector | Fixed reviewed main-Vm crossing threshold (initial trial value -30 mV) |

Generate one repeatable intensity-step protocol containing the selected levels (a uniformly spaced family can be made in Stimulus Generator). If the desired levels are not uniformly spaced, use separate single-level protocols or a documented compatible custom definition. Save original files and actual scheduled levels. Use the same protocol and loop count in separate recordings for each noise setting; start recording before playback and verify that all repeats were delivered. Choose a safe fixed supported speed after a timebase check. At x0.05, 100 ms of model time takes nominally 2 s wall time; 90 trials with 500 ms gaps require substantial acquisition time. For a short session, use one near-threshold level first. Confirm the full matrix in a separate session rather than reducing the trial count without recording the change.

Keep noise on during baseline, active and recovery periods within each noise condition. Allow the initial noise condition to stabilise before acquisition, and retain the actual sequence of trials. If order or history influences the results, repeat selected levels in a different order with the same recovery criteria. Do not assume repeated trials within one continuing model run are independent biological replicates or perfectly independent random draws.

Acquire a separate no-probe control at each noise level with the same fixed Patch bias and no stimulus. After a predetermined settling period, select nonoverlapping 100 ms pseudo-trials at the same model-time spacing as probe trials. Preserve their start times and eligibility rules. No zero-amplitude excursion is needed; a zero step may not be detected by an edge-based script. A no-probe control estimates spontaneous activity in a matched observation window, not a direct observation of what would have happened in each specific stimulated trial.

### D3 — Quality control and measurement definitions

Use [Recording formats](../data-analysis/csv-format.md), [Spike detection](../data-analysis/spike-detection.md), [Alignment and averaging](../data-analysis/alignment-and-averaging.md) and [Step measurements](../data-analysis/step-measurements.md). Inspect the delivered stimulus/command, model-time grid and finite Vm, using the same definitions in every condition. Review individual crossings against raw spikes because a high-noise fluctuation can cross the detector without a complete model spike. If the detector is inadequate, revise and reapply a single defensible definition across comparable recordings or report the incompatibility. A saved nominal board timebase may not expose all upstream loss; document that limitation.

Exclude interrupted, missing, clipped or undelivered trials and record why. Do not exclude a valid trial just because it had no spike or had spontaneous pre-probe spikes. In the primary analysis keep pre-probe activity as a recorded covariate; report its frequency, and optionally stratify by pre-probe activity using a predeclared rule and separate denominators. A quiet-baseline-only analysis answers a conditional question and can preferentially remove high-noise trials. Never silently apply the deterministic quiet-baseline criterion from Part B to all noisy trials.

For each eligible trial with onset $t_0$, count events in $[t_0,t_0+100\,\mathrm{ms})$ and compute rate as in Part E. If the trial contains at least one event, record the first-spike latency $\ell=t_{\mathrm{first}}-t_0$; otherwise latency is undefined. Retain the pre-probe count over $[t_0-100\,\mathrm{ms},t_0)$ and check the sample immediately before onset when evaluating a crossing. Use actual verified windows rather than wall-clock timing.

For a fixed level and noise setting with $n$ eligible trials and $k$ responses, report the observed response fraction

$$
\widehat p=k/n,\qquad \bar f=\frac{1}{n}\sum_{i=1}^{n} f_i.
$$

If $n=0$, both are undefined. Valid silent trials have zero count and rate. Report first-spike latency median or mean among responders only, and the sample SD of those latencies as a descriptive jitter measure (undefined when fewer than two respond). A decrease in conditional jitter can coexist with a decrease in response probability; the statistics describe different outcomes. For a finite sample with independent Bernoulli trials, an optional Wilson 95% interval uses $z=1.96$:

$$
\frac{\widehat p+z^2/(2n)\ \pm\ z\sqrt{\widehat p(1-\widehat p)/n+z^2/(4n^2)}}{1+z^2/n}.
$$

This is not a guaranteed coverage interval for serially dependent model trials. Report trial order and counts and treat it as an illustrative independence-based interval unless independence is justified. A result of 0/n or n/n does not prove probability zero or one. Repeated recordings and different initial conditions may be more informative than treating successive sweeps as independent replicates.

**Worked arithmetic example (invented):** 12 responses in 20 eligible trials (one further attempted trial is invalid) yield 0.60, with an illustrative Wilson interval of approximately 0.39–0.78. If eight eligible trials are silent, they contribute zero to mean rate but not a zero latency to the latency distribution. For three responding trials with latencies 10, 20, 30 ms, the conditional mean is 20 ms and sample SD is 10 ms. These are arithmetic examples, not predicted model results.

| Noise | Nominal sigma (a.u.) | Probe level and unit | Eligible / attempted | Responders | Mean rate (Hz) | Conditional latency / SD (ms) | Pre-probe responders | No-probe fraction |
| --- | ---: | --- | --- | ---: | ---: | --- | ---: | ---: |
| | | | | | | | | |
| | | | | | | | | |

### D4 — Compare stochastic response curves

Plot response fraction versus the verified input axis, one curve per noise setting, and annotate $n$ and the matched no-probe fraction. Use the axis provenance rules in Part E: a conditioned stimulus percentage is not a calibrated current command. Show rate and conditional latency separately. In Step Summary, export firing probability, rate and first-spike latency for reviewed steps, including silent trials and individual points. The existing [Python example](../data-analysis/example-notebooks.md) can provide counts and first latencies for stable rectangular probes, but does not calculate spontaneous-control statistics, Wilson intervals or pre-probe classification; calculate these separately from verified windows and event tables. Confirm attempted and excluded trials from the protocol, not merely from automatically detected steps.

A useful prediction is that noise can enable responses below the noise-free threshold, and may also alter response reliability or timing above it. Neither mean firing rate nor jitter must increase monotonically with the Noise control. Report contradictory results, conditional selection and spontaneous spikes. A $P=0.5$ crossing may be bracketed between adjacent levels only when the observed curve supports such an interpolation; otherwise report unbracketed or nonmonotonic results. Do not call it rheobase, infer a universal noise-induced threshold shift, or fit a sigmoid by default. Subtracting the no-probe fraction is a descriptive contrast, not the probability of a causally evoked spike.

Gaussian current noise continuously perturbs the state, including between inputs. Probabilistic synaptic release changes event-dependent transmitter availability and requires controlled presynaptic events. Study that mechanism separately in [Synapses and inputs](synapses-and-inputs.md); do not change release probability during this noise experiment. The binary-noise stimulus generator is also a separate, commanded input waveform rather than this internal Gaussian source.

### D5 — Pilot acceptance

| ID | Proposed check | Evidence |
| --- | --- | --- |
| C3-01 | Noise ownership and other drives verified; zero-noise reference | Settings and current/Vm trace |
| C3-02 | Nominal and observed current SD compared on isolated stable windows | Mean, SD, duration, count and deviations |
| C3-03 | Same verified probe timing and fixed detector across conditions | Protocol, onset review and annotated events |
| C3-04 | Silent, spontaneous and invalid trials kept distinct | Trial-level inclusion and pre-probe log |
| C3-05 | Matched no-probe observations acquired | Pseudo-trial times, counts and fraction |
| C3-06 | Response fraction, rate and conditional jitter reproducible | Individual points and calculations |
| C3-07 | Noise and release controls distinguished; no claim of identical RNG replay | Control record and interpretation |

Record pass/fail/not executed separately for each backend. Include the software version, board revision, firmware, recording identity, effective settings, detector, duration, order and exclusions. These checks are proposed; a flat, nonmonotonic or unbracketed outcome is not automatically a failure if acquisition is valid.

Implementation references: [V3 Gaussian sampler](https://github.com/OpenSourceNeuro/Spikeling/blob/72d9e07e4717ccd79084392f06b6968ccee2a1bc/Firmware/Spikeling_V3/Noise_functions.h), [V3 current and amplitude mapping](https://github.com/OpenSourceNeuro/Spikeling/blob/72d9e07e4717ccd79084392f06b6968ccee2a1bc/Firmware/Spikeling_V3/Core_functions.h), [V3 model constants](https://github.com/OpenSourceNeuro/Spikeling/blob/72d9e07e4717ccd79084392f06b6968ccee2a1bc/Firmware/Spikeling_V3/Model_settings.h), [emulator sampling and drive](https://github.com/OpenSourceNeuro/Spikeling/blob/72d9e07e4717ccd79084392f06b6968ccee2a1bc/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/features/emulator/scope.py). The reviewed implementation does not validate the proposed classroom protocol.

---

## **Part E — Compare excitability across neuron modes**

### E1 — Input–output curves (NPH-04)

**Question:** How does firing rate change with input level, and does that relationship depend on the neuron preset? This pilot implements [NPH-04](../teaching-hub/modules/neurophysiology.md#nph-04); the companion [student worksheet](../teaching-hub/lab-handouts/lab-02-f-i-curves.md) provides the report structure. Allow 60–90 minutes for acquisition and analysis, after the threshold and timebase exercises. Use groups of two to four. These are proposed settings, not measured classroom outcomes.

Complete Parts A–B first. Keep CC, model speed, input route, bias, virtual drugs, photogain, synaptic gains and noise fixed; explicitly set other drives to zero. Begin with Tonic Spiking and select a second available preset (for example Tonic Bursting or Spike Frequency Adaptation) in a separate recording. Verify effective settings after changing preset, since selection can reset model state and other defaults. Establish a quiet baseline and verify recovery rather than assuming equal initial states from equal elapsed time.

| Setting | Proposed starting configuration |
| --- | --- |
| Generator | Intensity steps (not voltage steps) |
| Pre- / post-stimulus | 500 ms each at 0% |
| First level / increment / count | +14% / +2 percentage points / 12 levels (14–36%) |
| Active duration | 500 ms |
| Gap | 500 ms at 0% |
| Loops | 3 |
| Patch command | 0 a.u. |
| Detection | Fixed reviewed main Vm threshold; initially try -30 mV |
| Baseline / late / recovery inspection windows | 100 / 100 / 100 ms |

Use the pilot range from Part B to refine the final levels before recording. Include a verified silent nonzero level, a transition region and several responsive levels without excessive drive or clipping. If there is no such range, report the limitation and change the pilot protocol before the final comparison. Use the same final file, route and settings for both presets. If recovery is insufficient, increase the gap for both. At x0.05, 500 ms of model time nominally takes 10 seconds of wall time; the complete protocol can therefore take many minutes. Plan the session accordingly, or choose a fixed supported faster speed after a timebase and throughput check. Do not equate elapsed recording time with model time.

Follow the board loopback or emulator direct-current route in Part B. Save a separate complete recording for each preset and keep the original generator CSV and matching sidecar. Inspect actual delivery, baseline, step order, duration and recovery. The ascending family is a screening design; confirm selected levels in a reversed or interleaved order if history is a plausible explanation. Do not pool these confirmation trials without retaining the order and checking comparability.

### E2 — Choose an honest horizontal axis

| Available evidence | Reported horizontal axis |
| --- | --- |
| Recorded stimulus and valid reviewed pulse schedule | Stimulus level (%) — stimulus–response curve |
| Stable recorded `Command current (a.u.)` plateaux with a valid holding command | Command current (a.u.) — model-current F–I curve |
| Manual GUI Patch changes with no command channel | Documented nominal Patch setting (a.u.) — separately labelled command-setting response curve |
| Total current alone, changing other drives or unstable command | No independently established command-current axis |

The emulator's recorded CC command is Patch plus direct stimulus, not the summed input. The board may lack that channel. Current-In has a dead zone and command conditioning; equal increments in stimulus % need not yield equal current increments. Compare command and total drive but do not use total drive as an independent command. If the command is transient or the selected stability tolerance is not satisfied, report a stimulus–response curve instead. Never relabel either current units or stimulus percentage as pA or nA without calibration.

As a separate direct-injection option, use the GUI Patch override, choose several small signed or positive levels bracketed by Part B, and hold each level long enough to contain a fixed 500 ms observation window after a predetermined settling interval (for example 100 ms). Return to zero between trials and require a comparable baseline. Document the commanded level and the actual recorded interval; use recorded command when available. Without confirmed onset, this measures a plateau rate, not stimulus-onset latency. Do not combine these settled-window rates with onset-inclusive scheduled step rates. Avoid manual slider timing for short pulses.

### E3 — Extract comparable response measurements

1. Open each CC recording in Neuron Data Analysis. Check [recording provenance](../data-analysis/csv-format.md), ordered timestamps and [spike detection](../data-analysis/spike-detection.md). Select the main Vm channel. Verify the detector visually, use the same threshold for comparable conditions, and document deviations if the same threshold is unsuitable for a different waveform.
2. In [Align & Average](../data-analysis/alignment-and-averaging.md), preview individual steps using the recorded stimulus schedule or verified edges. Review active duration, baseline and recovery; require complete, finite, uninterrupted windows and verified delivery. Exclude artefacts and protocol deviations using the same rules in both conditions. A valid silent trial remains included. Record attempted and eligible trials separately.
3. In [Step Summary](../data-analysis/step-measurements.md), choose the stimulus axis or available stable command-current axis, and one comparable duration and holding level. Inspect actual grouping and input tolerance. Use firing rate, firing probability and first-spike latency in separate exports; keep the individual-points and reviewed-sweep tables as well. Do not hide silent trials in the primary curve.
4. Plot per-trial points and mean ± sample SD for each level and preset; show the eligible count. Use the same axes and input units for comparison. Mark undefined measurements and unmatched levels; do not connect across unmeasured intervals as if they were observations.

For an accepted active step $[t_0,t_1)$, count $N$ detected events and compute

$$
f=\frac{1000N}{t_1-t_0}\ \mathrm{Hz}.
$$

This is the count-based rate over the whole pulse, not the reciprocal of the mean ISI or a steady-state firing rate. A valid silent trial has $f=0$; an invalid trial has no rate. For $n$ eligible trials at one level, report the arithmetic mean of the per-trial rates and sample SD (undefined for fewer than two). The response fraction is $k/n$, with $k$ trials containing at least one active-window event; first-spike latency is defined only for responders and must use the verified onset. Report its conditional mean or median, labelled consistently, with the responding count. With $n=0$, the fraction is undefined.

For two distinct observed levels $I_1,I_2$ in a predeclared responsive interval, a descriptive local gain is

$$
g_{FI}=\frac{\bar f(I_2)-\bar f(I_1)}{I_2-I_1}.
$$

Units are Hz/a.u. for model current, or Hz per percentage point for a stimulus-response slope. Use the same interval for preset comparisons, show the individual observations, and do not extrapolate across a silent-to-firing transition or fit a universal linear gain. Negative or non-monotonic slopes and bursting are legitimate observations. A fitted slope over several levels is optional only if the stated interval supports it; report residuals and the fit definition. Repeated trials on one model are not independent biological replicates.

**Worked arithmetic example (invented, not acquired data):** three valid 500 ms trials at 6 a.u. with counts 0, 2 and 4 yield rates 0, 4 and 8 Hz, mean 4 Hz, sample SD 4 Hz and response fraction 2/3. If one additional trial is invalid, report 3 eligible of 4 attempted. At 8 a.u., if the three valid counts are 4, 5 and 6, the mean is 10 Hz; the two-level slope is 3 Hz/a.u. A valid zero count has undefined first-spike latency. These numbers illustrate arithmetic only; they are not recommended amplitudes or expected firing rates.

| Preset | Level and unit | Duration (ms) | Eligible / attempted | Mean rate (Hz) | SD (Hz) | Responders / eligible | Conditional latency (ms) |
| --- | --- | ---: | --- | ---: | ---: | --- | ---: |
| | | 500 | | | | | |
| | | 500 | | | | | |
| | | 500 | | | | | |

### E4 — Independent Python analysis

Use the [Python electrophysiology example](../data-analysis/example-notebooks.md) and its recording-integrity loader for eligible isolated rectangular steps. The script is intentionally stricter than the GUI; it requires regular sampling, a stable nonbaseline plateau, a supported baseline and finite Vm. It detects actual excursions, not the scheduled step table. A conditioned command or irregular/short window may be excluded; check `steps.csv` and compare against reviewed GUI windows rather than loosening tolerance simply to make the script accept a sweep. The script groups by duration in samples and level tolerance, does not review unexpected baseline spikes or automatically reject all inadequate recovery from scalar rates, and does not compute a gain fit. Apply the practical's additional quality criteria separately before calculating the reported metrics. Preserve the provenance and export tables. The command-current axis is available only if the explicit column is present; otherwise choose `stimulus` and label the result accordingly.

### E5 — Pilot acceptance

| ID | Proposed check | Evidence |
| --- | --- | --- |
| C2-01 | Verified quiet baseline and same final protocol for both presets | Settings, stimulus and input traces |
| C2-02 | Silent, responsive and transition levels acquired, or range limitation documented | Reviewed trial table |
| C2-03 | Fixed active window and valid event counts; silence separated from missing data | Per-trial counts, duration and exclusions |
| C2-04 | Axis provenance, holding and stability verified | Recorded command or documented stimulus/setting |
| C2-05 | Rate, SD, probability, conditional latency and contributor counts reproducible | Export tables and calculations |
| C2-06 | Python versus GUI comparison restricted to equivalently eligible windows | Parameters, matched trials and any discrepancy |
| C2-07 | Gain interval and units stated; no assumption of monotonicity | Annotated plot and limitations |

Record each check as pass/fail/not executed for the selected board and emulator revisions. An unresolved or non-monotonic result can be scientifically useful; do not mark a prediction as observed without acquisition. See [Assessment and learner evidence](../teaching-hub/assessment-rubrics.md).

---

## **Discussion prompts (useful for lab reports)**

- Why might “threshold” depend on recent spiking?
- How does adding noise change the meaning of threshold?
- What does it mean for a neuron to be “more excitable”?
- If two modes have the same threshold, can their firing patterns still differ?

---

## **Extensions (optional)**

- **Strength–duration extension:** extend the duration family in Part B and check whether an operational long-duration asymptote is supported.
- **Spike-triggered averages:** align Vm or current around spikes.
- **Synaptic threshold:** use an excitatory synapse input as the drive and ask how much presynaptic spiking is needed to recruit postsynaptic spikes.

---

## **What to read next**

- Pattern diversity: [Adaptation and firing patterns](adaptation-and-firing-patterns.md)
- Synaptic drive: [Synapses and inputs](synapses-and-inputs.md)
- Two-unit coupling: [Network with two units](network-two-units.md)
- Data pipeline: [Recording and export](../user-guide/recording-and-export.md)
