# Common workflows

Use these short operational recipes to design and record a controlled investigation. They complement the individual workspace guides rather than replace the detailed [Experiments](../experiments/index.md) or [Teaching Hub](../teaching-hub/index.md) protocols.

!!! info "Applicability and validation"
    These workflows describe the development GUI at `b8657ae6f069321f6cc683c34aa8d6272b151798`. Physical features require compatible hardware and firmware; the numerical source and observation models are not biological measurements. Procedures are source-reviewed, not newly experimentally validated. Expected observations are hypotheses to test, not guaranteed outcomes. Record the versions actually used.

## Choose an investigation

| Scientific question | Workflow |
| --- | --- |
| Is the source ready and responsive? | 1 — Baseline |
| When does a neuron begin to fire? | 2 — Excitability |
| How does firing change during constant input? | 3 — Adaptation |
| How does firing rate depend on current? | 4 — F–I curve |
| How does membrane current depend on voltage? | 5 — Voltage clamp |
| How does stimulus shape affect response? | 6 — Electrical stimulation |
| What does variable input do near threshold? | 7 — Noise |
| How is light converted into neuronal input? | 8 — Optical stimulation |
| How do neurons influence one another? | 9 — Physical network; 10 — Emulator network |
| How does history or randomness affect transmission? | 11 — STP; 12 — Probabilistic release |
| What changes after a pharmacological perturbation? | 13 — Virtual pharmacology |
| What information survives optical observation? | 14 — Imaging kinetics; 15 — Frame rate |
| How does electrode position affect a signal? | 16 — Extracellular geometry |
| How does processing alter detection? | 17 — Offline comparison |
| How do I preserve and interpret results? | 18 — Record and analyse |

## Before each experiment

Use [Recording and export](recording-and-export.md) for the shared acquisition procedure. Set up a suitable baseline and decide which variable to change, what to measure and which conditions to hold fixed. For time-dependent experiments, define baseline, intervention and recovery windows in model time. Verify both the generated stimulus and the delivered drive, and record physical or virtual routing. Do not assume disabling a board override makes its physical control neutral.

Use a separate basename for each condition. Keep a laboratory record and all data companions. Compare repeated trials when noise or probabilistic release is enabled. Choose identical valid analysis windows and metric definitions across conditions. A saved plot alone is not a reproducible dataset.

## Workflow 1 — Connect, verify signal, and set a baseline

**Goal:** establish a responsive source. Follow [Hardware setup](../quickstart/hardware-setup.md) for a board or [Emulator mode](emulator-mode.md) for software only.

1. Connect the board manually and wait for telemetry, or start the emulator. Select CC and a suitable spiking preset such as Tonic Spiking.
2. Make Vm and total current visible. Reduce other drives: neutral patch current, no electrical stimulus input, controlled light, minimal noise and disconnected or zero-gain synapses. Clear virtual drugs.
3. Observe the baseline. Apply a small negative and then positive current, returning to neutral afterwards.

**Check:** Vm responds in the expected direction under controlled inputs. If it does not, check the selected mode, input ownership and total current before changing the neuron preset. A centred knob is not sufficient evidence of zero total drive.

## Workflow 2 — Find threshold and demonstrate excitability

**Goal:** investigate firing onset in CC, not a universal voltage threshold.

1. Start with the baseline from Workflow 1 and a fixed neuron mode.
2. Increase positive patch current in small steps; hold each step long enough in model time to observe the response. Include silent and firing conditions.
3. Reduce current again, and repeat with the same initial conditions.

**Measure:** first sustained firing, latency and firing rate at each current. Report the protocol and model-current units. A voltage detector threshold and the numerical spike reset criterion are not physiological initiation thresholds.

## Workflow 3 — Spike-frequency adaptation under constant drive

Select a preset designed to exhibit adaptation. Apply a reproducible suprathreshold current step and retain baseline and recovery. Confirm that total drive remains approximately constant during the measurement. Compare early and late interspike intervals or rates using explicitly defined model-time windows. Repeat at a second amplitude without changing the mode.

**Interpretation:** if intervals lengthen under constant input, the response is consistent with adaptation. If the firing rate does not decrease, report that observation; adaptation is parameter- and time-window-dependent.

## Workflow 4 — F–I curve (firing rate vs injected current)

1. Keep neuron mode, noise, other inputs and measurement windows fixed in CC.
2. Apply a series of patch-current levels or a compatible current-step protocol (see Workflow 6). Include a subthreshold reference and adequate recovery.
3. Save the command and response; compute the same rate metric at each level, separating early from steady-state rate when appropriate.
4. Plot rate in Hz against the actual defined model-current level in a.u. Use stimulus percentage as the independent variable only if that is what was controlled; do not relabel it as current in nA.

Compare across neuron modes only with a matched protocol. See [Excitability and threshold](../experiments/excitability-and-threshold.md).

## Workflow 5 — Voltage clamp and I–V relationships

**Goal:** compare model clamp current at specified command voltages. Use compatible V3 firmware or the emulator; see [Neuron Interface](neuron-interface.md) and [Emulator mode](emulator-mode.md).

1. Select VC, initially the Passive membrane model, and a suitable holding voltage. Minimise other inputs and clear virtual drugs.
2. Apply a defined sequence of voltage commands using the supported Patch or custom protocol controls. Record actual Vm, clamp current and command voltage where available. Do not use a raw stimulus percentage as a voltage without the documented conversion.
3. Measure transient and steady-state current in separate windows, after checking command onset and settling. Plot current (nA) against command voltage (mV).
4. Repeat with the Active membrane model using identical commands. Use separate recordings and compare current differences only after verifying alignment and units.

**Interpretation:** distinguish capacitive transients, steady-state current and active model contributions; a command is not identical to actual Vm. This is a model clamp experiment, not evidence of physical ion-channel currents in a preparation.

## Workflow 6 — Electrical stimulation: waveform, frequency and strength

**Board:** use a compatible TRS cable from **Stimulus Output** to **Current-In**, following [Controls and I/O](controls-and-io.md). Start with neutral stimulus and confirm safe compatible connections. **Emulator:** enable the direct-current stimulus route instead of connecting a cable.

Start in CC, with minimal other inputs. Use the built-in periodic waveform or load a compatible custom stimulus CSV and specify its loop count. Observe stimulus and total current together; a generated waveform is not proof that the input pathway receives it. At fixed frequency compare two strengths, then at fixed strength compare two frequencies. Preserve the protocol file and measure spike recruitment or latency in matched windows. Small commands can lie in the input dead zone; negative current and negative optical commands have different meanings.

## Workflow 7 — Noise near threshold (stochastic spiking)

Start with a fixed, nearly firing CC condition and no other varying inputs. Record a low-noise reference. Increase noise modestly while keeping the mean command unchanged. Repeat each condition and compare spike counts, rates and timing variability over equal model-time windows. Report the actual result: a change in noise does not guarantee a monotonic rate increase.

## Workflow 8 — Light stimulation (photoreceptor pathway)

For a physical board, connect a compatible LED cable to **Stimulus Output** and aim it at the onboard photodiode, or use a suitable external light source. For software, enable the light stimulus route and disable the direct current route to isolate photoreceptor input. Set a modest photo-gain; record responses to repeated light pulses. Reverse the gain sign in a separate condition, then compare decay/recovery settings while holding stimulus and gain fixed. Control ambient light for physical comparisons.

**Measure:** polarity, transient amplitude and recovery between pulses. Do not infer optical irradiance in physical units from the stimulus percentage.

## Workflow 9 — Two-unit network: Axon to Synapse

Following [Controls and I/O](controls-and-io.md), connect Axon Output on board A to Synapse 1 on compatible board B with a suitable TRS cable. Start with low receiving gain, matched board speeds and other inputs controlled. Drive A to spike and confirm presynaptic Vm and synaptic input on B. Compare positive and negative receiving gain in separate runs. Use a reproducible postsynaptic baseline (e.g. modest firing for inhibition). Check timing, synaptic current and B's response rather than counting indicator flashes alone.

See [Synapses and inputs](../experiments/synapses-and-inputs.md) and [Network with two units](../experiments/network-two-units.md).

## Workflow 10 — Emulator: build a network without cables

Start the emulator. In Auxiliary Neuron 1, enable **Synapse main neuron** before adjusting its patch drive. Choose a spiking preset and confirm auxiliary activity. Set the receiving Synapse 1 gain and decay to create an excitatory pathway. Add Auxiliary Neuron 2 with Synapse 2 and a negative receiving gain to investigate convergent excitation and inhibition. Use the same presynaptic drive across conditions. The network is feed-forward; this procedure does not create recurrent coupling.

## Workflow 11 — Short-term plasticity (STP)

Choose one supported synapse (physical or emulator) and disable probabilistic release and drugs for the initial comparison. Establish a repeatable presynaptic pair of spikes or train and a receiving gain that allows the synaptic response to be measured without excessive postsynaptic spiking. Record the static transmission reference, then choose facilitation, depression or combined STP in separate runs. Use advanced utilisation and time constants where required; reset STP state or provide a sufficient matched recovery interval between trials. Record presynaptic timing and synaptic input. Compare response increments above the pre-event residual, rather than confusing overlapping decay with plasticity. Report the paired-pulse ratio only when both increments are measurable and the first is non-zero. See the [Neuron Interface](neuron-interface.md) for STP controls.

## Workflow 12 — Probabilistic release

Keep a repeatable presynaptic protocol, fixed gain and decay, and initially disable STP and other noise. Record a reference with deterministic transmission, then enable probabilistic release for one synapse. Set probability and site count; record the shared seed. Capture many comparable events. Compare distributions of synaptic responses and failures, not just postsynaptic spike counts. Repeat with a different probability or site count while holding the other fixed. Distinguish stochastic release from stochastic neuronal firing. A release seed alone does not ensure identical noise or manual stimulus timing.

## Workflow 13 — Virtual pharmacology

Choose a reproducible CC or VC protocol and record the drug-free condition. Apply one supported virtual drug at a documented model concentration (for example TTX at 100 nM for a sodium-related perturbation); repeat the same protocol and measure the intended response. Clear drugs and establish a recovery control. Compare matched data in Neuron Data Analysis, using an aligned subtraction or other suitable metric. The model may require a relevant active pathway for a drug to affect the result. Do not interpret simulator concentrations as validated biological dose–response data or laboratory dosing instructions.

## Workflow 14 — Imaging: calcium and indicator kinetics

Use the [Imaging Simulation](fluorescence-imaging-sim.md) workspace with a running CC source and a repeatable spike train. Select an indicator and Hill observation, with known baseline, fixed frame rate and minimal observation noise. Record Vm, calcium and fluorescence. Repeat the same neuronal protocol with a different indicator or one overridden kinetic parameter. Keep optical gain, calcium dynamics and frame rate fixed for a comparison of indicator kinetics. Examine calcium-driving events, rise time, decay and response overlap using the independent frames CSV. An indicator preset changes more than one parameter; do not attribute its whole effect to affinity alone.

## Workflow 15 — Imaging: frame rate and optical measurement

Record a reference at the default 10 kHz model sampling setting, then repeat at a lower frame rate (for example 0.02 kHz = 20 Hz) with the same source and indicator. Compare independent frame counts, peak estimates and temporal resolution. Separately investigate optical gain or photobleaching while retaining the same frame rate. Use raw fluorescence and the documented model-baseline ΔF/F₀ calculation; do not count held values in the sample CSV as independent frames. Preserve all three files. Do not interpret a lower frame rate as slower underlying calcium dynamics.

## Workflow 16 — Extracellular geometry

Use the [Extracellular Scope](extracellular-simulation.md) with a repeatable neuronal source and the operational template mode. Start with reference and bandpass off to compare broadband waveforms, and set noise low or zero for an idealised demonstration. Record a first tetrode geometry, then change position or orientation while keeping the neuronal protocol fixed. Inspect all four contacts on comparable voltage scales. Save a versioned session for each geometry and compare waveform amplitudes and contact ratios with recorded positions. This tests the implemented distance-dependent projection, not a morphology-derived biological field unless that separate capability is verified in the installed build.

## Workflow 17 — Extracellular reference, filter and detection

Record a versioned session from a controlled neuronal source, with known independent/shared noise and optional 50 Hz pickup. Stop and confirm finalisation. Open the saved manifest in Extracellular Data Analysis. Select the same valid broadband interval for each recipe. Compare no reference and CAR at a fixed filter and threshold, then vary the threshold alone. Exclude filter settling and discontinuities. Inspect waveform distortion, contact crossings, grouped detections and available source-event evidence. CAR can attenuate neural signal as well as shared noise. Do not infer a change in firing from a change in detection count alone. See [Extracellular analysis](../data-analysis/extracellular-analysis.md).

## Workflow 18 — Record, export and analyse

Choose the acquisition format from [Recording and export](recording-and-export.md). Record the baseline, intervention and recovery, stop and verify save status. Reopen the complete original recording in the matching analysis workspace. Verify units, source, timebase, sample/frame counts and metadata before analysis. Choose a metric that addresses the question, document the analysis recipe and retain derived output separately from acquisition. Report excluded intervals, uncertainty and whether the result supports the original prediction.

## Classroom-ready demonstration

For a short demonstration, use Workflow 1 to verify the source, Workflow 2 to show current-dependent excitability, then either change the neuron preset at matched input, introduce noise, or compare the corresponding calcium/fluorescence observation. Set up and test the station beforehand. Duration depends on requested speed and model-time windows; do not promise a fixed number of spikes in a fixed wall-clock interval.

For formal teaching sessions, expand the chosen workflow into a written hypothesis, controlled protocol, analysis instructions and assessment questions. See [Experiments](../experiments/index.md), [Teaching Hub](../teaching-hub/index.md) and [Data analysis](../data-analysis/index.md).

## Implementation references

The workspace-specific guides link to the audited implementations. Source baseline: [GUI at b8657ae](https://github.com/OpenSourceNeuro/Spikeling/tree/b8657ae6f069321f6cc683c34aa8d6272b151798/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui). See `features/neuron_interface/`, `features/emulator/`, `features/imaging/`, `features/extracellular/` and `features/tutorials/` for the available controls and procedures. Verify each workflow on the intended release and save acceptance evidence before designating it a validated laboratory protocol.
