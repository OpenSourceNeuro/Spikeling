# Calcium imaging

!!! info "Curriculum status"
    IMG-01–05 are source-reviewed pilot teaching specifications with independent numerical references. Release-ready settings, worksheets, notebooks and answer keys still require empirical and instructor validation.

[Return to the module catalogue](index.md)


**Family source cluster:** \[P2; O3; T2 Ch.6; G6\]

## Shared preparation and evidence rules

Read [Calcium imaging simulation](../../user-guide/fluorescence-imaging-sim.md), [Lab 04](../lab-handouts/lab-04-imaging.md), [CSV format](../../data-analysis/csv-format.md) and [Fluorescence analysis](../../data-analysis/fluorescence-analysis.md). The three imaging channels are one-pixel observations of the main and two incoming neuronal signals, not spatial ROIs. Even with a physical board, all calcium and fluorescence are simulated. No microscope or actual indicator is required.

Use a running CC source and confirm Imaging Simulation reports Receiving. Document backend, versions, preset, speed, effective settings, override states, timing warnings and source-event provenance. Prefer the emulator for the initial pilot; physical-board timing is nominal. Board calcium events come from received Vm upward crossings of −20 mV with a 3 ms model-time refractory rule; the emulator uses supplied flags when available and the Vm detector otherwise. Those flags need not be identical to numerical resets or one event per biological spike. The main calcium events are suppressed in known VC. Use the saved `Calcium event 1` field for the main channel and do not substitute the generic Trigger or a count of fluorescence peaks.

Preserve `name.csv`, `name_frames.csv` and `name_meta.json` together. Use the source model time for Vm, event flags and calcium; use independent frame observations for fluorescence, not held copies in the sample CSV. Record `FrameTime (ms)` and `SourceSampleTime (ms)` separately. The former is the scheduled frame clock, the latter locates the source sample used for the observation. The frame-rate control uses kHz, whereas schema-2 `imaging_params.frame_rate` is in Hz. Review declared fallback timing, actual cadence, frame/sample cross-references, interruptions and file hashes where available. Do not repair missing observations by inventing zeros or interpolate across gaps.

Configure effective imaging values before recording, since controls are locked during capture. Stop and save before changing settings or disconnecting. A timing interruption can reset the observation state. Establish a fresh, settled baseline and preserve all attempts, including unsupported settings. The proposed durations below are teaching allocations; prepare station settings in advance and distribute repeated acquisitions among groups if necessary. Compare backend-specific results separately; the independent calculations are not production GUI tests.

## IMG-01 — Spikes to calcium to fluorescence { #img-01 }

| Item | Teaching specification |
| --- | --- |
| Concept | Electrical event → calcium kernel → indicator/optical observation → sampled frame |
| Audience / prerequisites | Undergraduate; DAT-03 helpful |
| Logistics | 45 min; 1–3 students; 0–1 boards; GUI; optional Python; Lab 04 Parts A–B |
| Mode / stages | GUI simulation workflow; stages 6–11 |
| Spikeling relationship | 6 — GUI simulation workflow; 2 — Direct board + GUI; 7 — Conceptual analogy |

**Learning outcomes.** Distinguish the event input from voltage, calcium concentration and fluorescence; explain the finite rise and decay of an isolated calcium transient; measure the increment and peak latency in model time; predict temporal summation without inferring an increase in calcium entry per event.

**Preparation.** Use Tonic Spiking in CC with other neuronal drives isolated, zero noise, STP and release Off, drugs cleared. Enable only meaningful channels. Start with a quiet source and use the proposed Lab 04 effective values: calcium baseline 0.10 µM, jump 0.10 µM, rise 20 ms, decay 200 ms, calcium noise 0, Linear observation, frame rate 10 kHz (override off at the nominal 0.1 ms source step), laser and PMT 100%, scale 1, offset 0, fluorescence and shot-noise scales 0. Confirm baseline and actual settings, including defaults restored by disabled overrides. Keep the plot scales fixed or compare numerical measurements.

**45-minute sequence.** 5 min predict the signal transformations; 10 min establish and record a quiet baseline; 15 min obtain an isolated driving event and a pair; 10 min measure and compare with the kernel; 5 min explain limitations. For acquisition, use the Lab 04 Part B pulse pilot (10 ms, initial +17% command, adjust to obtain one observed calcium event, 500 ms neutral pre-stimulus and at least 8,000 ms neutral recovery). In the emulator use the direct current route; on compatible hardware use the verified Stimulus Output → Current-In loopback, power off before wiring and allow neutral-reference acquisition. A percentage is not a calibrated current or a guarantee of one event. Require no other events within 1,000 ms before or after an isolated event and a settled baseline; extend recovery as required. For paired trials target 20 or 100 ms actual event separation (500 ms optional), requiring exactly two recorded events and no others during the measurement horizon. Do not assign nominal gaps to actual event times. Aim for three eligible repeats per chosen condition across groups; record all attempts and use a numerical comparison if the required pattern cannot be obtained.

**Measurement.** Calculate the last 100 ms pre-event mean calcium, maximum calcium over the next 1,000 ms (after the second event for the end of the paired horizon, including the first response), baseline-subtracted peak and latency from the first event; require complete finite support and a recovered baseline. Use the sample calcium (`Ca1 (uM)`) not optical rows. Compare raw fluorescence and resting-reference ΔF/F₀ only on independent frames. Record model-event times, actual separation and source/frame clock. Invalid windows have undefined measurements, not zero peaks. Include a quiet no-event reference. The linear readout is not a biochemical indicator response.

The noise-free kernel is

$$
K(t)=A e^{-t/\tau_d}(1-e^{-t/\tau_r}),\quad t\geq0.
$$

Two internal states receive the same increment at an event; their difference is initially zero. Calcium Jump $A$ is a kernel amplitude, not the instantaneous or peak calcium change. For an isolated event the continuous peak occurs at $t_p=\tau_r\ln(1+\tau_d/\tau_r)$. At the proposed parameters it is 47.958 ms with increment 0.071527 µM. Multiple event kernels add to the resting concentration in the deterministic noise-free case. The following independent reference evaluates the analytical kernel on a 0.1 ms grid; it does not exercise production transport, event selection or acquisition.

```python
from math import exp, log

CB, A, TR, TD = 0.10, 0.10, 20.0, 200.0
H = 0.1

def kernel(t):
    return A * exp(-t / TD) * (1 - exp(-t / TR)) if t >= 0 else 0.0

def calcium(t, events):
    return CB + sum(kernel(t - event) for event in events)

def peak(events):
    # Include the last event and a full 1000 ms response after it.
    times = (k * H for k in range(round((events[-1] + 1000) / H) + 1))
    return max(((calcium(t, events), t) for t in times), key=lambda p: p[0])

p0, t0 = peak([0])
assert abs(t0 - 48.0) < 1e-8
assert abs(p0 - 0.171527) < 1e-6
print('Continuous peak latency:', TR * log(1 + TD / TR))
for events, expected in [([0], 0.171527), ([0, 20], 0.241199),
                         ([0, 100], 0.220439), ([0, 500], 0.178011)]:
    p, t = peak(events)
    assert abs(p - expected) < 1e-6
    print(events, round(t, 1), round(p, 6), round((p-CB)/(p0-CB), 3))
```

**Student output.** A forward-model diagram, aligned Vm/event/calcium/frame traces with units and an isolated/pair measurement table (trial ID, event count/times, baseline, peak, increment, latency, eligibility, exclusions). Compare with the numerical reference recomputed at actual event times. Explain why a broader calcium or fluorescence trace does not imply a longer electrical spike. A matched kernel is evidence of model consistency, not a validation of an optical instrument.

**Sources / connections / priority.** Sources: \[P2; O3; T2 Ch.6; G6\]; Lab 04 Parts A–B and the imaging simulation reference. Natural follow-ons: IMG-02, IMG-03. Development priority: Core module.

## IMG-02 — Frame rate and temporal filtering { #img-02 }

| Item | Teaching specification |
| --- | --- |
| Concept | Separate source integration, calcium/indicator dynamics and sampling phase |
| Audience / prerequisites | Advanced undergraduate; IMG-01, EPH-04 |
| Logistics | 60 min; 1–3 students; 0–1 boards; GUI + Python; Lab 04 Part D |
| Mode / stages | GUI + Jupyter; stages 6–11 |
| Spikeling relationship | 6 — GUI simulation workflow; 5 — Recorded-dataset analysis; 8 — External computational comparison |

**Learning outcomes.** Convert kHz to model-time frame interval; quantify sampled peak loss and latency at matched calcium histories; distinguish finite indicator kinetics from frame sampling; explain why an unresolved pair of transients does not establish a missed electrical event.

**Preparation.** Reuse the IMG-01 isolated event and quiet linear/noise-free reference. Keep calcium parameters, optical gain, baseline, event definition and neuronal pacing fixed; vary only frame rate in the first comparison. Requested 10, 0.1, 0.02 and 0.01 kHz correspond to 10,000, 100, 20 and 10 Hz (0.1, 10, 50 and 100 ms intervals). Use supported effective values in the installed GUI; compare the actual source/frame timing. Frame rate is a model-time observation schedule, not wall-clock throughput, and does not change the source integration step. The simulator samples at source updates, not by integrating photons over an exposure interval.

**60-minute sequence.** 10 min predict the effect of rate and phase; 20 min acquire two rates (model-step reference and 20 or 10 Hz, distribute remaining settings across groups); 20 min compare recorded and calculated peaks and optionally vary kinetics; 10 min document timing and limitations. Aim for three eligible isolated trials per rate across groups. Use separate files and at least 1,000 ms quiet optical baseline with reported frame count, complete post-event 1,000 ms window, recovered source/indicator and no extra driving events. Inspect actual frame intervals and phase relative to the saved driving event. Do not shift recorded data to align peaks favourably. Where exact matching is impractical, calculate the linear prediction on each trace's recorded calcium and source-sample times rather than treating nominally identical stimuli as identical event histories.

**Measurement.** Compare calcium peak separately, then the maximum raw or resting-reference frame response and its source-sample latency; use the scheduled frame clock for cadence. Define relative peak loss $100(1-P_f/P_{ref})$ using positive baseline-subtracted peaks with matched noiseless history and units; if the reference peak is not resolved, report undefined. Low sampled peaks may be caused by phase, not altered calcium. For a paired extension, retain actual event separation and count distinguishable optical peaks using a declared prominence/separation recipe (see IMG-05); do not infer missed events simply from fewer peaks than flags. Compare the same numerical underlying trace at alternative sample phases, then optionally hold frame rate fixed and vary one calcium or indicator time constant in a separate experiment. In Linear observation the indicator saturation/kinetics are bypassed; use Hill for indicator kinetics and hold $K_d$, Hill coefficient, dynamic range and calcium fixed. See Lab 04 Part C and IMG-04 for the kinetics comparison.

**Independent numerical exercise.** Run after the IMG-01 cell. For the ideal linear, zero-offset reference $100(C-C_b)/C_b$, evaluate the peak in the inclusive 0–1,000 ms grid for every integer-source-tick phase within a frame period. The result is a sampling-phase range for this constructed waveform only, not a bound on real camera error.

```python
wave = [100 * (calcium(k * H, [0])-CB)/CB for k in range(10001)]
reference = max(wave)
assert abs(reference - 71.526659) < 1e-5
for hz, expected_loss in [(10000, 0.000), (100, 0.341),
                          (20, 7.553), (10, 22.901)]:
    stride = round(1000 / (hz * H))
    peaks = [max(wave[phase::stride]) for phase in range(stride)]
    loss = 100 * (1-min(peaks)/reference)
    assert abs(loss - expected_loss) < 0.002
    print(hz, round(peaks[0], 3), round(min(peaks), 3),
          round(max(peaks), 3), round(loss, 3))
```

| Frame rate (Hz) | Phase-zero peak (%) | Minimum over phases (%) | Maximum over phases (%) | Largest relative loss (%) |
| ---: | ---: | ---: | ---: | ---: |
| 10000 | 71.527 | 71.527 | 71.527 | 0.000 |
| 100 | 71.487 | 71.283 | 71.527 | 0.341 |
| 20 | 71.487 | 66.124 | 71.527 | 7.553 |
| 10 | 60.244 | 55.147 | 71.527 | 22.901 |

**Student output.** Overlaid matched traces and peak/latency versus rate and phase table; include source event count, peak calcium, actual frame interval, source-sample time, frame phase, observed peak, reference and exclusion reason. Distinguish measured frame loss from inferred missing events. A sampled peak may equal the ideal peak even at a low rate. An apparent difference in calcium itself calls for a source/event/settings check.

**Sources / connections / priority.** Sources: \[P2; O3; T2 Ch.6; G6\]; Lab 04 Parts C–D, imaging simulation and fluorescence analysis. Natural follow-on: IMG-05. Development priority: High-priority extension.

## IMG-03 — Baseline, ΔF/F, noise and bleaching { #img-03 }

| Item | Teaching specification |
| --- | --- |
| Concept | Background, optical noise, bleaching and normalisation affect observation, not neuronal drive |
| Audience / prerequisites | Advanced undergraduate; IMG-01, DAT-02 |
| Logistics | 60 min; 1–3 students; 0–1 boards; GUI simulation + analysis; Lab 04 Part E |
| Mode / stages | GUI simulation + analysis; stages 6–11 |
| Spikeling relationship | 6 — GUI simulation workflow; 5 — Recorded-dataset analysis |

**Learning outcomes.** Distinguish configured resting-reference and empirical ΔF/F₀; quantify independent-frame mean and sample SD; separate calcium noise from optical noise and gain; identify model bleaching and the assumptions of a correction without claiming physical calibration.

**Preparation.** Use a quiet source, linear observation, baseline 0.10 µM, default linear coefficients $\alpha=1,\beta=0$, calcium noise zero, 0.1 kHz (100 Hz) frames, fresh unbleached state, laser/PMT 100%, scale 1, offset zero. Verify effective parameters and calcium events. The mean is $\bar F=\max(0,O+GBC)$ with $G=LPQ$ (laser, PMT and fluorescence scale), offset $O$ and bleach factor $B$. Calcium noise changes concentration; optical observation noise does not feed back to calcium or the neuron. Negative noisy fluorescence is allowed; do not clip it. Optical noise uses a Gaussian approximation, not calibrated detector or Poisson photon statistics.

**60-minute sequence.** 10 min predict background and gain; 15 min record the quiet reference and one optical-noise intervention; 20 min compare empirical normalisation and a numerical bleaching case; 15 min interpret QC and exclusions. For a distributed acquisition matrix use Lab 04 E1: reference (floor and shot 0), observation noise (floor 0.005 a.u., shot scale 0.01), PMT intervention (150%, same floor/shot), background intervention (offset 1, reference PMT, same floor/shot). Each file has at least 5,000 ms settled event-free model time (about 500 independent frames at 100 Hz); aim for three repeats per condition across groups. Change one parameter relative to the appropriate reference, confirm calcium unchanged, and report actual supported settings. Compute raw sample mean and sample SD (undefined for fewer than two valid observations), valid frame count and exclusions. Do not count held source-row fluorescence as new observations or treat within-run frames as independent boards.

For this simulator, at fixed calcium and settings the optical noise standard deviation is

$$
\sigma=\sqrt{\sigma_f^2+q_s^2\bar F+[0.02\max(0,P-1)^2GB]^2}.
$$

In particular PMT above 100% can add noise even with the floor and shot controls zero. Compare to the expected mean/SD, not exact random sequences. For the bleaching extension use Lab 04 E2: a fresh 100% laser baseline then 200% for five model seconds, 50% for twenty, 100% for five, with separate fixed-setting recordings and no reset between segments. Log unrecorded intervals, setting transitions and timing interruptions; do not infer an absolute state trajectory from disconnected recordings. Shorten or substitute numerical examples if impractical at slow board speed. The simplified model recovers below 100%, holds at 100%, decays above 100%, with floor 0.05. Lowering laser also immediately changes gain; lower raw fluorescence is not proof of more bleaching. For quiet calcium and nonzero gain use $(F-O)/(F_0-O)$ within each fixed-setting segment as an estimate of $B$; never fit across transitions, interruptions or the lower clamp.

**Normalisation.** Simulation displays $100(F-F_0)/(F_0-O)$, where $F_0$ is expected noise-free unbleached resting fluorescence. In Imaging Data Analysis, load the complete schema-2 triplet, inspect raw independent frames and choose background subtraction, optional bleach correction, optional within-segment smoothing, then empirical baseline. Use a valid quiet fixed interval for the first comparison and no smoothing or bleach correction. Select metadata offset only when available/valid or a justified manual offset. After background subtraction use a positive empirical baseline of the corrected signal; report the definition, interval, settings and frame count. Compare the same raw frames under different baseline choices (percentile or rolling as a separate sensitivity exercise). Changes of percentage response are percentage-point differences. A nonpositive denominator is unavailable, not zero. Do not normalise an already normalised signal as raw F. The rolling bleach-envelope correction is not a reconstruction of actual bleaching state; an active period can bias the envelope and baseline. Preserve raw frames and reapply processing after settings changes before export.

**Independent numerical checks.** The following standard-library exercise evaluates the noise model and ideal fixed-setting bleach evolution; no random draw or production processing is tested.

```python
from math import sqrt, exp

def optical(pmt, offset, floor, shot):
    mean = offset + pmt * 0.1
    sd = sqrt(floor**2 + shot**2 * mean +
              (0.02 * max(0, pmt-1)**2 * pmt)**2)
    return mean, sd

for args, expected in [((1, 0, 0, 0), 0),
                       ((1, 0, .005, .01), .005916),
                       ((1.5, 0, .005, .01), .009811),
                       ((1, 1, .005, .01), .011619)]:
    m, s = optical(*args)
    assert abs(s - expected) < 1e-6
    print('mean, SD', round(m, 6), round(s, 6))

b1 = max(.05, exp(-.20 * (2-1) * 5))
b2 = 1 - (1-b1)*exp(-.05*(1-.5)*20)
assert abs(b1-.367879) < 1e-6 and abs(b2-.616600) < 1e-6
print('Bleach states:', b1, b2, b2)

def model_dff(f, f0, offset):
    return 100*(f-f0)/(f0-offset) if f0 > offset else None

assert abs(model_dff(1.15, 1.10, 1)-50) < 1e-8
assert model_dff(0, 1, 1) is None
print('Uncorrected denominator:', 100*(1.15-1.10)/1.10)
```

A raw increase from 1.10 to 1.15 a.u. with offset 1 gives 50% relative to the corrected reference, not 4.55%. The ideal quiet end bleach factors are 0.367879, 0.616600 and 0.616600; the model-reference responses are −63.212%, −38.340%, −38.340%. An empirical baseline chosen after bleaching can conceal that decline. These are teaching predictions, not acquired observations or evidence of reversible biological photobleaching.

**Student output.** Raw and normalised frame plots, optical noise mean/SD table, baseline definition and correction log (effective parameters, frame count, raw/corrected baseline, response, calcium unchanged?, interruption, eligibility). Explain a discrepancy using observed settings and timing rather than attributing it automatically to calcium. Preserve raw triplet and derived exports independently.

**Sources / connections / priority.** Sources: \[P2; O3; T2 Ch.6; G6\]; Lab 04 Part E and fluorescence analysis. Natural follow-ons: IMG-04, IMG-05. Development priority: High-priority extension.

### Proposed pilot checks for IMG-01–03

All are NOT TESTED for production acquisition and classroom use; the embedded numerical assertions check only the independent examples. Record evidence and deviations in [Experimental acceptance](../experimental-acceptance.md).

| ID | Evidence required |
| --- | --- |
| IMG-P01 | Correct source, CC, event provenance and verified effective parameters; quiet isolated baseline |
| IMG-P02 | Complete schema-2 triplet; distinct sample and frame clocks and timing warnings reviewed |
| IMG-P03 | Isolated/pair event eligibility, calcium peaks and latencies recomputed from actual event histories |
| IMG-P04 | Matched frame-rate and phase comparison, no held-row pseudoreplication; kinetics varied separately |
| IMG-P05 | Optical noise, background and gain controls, valid frame counts and unchanged calcium checked |
| IMG-P06 | Positive denominator and explicit empirical/model-reference distinction; bleaching history or uncertainty documented |
| IMG-P07 | Raw and derived files preserved, attempted/eligible counts retained, settings neutralised and source stopped safely; independent instructor pilot |

## IMG-04 — Indicator kinetics, affinity and saturation { #img-04 }

| Item | Teaching specification |
| --- | --- |
| Concept | Equilibrium occupancy, effective indicator kinetics and optical dynamic range are distinct |
| Audience / prerequisites | Master's; IMG-02, IMG-03 |
| Logistics | 60 min; 1–3 students; 0–1 boards; Imaging Simulation and Python/Jupyter; Lab 04 Part C |
| Mode / stages | GUI simulation; stages 6–11 |
| Spikeling relationship | 6 — GUI simulation workflow; 8 — External computational comparison |

**Learning outcomes.** Derive Hill occupancy and explain its dependence on affinity and cooperativity. Compare two full presets and a single-parameter override at matched calcium histories. Quantify peak, latency and residual fluorescence, distinguish equilibrium saturation from kinetic filtering, and explain why the supplied parameters are not a calibration of a physical indicator.

### Preparation and protocol

**60-minute allocation (proposed).** 10 min predict affinity and kinetic effects; 20 min acquire or inspect matched isolated-event trials; 15 min compare peak, latency and residual; 10 min calculate static Hill curves and contrast the decay-only condition; 5 min record exclusions and limitations. Complete station setup and longer recovery pilots beforehand. Distribute conditions across groups; use the numerical arm if acquisition cannot be completed.

Follow the shared preparation and [Lab 04, Parts A–C](../lab-handouts/lab-04-imaging.md). Use CC, a quiet Tonic Spiking source, isolated direct-current stimulation, other inputs and drugs off, and verify saved calcium-driving events. Keep calcium baseline 0.10 µM, jump 0.10 µM, rise/decay 20/200 ms, calcium and optical noise zero, laser and PMT 100%, scale 1, offset 0. Select Equilibrium (Hill), one frame per source step (10 kHz nominal). Record the actual cadence and effective parameters; the high rate is a numerical teaching reference, not a typical camera specification. Use a fresh resting observation state before each condition, and at least 8,000 ms recovery between isolated-event trials, extended until calcium and indicator settle.

| Condition | $K_d$ (µM) | $n$ | Rise (ms) | Decay (ms) | $D$ |
| --- | ---: | ---: | ---: | ---: | ---: |
| GCaMP6s | 0.144 | 3 | 125 | 580 | 60 |
| GCaMP6f | 0.375 | 3 | 60 | 140 | 50 |
| GCaMP6s, decay-only override | 0.144 | 3 | 125 | 140 | 60 |

The GECI selector applies a preset; check manual overrides separately. These values are the simulator's library assumptions, not an independently validated comparison of actual sensors. Do not equate $D=(F_{sat}-F_{apo})/F_{apo}$ with observed resting-reference percentage or assign the full preset difference to decay alone.

1. Predict the effects of lower affinity constant and faster decay before observing data. Acquire three eligible isolated-event trials per condition across groups, using the pilot pulse from IMG-01 (10 ms, initial +17% command, adjust to one observed driving event). Record all attempts and exclusions. Manual current changes are not precision timing commands.
2. Compare the source-sample calcium trace and event history, with a quiet pre-event baseline and no extra events in the measurement window. Use independent frames, their source-sample times and a common event-relative 0–1,000 ms interval for peak and latency; verify coverage through 1,000 ms. Require settled pre-event calcium and indicator; use a declared numerical tolerance for matched calcium histories. At coarse cadence report the actual sample used for the 1,000 ms residual and its timing error; if unsupported, mark undefined. Keep the same normalisation convention, gain and frame rate.
3. Compare unmodified GCaMP6s with the decay-only override to isolate the effect of this time constant. Restore the preset after the comparison. If a target value cannot be entered in the local build, report the actual value and recompute rather than imply an exact match.
4. As a separate saturation activity, calculate the static Hill curve over 0–2 µM; mark resting calcium, $K_d$ and high occupancy. Compare $K_d=0.144$ and 0.375 µM at fixed $n=3$. Then vary $n$ alone at fixed $K_d$. Optionally use isolated-event calcium-jump overrides (pilot 0.05, 0.10, 0.20 µM), at fixed indicator settings and exactly one event, with full recovery. Plot fluorescence peak versus measured calcium peak. This changes calcium drive, not indicator affinity. Dynamic peak points need not follow the equilibrium curve. If acquisition is incomplete, report the numerical arm separately.

### Model and executable numerical reference

For positive $K_d$ and $n$, $S_\infty=C^n/(C^n+K_d^n)$, so $S_\infty(K_d)=1/2$. For the Hill observation, state $S$ relaxes exponentially toward the target with the rise constant when the target exceeds the state, and the decay constant otherwise. With zero offset, unit gain, no bleaching/noise and resting occupancy $S_b$, the model resting-reference fluorescence is $100D(S-S_b)/(1+DS_b)$. This is distinct from an empirical baseline and from an instantaneous Hill curve.

The following independent standard-library exercise reuses the noise-free calcium kernel of IMG-01. It starts fully rested, computes one event on a 0.1 ms grid, and uses the directional indicator filter. It is not a production solver test.

```python
from math import exp, isclose


def hill(calcium, kd, n):
    return calcium**n / (calcium**n + kd**n)


def indicator_reference(kd, n, rise, decay, dynamic_range):
    dt = 0.1
    baseline = hill(0.1, kd, n)
    state = baseline
    trace = []
    for i in range(10001):
        t = i * dt
        calcium = 0.1 + 0.1 * exp(-t / 200) * (1 - exp(-t / 20))
        target = hill(calcium, kd, n)
        tau = rise if target > state else decay
        state += (1 - exp(-dt / tau)) * (target - state)
        trace.append(100 * dynamic_range * (state - baseline)
                     / (1 + dynamic_range * baseline))
    peak = max(range(len(trace)), key=trace.__getitem__)
    return trace[peak], peak * dt, trace[-1]


for kd in (0.144, 0.375):
    assert isclose(hill(kd, kd, 3), 0.5)
    print(kd, [round(hill(c, kd, 3), 4) for c in (0.1, 0.2, 1, 2)])
for settings in ((0.144, 3, 125, 580, 60),
                 (0.375, 3, 60, 140, 50),
                 (0.144, 3, 125, 140, 60)):
    print(tuple(round(x, 3) for x in indicator_reference(*settings)))
```

| Condition | Peak ΔF/F₀ (%) | Peak latency (ms) | Residual at 1,000 ms (%) |
| --- | ---: | ---: | ---: |
| GCaMP6s | 84.699 | 184.5 | 30.998 |
| GCaMP6f | 125.502 | 115.6 | 3.117 |
| GCaMP6s, decay 140 ms | 84.699 | 184.5 | 4.192 |

These are the independent Lab 04 reference values, not recorded GUI results. In this example the isolated peak is unchanged by the decay-only intervention, whereas the tail changes substantially. That result is conditional on the single event and resting history; overlapping responses may also change peak size. At high calcium occupancy approaches one; even a large calcium increment may produce little extra fluorescence near saturation. The direction-dependent time constants are effective model parameters, not directly the observed rise/decay times of a response. The Linear observation bypasses saturation in the readout; the Logistic option has its own fixed target curve rather than the Hill affinity/cooperativity settings.

### Student output and acceptance

| Backend / trial | Effective indicator parameters and override | Event history / Ca peak | Frame cadence | Peak ΔF/F₀ / latency | Residual at 1,000 ms | Exclusion / deviation |
| --- | --- | --- | --- | --- | --- | --- |
| | | | | | | |

Save triplets, settings, matched calcium and fluorescence traces on common scales, occupancy curves, comparison matrix and declared timing and matching tolerances. Report each eligible trial and attempted counts; use sample SD only with two or more defined values. The standard 60-minute arm uses the three preset conditions and a numerical occupancy curve; extended saturation acquisition can be distributed or deferred. Apply Lab 04 IMG-P04–07 and P08–09 as appropriate, with instructor pilot pending. Compare the actual observations with the numerical reference, rather than require an expected ranking.

**Sources / connections / priority.** Sources: \[P2; O3; T2 Ch.6; G6\]; [indicator library and forward model](../../user-guide/fluorescence-imaging-sim.md), [Lab 04](../lab-handouts/lab-04-imaging.md). Natural follow-on: IMG-05. Development priority: Advanced specialised module. Boundary: model affinity and kinetics do not establish physical indicator performance or a universal optimal GECI.

## IMG-05 — ROI, neuropil and spike inference against ground truth { #img-05 }

| Item | Teaching specification |
| --- | --- |
| Concept | Optical mixing, sampling and nonlinear observation make event recovery an inverse problem |
| Audience / prerequisites | Master's/doctoral methods; IMG-03, DAT-03, STA-02; IMG-04 helpful |
| Logistics | 60 min; 1–3 students; saved schema-2 acquisitions prepared by instructor; GUI and Python/Jupyter; 0–1 boards optional for acquisition beforehand |
| Mode / stages | Prepared-dataset/Jupyter with GUI inference; stages 6–11 |
| Spikeling relationship | 5 — Recorded-dataset analysis; 6 — GUI simulation workflow; 8 — External computational comparison |

**Learning outcomes.** Explain spatial ROI extraction and neuropil contamination as distinct from the simulator's three one-pixel observations. Demonstrate a simple external mixing correction and its sensitivity to an assumed coefficient. Fit optical-only event models, freeze settings before revealing evaluation references, calculate agreement and timing errors on observable intervals, and distinguish reconstruction quality from reference-event recovery.

### A — External ROI/neuropil arithmetic (15 min)

The GUI does not create movies, perform spatial segmentation, motion correction or measure neuropil. Its three channels are not a cell ROI plus neuropil ROIs. Use an artificial external pair of traces, or instructor-supplied spatially derived traces with documented provenance, instead of treating auxiliary fluorescence as a neuropil measurement. In the simple linear additive illustration, $F_{ROI}=F_{cell}+\alpha F_{neu}$ and $F_{corr}=F_{ROI}-\widehat\alpha F_{neu}$. This assumes aligned observations, a stable coefficient and compatible units. The illustrative coefficient is not a universal biological correction. Subtract background/mixing on raw fluorescence before computing an empirical baseline; do not subtract independently normalised percentages as though they were raw intensity.

| Frame | Constructed cell signal | Neuropil | Mixed ROI ($\alpha=0.5$) |
| --- | ---: | ---: | ---: |
| Quiet | 100 | 40 | 120 |
| Neuropil-only transient | 100 | 80 | 140 |
| Cell transient | 120 | 40 | 140 |

All values are artificial a.u. Use the quiet frame as the baseline only for this arithmetic example. Correct with coefficients 0, 0.5 and 0.8; compare apparent ΔF/F₀ at the two active frames. Over-subtraction can produce a negative response even with no true cell change; invalid denominators are undefined. Real-data baseline estimation, coefficient estimation and motion assessment require separate evidence and more than a single quiet frame. Do not use the constructed hidden cell values to tune an evaluation recipe and claim independent validation.

### B — Optical inference using saved recordings (30 min)

Before class, follow [Lab 04, Parts F–H](../lab-handouts/lab-04-imaging.md) and the [Inference reference](../../data-analysis/fluorescence-analysis.md#spike-inference-and-deconvolution). Prepare distinct calibration and evaluation recordings with known source provenance: GCaMP6s Hill, quiet baseline, isolated events and pairs near 20, 100, 500 ms observed separation, 100 Hz and 20 Hz model-time frame rates, matched effective parameters and verified recovery. Aim for at least five eligible trials per evaluated condition across groups; record actual separation, not the commanded pulse gap. Use the emulator or compatible board according to shared rules. There is no instructor-validated dataset supplied yet. If files are unavailable, use the numerical arm below and mark the GUI pilot untested; do not invent acquisition results.

1. Load a complete schema-2 triplet into Imaging Data Analysis; use independent frames, verify optical coverage and select main channel. Do not reveal evaluation reference flags, Vm or calcium while choosing inference settings. Use recorded ΔF/F₀ initially, or explicitly apply and record a fixed empirical processing recipe from IMG-03. Optical fitting does not access the event reference. The instructor retains evaluation references until the recipe is frozen; avoid inspecting the raw event column in those files during blind analysis.
2. On calibration data compare AR(1) and AR(2)-like kernels. Initial settings: decay 300 ms, rise 50 ms (AR(2)-like only), baseline percentile 20, sparsity 0.5, innovation threshold 0.8 percentage points, minimum event separation 70 ms, analysis interval 20 ms, 180 iterations. Use the calibration reference only to choose a declared recipe, then freeze before evaluation. A secondary sensitivity arm may use 20 ms separation and 10 ms analysis interval at 100 Hz, chosen before inspecting evaluation results. Keep full recording groups separate as in DAT-08. Do not select settings by held-out agreement.
3. The fit minimises $\frac12\|As-y\|_2^2+\lambda\sum_i s_i$ over nonnegative innovations. The AR(1) kernel decays exponentially; the AR(2)-like kernel is a peak-normalised difference of exponentials, with rise shorter than decay. Actual frames are selected, not interpolated to a finer grid. Gaps and missing samples split the fit; segments with fewer than three frames remain unfitted. The solver is a linear additive approximation to a nonlinear indicator. Innovation magnitudes are percentage points, not spike counts. A 70 ms candidate separation cannot resolve two candidates 20 ms apart in the same segment; 20 Hz observations still occur only every nominal 50 ms. Candidate threshold and separation select reported events without refitting the reconstruction.
4. Save pre-reveal event, reconstruction and metadata exports under a new basename. Record frame counts and selected analysis settings, RMSE (percentage points), $R^2$ where defined and residual structure; high reconstruction quality does not prove correct event timing. Inspect edge effects and missed coverage. Do not treat zero innovation on an unselected frame as proof of silence.
5. Reveal the saved calcium-driving reference, whose provenance may be source flags or board Vm crossings rather than mathematical resets. Use the declared 100 ms matching tolerance and secondary 20/50 ms comparisons (same tolerance for all conditions). Report observable references, excluded references, matches, unmatched inferences and missed observable references. The validator uses greedy nearest-error one-to-one pairing, not optimal maximum-cardinality matching. It may pair across a gap; review and flag such matches and retain the original GUI output separately from any stricter segment-constrained reanalysis. Reference observability means optical fit coverage, not guaranteed resolvability. Report signed inferred-minus-reference timing error and median absolute error among matches. Use the actual frame and reference clock definitions; do not claim sub-frame precision.

### C — Independent numerical example and agreement (15 min)

This standard-library example combines the mixing illustration, an idealised AR(1) inversion at exactly observed times and a greedy matching check. The AR(1) inversion is a noise-free arithmetic demonstration, not the production sparse solver or a method validated on nonlinear GECI signals. A frame containing multiple unresolved events may be represented by one innovation. Use fixed known decay and initial zero state; in noisy observations direct subtraction amplifies errors and may produce negative values. The matching exercise assumes all listed references and estimates are observable on a single valid segment; the GUI additionally determines observability and reports exclusions.

```python
from math import exp, isclose
from statistics import median

roi, neu = (120, 140, 140), (40, 80, 40)
for alpha in (0, 0.5, 0.8):
    corrected = [r - alpha * n for r, n in zip(roi, neu)]
    assert corrected[0] > 0
    print(alpha, [round(100 * (f - corrected[0]) / corrected[0], 3)
                  for f in corrected[1:]])

# Noise-free linear optical kernel with known event amplitudes (pp).
# Two events at one observed frame collapse into a single innovation.
step, tau = 50, 300
q = exp(-step / tau)
latent = [0, 2, 0, 4, 0, 0]  # 4 pp may be two simultaneous 2 pp inputs
observed = []
z = 0
for s in latent:
    z = q * z + s
    observed.append(z)
innovations = [observed[0]] + [b - q * a for a, b in zip(observed, observed[1:])]
assert all(isclose(a, b, abs_tol=1e-12) for a, b in zip(latent, innovations))


def greedy_match(estimates, references, tolerance):
    candidates = sorted((abs(e - r), i, j)
                        for i, e in enumerate(estimates)
                        for j, r in enumerate(references)
                        if abs(e - r) <= tolerance)
    used_e, used_r, errors = set(), set(), []
    for _, i, j in candidates:
        if i not in used_e and j not in used_r:
            used_e.add(i)
            used_r.add(j)
            errors.append(estimates[i] - references[j])
    tp = len(errors)
    fp, fn = len(estimates) - tp, len(references) - tp
    p = tp / (tp + fp) if tp + fp else None
    r = tp / (tp + fn) if tp + fn else None
    f1 = None if p is None or r is None else (2*p*r/(p+r) if p+r else 0)
    return tp, fp, fn, p, r, f1, (median(errors) if errors else None), (
        median(map(abs, errors)) if errors else None)


result = greedy_match([110, 285, 900], [100, 300, 500, 700], 20)
print(result)
assert result[:3] == (2, 1, 2) and isclose(result[5], 4/7)
assert result[6:] == (-2.5, 12.5)
assert greedy_match([0, 4], [3, 7], 4)[:3] == (1, 1, 1)
assert greedy_match([], [100], 20)[3:6] == (None, 0, None)
```

| Mixing coefficient | Neuropil-only ΔF/F₀ (%) | Cell transient ΔF/F₀ (%) |
| ---: | ---: | ---: |
| 0 | 16.667 | 16.667 |
| 0.5 | 0 | 20.000 |
| 0.8 | −13.636 | 22.727 |

For the 20 ms matching example, TP=2, FP=1, FN=2, precision=2/3, recall=1/2, F1=4/7, median signed error −2.5 ms and median absolute error 12.5 ms. A greedy assignment can miss possible matches (the 0/4 versus 3/7 ms example). A missing or unobservable reference is not a false negative; no estimates with observable references gives zero recall but undefined precision and F1. Do not widen tolerance post hoc. Distinguish event recovery from optical reconstruction; the AR(1) demonstration does not recover the multiplicity of the 4 pp input. For uncertainty across evaluation recordings, resample independent recording groups where justified, not individual optical frames (STA-01/02).

### Student output and acceptance

| Evaluation file / group | Frozen recipe / frame rate | Observable / excluded references | TP / FP / FN | Precision / recall / F1 | Signed / absolute median error | RMSE / R² | Caveats |
| --- | --- | --- | --- | --- | --- | --- | --- |
| | | | | | | | |

Save the mixing calculation, raw triplets and separate pre-/post-reveal exports, calibration/evaluation group IDs, processing settings, timing and coverage review, matched-event table and limitations. The event export also contains missed-reference rows; do not count every row as an inferred event. Use separate output basenames and preserve original hashes. The standard session assumes recordings prepared in advance; distributed acquisition and optional spatial-data work are extensions. Apply Lab 04 IMG-P14–20. Existing regression suite `python -m pytest -q tests/test_imaging_data_analysis_inference.py` (from the GUI source directory) should be run separately; the independent example is not that suite. No acquisition, production solver or classroom acceptance is claimed here.

**Sources / connections / priority.** Sources: \[P2; O3; T2 Ch.6; G6\]; [Fluorescence analysis](../../data-analysis/fluorescence-analysis.md), [Lab 04](../lab-handouts/lab-04-imaging.md). Natural follow-ons: EPI-01, EXT-05. Development priority: Advanced specialised module. Boundary: synthetic optical signals and simulation-driving reference events do not establish biological spike inference accuracy or validate ROI extraction.

## Imaging family pilot acceptance

The shared criteria below supplement the existing Lab 04 IMG-P01–20 and [experimental acceptance register](../experimental-acceptance.md); all remain NOT TESTED for classroom or production acquisition until evidence is attached.

| ID | Check | Evidence |
| --- | --- | --- |
| IMG-C01 | Correct source/event provenance and isolated CC protocol | Settings, event counts, source-sample traces |
| IMG-C02 | Complete schema-2 recording and independent frame timing | Triplet, hashes, cadence and interruptions |
| IMG-C03 | Matched event histories and controlled single-parameter comparisons | Calcium traces, effective parameter log and optical metrics |
| IMG-C04 | Correct model/empirical baseline, noise and gain interpretation | Raw and derived traces, exclusions and baseline recipe |
| IMG-C05 | Spatial mixing illustration kept distinct from one-pixel simulator | External input provenance, correction coefficient and sensitivity |
| IMG-C06 | Optical-only inference frozen before evaluation reference reveal | Calibration/evaluation IDs, separate exports and settings |
| IMG-C07 | Observable reference counts, one-to-one matching and timing errors correctly reported | Agreement table, gap review, undefined metrics and independent-unit caveats |
