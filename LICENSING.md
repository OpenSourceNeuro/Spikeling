# Spikeling licensing policy

Spikeling is a multi-licence project. Open Source Neuro adopts **Creative Commons Attribution-ShareAlike 4.0 International (CC BY-SA 4.0)** for the original maintained documentation and educational material it is entitled to license. This policy applies to existing covered first-party material and future contributions; it does not transfer copyright, withdraw previously granted rights, or override third-party or more specific notices.

## Licence scope

| Material | Licence or treatment |
| --- | --- |
| Original project hardware design sources and associated design material | [CERN-OHL-S-2.0](LICENSES/CERN-OHL-S-2.0.txt), subject to design-specific notices |
| Original project firmware and software, including project source code reproduced in documentation | [GPL-3.0-or-later](LICENSES/GPL-3.0-or-later.txt), subject to source-specific notices |
| Original maintained documentation prose, instructions, tutorials, experiment protocols, teaching modules, worksheets and unfilled teaching forms | [CC BY-SA 4.0](LICENSES/CC-BY-SA-4.0.txt), to the extent the project has the necessary rights |
| Original documentation figures, photographs, illustrations and graphical assets | CC BY-SA 4.0 only when explicitly identified as covered and cleared for redistribution; otherwise consult the asset notice |
| Datasets, recordings, scientific model resources, executable notebook cells, bundled libraries, dependencies and generated binary assets | Separate applicable notices; not licensed by the documentation policy |
| Historical archives, external material and material with uncertain ownership or permissions | Preserve existing terms; no new licence is granted for material the project is not entitled to license |
| Project names, logos and trademarks; certification marks | Not granted by this policy; applicable rights and mark-use rules remain in force |

## Where the documentation policy applies

The default for original, rights-cleared documentation prose is CC BY-SA 4.0 in the maintained Markdown pages under `Documentation/docs/` (excluding packaged datasets, notebooks and third-party assets under `assets/`), `Documentation/README.md`, the root README, the maintained Hardware, Firmware and Software READMEs and first-party contributor/editorial guides. More specific notices prevail: for example, the PCB manufacturing README retains its existing CERN-OHL-S-2.0 notice. Firmware/software code, examples copied from code, KiCad sources and mechanical design files retain their applicable component licences.

The original draft teaching forms and blank CSV log templates in the [v1 teaching-resource pack](Documentation/docs/teaching-hub/teaching-resources.md#reusable-teaching-resources) are expressly covered to the extent the project holds the necessary rights. This adoption concerns reuse permissions only; it is not scientific validation or approval for classroom deployment. The original checksum-pinned archive and its masters remain unchanged. The separate [pack licence notice](Documentation/docs/assets/downloads/teaching-resources/LICENSE-v1.md) records the current terms.

The general legacy GPL text at `LICENSE.txt` is not a blanket licence for all repository contents. Consult the specific licence texts in `LICENSES/`. `Documentation/Archives/` and third-party notices remain unchanged. If a file combines differently licensed content, identify the relevant portions and preserve their respective notices. Where authority to license historical or external material is uncertain, do not assume CC BY-SA permission; seek clarification or replace/remove the affected material.

## Reusing documentation

You may share and adapt covered documentation, including commercially, subject to the [CC BY-SA 4.0 legal terms](https://creativecommons.org/licenses/by-sa/4.0/legalcode.en). Give appropriate credit, link to the licence, indicate changes and distribute adaptations under CC BY-SA 4.0 or a compatible licence as permitted by the legal code. Retain applicable copyright, attribution, source and disclaimer notices. Do not imply endorsement or impose additional restrictions inconsistent with the licence.

Suggested attribution (adjust to reflect actual authors and notices):

> Spikeling documentation, Open Source Neuro and credited contributors, [source](https://github.com/OpenSourceNeuro/Spikeling), licensed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Adapted: [describe changes, if any].

Cite the original scientific publication where relevant: Baden et al. (2018), PLOS Biology, DOI [10.1371/journal.pbio.2006760](https://doi.org/10.1371/journal.pbio.2006760). Scientific citation does not replace licence attribution or confer permission to reproduce external material.

## Contributions and publication

Contributors should submit original documentation under CC BY-SA 4.0 unless a different applicable licence is explicitly agreed and recorded. By submitting a documentation contribution, contributors should confirm that they have authority to license it on those terms and disclose external content, attribution, modifications and any different licence. No copyright assignment is required. Existing contributors' rights and prior grants are preserved.

Before publishing or packaging resources, record the creator, source URL or revision, applicable licence, copyright notice, permissions and exclusions. Mark new first-party documentation with `SPDX-License-Identifier: CC-BY-SA-4.0` where practical. For downloadable resources, include the appropriate licence notice in new archives and verify any associated manifests and checksums; do not silently change released archives. Maintain separate licence declarations for software, hardware, data and documentation.

For questions or unclear rights, contact the maintainers through [GitHub](https://github.com/OpenSourceNeuro/Spikeling). See the [published documentation licence reference](Documentation/docs/community/license.md) for user-facing guidance.

## Historical and third-party evidence

See [authors and contributors](AUTHORS.md), [project provenance](PROVENANCE.md) and the [preliminary third-party register](THIRD_PARTY_NOTICES.md). The original Baden Lab [MIT notice](LICENSES/MIT.txt) and the archived [CERN-OHL v1.2 text](LICENSES/CERN-OHL-1.2.txt) are preserved for applicable inherited material; they do not replace the current component-specific licences. Respect all existing notices and unresolved rights. The register is not yet a complete binary redistribution notice.
