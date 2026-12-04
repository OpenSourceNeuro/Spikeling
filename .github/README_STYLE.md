# Spikeling README conventions

Maintainer reference for the repository landing page and the Software, Hardware, Firmware and Documentation READMEs. Adopt these conventions during each component rewrite; they do not supersede scientific evidence or component-specific licences.

## Page responsibilities

| Page | Primary audience and responsibility |
| --- | --- |
| Root | Discover Spikeling, choose a workflow, understand scientific scope and cite the project |
| Software | Install, run, develop, test and package the application |
| Hardware | Identify, manufacture, assemble and verify a specific board revision |
| Firmware | Build, flash, configure, understand and validate board-specific firmware |
| Documentation | Find teaching/reference resources, build MkDocs locally and contribute content |

Use READMEs for orientation and short, verified operational instructions. Link to MkDocs for detailed procedures and scientific reference material. Do not send readers to placeholder pages as their only route to a required procedure. Avoid copying long procedures across pages.

## Shared page layout

1. Spiky logo (existing `Documentation/Images/README/spikeling-logo.png`, width approximately 160–180 px, natural aspect ratio, meaningful alt text), aligned to the left beside the title rather than centred above it. Use a left-aligned HTML image and centred title/subtitle with a clearing break; avoid a table around the header so GitHub does not add cell borders.
2. One H1, short purpose statement, small set of relevant badges. On the root page, use one shared GUI release badge and a three-column board-generation table (V2, V3, V4), with generation names and identification text in the first row, and both hardware and firmware badges side by side in each cell of the second row. Link only to existing targets; reserve unlinked neutral badges for future generations. Place the existing GUI demonstration GIF below the badge table and identify it as historical.
3. Navigation in this order: Home · Software · Hardware · Firmware · Documentation; mark the current page in bold.
4. A concise quick-start or resource table, then component-specific content.
5. Related documentation, contribution information and applicable licences.

Use Markdown headings and tables by default. Restrict HTML to GitHub-compatible alignment, image sizing or simple tables; avoid inline CSS, forced image height, scripts, excessive horizontal rules or decorative breaks. Use relative internal links from each README, URL-encode spaces, and use exact path case. External links are appropriate for releases, the published site and primary references. Do not hardcode `main` in links to branch-local source.

## Visual conventions

| Token | Hex |
| --- | --- |
| OSN Core | `#073642` |
| Deep | `#002B36` |
| Primary accent | `#B58900` |
| Warm accent | `#CB4B16` |
| Light surface | `#FDF6E3` |
| Neutral | `#93A1A1` |

Use the palette for source-controlled diagrams and assets, not to override GitHub's native text or background. Store README-specific graphical assets in `Documentation/Images/README/`; reuse existing images when appropriate. Keep all README illustrations, including the shared logo, outreach photographs and mechanical artwork previews, in this directory. Preserve original assets used by other workflows or fabrication sources; README copies do not replace them. Integrate authentic assets incrementally as each README is rewritten. Do not introduce speculative screenshot or photograph paths. Use self-contained SVG diagrams or PNG/JPEG photos, descriptive alt text and concise captions. Avoid claims that an image is current unless its board or GUI version has been verified. Label conceptual diagrams and simulated traces; never present them as measured data. Confirm light/dark legibility and narrow-screen behaviour in GitHub.

## Terminology and versioning

Use British English (analyse, visualise, modelling, behaviour, licence as noun). Use `Spikeling` for the shared platform, `Spikeling V2`, `Spikeling V3` and `Spikeling V4` for board generations, `Spikeling v3.2` (or the appropriate equivalent) for a PCB revision, and `Spikeling Desktop GUI` for the shared application. Distinguish:

- platform generation;
- hardware revision and firmware target;
- firmware release or source commit;
- GUI release tag versus `spikeling_gui/version.py` in the checked-out source;
- published documentation versus branch-local source.

Use dynamic stable-release badges or release links rather than hardcoded badge versions. Verify that any stated version still matches the source at the time of editing. Do not derive firmware numbering from hardware or GUI versions. State compatibility only when supported by an explicit matrix or tests.

## Feature maturity and scientific claims

| Term | Required evidence |
| --- | --- |
| Released | Published release that includes the feature |
| Implemented | Identifiable code in the reference source |
| Functionally tested | Defined acceptance checks passed in a specified environment |
| Scientifically validated | Appropriate numerical or empirical challenge passed within a stated scope |
| Experimental | Implemented but with substantial outstanding development or validation |
| Planned | Not yet implemented |

These labels are not a single linear maturity scale. A feature can be released yet have limited scientific validation. Do not infer validation from code, tests existing in the repository, or the original Spikeling paper. Avoid advertising planned teaching material as ready to run. Distinguish simulated electrophysiology, fluorescence and extracellular measurements from biological data. Record quantities and units, model timestep versus wall-clock/acquisition timing, assumptions and model boundaries. Use DOI links to relevant primary papers and link to model-specific references where available.

## Licensing and attribution

Use component-specific SPDX identifiers: `GPL-3.0-or-later` for project software and firmware, `CERN-OHL-S-2.0` for project hardware, subject to file-level notices and third-party terms. Use `CC-BY-SA-4.0` for original rights-cleared maintained documentation prose and teaching material; follow [LICENSING.md](../LICENSING.md) for exclusions, attribution and file-specific notices. Do not infer a licence for other assets without evidence. Preserve previous attribution and identify the original publication separately from subsequent contributions.

Link to the complete local licence at `LICENSES/CERN-OHL-S-2.0.txt` and, for PCB sources, `Hardware/PCB/LICENSE`. The separately preserved CERN user guide is explanatory, not the licence. Retain file-level notices, source-location information and third-party terms; do not silently alter licence terms.

## Review checklist

- [ ] Claims and paths match the checked-out source; release claims match release evidence.
- [ ] Targeted audience can find the next useful action without reading the entire page.
- [ ] Relative links and assets resolve; external links and anchor targets have been checked.
- [ ] Images have meaningful alt text, natural proportions and accurate captions.
- [ ] Versioning, scientific scope, feature maturity and licensing are explicit.
- [ ] Documented commands are checked in the relevant environments, or limitations are stated.
- [ ] GitHub rendering is checked in light and dark modes and at narrow widths.
- [ ] Changes remain within the agreed phase; unrelated working-tree changes are preserved.
