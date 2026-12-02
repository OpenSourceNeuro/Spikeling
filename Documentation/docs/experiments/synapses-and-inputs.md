# **Synapses and inputs**

This experiment introduces synaptic integration using Spikeling. You will connect a presynaptic unit to a postsynaptic unit (or emulate the same setup in software) and observe how spikes from one neuron produce input currents and Vm changes in another neuron.

In the baseline deterministic current-based teaching model:

- presynaptic **spikes** arrive as discrete events
- each spike generates an **exponentially decaying synaptic current**
- synapse gain can be **positive** (depolarising drive) or **negative** (hyperpolarising drive)

The optional plasticity, stochastic release and receptor-mediated pathways require different assumptions. A signed gain does not by itself establish neurotransmitter identity or receptor reversal potential. Parts A–I are source-reviewed pilot procedures; empirical hardware and emulator acceptance remains outstanding.

Background reading: [Concepts → Synapses and networks](../user-guide/concepts.md#synapses-and-networks-two-synaptic-inputs).

---

## **Learning goals**

By the end of this experiment, students should be able to:

- explain how presynaptic spikes create postsynaptic input currents
- distinguish **excitatory** vs **inhibitory** synapses by sign and effect on Vm
- demonstrate temporal summation (integration) of repeated synaptic events
- predict how synapse gain and decay shape postsynaptic spiking
- build simple network motifs (feedforward excitation, inhibition, E/I balance)
- distinguish static summation from history-dependent short-term plasticity and compare paired-pulse, train and recovery responses

---

## **What you need**

### Hardware route
- **Two Spikeling units** (Unit A presynaptic, Unit B postsynaptic)
- A **TRS cable** to connect:
  - **Axon output (Unit A) → Synapse input (Unit B)**
- Spikeling GUI for monitoring and recording

### Emulator route
- One computer running the GUI
- Emulator mode with **Auxiliary Neuron 1** (and optionally Auxiliary Neuron 2)

Recommended signals to display on the postsynaptic unit:
- **Vm**
- **Synapse 1 input current** / **Synapse 2 input current** (if available)
- **Total input current (Itot)** (optional but very helpful)

---

## **Part A — Wiring (hardware)**

Use two compatible V3 units with their revision-appropriate firmware. The corresponding emulator route requires no physical cable. Do not assume compatibility of mixed hardware generations or of external signal sources without checking [Controls and I/O](../user-guide/controls-and-io.md).

1. Stop recordings, disconnect USB power from both units and connect Unit A's **Axon Output** to Unit B's **Synapse 1** using a compatible 3.5 mm stereo TRS cable. Do not connect outputs together or use TS/TRRS adapters.
2. Power the units; use the GUI to monitor and record Unit B. If monitoring A separately, use its own compatible connection; do not assume one GUI session acquires both units simultaneously or that the two timebases are synchronised.
3. Select CC and Tonic Spiking on both units. Minimise or disable all unrelated input pathways. Centre physical gain and Patch controls before enabling GUI overrides; verify effective settings after preset selection or reconnection.
4. Display main Vm, Synapse 1 Vm, Synapse 1 Input and total current on the receiver. A visible analogue presynaptic Vm alone does not demonstrate digital event reception.

| TRS contact | Axon output to synapse input |
| --- | --- |
| Tip | Digital spike indication; receiver captures rising edges |
| Ring | Analogue encoding of presynaptic model Vm; monitoring only |
| Sleeve | Signal ground/reference |

!!! important "Event and voltage evidence are different"
    The V3 firmware may capture multiple rising edges within one receiver model tick and add their contributions at that tick. It does not resolve sub-tick inter-event intervals. Two independent boards need not advance their model clocks synchronously. An analogue Vm crossing is only an event proxy when actual digital event times are unavailable; do not report cable propagation delay, native event counts or true release failures from analogue voltage alone.

---

## **Part B — Create a presynaptic spike train**

### Question and configuration

Does a received presynaptic event generate a signed, decaying model-current response? Does reversing the gain reverse the sign of that response at otherwise comparable input?

This 45–60 minute pilot supports [SYN-01](../teaching-hub/modules/synapses.md#syn-01) and [SYN-02](../teaching-hub/modules/synapses.md#syn-02). It assumes the baseline current-based CC model, not conductance-based synaptic transmission. Complete the [first experiment](../quickstart/first-experiment.md) and [current-clamp practical](patch-clamp-style-labs.md) first.

| Setting | Proposed starting configuration |
| --- | --- |
| Sender and receiver | Tonic Spiking; CC |
| Sender Patch | +5 a.u. to begin; adjust until a stable, preferably sparse train is observed |
| Receiver Patch | 0 a.u. or a documented silent bias; identical across signed-gain trials |
| Synapse 1 GUI gain | 0, +4, +8, -4, -8 (integer GUI settings, not physical current units) |
| Synapse 1 decay | 0.995; enable explicit override for matched trials |
| Synapse 2 | No external events; gain zero |
| Noise, direct external stimulus, optical drive | Zero/minimised on both cells |
| STP / Probabilistic Release | Off on both receiving channels |
| Pharmacology | Clear all drugs; disable optional receptor/conductance paths if enabled |
| Acquisition | Fixed speed; three comparable recordings per gain, at least 500 ms of eligible model time per recording after settling; extend for sparse events |

These are proposed pilot settings, not validated classroom constants. Check both the source's firing and the receiving input before collecting formal trials. If needed, lower the presynaptic drive until events are separated, or use a shorter presynaptic activation followed by a quiet interval. Keep the presynaptic command, preset and event spacing comparable across gain conditions. Record deviations. A continuously spiking sender with a very short interval may be suitable for summation but not for measuring an isolated event.

### Establish the zero-gain control

1. Establish a quiet receiver baseline with the sender silent. Ensure receiving gain is explicitly zero, not simply disabled (a disabled hardware gain override returns ownership to the physical knob).
2. Establish repetitive sender spikes while gain remains zero. Observe incoming presynaptic Vm and the receiving current. Keep the sender running without changing its drive between signed-gain conditions, or reinitialise with the same documented protocol for each run.
3. Verify that the zero-gain receiver current is near zero after existing tails decay. If it is not, investigate control ownership and unrelated input pathways. Do not clear the data or reinterpret it as a synaptic effect.
4. Save the reference recording with its metadata. Record preset, speed, effective gain and decay, sender drive, STP/release/drug state and the available event provenance. When changing conditions, allow previous synaptic and intrinsic states to settle before starting the next measured window. Preserve original recordings separately.

### Baseline synaptic model

At each receiver model tick the deterministic legacy current is updated by

$$
I_k=D(I_{k-1}+g n_k),\qquad g=0.25G,
$$

where $G$ is the signed integer GUI gain, $g$ is the corresponding effective event increment in model-current units, $n_k$ is the number of captured events on that tick, and $D$ is the retention factor. The desktop emulator uses a rising-edge event from the corresponding auxiliary neuron; the firmware can consume a batch of digital rising edges. Both apply decay after adding events. The gain changes future increments, not already accumulated legacy current. Physical knob scaling is a separate control path.

For one event from zero current, the first updated sample is $Dg$. After $j$ additional event-free ticks it is $gD^{j+1}$. With fixed model step $\Delta t$ and $0<D<1$, the equivalent exponential time constant is

$$
\tau=-\frac{\Delta t}{\ln D}.
$$

At $\Delta t=0.1$ ms and $D=0.995$, this gives about 19.95 ms. Waiting at least five such time constants (approximately 100 ms of model time) without events reduces a tail to less than 1% of its initial magnitude; verify baseline recovery rather than assume this is sufficient for all neuronal states. For a continuous train, settling means a reproducible periodic response, not a return to zero before every spike. For isolated-event analysis, prefer intervals of at least five time constants and inspect the residual tail. If that is not achievable, label the responses as overlapping and use the summation practical instead.

| GUI gain $G$ | Effective increment $g$ (a.u.) | Predicted first updated sample (a.u.) |
| ---: | ---: | ---: |
| 0 | 0 | 0 |
| +4 | +1 | +0.995 |
| +8 | +2 | +1.990 |
| -4 | -1 | -0.995 |
| -8 | -2 | -1.990 |

These are calculated discrete-model predictions, not acquired measurements. They assume an isolated single accepted event, zero previous current, no plasticity, no pharmacological/release pathway and no acquisition loss. A missed event tick, output rounding or an overlapping tail changes the observed value. The sign of the current in CC represents the signed drive to the reduced model, not the outward-positive ionic-current convention used in VC.

---

## **Part C — Excitatory synapse (positive gain)**

1. Keep the receiver below threshold and preserve the sender's reference train.
2. Enable Synapse 1 Gain and set +4. After settling, record receiver current and Vm. Repeat at +8, reducing the magnitude if necessary to retain a subthreshold comparison.
3. Verify positive event-related synaptic current and compare with the zero-gain condition. Record whether Vm depolarises and whether the receiver spikes. A spike is not required for evidence of coupling.
4. Return the gain to zero and allow previous current to decay. For an optional recruitment trial, move the receiver to a documented bias just below its operational threshold, re-establish a matched zero-gain reference, and increase positive gain until spiking appears or the tested range is exhausted. This is a separate protocol, not a continuation of the subthreshold comparison.

---

## **Part D — Inhibitory synapse (negative gain)**

1. Repeat the matched subthreshold protocol with -4 and -8, without changing the sender or receiver bias. Do not measure the mixed-sign transient immediately after changing gain; allow old tails and Vm to recover.
2. Compare negative event-related input and Vm deflection with the positive-gain and zero-gain reference conditions.
3. For a separate suppression experiment, use a small positive receiver Patch command that gives reproducible sustained firing with gain zero. Save that reference. Keep this bias fixed and repeat with negative gain, then restore zero gain and obtain a recovery reference.
4. Compare count-based firing rate over equal eligible model-time windows. Inhibition may reduce firing, delay it or alter its pattern; zero firing is not required and rebound activity can occur after release. Do not assume a one-to-one mapping between presynaptic events and suppressed spikes.

### Measurement and quality control for Parts A–D

Load each receiver recording in Neuron Data Analysis. Inspect `Synapse 1 Vm (mV)`, `Synapse 1 Input (a.u.)` and `Spikeling Vm (mV)` alongside the timebase, total current and acquisition metadata. Use the actual column units in the file; these proposed conditions are CC. The emulator may supply `Presynaptic events 1`; use validated metadata and the recorded event convention rather than counting every high sample. For board data without receiver event flags, use observed presynaptic Vm crossings as explicitly labelled proxies, with a fixed inspected threshold and no claims of exact event time. See [CSV format](../data-analysis/csv-format.md) and [Spike detection](../data-analysis/spike-detection.md). The trigger marks a stimulus protocol, not presynaptic events.

For isolated events, select a complete finite, gap-free local baseline (e.g. 10 ms preceding the accepted event) and an active response window (e.g. 20 ms following it) that does not contain another event or an unresolved preceding tail. Inspect the event alignment; a proxy may precede or follow the actual current update. Report the window and event provenance. Measure signed peak change from the local baseline, using the maximum for positive gain and the minimum for negative gain. A valid zero-gain trial should have a near-zero change. Use signed Vm deflection in the same manner for non-spiking responses, not spike amplitude as an EPSP/IPSP estimate. These calculations may be performed on the exported samples; do not assume the GUI automatically constructs event-aligned synaptic sweeps from arbitrary spontaneous presynaptic events. The [alignment and averaging reference](../data-analysis/alignment-and-averaging.md) describes supported alignment modes and their limits.

For the suppression experiment, use the same fixed duration of observed model time, count main-neuron spike crossings with the same reviewed detector threshold and calculate $1000N/T$ Hz for duration $T$ in ms. A valid silent window has rate zero; an interrupted or otherwise invalid window has no rate. If the reference rate is positive, optionally calculate the fractional suppression $1-f_{\mathrm{negative}}/f_{\mathrm{zero}}$. A negative value denotes increased firing rather than suppression. Presynaptic rates and spacing must remain comparable; save the event/ISI observations and exclusions. Do not infer a synaptic release probability from postsynaptic spikes.

| Gain / bias condition | Eligible recording or event count | Presynaptic rate (Hz; flag or proxy) | Signed peak input change (a.u.) | Signed subthreshold Vm change (mV) | Main firing rate (Hz) | Deviations |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| 0, silent bias | | | | | | |
| +4, silent bias | | | | | | |
| +8, silent bias | | | | | | |
| -4, silent bias | | | | | | |
| -8, silent bias | | | | | | |
| 0, spiking bias | | | | | | |
| Negative gain, spiking bias | | | | | | |
| 0, recovery reference | | | | | | |

Record each individual measurement before summarising by condition (mean and sample SD when at least two eligible observations are available). Repeated events within one continuous train are not independent biological replicates. Do not discard valid silence or select only visibly large responses. If events cannot be resolved, report descriptive current and voltage traces without assigning precise event amplitudes or latencies.

### Proposed pilot acceptance (SYN-EI)

| Check | Expected observation / evidence |
| --- | --- |
| EI-01 | Verified compatible wiring or virtual connection; receiving voltage and current channels identified; source activity demonstrable |
| EI-02 | Zero gain and settled current consistent with zero while presynaptic activity continues |
| EI-03 | Positive and negative gain produce the corresponding signs of receiving current, with otherwise matched settings |
| EI-04 | When isolated single accepted events are observable, compare first updated samples with the calculated $Dg$ values within a predeclared acquisition/rounding tolerance; otherwise record not assessable |
| EI-05 | Subthreshold Vm responses are compared at the same bias; spiking trials are labelled separately |
| EI-06 | Separate suppression experiment retains zero-gain and recovery references; rate and any contrary effect reported |
| EI-07 | Recording pairs/metadata preserved; event provenance, model time, exclusions and control ownership recorded |

Pilot on each intended hardware/GUI version. These checks are not a claim that any experiment has already passed. For unexpected but valid behaviour, review state and inputs rather than adjusting several controls at once. Stop the recording, restore neutral settings and disconnect safely at the end. Use [Troubleshooting](../quickstart/troubleshooting.md) for missing data or failed coupling.

**Source basis:** [V3 event processing](https://github.com/OpenSourceNeuro/Spikeling/blob/72d9e07e4717ccd79084392f06b6968ccee2a1bc/Firmware/Spikeling_V3/Core_functions.h), [gain/decay command scaling](https://github.com/OpenSourceNeuro/Spikeling/blob/72d9e07e4717ccd79084392f06b6968ccee2a1bc/Firmware/Spikeling_V3/Serial_functions.h), [desktop event model](https://github.com/OpenSourceNeuro/Spikeling/blob/72d9e07e4717ccd79084392f06b6968ccee2a1bc/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/features/emulator/models.py) and [desktop input scaling](https://github.com/OpenSourceNeuro/Spikeling/blob/72d9e07e4717ccd79084392f06b6968ccee2a1bc/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/features/emulator/scope.py). Parts E and F use the same deterministic recurrence as a static reference for later plasticity experiments.

---

## **Part E — Synaptic summation and time constants (decay)**

### Question and design

Can successive responses grow even when the increment supplied by each event is unchanged? This 45–60 minute pilot supports [SYN-03 — Temporal summation](../teaching-hub/modules/synapses.md#syn-03) and prepares the static control for [SYN-06](../teaching-hub/modules/synapses.md#syn-06). Complete Parts A–D first. In this experiment use only the deterministic current-based pathway; STP Off, probabilistic release Off, all drugs cleared and optional receptor pathways disabled. The gain is constant across all trials.

| Setting | Proposed starting configuration |
| --- | --- |
| Both neurons | Tonic Spiking, CC; receiver fixed silent bias before synaptic input |
| Receiving Synapse 1 | GUI gain +4 (effective +1 a.u.), explicit decay override |
| Retention factors | 0.980, 0.990, 0.995 |
| Sender drive | Adjust to observed rates near 10, 20 and 50 Hz on receiver timebase |
| Other pathways | Zero; Synapse 2 gain zero; noise zero on both cells |
| Repeats | Three recordings per setting; at least 1,000 ms of eligible steady-train model time, plus settling |

Use a common fixed supported speed for connected hardware, and keep it fixed within each run. Independent board clocks and captured TTL batches mean the sender's nominal model rate is not proof of the receiving event spacing. In the emulator enable Auxiliary Neuron 1 and use its Patch command to tune the rate; do not change the receiving gain to tune sender frequency. These settings are proposals, not validated classroom constants. Adjust the target rates if necessary; report observed rates and intervals instead of labelling unmatched trains as equal.

1. Establish the zero-gain and quiet-sender controls in Part B. Choose a fixed receiver bias and restore gain +4.
2. At decay 0.995, establish the lowest accessible stable presynaptic rate. Let the current settle and record a complete train with at least ten resolved events; extend the acquisition if needed. Record the observed rate, interval distribution and receiving current.
3. Repeat at higher sender drives, keeping receiving gain and decay fixed. Avoid changing the receiving preset between conditions. If the receiver spikes, retain the current observations and label Vm as suprathreshold rather than comparing spike amplitude as a PSP.
4. Return to the low-rate condition and verify the reference. Repeat the series at 0.990 and 0.980, explicitly verifying the new decay coefficient and matching presynaptic intervals where possible. If rates differ, use the actual intervals in the model prediction rather than forcing a frequency label.
5. For each new condition wait at least five time constants after changing inputs, and inspect settling. For a regularly firing sender, the settled state is a periodic current, not zero current. Include a separate quiet-sender segment after the train if estimating decay from an isolated tail. Save separate recordings and metadata.

### Numerical reference for a static synapse

Use the Part B recurrence with one event at each regular interval of $N$ receiver ticks. For $0<D<1$, signed increment $g$ and zero preceding current, the first updated peak is $P_1=Dg$. Subsequent event-tick values obey

$$
P_j = D^N P_{j-1}+Dg,\qquad
P_j=Dg\frac{1-D^{Nj}}{1-D^N},\qquad
P_{\infty}=\frac{Dg}{1-D^N}.
$$

The formula assumes one captured event per event tick; it is not applicable without modification to batched or irregular events. For positive gain the value immediately before the next event is $P_jD^{N-1}$, whereas the contribution of the old tail on the next event tick is $P_jD^N$. These are different sample times. At a fixed model interval $\Delta t=0.1$ ms, $N=1000/(f\Delta t)$ for exact regular frequencies $f$ in Hz aligned to integer ticks. The equivalent decay constant is $-\Delta t/\ln D$; a higher retention factor means slower decay.

| Retention | Equivalent tau (ms) | 10 Hz steady peak (a.u.) | 20 Hz steady peak (a.u.) | 50 Hz steady peak (a.u.) |
| ---: | ---: | ---: | ---: | ---: |
| 0.980 | 4.950 | 0.980 | 0.980 | 0.998 |
| 0.990 | 9.950 | 0.990 | 0.997 | 1.143 |
| 0.995 | 19.950 | 1.002 | 1.083 | 1.572 |

Calculated predictions for $g=1$ a.u., fixed 0.1 ms receiver tick, no losses, single events and exact periodic spacing. These are not measurements. For example, at 50 Hz and $D=0.995$, the previous sample before an event is approximately 0.580 a.u. in the periodic state, even though no event increment has changed. An isolated response would begin at 0.995 a.u.

For resolved consecutive samples, the recurrence gives the event innovation

$$
J_k=I_k-DI_{k-1}=Dg n_k.
$$

This removes the predicted retained tail. A simple peak-minus-previous-sample difference does not remove exactly the same quantity: $I_k-I_{k-1}=J_k+(D-1)I_{k-1}$. In the static model, $J_k/(Dn_k)$ estimates $g$ when $D>0$, the event count is known and positive, and consecutive samples genuinely represent adjacent receiver steps. Do not divide by zero, treat missing samples as zero, or infer event counts from the same current innovation used to validate the model. Board CSV nominal time does not establish complete telemetry. Use independently observed event flags/counts where available; otherwise label Vm crossings as proxies and the estimate as not assessable if event alignment or multiplicity is uncertain. This is an offline calculation, not an automatic GUI STP metric.

### Measure and report

Inspect the recorded timebase, `Synapse 1 Vm (mV)` and `Synapse 1 Input (a.u.)`. Follow [Spike detection](../data-analysis/spike-detection.md) for voltage crossing proxies and metadata-aware event flags. Measure ISIs within one eligible contiguous segment; never bridge gaps or condition changes. For each resolved event, measure the current at its accepted event tick and at the preceding sample. If a distinct peak cannot be assigned, report the steady mean or trace descriptively. For isolated event-free tails, fit $\ln|I_k|$ against model time only where current is finite, nonzero, above the rounding/noise floor and attributable to the zero-offset legacy synapse. The fitted slope is $-1/\tau$; compare it with the configured coefficient rather than claim biological kinetics. Exclude onset and sign changes and report the fitted interval. With continuously spiking input, report steady-train peaks separately from the isolated-tail fit.

| Decay | Observed event rate / median ISI | Eligible events | First isolated peak (a.u.) | Mean steady peak (a.u.) | Predicted peak or recurrence residual | Vm regime / deviations |
| --- | --- | ---: | ---: | ---: | --- | --- |
| | | | | | | |

Repeat the row for each condition. Retain the individual trial summaries and mean and sample SD across eligible repeats (SD undefined for fewer than two). Plot steady peaks versus observed event frequency at each retention, and compare with recurrence predictions. For irregular trains predict each resolved sample using its actual event count, starting from the measured initial current; do not substitute the mean ISI into the periodic peak formula as an exact prediction. Save the original CSV and metadata, any event-proxy choices and the analysis windows. A sustained increase in current with rate or retention is evidence of passive overlap, not by itself facilitation or plasticity. Vm summation need not be linear because the receiving neuron has nonlinear intrinsic dynamics.

---

## **Part F — Two synapses: coincidence and competition**

### Spatial summation and coincidence (SYN-04 / SYN-05)

This pilot uses two independent presynaptic sources and the same receiving Tonic Spiking model in CC. The full hardware topology needs three compatible boards: A Axon Output to B Synapse 1, C Axon Output to B Synapse 2. Stop acquisition and power down before patching compatible TRS cables as in Part A. In the emulator, enable both auxiliary-to-main connections. Do not join outputs or assume synchronized hardware timebases; independent sources can be compared on the receiver's timebase when their timing is observable. A two-board alternative demonstrates one channel at a time but cannot establish independent coincidence timing. Network topology extensions belong in [Network with two units](network-two-units.md).

Set both receiving decays explicitly to 0.995 (the default of Synapse 2 is different), STP Off, release Off, drugs cleared, noise and all other drives controlled. Tune the receiver bias and moderate gain so either input alone produces a clear subthreshold response. Start with GUI gain +4 on each pathway, adjust in pilot if necessary, and keep the chosen gains fixed across matched conditions except for the specified zero/sign controls. Preserve sender activity while changing receiving gain; let old tails decay before starting analysis. With one source enabled but zero gain, its presynaptic trace should remain observable.

| Condition | Synapse 1 gain | Synapse 2 gain | Purpose |
| --- | ---: | ---: | --- |
| Reference | 0 | 0 | Baseline current and Vm |
| A only | +4 | 0 | Single-channel response |
| C only | 0 | +4 | Single-channel response |
| Both excitatory | +4 | +4 | Additive input; nonlinear Vm response |
| Opposed signs | +4 | -4 | Cancellation or timing-dependent net drive |
| Recovery | 0 | 0 | Restore baseline after tails decay |

Collect at least three eligible recordings per condition with comparable event histories. Use sparse events or brief presynaptic activation separated by sufficient recovery; identify isolated single events on each input before attempting pairing. To study timing, use shared stimulus routing to the auxiliary cells if suitable, tune their commands or select naturally occurring event pairs from repeated independent trains. The shared waveform is not an independent arbitrary delay generator; measure actual event offsets rather than assume that requested stimulation times are presynaptic spike times. For hardware, avoid claiming precise sub-tick simultaneity from two analogue Vm traces. If events cannot be timed reliably, restrict the conclusion to descriptive E/I integration.

Define signed offset $\delta=t_2-t_1$ on the receiver timebase and predeclare bins, for example $|\delta|\le 2$ ms, $2<|\delta|\le 10$ ms, $10<|\delta|\le 30$ ms and $30<|\delta|\le 100$ ms. Preserve signed offsets in the event table and compare positive and negative offsets separately when channel identity matters. Include only unambiguous one-event-per-channel pairs with quiet pre-pair baseline and complete response, no competing events within the baseline/response interval, and no overlapping pair assignments. Use validated native event evidence or explicitly labelled proxies; if the timing resolution is inadequate merge bins or mark the condition not assessable. A 2 ms bin is a proposed analysis convention, not a measured synaptic coincidence window. Aim for at least ten eligible pairs per bin if estimating a response fraction; report actual counts and incomplete bins rather than silently dropping them.

### Calculated two-input reference

For equal retention $D$, two isolated single events from zero current, and $N=|\delta|/\Delta t$ integer ticks between arrivals, the sum on the second event tick is

$$
I_{\mathrm{syn,total}} = D(g_{\mathrm{later}}+D^N g_{\mathrm{earlier}}).
$$

For simultaneous accepted events $N=0$; equal and opposite effective increments cancel exactly in this ideal baseline model when their retentions match. At different times, cancellation is incomplete. With $g_1=g_2=1$ a.u., $D=0.995$, $\Delta t=0.1$ ms:

| Absolute event offset (ms) | Current sum on second event tick (a.u.) |
| ---: | ---: |
| 0 | 1.990 |
| 5 | 1.769 |
| 10 | 1.598 |
| 20 | 1.360 |
| 50 | 1.076 |
| 100 | 1.002 |

These are analytical current sums, not predictions of Vm or spike probability. For delayed opposite signs use the actual order in the formula. Identical gain magnitudes alone do not guarantee cancellation: decay, event histories, timing and other currents also matter. Sum the recorded two synaptic channels sample by sample; total model input may include Patch bias and other pathways. Compare the signed current sum, not a sum of separately timed maxima. For Vm responses use a common finite gap-free baseline and a predeclared response window (e.g. 20 ms after the later event, with baseline before the earlier event). Inspect the full interval including both events. Record the peak signed subthreshold deflection and the main-neuron spike occurrence from the earlier event through the end of the response window; optionally separate spikes before and after the second event. Keep analysis windows equal within compared offset bins or report their differing exposure explicitly. Do not call a spike before the later event evidence of coincidence detection. When estimating post-second-event response fraction, use only a fixed post-second-event window and separately flag trials that already spiked before the second event. Silent valid trials count as nonresponses; invalid trials do not.

| Condition / offset bin | Event provenance | Eligible pairs | Net current on later event tick (a.u.) | Subthreshold Vm change (mV) | Post-second-event response fraction | Pre-second spikes / deviations |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| | | | | | | |

### Proposed pilot acceptance (SYN-SUM)

| Check | Expected evidence |
| --- | --- |
| SUM-01 | Single-path zero-gain control and comparable presynaptic trains with all optional plasticity/release/drug pathways off |
| SUM-02 | Measured retention/decay is consistent with the configured value where isolated finite tails can be resolved |
| SUM-03 | For known regular single-event trains, compare the steady peak with the predicted periodic value using a predeclared tolerance; otherwise use observed event history or mark not assessable |
| SUM-04 | Resolved static event innovations agree with the signed increment within measurement precision; no false plasticity inference from overlapping peaks |
| SUM-05 | Each input alone and both-input conditions recorded, with explicit matched retention and signed gains |
| SUM-06 | Measured relative timing and eligibility support the reported net current and spike-response metrics; no claimed exact coincidence from analogue proxy alone |
| SUM-07 | Valid silent trials, missing observations, nonassessable cases, settings, source recordings and deviations retained |

These are proposed practical acceptance criteria. The tables above are analytical references, not passed hardware or emulator experiments. Restore the neutral inputs and stop recordings after the practical. Use [Step measurements](../data-analysis/step-measurements.md) and [Comparative experimental analysis](../data-analysis/comparative-analysis.md) for applicable reviewed stimulus/step comparisons; spontaneous presynaptic-event pairing and innovation calculation require separate analysis of exported samples unless a supported workflow explicitly supplies those events.

---

## Part G — Short-term plasticity: paired pulses, trains and recovery { #part-g-short-term-plasticity }

### Question and model

Can the increment generated by a presynaptic event depend on previous events, even when gain and current retention are fixed? This 60-minute pilot supports [SYN-06 — Static synapses versus short-term plasticity](../teaching-hub/modules/synapses.md#syn-06). Complete Parts B–E first. Use the deterministic current-based CC pathway: keep Probabilistic Release Off, clear all drugs and disable optional receptor/conductance paths. Keep the two synapses' settings independent. Compare the same receiver channel throughout.

The implemented event-driven model is inspired by Tsodyks–Markram utilisation/resource dynamics, but is normalised to preserve the original first-event gain. The factory parameters agree in [V3 STP_functions.h](https://github.com/OpenSourceNeuro/Spikeling/blob/72d9e07e4717ccd79084392f06b6968ccee2a1bc/Firmware/Spikeling_V3/STP_functions.h) and the [desktop STP controls](https://github.com/OpenSourceNeuro/Spikeling/blob/72d9e07e4717ccd79084392f06b6968ccee2a1bc/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/features/neuron_interface/short_term_plasticity.py).

| Mode | Resting utilisation $U$ | Facilitation $\tau_F$ (ms) | Resource recovery $\tau_R$ (ms) |
| --- | ---: | ---: | ---: |
| Off | 1.00 | Inactive | Inactive |
| Facilitation | 0.15 | 500 | Inactive |
| Depression | 0.40 | Inactive | 800 |
| Combined | 0.25 | 500 | 600 |

For elapsed receiver model time $s$ between events, recover utilisation and resources before evaluating the next response:

$$
u^- = U+(u_{\mathrm{prev}}^+-U)e^{-s/\tau_F},\qquad
x^- = 1-(1-x_{\mathrm{prev}}^+)e^{-s/\tau_R}.
$$

When facilitation is inactive, set $u^-=U$; when depletion is inactive, set $x^-=1$. The first event after reset uses $u^-=U$ and $x^-=1$. The signed increment is $gM_j$ where $M_j=(u^-/U)x^-$. After evaluating the multiplier, update $x^+=x^-(1-u^-)$ if depletion is active and $u^+=u^-+U(1-u^-)$ if facilitation is active. The Off mode has multiplier one. These updates are per captured event, not per postsynaptic spike; batched hardware events share the same model tick and do not have a resolved sub-tick interval. With release enabled in later experiments STP still advances on presynaptic events, including failed stochastic release. The multiplier is not itself a probability or a biological vesicle count.

The current recurrence becomes $I_k=D(I_{k-1}+g\sum_{j\in k}M_j)$. For one independently resolved event on tick $k$, the innovation from Part E satisfies $J_k=DgM_j$. This gives a model-based estimate of efficacy only when the legacy current pathway, known fixed $D,g$, nonzero gain, adjacent valid samples and a single accepted event are established. With batched or ambiguously timed events it cannot resolve individual multipliers.

### Configuration and controls

| Setting | Proposed starting configuration |
| --- | --- |
| Sender and receiver | Tonic Spiking; CC; receiver fixed silent bias |
| Receiving Synapse 1 | GUI gain +4 (effective +1 a.u.); explicit decay 0.995 |
| Other synapse, noise and unrelated inputs | Zero; unrelated routes disabled |
| Optional pathways | Release Off; all drugs cleared; receptor/conductance paths disabled |
| STP | Off, Facilitation, Depression, Combined; factory parameters above |
| Pair intervals | 20, 50, 100, 200, 500, 1000, 2000 ms onset-to-onset |
| Train | Five captured events, nominal 50 ms onset-to-onset |
| Recovery probe | 200, 500, 1000, 2000, 4000 ms after final train event |
| Repeats | At least five eligible trials per tested condition; distribute conditions among groups if needed |

All durations are receiver model time. These are pilot targets, not guaranteed outputs of a stimulus command. Use the Synapse 1 mode selector and **Advanced STP Settings** to verify factory values (Restore Defaults, then OK if necessary). The advanced controls allow resting utilisation 0.001–1 and active time constants 1–60000 ms. Do not mix altered parameters with the factory prediction. Mode changes and **Reset STP State** reset utilisation and resources, not the existing current tail or the release RNG. The device command is silent; successful local serial write is not evidence that a specific sample used the new settings. Confirm response and control state. Stop the sender before resetting, allow its residual events and receiver current to settle, reset active STP state once, then start the next trial. Do not reset between pulses or before a recovery probe. Verify that no unnoticed events intervene. Alternatively use a sufficiently long quiet interval (e.g. at least five times the largest active time constant; verify recovery). A reset erases the state being studied; it is not a measurement of natural recovery.

### Paired pulses and train acquisition

1. Establish the static control using Part B, with one quiet sender and one receiving synapse. Tune brief activation of the presynaptic model to obtain individual spikes, not merely two stimulus commands. In the emulator route a custom intensity stimulus to Auxiliary Neuron 1 only when suitable; keep main current/light routes off. On hardware use the compatible sender stimulation arrangement in [Controls and I/O](../user-guide/controls-and-io.md) while retaining the axon-to-synapse connection. Independent hardware clocks and waveform conditioning can alter received timing. Do not connect outputs together. Manual drive changes may demonstrate trains, but do not guarantee a precise pair or pulse interval.
2. Save an Off-mode reference recording. Attempt pairs at several intervals and inspect the actual presynaptic event history. Retain exactly two unambiguous received events per pair with no intervening events, full pre/post windows and documented recovered/reset state. If only a stimulus or presynaptic Vm proxy is available, label it as such; if accepted-event timing cannot be supported, limit the result to descriptive peak changes. Bin by measured onset-to-onset interval, not requested stimulus gap. Keep separate recordings or nonoverlapping condition intervals for each mode and timing.
3. Repeat with Facilitation, Depression and Combined, preserving gain, decay, receiver bias, sender configuration and event history. Reset only between independent trials, not within a train. For recovery measurements obtain a matched five-event train followed by one probe at the selected interval after its last event, with no other events. A naturally occurring train can be used if count and timing are observed and comparable. If a probe cannot be isolated, mark it not assessable rather than infer the time constant from an uncontrolled train.
4. Return to Off and verify the static response. Save original CSVs, sidecars and stimulus files, document reset times/history, mode and parameters, actual event intervals, exclusions and settings. Do not pool unmatched train lengths or intervals. Aim for five eligible repeats and report actual counts, including failed acquisition attempts.

### Numerical reference: pairs, trains and probes

With fully recovered initial state, the predicted second/first **increment** ratio for interval $s$ is $(1+(1-U)e^{-s/\tau_F})(1-Ue^{-s/\tau_R})$, omitting the inactive factor(s). These ratios are not raw current peak ratios. For example, even Off at 20 ms with $D=0.995$ and 0.1 ms steps gives an uncorrected second/first event-tick peak ratio $1+D^{200}\approx1.367$, while the increment ratio remains 1.

| Interval (ms) | Off | Facilitation | Depression | Combined |
| ---: | ---: | ---: | ---: | ---: |
| 20 | 1.000 | 1.817 | 0.610 | 1.305 |
| 50 | 1.000 | 1.769 | 0.624 | 1.293 |
| 100 | 1.000 | 1.696 | 0.647 | 1.272 |
| 200 | 1.000 | 1.570 | 0.688 | 1.234 |
| 500 | 1.000 | 1.313 | 0.786 | 1.137 |
| 1000 | 1.000 | 1.115 | 0.885 | 1.049 |
| 2000 | 1.000 | 1.016 | 0.967 | 1.005 |

| Pulse number (50 ms interval) | Off | Facilitation | Depression | Combined |
| ---: | ---: | ---: | ---: | ---: |
| 1 | 1.000 | 1.000 | 1.000 | 1.000 |
| 2 | 1.000 | 1.769 | 0.624 | 1.293 |
| 3 | 1.000 | 2.361 | 0.412 | 1.051 |
| 4 | 1.000 | 2.816 | 0.293 | 0.711 |
| 5 | 1.000 | 3.165 | 0.226 | 0.488 |

| Probe gap after pulse 5 (ms) | Off | Facilitation | Depression | Combined |
| ---: | ---: | ---: | ---: | ---: |
| 200 | 1.000 | 2.804 | 0.327 | 0.766 |
| 500 | 1.000 | 1.990 | 0.537 | 1.027 |
| 1000 | 1.000 | 1.364 | 0.752 | 1.045 |
| 2000 | 1.000 | 1.049 | 0.929 | 1.002 |
| 4000 | 1.000 | 1.001 | 0.994 | 0.999 |

These independent double-precision recurrence calculations use exact specified event intervals and initial state, not the production solver or experimental recordings. Combined STP can facilitate early, depress later and transiently overshoot unity during recovery. The outcome depends on utilisation, interval and resource history; do not infer a single recovery time constant from the combined curve.

### GUI and offline analysis

Use [Comparative experimental analysis](../data-analysis/comparative-analysis.md#paired-pulse-responses) in Data Analysis. Select **STP paired pulse** or **STP train**, Off reference and one comparison mode, the same receiving synaptic current channel (a.u.), and the same available input evidence in each condition. Prefer recorded presynaptic flags when present and inspect their validity. A stimulus-pulse proxy is not a received spike; never assume one-to-one mapping. Where the required event evidence is absent, use a separately reviewed event table or restrict claims. Configure matching interval tolerance in model ms; select the maximum within-pair/train gap to separate groups, and for trains configure a longer maximum recovery gap if using a probe. Review candidate count, excluded/unmatched groups, exact event history and window coverage. For the proposed 50 ms train, a pilot within-train gap of 75 ms and recovery gap of 4100 ms can separate the intended five-event group from the probe, provided adjacent groups are sufficiently separated. Choose a separate appropriate grouping for each pair interval. Do not manufacture events by treating a continuously firing train as pairs.

For an initial 20 ms pair, try 2 ms response and 5 ms pre-event baseline windows if the observed sampling supports them. These are pilot windows: ensure no overlap with other events, sufficient valid samples and actual response coverage. For each pulse the GUI measures a signed largest absolute change from its local pre-pulse mean; PPR is the second divided by the first, with a positive denominator-magnitude floor. Establish the floor from current resolution and the zero-gain baseline. A residual decaying tail can bias even local-baseline peaks. GUI ratios, uncorrected event-tick peak ratios and innovation ratios are different quantities. Keep them separately labelled. Export trial and summary CSVs, not just plots. A response below threshold remains a valid small response; a missing window is undefined. Report counts and sample SD of defined per-trial ratios, not the ratio of group means.

For independently verified single-event ticks, use the Part E innovation and calculate $M_j=J_k/(Dg)$; normalise each eligible pair or train to its own valid first increment when reporting relative efficacy. Reject denominator values below the declared floor, uncertain event assignment, gaps or changed settings. Do not estimate native events from the current used to validate the model. Compare observed relative increment versus measured interval, pulse number and probe gap with the relevant recurrence. For irregular but fully observed event trains compute predictions using each actual interval, not the average spacing. Record observed and predicted values separately; use the GUI peak method when innovation assumptions are not met, and do not claim exact recovered STP parameters from those peaks.

| Mode / measured intervals | Eligible trials / attempts | Event evidence | GUI PPR or pulse amplitude | Relative innovation (if assessable) | Predicted ratio | Deviations / exclusions |
| --- | --- | --- | --- | --- | --- | --- |
| | | | | | | |

### Proposed pilot acceptance (SYN-STP)

| ID | Expected evidence |
| --- | --- |
| STP-01 | Off reference at fixed gain/decay, comparable presynaptic history, unrelated pathways off; accumulated peaks not mislabelled as facilitation |
| STP-02 | Active-mode first event after quiet reset agrees with static increment within predeclared acquisition tolerance; no assumption that reset clears the tail |
| STP-03 | Matched pairs at multiple measured intervals; facilitation and depression compared against the respective factory predictions, or timing not assessable |
| STP-04 | Matched five-event trains distinguish combined early facilitation from later depletion; exclude extra or ambiguous events |
| STP-05 | Recovery probes at multiple gaps without intervening reset/events; compare with predictions for actual train history |
| STP-06 | GUI peak ratios and offline innovation estimates labelled separately; invalid and small-denominator observations handled explicitly |
| STP-07 | Mode, parameters, gain, retention, reset/history, event provenance, recordings, exclusions and repeat counts retained; Off restored after practical |

Hardware and emulator pilots remain pending. A numerical reference is not experimental acceptance. For biological interpretation, the state variables are teaching-model quantities; this practical does not identify a real synapse's vesicle depletion, calcium kinetics or molecular mechanisms.

---

## Part H — Probabilistic release and synaptic failures { #part-h-probabilistic-release }

### Question and model

Does reducing release probability necessarily reduce the mean synaptic response? Compare deterministic release with the normalised stochastic release implemented in Spikeling. Complete Parts B, E and G before introducing release. Use current-based CC with all drugs cleared and APV/NMDA and CaV2.2 effects inactive. Enabling Probabilistic Release activates the optional effective-current pathway even with no drugs selected; the parallel legacy tail is not the measured effective synaptic response. See the [firmware release implementation](https://github.com/OpenSourceNeuro/Spikeling/blob/72d9e07e4717ccd79084392f06b6968ccee2a1bc/Firmware/Spikeling_V3/Pharmacology_functions.h) and [desktop implementation](https://github.com/OpenSourceNeuro/Spikeling/blob/72d9e07e4717ccd79084392f06b6968ccee2a1bc/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/features/emulator/models.py). The standard recorder reports synaptic current, not a per-event release-site count. Verify the input channel, clamp mode and current units before analysis.

For $N$ numerical release sites and baseline per-site probability $p_0$, the ideal independent-site model without drug effects is

$$
K\sim\operatorname{Binomial}(N,p_0),\qquad R=\frac{K}{Np_0}.
$$

Here $K$ is the number of successes on one incoming event and $R$ is a normalised amplitude multiplier, not a probability. The GUI permits $N=1$–128, $p_0=0.01$–1.00 (initial enabled value 0.35), and a shared unsigned 32-bit seed (default 20261028). Off is deterministic, not $p_0=0$; the normalisation would be undefined at zero. With STP Off and fixed effective gain $g$, the event adds $gR$ before retention $D$. With STP active the increment is $gM_jR_j$, where $M_j$ is the history-dependent multiplier from Part G. STP does not change $p_0$ or $N$, and its state advances even when $K=0$. Do not interpret a failed stochastic event as a missing presynaptic event.

The theoretical statistics for the ideal independent-site model are

$$
P(K=0)=(1-p_0)^N,\quad E[R]=1,\quad \operatorname{Var}(R)=\frac{1-p_0}{Np_0}.
$$

For positive gain and fixed STP multiplier, the coefficient of variation is $\mathrm{CV}=\sqrt{(1-p_0)/(Np_0)}$. The conditional mean multiplier given successful release is $E[R\mid K>0]=1/[1-(1-p_0)^N]$. Lowering $p_0$ at fixed $N$ increases failures and variability but preserves the expected increment, including failures. It does not imply a weaker mean current per event in this model; the successful responses can be larger. A finite sample need not equal the theoretical mean. These are ideal binomial predictions, not a biological quantal fit or exact guarantees about a finite pseudorandom sequence.

### Configuration and acquisition

| Setting | Proposed starting configuration |
| --- | --- |
| Sender and receiver | Tonic Spiking; CC; receiver fixed silent bias |
| Synapse 1 | GUI gain +4 (effective +1 a.u.); retention 0.995 |
| Other synapse, noise, unrelated inputs | Explicitly zero; routes disabled |
| STP | Off initially |
| Pharmacology | Clear all drugs before enabling release; no APV or GVIA |
| Reference | Release Off, then enabled with $p_0=1$, $N=4$ |
| Probability panel | $N=4$, $p_0=0.20,0.35,0.80$ |
| Site-count panel | $p_0=0.35$, $N=1,4,16$ |
| Seed | 20261028 for first run; second distinct recorded seed for an additional run |
| Sample target | At least 100 eligible events per condition; optional 500 or more for rare failures |

1. Establish one quiet sender and one active receiving synapse as in Part B. Obtain isolated presynaptic events with identical settings, or a sparse train with measured event intervals. Aim for at least 100 ms between received events for simple isolated peak analysis (about five retention time constants at $D=0.995$); check residual current and baseline support. A continuous sparse train is acceptable if independently resolved event timing and valid adjacent current samples support innovation analysis. Do not select events based on whether the receiving response is visible: this would systematically remove failures. Stop acquisition before changing conditions; stop the sender and let existing events/tails settle.
2. Record an Off reference and a release-enabled $p_0=1$ reference with the same gain, retention and event pattern. In the receiving Synapse 1 panel enable **Probabilistic Release**, use **Advanced Release Settings** for sites and seed, and set the probability fraction. Verify the active pathway. Release-only GUI operation selects the current-based model; do not activate APV (which selects the conductance/NMDA path) or GVIA (which changes release efficacy). A local serial write is not a firmware ACK. Allow settings to settle before starting each acquisition. Changes in optional pathway or receptor state can clear or transfer tails; never interpret those transitions as release events.
3. Vary probability at fixed site count, then site count at fixed probability, using separate labelled recordings and the same sender history. Keep gain positive for this first practical. Collect all eligible events, including valid zero responses, and report attempts and exclusions. Retain the original recording and sidecar, event provenance, effective gain and retention, probability, sites, seed and all interventions. Do not assume events captured on the hardware are individually resolved by the analogue presynaptic Vm channel; multiple edges can be batched in one receiver tick. Prefer the emulator's recorded presynaptic flags for individual-event analysis. Hardware-only proxies require validation independent of the receiving current; without it, failure statistics are not assessable.
4. Return to the deterministic reference and check that the receiving response is restored. Repeat a selected condition with a different seed. Distribute conditions among student groups if time is limited. Do not silently pool repeated identical random sequences as independent observations.

### Numerical reference and analysis

| Sites $N$ | $p_0$ | Failure probability | CV (all events) | Mean multiplier among successes |
| ---: | ---: | ---: | ---: | ---: |
| 4 | 1.00 | 0.0000 | 0.000 | 1.000 |
| 4 | 0.20 | 0.4096 | 1.000 | 1.694 |
| 4 | 0.35 | 0.1785 | 0.681 | 1.217 |
| 4 | 0.80 | 0.0016 | 0.250 | 1.002 |
| 1 | 0.35 | 0.6500 | 1.363 | 2.857 |
| 16 | 0.35 | 0.0010 | 0.341 | 1.001 |

For $N=4,p_0=0.35$, the multiplier levels are $0,0.7143,1.4286,2.1429,2.8571$. For a single resolved event starting at zero current with $D=0.995,g=1$, multiply each level by 0.995 to predict the first updated current sample. Finite resolution, residual currents and variable event timing can obscure these levels. Rare failures may not be observed in a small dataset (for example 100 trials at $N=4,p_0=0.80$ have expected failure count only 0.16). Report the denominator; zero observed failures is not proof of perfect release.

For isolated, independently established event ticks, use the Part E innovation $J_k=I_k-DI_{k-1}$. With fixed positive $g$, drug-free current-based release and STP Off, estimate $\hat R=J_k/(Dg)$. Require two consecutive valid samples and an unambiguous single event. Use a predeclared current-resolution/no-response threshold based on the zero-gain baseline and known smallest nonzero quantal increment $Dg/(Np_0)$. If noise, quantisation or uncertainty prevents separation, label the response indeterminate, not a confirmed failure. Only infer integer $K$ from this estimator if the levels are distinguishable within a predeclared tolerance. Do not round uncertain estimates to force an integer histogram. Compare mean (including valid zeros), sample SD, CV (SD/absolute mean, undefined if mean is zero or fewer than two observations), empirical zero-response fraction and histogram against the model; report the number of indeterminate/invalid observations separately. A conditional mean of detected successes excludes failures and answers a different question. Optional binomial confidence intervals require a defensible independent-trial assumption; a fixed PRNG stream and repeated identical runs are not independent replicates.

Use [Comparative experimental analysis](../data-analysis/comparative-analysis.md#train-responses-and-recovery-probes) for matched groups of presynaptic events using **STP train** (at least three events per group). Choose the receiving synaptic current (a.u.), not postsynaptic Vm, and inspect local baseline and response windows. Record the positive detection threshold and report the three separate metrics: all defined signed amplitudes, detected-response probability, and successful-response amplitude. Grouping and matching require compatible train lengths and measured intervals; separate unmatched trains. For isolated events that do not form eligible trains, use the reviewed offline event table and innovation method above instead. GUI peak detection reports signal-level successes, not native release counts. A subthreshold but nonzero event may be classified as undetected; a missing window is undefined. The GUI does not automatically subtract the previous exponential tail or fit a binomial model. Postsynaptic spike probability is a separate outcome dependent on intrinsic excitability, input overlap and other states.

| Condition / seed | Attempted / eligible / indeterminate events | Event provenance | Mean increment | SD / CV | Observed zero-response fraction | Theoretical failure fraction | Successful-response mean |
| --- | --- | --- | --- | --- | --- | --- | --- |
| | | | | | | | |

### Reproducibility and interaction with STP

Both backends maintain separate xorshift32 release streams for the two synapses, seeded from one shared base seed. A seed change restarts both sequences. Each probabilistic event consumes one random word per site, including probability one; deterministic release does not consume site draws. Gaussian input noise uses a separate generator. Matching a seed alone does not establish a matched event history, site count, STP state or full backend equivalence. In the board GUI, seed commands are cached; saving an unchanged seed is not a guaranteed restart. In the emulator the seed revision changes when the value changes. For a reproducibility check, stop incoming events, change the seed to a distinct value and back, verify the state, or start a fresh emulator session with identical settings and controlled noise-free history. Keep the sender quiet until recording starts; check that no unrecorded events consume draws. Reinitialise STP separately if active; neither Reset STP State nor a quiet period rewinds release draws. Compare ordered, independently resolved responses rather than expecting identical waveforms across backends; the source implementations can differ in numeric threshold rounding and upstream events. Retain both runs even if they differ and document the cause if known.

For an optional extension, use the Part G five-event train (50 ms onset spacing), first with STP Off then Depression at $N=4,p_0=0.35$, and collect repeated comparable trains from reset/recovered state. The independent-site prediction at pulse $j$ is mean multiplier $M_j$, with failure probability unchanged when $M_j$ remains positive. STP scales event amplitude, even if a stochastic failure occurs. Estimate all-event mean relative increments and successful-response amplitude by pulse position; a small late response can cross below the detection threshold despite nonzero release. Compare to the deterministic Depression reference and retain the actual measured event history. This does not identify a real vesicle pool or establish biological independence of release sites.

### Proposed pilot acceptance (SYN-REL)

| ID | Expected evidence |
| --- | --- |
| REL-01 | Off and enabled $p_0=1$ reference compared at matched gain, decay and received-event timing |
| REL-02 | Probability panel compares mean including failures, variability and zero-response fraction with theoretical values; finite-sample deviations reported |
| REL-03 | Site-count panel shows the predicted direction of failure/variability changes, or an explicitly recorded inconclusive result |
| REL-04 | Event timing established independently; valid failures distinguished from missing/ambiguous samples and subthreshold detections |
| REL-05 | Seed replay attempted with controlled draw history, then a different seed; no duplicated sequences counted as independent trials |
| REL-06 | Optional STP extension uses matched event history and reports efficacy separately from signal detection probability |
| REL-07 | Settings, event provenance, denominator, exclusions, current units, analysis threshold, raw recordings and derived results saved; deterministic control restored |

Hardware and emulator pilots remain pending. The binomial model and proposed numerical references are not experimental acceptance. Release probability, a signal-level detection fraction and postsynaptic spike probability are not interchangeable.

---

## Part I — Receptor-mediated transmission and virtual pharmacology { #part-i-synaptic-pharmacology }

### Question and model boundaries

How does a signed current-based synapse differ from a voltage-dependent conductance? How can postsynaptic receptor blockade be distinguished from reduced presynaptic release? Complete Parts B, E and H first. Review [voltage-clamp practicals](patch-clamp-style-labs.md), [Neuron Interface](../user-guide/neuron-interface.md) and [Comparative experimental analysis](../data-analysis/comparative-analysis.md). The following values and activation rules are from the [V3 firmware](https://github.com/OpenSourceNeuro/Spikeling/blob/72d9e07e4717ccd79084392f06b6968ccee2a1bc/Firmware/Spikeling_V3/Pharmacology_functions.h) and [desktop numerical model](https://github.com/OpenSourceNeuro/Spikeling/blob/72d9e07e4717ccd79084392f06b6968ccee2a1bc/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/features/emulator/models.py), not measurements of biological preparations. All drugs are virtual numerical interventions, not instructions for laboratory dosing.

The baseline current-based model adds signed event gain to a retained tail. In the optional current-based pharmacology pathway, AMPA and GABA-A identity is selected automatically by effective gain sign; NBQX and Gabazine scale the respective released current without changing its retention. In conductance mode, the fast receptor current instead follows

$$
I_r=(1-B_r)G_r(E_r-V_m),
$$

with inward-positive sign, nonnegative conductance state $G_r$, reversal potential $E_r$ and fractional blockade $B_r$. The conductance is retained by the same per-step factor $D$ as the fast current tail. The default AMPA and NMDA reversals are 0 mV; GABA-A is -80 mV. With default reference voltage -70 mV, an event of effective gain $g>0$ adds $g/70$ to AMPA conductance, whereas $g<0$ adds $g/(-10)$ to GABA-A conductance. These are legacy model-current units per mV; the default conversion in VC is 0.01 nA per model-current unit. Positive and negative gains identify opposing receptor classes, not fixed signs at every voltage. Inhibitory influence can also involve increased conductance (shunting); this practical does not independently identify chloride concentration or biological inhibition.

!!! important "Keep pathway selection matched"
    In the audited GUI, activating APV (even at 0 µM) selects conductance mode and enables NMDA on the excitatory pathway. Disabling APV switches back to current-based transmission. Activating GVIA enables the firmware presynaptic calcium pathway; in the emulator the corresponding block enters the release calculation. Enabling any drug or probabilistic release activates the optional pharmacology path, which also changes the intrinsic CC implementation. Compare concentrations within the same active pathway, not simply all toggles Off versus one drug On. In particular use APV **enabled at 0 µM** as the conductance/NMDA reference and washout. Enable a drug, set its concentration to zero and verify the actual setting before collecting a baseline. Clear all drugs only after completing matched recordings. A pathway transition may clear or transfer tails; it is not an event or a measured drug response. A successful local serial write is not a firmware ACK.

### I.1 — Current-based receptor blockade (CC)

| Setting | Proposed starting configuration |
| --- | --- |
| Sender / receiver | Tonic Spiking; CC; receiver silent fixed bias |
| Synapse 1 | GUI gain +4 for NBQX, -4 for Gabazine; retention 0.995 |
| Unrelated routes | Explicit zero gain/noise/current on unused pathways |
| STP / release | Off; deterministic release |
| NBQX series | Enabled; 0, 0.30, 3.00, 0 µM |
| Gabazine series | Enabled; 0, 0.90, 9.00, 0 µM |
| Other drugs | Off, especially APV and GVIA |
| Acquisition | Prefer isolated events at least 100 ms apart; at least 10 eligible events per condition, three comparable recordings where practical |

Use the single-input wiring or emulator connection in Parts A–B. Establish event timing independently of receiving current, hold gain and decay fixed within each series, and acquire a drug-enabled zero-concentration reference before the intervention. Stop acquisition before changing settings; keep the sender silent during transitions and allow tails to settle. Use matched input history, current units and actual presynaptic intervals. Separate the positive and negative gain series. Do not select events based on visibility of the receiving response. Measure signed isolated peak changes or, where consecutive samples and single-event timing permit, $J_k=I_k-DI_{k-1}$. A zero response at nonzero gain can reflect blockade, release failure, event absence or measurement limitations; the reference and recovery controls matter.

All implemented drug blocks follow Hill exponent one:

$$
B(C)=\frac{C}{C+IC_{50}}.
$$

| Virtual drug | Model target | Model IC50 | Concentration at 10 × IC50 | Remaining target availability |
| --- | --- | ---: | ---: | ---: |
| NBQX | AMPA | 0.30 µM | 3.00 µM | 1/11 |
| Gabazine | GABA-A | 0.90 µM | 9.00 µM | 1/11 |
| APV | NMDA | 3.7 µM | 37 µM | 1/11 |
| ω-GVIA | CaV2.2 contribution to release | 10 nM | 100 nM | 1/11 for the targeted contribution only |

At IC50 the relevant availability is 0.5. At ten times IC50 it is about 0.091, not zero. In isolated current-based events with $D=0.995$, effective gain magnitude 1 and full recovery, the predicted signed first sample is ±0.995, ±0.4975 or ±0.09045 a.u. at zero, IC50 or ten times IC50 respectively. These predictions are for receptor-matched NBQX/Gabazine current only; APV and GVIA are not equivalent scalings of the entire synaptic response. Report the ratio of signed mean increments to the nonzero same-pathway reference, with a predeclared denominator floor. Do not infer receptor identity from a change in postsynaptic firing alone.

### I.2 — Driving force and NMDA contribution (VC extension)

Use a sparse deterministic sender in CC and a receiver in passive VC, with all unrelated inputs zero and STP/release Off. Keep the receiver's holding setting fixed during each recording; compare separate recordings at -90, -80, -70, -40 and 0 mV, subject to safe stable model operation and adequate command tracking. Use Synapse 1 gain +4, then -4 in separate panels. Record actual Vm, command voltage when available, incoming Vm/events, receiving Synapse 1 Input and main clamp current. See the [voltage-clamp practical](patch-clamp-style-labs.md) for access resistance and measurement limitations. Use model-time windows and actual Vm, not wall time or nominal holding voltage as proof of clamp quality.

1. Select APV enabled at 37 µM for the initial conductance/driving-force panel; this strongly attenuates NMDA but does not abolish it. For GABA-A there is no NMDA branch. For the excitatory panel, interpret the early fast response cautiously because residual NMDA can contribute. Record a current-based comparison separately if desired, but label it as a different model, not an isolated receptor-block contrast.
2. For the NMDA panel keep APV active at 0, 3.7, 37, then 0 µM, using the same positive gain and comparable event history at -70 and -40 mV (optionally other stable holdings). Allow at least 500 ms between isolated events if feasible (five NMDA decay constants); verify absence of preceding responses or analyse only clean intervals. A stable low-rate continuous sender may not achieve such separation; use controlled short activation followed by silence and validate the event count, or label the isolated-response protocol not assessable. Collect at least 10 comparable eligible events per condition. For each holding report actual Vm and signed early (0–5 ms) and delayed (10–50 ms) current means relative to a stable pre-event baseline, with complete valid windows and no intervening events. These windows are descriptive, not isolated AMPA/NMDA currents. APV changes only the NMDA availability within this fixed model; matched subtraction can illustrate its contribution but is not a direct channel-current measurement under imperfect clamp.
3. For a fixed-voltage idealised fast-only isolated event the following first-sample currents follow from the conductance mapping at $D=0.995$ and $|g|=1$. No drug blockade or NMDA is included in this table. It predicts the sign reversal at -80 mV for GABA-A and 0 mV for AMPA. The actual excitatory trace in conductance mode includes NMDA unless separately removed in the model. The reported synaptic current channel is evaluated before the membrane update; measured Vm may differ from that evaluation voltage. Main clamp current is compensating current and not the receiving synaptic current; its change can have the opposite sign. Do not infer exact reversal voltage from an unverified command or near-zero noisy trace.

| Ideal fixed Vm (mV) | AMPA fast only (a.u.) | GABA-A fast only (a.u.) |
| ---: | ---: | ---: |
| -90 | 1.2793 | 0.9950 |
| -80 | 1.1371 | 0.0000 |
| -70 | 0.9950 | -0.9950 |
| -40 | 0.5686 | -3.9800 |
| 0 | 0.0000 | -7.9600 |

For the NMDA branch, the default rise/decay time constants are 4/100 ms; the unblocked conductance kernel is normalised to unit peak at 13.412 ms and scaled by a peak NMDA/AMPA event-conductance ratio of 2. At default extracellular magnesium 1 mM the unblocked fraction is

$$
Q(V)=\frac{1}{1+\exp(-0.062V)/3.57}.
$$

| Vm (mV) | NMDA unblocked fraction |
| ---: | ---: |
| -80 | 0.0244 |
| -70 | 0.0445 |
| -40 | 0.2302 |
| 0 | 0.7812 |

The fraction increases with depolarisation, but NMDA current also contains the driving force $(0-V_m)$, so it is zero at 0 mV despite substantial unblocking. The 13.412 ms kernel peak refers to continuous-time conductance, not necessarily a measured current peak (discrete sampling, Vm and residual tails matter). Do not claim that increasing holding voltage always increases inward NMDA current. Default reversal and magnesium parameters are model constants for this standard GUI practical; no custom reversal or magnesium control is required.

### I.3 — Presynaptic release modulation by ω-GVIA (CC)

Repeat the positive-gain current-based protocol at 0, 10, 100, then 0 nM ω-GVIA with the GVIA control enabled throughout; APV and all other drugs Off. With the default CaV2.2 fraction 0.35 and cooperativity 3, the release efficacy of an incoming event is

$$
R_{Ca}=\left[1-0.35\frac{C}{C+10\ \mathrm{nM}}\right]^3.
$$

| GVIA (nM) | Predicted efficacy (deterministic or mean stochastic) | Failure fraction, stochastic $N=4,p_0=0.35$ |
| ---: | ---: | ---: |
| 0 | 1.0000 | 0.1785 |
| 10 | 0.5615 | 0.4168 |
| 100 | 0.3170 | 0.6248 |

Start with deterministic release and the same gain, retention, sender history and analysis as I.1. GVIA acts only on new release, not retroactively on existing tails, and never represents a measured calcium current. In an optional extension enable Probabilistic Release with $N=4,p_0=0.35$ and STP Off, use at least 100 eligible events per condition and the seed/history controls in Part H. The effective per-site probability is $p_0R_{Ca}$ and the multiplier is $K/(Np_0)$, not $K/(Np_0R_{Ca})$. Thus the expected multiplier is $R_{Ca}$ and zero-release probability is $(1-p_0R_{Ca})^N$. Do not multiply by $R_{Ca}$ again. Even complete block of the modelled CaV2.2 contribution would leave $(1-0.35)^3$ efficacy. Unlike a postsynaptic blocker, the GVIA intervention changes stochastic failure probability in this numerical model. Current-based NBQX changes the amplitude of successful release responses without changing the model's release count; a signal-level threshold can nevertheless change apparent failure probability. Compare all eligible events, not just detected currents. Hardware analogue event proxies require independent validation; if failures cannot be distinguished from missing events, report not assessable.

### Analysis, reporting and proposed pilot acceptance (SYN-PHARM)

Use the raw CSV and sidecar, model-time verified event windows and a matched zero-concentration active-pathway reference, intervention and return-to-zero reference. Keep actual effective settings and event history, clamp mode and membrane model, actual Vm, gain/decay, STP/release and drug settings with each recording. For a regular presynaptic train with comparable timing, the **STP train** Compare workflow can provide signed peak changes and signal detection summaries even when STP is Off; it does not calculate isolated receptor currents or fit drug-response curves. Review event provenance, local baseline windows, matching and exclusions. For isolated events use the offline event table and innovation method only when its fixed current/retention assumptions hold; do not apply the static-current innovation to voltage-dependent NMDA traces. Use matched window measurements for I.2. Report both eligible and excluded counts. A zero denominator makes a ratio undefined. Avoid pooling CC a.u. and VC nA.

| Condition / dose / active pathway | Actual holding / Vm | Event provenance and eligible count | Signed early / late response, units | Relative response or failure fraction | Exclusions / notes |
| --- | --- | --- | --- | --- | --- |
| | | | | | |

| ID | Expected evidence |
| --- | --- |
| PH-01 | Matched NBQX zero/IC50/10×IC50/zero comparison with positive gain |
| PH-02 | Matched Gabazine comparison with negative gain and correct signed response |
| PH-03 | Conductance panel documents actual Vm, synaptic versus clamp current sign and reversal limitations |
| PH-04 | APV remains enabled at zero concentration and throughout NMDA comparison; delayed response measured with matched windows |
| PH-05 | GVIA deterministic response and optional stochastic failures compared with the correctly normalised predictions |
| PH-06 | Missing/ambiguous events, invalid windows, near-zero denominators and mode changes distinguished from genuine drug effects |
| PH-07 | Model, version, settings, raw recordings and derived measurements retained; gain zero and drugs/release cleared at completion |

Hardware and emulator pilots remain pending. These are illustrative model pharmacology parameters, not experimental affinity estimates, dosing guidance or evidence for the molecular identity of a biological synapse. A documented inconclusive observation is preferable to a forced match to a prediction.

---

## **Emulator version (no hardware needed)**

Use the same experimental conditions and measurements in Parts B–I, with the following setup changes:

1. In Neuron Emulator, select CC and Tonic Spiking for the main neuron. Configure Auxiliary Neuron 1 with Tonic Spiking; apply its preset using the auxiliary Apply action if required. Disable Auxiliary Neuron 2.
2. Enable **Synapse main neuron** on Auxiliary Neuron 1; the enabled connection allows that auxiliary model to advance. Set receiving Synapse 1 Gain to zero using its own controls. Do not confuse these controls with the auxiliary Patch command.
3. Enable auxiliary Patch and establish a sparse train as in Part B. Disable auxiliary and main direct stimulus/light routes, noise and pharmacological modifications. Keep these conditions fixed for the gain comparisons. For Parts G–I activate only the intervention and matched pathway specified in the relevant protocol.
4. Set receiving gain and decay in the Synapse 1 panel, record the main Vm, Synapse 1 Vm and Input, and retain recorded event flags when available. Do not disable and re-enable the auxiliary connection as a substitute for a zero-gain control: disconnection clears synaptic current and resets associated STP configuration.
5. Finish with gain zero, then stop acquisition and stop the emulator. Follow [Emulator mode](../user-guide/emulator-mode.md) for control and recording details. The fixed auxiliary-to-main topology does not provide a recurrent return connection.

---

## **What to measure (simple, robust metrics)**

Choose one metric depending on your course level:

- **Postsynaptic spike probability** vs synapse gain
- **Postsynaptic firing rate** vs presynaptic firing rate
- **Latency** from presynaptic spike to postsynaptic spike (when recruited)
- **Temporal summation**: steady current peaks, event innovations and relative event timing (Parts E–F)
- **STP**: matched pair ratios, train and recovery responses, distinguishing peak changes from event innovations (Part G)
- **Probabilistic release**: mean including failures, response variability and signal-level detection versus theoretical release (Part H)
- **Synaptic pharmacology**: matched active-pathway concentration series, driving force and release efficacy (Part I)

---

## **Discussion prompts**

- Why do synapses need a time course (why not instantaneous)?
- What changes when synapse sign is inverted?
- How does presynaptic firing rate interact with synaptic decay to control integration?
- In what situations might inhibition be more important than excitation?

---

## **What to read next**

- Two-unit experiments and motifs: [Network with two units](network-two-units.md)
- Threshold and adaptation background:
  - [Excitability and threshold](excitability-and-threshold.md)
  - [Adaptation and firing patterns](adaptation-and-firing-patterns.md)
- Recording and analysis pipeline: [Recording and export](../user-guide/recording-and-export.md)
