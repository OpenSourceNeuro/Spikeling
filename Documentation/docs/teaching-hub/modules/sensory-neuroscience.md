# Sensory neuroscience

!!! info "Curriculum status"
    SEN-01–05 are source-reviewed teaching designs with proposed activities and measurement rules. Proposed conditions and numerical references do not establish successful hardware/emulator pilots or instructor validation.

[Return to the module catalogue](index.md)


**Family source cluster:** \[T2 Ch.17; T3 Chs.8–12; T4 Part II; T5 Chs.1–3; G3\]

Use [Controls and I/O](../../user-guide/controls-and-io.md), [Neuron Interface](../../user-guide/neuron-interface.md), [Emulator mode](../../user-guide/emulator-mode.md), [Stimulus recipes](../../experiments/stimulus-recipes.md) and [Calibration](../../hardware/calibration.md). Apply [EPH-04](electrophysiology.md#eph-04) before quantitative timing and preserve recordings and settings according to the [experimental acceptance register](../experimental-acceptance.md).

The physical route uses a compatible external stimulus LED and a photodiode. The emulator's Light route is a virtual stimulus-to-current path, not a simulation of measured illumination, photodiode electronics or optics. Pilot and label the routes separately. The ordinary electrophysiology CSV has no required raw photodiode ADC or separate photocurrent column; isolate other inputs and label total-current differences as an operational optical-drive estimate, not a direct sensor measurement. Check the [CSV format](../../data-analysis/csv-format.md) for the installed recording contract.

## SEN-01 — Photodiode sensory transduction { #sen-01 }

| **Teaching intent** | Trace the transformation from illumination to a signed model-current contribution and neuronal response. |
| --- | --- |
| **Audience / prerequisites** | Outreach to undergraduate; FND-03, NPH-02. EPH-04 for quantitative timing. |
| **Logistics** | 45 min; 2–4 learners; one compatible board, USB data cable, GUI, compatible stimulus LED cable and fixed holder or a repeatable external light source. Virtual Light route as a separate alternative. |
| **Mode / stages** | Guided exploration; stages 1–10. |
| **Spikeling relationship** | 1 — Direct physical implementation; 2 — Direct board + GUI; 7 — Conceptual analogy. |

**Learning outcomes.** By the end, learners can:

- Draw the chain from optical source to sensor, baseline-relative digital representation, signed model drive and Vm, identifying measured, commanded and inferred quantities.
- Establish a stable LED-off reference and a zero-gain control; explain why zero gain is different from disabling a hardware override.
- Compare light-on and light-off current and voltage observations with identical geometry and fixed other inputs, distinguishing a subthreshold response from a spike.
- Calculate a simple V3 normalisation example and explain why PWM percentage, raw ADC code and irradiance cannot be used interchangeably.
- State why this electronic sensory analogue is not a model of retinal phototransduction or a biological photoreceptor measurement.

**Instructor preparation.** Pilot the optical route in Controls and I/O and Recipe 9 of Stimulus recipes. With power disconnected, attach the documented compatible LED accessory to Stimulus Output; fix distance, orientation, wavelength/source and ambient light. Keep the stimulus LED off during startup baseline acquisition. Do not join electrical outputs, substitute unsuitable plugs or use Current-In loopback for this experiment. Keep the onboard activity indicators from altering illumination at the photodiode, for example by disabling them and checking ambient conditions. The external LED output is separate from the onboard indicators. Use CC and Tonic Spiking, enable Patch override at zero or a documented quiet bias, explicitly zero noise and synaptic gains, remove unrelated routes and clear drugs. Set the actual Photogain to zero with ownership verified; disabling a gain override may restore the physical knob. Retain the same documented decay/recovery settings in all comparisons. Pilot low positive stimulus amplitudes and a modest positive Photo-gain to find a resolved, preferably non-spiking response. Do not specify a universal brightness threshold. On the emulator enable only the intended main-neuron Light route and disable direct current stimulus routing and auxiliary contributions; do not attach or claim a virtual physical sensor.

**Activity roadmap (45 min; proposed).**

| Time | Learner task | Evidence |
| --- | --- | --- |
| 0–8 min | Predict the sequence of changes when illumination increases; classify each stage as command, observation or inference. | Annotated prediction. |
| 8–17 min | Confirm reference illumination, fixed geometry, CC and isolated inputs; record light-off and light-on with gain explicitly zero. | Control recording and configuration log. |
| 17–30 min | Repeat with one moderate positive gain. Use the same light command and recovery; acquire three complete observations if feasible, recording actual repetitions. Restore light off and inspect recovery. | Matched total-current/Vm traces, command log, eligibility. |
| 30–40 min | Compare reference and early/late illuminated intervals of equal defined model duration. Use reviewed transitions, not a generator preview as evidence of actual light. | Signed current changes, subthreshold Vm changes or spike occurrence. |
| 40–45 min | Explain the signal chain and its limits; restore neutral settings and stop recording. | Diagram and evidence-based claim. |

**Numerical teaching reference.** In the reviewed V3 firmware, the mean of ten sensor ADC samples is compared with the startup baseline $B$ and normalised as $L=\operatorname{clip}((\overline A-B)/400,0,1)$. The signed model contribution is $I_{PD}=10L G a_s$, where $G$ is effective signed gain (not necessarily the displayed slider number) and $a_s$ is the current adaptation sensitivity. The baseline is the startup ambient reading, not necessarily darkness. At an illustrative $B=1000$, $\overline A=1100$, $G=1$ and $a_s=1$, $L=0.25$ and $I_{PD}=2.5$ a.u. At 900 counts the normalised drive is zero; at 1500 counts it is capped at one. These are arithmetic examples, not measured ADC readings or a calibration of light intensity. Subsequent adaptation can change the current even at fixed illumination; the calculation assumes a known instantaneous sensitivity. See Calibration and the [V3 implementation](https://github.com/OpenSourceNeuro/Spikeling/blob/dev_max/Firmware/Spikeling_V3/Core_functions.h).

**Learner evidence and formative assessment.** Submit raw recording and available sidecar, backend/version, geometry or virtual route, source setting, effective gain and decay/recovery, baseline history, timing/eligibility and the annotated signal chain. If only total CC current is recorded, compare against matched light-off and gain-zero controls and explicitly document why other contributions are negligible. Compare quiet Vm windows or label spiking separately; valid silence is a result, missing data are not zero. Ask why visible prespecified stimulus or LED activity at zero gain does not imply a model response, and why dimming below the startup reference cannot produce negative light-driven current in the V3 rectified sensor stage. Expected explanation: gain and rectification govern the model contribution; the electrical/optical stage and model output are distinct.

**Differentiation.** A board-only demonstration can compare LED/buzzer activity and labelled light conditions qualitatively, but cannot measure photocurrent or precise latency. Advanced groups add an independently measured optical reference at fixed geometry and report its units and uncertainty; do not infer irradiance from PWM, distance or lux without appropriate optical calibration. Use locally checked recordings or the explicitly numerical example if acquisition is unavailable.

**Inputs → outputs.** Reuse the FND-03 signal chain and NPH-02 polarity controls; provide the optical setup, gain-zero reference, settings log and annotated trace to SEN-02 and SEN-04. Pilot on the actual board and separately on the emulator before teaching.

**Sources / connections / priority.** Sources: \[T2 Ch.17; T3 Chs.8–12; T4 Part II; T5 Chs.1–3; G3\]. Natural follow-ons: SEN-02, SEN-04. Development priority: Core module. Boundary: The photodiode pathway is an electronic sensory analogue, not a retinal phototransduction pathway.

## SEN-02 — Sensory threshold and dynamic range { #sen-02 }

| **Teaching intent** | Measure an operational response curve, distinguishing input normalisation, sensor-drive range and neuronal spike threshold. |
| --- | --- |
| **Audience / prerequisites** | Undergraduate; SEN-01, DAT-03, EPH-04; NPH-03 useful. |
| **Logistics** | 60 min; 2–4 learners; SEN-01 optical apparatus or virtual Light route, GUI and spreadsheet/Python; distribute a larger stimulus panel across groups. No validated fallback dataset is currently released. |
| **Mode / stages** | Hybrid experiment; stages 1–10. |
| **Spikeling relationship** | 2 — Direct board + GUI; 3 — Hybrid board + Jupyter; 7 — Conceptual analogy. |

**Learning outcomes.** By the end, learners can:

- Establish an honest horizontal axis for an optical-response curve, specifying whether it represents measured illumination, commanded LED percentage or another documented proxy.
- Define separate operational criteria for a resolved current response and neuronal spiking, using fixed response windows and matched no-light controls.
- Acquire repeated graded conditions at fixed gain and geometry, quantify signed current changes and response fraction, and report variability and eligibility.
- Bracket a tested threshold only when ordered observations support it; distinguish an observed plateau from a demonstrated sensor saturation or neuronal firing limit.
- Explain why the resulting threshold and dynamic range depend on the stimulus, adaptation, baseline, receiver bias, detector and measurement resolution.

**Instructor preparation.** Complete SEN-01 and the timing gateway first. Keep the same physical source and geometry, ambient/startup reference, effective positive gain, adaptation/recovery settings, CC preset, bias, noise, other inputs and speed. For virtual experiments use Light alone. Pilot five positive optical command levels (for example 10, 25, 50, 75 and 100% only if supported and acceptable in the installed setup), plus zero. Begin at low levels, verify actual illumination or the virtual route, reduce the range if the response becomes unsuitable, and retain actual settings. An electrical DAC dead zone does not define the optical threshold. Use nominally identical positive square/intensity steps and neutral intervals; the actual current/illumination may be conditioned. Start with a proposed 500 ms baseline, 500 ms illuminated plateau and at least 500 ms recovery in model time; extend to a reproducible reference and check delivery and timing. At x0.05, 500 model ms nominally takes 10 wall seconds. Use a smaller panel per group if acquisition is slow, rather than reducing recovery or silently reducing repeats. Preserve the stimulus file, recordings, companion metadata and observed order.

**Activity roadmap (60 min; proposed).**

| Time | Learner task | Evidence |
| --- | --- | --- |
| 0–10 min | Define a current-response rule using reference variability and resolution; define a spike-response rule separately. Predict a curve and possible reasons for plateaux. | Predeclared outcome rules and axis. |
| 10–20 min | Repeat the gain-zero and light-off references; pilot the lowest and highest usable assigned levels. Confirm that the input and state are suitable. | Controls and final level list. |
| 20–42 min | Acquire three eligible repeats per assigned level if practical; include the no-light condition, a low, intermediate and high level. Retain attempted counts and check recovery. Repeat a reference level or reverse selected order to test history. | Raw traces and eligibility table. |
| 42–55 min | Compute baseline-relative early/late current, response fraction and count-based rate if timing is accepted. Plot individual values and summaries with the actual input axis. | Curve, counts and uncertainty description. |
| 55–60 min | Identify supported range/threshold or explain why not assessable; compare with predictions. | Conclusion, limitations and restored neutral settings. |

**Measurement rules.** Inspect the observed stimulus and total current, Vm and timing evidence. A generator marker is a commanded event, not an independently measured optical edge. For a reviewed 500 ms plateau, a proposed early window is the first 100 ms and late window the last 100 ms; compare both against the final 100 ms of the pre-stimulus reference. Declare windows and the signed current statistic before analysis (e.g. mean difference); if onset is not independently resolved, use documented stable plateaux instead and do not infer early latency. Require complete finite eligible windows without known gaps. In isolated CC, total-current change estimates the optical drive; do not report raw ADC or sensor current. Let a declared current criterion exceed a justified baseline-noise/resolution floor and report that criterion and uncertainty. A valid silent spike window remains included. With $n$ eligible trials and $k$ containing at least one inspected main-Vm crossing in the predeclared active window, report $k/n$ (undefined for $n=0$). Use a fixed detector, verified timebase and $f=1000N/T$ Hz for count $N$ and duration $T$ in model ms. Report actual eligible and attempted counts; latency is defined only for responders and supported onset. Compare no-light response fractions rather than assigning every spike to illumination.

| Source setting and unit | Eligible / attempted | Early / late current change (a.u.) | Responded / eligible | Mean rate (Hz) | Recovery / notes |
| --- | --- | --- | --- | --- | --- |
| | | | | | |

**Interpretation and formative assessment.** For a deterministic introductory criterion, classify a level as reliably responsive only when at least three eligible trials all satisfy the declared rule. If ordered responses support a monotonic transition, bracket the threshold between the nearest lower tested non-reliable level and the lowest tested reliable level. With all or no levels reliable, report censoring conditional on monotonicity; with inconsistent, missing or nonmonotonic observations, report unresolved rather than invent a threshold. The tested response span is not an absolute dynamic range. A plateau in late total current may reflect normalisation clipping, illumination limits, adaptation, delivery or measurement resolution; a firing-rate plateau may arise downstream. Claim sensor saturation only with independent sensor/illumination evidence sufficient to distinguish these causes. Ask whether a visible Vm deflection below spiking threshold is a sensory response (yes, under a defined subthreshold criterion), and whether 50% LED command implies half the irradiance (not established). Use the same definitions in all compared conditions.

**Differentiation and outputs.** Introductory groups compare a few levels and record qualitative voltage/current responses. Advanced groups use more levels, balanced order, repeated runs, independent optical measurements and uncertainty estimates; report observed individual points and sample SD where at least two eligible observations exist. Pool only compatible settings and retain group/station identity. Provide the threshold/range plot, no-light controls, criterion, raw files and metadata to SEN-05 and STA-02. Treat any instructor-provided fallback data according to its provenance; artificial examples are not physical measurements.

**Sources / connections / priority.** Sources: \[T2 Ch.17; T3 Chs.8–12; T4 Part II; T5 Chs.1–3; G3\]. Natural follow-ons: SEN-05, STA-02. Development priority: Core module. Boundary: Light must be measured or operationally standardised; uncalibrated distance/brightness is not an absolute irradiance.

## SEN-03 — ON and OFF response analogies { #sen-03 }

| **Teaching intent** | Compare signed optical drive and firing during light onset, sustained illumination and release from light-dependent inhibition. |
| --- | --- |
| **Audience / prerequisites** | School to undergraduate; SEN-01; EPH-04 for quantitative timing and NPH-02 for signed drive. |
| **Logistics** | 45 min; 2–4 learners; one board and the SEN-01 optical apparatus or separate emulator Light route; GUI and recording. |
| **Mode / stages** | Board + GUI experiment; stages 1–10. |
| **Spikeling relationship** | 1 — Direct physical implementation; 2 — Direct board + GUI; 3 — Hybrid board + Jupyter; 7 — Conceptual analogy. |

**Learning outcomes.** By the end, learners can:

- Predict current polarity for the same nonnegative light stimulus at positive, zero and negative Photo-gain.
- Compare onset, illuminated and post-offset response windows under matched stimulus, geometry, gain magnitude and state history.
- Distinguish an ON-like increase in firing from release of light-dependent inhibition or possible rebound after offset, using an appropriate firing reference.
- Explain why a negative electrical command is not negative light, and why the rectified sensor stage cannot encode light below its startup reference as a negative light level.
- State why the analogy does not implement retinal ON/OFF bipolar or ganglion-cell pathways.

**Instructor preparation.** Verify the SEN-01 optical setup and reference with LED off at startup, and use only positive illumination commands interleaved with zero. Pilot one modest resolved optical level with symmetric effective gain magnitudes where supported. Explicitly hold gain ownership and decay/recovery fixed; verify actual settings after changes. Use Tonic Spiking in CC, other inputs zero. Establish a quiet receiver bias for the signed-current/Vm comparison. Separately select a stable spiking Patch bias with gain zero for the inhibition/offset comparison; do not change bias within that comparison. Use the same optical pulse schedule and geometry in each condition. A proposed pulse uses 500 model ms of reference, 500 ms light on, and at least 500 ms recovery. Inspect actual light delivery and extend recovery as required. Enable only Light routing in the emulator. Keep activity indicators from providing unwanted optical feedback. No claim is made that any chosen preset will produce an offset spike or rebound.

**Activity roadmap (45 min; proposed).**

| Time | Learner task | Evidence |
| --- | --- | --- |
| 0–8 min | Predict the sign of the light-related current under each gain, and firing during illumination and after offset. | Prediction matrix. |
| 8–15 min | Check gain-zero reference and one positive light pulse. Record source, geometry, bias, gain and state. | Reference recording. |
| 15–28 min | Compare positive and negative gain at the same quiet bias; repeat each condition with verified recovery. Inspect light-on and light-off traces. | Matched signed responses, attempted/eligible counts. |
| 28–37 min | At a separate stable spiking bias, compare zero and negative gain under the same pulse. Include post-light recovery. | Firing suppression and release observations. |
| 37–45 min | Prepare the onset/plateau/offset panel and justify whether an ON-like, OFF-like, suppressed or ambiguous response is supported. | Panel, claim and analogy boundary. |

**Measurement and assessment.** At a verified onset and offset use equal, predeclared observation windows (for example final 100 ms before onset, first 100 ms after onset, final 100 ms before offset and first 100 ms after offset), provided delivery and timing are independently sufficient. Otherwise describe stable light-off/on plateaux and label transition timing unresolved. Preserve complete finite windows and actual event definition. Compare baseline-relative total current in isolated CC, quiet Vm change and fixed-detector counts/rates; do not use spike amplitude as a subthreshold Vm response. With a fixed spiking bias compare negative-gain illuminated rate to the matched gain-zero illuminated reference, and post-offset rate to the pre-light spiking reference. A return to baseline is release from inhibition, not necessarily a rebound burst. For a claimed rebound, require a predeclared excess relative to matched reference with repeatable evidence; inspect any delayed intrinsic response and stimulus artefact. Keep valid zero counts, undefined latencies and invalid observations separate.

| Bias regime | Gain and actual source setting | Reference / early / late / post current change | Reference / during / post rate | Eligible repeats / notes |
| --- | --- | --- | --- | --- |
| Quiet | 0 / positive / negative (separate rows) | | | |
| Spiking | 0 / negative (separate rows) | | | |

Ask why an OFF-like response need not occur at a quiet bias when light is removed: inhibitory drive returns toward zero but a silent baseline can remain silent. Ask why opposite gains reverse the sign of the same instantaneous effective light drive, while the actual Vm and firing responses need not mirror one another. The reduced neuron is nonlinear and the optical pathway is state-dependent. Ask why this is not retinal ON/OFF circuitry: no sign-inverting retinal synapse, photopigment cascade or spatial receptive-field mechanism has been established by the activity. Do not confuse a negative stimulus-generator command (optical output off) with negative photogain.

**Differentiation and outputs.** For school/outreach, demonstrate polarity with indicators and describe return to baseline, without precise latency or receptor claims. Advanced groups include a locally checked rebound-capable preset and matched direct-current release protocol as a separate comparison; retain input history and do not infer a biological rebound mechanism. Submit the panel, settings, recordings, eligibility and limits to SEN-04 and DAT-06. Pilot the two bias regimes separately; if the firing control cannot be established, the signed-current task remains a distinct valid activity and the OFF-like firing task is not assessable.

**Sources / connections / priority.** Sources: \[T2 Ch.17; T3 Chs.8–12; T4 Part II; T5 Chs.1–3; G3\]. Natural follow-ons: SEN-04, DAT-06. Development priority: High-priority extension. Boundary: No claim should be made about retinal ON/OFF bipolar-cell circuitry.

## SEN-04 — Sensory adaptation and recovery { #sen-04 }

| **Teaching intent** | Separate light-dependent drive adaptation, recovery between pulses and intrinsic neuronal adaptation using controlled illumination histories. |
| --- | --- |
| **Audience / prerequisites** | Undergraduate; SEN-01, EPH-04; NPH-06 helpful. |
| **Logistics** | 60 min; 2–4 learners; one compatible board with fixed optical setup and GUI, or separate emulator Light route; spreadsheet or Python for derived metrics. |
| **Mode / stages** | Hybrid experiment; stages 1–10. |
| **Spikeling relationship** | 2 — Direct board + GUI; 3 — Hybrid board + Jupyter; 7 — Conceptual analogy. |

**Learning outcomes.** By the end, learners can:

- Predict changes in optical-drive magnitude under a sustained positive light command and a repeated pulse with incomplete recovery.
- Distinguish the sensor-path sensitivity state from intrinsic model-neuron adaptation and changes in physical illumination.
- Compare early/late current and paired-pulse recovery using predefined eligible windows, signed quantities and a denominator floor.
- Explain how decay and recovery settings affect the discrete update without identifying either slider with a biological time constant.
- Compare physical and virtual pathways only at documented settings and with an explicit input/measurement definition.

**Instructor preparation.** Use the SEN-01 arrangement, LED off during board startup and a fixed holder, ambient light, geometry and moderate positive gain. Use CC and a quiet fixed Patch bias; explicitly zero noise and synaptic contributions, disconnect unrelated inputs, clear virtual drugs and disable direct Current routing in the emulator. Keep Light routing enabled throughout both the illuminated and zero-light portions of each virtual trial. Verify effective gain and decay/recovery ownership. For V3, disabling gain override restores the physical knob; disabling decay or recovery override restores defaults, not zero. The [Neuron Interface](../../user-guide/neuron-interface.md) documents nominal V3 decay 0.001 and recovery 0.025; these may yield little visible adaptation at a given optical drive. Pilot modest changes to one coefficient at a time within supported controls, beginning from a recovered quiet reference. Record actual effective settings and do not require a decreasing response if the chosen regime does not produce one. If a zero-depletion control is supported, use explicit zero rather than disabling the control. Use a neutral reference and sufficiently long verified recovery, not an assumed reset after every pulse. Stop playback and restore neutral settings at the end.

**Implementation reference (source-reviewed, not a sensor calibration).** In the V3 firmware, after calculating the current from the rectified, normalised ADC signal, the sensitivity state is reduced in proportion to absolute current, subject to the configured minimum, then incremented by recovery and capped at unity. Both increments are scaled by the model-step ratio. For a state above the minimum and away from clipping, this is equivalent to an update $a_{k+1}=a_k-r_d|I_k|q+r_rq$ when the depleted state is below unity, where $q$ is the model-step ratio and $r_d,r_r$ are the effective coefficients. Respect the conditional updates and floors at the boundaries; this simplified expression is not an exponential recovery law. During a dark interval with no light current, the V3 state below unity recovers by a fixed increment until it reaches one. The desktop emulator uses a different drive mapping $I_k=0.01\max(0,S_k)G a_k$ after its stimulus dead zone, with slider-scaled decay/recovery, no raw ADC or physical moving average. Its reviewed helper floors the depleted state at zero and adds the recovery increment if below one, without a final unity cap. Do not silently clamp that helper in a reference calculation or assume matching gain scales or coefficients across routes. Report this source-level difference as an implementation caveat, not a measured discrepancy; no code has been changed. Sources: [V3 optical update](https://github.com/OpenSourceNeuro/Spikeling/blob/dev_max/Firmware/Spikeling_V3/Core_functions.h) (use the current repository path and verify the installed revision), and [desktop optical helper](https://github.com/OpenSourceNeuro/Spikeling/blob/dev_max/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/features/emulator/scope.py). The reviewed file blob identifiers are `e6ca112b0f69f7240f43c428830de0ec88327325` and `b45a486c13e38ba5645d0ac8e8701f36fb5f1672`, respectively; a file blob identifies content, not a complete release.

**Proposed stimulus panel.** Use the generator's verified positive light pulses or a separately timed external light source. Save the original schedule; confirm optical delivery independently when making onset-dependent measurements. Use a stable LED command outside the effective dead zone, with amplitude determined from SEN-02. Start with one 500 ms and one 1500 ms light plateau, and equal 500 ms probe pulses separated by light-off gaps of 100, 500 and 1500 model ms. Allow at least 500 ms reference and post-pulse recovery initially, extending both until repeatability is demonstrated. Keep the amplitude, gain, geometry and other input settings fixed. Use three attempted repeats per selected condition as an initial teaching panel; retain actual eligible counts and extend if necessary. The full panel may exceed 60 minutes at slow board speed; the standard class uses one sustained duration and two gap conditions, or assigns conditions to groups. Use separately acquired, compatible data if combining groups. In the emulator do not disable Light between pulses because the reviewed helper is not advanced while the route is disabled. A zero-light command with the route still enabled is the dark recovery condition. A board's elapsed wall-time illumination need not match model duration; apply EPH-04 and record both time domains when available.

**Activity roadmap (60 min; proposed).**

| Time | Learner task | Evidence |
| --- | --- | --- |
| 0–10 min | Predict changes during sustained light and paired pulses; select one fixed decay/recovery setting and a denominator floor. | Hypothesis, settings, planned windows. |
| 10–20 min | Verify LED-off, gain-zero and recovered nonzero-gain references. Pilot repeatable illumination and inspect isolated total current. | Reference traces and delivery evidence. |
| 20–35 min | Record sustained illumination and recovery; repeat at the same conditions or compare a single changed decay setting in a separate run. | Early/late trace panel, actual durations. |
| 35–48 min | Record paired equal light pulses at two selected gaps, with complete recovery before each pair. | Matched pairs, eligibility and gap table. |
| 48–60 min | Calculate adaptation and recovery indices, compare current and Vm/firing, discuss alternate causes and restore neutral controls. | Plots, individual measurements and conclusion. |

**Measurement and assessment.** Use original CC traces and source settings, not just the generator preview. Under isolated inputs, the baseline-relative total current is an operational estimate of optical drive, not a recorded independent photodiode channel. For each sustained pulse choose a baseline window (e.g. final 100 ms before onset), an early window (first 100 ms after verified onset) and a late window (last 100 ms before verified offset). Compare means of the signed baseline-relative current; use their magnitudes $E$ and $L$ for a fixed polarity with verified sign and no competing drive. Treat a sign reversal or unresolved delivery as a separate observation, not an adaptation index. Define $A_I=1-L/E$ when $E$ exceeds the declared current-resolution/noise floor and both windows are valid. A valid late zero gives one, a larger late response gives a negative index, and a weak/invalid denominator gives undefined. The early window is not necessarily the peak and the late window is not necessarily steady state. Compare Vm on non-spiking windows, or rates on equal complete windows with a fixed reviewed detector if spiking. Use [NPH-06](neurophysiology.md#nph-06) for the separate firing adaptation index; do not identify the two indices with each other. An apparent decline in firing without a decline in optical-drive estimate does not demonstrate sensor adaptation.

For paired pulses, define the gap from the first observed offset to the second onset (distinct from onset-to-onset interval). Use equal early windows, a common recovered dark baseline for both responses and the same sign convention. Require complete, nonoverlapping windows, verified delivery, a reproducible initial state and no intervening optical stimulus. Check the current immediately before pulse two; residual light/current or a drifting reference makes attribution uncertain. Calculate $R=E_2/E_1$ only above the denominator floor and retain both magnitudes; do not force a second local baseline to zero when optical carryover is present. If onset/offset evidence is insufficient, restrict reporting to stable plateaux, omit latency and paired timing metrics. Preserve raw traces, metadata, actual gaps, rejected attempts and timing evidence. Plot individual values and mean/sample SD where at least two eligible values exist. A ratio near one suggests recovery of the chosen observable under that protocol, not direct recovery of a hidden state or a biological time constant. Use a matched no-light interval and, where practical, direct-current NPH-06 comparison as controls; do not equate LED command percentage with current or absolute irradiance.

| Route / coefficients / light command | Trial / gap (ms) | Early / late current magnitude (a.u.) | Adaptation index | First / second early magnitude (a.u.) | Recovery ratio | Vm or rate / eligibility |
| --- | --- | --- | ---: | --- | ---: | --- |
| | | | | | | |

**Worked arithmetic (invented, not acquired data).** A valid early magnitude of 4 a.u. and late magnitude of 2.5 a.u. give $A_I=0.375$. Equal probe pulses giving 4 and 3 a.u. in valid early windows produce $R=0.75$. If the first response is indistinguishable from the baseline floor, report the ratio undefined rather than zero. A larger second response is a valid observation if delivery and baseline are supported; investigate state history and illumination before interpreting it.

**Differentiation and outputs.** Introductory groups compare short and prolonged illumination descriptively. Advanced groups compare two decay or recovery settings one at a time, repeat matched physical and virtual routes separately, or test whether the actual effective drive explains the observed change. A sensitivity fit or physical light calibration needs additional evidence. Submit raw files, annotated windows, adaptation/recovery curves and limitations to NPH-06 and STA-03. No released reference dataset or accepted timing/optical calibration is implied.

**Sources / connections / priority.** Sources: \[T2 Ch.17; T3 Chs.8–12; T4 Part II; T5 Chs.1–3; G3\]. Natural follow-ons: NPH-06, STA-03. Development priority: High-priority extension. Boundary: Separate photodiode firmware decay/recovery, neuron adaptation and illumination artefacts in interpretation.

## SEN-05 — Reliability, tuning and signal detection { #sen-05 }

| **Teaching intent** | Quantify detection and response variability for repeated controlled optical commands, then examine how responses depend on stimulus modulation frequency. |
| --- | --- |
| **Audience / prerequisites** | Advanced undergraduate to master's; SEN-02, DAT-06, STA-01; EPH-04 for all timing and SEN-04 for history controls. |
| **Logistics** | 60 min; 2–4 learners; one compatible board and fixed optical apparatus or separate emulator Light route, GUI and spreadsheet/Python; locally acquired repeats or instructor-supplied data with provenance. |
| **Mode / stages** | Hybrid experiment/Jupyter; stages 1–10. |
| **Spikeling relationship** | 3 — Hybrid board + Jupyter; 5 — Recorded-dataset analysis; 7 — Conceptual analogy; 8 — External computational comparison. |

**Learning outcomes.** By the end, learners can:

- Construct matched signal-present and signal-absent observation windows and classify responses with a fixed rule.
- Compute hit, miss, false-alarm and correct-rejection counts, hit/false-alarm fractions and a descriptive sensitivity index with a declared extreme-rate correction.
- Distinguish reliability, spontaneous activity, conditional latency, firing rate and classification performance; preserve trial eligibility and uncertainty.
- Compare responses to a small panel of verified flicker frequencies at fixed light level and duty cycle without assuming identical delivered irradiance or state history.
- Distinguish single-model tuning and decoding from biological population coding and generalisable performance.

**Instructor preparation.** Use the SEN-02 threshold bracket and SEN-04 recovery checks. Choose a fixed CC bias, moderate positive effective gain, fixed geometry and a repeatable near-threshold light probe. Fix other drives at zero except the intentionally varied internal Noise control. Verify noise ownership at each setting; use zero and one modest nonzero value (e.g. GUI 10, pilot locally) as separate runs, following [Noise-dependent excitability](../../experiments/excitability-and-threshold.md). Do not confuse internal Gaussian current with optical command modulation or external electrical noise. Use a fixed reviewed main-Vm crossing detector, not Trigger as a spike flag. Choose an active window duration in advance (e.g. 200 model ms) and a quiet or reproducible pretrial reference, extending the gap to support recovery. Under noisy conditions retain valid spontaneous pretrial spikes and record them; do not silently select only quiet windows. Pilot signal-present delivery and signal-absent neutral light independently. A schedule or observed stimulus command is not an independent optical measurement. For precise physical timing and tuning, verify actual illumination with appropriate independent observation and the station's EPH-04 evidence, or label command-based comparisons explicitly and omit unverified optical latency/frequency claims.

**Core detection activity.** Present one fixed positive probe and matched zero-light trials at each of the two noise settings. Keep reference, observation duration, recovery, bias, gain and other settings identical, and balance or randomise the order where the setup permits; record order and actual signal labels independently of neuronal response. A zero-light interval can be a preplanned pseudo-trial with documented boundaries, even if a zero-amplitude command produces no trigger. Do not detect signal-absent trials by searching for silent Vm. Aim for 20 attempted trials of each class per noise level in a full practical. For the 60-minute class, distribute noise levels or use fewer prospectively declared screening trials and analyse a locally checked reference recording if supplied; no bundled validated dataset is assumed. Require complete valid windows and known signal class; record ambiguous delivery and other invalid trials as exclusions, not misses or correct rejections. Define a positive response as at least one accepted main-Vm crossing in the predeclared observation window. For a valid signal trial, no spike is a miss; for a valid no-signal trial, a spike is a false alarm. Counts, firing rate and conditional latency may be additional outcomes; do not change the response rule after examining class performance.

**Activity roadmap (60 min; proposed).**

| Time | Learner task | Evidence |
| --- | --- | --- |
| 0–10 min | Predict signal and no-signal responses; declare decision rule, windows and trial design. | Protocol and prediction. |
| 10–20 min | Pilot near-threshold illumination and zero-light controls; check noise, delivery, timebase and recovery. | Settings and reviewed example trials. |
| 20–40 min | Collect balanced probe/no-probe repeats at the assigned noise level(s) or review compatible labelled reference recordings. | Trial table with class labels, order and exclusions. |
| 40–53 min | Construct confusion matrix, calculate rates and compare conditions; plot individual trial counts. | Detection metrics and uncertainty description. |
| 53–60 min | Interpret misses, false alarms, state dependence and evidence limits; plan the flicker extension. | Claim, limitation and future test. |

**Detection metrics.** For eligible signal trials let $H$ and $M$ denote hit and miss counts; for eligible no-signal trials let $F$ and $C$ denote false alarms and correct rejections. Report $h=H/(H+M)$ and $f=F/(F+C)$; the rate for an empty class is undefined. Overall accuracy $(H+C)/(H+M+F+C)$ depends on class prevalence; balanced accuracy $(h+1-f)/2$ weights classes equally when both rates exist. A descriptive equal-variance Gaussian signal-detection index is $d'=\Phi^{-1}(h)-\Phi^{-1}(f)$. For small samples and extreme rates, use the same loglinear correction in every condition: $h_c=(H+0.5)/(H+M+1)$ and $f_c=(F+0.5)/(F+C+1)$, then calculate corrected $d'$ from these rates (both classes must still have eligible trials). Report raw fractions and corrected index separately. Python's standard-library `statistics.NormalDist().inv_cdf(p)` can evaluate the inverse normal CDF for probabilities strictly between zero and one; use a spreadsheet equivalent if preferred. Do not interpret this descriptive index as proof of the Gaussian assumptions, an intrinsic sensor property, or causal attribution of individual spikes. Report eligible/attempted class counts, individual responses and uncertainty; repeated windows in one simulated trajectory may be serially dependent. Compare noise conditions only with matched protocol, state and class definition. An optional interval estimate must state the independence assumption; do not treat repeated trials as independent biological units.

| Noise / stimulus condition | Signal attempted / eligible | Hits / misses | No-signal attempted / eligible | False alarms / correct rejections | Hit / false-alarm fractions | Corrected d-prime / notes |
| --- | --- | --- | --- | --- | --- | --- |
| | | | | | | |

**Worked arithmetic (invented, not acquired data).** With 16 hits and four misses in 20 eligible signal trials and four false alarms and 16 correct rejections in 20 eligible no-signal trials, $h=0.8$, $f=0.2$, balanced accuracy is 0.8 and corrected $d'$ is approximately 1.58 (using 16.5/21 and 4.5/21). If a condition produces 20 hits but also 20 false alarms, its raw hit fraction is one but its corrected $d'$ is zero. Good response reliability alone does not establish discrimination. A silent trial has count and rate zero if valid; its first-spike latency is undefined.

**Optional tuning extension (separate 45–60 min session).** Use [Stimulus recipes](../../experiments/stimulus-recipes.md), Recipe 9, to construct square-wave positive-light modulation at fixed command amplitude and nominal duty cycle (e.g. 50%); pilot a few accessible frequencies, initially 2, 5 and 10 Hz in model time. Keep mean command, geometry, gain, decay/recovery and bias fixed, and compare noise-free conditions first. Confirm the observed waveform, actual periods, duty cycle and timing evidence; do not presume equal physical mean illumination or equal delivered current. Use at least six complete cycles, discard two initial cycles by a declared settling rule, and compare complete settled cycles with their actual duration and exposure. Extend acquisition and recovery if needed; use one frequency per recording and repeat in a balanced order. Plot mean count-based rate over the eligible complete interval, response fraction per eligible light-on cycle, and baseline-relative current modulation or early/late contrast where supported. Rate per unit time and probability per cycle answer different questions; preserve denominators and actual on-duration (which necessarily varies with frequency at fixed duty cycle). A phase or latency result requires verified optical edge timing and sufficient resolution; otherwise use command alignment labelled as such or omit it. Inspect the matched no-light baseline. A peak among tested frequencies is a descriptive maximum for this input and operating point, not proof of an intrinsic resonant frequency or a retinal tuning mechanism. Do not interpret a changing current modulation as exclusively neuronal tuning; the optical drive and adaptation may be changing as well. If the light timing is unresolved, restrict conclusions to repeated command conditions or use separately labelled numerical demonstrations.

**Differentiation and outputs.** A short activity compares a predeclared detection rule against one noise-free and one noisy condition using eligible counts. Advanced groups explore multiple decision thresholds on a development set and evaluate a frozen rule on separate recordings (not neighbouring windows randomly split from the same run); report both class rates, uncertainty and provenance. Plot an exploratory ROC only when multiple thresholds are evaluated on a continuous response feature with known labels, and keep training/selection separate from held-out evaluation. A single-model experiment establishes neither population coding nor performance on independent biological neurons. Submit confusion matrices, individual trial table, source files, settings, timing evidence and optional tuning plot to DAT-08 and STA-06. No validated notebook or prepared dataset is claimed.

**Sources / connections / priority.** Sources: \[T2 Ch.17; T3 Chs.8–12; T4 Part II; T5 Chs.1–3; G3\]. Natural follow-ons: DAT-08, STA-06. Development priority: Advanced specialised module. Boundary: A single model or repeated windows do not demonstrate biological population coding; any multi-model extension must define its units and dependencies.

## Family pilot acceptance

The following checks concern proposed teaching activities, not accepted hardware/emulator results. Apply each to its intended station and route, using the [experimental acceptance register](../experimental-acceptance.md) status vocabulary. Record not assessable quantities and unsupported pathways explicitly; do not convert them to passes.

| ID | Evidence required |
| --- | --- |
| SEN-P01 | Fixed geometry and startup reference for the physical route, or documented virtual Light route; effective controls and recording provenance retained. |
| SEN-P02 | Gain-zero reference and signed optical-drive contrast at fixed bias; distinguish total current from independently measured photocurrent. |
| SEN-P03 | Graded input axis and operational threshold/range criterion recorded; no claim of absolute irradiance or physical sensor saturation without calibration. |
| SEN-P04 | ON/OFF comparison separates quiet and spiking bias; return to baseline is distinguished from rebound. |
| SEN-P05 | Sustained and paired optical pulses have reviewed delivery, eligible windows and recovery history; adaptation and recovery indices use a justified denominator floor; backend differences retained. |
| SEN-P06 | Signal and no-signal windows have independent class labels and comparable exposure; confusion matrix, raw rates and corrected index agree with counts; missing/invalid data remain separate. |
| SEN-P07 | For optional tuning, verified frequencies/duty cycle and settled coverage support the stated metric; command proxies, optical timing and biological interpretation limits are explicit. |

Instructor acceptance additionally requires actual learner evidence, checked durations, equipment availability, fallback material and tested assessment for the target teaching context. Source review and independent arithmetic do not close these gates.
