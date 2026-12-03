# Electrophysiology and instrumentation

!!! info "Curriculum status"
    EPH-01 to EPH-06 are source-reviewed pilot teaching specifications linked to the detailed experimental, acquisition and electrical references. They are not instructor-validated lessons. EPH-04 defines a local timing-evidence gateway; its inclusion here does not mean any teaching station has passed it. See [Development status](../development-status.md) and the [experimental acceptance register](../experimental-acceptance.md) for the distinction between source review, local pilots and release.

[Return to the module catalogue](index.md)

For the activities below, use a compatible V3 board or the desktop emulator where specified; check the installed versions and consult [classroom setup](../classroom-setup.md). The emulator does not provide physical electrical measurements. Complete EPH-04 before using quantitative timing results; until then, treat time-dependent interpretations as provisional. Retain raw recordings, matching metadata where available and independent setting logs; record deviations and exclusions rather than forcing predictions.


**Family source cluster:** \[T1 Ch.2; T2 Chs.9–10; M1; G3–G5, G9\]

## EPH-01 — Current clamp: command and response { #eph-01 }

| Item | Teaching specification |
| --- | --- |
| Concept | In model CC, a signed input command contributes to total drive; Vm is the dependent state observation. |
| Audience and prerequisites | Undergraduate; FND-04, NPH-02; EPH-04 for quantitative timing. |
| Logistics | 45 min; 2–3 learners, one compatible V3 board and USB/GUI or one emulator station; no external signal cable required. Calculator or spreadsheet optional. |
| Mode and relationship | Guided experiment; stages 3–7, 10–11; codes 1, 2 and 7 (physical board, board/GUI, bounded analogy); emulator alternative code 6. |
| Primary resource | [Lab 0 — Signed current injection](../../experiments/patch-clamp-style-labs.md#lab-0-warm-up-finding-threshold-current-clamp-intuition). |

**Learning outcomes.** By the end, learners can:

- Label the controlled Patch setting, total model input and dependent Vm on a protocol diagram, with the appropriate units.
- Establish and document a zero-command CC reference with unrelated inputs controlled and verify the effective ownership of the command.
- Compare baseline-relative late Vm deflections and recovery for small signed commands using declared windows and an explicit spike-exclusion rule.
- Calculate a local voltage-versus-command slope in mV/a.u. from two distinct accepted levels, without interpreting it as calibrated membrane resistance.

**Instructor preparation.** Run the linked Lab 0 on the actual backend; pilot small signed commands around zero and check that the intended range gives a quiet baseline and non-spiking plateaus. The full D7 procedure uses three repeats per level. Check the recording path, sidecar association, and [CSV contract](../../data-analysis/csv-format.md). For manual board Patch steps, prepare a settings log because an independent command-current column may be absent. Have a previously reviewed local recording or a clearly labelled arithmetic example for stations unable to record; the latter does not qualify as experimental evidence.

**Activity roadmap (45 min; installation and prior timing checks excluded).**

| Time | Activity and evidence |
| --- | --- |
| 0–5 min | Predict the sign of the voltage change for negative and positive input. Draw command → summed drive → model state → reported Vm. Identify the reference and the controlled variables. |
| 5–15 min | Establish isolated CC and a quiet zero Patch reference with the Tonic Spiking preset; explicitly set Noise, photogain and synaptic inputs to zero, disable other stimulation and clear drugs. Confirm effective settings and total-current trace. Pilot −1 and +1 a.u. (or the nearest supported quiet levels) and recover at zero. |
| 15–30 min | Follow Lab 0 for at least 200/300/200 ms reference/active/recovery in recorded model time, extending where required. Use one negative and one positive accepted level for the short session; aim for three repeats per level if coverage permits. Record the actual commands and plateau intervals; never use stopwatch or slider-click time as an acquisition timestamp. |
| 30–40 min | Review complete finite late windows (last 100 ms of reference, active and recovery, each within its own plateau). Reject ambiguous, clipped, spiking or incomplete subthreshold windows. Compute late minus reference Vm, recovery minus reference and local slope for accepted distinct levels. Retain individual points and eligible counts; note trends rather than call a drifting plateau an equilibrium. |
| 40–45 min | Compare predictions with observed traces, explain departures, preserve files and return Patch to zero before releasing control or disconnecting. |

**Learner evidence and assessment.** Submit a labelled protocol diagram and a table with trial ID, source/version, Patch command (a.u.), observed total current, baseline/late/recovery windows and Vm means (mV), spike status and exclusion reason. Include an annotated trace and local slope calculation. For the invented example −2.4 mV at −2 a.u. and +3.6 mV at +2 a.u., the local secant is 1.5 mV/a.u.; asymmetry need not mean a fault. Ask why total input is not automatically an independent command, and why this slope cannot be reported in MΩ. A successful response cites the model-current scale and the nonlinear CC dynamics; a visually plausible trace alone is insufficient evidence of isolation or delivery.

**Differentiation and limits.** For a qualitative board demonstration compare direction and recovery without precise timing, rather than estimating kinetics. For advanced groups use the full Lab 0 panel with repeated levels, report sample SD when defined and explore nonlinearity. The current-clamp model is not a physical electrode/seal/access-resistance circuit. Its command uses arbitrary model-current units, not a calibrated biological current. The measured output of this exercise is model behaviour; no passive RC constant or ionic mechanism follows from a local slope alone.

**Inputs → outputs.** Reuse the FND-04 variable dictionary and NPH-02 polarity comparison; produce the protocol diagram, trace set and reviewed measurement table for NPH-03 and MET-03.

**Sources / connections / priority.** Sources: \[T1 Ch.2; T2 Chs.9–10; M1; G3–G5, G9\]. Natural follow-ons: NPH-03, EPH-02, MET-03. Development priority: Core module. Status: source-reviewed pilot specification; local acquisition and classroom acceptance pending.

## EPH-02 — Model voltage clamp and clamp current { #eph-02 }

| Item | Teaching specification |
| --- | --- |
| Concept | A numerical equivalent-circuit clamp supplies current in response to a voltage command; finite access can separate command voltage from actual Vm. Passive and active membranes require different interpretations. |
| Audience and prerequisites | Advanced undergraduate to master’s; EPH-01, FND-02; EPH-04 for quantitative timing. |
| Logistics | 60 min; 2–3 learners; compatible V3 board and GUI or desktop emulator, USB only; calculator/spreadsheet, optional reviewed local example recording. Full active protocol is a separate extension. |
| Mode and relationship | Board + GUI experiment; stages 3–7, 10–11; codes 2, 7 and 8 (board/GUI, analogy, external numerical comparison); emulator alternative code 6. |
| Primary resources | [VC-1 and VC-2](../../experiments/patch-clamp-style-labs.md); [Comparative experimental analysis](../../data-analysis/comparative-analysis.md). |

**Learning outcomes.** By the end, learners can:

- Contrast the independent and dependent quantities of CC and VC; distinguish absolute command voltage, actual Vm and model clamp current.
- Predict late passive clamp-current polarity and the command-minus-Vm error from the isolated finite-access circuit.
- Measure late current and actual Vm on eligible reviewed plateaus, compare them with source-defined circuit predictions and label discrepancies without claiming physical calibration.
- Explain why charging current, finite access and ionic current contributions complicate early active-VC responses and pharmacological subtraction.

**Instructor preparation.** Use VC-1 first. Confirm the installed V3 or desktop implementation supports Passive VC and the intended control route; legacy V2 VC is not interchangeable. The audited passive defaults are 20 pF membrane capacitance, 500 MΩ membrane resistance, 5 MΩ access resistance, −70 mV leak reversal and −20/+20 nA current limits. Verify the configuration, especially on boards previously used for firmware-only experiments; selecting Passive is not proof of default circuit parameters. Prepare a reviewed command/current/Vm example if live command evidence is unavailable. Use the existing VC-2 arithmetic illustration for the core discussion, or separately pilot its full active protocol. Do not promise live active-VC acquisition in the same 60-minute class.

**Activity roadmap (60 min; setup and timing gateway completed beforehand).**

| Time | Activity and evidence |
| --- | --- |
| 0–10 min | Draw CC and VC control/response diagrams. Predict the sign of supplied clamp current for absolute commands −80 and −60 mV from a −70 mV holding level. Separate actual Vm from command. |
| 10–20 min | Isolate the inputs as in VC-1, select Passive VC and enable the holding command at −70 mV. Inspect Vm and clamp current (nA); confirm access mode/default configuration and a stable reference. Do not use total CC current for VC analysis. |
| 20–35 min | Follow VC-1: record −80 and −60 mV as the reduced two-level panel, returning to holding between trials. Target at least 100/100/100 ms of recorded model-time reference/active/recovery; aim for three repeats per level. Log manual command settings independently or verify the actual command channel and scheduled steps. Use separate files for different clamp modes and configurations. |
| 35–45 min | Compare late Vm and clamp current over the final 20 ms of each reviewed baseline and plateau, check recovery, and plot current against the documented command axis. An unestablished command is not eligible for a command-axis point. Report actual Vm separately, label any manual command log, and retain counts and exclusions. |
| 45–55 min | Compare late observations with the passive predictions below. Discuss early charging and the difference between endpoint Vm and interval-mean current. Use the VC-2 control-minus-drug example to distinguish a drug-sensitive total current from an isolated channel current. |
| 55–60 min | Submit evidence, return to holding before leaving VC, then restore neutral CC and suitable physical ownership. Save raw and derived files separately. |

**Reference calculation and assessment.** With other drive absent and no current limiting, the passive steady current is $I_\infty=(V_{\mathrm{cmd}}-E_L)/(R_m+R_a)$, in nA when voltage is in mV and resistance in MΩ. The actual late Vm is $V_\infty=V_{\mathrm{cmd}}-R_a I_\infty$. These source-defined default predictions are not acquired data:

| Command (mV) | Late Vm (mV) | Late clamp current (nA) | Command minus Vm (mV) |
| ---: | ---: | ---: | ---: |
| −80 | −79.9010 | −0.019802 | −0.0990 |
| −70 | −70.0000 | 0 | 0 |
| −60 | −60.0990 | +0.019802 | +0.0990 |

Students submit a command–response diagram, reviewed plateau table (command provenance, actual Vm, current, error, window, eligibility), a labelled I–V plot and a critique of the measurement. Check that they explain why the default charging time constant is about 0.099 ms (barely resolved at a nominal 0.1 ms sample interval), and why the first sampled current cannot be treated as an instantaneous peak or used with endpoint Vm to recover access resistance. Current limiting cannot be ruled out from an ordinary CSV alone. For an invented active example, −3 nA control and −0.5 nA TTX at the same relative time give −2.5 nA control-minus-TTX; this is a TTX-sensitive total clamp-current difference, not isolated sodium current. Require a statement of subtraction direction and voltage-history assumptions.

**Advanced extension (separate 45–60 min after VC-1).** Follow VC-2 for the matched active voltage family, drug-free control, TTX and TEA conditions; inspect actual Vm and clamp errors, eligible early and late windows, matched groups and subtraction sign. A drug-sensitive difference can contain changes in capacitive, leak and other ionic contributions under finite access; do not identify channels solely from trace shape. The virtual pharmacology and circuit parameters describe simulated mechanisms only. Ideal/access comparisons or circuit-parameter changes require the independently verified V3 harness or the analytical extension in VC-1; they are not normal GUI controls, and the audited desktop solver is access-only. Never connect biological electrodes. No data are to be fabricated if the necessary command evidence or timing is unavailable.

**Inputs → outputs.** Reuse EPH-01's command/response map and measurement discipline; produce the VC plot and clamp-interpretation critique for CMP-08 and EPI-02.

**Sources / connections / priority.** Sources: \[T1 Ch.2; T2 Chs.9–10; M1; G3–G5, G9\]. Natural follow-ons: CMP-08, EPI-02. Development priority: Advanced specialised module. Status: source-reviewed pilot specification and analytical examples; actual passive and active backend pilots pending.

## EPH-03 — Analogue, digital and event signals { #eph-03 }

| Item | Teaching specification |
| --- | --- |
| Concept | Encoded physical voltage, digital state/edges, protocol markers and sampled model variables are distinct representations with different units and measurement rules. |
| Audience and prerequisites | School to undergraduate; FND-04; EPH-04 before quantitative edge timing. |
| Logistics | 45 min; 2–3 learners; one compatible board, USB and GUI; connector diagram and one recording. Optional instructor-operated high-impedance oscilloscope and verified TRS breakout. Emulator/printed-data alternative cannot measure physical signals. |
| Mode and relationship | Instructor-led practical; stages 3–7, 10–11; codes 1 and 2 (physical and board/GUI); conceptual or recorded-data alternative codes 7 and 5. |
| Primary resources | [Controls and I/O](../../user-guide/controls-and-io.md), [CSV format](../../data-analysis/csv-format.md), [Calibration](../../hardware/calibration.md). |

**Learning outcomes.** By the end, learners can:

- Identify the direction and documented contacts of Axon Output, Synapse input and Stimulus Output, and explain the role of the common signal reference.
- Distinguish an encoded analogue waveform from a digital spike indication, rising-edge event, optical PWM carrier and protocol marker.
- Match recording fields to their actual representation and units, identifying which event identities or physical quantities are not established by a standard CSV.
- Explain the V3 midscale electrical zero and compute illustrative converter codes without assuming a measured transfer function or transferring V3 scaling to V2.5.

**Instructor preparation.** Prepare an annotated connector map for the actual PCB revision and the applicable [pinout reference](../../reference/pinout-and-connectors.md). Verify CC recording and the available channels. External instrumentation is optional: only a qualified instructor should attach a high-impedance scope using a verified breakout after checking direction, pin assignments, common reference, loading, voltage limits and grounding as specified in Calibration. Do not attach arbitrary external voltages, connect outputs, use incompatible plugs or defeat protective earth. If measurements cannot safely be made, use the connector schematic and a recorded trace or the numerical encoding exercise; do not label them as measured hardware. No additional electrical connection is required for the standard GUI-only variant.

**Activity roadmap (45 min).**

| Time | Activity and evidence |
| --- | --- |
| 0–10 min | Classify signal cards: model Vm, DAC output, digital axon state, received synaptic edge, stimulus percentage, PWM, Trigger and inferred spike. Draw the verified TRS contact map and connector directions. |
| 10–20 min | Establish a quiet CC baseline and then a modest positive Patch command that evokes visible model activity; log the source and effective settings. Observe Vm and indicators, save a short trace if possible. Note that indicator state depends on its enable setting and is not an independent event count. Return Patch to zero. |
| 20–30 min | Review CSV headers and inspect main Vm, stimulus, total current and Trigger. Compare inferred upward Vm crossings with the protocol marker and optional source event fields when present. Do not infer native output pulses or exact delivered edge timing from the marker or Vm alone. Optional instructor demonstration observes Axon Output Tip and Ring with the verified instrument setup; label physical volts and wall-clock time separately from model mV and model time. |
| 30–40 min | Complete the signal table below and calculate ideal V3 stimulus codes for −100%, 0% and +100%; discuss dead zone, quantisation, encoded zero and the difference between optical PWM and the envelope. These are arithmetic endpoints, not commands students need to apply. |
| 40–45 min | Submit the wiring diagram, annotated trace or reference exercise and comparison table. Identify missing observations explicitly; explain why a compatible connector and similar-looking waveform do not prove compatibility or event equivalence. |

**Signal dictionary and formative assessment.**

| Representation | Units / interpretation | Evidence and limitation |
| --- | --- | --- |
| Axon Output Ring | Physical voltage representing model Vm through DAC scaling | External measurement requires calibration; GUI Vm is not a physical oscilloscope trace. |
| Axon Output Tip | Digital state under firmware event logic | A measured rising edge is distinct from a sampled Vm crossing and from the numerical reset tick. |
| Synapse input Tip / Ring | Received event input / encoded presynaptic Vm | A receiving edge triggers the synaptic event logic; analogue waveform alone does not establish a received event. |
| Stimulus Output Tip / Ring | Optical PWM / signed electrical stimulus around midscale | Carrier edges are not a calibrated TTL onset marker; negative command is not negative light. |
| `Spikeling Vm (mV)` | Reported model state/representation | A fixed reviewed voltage crossing can estimate events but is not native spike truth. |
| `Stimulus (%)`, `Trigger` | Requested/observed stimulus representation as recorded; protocol marker | Neither establishes delivered current or native spike count; verify provenance and actual traces. |
| `Total Current Input (a.u.)` | CC summed model drive | Not physical current in nA, and not necessarily the independent command. |

For ideal active V3 stimulus mapping, $D=2048+\operatorname{round}(2047A/100)$, where $A$ is the signed percentage. Expected arithmetic codes are 1, 2048 and 4095 at −100%, 0% and +100%. Zero stimulus is midscale, not zero connector voltage. Actual conversion depends on reference, loading, conditioning, dead zone and hardware revision. The separate ideal ADC/DAC 3.3 V reference example gives 3.3/4096 V ≈ 0.806 mV per code, not actual accuracy or guaranteed safe voltage. Ask why a high digital state spanning several recorded samples cannot be counted as several incoming edges, and why the `Trigger` column cannot be used as a spike counter. A satisfactory answer gives the relevant event definition and its source; learners must not fill missing signals with zero or claim measured edge timing without instrumentation and validation.

**Differentiation and limits.** For school/outreach groups use signal cards and live indicators qualitatively. For advanced groups extend to EPH-04 timing validation and EPH-06 calibration, preserving separate physical and model time axes. An emulator can demonstrate recorded variables but cannot certify physical pin assignments, electrical levels or transfer accuracy. The analogue representation is scaled model output, not a biological membrane voltage measured at the connector.

**Inputs → outputs.** Reuse FND-04's variable dictionary; produce a source-labelled signal dictionary, wiring diagram and annotated trace for NET-01, DAT-01 and MET-02.

**Sources / connections / priority.** Sources: \[T1 Ch.2; T2 Chs.9–10; M1; G3–G5, G9\]. Natural follow-ons: NET-01, DAT-01, MET-02. Development priority: Core module. Status: source-reviewed pilot specification; physical electrical and classroom checks pending.

## EPH-04 — Sampling and timebase validation { #eph-04 }

| Item | Teaching specification |
| --- | --- |
| Concept | Model integration time, recorded sample coordinates, physical elapsed time and protocol/event time are different quantities. Quantitative temporal claims require evidence appropriate to each clock. |
| Audience and prerequisites | Undergraduate to doctoral methods; FND-04. EPH-03 is useful for the electrical extension. |
| Logistics | 60 min; 2–3 learners; compatible V3 board with USB and GUI or desktop emulator, spreadsheet or Python; reviewed local timing recording if available. Optional instructor-operated independent time reference and verified breakout for physical verification. |
| Mode and relationship | Methodology and acquisition exercise; stages 3–7, 10–11; codes 2, 3 and 7 (board/GUI, external analysis, bounded analogy); emulator alternative code 6 and local recorded-data alternative code 5. |
| Primary resources | [CSV format](../../data-analysis/csv-format.md), [Recording and export](../../user-guide/recording-and-export.md), [Stimulus recipes](../../experiments/stimulus-recipes.md), [Calibration](../../hardware/calibration.md). |

**Learning outcomes.** By the end, learners can:

- Distinguish model step, stored sample interval, wall-clock cadence, display refresh and event/protocol timestamps; calculate a nominal sample rate and predicted wall duration with labelled units.
- Audit a saved recording for header and metadata agreement, finite strictly increasing model time, sample interval, discontinuities and eligible observation coverage.
- Compare an internally programmed periodic reference with the recorded stimulus and explain why agreement alone cannot verify independent physical time or exclude packet loss.
- Document which timing claims are supported by the actual source, independent reference and acquisition diagnostics, and issue a scoped station/session timing record without certifying unsupported capabilities.

**Instructor preparation.** Use the [experimental acceptance register](../experimental-acceptance.md) and its P1 gate. Record board ID/revision, firmware and GUI build, backend, host, serial settings where applicable, requested speed, declared model interval and acquisition route. Verify the installed settings and recording path. Pilot a reproducible periodic electrical/current protocol (e.g. the neutral baseline and positive intensity-step family in Stimulus recipes) with a clearly separated active/gap duration. A candidate teaching reference is 100 ms active and 100 ms neutral gap, ten cycles, with a quiet pre/post interval; choose amplitude only after checking safe, observable delivery, and keep noise, other inputs and speed fixed. Save the original generator file and review the actual edges; a preview is not a timing observation. Use compatible V3 TRS loopback only if measuring delivered current, and establish neutral Current-In before playback; the emulator route is virtual. A board-only timing experiment can observe the documented stimulus output using a qualified instructor's independent instrument. Follow Calibration for safe grounding, loading, contacts and voltage limits. Do not equate optical PWM carrier edges with envelope edges. If no independent timing or loss evidence is available, mark those checks not tested and limit the claims accordingly. No certified reference file is shipped by this module; the instructor must prepare one locally or use the labelled arithmetic case below for learning the audit.

**Activity roadmap (60 min; station commissioning and any advanced instrument setup excluded).**

| Time | Activity and evidence |
| --- | --- |
| 0–10 min | Draw separate model, recording, wall-clock and protocol time axes. From the declared model interval and selected speed calculate nominal model sample rate and requested wall-time progression; distinguish these from observed rates. Define acceptable coverage, edge-timing error and loss evidence for the intended downstream activity before viewing results. |
| 10–25 min | Record the periodic reference at a fixed supported speed with the reviewed protocol, retaining CSV, matching metadata, stimulus file, settings and deviations. Verify that the actual recorded stimulus and, if relevant, delivered drive can be identified. Repeat at a second supported speed if feasible; save separately and record any diagnostic counters and independent elapsed-time observation. Never change speed within a comparison recording. |
| 25–40 min | Open the file in Neuron Data Analysis and inspect the raw traces and the CSV contract. Check finite strictly increasing time, median positive sample interval, gaps, nonfinite signal windows and observed start/end coordinates. Compare row count with metadata when present, check source and clamp mode, and review each reference cycle using its actual recorded edges. Record incomplete cycles and distinguish schedule from observation. |
| 40–50 min | Compare model-period and wall-period observations with the predeclared predictions and tolerances. If available, use an independently timed oscilloscope or counter on the verified physical signal, and separately use a supported sequence/counter diagnostic for acquisition integrity. Record the reference resolution, matching procedure, limits and possible jitter. With no common clock, compare intervals rather than absolute times. A stopwatch observation is only a coarse throughput check, not a sub-millisecond timing reference. |
| 50–60 min | Complete the timing record and decide which downstream analyses are supported. Retain the raw data and exclusions; restore neutral input. If short pulses, spectra, phase or rate claims exceed demonstrated timing support, defer that claim or switch to an explicitly identified numerical dataset with its own timebase. |

**Measurement rules and arithmetic reference.** Consult the CSV contract for the installed acquisition path. In the audited CC/VC export, the nominal model interval is 0.1 ms, and the ordinary board stream lacks per-sample device timestamps; the exported nominal sample-index time can remain regular even when an upstream packet is lost. For the emulator, the time axis represents integration steps, not elapsed host time. A requested speed multiplier $s$ changes nominal progression relative to wall time, not necessarily measured throughput or the integration step. For a declared model interval $\Delta t$ in ms,

$$
f_{\mathrm{model}}=1000/\Delta t,\qquad T_{\mathrm{wall,nominal}}=T_{\mathrm{model}}/s.
$$

At 0.1 ms, the nominal model sample rate is 10 kHz; a 200 ms model period at x0.05 corresponds to 4 s nominal wall time (0.25 Hz in wall time). At x0.20 it corresponds to 1 s (1 Hz in wall time), if that setting is supported. These are arithmetic predictions, not timing measurements. A model-domain oscillation at 5 Hz is not automatically a 5 Hz electrical waveform at the connector.

Compute the differences of successive time coordinates and their median. The documented electrophysiology loader flags a gap when the difference exceeds 1.5 times the median interval. Inspect nonfinite values in required signal windows separately. For uniform uninterrupted point samples, $N$ rows span $(N-1)\Delta t$ between the first and last timestamp; an $N\Delta t$ duration uses a different, explicitly justified bin-coverage convention. For rate/count measurements use the actual supported half-open analysis interval, not an unexplained row-count conversion.

| Artificial timestamp example (ms; not an acquired recording) | Median difference (ms) | First-to-last span (ms) | Interpretation |
| --- | ---: | ---: | --- |
| 0.0, 0.1, 0.2, 0.3, 0.4 | 0.1 | 0.4 | Regular exported grid; no visible gap, not proof of no transport loss |
| 0.0, 0.1, 0.2, 0.5, 0.6 | 0.1 | 0.6 | 0.3 ms discontinuity flagged; exclude dependent windows that cross it |

An optional spreadsheet or Python audit can calculate these differences, compare observed successive edge periods with the reference period, report their median and range, and mark excluded cycles. A 0.3 ms interval is not by itself proof of exactly two lost physical packets. Do not repair an invalid source file by inventing timestamps, interpolating across a gap, sorting unordered time or replacing NaN with zero. Sampling limits and aliasing statements must refer to the correct stream and actual interval: nominal 10 kHz model sampling has a nominal Nyquist frequency of 5 kHz for a uniform model-sampled signal, not a measured physical bandwidth. Imaging frames have their own clock and extracellular sessions have their own acquisition and epoch metadata; apply those schema-specific checks separately, not the electrophysiology median-gap rule uncritically. Refer to the modality-specific sections of the CSV format reference.

**Timing gateway — evidence record.** Complete one record for each intended station/backend and configuration, and recheck when relevant acquisition versions, speed, route or settings change. Record PASS, FAIL, NOT TESTED, BLOCKED or N/A with justification as defined by the acceptance register. The criteria below are a proposed teaching method; no universal timing tolerance or loss-free certificate has been established. A gate can pass for a limited use while remaining unverified for another.

| Check | Evidence to retain | Decision / intended scope |
| --- | --- | --- |
| TB-01 — Provenance and declared timebase | File IDs/digests, source, versions, mode, requested speed, declared interval, settings and clock definition | Required for any quantitative interpretation |
| TB-02 — Export integrity and eligible coverage | Header/sidecar checks, count, median interval, gaps, finite windows, observed start/end; exclusions | Establishes stored-coordinate eligibility, not loss-free hardware acquisition |
| TB-03 — Protocol consistency | Saved definition, actual reviewed edges, delivered-drive evidence if required, matched cycle counts and errors | Supports within-recording timing only to the demonstrated resolution; not an independent time standard |
| TB-04 — Physical timing and acquisition integrity | Independent reference method and uncertainty, matched periods, observed wall cadence; separately available packet/sequence diagnostics and limitations | Required where claims depend on physical timing or demonstrably continuous board sampling; unavailable evidence remains unverified |
| TB-05 — Suitability for intended analysis | Predetermined numerical tolerance and duration, accepted windows, reference/error evidence and explicit permitted/excluded claims | Scope the local decision (e.g. slow plateau comparisons versus short-pulse latency); repeat with a shared validated timebase for cross-device delay/phase |

**Learner evidence and assessment.** Submit a timing record with actual file references, interval and period calculations, at least one annotated reference cycle, diagnostic observations and the five dispositions. State whether timing evidence supports the chosen downstream quantity and at what resolution. Ask why a regular exported board CSV may conceal packet loss; why comparing a generator's own schedule and model-index timestamps is not independent timing validation; and why recording on separate boards does not establish a common origin. A satisfactory response distinguishes numerical and physical clocks, identifies missing evidence without a fabricated pass, and can compute both timestamp span and nominal speed scaling correctly.

**Differentiation and limits.** With only a spreadsheet and the two artificial cases, learners can demonstrate the timebase audit but cannot validate a station. A local previously reviewed recording supports only its own documented acquisition. Advanced students may quantify independent reference errors and uncertainty using a verified diagnostic path; do not attach an arbitrary timing source to the board or use a second terminal while the GUI owns the port. No claim of calibrated hardware time, loss-free transport, cross-board synchrony or verified modality timing follows from a nominal interval alone.

**Inputs → outputs.** Reuse FND-04's variable dictionary; produce a scoped local timing/eligibility record (or an explicitly unvalidated practice record) and metadata entry for timing-dependent NPH, DAT, IMG and EXT modules.

**Sources / connections / priority.** Sources: \[T1 Ch.2; T2 Chs.9–10; M1; G3–G5, G9\]. Natural follow-ons: all timing-dependent NPH, DAT, IMG and EXT modules. Development priority: Core module and methodological gateway. Status: source-reviewed pilot specification and arithmetic examples; station and classroom validation pending.

## EPH-05 — Noise, filtering and signal-to-noise { #eph-05 }

| Item | Teaching specification |
| --- | --- |
| Concept | Noise can perturb model dynamics or be added to a measurement representation; processing can suppress fluctuations while altering the signal and its event timing. |
| Audience and prerequisites | Undergraduate; DAT-02; EPH-04 for quantitative filter design and timing. |
| Logistics | 60 min; 2–3 learners; one compatible V3/GUI or emulator station, spreadsheet or external analysis environment; locally prepared trace if acquisition is unavailable. Optional saved extracellular session for the filter extension. |
| Mode and relationship | Hybrid experiment; stages 3–7, 10–11; codes 2, 3 and 7; emulator/simulation alternative code 6 and recorded-data alternative code 5. |
| Primary resources | [Excitability and threshold, Part D](../../experiments/excitability-and-threshold.md), [Extracellular practicals, Parts D–E](../../experiments/extracellular-practicals.md), [Spike detection](../../data-analysis/spike-detection.md). |

**Learning outcomes.** By the end, learners can:

- Distinguish internal Gaussian model-current noise, a commanded noise stimulus, synthetic extracellular measurement noise and real electrical/transport artefacts.
- Estimate sample SD of isolated recorded CC drive at fixed bias and compare it with a nominal input-noise prediction, using eligible finite windows and labelled units.
- Define a descriptive amplitude-to-baseline-noise ratio (and its dB conversion where defined), keeping measurement modality, window and signal definition consistent.
- Compare raw and processed signals using a fixed filter and event rule; identify distortion, transient handling and causal delay without claiming that every removed component was noise.

**Instructor preparation.** Follow Part D of Excitability and threshold for the noise pathway. Verify compatible CC backend, Noise override enabled, actual setting, preset, fixed Patch bias, speed, no unrelated optical, synaptic or stimulus contributions, and cleared virtual drugs. A disabled override can restore physical knob noise. Pilot settings 0, 10 and 25 on the main cell (or a shorter 0/25 comparison); do not change the setting within a measured window. The reviewed main-cell host scale predicts SDs of 0, 1.167 and 2.917 a.u., respectively, not measured current distributions. The board and emulator use different random streams; ordinary Noise control does not set a replayable seed. For filtering use a verified finite uniform segment and a spreadsheet/external analysis tool, or a separately saved synthetic extracellular broadband session with the matched offline recipes in Parts D–E. Keep filter processing separate from the live CC noise manipulation. Use [recording formats](../../data-analysis/csv-format.md) and preserve the original source. Prepare an instructor-reviewed local fallback, or use the artificial arithmetic examples below for analysis practice only; no validated dataset or notebook is released here.

**Activity roadmap (60 min).**

| Time | Activity and evidence |
| --- | --- |
| 0–10 min | Classify examples by where variability enters the chain (model input, electrical representation, acquisition, processing). Predict changes in current SD and spike-detection reliability; declare the windows, signal and noise measures before analysis. |
| 10–25 min | Record at least 500 ms of eligible model time per isolated no-probe noise setting, allowing settling and keeping bias and other inputs fixed. Save separate recordings and retain settings and actual coverage. A quiet reference is useful but noise-driven spikes are legitimate observations, not an automatic exclusion. |
| 25–35 min | Calculate mean and sample SD of the total CC current (a.u.), valid count and coverage. Compare with nominal sigma only if other drive is demonstrably fixed/absent. Inspect Vm separately; its variability reflects neuronal dynamics and is not a direct measurement of input-current SD. If an optional near-threshold probe is used, keep a matched no-probe control and follow Part D's response definitions. |
| 35–50 min | Use a separate complete finite trace or the artificial example. Compare raw and a fixed causal three-sample mean, with declared startup policy and no bridging gaps. Use the same eligible support when comparing amplitude, noise or detections. In a saved extracellular alternative, match interval, channel, reference, filter settings and detection recipe; allow filter settling and inspect distortion and event agreement. Do not assume the standard CC GUI provides this external filtering operation. |
| 50–60 min | Submit noise table, labelled raw/processed trace, explicit ratio/units and processing note. Explain changes or nonmatching observations without retuning a filter or detector to manufacture agreement. Restore neutral command and noise setting; save derivatives separately. |

**Measurement and worked assessment.** On $n\geq2$ finite samples in an eligible stationary observation window, compute sample SD $s=\sqrt{\sum_i(x_i-\bar x)^2/(n-1)}$. If no valid window exists or fewer than two samples remain, SD is undefined. Use separate complete windows for each condition and document any exclusions rather than concatenating discontinuous intervals. The nominal main-neuron Gaussian model-current SD in the reviewed implementation is $\sigma_I=(L/100)(35/3)$ a.u. for host Noise level $L$. A finite observed SD need not equal the nominal scale exactly; a finite mean need not be zero. Noise-induced changes of Vm or firing rate do not establish an electrical noise floor or a universal monotonic response.

| Noise level / source | Nominal sigma (a.u.) | Eligible window and count | Observed current mean / SD (a.u.) | Vm / spike observations | Deviations |
| --- | ---: | --- | --- | --- | --- |
| 0 | 0 | | | | |
| 10 | 1.167 | | | | |
| 25 | 2.917 | | | | |

For an amplitude-to-noise illustration, choose the absolute baseline-relative signal amplitude $A$ (e.g. peak response above a predeclared baseline) and baseline SD $s_b$ of the **same recorded quantity and units**. Define $R=A/s_b$ and $R_{\mathrm{dB}}=20\log_{10}R$ when both are strictly positive. Label it amplitude/SD; it is not necessarily a power SNR or an estimate of the signal's true noise-free amplitude. If $s_b=0$, report the zero observed SD and the ratio as undefined under this rule; zero signal with positive noise gives ratio zero and no finite dB value. Do not compare a Vm peak with current noise SD, or change the amplitude measure between conditions. A matched reference/residual RMS ratio is a different definition and must be named separately. For an invented amplitude of 4 mV and baseline SD of 2 mV, the ratio is 2 (approximately 6.02 dB); neither value is a Spikeling measurement.

A minimal causal filter exercise uses $y_i=(x_i+x_{i-1}+x_{i-2})/3$ only where all three consecutive samples are valid and no gap intervenes. Mark the first two outputs of each continuous segment undefined; do not pad them with fictitious observations. An artificial input of 0, 0, 6, 0, 0 (same arbitrary signal units, consecutive uniform samples) produces undefined, undefined, 2, 2, 2. The peak is attenuated and spread in time; depending on a detection threshold, the processed event can shift or disappear. This demonstration is not a recommended spike-detection filter. For verified uniform sampling the three-point symmetric-coefficient causal mean has group delay of one sample in its passbands away from response zeros/sign changes; this does not guarantee one-sample delay of each detected event. More general filters may have frequency-dependent phase; even offline zero-phase processing can distort waveform shapes and has boundary requirements. Do not subtract a universal delay or filter across unknown recording gaps.

**Learner evidence and assessment.** Submit the raw current/noise table, labelled traces and a filter specification (source, units, sampling/clock, coefficients or recipe, valid interval, boundary rule and event definition), plus a before/after comparison. Calculate the invented ratio and filter example, then explain why improved apparent SNR does not guarantee preserved spikes. Distinguish a valid zero-event window from an invalid window, and explain why internal Gaussian drive changes the neuron itself, whereas offline filtering acts on a recorded representation. If a simulated extracellular reference event exists, report agreement with that reference and its definition; if not, report detector agreement without claiming biological ground truth.

**Differentiation and limits.** Use the artificial examples for a short no-hardware activity, or extend to a matched real export and full Part D no-probe/probe analysis. For a full extracellular filter exercise follow the specific acquisition/filter constraints in Parts D–E and retain geometry, reference, broadband source and processing recipe. Gaussian model input is not a calibrated measurement noise spectrum. Stimulus binary noise, probabilistic synaptic release and extracellular noise represent different mechanisms. No universal detection threshold, noise spectrum, filter or SNR acceptance value is supplied by this module.

**Inputs → outputs.** Reuse DAT-02's QC approach and EPH-04's scoped timing record; produce a noise/SNR table, filter-justification note and comparable traces for SEN-05, DAT-03 and EXT-03.

**Sources / connections / priority.** Sources: \[T1 Ch.2; T2 Chs.9–10; M1; G3–G5, G9\]. Natural follow-ons: SEN-05, DAT-03, EXT-03. Development priority: Core module. Status: source-reviewed pilot specification and arithmetic examples; actual noise, processing and classroom pilots pending.

## EPH-06 — Calibration, dynamic range and artefacts { #eph-06 }

| Item | Teaching specification |
| --- | --- |
| Concept | Each measurement chain has an operating range, offset, gain, quantisation, limits and uncertainty. Model coordinates, converter codes and physical connector voltages are separate. |
| Audience and prerequisites | Advanced undergraduate; FND-04, EPH-04. EPH-03 helpful for connector work; EPH-02 for the passive-VC plateau option. |
| Logistics | 60 min; 2–3 learners; one compatible V3.2 board/GUI and USB, calculator or spreadsheet. Physical calibration requires a suitable high-impedance calibrated instrument and verified breakout operated by a qualified instructor. Model-only/printed reference alternative is not physical calibration. |
| Mode and relationship | Methodology experiment; stages 3–7, 10–11; codes 1, 2, 3 and 7; emulator alternative code 6 and reviewed recorded-data alternative code 5. |
| Primary resources | [Hardware calibration](../../hardware/calibration.md), [Controls and I/O](../../user-guide/controls-and-io.md), [Pinout and connectors](../../reference/pinout-and-connectors.md), [VC-1](../../experiments/patch-clamp-style-labs.md). |

**Learning outcomes.** By the end, learners can:

- Trace a nominal model-to-code-to-electrical-voltage conversion and identify the assumptions, units and resolution of each stage.
- Compare stable observed model Vm with source-defined predicted code and (only when measured) actual output volts, retaining uncertainty and repeatability.
- Distinguish model limits, physical output saturation, input deadband, display scaling and incomplete acquisition using a controlled change and the appropriate source evidence.
- Produce a scoped usable-range and artefact QC record, distinguishing an ideal transfer calculation from a measured calibration and from biological dynamic range.

**Instructor preparation.** Follow the revision-specific Calibration, assembly and electrical references. Verify compatible board, stable operation, firmware/GUI, actual mode and ownership. If performing the optional physical measurement, use a commissioned V3.2 board on a non-conductive surface and check instrument calibration, probe attenuation, high-impedance loading, contact assignment, direction, voltage limits and common reference before connecting; never defeat protective earth or use arbitrary voltages, biological electrodes, output-to-output connections or unsupported termination. Use reachable stable Vm plateaus within an already piloted passive VC configuration, or an explicitly verified diagnostic harness under instructor supervision. Do not assume requested command equals actual Vm, or force unapproved commands to reach the nominal encoding endpoints. Record warm-up, reference and instrument uncertainty. For a GUI-only class, use recorded model plateaus and the arithmetic reference; a prepared physical measurement table must be clearly labelled with its provenance if supplied. No calibrated instrument, tolerance certificate or released dataset is implied by the module.

**Activity roadmap (60 min).**

| Time | Activity and evidence |
| --- | --- |
| 0–10 min | Draw the chain model Vm → output representation → DAC code → physical voltage → instrument/display. Predict the difference between code resolution, nominal transfer, measured accuracy and range. Specify the quantities and acceptance tolerances needed for the planned use. |
| 10–25 min | Establish isolated mode, confirm effective settings and obtain several reproducible reachable plateaus (for example the VC-1 holding/step levels after prior acceptance). Record actual late Vm and the corresponding command log, mode and coverage. Use the source-defined mapping only when applicable to the installed output path. Optional instructor measurements record settled output voltage at each plateau, instrument range/uncertainty and repeated readings. If physical measurements are unavailable, leave that column unmeasured. |
| 25–40 min | Calculate nominal expected code and ideal voltage, compare with measured output if available, and plot residuals against the predicted or model coordinate. Repeat one interior plateau to examine repeatability and drift. Do not fit and claim validated accuracy using the same two points without an independent check. Distinguish ADC/DAC resolution from effective bits, offset and gain error. |
| 40–50 min | Inspect possible artefacts using non-destructive comparisons: change the display range and check original recorded values; examine steady neutral versus active stimulus representations with the documented mapping; identify simulated reset markers, incomplete records, drift, deadband or clipping only with supporting evidence. Do not deliberately overdrive a connector or infer hardware saturation from a plot limit. |
| 50–60 min | Report the verified range, repeatability, residuals or unmeasured fields, scope and limitations. Save raw files, configuration, instrument readings and derivatives separately. Return VC to holding and restore neutral CC before disconnecting as applicable. |

**Numerical reference and measurement rule.** For the audited V3 axonal output, the model output representation $V_{\mathrm{out}}$ is mapped as

$$
D=\operatorname{round}\!\left(4095\,\operatorname{clip}\!\left(\frac{V_{\mathrm{out}}+110}{210},0,1\right)\right).
$$

At an illustrative ideal unity-gain DAC reference of 3.3 V, $V_{\mathrm{ideal}}=3.3D/4096$ V and one ideal electrical code step is about 0.806 mV. A model voltage encoding step is approximately $210/4095=0.05128$ model mV per code over the nominal span; this is neither measured voltage precision nor the resolution of an actual biological experiment. The spike renderer can substitute a +30 mV marker; restrict the plateau transfer comparison to verified steady nonspiking output. V2.5 uses different converters/mappings and must not inherit these V3 arithmetic values.

| Output representation (model mV) | Expected code | Ideal voltage (V, 3.3 V ref.) | Measured physical voltage (V) | Uncertainty / repeated range | Residual (V) |
| ---: | ---: | ---: | ---: | --- | ---: |
| −110 | 0 | 0.000 | Not required | | |
| −70 | 780 | 0.628 | | | |
| −30 | 1560 | 1.257 | | | |
| 0 | 2145 | 1.728 | | | |
| +100 | 4095 | 3.299 | Not required | | |

The listed values are calculations from Calibration, not prescribed commands or a measured usable range; replace the demonstration rows with actual reachable stable plateaus in the measurement record. If electrical reference, gain and output load are not characterised, state the ideal-reference assumption. For a measured point calculate residual $e=V_{\mathrm{meas}}-V_{\mathrm{ideal}}$ using the unrounded calculation. Summarise repeatability using repeated measurements at the same condition (sample SD if at least two valid readings) and distinguish repeatability from uncertainty due to reference, instrument, loading and mapping. An optional gain/offset fit uses several well-separated verified points and an independent check point; keep its fit range, residuals and uncertainty. Do not extend the calibration beyond the evidence or label a code-to-voltage slope as a biological membrane property. In the invented example of measured 0.630 V at model output −70 mV, the ideal prediction is about 0.6284 V and the residual about +1.6 mV; its significance cannot be judged without the combined uncertainty. This is not a measurement from a board.

**Artefact decision table and assessment.** Use more than appearance alone to classify an anomaly.

| Candidate issue | Diagnostic evidence / boundary |
| --- | --- |
| Model limit or spike marker | Compare model-state/renderer convention, mode and recorded trace; not automatically analogue clipping. |
| Electrical saturation or offset | Compare physical measured volts and predicted code at verified plateaus; instrument range and load must be checked. |
| Input dead zone or neutral arming | Check actual delivered drive, ownership and the documented Current-In conversion; zero stimulus percentage does not mean zero connector voltage. |
| Display clipping or autoscale | Change view without changing acquisition; compare saved numerical data. A cropped display alone is not loss of signal. |
| Missing data or timing gap | Inspect source-specific timebase and diagnostic evidence from EPH-04; do not treat absent samples as zero. |
| Optical baseline drift | Compare documented ambient/reference conditions and geometry; startup baseline is not necessarily darkness or radiometric calibration. |

Students submit a provenance-labelled chain diagram, predicted-versus-observed table, residual/usable-range plot if appropriate, artefact QC table and one stated uncertainty limitation. Ask why an ideal 12-bit code step does not establish 12-bit accuracy; why actual Vm rather than a requested VC command belongs on the transfer axis; and what evidence differentiates a clipped GUI plot from physical output saturation. A successful response names the missing measurement when it cannot decide and limits claims to the tested range/configuration. It must not infer that a nominal code endpoint was physically achieved.

**Differentiation and limits.** Model-only and printed-reference variants teach the encoding and QC decisions but do not validate physical electrical performance. Advanced groups can follow the full Calibration procedures for stimulus transfer, Current-In arming, optical baseline and repeatability, each with independent provenance and verified safe connections. Extend uncertainty analysis in MET-04; this module does not define certified tolerances or a universal input range, and it characterises the platform rather than biological membrane dynamic range.

**Inputs → outputs.** Reuse the FND-04 variable dictionary, EPH-03 representation map where available, and EPH-04 timing record; produce a QC checklist, usable-range chart and uncertainty note for MET-04, DAT-02 and EPI-01.

**Sources / connections / priority.** Sources: \[T1 Ch.2; T2 Chs.9–10; M1; G3–G5, G9\]. Natural follow-ons: MET-04, DAT-02, EPI-01. Development priority: High-priority extension. Status: source-reviewed pilot specification and nominal conversion arithmetic; electrical calibration and classroom acceptance pending.

## Electrophysiology family — pilot acceptance

The six module specifications are ready for local source-informed pilots, not an instructor-validated course. Apply the [experimental acceptance register](../experimental-acceptance.md) and [development status](../development-status.md) independently to each resource/backend.

| Check | Required evidence | Status before pilot |
| --- | --- | --- |
| EPH-P01 | Signed CC response and units, isolation, provenance and eligible baseline/active/recovery windows | NOT TESTED |
| EPH-P02 | Passive VC command/actual Vm/current and circuit configuration verified; active VC separately evaluated if taught | NOT TESTED |
| EPH-P03 | Signal representations and connector map correct for the revision; independent physical observations only if measured | NOT TESTED |
| EPH-P04 | Scoped TB-01–TB-05 timing record, with explicit support and exclusions for intended analysis | NOT TESTED |
| EPH-P05 | Noise and filtering pathways distinguished, comparable valid windows, raw/derivative provenance, ratio and event definitions | NOT TESTED |
| EPH-P06 | Encoding, reachable range, residual and artefact evidence; physical calibration only when independently measured | NOT TESTED |
| EPH-P07 | Instructor review of duration, logistics, fallback and learner evidence for each selected module | NOT TESTED |

A numerical exercise may satisfy a learner outcome without satisfying a hardware or classroom pilot. A local timing record is not a release certificate for other boards, computers or modalities. Preserve evidence and unresolved checks rather than assigning a blanket pass.
