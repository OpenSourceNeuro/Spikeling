# Serial protocol

This reference describes the device-to-host scientific data stream and the host-to-device command interface. It is intended for firmware developers, desktop GUI maintainers and developers of independent acquisition clients. The desktop emulator is a software model, not a physical USB serial device; its application-level data interfaces must not be confused with the hardware wire format.

The initial D4F.1 audit used commit `b8657ae6f069321f6cc683c34aa8d6272b151798`. D4F.2 updates the command and frame inventory to published `dev_max` commit `d0414d929ed159027a60d3016fe23f8c4a1a94f5`. Historical observations are explicitly labelled; D4F.3 specifies the current status interfaces and transport counters; D4F.4 completes the reference with the current GUI decoder, connection lifecycle and regression checklist.

!!! note "Historical V2.5 protocol"
    Throughout this reference, V2.5 command, timing and frame descriptions refer to the [archived original implementation](https://github.com/OpenSourceNeuro/Spikeling/tree/f98a4a098eeba516d5341a1c98c3f46869088215/Documentation/Archives/Spikeling%20v2.5/Firmware/Spikeling_V2.5), not the new V3-derived V2.5 or V2.0–V2.4 targets. Both modernised targets use the modern wire layouts and UART0 at 500000 baud, 8N1. The original V2 H7 functional tests and genuine V2.5 M2.5 acquisition tests independently exercise host compatibility; see [Firmware overview](index.md). The nominal model timestep is 0.1 ms and the supported GUI wall-period requests are 2000, 1000 and 500 us. Maximum-speed operation is best-effort; neither acceptance record proves loss-free transmission or equivalence to V3 native USB. The audited V3 protocol remains unchanged.

## Transport and clocks

| Property | Archived V2.5 | V3.2 |
| --- | --- | --- |
| USB interface | USB-to-UART bridge (CP210x) | ESP32-S3 native Hardware CDC and JTAG |
| Serial API baud argument | 500000 | 500000 (nominal API argument; native USB is not a 500 kbaud UART) |
| Scientific sample | 18-byte binary frame | 18-byte binary frame; optional 20-byte VC extension |
| Scientific diagnostic output | Legacy implementation | Solicited binary status and acquisition counters; old VC1/VC2 streams retired |
| Normal sample clock field | None | None |

Use the V3 board and core configuration in [Getting source and toolchain](getting-source-and-toolchain.md). The guarded native USB implementation is tied to Arduino-ESP32 core 3.3.12 in the audited source. A serial port opening is not a scientific-data handshake: it establishes access to a byte stream, not the board generation, experimental mode or frame variant.

Host commands are ASCII tokens handled by the bundled SerialCommand library. The GUI sends newline-terminated commands. Commands and samples travel in opposite directions on the serial connection. Normal acquisition does not depend on host polling for each sample; the current V3 device attempts one scientific transmission per accepted model sample; rejected VC solver ticks are counted and omitted. The complete command grammar and connection lifecycle are covered in subsequent sections.

### Model time, wall time and transport throughput

V3 uses a fixed numerical integration interval of 0.1 model ms; `DT` configures the wall-clock scheduling period in microseconds, not the integration timestep. The accepted firmware command interval is 200–1,000,000 µs, while the normal GUI board-speed range is more conservative. See [Configuration](configuration.md) and [Modes and features](modes-and-features.md).

| Configured wall interval | Nominal samples/s | Model/wall time ratio | 18-byte stream (B/s) | 20-byte stream (B/s) |
| ---: | ---: | ---: | ---: | ---: |
| 2000 µs (startup) | 500 | 0.05 | 9000 | 10000 |
| 1000 µs | 1000 | 0.10 | 18000 | 20000 |
| 500 µs | 2000 | 0.20 | 36000 | 40000 |
| 200 µs (command limit) | 5000 | 0.50 | 90000 | 100000 |

These are ideal payload rates, not measured USB throughput. They exclude transport overhead, command processing and diagnostic messages. They do not establish sustainable acquisition at 200 µs. CC advances the scheduled anchor by one period and may execute overdue updates; VC re-anchors to the current wall time rather than replaying missed periods. A sample is attempted per accepted update, not per nominal elapsed interval; rejected VC solver updates are omitted in the current snapshot.

The normal binary formats have **no timestamp, sample sequence number, checksum, explicit payload length, or mode/version byte**. An acquisition client cannot recover an exact lost-sample count from this stream. A time axis reconstructed by sample count is a nominal model-time axis and may compress missing samples. Host receipt timestamps measure delivery, not exact acquisition times. Do not equate transport throughput or USB arrival cadence with numerical timestep or physical experimental timing.

## Packet format

### Standard scientific frame (`AA 55`)

The standard frame consists of a two-byte sync word and eight signed, little-endian 16-bit integers. Total frame size is 18 bytes; payload size is 16 bytes. The field order is shared by the audited V2.5 and V3 firmware. V3 asserts both the total payload size and the offset of every field at compilation.

| Frame byte offset (zero-based) | Field | Type | Decode |
| --- | --- | --- | --- |
| 0–1 | Sync word | Two bytes | `AA 55` |
| 2–3 | `v_q` | int16 LE | `q / 100` |
| 4–5 | `stim_state` | int16 LE | Unscaled |
| 6–7 | `Itot_q` | int16 LE | `q / 100` |
| 8–9 | `syn1_vm_q` | int16 LE | `q / 100` |
| 10–11 | `Isyn1_q` | int16 LE | `q / 100` |
| 12–13 | `syn2_vm_q` | int16 LE | `q / 100` |
| 14–15 | `Isyn2_q` | int16 LE | `q / 100` |
| 16–17 | `trigger_q` | int16 LE | Unscaled |

`Vm` represents `neuron.v_out`, not necessarily the internal membrane integration variable. The historical V3 CC implementation substituted +30 mV according to its output criterion; the exact current event semantics must be reconciled with the updated spike I/O implementation. See the [model reference](modes-and-features.md). The voltage fields are simulated or mapped mV, not direct measurements of the TRS connector voltage.

### Extended voltage-clamp frame (`AA 56`)

The extended frame is 20 bytes: the sync word changes to `AA 56`, the existing 16-byte payload is unchanged, and a ninth signed little-endian int16 at offsets 18–19 contains the applied command voltage in hundredths of a model mV. Do not interpret that ninth field as a timestamp or insert it into the eight-channel array.

The firmware selects this format only if `stream_voltage_command` is true **and** the current mode is VC. `VCSTRM` enables the extension; it takes no arguments. CC continues to emit `AA 55` even after negotiation. In the current V3 handler, `CON` clears only the extension negotiation, not model/control state. The current GUI supervisor sends `VCSTRM` after state restoration, which sends `CON`. Older firmware may ignore the extension request. A receiver must support both sample lengths and must not infer the mode solely from receipt of `AA 55`.

The earlier snapshot included optional ASCII VC diagnostic streaming. That branch is absent from the current scientific transmitter.

### Units and scientific semantics

| Field | V3 current clamp | V3 voltage clamp |
| --- | --- | --- |
| Vm | mV (exported model voltage) | mV (simulated interval-end membrane voltage) |
| Stimulus | Signed nominal strength (%) | Same |
| Itot | Sum of injected currents, legacy model units | Interval-averaged clamp current, nA |
| Synapse 1/2 Vm | Mapped presynaptic mV | Same |
| Synapse 1/2 current | Legacy model units | nA-scaled effective current contributions |
| Trigger | Normally 0 or 1 | Same |
| Vcmd | Not present | Applied command in mV, when negotiated |

The VC synapse channels multiply the selected legacy or pharmacological current by 0.01 nA per legacy unit. In conductance mode these are the effective current contributions from the synaptic update, not a guarantee of equality to the interval-averaged receptor current in the VC solver. VC `Itot` is not the sum of those two exported channels. V2.5 uses a legacy PI clamp; its reported clamp amplifier output does not acquire the V3 equivalent-circuit nA interpretation merely because the wire format is identical.

Stimulus state is not a direct measurement of DAC voltage, light intensity or optical PWM duty; the earlier snapshot permitted positive built-in optical output below its analogue threshold. The current stimulus implementation requires separate reconciliation. Trigger is a model marker rather than a measured physical onset or a packet sequence number. See [Calibration](../hardware/calibration.md) for the distinction between converter codes and physical signals.

### Quantisation and clipping

Voltage and current fields are multiplied by 100 and rounded to the nearest integer, with ties away from zero in `q_round`. Before casting, the scaled value is saturated to the signed 16-bit interval. NaN is mapped to zero; infinities saturate by sign. The decoded representable range is −327.68 to +327.67 with 0.01 resolution. This is wire representation precision, not physical measurement accuracy or a claim that the model never exceeds the range.

Stimulus and trigger use direct integer conversion, not the saturating quantiser. Normal GUI commands are intended to remain in their documented domains. The current V3 stimulus handlers enforce −100…100; earlier handlers did not consistently enforce this domain. A quantised endpoint or zero does not itself distinguish true values from clipping or invalid numerical state. Normal samples carry no separate validity mask.

### Current and historical frame identifiers

| Output | Prefix | Size | Current snapshot |
| --- | --- | --- | --- |
| Standard sample | `AA 55` | 18 bytes | Supported |
| Extended VC sample | `AA 56` | 20 bytes | Supported |
| Indicator status | `AA 57` | 6 bytes | Supported |
| Ownership status | `AA 58` | 8 bytes | Supported |
| Receptor status | `AA 59` | 11 bytes | Supported (`PHS ?` / `PHS2 ?`) |
| Peripheral numerical status | `AA 5A` | 41 bytes | Supported |
| Model numerical status | `AA 5B` | 55 bytes | Supported |
| Acquisition status | `AA 5C` | 93 bytes | Supported |
| Old receptor status | `AA 56` | 11 bytes | Historical only |
| VC1 / VC2 | ASCII | Variable | Historical only |

!!! warning "Historical AA 56 collision"
    At commit `b8657ae6`, the old 11-byte PHS response shared the extended VC sync word. The old desktop parser consumed every AA 56 as a 20-byte scientific frame. The current firmware assigns AA 59 to both PHS aliases, resolving the identifier conflict at source level. Do not mix legacy responders and current decoders without explicit compatibility testing. The current GUI demultiplexer recognises the dedicated AA 59 response; see [Desktop decoder and connection lifecycle](#desktop-decoder-and-connection-lifecycle).

### USB backpressure and partial delivery

The guarded V3 HWCDC path attempts to allocate a 4096-byte TX buffer before `Serial.begin()` and sets a zero TX timeout. Normal samples are sent with one `Serial.write(frame, frame_size)` attempt, without waiting for reported queue capacity. This is intentional for the audited core: the write path can re-arm USB transmission after the host stops draining data. A short write latches a transport fault; the firmware does not retry the remainder of a scientific sample. Partial delivery is possible and a write result is not proof of receipt by the GUI.

In the current snapshot `Telemetry_transport.h` counts full, zero and short write returns, separately for samples and status responses. Optional status submission can skip a response on insufficient reported capacity. No partial-frame retry is attempted. Solver omissions and skipped VC wall periods are counted separately from transport failures. These counters do not prove host delivery or identify exactly which sample was lost. Non-guarded serial paths and V2.5 must not be assumed to have V3 native USB transport behaviour.

See [Firmware troubleshooting](troubleshooting.md) for diagnostics as that guide is developed.

## Command set

The following command reference describes V3 at commit `d0414d929ed159027a60d3016fe23f8c4a1a94f5`. The 54 registered command names are covered below. V2.5 has a different command implementation; common spellings alone do not guarantee common units, ranges or side effects.

### Command syntax and validation

Send case-sensitive printable ASCII command names and space-separated arguments, terminated by LF (`\n`). Do not send the literal backslash and `n`. The bundled SerialCommand library defaults to a 32-character line buffer (excluding LF), an eight-character command-name limit, and a single-space tokenizer delimiter. CR is ignored as a non-printable character; do not rely on tabs as separators. Repeated spaces are accepted by the tokenizer. Use compact numeric representations, especially for `NE`, `VCP` and custom STP commands.

!!! warning "Line truncation"
    The bundled library silently discards printable characters after the first 32 while continuing to wait for LF. Handler-level arity and numeric validation therefore cannot guarantee rejection of an overlong command if its truncated prefix is valid. Host clients must enforce the line limit before sending; do not split one command over multiple terminated lines. This is a separate parser-hardening item.

Integer arguments require complete base-10 integer tokens within the receiving integer type. Floating-point arguments are parsed with `strtof` (VC step durations use `strtod`); malformed, overflowing and nonfinite values are rejected. The supported exploration limits in `Serial_validation.h` are not biological validity limits or numerical-stability guarantees. Commands generally validate all arguments before applying changes; malformed/unknown commands are silent, and some VC commands set `command_ok` false. There is no general textual ACK, transaction across multiple commands, or immediate readback of every accepted command. Status queries described below are explicit responses, not acknowledgements. A successful host write does not prove command execution.

Commands are processed synchronously before physical acquisition and the model solver in a scheduled update. Several complete lines can be consumed in one update. Restoring Physical or Default ownership does not immediately sample a knob or replace its effective value within the command handler. The subsequent model update resolves it. Use a single serial owner and avoid treating command bursts as precise model-time scheduling.

### Connection, timing and neuronal parameters

| Command | Accepted arguments | Effect |
| --- | --- | --- |
| `CON` | None | Clear extended VC stream negotiation; no model reset or general state restore. |
| `VCSTRM` | None | Enable the appended applied Vcmd field in VC; CC still uses the standard frame. |
| `DT period_us` | Integer 200–1000000 | Set nominal wall-clock interval, µs; fixed model timestep unchanged. |
| `NEU index` | Integer 0–19 | Select built-in preset and reset numerical neuronal state. |
| `NE a b c d` | Four finite floats: a 0–1, b −2 to 2, c −100 to 29 mV, d −100 to 100 | Select custom model ID −1; retain the existing reference voltage. |

Both neuron commands reset Vm to the reference voltage, recovery to b × Vm, output voltage and total current, and intrinsic pharmacology state. In VC the solver is reset at the reference voltage before committing the neuronal parameters, and the command source returns to HoldingPlusInput. This is not a reset of every peripheral, STP state or control owner. See [Configuration](configuration.md) and [Modes and features](modes-and-features.md).

### Stimulus, photodiode and noise commands

| Command | Accepted argument / conversion | Effect |
| --- | --- | --- |
| `FR1 f` | Integer −100…100 | Host period modifier, not frequency in Hz. |
| `FR0` | None | Physical frequency control. |
| `ST1 s` | Integer −100…100 | Host built-in strength; sets both analogue and digital commands. |
| `ST0` | None | Physical strength control. |
| `SC1 s` | Integer −100…100 | Select custom stimulus and set its signed command. |
| `SC0` | None | Return to built-in stimulus mode. |
| `TR` | None | Request a marker on the next custom update; ignored in built-in mode. Multiple pending requests may coalesce. |
| `PG1 g` | Float −100…100; effective gain = 0.1 × g | Host photodiode gain. |
| `PG0` | None | Physical photodiode gain. |
| `PD1 k` | Float 0…1 | Host adaptation coefficient, direct value. |
| `PD0` | None | Default adaptation coefficient. |
| `PR1 k` | Float 0…1 | Host recovery increment, direct value. |
| `PR0` | None | Default recovery increment. |
| `NOA level` | Float 0…100 | Host Gaussian amplitude as percentage of physical maximum. |
| `NO0` | None | Physical noise control. |

Repeated `SC1` commands while already in custom mode preserve filter history. Mode changes use `setStimulusMode`; do not assume the previous implementation's retained mode-transition state. `TR` is a requested marker, not a physical onset measurement. The current noise implementation uses `Noise_functions.h`, which applies the requested standard deviation through a guarded Box–Muller sampler. `NO1` (legacy held-current override) is no longer registered in V3; it remains a V2.5 command. `NOA` is not a direct current or variance argument.

### Synaptic controls and STP

| Command | Accepted argument / conversion | Effect |
| --- | --- | --- |
| `SG11 g` | Float −100…100; effective gain = 0.25 × g | Host synapse 1 gain. |
| `SG10` | None | Physical synapse 1 gain. |
| `SG21 g` | Same as SG11 | Host synapse 2 gain. |
| `SG20` | None | Physical synapse 2 gain. |
| `SD11 r` | Float 0…1000; retention = r / 1000 | Host synapse 1 per-tick retention. |
| `SD10` | None | Default synapse 1 retention. |
| `SD21 r` | Same as SD11 | Host synapse 2 per-tick retention. |
| `SD20` | None | Default synapse 2 retention. |
| `STP1 mode [U tauFac tauRec]` | Mode 0…3; optional complete custom tuple | Set/reset synapse 1 STP configuration. |
| `STP2 mode [U tauFac tauRec]` | Same as STP1 | Set/reset synapse 2 STP configuration. |

Mode 0 (Off) takes no custom tuple. Modes 1 (Facilitation), 2 (Depression) and 3 (Combined) accept either a mode alone or exactly three custom parameters. U must be 0.001…1; an enabled time constant must be 1…60000 model ms, while a disabled process requires exactly zero. For mode 1 only facilitation is enabled; mode 2 only recovery; mode 3 both. Applying a valid mode resets only the addressed STP transient state, retaining the existing current tail. Retention commands are not time-constant commands. For example `SD11 995` selects 0.995 per step (about 19.95 model ms at 0.1 ms dt), not 995 ms.

### Current clamp and voltage clamp

| Command | Accepted arguments | Effect |
| --- | --- | --- |
| `VCM mode` | 0 or 1 | Select CC or VC; transition can fail. |
| `PC1 value` | CC: float −100…100 legacy units; VC: −110…80 mV | Host current or holding voltage in active mode; VC selects HoldingPlusInput. |
| `PC0` | None | Return the active mode's owner to Physical; VC selects HoldingPlusInput. |
| `VCMD v` | −110…80 mV; VC only | Direct absolute voltage command, bypassing Current-In step. |
| `VSTEP v delay duration` | Target −110…80 mV; delay 0…60000 ms, duration >0…60000 ms; both aligned to model ticks; VC only | Schedule target relative to VC tick, with captured holding voltage before/after. |
| `VCA mode` | 0 or 1 | Passive or active equivalent-circuit backend. |
| `VCI mode` | 0 or 1 | Finite-access or ideal clamp. |
| `VCP Cm Rm Ra EL` | Cm 1…1000 pF; Rm 10…10000 MΩ; Ra 0.1…100 MΩ; EL −110…80 mV | Validate and configure equivalent-circuit parameters. |
| `VCL Imin Imax` | −100 ≤ Imin < 0; 0 < Imax ≤ 100 nA | Current-compliance limits (finite-access mode). |
| `VIL Imin Imax` | Same as VCL | Legacy alias of VCL, not V2.5 PI semantics. |
| `VSP span` | 0 < span ≤ 190 mV | Physical VC command span around reference voltage. |
| `VRS` | None | Reset VC solver at current internal Vm; on success clear reported clamp current and select HoldingPlusInput. |
| `VPID` | No supported argument list in V3 | Explicitly rejected compatibility command; sets command_ok false. |

CC and VC holding ownership are now separate (`patch.cc_source` and `patch.vc_hold_source`). `PC1` in VC does not bypass Current-In; `VCMD` and `VSTEP` do. A completed step returns to its captured holding value but remains in the Step command path until another accepted source selection. `VSTEP` uses integer model ticks, with 0.0001 ms alignment tolerance and overflow guards. A rejected numerical solver tick still advances protocol time. Ideal clamp bypasses compliance limits. V2.5's PI-based commands must be interpreted using its own firmware source.

### Pharmacology command family

`PH` requires a single-letter operation. Synapse IDs are 1 and 2, while drug indices are zero-based. All commands in this family are silent.

| Command | Arguments | Effect |
| --- | --- | --- |
| `PH E enabled` | Integer 0 or 1 | Master switch; enabling initialises intrinsic states and adopts legacy currents in current mode. |
| `PH D drug C` | Drug 0…7; finite concentration 0…1000000 in drug-specific units | Set concentration and cached Hill blockade. |
| `PH M mode` | Integer 0 current, 1 conductance | Change representation; clears pharmacological synaptic states on transition; current mode disables NMDA. |
| `PH R syn receptor` | Integer 0 legacy, 1 AMPA, 2 GABA-A, 3 automatic | Set receptor selection; actual manual identity changes clear the addressed receptor tails. |
| `PH N enabled` | Integer 0 or 1; enabling requires conductance mode | Enable/disable NMDA contribution. |
| `PH G E` | −110…30 mV | GABA reversal potential. |
| `PH C enabled` | Integer 0 or 1 | Enable/disable presynaptic CaV2.2 pathway. |
| `PH F syn f` | Float 0…1 | CaV2.2-linked fraction for addressed synapse. |
| `PH L syn mode` | Integer 0 deterministic, 1 probabilistic | Select release mode. |
| `PH S syn N` | Integer 1…128 | Number of release sites. |
| `PH P syn p0` | Float 0 < p0 ≤ 1 | Baseline per-site release probability. |
| `PH Z seed` | Unsigned integer 0…4294967295 | Restart both independent release RNG streams; not the noise RNG. |
| `PH X` | None | Reset intrinsic and pharmacological synaptic state, clear legacy current tails and reseed release RNGs; retain configuration and STP state. |

Drug indices and units: 0 TTX (nM); 1 TEA (mM); 2 apamin (nM); 3 4-AP (mM); 4 NBQX (µM); 5 gabazine (µM); 6 APV (µM); 7 GVIA (nM). These are model parameters, not experimental dosing guidance. The scientific implementation is described in [Modes and features](modes-and-features.md).

### Indicators and status requests

| Command | Argument | Effect / response |
| --- | --- | --- |
| `LED1`, `LED0` | None | Enable/disable visual indicators. |
| `BZ1`, `BZ0` | None | Enable/disable audible indication. |
| `BST request` | Integer 0…255 | 6-byte indicator status, AA 57. |
| `BOW request` | Integer 0…255 | 8-byte control ownership/context, AA 58. |
| `PHS ?`, `PHS2 ?` | Literal `?` | 11-byte receptor status, AA 59; no request ID. |
| `BNV request group` | Request 0…255; group integer 0 or 1 | Group 0 peripheral snapshot AA 5A (41 B); group 1 model snapshot AA 5B (55 B). |
| `BDG request` | Integer 0…255 | 93-byte acquisition counter snapshot, AA 5C. |

Status responses are solicited, may be skipped or partially transmitted, and do not indicate that a preceding command was accepted. Request IDs are host correlation tokens, not device sample sequences. See [State reporting and diagnostics](#state-reporting-and-diagnostics) and [Desktop decoder and connection lifecycle](#desktop-decoder-and-connection-lifecycle).

### Retired commands and archived V2.5 compatibility

The older V3 snapshot registered `NO1`, `VCINFO`, `VCT`, `VCPR` and `PHQ`. None is registered in the current V3 command dispatcher. The current standard/extended binary sample transmitter has no VC1/VC2 ASCII streaming branch. Do not send the retired commands expecting output. `PHS` remains an alias for the new AA 59 response, not the old AA 56 framing. Do not infer the old format from the spelling alone.

V2.5 registers 38 command names: `DT NEU NE FR1 FR0 ST1 ST0 SC1 SC0 TR PG1 PG0 PD1 PD0 PR1 PR0 PC1 PC0 VCM VPID VIL VSP VRS NO1 NO0 SG11 SG10 SD11 SD10 SG21 SG20 SD21 SD20 BZ1 BZ0 LED1 LED0 CON`. It does not register V3's `NOA`, `STP1/2`, active VC configuration, pharmacology/status requests or `VCSTRM`. Its parameter validation and legacy PI clamp semantics must not be inferred from the V3 table. See the pinned V2.5 dispatcher below.

### Command examples and acceptance checks

Each line below is one independently terminated command; send only commands supported by the selected firmware. These are illustrative configurations, not a script that should be transmitted blindly to an active experiment.

```text
DT 2000
NEU 0
PC1 10
PC0
SG11 40
SD11 995
STP1 3 0.25 500 600
NOA 25
PH D 0 100
PH E 1
VCM 1
PC1 -70
VSTEP -50 100 200
VCSTRM
BST 7
BOW 8
BNV 9 0
BDG 10
```

| ID | Proposed regression | Expected result |
| --- | --- | --- |
| F2-01 | Compare table with registered dispatcher | All 54 names and 13 PH operations covered. |
| F2-02 | Missing/extra arguments, NaN/Inf and invalid indices | No parameter or ownership mutation; VC rejection where specified. |
| F2-03 | Wire-unit boundaries | Stimulus/gain, CC current, coefficient, retention and custom model limits enforced. |
| F2-04 | Ownership return | Only intended source changes; subsequent input update restores physical/default value. |
| F2-05 | Separate CC and VC owners | Mode transitions do not conflate ownership. |
| F2-06 | Step duration alignment and source | Invalid durations rejected; valid target and captured holding applied in model time. |
| F2-07 | Reset scopes | Preset, VRS, STP and PH X reset only their documented state. |
| F2-08 | Trigger coalescing | Built-in TR ignored; custom marker is a pending flag, not a queue. |
| F2-09 | Overlong serial command | Demonstrate truncation behaviour in parser test; host blocks overlong lines. |
| F2-10 | Status query correlation | Correct request/group and CRC; no implied command ACK. |
| F2-11 | Retired commands | No current V3 response expected from NO1, VCINFO, VCT, VCPR, PHQ. |
| F2-12 | V2.5 dispatch | Verify independently with the 38-name legacy vocabulary. |

These are proposed checks, not new hardware acceptance results.

## State reporting and diagnostics

The current V3 protocol separates scientific samples from solicited status reports. The board remains authoritative for runtime ownership and stored values: a host command expresses intent, not confirmation that the requested change was accepted. The status commands report a snapshot when their handler executes, before the remainder of that model update; a physical input may not yet have been sampled after an ownership change. None of these queries resets the model or changes a control owner. Optional replies can be omitted under transport backpressure.

### Status frame envelope and request correlation

| Query (LF terminated) | Header | Total bytes | Integrity | Correlation |
| --- | --- | ---: | --- | --- |
| `BST id` | `AA 57` | 6 | CRC-8/ATM | Echoed ID |
| `BOW id` | `AA 58` | 8 | CRC-8/ATM | Echoed ID |
| `PHS2 ?` or `PHS ?` | `AA 59` | 11 | XOR | No ID |
| `BNV id 0` | `AA 5A` | 41 | CRC-8/ATM | Echoed ID and group header |
| `BNV id 1` | `AA 5B` | 55 | CRC-8/ATM | Echoed ID and group header |
| `BDG id` | `AA 5C` | 93 | CRC-8/ATM | Echoed ID |

All current status frames use version byte 1 at offset 2. Except PHS, byte 3 is the unsigned request ID (0–255). Multibyte fields are little-endian. The last byte is an integrity check over offsets 2 through length−2 inclusive, excluding the two sync bytes. CRC-8/ATM uses polynomial `0x07`, initial value 0, no reflection and no final XOR. PHS instead XORs its eight covered bytes. Neither check provides authentication or proves scientific sample continuity.

Prefer `PHS2 ?` on the current paired host/firmware. Do not query `PHS ?` on the historical firmware with an incompatible decoder: its reply used `AA 56`, now reserved for extended VC samples. The newer V3 accepts both spellings and returns the same `AA 59` reply. A missing status response means unavailable or unconfirmed, not that every flag is false. Use bounded outstanding requests; correlate each reply by connection, type, ID and numerical group where applicable. IDs wrap after 255 and are not unique across sessions. PHS has no correlation ID; avoid overlapping queries and do not treat it as an acknowledgement.

### Indicator status — BST / AA 57

| Byte offset | Meaning |
| --- | --- |
| 0–1 | `AA 57` |
| 2 | Version 1 |
| 3 | Request ID |
| 4 | Enable flags: bit 0 LED, bit 1 buzzer; bits 2–7 reserved zero |
| 5 | CRC-8 over bytes 2–4 |

These are enable states, not instantaneous GPIO levels or optical measurements. A physical button and the corresponding serial command use shared runtime indicator state. The host can reconcile its display to the reported state without sending the same command back to the board. An unknown state is distinct from disabled.

### Ownership status — BOW / AA 58

| Byte offset | Meaning |
| --- | --- |
| 0–1 | `AA 58` |
| 2 | Version 1 |
| 3 | Request ID |
| 4–5 | Unsigned 16-bit host ownership mask |
| 6 | Context mask |
| 7 | CRC-8 over bytes 2–6 |

For every defined owner bit, 1 means Host; 0 means Physical for a control or Default for a coefficient. These are source selections, not enabled/disabled states.

| Bit | Field | Meaning when clear |
| ---: | --- | --- |
| 0 | Noise amplitude | Physical |
| 1 | Photodiode gain | Physical |
| 2 | Photodiode decay | Default |
| 3 | Photodiode recovery | Default |
| 4 | Synapse 1 gain | Physical |
| 5 | Synapse 1 decay | Default |
| 6 | Synapse 2 gain | Physical |
| 7 | Synapse 2 decay | Default |
| 8 | Stimulus strength | Physical |
| 9 | Stimulus frequency modifier | Physical |
| 10 | CC patch command | Physical |
| 11 | VC holding command | Physical |
| 12–15 | Reserved | Zero |

The context byte describes the selected experimental pathways independently of owners:

| Bit(s) | Meaning |
| --- | --- |
| 0 | 1 = VC, 0 = CC |
| 1 | 1 = custom stimulus, 0 = built-in |
| 2 | 1 = active VC backend, 0 = passive |
| 3–4 | `(context >> 3) & 3`: 0 = HoldingPlusInput, 1 = Direct, 2 = Step; 3 invalid |
| 5–7 | Reserved zero |

CC and VC holding owners are stored separately, but entering VC copies the CC owner and initialises holding from bounded current Vm. Returning to CC preserves its retained current and owner. VC backend and pathway selections may be retained while CC is active, and built-in owners may be retained while custom stimulus is active. Do not infer the effective active source solely from one owner bit. A reported Step selection is not proof that the target phase of the step protocol is currently active. BOW does not include ideal/access mode, STP configuration, or all drug settings.

### Pharmacology receptor status — PHS2 / AA 59

| Byte offset | Meaning |
| --- | --- |
| 0–1 | `AA 59` |
| 2 | Version 1 |
| 3 | Synapse 1 resolved receptor |
| 4 | Synapse 2 resolved receptor |
| 5 | Flags |
| 6–7 | Synapse 1 signed effective gain ×100 (int16 LE) |
| 8–9 | Synapse 2 signed effective gain ×100 (int16 LE) |
| 10 | XOR of bytes 2–9 |

Receptor IDs are 0 Legacy, 1 AMPA and 2 GABA-A. Automatic selection follows signed effective gain, retaining the preceding identity at zero gain. A manual selection is not necessarily consistent with the gain polarity. Receptor status is not a measurement of release success or receptor occupancy.

| Flag bit | Meaning when set |
| ---: | --- |
| 0 | Pharmacology enabled |
| 1 | Conductance mode selected |
| 2 | NMDA selected |
| 3 | Presynaptic CaV2.2 pathway selected |
| 4 | Synapse 1 automatic receptor |
| 5 | Synapse 2 automatic receptor |
| 6 | Synapse 1 physical gain owner |
| 7 | Synapse 2 physical gain owner |

Unlike BOW, the last two PHS bits are **physical-positive**, not host-positive. Gain values are rounded and saturated to centi-model-units; they are not voltage, receptor conductance or the STP-adjusted event gain. There is no request ID and no full drug concentration or release-state snapshot in this frame. The old PHQ quantal audit is not registered at this revision.

### Numerical snapshots — BNV / AA 5A and AA 5B

Both frames start with header, version and request ID. Float fields are finite IEEE-754 binary32 values, explicitly encoded little-endian, not the centi-unit integers used by scientific samples. These snapshots are stored parameter values, not simultaneous ADC measurements or a full state checkpoint. If a float is nonfinite, the firmware suppresses the whole reply. Group 1 also requires nonzero `step_us` and a valid model ID. Groups are independent; separate queries do not form an atomic cross-group snapshot. A source change may precede the next refresh of a physical/default parameter. Pair these values with the relevant ownership and context information.

Group 0 (`AA 5A`, 41 bytes; Python payload format `<9f` at offset 4):

| Offset | Field | Units / interpretation |
| ---: | --- | --- |
| 4 | `noise_sigma` | Requested standard deviation, model current units |
| 8 | `noise_gui_amp` | Stored host amplitude, % |
| 12 | `photo_gain` | Signed effective model gain |
| 16 | `photo_decay` | Adaptation coefficient |
| 20 | `photo_recovery` | Recovery increment |
| 24 | `syn1_gain` | Signed baseline event gain, model units |
| 28 | `syn1_decay` | Per-model-tick retention |
| 32 | `syn2_gain` | Signed baseline event gain, model units |
| 36 | `syn2_decay` | Per-model-tick retention |
| 40 | CRC-8 | Bytes 2–39 |

Group 1 (`AA 5B`, 55 bytes; Python payload format `<11fIh` at offset 4):

| Offset | Field | Units / interpretation |
| ---: | --- | --- |
| 4 | `stim_strength_analog` | Stored signed built-in % |
| 8 | `stim_strength_digital` | Stored signed built-in %; optical output positive-only |
| 12 | `stim_period_modifier` | Signed period modifier, not Hz |
| 16 | `cc_patch_current` | Legacy model units |
| 20 | `vc_hold_mV` | Holding voltage, mV |
| 24 | `vc_span_mV` | Physical VC command span, mV |
| 28 | `a` | Model coefficient |
| 32 | `b` | Model coefficient |
| 36 | `c` | Reset voltage, mV |
| 40 | `d` | Recovery increment |
| 44 | `v_rest` | Reference voltage, mV |
| 48 | `step_us` | uint32, nominal wall interval in µs |
| 52 | `model_id` | int16, −1 custom or 0–19 built-in |
| 54 | CRC-8 | Bytes 2–53 |

In custom stimulus mode the reported strengths still describe the stored built-in controls, not the custom waveform output. The holding voltage is not necessarily the applied Vcmd during a step. BNV does not export the instantaneous Gaussian sample, photodiode adaptation state, STP state, VC circuit parameters, or receptor gate state. Use scientific samples for observations and status for configuration reconciliation.

### Acquisition diagnostics — BDG / AA 5C

The 93-byte response contains 11 unsigned 64-bit little-endian counters at offset 4 (`<11Q`), followed by CRC-8 at offset 92 (covering bytes 2–91). The header, version and request ID occupy offsets 0–3. Counters are cumulative since boot and saturate instead of wrapping. The last two counters originate as uint32 values and are zero-extended on the wire. The snapshot precedes submission of its own response.

| Offset | Counter | Interpretation |
| ---: | --- | --- |
| 4 | `sample_full_return` | Scientific write returned full requested byte count |
| 12 | `sample_zero_return` | Scientific write returned zero |
| 20 | `sample_short_return` | Scientific write returned nonzero incomplete count |
| 28 | `status_full_return` | Status write returned full requested byte count |
| 36 | `status_zero_return` | Status write returned zero |
| 44 | `status_short_return` | Status write returned nonzero incomplete count |
| 52 | `status_capacity_skipped` | Optional reply not attempted because reported capacity was insufficient |
| 60 | `solver_omitted` | Executed model tick with rejected VC solver sample |
| 68 | `vc_periods_skipped` | Overdue whole wall periods discarded by VC scheduler |
| 76 | `syn1_counter_overflow` | Synapse 1 incoming edge counter overflow |
| 84 | `syn2_counter_overflow` | Synapse 2 incoming edge counter overflow |

A full write return is **not host delivery confirmation**. Queued bytes may still be lost; a short write can leave a partial frame. Scientific writes are attempted without a capacity gate to preserve native USB recovery; optional status writes normally check reported free capacity first (PHS uses a build-dependent guard). Capacity is advisory, not a reservation. No partial-frame retry or driver flush occurs. Invalid queries or suppressed invalid numerical snapshots are not automatically counted as capacity skips.

For two known same-boot snapshots, before counter saturation, subtract corresponding counters to estimate changes over the observed interval. For example, sample full/zero/short deltas of 980/15/5 mean 1000 attempted submissions, including 20 non-full returns; they do not prove that the host received 980 frames. Solver omissions are separate from writes. Skipped VC wall periods are not executed model ticks. Synaptic overflow counts only edges that reached the ISR but could not be added to the pending counter, not all physically missed pulses. Do not sum these heterogeneous counts as a universal lost-sample count.

`CON` does not reset counters. A counter decrease or saturation invalidates ordinary delta calculation; even monotonic values cannot prove the board has not rebooted. There is no boot ID, sample sequence or timestamp. The GUI's diagnostic codec enforces uint32 range for the last two counters and rejects deltas on decreases or saturation; the caller must establish the same boot/session assumption separately.

### Reconciliation and safe status polling

The published serial manager recognizes all eight distinct headers, checks status frame lengths, versions, reserved fields where defined and integrity bytes, and dispatches status signals independently of scientific data. On invalid status candidates it advances one byte and searches again; the scientific stream itself still has no checksum. The host should invalidate pending observations after configuration writes or connection changes, avoid overlapping ambiguous requests, and update the displayed controls without generating command feedback. An unavailable status is not proof of a failed setting. The next phase covers the actual GUI connection and reconciliation lifecycle.

For a manual protocol test, use a single serial client and a bounded query rate; do not inject commands from a second application while the GUI owns the port. Correlate replies to their request type and ID, not to the immediately preceding bytes. Querying also consumes transport capacity; it should not be used as a high-rate substitute for scientific samples.

### Status test vectors and integrity reference

The following synthetic indicator reply represents request 7, LED enabled and buzzer disabled:

```text
AA 57 01 07 01 07
```

A reference CRC calculation for an already-classified status frame (not a streaming parser):

```python
def crc8(data):
    crc = 0
    for byte in data:
        crc ^= byte
        for _ in range(8):
            crc = ((crc << 1) ^ (0x07 if crc & 0x80 else 0)) & 0xff
    return crc

assert crc8(b"123456789") == 0xf4
frame = bytes.fromhex("AA 57 01 07 01 07")
assert crc8(frame[2:-1]) == frame[-1]
```

| ID | Proposed regression | Expected evidence |
| --- | --- | --- |
| F3-01 | BST all four enable combinations | Correct request echo, flags and CRC |
| F3-02 | BOW all owner bits individually | Correct polarity, default versus physical distinction |
| F3-03 | CC/VC and custom/built-in transitions | Independent owners and context retained/reported |
| F3-04 | PHS manual/automatic transitions | Correct receptor IDs, gain signs and physical-positive bits |
| F3-05 | BNV group 0 and group 1 | Correct float order, signed ID, interval and group association |
| F3-06 | Invalid CRC/version/reserved bits | Reject status and recover parser where possible |
| F3-07 | Interleave fragmented status and scientific frames | No status data emitted as scientific samples |
| F3-08 | Missing, stale or mismatched response | Mark unconfirmed; do not silently substitute false or zero |
| F3-09 | BDG controlled write return/omission counters | Correct categories; no inferred delivery |
| F3-10 | Reconnect and counter lifetime | CON preserves totals; known reboot requires new baseline |
| F3-11 | Saturation and counter decrease | Delta rejected; no unsigned wrap assumption |
| F3-12 | Physical button/status reconciliation | Correct display without echo commands or state changes |

These are proposed regression checks, not new hardware acceptance results.

Source: [wire definitions](https://github.com/OpenSourceNeuro/Spikeling/blob/d0414d929ed159027a60d3016fe23f8c4a1a94f5/Firmware/Spikeling_V3/Telemetry_protocol.h), [status handlers](https://github.com/OpenSourceNeuro/Spikeling/blob/d0414d929ed159027a60d3016fe23f8c4a1a94f5/Firmware/Spikeling_V3/Serial_functions.h), [transport accounting](https://github.com/OpenSourceNeuro/Spikeling/blob/d0414d929ed159027a60d3016fe23f8c4a1a94f5/Firmware/Spikeling_V3/Telemetry_transport.h), [receptor encoder](https://github.com/OpenSourceNeuro/Spikeling/blob/d0414d929ed159027a60d3016fe23f8c4a1a94f5/Firmware/Spikeling_V3/Pharmacology_functions.h), [spike I/O](https://github.com/OpenSourceNeuro/Spikeling/blob/d0414d929ed159027a60d3016fe23f8c4a1a94f5/Firmware/Spikeling_V3/SpikeIO_functions.h), [desktop decoder](https://github.com/OpenSourceNeuro/Spikeling/blob/d0414d929ed159027a60d3016fe23f8c4a1a94f5/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/hardware/serial_manager.py), [acquisition diagnostic codec](https://github.com/OpenSourceNeuro/Spikeling/blob/d0414d929ed159027a60d3016fe23f8c4a1a94f5/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/hardware/acquisition_diagnostics.py).

## Desktop decoder and connection lifecycle

The current desktop GUI and firmware agree on the eight frame identifiers at commit `d0414d92`. The following describes the desktop implementation, not a mandatory implementation strategy for every independent client.

### Stream demultiplexing

`hardware/serial_manager.py` owns the receive buffer and separates scientific samples from solicited status. It searches for the earliest recognised two-byte header among AA 55 through AA 5C, discards preceding garbage, and selects the corresponding fixed frame size. If insufficient bytes are available, it retains the candidate and waits for another read. When no header is found, the last byte is retained so a split header can be completed later.

| Candidate | Validation | Dispatch |
| --- | --- | --- |
| AA 55 / AA 56 | Fixed length and header; no checksum | `sample_received(values, command_mv)` and `data_received(values)` |
| AA 57 | Version, reserved flags and CRC | `indicator_status_received` |
| AA 58 | Version, reserved bits, valid pathway and CRC | `ownership_status_received` |
| AA 59 | Version, receptor IDs and XOR | `pharm_status_received` |
| AA 5A / AA 5B | Version, CRC, finite values and model metadata checks | `numerical_status_received` |
| AA 5C | Version, CRC and bounds on the two uint32-derived counters | `acquisition_diagnostics_received` |

A failed status validation removes one byte and resumes the header search. A valid status does not enter the scientific sample buffer or emit the scientific signals. AA 56 is always interpreted as the 20-byte extended VC sample; do not request the historical AA 56 receptor reply from an old firmware using this parser. The legacy eight-value application helper is not a wire decoder.

!!! warning "Recovery is not integrity verification"
    A truncated scientific frame followed by a valid frame may still be interpreted as a complete scientific sample. A false header within a payload may also be selected after loss of alignment. Waiting for the full advertised length can defer recovery. Neither a decoded sample nor a successful handshake proves that every preceding byte or sample was valid.

### Manual connection and validated traffic

The supervisor is dormant until the user selects a board and explicitly starts a connection. Within that session it polls USB enumeration every 750 ms by default. It waits 900 ms on Windows or 400 ms on other platforms before opening a discovered port, to allow driver binding. The selected USB serial number is used to pin identity where available; a recycled COM name is not a safe identity after loss.

```mermaid
stateDiagram-v2
    [*] --> IDLE
    IDLE --> SEARCHING: Connect selected board
    SEARCHING --> CONNECTED: First decoded scientific sample
    SEARCHING --> SEARCHING: Open or handshake failure
    CONNECTED --> LOST: Unexpected loss with identity
    LOST --> CONNECTED: Same board and sample traffic
    CONNECTED --> IDLE: Disconnect
    SEARCHING --> IDLE: Cancel
    LOST --> IDLE: Disconnect
    CONNECTED --> IDLE: Loss without USB identity
```

The probationary open clears buffers, asserts DTR by default (RTS is false), sends `CON` and waits up to 2500 ms for scientific `data_received`. A status response alone cannot promote the connection. A timeout closes the port and registers a failure; four consecutive failures trigger a user-facing hint. Delayed opens carry an attempt generation, invalidated on stop. Explicit Disconnect stops both timers, clears selected identity and closes the serial port; it does not schedule another open. Unexpected loss can recover the same identified board within the already-requested session. A board without a USB serial identity requires manual selection again after loss.

After the first decoded sample, the supervisor invokes registered restorers. The neuron-interface restorer sends `CON`, restores custom stimulus control, then calls the speed, neuron, clamp, noise, photoreceptor, drug and synapse state handlers and applies the stimulus bindings. The supervisor subsequently sends `VCSTRM`, because `CON` resets extension negotiation. This is replay of GUI configuration, not restoration of a numerical checkpoint, pending input events, RNG state or an uninterrupted recording. Do not equate opening USB with a board reboot. The current `CON` handler only resets stream negotiation; the older source comment describing an LED blink should not be used as a liveness test.

### Host command integrity and reset recovery

The corrected desktop source at `1f6e7ca` hardens the host
command path without changing the existing firmware wire
protocol. The following behaviour belongs to that corrected
development source and is not a claim about older released
executables.

- Command writes require a terminating LF. Re-entrant writes
  are refused.
- A complete host write means that Qt accepted the bytes for
  transmission, not that the firmware received or applied
  the command.
- A zero-byte return is treated as an unsuccessful write.
  Partial or negative writes, write exceptions and relevant
  asynchronous transmission errors can latch command-stream
  uncertainty.
- Pending outbound bytes at connection closure can also make
  the command stream uncertain.
- Once uncertainty is latched, further writes and automatic
  reconnection are blocked. The application interrupts the
  affected recording and prevents subsequent packets from
  entering that capture.

The bundled line-oriented firmware parser can retain an
unterminated command. Closing or reopening the host serial
port is not a verified parser reset. Do not retry the
remainder of a command or send a corrective newline.

Disconnect and fully reset the affected board, accounting
for independent power supplies. Confirm the reset in the
GUI before initiating another manual connection.

The host acknowledgement is an operator confirmation, not
electrical verification of a reboot. The uncertainty latch
is application-local and is not a persistent board identity
or boot-state record.

### Scientific frame candidate validation

The desktop decoder additionally requires the scientific
trigger field to be either 0 or 1. A rejected candidate is
counted, and the decoder resumes header search without
assuming the rejected candidate was a complete sample.

This improves recovery from some malformed or truncated
frames. The AA 55 and AA 56 scientific frames still have
no per-frame CRC, sample sequence number or device timestamp.
A missing complete frame or a corrupted frame with a valid
trigger can remain undetected.

The rejected-candidate counter is not a count of lost samples.
Zero rejected candidates does not prove continuity.

### Observational reconciliation

After validation, indicator polling runs every 200 ms and ownership polling every 500 ms. Each ownership round requests one of the two numerical groups in alternation (nominally one second per group). Optional PHS2 trace requests share the ownership polling path when `SPIKELING_PHS_TRACE=1`; `SPIKELING_OWNERSHIP_TRACE` and `SPIKELING_NUMERICAL_TRACE` enable their respective console traces.

Indicator responses must match the pending request ID on a connected session. The display is updated with blocked Qt signals (checked represents OFF in these buttons). Local indicator commands supersede older pending queries. Ownership and numerical responses likewise match pending IDs; three missed ownership polls invalidate ownership observations. Connection transitions clear pending ownership/numerical state and stop polling when not connected. A retained indicator display without a fresh reply is not confirmation of the current board state.

For adoption of board-side parameters, BOW and BNV must belong to the same polling round and the control-write revision must remain unchanged. `SerialPortManager.write` increments this revision on non-observational writes, even when enqueue fails; the recognised single-line observational forms are BST, BOW, PHS2, BDG and BNV with the expected token counts. The GUI requires two consecutive equivalent candidates within one revision, separately per binding or operating setting. An intervening command, missing data or busy control can invalidate a candidate. Polls are not atomic snapshots or command acknowledgements.

| Setting | Reconciliation boundary |
| --- | --- |
| Peripheral overrides | Adopt only stable, representable values; retain physical/default ownership distinction |
| Noise host amplitude | Requires locally known valid NOA enqueue provenance; not a device acknowledgement |
| Stimulus settings | Do not adopt built-in settings during custom stimulus operation; paired strength values must agree |
| Board speed | Match an exact supported slider rung; never substitute nearest speed |
| Neuron identity | Match unique built-in ID; custom ID -1 may match current coefficients but cannot prove CSV identity |
| Clamp | Holding-plus-input pathway only; direct/step commands are not mapped onto ordinary controls |
| Unrepresentable clamp value | Read-only presentation rather than replaying a rounded slider command |

Qt signal blockers and silent binding APIs prevent an adopted value from sending the same command back to the board. Operating-state adoption is disabled during recording or a running custom protocol. These are conservative GUI policy decisions, not changes to firmware command ranges. For example, an externally commanded VC holding voltage above the GUI slider maximum can be valid on the board yet not representable by that slider.

### Experimental context observation

A separate experimental-context observer operates alongside
the ordinary GUI adoption mechanism. It combines correlated
ownership and numerical group-1 observations, requires two
matching context observations and rejects stale or
inconsistent candidates.

The context includes model identity, nominal wall interval,
intrinsic coefficients, clamp mode and voltage-clamp backend.
Ordinary waveform writes are excluded from the dedicated
context revision where supported, while configuration writes
invalidate the affected observation.

The paired replies are not atomic board snapshots. Missing
or stale observations produce unverified intervals rather
than an assumption that the last state is still valid.

Board-state observations are retained during recording even
when adoption of the GUI controls is deliberately suspended.
Detection of an incompatible clamp mode or applicable
voltage-clamp backend terminates the recording. A detected
model or timing change can instead be retained as a context
transition.

During custom playback, a detected incompatible operating
context stops host waveform dispatch. This does not establish
that the board has returned to its original output state.

See [Recording and export](../user-guide/recording-and-export.md)
for the corresponding provenance and interpretation limits.

### Acquisition diagnostics and recording integrity

`acquisition_monitor.py` is an opt-in asynchronous BDG client. It maintains one pending request, with a 1000 ms timeout and a connection generation. It does not reuse any of the 256 request IDs within one connection; exhaustion requires a deliberate reconnect. Connection transitions cancel pending requests, and late or mismatched replies cannot complete the current request. Failure and timeout produce an unavailable result, not a zero-valued counter snapshot. The GUI write helper requires the full command length for BDG; most other commands return success on a positive byte count, which is not an acknowledgement of execution.

Recording integrity metadata brackets the host capture approximately with diagnostic snapshots, UTC request/response timestamps and host sample counts where available. Counter differences are only computed for received snapshots sharing the host connection generation and passing the nondecrease/nonsaturation check. The metadata explicitly records `same_boot_unverified` for the delta assumption, `approximate_host_recording_boundaries` for snapshot alignment and `continuity_verified: false`. A connection generation is not a device boot identifier. The absence of a diagnostic response must not block or invalidate ordinary acquisition by itself.

### Compatibility and regression checklist

| ID | Proposed test | Required evidence |
| --- | --- | --- |
| F4-01 | Split every frame at each byte boundary | Correct buffering; exactly one dispatch per complete frame |
| F4-02 | Coalesce all eight frame types and leading garbage | Separate status signals; no status in scientific recording |
| F4-03 | Bad status CRC, version or reserved bits | Invalid status rejected; recovery to subsequent intact frame where possible |
| F4-04 | Truncated scientific frame | Document heuristic recovery; do not assert lossless recovery |
| F4-05 | Open silent port | No CONNECTED promotion or parameter replay; timeout closes port |
| F4-06 | Explicit Disconnect during settling or connected | IDLE; no stale delayed reopen; repeat five cycles |
| F4-07 | Unplug/replug same identified board | Recovery only within requested session; correct replay order and VCSTRM |
| F4-08 | Different board or missing USB serial identity | No unintended reconnection to recycled port |
| F4-09 | Physical and GUI LED/buzzer changes | Matched BST updates without echo commands |
| F4-10 | Intervening mutating write or stale BOW/BNV response | No stale candidate adoption; two stable observations needed |
| F4-11 | Unsupported speed, custom identity, direct/step VC | No silently rounded/replayed command |
| F4-12 | BDG timeout, wrong ID, disconnect, exhaustion | Unavailable or ignored; no false continuity claim |
| F4-13 | Recording start/stop diagnostic snapshots | Conditional counter deltas and explicit continuity limitation |
| F4-14 | V2.5/older V3 compatibility | Standard data supported; unsupported queries harmless; correct units |

These are proposed regression checks, not newly executed tests. The published GUI `tests/` tree contains general feature tests including `test_neuron_preset_dispatch.py`, but no dedicated serial/connection/reconciliation/BDG test module was identified there in this audit. Preserve prior local acceptance records separately; a future automated suite should use fake serial ports, fragmented byte fixtures and Qt signal spies, then supplement with hardware disconnect and throughput tests. See [Build and flash](build-and-flash.md) for hardware acceptance context.

Current GUI sources: [serial manager](https://github.com/OpenSourceNeuro/Spikeling/blob/d0414d929ed159027a60d3016fe23f8c4a1a94f5/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/hardware/serial_manager.py), [connection supervisor](https://github.com/OpenSourceNeuro/Spikeling/blob/d0414d929ed159027a60d3016fe23f8c4a1a94f5/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/hardware/connection_supervisor.py), [scope and polling](https://github.com/OpenSourceNeuro/Spikeling/blob/d0414d929ed159027a60d3016fe23f8c4a1a94f5/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/features/neuron_interface/scope.py), [override reconciliation](https://github.com/OpenSourceNeuro/Spikeling/blob/d0414d929ed159027a60d3016fe23f8c4a1a94f5/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/features/neuron_interface/override_reconciliation.py), [operating reconciliation](https://github.com/OpenSourceNeuro/Spikeling/blob/d0414d929ed159027a60d3016fe23f8c4a1a94f5/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/features/neuron_interface/operating_reconciliation.py), [acquisition monitor](https://github.com/OpenSourceNeuro/Spikeling/blob/d0414d929ed159027a60d3016fe23f8c4a1a94f5/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/features/neuron_interface/acquisition_monitor.py).

## Versioning / compatibility

The standard sample frame contains no protocol version. In the audited implementation, feature negotiation is command-based rather than a version field embedded in each sample. Record the firmware commit, board revision, GUI version, experimental mode, selected telemetry format and configured step interval with recordings. Use [Build and flash](build-and-flash.md) for build traceability.

A binary reader must buffer arbitrary read fragments, preserve an incomplete header or payload, accept coalesced frames and search for the next supported sync word after loss of alignment. Header bytes can occur inside the payload, so sync-word scanning without a checksum cannot guarantee recovery to a true boundary. Validate expected frame types, mode and scientific ranges where possible, and treat resynchronisation as a recovery heuristic, not as integrity verification. Current status types have dedicated identifiers and integrity checks, but scientific samples remain unversioned and unchecksummed. See [Desktop decoder and connection lifecycle](#desktop-decoder-and-connection-lifecycle) for current GUI behaviour and regression checks.

At the application layer, the current serial manager emits the eight decoded channels and a separate optional command voltage (`sample_received`), while `data_received` retains the eight-channel vector. The helper `parse_spikeling_packet` in `hardware/protocol.py` supports eight fields or a timestamp-prefixed application-level vector; its timestamp convention must not be applied directly to the extended VC wire payload.

## Examples

### Standard CC sample

An illustrative synthetic sample with Vm −65.25 mV, stimulus +50, total current +12.34 model units, synapse 1 Vm −70 mV and current −2.50, synapse 2 Vm −60 mV and current +1.25, and trigger 1:

```text
AA 55 83 E6 32 00 D2 04 A8 E4 06 FF 90 E8 7D 00 01 00
```

### Extended VC sample

An illustrative sample with Vm −69.90 mV, clamp current +0.40 nA, both synaptic voltages −70 mV, other channels zero, and applied command −70 mV:

```text
AA 56 B2 E4 00 00 28 00 A8 E4 00 00 A8 E4 00 00 00 00 A8 E4
```

### Decode a complete, already-classified frame in Python

The following example deliberately assumes that a complete scientific frame has been identified by a trusted acquisition layer. It is not a streaming parser and must not be used as a streaming parser for interleaved scientific/status frames.

```python
import struct


def decode_scientific_frame(frame: bytes):
    if len(frame) == 18 and frame[:2] == b"\xaa\x55":
        command = None
    elif len(frame) == 20 and frame[:2] == b"\xaa\x56":
        command = struct.unpack_from("<h", frame, 18)[0] / 100
    else:
        raise ValueError("Not a complete classified scientific frame")

    v, stim, itot, v1, i1, v2, i2, trigger = struct.unpack_from("<8h", frame, 2)
    return (v / 100, stim, itot / 100, v1 / 100, i1 / 100,
            v2 / 100, i2 / 100, trigger), command
```

### Suggested protocol acceptance checks

| ID | Test | Expected evidence |
| --- | --- | --- |
| F1-01 | Standard frame length and field order | Known synthetic bytes decode to eight correct values |
| F1-02 | Signed values and scaling | Negative voltage/current and 0.01 resolution preserved |
| F1-03 | Extended VC frame | Eight channels unchanged; Vcmd delivered separately |
| F1-04 | CC/VC transitions | Correct 18/20-byte selection and mode-dependent units |
| F1-05 | `CON` and `VCSTRM` | Extension reset and re-enabled in the expected order |
| F1-06 | Fragmented and coalesced reads | Incomplete frames retained; complete samples decoded |
| F1-07 | Clipped and nonfinite numeric inputs | Quantiser behaviour matches source; no inferred validity flag |
| F1-08 | Partial transmission and resynchronisation | Loss reported or bounded recovery; no claim of exact missing count |
| F1-09 | PHS interleaving | Historical collision reproduced; current AA 59 response decoded separately |
| F1-10 | Backpressure and reconnect | Model remains responsive; transmission resumes when host drains data |
| F1-11 | V2.5 compatibility | Standard frames decoded without assuming V3 VC units or features |
| F1-12 | Time reconstruction | Model time, host arrival time and nominal wall cadence distinguished |

These are proposed regression checks, not a report of newly executed board tests.

### Audited source files

Current command reference (commit `d0414d92`): [dispatcher](https://github.com/OpenSourceNeuro/Spikeling/blob/d0414d929ed159027a60d3016fe23f8c4a1a94f5/Firmware/Spikeling_V3/Serial_functions.h), [validation predicates](https://github.com/OpenSourceNeuro/Spikeling/blob/d0414d929ed159027a60d3016fe23f8c4a1a94f5/Firmware/Spikeling_V3/Serial_validation.h), [wire declarations](https://github.com/OpenSourceNeuro/Spikeling/blob/d0414d929ed159027a60d3016fe23f8c4a1a94f5/Firmware/Spikeling_V3/Telemetry_protocol.h), [transport counters](https://github.com/OpenSourceNeuro/Spikeling/blob/d0414d929ed159027a60d3016fe23f8c4a1a94f5/Firmware/Spikeling_V3/Telemetry_transport.h), [noise sampler](https://github.com/OpenSourceNeuro/Spikeling/blob/d0414d929ed159027a60d3016fe23f8c4a1a94f5/Firmware/Spikeling_V3/Noise_functions.h), [bundled parser](https://github.com/OpenSourceNeuro/Spikeling/blob/d0414d929ed159027a60d3016fe23f8c4a1a94f5/Firmware/Librairies/Arduino-SerialCommand/src/SerialCommand.cpp).

Historical D4F.1 sources:

- [V3 wire declarations](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Firmware/Spikeling_V3/Telemetry_protocol.h) and [sample transmitter](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Firmware/Spikeling_V3/Telemetry_functions.h).
- [V3 serial handlers](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Firmware/Spikeling_V3/Serial_functions.h), [status encoder](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Firmware/Spikeling_V3/Pharmacology_functions.h) and [USB guard](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Firmware/Spikeling_V3/VoltageClamp_functions.h).
- [V2.5 sample transmitter](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Firmware/Spikeling_V2.5/Core_functions.h) and [wire declarations](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Firmware/Spikeling_V2.5/General_settings.h).
- [Desktop serial manager](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/hardware/serial_manager.py), [connection supervisor](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/hardware/connection_supervisor.py) and [application packet helper](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/hardware/protocol.py).
