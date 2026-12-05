# Extracellular recording simulation

Explore how neuronal activity, electrode geometry, noise, referencing and event detection determine a simulated extracellular recording. The Scope provides four virtual electrode contacts (E1–E4) driven by a physical Spikeling or the Neuron Emulator. It does **not** acquire voltages from electrodes in biological tissue.

!!! info "Applicability and evidence"
    This guide is source-reviewed against the development GUI at commit `b8657ae6f069321f6cc683c34aa8d6272b151798` on `dev_max`. The published release and local experimental branches may differ. The operational instructions below describe the template and gated dV/dt paths present in that Scope. Source–sink and biological spatial-field work is discussed separately as research/development, not as an available validated teaching feature. The exercises require local reproduction before being labelled experimentally validated.

## What can be explored

- How one neuronal source produces different amplitudes at four contacts.
- How reference choice, filtering and noise alter the observation of the same neuronal activity.
- How a detection recipe changes the number and timing of detected events.
- Why detected events, waveform launches and source spikes are different quantities.
- How to preserve broadband observations and repeat analysis without rerunning the simulation.

Before starting, read [Neuronal concepts](concepts.md) and either [Neuron Interface](neuron-interface.md) or [Neuron Emulator](emulator-mode.md).

<figure markdown="span">
  ![Extracellular Scope with four electrode traces and acquisition controls](../assets/images/extracellular-scope.png)
  <figcaption>Extracellular Scope in the development desktop GUI. The screenshot illustrates the layout; controls and defaults may differ between versions. It is not a validated recording.</figcaption>
</figure>

## Connect a neuronal source

1. Open **Spikeling → Neuron Interface** and connect a physical board, or open **Spikeling → Neuron Emulator** and start the emulator.
2. Select current clamp (CC), establish a stable baseline, and elicit repeatable spikes using the Patch control. For an introductory experiment, use only the main neuron, with noise and unnecessary inputs minimised.
3. Open **Extracellular → Scope**. Select the corresponding hardware or emulator source, then activate the Scope connection control. Connecting the Scope does not itself start the board or emulator.
4. Check the acquisition status and confirm that the four contact traces update. Adjust the visible range if the signals are too small to inspect.
5. Keep the neuronal source running while changing the extracellular observation settings. Stop the recording before stopping the source; wait for saving to complete.

The main neuron and two auxiliary or incoming synaptic Vm channels are potential source observations. The emulator's auxiliary connection settings determine whether the auxiliary cells are running. Do not treat an inactive or disconnected channel as evidence of a silent biological neuron.

In the audited implementation, clamping the main neuron suppresses inferred waveform launches from its voltage. This is a reduced spike-driven model, not an extracellular model of every current flowing in voltage clamp.

## Signal stages and clocks

```mermaid
graph TD
    A[Neuronal Vm and source event evidence] --> B[Inferred waveform launches]
    B --> C[Template or gated derivative and geometry]
    C --> D[Four contact voltages plus noise]
    D --> E[Synthetic broadband]
    E --> F[Optional common average reference]
    F --> G[Optional causal bandpass]
    G --> H[Processed contacts]
    H --> I[Threshold crossings and grouped detections]
    E --> J[Versioned session]
    H --> J
    I --> J
    A --> J
    J --> K[Offline analysis with a new recipe]
```

The broadband stream is synthetic voltage in µV **after** the source projection and noise generation but **before** referencing and filtering. It is not a noiseless neural signal. The processed stream is the result of the live reference and filter recipe. Selecting a display stage does not change the underlying source or turn broadband into processed data.

| Quantity | Meaning |
| --- | --- |
| Neuronal Vm | Model voltage in mV |
| Contact voltage | Simulated extracellular potential in µV |
| Model step | 0.1 ms nominal |
| Nominal model sampling rate | 10 kHz |
| Emulator clock | Model ticks or derived simulation timestamps |
| Hardware clock | Nominal model time based on accepted input; upstream losses are not fully observable |

A speed multiplier changes progression relative to wall-clock time, not the nominal 10 kHz model sampling grid. A contiguous accepted-row index is not proof of uninterrupted hardware telemetry. Keep discontinuities and source clock provenance when comparing time intervals.

## Waveform generation

The extracellular waveform is not an attenuated copy of intracellular Vm. Two reduced teaching modes are present in the audited Scope:

| Waveform mode | Construction | Interpretation |
| --- | --- | --- |
| Template | Negative-first biphasic waveform launched on inferred neuronal events | Controlled, repeatable waveform shape |
| Gated dV/dt | Smoothed voltage derivative gated around inferred events | Illustrates how voltage dynamics can affect a proxy waveform |

Both modes infer launches from upward Vm crossings at −20 mV, subject to a 3 ms per-source refractory interval. Native emulator spike evidence, when available, is separately preserved; it is not substituted for the launch detector in this Scope implementation. A launch is not a measured biological action potential. Neither mode computes complete transmembrane currents, tissue conductivity or electrode impedance.

### Distance-dependent projection

The current coordinate-based projection uses a reduced positive gain law:

$$
 g_{ik}=G_i\left(\frac{d_{\mathrm{ref}}}{\max(d_{ik},d_{\min})}\right)^\alpha.
$$

Here $i$ denotes the source, $k$ the contact, $d_{ik}$ the three-dimensional source-to-contact distance, and $G_i$ a relative source gain. The audited coordinate-based path uses a reference distance of 25 µm, minimum distance of 5 µm, and clips the gain to 0–6. The default spatial fall-off exponent $\alpha$ is 1.2. The older compatibility geometry paths should not be assumed to have exactly the same numerical gain law.

For fixed source activity and geometry the clean contact voltage is a weighted sum of the source waveforms. The gain law changes amplitude, not the shape of an isolated template waveform at each contact. Mixtures of multiple sources can nevertheless change observed shape.

!!! note "Model limitation"
    An inverse-distance amplitude law is a pedagogical approximation. It does not account for source–sink cancellation, morphology-dependent waveform polarity, anisotropy, tissue boundaries or a physical electrode transfer function.

## Tetrode geometry

Open the tetrode geometry editor from the Scope. It represents the main neuron, two auxiliary source positions, and four contacts of a virtual tetrode.

- Move the tetrode or a neuronal source in the scene; use coordinate controls for precise positions and depth.
- Adjust contact spacing and tetrode orientation using the available geometry controls.
- Inspect the three-dimensional source-to-contact distances, not only the two-dimensional projection.
- Confirm the geometry has propagated to the Scope and observe the resulting contact amplitudes. Preserve the coordinates and orientation with the recording or laboratory notes.

The editor's geometry view is not a reconstruction of actual tissue. Keep geometry fixed during a reference or detection comparison. When investigating position, change one coordinate or orientation at a time and keep the input waveform and processing recipe constant.

### Source–sink geometry and biological spatial fields (development)

A more physical model represents extracellular voltage as a sum of contributions from transmembrane current sources and sinks. In an infinite homogeneous isotropic conductor, a point-source approximation is

$$
 \phi(\mathbf r,t)=\frac{1}{4\pi\sigma}\sum_j\frac{I_j(t)}{|\mathbf r-\mathbf r_j|}.
$$

The expression uses SI units: current in A, distance in m, conductivity in S/m and voltage in V. It illustrates why polarity and waveform shape can vary with orientation and why spatially separated currents can cancel. It is a conceptual reference, **not** the live distance-gain equation above.

The audited repository also contains `spatial_bank.py`, a reader for a versioned spatial extracellular action potential field. It converts world contact positions to a cell coordinate frame, interpolates the voltage field on a spatial grid and rejects positions outside supported cells. It checks manifest identity, hashes, units, reference, sample rate and approval status. The reader is retained for model-independent regression tests. The former provisional morphology-derived Hay/ModelDB bank workflow has been retired; no such bank is packaged or connected to the live Scope. Do not substitute an unverified field or extrapolate beyond its support.

The source–sink practical and morphology-derived bank are being developed separately. Their eventual user instructions must specify model provenance, validation, supported poses, licensing and release availability; no numerical acceptance claim for those branches is made here.

## Noise and interference

Enable the corresponding manual adjustment to change a parameter; disabling it restores its default.

| Control | Default | Effect |
| --- | ---: | --- |
| Spatial fall-off | 1.2 | Dimensionless distance exponent |
| Independent contact noise | 2 µV | Gaussian standard deviation, drawn independently for each contact |
| Shared noise | 2 µV | Gaussian standard deviation, common to all contacts at each sample |
| 50 Hz pickup | 0 µV | Peak amplitude of sinusoidal interference |

The equal pickup option applies the same 50 Hz waveform to all contacts. Unequal pickup uses relative amplitudes 1, 0.75, 0.5 and 0.25 for E1–E4; the entered amplitude is the E1 peak. Noise is added before referencing and filtering. Independent draws are not guaranteed to repeat between acquisitions. To compare recipes on identical noise, record once and reprocess the saved broadband data.

## Referencing and filtering

### Common average reference (CAR)

The Scope's CAR option subtracts the mean of all four contact voltages at each time sample:

$$
 x'_k(t)=x_k(t)-\frac{1}{4}\sum_{j=1}^{4}x_j(t).
$$

A shared additive signal cancels exactly under ideal arithmetic, but shared **neural** signal cancels too. The residual is a spatial contrast, not the original contact voltage. For example, four equal −40 µV samples become four zeros; samples of −80, −40, −20 and 0 µV become −45, −5, +15 and +35 µV. The positive residuals do not imply that the underlying source changed polarity.

### Bandpass

| Preset | Frequency limits (Hz, model time) | Use |
| --- | --- | --- |
| Spike band | 300–3,000 | Inspect relatively fast extracellular events |
| Wide band | 100–4,750 | Retain a wider frequency range |
| Low band | 1–300 | Inspect slower signal components |
| Off | No bandpass | Inspect referenced or unreferenced broadband-like traces |
| Custom | User-defined | Deliberate processing comparison |

The filter is causal and uses a Butterworth bandpass implemented as second-order sections. A custom filter must satisfy $0<f_{\mathrm{low}}<f_{\mathrm{high}}<5000$ Hz at the nominal 10 kHz sampling rate. Check the applied filter status; invalid entries are not valid experimental settings. Bypassing the filter does not bypass CAR.

Causal filtering can shift peaks, change amplitude and generate transient responses. The implementation excludes settling samples from detection when required; do not compare transient boundary samples as if they were stable responses.

### Display stage

Use the trace-stage selector to view processed contacts, broadband contacts, or an overlay (broadband dashed). Compare stages on compatible y-axis ranges. A change of display range is not a change in signal amplitude, and the detector remains associated with the processed stage rather than the displayed broadband trace.

## Event detection

The default extracellular detection threshold is −15 µV. Enter a finite negative value. The live detector identifies **downward crossings** of the processed trace through the threshold, with a 0.6 ms per-contact refractory interval. Crossings are grouped into multichannel events using a 0.4 ms window anchored to the first accepted crossing of each group.

| Evidence | Meaning |
| --- | --- |
| Native model spike | Source event supplied by the emulator where available |
| Waveform launch | Inferred event used to generate a synthetic waveform |
| Contact crossing | One contact passes the detection rule |
| Grouped detection | One or more contact crossings associated within the merge window |

Four contact crossings need not be four spikes. Conversely, two nearby source events can merge, or one waveform can produce multiple detections. Changing threshold, reference or filter changes the detector's operating conditions, not necessarily the neuronal firing rate. The default is a starting point, not a universal optimum. A more negative threshold may miss small waveforms; one nearer zero can admit noise.

## Record a session

Choose the versioned session recording format rather than the legacy processed CSV when you intend to compare offline recipes.

1. Establish a receiving Scope, select the waveform mode, geometry, noise, reference, filter and threshold.
2. In Data Recording, enter a unique filename. **Open folder** opens the portable `Data/Recordings/` directory.
3. Select the versioned session format, start recording, and confirm samples are being accepted.
4. Capture several repeatable events, including baseline. For a first experiment, keep all settings fixed during the capture.
5. Stop recording. Wait for the Saved status; saving and finalisation are separate from stopping acquisition.
6. Open the saved recording in the extracellular recording/analysis workspace. Select its `manifest.json` if using the file chooser. Inspect the acquisition summary before analysis.

### Versioned session versus legacy CSV

| Property | Versioned `.spikeling` directory | Legacy CSV |
| --- | --- | --- |
| Synthetic broadband before reference/filter | Preserved | Not preserved |
| Live processed traces | Preserved | Preserved |
| Source observations and model time | Preserved | Limited to exported columns |
| Timestamped event records and optional native truth | Preserved with provenance | Limited legacy evidence |
| Settings epochs and timing discontinuities | Preserved | Limited metadata |
| Independent offline reference/filter/detection | Supported from saved broadband | Cannot reconstruct discarded broadband |

The session format `spikeling.extracellular`, version 1.0, stores a manifest, binary NumPy streams and JSON/JSONL records. Preserve the complete directory, not just the manifest or a single array. The writer stages files in a `.partial` directory before final publication without replacing an existing target. If a session fails, keep any partial directory intact and note the error; do not rename it to imply a completed capture. Avoid closing the application while finalisation is in progress.

A settings epoch identifies acquisition settings applied to a span of samples; a segment identifies a continuous acquisition region. Some changes can be retained as epochs in a versioned session; source changes or interruptions can introduce boundaries or stop acquisition. Legacy recording can stop when processing settings change. Inspect the saved metadata rather than assuming a single recipe or uninterrupted model clock across the entire capture.

## Suggested investigations

### A — Distance and amplitude

Use one regularly spiking source, disable CAR and the bandpass, and set noise overrides to zero. Record a baseline geometry, then move the tetrode closer in a separate recording. Compare negative peak amplitudes across E1–E4 at matched source activity. Predict the result using the distance law, noting gain clipping and geometry. Restore the original geometry after the test.

### B — Referencing a common signal

Hold the source and geometry fixed, add shared noise or equal 50 Hz pickup, and record a broadband session. Compare unreferenced and CAR processed observations of the **same** accepted interval in offline analysis. Repeat with unequal hum pickup. Compare residual noise and neural peaks; explain why CAR may attenuate the spike as well as interference.

### C — Detection recipe

Record one broadband session containing small and large events. In offline analysis compare two negative thresholds at fixed reference and filtering, then compare reference choices at fixed threshold. Count grouped events and inspect individual contact crossings. Use native source evidence only where available and distinguish it from waveform launches. A difference in count is not evidence that the source fired differently.

## Troubleshooting

| Observation | Check |
| --- | --- |
| No samples | Start the selected source and connect Scope; check acquisition status |
| Flat trace | Source is spiking in CC; contact distances; display stage; y-axis range; CAR cancellation |
| Large background | Independent/shared noise and hum; reference and applied filter |
| Waveform changes after filter adjustment | Inspect broadband and exclude settling interval |
| No detection despite visible waveform | Negative threshold relative to processed amplitude, refractory and warm-up |
| Unexpectedly high detection count | Noise crossings, multiple contacts, merge window and separate source evidence |
| Recording cannot be reopened | Saved status, full session directory, manifest and file integrity |
| Timing interrupted | Inspect clock provenance and acquisition discontinuities; do not infer missing hardware samples from wall time alone |

See [Troubleshooting](../quickstart/troubleshooting.md) for connection and file issues.

## From simulation to analysis

Preserve the source type, GUI version, firmware (if applicable), geometry, waveform mode, acquisition clock, noise settings and processing recipe. Use [Extracellular analysis](../data-analysis/extracellular-analysis.md) for saved recording inspection and offline recipe comparison. The offline tools can apply alternative reference contacts, causal filtering and detection to stored broadband; they do not recover a biological spike train with certainty.

Continue with the [extracellular recording curriculum](../teaching-hub/modules/extracellular-recording.md) and [Recording and export](recording-and-export.md). Distinguish source-reviewed exercises from completed experimental acceptance.

## Implementation references

The operational values in this page are derived from the audited repository snapshot, particularly `features/extracellular/scope.py`, `page.py`, `tetrode_window.py`, `acquisition.py`, `recording_schema.py`, `session_writer.py`, `recording_page.py`, `offline_processing.py` and `spatial_bank.py` within the desktop GUI package. See the [audited source directory](https://github.com/OpenSourceNeuro/Spikeling/tree/b8657ae6f069321f6cc683c34aa8d6272b151798/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/features/extracellular). The scientific model discussion is explanatory, not an independent validation of these implementations.
