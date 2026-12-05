# Experimental methodology

!!! info "Curriculum status"
    MET-01–06 are source-reviewed pilot teaching specifications with independent worked examples. All six modules retain local and instructor acceptance requirements. Release-ready worksheets, answer keys and instructor validation remain pending.

[Return to the module catalogue](index.md)


**Family source cluster:** \[O6; O7; P5; G9\]

## Shared preparation and evidence rules

These methodology activities use the [experimental protocol standard](../../experiments/index.md#experimental-protocol-standard), [scope and evidence](../scope-and-evidence.md) and [experimental acceptance register](../experimental-acceptance.md). A shared planning document or printed cards are sufficient; a board is optional. The instructor can prepare one compatible CC demonstration from [First experiment](../../quickstart/first-experiment.md) or use the explicitly artificial examples below. For quantitative acquisition, first complete [EPH-04](electrophysiology.md#eph-04) on the intended pathway. Keep an actual recording and its companions when using the GUI; these examples are not substitute acquisition files.

Use the source, effective settings, observations and event definitions appropriate to the installed revision. Distinguish a requested command, delivered input, model state and observable signal. A source-reviewed activity, correct arithmetic, successful software regression, accepted acquisition and instructor-validated teaching resource are different evidence levels. A prediction that fails in an otherwise valid trial is not a failed quality check.

## MET-01 — From observation to a testable question { #met-01 }

| Element | Specification |
| --- | --- |
| Audience and prerequisites | School to doctoral/educator; FND-01; adapt mathematical detail to the audience |
| Logistics | 30 min; groups of 3–6; 0–1 boards; planning card or shared document |
| Mode and stages | Methodology exercise; stages 3–5, 8, 10–12; relationship 7 — Conceptual analogy; 2 — Direct board + GUI |
| Question | Does changing a specified model input change the number of observable spikes during a defined interval? |
| Output | Question–prediction–evidence card with a contrary outcome and a measurement limitation |

**Learning outcomes.** Separate observation from interpretation; turn an exploratory observation into a manipulable comparison; define an observable outcome with a direction and a possible contradictory result; identify what the platform cannot measure.

### Activity (30 min)

1. **Observe (5 min).** Show a quiet CC trace and a response to a positive direct Patch command using Tonic Spiking, or use an instructor-provided labelled trace. Ask students to write what is visible without naming a presumed biological mechanism. A rising model Vm, repeated threshold crossings or audible spikes are observations at different representation stages; the latter two need not agree one-for-one.
2. **Form a question (7 min).** Each group selects one manipulable quantity and one measurable outcome. For the common example, compare +4 and +10 a.u. direct model current in otherwise matched 500 ms active windows. Use these as pilot levels, not guaranteed effective commands on every board. Fix the preset, CC mode, input route, noise and other drive, baseline, recovery, timing and detector. Record actual command ownership and available delivery evidence. If only stimulus percentage is known, rewrite the question using that axis; do not convert it to nA.
3. **Predict (5 min).** State the direction before examining the comparison. Example: the higher direct command will yield a higher count-based active-window rate under this preset and state history. An equal or lower rate in an eligible comparison would not support that directional prediction. Unverified delivery, missing coverage or a changed preset would make the comparison inconclusive rather than contradictory.
4. **Review evidence (8 min).** Use the [D7 firing-pattern reference](../../experiments/adaptation-and-firing-patterns.md) Part C or an accepted local recording. The independent baseline calculation for Tonic Spiking gives 4 and 14 numerical resets in the 500 ms active windows at +4 and +10 a.u., i.e. 8 and 28 Hz, a difference of +20 Hz. These are numerical resets on an integration grid, not GUI threshold counts or new experimental data. A local recording must instead declare its own detector and eligible windows. Identify which result would answer the question and which would only be consistent with it.
5. **Peer review (5 min).** Exchange cards. The reviewer must be able to identify the manipulation, outcome, interval and potential contrary observation without guessing. For younger learners use a sketch and a count; advanced learners specify the estimand and how alternative explanations will be controlled.

### Question–prediction–evidence card

| Field | Student entry |
| --- | --- |
| Observation (source and signal) | |
| Testable question (one comparison) | |
| Input levels, units and ownership | |
| Outcome, event definition and window | |
| Predicted direction and rationale | |
| Contrary result under valid conditions | |
| Inconclusive result / missing evidence | |
| Model and measurement limitation | |

Contrast the question above with “Does dopamine make biological neurons more excitable?” The current activity neither manipulates biological dopamine nor measures tissue. A virtual pharmacology activity could address a narrower question about a specified implemented model intervention, with compatible backend and appropriate controls. Do not infer molecular or cellular mechanisms from the model's label alone.

**Assessment.** Accept a card when a peer could reproduce the proposed comparison in principle, tell a contrary result from an invalid trial, and describe its scope. The prediction need not be correct. Retain the original and revised cards separately.

**Sources / connections / priority.** Sources: \[O6; O7; P5; G9\]; [Lab 01](../lab-handouts/lab-01-getting-started.md), [excitability practical](../../experiments/excitability-and-threshold.md). Follow-ons: MET-02, MET-03. Core module; proposed pilot, not instructor-validated.

## MET-02 — Operational definitions and measurement { #met-02 }

| Element | Specification |
| --- | --- |
| Audience and prerequisites | Undergraduate to doctoral; FND-04, DAT-02 |
| Logistics | 45 min; groups of 3–6; 0–1 boards; paper or shared analysis document; Python optional |
| Mode and stages | Methodology exercise; stages 3–5, 8, 10–12; relationship 5 — Recorded-dataset analysis; 7 — Conceptual analogy |
| Question | How can different defensible operational definitions give different numerical descriptions of the same observations? |
| Output | Operational-definition table and sensitivity analysis, with provenance and limits |

**Learning outcomes.** Distinguish a construct from a measurement rule; specify signal, units, window, inclusion rule and missing-data policy; evaluate sensitivity without choosing a rule to obtain a preferred outcome.

### Activity (45 min)

1. **Define (10 min).** Groups choose one construct from the table. Identify what is observed and what is inferred. Start with the common adaptation exercise; advanced groups may instead use the threshold, short-ISI or synchrony protocols referenced below. Write the primary rule before calculating any result.
2. **Measure (15 min).** Use an eligible CC trace from DAT-03 or the artificial event list below. For a real trace, record detector threshold and channel, review finite contiguous observations, and distinguish detected crossings from numerical resets, calcium events or trigger markers. Use half-open windows: onset included, offset excluded. For full windows, count-based rate is $1000N/T$ Hz with $T$ in ms. For incomplete windows, do not report a full-window rate as if exposure were complete. Retain a separate exposure-based descriptor only when justified, as in DAT-04.
3. **Sensitivity (10 min).** Recompute using a predeclared alternative window or threshold. Explain which construct each rule captures. Do not switch definitions between conditions or select the rule that makes a difference largest. If the primary and secondary outcomes disagree, report both.
4. **Review (10 min).** Swap rules and results. The reviewer checks interval endpoints, actual units, validity and undefined quantities. Explain what additional measurement would be required to support a stronger biological interpretation.

| Construct | Example operationalisation | Alternative or limitation |
| --- | --- | --- |
| Intrinsic excitability | Lowest tested direct command with a declared response criterion in a fixed complete active window | A threshold bracket depends on command grid, duration and state; distinguish from voltage detector threshold |
| Adaptation | $AI=1-f_{late}/f_{early}$ for equal complete early and late windows, positive early rate | Different window lengths may change the result; not a direct channel-current measurement |
| Burst candidate | Maximal chain of at least three eligible events with consecutive ISIs at most 10 ms | Sensitivity at 5 and 15 ms; require quiet flanks and trace evidence for discrete bursts |
| Phase locking | Circular resultant length for events assigned to complete reference cycles on a common timebase | Common drive may yield locking without a direct connection; sparse phases are poorly informative |

### Independent arithmetic exercise

Constructed relative event times `[5, 12, 19, 55, 85]` ms in a fully observed 100 ms interval (same event list as DAT-04 Trial A). No waveform or detector ground truth is implied. Compare first/last 40 ms with first/last 20 ms. Then invalidate the early window and retain the actual late observation. A missing result is not silence. The primary 40 ms windows give early/late rates 75/25 Hz and AI 2/3; 20 ms windows give 150/50 Hz and the same AI. As a secondary example, use first/last 50 ms: 60/40 Hz and AI 1/3. Even when AI happens to agree, the individual rates can differ.

```python
from math import isclose

events = [5, 12, 19, 55, 85]

def rate(events, lo, hi, valid=True):
    if not valid or hi <= lo:
        return None
    return 1000 * sum(lo <= t < hi for t in events) / (hi - lo)

def adaptation(events, width, early_valid=True, late_valid=True):
    if not 0 < width <= 50:
        raise ValueError("use non-overlapping windows")
    early = rate(events, 0, width, early_valid)
    late = rate(events, 100-width, 100, late_valid)
    ai = None if early is None or early == 0 or late is None else 1-late/early
    return early, late, ai

for width in (40, 20, 50):
    print(width, adaptation(events, width))
assert adaptation(events, 40)[:2] == (75, 25)
assert adaptation(events, 20)[:2] == (150, 50)
assert isclose(adaptation(events, 40)[2], 2/3)
assert isclose(adaptation(events, 50)[2], 1/3)
assert adaptation(events, 40, early_valid=False) == (None, 25, None)
assert adaptation([], 40) == (0, 0, None)
assert rate([0, 40], 0, 40) == 25
```

This simple function accepts externally reviewed window-validity flags; it is not a recording loader or detector. Real trials require independent checks of timing and signal coverage. Do not average undefined AI values as zeros.

| Signal / construct | Primary rule and units | Secondary rule | Eligible / attempted | Primary / secondary results | Interpretation and limits |
| --- | --- | --- | --- | --- | --- |
| | | | | | |

**Assessment.** Require unambiguous endpoints, explicit treatment of valid silence and missing observations, and a reasoned sensitivity comparison. The operational definition is not a complete account of the biological construct.

**Sources / connections / priority.** Sources: \[O6; O7; P5; G9\]; [DAT-03–05](data-analysis.md#dat-03), [spike detection](../../data-analysis/spike-detection.md), [adaptation and firing patterns](../../experiments/adaptation-and-firing-patterns.md), [NET-06](networks.md#net-06). Follow-ons: MET-03, DAT-03, EPI-01. Core module; proposed pilot.

## MET-03 — Protocol design, controls and confounding { #met-03 }

| Element | Specification |
| --- | --- |
| Audience and prerequisites | Undergraduate to doctoral; MET-01, MET-02 |
| Logistics | 60 min; groups of 3–6; 0–1 boards; planning document; pilot acquisition optional |
| Mode and stages | Methodology exercise; stages 3–5, 8, 10–12; relationship 7 — Conceptual analogy; 2 — Direct board + GUI; 3 — Hybrid board + Jupyter |
| Question | Can the proposed design distinguish an intervention effect from other changes in state, input or measurement? |
| Output | Protocol skeleton, comparison schedule, control diagram and analysis plan |

**Learning outcomes.** Define the intervention, reference condition and primary endpoint; identify confounding and carryover; distinguish planned repeats from independent units; predefine eligibility and comparison rules; document the limits of a pilot.

### Design workshop (60 min)

Use the MET-01 current comparison as a common example, or a separately approved [D7 experiment](../../experiments/index.md). A written protocol and peer review are the primary outputs; a complete empirical series is not required in the planning hour.

| Element | Proposed CC example (verify in pilot) |
| --- | --- |
| Experimental pathway | Compatible V3 board with GUI or emulator, evaluated separately; Tonic Spiking; CC |
| Independent variable | Direct Patch commands A = +4, B = +10 a.u.; verified override/command and isolated current path |
| Reference | A is the lower-current comparison, not a no-input condition; a separate zero-current baseline checks spontaneous activity and recovery |
| Primary outcome | Count-based rate during first complete 500 ms after verified onset, fixed sampled Vm crossing detector; B minus A in Hz |
| Standardisation | Fixed preset, speed, noise zero, other routes zero, drugs cleared; same acquisition/analysis settings and initialisation policy |
| Timing and recovery | At least 500 ms quiet preparation and at least 500 ms recovery, extended until the declared baseline criterion is met; review actual model time, not UI wait time |
| Repeats and order | Plan six paired blocks, three A→B and three B→A, order of blocks randomly permuted and saved before capture; if station time is limited, distribute only compatible blocks or retain a smaller labelled pilot |
| Eligibility | Verify delivered or supported command evidence, complete active interval and finite valid Vm, fixed settings and detector, adequate baseline and recovery; invalid trials remain in attempted count |
| Analysis | Retain complete paired blocks for paired contrast; report both condition rates, per-block differences, counts and exclusions; do not pool unmatched measurements as paired |

For live acquisition use the isolated Patch workflow in [adaptation and firing patterns](../../experiments/adaptation-and-firing-patterns.md) Part C. The manual command may not create an exact 500 ms pulse; verify a complete 500 ms measurement interval inside the observed plateau and retain the actual duration. Never equate a marker with a delivered edge without checking. If command resolution or actual application is unresolved, restrict the conclusion to what is observed or mark the proposed comparison blocked. For physically connected accessories follow [Controls and I/O](../../user-guide/controls-and-io.md) and the approved wiring procedure. Never attach living preparations.

1. **Specify (10 min).** Write the primary contrast, units, model scope, reference and exclusion criteria. Distinguish the effect of the command from a claim about a physical current or ion conductance.
2. **Identify threats (10 min).** Draw the links between command, neuronal state, observation and analysis. Identify at least three nuisance variables: residual recovery state, unisolated inputs/ownership, and timing or detection changes. For each, propose a control and an observation that can verify it.
3. **Plan order and repeats (10 min).** Construct the schedule before acquisition. Preserve pairing by block and unit; repeated trials of one board do not create independent boards. Counterbalancing reduces an additive presentation-position confound, but does not guarantee elimination of carryover or interaction. Use recovery checks and inspect order-specific results; avoid immediate repetitions if the state has not recovered.
4. **Analyse the constructed case (15 min).** A period drift of +2 Hz affects the second observation in each block, and B has a true additive effect of +2 Hz in this artificial model. A→B yields A = 10, B = 14; B→A yields B = 12, A = 12. Show why measuring A first in every block would give an apparent +4 Hz contrast and why equal representation of both orders gives +2 Hz in this special additive example.
5. **Peer protocol review (15 min).** Another group attempts to reconstruct the experiment from the plan. Check whether valid contrary results could be retained and whether partial blocks or failed delivery are distinguishable from silence. Revise before formal acquisition; keep the version history. If time permits, perform a feasibility-only station pilot using a separate run and annotate deviations, not a claim of completed validation.

### Independent design arithmetic

```python
from statistics import mean
from random import Random

# Artificial two-period outcomes; not acquired Spikeling rates.
blocks = [("AB", 10, 14), ("BA", 12, 12)]
def contrast(order, first, second):
    if order == "AB":
        return second - first
    if order == "BA":
        return first - second
    raise ValueError("unknown order")

values = [contrast(*block) for block in blocks]
assert values == [4, 0]
assert mean(values) == 2
schedule = ["AB"] * 3 + ["BA"] * 3
Random(42).shuffle(schedule)
assert schedule.count("AB") == schedule.count("BA") == 3
print("constructed contrasts", values, "balanced mean", mean(values))
print("example schedule", schedule)
```

The fixed seed illustrates reproducible scheduling; choose and preserve the actual schedule before viewing formal outcomes. This exercise does not estimate a p-value or justify a sample size. In an actual experiment the effects may vary by board, order, state and trial; a balanced design alone cannot remove arbitrary carryover. Use [STA-01–03](statistics.md#sta-01) for unit-level variation, paired effects and uncertainty. If a pair is incomplete, report the reason and the remaining descriptive data; do not silently repeat until a favourable outcome occurs. Any prespecified replacement rule must be recorded along with all attempted blocks.

| Block / unit / run ID | Planned order | A rate (Hz) | B rate (Hz) | B − A (Hz) | Eligibility / deviation | Recovery and input evidence |
| --- | --- | --- | --- | --- | --- | --- |
| | | | | | | |

**Assessment.** Require a falsifiable prediction, one defined primary outcome, a controlled reference, a schedule and a justified eligibility policy. A diagram should distinguish the intended intervention from possible nuisance pathways; a successful demonstration alone cannot prove causality outside the tested configuration.

**Sources / connections / priority.** Sources: \[O6; O7; P5; G9\]; [experimental protocol standard](../../experiments/index.md#experimental-protocol-standard), [EPH-04](electrophysiology.md#eph-04), [recording schemas](../../data-analysis/csv-format.md), [Step Summary](../../data-analysis/step-measurements.md). Follow-ons: MET-04, STA-03, CMP-09. Core module; proposed pilot.

### MET-01–03 pilot acceptance register

Use the evidence categories and dispositions in the [experimental acceptance register](../experimental-acceptance.md). These seven checks are proposed for the intended teaching pathway; classroom and acquisition acceptance remain pending. The embedded arithmetic checks do not certify a GUI or board.

| ID | Evidence required |
| --- | --- |
| MET-P01 | Question card identifies manipulation, observable outcome, units, reference and possible contrary result |
| MET-P02 | Distinguishes observation, inferred mechanism and scope; prediction failure is not automatically QC failure |
| MET-P03 | Operational rule has reproducible boundaries and event definition; valid silence and missing coverage remain distinct |
| MET-P04 | Independent recalculation of primary and secondary feature agrees; differences in definition are reported without selective tuning |
| MET-P05 | Protocol documents ownership, controlled routes, effective timing and recovery, and checks delivery on the selected backend before formal acquisition |
| MET-P06 | Paired schedule preserves units, order, all attempts and exclusion reasons; drift example interpreted only under its assumptions |
| MET-P07 | Peer review reproduces planned comparison; original and revised plans, pilot evidence and limitations are retained separately |

## MET-04 — Calibration, repeatability and uncertainty budget { #met-04 }

| Element | Specification |
| --- | --- |
| Audience and prerequisites | Advanced undergraduate to master’s; EPH-04, EPH-06, STA-01 |
| Logistics | 60 min; groups of 3–6; 0–1 boards per group; prepared measurement table or compatible V3.2 station with instructor-approved instruments; Python optional |
| Mode and stages | Methodology experiment; stages 3–5, 8, 10–12; relationship 2 — Direct board + GUI; 3 — Hybrid board + Jupyter; 5 — Recorded-dataset analysis; 7 — Conceptual analogy |
| Question | How precisely can one specified observable be measured, and what sources of error remain unquantified? |
| Output | Repeatability report, declared measurand and uncertainty budget |

**Learning outcomes.** Separate resolution, bias, repeatability and uncertainty; identify the experimental unit; combine compatible standard uncertainties under stated assumptions; distinguish measurement uncertainty from model inadequacy and biological variability.

### Activity (60 min)

1. **Define the measurand (10 min).** Choose either a physical output voltage at a stable reported Vm on a V3.2 board, or a computational endpoint such as the active-window firing rate at a fixed direct CC command. The first is a physical voltage in V, the second is a model response in Hz. Read [Calibration](../../hardware/calibration.md), [EPH-04/06](electrophysiology.md) and [STA-01](statistics.md#sta-01). A requested voltage command is not necessarily the actual reported Vm. A nominal converter code is not a measured connector voltage.
2. **Measure or inspect (15 min).** For the electrical route use only an instructor-commissioned V3.2 station, verified compatible breakout, high-impedance instrument, suitable reference and safe connection procedure from the calibration guide. Record actual Vm, nominal code, stable output voltage, instrument range/attenuation, calibration status and warm-up. Pilot a reachable settled plateau (e.g. reported -70 mV, if achievable); do not force endpoints. Take three readings per run and repeat after three separately established runs where feasible. Distribute across stations only if board identity and identical measurement conditions are recorded. No electrical instrumentation is required for the prepared-data route. For the computational route reuse MET-03 conditions and record the actual event count and coverage; do not convert model current to amperes.
3. **Build the budget (15 min).** Calculate within-run repeatability and display individual run means. If only one board is available, between-board variability is not estimated. Separate within-run readings from genuinely restarted runs, and repeated runs from independently selected boards. An instrument specification, reference calibration or quantisation term is included only with a documented distribution and sensitivity coefficient. Known bias should be corrected when justified, with residual uncertainty retained; it is not automatically a random error. Do not double-count quantisation or other effects already represented by the repeatability estimate. Shared systematic effects do not decrease as the number of repeated readings increases.
4. **Combine and challenge (12 min).** Use the artificial budget below; compare uncertainty for a single reading with that for a mean of repeated independent readings. For a linearised measurement model with independent input contributions, $u_c^2=\sum_j(c_j u_j)^2$. Correlated contributions require covariance terms $2c_i c_j\operatorname{cov}(x_i,x_j)$ for each pair. A coverage multiplier of two is an illustrative expanded uncertainty, not a guaranteed 95% confidence interval. Unquantified systematic errors, upstream packet loss and model discrepancies must be listed separately rather than assigned arbitrary small values.
5. **Interpret (8 min).** State what a repeated reading establishes, what a comparison with an ideal mapping establishes, and what would require an independent calibrated reference. Report settings, run and board IDs, exclusions, uncertainty assumptions and limitations. A DAC-to-ADC loopback cannot independently identify the two converter errors. Repeatability of an emulator output does not establish hardware calibration.

### Independent numerical teaching reference

For an ideal unity-gain 12-bit DAC with 3.3 V reference, the nominal step is $3300/4096=0.805664$ mV. At reported Vm = -70 mV the V3 axonal mapping predicts code 780 and ideal output 628.418 mV. These are arithmetic reference values, not measured board properties. Suppose an artificial run has readings 628, 630 and 629 mV. To demonstrate propagation, *assume* the sample SD describes independent repeat reading variation, a separate reference uncertainty of 0.6 mV (standard uncertainty, shared across readings), and an independent uniform half-width of 0.5 mV from a separate correction term not included in the observed repeatability. These assumptions are constructed for teaching and must not be copied as instrument specifications. Do not automatically add the nominal DAC LSB as another independent random error to this fixed-code measurand.

| Input | Standard uncertainty for the mean (mV) | Treatment |
| --- | ---: | --- |
| Repeat readings | 0.5774 | Sample SD divided by square root of three, assuming independent readings |
| Reference | 0.6000 | Shared standard uncertainty; no division by number of readings |
| Separate uniform correction | 0.2887 | Half-width divided by square root of three |
| Combined | 0.8813 | Root sum of squares under the stated independence assumptions |
| Expanded, k = 2 | 1.7626 | Illustrative coverage multiplier |

```python
from math import sqrt, isclose
from statistics import mean, stdev

readings = [628.0, 630.0, 629.0]  # artificial mV
code = round(4095 * (40 / 210))
ideal = 3300 * code / 4096
s = stdev(readings)
u_shared = 0.6
u_correction = 0.5 / sqrt(3)
u_mean = sqrt(s*s/len(readings) + u_shared**2 + u_correction**2)
u_single = sqrt(s*s + u_shared**2 + u_correction**2)
assert code == 780 and isclose(ideal, 628.41796875)
assert mean(readings) == 629 and s == 1
assert isclose(u_mean**2, 0.7766666666666667)
assert u_single > u_mean
print(f"mean={mean(readings):.3f}, ideal={ideal:.3f}, "
      f"u_mean={u_mean:.4f}, U(k=2)={2*u_mean:.4f}, "
      f"u_single={u_single:.4f} mV")
```

The nominal mapping residual is +0.582 mV in this constructed example. Its interpretation depends on uncertainty in the reference prediction as well as the measurement; the ideal calculation is not an independent calibration standard. With the assumed budget the mean has lower repeatability contribution than a single reading; the shared reference term remains unchanged. Three readings are insufficient to establish a reliable uncertainty budget for a real board. For a firing-rate endpoint, test alternative event definitions and timing bounds as sensitivity analyses, not independent Gaussian terms unless a justified measurement model supports that interpretation. An invalid observation is not a noisy zero.

| Measurand / unit | Board / run IDs | Source of uncertainty | Evidence / distribution | Sensitivity and dependence | Standard contribution | Unquantified limitations |
| --- | --- | --- | --- | --- | --- | --- |
| | | | | | | |

**Assessment.** A peer can identify the measured quantity, reproduce the arithmetic, distinguish a common term from repeatability, and explain why an ideal mapping is not a calibration certificate. Include original values and the actual scope of the budget; do not require agreement with the nominal mapping to pass the reasoning exercise.

**Sources / connections / priority.** Sources: \[O6; O7; P5; G9\]; [hardware calibration](../../hardware/calibration.md), [Step measurements](../../data-analysis/step-measurements.md). Follow-ons: MET-06, STA-02. High-priority extension; numerical example independently checked, practical acceptance pending.

## MET-05 — Exploratory versus confirmatory analysis { #met-05 }

| Element | Specification |
| --- | --- |
| Audience and prerequisites | Master’s/doctoral methods; DAT-02, MET-03 |
| Logistics | 60 min; groups of 3–6; 0 boards required; instructor prepares separate exploration and evaluation recordings or labelled artificial summaries; planning document; Python optional |
| Mode and stages | Methodology seminar + analysis; stages 3–5, 8, 10–12; relationship 5 — Recorded-dataset analysis; 7 — Conceptual analogy |
| Question | Does a relationship discovered during exploration persist when an analysis rule is frozen and evaluated on unseen observations? |
| Output | Exploratory decision log, time-stamped locked plan, evaluation report and deviation register |

**Learning outcomes.** Distinguish hypothesis generation from testing; recognise outcome selection and leakage; predefine the unit, endpoint, eligibility and analysis; report a contrary or inconclusive result without retrospective relabelling.

### Activity (60 min)

1. **Prepare (8 min).** The instructor partitions recordings by whole acquisition group before giving data to students. All observations and overlapping windows from one recording remain together; if the intended claim concerns new boards, partition by board. Keep evaluation data inaccessible during exploration. Use [DAT-08](data-analysis.md#dat-08) for partitioning and [STA-06](statistics.md#sta-06) for multiplicity. For the small constructed exercise below, show only the exploration table until plans are locked; since both tables are published here, an instructor must use separate handouts or new fixtures for a genuinely blinded activity.
2. **Explore (12 min).** Review traces and compare a few plausible pre/post windows or endpoints. Log every inspected choice, the rationale and result. For the example compare early, late and whole-window rate differences (comparison minus reference) in paired CC blocks. Hold detector, command definition, timebase and QC fixed unless explicitly exploring those choices. Choose a scientific endpoint, not merely the largest numerical effect.
3. **Freeze (15 min).** Record the primary outcome, sign of contrast, paired unit and experimental population, fixed eligibility and missing-data rules, time windows, threshold, acquisition schedule, sample-size/stopping rule, statistical method and decision criterion. Predeclare secondary sensitivity checks and the test family if testing multiple hypotheses. Specify handling of incomplete pairs, tie/zero denominators, unexpected deviations and whether evaluation is descriptive or inferential. Save the plan with date, authors and version/hash before release of evaluation data. A local locked plan is not necessarily a registered study.
4. **Evaluate (15 min).** Apply the unchanged rule to independent eligible evaluation recordings. Use the same input definition and effective settings. Record all attempted and eligible units, retain exclusions and apply the planned contrast. Do not replace missing windows with zero, inspect new endpoints as if confirmatory, or use evaluation labels to tune thresholds. If valid evaluation results contradict the prediction, retain them. If coverage is inadequate, label the result inconclusive under the prespecified rule.
5. **Report (10 min).** Present the primary result first, with individual paired differences and uncertainty where supported. Identify all deviations and post-hoc analyses explicitly. A revised plan requires new untouched evaluation observations to support a fresh confirmatory claim. Failure to detect an effect does not establish equivalence; report the resolution and design limitations.

### Independent arithmetic exercise: endpoint selection

Constructed paired rate contrasts (Hz), from distinct hypothetical acquisition groups; no raw recordings or physiological mechanism are implied. Each early/late window is half of a 1000 ms plateau and is fully observed, so the whole-window contrast is their average. The task is descriptive; four units per split do not establish population-level inference. The primary outcome is selected on exploration data only. The example uses a locked late-window mean difference with predicted positive direction, not a formal statistical test.

| Split / group | Early difference (Hz) | Late difference (Hz) | Whole difference (Hz) |
| --- | ---: | ---: | ---: |
| Explore E1 | 2 | 8 | 5 |
| Explore E2 | 0 | 6 | 3 |
| Explore E3 | 2 | 4 | 3 |
| Explore E4 | -2 | 6 | 2 |
| Evaluation H1 | 4 | -2 | 1 |
| Evaluation H2 | 2 | 0 | 1 |
| Evaluation H3 | 4 | 0 | 2 |
| Evaluation H4 | 2 | -2 | 0 |

```python
from statistics import mean
explore = [(2, 8), (0, 6), (2, 4), (-2, 6)]
held_out = [(4, -2), (2, 0), (4, 0), (2, -2)]
def summaries(rows):
    return (mean(a for a, b in rows), mean(b for a, b in rows),
            mean((a+b)/2 for a, b in rows))
assert summaries(explore) == (0.5, 6, 3.25)
assert summaries(held_out) == (3, -1, 1)
primary_index = 1  # locked late window before held-out inspection
print(summaries(explore)[primary_index], summaries(held_out)[primary_index])
```

Exploration gives +6 Hz late; the frozen late endpoint gives -1 Hz on evaluation. The positive directional prediction is not supported by this constructed evaluation. Switching to the early endpoint (+3 Hz) or whole-window endpoint (+1 Hz) after seeing the results is a new exploratory analysis, not a successful confirmation. The example deliberately illustrates a reversal rather than estimating its probability. In an actual experiment, use the predeclared inferential criterion and uncertainty rather than interpreting the sign alone as proof of a population effect.

| Plan field | Locked entry / deviation |
| --- | --- |
| Question, estimand and predicted direction | |
| Independent unit, acquisition groups and held-out partition | |
| Primary endpoint, units, contrast and windows | |
| Effective controls, timebase and event rule | |
| Eligibility, missing pairs, exclusions and stopping rule | |
| Analysis, uncertainty, decision criterion and multiplicity | |
| Version/date, secondary checks, deviations and report | |

**Assessment.** Review the original plan against the final report. Credit transparent exploratory changes and a correctly reported contrary result; do not reward selecting the most favourable endpoint. A claim of independent confirmation requires evidence that the evaluation partition was withheld.

**Sources / connections / priority.** Sources: \[O6; O7; P5; G9\]; [DAT-08](data-analysis.md#dat-08), [STA-06](statistics.md#sta-06). Follow-ons: STA-06, EPI-03. Advanced specialised module; arithmetic checked, blinded classroom pilot pending.

## MET-06 — Reproducible data, code and reporting { #met-06 }

| Element | Specification |
| --- | --- |
| Audience and prerequisites | Undergraduate to educator/doctoral; DAT-01, DAT-08 or any quantitative module |
| Logistics | 60 min; groups of 3–6; 0 boards required; original recording and analysis code from earlier module or instructor-prepared artificial fixture; Python environment and shared document |
| Mode and stages | Reproducibility exercise; stages 3–5, 8, 10–12; relationship 5 — Recorded-dataset analysis; 8 — External computational comparison |
| Question | Can another group independently reproduce a stated result from preserved inputs, analysis instructions and environment information? |
| Output | Portable analysis package, README, provenance manifest and independent rerun record |

**Learning outcomes.** Preserve acquisition identity and raw inputs; specify software versions, settings and dependencies; produce a rerunnable derived result; identify integrity, licensing, privacy and scientific limitations.

### Activity (60 min)

1. **Inventory (10 min).** Choose one previously completed analysis, preferably DAT-01–04. Read [CSV format](../../data-analysis/csv-format.md), [Python quickstart](../../data-analysis/python-quickstart.md) and [Python examples](../../data-analysis/example-notebooks.md). Preserve original CC/VC CSV and available metadata sidecar; for imaging preserve the complete schema-2 triplet; for extracellular preserve the entire versioned `.spikeling/` directory. Record absent metadata as absent, not manufactured. Keep source identity, actual versions, protocol and event definition. Do not repackage a derivative as raw acquisition.
2. **Package (15 min).** Make a new working directory; copy original inputs without changing bytes or relative companion paths. Use relative paths in the README and code, record the exact input digest(s), environment, commit, configuration and explicit analysis command. Record known random seeds or declare uncontrolled RNG; a seed alone does not guarantee portability. For notebooks restart the kernel and run all cells in order. Prefer the existing standalone examples for supported recording types; a notebook or new loader is not required. Never overwrite source data, and keep pre-existing results separate.
3. **Document (10 min).** State the estimand, eligibility, event and timing definitions, units, assumptions, exclusion counts, exact numerical expectations or comparison tolerance, and evidence maturity. Record the board revision and firmware when relevant; record actual GUI version and source rather than guessing from file names. Explain whether agreement means identical bytes or numerical values within a justified tolerance. Review rights, attribution, participant identifiers and privacy before sharing. A checksum verifies byte integrity relative to a recorded manifest, not authenticity, consent, or scientific correctness.
4. **Independent rerun (15 min).** Exchange packages, not undocumented local environment state. A peer verifies input digests before running, recreates the declared environment, uses an unused output directory, executes the documented command, and checks outputs against the declared criterion. Recheck input hashes afterwards. Record actual environment, command, status, warnings, skips and mismatch details. If a dependency or dataset is missing, record BLOCKED rather than PASS; an existing plot is not evidence that the computation reran.
5. **Report (10 min).** Compare results, correct the README or package without overwriting the original exchange, and record a new version. If the underlying recording is not validated, reproducible arithmetic cannot change its evidence status. Do not redistribute private or unlicensed files; use a documented local-access or synthetic fallback instead. Actual instructor-ready resources remain subject to the [acceptance register](../experimental-acceptance.md).

### Proposed portable layout

```text
investigation/
  README.md
  provenance.json
  environment.txt
  raw/                  # original data and companions
  protocol/             # stimulus and settings, trial log
  analysis/             # scripts/notebook and frozen settings
  expected/             # documented reference outputs/tolerances
  results/              # new rerun directories, not original inputs
```

The layout is an example, not a replacement for the application's recording schema. Preserve nested acquisition paths inside `raw/`. At minimum the manifest should identify the files and their SHA-256 digests, source and recording type, associated software and protocol, known timing limits, analysis parameters and version, and output comparison criteria. Do not include passwords, personal information or absolute user-specific paths in a shared package. Document data and code licensing separately where needed.

### Independent integrity and rerun exercise

The following standard-library fixture is intentionally **not** a Spikeling CSV. It uses a tiny labelled event summary to test the package workflow. In an actual package, compute and save the manifest at preparation, then use the stored digest during rerun (do not recompute the expected digest from the received file). A valid silent interval has zero events; a missing interval is undefined. This self-contained example makes a disposable temporary directory, creates one artificial input, checks the digest and evaluates the declared result twice. It then changes a disposable input copy to demonstrate rejection; no existing recording is touched.

```python
from pathlib import Path
from tempfile import TemporaryDirectory
from hashlib import sha256
import csv
import json
from math import isclose


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def rerun(root):
    manifest = json.loads((root / "provenance.json").read_text())
    path = root / "raw" / "trial-summary.csv"
    if digest(path) != manifest["sha256"]:
        raise ValueError("input digest mismatch")
    with path.open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    rates = [1000 * int(r["count"]) / float(r["duration_ms"])
             if r["eligible"] == "yes" else None for r in rows]
    valid = [x for x in rates if x is not None]
    return {"attempted": len(rates), "defined": len(valid),
            "mean_hz": sum(valid)/len(valid) if valid else None}

with TemporaryDirectory() as d:
    root = Path(d)
    (root / "raw").mkdir()
    path = root / "raw" / "trial-summary.csv"
    path.write_bytes(b"count,duration_ms,eligible\n0,100,yes\n2,100,yes\n4,100,yes\n,,no\n")
    original = digest(path)
    (root / "provenance.json").write_text(json.dumps({
        "source": "artificial event summary", "sha256": original,
        "rule": "equal-weight mean of eligible trial rates"}), encoding="utf-8")
    a, b = rerun(root), rerun(root)
    assert a == b and a["attempted"] == 4 and a["defined"] == 3
    assert isclose(a["mean_hz"], 20) and digest(path) == original
    print(a)
    path.write_bytes(path.read_bytes() + b"\n")  # disposable fixture only
    try:
        rerun(root)
    except ValueError as exc:
        assert str(exc) == "input digest mismatch"
    else:
        raise AssertionError("modified input was accepted")
```

Expected result: four attempted intervals, three defined rates (0, 20, 40 Hz), mean 20 Hz; digest verification rejects even the extra newline. Repeating the function in one process is an arithmetic check, not an independent environment rerun. This minimal manifest is illustrative; the full teaching package must include the broader provenance described above. For real data the applicable loader must perform its full validation, not just this simplified CSV exercise.

| Independent rerun check | Evidence / disposition |
| --- | --- |
| Input identity and companion files verified before and after | |
| Environment, code revision and exact command recorded | |
| Effective recipe, units, exclusions and output tolerance declared | |
| Results regenerated in an unused directory, warnings retained | |
| Agreement or mismatch reported and limitations stated | |
| Sharing permissions and attribution reviewed | |

**Assessment.** Accept the learner artefact when a second group can reconstruct the stated computation and compare its output with an explicit criterion, or can document precisely why the rerun is blocked. Require a clear boundary between reproducibility of the computation and empirical validation. Keep original and amended packages separately.

**Sources / connections / priority.** Sources: \[O6; O7; P5; G9\]; [Python examples](../../data-analysis/example-notebooks.md), [Scope and evidence](../scope-and-evidence.md). Follow-on: EPI-04. Core module; fixture arithmetic and integrity checks executed independently, real package exchange and classroom acceptance pending.

## Additional methodology pilot acceptance checks

Use the existing MET-P01–07 checks above and the following checks for MET-04–06. These are proposed local/instructor checks, not completed empirical acceptance records. Use the dispositions in the [experimental acceptance register](../experimental-acceptance.md).

| ID | Evidence required |
| --- | --- |
| MET-P08 | Measurand, units, applicable hardware or computational pathway and independent reference limitations recorded |
| MET-P09 | Repeat readings, runs and boards distinguished; standard uncertainty calculation, dependence and non-quantified limitations reviewed |
| MET-P10 | Exploration log and independent group-level partition documented; evaluation observations withheld until plan is frozen |
| MET-P11 | Locked endpoint, contrast, eligibility and decision rule applied without selective changes; contrary and inconclusive outcomes retained |
| MET-P12 | Original inputs and companion files preserved, digest and actual source/analysis versions checked; deliberate modification rejected on disposable fixture |
| MET-P13 | Second group reruns from documented environment and command in a new directory; numerical agreement or blocker recorded |
| MET-P14 | Report distinguishes arithmetic, independent reproduction, empirical validity and teaching readiness; privacy, permissions and attribution reviewed |
