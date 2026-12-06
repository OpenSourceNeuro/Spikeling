# **Adaptation and firing patterns**

This experiment focuses on two closely related ideas:

1. **Spike-frequency adaptation**: firing rate can decrease over time during sustained input.
2. **Firing patterns**: different neurons (and different model parameter sets) produce qualitatively different spike trains under the same stimulation.

Spikeling is ideal for teaching these concepts because you can hold the input constant, change only the neuron **mode**, and observe how the output changes.

Background reading: [Concepts → Adaptation](../user-guide/concepts.md#adaptation-why-firing-slows-down) and [Concepts → Neuron modes](../user-guide/concepts.md#the-neuron-model-izhikevich-dynamics-and-modes).

---

## **Learning goals**

By the end of this experiment, students should be able to:

- describe spike-frequency adaptation and identify it in Vm traces
- quantify adaptation using simple metrics (early vs late firing rate)
- recognise and compare firing patterns across neuron modes
- quantify pulse-history-dependent recovery, latency and subthreshold frequency response with explicit measurement rules
- explain how intrinsic dynamics shape output even under identical input
- distinguish descriptive firing patterns from biological cell-type identification

---

## **What you need**

- Spikeling hardware or **Emulator mode**
- Spikeling GUI
- Recording enabled (recommended)

Signals to display:

- **Vm**
- **Stimulus** (if using step protocols)
- Optional: **Total input current (Itot)**

---

## **General setup (recommended)**

1. Choose a neuron mode and **keep it fixed** for each run.
2. Start with:
   - noise **off**
   - synapses **off**
   - photoreceptor/light input **off**
3. Use either:
   - **DC injection** (hardware current injection pot / patch clamp slider), or
   - a GUI **Step** stimulus routed to **Current**

---

## **Part A — Demonstrate spike-frequency adaptation**

**Question:** Does firing slow during a maintained depolarising input, and does that depend on the intrinsic model parameters? This is a proposed pilot for [NPH-06 — Latency and adaptation](../teaching-hub/modules/neurophysiology.md#nph-06), not a released classroom validation dataset. Allow approximately 60 minutes including analysis, in groups of 2–4.

### Configuration and prediction

| Quantity | Proposed starting configuration |
| --- | --- |
| Backend | Compatible V3 board with GUI, or Neuron Emulator; pilot separately |
| Clamp / neuron type | CC; Tonic Spiking and Spike Frequency Adaptation, separate recordings |
| Direct Patch command | Zero baseline; pilot 8, 10 and 12 a.u. with direct injection |
| Baseline / active / recovery | At least 500 / 1500 / 500 ms of recorded model time |
| Repeats | Three eligible steps per input and preset; retain attempted and excluded counts |
| Noise / other pathways | Enable Noise override at zero; zero photogain and synaptic gains, disconnect external input cables or disable virtual routes, clear virtual drugs, disable custom playback for direct injection |
| Speed | Same supported speed throughout comparable trials; use recorded model time |
| Recorded observations | Main Vm, total CC current, stimulus and trigger when applicable, command current if available, metadata and manual settings log |

The V3 baseline preset table specifies Tonic Spiking $(a,b,c,d)=(0.02,0.20,-65,6)$ and Spike Frequency Adaptation $(0.01,0.20,-65,8)$, both with nominal initial voltage −70 mV. The baseline CC model adds $d$ to recovery variable $u$ on a spike reset; between resets $du/dt=a(bv-u)$. Larger $d$ and smaller positive $a$ can prolong recovery-dependent suppression under maintained drive. Both parameters change between these presets, so this comparison does not isolate either parameter or identify a particular biological conductance. Verify the actual preset and current settings in the selected backend before recording. Use the [Neuron Interface](../user-guide/neuron-interface.md) and [Emulator mode](../user-guide/emulator-mode.md) guides for controls.

### Direct injection: controlled plateau demonstration

1. Establish a quiet CC baseline. Centre the board Patch knob, enable GUI Patch override, set Injected Current to zero; on the emulator enable Patch and set zero. Disable other drives as above. Inspect actual Vm and total current; zero Patch alone does not establish zero total input.
2. In an unrecorded pilot, try +8, +10 and +12 a.u. gradually. Select a safe, repeatable spiking regime without clipping or unstable acquisition. Adjust the common levels if necessary. Predict the early and late spike counts before recording.
3. Record a complete baseline, positive Patch plateau and return to zero. At x0.05, 1500 ms of model time nominally takes 30 s of elapsed time; actual throughput can differ. Observe recorded model-time progression rather than assuming an exact stopwatch conversion. Manual slider changes cannot define sub-millisecond timing. Use the model-time trace to review the actual edges; retain a stable, complete 1500 ms active window beginning at a verified onset, not a cropped segment chosen after seeing the response. Extend recovery until the reference state is reproducible; document the actual interval.
4. Repeat for each level and preset, preserving all attempts. Keep a fixed order or a planned counterbalanced order, and avoid changing preset during a recording. Reapply the same reference conditions after preset changes. Save each run and matching sidecar under a unique name. Return commands to zero before releasing board control ownership or disconnecting.

### Programmed step alternative: more repeatable timing

Use Intensity Steps in Stimulus Generator: one positive level per protocol (or a planned family), 500 ms pre-stimulus and 1500 ms active duration with 500 ms recovery at zero; repeat three loops. Pilot amplitude using the [threshold experiment](excitability-and-threshold.md). Start with a neutral periodic stimulus, load and preview the saved definition, then record before applying playback. On hardware connect compatible Stimulus Output to Current-In with a verified TRS cable, establish electrical zero and enable the intended CC input; on emulator select the main virtual current route only. Keep Patch at zero and other inputs disabled. Never connect two outputs together. Stop playback, restore neutral controls and save. Check the observed duration and delivered command or current, not merely the requested schedule; conditioning and dead zones change the delivered waveform. Use a separate protocol and axis label for this path: a stimulus percentage is not interchangeable with direct Patch a.u. See [Stimulus recipes](stimulus-recipes.md), [Controls and I/O](../user-guide/controls-and-io.md) and [Recording and export](../user-guide/recording-and-export.md).

### Review before analysis

- Verify CC, main Vm, units, monotonically increasing model time, finite samples, actual active duration, stable input and sufficiently quiet recovered baseline. Hardware nominal timestamps cannot establish uninterrupted device sampling. Record any missing telemetry or interrupted playback as a limitation; exclude affected windows.
- In Neuron Data Analysis use Recording to inspect the trace, and Align & Average to review individual steps (or annotate onset and offset manually). For direct injection without recorded command or stimulus edges, use documented settings and visually verified stable total-current plateaux with manual timing; do not relabel total current as a command measurement. Do not treat a cycle-start trigger as the step onset unless the trace confirms it.
- Use the main CC upward voltage-crossing detector with an explicitly chosen threshold (−30 mV is an illustrative start). Check representative crossings against Vm; keep the same detector settings for comparisons. An event time is the recorded crossing time, not necessarily a reset tick. Reject invalid windows rather than calling them silent. See [Spike detection](../data-analysis/spike-detection.md), [Alignment and averaging](../data-analysis/alignment-and-averaging.md) and [Step measurements](../data-analysis/step-measurements.md).

---

## **Part B — Quantify adaptation (simple metrics)**

### Rate windows and adaptation index

For a reviewed 1500 ms active step starting at $t_0$, use fixed half-open windows: early $[t_0,t_0+200)$ ms and late $[t_0+1300,t_0+1500)$ ms. These are proposed pilot settings; for a different protocol declare windows before comparing conditions, avoid overlap, and retain actual durations. Do not count an event at offset as an active event. If either measurement window is incomplete, nonfinite or affected by a gap, its rate is undefined. Retain a valid zero count as zero. For window length $T$ in ms,

$$f=1000N/T\quad\text{Hz},\qquad AI=\frac{f_{\mathrm{early}}-f_{\mathrm{late}}}{f_{\mathrm{early}}}.$$

| Observation | Interpretation of this descriptive index |
| --- | --- |
| Early 30 Hz, late 15 Hz | AI = 0.5; rate decreased |
| Early 20 Hz, late 20 Hz | AI = 0; equal counts in equal windows |
| Early 10 Hz, late 20 Hz | AI = −1; acceleration in these windows |
| Early 20 Hz, late 0 Hz | AI = 1; valid late silence (inspect whether phasic response, block or another regime) |
| Early 0 Hz or either window invalid | AI undefined, not zero; report the individual valid rates |

AI is bounded above by 1 for valid nonnegative rates but has no universal lower bound. It depends on window choice and initial rate; it is not a robust intrinsic constant. Report latency and whole-step rate alongside it. Mean Vm across a spiking window includes spikes and resets; it is not a resting potential or direct measure of adaptation.

### ISIs, reciprocal rate and timing

For consecutive eligible upward crossings $t_i,t_{i+1}$ wholly within one active step and one finite continuous span, $\mathrm{ISI}_i=t_{i+1}-t_i$ in ms and $r_i=1000/\mathrm{ISI}_i$ in Hz. Plot ISIs against within-trial spike interval number or reciprocal rate at the later event. Never create an ISI across trial boundaries, gaps or missing Vm. With fewer than two eligible spikes no ISI is defined; the first spike has no preceding within-step ISI. A reciprocal-ISI mean is not the count-based firing rate. Use first and last complete ISI only when at least three eligible events exist; report both intervals and their locations (for bursting, inspect within-burst versus between-burst intervals separately). First-spike latency is defined only for an eligible responding step and depends on the onset and detector conventions.

Use the Recording or Timing views to review events; export eligible event times and calculate the two window counts explicitly in a separate worksheet or Python. Step Summary's whole-step firing rate is not the early or late spike-count rate. The [Python example](../data-analysis/example-notebooks.md) can provide event times and isolated rectangular steps; its stable-plateau and uniform-grid restrictions may reject conditioned inputs. Use only its accepted, verified steps, or GUI-reviewed manual windows. Do not use a whole-recording preceding ISI as a within-step interval without checking both endpoints.

### Independent numerical teaching reference

The table is a calculation with the baseline Izhikevich equations (no drugs, noise, or synaptic input), Euler step 0.1 ms, initial $v=-70$, $u=bv$, 500 ms at zero current, then a direct 1500 ms current step and 500 ms at zero. Count numerical resets (not sampled voltage crossings), on the integration-update start-time grid. It is not a GUI/firmware capture or production solver test. Different initial states, telemetry, detector definitions and input conditioning can change counts.

| Preset | Direct I (a.u.) | Early count / 200 ms | Late count / 200 ms | Whole-step resets | AI |
| --- | ---: | ---: | ---: | ---: | ---: |
| Tonic Spiking | 8 | 5 | 4 | 32 | 0.200 |
| Tonic Spiking | 10 | 6 | 5 | 40 | 0.167 |
| Tonic Spiking | 12 | 8 | 7 | 49 | 0.125 |
| Spike Frequency Adaptation | 8 | 3 | 2 | 16 | 0.333 |
| Spike Frequency Adaptation | 10 | 4 | 2 | 19 | 0.500 |
| Spike Frequency Adaptation | 12 | 4 | 3 | 23 | 0.250 |

At +10 a.u., this calculation predicts 30 → 25 Hz versus 20 → 10 Hz. The values illustrate both a preset difference and the lack of a necessary monotonic increase of AI with drive. Use the observed recordings, not these predictions, for the practical's results.

!!! warning "Backend parameter discrepancy identified in D7D.2"
    The independent table above uses the **V3 firmware** Spike Frequency Adaptation preset with $b=0.20$. The desktop `neuron_presets.py` at the same reviewed revision specifies $b=0.22$ for that preset. The emulator binding uses this desktop table. With the otherwise identical 1500 ms protocol, independent calculations for the desktop parameter set give early/late reset counts 3/2, 4/3 and 5/3 at 8, 10 and 12 a.u., respectively (AI 0.333, 0.250 and 0.400; total resets 18, 22 and 25). These are not emulator recordings. Keep backend-specific expectations and actual parameters separate until the intended preset definition is agreed and validated. See Part C for the full comparison and source links.

### Student output and pilot acceptance

| Preset / backend / level | Trial ID | Early count / ms | Late count / ms | Whole-step count / ms | First latency (ms) | First / last ISI (ms) | AI or reason undefined |
| --- | --- | --- | --- | --- | --- | --- | --- |
| | | | | | | | |

Report individual points, attempted and eligible trial counts, mean and sample SD of defined per-trial AI (SD undefined for fewer than two), and the number of undefined AI values. Do not substitute AI calculated from pooled rates without declaring that different weighting. Repeated trials of one model are not independent biological replicates. Include traces, window annotations, settings, original recordings and derivative tables. If adaptation is absent, consider the selected preset, effective current, recovery, timing and window sensitivity instead of discarding contrary observations.

| Pilot check | Acceptance evidence |
| --- | --- |
| AD-01 | Quiet baseline, isolated drive and correct control ownership |
| AD-02 | Verified 1500 ms active plateau and full finite early/late windows |
| AD-03 | Fixed event rule; counts, rates and latency agree with reviewed trace |
| AD-04 | AI handles equal rates, acceleration, late silence, early zero and invalid windows as above |
| AD-05 | ISIs do not cross a step boundary or recorded gap |
| AD-06 | Matched levels and windows for two presets; document differing or contrary responses |
| AD-07 | Recording and metadata preserved; emulator and physical pilots recorded separately with versions and deviations |

**Status:** source-reviewed pilot specification and independent baseline-model arithmetic. Actual emulator and board recording acceptance, including reproducibility of the proposed durations and inputs, remains pending. Model adaptation does not identify a particular after-hyperpolarising ion conductance.

Source references: [V3 preset table](https://github.com/OpenSourceNeuro/Spikeling/blob/72d9e07e4717ccd79084392f06b6968ccee2a1bc/Firmware/Spikeling_V3/Izhikevich_parameters.h), [desktop numerical model](https://github.com/OpenSourceNeuro/Spikeling/blob/72d9e07e4717ccd79084392f06b6968ccee2a1bc/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/features/emulator/models.py).

---


## **Part C — Compare firing patterns across neuron modes**

**Question:** Can the same sustained input evoke different temporal patterns of model spikes, and can one parameter set change pattern when the drive changes? This is a proposed 60-minute pilot for [NPH-07 — Atlas of neuronal firing diversity](../teaching-hub/modules/neurophysiology.md#nph-07), in groups of 2–4. The intended output is a labelled atlas of recorded traces, a feature table and a classification rationale, not a biological cell-type diagnosis.

### Preset reference and backend compatibility

The first six V3 preset identifiers are listed below. The desktop preset table uses the same IDs and values for the first five rows. The sixth row has a known parameter discrepancy at the reviewed revision; the emulator's preset selection reads its own table. Do not silently substitute one backend's parameters for the other. The nominal initial voltage is not necessarily the settled baseline voltage.

| Preset ID (zero-based) / label | $a$ | $b$ | $c$ (mV) | $d$ | Initial/reference Vm (mV) |
| --- | ---: | ---: | ---: | ---: | ---: |
| 0 — Tonic Spiking | 0.02 | 0.20 | −65 | 6 | −70 |
| 1 — Phasic Spiking | 0.02 | 0.25 | −65 | 6 | −64 |
| 2 — Tonic Bursting | 0.02 | 0.20 | −50 | 2 | −70 |
| 3 — Phasic Bursting | 0.02 | 0.25 | −55 | 0.05 | −64 |
| 4 — Mixed Mode | 0.02 | 0.20 | −55 | 4 | −70 |
| 5 — Spike Frequency Adaptation (V3) | 0.01 | 0.20 | −65 | 8 | −70 |
| 5 — Spike Frequency Adaptation (emulator) | 0.01 | 0.22 | −65 | 8 | −70 |

A reset nearer the depolarised regime (less negative $c$) can support short intervals after a spike; a small recovery increment $d$ can permit repeated spikes before slower recovery dynamics suppress activity. These are qualitative mechanisms of the reduced model, not universal one-parameter rules or measured Na/K conductances. The preset name describes a potential response under suitable stimulation, not every response at arbitrary drive. Fast spiking is not a named preset in this table; avoid assigning that label from a preset name alone. Some other preset pairs even share identical parameters and initial voltage (e.g. Tonic Spiking and Spike Latency), so their distinguishing experiments require different input histories. The full twenty-mode list is in the source references below; this pilot does not attempt to validate all twenty modes.

### Standard stimulus panel (first pilot)

| Quantity | Proposed configuration |
| --- | --- |
| Backend | Compatible V3 or desktop emulator, separately documented |
| Mode and inputs | CC, GUI Patch override, other input pathways explicitly zero, no virtual drugs, no custom playback |
| Presets | First five in the table; adaptation preset optional with backend-specific parameters |
| Common direct-current levels | +1, +4, +10 a.u.; integer GUI commands, subject to pilot checks |
| Baseline / active / recovery | At least 500 / 500 / 500 ms of recorded model time; extend recovery if reference has not returned |
| Early / late windows | First / last 100 ms of the active window |
| Repeats | Three eligible trials per preset/level; record all attempts and exclusions |

Follow the isolated Patch workflow in Part A: establish a quiet baseline, verify the active preset, hold current at zero, and record a positive plateau followed by recovery. Use the same fixed supported speed and a predeclared order (or counterbalance the order of levels), restore the reference state between trials, and record any residual activity or failure to recover. Reapply presets between independent runs if using that reset policy; do not assume resetting is equivalent to ordinary recovery or that all backends initialise identically. Change presets only between saved recordings. For manual steps annotate the actual onset and offset from the observed trace and logged commands; use a complete 500 ms active measurement window from a verified onset, not a segment selected for its pattern. At x0.05 a 500 ms model interval nominally takes 10 seconds of elapsed time; validate recorded coverage. Select a smaller command or stop the trial if the response clips or acquisition becomes unstable.

For classroom time management, assign different presets to groups and pool only compatible, documented conditions; one pilot group can start with Tonic Spiking, Tonic Bursting and Mixed Mode. An optional programmed intensity-step panel uses the acquisition and review procedures of Part A and [Stimulus recipes](stimulus-recipes.md), with an explicitly different stimulus-percentage axis. Neither an intensity step nor its requested duration establishes an equivalent direct Patch current. Do not use manual knob movement to infer precise onset kinetics. Pilot a finer drive near onset-only activity if the controls and verified command resolution permit; the common integer command panel is not guaranteed to evoke every named pattern. Do not claim a phasic response from a short stimulus that ends before later firing could occur.

### Operational pattern classification

Review complete finite main-CC voltage windows with the fixed upward crossing detector described in [Spike detection](../data-analysis/spike-detection.md). Use a threshold appropriate to all compared waveforms (inspect traces for missed events and false crossings). Review baseline and recovery separately; a late spike after offset is a post-stimulus event, not an active-window event. Do not infer native resets from arbitrary threshold crossings. Report spike count, active-window rate, first latency, last event time, early/late counts, and the complete within-step ISIs. Do not compute an ISI across trial boundaries or a gap. An invalid active window is unclassified, not silent.

For a simple teaching classifier, define a **short-ISI run** as a maximal chain of consecutive eligible events whose neighbouring ISIs are each at most 10 ms. Use a minimum of three events for a candidate burst; split when the next ISI exceeds 10 ms. These parameters are declared before analysis and are not a physiological burst detector. On a 0.1 ms grid compare interval lengths in integer ticks if the grid has been verified, or use a declared numerical tolerance at equality. Do not bridge a missing span. Report the size and time span of each qualifying run, number of such runs, separating ISIs, and fraction of events in qualifying runs (undefined for zero spikes). Mark runs touching the active-window limits as potentially censored when a full 10 ms quiet flank is not observed. Burst duration is last minus first event time, not the length of the stimulus. A long continuous high-rate sequence can be one qualifying run without being a discrete burst. Evidence of intervening quiescence and the Vm trace is necessary for a burst interpretation. Repeat the analysis with 5 and 15 ms cutoffs as a sensitivity check, not to choose the cutoff that best matches the preset label.

| Descriptive pattern | Evidence within a valid 500 ms window |
| --- | --- |
| Silent | No detected active events |
| Onset-only single / few spikes | Events confined to the first 100 ms, none in the remaining 400 ms; report actual count |
| Onset-only cluster | One qualifying short-ISI run confined to the first 100 ms and no later events; inspect whether a discrete burst is supported |
| Sustained spiking | Repeated events across the plateau, including the final 100 ms; absence of late events alone does not establish phasic firing (slow or irregular firing is possible) |
| Recurrent bursting candidate | Multiple qualifying runs separated by longer ISIs and visible quieter intervals; distinguish sustained dense firing |
| Mixed pattern candidate | Onset cluster followed by later isolated spikes, with no second qualifying run in this window |
| Ambiguous / other | Report actual event times, ISIs and trace evidence rather than force a class |

These categories describe the tested window and may overlap (e.g. recurrent bursts with sustained activity). Report both timing and clustering features instead of applying an arbitrary mutually exclusive biological label. Verify candidate bursts visually; an onset-only pattern is not proof of intrinsic phasic excitability, since adaptation, input failure or another mechanism may cause late silence. Use the same axes and plot limits when comparing Vm; show actual current and time. The GUI's Timing view and the [D6 Python electrophysiology example](../data-analysis/example-notebooks.md) can supply eligible event times; apply the explicit short-ISI grouping in a worksheet or external analysis. The current GUI does not automatically implement this proposed burst classifier.

### Independent baseline-model teaching reference

For the five matched presets, the following calculations use baseline Izhikevich Euler updates with dt = 0.1 ms, initial $v=v_{\mathrm{rest}}$, $u=bv$, 500 ms at zero, a 500 ms direct-current plateau and 500 ms recovery. Numerical resets are counted on the integration-update start-time grid, not the recorded upward-crossing rule. No noise, synapses, optical input or pharmacology are included. These are independent model calculations, not production solver regression or GUI/board recordings. Columns show active reset count and number of qualifying short-ISI runs (N / K, 10 ms cutoff, minimum three resets).

| Preset | +1 a.u. N / K | +4 a.u. N / K | +10 a.u. N / K |
| --- | ---: | ---: | ---: |
| Tonic Spiking | 0 / 0 | 4 / 0 | 14 / 0 |
| Phasic Spiking | 5 / 0 | 10 / 0 | 19 / 0 |
| Tonic Bursting | 0 / 0 | 13 / 4 | 45 / 9 |
| Phasic Bursting | 30 / 4 | 101 / 1 | 193 / 1 |
| Mixed Mode | 0 / 0 | 5 / 0 | 18 / 1 |

At +10 a.u. Tonic Bursting produces nine qualifying runs separated by longer intervals, while Mixed Mode produces one initial three-reset cluster and later isolated resets. At +4 a.u. Phasic Bursting produces a long dense run of 101 resets, not necessarily one meaningful burst. The same independent equations at +0.5 a.u. predict one onset reset for Phasic Spiking (20.2 ms) and six onset resets for Phasic Bursting (20.2–43.8 ms), with no later active events. This fractional input is an offline illustration; it is not prescribed as an available integer Patch control setting. It shows why the original phasic preset labels cannot be validated with a single common integer drive. Do not assume that a scheduled percentage stimulus can deliver precisely this input. Compare actual recordings against qualitative hypotheses, and report contrary results without discarding them.

### Student output and pilot checks

| Backend / version / preset / level | Trial ID and status | N / rate (Hz) | First / last event (ms) | Early / late count | Qualifying runs / sizes | Fraction in runs | Pattern evidence / ambiguity |
| --- | --- | --- | --- | --- | --- | --- | --- |
| | | | | | | | |

Produce the trace atlas with matching scales, stimulus annotations, recorded model time, input units, parameters, event criterion, grouping rule and all eligible/attempted trial counts. Preserve raw files, metadata and derivative event/feature tables. Retain the individual trial patterns and describe variability; a mean Vm trace or mean spike count can conceal clustering. Relate the observations to model dynamics rather than infer the identity, transmitter or morphology of a real neuron.

| Pilot check | Acceptance evidence |
| --- | --- |
| FP-01 | Verified preset/backend parameters, CC, isolated input and recovered baseline |
| FP-02 | Complete active window with fixed onset/offset rule and inspected detections |
| FP-03 | Valid silence distinguished from missing or invalid data; within-step ISIs only |
| FP-04 | Known short-ISI chains grouped at 10 ms inclusive; a longer interval splits; no bridging gaps |
| FP-05 | Dense continuous train not labelled a discrete burst solely from run count; boundary censoring noted |
| FP-06 | Common levels and measurement settings across presets; nonmatching responses retained; cutoff sensitivity reported |
| FP-07 | Atlas, event table and provenance saved; actual emulator and physical pilots evaluated separately |

**Status:** source-reviewed pilot with independent numerical references. Actual data acquisition, waveform detection and classroom use have not been accepted. The preset-table discrepancy is a software-maintenance candidate; no model parameters have been modified here.

Source references: [V3 preset table](https://github.com/OpenSourceNeuro/Spikeling/blob/72d9e07e4717ccd79084392f06b6968ccee2a1bc/Firmware/Spikeling_V3/Izhikevich_parameters.h), [desktop preset table](https://github.com/OpenSourceNeuro/Spikeling/blob/72d9e07e4717ccd79084392f06b6968ccee2a1bc/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/neuron_presets.py), [desktop preset binding](https://github.com/OpenSourceNeuro/Spikeling/blob/72d9e07e4717ccd79084392f06b6968ccee2a1bc/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/features/emulator/controls.py), [desktop numerical model](https://github.com/OpenSourceNeuro/Spikeling/blob/72d9e07e4717ccd79084392f06b6968ccee2a1bc/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/features/emulator/models.py).

---

## **Part D — Input dependence: adaptation changes with drive**

**Concept:** adaptation depends on drive, initial state and the selected measurement windows; it need not increase with drive.

### Steps
1. Select one mode.
2. Run **three step amplitudes** (low, medium, high) that all produce spiking.
3. Compute AI for each.

### Expected observation
- compare individual AI values at matched durations; increasing, decreasing or non-monotonic relationships are possible.
- some modes show minimal adaptation across amplitudes.

---

## Part E — Paired-pulse recovery and operational refractoriness

**Question:** How does the response to a second, identical input depend on recent spiking? This is a proposed pilot for [NPH-05 — Refractory and recovery behaviour](../teaching-hub/modules/neurophysiology.md#nph-05). Allow approximately 60 minutes including analysis; use fewer gap conditions per group if acquisition is slow, then combine only compatible observations.

### Protocol and acquisition

| Quantity | Proposed starting configuration |
| --- | --- |
| Model | CC, Tonic Spiking; optionally repeat with the backend-specific adaptation preset |
| Input | Two equal positive intensity steps, each 10 ms; first pilot one isolated pulse |
| Pulse level | Pilot approximately +17% and adjust using the actual delivered drive until a single reliable during-pulse spike is obtained |
| Inter-pulse gap | 5, 10, 20, 50, 100, 200 and 500 ms; onset-to-onset interval = gap + 10 ms |
| Reference and recovery | At least 500 ms before and after each pair, extend if the model has not returned to its reproducible reference state |
| Repetitions | Aim for five eligible pairs per gap; retain all attempted pairs and exclusion reasons |
| Other controls | Fixed speed; Noise override zero; photogain and synaptic gains zero, virtual drugs cleared; Patch bias fixed at zero; STP and release probability disabled |

1. Establish CC and the reference condition as in Parts A and C. Centre the physical Patch knob before enabling its override. For a V3 board connect only a verified compatible Stimulus Output to Current-In TRS loopback; let neutral input establish its reference. For the emulator enable the main direct-current route and disable light and auxiliary routes. Do not join outputs or attach biological tissue.
2. In Stimulus Generator use the intensity **Steps** mode (not voltage steps): count 2, first level chosen in the pilot, increment 0, on-duration 10 ms, off/gap duration set for the condition, all pre/between/post levels 0%, pre/post durations 500 ms. Verify the preview shows two pulses. Save a separate protocol for each gap; preserve the generated step markers. Record the actual full cycle, including any additional final gap generated by the selected version. For the isolated control use count 1 with the same level and width.
3. Pilot the single pulse first. A 10 ms rectangular numerical current of +8 a.u. evokes one reset in the independent calculation below; this does not establish a corresponding physical stimulus percentage. Adjust amplitude or, if necessary, pulse width for the actual backend, keeping the final width constant across all paired trials. Establish a quiet baseline, a reliable one-spike conditioning response and no ongoing activity before the second pulse. Record the selected level, width and single-pulse response. If the stimulus cannot be delivered or resolved reliably at short durations, lengthen the pulse/gaps or limit that part of the exercise to an explicitly numerical demonstration. Do not force a matching result.
4. Load each saved protocol, record before playback, request the chosen number of loops and preserve a separate recording/sidecar for each condition. Keep the same pulse settings across gaps; order gaps deliberately or counterbalance their order. After playback confirm recovery and restore neutral stimulus settings. Do not infer onset precision from a manual slider change or a wall-clock timer.
5. Reopen the recording in Neuron Data Analysis. Inspect scheduled markers, observed stimulus, total current, Vm and available command-current data. Review both edges of both pulses in Align & Average using the individual-step workflow. Scheduled levels/widths are requests, and board telemetry can miss events even with a nominally regular time column. Verify pulse separation and command delivery; reject an overlapping, truncated, unresolved or otherwise invalid pair. Preserve the observed timing and the original protocol separately. See [Alignment and averaging](../data-analysis/alignment-and-averaging.md) and [Recording formats](../data-analysis/csv-format.md).

### Measurement and interpretation

For each pulse with reviewed onset $t_j$ and offset $o_j$, count main-neuron spike candidates in $[t_j,o_j)$ using a fixed, inspected CC voltage detector (see [Spike detection](../data-analysis/spike-detection.md)). Use the same threshold for the comparable conditions. A spike exactly at offset belongs outside that active window. Report latency from the reviewed onset to the first detected event, not to the subsequent voltage peak. Do not pair events across gaps or assume the second pulse caused a spike already initiated by the first. Inspect the complete between-pulse trace and use the single-pulse control to assess delayed responses.

- Define a qualifying conditioning trial before inspecting results: valid continuous pair and reference/recovery support, one spike during pulse 1, no between-pulse spike and quiet baseline. Report invalid pairs separately from valid pairs without the required conditioning response.
- Within qualifying pairs, define second-pulse response fraction $p_2=k_2/n_q$, where $n_q$ is the number of qualifying pairs and $k_2$ is the number with one or more detected active-window spikes during pulse 2. With no qualifying pairs the fraction is undefined. Retain the second count and conditional first-spike latency per trial; a valid silent pulse has count zero and latency undefined.
- Report spikes after pulse 2 separately, e.g. in a fixed 20 ms post-pulse window. They may reflect delayed excitation or residual state and are not automatically responses caused by pulse 2. An event at the offset is a post-pulse event, not a during-pulse event.
- Plot $p_2$ and the latency distribution versus verified onset-to-onset interval or gap (label which). Report the denominator at every gap. An optional descriptive recovery criterion is the first tested gap with all five qualifying pairs responding, if longer tested gaps also meet that criterion. A nonmonotonic sequence or an unresolved interval does not establish a unique threshold. This finite-width, finite-amplitude criterion is not a measurement of absolute refractoriness or of an ion-channel time constant.

The Compare paired-pulse workflow described in [Comparative experimental analysis](../data-analysis/comparative-analysis.md) can help inspect repeated inputs and voltage/current response metrics, but it does not automatically implement this intrinsic-spike conditional recovery estimator. Use reviewed sweep and event tables to calculate the fractions and latency summaries, explicitly preserving pairs. A postsynaptic paired-pulse ratio is a different measurement and is not required here.

### Independent numerical reference (not a delivered stimulus calibration)

Integrate the baseline Izhikevich update with $dt=0.1$ ms, Tonic Spiking parameters $(0.02,0.20,-65,6)$, initial $v=-70$, $u=bv$, 500 ms at zero drive, then two exact rectangular +8 a.u., 10 ms inputs separated by the gap at zero drive. After each update, apply the numerical +30 mV reset and the lower voltage limit −110 mV. Count reset ticks using the zero-based model-step timestamp (first tick of the first pulse at relative time zero). The first reset is at 4.3 ms for every gap. The following predictions use ideal rectangular model drive, not hardware playback or the emulator's conditioned stimulus path.

| Gap (ms) | Onset-to-onset (ms) | Resets in second pulse | First second-pulse latency (ms) |
| ---: | ---: | ---: | ---: |
| 5 | 15 | 0 | Undefined |
| 10 | 20 | 0 | Undefined |
| 20 | 30 | 1 | 8.2 |
| 50 | 60 | 1 | 5.6 |
| 100 | 110 | 1 | 4.6 |
| 200 | 210 | 1 | 4.3 |
| 500 | 510 | 1 | 4.3 |

At the 10 ms gap the calculation gives a reset 11.0 ms after the second onset (1.0 ms after its offset). This illustrates why an explicit event window matters. The 20 ms gap is only the first responding gap in this particular deterministic calculation; it is not a general refractory period. Reset times and sampled voltage-detector crossings need not coincide, and an endpoint timestamp convention can shift reported times by one tick. Record actual observed latencies rather than substituting these predictions.

## Part F — Latency, temporal integration and rebound

Use separate CC recordings, the isolation and timing controls above, and the response rules in [Excitability and threshold](excitability-and-threshold.md). These are optional follow-on stations; pilot the selected input before class.

| Investigation | Proposed stimulus and control | Measurement |
| --- | --- | --- |
| Input-dependent latency | Tonic Spiking or Spike Latency; three or more verified suprathreshold 20 ms pulses at different amplitudes, identical 500 ms reference/recovery; include a silent level | First active-window spike latency; response fraction and count; silent latency undefined |
| Temporal integration | Integrator or another quiet preset; two equal 10 ms pulses independently verified subthreshold, gap series 5–100 ms; include both isolated pulses and no-probe condition | Pair response fraction, first-spike time relative to each onset and intervening Vm; distinguish events before/during/after the second pulse |
| Rebound | Rebound Spike or Rebound Burst; 100 ms negative step followed by at least 500 ms at zero, test modest negative levels gradually; include a no-step control and verify quiet pre-step and late recovery | During-step and post-offset counts, rebound latency from offset, minimum Vm; inspect for voltage clipping or spontaneous activity |

For rebound begin with a small negative Patch change to verify polarity; use programmed negative electrical/current stimuli for timing. The hardware needs the compatible loopback, not optical stimulation (negative light is not a negative current command). For integration, a first pulse with no active-window event may still produce a delayed spike; check the isolated-pulse response over the complete pair horizon before declaring the pair necessary for firing. A paired event does not prove a specific synaptic summation mechanism. For a matched latency experiment, compare recordings with the same event definition, actual delivery and state history, not just their requested stimulus amplitude.

The reviewed preset tables deliberately share parameters: Tonic Spiking and Spike Latency; Class1 and Integrator; Rebound Spike and Threshold Variability. Their names alone cannot determine a unique response without the relevant stimulus and state history. Under the same baseline numerical equations, identical initial state, parameters and input produce identical output. See the [firmware preset table](https://github.com/OpenSourceNeuro/Spikeling/blob/72d9e07e4717ccd79084392f06b6968ccee2a1bc/Firmware/Spikeling_V3/Izhikevich_parameters.h) and [desktop table](https://github.com/OpenSourceNeuro/Spikeling/blob/72d9e07e4717ccd79084392f06b6968ccee2a1bc/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/neuron_presets.py). A separate independent calculation with Rebound Spike $(0.03,0.25,-60,4)$, initial voltage −64 mV, 500 ms zero baseline and a rectangular −5 a.u. step for 100 ms predicts a reset 10.6 ms after release; the −1 a.u. condition has no rebound reset in 500 ms of recovery. These idealised drives are not prescribed stimulus percentages.

## Part G — Subthreshold frequency response and resonance

**Question:** Does the small-signal membrane voltage response depend on input frequency? Compare Tonic Spiking with Resonator at fixed, quiet operating points, without invoking spikes. Do not infer resonance solely from a large voltage excursion, a chirp preview or a single suprathreshold response.

1. Pilot a quiet baseline (CC, noise zero, other routes disabled, drugs cleared). In Stimulus Generator choose Sine Wave; use one frequency per file, e.g. 2, 5, 10, 20, 40 and 80 Hz in model time. Use at least four complete periods, with the first two treated as settling, and a pre/post baseline sufficient for the actual model. Choose a small modulation about a fixed mean level and verify the preview and delivered current. Keep the same baseline/mean drive and amplitude across frequencies. A small stimulus percentage centred at zero can be entirely inside the Current-In dead zone; a nonzero bias may alter the operating point. Pilot a small usable modulation at a quiet bias; if no suitable spike-free, measurable waveform is possible, use the independent calculation below or report the practical as unsupported for that configuration. Do not silently substitute stimulus percentage for a current measurement. Verify that returning to the baseline also returns the other input contributions to their prior values.
2. Record separate runs at each frequency with a constant acquisition speed and the same settings. Select the last two full periods of each active block (or a declared longer integer-period interval). Reject windows containing spikes, clipping, incomplete cycles, gap/invalid samples or insufficient support; retain the reason. Examine actual input and voltage traces on the model-time axis. Do not equate physical LED flicker or wall-clock timing with model-time frequency. A strongly rectified or attenuated current waveform is not a controlled small-signal sinusoid; report it as such rather than interpreting a peak as intrinsic resonance.
3. On the common valid window, fit each signal with $x(t)=x_0+A\sin(2\pi ft/1000)+B\cos(2\pi ft/1000)$, using $t$ in ms and $f$ in Hz. Fundamental amplitude is $\sqrt{A^2+B^2}$. Fit both observed total CC current (only when other contributions are demonstrably zero and bias fixed) and Vm. Report the fit residual and actual input amplitude. Compute the descriptive voltage/current gain $G(f)=A_{Vm}/A_I$ in mV/a.u. only when $A_I$ is resolved above a declared measurement floor, the delivered waveform is acceptably sinusoidal and the operating point and modulation are comparable. Otherwise retain voltage response versus the actual stimulus as a different, uncalibrated analysis. Report phase only with a documented common timebase and phase convention; this is not a measurement of physical impedance in MΩ. The GUI is not claimed to implement this fit or a resonance detector.
4. Plot gain versus frequency and repeat with a second smaller resolved modulation where feasible; verify the result is not dominated by nonlinear distortion or drift. A maximum at a tested frequency is a descriptive maximum over those frequencies, not proof of an exact resonant frequency. For a continuous chirp, transient/state-history effects can make the instantaneous response different from independent settled sine trials.

### Independent numerical frequency-response illustration

The baseline equations were also evaluated with ideal sinusoidal current $I(t)=0.1\sin(2\pi ft/1000)$ a.u., no bias, 500 ms quiet preparation, four periods per frequency and least-squares sine/cosine amplitudes on the last two periods. Parameters for Resonator are $(0.10,0.26,-60,-1)$ with initial −62 mV. All twelve model-frequency runs were spike-free. Rounded gains (mV/a.u.) are:

| Frequency (Hz) | Tonic Spiking | Resonator |
| ---: | ---: | ---: |
| 2 | 1.34 | 3.92 |
| 5 | 1.51 | 4.19 |
| 10 | 1.62 | 5.24 |
| 20 | 1.63 | 10.71 |
| 40 | 1.55 | 5.97 |
| 80 | 1.30 | 2.25 |

These are ideal-drive numerical references; the 0.1 a.u. sinusoid is not assumed deliverable with the integer-percentage waveform and Current-In dead zone. The calculation illustrates a frequency-dependent gain maximum near 20 Hz among the sampled points for this operating point, not measured hardware resonance or a universal optimum. The independent computation uses the numerical CC update, not the production stimulus generator, recording path or biological channel currents.

### Student output and pilot acceptance (Parts E–G)

| Backend / version / protocol | Trial ID / status | Actual level and units | Onsets / offsets / gap (ms) | Counts and latency (ms) | Frequency / amplitude / gain if relevant | Notes / exclusions |
| --- | --- | --- | --- | --- | --- | --- |
| | | | | | | |

Save original recordings, matching sidecars, stimulus CSVs and settings; export or preserve reviewed trial/event tables and derived results separately. Record the response window, event criterion, eligible/attempted counts, gap definition and all deviations. Keep individual traces; a mean trace may hide a missed second response or a burst. For pairs report conditioning failures and delayed events; for resonance report usable input amplitude and fit limitations. Compare backend-specific preset parameters, particularly the discrepancy in Part C.

| Pilot check | Acceptance evidence |
| --- | --- |
| RD-01 | Verified compatible backend, correct CC preset and isolated inputs; single-pulse and no-pulse controls acquired |
| RD-02 | Both pulses delivered and reviewed on a valid model-time axis; gap and onset-to-onset definitions retained; unresolved or interrupted trials excluded |
| RD-03 | Conditioning response, second response and post-pulse event are distinguished; offset events not counted as active; zero eligible pairs and silent latency undefined |
| RD-04 | Recovery curve includes all qualifying and attempted counts; no unsupported claim of absolute refractory duration |
| RD-05 | Rebound and integration controls distinguish delayed, spontaneous and pulse-associated events; pulse polarity and timing verified |
| RD-06 | Frequency response uses spike-free complete windows, resolved measured input and comparable bias; otherwise flagged as unsupported or numerical only |
| RD-07 | Actual backend recordings and derived results preserved; independent numerical predictions labelled separately; instructor checks hardware and emulator pilots independently |

**Status:** source-reviewed pilot; independent numerical predictions checked, production emulator/firmware and classroom acquisitions not accepted. The procedures use existing acquisition and analysis features, with manual calculations where necessary. No new GUI features, calibrated current measurements or biological refractory-period claims are implied. Relevant sources: [baseline desktop model](https://github.com/OpenSourceNeuro/Spikeling/blob/72d9e07e4717ccd79084392f06b6968ccee2a1bc/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/features/emulator/models.py), [stimulus generator waveform implementation](https://github.com/OpenSourceNeuro/Spikeling/blob/72d9e07e4717ccd79084392f06b6968ccee2a1bc/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/features/stimulus_generator/waveforms.py), [emulator operation and current mapping](../user-guide/emulator-mode.md), [hardware controls](../user-guide/controls-and-io.md).

---

## **Discussion prompts (for lab report)**

- Why might adaptation be useful biologically?
- How can two neurons with the same threshold have different firing patterns?
- Which observed features resemble published firing patterns, and why is this insufficient to identify a biological cell type?
- How would adaptation affect information transmission over time?
- Why can the operational recovery gap change when pulse amplitude, pulse width or the response window changes?
- How might stimulus conditioning or a dead zone mimic a frequency-dependent neuronal response?

---

## **Extensions (optional)**

- **Inter-spike interval (ISI) plots:** plot ISI vs spike number.
- **Reciprocal-ISI rate:** \( f_i = 1000/\mathrm{ISI}_i \) Hz for ISI in ms; use complete within-trial intervals.
- **Spike-triggered averages:** align Vm around spikes.
- **Burst metrics:** use the explicitly defined short-ISI grouping and limitations in Part C; report observed inter-run intervals and censoring.

---

## **What to read next**

- If you want the “why” of spikes and threshold: [Excitability and threshold](excitability-and-threshold.md)
- For synaptic interaction and E/I balance: [Synapses and inputs](synapses-and-inputs.md)
- For coupling two devices: [Network with two units](network-two-units.md)
- For data export and analysis: [Recording and export](../user-guide/recording-and-export.md)
