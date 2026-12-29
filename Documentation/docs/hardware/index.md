# Hardware

!!! note "Revision status"
    V2.5 is the through-hole design in development. It has never been manufactured, sold or used and will have no battery circuit. The archived V2.5 firmware is an earlier development snapshot. V3.2 is a documented reference design with a known battery-circuit defect. V3.3 is a separate development effort to correct that circuit.

Spikeling is an open-hardware implementation of a computational model neuron. Its physical controls, optical input and electrical interfaces allow students to manipulate neuronal excitability, deliver stimuli, connect model neurons and observe membrane-voltage and spike signals. The embedded processor runs the model; the physical circuitry interfaces with it rather than reproducing the ionic currents of a living cell.

This section describes the hardware for educators, technicians and developers. Spikeling v3.2 is the documented reference design; V2.5 is the through-hole design in development. Identify your board before selecting firmware, components or mechanical parts.

!!! important "Educational equipment"
    Spikeling generates and receives signals associated with a computational neuron. It is not a biological recording amplifier, medical device or interface intended for connection to living subjects. A membrane potential expressed in model millivolts is not the physical voltage on a signal connector.

<a id="hardware-overview"></a>

## Hardware architecture (v3.2)

The ESP32-S3 executes the neuronal model, handles control commands and telemetry, and communicates with external analogue converters over SPI. The analogue and digital paths serve distinct functions: analogue signals represent continuously varying quantities, while digital signals can convey spike events or drive an optical stimulus.

```mermaid
flowchart TD
    A[Physical controls and analogue inputs] --> B[Two MCP3208 ADCs]
    B --> C[ESP32-S3: neuronal model and control]
    D[Digital synaptic inputs] --> C
    C <--> E[Desktop GUI via USB]
    C --> F[MCP4922 dual DAC]
    F --> G[Analogue Vm and stimulus outputs]
    C --> H[Digital axon and optical stimulus outputs]
    C --> I[RGB indicators and buzzer]
```

This functional diagram omits analogue conditioning, protection and power-distribution circuitry. It does not specify electrical wiring, voltage limits or timing guarantees.

| Subsystem | Function in v3.2 |
| --- | --- |
| ESP32-S3-WROOM-1-N4 | Embedded model, control, USB communication and digital I/O |
| Two MCP3208 ADCs | Digitise analogue synapse signals, Current-In, photodiode signal and seven physical potentiometers |
| MCP4922 dual DAC | Produces analogue membrane-voltage and stimulus-current representations |
| Digital I/O | Receives presynaptic spike events and drives axonal spike and optical stimulus outputs |
| Photodiode front end | Converts incident light into an analogue signal used by the model |
| RGB indicators and buzzer | Provide visual and audible feedback about model activity and stimulus state |
| USB-C and power circuitry | Supply the board; separate digital and analogue regulation and optional battery circuitry are present in the design |

The ADCs and DAC have 12-bit resolution (4096 nominal codes each). Resolution alone does not establish accuracy, noise, bandwidth, sampling rate or the physical voltage range of a connector. Consult the circuit and measured hardware for these quantities.

## Electrical reference

Use [Pinout and connectors](../reference/pinout-and-connectors.md) for the revision-specific connector roles, ADC/DAC channel assignments and GPIO mapping. [Specs](../reference/specs.md) distinguishes model values, converter codes and nominal electrical design quantities, including the neutral stimulus code and model versus wall-clock timing. Neither page establishes measured connector limits or battery acceptance.

## Physical and software controls

The seven potentiometers control the patch command, synapse 1 gain, synapse 2 gain, photodiode gain, stimulus frequency, stimulus strength and noise amplitude. Their effects depend on the firmware and the selected operating mode. GUI overrides may supersede physical controls. The indicators can also be enabled or disabled; their state must not be used as the sole evidence of electrical activity.

For everyday operation, see [Controls and I/O](../user-guide/controls-and-io.md) and [Hardware setup](../quickstart/hardware-setup.md). For connector assignments and electrical interpretation, see [Pinout and connectors](../reference/pinout-and-connectors.md).

<a id="build-vs-buy"></a>

## Build, buy or emulate

| Route | Suitable for | Start here |
| --- | --- | --- |
| Assembled unit | Teaching and routine experiments without PCB fabrication | [Hardware setup](../quickstart/hardware-setup.md) and [first experiment](../quickstart/first-experiment.md) |
| Build from design sources | Makers, technical staff and hardware developers | [Revisions](revisions.md), [bill of materials](bom.md), [assembly](assembly.md) and [mechanical mounting](mechanical-mounting.md) |
| Software emulator | Exploring the model without physical hardware | [Emulator mode](../user-guide/emulator-mode.md) |

The emulator does not validate real connectors, electrical loading, converter accuracy or board-to-board communication. An assembled board should still be identified and checked before first use.

## Hardware manual

| Page | Purpose |
| --- | --- |
| [Revisions](revisions.md) | Identify the physical board and its compatible design and firmware sources |
| [Bill of materials](bom.md) | Locate revision-specific production exports and plan component sourcing |
| [Assembly](assembly.md) | Inspect, assemble and bring up a board |
| [Calibration](calibration.md) | Establish and record electrical scaling and functional verification |
| [Mechanical mounting](mechanical-mounting.md) | Select cover files, mounting hardware and fit checks |
| [Known hardware issues](known-hardware-issues.md) | Review documented design limitations and troubleshoot faults |
| [Safety and handling](safety-and-handling.md) | Handle the board, power and external connections appropriately |

The individual procedures and numerical acceptance limits must be validated for the relevant board and firmware. A successful GUI connection is not a complete hardware acceptance test.

## Hardware validation roadmap

The manual records the source-based design and proposes acceptance procedures. Completion of these pages does not qualify a production batch or establish measured specifications. Use the following evidence register to track closure for the actual board revision and fitted configuration.

| Validation area | Required evidence | Reference |
| --- | --- | --- |
| Design portability and fabrication | Portable libraries, current ERC/DRC, documented exclusions, reconciled fabrication/assembly exports and first-article inspection | [Bill of materials](bom.md), [known issues](known-hardware-issues.md) |
| Electrical interfaces | Verified jack contacts, allowable voltage and loading ranges, J7 function and representative transfer measurements | [Pinout](../reference/pinout-and-connectors.md), [calibration](calibration.md) |
| Commissioning | Recorded USB-only rail measurements and functional acceptance for each board | [Assembly](assembly.md) |
| Mechanical reproducibility | Validated cover dimensions, fastener stack, underside clearance and prototype fit | [Mechanical mounting](mechanical-mounting.md) |
| Battery operation | Approved cell configuration, charging, protection, thermal and power-transition evidence | [Safety and handling](safety-and-handling.md) |
| Quantitative reproducibility | Defined test conditions, instrument uncertainty, repeated measurements and justified acceptance limits across representative boards | [Calibration](calibration.md) |

Record the hardware, firmware and GUI revisions with each result. Keep unresolved items open in the issue register until supported by appropriate evidence; neither a successful documentation build nor a passed software regression substitutes for physical qualification.

## Design sources and licence

The [Hardware repository directory](https://github.com/OpenSourceNeuro/Spikeling/tree/b8657ae6f069321f6cc683c34aa8d6272b151798/Hardware) contains KiCad design sources, manufacturing exports and mechanical files. The [PCB manufacturing README](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Hardware/PCB/README.md) provides the revision-specific file matrix. The [V3 firmware hardware mapping](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Firmware/Spikeling_V3/Hardware_settings.h) documents converter and GPIO assignments at the source revision used for this overview.

The source links above identify the documentation audit baseline, not a hardware production release. For fabrication, select and record a verified design revision and matching exports.

Hardware is licensed under [CERN-OHL-S-2.0](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/LICENSES/CERN-OHL-S-2.0.txt). See [Licence](../community/license.md) for the licensing structure of the project.
