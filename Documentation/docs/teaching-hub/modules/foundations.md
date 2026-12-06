# Foundations and orientation

!!! info "Curriculum status — D8B.1"
    These four modules now include proposed teaching activities, learner evidence and formative assessment guidance. Their operational guidance is linked to the source-reviewed D7 practicals and technical reference pages; no new classroom, board or emulator pilot is claimed. The durations exclude installation and equipment preparation. See [Development status](../development-status.md) and [Experimental acceptance](../experimental-acceptance.md) before teaching.

[Return to the module catalogue](index.md)

**Family source cluster:** \[T1, T2, T3, T4, G1\]

## Shared preparation and progression

Prepare stations using [Classroom setup](../classroom-setup.md), [First experiment](../../quickstart/first-experiment.md) and the [experimental protocol standard](../../experiments/index.md#experimental-protocol-standard). For GUI activities, use a compatible V3 board or the Neuron Emulator; record the actual hardware, firmware and software versions and pilot older boards separately. No external signal cables are required for the core sequence. Begin in CC with a known preset and controlled inputs; verify the active state and ownership of each control, especially when transferring control between the GUI and physical knobs. Stop recording before changing source or mode, and return the input to neutral before disconnecting. Use the instructor's tested settings, not a purported universal threshold.

| Module | Main learner artefact | Reuse |
| --- | --- | --- |
| FND-01 | Observation sheet and evidence-based claim | FND-02/03 and NPH-02 |
| FND-02 | Three-layer representation map | FND-04, EPI-01 and CMP-01 |
| FND-03 | Annotated input–response chain | NPH-03, DAT-02 and MET-02 |
| FND-04 | Variable dictionary and recording audit | EPH-03/04, DAT-01 and MET-02 |

Use the visual indicator or trace as an observation, not as a substitute for a calibrated measurement. Offer visual and written alternatives to sound and colour-based cues. Rotate operator, observer and recorder roles. When hardware or a recording fails, a separately labelled, instructor-reviewed example may support conceptual discussion; do not mark the missing acquisition outcome as demonstrated. For quantitative timing, complete the [EPH-04 gateway](electrophysiology.md#eph-04) first. Preserve raw CSVs and matching metadata sidecars where available, with annotations in separate learner files.

## FND-01 — First contact: make a neuron respond { #fnd-01 }

| **Concept / theme**        | A neuron model converts controllable input into observable voltage and spike events.                                                     |
|----------------------------|------------------------------------------------------------------------------------------------------------------------------------------|
| **Audience / context**     | Outreach, school or first-year university. Public demonstration, school class, university orientation. Prior modules: None.              |
| **Logistics**              | 30 min; 2–6 learners; boards: 1; software: GUI optional; prepared dataset: No. Equipment: Board, laptop optional, light source optional. |
| **Mode / stages**          | Exploratory board activity. Stages: 1 Explore; 2 Observe; 3 Question; 10 Interpret; 11 Limit; 12 Communicate.                            |
| **Spikeling relationship** | 1 — Direct physical implementation; 2 — Direct board + GUI                                                                               |

**Learning outcomes.** By the end, learners can:

- Predict and compare the direction of the Vm response to negative and positive direct current commands in CC.
- Identify a reference, manipulated variable, response and at least three controlled settings.
- Distinguish a subthreshold voltage response from a visible model spike, and document a repeat or an unexpected result.
- Support one bounded claim with an annotated observation, explaining why the model spike is not a full biological action potential.

**Teaching activity (30 min).** Use [Lab 01 — Getting started](../lab-handouts/lab-01-getting-started.md) as the student worksheet; the module is the instructor's delivery and evidence guide, not a second protocol.

1. **Predict and prepare (5 min).** Identify Patch as the direct CC command and Vm/spike observations as responses. Establish the quiet reference using the worksheet. Ask each group to record its prediction before changing a setting.
2. **Explore (15 min).** Compare negative, small positive and stronger positive drive, returning to the reference between conditions. Keep the preset, speed and other inputs fixed. Choose supported levels through a local pilot; a positive command need not produce a spike. For the board-only variant, observe available indicators, use relative knob positions and avoid inferring numeric Vm or current. For the GUI variant, record actual displayed commands and retain the reference and repeat as specified in the worksheet.
3. **Interpret (10 min).** Mark a trace or observation sheet with the tested conditions and compare the prediction to the evidence. Report whether a repeated condition gave a comparable response and whether the reference recovered. Restore neutral drive.

**Learner evidence and formative assessment.**

| Evidence to submit | Instructor check |
| --- | --- |
| Prediction and condition log | One deliberate intervention; relevant inputs and preset controlled or limitations noted |
| Annotated observation sheet or saved trace | Reference and both signs distinguished; no invented numeric values for board-only observations |
| Repeat and short claim | Claim agrees with observed data, including silent or unexpected responses |

Ask: Does every positive command evoke a spike? Why can a quiet model respond without spiking? What can an LED or buzzer establish, and what cannot it measure? The target answer is that threshold depends on the state and configuration; indicators provide model-activity cues, not biological waveform measurements. Board-only learners may answer the subthreshold question conceptually rather than claim they measured Vm.

**Inputs → outputs.** The worksheet and station configuration yield an annotated observation sheet and evidence-based claim, plus a CSV/sidecar for the GUI variant. Reuse these artefacts in FND-02 and FND-03. Do not assign a rate or latency from an unverified wall-clock interval.

**Sources / connections / priority.** Sources: \[T1, T2, T3, T4, G1\]. Natural follow-ons: FND-02, FND-03, NPH-02. Development priority: Core module. Boundary: A model spike is not a full biological action potential.

## FND-02 — Neuron, model and instrument { #fnd-02 }

| **Concept / theme**        | Students distinguish the biological neuron, the Izhikevich-style model, and the electronic instrument that runs and displays it.       |
|----------------------------|----------------------------------------------------------------------------------------------------------------------------------------|
| **Audience / context**     | Outreach, school or first-year university. Formal practical, workshop or modular course. Prior modules: FND-01 helpful.                |
| **Logistics**              | 45 min; 2–6 learners; boards: 1; software: GUI optional; prepared dataset: No. Equipment: Standard USB cable; worksheet/protocol card. |
| **Mode / stages**          | Methodology exercise. Stages: 1 Explore; 2 Observe; 3 Question; 10 Interpret; 11 Limit; 12 Communicate.                                |
| **Spikeling relationship** | 7 — Conceptual analogy; 2 — Direct board + GUI                                                                                         |

**Learning outcomes.** By the end, learners can:

- Distinguish biological phenomena, mathematical state variables and electronic/software representations.
- Classify at least six examples from the board or GUI and explain one mapping between levels.
- Separate observations from implementation knowledge and biological inference.
- Explain why agreement between two model displays does not establish biological validity.

**Teaching activity (45 min).** Use the FND-01 observation sheet or a labelled instructor example and [Concepts](../../user-guide/concepts.md). Prepare a board or emulator and a set of representation cards using the examples below.

1. **Classify (10 min).** Sort cards into biological referents, numerical model and instrument/representation. Allow a card to span two levels if learners explicitly label the mapping (for example, GUI Vm is a display of a numerical state).
2. **Inspect (15 min).** Change a direct CC command with other inputs held fixed; compare the response on the trace and available board indicators. Discuss the difference between the value computed and the electrical or graphical means used to communicate it. If switching indicators is supported, it may change the display without changing the model; check rather than assume this from appearance alone.
3. **Map (10 min).** Draw the relationships among biological concepts, model variables and hardware/software. Label observed links and links justified by the implementation reference separately.
4. **Evaluate (10 min).** Exchange maps and challenge one unsupported equivalence. Rewrite an overclaim as a statement supported by the actual observation.

| Biological referent | Numerical model | Instrument or representation |
| --- | --- | --- |
| Membrane potential | Computed Vm | GUI trace or encoded analogue output |
| Injected current | Signed CC model command (a.u.) | Patch knob or GUI slider |
| Action potential | Model threshold/reset event | Spike indicator, digital output or recorded Vm feature |
| Recovery processes | Izhikevich recovery variable and parameters | Computed state; not a literal ion channel or necessarily a displayed channel |

The mappings are pedagogical, not claims that the three columns are physically interchangeable. In an emulator-only variant, label physical outputs as described by documentation rather than observed.

**Learner evidence and formative assessment.** Submit a three-layer representation map with six labelled examples, at least one observation and one explicit limitation. Ask whether the potentiometer injects calibrated current into a biological cell, whether an LED is an axon and what experiment would be needed to compare a prediction with biological data. Expected reasoning: controls alter model inputs; displays encode model outputs; biological validity requires independent evidence. Accept alternative classifications when the mapping and provenance are clear.

**Inputs → outputs.** The FND-01 evidence and the model/controls references yield a three-layer representation map. Reuse it in FND-04 and annotate it with units, observable channels and the unavailable variables.

**Sources / connections / priority.** Sources: \[T1, T2, T3, T4, G1\]. Natural follow-ons: FND-04, EPI-01, CMP-01. Development priority: Core module. Boundary: No board component should be presented as a literal ion channel, dendrite or patch electrode.

## FND-03 — The stimulus–response chain { #fnd-03 }

| **Concept / theme**        | A controlled stimulus passes through input, model state, threshold/reset and output stages.                                            |
|----------------------------|----------------------------------------------------------------------------------------------------------------------------------------|
| **Audience / context**     | Outreach, school or first-year university. Formal practical, workshop or modular course. Prior modules: FND-01.                        |
| **Logistics**              | 30 min; 2–6 learners; boards: 1; software: GUI optional; prepared dataset: No. Equipment: Standard USB cable; worksheet/protocol card. |
| **Mode / stages**          | Guided exploration. Stages: 1 Explore; 2 Observe; 3 Question; 10 Interpret; 11 Limit; 12 Communicate.                                  |
| **Spikeling relationship** | 1 — Direct physical implementation; 2 — Direct board + GUI; 7 — Conceptual analogy                                                     |

**Learning outcomes.** By the end, learners can:

- Draw a causal hypothesis linking a controlled input, model drive, state evolution, threshold/reset and observable outputs.
- Compare a neutral command with a nonzero command and identify which part of the chain was observed rather than inferred.
- Explain why the stimulus, Trigger, inferred spike and physical output pulse are different quantities.
- Identify one possible alternative explanation and propose a control for it.

**Teaching activity (30 min).** Reuse the direct Patch CC observations in FND-01 or [Lab 0 — Signed current injection](../../experiments/patch-clamp-style-labs.md#lab-0-warm-up-finding-threshold-current-clamp-intuition). Review [Controls and I/O](../../user-guide/controls-and-io.md) before discussing external routes; no loopback is needed for this activity.

1. **Predict (5 min).** Sketch a chain from the Patch command to total drive, Vm, model spike event and a display or physical output. Mark the anticipated direction of change.
2. **Test (10 min).** Compare a settled neutral reference with a positive command, and then a return to neutral, while holding other inputs and preset constant. Repeat if time allows. In the GUI variant inspect total current and Vm; log the manual command. In the board-only variant compare observable indicators without claiming to measure the internal current or voltage.
3. **Annotate (10 min).** Label each node as commanded, recorded/observed, implementation-derived or not available. Mark the threshold/reset process as part of the model, not an independently measured biological event. In a direct Patch activity the Stimulus and Trigger channels may remain inactive; do not use them to infer the manual command onset.
4. **Challenge (5 min).** Identify a competing explanation (for example an unintended noise or optical contribution), propose a control and restore the reference.

For an optional instructor-led demonstration of the separate optical or electrical stimulus route, follow the applicable cabling procedure in Controls and I/O with compatible hardware and power removed while making connections. Show the difference between the stimulus envelope, encoded electrical or optical output and the resulting input. Do not assume a generic percentage command equals model current, nor that the optical PWM is a dedicated timing marker. The core activity is complete without this extension.

**Learner evidence and formative assessment.** Submit the annotated chain diagram, a condition log and a brief comparison of the neutral and nonzero conditions. Ask: Can an observed Vm change prove that a particular physical digital pulse was emitted? Why might the Stimulus trace be zero while total current changes? What control would distinguish the direct command from a competing input? Credit distinctions between command, observed response and inferred intermediate steps. Quantitative latency is outside the core activity and requires timing and onset evidence.

**Inputs → outputs.** The FND-01 observations and a controls diagram yield a causal-chain diagram with evidence labels and a proposed confound control. Reuse in NPH-03, DAT-02 and MET-02.

**Sources / connections / priority.** Sources: \[T1, T2, T3, T4, G1\]. Natural follow-ons: NPH-03, DAT-02, MET-02. Development priority: Core module. Boundary: Temporal ordering does not by itself establish a biological causal mechanism.

## FND-04 — Signals, variables and units { #fnd-04 }

| **Concept / theme**        | Analogue, digital, model and metadata variables require different interpretation.                                                      |
|----------------------------|----------------------------------------------------------------------------------------------------------------------------------------|
| **Audience / context**     | Outreach, school or first-year university. Formal practical, workshop or modular course. Prior modules: FND-01.                        |
| **Logistics**              | 45 min; 2–6 learners; boards: 1; software: GUI or read-only viewer for standard activity; recording or printed excerpt from FND-01. Equipment: worksheet. |
| **Mode / stages**          | Instructor-led practical. Stages: 1 Explore; 2 Observe; 3 Question; 10 Interpret; 11 Limit; 12 Communicate.                            |
| **Spikeling relationship** | 1 — Direct physical implementation; 2 — Direct board + GUI; 7 — Conceptual analogy                                                     |

**Learning outcomes.** By the end, learners can:

- Classify analogue voltage representations, digital events, numerical variables, protocol markers and metadata.
- Build a variable dictionary from actual recording headers and identify the units and origin of each field.
- Distinguish the CC current axis from simulated VC current, and distinguish command values from measured/model response values.
- Explain why nominal model time, wall-clock time and GUI refresh are different, and flag missing provenance or unsupported conversions.

**Teaching activity (45 min).** Use a saved CC recording from FND-01 and [CSV format](../../data-analysis/csv-format.md). For the standard activity a computer and recording are needed; a board-only session may use an instructor-provided printed excerpt and connection diagram. Record which variant was delivered.

1. **Inspect (10 min).** Find the physical analogue and digital paths in [Controls and I/O](../../user-guide/controls-and-io.md). Describe each connector's role without probing unknown voltages or assigning a universal electrical range. No external measurement equipment is needed for the core activity.
2. **Read (15 min).** Open the recording in the GUI or a read-only viewer. Identify source, mode, headers and the companion metadata where available. Copy the actual header strings into a variable dictionary, recording unit, origin, role and availability. Keep the original file unchanged.
3. **Compare (10 min).** Contrast the actual CC fields with the documented VC contract. Inspect a short interval of time samples and note the declared or observed model interval if available; do not infer physical sampling continuity from a regular nominal axis. Identify an optional field that is not available in the chosen file.
4. **Audit (10 min).** Annotate the dictionary with one unsupported conversion and one missing or uncertain provenance item. Exchange dictionaries and check that command, observation and marker meanings are not conflated.

| Example header or quantity | Unit / type | Meaning and limit |
| --- | --- | --- |
| `Time (ms)` | model ms | Model time coordinate; not PC wall time or a measured board packet timestamp |
| `Spikeling Vm (mV)` | model mV | Reported main model voltage; not the voltage at a connector |
| `Total Current Input (a.u.)` | CC a.u. | Summed model drive, not necessarily the Patch setting or calibrated nA |
| `Clamp current (nA)` | VC model nA | Interval-mean equivalent-circuit clamp current; distinct CC/VC contracts |
| `Stimulus (%)` | percent | Stimulus scale, not a calibrated current or irradiance |
| `Trigger` | protocol marker | Not a spike counter |
| `Command current (a.u.)` | CC a.u., optional | Emulator Patch plus direct stimulus; not all input contributions |
| `Command voltage (mV)` | model mV, optional | Requested command distinct from actual Vm |
| Axon Tip / Ring | digital indication / analogue encoding | Physical interface; electrical ranges depend on hardware revision and calibration |

Do not invent missing fields, treat absent optional columns as zero or confuse the physical voltage with numerical Vm. If a board has no source event field, any spike count derived from Vm must state the detector used. For a quantitative timing extension use EPH-04 rather than the GUI update frequency or stopwatch alone. An instructor may show a separately verified oscilloscope observation, but must document the board revision and safe signal reference; it is not required for this module.

**Learner evidence and formative assessment.** Submit the variable dictionary (at least time, Vm, main current, stimulus and Trigger), source/mode, sidecar status, one optional-field observation and one prohibited interpretation. Ask: Is a CC value of 10 a.u. equal to 10 nA? Is Trigger a spike? Does a 0.1 ms spacing in an illustrative model CSV establish a lossless physical recording? Expected reasoning: no in each case without a separate justified measurement/definition; distinguish the nominal time coordinate from acquisition integrity. A printed excerpt may establish vocabulary, but not the learner's ability to import and validate a recording.

**Inputs → outputs.** The FND-01 file or explicitly labelled example and the FND-02 map yield a variable dictionary and units/meaning table for EPH-03/04, DAT-01 and MET-02. Carry forward source, revision, clamp mode and known limitations with the dictionary.

**Sources / connections / priority.** Sources: \[T1, T2, T3, T4, G1\]. Natural follow-ons: EPH-03, DAT-01, MET-02. Development priority: Core module. Boundary: CC model drive remains in a.u.; equivalent-circuit VC reports model current in nA, not calibrated biological current.

## Family pilot acceptance

The proposed activities above are drafts linked to reviewed technical documentation and a source-reviewed FND-01 worksheet. The following checks are pending. Record the delivery variant, versions, station configuration, actual duration, learner artefacts and deviations. Do not infer completion of a GUI outcome from a board-only or printed fallback.

| ID | Evidence for local pilot | Status |
| --- | --- | --- |
| FND-P01 | FND-01 reference and signed responses, repeat, neutral restoration, observation/recording and claim | Pending |
| FND-P02 | Six-example representation map and corrected overclaim | Pending |
| FND-P03 | Annotated command-to-output chain with evidence labels and alternative explanation | Pending |
| FND-P04 | Correctly identified recording fields, units, mode, metadata availability and timebase limitation | Pending |
| FND-P05 | Instructor timing, accessibility, station preparation, fallback use and unresolved misconceptions documented | Pending |

Run the core activities locally with the intended hardware or emulator before classroom delivery. A pilot of one variant does not validate all variants or all 80 curriculum modules. Retain the learner evidence and a separate instructor review before advancing the resource status.
