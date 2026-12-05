# **Network with two units**

This experiment builds a minimal directed spiking network using **two compatible Spikeling units** (or the main neuron and one auxiliary in **Emulator mode**). The feedforward experiments below are proposed pilots; Parts F and G introduce two-input integration and link to the quantitative timing and logic pilot in Part L. Parts H–J develop physical feedback and disinhibition pilots; Part K examines network timing and Part L develops logic-like operations. Physical feedback and disinhibition topologies are not implemented by the emulator’s fixed convergent topology. You will create a connection from one unit’s **axon output** to the other unit’s **synapse input**, then explore how coupling sign, strength, and presynaptic firing pattern shape the postsynaptic output.

The point is to teach the simplest network truth in neuroscience:

> Neurons influence each other through spikes, and synapses determine whether those spikes drive or suppress activity.

Background reading:
- [Concepts → Synapses and networks](../user-guide/concepts.md#synapses-and-networks-two-synaptic-inputs)
- [Synapses and inputs](synapses-and-inputs.md)

---

## **Learning goals**

By the end of this experiment, students should be able to:

- wire a two-unit network (axon → synapse) safely and consistently
- demonstrate **excitatory** vs **inhibitory** coupling
- show how presynaptic firing rate affects postsynaptic Vm/spiking (temporal summation)
- distinguish feedforward excitation and inhibition from convergent E/I integration and physical feedback
- measure a descriptive network transfer curve (presynaptic rate → postsynaptic rate) with explicit input provenance and receiver-time windows

---

## **What you need**

### Hardware route
- **Two Spikeling units** (Unit A presynaptic, Unit B postsynaptic)
- Compatible TRS cable for **Axon output (A) → Synapse input (B)**; a second cable for reciprocal networks. Part J requires a third compatible board.
- Spikeling GUI

### Emulator route
- Emulator mode with **Auxiliary Neuron 1**
- Optional: Auxiliary Neuron 2 (for E/I balance motifs)

Recommended signals to display (postsynaptic):
- **Vm**
- **Synapse input current** (Synapse 1 / Synapse 2, if available)
- Optional: **Total input current (Itot)**

---

## **Part A — Build the connection**

### Hardware wiring

1. Identify two compatible boards, A (sender) and B (receiver). Record board revision, firmware version, GUI version, speed and control ownership. Consult the revision-specific [Controls and I/O](../user-guide/controls-and-io.md) before mixing hardware generations.
2. Stop recording, remove USB power from both units and connect a compatible 3.5 mm TRS cable from **Unit A Axon Output → Unit B Synapse 1**. Do not connect outputs together or use a mono TS or TRRS plug. Power the units again and verify the intended receiver is connected to its GUI session.
3. The Tip carries the digital spike indication, the Ring carries the encoded presynaptic Vm observation, and the Sleeve provides the reference on the audited compatible ports. Presynaptic analogue Vm is not the event trigger. Do not assume one GUI session acquires two physical boards simultaneously.
4. Begin with B in CC, Synapse 1 Gain override enabled at zero, no return cable, Synapse 2 gain zero and unrelated inputs isolated. Start with the D7E [signed gain practical](synapses-and-inputs.md) if the connection has not yet been verified.

### Emulator wiring

1. Start the emulator in CC; configure the main neuron as B and Auxiliary Neuron 1 as A. Select Tonic Spiking on both (apply the auxiliary preset if required by the installed version).
2. Enable **Synapse main neuron** on Auxiliary Neuron 1 so that the auxiliary advances and feeds Synapse 1. Keep Auxiliary Neuron 2 disabled. Set the receiving Gain override to zero while establishing A's drive.
3. Disable direct and optical stimulus routes on both cells, set noise and photoreceptor gains to zero, use explicit fixed Patch settings and clear virtual drugs. Set STP Off and probabilistic release Off on both receiving channels. Confirm the settings after any preset change.

!!! important "Independent model clocks on physical boards"
    V3 GPIO interrupts count incoming rising edges independently of the model update cadence. The receiver drains each channel's pending edges as a batch; events in that batch share a receiver model tick, and individual arrival timestamps and inter-channel order are not retained. The pending-counter overflow diagnostic cannot detect every edge lost before ISR execution. The emulator instead has a shared model clock and records binary presynaptic rising-edge flags. Even two hardware boards at the same requested speed need not have identical achieved pacing. Fix both speeds, check stability and do not subtract times from independently started CSVs to estimate propagation delay. See [Recording and export](../user-guide/recording-and-export.md) and [V3 event capture source](https://github.com/OpenSourceNeuro/Spikeling/blob/72d9e07e4717ccd79084392f06b6968ccee2a1bc/Firmware/Spikeling_V3/SpikeIO_functions.h).

---

## **Part B — Establish stable presynaptic spiking (Unit A)**

This is a proposed pilot for [NET-01](../teaching-hub/modules/networks.md#net-01) and [NET-02](../teaching-hub/modules/networks.md#net-02), approximately 60 minutes for two to four students. Keep all virtual drugs cleared and use the baseline current-based synapse throughout.

| Setting | Proposed starting configuration |
| --- | --- |
| A and B presets | Tonic Spiking; CC |
| A drive | Pilot integer Patch settings to produce silence and approximately 10, 20 and 50 events/s in B's model time |
| B bias for excitation | Pilot +3 a.u.; must be silent at gain zero |
| B bias for inhibition | Pilot +8 a.u.; must sustain firing at gain zero |
| Synapse 1 | GUI gains 0, +4 or -4 in the appropriate arm; effective gains 0, +1 or -1 a.u. |
| Synapse 1 retention | 0.995; nominal integration interval 0.1 ms |
| Synapse 2, photodiode, noise, unrelated Current-In / stimulus | Isolated or explicitly zero |
| STP / release / drugs | Off / Off / cleared |
| Acquisition | At least 1000 ms settling followed by 1000 ms eligible observation on B's model clock; extend if rate estimates are unstable |
| Repeats | Three eligible recordings per setting; preserve attempts and exclusions |

Use a separate recording per condition. Increase A's drive gradually with B gain zero and examine both the incoming Vm monitor and B's synaptic current once a test gain is applied. Restore zero gain and allow existing tails to decay; zero gain prevents new increments but does not instantaneously remove old current. Verify the control state, particularly after disconnecting or changing presets. Do not change B's bias while varying A within an arm. If a target rate is not available, retain the actual measured rate or mark the condition unmeasurable; do not relabel the input as its nominal target.

---

## **Part C — Excitatory coupling (positive synapse gain)**

1. Establish B's silent zero-gain baseline with A active. Record B's Vm, Synapse 1 Vm, Synapse 1 Input and total current. Save the original CSV and sidecar where present.
2. Apply GUI gain +4. Check for positive current increments on incoming events and depolarising responses. If B remains silent, record the valid zero output rate; it is not a failed connection. Increase gain cautiously during the pilot only if a suprathreshold demonstration is needed, then fix that value for every rate condition.
3. Repeat at each A drive with the same B bias, retention and gain. Restore gain zero and verify recovery to the reference behaviour. Repeat the acquisition with the same settling/measurement windows.

---

## **Part D — Inhibitory coupling (negative gain)**

1. In a separate arm, establish reproducible sustained firing in B at zero gain using a fixed positive Patch bias. Keep A's input histories comparable to the excitation arm.
2. Apply GUI gain -4. Confirm negative increments in the current-based synaptic trace. Record the rate and voltage response rather than requiring complete suppression. Use the same gain magnitude across the tested A drives.
3. Return gain to zero, allow the tail to decay and record the recovery baseline. An initially silent receiver cannot demonstrate a reduction of firing rate; it can still show a signed subthreshold response.

The inhibitory and excitatory arms intentionally use different receiver biases; compare each to its own matched zero-gain reference. A rate difference between arms is not an isolated gain-sign effect.

---

## **Part E — Network transfer function: presynaptic rate → postsynaptic rate**

### Input provenance and rate measurements

Measure counts in a half-open interval `[start, stop)` with known eligible duration on the receiver model clock. For a count $n$ and duration $T$ in model ms, $f=1000n/T$ Hz. Use one fixed postsynaptic detector (e.g. rising Vm crossing of -30 mV after visual review), record its threshold and never count crossings across gaps. Native presynaptic rising-edge flags (`Presynaptic events 1`) in emulator recordings count observed events on the shared model grid. Do not substitute detected postsynaptic spikes for input events.

On physical boards the standard CSV does not contain individual received TTL timestamps. The incoming `Synapse 1 Vm (mV)` trace may support a presynaptic *waveform-crossing proxy* after checking it against the delivered current; label the rate as a proxy and do not assume one crossing per received edge. At nonzero gain, isolated resolved current increments can corroborate reception. Where complete consecutive samples, deterministic static current, known retention and effective gain are established, the event innovation $J_k=I_k-DI_{k-1}$ predicts $Dg n_k$. Multiple edges in one batch can yield larger increments; quantisation, lost samples and unresolved batches limit count inference. Never round a noisy innovation to an exact event count without a validated error bound. At zero gain, innovation cannot establish input count. If the input rate cannot be verified, report B's rate versus the nominal A setting, not a measured network transfer function. Independent A recordings can document its own-clock rate but cannot be treated as simultaneous B-time events.

Retain valid silent observations as zero counts, and exclude invalid/incomplete intervals explicitly. Compute per-recording rates and sample mean and SD across eligible repeats (SD undefined for one repeat). Report actual rate values, input evidence, bias, gain, retention, eligible time, count, number of repeats and exclusions. Do not pool unequal observation durations without specifying an exposure-weighted estimator. Plot measured input rate against B rate for each arm separately, with the corresponding zero-gain reference. Report descriptive local gain $\Delta f_B/\Delta f_A$ (Hz/Hz) only for distinct measured input rates with matched settings; do not enforce monotonicity or fit a global linear law. The ratio $f_B/f_A$ is not a transmission probability: B may fire spontaneously, skip events or generate multiple spikes per input.

### Independent numerical reference

For the deterministic receiving synapse with per-tick retention $D$, signed increment $g$ and mean received event count per tick $\bar n$, the steady-state mean follows from averaging $I_k=D(I_{k-1}+gn_k)$:

$$
\bar I=\frac{Dg\bar n}{1-D}=\frac{Dg f_A\Delta t}{1000(1-D)}.
$$

This is exact for a steady periodic train averaged over full periods (or stationary expectations with finite mean); finite windows have a boundary term. At $D=0.995$, $g=1$ and $\Delta t=0.1$ ms, the predictions are 0.199, 0.398 and 0.995 a.u. at 10, 20 and 50 Hz. The negative-gain arm reverses these currents. This relation describes mean synaptic input, not postsynaptic firing or a biological transfer function.

The following independent baseline Izhikevich calculation used ideal periodic receiving events, not a second simulated neuron or hardware event transport. It used the V3 Tonic Spiking parameters $(a,b,c,d)=(0.02,0.20,-65,6)$, initial $v=-70$, $u=bv$, explicit sequential Euler updates of $v$ then $u$, a +30 mV numerical reset, lower voltage bound -110 mV and the deterministic current recurrence above. Each run starts with zero synaptic current, applies the first event at tick zero (unless rate zero), settles for 1000 ms and counts numerical resets during the next 1000 ms. Both arms have the same gain magnitude; their fixed biases differ.

| Input events/s | Mean positive synaptic current (a.u.) | B rate, +1 gain / +3 bias (Hz) | B rate, -1 gain / +8 bias (Hz) |
| ---: | ---: | ---: | ---: |
| 0 | 0.000 | 0 | 20 |
| 10 | 0.199 | 5 | 20 |
| 20 | 0.398 | 3 | 20 |
| 50 | 0.995 | 8 | 17 |

The mean current agrees with the analytical reference; the output is not necessarily monotonic, even in deterministic conditions. These calculated reset counts are not acquired data or a production-solver acceptance result. A different input phase, model implementation, drive or observation window may change the rates.

### Student results table (one row per condition and repeat)

| Arm / repeat | A setting | Input evidence and measured rate (Hz) | B bias / GUI gain | Eligible model ms | B count / rate (Hz) | Mean synaptic current (a.u.) | Notes / exclusions |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Excitation zero gain | | | | | | | |
| Excitation positive gain | | | | | | | |
| Inhibition zero gain | | | | | | | |
| Inhibition negative gain | | | | | | | |

### Proposed pilot acceptance (not yet executed on hardware or GUI)

| ID | Check | Evidence to retain |
| --- | --- | --- |
| NET-F1-01 | Compatible directed connection, no feedback, correct controls | Wiring and settings record |
| NET-F1-02 | Stable A activity and quiet/active B reference for the respective arm | Reference traces and eligible counts |
| NET-F1-03 | Zero gain after tail recovery; signed current response at nonzero gain | Input and receiver traces |
| NET-F1-04 | Receiver-time input provenance established or explicitly unavailable | Event flag/proxy method, timing limits and validity review |
| NET-F1-05 | At least three eligible matched repeats per tested condition, or documented incomplete condition | CSVs, metadata, windows and exclusions |
| NET-F1-06 | Rates, mean current and zero/undefined cases reproducible from preserved data | Analysis table, detector and calculation settings |
| NET-F1-07 | Recovery to gain-zero control and safe shutdown | Recovery trace and final control state |

Return the gain and Patch controls to safe neutral settings, stop recording, then remove power before changing the physical topology. See [Spike detection](../data-analysis/spike-detection.md) for detector limitations and [Comparative experimental analysis](../data-analysis/comparative-analysis.md) for matched-condition review. These analysis pages do not implement automatic cross-board clock synchronisation or network transfer fitting.

---

## **Part F — Timing and coincidence (optional)**

If you have **three units** (or emulator with two auxiliaries), you can show coincidence detection:

- Unit A → Synapse 1 on Unit B (excitatory)
- Unit C → Synapse 2 on Unit B (excitatory)

Adjust presynaptic timing so spikes sometimes coincide.

**Hypothesis:** coincident input can recruit a postsynaptic spike when either input alone cannot. Verify all four input combinations and measured event offsets using Part L; this outcome is not guaranteed.

---

## **Part G — E/I balance (optional but powerful)**

Use two inputs with opposite sign:

- Synapse 1: excitatory (positive)
- Synapse 2: inhibitory (negative)

Explore how inhibition shapes excitation:

- vetoing spikes
- delaying spikes
- sharpening spike timing
- changing output rate through the timing and signed sum of synaptic inputs

Use the fixed-gain and timing controls in Part L and the quantitative two-input experiment in [Synapses and inputs](synapses-and-inputs.md).

---

## **Part H — Recurrent excitation and persistence**

Proposed pilot for [NET-03 — Recurrent excitation and persistence](../teaching-hub/modules/networks.md#net-03). Unlike Parts A–E, the direction of influence is now bidirectional. Use two compatible physical boards. The desktop emulator cannot close a feedback loop between its main and auxiliary neurons; an independent numerical network is a useful comparison, not an emulator wiring instruction.

```mermaid
flowchart LR
    A[Unit A] -->|Positive gain on B Synapse 1| B[Unit B]
    B -->|Positive gain on A Synapse 1| A
```

### Acquisition and controls

1. Complete Part A and verify A → B alone. Stop recording, set receiving gains and Patch commands to neutral, power down both boards, add the B Axon Output → A Synapse 1 cable, then repower. Use compatible TRS connections and do not join outputs. Start with **both** receiving Gain overrides explicitly at zero. Verify each direction separately with the other gain zero; return both gains to zero and allow tails to decay.
2. Select Tonic Spiking and CC on both, explicit zero noise and photoreceptor gain, isolate other stimulus, Current-In and Synapse 2 pathways, STP Off, probabilistic release Off and clear virtual drugs. Fix both requested speeds and confirm stable acquisition. Set both Patch biases initially to 0 a.u.; establish a quiet baseline. Preserve both boards' settings, revision and clock information. Use separate compatible acquisition sessions where available, or record the receiver's own Vm, incoming presynaptic Vm and input current on one clock. Do not promise simultaneous capture of both boards by one GUI session.
3. Pilot a brief depolarising perturbation to A (e.g. +12 a.u. for about 200 ms of A model time). Use a manual Patch change only for coarse activity demonstrations, with the actual onset/offset documented; for precise timing use a verified programmed drive via the separate Stimulus Output → Current-In route (Part B of [Excitability and threshold](excitability-and-threshold.md)). Use the same verified input route and history in each condition; do not identify a stimulus percentage with a current value. Return A to its baseline bias. Verify that A fires during the perturbation and is silent after it with both gains zero.
4. Compare both gains zero, A → B only, B → A only and both directions active at the same positive gain. Suggested GUI settings +4, +8, +16 (effective +1, +2, +4 a.u.) in a gradual pilot; keep both retention coefficients at 0.995. If an effect is weak, record it; do not escalate merely to force persistence. Gain changes affect new events, not pre-existing tails. Prepare comparable quiet initial conditions, wait for the remaining current and firing to recover, and record at least three eligible trials per condition.
5. Acquire at least 1000 ms baseline, the perturbation, and at least 2200 ms after verified offset in the relevant recording's model time. A receiver-time offset requires an observed marker or independently established common timing; otherwise report only coarse activity before/after the intervention and omit offset-relative metrics. Maintain fixed settings until the observation ends. If a board exhibits runaway firing, clipping, unreliable telemetry or activity that cannot be interrupted, immediately neutralise both gains and drives, stop recording, and power down if needed. Do not regard saturation as persistence. Allow recovery before repeating; do not pull live patch cables to terminate the loop.

### Operational persistence

On valid data define an observation interval relative to verified perturbation offset. For example, count spikes in [offset + 200, offset + 1200) and [offset + 1200, offset + 2200) ms; extend acquisition to cover both windows. Record rates, signed synaptic current and latency from offset to last observed spike when measurable. If firing continues at the observation boundary, duration is right-censored (at least the observed duration), not an exact termination time. With no post-offset spike the count is zero and last-spike latency is undefined. A pilot criterion for persistence is at least one spike in each window with no additional external drive, in a neuron whose matched zero-gain response is silent in both. Report the two neurons separately unless a common timebase is established. This criterion does not establish a stable attractor or a memory mechanism; lingering synaptic tails and intrinsic dynamics can prolong firing without ongoing feedback. Compare open-loop and closed-loop trials and verify current increments. Absence of persistent activity is a valid result.

## **Part I — Reciprocal inhibition and competition**

Proposed pilot for [NET-04 — Reciprocal and lateral inhibition](../teaching-hub/modules/networks.md#net-04). Keep the two reciprocal cables, but configure both receiving gains negative. In this baseline current-based configuration the two directed connections are inhibitory. They are not conductance-based GABA receptors.

```mermaid
flowchart LR
    A[Unit A] -->|Negative gain on B| B[Unit B]
    B -->|Negative gain on A| A
```

1. Reset both gains to zero, wait for old tails to decay and establish tonic firing independently in A and B. Pilot integer biases +8 and +7 a.u. respectively (or +8 on both for a symmetric arm). Verify actual firing before proceeding. Keep fixed speeds, presets, other inputs, STP/release/drug settings and retention as in Part H.
2. Compare both gains zero, one directed negative gain and both negative gains. Start with GUI -4; pilot -8 and -16 only if the previous condition is stable. Use matched biases and an observation of at least 1000 ms after at least 1000 ms settling. Repeat three times. Record silence as a valid zero rate rather than a failure, unless the acquisition or connection is invalid.
3. With reciprocal gains fixed, apply a temporary +4 a.u. increase to A's Patch bias (about 200 ms of A model time), then restore the original bias. Compare rates before and after the perturbation and return to the gain-zero control. To quantify competition following a perturbation, use matched windows and independently verified event timing; if B lacks the perturbation marker, restrict conclusions to steady observations. An imbalance can arise from bias, clock speed, initial state or gain asymmetry rather than reciprocal inhibition alone.
4. Report signed within-neuron rate changes $\Delta f_i=f_i^{\mathrm{loop}}-f_i^{\mathrm{control}}$. On a verified common timebase only, a descriptive dominance index $(f_A-f_B)/(f_A+f_B)$ ranges from -1 to +1 and is undefined when both rates are zero. Without common timing, report each rate on its own explicitly labelled clock; do not interpret a paired index as instantaneous competition. Alternation, synchrony and phase require the timing checks in the subsequent practical, not just similar or unequal rates. Do not classify one suppressed neuron as a winner-take-all attractor without persistence, repeatability and perturbation controls.

## **Part J — Three-unit disinhibition**

Proposed extension for [NET-05 — Disinhibition](../teaching-hub/modules/networks.md#net-05). This uses three compatible physical boards in a directed chain, not two-input convergence onto the same main neuron. The emulator's auxiliaries cannot inhibit one another. The signs in the diagram describe the baseline signed-current model, not identified cell types.

```mermaid
flowchart LR
    A[Unit A] -->|Negative gain on B| B[Unit B]
    B -->|Negative gain on C| C[Unit C]
```

Power down before rewiring. With A silent at 0 a.u., B and C tonically active at pilot +8 a.u., both receiving gains zero and other inputs isolated, verify B → C inhibition first, then A → B independently. Start with GUI gain -4 on both receiving channels, increase in stable pilot steps to -8 or -16 if needed; use the same fixed retention 0.995. Record B and C controls, then drive A with pilot +12 a.u. sustained for at least 2000 ms in A's model time. Inspect whether B's firing or inhibitory current into C decreases, and whether C is released from suppression. Restore A to zero. Repeat with A → B gain zero (A-drive control) and with B → C gain zero (pathway control). Allow recovery between trials and use at least three repeats. Quantify rates in settled eligible windows (pilot 1000 ms), labelled by their own clock and input evidence. Require evidence of both pathway effects before attributing an increase in C's rate to disinhibition. If C shows no increase, report it as such; direct excitation of C has not been applied and an indirect rate increase is not guaranteed. Use common-time measurements for transient causal timing claims, not independently started recordings. Return gains and drives to neutral and power down before removing cables.

### Independent numerical reference — feedback is not guaranteed to persist

For comparison only, use the Part E baseline sequential Euler Izhikevich equations and parameters for every neuron, $\Delta t=0.1$ ms, $D=0.995$, zero synaptic currents, $v=-70$ mV, $u=0.2v$. A numerical reset in a source triggers the target's current increment **one shared integration tick later**, an explicit artificial delay. This synchronous calculation does not represent board wall-clock pacing, GPIO event capture or the GUI emulator topology. No STP, release, drugs or noise. Simulate 4000 ms in each case and count reset events in four consecutive 1000 ms intervals (Hz numerically because each interval is 1 s).

| Condition | Bias A / B (a.u.) | Effective gain in each direction | Counts A / B, 1000–2000 ms | Counts A / B, 2000–3000 ms | Counts A / B, 3000–4000 ms |
| --- | --- | ---: | --- | --- | --- |
| Excitation control | 0 / 0 | 0 | 8 / 0 | 0 / 0 | 0 / 0 |
| Reciprocal excitation | 0 / 0 | +4 | 8 / 1 | 0 / 0 | 0 / 0 |
| Reciprocal inhibition control | 8 / 7 | 0 | 20 / 17 | 23 / 18 | 21 / 18 |
| Reciprocal inhibition | 8 / 7 | -4 | 15 / 15 | 19 / 14 | 15 / 15 |

Excitation applies +12 a.u. to A from 1000 to 1200 ms; inhibition adds +4 a.u. to A from 2000 to 2200 ms. Thus the middle inhibition interval includes the perturbation and is not a settled measurement. The illustrative table is a numerical calculation, not a pilot acceptance result; zero post-offset counts in the later excitation windows show that recruitment need not lead to persistence. In the inhibitory example the rates change but neither neuron is silenced. Very strong positive feedback can produce pathological numerical firing rates; those conditions are deliberately excluded from the practical.

For disinhibition with biases (0, 8, 8), gains -4 on both directed edges and A drive +12 from 1000 to 3000 ms, the calculated second active interval (2000–3000 ms) contains (32, 16, 16) resets. With A → B gain zero the same interval gives (32, 21, 18): B is suppressed in the connected case, but C does not increase its rate. At stronger gain (-8 on both, independent numerical illustration only) C's rate rises from 17 Hz in the first interval to 19 Hz in the second active interval; this is not a matched-pathway effect estimate. Timing and the receiver's intrinsic state matter. Use the controls above rather than assuming a double negative guarantees a particular rate change.

### Student results and proposed acceptance (not executed on physical boards)

| Topology / repeat | Biases, directed gains and retention | Perturbation and timing evidence | Eligible interval(s), clock | Rates and synaptic currents | Persistence / competition / disinhibition outcome | Exclusions / notes |
| --- | --- | --- | --- | --- | --- | --- |
| Open-loop control | | | | | | |
| Reciprocal excitation | | | | | | |
| Reciprocal inhibition | | | | | | |
| Disinhibition pathway control | | | | | | |
| Disinhibition chain | | | | | | |

| ID | Check | Evidence to retain |
| --- | --- | --- |
| NET-F2-01 | Compatible physical connections and each direction verified independently | Wiring, signed input trace and settings |
| NET-F2-02 | Matched gain-zero and one-direction controls, settled baselines | Raw data and metadata |
| NET-F2-03 | Controlled perturbation and verified offset, or explicit timing limitation | Source command/marker and receiver-time evidence |
| NET-F2-04 | Persistence counted with declared windows, including valid absence and right-censoring | Repeat-level results and review |
| NET-F2-05 | Reciprocal inhibition assessed without assuming alternation or winner-take-all | Rate changes, control and recovery recordings |
| NET-F2-06 | Three-unit disinhibition tested with both pathway controls, or explicitly deferred for equipment | B/C observations, pathway state and repeat counts |
| NET-F2-07 | Gain and drive returned to neutral, saturation or unreliable capture flagged | Recovery, exclusion notes and safe shutdown |

---

## **Part K — Network timing, phase locking and oscillatory activity**

Proposed pilot for [NET-06 — Oscillation, central-pattern-generation analogy and synchrony](../teaching-hub/modules/networks.md#net-06). Similar mean firing rates, overlapping traces on separate scopes or repeated alternation in a short observation do not establish phase locking. Compare timing as well as rates, and distinguish periodic firing of an individual cell from collective oscillatory activity generated by a network.

### Common timebase and event provenance

- **Emulator:** the main neuron and its auxiliaries share a model clock. Use recorded `Presynaptic events 1` and `Presynaptic events 2` rising-edge flags for the connected inputs; use a declared, visually reviewed Vm crossing detector for main-neuron spike timing. Convergence is supported, reciprocal loops are not. Disable unwanted stimulus routes and document any common stimulus.
- **Physical boards:** one receiver recording contains its local Vm, incoming analogue presynaptic Vm and input currents on its own nominal model clock. A crossing of incoming analogue Vm is a *waveform proxy*, not a timestamp of a captured TTL edge. ADC/serial resolution, batching and lost upstream samples can affect the estimate. Use a common-clock external acquisition of compatible digital outputs if exact inter-board event timing is required, observing the hardware grounding/interface guidance in [Controls and I/O](../user-guide/controls-and-io.md). External timing is in wall time unless a validated conversion to model time is available. Do not equate the board's adjustable model pacing with a calibrated wall-clock acquisition rate.
- Never align independently started CSVs by their first rows, assume equal requested speed means equal clocks, or concatenate across gaps. Check continuity, offset/drift and event provenance before paired timing analysis. If timing cannot be established, retain separate rate measurements and mark phase, lag and coincidence unavailable. Receiver-clock proxy phase estimates, when justified, must be labelled as such and not reported as physical propagation delay.

### Reciprocal inhibition and phase-locking pilot

1. Use the verified physical loop of Part I, with Tonic Spiking on both units, CC, pilot biases +8 and +7 a.u., fixed requested speeds, retention 0.995 on both channels, STP and release Off, drugs cleared, noise and other inputs explicitly zero. Establish independent tonic activity at zero gain. A simultaneous recording on the common timebase is required for the phase comparison.
2. Compare zero gain, one directed inhibitory connection and both directions active at GUI gain -4; pilot -8 and then -16 only if the previous condition is stable. Keep biases fixed. Acquire at least 1000 ms settling and 5000 ms valid model-time observation (or longer, until at least 20 complete reference cycles and 20 eligible target events are obtained). For wall-time acquisition, choose a fixed observation duration sufficient for the same cycle criterion, and label rates in wall-clock Hz. Repeat each condition at least three times; repeat with a small bias asymmetry or changed initial history to assess robustness. Restore gain zero and wait for recovery between runs. Follow Part H's saturation and safe-shutdown rules.
3. Plot a two-row event raster on the validated common clock. Measure rates and ISIs, inspect drift or phase slips, and compare the relative phase distribution with the zero-gain and one-direction controls. In the emulator use the same analysis for feedforward inputs and their receiver, with common input control if applicable; do not describe it as a recurrent network.
4. Check whether rhythms persist without periodic external drive. Mutual inhibition of intrinsically active cells may entrain them, but neither alternation nor a self-generated central pattern generator is guaranteed. To discuss an emergent rhythm, test removal of coupling, exclude common periodic stimulation, and report initial-condition and perturbation dependence. Even sustained alternating output is only a phenomenological CPG analogy; no biological circuit identity is established.

### Relative phase and measurement rules

For ordered reference events $a_i$, assign each target event $b_j$ to the unique complete half-open reference cycle $[a_i,a_{i+1})$ that contains it. For cycles with continuous valid observations on both channels, define

$$
\phi_j=2\pi\frac{b_j-a_i}{a_{i+1}-a_i},\qquad
z=\frac{1}{m}\sum_{j=1}^{m}e^{i\phi_j},\qquad R=|z|.
$$

Here $m$ is the number of eligible target events, $R$ is the mean resultant length (0 to 1) and the circular mean phase is $\arg z$ modulo $2\pi$. A concentrated phase distribution gives large $R$; events near 0 degrees align with reference-cycle onset, while 180 degrees denotes mid-cycle. Large $R$ does not imply near-zero lag or causality. Exclude incomplete cycles, gaps and missing timing; never extrapolate from the first or last event. Retain the number of complete cycles, target events per cycle (including empty cycles and multiple events), counts, mean rates and phase histogram. The measure weights events, not cycles; high $R$ alone cannot establish one-to-one locking, distinguish an n:m relationship, or resolve bimodal concentrations. Report undefined $R$ if no eligible target events, undefined mean direction when $R$ is numerically zero, and no reliable phase-locking interpretation for a single event. Use both choices of reference where informative. A circular mean is not a linear arithmetic mean of angles.

Compare matched observation windows and multiple runs; control shared drive and unequal intrinsic rates. If using surrogate circular shifts or other statistical tests as an extension, preserve valid continuous segments, state the null and account for serial dependence. No automatic significance test or cross-board synchronisation is implemented by this practical. Equal-frequency independent trains can exhibit high $R$ over a finite window, and a high $R$ is not proof of a connection.

### Independent numerical reference — timing can change with coupling

Use the Part H–J independent synchronous baseline model with biases (8, 7) a.u., $D=0.995$, one shared tick delay, initial $v=-70$ mV and $u=0.2v$, zero synaptic current, integration interval 0.1 ms, and no perturbation or noise. Simulate 6000 ms and measure resets in [1000, 6000) ms. Use only complete A cycles inside this window for B-event phase; do not add boundary events from outside the window. These are deterministic numerical reference values, **not** recordings from two physical boards or the production emulator.

| Effective gain in each direction (a.u.) | A rate (Hz) | B rate (Hz) | Eligible B events | B phase concentration R | Mean B phase in A cycle (degrees) |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 20.4 | 17.6 | 88 | 0.0094 | 186.8 (poorly concentrated; do not interpret as preferred phase) |
| -1 | 19.4 | 16.8 | 83 | 0.3149 | 244.9 |
| -2 | 16.6 | 16.6 | 82 | 1.0000 | 229.1 |
| -4 | 15.2 | 15.2 | 75 | 1.0000 | 207.1 |

The high concentration in the last two rows illustrates phase locking in this particular synchronous calculation; the relative phase is not exactly 180 degrees. The result is not a biological CPG, does not prove a stable attractor, and need not occur on independently paced hardware. As an arithmetic check, use A events at 0, 50, 100, 150, 200 ms. B at 0, 50, 100, 150 gives $R=1$, mean 0 degrees; B at 25, 75, 125, 175 gives $R=1$, mean 180 degrees. B at 0, 62.5, 125, 187.5 samples four equally spaced phases, giving $R=0$ and undefined direction. These toy cases illustrate why both concentration and direction matter.

## **Part L — Neural logic and temporal computation**

Proposed pilot for [NET-07 — Neural logic and temporal computation](../teaching-hub/modules/networks.md#net-07), extending Parts F and G and the two-input summation experiment in [Synapses and inputs](synapses-and-inputs.md). Use three compatible physical units, or the two independent auxiliaries feeding one main neuron. Signed synapses and receiver excitability can implement *logic-like* operations in a defined time window, not hardware Boolean gates that work independently of timing and history.

1. Verify A → B Synapse 1 and C → B Synapse 2 independently, with both receiving gain overrides initially zero. Use Tonic Spiking, CC, fixed receiver bias (pilot +1 a.u., silent with no input), both retention coefficients explicitly 0.995, noise, unrelated drive, STP, release and drugs disabled. Pilot GUI +8 on both inputs for AND-like behaviour; pilot +16 for OR-like behaviour only if stable. Keep the gain and bias constant across the four conditions of a given logic experiment. Setting gain zero is an independent pathway control, not a substitute for an observed absence of presynaptic events.
2. Deliver a single observed event from each intended active source (or a precisely declared comparable burst protocol as a separate experiment). Use reproducible source pulses and verify observed events; manual Patch changes are not precise timing commands. On hardware power down before rewiring. The emulator does not expose arbitrary per-auxiliary event timestamps or independent network scheduling merely by enabling two connections. If exact event offsets cannot be commanded, classify eligible observed event pairs into predeclared timing bins, with sufficient pre/post support and quiet history. Do not invent a nominal delay from GUI actions. If the required condition cannot be acquired, mark it incomplete or use the independent numerical example below, explicitly labelled as such.
3. For each trial establish a verified common-time anchor. For the initial four-condition comparison, use the first intended observed event as the anchor in active trials and a matched trial marker or predeclared observation time in 00 trials. Require 200 ms quiet baseline on the receiver and both observed source channels before the anchor, no extra presynaptic events during the 100 ms response window, and at least 500 ms between trial windows plus recovery to the same baseline. Declare the input window [anchor, anchor + 5 ms] (including the boundary for the pilot at available timing resolution); define input 0 as no eligible event and input 1 as one eligible event in that window. In the remainder of the half-open 100 ms response window neither source may contribute additional events. For 11 trials require both intended events within the chosen coincidence interval (pilot absolute lag at most 5 ms). For 10/01 require just the specified event; for 00 require both absent. Measure output 1 if at least one valid receiver spike occurs in [anchor, anchor + 100 ms), otherwise 0. Missing timing or interrupted trials are undefined, not 00 or output 0. Keep threshold and window fixed. Use five or more eligible repeats per condition, balance order and preserve exclusion counts.
4. Compare the observed response fractions $n_{\rm spike}/n_{\rm eligible}$ for the four input combinations; report counts and latencies among responders. The expected idealised output patterns below are hypotheses to test. Change gain between the AND and OR experiments, not between conditions within either table. A receiver that fires without either input does not implement the proposed silent-reference AND or OR operation. For the inhibitory-gating extension, establish A-only excitation, set C negative, and compare A-only versus coincident A and C at fixed gains and bias. The operation resembles A AND NOT C only if all four input cases support that classification; C-only suppression of spontaneous firing is a different experiment.

| Input A | Input C | AND-like ideal output | OR-like ideal output | A AND NOT C ideal output |
| ---: | ---: | ---: | ---: | ---: |
| 0 | 0 | 0 | 0 | 0 |
| 1 | 0 | 0 | 1 | 1 |
| 0 | 1 | 0 | 1 | 0 |
| 1 | 1 | 1 | 1 | 0 |

To measure a coincidence window, keep the same bias/gains and compare both-input events in bins of absolute observed lag (pilot 0–5, >5–10, >10–20 and >20–50 ms, with 0 included only for genuinely simultaneous events at the available resolution). Preserve the signed lag separately to test order effects; use equal decay and gains for the symmetric hypothesis. Use the first event as anchor for a fixed 100 ms output window and extend the declared input window to [anchor, anchor + 50 ms] for this lag sweep. Include the second event and exclude any extra input during the response window. Compare single-input and no-input controls with the same windows and quiet history; use the predeclared matched anchor for 00. Where two edges share a receiving tick, ordering below the model-grid resolution is unknown. A response fraction is conditional on the tested timing and history, not a universal logical truth value.

### Independent numerical reference — coincidence and gain dependence

Integrate a single baseline Tonic Spiking receiver with the same numerical conventions as Part E, bias +1 a.u., two independent tails of $D=0.995$, initially $v=-70$ mV, $u=0.2v$, no noise, no release/STP/drugs. Deliver ideal single-event increments on the shared model grid at 1000 ms (both simultaneous for 11). Count numerical resets in [1000, 1100) ms. These are externally imposed ideal events, not a simulation of auxiliary-neuron pulse generation or an actual GUI recording.

| Input | Effective gain +2 a.u. on each channel | Effective gain +4 a.u. on each channel |
| --- | --- | --- |
| 00 | 0 spikes | 0 spikes |
| 10 | 0 spikes | 1 spike (8.4 ms) |
| 01 | 0 spikes | 1 spike (8.4 ms) |
| 11 | 1 spike (8.4 ms) | 1 spike (4.1 ms) |

For effective +2 a.u., delaying the second event by 0, 5, 10, 20 and 50 ms gives respectively 1, 1, 1, 0 and 0 spikes in the fixed 100 ms observation; latencies from first event are 8.4, 12.8 and 20.0 ms for the three responding cases. The interval at which output changes is bracketed only by the tested delays; this is not a universal coincidence threshold. The ideal output is contingent on model state, pulse amplitude, gain, decay, latency definition and observation window. No inhibitory-gating result is claimed by this calculation.

### Student results and proposed acceptance (not executed on physical boards or GUI)

| Condition / repeat | Input provenance and clock | Eligible cycles / events or trial count | Rates and phase R / mean direction, or input bits and output fraction | Exclusions / notes |
| --- | --- | --- | --- | --- |
| Zero gain | | | | |
| Reciprocal inhibition | | | | |
| AND-like / OR-like 00, 10, 01, 11 | | | | |
| Coincidence timing bin | | | | |

| ID | Check | Evidence to retain |
| --- | --- | --- |
| NET-F3-01 | Verified timing source, shared clock or explicitly limited receiver-clock proxy | Raw data, acquisition description, gap and timing review |
| NET-F3-02 | Matched zero-gain, directed and reciprocal conditions, unrelated periodic drive controlled | Wiring, settings, rate and raster data |
| NET-F3-03 | Circular phase computation on complete cycles, undefined cases and event counts checked | Analysis code or worksheet, phase histogram, repeats |
| NET-F3-04 | No inference of synchrony from rates alone; phase direction and phase slips assessed | Control comparison and timing limitations |
| NET-F3-05 | Four logic input combinations with common anchor and fixed output window, or explicitly incomplete | Event/trial table with valid zeros and undefined trials distinguished |
| NET-F3-06 | Coincidence delay measured rather than assumed; logic-like claim restricted to tested history | Signed lags, response fractions and control data |
| NET-F3-07 | Gains and drives neutralised, safe shutdown; no unstable state treated as a successful rhythm | Final settings, exclusions and recovery observations |

---

## **Measurements (choose one, depending on level)**

Use Part E for rate transfer and mean synaptic current. For stimulus-locked responses, define an eligible response window, separate spontaneous activity, and ensure nonoverlapping event windows. Latency and phase require a verified common timebase and event provenance; use Part K and do not infer them from independently started hardware recordings. For logic-like and coincidence responses use Part L. Coincidence and E/I integration can be explored using the controlled two-input procedures in [Synapses and inputs](synapses-and-inputs.md).

---

## **Common issues**

- **No postsynaptic effect**
  - presynaptic unit may not be spiking
  - synapse gain may be near zero
  - wrong ports/cable routing

- **Postsynaptic neuron saturates**
  - synapse gain too strong
  - postsynaptic bias current too depolarising
  - reduce gain and re-centre the postsynaptic baseline

---

## **Discussion prompts**

- Why does synaptic decay enable temporal integration?
- How can inhibition control spike timing without necessarily changing mean Vm much?
- Why is the network transfer function non-linear near threshold?
- What would happen if both neurons were adapting strongly?
- Why does recruitment during a perturbation not prove self-sustained feedback?
- What pathway controls distinguish disinhibition from an unrelated change in receiver firing?
- Why can phase concentration be high without zero phase difference or causal coupling?
- Which aspects of timing and history limit a logic-like interpretation of the four input conditions?

---

## **What to read next**

- Detailed synapse mechanisms: [Synapses and inputs](synapses-and-inputs.md)
- Intrinsic dynamics: [Adaptation and firing patterns](adaptation-and-firing-patterns.md)
- Threshold background: [Excitability and threshold](excitability-and-threshold.md)
- Record and analyse: [Recording and export](../user-guide/recording-and-export.md)
