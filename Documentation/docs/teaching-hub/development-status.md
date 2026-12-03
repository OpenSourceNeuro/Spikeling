# Development status and validation gates

The curriculum redevelopment provides 80 module specifications across 14 families, with proposed teaching activities, course pathways and reusable pilot resources. This page separates documentation maturity from the empirical checks that must precede classroom release. A catalogue entry is not evidence that every supporting resource or assessment key exists or has been validated.

## Curriculum development after the experimental protocols

The 80-module catalogue remains the curriculum specification, with stable IDs, prerequisites and scientific boundaries. The [practical coverage map](teaching-resources.md#practical-coverage-map) identifies relevant experimental activities and the [experimental acceptance register](experimental-acceptance.md) records the empirical work still required. A linked protocol is evidence of resource coverage, not evidence that the whole module is complete.

### Resource maturity and evidence

Track each resource separately (module specification, student worksheet, instructor guide, dataset, analysis notebook and assessment key). A module may have resources at different stages; do not infer module readiness from its most mature resource.

| State | Required evidence | Permitted claim |
| --- | --- | --- |
| Specified | Stable module ID, intended audience, prerequisites, outcomes and explicit boundary | Curriculum entry exists |
| Drafted | Actual resource, complete instructions or runnable analysis scaffold, identifiable inputs and outputs | Draft available for review |
| Source-reviewed | Configuration, variables, units, implementation assumptions, predictions and limits checked against versioned sources; remaining uncertainties recorded | Source-reviewed pilot resource |
| Pilot-tested | Named backend/version, protocol and raw evidence, actual coverage, exclusions, deviations and results recorded | Pilot tested under the documented conditions |
| Instructor-validated | Instructor run with intended audience or representative teaching conditions, feasible logistics, evidence-based assessment and recorded revisions | Validated for the stated teaching context |

Use **not applicable** with a reason when a resource type is unnecessary, and **not available** when it has not been produced. Record a failed check as a failure, not as a lower numerical score or a successful pilot. A source change affecting assumptions or controls requires review of the affected evidence before a previous validation claim is reused. Keep emulator, physical-board and offline analysis evidence distinguishable.

The D7 protocols and four pilot worksheets are source-reviewed resources with local acceptance still pending where stated. Neither analytical predictions, synthetic reference cases nor a successful documentation build establish physical-board or classroom validation.

### Module development workflow

1. Preserve the catalogue ID, teaching intent and prerequisite relationships. Check the existing practical coverage before drafting a new activity.
2. Replace generic outcomes with three to five observable learning outcomes. For each, specify the student artefact or observation, the measurement rule or reasoning criterion and the scientific limitation.
3. Link the authoritative operational instructions and experimental protocol rather than duplicating settings. Separate model predictions from acquired results and distinguish model time from wall-clock time.
4. Identify instructor preparation, accessible alternatives, required equipment and the fallback if an input or backend is unavailable. Do not promise an unproduced fallback dataset.
5. Define evidence requirements, formative questions and misconception checks. Keep instructor keys separate from student worksheets where a key is developed.
6. Review against the current source, build the documentation, and record the resource maturity. Run the required local pilots before promoting a resource to a tested or validated state.

For time-dependent activities, apply the EPH-04 timing-validation gateway and retain actual version, backend, configuration and timing evidence. Do not treat different board generations, firmware, emulator and historical datasets as interchangeable. Use the [experimental protocol standard](../experiments/index.md#experimental-protocol-standard) for scientific evidence and the module template below for teaching design.

### D8 documentation acceptance

| Check | Evidence required |
| --- | --- |
| D8-01 — Curriculum identity | Existing module IDs, anchors, family structure and prerequisite links retained |
| D8-02 — Observable outcomes | Learner actions, assessment artefacts and explicit interpretive boundaries |
| D8-03 — Resource coverage | Existing resources linked accurately; missing and partial resources labelled |
| D8-04 — Scientific provenance | Version-specific claims, model units, timing and analytical versus acquired evidence distinguished |
| D8-05 — Instructor usability | Logistics, preparation, differentiation and evidence-based assessment specified as applicable |
| D8-06 — Documentation integrity | Links and navigation reviewed; strict MkDocs build and scoped Git diff pass |

These checks concern documentation completeness, not experimental or classroom release. The empirical gates and development waves below remain in force.

### D8 consolidation and handoff

The D8A–D8K.5 documentation work has produced the following deliverables. Review the [teaching resources](teaching-resources.md) and [experimental acceptance register](experimental-acceptance.md) for precise coverage and outstanding execution requirements.

| Development scope | Deliverables | Evidence and remaining work |
| --- | --- | --- |
| D8A–H — Framework and modules | 80 stable module IDs in 14 families, proposed activity budgets, operational outcomes and scientific boundaries | Source-reviewed specifications; applicable acquisition and classroom pilots remain open |
| D8I — Course and instructor resources | 13 course pathways, classroom preparation, troubleshooting and seven-criterion assessment rubric | Nominal budgets and dependency review; assess actual logistics, accessibility, learner evidence and scoring with instructors |
| D8J — Dataset and analysis resources | Three artificial v1 fixture packages, three Jupyter notebooks, ten editable teaching resources and five downloadable archives | Independent numerical and packaging checks; native extracellular integration, full manifest completeness, rights approval and independent reference acquisitions remain open |
| D8K.1–3 — Consistency review | Reconciled capability descriptions, catalogue and family specifications, module prerequisites, teaching resources and course budgets | Reconstructed documentation reviewed; local checkout and empirical delivery not certified |
| D8K.4–5 — Publication and handoff | Source navigation review, rendered-site audit tool, evidence register and LF recovery utilities | Strict build reported to have reached the audit; archive/source mismatch reported, repair supplied, final successful local audit not yet recorded |

| Check | Consolidation disposition | Evidence still needed |
| --- | --- | --- |
| D8-01 | PASS — reconstructed documentation | Reconfirm 80 stable IDs/anchors and required links in the installed site |
| D8-02 | PASS — specification review | Learner artefacts, assessment and observed achievement for intended audiences |
| D8-03 | PASS — resource indexing with explicitly recorded gaps | Reference acquisition backlog, full extracellular manifest contract, rights decisions and applicable resource acceptance |
| D8-04 | PASS — source and numerical-reference review within stated scope | Verify effective backend configuration, delivery, timebase and event provenance in each empirical pilot |
| D8-05 | PASS — instructor planning resources drafted and reviewed | Rehearsal, accessibility, time budget, learner assessment and instructor sign-off |
| D8-06 | OPEN — final local verification | Fresh strict MkDocs build, rendered-site audit with zero errors and scoped Git diff review |

The first five dispositions are documentation-review findings, not promotion to pilot-tested or instructor-validated maturity. Complete D8-06 on the actual working tree before calling the D8 documentation consolidation accepted. Retain the full local output and revision, including failures and repairs. A documentation commit may distribute clearly labelled draft resources without declaring empirical acceptance. Release to a particular class still requires the applicable P1–P7 gates and rights approval.

### Priorities after documentation consolidation

1. Commission the intended V3, V2/V2.5 or emulator station separately using [Prepare a class](classroom-setup.md), [EPH-04](modules/electrophysiology.md#eph-04) and the P1 timing/ownership gate. Do not extrapolate between firmware generations.
2. Pilot the introductory CC and threshold route, then signed synaptic and sensory activities using the actual effective inputs. Preserve raw recordings and distinguish missingness from valid silence.
3. Run the native extracellular builder with the compatible source checkout; retain its validation record. Review actual imaging and extracellular exports with the standalone analysis tools and reconcile the extracellular package manifest in a subsequent version.
4. Extend to passive/active VC, STP, probabilistic release, networks, imaging and extracellular analysis only after their applicable gates. Prioritise the missing acquired reference datasets, not further artificial examples presented as acquisitions.
5. Approve redistribution terms for the teaching resources, complete any missing instructor keys and pilot the selected courses. Use [Assessment and learner evidence](assessment-rubrics.md), retain deviations, and promote only the specific resources supported by that evidence.

## Initial development shortlist

Retained as the original prioritisation of development and pilot work, not a new list of undeveloped modules. All 20 entries now have D8 specifications. Use the current module prerequisites and [course pathways](course-module-outlines.md) for delivery order.

| **Order** | **Module** | **Why it should be developed early**                                                    |
|-----------|------------|-----------------------------------------------------------------------------------------|
| 1         | FND-01     | Immediate accessibility; establishes physical engagement and common vocabulary.         |
| 2         | FND-02     | Prevents category errors across every later module.                                     |
| 3         | FND-04     | Creates the variable/unit discipline required for acquisition and notebooks.            |
| 4         | EPH-04     | Mandatory gateway for trustworthy temporal analysis.                                    |
| 5         | EPH-01     | Core experimental logic of command versus response.                                     |
| 6         | NPH-02     | Simple, visible and scientifically central polarity experiment.                         |
| 7         | NPH-03     | Introduces protocol-dependent threshold, measurement and uncertainty.                   |
| 8         | MET-01     | Turns exploration into scientific questioning early.                                    |
| 9         | MET-02     | Makes later feature extraction reproducible.                                            |
| 10        | MET-03     | Provides the protocol-design backbone for the library.                                  |
| 11        | DAT-01     | Standardises import, metadata and timebase before analysis.                             |
| 12        | DAT-02     | Establishes QC before automated measurements.                                           |
| 13        | DAT-03     | Reusable event-detection foundation for most quantitative strands.                      |
| 14        | DAT-04     | Introduces core spike-train summaries after timing validation.                          |
| 15        | STA-01     | Prevents pseudoreplication and makes variability visible.                               |
| 16        | STA-02     | Adds uncertainty and supports threshold, sensory and fitting modules.                   |
| 17        | SYN-01     | Uses a distinctive Spikeling capability and leads naturally to networks.                |
| 18        | SYN-02     | Directly demonstrates functional excitation/inhibition with explicit biological limits. |
| 19        | SEN-01     | Adds sensory input, outreach value and cross-domain flexibility.                        |
| 20        | CMP-01     | Connects hardware behaviour to the defining model equations.                            |

### Recommended development order and validation gates

> 1\. Wave A — common foundations: FND-01, FND-02, FND-04, MET-01 and MET-02.
>
> 2\. Gate 1 — platform timing/QC: empirically validate EPH-04 and define the metadata standard before finalising any timing-dependent values.
>
> 3\. Wave B — core experiments: EPH-01, NPH-02, NPH-03, SYN-01, SYN-02 and SEN-01.
>
> 4\. Wave C — analysis spine: DAT-01, DAT-02, DAT-03, DAT-04, STA-01 and STA-02.
>
> 5\. Wave D — computation and integration: CMP-01 plus the first network, imaging and extracellular bridge modules once their active parameters and timing are validated.
>
> 6\. Gate 2 — cross-board and simulation validation: measure network delays, confirm imaging preset application, and establish timestamped extracellular reference datasets before advanced modules are released.

### Three initial course bundles from the shortlist

Historical sketches retained for context. They are not dependency-complete timetables. The 13 revised [course pathways](course-module-outlines.md) supersede these sketches for teaching delivery; budget missing entry competencies and required pilots separately.

| **Bundle**                             | **Modules**                                                            | **Purpose**                                                                                            |
|----------------------------------------|------------------------------------------------------------------------|--------------------------------------------------------------------------------------------------------|
| A. First neurophysiology practical     | FND-01 → FND-04 → EPH-01 → NPH-02 → NPH-03 → DAT-02                    | A three- to four-hour first practical centred on manipulation, current clamp, threshold and QC.        |
| B. Experimental data pathway           | FND-02 → EPH-04 → MET-01/02/03 → DAT-01/02/03/04 → STA-01/02           | A one- to two-day methods course from question and timing validation to uncertainty.                   |
| C. Synapses, sensation and computation | SYN-01 → SYN-02 → SEN-01 → CMP-01, with FND-01/FND-04 as prerequisites | A half- or full-day bundle showcasing distinctive physical inputs, functional E/I and model equations. |

### Template for later full module development

| **Section**                      | **Required content**                                                                                             |
|----------------------------------|------------------------------------------------------------------------------------------------------------------|
| 1\. Version and validation       | Target board/firmware/GUI version; validation date; timing certificate; known limitations.                       |
| 2\. Teaching intent              | Concept statement, audience, prerequisites, duration, context and module relationship code.                      |
| 3\. Outcomes and evidence        | Observable learning outcomes and the learner artefact that demonstrates each.                                    |
| 4\. Instructor preparation       | Hardware setup, software environment, files, safety, pilot checks and fallback dataset.                          |
| 5\. Student activity             | Prediction, configuration, protocol execution, acquisition, analysis, interpretation and limitation.             |
| 6\. Data specification           | Variables, units, sample interval, metadata, file naming and expected QC checks.                                 |
| 7\. Analysis notebook            | Minimal scaffold, visible assumptions, tests, figures and reproducibility information.                           |
| 8\. Assessment                   | Short evidence-based questions, artefact criteria and misconception checks; model answers maintained separately. |
| 9\. Differentiation              | Lower-level, standard and advanced variants; outreach adaptation; accessibility considerations.                  |
| 10\. Sources and claims          | Textbook sections, methods sources, implementation references and explicit prohibited overclaims.                |
| 11\. Empirical validation record | Tested settings/ranges, failure modes, board-to-board variation and instructor troubleshooting.                  |
| 12\. Reuse connections           | Inputs inherited from earlier modules and outputs exported to later modules/course bundles.                      |
