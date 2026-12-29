# Safety and handling

!!! note "Revision status"
    V2.5 is the through-hole design in development. It has never been manufactured, sold or used and will have no battery circuit. The archived V2.5 firmware is an earlier development snapshot. V3.2 is a documented reference design with a known battery-circuit defect. V3.3 is a separate development effort to correct that circuit.

Spikeling is an educational electronic model neuron. It is not a biological recording amplifier, medical device, patient-connected instrument or electrical stimulation device for living preparations. Its simulated membrane potential and model current must not be interpreted as physical voltages or currents delivered to a biological subject.

This guide applies primarily to Spikeling V3.2. Identify the actual PCB and fitted configuration before following revision-specific instructions; see [Revisions](revisions.md). For new or repaired assemblies, complete the [assembly and bring-up checks](assembly.md) before classroom use.

!!! important "Scope"
    These precautions are operating guidance, not a declaration of regulatory conformity or a substitute for a laboratory risk assessment. Verified maximum connector voltages and currents, operating temperature limits, ingress protection, battery operating limits and formal safety certification are not established by this page. Follow the local laboratory's safety procedures and the specifications of the actual power supply, instruments and components.

## Legacy V2.0–V2.4 electrical restriction

!!! warning "Do not power unremediated legacy boards"
    The original 5 V V2 interfaces require electrical review
    before powering the board or uploading modernised firmware.
    ESP32 GPIO inputs are not generally 5 V tolerant.

The documented concerns include 5 V ADC output and button
signal levels presented to ESP32 inputs, and the absence of
a guaranteed logic-high margin for 3.3 V SPI signals driving
5 V MCP3208 devices.

Compilation and reported representative-board functional
tests do not resolve these electrical limitations.

Identify the actual PCB, fitted components and supply
voltages. Have the interface compatibility addressed and
verified by a suitably qualified person before commissioning.
Do not use a successful firmware upload or an apparently
working serial connection as evidence of electrical safety.

The V2.5 design specifies a different analogue supply and
requires its own commissioning checks. Do not extrapolate
legacy V2 acceptance or V3.2 operating limits across revisions.

## Power and ESD

### Before applying power

- Inspect the PCB, USB socket, TRS jacks, cover and cables for mechanical damage, loose hardware, conductive debris or contamination.
- Place the unit on a stable, dry, non-conductive work surface with sufficient underside clearance. Do not place an exposed PCB on a metal bench or conductive antistatic bag.
- Use a known-good, compliant USB power source and cable. For newly assembled or repaired V3.2 units, begin with the battery disconnected and use the controlled USB-only commissioning procedure in [Assembly](assembly.md).
- Disconnect external signal cables during first power-up. Verify the intended source and return paths before introducing additional equipment.
- Do not feed power into signal connectors, test points or internal rails. Do not assume the presence of USB-C implies support for arbitrary USB-PD voltages.
- Stop testing if a board draws abnormal current, repeatedly resets, heats unexpectedly, smells unusual, shows smoke or has a visibly damaged connector. Disconnect power if safe to do so and isolate the unit for inspection; do not repeatedly reconnect it.

### Electrical work and ESD

Handle the board by its edges. Use an appropriate ESD-controlled workstation and grounded tools when handling or soldering an unpowered assembly. Remove USB power, battery power and all external signal cables before soldering, resistance/continuity measurements, connector replacement or mechanical modifications. Check that stored energy has dissipated before probing an unpowered circuit. Do not wear a grounding wrist strap around exposed hazardous voltages.

Live electrical measurements should be made by trained personnel using appropriate test equipment and safe probe techniques. Use the correct reference node; do not bridge adjacent pads with a probe. Refer to the [calibration guide](calibration.md) for a measurement plan and the schematic for circuit details.

### V3.2 power test points

| Test point | Net in the production IPC netlist | Interpretation |
| --- | --- | --- |
| TP1 | `+5V` | Nominal system supply |
| TP2 | `+3.3V` | Nominal digital supply |
| TP3 | `+3.3VA` | Nominal analogue supply |
| TP4 | `CELL+` | Battery-positive node; not a USB power input |

Use the appropriate return reference as established by the design and measurement arrangement. The labels describe circuit nodes, not allowable measurement tolerances. TP4 can be energised by charging circuitry even without a fitted cell; absence of the battery does not guarantee every battery-related node is at zero volts. Do not short or use these pads as power outputs. See [Assembly](assembly.md) and [Specs](../reference/specs.md).

### External signals and instrumentation

The 3.5 mm TRS connectors are signal interfaces, not headphone outputs or general-purpose power connectors. Consult the [connector reference](../reference/pinout-and-connectors.md) for port-specific functions and the electrical design for limits.

- Use a suitable stereo TRS cable and connect a verified output to a compatible input. Do not connect outputs together. Mono TS or headset TRRS plugs may short or misroute contacts.
- Set the stimulus to neutral and disconnect power before reconfiguring unfamiliar wiring. Check the breakout adapter's continuity and contact order with power removed.
- The ring may carry an encoded analogue signal. A neutral bipolar command is nominally near converter midscale, not necessarily 0 V at the connector. Do not ground the ring to force a neutral command.
- Do not assume the inputs are 5 V tolerant, bipolar-voltage tolerant or isolated. Protective components do not establish allowable continuous input limits. Do not apply a signal from a function generator or other external source until its amplitude, offset, reference and output loading have been verified against the actual circuit.
- Establish the reference relationship of interconnected devices before connecting them. Oscilloscope probe grounds and bench instruments may be earth-referenced; connecting them to the wrong node can cause a short. Do not defeat protective earth or use improvised isolation.
- Use only a verified compatible LED stimulus cable; do not drive an arbitrary load, short the output or connect the external LED to a supply rail.

For first experiments use the documented Spikeling-to-Spikeling and stimulus-loopback arrangements with compatible revisions. The dedicated J7 oscilloscope connector needs further functional verification; see [Known hardware issues](known-hardware-issues.md).

## Safe classroom use

### Before a session

An instructor or technician should identify and inspect each unit, confirm its firmware and GUI compatibility, and establish a known-good reference configuration. Use units that have passed the relevant commissioning checks. Start with low-complexity experiments: no external signals, neutral patch command, noise off, and controlled ambient light during startup. Confirm the selected neuron and clamp mode, as well as physical versus GUI control ownership.

- [ ] Inspect each PCB, cover, mounting hardware, USB socket and signal connector.
- [ ] Check the power and data cables; remove defective accessories from service.
- [ ] Verify the board starts, connects to the GUI and responds to a simple current-clamp experiment.
- [ ] Test the planned TRS and LED cable arrangements with a reference unit before distributing them.
- [ ] Keep spare known-good cables and a commissioned reference board available.
- [ ] Use USB-only operation unless a separately approved battery configuration and local procedure exist.

### During a session

Keep liquids, metal objects and loose conductive accessories away from exposed electronics. Route cables so that learners cannot pull a board off the bench or lever its connectors. Avoid excessive force on the potentiometers, switches and USB socket. Explain that software controls can override physical knobs and that a lack of response is not necessarily a broken component.

Start multi-unit experiments with one verified connection. Use the LED and buzzer controls to reduce unnecessary light or sound when required by the teaching environment. Do not stare into a bright LED at close range. The external LED is intended for stimulation of the board's photodiode, not people or animals. Offer a non-flashing or silent workflow to participants who need one.

Stop the experiment and remove a suspect unit from use if there is abnormal heat, damage, liquid ingress, persistent power faults or a suspected electrical short. Do not ask students to diagnose live circuitry or repair battery assemblies.

### Cleaning, storage and transport

Disconnect all power sources and external cables before cleaning. Remove dust with a soft ESD-appropriate brush or dry lint-free cloth as appropriate to the surface. Avoid spraying cleaning fluid directly onto the PCB, switches or connectors. Use only a material-compatible cleaner on the cover, and keep it away from electronic parts. Allow all cleaned surfaces to dry completely before reconnecting power. Do not use abrasive cleaners or aggressive solvents on acrylic artwork.

Store units dry, protected from dust, mechanical impacts and conductive debris. Avoid pressure on knobs, protruding components, connectors and the photodiode. Use suitable ESD-protective packaging for bare boards. Keep cables separately organised to prevent loading the sockets during transport.

### Preventive maintenance

| Interval or trigger | Suggested checks |
| --- | --- |
| Before a teaching session | Visual inspection, USB communication, baseline and simple functional test |
| After a session or transport | Cable damage, connector movement, loose mounting hardware, contamination |
| After repair or component replacement | Repeat unpowered inspection, USB-only bring-up and affected functional tests |
| After firmware or GUI update | Recheck communication, ownership, clamp mode and planned experimental pathways |
| Before quantitative or multi-board experiments | Repeat the relevant calibration and reproducibility checks |

Intervals are suggested operational checkpoints, not measured component service-life limits. Maintain a record of faults, repairs and test results for each unit. See [Known hardware issues](known-hardware-issues.md) for diagnostic procedures.

## LiPo / battery notes (if applicable)

The V3.2 battery circuit has a known defect. The information below identifies the historical design and review questions for a future revision.

V3.2 includes a battery connector and circuitry for single-cell charging, protection and voltage conversion. The [production BOM](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Hardware/PCB/Spikeling%203.2/production/bom.csv) and [IPC netlist](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Hardware/PCB/Spikeling%203.2/production/netlist.ipc) identify the following components.

| Designator | Component / net | Design function |
| --- | --- | --- |
| BT1 | JST XH 2-pin connector, 2.50 mm pitch | Battery interface: pin 1 `CELL+`, pin 2 `CELL-` |
| U5 | MCP73812T-420I/OT | Single-cell charger |
| U6 | BQ29700DSER | Cell protection controller |
| Q1 | FS8205A | Protection MOSFETs |
| SW1 | K3-1260D-L1 | Switch in the cell-to-boost path |
| U7 | TPS61200DRCR | Boost converter |
| U2, U8 | LM66100DCKR | USB and boost supply power paths |

The BOM's `Battery_Cell` entry refers to the connector footprint/assembly item, not an approved battery pack. A mating plug or matching wire colour is not evidence of electrical polarity. Check the actual pin numbering and assembled connector against the schematic and the cell manufacturer's documentation. The battery switch is not a proven full isolation or charging disconnect; the USB path can remain powered and the charging circuit may remain connected. Never rely on the switch alone for servicing.

!!! warning "Known V3.2 battery-circuit defect"
    Keep the battery disconnected during USB-only commissioning and routine teaching until the actual battery configuration has been separately approved. The presence of a charger, protection controller and boost converter does not establish correct charge current, protection thresholds, cell compatibility, thermal performance or safe power-path transitions. Do not fit a cell on the basis of this component list alone.

### Before enabling battery operation

A qualified person should review the editable schematic, selected cell and component datasheets and establish an approved battery configuration. Verification should include:

- Cell chemistry, voltage ratings, capacity, allowable charge and discharge currents, and any required pack protection.
- Connector pinout, actual pack polarity, mechanical retention and protection from shorting, abrasion, puncture or compression.
- Actual charger programming and measured charge behaviour, including operation with a depleted or fully charged compatible cell.
- Protection behaviour, converter startup, USB insertion/removal and battery/USB power-path transitions under defined conditions.
- Thermal behaviour during charging and operation, including the final mechanical assembly and foreseeable load conditions.
- Storage, transport, charging supervision and disposal procedures consistent with the cell manufacturer's instructions and local rules.

Do not test battery protection by deliberately shorting, overcharging, puncturing or heating an actual cell. Use a professionally designed test arrangement and appropriate simulated sources/loads where needed. Do not charge unattended or use a swollen, leaking, damaged or unusually hot battery. If a battery is smoking or burning, move away and follow the local emergency procedure; do not handle it. Dispose of damaged or spent cells through appropriate battery collection channels, not general waste.

No approved pack, charge-current value, runtime, operating temperature range or battery acceptance result is specified here. Battery validation remains a separate hardware engineering task.

## Further reading

- [Assembly and commissioning](assembly.md)
- [Electrical characterisation](calibration.md)
- [Mechanical mounting](mechanical-mounting.md)
- [Known hardware issues](known-hardware-issues.md)
- [Classroom setup](../teaching-hub/classroom-setup.md)
