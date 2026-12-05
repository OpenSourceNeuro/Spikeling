# Pinout and connectors

This technical reference describes Spikeling v3.2. The connector roles are based on the production BOM and IPC netlist, together with the V3 firmware mapping and the documented TRS convention. For other revisions, see [Revisions](../hardware/revisions.md). Check the actual PCB and connector footprint before making custom cables or connecting external instruments.

## Connector map

The signal jacks are 3.5 mm TRS connectors. The intended convention for the axon, synapse and stimulus ports is tip = digital signal, ring = analogue signal, sleeve = GNDA. Not every port uses both signal contacts.

| Reference | PCB/BOM description | Direction and function |
| --- | --- | --- |
| J1 | USB Type-C | USB power and native USB communication |
| J2 | Synapse1 In | Input: spike event and encoded presynaptic Vm |
| J3 | Synapse2 In | Input: spike event and encoded presynaptic Vm |
| J4 | Input Current | Input: analogue command; no digital command in the firmware |
| J5 | Stimulus Out | Output: optical PWM and bipolar analogue stimulus command |
| J6 | Synapse Out | Output: axonal spike event and encoded Vm |
| J7 | Oscilloscope Output | Dedicated instrumentation connection; see limitations below |
| BT1 | Battery_Cell | Battery connection, not a signal port; optional circuitry requires separate validation |

The photodiode is an on-board optical sensor (D13), not a TRS electrical input. The on-board RGB indicators and buzzer are distinct from the external optical stimulus PWM.

## Pin tables

### TRS signals (functional convention)

| Port | Tip (digital) | Ring (analogue) | Sleeve |
| --- | --- | --- | --- |
| Synapse 1 | Incoming spike events | Incoming encoded Vm | GNDA |
| Synapse 2 | Incoming spike events | Incoming encoded Vm | GNDA |
| Current-In | No digital input function | External analogue command | GNDA |
| Stimulus Out | Optical PWM | Encoded bipolar stimulus | GNDA |
| Axon / Synapse Out | Outgoing spike events | Encoded Vm | GNDA |

The table is the functional convention documented for normal board use, not a verified custom cable wiring drawing. Physical tip/ring correspondence to footprint pad numbers must be confirmed against the selected jack footprint and hardware continuity test.

### Dedicated oscilloscope connection (J7)

The production netlist lists J7 pad 1 on GNDA, pad 3 on `SYNAPSEOUT` and pad 2 connected through R82 to `OSCOPESTIMULUS`. The latter also reaches U11 pin 4 (MCP3208 CH3), which is not an assigned active ADC2 channel in the audited firmware. This evidence does not establish a driven stimulus output or trigger on J7. Do not assume J7 duplicates the standard axon TRS signals or connect it to an external source without verifying the schematic, jack contacts and actual hardware.

For J4, pad 1 is on GNDA, pad 2 is unconnected in the stored netlist and pad 3 connects to the Current-In conditioning network. Confirm the physical jack contact mapping before using a breakout or a custom cable.

### External ADC channel mapping

Channel numbers are zero-based converter channels, not ESP32 GPIO numbers. ADC1 and ADC2 are separate devices.

| Channel | ADC1 (U10) | ADC2 (U11) |
| ---: | --- | --- |
| 0 | Synapse 1 gain potentiometer | Noise amplitude potentiometer |
| 1 | Synapse 1 analogue Vm | Stimulus frequency potentiometer |
| 2 | Synapse 2 gain potentiometer | Stimulus strength potentiometer |
| 3 | Synapse 2 analogue Vm | No active firmware assignment (netlist: OSCOPESTIMULUS) |
| 4 | Photodiode gain potentiometer | No active firmware assignment |
| 5 | Photodiode signal | No active firmware assignment |
| 6 | Patch command potentiometer | No active firmware assignment |
| 7 | External Current-In | No active firmware assignment |

An unassigned firmware channel is not necessarily an electrically unconnected PCB pin or available expansion input.

### External DAC mapping (U9)

| Channel | Function |
| --- | --- |
| 0 | Axonal membrane-voltage encoding |
| 1 | Analogue stimulus encoding |

See [Specs](specs.md#signal-representation) for code ranges, neutral and model units.

### ESP32-S3 GPIO assignments

| Signal | GPIO | Direction |
| --- | ---: | --- |
| SPI SCK | 12 | Output |
| SPI MOSI | 11 | Output |
| SPI MISO | 13 | Input |
| ADC1 CS | 10 | Output, active low |
| ADC2 CS | 9 | Output, active low |
| DAC CS | 3 | Output, active low |
| Synapse 1 spike | 38 | Input |
| Synapse 2 spike | 39 | Input |
| Axon spike | 16 | Output |
| Light stimulus | 15 | PWM output |
| Buzzer | 18 | Digital output |
| Vm RGB red / green / blue | 21 / 14 / 47 | PWM outputs |
| Stimulus RGB red / green / blue | 5 / 7 / 6 | PWM outputs |
| Buzzer button | 8 | Input, internal pull-down |
| LED button | 17 | Input, internal pull-down |

These are MCU GPIO identifiers, not module pin numbers or external connector contacts. The signal jacks have conditioning and protection circuitry; never bypass it by directly driving MCU pins. GPIO polarity at the MCU need not establish external voltage levels or drive capability.

## Example wiring

### Connect two Spikeling units

Use a known-compatible stereo TRS cable from J6 (axon output) of the presynaptic board to J2 or J3 (synapse input) of the postsynaptic board. Establish the compatibility of the hardware and firmware, start at matched board speeds and use a controlled presynaptic stimulus. Observe the postsynaptic response while changing synaptic gain. The digital event and analogue Vm travel independently; the sleeve provides the common reference. See [Network with two units](../experiments/network-two-units.md).

### Loop the stimulus into Current-In

Use a compatible TRS cable between J5 and J4. Start with a neutral stimulus command so the input can acquire its zero; then apply a controlled command. In current clamp, this drives model current; in voltage clamp it can modify the holding command with a voltage step. See [Specs](specs.md#stimulus-and-current-in) and [Controls and I/O](../user-guide/controls-and-io.md).

### Deliver optical stimulation

Connect a compatible Spikeling LED cable to the stimulus output (J5) and direct its light towards the photodiode. The PWM output is a light-stimulus signal, not the analogue stimulus or on-board stimulus indicator. Use only a verified LED cable with suitable polarity and current limiting. Do not connect a bare LED or an arbitrary load on the assumption that the jack is a generic power source.

### External instrumentation

Use a verified breakout and high-impedance measuring input. Establish the physical signal and ground contacts, voltage limits, expected loading and the instrument ground reference before making connections. Bench oscilloscope ground clips may be earth-referenced; an incorrect ground connection can short supplies. Never connect two driven outputs together. Do not use mono TS or TRRS cables as substitutes for the expected TRS wiring. Do not connect Spikeling to biological subjects.

## Source evidence

- [v3.2 production BOM](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Hardware/PCB/Spikeling%203.2/production/bom.csv) and [IPC netlist](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Hardware/PCB/Spikeling%203.2/production/netlist.ipc): connector designators and exported connectivity.
- [v3.2 schematic](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Hardware/PCB/Spikeling%203.2/Spikeling_v3.2.kicad_sch) and [PCB layout](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Hardware/PCB/Spikeling%203.2/Spikeling_v3.2.kicad_pcb): authoritative editable design sources; check footprint and contact assignments before fabricating custom wiring.
- [V3 hardware settings](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Firmware/Spikeling_V3/Hardware_settings.h) and [hardware functions](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Firmware/Spikeling_V3/Hardware_functions.h): firmware assignments and initialisation.
- [Hardware README](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Hardware/README.md): documented TRS convention and normal signal use.

See [Safety and handling](../hardware/safety-and-handling.md) before external electrical connections and [Calibration](../hardware/calibration.md) for measurement planning.
