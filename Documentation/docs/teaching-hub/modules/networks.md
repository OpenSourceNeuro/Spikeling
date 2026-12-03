# Networks and neural computation

!!! info "Curriculum status"
    NET-01–07 are source-reviewed teaching designs, not instructor-validated lessons. Proposed settings, numerical references and teaching durations require local hardware/emulator and classroom pilots.

[Return to the module catalogue](index.md)


**Family source cluster:** \[T1 Ch.10; T5 Chs.7–8; T6 Parts III–IV; O1; G1, G3\]

Use [Network with two units](../../experiments/network-two-units.md), [Synapses and inputs](../../experiments/synapses-and-inputs.md) and [Controls and I/O](../../user-guide/controls-and-io.md) for operational procedures. Complete [EPH-04](electrophysiology.md#eph-04) before quantitative timing and retain evidence according to the [experimental acceptance register](../experimental-acceptance.md).

Physical boards have independent model clocks. Use separate compatible acquisition sessions if needed; one GUI session is not assumed to acquire multiple boards synchronously. A receiver recording includes its own Vm and incoming analogue Vm monitors, not necessarily native timestamps of accepted digital events. V3 can batch captured rising edges within a receiver tick. The emulator has a shared model clock but only auxiliary-to-main connections: it cannot implement an arbitrary recurrent graph. Record the backend, event definition and clock for every result. Never subtract timestamps from independently started recordings to obtain propagation delay or phase. Use verified common-clock instrumentation for physical cross-board timing or restrict claims to the receiver's observations.

## NET-01 — Feedforward excitation { #net-01 }

| **Teaching intent** | Establish a directed positive connection, then relate sender activity to the receiving model's current and output. |
| --- | --- |
| **Audience / prerequisites** | School to undergraduate; SYN-01, EPH-03; EPH-04 for quantitative rates or timing. |
| **Logistics** | 45 min; 4–8 learners (divide into operator, recorder and reviewer roles); two compatible boards, USB data cables, compatible TRS cable, GUI; separate emulator alternative. Optional additional stations for repeats. |
| **Mode / stages** | Multi-board circuit; stages 3–10, 11. |
| **Spikeling relationship** | 4 — Multi-board implementation; 2 — Direct board + GUI. |

**Learning outcomes.** By the end, learners can:

- Draw a directed A → B connection and identify the receiver's gain as distinct from the sender's drive.
- Demonstrate a gain-zero control with an active sender and a quiet receiver, then demonstrate positive event-related current without requiring a receiver spike.
- Estimate the receiver firing rate over a verified model-time window; distinguish native received-event evidence from an incoming Vm crossing proxy.
- Compare output rates at two measured sender rates (or documented sender settings if receiver-time input rate is unresolved), holding receiver bias and gain fixed.
- Explain why the output/input rate ratio is not a spike-transmission probability and why the circuit does not reproduce a complete chemical synapse.

**Instructor preparation.** Follow Parts A–E of [Network with two units](../../experiments/network-two-units.md). Verify both stations, revisions and connections; with power removed, connect A Axon Output to B Synapse 1 only. Use compatible TRS, not TS/TRRS; never join outputs. On the emulator enable Auxiliary Neuron 1's connection to the main neuron, disable the second auxiliary and all unrelated routes. Use CC and Tonic Spiking on A and B, STP and release Off, drugs cleared, noise and photogain explicitly zero, and Synapse 2 gain zero. Enable Synapse 1 gain and decay overrides on B (gain initially 0; retention 0.995). Pilot B Patch near +3 a.u. to establish silence at gain zero, and A Patch levels giving two distinguishable reproducible receiver-time input rates, e.g. near 10 and 50 Hz if accessible. Do not prescribe these rates as achieved values. Try gain +4 in pilot and adjust only before the comparison if necessary. Use one fixed supported speed per station; verify effective settings and restore references after any preset change. Prepare a locally checked exemplar if equipment or event evidence is insufficient; no released dataset is implied.

**Activity roadmap (45 min; proposed).**

| Time | Learner task | Evidence |
| --- | --- | --- |
| 0–8 min | Predict effects of increasing A drive and closing the positive connection; draw the directed topology. | Diagram with port names and gain ownership. |
| 8–17 min | Verify quiet A/B reference, then activate A at gain zero. Inspect incoming Vm and synaptic current after tails settle. | Gain-zero control and settings log. |
| 17–30 min | Compare two sender levels at fixed positive gain; aim for three eligible repeats per condition. Include at least 1000 model ms settling and 1000 ms eligible observation on B's clock, extending as needed. | Individual receiver recordings and input evidence. |
| 30–38 min | Restore gain zero; after decay inspect recovery. Review valid samples and count receiver events. | Recovery reference, event/rate table. |
| 38–45 min | Plot responses and compare with static-current prediction. Explain what the input evidence permits. | Annotated traces, claim and limit. |

**Measurement and assessment.** Use the [recording contract](../../data-analysis/csv-format.md) and [spike detection](../../data-analysis/spike-detection.md). Count main Vm upward crossings using a fixed reviewed threshold over a complete, finite, uninterrupted half-open observation interval. Rate is $1000N/T$ Hz for duration $T$ in model ms. Retain valid silence as zero; invalid windows have undefined rates. Use receiver-time presynaptic flags with validated encoding when available. Hardware incoming Vm crossings are explicitly labelled proxies, not accepted digital edges; report output versus A setting rather than a measured transfer function if input rate is unsupported. Current innovation can corroborate reception only at nonzero gain with known static parameters and adjacent valid samples; it cannot establish exact event counts without independent validation. No cross-board delay from independent CSVs. Report individual repeats and mean/sample SD where defined.

| A setting / input evidence | B bias, gain, retention | Eligible ms | Input rate or proxy (Hz) | B count / rate (Hz) | Mean synaptic current (a.u.) | Trial status |
| --- | --- | ---: | ---: | --- | ---: | --- |
| Active A, gain zero | | | | | | |
| Lower A rate, positive gain | | | | | | |
| Higher A rate, positive gain | | | | | | |
| Gain-zero recovery | | | | | | |

For steady regular accepted events, $\bar I=Dgf_A\Delta t/[1000(1-D)]$. At $D=0.995$, effective increment $g=1$ a.u. and $\Delta t=0.1$ ms, a 20 Hz train predicts 0.398 a.u. mean current. This is a calculated reference, not measured coupling or a prediction of firing rate. Ask why increasing current need not increase output monotonically, and why positive input with no output spikes still demonstrates coupling. If B has 3 crossings in 1000 eligible ms, its observed rate is 3 Hz; if the input rate is 20 Hz, the ratio 0.15 is not a per-event success probability. These are arithmetic examples only.

**Differentiation and outputs.** For school/outreach, compare sender activity, zero gain and positive gain using indicators and receiver traces without quantitative latency. Advanced learners add the third sender level and estimate descriptive local transfer gain from distinct measured input rates with matched settings; do not extrapolate. Submit topology, reference and active traces, individual rate/current table, event provenance and recovery to NET-02 and NET-03. Check NET-F1-01–07 in the practical before release. If acquisition is slow, distribute conditions across compatible stations or extend the session rather than omit eligibility or falsely claim three repeats.

**Sources / connections / priority.** Sources: \[T1 Ch.10; T5 Chs.7–8; T6 Parts III–IV; O1; G1, G3\]. Natural follow-ons: NET-02, NET-03. Development priority: Core module. Boundary: Connection represents functional event transmission, not a complete chemical synapse.

## NET-02 — Feedforward inhibition { #net-02 }

| **Teaching intent** | Test whether a negative directed input suppresses or delays a driven downstream model, with the downstream drive held constant. |
| --- | --- |
| **Audience / prerequisites** | Undergraduate; SYN-02, NET-01; EPH-04 for rates and latency. |
| **Logistics** | 60 min; 4–8 learners; two compatible boards and TRS connection, GUI, separate acquisition sessions as required; auxiliary-to-main emulator alternative; spreadsheet or Python optional. |
| **Mode / stages** | Multi-board experiment; stages 3–10, 11. |
| **Spikeling relationship** | 4 — Multi-board implementation; 3 — Hybrid board + Jupyter; 7 — Conceptual analogy. |

**Learning outcomes.** By the end, learners can:

- Predict the effect of a negative receiving gain under a fixed spiking bias and distinguish the prediction from measured firing suppression.
- Establish a gain-zero firing reference, negative-gain test and restored-gain reference with comparable sender activity.
- Calculate signed current and rate differences and fractional suppression when the reference rate is positive; retain contrary outcomes.
- Design a matched downstream stimulus comparison with verified onset and an explicit response window, distinguishing nonresponses from missing observations.
- Distinguish a direct inhibitory connection from a full feedforward inhibitory circuit with an intermediate unit, and avoid identifying a biological transmitter or interneuron type.

**Instructor preparation.** Reuse NET-01 topology and Parts B–E of [Network with two units](../../experiments/network-two-units.md). In a new recording arm pilot B Patch near +8 a.u. at gain zero for stable sustained firing. Keep this bias fixed for all inhibition conditions. Keep A's CC preset and drive consistent, pilot two distinguishable input rates, set B Synapse 1 retention 0.995 and try GUI gain -4. Disable other inputs, STP/release and receptor/drug pathways as in NET-01. Use the same supported speeds and settled 1000 model ms observation interval. Verify zero gain and quiet tail before changing conditions; gain changes future increments rather than clearing existing current. Use the receiver clock for counts. For a separate latency investigation, pilot a programmed downstream current stimulus using the compatible Current-In route (or main virtual Current route) and confirm actual B-time delivery; manual slider movements cannot establish precise onset. Keep the stimulus identical with and without inhibition and match or report the presynaptic activity around onset. Do not equate programmed stimulus percentage with a current in a.u.

**Activity roadmap (60 min; proposed).**

| Time | Learner task | Evidence |
| --- | --- | --- |
| 0–10 min | Draw A -- inhibitory input → B and predict signed current and rate effects at fixed B drive. | Intervention diagram and hypothesis. |
| 10–20 min | Record gain-zero spiking reference with A active; fix all biases and review incoming activity. | Baseline record and eligible interval. |
| 20–38 min | Apply negative gain at two A levels if practical; compare with matching gain-zero observations; aim for three eligible repeats per tested condition. | Signed current and receiver rate table. |
| 38–45 min | Restore gain zero, allow tails to decay and record recovery; inspect drift and order effects. | Recovery record and deviations. |
| 45–60 min | Calculate rate change and suppression, discuss timing extension and compare result with prediction. | Plot, claim and control critique. |

**Measurement and assessment.** Use the NET-01 event and timebase rules. For matched fixed-duration intervals with positive reference rate $f_0$, define fractional suppression $S=1-f_-/f_0$. Report both rates and signed difference $f_- - f_0$; a negative $S$ indicates increased firing. If $f_0=0$ the ratio is undefined and this does not establish firing suppression. A valid silent negative-gain window has zero output rate; an incomplete recording does not. Calculate current from the actual receiving synaptic channel (a.u.), not the command gain. Compare each arm with its own bias-matched reference; NET-01's silent bias is not the reference for this spiking arm. Retain individual repeats and input-provenance method.

| Input setting / evidence | B bias and gain | Eligible ms | Mean synaptic current (a.u.) | B rate (Hz) | Suppression or reason undefined | Notes |
| --- | --- | ---: | ---: | ---: | --- | --- |
| Gain zero | | | | | | |
| Negative gain | | | | | | |
| Restored zero | | | | | | |

**Worked assessment (invented values).** If 20 Hz becomes 15 Hz under matched negative gain, $S=0.25$ (25%); if firing increases to 24 Hz, $S=-0.20$. Neither is a measured result. Ask why a quiet B with a negative input can demonstrate hyperpolarisation but not firing suppression. Ask why an inhibitory connection need not silence every spike or induce an offset rebound. Explain that no transmitter identity follows from a signed current-based gain.

**Differentiation and outputs.** As an advanced separate extension, compare response fraction and conditional first-spike latency during an identical verified downstream pulse, with and without A-driven inhibition. Predefine onset-inclusive/offset-exclusive response window and pre-pulse history criteria; count valid silence as a nonresponse and leave latency undefined for silence. Inspect post-offset activity separately and report delays only on a supported common or receiver clock. A canonical feedforward inhibitory motif with shared upstream excitation of target and inhibitor needs an additional compatible board and verified connections; the two-unit activity demonstrates its inhibitory arm, not the full motif. Submit the matched-control figure, rate table and intervention critique to NET-04 and NET-05. NET-F1-01–07 remain proposed pilot checks, not accepted outcomes.

**Sources / connections / priority.** Sources: \[T1 Ch.10; T5 Chs.7–8; T6 Parts III–IV; O1; G1, G3\]. Natural follow-ons: NET-04, NET-05. Development priority: High-priority extension. Boundary: No inhibitory transmitter or interneuron subtype is identified.

## NET-03 — Recurrent excitation and persistence { #net-03 }

| **Teaching intent** | Compare directed open-loop and closed-loop circuits to determine whether feedback prolongs activity beyond an external perturbation. |
| --- | --- |
| **Audience / prerequisites** | Advanced undergraduate; NET-01, EPH-06; EPH-04 for quantitative persistence windows. |
| **Logistics** | 60 min; 4–8 learners; two compatible physical boards, two USB data cables, two compatible TRS cables, recording sessions as supported. Instructor-supervised wiring. External numerical comparison or locally reviewed saved data as a separate fallback. |
| **Mode / stages** | Multi-board circuit; stages 3–10, 11. |
| **Spikeling relationship** | 4 — Multi-board implementation; 3 — Hybrid board + Jupyter; 7 — Conceptual analogy. |

**Learning outcomes.** By the end, learners can:

- Draw and implement two directed positive connections with independently controlled receiving gains; distinguish wiring topology from functional feedback enabled by gain.
- Compare matched perturbations with both gains zero, each direction alone and both directions active, verifying reference recovery and delivered input.
- Define operational persistence using two fixed post-offset windows and report a regime as transient, persistent within observation, censored, invalid or unresolved rather than impose a stable-attractor interpretation.
- Identify lingering synaptic tails, intrinsic excitability, clock limitations, clipping and continuing external drive as alternative explanations or confounds.
- Explain why this feedback circuit does not establish biological working memory or guarantee persistent activity.

**Instructor preparation.** Follow Part H of [Network with two units](../../experiments/network-two-units.md). Verify each direction separately: stop acquisition, neutralise both gains and drives, remove power from both boards before adding the second TRS cable. A Axon Output → B Synapse 1 and B Axon Output → A Synapse 1; never connect outputs together. Use CC, Tonic Spiking, both Patch biases initially zero, retention 0.995 on both receiving channels, explicit zero noise/photogain/other inputs, STP and release Off, drugs cleared. Enable each gain override explicitly at zero. Verify quiet baselines, then pilot a brief A perturbation, e.g. +12 a.u. for approximately 200 ms of A model time, with both gains zero. Require a reproducible perturbation response and quiet reference after offset. Use manual Patch only for coarse demonstrations; for quantitative offset windows use verified programmed drive and sufficient timing evidence in each relevant recording. Choose a conservative positive receiving gain in pilot (start +4, optionally +8 or +16 only after checking stability and range). Do not escalate simply to obtain persistence. Keep matched gains, stimulus and recovery across conditions; verify both control states. Do not rely on the current desktop emulator for recurrent wiring.

!!! warning "Stop condition and topology changes"
    If activity becomes excessive, clipped, acquisition unreliable or the loop cannot be interrupted as intended, immediately neutralise both receiving gains and both drives, stop recording, and power down if needed. Do not unplug live signal cables. Record the aborted trial and reason; it is not evidence of persistence. Return the system to a quiet reference before any new trial.

**Activity roadmap (60 min; proposed).**

| Time | Learner task | Evidence |
| --- | --- | --- |
| 0–10 min | Predict response to a transient drive for the four gain configurations; inspect directed wiring with instructor. | Topology/gain matrix and stop plan. |
| 10–20 min | Verify each direction and both-zero control; pilot one reproducible perturbation to A. | Quiet and perturbation reference. |
| 20–40 min | Compare A→B alone, B→A alone and both positive, at one accepted gain magnitude. Aim for three eligible repeats per condition; extend or distribute across compatible stations if needed. | Separate original recordings, settings and trial log. |
| 40–50 min | Review offset provenance, activity and recovery; classify supported post-offset intervals. | Counts, rates, censoring and QC table. |
| 50–60 min | Compare open/closed-loop evidence, neutralise and power down safely; justify limitations. | Observed regime map and intervention critique. |

| Functional condition | Gain on A (B→A) | Gain on B (A→B) |
| --- | ---: | ---: |
| Both zero | 0 | 0 |
| A→B only | 0 | +G |
| B→A only | +G | 0 |
| Closed loop | +G | +G |

Here $G$ is the same selected positive GUI gain. Record the actual chosen value and the effective scaling. Acquire at least 1000 model ms baseline, the perturbation, and 2200 model ms after verified offset for each relevant clock. Use full finite uninterrupted windows; if offset is not known on B's clock, report only coarse observations there, not invented offset-relative rates. If neither supports quantitative timing, restrict the task to descriptive activity or external numerical reference.

**Measurement and assessment.** Following Part H, count reviewed spikes in [offset + 200, offset + 1200) and [offset + 1200, offset + 2200) model ms. For a given neuron, a proposed operational persistence criterion is at least one event in each eligible window after external drive returns to the fixed baseline, with the matched both-zero control silent in both windows. Report both counts, signed synaptic input, and last observed spike latency when defined. Continuing firing at the observation end is right-censored; never assign an exact termination time at the recording boundary. A valid window with no spike has count zero; if there is no post-offset spike the last-spike latency is undefined. Retain early transient activity separately. If a valid trial fails the criterion, report it as such; if timing, delivery or coverage is unresolved, mark not assessable. A comparison of the two neurons' precise phase, latency or simultaneity requires independent common-clock evidence. A gain intervention can support feedback dependence but neither the criterion nor a prolonged tail proves an asymptotically stable attractor.

| Topology / trial | Biases, gains, retention | Perturbation and offset provenance | Neuron / clock | Counts in windows 1 / 2 | Last spike / censoring | Outcome / QC |
| --- | --- | --- | --- | --- | --- | --- |
| Both-zero reference | | | | | | |
| A→B only | | | | | | |
| B→A only | | | | | | |
| Closed loop | | | | | | |

**Worked assessment (invented).** A verified zero-gain control has counts 0/0; a closed-loop trial has 8/3 with no additional external perturbation, no clipping and supported windows. The closed-loop trial meets the specified operational criterion for that neuron. It does not show indefinite persistence. A trial with 8/0 is transient under this criterion; an invalid second window cannot be interpreted as zero. Ask why the single-direction controls matter, and why residual synaptic current can prolong activity even without active feedback. The independent numerical feedback reference in the practical illustrates that recurrent positive gains do not guarantee continued activity; it is not a recording or a model of measured link delays.

**Differentiation and outputs.** If the class cannot complete the full matrix in 60 minutes, distribute conditions or use locally checked reference recordings with explicit source and version. Advanced groups repeat at a second pilot-approved gain and build an empirical regime map, preserving silence, transient responses, finite-window persistence and stop/invalid cases. External numerical feedback simulations must be labelled separately from the desktop emulator and hardware. Submit topology, complete trials and settings, eligibility, observed regime map and alternative explanations to NET-06 and EPI-02. Apply the relevant NET-F2 pilot checks in the practical; absence of persistence is a scientifically legitimate outcome. No new firmware, synchronisation feature or dataset is supplied by this module.

**Sources / connections / priority.** Sources: \[T1 Ch.10; T5 Chs.7–8; T6 Parts III–IV; O1; G1, G3\]. Natural follow-ons: NET-06, EPI-02. Development priority: Advanced specialised module. Boundary: Electronic loop delays and clipping can dominate; do not equate persistence with biological working memory without qualification.

## NET-04 — Reciprocal and lateral inhibition { #net-04 }

| **Concept / theme**        | Mutual inhibition can produce competition, alternation or winner-take-all-like behaviour.                                                                                                 |
|----------------------------|-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **Audience / context**     | Advanced undergraduate to master’s. Formal practical, workshop or modular course. Prior modules: NET-02, SYN-04.                                                                          |
| **Logistics**              | 60 min; 4–8; boards: 2 for live reciprocal loop; separate compatible recording sessions as available; optional external numerical analysis. Equipment: USB data cables, two compatible TRS cables. Fallback: locally reviewed recording or labelled numerical reference. |
| **Mode / stages**          | Multi-board experiment. Stages: 3–10, 11.                                                                                                                                                 |
| **Spikeling relationship** | 4 — Multi-board implementation; 3 — Hybrid board + Jupyter; 7 — Conceptual analogy                                                                                                        |

**Learning outcomes.**

- Draw reciprocal inhibition as two directed negative connections and distinguish it from a single feedforward inhibitory connection and biological lateral-inhibition circuitry.
- Establish matched independent firing references, then measure each neuron's rate change under one-way and reciprocal inhibition.
- Evaluate the effects of unequal drive and a temporary perturbation without equating a rate imbalance with switching, alternation or a winner-take-all attractor.
- Decide whether the recordings support own-clock rates, matched steady-state comparisons or common-clock temporal analysis; retain undefined and non-assessable results.

**Instructor preparation.** Use [Network with two units, Parts H–I](../../experiments/network-two-units.md) and [Controls and I/O](../../user-guide/controls-and-io.md). Pilot two compatible boards, two USB connections and two compatible TRS cables, with separate acquisition sessions where available. Power both boards down before wiring. Connect A Axon Output to B Synapse 1 and B Axon Output to A Synapse 1; never join outputs. Verify each direction separately at modest negative gain while the other receiving gain is explicitly zero. The desktop emulator does not support this recurrent topology. A labelled external numerical network or locally reviewed recording is an alternative, not a recurrent emulator configuration. Complete the applicable EPH-04 timing and EPH-06 range checks before quantitative work. No validated fallback dataset is supplied.

**Roadmap (60 min, proposed).**

1. **Predict and configure (10 min).** Draw the wiring with gains labelled on the receiving neuron. Use CC, Tonic Spiking, fixed supported speeds, retention 0.995 on both receiving channels, explicit zero noise and photogain, other drives isolated, STP and release Off and drugs cleared. Enable the Patch and receiving gain overrides. Pilot biases +8 and +7 a.u. on A and B; verify reproducible tonic firing with both gains zero. A symmetric +8/+8 comparison is an extension, not an interchangeable reference. Record actual parameters, board/GUI versions and timing evidence.
2. **Intervene on coupling (20 min).** Record both gains zero, one directed negative gain (label which), and reciprocal negative gain, starting at GUI -4 (effective -1 a.u.). Keep biases and other settings fixed; allow at least 1000 model ms of settling and review at least 1000 model ms of eligible observation per neuron. Target three repeats per condition; distribute conditions if necessary. Only explore -8 or -16 in an instructor-approved stable pilot; stop if clipping, unreliable capture or uncontrolled activity occurs. Record both current traces where available and return both gains to zero after each condition, allowing existing tails to decay. Do not remove live cables.
3. **Perturb and recover (10 min).** With the verified reciprocal gains fixed, briefly increase A's Patch command by +4 a.u. (pilot about 200 ms in A model time), then restore the original bias. Compare before and after the perturbation, and restore the gain-zero reference. A manual command is a coarse intervention; use an independently observed marker/common clock for transient comparisons. If B has no supported marker, report only its settled own-clock observations. Preserve attempts, failed recovery and exclusions.
4. **Quantify and interpret (20 min).** In each eligible finite interval, use the fixed reviewed Vm crossing detector and count events over the declared model duration. Calculate per-neuron rates, signed within-neuron contrasts and repeat summaries. Construct a regime table across tested gains and biases; describe both-active, unequal-rate, one-silent and both-silent observations, and keep invalid trials separate. Compare against the independently calculated feedback reference in Part J. A common timebase is needed for simultaneous dominance, alternation or switching claims; [NET-06](#net-06) develops phase analysis separately.

**Measurement and eligibility.** Use $f_i=1000N_i/T_i$ (Hz on the stated model clock) for eligible windows of $T_i$ ms. Compute $\Delta f_i=f_i^{\mathrm{loop}}-f_i^{\mathrm{control}}$ within each neuron at matched bias and exposure. Report individual repeats before mean/sample SD (undefined for fewer than two). With verified common timing and matched windows, define $Q=(f_A-f_B)/(f_A+f_B)$; $Q$ is undefined for zero denominator. Do not use independently started CSVs to estimate a transition time or instantaneous dominance. Record received-event evidence or an explicitly labelled incoming Vm proxy; a proxy is not a native TTL timestamp. Valid silence has zero count; missing, clipped or interrupted data have no valid rate. Record residual tails, unequal actual clocks and asymmetry of gain or bias. Unequal rates alone do not prove a persistent winner or a stable attractor.

| Condition / repeat | Bias A / B and directed gains | Clock(s), eligible ms | A count / rate | B count / rate | Signed current / rate contrasts | Interpretation / exclusions |
| --- | --- | --- | --- | --- | --- | --- |
| Both zero | | | | | | |
| One direction | | | | | | |
| Both negative | | | | | | |
| Perturbation / recovery | | | | | | |

**Worked assessment (invented).** With matched own-neuron references of 20 and 18 Hz, a reciprocal condition gives 15 and 15 Hz. The rate changes are -5 and -3 Hz; both neurons remain active. This supports suppression relative to each reference, not a winner-take-all result. If the observations share a verified common clock and matched windows, $Q=0$; equality of rates still does not establish synchrony. Ask how a biased sender, unmatched speeds or a single inhibitory edge could explain a different outcome.

**Differentiation and outputs.** Submit wiring, settings, complete repeat-level measurements, one causal comparison and an observed regime map (not a theoretical bifurcation diagram). Advanced groups compare symmetric and asymmetric bias, a second pilot-approved gain or perturbations to either neuron, keeping control conditions separate. A claim of winner-take-all-like dynamics requires an explicit operational dominance criterion, repeatability, persistence and perturbation controls; no such outcome is required to pass the activity. Use NET-F2-01–03, NET-F2-05 and NET-F2-07 in the practical for pilot review. Provide the regime table and timing caveats to NET-05 and NET-06.

**Sources / connections / priority.** Sources: \[T1 Ch.10; T5 Chs.7–8; T6 Parts III–IV; O1; G1, G3\]. Natural follow-ons: NET-05, NET-06. Development priority: High-priority extension. Boundary: Small deterministic circuit is an analogy to circuit motifs, not a cortical lateral-inhibition preparation.

## NET-05 — Disinhibition { #net-05 }

| **Concept / theme**        | Inhibiting an inhibitory pathway can release a downstream unit from suppression.                                                                                                          |
|----------------------------|-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **Audience / context**     | Master’s/intensive workshop. Formal practical, workshop or modular course. Prior modules: NET-02, NET-04, MET-03.                                                                         |
| **Logistics**              | 60 min; 4–8; boards: 3 for live chain; separate compatible recording sessions as available; optional external numerical analysis. Equipment: USB data cables, two compatible TRS cables. Fallback: locally reviewed recording or labelled numerical reference. |
| **Mode / stages**          | Multi-board circuit. Stages: 3–10, 11.                                                                                                                                                    |
| **Spikeling relationship** | 4 — Multi-board implementation; 3 — Hybrid board + Jupyter; 7 — Conceptual analogy                                                                                                        |

**Learning outcomes.**

- Draw the three-unit directed chain A inhibits B, B inhibits C, and predict the conditional effect of suppressing B on the inhibitory input to C.
- Establish the B-to-C and A-to-B pathway effects independently using matched zero-gain controls and verify both receiving current signs.
- Compare B and C rates and C's inhibitory current during matched A-drive and pathway interventions; distinguish reduced inhibitory drive from a demonstrated downstream rate increase.
- Formulate a bounded causal conclusion using both pathway controls, repeat-level evidence, independent-clock limitations and valid contrary outcomes.

**Instructor preparation.** Use [Network with two units, Part J](../../experiments/network-two-units.md), the signed-gain practical and [Controls and I/O](../../user-guide/controls-and-io.md). The live motif needs three compatible physical boards, USB power/data connections and two compatible TRS cables. Power down before connecting A Axon Output to B Synapse 1 and B Axon Output to C Synapse 1. No direct A-to-C connection. Confirm each directed pathway separately with the other gain at zero. The two auxiliary-to-main connections in the desktop emulator cannot implement this chain. If only two boards are available, demonstrate the two edges in separate experiments, or use a clearly labelled external numerical reference/local validated dataset; do not claim a three-unit experiment was executed. Arrange separate acquisitions as supported; no cross-board clock synchronisation is implied.

**Roadmap (60 min, proposed).**

1. **Predict and establish baselines (10 min).** Sketch A --| B --| C and mark gains at the receiving synapses. Use CC, Tonic Spiking, both retention values 0.995, fixed supported speeds, STP and release Off, drugs cleared and other inputs explicitly isolated. Pilot A silent at 0 a.u. and B and C tonic at +8 a.u., with receiving gains zero. Confirm actual firing and record effective control ownership. Set one verified negative receiving gain at a time (start GUI -4), then restore zero and allow tails to decay. Adjust only during the pilot; fix the selected gains and biases for comparisons.
2. **Establish inhibition (10 min).** With A silent, enable B-to-C inhibition and document B's activity, C's signed receiving current and C's rate relative to its gain-zero reference. Enable A-to-B inhibition at the selected negative gain while A is silent, then recheck the reference. Do not require C to become silent; record the actual degree of suppression and note if it is absent.
3. **Test disinhibition and controls (25 min).** Drive A with a pilot +12 a.u. sustained for at least 2000 ms in A model time, then return to zero. Use a fixed accepted A command for each matched trial. Compare the connected chain with an A-drive control (A-to-B gain zero, B-to-C unchanged) and a downstream-pathway control (B-to-C gain zero, A-to-B unchanged). Include A-silent references and recovery. Keep the physical topology and all other settings unchanged; gain zero disables future increments, not previous current. Acquire at least three eligible repeats per condition or explicitly report incomplete coverage; distribute the matrix among pre-piloted stations if needed. Observe B's suppression and C's inhibitory current separately from C's output. Stop, neutralise gains and drives and power down if capture is unreliable or activity is uncontrolled.
4. **Analyse and report (15 min).** Select comparable settled windows (pilot 1000 model ms) on each available clock, with evidence of the condition and settled delivery. Calculate individual B/C rates and C's mean signed synaptic input. Compare across both controls and the connected condition; state whether C's firing was released, unchanged or decreased. Save original recordings, sidecars, control state, actual command order, trial counts and deviations. Transient causal timing requires independently validated common timing; otherwise restrict conclusions to steady observations.

**Measurement and eligibility.** Use the same reviewed Vm event criterion and duration within each neuron and condition; rate is $1000N/T$ for $T$ in model ms. For C with a negative input, less-negative signed current indicates reduced mean inhibitory drive in this isolated current-based configuration. Measure $\Delta f_B$, $\Delta f_C$ and the mean signed-current contrast in C between the connected A-active arm and the matched A-drive control (A-to-B gain zero). Keep the B-to-C zero-gain control separate. Compare settled own-clock windows only when the intervention is supported; do not subtract absolute timestamps from separate CSVs or treat independent board rates as simultaneous. Report each repeat, mean and sample SD where defined. Valid silent observations contribute zero rates; invalid or unobserved values remain undefined. Retain null and contrary findings rather than tune gains after looking at the formal results. A reduction in B's rate without evidence that C's inhibitory current decreases is insufficient to identify a mediated effect; even reduced inhibitory input need not increase C's firing.

| Condition | A drive | A→B gain | B→C gain | B rate | C signed input | C rate | Clock / exclusions |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Independent reference | 0 | 0 | 0 | | | | |
| Inhibition reference | 0 | negative | negative | | | | |
| Connected chain | active | negative | negative | | | | |
| A-drive control | active | 0 | negative | | | | |
| Downstream-pathway control | active | negative | 0 | | | | |
| Recovery | 0 | negative | negative | | | | |

**Worked assessment.** In the labelled independent numerical reference in Part J, the matched A-active interval gives A/B/C counts of 32/16/16 with both effective gains -4, versus 32/21/18 with the A-to-B edge disabled. The interval is 1000 ms, so the count and model-time Hz values coincide. B's rate falls by 5 Hz but C's falls by 2 Hz; this is not evidence of downstream firing release. The calculation does not supply a measured C current contrast. Ask which additional recordings and pathway controls are needed and why a double negative is a prediction about the pathway, not a guaranteed firing-rate result. These are numerical reset counts from an external calculation, not physical board or GUI data.

**Differentiation and outputs.** Submit a directed intervention diagram, motif/control table, repeat-level results, an evidence-based statement about inhibition release and its limits, and a recovery/shutdown log. For a shorter demonstration use separate edge checks and the labelled numerical table, without claiming physical chain validation. Advanced groups can investigate bias or gain dependence with a predeclared matched matrix and review B's current, B's event evidence and C's received input. Evaluate NET-F2-01–03 and NET-F2-06–07 before classroom release. Preserve the evidence for NET-07 and EPI-03; functional disinhibition does not identify a biological pathway or cell type.

**Sources / connections / priority.** Sources: \[T1 Ch.10; T5 Chs.7–8; T6 Parts III–IV; O1; G1, G3\]. Natural follow-ons: NET-07, EPI-03. Development priority: Advanced specialised module. Boundary: Requires careful sign and baseline control; functional disinhibition does not identify biological pathways.

## NET-06 — Oscillation, central-pattern-generation analogy and synchrony { #net-06 }

| **Teaching intent** | Compare temporal coordination under independent, directed and reciprocal coupling; distinguish intrinsic firing from network-generated rhythms. |
| --- | --- |
| **Audience / prerequisites** | Advanced undergraduate to master’s; NET-03 or NET-04, EPH-04. |
| **Logistics** | 60 min; 4–8 learners; two compatible physical boards and two verified TRS cables for a reciprocal loop, GUI sessions, common-clock acquisition or a justified receiver-clock waveform proxy, worksheet or Python. Optional third or fourth board for extended motifs; separate numerical alternative if timing is unavailable. |
| **Mode / stages** | Multi-board + Jupyter; stages 3–10, 11. |
| **Spikeling relationship** | 4 — Multi-board implementation; 3 — Hybrid board + Jupyter; 8 — External computational comparison. |

**Learning outcomes.** By the end, learners can:

- Distinguish intrinsic rhythmic firing, common-input entrainment and coupling-dependent coordination using matched controls.
- Identify the clock and event convention for both channels and construct a two-row raster from eligible common-time observations.
- Calculate reference-cycle phase, mean resultant length and circular mean direction, retaining empty/multiple-event cycles and reporting undefined cases.
- Compare rates, phase distribution and phase slips across zero-gain, directed and reciprocal conditions without equating similar rates with synchrony.
- Explain why a short observation, high phase concentration or alternating spikes do not by themselves establish a central pattern generator, a stable attractor or a biological circuit identity.

**Instructor preparation.** Use Part K of [Network with two units](../../experiments/network-two-units.md) and its NET-F3-01–04, NET-F3-07 checks, the prior reciprocal inhibition practical and [EPH-04](electrophysiology.md#eph-04). Prepare two commissioned boards with verified directed connections, explicit gain ownership and a tested common-clock acquisition route. Follow [Controls and I/O](../../user-guide/controls-and-io.md) before connecting external instrumentation. Distinguish external wall time from model time; use independently established conversion only when appropriate. For a receiver-clock proxy, verify incoming analogue Vm crossings against available observations and state the uncertainty; do not identify a proxy as an accepted digital edge or use it for exact propagation delay. Without adequate timing, restrict the live exercise to separate rates and use the explicitly calculated D7 reference or locally piloted common-clock recordings for phase analysis. No validated fallback dataset is assumed to ship with this module. The desktop emulator permits auxiliary-to-main analysis on its shared clock, not a recurrent loop.

**Roadmap (60 min, proposed).**

1. **0–8 min — Predict.** Draw the physical reciprocal negative-gain loop and a directed control. Predict possible equal-rate independent firing, mutual suppression, phase locking or alternation. State what observations would discriminate these cases.
2. **8–18 min — Prepare and verify.** Use the NET-04 wiring and safe power-down procedure. Establish both Tonic Spiking models in CC with pilot biases +8 and +7 a.u., fixed speeds, matched retention 0.995, noise, photogain and unrelated inputs zero, STP and release Off and drugs cleared. At gain zero verify independent firing, timebase and event provenance. Avoid periodic common input, or document and control it separately.
3. **18–35 min — Acquire.** Compare zero gain, one directed inhibitory connection and both directions active at GUI gain -4; stronger -8 or -16 are optional piloted settings only. Aim for 1000 ms settling and at least 5000 ms valid model-time observation, extended until at least 20 complete reference cycles and 20 eligible target events where feasible; for external acquisition use sufficient matched wall-time coverage with appropriately labelled rates. Obtain three eligible repeats per condition across compatible stations or an extended session; never present pooled incompatible clocks as one recording. Restore gain zero and recover between runs. Log saturation, unstable capture and missing data; neutralise gains and drives and power down if needed.
4. **35–48 min — Analyse.** Use one inspected detector per signal and declared event provenance. Plot rasters, counts/rates, ISIs, target events per reference cycle and phase distributions. For each target event $b_j$ in a complete eligible reference cycle $[a_i,a_{i+1})$, calculate $\phi_j=2\pi(b_j-a_i)/(a_{i+1}-a_i)$. Compute $z=m^{-1}\sum_j e^{i\phi_j}$, $R=|z|$ and direction $\arg z$ modulo $2\pi$. Exclude incomplete cycles and gaps, not valid empty cycles. Report the total complete cycles and eligible target events $m$; if $m=0$, $R$ is undefined; if $R$ is numerically zero, direction is undefined. One event cannot establish locking. Compare conditions on the same measurement basis and flag timing or proxy limitations.
5. **48–60 min — Interpret and assess.** Compare the observed phase distribution and rate changes with independent controls and the labelled numerical table in Part K. Inspect slips, empty cycles and multiple events; assess whether rhythmic activity survives removal of common stimulation or coupling. Return the controls to neutral, save the recovery observation and retain the acquisition files.

**Learner evidence.** One row per condition and repeat: topology and directed gains; backend and versions; biases, retention and speeds; event provenance and clock; eligible observation duration and counts per neuron; complete cycles and eligible target events; empty/multiple-event cycles; rates with time units; phase concentration and direction (or undefined reason); phase slips; exclusions. Preserve original CSVs, sidecars when present, external recordings, event tables and calculations in separate derivative files. Do not combine independent CSV timestamps or treat nominal sample indices as evidence of loss-free hardware recording.

**Worked assessment.** Reference events at 0, 50, 100, 150 and 200 ms define four complete cycles. Target events at 0, 50, 100 and 150 ms yield $R=1$ and mean 0 degrees; events at 25, 75, 125 and 175 ms yield $R=1$ and mean 180 degrees. A third sequence at 0, 62.5, 125 and 187.5 ms yields four equally spaced phases, $R=0$ and undefined direction. These are arithmetic examples. Ask why neither equal rates nor $R=1$ proves causality or a 1:1 rhythm. In the independent D7 synchronous calculation, effective reciprocal gain -2 gives $R=1$ and mean phase 229.1 degrees, not exact anti-phase. Retain the source's event count, timebase and model assumptions rather than interpret it as a physical measurement.

**Differentiation and outputs.** Submit an annotated raster, circular histogram or phase plot, repeat-level rate/phase table and an evidence-based stability note. For a short session distribute the gain conditions among groups with compatible setups; use the arithmetic sequences as a non-code route. If a hardware timing route is unavailable, the quantitative phase portion is numerical or explicitly proxy-limited, not a validated physical synchrony experiment. Advanced learners can test bias asymmetry or changed initial history, swap reference and target, and evaluate a stated null with valid-segment surrogates while accounting for dependence. A high $R$ is event-weighted and does not resolve bimodality or n:m locking by itself. A periodic response driven by external input or intrinsic firing does not alone identify an emergent network oscillator; CPG terminology is analogical.

**Sources / connections / priority.** Sources: \[T1 Ch.10; T5 Chs.7–8; T6 Parts III–IV; O1; G1, G3\]. Natural follow-ons: DAT-07, CMP-08. Development priority: Advanced specialised module. Boundary: Timing, latency and saturation require validation; CPG terminology is analogical.

## NET-07 — Neural logic and temporal computation { #net-07 }

| **Teaching intent** | Test conditional AND-, OR- and inhibitory-gating-like behaviour using fixed receiver settings and verified event timing. |
| --- | --- |
| **Audience / prerequisites** | School to master’s; SYN-04, SYN-05; EPH-04 for quantitative timing. |
| **Logistics** | 60 min; 4–8 learners; three compatible physical boards, USB data cables and two compatible TRS cables, or two emulator auxiliaries feeding one main neuron; GUI, worksheet or Python. Optional locally piloted recordings or labelled independent numerical examples for unresolved event timing. |
| **Mode / stages** | Multi-board challenge; stages 3–10, 11. |
| **Spikeling relationship** | 4 — Multi-board implementation; 3 — Hybrid board + Jupyter; 7 — Conceptual analogy. |

**Learning outcomes.** By the end, learners can:

- Draw two independent directed inputs onto a receiving neuron and predict four-case AND-like, OR-like and inhibitory-gating hypotheses.
- Distinguish observed input events from requested stimuli and independently test a gain-zero pathway control.
- Define a reproducible trial anchor, input window, output window, quiet reference and event-based binary response; distinguish valid absence from invalid or missing observations.
- Calculate response fractions and conditional latency across all four input combinations; test observed signed delays and explain how a change of gain or history alters the operational result.
- Interpret a truth table as conditional on the tested neural state and timing, not a general digital logic gate.

**Instructor preparation.** Use Part L of [Network with two units](../../experiments/network-two-units.md) and [Synapses and inputs](../../experiments/synapses-and-inputs.md), Parts E–F. Verify the two directed connections independently with gain-zero controls and prepare a reproducible source activation protocol on the intended backend. Physical cables run from A Axon Output to B Synapse 1 and C Axon Output to B Synapse 2; power down before patching. The emulator's two auxiliaries share a numerical clock, but enabling both connections does not create an arbitrary independently scheduled event generator. Confirm observable presynaptic events and recovery before class. Use receiver-clock evidence or an independently verified common timing route; uncertain proxy event order or multiplicity makes precise logic/timing claims not assessable. A matched 00 anchor is essential. Prepare the independent numerical example as an arithmetic fallback; no validated recording or ready-made notebook is assumed available.

**Roadmap (60 min, proposed).**

1. **0–8 min — Predict.** Draw the convergent motif, choose an AND-like or OR-like hypothesis, and complete its four expected rows. Explain why 00 must be a measured no-event condition rather than a missing file or merely zero receiving gain.
2. **8–18 min — Verify.** Use Tonic Spiking, CC, pilot receiver bias +1 a.u. with quiet no-input reference, explicit matched retention 0.995, STP/release Off, cleared drugs and other inputs zero. Check both pathways independently at gain zero and nonzero. Pilot GUI +8 on both channels (effective +2 a.u.) for AND-like or +16 (effective +4 a.u.) for OR-like only if stable. Freeze gain, bias and all other settings within the selected truth-table experiment.
3. **18–36 min — Acquire.** Use one verified event per intended active source. Predeclare a common-time anchor (first intended observed event, or matched marker/time for 00); require 200 ms quiet baseline on the receiver and source channels. For initial trials, input 1 means exactly one eligible event in [anchor, anchor + 5 ms] on that channel and input 0 means none; require no additional events in the full 100 ms response window. For 11 require the observed absolute lag at most 5 ms. Retain the actual signed lag and clock. Require at least 500 ms between trial windows and recovery to the same baseline. Balance condition order and aim for at least five eligible trials each; use distributed groups or an extended session if needed. If exact timing cannot be controlled, bin observed eligible pairs rather than assign nominal stimulus delays. Mark insufficient cases incomplete.
4. **36–50 min — Measure.** With the same reviewed Vm crossing rule, output 1 means at least one receiver event in [anchor, anchor + 100 ms); output 0 means a complete valid silent response. For each input pair report $k/n$ (responders / eligible trials), attempted and excluded counts, counts/rates and latency from anchor among responders only. With $n=0$, response fraction is undefined; silent latency is undefined. Compare the observed table with the predeclared hypothesis without re-tuning settings per row. Keep timing-uncertain cases separate from valid zeros.
5. **50–60 min — Interpret.** Compare with the numerical reference below and Part L. Identify one timing/history-dependent failure case and propose a discriminating control. If comparing another gate or inhibitory gating, treat it as a separate matched experiment; restore neutral inputs, stop acquisition and power down before altering cables.

**Logic hypotheses.** These are idealised target outputs, not accepted observations.

| Input A | Input C | AND-like | OR-like | A AND NOT C |
| ---: | ---: | ---: | ---: | ---: |
| 0 | 0 | 0 | 0 | 0 |
| 1 | 0 | 0 | 1 | 1 |
| 0 | 1 | 0 | 1 | 0 |
| 1 | 1 | 1 | 1 | 0 |

**Learner evidence.** Trial-level table: source and receiver versions/settings; gain/retention/bias; anchor and timebase; independent event evidence for A/C, signed lag and eligibility; observed input bits; receiver count, binary response, conditional latency; exclusions. Summarise all four rows with eligible/attempted counts and response fractions, keeping missing observations explicit. Preserve source files, reviewed events, trial boundaries and derivative results. Label detector crossings, analogue proxies and native event flags correctly. Do not infer native event timing from the receiving current alone.

**Worked assessment.** The independent D7 single-receiver calculation uses a +1 a.u. bias, two static synapses with $D=0.995$ and ideal single events at 1000 ms on a shared 0.1 ms grid. At effective gain +2 a.u. on each channel, the counts in a fixed 100 ms window for 00, 10, 01, 11 are 0, 0, 0, 1; at +4 a.u. they are 0, 1, 1, 1. For the +2 condition, observed ideal delays 0, 5, 10, 20 and 50 ms yield respectively 1, 1, 1, 0 and 0 resets; the change is bracketed only between the tested delays 10 and 20 ms. These are imposed ideal events and numerical resets, not actual auxiliary-neuron or board recordings. Ask why a valid 11 trial without a receiver event is a nonresponse, whereas an unresolved second input is not a valid 11 trial. No inhibitory-gating numerical result is claimed by this example.

**Differentiation and outputs.** Submit the empirical truth table (response fractions, not forced Boolean values), topology and timing diagram, and a limitation statement. For a shorter demonstration use one gate configuration; distribute rows across matched stations, or use the labelled numerical example without claiming live acceptance. Advanced groups can investigate coincidence bins 0–5, >5–10, >10–20 and >20–50 ms at fixed settings, expanding the input window to [anchor, anchor + 50 ms] while retaining the fixed 100 ms output window, quiet baseline, single-input and 00 controls. Report signed offsets and do not claim sub-tick order. For A AND NOT C, verify A-only excitation, use negative C gain and test all four rows at fixed bias and gains. No direct observation of general Boolean computation or a dendritic mechanism follows from these conditional patterns.

**Sources / connections / priority.** Sources: \[T1 Ch.10; T5 Chs.7–8; T6 Parts III–IV; O1; G1, G3\]. Natural follow-ons: OSC-02, CMP-09. Development priority: High-priority extension. Boundary: Neural computation is graded and temporal; Boolean labels are simplified operational descriptions.

## Network family pilot acceptance

Use the [experimental acceptance register](../experimental-acceptance.md) and the NET-F1, NET-F2 and NET-F3 criteria in [Network with two units](../../experiments/network-two-units.md). The following family checks combine evidence from those practicals; they are not additional executed acceptance tests.

| Check | Required evidence before instructor release |
| --- | --- |
| NET-T01 | Revision-specific compatible wiring, gain ownership and individual directed-path checks; physical and virtual topology explicitly distinguished. |
| NET-T02 | Matched independent, zero-gain and pathway controls; quiet or spiking reference as appropriate, unchanged comparison variables and recovered baselines. |
| NET-T03 | Declared event source and clock; complete eligible intervals, valid zero versus undefined, no unsupported cross-board timestamp subtraction. |
| NET-T04 | Feedback/competition/disinhibition conclusions supported by the relevant intervention and pathway controls; contrary responses retained, persistence censoring and saturation handled. |
| NET-T05 | Phase calculation uses complete cycles, counts and undefined cases correctly; repeated controls address common drive, phase slips and event multiplicity. |
| NET-T06 | Logic trial anchors, all four input cases and observed lags reviewed; insufficient timing and incomplete trials distinguished from valid logical zeros. |
| NET-T07 | Original files and derivative analyses preserved, instructor-tested equipment/time budget, documented fallback route, recovery and safe shutdown. |

**Status:** source-reviewed teaching designs and labelled independent numerical references. Actual hardware, emulator and instructor pilots remain pending in this register; a numerical result or a successful documentation build does not close an empirical gate.
