# Imaging simulation — spikes, calcium and fluorescence

!!! warning "Pilot worksheet — experimental acceptance pending"
    This is a proposed student practical for [IMG-01 — Spikes to calcium to fluorescence](../modules/calcium-imaging.md#img-01), IMG-02, IMG-03, IMG-04 and IMG-05. The numerical references below were checked independently against the audited model equations; they are not acquired GUI or board recordings. Verify the settings and acquisition workflow before distributing the worksheet. An instructor-validated dataset and answer key remain development work.

**Suggested duration:** 45–60 minutes for Parts A–C; separate acquisition and analysis sessions for Parts D–H; pairs of students; one computer with the GUI. A compatible connected board is optional. Complete the [introductory practical](lab-01-getting-started.md) first.

## Learning objectives

- Distinguish electrical activity, calcium-driving events, simulated calcium concentration and sampled fluorescence.
- Explain calcium rise, clearance and temporal summation from the event kernel.
- Compare GECI affinity, saturation and effective response kinetics without conflating them.
- Preserve the sample/frame recording and metadata for subsequent analysis.
- Process optical frames, measure transients, align repeated responses and evaluate inferred events against declared references.

Read [Calcium imaging simulation](../../user-guide/fluorescence-imaging-sim.md), [Stimulus recipes](../../experiments/stimulus-recipes.md) and [Scope, evidence and teaching limits](../scope-and-evidence.md). All calcium and fluorescence values are simulated, including when a physical board supplies the neuronal activity. No microscope or actual indicator is involved.

## Part A — Establish the source and resting reference

1. Start the Neuron Emulator, select Tonic Spiking and CC. Alternatively connect a compatible board. Use one main neuron, disable other drives, clear drugs and disable STP, probabilistic release and neuronal noise. Keep the two auxiliary connections or unused synaptic inputs inactive.
2. Open **Imaging → Imaging Simulation**, select the active source and connect. Display main Vm, Calcium 1 and Fluorescence 1. Check that the source continues to run; this is a separate forward observation workspace, not a new electrical stimulus generator.
3. Set or verify the following *effective* settings. An inactive override restores its default; verify the value rather than assuming it is zero.

| Setting | Pilot value |
| --- | --- |
| Calcium baseline | 0.10 µM |
| Calcium jump | 0.10 µM |
| Calcium rise / decay | 20 / 200 ms |
| Calcium noise | 0 |
| Frame rate | 10 kHz (override off, one frame per nominal 0.1 ms step) |
| Laser / PMT | 100% / 100% |
| Fluorescence scale / offset | 1 / 0 |
| Fluorescence noise / photon shot noise | 0 / 0 |
| Observation model | Linear for Parts A–B; Equilibrium (Hill) for Part C |

4. Establish a quiet source with zero calcium-driving events. Begin with a fresh observation session and verify baseline stability before measuring. Do not change optical gains while comparing kinetics. Use fixed plot scales or numeric exports rather than apparent height under Auto Range.
5. Record a neutral baseline and save a complete imaging recording triplet: `name.csv`, `name_frames.csv`, `name_meta.json`. Confirm that calcium is near 0.10 µM and fluorescence is stationary. Use the actual model settings in metadata, not assumptions about disabled controls.

!!! note "Event provenance"
    The emulator supplies source event flags when available; the imaging controller otherwise detects Vm crossings with a refractory rule. The saved `Calcium event 1` channel is the event input to this forward model, not an independently measured biological spike count. The main calcium events are suppressed when the main source is known to be voltage clamped. Use CC for this practical. Do not infer the calcium-driving event count from fluorescence peaks, stimulus pulses or a separate Vm threshold detector.

## Part B — Calcium kernel and temporal summation

In the noise-free kernel, an isolated event at time zero contributes

$$
K(t)=A e^{-t/\tau_d}(1-e^{-t/\tau_r}),\quad t\geq 0.
$$

Contributions add to the baseline. The discrete states both receive $A$ on the event sample, so their difference is initially zero. The effective peak time and peak increment are

$$
t_p=\tau_r\ln(1+\tau_d/\tau_r),\qquad \Delta C_p=K(t_p).
$$

1. Use a short positive current pulse on the source, e.g. a 10 ms rectangular stimulus in CC with 500 ms neutral pre-stimulus and at least 8,000 ms neutral recovery. For hardware use the compatible Stimulus Output → Current-In loopback with power off when wiring, and allow neutral-reference acquisition. In the emulator enable the direct current route only. Begin with +17% and adjust the command or pulse duration in a pilot until one calcium-driving event is observed. A stimulus pulse is not proof of exactly one event.
2. Save at least three eligible isolated-event trials with no other calcium-driving event in the preceding 1,000 ms or following 1,000 ms. Require a stable pre-event baseline; extend recovery if residual calcium or indicator activity is visible. Measure baseline over the last 100 ms before the event, peak concentration in the next 1,000 ms, peak increment and time to peak relative to the event sample. Use the source-sample calcium column, not held frame values.
3. Repeat with pairs of short pulses, targeting event-to-event intervals of 20, 100 and 500 ms. Adjust the inter-pulse gap in a pilot; retain only trials containing exactly two events and no additional events in the measurement window. Record actual event separation, not the programmed gap. If a desired interval is unattainable, report it and compare attainable intervals against the corresponding kernel prediction. Do not assign zero to an invalid trial.
4. Compare the maximum concentration after the first event through 1,000 ms after the second, and the paired-to-isolated peak-increment ratio. A two-event response can overlap without implying altered calcium entry per spike.

### Independent numerical reference

For the stated kernel parameters, continuous peak time is 47.958 ms and isolated peak increment is 0.071527 µM. The table uses an ideal 0.1 ms grid with event samples at the indicated times, and a fully resting initial state.

| Event times (ms) | Peak time from first event (ms) | Peak calcium (µM) |
| --- | ---: | ---: |
| 0 | 48.0 | 0.171527 |
| 0, 20 | 60.8 | 0.241199 |
| 0, 100 | 138.6 | 0.220439 |
| 0, 500 | 546.4 | 0.178011 |

The predictions assume exact driving event times, zero noise, no preceding tail and fixed kernel parameters. A different event history requires recomputing the sum of kernels. Compare the acquired traces with predictions based on the saved flags; sample-grid agreement is not a hardware timing calibration.

## Part C — GECI presets and kinetics

Select **Equilibrium (Hill)**. This option applies a saturating target followed by effective indicator kinetics, rather than instantaneously mapping calcium to fluorescence:

$$
S_\infty(C)=\frac{C^n}{C^n+K_d^n},\qquad
S_{k+1}=S_k+(1-e^{-\Delta t/\tau})(S_\infty(C_k)-S_k).
$$

The rise constant is used when the target exceeds the previous state; otherwise the decay constant is used. At $C=K_d$, equilibrium occupancy is one half. At high calcium, occupancy approaches one; the optical response need not increase linearly with event count.

For zero background, unit optical gain and no bleaching or noise, the model's resting-reference percentage is

$$
100\,\frac{D(S-S_b)}{1+DS_b},\qquad S_b=S_\infty(C_b).
$$

Here $D$ is the intrinsic saturation dynamic range, not a percent or the observed resting-reference ΔF/F₀.

| Setting | GCaMP6s | GCaMP6f | 6s with decay override |
| --- | ---: | ---: | ---: |
| $K_d$ (µM) | 0.144 | 0.375 | 0.144 |
| Hill coefficient | 3 | 3 | 3 |
| Rise (ms) | 125 | 60 | 125 |
| Decay (ms) | 580 | 140 | 140 |
| Intrinsic dynamic range | 60 | 50 | 60 |

1. Select GCaMP6s; confirm the preset and reset any overrides. Re-establish a fully resting baseline, including indicator recovery. Use the isolated-event protocol with at least 8,000 ms recovery between trials and verify the actual calcium events and concentration. If necessary restart the imaging observation between conditions; preserve the complete recordings.
2. Repeat with GCaMP6f. These presets change affinity, kinetics and dynamic range simultaneously, so a change of fluorescence amplitude or timing cannot be attributed solely to one time constant.
3. Return to GCaMP6s. Override **indicator decay** to 140 ms, leaving all other effective parameters unchanged. Compare with unmodified GCaMP6s at matched calcium histories. This is a controlled kinetics-only comparison.
4. Measure peak resting-reference ΔF/F₀, peak latency relative to the calcium event, and residual ΔF/F₀ at 1,000 ms. Use independent frames and their source-sample times. A 10 kHz frame rate is a numerical teaching condition, not a typical imaging-camera rate. Preserve the difference between the simulation's configured resting reference and any empirical baseline selected in [Calcium imaging analysis](../../data-analysis/fluorescence-analysis.md).

### Independent numerical reference

The following values come from the stated discrete calcium recurrence and directional indicator filter, with the indicator initialised at its equilibrium resting occupancy. All conditions use one event, identical calcium, 0.1 ms source steps and noise-free observations on every step.

| Condition | Peak ΔF/F₀ (%) | Peak latency (ms) | ΔF/F₀ at 1,000 ms (%) |
| --- | ---: | ---: | ---: |
| GCaMP6s | 84.699 | 184.5 | 30.998 |
| GCaMP6f | 125.502 | 115.6 | 3.117 |
| GCaMP6s, decay 140 ms | 84.699 | 184.5 | 4.192 |

In this isolated-event calculation, changing decay alone does not change the peak but markedly changes the tail. The full preset comparison changes both peak and latency. These are predictions of the shipped parameter choices, not measured indicator performance or a general ranking of indicators.

## Part D — Frame rate and temporal sampling (IMG-02)

Allow a further 25–35 minutes for Parts D–E, or run these as a separate session after Parts A–C. See [IMG-02 — Frame rate and temporal filtering](../modules/calcium-imaging.md#img-02) and [IMG-03 — Baseline, ΔF/F, noise and bleaching](../modules/calcium-imaging.md#img-03).

Keep the calcium settings from Part A. Select the Linear observation, unit scale, zero offset, laser and PMT at 100%, and zero noise (including calcium noise and shot noise). Start each comparison with an unbleached, settled observation state. Retain the same source and isolated-event protocol from Part B; verify exactly one saved calcium-driving event and a quiet baseline, rather than assuming one event per stimulus pulse.

| Frame rate control (kHz) | Rate (Hz) | Nominal interval (ms) | Purpose |
| ---: | ---: | ---: | --- |
| 10 (override off) | 10000 | 0.1 | Model-step observation reference |
| 0.1 | 100 | 10 | Fine temporal sampling |
| 0.02 | 20 | 50 | Coarser sampling |
| 0.01 | 10 | 100 | Potentially missed transient peak |

1. Save separate recordings at each frame rate; change imaging settings only when recording is stopped. The imaging parameter panel is locked during capture. Use the same calcium parameters, stimulus and source state and acquire at least three eligible isolated-event trials per condition. Verify effective rates and controls, not just displayed settings; if a setting is unavailable in your build, document the nearest supported rate.
2. In `name.csv`, count `Calcium event 1` flags and measure the calcium peak and latency from `Time (ms)` and `Ca1 (uM)`. In `name_frames.csv`, use `FrameIdx`, `FrameTime (ms)`, `SourceSampleTime (ms)`, `F1 (a.u.)` and `DF/F0 1 (%)`. `FrameTime` is the scheduled observation time, while `SourceSampleTime` identifies the source sample used for the observation. Use the latter to evaluate event-relative timing; report the actual inter-frame spacing as well. Never count the held fluorescence repeated in source rows as independent frames.
3. Restrict peak measurements to the first 1,000 ms after the calcium event. Use a valid quiet 100 ms pre-event baseline for calcium; for an empirical fluorescence baseline at low frame rates use at least 1,000 ms of quiet frames and report the count. Require complete, finite coverage of the relevant intervals with no timing interruption and no extra events. Keep excluded trials and reasons. A nonzero sampled peak need not equal the true underlying peak; a silent source is not equivalent to a missing frame.
4. Compare sampled fluorescence peak and peak latency with the model-step reference and measure the calcium peak separately. Use the actual observed event-to-frame phase, or change event onset relative to the frame grid in separate trials if feasible. Do not shift the stored frames to create an artificially favourable sampling phase. If source event histories differ, use the saved calcium trace to calculate the corresponding noiseless linear prediction at its recorded frame source times, rather than comparing unmatched peaks.

### Numerical sampling reference

For the isolated event in Part B, with linear gain 1, zero offset, zero noise and no bleaching, the ideal source-step resting-reference ΔF/F₀ peaks at 71.526659% at 48.0 ms. Sampling the same deterministic trace on a regular frame grid produces the following range over all whole-source-step sampling phases. Here phase zero means the first frame coincides with the event. The range is calculated over a 1,000 ms post-event window, with all phase offsets from zero through one frame period minus 0.1 ms; it is not a measured acquisition error bound.

| Rate (Hz) | Phase-zero peak (%) | Minimum sampled peak (%) | Maximum sampled peak (%) | Largest relative peak loss (%) |
| ---: | ---: | ---: | ---: | ---: |
| 10000 | 71.527 | 71.527 | 71.527 | 0.000 |
| 100 | 71.487 | 71.283 | 71.527 | 0.341 |
| 20 | 71.487 | 66.124 | 71.527 | 7.553 |
| 10 | 60.244 | 55.147 | 71.527 | 22.901 |

The frame phase matters: even at a low rate a sample can coincide with the true peak. The source calcium remains unchanged in this deterministic comparison. This model samples rather than integrates over a camera exposure. It does not simulate photon collection during exposure or camera readout. Repeat with a fixed Hill indicator if time permits; indicator filtering changes the shape to be sampled and thus the peak-loss prediction.

| Rate / trial | Event count | Median frame interval (ms) | Event-to-frame phase (ms) | Ca peak (µM) | Frame ΔF/F₀ peak (%) | Peak latency (ms) | Exclusions |
| --- | --- | --- | --- | --- | --- | --- | --- |
| | | | | | | | |

## Part E — Observation gain, noise, bleaching and normalisation (IMG-03)

### E1 — Optical noise and gain

Use a quiet main neuron, linear observation, calcium baseline 0.10 µM, zero calcium noise, frame rate 0.1 kHz, laser 100%, fluorescence scale 1, and fresh unbleached state. Record at least 5,000 ms of settled, event-free model time for each condition (at 100 Hz, approximately 500 independent frames); repeat three times if feasible. Use separate files and change one parameter at a time. Verify the supported slider ranges in the installed build; the following values are proposed pilot settings, not measured hardware calibration.

The noise-free linear mean is $\bar F=\max(0,O+GB\alpha(C+\beta))$, where $G=L P Q$ is the product of laser, PMT and fluorescence scale, $B$ is the shared bleaching multiplier, and $O$ is the additive offset. Equivalently, with default linear coefficients $\alpha=1,\beta=0$, $\bar F=\max(0,O+GBC)$. For the Hill/logistic model replace $C$ in that expression by $1+DS$.

The independent per-frame observation noise is Gaussian with standard deviation

$$
\sigma=\sqrt{\sigma_f^2+q_s^2\bar F+\left[0.02\max(0,P-1)^2GB\right]^2}.
$$

Here $\sigma_f$ is the fluorescence noise floor and $q_s$ is the photon shot-noise scale; the last term is the shipped PMT excess-noise model. It is an illustrative Gaussian approximation, not a physical detector calibration or Poisson photon count. Setting floor and shot noise to zero does not disable PMT excess noise when PMT exceeds 100%. The mean is constrained nonnegative but a noisy observation can be negative. Do not silently clip such frames.

| Condition | PMT (%) | Offset (a.u.) | Floor (a.u.) | Shot scale | Expected mean (a.u.) | Expected SD (a.u.) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Quiet reference | 100 | 0 | 0 | 0 | 0.100 | 0 |
| Observation noise | 100 | 0 | 0.005 | 0.01 | 0.100 | 0.005916 |
| PMT intervention | 150 | 0 | 0.005 | 0.01 | 0.150 | 0.009811 |
| Background intervention | 100 | 1 | 0.005 | 0.01 | 1.100 | 0.011619 |

Compare the latter two conditions separately against Observation noise. If a slider cannot reproduce a value, record the effective value and recompute the expected SD. Calculate raw fluorescence mean and sample SD across eligible independent frames; include the number of frames. A single random sequence need not equal its expected moments. Inspect the source calcium and event flags to confirm unchanged neuronal input. The added background increases shot-noise variance in this implementation because the proxy uses the full mean, including offset. Noise on the optical observation does not feed back into Vm or calcium. An optional separate calcium-noise intervention changes calcium itself; do not combine this with optical noise when investigating causality.

### E2 — Photobleaching and recovery

Use the quiet linear reference with noise zero, PMT and scale at 100% and 1 respectively, offset 0. Keep the same calcium baseline and record fresh sessions separately for the 100% and elevated-laser comparisons. Start at 100% laser with settled calcium and indicator and a fresh observation state (the reset initialises $B=1$); do not reconnect between bleaching and recovery if investigating the same bleaching state. In the audited implementation, imaging parameter changes require stopping the recording, and model timing interruptions reset the observation state. Keep a log of laser changes, acquisition intervals, interruptions and unrecorded time; if that history is uncertain, estimate relative change within each fixed-setting segment and do not claim a precise absolute bleaching trajectory.

For fixed laser factor $L$ (100% = 1) and elapsed model time $t$ in **seconds**, the model uses

$$
B(t)=\begin{cases}
\max(0.05,B_0e^{-0.20(L-1)t}), & L>1,\\
B_0, & L=1,\\
1-(1-B_0)e^{-0.05(1-L)t}, & L<1.
\end{cases}
$$

Try 200% laser for approximately five model seconds, followed (without resetting the observation session) by 50% for approximately twenty model seconds and 100% for approximately five model seconds. Use separate recordings with fixed parameters and retain the actual model-time durations. If these settings or durations are impractical, use supported values and recalculate. At slow board speed twenty model seconds may require a much longer wall-clock acquisition. Stop if the connection or timing becomes unreliable. Reducing the laser reduces instantaneous raw signal even while the simulated bleaching state recovers.

Ideal uninterrupted state predictions (not acquired results):

| Segment | Duration (model s) | End $B$ | End resting-reference ΔF/F₀ (%) |
| --- | ---: | ---: | ---: |
| 200% laser, starting at 1 | 5 | 0.367879 | −63.212 |
| 50% laser, starting at previous end | 20 | 0.616600 | −38.340 |
| 100% laser, starting at previous end | 5 | 0.616600 | −38.340 |

The recovery is an educational approximation, not a claim that real photobleaching reverses. For quiet calcium and nonzero gain, compare the ratio $(F-O)/(F_0-O)$ within each fixed-setting recording to assess $B$. The predicted exponential decline can be assessed from the slope of the log ratio while above the lower clamp; do not fit across laser transitions, interruptions or mixed settings. A flat trace at 100% may be bleached already; a fresh session is required for a baseline of 1.

### E3 — Model baseline versus empirical ΔF/F₀

The model computes $F_0$ from resting calcium and the current optical settings, without bleaching or noise. Its displayed value is

$$
100\,\frac{F-F_0}{F_0-O}.
$$

For an unbleached linear example with calcium changing from 0.10 to 0.15 µM, the resting-reference response is 50% for positive gain whether offset is zero or 1. With gain 1 and offset 1, $F_0=1.10$, $F=1.15$; incorrectly dividing by the uncorrected 1.10 gives 4.55%. The background-corrected reference must be positive; if not, normalisation is unavailable, not zero. In a quiet bleaching experiment the displayed reference is not fitted to the falling fluorescence, so ΔF/F₀ equals $100(B-1)$. In contrast, an empirical baseline fitted to already-bleached data may obscure that loss. A rolling or fitted baseline is an analysis choice, not restoration of the original photons.

Save the raw frame values and compare the model reference in metadata with the selected empirical baseline in [Calcium imaging analysis](../../data-analysis/fluorescence-analysis.md). Use the same background correction and explain baseline selection. Do not apply a second baseline correction to an already normalised signal as though it were raw fluorescence. Report undefined values, frame counts and timing interruptions rather than filling missing frames with zero.

| Condition / trial | Frame count | Raw mean (a.u.) | Raw SD (a.u.) | Model F0 / offset (a.u.) | ΔF/F₀ or end B | Ca unchanged? | Notes |
| --- | --- | --- | --- | --- | --- | --- | --- |
| | | | | | | | |

Explain why a lower frame rate may miss a calcium-driven fluorescence peak, why PMT gain can increase both signal and noise, and why decreasing laser intensity is not equivalent to instantaneous bleaching recovery. Identify which observations depend on the simulation model versus the acquisition schedule.

## Part F — Process saved fluorescence and measure transients

This analysis practical extends Parts A–E and [IMG-05](../modules/calcium-imaging.md#img-05). Allow a separate 45–60 minute session for analysis, or divide it into three activities. Use the independent frame table, not repeated held fluorescence in the model-sample CSV. Load a member of the schema-2 recording triplet in **Imaging Data Analysis**; check the file identity, frame count, frame cadence, source-event provenance and interruptions. No running neuron is needed for saved-recording analysis.

### F1 — Acquire or select matched protocols

Prefer the emulator for event timing; the board route remains possible with nominal model-time and threshold-detected reference limitations. Reuse the isolated-event and pair protocols from Part B with the calcium parameters in Part A, GCaMP6s in Equilibrium (Hill), laser and PMT 100%, scale 1, offset 0 and zero calcium/optical/neuronal noise. Make separate acquisitions at 0.1 kHz (100 Hz) and 0.02 kHz (20 Hz). Use at least five eligible trials per condition. A useful isolated-event loop has 500 ms pre-stimulus, one 10 ms pulse (pilot +17%, refine to exactly one recorded driving event) and 7,490 ms recovery: 8,000 ms total. The 7,490 ms post-pulse recovery is shorter than the at-least-8,000 ms recovery suggested for the GECI comparison in Part C; this shorter recovery is a separate pilot setting and is acceptable only after verifying a fully settled baseline. Otherwise extend the loop and use its actual period in Part G. For pairs use a second short pulse and adjust its delay to obtain measured event separations near 20, 100 or 500 ms; preserve the full loop length by adjusting the final recovery. Use separate files for each protocol and acquisition setting. Record a quiet reference and enough baseline before the first active event. Do not equate programmed pulse count with calcium-event count, or classify a trial with missing coverage as a silent response. Review actual event counts and time intervals when validating, without tuning inference on the evaluation references.

### F2 — Processing and baseline selection

Open **Processing**. Start with metadata background subtraction, fixed baseline from a documented quiet interval (e.g. the first 300 ms of a recording starting at model time zero, only if actually quiet and covered), bleach correction Off and smoothing None. Enter absolute recorded frame times; recordings need not start at zero. Apply and inspect raw, processed and model-normalised traces. Repeat with the 20th-percentile baseline as a sensitivity analysis, not a guarantee of rest. On the noisy condition from Part E, compare no smoothing with a 50 ms moving mean (five samples at 100 Hz, one at 20 Hz); do not change smoothing only to improve apparent SNR. On a bleaching recording compare correction Off/On with a 3,000 ms envelope window; use a fixed-setting segment, inspect the envelope and clipped gains, and distinguish slow activity from optical drift. Never smooth through missing frames or interpret rolling corrections as recovery of missing information.

The empirical baseline is calculated after background subtraction and optional correction/filtering. For raw resting fluorescence 100 a.u., peak 120 a.u. and offset 20 a.u., the background-corrected resting baseline is 80 a.u. and peak ΔF/F₀ is 25%; without background correction it is 20%. A nonpositive reference is invalid. The model's unbleached resting reference and empirical baseline need not agree. Save the processing CSV and JSON in a new analysis directory. Report effective frame rate, valid frame count, gaps, baseline and the noise/SNR proxies with their assumptions; a stationary zero-noise trace does not have a defined finite SNR proxy.

### F3 — Transient detection and kinetics

Open **Transients** and choose recorded ΔF/F₀, then processed ΔF/F₀ after applying the declared recipe. Use the following screening settings (not validated universal thresholds): minimum prominence 5 percentage points, minimum amplitude 5 percentage points, width 20 ms, separation 150 ms, local baseline window 200 ms. For the isolated-event loop select stimulus rising edge, threshold 0%, response window 1,500 ms; verify the observed onset and the coverage. For multi-pulse loops use a loop trigger and a suitably long, nonoverlapping window (e.g. 2,000 ms from loop onset if both events and optical onsets occur inside it). Keep the same detection recipe for comparisons and report any justified sensitivity analysis separately.

| Metric | Interpretation |
| --- | --- |
| Amplitude | Peak minus local pre-peak 20th percentile (percentage points) |
| Prominence | Height above the surrounding prominence contour |
| Width (`fwhm_ms`) | Time at half prominence, not necessarily half baseline-subtracted amplitude |
| Rise 10–90% | Difference of interpolated rising crossings |
| Decay 1/e | Time from peak to falling 1/e level, not necessarily an exponential fit |
| Positive AUC | Baseline-subtracted positive area from resolved 10% onset to recovery |
| Response fraction | Responding usable trials / usable trials; missing coverage excluded |

Inspect individual peaks and coverage. A detected peak may combine several events. Rise/decay/AUC are undefined when necessary crossings are unresolved. Interpolation does not improve the independent camera resolution. The peak-separation rule can suppress a nearby transient and is not a physiological refractory period. Do not infer spike count from the number of optical peaks. Repeat at 20 Hz and on matched event pairs; compare peak number, amplitude, widths and unresolved metrics rather than assuming a missed peak equals a missed spike. Export transient CSV and metadata.

| Trial / condition | Usable? | Optical peaks | Amplitude (pp) | Half-prominence width (ms) | Rise (ms) | Decay 1/e (ms) | AUC (pp·ms) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| | | | | | | | |

## Part G — Align and average stimulus-evoked fluorescence

1. Open **Align & Average**, select neuron 1 and recorded or processed ΔF/F₀. Use the matching recipe from Part F. For the single-pulse 8,000 ms loop choose the stimulus rising edge (threshold 0%) as anchor and a 200 ms pre-window. For a pair protocol choose the loop trigger instead, with a pre-window supported by the recording; never treat both pulse onsets as separate full loops. Use the known period 8,000 ms (or the extended loop duration) if verified, or automatic period detection with at least three anchors. Inspect the stimulus and trigger first. Record the full pre-window and post-anchor period for each retained trial. The stimulus rising edge occurs 500 ms after loop start in the example, so the final 8,000 ms post-anchor window extends 500 ms past the nominal end of the last playback loop. Keep recording at the neutral baseline long enough to cover that additional time and confirm that the generator does not resume a nonneutral periodic stimulus. Alternatively exclude the incomplete final repetition; do not shorten only its analysis window.
2. The relative optical grid uses the nominal camera interval; it does not fabricate finer independent samples. Accept only repetitions with the required model-time support and at least 80% finite optical bins (and at least three). Review irregular periods, source gaps, insufficient coverage and accepted anchor times. Optical gaps are not bridged by interpolation; a retained trial can have missing bins.
3. Display individual repetitions, mean, SD/SEM and per-bin contributor counts. For each bin use only finite values. Compare 100 Hz and 20 Hz conditions at matched event histories. Within-recording repetitions are not independent biological replicates; averaging is not faster acquisition. Compare the peak of the mean trace with the mean of individual peaks and explain why they can differ.
4. Use **Compare** for separate recording identities, with the same processing recipe and cycle settings. Inspect stimulus equivalence and both coverage profiles before interpreting a difference. Export into a new analysis directory with distinct names. In the audited GUI the alignment exporter lacks source-path overwrite protection; never select an acquisition filename. The Compare difference header may always say comparison minus reference even when the reverse is selected; use `settings.difference_direction` in provenance to determine sign. See [Fluorescence analysis](../../data-analysis/fluorescence-analysis.md) for these source-level limitations. Keep original input hashes separately, particularly for alignment exports.

## Part H — Infer events from fluorescence, then validate

### H1 — Blind optical inference

Open **Inference**. Use recorded ΔF/F₀ initially, or explicitly select the already processed signal; the solver does not use Vm, calcium or reference flags in fitting. Use an isolated-event calibration recording to choose settings, then lock the recipe before revealing references on separate evaluation recordings (e.g. different event-pair intervals or newly recorded repetitions). Do not use the same revealed reference to tune and claim held-out performance. Save pre-reveal outputs if assessing blinding.

| Setting | Initial screening values |
| --- | --- |
| Kernel | AR(1), then AR(2)-like in a separate run |
| Decay / rise | 300 / 50 ms (rise only for AR(2)-like) |
| Baseline percentile | 20 |
| Sparsity penalty | 0.5 |
| Innovation threshold | 0.8 percentage points |
| Minimum event separation | 70 ms |
| Analysis interval | 20 ms |
| Iterations | 180 |

The nonnegative sparse objective is $\tfrac12\|As-y\|_2^2+\lambda\sum_i s_i$, with $s_i\ge0$ and $y$ baseline-subtracted optical observations. AR(1) uses a decaying exponential, AR(2)-like uses a peak-normalised difference of exponentials. Its rise constant is not the forward calcium rise parameter or measured fluorescence rise time. Actual observations are selected, not interpolated to a faster grid. The linear additive model is an approximation to nonlinear GECI observations; the fitted innovations are in percentage points, not numbers of spikes. Compare RMSE, R², inferred events and reconstruction residuals. Changing the innovation threshold or minimum separation affects reported candidates rather than establishing a new physiological refractory period. The default 70 ms separation cannot resolve two candidates within 20 ms in the same segment, regardless of acquisition rate. Use a prespecified secondary sensitivity analysis (e.g. separation 20 ms and analysis interval 10 ms at 100 Hz) on calibration data, then evaluate on untouched recordings. A 20 Hz recording still has only 50 ms nominal frame spacing.

### H2 — Reveal and compare against recorded driving events

Reveal the reference only after locking the inference recipe. Use `Calcium event 1` as the reference for main-neuron analysis; inspect provenance (source event flags or Vm-derived events). These are simulation-driving events, not independently measured biological spikes. Reference observability means temporal coverage by a continuous fitted optical segment, not guaranteed resolvability. Report excluded references separately. Use 100 ms as the initial declared matching tolerance and 20, 50 ms as a predeclared sensitivity comparison. The audited validator greedily pairs events by nearest absolute time error, one-to-one; it is not guaranteed to maximise the matched count. Review cross-gap matches manually, as the implementation does not restrict assignment to the same segment. Keep tolerances identical across conditions; never select a wider tolerance just to improve agreement.

For matched pairs TP, unmatched estimates FP and missed *observable* references FN:

$$
P=\frac{TP}{TP+FP},\quad R=\frac{TP}{TP+FN},\quad F_1=\frac{2PR}{P+R}.
$$

Zero denominators are undefined (including F1 if either precision or recall is undefined); when both are defined and zero, F1 is zero. Signed timing error is inferred minus reference time. Report the median signed and absolute timing errors only for matches. Keep optical reconstruction quality separate from event agreement: a high R² does not prove correct spike timing or count. Rate correlation uses complete equal-duration bins; undefined for fewer than three bins or constant counts. Export the event table, reconstructed frame table and metadata with the reference revealed, and keep the pre-reveal export separately if required. Missed-reference rows are not estimated events.

### Independent numerical reference — analysis arithmetic

The following synthetic cases test the conventions, not the production deconvolution solver or measured indicator performance. The documented detector widths, alignment moments and greedy matching examples were independently calculated on simple fixtures. Run the existing production inference regression suite separately (from the GUI source directory): `python -m pytest -q tests/test_imaging_data_analysis_inference.py`.

| Case | Expected result |
| --- | --- |
| Raw rest 100, peak 120, offset 20 a.u. | Corrected 25%, uncorrected 20% |
| Optical peak 25%, local baseline 10%, surrounding valleys 5% | Amplitude 15 pp, prominence 20 pp; half-prominence level 15% |
| Aligned bin 10%, 20%, missing | Count 2, mean 15%, sample SD 7.071 pp, SEM 5 pp |
| Four observable references at 100, 300, 500, 700 ms; estimates 110, 285, 900 ms; tolerance 20 ms | TP 2, FP 1, FN 2; precision 2/3, recall 1/2, F1 4/7; signed median −2.5 ms, absolute median 12.5 ms |
| Estimates 0, 4 ms; references 3, 7 ms; tolerance 4 ms | Greedy nearest-first matches only 4→3; a different assignment could match twice |
| No estimates, four observable references | Precision and F1 undefined, recall 0 |

| Evaluation file / frame rate | Kernel / fit settings | Eligible references / excluded | Inferred events | TP / FP / FN | Precision / recall / F1 | Median signed / absolute error (ms) | RMSE / R² |
| --- | --- | --- | --- | --- | --- | --- | --- |
| | | | | | | | |

Explain why multiple electrical events may produce one optical transient, why the frame rate and inferred-event separation jointly constrain timing, and how baseline, saturation, noise and the assumed kernel can affect inference. Compare the two acquisition rates without changing reference definitions or selecting only favourable trials. If desired, repeat with GCaMP6f as a separate matched preset comparison, not a decay-only intervention.

## Student results and interpretation

For each condition retain the source type, version, effective settings, protocol file, recording triplet, excluded trials and reason. Record at least three eligible repetitions and report the mean and sample SD where defined. Use `undefined` for unmeasurable quantities rather than zero.

| Trial / condition | Calcium-driving events / interval | Calcium peak (µM) | Calcium latency (ms) | ΔF/F₀ peak (%) | Fluorescence latency (ms) | Residual at 1,000 ms (%) |
| --- | --- | --- | --- | --- | --- | --- |
| | | | | | | |

Explain why calcium does not jump instantly by $A$, why pairs can produce a larger calcium peak without plasticity, why fluorescence can peak later than calcium, and why changing a full GECI preset is not a kinetics-only intervention. Identify one limitation of translating these results to an actual microscope recording.

## Proposed instructor acceptance checks

All practical checks remain pending until run on the intended GUI and source. Mark pass, fail or not applicable, attach recordings and note deviations.

| ID | Check | Expected observation |
| --- | --- | --- |
| IMG-P01 | Quiet CC source | Stable baseline and no calcium-driving events |
| IMG-P02 | Isolated event | Event sample at baseline, delayed rise and subsequent decay |
| IMG-P03 | Event pairs | Kernel sum agrees with measured event spacing within a documented tolerance |
| IMG-P04 | Preset comparison | Effective settings and matched calcium histories verified |
| IMG-P05 | Decay-only intervention | Unchanged calcium and affinity; different fluorescence tail |
| IMG-P06 | Recording | Complete triplet, valid frame/source timing, settings and event channels |
| IMG-P07 | Analysis eligibility | Extra events, interrupted recordings and unsettled baselines identified rather than counted as silent trials |
| IMG-P08 | Frame sampling | Independent frames and actual source-sample times verified; unchanged calcium for matched events |
| IMG-P09 | Peak loss | Sampled peak and latency interpreted with frame phase and coverage |
| IMG-P10 | Noise controls | Quiet baseline and independent frame statistics; PMT excess noise accounted for |
| IMG-P11 | Gain and background | Raw and normalised signals distinguished; positive reference checked |
| IMG-P12 | Bleaching | Separate fixed-setting segments with documented model-time history and recovery |
| IMG-P13 | Baseline provenance | Model versus empirical normalisation documented; undefined values retained |
| IMG-P14 | Processing | Fixed quiet reference, metadata offset, gaps and output provenance verified |
| IMG-P15 | Transients | Peaks, local baseline and half-prominence width reviewed; unresolved kinetics not zero-filled |
| IMG-P16 | Alignment | Correct anchor, period, contributor counts and rejected repetitions recorded |
| IMG-P17 | Export | New output directory; source hashes unchanged; difference direction verified |
| IMG-P18 | Inference | Optical fit before reference reveal, locked calibration/evaluation recipe |
| IMG-P19 | Validation | Observable/excluded references, matching tolerance, TP/FP/FN and undefined metrics reported |
| IMG-P20 | Acquisition comparison | Matched event histories, frame cadence and event-separation limitations documented |

## Further work

- [Fluorescence-imaging simulation guide](../../user-guide/fluorescence-imaging-sim.md)
- [Recording and export](../../user-guide/recording-and-export.md)
- [Calcium imaging analysis](../../data-analysis/fluorescence-analysis.md)
- [Neural-data analysis catalogue](../modules/data-analysis.md)

The GUI is a reduced forward simulation. It does not reproduce real optics, motion, tissue or neuropil without external data. The completed imaging pilot sequence links forward simulation to saved optical analysis and reference-based inference. Experimental acceptance, a validated dataset and instructor answer key remain pending.
