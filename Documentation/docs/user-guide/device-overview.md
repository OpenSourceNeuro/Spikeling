# Device overview

!!! note "Revision status"
    V2.5 is the through-hole design in development. It has never been manufactured, sold or used and will have no battery circuit. The archived V2.5 firmware is an earlier development snapshot. V3.2 is a documented reference design with a known battery-circuit defect. V3.3 is a separate development effort to correct that circuit.

Spikeling is a physical computational neuron: its electronics acquire inputs, its microcontroller advances a neuronal model, and its outputs represent the model's state and activity. The board and desktop application together provide an accessible way to practise experimental reasoning in neuroscience.

## Applicability and prerequisites

This page describes the V2.5 design proposal and the documented V3.2 reference, with the detailed control behaviour based on V3 development firmware. Older firmware and board revisions may differ. V4 is future work. Identify your board before following a connection or flashing procedure.

Complete [Hardware setup](../quickstart/hardware-setup.md) and [First experiment](../quickstart/first-experiment.md) if this is your first session. For software-only experiments, use the [Neuron Emulator](emulator-mode.md).

!!! important "A model neuron, not a biological amplifier"
    The board generates a simulated membrane potential and represents it using electrical signals. Do not connect its ports to biological preparations, human subjects or electrodes intended for biological acquisition. Model-current units are not a calibration of physical injected current.

## At a glance: what the device does

<figure markdown="span">
  ![Annotated assembled Spikeling v3.2 PCB identifying the seven potentiometers, photodiode, indicator controls, reset and signal connectors](../assets/images/spikeling-v3.2.png)
  <figcaption>Spikeling v3.2 — annotated photograph of the assembled board, reused from the hardware setup guide. The labels identify physical positions; they are not an electrical pinout.</figcaption>
</figure>

The board can be used without the GUI for many physical demonstrations, or connected to the desktop application to configure parameters, display live model signals and record them. A USB cable supplies power and enables serial communication. The experimental connections are separate from USB.

## Hardware revisions (v2.x vs v3.x)

| Feature | V2.5 design only | V3 — PCB v3.2 |
| --- | --- | --- |
| Microcontroller | ESP32-WROOM-32 family | ESP32-S3-WROOM-1-N4 |
| USB | Mini-USB, CP210x USB-to-UART | USB-C, native USB Serial/JTAG |
| Analogue input | External MCP3208 ADCs | Two external MCP3208 12-bit ADCs |
| Analogue output | ESP32 DAC | External MCP4922 dual 12-bit DAC |
| Neuron mode | Physical Mode button and supported host selection | GUI selection |
| Voltage clamp | Earlier PI-based implementation | Passive and active numerical clamp models |
| Visual and audible feedback | Revision-specific LED and buzzer controls | Two RGB indicators and buzzer, with enable controls |

The general experiment workflow is shared, but identical numerical, electrical or control behaviour must not be assumed. See [Hardware revisions](../hardware/revisions.md) and [Flash firmware](../quickstart/flash-firmware.md).

## Signal flow (mental model)

The patch control and stimulus generator serve different purposes. The patch control defines the primary CC current or VC holding command. The stimulus generator produces an external analogue waveform and an optical PWM signal; its waveform is not automatically added to the physical neuron's current simply because it appears in the GUI.

```mermaid
flowchart TD
    P[Physical Patch or GUI Patch command] --> C[CC or VC model]
    S[Physical or GUI stimulus generator] --> O[Stimulus output]
    O -->|Compatible TRS cable| X[Current-In]
    O -->|Compatible LED cable and light| L[Photodiode]
    X --> C
    L --> C
    N[Model noise] --> C
    A[Synapse 1 and 2 inputs] --> C
    C --> V[Vm and spike indication]
    V --> AX[Axon output]
    V --> I[Onboard indicators]
    C --> G[USB serial telemetry]
    S --> G
    G --> R[GUI display and recording]
```

*Conceptual signal flow of the V3 physical board. The two paths from Stimulus Output represent alternative experimental connections, not an instruction to connect multiple loads at once. The diagram omits converter circuitry and optional model details.*

In current clamp (CC), the baseline V3 model sums the Patch command, external Current-In contribution, photodiode, two synaptic contributions and model noise. In voltage clamp (VC), the Patch command is a holding voltage, and the compatible external Current-In signal modifies the voltage command rather than being added again as a direct current. Refer to [Concepts](concepts.md) for the numerical and scientific distinction.

The analogue axon output encodes the computed voltage; the digital output indicates activity according to the firmware's event logic. Neither is a direct recording of a biological cell. USB telemetry is a separate digital stream used for live plots and saved data.

## On-board controls (what each one affects)

### Seven potentiometers

The following table describes the seven physical knobs. The applicable GUI controls are found in the Neuron, Stimulus and Synapse parameter panels of Neuron Interface.

| Physical control | Effect | Teaching application |
| --- | --- | --- |
| Patch (injected current / holding voltage) | In CC, centre gives nominal zero Patch current, anticlockwise negative and clockwise positive. In V3 VC, the physical setting varies holding voltage around the preset's resting-voltage reference. | Excitability, current and voltage clamp |
| Stimulus strength | Changes the signed electrical stimulus amplitude. Positive active commands can also drive the optical PWM output; negative commands do not produce negative light. | Input amplitude and stimulus-response relationships |
| Stimulus frequency | Changes the repetition interval of the built-in stimulus. | Frequency following, temporal integration |
| Noise | Changes the amplitude of the model's Gaussian current noise; centre minimises noise in the audited V3 implementation. | Variability, stochastic spiking |
| Photo-gain | Changes the magnitude and sign of light-dependent input drive. | Sensory transduction, polarity |
| Synapse 1 gain | Changes strength and sign of the first synaptic pathway. | Synaptic integration |
| Synapse 2 gain | Changes strength and sign of the second synaptic pathway. | Coincidence, competition and network motifs |

A centred Patch knob means approximately zero *Patch contribution* in CC, not necessarily zero total model drive. Ambient light, noise, external connections and synaptic activity can all influence the baseline.

### Physical controls and GUI overrides

The V3 firmware filters each potentiometer independently. Filtering stabilises the reading; it does not redefine the electrical midpoint from the position at startup. The physical mapping dead zone near the centre and the filter output deadband are different mechanisms.

When a supported GUI override is enabled, the corresponding host value takes precedence over that potentiometer. Disabling it normally restores the corresponding physical control; it does not guarantee that the current physical setting is neutral. Some controls, such as synaptic decay or photodiode adaptation, have GUI/default parameter values rather than their own physical potentiometers. Custom stimulus playback has its own command path and can supersede both the physical and regular GUI stimulus settings.

!!! tip "Before returning control to the board"
    Check the physical knob positions, particularly Patch, stimulus strength and synaptic gain. Return the relevant controls to an appropriate baseline before disabling a GUI override. In VC, check the intended holding command before making a change. Observe the actual response rather than assuming that a zero slider means zero total drive.

## Neuron modes (Izhikevich parameter sets)

A mode changes the model's intrinsic parameter set, affecting excitability, recovery and reset behaviour. V3 provides 20 built-in modes in its audited parameter table. The archived V2.5 firmware uses a parameter-table count for its physical Mode button. The new V2.0–V2.4 and V2.5 firmware targets specify cycling through the first twelve presets (matching the twelve physical LEDs), with all twenty presets and custom models available through the GUI. This is a migration requirement, not yet implemented or validated on the modernised V2 builds.

Use the Neuron Type selection in compatible desktop software, and follow the preset application behaviour of that version. Older versions require an Apply button. Compare modes using the same input and document the selected parameters, including the preset resting-voltage reference. See [Concepts](concepts.md).

## Visual and auditory feedback (useful in teaching)

V3 has a membrane-voltage RGB indicator, a separate stimulus-status RGB indicator and a spike buzzer. Their colour, brightness and event response are representations of model or stimulus state; they are not calibrated voltage or irradiance meters.

| Control | Effect in audited V3 firmware |
| --- | --- |
| LED toggle | Enables/disables both onboard RGB indicators. Does not itself disable the separate optical stimulus PWM output. |
| Buzzer toggle | Enables/disables audible spike feedback. |
| Reset | Restarts firmware; current settings, recording continuity and USB connection state may change. |

The indicator enable state is independent of the neuronal equations. Use the GUI traces for experimental interpretation even when the indicators are disabled. The baseline spike indicator and optional pharmacology-aware verified-event path are distinct (see [Concepts](concepts.md)).

A battery extension is revision- and assembly-dependent. USB is the reference power source for this guide. Do not assume a battery is fitted or that an arbitrary cell is compatible; consult the appropriate hardware design and assembly instructions.

## Connectors (overview)

There are five main signal connections: Axon Output (also called Synaptic Output), Stimulus Output, Current-In, Synapse 1 and Synapse 2. The photodiode is an optical sensor, not an electrical signal jack. The normal TRS convention is digital Tip, analogue Ring and ground Sleeve, subject to the port-specific schematic.

The three core practical connections are:

- Axon Output → another board's Synapse 1 or 2 input.
- Stimulus Output → compatible LED stimulus cable → light at the photodiode.
- Stimulus Output → Current-In using a compatible TRS cable.

See [Controls and I/O](controls-and-io.md) for the exact purpose of each path, preparation steps and electrical precautions.

## Functional checks and limitations

Start with a single board, USB only and CC. Confirm stable telemetry, a quiet baseline with other inputs minimised, a negative and positive Patch response and recovery after restoring the initial setting. Then test one additional input pathway at a time. Stop recording before disconnecting or resetting the board. See [Troubleshooting](../quickstart/troubleshooting.md) for diagnosis.

This page is a source-reviewed overview, not an electrical calibration certificate or an independent hardware acceptance record. Measured voltage ranges, load limits, transfer functions and cross-generation interoperability must be established separately.

## Validation record and sources

Reference source: [dev_max commit b8657ae](https://github.com/OpenSourceNeuro/Spikeling/tree/b8657ae6f069321f6cc683c34aa8d6272b151798). Local development changes and older releases may differ.

- [Hardware README and revision-specific designs](https://github.com/OpenSourceNeuro/Spikeling/tree/b8657ae6f069321f6cc683c34aa8d6272b151798/Hardware)
- [V3 hardware settings](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Firmware/Spikeling_V3/Hardware_settings.h), [potentiometer filtering](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Firmware/Spikeling_V3/Potentiometer_functions.h), [indicator controls](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Firmware/Spikeling_V3/Indicator_functions.h)
- [V3 core input and output functions](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Firmware/Spikeling_V3/Core_functions.h), [V3 clamp functions](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Firmware/Spikeling_V3/Clamp_functions.h)
- [V2.5 mode and input implementation](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Firmware/Spikeling_V2.5/Core_functions.h)
- [Original Spikeling publication](https://doi.org/10.1371/journal.pbio.2006760)

## What to read next

- [Controls and I/O](controls-and-io.md) — physical signal routing and practical connections.
- [GUI overview](gui-overview.md) — application controls and plots.
- [Recording and export](recording-and-export.md) — preserve observations for analysis.
