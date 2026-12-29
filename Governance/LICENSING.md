# Spikeling licensing policy

Spikeling is a multi-licence project. Open Source Neuro adopts **Creative Commons Attribution-ShareAlike 4.0 International (CC BY-SA 4.0)** for the original maintained documentation and educational material it is entitled to license. This policy applies to existing covered first-party material and future contributions; it does not transfer copyright, withdraw previously granted rights, or override third-party or more specific notices.

## Distribution-specific licence scope — 2026-12-28

The existing licence policy applies only to material within the stated rights and file-specific scope. The versioned [firmware](https://github.com/OpenSourceNeuro/Spikeling-Distribution/releases/tag/firmware-source-20261226-9c85a7e6), [education](https://github.com/OpenSourceNeuro/Spikeling-Distribution/releases/tag/education-downloads-v1-20261227-9c85a7e6) and [PCB source](https://github.com/OpenSourceNeuro/Spikeling-Distribution/releases/tag/pcb-v3.2-source-r1) packets each supply the applicable terms and notices. Original maintained code, original rights-cleared documentation and illustration expression, designated numerical data, molecular coordinate sources and covered hardware design retain their distinct scoped terms; inherited and third-party terms take precedence where applicable. These releases grant no additional rights over historic assets, embedded components, scientific data, external marks or proprietary tools. Editable source access alone is not a claim that corresponding source for a particular object-code release has been supplied.

## Licence scope

| Material | Licence or treatment |
| --- | --- |
| Original project hardware design sources and associated design material | [CERN-OHL-S-2.0](../LICENSES/CERN-OHL-S-2.0.txt), subject to design-specific notices |
| Original project firmware and software, including project source code reproduced in documentation | [GPL-3.0-or-later](../LICENSES/GPL-3.0-or-later.txt), subject to source-specific notices |
| Original maintained documentation prose, instructions, tutorials, experiment protocols, teaching modules, worksheets and unfilled teaching forms | [CC BY-SA 4.0](../LICENSES/CC-BY-SA-4.0.txt), to the extent the project has the necessary rights |
| Original documentation figures, photographs, illustrations and graphical assets | CC BY-SA 4.0 only when explicitly identified as covered and cleared for redistribution; otherwise consult the asset notice |
| Original artificial numerical data in the three named v1 teaching-data fixtures | [CC-BY-4.0](../LICENSES/CC-BY-4.0.txt), limited to the exact covered material in the [v1 fixture notice](../Documentation/docs/assets/downloads/example-data/LICENSE-v1.md) and actual licensing authority |
| Specifically identified original analytic test arrays, GUI tutorial data, and V2.4 stimulus/physical recording CSVs | [CC-BY-4.0](../LICENSES/CC-BY-4.0.txt), within the [additional asset notice](../Documentation/docs/assets/downloads/example-data/LICENSE-additional-assets.md) and actual licensing authority |
| Three identified v1 teaching notebooks | Original executable cells GPL-3.0-or-later and original explanatory Markdown cells CC BY-SA 4.0; see the [cell-level scope](../Documentation/docs/assets/downloads/example-data/rights-additional-assets.json) |
| Other datasets, recordings, scientific model resources, executable notebook cells, bundled libraries, dependencies and generated binary assets | Separate applicable notices; not licensed by the documentation policy |
| Historical archives, external material and material with uncertain ownership or permissions | Preserve existing terms; no new licence is granted for material the project is not entitled to license |
| Project names, logos and trademarks; certification marks | Not granted by this policy; applicable rights and mark-use rules remain in force |

## Where the documentation policy applies

The default for original, rights-cleared documentation prose is CC BY-SA 4.0 in the maintained Markdown pages under `Documentation/docs/` (excluding packaged datasets, notebooks and third-party assets under `assets/`), `Documentation/README.md`, the root README, the maintained Hardware, Firmware and Software READMEs and first-party contributor/editorial guides. More specific notices prevail: for example, the PCB manufacturing README retains its existing CERN-OHL-S-2.0 notice. Firmware/software code, examples copied from code, KiCad sources and mechanical design files retain their applicable component licences.

The original draft teaching forms and blank CSV log templates in the [v1 teaching-resource pack](../Documentation/docs/teaching-hub/teaching-resources.md#reusable-teaching-resources) are expressly covered to the extent the project holds the necessary rights. This adoption concerns reuse permissions only; it is not scientific validation or approval for classroom deployment. The original checksum-pinned archive and its masters remain unchanged. The separate [pack licence notice](../Documentation/docs/assets/downloads/teaching-resources/LICENSE-v1.md) records the current terms.

The general legacy GPL text at [LICENSE.txt](../LICENSE.txt) is not a blanket licence for all repository contents. Consult the specific licence texts in [LICENSES/](../LICENSES/). Historical archive licence scopes and third-party notices remain unchanged; see the [historical guide](../Archives/) for the original paths. The V2.4 recording and ten stimulus files keep the exact [manifest paths](../Documentation/docs/assets/downloads/example-data/rights-additional-assets.json), attribution and scopes. Other historical data require their own evidence.

## Reusing documentation

You may share and adapt covered documentation, including commercially, subject to the [CC BY-SA 4.0 legal terms](https://creativecommons.org/licenses/by-sa/4.0/legalcode.en). Give appropriate credit, link to the licence, indicate changes and distribute adaptations under CC BY-SA 4.0 or a compatible licence as permitted by the legal code. Retain applicable copyright, attribution, source and disclaimer notices. Do not imply endorsement or impose additional restrictions inconsistent with the licence.

Suggested attribution (adjust to reflect actual authors and notices):

> Spikeling documentation, Open Source Neuro and credited contributors, [source](https://github.com/OpenSourceNeuro/Spikeling), licensed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Adapted: [describe changes, if any].

Cite the original scientific publication where relevant: Baden et al. (2018), PLOS Biology, DOI [10.1371/journal.pbio.2006760](https://doi.org/10.1371/journal.pbio.2006760). Scientific citation does not replace licence attribution or confer permission to reproduce external material.

## Inherited material

Check the [firmware scope](../Firmware/Source-Release-Notices/SOURCE-LICENCE-SCOPE.json), [PCB rights register](../Hardware/Spikeling_V3/PCB/V3.2/Source-Release-Notices/FILE-RIGHTS.json) and [historical notices](../Archives/). Packet paths describe their respective distributions. The archived V1 MIT notice, V2.4 CERN-OHL v1.2 terms, individual library headers and scoped data credits travel with the material they cover. See [third-party notices](THIRD_PARTY_NOTICES.md) and [source delivery](REDISTRIBUTION.md).

[REUSE annotations](../REUSE.toml) list exact paths only. File headers, portion-specific notices and the original rights manifests govern the identified material. Third-party dependencies and molecular illustrations require their own attribution and terms.

## Contributions and publication

When contributing documentation, identify the author, source revision, modifications, intended licence and any excluded third-party material. The project requests CC BY-SA 4.0 for original documentation within the contributor’s authority unless a different scope is agreed and recorded. Preserve existing file notices and identify separately licensed excerpts. A citation, an upload or permission to display a work does not establish a general right to relicense it.

## Artwork and photographs

The maintainer reports permission from Agathe Berenger for redistribution and adaptation of her contribution to the joint cover artwork. Credit both Berenger and Maxime J. Y. Zimmermann. The project applies CC BY-SA 4.0 to authorised original decorative expression and standalone educational graphics within its rights. The functional PCB and cover design follow their applicable hardware notices. Imported geometry, embedded typefaces and production masters require their own source and permission records.

The [fourteen history photographs](AUTHORS.md#historical-photographs-and-educational-illustrations) have individual credits. The maintainer also reports Artemis Koumoundourou’s consent for her photographic contributions. Confirm the specific photographer for additional images before assigning credit. Preserve the separate terms for the paper figure. Permissions for partner marks apply only to the agreed uses. Rights in depicted people, marks and other underlying works remain separate.

## Indicator illustrations

Open Source Neuro approved CC BY-SA 4.0 for the original graphical expression it controls in the identified set of 144 regenerated GECI illustrations. The maintainer reports that Paul Rignanese confirmed the project’s relevant authority over his original contribution and reported no known additional third-party obligations within that scope. His reported consent covers original code under GPL-3.0-or-later and original graphics under CC BY-SA 4.0 to the extent of his rights.

The 144 regenerated illustrations remain outside the published desktop source. For historical renderings, check the notice accompanying the specific image. Retain the [four structure and paper credits](THIRD_PARTY_NOTICES.md#indicator-structures), the coordinate-data policy, the original rendering attribution and the terms of the tools and authoring code separately.

## Historical and third-party evidence

Check the [licence history](PROVENANCE.md#licence-continuity), applicable source headers and [component notices](THIRD_PARTY_NOTICES.md). An annotation describes the identified file or portion. It does not extend to an adjacent file, a changed version or a linked dependency. For release-specific evidence and recipient support see [source delivery](REDISTRIBUTION.md).
