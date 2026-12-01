# Calcium imaging simulation

**Imaging Simulation** connects neuronal electrical activity to a simulated intracellular calcium concentration and a sampled fluorescence signal. It provides a controlled way to investigate how indicator affinity, kinetics, acquisition rate and optical noise affect what can be inferred from calcium imaging.

## Applicability and prerequisites

- Use a running [Neuron Emulator](emulator-mode.md) or a compatible board connected in [Neuron Interface](neuron-interface.md).
- No microscope, camera, laser or physical calcium indicator is required. Every calcium and optical quantity in this workspace is simulated, even when the neuronal source is a physical Spikeling.
- A writable application `Data/Recordings/` directory is required to save recordings.
- This page describes the development implementation reviewed at commit `b8657ae6f069321f6cc683c34aa8d6272b151798`. Older releases and newer local revisions may expose different controls.

<figure markdown="span">
  ![Imaging Simulation workspace showing neuronal voltage, calcium and fluorescence traces with imaging parameter controls](../assets/images/imaging-simulation.png)
  <figcaption>Imaging Simulation — existing project screenshot. Layout, indicator information and labels may differ between application versions.</figcaption>
</figure>

## What this simulation is

The model represents three distinct stages: neuronal activity, calcium dynamics and optical observation. It is not a spatial model of calcium diffusion, an image of a cell, a calibrated microscope, or a full biochemical model of a genetically encoded calcium indicator (GECI).

```mermaid
graph TD
    A[Running board or emulator] --> B[Neuronal voltage and events]
    B --> C[Event-driven calcium kernel]
    C --> D[Indicator response and kinetics]
    D --> E[Optical gain, bleaching and noise]
    E --> F[Sampled fluorescence frames]
    F --> G[Raw fluorescence or normalised display]
    B --> H[Model sample recording]
    C --> H
    F --> I[Frame recording]
```

The three channels correspond to the main neuron and the two presynaptic voltage channels supplied by the selected source. They are model signals, not spatial regions extracted from a microscopy image. The same imaging settings apply to all three channels. Enable only channels that have meaningful neuronal input for your experiment.

## Where to find it in the GUI

Open **Imaging → Imaging Simulation**. The live plot combines neuronal Vm, stimulus, calcium and fluorescence. The parameter panel groups the acquisition/optical settings, calcium settings and fluorescence/indicator settings.

## How to use the Imaging Simulation screen

### Step 1 — Choose a source

1. In Neuron Interface, connect a physical board and confirm valid telemetry; alternatively start Neuron Emulator.
2. Establish a quiet CC baseline, then generate a reproducible spike train using Patch or an appropriately routed stimulus.
3. Open Imaging Simulation and select the corresponding source.
4. Press **Connect imaging to source** and wait for **Receiving**. Selecting a source does not start the neuronal model or open its USB port.
5. Display the main neuron's Vm, calcium and fluorescence. Observe a baseline followed by activity and recovery.
6. Stop and save any active recording before disconnecting imaging or stopping the neuronal source.

If the source stops, the imaging stream cannot continue producing new observations. Do not interpret a stationary plot as a biological response.

### Step 2 — Choose which traces to display

| Quantity | Unit | Interpretation |
| --- | --- | --- |
| Vm 1–3 | mV | Source model voltage; main neuron and two incoming neuronal channels |
| Stimulus | Source stimulus units (nominal %) | Generated stimulus, not necessarily the input delivered to the main neuron |
| Calcium 1–3 | µM | Simulated intracellular calcium concentration at model-sample times |
| Fluorescence 1–3 | a.u. | Simulated optical observations at frame times |
| ΔF/F₀ | % | Relative fluorescence change using the model's resting reference |

Use the trace checkboxes to control visibility. They do not change neuronal activity or select which channels are saved. **Auto Range Y axis** fits the visible calcium and fluorescence signals over the most recent 300 ms of model time; it does not recalibrate the model. Compare conditions on the same axis ranges or use numerical measurements rather than apparent plot height.

### Step 3 — Configure the model

Choose the indicator and observation model. Enable the individual parameter override before editing a slider or numeric field. Disabling an indicator override restores the selected preset's value; disabling other overrides restores the corresponding configured default. Configure these settings before recording, since the parameter panel is disabled during acquisition.

### Step 4 — Observe and record

Keep the neuronal drive fixed while changing a single imaging parameter. Wait for transients to settle between conditions, then record each condition separately. See [Recording imaging data](#recording-imaging-data) below.

## The conceptual pipeline: Vm → calcium → fluorescence

### 1. Which events drive calcium?

The source determines event provenance:

| Source | Event definition | Timing |
| --- | --- | --- |
| Physical board | Upward crossing of −20 mV in received Vm, with a 3 ms model-time refractory interval | Nominal model time, reconstructed from received samples |
| Neuron Emulator | Native source event flags when supplied; Vm detector is the fallback | Source simulation timestamps |

These are implementation-specific events, not direct measurements of calcium influx. A voltage detector can miss or falsely classify events; the flags are also defined by the source model, not biological truth. In the implementation at `2f6d4c7`, the [imaging controller](https://github.com/OpenSourceNeuro/Spikeling/blob/2f6d4c7/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/features/imaging/scope.py) uses supplied emulator flags directly rather than running its Vm crossing/refractory detector on those samples. The conventional emulator flag is not guaranteed to identify exactly one numerical reset, as explained in [Concepts](concepts.md) and [Desktop software features](../gui/features.md). Inspect the saved calcium-event channels rather than inferring the driving events from fluorescence peaks. When comparing imaging and extracellular results, note that the [Extracellular Scope](extracellular-simulation.md) instead infers waveform launches from Vm and keeps supplied emulator flags separately.

When the main neuron is identified as voltage clamped, its calcium-driving spike events are suppressed. This is an event-driven model, not a simulator of voltage-gated calcium entry during subthreshold or voltage-clamp protocols. The two presynaptic channels can still contribute their own events.

### 2. Calcium dynamics

For an isolated event at time $t_k$, the noise-free calcium increment in the implemented kernel is

$$
\Delta C(t)=A\,e^{-(t-t_k)/\tau_d}
\left(1-e^{-(t-t_k)/\tau_r}\right),\qquad t\geq t_k.
$$

Here $A$ is the kernel amplitude in µM, $\tau_r$ is the rise parameter and $\tau_d$ the decay time constant in ms. The total calcium is the sum of event contributions plus the resting concentration $C_b$ and optional calcium noise (with a non-negative concentration constraint).

Internally, two exponential states are advanced each sample, with decay constants $\tau_d$ and $\tau_{dr}=\tau_d\tau_r/(\tau_d+\tau_r)$. An event adds the same $A$ to both states, and their difference produces the rising and falling transient. This explains why the **Calcium Jump** parameter is not the instantaneous increase in displayed calcium or necessarily the peak of an isolated transient.

| Control | Interpretation | Experiment |
| --- | --- | --- |
| Calcium baseline | Resting concentration (µM) | Change resting indicator occupancy |
| Calcium jump | Event kernel amplitude (µM) | Compare transient magnitude at fixed event count |
| Calcium rise | Kernel rise parameter (ms) | Compare latency and rise shape |
| Calcium decay | Clearance-like time constant (ms) | Compare temporal summation of closely spaced events |
| Calcium noise | Additive model-calcium noise scale | Separate internal variability from observation noise |

The calcium noise contribution is Gaussian and scaled by the square root of the integration interval in seconds. It is an educational noise model, not a calibrated measurement of ion-channel fluctuations.

### 3. Indicator response and kinetics

The fluorescence observation model is selectable:

| Model | Response | Use |
| --- | --- | --- |
| Linear | Fluorescence proportional to calcium (with gain and offset) | Isolate the consequences of the calcium kernel and sampling |
| Equilibrium (Hill) | Calcium-dependent saturating response followed by effective indicator kinetics | Study affinity, cooperativity, saturation and temporal filtering |
| Logistic | S-shaped saturation followed by effective indicator kinetics | Compare an alternative phenomenological nonlinearity |

For the Hill model the equilibrium target occupancy is

$$
S_\infty(C)=\frac{C^n}{C^n+K_d^n}.
$$

$K_d$ is in µM and $n$ is dimensionless. At $C=K_d$, the target occupancy is one half. Lower $K_d$ increases occupancy at the same positive calcium concentration; increasing $n$ steepens the transition around $K_d$ rather than increasing sensitivity uniformly.

The actual indicator state $S$ relaxes towards the target through a direction-dependent filter:

$$
S_{k+1}=S_k+\left(1-e^{-\Delta t/\tau_{\mathrm{ind}}}\right)(S_\infty-S_k),
$$

where $\tau_{\mathrm{ind}}$ is the indicator rise constant when the target is increasing relative to the state, and the decay constant otherwise. Thus the UI's Equilibrium option defines the target binding curve, not an instantaneous fluorescence response. The logistic option uses a fixed midpoint of 0.15 µM and slope of 10 µM$^{-1}$ in the reviewed implementation; the Hill affinity and cooperativity controls do not specify that logistic curve.

The linear observation uses calcium directly, bypassing this saturation state in the optical readout. A separate kinetic binding ODE exists in the source but is disabled by default; this guide does not present it as an available user-facing mode.

## Indicator library (GECIs)

Select a named indicator from the GECI selector. In the reviewed version, activating a selection applies its preset directly. The startup indicator is GCaMP2. A generic unnamed GECI is not part of this library. Each preset supplies five numerical parameters; manual overrides allow controlled comparisons.

| GECI | $K_d$ (µM) | Hill $n$ | Rise (ms) | Decay (ms) | Intrinsic dynamic range |
| --- | ---: | ---: | ---: | ---: | ---: |
| GCaMP2 | 0.146 | 3.8 | 150 | 1200 | 3.9 |
| GCaMP6s | 0.144 | 3.0 | 125 | 580 | 60 |
| GCaMP6m | 0.167 | 3.0 | 90 | 220 | 55 |
| GCaMP6f | 0.375 | 3.0 | 60 | 140 | 50 |
| R-GECO1 | 0.480 | 2.0 | 200 | 1500 | 30 |
| jRGECO1a | 0.161 | 1.8 | 200 | 314 | 13 |
| jRCaMP1a | 0.141 | 1.5 | 200 | 327 | 6 |
| f-RGECO1 | 1.200 | 3.0 | 120 | 83 | 9 |
| f-RGECO2 | 1.300 | 5.8 | 120 | 77 | 13 |
| f-RCaMP1 | 0.520 | 2.3 | 150 | 211 | 5 |
| f-RCaMP2 | 0.785 | 3.5 | 150 | 140 | 5 |

These are the values in `presets.py`, not a newly validated literature database. The rise/decay values are effective simulator parameters, not necessarily published half-times or intrinsic biochemical rate constants. Affinity and dynamic range depend on assay conditions; changing indicators alters several variables simultaneously. To test the effect of kinetics alone, change only the rise or decay control while holding affinity, cooperativity, dynamic range, calcium and acquisition fixed. The indicator parameter information describes the preset; verify actual override values for your recording.

The intrinsic dynamic range $D$ represents $(F_{\rm sat}-F_{\rm apo})/F_{\rm apo}$, a dimensionless ratio, not a percentage and not the observed ΔF/F₀ relative to the chosen resting calcium concentration.

## Acquisition rate and model time

The calcium and indicator states evolve on the source sample clock, normally one step per 0.1 ms of model time. Fluorescence is observed on a separate frame schedule. The Frame Rate control displays kHz, not Hz; disabling its override returns to one frame per model step (10 kHz nominal).

$$
T_{\mathrm{frame}}\;[\mathrm{ms}]=\frac{1}{f_{\mathrm{frame}}\;[\mathrm{kHz}]}.
$$

| Frame rate (kHz) | Rate (Hz) | Nominal model-time interval (ms) |
| ---: | ---: | ---: |
| 10 | 10000 | 0.1 |
| 1 | 1000 | 1 |
| 0.1 | 100 | 10 |
| 0.02 | 20 | 50 |
| 0.01 | 10 | 100 |

These conversions illustrate the timebase, not guaranteed GUI ranges or achieved camera rates. The implementation samples at source updates that reach the frame schedule; recorded frame time and source sample time are not necessarily identical. It is not integrating photons over a simulated exposure interval. At lower rates, a transient peak may occur between frames and be missed. Changing the frame rate does not change the underlying calcium integration timestep.

Board model time is nominal, not a wall-clock measurement; emulator time is simulated time. Changing Board speed or emulator speed changes how quickly the model runs relative to elapsed time. The frame rate is expressed in model time. Review timing interruptions and actual frame spacing before calculating rates or latencies. A USB delivery pause is not by itself proof that model samples were lost.

## Optical gain, photobleaching and noise

For a saturating observation, the mean fluorescence is represented by

$$
\bar F=\max\big(0,O+G B(t)(1+D S)\big),\qquad G=L P Q,
$$

where $O$ is fluorescence offset, $L$ is the laser factor, $P$ is the PMT factor and $Q$ is fluorescence scale. $B(t)$ is the shared bleaching multiplier. The linear model instead uses $O+GB\alpha(C+\beta)$ before the same non-negative mean constraint. Fluorescence units are arbitrary.

| Control | Effect in this model |
| --- | --- |
| Laser power | Changes optical gain; above 100% induces bleaching |
| Photo-detection gain (PMT) | Changes signal gain; above 100% adds excess detector noise |
| Fluorescence scale | Multiplicative optical scale |
| Fluorescence offset | Additive background, not multiplied by bleaching |
| Fluorescence noise | Additive Gaussian observation-noise floor |
| Photon shot noise | Gaussian approximation with standard deviation proportional to $\sqrt{\bar F}$ |

Bleaching evolves in model time: above 100% laser power the optical multiplier decays, below 100% it partially recovers towards unity, and at 100% it is held. The multiplier is bounded between 0.05 and 1 in the reviewed model. This deliberately simplified recovery rule is not a general claim about the reversibility of real photobleaching. Reducing the laser also reduces instantaneous gain; a recovery experiment must distinguish that effect from recovery of the bleaching state.

The optical noise terms are combined in quadrature before drawing a Gaussian sample at each fluorescence frame. The final noisy fluorescence value may be negative even though the mean is constrained to be non-negative. The PMT excess term and shot-noise proxy are teaching approximations, not a calibrated detector or a Poisson photon-counting model. Calcium noise changes the upstream concentration, whereas optical noise changes the observation without feeding back to the neuron or calcium.

## ΔF/F₀ and baseline normalisation

Enable the ΔF/F₀ display to view percentage change instead of raw fluorescence. The reviewed implementation computes the expected noise-free, unbleached resting fluorescence $F_0$ from the configured baseline calcium and optical settings. With background offset $O$, it displays

$$
\mathrm{DF/F_0}\;[\%]=100\frac{F-F_0}{F_0-O}.
$$

This is a background-corrected model reference, not a rolling average or a baseline fitted from recorded resting frames. The baseline is recalculated when relevant parameters change; bleaching is deliberately excluded from it, so bleaching drift remains visible. If $F_0-O$ is not positive, the normalised signal is unavailable rather than a meaningful zero. Use raw fluorescence to diagnose such conditions.

Do not confuse the preset dynamic range $D$ with this normalisation, or assume two recordings with different resting calcium or observation settings have comparable absolute amplitudes after normalisation. The analysis workspace may use a separately selected baseline procedure; report which one you use.

## Recording imaging data

1. Start a source and connect imaging. Wait for **Receiving**.
2. Configure indicator, observation mode, frame rate and other imaging settings before recording.
3. Enter a unique filename in Data Recording. **Open folder** opens `Data/Recordings/`; it does not select a different output directory.
4. Press **Record**, capture a baseline, intervention and recovery, then press **Stop recording**.
5. Wait for the Saved status. If saving fails, correct the filename or directory permissions and use **Retry save** while samples are retained in memory.
6. Keep the three files together and open the recording in Imaging Data Analysis.

| File | Content |
| --- | --- |
| `name.csv` | Source model samples: Vm, stimulus, trigger, calcium, held fluorescence values and calcium event flags |
| `name_frames.csv` | Independent fluorescence frames: frame index, scheduled frame time, source sample index/time, raw fluorescence and normalised percentage |
| `name_meta.json` | Schema version, source, clock, imaging settings, baseline definition, event provenance, timing interruptions, counts and file hashes |

The main CSV may repeat held fluorescence values across multiple model samples. They are **not independent optical observations**. Use the frames CSV for fluorescence timing, statistics and sampling-rate comparisons. Before the first recorded frame the held fluorescence can be missing and the frame index is −1. Do not replace missing data with zero. The `FrameTime (ms)` and `SourceSampleTime (ms)` in the frame table distinguish scheduled observations from the model update at which they were evaluated. Timestamps need not begin at zero when recording starts during an already-running imaging session.

The reviewed recorder locks the imaging parameter panel during acquisition and ends the recording on detected clamp-mode changes. Neuronal source controls are separate: preserve their settings or record deliberate interventions externally. Save the original three-file set before editing, as the metadata contains digests of the sample and frame files. The metadata is not a complete reconstruction of every upstream neuronal setting.

See [Recording and export](recording-and-export.md) and [Calcium imaging analysis](../data-analysis/fluorescence-analysis.md) for subsequent analysis.

## Suggested demonstrations

| Investigation | Change one variable | Observe | Control |
| --- | --- | --- | --- |
| Event-to-calcium transformation | Number or spacing of source spikes | Calcium rise, decay and summation | Same calcium and optical settings |
| Indicator kinetics | Indicator decay constant | Fluorescence tail and temporal overlap | Same calcium transient and affinity |
| Saturation | Calcium jump or Hill affinity, in separate comparisons | Nonlinear fluorescence response | Same kinetics and gain |
| Temporal sampling | Frame rate | Missed peaks and frame spacing | Same neuronal stimulus, calcium and indicator |
| Bleaching | Laser above versus below 100% | Baseline drift and optical gain changes | Same neuronal activity and other optical settings |
| Observation noise | Fluorescence noise floor or photon noise | Frame-to-frame variability | Same calcium, gain and sampling |

For comparative experiments, begin with a noise-free condition, use a repeatable source protocol and allow sufficient recovery in model time. Repeat stochastic conditions and compare distributions rather than relying on a single trace. For a strict comparison, inspect the recorded calcium-driving events and calcium traces in both conditions. A change of indicator can change several model parameters; use a single override when testing a causal hypothesis about one parameter.

## Common pitfalls and how to explain them

| Symptom | Check |
| --- | --- |
| No updates | The selected neuronal source is running; imaging reports Receiving |
| Vm spikes but calcium does not rise | Correct channel, source event provenance, clamp mode and calcium amplitude |
| Calcium changes but fluorescence barely changes | Observation model, affinity, saturation, gain, frame rate and indicator kinetics |
| Fluorescence is much slower than Vm | Expected for a calcium kernel plus indicator kinetics; inspect both stages |
| ΔF/F₀ unavailable | Verify positive background-corrected resting reference and non-zero optical gain |
| Fluorescence drifts downward | Laser overdrive, bleaching history and normalisation reference |
| Trace looks clipped | Auto Range Y axis and trace visibility; compare numeric units |
| Repeated fluorescence values in sample CSV | Held values, not additional camera frames; use the frames CSV |
| Timing interrupted | Inspect source and metadata; do not interpolate missing activity as if acquired |

## Validation and sources

This page is source-reviewed, not a new experimental or numerical validation record. The models are didactic approximations and the indicator table has not been independently calibrated against biological measurements. Record the GUI/firmware version, source type, model parameters, stimulus, timing and noise settings for each investigation. In particular, verify source event counts, frame spacing, baseline behaviour and successful three-file export before using the results quantitatively.

Implementation references (reviewed commit): [imaging scope](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/features/imaging/scope.py), [slider units and overrides](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/features/imaging/controls.py), [indicator library](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/features/imaging/presets.py).

## What to read next

- [Concepts](concepts.md) and [Neuron Emulator](emulator-mode.md) for neuronal source dynamics.
- **Imaging → Tutorial** in the GUI for guided activities on source connection, indicator choice, calcium, fluorescence, frame rate, noise and recording.
- [Calcium imaging analysis](../data-analysis/fluorescence-analysis.md) for analysis of saved observations.
- [Teaching Hub — Imaging simulation](../teaching-hub/lab-handouts/lab-04-imaging.md) for curriculum context; reconcile older instructions with the current controls described here.
