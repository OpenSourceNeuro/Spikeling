# Spikeling firmware - scoped source-only notices

## Original and inherited project material

Original maintained OSN firmware and applicable authoring code: GPL-3.0-or-later, subject to each source's original notices and retained third-party material. Original, rights-cleared documentation prose follows the approved project CC BY-SA 4.0 policy where applicable; portions identified by more specific grants (including source and historical material) retain those terms. This is not a blanket grant over every included file. The untouched file-specific notices prevail. See LICENSE.txt, LICENSES/, Governance/AUTHORS.md and CITATION.cff. Original inherited Spikeling portions from Baden Lab retain their 2018 MIT notice (LICENSES/MIT.txt). Preserve the earlier contributor credits for Tom Baden, Maxime J. Y. Zimmermann, Thomas Euler and other scoped contributors as described in AUTHORS.md. V2 and V2.5 adaptations from the later V3 sources are described in the original target READMEs with dates and source references. R9 selected this snapshot on 26 December 2026 without changing the existing code.

## Included Arduino libraries

| Component and selected upstream reference | Scope and original notices |
|---|---|
| Arduino-SerialCommand 1.0.0 — https://github.com/shyd/Arduino-SerialCommand/tree/25599a0c44fef951301a41d74f78cd76fa5af129 | Core source header grants LGPL-3.0-or-later. Preserve Mingyu Kim (2018), Stefan Rado (2012), Steven Cogswell (2011) and original notices; original GPLv3 file and LGPL-3.0 companion both included. |
| MCP_ADC 0.5.1 — https://github.com/RobTillaart/MCP_ADC/tree/e1133bc9f9ef51572f703f15c4a132acc89906af | MIT; Rob Tillaart 2019–2024. The local LICENSE, source headers and library.properties are retained. |
| MCP_DAC 0.5.3 — https://github.com/RobTillaart/MCP_DAC/tree/2af5bb68ee207b54bd7352cb6d04f355afcbdf38 | MIT; Rob Tillaart 2021–2025. The local LICENSE, source headers and library.properties are retained. |

These are selected core-source subsets, not wholesale upstream distributions. File-specific terms and modification notices are preserved; any actual binary linkage, LGPL combined-work compliance and platform object-code permissions are assessed separately against the delivered binaries.

## Scientific sources

The original Spikeling publication: https://doi.org/10.1371/journal.pbio.2006760 (see CITATION.cff and original authorship notice).

Izhikevich (2003) simple spiking-neuron model: https://doi.org/10.1109/TNN.2003.820440; Izhikevich (2004) firing patterns: https://doi.org/10.1109/TNN.2004.832719. These are scientific/method references, not grants to copy a separate implementation.

The short-term plasticity code identifies simplified Tsodyks–Markram-inspired classroom dynamics (https://doi.org/10.1073/pnas.94.2.719); the active clamp follows Hodgkin–Huxley-style kinetics (https://doi.org/10.1113/jphysiol.1952.sp004764). These are scientific/method references.

The active voltage-clamp source and generator reference NEURON hh.mod and its canonical 6.3 degrees C kinetics. The earlier pinned comparison is https://github.com/neuronsimulator/nrn/blob/c9e3f5623aac4bac81b759caba2ca6499f8f688d/src/nrnoc/hh.mod. The recovered scoped reference notice, Firmware/tools/NEURON-Copyright.txt, preserves Michael Hines's 2018 three-clause BSD text. This does not claim that the pinned comparison is the original historical source revision or that NEURON's compiled library is linked.

## Not delivered in this archive

Arduino CLI 1.6.0 and Espressif Arduino core 3.3.12 are separately obtained toolchain/platform inputs, not included SDK binaries. Optional ArduinoJson, WebSockets and Gaussian vendor trees are excluded. The dormant Wi-Fi headers in V2, V2.5 and V3 remain editable; fixed values are public example device defaults, not safe production network settings. Optional dependencies are not bundled and this is not the supported USB target. Historical programs, recordings, datasets, hardware, GUI, images, partner marks and Android are outside the archive. No licence or redistribution authorization is inferred for those excluded materials. No claim is made about any future compiled firmware binary.

This notice describes the selected source snapshot only; it is not permission or evidence for a particular linked firmware image. See the accompanying source inventory and SOURCE-LICENCE-SCOPE.json.
