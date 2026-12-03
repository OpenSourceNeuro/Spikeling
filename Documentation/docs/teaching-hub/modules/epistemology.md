# Epistemology and scientific reasoning

!!! info "Curriculum status"
    EPI-01–04 are source-reviewed pilot seminar specifications with constructed evidence cases and an independent numerical exercise. Learner/instructor pilots, released teaching cards, scoring rubrics and answer guidance remain pending.

[Return to the module catalogue](index.md)


**Family source cluster:** \[T1 Ch.1; O1 Model Types; O7; R4\]

## EPI-01 — Observation, measurement and inference { #epi-01 }

| Element | Specification |
| --- | --- |
| Concept | Observation, instrumentation, model state and inference are distinct evidence layers. |
| Audience | Advanced school to doctoral; groups of 4–12; FND-02 and DAT-02. |
| Logistics | 45 min; optional board or emulator; prepared trace/claim cards; no new acquisition required. |
| Mode / stages | Conceptual seminar; stages 1–3, 10–12. |
| Relationship | 7 — Conceptual analogy; 5 — Recorded-dataset analysis. |

**Learning outcomes.** Identify the origin and units of a signal, distinguish a recorded value from the quantity it represents, reconstruct the transformation chain, and rewrite a claim at the level supported by its evidence.

| Time | Activity |
| ---: | --- |
| 0–10 min | Annotate a CC trace: requested input, observed total model drive, reported Vm and event detection. |
| 10–25 min | Classify the example evidence cards below; identify the source, transformation and observation clock. |
| 25–35 min | Compare an imaging or extracellular trace with the electrical representation; identify at least two assumptions. |
| 35–45 min | Exchange annotations, correct one overclaim, and identify an observation that would discriminate alternative interpretations. |

Use [CSV format](../../data-analysis/csv-format.md), [Controls and I/O](../../user-guide/controls-and-io.md), [Spike detection](../../data-analysis/spike-detection.md), [Fluorescence imaging simulation](../../user-guide/fluorescence-imaging-sim.md) and [Extracellular analysis](../../data-analysis/extracellular-analysis.md). The instructor may use a locally reviewed recording or the following printed case cards; no validated teaching recording is assumed to be available. Retain the evidence type even if students recognise the expected qualitative shape.

| Case card | What is actually supplied | What is not established |
| --- | --- | --- |
| Patch command +5 a.u. in CC | Requested model input; check ownership and effective settings | Injected biological current in nA |
| `Spikeling Vm (mV)` | Reported model voltage sample | Intracellular electrode measurement or independent membrane potential |
| Physical DAC measurement | Instrument reading in volts at a verified connector; a representation of model Vm | Model voltage accuracy without the transfer function and uncertainty |
| `Trigger` | Protocol marker | An action potential or measured delivered stimulus onset |
| Offline upward Vm crossing | Algorithmic event at a sample time | Necessarily one numerical reset or a biological spike |
| `Calcium event 1` | Event input to the imaging forward model, with source-dependent provenance | Independent biological spike truth or calcium influx |
| `Ca1 (uM)` | Simulated calcium state | Measured intracellular calcium concentration |
| `F1 (a.u.)` in the frame table | Independent simulated optical observation | A movie pixel from a physical camera or a segmented biological ROI |
| E1–E4 processed contact samples | Synthetic broadband transformed by a reference/filter recipe | Unprocessed electrode recordings from tissue |
| Grouped extracellular detections | Temporal grouping of contact crossings | Number of identified neurons or sorted units |

Separate **origin** (physical instrument, source model, command, derived estimate) from **representation** (saved sample, encoding, view or statistic). An electronic measurement can be direct with respect to connector voltage and indirect with respect to the model variable. A saved simulated optical frame is an observation of the simulation, not of a biological cell. Native event evidence, inferred waveform launches, contact detections and imaging driving events have distinct definitions. Do not equate the nominal model clock with elapsed wall time or assume a complete serial capture from regular timestamps. See EPH-04 before making quantitative timing claims.

**Learner artefact.** For six or more cards, record `claim | source and version | variable and unit | clock | transformation | observation/inference | needed verification`. Draw the chain from command to representation to analysis, then identify one uncertain link. For school groups, use three colour-coded categories (command, simulated behaviour, inferred result) and discuss the physical output separately. For advanced groups, annotate the sidecar and identify an unavailable native-event reference without substituting a zero.

**Assessment.** A satisfactory annotation identifies the recorded quantity and its origin, preserves units, and separates an observed sample from its biological interpretation. Ask why the same trace can be analysed with two detector thresholds without changing the source behaviour.

**Sources / connections / priority.** Sources: \[T1 Ch.1; O1 Model Types; O7; R4\]. Follow-ons: EPI-02, IMG-05, EXT-05. Core module. Boundary: a clean plot does not collapse distinctions between direct and indirect variables.

## EPI-02 — Model validity, analogy and underdetermination { #epi-02 }

| Element | Specification |
| --- | --- |
| Concept | Agreement with selected observations does not identify a unique model or mechanism. |
| Audience | Advanced undergraduate to doctoral; groups of 4–12; FND-02 and CMP-01. |
| Logistics | 60 min; optional source demonstration; calculator or standard-library Python; constructed case cards. |
| Mode / stages | Epistemological seminar; stages 1–3, 10–12. |
| Relationship | 7 — Conceptual analogy; 8 — External computational comparison. |

**Learning outcomes.** State a model's intended domain; distinguish calibration, numerical verification, prediction and biological validation; identify an underdetermined parameter or mechanism; propose a held-out test whose predicted outcomes differ.

| Time | Activity |
| ---: | --- |
| 0–10 min | Discuss whether similar spike patterns require the same ionic mechanism. |
| 10–25 min | Fit two deliberately simplified response models to the same calibration observation. |
| 25–40 min | Predict a separate input level, consider measurement uncertainty and reveal the constructed evaluation value. |
| 40–50 min | Compare the validity domains below and design a discriminating experiment for a chosen Spikeling module. |
| 50–60 min | Peer-review the prediction and write a bounded conclusion. |

### Independent numerical teaching case

Suppose a dimensionless input $x$ produces a response increment $y$ in Hz. A linear model $y_L=ax$ and a saturating model $y_S=Mx/(K+x)$ both predict 10 Hz at $x=1$ and zero at $x=0$. Choose $a=10$, $K=1$, $M=20$ before evaluation. These are constructed phenomenological models, **not** an Izhikevich solver or fitted Spikeling data. A second nonzero level is required even to begin discriminating their shapes. In this example the evaluation observation at $x=2$ is constructed as 13.5 Hz, with a predeclared absolute discrepancy criterion of 1 Hz (illustrative, not a measured uncertainty bound).

```python
from math import isclose

def linear(x):
    return 10*x

def saturating(x):
    return 20*x/(1+x)

assert all(linear(x) == saturating(x) for x in (0, 1))
observed = 13.5
predictions = [linear(2), saturating(2)]
errors = [abs(p-observed) for p in predictions]
assert isclose(predictions[1], 40/3)
assert [e <= 1 for e in errors] == [False, True]
print(predictions, errors)
```

The held-out predictions are 20 and 13.333 Hz, with absolute discrepancies 6.5 and 0.167 Hz. The second model meets the constructed criterion; this does not prove a saturating biological mechanism or exclude all other functions. A different noise model, sampled range or decision threshold can change the conclusion. Do not fit $K$ on the revealed observation and still call the test held out. Compare with [CMP-09](computational-neuroscience.md#cmp-09), where different parameter sets can fit the same selected firing feature. A similar firing count is not evidence that the whole voltage trajectory, recovery state or biological mechanism agrees.

| Analogy / intended domain | Useful prediction or observation | What additional evidence would be required? |
| --- | --- | --- |
| Izhikevich neuron | Firing pattern under a declared current and parameter set | Independent model/biological data and model comparison for mechanistic claims |
| Numerical voltage clamp | Response to a commanded model voltage under declared solver/access settings | Calibrated biological voltage-clamp recordings for actual membrane-current claims |
| Photodiode transduction | Signed change in model drive as illumination changes | Radiometric and biological sensory measurements for receptor mechanisms |
| Imaging forward model | Calcium and fluorescence response under chosen kernel and GECI parameters | Actual indicator and optical validation, including conditions and uncertainties |
| Extracellular template projection | Relative contact amplitudes for a declared synthetic geometry | Validated tissue/field model and real measurement evidence for physical extracellular predictions |

**Learner artefact.** State the target phenomenon, competing models, shared observations, held-out manipulation, predicted measurable differences, uncertainty or resolution required and the conclusion for each possible outcome. Include at least one result that would fail to discriminate. Use compatible backend settings and the [experimental protocol standard](../../experiments/index.md#experimental-protocol-standard) for a proposed physical test; do not make a parameter-fit exercise a hardware calibration claim.

**Assessment.** Accept different candidate explanations if the proposed measurement could distinguish them and the limitations are explicit. Ask whether two curves matching at all tested points must match outside the tested range (no such guarantee follows). An apparent contradiction can reflect numerical implementation, measurement pipeline or experimental design rather than a unique biological cause.

**Sources / connections / priority.** Sources: \[T1 Ch.1; O1 Model Types; O7; R4\]. Follow-ons: CMP-09, EPI-03. Core module. Boundary: phenomenological success cannot identify a biological mechanism.

## EPI-03 — Causality, falsification and negative results { #epi-03 }

| Element | Specification |
| --- | --- |
| Concept | Interventions and controls can discriminate causal explanations within the implemented model; correlation alone cannot. |
| Audience | Master's/doctoral methods; groups of 4–12; MET-03 and STA-02. |
| Logistics | 60 min; conceptual case cards or reviewed network recording; optional compatible board station; no reciprocal loop assumed in the emulator. |
| Mode / stages | Conceptual/methodology seminar; stages 1–3, 10–12. |
| Relationship | 7 — Conceptual analogy; 5 — Recorded-dataset analysis. |

**Learning outcomes.** Formulate alternative causal graphs, choose an intervention and matched control, distinguish a contrary result from an invalid measurement, and state what a negative result can constrain at a specified resolution.

| Time | Activity |
| ---: | --- |
| 0–15 min | Compare a direct A→B hypothesis with a common-driver explanation; identify observable and hidden variables. |
| 15–30 min | Calculate paired contrasts on the constructed table; compare with the lag example in DAT-07. |
| 30–45 min | Design a falsifying intervention and predeclare inclusion, timing, recovery and endpoint rules. |
| 45–60 min | Classify four possible outcomes; exchange protocols and write a restrained causal conclusion. |

### Constructed intervention case

Two model neurons exhibit correlated activity when a common stimulus changes. Candidate explanations include an A→B link, a shared input to A and B, or both. The following **artificial** response table illustrates a controlled comparison with the same shared drive, fixed observation duration and the A→B link disabled or enabled. Numbers are B's event counts during a complete 1000 ms window (numerically equal to Hz); they are not results of a board experiment.

| Shared input | A→B disabled | A→B enabled | Enabled minus disabled |
| --- | ---: | ---: | ---: |
| Low | 10 | 12 | +2 |
| High | 20 | 22 | +2 |

The common-input contrast at fixed link is +10 Hz; the link contrast at fixed shared input is +2 Hz. The difference of link contrasts is zero in this additive construction. Comparing only the enabled/high condition against disabled/low would conflate the two manipulations (+12 Hz). This table has no sampling error model and no evidence of population significance. It illustrates the design logic, not the actual magnitude or additivity of a Spikeling synapse. A stronger intervention can change the upstream waveform or other downstream input histories, so monitor A's activity, actual coupling and other drives. A zero-gain intervention tests the declared link contribution; it is not identical to removing all physical or common inputs.

Read [NET-01 and NET-06](networks.md), [DAT-07](data-analysis.md#dat-07) and [MET-03](experimental-methodology.md#met-03). DAT-07 demonstrates that a common driver can generate a delayed correlation without direct coupling. Where real acquisition is planned, verify source topology and control ownership, use fixed signed gain and matched input history, and validate the event definitions and timing with EPH-04. Use physical boards for supported reciprocal motifs, not an assumed recurrent emulator network. Estimate rates on each valid clock; precise cross-board lag requires a verified common timebase. For a workshop without suitable data, the artificial table and protocol design are sufficient to teach the distinction, not to accept a network experiment.

| Possible result after a locked test | Interpretation and next step |
| --- | --- |
| Valid positive contrast in predicted direction | Compatible with the specified link contribution under those settings; examine alternative effects of the intervention. |
| Valid contrary contrast | Retain and report; challenges the directional prediction in the tested domain. |
| Valid near-zero contrast | No resolved effect at the observed precision; report interval and predefined smallest relevant effect. A non-significant result alone does not demonstrate equivalence. |
| Input delivery, recovery or timing invalid | Measurement unavailable for the claim; log the failure and repair the protocol independently of the response direction. |

A strong prediction may be falsifiable only jointly with its measurement and auxiliary assumptions. Specify in advance what evidence would count against it; do not redefine the endpoint or delete a contrary result after inspection. If proposing an equivalence conclusion, justify a meaningful margin and a suitable interval/test in advance (STA-03, STA-04 and STA-06); this case does not perform an equivalence test. Distinguish an observed null from lack of observation, and don't infer direct connectivity from temporal precedence alone.

**Learner artefact.** Provide a claim-evidence table and diagram with nodes for A, B, common input, intended link and measurement pipeline. State the manipulation, control, primary endpoint, observation window, paired experimental unit, exclusion criteria, planned contrast, uncertainty and four outcome interpretations. Identify one control that would expose a false inference. Include the number of attempted and eligible runs if using recorded data.

**Assessment.** The protocol must allow a contrary outcome, hold the common input fixed while changing the link, and distinguish scientific contradiction from technical failure. A causal conclusion about a model intervention does not transfer automatically to a biological network.

**Sources / connections / priority.** Sources: \[T1 Ch.1; O1 Model Types; O7; R4\]. Follow-on: EPI-04. Advanced specialised module. Boundary: statistical association and temporal precedence alone do not establish causality.

## EPI-04 — Open hardware, transparency and responsible communication { #epi-04 }

| Element | Specification |
| --- | --- |
| Concept | Openness enables inspection, reuse and critique; it does not certify performance. |
| Audience | Undergraduate to educator; groups of 4–12; MET-06 and EPI-01. |
| Logistics | 45 min; documentation and case cards; optional shared annotation board; no new hardware required. |
| Mode / stages | Seminar/workshop; stages 1–3, 10–12. |
| Relationship | 7 — Conceptual analogy; 5 — Recorded-dataset analysis. |

**Learning outcomes.** Trace a claim to versioned hardware, code, recording and analysis; distinguish evidence maturity and reproducibility from accuracy; check permission and attribution for reuse; communicate a bounded finding to technical and public audiences.

| Time | Activity |
| ---: | --- |
| 0–10 min | Read the claim and identify the intended audience; label its evidence level. |
| 10–25 min | Audit the provenance using the checklist below; list evidence missing from the package. |
| 25–35 min | Rewrite the claim twice (technical and public). |
| 35–45 min | Peer-review whether an independent reader could reproduce the observation and whether the rewritten claim exceeds the evidence. |

Use [MET-06](experimental-methodology.md#met-06), [experimental acceptance and release gates](../experimental-acceptance.md), [scope and evidence](../scope-and-evidence.md) and [recording formats](../../data-analysis/csv-format.md). The older curriculum architecture contains historical capability statements; verify the installed revision and the applicable reviewed user guide or protocol before making current capability claims. In particular do not infer absent or present features from an older architecture description alone. The acceptance register distinguishes source review, numerical reference, production regression, emulator pilot, hardware pilot and teaching release. Retain those distinctions rather than labelling all checks as validated.

| Audit item | Evidence to retain or request |
| --- | --- |
| Hardware | Revision, board identifier (non-personal), applicable schematics/BOM revision, compatible connections, actual instrument/reference if used |
| Software and firmware | Release/commit, parameters, effective ownership, source backend, environment and relevant known limitations |
| Protocol | Question, controls, stimulus, planned endpoints, timebase and recovery rules |
| Acquisition | Original complete recording set, hashes where supplied, event provenance, exclusions and observation coverage |
| Analysis | Script or GUI recipe, dependency versions, versioned derivatives, output comparison and rerun instructions |
| Evidence level | Actual checks, dates, status, deviations and unresolved blockers; not just repository availability |
| Permission and attribution | Applicable licence for each hardware, firmware, software, data and teaching resource; attribution and redistribution conditions; privacy/consent for workshop records |
| Claim | Observed outcome, units and domain, uncertainty, limitations and what remains untested |

Do not assume the same licence applies to every file or third-party dataset. Inspect the licence at the revision and path being reused; if unclear, mark reuse permission unresolved. A public repository does not imply unrestricted redistribution, safe electrical operation, calibration or validated classroom suitability. FAIR metadata and accessibility do not require publication of sensitive learner information. Share only necessary, authorised, appropriately de-identified material; use anonymous station identifiers instead of learner names in teaching recordings and reports.

### Claim-editing cards (constructed examples)

| Unsupported claim | Bounded alternative, assuming the stated evidence exists |
| --- | --- |
| The board recorded a real neuron. | A physical Spikeling ran a neuronal model; the saved trace represents its model voltage. |
| The simulator proved which ion channel caused adaptation. | The tested parameter set generated a decrease in model firing rate under the specified drive and windows; channel identity was not measured. |
| Our imaging algorithm found every spike in living tissue. | On the declared held-out synthetic recording, the inference matched the reported fraction of eligible calcium-driving reference events at the stated tolerance. No biological validation was performed. |
| The project is open-source, therefore its timing is accurate. | The implementation can be inspected; timing accuracy and completeness still require the appropriate validation for the installed source. |

For a real claim include the actual numbers and evidence IDs rather than copying the conditional examples as results. A technical statement should specify the source, event definition, comparator, units and uncertainty; a public summary may simplify jargon but must preserve simulation versus measurement, the domain of the result, and any important unresolved limitation. Neither should imply endorsement by a collaborator without supporting evidence. If only a synthetic calculation was executed, use that evidence level explicitly. Responsible communication includes negative and indeterminate results, not just successful demonstrations.

**Learner artefact.** Submit a completed open-method audit, a technical paragraph, a 30-second public explanation and a list of missing evidence preventing stronger claims. Attach the applicable file identities or mark them unavailable. Peer review checks whether the conclusion could be reconstructed without assuming proprietary information or access to the original instructor. For educator groups, adapt the public explanation to OSC-01 and OSC-02 without removing the simulation boundary.

**Assessment.** A satisfactory submission preserves provenance, distinction between model and biological evidence, reuse conditions, and outstanding acceptance status. Ask why releasing source code helps reproduce an analysis but cannot replace testing the actual hardware and recording chain.

**Sources / connections / priority.** Sources: \[T1 Ch.1; O1 Model Types; O7; R4\]. Follow-on: OSC-02. Core module. Boundary: open-source status is not itself evidence of accuracy, safety or biological validity.

## Family pilot acceptance

The four seminar specifications and the constructed examples are ready for instructor pilots, not yet validated classroom resources. Use the status and evidence conventions in the [experimental acceptance register](../experimental-acceptance.md). Numerical exercises alone cannot satisfy a learner or instructor pilot criterion.

| ID | Pilot acceptance evidence |
| --- | --- |
| EPI-P01 | Learner distinguishes requested command, reported model state, physical connector reading and inferred event with correct units/provenance. |
| EPI-P02 | Learner reconstructs the optical or extracellular observation pipeline and identifies a non-biological reference event. |
| EPI-P03 | Competing models agree on calibration and make discriminable held-out predictions; learner does not claim unique mechanism from fit. |
| EPI-P04 | Proposed link intervention controls common drive and identifies timing/ownership checks and an alternative explanation. |
| EPI-P05 | Contrary, near-zero and invalid results are reported distinctly with predeclared decision rules. |
| EPI-P06 | Reproducibility and permission audit identifies missing versions, records, acceptance evidence or applicable licensing rather than inventing them. |
| EPI-P07 | Technical and outreach explanations retain the simulation boundary, actual evidence level and limitations; independent instructor reviews the artefacts and logs deviations. |

All learner/instructor checks remain NOT TESTED until actual pilot evidence is recorded. The numerical case is independently executable; it is not a new production software test, calibration or experimental result. Printable cards, released scoring rubric and instructor answer guidance still require development and classroom review.
