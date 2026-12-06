# Configuration

Spikeling V3 separates user preferences, board-specific mappings, fixed numerical coefficients, initial conditions and mutable experimental state. This reference describes the V3 development source audited at commit `d0414d929ed159027a60d3016fe23f8c4a1a94f5`, for PCB v3.2. It is not a board-specific parameter reference for the original or modernised V2 targets, or a claim about a released binary. The original V2 H7 configuration is summarised in [Firmware overview](index.md). Keep target-specific ADC references, optical scales, Current-In lifecycle and output mappings separate.

For source organisation and execution order, see [Firmware overview](index.md). For compiler settings and the required ESP32 core, see [Getting source and toolchain](getting-source-and-toolchain.md).

!!! important "Choose the appropriate configuration layer"
    Prefer GUI controls for ordinary experiments. Modify firmware defaults only when changing startup behaviour, developing a model or adapting the software to a different hardware revision. A modified firmware must be rebuilt, uploaded and verified with the corresponding GUI.

## Compile-time settings

### Configuration ownership

A value defined in a header is not necessarily a constant. The V3 sketch uses header-defined C++ objects, immutable tables and mutable runtime structures. Distinguish the following categories before editing a parameter.

| Category | Primary source | Interpretation |
| --- | --- | --- |
| User preference | `User_settings.h` | Named firmware preference selected before compilation |
| Hardware mapping | `Hardware_settings.h` | Read-only board-specific pin/channel assignments and converter constants |
| Numerical configuration | `Model_settings.h` | Fixed coefficients, mapping limits and channel-specific default values |
| Reference intervals | `Timing_functions.h` | Independent reference wall-clock and model-time intervals for coefficient scaling |
| Neuron presets | `Izhikevich_parameters.h` | Immutable preset identifiers and parameter table |
| Startup values and mutable state | `General_settings.h` | Initial conditions, scheduler, neuron and input/output state |
| Physical input and ownership | `Control_settings.h`, `Potentiometer_functions.h`, `Hardware_functions.h` | Typed sources, stale-filter refresh and initialisation |
| Indicator settings | `Indicator_functions.h` | PWM defaults, output state, colour mapping and buttons |
| Clamp settings | `Clamp_functions.h`, `VoltageClamp_functions.h` | Input acquisition, solver constants, runtime settings and command sources |
| Synaptic models | `STP_functions.h`, `Pharmacology_functions.h` | Model-specific constants, parameters and state |
| Stimulus generation | `Stimulus_functions.h` | Generator and conditioning behaviour using configured coefficients |
| Communication | `Serial_functions.h`, `Serial_validation.h`, `Telemetry_protocol.h`, `Telemetry_functions.h`, `Telemetry_transport.h` | Accepted commands, field layouts, units and transmission behaviour |
| USB branding and build guards | `build_opt.h`, `Spikeling_V3.ino`, `VoltageClamp_functions.h` | Compiler options and build compatibility requirements |

Source: [V3 firmware directory](https://github.com/OpenSourceNeuro/Spikeling/tree/d0414d929ed159027a60d3016fe23f8c4a1a94f5/Firmware/Spikeling_V3).

```mermaid
flowchart TD
    A[User preferences] --> G[Compiled V3 sketch]
    B[Hardware mapping] --> G
    C[Fixed numerical configuration] --> G
    D[Preset table] --> G
    E[Subsystem constants and build guards] --> G
    G --> H[Startup initialisation]
    H --> I[Mutable runtime state]
    J[Physical inputs] --> I
    K[Host commands] --> I
    I --> L[Model and output updates]
    L --> M[Telemetry]
```

This is a conceptual ownership diagram, not an include graph. The source remains a modular Arduino sketch with shared state, not independent dynamically loaded modules.

### User preferences

[`User_settings.h`](https://github.com/OpenSourceNeuro/Spikeling/blob/d0414d929ed159027a60d3016fe23f8c4a1a94f5/Firmware/Spikeling_V3/User_settings.h) defines the default membrane-voltage indicator colour using `VmLedColour`:

```cpp
inline constexpr VmLedColour VM_LED_COLOUR = VmLedColour::Red;
```

To select another default, change only the enumeration member, for example to `VmLedColour::Teal`. Rebuild and upload the sketch. The selected hue is used for the membrane-voltage indicator; verified or indicated spikes are rendered white according to the active model's spike-output logic. The stimulus-status RGB indicator uses separate logic.

| Palette family | Available identifiers |
| --- | --- |
| Red, orange and yellow | `Red`, `Coral`, `Peach`, `Orange`, `Amber`, `Gold`, `Yellow` |
| Green and turquoise | `Chartreuse`, `Lime`, `Green`, `Emerald`, `Mint`, `Teal`, `Turquoise` |
| Blue and violet | `Cyan`, `IceBlue`, `SkyBlue`, `Blue`, `Indigo`, `Violet`, `Purple` |
| Pink and pastel | `Lavender`, `Magenta`, `Rose`, `Pink` |
| White | `WarmWhite`, `White`, `CoolWhite` |

These 28 names refer to source-defined RGB values, not calibrated emitted colour. The default colour preference is distinct from the runtime LED enable state and from PWM resolution or carrier frequency. Do not assume the colour enumeration is a host protocol identifier.

### Hardware configuration

[`Hardware_settings.h`](https://github.com/OpenSourceNeuro/Spikeling/blob/d0414d929ed159027a60d3016fe23f8c4a1a94f5/Firmware/Spikeling_V3/Hardware_settings.h) owns the converter instances and `pins`, an `inline const HardwarePins` object. It groups SPI pins, ADC1 and ADC2 channel assignments, DAC channel indices and direct GPIO signals.

| Identifier | Source value | Meaning |
| --- | ---: | --- |
| `bits8` | 255 | Maximum 8-bit unsigned code |
| `bits10` | 1023 | Maximum 10-bit unsigned code |
| `bits12` | 4095 | Maximum 12-bit unsigned code |
| `dac_bits` | 12 | DAC resolution in bits |
| `dac_max` | 4095 | Maximum DAC code |
| `stim_dac_zero` | 2048 | Nominal neutral stimulus DAC code |
| `stim_dac_span` | 2047 | Symmetric displacement from neutral |

A 12-bit converter has 4096 possible codes including zero. The maximum code is 4095, not 4096. The ADC and DAC channel numbers are not ESP32 GPIO numbers. Unspecified members of the shared ADC mapping structure are zero-initialised, not additional channel assignments. The two ADC objects and the DAC object are mutable peripheral instances, even though the mapping is read-only.

Change these definitions only for a deliberate hardware revision or electrical mapping change. Review the schematic, output scaling and initialisation together. See [Pinout and connectors](../reference/pinout-and-connectors.md) and [Specs](../reference/specs.md) for the complete board reference. A converter resolution or nominal reference voltage is not a connector voltage rating.

### Fixed numerical configuration

[`Model_settings.h`](https://github.com/OpenSourceNeuro/Spikeling/blob/d0414d929ed159027a60d3016fe23f8c4a1a94f5/Firmware/Spikeling_V3/Model_settings.h) groups the shared numerical configuration into namespaces and channel-specific objects.

| Namespace or object | Configuration responsibility |
| --- | --- |
| `pot_config` | ADC midpoint, bipolar mapping dead zone, reference IIR coefficient and filter deadbands |
| `neuron_config` | Model-time interval, Vm encoding endpoints, LED endpoint and reset threshold |
| `axon_config` | Reciprocal of the encoded membrane-voltage span |
| `noise_config` | Physical amplitude mapping and Gaussian distribution coefficients |
| `photodiode_config` | Gain mapping, moving-average window, optical normalisation and adaptation defaults |
| `syn1_config`, `syn2_config` | Channel-specific pin references, gain mapping, decay defaults and analogue offsets |
| `clamp_config` | Physical CC mapping, Current-In filter and mapping, external VC step scaling |
| `stimulus_config` | Strength mapping, custom conditioning, DAC scaling and built-in stimulus timing |

Most namespace constants are `inline constexpr`. The channel configurations are `inline const SynapseConfig` objects, which reference the hardware map. Do not change their pin references as a substitute for updating the hardware map. Their default decay values seed mutable synaptic state; they are not necessarily the decay values used after a host override.

`Timing_functions.h` owns `reference_wall_step_us` (2000 microseconds), `reference_model_step_ms` (0.1 ms) and `StepAlpha`, which caches the time-scaled IIR coefficient. The reference intervals describe the cadence at which coefficients were defined. Do not automatically change the reference model interval whenever changing the integration interval; doing so changes the interpretation of existing coefficients.

The fixed numerical integration step (`neuron_config::dt_ms`, 0.1 ms) is different from the mutable scheduled wall-clock interval (`timing.step_us`, initially 2000 microseconds). Changing board speed does not alter the integration step. See [Firmware overview](index.md) for the timing relationship.

### Built-in neuronal parameter sets

`Izhikevich_parameters.h` defines 20 built-in presets in a lookup table indexed by `IzhikevichModel`. Each entry contains `a`, `b`, `c`, `d` and `v_rest`. The `Count` sentinel is not a selectable preset. A compile-time assertion checks that the table size and enum count agree; it does not check the semantic correspondence of labels and indices.

`General_settings.h` chooses `defaultModel = IzhikevichModel::TonicSpiking` and resolves `defaultParams` at compile time. The startup neuron state copies those parameters into mutable fields. Changing the default preset is distinct from changing a table entry or loading a custom parameter set during an experiment.

!!! warning "Preset compatibility"
    Preserve existing numeric identifiers and check the matching GUI preset dispatch when adding or reordering models. A table-size assertion alone cannot detect an incorrect host-to-firmware mapping. Verify the supported parameter-selection commands and test both built-in and custom presets.

### Subsystem-specific constants and defaults

Not every numerical or hardware-related setting belongs in `Model_settings.h`. Keep subsystem-specific definitions with the subsystem that implements them.

| Example | Source | Classification |
| --- | --- | --- |
| `STIM_LED_RED_DIVISOR = 10` | `Indicator_functions.h` | Fixed stimulus-status red-channel scaling |
| PWM resolution 10 bits, carrier 20 kHz | `Indicator_functions.h` | Initial runtime indicator configuration, applied to hardware during startup |
| `current_in_arm_us = 100000` | `Clamp_functions.h` | Fixed wall-time zero-acquisition criterion |
| `vc::command_min = -110`, `vc::command_max = 80` | `VoltageClamp_functions.h` | Independent VC command limits (model mV), not electrical limits |
| `vc::Runtime::nA_per_legacy_unit = 0.01` | `VoltageClamp_functions.h` | Model current conversion for VC |
| `pharm_ic50` | `Pharmacology_functions.h` | Model-specific drug parameter table; consult the pharmacology implementation for units and interpretation |
| `SamplePacket` size and field-offset assertions | `Telemetry_protocol.h` | Wire-format compatibility constraints |

The hardware PWM defaults are not interchangeable with ADC/DAC resolution. The VC command bounds are distinct from the encoded axon Vm range. Wire layout and units are compatibility contracts, not tuning preferences.

### Build-time configuration

The V3 sketch requires USB CDC on boot and dual-core operation with Arduino on core 1. Its guarded hardware CDC implementation explicitly enforces ESP32 Arduino core 3.3.12. `build_opt.h` sets the USB manufacturer, product and serial branding macros. Keep it alongside the sketch and retain the documented board menu settings. See [Getting source and toolchain](getting-source-and-toolchain.md) for the full build profile.

### Numerical parameter reference (V3)

The following tables describe the audited source, not electrical tolerances or GUI slider limits. Unless stated otherwise, ADC code calculations assume an ideal filtered reading covering 0–4095. Effective runtime values may differ under host overrides. See [Specs](../reference/specs.md) for hardware interfaces and [Calibration](../hardware/calibration.md) for measured electrical characterisation.

#### Model time and voltage bounds

| Identifier | Value | Meaning |
| --- | --- | --- |
| `neuron_config::dt_ms` | 0.1 ms | Numerical model interval, independent of board speed |
| `Vm_min` | -110 mV | Lower model bound and analogue encoding endpoint |
| `Vm_max` | +100 mV | Upper analogue encoding endpoint, not the spike peak |
| `Vm_spike` | -30 mV | Upper graded Vm LED endpoint, not a CC event threshold |
| `Vm_peak` | +30 mV | Izhikevich reset threshold and displayed spike peak |
| `axon_config::Vm_range` | 1/210 per mV | Reciprocal of the encoded membrane-voltage span |
| `vc::command_min`, `vc::command_max` | -110, +80 mV | Independent VC command bounds |
| `vc::Runtime::nA_per_legacy_unit` | 0.01 nA per model unit | Conversion used to feed the equivalent-circuit solver, not a physical current calibration |

The default scheduled wall interval is 2000 microseconds (`General_settings.h`). `DT` accepts integer intervals from 200 to 1,000,000 microseconds in the V3 handler, but the normal GUI settings are 2000, 1000 and 500 microseconds. The requested update rate is `1,000,000 / step_us` Hz, and the nominal model/wall speed ratio is `100 / step_us` with the current 0.1 ms integration interval. These are not measurements of actual update rates or received samples. Changing the integration step can affect Euler stability, decay, event timing and host interpretation; it is not equivalent to changing board speed.

| Requested wall step | Nominal updates/s | Model/wall speed |
| --- | ---: | ---: |
| 2000 us | 500 | 0.05 |
| 1000 us | 1000 | 0.1 |
| 500 us | 2000 | 0.2 |
| 200 us | 5000 | 0.5 (parser limit, not a sustained-performance guarantee) |

#### Physical potentiometers

`pot_config::half_range = 2048` and `deadzone_counts = 4095 / 15 = 273`. Given filtered ADC code `q`, define `x = q - 2048` and `z = sign(x) * max(abs(x) - 273, 0)`. Thus codes 1775 through 2321 inclusive map to zero displacement. The ideal endpoint displacements are -1775 and +1774 counts. The mapping dead zone is distinct from the temporal filter deadband.

| Control | Source coefficient | Mapping | Ideal effective range |
| --- | --- | --- | --- |
| Patch CC | `clamp_config::pot_scaling = 200 / 4095` | `z * pot_scaling` | -86.69 to +86.64 model units |
| Synapse 1 and 2 gain | `synN_config.pot_scaling = 50 / 4095` | `z * pot_scaling` | -21.67 to +21.66 model units |
| Photodiode gain | `photodiode_config::pot_scaling = 25 / 4095` | `z * pot_scaling` | -10.84 to +10.83 gain units |
| Noise | `noise_config::pot_scaling = 25 / 4095` | `max(q - 273, 0) * pot_scaling` | 0 to 23.33 amplitude units |
| Stimulus strength | `str_digitalMap`, `str_analogMap = 100 / 1774` | Round `z * coefficient` | -100 to +100 percent after rounding |
| Stimulus period modifier | `100 / 1775` (in generator) | Round `-z * coefficient` | -100 to +100 percent after rounding |

The noise potentiometer is unipolar; it does not use the centred mapping. The different denominators in stimulus strength and frequency preserve existing integer arithmetic. The scaling numerators are not automatically the attainable maxima. Physical knob travel and host command ranges must be verified separately.

For the physical patch knob in VC, `frac = clip(z / 1775, -1, 1)` and `v_hold = neuron.v_rest + frac * patch.v_cmd_span`. The startup half-span is 70 mV, stored in mutable state. The final command is independently bounded by the VC command limits. For example, with the tonic-spiking reference of -70 mV, the unclipped holding range is approximately -140 to -0.04 mV; with no external step, the lower command is clipped at -110 mV. Do not equate holding voltage with the final applied voltage command when another command source is active.

#### Filters and reference cadence

| Identifier | Default | Domain |
| --- | --- | --- |
| `reference_wall_step_us` | 2000 us | Nominal wall-clock reference |
| `reference_model_step_ms` | 0.1 ms | Model-time reference |
| `alpha_pot` | 0.20 | Wall-time IIR coefficient at reference cadence |
| `deadband_detent` | 6 counts | Physical centre-detent knob output deadband |
| `deadband_smooth` | 2 counts | Noise knob output deadband |
| `alpha_in` | 0.25 | Current-In IIR coefficient, scaled by model-step ratio |
| `cmd_alpha` | 0.25 | Custom stimulus IIR coefficient, scaled by model-step ratio |
| `cmd_deadband` | 2 percentage points | Custom command hold changes only when absolute difference exceeds 2 |
| `photodiode_config::window_size` | 10 samples | Sample-count moving average |
| `inv_window_size` | 0.1 per sample | Reciprocal window length |

For a first-order recurrence `y += alpha * (x - y)`, the equivalent exponential time constant is `tau = -interval / ln(1 - alpha)`. `StepAlpha` uses `alpha_effective = 1 - (1 - alpha)^ratio` with the appropriate nominal interval ratio, caching the result. Physical knob smoothing therefore has a nominal IIR time constant of about 8.96 ms wall time; the Current-In and custom stimulus IIRs each have about 0.348 ms model time (6.95 ms wall time at the default cadence). These are IIR-only calculations, not measured end-to-end response delays. Median-of-three filtering, deadbands, rounding, missed updates and sample-count windows are not made wall-time invariant by this coefficient scaling.

The photodiode moving-average window covers ten model samples (1 ms of model intervals, nominally 20 ms of wall intervals at default speed); its ideal group delay is 4.5 sample intervals. Do not interpret that window as an optical sensor bandwidth measurement.

#### Noise generation

| Identifier | Default | Meaning |
| --- | --- | --- |
| `noise_config::mean` | 0 | Gaussian mean in model current units |
| `sigma_per_amp` | 0.5 | Standard deviation per amplitude unit |
| `pot_scaling` | 25/4095 | Unipolar physical knob mapping |

`update_Noise()` computes `sigma = 0.5 * amplitude` on every tick and calls the independent `GaussianSampler` in `Noise_functions.h` with that standard deviation. Full ideal knob range gives amplitude 23.333 and sigma 11.667 model current units; `NOA` scales the same maximum by its percentage. Zero sigma produces exactly zero and consumes no random draws. The corrected Box–Muller sampler uses open-interval uniforms. `NO1` and the old variance update epsilon are absent from current V3; see [Noise](modes-and-features.md#noise) for historical compatibility. Sigma is not a measured connector noise amplitude.

#### Photodiode gain and adaptation

| Identifier | Default | Meaning |
| --- | --- | --- |
| `full_counts` | 400 counts | Normalisation span above acquired baseline |
| `I_full` | 10 | Model current factor before signed gain and adaptation |
| `ampMin` | 0 | Lower adaptation multiplier bound |
| `default_decay` | 0.001 | Current-dependent adaptation coefficient at reference model step |
| `default_recovery` | 0.025 | Recovery increment at reference model step |

Let `L = clip((average - PD.dark_counts) / full_counts, 0, 1)` and `A = PD.amp`. The current before adaptation-state update is `I_PD = L * I_full * PD.gain * A`. The acquired baseline is the startup illumination reference, not necessarily darkness. The adaptation update subtracts `sign_gain * decay * I_PD * modelStepRatio` if A is above its floor, clipping at zero; recovery subsequently adds `recovery * modelStepRatio` up to one when A is below one. For nonnegative gain the implementation uses sign +1, otherwise -1. The adaptation coefficient is current-dependent, not a standalone exponential time constant. The 400-count span is not calibrated irradiance. With full normalisation and A=1 the physical gain limits imply an initial current around -108.36 to +108.30 model units, before adaptation.

#### Synaptic inputs

| Parameter | Synapse 1 | Synapse 2 |
| --- | ---: | ---: |
| Gain coefficient | 50/4095 | 50/4095 |
| Default current retention per model step | 0.995 | 0.990 |
| Equivalent exponential decay constant | 19.95 ms model time | 9.95 ms model time |
| `analogOffsetLow` | 0 counts | 0 counts |
| `analogOffsetHigh` | 0 counts | 0 counts |

Each digital GPIO rising-edge interrupt increments a bounded pending counter. Both channels are consumed atomically once per model tick; each event advances STP and adds its own signed gain before one multiplication of the legacy tail by the retention coefficient. All events within a batch share the receiving model timestamp. With no events, `I[n+1] = decay * I[n]`. The decay time constant is `-dt_ms / ln(decay)` for retention between zero and one; it is not compensated for a changed numerical timestep. See [Synaptic transmission](modes-and-features.md#synaptic-transmission-and-short-term-plasticity).

The separately acquired analogue presynaptic voltage is mapped from `analogOffsetLow` through `4095 - analogOffsetHigh` to the Vm encoding range. Both offsets are presently zero. This channel does not initiate the legacy synaptic event; the digital rising edge does. Changing these offsets requires a valid nonzero input span and measured justification.

#### External Current-In

| Identifier | Default | Meaning |
| --- | --- | --- |
| `current_in_nominal_zero` | 2048 counts | Reference for zero-acquisition gate |
| `current_in_deadzone_counts` | 273 counts | Mapping dead zone; independent of physical knob mapping |
| `current_in_stable_delta` | 8 counts | Maximum successive filtered-code change during runtime acquisition |
| `current_in_arm_us` | 100000 us | Minimum qualifying runtime acquisition time |
| `current_in_poll_us` | 2000 us | Independent wall-clock runtime zero polling |
| `current_in_max_gap_us` | 4000 us | Maximum qualifying observation gap |
| `input_scaling` | 0.1 model unit/count | CC mapping after dead-zone removal |
| `v_step_max` | 70 mV | VC step scaling and magnitude cap |

Startup uses 256 samples separated by nominal 200 us delays, all strictly within the nominal zero window. Runtime acquisition also checks raw and filtered readings and stability; polling is independent of model cadence at 2000 us with a 4000 us maximum qualifying gap and at least 100 ms of qualifying observations. The acquired zero is retained while armed. It is not a general cable-presence detector.

For rounded filtered code `q` and learned zero `q0`, define `z_in = sign(q-q0) * max(abs(q-q0)-273, 0)`. In CC the external contribution is `0.1 * z_in`; in VC the signed increment is `sign(z_in) * min(70, 70 * abs(z_in) / 2047)` mV, before independent command limits and source selection. At q0=2048, the ideal ADC endpoints give -177.5 to +177.4 CC model units and approximately -60.70 to +60.66 mV VC increments. The 70 mV configured magnitude is a cap, not a guarantee of available step amplitude. Current-In must not also contribute a separate injected current in VC. See the [calibration reference](../hardware/calibration.md) for acquisition procedures.

#### Stimulus generator

| Identifier | Default | Meaning |
| --- | --- | --- |
| `str_analog_min` | 5 percent | Common analogue and optical activation threshold |
| `current_scaling` | 20.47 DAC codes per percentage point | Signed displacement from neutral DAC code |
| `stim_dac_zero` | 2048 | Neutral code |
| `stim_dac_span` | 2047 | Symmetric displacement at 100 percent |
| `dutyCycle` | 500 ticks | Base period parameter (not a duty percentage) |
| `dutyCycle_Min` | 10 ticks | Additive period offset |

For an active signed percentage `p`, the analogue output code is `2048 + sign(p) * round(20.47 * min(abs(p), 100))`, clipped to 0–4095. Inactive commands use 2048. Full negative and positive commands yield codes 1 and 4095, respectively. Both built-in and custom optical PWM require positive polarity and the common 5-percent activation condition (after conditioning in custom mode). The optical PWM duty code is approximately `round(1023 * p / 100)` for active positive optical percentages, bounded to 0–1023. The 20 kHz hardware PWM carrier is different from the stimulus envelope frequency.

The built-in period is latched at phase zero, including the first cycle, as `N = max(2, round(500 + 5 * stim.freq + 10))` model ticks. For the physical modifier range -100 to +100, this gives 10–1010 ticks (1–101 ms model time). The first half contains `floor(N/2)` active ticks, so the envelope duty ratio is approximately, not always exactly, 50 percent. Frequency is the reciprocal of period; the modifier is not frequency in Hz.

| Period modifier | Ticks | Model period | Nominal model frequency | Wall frequency at 2000 us |
| ---: | ---: | ---: | ---: | ---: |
| -100 | 10 | 1 ms | 1000 Hz | 50 Hz |
| 0 | 510 | 51 ms | 19.61 Hz | 0.980 Hz |
| +100 | 1010 | 101 ms | 9.90 Hz | 0.495 Hz |

Custom stimuli are not ideal DAC reconstructions of the host command: the held command, IIR, rounding, activation threshold and output clipping condition the waveform. The trigger is a model-step marker; host timing and physical output alignment should be verified when timing matters.

#### Axon encoding and indicators

The axon DAC maps `neuron.v_out` to `round(4095 * clip((v_out + 110) / 210, 0, 1))`. A +30 mV displayed spike maps to code 2730, not full scale. The nominal model-voltage increment per DAC code is 210/4095 mV (about 0.0513 mV). This is encoding resolution, not physical measurement accuracy. Physical DAC voltage depends on converter reference and analogue circuitry.

The indicator PWM defaults are 10 bits and 20 kHz. The Vm brightness mapping is a clipped inverse CIE L* relation from -110 to -30 mV; it is a perceptual approximation, not a calibrated luminance measurement. Spike flashes are separately rendered white. Neither RGB brightness nor PWM carrier frequency should be treated as the spike waveform or the model integration rate.

#### Numerical audit observations

- Distinguish the maximum converter code, number of levels, centred half-range and usable displacement after dead-zone removal.
- The physical gain endpoints and external VC step endpoints are less than some nominal scaling numerators. This is existing mapping behaviour, not proof of a defect.
- Physical knob IIRs are wall-cadence scaled; Current-In and custom stimulus IIRs are model-cadence scaled. Fixed sample windows and the legacy synaptic retention factor have different timing semantics.
- Both stimulus modes use a common 5-percent threshold; a marker is independent of amplitude and does not establish physical onset.
- Model voltage/current units, electrical volts, ADC/DAC codes, PWM duty and telemetry quantisation are independent concepts. No measured connector accuracy or physical calibration is implied.

These observations preserve source behaviour. Any change to mapping, numerical interval or thresholds requires targeted firmware/GUI compatibility review and the relevant regression tests.

## Runtime settings

`General_settings.h` contains the initial state of the scheduler, neuron, clamp, noise generator, photodiode, two synapses and stimulus generator. Other subsystem headers own their own mutable state. A default compiled into the binary can subsequently be replaced by a physical control or by a valid host command.

For example, the board starts in current clamp, with the tonic-spiking preset and the default requested wall period of 2000 microseconds. Physical controls are read during model updates; GUI overrides can change which source supplies a parameter. Do not infer the effective experimental configuration solely from the initialisers.

Record the actual mode, selected preset or custom parameters, active control sources, command settings and firmware/GUI versions with a recording. See [Modes and features](modes-and-features.md) and [Serial protocol](serial-protocol.md) for the related experimental and host interfaces.

### Runtime state and authority

The authoritative experimental state resides on the board, not in the visual state of a GUI widget. A host should distinguish its requested value, the last confirmed board state (where reporting is supported), and the value actually used by the next model step. A command that changes a setting is not necessarily a command that returns an acknowledgement.

| State category | Examples | Persistence |
| --- | --- | --- |
| Immutable configuration | `neuron_config::dt_ms`, converter resolution | Built into the firmware |
| Startup defaults | `timing.step_us`, default neuron, ownership flags | Initialised on boot; may be replaced at runtime |
| Selected control source | `patch.cc_source`, `patch.vc_hold_source`, `syn1.gain_source` | Mutable until a source-changing command or relevant transition |
| Acquired reference | `patch.current_in_zero`, `PD.dark_counts` | Acquired by the firmware; not an ordinary host setting |
| Dynamic model state | `neuron.v`, `neuron.u`, synaptic tails, adaptation and release state | Evolves with model steps; reset behaviour is subsystem-specific |

Do not infer non-volatile persistence from runtime state. No general save/restore-to-flash contract is established by this reference. A GUI disconnect is not a hardware reset.

### Physical controls and host overrides

`Control_settings.h` defines `ControlSource::Physical` and `ControlSource::Host`. The seven physical knobs supply eight stored ownership selections because the patch knob has separate CC and VC state. All start Physical. Valid host commands acquire ownership even at a numerical value of zero. While host-owned, the relevant physical filter is invalidated; returning to physical control refreshes stale history on the next eligible acquisition, rather than replaying an old filtered value.

| Parameter | Ownership field | Host command | Return to physical control |
| --- | --- | --- | --- |
| CC patch | `patch.cc_source` | `PC1 value` in CC | `PC0` in CC |
| VC holding | `patch.vc_hold_source` | `PC1 value` in VC | `PC0` in VC |
| Noise | `noise.source` | `NOA level` | `NO0` |
| Photodiode gain | `PD.gain_source` | `PG1 value` | `PG0` |
| Stimulus strength | `stim.strength_source` | `ST1 value` | `ST0` |
| Stimulus period modifier | `stim.frequency_source` | `FR1 value` | `FR0` |
| Synapse 1 gain | `syn1.gain_source` | `SG11 value` | `SG10` |
| Synapse 2 gain | `syn2.gain_source` | `SG21 value` | `SG20` |

Ownership of the knob is independent of acquiring the associated experimental input. The USB handlers reject missing, extra, malformed and nonfinite arguments before changing values or ownership. `Serial_validation.h` defines supported numerical domains. See [Serial protocol](serial-protocol.md) for complete syntax and the line-length limitation of the bundled parser.

| Host command | Accepted wire value | Effective meaning |
| --- | --- | --- |
| `PG1 value` | -100 to +100 | Signed gain = value * 0.1 |
| `SG11 value`, `SG21 value` | -100 to +100 | Signed gain = value * 0.25 |
| `SD11 value`, `SD21 value` | 0 to 1000 | Retention = value / 1000 |
| `PD1 value`, `PR1 value` | 0 to 1 | Direct adaptation/recovery coefficient |
| `PC1 value` in CC | -100 to +100 | Legacy model current |
| `PC1 value` in VC | -110 to +80 mV | Holding voltage; HoldingPlusInput pathway |
| `NOA level` | 0 to 100 | Percentage of maximum generated-noise amplitude |
| `FR1`, `ST1`, `SC1` | Integers -100 to +100 | Period modifier or signed amplitude |

These are model-command limits, not electrical limits or guarantees of physiological realism.

### Default coefficients are a separate selection layer

The photodiode adaptation/recovery and synaptic retention coefficients use `ParameterSource::Default` or `ParameterSource::Host`. They start Default; the default value is reloaded during the relevant update, not necessarily when the command is parsed.

| Coefficient | Source field | Host override | Restore compiled default |
| --- | --- | --- | --- |
| Photodiode decay | `PD.decay_source` | `PD1 value` | `PD0` |
| Photodiode recovery | `PD.recovery_source` | `PR1 value` | `PR0` |
| Synapse 1 decay | `syn1.decay_source` | `SD11 value` | `SD10` |
| Synapse 2 decay | `syn2.decay_source` | `SD21 value` | `SD20` |

Restoring a coefficient does not disable the physiological process or imply resetting its dynamic state. In particular `PD0` does not turn off photodiode adaptation. The decay and recovery values are reloaded during the relevant update routine, not necessarily at the instant a command is parsed.

### Noise and stimulus source selection

Noise has two ownership paths: physical knob or host amplitude (`NOA`). Both generate samples onboard through the same independent Gaussian sampler. `NO0` restores physical ownership and clears the stored GUI amplitude. The former direct-current noise command is not registered in current V3.

`stim.mode` selects `StimulusMode::BuiltIn` or `StimulusMode::Custom`, independently of the two built-in parameter owners. `SC1 value` selects custom playback and supplies its command; `SC0` selects the built-in generator. Actual transitions clear the counter, period, custom command/filter history, marker and pending trigger. Repeated `SC1` commands in Custom preserve the filter history. Built-in strength/frequency values and owners survive transitions. `TR` is accepted only in Custom; multiple pending requests can coalesce.

### Clamp mode, solver and command source

CC/VC selection (`VCM`), passive/active backend (`VCA`), finite-access/ideal solver (`VCI`), command pathway (`vc::Source`) and parameter ownership are distinct axes. `HoldingPlusInput` permits Current-In voltage increments whether the holding owner is physical or host.

| Operation | Effect |
| --- | --- |
| Enter VC from CC | Transactionally reset both VC backends from current Vm; inherit CC owner into VC holding owner; initialise bounded hold from Vm; select HoldingPlusInput; restart VC tick clock |
| `PC1 value` in VC | Host holding voltage with HoldingPlusInput |
| `PC0` in VC | Physical holding owner with HoldingPlusInput |
| `VCMD value` | Host Direct absolute command, ignoring Current-In increment |
| `VSTEP target delay duration` | Host Step pathway; capture holding voltage and schedule model-time interval |
| `VSP value` | Set physical VC knob half-span, greater than 0 through 190 mV |
| `VRS` | Reset solver at internal Vm; clear reported clamp current and select HoldingPlusInput; not a full reset |
| Return to CC | Transfer last accepted VC voltage to CC; preserve independently retained CC current and owner; clear voltage increment |

Entering VC intentionally overwrites the previously stored VC holding owner and voltage using the entry policy above. Separate storage does not mean each VC hold is restored unchanged on re-entry. Mode changes re-anchor scheduling and clear transient pharmacological spike-detection state. Failed VC entry leaves the mode unchanged. The command pathway may remain stored when inactive; interpret BOW context with the actual mode.

### Preset and custom neuron transitions

`NEU index` selects a validated preset from the 20-entry table; `NE a b c d` applies four custom parameters and retains the current `v_rest`. The handler rejects missing or trailing parameters before application. Custom selection sets `selected_model = -1`; `isCustomModel()` derives the custom state from that identifier. A preset sets its index. Custom arguments are bounded: a 0–1, b -2–2, c -100–29 mV, d -100–100.

Both routes use `applyNeuronParameters()`: they update parameters, reset `v` to `v_rest`, initialise `u = b * v`, update `v_out`, clear total current, reset intrinsic pharmacology and clear recorded clamp current. In VC they also reset the solver and set the HoldingPlusInput source with a bounded resting-voltage command. These operations are not a complete reset of every input, control owner or synaptic model state. The custom CSV is a host-side representation; its additional settings, where present, require separate commands. Do not infer firmware ownership changes solely from loading a CSV into the GUI.

### Indicators and synchronisation

Physical button presses are sampled and debounced (30 ms) using independent state. The accepted rising edge calls the shared LED or buzzer toggle helper. Host `LED1`/`LED0` and `BZ1`/`BZ0` commands use the same enable helpers with explicit Boolean state. Disabling an indicator clears its corresponding output; enabling it permits subsequent model-driven output rather than forcing a permanent light or sound. The LED enable state covers Vm and stimulus-status RGB indicators, not the external optical stimulus PWM.

`BST id` reports indicator enable flags; `BOW id` reports all twelve ownership selections and experimental context; `BNV id group` reports stored numerical settings. `PHS2 ?` (also `PHS ?`) reports receptor identity and gains. `BDG id` reports cumulative acquisition diagnostics. All are observational; responses may be omitted under backpressure. `CON` clears only extended VC stream negotiation, and `VCSTRM` enables it. A status response is not a command acknowledgement. The matching GUI reconciles confirmed observations without echoing commands; see [Serial protocol](serial-protocol.md).

### Reproducible runtime configuration and regression checks

Record the actual configuration rather than just the startup defaults: PCB revision, firmware and GUI commits, clamp mode and solver, selected preset or custom parameters and `v_rest`, requested wall interval, active source and effective value for each control, adaptation and decay overrides, stimulus mode, Current-In neutral state, STP and pharmacology parameters, and relevant recording metadata. A saved GUI session is not proof of the board's live state.

For changes to arbitration or state reporting, verify the following using [Build and flash](build-and-flash.md#verify):

- Transfer each of the seven controls to the host, move its physical knob, and verify that the host value remains effective; return to physical and verify the actual knob resumes control.
- Reject malformed overrides without changing either the previously accepted value or its owner.
- Test both noise owners and return from custom stimulus playback with mixed strength and frequency ownership.
- Test CC/VC transitions with both patch owners, including direct and timed VC commands, and verify the CC owner is retained and VC entry inherits it.
- Load a built-in and custom neuron with mixed overrides, checking intrinsic reset and independent input ownership.
- Exercise indicator button/GUI changes and reconnect using the matching GUI; where status reporting is supported, check that displayed state follows the board without a feedback loop.
- Repeat at supported board speeds and verify ordinary telemetry and recording remain usable.

Use the [Firmware troubleshooting](troubleshooting.md) guide for failure isolation. Do not change calibration constants to compensate for an ownership or protocol mismatch.

## Calibration constants

Separate fixed conversion coefficients from acquired electrical or optical references. The neutral DAC code is fixed; the Current-In zero is acquired from ADC observations. The photodiode normalisation span is fixed, whereas its startup baseline depends on measured illumination. Potentiometer filter initialisation seeds measured values but does not recalibrate their electrical midpoint.

See [Calibration](../hardware/calibration.md) for signal conversions, baseline acquisition and electrical characterisation. Do not treat source constants as measured tolerances or modify them to compensate for an uncharacterised hardware fault.

## Configuration change checklist

- Identify the intended owner and distinguish fixed constants, startup defaults, acquired references and live state.
- Check the units, numerical ranges and dependent mappings before editing.
- Prefer host overrides for experimental changes that are already supported.
- Preserve board-specific pin assignments, preset identifiers and protocol layout unless deliberately migrating them.
- Check whether a firmware change also requires a GUI, emulator, recording or documentation update.
- Record the source revision and changed values, compile using the documented toolchain, and run the relevant [build and flash acceptance tests](build-and-flash.md#verify).

For a complete command reference and compatibility contract, see [Serial protocol](serial-protocol.md).
