# Neuron Interface

Connect a physical Spikeling board, control the model neuron, observe its responses and save recordings for analysis. This workspace is designed for electrophysiology-style experiments with physical controls and electrical or optical inputs. It does not record from biological tissue.

## Applicability and prerequisites

This guide describes the V3 implementation for PCB v3.2 and the compatible desktop development source reviewed at commit `b8657ae6f069321f6cc683c34aa8d6272b151798`. V2.5 has a separate firmware implementation; in particular, its voltage-clamp solver and available controls must not be assumed equivalent. Older releases may have different labels, controls or recording formats. Local development changes made after the audited commit require a compatibility review before release.

Complete [Hardware setup](../quickstart/hardware-setup.md), [Install the GUI](../quickstart/install-gui.md) and [First experiment](../quickstart/first-experiment.md). A USB data cable and compatible firmware are sufficient for direct current injection. For electrical loopback, optical stimulation or a physical network, use the appropriate accessories described in [Controls and I/O](controls-and-io.md). Never connect the board to a biological preparation or connect two electrical outputs together.

**Evidence status:** source-reviewed operational guide. The example procedures below are proposed reproducible checks, not new measured results. Full parameter-space validation and compatibility across all hardware generations are not established by this page.

## Connect and inspect the workspace

![Neuron Interface screenshot showing live neuronal plots and controls](../assets/images/neuron-interface.png)

*Figure 1. Neuron Interface, existing project screenshot. This illustrates the layout at the time of capture; individual labels and controls may differ in newer builds. The screenshot is not an experimental validation record.*

1. Open **Spikeling → Neuron Interface**.
2. Select the serial port that belongs to the board. Close other applications using that port.
3. Press **Connect Spikeling** (or the equivalent Connect action in your version). Wait for live samples; selecting a port alone does not connect the board.
4. Open the right-hand parameter menu and the relevant panel: **Stimulus**, **Neuron**, **Pharmacology**, **Synapse 1** or **Synapse 2**.
5. Keep the required traces visible. If there are no live samples, follow [Troubleshooting](../quickstart/troubleshooting.md).

Before leaving an experiment, stop custom playback, return the relevant commands to a neutral condition, stop recording and confirm the save result. Use **Disconnect** before unplugging. An unexpected USB interruption may interrupt the acquisition even if the connection subsequently recovers; do not treat the recovered stream as uninterrupted evidence.

The LED and Buzzer controls change feedback, not the underlying neuronal equations. In V3, LED disables both onboard RGB indicators; the external optical stimulus is a separate output. Interpret their captions in the context of your version and verify the actual board state.

## Oscilloscope and traces

| Trace | Meaning | Units / interpretation |
| --- | --- | --- |
| Vm | Model membrane potential | mV; not the voltage measured at the TRS connector |
| Stimulus | Generated stimulus command/state | %; not a direct measurement of injected current or light intensity |
| Total current (CC) | Summed model input drive | a.u. (legacy model-current units) |
| Clamp Current (VC) | Reported model clamp current | nA in the audited V3 implementation |
| Synapse 1/2 Vm | Incoming presynaptic encoded voltage | mV; separate from postsynaptic Vm |
| Synapse 1/2 Input | Contribution of each synaptic pathway | Mode-dependent; consult the recording column units and model assumptions |
| Trigger | Recorded stimulus/protocol marker | Event/flag; not necessarily a physical spike or the optical PWM waveform |

Use the trace checkboxes to select what is visible. This does not select which channels are saved. The left voltage axis and right current axis have different meanings; the stimulus has its own scaling. Identify signals by name and units rather than colour, since colours can be customised. A flat trace may be a valid baseline. Change a known input to distinguish a stable model from a stopped stream.

### Board speed

The speed multiplier changes requested model-time progression, not just plot refresh. In the audited implementation the numerical integration interval is 0.1 ms, and the default speed is x0.05. At that setting the nominal wall-clock interval between steps is 2 ms. The requested speed does not guarantee measured throughput or uninterrupted telemetry. The hardware speed is limited separately from the emulator.

Keep speed fixed when comparing trials. Use the recorded model time, acquisition metadata and quality checks for firing-rate and kinetic analysis, rather than a stopwatch or plot refresh interval. See [Concepts](concepts.md) and [Recording and export](recording-and-export.md).

## Physical and GUI control ownership

A slider paired with an enable toggle is an alternative command source. Enabling the toggle activates GUI control; disabling it restores the physical potentiometer where one exists, or the built-in default for controls without a corresponding knob. The displayed inactive slider value is not proof of the effective physical input. Before returning ownership, bring the physical knob to a suitable position. For a toggle without a physical equivalent, record the default and the active setting separately.

Custom stimulus playback takes precedence over periodic amplitude and frequency controls. Do not change several inputs at once when testing a hypothesis.

## Neuron presets

With the board connected, use **Neuron Type** to choose a built-in model, such as Tonic Spiking, Tonic Bursting or Spike Frequency Adaptation. At `2f6d4c7`, the user selection dispatches the preset immediately; a separate Apply button is not required. The controller does not dispatch a preset while the serial port is closed. Confirm the effective mode and response before interpreting the trace. Older releases may require Apply. See the [selection binding](https://github.com/OpenSourceNeuro/Spikeling/blob/2f6d4c7/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/navigation.py) and [controller](https://github.com/OpenSourceNeuro/Spikeling/blob/2f6d4c7/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/features/neuron_interface/page.py) for this targeted update to the original source review.

Use **Browse** to import a compatible custom neuron CSV created in Neuron Generator. A custom file can change intrinsic parameters and photoreceptor or synaptic defaults. Keep the source file with the experiment, inspect the current settings and do not assume a preset name fully defines the model. If import is rejected, verify the previously active mode before continuing. Use compatible parameter ranges; do not bypass input validation.

Compare modes under the same current and other inputs. Distinct responses demonstrate model-dependent excitability, not identification of an actual biological cell type. See [Concepts](concepts.md).

## Neuron — current clamp (CC)

In CC, the Patch command sets direct model-current injection. Other inputs can contribute to the total drive independently. Use the **CC/VC** selector to choose CC.

| Control | Operation |
| --- | --- |
| Patch toggle | Select GUI injection rather than the physical Patch knob |
| Injected Current | Signed model-current command; audited slider range −100 to +100 a.u., default 0 |
| Physical Patch knob | With GUI Patch disabled, centre for approximately zero direct injection; anticlockwise decreases, clockwise increases the command |
| External Current-In | Separate analogue input for compatible electrical stimulus; the signed command is decoded relative to its electrical reference |

1. Select Tonic Spiking and CC. Minimise noise, light and synaptic input and disable custom playback.
2. Centre the physical Patch knob. Enable Patch and set Injected Current to zero.
3. Apply a small negative command and observe the change in Vm. Return to zero.
4. Apply a small positive command, then gradually increase until spikes appear. Hold the command constant for a recorded observation window.
5. Return to zero and disable Patch only when the physical knob is in an appropriate position.

Expected observations include hyperpolarisation, depolarisation and, at sufficient drive, spiking. Sustained activity and adaptation depend on the preset and initial state. A centred Patch knob is not proof of zero total current: inspect the other input pathways. For quantitative protocols see [Excitability and threshold](../experiments/excitability-and-threshold.md).

## Neuron — voltage clamp (VC)

![Voltage clamp screenshot showing model voltage and clamp current](../assets/images/voltage-clamp.png)

*Figure 2. Existing project screenshot of the voltage-clamp interface. The displayed curves illustrate the workspace, not a measured biological recording or a new numerical validation.*

In VC, the primary control is a voltage command; the model computes the membrane response and clamp current. The displayed Vm is not necessarily identical to the command. Finite access resistance and the selected solver may produce deviations. Compare command, actual Vm and reported clamp current separately.

| Control | Operation |
| --- | --- |
| CC/VC selector | Select VC; verify the current axis changes to clamp current (nA) in compatible V3 builds |
| Patch toggle | Choose GUI holding-voltage command rather than the physical knob |
| Holding Voltage | Audited range −110 to +30 mV, default −70 mV |
| Membrane model | Passive: leak and capacitive response; Active: includes voltage-dependent model currents |
| Current-In / custom voltage protocol | Additional command variation according to the active firmware and playback implementation |

1. Remove unrelated inputs, stop playback and clear virtual drugs. Select VC and the **Passive** membrane model.
2. Enable Patch, establish a holding voltage (for example −70 mV) and wait for settling.
3. Change the holding command by a small amount (for example to −60 mV), observe Vm and clamp current, and return to the original command.
4. Repeat with the **Active** model, keeping the command history and other settings comparable.
5. Record the model selection, voltage command, observed Vm and current. Stop recording before switching clamp mode.
6. Return to the initial holding condition, then return to CC with neutral current and suitable physical settings.

Expected qualitative behaviour: the passive model produces a transient associated with capacitance and a steady component associated with leak. Active VC may include additional voltage-dependent current. The sign of clamp current depends on the solver convention; consult the relevant model reference before interpreting inward/outward current. Do not assume that CC Izhikevich spike resets also describe VC. Some virtual drugs or conductance combinations are unsupported in particular VC models; check compatibility before interpretation. This is a simulated clamp, not a physical biological voltage-clamp amplifier.

See [Patch-clamp-style labs](../experiments/patch-clamp-style-labs.md) for experimental context. Detailed solver equations and validation belong in the firmware and experimental documentation.

## Stimulus panel

### Periodic stimulus

Enable the amplitude or frequency toggle before modifying its value. Amplitude is a signed percentage command; frequency describes the nominal stimulus cycles per model-time second (the displayed integer is a rounded conversion from the control position). The physical repetition rate changes with board speed. Check actual periods in the recorded waveform for quantitative work.

For electrical stimulation, connect **Stimulus Output → Current-In** with a compatible TRS cable. Begin with a neutral stimulus and permit Current-In to establish its reference before applying a command. In V3, the same external input has different roles in CC and VC. For optical stimulation, use a compatible LED cable at Stimulus Output, positioned over the photodiode. Only positive optical commands produce light; negative electrical commands remain possible. See [Controls and I/O](controls-and-io.md).

Enable one override at a time, change strength or frequency and inspect both Stimulus and Vm/current. A changing Stimulus trace alone does not demonstrate delivery to the neuron. Stop the stimulus and restore neutral physical settings before disabling overrides.

### Custom stimulus

1. Create and preview the desired protocol in **Stimulus Generator**, then save a compatible CSV.
2. In Neuron Interface, open **Stimulus → Custom Stimulus**, use **Load** and inspect the preview.
3. Confirm the clamp mode and protocol units. Set the number of loops deliberately.
4. Start the recording if required, then enable **Apply Stimulus**. Observe the actual live traces, not just the preview.
5. Monitor completion; disable Apply Stimulus to stop early. Playback takes precedence over periodic controls. On completion, physical stimulus controls may resume, so keep their settings appropriate.
6. Verify that the recording includes the intended repetitions and event/step markers; interrupted or timed-out playback must not be treated as a completed trial.

Compatible voltage-step protocols have additional command-voltage confirmation and timing information. Preserve these columns and their metadata rather than treating the stimulus percentage as a direct voltage measurement. Do not infer the voltage protocol file schema from a generic current-stimulus CSV; use the generator for the selected mode. D6 will document the analysis recipes and supported file schemas in detail.

## Neuron — noise and photoreceptor

| Control | Role | What to compare |
| --- | --- | --- |
| Noise | Adjustable Gaussian model-current fluctuations | Total current variability and spike timing at fixed mean command |
| Photogain | Signed sensitivity to light | Responses to the same illumination at positive, zero and negative gain |
| Decay | Coefficient shaping adaptation during illumination | Initial versus sustained response |
| Recovery | Coefficient shaping return of sensitivity | Responses after different dark intervals |

Enable each relevant toggle before editing it. In the audited V3 GUI, disabling Photogain restores the physical gain knob; disabling Decay or Recovery restores its built-in default. These displayed coefficients are model parameters, not directly measured biological time constants. The audited default decay and recovery values are 0.001 and 0.025 respectively. Use consistent geometry and ambient illumination; isolate the optical contribution by setting the other pathways to a controlled baseline.

For a noise demonstration, choose an input just below reliable spiking, vary noise alone and repeat the trial. A single stochastic event is not evidence of a change in mean input. For optical adaptation, use the same light pulse twice and compare peak and late responses at fixed gain. Avoid interpreting illumination intensity as a calibrated irradiance unless an independent calibration exists.

## Synapse 1 and Synapse 2

Each synapse has separate controls. For hardware experiments connect a compatible presynaptic source to the receiving synapse input. Display that synapse's Vm and Input traces along with postsynaptic Vm. A presynaptic voltage waveform and a detected digital event are distinct signals.

| Control | Operation |
| --- | --- |
| Gain | Enable to override the physical gain knob; positive/negative gain in the baseline current-based model is excitatory/inhibitory |
| Decay | Enable to change the persistence of the synaptic current; defaults in the audited V3 GUI are 0.995 (Synapse 1) and 0.990 (Synapse 2) |
| STP mode | Off, Facilitation, Depression or Combined |
| Advanced STP Settings | Resting utilisation and relevant facilitation/recovery time constants |
| Reset STP State | Clear accumulated STP history without replacing selected parameters |
| Probabilistic Release | Enable to set release probability |
| Advanced Release Settings | Release site count and shared random seed |

For the baseline current-based synapse, an event increases or decreases the synaptic current according to signed gain; decay attenuates the contribution over model steps. A decay coefficient is not itself a time constant in ms. Conductance-based pharmacology changes the interpretation: current depends on membrane voltage and receptor reversal potential, not only gain sign.

### Short-term plasticity (STP)

1. Use a repeated, reproducible presynaptic spike train and choose a non-zero fixed gain. Disable probabilistic release and drugs for this comparison.
2. Start with **Off**, record responses and note the presynaptic event times.
3. Select Facilitation, Depression or Combined. Open Advanced STP Settings and record utilisation and the active time constants (ms). In the audited editor, utilisation is 0.001–1 and active time constants are 1–60000 ms.
4. Reset STP State before repeating a comparable train. Compare synaptic peak responses, not just the postsynaptic firing rate.
5. Restore Off when finished. Repeat independently for the second synapse if required.

Facilitation can increase successive responses; depression can decrease them; the combined result depends on interval, utilisation and recovery. Overlapping synaptic tails can bias peak comparisons. The baseline and repeated input must be matched before interpreting a change as plasticity.

### Probabilistic release

1. Keep the presynaptic train and gain fixed. Begin with STP Off and no virtual drugs.
2. Enable **Probabilistic Release** on the selected synapse. The audited slider represents probability 0.01–1.00 (displayed as a fraction); its initial enabled value is 0.35.
3. In Advanced Release Settings, specify the site count (1–128) and record the random seed (0–4294967295). The seed is shared across the two synapses in the audited implementation; site count and probability are independently configured.
4. Record repeated trials and compare the distribution of synaptic responses, including failures. Do not infer the probability from one event.
5. Disable the override to restore default release behaviour. Repeat with STP enabled only after understanding each effect separately.

The site count describes opportunities in the numerical release model, not a measured number of synaptic vesicles or anatomical release sites. Reproducible random sequences also depend on initial state and event ordering; recording a seed alone is insufficient to guarantee identical trials.

## Pharmacology

The Pharmacology panel applies virtual drugs to intrinsic excitability or synaptic transmission. These are numerical perturbations of a model, not laboratory drug administration. Use concentration units from the corresponding GUI control. The following ranges are from the audited slider conversion; they are not biological dosing recommendations or a validated concentration-response matrix.

| Virtual drug | Model target / interpretation | Audited GUI range |
| --- | --- | --- |
| TTX | Sodium availability / excitability | 0–100 nM |
| TEA | Potassium-related excitability | 0–10 mM |
| 4-AP | A-type potassium-related excitability | 0–10 mM |
| Apamin | SK-related adaptation | 0–100 nM |
| NBQX | AMPA-mediated excitatory transmission | 0–10 µM |
| APV | NMDA-mediated transmission where enabled | 0–100 µM |
| Gabazine | GABA-A-mediated inhibition | 0–10 µM |
| ω-GVIA | Presynaptic calcium-dependent release model | 0–100 nM |

Use the relevant toggle to enable a drug before adjusting concentration. For receptor or release experiments verify the active synaptic model and relevant receptor pathway. A drug may produce no visible change when its target pathway is absent or not active. The intrinsic CC implementation uses a pharmacology-aware spike-event pathway; do not identify a failed upstroke as a verified action potential merely because it crosses a display threshold.

A minimal comparison consists of a baseline recording, one virtual intervention under the same stimulus, and a recovery/control recording after disabling that intervention. Use **Clear all drugs** to reset all virtual drug concentrations. Confirm the actual state before recording again. Keep clamp mode, membrane model, presynaptic drive, STP and release settings fixed unless they are the variables being investigated. Analyse repeated trials when effects are stochastic. Do not extrapolate model drug-response parameters to actual biological preparations.

## Record and reopen

1. Ensure valid live samples and set the intended clamp mode before starting.
2. Under **Data Recording**, enter a unique filename without a directory path. The `.csv` extension is added automatically. **Open folder** opens the portable `Data/Recordings/` directory; it is not a folder selector in the audited implementation.
3. Press Record, capture baseline and intervention, then press the same button to stop. Wait for the Saved status; investigate any save error before leaving the workspace.
4. Preserve the CSV together with its matching `.metadata.json` sidecar. Do not rename or edit only one member of the pair when sharing or archiving a recording.
5. Open the CSV in **Spikeling → Data Analysis** and inspect trace labels, timebase, sample count and event markers. Retain the original recording unchanged.

The audited board recorder exports `Time (ms)`, `Spikeling Vm (mV)`, `Stimulus (%)`, mode-dependent current and synapse fields, and `Trigger`. Compatible VC recordings may also include `Command voltage (mV)` and scheduled-step/loop information. The time column is constructed from sample index and the model sample interval; it is not a measured wall-clock timestamp. A valid-looking time column alone cannot establish that no samples were lost. The sidecar contains acquisition and settings information and a checksum linking it to the CSV. See [Recording and export](recording-and-export.md).

## Quality checks and limitations

| Check | Expected observation / action |
| --- | --- |
| Connection | Valid updating samples, not merely an enumerated serial port |
| Baseline | Known clamp mode, preset and effective input sources |
| CC polarity | Negative/positive input changes Vm in the expected direction for the selected baseline model |
| VC command | Observe command, actual voltage and clamp current separately |
| Stimulus routing | Verify a delivered response; the stimulus preview is not delivery evidence |
| Synapse | Verify presynaptic events and the receiving input trace |
| Plasticity / release | Match event sequence and initial state; repeat stochastic trials |
| Pharmacology | Confirm the target pathway and compare with a drug-free control |
| Recording | Saved status, correct file pair, appropriate units and model-time interval |

If a result differs from the prediction, isolate one input at a time and use [Troubleshooting](../quickstart/troubleshooting.md). Do not use a reset or firmware reflash as the first response to an unexpected but valid model behaviour. If reproducing a previous experiment, record board revision, firmware commit, application commit, speed, preset, clamp mode, membrane model, effective control sources, protocol file, synaptic and drug settings, data files and observed result.

## In-application tutorials

Use **Spikeling → Tutorial** for short guided activities. The audited catalogue includes connection and basic controls, neuron modes, CC and VC, periodic and custom stimuli, noise, photoreception, synapses, STP, probabilistic release, virtual intrinsic/synaptic drugs and recording. Some steps use application-state checks; others require manual observation. Follow the actual controls in your version where an older tutorial label differs from the application. Tutorial completion does not establish scientific validation.

## Validation and sources

The operational controls and ranges above were reviewed against the following immutable source references:

- [Neuron Interface controls](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/features/neuron_interface/page.py) and [live scope / recorder](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/features/neuron_interface/scope.py).
- [STP controls](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/features/neuron_interface/short_term_plasticity.py) and [release settings](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/features/neuron_interface/probabilistic_release.py).
- [Tutorial definitions](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/features/tutorials/interface.py).
- [V3 firmware](https://github.com/OpenSourceNeuro/Spikeling/tree/b8657ae6f069321f6cc683c34aa8d6272b151798/Firmware/Spikeling_V3) and [shared speed model](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/speed_model.py).
- Original project: [Spikeling publication](https://doi.org/10.1371/journal.pbio.2006760); model background: [Izhikevich (2003)](https://doi.org/10.1109/TNN.2003.820440).

No new board experiment or numerical benchmark accompanies this page. Before publication, reconcile the source reference and control labels with the final GUI/firmware release and attach relevant acceptance records. Use the [documentation style guide](../community/documentation-style-guide.md) for evidence status and provenance.

## Related pages

[Concepts](concepts.md) · [Device overview](device-overview.md) · [Controls and I/O](controls-and-io.md) · [GUI overview](gui-overview.md) · [Neuron Emulator](emulator-mode.md) · [Recording and export](recording-and-export.md) · [Data analysis](../data-analysis/index.md)
