<img align="left" src="../Documentation/Images/README/spikeling-logo.png" alt="Spikeling logo" width="160">

<a name="hardware"></a>

<h1 align="center">Spikeling Hardware</h1>
<p align="center"><strong>Open hardware for hands-on neuronal experimentation</strong></p>
<p align="center">Identify the hardware, understand its interfaces and explore the design sources.</p>
<br clear="all">

<p align="center">
  <a href="../LICENSES/CERN-OHL-S-2.0.txt"><img src="https://img.shields.io/badge/hardware-CERN--OHL--S--2.0-B58900" alt="Hardware licence CERN-OHL-S-2.0"></a>
  <a href="PCB/"><img src="https://img.shields.io/badge/design-KiCad-073642" alt="PCB design sources"></a>
  <a href="Spikeling_V3/PCB/V3.2/"><img src="https://img.shields.io/badge/PCB-v3.2%20reference-859900" alt="V3.2 portable reference design"></a>
  <a href="Spikeling_V2/"><img src="https://img.shields.io/badge/PCB-v2.5%20development-586E75" alt="V2.5 through-hole design in development"></a>
</p>

<p align="center">
  <a href="../">Home</a> · <a href="../Software/">Software</a> · <strong>Hardware</strong> · <a href="../Firmware/">Firmware</a> · <a href="../Documentation/">Documentation</a> · <a href="../Archives/">Archives</a> · <a href="../Distribution/">Distribution</a> · <a href="../Governance/">Governance</a>
</p>

<p align="center"><img src="../Documentation/Images/README/spikeling-v3.2-hero.png" alt="Assembled Spikeling v3.2 hardware" width="760"></p>
<p align="center"><sub>Spikeling v3.2 — physical controls, electrical inputs and outputs, and visual indicators for experimental neuroscience teaching.</sub></p>

Spikeling is a physical implementation of a computational model neuron. It provides hands-on access to membrane-voltage dynamics, current injection, sensory inputs and synaptic interactions. The hardware exposes the model through real electrical signals, physical controls and a USB connection to the shared desktop application. It is an educational model, not a biological acquisition amplifier or a device for connection to living subjects.

## Hardware status and electrical restrictions

> [!WARNING]
> **Do not power or upload firmware to unremediated original 5 V V2.0–V2.4 boards.** The legacy ADC and button interfaces have unresolved ESP32 electrical compatibility concerns. Representative V2.2-class H7 functional acceptance is not an electrical qualification or a retrofit. Independent revision-specific remediation and verification are required before commissioning.
>
> **V3.2 has a known battery-circuit defect.** It is a documented reference design, not an approved battery-powered design. Do not connect or operate a battery. USB-only operation applies only to existing units independently commissioned for that configuration. V3.3 is a separate development effort to correct the power circuit.
>
> **V2.5 is a through-hole design in development.** It has never been manufactured, sold or used. Its intended controller is an ESP32-WROOM-32, and it will have no battery circuit. Archived V2.5 firmware is an earlier development snapshot, not field recovery firmware.

Editable source availability, engineering comparison results and historical photographs do not establish fabrication, assembly, deployment, electrical or OSHWA certification approval. See [known hardware issues](../Documentation/docs/hardware/known-hardware-issues.md), [safety and handling](../Documentation/docs/hardware/safety-and-handling.md), [hardware limitations](KNOWN_LIMITATIONS.md) and [certification status](../Governance/OSHWA_READINESS.md). For versioned source packages and notices, see [Distribution](../Distribution/).

## Start here

| Objective | Resource |
| --- | --- |
| Identify the board you own | [Hardware generations](#hardware-generations) |
| Use an existing, appropriately commissioned board (subject to restrictions above) | [Controls and connectors](#controls-and-connectors) · [Hardware setup](../Documentation/docs/quickstart/hardware-setup.md) |
| Inspect PCB design sources and historical manufacturing exports | [PCB design and manufacturing](PCB/) |
| Inspect the mechanical design | [Cover files](#mechanical-design) |
| Identify the matching firmware and its restrictions | [Firmware](../Firmware/) |
| Plan a first experiment | [Emulator](../Software/#neuron-emulator) (no hardware) · [First experiment](../Documentation/docs/quickstart/first-experiment.md) (appropriately commissioned board only) |
| Modify the design | [Electrical architecture](#electrical-architecture) · [Contributing](#contributing) |
| Obtain editable source packets and notices | [Distribution](../Distribution/) · [PCB source and historical file references](PCB/) |

## Hardware generations

<table align="center">
  <thead>
    <tr>
      <th align="center" width="300">Spikeling V2<br><sub>ESP32 · legacy / development</sub></th>
      <th align="center" width="300">Spikeling V3<br><sub>ESP32-S3 · USB-C</sub></th>
      <th align="center" width="300">Spikeling V4<br><sub>Future generation</sub></th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td align="center" width="300"><a href="Spikeling_V2/"><img src="https://img.shields.io/badge/Hardware-2.5%20development-586E75" alt="V2.5 hardware in development"></a> <a href="../Firmware/Spikeling_V2.5/"><img src="https://img.shields.io/badge/Firmware-V2.5-268BD2" alt="V2.5 firmware source"></a></td>
      <td align="center" width="300"><a href="Spikeling_V3/PCB/V3.2/"><img src="https://img.shields.io/badge/Hardware-3.2%20reference-859900" alt="V3.2 hardware reference design"></a> <a href="../Firmware/Spikeling_V3/"><img src="https://img.shields.io/badge/Firmware-V3-268BD2" alt="V3 firmware source"></a></td>
      <td align="center" width="300"><img src="https://img.shields.io/badge/Hardware-Pending-777777" alt="V4 hardware not yet documented"> <img src="https://img.shields.io/badge/Firmware-Pending-777777" alt="V4 firmware not yet documented"></td>
    </tr>
  </tbody>
</table>

Identify the PCB silkscreen and actual assembly with power disconnected. USB connector type is a useful clue, not a substitute for revision identification. [Archived versions](../Archives/) and the [historical documentation archive](../Documentation/Archives/) preserve older references; V4 is a future placeholder, not a documented manufacturing target.

| Revision | Design reference | Firmware |
| --- | --- | --- |
| V2.0–V2.4 | [Historical versions](../Archives/Spikeling_V2/) — original 5 V interfaces; restriction above | [V2](../Firmware/Spikeling_V2/) |
| V2.5 | [Through-hole development status](Spikeling_V2/); [earlier design](PCB/Spikeling%202.5/) | [V2.5 development](../Firmware/Spikeling_V2.5/); historical acquisition record, test-board revision unconfirmed |
| V3.2 | [Portable KiCad project](Spikeling_V3/PCB/V3.2/) — battery defect | [V3](../Firmware/Spikeling_V3/) |
| V3.3 | Separate power-circuit correction in development | No qualified successor established here |

The following describes the **earlier documented V2.5 snapshot**, not the specification of the in-development through-hole redesign, alongside the V3.2 reference.

| Characteristic | Earlier V2.5 design / firmware target | V3.2 reference |
| --- | --- | --- |
| Controller | ESP32-DEVKITC-32D design | ESP32-S3-WROOM-1-N4 |
| USB interface | Mini-USB, USB-to-UART bridge (CP210x) | USB-C, native USB serial |
| Analogue acquisition | Two MCP3208 12-bit ADCs (nominal 3.3 V development target) | Two MCP3208 12-bit ADCs |
| Analogue output | ESP32 internal DACs in the earlier target | Dual-channel MCP4922 12-bit DAC |
| Power | USB-powered design; no battery planned for the through-hole redesign | USB power; battery circuitry included but defective |
| Neuron mode selection | On-board mode control in the earlier workflow | GUI-driven mode selection |
| Firmware | [V2.5 development target](../Firmware/Spikeling_V2.5/) | [V3 target](../Firmware/Spikeling_V3/) |

See [revision identification](../Documentation/docs/hardware/revisions.md), the [V2 H7 acceptance record](../Firmware/V2-H7-migration-acceptance.md) and [V2.5 M2.5 acquisition acceptance record](../Firmware/V2-M2.5-acquisition-acceptance.md). The latter is an earlier acceptance record for the development firmware target. Its actual physical test-board revision remains unconfirmed; its V2.5 configuration label must not be interpreted as acceptance of a manufactured V2.5 through-hole board. Original V2 firmware is a separate target with nominal 5 V ADC circuitry.

The desktop application is shared across generations; compatibility and feature availability still depend on the board, firmware and GUI revision. Do not assume that a V3 firmware binary or every V3 experiment is compatible with V2 hardware.

## Electrical architecture

The v3.2 design combines a real-time embedded neuron model with analogue and digital interfaces. Two external MCP3208 converters digitise analogue inputs and front-panel potentiometers. The ESP32-S3 processes these signals and generates neuronal activity; an MCP4922 provides two analogue output channels for membrane voltage and stimulus. Dedicated digital pathways carry timing or spike events and drive indicators.

| Subsystem | v3.2 components and function |
| --- | --- |
| Embedded processing | ESP32-S3-WROOM-1-N4; model execution, communication and I/O |
| Analogue input | Two MCP3208 12-bit ADCs; synapses, current input, photodiode and physical controls |
| Analogue output | MCP4922 12-bit dual DAC; encoded model membrane-voltage and stimulus signals |
| Optical input | BPW34S-Z photodiode and associated analogue front end |
| Visual and audio feedback | RGB indicators, digital spike buzzer and physical controls |
| USB and power | USB-C; LM66100 devices, TPS62162 buck regulator and TPS7A2033 LDO |
| Battery circuitry | MCP73812 charger, BQ29700 protection controller and TPS61200 converter in the historical design; known defect, no battery-operation approval |

Component names above describe the [historical V3.2 BOM export](PCB/Spikeling%203.2/production/bom.csv) and [firmware hardware mapping](../Firmware/Spikeling_V3/Hardware_settings.h). For design inspection use the [portable schematic and PCB with their project-local libraries](Spikeling_V3/PCB/V3.2/). Earlier library-path and imported-symbol findings apply to the historical design files; the portable packet resolves the documented source lookup dependency, not electrical or manufacturing qualification. Historical BOM and manufacturing exports may not match the editable packet; they are not ordering instructions or an approved assembly list.

## Controls and connectors

The exact legends and behaviour depend on the board and firmware. The V3.2 teaching-facing controls adjust the patch command (including injected current in current clamp), stimulus frequency and strength, noise, photodiode gain and the gain of two synaptic inputs. Reset, buzzer and LED controls depend on generation; physical controls may be superseded by GUI settings. On an existing unit commissioned for the intended configuration, consult [device setup](../Documentation/docs/quickstart/hardware-setup.md), [safety and handling](../Documentation/docs/hardware/safety-and-handling.md) and the [matching firmware](../Firmware/). The photographs below document V3.2, not the developing V2.5 layout or an approved successor.

<p align="center"><img src="../Documentation/Images/README/spikeling-v3.2-top.png" alt="Top-down photograph of the populated Spikeling v3.2 PCB, showing its controls, components and connectors" width="820"></p>
<p align="center"><sub>Spikeling v3.2 — top view of the populated physical PCB. Consult the schematic and port-specific documentation for electrical connections.</sub></p>

<p align="center"><img src="../Documentation/Images/README/spikeling-v3.2.png" alt="Annotated top view of Spikeling v3.2 identifying seven physical knobs, the photodiode, reset and indicator controls, and the labelled signal connector positions" width="100%"></p>
<p align="center"><sub>Spikeling v3.2 — annotated photograph of the assembled board. Connector callouts identify the labelled edge positions; refer to the schematic for pin assignments and electrical limits.</sub></p>

### TRS signal convention

The V3.2 design uses 3.5 mm TRS connectors. This is the intended functional convention for the standard axon, synapse and stimulus ports, not a verified physical pin-number or custom-cable drawing. Direction and available contacts are port-specific.

| Contact | Signal convention |
| --- | --- |
| Tip (T) | Digital signal, such as a spike or stimulus marker |
| Ring (R) | Analogue signal, such as encoded membrane voltage or stimulus |
| Sleeve (S) | Signal ground/reference |

| Port or connection | Typical use |
| --- | --- |
| Axon output | Send presynaptic voltage and spike events to another unit |
| Synapse 1 / Synapse 2 | Receive a compatible presynaptic signal; adjust synaptic gain and polarity |
| Stimulus output | Output a stimulus waveform or drive a suitable LED stimulus cable |
| Current-In | Receive a compatible analogue input for current injection; operation depends on clamp mode and firmware |
| Photodiode | On-board optical sensor (not a TRS input) |
| Dedicated oscilloscope connector (J7) | Functional direction and contact assignments require verification; do not assume two driven outputs |

> [!IMPORTANT]
> The simulated membrane potential displayed in mV is not the physical voltage on the TRS ring. Likewise, model current units are not necessarily amperes. Verify connector direction, voltage range, scaling, common reference and loading from the relevant schematic and measured hardware before connecting external equipment. Do not connect two outputs together, short a signal with an unsuitable cable, or connect the board to a person, animal or biological preparation. Refer to [the V3.2 connector reference](../Documentation/docs/reference/pinout-and-connectors.md); the precise contact mapping and electrical limits still require verification.

### Physical neuronal networks

Physical neuronal networks use compatible axon-to-synapse paths to demonstrate coincidence detection, inhibition and other network motifs. The photograph is an illustration of that experimental concept, not evidence that every pictured configuration is electrically qualified. Only use existing units commissioned for the intended USB-only configuration after verifying signal direction, electrical compatibility, loading, reference, cable wiring and firmware compatibility. Do not connect an unremediated V2 board or a V3.2 battery. See [network experiment](../Documentation/docs/experiments/network-two-units.md) and [safety and handling](../Documentation/docs/hardware/safety-and-handling.md).

<p align="center"><img src="../Documentation/Images/README/spikeling-v3.2-network.png" alt="Physically connected Spikeling v3.2 units" width="900"></p>
<p align="center"><sub>Interconnected Spikeling units — historical illustration of physical electrical coupling between computational model neurons.</sub></p>

## Technical specifications and limits

The documented v3.2 hardware includes two 12-bit ADCs, one dual-channel 12-bit DAC, native USB communication and separate digital and analogue regulation circuitry. Converter resolution is not a guarantee of measurement accuracy, bandwidth or temporal precision.

Electrical input and output limits, rail tolerances, signal calibration, board dimensions, timing and inter-board variation require revision-specific verification from design and measured hardware; V3.2 battery operation remains blocked. Numerical values that have not been verified are deliberately not specified here. Consult the [specifications](../Documentation/docs/reference/specs.md), [pinout](../Documentation/docs/reference/pinout-and-connectors.md) and [calibration](../Documentation/docs/hardware/calibration.md) references for documented values, evidence and outstanding characterisation.

## PCB design and manufacturing

The [PCB reference directory](PCB/) distinguishes the portable V3.2 design from earlier V2.5 and V3.2 trees. Use the [PCB design and manufacturing reference](PCB/README.md) for the full historical file matrix, qualification limitations and source notices. These files are not approved manufacturing instructions.

<p align="center"><img src="../Documentation/Images/README/spikeling-v3.2-pcb-render.png" alt="KiCad 3D render of the Spikeling v3.2 PCB" width="820"></p>
<p align="center"><sub>Spikeling v3.2 — KiCad 3D design preview. The render illustrates the design; it is not a manufacturing or electrical acceptance record.</sub></p>

| Resource | Earlier V2.5 files (historical) | V3.2 reference |
| --- | --- | --- |
| Design folder | [Earlier V2.5](PCB/Spikeling%202.5/) | [Portable design](Spikeling_V3/PCB/V3.2/) · [Earlier V3.2 tree](PCB/Spikeling%203.2/) |
| KiCad project | [Earlier project](PCB/Spikeling%202.5/Spikeling_V2.5.kicad_pro) | [Portable project](Spikeling_V3/PCB/V3.2/Spikeling_v3.2.kicad_pro) |
| Schematic | [Earlier schematic](PCB/Spikeling%202.5/Spikeling_V2.5.kicad_sch) | [Portable schematic](Spikeling_V3/PCB/V3.2/Spikeling_v3.2.kicad_sch) · [Historical PDF](PCB/Spikeling%203.2/Spikeling_v3.2.pdf) |
| PCB layout | [Earlier PCB](PCB/Spikeling%202.5/Spikeling_V2.5.kicad_pcb) | [Portable PCB](Spikeling_V3/PCB/V3.2/Spikeling_v3.2.kicad_pcb) |
| Historical fabrication archive | [ZIP](PCB/Spikeling%202.5/production/Spikeling_V2.5.zip) | [ZIP](PCB/Spikeling%203.2/production/Spikeling_v3.2.zip) |
| Historical production BOM | [BOM](PCB/Spikeling%202.5/production/bom.csv) | [BOM](PCB/Spikeling%203.2/production/bom.csv) |
| Historical placement | [Positions](PCB/Spikeling%202.5/production/positions.csv) | [Positions](PCB/Spikeling%203.2/production/positions.csv) |

Keep the V3.2 project libraries and [source-release notices](Spikeling_V3/PCB/V3.2/Source-Release-Notices/) together with the editable files; see the [versioned PCB source packet](https://github.com/OpenSourceNeuro/Spikeling/releases/tag/pcb-v3.2-source-r1). The release page distinguishes the original archive from its updated-link copy; release notes identify the KiCad files as unchanged. The old [`BoM.csv`](BoM.csv) describes older hardware, not V3.2. Cover and other mechanical assets are outside that PCB source packet.

> [!WARNING]
> Manufacturing exports are historical and may differ from editable sources. The earlier V2.5 PCB retains 52 DRC errors and 98 warnings under the KiCad 10.0.1 comparison configuration; migration equivalence is not design-rule acceptance. The historical [V3.2 DRC report](PCB/Spikeling%203.2/DRC.rpt) lists 18 excluded violations (including USB-connector hole-clearance errors), plus ignored checks. Neither establishes manufacturing readiness. No new fabrication or assembly is approved; see [limitations](KNOWN_LIMITATIONS.md) and [known hardware issues](../Documentation/docs/hardware/known-hardware-issues.md).

## Mechanical design

The [`Cover/`](Cover/) directory contains existing V3 mechanical cover artwork and fabrication formats, outside the V3.2 PCB source release. The files are historical design references, not instructions to cut or assemble a new enclosure. Dimensions, mounting-hole locations, material, fasteners, insulation and clearances require verification against an identified board; consult individual component terms.

| Resource | File |
| --- | --- |
| Editable artwork | [Illustrator source](Cover/Spikeling-v3_Cover.ai) |
| Cutting geometry | [DXF](Cover/SpikelingV3_CoverFront_Cut.dxf) · [DWG](Cover/SpikelingV3_CoverFront_Cut.dwg) |
| Laser project | [RLD](Cover/Spikeling3.2.rld) |
| Engraving artwork | [PNG](Cover/SpikelingV3_CoverFront_Engraving.png) · [BMP](Cover/SpikelingV3_CoverFront_Engraving.bmp) |

<p align="center"><img src="../Documentation/Images/README/spikeling-v3-cover-cut.png" alt="Spikeling V3 cover cutting artwork preview" width="430"> <img src="../Documentation/Images/README/spikeling-v3-cover-engraving.png" alt="Spikeling V3 cover engraving artwork preview" width="430"></p>
<p align="center"><sub>Cover artwork previews — cutting and engraving. Historical design references, not production-ready drawings. Credit: Agathe Berenger and Maxime J. Y. Zimmermann (joint cover artwork).</sub></p>

The [`Design/`](Design/) directory contains graphical artwork used by the project and is distinct from the electrical PCB and mechanical fabrication sources. Do not infer enclosure dimensions from GUI artwork or photographs.

## Assembly and bring-up

The following is a **qualification framework**, not a sequence for building or powering a new unit. New fabrication, assembly and commissioning have not been approved by this documentation; the revision restrictions above take precedence over general setup instructions.

- Identify the revision, fitted configuration, schematic, BOM, placement and fabrication files; establish their consistency.
- Assess workmanship, component orientation, connector alignment, mechanical fit, shorts, polarity, ESD and ground/reference paths with all power removed.
- Resolve electrical and power defects and independently verify the intended operating configuration before any live testing. No powering or uploading to unremediated legacy V2; no V3.2 battery connection.
- For an existing board already commissioned for an appropriate configuration, record the matching firmware, GUI, serial behaviour, calibration and function-specific evidence. Communication alone cannot qualify hardware.
- Assess signal scaling, control responses, indicators, photodiode, inter-unit compatibility, enclosure clearances and any relevant measurement uncertainties separately.

The [assembly reference](../Documentation/docs/hardware/assembly.md), [safety and handling](../Documentation/docs/hardware/safety-and-handling.md) and [calibration](../Documentation/docs/hardware/calibration.md) cover the corresponding review topics, subject to the restrictions on this page. A validated new-design assembly guide, battery operating procedure and complete acceptance record are not established.

## Troubleshooting

For existing units independently commissioned for the intended configuration only; the table does not override the revision-specific stop conditions above.

| Symptom | First checks |
| --- | --- |
| No serial port | Data-capable USB cable, board generation, CP210x driver for V2, OS permissions and power |
| GUI cannot connect | Correct port, matching firmware, other serial applications closed; follow [quickstart troubleshooting](../Documentation/docs/quickstart/troubleshooting.md) |
| Incorrect analogue readings | Port selection, cable, common reference, documented electrical scaling and calibration |
| No synaptic response | Axon-to-synapse wiring, compatible signals, presynaptic activity and selected gain/polarity |
| No optical response | Correct photodiode stimulus, gain, LED cable and firmware state |
| Abnormal power behaviour | Disconnect power if safe, remove from service and seek qualified inspection; do not repeatedly reconnect |

Record the PCB, firmware and GUI revisions together with measurement conditions when reporting faults. A working serial connection alone is not evidence of complete hardware acceptance.

## Contributing

Hardware contributions are welcome, including schematic and PCB improvements, revision-specific BOM corrections, proposed manufacturing-export corrections, verified electrical specifications, assembly photographs and reproducible calibration methods. Open an [issue](https://github.com/OpenSourceNeuro/Spikeling/issues) or a focused [pull request](https://github.com/OpenSourceNeuro/Spikeling/pulls) with the affected revision, rationale, design-source changes, fabrication impact, firmware compatibility and test evidence. Preserve source files and identify any externally sourced libraries or components.

## Licence and attribution

Original project hardware design is licensed under the [CERN Open Hardware Licence Version 2 — Strongly Reciprocal (CERN-OHL-S-2.0)](../LICENSES/CERN-OHL-S-2.0.txt). Retain applicable design notices and source-location information. The software and firmware use [GPL-3.0-or-later](../LICENSES/GPL-3.0-or-later.txt), subject to file-level and third-party notices. The V3.2 packet has its own [rights register](Spikeling_V3/PCB/V3.2/Source-Release-Notices/FILE-RIGHTS.json) and [attribution](Spikeling_V3/PCB/V3.2/Source-Release-Notices/NOTICE.md); original design, retained/adapted library material and other portions have separate terms. The earlier archive licences and third-party notices remain applicable. See the [main README](../) for scientific citation and contributor attribution.

Original rights-cleared documentation prose is licensed under [CC BY-SA 4.0](../LICENSES/CC-BY-SA-4.0.txt); design files, software, firmware and third-party materials retain their own terms. Existing photographs, logos and other illustrations are not relicensed by this README; consult specific asset and attribution notices. See the [repository licensing policy](../Governance/LICENSING.md).

Principal hardware developer: Maxime J. Y. Zimmermann. See [authors and contributors](../Governance/AUTHORS.md) and [project provenance](../Governance/PROVENANCE.md) for historical development and artwork credits.
