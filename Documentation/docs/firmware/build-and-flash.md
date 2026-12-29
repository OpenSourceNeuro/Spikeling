# Build and flash

!!! note "Hardware development status"
    V2.5 is the developing through-hole design, without battery circuitry in its intended configuration; it has never been produced, sold or used. Archived V2.5 firmware is an earlier development snapshot, not field recovery firmware. V3.2 is the existing documented design with a known battery-circuit defect; V3.3 is the in-development correction. Earlier qualification records apply only to their exact tested configurations. No fabrication, deployment or OSHWA certification is implied.

This guide covers compilation, upload, recovery and acceptance of Spikeling firmware. For initial installation of the Arduino environment, use [Getting source and toolchain](getting-source-and-toolchain.md). For the introductory user workflow, see [Flash firmware](../quickstart/flash-firmware.md).

The V3 procedures refer to the development source audited at commit `d0414d929ed159027a60d3016fe23f8c4a1a94f5`. The source and board actually being tested take precedence over this snapshot. Do not assume V2 and V3 firmware or advanced features are interchangeable.

!!! warning "V2 modernisation — functional acceptance is not electrical approval"
    Original V2.0–V2.4 firmware (`Firmware/Spikeling_V2/`) completed [H7 functional acceptance](https://github.com/OpenSourceNeuro/Spikeling/blob/main/Firmware/V2-H7-migration-acceptance.md) on representative V2.2-class hardware (246 PASS, 2 N/A, maintainer-reported). The developing V2.5 firmware (`Firmware/Spikeling_V2.5/`) has separate [M2.5 acquisition acceptance](https://github.com/OpenSourceNeuro/Spikeling/blob/main/Firmware/V2-M2.5-acquisition-acceptance.md); the original V2 corrections do not apply to it. Both targets remain development candidates, not public release approval. The original 5 V V2 interfaces remain outside guaranteed logic specifications; the proposed retrofit was cancelled, not completed. Do not power or upload to unremediated original 5 V boards. Follow the [M2 electrical preflight](https://github.com/OpenSourceNeuro/Spikeling/blob/main/Firmware/V2-M2-bring-up.md), retain board-matched recovery firmware and do not infer electrical compliance from successful tests. The original V2.5 sketch remains [archived unchanged](https://github.com/OpenSourceNeuro/Spikeling/tree/f98a4a098eeba516d5341a1c98c3f46869088215/Documentation/Archives/Spikeling%20v2.5/Firmware/Spikeling_V2.5).

## Build

### Identify the target and preserve the baseline

| PCB | Sketch directory | Arduino board | Transport |
| --- | --- | --- | --- |
| V2.0–V2.4 (H7 functional acceptance; electrical gate unresolved) | `Firmware/Spikeling_V2/` | ESP32 Dev Module | USB-to-UART |
| V2.5 development target (M2.5 firmware record) | `Firmware/Spikeling_V2.5/` | ESP32 Dev Module | CP210x USB-to-UART |
| Archived V2.5 (development snapshot only) | `Documentation/Archives/Spikeling v2.5/Firmware/Spikeling_V2.5/` | ESP32 Dev Module | CP210x USB-to-UART |
| V3.2 | `Firmware/Spikeling_V3/` | ESP32S3 Dev Module | Native USB Serial/JTAG, hardware CDC |

Check the actual PCB marking (see [Revisions](../hardware/revisions.md)). Keep all sketch headers and the V3 `build_opt.h` in the original directory. For a development build, record the working-tree status and any uncommitted changes, not just the commit hash.

From the repository root, record:

```powershell
git rev-parse HEAD
git status --short -- Firmware/
git diff --check -- Firmware/
```

A clean diff check is not a compilation test. Retain the previous known-good firmware source or verified binary package and its build settings before updating a working unit.

### Compile-only regression for the modernised V2 targets

The reported H8d regression compiled original V2, V2.5 development target and V3. For V2 and V2.5 use Arduino CLI 1.6.0, Arduino-ESP32 3.3.12 and FQBN `esp32:esp32:esp32`, dual core, Arduino core 1, Core Debug Level None. From the repository root in PowerShell:

```powershell
& .\Firmware\compile-v2.ps1 -Target 'Spikeling_V2'
& .\Firmware\compile-v2.ps1 -Target 'Spikeling_V2.5'
```

The script selects the bundled MCP_ADC and SerialCommand Advanced libraries and creates build logs; it does not upload. Record the exact source SHA, working-tree changes, build settings and binary hashes. Do not reuse the V2.5 binary on original V2 hardware or vice versa. A passed compile or prior functional test does not waive electrical preflight.

### Arduino IDE compilation

1. Install the matching ESP32 board package and the individual bundled libraries as described in the [toolchain guide](getting-source-and-toolchain.md).
2. Open a validated, matching sketch in its original folder: `Spikeling_V3.ino` for V3; the archived `Spikeling_V2.5.ino` is a development reference, not a field recovery option. For modernised V2 and V2.5, select the board-matched target and use the compile-only procedure above; any powered testing remains subject to electrical preflight.
3. Select the matching board. For V3.2 use the documented Hardware CDC and JTAG configuration with USB CDC On Boot enabled, 4 MB flash, PSRAM disabled and Arduino running on core 1. The guarded HWCDC configuration requires ESP32 Arduino core **3.3.12** at the audited revision. Record all remaining board menu settings, including the partition scheme.
4. Enable verbose compilation output in IDE Preferences when investigating dependencies or reproducing a build.
5. Click **Verify**. Check the first meaningful compiler error, rather than the final generic exit-status message.
6. Save the build log, including warnings, selected library paths, flash usage and reported memory usage. If distributing a binary, export the compiled binary package and record its SHA-256 checksum and configuration; retain the complete set of images and flash offsets if a merged image is not used.

The IDE memory report is not a measurement of runtime stack/heap margin, USB buffer health or solver performance.

### Compile-time checks in V3

| Diagnostic | Source | Action |
| --- | --- | --- |
| `Enable USB CDC On Boot` | `Spikeling_V3.ino` | Enable USB CDC On Boot. |
| `Spikeling requires dual-core ESP32-S3 with Arduino running on core 1` | `Spikeling_V3.ino` | Select the dual-core S3 target and Arduino Core 1. |
| `Guarded USB transport requires ESP32 Arduino core 3.3.12` | `VoltageClamp_functions.h` | Use core 3.3.12 for the guarded HWCDC configuration. |
| Missing `MCP_ADC.h`, `MCP_DAC.h`, `Gaussian.h` or `SerialCommand.h` | Included libraries | Install the matching bundled copies and check the actual include paths. MCP_DAC is required for V3, Gaussian for the archived V2.5 sketch; current V3 uses its own noise sampler. |

Do not remove the compile-time guards or change USB mode merely to make a build succeed. Any alternative transport or core version requires its own engineering validation, particularly the non-blocking telemetry path.

## Flash

### Prepare the board

- Use a known-good data-capable USB cable and a stable USB supply. For V3.2 use USB-only operation pending separate battery qualification.
- Place the board on a non-conductive surface, disconnect external signals and disconnect the battery if fitted, using the precautions in [Safety and handling](../hardware/safety-and-handling.md).
- For a newly assembled PCB, complete the electrical inspection and rail checks in [Assembly](../hardware/assembly.md) before attempting to flash it.
- Close the desktop GUI connection and all serial monitors. Ensure only the uploader owns the selected port.
- Keep ambient illumination stable and the stimulus idle for subsequent startup baseline acquisition. Do not apply a non-neutral external Current-In command during startup.

### Standard upload

1. Connect the correct board and identify its serial port by comparing the port list before and after connection. Do not infer the physical device from a previously used COM number.
2. Select **Tools > Port** and confirm the board and USB settings again.
3. Click **Upload**. Inspect the uploader output for the detected chip family, writing and verification result.
4. If the upload succeeds, allow the board to restart. If necessary, reset or reconnect the board and re-identify its application serial port.
5. Close any serial monitor opened by the IDE before connecting through the Spikeling GUI.

!!! important "Firmware images are target-specific"
    Do not flash a binary of unknown origin or apply guessed flash offsets. A successful write does not establish that the image, bootloader, partition table or configuration matches the target. Avoid a full-flash erase as a routine troubleshooting step: it can remove stored data and configuration. Use a known-good build and documented upload procedure.

### V3.2 manual bootloader recovery

The production netlist identifies SW2 as the boot control (through R45 to `BOOT`) and SW3 as reset (`EN`). Confirm the silkscreen and physical access on the actual revision. With the board USB-powered and all other serial applications closed:

1. Hold BOOT (SW2), then briefly press and release RESET (SW3) while BOOT remains held.
2. Release BOOT after reset. Check whether a ROM download-mode serial device appears.
3. Select the newly enumerated port, if different, and retry Upload using the correct target.
4. After a successful write, reset normally with BOOT released. Re-identify the application port before connecting the GUI.

For V2.5, use the BOOT and EN controls of the fitted ESP32 development module, following its own labels. The CP210x bridge can remain visible even if the ESP32 application is not running. On V3.2 the native USB application and download-mode ports can differ; port enumeration alone is not proof of working firmware.

If the device still fails to enumerate or write, check the cable, power and target first. Do not repeatedly flash a board exhibiting unexpected heating, damaged connectors or abnormal rail voltages. See [Firmware troubleshooting](troubleshooting.md) and [Known hardware issues](../hardware/known-hardware-issues.md).

## Verify

### Startup and baseline

On V3 the firmware initialises GPIO, SPI, PWM and USB, seeds the potentiometer filters, acquires the photodiode baseline, attempts Current-In zero acquisition, registers serial commands, initialises pharmacology state, renders initial Vm without a spike, attaches digital synaptic interrupts, and synchronises the model clock. Runtime Current-In zero acquisition is polled independently of model cadence. Startup therefore includes sampling delays; it is not instantaneous. The photodiode reference is the illumination at startup, not necessarily darkness. If the external zero cannot be acquired initially, the runtime acquisition gate may arm it later under qualifying neutral observations (see [Calibration](../hardware/calibration.md)).

Open the GUI, choose the actual application port, and explicitly connect. Verify continuously updating traces and a response to a known patch command, not just a connected status. Check that the selected firmware and GUI versions are compatible. Do not use a text terminal to interpret the normal binary telemetry or send ad hoc commands while the GUI owns the port.

### Acceptance levels

| Level | Evidence required |
| --- | --- |
| Build | Correct target compiles with recorded tools, settings and library sources. |
| Upload | Correct chip programmed and upload verification succeeds. |
| Smoke test | USB enumeration, GUI handshake, live data and known input response. |
| Regression | Applicable tests below passed on the actual PCB and GUI combination. |
| Scientific validation | Quantitative experimental/model criteria, independent reference or documented expected result. |

A pass at one level does not imply a pass at the next. The following proposed regression matrix is based on the V3 development acceptance workflow; run the applicable tests for each changed build. The archived V2.5 implementation uses its own supported controls, PI voltage clamp and protocol. Original V2 has a recorded [H7 baseline](https://github.com/OpenSourceNeuro/Spikeling/blob/main/Firmware/V2-H7-migration-acceptance.md); modernised V2.5 has a separate [M2.5 baseline](https://github.com/OpenSourceNeuro/Spikeling/blob/main/Firmware/V2-M2.5-acquisition-acceptance.md). Repeat applicable checks for changed builds, and distinguish functional results from electrical and scientific qualification. Mark unsupported features N/A with a reason, not PASS.

### Functional regression matrix

Start with a known neuron preset in CC, neutral patch, noise disabled, no external connections and known GUI ownership. Keep the hardware within the documented electrical precautions. Add one compatible input at a time; use verified TRS cables and known-good reference units. The hardware [assembly](../hardware/assembly.md) and [calibration](../hardware/calibration.md) guides provide the complementary physical procedures.

| ID | Test | Acceptance criterion |
| --- | --- | --- |
| C01 | Build and upload | Correct board target; compile and upload logs retained; no unresolved blocking errors. |
| C02 | GUI connection | Explicit connection succeeds; live samples decode and update continuously under baseline conditions. |
| C03 | Physical patch and host override | Positive/negative/neutral CC response; physical movement does not overwrite active host control; physical control returns when released. |
| C04 | Noise | Neutral/off baseline; measured noise standard deviation scales with requested amplitude under controlled input conditions; ownership transitions work. Record sample count and distinguish total injected current from noise alone. |
| C05 | Photodiode | Controlled light response; positive/negative gain and neutral state; physical and GUI control restored correctly. |
| C06 | Synapse 1 and 2 | Test each separately using a compatible presynaptic source; event response, gain polarity, neutral and override restoration. Include multiple edges between receiving ticks, using an independently measured reference event count; check overflow counters, without claiming lossless capture. |
| C07 | Stimulus | Strength and frequency controls; signed analogue waveform, idle midscale, optical PWM and trigger alignment; verify custom waveform playback. |
| C08 | Current-In | Verified Stimulus Out loopback starts neutral; signed steps, sustained DC and return to neutral; observe removal and reattachment without claiming a general cable detector. |
| C09 | CC/VC transitions | Correct mode and command interpretation; no unintended duplicate current contribution or transition-induced event; return to CC. |
| C10 | VC passive and active (V3) | Select each supported solver; compare holding and step response, limits, and reported applied voltage command with the configured protocol. |
| C11 | STP (where supported) | Paired pulses or trains demonstrate configured facilitation/depression independently on each synapse; retain stimulus and response data. |
| C12 | Pharmacology and release (V3) | Check supported receptor selection, polarity mapping, deterministic seed/repeated protocol where applicable, and status reporting; retain recordings and reproducibility evidence. The historical PHQ audit interface is not registered in current V3. |
| C13 | Neuron presets and custom parameters | Preset application and custom CSV load; verify mixed GUI/physical ownership without unintended toggles. |
| C14 | Indicators | Physical and GUI LED/buzzer toggles independently; correct displayed state after reconnect; no unwanted feedback loop. |
| C15 | Status synchronisation (V3) | Verify applicable ownership, numerical parameters, receptor status and VC source/solver state against actual board behaviour. |
| C16 | Timing stress | Sustain CC and supported VC at maximum normal GUI board speed; record duration, requested cadence, received data and observed gaps/overruns. |
| C17 | Repeated connection | Five disconnect/reconnect cycles; reconnect after an extended GUI disconnection; no hang and state resynchronises. |
| C18 | USB removal and recovery | Close or safely stop acquisition as appropriate; unplug/reconnect, reselect port and explicitly connect; confirm recovery. |
| C19 | Recording and analysis | Record known CC/VC protocol with expected units and channels; reopen in compatible Data Analysis workflow; verify trigger alignment and data integrity within the limits of the protocol. |
| C20 | Acquisition diagnostics (current V3) | Check `BDG` availability and counter interpretation; verify optional recording-boundary metadata, including unavailable snapshots and conditional deltas. |
| C21 | Command rejection (current V3) | Verify invalid arguments do not change values or ownership; distinguish silent rejection from an unreceived command. |
| C22 | Spike event output (current V3) | Verify one rendered peak and axonal event for each isolated accepted CC reset; measure output and input with an independent reference, including adjacent-event limitations. |

For V3 the normal GUI speed ceiling is nominally x0.2 (500 us wall-clock period) in the audited configuration. The parser accepts periods down to 200 us, but this is not a claim of sustained 5 kHz operation. Record actual behaviour and test conditions; do not extend the qualified operating envelope without measurements. The current firmware omits rejected VC solver samples and accounts for USB write returns, skipped VC wall periods and synaptic counter overflows separately. Request `BDG` snapshots through the compatible GUI Diagnostics action; a missing reply is unavailable, not zero errors. Compare snapshots only under the same-boot, non-saturation assumption. Neither complete write returns nor zero counter deltas establish scientific continuity. Distinguish requested update rate from received sample rate.

### Build and acceptance record

Keep a dated record alongside compiler logs and relevant recordings. The following is a template, not an assertion of a successful test:

```yaml
pcb_revision: ""
board_id: ""
firmware_commit: ""
firmware_dirty: null
gui_version_or_commit: ""
operating_system: ""
arduino_ide_or_cli_version: ""
esp32_core_version: ""
board_target_and_menu_settings: ""
library_versions_and_sources: ""
binary_sha256: ""
build_log: ""
upload_log: ""
test_date: ""
tester: ""
protocol_and_recordings: ""
results:
  C01: NOT_TESTED
  C02: NOT_TESTED
  # Complete C03-C22 from the matrix above.
  # PASS / FAIL / NOT_TESTED / N/A (with reason)
deviations_and_follow_up: ""
```

Record the expected and observed result, board speed, mode, control ownership, relevant stimuli, run duration and the test evidence for each case. A failed or not-tested applicable requirement is not an acceptance pass. Any accepted exception must be explicit, justified and scoped to the intended use.

Before distributing a firmware build, retain the exact source revision, configuration, libraries and binary artifacts, and identify the tested PCB and GUI combination. See [Firmware overview](index.md), [Firmware changelog](changelog.md) and [Firmware troubleshooting](troubleshooting.md) for the corresponding development and release records.
