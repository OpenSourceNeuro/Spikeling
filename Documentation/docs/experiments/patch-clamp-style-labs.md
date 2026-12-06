# **Patch-clamp-style labs**

This page provides a set of **patch-clamp-inspired laboratory activities** designed for Spikeling. The goal is to teach the *logic* of electrophysiology (current and voltage clamp, excitability, adaptation, synaptic integration) using a reproducible hardware+GUI workflow.

These labs are written for university-level teaching:

- quick to run (typically 10–30 minutes per activity)
- easy to scaffold (intro → prediction → run → interpret)
- compatible with **hardware** and **emulator mode**

If you want a minimal setup sequence first, see: **[Quickstart → First experiment](../quickstart/first-experiment.md)**.

---

## **What students should practise**

Across the labs, students will practise:

- identifying baseline Vm, threshold, and spiking regimes
- predicting responses before changing a parameter (“hypothesis-first”)
- designing simple protocols to test excitability and adaptation
- measuring outputs (spike count, firing rate, latency, jitter)
- connecting stimulation choice (waveform, frequency, amplitude) to interpretation
- recording and exporting data for analysis (CSV → Python)

---

## **General workflow (current-clamp activities)**

1. **Start from a known baseline**
   - current injection at **0** (centre detent / patch clamp neutral)
   - stimulus off
   - noise explicitly set to zero (unless the lab is about noise); check physical/GUI ownership and the effective setting

2. **Choose one neuron mode and keep it fixed**
   - The neuron mode controls intrinsic dynamics.
   - Changing mode mid-lab is useful, but only after students have drawn conclusions with one stable mode.

3. **Apply an input**
   - DC injection (Patch clamp / current injection potentiometer), or
   - programmed stimulus from the GUI (Steps, sine/triangle, chirp, noise), or
   - synaptic input from another unit / emulator auxiliary neuron.

4. **Observe Vm and spikes**
   - Vm tells the state; spikes are discrete events.

5. **Record**
   - Record the complete reference, intervention and recovery in model time; select the wall-clock duration to obtain adequate recorded coverage.
   - Save CSV and the matching metadata sidecar where available; retain raw files separately from analysis outputs.

6. **Measure one thing**
   - spike count, firing rate, latency, adaptation index, etc.

7. **Interpret**
   - connect “what I changed” to “what I saw”.

!!! tip "Teaching rhythm"
    The fastest way to build intuition is: **predict → test → explain**.
    Make students state the expected change *before* moving a slider.

---

## Lab 0 — Signed current injection and subthreshold input–output responses { #lab-0-warm-up-finding-threshold-current-clamp-intuition }

!!! info "Pilot status — D7B.1"
    Source-reviewed proposed practical, not a released or experimentally validated handout. Allow 30–45 minutes after setup. Run the emulator pilot and then a compatible V3 board pilot before teaching. Record deviations rather than forcing the predicted result. The qualitative [first experiment](../quickstart/first-experiment.md) is a prerequisite; the [FND-01 pilot](../teaching-hub/lab-handouts/lab-01-getting-started.md) provides the introductory worksheet.

### Question, hypothesis and experimental variables

Does a small signed direct current command change the mean membrane potential in the same direction, and is the response approximately linear over a limited non-spiking interval? Predict the sign of the late voltage change before applying each command. A nonlinear or asymmetric response is scientifically informative, not necessarily a failure.

| Role | Definition |
| --- | --- |
| Independent variable | Signed Patch command, a.u. |
| Dependent variables | Baseline and late model Vm (mV), baseline-relative change (mV), detected spikes, recovery |
| Reference | Patch = 0 a.u.; other drives controlled |
| Controlled variables | Preset and parameters, CC, control ownership, speed, noise, photogain, synaptic drive, pharmacology, prehistory and measurement windows |
| Replication | Three proposed repeated trials per command; repeated runs of one model are not independent biological replicates |

### Setup and pilot settings

Use one compatible V3 board (USB only) or the Neuron Emulator. No external stimulus, LED or synapse cable is necessary. For older boards, verify firmware-specific control behaviour before proceeding; do not assume V2/V3 equivalence. See [Neuron Interface](../user-guide/neuron-interface.md) and [Neuron Emulator](../user-guide/emulator-mode.md).

| Setting | Proposed starting value / check |
| --- | --- |
| Neuron Type | Tonic Spiking; apply before setting the other controls, confirm active preset |
| CC/VC | CC; verify Total current (a.u.), not Clamp Current (nA) |
| Patch | Enable GUI override and establish 0 a.u. |
| Noise | Explicitly set to 0; a disabled board override may restore a nonzero knob setting |
| Other pathways | Stop custom playback, neutral periodic stimulus, set photogain and synaptic gains to zero, disable emulator auxiliary connections, clear virtual drugs |
| Speed | Choose one supported setting and keep it fixed within each comparison |
| Commands | Start with -1 and +1 a.u., then -2 and +2 a.u. only if subthreshold; use nearest supported nonzero levels and record actual commands |
| Target duration | At least 200 ms reference, 300 ms active plateau, 200 ms recovery in recorded model time |
| Measurement windows | Last 100 ms of reference and active plateau; last 100 ms of recovery for a recovery check |
| Recording | Unique filename per trial, CSV and matching sidecar where available |

These are pilot choices rather than a universal neuron threshold or guaranteed steady-state duration. Extend the reference and recovery if Vm continues drifting; fix the revised windows before collecting the repeated trials. If a level causes spikes or numerical clipping, record this outcome and reduce the magnitude for the subthreshold series. Do not silently discard the exploratory result.

=== "Physical Spikeling"

    Centre the physical Patch knob, disconnect external signal cables, connect USB and wait for valid streaming. Select CC and Tonic Spiking. Enable the Patch GUI override before changing the signed Injected Current slider. Set the other input controls explicitly; disabled overrides can restore physical knob control. Inspect the total-current trace to confirm that the applied intervention changes the model drive and other inputs remain controlled. The manual slider is not a hardware-timed step generator; a displayed setpoint does not establish a precise command onset.

=== "Neuron Emulator"

    Select CC and Tonic Spiking, disable both auxiliary connections and the current/light stimulus routes, set Noise and the other drives to zero, enable Patch and set it to zero. Start the emulator and allow the reference to settle. Use the same signed Injected Current control. Disabling Patch restores the software default rather than a physical knob. The GUI command is sampled at an update boundary, not necessarily at the instant of the click.

### Acquire the series

1. Perform a practice trial at zero, then a small negative and a small positive command. Verify a quiet, interpretable baseline and recovery. Do not proceed to quantitative measurements while the command or trace is unstable.
2. Record a complete reference–active–recovery sequence for each trial: start recording at zero, wait for the reference target, change to one test command, hold it, return to zero, allow recovery and stop recording. Record the intended command, actual displayed setting, order, version, speed and ownership. Retain the original CSV and sidecar together.
3. Pilot at the four test levels. Choose two or more distinct nonzero levels that stay subthreshold, ideally on both sides of zero. Fix the accepted levels and durations before the repeated series. Alternate sign or predefine a balanced order to reduce systematic history effects; retain the actual order.
4. Repeat each level three times with the same initial conditions and recovery criterion. Do not change the preset, clamp mode or speed within a recording. If changing hardware/backend, create a separate condition rather than pooling results.
5. Reopen each CSV in Neuron Data Analysis (Recording). Check the recorded time axis and actual duration of stable plateaus. At x0.05, 300 model ms nominally takes 6 wall-clock seconds; actual throughput can differ. The timer or stopwatch cannot supply model-time boundaries. Extend recording if required.
6. Return Patch to zero and restore a suitable physical knob position before disabling the hardware override. Stop recording before disconnecting/stopping the source.

### Align the observations and review quality

Use [CSV format](../data-analysis/csv-format.md) and [Alignment and averaging](../data-analysis/alignment-and-averaging.md) to identify the relevant channels and review the manual step interval. In the audited implementation the emulator CC `Command current (a.u.)` field is Patch plus direct stimulus; with that route off, it represents the direct command. Do not assume the board CC CSV has this column. For board data retain the manually logged setpoint and use the observed stable total-current transition as an alignment proxy only if other inputs are controlled and the transition is clear. If onset is not recoverable, restrict analysis to clearly identified plateau windows and omit latency. The Stimulus trace may be zero throughout direct Patch injection; do not align these trials to stimulus or trigger events.

Select manual reviewed windows using recorded model time. A late window ending at the observed plateau offset must not include the recovery samples. If the GUI cannot reconstruct the manual step, calculate the three plateau means directly from the saved Vm samples using the recorded window bounds and retain the bounds in the derivative table. Do not substitute `Total Current Input` for an independently recorded command axis. The standalone CC script is intended for supported rectangular stimulus/command channels, not arbitrary manual board Patch steps without a recorded command.

Reject a quantitative trial if the clamp mode, command, reference, active or recovery window is ambiguous, if a required window is too short, contains nonfinite observations or detected gaps, or if the response spikes/clips during the intended subthreshold interval. Check baseline/recovery and the within-window trend; if a late response is still changing, report it as a late-window measurement rather than an equilibrium. Retain the rejection reason and count. Nominal board timestamps and apparent absence of gaps do not prove uninterrupted upstream acquisition.

### Measurements and report

Let the reviewed onset and offset be $t_0$ and $t_1$. With half-open intervals and $L=100$ ms for the proposed late windows, use

$$
B=\operatorname{mean}_{t\in[t_0-L,t_0)}V_m(t),\qquad
V_L=\operatorname{mean}_{t\in[t_1-L,t_1)}V_m(t),\qquad
\Delta V_L=V_L-B.
$$

Use a separate final 100 ms window within the recovery plateau to calculate recovery voltage minus baseline. Use the same threshold definition for spike exclusion in every recording and inspect Vm visually for clipping or unresolved events (see [Spike detection](../data-analysis/spike-detection.md)). Do not report a silent-trial spike latency as zero. For irregular but otherwise admissible observations, these are sample-weighted means; review timing before pooling results.

| Trial ID | Patch (a.u.) | Baseline bounds (ms) | Late bounds (ms) | Baseline (mV) | Late (mV) | Change (mV) | Recovery change (mV) | Spike count / QC |
| --- | ---: | --- | --- | ---: | ---: | ---: | ---: | --- |
| | | | | | | | | |

Plot individual accepted $\Delta V_L$ values against the signed Patch setting; summarise mean and sample SD by level, retaining the number of valid trials. A single valid trial has no sample SD; no valid trials gives an undefined mean. See [Step measurements and response curves](../data-analysis/step-measurements.md) for compatible reviewed sweep and summary workflows. Do not pool across different presets or acquisition backends without an explicit comparative design.

For two distinct tested subthreshold commands $I_1,I_2$, a local secant slope is

$$
G_{VI}=\frac{\overline{\Delta V_L}(I_2)-\overline{\Delta V_L}(I_1)}{I_2-I_1}.
$$

Its unit is mV per model-current unit. For an illustrative arithmetic example, mean changes of -2.4 mV at -2 a.u. and +3.6 mV at +2 a.u. give 1.5 mV/a.u. These are not acquired data. A slope from the nonlinear Izhikevich CC model is neither a calibrated membrane resistance in MΩ nor evidence of a single passive RC time constant. Avoid fitting capacitance or an exponential membrane time constant without a justified model and calibrated units. A positive/negative asymmetry can arise from the voltage-dependent dynamics and recovery state.

### Expected observations and discussion

For an appropriate quiet tonic-spiking regime, negative drive is expected to hyperpolarise Vm and a small positive drive to depolarise it. Stronger drive can evoke spikes; recoveries need not be immediate. Discuss the distinction between an applied model command, total input, observed voltage and biological current clamp. Ask whether the local slope differs between signs, whether the baseline returned within the chosen tolerance and how the response changes if a different preset is tested in a separate series.

### Pilot acceptance record

| Check | Evidence to retain | Status before pilot |
| --- | --- | --- |
| CC-01 — Source and ownership | Active CC/preset, zero reference and explicit input settings | Pending |
| CC-02 — Signed response | Saved negative and positive trial with observed plateau and recovery | Pending |
| CC-03 — Subthreshold validity | No spikes/clipping in selected windows; actual durations and gap checks | Pending |
| CC-04 — Repeats | Three intended trials per level and documented exclusions | Pending |
| CC-05 — Quantitative evidence | Window bounds, means, valid counts, SD where defined and labelled plot | Pending |
| CC-06 — Interpretation and finish | Model-current units, limits, original files preserved, neutral command restored | Pending |

If a prediction fails, retain the result, check the selected mode and other input settings, and rerun only with the changed condition recorded. The [excitability practical](excitability-and-threshold.md) extends the protocol into the spiking regime. The passive VC practical below uses a different equivalent-circuit solver; active VC is a separate protocol.


---

## Lab VC-1 — Passive voltage clamp: leak, charging and access resistance

!!! warning "Pilot protocol — not a validated laboratory handout"
    The standard practical targets the V3 board with compatible firmware and the current desktop emulator. The numerical predictions below follow the audited solver at [`72d9e07`](https://github.com/OpenSourceNeuro/Spikeling/tree/72d9e07e4717ccd79084392f06b6968ccee2a1bc). The proposed acquisition conditions and experimental acceptance checks still require local pilots. Legacy V2 voltage-clamp behaviour must not be assumed equivalent.

### Question and design

How does a passive membrane respond to a voltage command, and how does finite access resistance change the measured current and membrane voltage? Predict the direction of clamp current for positive and negative command changes. Identify the early capacitive component and the late leak component without interpreting either as a measured biological ion-channel current.

| Role | Quantity |
| --- | --- |
| Independent variable | Absolute command voltage (mV), relative to a fixed holding voltage |
| Dependent variables | Actual model Vm (mV), clamp current (nA), late current and voltage error |
| Controlled variables | Passive backend, access solver, circuit parameters, current limits, speed, other input pathways, holding history and duration |
| Reference | Holding at -70 mV with other inputs zero; confirm steady response before stimulation |

### Circuit and available controls

| Parameter | Default | V3 firmware command range | Desktop emulator |
| --- | ---: | --- | --- |
| Membrane capacitance $C_m$ | 20 pF | 1–1,000 pF | Fixed |
| Membrane resistance $R_m$ | 500 MΩ | 10–10,000 MΩ | Fixed |
| Access resistance $R_a$ | 5 MΩ | 0.1–100 MΩ | Fixed |
| Leak reversal $E_L$ | -70 mV | -110 to +80 mV | Fixed |
| Clamp-current limits | -20 to +20 nA | Minimum ≥ -100 and < 0; maximum > 0 and ≤ 100 nA | Fixed |
| Solver | Access | Access or Ideal | Access only |

The V3 firmware supports parameter changes and ideal clamp via `VCP`, `VCL` and `VCI`. These are firmware command capabilities, not controls exposed by the reviewed desktop interface. The standard GUI practical keeps these parameters fixed. Use an independently verified firmware configuration if the board has previously been used for advanced VC testing; do not assume that merely changing the Passive/Active selector restores defaults. The emulator's passive implementation hard-codes the default circuit. Select **Passive**, not Active, in the VC membrane selector. The normal GUI Holding Voltage slider spans -110 to +30 mV; the solver's absolute command domain extends to +80 mV. Do not equate this with the holding-slider range.

With all other currents and receptor conductances absent, the passive circuit in consistent units obeys

$$
\frac{C_m}{1000}\frac{dV_m}{dt}=I_{\mathrm{clamp}}-\frac{V_m-E_L}{R_m},\qquad
I_{\mathrm{clamp}}=\operatorname{clip}\left(\frac{V_{\mathrm{cmd}}-V_m}{R_a},I_{\min},I_{\max}\right).
$$

Here $t$ is model ms, $V$ is mV, $C_m$ is pF, $R$ is MΩ and current is nA. The solver's sign convention is positive clamp current supplied inward; positive leak current is outward. Access current equals the instantaneous voltage error divided by access resistance only when not limited. The recorded current is an **interval mean**, whereas the recorded Vm is an interval endpoint. Do not calculate instantaneous access resistance by dividing one endpoint error by the corresponding mean current during a transient.

For an unsaturated constant command and no other drive,

$$
V_\infty=\frac{R_m V_{\mathrm{cmd}}+R_aE_L}{R_m+R_a},\qquad I_\infty=\frac{V_{\mathrm{cmd}}-E_L}{R_m+R_a},\qquad
\tau_{\mathrm{VC}}=\frac{C_m}{1000}\frac{R_mR_a}{R_m+R_a}.
$$

The unforced membrane time constant is $C_mR_m/1000=10$ ms for the defaults, while the clamped time constant is approximately 0.09901 ms. With a 0.1 ms model step, a default charging transient is barely resolved. In ideal mode the solver forces Vm to the command and reports the required interval-mean capacitive and leak current, without access/current limits. These are distinct numerical experiments, not interchangeable measurements.

### Standard GUI practical — holding and step response

Allow 25–40 minutes after setup. Complete [Neuron Interface](../user-guide/neuron-interface.md) or [Emulator mode](../user-guide/emulator-mode.md) and review [recording formats](../data-analysis/csv-format.md). The following settings are proposed for a clean initial series, not validated acceptance tolerances.

| Setting | Initial plan |
| --- | --- |
| Holding / leak reversal | -70 mV |
| Command levels | -80, -75, -65, -60 mV (absolute) |
| Baseline / active / recovery | At least 100 / 100 / 100 model ms |
| Repeat count | Three complete trials per level |
| Measurement windows | Final 20 model ms of baseline and active plateau; keep recovery separate |
| Speed | Fixed, record the selected multiplier; extend wall duration to obtain adequate model-time coverage |

1. On the board, disconnect external stimulus, LED and synapse cables; centre the CC Patch knob and establish neutral Current-In. On the emulator disable auxiliary connections and stimulus routes. On either backend stop custom playback, explicitly set noise and photogain to zero, minimise synaptic gain and clear virtual drugs. Verify the effective control ownership and state, not just inactive slider values. Use a fresh recording for VC; do not mix CC and VC in one CSV.
2. Select VC, Passive, enable Patch and set Holding Voltage to -70 mV. Check the current label is clamp current (nA), and observe Vm and current settling. In a default isolated passive cell, the late current near the leak reversal should approach zero. If an unexplained offset persists, inspect inputs and the circuit settings before continuing.
3. Pilot the -60 mV command and return to -70 mV. The GUI holding control is a manual intervention: its requested timing is not an acquisition timestamp. For the standard manual series, hold each target long enough to achieve the recorded plateau coverage, return to -70 mV and wait for recovery. Record each command and trial order. Use a suitable fixed speed (at x0.05, 100 model ms corresponds nominally to 2 wall seconds, not guaranteed measured coverage).
4. If the build supports the dedicated **Voltage steps** generator/playback, save a protocol with pre/holding/gap/post levels all -70 mV and 100 ms baseline, step and recovery, preserving the original CSV and step markers. To reproduce the four levels with constant increments, use two two-step families (-80, -75 mV and -65, -60 mV), each with increment +5 mV, and three loops per family. Preview the actual levels and timing before applying, record before playback, and verify recorded command plateaus and completed markers. Do not substitute a generic percentage stimulus or assume the board follows each requested transition instantaneously. Use manual holding changes if the dedicated protocol is not supported on the selected backend.
5. Save the raw CSV and matching metadata under a unique name. Reopen in Neuron Data Analysis. Check ordering, units, observed coverage, missing values, gaps and protocol timing; inspect actual Vm separately from the command. Do not infer the command from Vm. If no independent command-voltage channel is available, retain the manual command log and label the corresponding verified plateaus; an undocumented command is not eligible for a command-axis I–V point.
6. Stop and save before changing the backend or circuit. Return to the reference holding potential before leaving VC; then restore neutral CC injection and appropriate physical knob ownership before disconnecting. Retain all excluded trials and their reasons.

### Measurements and theoretical predictions

In [Align & Average](../data-analysis/alignment-and-averaging.md), review individual steps (or annotate stable plateaus manually when no reliable alignment channel is present). Use the main clamp-current response and [Step Summary](../data-analysis/step-measurements.md) with the recorded command-voltage axis when available. Choose the absolute late mean current for an I–V curve, and separately calculate baseline-relative changes. Use the same late window for all trials. Report the mean and sample SD across eligible repeats and the number of excluded trials. For manual measurements, record the exact window bounds and source filename. Reject clipped, interrupted, nonfinite or insufficiently settled windows; do not count them as zero current.

For a default cell equilibrated at -70 mV, the analytical unsaturated predictions are:

| Command (mV) | Late Vm (mV) | Late clamp current (nA) | Instantaneous current at step onset (nA) |
| ---: | ---: | ---: | ---: |
| -80 | -79.9010 | -0.019802 | -2.0 |
| -75 | -74.9505 | -0.009901 | -1.0 |
| -65 | -65.0495 | +0.009901 | +1.0 |
| -60 | -60.0990 | +0.019802 | +2.0 |

The table is calculated, not acquired data. The onset values are continuous-time predictions, **not** expected sample peaks: the -70 to -60 mV step produces approximately +1.26631 nA averaged over the first 0.1 ms in the default access solver. The ideal solver would report +2.02 nA for the same first interval (2 nA capacitive plus 0.02 nA leak), then +0.02 nA. Host command transitions and telemetry alignment may further obscure the first bin. Compare the early transient qualitatively unless the effective transition tick and sampling coverage are established. At steady state compare command-based I–V slope $1/(R_m+R_a)$ with actual-Vm-based slope $1/R_m$; the expected values are approximately 1.9802 and 2.0000 nA/V respectively (0.0019802 and 0.0020000 nA/mV). The zero-current crossing is the leak reversal in this isolated circuit. Do not fit a biological conductance from a modelled response or interpret the capacitive peak as a channel current.

| Trial / file | Command (mV) | Late Vm (mV) | Late current (nA) | Cmd minus Vm (mV) | Valid / exclusion |
| --- | ---: | ---: | ---: | ---: | --- |
| Negative step | | | | | |
| Positive step | | | | | |

### Advanced extension — circuit parameters and ideal clamp (V3 firmware or analytical calculation)

These are predicted interventions for a compatible, independently validated V3 serial test harness, not a required student GUI workflow. Do not open a second serial terminal while the desktop GUI owns the port. The V3 command parser accepts `VCP Cm Rm Ra EL`, `VCL Imin Imax`, and `VCI 0|1` (0 Access, 1 Ideal). Acceptance is internal, not an ordinary text ACK; use the supported diagnostic/test workflow to establish effective parameters before acquiring data. If that harness is unavailable, perform the extension analytically. Restore the default circuit parameters and access mode through the same verified harness before returning the board to normal use. Save each changed parameter set as a separate condition, since a raw CSV alone need not describe firmware-only configuration changes.

Use the same -70 to -60 mV step, one parameter changed at a time, after a settled holding period. All rows below are unsaturated theoretical predictions, not hardware results.

| Condition | $C_m$ (pF) | $R_m$ (MΩ) | $R_a$ (MΩ) | $\tau_{VC}$ (ms) | Late $I$ (nA) | Late Vm (mV) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Reference | 20 | 500 | 5 | 0.09901 | 0.019802 | -60.0990 |
| Larger capacitance | 100 | 500 | 5 | 0.49505 | 0.019802 | -60.0990 |
| Smaller membrane resistance | 20 | 250 | 5 | 0.09804 | 0.039216 | -60.1961 |
| Larger access resistance | 20 | 500 | 20 | 0.38462 | 0.019231 | -60.3846 |

Increasing capacitance prolongs charging without changing steady current; decreasing membrane resistance increases steady leak; increasing access resistance reduces initial current and increases steady voltage error. Compare the ideal and access predictions separately. If current limiting occurs, the single-exponential unsaturated formula no longer describes the complete transient; the firmware solves clipped linear segments and reports interval-mean currents. Do not deliberately use large steps or change limits in the standard practical. If estimating kinetics, prefer a resolved, unsaturated transient and compare endpoint Vm to an exponential; retain the initial voltage, true onset and fit interval. A numerical fit to a few default samples is not independent validation of capacitance.

### Pilot acceptance record

| Check | Evidence to retain | Status before pilot |
| --- | --- | --- |
| PVC-01 — Source and circuit | Version, Passive mode, verified circuit/defaults, access mode, neutral other inputs | Pending |
| PVC-02 — Baseline and polarity | Reference and both step signs, actual Vm and clamp current | Pending |
| PVC-03 — Complete observations | Saved files, command evidence, accepted durations, gap and settling checks | Pending |
| PVC-04 — Quantitative relationship | Late Vm, late I, voltage error, per-level eligible counts and labelled I–V axes | Pending |
| PVC-05 — Transient interpretation | Model-time interval, endpoint versus interval-mean distinction; no unsupported peak estimate | Pending |
| PVC-06 — Optional advanced extension | Analytical result or separately documented verified harness and restored settings | Pending / optional |
| PVC-07 — Finish | Raw files retained, neutral CC restored, conclusions limited to simulated circuit | Pending |

Implementation references: [V3 passive solver](https://github.com/OpenSourceNeuro/Spikeling/blob/72d9e07e4717ccd79084392f06b6968ccee2a1bc/Firmware/Spikeling_V3/VoltageClamp_functions.h), [V3 serial handlers](https://github.com/OpenSourceNeuro/Spikeling/blob/72d9e07e4717ccd79084392f06b6968ccee2a1bc/Firmware/Spikeling_V3/Serial_functions.h), [desktop solver](https://github.com/OpenSourceNeuro/Spikeling/blob/72d9e07e4717ccd79084392f06b6968ccee2a1bc/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/features/emulator/models.py), and [voltage-step generation](https://github.com/OpenSourceNeuro/Spikeling/blob/72d9e07e4717ccd79084392f06b6968ccee2a1bc/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/features/stimulus_generator/intensity_steps.py). For the scientific distinction between model current and biological measurement see [Concepts](../user-guide/concepts.md).

---

## Lab VC-2 — Active voltage clamp and virtual pharmacology

!!! warning "Pilot protocol — not a validated laboratory handout"
    This experiment targets the V3 active VC implementation and its desktop counterpart reviewed at `72d9e07e4717ccd79084392f06b6968ccee2a1bc`. Allow 45–60 minutes after setup. Run VC-1 first. The protocol settings and analysis windows are proposed, not hardware acceptance results. Legacy V2 VC is not interchangeable. All drug concentrations are numerical model parameters, not instructions for dosing a biological preparation.

### Question and learning outcomes

How does a depolarising voltage command recruit time-dependent Na and K conductances, and how do selective numerical perturbations change the reported clamp current? Predict the early and late current components before observing the traces. Distinguish voltage activation, time-dependent inactivation, leak and capacitive current; construct a command-voltage/current relationship; report a drug-sensitive difference without claiming that it isolates an ionic current. Use the same backend throughout a comparison.

### Active teaching model and current convention

The active VC model couples the passive circuit from VC-1 to HH-like sodium activation $m$, sodium inactivation $h$ and potassium activation $n$. These dimensionless gates evolve towards voltage-dependent steady states with voltage-dependent rates. The instantaneous outward-positive ionic currents are

$$
I_{Na}=\bar g_{Na}(1-B_{TTX})m^3h(V_m-E_{Na}),\qquad
I_K=\bar g_K(1-B_{TEA})n^4(V_m-E_K).
$$

Here maximal conductance is in µS, voltage in mV and current in nA. Defaults are $\bar g_{Na}=0.240\ \mu\mathrm{S}$, $\bar g_K=0.072\ \mu\mathrm{S}$, $E_{Na}=+50\ \mathrm{mV}$ and $E_K=-77\ \mathrm{mV}$. The leak circuit retains the parameters in VC-1. The HH kinetics follow the canonical 6.3 °C rate equations with reduced teaching-cell conductances, not a fit to a particular preparation. In the V3 solver and desktop implementation a nominal 0.1 ms step uses four 0.025 ms substeps: advance gates for half a substep, solve the circuit with frozen conductances, then advance gates again. Firmware uses interpolated gate tables in production; the desktop evaluates cached analytic rates at rounded voltages. There is no Izhikevich spike reset in this active VC solver.

The reported clamp current is supplied inward by the clamp and balances outward ionic/leak/receptor current and capacitive charge, less independently supplied inward current. Consequently a negative late or transient clamp current may reflect net inward ionic current; do not identify a channel from the sign alone. The recording reports interval-mean total clamp current and endpoint Vm, not individually resolved Na, K, leak and capacitive currents. Finite access resistance and current compliance can cause actual Vm to differ considerably from the command. Do not equate the active model with a biological amplifier or assume a good voltage clamp merely because the command is fixed.

### Virtual drug settings

The implemented Hill fraction is $B=C/(C+IC_{50})$ (exponent one). The active VC pathway uses TTX to reduce maximal Na conductance and TEA to reduce maximal K conductance; the CC pharmacology pathway instead changes the phenomenological spiking dynamics. Do not transfer CC effects or the other intrinsic drug mechanisms into this active VC interpretation.

| Condition | TTX (nM) | TEA (mM) | Expected available maximal Na / K conductance |
| --- | ---: | ---: | --- |
| Control | 0 | 0 | 100% / 100% |
| TTX | 92.0 | 0 | 9.09% / 100% |
| TEA | 0 | 5.00 | 100% / 9.09% |
| Optional both | 92.0 | 5.00 | 9.09% / 9.09% |

The model IC50 values are 9.2 nM and 0.5 mM respectively. The proposed high concentrations are ten times the model IC50 and therefore produce 90.91% blockade, **not complete block**. An enabled concentration of one IC50 gives 50% blockade. Inspect the active control/toggle and concentration, keep the other drugs disabled, and use Clear all drugs between conditions. The numerical dose-response is a teaching simplification; it does not imply physiological selectivity or predict experimental drug potency. Apamin and 4-AP do not enter the active VC Na/K reserve factors; other receptor and presynaptic effects are outside this isolated-cell exercise.

### Setup and acquisition

| Parameter | Proposed starting configuration |
| --- | --- |
| Backend and solver | Compatible V3 or desktop emulator, Active membrane, default finite access |
| Holding / gap / post-stimulus | -70 mV |
| Absolute test commands | -60, -40, -20, 0 mV (four steps, +20 mV increment) |
| Pre-stimulus / step / inter-step / post-stimulus | 100 / 40 / 100 / 100 model ms |
| Repeats | Three loops per condition; retain actual accepted trial counts |
| Analysis windows | Last 20 ms of holding, early 0.5–10 ms after onset, late 30–40 ms (offset excluded for late means) |
| Other settings | Fixed speed, zero noise/photogain, disconnected or disabled synapses, neutral external input, all other drugs off |

1. Follow VC-1 to establish the isolated passive baseline, confirm compatible versions and command evidence, and save that reference separately if desired. Stop recording before selecting Active. Enable the Patch holding control at -70 mV. Wait for a stable Vm/current and gating history; do not assume holding current is zero in the active model. Check control ownership and actual input values.
2. In Stimulus Generator use the dedicated **Voltage steps** mode (not percentage Steps). Create the four-step family using the table, with a -70 mV holding level for all pre/gap/post periods. Save the original protocol CSV, including step markers; preview absolute commands and times. Use three loops, keep speed fixed, and choose a unique recording name. On the board, dedicated playback sends absolute voltage commands; actual transitions and scheduling must be checked, not inferred from the preview. On a build lacking the dedicated protocol, manual holding changes can demonstrate late responses but cannot establish a controlled fast kinetic or matched early-window protocol unless timing and command evidence are independently available.
3. Run a drug-free control. Start recording before applying the protocol, verify each actual command and observed plateau, and retain the complete recovery. Stop playback/recording and preserve the CSV and matching metadata. Record the solver/model, version, speed, drug states and stimulus definition.
4. Return to -70 mV, enable TTX at 92 nM in Pharmacology (all other drugs off), allow the state to settle and repeat the **same** protocol in a new recording. Clear all drugs, re-establish holding and repeat with TEA at 5 mM. If possible repeat the drug-free condition after clearing; compare initial and final control to assess history or drift. Do not change solver, membrane model or drug settings during a condition's recording. If the holding baseline does not recover, extend settling and record the deviation rather than conceal it.
5. Reopen each recording and validate time, units, sidecar association, expected command evidence, finite values and full observation windows. Preserve all exclusions; interrupted playback, unstable commands and inadequate recovery must not be interpreted as genuine drug effects. Board command evidence may be unavailable or only settled rather than precise at transition. Use manually logged plateaus for late descriptive comparisons if command data are unavailable; do not construct an unsupported fast difference I–V curve. Check actual Vm in each condition; look for loss of clamp control/current-limited behaviour. Do not assert the absence of saturation from a standard CSV alone.
6. Stop and save; clear drugs, restore holding, return to neutral CC and appropriate physical ownership, and disconnect/stop the emulator. Keep raw files and metadata separate from derived results.

### Measurements and pharmacological subtraction

Use [Align & Average](../data-analysis/alignment-and-averaging.md) to review complete individual sweeps, and [Step Summary](../data-analysis/step-measurements.md) with the actual recorded command-voltage axis and main clamp-current response. Compare the absolute late mean current over the final 10 ms and baseline-relative peak inward/outward changes in the active interval. The whole-step extrema may include charging current, so use the explicitly defined early window for kinetic comparisons and export/inspect aligned traces if necessary. Retain the actual Vm trace and command-minus-Vm error in each condition; the early window does not guarantee complete removal of capacitance or capture of the sodium peak. Report counts and sample SD across eligible repeated sweeps, not biological replicates.

In Neuron Data Analysis **Compare**, choose VC pharmacology, the control as Reference, the blocked recording as Comparison, the command-voltage input and main clamp current. Match groups by holding, command change and duration, review rejected/ambiguous groups, and select **Reference − Comparison** for the trace difference. Check both traces on the same supported relative-time grid; do not bridge gaps or extrapolate. If no comparable command group exists, report that rather than subtracting unrelated responses. The difference is

$$
\Delta I_{\mathrm{drug}}(t)=\overline I_{\mathrm{control}}(t)-\overline I_{\mathrm{drug}}(t).
$$

For TTX, measure the signed minimum of the difference within the proposed 0.5–10 ms window and its time. The Difference I–V view reports this minimum, not a guaranteed inward current. For TEA, examine the late mean difference over $[30,40)$ ms externally from the supported aligned traces, or subtract the comparable late means with the sign stated. Do not use the minimum as a substitute for the late mean. Check window coverage, timing, matching and counts; report missing results as undefined. The GUI's scalar summary delta is always Comparison minus Reference even if trace subtraction is reversed, so negate that scalar if deriving control minus drug from it. The known translated Difference I–V key issue may require the English GUI; see [Comparative experimental analysis](../data-analysis/comparative-analysis.md) for method and limitations.

A synthetic arithmetic example: a control current of -3 nA and a TTX-condition current of -0.5 nA at the same relative time give a control-minus-TTX difference of -2.5 nA. A control late current of +2 nA and a TEA-condition late current of +0.4 nA give +1.6 nA. These are illustrative calculations, not acquisition results. A difference of peaks is not the peak of a difference trace.

Under ideal clamp with identical actual voltage histories, initial gate states, inputs and circuit parameters, the gate evolution is identical across conditions and the model's drug effect is a conductance multiplier. Under finite access, reducing conductance alters Vm, driving forces and gate history, so control-minus-drug includes changes in other ionic, capacitive and leak currents. No automatic leak subtraction, series-resistance correction or compensation is performed by Compare. Label the result **TTX-sensitive** or **TEA-sensitive total clamp-current difference** rather than isolated $I_{Na}$ or $I_K$. A passive-minus-active recording is also not a channel-specific subtraction. Do not divide a finite-access difference by the nominal block fraction to infer the unblocked channel current.

### Expected observations and discussion

At suitable depolarising commands, Na activation and subsequent inactivation can produce an early inward component, while delayed K activation produces sustained outward current. TTX should reduce the Na conductance; TEA should reduce the K conductance. Their effects on total current need not be monotonic at every command and time. The earliest bin can be dominated by charging, and at weak depolarisation an inward net minimum may be absent. Compare voltage error as well as current. A long holding/recovery period helps restore gating but does not prove identical initial states. Treat unexpected responses as observations to investigate, not grounds for excluding otherwise valid sweeps.

| Command / condition | Valid repeats | Early signed difference minimum (nA) / time (ms) | Late current (nA) | Late control − drug (nA) | Vm error / exclusions |
| --- | ---: | --- | ---: | ---: | --- |
| -60 mV / TTX | | | | | |
| -40 mV / TTX | | | | | |
| -20 mV / TEA | | | | | |
| 0 mV / TEA | | | | | |

Ask students why the current at -70 mV may not be zero, why TTX does not remove every inward or early current, why the same voltage command can produce different actual Vm, and why changing subtraction direction changes extrema. For optional activation/inactivation work use separately designed conditioning-voltage families with a fixed test command and verified recovery; the simple voltage family here is not a measurement of a steady-state gating curve. The ideal-clamp firmware extension in VC-1 can illustrate the idealised comparison only with a verified harness; the desktop solver is access-only.

### Pilot acceptance record

| Check | Evidence to retain | Status before pilot |
| --- | --- | --- |
| AVC-01 — Configuration | Backend/version, Active, solver/default circuit, neutral other inputs and verified drug settings | Pending |
| AVC-02 — Protocol | Complete identical command families and recovery, validated recordings with units and settings | Pending |
| AVC-03 — Baseline and comparison | Actual holding Vm/current, matched groups, exclusions, counts and command stability | Pending |
| AVC-04 — TTX | Early control-minus-TTX trace, signed minimum/time if supported, actual Vm difference | Pending |
| AVC-05 — TEA | Late mean control-minus-TEA, actual Vm difference and explicit sign | Pending |
| AVC-06 — Interpretation | Capacitive and finite-access limitations, partial blockade, no channel-isolation claim | Pending |
| AVC-07 — Finish | Drug-free recovery check if performed, raw/derivative separation, neutral CC restored | Pending |

Implementation references: [V3 active solver](https://github.com/OpenSourceNeuro/Spikeling/blob/72d9e07e4717ccd79084392f06b6968ccee2a1bc/Firmware/Spikeling_V3/VoltageClamp_functions.h), [V3 Hill inhibition](https://github.com/OpenSourceNeuro/Spikeling/blob/72d9e07e4717ccd79084392f06b6968ccee2a1bc/Firmware/Spikeling_V3/Pharmacology_functions.h), [solver integration](https://github.com/OpenSourceNeuro/Spikeling/blob/72d9e07e4717ccd79084392f06b6968ccee2a1bc/Firmware/Spikeling_V3/Clamp_functions.h), [desktop models](https://github.com/OpenSourceNeuro/Spikeling/blob/72d9e07e4717ccd79084392f06b6968ccee2a1bc/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/features/emulator/models.py) and [Comparative experimental analysis](../data-analysis/comparative-analysis.md). The block fractions and arithmetic predictions were checked independently; the hardware and emulator protocol pilots remain pending.

---

!!! note "Remaining activities"
    Labs 1–6 below are preliminary activity outlines retained for subsequent protocol redevelopment. They are not validated settings; follow the current user guide for the actual controls and routes. Durations refer to model time unless explicitly stated otherwise.

## **Lab 1 — Step protocol: excitability and firing rate**

**Question:** How does firing rate depend on input amplitude?

**Inputs:** GUI **Steps** stimulus routed as **Current** (or manual DC steps)

### Steps
1. Route stimulus to **Current**.
2. Choose a simple step: baseline → step → baseline (e.g., 1–2 s step).
3. Run multiple step amplitudes (increasing strength).
4. Keep neuron mode fixed.

### What to measure
- spike count during the step
- mean firing rate during the step (spikes / second)

### Expected observations
- increased step amplitude increases firing rate
- spiking may show adaptation (rate decreases over time during the step)

---

## **Lab 2 — Spike-frequency adaptation (early vs late rate)**

**Question:** Does firing rate remain constant under constant drive?

Follow [Adaptation and firing patterns](adaptation-and-firing-patterns.md) for the full NPH-06 pilot protocol. Compare Tonic Spiking and Spike Frequency Adaptation with noise and other input pathways disabled. Pilot a shared direct Patch command or a verified current stimulus; do not equate percentages and model-current units.

Record at least 500 ms baseline, a reviewed 1500 ms active step and at least 500 ms recovery in model time; repeat three eligible trials per setting. Count crossings in the first and final 200 ms of the active step, calculate rates in Hz and compute `(early − late) / early` only when both windows are valid and the early rate is positive. Valid late silence gives AI = 1; acceleration yields a negative value; early silence or invalid coverage leaves AI undefined. Examine complete within-step ISIs and first-spike latency separately. Compare individual outcomes and retain undefined values and exclusion reasons.

**Expected observation:** adaptation can decrease firing rate despite a sustained depolarising input. Its magnitude is state-, preset- and protocol-dependent; it need not increase with drive. These are model observations, not evidence for a specific biological conductance. The detailed protocol defines the proposed pilot acceptance checks.

---


## **Lab 3 — Subthreshold dynamics and resonance (optional extension)**

**Question:** Does the neuron respond preferentially to certain frequencies?

**Inputs:** sine wave or chirp stimulus at subthreshold amplitude

### Steps
1. Set injected current so Vm is below threshold (no spikes).
2. Apply a small sine wave (or chirp) stimulus.
3. Observe the amplitude of Vm oscillations as frequency changes.

### What to look for
- Vm response may grow at certain frequency ranges (resonance-like behaviour)
- responses may depend strongly on neuron mode

!!! note
    This is an advanced conceptual lab. If short on time, run it as a demonstration.

---

## **Lab 4 — Noise and stochastic spiking**

Use the controlled [noise-dependent excitability practical](excitability-and-threshold.md#part-d-noise-makes-threshold-probabilistic) for the full repeated-trial experiment. Fix CC, preset, Patch bias, probe and recovery, enable GUI Noise at zero, then compare documented nonzero levels. Measure the current SD in an isolated reference, and compare the probe-window rate and response fraction with a matched no-probe control. Report conditional first-spike latency and jitter only for responding trials; retain valid silent trials and record spontaneous pre-probe activity separately. Do not assume rate or jitter always increases with noise. Gaussian current noise is not probabilistic synaptic release. For a short demonstration, show representative traces and state explicitly that a few observations do not estimate response probability reliably.

---

## **Lab 5 — Synaptic input as a current source (two-unit coupling)**

**Question:** How do excitatory vs inhibitory synapses affect postsynaptic spiking?

**Inputs:** presynaptic spiking from another unit (or emulator auxiliary neuron)

### Steps (hardware)
1. Connect: **Axon output (Unit A) → Synapse input (Unit B)**.
2. Make Unit A spike reliably (inject current).
3. Set synapse gain on Unit B:
   - positive (excitatory) then negative (inhibitory)
4. Observe changes in Unit B Vm and spiking.

### Steps (emulator)
1. Configure **Auxiliary Neuron 1** to spike.
2. Enable **Synapse main neuron**.
3. Set synapse sign/gain and observe the main neuron output.

### What to measure
- probability of postsynaptic spikes per presynaptic spike train
- change in baseline Vm under sustained synaptic drive
- suppression effects under inhibition

---

## **Lab 6 — “Design your own protocol” (capstone mini-lab)**

**Question:** Can students propose and test a hypothesis about excitability?

### Example hypotheses
- “This neuron responds more strongly to low frequencies than high frequencies.”
- “Inhibition can prevent spiking even when DC current is above threshold.”
- “Noise increases spike-time variability but not mean Vm.”

### Requirements (student checklist)
- write a one-sentence hypothesis
- choose a stimulus waveform that tests it (Steps, sine, chirp, noise)
- record one dataset
- compute one metric
- interpret results in 3–5 sentences

---

## **Practical notes (common issues)**

!!! tip "Start simple"
    If results are confusing, disable everything except one input pathway:
    **no noise, no light, no synapses** — then add one pathway at a time.

- If traces clip or look unstable, reduce stimulus strength and confirm grounding/cables.
- If the device stops streaming, press **Reset** and re-connect in the GUI.
- For teaching at scale, use emulator mode first to standardise expectations.

---

## **What to read next**

- Structured activities by topic:
  - [Excitability and threshold](excitability-and-threshold.md)
  - [Adaptation and firing patterns](adaptation-and-firing-patterns.md)
  - [Synapses and inputs](synapses-and-inputs.md)
  - [Network with two units](network-two-units.md)

- How to record and analyse:
  - [Recording and export](../user-guide/recording-and-export.md)
  - [Python quickstart](../data-analysis/python-quickstart.md)
