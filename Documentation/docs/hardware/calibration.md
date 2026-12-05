# Calibration

Electrical characterisation establishes how a physical Spikeling represents its simulated neuronal quantities. The procedures below concern **Spikeling V3.2** and the V3 firmware; do not assume the same conversion functions on V2.5.

Complete [assembly and bring-up](assembly.md) before starting. Use the [electrical specifications](../reference/specs.md) and [connector reference](../reference/pinout-and-connectors.md) to identify the relevant signals. Spikeling is an educational model, not an amplifier for biological preparations.

!!! important "Scope and evidence"
    The firmware performs automatic baseline acquisition and implements nominal signal mappings. Neither establishes the absolute accuracy, bandwidth or uncertainty of the physical electrical interface. This page provides a proposed measurement protocol, not a certified calibration or a set of experimentally validated tolerances. The source-defined values below were audited at commit `b8657ae6f069321f6cc683c34aa8d6272b151798`; check the firmware actually installed on the board before applying them.

## Before measuring

- Use a commissioned board on a non-conductive surface, with a known-good data-capable USB cable and no battery attached for the initial tests.
- Record PCB revision, board identifier, firmware commit, GUI version, board speed, clamp mode, neuron preset and GUI override state.
- Use a suitable digital multimeter, a high-impedance oscilloscope, a verified TRS breakout and, where required, a calibrated low-voltage source. Record instrument model, range, probe attenuation, calibration status and measurement uncertainty.
- Verify connector direction, contact assignment, grounding and compatible input/output levels before attaching equipment. Do not connect outputs together or use an oscilloscope's 50-ohm termination without confirming that the output can drive it. Do not defeat instrument protective earth.
- Use stable ambient illumination, fixed optical geometry and a repeatable warm-up period. Record the actual elapsed warm-up time rather than assuming a specified minimum.
- For isolated tests, disable unrelated current sources (noise, synaptic and photodiode drive as appropriate), select the intended physical/GUI ownership and establish a reproducible baseline.

## ADC/DAC calibration

### Nominal converter representation

The two MCP3208 ADCs and MCP4922 dual DAC use 12-bit codes, 0 to 4095. For a hypothetical ideal converter using a 3.3 V reference and unity gain, one code step is approximately 0.806 mV (3.3 V divided by 4096). This is a converter-code illustration, not a measured connector transfer function or a safe input range.

An ideal ADC quantises input voltage into codes; an ideal unity-gain DAC produces approximately `code × Vref / 4096`. The physical signal chain may introduce offset, gain error, clipping, loading and filtering. Do not equate 12-bit resolution with 12-bit accuracy or effective number of bits.

### Axonal Vm output

At the audited revision the axonal DAC code is defined by:

```text
normalised = clip((Vm_out + 110) / 210, 0, 1)
code = round(4095 * normalised)
```

`Vm_out` is the output representation of model membrane voltage in mV; during an indicated spike the output renderer can substitute a +30 mV marker. The encoding endpoints are -110 and +100 mV and do not imply that either endpoint is reachable as a stable model state in a particular mode.

| Model Vm (mV) | Expected code | Ideal DAC voltage (V, 3.3 V reference) |
| ---: | ---: | ---: |
| -110 | 0 | 0.000 |
| -70 | 780 | 0.628 |
| -30 | 1560 | 1.257 |
| 0 | 2145 | 1.728 |
| +30 | 2730 | 2.199 |
| +100 | 4095 | 3.299 |

These are arithmetic reference points, not acceptance thresholds. Use the actual stable Vm reported by the model, not simply the requested voltage command. Use reachable voltage-clamp plateaux or an explicitly identified diagnostic firmware when necessary; do not force the model outside its supported command range merely to obtain endpoint measurements.

For each reachable plateau, acquire the analogue output voltage relative to its verified reference using a high-impedance instrument. Record the model voltage, predicted code, measured voltage and repeatability. Inspect the trace for clipping, settling and oscillation. Compare the digital spike output with the analogue output marker in a separate current-clamp experiment.

### Stimulus DAC and optical PWM

The nominal neutral stimulus code is 2048. For an active signed stimulus command `s` in percent, the steady-state DAC target is:

```text
code = clip(2048 + sign(s) * round(2047 * abs(s) / 100), 0, 4095)
```

The audited implementation suppresses analogue commands with magnitude below 5%; waveform gating and host-command filtering may also affect the instantaneous output. The signed analogue command is independent of the optical PWM duty; a negative analogue command does not mean negative light intensity.

| Signed command (%) | Active DAC target |
| ---: | ---: |
| -100 | 1 |
| -50 | 1024 |
| -5 | 1946 |
| 0 | 2048 |
| +5 | 2150 |
| +50 | 3072 |
| +100 | 4095 |

Measure stable plateaux at several positive and negative commands using a compatible high-impedance breakout. Include neutral before and after each series. Repeat in ascending and descending order to detect drift, hysteresis or unexpected clipping. Record the actual conditioned command if available; a requested GUI value is not proof of the instantaneous output code. For optical PWM, measure frequency and duty separately on a verified compatible test connection; PWM is not a DC voltage or a measure of irradiance.

### ADC input characterisation

For analogue synaptic inputs, the audited firmware maps ADC counts to the same -110 to +100 mV representation, with default low/high count corrections both zero. A known compatible Spikeling axonal output can be used to exercise this pathway. The digital spike input triggers event-based synaptic transmission separately from the analogue Vm measurement.

A calibrated external low-voltage reference and raw ADC diagnostics are needed to measure ADC transfer independently of a DAC. Apply only levels already established to be compatible with the port, relative to the verified signal ground; increase within that verified range in small steps and monitor the actual voltage at the input. Record the raw ADC code if available. Ordinary GUI traces report processed model quantities and cannot by themselves establish raw ADC accuracy. Do not assume that a normal firmware build exposes raw codes or that the ADC pins are externally accessible.

A DAC-to-ADC loopback measures the combined signal chain, not the independent gain or offset of either converter. If raw diagnostics are unavailable, label the result as a functional end-to-end measurement rather than an ADC calibration.

### Estimate gain, offset and linearity

Use multiple stable reference points across the verified operating range, repeat measurements and retain the original data. For an output channel, fit `V_measured = a * code + b`, with `a` in V/count and `b` in V. For an ADC channel fit `code = c * V_measured + d`, with `c` in counts/V and `d` in counts. Calculate residuals relative to the fitted line, not just endpoint error. Report slope, intercept, maximum absolute residual, sample variability and the range tested.

Record the measurement uncertainty and distinguish offset/gain correction from nonlinearity. Do not claim INL, DNL, ENOB or converter bandwidth from a sparse DC sweep. Do not write fitted coefficients into production firmware without a reviewed implementation and acceptance tests. The documented firmware does not provide a general persistent per-board ADC/DAC gain-calibration workflow.

## Offset and scaling

### Current-In: neutral baseline and arming

Current-In is a bipolar model command encoded by a unipolar analogue signal. Electrical neutral is near ADC midscale, not ground. The patch potentiometer and the external Current-In connector are independent inputs.

At startup the stimulus output is neutral and the firmware attempts to acquire 256 Current-In ADC samples separated by 200 microseconds (51.2 ms of nominal delays plus acquisition overhead). Each sample must be strictly within 273 counts of nominal code 2048; otherwise this startup acquisition returns without accepting a new zero.

Runtime acquisition requires raw and filtered readings near nominal midscale, a filtered sample-to-sample change no greater than 8 counts, and qualifying observations spanning at least 100 ms of wall-clock time. Timing gaps or cadence changes restart the candidate acquisition. While unarmed, the external contribution remains neutral. The accepted zero is fixed while armed so a sustained command is not absorbed as baseline drift. This is not a general cable-disconnect detector.

To verify neutral operation:

1. With the board unpowered, establish a verified compatible Stimulus-Out to Current-In loopback using the correct cable, or an independently verified neutral source. Do not short the signal to ground to simulate zero.
2. Start the board with stimulus output idle, stable light and neutral unrelated inputs. Connect the GUI and verify the intended current-clamp configuration.
3. Establish a stable baseline, then apply controlled positive, neutral and negative stimulus plateaux. Confirm that the decoded contribution follows polarity, returns to neutral, and does not disappear during a sustained command.
4. Return the source to neutral before repeating in voltage clamp. Observe the holding command and voltage increment separately from the model current. Confirm that the external input is not counted twice as a voltage command and direct current injection.
5. Repeat startup with a verified compatible non-neutral command only if testing acquisition rejection is required. Restore neutral and allow runtime acquisition before sending further commands. Record the observed recovery time, not just the configured minimum.

### Current-In conversion

For a filtered ADC sample `A` and learned zero `Z`, the adjusted signed count is:

```text
x = A - Z
adjusted = sign(x) * max(abs(x) - 273, 0)
CC_current = 0.1 * adjusted
VC_step = clip(70 * adjusted / 2047, -70, +70)
VC_command = clip(holding_voltage + VC_step, command_min, command_max)
```

The CC result is in legacy model current units; the VC increment is in model mV. Additional command-source selection may supersede the hardware holding command. These equations describe the armed static hardware path, not the full solver or IIR transient response.

At nominal zero 2048, the positive full-code displacement after dead-zone removal is 1774 counts and the negative full-code displacement is -1775 counts. The theoretical VC increments are therefore about +60.7 and -60.7 mV before final command clipping. The configured 70 mV clamp limit is not a guaranteed achievable step. Actual analogue range and calibration may further restrict the measured response.

The input IIR uses a reference coefficient of 0.25 adjusted by model-step ratio; do not interpret this as a fixed physical bandwidth independent of board speed.

### Photodiode baseline

The startup photodiode procedure disables optical PWM, places the stimulus DAC at its neutral code, waits 50 ms, then averages 200 samples with 2 ms nominal spacing. It seeds a ten-sample moving-average window using the acquired baseline. The value represents ambient illumination at startup; it is a true dark reference only if the photodiode is actually dark.

During operation the positive difference between the moving average and the acquired baseline is divided by the configured 400-count normalisation span and clipped to 0–1. The model current is proportional to this normalised value, the configured full-scale factor (10 model units), signed photodiode gain and adaptation state. These constants are not a radiometric calibration or a measured lux-to-current conversion.

For a repeatable optical test, fix LED distance, orientation, wavelength/source, ambient light and gain. Start with the LED off and keep the baseline conditions stable during startup. Apply repeated optical plateaux and record the early response, adapted response and recovery separately. Repeat with opposite gain polarity. If absolute optical sensitivity is needed, use a calibrated optical reference and raw ADC measurements; do not infer irradiance from PWM percentage alone.

### Physical controls

Seven independent potentiometer filters are seeded from their actual ADC values on startup. The firmware applies a median-of-three stage, an IIR with nominal alpha 0.20 at the 2 ms wall-clock reference interval, and output deadbands (6 counts for detent controls; 2 counts for the smooth noise knob). The bipolar mapping dead zone of 273 counts is separate from the filter deadband. Seeding the filter does not redefine the electrical midpoint of a physical knob.

Test each knob with its physical ownership enabled. Record stable minimum, centre (where applicable) and maximum values, approach the centre from both directions, and note discontinuities or excessive fluctuation. Repeat with GUI override enabled and then released. Verify that noise is a unipolar amplitude control rather than a signed centre-detent command. A raw potentiometer transfer measurement requires access to raw diagnostic readings.

## Verification protocol

### Measurement sequence

| Test | Procedure | Evidence to retain |
| --- | --- | --- |
| E1 — Supply | Measure TP1, TP2 and TP3 against their verified references, unloaded/idle and under a reproducible active workload | Measured rails, USB source, current draw, thermal observations |
| E2 — Vm DAC | Measure several stable model Vm plateaux | Model values, output voltages, fit and residuals |
| E3 — Stimulus DAC | Sweep signed commands and repeat neutral | Command, voltage, fit, polarity, drift |
| E4 — Current-In | Neutral acquisition, bipolar loopback, sustained command, return to zero in CC and VC | Traces, zero if available, decoded response and acquisition conditions |
| E5 — Synapse ADC | Apply verified analogue Vm references separately to both synapse channels | Source voltage, received Vm, raw codes if available |
| E6 — Digital spikes | Compare the axonal event signal and analogue marker on an oscilloscope | Pulse width, inter-event interval, jitter, board speed and acquisition method |
| E7 — Optical PWM | Measure duty and carrier on the verified stimulus pathway | Measured duty, carrier frequency, command and loading |
| E8 — Photodiode | Repeat controlled optical on/off plateaux with fixed geometry | Baseline, response, adaptation, recovery and polarity |
| E9 — Physical controls | Test range, detents, repeatability and override transitions | Knob/GUI state, response and anomalies |
| E10 — Repeatability | Repeat key measurements after restart and on multiple boards | Within-board and between-board variation |

For timing, distinguish the numerical model integration interval (0.1 ms at this source revision), requested wall-clock step interval (2 ms by default), actual measured update cadence, PWM carrier and GUI telemetry cadence. They are different quantities. Use an oscilloscope or logic analyser for hardware edge timing and report its resolution; do not infer physical jitter or pulse width from a displayed GUI trace alone. The sampled presynaptic input may miss events that are too short for its actual polling cadence. Do not assume a specified pulse width or guaranteed inter-board timing performance without measurement.

### Measurement record

Keep raw instrument readings and any exported GUI traces together with the analysis. A suggested CSV structure for DC sweeps is:

```csv
board_id,pcb_revision,firmware_commit,gui_version,channel,clamp_mode,wall_step_us,reference_quantity,reference_value,reference_unit,predicted_code,raw_adc_code,measured_voltage_V,repeat_index,notes
```

Leave unavailable quantities blank, not zero. Retain the instrument identity, range, uncertainty, ground reference, probe configuration, ambient conditions, elapsed warm-up time and stimulus settings in accompanying metadata. Report the exact source revision and any diagnostic-only firmware changes.

### Interpret and release the results

For each test record `PASS`, `FAIL`, `NOT TESTED` or `N/A` against an explicit criterion. Qualitative functional criteria (correct polarity, return to baseline, successful recording) may be evaluated before numerical tolerances are established. Report quantitative values even when no acceptance limit exists; label them as measured but not yet qualified. Never invent passing limits from nominal rail labels, ADC resolution or a single board's behaviour.

Define quantitative tolerances for production acceptance only after reviewing the design, component specifications, instrument uncertainty, intended teaching applications and a representative multi-board dataset. Document any deviation, corrective action and retest. Keep battery characterisation separate from USB-only acceptance.

## Source references

The following source files are pinned to the audited firmware revision for reproducibility:

- [Hardware settings](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Firmware/Spikeling_V3/Hardware_settings.h) and [model settings](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Firmware/Spikeling_V3/Model_settings.h).
- [Clamp functions](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Firmware/Spikeling_V3/Clamp_functions.h), [core functions](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Firmware/Spikeling_V3/Core_functions.h) and [stimulus functions](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Firmware/Spikeling_V3/Stimulus_functions.h).
- [Potentiometer filters](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Firmware/Spikeling_V3/Potentiometer_functions.h) and [timing helpers](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Firmware/Spikeling_V3/Timing_functions.h).

See also [mechanical mounting](mechanical-mounting.md), [safety and handling](safety-and-handling.md) and [known hardware issues](known-hardware-issues.md).
