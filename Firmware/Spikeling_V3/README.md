# Spikeling V3 — firmware architecture and developer reference

This reference describes the ESP32-S3 sketch in this directory, including the
Phase 4 numerical, acquisition and transport developments. For hardware selection,
Arduino installation, bundled libraries and general upload instructions, see the
[firmware overview](../README.md). V2.5 has a different implementation and pinout.
The current source is authoritative if a general overview describes an older V3
interface. Source support is not a claim that every feature is in a published release.

## Build and configuration

Open [Spikeling_V3.ino](Spikeling_V3.ino) in Arduino IDE with all its accompanying
headers and `build_opt.h`. Select **ESP32S3 Dev Module** for the v3.2 N4 hardware.
Use the bundled SerialCommand Advanced, MCP_ADC and MCP_DAC libraries in
[`../Librairies/`](../Librairies/). The V3 noise sampler is self-contained; the
Gaussian library is no longer required for this sketch. Wi-Fi libraries are not
required for the normal USB build.

| Setting | Intended V3 build |
| --- | --- |
| ESP32 Arduino core | 3.3.12 (compile-time requirement on the guarded HWCDC path) |
| USB Mode | Hardware CDC and JTAG |
| USB CDC On Boot | Enabled |
| Arduino Runs On | Core 1, dual-core configuration |
| CPU Frequency | 240 MHz |
| Flash Frequency / Mode | 80 MHz / QIO |
| Flash Size | 4 MB for the documented N4 module |
| PSRAM | Disabled |

Menu names depend on the installed toolchain. The sketch checks CDC on boot and
core selection; the guarded hardware CDC path in `VoltageClamp_functions.h`
checks the exact Arduino core version. Do not remove the version guard merely to
make a different core compile: the driver behaviour must be reviewed and tested.
Record the exact board settings, toolchain, library versions and source commit.
Verify, upload with the GUI disconnected, then explicitly reconnect in the GUI.

[`build_opt.h`](build_opt.h) contains compiler options, not C++ declarations.
It passes the USB manufacturer `Open Source Neuro`, product `Spikeling` and serial
macro value `__MAC__` to the build. Whether the selected USB backend uses these
macros in its descriptors depends on the core; they are not a firmware version or
boot identifier. Preserve the quoting/escaping; do not insert C++ comments into
this options file. `User_settings.h` is the appropriate place to change the
compile-time membrane-voltage LED palette preference.

## Module inventory

The sketch uses header-based implementation with shared inline state, not
separate compiled libraries for each module. Preserve include dependencies and
avoid introducing duplicate state or transport-specific copies of model logic.

| Layer | Source | Responsibility |
| --- | --- | --- |
| Entry point | [Spikeling_V3.ino](Spikeling_V3.ino) | Initialisation, scheduler, backend selection and publication |
| Configuration | [User_settings.h](User_settings.h) | Compile-time user preferences |
| Configuration | [Hardware_settings.h](Hardware_settings.h) | GPIO, SPI, external ADC/DAC mapping and conversion constants |
| Configuration | [Model_settings.h](Model_settings.h) | Numerical limits and reference coefficients |
| Configuration | [Control_settings.h](Control_settings.h) | Physical/host, default/host and waveform selection types |
| State | [General_settings.h](General_settings.h) | Shared runtime state and scheduling anchor |
| Hardware | [Hardware_functions.h](Hardware_functions.h) | Peripheral setup, initial PWM diagnostics and filter seeding |
| Hardware | [Potentiometer_functions.h](Potentiometer_functions.h) | Median/IIR/deadband filtering, stale-history refresh |
| Hardware | [Indicator_functions.h](Indicator_functions.h) | RGB mapping, PWM cache, debounced buttons and buzzer enable |
| Hardware | [SpikeIO_functions.h](SpikeIO_functions.h) | GPIO edge counters, atomic consumption and axonal TTL rendering |
| Models | [Izhikevich_parameters.h](Izhikevich_parameters.h) | Built-in presets and model identifiers |
| Models | [CurrentClamp_functions.h](CurrentClamp_functions.h) | Conventional CC integration and reset event |
| Models | [VoltageClamp_functions.h](VoltageClamp_functions.h) | Passive/active circuit solver, HH kinetics, VC protocol clock and guarded USB configuration |
| Models | [Clamp_functions.h](Clamp_functions.h) | Clamp transitions, Current-In calibration and VC solver inputs |
| Models | [Noise_functions.h](Noise_functions.h) | Independent Gaussian noise sampler |
| Models | [Core_functions.h](Core_functions.h) | Optical input, synaptic input, current summation and output rendering |
| Models | [STP_functions.h](STP_functions.h) | Event-based short-term plasticity |
| Models | [Pharmacology_functions.h](Pharmacology_functions.h) | Intrinsic CC perturbations, receptors, stochastic release and status |
| Outputs | [Stimulus_functions.h](Stimulus_functions.h) | Built-in and host-driven waveforms and output mapping |
| Timing | [Timing_functions.h](Timing_functions.h) | Nominal wall/model-time filter coefficient scaling |
| USB | [Serial_functions.h](Serial_functions.h) | Registered ASCII commands and solicited status responses |
| USB | [Serial_validation.h](Serial_validation.h) | Numeric argument-domain predicates |
| USB | [Telemetry_protocol.h](Telemetry_protocol.h) | Scientific packet layout and status encoders |
| USB | [Telemetry_functions.h](Telemetry_functions.h) | Quantise and submit scientific samples |
| USB | [Telemetry_transport.h](Telemetry_transport.h) | Single-attempt submission and saturating diagnostic counters |
| Experimental | [WiFi_functions.h](WiFi_functions.h) | Dormant WebSocket path, not USB-equivalent |
| Build | [build_opt.h](build_opt.h) | USB branding compiler definitions |

## Startup and execution order

`setup()` executes once:

1. Configure USB before `Serial.begin()`, initialise GPIO, PWM, SPI and converters,
   seed noise and initialise physical filters.
2. Acquire the startup optical reference and Current-In zero. Ambient light and
   a neutral electrical input are assumptions, not independently verified facts.
3. Register serial commands, seed pharmacology and reset intrinsic state.
4. Render initial Vm without a spike, then attach the incoming TTL interrupts.
5. Synchronise the wall-clock scheduler after calibration.

`loop()` services runtime Current-In zero acquisition outside the scheduled model
updates. When a tick is due, it runs the following sequence:

```mermaid
flowchart TD
  A[Poll runtime Current-In calibration] --> B{Tick due?}
  B -->|No| A
  B -->|Yes| C[CC or VC scheduling policy based on entry mode]
  C --> D[Serial commands and physical buttons]
  D --> E[Patch control, noise and photodiode]
  E --> F[Advance STP tick, consume TTL batch and update synapses]
  F --> G[Stimulus outputs, Current-In, stimulus indicator]
  G --> H[Sum input currents]
  H --> I{Selected numerical backend}
  I -->|VC| J[Passive or active circuit solve]
  I -->|Pharmacological CC| K[Intrinsic pharmacology step]
  I -->|Conventional CC| L[Izhikevich step]
  J --> M[Render Vm and CC event outputs]
  K --> M
  L --> M
  M --> N{Accepted sample?}
  N -->|Yes| O[Attempt scientific frame submission]
  N -->|No| P[Count solver omission]
  O --> A
  P --> A
```

The scheduling decision uses the mode before serial processing, whereas the
numerical backend uses the mode after command processing. A rejected VC solve
preserves the last accepted membrane/recovery state; input processing, event
consumption and VC protocol progression have already occurred. No stale sample
is transmitted as a new scientific observation. Rendering still runs, without
claiming a CC spike in VC.

## Timing domains

| Domain | Meaning |
| --- | --- |
| Wall-clock scheduling | `timing.step_us`, default 2000 us, accepted 200–1,000,000 us |
| Model time | `neuron_config::dt_ms`, fixed 0.1 ms per tick |
| VC protocol time | Integer model ticks; durations must align to the model interval |
| STP event time | Receiving model-step counter; events within a batch share the same timestamp |
| Electrical/physical time | GPIO pulse constraints, button debounce, runtime zero acquisition |

The `DT` command changes wall cadence, not the numerical step. Nominal model
speed is `100 us / timing.step_us`: 2000, 1000 and 500 us correspond to x0.05,
x0.1 and x0.2 respectively. The 200 us parser minimum does not prove sustainable
5000 updates/s. Measure actual rate and transport behaviour on hardware.

CC advances its scheduling anchor by one interval and can catch up across
successive loop calls. VC re-anchors to the current wall time and counts discarded
whole overdue periods; those periods are not simulated. Mode transitions and
cadence changes can re-anchor scheduling. Neither policy provides hard-real-time
guarantees. Selected filter coefficients are scaled to the *nominal* interval;
median windows and deadbands are not time-compensated.

## Numerical and physical signal boundaries

- CC uses legacy model current units; `v` and `u` evolve in model time. A reset
  event renders a separate `v_out` peak. The LED brightness endpoint is not a
  spike detector. Initial `v_rest` and `u = b*v_rest` are not necessarily equilibrium.
- Optional pharmacological CC is a phenomenological teaching model. VC uses a
  separate passive or HH-like active equivalent circuit. The explicit current
  conversion is 0.01 nA per legacy model unit, not a measured biological calibration.
  VC clamp current is interval-averaged inward injection; ionic currents use an
  outward sign convention. Command voltage and resulting Vm need not be equal.
- Digital synapse inputs (TRS tip) provide rising edges through software GPIO
  ISRs. Analogue presynaptic voltage (ring) is separately sampled for monitoring.
  Each channel holds up to 8192 pending edges; batches have no per-edge timestamps
  or cross-channel ordering. STP and release are evaluated per consumed event;
  decay advances once per model tick. ISR losses before counting are undetectable.
- Ownership is explicit, not inferred from parameter magnitude. Host overrides
  invalidate physical filter history; returning to physical control uses a fresh
  median of three successive ADC readings. Default-owned numerical parameters are
  distinct from physically owned parameters.
- Current-In uses a neutral reference and runtime qualification independent of
  model cadence. In CC it supplies injected current; in VC it supplies a voltage
  increment for the holding-plus-input pathway, not a second injected current.
  Direct and step commands select their own command pathway.
- Analogue and optical stimulus signals are physical outputs. They are not
  automatically injected into the local neuron. An external connection is needed.
  Negative commands do not produce light; signed analogue output uses a nominal
  neutral DAC code of 2048. LED/buzzer enable flags do not disable scientific outputs.

Use the revision-specific schematic and hardware documentation for electrical
limits. Model voltages and currents are not connector ratings. Do not attach this
teaching board to living subjects.

## USB protocol

Host commands are case-sensitive ASCII, processed within scheduled ticks. The
registry in `Serial_functions.h` is authoritative. Normal data use native USB
Serial/JTAG; the API baud parameter 500000 is not a physical UART bit rate.
`CON` clears extended-VC stream negotiation only, not ownership, model or counters.
`VCSTRM` opts into the extended sample in VC. Unknown/malformed commands are silent;
there is no general ASCII acknowledgement stream. `VPID` is a registered legacy
command rejected internally, not an active PI controller. `VCINFO`, `PHQ`, `VC1`
and `VC2` are not registered commands in this source.

| Header | Bytes | Request | Contents |
| --- | ---: | --- | --- |
| AA 55 | 18 | Continuous | Standard scientific sample |
| AA 56 | 20 | `VCSTRM` opt-in, VC only | Sample + applied Vcmd |
| AA 57 | 6 | `BST id` | Indicator enable flags |
| AA 58 | 8 | `BOW id` | Control ownership and context |
| AA 59 | 11 | `PHS` / `PHS2` | Pharmacology receptor/gain status |
| AA 5A | 41 | `BNV id 0` | Peripheral numerical settings |
| AA 5B | 55 | `BNV id 1` | Model numerical settings |
| AA 5C | 93 | `BDG id` | Acquisition diagnostics |

Scientific samples contain eight little-endian signed int16 fields in this order:
rendered Vm, signed stimulus state, total injected CC current or VC clamp current, synapse 1 monitored
Vm, synapse 1 current, synapse 2 monitored Vm, synapse 2 current, trigger marker.
The extended VC frame appends applied Vcmd. Voltage/current channels are divided
by 100 on decoding; stimulus and trigger are unscaled. VC synaptic telemetry
represents scaled effective input values rather than solver-averaged ionic currents.
Quantisation saturates and encodes NaN as zero, with no missing-data sentinel.
Scientific frames do not carry a CRC, sequence number or timestamp.

Status frames use protocol version 1. Except AA 59, they include an echoed uint8
request ID (0–255) and CRC-8/ATM (poly 0x07, initial 0, no reflection or final XOR)
covering version, ID and payload, not the header. AA 59 uses XOR and no request ID.
Multibyte numerical fields use little-endian order; consult the encoders for exact
field layouts. Status responses are solicited; capacity checks may skip a response.
Do not inject manual requests while another client owns the serial port.

### Acquisition diagnostics

`BDG id` returns `AA 5C`, version, request ID, eleven little-endian uint64 values
and CRC-8 (93 bytes total). Counter order is:

| Index (zero-based) | Counter |
| ---: | --- |
| 0 | sample_full_return |
| 1 | sample_zero_return |
| 2 | sample_short_return |
| 3 | status_full_return |
| 4 | status_zero_return |
| 5 | status_short_return |
| 6 | status_capacity_skipped |
| 7 | solver_omitted |
| 8 | vc_periods_skipped |
| 9 | syn1_counter_overflow |
| 10 | syn2_counter_overflow |

Counters are lifetime saturating totals; the ISR counters are uint32 internally
and zero-extended for transport. The snapshot precedes submission of its own
response. Normal sample submission attempts a single write without capacity
precheck, preserving HWCDC recovery behaviour. Status submission can skip a frame
when reported capacity is insufficient. Neither path retries fragments or flushes
queued data. A full write return does not guarantee host receipt; the driver can
lose queued bytes without reporting a short write. Solver omissions, skipped
wall periods and ISR counter overflows are different events and cannot be summed
as a count of lost samples. Even zero counter differences do not prove continuity.
A counter comparison assumes the same boot and no saturation; monotonicity alone
cannot prove that a reboot did not occur.

With the matching Phase 4 GUI, the Diagnostics action and recording boundary
snapshots expose these counters. Boundary snapshots are approximate, optional and
not aligned to exact numerical ticks; the CSV scientific columns remain unchanged.
A timeout is unavailable information, not zero errors. See the host
[`acquisition_diagnostics.py`](../../Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/hardware/acquisition_diagnostics.py)
and recording metadata implementation when maintaining both sides of the protocol.

## Known limitations and deferred work

- **FW-16 — pharmacology switching:** current-mode enabling can adopt a legacy
  current tail, whereas conductance-mode enabling clears receptor conductances;
  continuity and reconstruction of earlier stochastic release are not guaranteed.
- **FW-19 — Wi-Fi parity:** Wi-Fi is disabled. Its legacy validation, cadence bounds,
  VC command handling, dispatcher and telemetry differ from USB. Review before
  enabling, ideally using shared transport-independent command validation.
- The Current-In zero qualification cannot distinguish a small stable command
  from a true neutral baseline. The photodiode reference is not absolute darkness.
- Custom trigger requests may coalesce before a tick. Buttons are polled rather
  than interrupt-captured; short presses may be missed. PWM API success is not
  independent electrical or optical verification.
- GPIO interrupt counters cannot prove lossless edge capture. USB telemetry has
  no exact host sample-gap identification. A future sequence/timestamp protocol
  requires an explicitly versioned host/firmware change.
- Model parameters and pharmacological concentrations are teaching-model
  settings, not universal physiological or pharmacological measurements.

## Maintenance and validation

Preserve model units, ownership, timing domains and wire compatibility. When
changing the generated HH gate table, regenerate from the corresponding kinetics
rather than editing values manually. Keep scientific state changes distinct from
hardware and transport diagnostics. Test numerical backends independently as well
as on the physical board. For a firmware release, record the source and GUI
versions, build settings and actual acceptance results: compile/upload, USB
reconnect, both clamp modes, calibration, ownership restoration, optical and
analogue stimuli, quantitative TTL/event handling, STP, release, pharmacology,
recordings and diagnostics. Do not infer measured cadence or continuity from a
successful compilation or visually plausible traces.

Firmware is GPL-3.0-or-later; see [licence](../../LICENSES/GPL-3.0-or-later.txt)
and original source notices. The [Spikeling publication](https://doi.org/10.1371/journal.pbio.2006760)
and [Izhikevich model paper](https://doi.org/10.1109/TNN.2003.820440) provide scientific context.

Original rights-cleared documentation prose is licensed under [CC BY-SA 4.0](../../LICENSES/CC-BY-SA-4.0.txt); firmware source and dependencies retain their applicable licences. See the [repository licensing policy](../../Governance/LICENSING.md).
