# Synapses and integration

!!! info "Curriculum status"
    SYN-01–06 below are source-reviewed teaching designs linked to D7 pilot protocols. These are not successful hardware/emulator pilot records or instructor-validated lessons.

[Return to the module catalogue](index.md)


**Family source cluster:** \[T2 Chs.11–15; T3 Ch.5; T4 Chs.5,7; T5 Chs.5–6; T6 Ch.3; R1; G3\]

Use the [synapses and inputs practical](../../experiments/synapses-and-inputs.md) for acquisition procedures, [Lab 03](../lab-handouts/lab-03-synapses.md) for the signed-gain worksheet and the [experimental acceptance register](../experimental-acceptance.md) for evidence status. For quantitative timing, complete [EPH-04](electrophysiology.md#eph-04) on the intended station. In SYN-01–05 use the deterministic static current-based CC pathway: STP and probabilistic release off, optional receptor/conductance paths disabled, all drugs cleared and other inputs explicitly controlled. In SYN-06 vary STP alone. Treat disabled GUI overrides separately from zero settings; hardware knobs can regain ownership.

## SYN-01 — From presynaptic event to postsynaptic current { #syn-01 }

| **Teaching intent** | Trace a received event into a decaying signed synaptic current and a receiving-neuron response. |
| --- | --- |
| **Audience / prerequisites** | Undergraduate; formal practical, workshop or modular course. EPH-03, NPH-02. EPH-04 for quantitative timing. |
| **Logistics** | 45 min; 3–5 learners; two compatible boards, USB data cables, compatible TRS cable and GUI, or one computer running the Neuron Emulator. No validated fallback dataset is currently released. |
| **Mode / stages** | Multi-board guided experiment (or virtual equivalent); stages 1–8, 10–11. |
| **Spikeling relationship** | 2 — Direct board + GUI; 4 — Multi-board implementation; 7 — Conceptual analogy. |

**Learning outcomes.** By the end, learners can:

- Draw and label the route from the sender's axonal event to the receiver's synaptic current and Vm, distinguishing the digital event from encoded presynaptic voltage.
- Establish sender-silent and sender-active zero-gain controls and explain why an incoming Vm trace alone does not demonstrate current transmission.
- Identify a signed current response and corresponding subthreshold or spiking receiving response at nonzero gain, with the input event source explicitly labelled.
- Predict the first updated current sample for a single isolated static event and state when it cannot be measured from the recording.
- Explain why the experiment is not a direct observation of neurotransmitter release, receptor activation or biological synaptic conductance.

**Instructor preparation.** Pilot Parts A–B of [Synapses and inputs](../../experiments/synapses-and-inputs.md) and Lab 03. Verify board compatibility and the Axon Output → Synapse 1 connection before powering the boards; never join two outputs. On the emulator enable Auxiliary Neuron 1's supported virtual connection instead. Use CC and Tonic Spiking on both cells; begin the sender at +5 a.u. Patch drive and pilot for a sparse reproducible train. Keep a silent receiver bias, Synapse 2 gain zero and retention $D=0.995$. Check effective controls and recording. At a verified 0.1 ms step, five decay time constants are approximately 100 model ms; select longer isolated intervals if needed. If events overlap, retain the train as descriptive evidence, not isolated-response amplitudes. Assign operator, observer and recorder roles.

**Activity roadmap (45 min; proposed).**

| Time | Learner task | Evidence |
| --- | --- | --- |
| 0–8 min | Predict effects of sender silence, active sender with zero gain, and active sender with positive gain; identify signal directions and variables. | Annotated circuit and three predictions. |
| 8–18 min | Establish quiet receiver and silent-sender control; activate sender with receiver gain explicitly zero and let old current tails decay. | Presynaptic Vm/event evidence and near-zero settled receiving current. |
| 18–30 min | Set receiver gain +4, keeping sender settings fixed. Save at least three eligible comparable observations, aiming for 500 model ms each or longer for sparse events. Restore zero gain and allow recovery. | Original CSVs, matching metadata if available, settings and reviewed current/Vm traces. |
| 30–40 min | Annotate an isolated event if available, with local baseline and response windows (e.g. 10 ms before and 20 ms after, without overlapping events). Compare the signed current peak and non-spiking Vm response with controls. | Annotated trace and event provenance; otherwise a descriptive overlapping train. |
| 40–45 min | Explain the evidence for coupling and the limits of event attribution. | One supported claim and one limitation. |

Use [CSV format](../../data-analysis/csv-format.md) and [Spike detection](../../data-analysis/spike-detection.md). The emulator may supply a metadata-defined presynaptic event field; use its documented encoding. On a board without recorded received-event flags, label presynaptic Vm crossings as proxies. The protocol Trigger is not a presynaptic event. Do not equate observed voltage crossings with exact captured event ticks or report precise transmission latency from unmatched clocks.

**Learner evidence and formative assessment.** Submit annotated zero- and nonzero-gain traces with actual settings, units, source and filenames; include excluded windows and event evidence. For an isolated event from zero current, $g=0.25G$ and the first updated sample is $Dg$. At $G=+4$ and $D=0.995$, the predicted value is 0.995 a.u. (calculated, not measured). Ask why a receiving neuron need not spike for transmission to occur, and why the predicted sample is not assessable if event alignment or sampling is uncertain. A correct answer distinguishes synaptic current from Vm and identifies the zero-gain control. Do not penalise valid contrary behaviour; check configuration and report it.

**Differentiation.** An outreach variant uses indicators and qualitative traces with no timing claims. A quantitative variant compares isolated eligible current samples with the discrete recurrence and declares its tolerance before analysis. If the station cannot provide adequate events, use an instructor-checked local recording or the labelled theoretical example, stating which activity was actually performed.

**Inputs → outputs.** Reuse the FND-04 variable dictionary and EPH-03 signal classification. Pass the annotated transmission trace, verified connection, gain-zero reference and event-provenance record to SYN-02 and SYN-03. Pilot checks: EI-01, EI-02, EI-04, EI-05 and EI-07 in the D7 practical; no local acceptance claimed.

**Sources / connections / priority.** Sources: \[T2 Chs.11–15; T3 Ch.5; T4 Chs.5,7; T5 Chs.5–6; T6 Ch.3; R1; G3\]. Natural follow-ons: SYN-02, SYN-03, NET-01. Development priority: Core module. Boundary: This is not direct evidence of transmitter release, receptor activation or conductance change.

## SYN-02 — Excitation, inhibition and signed gain { #syn-02 }

| **Teaching intent** | Distinguish the sign of a static model-current increment from its functional effect on the receiver's voltage and firing. |
| --- | --- |
| **Audience / prerequisites** | School to undergraduate; formal practical, workshop or modular course. SYN-01; EPH-04 for quantitative rates. |
| **Logistics** | 60 min; 3–5 learners; same two-board or emulator arrangement as SYN-01; GUI, worksheet and optional spreadsheet/Python analysis. |
| **Mode / stages** | Board + GUI experiment; stages 1–8, 10–11. |
| **Spikeling relationship** | 2 — Direct board + GUI; 3 — Hybrid board + Jupyter; 4 — Multi-board implementation; 7 — Conceptual analogy. |

**Learning outcomes.** By the end, learners can:

- Predict and measure the sign of receiving synaptic current for matched negative, zero and positive gain conditions.
- Compare baseline-relative non-spiking voltage deflections at a fixed receiver bias without treating action-potential height as PSP amplitude.
- In a separate spiking-bias comparison, quantify the change in count-based rate with negative gain and report valid silence or unexpected acceleration.
- Distinguish a signed current-based functional influence from receptor identity, ionic reversal potential and probabilistic release.

**Instructor preparation.** Use [Lab 03](../lab-handouts/lab-03-synapses.md) and Parts B–D of [Synapses and inputs](../../experiments/synapses-and-inputs.md). Reuse SYN-01's verified route and sender train, set explicit retention 0.995, and maintain the same sender and silent receiver bias. Pilot GUI gains $0,+4,+8,-4,-8$; reduce magnitudes if spiking or clipping makes a subthreshold comparison unsuitable. These are signed control settings, not physical current units. Keep the receiver's current-based mode, STP/release/drug state and other inputs fixed. For the optional suppression task establish a separate reproducible spiking bias with a zero-gain reference. Choose a fixed supported speed and check that all acquisition and recovery intervals fit the session; assign different gain conditions across matched stations if necessary.

**Activity roadmap (60 min; proposed).**

| Time | Learner task | Evidence |
| --- | --- | --- |
| 0–10 min | Define hypothesis, input and response variables, controls and eligibility; reuse the SYN-01 reference or acquire it with current settings. | Protocol and zero-gain reference. |
| 10–30 min | Acquire separate zero, positive and negative gain conditions, with three eligible comparable windows per level, at least 500 model ms after settling; preserve all attempts. | Current/Vm traces and actual sender event rates or proxies. |
| 30–43 min | Compare signed current peaks and subthreshold Vm changes in matched isolated-event windows. Plot individual values and summaries; label overlapping or spiking responses separately. | Gain–response plot with units, eligibility and uncertainty/variability notes. |
| 43–55 min | If pre-piloted, compare zero gain, negative gain and recovered zero gain at a separate fixed spiking receiver bias; otherwise use the time for repeats and review. | Separate rate comparison, or documented not-run extension. |
| 55–60 min | Interpret sign and firing effects; restore neutral settings. | Functional E/I definition and one evidence-based limitation. |

For an isolated event, measure relative to the preceding quiet local baseline; use a maximum for positive gain and minimum for negative gain. Do not assign precise single-event peaks when tails overlap or events are unresolved. Keep the same gain conditions and event definition across comparable recordings. For count-based firing rate use a fixed inspected Vm crossing rule and complete eligible windows: $f=1000N/T$ Hz with $T$ in model ms. For a positive reference rate, fractional suppression is $1-f_{\mathrm{negative}}/f_0$; zero reference rate makes this ratio undefined. Valid zero counts remain zero; invalid windows have no rate. Rebound and altered patterns may occur; no fixed amount of suppression is assumed.

**Learner evidence and formative assessment.** Submit the Lab 03 results table, signed peak plot, annotated traces and the separate suppression results if acquired. Record attempted and eligible counts, individual observations, mean and sample SD where at least two eligible values exist. Worked arithmetic (invented): a valid 500 ms zero-gain window containing five spikes gives 10 Hz; two spikes in a matched negative-gain window give 4 Hz, a fractional suppression of 0.6. A zero-gain window with no spikes cannot be the denominator of that ratio. Ask why a negative gain does not establish GABAergic transmission, and why postsynaptic silence does not establish release failure. Assessment should reward the correct control, measurement and interpretation rather than a prescribed outcome.

**Differentiation.** A school activity compares 0 and matched opposite signs qualitatively. The standard quantitative variant uses all pilot gains; advanced learners compare input polarity and firing influence at two separately controlled biases. Do not extrapolate the sign rule to conductance-based synapses, where driving force and state matter.

**Inputs → outputs.** Reuse SYN-01's connection and control recording; export the gain–response plot, verified silent/spiking bias settings and recovery notes to SYN-03, NET-02 and NET-04. Pilot checks: EI-03, EI-05–07; quantitative peak comparisons also need EI-04. This teaching design is not a pilot PASS.

**Sources / connections / priority.** Sources: \[T2 Chs.11–15; T3 Ch.5; T4 Chs.5,7; T5 Chs.5–6; T6 Ch.3; R1; G3\]. Natural follow-ons: SYN-03, NET-02, NET-04. Development priority: Core module. Boundary: Functional sign does not identify receptor type or reversal potential.

## SYN-03 — Temporal summation { #syn-03 }

| **Teaching intent** | Determine how event spacing and decay affect accumulated current even when each static synaptic increment is unchanged. |
| --- | --- |
| **Audience / prerequisites** | Undergraduate; formal practical, workshop or modular course. SYN-01 and EPH-04; SYN-02 helpful. |
| **Logistics** | 60 min; 3–5 learners; same two-board or emulator route; GUI and spreadsheet/Python for calculations; group assignment or locally checked recordings for the full matrix. |
| **Mode / stages** | Hybrid multi-board experiment; stages 1–8, 10–11. |
| **Spikeling relationship** | 2 — Direct board + GUI; 3 — Hybrid board + Jupyter; 4 — Multi-board implementation. |

**Learning outcomes.** By the end, learners can:

- Predict the direction of change in accumulated static current when event spacing or retention changes, holding gain and receiver bias fixed.
- Measure actual receiver-side event intervals and steady-train current with documented event evidence, distinguishing isolated peaks and residual tails.
- Calculate a discrete decay time constant and periodic peak prediction, and identify the assumptions of a regular single-event train.
- Explain why an increasing peak does not by itself establish facilitation or short-term plasticity, and why nonlinear Vm responses need not sum linearly.

**Instructor preparation.** Pilot Part E of [Synapses and inputs](../../experiments/synapses-and-inputs.md). Use Tonic Spiking in CC, fixed silent receiver bias before synaptic input, GUI gain +4 and explicit retention 0.995; use 0.990 and 0.980 for extensions. Target sender rates near 10, 20 and 50 Hz on the receiver timebase, but choose accessible observed rates and report actual intervals. Keep other drives zero and static transmission selected. Verify sender and receiver clocks, recorded event definition and adjacent-sample integrity before any tick-wise calculation. Nominal regular board timestamps are insufficient to establish lossless capture. Divide the three-by-three matrix across compatible pre-piloted groups or extend the session; do not promise all conditions from one station in 60 minutes.

**Activity roadmap (60 min; proposed).**

| Time | Learner task | Evidence |
| --- | --- | --- |
| 0–10 min | Predict residual overlap for widely and closely spaced events; calculate equivalent decay at the assigned retention. | Predictions and static-model assumptions. |
| 10–20 min | Verify the quiet-sender and zero-gain controls, then set gain +4; confirm receiver channels and recover/settle the state. | Reference traces and settings log. |
| 20–38 min | Acquire at least two different stable sender rates at fixed retention, three eligible repetitions per setting; target 1,000 model ms of steady train and at least ten resolved events, extending as needed. Return to the first rate as a reference. | Saved recordings with measured intervals, retained tails and eligibility. |
| 38–52 min | Compare steady peaks and isolated event reference with the recurrence. If precise event ticks are unavailable, compare descriptive train currents using labelled voltage proxies. | Summation-versus-interval plot, prediction or reason not assessable. |
| 52–60 min | Compare results across groups with other retention factors only where settings and event intervals match; distinguish overlap from changing increments. | Claim, limitations and provenance; restore neutral controls. |

**Static-model calculation.** At each receiver tick $I_k=D(I_{k-1}+gn_k)$, with $g=0.25G$ and $n_k$ the number of captured events on that tick. For $0<D<1$ and fixed model step $\Delta t$, the equivalent decay is $\tau=-\Delta t/\ln D$. If a single event arrives every $N$ ticks, the steady event-tick peak is $P_\infty=Dg/(1-D^N)$. These expressions are for the deterministic static pathway; irregular intervals or batched events require the actual recurrence. With $G=4$, $D=0.995$, $\Delta t=0.1$ ms and exact regular 50 Hz events ($N=200$), the calculated peak is about 1.572 a.u., compared with the first isolated peak 0.995 a.u.; $\tau\approx19.95$ ms. These are numerical predictions, not acquired data.

Where actual event counts and adjacent samples are independently established, compute innovation $J_k=I_k-DI_{k-1}=Dgn_k$; compare per-event increments only for known positive $n_k$, $D>0$ and suitable consecutive samples. Do not infer the counts from the same innovation and then use them to validate it. Do not bridge gaps. A simple peak-minus-previous-sample difference is not equivalent to this tail correction. When an isolated event-free tail is available, estimate decay from the slope of $\ln|I_k|$ versus model time only above the resolution/noise floor and for the zero-offset pathway. Report actual fitting interval and uncertainty/limitations. For unresolved event ticks, report descriptive peaks or mean current, not a purported precise innovation.

**Learner evidence and formative assessment.** Submit individual trial values, event interval distribution, steady-current plot, theoretical curve with assumptions, receiver Vm regime, settings and exclusions. Mark silent/spiking/invalid conditions separately; no spike height as a subthreshold voltage response. Ask why the peak can be larger at 50 Hz while each event increment remains unchanged; the correct explanation is residual current from prior events. Ask why the mean ISI of an irregular train is insufficient for an exact steady-peak prediction. The learner should distinguish measured and calculated values and justify any unsupported comparison.

**Differentiation.** Use two rates and one retention for the standard session. Advanced groups compare all three retention values, predict irregular trains from independently recorded counts, or compare the current summation with the nonlinear Vm response. If the actual setup cannot resolve sufficient events, use an instructor-checked trace or the numerical example explicitly as a calculation exercise; do not present either as a newly acquired pilot.

**Inputs → outputs.** Reuse the verified SYN-01–02 route, gain-zero and fixed-bias controls; provide the static recurrence, interval/current table, summation plot and event-provenance record to SYN-05, SYN-06 and DAT-06. Pilot checks: relevant SUM criteria in Parts E–F of the D7 practical and EPH-04 timing acceptance; not yet accepted on either backend.

**Sources / connections / priority.** Sources: \[T2 Chs.11–15; T3 Ch.5; T4 Chs.5,7; T5 Chs.5–6; T6 Ch.3; R1; G3\]. Natural follow-ons: SYN-05, SYN-06, DAT-06. Development priority: Core module. Boundary: Observed decay/integration reflects model and firmware parameters, not a measured membrane/synaptic time constant.

## SYN-04 — Spatial summation with two inputs { #syn-04 }

| **Teaching intent** | Compare independent input channels and determine when their signed currents add or oppose each other; distinguish current addition from nonlinear voltage integration. |
| --- | --- |
| **Audience / prerequisites** | Undergraduate; formal practical, workshop or modular course. SYN-02; EPH-04 for quantitative event timing. |
| **Logistics** | 60 min; 3–5 learners; three compatible boards with USB and two compatible TRS cables, or one computer running the Neuron Emulator with both auxiliary-to-main connections. GUI and worksheet or spreadsheet; no validated fallback dataset released. |
| **Mode / stages** | Multi-board or emulator experiment. Stages: 1–8, 10–11. |
| **Spikeling relationship** | 2 — Direct board + GUI; 3 — Hybrid board + Jupyter; 4 — Multi-board implementation. |

**Learning outcomes.**

- Draw and configure two independent presynaptic sources A and C connected to receiver B's Synapse 1 and Synapse 2; distinguish sender activity from receiving gain.
- Predict and measure the signed sum of the two current channels for matched single-channel, both-positive and opposed-sign conditions.
- Compare the resulting subthreshold voltage deflections at the same receiver bias; identify where spiking prevents a linear voltage comparison.
- Explain why channel summation is not evidence of spatial dendritic cable properties, and why opposite gain signs alone do not ensure cancellation.

**Instructor preparation.** Pilot Part F of [Synapses and inputs](../../experiments/synapses-and-inputs.md). Use CC and Tonic Spiking on the receiver, a fixed quiet bias and suitable presynaptic trains. Use two compatible sender boards for the independent-input hardware experiment; power down before patching, never join outputs and verify the pin assignments in [Controls and I/O](../../user-guide/controls-and-io.md). On emulator enable both auxiliary-to-main connections. Explicitly set both retentions to 0.995; their defaults need not match. Set STP/release Off, clear drugs and isolate all other drives. Pilot +4 on each receiver input so each pathway alone gives a measurable subthreshold response; adjust both comparison settings if required. Verify actual event history and let previous tails settle at every condition change. A two-board sequential channel demonstration cannot establish simultaneous two-input integration. Assign different conditions to groups if necessary; pool only compatible setups and observations.

**Activity roadmap (60 min; proposed).**

| Time | Learner task | Evidence |
| --- | --- | --- |
| 0–10 min | Draw the two-input circuit; predict effects of single inputs, same signs and opposing signs. | Wiring diagram and predictions. |
| 10–20 min | Verify both sender traces, gains at zero and stable receiver state. Pilot each input alone. | Settings, controls and event evidence. |
| 20–40 min | Record gain pairs (0,0), (+4,0), (0,+4), (+4,+4), (+4,−4), then recovery (0,0), or pre-piloted adjusted magnitudes; aim for three comparable eligible recordings per condition across groups. | Individual recordings and eligibility log. |
| 40–52 min | Sum the two recorded synaptic currents sample by sample; compare matched windows and subthreshold Vm, annotate histories and spike occurrence. | Two-input response matrix and traces. |
| 52–60 min | Explain cancellation or residual drive, review deviations and restore neutral controls. | Evidence-based claim and limitation. |

**Measurement and assessment.** Use `Synapse 1 Input (a.u.)` and `Synapse 2 Input (a.u.)` in CC. For two independently resolved isolated single events from zero current with equal retention $D$, the net current on the later event tick is $D(g_{\mathrm{later}}+D^N g_{\mathrm{earlier}})$, with $N$ receiver ticks between events and $g=0.25G$ for GUI gain $G$. For simultaneous events at $G_1=G_2=+4$ and $D=0.995$, the predicted sum is 1.990 a.u.; with gains +4 and −4 it is zero. At a 0.1 ms step and 20 ms delay, an earlier positive and later negative event gives about −0.630 a.u.; reversing the order gives +0.630 a.u. These are static-model calculations, not measured voltage changes or firing probabilities. Different retentions, unequal amplitudes, prior tails and timing may prevent cancellation. Compare the signed simultaneous channel sum, not the sum of maxima at different times. Total current also includes other drive. Use a pre-pair baseline and complete finite response window for Vm; retain spiking cases as separate outcomes, not as subthreshold PSP amplitudes. Use native event evidence or explicitly labelled proxies; if timing is unresolved, limit the comparison to descriptive current and Vm traces rather than exact event-tick arithmetic.

**Learner evidence and formative assessment.** Submit gain-pair matrix with attempts/eligible counts, signed channel currents and sum, subthreshold Vm response or spiking/invalid status, event-history evidence, settings, traces and exclusions. Ask why equal positive and negative gains can leave a nonzero current at different arrival times. Ask whether two synapses located on distinct dendrites are being modelled: these are independent model input channels, not a reconstruction of dendritic location or cable filtering. In a valid quiet zero-gain condition, activity in the sender does not require nonzero receiver current.

**Differentiation.** Use a two-board sequential demonstration for qualitative channel identity, not simultaneous summation. The advanced activity varies both retention and input timing, using observed histories to predict the static sum. If compatible recordings cannot be acquired, use the labelled calculation above as a numerical exercise; it does not constitute a hardware or emulator pilot.

**Inputs → outputs.** Reuse SYN-02 signed-gain controls and the EPH-04 timing record; supply a two-factor response matrix, annotated topology, actual event history and current/voltage observations to NET-02, NET-05 and STA-05. Pilot criteria: SUM-05–07 plus applicable single-path controls in the D7 practical.

**Sources / connections / priority.** Sources: \[T2 Chs.11–15; T3 Ch.5; T4 Chs.5,7; T5 Chs.5–6; T6 Ch.3; R1; G3\]. Natural follow-ons: NET-02, NET-05, STA-05. Development priority: High-priority extension. Boundary: “Spatial” denotes separate input channels, not dendritic location or cable filtering.

## SYN-05 — Coincidence detection and input timing { #syn-05 }

| **Teaching intent** | Determine how relative event timing affects net current and spike output, holding gains and the other input conditions fixed. |
| --- | --- |
| **Audience / prerequisites** | Advanced undergraduate; formal practical, workshop or modular course. SYN-03, SYN-04, EPH-04. |
| **Logistics** | 60 min; 3–5 learners; three compatible boards and two compatible TRS cables, or Neuron Emulator with both auxiliary inputs. GUI plus spreadsheet or external analysis. An instructor-checked event dataset is an alternative if timing cannot be resolved; no validated dataset is currently released. |
| **Mode / stages** | Multi-board or emulator plus external analysis. Stages: 1–8, 10–11. |
| **Spikeling relationship** | 3 — Hybrid board + Jupyter; 4 — Multi-board implementation; 8 — External computational comparison. Emulator pathway also uses the supported virtual connections. |

**Learning outcomes.**

- Define a signed event offset on the receiver timebase and distinguish requested stimulus timing from observed presynaptic events.
- Specify eligible isolated pairs, fixed response windows and timing bins before comparison; retain signed offsets and valid nonresponses.
- Calculate a net-current prediction and plot post-second-event response fraction against actual offset, reporting denominators and pre-second spikes.
- Explain why a coincidence-sensitive output is not proof of precise physical synchronisation or a dendritic coincidence mechanism.

**Instructor preparation.** Pilot Part F of [Synapses and inputs](../../experiments/synapses-and-inputs.md) using the SYN-04 topology and matched static conditions. First confirm that each input alone is subthreshold at the chosen receiver bias; include single-input controls and recovery. Obtain sparse two-channel events by tuning sender drive, selecting naturally occurring pairs or using the supported shared stimulus routing to auxiliary neurons where suitable. The shared waveform is not an independent arbitrary delay generator; independent board clocks are not synchronised by the nominal sample interval. Check event evidence and EPH-04 timing suitability for the chosen bins. Prepare a small set of conditions or assign offsets to groups; aim for ten eligible pairs per tested bin for a response-fraction exercise, but report incomplete bins without inventing trials. If the required timing precision is not supported, widen bins where justified or mark exact timing not assessable.

**Activity roadmap (60 min; proposed).**

| Time | Learner task | Evidence |
| --- | --- | --- |
| 0–10 min | Predict the current sum and output dependence on signed delay; declare pair eligibility and response window. | Prediction and analysis plan. |
| 10–20 min | Verify controls, comparable receiver history and the event source; inspect actual timing on the receiver timebase. | Timing and event-provenance record. |
| 20–40 min | Acquire or inspect pre-piloted traces for near-coincident and separated pairs; distribute bins among groups, retaining actual signed offsets. | Pair table and attempted/eligible counts. |
| 40–52 min | Calculate the net current where assessable, count events before and after the later input separately and plot the response fraction. | Timing plot, denominators, current prediction and exclusions. |
| 52–60 min | Compare with each-input-alone controls and explain whether coincidence is supported or unresolved; restore neutral controls. | Conclusion, limitations and files. |

**Analysis contract.** Define $\delta=t_2-t_1$ from observed receiver-side evidence and use predeclared bins, for example $|\delta|\le2$, $2<|\delta|\le10$, $10<|\delta|\le30$ and $30<|\delta|\le100$ ms. Preserve signed offsets and compare order separately when relevant. Include only unambiguous one-event-per-channel pairs with quiet pre-pair baseline, a complete finite interval including both events and response, no competing events within baseline/response, no overlapping pair assignments and verified timing support. Use a fixed post-later-event response window (e.g. 20 model ms, onset included and end excluded), independently reviewed main Vm event criterion and appropriate baseline before the earlier event. Flag any spikes before the second event; a spike before the later arrival is not evidence of coincidence detection. Report the post-second-event fraction $k/n$ with eligible $n$, including valid silent pairs; no eligible pairs means undefined, not zero. Retain the pre-second flag and report a separately labelled quiet-before-second conditional subset if justified. Do not mix exposure windows or native event flags and ambiguous voltage proxies silently. See [Spike detection](../../data-analysis/spike-detection.md) and [CSV format](../../data-analysis/csv-format.md).

**Numerical comparison.** For $g_1=g_2=1$ a.u., $D=0.995$ and $\Delta t=0.1$ ms, the ideal net current on the second event tick is 1.990 a.u. at zero offset, approximately 1.598 a.u. at 10 ms and 1.076 a.u. at 50 ms. These are calculated values, not a measured coincidence window or predicted Vm/spike fraction. A two-channel static current calculation is available even if a real pair is not delivered; distinguish that calculation from observed results. Threshold, intrinsic dynamics and prior state can make the spike response nonmonotonic or asymmetric even with equal gain magnitudes.

**Learner evidence and formative assessment.** Submit the event table (channel, time, provenance, signed offset, eligibility, pre-second spikes, net current if assessable, post-second count), fraction plot with denominators, controls and settings. Ask how to interpret a valid silent pair versus an incomplete recording, and why a 2 ms analysis bin does not establish a biological coincidence window. Ask how the same current sum could give different spike responses in different model states. Assess the method, not whether the preferred coincidence pattern was observed.

**Differentiation.** A compact session uses two supported offset bins and one positive-gain configuration. Extensions compare opposite signs, order and unequal retentions, or calculate the response from exact independently specified event sequences. If actual event timing is unavailable, perform the numerical current calculation only, or report qualitative integration; do not claim a measured coincidence curve.

**Inputs → outputs.** Reuse the SYN-03 recurrence, SYN-04 controls and EPH-04 timing acceptance; produce a signed-offset event table, coincidence response plot, conditional/primary denominators and measurement boundaries for NET-07 and DAT-07. Pilot checks: SUM-05–07; physical and emulator validation remain separate.

**Sources / connections / priority.** Sources: \[T2 Chs.11–15; T3 Ch.5; T4 Chs.5,7; T5 Chs.5–6; T6 Ch.3; R1; G3\]. Natural follow-ons: NET-07, DAT-07. Development priority: Advanced specialised module. Boundary: Delay precision and network latency require validation; no dendritic mechanism is implied.

## SYN-06 — Static synapses versus short-term plasticity { #syn-06 }

| **Teaching intent** | Test whether the event increment changes with history, distinguishing passive current overlap from facilitation, depletion and recovery. |
| --- | --- |
| **Audience / prerequisites** | Advanced undergraduate to master’s; formal practical, workshop or modular course. SYN-03, DAT-05; EPH-04 for timing and adjacent-sample integrity. |
| **Logistics** | 60 min; 3–5 learners; two compatible boards running supported V3 firmware or one computer running the Neuron Emulator; GUI and worksheet/spreadsheet or external analysis. A locally checked recorded-data alternative is possible; no validated fallback dataset released. |
| **Mode / stages** | Board + GUI or emulator experiment with numerical comparison. Stages: 1–8, 10–11. |
| **Spikeling relationship** | 2 — Direct board + GUI; 3 — Hybrid board + Jupyter; 5 — Recorded-dataset analysis; 8 — External computational comparison. |

!!! info "Implemented model, empirical acceptance pending"
    V3 firmware and the desktop emulator implement independent event-driven STP state for each synapse. The earlier dataset-only specification is superseded. This does not certify every board revision, installed binary, protocol or classroom implementation. Use the actual backend's supported controls and verify settings; pilot earlier revisions separately.

**Learning outcomes.**

- Configure a matched static Off reference and selected active STP modes while holding gain, decay, release, drugs, input route and history constant as applicable.
- Explain first-event normalisation and the opposing roles of utilisation and resource recovery in the implemented phenomenological model.
- Compare paired-pulse, train or recovery measurements using actual presynaptic event histories and distinguish raw peaks, GUI local-baseline response ratios and tail-corrected innovations.
- Identify when event evidence, adjacent samples or denominator resolution make individual efficacy estimates unsupported; interpret patterns without identifying a biological molecular mechanism.

**Instructor preparation.** Pilot [Part G — Short-term plasticity](../../experiments/synapses-and-inputs.md#part-g-short-term-plasticity) on the intended backend; use CC, Tonic Spiking, one receiver channel at gain +4 and explicit retention 0.995, a quiet fixed receiver bias, release Off, drugs cleared, optional receptor/conductance paths disabled and other drives zero. Verify the factory parameters in the Advanced STP Settings and actual active mode. The V3 implementation is in [STP_functions.h](https://github.com/OpenSourceNeuro/Spikeling/blob/72d9e07e4717ccd79084392f06b6968ccee2a1bc/Firmware/Spikeling_V3/STP_functions.h); the [desktop model](https://github.com/OpenSourceNeuro/Spikeling/blob/72d9e07e4717ccd79084392f06b6968ccee2a1bc/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/features/emulator/models.py) and [GUI controls](https://github.com/OpenSourceNeuro/Spikeling/blob/72d9e07e4717ccd79084392f06b6968ccee2a1bc/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/features/neuron_interface/short_term_plasticity.py) describe the corresponding pathway. Confirm event delivery rather than assume two stimulus pulses produce exactly two received spikes. Stop the sender and allow residual current to settle before resetting STP state between independent trials, or use a sufficiently long verified recovery. Resetting STP state restores utilisation/resources but does not clear an existing current tail; never reset within a pair, train or before its recovery probe. Successful host command transmission alone does not prove sample-level application.

| Factory mode | Resting utilisation $U$ | Facilitation $\tau_F$ (ms) | Resource recovery $\tau_R$ (ms) |
| --- | ---: | ---: | ---: |
| Off | 1.00 | Inactive | Inactive |
| Facilitation | 0.15 | 500 | Inactive |
| Depression | 0.40 | Inactive | 800 |
| Combined | 0.25 | 500 | 600 |

**Activity roadmap (60 min; proposed).**

| Time | Learner task | Evidence |
| --- | --- | --- |
| 0–10 min | Predict how static overlap and changed increments affect a pair; record the mode and parameter assumptions. | Predictions and static reference calculation. |
| 10–20 min | Verify Off controls, quiet/reset history, gain, decay and received-event evidence. | Off reference and eligibility criteria. |
| 20–40 min | Acquire or inspect matched pairs at two actual intervals (e.g. 20 and 100 ms), Off and one assigned active mode; aim for five eligible repeats per condition across groups. | Individual pulse/interval records, reset/history and excluded trials. |
| 40–52 min | Review the supported STP paired-pulse workflow or calculate from reviewed exports; compare labelled GUI peak ratios with innovation ratios only when supported. | Ratio-versus-interval plot, individual points and predicted values. |
| 52–60 min | Compare active modes across compatible groups, critique the evidence and restore Off. | Static-versus-dynamic conclusion, limitations and provenance. |

**Model and worked reference.** Recover utilisation and resources across an actual inter-event interval $s$: $u^-=U+(u^+_{\mathrm{prev}}-U)e^{-s/\tau_F}$ and $x^-=1-(1-x^+_{\mathrm{prev}})e^{-s/\tau_R}$ for active processes; set $u^-=U$ when facilitation is inactive and $x^-=1$ when depletion is inactive. The multiplier is $M_j=(u^-/U)x^-$, evaluated before the event update. Then update $u^+=u^-+U(1-u^-)$ and $x^+=x^-(1-u^-)$ for their respective active processes. The recovered first event has multiplier 1. Off has multiplier 1 throughout. These state variables are teaching-model quantities; the multiplier is not a probability.

For a single resolved event on tick $k$, $I_k=D(I_{k-1}+gM_j)$ gives $J_k=I_k-DI_{k-1}=DgM_j$. Use $M_j=J_k/(Dg)$ only with independently verified single-event timing, known nonzero $g$, $D>0$, appropriate static retention and valid genuinely adjacent samples. A nominal time grid alone cannot establish these assumptions. With batched or ambiguous events one cannot resolve individual multipliers from the aggregate innovation. Do not derive the event evidence from the same current used to test the model. Normalise each eligible pair or train to its own valid first increment, with a predeclared denominator magnitude floor.

At 20 ms with $D=0.995$ and $\Delta t=0.1$ ms, the Off second/first event-tick **peak** ratio is $1+D^{200}\approx1.367$, but the increment ratio is 1. For a recovered pair, the predicted second/first increment ratio is $(1+(1-U)e^{-s/\tau_F})(1-Ue^{-s/\tau_R})$, omitting inactive factors. Example predictions using factory values:

| Pair interval (ms) | Off | Facilitation | Depression | Combined |
| ---: | ---: | ---: | ---: | ---: |
| 20 | 1.000 | 1.817 | 0.610 | 1.305 |
| 100 | 1.000 | 1.696 | 0.647 | 1.272 |
| 500 | 1.000 | 1.313 | 0.786 | 1.137 |

These are independent recurrence calculations, not recorded responses or GUI peak ratios. In [Comparative experimental analysis](../../data-analysis/comparative-analysis.md#paired-pulse-responses), review the supported STP paired-pulse or train groups, source evidence, matching tolerance, current channel, window coverage and denominator floor; preserve individual and summary exports. The GUI's signed largest absolute change from a local baseline and the tail-corrected innovation need not agree. Use each method only with its assumptions and label the metrics separately. Missing or excluded measurements are not zero; valid small responses must not be discarded solely for failing the expected pattern. Report eligible counts, mean and sample SD of defined per-trial ratios (SD undefined for fewer than two), and actual event intervals. Do not divide group means to substitute for individual ratios.

**Learner evidence and formative assessment.** Submit a mode/parameter and history log, individual event/ratio table, static and active comparison plot, calculation assumptions, eligible and attempted counts, original recordings and metadata, and exclusions. Ask why the Off peak can increase with no facilitation; why a reset before a recovery probe would invalidate a natural-recovery measurement; and why combined STP may first facilitate then depress. A learner must distinguish model implementation from empirical acceptance and from biological vesicle or calcium mechanisms. If precision is unavailable, retain a labelled descriptive comparison or use the numerical reference only.

**Differentiation.** Divide Off versus active modes between groups only when shared parameters, receiver history and actual intervals are comparable. The full D7 pair interval series, five-event 50 ms train and recovery probes 200–4000 ms after the final event are separate extensions; keep exact train histories and do not reset before probing. Probabilistic release and receptor-mediated transmission are distinct extensions in Parts H–I of the D7 practical, not extra catalogue IDs; keep them off during this comparison. External calculation or pre-piloted data can teach the principle where hardware timing is not assessable; no numerical fallback is a replacement for pilot acceptance.

**Inputs → outputs.** Reuse SYN-03 static recurrence, DAT-05 features and EPH-04 evidence; supply a static-versus-dynamic comparison with labelled event and measurement conventions, parameter record and model-selection limitations for CMP-09 and STA-05. Pilot criteria: STP-01–07 in the D7 practical. The proposed duration and hardware/emulator acquisition remain to be tested.

**Sources / connections / priority.** Sources: \[T2 Chs.11–15; T3 Ch.5; T4 Chs.5,7; T5 Chs.5–6; T6 Ch.3; R1; G3\]. Natural follow-ons: CMP-09, STA-05. Development priority: High-priority extension (implemented platform model; pilot pending). Boundary: STP is an implemented phenomenological teaching model, not an experimentally identified biological release mechanism; supported backend and empirical acceptance must be established separately.

## Family pilot acceptance

| Check | Evidence required before teaching release |
| --- | --- |
| SYN-F01 | Compatible connections or virtual routes, effective ownership, source/receiver settings and zero-gain controls documented. |
| SYN-F02 | Signed single-input current and matched subthreshold comparisons; separate firing-suppression reference and recovery where applicable. |
| SYN-F03 | Static accumulation distinguished from event increment; decay/recurrence calculations only where event evidence and adjacent samples support them. |
| SYN-F04 | Two independent channels, each alone and both-input controls, matched retention and signed current sum; unsupported two-board or timing claims excluded. |
| SYN-F05 | Coincidence analysis uses observed offsets, eligible nonoverlapping pairs, explicit windows, pre-second flags and valid denominators, or is marked not assessable. |
| SYN-F06 | STP Off and active-mode history controlled; first-event reference, ratios and recovery distinguished; no reset within the investigated history. |
| SYN-F07 | Applicable D7 EI, SUM and STP checks, EPH-04 timing record and instructor/learner evidence retained with versioned recordings and deviations; each backend assessed separately. |

These checks coordinate the existing practical acceptance criteria; they are proposed, not newly executed experiments. See the [experimental acceptance register](../experimental-acceptance.md) and [development status](../development-status.md) for release requirements.
