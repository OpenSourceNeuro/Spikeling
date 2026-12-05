# **Stimulus recipes**

This page is a practical cookbook of stimulus patterns you can run with Spikeling. Each recipe states:

- **what to select in the GUI**
- **what to set**
- **what it teaches**
- **what to look for in Vm and spikes**

Spikeling supports two main stimulus pathways:

- **Current stimulus**: route an electrical stimulus to Current-In on hardware, or enable the emulator Current route; verify the delivered CC drive
- **Light stimulus**: drive an LED (stimulus output → LED cable) and stimulate the photodiode pathway

For background on stimulus modes, see: [Concepts → Stimulus protocols](../user-guide/concepts.md#stimulus-protocols-what-is-built-in-vs-what-the-gui-adds).

---

## **Before you start (recommended setup)**

Use the common [experimental protocol standards](index.md), and record the stimulus CSV, neuron preset, effective settings, board revision, firmware and GUI versions with the recording. The recipes below are proposed pilots, not validated parameter sets.

- Use **current clamp** for these recipes, with Tonic Spiking as the initial reference preset. Hold the preset, speed and Patch bias fixed. Enable the Patch and Noise overrides at zero for hardware when appropriate; turning off an override can restore a nonzero physical knob. Set unrelated photoreceptor and synaptic gains to zero, disable STP and probabilistic release, clear virtual drugs and disconnect unrelated inputs.
- Hardware electrical route: with power disconnected, patch **Stimulus Output → Current-In** using a compatible TRS cable. Power up with neutral stimulus and wait for Current-In neutral-reference acquisition/arming. Do not connect outputs to each other. In the emulator enable only the main-neuron Current stimulus route; disable light and auxiliary routes. For optical experiments use the appropriate LED/photodiode arrangement instead.
- Show and save Vm, Stimulus, Total current and available command/event/schedule columns. Verify a neutral baseline and a small signed test step before increasing the stimulus. Stimulus (%) is the generator request/observation, not a calibrated injected current. The analogue route includes quantisation, dead zones, conditioning and potentially transport delay. The optical route is positive-only at the output and is not equivalent to signed current injection.
- The custom playback grid is 0.1 model ms (10,000 rows/s of model time); the generator permits 1–6,000,000 samples per cycle and integer stimulus percentages from −100 to +100. This is not a guarantee of real-time USB throughput. Use the actual recording's model-time support, not the recording button's wall-clock duration.
- `Stim` and `Trigger` are the ordinary custom stimulus file columns. Trigger is one on the first row and zero on subsequent rows of a generated cycle; it is not a pulse-onset channel. Intensity steps additionally provide `Step onset` and `Step duration (samples)`. Keep the schedule and verify the delivered waveform before relying on nominal event windows. Dedicated voltage-step files use a separate voltage-command schema and are not ordinary CC percentages.

See [Controls and I/O](../user-guide/controls-and-io.md), [Recording and export](../user-guide/recording-and-export.md) and [Step measurements](../data-analysis/step-measurements.md). A valid silent trial has zero spikes; an incomplete or ambiguous trial is excluded and counted separately. Stop if unexpected saturation, clipping or loss of delivery occurs, restore neutral and verify recovery.

!!! tip "Teaching rhythm"
    Predict, acquire a baseline, change one setting, verify the input, quantify the response, and explain deviations from the prediction.

---

## **Recipe 1 — Single step (classic current clamp protocol)**

**Use:** threshold finding, adaptation, latency. **Generator:** Intensity steps, one step. **Route:** Current (CC).

Start with 500 ms at 0%, one +20% step lasting 500 ms, then 500 ms at 0%; use three complete repeats. Adjust level after a pilot and document the actual delivered response. For adaptation use the longer window in [Adaptation and firing patterns](adaptation-and-firing-patterns.md). For paired pulses use two equal levels (increment zero) and set the gap explicitly; the gap is offset-to-onset, not onset-to-onset.

| Field | Pilot value |
| --- | ---: |
| Step count | 1 |
| First step (%) | +20 |
| Increment (percentage points) | 0 |
| Step duration (ms) | 500 |
| Pre / post (ms) | 500 / 500 |
| Pre / post level (%) | 0 / 0 |

The cycle has 15,000 samples. The step begins at sample 5000 (zero-based), and occupies [5000,10000). Verify the plateau and onset on the recorded input. For analysis count spikes in the half-open active interval; exclude gaps and incomplete baselines, and report conditional first-spike latency only when the onset and response are resolved. See [Excitability and threshold](excitability-and-threshold.md).

---

## **Recipe 2 — Step family (build an F–I curve)**

**Use:** excitability quantification. **Generator:** Intensity steps. **Route:** Current (CC).

| Field | Pilot value |
| --- | ---: |
| Pre-stimulus duration / level | 500 ms / 0% |
| Number of steps | 9 |
| First level / increment | +14% / +2 percentage points |
| Step duration | 500 ms |
| Inter-step duration / level | 500 ms / 0% |
| Post-stimulus duration / level | 500 ms / 0% |

The levels are 14,16,…,30%. For a step family with count $m$, duration $T$, gap $G$, pre $P$ and post $Q$, the cycle duration is $P+mT+(m-1)G+Q$. There is no extra inter-step gap after the final step. Here it is 9500 ms (95,000 rows), with onsets 500,1500,…,8500 ms. The CSV's step marker and duration describe the requested schedule; verify the received trace and use only eligible sweeps. Repeat three cycles, then compare a reversed-order family if history effects are relevant. Refine the range to include valid silent and suprathreshold responses, avoiding saturation.

Use the Step Summary analysis and the [F–I practical](../teaching-hub/lab-handouts/lab-02-f-i-curves.md). A response against stimulus percentage is a stimulus–response curve, not an independently calibrated F–I curve. Use a valid stable model-current command axis when available. Rate is count divided by active model-time duration in seconds, including valid silent trials. Report trial counts, response fraction and mean rate separately.

---

## **Recipe 3 — Pulse train (frequency vs strength)**

**Use:** frequency following, temporal integration and recruitment. The GUI has a built-in square stimulus and a custom CSV playback route; the Stimulus Generator does not provide a dedicated rectangular frequency-step builder in the audited version.

For the controlled custom protocol, use +20% pulses of **fixed 10 ms width**, baseline 0%, four 1000 ms blocks at 5, 10, 20 and 50 Hz, bracketed by 500 ms neutral pre/post intervals. Every block begins with a pulse; each period is an integer number of model ticks. Repeat three cycles; also acquire individual frequency blocks with matched rest or reverse the block order to examine history effects. At 50 Hz the pulse width equals half the period; at other frequencies the duty fraction differs. If varying frequency at fixed duty instead, change width with period and explicitly report the alternative design. Equal peak amplitude does not imply equal mean drive.

| Frequency (Hz) | Period (ms) | Off duration (ms) | Pulses per block | Duty (%) | Mean command (%) |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 5 | 200 | 190 | 5 | 5 | 1 |
| 10 | 100 | 90 | 10 | 10 | 2 |
| 20 | 50 | 40 | 20 | 20 | 4 |
| 50 | 20 | 10 | 50 | 50 | 10 |

The cycle is 5000 ms, 50,000 rows, 85 pulses. Do not expect identical plateau amplitude or edge timing on the conditioned electrical route. Use observed onset evidence, not the loop Trigger, and measure pulse response fraction and first-spike latency in declared nonoverlapping windows (e.g. first 10 ms per pulse, verified onsets). Count later spikes separately. Also report full-block firing rate, number of pulses, invalid trials and input mean. A higher pulse-response fraction is not necessarily a higher block firing rate. Compare the same pulse width and analysis rule across conditions. A block transition can alter recovery; report history or analyse separate rested blocks.

### Generate frequency steps and ramps as ordinary CSV files

Run this self-contained Python example from a writable directory (Python standard library only). It creates a new directory, refuses to overwrite an existing directory, and writes one complete cycle per file. Use the GUI's custom stimulus file selection and playback controls; do not load these files as recorded neuronal data. See [Neuron Interface](../user-guide/neuron-interface.md) and [Emulator mode](../user-guide/emulator-mode.md).

```python
import csv
from pathlib import Path

out = Path("d7g1-stimuli")
out.mkdir(exist_ok=False)


def save(name, samples):
    assert 1 <= len(samples) <= 6_000_000
    assert all(isinstance(v, int) and -100 <= v <= 100 for v in samples)
    with (out / name).open("x", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["Stim", "Trigger"])
        writer.writerows((v, int(i == 0)) for i, v in enumerate(samples))


# 0.1 ms per row. Fixed 10 ms width; four 1000 ms blocks.
train = [0] * 5000
for hz in (5, 10, 20, 50):
    period = 10000 // hz
    assert 10000 % hz == 0 and period >= 100
    train += ([20] * 100 + [0] * (period - 100)) * hz
train += [0] * 5000
save("frequency-steps.csv", train)

# 0 to +30% ramp, 100 ms hold, then neutral recovery.
# Ramp rows exclude the endpoint; the hold begins at exactly +30%.
for duration_ms in (200, 500, 1000):
    n = 10 * duration_ms
    ramp = [round(30 * k / n) for k in range(n)]
    save(f"ramp-{duration_ms}ms.csv",
         [0] * 5000 + ramp + [30] * 1000 + [0] * 5000)
```

Keep these files with the acquisition and note the tested level and block order. The sample counts define requested model time, not measured current. Additional timing metadata is not assumed for these ordinary two-column files; use the known saved protocol, loop markers and verified stimulus trace when reviewing events. Do not add pulse-onset metadata with an invented schema.

---

## **Recipe 4 — Sine wave (subthreshold resonance)**

**Use:** amplitude and phase response, membrane filtering. **Generator:** Sine wave. **Route:** Current (CC). This complements [Adaptation and firing patterns](adaptation-and-firing-patterns.md).

A small sine centred at zero may lie entirely inside the output or Current-In dead zone. There is a second, history-dependent constraint: the audited V3 firmware and desktop emulator update the held custom command only when the integer command differs from it by **more than two percentage points**. A ±1 or ±2 percentage-point oscillation about an already settled midpoint can therefore be entirely suppressed even when that midpoint is above the Current-In dead zone. The subsequent first-order smoothing and integer rounding also distort the delivered waveform.

For the following pilot, first establish neutral arming, then establish a positive command plateau with a compensating fixed negative Patch bias. In the audited emulator, a settled +20% command maps to approximately +13.6 a.u.; the proposed +17% to +23% command range maps to about +7.5 to +19.8 a.u. before adding Patch. Start with a cautious compensating bias (e.g. −20 a.u. if supported), adjusting gradually while inspecting actual total current and Vm. This is not a hardware calibration. Do not assume a particular bias will keep either preset subthreshold; check for excessive hyperpolarisation, clipping, spiking and stable baseline. Pilot the smallest excursion that gives a measurable delivered modulation, initially 3 percentage points, then freeze the effective bias/amplitude within the sweep. If no usable subthreshold modulation can be delivered, report the limitation and use the offline reference in the intrinsic dynamics practical instead. Do not bypass the dead zone or force the gain measurement.

| Field | Pilot value |
| --- | --- |
| Presets | Tonic Spiking; Resonator, separately |
| Pre-stimulus | 1000 ms, +20% |
| Mean / amplitude | +20% / 3 percentage points (peak excursion; pilot) |
| Frequency (Hz) | 2, 5, 10, 20, 40, 80; separate files |
| Active duration | 3000 ms |
| Off duration / level | 1000 ms / +20% |
| Repeats | Three eligible cycles per condition |
| Measurement window | Last 2000 ms of active sine |

Each cycle contains 50,000 rows. The programmed sine starts at its mean, with phase zero and positive initial slope, and is rounded to integer percentages. The final analysis window contains an integer number of cycles at each proposed frequency (4, 10, 20, 40, 80, 160). The saved stimulus is not a continuous analogue sine. In an independent 20 Hz conditioning example with the held and filtered command initialised to 20%, excursions of 1 and 2 percentage points produce a constant 20% output; an excursion of 3 percentage points produces nonconstant output. This checks the command-conditioning arithmetic only, not a guarantee of linear or subthreshold drive. Inspect the actual current trace for attenuation, distortion, clipping and settling. After playback return to neutral, restore Patch bias safely and verify recovery.

### Fundamental amplitude and phase

Fit both the delivered input and Vm on the same eligible model-time window using an intercept and sine/cosine terms at the programmed frequency. For $y=b_0+b_s\sin(\omega t)+b_c\cos(\omega t)$, amplitude is $A_y=\sqrt{b_s^2+b_c^2}$ and phase is $\theta_y=\operatorname{atan2}(b_c,b_s)$. Gain is $A_V/A_I$ in mV/a.u. and relative phase is $\theta_V-\theta_I$, wrapped to [−180°,180°). Negative phase means Vm lags the fitted input under this convention. Report the fit residual RMS, mean and amplitude for both channels; a nonlinear waveform is not fully represented by one harmonic. Phase near zero input or output amplitude is undefined. Set positive amplitude floors based on resolution and quiet baseline variation before comparison; report them. Use the same time origin for both fits.

Use a verified CC command-current column when it captures the delivered drive, or a total-current observation only if other contributions are constant/isolated and delivery is independently verified. Label the latter as observed total-drive gain. A fit against Stimulus (%) is a stimulus–voltage response in mV/percentage point, including pathway filtering. Do not report it as membrane impedance or convert it to MΩ. Exclude windows with spikes, incomplete cycles, gaps, nonfinite samples, unresolved onset or unstable input; the simple fit does not repair missing data. Compare across presets only at documented operating points, amplitudes and routes.

The following offline NumPy example operates on a manually reviewed, complete, uniformly sampled window in model milliseconds; it does not select windows, detect spikes or validate hardware continuity. See [Python quickstart](../data-analysis/python-quickstart.md) for environment setup.

```python
import numpy as np


def fundamental(t_ms, y, hz):
    t, y = np.asarray(t_ms, float), np.asarray(y, float)
    if t.ndim != 1 or y.shape != t.shape or len(t) < 4:
        raise ValueError("Expected matching one-dimensional arrays")
    if not np.all(np.isfinite(t)) or not np.all(np.isfinite(y)):
        raise ValueError("Nonfinite sample")
    dt = np.diff(t)
    if dt[0] <= 0 or not np.allclose(dt, dt[0], rtol=0.01, atol=1e-8):
        raise ValueError("Expected a uniform, contiguous grid")
    if not np.isfinite(hz) or not 0 < hz < 500 / dt[0]:
        raise ValueError("Frequency outside sampled band")
    phase = 2 * np.pi * hz * (t - t[0]) / 1000
    design = np.column_stack((np.ones(len(t)), np.sin(phase), np.cos(phase)))
    coef, _, rank, _ = np.linalg.lstsq(design, y, rcond=None)
    if rank != 3:
        raise ValueError("Unidentifiable fundamental")
    mean, bs, bc = coef
    return (mean, np.hypot(bs, bc), np.degrees(np.arctan2(bc, bs)),
            np.sqrt(np.mean((y - design @ coef)**2)))


def response(t_ms, current, vm, hz, input_floor, vm_floor):
    if not (np.isfinite(input_floor) and np.isfinite(vm_floor)
            and input_floor > 0 and vm_floor > 0):
        raise ValueError("Specify positive amplitude floors")
    i = fundamental(t_ms, current, hz)
    v = fundamental(t_ms, vm, hz)
    if i[1] < input_floor or v[1] < vm_floor:
        return i, v, None, None
    return i, v, v[1] / i[1], (v[2] - i[2] + 180) % 360 - 180
```

Synthetic arithmetic reference: at 20 Hz, input $-0.4+0.5\sin(\omega t)$ a.u. and voltage $-65+1.5\sin(\omega t-\pi/3)$ mV yield 3 mV/a.u., −60° phase and approximately zero residual RMS. This is a fit check, not a prediction of either preset. Record the achieved frequency, input/voltage amplitude, phase, residual RMS, eligible count and exclusions per condition. A maximum among sampled frequencies is not proof of a precisely identified resonance frequency.

---

## **Recipe 5 — Triangle wave (rate-of-change and threshold crossing)**

**Use:** rising/falling phase comparison and accommodation. **Generator:** Triangle wave, or custom monotonic ramps. **Route:** Current (CC).

For a periodic triangle pilot choose 1 Hz, mean +15%, amplitude 15 percentage points (range 0–30%), 3000 ms active duration with 500 ms neutral pre/post. The generator quantises the waveform to whole percentages. Its straight segments are periodic, not a standalone monotonic ramp. Inspect preview and saved samples for phase/onset, and confirm the actual current trace.

For a controlled slope comparison use the three ramp files generated in Recipe 3. Each has 500 ms neutral, a 0 to +30% ramp, 100 ms at +30%, and 500 ms neutral recovery. Repeat at least three eligible cycles per condition, preserving identical bias, preset, route and final command. Allow adequate recovery before the next cycle. Compare faster and slower ramps with matched peak level; start with Tonic Spiking, optionally investigate Accommodation only after verifying a stable baseline for that preset.

| Ramp duration (ms) | Nominal slope (percentage points/s) | Cycle duration (ms) | Rows |
| ---: | ---: | ---: | ---: |
| 200 | 150 | 1300 | 13000 |
| 500 | 60 | 1600 | 16000 |
| 1000 | 30 | 2100 | 21000 |

Report the first-spike time and stimulus level at the first spike in each ramp (undefined for silent trials), ramp-window count, hold-window count and observed current trajectory. The quantised waveform may reach the final integer level slightly before the nominal ramp endpoint; the slope is a programmed nominal slope. The Current-In dead zone/conditioning can further alter the delivered slope. Do not interpret the stimulus level at first spike as a fixed physiological voltage threshold; state history matters. Compare rising and falling phases using declared phase windows and do not assume accommodation is guaranteed or that opposite phases receive identical history.

---

## **Recipe 6 — Chirp / ZAP sweep (frequency probing)**

**Use:** exploratory frequency preference and stimulus-amplitude dependence. **Generator:** Chirp. **Route:** Current (CC).

Use the verified subthreshold operating point from Recipe 4. Unlike Sine/Triangle, the Chirp amplitude field specifies **peak-to-peak** percentage points: enter 6 for a ±3 percentage-point excursion, matching the initial sine pilot. An amplitude of 2 would request ±1 and could be lost to the hold deadband. The midpoint sets the mean. Pre-stimulus, conditioning on/off and midpoint segments precede the active sweep; the generator has no separate post-sweep segment. Preview the actual loop transition and use a separate neutral recovery after stopping playback. Do not assume a triggered recording identifies each chirp cycle or conditioning edge.

| Field | Linear / logarithmic pilot | Amplitude-ramp pilot |
| --- | --- | --- |
| Pre-stimulus | 1000 ms at +20% | Same |
| Conditioning on/off durations | 0 / 0 ms | Same |
| Midpoint duration / level | 1000 ms / +20% | Same |
| Active duration | 10,000 ms | Same |
| Chirp amplitude (peak-to-peak) | 6 percentage points (pilot) | Same |
| Frequency | 2 → 80 Hz | Fixed 20 Hz |
| Repeats | Three eligible cycles | Same |

The complete loop is 12,000 ms (120,000 samples). Linear and logarithmic modes begin with a sine-like phase (SciPy chirp phase −90°); for duration $T$ in seconds, their instantaneous frequencies are

$$
f_{lin}(t)=f_0+(f_1-f_0)t/T,\qquad
f_{log}(t)=f_0(f_1/f_0)^{t/T}.
$$

Logarithmic endpoints must be positive; the linear variant permits zero at one endpoint. All frequencies must remain below 5000 Hz on the 0.1 ms grid; this sampling bound does not establish a usable hardware bandwidth. The final active sample is at $T-0.0001$ s, not $T$. Amplitude-ramp mode instead holds frequency fixed and uses the envelope $A(t)=A_{pp}t/(2T)$. It is not a frequency sweep. Whole-percent rounding and the two-percentage-point hold deadband can turn small amplitudes into long constant segments. Starting from a settled midpoint, a 6 percentage-point peak-to-peak amplitude ramp may remain unmodulated until late in the sweep; the rounded excursion must first reach three percentage points. Treat this as a command-delivery limitation, not neuronal insensitivity. For an amplitude-ramp comparison verify the delivered input in each analysis window and consider a separately piloted larger terminal excursion only if the resulting drive remains appropriate.

Plot requested and observed input alongside Vm, mark the active window and compare ascending and descending sweeps (separate rested files). A chirp changes frequency continuously and the cell retains its history; a global Fourier amplitude ratio or peak Vm envelope is not a steady-state impedance curve. For exploratory local fits, use windows containing several cycles with small fractional frequency variation, evaluate against the programmed chirp phase rather than a constant sine if frequency varies appreciably, report bandwidth and time support, and exclude low-amplitude/spiking/invalid windows. Confirm candidate response maxima using the separate fixed-frequency protocol. For the amplitude ramp, compare equal-duration windows with documented actual input amplitude and count any recruitment separately; do not infer a linear gain from spiking intervals.

!!! note "Pilot limitation"
    Even the emulator Current route conditions and quantises the input. If the measured input cannot be resolved above the amplitude floor, the frequency-response estimate is unavailable. Use the independent baseline-model calculations in the intrinsic dynamics practical for a clean numerical reference rather than present a nominal waveform as measured current.

## D7G.2 pilot acceptance

| ID | Proposed check | Expected evidence |
| --- | --- | --- |
| G2-01 | Route and operating point | Verified neutral arming, stable quiet baseline, resolvable subthreshold modulation after command hold and smoothing; report flat or clipped delivery separately |
| G2-02 | Sine schedule | 50,000 rows, one loop marker; peak excursion and fixed-frequency windows verified |
| G2-03 | Chirp schedule | 120,000 rows; correct midpoint, peak-to-peak scaling, frequency progression and fixed-frequency ramp distinction |
| G2-04 | Fundamental fit | Synthetic 3 mV/a.u., −60° reference recovered; low-amplitude results undefined |
| G2-05 | Invalid data | Reject gaps, spiking windows and unresolved or incomplete cycles; retain exclusion counts |
| G2-06 | Frequency comparison | Repeat with fixed operating point; report input amplitude, phase and residuals, not just Vm peak |
| G2-07 | Recovery and provenance | Preserve CSV and recordings/settings; verify neutral recovery; document source and limitations |

---

## **Recipe 7 — Noise stimulus (variability under controlled conditions)**

**Use:** seeded binary stimulation, reverse correlation and temporal receptive-field-like measurements. **GUI mode:** Binary Noise. **Route:** Current for the initial experiment; an optical variant is described below. This is an external stimulus, not the intrinsic Gaussian Noise control (see [noise-dependent excitability](excitability-and-threshold.md)).

### G3-A — Construct and verify the stimulus

The generator draws one of two integer levels with equal probability for each hold interval using `numpy.random.default_rng(seed)`, repeats it over the hold samples, and truncates the final hold if necessary. Adjacent draws can have the same level; a hold is not necessarily a transition. The **duration field is in seconds**, whereas the hold and pre-stimulus durations are in model ms. Seed range is 0–4294967295. The pre-stimulus contributes to the 6,000,000-row cycle limit. There is one loop-start `Trigger`, not one marker per draw.

| Setting | Proposed pilot |
| --- | --- |
| Preset and mode | Tonic Spiking, CC |
| Low / high | +14% / +22% |
| Hold | 10 ms (100 samples) |
| Binary Noise duration | 30 s (300,000 samples; 3,000 draws) |
| Pre-stimulus | 0 ms for the analysis sequence; verify neutral separately before playback |
| Seed | 20261028; additional sequences 20261029 and 20261030 |
| Patch bias | Start at 0 a.u.; adjust in a separate pilot to obtain sparse, reliable spikes; then fix it |
| Intrinsic noise / other inputs | Zero; STP and release Off; virtual drugs cleared |
| Initial STA look-back | 100 ms; 40 circular shifts; shuffle seed 7 |

Save the generator CSV and preview before playback. Verify both delivered levels and a stable signed current response using separate step controls. Lower or shift the levels if they induce sustained saturation, or adjust the bias if no spikes occur. The level pair is not symmetric in injected current after conversion and conditioning. For hardware start at neutral until Current-In is armed; never rely on the binary waveform to establish zero. Record the observed low/high levels, occupancy, hold duration and transition fidelity. The nominal mean of the stimulus is 18%, not necessarily the observed mean; for a random sequence the two levels need not occupy equal time. The ideal per-hold population SD is 4 percentage points, not 4 a.u.

Use the emulator first. Acquire a continuous segment entirely within one playback of the active binary sequence, after settling and before wrap. The STA view uses the loaded recording, not an arbitrary time window from the plot: arrange the recording accordingly, or analyse a separately identified active segment offline. Do not silently include neutral startup, recovery or a truncated loop. Keep the original file and metadata unchanged if deriving an analysis segment. If the board acquisition is too slow or has interruptions, pilot shorter sequences with distinct seeds and analyse them separately; do not concatenate disjoint segments without marking boundaries. At speed x0.1 a 30 s model sequence nominally takes 300 wall-clock seconds. Replaying a saved cycle repeats its stimulus, so repeated cycles are not independent stimulus realisations. Use additional seeds for replication rather than interpreting repeated copies as independent draws. Preserve the exact CSVs even when seeds are known (record generator/NumPy version).

### G3-B — Spike-triggered average (STA)

In Data Analysis load the recorded CC CSV and inspect the stimulus, Vm and timing. Use the same reviewed voltage-crossing threshold (for example −30 mV only if supported by the trace) for every condition. Open the **STA** workspace, select the main Spikeling neuron and `Stimulus (%)`. If an emulator recording includes `Command current (a.u.)`, repeat with that input and report the two axes separately; this channel represents Patch plus direct stimulus, not total current. The STA selector does not offer total current or photodiode current. Auxiliary recorded presynaptic flags are used when available; the main CC neuron uses voltage crossings. Do not substitute stimulus transitions for spike events.

For an eligible event at sample $k_j$, average the observed input history:

$$
\operatorname{STA}(\ell)=\frac{1}{M}\sum_{j=1}^{M}s[k_j+\ell],\qquad \ell=-L,\ldots,0.
$$

At nominal step 0.1 ms, a 100 ms history has 1,001 samples including the spike sample (lag zero). Negative lags precede the spike. The GUI rounds look-back to samples; uses complete finite histories on a continuous, near-regular time grid (interval tolerance 1%); and does not interpolate stimulus samples across gaps. Record detected and used counts, exclusions, actual lag grid, selected input and detector. With no eligible spikes the result is undefined. The GUI limits shuffles to 0–200 and rejects calculations whose window width × used events × (1 + shuffles) exceeds 200,000,000; shorten the history or reduce shuffles transparently if needed. Aim for hundreds of eligible events across distinct seeds, but report actual counts rather than imposing a claimed universal minimum.

Set 40 shuffles with seed 7 for the pilot. Controls circularly shift event positions within continuous spans of eligible histories, retaining counts per span, and average their histories; a span with only one eligible position cannot be shifted. Inspect the shuffled mean, pointwise 2.5/97.5% quantile band and shiftable-event count. This band is not a simultaneous significance test, nor an independent-trial confidence interval. Short, nonstationary, highly periodic or repeated stimuli can compromise this control. The GUI plots the raw average, not a centred or variance-normalised kernel. Export the STA CSV and accompanying metadata using a new output folder; retain the raw recording and source stimulus file.

For descriptive interpretation subtract the shuffled mean at each lag from the raw STA (offline, in the same input units). Report the largest reproducible pre-spike deflection, its lag and whether it replicates across seeds. If using the empirical mean of the eligible stimulus histories instead, document that distinct baseline. Avoid interpreting lag zero as unambiguously causal: the sampled event and input may share a model tick. Binary holds and the delivered pathway produce temporal correlations; a raw STA is a stimulus–spike association, not automatically an unbiased linear receptive field. A covariance correction or a fitted encoding model, with independent validation, would be a separate advanced analysis.

### G3-C — Synthetic reference and optical extension

The following independent NumPy fixture tests the history convention without requiring a neuron or the GUI. A synthetic event occurs at a hold boundary if the preceding two holds were high then low. This deliberately imposed rule is not a Spikeling prediction.

```python
import numpy as np

rng = np.random.default_rng(20261028)
levels = np.where(rng.integers(0, 2, size=3000, dtype=np.int8), 22, 14)
s = np.repeat(levels, 100).astype(float)
history = 1000  # 100 ms at 0.1 ms per sample
j = np.arange(10, len(levels))
events = j[(levels[j - 2] == 22) & (levels[j - 1] == 14)] * 100
windows = np.lib.stride_tricks.sliding_window_view(s, history + 1)
sta = windows[events - history].mean(axis=0)
lags_ms = np.arange(-history, 1) * 0.1
assert sta[800] == 22 and sta[900] == 14  # -20 and -10 ms
rng = np.random.default_rng(7)
controls = np.array([
    windows[(events - history + rng.integers(1, len(windows))) % len(windows)].mean(axis=0)
    for _ in range(40)
])
centred = sta - controls.mean(axis=0)
print(len(events), s.mean(), sta[[800, 900, 1000]])
```

In the independent reference run, 1,522 of 3,000 draws were high (mean 18.059%), 724 events were eligible, and STA values at −20, −10 and 0 ms were 22, 14 and 17.845%. The corresponding shuffled means were approximately 18.084, 18.081 and 18.067%. The precise random sequence depends on the numerical implementation; the imposed −20 and −10 ms values should hold for any nonempty eligible event set. The example assumes a complete regular synthetic grid and is not a general CSV analysis script or a production GUI regression test.

For an optional sensory variant use the compatible LED cable and photodiode with two nonnegative light commands, for example 10% and 30%, and turn off direct current routing. Hold ambient illumination and sensor geometry fixed; verify Photo-gain, decay and recovery. Repeat at opposite Photo-gain signs with comparable spike counts and documented Patch biases (if bias must change, interpret this as a different operating point). The STA then describes association with the light *command*, not calibrated photon flux, measured receptor current or a spatial visual receptive field. A biphasic or inverted average is a hypothesis to test, not a guaranteed outcome. Return to neutral and confirm recovery after each condition.

### D7G.3 pilot acceptance

| ID | Proposed check | Expected evidence |
| --- | --- | --- |
| G3-01 | Seeded generation | 300,000 active rows; one loop marker; same seed/settings reproduce requested levels; distinct seeds differ |
| G3-02 | Hold and occupancy | 100 samples per hold; consecutive equal draws retained; empirical mean and occupancy reported |
| G3-03 | Valid delivered stimulus | Verified route, quiet baseline, two distinguishable delivered levels, documented conditioning and no unintended wrap |
| G3-04 | STA eligibility | Correct detector, complete histories, explicit counts and exclusions; no eligible events yields no estimate |
| G3-05 | Synthetic reference | −20 and −10 ms imposed values recovered; correct lag zero; shuffle controls near unconditional mean |
| G3-06 | Replication and interpretation | At least two distinct seeds; report actual used/shiftable counts, raw and centred curves, pointwise band and limitations |
| G3-07 | Recovery and provenance | Preserve source CSVs, settings, seeds, recordings and STA exports; restore neutral and verify recovery |

Source reference: audited `features/stimulus_generator/binary_noise.py`, `cycle.py`, and `features/electrophysiology_data_analysis/{sta,sta_view}.py` at repository revision `72d9e07e4717ccd79084392f06b6968ccee2a1bc`. Generator, recording and hardware practical acceptance remain pending.

---

## **Recipe 8 — On-board square stimulus (fast classroom demo)**

**Use:** immediate hands-on demonstration. **Source:** built-in square stimulus, using strength and frequency controls. This is a separate generator from custom CSV playback.

1. Establish the electrical route and neutral arming as described above, or deliberately use the optical route. Start at zero Patch bias and neutral strength.
2. Increase strength gently and measure the actual period, active width, current and Vm. On audited V3 firmware the signed internal period modifier $q$ determines $P=\operatorname{round}(510+5q)$ model steps; the active phase has $\lfloor P/2\rfloor$ steps. The modifier is not a frequency in Hz. At the neutral modifier, the nominal period is 51 ms (about 19.61 Hz), with 25.5 ms active duration. Do not equate the GUI's displayed frequency-control value with the internal modifier or measured Hz without checking its mapping. The cycle period is latched at its onset; changing a control may affect only a subsequent cycle.
3. Vary frequency with strength fixed and then strength with frequency fixed. Measure observed duty and response fraction. A built-in cycle marker can occur even with zero strength; verify an actual nonzero pulse before counting a stimulus response. At less than 5% magnitude the audited V3 output is inactive; the electrical receiver can impose an additional dead zone. Negative commands do not illuminate the LED.
4. Return to neutral, verify recovery and save the recorded conditions. Do not compare this approximately half-duty train to the fixed-width custom train as if their mean drive were identical.

---

## **Recipe 9 — Light flicker (sensory-style stimulation)**

**Use:** visual sensory analogue; polarity inversion with Photo-gain  
**Route:** `Light`

### Two common setups
- **Controlled LED**: stimulus output → LED cable → photodiode
- **External LED source**: any modulated light aimed at the photodiode

### Settings
- Start with modest **Photo-gain**
- Use square pulses or a pulse train to deliver flicker
- Flip Photo-gain sign to show excitatory vs inhibitory sensory drive

### What to look for
- same light can depolarise or hyperpolarise depending on gain sign
- photoreceptor dynamics (decay/recovery) shape response to flicker

---

## **Recipe 10 — Synaptic drive bursts (postsynaptic recruitment)**

**Use:** integration, coincidence, E/I balance  
**Source:** presynaptic unit spikes (or emulator auxiliary neuron)

### Workflow
1. Create presynaptic spiking bursts (increase presynaptic drive briefly).
2. Set postsynaptic neuron below threshold.
3. Increase synapse gain until bursts recruit postsynaptic spikes.

### What to look for
- burst summation is more effective than isolated spikes
- inhibition can veto recruitment

---

## **Recipe 11 — “Design your own stimulus” (student capstone)**

**Use:** protocol design, reproducibility and quantitative interpretation. Build a controlled stimulus experiment rather than a collection of unrelated demonstrations. These are proposed pilot procedures, not instructor-ready acceptance records.

### G4-A — Define and validate a custom protocol

Use the native generator whenever it provides the required waveform. Save one complete loop, including the requested baseline and recovery. The audited hardware importer selects either `Stim` or `Command voltage (mV)`, not both; use a native voltage-step file for dedicated VC playback. The generic CSV is not a calibrated current or voltage command. See [Neuron Interface](../user-guide/neuron-interface.md#custom-stimulus), [Emulator mode](../user-guide/emulator-mode.md#custom-stimuli) and [Patch-clamp-style labs](patch-clamp-style-labs.md).

| Field | Teaching-file convention |
| --- | --- |
| `Stim` | Finite integer percentage, −100 to +100 |
| `Command voltage (mV)` | Separate dedicated VC format, finite −110 to +80 mV at 0.01 mV resolution |
| `Trigger` | 1 on row zero, 0 on all other rows (one requested cycle) |
| `Step onset` | Optional binary flags for intensity; required schedule for dedicated voltage steps |
| `Step duration (samples)` | Positive integer at each marked onset, zero elsewhere in the native generator format |
| Row index | Zero-based sample coordinate; nominal time is index × 0.1 ms |
| Cycle size | 1–6,000,000 rows for the teaching generator; not a measured transport throughput limit |

A step marker specifies an interval, not necessarily a visible edge (e.g. two equal-level steps with no gap). Its duration must not extend past the next marker or cycle end. The native generator produces constant-level marked steps. The shared schedule reader can infer a common duration from older onset-only files when visible widths are unambiguous. Re-save those files with explicit durations before using them in this practical. Do not mix recording CSVs with stimulus CSVs.

The hardware intensity controller sends changed `SC1` commands, advances on received packets and sends `TR` at cycle boundaries. The voltage protocol instead sends `VCMD`, waits for command-voltage confirmation on compatible firmware and has a timeout. The emulator advances ordinary intensity playback on its integration grid. Neither arbitrary `Time` columns nor arbitrary saved Trigger values specify the timing of the hardware intensity commands. Hardware transport, lost packets, command conditioning and independent clocks can make delivered timing differ from the request. In CC use the electrical loopback or virtual Current route; optical delivery is a separate positive-only route. Do not attach outputs to one another.

#### Strict teaching-file preflight (Python standard library)

The following intentionally stricter validator is **not the production importer**. It accepts the two native-generator header layouts for intensity, and the explicit scheduled layout for voltage. It checks row count, numerical levels, a single loop marker, constant-level nonoverlapping step windows and their bounds. It rejects older onset-only layouts, extra columns and malformed rows even if the application could load some of them. Run it on a closed, unchanged saved file; it reads without modifying the source. It does not validate biological plausibility, route compatibility, actual playback or delivered amplitude.

```python
import csv
import hashlib
from decimal import Decimal, InvalidOperation
from pathlib import Path


def preflight(path):
    path = Path(path)

    def number(value):
        try:
            x = Decimal(value)
        except (InvalidOperation, ValueError):
            raise ValueError(f"Invalid number: {value!r}") from None
        if not x.is_finite():
            raise ValueError("Nonfinite number")
        return x

    def integer(value):
        x = number(value)
        if x != x.to_integral_value():
            raise ValueError("Expected an integer")
        return int(x)

    n = steps = end = 0
    active_level = None
    lo = hi = None
    with path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f, strict=True)
        header = next(reader, [])
        valid = (["Stim", "Trigger"],
                 ["Stim", "Trigger", "Step onset", "Step duration (samples)"],
                 ["Command voltage (mV)", "Trigger", "Step onset",
                  "Step duration (samples)"])
        if header not in valid:
            raise ValueError("Unsupported teaching-file header")
        voltage = header[0] == "Command voltage (mV)"
        scheduled = len(header) == 4
        lower, upper = (-110, 80) if voltage else (-100, 100)
        for i, row in enumerate(reader):
            if i >= 6_000_000 or len(row) != len(header):
                raise ValueError("Invalid row count or width")
            level = number(row[0])
            scaled = level * (100 if voltage else 1)
            if not lower <= level <= upper or scaled != scaled.to_integral_value():
                raise ValueError(f"Invalid level on sample {i}")
            if integer(row[1]) != int(i == 0):
                raise ValueError(f"Invalid loop marker on sample {i}")
            if scheduled:
                flag, duration = map(integer, row[2:])
                if flag not in (0, 1) or (flag == 0 and duration != 0):
                    raise ValueError(f"Invalid schedule on sample {i}")
                if flag:
                    if i < end or not 1 <= duration <= 6_000_000 - i:
                        raise ValueError(f"Overlapping or invalid step on sample {i}")
                    end, active_level = i + duration, level
                    steps += 1
                if i < end and level != active_level:
                    raise ValueError(f"Nonconstant marked step on sample {i}")
            lo = level if lo is None else min(lo, level)
            hi = level if hi is None else max(hi, level)
            n += 1
    if not n or end > n or (voltage and not steps):
        raise ValueError("Empty, incomplete or unmarked voltage protocol")
    digest = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            digest.update(block)
    return {"file": path.name, "axis": header[0], "samples": n,
            "duration_ms": n / 10, "min": str(lo), "max": str(hi),
            "marked_steps": steps, "sha256": digest.hexdigest()}


# Replace with the path to a closed, saved stimulus CSV.
# print(preflight(Path("d7g1-stimuli") / "frequency-steps.csv"))
```

As a positive reference, the Recipe 3 frequency-step file should report 50,000 samples, 5000 ms, minimum 0, maximum 20 and zero explicit marked steps. Its 85 pulses are encoded in the stimulus samples, not in schedule flags. Hashes identify exact file bytes; different newline encodings can produce different hashes for numerically identical waveforms. Preserve the actual file used for playback. Run the preflight before loading and verify the source is unchanged before archiving.

### G4-B — Matched acquisition and experimental controls

1. Write a falsifiable hypothesis and predeclare the response quantity, valid model-time window, detector, minimum response amplitude where applicable and exclusion criteria. Select the corresponding earlier recipe rather than changing multiple stimulus dimensions at once.
2. Save distinct, named control and intervention CSVs. Record their hashes, generator settings, seed where relevant and requested loop count. Check that their differences correspond to the intended independent variable. For a seeded stimulus, identical-seed repetitions test replay; independent seeds test generalisation. Neither is equivalent to independent biological preparations.
3. Set unrelated pathways to zero, clear drugs and STP/release unless investigated, verify effective control ownership and establish a stable reference. For optical stimulation, use a fixed LED/photodiode geometry and ambient illumination; compare gain zero, positive and negative with the same positive light command. An analogue stimulus percentage is not irradiance. For a synaptic-drive experiment verify presynaptic event evidence separately from its stimulus command. Use the controls in [Synapses and inputs](synapses-and-inputs.md).
4. Begin recording before enabling playback and leave sufficient pre/post support. Start with one loop for the pilot, verify delivered stimulus/current/Vm, then acquire at least three eligible repetitions per deterministic condition (more for stochastic measures). Keep control and intervention history matched, counterbalance order where practical, and include recovery or repeated baseline. Do not treat different loops of the same sequence as independent random sequences.
5. Review the actual loop boundaries and delivered timing; keep requested and observed sample counts/levels separate. Use the appropriate scheduled step or detected input onset, not a loop marker for every pulse. In dedicated VC verify actual command and Vm, and reject incompatible clamp settings or confirmation timeout. Record early stops, disconnects, saturation and unresolved timing. Valid silent trials have zero spikes; invalid trials remain excluded, not counted as failures. Stop playback explicitly, restore neutral physical/GUI controls and verify recovery.

### G4-C — Student-led experiment and results dossier

A suggested initial capstone compares +20% rectangular steps of 100 and 500 ms, each with 500 ms neutral pre/post and the same Tonic Spiking CC operating point. Each file has one step, zero increment and one loop marker. Expected requested counts are 11,000 and 15,000 samples. Refine the level in the pilot; if both conditions are silent or saturate, report that finding and revise the protocol transparently. An appropriate primary metric is first 100 ms firing rate for both conditions, with whole-step rate and conditional first-spike latency as secondary measures. The long step also permits a separate late-window rate; a late 100 ms window in the short step is not independent of its early window. The null hypothesis is that the matched first 100 ms responses do not differ systematically; any difference invites a check of delivery and prior state. Do not infer adaptation from a count difference caused solely by unequal exposure.

| Dossier item | Required information |
| --- | --- |
| Hypothesis and design | Model, manipulated variable, controlled variables, expected result and alternative outcome |
| Protocol | Exact CSV, SHA-256, native generator version/parameters, timing, route, seed, requested loops |
| Acquisition | Firmware/GUI commit, board revision or emulator, speed, clamp mode, preset and effective input settings, source identity |
| Raw evidence | Unmodified recording CSV and sidecar, requested/observed loop count and timing, deviations, excluded intervals |
| Analysis | Input and output axes/units, event detector, windows, eligibility, per-trial results and summaries, export settings |
| Conclusion | Whether evidence supports the prediction, uncertainty, limitations and proposed follow-up |

Use a new folder for each run, keep the exact saved protocol and source recording separate from derivatives, and retain an analysis recipe with the result. A file hash proves byte identity relative to a previously recorded digest, not that the requested waveform reached the neuron. A GUI settings snapshot is not a complete simulator checkpoint. Report unsupported measurements as unavailable and avoid presenting nominal timing as measured evidence.

## D7G.4 pilot acceptance

| ID | Proposed check | Expected evidence |
| --- | --- | --- |
| G4-01 | Native formats | Correct units, primary column and sample count; dedicated voltage schedule checked independently |
| G4-02 | Strict preflight | Accept valid ordinary and explicitly scheduled files; reject ambiguous header, nonfinite/off-grid values, extra markers and incomplete/overlapping steps |
| G4-03 | Provenance | Hash exact saved bytes, retain original file and settings; distinct edited content has a different hash |
| G4-04 | Playback | Verify loop completion, observed waveform, event windows and actual delivery; retain timing/transport caveats |
| G4-05 | Experimental controls | Matched history, fixed unrelated pathways, baseline and recovery, valid silent trials distinguished from invalid trials |
| G4-06 | Capstone | Two protocol files and reviewed repetitions, declared metric, reported eligibility and interpretation without an exposure confound |
| G4-07 | Archive | Source CSVs/sidecars unchanged, analysis exports and recipe retained, neutral settings restored |

Source reference: audited `stimulus_schedule.py`, `features/stimulus_generator/{cycle,intensity_steps,waveforms,binary_noise}.py`, `features/neuron_interface/page.py` and the emulator user guide at `72d9e07e4717ccd79084392f06b6968ccee2a1bc`. Preflight reference tests are separate from physical or emulator pilot acceptance. The production loader was reviewed, not executed here.

---

## **Practical tips**

- If you are confused, disable everything except **one** input pathway.

## D7G.1 pilot acceptance

The waveform arithmetic and CSV generation are reference checks, not hardware acceptance. Record each result, source and recording identifiers, or a reason for N/A/pending.

| ID | Proposed check | Expected evidence |
| --- | --- | --- |
| G1-01 | Neutral and signed delivery | Neutral arming; observed current sign and stable baseline; no output-to-output wiring |
| G1-02 | Single intensity step | 15,000 requested rows; step onset/duration correct; observed plateau and valid pre/post windows |
| G1-03 | Step family | Nine requested levels and 95,000 rows; nine reviewed active intervals per complete eligible cycle |
| G1-04 | Frequency-step CSV | 50,000 rows, one loop marker and 5/10/20/50 requested pulses in respective blocks; observed timing checked |
| G1-05 | Ramp files | 13,000/16,000/21,000 rows; monotonic quantised ramps with matching endpoint/hold and recovery |
| G1-06 | Quantitative analysis | Distinguish pulse response fraction, whole-block rate and conditional latency; invalid observations excluded |
| G1-07 | Reproducibility | Preserve CSV and metadata; document timing, route, conditioning, effective settings and history; repeat and report discrepancies |

Source reference: the audited V3 firmware `Stimulus_functions.h` and desktop `features/stimulus_generator/{cycle,intensity_steps,waveforms,page}.py` at repository revision `72d9e07e4717ccd79084392f06b6968ccee2a1bc`. No production acquisition or classroom pilot is asserted here. Sine/chirp, binary noise and the custom-file preflight/capstone are developed above.
