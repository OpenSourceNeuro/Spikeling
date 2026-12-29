# Documentation style guide

This guide is the editorial and scientific contract for Spikeling documentation. It applies to the maintained website; the [Teaching Hub module contract](../teaching-hub/modules/index.md) and [validation gates](../teaching-hub/development-status.md) remain the additional requirements for curriculum resources.

## Audience and page responsibilities

Choose one primary purpose before writing. Link to complementary pages rather than repeating procedures.

| Page type | Reader's task | Required emphasis |
| --- | --- | --- |
| Quickstart | Get a working setup | Prerequisites, safe steps, observable success, recovery |
| User guide | Understand and operate a feature | Controls, units, model assumptions, workflow, limitations |
| Technical reference | Build, configure or extend the platform | Exact revision, interfaces, source references, verified specifications |
| Data analysis | Obtain and interpret a result | Input schema, timebase, processing recipe, QC, output and limitations |
| Experiment | Test a scientific question | Prediction, controls, protocol, measurements, interpretation, validation |
| Teaching module | Demonstrate learning outcomes | Existing module contract, preparation, learner evidence and assessment |

Use a single H1 in sentence case, meaningful H2/H3 headings and British English (analyse, modelling, behaviour, licence as a noun). Preserve exact GUI labels, commands, field names and source identifiers even when they use another spelling. Use **bold** for controls and `code` for literal values, paths and identifiers. Explain abbreviations at first use. Write to the reader using direct verbs, with one action per numbered step where possible. Avoid promotional claims in scientific procedures.

## Page template

Use the following scaffold for operational, analysis and technical pages, adapting sections to the audience. Do not publish unresolved placeholders as instructions.

```markdown
# Descriptive page title

One paragraph: what the reader will do and why.

## Applicability and prerequisites

Board generation/revision; firmware tag or commit; GUI version or commit;
implementation mode; required equipment, files and knowledge.
Evidence status and limitations of compatibility.

## Scientific or technical context

Define variables, units, assumptions and what is being represented.

## Procedure or reference

Numbered actions or a structured interface/specification table.
Include observable checks and recovery where relevant.

## Expected results and quality checks

State test conditions; distinguish illustrative from measured results.

## Limitations and troubleshooting

Identify failure modes, exclusions and what the result cannot establish.

## Validation record and sources

Reference revision, date, test scope, evidence location and citations.

## Related pages

Links to the next useful task or relevant reference.
```

For a short overview or glossary entry, use only relevant sections. Applicability, evidence and limitations must still be clear where factual or operational claims depend on them. For experiments, add the question and prediction, independent/dependent variables, controls, acquisition, analysis, interpretation and uncertainty. For teaching modules use the full [module development template](../teaching-hub/development-status.md#template-for-later-full-module-development), retaining stable module IDs and prerequisites.

## Version and applicability

Use `Spikeling` for the platform, `Spikeling V2` and `Spikeling V3` for generations, and `Spikeling v2.5` or `Spikeling v3.2` for board design revisions. Mark V2.5 as development only and V3.2 as a reference with a battery-circuit defect. V4 is future work until supporting designs exist. The desktop GUI is shared but feature availability is not necessarily shared. See [hardware revisions](../hardware/revisions.md).

Record hardware revision, firmware source or release, GUI source or release, operating system when relevant, and implementation mode (physical board, emulator, imaging simulation, extracellular simulation, or offline analysis). Use exact commits for unreleased behaviour. Never infer compatibility from the generation name, USB connector, or a successful build. State not tested when appropriate. A page may cover several revisions only if their differences are explicit.

## Evidence and validation

Use separate labels for implementation, release and validation. They are independent dimensions, not a single maturity scale.

| Label | Minimum supporting evidence |
| --- | --- |
| Planned | No implementation claim; link to the plan if available |
| Implemented | Identifiable source and applicable revision |
| Released | Published release containing the feature |
| Functionally tested | Recorded acceptance procedure and passing result for the stated configuration |
| Scientifically validated | Defined quantitative or empirical challenge, reference or ground truth, acceptance criteria and recorded results within a stated scope |
| Experimental | Implemented but still subject to material development or validation limits |

Keep a concise validation record: claim or test ID; reference commit/release; date; hardware and environment; inputs/settings and units; method and expected criterion; observed outcome (pass, fail, not tested); data or log location; unresolved limitations. Do not replace measured values with guesses. A successful software test does not prove model validity; the original publication does not validate later extensions. If older documentation conflicts with current source, mark the discrepancy and verify it rather than silently copying it.

For numerical results, report the tested conditions and uncertainty or tolerance when justified. Distinguish observation, inference and interpretation. Do not use a screenshot alone as evidence of numerical accuracy. Document failed or inconclusive tests when relevant.

## Scientific terminology and quantities

Describe physical Spikeling as an electronic implementation of a model neuron, not a biological preparation. Distinguish model state, physical voltage, digitised signal and biological quantity. Current clamp and voltage clamp are model-based analogues; describe commands, responses and controller behaviour according to the tested implementation. Do not assign biological conductances, receptor mechanisms or calibrated biological current units without evidence. Do not assume that every firmware revision supports the same plasticity or pharmacology features.

Use consistent symbols and define them on each page where needed:

| Symbol or quantity | Convention |
| --- | --- |
| $V_m$ | Model membrane potential, mV where the implementation reports mV |
| $I$ | Current or model drive; specify actual units and sign convention |
| $t$ | Time; identify model, acquisition or wall-clock time |
| $\Delta t$ | Integration or sample interval; state which |
| $f_s$ | Sample frequency, derived from the relevant timebase |
| $F$, $F_0$ | Fluorescence and defined baseline; state units and method |
| $\Delta F/F_0$ | Relative fluorescence change; state fraction versus percentage |
| Extracellular potential | Simulated signal in stated units, reference and geometry; not biological ground truth |

Use a space between quantity and unit (`0.1 ms`, `10 kHz`, `−65 mV`, `20 µV`); keep unit case and meaningful precision. Label axes with quantity and unit. A slider percentage is not a physical unit unless a calibration or mapping is provided. Record polarity and reference explicitly. Distinguish integration timestep, data output interval, serial arrival interval and display/decimation rate. Do not infer sample frequency from model timestep alone.

### Equations

Use inline math between single dollar signs and display equations between double dollar signs on separate lines. Define variables, domain and assumptions in adjacent prose. Use `\mathrm{}` for upright unit symbols when needed. Prefer simple LaTeX supported by MathJax. Do not place mathematical expressions in code blocks except when demonstrating the source notation.

The following is a typesetting and notation example, not a measured Spikeling result. For uniform sampling with sample interval $\Delta t_s > 0$,

$$
f_s = \frac{1}{\Delta t_s}.
$$

Here $\Delta t_s$ is the sample interval in seconds and $f_s$ is in hertz. A model integration interval is not necessarily the same as $\Delta t_s$.

For fluorescence, with a specified nonzero baseline $F_0$,

$$
\frac{\Delta F}{F_0} = \frac{F-F_0}{F_0}.
$$

This definition does not imply that the baseline is constant, that the indicator is linear, or that fluorescence uniquely identifies spike timing. Report baseline selection, noise and sampling in the corresponding analysis page.

The website uses Arithmatex and MathJax with Material instant navigation. Check these examples after a hard refresh and after navigating to this page from another page. The pinned browser library is loaded from a CDN: offline viewing may display unrendered notation. Self-hosting can be considered before distributing offline teaching material.

## Screenshots and figures

Store website figures in `docs/assets/figures/` and screenshots in `docs/assets/images/`; prefer descriptive, lower-case file names for new assets. Keep repository README illustrations separate. Use authentic screenshots, photographs and reproducible scientific figures; do not alter hardware controls or fabricate traces in an image. A conceptual illustration must be labelled as such. Retain original data and plotting scripts where feasible.

Provide meaningful alternative text and a visible caption explaining what the figure shows, model/measurement status, conditions, units and applicable version. Use readable axis labels, distinguish traces by labels or line style in addition to colour, and verify light/dark contrast and narrow layouts. Do not stretch an image. Remove personal information from screenshots and verify consent and usage rights for photographs.

## Data, analysis and reproducibility

Label every dataset as acquired from a physical Spikeling board, emulator-generated, simulated imaging, simulated extracellular, synthetic illustrative, or externally sourced biological data. Never conflate those categories. Keep raw recordings unchanged; save transformations and analysis outputs separately. Document source, date, licence or permission, model/version, parameters, random seed where controllable, acquisition and model timebases, column names, units, missing samples, and the exact processing recipe. Keep metadata and event files with their associated recording. For externally sourced models or data, verify redistribution rights before bundling.

For analysis pages, specify detection thresholds and polarity, filtering and reference order, alignment windows, baseline definitions, exclusions, aggregation and uncertainty. Preserve event provenance and explain differences between simulated ground truth and inferred events. Use reproducible code with versioned inputs; notebook rendering with execution disabled is not a computation test. The Teaching Hub requires learner artefacts, evidence and separate empirical validation before a module is labelled ready to run.

## Sources and attribution

Use primary publications and established neuroscience methods for biological claims, exact project source and recorded tests for implementation claims, and official tool documentation for third-party workflows. Cite authors, title, year and DOI or stable URL; include version/commit or edition and verified section when useful. Use the [Teaching Hub sources](../teaching-hub/sources.md) and [scope and evidence](../teaching-hub/scope-and-evidence.md) as starting points, checking whether implementation statements are still current. Never invent citations, page numbers or measurements.

Preserve file-level notices and follow the [licence reference](license.md). Original maintained documentation and teaching prose are CC BY-SA 4.0 where rights are held; record authority to license new contributions, and use `SPDX-License-Identifier: CC-BY-SA-4.0` where practical. Do not apply documentation licensing automatically to code, hardware designs, photographs, figures, datasets, archives or third-party assets. Document attribution and applicable permissions before redistribution.

## Review checklist

- [ ] Purpose, audience, applicability and prerequisites are clear.
- [ ] Technical commands, controls, units and file formats match the reference source.
- [ ] Claims have evidence labels and relevant sources; limits and untested cases are explicit.
- [ ] Data and figure provenance, permissions and conditions are recorded.
- [ ] Original documentation is covered by CC BY-SA 4.0; specific notices, attribution and exclusions are preserved. New downloadable packages include relevant licence notices and updated integrity metadata.
- [ ] Internal links, anchors, equations, images and code examples work.
- [ ] Strict build passes, and the rendered page is checked in light/dark and narrow layouts.
- [ ] Experimental and teaching material passes its additional validation gates before being labelled ready to run.
- [ ] Existing public paths, module identifiers and unrelated local changes are preserved.
