# Spikeling V3.2 PCB source — copyright, licence and attribution

This document identifies the scope of rights within the V3.2 PCB source-only archive. It does not create rights in material belonging to other authors.

## Original Spikeling / OSN material

Original OSN hardware design and independent functional symbols/footprints:

SPDX-License-Identifier: CERN-OHL-S-2.0

Copyright (c) 2026 OpenSourceNeuro contributors.

Source Location: https://github.com/OpenSourceNeuro/Spikeling

Applicable text: [CERN-OHL-S-2.0](LICENSES/CERN-OHL-S-2.0.txt).

The original design and 45 recovered OSN footprint variants (25 historical families), 13 independently authored footprint definitions and 25 independent symbol families are included under the original scoped OSN hardware grant. The 25 independently authored symbol definitions include seven graphical presentation revisions on 28 December 2026. Other source-specific changes at this date are described in [README.md](README.md) and [SOURCE-PROVENANCE.json](SOURCE-PROVENANCE.json). The original licence and source-location notice are preserved.

Maxime J. Y. Zimmermann is the lead developer and maintainer of V2 and V3 hardware. The original project grew from the collaborative work of the Baden Lab at the University of Sussex; Tom Baden, Ben James, Maxime J. Y. Zimmermann, Phillip Bartel, Dorieke Grijseels, Thomas Euler, Leon Lagnado and Miguel Maravall are authors of the original [scientific publication](https://doi.org/10.1371/journal.pbio.2006760). Earlier contributions and the original source history are distinct from later OSN development. See the [original Baden Lab repository](https://github.com/BadenLab/Spikeling) and OSN's project authorship records. The [historical Baden Lab MIT notice](LICENSES/Baden-Lab-MIT-historical.txt) is retained for historical attribution, not an assertion that the later original CERN-OHL hardware design, the KiCad libraries or the KiBuzzard output are MIT-licensed.

## KiCad library material

Copyright and attribution: KiCad library contributors. Upstream projects: [KiCad Symbols](https://gitlab.com/kicad/libraries/kicad-symbols), [KiCad Footprints](https://gitlab.com/kicad/libraries/kicad-footprints).

- Six symbol library files with 28 retained or adapted definitions and four stock/modified footprint definitions are included as separate library sources. These selected libraries remain under [CC BY-SA 4.0](LICENSES/CC-BY-SA-4.0.txt) with the upstream [KiCad libraries licence and exception](LICENSES/KiCad-Libraries-LICENSE.md).
- Changes include selection of source definitions, local aliases and, where necessary, transformations and length/anchor adaptation of stock symbol bodies, independent terminal re-expression, and local property/footprint setting adaptations. The exact upstream library names, observed source digests and lineages for each retained item are in [SOURCE-PROVENANCE.json](SOURCE-PROVENANCE.json). The exact installed symbol library Git commit was not established; source file and selected definition hashes preserve the observed input identities. Stock footprint Git blob identities are recorded separately. No historical upstream version is inferred from KiCad CLI version.
- The [official licence and exception](https://www.kicad.org/libraries/license/) applies to use of the library in electronic designs. Distribution of standalone library selections and derivatives remains subject to upstream CC BY-SA conditions, including attribution and modification notices. The source archive therefore includes both the full CC BY-SA licence and the upstream library licence document recovered from both official GitHub mirrors (identical blob).
- Embedded instances of this separately scoped material do not change the original OSN hardware licence into a blanket CC grant. Conversely, CERN-OHL does not purport to relicense the separate KiCad library source files.

## Original artwork and trademarks

The single exact composite back-silkscreen footprint contains the original OSN/Agathe Berenger artwork, including Spiky, OSN wordmark and ant/gear mark. Agathe Berenger's artistic contribution together with Maxime J. Y. Zimmermann is acknowledged. The original copyrightable graphical expression within OSN's declared authority is available under [CC BY-SA 4.0](LICENSES/CC-BY-SA-4.0.txt). This does not grant general permission to use OSN marks as endorsement, branding or affiliation. No other party's logo or font is relicensed.

## Generated board labels

The 13 editable text-label footprint outputs were generated using [KiBuzzard](https://github.com/gregdavill/KiBuzzard), credited to its contributors, and the Ubuntu Mono Bold font (Ubuntu font family, copyright owners credited by Canonical; [Ubuntu Font Licence](https://canonical.com/legal/font-licence)). The generator's software terms and the font terms are distinct. These are native board label outputs with embedded text/label parameters, not bundled generator or font software. The Ubuntu font terms distinguish documents/output from font software; any font software extracted from output remains subject to its own terms. Exact historical plugin and font build are not established. Regeneration may differ from the retained native geometry. The original parameters and retained labels are recorded in [SOURCE-PROVENANCE.json](SOURCE-PROVENANCE.json). No general licence is asserted over a font or plugin.

## External component information

Historical component names, sourcing references, terminal numbers and dimensions remain for traceability. Datasheet references are hyperlinks, not a licence to redistribute vendor documents. Unresolved old imported CAD graphics, archived vendor libraries and third-party 3D model bodies are not included. Functional dimensions and terminal facts are not a claim to rights in vendor artwork.

## Detailed scope

[FILE-RIGHTS.json](FILE-RIGHTS.json) lists the project files, original-expression rights scope and final SHA-256 values. [SOURCE-PROVENANCE.json](SOURCE-PROVENANCE.json) identifies the external libraries, retained output parameters, source revision and modifications. [SHA256SUMS.json](SHA256SUMS.json) covers the exact package files other than the manifest itself.

For source access and source requests: https://github.com/OpenSourceNeuro/Spikeling/issues or https://www.opensourceneuro.com/index.php/spikeling/ .
