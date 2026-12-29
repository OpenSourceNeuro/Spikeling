# Firmware troubleshooting

!!! note "Hardware development status"
    V2.5 is the developing through-hole design, without battery circuitry in its intended configuration; it has never been produced, sold or used. Archived V2.5 firmware is an earlier development snapshot, not field recovery firmware. V3.2 is the existing documented design with a known battery-circuit defect; V3.3 is the in-development correction. Earlier qualification records apply only to their exact tested configurations. No fabrication, deployment or OSHWA certification is implied.

Use this page to isolate build, upload, connection, numerical and acquisition failures. For first-time setup, see [Quickstart troubleshooting](../quickstart/troubleshooting.md). For electrical faults, see [known hardware issues](../hardware/known-hardware-issues.md), [calibration](../hardware/calibration.md) and [safety and handling](../hardware/safety-and-handling.md).

The V3 procedures below describe the source at `d0414d929ed159027a60d3016fe23f8c4a1a94f5`. They are not a claim that every published firmware binary includes these features. Match firmware, PCB and GUI revisions before comparing results. See the [V3 developer reference](https://github.com/OpenSourceNeuro/Spikeling/blob/d0414d929ed159027a60d3016fe23f8c4a1a94f5/Firmware/Spikeling_V3/README.md).

!!! warning "V2 modernisation — functional acceptance is not electrical approval"
    Original V2.0–V2.4 firmware (`Firmware/Spikeling_V2/`) completed [H7 functional acceptance](https://github.com/OpenSourceNeuro/Spikeling/blob/main/Firmware/V2-H7-migration-acceptance.md) on representative V2.2-class hardware (246 PASS, 2 N/A, maintainer-reported). The developing V2.5 firmware (`Firmware/Spikeling_V2.5/`) has separate [M2.5 acquisition acceptance](https://github.com/OpenSourceNeuro/Spikeling/blob/main/Firmware/V2-M2.5-acquisition-acceptance.md); the original V2 corrections do not apply to it. Both targets remain development candidates, not public release approval. The original 5 V V2 interfaces remain outside guaranteed logic specifications; the proposed retrofit was cancelled, not completed. Do not power or upload to unremediated original 5 V boards. Follow the [M2 electrical preflight](https://github.com/OpenSourceNeuro/Spikeling/blob/main/Firmware/V2-M2-bring-up.md), retain board-matched recovery firmware and do not infer electrical compliance from successful tests. The original V2.5 sketch remains [archived unchanged](https://github.com/OpenSourceNeuro/Spikeling/tree/f98a4a098eeba516d5341a1c98c3f46869088215/Documentation/Archives/Spikeling%20v2.5/Firmware/Spikeling_V2.5).

## Build errors

Select a validated sketch for the actual hardware: ESP32 Dev Module for original V2 and the V2.5 development target (archived V2.5 is a development reference only), ESP32S3 Dev Module for V3.2. The historical M1A guard has been retired after M1G; retain the ESP32 target and core checks. Keep the `.ino`, accompanying headers and compiler options together. See [getting source and toolchain](getting-source-and-toolchain.md) and [build and flash](build-and-flash.md).

### Original V2 input and connection limitations

- Current-In uses a fixed nominal zero and must qualify near neutral before arming. A low raw observation (40 counts or less) suppresses external input; persistent low observations disarm it. This is not a physical cable detector, and sustained non-neutral startup may require a return to neutral. Do not interpret the threshold as a calibrated electrical fault boundary.
- Optical response depends on startup baseline, gain sign, illumination and adaptation. Original V2 uses 40-count normalisation and `I_full = 40.0f`; these are empirical values, not an irradiance measurement. Do not copy them to V2.5 or V3.
- On Windows, `Access is denied` opening a COM port may indicate port contention or another OS-level access issue. Close serial monitors and duplicate GUI instances, verify enumeration, and test the port independently before changing Python, Qt or firmware. RC3 passed connection cycles after a transient access-denied condition; the precise cause was not established.
- Reconnection preserves the board preset; the current GUI restricts operating-state reconciliation during recording and custom playback. Do not rely on live selector updates in those states.

### Compiler error reference

| Symptom | Likely cause or next check |
| --- | --- |
| `Enable USB CDC On Boot` | Enable USB CDC On Boot in the V3 board menu. |
| `Spikeling requires dual-core ESP32-S3 with Arduino running on core 1` | Select ESP32S3 Dev Module, dual-core configuration and Arduino Runs On Core 1. |
| `Guarded USB transport requires ESP32 Arduino core 3.3.12` | Select the exact 3.3.12 core for the guarded Hardware CDC and JTAG build. Do not remove the guard merely to compile. |
| `SerialCommand.h` or MCP converter headers not found | Install individual bundled library folders from `Firmware/Librairies/` and inspect the selected library paths in verbose build output. |
| LEDC, HWCDC or interrupt API mismatch | Verify the selected Espressif package version and board target before changing code. |
| Undefined symbols after updating source | Restore all sketch headers and `build_opt.h` from the same commit; do not combine unrelated revisions. |
| USB branding/compiler-option error | Restore the original quoting in `build_opt.h`; this file contains compiler options, not C++ declarations. |

For current V3, the required external libraries are SerialCommand Advanced, MCP_ADC and MCP_DAC. The Gaussian sampler is now implemented internally in `Noise_functions.h`; Gaussian remains relevant to the legacy V2.5 build. Wi-Fi dependencies are not needed for the normal USB sketch. Older general installation instructions may still list Gaussian for V3.

For the documented V3.2 N4 hardware, use Hardware CDC and JTAG, CDC On Boot Enabled, Arduino core 1, CPU 240 MHz, flash 4 MB, QIO at 80 MHz and PSRAM disabled. Confirm the settings against the actual installed module.

Save the complete first compiler error and surrounding output, not just the final exit code. Record the sketch commit, Arduino core and library versions. Do not troubleshoot a compile failure by changing scientific equations or GPIO assignments.

## Flash errors

1. Stop recordings and protocols, explicitly disconnect the desktop GUI and close other serial clients (including Arduino Serial Monitor and Plotter).
2. Verify the selected board and sketch; use a known data-capable USB cable and a direct USB port if possible.
3. Check OS enumeration and select the currently enumerated upload port. V2.5 uses a CP210x USB-to-UART bridge; V3 uses native ESP32-S3 USB Serial/JTAG.
4. If V3 upload cannot enter the bootloader, follow the board-specific BOOT/RESET recovery instructions in [build and flash](build-and-flash.md). On V3.2, hold BOOT (SW2), press and release RESET (SW3), then release BOOT. Reselect the port if it changes.
5. Upload and reset into normal operation. Allow enumeration and startup calibration to complete, then explicitly connect the GUI.

Do not hold BOOT permanently, erase flash unnecessarily or change USB drivers indiscriminately. A successful upload does not prove that the correct application is running or that the analogue circuit works.

### Port absent versus silent port

| Observation | Next check |
| --- | --- |
| No USB device is enumerated | Cable, power, connector, another USB port, bootloader enumeration. Stop if hardware is hot or damaged. |
| USB device enumerates but port cannot open | Close competing programs; allow driver binding; check OS access rights and device identity. |
| Port opens but no scientific sample arrives | Check DTR, normal boot rather than bootloader, correct CDC settings, matching firmware and decoder. Reset after closing competing clients. |
| Binary data looks like gibberish in a text monitor | Expected for scientific telemetry; use the matching GUI or a binary decoder instead. |
| Connection works only after reconnecting | Record the core version and connection sequence; do not disable the USB transport guard or add blocking writes as a workaround. |

The GUI's connection supervisor starts only after manual Connect. It polls at 750 ms, allows 900 ms settling on Windows (400 ms elsewhere), and requires decoded scientific traffic within a 2500 ms handshake window. Opening a port alone is not a validated connection. After four consecutive failed probes it presents a user hint. An explicit Disconnect cancels recovery; a lost connection may recover the same USB-identified device during the active session. Without a unique USB serial identity, select the board again rather than relying on a recycled COM number.

## Runtime instability

Begin from an isolated baseline: save the current recording, stop custom protocols, disconnect external signals safely, centre bipolar controls, reduce noise, select a known preset and use CC at the nominal `DT 2000` setting (board speed ×0.05). Use a matching GUI and verify one change at a time. Avoid resetting during a recording: this changes model state and may change the electrical zero reference.

### Control and calibration problems

| Symptom | Checks |
| --- | --- |
| Physical knob appears inactive | Inspect `BOW` ownership and relevant `BNV` values. A host-owned parameter does not track the knob. Release the override with its documented command, then allow an update. |
| GUI value differs from board | Verify matching firmware/GUI, available status responses, conversion factors and stable polling observations. A displayed slider value is not proof of board ownership. |
| Photodiode current is absent | Check light above the startup ambient reference, signed gain, adaptation and recovery; verify the optical path and ADC channel. The 400-count span is not optical-power calibration. |
| Current-In ignored after boot | Startup zero may have been rejected. Remove non-neutral input safely and provide a stable neutral source. Runtime calibration polls every 2 ms and requires at least 100 ms of qualifying observations; gaps over 4 ms restart qualification. |
| Current-In offset persists | The learned zero remains fixed while armed. It is not a general cable-disconnect detector. Restart with a known neutral input if recalibration is necessary. |
| VC external step ignored | `VCMD` and `VSTEP` bypass external Current-In voltage increments. Inspect the pathway in `BOW`; use holding-plus-input when appropriate. |
| LED or buzzer seems inactive | Check `BST` enable flags, actual neuronal spike events, CC versus VC, and physical output connections. |
| Optical stimulus is not visible | Negative strength does not produce light. Check waveform mode, strength, conditioning and electrical/optical outputs separately; a telemetry marker is not a light measurement. |

The stored `BNV` numerical values are not simultaneous ADC measurements. A control may have changed after the response. Refer to [configuration](configuration.md), [calibration](../hardware/calibration.md) and [serial protocol](serial-protocol.md) for precise command semantics.

### Commands silently ignored

The USB parser uses case-sensitive ASCII command names, spaces between operands and a newline terminator. V3 rejects invalid numbers, unsupported ranges and unexpected operands in the validated handlers. It does not provide a general ACK or NACK. The bundled SerialCommand buffer accepts at most 32 printable characters before the terminator; longer commands can be truncated, so the host must enforce the limit. Use a single serial client and short, valid command lines.

| Problem | Example or corrective check |
| --- | --- |
| Wrong units | `DT 2000` is microseconds of wall scheduling, not model milliseconds. `SD11 995` selects retention 0.995. |
| Wrong experimental mode | `VCMD -70` requires VC; `PC1` means different quantities in CC and VC. |
| Unsupported legacy command | `NO1`, `VCINFO`, `PHQ` and old VC ASCII diagnostic interfaces are not present in current V3. `VPID` is rejected; `VIL` aliases `VCL`. |
| Invalid custom neuron | `NE a b c d` must satisfy the current numeric domains and has no reference-voltage argument. |
| Invalid timed voltage step | Target must be in range; delay and duration must align with 0.1 ms model ticks (maximum 60000 ms each; duration positive). |
| Status unavailable | Verify the firmware supports the request, use a matching request ID and allow for TX backpressure; timeout is not a negative acknowledgement. |

Do not issue mutating test commands into another user's running experiment. Read-only requests do not change scientific state, but their submission contributes to transport counters. Use the [command and status reference](serial-protocol.md) for exact arguments and response layouts.

### Numerical solver failures and unusual currents

| Observation | Interpretation and next step |
| --- | --- |
| VC `solver_omitted` increases | A solver update was rejected. Restore supported circuit parameters and a stable holding command; isolate inputs and test passive VC before active VC. |
| VC current saturates | Finite-access clamp compliance can limit the current and prevent Vm reaching the command. Inspect access resistance and current limits; do not interpret this as a channel blockade. |
| Ideal VC current exceeds configured limits | Expected: ideal mode bypasses compliance limits. Use finite-access mode when investigating compliance. |
| Current channel reaches -327.68 or +327.67 | Signed int16 scientific quantisation can saturate. Check actual model units and parameters; the endpoint alone does not establish the underlying current. |
| Unexpected spike count | Current V3 renders a verified CC reset event; VC does not generate CC spikes. Check model, protocol, and incoming TTL events separately. |
| Noise differs from older firmware | Current V3 uses a correctly scaled independent Box–Muller sampler. Older Gaussian-library behaviour is not a compatible amplitude reference. Compare statistical distributions rather than individual traces. |
| Synaptic response differs from the number of input pulses | Inspect TTL electrical levels, counter overflows, gain, STP and release mode. Interrupt capture counts delivered rising edges, but does not timestamp them individually. Multiple events can share a receiving model boundary. |

On current V3 a rejected VC update preserves the last accepted membrane/recovery state and omits the scientific sample. Input processing, event consumption and protocol time progression have already occurred. A gap is not a zero current and must not be filled with an invented observation. See [models and features](modes-and-features.md).

### Timing and acquisition problems

A nominal 0.1 ms model step is distinct from the wall interval commanded by `DT`. CC advances its scheduled reference by one period; VC re-anchors to the present time and counts discarded overdue periods. A configured 200 us interval is a command limit, not a demonstrated sustainable acquisition rate. If overrun or transport problems appear, stop the experiment, return to the nominal 2000 us interval and compare otherwise identical conditions. Measure actual cadence rather than assuming it from a GUI setting.

The guarded USB path configures a 4096-byte TX buffer and zero TX timeout before `Serial.begin()`. Normal scientific frames are attempted once even when capacity is reported low; optional status frames can be skipped. Do not insert blocking debug prints, retry fragments or flush the driver inside a model tick.

## Developer diagnostics

### Use the acquisition diagnostics interface

With matching V3 firmware and desktop GUI, use the Diagnostics action when connected and not recording. `BDG id` returns a CRC-validated 93-byte `AA 5C` response with eleven cumulative counters; see [serial protocol](serial-protocol.md). The GUI also supports optional recording-boundary observations. It uses a 1000 ms diagnostic timeout and does not reuse diagnostic request IDs within one connection.

| Counter or observation | What it establishes | What it does not establish |
| --- | --- | --- |
| `sample_full_return` | Full write return reported by driver | Host reception or retained queued bytes |
| `sample_zero_return`, `sample_short_return` | Non-full sample submission return | Exact host sample loss or frame recovery |
| `status_zero_return`, `status_short_return`, `status_capacity_skipped` | Optional status transport pressure | Numerical solver failure |
| `solver_omitted` | Rejected executed VC solver update | USB write failure |
| `vc_periods_skipped` | Discarded overdue VC wall intervals | Executed model ticks or exact missing samples |
| `syn1_counter_overflow`, `syn2_counter_overflow` | Delivered rising-edge ISR events lost to full pending counters | All missed electrical edges |

Each synapse pending counter has a capacity of 8192; overflow totals saturate at uint32 maximum and are zero-extended on the wire. Transport counters are saturating uint64 totals. `CON` does not reset them. A BDG snapshot is taken before submitting its own reply; comparisons require the same boot and no saturation. A reconnect or monotonically increasing counters alone cannot prove the same boot.

For example, conditional same-boot deltas of 980 full, 15 zero and 5 short sample returns indicate 1000 attempted submissions, of which 20 returned less than a complete frame (2%). Three solver omissions and twelve skipped wall periods are separate observations. None establishes that exactly 20, 23 or 35 host samples were lost. Zero diagnostic deltas do not prove continuity either.

A missing BDG response is unavailable evidence, never a zero-filled counter set. The normal scientific frames have no checksum, sample index or device timestamp; a complete integrity assessment requires a future explicitly versioned protocol. Preserve the CSV data and any integrity metadata; do not silently repair the time axis.

### Source-level diagnostics

| Source | Developer check |
| --- | --- |
| `Hardware_functions.h` | `hardware_pwm::attach_fault_mask` and `zero_fault_mask` record startup PWM failures. These masks are not exposed by the USB status protocol; inspect in a developer build/debugger. API success is not electrical measurement. |
| `SpikeIO_functions.h` | Pending and dropped event counts, atomic consumption and output event rendering. Use an oscilloscope or known pulse source within board electrical limits for independent validation. |
| `Clamp_functions.h`, `VoltageClamp_functions.h` | `command_ok`, solver acceptance, reference acquisition and mode transitions. Internal flags are not generic command acknowledgements. |
| `Telemetry_transport.h` | Distinct full/zero/short writes, optional status skips, solver omissions and scheduling skips. |
| `Serial_validation.h`, `Serial_functions.h` | Argument validation, ownership change boundaries and registered commands. |
| GUI `hardware/serial_manager.py` | Frame assembly, integrity checks on status, and separate scientific/status signal dispatch. |

When instrumenting a live build, keep debugging off the scientific byte stream. Avoid unconditional serial logging or delays inside the model loop. Prefer bounded observational diagnostics, hardware measurements, or isolated native numerical tests. Keep any instrumented build separate from the release configuration and record its modifications.

### Regression checklist after a fix

| Test | Acceptance evidence to collect |
| --- | --- |
| Compile and flash | Exact build settings and successful upload on the intended hardware. |
| Manual connection lifecycle | Five connect/disconnect cycles; no delayed reconnect after explicit Disconnect. |
| Unexpected link loss | Same identified board recovers where supported; no unrelated COM-port attachment. |
| Control ownership | Independent physical and host overrides, return to physical/default and silent GUI reconciliation. |
| Baseline CC | Known preset, neutral input and repeatable response to a defined current step. |
| Passive/active VC | Valid holding and steps, expected current sign and magnitude, compliance and solver acceptance. |
| Calibration | Neutral startup and runtime Current-In acquisition; positive/negative input; optical baseline and recovery. |
| TTL and STP | Independently counted input/output events, multiple events per tick, independent synaptic states. |
| Noise | Zero amplitude and distribution statistics at defined nonzero levels; no nonfinite values. |
| Telemetry | Mixed and fragmented frame decoding; invalid status CRC; diagnostics unavailable without blocking acquisition. |
| Recording | Start/stop/disconnect finalisation and integrity metadata; no claim of verified continuity. |

These are proposed regression checks, not a report that they have all passed for a new build. Record failures, unsupported cases and actual measured results separately. See [build and flash](build-and-flash.md) for the general acceptance workflow.

### Report a reproducible issue

Include PCB revision, firmware and GUI commits/build versions, operating system, Arduino core and library versions, board settings, exact error text, reproduction steps, CC/VC backend and command pathway, ownership, nominal wall interval, external connections and relevant diagnostic snapshots. Include a short recording or oscilloscope trace where appropriate, with units and the acquisition conditions. Remove personal identifiers from logs and screenshots before sharing publicly.

For electrical concerns, disconnect power and consult [safety and handling](../hardware/safety-and-handling.md). For protocol and architecture changes, preserve a minimal reproducible test and review firmware and GUI together before altering wire formats.
