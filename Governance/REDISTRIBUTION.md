# Source delivery and redistribution

The [v3.2.1 release](https://github.com/OpenSourceNeuro/Spikeling/releases/tag/v3.2.1) remains available with its original checksums and [historical source assistance](https://github.com/OpenSourceNeuro/Spikeling-Distribution/blob/main/V3.2.1-SOURCE-ASSISTANCE.md). That assistance is partial. For each recipient, identify the exact version, platform and delivered components before selecting source and notices.

The [firmware packet](../Firmware/Source-Release-Notices/) covers editable source. Compiled firmware and pre-flashed boards require a separate check of the matching revision, toolchain inputs, linked third-party libraries, applicable installation information and the actual source delivery route. A different checkout cannot establish correspondence.

The GUI build and release workflow is disabled. A new desktop package needs its own review of dependencies, Qt terms, resources, supplier modifications, corresponding source and notices. Website assets and educational downloads carry [separate notices](../Documentation/docs/community/website-notices.md).

## Status

**REVIEW_REQUIRED — new binary publication is blocked.**

This document records the remaining release obligations.
It is not a legal opinion, complete software bill of materials
or assertion of redistribution compliance.

The project licence policy is defined in [LICENSING.md](LICENSING.md).
See also [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md),
[PROVENANCE.md](PROVENANCE.md) and [AUTHORS.md](AUTHORS.md).

## Request source or notices

Historical recipients may request applicable source or notices through the [project issue tracker](https://github.com/OpenSourceNeuro/Spikeling/issues) or [Open Source Neuro website](https://www.opensourceneuro.com/index.php/spikeling/).

Include the version or release tag, exact asset filename, platform and architecture, and whether you used the GUI, recovery tool or a board. For a pre-flashed device, give the board revision and firmware identifier if available. If the version is unknown, describe when and how you received it. Keep personal details and recordings out of public issues.

The maintainer should match the request to the actual distribution, provide the verified version-specific files and notices through the applicable delivery route, identify remaining gaps and track them through resolution. Keep assistance available for previous recipients even if an attachment has been withdrawn. Preserve the original tag, asset identity and checksums when issuing a separate supplement.

## Published source and remaining obligations

| Published material | What recipients can obtain | Remaining scope |
| --- | --- | --- |
| [Firmware source](https://github.com/OpenSourceNeuro/Spikeling-Distribution/releases/tag/firmware-source-20261226-9c85a7e6) | Editable sketches, bundled source, tools, inventory and notices for the selected revision | Match linked components, build inputs, installation information and delivery to the actual image and each pre-flashed board. |
| [Teaching downloads](https://github.com/OpenSourceNeuro/Spikeling-Distribution/releases/tag/education-downloads-v1-20261227-9c85a7e6) | Versioned teaching resources and their specific credits and licence records | Follow the file and cell scopes for data, code and explanatory text. Other recordings and historical materials remain separate. |
| [V3.2 PCB source](https://github.com/OpenSourceNeuro/Spikeling-Distribution/releases/tag/pcb-v3.2-source-r1) | Editable board and schematic with portable libraries, source inventory and notices | Identify the full product configuration and delivery route for any actual shipment. Mechanical parts, other exports and installed firmware remain separate. |

The separate desktop source package remains unpublished. The [historical assistance index](https://github.com/OpenSourceNeuro/Spikeling-Distribution/blob/main/V3.2.1-SOURCE-ASSISTANCE.md) provides partial assistance for v3.2.1. Its existing downloads remain available by a continuity decision. Earlier unresolved attachments were withdrawn while historical tags and review history were retained. Recipients of earlier versions can still use the routes above. Prioritise matching source and notices for delivered programs and boards.

## Qualification scope

The historical Windows FA8 binaries were built from
`9c70f1488e2e195d8332d10ce33a7cd6fc7e884f`.

FA11 identified 302 native-library entries in the desktop
executable and 58 in the independent recovery executable.
All 360 entries matched installed files byte-for-byte.

This establishes file provenance within that inspected
scope. It does not establish redistribution permission,
complete package ownership or corresponding-source compliance.

The final release binaries must be assessed independently.

## First-party notices

The four reviewed PyInstaller specifications collected seven
project legal resources into the executable.

The reviewed desktop About page provided offline access to this
collection. The independent recovery executable exposes
the same records through `--licenses`.

These records are not a complete third-party notice bundle.
Their presence must be checked in the final frozen binaries.

## Build-time redistribution inventory

The packaging specifications support the
`SPIKELING_REDISTRIBUTION_DIR` environment variable.

When enabled, the shared inventory mechanism records
PyInstaller collection inputs, installed package ownership,
versions, hashes and candidate notices.

The disabled GUI workflow configures this mechanism for Windows, Linux,
macOS and the independent Windows recovery helper.

Inventory JSON files are retained as review artifacts.
Raw candidate notice files are not included in the public
application archives by this mechanism.

Collection inventories are not post-build binary inventories.
Unattributed or unavailable collection inputs require review.

## Component review register

| Component | Required evidence | Status |
| --- | --- | --- |
| Spikeling software | Exact release source and build scripts; applicable notices | OPEN |
| Qt and PySide6 | Exact versions, applicable GPL or other grants, third-party notices and corresponding source | OPEN |
| Qt Virtual Keyboard | Module-specific terms or qualified removal | OPEN |
| NumPy and SciPy | Wheel notices, bundled BLAS and other native component terms | OPEN |
| pandas and PyQtGraph | Applicable original and bundled-resource notices | OPEN |
| PyInstaller | Applicable licence and bootloader exception | OPEN |
| CPython | Applicable runtime licence and attribution | OPEN |
| OpenSSL and other native libraries | Complete original notices and applicable additional terms | OPEN |
| XZ/liblzma | Complete referenced licence texts | OPEN |
| Microsoft runtime | Applicable redistribution grant for the actual files | OPEN |
| Alcarin Tengwar | Original OFL notice and final frozen inclusion | OPEN |
| GECI previews and other artwork | Applicable provenance and redistribution permissions | OPEN |

The component register is a minimum review scope, not an
exhaustive list of the final distributed components.

## Version-specific delivery

Record the source revision, exact archive and checksum, operating system, CPU and build inputs for each release. Keep the original desktop and independent recovery inventories separate. Historical Windows dependency identities and the supplier notice references have been recovered. Matching file hashes establish which material was used. Component permissions, modified supplier sources, final notices and the delivery of corresponding source still need release-specific verification.

For the proposed Windows packaging route, check the selected GPLv3-eligible Qt components and full translation catalogue, including dependent texts, against the final desktop inventory. The recovery package must carry no Qt catalogues. Verify the proposed Mesa exclusion against the delivered files. Treat the independently obtained Microsoft runtime as a prerequisite and account separately for any Microsoft code actually bundled or embedded. Resolve Qt and OpenBLAS source correspondence, dependencies and applicable supplier terms for each package. Apply the same version-specific review to the other desktop platforms.

For firmware, record the board, exact sketch, platform core, library revisions, local changes, linker inputs and relevant build and installation scripts. Identify which source and notices each recipient received and test the delivery route against that record. For physical distribution, identify the device revision, matching editable design, source location, assembly information and the applicable recipient arrangements. Previously supplied boards require their own records. Match every board to the source actually installed at handover, including any supplier changes. Retain the delivery date, source location and duration of the applicable offer. Verify continued access and record any version-specific remedy. The archived V2.5 firmware is a development snapshot. The through-hole V2.5 design has never been manufactured, sold or used.

## Corresponding source

For every GPL-covered release, identify the exact source
revision and all applicable corresponding-source material,
including required build and installation scripts.

Determine the applicable obligations for linked or bundled
GPL-covered dependencies and any relevant exceptions.

Provide clear release-specific instructions for obtaining
the required corresponding source at no additional charge
under the applicable distribution provisions.

A link to a moving repository branch is not a complete
corresponding-source arrangement.

Do not describe source availability as established until
the actual required files and access mechanisms are verified.

### Delivery record for each recipient group

For downloads, record the exact release, asset and checksum, the matching source location and the instructions shown alongside that asset. Verify access from a recipient’s perspective. Keep the delivery record for the period applicable to that release. A newer branch or a different platform archive cannot supply missing version-specific material.

For a programmed device, identify the installed image and any board-specific changes, the design revision, the notices supplied with the unit and the actual source location or offer used at handover. Record the term and fulfilment of that arrangement. Check earlier shipments independently and provide any missing material through the [recipient support routes](#request-source-or-notices).

## Pre-publication acceptance

Before publishing new executables:

- [ ] Freeze the release source revision.
- [ ] Qualify the desktop builds on their target platforms.
- [ ] Qualify the independent recovery executable.
- [ ] Retain the actual final binary inventories and hashes.
- [ ] Resolve the origin of all relevant distributed components.
- [ ] Review applicable licence grants and redistribution terms.
- [ ] Prepare the complete reviewed licence and notice bundle.
- [ ] Resolve scientific and graphical asset permissions.
- [ ] Verify corresponding-source availability and instructions.
- [ ] Verify user-accessible legal information in frozen builds.
- [ ] Verify existing updater compatibility.
- [ ] Review and approve the release-specific compliance evidence.

The automatic publication stop in the current workflow must
remain in place until an appropriate reviewed publication
procedure or release gate replaces it.

Development build artifacts are also distributions when
made accessible to other parties. Do not treat development,
test or prerelease labels as exemptions from applicable
licence obligations. Control access to unreviewed binaries.

## Primary licence references

- GNU GPL version 3:
  https://www.gnu.org/licenses/gpl-3.0.html
- GNU licence FAQ:
  https://www.gnu.org/licenses/gpl-faq.html
- Qt licensing:
  https://doc.qt.io/qt-6/licensing.html
- Qt third-party component licences:
  https://doc.qt.io/qt-6/licenses-used-in-qt.html
- Microsoft Visual C++ redistribution:
  https://learn.microsoft.com/en-us/cpp/windows/redistributing-visual-cpp-files

Use the terms and source material applicable to the exact
distributed versions, not merely the latest online versions.

## Existing releases

Earlier release assets and their checksum manifests must
not be silently replaced or retagged.

Earlier distributions retain their own outstanding obligations.
Any remediation of earlier releases requires a separate
documented assessment.
