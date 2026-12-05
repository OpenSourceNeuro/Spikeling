# Third-party notices and preliminary inventory

This is an initial register, not a complete binary redistribution notice or a certification of compliance. Existing upstream notices and file-specific terms remain authoritative. The inventory baseline is [67e70fe](https://github.com/OpenSourceNeuro/Spikeling/tree/67e70fead0afa33664faeed54e79b053efaad4aa). See [licensing policy](LICENSING.md) and [provenance](PROVENANCE.md).

## Historical upstream

- Original Spikeling: [Baden Lab](https://github.com/BadenLab/Spikeling), copyright (c) 2018 Baden Lab, [MIT notice](LICENSES/MIT.txt). Preserve the notice with retained substantial portions.
- Archived V2.4 PCB: [CERN-OHL v1.2](LICENSES/CERN-OHL-1.2.txt); preserve applicable original design and modification notices.

## Bundled embedded libraries

The versions and licence texts below were observed in the local library metadata and licence files, not inferred from the current upstream release. Review source-level exceptions and actual link inclusion before binary release.

| Library | Version | Local licence evidence | Outstanding checks |
| --- | --- | --- | --- |
| [Arduino-SerialCommand](https://github.com/shyd/Arduino-SerialCommand) | 1.0.0 | [GPLv3 text](Firmware/Librairies/Arduino-SerialCommand/LICENSE) | Source-level grant and modifications |
| [ArduinoJson](https://github.com/bblanchon/ArduinoJson) | 7.4.2 | [MIT](Firmware/Librairies/ArduinoJson/LICENSE.txt), Benoit Blanchon | Distribution notices |
| [Gaussian](https://github.com/ivanseidel/Gaussian) | 1.0.7 | [MIT text](Firmware/Librairies/Gaussian/LICENSE.txt) | Upstream copyright placeholder; verify author notice without inventing a year |
| [MCP_ADC](https://github.com/RobTillaart/MCP_ADC) | 0.5.1 | [MIT](Firmware/Librairies/MCP_ADC/LICENSE), Rob Tillaart | Distribution notices |
| [MCP_DAC](https://github.com/RobTillaart/MCP_DAC) | 0.5.3 | [MIT](Firmware/Librairies/MCP_DAC/LICENSE), Rob Tillaart | Distribution notices |
| [WebSockets](https://github.com/Links2004/arduinoWebSockets) | 2.7.2 | [LGPL v2.1 text](Firmware/Librairies/WebSockets/LICENSE); [libb64 notice](Firmware/Librairies/WebSockets/src/libb64/LICENSE) | Exact grants, actual linkage and redistribution obligations |

Arduino ESP32 core, ESP-IDF, bootloader and other linked toolchain components require target-specific inventory.

## Desktop and other software

The [runtime requirements](Software/GUI%20-%20PyQt6-PySide6/requirements.txt) and [build requirements](Software/GUI%20-%20PyQt6-PySide6/requirements-build.txt) pin PySide6, NumPy, pandas, PyQtGraph, SciPy, pyserial, PyInstaller and associated build tools. These are not a complete SBOM. The packaged native libraries, Qt modules/plugins and transitive dependencies must be identified and their applicable terms verified. The current release workflow does not explicitly stage a standalone licence/notice bundle. Android Gradle dependencies and documentation tooling require separate inventories.

## Scientific and visual resources

- The experimental Hay et al. (2011) / ModelDB 139653 offline workflow and provisional results have been retired from the maintained tree. No Hay-derived bank was integrated into the live Scope or packaged in the runtime bank directory at the reviewed revision. Historical work remains in Git history, and this retirement does not resolve or grant rights in the upstream model or derived results. Do not restore or redistribute a Hay-derived bank without separate rights and scientific acceptance evidence. The model-independent spatial-bank reader, synthetic fixtures and independent finite-line integral remain available for testing.
- GECI preview PNGs: Paul Rignanese contributed the offline PyMOL rendering workflow; structural coordinates are fetched from the PDB (see [wwPDB usage policy](https://www.wwpdb.org/about/usage-policies)). Record the exact PyMOL edition and confirm rights in the rendered images. No new licence is asserted for those PNGs here.
- Alcarin Tengwar font: Toshi Omagari, SIL Open Font License 1.1; [bundled notice](Software/GUI%20-%20PyQt6-PySide6/resources/fonts/Alcarin-OFL.txt). Verify notice accessibility in releases.
- Generated teaching datasets and notebook code: distinct rights and manifests; review separately from documentation prose.
- Photographs, partner marks and other artwork: verify origin and permissions; do not infer licensing from repository inclusion.

## Hardware libraries

Official KiCad library files have their own applicable terms and library exception. Verify exact sources of imported EasyEDA/JLCPCB symbols, footprints and STEP models, including any recovered models. Replace or reference externally those resources that cannot be redistributed. The V3.2 footprint library table contains a nonportable local path requiring separate hardware remediation.

## Release gate

Before claiming completed third-party compliance, verify actual firmware and GUI distributions, collect licence texts and notices, provide applicable corresponding source information, record unresolved rights and generate a version-specific dependency inventory. This register does not supersede any licence and does not change the existing release or source files.
