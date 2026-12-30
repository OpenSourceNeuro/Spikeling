<img align="left" src="../Documentation/Images/README/spikeling-logo.png" alt="Spikeling logo" width="160">

<h1 align="center">Spikeling Firmware</h1>
<p align="center"><strong>Embedded neuronal simulation and hardware control</strong></p>
<p align="center">Compile, flash, configure and extend the Spikeling firmware.</p>
<br clear="all">

<p align="center">
  <a href="../LICENSES/GPL-3.0-or-later.txt"><img src="https://img.shields.io/badge/firmware-GPL--3.0--or--later-586E75" alt="Firmware licence GPL-3.0-or-later"></a>
  <a href="https://www.arduino.cc/en/software"><img src="https://img.shields.io/badge/framework-Arduino-268BD2" alt="Arduino framework"></a>
  <a href="https://github.com/espressif/arduino-esp32"><img src="https://img.shields.io/badge/platform-ESP32-073642" alt="Espressif ESP32 platform"></a>
  <img src="https://img.shields.io/badge/language-C%2B%2B-B58900" alt="C++ firmware">
</p>

<p align="center">
  <a href="../">Home</a> · <a href="../Software/">Software</a> · <a href="../Hardware/">Hardware</a> · <strong>Firmware</strong> · <a href="../Documentation/">Documentation</a> · <a href="../Archives/">Archives</a> · <a href="../Distribution/">Distribution</a> · <a href="../Governance/">Governance</a>
</p>

The Spikeling firmware implements a computational model neuron on an ESP32 microcontroller. It integrates neuronal dynamics, processes physical controls and electrical or optical inputs, drives the analogue and digital outputs, and exchanges experimental data and commands with the [Spikeling Desktop GUI](../Software/).

> [!IMPORTANT]
> Choose the firmware that matches the actual PCB revision. Do not power or upload firmware to original, unremediated 5 V V2.0–V2.4 boards. V2.5 is the unmanufactured ESP32-WROOM-32 through-hole design in development with no battery circuit planned. V3.2 has a known battery-circuit defect: no battery operation; USB-only use is limited to existing units independently commissioned for that configuration. V3.3 is a separate development correction. See [hardware status and electrical restrictions](../Hardware/#hardware-status-and-electrical-restrictions). The shared desktop GUI does not imply identical firmware, electrical mappings or experimental capabilities across board generations. This page describes the source in this checkout, not a guarantee that every feature is included in a published release.

## Start here

| Objective | Resource |
| --- | --- |
| Identify your hardware | [Firmware targets](#firmware-targets) · [Hardware](../Hardware/) |
| Flash an appropriately commissioned board only | [Quickstart](#quickstart) · [Board configuration](#board-configuration) |
| Reproduce a build | [Development environment](#development-environment) · [Dependencies](#dependencies) |
| Obtain versioned editable source and notices | [Distribution](../Distribution/) · [Source delivery](#source-delivery) |
| Understand or extend the model | [V3 firmware architecture](#v3-firmware-architecture) · [Timing and integration](#timing-and-integration) |
| Develop a host interface | [Serial communication](#serial-communication) |
| Check a new firmware build | [Validation](#validation) · [Troubleshooting](#troubleshooting) |

## Firmware targets

> **V2 modernisation — functional acceptance recorded (2026-12-04):** the original V2 target completed the scheduled H7 functional checks on representative V2.2-class hardware (246 PASS, 2 N/A). See the [migration acceptance record](V2-H7-migration-acceptance.md). The separate V2.5 target has a historical [M2.5 acquisition acceptance record](V2-M2.5-acquisition-acceptance.md); the actual physical test-board revision is unconfirmed and the developing through-hole V2.5 has never been manufactured. All three firmware targets passed the reported H8d compilation regression. Neither result establishes electrical compliance or constitutes public release approval. Use the [compile-only script](compile-v2.ps1) for V2 regression; retain the [M2 electrical preflight](V2-M2-bring-up.md). Do not power or upload to original 5 V boards pending electrical remediation. The original V2.5 firmware is preserved in [Historical archives](../Documentation/Archives/Spikeling%20v2.5/Firmware/Spikeling_V2.5/). V2.5 and V3 firmware sources were unchanged by the original V2 migration.

<table align="center">
  <thead>
    <tr>
      <th align="center" width="300">Spikeling V2<br><sub>ESP32 · legacy / development</sub></th>
      <th align="center" width="300">Spikeling V3<br><sub>ESP32-S3 · USB-C</sub></th>
      <th align="center" width="300">Spikeling V4<br><sub>Future generation</sub></th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td align="center" width="300"><a href="../Hardware/Spikeling_V2/"><img src="https://img.shields.io/badge/Hardware-2.5%20development-586E75" alt="V2.5 hardware in development"></a> <a href="Spikeling_V2.5/"><img src="https://img.shields.io/badge/Firmware-V2.5-268BD2" alt="V2.5 firmware source"></a></td>
      <td align="center" width="300"><a href="../Hardware/Spikeling_V3/PCB/V3.2/"><img src="https://img.shields.io/badge/Hardware-3.2%20reference-859900" alt="V3.2 hardware reference design"></a> <a href="Spikeling_V3/"><img src="https://img.shields.io/badge/Firmware-V3-268BD2" alt="V3 firmware source"></a></td>
      <td align="center" width="300"><img src="https://img.shields.io/badge/Hardware-Pending-777777" alt="V4 hardware not yet documented"> <img src="https://img.shields.io/badge/Firmware-Pending-777777" alt="V4 firmware not yet documented"></td>
    </tr>
  </tbody>
</table>

The following describes the existing firmware-target mappings, not the final specification of the V2.5 through-hole redesign.

| | V2 — PCB v2.0–v2.4 | V2.5 — development target | V3 — PCB v3.2 |
| --- | --- | --- | --- |
| Microcontroller | ESP32-WROOM-32 | ESP32-WROOM-32 | ESP32-S3-WROOM-1 |
| Sketch | [Spikeling_V2.ino](Spikeling_V2/Spikeling_V2.ino) | [Spikeling_V2.5.ino](Spikeling_V2.5/Spikeling_V2.5.ino) | [Spikeling_V3.ino](Spikeling_V3/Spikeling_V3.ino) |
| Status | H7 functional acceptance on representative V2.2; electrical acceptance blocked | Historical M2.5 record; actual test-board revision unconfirmed; broader qualification pending | H8d compile regression; source unchanged |
| Arduino board | ESP32 Dev Module | ESP32 Dev Module | ESP32S3 Dev Module |
| USB transport | USB-to-UART, 500000 baud | USB-to-UART, 500000 baud | Native USB Serial/JTAG (hardware CDC) |
| Analogue acquisition | MCP3208, 5 V reference | MCP3208, 3.3 V reference | MCP3208 |
| Analogue output | ESP32 internal DAC | ESP32 internal DAC | External MCP4922 DAC |
| Neuron and clamp model | V3-derived; H7 functional CC/VC, STP and pharmacology checks | V3-derived; M2.5 functional CC/VC checks | Izhikevich current clamp and extended voltage-clamp and pharmacology implementations |

V4 is reserved for future hardware; no V4 firmware target is present here. The V2 entries describe development firmware and the scope of reported functional tests, not certified electrical behaviour, complete revision coverage or released builds. The original 5 V V2.0–V2.4 interfaces exceed or do not guarantee the relevant ESP32/MCP3208 logic specifications; firmware compatibility does not establish electrical compliance. See the [V2 target notes](Spikeling_V2/README.md). Do not flash V3 onto V2 hardware. Follow the M2 preflight before any development upload.


## Quickstart

1. Identify the PCB revision with power disconnected and select the target. Compile-only inspection is possible without hardware. The subsequent upload and live-test steps apply only to an existing unit independently commissioned for the intended operating configuration; the hardware restrictions above take precedence. There is no manufactured V2.5 board to flash. Functional acceptance does not waive electrical preflight.
2. Install Arduino IDE and the Espressif ESP32 board package.
3. Install the matching bundled libraries (see [Dependencies](#dependencies)).
4. Open the `.ino` file with all accompanying headers in its original sketch directory.
5. Select the correct board target, USB options and serial port (see [Board configuration](#board-configuration)).
6. Disconnect the Spikeling GUI and close any serial monitors. Click **Verify**, then **Upload**.
7. After upload, reconnect the board if necessary, launch the desktop GUI, select its serial port and explicitly connect. Verify live membrane-voltage traces and the response to a known input.

For the teaching-oriented workflow, see [Flash firmware](../Documentation/docs/quickstart/flash-firmware.md) and [First experiment](../Documentation/docs/quickstart/first-experiment.md).

## Development environment

Install the [Arduino IDE](https://www.arduino.cc/en/software). In its preferences, add the official Espressif package index under **Additional Boards Manager URLs**:

```text
https://raw.githubusercontent.com/espressif/arduino-esp32/gh-pages/package_esp32_index.json
```

<p align="center"><img src="../Documentation/Images/README/arduino-ide-preferences.png" alt="Arduino IDE Preferences window" width="650"></p>

<p align="center"><img src="../Documentation/Images/README/arduino-esp32-board-manager-url.png" alt="Additional Boards Manager URLs field" width="650"></p>

Open **Tools → Board → Boards Manager**, search for `esp32`, and install **esp32 by Espressif Systems**. See the [Espressif Arduino installation guide](https://docs.espressif.com/projects/arduino-esp32/en/latest/installing.html) for platform-specific instructions.

<p align="center"><img src="../Documentation/Images/README/arduino-esp32-board-package.png" alt="Installing the Espressif ESP32 board package" width="650"></p>

### Reproducible toolchain

Record the exact Arduino IDE or Arduino CLI version, Espressif Arduino core version, sketch commit, board menu settings and library versions used for each verified build. Do not silently update dependencies when reproducing a previous experiment.

For the documented V3 hardware CDC-on-boot configuration, [`VoltageClamp_functions.h`](Spikeling_V3/VoltageClamp_functions.h) explicitly requires ESP32 Arduino core **3.3.12** at compile time. This exact version restriction protects assumptions about the non-blocking HWCDC transmit path; it is not a minimum version recommendation. Do not remove the check or change USB mode to bypass it. A complete, independently reproduced build profile (including board options, libraries and hardware acceptance) is still required. See the [toolchain guide](../Documentation/docs/firmware/getting-source-and-toolchain.md).

## Dependencies

The repository includes the libraries used by the sketches in [`Librairies/`](Librairies/) (existing directory spelling retained). The versions below are from their bundled `library.properties` files.

The archived V2.5 column describes the legacy implementation. Both modernised V2 targets require the bundled SerialCommand Advanced 1.0.0 and MCP_ADC 0.5.1 libraries; they use the internal ESP32 DAC and self-contained noise sampler. Wi-Fi remains disabled.

| Library | Bundled version | Archived V2.5 | V3 | Purpose |
| --- | --- | --- | --- | --- |
| [SerialCommand Advanced](Librairies/Arduino-SerialCommand/) | 1.0.0 | Required | Required | Serial command parsing |
| [Gaussian](Librairies/Gaussian/) | 1.0.7 | Required | Not required | Historical noise generation; current V3 uses its own sampler |
| [MCP_ADC](Librairies/MCP_ADC/) | 0.5.1 | Required | Required | External ADC access |
| [MCP_DAC](Librairies/MCP_DAC/) | 0.5.3 | — | Required | External DAC access |
| [WebSockets](Librairies/WebSockets/) | Optional | Optional | Optional | Experimental Wi-Fi transport |
| [ArduinoJson](Librairies/ArduinoJson/) | Optional | Optional | Optional | Experimental Wi-Fi data exchange |

Copy the required individual library folders into the `libraries` subdirectory of the Arduino sketchbook (its location is shown in IDE Preferences). On a default Windows installation, this is typically `Documents/Arduino/libraries/`. Do not copy the whole `Librairies` directory as a single Arduino library. Restart the IDE if necessary. Prefer these bundled copies for repeatable builds; avoid duplicate copies of the same library, and inspect the compiler output to verify which copy was used.

Wi-Fi includes are commented out in the V3-derived main sketches. The normal desktop workflow uses serial communication; enabling Wi-Fi is a separate development task.

## Board configuration

### V2 and V2.5 — ESP32 Dev Module (M1G compiled)

Select **Tools → Board → esp32 → ESP32 Dev Module**. Use the settings appropriate to the installed ESP32 module. The USB-to-UART bridge may require the [Silicon Labs CP210x VCP driver](https://www.silabs.com/developers/usb-to-uart-bridge-vcp-drivers), depending on the host OS. Reconnect the board after installing a driver.

<p align="center"><img src="../Documentation/Images/README/arduino-select-esp32-dev-module.png" alt="Selecting ESP32 Dev Module for Spikeling V2.5" width="650"></p>

For M1G, use Arduino-ESP32 3.3.12 and FQBN `esp32:esp32:esp32` (Arduino core 1, dual core, Core Debug Level None). From the repository root:

```powershell
& .\Firmware\compile-v2.ps1
````

The compile-only script checks the installed core, uses the two bundled libraries and collects both builds' logs and memory summaries. No upload is performed. The temporary compile gate was removed after M1G; use `-VerboseCompiler` to record library resolution. See the [V2.5 notes](Spikeling_V2.5/README.md#m1g-compilation-acceptance) and [V2 notes](Spikeling_V2/README.md#m1g-compilation-acceptance).

### V3 — ESP32S3 Dev Module

Select **Tools → Board → esp32 → ESP32S3 Dev Module**. The documented configuration for the v3.2 N4 module is:

<p align="center"><img src="../Documentation/Images/README/arduino-select-esp32s3-dev-module.png" alt="Selecting ESP32S3 Dev Module for Spikeling V3" width="650"></p>

| Arduino IDE setting | Value |
| --- | --- |
| USB Mode | Hardware CDC and JTAG |
| USB CDC On Boot | Enabled |
| CPU Frequency | 240 MHz |
| Flash Frequency | 80 MHz |
| Flash Mode | QIO |
| Flash Size | 4 MB |
| PSRAM | Disabled |
| Arduino Runs On | Core 1 |

Menu wording and available options can differ with the installed ESP32 core. The V3 sketch explicitly requires a dual-core ESP32-S3 with Arduino running on core 1. Retain [`build_opt.h`](Spikeling_V3/build_opt.h) alongside the sketch: it defines USB manufacturer, product and serial branding. Native USB generally does not require a separate CP210x driver.

If uploading fails, check the cable, target and port; close other programs using the port. If needed, follow the board's BOOT/RESET procedure to enter the ROM bootloader. On native USB, the enumerated port can change when the device enters or exits the bootloader; select the new port when appropriate.

## V3 firmware architecture

The current V3 firmware is organised into focused headers around the Arduino `setup()` and `loop()` entry points. This is a modular header-based sketch, not a library with independent compilation units for each header.

| Source | Responsibility |
| --- | --- |
| [Spikeling_V3.ino](Spikeling_V3/Spikeling_V3.ino) | Startup sequence and scheduled model loop |
| [User_settings.h](Spikeling_V3/User_settings.h) | User-configurable defaults, including indicator preferences |
| [General_settings.h](Spikeling_V3/General_settings.h) | Shared model, timing and mutable runtime state |
| [Model_settings.h](Spikeling_V3/Model_settings.h) | Fixed numerical parameters, default coefficients and model limits |
| [Hardware_settings.h](Spikeling_V3/Hardware_settings.h) | GPIO and converter channel mappings, resolution and hardware constants |
| [Hardware_functions.h](Spikeling_V3/Hardware_functions.h) | Initialisation of peripherals and control filters |
| [Potentiometer_functions.h](Spikeling_V3/Potentiometer_functions.h) | Physical potentiometer filtering and control selection |
| [Indicator_functions.h](Spikeling_V3/Indicator_functions.h) | LED, buzzer and physical toggle controls |
| [Izhikevich_parameters.h](Spikeling_V3/Izhikevich_parameters.h) | Built-in neuronal parameter sets |
| [Core_functions.h](Spikeling_V3/Core_functions.h) | Shared input processing, synaptic currents and neuronal outputs |
| [Clamp_functions.h](Spikeling_V3/Clamp_functions.h) | Current injection, clamp mode integration and external Current-In handling |
| [VoltageClamp_functions.h](Spikeling_V3/VoltageClamp_functions.h) | Voltage-clamp solvers, state and diagnostic support |
| [STP_functions.h](Spikeling_V3/STP_functions.h) | Event-driven short-term synaptic plasticity |
| [Pharmacology_functions.h](Spikeling_V3/Pharmacology_functions.h) | Intrinsic and synaptic pharmacological models, including probabilistic release |
| [Stimulus_functions.h](Spikeling_V3/Stimulus_functions.h) | Physical and GUI-driven stimulus generation |
| [Timing_functions.h](Spikeling_V3/Timing_functions.h) | Reference-cadence filter coefficient scaling |
| [Serial_functions.h](Spikeling_V3/Serial_functions.h) | Host commands, configuration and queries |
| [Telemetry_protocol.h](Spikeling_V3/Telemetry_protocol.h) | Binary sample layout and quantisation |
| [Telemetry_functions.h](Spikeling_V3/Telemetry_functions.h) | Binary samples and optional diagnostic streams |
| [WiFi_functions.h](Spikeling_V3/WiFi_functions.h) | Optional Wi-Fi implementation, disabled in the main sketch |

### Main model loop

At each scheduled update, the firmware processes serial commands, reads and conditions physical inputs, updates the two synapses and optional pharmacological state, produces stimulus outputs, resolves the injected currents or clamp command, advances the selected neuronal model, updates output signals and transmits telemetry.

The archived V2.5 sketch has its earlier header organisation and PI-based voltage-clamp implementation. The new V2 and V2.5 source trees inherit the V3 architecture, with adapted GPIO, analogue I/O, indicators and UART. The original V2 target additionally includes the H2 mode selector/Charlieplex integration, H5 fixed-nominal-zero Current-In lifecycle and H6/H7 optical tuning. See the separate target acceptance records above. The numerical solver algorithms were not changed by these V2-specific corrections.

## Neuronal models and experimental capabilities

The baseline current-clamp model follows Izhikevich's spiking-neuron formalism: the membrane-voltage variable `v` and recovery variable `u` evolve with injected current; a threshold crossing produces a spike event and a reset of the model state. The physical board maps the computed quantities to electrical outputs and indicators.

- **Current clamp (CC):** physical or GUI-controlled injection, optical input, noise, external current commands and two synaptic inputs influence the model dynamics.
- **Voltage clamp (VC):** V3 provides separate passive and active clamp calculations, configurable membrane/access parameters, voltage commands and current limits. This is a simulated clamp experiment, not a biological feedback amplifier.
- **Short-term plasticity:** independent synaptic state can modify event-dependent gain for facilitation or depression.
- **Pharmacology and probabilistic release:** additional intrinsic and synaptic models support controlled perturbations and stochastic release experiments. These are numerical representations, not direct biochemical measurements.
- **Stimulus generation:** physical controls or host commands drive optical and electrical stimulus outputs, with trigger markers for experiment alignment.

These capabilities describe the V3 development source. Their presence does not establish parity with V2, inclusion in stable GUI releases, or complete scientific validation of every model parameter. See the original [Spikeling publication](https://doi.org/10.1371/journal.pbio.2006760) and the [Izhikevich model paper](https://doi.org/10.1109/TNN.2003.820440) for scientific provenance.

## Timing and integration

Two independent clocks must be distinguished:

| Quantity | V3 source default | Meaning |
| --- | --- | --- |
| Numerical integration interval | `neuron_config::dt_ms = 0.1 ms` | Model time advanced per numerical step |
| Scheduled wall-clock interval | `timing.step_us = 2000 µs` | Requested time between firmware updates |
| Nominal wall-clock update rate | 500 updates/s | Reciprocal of the scheduled period, not a measured rate |
| Nominal model-time progression | 50 ms of model time per wall-clock second | Default ratio, assuming every scheduled step executes |

The host `DT` command changes the **wall-clock interval**, not the integration interval. The V3 parser accepts integer values from 200 to 1,000,000 µs, consistent with the GUI minimum of 200 µs. The normal board-speed ceiling remains ×0.2 (500 µs nominal). Acceptance of a 200 µs command is not evidence that the firmware can sustain 5,000 updates/s in all experimental modes; verify actual timing and telemetry integrity before exposing faster settings.

Current clamp retains its scheduled cadence, whereas voltage clamp re-anchors overdue periods rather than replaying bursts of delayed input samples. `Timing_functions.h` scales selected filter coefficients with the relevant wall-clock or model-time interval to preserve nominal time constants. Measure realised update rate, scheduling overruns and transport behaviour when assessing timing-sensitive experiments.

## Serial communication

The normal V3 workflow combines host-to-board text commands and board-to-host framed binary telemetry. `BaudRate = 500000` is the serial API setting; native USB CDC does not use that value as a physical UART line speed. The archived V2.5 USB-to-UART implementation is a different transport. The new V2 targets use capacity-checked UART0 at 500000 baud and require independent throughput validation.

### Command interface

The authoritative registry is [Serial_functions.h](Spikeling_V3/Serial_functions.h). Representative V3 commands include:

| Command | Purpose |
| --- | --- |
| `CON` | Connection initialisation |
| `DT` | Set requested wall-clock update period (µs) |
| `NEU` / `NE` | Select a preset / configure custom neuron parameters |
| `PC1` / `PC0` | Enable host patch override / return to physical control |
| `VCM`, `VCMD`, `VCA` | Clamp mode, absolute voltage command and active clamp selection |
| `VCINFO`, `VCSTRM` | Explicit clamp information query and extended telemetry opt-in |
| `STP1` / `STP2` | Independent synaptic plasticity mode selection |
| `PH`, `PHS`, `PHQ` | Pharmacology control, status and audit requests |
| `NOA`, `NO0` | Set GUI noise amplitude / return to physical knob control |
| `LED1` / `LED0`, `BZ1` / `BZ0` | Enable or disable indicator outputs |

This is a command index, not a complete command syntax specification. Check each handler for argument count, units, accepted ranges, response type and mode restrictions. Do not inject ad hoc queries while the desktop GUI owns the serial connection. Maintain compatibility with the corresponding [GUI protocol decoder](../Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/hardware/protocol.py).

### Binary sample format (V3)

| Frame | Header (hex) | Payload | Total size |
| --- | --- | --- | --- |
| Legacy sample | `AA 55` | 8 signed 16-bit fields | 18 bytes |
| Extended VC sample | `AA 56` | Legacy fields + applied voltage command | 20 bytes |

Fields are transmitted in the following order, as little-endian signed 16-bit integers on the ESP32-S3:

| Field | Interpretation | Decode |
| --- | --- | --- |
| `v_q` | Displayed membrane voltage | / 100 → mV |
| `stim_state` | Signed stimulus state | Unscaled |
| `Itot_q` | Total injected CC current or recorded VC clamp current | / 100 → mode-dependent current units |
| `syn1_vm_q` | Synapse 1 presynaptic voltage | / 100 → mV |
| `Isyn1_q` | Synapse 1 current | / 100 → mode-dependent current units |
| `syn2_vm_q` | Synapse 2 presynaptic voltage | / 100 → mV |
| `Isyn2_q` | Synapse 2 current | / 100 → mode-dependent current units |
| `trigger_q` | Stimulus trigger marker | Unscaled |
| Optional voltage command | Applied Vcmd in extended VC frames only | / 100 → mV |

CC currents retain legacy model units; VC current channels use nA. Neither should be interpreted as a directly measured biological current. Quantisation resolution is not the accuracy of the physical ADC or DAC.

The extended frame is enabled by the host and applies in voltage clamp. The V3 firmware also implements separate VC1/VC2 ASCII diagnostic streams and explicit status/audit responses. These are development interfaces with mode and stream-ownership restrictions, not interchangeable with the normal binary stream. Some native USB paths drop telemetry rather than block the model loop if transmission fails. A host must therefore not assume every model step produces a received sample.

Consult [Telemetry_protocol.h](Spikeling_V3/Telemetry_protocol.h), [Telemetry_functions.h](Spikeling_V3/Telemetry_functions.h) and the GUI decoder before modifying the wire format.

## Customisation

| Intended change | Starting point |
| --- | --- |
| User-facing indicator preferences | `User_settings.h` |
| Neuron presets | `Izhikevich_parameters.h` |
| Fixed numerical ranges and default coefficients | `Model_settings.h` |
| Startup defaults and shared runtime state | `General_settings.h` |
| Pin assignments and converters for a different PCB | `Hardware_settings.h` |
| Model or control behaviour | Corresponding functional header |
| Host command or sample format | `Serial_functions.h`, telemetry headers and GUI decoder |

Prefer GUI overrides for ordinary experiments. Modify firmware only when developing a model, changing a hardware mapping or testing behaviour that cannot be controlled from the application. Keep hardware, numerical defaults and mutable runtime state separate; document changes to units, timing and calibration assumptions. Never treat model voltage limits as connector electrical ratings.

## Validation

A successful compilation is necessary but not sufficient. The following live validation applies only to existing hardware independently commissioned for the intended configuration, subject to the restrictions at the top of this page. For each board revision and firmware build:

1. Record the firmware commit, PCB revision, toolchain, board menu settings and GUI version.
2. Compile and upload using the matching target; verify USB enumeration, GUI connection and disconnection.
3. Check baseline neuron activity and physical LED/buzzer controls.
4. Check positive, negative and neutral current inputs, photodiode response, both synaptic inputs and stimulus outputs within documented electrical limits.
5. Check GUI overrides and return to physical control, custom stimuli, trigger alignment and recording.
6. Where supported, test CC/VC transitions, voltage-step polarity, sustained clamp commands, short-term plasticity, probabilistic release and pharmacological controls.
7. Exercise repeated connections, mode changes and timing settings; inspect telemetry continuity and compare recordings with expected model behaviour.

Report the observed results and any deviations. Do not report a scientific validation pass solely from the firmware compiling or the GUI showing plausible traces. The repository's current GitHub Actions build workflow targets desktop packaging; this README does not claim an automated firmware compilation matrix.

## Troubleshooting

The following powered troubleshooting checks apply only to appropriately commissioned existing hardware; do not circumvent the electrical or battery restrictions.

| Symptom | Checks |
| --- | --- |
| No serial port | Data-capable USB cable; driver for V2; native USB settings for V3; OS serial permissions |
| Header/library missing | Install the exact bundled library; check sketchbook location and duplicate library copies |
| Board-target or core error | Select the correct ESP32 family; check dual-core/Core 1 requirements for V3 |
| Upload stalls | Close GUI/serial monitors; reselect port; use the board's bootloader procedure |
| Upload succeeds but no GUI data | Verify firmware/PCB match, USB CDC on boot, correct port and compatible GUI; disconnect and reconnect |
| Unexpected model or clamp behaviour | Check current mode, active host overrides, input zero/neutral state, stimulus and neuron parameters |
| Timing or recording gaps | Compare requested and realised cadence, serial transport health and host decoding; repeat at a slower update rate |

If troubleshooting requires electrical measurements, use the revision-specific schematic and [hardware documentation](../Hardware/). Do not connect unverified external voltages or attach the board to living subjects.

## Contributing

Keep changes specific to the relevant hardware target. Preserve the distinction between physical signals, simulated variables and host protocol units. When reporting an issue or submitting a change, include the PCB revision, firmware commit, GUI version, ESP32 core and libraries, reproduction procedure, expected and observed behaviour, and relevant recordings or diagnostic output. Changes to command semantics or packet formats should include corresponding GUI changes and compatibility tests.

See the [repository](../), [Software](../Software/), [Hardware](../Hardware/) and [Documentation](../Documentation/) for related development resources.

## Licence and attribution

Spikeling firmware is distributed under **GPL-3.0-or-later**; see [licence text](../LICENSES/GPL-3.0-or-later.txt) and individual source notices. Bundled third-party libraries retain their own licences and attribution. Hardware design files are licensed separately under CERN-OHL-S-2.0.

Principal developer: Maxime J. Y. Zimmermann. Spikeling originated in the collaborative Baden Lab project initiated by Tom Baden. See [authors and contributors](../Governance/AUTHORS.md), [project provenance](../Governance/PROVENANCE.md) and applicable source headers for attribution.

Original rights-cleared documentation prose is licensed under [CC BY-SA 4.0](../LICENSES/CC-BY-SA-4.0.txt); design files, software, firmware and third-party materials retain their own terms. See the [repository licensing policy](../Governance/LICENSING.md).


## Source delivery

The [source inventory and recipient notices](Source-Release-Notices/) identify the versioned editable source. Obtain the named source-only packet from [Distribution](../Distribution/); it is not a new binary or board-release approval. Consult [delivery obligations](../Governance/REDISTRIBUTION.md) for object code, linked libraries and pre-flashed boards.

V2.5 is the through-hole design in development. It has never been manufactured, sold or used and will have no battery circuit. The archived V2.5 firmware is an earlier development snapshot. V3.2 is a documented reference design with a known battery-circuit defect. V3.3 is a separate development effort to correct that circuit.
