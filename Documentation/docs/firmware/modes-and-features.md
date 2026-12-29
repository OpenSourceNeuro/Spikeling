# Modes and features

Spikeling implements a programmable model neuron with physical input and output pathways. This reference describes the firmware algorithms, their experimental interpretation and their limitations. It is not a description of a biological acquisition amplifier or a validated model of any specific cell type.

The V3 implementation described here is based on the [audited firmware source at `d0414d92`](https://github.com/OpenSourceNeuro/Spikeling/tree/d0414d929ed159027a60d3016fe23f8c4a1a94f5/Firmware/Spikeling_V3). Features in later local development or earlier releases may differ. The archived V2.5 firmware is a separate implementation; the modernised V2 targets inherit the scientific architecture, with separate H7 original V2 and M2.5 genuine V2.5 functional acceptance. H7 includes CC/VC, STP, pharmacology and stimulus workflows, not exhaustive numerical validation or proof of identical electrical transfer functions. V3-specific parameters, native USB behaviour and hardware capabilities must not be assumed for V2; consult [Firmware overview](index.md) and [Hardware revisions](../hardware/revisions.md) before comparing results across generations.

## Izhikevich model

The preset corrections in this section supersede the corresponding baseline
behaviour at the historical audit checkpoint above. They apply to the
modernised V2, V2.5 and V3 firmware and corresponding desktop models.
The remaining historical source references retain their original scope.

### Continuous model and interpretation

In baseline current clamp (CC), with pharmacology disabled, the firmware advances the two-variable Izhikevich model. The conventional form (with built-in exceptions described below) is:

```text
 dv/dt = 0.04 v² + 5 v + 140 - u + I
 du/dt = a (b v - u)
 if v >= 30: v <- c; u <- u + d
```

The equations are a phenomenological description of neuronal excitability, rather than a reconstruction of individual channel conductances. Model voltage is represented in mV and the integration interval in model ms; CC current is in legacy model units, not a directly measured current in amperes. The numerical coefficients belong to this particular model convention; do not substitute physical SI values into the equation without an explicit unit conversion.

| Symbol | Role |
| --- | --- |
| `v` | Internal membrane-voltage state (model mV) |
| `u` | Recovery variable; effective feedback on excitability |
| `I` | Total selected input current in legacy model units |
| `a` | Rate of recovery dynamics |
| `b` | Coupling of recovery to voltage |
| `c` | Post-spike voltage reset (model mV) |
| `d` | Increment of the recovery variable at reset |
| `v_rest` | Spikeling-specific initial/reference voltage (model mV), not a fifth parameter of the original equations |

The qualitative effect of one parameter depends on the others, the initial state and the stimulus protocol. The preset reference voltage is not guaranteed to be an equilibrium: for constant input an unconstrained equilibrium of the conventional form requires both `u = b*v` and `0.04*v² + (5-b)*v + 140 + I = 0`. Its existence and stability depend on the parameters and input.

Scientific provenance: [Izhikevich, Simple model of spiking neurons (2003)](https://doi.org/10.1109/TNN.2003.820440) and [Baden et al., Spikeling (2018)](https://doi.org/10.1371/journal.pbio.2006760). The five corrected demos are grounded in [Izhikevich, Which model to use for cortical spiking neurons? (2004)](https://doi.org/10.1109/TNN.2004.832719) and the author's [Figure 1 MATLAB demonstration](https://www.izhikevich.org/publications/figure1.m), panels G, L, R, S and T. These corrections do not assert identical trajectories for all original stimulus protocols.

### Discrete integration in V3

The baseline CC branch in [`Spikeling_V3.ino`](https://github.com/OpenSourceNeuro/Spikeling/blob/d0414d929ed159027a60d3016fe23f8c4a1a94f5/Firmware/Spikeling_V3/Spikeling_V3.ino) uses sequential first-order Euler updates. For an ordinary model step of `h = 0.1 ms`:

```text
 v_star = v_n + h * (0.04*v_n*v_n + 5*v_n + 140 - u_n + I_n)
 u_star = u_n + h * a * (b*v_star - u_n)
 if v_star >= 30:
     v_next = c
     u_next = u_star + d
 else:
     v_next = v_star
     u_next = u_star
 v_next = max(-110, v_next)
```

The recovery update uses the newly integrated voltage, not `v_n`. Reset is applied after both integration updates, followed by the lower voltage bound. There is no independent `+100 mV` clamp in this baseline integration branch: `Vm_max` is the analogue encoding endpoint. Neither the numerical timestep nor the output thresholds are biological firing thresholds.

This pseudocode is for finite, ordinary baseline CC inputs only; it is not a general numerical stability guarantee. There is no adaptive step-size solver. The five corrected built-ins have the targeted numerical containment described below; this is not general non-finite-state recovery. The separate pharmacology and VC branches must not be reproduced using these equations alone.

For example, the tonic-spiking preset after explicit selection starts at `v = -70`, `u = -14`. With a constant `I = 10`, its first integration step gives `v_star = -69`, `u_star = -13.9996`, with no reset. This is a calculation from the equations, not a measured board result.

Model time and wall time remain distinct: the default 2 ms scheduled wall interval advances 0.1 ms of model time per executed step. Changing board speed does not change the ordinary model step or the five-tick inhibition-induced integration cadence below. See [Configuration](configuration.md) and [Specs](../reference/specs.md) for numerical and timing definitions.

### Initial conditions and preset selection

At cold startup, `General_settings.h` selects TonicSpiking, initialises `v` to the preset `v_rest` and initialises `u = b*v_rest`. Explicitly selecting a preset through `NEU` or loading custom parameters through `NE` invokes `applyNeuronParameters()` in `Serial_functions.h`, which sets `u = b*v_rest` (except ID 17, which starts at -16), `v = v_rest`, `v_out = v`, clears total current and clamp current, and resets intrinsic pharmacology. In VC it also resets the solver and returns command-source selection to HoldingPlusInput.

Cold startup now matches the explicit default-preset membrane and recovery initial conditions. It does not necessarily match other runtime states after a preset change. For comparisons use a documented initialisation procedure, allow an appropriate baseline interval, and record other active inputs and overrides. Selecting a neuron is not a complete reset of every independent experimental subsystem.

### Internal voltage, numerical reset and exported spikes

`CurrentClamp_functions.h` returns an explicit numerical reset event from the conventional Izhikevich step. `renderSpikeOutputs()` uses that event (or the verified pharmacological CC event) to export +30 mV for the event tick; otherwise it exports the internal voltage. The -30 mV constant is a graded LED endpoint, not a spike-detection threshold. VC does not emit ordinary CC spike events.

| State | Internal voltage | Rendered output |
| --- | --- | --- |
| CC without event | Integrated voltage | Internal Vm; TTL LOW |
| Conventional CC reset | Reset to c (subject to lower bound) | +30 mV; TTL HIGH |
| Pharmacological CC verified event | Model reset | +30 mV; TTL HIGH |
| VC | Last accepted solver voltage | Simulated Vm; TTL LOW |

`SpikeIO_functions.h` inserts a LOW transition before a consecutive event when the output is already HIGH, so adjacent model reset events request distinct rising edges. The HIGH ordinarily spans a model interval; the short inter-event LOW is not a fixed-width timing pulse. The actual electrical waveform and receiver's edge capture require measurement. A displayed +30 mV sample alone is not an unambiguous spike identifier: a non-event voltage may share that value, and telemetry can be omitted or lost. Older V3 used a post-update voltage threshold; do not compare that historical event count with the current reset-based implementation without accounting for the difference.

### Built-in neuronal presets

The following corrected values and zero-based identifiers match the modernised firmware tables in `Izhikevich_parameters.h` and desktop table in `neuron_presets.py`. The table contains 20 valid entries; `Count` is an enum sentinel, not a selectable model.

| ID | Preset | a | b | c (mV) | d | v_rest (mV) |
| ---: | --- | ---: | ---: | ---: | ---: | ---: |
| 0 | Tonic spiking | 0.02 | 0.20 | -65 | 6 | -70 |
| 1 | Phasic spiking | 0.02 | 0.25 | -65 | 6 | -64 |
| 2 | Tonic bursting | 0.02 | 0.20 | -50 | 2 | -70 |
| 3 | Phasic bursting | 0.02 | 0.25 | -55 | 0.05 | -64 |
| 4 | Mixed mode | 0.02 | 0.20 | -55 | 4 | -70 |
| 5 | Spike-frequency adaptation | 0.01 | 0.20 | -65 | 8 | -70 |
| 6 | Class 1 | 0.02 | -0.10 | -55 | 6 | -60 |
| 7 | Class 2 | 0.20 | 0.26 | -65 | 0 | -64 |
| 8 | Spike latency | 0.02 | 0.20 | -65 | 6 | -70 |
| 9 | Subthreshold oscillations | 0.05 | 0.26 | -60 | 0 | -62 |
| 10 | Resonator | 0.10 | 0.26 | -60 | -1 | -62 |
| 11 | Integrator | 0.02 | -0.10 | -55 | 6 | -60 |
| 12 | Rebound spike | 0.03 | 0.25 | -60 | 4 | -64 |
| 13 | Rebound burst | 0.03 | 0.25 | -52 | 0 | -64 |
| 14 | Threshold variability | 0.03 | 0.25 | -60 | 4 | -64 |
| 15 | Bistability | 0.10 | 0.26 | -60 | 0 | -61 |
| 16 | DAP (depolarising afterpotential) | 1.00 | 0.20 | -60 | -21 | -70 |
| 17 | Accommodation | 0.02 | 1.00 | -55 | 4 | -65 |
| 18 | Inhibition-induced spiking | -0.02 | -1.00 | -60 | 8 | -63.8 |
| 19 | Inhibition-induced bursting | -0.026 | -1.00 | -45 | -2 | -63.8 |

Three pairs have identical five-parameter tuples: IDs 0/8, 6/11 and 12/14. For the same initial conditions, model implementation and deterministic stimulus, these pairs produce the same model trajectory. Their names describe intended experimental demonstrations; they are not distinct intrinsic parameterisations. To demonstrate the different phenomena, use the appropriate stimulus protocols rather than assuming preset selection alone changes the dynamics. Do not deduplicate or reorder the IDs: the GUI may depend on their identities.

### Built-in equation and integration exceptions

- IDs 6 (Class 1) and 11 (Integrator) use the voltage field `0.04*v² + 4.1*v + 108 - u + I`, with conventional recovery.
- ID 17 (Accommodation) uses `du/dt = a*b*(v+65)` and initial recovery -16. The recovery update still uses the newly integrated voltage.
- IDs 18 and 19 use negative recovery-rate coefficients and the published 0.5 ms Euler interval. The 0.1 ms sample, input, synaptic and telemetry clock is retained: every five sample ticks, integrate once using the mean input current; hold the internal voltage on the intervening ticks without emitting a spike. Preset selection or CC/VC transition discards a partial interval. The original demonstration has a high positive tonic input (80 model units, reduced to 75 during the inhibitory interval); zero current is not the reference baseline. A controlled finite-duration test verifies separated bursts at the reference cadence rather than asserting stability for arbitrary inputs.
- The conventional and intrinsic-pharmacology CC paths use the same selected equation variant and cadence; this does not establish biological validation of drug effects for these special presets. In VC the dormant CC recovery state uses stable relaxation with `abs(a)`, not the negative-rate CC equation. The separate VC circuit is unchanged.

**Numerical containment.** For IDs 6, 11, 17, 18 and 19, reject a step before spike reset if the integrated voltage or recovery is non-finite or has magnitude greater than 1,000,000 in its respective model units. This is a conservative computational bound, not a physiological limit. On the board, a fault latches CC output at the preset reference voltage, suppresses spikes, and omits invalid samples (counted by the existing solver-omission diagnostic); explicitly select a built-in or custom neuron to reinitialise it. VC remains a separate solver. The emulator stops with an error; the generator rejects an unstable preview. No automatic restarting or fabricated recovered traces are used.

### Custom neuron parameters

`NEU` selects a validated zero-based index. `NE` accepts four numeric parameters (`a`, `b`, `c`, `d`) and retains the current `v_rest`. A custom neuron is marked with `selected_model = -1` and the derived `isCustomModel()` state. It retains the conventional equations and 0.1 ms integration regardless of parameter resemblance to a built-in. The legacy CSV cannot encode the special built-in identity; use the built-in selection rather than exporting such a model as custom. The parser validates all four bounds (a 0–1, b -2–2, c -100–29 mV, d -100–100) and rejects missing or trailing parameters; acceptance does not guarantee scientific validity or numerical stability. GUI CSV loading can apply other settings via separate commands; do not equate the CSV schema with the `NE` wire format. See [Configuration](configuration.md) and [Serial protocol](serial-protocol.md).

### Reproducible model experiments

For a deterministic reference run, select baseline CC with pharmacology disabled, choose a known preset explicitly, remove or neutralise other input pathways, disable noise, and apply a documented current protocol through a known control source. Record the initialisation method, preset or custom parameters, stimulus onset/duration/amplitude, model timestep, board speed, firmware/GUI revisions and whether the analysed trace is internal voltage, exported voltage or digital events.

Suggested regression checks:

- Compare sequential integration and reset against an independent numerical reference using the same operation order and initial state; allow for floating-point implementation differences.
- Check that zero input, subthreshold drive and sustained drive are interpreted in the correct units, with other inputs held neutral.
- Compare the three identical-preset pairs with identical deterministic inputs.
- Check baseline startup and explicit default-preset selection for matching initial membrane/recovery states.
- Compare numerical reset events with requested TTL rising edges and exported voltage; verify consecutive events and receiver capture independently.
- Verify that changing board speed preserves the model-time interpretation while allowing for realised cadence and telemetry loss.

See [Build and flash](build-and-flash.md) for hardware acceptance, [Calibration](../hardware/calibration.md) for physical measurement, and [First experiment](../quickstart/first-experiment.md) for the teaching workflow. No new hardware traces or numerical acceptance tolerances are claimed in this reference.

## Current clamp and passive voltage clamp

V3 provides two distinct experimental modes. Baseline CC advances the Izhikevich equations described above; pharmacology-enabled CC uses its own intrinsic model. VC instead integrates a passive or active equivalent circuit. The passive solver does not implement a feedback controller around the Izhikevich equations. The archived V2.5 firmware retains a different, PI-based clamp implementation and is not described by the following V3 solver equations.

The authoritative V3 implementations are [`VoltageClamp_functions.h`](https://github.com/OpenSourceNeuro/Spikeling/blob/d0414d929ed159027a60d3016fe23f8c4a1a94f5/Firmware/Spikeling_V3/VoltageClamp_functions.h), [`Clamp_functions.h`](https://github.com/OpenSourceNeuro/Spikeling/blob/d0414d929ed159027a60d3016fe23f8c4a1a94f5/Firmware/Spikeling_V3/Clamp_functions.h), [`Core_functions.h`](https://github.com/OpenSourceNeuro/Spikeling/blob/d0414d929ed159027a60d3016fe23f8c4a1a94f5/Firmware/Spikeling_V3/Core_functions.h) and [`Serial_functions.h`](https://github.com/OpenSourceNeuro/Spikeling/blob/d0414d929ed159027a60d3016fe23f8c4a1a94f5/Firmware/Spikeling_V3/Serial_functions.h) at the audited revision. These are models for teaching, not specifications for a physical patch-clamp amplifier.

### Input routing and current conventions

| Path | Current clamp | Voltage clamp |
| --- | --- | --- |
| Patch command | Injected legacy model current | Holding voltage or direct/step command (mV) |
| External Current-In | Signed legacy model current | Voltage increment in the HoldingPlusInput command pathway |
| Photodiode and noise | Legacy model current | Converted inward current in the equivalent circuit |
| Synapses | Legacy current tails or pharmacological currents | Converted inward current or solver conductance terms |
| Reported total/clamp current | Total injected legacy current | Interval-averaged clamp current (nA) |

`update_AllCurrent()` adds patch current, external Current-In, photodiode, two synaptic contributions and noise in CC. The two patch-related current terms are explicitly zero in VC; Current-In must not also inject current when it serves as a voltage command. Stimulus Out does not itself inject a current into the model: its electrical loopback to Current-In or optical coupling to the photodiode provides a separate physical pathway.

`update_VoltageClamp()` multiplies the remaining legacy current by `vc::Runtime::nA_per_legacy_unit = 0.01`. This is a teaching conversion, not a calibration of a physical input or a general SI interpretation of CC current. In VC, positive clamp current is inward current delivered by the simulated amplifier. Positive leak and receptor currents are outward; positive external inward current reduces the clamp current required for the same voltage trajectory.

### Equivalent circuit and parameter limits

The passive circuit places membrane capacitance `Cm` in parallel with a leak conductance `gL = 1/Rm` with reversal potential `EL`. A command source `Vcmd` connects to the membrane node through access resistance `Rs`. An inward current source and optional receptor conductances act on the membrane node, downstream of `Rs`.

```mermaid
flowchart LR
    Cmd[Command voltage] --> Rs[Access resistance and current limit]
    Rs --> Vm[Membrane voltage]
    In[Inward current] --> Vm
    Vm --> C[Membrane capacitance]
    Vm --> L[Leak conductance and reversal]
    Vm --> G[Optional receptor conductances]
```

This is a functional circuit diagram, not a PCB wiring diagram. The units are mV, model ms, nA, pF, MOhm and uS. In the equations below use `C = Cm/1000` in nF; `1/MOhm` gives uS, `uS*mV` gives nA, and `nF*mV/ms` gives nA.

| Parameter | Default | Accepted values |
| --- | ---: | --- |
| `capacitance_pF` | 20 | 1 to 1000 pF |
| `membrane_MOhm` | 500 | 10 to 10000 MOhm |
| `access_MOhm` | 5 | 0.1 to 100 MOhm |
| `reversal_mV` | -70 | -110 to +80 mV |
| `minimum_nA` | -20 | -100 <= Imin < 0 nA |
| `maximum_nA` | +20 | 0 < Imax <= 100 nA |
| Command voltage | Source-dependent | -110 to +80 mV |
| Model integration interval | 0.1 ms | Fixed in this firmware |

All circuit values must be finite. `VCP Cm Rm Rs EL` and `VCL Imin Imax` validate a proposed parameter set before replacing it. Updating these parameters does not reset the passive cell's membrane voltage. Parameter acceptance is not evidence that every combination is numerically or experimentally useful. These limits apply to the model, not to the physical connectors.

### Finite-access clamp

The passive solver treats the command, inward current and aggregate conductance terms as constant over one numerical interval. With `G = sum(gj)` and `B = sum(gj*Ej)` for any supplied receptors, its equations are:

```text
Iaccess = clip((Vcmd - Vm)/Rs, Imin, Imax)
Ileak = gL*(Vm - EL)
Ireceptor = G*Vm - B
C*dVm/dt = Iaccess + Iin - Ileak - Ireceptor
```

In the unsaturated regime, set `ga = 1/Rs`, `A = gL + G + ga` and `F = gL*EL + B + Iin + ga*Vcmd`. In a saturated regime the access branch becomes a constant current source at the relevant limit: `A = gL + G`, `F = gL*EL + B + Iin + Ilimit`.

For either regime the equation is `C*dVm/dt = F - A*Vm`. The analytical endpoint and interval mean are:

```text
Vinf = F/A
z = A*h/C
V_end = Vinf + (V_start - Vinf)*exp(-z)
V_mean = Vinf + (V_start - Vinf)*(1-exp(-z))/z
```

Here `h` is the duration of a segment of the model interval. The implementation uses `expm1(-z)` for numerical accuracy. The effective unsaturated time constant is `C/(gL + G + ga)`. With no receptor conductances, this is `Cm*(Rm || Rs)/1000` in model ms; the free membrane time constant is `Cm*Rm/1000`.

The finite-access solver splits a tick at compliance boundaries `Vcmd - Imax*Rs` and `Vcmd - Imin*Rs` if the analytical trajectory crosses them. It computes the crossing time from the exponential solution and accumulates the voltage integral and time spent in saturation across segments. The implementation permits at most six segments per tick; a failed step leaves the last valid passive sample intact and raises a solver-fault indication. This is an analytical piecewise solution for the sampled inputs, not an exact solution for arbitrarily time-varying inputs within a tick.

### Ideal clamp

`VCI 0` selects finite access (the default); `VCI 1` selects ideal clamp. In ideal mode the voltage is assigned directly to the command and the voltage used for leak and receptor currents is the command. No finite-access integration or current limiting is performed; the saturation fraction remains zero. Access resistance and the configured current limits therefore do not constrain the ideal current. The parameter set must nevertheless pass the same validation.

The instantaneous ideal voltage transition is represented by its charge divided by the model timestep, not by an experimentally measured amplifier bandwidth or a resolved capacitive waveform. Decreasing the timestep would increase the amplitude of the first-bin capacitive current for the same voltage jump.

### Interval-averaged current and diagnostics

The sample contains the endpoint membrane voltage and the interval-averaged current components:

```text
Icapacitive = C*(V_end - V_start)/dt_ms
Ileak = gL*(V_mean - EL)
Ireceptor = G*V_mean - B
Iclamp = Icapacitive + Ileak + Ireceptor - Iin
```

`V_mean` is the time-weighted mean over the entire interval, or the command in ideal mode. The passive sodium and potassium components are zero. The normal telemetry current field reports `Iclamp` in nA in VC, not the instantaneous access current at the endpoint. `neuron.v` receives the simulated voltage, not the requested command; the extended VC sample additionally carries the applied command. See [Serial protocol](serial-protocol.md).

A nonzero `saturated_fraction` marks current compliance in finite-access mode internally. The current USB protocol does not expose that fraction or the individual solver currents. A rejected VC solve preserves the last accepted membrane state, advances protocol time and omits the scientific sample; BDG counts the omission. Packet quantisation and DAC output may clip independently. Passive VC has no intrinsic Na/K conductances, but conductance-mode synaptic inputs remain supported.

### Worked example: passive voltage step

For the default parameters, no inward or receptor currents, initial `Vm = EL = -70 mV`, and a command step to `-50 mV`, the free membrane time constant is 10 ms and the unsaturated clamp time constant is approximately 0.09901 ms. The initial finite-access current is +4 nA, below the +20 nA compliance limit.

| Quantity | Finite access | Ideal clamp |
| --- | ---: | ---: |
| Membrane voltage at first 0.1 ms endpoint | -57.4103 mV | -50 mV |
| First-bin capacitive current | +2.5179 nA | +4 nA |
| First-bin mean leak current | +0.01467 nA | +0.040 nA |
| First-bin mean clamp current | +2.5326 nA | +4.040 nA |
| Steady-state membrane voltage | -50.1980 mV | -50 mV |
| Steady-state clamp current | +0.03960 nA | +0.040 nA |

These are analytical predictions, not measured board data or acceptance tolerances. The finite-access steady-state offset is expected from the series-resistance voltage drop. The steady-state result follows `Vinf = (ga*Vcmd + gL*EL)/(ga + gL)` in this example. For ideal clamp, the first-bin charge is `20 pF * 20 mV = 0.4 pC`; the mean capacitive current is 4 nA over 0.1 ms.

### Command sources and mode transitions

The solver selection (passive/active), access mode (finite/ideal), experimental mode (CC/VC) and command source are distinct runtime axes. The following table describes the published V3 handlers, not a new protocol specification.

| Command | Effect in VC |
| --- | --- |
| `PC0` | Physical patch potentiometer; HoldingPlusInput source |
| `PC1 value` | Host holding voltage; HoldingPlusInput source still permits external Current-In increments |
| `VCMD value` | Direct absolute voltage; external Current-In does not alter the applied command |
| `VSTEP target delay duration` | Captures the holding voltage and selects a timed command protocol |
| `VCA 0` | Select passive solver |
| `VCI 0` / `VCI 1` | Finite access / ideal clamp |
| `VCM 0` / `VCM 1` | Current clamp / voltage clamp |

`VSTEP` uses model milliseconds, accepts delay from 0 to 60000 ms and duration greater than 0 up to 60000 ms, and requires both to align with the fixed model timestep (subject to the implemented floating-point tolerance). The target applies for `step_start <= tick < step_end`; outside that interval the captured holding voltage applies. The source remains Step after completion until replaced. Command values are limited to the independent VC voltage range. Do not equate the wall-clock arrival of a host command with the model-clock start of its step.

Entering VC resets both solvers transactionally from current Vm, re-anchors scheduling, inherits CC ownership into VC holding ownership, selects HoldingPlusInput, clears the external increment and restarts the VC tick clock. Returning to CC preserves the independently retained CC current and owner, transfers the last accepted VC voltage and clears the increment. Transient pharmacological spike-detection state is cleared on mode transitions. The dormant Izhikevich recovery variable continues stable relaxation towards `b*Vm` during accepted VC steps, using the magnitude of the recovery coefficient even for negative-rate CC presets. See [Configuration](configuration.md).

### Suggested experimental and regression checks

Use a documented firmware and GUI revision, neutralise other input pathways, disable pharmacology for baseline passive experiments, select the passive backend explicitly, and record the holding voltage, step protocol, circuit parameters, current limits, model interval and board speed. Analyse applied command, simulated Vm and clamp current separately.

| Check | Expected interpretation |
| --- | --- |
| Hold at leak reversal with no inputs | Zero steady-state leak and clamp current |
| Small voltage step in finite access | Exponential approach, transient current and expected steady-state voltage error |
| Same step in ideal mode | Immediate model voltage change, first-bin capacitive current and steady leak |
| Change capacitance | Change transient charge and time constant; unchanged steady passive response for fixed resistances |
| Change membrane resistance | Change steady leak and effective circuit time constant |
| Change access resistance | Change finite-access charging and steady voltage error |
| Lower current limits or increase step | Finite-access compliance and slower approach; ideal mode bypasses limits |
| Sustained inward input | Reduced clamp current at fixed ideal Vm; finite-access voltage may shift |
| CC/VC transitions | Correct current units, no ordinary CC spike indication in VC, documented ownership handover |
| Repeat at different board speeds | Same model-time protocol subject to actual cadence and transport integrity |

Record results against analytical predictions and retain raw traces. A displayed peak is an interval-averaged model current and may be affected by packet quantisation, host sampling or lost frames. No new hardware validation or tolerance claims are made here. See [Build and flash](build-and-flash.md), [Calibration](../hardware/calibration.md) and [Safety and handling](../hardware/safety-and-handling.md) for complementary procedures. The following section extends this reference to active conductance dynamics.

## Active voltage clamp and intrinsic conductances

The active VC backend (`vc::ActiveCell`) extends the passive equivalent circuit with canonical Hodgkin–Huxley sodium and potassium gating kinetics. It is not the Izhikevich model under voltage feedback, nor the pharmacology-aware CC intrinsic model. The implementation and generated table are in [`VoltageClamp_functions.h`](https://github.com/OpenSourceNeuro/Spikeling/blob/d0414d929ed159027a60d3016fe23f8c4a1a94f5/Firmware/Spikeling_V3/VoltageClamp_functions.h); the runtime integration is in [`Clamp_functions.h`](https://github.com/OpenSourceNeuro/Spikeling/blob/d0414d929ed159027a60d3016fe23f8c4a1a94f5/Firmware/Spikeling_V3/Clamp_functions.h). The following describes the audited V3 source, not a physical amplifier or a validated model of a particular cell type.

### Active equivalent circuit

The passive capacitance, leak branch and access/ideal command options remain as described above. Two additional voltage-dependent conductances act on the membrane node. Optional receptor conductances and inward input current remain separate pathways.

```mermaid
flowchart LR
    Cmd[Voltage command] --> Access[Finite access or ideal clamp]
    Access --> Vm[Membrane voltage]
    In[Inward input] --> Vm
    Vm --> C[Capacitance]
    Vm --> L[Leak]
    Vm --> Na[Sodium m3h]
    Vm --> K[Potassium n4]
    Vm --> R[Receptor conductances]
```

Using the same units as the passive solver (mV, model ms, nA, nF, MOhm and uS), with `C = Cm/1000`:

```text
C*dVm/dt = Iclamp + Iin - Ileak - INa - IK - Ireceptor
INa = gNa_max * rNa * m^3 * h * (Vm - ENa)
IK  = gK_max  * rK  * n^4     * (Vm - EK)
```

Ionic currents are positive outward; clamp current and independent inward input use the positive-inward convention. The availability factors `rNa` and `rK` are fractions between zero and one, independent of the kinetic gates.

| Parameter | Source value | Status |
| --- | ---: | --- |
| `sodium_uS` | 0.240 uS | Fixed maximum whole-cell model conductance |
| `potassium_uS` | 0.072 uS | Fixed maximum whole-cell model conductance |
| `sodium_E` | +50 mV | Fixed reversal potential |
| `potassium_E` | -77 mV | Fixed reversal potential |
| Capacitance | 20 pF default | Shared configurable passive parameter |
| Membrane resistance | 500 MOhm default | Shared configurable passive parameter |
| Access resistance | 5 MOhm default | Shared configurable passive parameter |
| Leak reversal | -70 mV default | Shared configurable passive parameter |

The conductances are absolute, not densities in mS/cm2. Changing capacitance or membrane resistance does not automatically rescale the intrinsic channel conductances. The model uses canonical HH kinetics associated with 6.3 degrees Celsius but exposes no temperature or Q10 adjustment here. Its parameters are pedagogical and should not be interpreted as measured mammalian channel kinetics.

### Sodium and potassium gating kinetics

`m` describes sodium activation, `h` sodium availability (inactivation), and `n` potassium activation. For each gate `x`, the source implements:

```text
dx/dt = alpha_x(V)*(1-x) - beta_x(V)*x
x_inf = alpha_x/(alpha_x+beta_x)
tau_x = 1/(alpha_x+beta_x)
x_next = x_inf + (x_old-x_inf)*exp(-duration/tau_x)
```

The rates are in inverse model milliseconds. With `V` in mV, define `trap(y,s) = y/expm1(y/s)`, whose limit at zero is `s`. The implementation uses a small-argument series near zero to avoid cancellation and division by zero.

| Gate | Alpha | Beta |
| --- | --- | --- |
| m | `0.1*trap(-(V+40),10)` | `4*exp(-(V+65)/18)` |
| h | `0.07*exp(-(V+65)/20)` | `1/(exp(-(V+35)/10)+1)` |
| n | `0.01*trap(-(V+55),10)` | `0.125*exp(-(V+65)/80)` |

At a constant voltage each gate converges exponentially to its voltage-dependent equilibrium. Activation and inactivation depend on the voltage history; a voltage step does not immediately equilibrate all gates. For an experimental reference see [Hodgkin and Huxley (1952)](https://doi.org/10.1113/jphysiol.1952.sp004764); the source above defines the actual Spikeling implementation.

### Numerical integration and gate-table optimisation

The active solver divides an accepted model interval `dt` into `ceil(dt/0.025000001)` equal substeps. With the production model interval of 0.1 ms this gives four 0.025 ms substeps and two gate updates per substep, each of 0.0125 ms. The portable solver accepts finite `dt` in (0, 1] ms; this is not a GUI-adjustable model timestep.

For each substep:

1. Advance gates for half a substep at the starting membrane voltage (or the command in ideal mode).
2. Evaluate sodium and potassium conductances from those intermediate gate values and their availability factors.
3. Freeze those conductances, add them to the receptor conductance and conductance-times-reversal sums, and use the passive analytical solver to advance the membrane. Finite-access compliance remains effective.
4. Recover the mean membrane voltage from the passive leak-current sample, and compute interval-averaged sodium, potassium and receptor currents separately.
5. Advance gates for the remaining half substep at the resulting membrane voltage (or the command in ideal mode).

The returned voltage is the final endpoint. Current components and saturation fractions are averaged over the equal substeps. This is a split, frozen-conductance numerical approximation for the coupled nonlinear system, not an exact solution of the full HH equations.

`gate_table` stores 2001 voltage entries from -250 to +250 mV inclusive, at 0.25 mV spacing. Each entry contains three equilibrium gate values and three exponential update fractions `1-exp(-0.0125/tau_x)`. Linear interpolation supplies the values between grid points. The fast path is selected when the half-step duration matches 0.0125 ms within 1e-9 ms; other durations use analytical rates. `VC_ANALYTIC_GATES` forces the analytical path for host regression comparisons. Do not equate the table's internal voltage domain with the command range (-110 to +80 mV) or the DAC mapping range (-110 to +100 mV).

The source comments identify `Firmware/tools/generate_vc_gate_table.py` as the generation script, but that path is absent from the audited Git tree. Preserve the existing generated table and recover or document the generator before attempting regeneration. A changed timestep or gate kinetics requires checking the fast-path contract, validating table accuracy against analytical kinetics and repeating numerical and hardware acceptance; editing table rows manually is not recommended.

The solver works on a copy of the active state and commits only after all substeps succeed. Invalid input, out-of-range reserve fractions, a failed membrane substep or voltage outside the internal -250 to +250 mV domain causes rejection without a partially updated active sample. Rejection is counted internally and through BDG solver omissions; the previous valid sample is not transmitted as a new observation.

### Model selection and gate initialisation

`VCM 1` selects VC; `VCA 1` selects the active backend and `VCA 0` selects passive. `VCI 0` selects finite access (default); `VCI 1` selects ideal. These selections are independent of the command source (`PC0`, `PC1`, `VCMD`, `VSTEP`). See [Configuration](configuration.md) and [Serial protocol](serial-protocol.md).

Active-cell reset initialises all three gates to their analytical equilibria at the supplied voltage, resets the membrane state and clears the sample's current components. This occurs on entry to VC and when switching into the active solver from the passive solver. Switching to passive preserves the last voltage but resets the passive sample. Repeating the already-selected solver does not reset it. Shared circuit parameter updates do not themselves reset charge or gates; the active solver receives the shared parameter set before its next update. An explicit holding period is still essential: the initialised voltage need not be a free membrane equilibrium, and the holding current need not be zero even at the leak reversal.

### Pharmacology and channel availability

When pharmacology is disabled, both intrinsic availability factors equal one. When enabled, the active solver receives `rNa = 1-block[0]` and `rK = 1-block[1]`. TTX and TEA therefore reduce the available sodium and potassium conductances respectively in this model. Their concentration-to-blockade mapping belongs to the pharmacology implementation, not to the HH gate equations. Blocking a conductance does not directly set its kinetic gates to zero. At an identical ideal voltage history and identical initial gates, changing availability scales that channel's current without changing its gate trajectories; in finite access the altered Vm can also change the gates.

SK and A-type blockade are not represented in active VC; neither intrinsic Na nor K conductance is represented in passive VC. These limitations apply to intrinsic channel blockade, not the separate supported receptor and release pathways.

### Exported currents and voltage-step interpretation

```text
Iclamp = Icapacitive + Ileak + INa + IK + Ireceptor - Iin
```

The solver internally retains separate current components and gates. Current V3 ordinary binary telemetry supplies the aggregate clamp current and optional applied voltage command; the historical VC1/VC2 ASCII streams and VCINFO/VCT commands have been removed. Inspect internal values in dedicated solver tests, not by inserting unframed text into the scientific stream. BOW reports the selected backend and BDG reports solver omissions. See [Serial protocol](serial-protocol.md).

For ideal clamp, the membrane is immediately assigned the command and compliance limits are bypassed as in passive VC. The first-bin capacitive current is charge divided by the outer model interval. Under finite access the actual voltage differs from the command during charging and possibly at steady state; the resulting gates respond to that actual voltage. The analog output may clip outside its mapping range, and standard binary currents may quantise or saturate; acquisition diagnostic counters and actual recordings should be checked before interpreting traces.

#### Analytical reference values

The following values are independently calculated from the source rate equations for fully equilibrated gates at an ideal holding voltage, with default leak, no other inputs and full channel availability. They are steady-state predictions, not the peak currents of a voltage step or physical measurements.

| Holding voltage (mV) | m_inf | h_inf | n_inf | INa (nA) | IK (nA) | Total steady clamp (nA) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| -70 | 0.028906 | 0.754080 | 0.244587 | -0.000525 | 0.001804 | 0.001279 |
| -40 | 0.500649 | 0.050441 | 0.678591 | -0.136723 | 0.564893 | 0.488171 |
| 0 | 0.974159 | 0.002788 | 0.908728 | -0.030933 | 3.780581 | 3.889648 |

A step from -70 to -40 mV with 20 pF capacitance produces an ideal capacitive contribution of 6 nA in the first 0.1 ms bin. Its ionic components are time-varying and should not be replaced by their final equilibrium values. At reversal, an individual conductance's current is zero regardless of its gate opening, while total clamp current may remain nonzero.

### Suggested active-VC experiments and regression checks

Use the same holding voltage, pre-step duration, circuit parameters, model-time step protocol, board speed and other input settings across comparison runs. Record the applied command, actual Vm, current, and acquisition diagnostics; include firmware and GUI revisions. Disable uncontrolled noise and synaptic input for baseline experiments.

| Experiment | Expected interpretation |
| --- | --- |
| Passive versus active at an identical voltage step | Active trace adds voltage-dependent ionic components; passive trace gives a leak/capacitive reference |
| Ideal steps from a sufficiently equilibrated negative holding potential | Transient inward Na current and delayed outward K current for suitable depolarising steps |
| Vary holding potential before a fixed test step | History-dependent sodium availability and potassium activation |
| Compare peak and late current across voltage steps | Distinct I–V relationships; define analysis windows and account for capacitance |
| TTX versus control | Reduced available Na conductance; difference reflects Na current under matched ideal voltage history |
| TEA versus control | Reduced available K conductance under the same caveat |
| Finite access versus ideal | Actual Vm, gating and clamp current differ; monitor compliance rather than assuming command equals Vm |
| Gate-table versus analytical path | Compare endpoint voltage, gate trajectories, currents and compliance over representative protocols; set tolerances before acceptance |
| Change board speed | Nominal model-time dynamics unchanged; check realised cadence and sample integrity |
| Inject invalid input in a controlled solver test | No partial active state commit; solver rejection observable |

For subtraction experiments, keep the voltage history and circuit configuration matched and distinguish peak from steady-state measurements. In finite access, blockade may change the membrane trajectory, so a control-minus-blocker trace is not necessarily a pure isolated channel current. These experiments demonstrate model mechanisms, not quantitative identification of real cell conductances. No new firmware compilation, hardware acceptance, table-wide verification or scientific validation is claimed by this documentation pass.


## Synaptic transmission and short-term plasticity

The V3 firmware has two independent synaptic inputs. The following reference describes the audited source at `d0414d92`, not a quantitative model of an identified biological synapse. See [`Core_functions.h`](https://github.com/OpenSourceNeuro/Spikeling/blob/d0414d929ed159027a60d3016fe23f8c4a1a94f5/Firmware/Spikeling_V3/Core_functions.h), [`STP_functions.h`](https://github.com/OpenSourceNeuro/Spikeling/blob/d0414d929ed159027a60d3016fe23f8c4a1a94f5/Firmware/Spikeling_V3/STP_functions.h), [`General_settings.h`](https://github.com/OpenSourceNeuro/Spikeling/blob/d0414d929ed159027a60d3016fe23f8c4a1a94f5/Firmware/Spikeling_V3/General_settings.h) and [`Serial_functions.h`](https://github.com/OpenSourceNeuro/Spikeling/blob/d0414d929ed159027a60d3016fe23f8c4a1a94f5/Firmware/Spikeling_V3/Serial_functions.h). For hardware connections, consult [Pinout and connectors](../reference/pinout-and-connectors.md); for control mappings, see [Configuration](configuration.md).

### From presynaptic signal to current

Each digital input uses a GPIO rising-edge ISR in `SpikeIO_functions.h`. It counts up to 8192 pending events per channel and increments a saturating overflow counter for further delivered interrupts. The model loop atomically consumes both pending counts at one boundary. Multiple delivered edges between model ticks can be retained; all events within a batch share the receiving model timestamp, not their original arrival times. A sustained HIGH produces no further rising edges. GPIO interrupt capture is not a hardware pulse counter and can miss edges before ISR execution; zero overflow does not prove complete delivery. The analogue input is independently mapped to presynaptic Vm for monitoring.

```mermaid
flowchart LR
    D[Digital input] --> E[GPIO ISR and pending counts]
    E --> S[Independent STP state]
    G[Signed baseline gain] --> W[Event gain]
    S --> W
    W --> L[Legacy current tail]
    W --> P[Optional pharmacological release]
    L --> M[Selected current pathway]
    P --> M
    A[Analogue input] --> V[Presynaptic Vm monitoring]
```

The baseline gain is supplied by the physical potentiometer or the corresponding accepted host override. A positive or negative legacy gain adds a depolarising or hyperpolarising contribution, respectively. Neither gain nor legacy CC current is a calibrated biological current. The two channels have distinct gains, filter states, decay coefficients, pending event counts, STP states and current tails.

For synapse current `I[k]`, signed baseline gain `G[k]`, batch size `N[k]`, per-event STP multiplier `M[k,j]` and retention `lambda[k]`, the update is:

```text
I[k] = lambda[k] * (I[k-1] + G[k] * sum(M[k,j], j=1..N[k]))
```

An empty batch adds zero. For each event, STP advances and its effective gain is added; decay is applied once after the whole batch. An isolated event starting from zero produces `lambda * G * M`, not `G * M`, in the first exported legacy current sample. Events within a batch have zero elapsed model time between them, so facilitation and depletion still evolve without intervening recovery.

| Property | Synapse 1 | Synapse 2 |
| --- | ---: | ---: |
| Default retention per model step | 0.995 | 0.990 |
| Equivalent model-time decay constant at 0.1 ms | 19.95 ms | 9.95 ms |
| Initial gain ownership | Physical | Physical |
| Initial STP mode | Off | Off |

For `0 < lambda < 1`, `tau = -dt / ln(lambda)`. Retention is applied directly each tick, not compensated for changing numerical dt. Board speed changes nominal wall-time duration but not model-time decay. Retention 0 eliminates the tail; 1 retains it indefinitely. `SD11` and `SD21` validate wire values in 0–1000, then divide by 1000; invalid values leave the prior coefficient and owner unchanged.

### Event-driven plasticity

`STPState` stores the selected mode and parameters, utilisation `u`, resources `x`, the last-event step and a first-event flag. The model is a simplified, normalised Tsodyks–Markram-style phenomenological amplitude model. It is not a direct measurement of transmitter concentration, vesicle pool size or quantal release probability.

| Mode ID | Mode | Resting utilisation U | Facilitation recovery (ms) | Resource recovery (ms) |
| ---: | --- | ---: | ---: | ---: |
| 0 | Off | 1 | 0 (disabled) | 0 (disabled) |
| 1 | Facilitation | 0.15 | 500 | 0 (disabled) |
| 2 | Depression | 0.40 | 0 (disabled) | 800 |
| 3 | Combined | 0.25 | 500 | 600 |

On a mode reset, the firmware sets `u = U`, `x = 1` and clears the previous-event flag. Mode Off returns multiplier 1 without advancing the plasticity state. In an enabled mode, for an elapsed model-time interval `T` between detected events (zero for events within a batch), the recovered pre-event states are:

```text
u_pre = U + (u_post - U) * exp(-T / tauFac)
x_pre = 1 - (1 - x_post) * exp(-T / tauRec)
```

Here `u_post` and `x_post` on the right-hand side denote the post-event state of the preceding event. If facilitation is disabled, use `u_pre = U`; if depletion is disabled, use `x_pre = 1`. The first event skips recovery and uses the reset values. The effective amplitude multiplier and post-event updates are:

```text
M = (u_pre / U) * x_pre
G_event = G * M
```

```text
x_post = x_pre * (1 - u_pre)
u_post = u_pre + U * (1 - u_pre)
```

Only enabled processes apply their corresponding post-event update. Resource consumption uses the pre-facilitation utilisation, before `u` is increased. This ordering is part of the implementation; it must not be silently replaced by another variant of the Tsodyks–Markram model. The first event after a mode reset has multiplier 1, independent of the selected mode. This normalises the first event amplitude, not the total current when a pre-existing tail is present.

### Model time and independent channel state

`stpStepCount` advances once in the main loop before updating both synapses, in CC and VC. Event intervals are calculated by unsigned subtraction of step indices multiplied by `neuron_config::dt_ms`. Recovery is evaluated lazily at the next event, rather than at every update. The 32-bit unsigned subtraction handles counter rollover for intervals shorter than a full counter cycle; it is not an unlimited timestamp. Long wall-time stalls or dropped model periods do not themselves advance STP recovery. For comparisons between board speeds, use the actual received presynaptic event interval in model time.

A valid mode command resets only the selected synapse's STP state, even if it reselects the same mode. It leaves the existing legacy current tail intact. The other channel, clamp mode and physical/GUI gain ownership are not reset by this handler. Changing gain does not reset STP. Each consumed edge advances STP even when baseline gain is zero; the resulting event gain is zero, but subsequent events can retain a plasticity history. CC/VC transitions do not themselves reset the two STP states.

### Host configuration

The command registry accepts `STP1` and `STP2` for the two channels. For a mode-only command the factory parameters above are restored. An enabled mode may instead receive exactly three additional values in the order `U tauFac_ms tauRec_ms`.

```text
STP1 1
STP2 2 0.4 0 800
STP1 3 0.25 500 600
STP1 0
```

These examples describe command payloads, not an instruction to inject commands into an open GUI connection. See [Serial protocol](serial-protocol.md) for transport and connection ownership.

| Parameter | Validation |
| --- | --- |
| Mode | Integer 0–3; Off takes no custom arguments |
| U | Finite, 0.001–1 inclusive for custom enabled modes |
| Enabled time constant | Finite, 1–60000 ms inclusive |
| Disabled time constant | Exactly 0 |
| Argument count | Mode alone, or enabled mode plus all three custom values |

Invalid or incomplete configurations leave the preceding STP configuration and transient state unchanged. This handler does not send an explicit configuration acknowledgement in the audited source. Host commands `SG11` / `SG21` set gain using 0.25 times the submitted value; `SG10` / `SG20` return gain ownership to the physical knob. `SD11` / `SD21` select host retention and `SD10` / `SD20` restore the channel-specific default. No command in this group should be interpreted as a measured release probability.

### Paired-pulse and train predictions

For two isolated events with interval `T` after a reset, the second-to-first **event increment** ratio is:

```text
M2 = (1 + (1 - U) * exp(-T / tauFac))
     * (1 - U * exp(-T / tauRec))
```

Replace the first factor by 1 when facilitation is disabled and the second by 1 when depletion is disabled. The first event multiplier is always 1; Off has both factors equal to 1. Independent calculations using the default parameters give:

| Interval (model ms) | Off | Facilitation | Depression | Combined |
| ---: | ---: | ---: | ---: | ---: |
| 20 | 1.000000 | 1.816671 | 0.609876 | 1.304546 |
| 50 | 1.000000 | 1.769112 | 0.624235 | 1.292525 |
| 100 | 1.000000 | 1.695921 | 0.647001 | 1.272483 |
| 500 | 1.000000 | 1.312698 | 0.785895 | 1.137283 |
| 1000 | 1.000000 | 1.115035 | 0.885398 | 1.049490 |

These are mathematical predictions of the event-weight model, not measured paired-pulse ratios. Combined mode does not imply a depressed second event: its default parameters facilitate the second event at these intervals. In a train, the balance between utilisation and resource depletion changes with event history.

For a legacy current trace and two isolated events separated by `N` steps, the ratio of the two event-step current samples, both measured from zero rather than the local pre-event tail, is `M2 + lambda^N` for constant nonzero gain and retention. Correct for residual current before interpreting a peak ratio as STP. Equivalently, extract the increment using `I[k] - lambda * I[k-1]` (which equals `lambda * G[k] * M[k]` on an event). A voltage response in CC additionally depends on neuronal dynamics; an actual clamp-current trace in VC depends on circuit dynamics and command history. Neither should be equated automatically with the underlying event multiplier.

### Interaction with the pharmacological pathway and telemetry

The legacy tail is still advanced when pharmacology is enabled. `update_Synapse()` synchronises receptor identity before processing the batch. Each edge produces one STP-adjusted event gain, passed to `pharmAccumulateSynapticEvent()` if enabled. `pharmAdvanceSynapse()` then advances receptor kinetics once per receiving tick. STP scales event amplitude rather than altering Bernoulli release probability; upstream resource depletion can occur even on stochastic release failure.

`update_AllCurrent()` selects the legacy synaptic currents when pharmacology is disabled and the effective pharmacological currents when enabled; these alternatives are not summed together. Conductance-mode receptor inputs in VC are handed to the equivalent-circuit solver as conductance and conductance-times-reversal terms, with the pre-evaluated currents removed to avoid double counting. Further receptor and stochastic-release details belong to the pharmacology section.

Standard binary telemetry exports sampled presynaptic Vm and the selected current for each synapse. CC current fields use legacy model units; VC synaptic fields use the 0.01 nA per legacy-unit teaching conversion. In conductance mode these fields report pre-evaluated effective contributions, not necessarily the solver's interval-averaged receptor current. Standard samples do not individually expose STP `u`, `x` or event multiplier; the retired PHQ event audit is not available in current V3. See [`Telemetry_functions.h`](https://github.com/OpenSourceNeuro/Spikeling/blob/d0414d929ed159027a60d3016fe23f8c4a1a94f5/Firmware/Spikeling_V3/Telemetry_functions.h). Do not infer detected incoming edges solely from the analogue presynaptic waveform or count every high sample as a new spike.

### Suggested experimental and regression checks

Use compatible connected boards or an independently verified digital event source; verify connector direction, reference and electrical limits first. Disable unrelated inputs and pharmacology for baseline legacy STP experiments. Reset the selected STP mode and allow the previous current tail to decay before each independent trial. Record both board speeds, receiving model timestep, detected event intervals, gain, retention, STP settings, firmware/GUI revisions and raw traces. Define analysis windows and tolerances before evaluation.

| Check | Expected interpretation |
| --- | --- |
| Isolated event in all four modes | Same normalised event increment for fixed gain and decay |
| Paired pulses at several intervals | Ratios follow the analytical predictions after correcting residual current |
| Regular trains and recovery pauses | Facilitation, depression and competing processes depend on history |
| Positive and negative gains | Same STP multiplier; signed legacy response preserved |
| Independent channel mode changes | Other channel and existing current tails are not cleared |
| Same-mode reselection | Selected STP history resets; old tail remains |
| Zero gain then restored gain | Incoming events can advance STP despite zero current contribution |
| Invalid or incomplete custom configuration | Existing configuration and history retained |
| CC/VC handover | STP remains independent of clamp selection; interpret current units correctly |
| Different board speeds | Matching detected model-time intervals predict matching multipliers; verify delivered interrupt counts |
| Multiple edges within one receiving tick | Each event advances STP and release; retention applied once; zero elapsed model time between batch members |
| Pharmacology on/off with STP | Single upstream STP multiplier; selected downstream current, no double counting |

For teaching, compare paired-pulse and train protocols with an STP-Off control and distinguish event-weight changes from temporal summation. Record the actual stimulus and response, not merely the selected preset name. The model is a useful phenomenological demonstration, not a fitted synapse-specific biophysical model. See [Build and flash](build-and-flash.md) for acceptance reporting. These are proposed regression tests and reference calculations; no new board acceptance or scientific validation is claimed.


## Pharmacology and probabilistic neurotransmitter release

The optional pharmacology pathway is disabled on cold startup. Its source is [`Pharmacology_functions.h`](https://github.com/OpenSourceNeuro/Spikeling/blob/d0414d929ed159027a60d3016fe23f8c4a1a94f5/Firmware/Spikeling_V3/Pharmacology_functions.h); the command interface is in [`Serial_functions.h`](https://github.com/OpenSourceNeuro/Spikeling/blob/d0414d929ed159027a60d3016fe23f8c4a1a94f5/Firmware/Spikeling_V3/Serial_functions.h). The intrinsic CC corrections, receptor models and release statistics are distinct educational mechanisms, not preparation-specific pharmacokinetics or biological measurements. Concentrations are simulation inputs only.

### Concentration and blockade

For each drug, the firmware caches the fractional blockade `B = C / (C + IC50)` (Hill exponent 1); the unblocked fraction is `1 - B`. Zero concentration gives exactly zero blockade. The parser accepts finite concentrations from 0 to 1,000,000 in the drug-specific unit; this numerical guard is not a physiological concentration range. IC50 is the half-block point of this particular model, not necessarily the half-maximal change in a measured neuronal response.

| ID | Agent | Model target | IC50 | Unit |
| ---: | --- | --- | ---: | --- |
| 0 | TTX | Na+ availability / active VC sodium conductance | 9.2 | nM |
| 1 | TEA | K+-linked excitability / active VC potassium conductance | 0.5 | mM |
| 2 | Apamin | SK-like restraint in CC | 2.3 | nM |
| 3 | 4-AP | A-type K+-like restraint in CC | 0.88 | mM |
| 4 | NBQX | AMPA pathway | 0.30 | µM |
| 5 | Gabazine | GABA-A pathway | 0.90 | µM |
| 6 | APV | NMDA pathway | 3.7 | µM |
| 7 | ω-conotoxin GVIA | Presynaptic CaV2.2-linked release efficacy | 10 | nM |

These source-defined illustrative values are not universal binding constants or recommendations for wet-lab drug exposure. At `C = 0.1, 1, 10` times IC50 the blockade is approximately 9.09%, 50%, 90.91%. The downstream mechanisms determine the actual response. No diffusion, wash-in/wash-out or binding kinetics are implemented: a concentration change updates the cached block directly.

### Intrinsic current-clamp corrections

The optional CC path retains the selected Izhikevich `a, b, c, d` parameters, adding phenomenological availability states `h_na`, `h_a` and spike-dependent SK-like state `s_sk`. With `sigmoid(z) = 1/(1+exp(-z))`, the relevant update targets and time constants are:

| State | Target / update | Model time constant |
| --- | --- | --- |
| `h_na` | `sigmoid(-(v+55)/6)` | 2 ms at v <= -62 mV, otherwise 9 ms |
| `h_a` | `sigmoid(-(v+78)/6)` during CC updates with 4-AP blockade | 35 ms at v >= -78 mV, otherwise 80 ms |
| `s_sk` | Exponential decay; each verified spike adds `0.4*(1-s_sk)` | 120 ms |

The voltage corrections for apamin and 4-AP remove implicit outward restraint rather than adding an explicit measured channel current. TEA, apamin and 4-AP also contribute to a potassium-linked reduction in sodium availability. TTX reduces the sodium reserve and blends active and passive voltage fields. The following intermediate quantities describe the source equations (`clip01` clips to [0,1]; drug blocks are `bt`, `btea`, `bap`, `b4`):

```text
rho_k = clip01(1.25*btea + 0.25*bap + 0.17*b4)
q_k   = clip01(1.10*rho_k*(1-h_na))
q_t   = clip01(0.15*bt*(1-h_na))
r_t   = clip01((1-bt-0.14)/0.86)
r_na  = softmin(r_t*(1-q_t), 1-q_k)
active  = izhi_field - 0.04*(1-r_na)*max(0,v+70)^2
passive = -0.8*(v+70) - 0.12*max(0,v+45)^2
correction_ap  = bap*0.25*s_sk*(v+90)
correction_4ap = b4*2.5*sigmoid((v+55)/7)*h_a*(v+90)
```

For positive reserves `r1,r2`, `softmin = (r1^-3 + r2^-3 - 1)^(-1/3)`; it is zero if either reserve is zero. When TTX is present, the active-field weight is the smoothstep of `clip01((r_t-0.10)/0.11)`; an aborted upstroke forces the passive branch until rearmed. The weighted field, input current and two outward-restraint corrections are integrated by Euler; recovery uses the newly updated voltage. The original drug-free voltage expression is selected when all intrinsic blockades are zero and the failed-passive state is absent. This is not a direct sodium/potassium conductance decomposition.

With TTX, an armed crossing from below -30 mV to at least -30 mV commits only if `r_t > 0.12`; a committed upstroke must reach the +30 mV peak or may abort on nonpositive voltage derivative or return below -35 mV. Noncommitted states rearm below -40 mV. With no TTX, verification uses the peak check directly. A verified event resets `v` to `c`, increments `u` by `d`, depletes `h_na` by the factor `exp(-(0.30+0.85*btea+0.12*bap))` and increments SK state. The verified event drives the digital spike output, display and indicators. Thus the drug-free *voltage equation* can match baseline CC while exported spike semantics differ (see [Izhikevich model](#izhikevich-model)).

Active VC scales explicit HH maximum Na and K conductances by `1-B_TTX` and `1-B_TEA`. Apamin and 4-AP have no corresponding intrinsic conductance in that solver. Passive VC has no intrinsic channel blockade. Receptor and release pathways are distinct and may remain effective.

### Receptor classification and current modes

Both synapses have independent receptor identity, release configuration, RNG and activation states. The default automatic identity is initially Legacy, then positive effective gain selects AMPA and negative gain selects GABA-A. A zero gain retains the preceding identity; it does not add a new response. Actual identity changes clear the affected pharmacological tails, not STP or RNG state. Manual receptor selection is available; incompatible gain signs do not create new receptor activation. A detected edge still samples release and advances upstream STP even when its gain is zero or incompatible.

| Global synaptic mode | Legacy identity | AMPA identity | GABA-A identity |
| --- | --- | --- | --- |
| Current-based (default) | Signed released current | Released current × (1-NBQX block) | Released current × (1-gabazine block) |
| Conductance-based | No fast current | g × (E_AMPA - Vm) × unblocked fraction | g × (E_GABA - Vm) × unblocked fraction |

Here synaptic contributions are inward-positive, unlike the outward-positive ionic currents in the VC decomposition. Fast activation decays using the channel's existing per-step synaptic retention, including on the event step. The new conductance increment is calibrated at `E_reference = -70 mV`: AMPA uses positive gain divided by 70 mV, GABA-A uses negative gain divided by -10 mV. The latter denominator remains fixed at the original -80 mV reference even if actual GABA reversal is changed. The default AMPA reversal is 0 mV; GABA-A is -80 mV and the command accepts -110 to +30 mV. This enables hyperpolarising, shunting and depolarising GABA demonstrations; depolarisation alone does not establish excitation or spike generation.

In CC these conductances are model coefficients. In VC the interface scales the coefficients by 0.01 and passes the conductance and conductance-times-reversal terms to the equivalent circuit, removing the pre-evaluated receptor current from the summed input to prevent double counting. This is a teaching conversion, not a physical calibration. The VC diagnostic receptor-current sign and interval-average differ from the standard per-synapse effective-current telemetry sign and sampling convention.

### NMDA kinetics

NMDA is optional, initially off and restricted to conductance mode on the AMPA-classified pathway. Each compatible released excitatory event adds to both NMDA rise and decay states. With default rise `tr=4 ms`, decay `td=100 ms`, the unit-peak biexponential is `F(t) = A*(exp(-t/td)-exp(-t/tr))`, where `tp = tr*td/(td-tr)*ln(td/tr)` and `A = 1/(exp(-tp/td)-exp(-tp/tr))`. The peak occurs about 13.41 model ms after the event in the continuous reference. Actual samples are discrete, with decay applied on the event step.

The default peak NMDA-to-AMPA conductance ratio is 2 (not a current ratio). NMDA reversal is 0 mV. The magnesium-unblock term is `1/(1+([Mg]/3.57)*exp(-0.062*Vm))`, with `[Mg]=1 mM` by default. Multiply the normalised conductance by this term, the APV-unblocked fraction and the driving force `(E_NMDA-Vm)` to obtain inward-positive effective current. In VC the Mg factor is evaluated at the prior membrane voltage and held for the solver interval. APV acts on output immediately, without erasing activation; NMDA and AMPA share the same sampled release event.

### Presynaptic release and CaV2.2 blockade

The optional presynaptic CaV2.2 pathway is disabled by default. At a detected incoming event, define `R = (1 - f_N*B_GVIA)^3`, where `f_N` is the illustrative fraction of release coupled to N-type channels (default 0.35, range 0–1). When this pathway is disabled, `R=1`. The exponent is fixed at three in the release implementation. This is not an explicit calcium influx model and does not use presynaptic analogue Vm.

In deterministic release mode the event amplitude is multiplied by `R`. In probabilistic mode, `K` is sampled from a binomial model with `N` sites and `p_eff = p0*R`. The applied multiplier is `Q = K/(N*p0)`, using baseline probability in the denominator, not effective probability. Therefore:

```text
E[K] = N*p0*R
P(K=0) = (1-p0*R)^N
E[Q] = R
Var(Q) = R*(1-p0*R)/(N*p0)
```

| Parameter | Default | Accepted values |
| --- | --- | --- |
| Release mode | Deterministic | 0 deterministic, 1 probabilistic |
| N | 4 | Integer 1–128 |
| p0 | 0.35 | Finite, greater than 0 and at most 1 |
| f_N | 0.35 | Finite, 0–1 |
| Seed | 20261028 | Unsigned 32-bit integer |

With N=4, p0=0.35, no GVIA block, the ideal binomial failure probability is 0.17850625 and the mean normalised multiplier is 1. At saturating GVIA blockade with f_N=0.35, R approaches 0.274625, so mean normalised release approaches 0.274625 rather than zero. At finite concentrations the Hill block is less than one mathematically. These are analytical predictions, not finite-sample observed frequencies. A small p0 is permitted by the parser and can make individual normalised events very large; choose stable teaching settings and inspect internal numerical results and clipped telemetry.

Each detected event applies one STP multiplier upstream and one release multiplier downstream. STP does not alter p0 or the Bernoulli probability directly, and its resource depletion advances even on K=0. GVIA acts only on future release events; postsynaptic blockers act on the currently stored response. Do not multiply by R again after sampling Q. Separate xorshift32 streams use mixed seeds per synapse; each probabilistic event consumes exactly one random word per site even at p_eff=0 or 1. Deterministic events consume none. This supports reproducible counterfactuals if edge history, site counts and initial seeds match, not necessarily identical results to another RNG or emulator implementation.

### Configuration, reset and diagnostics

The `PH` commands configure the master switch (`E`), drug concentrations (`D`), current/conductance mode (`M`), receptor assignment (`R`), NMDA (`N`), GABA reversal (`G`), CaV2.2 (`C`), N-type fraction (`F`), release mode (`L`), sites (`S`), probability (`P`), seed (`Z`) and explicit reset (`X`). See [Serial protocol](serial-protocol.md) for wire syntax and transport restrictions. Commands are generally silent; confirm accepted state with supported host interfaces rather than assuming success.

Enabling the master switch resets intrinsic states and adopts legacy current tails in current mode; conductance mode starts with cleared receptor activations. Changing synaptic mode clears pharmacological tails; selecting current mode also disables NMDA. `PH X` resets intrinsic and receptor states, clears legacy current tails and reseeds both RNGs, but does not restore all configuration defaults or reset upstream STP. `PH Z` only reseeds the release RNGs. Drug changes do not clear receptor tails. These distinctions matter for paired recordings and washout comparisons.

`PHS2 ?` (alias `PHS ?`) reports receptor identity, effective gains and flags in an 11-byte `AA 59` response with XOR checksum and no request ID. The historical `AA 56` collision is resolved in matching firmware and GUI. `PHQ` and its event-audit buffer are removed from current V3. Standard scientific telemetry and BDG do not expose individual released quanta; validate binomial release in a dedicated instrumented model test or independently controlled experiment. See [Serial protocol](serial-protocol.md).

### Experimental checks and limitations

| Check | Expected interpretation |
| --- | --- |
| Drug-free intrinsic CC | Same voltage equation with matched state; compare output event semantics separately |
| TTX concentration series | Blockade increases monotonically; firing need not follow a Hill curve |
| Matched active VC control / TTX / TEA | Conductance reserves scale; finite-access voltage histories may differ |
| GABA reversal series | Driving force changes sign at reversal; test shunting separately |
| AMPA plus optional NMDA, APV subtraction | Shared release; slow voltage-dependent contribution attenuated |
| NBQX or gabazine during a tail | Output attenuated without erasing activation |
| GVIA before and after a release event | Future event efficacy changes; existing tail is not retroactively scaled |
| Probabilistic release with repeated matched trials | Compare mean, variance and failure proportion against binomial predictions with sampling uncertainty |
| Independent synapses and reseeding | Matched event histories reproduce draws; one channel does not consume the other's RNG |
| STP with K=0 and nonzero gain | Upstream STP advances despite failure; no duplicate amplitude scaling |
| Incoming edge overflow / zero gain | Check BDG overflow and distinguish received edges from release failures |

Use matched model-time protocols and initial states, document concentration units, receptor mode, gain, retention, STP, release parameters, seed and clamp configuration. Record the incoming event count independently of postsynaptic success, and treat nonzero edge-counter overflow as incomplete event capture. Compare against analytical expectations with predefined tolerances and sufficient trials. No new board acceptance, biological calibration or preparation-specific dose validation is claimed. See [Build and flash](build-and-flash.md) for regression reporting.


## Streaming modes

The normal physical-board workflow uses ASCII commands and binary scientific samples (`AA 55` or extended `AA 56`) interleaved with solicited status responses (`AA 57`–`AA 5C`). Historical VC1/VC2 ASCII streams are retired. The emulator runs on the host. A rejected VC numerical step omits the sample, and USB submission does not prove receipt. See [Serial protocol](serial-protocol.md) and [Firmware troubleshooting](troubleshooting.md).

## Stimulus generator

The built-in and custom stimulus algorithms share the bipolar DAC and unipolar optical PWM output. Their source is [`Stimulus_functions.h`](https://github.com/OpenSourceNeuro/Spikeling/blob/d0414d929ed159027a60d3016fe23f8c4a1a94f5/Firmware/Spikeling_V3/Stimulus_functions.h). See [Configuration](configuration.md) for fixed parameters and ownership, and [Pinout and connectors](../reference/pinout-and-connectors.md) for wiring. Output codes are not measured connector voltages or optical irradiance.

### Built-in square-wave generator

`FR1` selects a host period modifier and `FR0` restores the physical frequency knob. `ST1` selects host strength and `ST0` restores the physical strength knob. The validated host range is -100 to +100 for each modifier. The physical frequency mapping reverses the ADC displacement. At phase zero, including the first cycle, the firmware latches the period:

```text
N = max(2, round(500 + 5 * freq + 10))
active_ticks = floor(N / 2)
T_model_ms = N * dt_ms
T_wall_ms (nominal) = N * step_us / 1000
```

The period is updated at wrap, not immediately on every frequency command. Strength is evaluated each step. The first cycle uses the latched requested period immediately; its phase-zero marker is independent of amplitude. For nominal integer modifiers at 0.1 ms per model step and default 2000 us wall period:

| Modifier | Steps | Model period (ms) | Model frequency (Hz) | Nominal wall frequency (Hz) |
| ---: | ---: | ---: | ---: | ---: |
| -100 | 10 | 1 | 1000 | 50 |
| -50 | 260 | 26 | 38.462 | 1.923 |
| 0 | 510 | 51 | 19.608 | 0.9804 |
| +50 | 760 | 76 | 13.158 | 0.6579 |
| +100 | 1010 | 101 | 9.901 | 0.4950 |

These periods describe the envelope, not the 20 kHz LEDC carrier. The envelope is active for the integer first half of each cycle. For odd periods the fraction is slightly less than 50%. The `dutyCycle` and `dutyCycle_Min` identifiers are period parameters, not PWM duty percentages.

### Electrical and optical outputs

The electrical output is bipolar relative to the DAC neutral code 2048. For an active signed percentage `s`, the code is `2048 + sign(s) * round(2047 * min(abs(s),100)/100)` when `abs(s) >= 5`, otherwise 2048. The optical output uses a 10-bit duty code, 0 to 1023, and is nonzero only for positive strength. Both built-in and custom optical output share the 5-percent threshold with analogue output. Outside the active half-cycle, both outputs return to their neutral states.

| Signed command | DAC code (active phase) | Built-in optical duty code | Custom optical duty code (settled) |
| ---: | ---: | ---: | ---: |
| -100 | 1 | 0 | 0 |
| -50 | 1024 | 0 | 0 |
| -5 | 1946 | 0 | 0 |
| 0 | 2048 | 0 | 0 |
| +2 | 2048 | 0 | 0 |
| +5 | 2150 | 51 | 51 |
| +50 | 3072 | 512 | 512 |
| +100 | 4095 | 1023 | 1023 |

The custom values assume the command has passed the deadband and filter and has settled at the listed value. The signed stimulus-status RGB indicator and `stim_state` sample report the outgoing analogue command state, not optical intensity or measured injected current. Negative commands do not illuminate the external optical stimulus LED. The internal RGB stimulus-status indicator is distinct from that optical output.

### Custom waveform playback

`SC1 value` switches to custom mode and sets a held host command; `SC0` returns to the built-in generator. Square waves, sine waves, chirps and ramps may be constructed by the host; the firmware does not autonomously synthesize those custom sequences. It conditions the latest supplied integer using a command deadband and model-time IIR:

```text
if abs(received - cmd_hold) > 2:
    cmd_hold = received
cmd_f += alpha_effective * (cmd_hold - cmd_f)
s = round(cmd_f)
active = abs(s) >= 5
```

`alpha_effective` is 0.25 at the reference model interval of 0.1 ms. The equivalent first-order time constant is about 0.348 model ms; rounding, deadband and output threshold introduce additional nonlinearities. Both optical and analogue custom outputs are suppressed below the threshold; only positive active commands produce optical output. Small changes of at most two command units relative to the held value are ignored. Custom waveform timing depends on host delivery, serial processing and actual firmware steps. The firmware does not queue a timestamped waveform; multiple host updates can be processed before an output update. A marker is not a guarantee of an immediate electrical or optical transition.

The built-in counter does not advance in Custom. An actual mode transition resets phase, period, custom command and filter, stimulus state, marker and pending trigger; repeated `SC1` within Custom preserves filter history. Built-in parameter values and ownership are retained. The USB handlers validate integer commands within -100 to +100. TR is ignored outside Custom.

## Noise

The physical and host-amplitude owners use the same generator. `NOA level` selects onboard noise with validated 0–100 percent amplitude; `NO0` returns to the physical control. `NO1` is not registered in current V3.

### Intended amplitude and actual sampler

The physical ADC mapping is `A = max(0,q-273)*25/4095`; the ideal maximum is 23.3333. The host amplitude scales that maximum by its percentage. `sigma = 0.5*A` is recomputed each tick. [`Noise_functions.h`](https://github.com/OpenSourceNeuro/Spikeling/blob/d0414d929ed159027a60d3016fe23f8c4a1a94f5/Firmware/Spikeling_V3/Noise_functions.h) implements an independent xorshift32 stream and Box–Muller transformation:

```text
z = sqrt(-2*ln(u1))*cos(2*pi*u2)
current = mean + sigma*z
```

Uniforms are mapped to exactly representable midpoints in (0,1). Zero/nonpositive sigma or nonfinite inputs produce zero without draws; a positive finite sigma consumes two words, and nonfinite output is replaced with zero. The normal startup seeds this stream from the hardware RNG, independently of pharmacology; `PH Z seed` reseeds release streams only.

| GUI amplitude | Expected standard deviation (model units) |
| ---: | ---: |
| 0% | 0 |
| 10% | 1.1667 |
| 25% | 2.9167 |
| 50% | 5.8333 |
| 100% | 11.6667 |

!!! note "Historical compatibility"
    Older V3 at commit `b8657ae6` used the bundled Gaussian library, assigning variance = sigma squared to a sampler whose ideal standard deviation was variance divided by sqrt(2). At 100% that predicted about 96.245 model units rather than 11.667; it also lacked a log-zero guard. Current V3 no longer uses that library. Do not compare old and new noise traces assuming identical amplitude distributions. The old library remains relevant to the archived V2.5 sketch; its behaviour must be audited with the matching caller.

These are model statistics, not measured electrical noise or a calibrated continuous-time diffusion process. Noise is generated once per executed model step; changing board speed changes nominal wall cadence, not the per-step distribution. In VC the current conversion is 0.01 nA per model unit. Verify mean, standard deviation and finite samples with sufficiently long controlled recordings; do not infer noise statistics from a trace containing other varying inputs.

## Photodiode and light adaptation

### Optical signal acquisition

At startup the optical PWM is disabled and the electrical stimulus DAC is neutral. After 50 ms settling, the firmware averages 200 ADC observations separated by 2 ms and primes the ten-sample moving-average window. The resulting `PD.dark_counts` is an ambient baseline under the conditions present during startup, not necessarily a true dark measurement. See [Calibration](../hardware/calibration.md) for the physical procedure.

The runtime model is:

```text
q_mean = mean(last 10 ADC readings)
light = clip((q_mean - dark_counts) / 400, 0, 1)
I_PD = 10 * light * gain * amp
```

Negative deviations from the acquired reference do not generate a signed light decrement; they are clipped to zero. A 400-count increase is the model normalisation span, not a calibrated lux value. Signed gain controls whether the resulting model current is inward or outward. The 10-sample window spans ten model intervals (nominally 1 ms model time or 20 ms wall time at default cadence); sample-to-sample extent is nine intervals, and ideal moving-average group delay is 4.5 intervals. The actual elapsed time depends on scheduling.

### Adaptation and recovery

The photodiode current is evaluated with the sensitivity at the start of the step. The next sensitivity is calculated using the current magnitude (polarity is removed), a lower floor of zero and a recovery increment towards unity. With nonnegative coefficients and a valid initial sensitivity, the intended recurrence is:

```text
r = dt_ms / 0.1
I_PD = 10 * light * gain * amp
if amp > 0:
    amp = max(0, amp - decay * abs(I_PD) * r)
if amp < 1:
    amp = min(1, amp + recovery * r)
```

Defaults are `decay = 0.001`, `recovery = 0.025`, initial `amp = 1`, minimum 0. This is a phenomenological sensitivity model, not an exponential recovery process with a single recovery time constant. At full light with absolute gain 10 and default coefficients, the fixed point is approximately 0.25 and the steady current magnitude is 25 model units. When light is absent, recovery from 0.25 to 1 takes 30 ideal model ticks (3 ms model time), assuming default settings and no remaining light in the moving-average window. For weaker sustained light the recovery increment can exceed decay and sensitivity remains at unity. Both polarities adapt in the same way for equal gain magnitude.

`PG1` overrides gain (wire range -100 to +100, scaled by 0.1); `PG0` selects the knob. `PD1` and `PR1` accept coefficients in [0,1]; `PD0` and `PR0` restore defaults rather than disabling adaptation. A zero host decay disables that decrement; zero recovery disables that increment. Invalid arguments preserve the existing value and owner.

## Triggers and timing

### Four different time concepts

| Quantity | Definition | Default / example |
| --- | --- | --- |
| Model integration interval | Numerical time advanced each executed step | 0.1 ms |
| Configured wall interval | Requested scheduling period (`DT` command, us) | 2000 us |
| PWM carrier | Hardware modulation of optical and RGB outputs | 20 kHz |
| Received sample cadence | Host receipt after scheduling, USB buffering and possible loss | Measured, not guaranteed |

Nominally `board_speed = 100 / step_us` with a 0.1 ms model interval. At 2000, 1000 and 500 us, speeds are x0.05, x0.1 and x0.2 respectively, and model steps per wall second are 500, 1000 and 2000. `DT` accepts 200–1000000 us; acceptance of a command does not prove that the configured cadence is sustainable. In CC the scheduling anchor advances by one requested interval, permitting catch-up across successive loop passes. In VC the anchor is reset to the current wall time when a step begins, avoiding catch-up bursts; overdue whole periods are counted by BDG. The model advances only one interval for each executed step. `DT` changes the requested interval, not numerical dt. See [Specs](../reference/specs.md) and [Configuration](configuration.md).

### Stimulus markers and causal ordering

The built-in generator marks phase zero of each cycle, including the first, even at zero strength. The custom mode consumes `TR` as a pending Boolean marker on the next custom update; repeated requests before consumption can collapse into one marker, and the flag is not an event queue. A custom marker can precede the filtered electrical/optical threshold crossing. Actual mode transitions clear pending flags; TR is ignored in built-in mode. A marker is a firmware event indicator, not an independent hardware timing measurement.

Within a step the serial commands are processed before control and input updates. Photodiode acquisition and synaptic event processing precede the stimulus output update; Current-In is sampled after the stimulus output write. Consequently optical loopback cannot observe the newly written output in the earlier same-step photodiode sample. Electrical loopback has converter, settling and input-filter delays even though its read follows the output write. A subsequent sample reports the selected membrane model output, stimulus state and marker. Timing relationships depend on physical wiring, model mode and host recording conventions. Use measured output/response traces for latency interpretation and do not infer an exact physical delay from a single marker.

### Suggested experimental and regression checks

| Check | Expected interpretation |
| --- | --- |
| Built-in positive, negative and neutral command | Correct DAC polarity, positive-only optical PWM, neutral output when inactive |
| Built-in 1–4% vs custom 1–4% | Verify both modes suppress optical and analogue output below 5% |
| Frequency change mid-cycle | New period applied at wrap; verify marker and envelope onset |
| Custom step, ramp and sine | Observe command deadband, filtering, saturation and host timing |
| Repeated custom marker requests | Verify Boolean coalescence and distinction from threshold crossing |
| Optical baseline and light levels | Verify baseline clipping, 400-count normalisation and saturation |
| Photodiode gain polarity | Opposite current signs but comparable adaptation at equal magnitude |
| Sustained light and recovery | Compare recurrence predictions under matched input and initial state |
| Noise zero and ownership | Exactly zero at NOA 0; NO0 restores physical control |
| Noise amplitude series | Measure mean, SD and finite sample counts; compare corrected sampler predictions |
| Board speed and recorded cadence | Compare requested vs measured cadence and marker timing; document loss/overruns |
| CC/VC electrical loopback | Current injection in CC; voltage increment in HoldingPlusInput VC, not duplicate injection |

Use [Build and flash](build-and-flash.md) for acceptance reporting. These are proposed checks; no new hardware measurements, firmware corrections or timing guarantees are implied by this documentation.
