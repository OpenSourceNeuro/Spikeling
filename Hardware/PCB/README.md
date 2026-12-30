<img align="left" src="../../Documentation/Images/README/spikeling-logo.png" alt="Spikeling logo" width="160">

<a name="pcb-reference-paths"></a>

<h1 align="center">Spikeling PCB design and manufacturing</h1>
<p align="center"><strong>Revision-specific editable design sources and historical fabrication exports</strong></p>
<p align="center">Inspect revision-specific sources; no fabrication approval is implied.</p>
<br clear="all">

<p align="center">
  <a href="../../LICENSES/CERN-OHL-S-2.0.txt"><img src="https://img.shields.io/badge/hardware-CERN--OHL--S--2.0-B58900" alt="Hardware licence CERN-OHL-S-2.0"></a>
  <a href="../Spikeling_V2/"><img src="https://img.shields.io/badge/PCB-v2.5%20development-586E75" alt="V2.5 design in development"></a>
  <a href="../Spikeling_V3/PCB/V3.2/"><img src="https://img.shields.io/badge/PCB-v3.2%20reference-859900" alt="V3.2 portable reference design"></a>
</p>

<p align="center">
  <a href="../../">Home</a> · <a href="../../Software/">Software</a> · <a href="../">Hardware</a> · <a href="../../Firmware/">Firmware</a> · <a href="../../Documentation/">Documentation</a> · <a href="../../Archives/">Archives</a> · <a href="../../Distribution/">Distribution</a> · <a href="../../Governance/">Governance</a>
</p>

SPDX-License-Identifier: CERN-OHL-S-2.0

Copyright (c) 2026 OpenSourceNeuro contributors.

Source Location: https://github.com/OpenSourceNeuro/Spikeling

This directory preserves the earlier KiCad trees and manufacturing exports. The [portable V3.2 editable source](../Spikeling_V3/PCB/V3.2/) is the design reference for new source inspection; keep its local libraries and original release notices together. This page complements the illustrated [Hardware README](../README.md). Historical exports may differ from the editable packet.

> [!WARNING]
> **No new fabrication, assembly or certification approval applies.** V2.5 is the through-hole design in development: it has never been manufactured, sold or used; the intended controller is ESP32-WROOM-32, with no battery circuit. Archived V2.5 firmware is an earlier development snapshot, not field recovery firmware. V3.2 is a documented reference design with a known battery-circuit defect; do not connect or operate a battery; USB-only operation applies solely to existing units independently commissioned for that configuration. V3.3 is a separate development effort to correct that circuit. Do not power or upload firmware to original, unremediated 5 V V2.0–V2.4 boards. See [hardware status and electrical restrictions](../#hardware-status-and-electrical-restrictions), [hardware limitations](../KNOWN_LIMITATIONS.md), [hardware safety](../../Documentation/docs/hardware/safety-and-handling.md) and [certification status](../../Governance/OSHWA_READINESS.md).

## Select a PCB revision

| Generation | PCB design | Firmware |
| --- | --- | --- |
| V2.0–V2.4 (legacy) | [Historical versions](../../Archives/Spikeling_V2/) | [V2](../../Firmware/Spikeling_V2/) |
| V2.5 (through-hole development) | [Development status](../Spikeling_V2/) · [earlier V2.5 files](Spikeling%202.5/) | [V2.5 development](../../Firmware/Spikeling_V2.5/) |
| V3.2 (reference; known battery defect) | [Portable V3.2](../Spikeling_V3/PCB/V3.2/) · [earlier V3.2 files](Spikeling%203.2/) | [V3](../../Firmware/Spikeling_V3/) |
| V3.3 (power-circuit correction) | In development | No qualified successor established here |
| V4 (future) | Not yet documented | Not yet documented |

Older revisions are preserved in [Documentation/Archives](../../Documentation/Archives/). Identify the board revision while unpowered from the silkscreen and schematic, not solely the USB connector or application version.

<p align="center"><img src="../../Documentation/Images/README/spikeling-v3.2-pcb-render.png" alt="KiCad 3D render of Spikeling v3.2" width="430"> <img src="../../Documentation/Images/README/spikeling-v3.2-top.png" alt="Top-down photograph of the populated Spikeling v3.2 PCB" width="430"></p>
<p align="center"><sub>Spikeling v3.2 — KiCad design render (left) and populated physical PCB (right). Historical visual references, not new design-rule checks or manufacturing acceptance.</sub></p>

## Design and production files

For V3.2, use the [versioned PCB source packet](https://github.com/OpenSourceNeuro/Spikeling/releases/tag/pcb-v3.2-source-r1) (see [Distribution](../../Distribution/)), or retain the entire [portable directory](../Spikeling_V3/PCB/V3.2/) together. The release page lists the updated-link copy and preserves the original archive with its own checksum. According to the release notes, the updated copy changes the README release URL and its inventory checksum, with all KiCad files unchanged. Use the checksum for the exact downloaded archive; neither copy establishes fabrication approval.

| Portable V3.2 design resource | File |
| --- | --- |
| Project | [KiCad project](../Spikeling_V3/PCB/V3.2/Spikeling_v3.2.kicad_pro) |
| Schematic and layout | [Schematic](../Spikeling_V3/PCB/V3.2/Spikeling_v3.2.kicad_sch) · [PCB](../Spikeling_V3/PCB/V3.2/Spikeling_v3.2.kicad_pcb) |
| Local libraries | [Libraries](../Spikeling_V3/PCB/V3.2/Libraries/) · [symbol table](../Spikeling_V3/PCB/V3.2/sym-lib-table) · [footprint table](../Spikeling_V3/PCB/V3.2/fp-lib-table) |
| Original release notices | [File rights](../Spikeling_V3/PCB/V3.2/Source-Release-Notices/FILE-RIGHTS.json) · [attribution](../Spikeling_V3/PCB/V3.2/Source-Release-Notices/NOTICE.md) · [licences](../Spikeling_V3/PCB/V3.2/Source-Release-Notices/LICENSES/) |
| Identity and mapping | [Checksums](../Spikeling_V3/PCB/V3.2/Source-Release-Notices/SHA256SUMS.json) · [repository mapping](../Spikeling_V3/PCB/V3.2/Source-Release-Notices/REPOSITORY-MAPPING.md) |

The following table lists the **historical** file references in their original locations. These are inspection and traceability references, not a bill of materials to procure from, a validated manufacturing package or the current V2.5 through-hole redesign. The portable packet is separate from the earlier V3.2 exports and does not include cover assets.

| Historical file | Earlier V2.5 snapshot | Earlier V3.2 snapshot |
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

The earlier V3.2 `production/` directory contains individual Gerber and drill files and a historical ZIP; earlier V2.5 also has a [gerbers/ directory](Spikeling%202.5/gerbers/). The historical file links above remain available for comparison. Their existence, timestamps or successful opening do not demonstrate source/export consistency or approval to submit them to a manufacturer.

<a name="review-and-order-a-pcb"></a>

## Engineering review before any future manufacturing decision

Future qualification needs a separately selected and approved exact revision, including:

- Native source and project-library inspection in [KiCad](https://www.kicad.org/), recording the tool versions, resolved symbols, footprints and project dependencies.
- Revision-specific circuit, power, electrical interface, mechanical, ERC and DRC assessment, including clearance, layout constraints and all exclusions.
- Traceability of regenerated exports to the frozen sources, including Gerber and drill inspection, layer stack, copper, holes, mask, silkscreen, outline, dimensional tolerances and fabrication requirements.
- Separately authorised manufacturer capability and DFM review, verified fabrication and assembly files, and a documented engineering acceptance decision before any order.
- Recorded source commit, design configuration, evidence, exceptions and approval scope.

> [!WARNING]
> Earlier V2.5 migration comparison found equivalence for 46 component records, 170 pin-to-net connections, 724 changed PCB net assignments and manufacturing exports. No new DRC findings were introduced; **52 errors and 98 warnings** remain in the KiCad 10.0.1 comparison configuration. This establishes non-regression in the compared scope, not absolute DRC compliance or physical qualification.
>
> The stored V3.2 DRC report dated 28 April 2026 lists 18 excluded violations (two J1 hole-clearance errors, one J7 footprint mismatch warning and 15 silkscreen text-height warnings) and ignored checks. Historical manufacturing exports include files dated later than the report. The portable V3.2 libraries address the historical lookup dependency, not the battery defect, complete design-rule acceptance or manufacturing readiness.

See [known limitations](../KNOWN_LIMITATIONS.md), [known hardware issues](../../Documentation/docs/hardware/known-hardware-issues.md) and [OSHWA readiness](../../Governance/OSHWA_READINESS.md).

## Component sourcing and assembly

The earlier production BOM and placement CSV references above are retained for design traceability. No purchase, assembly or substitution is approved by this page. Any future component and assembly review must reconcile designators, values, electrical ratings, package footprints, supplier identifiers, orientation, rotation, side, quantity and availability with the exact selected schematic, layout and assembly configuration. A matching footprint alone does not establish electrical equivalence.

The top-level [legacy BoM.csv](../BoM.csv) must not be used for V3.2. Historical production exports may omit enclosure hardware, cables, manually fitted components and consumables. Review those separately; do not infer population options.

A complete, validated revision-specific illustrated assembly guide and measured acceptance record remain outstanding. See the [Hardware assembly and bring-up section](../README.md#assembly-and-bring-up) and [MkDocs assembly reference](../../Documentation/docs/hardware/assembly.md) as qualification references. Matching [firmware](../../Firmware/) and [software](../../Software/) are separate from physical hardware qualification.

## Acrylic cover and mechanical parts

The [Hardware mechanical design section](../README.md#mechanical-design) and [`Cover/`](../Cover/) preserve existing V3 cover artwork and fabrication formats outside the portable V3.2 PCB source release. Material, thickness, mounting, electrical insulation and connector clearances require verification; no compatibility with the developing V2.5 board or permission to fabricate or fit a new cover is established here. Preserve component-specific notices.

## Maintain the design sources

Keep editable schematic and PCB files together with reproducible project libraries and export settings. Review changes to component footprints and symbols before regenerating fabrication and assembly files. Preserve legacy designs, identify revised outputs by board revision and commit, and document any deviations, acceptance measurements and firmware changes. Do not mistake backup files, local caches or generated exports for the authoritative editable design.

## Licence

Original project hardware design sources, subject to design-specific and third-party notices, are licensed under [CERN-OHL-S-2.0](../../LICENSES/CERN-OHL-S-2.0.txt). This README retains its specific CERN-OHL-S-2.0 notice above. The portable V3.2 source packet includes separately licensed library portions; see its [file-level rights](../Spikeling_V3/PCB/V3.2/Source-Release-Notices/FILE-RIGHTS.json) and original notices. No new licence is granted for historical assets, third-party material, photographs or marks. Preserve the earlier archive terms and refer to the [repository licensing policy](../../Governance/LICENSING.md). Preserve the applicable source-location and copyright notices. The complete licence is also provided in [LICENSE](LICENSE); the existing [CERN user guide](CERN-OHL-S-2.0-USER-GUIDE.txt) is retained separately as explanatory material. See the [Hardware README](../README.md) and [main README](../../) for further context and attribution.
