# Third-party notices and preliminary inventory

This is an initial register, not a complete binary redistribution notice or a certification of compliance. Existing upstream notices and file-specific terms remain authoritative. The inventory baseline is [67e70fe](https://github.com/OpenSourceNeuro/Spikeling/tree/67e70fead0afa33664faeed54e79b053efaad4aa). See [licensing policy](LICENSING.md) and [provenance](PROVENANCE.md).

## Release-specific notices and remaining scope

Consult the notices and inventory delivered with the [firmware source](https://github.com/OpenSourceNeuro/Spikeling-Distribution/releases/tag/firmware-source-20261226-9c85a7e6), [educational downloads](https://github.com/OpenSourceNeuro/Spikeling-Distribution/releases/tag/education-downloads-v1-20261227-9c85a7e6) and [V3.2 PCB source](https://github.com/OpenSourceNeuro/Spikeling-Distribution/releases/tag/pcb-v3.2-source-r1) releases, together with the [website notices](https://opensourceneuro.github.io/Spikeling/community/website-notices/). The [historical source assistance index](https://github.com/OpenSourceNeuro/Spikeling-Distribution/blob/main/V3.2.1-SOURCE-ASSISTANCE.md) provides available version-specific historical material and a partial source/notice supplement. Exact supplier-origin components, applicable rights and complete source for retained historical binaries and prospective binaries are tracked separately; a generic upstream licence or matching version is not asserted to establish complete correspondence. Preserve all original attribution, licence texts and notices; these links supplement rather than replace them.

The [archived SerialCommand notices](../Documentation/Archives/Spikeling%20v2.4/Arduino/Librairies/Arduino-SerialCommand/) apply alongside the original source headers. SerialCommand retains LGPL-3.0-or-later core headers. WebSockets includes LGPL-2.1-or-later material and separate bundled notices. Preserve the relevant headers and the [portion-specific register](../Firmware/Source-Release-Notices/SOURCE-LICENCE-SCOPE.json). The maintained voltage-clamp source references NEURON hh.mod. Retain the copyright and generator alongside the generated gate table.

## Source notices by version

- Keep the [firmware notices](../Firmware/Source-Release-Notices/THIRD-PARTY-NOTICES.md), [NEURON copyright](../Firmware/tools/NEURON-Copyright.txt), source headers and library licences together.
- Retain the [V3.2 design notice](../Hardware/Spikeling_V3/PCB/V3.2/Source-Release-Notices/NOTICE.md) and the associated KiCad library terms.
- Preserve the [archive credits and notices](../Archives/), including the V1 GPIO adaptation and V2.4 library supplements.

## Indicator structures

The [original preview workflow](https://github.com/OpenSourceNeuro/Spikeling/commit/361fa5e6e3c4b52273a687e6274dd12751bf822d) and the separately regenerated 144-image edition use different rendering histories. The [scoped graphical policy](LICENSING.md#indicator-illustrations) identifies the latter edition. Keep each structure identifier, scientific citation and rendering credit with its corresponding figure. The wwPDB archive’s CC0 coordinate policy covers the input data. It confers no rights in a PyMOL distribution or an earlier preview.

Paul Rignanese contributed the original molecular rendering workflow and graphical style. The molecular coordinates, scientific papers, rendering software and graphical expression have separate origins. Cite the relevant structure and authors when discussing the corresponding indicators.

| Structure | Indicator | Scientific credit |
| --- | --- | --- |
| [3EK4](https://doi.org/10.2210/pdb3ek4/pdb) | GCaMP2 | [Akerboom et al.](https://doi.org/10.1074/jbc.M807657200) |
| [3WLD](https://doi.org/10.2210/pdb3wld/pdb) | GCaMP6m | [Ding et al.](https://doi.org/10.1007/s11427-013-4599-5) |
| [4I2Y](https://doi.org/10.2210/pdb4i2y/pdb) | R-GECO1 | [Akerboom et al.](https://doi.org/10.3389/fnmol.2013.00002) |
| [3U0K](https://doi.org/10.2210/pdb3u0k/pdb) | RCaMP | [Akerboom et al.](https://doi.org/10.3389/fnmol.2013.00002) |

These references identify the scientific inputs. They confer no additional rights over preview images, authoring environments or application resources.

## Historical upstream

- Original Spikeling: [Baden Lab](https://github.com/BadenLab/Spikeling), copyright (c) 2018 Baden Lab, [MIT notice](../LICENSES/MIT.txt). Preserve the notice with retained substantial portions.
- Archived V2.4 PCB: [CERN-OHL v1.2](../LICENSES/CERN-OHL-1.2.txt); preserve applicable original design and modification notices.

## Bundled embedded libraries

The versions and licence texts below were observed in the bundled library metadata and licence files, not inferred from the current upstream release. Review source-level exceptions and actual link inclusion before binary release.

| Library | Version | Local licence evidence | Outstanding checks |
| --- | --- | --- | --- |
| [Arduino-SerialCommand](https://github.com/shyd/Arduino-SerialCommand) | 1.0.0 | LGPL-3.0-or-later core headers; [LGPL companion](../Firmware/Librairies/Arduino-SerialCommand/LICENSE.LGPL-3.0.txt) and [original GPLv3 text](../Firmware/Librairies/Arduino-SerialCommand/LICENSE) | Source-specific scope; linked firmware obligations open |
| [ArduinoJson](https://github.com/bblanchon/ArduinoJson) | 7.4.2 | [MIT](../Firmware/Librairies/ArduinoJson/LICENSE.txt), Benoit Blanchon | Distribution notices |
| [Gaussian](https://github.com/ivanseidel/Gaussian) | 1.0.7 | [MIT text](../Firmware/Librairies/Gaussian/LICENSE.txt) | Upstream copyright placeholder; verify author notice without inventing a year |
| [MCP_ADC](https://github.com/RobTillaart/MCP_ADC) | 0.5.1 | [MIT](../Firmware/Librairies/MCP_ADC/LICENSE), Rob Tillaart | Distribution notices |
| [MCP_DAC](https://github.com/RobTillaart/MCP_DAC) | 0.5.3 | [MIT](../Firmware/Librairies/MCP_DAC/LICENSE), Rob Tillaart | Distribution notices |
| [WebSockets](https://github.com/Links2004/arduinoWebSockets) | 2.7.2 | [LGPL v2.1 text](../Firmware/Librairies/WebSockets/LICENSE); [libb64 notice](../Firmware/Librairies/WebSockets/src/libb64/LICENSE) | Exact grants, actual linkage and redistribution obligations |

Arduino ESP32 core, ESP-IDF, bootloader and other linked toolchain components require target-specific inventory.

## Desktop and other software

The [runtime requirements](../Software/GUI%20-%20PyQt6-PySide6/requirements.txt) and [build requirements](../Software/GUI%20-%20PyQt6-PySide6/requirements-build.txt) pin PySide6, NumPy, pandas, PyQtGraph, SciPy, pyserial, PyInstaller and associated build tools. These are not a complete SBOM. The packaged native libraries, Qt modules/plugins and transitive dependencies must be identified and their applicable terms verified. The current release workflow does not explicitly stage a standalone licence/notice bundle. Android Gradle dependencies and documentation tooling require separate inventories.

## Scientific and visual resources

- The experimental Hay et al. (2011) / ModelDB 139653 offline workflow and provisional results have been retired from the maintained tree. No Hay-derived bank was integrated into the live Scope or packaged in the runtime bank directory at the reviewed revision. Historical work remains in Git history, and this retirement does not resolve or grant rights in the upstream model or derived results. Do not restore or redistribute a Hay-derived bank without separate rights and scientific acceptance evidence. The model-independent spatial-bank reader, synthetic fixtures and independent finite-line integral remain available for testing.
- GECI preview PNGs: Paul Rignanese contributed the offline PyMOL rendering workflow; structural coordinates are fetched from the PDB (see [wwPDB usage policy](https://www.wwpdb.org/about/usage-policies)). Record the exact PyMOL edition and confirm rights in the rendered images. No new licence is asserted for those PNGs here.
- Alcarin Tengwar font: Toshi Omagari, SIL Open Font License 1.1; [bundled notice](../Software/GUI%20-%20PyQt6-PySide6/resources/fonts/Alcarin-OFL.txt). Verify notice accessibility in releases.
- Generated teaching datasets and notebook code: distinct rights and manifests; review separately from documentation prose.
- Photographs, partner marks and other artwork: verify origin and permissions; do not infer licensing from repository inclusion.

## Hardware libraries

Official KiCad library files have their own applicable terms and library exception. Verify exact sources of imported EasyEDA/JLCPCB symbols, footprints and STEP models, including any recovered models. Replace or reference externally those resources that cannot be redistributed. The earlier footprint-table issue concerned the legacy project. The [published V3.2 source](../Hardware/Spikeling_V3/PCB/V3.2/) uses local tables and includes the required symbol and footprint definitions. Its [rights inventory](../Hardware/Spikeling_V3/PCB/V3.2/Source-Release-Notices/FILE-RIGHTS.json) covers the selected packet. Check other imports and mechanical assets independently.

## Release gate

Before claiming completed third-party compliance, verify actual firmware and GUI distributions, collect licence texts and notices, provide applicable corresponding source information, record unresolved rights and generate a version-specific dependency inventory. This register does not supersede any licence and does not change the existing release or source files.

## Final audit redistribution checkpoint

The inventory below describes the earlier packaging review. Current delivery requirements are in [Redistribution](REDISTRIBUTION.md).

This checkpoint updates the review status of the earlier
preliminary inventory. Existing upstream notices remain
authoritative.

### Windows frozen binary evidence

The previously qualified Windows desktop and recovery
executables were built from
`9c70f1488e2e195d8332d10ce33a7cd6fc7e884f`.

FA11 identified 302 native-library entries in the desktop
executable and 58 in the recovery executable. All 360
matched installed dependency files byte-for-byte.

The desktop executable contained 19 duplicate native
payload groups. Their removal is deferred pending
separate collection and runtime qualification.

The installed file identities establish native binary
provenance within the inspected scope, not necessarily
unique package ownership or redistribution permission.

### Maintained packaging mechanism

The four specifications in that review
collect project licence, attribution and provenance
records into the executable.

An offline legal notice viewer and independent recovery
`--licenses` command provide user access to these
first-party records.

The reviewed configuration covered four inventory targets. The GUI workflow is disabled.

These changes address notice collection and evidence
capture at source level. They do not yet establish a
complete third-party notice bundle or corresponding
source arrangement.

Final frozen resource verification remains required.

### Open third-party review items

- Applicable Qt and PySide6 open-source grants,
  third-party notices and corresponding source.
- NumPy, SciPy and pandas bundled native libraries
  and their specific redistribution notices.
- PyInstaller licence and bootloader exception.
- Complete Python and native runtime notices.
- OpenSSL additional applicable notices.
- XZ/liblzma referenced individual licence texts.
- Microsoft runtime redistribution permissions.
- Firmware core, ESP-IDF and actual linked dependencies.
- Scientific asset and graphical contribution rights.
- Exact corresponding-source access arrangements.

The existing Alcarin Tengwar OFL notice was identified
inside the historical FA8 desktop executable. Verify
its preservation in final release binaries.

### Hardware library status

The [portable project](../Hardware/Spikeling_V3/PCB/V3.2/) includes the terms for its own recovered and imported definitions. Keep those records separate from older mechanical exports and unrelated CAD files.

### Data and molecular structure resources

See the [asset register](../Documentation/docs/assets/downloads/example-data/rights-additional-assets.json), [indicator citations](#indicator-structures) and [wwPDB usage policy](https://www.wwpdb.org/about/usage-policies). Coordinate data, rendered images and PyMOL tools have distinct terms. Individual historical images require their specific notices.

### Publication disposition

The [three scoped publications](REDISTRIBUTION.md#published-source-and-remaining-obligations) include their own recipient records. Preserve the notices for the chosen version and retain any additional library or portion-specific credits. For a desktop archive, recovery utility or programmed board, identify the delivered components and provide the matching notices and required source for that particular distribution. Earlier component tables describe the reviewed versions. The [release decision](REDISTRIBUTION.md#status) governs new packages.
