# Teaching resources

This page distinguishes resources that are usable now from curriculum components that are specified but still require development or validation.

## Current practical guides

These guides and worksheets describe proposed activities for local pilot testing. Follow the experimental evidence standard and the timing-validation gateway before interpreting quantitative results.

| Practical resource | Focus |
|---|---|
| [First experiment](../quickstart/first-experiment.md) | Connect, stimulate and observe a first response |
| [Patch-clamp-style investigations](../experiments/patch-clamp-style-labs.md) | Current-clamp and bounded voltage-clamp analogies |
| [Excitability and threshold](../experiments/excitability-and-threshold.md) | Operational threshold and stimulus–response behaviour |
| [Adaptation and firing patterns](../experiments/adaptation-and-firing-patterns.md) | Presets, latency, adaptation and firing diversity |
| [Synapses and inputs](../experiments/synapses-and-inputs.md) | Signed synaptic inputs and integration |
| [Two-unit networks](../experiments/network-two-units.md) | Physical multi-board network motifs |
| [Stimulus recipes](../experiments/stimulus-recipes.md) | Controlled and custom stimulation protocols |
| [Imaging practicals](lab-handouts/lab-04-imaging.md) | Calcium dynamics, GECIs, acquisition and optical analysis |
| [Extracellular practicals](../experiments/extracellular-practicals.md) | Synthetic tetrode waveforms, processing and offline detection |

Operational references remain authoritative for [device controls](../user-guide/controls-and-io.md), [GUI operation](../user-guide/gui-overview.md), [recording and export](../user-guide/recording-and-export.md), [emulator mode](../user-guide/emulator-mode.md) and the [fluorescence-imaging simulation](../user-guide/fluorescence-imaging-sim.md).

See the [experimental acceptance register](experimental-acceptance.md) for pilot status, regression evidence and maintenance priorities before classroom use.

## Pilot student worksheets

The four original handout URLs now lead to pilot activities, not placeholder specifications. Each should be adapted to the intended class duration, audience and installed platform.

| Worksheet | Linked curriculum entry | Evidence to collect |
|---|---|---|
| [Lab 01 — Getting started](lab-handouts/lab-01-getting-started.md) | [FND-01](modules/foundations.md#fnd-01) | Prediction, controlled input, observed response and interpretation |
| [Lab 02 — F–I curves](lab-handouts/lab-02-f-i-curves.md) | [NPH-04](modules/neurophysiology.md#nph-04) | Eligible step responses, firing rate, response fraction and gain |
| [Lab 03 — Synapses](lab-handouts/lab-03-synapses.md) | [SYN-01/02](modules/synapses.md#syn-01) | Signed coupling, presynaptic evidence and postsynaptic response |
| [Lab 04 — Imaging](lab-handouts/lab-04-imaging.md) | [IMG-01–05](modules/calcium-imaging.md) | Calcium, fluorescence, frame timing, processing and reference agreement |

## Practical coverage map

Use this map to find activities that address selected outcomes in the curriculum. **Direct** means a corresponding experimental protocol has been drafted, not that every outcome or prerequisite of the module is covered. **Partial** means an activity supports only part of the specified module. The map is a resource index, not an acceptance matrix or a count of completed modules.

| Curriculum entry | Pilot activity | Coverage and remaining boundaries |
|---|---|---|
| [FND-01](modules/foundations.md#fnd-01), [FND-02–04](modules/foundations.md) | [Introductory practical](lab-handouts/lab-01-getting-started.md), [protocol standard](../experiments/index.md#experimental-protocol-standard) | Direct first experiment; partial model/instrument, variable and unit discipline |
| [EPH-01/02](modules/electrophysiology.md#eph-01) | [Patch-clamp-style labs](../experiments/patch-clamp-style-labs.md) | Direct CC and model VC protocols; active/passive clamp compatibility remains version-specific |
| [EPH-03–06](modules/electrophysiology.md#eph-03) | [Controls and I/O](../user-guide/controls-and-io.md), [protocol standard](../experiments/index.md#experimental-protocol-standard), [extracellular practicals](../experiments/extracellular-practicals.md) | Partial signal, timebase, noise and artefact support; EPH-04 local timing acceptance still mandatory |
| [NPH-01–04](modules/neurophysiology.md#nph-01) | [Excitability and threshold](../experiments/excitability-and-threshold.md), [F–I worksheet](lab-handouts/lab-02-f-i-curves.md), [signed current injection](../experiments/patch-clamp-style-labs.md#lab-0-warm-up-finding-threshold-current-clamp-intuition) | Direct polarity, threshold and rate activities; partial resting-state outcomes |
| [NPH-05–07](modules/neurophysiology.md#nph-05) | [Adaptation and firing patterns](../experiments/adaptation-and-firing-patterns.md) | Direct recovery, adaptation and firing-pattern comparisons; operational model measures, not biological refractoriness |
| [SYN-01–06](modules/synapses.md) | [Synapses and inputs](../experiments/synapses-and-inputs.md), [synapses worksheet](lab-handouts/lab-03-synapses.md) | Direct signed input, summation, coincidence and STP protocols; extra release and pharmacology exercises do not introduce new catalogue IDs |
| [SEN-01–05](modules/sensory-neuroscience.md) | [Stimulus recipes](../experiments/stimulus-recipes.md), [synapses and inputs](../experiments/synapses-and-inputs.md) | Partial optical polarity, flicker, reverse correlation and reliability; D8 sensory module specifications are available; dedicated classroom pilots and acquisition references remain pending |
| [NET-01–07](modules/networks.md) | [Network practicals](../experiments/network-two-units.md) | Direct network motifs, phase locking and temporal logic; recurrent wiring needs physical boards, common timing requires independent verification |
| [IMG-01–04](modules/calcium-imaging.md#img-01) | [Imaging worksheet, Parts A–E](lab-handouts/lab-04-imaging.md) | Direct forward model, kinetics, acquisition and normalisation |
| [IMG-05](modules/calcium-imaging.md#img-05) | [Imaging worksheet, Parts F–H](lab-handouts/lab-04-imaging.md), [fluorescence analysis](../data-analysis/fluorescence-analysis.md) | Partial event inference and reference agreement; no image-stack ROI segmentation or neuropil reconstruction in the current GUI |
| [EXT-01–04](modules/extracellular-recording.md#ext-01) | [Extracellular practicals, Parts A–G](../experiments/extracellular-practicals.md) | Direct synthetic waveform, geometry, processing and detection activities |
| [EXT-05](modules/extracellular-recording.md#ext-05) | [Extracellular practicals, Parts H–I](../experiments/extracellular-practicals.md) | Partial manual feature-space and agreement exercise; no validated automatic spike sorting or complete quality-metric workflow |
| [DAT-01–08](modules/data-analysis.md), [STA family](modules/statistics.md) | [Data analysis](../data-analysis/index.md), [Python practical examples](../data-analysis/example-notebooks.md) and linked experimental measurements | Supporting analysis methods and selected reproducibility exercises; D8 DAT and STA module specifications and artificial exercises are available; independent evaluation datasets and classroom pilots remain pending |
| [MET-01–06](modules/experimental-methodology.md), [EPI family](modules/epistemology.md) | [Experimental protocol standard](../experiments/index.md#experimental-protocol-standard), [stimulus-design capstone](../experiments/stimulus-recipes.md), [scope and evidence](scope-and-evidence.md) | Supporting question, controls, reporting and interpretation activities, not full family completion |
| [CMP family](modules/computational-neuroscience.md), [OSC family](modules/educator-practice.md) | [Scientific model context](../user-guide/concepts.md), [prepare a class](classroom-setup.md) | Supporting resources only; D8 computational and educator specifications, numerical exercises and editable challenge cards are available; local delivery and assessment remain unvalidated |

## Curriculum architecture

The [80-module catalogue](modules/index.md) provides concept statements, audiences, logistics, learning outcomes, activity roadmaps, reusable outputs, dependencies, evidence sources and explicit scientific boundaries.

- [View the editable curriculum source](https://docs.google.com/document/d/1r0rBCIA8rZh-NVbDUveSH7BIDQevo0SJ_z3V8vJnxHs/view)
- [Make your own copy of the curriculum source](https://docs.google.com/document/d/1r0rBCIA8rZh-NVbDUveSH7BIDQevo0SJ_z3V8vJnxHs/copy)

The MkDocs pages are the primary public reading experience. The editable source is retained for educators who want to adapt the architecture.

## Resource availability

| Resource type | Status in the live documentation |
|---|---|
| Curriculum catalogue and course pathways | Available |
| Existing experiment and operational guides | Available |
| Four legacy lab-handout URLs | Pilot student worksheets available; classroom acceptance pending |
| Extracellular practical | Pilot experimental page available; classroom acceptance pending |
| Standalone Python analysis examples | Available with artificial reference cases; local production execution and teaching validation still required |
| Instructor-validated worksheets and answer keys | Not yet established; pilot worksheets include measurement tables and selected numerical references |
| Current teaching datasets | Bundled synthetic CC tutorial and three [generated artificial teaching packages](#generated-teaching-data-packages); no instructor-validated dataset released |
| Current Jupyter teaching notebooks | Three artificial-data pilot notebooks available; instructor validation and hosted-platform compatibility not established |
| Assessment scoring rubrics | [Draft competency rubrics](assessment-rubrics.md); instructor moderation and validation pending |
| Reusable teaching templates | [Editable v1 pack](#reusable-teaching-resources); local pilots and instructor review pending |

The standalone Python examples linked above are distinct from notebooks and experimentally validated teaching datasets. Earlier repository snapshots contained an analysis notebook and historical recordings. The old V1 notebook with saved outputs and two V1 ZIP containers are excluded from the maintained source following historical redistribution review. See the [historical-materials notice](https://github.com/OpenSourceNeuro/Spikeling/blob/main/Documentation/Archives/Spikeling%20v1.0/External-Historical-Materials.md). Retained historical V2.4 recordings are not presented as validated current teaching resources.

## Teaching dataset inventory and provenance

!!! info "D8J.1 inventory — not a dataset release"
    The tracked repository inventory was inspected at [`1f290b0`](https://github.com/OpenSourceNeuro/Spikeling/tree/1f290b0bcc1b1584e3972e5a9cea7e5e63a2f5c8) on `dev_max`. The recursive listing returned 2,404 entries without truncation. This is an inventory of that snapshot, not of local untracked recordings, ignored build products, other branches or files held by instructors. A present file, an arithmetic check and a successful classroom pilot are different evidence levels.

### Existing assets

| Asset (repository-relative location) | Observed state | Proposed teaching use |
| --- | --- | --- |
| [`Data/Tutorials/tutorial_CC_spikes.csv`](https://github.com/OpenSourceNeuro/Spikeling/blob/1f290b0bcc1b1584e3972e5a9cea7e5e63a2f5c8/Software/GUI%20-%20PyQt6-PySide6/Data/Tutorials/tutorial_CC_spikes.csv) under the desktop GUI source | Tracked synthetic CC example with a separate [provenance README](https://github.com/OpenSourceNeuro/Spikeling/blob/1f290b0bcc1b1584e3972e5a9cea7e5e63a2f5c8/Software/GUI%20-%20PyQt6-PySide6/Data/Tutorials/README.md); no acquisition sidecar by design | DAT-01/02/03/04 and introductory step-analysis practice; not a current GUI capture or physical calibration |
| `Software/GUI - PyQt6-PySide6/Data/Recordings/` | Tracked README only; personal recordings excluded by the data-directory ignore policy | Instructors may collect local pilot recordings; absence from Git does not establish absence from their computers |
| `Documentation/docs/assets/downloads/example-data/` | At the D8J.1 inventory revision: tracked `.gitkeep` only | Historical baseline; the subsequent generated packages and notebooks are indexed below |
| `Documentation/Archives/Spikeling v2.4/GUI/PyQt/Recordings/test.csv` | Historical CSV; inspected header has nine familiar signal names; maintainer subsequently confirmed a physical Spikeling recording and original authorship; current compatibility and calibration are not established | Historical/schema comparison on a copy; do not use as a verified board reference or assume its timing is calibrated |
| Historical V1 analysis notebook (Thomas Euler; preserved separately) | Historical inventory observed nbformat 4, 18 cells; notebook with saved outputs excluded from maintained source | Refer to historical-materials notice; not a current teaching notebook or redistributed download |
| Archived `Neurons/` and `Stimuli/` CSVs | Parameter files and input recipes, not acquired response datasets | Inspect compatibility with the current source before reuse; do not count as physiological recordings |
| Four scripts under `Documentation/docs/assets/downloads/python/` | Standalone [analysis examples](../data-analysis/example-notebooks.md), not notebooks or recorded datasets | Reproduce documented artificial checks; distinguish a runnable generator from a pre-existing capture |
| `tests/fixtures/extracellular/analytic-regression-v1/` under the desktop GUI source | Manifest and six NPY arrays; manifest declares `provisional`, calibration `test only`, an analytical trilinear fixture and a masked cell | Software interpolation/format regression only, not a biological waveform bank or student session |
| `tools/extracellular_reference/results/hay-5-*` and `hay-10-*` under the desktop GUI source | Research manifests and open-calibration reports; not a tracked complete voltage-field bank. The inspected 5 µm manifest declares provisional status, empty approved poses and unresolved redistribution rights | Methodology discussion only; no release or sealed-acceptance claim, and no implication of live Scope integration |

The regression fixture's manifest and research manifest were inspected, not the numerical contents of their arrays or the full calibration suite. The inventory excludes hardware BOMs, source code and stimulus/preset files from the count of response datasets. No complete teaching imaging triplet or versioned extracellular teaching session was identified in the tracked tree at this revision. The extracellular standalone example can **generate** an artificial CAR demonstration through the existing writer; that is not a distributed acquisition or validation of a biological forward model.

### Existing CC tutorial: independently checked numerical inventory

The tutorial CSV has Git blob identity `76aecdfc35d0f4543225f61e7994c66f0878f228` (540,985 tracked bytes). This is a Git object ID, not a SHA-256 file digest. Its provenance README declares regular-spiking Izhikevich parameters `a=0.02`, `b=0.2`, `c=-65`, `d=8`, `dt=0.1 ms`, and input pulses of 8, 12 and 8 model units. These are source-declared generation settings; the generator has not been independently recovered and rerun for this inventory.

The fetched CSV was parsed by its actual header names, not an assumed column order. It has 18,000 data rows, nine finite numeric columns, times 0–1799.9 ms, 0.1 ms increments (within 1e-6 ms), no apparent gaps at that tolerance, and one-sample trigger markers at 200, 700 and 1200 ms. The nominal sample grid does not certify physical timing. Its `Stimulus (%)` markers of 35/55/35 are illustrative, not calibrated commands; `Total Current Input (a.u.)` is not a universally valid substitute for a direct-command channel.

| Half-open active window (model ms) | Stimulus marker (%) | Recorded total input (a.u.) | Vm crossings | Active-window rate (Hz) |
| --- | ---: | ---: | ---: | ---: |
| [200, 500) | 35 | 8 | 6 | 20 |
| [700, 1000) | 55 | 12 | 9 | 30 |
| [1200, 1500) | 35 | 8 | 6 | 20 |

The independent check counted the later row of each adjacent finite pair with `previous Vm <= -20 mV` and `current Vm > -20 mV`, without interpolation or refractory filtering. There are 21 such crossings in total. The three windows are 300 ms each. These counts are detector-dependent, not saved native model-event truth. The two repeated 35% pulses are not independent biological replicates; two stimulus levels cannot establish a full F–I relationship. Keep the existing CSV and README in their original location for the GUI tutorial. Do not silently add an invented acquisition sidecar or duplicate an editable copy into the documentation downloads.

### Source categories and readiness

Assign every package one origin category independently of its maturity. Reproducible artificial data may be appropriate for a numerical exercise without satisfying a live-acquisition objective.

| Origin | Required evidence | Explicit boundary |
| --- | --- | --- |
| Constructed arithmetic fixture | Formula or generator, parameters, deterministic seed if used, expected results and tolerance | Tests an operation, not production acquisition |
| Independent numerical model | Equations, integrator, event/reset conventions, timestep, initial state and code revision | Not automatically equivalent to deployed firmware or emulator |
| Emulator capture | Actual GUI version, effective settings, source clocks, recorded files, event provenance and QC | Does not validate physical I/O |
| Physical Spikeling capture | Actual PCB, firmware, GUI, wiring, ownership, timing and commissioning evidence | Records a model and electronic representation, not biological tissue |
| External biological dataset | Original accession, acquisition details, licensing, citations, consent/privacy where applicable, transformations and analysis limitations | Independent biological evidence; not generated by Spikeling |
| Historical/unknown origin | Original path and known facts; explicit unknowns | No quantitative or experimental acceptance by assumption |

Track resource maturity separately using [development status](development-status.md): specified, drafted, source-reviewed, pilot-tested and instructor-validated. A dataset can have valid byte identity but fail schema or scientific QC. Record eligibility for each module and measurement; a recording adequate for a qualitative demonstration may not support latency or source agreement. Follow the [experimental acceptance register](experimental-acceptance.md) for pathway-specific PASS, FAIL, NOT TESTED, BLOCKED and justified N/A. No readiness status transfers automatically to a derivative, another version or another source pathway.

## Proposed teaching dataset package contract

Use `Documentation/docs/assets/downloads/example-data/` for small, reviewed, redistributable packages. Keep personal captures outside this tracked area until reviewed; do not weaken the GUI's recording ignore rules. Large or restricted assets may remain in an approved external repository with a versioned accession and access instructions, not a broken download link. The following structure is a proposal for a **teaching-package wrapper**, not a change to any application recording schema.

```text
example-data/
  <dataset-id>/
    <version>/
      README.md
      manifest.json
      raw/
      protocol/
      expected/
      analysis/
```

- Use a stable descriptive ID (for example `cc-threshold-reference`) and an immutable version (for example `v1`). Increment the version when raw bytes, generation, labels or scientific assumptions change. Never overwrite an accepted version in place.
- `raw/` preserves the original observations and all companions. For generated fixtures, preserve the original generated bytes and the generation recipe. `protocol/` records the actual procedure or construction and any deviations. `expected/` contains independent numerical expectations, not invented acquisition truth. `analysis/` contains a reviewed recipe or script reference with environment and invocation. Omit optional directories only when the manifest explains the alternative. Keep student-generated derivatives outside the package.
- Preserve reference events separately from data given for blinded evaluation where practical; publish their provenance and an immutable digest, and withhold the labels during the learning task. Split calibration and evaluation by independent acquisition or experimental unit, not overlapping windows from one recording. If references are public, the exercise is an instructional holdout, not a claim of secure blinding.

### Manifest fields

| Field | Required content |
| --- | --- |
| `package_schema`, `dataset_id`, `version` | Wrapper schema identifier/version, stable identity, immutable release revision |
| `origin`, `maturity`, `purpose`, `limitations` | Source category, evidence status, intended learning use and prohibited claims |
| `modules` | Existing catalogue module IDs and the specific supported outcomes |
| `source` | Repository/asset revisions, generator or acquisition identity; actual board/firmware/GUI or external accession when applicable; unknowns stated explicitly |
| `protocol` | Effective commands, ownership, controlled settings, initial state, conditions, repetitions, ordering, recovery, deviations; generator seed or deterministic declaration |
| `recording_format`, `clocks`, `units` | Native format and schema, source and observation clocks, units and timing acceptance status |
| `files` | Relative path, role, byte count and SHA-256 for each released payload; no absolute local paths or links escaping the package |
| `reference_events`, `coverage`, `splits` | Event kind, provenance, available channels/intervals, observable/excluded rows, calibration/evaluation identities and missingness; `not applicable` with reason where appropriate |
| `analysis`, `expected_results` | Recipe and exact revision, environment, commands, output semantics, numerical tolerance and explicit undefined values |
| `rights`, `privacy`, `citation` | Data/code licensing and redistribution permission separately, attribution, removal of identifying information and citation |
| `validation` | Actual reviewer, date, revision, pathway, test IDs, result and evidence locations; unexecuted tests labelled NOT TESTED |

The manifest is not a replacement for the native acquisition sidecars or the original scientific metadata. A manifest cannot hash its own final bytes recursively; hash payloads, and if needed publish the manifest digest separately. A SHA-256 match checks byte identity, not correctness, authenticity, ownership or biological validity. Reject path traversal, missing or unexpected required companions and digest mismatch; never repair the original silently. Use explicit `null` or a documented unavailable state for unknown metadata, rather than fabricated versions, dates or calibration values.

### Preserve modality-specific formats

| Modality | Preserve together | Essential validation |
| --- | --- | --- |
| Electrophysiology | Original CC/VC CSV and `.metadata.json` if present; protocol/condition labels and separately acquired instrument measurements | Named columns, mode, units, nominal/model clock, effective stimulus evidence, gaps, event rule, eligible intervals; absent metadata explicitly unknown |
| Imaging | `name.csv`, `name_frames.csv`, `name_meta.json` | Schema-2 counts, declared hashes if present, independent sample/frame clocks and cross-references, effective imaging settings, calcium-event provenance, actual independent frames; never treat held fluorescence as independent observations |
| Extracellular | Entire versioned `.spikeling` directory, manifest, data chunks, event streams, epochs and acquisition segments | Session-reader integrity, broadband stage, scientific run boundaries, settled windows, reference availability and accepted-row indices; `.partial` captures are labelled recovery cases, not completed captures |
| Derived feature/analysis dataset | Immutable source references, selection and processing recipe, feature definitions and exclusions | Never substitute for original data; preserve signed comparison direction, units and contributor counts |

Use [CSV format](../data-analysis/csv-format.md), the [recording guide](../user-guide/recording-and-export.md) and modality-specific analysis pages as the authority for native schemas. Validate each package using the corresponding reader; a common wrapper does not make the three modalities interchangeable.

## Generated teaching-data packages

For rights, attribution and reuse of example data and associated code, see the [version 1 licence notice](../assets/downloads/example-data/LICENSE-v1.md) and [additional assets notice](../assets/downloads/example-data/LICENSE-additional-assets.md). The [educational companion release](https://github.com/OpenSourceNeuro/Spikeling-Distribution/releases/tag/education-downloads-v1-20261227-9c85a7e6) provides the version-specific educational download packet and recipient notice. Existing individual downloads remain available.

For offline use, download the **complete original ZIP**, not a collection of individual web pages. MkDocs renders Markdown instructions as HTML; saving a rendered README page is not equivalent to obtaining the original Markdown bytes declared in a manifest. Extract each archive into `Documentation/docs/assets/downloads/example-data/` in a compatible checkout (or keep it in a separate workspace for standalone analysis). Preserve the internal directory layout. The direct links below remain useful for inspecting individual recordings.

| Complete package | Download | Use |
| --- | --- | --- |
| Current-clamp analysis v1 | [ZIP](../assets/downloads/example-data/archives/spikeling-cc-analysis-fixture-v1.zip) | Clean and QC CSVs, original README, manifest, generator and references |
| Imaging analysis v1 | [ZIP](../assets/downloads/example-data/archives/spikeling-imaging-analysis-fixture-v1.zip) | Two complete schema-2 triplets, original README, manifest, generator and references |
| Extracellular CAR v1 | [ZIP](../assets/downloads/example-data/archives/spikeling-ext-car-fixture-v1.zip) | Broadband tables, original README, manifest and native session builder; no prebuilt session |

| Package | Files and use | Evidence status |
| --- | --- | --- |
| [`cc-analysis-fixture` v1](../assets/downloads/example-data/cc-analysis-fixture/v1/README.md) | [Clean CC CSV](../assets/downloads/example-data/cc-analysis-fixture/v1/raw/cc_steps.csv), [QC-only CSV](../assets/downloads/example-data/cc-analysis-fixture/v1/raw/cc_qc_only.csv), protocol, generator, reference events and manifest | Artificial deterministic data; exact standalone inspection and electrophysiology scripts executed on both inputs. Maintainer release review, production GUI and classroom pilots pending. |
| [`imaging-analysis-fixture` v1](../assets/downloads/example-data/imaging-analysis-fixture/v1/README.md) | [Clean model CSV](../assets/downloads/example-data/imaging-analysis-fixture/v1/raw/imaging_clean.csv), [frames](../assets/downloads/example-data/imaging-analysis-fixture/v1/raw/imaging_clean_frames.csv), [metadata](../assets/downloads/example-data/imaging-analysis-fixture/v1/raw/imaging_clean_meta.json); [QC-only model CSV](../assets/downloads/example-data/imaging-analysis-fixture/v1/raw/imaging_qc_only.csv), [frames](../assets/downloads/example-data/imaging-analysis-fixture/v1/raw/imaging_qc_only_frames.csv), [metadata](../assets/downloads/example-data/imaging-analysis-fixture/v1/raw/imaging_qc_only_meta.json); generator, reference events and manifest | Artificial triangular optical pulses; exact standalone imaging script executed on both triplets. Source field is compatibility only; no GUI capture, indicator or inference validation. Maintainer and classroom review pending. |
| [`ext-car-fixture` v1](../assets/downloads/example-data/ext-car-fixture/v1/README.md) | [Symmetric broadband input](../assets/downloads/example-data/ext-car-fixture/v1/raw/symmetric_broadband.csv), [asymmetric broadband input](../assets/downloads/example-data/ext-car-fixture/v1/raw/asymmetric_broadband.csv), [native session builder](../assets/downloads/example-data/ext-car-fixture/v1/analysis/build_sessions.py), manifest and independent references | Artificial input tables generated and independently checked; native session writer/reader and offline A/B integration pending local execution. Not a recording export. |

The clean CC example contains six 100 ms command steps (-5, +1, +8, +12, +8, +12 a.u.). The declared -20 mV detector gives counts 0, 0, 3, 5, 3, 5. The separate QC excerpt contains a deliberately removed three-row interval and a blank Vm observation; only two of its five candidate step rows are eligible. Use the manifest and protocol rather than inventing acquisition metadata. The QC excerpt shares the clean trajectory and must not be used as independent evaluation data. Use the DAT-03 artificial threshold-equality exercise for additional edge cases. The `cc-excitability-reference` backlog still requires separately acquired, reviewed emulator and hardware datasets; this fixture does not replace them.

The imaging fixture has 2,001 model rows at 1 ms and 201 independent camera frames at 10 ms. With background 10 a.u., its two identical trials yield peak ΔF/F0 of 20%, 40% and 60% for the three optical channels. The QC-only derivative omits three model rows and one camera frame, and has one missing channel-2 optical observation; eligible aligned trial counts are 1, 0 and 1. It supports optical clocks, normalisation and observation eligibility, not indicator kinetics or deconvolution validation. The separate `indicator-inference-reference` backlog remains outstanding.

The extracellular fixture contrasts complete CAR cancellation for identical contacts with four retained groups on E1 for asymmetric pulses. The inputs and independent reference calculations are available; run the documented native builder before claiming session or engine acceptance.

### Package consistency review (D8K.3)

The three v1 package manifests and all 31 declared payloads were checked against the delivered archives and corresponding D8J patches. The three output-free notebooks and the ten teaching-resource files also matched their delivered archives. These are byte-identity and packaging checks of the reconstructed documentation, not a local installation or a fresh classroom rehearsal.

| Package | Appropriate use | Not established by this package |
| --- | --- | --- |
| CC analysis v1 | Named columns, step detection, rate/ISI, latency, alignment, valid silence versus missingness | Current GUI acquisition, full excitability/F–I experiment, independent repeats or population uncertainty |
| Imaging analysis v1 | Independent clocks, triangular optical pulses, baseline/background, alignment and QC | Named GECI kinetics, event inference or ROI/neuropil evaluation; constructed reference flags are not production native events |
| Extracellular CAR v1 | Artificial broadband, shared interference, referencing, threshold crossings and grouped detections | Native session integration, realistic morphology, waveform-launch/native spike truth or unit sorting |

The extracellular v1 manifest is a reduced implementation of the D8J.1 wrapper contract: it omits dedicated `purpose`, `limitations`, `protocol`, `recording_format`, `coverage`, `splits`, `expected_results` and `citation` fields, and per-file `role` fields. Its README, protocol table and expected checks supply part of this context; the omission is a documented schema-completeness gap, not a successful full-contract validation. Preserve the published manifest bytes and the notebook's pinned digest. A future corrected package version must explicitly provide the missing fields and roles, rerun its generation and integration checks and update dependent notebook pins together. Do not rewrite v1 checksums to hide the gap.

The suggested licences in the manifests are proposals, not a maintainer release approval. All three are public, non-blinded exercises; their clean/QC variants are not independent calibration and evaluation datasets. Preserve the LF attributes and verify payloads after checkout. The actual Windows checkout, strict documentation build and native session acceptance still require local verification.

## Guided Jupyter teaching notebooks

[Download all three original `.ipynb` files (ZIP)](../assets/downloads/example-data/archives/spikeling-teaching-notebooks-v1.zip). Extract these into `Documentation/docs/assets/downloads/example-data/notebooks/` in the same checkout as the dataset packages and standalone analysis scripts. The archive is not a self-contained Python environment. Individual notebook links may open rendered notebook previews on the documentation site.

These three output-free notebooks use the generated v1 teaching packages above. They are source-reviewed activities with independently executed artificial-data checks, not instructor-validated course releases. Run them from a repository checkout containing D8J.2–4 (including the LF byte-preservation correction) and the existing [standalone analysis scripts](../data-analysis/example-notebooks.md). The notebook setup locates the checkout from its working directory or the `SPIKELING_REPO` environment variable, verifies the original manifest and payload SHA-256 digests, and checks the reviewed CC/imaging script identities. It refuses to silently accept changed inputs. Notebook cells are independent of the GUI window; the optional extracellular native stage needs a compatible engine checkout.

| Notebook | Dataset and activities | Execution scope |
| --- | --- | --- |
| [01 — Current clamp](../assets/downloads/example-data/notebooks/01-current-clamp.ipynb) | `cc-analysis-fixture/v1`: named headers, gaps, command-current steps, threshold crossings, firing rate and QC | Existing inspection and CC analysis functions; clean and QC numerical checks |
| [02 — Calcium imaging](../assets/downloads/example-data/notebooks/02-calcium-imaging.ipynb) | `imaging-analysis-fixture/v1`: independent clocks, background correction, optical peaks, aligned trial eligibility | Existing schema-2 standalone reader and optical analysis; clean and QC numerical checks |
| [03 — Extracellular CAR](../assets/downloads/example-data/notebooks/03-extracellular-car.ipynb) | `ext-car-fixture/v1`: symmetric/asymmetric broadband, referencing, RMS, crossing and group counts | Independent numerical exercise; optional native session builder disabled by default, integration status separate |

### Run the notebooks

In a separate analysis environment (Python 3.12 or later), install JupyterLab, NumPy, pandas, SciPy and Matplotlib. Use the repository root as the working directory. Do not install these packages into the GUI or documentation environment just to run an exercise.

```powershell
conda create -n spikeling-teaching python=3.12 jupyterlab numpy pandas scipy matplotlib
conda activate spikeling-teaching
cd "$HOME\Documents\GitHub\Spikeling-V2"
python -m jupyterlab
```

Open `Documentation/docs/assets/downloads/example-data/notebooks/` in JupyterLab. Save a working copy outside the distributed dataset package (but within the checkout, or set `SPIKELING_REPO` before launching Jupyter). Restart the kernel and run the cells in order. Predictions and interpretation are learner work; the final public reference checks are formative self-checks, not sealed evaluation. Use a fresh directory for optional native derivatives. If checksum validation fails on Windows, restore the original payload bytes using the D8J line-ending repair and retain the scoped `.gitattributes`; do not edit the manifests to hide a mismatch. Record actual dependency versions and the manifest digest. Never mark the native extracellular stage PASS if the cell was skipped or failed.

**Evidence boundary:** these notebooks are artificial-data exercises. They do not establish hardware calibration, physical timing, production GUI acquisition, indicator validity, extracellular biological source identity or instructor readiness. The native integration test remains pending until an actual compatible local execution succeeds. Proposed notebook code licensing follows the generator proposal (GPL-3.0-or-later), subject to maintainer approval. Dataset licences and existing package manifests are unchanged.

## Reusable teaching resources

The individual Markdown links below are readable web pages. Use the complete ZIP when you need editable Markdown source files or the original CSV logs.

[Download the editable teaching-resource pack (v1 ZIP)](../assets/downloads/teaching-resources/spikeling-teaching-resources-v1.zip). The archive contains the Markdown masters and CSV logs listed below, rather than a prefilled answer key or a native recording. These draft forms support the curriculum, [classroom commissioning](classroom-setup.md), [assessment rubrics](assessment-rubrics.md), [experimental protocol standard](../experiments/index.md#experimental-protocol-standard) and [educator-practice modules](modules/educator-practice.md#osc-02). Copy and adapt the masters, pilot them for the target audience and pathway, and record deviations; local and instructor validation remain pending.

| Resource | Use |
| --- | --- |
| [Pack instructions](../assets/downloads/teaching-resources/v1/README.md) | Scope, format, readiness and reuse |
| [Experimental protocol](../assets/downloads/teaching-resources/v1/01-protocol.md) | Question, controls, ownership, measurement and planned analysis (MET-01–03) |
| [Learner observation sheet](../assets/downloads/teaching-resources/v1/02-observation.md) | Predictions, observed contrasts, eligibility and bounded explanation |
| [Four inquiry challenge cards and blank adaptation](../assets/downloads/teaching-resources/v1/03-challenge-cards.md) | OSC-01/02: threshold, inhibition, light response, joint input |
| [Instructor station checklist](../assets/downloads/teaching-resources/v1/04-station-checklist.md) | ST-01–10 and five course gates |
| [Individual assessment and feedback](../assets/downloads/teaching-resources/v1/05-assessment.md) | R1–R7 evidence profile and AS-01–07 review |
| [Reproducibility and pilot handoff](../assets/downloads/teaching-resources/v1/06-reproducibility.md) | Source, original files, software, claims and separate acceptance evidence (MET-06/EPI-04) |
| [Trial log CSV](../assets/downloads/teaching-resources/v1/trial-log.csv) | One row per attempted trial, including ineligible observations |
| [Station log CSV](../assets/downloads/teaching-resources/v1/station-log.csv) | One row per station/check; initial NOT TESTED |
| [Assessment log CSV](../assets/downloads/teaching-resources/v1/assessment-log.csv) | Individual criterion profile; initial NE |

**Licence:** the original rights-cleared teaching forms and blank log templates are now covered by CC BY-SA 4.0. See the [v1 pack licence notice](../assets/downloads/teaching-resources/LICENSE-v1.md). The published v1 ZIP and source masters are unchanged; licensing approval is separate from scientific and instructor validation.

Markdown forms can be printed from a suitable viewer or copied into a word processor. CSV logs are editable administrative/analysis records, not acquisition files. Empty fields mean not yet recorded, not zero; keep learner identifiers pseudonymous and records local. No new dataset licence, experimental pass or instructor-ready claim is made by the resource pack. The full module specifications and rubrics govern local adaptation; the concise forms do not supersede them.

## Prioritised reference-data backlog

The following are proposed package IDs unless explicitly marked as a generated fixture. None is an accepted physical recording merely by appearing here. Prioritise small independently checkable examples first, then acquire and review target-version recordings in separate pilots. Keep any intentionally damaged copies or invalid timing cases isolated and labelled as QC fixtures.

| Priority / proposed ID | Reference observations and controls | Main reuse |
| --- | --- | --- |
| 1 — `cc-analysis-fixture` (v1 generated) | Known signed steps, valid quiet and active windows, repeated levels, event threshold equality, missing samples and gaps in separate QC copy | FND-04, DAT-01–06, MET-02, STA-01 |
| 1 — `cc-excitability-reference` | Actual CC baseline, signed current, operational threshold and strength-duration, repeated F–I levels and recovery; separate emulator and board captures | NPH-01–06, EPH-01/04, MET-03, STA-02/03/05 |
| 1 — `imaging-analysis-fixture` (v1 generated) | Constructed complete schema-2 triplet, known frame/sample clocks, explicit optical baselines, event references, distinct invalid copies | IMG-01–03 (partial), IMG-05 (reference/observation distinction only), DAT-02, EPI-01 |
| 1 — `ext-car-fixture` (v1 inputs generated; native integration pending) | Symmetric and asymmetric artificial four-contact inputs, declared common interference, no native/launch truth; build complete sessions locally and check offline A/B results | EXT-03/04, DAT-02, EPI-01; qualitative EXT-01 illustration only |
| 2 — `synapse-network-reference` | Isolated sender, receiver, signed gains and zero controls; separate two-input and recurrent physical configurations; verify clocks and event provenance | SYN-01–05, NET-01–07, DAT-07 |
| 2 — `plasticity-reference` | Off and active STP profiles at matched measured event histories; record effective parameters, first-response recovery and reference events | SYN-06, DAT-05, CMP-06 |
| 2 — `sensory-reliability-reference` | Fixed geometry and signed gain, quiet and illuminated controls, repeated signal/no-signal trials and noise levels | SEN-01–05, DAT-06/08, STA-03/05 |
| 2 — `indicator-inference-reference` | Separate calibration and evaluation acquisitions, isolated/pair events, matched calcium histories, frame rates and indicator settings; no tuning on evaluation labels | IMG-02–05, STA-02, EPI-01/02 |
| 2 — `ext-geometry-detection-reference` | Saved broadband, symmetric and displaced poses, quiet noise control, isolated/combined sources, launch and optional native evidence, fixed recipe comparisons | EXT-02–05, DAT-03/08, EPI-01/03 |
| 3 — `vc-controller-reference` (historical proposed ID; passive/active equivalent-circuit reference) | Compatible active/passive clamp cases, command and current units, holding and step conditions; separate unsupported/failed cases | EPH-02, EPH-06, MET-04 |
| 3 — `model-comparison-reference` | Reproducible parameter sweeps, held-out commands and explicit numerical reset convention | CMP-01–09, EPI-02 |
| 3 — `statistics-design-fixtures` | Artificial experimental-unit tables with paired/independent designs, missingness, ordering, held-out groups and multiplicity | STA-01–06, MET-03/05/06 |

Use the existing numerical exercises before adding redundant files. The full backlog is not a claim that every row has been acquired, nor a requirement to duplicate recordings across modules. Each candidate should state which outcomes are supported by the actual available evidence. In particular morphology-derived extracellular banks and external microscopy/ROI data need a separate rights, model and modality review before distribution.

### Dataset release checks (DS-01–08)

| ID | Check | Evidence required before changing status |
| --- | --- | --- |
| DS-01 | Identity and completeness | Stable version, original payloads, native companions and verified bytes/digests |
| DS-02 | Origin and rights | Actual source category, permitted distribution, attribution and privacy review |
| DS-03 | Schema and timebase | Correct reader, units, clock and observed coverage; applicable EPH-04 checks for actual acquisition |
| DS-04 | Protocol and reference | Effective settings, event semantics, condition identities and eligible/excluded observations |
| DS-05 | Numerical acceptance | Independent expected results, fixed tolerances, actual rerun evidence and missing/invalid controls |
| DS-06 | Evaluation independence | Calibration/evaluation separation or explicit non-blinded exercise; no leakage from held-out labels |
| DS-07 | Packaging and reuse | Fresh download or local copy, clean-environment execution, immutable inputs, reproducible outputs and documented failures |
| DS-08 | Teaching acceptance | Instructor rehearses the stated activity and fallback with the intended audience; worksheet, assessment and limitations reviewed |

Record each check per package version and intended use. The inventory and tutorial crossing arithmetic in D8J.1 are limited source/numerical checks, not passes of DS-01–08. D8J.2–4 generated three artificial fixture packages and D8J.5 added three notebooks. The archived validation records document the specific checks performed; DS-02 and DS-08 remain open, DS-07 is partial, and native extracellular integration is not confirmed. Actual reference acquisitions and instructor acceptance remain separate work.

## Contribute or adapt a resource

Before contributing or piloting a module, use the [module-development template](development-status.md#template-for-later-full-module-development), preserve its scientific boundary, and include the tested version and validation record. See [How to contribute](../community/contribute.md) for the repository contribution route.
