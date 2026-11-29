<img align="left" src="../../Documentation/Images/README/spikeling-logo.png" alt="Spikeling logo" width="160">

<h1 align="center">Spikeling PCB design and manufacturing</h1>
<p align="center"><strong>Revision-specific design sources, fabrication and assembly files</strong></p>
<p align="center">Select the correct board before ordering or modifying a PCB.</p>
<br clear="all">

<p align="center">
  <a href="../../LICENSES/CERN-OHL-S-2.0.txt"><img src="https://img.shields.io/badge/hardware-CERN--OHL--S--2.0-B58900" alt="Hardware licence CERN-OHL-S-2.0"></a>
  <a href="Spikeling%202.5/"><img src="https://img.shields.io/badge/PCB-v2.5-586E75" alt="Spikeling PCB v2.5"></a>
  <a href="Spikeling%203.2/"><img src="https://img.shields.io/badge/PCB-v3.2-859900" alt="Spikeling PCB v3.2"></a>
</p>

<p align="center">
  <a href="../../">Home</a> · <a href="../../Software/">Software</a> · <a href="../">Hardware</a> · <a href="../../Firmware/">Firmware</a> · <a href="../../Documentation/">Documentation</a>
</p>

SPDX-License-Identifier: CERN-OHL-S-2.0

Copyright (c) 2026 OpenSourceNeuro contributors.

Source Location: https://github.com/OpenSourceNeuro/Spikeling

This directory contains the editable KiCad design sources and manufacturing exports for Spikeling. It complements the [Hardware README](../README.md), which describes the device, connectors, electrical architecture and bring-up. The files are revision-specific; do not combine the BOM or firmware of one generation with another PCB.

## Select a PCB revision

| Generation | PCB design | Firmware |
| --- | --- | --- |
| V2 (legacy) | [Spikeling 2.5](Spikeling%202.5/) | [V2.5](../../Firmware/Spikeling_V2.5/) |
| V3 (current documented design) | [Spikeling 3.2](Spikeling%203.2/) | [V3](../../Firmware/Spikeling_V3/) |
| V4 (future) | Not yet documented | Not yet documented |

Older revisions are preserved in [Documentation/Archives](../../Documentation/Archives/). Identify the board revision from the silkscreen and schematic, not solely the USB connector or application version.

<p align="center"><img src="../../Documentation/Images/README/spikeling-v3.2-pcb-render.png" alt="KiCad 3D render of Spikeling v3.2" width="430"> <img src="../../Documentation/Images/README/spikeling-v3.2-top.png" alt="Top-down photograph of the populated Spikeling v3.2 PCB" width="430"></p>
<p align="center"><sub>Spikeling v3.2 — KiCad design render (left) and populated physical PCB (right). Visual references do not replace design-rule checks or assembly inspection.</sub></p>

## Design and production files

Use the editable KiCad sources for design work. Use the production files only after checking that the exports correspond to those sources and the intended fabrication and assembly process.

| File | v2.5 | v3.2 |
| --- | --- | --- |
| KiCad project | [.kicad_pro](Spikeling%202.5/Spikeling_V2.5.kicad_pro) | [.kicad_pro](Spikeling%203.2/Spikeling_v3.2.kicad_pro) |
| Schematic | [.kicad_sch](Spikeling%202.5/Spikeling_V2.5.kicad_sch) | [.kicad_sch](Spikeling%203.2/Spikeling_v3.2.kicad_sch) |
| PCB | [.kicad_pcb](Spikeling%202.5/Spikeling_V2.5.kicad_pcb) | [.kicad_pcb](Spikeling%203.2/Spikeling_v3.2.kicad_pcb) |
| Schematic PDF | — | [PDF](Spikeling%203.2/Spikeling_v3.2.pdf) |
| Fabrication outputs | [Production](Spikeling%202.5/production/) · [ZIP](Spikeling%202.5/production/Spikeling_V2.5.zip) | [Production](Spikeling%203.2/production/) · [ZIP](Spikeling%203.2/production/Spikeling_v3.2.zip) |
| Production BOM | [CSV](Spikeling%202.5/production/bom.csv) | [CSV](Spikeling%203.2/production/bom.csv) |
| Placement | [CSV](Spikeling%202.5/production/positions.csv) | [CSV](Spikeling%203.2/production/positions.csv) |
| Designators | [CSV](Spikeling%202.5/production/designators.csv) | [CSV](Spikeling%203.2/production/designators.csv) |
| IPC netlist | [IPC](Spikeling%202.5/production/netlist.ipc) | [IPC](Spikeling%203.2/production/netlist.ipc) |
| Fabrication export settings | [JSON](Spikeling%202.5/fabrication-toolkit-options.json) | [JSON](Spikeling%203.2/fabrication-toolkit-options.json) |
| Stored DRC report | — | [DRC.rpt](Spikeling%203.2/DRC.rpt) |

The v3.2 `production/` directory also contains individual Gerber and drill files. The ZIP is a candidate fabrication bundle; inspect its actual contents and confirm it matches the intended source revision before submission. The older v2.5 has a separate [gerbers/ directory](Spikeling%202.5/gerbers/). Prefer a verified, revision-matched export rather than selecting files solely by modification date.

## Review and order a PCB

1. Open the selected `.kicad_pro` using [KiCad](https://www.kicad.org/). Verify the project opens, resolve missing symbols and footprints, and confirm the exact KiCad version used before modifying the files.
2. Review the schematic, footprint assignments, PCB layer stack, board outline, mounting features, clearances and design constraints. Run ERC and DRC and review any exceptions against the manufacturer's rules.
3. Regenerate Gerbers and drill files if the design changes. Inspect them in a Gerber viewer, including plated and non-plated holes, copper, mask, silkscreen and edge cuts. Confirm required board thickness, copper weight, finish, stack-up and tolerances with the design owner and fabrication service rather than inferring them from this page.
4. Upload the verified fabrication bundle to a PCB manufacturer, and review its manufacturing preview and DFM feedback before ordering. If purchasing assembly as well, complete the checks below.
5. Record the source commit, chosen fabrication options, supplier feedback and final manufacturing files so the order is reproducible.

> [!WARNING]
> The stored v3.2 DRC report dated 28 April 2026 lists 18 violations, including excluded hole-clearance errors around the USB connector and excluded warnings. It also lists ignored checks. It is not a clean DRC acceptance record. Review exclusions, confirm manufacturer capability, and rerun checks against the selected design before any production decision.

## Component sourcing and assembly

For PCBA, submit the revision-specific production BOM and placement CSV alongside the fabrication bundle. Compare component designators, values, package footprints, supplier part identifiers, orientations, rotations and side assignments with the schematic and the assembly preview. Check quantity, availability, fit, ratings and polarity of any substituted parts. A matching footprint alone does not establish electrical equivalence.

The top-level [legacy BoM.csv](../BoM.csv) must not be used for v3.2. The production BOM exports do not necessarily include enclosure hardware, cables, manual population options or all assembly consumables. Verify those separately and explicitly identify components that the assembly service should omit or fit. Do not assume all components are suitable for automated assembly.

After receiving the PCB or PCBA, inspect workmanship and complete the [assembly and bring-up checklist](../README.md#assembly-and-bring-up). Use the [matching firmware](../../Firmware/) and [software](../../Software/) for functional testing. A complete illustrated revision-specific assembly guide and measured acceptance report remain to be developed; the [MkDocs assembly page](../../Documentation/docs/hardware/assembly.md) is currently incomplete.

## Acrylic cover and mechanical parts

Use the [Hardware mechanical design section](../README.md#mechanical-design) and [`Cover/`](../Cover/) for the v3 cover artwork and fabrication sources. Check PCB revision, material, thickness, mounting and connector clearances before cutting or fitting the cover. No compatibility with the v2.5 board is assumed.

## Maintain the design sources

Keep editable schematic and PCB files together with reproducible project libraries and export settings. Review changes to component footprints and symbols before regenerating fabrication and assembly files. Preserve legacy designs, identify revised outputs by board revision and commit, and document any deviations, acceptance measurements and firmware changes. Do not mistake backup files, local caches or generated exports for the authoritative editable design.

## Licence

The design sources are licensed under [CERN-OHL-S-2.0](../../LICENSES/CERN-OHL-S-2.0.txt). Preserve the applicable source-location and copyright notices. The complete licence is also provided in [LICENSE](LICENSE); the existing [CERN user guide](CERN-OHL-S-2.0-USER-GUIDE.txt) is retained separately as explanatory material. See the [Hardware README](../README.md) and [main README](../../) for further context and attribution.
