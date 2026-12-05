<img align="left" src="../Documentation/Images/README/spikeling-logo.png" alt="Spikeling logo" width="160">

<h1 align="center">Spikeling Hardware</h1>
<p align="center"><strong>Open hardware for hands-on neuronal experimentation</strong></p>
<p align="center">Identify, build, connect and extend the physical Spikeling platform.</p>
<br clear="all">

<p align="center">
  <a href="../LICENSES/CERN-OHL-S-2.0.txt"><img src="https://img.shields.io/badge/hardware-CERN--OHL--S--2.0-B58900" alt="Hardware licence CERN-OHL-S-2.0"></a>
  <a href="PCB/"><img src="https://img.shields.io/badge/design-KiCad-073642" alt="PCB design sources"></a>
  <a href="PCB/Spikeling%203.2/"><img src="https://img.shields.io/badge/current%20PCB-v3.2-859900" alt="Current documented PCB revision 3.2"></a>
  <a href="PCB/Spikeling%202.5/"><img src="https://img.shields.io/badge/legacy%20PCB-v2.5-586E75" alt="Legacy PCB revision 2.5"></a>
</p>

<p align="center">
  <a href="../">Home</a> · <a href="../Software/">Software</a> · <strong>Hardware</strong> · <a href="../Firmware/">Firmware</a> · <a href="../Documentation/">Documentation</a>
</p>

<p align="center"><img src="../Documentation/Images/README/spikeling-v3.2-hero.png" alt="Assembled Spikeling v3.2 hardware" width="760"></p>
<p align="center"><sub>Spikeling v3.2 — physical controls, electrical inputs and outputs, and visual indicators for experimental neuroscience teaching.</sub></p>

Spikeling is a physical implementation of a computational model neuron. It provides hands-on access to membrane-voltage dynamics, current injection, sensory inputs and synaptic interactions. The hardware exposes the model through real electrical signals, physical controls and a USB connection to the shared desktop application. It is an educational model, not a biological acquisition amplifier or a device for connection to living subjects.

## Start here

| Objective | Resource |
| --- | --- |
| Identify the board you own | [Hardware generations](#hardware-generations) |
| Connect and use an assembled board | [Controls and connectors](#controls-and-connectors) · [Hardware setup](../Documentation/docs/quickstart/hardware-setup.md) |
| Manufacture a board | [PCB design and manufacturing](PCB/) |
| Assemble the mechanical enclosure | [Cover files](#mechanical-design) |
| Flash the correct firmware | [Firmware](../Firmware/) |
| Run a first experiment | [First experiment](../Documentation/docs/quickstart/first-experiment.md) · [Software](../Software/) |
| Modify the design | [Electrical architecture](#electrical-architecture) · [Contributing](#contributing) |

## Hardware generations

<table align="center">
  <thead>
    <tr>
      <th align="center" width="300">Spikeling V2<br><sub>ESP32 · Mini-USB</sub></th>
      <th align="center" width="300">Spikeling V3<br><sub>ESP32-S3 · USB-C</sub></th>
      <th align="center" width="300">Spikeling V4<br><sub>Future generation</sub></th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td align="center" width="300"><a href="PCB/Spikeling%202.5/"><img src="https://img.shields.io/badge/Hardware-2.5-586E75" alt="V2 hardware revision 2.5"></a> <a href="../Firmware/Spikeling_V2.5/"><img src="https://img.shields.io/badge/Firmware-V2.5-268BD2" alt="V2.5 firmware source"></a></td>
      <td align="center" width="300"><a href="PCB/Spikeling%203.2/"><img src="https://img.shields.io/badge/Hardware-3.2-859900" alt="V3 hardware revision 3.2"></a> <a href="../Firmware/Spikeling_V3/"><img src="https://img.shields.io/badge/Firmware-V3-268BD2" alt="V3 firmware source"></a></td>
      <td align="center" width="300"><img src="https://img.shields.io/badge/Hardware-Pending-777777" alt="V4 hardware not yet documented"> <img src="https://img.shields.io/badge/Firmware-Pending-777777" alt="V4 firmware not yet documented"></td>
    </tr>
  </tbody>
</table>

Check the PCB silkscreen and actual assembly before selecting firmware. USB connector type is a useful clue, not a substitute for identifying the board revision. The current design directories cover v2.5 and v3.2; older revisions are available in [Archives](../Documentation/Archives/). V4 is reserved for future hardware and is not a documented manufacturing target in this checkout.

| Characteristic | V2 — revision 2.5 | V3 — revision 3.2 |
| --- | --- | --- |
| Controller | ESP32-DEVKITC-32D design | ESP32-S3-WROOM-1-N4 |
| USB interface | Mini-USB, USB-to-UART bridge (CP210x) | USB-C, native USB serial |
| Analogue acquisition | Two MCP3208 12-bit ADCs | Two MCP3208 12-bit ADCs |
| Analogue output | Earlier ESP32-based design | Dual-channel MCP4922 12-bit DAC |
| Power | USB-powered board | USB power; battery power circuitry included in the PCB design |
| Neuron mode selection | On-board mode control in the original workflow | GUI-driven mode selection |
| Firmware | [`Spikeling_V2.5`](../Firmware/Spikeling_V2.5/) | [`Spikeling_V3`](../Firmware/Spikeling_V3/) |

The desktop application is shared across generations; compatibility and feature availability still depend on the board, firmware and GUI revision. Do not assume that a V3 firmware binary or every V3 experiment is compatible with V2 hardware.

## Electrical architecture

The v3.2 design combines a real-time embedded neuron model with analogue and digital interfaces. Two external MCP3208 converters digitise analogue inputs and front-panel potentiometers. The ESP32-S3 processes these signals and generates neuronal activity; an MCP4922 provides two analogue output channels for membrane voltage and stimulus. Dedicated digital pathways carry timing or spike events and drive indicators.

| Subsystem | v3.2 components and function |
| --- | --- |
| Embedded processing | ESP32-S3-WROOM-1-N4; model execution, communication and I/O |
| Analogue input | Two MCP3208 12-bit ADCs; synapses, current input, photodiode and physical controls |
| Analogue output | MCP4922 12-bit dual DAC; model membrane-voltage and stimulus-current signals |
| Optical input | BPW34S-Z photodiode and associated analogue front end |
| Visual and audio feedback | RGB indicators, digital spike buzzer and physical controls |
| USB and power | USB-C; LM66100 devices, TPS62162 buck regulator and TPS7A2033 LDO |
| Battery circuitry | MCP73812 charger, BQ29700 protection controller and TPS61200 converter; consult schematic before use |

Component names above are based on the [v3.2 production BOM](PCB/Spikeling%203.2/production/bom.csv) and [firmware hardware mapping](../Firmware/Spikeling_V3/Hardware_settings.h). The schematic and PCB are the authoritative design sources. The BOM is an export and must be reconciled with the selected PCB, fitted options and component availability before ordering.

## Controls and connectors

The exact legends and behaviour depend on the board and firmware. The main teaching-facing controls adjust injected current, stimulus frequency and strength, noise, photodiode gain and the gain of two synaptic inputs. Reset, buzzer and LED controls depend on the generation; some physical controls can be superseded by GUI settings. Consult the [device setup](../Documentation/docs/quickstart/hardware-setup.md) and [firmware](../Firmware/) for the selected revision.

<p align="center"><img src="../Documentation/Images/README/spikeling-v3.2-top.png" alt="Top-down photograph of the populated Spikeling v3.2 PCB, showing its controls, components and connectors" width="820"></p>
<p align="center"><sub>Spikeling v3.2 — top view of the populated physical PCB. Consult the schematic and port-specific documentation for electrical connections.</sub></p>

<p align="center"><img src="../Documentation/Images/README/spikeling-v3.2.png" alt="Annotated top view of Spikeling v3.2 identifying seven physical knobs, the photodiode, reset and indicator controls, and the labelled signal connector positions" width="100%"></p>
<p align="center"><sub>Spikeling v3.2 — annotated photograph of the assembled board. Connector callouts identify the labelled edge positions; refer to the schematic for pin assignments and electrical limits.</sub></p>

### TRS signal convention

Spikeling uses 3.5 mm TRS connectors for its inter-unit and stimulus connections. The intended convention is shown below; the actual function and direction are port-specific.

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
| Photodiode | Detect light for sensory stimulation experiments |

> [!IMPORTANT]
> The simulated membrane potential displayed in mV is not the physical voltage on the TRS ring. Likewise, model current units are not necessarily amperes. Verify connector direction, voltage range, scaling, common reference and loading from the relevant schematic and measured hardware before connecting external equipment. Do not connect two outputs together, short a signal with an unsuitable cable, or connect the board to a biological preparation.

### Physical neuronal networks

Connect the axon output of one Spikeling to a synapse input of another using a suitable TRS cable. Begin with a single known-good connection and a controlled presynaptic stimulus, then vary synaptic gain or polarity while observing the postsynaptic response. Multiple boards can demonstrate coincidence detection, inhibition and simple network motifs. Confirm electrical and firmware compatibility before mixing hardware generations.

<p align="center"><img src="../Documentation/Images/README/spikeling-v3.2-network.png" alt="Physically connected Spikeling v3.2 units" width="900"></p>
<p align="center"><sub>Interconnected Spikeling units — physical electrical coupling between computational model neurons.</sub></p>

## Technical specifications and limits

The documented v3.2 hardware includes two 12-bit ADCs, one dual-channel 12-bit DAC, native USB communication and separate digital and analogue regulation circuitry. Converter resolution is not a guarantee of measurement accuracy, bandwidth or temporal precision.

Electrical input and output limits, rail tolerances, signal calibration, board dimensions, battery requirements, timing and inter-board variation should be established from the design and measured hardware. Numerical values that have not been verified are deliberately not specified here. The [specifications](../Documentation/docs/reference/specs.md), [pinout](../Documentation/docs/reference/pinout-and-connectors.md) and [calibration](../Documentation/docs/hardware/calibration.md) pages are intended destinations for these detailed references; they currently contain incomplete material.

## PCB design and manufacturing

The [`PCB/`](PCB/) directory contains the revision-specific KiCad projects, fabrication and assembly files. Use the [PCB manufacturing guide](PCB/README.md) for the full resource matrix and pre-order checks.

<p align="center"><img src="../Documentation/Images/README/spikeling-v3.2-pcb-render.png" alt="KiCad 3D render of the Spikeling v3.2 PCB" width="820"></p>
<p align="center"><sub>Spikeling v3.2 — KiCad 3D design preview. The render illustrates the design; it is not a manufacturing or electrical acceptance record.</sub></p>

| Resource | Spikeling v2.5 | Spikeling v3.2 |
| --- | --- | --- |
| Design folder | [v2.5](PCB/Spikeling%202.5/) | [v3.2](PCB/Spikeling%203.2/) |
| KiCad project | [Project](PCB/Spikeling%202.5/Spikeling_V2.5.kicad_pro) | [Project](PCB/Spikeling%203.2/Spikeling_v3.2.kicad_pro) |
| Schematic | [Schematic](PCB/Spikeling%202.5/Spikeling_V2.5.kicad_sch) | [Schematic](PCB/Spikeling%203.2/Spikeling_v3.2.kicad_sch) · [PDF](PCB/Spikeling%203.2/Spikeling_v3.2.pdf) |
| PCB layout | [PCB](PCB/Spikeling%202.5/Spikeling_V2.5.kicad_pcb) | [PCB](PCB/Spikeling%203.2/Spikeling_v3.2.kicad_pcb) |
| Fabrication archive | [ZIP](PCB/Spikeling%202.5/production/Spikeling_V2.5.zip) | [ZIP](PCB/Spikeling%203.2/production/Spikeling_v3.2.zip) |
| Production BOM | [BOM](PCB/Spikeling%202.5/production/bom.csv) | [BOM](PCB/Spikeling%203.2/production/bom.csv) |
| Placement | [Positions](PCB/Spikeling%202.5/production/positions.csv) | [Positions](PCB/Spikeling%203.2/production/positions.csv) |

The top-level [`BoM.csv`](BoM.csv) describes older hardware and must not be used to order v3.2. The production BOM and placement files are manufacturing exports, not a complete list of all mechanical parts or assembly options.

> [!WARNING]
> Manufacturing outputs exist, but their presence does not establish production readiness. The stored [v3.2 DRC report](PCB/Spikeling%203.2/DRC.rpt) contains 18 reported violations, including excluded USB-connector hole-clearance errors and excluded warnings. Review the exclusions, library availability, fabrication constraints and regenerated files before placing an order. Do not treat this report as a clean design-rule check.

## Mechanical design

The [`Cover/`](Cover/) directory contains the v3 mechanical cover artwork and fabrication formats. Use the files appropriate for your fabrication process, and verify dimensions, mounting-hole locations, material thickness, fastener lengths and clearance against the PCB you intend to assemble.

| Resource | File |
| --- | --- |
| Editable artwork | [Illustrator source](Cover/Spikeling-v3_Cover.ai) |
| Cutting geometry | [DXF](Cover/SpikelingV3_CoverFront_Cut.dxf) · [DWG](Cover/SpikelingV3_CoverFront_Cut.dwg) |
| Laser project | [RLD](Cover/Spikeling3.2.rld) |
| Engraving artwork | [PNG](Cover/SpikelingV3_CoverFront_Engraving.png) · [BMP](Cover/SpikelingV3_CoverFront_Engraving.bmp) |

<p align="center"><img src="../Documentation/Images/README/spikeling-v3-cover-cut.png" alt="Spikeling V3 cover cutting artwork preview" width="430"> <img src="../Documentation/Images/README/spikeling-v3-cover-engraving.png" alt="Spikeling V3 cover engraving artwork preview" width="430"></p>
<p align="center"><sub>Cover artwork previews — cutting and engraving. Use the original fabrication files, not these previews, for production.</sub></p>

The [`Design/`](Design/) directory contains graphical artwork used by the project and is distinct from the electrical PCB and mechanical fabrication sources. Do not infer enclosure dimensions from GUI artwork or photographs.

## Assembly and bring-up

The following sequence is a verification framework, not a complete illustrated assembly manual. Exact population options, soldering order and calibration procedures must be established for the chosen revision.

1. Confirm the PCB revision and compare the schematic, BOM, placement and fabrication files.
2. Inspect the delivered PCB/PCBA for damage, missing or incorrectly oriented components, solder bridges and connector alignment. Check the intended manually fitted components and mechanical parts.
3. With power disconnected, check for unintended shorts and confirm polarity and ground references. Leave any optional battery disconnected during initial USB-only bring-up.
4. Under appropriate supervision and current-limited test conditions, confirm the power rails before operating the board. Stop if there is abnormal current draw, heating or odour.
5. Identify the serial port, flash the matching [firmware](../Firmware/) if necessary and verify GUI connection. Do not flash a different board target to troubleshoot a hardware fault.
6. Test current injection, the stimulus generator, Vm/spike outputs, indicators and individual synaptic and photodiode inputs using known compatible equipment. Record observed scaling, polarity and behaviour.
7. Only after basic checks pass, fit the cover and verify the mechanical clearances; test multi-unit experiments and optional subsystems separately.

Use ESD precautions, disconnect power before making electrical changes, and verify the battery circuitry, cell compatibility, connector polarity and protection before attempting battery operation. A detailed battery assembly and safety procedure is not established by this README.

## Troubleshooting

| Symptom | First checks |
| --- | --- |
| No serial port | Data-capable USB cable, board generation, CP210x driver for V2, OS permissions and power |
| GUI cannot connect | Correct port, matching firmware, other serial applications closed; follow [quickstart troubleshooting](../Documentation/docs/quickstart/troubleshooting.md) |
| Incorrect analogue readings | Port selection, cable, common reference, documented electrical scaling and calibration |
| No synaptic response | Axon-to-synapse wiring, compatible signals, presynaptic activity and selected gain/polarity |
| No optical response | Correct photodiode stimulus, gain, LED cable and firmware state |
| Abnormal power behaviour | Disconnect power; inspect the board and consult the schematic before further testing |

Record the PCB, firmware and GUI revisions together with measurement conditions when reporting faults. A working serial connection alone is not evidence of complete hardware acceptance.

## Contributing

Hardware contributions are welcome, including schematic and PCB improvements, revision-specific BOM corrections, manufacturing exports, verified electrical specifications, assembly photographs and reproducible calibration methods. Open an [issue](https://github.com/OpenSourceNeuro/Spikeling/issues) or a focused [pull request](https://github.com/OpenSourceNeuro/Spikeling/pulls) with the affected revision, rationale, design-source changes, fabrication impact, firmware compatibility and test evidence. Preserve source files and identify any externally sourced libraries or components.

## Licence and attribution

Spikeling hardware is licensed under the [CERN Open Hardware Licence Version 2 — Strongly Reciprocal (CERN-OHL-S-2.0)](../LICENSES/CERN-OHL-S-2.0.txt). Retain applicable design notices and source-location information. The software and firmware use [GPL-3.0-or-later](../LICENSES/GPL-3.0-or-later.txt), subject to file-level and third-party notices. See the [main README](../) for scientific citation and contributor attribution.

Original rights-cleared documentation prose is licensed under [CC BY-SA 4.0](../LICENSES/CC-BY-SA-4.0.txt); design files, software, firmware and third-party materials retain their own terms. See the [repository licensing policy](../LICENSING.md).

Principal hardware developer: Maxime J. Y. Zimmermann. See [authors and contributors](../AUTHORS.md) and [project provenance](../PROVENANCE.md) for historical development and artwork credits.
