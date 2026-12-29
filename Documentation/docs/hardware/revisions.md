# Revisions

!!! note "Hardware development status"
    V2.5 is the developing through-hole design, without battery circuitry in its intended configuration; it has never been produced, sold or used. Archived V2.5 firmware is an earlier development snapshot, not field recovery firmware. V3.2 is the existing documented design with a known battery-circuit defect; V3.3 is the in-development correction. Earlier qualification records apply only to their exact tested configurations. No fabrication, deployment or OSHWA certification is implied.

Spikeling hardware generations and PCB revisions are distinct from firmware versions and desktop GUI releases. Identify the physical board before manufacturing it, flashing it or connecting it to other equipment.

## Revision map

| Hardware generation | PCB revision | Status in this manual |
| --- | --- | --- |
| V1 | 1.0 | Archived design |
| V2 | 2.0–2.4 | Legacy designs; original V2 firmware target, representative V2.2-class H7 functional checks only |
| V2 | 2.5 | Developing THT design; no produced boards; separate firmware development-target acceptance record |
| V3 | 3.1 | Archived design |
| V3 | 3.2 | Existing documented reference; known battery-circuit defect |
| V3 | 3.3 | In development; battery/power correction |
| V4 | Not specified | Future generation; no documented manufacturing target |

The historical directories are preserved in [Documentation/Archives](https://github.com/OpenSourceNeuro/Spikeling/tree/main/Documentation/Archives). Their presence does not establish that each archive is a complete or validated manufacturing package. Consult the corresponding revision’s instructions rather than assuming current compatibility.

## Identify your board

1. With the board unpowered, locate the PCB revision marking on the silkscreen.
2. Compare the controller module, USB connector, physical controls and connector labels with the corresponding PCB design.
3. Record the board revision and any assembly modifications or optional parts fitted.
4. Identify the firmware currently installed, where possible, and record the desktop GUI version separately.

Do not infer the PCB revision from the USB connector alone or from the name of the firmware folder. For example, `Spikeling_V3` is the firmware family, whereas v3.2 is the PCB revision.

The original V2 firmware target uses nominal 5 V MCP3208 ADC circuitry; the V2.5 development firmware target uses nominal 3.3 V ADC circuitry. Both use ESP32 internal DACs, unlike V3.2. The V2.2c reference design has legacy 5 V SPI and button interfaces that exceed or do not guarantee relevant logic limits. Firmware-only H7 acceptance does not resolve them, and no retrofit was performed. Consult [Firmware overview](../firmware/index.md) and its target-specific acceptance records before selecting firmware. Do not power or upload to unremediated original 5 V boards; functional observations are not electrical approval.

## V2.5 and V3.2 comparison

| Characteristic | V2.5 | V3.2 |
| --- | --- | --- |
| Controller | ESP32-DEVKITC-32D design | ESP32-S3-WROOM-1-N4 |
| USB interface | Mini-USB, CP210x USB-to-UART bridge | USB-C, native USB serial |
| External ADCs | Two MCP3208 12-bit converters | Two MCP3208 12-bit converters |
| Analogue outputs | Earlier ESP32-based design; consult its schematic and firmware | MCP4922 dual 12-bit DAC |
| Power | USB-powered design | USB power; optional battery circuitry in PCB design |
| Neuron preset selection | On-board mode control in the original workflow | GUI-driven preset selection |
| Firmware family | `Spikeling_V2.5` | `Spikeling_V3` |

Features and control behaviour depend on the installed firmware and the GUI revision. A shared desktop application does not guarantee feature parity across hardware generations.

## Select the source files

The following links identify the repository snapshot used in the documentation audit. They are source references, not a declaration that these manufacturing files have passed acceptance.

| Resource | V2.5 | V3.2 |
| --- | --- | --- |
| Design references | [V2.5 development status](https://github.com/OpenSourceNeuro/Spikeling/tree/main/Hardware/Spikeling_V2) | [PCB v3.2](https://github.com/OpenSourceNeuro/Spikeling/tree/main/Hardware/Spikeling_V3/PCB/V3.2) |
| Firmware source | [V2.5 development firmware](https://github.com/OpenSourceNeuro/Spikeling/tree/main/Firmware/Spikeling_V2.5) | [V3 firmware](https://github.com/OpenSourceNeuro/Spikeling/tree/main/Firmware/Spikeling_V3) |

Use the [V3.2 editable source](https://github.com/OpenSourceNeuro/Spikeling-Distribution/releases/tag/pcb-v3.2-source-r1) with its project libraries. Historical production files describe older snapshots. The battery-circuit defect remains.

## Compatibility notes

### Migration between generations

When moving from V2 to V3, check the following independently:

| Area | Verification |
| --- | --- |
| Firmware | Select the correct hardware family and its documented toolchain; do not flash a V3 image to V2 hardware |
| USB connection | Use a data-capable cable and the correct serial interface or driver for the generation |
| Controls | Recheck preset selection, physical controls, GUI overrides and indicator behaviour |
| Electrical connections | Confirm connector directions, contact assignments, physical voltage ranges, scaling, reference and loading |
| Mechanical parts | Check the board outline, mounting holes, cover geometry and connector clearances |
| Experimental data | Record hardware, firmware and GUI versions; validate signal scaling and timing before comparing measurements |

For mixed-generation networks, validate compatibility of the analogue and digital signals in both intended directions before connecting the boards. Do not assume that a matching TRS connector guarantees electrical compatibility.

See [Hardware setup](../quickstart/hardware-setup.md), [Firmware](../firmware/index.md), the [desktop software](../gui/index.md), [Pinout and connectors](../reference/pinout-and-connectors.md) and [Safety and handling](safety-and-handling.md).

## Record a hardware configuration

A reproducible hardware report should identify the PCB revision, design commit or manufacturing batch (if known), fitted options, modifications, firmware version or commit, GUI version, and any measured calibration or acceptance results. Keep this information with experiment records and issue reports. Record unknown fields explicitly rather than inferring them from a different unit.

!!! note "Documentation status"
    This page is a revision identification and compatibility guide, not a complete validated compatibility matrix. Consult the revision-specific electrical, manufacturing, assembly and firmware documentation; verify any remaining undocumented specifications against the design and physical hardware.
