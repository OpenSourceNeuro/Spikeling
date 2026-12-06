# Neuron Emulator

The **Neuron Emulator** runs computational model neurons entirely in the desktop application. Use it to explore excitability, current and voltage clamp, sensory input and synaptic transmission without a physical board. The emulator can also supply neuronal activity to Imaging Simulation and Extracellular Scope.

## Applicability and prerequisites

- Desktop application with the Neuron Emulator workspace; see [Install the GUI](../quickstart/install-gui.md).
- No USB connection, serial driver, firmware upload or physical cables are required.
- A writable application `Data/Recordings/` directory is required to save recordings.
- This guide describes the development implementation reviewed at commit `b8657ae6f069321f6cc683c34aa8d6272b151798`. Older releases and newer local revisions may expose different controls.

Start with [Concepts](concepts.md) and the [first experiment](../quickstart/first-experiment.md). The [Neuron Interface](neuron-interface.md) explains the corresponding physical-board controls and shared scientific principles. The emulator is not a replacement for a biological preparation, nor a circuit-level simulation of the board.

<figure markdown="span">
  ![Neuron Emulator desktop workspace showing the live oscilloscope and parameter controls](../assets/images/neuron-emulator.png)
  <figcaption>Neuron Emulator — existing project screenshot. Layout, labels and theme may differ between application versions.</figcaption>
</figure>

## What emulator mode reproduces

| Feature | Emulator behaviour | Important difference from hardware |
| --- | --- | --- |
| Main neuron | Izhikevich-style CC dynamics, passive and active VC models | No physical input or output electronics |
| Patch, noise and photoreceptor | Software controls and model states | No physical potentiometers, measured light or ADC noise |
| Stimulus | Periodic waveform or custom CSV | Explicit virtual current and light routes |
| Synapses | Two auxiliary neurons feeding the main neuron | Fixed feed-forward topology, not arbitrary cabling |
| STP and release | History-dependent and stochastic synaptic models | Software state and pseudo-random draws |
| Pharmacology | Main-neuron intrinsic and synaptic model perturbations | Not biological drug application; auxiliary neurons use baseline dynamics |
| Recording | Model-step CSV and metadata | No serial packet transport in the recording path |

## How to start the emulator

1. Open **Spikeling → Neuron Emulator** in the left navigation.
2. Select **Start Spikeling Emulator**. A new session initialises the neuronal states, synaptic states, model clock and noise generator using the selected settings.
3. Enable **Vm** and the relevant current trace. Check that the time axis advances. A quiet baseline is a valid response.
4. Open the required parameter panel and change one variable at a time.
5. Stop an active recording and wait for the save status before selecting **Stop Spikeling Emulator**.

Stopping the emulator stops its live source for downstream Imaging and Extracellular consumers. Starting again creates a new model session, rather than continuing the previous numerical state. A failed recording save must be resolved before restarting; do not discard retained samples.

## Interface layout (what to look at first)

| Region | Purpose |
| --- | --- |
| Start/stop and speed controls | Run the software model and change requested model-time progression |
| Neuron mode selector | Select built-in or custom parameters for the main cell |
| Live oscilloscope | View main Vm, stimulus, total/clamp current, two auxiliary voltages and their synaptic currents |
| Parameter panels | Neuron, Stimulus, Pharmacology, Synapse 1/2 and Auxiliary Neuron 1/2 |
| Data Recording | Name, capture and save the current session's samples |

Use the trace checkboxes to select what to display. They are display controls, not switches for the underlying input pathways. Signal colours are configurable in Settings. Read the labels and units instead of relying on colour alone.

## Model time and speed

The baseline emulator uses a fixed numerical integration interval of $0.1\ \mathrm{ms}$. The speed selector controls the requested amount of model time per unit of elapsed wall-clock time, not the integration interval or the sampling interval in a saved emulator recording.

$$
s=\frac{\Delta t_{\mathrm{model}}}{\Delta t_{\mathrm{wall}}}
$$

| Speed setting | Nominal model time per wall-clock second |
| --- | ---: |
| x 0.05 (default) | 50 ms |
| x 0.1 | 100 ms |
| x 0.5 | 500 ms |
| x 1 | 1,000 ms |
| x 2 | 2,000 ms |

The audited emulator ladder offers x 0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1 and 2. The board has a separate, more restricted ladder; use a speed available on both for a comparison. The emulator schedules integration steps from measured elapsed time with fractional-step carry and a nominal 50 ms GUI timer. Long delays are capped, so requested speed is not guaranteed on an overloaded computer. Controls are sampled at the GUI update boundary, not continuously at every model step.

!!! important "Read the model clock"
    Calculate firing rates and response latencies from saved model time, not a stopwatch or the graphical refresh cadence. Slowing the emulator down does not change the intrinsic model time constants. For controlled comparisons, keep the speed fixed throughout a run.

### Numerical spike events and scientific limits

The corrected conventional CC emulator at `9c70f14`
identifies the spike event before applying the numerical
reset at +30 mV. A reset to a negative membrane voltage
therefore no longer suppresses the event flag.

Virtual synapses consume one event per spike-producing
model tick. Consecutive event ticks are processed separately,
rather than being merged by a sustained-level edge detector.
The corresponding presynaptic event recording channels
retain the individual event flags.

This correction improves agreement with the conventional
firmware reset-event definition, but does not establish
complete backend parity.

The fixed integration step is a numerical approximation.
Firing rate, event timing and firing-pattern classification
can depend on the integration method, timestep, initial
state and input protocol. Extreme custom parameter values
can also produce numerically extreme or unrealistic states.

The preset names describe intended firing-pattern examples,
not validated reproductions of every original published
protocol. See [Concepts](concepts.md) for the numerical
model and its interpretation limits.

## Neuron mode selection (model modes)

Select **Tonic Spiking** to begin. In the main-neuron panel at `2f6d4c7`, a user selection applies the preset directly; **Browse** imports and applies a compatible neuron CSV from the Neuron Generator or a saved preset. The two auxiliary-neuron panels retain separate Apply actions, including after browsing for a custom definition. Older main-neuron panels may also have an Apply button. Custom definitions can specify photoreceptor and synaptic defaults, not only the four Izhikevich parameters. See the [current emulator control bindings](https://github.com/OpenSourceNeuro/Spikeling/blob/2f6d4c7/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/features/emulator/controls.py).

The main cell and each auxiliary cell have independent mode selections. Applying a preset reinitialises the selected cell's numerical state and updates its associated default controls. Record the selected preset and all relevant input settings before comparing modes. See [Concepts](concepts.md) for the model equations and the distinction between spike detection, numerical reset and biological threshold.

## Neuron parameters (inputs and coupling)

### Patch clamp (direct current injection)

In **CC**, enable Patch and adjust **Injected Current (a.u.)**. In the audited GUI the range is −100 to +100, with default 0. Negative commands generally hyperpolarise the cell; positive commands can depolarise it and initiate spikes. Disabling Patch restores the software default; there is no physical knob to take over.

In **VC**, the Patch control is **Holding Voltage (mV)**, with range −110 to +30 mV and default −70 mV. Select **Passive** or **Active** to investigate leak/capacitive or voltage-dependent responses. The holding setting is not necessarily the actual voltage under clamp. A direct stimulus can add a voltage increment to the holding command; the audited solver input is bounded to −110 to +80 mV. Do not confuse that combined-command limit with the holding-slider range.

| Displayed quantity | CC | VC |
| --- | --- | --- |
| Main Vm | mV | mV |
| Main current | Total model drive, a.u. | Model clamp current, nA |
| Synaptic currents | a.u. | nA |
| Stimulus | % | % |

Follow the [Neuron Interface clamp explanation](neuron-interface.md) for experimental interpretation. Use separate files for different clamp modes or membrane models; changing these controls finalises an active emulator recording. The auxiliary neurons remain CC-style Izhikevich cells, even when the main neuron is clamped.

### Noise

Enable the main Noise control to introduce Gaussian current fluctuations. Auxiliary neurons have their own noise controls and separate draws. Set all three noise settings to zero for a controlled deterministic baseline. Equal displayed noise settings on main and auxiliary cells should not be assumed to produce equal numerical standard deviations: their conversions differ in the audited implementation.

Noise can alter spike timing and recruitment even with fixed mean input. Repeat trials to assess variability rather than interpreting a single response as a probability estimate.

## Stimulus parameters (waveform routing and settings)

### Enable/disable and route the stimulus: current vs light

The same generator waveform is available to the main cell and both connected auxiliary neurons. Each cell has separate current and light routing toggles. These can be selected independently. A waveform on the Stimulus trace is not proof that any particular neuron receives it.

| Route | What happens |
| --- | --- |
| Current, main CC | Adds virtual Current-In drive to Patch and other inputs |
| Current, main VC | Adds a voltage-command increment to the holding value |
| Current, auxiliary | Adds virtual current to that auxiliary cell |
| Light | Positive part of the waveform drives the corresponding photoreceptor model |
| Both off | Waveform can still be displayed; no direct or light input through those routes |

```mermaid
flowchart LR
    S[Shared stimulus waveform] --> C[Virtual Current-In conversion]
    S --> L[Positive light component]
    C --> R[Independent current route per cell]
    L --> P[Independent photoreceptor per cell]
    R --> N[Selected neuron]
    P --> N
```

Unlike the physical board, no electrical loopback cable or LED cable is necessary. For an isolated pathway experiment, enable only the intended route and disable the others.

### Frequency and strength

The periodic generator uses an approximately half-period square waveform. Strength is a signed percentage command, not current in amperes. Frequency is expressed in model-time Hz. A frequency change takes effect when the current cycle wraps. At default speed, apparent flash or pulse repetition per wall-clock second is much slower than the model frequency.

The virtual Current-In path deliberately mimics the V3 DAC span and ADC dead zone. In the audited implementation, stimulus magnitudes below 5% are set to zero; the electrical conversion then applies an additional 273-count dead zone. For a signed stimulus $S$ in percent, after the first threshold:

$$
q=\operatorname{sgn}(S)\max\left(0,\operatorname{round}\left(\frac{2047|S|}{100}\right)-273\right)
$$

The CC direct drive is $0.1q$ in legacy model-current units; the main VC route adds $70q/2047$ mV before command limiting. Consequently, a small non-zero stimulus can appear on the plot without producing an external-current response. These are numerical mappings, not calibration measurements of an electrical connector.

### Custom stimuli

1. Create a compatible waveform in Stimulus Generator and save it, or use a compatible CSV from `Data/Stimuli/`.
2. In the Stimulus panel, select **Load**. The audited importer requires a non-empty `Stim` column of finite integer values from −100 to +100. Preserve any supported step-schedule fields generated by the application.
3. Inspect the preview and enter a valid loop count. Select the intended current and/or light route for each cell.
4. With the emulator running, enable **Apply stimulus**. Periodic frequency and strength controls become unavailable during playback.
5. Observe the actual live waveform and response. Stop playback explicitly or let it finish; the periodic generator becomes available again. Check its settings before continuing.

Playback advances one CSV row per integration step (0.1 ms). The implementation conditions the command with a two-count hold deadband and first-order smoothing; the preview of the requested waveform is therefore not an exact measurement of the waveform used internally. A cycle-start trigger and supported scheduled-step information can accompany the recording. Do not assume arbitrary imported time or trigger columns determine playback timing.

### Photoreceptor (light pathway parameters)

Enable Light routing and the appropriate Photogain, Decay and Recovery controls. Positive light commands produce a photocurrent with sign set by gain; negative light commands are clipped to zero illumination rather than treated as negative photons.

The simplified adapting photoreceptor uses an availability state $A$ and signed gain $G$:

$$
I_{\mathrm{photo}}=0.01\max(0,S)GA.
$$

The decay control changes depletion during illumination, and recovery restores availability between responses. Treat these controls as model coefficients rather than calibrated physical rates. Compare responses to an identical repeated light waveform with different decay/recovery settings. The initial response, sustained response and response to a second flash are different measurements.

## Emulating networks (multi-unit coupling in the GUI)

### How the GUI represents a two-neuron network

The emulator has one main neuron and up to two independently configured auxiliary neurons. Each auxiliary feeds one corresponding synapse on the main cell. This is a convergent, feed-forward network; the workspace does not implement arbitrary recurrent wiring or a return connection from the main cell.

```mermaid
flowchart LR
    A1[Auxiliary neuron 1] --> S1[Synapse 1]
    A2[Auxiliary neuron 2] --> S2[Synapse 2]
    S1 --> M[Main neuron]
    S2 --> M
    I[Main Patch, noise and stimulus] --> M
    M --> O[Vm and current]
```

For each auxiliary cell, **Synapse main neuron** enables the virtual connection and allows its dynamics to advance. With the connection disabled, the audited runtime skips that auxiliary cell and reports zero on its presynaptic voltage and current channels; this is not a biological resting potential. On disconnection it clears the synaptic current and resets the associated STP configuration. Re-enabling a connection is not equivalent to restarting the entire emulator.

| Auxiliary control | Role |
| --- | --- |
| Neuron Mode / Browse / Apply | Select or import an independent intrinsic parameter set, then apply it to the auxiliary neuron |
| Synapse main neuron | Enables the auxiliary connection and associated controls |
| Patch / Injected Current | CC drive, −50 to +50 a.u. in the audited GUI |
| Noise | Independent current fluctuations |
| Apply Direct Current Stimulus | Routes the shared waveform as virtual current |
| Apply Light Stimulus | Routes the positive waveform to its own photoreceptor |
| Photogain, Decay, Recovery | Configure its light response when Light is enabled |

The receiving **Synapse 1** and **Synapse 2** panels control gain, decay, STP and probabilistic release. They are distinct from the auxiliary panels, which control the presynaptic cells.

### Step-by-step: create a simple two-neuron network

1. Start the emulator in CC. Select Tonic Spiking for the main cell and Auxiliary Neuron 1. Disable other inputs, virtual drugs and noise; choose STP Off and disable probabilistic release.
2. Enable **Synapse main neuron** in Auxiliary Neuron 1. Keep the receiving Synapse 1 gain at zero while establishing a presynaptic baseline.
3. Enable the auxiliary Patch control and gradually increase positive current until **Synapse 1 Vm** shows repetitive spiking. Display **Synapse 1 Input** and main **Vm**.
4. Enable receiving Synapse 1 Gain and increase it positively. Compare the synaptic current and main Vm with the zero-gain baseline. A non-zero synaptic current need not be sufficient to elicit a postsynaptic spike.
5. With a stable presynaptic drive, vary only the gain or its sign. For an inhibitory demonstration, first set the main neuron to sustained spiking and then apply negative gain. Observe reduced firing or delayed spikes where appropriate.
6. Return gains and drives to zero, or stop the emulator after saving the recording.

### What to teach with this

| Investigation | Vary | Keep fixed / measure |
| --- | --- | --- |
| Excitation or inhibition | Receiving gain sign and magnitude | Presynaptic train; postsynaptic Vm and firing rate |
| Temporal summation | Synaptic decay | Gain and comparable spike spacing; peak and residual current |
| Convergence | Enable the second auxiliary pathway | First pathway; compare single and combined responses |
| Indirect sensory drive | Route light only to an auxiliary | Main direct routes off; compare presynaptic and postsynaptic response |

### Short-term plasticity and probabilistic release

In the receiving synapse panels, start with STP Off and a constant presynaptic train. Compare Facilitation, Depression and Combined at the same gain; use **Advanced STP Settings** to edit utilisation and applicable time constants. **Reset STP State** clears accumulated changes without replacing chosen parameters. In the baseline current-based model the per-step synaptic decay factors default to 0.995 and 0.990 for Synapses 1 and 2. Larger decay factors retain more current between steps; they are not decay rates in inverse milliseconds.

Enable **Probabilistic Release** to change the per-site probability (0.01–1.00, default control value 0.35), with Advanced Release Settings for site count (1–128; default 4) and the shared unsigned 32-bit seed (default 20261028). The seed determines synaptic pseudo-random release, not the Gaussian current-noise generator. Use repeated comparable events and inspect synaptic currents, including failures, rather than counting postsynaptic spikes alone. Resetting STP is not a release RNG reset. Restarting with the same seed and identical noise-free input history is the appropriate starting point for deterministic release comparisons; live manual changes can still occur at different model times.

The shared [Neuron Interface guide](neuron-interface.md) explains the STP settings and virtual pharmacology targets in more detail.

## Pharmacology

The main-neuron Pharmacology panel provides the same eight virtual drug controls and concentration units as the Neuron Interface. Enable a drug, set its concentration, compare a stable baseline and intervention, then disable it or use Clear all drugs. These are numerical perturbations and not biological concentration-response measurements. Intrinsic effects apply to the main cell rather than the two auxiliary Izhikevich cells. Synaptic drug effects depend on active pathways; APV is associated with NMDA-related modelling, so do not equate its effect to nonspecific scaling of all synaptic input. Some CC-specific intrinsic mechanisms are not represented in VC; choose a supported model and document the limitation.

## Recording in emulator mode

1. With the emulator running, enter a new filename (without a folder path) under Data Recording. The `.csv` extension is added automatically.
2. **Open folder** opens the application's `Data/Recordings/` directory; it does not select a different output location.
3. Press **Record**, establish the baseline, apply the intervention, and press **Stop recording**. Wait for the Saved sample count. Do not change the clamp mode or membrane model during a recording.
4. Keep the CSV and matching `.metadata.json` together. Open the CSV in Neuron Data Analysis and check the timebase, units and response.

If saving fails, the emulator retains the samples and offers **Retry save**. Resolve permissions, storage or filename problems before starting a new session.

| CSV field or metadata | Interpretation |
| --- | --- |
| `Time (ms)` | Sample index × 0.1 ms, relative to recording start |
| `Spikeling Vm (mV)` | Main model's displayed voltage |
| `Stimulus (%)` | Generated/conditioned stimulus, not the net current |
| `Total Current Input (a.u.)` or `Clamp current (nA)` | Mode-dependent main current |
| Synapse 1/2 Vm and Input | Auxiliary voltage and receiving synaptic current |
| `Trigger` | Generator cycle-start marker |
| `Command current (a.u.)` or `Command voltage (mV)` | Patch plus direct input, or combined clamp setpoint |
| `Presynaptic events 1/2` | Rising-edge flags from connected auxiliary cells |
| Supported scheduled-step channels | Protocol step information, where generated |
| Metadata | Source `emulator`, timebase `emulator_integration_step`, settings at sample boundaries, sample count and CSV checksum |

A recording is a sequence of numerical model samples, not a series of USB packets. For comparison with a physical recording, match the neuron parameters, clamp mode, delivered input, event definition, timebase and analysis windows. Do not assume exact point-by-point equivalence, particularly with noise, external converters, optical inputs, different firmware versions or stochastic release.

## Using the emulator as an imaging or extracellular source

Start the emulator, select it as the source in [Imaging Simulation](fluorescence-imaging-sim.md) or [Extracellular simulation](extracellular-simulation.md), and start that workspace's acquisition. The source supplies batches of model samples and native activity information. The downstream observation model has its own controls and recording. A downstream plot is not a direct measurement of biological fluorescence or extracellular voltage. Keep the source running until its dependent recording is safely stopped.

## Common pitfalls

| Symptom | Check |
| --- | --- |
| No live data | Emulator started; Vm checkbox visible; wait for model time to advance |
| Stimulus visible but no response | Intended route enabled; magnitude outside the virtual dead zone; photogain non-zero for light |
| Auxiliary trace zero | Enable its connection before adjusting drive |
| Presynaptic spikes but no synaptic current | Correct receiving gain, STP state, release probability and blockers |
| No postsynaptic spikes | Synaptic current may be subthreshold; inspect Vm and current rather than increasing every parameter |
| Unexpected current units | CC versus VC; do not combine nA and a.u. |
| Different repeated responses | Noise, release seed, input history and timing of manual changes |
| Slow display | Reduce requested speed, close other intensive applications and check model time |
| Cannot save | Check the filename and writable data directory; use Retry save if samples are retained |

See [Troubleshooting](../quickstart/troubleshooting.md) for application-wide diagnostics.

## Suggested classroom workflow (5–10 minutes)

Use the short in-app tutorials **Start and use the emulator**, **Inject current in emulator current clamp (CC)** and **Save an emulator recording**. Then use the synaptic tutorials for a second experiment rather than combining every feature into one demonstration. Ask learners to predict a response, change one setting, record both conditions and explain deviations from their prediction.

## Validation and sources

This page is source-reviewed, not a new experimental acceptance record. The control implementation, integration loop, recording export and shared scientific model were reviewed at the commit stated above. Reproduce the [first experiment](../quickstart/first-experiment.md) and the network procedure before using them in a class. Record the application version, preset, clamp, inputs, speed, seed, recording and observed outcomes; retain failed as well as successful results. Hardware/emulator equivalence across all conditions has not been established by this documentation update.

- [Emulator controls](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/features/emulator/controls.py)
- [Emulator integration and recording](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/features/emulator/scope.py)
- [Numerical models](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/features/emulator/models.py)
- Izhikevich EM (2003). Simple model of spiking neurons. *IEEE Transactions on Neural Networks*, 14, 1569–1572. [doi:10.1109/TNN.2003.820440](https://doi.org/10.1109/TNN.2003.820440).

## What to read next

- [Neuron Interface](neuron-interface.md) and [Controls and I/O](controls-and-io.md) for physical counterparts.
- [Recording and export](recording-and-export.md) and [Data analysis](../data-analysis/index.md) for interpretation.
- [Synapses and inputs](../experiments/synapses-and-inputs.md) and [Network with two units](../experiments/network-two-units.md) for related investigations.
