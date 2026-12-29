# Assembly and hardware bring-up

!!! note "Revision status"
    V2.5 is the through-hole design in development. It has never been manufactured, sold or used and will have no battery circuit. The archived V2.5 firmware is an earlier development snapshot. V3.2 is a documented reference design with a known battery-circuit defect. V3.3 is a separate development effort to correct that circuit.

This guide describes a staged commissioning workflow for newly manufactured Spikeling boards. It is intended for technicians, makers and educators assembling hardware, rather than students connecting an already commissioned unit.

The main target is PCB revision **V3.2**. V2.5 is still in development. Its earlier project files are historical references.

!!! important "Scope and evidence"
    This is a source-based assembly and acceptance framework, not a fully validated manufacturing work instruction. A complete photographic sequence, approved population variants, soldering profiles and measured acceptance tolerances are not yet available. Record results for each physical board. Do not treat a successful GUI connection as complete hardware acceptance.

Start with [Revisions](revisions.md), [Bill of materials](bom.md), [Specs](../reference/specs.md) and [Pinout and connectors](../reference/pinout-and-connectors.md). For an already commissioned board, use the [hardware setup quickstart](../quickstart/hardware-setup.md).

## Choose the starting point

| Starting point | Required work |
| --- | --- |
| Bare PCB | Confirm fabrication acceptance, prepare the complete revision-specific parts list and populate the board using an appropriate assembly process. |
| Partially assembled PCBA | Inspect the supplied assembly, reconcile every omitted or manually fitted part, and complete population. |
| Fully assembled PCBA | Inspect workmanship, confirm the ordered population and perform electrical and functional commissioning. |
| Previously commissioned unit | Inspect for damage and repeat relevant tests after repair, hardware changes or firmware updates. |

For bare boards, small-pitch surface-mount components and the ESP32-S3 module require suitable equipment and experience. Outsourced SMT assembly is a practical route. The presence of a component in the BOM or placement file does not establish whether the assembly service will fit it.

## Tools

| Equipment | Purpose |
| --- | --- |
| ESD-safe workstation and suitable handling equipment | Protect sensitive semiconductors and prevent accidental shorts. |
| Magnification and good lighting | Inspect solder joints, polarity, connector pins and small-pitch components. |
| Temperature-controlled soldering station, suitable solder and flux | Fit remaining components where the chosen assembly process requires manual soldering. |
| Digital multimeter and insulated fine probes | Unpowered continuity checks and powered rail measurements. |
| Suitable current-limited USB power/test arrangement | Initial electrical bring-up without risking a computer USB port. |
| Known-good data-capable USB cable and computer | Firmware installation and GUI testing after electrical checks. |
| Known-good 3.5 mm TRS cable, compatible LED stimulus cable and second commissioned unit | Loopback, optical and inter-unit tests. |
| Oscilloscope and compatible TRS breakout | Observe analogue outputs and digital events once grounding and loading have been verified. |

Use fume extraction and appropriate eye protection when soldering or trimming leads. Disconnect all power sources before rework. Do not use a battery as the initial bring-up supply.

## Soldering order

### Before population

1. Identify the PCB revision from the silkscreen and purchase/order record.
2. Compare the selected schematic, layout, production BOM and placement file with the actual board and assembly order.
3. Mark each component as fitted, to be fitted manually, intentionally omitted with a documented reason, or unresolved. Do not infer a do-not-populate decision from a missing supplier identifier.
4. Check packages, pin numbering, orientation, polarity and mechanical clearances against the design and manufacturer data. Resolve discrepancies before soldering.

### V3.2 population checkpoints

Use the following table to plan the remaining work, not as a mandatory manual soldering order. The exact sequence depends on the supplier's assembly process and component accessibility.

| Group | Designators or parts | Check before fitting |
| --- | --- | --- |
| SMT electronics | U1–U15, passives, protection devices, transistors and LEDs | Correct part, package, pin 1, polarity, solder quality and module antenna clearance. |
| USB interface | J1 | Connector alignment, intact anchors and absence of shorts between closely spaced pads. |
| Signal connectors | J2–J7 | Correct footprint, orientation, contact assignment and full seating; J7 is on the bottom in the production placement export. |
| Physical controls | VR1–VR7, SW1–SW5 | Correct 10 kΩ potentiometer variants, centre-detent versus smooth action, switch fit and access. |
| Optical and audio elements | D13, D15, D16, B1 | Photodiode and LED polarity, optical alignment, buzzer type and mechanical clearance. D15 is listed on the bottom side. |
| Battery connector | BT1 | Bottom-side placement and polarity; leave the battery disconnected during USB commissioning. |
| Test points and mounting holes | TP1–TP4, H1–H4 | Accessible pads and clear mounting holes; these are not automatically discrete parts to order. |

For manual completion of a PCBA, inspect inaccessible or underside joints before adding taller parts, align the connectors and controls before final soldering, and protect the board from heat and mechanical stress. Do not substitute generic soldering temperatures or reflow profiles for component-specific and process-specific limits.

Keep the cover and other mechanical hardware off until electrical inspection and bring-up are complete. See [Mechanical mounting](mechanical-mounting.md).

Reference images: [V3.2 populated PCB, top view](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Documentation/Images/README/spikeling-v3.2-top.png), [annotated controls and connectors](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Documentation/Images/README/spikeling-v3.2.png). These photographs are visual references, not inspection standards or a complete assembly sequence.

## Inspection and bring-up

Proceed through the gates in order. If a gate fails, disconnect power, investigate and repeat the affected tests before moving on. For a batch, commission a first article before repeating the procedure on the remaining units.

### Gate A — Unpowered inspection

- [ ] Revision, assembly order and actual population agree.
- [ ] No visible solder bridges, damaged parts, lifted pads or loose conductive debris.
- [ ] Polarised parts, IC pin 1 and connector orientation checked.
- [ ] Controls, connectors and mounting holes mechanically aligned.
- [ ] Battery, external signal cables and USB disconnected.
- [ ] Supply-to-ground and adjacent critical nets checked for unintended shorts against the schematic.

Capacitors can affect resistance readings. There is no universal resistance threshold established for this board. A continuity beep alone cannot establish that a rail is shorted or healthy. Compare with the design and, where possible, a known-good unit under the same conditions.

### Gate B — Initial USB-only power

1. Place the board on a stable, non-conductive work surface with accessible test points.
2. With the optional battery and all signal cables disconnected, power the board using a suitable current-limited USB test arrangement. Verify that the supply arrangement respects USB and board requirements; do not inject power directly into the test pads.
3. Monitor supply behaviour and inspect for unexpected heating, smell or excessive current. Disconnect immediately if abnormal behaviour occurs.
4. Measure the applicable rails with a multimeter, using the correct board ground reference identified in the design. Avoid bridging adjacent test pads with the probe.
5. Record the observed voltages and supply current, the equipment and the power conditions. Compare with component requirements and an approved acceptance envelope before declaring a pass.

#### V3.2 rail test points

| Test point | Net in stored production netlist | Expected condition for USB-only bring-up |
| --- | --- | --- |
| TP1 | `+5V` | Nominal 5 V system rail. |
| TP2 | `+3.3V` | Nominal 3.3 V digital rail. |
| TP3 | `+3.3VA` | Nominal 3.3 V analogue rail. |
| TP4 | `CELL+` | Battery-positive node; no universal USB-only target established. |

These assignments come from the stored V3.2 IPC netlist. Nominal labels are not measured tolerance bands. Verify the actual board and ground reference before probing. TP4 is not an external supply input or a valid test of battery operation with no cell attached.

!!! warning "Stop condition"
    Do not connect a board with unresolved power faults to a computer or another Spikeling. Do not bypass fuses, protection circuitry or current limiting to obtain a successful power-up. No battery commissioning procedure is validated here.

### Gate C — Firmware and communication

Once the electrical power checks are satisfactory:

1. Use a known-good data-capable USB cable to connect the board to the computer.
2. Identify the newly enumerated serial device. For V3.2 use the ESP32-S3 firmware; V2.5 remains a development target.
3. Close the GUI and other serial applications while flashing. Follow the [firmware flashing guide](../quickstart/flash-firmware.md) and [firmware build instructions](../firmware/build-and-flash.md) for the applicable generation.
4. Record the firmware commit or release and the toolchain configuration used. Confirm that compilation and upload complete successfully.
5. Restart the board under stable ambient illumination, with the optical stimulus off and no non-neutral Current-In command. The V3 firmware samples the photodiode baseline and attempts a Current-In zero acquisition during startup. The external command may need a stable neutral level later to arm; do not mistake an unarmed input for a calibrated one.
6. Close the flashing/monitoring application, launch the matching GUI, select the correct serial port and connect manually. Verify that live telemetry appears and responds to a simple control change.
7. Disconnect and reconnect using the GUI, then perform a power-cycle check. Record failures or unexpected resets.

### Gate D — Functional acceptance

Begin in current clamp using a documented neuron preset and neutral input conditions. Set bipolar controls to their neutral positions and noise amplitude to zero. Check which controls are owned by the physical board or GUI before interpreting a response. Use a known-good cable or reference unit for each external test and change one variable at a time.

| Test | Procedure | Expected qualitative result |
| --- | --- | --- |
| D1 — Baseline | Select a known preset and observe with neutral inputs. | Stable, preset-appropriate behaviour and no unintended drive. Some presets may spike spontaneously. |
| D2 — Patch control | Vary the physical patch knob in both directions in CC; test GUI override and release where supported. | Appropriate signed command and return to neutral; control ownership behaves as selected. |
| D3 — Vm and spikes | Evoke spikes with a suitable preset; observe GUI, axon analogue output and digital output using compatible instrumentation. | Vm varies with model state; digital spike events correspond to indicated spikes. A spike LED alone is not proof of correct electrical output. |
| D4 — Indicators | Exercise LED and buzzer controls independently, including GUI synchronisation where supported. | Indicators toggle independently without changing the model or axonal spike transmission. |
| D5 — Stimulus controls | Exercise frequency and strength, including positive, negative and neutral commands. | Waveform and timing change as commanded; analogue neutral is midscale, not ground. Optical PWM and status indicators are distinct signals. |
| D6 — Current-In | Loop a compatible Stimulus Out into Current-In; establish neutral before applying positive and negative commands in CC. | Signed current response after zero acquisition, with neutral return and no persistent unintended drive. |
| D7 — Voltage clamp | Select VC; test a bounded holding command and a compatible external voltage-step command if supported. | Vm follows the selected clamp mode/solver; Current-In acts as a voltage command, not an additional CC injection. No false spike indication in VC. |
| D8 — Optical input | Use the compatible LED stimulus cable to illuminate the photodiode at fixed geometry; vary photodiode gain. | A light-dependent response changes with gain and polarity, returning towards baseline when stimulation ceases. |
| D9 — Synapse 1 | Connect a known-good presynaptic axon output to Synapse 1; test positive, negative and neutral gain. | Event-related synaptic response with appropriate polarity; neutral gain suppresses its contribution. |
| D10 — Synapse 2 | Repeat D9 independently for Synapse 2. | Corresponding response on the second input without unintended cross-channel activation. |
| D11 — Noise | Vary noise amplitude from zero and return to zero. | Increased model-current variability when enabled and removal of the noise contribution at zero. |
| D12 — Recording and reconnection | Record a short trace; stop recording, disconnect and reconnect. | Valid trace/export and restored communication without abnormal behaviour. |

These are qualitative functional checks, not a substitute for amplitude, latency, bandwidth or accuracy measurements. For the physical network tests, use matched compatible board/firmware configurations and record board speed. For J7, follow the limitations documented in [Pinout and connectors](../reference/pinout-and-connectors.md); do not assume an independently driven stimulus signal.

See [Controls and I/O](../user-guide/controls-and-io.md), [First experiment](../quickstart/first-experiment.md), [Synapses and inputs](../experiments/synapses-and-inputs.md) and [Calibration](calibration.md).

### Gate E — Final mechanical and operational inspection

After electrical and functional checks pass, disconnect power and fit the appropriate cover, spacers and fasteners. Confirm clearance from components and solder joints, access to controls and connectors, optical access and absence of PCB flex. Reconnect USB and repeat the relevant power, controls and communication checks. Record any degradation after fitting the cover.

Battery operation and any optional or modified subsystems require separate acceptance. A USB-only pass does not establish battery readiness or compatibility with arbitrary external instrumentation.

## Common assembly mistakes

| Symptom or finding | Investigate first |
| --- | --- |
| No USB enumeration | Rail checks, USB connector soldering, data cable, correct board target and boot/reset state. |
| Repeated resets or heating | Disconnect power; inspect rail shorts, supply stability, component placement and polarity. |
| Analogue input or output stuck at a rail | Converter supply/reference, solder joints, signal conditioning, connector contacts and calibration. |
| Controls reversed, noisy or ineffective | Potentiometer variant, soldering, ADC channel and firmware/GUI ownership. |
| No optical response | Photodiode polarity, amplifier population, ambient baseline, LED cable and gain. |
| No synaptic response | Correct TRS cable, source spike output, input wiring, gain and board-speed compatibility. |
| One indicator fails | Indicator polarity, solder joints, driver circuit and enable state. |
| Fault occurs after mounting cover | Mechanical interference, conductive fastener contact, PCB flex or connector obstruction. |

Use [Known hardware issues](known-hardware-issues.md), [Safety and handling](safety-and-handling.md) and [Quickstart troubleshooting](../quickstart/troubleshooting.md) for further guidance. Do not repeatedly power a visibly damaged or electrically suspect assembly.

## Commissioning record

Keep a record per unit. Mark each test PASS, FAIL, NOT TESTED or NOT APPLICABLE with a reason; retain measurements and traces rather than relying solely on a ticked checklist.

| Field | Record |
| --- | --- |
| Unit identity | Serial or local asset ID; PCB revision; assembly batch. |
| Design and production sources | Git commit, fabrication bundle, BOM/placement revisions, population deviations and manufacturer. |
| Firmware and software | Firmware release/commit, toolchain, GUI version and operating system. |
| Power conditions | USB source, battery disconnected/connected, equipment, observed current and rail voltages. |
| Functional configuration | Preset, clamp mode, board speed, input/control ownership, cables and reference unit. |
| Gate results | A–E and D1–D12, with dates, tester and observations. |
| Outstanding issues | Rework, failed or deferred tests, unvalidated options and disposition. |

A board is ready for its intended deployment only when the relevant gates have passed and unresolved safety or functional issues have been addressed. Keep quantitative characterisation separate from this qualitative commissioning record.

## Source evidence

The V3.2 component designators, bottom-side placement information and rail test-point mappings were checked against these repository files at commit `b8657ae6f069321f6cc683c34aa8d6272b151798`:

- [Production BOM](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Hardware/PCB/Spikeling%203.2/production/bom.csv), [placement CSV](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Hardware/PCB/Spikeling%203.2/production/positions.csv) and [IPC netlist](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Hardware/PCB/Spikeling%203.2/production/netlist.ipc).
- [V3 startup and model loop](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Firmware/Spikeling_V3/Spikeling_V3.ino) and [Current-In and clamp implementation](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Firmware/Spikeling_V3/Clamp_functions.h).
- [Hardware README](https://github.com/OpenSourceNeuro/Spikeling/tree/b8657ae6f069321f6cc683c34aa8d6272b151798/Hardware/) and [PCB manufacturing README](https://github.com/OpenSourceNeuro/Spikeling/tree/b8657ae6f069321f6cc683c34aa8d6272b151798/Hardware/PCB/).

Use the actual design revision selected for manufacturing if it differs from this evidence snapshot. The procedure above has not been executed on a physical board as part of this documentation pass.
