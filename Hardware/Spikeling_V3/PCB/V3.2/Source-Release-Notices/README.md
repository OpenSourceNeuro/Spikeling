# Spikeling V3.2 — editable PCB design source (r1)

This is the V3.2 PCB design, prepared as a stand-alone editable source distribution by Open Source Neuro (OSN). The source package revision r1 identifies a source-presentation and library-portability update; it is not a new hardware revision or desktop software release.

Copyright (c) 2026 OpenSourceNeuro contributors.

Source Location: https://github.com/OpenSourceNeuro/Spikeling

Original historical design snapshot: [commit 9c85a7e6e944f6ee42c433ff7e63ac1d792082bb](https://github.com/OpenSourceNeuro/Spikeling/tree/9c85a7e6e944f6ee42c433ff7e63ac1d792082bb). This source archive contains the modified, portable design itself, not only a pointer to the historical design.

Proposed version-specific distribution location (not active until publication): https://github.com/OpenSourceNeuro/Spikeling-Distribution/releases/tag/pcb-v3.2-source-r1

## Opening the project

1. Extract the archive, keeping its directory structure intact.
2. Open `PROJECT/Spikeling_v3.2.kicad_pro` in KiCad. The portable 2D project was prepared and checked with KiCad 10.0.8.
3. The included project-relative symbol and footprint tables resolve the local libraries without installing any external custom library. External 3D model references have intentionally been removed; this is not a complete 3D assembly.
4. See [TERMINAL-GUIDE.md](TERMINAL-GUIDE.md) for factual terminal roles and design connectivity where simplified functional blocks are used. Existing internal library identifiers and historical assessment labels are retained to preserve the native project identity.

## What was changed (28 December 2026)

- Replaced unresolved historical imported symbol graphics with either independent functional symbols or selected/adapted stock KiCad symbols; all existing wire anchors, native pin facts and electrical net connections were retained.
- Replaced uncertain vendor footprint graphics with independent component-body geometry from dimensional facts where needed. Retained existing pad geometry, placement, routing, zones and board outline. Local footprint and symbol libraries are now included.
- Recovered original OSN footprint variants and retained original board-label and composite artwork. Removed optional external model references. Added independent pin-1 indicators and generic reference annotations on the applicable fabrication layer without moving the pads.
- Refined seven symbol families and the associated 18 placed reference/value presentations; the OPA380 NC connection graphics now meet the outline. Five other families receive role clarification in the accompanying terminal guide. All native pin records and electrical netlist data remain the same.
- Documented source rights and upstream library changes, including licence notices and source identity, in the included notice and provenance files.

## Verification and limits

The corrected PCB is byte-identical to the integrated source candidate. The native schematic netlist has exactly 219 physical components, 151 named nets and 630 terminal records. Both the component/library records and connections were identical before and after the presentation changes. The integrated PCB has 233 placed footprints, 2223 native track/via records, 10 zones and 52 board drawings.

The preceding integrated-source DRC comparison retained two historical USB-C hole-clearance findings and five silkscreen text-height findings; no unconnected items were reported. It removed 199 unavailable-library findings. Two footprint families (120 instances) retain historical absent courtyards, four (9 instances) retain undersized courtyards, and D15's exact procurement MPN remains unresolved. Native schematic pin types are inherited from the earlier source; this is not an ERC validation. Supplier terminal numbering/polarity should be verified before fabrication. Pad-1 marks are not instructions for polarity.

This is a scoped PCB design-source disclosure, **not** a fabrication or assembly authorization, an independently production-qualified design, a certification or the complete source for every version or physical configuration of Spikeling. The historical cover/3D model files, V2.5 hardware, manufacturing exports, firmware binaries and board shipment obligations are separate. No distribution of the older unresolved CAD libraries, font software or plugin is implied.

## Licensing and support

Read [NOTICE.md](NOTICE.md), [FILE-RIGHTS.json](FILE-RIGHTS.json), [SOURCE-PROVENANCE.json](SOURCE-PROVENANCE.json) and the [LICENSES](LICENSES/) directory. Original OSN hardware source is CERN-OHL-S-2.0; the separately distributed KiCad library subsets and derivatives are CC BY-SA 4.0 with the applicable KiCad library licence exception; original artwork and separately scoped label output retain their specified terms. The original source notice and upstream attributions are not superseded by the new archive.

For source assistance, use the [Spikeling issue tracker](https://github.com/OpenSourceNeuro/Spikeling/issues) or [Open Source Neuro website](https://www.opensourceneuro.com/index.php/spikeling/). The desktop application downloads and version numbering are distinct from this design-source package.
