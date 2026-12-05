# Bill of materials and PCB fabrication

This page describes the design and production files required to reproduce Spikeling hardware, with emphasis on PCB revision 3.2. It is intended for makers, electronics technicians and laboratories organising their own manufacture. For identification of existing boards, see [Revisions](revisions.md); for the electrical design, see [Specifications](../reference/specs.md) and [Pinout and connectors](../reference/pinout-and-connectors.md).

!!! important "Select the revision first"
    Do not combine a V2.5 bill of materials (BOM), placement file or firmware with a V3.2 PCB. The top-level `Hardware/BoM.csv` is a historical sourcing list, not the current V3.2 production BOM. A stored fabrication archive is a candidate for review, not a released or independently validated manufacturing package.

## Choose the manufacturing route

| Route | What to obtain | Work remaining |
| --- | --- | --- |
| Bare PCB | Fabrication files and a complete revision-specific purchasing list | Component sourcing, soldering, inspection and testing |
| Partially assembled PCB (PCBA) | Fabrication files, reviewed BOM and placement file | Fit the excluded/manual parts, then inspect and test |
| Fully assembled PCB (PCBA) | Fabrication files and supplier-approved assembly package, including both sides if needed | Inspection, electrical bring-up, firmware and functional tests |
| Existing assembled unit | Identified board and matching firmware | Inspection and normal setup; no fabrication needed |

V2.5 is primarily a through-hole design with an ESP32 development module; V3.2 uses a mixed surface-mount and through-hole design. Neither route removes the need to check mechanical parts or the finished board.

## Revision-specific source files

The links below point to the source snapshot audited for this documentation (`b8657ae6f069321f6cc683c34aa8d6272b151798`). Use that snapshot as an evidence reference, not as a production approval. For a new fabrication run, select the intended source commit and regenerate or reconcile all exports with that commit. The [PCB repository guide](https://github.com/OpenSourceNeuro/Spikeling/tree/b8657ae6f069321f6cc683c34aa8d6272b151798/Hardware/PCB/) provides the broader repository context.

| Resource | V2.5 | V3.2 |
| --- | --- | --- |
| Design folder | [KiCad sources](https://github.com/OpenSourceNeuro/Spikeling/tree/b8657ae6f069321f6cc683c34aa8d6272b151798/Hardware/PCB/Spikeling%202.5/) | [KiCad sources](https://github.com/OpenSourceNeuro/Spikeling/tree/b8657ae6f069321f6cc683c34aa8d6272b151798/Hardware/PCB/Spikeling%203.2/) |
| Project | [.kicad_pro](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Hardware/PCB/Spikeling%202.5/Spikeling_V2.5.kicad_pro) | [.kicad_pro](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Hardware/PCB/Spikeling%203.2/Spikeling_v3.2.kicad_pro) |
| Schematic | [.kicad_sch](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Hardware/PCB/Spikeling%202.5/Spikeling_V2.5.kicad_sch) | [.kicad_sch](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Hardware/PCB/Spikeling%203.2/Spikeling_v3.2.kicad_sch) · [PDF](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Hardware/PCB/Spikeling%203.2/Spikeling_v3.2.pdf) |
| Production folder | [Exports](https://github.com/OpenSourceNeuro/Spikeling/tree/b8657ae6f069321f6cc683c34aa8d6272b151798/Hardware/PCB/Spikeling%202.5/production/) | [Exports](https://github.com/OpenSourceNeuro/Spikeling/tree/b8657ae6f069321f6cc683c34aa8d6272b151798/Hardware/PCB/Spikeling%203.2/production/) |
| Fabrication archive | [ZIP](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Hardware/PCB/Spikeling%202.5/production/Spikeling_V2.5.zip) | [ZIP](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Hardware/PCB/Spikeling%203.2/production/Spikeling_v3.2.zip) |
| Production BOM | [CSV](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Hardware/PCB/Spikeling%202.5/production/bom.csv) | [CSV](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Hardware/PCB/Spikeling%203.2/production/bom.csv) |
| Component placement | [CSV](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Hardware/PCB/Spikeling%202.5/production/positions.csv) | [CSV](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Hardware/PCB/Spikeling%203.2/production/positions.csv) |
| Designators | [CSV](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Hardware/PCB/Spikeling%202.5/production/designators.csv) | [CSV](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Hardware/PCB/Spikeling%203.2/production/designators.csv) |
| IPC netlist | [IPC](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Hardware/PCB/Spikeling%202.5/production/netlist.ipc) | [IPC](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Hardware/PCB/Spikeling%203.2/production/netlist.ipc) |

## Core BOM

The following V3.2 table is a functional selection of parts from the production BOM, not a complete shopping list. The BOM CSV contains the individual passive-component groups, footprints, quantities and supplier identifiers. Check the exact manufacturer part number and ratings against the schematic and the component datasheet before placing an order.

| Reference | Qty | BOM value / component | LCSC part number |
| --- | ---: | --- | --- |
| U12 | 1 | ESP32-S3-WROOM-1-N4 | C2913197 |
| U10, U11 | 2 | MCP3208T-CI/SL | C626764 |
| U9 | 1 | MCP4922-E/SL | C39851 |
| U13 | 1 | OPA380AIDGKR | C2057355 |
| U14 | 1 | TLV9001IDBVR | C398363 |
| U15 | 1 | MCP6002T-I/SN | C7377 |
| D13 | 1 | BPW34S-Z photodiode | C67891 |
| D15 | 1 | LED_BGKR | Not assigned |
| D16 | 1 | MHPC3528CRGBCT RGB LED | C2962096 |
| B1 | 1 | 4 kHz buzzer | C7421651 |
| U1 | 1 | MF-MSMF050-2 resettable fuse | C17313 |
| U2, U8 | 2 | LM66100DCKR | C2869734 |
| U3 | 1 | TPS62162DSGR | C40256 |
| U4 | 1 | TPS7A2033PDBVR | C2862740 |
| U5 | 1 | MCP73812T-420I/OT | C144308 |
| U6 | 1 | BQ29700DSER | C183096 |
| U7 | 1 | TPS61200DRCR | C140320 |
| Q1 | 1 | FS8205A | C908265 |
| J1 | 1 | USB-C connector | C2927039 |
| J2–J6 | 5 | 3.5 mm signal jacks | C19189087 |
| J7 | 1 | PJ-320B oscilloscope jack | C18594 |
| BT1 | 1 | Battery connector footprint (JST XH, 2 positions) | C265283 |
| VR1–VR4, VR6–VR7 | 6 | 10 kΩ potentiometers | C470316 |
| VR5 | 1 | 10 kΩ potentiometer | C361173 |

Supplier identifiers are recorded for traceability only; availability, manufacturer equivalence and service eligibility have not been verified. In particular, U12 uses a footprint name containing `N8` while its BOM value specifies `N4`. A shared footprint may be intentional, but the ordered module must match the specified part and the firmware configuration. Verify U7's actual package and pinout against its footprint, whose name also contains a different converter part number.

### BOM and placement reconciliation (V3.2)

The audited `bom.csv` has 69 component groups and 215 designators (the sum of group quantities is also 215). The placement CSV has 219 records: all BOM designators are represented, with four additional mounting-hole entries (`H1`–`H4`). The designator export is a broader inventory that also includes graphical and other non-component footprints. Do not send every designator or placement record to an assembly service as a fitted part.

| Item | Manufacturing review |
| --- | --- |
| D15 | Identify the exact RGB LED, pin assignment, polarity and dimensions; the supplier identifier is missing. |
| TP1–TP4 | Test-point pad footprints have no supplier identifiers; decide whether any physical test hardware is required. |
| H1–H4 | Mounting holes are PCB features, not assembly components. |
| BT1, D15, J7 | Placement records specify the bottom side; review the need for double-sided assembly or manual fitting. |
| VR1–VR7 | Verify resistance, taper, detent behaviour, shaft, footprint and mechanical fit. Preserve the two specified part groups. |
| Through-hole items | Confirm assembly method, soldering access, orientation and enclosure clearance individually. |

The production exports do not specify a universally approved manual-fit list. Obtain the manufacturer's actual fitted/not-fitted list and reconcile it with the intended assembly before ordering.

### Legacy V2.5 sourcing

The V2.5 production BOM uses an ESP32-DEVKITC-32D module, two through-hole MCP3208 converters, discrete LEDs, resistors and other through-hole controls and connectors. It contains no populated LCSC identifiers and includes two graphical neuron/photoreceptor entries (`.` and `._2`) that are not orderable components. Resolve the real component identities from the editable design and revision-specific assembly information. The historical top-level BOM may provide sourcing clues but has not been reconciled as a complete V2.5 purchasing list.

## Optional parts

In addition to the PCB and electronic components, plan for suitable USB data cables, compatible TRS interconnects, any LED stimulus cable, cover fabrication, standoffs, fasteners, feet and appropriate assembly consumables. See [Mechanical mounting](mechanical-mounting.md) and [Assembly](assembly.md).

The battery connector and charger/protection/converter circuitry in the V3.2 design do not establish an approved battery cell or a validated battery-free population variant. Keep the battery disconnected during initial USB-only bring-up; do not omit circuit components without reviewing the schematic. Battery specifications, polarity, protection and operating limits require separate verification; see [Safety and handling](safety-and-handling.md).

## Known substitutions

There is no validated substitution catalogue for this source snapshot. Start with the exact BOM part, then assess any proposed substitute against the design and datasheet. A distributor listing or matching package name alone is insufficient.

| Component class | Check before substitution |
| --- | --- |
| MCU and data converters | Pinout, supply and logic levels, interface, memory/configuration, reference and conversion characteristics |
| Regulators and battery circuitry | Voltage and current ratings, control behaviour, external-component requirements, stability, protection and thermal performance |
| Amplifiers and photodiode | Supply, input/output range, bias current, bandwidth, noise, stability, responsivity, polarity and optical/mechanical fit |
| Passives and protection | Resistance/capacitance/inductance, tolerance, voltage/power/current ratings, dielectric, impedance, clamping and leakage where relevant |
| LEDs and buzzer | Drive topology, polarity/pinout, electrical ratings, optical/acoustic behaviour and package fit |
| Connectors and controls | Exact footprint, contact assignment, electrical rating, geometry, detent/taper, actuation and clearance |

For sourcing, LCSC, DigiKey, Mouser and other established distributors are possible starting points. Use current manufacturer datasheets and the chosen assembly service's component library. Record the original and replacement manufacturer part numbers, affected designators, reasoning and acceptance test results. Do not silently substitute safety-critical parts or alter the design without review.

## KiCad project dependencies

Install a suitable version of [KiCad](https://www.kicad.org/) and open the revision-specific project. The project embeds design information, but a working PCB editor or a visually complete 3D render is not proof that all reusable libraries are available.

The audited V3.2 project has two identifiable portability problems:

- `fp-lib-table` points to a personal absolute path in a Downloads directory for an EasyEDA/JLCEDA Pro ZIP library (`PADS_PJ-307C_2025-08-03.zip`). A clean checkout on another computer cannot be assumed to resolve that path.
- `sym-lib-table` refers to `Spikeling_v3.0-altium-import.kicad_sym`, whereas the repository contains `Spikeling_v3.2-altium-import.kicad_sym`. Confirm the intended library and symbol identities before correcting the table.

The stored DRC report also identifies a mismatch between J7 and a footprint in the `Maxime` library. Preserve the embedded PCB footprint until its geometry and pad numbering have been reviewed. Do not use a blanket library-update operation as a repair.

For a reproducible design, supply redistributable custom symbols, footprints and any required 3D models using project-relative references where possible. Record the provenance and licence of third-party resources. Open the schematic and PCB on a clean environment, resolve libraries, compare symbol/footprint assignments and run the electrical and design-rule checks before changing or regenerating production files.

## PCB fabrication and PCBA workflow

1. Select the PCB revision and source commit; record the KiCad version and intended assembly variant.
2. Open the design, resolve libraries and inspect the schematic, layout, stack-up, board outline, mounting features, connector clearance and population options.
3. Run ERC (electrical rules check) and DRC (design rules check). Investigate all errors, warnings, exclusions and disabled checks; record accepted exceptions with their rationale.
4. Generate the required Gerber layers and plated/non-plated drill files. Use the manufacturer requirements and chosen design parameters rather than assuming generic board settings.
5. Inspect the Gerbers and drill files in a viewer, including copper, outline, mask, silkscreen, holes and any paste layers used for assembly. Reconcile the archive contents with the selected revision.
6. For PCBA, reconcile the BOM, placement file, fitted/not-fitted parts, manufacturer part numbers and component orientations. Inspect the supplier's preview on both sides, including connector and IC pin-1 orientation.
7. Review the supplier's DFM (design for manufacture) feedback, stack-up, tolerances, material, copper weight, finish, board thickness and assembly capabilities. Obtain approval for any required deviation before ordering.
8. Archive the exact submitted package, approved assembly list and supplier confirmation. Inspect and test the delivered boards using the [Assembly](assembly.md) and [Calibration](calibration.md) guidance.

The stored fabrication-toolkit options have `EXCLUDE DNP` set to `false` for both revisions; the V3.2 export also enables `ALL_ACTIVE_LAYERS`. These settings make it especially important to inspect actual population intent and the required fabrication layers rather than assume the exports have already removed unneeded parts or layers. The V3.2 production directory includes copper, mask, paste, silkscreen, edge-cut and drill files as well as documentation/auxiliary layers. The ZIP contents have not been independently inspected in this audit.

## Manufacturing readiness

The [stored V3.2 DRC report](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Hardware/PCB/Spikeling%203.2/DRC.rpt) is dated 28 April 2026. It records 18 excluded violations: two hole-clearance errors at the USB-C connector J1 (0.2036 mm measured in the layout against a configured 0.2500 mm rule), one J7 library-footprint mismatch, and 15 silkscreen text-height warnings. It reports zero unconnected pads and zero footprint errors under the recorded configuration, but also lists ignored checks.

!!! warning "Not a clean DRC acceptance"
    Exclusions do not establish that a design meets a manufacturer's capability. Review the USB connector clearances, footprint mismatch and silkscreen warnings; restore or justify disabled checks, rerun ERC/DRC and document the results. A fresh fabrication review and physical acceptance remain necessary.

### Pre-order checklist

- [ ] PCB revision, source commit, schematic, layout and export package agree.
- [ ] Required libraries resolve on a clean installation.
- [ ] ERC/DRC results and exclusions have been reviewed and recorded.
- [ ] Fabrication settings and Gerber/drill preview have been approved.
- [ ] BOM, placement, mechanical features and fitted/not-fitted list agree.
- [ ] Component stock, substitutes, side, orientation and manual assembly have been checked.
- [ ] Manufacturer feedback and order-specific deviations are documented.
- [ ] A bring-up and acceptance plan exists for delivered boards.

Retain the manufacturing record with the board revision and batch identifier. Include source commit, tool versions, final fabrication archive, final BOM and placement files, supplier/order configuration, substitutions, assembly exceptions and subsequent electrical/functional test results. Do not label a package as validated merely because it was accepted by an ordering interface.

## Licence and further reading

The hardware design is provided under the [CERN Open Hardware Licence Version 2 – Strongly Reciprocal (CERN-OHL-S-2.0)](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/LICENSES/CERN-OHL-S-2.0.txt). Retain the applicable notices and source-location information when reproducing or modifying the design. See [Licence](../community/license.md) for the broader project licensing information.

Continue with [Assembly](assembly.md), [Calibration](calibration.md), [Mechanical mounting](mechanical-mounting.md) and [Safety and handling](safety-and-handling.md).
