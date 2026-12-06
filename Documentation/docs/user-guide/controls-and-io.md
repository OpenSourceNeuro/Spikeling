# Controls and I/O

This page explains how to route signals between Spikeling units, the stimulus generator, Current-In and the optical pathway. Each connection should serve an explicit experimental purpose. A waveform displayed by the generator is not evidence that the physical neuron has received it.

## Applicability and prerequisites

The following procedures use the documented V3 (PCB v3.2) board and its development firmware as the reference. V2 (PCB v2.5) supports analogous teaching connections, but its converters, clamp implementation and electrical scaling differ. Use compatible boards and accessories. Check [Device overview](device-overview.md) and [Hardware setup](../quickstart/hardware-setup.md) first.

You need a working USB-connected board, a compatible 3.5 mm TRS male–male cable for electrical routing, or the appropriate LED stimulus cable for optical routing. Networking requires a second compatible board. Begin with a successful [first experiment](../quickstart/first-experiment.md).

!!! warning "Electrical compatibility"
    Use only the documented compatible connections. Do not connect two outputs, short a signal with an unsuitable plug, attach biological electrodes, or apply an arbitrary external voltage. Before using external instrumentation or mixing board revisions, confirm signal direction, pin assignments, common reference, allowed voltage range, loading and grounding from the revision-specific schematic and measured hardware. A connector that fits is not evidence of electrical compatibility.

## The TRS convention (Tip / Ring / Sleeve)

TRS stands for Tip, Ring and Sleeve. The usual Spikeling signal convention is shown below; the precise function depends on the port.

| Contact | General role | Examples |
| --- | --- | --- |
| Tip (T) | Digital signal | Axonal spike indication, synaptic event input, optical PWM output |
| Ring (R) | Analogue signal | Encoded model Vm or electrical stimulus/command |
| Sleeve (S) | Signal ground/reference | Common signal reference |

A standard stereo TRS plug has two insulating bands. Do not substitute mono TS or TRRS headset plugs: their contacts may short or misroute signals. Do not assume every contact is used at every jack. The Current-In pathway described here uses the analogue signal; consult the schematic rather than assigning a function to its Tip.

## Connector roles (conceptual map)

| Port | Direction | Tip | Ring | Purpose |
| --- | --- | --- | --- | --- |
| Axon Output / Synaptic Output | Output | Digital spike indication | Encoded model Vm | Send activity to a compatible receiving unit |
| Synapse 1 | Input | Presynaptic event | Encoded presynaptic Vm | First synaptic input |
| Synapse 2 | Input | Presynaptic event | Encoded presynaptic Vm | Second synaptic input |
| Stimulus Output | Output | Optical PWM | Signed electrical stimulus encoded around midscale | Optical or electrical stimulation |
| Current-In | Input | No function assumed here | External analogue command | CC current contribution or VC voltage-command increment in V3 |

The photodiode detects light at the board surface. USB powers the board and carries telemetry and host commands; it is not one of the TRS pathways.

### What digital means on Spikeling

A spike indication on the axon output represents activity according to the firmware's event logic. A receiving synapse detects a rising edge and updates its synaptic state. Do not equate the output's digital criterion with the biological initiation threshold, or assume each threshold crossing in a processed trace corresponds to a physical pulse.

The Stimulus Output Tip is a PWM drive for the optical accessory, not a dedicated calibrated TTL onset marker. The PWM carrier, the stimulus envelope and any recorded Trigger field are distinct quantities. Refer to the relevant acquisition schema before using triggers for alignment or external synchronisation.

### What analogue means on Spikeling

On V3 the firmware uses two MCP3208 12-bit ADCs and a dual 12-bit MCP4922 DAC. DAC channel 0 represents axonal Vm; channel 1 represents the stimulus. The axon conversion uses the configured model mapping endpoints −110 mV and +100 mV. These endpoints describe the model-to-code mapping, not a guaranteed measured physical voltage at the connector.

The stimulus uses a midscale zero. In the audited V3 firmware, the neutral DAC command is 2048 and signed active amplitude is mapped onto a symmetric 2047-count span. In the ideal active command mapping, before hardware loading and other effects:

$$
D_{\mathrm{stim}}=2048+\operatorname{round}\left(2047\frac{A}{100}\right),
$$

where $A$ is the signed stimulus amplitude in percent. Near-zero commands are subject to the firmware's dead zone, and custom commands are conditioned before conversion. The code is bounded by the DAC's representable range.

| Active command | Nominal DAC code |
| --- | ---: |
| −100% | 1 |
| 0% (neutral) | 2048 |
| +100% | 4095 |

**Zero model drive is not zero electrical voltage.** Current-In decodes displacement relative to its electrical zero, with a dead zone and input conditioning. The numerical current seen by the model depends on that decoding, not just on the stimulus percentage. Negative current commands use a lower-than-neutral encoded voltage, not necessarily a negative connector voltage.

V2.5 uses a different, internal DAC and must not be assigned the V3 DAC codes. The GUI's model traces are not calibrated oscilloscope readings. Detailed transfer measurements and allowable voltage ranges belong in the [hardware calibration](../hardware/calibration.md) and [pinout reference](../reference/pinout-and-connectors.md).

## Common cabling patterns (what users actually do)

### 1) Make a two-unit network (presynaptic → postsynaptic)

**Question:** Can activity in one computational neuron alter the membrane potential of another?

```mermaid
flowchart LR
    A[Unit A: Axon Output] -->|Compatible TRS| B[Unit B: Synapse 1 input]
    B --> C[Postsynaptic model]
```

1. Prepare two compatible units in CC. Start with low noise, other pathways inactive, and a quiet postsynaptic baseline. Stop recording and make connections with the boards unpowered.
2. Connect Unit A's Axon Output to Unit B's Synapse 1 input, then power the boards and connect the appropriate GUI session or observe the indicators independently. Do not assume one GUI session acquires both boards simultaneously.
3. Set the receiving gain near zero, and cause Unit A to spike using its Patch control.
4. Observe Unit B with a small positive synapse gain. Increase gently until a clear response is visible.
5. Return the gain to zero, then repeat with negative gain. Keep presynaptic drive as comparable as possible.
6. Record the presynaptic and receiving traces available in the chosen acquisition. Note the source, gain and settings; return the controls to baseline afterwards.

In the baseline current-based implementation, the digital rising edge triggers a synaptic current increment and the current decays between events. The analogue line represents presynaptic Vm for monitoring; the presence of that waveform alone does not establish a received digital event. Positive and negative gains represent opposing input effects in the baseline current-based model. Optional conductance-based synapses, short-term plasticity and probabilistic release modify this relationship; the response then depends on additional state and parameters.

**Expected outcome:** with a functioning event connection, the receiving neuron's synaptic trace responds to presynaptic events. Vm may show a subthreshold response or spikes depending on the receiving state. A postsynaptic spike is not required for successful coupling. Compare gain zero with nonzero gain rather than assuming that two simultaneous spike trains prove a causal synapse.

Use Synapse 2 for a second compatible input once the first has been verified. See [Synapses and inputs](../experiments/synapses-and-inputs.md) and [Network with two units](../experiments/network-two-units.md).

### 2) Controlled visual stimulus using the LED cable

**Question:** How does the photoreceptor pathway transform light into model input?

```mermaid
flowchart LR
    S[Stimulus Output] -->|Compatible LED cable| E[External LED]
    E -->|Light| P[Photodiode]
    P --> M[Model input and Vm]
```

1. With the board unpowered, connect the compatible LED stimulus accessory to Stimulus Output. Aim the LED at the onboard photodiode; keep the separation and orientation stable. Avoid shorting or contacting exposed conductors.
2. Power the board, establish CC and a quiet baseline. Set Photo-gain to zero initially and minimise other inputs.
3. Use the built-in square stimulus or a compatible GUI command with a low positive amplitude. Verify that the external LED responds to the stimulus envelope. Increase gently if necessary.
4. Enable the optical pathway by adjusting Photo-gain away from zero (or use its supported GUI override). Observe the change in total current and Vm. Compare positive and negative gain under the same illumination.
5. Return stimulus amplitude and Photo-gain to neutral. Stop recording and power down before removing the cable.

A negative electrical stimulus command does not produce negative light: the V3 optical PWM output is off for negative or inactive commands. Inverting Photo-gain changes the sign of the model's light-dependent drive instead. Photodiode adaptation and recovery can affect the response over time. Do not infer photon flux or absolute irradiance from a percentage command or from LED appearance. Ambient light, distance, alignment and the LED's electrical response are experimental variables.

**Expected outcome:** a stimulus-dependent response with nonzero Photo-gain and reduced contribution near zero gain. The onboard RGB status LEDs are distinct from the external stimulus LED. Turning off the onboard indicators is not a way to turn off optical stimulation.

### 3) Use the stimulus output as injected current (stimulus → DC input)

**Question:** How does a reproducible waveform affect neuronal excitability or voltage-clamp response?

```mermaid
flowchart LR
    S[Stimulus generator] --> O[Stimulus Output]
    O -->|Compatible TRS| I[Current-In]
    I --> C[CC current or VC voltage command]
```

1. Set stimulus strength to neutral and return the Patch control to an appropriate baseline. Stop recording, disconnect USB power and make the Stimulus Output → Current-In connection using the compatible TRS cable.
2. Power the board with the stimulus at neutral, connect the GUI and allow the external input's neutral-reference acquisition to settle. In V3, Current-In has a separate zero acquisition and arming mechanism; it is not calibrated by moving the Patch knob.
3. For the introductory CC experiment, show Vm, Stimulus and Total current. Set a modest positive built-in stimulus amplitude and select a repetition rate that allows the response to settle. Compare with the neutral condition, then repeat with a negative command.
4. Check the actual current and Vm traces; the Stimulus trace describes the generator command and does not by itself prove Current-In delivery. Adjust amplitude gradually, keeping the other inputs stable.
5. Restore neutral and observe recovery. Stop recording before disconnecting; remove the cable with power off.

**Expected outcome in CC:** a compatible signed command outside the input dead zone produces a corresponding change in the model's total drive. The membrane response depends on the neuron parameters and starting state. A very small command may produce no visible effect because of the dead zone.

In V3 VC, the same external input is decoded as a voltage-command increment around the selected holding value, rather than a second independent injected current. Observe command voltage, Vm and reported clamp current with the supported VC controls. Do not interpret the stimulus percentage as a calibrated mV step. The dedicated VC protocols will describe the solver and suitable quality checks.

## Cable and adapter recommendations

Use compatible 3.5 mm stereo TRS cables, fully seated in the intended jacks, and the correct LED accessory. Keep cables short, label them by function, and start with a single known-good connection. Avoid questionable adapters and splitters. Use a known common reference and check external-instrument grounding before connecting an oscilloscope or signal generator; never defeat protective earth. Refer to the revision-specific schematic and hardware documentation for external interfacing.

## Quick troubleshooting (I/O specific)

| Symptom | First checks |
| --- | --- |
| No response to stimulus | Confirm the intended physical connection, clamp mode, selected command source, stimulus amplitude and neutral-reference acquisition. |
| Stimulus visible but Vm unchanged | Inspect the actual total current, gain, model state and input dead zone. A displayed generator waveform is not a received signal. |
| Presynaptic Vm visible but no synaptic response | Check digital event reception, gain, release and pharmacology settings; verify the sending unit's spike indication. |
| LED does not light | Check compatible accessory, positive stimulus command, cable and optical alignment; distinguish external LED from status indicators. |
| LED lights but optical response is absent | Check Photo-gain, ambient light, photodiode alignment and adaptation; compare with zero gain. |
| Noisy or drifting baseline | Separate intentional model noise from electrical or optical interference. Test USB-only baseline before adding paths one at a time. |
| Unexpected change after disabling override | Inspect the physical knob position and active command source. Do not assume disabling an override sets the physical value to zero. |

See the [general troubleshooting guide](../quickstart/troubleshooting.md) for USB and software diagnostics.

## Validation record and sources

Reference source: [dev_max commit b8657ae](https://github.com/OpenSourceNeuro/Spikeling/tree/b8657ae6f069321f6cc683c34aa8d6272b151798). The connections and nominal mappings are source-reviewed. These procedures have not been independently repeated here; physical electrical limits, exact calibration, optical output and cross-generation compatibility require bench validation.

- [Revision-specific PCB projects and schematics](https://github.com/OpenSourceNeuro/Spikeling/tree/b8657ae6f069321f6cc683c34aa8d6272b151798/Hardware/PCB)
- [V3 hardware settings](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Firmware/Spikeling_V3/Hardware_settings.h) and [model constants](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Firmware/Spikeling_V3/Model_settings.h)
- [V3 stimulus generation](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Firmware/Spikeling_V3/Stimulus_functions.h), [clamp input](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Firmware/Spikeling_V3/Clamp_functions.h), [synaptic and optical input processing](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Firmware/Spikeling_V3/Core_functions.h)
- [Original Spikeling publication](https://doi.org/10.1371/journal.pbio.2006760)

## What to read next

- [Device overview](device-overview.md) — physical controls and signal pathways.
- [GUI overview](gui-overview.md) — operate the desktop application.
- [Recording and export](recording-and-export.md) — save the model traces and associated evidence.
