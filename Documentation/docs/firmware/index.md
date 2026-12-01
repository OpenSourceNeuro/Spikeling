# Firmware

Spikeling firmware runs a computational neuron on an ESP32 microcontroller. It processes physical and host-controlled inputs, advances the numerical model, drives the electrical and optical interfaces, and exchanges commands and telemetry with the shared desktop application.

Use this section to build, configure, understand and extend the embedded implementation. For an assembled device, start with [Hardware setup](../quickstart/hardware-setup.md) and [Flash firmware](../quickstart/flash-firmware.md). For electrical signals and mechanical construction, use the [hardware manual](../hardware/index.md).

!!! important "Select the correct hardware target"
    Identify the PCB revision before compiling or uploading a sketch. A shared GUI does not imply interchangeable firmware, identical signal mappings or feature parity. Spikeling is an educational computational model, not an instrument for connection to living subjects.

## Firmware overview

### Choose a firmware target

| Property | V2 — PCB v2.0–v2.4 | V2.5 — PCB v2.5 | V3 — PCB v3.2 |
| --- | --- | --- | --- |
| Source | [Spikeling_V2](https://github.com/OpenSourceNeuro/Spikeling/tree/83b79ebbcd011227ef96cfa19babeb6a8bdc2777/Firmware/Spikeling_V2) | [Spikeling_V2.5](https://github.com/OpenSourceNeuro/Spikeling/tree/83b79ebbcd011227ef96cfa19babeb6a8bdc2777/Firmware/Spikeling_V2.5) | [Spikeling_V3](https://github.com/OpenSourceNeuro/Spikeling/tree/d0414d929ed159027a60d3016fe23f8c4a1a94f5/Firmware/Spikeling_V3) |
| Status | Compiled — electrical acceptance blocked | Compiled — M2 pending | Existing V3 source, unchanged |
| Microcontroller | ESP32-WROOM-32 | ESP32-WROOM-32 | ESP32-S3-WROOM-1 |
| Arduino target | ESP32 Dev Module | ESP32 Dev Module | ESP32S3 Dev Module |
| Serial transport | UART | UART | Native USB Serial/JTAG (hardware CDC) |
| Analogue acquisition | Two MCP3208, 5 V reference | Two MCP3208, 3.3 V reference | Two MCP3208 |
| Analogue output | Internal ESP32 DAC | Internal ESP32 DAC | External MCP4922 DAC |
| Model and clamp | V3-derived; not validated | V3-derived; not validated | Izhikevich or pharmacology-aware CC; passive and active VC |
| Neuron presets | 12 physical presets planned; all 20 via host | 12 physical presets planned; all 20 via host | Host interface |

!!! warning "V2 modernisation — development only"
    The V3-derived targets `Firmware/Spikeling_V2/` (PCB v2.0–v2.4) and `Firmware/Spikeling_V2.5/` (PCB v2.5) passed M1G compilation against Arduino-ESP32 3.3.12. They are development builds, not released firmware; controlled V2.5 testing requires the [M2 preflight](https://github.com/OpenSourceNeuro/Spikeling/blob/dev_max/Firmware/V2-M2-bring-up.md). Do not power original 5 V boards until their electrical interfaces are remediated. The original V2.5 sketch is [archived unchanged](https://github.com/OpenSourceNeuro/Spikeling/tree/f98a4a098eeba516d5341a1c98c3f46869088215/Documentation/Archives/Spikeling%20v2.5/Firmware/Spikeling_V2.5). Use a known-good, board-matched firmware for recovery. The legacy 5 V interfaces of v2.0–v2.4 are not electrically validated; historical operation does not establish compliance.

V4 is reserved for a future generation; no V4 sketch is present in the audited source. Consult [Revisions](../hardware/revisions.md) before working with an archived or mixed-generation board.

### Find the relevant documentation

| Objective | Guide |
| --- | --- |
| Obtain sources and install dependencies | [Getting source and toolchain](getting-source-and-toolchain.md) |
| Compile, upload and verify a board | [Build and flash](build-and-flash.md) |
| Locate defaults, numerical parameters and runtime settings | [Configuration](configuration.md) |
| Understand the supported experimental models | [Modes and features](modes-and-features.md) |
| Implement or modify a host interface | [Serial protocol](serial-protocol.md) |
| Diagnose build, transport or model problems | [Firmware troubleshooting](troubleshooting.md) |
| Review changes and compatibility | [Firmware changelog](changelog.md) |

The [repository firmware README](https://github.com/OpenSourceNeuro/Spikeling/tree/d0414d929ed159027a60d3016fe23f8c4a1a94f5/Firmware) provides a source-oriented entry point. The pages in this section provide the detailed technical reference. Source links in this guide are pinned to the audited development revision. The [V3 developer reference](https://github.com/OpenSourceNeuro/Spikeling/blob/d0414d929ed159027a60d3016fe23f8c4a1a94f5/Firmware/Spikeling_V3/README.md) describes the current implementation in greater detail; the general firmware README may retain historical information.

## V3 firmware architecture

The V3 implementation is a modular, header-based Arduino/C++ sketch. The `.ino` file coordinates startup and model steps; headers group related definitions and functions. They are not independent compilation units. Preserve the sketch directory and its headers when building or distributing the firmware.

The architecture below was inspected in the V3 development source at [commit d0414d92](https://github.com/OpenSourceNeuro/Spikeling/tree/d0414d929ed159027a60d3016fe23f8c4a1a94f5/Firmware/Spikeling_V3). It is not a claim that every feature is present in an existing packaged release.

| Source file | Responsibility |
| --- | --- |
| `Spikeling_V3.ino` | Arduino entry points, startup, scheduling and ordered model-step execution |
| `User_settings.h` | User-facing compile-time defaults |
| `General_settings.h` | Shared runtime state and initial values |
| `Control_settings.h` | Typed physical/host, default/host and waveform selection state |
| `Model_settings.h` | Fixed numerical constants, ranges and default coefficients |
| `Hardware_settings.h` | GPIO assignments, converter channels, ADC/DAC objects and code ranges |
| `Hardware_functions.h` | Peripheral initialisation, PWM setup and potentiometer filter seeding |
| `Potentiometer_functions.h` | Independent physical-control filters and related control state |
| `Indicator_functions.h` | RGB indicators, buzzer and physical toggle handling |
| `Izhikevich_parameters.h` | Built-in neuronal parameter sets |
| `Core_functions.h` | Input processing, photodiode, synaptic currents and rendered outputs; orchestrates the noise sampler |
| `Noise_functions.h` | Independent, correctly scaled Gaussian current sampler |
| `CurrentClamp_functions.h` | Conventional Izhikevich integration and explicit reset-event result |
| `SpikeIO_functions.h` | GPIO rising-edge counters, atomic batch consumption and axonal TTL rendering |
| `Clamp_functions.h` | Patch control, Current-In baseline acquisition and clamp dispatch |
| `VoltageClamp_functions.h` | Passive/active circuit solver, HH kinetics, VC protocol clock and guarded USB configuration |
| `STP_functions.h` | Event-driven short-term synaptic plasticity |
| `Pharmacology_functions.h` | Intrinsic and synaptic pharmacological models and probabilistic release |
| `Stimulus_functions.h` | Physical and host-controlled stimulus generation |
| `Timing_functions.h` | Model-time and wall-clock coefficient scaling |
| `Serial_functions.h` | Host command parsing, dispatch and solicited status queries |
| `Serial_validation.h` | Shared numerical argument-domain predicates |
| `Telemetry_protocol.h` | Scientific frame layout and status encoders |
| `Telemetry_functions.h` | Quantisation and scientific frame submission |
| `Telemetry_transport.h` | Single-attempt submission and saturating acquisition counters |
| `WiFi_functions.h` | Optional Wi-Fi implementation, disabled in the main sketch |
| `build_opt.h` | Build options, including native USB identification |
| `README.md` | Source-specific V3 developer reference (documentation, not compiled) |

### Architectural boundaries

- **Hardware mapping:** keep pin assignments, converter channels and electrical interfaces independent of neuronal parameter sets.
- **Fixed configuration:** keep source-defined numerical limits and default coefficients separate from mutable experimental state.
- **Control ownership:** distinguish physical/host sources, default/host coefficient sources, and stimulus waveform selection. CC current and VC holding have independent owners; the VC command pathway is a separate state.
- **Model execution:** distinguish baseline CC, pharmacology-aware CC and the VC backend. Passive and active VC are distinct numerical solvers, not physical clamp amplifiers.
- **Transport:** keep command handling and sample encoding compatible with the host decoder. Optional diagnostics must not be mistaken for normal acquisition frames.

The archived V2.5 implementation retains its earlier architecture, including `Mode_LEDs.h` and a PI-based voltage-clamp path. The new V2 targets inherit the V3 source architecture but their hardware and transport layers are adapted and compiled. Do not infer validated V2 feature parity from compilation.

## Startup lifecycle

The audited V3 `setup()` executes the following sequence:

1. `HardwareSettings()` configures native USB, GPIO, PWM and SPI converters, seeds the independent noise sampler and initialises physical-control filters.
2. `calibrate_PhotodiodeBaseline()` acquires the optical baseline with stimulus outputs disabled.
3. `calibrate_CurrentInZero()` attempts to acquire a near-midscale external input reference while the stimulus DAC is neutral.
4. `SerialFunctions()` registers the host commands.
5. `pharmSeed()` and `pharmResetIntrinsic()` initialise the pharmacology random-number generator and intrinsic model state.
6. `renderSpikeOutputs(false)` publishes initial Vm without a spike.
7. `spike_io::beginInputs()` attaches incoming rising-edge interrupts after calibration.
8. `synchroniseModelClock()` establishes the scheduler reference after startup acquisition delays.

Wi-Fi setup is disabled in this source. Startup baseline acquisition is not a complete electrical or optical calibration; see [Calibration](../hardware/calibration.md). A failed Current-In startup acquisition can be followed by runtime zero acquisition under the conditions implemented in the clamp module.

## Model-step lifecycle

The Arduino `loop()` polls runtime Current-In calibration independently of model cadence, then executes at most one scheduled tick per call. The scheduling decision uses the clamp mode at entry; serial commands may change the backend used in that same tick.

```mermaid
flowchart TD
    A[Poll runtime Current-In calibration] --> B{Tick due?}
    B -->|No| A
    B -->|Yes| C[CC or VC scheduling policy]
    C --> D[Serial commands and indicator buttons]
    D --> E[Patch, noise and photodiode inputs]
    E --> F[Advance STP tick, consume TTL batch and update synapses]
    F --> G[Stimulus output and Current-In]
    G --> H[Stimulus indicator and sum of input currents]
    H --> I{Clamp mode and pharmacology}
    I -->|VC| J[Passive or active voltage-clamp backend]
    I -->|CC with pharmacology| K[Pharmacology-aware intrinsic model]
    I -->|Baseline CC| L[Izhikevich reset-event update]
    J --> M[Render Vm and spike outputs]
    K --> M
    L --> M
    M --> N{Accepted sample?}
    N -->|Yes| O[Attempt scientific frame submission]
    N -->|No| P[Count solver omission]
    O --> A
    P --> A
```

Control commands are processed before physical input updates; a status reply therefore describes stored state at command handling, not necessarily the sample at the end of the tick. Both incoming digital synaptic edge counts are atomically consumed at a common model-step boundary. Each captured event advances the relevant synaptic processing; multiple events in one batch share a receiving model timestamp. Analogue presynaptic voltage is acquired separately for monitoring. Stimulus output is updated before Current-In is decoded; this ordering does not establish zero electrical or sampling delay. In VC, Current-In contributes a voltage command increment in the holding-plus-input pathway rather than a second injected current.

Conventional CC emits an explicit model-reset event and pharmacology-aware CC emits a verified event. The rendered spike peak is distinct from internal post-reset Vm. Spike outputs are suppressed in VC. On a rejected VC update, membrane state remains at the last accepted value while input processing and protocol time have already advanced; the firmware omits the scientific sample rather than exporting stale solver data as a new observation. See [Pinout and connectors](../reference/pinout-and-connectors.md) and [Modes and features](modes-and-features.md).

## Model time, board speed and telemetry

| Quantity | Audited V3 default | Meaning |
| --- | --- | --- |
| Integration interval | `neuron_config::dt_ms = 0.1 ms` | Model time advanced per numerical step |
| Wall-clock scheduling interval | `timing.step_us = 2000 us` | Requested real-time interval between updates |
| Nominal scheduled update rate | 500 updates/s | Reciprocal of the default wall-clock interval |
| Nominal model-time progression | 50 ms per wall-clock second | Assumes all scheduled steps execute |

The host board-speed setting changes the wall-clock cadence, not the numerical integration interval. CC advances the scheduled reference by one period and may catch up over successive loop calls; VC re-anchors to now and counts whole discarded overdue periods, which do not advance model time. Selected filters use coefficients scaled for their relevant time domain. Do not equate the requested update rate with measured execution or received sample rate: a rejected VC solver tick is omitted, USB submission may return zero or a short count, and even a full write return does not prove receipt. Solicited binary status frames are separate from scientific samples; the former VC1/VC2 ASCII streams are historical. See [Serial protocol](serial-protocol.md) and [Firmware troubleshooting](troubleshooting.md).

Current-clamp currents retain legacy model units; voltage-clamp current channels have different semantics and use nA in the V3 protocol. Simulated membrane voltage in mV is not physical connector voltage. Consult [Specs](../reference/specs.md), [Configuration](configuration.md) and [Serial protocol](serial-protocol.md) before interpreting values or modifying timing.

## Release strategy

Keep hardware revision, firmware commit or release, GUI version, protocol capabilities and toolchain versions independently identifiable. A source change, successful compilation, hardware acceptance test and published release are separate milestones.

For a firmware change:

1. Identify the affected target and source revision; record the exact ESP32 core, library versions and board options.
2. Classify changes to numerical behaviour, hardware mapping, command semantics, telemetry or diagnostics.
3. Assess corresponding GUI changes and test the supported firmware/GUI combination. Do not assume that a new command or extended frame is supported by an earlier host.
4. Compile, upload and run the relevant hardware acceptance and regression tests. For numerical changes, also verify the experimental model and its assumptions.
5. Record the observed results, limitations and unresolved issues in the development history. Publish release claims only when the matching release and validation evidence are available.

The development branch contains work that may not be included in a stable release. Use the [firmware changelog](changelog.md) and [repository releases](https://github.com/OpenSourceNeuro/Spikeling/releases) to identify published artifacts. Do not infer firmware release dates from desktop application releases.

## Licence and scientific provenance

Firmware is distributed under [GPL-3.0-or-later](https://github.com/OpenSourceNeuro/Spikeling/blob/d0414d929ed159027a60d3016fe23f8c4a1a94f5/LICENSES/GPL-3.0-or-later.txt), subject to source notices and third-party library licences. Hardware design files are licensed separately. See [Licence](../community/license.md).

The platform builds on the [Izhikevich spiking-neuron model](https://doi.org/10.1109/TNN.2003.820440) and the [original Spikeling publication](https://doi.org/10.1371/journal.pbio.2006760). Newer numerical models and interfaces require their own scientific and technical validation; the original publication does not establish the performance of all subsequent development features.
