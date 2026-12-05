# Outreach and educator practice

!!! info "Curriculum status"
    OSC-01–02 are source-reviewed pilot facilitation specifications, including reusable draft challenge cards. Station checks, learner pilots, accessible alternatives and instructor acceptance remain pending.

[Return to the module catalogue](index.md)


**Family source cluster:** \[T3 Chs.2–5; G1; O7 Communication guidance\]

## OSC-01 — Explain a spike without a black box { #osc-01 }

| Element | Pilot specification |
| --- | --- |
| Concept | An input changes the state of a computational neuron; sufficiently strong drive can produce discrete model spikes. |
| Audience | Public and school outreach; no prior module required. |
| Logistics | 30 min; flexible groups sharing 1–3 boards; USB power; GUI optional; no acquisition dataset required for the introductory route. |
| Mode / stages | Outreach demonstration; stages 1–3, 10–12. |
| Spikeling relationship | 1 — Direct physical implementation; 2 — Direct board + GUI; 7 — Conceptual analogy. |
| Learner output | One-sentence explanation with an observation and a limitation. |

### Learning outcomes

By the end, a participant can predict the effect of changing one input, distinguish a quiet response from a visible spike indication, describe what happened using evidence, and identify the board as an electronic implementation of a mathematical neuron rather than a living cell. A more experienced learner can distinguish model Vm from its LED/sound representation and explain why an operational threshold depends on the initial state, preset and input history.

### Prepare the station

Use [Prepare a class](../classroom-setup.md), [Controls and I/O](../../user-guide/controls-and-io.md) and [Lab 01](../lab-handouts/lab-01-getting-started.md). Choose a compatible commissioned board, verify its revision and firmware, secure the USB cable and keep connectors and exposed conductors out of uncontrolled handling. No biological preparation or external signal source is needed. The facilitator performs wiring with power disconnected; never connect two outputs. The board-only demonstration requires a verified physical Patch control, a quiet reference and a repeatable visible spike indication on the actual revision. Do not assume the same button order or RGB colour mapping across boards. Verify that indicators are enabled if used; avoid using continuous flashing or loud sound as a requirement for participation. Offer a muted station and a static trace or accessible verbal/text description instead of relying on colour, flashing or sound alone. Ask before enabling the buzzer. A learner may direct the facilitator rather than manipulate the board.

For the GUI route, select CC and Tonic Spiking on a compatible source, check active command ownership, disable unrelated drive (noise, synaptic, optical and stimulus contributions and virtual drugs where supported), and verify a quiet reference. Use the physical Patch knob only when the GUI does not own it; for the GUI-command route enable Patch override and use direct model current. Confirm effective total input and Vm. Keep one mode and speed throughout. For a board-only station, use the revision-specific control instructions and locally established knob positions; no numerical current or Vm is inferred from knob angle, sound or LED brightness. If the baseline cannot be controlled without the GUI, switch to the checked GUI route.

| Reference position / command | Instructor pilot observation |
| --- | --- |
| Quiet reference | No indicated spikes over the chosen observation; source is demonstrably running. |
| Small positive drive | Look for a change in Vm if GUI available; a silent LED alone cannot distinguish subthreshold depolarisation from unchanged Vm. |
| Stronger positive drive | At least one observable model event; no universal knob position or threshold is prescribed. |
| Restore reference | Verify recovery before repeating; retain any unexpected persistence or adaptation. |

Mark the actual settings in the station log. For a compatible GUI source, start with small positive commands (+1 a.u., then +2 a.u. if needed), increase in modest supported steps during the pilot, and select two repeatable levels. These are proposed screening commands, not calibrated currents or guaranteed thresholds. If a smaller level already spikes, choose another suitable level or document that a subthreshold example was not obtained. Do not make the visitor hunt for a predetermined answer. Prefer a modest, comfortable firing pattern to fast flashing. For a public audience no quantitative timing claim is needed; if measuring firing rate or latency, complete [EPH-04](electrophysiology.md#eph-04) first and use recorded model time, not seconds counted from the buzzer.

### Facilitation sequence (30 minutes)

| Time | Activity | Observable evidence |
| --- | --- | --- |
| 0–5 min | Show the board, locate the input and output indication, introduce the model. | Participant identifies one controllable input and one observable output. |
| 5–10 min | Ask for a prediction at the small and stronger drive. | Prediction stated before intervention. |
| 10–18 min | Compare quiet, small and stronger drive; restore reference between attempts. Rotate operator and observer. | Actual observation recorded for each condition. |
| 18–24 min | Repeat one chosen intervention after recovery. Invite a contrary prediction or a different explanation. | Repeat observation and any discrepancy. |
| 24–30 min | Ask the participant to explain the result and distinguish the model from a real neuron. | Evidence-based explanation and limitation. |

For a drop-in event, use a 3–5 minute subset: identify input/output, predict, make one checked change, observe, restore reference and explain. This is a shortened encounter, not completion of the full module. Do not attempt quantitative timing or multiple new connections in that format.

### Visitor observation card (draft)

**Question:** What changes when we give this model neuron a stronger input?

| Condition | My prediction | What I observed | Observation method / not observable |
| --- | --- | --- | --- |
| Reference | | | |
| Small drive | | | |
| Stronger drive | | | |
| Return to reference | | | |
| Repeat | | | |

**Explain:** I changed ___; I observed ___; this suggests ___ in the model. It does not show ___ about a living neuron.

An example explanation, conditional on the actual observations: “Increasing the input made the electronic neuron model produce spikes; the light or sound indicates those model events, not an electrical recording from a living brain.” For a younger participant, describe the model as a rule that changes its internal state in response to an input and sometimes produces an event. Avoid the claim that every input produces a spike, that a stronger input necessarily makes each spike larger, or that a quiet indicator proves inactivity. For advanced participants, inspect the Vm trace and contrast event frequency and event amplitude with fixed preset and observation windows. No biological channel or receptor mechanism is established.

### Evidence and fallback

Assess whether the participant makes a prediction, identifies an observation and states the model limitation. Accept spoken, drawn or written answers; assess reasoning rather than familiarity with technical vocabulary. If the live station stops responding, mark the observation unavailable and use a previously checked static trace, a known working emulator or a constructed explanation labelled as such. A prepared fallback is an instructor responsibility; this specification does not supply a validated dataset. No visitor identity, image or recording is needed to assess the activity. Do not claim that a fallback demonstration was a successful hardware trial.

**Sources / connections / priority.** Sources: \[T3 Chs.2–5; G1; O7 Communication guidance\]. Follow-ons: [OSC-02](#osc-02), [FND-01](foundations.md#fnd-01). Priority: Outreach module. Boundary: the electronic representation is not a literal neuron or a calibrated biological measurement.

## OSC-02 — Facilitate challenge cards and teacher-led inquiry { #osc-02 }

| Element | Pilot specification |
| --- | --- |
| Concept | Inquiry cards scaffold prediction, controlled manipulation, evidence and explanation; teachers adapt the challenge rather than prescribe the answer. |
| Audience | Teacher training and outreach staff; prior OSC-01 or FND-01. |
| Logistics | 60 min; flexible groups; 1–3 compatible boards; GUI optional for qualitative threshold activity, recommended for other cards; verified compatible TRS cable for multi-board work and appropriate optical accessory only where needed. |
| Mode / stages | Educator workshop; stages 1–3, 10–12. |
| Spikeling relationship | 1 — Direct physical implementation; 4 — Multi-board implementation; 7 — Conceptual analogy. |
| Learner output | Adapted challenge card, facilitation plan and pilot evidence record. |

### Learning outcomes and preparation

Educators select a feasible question for their audience and station, identify the control and observable response, support a prediction before manipulation, respond to unexpected results without supplying an answer, and state what the model can and cannot establish. They prepare one challenge with a reference, controlled intervention, recovery and an accessible fallback. Use [OSC-01](#osc-01) for general station preparation. Read [Experimental protocol standard](../../experiments/index.md#experimental-protocol-standard), [Assessment and learner evidence](../assessment-rubrics.md), and the specific experimental reference for the selected card. Validate the settings and actual wiring in advance. The challenge bank below contains draft prompts; do not assume that all four activities can be completed in one workshop or that every board revision implements all controls.

### Challenge bank (draft cards)

#### Card A — Can you make the model spike?

**Equipment:** one board; GUI optional for qualitative observation. **Question:** can two different input strengths produce different observable activity? Establish a quiet CC reference, use the pilot-verified small and stronger Patch positions/commands and keep preset, other drives and speed fixed. Ask for a prediction before changing the control. Return to reference and repeat one condition. Record indicated events or Vm evidence, and whether the reference returns. If the participant only sees a status indication, describe its limitations. The result illustrates excitability; it does not determine a universal physiological threshold. Link: [Lab 01](../lab-handouts/lab-01-getting-started.md).

#### Card B — Can one model reduce another's activity?

**Equipment:** two compatible boards, one verified TRS cable; GUI recommended. **Question:** does a negative synaptic gain reduce firing under a matched receiver drive? The facilitator powers off both boards before connecting sender Axon Output to receiver Synapse 1 input; verify direction, ground convention and compatibility from [Controls and I/O](../../user-guide/controls-and-io.md). Establish a stable spiking receiver with a fixed positive Patch drive, and a repeatably spiking sender. Begin with receiver gain zero, compare a small negative gain in the supported controls, then restore zero and verify recovery. Keep sender activity, receiver bias and other inputs fixed; verify active ownership and effective current polarity. If using the V3 GUI, a negative gain of −4 is a proposed pilot starting point, not a guarantee of suppression; use the tested level on the target build. Record sender and receiver indications and, when available, the signed synaptic input and Vm. A reduced receiver firing rate is a functional model result, not evidence for a specific inhibitory transmitter or receptor. If the receiver does not fire in the reference or sender changes unpredictably, the contrast is incomplete. Link: [Synapses and inputs](../../experiments/synapses-and-inputs.md) and [NET-02](networks.md#net-02).

#### Card C — Does light always excite the model?

**Equipment:** one compatible board with photodiode, steady diffuse non-laser light or controlled compatible LED accessory; GUI recommended. **Question:** what changes when illumination and the signed Photo-gain are varied separately? Hold orientation and distance stable; use a fixed ambient reference established at startup and allow recovery. First compare reference and illuminated conditions with zero gain; then repeat at a pilot-tested positive gain with a quiet baseline and other inputs fixed. For an extension compare a negative gain at the same illumination; a spiking baseline may be needed to observe inhibition. Change one variable at a time, keeping light exposure moderate and avoiding direct bright light in eyes. If using the board's stimulus LED cable, connect it with power off, distinguish the stimulus LED from the status LEDs and verify a compatible positive optical command. Record observed light, effective gain and response, and do not infer irradiance or negative light from a command. This is a photodiode-to-model-input analogy, not a retinal transduction experiment. Link: [SEN-01](sensory-neuroscience.md#sen-01) and [SEN-03](sensory-neuroscience.md#sen-03).

#### Card D — Can two inputs act together?

**Equipment:** three compatible boards for two simultaneous physical inputs, two verified TRS cables, GUI recommended. Two boards alone can support a one-input demonstration, not this two-independent-input design. The facilitator powers off and connects sender A to receiver Synapse 1 and sender C to receiver Synapse 2; no outputs are joined. **Question:** can two individually weak excitatory inputs produce a stronger combined response? Establish a quiet receiver and verify each sender independently, pilot a fixed positive gain for each route with a consistent receiver bias, and compare neither, A only, C only and both active. Keep receiver settings fixed; confirm which sender actually produced events. Restore reference between comparisons. A qualitative result concerns joint drive under the tested conditions; do not assert temporal coincidence, a Boolean truth table or a reliable AND gate merely because both senders were enabled. An advanced extension requires verified event pairing, matched observation windows and common timing as in [NET-07](networks.md#net-07) and [SYN-04](synapses.md#syn-04). Where only one board is available, use Card A or a checked emulator feedforward setup, explicitly labelled as a different pathway.

### Workshop sequence (60 minutes)

| Time | Facilitation task | Evidence |
| --- | --- | --- |
| 0–10 min | Observe a short OSC-01 demonstration; identify what is model, input and representation. | One misconception and a corrected explanation. |
| 10–20 min | Choose a card; identify equipment, reference and intervention, check safety and accessible alternatives. | Station and feasibility checklist. |
| 20–35 min | Adapt the card for a selected audience; pilot one contrast and recovery. | Actual settings, predicted and observed results, deviations. |
| 35–50 min | Microteach in groups: facilitator, learner and observer; exchange roles or pair groups. | Learner prediction, manipulation, evidence and explanation; observer feedback. |
| 50–60 min | Revise the card, record boundaries and decide whether the activity is ready for further pilot or blocked. | Revised card, fallback plan and acceptance status. |

The 60-minute workshop develops one card per group. Distribute different cards only when enough commissioned stations, compatible cables and supervision are available. If wiring or recovery consumes the session, complete the protocol review without pretending to have acquired evidence. Avoid treating the class schedule as model time.

### Adaptation and facilitator prompts

| Learner need | Adaptation |
| --- | --- |
| First encounter | One control, two conditions, prediction by drawing or choosing words; describe the observation. |
| School science | Explicit reference, controlled repeat, explanation using input and output; distinguish the analogy. |
| Undergraduate | Signed command/units and actual current, annotated saved trace; fixed observation window after timing validation. |
| Educator or advanced learner | Design a counterexample, identify confounds, evaluate the reference and revise the protocol. |
| Sensory or motor access | Offer mute, no flashing, static annotated trace, spoken/text instructions and facilitator-operated controls; avoid colour-only or sound-only evidence. |

Use prompts such as “What did you change?”, “What stayed the same?”, “How would you tell whether that happened again?”, and “What else could explain this observation?”. Ask the learner to distinguish a failed prediction from an invalid observation. Avoid rewarding agreement with an expected outcome. For quantitative claims, apply EPH-04 and DAT-03 before calculating rates or event times. Record attempts, valid observations and reasons for missing evidence rather than counting missing responses as zero.

### Reusable educator card template

| Field | Fill before or during pilot |
| --- | --- |
| Audience, duration and goal | |
| Station, revision, firmware, GUI and wiring | |
| Question and pre-observation prediction | |
| Reference, intervention and effective settings | |
| What remains constant; recovery rule | |
| Observable evidence and eligibility | |
| Actual observation, repeat and deviation | |
| Explanation and limitation | |
| Accessible alternative and fallback | |
| Facilitator feedback and next revision | |

### Proposed family-level instructor acceptance

Use [Experimental acceptance](../experimental-acceptance.md) status conventions. These are proposed checks, not completed teaching validation. Record actual station/version, card, evidence and deviations for each intended route; N/A requires justification.

| ID | Pilot acceptance evidence |
| --- | --- |
| OSC-P01 | Compatible commissioned station, safe connections and control ownership verified; facilitator controls any rewiring. |
| OSC-P02 | Quiet reference, intervention, recovery and repeat checked on the actual source; unexpected outcomes retained. |
| OSC-P03 | Learner gives a prediction before manipulating and identifies the observed evidence separately from its interpretation. |
| OSC-P04 | Model-state, electronic indicator and biological claims are distinguished; no unsupported current units or timing claims. |
| OSC-P05 | Selected challenge fits the available equipment, audience and time; an instructor tests any additional input or multi-board route. |
| OSC-P06 | Accessible alternative and fallback tested, participation not dependent on light or sound perception; failed acquisition identified explicitly. |
| OSC-P07 | Peer facilitation and revised card reviewed with learner evidence, station log and outstanding checks; no instructor-ready claim before pilot acceptance. |

**Sources / connections / priority.** Sources: \[T3 Chs.2–5; G1; O7 Communication guidance\]. Follow-ons: [MET-01](experimental-methodology.md#met-01), [EPI-04](epistemology.md#epi-04). Priority: Outreach module. Boundary: preserve the distinction between direct device behaviour, mathematical model behaviour and biological analogy. The cards are reusable draft activities, not released assessment rubrics or validated hardware protocols.
