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
| [SEN-01–05](modules/sensory-neuroscience.md) | [Stimulus recipes](../experiments/stimulus-recipes.md), [synapses and inputs](../experiments/synapses-and-inputs.md) | Partial optical polarity, flicker, reverse correlation and reliability; a dedicated full sensory lab sequence remains to be piloted/developed |
| [NET-01–07](modules/networks.md) | [Network practicals](../experiments/network-two-units.md) | Direct network motifs, phase locking and temporal logic; recurrent wiring needs physical boards, common timing requires independent verification |
| [IMG-01–04](modules/calcium-imaging.md#img-01) | [Imaging worksheet, Parts A–E](lab-handouts/lab-04-imaging.md) | Direct forward model, kinetics, acquisition and normalisation |
| [IMG-05](modules/calcium-imaging.md#img-05) | [Imaging worksheet, Parts F–H](lab-handouts/lab-04-imaging.md), [fluorescence analysis](../data-analysis/fluorescence-analysis.md) | Partial event inference and reference agreement; no image-stack ROI segmentation or neuropil reconstruction in the current GUI |
| [EXT-01–04](modules/extracellular-recording.md#ext-01) | [Extracellular practicals, Parts A–G](../experiments/extracellular-practicals.md) | Direct synthetic waveform, geometry, processing and detection activities |
| [EXT-05](modules/extracellular-recording.md#ext-05) | [Extracellular practicals, Parts H–I](../experiments/extracellular-practicals.md) | Partial manual feature-space and agreement exercise; no validated automatic spike sorting or complete quality-metric workflow |
| [DAT-01–08](modules/data-analysis.md), [STA family](modules/statistics.md) | [Data analysis](../data-analysis/index.md), [Python practical examples](../data-analysis/example-notebooks.md) and linked experimental measurements | Supporting analysis methods and selected reproducibility exercises; separate complete statistical teaching modules still needed |
| [MET-01–06](modules/experimental-methodology.md), [EPI family](modules/epistemology.md) | [Experimental protocol standard](../experiments/index.md#experimental-protocol-standard), [stimulus-design capstone](../experiments/stimulus-recipes.md), [scope and evidence](scope-and-evidence.md) | Supporting question, controls, reporting and interpretation activities, not full family completion |
| [CMP family](modules/computational-neuroscience.md), [OSC family](modules/educator-practice.md) | [Scientific model context](../user-guide/concepts.md), [prepare a class](classroom-setup.md) | Supporting resources only; dedicated computational and educator activities retain their catalogue development requirements |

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
| Current validated example datasets | Not yet released |
| Current validated Jupyter/Colab teaching notebooks | Not yet released |
| Assessment scoring rubrics | Not yet released; learner-evidence requirements are documented |

The standalone Python examples linked above are distinct from notebooks and experimentally validated teaching datasets. The repository also contains an older analysis notebook and historical recordings under `Documentation/Archives/`. They are not presented here as current teaching resources because they have not been validated against the current platform and curriculum.

## Contribute or adapt a resource

Before contributing or piloting a module, use the [module-development template](development-status.md#template-for-later-full-module-development), preserve its scientific boundary, and include the tested version and validation record. See [How to contribute](../community/contribute.md) for the repository contribution route.
