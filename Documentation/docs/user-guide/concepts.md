# Neuronal concepts

Spikeling makes neuronal dynamics and the logic of neuroscience experiments accessible through an interactive computational model. This page explains the scientific concepts shared by the physical board, Neuron Emulator, calcium imaging and extracellular recording workspaces. It is a conceptual reference, not a laboratory protocol.

## Applicability and prerequisites

Start with the [first experiment](../quickstart/first-experiment.md) if you are new to Spikeling. No physical board is required to understand the concepts or use the emulator. The hardware examples refer to V3.2 and compare it with the V2.5 design where applicable. Extended clamp and pharmacology examples describe the V3 development implementation and its desktop counterparts, not guaranteed V2 or stable-release features. Identify the board revision, firmware and GUI version before comparing results.

## The core idea: practise electrophysiology-style experiments without a full rig

In biological electrophysiology, electrodes and amplifiers measure or manipulate electrical quantities in a living preparation. Spikeling instead computes neuronal states and presents signals derived from them. The physical board adds electrical inputs, outputs, knobs and indicators; the emulator provides a numerical counterpart in software.

| Experimental level | What it represents |
| --- | --- |
| Model state | Membrane potential, recovery variables and other numerical states |
| Model input | Current drive, optical transduction, synaptic input, noise or a voltage command |
| Physical signal | Voltage, digital event or light at a board connector or sensor |
| Observation | A displayed, sampled or simulated measurement of the model |

These levels are related but not interchangeable. An analogue output voltage is an electronic encoding of model membrane potential, not a voltage measured across a biological cell. Current values in the legacy current-clamp model are model drive units, not necessarily calibrated amperes. Use the actual channel labels, recording metadata and implementation-specific conversions when reporting results.

The central scientific activity is to formulate a prediction, vary one factor while controlling others, record a response, and evaluate whether the evidence supports the prediction. Spikeling is neither a clinical instrument nor a substitute for biological electrophysiology training.

## Signals you will see (what the traces mean)

### Membrane potential (Vm)

The membrane potential $V_m$ describes the voltage difference across a cell membrane (inside relative to outside). Spikeling's $V_m$ represents this quantity in the model, expressed in mV.

- **Resting or baseline potential:** the voltage in a defined reference condition. It need not equal a preset's initial/resting parameter exactly.
- **Depolarisation:** a shift towards more positive voltage.
- **Hyperpolarisation:** a shift towards more negative voltage.
- **Action potential:** a rapid regenerative electrical event represented by the model's spike dynamics.
- **Recovery:** the evolution of the model state following a perturbation or spike.

A flat but advancing trace can be a valid steady state. A flat trace does not by itself prove that samples are being acquired, that the drive is zero, or that the neuron is healthy.

### Input current (current clamp logic)

In current clamp (CC), the experimenter controls injected current and observes the resulting membrane potential. In the baseline Spikeling V3 model the current command acts as a drive term in the neuronal equations. It may be controlled using the physical Patch knob or the GUI Patch override, or supplied through the external Current-In pathway.

### Trigger / digital events

A trigger is an event marker used to identify a protocol boundary or another defined event. A trigger is not necessarily a neuronal spike. For example, a stimulus onset can occur without a spike, and several spikes can follow one onset. Identify which event stream or column is being used before aligning trials or counting events.

### Total input current (Itot)

For the baseline V3 CC pathway the aggregate drive has the form

$$
I_{\mathrm{tot}} = I_{\mathrm{patch}} + I_{\mathrm{ext}} + I_{\mathrm{photo}} + I_{\mathrm{syn1}} + I_{\mathrm{syn2}} + I_{\mathrm{noise}}.
$$

Here the contributions are expressed in the model's current units. The optional pharmacological synaptic model can replace the baseline synaptic contributions with effective receptor-mediated currents. This equation describes the CC summation, not the measured clamp current in VC.

| Signal | Question to ask |
| --- | --- |
| Vm | How did the neuron state respond? |
| Stimulus | What waveform was generated? |
| Total/input current in CC | What combined drive reached the model? |
| Synaptic traces | Which presynaptic signals and postsynaptic contributions are present? |
| Current in VC | What clamp response is reported under the selected solver and sign convention? |

A waveform visible in the Stimulus trace is not proof that it was delivered to the main neuron. Check the physical route or emulator connection. Colours can help distinguish traces, but use trace names and units rather than colour alone.

## The most important control: current injection potentiometer

The physical Patch potentiometer represents the command from a patch pipette. In CC, with the GUI override disabled and no external command contribution, its centre detent requests approximately zero direct injection. Anticlockwise movement produces negative drive; clockwise movement produces positive drive. The emulator exposes the corresponding numerical control rather than a physical knob.

In the current development implementation, enabling the Patch override selects the GUI command instead of the physical knob. Disabling the override restores physical control on the board; in the emulator it restores the default command. A centred knob is not proof of zero **total** current: light, noise, external input or synapses can still drive the model.

See the [first experiment](../quickstart/first-experiment.md) for a controlled comparison of negative, neutral and positive drive.

## Current clamp and voltage clamp

The two modes ask complementary questions.

| | Current clamp (CC) | Voltage clamp (VC) |
| --- | --- | --- |
| Manipulated quantity | Injected current | Target membrane voltage |
| Primary observation | Membrane potential and spikes | Clamp current and actual membrane voltage |
| Typical questions | Excitability, threshold, firing patterns | Passive properties, voltage-dependent currents |

In ideal voltage clamp the model membrane potential is constrained to the command voltage. A finite-access-resistance model can exhibit deviations from the target; the actual $V_m$ and the command must therefore be distinguished. A simple conceptual passive membrane relationship, using inward injected current as positive, is

$$
C_m\frac{dV_m}{dt} = I_{\mathrm{in}}-g_L(V_m-E_L),
$$

where $C_m$ is membrane capacitance, $g_L$ leak conductance and $E_L$ leak reversal potential. With a constant current and no other contributions, the passive time constant is $\tau_m=C_m/g_L$. This is a textbook passive model, not the full Spikeling CC or active VC solver.

V3 and the desktop counterpart provide passive and active VC models. Their currents, access resistance and voltage-dependent conductances are simulated. The external Current-In pathway in V3 VC contributes to the voltage command rather than adding a second CC injection term. Legacy V2 clamp behaviour is different. Do not equate the holding-voltage control with a current command or infer clamp accuracy from the requested value alone.

## Threshold and excitability (why spiking starts)

Excitability describes how readily a neuron produces a regenerative response. Effective spike threshold depends on the state of the model, its parameters and recent input history; it is not one universal voltage. A subthreshold perturbation changes $V_m$ without a spike. Larger input may elicit an isolated spike, repetitive spikes or a burst, depending on the model.

!!! important "Three different meanings of threshold"
    Physiological or dynamical spike initiation, a model's numerical reset criterion, and a measurement or event detector threshold are distinct. In the audited baseline V3 code, the spike reset occurs at +30 mV, while the standard hardware spike-output indication uses a separate -30 mV criterion and renders a peak for the output. The corrected conventional emulator reports the explicit numerical reset event rather than a sustained post-reset voltage threshold flag. Neither value is a universal biological firing threshold. Optional pharmacology uses a different, verified-event output path. An offline spike detector has its own settings and can miss or split events.

## Adaptation (why firing slows down)

Spike-frequency adaptation is a decrease in firing rate during sustained drive. It can be represented by increasingly long interspike intervals (ISIs). For consecutive spike times $t_i$ and $t_{i+1}$, the interval is

$$
\mathrm{ISI}_i=t_{i+1}-t_i.
$$

An average firing rate over a defined observation window is $f=N/T$, with $N$ counted events and $T$ in seconds of the relevant model or acquisition timebase. For $T$ in ms, use $f=1000N/T$ in Hz. A firing-rate versus input-current (F–I) curve compares conditions at different current commands; it is not by itself a measurement of adaptation. Compare early and late windows of equal length at the same sustained input to study adaptation.

Adaptation is not obligatory for every preset, input magnitude or duration. A negative result should be interpreted in the context of the selected model and time window rather than automatically treated as an equipment fault.

## The neuron model: Izhikevich dynamics and “modes”

The baseline current-clamp model follows the compact formulation introduced by Izhikevich [1]:

$$
\begin{aligned}
\frac{dv}{dt}&=0.04v^2+5v+140-u+I,\\
\frac{du}{dt}&=a(bv-u).
\end{aligned}
$$

The variables are voltage-like $v$ and a recovery variable $u$; $I$ is the model drive in its native scaling. The recovery variable provides feedback and does not separately resolve individual ion-channel currents. At the numerical spike peak the reset is

$$
v\geq 30\ \mathrm{mV}:\qquad v\leftarrow c,\quad u\leftarrow u+d.
$$

### What changes when you change “mode”

| Parameter | Conceptual role |
| --- | --- |
| $a$ | Recovery time scale |
| $b$ | Coupling of recovery to voltage |
| $c$ | Post-spike voltage reset |
| $d$ | Post-spike recovery increment |
| $v_{\mathrm{rest}}$ | Additional Spikeling preset value for resting/initial reference voltage |

The audited V3 preset table has 20 entries, including tonic spiking, phasic spiking, tonic bursting, spike-frequency adaptation and rebound behaviours. For example, Tonic Spiking uses $a=0.02$, $b=0.20$, $c=-65$, $d=6$ and a preset resting value of -70 mV. Spike Frequency Adaptation uses $a=0.01$, $b=0.20$, $c=-65$, $d=8$ and -70 mV. These are source parameter values, not measured cell properties or a promise of firing patterns at arbitrary input levels.

Compare presets using identical commands, initialisation, noise conditions and observation windows. Record the selected preset and any custom parameters. The available modes and selection mechanism depend on the generation and application version; see [GUI overview](gui-overview.md).

### Numerical integration and observation

The audited baseline V3 CC implementation and emulator use a fixed numerical step of 0.1 ms. The Euler update for $u$ uses the newly updated $v$; the lower voltage limit is -110 mV in this source. The V3 configuration also contains an upper analogue-output mapping endpoint of +100 mV, distinct from the numerical reset peak. Other generations, clamp modes and pharmacology paths may differ.

The numerical reset criterion, the displayed voltage peak and
an event flag must be distinguished. The conventional emulator
at `2f6d4c7` previously derived its event flag from the
post-reset condition `v >= -30`, which could miss the actual
reset event. This historical discrepancy was corrected in
`9c70f14`: the emulator now captures the threshold event
before resetting the numerical state, as in the conventional
firmware solver. Its virtual synapses also process consecutive
model events independently. Neither numerical reset events
nor hardware spike indications should be equated automatically
with an offline voltage detector or biological action potentials.
See the backend parity audit in
[Desktop software features](../gui/features.md).

The same correction reconciled the Spike Frequency Adaptation
preset's GUI coefficient `b` from 0.22 to 0.20, matching the
three modernised firmware tables.

**Numerical and preset limitations.** The FA6 source and
desktop numerical review identified limitations that remain
outside the corrected event semantics. The conventional
fixed-step model is not a general reproduction of every
equation and protocol in the original Izhikevich firing-pattern
examples. In particular, Class 1, Integrator and Accommodation
require review of model equations or initialisation, while
the inhibitory examples require review of parameter signs
and numerical integration behaviour. Bistability is
protocol-sensitive.

The nominal 0.1 ms step has not been demonstrated to be
convergent across all presets, currents and custom parameter
combinations. The voltage lower bound does not bound every
state variable. Treat extreme parameter combinations and
precise firing-pattern reproduction as unqualified until
validated under a documented numerical reference protocol.

Numerical integration, the scheduled wall-clock interval, the acquired sample interval, and screen redraw interval are different quantities. The requested speed factor is

$$
s=\frac{\Delta t_{\mathrm{model}}}{\Delta t_{\mathrm{wall}}}.
$$

At the default factor of 0.05, one elapsed wall-clock second corresponds nominally to 50 ms of model time, assuming the requested schedule is realised. Actual acquisition can differ, especially if telemetry is missing or processing is delayed. Use the recorded timebase and metadata when calculating rates or comparing recordings; do not infer them from the display refresh rate.

## Stimulus protocols: what is built in vs what the GUI adds

A stimulus is a controlled waveform. Different waveforms address different hypotheses.

| Waveform | Example scientific question |
| --- | --- |
| Step | What is the response to a sustained change in input? |
| Pulse train | How do responses depend on event spacing and repetition? |
| Sine or frequency sweep (chirp) | Is the response dependent on frequency? |
| Ramp | How does the response depend on gradual changes in drive? |
| Noise | How does input variability influence spike timing? |

The board's regular square-wave output has adjustable amplitude and frequency. The desktop Stimulus Generator supports more elaborate waveforms and compatible custom stimulus CSV files. The generated signal must be routed to an appropriate input to affect the neuron. Optical and electrical routing have different sign and scaling conventions. See [Controls and I/O](controls-and-io.md) before connecting cables.

## Noise input: why spikes can become stochastic

Biological variability has many origins, including channel fluctuations, background synaptic activity and measurement noise. A model's injected Gaussian noise is a simplified representation, not a direct measurement of those processes. The V3 CC model includes a configurable noise contribution. Near effective threshold, noise can change whether and when spikes occur.

When studying variability, repeat trials at the same mean drive and report noise settings, number of repeats, analysis window and event-detection method. A single stochastic trace does not establish a population distribution. Distinguish current noise from probabilistic synaptic release and from measurement noise in imaging or extracellular recordings.

## Light input: photodiode as a visual sensory stimulation pathway

The physical photodiode converts incident light into an electronic sensor signal. Firmware transforms it into a model-current contribution with adjustable gain, adaptation and recovery. Positive or negative gain can produce depolarising or hyperpolarising drive, depending on the light change and selected settings. This is a simplified sensory transduction pathway, not a detailed retinal phototransduction model.

Use a compatible LED stimulus cable connected to **Stimulus Output**, positioned near the photodiode, or an appropriate external light source. Light intensity is non-negative; the sign of its model-current effect is a separate setting. Neither the stimulus command nor its LED indicator is an absolute measurement of irradiance. Keep the optical geometry and ambient illumination stable for comparisons.

## Synapses and networks: two synaptic inputs

Spikeling's two synaptic channels can receive presynaptic events from compatible boards. A suitable TRS connection carries a digital spike signal and an analogue voltage representation. The emulator can also connect auxiliary neurons numerically.

For a conceptual exponentially decaying current synapse, a presynaptic event at $t_k$ produces

$$
I_{\mathrm{syn}}(t)=A\,\exp[-(t-t_k)/\tau_s],\qquad t\geq t_k,
$$

where $A$ is a signed event amplitude in current units and $\tau_s$ is the decay time constant. Repeated events can overlap. In the baseline model a positive gain tends to excite and a negative gain tends to inhibit. This is an illustrative continuous-time expression, not a specification of the discrete firmware decay coefficient or every synaptic mode.

### Short-term plasticity and probabilistic release

Short-term plasticity (STP) introduces event-history-dependent synaptic gain: facilitation and depression can change the response to repeated inputs without altering the underlying network connection. Compare matched pulses, paired-pulse intervals or trains and hold other settings fixed. A paired-pulse ratio depends on the defined amplitudes and baseline, not just the input interval.

Probabilistic release introduces variability in transmission under otherwise similar conditions. Distinguish release failures from a failed presynaptic spike, event-detection error or postsynaptic threshold failure. Use repeated trials rather than a single pair to estimate release probability.

### Conductance-based synapses and pharmacology

In compatible V3 and desktop implementations, optional receptor and intrinsic pharmacology models provide additional perturbations. For a conductance synapse with inward-positive current, a common conceptual relation is

$$
I_{\mathrm{syn}}=g_{\mathrm{syn}}(E_{\mathrm{rev}}-V_m).
$$

The sign of this current depends on the driving force, not simply on the receptor name; inhibitory conductance can also reduce excitability through shunting. This conceptual equation does not specify the software's full receptor kinetics, scaling or voltage-dependent NMDA contribution. Drug settings represent numerical perturbations and do not measure molecular binding or establish biological dose-response properties. Available models and validated conditions will be documented in the relevant operational and technical pages.

## Multisensory feedback: LED and buzzer

On the physical board, RGB indicators and the buzzer provide immediate feedback about neuronal activity and stimulus state. Their enable settings, colour mapping and output criteria depend on the board and firmware. An indicator or sound is not a calibrated measurement of membrane potential or spike amplitude. An indicator can be disabled while the model continues to operate; use the live traces and event records for quantitative analysis.

## Channels, connectors, and grounding (practical concept)

The general 3.5 mm TRS convention is Tip for digital signals, Ring for analogue signals and Sleeve for ground. Electrical direction, scaling and compatibility are connector-specific. Always check the relevant board documentation; do not connect arbitrary external equipment based on the convention alone. See [Controls and I/O](controls-and-io.md) and [Hardware setup](../quickstart/hardware-setup.md).

## Emulator vs hardware (why both exist)

Both provide model-neuron experiments, but only the board involves physical sensing, converters, USB transport, electrical signals and actual wiring. The emulator is useful for independent study, controlled numerical comparisons and developing protocols. Matching model parameters is necessary but does not guarantee sample-by-sample equality across implementations. Compare like-for-like conditions and document differences in initial state, noise, timing and signal conversion.

## Fluorescence imaging simulation (why Vm can become fluorescence)

Calcium imaging does not directly measure voltage. Calcium-dependent indicator fluorescence reflects an indirect, temporally filtered observation of cellular activity. Spikeling's imaging simulation derives calcium and fluorescence from model activity with configurable indicator and acquisition settings. A widely used normalised quantity is

$$
\frac{\Delta F}{F_0}=\frac{F-F_0}{F_0},
$$

where $F_0$ is a defined non-zero baseline. The baseline method, kinetics, frame rate, noise and bleaching affect interpretation. Individual spikes may be unresolved, and equal fluorescence amplitudes need not imply equal spike counts. See [Fluorescence imaging simulation](fluorescence-imaging-sim.md).

## Extracellular recording simulation

Extracellular electrodes observe potentials generated by current flow through the surrounding medium, not intracellular $V_m$ directly. Electrode position, source geometry, conductivity, reference selection, filtering and noise can alter the measured waveform. The extracellular simulation provides a way to investigate these dependencies, with separate broadband signals and event-based analysis.

A detected extracellular event is an inference from a recorded waveform. Distinguish a generated source event from a threshold crossing, and from an event assigned to a particular neuron by an analysis procedure. Multiple channels can observe the same source. A missed threshold crossing does not demonstrate that a neuron stopped firing. See [Extracellular recording simulation](extracellular-simulation.md) and [Extracellular analysis](../data-analysis/extracellular-analysis.md).

## Expected results and quality checks

Use the concepts above to interpret the [first experiment](../quickstart/first-experiment.md). Check that the selected input is actually delivered, that the model and acquisition are running, that other inputs are controlled, and that your output variable and units are appropriate. Compare the observed response to the prediction. If the result differs, investigate the configuration and repeat before concluding that the model or the equipment is defective.

## Limitations and validation record

This page is a source-reviewed conceptual introduction. It does not certify the full numerical parameter space, physiological fidelity, hardware calibration, or feature parity across generations and releases. Equations labelled conceptual illustrate principles and are not necessarily exact solver specifications.

Implementation reference: `b8657ae6f069321f6cc683c34aa8d6272b151798` on `dev_max`. The V3 baseline equations, limits, preset table, input summation, spike-output criterion and desktop numerical counterpart were inspected in the following sources:

- [V3 sketch](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Firmware/Spikeling_V3/Spikeling_V3.ino)
- [Model configuration](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Firmware/Spikeling_V3/Model_settings.h) and [preset table](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Firmware/Spikeling_V3/Izhikevich_parameters.h)
- [Current summation and spike outputs](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Firmware/Spikeling_V3/Core_functions.h) and [clamp integration](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Firmware/Spikeling_V3/Clamp_functions.h)
- [Emulator models](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/features/emulator/models.py) and [speed model](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/speed_model.py)

No new hardware or numerical acceptance tests were carried out for this page. Future technical sections and experiments should record their respective validation conditions separately.

## What to read next

- [Device overview](device-overview.md) and [Controls and I/O](controls-and-io.md) for the physical signal pathways.
- [GUI overview](gui-overview.md) and [Neuron Emulator](emulator-mode.md) for operating the software.
- [Recording and export](recording-and-export.md) and [Data analysis](../data-analysis/index.md) for quantitative interpretation.
- [Experiments](../experiments/index.md) and [Teaching Hub](../teaching-hub/index.md) for practical activities and curriculum context.

## References (background reading)

1. Izhikevich EM (2003). Simple model of spiking neurons. *IEEE Transactions on Neural Networks*, 14, 1569–1572. [doi:10.1109/TNN.2003.820440](https://doi.org/10.1109/TNN.2003.820440).
2. Baden T et al. (2018). Spikeling: A low-cost hardware implementation of a spiking neuron for neuroscience teaching and outreach. *PLOS Biology*. [doi:10.1371/journal.pbio.2006760](https://doi.org/10.1371/journal.pbio.2006760).
3. Hutcheon B, Yarom Y (2000). Resonance, oscillation and the intrinsic frequency preferences of neurons. *Trends in Neurosciences*. [PubMed](https://pubmed.ncbi.nlm.nih.gov/10782127/).
4. Gerstner W, Kistler WM, Naud R, Paninski L. *Neuronal Dynamics*. [Synapse models](https://neuronaldynamics.epfl.ch/online/Ch3.S1.html).
5. Vogelstein JT et al. (2009). Spike inference from calcium imaging using sequential Monte Carlo methods. *Biophysical Journal*. [PubMed](https://pubmed.ncbi.nlm.nih.gov/19619479/).
