# Project provenance

This record distinguishes the original academic project, subsequent development, inherited material and external resources. It describes technical authorship and publicly documented history, not a determination of legal ownership.

## Development history

| Period | Development | Evidence |
| --- | --- | --- |
| 2016–2018 | Collaborative original Spikeling development in the Baden Lab, including Maxime J. Y. Zimmermann's hardware and teaching contributions | [Original publication](https://doi.org/10.1371/journal.pbio.2006760), [Baden Lab repository](https://github.com/BadenLab/Spikeling), maintainer account |
| From 2020 | V2 began as a substantial redesign led by Zimmermann; the final implementation was completed subsequently | Maintainer account; archived revisions and subsequent Git history |
| March 2023 | Initial commit of the present repository | [57576a1](https://github.com/OpenSourceNeuro/Spikeling/commit/57576a12527dd4dd991807b96f52bdf7524cb89a) |
| April 2023 | Dedicated CERN hardware licence introduced | [6a000c8](https://github.com/OpenSourceNeuro/Spikeling/commit/6a000c8ad539a4dc46ef18a4accc6721e200a278), archived V2.4 licence |
| Subsequent development | V3 evolved from V2 under Open Source Neuro; desktop GUI, firmware and teaching resources expanded | Maintainer account, revision sources and Git history |
| November–December 2026 | Component licence texts corrected and formal documentation policy adopted | [ff5857e](https://github.com/OpenSourceNeuro/Spikeling/commit/ff5857e362a301359e93b4b85a5ca28741dda699), [67e70fe](https://github.com/OpenSourceNeuro/Spikeling/commit/67e70fead0afa33664faeed54e79b053efaad4aa) |

The original device and modern platform share the conceptual approach of an interactive Izhikevich neuron. V2 was a substantial redesign rather than a minor revision. The principal developer reports that the V2 development was initiated independently, outside assigned research duties and without institutional funding, and completed after the relevant employment contract ended. This account supports the provenance record but does not constitute a formal institutional rights determination. The extent of retained expressive source material remains subject to source-level review. The original publication does not independently validate later hardware or software features.

## Component provenance register

| Component | Origin and contribution | Rights evidence / remaining verification |
| --- | --- | --- |
| V1 hardware, firmware and teaching resources | Original Baden Lab collaborators | Archived MIT notice; verify specific inherited portions and any separate notices |
| V2 hardware and firmware | Principal developer Zimmermann | Archived CERN-OHL v1.2 PCB notice and GPL history; independent development circumstances recorded by the maintainer; applicable contractual terms and retained material remain subject to review |
| V3 hardware and firmware | OSN-led evolution of V2 | Current CERN-OHL-S-2.0 and GPL policy; inherited rights and third-party design libraries remain review items |
| Desktop GUI | Zimmermann, with software contributions by Paul Rignanese | GPL repository history; confirm applicable contribution terms and retained source notices |
| GECI previews | Rignanese; rendered from PDB structural coordinates using PyMOL | [Original rendering commit](https://github.com/OpenSourceNeuro/Spikeling/commit/361fa5e6e3c4b52273a687e6274dd12751bf822d); see [third-party register](THIRD_PARTY_NOTICES.md) |
| Teaching documentation | Zimmermann and Artemis Koumoundourou | CC BY-SA 4.0 policy; maintainer reports agreement with open distribution of original educational contributions. Retain direct confirmation of the specific licence and any third-party exclusions when available |
| Logo and acrylic artwork | Zimmermann and A. Berenger | Attribution recorded; maintainer reports a shared contribution agreement covering the artwork. Functional cover designs and branding remain subject to their applicable terms; record the specific redistribution and adaptation permissions |
| Android source | Unreleased experimental prototype | Existing source and Gradle configuration; not a supported released application |
| Historical archives | Preserved earlier versions | Original notices retained; no blanket relicensing |

## Licence continuity

The original Baden Lab MIT notice and archived CERN-OHL v1.2 text are preserved in [LICENSES/](LICENSES/) for reference and for applicable inherited material. The original copyright and permission notices must accompany retained MIT material where required. The archived CERN-OHL v1.2 text permits later versions where applicable; specific notices, modification history and source-location obligations still require review. The current licence declarations do not establish that every historical file was relicensed or that a GPLv3-only grant includes later versions.

The project's [licensing policy](LICENSING.md) and [author register](AUTHORS.md) distinguish current terms and roles. Outstanding institutional or contributor permissions must be resolved on their merits; this record does not assert an assignment, waiver or blanket ownership of earlier material.

## Audit status

Initial provenance inventory, based on commit [67e70fe](https://github.com/OpenSourceNeuro/Spikeling/tree/67e70fead0afa33664faeed54e79b053efaad4aa) and subsequent maintainer clarifications. Historical source comparison, rights confirmation and the third-party and binary-distribution audits remain open. No OSHWA certification is claimed.

## Final audit provenance checkpoint

The final-audit review distinguishes the technical origin
of material, applicable licence declarations, source
availability and evidence of authority to redistribute.

These are separate questions. This checkpoint does not
grant additional rights or assert a copyright assignment.

### Historical and contributor material

The earlier maintainer accounts and contribution records
are retained. Where direct permission, inherited source
notices or institutional rights remain uncertain, resolve
the specific question using the relevant evidence.

Do not infer ownership of all historical contributions
from repository administration, scientific authorship
or current maintenance responsibility.

No blanket relicensing of historical archives is performed.

### Hardware source provenance

The frozen audit candidate excludes newly introduced
V3.2 mechanical assets whose redistribution permissions
or mechanical accuracy were not established.

The V3.2 PCB was restored to the previously published
main-branch baseline. An obsolete machine-specific
footprint-library reference was removed.

The remaining historical imported schematic-symbol
dependency requires separate reconstruction and
qualification. Complete independent library editing
has not been established.

Exclusion from the maintained tree does not remove
earlier material from Git history and does not resolve
the rights associated with previously existing assets.

The ongoing V2.5 through-hole redesign is excluded
from the current release and certification scope.

See [Hardware known limitations](Hardware/KNOWN_LIMITATIONS.md).

### Scientific and educational resources

The current-clamp, imaging and extracellular teaching
dataset manifests identify original artificial or
independently generated numerical fixtures.

Their existing data licence proposals are CC0-1.0,
and their associated code licence proposals are
GPL-3.0-or-later. The manifests retain their pending
approval status. No new grant is asserted here.

The original teaching-resource pack has a separate
CC BY-SA 4.0 notice covering authorised original
forms and blank templates. Its scope is not extended
automatically to datasets, populated learner records,
notebook code or external material.

The original version-1 teaching archives were
verified byte-identical in the FA10 documentation audit.

The maintained GECI preview renderer uses PDB
structural-coordinate inputs and an offline PyMOL
rendering workflow. The wwPDB archive usage policy
provides CC0-1.0 terms for archived data files.

The exact rendering environment, applicable
contribution terms and redistribution scope of the
generated images remain review items.

The previously retired experimental Hay-derived
workflow must not be reintroduced without separate
scientific and rights qualification.

### Redistribution and certification status

See [REDISTRIBUTION.md](REDISTRIBUTION.md) for the
release-specific binary review requirements.

See [OSHWA_READINESS.md](OSHWA_READINESS.md) for
the separate Spikeling V3.2 certification assessment.

Neither completed binary redistribution compliance
nor OSHWA certification is asserted.
