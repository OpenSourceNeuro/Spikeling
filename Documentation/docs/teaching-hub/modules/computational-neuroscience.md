# Computational neuroscience

!!! info "Curriculum status"
    CMP-01–09 are source-reviewed teaching designs with independent executable or calculated numerical references. Board/emulator acquisitions, teaching logistics and release-ready resources still require local pilots.

[Return to the module catalogue](index.md)


**Family source cluster:** \[T1 Chs.1,3–10; T5 Chs.5–8; T6; P1; O1; G2–G5\]

## Shared preparation and comparison rules

Complete [FND-02](foundations.md#fnd-02), [FND-04](foundations.md#fnd-04) and [EPH-04](electrophysiology.md#eph-04) before interpreting acquired time-dependent quantities. Read [model concepts](../../user-guide/concepts.md), [recording format](../../data-analysis/csv-format.md) and [adaptation and firing patterns](../../experiments/adaptation-and-firing-patterns.md). Use [experimental acceptance](../experimental-acceptance.md) to record source, numerical, production, acquisition and classroom evidence separately.

The independent calculation below is a deterministic baseline CC model, not the complete production firmware, pharmacology-aware model, VC circuit or emulator. Keep noise, optical and synaptic pathways off and drugs cleared when making a comparison. Document backend, source revision, preset ID, parameters including initial/reference voltage, actual delivered drive, numerical interval, model-time convention, controls, initialisation/history and observation windows. An intensity percentage is not a direct CC current in a.u.; use verified input evidence. Board speed changes requested wall-time pacing, not the numerical step. Do not equate solver resets, voltage-crossing events, digital flags or display markers. The ordinary electrophysiology CSV does not export recovery state $u$; an independently calculated $u$ is a prediction, not a measured channel. If installed firmware, timing or input history cannot be matched, report a qualitative comparison or mark numerical agreement not assessable. A computer with Python is sufficient for the reference; Jupyter and plotting are useful but no released notebook or fallback recording is implied.

## CMP-01 — The Izhikevich equations as an executable model { #cmp-01 }

| **Teaching intent** | Translate continuous equations into a discrete model, expose reset conventions and distinguish internal states from observed signals. |
| --- | --- |
| **Audience / prerequisites** | Undergraduate computational neuroscience; FND-02, FND-04; EPH-04 for acquired timing. |
| **Logistics** | 60 min; 1–3 learners; Python (Jupyter optional), GUI; zero or one compatible board; USB data cable if used. Instructor prepares the executable example and an optional locally checked recording. |
| **Mode / stages** | Simulation comparison; stages 1–3, 6–11. |
| **Spikeling relationship** | 2 — Direct board + GUI; 8 — External computational comparison. |

**Learning outcomes.** By the end, learners can:

- Identify the nonlinear voltage term, recovery feedback, input and two reset assignments; label voltage, model time and legacy current units correctly.
- Implement the sequential Euler update with explicit initial conditions, reset event and lower voltage bound, and verify one step by arithmetic.
- Generate a deterministic reference trace, retain internal $v,u$ and a separate reset flag, and calculate reset count and model-time rate over a declared window.
- Compare a reference trace with an isolated CC recording using matched input and preset where available; distinguish representation differences, unknown initial state and missing timing evidence from actual solver discrepancies.

**Instructor preparation.** Use the [V3 CC helper](https://github.com/OpenSourceNeuro/Spikeling/blob/dev_max/Firmware/Spikeling_V3/CurrentClamp_functions.h), [V3 preset table](https://github.com/OpenSourceNeuro/Spikeling/blob/dev_max/Firmware/Spikeling_V3/Izhikevich_parameters.h) and [desktop models](https://github.com/OpenSourceNeuro/Spikeling/blob/dev_max/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/features/emulator/models.py). Record the installed revision rather than assume the development branch is the release. The source-reviewed baseline step is 0.1 model ms, reset peak +30 mV, lower state bound -110 mV. Select Tonic Spiking, $(a,b,c,d)=(0.02,0.20,-65,6)$, initial $v=-70$ mV and $u=bv$. Follow [Lab 0 and Lab 1](../../experiments/patch-clamp-style-labs.md) for controlled CC acquisition, with a quiet reference and isolated Patch drive. A manual step's exact onset and initial $u$ may be unknown; do not force a pointwise overlay or claim firmware regression acceptance. Record actual drive and preset, use a fixed supported speed and preserve the CSV and metadata.

Between resets the reference is

$$
\dot v=0.04v^2+5v+140-u+I,\qquad \dot u=a(bv-u).
$$

With $h=\Delta t$, the sequential update is

$$
v^*=v_k+h(0.04v_k^2+5v_k+140-u_k+I_k),\qquad
u^*=u_k+ha(bv^*-u_k).
$$

Record the event $v^*\ge 30$ **before** reset; on that event set $v^*=c$ and $u^*\leftarrow u^*+d$. Then set $v_{k+1}=\max(-110,v^*)$, $u_{k+1}=u^*$. This is not a simultaneous Euler update using the old voltage in both equations, nor a conductance model. The numerical criterion at +30 mV is not a fixed physiological initiation threshold.

**Executable teaching reference (Python standard library).** Paste into a fresh Python file or notebook cell. Each tuple contains tick-start time, input, post-update internal voltage, post-update recovery and numerical reset flag. The tick label describes the input interval; the state is at its end. If plotting states at endpoints, shift the state time coordinate by one step, not the input onset. This convention matches the tick-start reset counts in the D7 independent calculations.

```python
from math import isfinite

BASE = (0.02, 0.20, -65.0, 6.0, -70.0)


def step(v, u, current, p, dt):
    a, b, c, d, _ = p
    vn = v + dt * (0.04*v*v + 5*v + 140 - u + current)
    un = u + dt*a*(b*vn - u)
    if not (isfinite(vn) and isfinite(un)):
        raise ArithmeticError("nonfinite model state")
    reset = vn >= 30.0
    if reset:
        vn, un = c, un + d
    return max(-110.0, vn), un, reset


def run(p=BASE, level=10.0, dt=0.1):
    # 500 ms reference, 1500 ms active, 500 ms recovery.
    if not isfinite(dt) or dt <= 0:
        raise ValueError("choose a finite positive step")
    edges = [round(t/dt) for t in (500, 2000, 2500)]
    if any(abs(k*dt-t) > 1e-8
                      for k, t in zip(edges, (500, 2000, 2500))):
        raise ValueError("choose a positive step dividing all boundaries")
    v = p[4]
    u = p[1]*v
    rows = []
    for k in range(edges[2]):
        current = level if edges[0] <= k < edges[1] else 0.0
        v, u, reset = step(v, u, current, p, dt)
        rows.append((k*dt, current, v, u, reset))
    return rows


def count(rows, lo, hi):
    return sum(int(reset) for t, _, _, _, reset in rows if lo <= t < hi)


# Isolated arithmetic check; not the first active tick after settling.
v, u, reset = step(-70.0, -14.0, 10.0, BASE, 0.1)
assert abs(v - (-69.0)) < 1e-10
assert abs(u - (-13.9996)) < 1e-10 and not reset
trace = run()
assert len(trace) == 25000
assert count(trace, 500, 2000) == 40
print(count(trace, 500, 700), count(trace, 1800, 2000))
# Expected early / late reset counts: 6 / 5.
```

The input is an exact rectangular numerical current; it is not an exported board waveform or a stimulus percentage. For the check at $v=-70,u=-14,I=10$, the voltage derivative is zero plus the input 10, hence $v^*=-69$ and $u^*=-13.9996$. Check a reset case separately: with $(v,u)=(29,-14)$, $I=10$ and the same step, the updated voltage exceeds +30, so the returned internal voltage is -65 and the event is true. Do not calculate $u^*$ from the reset voltage.

!!! important "Event representation differs across paths"
    In the reviewed V3 conventional helper, the returned flag is the pre-reset threshold event. The conventional desktop `izhikevich` helper instead returns a flag from `v >= -30` after reset; with $c=-65$ the reset tick can be false while earlier samples are true. The main pharmacology-aware solver has a separate verified event rule. The renderer and presynaptic rising-edge handling are additional stages. This source difference does not prove a measured rate discrepancy or a difference in internal baseline trajectories. Compare numerical resets with numerical resets, and reviewed recorded crossings with an explicitly matched observable definition. Do not equate the toy trace's reset flag with exported flags or simply replace every reset voltage by +30 without specifying a rendering rule.

**Activity roadmap (60 min; proposed).**

| Time | Learner task | Evidence |
| --- | --- | --- |
| 0–10 min | Annotate the equations and predict the effect of positive drive. | Variable and unit dictionary. |
| 10–25 min | Execute the reference, verify one step and reset order; inspect internal $v,u$. | Code, arithmetic checks and reset markers. |
| 25–40 min | Inspect the 500/1500/500 ms protocol; count resets and plot input and states. Optional verified board/emulator CC acquisition or local exemplar. | Trace with labelled interval convention and source. |
| 40–50 min | Compare eligible active windows, whole-step rate and qualitative waveform. Optional change $h$ to 0.05 ms in independent code only. | Matched-feature table or explicit reason not comparable. |
| 50–60 min | Explain why states and displayed spikes differ; save the analysis. | Model–measurement critique and reproducible settings. |

**Measurement and assessment.** Use half-open active interval [500, 2000) ms for the numerical reference, with rate $1000N/T$ Hz. Forty resets in 1500 ms gives 26.667 Hz. Report valid zeros separately from invalid windows. In acquired data use the [spike detection](../../data-analysis/spike-detection.md) rule, verify crossings against the trace, retain source timebase and gap limitations, and use actual command/plateau evidence. Do not interpolate across gaps or shift traces to manufacture agreement. If comparing time steps, keep initial state and physical model durations constant, inspect rates and event times; finer integration is not experimental validation. Preserve model parameters, code, output and optional original recording/sidecar. Ask learners to explain why old-$v$ recovery updates, reset markers, unknown $u$ and timebase loss can change the comparison. No production code is changed.

**Sources / connections / priority.** Sources: \[T1 Chs.1,3–10; T5 Chs.5–8; T6; P1; O1; G2–G5\]. Natural follow-ons: CMP-02, CMP-04. Development priority: Core module. Boundary: Equation variables are phenomenological and not one-to-one ion-channel states.

## CMP-02 — Meaning of a, b, c and d { #cmp-02 }

| **Teaching intent** | Investigate local changes in the reduced model while controlling the input, initialization and other parameters. |
| --- | --- |
| **Audience / prerequisites** | Undergraduate; CMP-01, DAT-05. |
| **Logistics** | 60 min; 1–3 learners; Python/Jupyter, optional GUI and one compatible board for preset comparisons. No prepared data required for the numerical activity. |
| **Mode / stages** | Board + simulation; stages 1–3, 6–11. |
| **Spikeling relationship** | 2 — Direct board + GUI; 3 — Hybrid board + Jupyter; 8 — External computational comparison. |

**Learning outcomes.** Explain the role of each parameter in the update; predict and test one-at-a-time parameter changes with a common input protocol; quantify rate, latency, adaptation and reset effects; explain dependence on initialisation, drive and parameter interactions rather than assign molecular identities.

**Instructor preparation.** Reuse the executable reference from CMP-01 and the protocol in [Adaptation and firing patterns](../../experiments/adaptation-and-firing-patterns.md). Start with Tonic Spiking and independently vary one parameter in each numerical run. Use the same initial reference voltage -70 mV, set $u_0=bv_0$ for every run, and apply the same 500/1500/500 ms protocol at +10 a.u. Changing $b$ therefore also changes the initial recovery state; document this policy. The 500 ms preparation may not produce an identical equilibrium or quiet reference for every variant. Inspect it, report deviations, and avoid treating the selected preparation as universal steady state. Use fixed step 0.1 ms. The GUI preset selector changes a parameter set, not just one parameter; do one-at-a-time exploration externally unless the installed version has verified custom controls for the parameter of interest. Do not change production tables to run a classroom exercise.

| Parameter | Local comparison (reference → test) | Prediction to examine, not a universal rule |
| --- | --- | --- |
| $a$ | 0.02 → 0.01 | With positive $a$, smaller $a$ slows recovery at fixed voltage; sustained firing and adaptation may change. |
| $b$ | 0.20 → 0.22 | Changes the voltage-dependent recovery target and subthreshold dynamics; sign of rate change depends on state. |
| $c$ | -65 → -55 mV | Changes the internal post-reset voltage and subsequent distance to another reset; may favour short intervals. |
| $d$ | 6 → 8 | Increases the post-reset increment of $u$ and hence its negative feedback on voltage at the next step. |

All rows use the other BASE values. A larger $d$ need not always reduce a count or increase a chosen adaptation statistic. These are illustrative perturbations of the baseline, not named new presets.

**Activity roadmap (60 min; proposed).**

| Time | Learner task | Evidence |
| --- | --- | --- |
| 0–10 min | Predict which update term changes in each variant. | Parameter hypotheses. |
| 10–25 min | Run reference and four one-at-a-time changes; store separate traces. | Parameter manifest and code. |
| 25–40 min | Extract rates, conditional first-event latency, early/late counts and within-step intervals. | Feature table including baseline/recovery QC. |
| 40–50 min | Compare $a$ and $d$ singly and jointly, or repeat a subset at another common drive. | Interaction contrast and trace panel. |
| 50–60 min | Discuss nonmonotonicity, confounded preset comparisons and model boundaries; save work. | Interpretation and limitation statement. |

**Measurement and assessment.** Count resets over [500, 2000) ms; early [500, 700) and late [1800, 2000) are each 200 ms. Use $AI=(f_{early}-f_{late})/f_{early}$ only when early rate is positive and both windows are valid. A valid no-reset window contributes zero rate; latency is undefined without an eligible event. Calculate ISIs only between consecutive resets within the same active window; never use an inter-trial or baseline-to-active interval. Record first-event latency relative to 500 ms using tick-start convention. Compute a signed count/rate difference from BASE, not a percentage with a zero denominator. If a trajectory is nonfinite, stop and retain the invalid setting; do not code it as silence.

| Parameter set | Reference activity / recovery | Active N / Hz | Early / late N | AI | First latency / within-step ISIs | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| BASE | | | | | | |
| a only | | | | | | |
| b only | | | | | | |
| c only | | | | | | |
| d only | | | | | | |
| a and d | | | | | | |

**Worked arithmetic example.** For BASE the independent reference produces 6 and 5 resets in the early and late windows, corresponding to 30 and 25 Hz and $AI=1/6$. For a parameter contrast, the change in active count at fixed duration gives the corresponding rate change. The independently executed reference at +10 a.u. gives active reset counts BASE 40, a-only 23, b-only 46, c-only 40, d-only 34, and a-and-d 19. These counts are not acquired data; the count-based interaction contrast is $19-23-34+40=2$ resets (approximately 1.33 Hz for this window). Equal active counts in BASE and c-only do not imply identical trajectories. The optional interaction contrast for a feature $F$ is $F_{a,d}-F_a-F_d+F_{BASE}$; report units and chosen values. A nonzero contrast shows nonadditivity for that particular feature, protocol and parameter rectangle; a zero contrast is not evidence that the underlying parameters are independent. If a feature is undefined in any condition, the contrast is undefined. Compare the simulated $u$ trace as model output only. Distinguish the effects of changing $a$ and $d$ independently from a comparison of the bundled Tonic Spiking and Spike Frequency Adaptation presets. Submit code, parameter manifest, feature table, individual traces and one contrary or ambiguous result if present. No validated hardware custom parameter sweep or notebook is supplied.

**Sources / connections / priority.** Sources: \[T1 Chs.1,3–10; T5 Chs.5–8; T6; P1; O1; G2–G5\]. Natural follow-ons: CMP-03, CMP-04. Development priority: Core module. Boundary: One-at-a-time changes do not establish independence; parameter labels are model meanings, not molecular identities.

## CMP-03 — Preset phenotype atlas { #cmp-03 }

| **Teaching intent** | Build a searchable, protocol-indexed phenotype catalogue from parameter sets and measured features, rather than equate preset labels with biological cell types. |
| --- | --- |
| **Audience / prerequisites** | Undergraduate to master’s; NPH-07, DAT-05; CMP-01 for numerical reference; EPH-04 for acquired timing. |
| **Logistics** | 60 min; 1–3 learners per station; Python/Jupyter and GUI; zero or one compatible board per station; optional locally checked recordings. |
| **Mode / stages** | Hybrid experiment; stages 1–3, 6–11. |
| **Spikeling relationship** | 2 — Direct board + GUI; 3 — Hybrid board + Jupyter; 8 — External computational comparison. |

**Learning outcomes.** Identify the stable preset IDs and parameter sets in the installed backend; run a common stimulus panel and produce comparable feature records; apply the operational firing-pattern rules of NPH-07 and distinguish a short-ISI run from a discrete burst; document duplicate parameter sets, backend discrepancies and protocol dependence; assemble a machine-readable atlas with trace provenance and explicit missing/ambiguous results.

**Instructor preparation.** Review [Adaptation and firing patterns](../../experiments/adaptation-and-firing-patterns.md), Part C, and the [V3 preset source](https://github.com/OpenSourceNeuro/Spikeling/blob/dev_max/Firmware/Spikeling_V3/Izhikevich_parameters.h) alongside the [desktop preset source](https://github.com/OpenSourceNeuro/Spikeling/blob/dev_max/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/neuron_presets.py). Use stable zero-based IDs rather than assuming GUI row numbers or translated labels. The V3 and desktop tables contain 20 entries, but other installed board generations/control paths can differ. The first six entries (IDs 0–5) are a convenient standard panel; assign different presets to groups rather than require a full 20-preset physical scan within 60 minutes.

| ID | Preset | $a$ | $b$ | $c$ (mV) | $d$ | Initial/reference Vm (mV) |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | Tonic Spiking | 0.02 | 0.20 | -65 | 6 | -70 |
| 1 | Phasic Spiking | 0.02 | 0.25 | -65 | 6 | -64 |
| 2 | Tonic Bursting | 0.02 | 0.20 | -50 | 2 | -70 |
| 3 | Phasic Bursting | 0.02 | 0.25 | -55 | 0.05 | -64 |
| 4 | Mixed Mode | 0.02 | 0.20 | -55 | 4 | -70 |
| 5 | Spike Frequency Adaptation, V3 | 0.01 | 0.20 | -65 | 8 | -70 |
| 5 | Spike Frequency Adaptation, desktop | 0.01 | 0.22 | -65 | 8 | -70 |

The differing $b$ value at ID 5 is confirmed at the reviewed source revisions, not corrected by this module. Keep backend-specific parameter sets separate. IDs 0/8 (Tonic Spiking/Spike Latency), 6/11 (Class1/Integrator) and 12/14 (Rebound Spike/Threshold Variability) share the same five parameter values in both reviewed tables. Under identical deterministic equations, initial state and input history those pairs give identical internal trajectories. Their labels motivate different protocols, not different parameter vectors.

**Standard panel.** Use Parts A and C of the D7 practical: quiet reference 500 ms, active 500 ms, recovery 500 ms; +1, +4 and +10 a.u. direct model drive, reset/reinitialise the numerical state for each run. Extend the recovery for actual recordings if needed and document the history. Use the CMP-01 reference update, adjusting its boundaries to 500/1000/1500 ms and its early/late windows to first/last 100 active ms. Preserve a new protocol identifier for this different duration. Where acquisition is used, pilot common integer Patch levels, verify effective input and neutral unrelated pathways, acquire three eligible repeats per condition where feasible; separate programmed intensity steps and their units. Some presets may be spontaneously active, produce dense trains, or fail to show their named pattern on this panel; report these observations, do not discard them or force a class. A fuller atlas needs specialised stimulus histories for rebound, resonance, threshold variability, bistability, accommodation and inhibition-induced responses; refer to Parts E–G of the practical and later CMP modules.

**Activity roadmap (60 min; proposed).**

| Time | Learner task | Evidence |
| --- | --- | --- |
| 0–10 min | Verify ID, parameters and initialisation; predict a classification for assigned preset(s). | Versioned parameter table. |
| 10–25 min | Execute three common numerical levels; optionally acquire a reduced matched physical or emulator panel. | Original traces, protocol and source files. |
| 25–40 min | Extract features and inspect short-ISI runs; keep undefined data separate. | Per-trial feature records and annotated traces. |
| 40–50 min | Merge compatible records into a searchable CSV; compare duplicate IDs or backend variants. | Atlas index and provenance manifest. |
| 50–60 min | Compare predictions with evidence, test classification sensitivity and limitations. | Classification rationale, untested conditions and next protocol. |

**Measurement and assessment.** Following NPH-07 and Part C, count events using numerical resets or reviewed voltage crossings as separate measurement types. Record active rate, first/last event, early/late counts, complete within-step ISIs and candidate short-ISI runs (maximal consecutive chain with every interval at most 10 ms and at least three events). Apply a declared equality tolerance on the verified numerical grid; no bridging gaps. A long dense chain alone is not proof of a discrete burst. Inspect quieter separating intervals and boundary censoring, and repeat grouping at 5 and 15 ms for sensitivity. Report valid zero counts, undefined latency/ISI metrics and invalid windows distinctly. Use actual measured features to support silent, onset-only, sustained, recurrent-burst candidate, mixed or ambiguous descriptions; categories need not be mutually exclusive and the protocol may not support all of them.

| Backend / revision | Preset ID / parameters | Protocol / level / units | Trial / source file | Event convention | Rate / first / last latency | Early/late / ISIs / runs | Classification / QC |
| --- | --- | --- | --- | --- | --- | --- | --- |
| | | | | | | | |

**Worked reference.** In D7 Part C, the independent +10 a.u., 500 ms panel yields 14 active resets and zero qualifying short-ISI runs for Tonic Spiking, 45 resets and nine runs for Tonic Bursting, and 18 resets and one run for Mixed Mode. These are numerical results, not experimental acceptance. The 0/8 duplicate-set test should produce identical output under the same numerical protocol; if two acquired traces differ, inspect input history, backend settings, event semantics and acquisition before attributing the difference to the labels. Submit searchable CSV with a row per condition/repeat, source filenames and parameter tuple, annotated plots on comparable axes and a limitation statement. Do not call incomplete physical or emulator coverage a validated twenty-mode atlas; distribute or extend acquisition and keep unsupported conditions visibly incomplete.

**Sources / connections / priority.** Sources: \[T1 Chs.1,3–10; T5 Chs.5–8; T6; P1; O1; G2–G5\]. Natural follow-ons: CMP-04, CMP-05, CMP-06. Development priority: High-priority extension. Boundary: Preset classification depends on stimulus protocol and validated timing.

## CMP-01–03 pilot acceptance

| ID | Proposed check | Evidence / status |
| --- | --- | --- |
| CMP-P01 | Baseline equations, sequential update, reset order, bound, initial state and time labels independently checked | Code and arithmetic reference; production/teaching pilot pending |
| CMP-P02 | Actual backend, version, drive, control state and timebase verified; flags and reset/crossing definitions separately retained | Pending acquisition |
| CMP-P03 | One-at-a-time comparisons use matched protocol and documented initialization; interaction and undefined metrics handled | Pending learner/instructor pilot |
| CMP-P04 | Preset IDs, duplicate sets and backend-specific parameter discrepancies preserved | Pending installed-version check |
| CMP-P05 | Atlas windows, event definition, short-ISI grouping, invalid cases, source files and incomplete coverage reviewed | Pending acquisition and learner pilot |
| CMP-P06 | Instructor can complete the reduced panel and validate optional hardware/emulator recordings separately | Pending classroom pilot |

The independent example is executable and source-reviewed, not a production solver acceptance test. CMP-04–06 extend this reference below; CMP-07–09 and course-level validation remain subsequent developments.

## CMP-04 — Parameter sweeps and sensitivity { #cmp-04 }

| **Teaching intent** | Quantify sensitivity and interactions over a documented parameter grid; distinguish a sampled response surface from a dynamical phase diagram. |
| --- | --- |
| **Audience / prerequisites** | Advanced undergraduate to master's; CMP-02, DAT-05. |
| **Logistics** | 60 min; 1–3 learners; Python, spreadsheet or Jupyter; optional GUI and one compatible board with USB cable. No prepared dataset required for numerical route. |
| **Mode / stages** | Jupyter + board validation; stages 1–3, 6–11. |
| **Spikeling relationship** | 3 — Hybrid board + Jupyter; 8 — External computational comparison. |

**Learning outcomes.** Construct a reproducible two-factor grid, compute count/rate and a local interaction contrast with fixed protocol and initial state, visualise a response surface without interpolating across invalid runs, and distinguish parameter sensitivity from independent biological mechanisms or proven regime boundaries. Compare selected supported parameters to a separately documented acquisition only when the delivered command and effective settings are verified.

**Instructor preparation.** Execute the CMP-01 example in the same Python session. Keep $b=0.20$, $c=-65$ mV, $v_0=-70$ mV, direct current +10 a.u., and 500/1500/500 ms reference/active/recovery fixed. Start every run from $v_0,u_0=bv_0$. Sweep $a\in\{0.01,0.02,0.03\}$ and $d\in\{4,6,8\}$. This is an independent grid, not a claim that every combination is selectable through every installed GUI or firmware. Use the existing [CC practical](../../experiments/patch-clamp-style-labs.md) for a supported matched acquisition; document the actual parameter vector rather than silently substituting the nearest preset.

```python
# Requires step(), run(), count() from CMP-01.
from math import isfinite

grid = []
for a in (0.01, 0.02, 0.03):
    for d in (4.0, 6.0, 8.0):
        p = (a, 0.20, -65.0, d, -70.0)
        try:
            rows = run(p, level=10.0, dt=0.1)
            n = count(rows, 500, 2000)
            early = count(rows, 500, 700)
            late = count(rows, 1800, 2000)
            ai = 1 - late/early if early else None
            grid.append((a, d, n, n/1.5, ai, "valid"))
        except (ArithmeticError, OverflowError) as exc:
            grid.append((a, d, None, None, None, str(exc)))
assert [r[2] for r in grid] == [30, 23, 19, 52, 40, 34, 69, 55, 47]
```

**Calculated reference — active reset count (not acquisition).**

| $a$ / $d$ | 4 | 6 | 8 |
| ---: | ---: | ---: | ---: |
| 0.01 | 30 | 23 | 19 |
| 0.02 | 52 | 40 | 34 |
| 0.03 | 69 | 55 | 47 |

The local count change for $d:4\rightarrow8$ is -11 at $a=0.01$ and -22 at $a=0.03$; their difference is -11 counts. This contrast describes the selected grid and protocol, not a universal interaction coefficient. Use a shared colour scale for a heatmap of counts or rates, labelled grid axes and a distinct missing/invalid colour. For a finite difference divide the feature change by the actual parameter increment and report units; compare sensitivity across parameters only with an explicit scaling convention. A count is discrete and may change with window alignment. Do not equate smooth interpolation with an observed boundary. As an extension repeat selected points at 0.05 ms in independent code (not a board-speed change), retaining the same time boundaries; discuss convergence of features and near-transition sensitivity rather than require identical event timestamps. A nonfinite state is invalid, not silent; exceptionally dense or clipped traces require inspection even if finite.

**Activity roadmap (60 min; proposed).**

| Time | Learner task | Evidence |
| --- | --- | --- |
| 0–10 min | Define factors, levels, fixed protocol and predicted feature changes. | Grid and control checklist. |
| 10–25 min | Execute nine independent runs, save raw traces or reproducible code and feature rows. | Parameter/feature table with run status. |
| 25–40 min | Plot heatmap; compute a local finite difference and interaction contrast. | Labelled surface and arithmetic. |
| 40–50 min | Compare selected grid points at smaller numerical step or with a verified matched acquisition. | Comparison and limitations. |
| 50–60 min | Identify untested regions and propose a refined grid. | Interpretation, reproducibility record. |

**Measurement and assessment.** Retain per-run parameters, initialization, drive, numerical step, active count, rate (Hz over 1500 ms), early/late counts and adaptation index (undefined if early count is zero), status, and trace/source ID. Plot valid zeros; do not use zero to replace failed runs. Repeat a deterministic run as a reproducibility check, not as an independent replicate. Physical repeats and a smaller numerical step address different uncertainties. Preserve CMP-01 event semantics and [EPH-04](electrophysiology.md#eph-04) timing rules. Submit a grid, one checked contrast and a statement of what the tested grid cannot establish.

**Sources / connections / priority.** Sources: \[T1 Chs.1,3–10; T5 Chs.5–8; T6; P1; O1; G2–G5\]. Natural follow-ons: CMP-09, STA-05. Development priority: Advanced specialised module. Boundary: Numerical step, initial state, acquired timebase and stimulus delivery must be matched explicitly; sensitivity depends on the protocol and parameter domain.

## CMP-05 — Class 1 and Class 2 excitability { #cmp-05 }

| **Teaching intent** | Compare low-rate versus finite-rate firing onset in the two source-defined presets, without treating finite observations as bifurcation proofs. |
| --- | --- |
| **Audience / prerequisites** | Master's; NPH-04, CMP-03, EPH-04. |
| **Logistics** | 60 min; 1–3 learners; Python, Jupyter optional; GUI and zero or one compatible board. Full near-onset acquisition is an extension. |
| **Mode / stages** | Hybrid experiment; stages 1–3, 6–11. |
| **Spikeling relationship** | 2 — Direct board + GUI; 3 — Hybrid board + Jupyter; 8 — External computational comparison. |

**Learning outcomes.** Predict qualitatively how Class 1 and Class 2 firing onset differ, identify the installed preset IDs and parameter sets, bracket an operational sustained-firing onset on each separately sampled input axis, compare finite-window rate and reciprocal-ISI rate, and explain the effects of slow transients, history and input resolution. Distinguish an observed onset from a mathematical bifurcation classification.

**Instructor preparation.** Use the [V3 preset table](https://github.com/OpenSourceNeuro/Spikeling/blob/dev_max/Firmware/Spikeling_V3/Izhikevich_parameters.h), [desktop preset table](https://github.com/OpenSourceNeuro/Spikeling/blob/dev_max/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/neuron_presets.py), and the [D7 excitability protocol](../../experiments/excitability-and-threshold.md). The reviewed IDs 6 and 7 respectively have tuples $(0.02,-0.10,-55,6,-60)$ and $(0.20,0.26,-65,0,-64)$. Use independent exact model currents for fine increments; the proposed fractional levels are not asserted to be deliverable with integer Patch or conditioned percentage stimuli. Verify actual input and quiet baseline before any live arm. Keep control ownership, speed, preset, noise and other inputs fixed.

**Numerical protocol.** Use 500 ms zero-current reference, 6000 ms constant active drive; discard the first 2000 active ms and count resets on [2500, 6500) ms (4000 ms). Start each level independently with its preset initial/reference voltage and $u=bv$. Keep any earlier onset events as latency evidence but do not count them as sustained rate. Use different current panels because the source presets operate over different ranges.

```python
# Requires step() from CMP-01.
from statistics import median


def onset_trial(p, level, dt=0.1):
    if dt not in (0.1, 0.05):
        raise ValueError("use a specified numerical interval")
    start, measure, end = [round(t/dt) for t in (500, 2500, 6500)]
    v = p[4]
    u = p[1]*v
    active, steady = [], []
    for k in range(end):
        v, u, reset = step(v, u, level if k >= start else 0, p, dt)
        if reset and k >= start:
            active.append(k*dt)
            if k >= measure:
                steady.append(k*dt)
    isi = [t1-t0 for t0, t1 in zip(steady, steady[1:])]
    return (len(steady)/4, 1000/median(isi) if isi else None,
            active[0]-500 if active else None, len(steady))


panels = [((0.02, -0.10, -55, 6, -60),
           (22, 22.5, 22.56, 22.6, 22.7, 23, 24, 25)),
          ((0.20, 0.26, -65, 0, -64),
           (0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 1))]
for p, levels in panels:
    for level in levels:
        print(p, level, onset_trial(p, level))
```

| Class 1 input (a.u.) | Rate (Hz) | Class 2 input (a.u.) | Rate (Hz) |
| ---: | ---: | ---: | ---: |
| 22 | 0 | 0 | 0 |
| 22.5 | 0 | 0.1 | 0 |
| 22.56 | 0 | 0.2 | 0 |
| 22.6 | 1.5 | 0.3 | 0 |
| 22.7 | 3 | 0.4 | 36.25 |
| 23 | 4.75 | 0.5 | 40.5 |
| 24 | 8.75 | 0.6 | 44 |
| 25 | 12 | 1 | 54.5 |

Calculated using the CMP-01 sequential model, tick-start labels and the above finite window. These are not physical measurements. For the pilot define sustained response operationally as at least two resets in the late window with a complete within-window ISI; inspect the full trace for cessation or transients. Brackets for that definition in this numerical panel are (22.56, 22.6] and (0.3, 0.4] a.u. respectively. A zero count over a finite window does not exclude very slow firing. Refine the bracket and extend settling and observation as needed; report history-dependent or nonmonotone results rather than force a single threshold. Compare the sampled near-onset rates separately, using separate labelled current axes or documented offsets relative to the brackets; do not normalise away the onset-rate difference. Mathematical Class 1/2 definitions concern the limiting onset frequency, which this finite sweep does not prove. Formal nullcline and stability analysis belongs to CMP-08.

**Activity roadmap (60 min; proposed).**

| Time | Learner task | Evidence |
| --- | --- | --- |
| 0–10 min | Verify preset tuples and predict onset differences. | Parameter and prediction record. |
| 10–25 min | Run the two numerical panels; inspect quiet, transient and sustained cases. | Feature rows and example traces. |
| 25–40 min | Plot rates; compare count-based and reciprocal-median-ISI estimates, bracket onset. | Two plots with units and defined/undefined metrics. |
| 40–50 min | Refine a boundary or extend observation; optional pre-piloted coarse live panel. | Revised bracket and timing/drive evidence. |
| 50–60 min | Explain finite-time and model limitations. | Classification argument and follow-up test. |

**Measurement and assessment.** Retain actual level, units, initialization, model step, count and exposure, complete ISIs, latency from verified active onset (undefined if no event), and status. Numerical resets and acquired crossing counts remain different observables. For an acquired panel use validated timing, stable actual current or label the independent axis as stimulus percentage, and separate recordings for each level with comparable history; aim for three eligible repeats at selected levels. Extend beyond the standard session if necessary (6000 model ms alone takes nominally 120 s at speed ×0.05). Use a matched quiet no-step control. Report valid silent trials as zero and unavailable timing or invalid trials separately. Do not claim a physiological rheobase, exact bifurcation, or universal onset frequency from these data.

**Sources / connections / priority.** Sources: \[T1 Chs.1,3–10; T5 Chs.5–8; T6; P1; O1; G2–G5\]. Natural follow-ons: CMP-08, EPI-02. Development priority: Advanced specialised module. Boundary: Finite windows, drive resolution and initial state limit classification; results describe the implemented or independently calculated reduced model.

## CMP-06 — Integrators and resonators { #cmp-06 }

| **Teaching intent** | Compare temporal summation of brief inputs with frequency-dependent subthreshold gain, distinguishing a response maximum from an identified resonant mechanism. |
| --- | --- |
| **Audience / prerequisites** | Advanced undergraduate to master's; CMP-03, SYN-05, EPH-04. |
| **Logistics** | 60 min; 1–3 learners; Python/Jupyter or prepared arithmetic table; optional GUI and one compatible board with verified TRS loopback. |
| **Mode / stages** | Hybrid experiment; stages 1–3, 6–11. |
| **Spikeling relationship** | 2 — Direct board + GUI; 3 — Hybrid board + Jupyter; 8 — External computational comparison. |

**Learning outcomes.** Compare Integrator (ID 11; same parameters as Class1) and Resonator (ID 10) using independently controlled pulse history or subthreshold sinusoidal drive. Verify isolated pulse controls, distinguish stimulus gap from onset spacing, calculate fixed-window response fractions or fundamental gain, and explain why frequency preference depends on operating point, history, drive and numerical/recorded timebase. Do not assign a biological channel mechanism to a preset label.

**Instructor preparation.** Follow [Adaptation and firing patterns](../../experiments/adaptation-and-firing-patterns.md), Parts F and G, and [Controls and I/O](../../user-guide/controls-and-io.md). Reviewed parameter tuples for Integrator and Resonator are $(0.02,-0.10,-55,6,-60)$ and $(0.10,0.26,-60,-1,-62)$. Start at quiet operating points, CC, noise and unrelated routes zero, drugs cleared. Use independent numerical input or verified electrical delivery, not negative light as negative current. Direct stimulus percentage and measured model current are distinct. A small sinusoid centred at zero can be suppressed by the Current-In dead zone; mark unsupported live conditions rather than force a quantitative frequency response.

**Route A — Pulse integration.** Pilot two equal 10 ms rectangular direct-current pulses with 500 ms reference and at least 500 ms recovery. Use gaps of 5, 20, 50 and 100 ms (onset spacing is width plus gap); match bias and actual pulse amplitude within each preset. First verify the no-pulse and single-pulse controls across the entire corresponding pair horizon, including delayed events. For each gap use a fixed response interval extending from first onset through 100 ms after second offset; use the corresponding duration in controls and label any between-gap exposure difference. Separately count events before second onset, during the second pulse and after offset. If an isolated pulse can trigger delayed firing, do not infer a pair-specific effect from a second-window spike. For the standard numerical route initialise each trial separately and report deterministic binary outcomes; a live extension targets five eligible trials per condition and reports the observed response fraction and conditional latency. Use actual delivered onsets or mark precise timing unavailable. If amplitude/bias must differ across presets, label the operating points and avoid attributing the difference solely to timing sensitivity.

**Route B — Subthreshold frequency response.** Use the D7 Part G numerical reference (Tonic Spiking and Resonator) as a worked control; add Integrator with the same fitting procedure only after finding a quiet operating point. For an independent numerical sweep, use the CMP-01 step function, 500 ms settling at zero, ideal sinusoidal current of amplitude 0.1 a.u. around zero, 2/5/10/20/40/80 Hz and at least four periods. Fit the last two complete periods; for frequencies whose period is not an integer number of steps, use half-open model-time windows and actual sample coordinates. In live data fit observed isolated total CC current and Vm rather than commanded amplitude, and keep mean drive and modulation comparable. Exclude spike-containing, clipped, invalid or interrupted windows; retain reasons. Fit $x(t)=x_0+A\sin(2\pi ft/1000)+B\cos(2\pi ft/1000)$ by least squares with time in model ms; fundamental amplitude is $\sqrt{A^2+B^2}$. Report both amplitudes and fit residuals, and calculate $G=A_{Vm}/A_I$ (mV/a.u.) only above a declared current-amplitude floor and for a usable sinusoid. Compare a second smaller resolved modulation if feasible. The GUI is not claimed to automate this fit; use Python or a spreadsheet with a reviewed regression implementation.

| Frequency (Hz) | Tonic Spiking gain (mV/a.u.) | Resonator gain (mV/a.u.) |
| ---: | ---: | ---: |
| 2 | 1.34 | 3.92 |
| 5 | 1.51 | 4.19 |
| 10 | 1.62 | 5.24 |
| 20 | 1.63 | 10.71 |
| 40 | 1.55 | 5.97 |
| 80 | 1.30 | 2.25 |

Source: D7 Part G independent baseline calculation; all twelve runs were spike-free. These values are for Tonic Spiking, **not Integrator**, and Resonator. A sampled maximum at 20 Hz is not an exact resonant frequency or physical impedance measurement. Do not compare suprathreshold counts directly with small-signal gain as if they were the same feature. The standard 60-minute route selects one investigation; distribute frequencies or gaps across groups and use the worked table for the other. The full two-preset pulse and frequency matrix is an extension.

**Activity roadmap (60 min; proposed).**

| Time | Learner task | Evidence |
| --- | --- | --- |
| 0–10 min | Select route, verify presets, baseline and input definition; predict timing dependence. | Protocol and control record. |
| 10–25 min | Run assigned numerical panel or pre-piloted compatible acquisition. | Trace and eligibility record. |
| 25–40 min | Measure responses or fit fundamental amplitudes on declared windows. | Individual features and exclusions. |
| 40–50 min | Plot interval response or frequency gain, compare with controls and worked reference. | Plot and source/protocol labels. |
| 50–60 min | Interpret history, operating point and timing limits. | Evidence-based comparison and follow-up protocol. |

**Measurement and assessment.** Preserve source files, actual bias, input level/unit, step or recorded timebase, onsets/gaps or frequencies, window and event definition, attempted/eligible count, response fraction or amplitude/gain and fit residuals. Record valid silent outcomes, undefined latencies and invalid trials separately; do not count a missing pair as a failure. For numeric frequency runs distinguish spike-free finite responses from invalid fits; for live runs document stimulus conditioning and floor. If frequency fit or input calibration is unsupported, use labelled descriptive traces or independent numerical results. Submit the selected plot, single/no-pulse controls or resolved-input evidence, and a limitation statement. No physical impedance, precise inter-board timing or identified ionic mechanism is implied.

**Sources / connections / priority.** Sources: \[T1 Chs.1,3–10; T5 Chs.5–8; T6; P1; O1; G2–G5\]. Natural follow-ons: CMP-08, NET-06. Development priority: Advanced specialised module. Boundary: Temporal integration and frequency response depend on protocol, operating point, input delivery and validated timebase.

## CMP-04–06 pilot acceptance

| ID | Proposed check | Evidence / status |
| --- | --- | --- |
| CMP-P07 | Reproducible nine-point grid with fixed history, units, valid/invalid status and interaction contrast | Independent numerical check; learner pilot pending |
| CMP-P08 | Numerical timestep refinement or matched acquired comparison documented without conflating speed and step | Pending learner/acquisition pilot |
| CMP-P09 | Both onset panels and finite-window brackets checked; zero/undefined metrics and slow transients distinguished | Independent numerical check; teaching pilot pending |
| CMP-P10 | Acquired onset levels and actual current, timebase and comparable history verified or live arm deferred | Pending acquisition |
| CMP-P11 | Paired-pulse single/no-pulse controls, actual gaps, delayed events and eligibility reviewed | Pending numerical/experimental activity pilot |
| CMP-P12 | Frequency response uses resolved input, complete spike-free windows and fit quality; Tonic Spiking reference not relabelled Integrator | D7 numerical reference; new route pilot pending |
| CMP-P13 | Reduced 60-minute activities, alternative resources and interpretation assessed independently of production acceptance | Pending classroom pilot |

## CMP-07 — Rebound, bistability and bursting regimes { #cmp-07 }

| **Teaching intent** | Compare responses after removal of a perturbation and test whether distinct histories produce different sustained regimes under identical final drive. |
| --- | --- |
| **Audience / prerequisites** | Advanced undergraduate to master's; CMP-03, DAT-05. |
| **Logistics** | 60 min; 1–3 learners; Python/Jupyter; optional GUI and one compatible board, USB data cable and verified electrical loopback for programmed negative steps. No prepared dataset required for numerical route. |
| **Mode / stages** | Board + simulation; stages 1–3, 6–11. |
| **Spikeling relationship** | 2 — Direct board + GUI; 3 — Hybrid board + Jupyter; 8 — External computational comparison. |

**Learning outcomes.** Define rebound relative to a verified offset and quiet no-step control; distinguish isolated resets, short-ISI groups and persistent activity; test history dependence at matched final input; distinguish finite-window evidence from demonstrated bistability or a named biological mechanism.

**Instructor preparation.** Use the CMP-01 reference and [Part F of Adaptation and firing patterns](../../experiments/adaptation-and-firing-patterns.md#part-f-latency-temporal-integration-and-rebound). For Rebound Spike (ID 12) use $(a,b,c,d,v_0)=(0.03,0.25,-60,4,-64)$; for Rebound Burst (ID 13) change $c=-52,d=0$. For Bistability (ID 15) use $(0.10,0.26,-60,0,-61)$. Review effective installed parameters, isolate all other inputs, use CC and fixed supported speed. Negative optical commands do not deliver negative light or negative CC current; use verified electrical/current routing or the numerical route. A manual Patch change may demonstrate direction but is not a precise offset marker. Do not equate ideal numerical a.u. with stimulus percentages.

**Reproducible reference.** Execute after CMP-01 in the same Python session. Each segment uses a fixed ideal current; every run starts from its own preset initial state. Tick labels are as in CMP-01.

```python
# Requires step() and count() from CMP-01.
def protocol(p, segments, dt=0.1):
    if not isfinite(dt) or dt <= 0:
        raise ValueError("invalid numerical step")
    v, u = p[4], p[1]*p[4]
    rows = []
    k = 0
    for duration, current in segments:
        n = round(duration/dt)
        if n <= 0 or abs(n*dt-duration) > 1e-8:
            raise ValueError("duration must be a positive whole number of ticks")
        for _ in range(n):
            v, u, reset = step(v, u, current, p, dt)
            rows.append((k*dt, current, v, u, reset))
            k += 1
    return rows

rebound = (0.03, 0.25, -60., 4., -64.)
burst = (0.03, 0.25, -52., 0., -64.)
bistable = (0.10, 0.26, -60., 0., -61.)
for p in (rebound, burst, bistable):
    for level in (0., -1., -5.):
        rows = protocol(p, [(500, 0), (100, level), (2000, 0)])
        post = [t-600 for t, _, _, _, e in rows if e and 600 <= t < 2600]
        print(p, level, len(post), round(post[0], 1) if post else None,
              count(rows, 1600, 2600))
```

**Calculated reference (not acquired data).** All nine runs have zero resets in the reference and negative/zero active intervals. Late means [1600, 2600) ms, i.e. the second recovery second. First latency uses the tick-start reset label relative to 600 ms.

| Preset | Step (a.u.) | Recovery resets (2000 ms) | First recovery latency (ms) | Late resets |
| --- | ---: | ---: | ---: | ---: |
| Rebound Spike | 0 / -1 | 0 / 0 | Undefined / undefined | 0 / 0 |
| Rebound Spike | -5 | 1 | 10.6 | 0 |
| Rebound Burst | 0 / -1 | 0 / 0 | Undefined / undefined | 0 / 0 |
| Rebound Burst | -5 | 13 | 10.6 | 0 |
| Bistability | 0 | 0 | Undefined | 0 |
| Bistability | -1 | 1 | 19.4 | 0 |
| Bistability | -5 | 1 | 9.6 | 0 |

These particular Bistability trials do not exhibit sustained firing after the perturbation. Do not change the result or force a positive demonstration. To investigate history dependence, independently initialise each run, compare no-step, positive and negative conditioning histories (pilot numerical levels +1, +3, -1, -5 a.u., 100 ms), restore the identical final current and compare early and late windows. Extend the recovery horizon, vary a small perturbation and test repeatability/initial-state dependence. A late finite-window count or a transient burst alone cannot prove two stable attractors. For acquisition, use matched histories, verified polarity/offset and complete windows; report any voltage-floor clipping and spontaneous reference activity. A live negative step may be infeasible at the requested magnitude. For burst classification reuse the operational within-trial short-ISI grouping in [NPH-07](neurophysiology.md#nph-07) (at least three events linked by ISIs at most 10 ms, with 5 and 15 ms sensitivity); dense runs are not automatically discrete bursts. Never bridge gaps; report boundary censoring and unclassified trials separately.

**Activity roadmap (60 min; proposed).** 0–10 min: predict rebound and history effects; declare controls. 10–25 min: execute the rebound panel or pilot compatible acquisition. 25–40 min: count during/post-offset events, classify short-ISI runs and compare with no-step reference. 40–50 min: test an alternative history at the same final current and inspect late windows. 50–60 min: submit annotated traces, protocol, numerical settings, feature table and a limitation statement. The full history and perturbation matrix is a distributed or extended investigation.

**Measurement and assessment.** Retain per-condition trace, baseline count, verified offset, minimum Vm, active and recovery counts, first rebound latency conditional on response, late counts and censoring. Separate no response (valid zero count) from invalid or missing observation (undefined); do not infer recovery latency from wall time. Compare numerical resets with matched numerical definitions and recorded crossings separately. A response resembling rebound or bursting is not evidence of H-current, T-type calcium channels or any other identified molecular mechanism.

**Sources / connections / priority.** Sources: \[T1 Chs.1,3–10; T5 Chs.5–8; T6; P1; O1; G2–G5\]. Natural follow-ons: CMP-08, EPI-02. Development priority: Advanced specialised module. Boundary: History-dependent behaviour does not establish a biological mechanism or formal bistability.

## CMP-08 — Nullclines, phase portraits and dynamical interpretation { #cmp-08 }

| **Teaching intent** | Connect the continuous vector field to numerical trajectories and reset discontinuities; distinguish local equilibrium stability from global hybrid-model dynamics. |
| --- | --- |
| **Audience / prerequisites** | Master's to doctoral intensive; CMP-01, CMP-02; calculus helpful. |
| **Logistics** | 60 min; 1–3 learners; Python/Jupyter and graphing software or a spreadsheet; optional locally checked CC trace. No board required for phase-plane exercise. |
| **Mode / stages** | External computational comparison; stages 1–3, 6–11. |
| **Spikeling relationship** | 8 — External computational comparison; 3 — Hybrid board + Jupyter. |

**Learning outcomes.** Derive and plot the voltage and recovery nullclines for fixed input; calculate equilibria and local continuous-time stability; overlay simulated $v,u$ with reset jumps distinguished; explain why a board Vm recording does not measure $u$, and why continuous local analysis alone does not classify the full reset system.

**Instructor preparation.** Use CMP-01 and [model concepts](../../user-guide/concepts.md). Set fixed current $I$, positive $a$ and baseline parameters; omit pharmacology, optical, noise and synaptic contributions. Between resets, and away from the voltage floor, the nullclines are

$$
u=0.04v^2+5v+140+I,\qquad u=bv.
$$

The second expression assumes $a\ne0$. At an intersection solve

$$
0.04v^2+(5-b)v+140+I=0,
$$

and set $u=bv$. The continuous Jacobian, not the discrete map Jacobian, is

$$
J=\begin{pmatrix}0.08v+5&-1\\ab&-a\end{pmatrix}.
$$

Use trace, determinant and eigenvalues to classify hyperbolic equilibria of the smooth continuous flow: negative real parts give local asymptotic stability, opposite real signs a saddle. Zero real part needs further analysis. For discrete-step stability the actual sequential map has a different Jacobian; do not assume the simultaneous Euler map $\mathrm{Id}+hJ$. In fact with $q=0.08v+5$ the unclipped sequential map has derivatives $\partial v^*/\partial v=1+hq$, $\partial v^*/\partial u=-h$, $\partial u^*/\partial v=hab(1+hq)$ and $\partial u^*/\partial u=1-ha-h^2ab$. The modulus of its eigenvalues, not their real-part sign, governs local discrete asymptotic stability. The reset and lower bound invalidate these derivative formulas at their switching surfaces; trajectories with resets are hybrid dynamics.

```python
# Requires BASE from CMP-01; standard library only.
from math import sqrt
from cmath import sqrt as csqrt


def equilibria(p, current):
    a, b, _, _, _ = p
    if a == 0:
        raise ValueError("recovery nullcline formula requires a != 0")
    disc = (5-b)**2 - 0.16*(140+current)
    if disc < 0:
        return []
    roots = [(-(5-b)-sqrt(disc))/0.08]
    if disc > 0:
        roots.append((-(5-b)+sqrt(disc))/0.08)
    result = []
    for v in roots:
        tr = 0.08*v+5-a
        det = a*(b-(0.08*v+5))
        root = csqrt(tr*tr-4*det)
        eig = ((tr+root)/2, (tr-root)/2)
        result.append((v, b*v, eig))
    return result

for I in (0., 3., 10.):
    print(I, equilibria(BASE, I))
```

**Calculated reference.** BASE has $a=0.02,b=0.20$. All listed equilibria are below the reset and above the lower bound. Eigenvalues are in inverse model ms (rounded).

| Constant current (a.u.) | Equilibrium $(v,u)$ | Continuous eigenvalues | Local classification |
| ---: | --- | --- | --- |
| 0 | (-70, -14) | -0.0270, -0.5930 | Stable node |
| 0 | (-50, -10) | +0.9961, -0.0161 | Saddle |
| 3 | (-65, -13) | -0.0460, -0.1740 | Stable node |
| 3 | (-55, -11) | +0.5935, -0.0135 | Saddle |
| 10 | No real intersection | Not applicable | No smooth equilibrium for this current |

For this parameter set the smooth equilibrium equation has a double root at $I=4$ and $v=-60$; a discriminant calculation is not by itself proof of a global firing bifurcation or its type in the reset system. Compare CMP-05 for finite-window firing onset, not a universal threshold. At a fixed $I$, draw both nullclines on the same $v,u$ axes, plot directional arrows from the equations on a chosen grid, and overlay one constant-input trajectory from CMP-01 or CMP-07. Mark each numerical reset and break the continuous curve at the reset; if a reset arrow is drawn label it as a discontinuity rather than smooth flow. Use full samples to identify resets; plot a downsampled subset only after preserving reset boundaries. Plot different fixed-input segments separately with their own nullclines. A recorded Vm trace may motivate the parameter and input choice, but no ordinary export contains measured $u$; do not present a reconstructed phase portrait as recorded data.

**Activity roadmap (60 min; proposed).** 0–10 min: derive both nullclines. 10–25 min: compute roots and eigenvalues at 0 and +3 a.u. 25–40 min: draw vector directions and trajectories for a selected fixed current, mark reset jumps. 40–50 min: compare +10 a.u. and discuss local stability versus sustained reset dynamics; optionally refine timestep or analyse discrete eigenvalues. 50–60 min: submit labelled plots, equations, numerical settings and a critique of the measurement boundary.

**Measurement and assessment.** Check equilibrium residuals in both equations, eigenvalue convention, reset treatment, current and units. For a finite trajectory retain initial state, step, event definitions and analysis interval; report failures and floor contacts. Local stability says nothing by itself about global basins, limit cycles or a specific ionic conductance. Do not use a VC trace as though it followed the CC vector field; the VC model solves a different circuit. A matched board trace is optional and requires verified parameters, drive and timing; unknown initial recovery prevents exact state reconstruction.

**Sources / connections / priority.** Sources: \[T1 Chs.1,3–10; T5 Chs.5–8; T6; P1; O1; G2–G5\]. Natural follow-ons: CMP-09, EPI-02. Development priority: Advanced specialised module. Boundary: Recovery state is simulated, not an exported measurement; equilibrium analysis is local and model-specific.

## CMP-09 — Mystery neuron: parameter inference and model comparison { #cmp-09 }

| **Teaching intent** | Infer candidate parameters from declared features and protocols, expose nonidentifiability and assess predictions on a withheld stimulus. |
| --- | --- |
| **Audience / prerequisites** | Master's/doctoral intensive; CMP-04, DAT-05, STA-02, MET-03. |
| **Logistics** | 60 min; 1–3 learners; Python/Jupyter; optional independently validated board recording. Instructor prepares the mystery observation and withholds the test outcome until predictions are saved. No external dataset needed for the synthetic route. |
| **Mode / stages** | Jupyter inference module; stages 1–3, 6–11. |
| **Spikeling relationship** | 3 — Hybrid board + Jupyter; 5 — Recorded-dataset analysis; 8 — External computational comparison. |

**Learning outcomes.** Construct a bounded candidate grid and specify an observation model or a descriptive loss; retain tied or near-equivalent parameter sets; separate fitting from predictive validation; discuss uncertainty, grid truncation and model mismatch. Do not infer a unique four-parameter vector from one firing-rate feature.

**Instructor preparation.** Use the CMP-01 model and CMP-04 grid. For the standard numerical route fix $b=0.20$, $v_0=-70$ mV, $u_0=bv_0$, step 0.1 ms, and the 500/1500/500 ms protocol. Vary $a$ in 0.01, 0.02, 0.03; $c$ in -65, -55 mV; $d$ in 4, 6, 8 (18 candidates). Give learners only the synthetic active count of 40 at +10 a.u. initially. Hide the +12 a.u. held-out result until a prediction and ranking are saved. The worked answer below is instructor material; prepare a separate prompt without its answer for assessment. A synthetic exact count is not an acquisition or random biological replicate. For real data align input, units, timing and event definition, and declare observational uncertainty and model discrepancy. Do not treat unknown current, recovery state or timing as known parameters.

```python
# Requires run(), count() from CMP-01.
from itertools import product
from math import exp

observed = 40
candidates = []
for a, c, d in product((0.01, 0.02, 0.03), (-65., -55.), (4., 6., 8.)):
    p = (a, 0.20, c, d, -70.)
    try:
        predicted = count(run(p, level=10), 500, 2000)
        loss = (predicted-observed)**2
        candidates.append((p, predicted, loss))
    except (ArithmeticError, OverflowError) as exc:
        print("invalid candidate", p, str(exc))
if not candidates:
    raise ValueError("no eligible candidates")
minimum = min(r[2] for r in candidates)
ties = [r for r in candidates if r[2] == minimum]
for p, n, loss in ties:
    print(p, n, "held-out prediction", count(run(p, level=12), 500, 2000))

# Optional illustrative probability model, not an experimentally estimated error.
sigma = 2.0  # assumed Gaussian count-error SD, in counts
weights = [exp(-(r[2]-minimum)/(2*sigma*sigma)) for r in candidates]
posterior = [w/sum(weights) for w in weights]
assert abs(sum(posterior)-1) < 1e-12
```

**Worked instructor reference.** Two candidates give zero training loss; both are retained. The held-out observation is generated by BASE at +12 a.u. (49 resets), using a fresh initial state and the same durations. It was not used in training. Record predictions before unblinding.

| Candidate $(a,b,c,d)$ | +10 a.u. training count | +12 a.u. held-out prediction | Held-out absolute error (count) |
| --- | ---: | ---: | ---: |
| (0.02, 0.20, -65, 6) | 40 | 49 | 0 |
| (0.02, 0.20, -55, 6) | 40 | 48 | 1 |

Equal training counts do not imply equal voltage trajectories. The one-count difference in the withheld test favours BASE in this exact deterministic synthetic example, not unique identification under realistic noise or model mismatch. The optional weight calculation corresponds to a uniform prior over the eligible discrete grid and an assumed Gaussian error on the observed count treated as a numerical feature ($\sigma=2$ counts); it is an illustrative continuous-feature likelihood, not a calibrated count distribution or empirical posterior. Excluded invalid candidates change the domain of that conditional prior. Vary the assumed scale and grid, show how uncertainty changes; do not label arbitrary score weights as statistical confidence. No four-dimensional continuous posterior is estimated. A finer grid, additional fixed-current levels or independent waveform/ISI features could help; correlated features from the same trace require an appropriate joint error model. Latency is undefined for valid silent trials and must not be encoded as zero. Reserve a genuinely new stimulus or acquisition for testing after any retuning using +12 a.u.; the test is no longer held out once used for fitting.

**Activity roadmap (60 min; proposed).** 0–10 min: declare candidate domain, feature and loss without seeing held-out data. 10–25 min: run grid and retain all valid minima and invalid candidates. 25–40 min: plot training loss and optional assumed-model weights; predict the withheld protocol for tied candidates. 40–50 min: unblind, quantify predictive error and assess identifiability. 50–60 min: propose a discriminating experiment and submit reproducible code, candidate rankings, test predictions and limitations. Full four-parameter inference, noise modelling and independent acquisition are extensions.

**Measurement and assessment.** Preserve training/test separation, protocol and initial state, grid bounds and candidate IDs, feature definitions and units, data provenance, loss/likelihood assumptions and invalid runs. Report exact ties and near-minima by a predeclared rule, not just the first candidate in iteration order. Assess predictive error on independent protocols rather than randomly splitting adjacent samples of a single trace; repeated numerical runs of the same deterministic model are not independent measurements. A model fitted to one platform is not automatically transferable to another preset implementation. Report uncertainty or nonidentifiability and avoid claims of biological parameter recovery.

**Sources / connections / priority.** Sources: \[T1 Chs.1,3–10; T5 Chs.5–8; T6; P1; O1; G2–G5\]. Natural follow-ons: EPI-02, EPI-03. Development priority: Advanced specialised module. Boundary: Inference is conditional on model, feature, protocol, grid and error assumptions; equivalent parameter sets and model mismatch must be reported.

## CMP-07–09 pilot acceptance

| ID | Proposed check | Evidence / status |
| --- | --- | --- |
| CMP-P14 | Rebound and burst reference counts, conditional latency, no-step control and late activity distinguished | Independent numerical check; acquisition/learner pilot pending |
| CMP-P15 | Matched final drive and differing histories tested without claiming bistability from a transient or a finite window | Pending learner/acquisition pilot |
| CMP-P16 | Nullclines, equilibrium residuals and continuous Jacobian eigenvalues verified; discrete map and reset boundaries distinguished | Independent numerical check; learner pilot pending |
| CMP-P17 | Phase portrait marks simulated state and reset jumps; no claim of measured recovery variable | Pending learner pilot |
| CMP-P18 | Candidate grid, tied training minima and withheld prediction verified; no fitting to the withheld result | Independent numerical check; learner pilot pending |
| CMP-P19 | Loss/likelihood, prior, invalid candidates, uncertainty and model mismatch labelled; no unique-parameter claim | Pending learner pilot |
| CMP-P20 | Teaching logistics, reproducibility, independent acquisition and assessment checked separately | Pending classroom and acquisition pilots |
