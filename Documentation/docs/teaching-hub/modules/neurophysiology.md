# Neurophysiology

!!! info "Curriculum status — D8C.2"
    NPH-01–07 contain proposed teaching activities with measurable outcomes, learner evidence and formative assessment. Their operational guidance is linked to the source-reviewed D7 resources; no new board, emulator or classroom pilot is claimed. See [Development status](../development-status.md) and [Experimental acceptance](../experimental-acceptance.md).

[Return to the module catalogue](index.md)


**Family source cluster:** \[T1 Chs.1,3,7–9; T2 Chs.9–10; T3 Chs.3–4; T4 Chs.2–3; G2–G4\]

## Shared preparation for NPH-01–07

Prepare stations using [Classroom setup](../classroom-setup.md), [Foundations](foundations.md) and the [experimental protocol standard](../../experiments/index.md#experimental-protocol-standard). For the quantitative route use a compatible V3 board or Neuron Emulator; pilot older hardware separately. Record hardware, firmware and GUI versions, source, preset and settings. Complete the [EPH-04 timing gateway](electrophysiology.md#eph-04) before interpreting timed windows, rates or latency. Nominal model timestamps do not prove uninterrupted acquisition or physical synchronisation.

Begin in CC; verify effective Patch ownership, noise, photogain, synaptic drive, stimulus route and virtual drug state. Set unrelated drives explicitly to neutral and confirm the observed total current. Disconnect unnecessary signal cables with boards unpowered; NPH-03–06 scheduled hardware current stimulation requires the verified compatible Stimulus Output → Current-In connection described in the linked protocol. Keep speed and backend fixed within comparisons, preserve raw CSVs and matching metadata where available, and restore neutral input after recording. Do not mix CC and VC data or treat a GUI setpoint as proof of delivery.

| Module | Artefact inherited or produced | Next use |
| --- | --- | --- |
| NPH-01 | FND variable dictionary → baseline table and stability rule | NPH-02, DAT-02 |
| NPH-02 | Baseline rule → signed voltage response and recovery comparison | NPH-03, EPH-01 |
| NPH-03 | Controlled input route → threshold bracket and eligibility log | NPH-04, STA-02, CMP-05 |
| NPH-04 | Threshold pilot → response curve with trial-level evidence | SEN-02, STA-05, CMP-05 |
| NPH-05 | Threshold and detector evidence → conditional recovery curve and pair log | DAT-04, CMP-03, EPI-02 |
| NPH-06 | Validated timebase and detector → latency, ISI and adaptation feature table | DAT-05, CMP-02, STA-03 |
| NPH-07 | Baseline and trace QC → annotated phenotype atlas and classification rationale | CMP-03, CMP-04, DAT-05 |

The nominal durations exclude installation and preparation. An instructor should preflight settings, recovery, timing and total wall-clock acquisition duration. If a valid recording cannot be collected in class, use a previously reviewed, clearly identified recording with its provenance, if available; otherwise complete the protocol-design and interpretation exercise and mark acquisition pending. No new fallback dataset, notebook or separate answer key is supplied here. Rotate operator, reviewer and recorder roles; offer annotated traces and tabulated values as alternatives to relying on colour, audio or fine motor control.

## NPH-01 — Baseline and resting state { #nph-01 }

| **Concept / theme**        | A stable baseline is an operational reference, not proof of biological resting-potential mechanisms.                                                               |
|----------------------------|--------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **Audience / context**     | First-year undergraduate. Formal practical, workshop or modular course. Prior modules: FND-04, EPH-04 for quantitative timing.                                     |
| **Logistics**              | 45 min; 2–4 per board; boards: 1; software: Spikeling GUI; prepared dataset: No; optional reference trace. Equipment: Standard USB cable; worksheet/protocol card. |
| **Mode / stages**          | Board and GUI experiment. Stages: 1–8, 10–11.                                                                                                                      |
| **Spikeling relationship** | 2 — Direct board + GUI; 3 — Hybrid board + Jupyter                                                                                                                 |

**Learning outcomes.** By the end, learners can:

- Define a baseline by source, preset, input settings, observation interval and a predeclared stability rule.
- Identify whether a recorded reference is quiet and stable, drifting, spontaneously active or invalid, using Vm and total-current evidence.
- Calculate and compare mean model Vm and sample SD for eligible quiet windows; retain spike counts and exclusions separately.
- Explain why zero Patch, a preset `v_rest` value, a quiet trace and a biological resting potential are different concepts.

**Instructor preparation.** Use the reference configuration from [Lab 01](../lab-handouts/lab-01-getting-started.md) and [Lab 0 — signed current injection](../../experiments/patch-clamp-style-labs.md#lab-0-warm-up-finding-threshold-current-clamp-intuition). Pilot two available presets (start with Tonic Spiking) and determine whether each admits a quiet baseline with other drives neutral. Predeclare two equal, non-overlapping late windows and a tolerable change in their means appropriate to the observed resolution; a suggested starting window is 100 model ms, to be tested and extended if required. Do not invent a universal voltage or stability tolerance.

**Activity (45 min).**

| Time | Learner task |
| --- | --- |
| 5 min | Predict whether zero direct command necessarily means constant Vm or zero total current. |
| 10 min | Establish and document a zero-command reference with other pathways neutral; record sufficient settled data and reopen the saved file. |
| 15 min | Compare two reviewed quiet windows and repeat the reference; if time permits change preset in a separate recording and recheck all inputs. |
| 10 min | Apply the same stability and eligibility rules, calculate quiet-window means and sample SD, and record spontaneous events or drift separately. |
| 5 min | Explain one supported observation and one unresolved question; restore neutral input. |

**Learner evidence.** Supply the raw filename and metadata association, actual settings, window boundaries and the stability rule. Use [CSV format](../../data-analysis/csv-format.md) and [Spike detection](../../data-analysis/spike-detection.md). For finite samples in an eligible quiet window, use the arithmetic mean and sample SD (undefined with fewer than two observations); inspect the trend and any gaps. These are sample summaries, not independent biological replicates or uncertainty of the mean. Do not label a spiking-window average as resting potential. A stable nonzero baseline current is not automatically an acquisition error; investigate its origin.

| Preset / trial | Window bounds (model ms) | Mean Vm (mV) / SD (mV) | Total-current evidence | Events / trend | Stable? Reason |
| --- | --- | --- | --- | --- | --- |
| Reference A | | | | | |
| Reference B | | | | | |

**Formative assessment.** Ask why two equal mean voltages can describe different states (e.g. one is drifting or spiking), and what evidence would justify comparison across presets. Accept an explicitly unresolved baseline with a reason; do not reward selecting windows after seeing the desired result. The qualitative alternative is to classify annotated traces without claiming numerical stability or elapsed model time.

**Inputs → outputs.** FND-04 variable dictionary, actual setup record and reference traces → baseline table, stability criterion and an evidence-based statement of limitations.

**Sources / connections / priority.** Sources: \[T1 Chs.1,3,7–9; T2 Chs.9–10; T3 Chs.3–4; T4 Chs.2–3; G2–G4\]. Natural follow-ons: NPH-02, EPH-06, DAT-02. Development priority: Core module. Boundary: The model v_rest parameter and observed equilibrium are not an ion-specific resting membrane potential.

## NPH-02 — Depolarisation and hyperpolarisation { #nph-02 }

| **Concept / theme**        | Signed inputs move model voltage toward or away from spike generation.                                                                                             |
|----------------------------|--------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **Audience / context**     | School to undergraduate. Formal practical, workshop or modular course. Prior modules: FND-01, FND-04.                                                              |
| **Logistics**              | 45 min; 2–4 per board; boards: 1; software: Spikeling GUI; prepared dataset: No; optional reference trace. Equipment: Standard USB cable; worksheet/protocol card. |
| **Mode / stages**          | Guided experiment. Stages: 1–8, 10–11.                                                                                                                             |
| **Spikeling relationship** | 1 — Direct physical implementation; 2 — Direct board + GUI                                                                                                         |

**Learning outcomes.** By the end, learners can:

- Predict the direction of subthreshold Vm changes under small signed CC commands.
- Apply and document matched positive and negative commands while keeping other drives and recovery conditions controlled.
- Calculate late baseline-relative Vm changes and recovery deviations using reviewed windows; distinguish non-spiking and spiking responses.
- Explain why voltage polarity does not identify a biological ionic mechanism or guarantee a particular spike response.

**Instructor preparation.** Reuse [Lab 0 — signed current injection](../../experiments/patch-clamp-style-labs.md#lab-0-warm-up-finding-threshold-current-clamp-intuition), which specifies a complete pilot, proposed small commands and eligibility rules. Pilot both signs with a quiet Tonic Spiking reference before class; keep the final levels within the verified subthreshold interval. The signed Patch scale is a.u., not amperes. Use the same reviewed durations and windows, and extend recovery if necessary.

**Activity (45 min).**

| Time | Learner task |
| --- | --- |
| 5 min | Predict the sign of the late Vm change for each command and sketch an expected recovery. |
| 10 min | Check NPH-01 baseline and pilot a small negative and positive command, returning to zero between conditions. |
| 15 min | Follow Lab 0 for repeated reference–active–recovery recordings at matched magnitudes; log actual settings and order. |
| 10 min | Review windows, calculate signed changes and compare recovery; display comparable traces or separate annotated plateaus. |
| 5 min | Explain asymmetry, any spikes or non-recovery and the model boundary; restore neutral command. |

**Learner evidence.** Supply reviewed raw traces, command log, eligibility decisions and a polarity table. For each eligible subthreshold trial calculate $\Delta V_L=\overline{V}_{\mathrm{late}}-\overline{V}_{\mathrm{baseline}}$ in mV and the corresponding recovery-minus-baseline difference. Lab 0 proposes the final 100 ms of the reference, active and recovery plateaus; use the verified windows and do not silently include the transition or recovery in the active mean. Use comparable windows across signs. Show individual repeats and valid counts; a spike during the intended subthreshold interval is an informative observation but makes that trial ineligible for the subthreshold mean. If precise onset cannot be reconstructed, label the plateaus separately instead of aligning traces to an invented onset. Do not infer membrane resistance in MΩ from a slope in mV/a.u.

| Patch (a.u.) | Trial / windows | Baseline / late Vm (mV) | Change (mV) | Recovery change (mV) | Events / QC |
| ---: | --- | --- | ---: | ---: | --- |
| Negative | | | | | |
| Positive | | | | | |

**Formative assessment.** Ask whether equal-magnitude commands must cause equal and opposite voltage shifts, and why a negative command is not evidence that a specific inhibitory receptor opened. A qualitative board-only or school version compares the direction of observable responses at locally tested settings without quantitative timing or resistance claims; use the GUI or an annotated reference trace to establish voltage direction rather than relying solely on indicators.

**Inputs → outputs.** NPH-01 stability rule and controlled reference → polarity comparison, reviewed voltage traces and recovery evidence for NPH-03/EPH-01.

**Sources / connections / priority.** Sources: \[T1 Chs.1,3,7–9; T2 Chs.9–10; T3 Chs.3–4; T4 Chs.2–3; G2–G4\]. Natural follow-ons: NPH-03, EPH-01, SYN-02. Development priority: Core module. Boundary: Direction is direct model behaviour; ionic basis is not established.

## NPH-03 — Threshold and operational rheobase { #nph-03 }

| **Concept / theme**        | Threshold and rheobase are protocol-dependent operational measurements.                                                                                            |
|----------------------------|--------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **Audience / context**     | Undergraduate. Formal practical, workshop or modular course. Prior modules: NPH-02, MET-02; EPH-04 for timing.                                                     |
| **Logistics**              | 60 min; 2–4 per board; boards: 1; software: Spikeling GUI; prepared dataset: No; optional reference trace. Equipment: Standard USB cable; worksheet/protocol card. |
| **Mode / stages**          | Board + GUI experiment. Stages: 1–8, 10–11.                                                                                                                        |
| **Spikeling relationship** | 2 — Direct board + GUI; 3 — Hybrid board + Jupyter                                                                                                                 |

**Learning outcomes.** By the end, learners can:

- Distinguish the model spike/reset criterion, an offline voltage detector threshold and an input threshold defined by a specific protocol.
- Design a fixed-duration intensity-step series with explicit baseline, recovery, input axis, detector and repeated-trial response criterion.
- Calculate the response fraction using eligible trials and report a tested threshold bracket or an unresolved/censored outcome.
- Explain how duration, initial state and delivery affect the estimate and why a finite-duration threshold is not automatically a rheobase.

**Instructor preparation.** Follow Parts A–B of [Excitability and threshold](../../experiments/excitability-and-threshold.md). Complete NPH-02 and EPH-04; review the detector with [Spike detection](../../data-analysis/spike-detection.md). Pilot a bracket using the D7 starting settings (100 model ms steps, 14–30% screening family, three loops) and adapt only before the final comparison. Use the linked hardware loopback or emulator direct-current route, preserve the stimulus definition, and verify actual delivery. The optional strength–duration series requires additional time and stable current evidence for a classical rheobase/chronaxie fit; do not fit stimulus percentages as constant currents.

**Activity (60 min).**

| Time | Learner task |
| --- | --- |
| 10 min | Define a response (at least one accepted upward crossing in the active half-open window) and predict a transition range. |
| 10 min | Check reference, detector and stimulation route; review the saved intensity-step plan and pilot the level range. |
| 20 min | Record a fixed-duration series with repeated levels, documented order and recovery; verify actual delivery and retain the CSV and protocol. |
| 15 min | Review sweeps, calculate response fractions and report the lowest tested reliable level and lower bracket only if supported. |
| 5 min | Interpret uncertainty, exclusions and limitations; restore neutral input. |

**Learner evidence.** Use the D7 Part B criteria: at least three eligible trials per tested level, all eligible responding for classification as reliably spiking in this introductory deterministic protocol. With $k$ responding trials among $n$ eligible, report $k/n$ (undefined for $n=0$). Valid silent trials count; invalid trials remain in attempted totals with exclusion reasons. Report an interval between the nearest lower non-reliable and lowest reliable tested level only if results support a monotonic transition. If none or all reliably respond, report the corresponding unbracketed result; if missing or non-monotonic outcomes preclude a bracket, show the observations. Report latency only when an onset and crossing are supported, and only for responding trials.

| Duration (model ms) | Input level / unit | Eligible / attempted | Responders | Fraction | Threshold interpretation / exclusions |
| ---: | --- | --- | ---: | ---: | --- |
| | | | | | |

**Formative assessment.** Three eligible silent trials at 16% and three responding at 18% support the tested bracket (16%, 18%] if the monotonicity check holds; this is an invented example. Ask what changes if a trial is invalid, if recovery is insufficient, or if the step is shorter. For an extended session, follow D7 Part B3 at multiple durations and report the longest-duration tested threshold unless a sufficiently supported asymptote can be estimated. A finite tested stimulus percentage is neither a biological current in pA nor evidence for a fixed membrane threshold voltage.

**Inputs → outputs.** NPH-02 polarity and recovery evidence plus a reviewed stimulation route → threshold bracket or explicit unresolved status, trial table and protocol for NPH-04.

**Sources / connections / priority.** Sources: \[T1 Chs.1,3,7–9; T2 Chs.9–10; T3 Chs.3–4; T4 Chs.2–3; G2–G4\]. Natural follow-ons: NPH-04, STA-02, CMP-05. Development priority: Core module. Boundary: Do not report the command as pA or infer a fixed biological threshold voltage.

## NPH-04 — Input–output and firing-rate curve { #nph-04 }

| **Concept / theme**        | Response magnitude can be expressed as an empirical transfer function.                                                                                             |
|----------------------------|--------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **Audience / context**     | Undergraduate. Formal practical, workshop or modular course. Prior modules: NPH-03, DAT-03, EPH-04.                                                                |
| **Logistics**              | 60 min; 2–4 per board; boards: 1; software: Spikeling GUI; prepared dataset: No; optional reference trace. Equipment: Standard USB cable; worksheet/protocol card. |
| **Mode / stages**          | Hybrid board + Jupyter. Stages: 1–8, 10–11.                                                                                                                        |
| **Spikeling relationship** | 2 — Direct board + GUI; 3 — Hybrid board + Jupyter                                                                                                                 |

**Learning outcomes.** By the end, learners can:

- Choose a defensible input axis (stimulus %, stable recorded command a.u., or separately labelled manual Patch setting) and explain its provenance.
- Calculate whole-window firing rate, response fraction and conditional first-spike latency using fixed eligibility and detector rules.
- Construct a response curve showing individual trials, means, sample SD and eligible counts, and calculate a descriptive local slope over an explicitly chosen interval.
- Explain why the resulting curve depends on preset, route, duration and history, and why repeated trials of one model are not biological replicates.

**Instructor preparation.** Use [Lab 02 — F–I curves](../lab-handouts/lab-02-f-i-curves.md) and Part E of [Excitability and threshold](../../experiments/excitability-and-threshold.md). Reuse the NPH-03 threshold pilot. The full D7 comparison of two presets with a 12-level, three-loop, 500 ms step family is a 60–90 min activity after setup and can overrun at slow board speed. For the nominal 60 min slot, pilot a reduced family (e.g. one silent, one transition and three responsive levels where feasible, with three eligible trials per level), use one preset live, and retain the second preset for a longer session or a reviewed reference recording if available. Fix the reduced design before formal acquisition; do not shorten recovery or omit silent trials to meet the timetable. The catalogue's hybrid Jupyter route is an extension; the core analysis uses Neuron Data Analysis, with standalone Python examples linked below rather than an unproduced notebook.

**Activity (60 min core route).**

| Time | Learner task |
| --- | --- |
| 10 min | Review threshold evidence, predict curve shape, choose axis, observation window and eligibility rules. |
| 20 min | Verify actual drive and collect repeated graded inputs at the fixed preset; retain raw files and the stimulus definition. |
| 15 min | Inspect individual steps in Align & Average, confirm timing, delivery and recovery, then export eligible results from Step Summary. |
| 10 min | Plot individual rates and summary values; annotate the observed dynamic range and calculate a local slope where justified. |
| 5 min | Explain an observed response and its limitation; archive evidence and return to neutral. |

**Learner evidence.** Follow the measurement and report tables in Lab 02. For a complete active interval of duration $T$ in model ms with $N$ accepted crossings, calculate $f=1000N/T$ Hz. Retain valid zero rates; invalid trials have undefined rate. For each level report attempted/eligible counts, mean and sample SD (undefined with fewer than two), response fraction and conditional latency with responding count if onset is verified. For the descriptive slope between two distinct tested levels use the difference of mean rates divided by the input-level difference, in Hz/a.u. or Hz per percentage point as appropriate. Do not substitute total current for an independent command axis. Use the same reviewed axis, durations, detector and matched levels for any second-preset comparison; a manual settled-window rate is a different estimand from a whole-pulse rate.

**Formative assessment.** In an invented example with three valid 500 ms trials containing 0, 2 and 4 spikes, the rates are 0, 4 and 8 Hz, mean 4 Hz, sample SD 4 Hz and response fraction 2/3. Ask why omitting the silent trial biases the mean and why the same stimulus percentage cannot be assumed to deliver the same current under arbitrary routes. Require a labelled plot, trial-level table, exclusion log and a qualified claim. Use [Step measurements](../../data-analysis/step-measurements.md) and [Python practical examples](../../data-analysis/example-notebooks.md) for optional independent analysis of compatible data; no validated Jupyter notebook is implied.

**Inputs → outputs.** NPH-03 threshold observations and DAT-03 detector/QC evidence → empirical response curve, slope with declared interval and units, per-trial and grouped results for later regression/computational comparisons.

**Sources / connections / priority.** Sources: \[T1 Chs.1,3,7–9; T2 Chs.9–10; T3 Chs.3–4; T4 Chs.2–3; G2–G4\]. Natural follow-ons: SEN-02, STA-05, CMP-05. Development priority: Core module. Boundary: Use validated timebase for rates; curve belongs to selected model and protocol.

## NPH-01–04 pilot acceptance

| Check | Evidence to retain | Status |
| --- | --- | --- |
| NPH-P01 — Reference | Effective settings, baseline windows, stability rule, raw evidence and documented unresolved states | Pending |
| NPH-P02 — Polarity | Matched signed trials, reviewed subthreshold and recovery windows, exclusions and correct units | Pending |
| NPH-P03 — Threshold | Delivered protocol, eligible/attempted counts, response criterion and bracket or unresolved result | Pending |
| NPH-P04 — Response curve | Defensible axis, individual and grouped rates including silence, appropriate units and limited slope claim | Pending |
| NPH-P05 — Classroom feasibility | Backend/version, actual session duration, learner artefacts, assessment observations and documented adaptations | Pending |

Record board and emulator pilots separately in the local evidence register; for qualitative/offline alternatives record what was not acquired or validated. A successful documentation build does not promote these activities to pilot-tested or instructor-validated status.

## NPH-05 — Refractory and recovery behaviour { #nph-05 }

| **Concept / theme**        | A system’s response to closely spaced stimuli reveals recovery constraints.                                                                                        |
|----------------------------|--------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **Audience / context**     | Advanced undergraduate. Formal practical, workshop or modular course. Prior modules: NPH-03, EPH-04, DAT-03.                                                       |
| **Logistics**              | 60 min; 2–4 per board; boards: 1; software: Spikeling GUI; prepared dataset: No; optional reference trace. Equipment: Standard USB cable; worksheet/protocol card. |
| **Mode / stages**          | Hybrid experiment. Stages: 1–8, 10–11.                                                                                                                             |
| **Spikeling relationship** | 2 — Direct board + GUI; 3 — Hybrid board + Jupyter; 8 — External computational comparison                                                                          |

**Learning outcomes.** By the end, learners can:

- Distinguish pulse width, inter-pulse gap and onset-to-onset interval on a reviewed stimulus trace.
- Define a qualifying conditioning response and distinguish invalid pairs, conditioning failures, valid silent second pulses and delayed events.
- Calculate and plot conditional second-response fraction and first-spike latency against the verified interval, retaining denominators and undefined measurements.
- Explain why the measured recovery criterion depends on pulse parameters, state history and detector definition and is not an absolute biological refractory period.

**Instructor preparation.** Use [Adaptation and firing patterns — Part E](../../experiments/adaptation-and-firing-patterns.md#part-e-paired-pulse-recovery-and-operational-refractoriness) as the authoritative acquisition protocol. Pilot Tonic Spiking in CC with isolated inputs, one equal-width positive pulse first, then a pair. The proposed pulse width is 10 model ms; select the level using actual delivery and a reliable single during-pulse event. Verify the isolated-pulse response over the complete pair horizon and the no-pulse baseline. Select a manageable subset of the proposed 5–500 ms gaps for each group, with five eligible pairs per gap as the target; document any shortfall. Provide the compatible verified loopback cable for board playback, or use the emulator main current route. Neither the requested intensity (%) nor a numerical rectangular current (a.u.) establishes equivalence between routes. Complete EPH-04 and review both pulse edges and actual delivery; if short pulses cannot be resolved, lengthen the protocol and pilot again, or use the labelled independent numerical reference in Part E without claiming acquisition.

**Activity (60 min).**

| Time | Learner task |
| --- | --- |
| 10 min | Predict second-pulse response at short and long gaps; sketch onset, offset and the conditioning criterion. |
| 10 min | Review the isolated-pulse and no-pulse controls, settings, recovery and detector; predeclare response windows and assigned gaps. |
| 20 min | Record assigned gap conditions using the saved protocol and fixed pulse width/level; review both pulses and preserve every attempt. |
| 15 min | Classify pairs, compute conditional fractions and latency summaries, plot the reviewed interval with qualifying counts; combine groups only with compatible evidence. |
| 5 min | Explain delayed events and the limits of the operational recovery criterion; restore neutral input. |

**Learner evidence.** Count events with the fixed inspected upward-crossing rule in half-open active windows [onset, offset); never bridge gaps. A qualifying pair has valid complete observations, quiet baseline, one first-pulse event and no between-pulse spike. Keep a separate post-pulse window as specified in Part E and do not assign a delayed spike automatically to pulse 2. With $n_q$ qualifying pairs and $k_2$ qualifying pairs with at least one active second-pulse event, $p_2=k_2/n_q$; it is undefined if $n_q=0$. Latency is conditional on response and verified onset, not zero for silence. Report the first tested gap meeting the all-five response criterion only if longer tested gaps also satisfy it and no unresolved condition invalidates that conclusion. With insufficient or non-monotonic evidence report the observed pattern instead. The GUI Compare paired-pulse view does not automatically implement this conditional estimator; calculate it from reviewed pair/event tables.

| Gap / onset interval (ms) | Attempted / valid / qualifying pairs | Second responders | Conditional fraction | Responder latency (ms) / n | Delayed events / exclusions |
| --- | --- | --- | --- | --- | --- |
| | | | | | |

**Formative assessment.** Invented example: six attempts, one invalid, one valid conditioning failure and four qualifying pairs of which three respond during pulse 2. The conditional response fraction is 3/4, not 3/6; the four qualifying pairs do not meet the five-pair recovery criterion. An event at pulse-2 offset is not an active-window success. Ask why increasing pulse width or changing the response window could change the measured recovery curve. An offline alternative is to annotate the independent numerical reset table and compare its event convention with recorded Vm crossings; it is not a new dataset or a physical pilot.

**Inputs → outputs.** NPH-03 threshold pilot, EPH-04 timebase and DAT-03 detector/QC evidence → saved pair protocols, trial eligibility log, conditional recovery curve and operational recovery statement.

**Sources / connections / priority.** Sources: \[T1 Chs.1,3,7–9; T2 Chs.9–10; T3 Chs.3–4; T4 Chs.2–3; G2–G4\]. Natural follow-ons: DAT-04, CMP-03, EPI-02. Development priority: High-priority extension. Boundary: The reset/recovery variable is phenomenological and cannot establish sodium-channel inactivation.

## NPH-06 — Latency and adaptation { #nph-06 }

| **Concept / theme**        | Response timing and firing change during sustained or repeated input.                                                                                              |
|----------------------------|--------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **Audience / context**     | Undergraduate. Formal practical, workshop or modular course. Prior modules: EPH-04, DAT-03.                                                                        |
| **Logistics**              | 60 min; 2–4 per board; boards: 1; software: Spikeling GUI; prepared dataset: No; optional reference trace. Equipment: Standard USB cable; worksheet/protocol card. |
| **Mode / stages**          | Hybrid board + Jupyter. Stages: 1–8, 10–11.                                                                                                                        |
| **Spikeling relationship** | 2 — Direct board + GUI; 3 — Hybrid board + Jupyter                                                                                                                 |

**Learning outcomes.** By the end, learners can:

- Identify first-spike latency, count-based rate and complete within-step interspike intervals (ISIs) as distinct measurements with different eligibility conditions.
- Compare early and late spike counts in fixed windows of matched sustained inputs and calculate a per-trial adaptation index.
- Distinguish decreased rate, equal rates, acceleration, valid late silence and undefined adaptation; compare individual results across presets.
- Relate observed differences to model parameters and recovery dynamics without assigning a particular biological conductance or conflating backend parameter sets.

**Instructor preparation.** Use [Adaptation and firing patterns](../../experiments/adaptation-and-firing-patterns.md), Parts A–B and D. Start with Tonic Spiking and Spike Frequency Adaptation, verify the actual preset parameters and pilot a shared direct Patch command or verified current stimulus. The D7 direct-command pilot uses +8, +10 and +12 a.u., with at least 500 ms reference, 1500 ms active and 500 ms recovery in recorded model time; these are starting suggestions, not guaranteed spiking settings. Use one preflighted level across both presets for the 60-minute class or distribute levels across groups; target three eligible trials per condition. Preflight the total acquisition time and use an identical supported speed within comparisons. The D7 source review found different adaptation preset $b$ values (V3 firmware 0.20, desktop 0.22 at the reviewed revision); verify the installed version, do not silently assume equality, and keep backend-specific results separate. Do not mix direct Patch and percentage stimulus routes.

**Activity (60 min).**

| Time | Learner task |
| --- | --- |
| 10 min | Predict count and ISI changes under maintained drive; agree the input, detector, windows and recovery rule. |
| 20 min | Acquire and save repeated matched steps in separate preset recordings; review actual input, complete windows and recovery. |
| 15 min | Annotate individual traces, count early/late and whole-step events, extract supported latency and within-step ISIs; calculate per-trial adaptation. |
| 10 min | Compare individual and grouped results, including undefined indices and sample SD where defined; inspect a discrepant or contrary trace. |
| 5 min | Explain the selected model's response and limitations; neutralise inputs and submit the evidence. |

**Learner evidence.** For a verified active onset $t_0$, use the D7 early interval $[t_0,t_0+200)$ ms and late interval $[t_0+1300,t_0+1500)$ ms. Require complete, finite, continuous observations and actual input coverage. Count-based rate is $f=1000N/T$ Hz for a window of $T$ model ms; $AI=(f_{early}-f_{late})/f_{early}$ is defined only for two eligible rates with positive early rate. A valid late zero gives AI = 1; negative AI indicates acceleration, not an error. For complete adjacent events within one active step, ISI is the difference of event times; do not cross a gap or trial boundary. First latency requires a verified onset and an observed event. The GUI whole-step rate is not an early/late rate; use reviewed event times and explicit window counts in a worksheet or compatible external analysis. Report mean and sample SD of defined per-trial indices, not an undeclared ratio of pooled rates; retain counts of undefined indices and excluded trials.

| Preset / backend / trial | Early N / Hz | Late N / Hz | Whole-step rate (Hz) | First latency (ms) | Within-step ISI evidence (ms) | AI / QC reason |
| --- | --- | --- | --- | --- | --- | --- |
| | | | | | | |

**Formative assessment.** Invented early and late counts of 6 and 2 over equal 200 ms windows give 30 and 10 Hz, AI = 2/3. If the early count is zero or its window invalid, the index is undefined; a verified late count of zero is not an invalid trial. Ask why the preset comparison cannot identify the effect of only one parameter, and why mean reciprocal ISI is not whole-step count-based rate. For an extension compare latency at different verified inputs using Part F, or repeat adaptation across levels in Part D. When acquisition is unavailable use the explicitly independent numerical reference in Parts A–B, retaining its reset-event convention and backend-specific assumptions; no validated Jupyter notebook is implied.

**Inputs → outputs.** EPH-04 timing, DAT-03 detection and reviewed sustained-step recordings → annotated traces, trial-level latency/ISI/adaptation table, grouped summaries and qualified model comparison for DAT-05, CMP-02 and STA-03.

**Sources / connections / priority.** Sources: \[T1 Chs.1,3,7–9; T2 Chs.9–10; T3 Chs.3–4; T4 Chs.2–3; G2–G4\]. Natural follow-ons: DAT-05, CMP-02, STA-03. Development priority: Core module. Boundary: Timing must be validated; adaptation does not identify a particular after-hyperpolarising conductance.

## NPH-07 — Atlas of neuronal firing diversity { #nph-07 }

| **Concept / theme**        | Different parameter sets generate distinct phenomenological response classes.                                                                                      |
|----------------------------|--------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **Audience / context**     | Undergraduate to master’s. Formal practical, workshop or modular course. Prior modules: NPH-02, DAT-02.                                                            |
| **Logistics**              | 60 min; 2–4 per board; boards: 1; software: Spikeling GUI; prepared dataset: No; optional reference trace. Equipment: Standard USB cable; worksheet/protocol card. |
| **Mode / stages**          | Board + GUI experiment. Stages: 1–8, 10–11.                                                                                                                        |
| **Spikeling relationship** | 2 — Direct board + GUI; 3 — Hybrid board + Jupyter; 8 — External computational comparison                                                                          |

**Learning outcomes.** By the end, learners can:

- Compare responses of selected model presets at common, documented input levels and state conditions, including valid silent and ambiguous patterns.
- Extract spike count, timing, early/late activity and complete within-step ISIs and apply an explicit short-ISI grouping rule with sensitivity checks.
- Construct a trace atlas with matched axes, actual input evidence and a classification rationale rather than classifying by preset name alone.
- Explain why similar parameters, stimulus history and detection rules can change or obscure descriptive patterns and why no pattern identifies a biological cell type.

**Instructor preparation.** Follow [Adaptation and firing patterns — Part C](../../experiments/adaptation-and-firing-patterns.md#part-c-compare-firing-patterns-across-neuron-modes). Pilot a common direct Patch panel (+1, +4 and +10 a.u. suggested) with 500 ms reference, active and recovery, each subject to actual coverage and sufficient recovery. Use the first five reviewed presets as the wider panel; distribute presets across groups, for example Tonic Spiking, Tonic Bursting and Mixed Mode for an initial class subset. Target three eligible trials per preset/level. The full panel may exceed 60 minutes at slow board speed; use a preflighted subset or compatible parallel groups and label uncovered conditions. Verify preset parameters and state policy; do not silently pool the adaptation preset across firmware and desktop definitions. A common drive is not guaranteed to elicit each named phenotype, and fractional numerical examples do not prescribe an available integer Patch setting.

**Activity (60 min).**

| Time | Learner task |
| --- | --- |
| 10 min | Predict contrasts between assigned presets and agree the common input panel, windows, detector and short-ISI rule. |
| 20 min | Record repeated steps with recovered references, inspect actual delivery and save separate preset recordings. |
| 15 min | Annotate eligible 500 ms windows, compute count/rate, early and late counts, first/last events and within-step ISIs; group short-ISI runs. |
| 10 min | Assemble matched-scale traces and a feature table, compare compatible groups and repeat grouping with alternative cutoffs. |
| 5 min | Defend a descriptive label or ambiguity using trace evidence, state limitations and restore neutral input. |

**Learner evidence.** Use the Part C operational classifier: maximal chains of consecutive eligible events with every neighbouring ISI at most 10 ms; at least three events are required for a candidate run. Split at a longer interval, use verified integer ticks or a declared tolerance at equality, never bridge missing spans, and mark potentially censored runs at window boundaries when the quiet flank is not observed. Record run sizes and spans, separating ISIs and fraction of events in qualifying runs (undefined for zero spikes). Check 5 and 15 ms cutoffs as a sensitivity analysis, not to optimise agreement with preset names. A dense continuous train may be a single run without being a discrete burst; inspect intervening quieter intervals and Vm. Onset-only and sustained descriptions use the first and final 100 ms of the 500 ms window as in Part C; report actual evidence and ambiguity, not mutually exclusive biological labels. An invalid recording is unclassified, not silent. The proposed classifier is a learner calculation, not an automatic GUI feature.

| Preset / level / trial | Count / Hz | First / last event (ms) | Early / late N | Runs / sizes / spans | Cutoff sensitivity / censoring | Pattern and evidence / QC |
| --- | --- | --- | --- | --- | --- | --- |
| | | | | | | |

**Formative assessment.** Invented event times 30, 40, 50, 90, 95 and 100 ms form two three-event runs at a 10 ms inclusive cutoff; at 5 ms only the second run qualifies. Ask what evidence of quiescence supports a burst interpretation and why an isolated high-rate train is not necessarily a burst. Require students to compare two traces at a shared input and one preset across input levels, noting untested or incompatible conditions. An offline alternative is to analyse the labelled numerical count/run reference in Part C and discuss which classifications require individual event times and Vm traces; it is not a substitute for an acquired atlas. No biological transmitter, morphology or cell identity may be inferred from these labels.

**Inputs → outputs.** NPH-02 controlled inputs, DAT-02 QC and reviewed event traces → matched-scale phenotype atlas, trial/feature table, cutoff sensitivity and evidence-based classification rationale.

**Sources / connections / priority.** Sources: \[T1 Chs.1,3,7–9; T2 Chs.9–10; T3 Chs.3–4; T4 Chs.2–3; G2–G4\]. Natural follow-ons: CMP-03, CMP-04, DAT-05. Development priority: Core module. Boundary: Preset names are firing-pattern labels, not biological cell-type diagnoses.

## NPH-05–07 pilot acceptance

| Check | Evidence to retain | Status |
| --- | --- | --- |
| NPH-P06 — Paired recovery | Isolated/no-pulse controls, actual pair timing, conditioning eligibility, delayed events, denominator and conditional latency | Pending |
| NPH-P07 — Adaptation | Matched verified input and windows, trial-level counts, AI eligibility, complete ISIs, backend/preset parameter evidence | Pending |
| NPH-P08 — Phenotype atlas | Common conditions, individual traces, explicit grouping and censoring, cutoff sensitivity, qualified descriptive labels | Pending |
| NPH-P09 — Classroom feasibility | Actual duration, group allocation, compatible pooling or documented subset, learner evidence, assessment and accessibility adaptations | Pending |

These complement the NPH-01–04 checks above and the [experimental acceptance register](../experimental-acceptance.md). Record physical-board and emulator pilots separately. Numerical illustrations and offline alternatives establish reasoning evidence only; do not promote the acquisition or classroom resource maturity without corresponding empirical evidence. No new firmware, GUI classifier, notebook, dataset or separate instructor answer key is released in D8C.2.
