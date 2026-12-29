# Getting source and toolchain

!!! note "Hardware development status"
    V2.5 is the developing through-hole design, without battery circuitry in its intended configuration; it has never been produced, sold or used. Archived V2.5 firmware is an earlier development snapshot, not field recovery firmware. V3.2 is the existing documented design with a known battery-circuit defect; V3.3 is the in-development correction. Earlier qualification records apply only to their exact tested configurations. No fabrication, deployment or OSHWA certification is implied.

This page establishes a reproducible build environment for Spikeling firmware. For upload and first-run verification, continue to [Build and flash](build-and-flash.md). If you only need to operate an already programmed board, use the [Quickstart](../quickstart/index.md) instead.

The reference for this page is the development source at commit `d0414d929ed159027a60d3016fe23f8c4a1a94f5`. A source requirement is not by itself a complete tested toolchain profile or a released firmware version.

!!! warning "V2 modernisation — functional acceptance is not electrical approval"
    Original V2.0–V2.4 firmware (`Firmware/Spikeling_V2/`) completed [H7 functional acceptance](https://github.com/OpenSourceNeuro/Spikeling/blob/main/Firmware/V2-H7-migration-acceptance.md) on representative V2.2-class hardware (246 PASS, 2 N/A, maintainer-reported). The developing V2.5 firmware (`Firmware/Spikeling_V2.5/`) has separate [M2.5 acquisition acceptance](https://github.com/OpenSourceNeuro/Spikeling/blob/main/Firmware/V2-M2.5-acquisition-acceptance.md); the original V2 corrections do not apply to it. Both targets remain development candidates, not public release approval. The original 5 V V2 interfaces remain outside guaranteed logic specifications; the proposed retrofit was cancelled, not completed. Do not power or upload to unremediated original 5 V boards. Follow the [M2 electrical preflight](https://github.com/OpenSourceNeuro/Spikeling/blob/main/Firmware/V2-M2-bring-up.md), retain board-matched recovery firmware and do not infer electrical compliance from successful tests. The original V2.5 sketch remains [archived unchanged](https://github.com/OpenSourceNeuro/Spikeling/tree/f98a4a098eeba516d5341a1c98c3f46869088215/Documentation/Archives/Spikeling%20v2.5/Firmware/Spikeling_V2.5).

## Obtain the source

Clone the [Spikeling repository](https://github.com/OpenSourceNeuro/Spikeling), or download the source archive associated with the desired release or commit. Keep the complete firmware tree together, including the bundled libraries and individual sketch directories.

```powershell
git clone https://github.com/OpenSourceNeuro/Spikeling.git
cd Spikeling
git rev-parse HEAD
git status --short
```

For an existing checkout, record the current commit and any local modifications rather than cloning it again or resetting the working tree. A branch name alone does not uniquely identify a build. To reproduce a historical build, use a separate checkout at the recorded commit, preserving any ongoing work.

| Physical PCB | Sketch directory | Arduino board target |
| --- | --- | --- |
| V2.0–V2.4 (H7 functional acceptance; electrical gate unresolved) | [`Firmware/Spikeling_V2/`](https://github.com/OpenSourceNeuro/Spikeling/tree/main/Firmware/Spikeling_V2) | ESP32 Dev Module |
| V2.5 (M2.5 acquisition acceptance) | [`Firmware/Spikeling_V2.5/`](https://github.com/OpenSourceNeuro/Spikeling/tree/main/Firmware/Spikeling_V2.5) | ESP32 Dev Module |
| Archived V2.5 | [Original sketch](https://github.com/OpenSourceNeuro/Spikeling/tree/f98a4a098eeba516d5341a1c98c3f46869088215/Documentation/Archives/Spikeling%20v2.5/Firmware/Spikeling_V2.5) | ESP32 Dev Module |
| V3.2 | [`Firmware/Spikeling_V3/`](https://github.com/OpenSourceNeuro/Spikeling/tree/d0414d929ed159027a60d3016fe23f8c4a1a94f5/Firmware/Spikeling_V3) | ESP32S3 Dev Module |

Read the PCB revision marking first; see [Revisions](../hardware/revisions.md). V4 is not a build target in this checkout. Archived revisions may require different source and toolchain versions.

## Arduino IDE vs PlatformIO

The supported documentation route uses [Arduino IDE](https://www.arduino.cc/en/software) with the Espressif Arduino-ESP32 board package. Arduino CLI can reproduce this environment with an explicitly recorded board configuration. PlatformIO is an alternative development environment, not an independently validated Spikeling build profile; the audited checkout does not provide a maintained PlatformIO project for these sketches.

| Environment | Use |
| --- | --- |
| Arduino IDE | Recommended first build and interactive upload |
| Arduino CLI | Scriptable compilation, build metadata and eventual CI checks |
| PlatformIO | Advanced porting work; reproduce the core, libraries, flags and board settings explicitly |

### Install the ESP32 board package

1. Install Arduino IDE and open **File > Preferences** (the menu location can vary by operating system).
2. Add the official Espressif package index to **Additional Boards Manager URLs**:

    ```text
    https://raw.githubusercontent.com/espressif/arduino-esp32/gh-pages/package_esp32_index.json
    ```

3. Open Boards Manager and search for `esp32 by Espressif Systems`.
4. For the documented V3 hardware CDC build, select version **3.3.12** explicitly rather than automatically installing the newest core.
5. For archived V2.5 development-source comparison, use only the toolchain recorded for the specific historical snapshot. No separate verified version matrix or deployed-device recovery route is established here.

Refer to the [Espressif Arduino installation guide](https://docs.espressif.com/projects/arduino-esp32/en/latest/installing.html) for host-specific installation details.

### V3 core version constraint

!!! important "Hardware CDC builds require core 3.3.12 at the audited revision"
    `VoltageClamp_functions.h` contains a preprocessor version check under the hardware USB CDC-on-boot configuration. A different Arduino-ESP32 version triggers `#error "Guarded USB transport requires ESP32 Arduino core 3.3.12"`. This is an exact source-level restriction, not a minimum version recommendation.

The guarded HWCDC path depends on the core's USB transmit implementation. In particular, firmware configures a zero transmit timeout and preallocates a 4096-byte transmit buffer before `Serial.begin()`. Normal samples attempt one write without a capacity precheck, preserving the HWCDC recovery path; optional status frames can be skipped if reported capacity is insufficient. Neither path retries fragments or flushes the driver. A complete write return is not proof of host receipt. Removing the version check, selecting another USB mode, or upgrading the core to bypass this check is not an equivalent verified build. Audit the transport implementation and repeat disconnect, reconnect, sustained CC/VC and telemetry integrity tests before changing the supported core.

### V3.2 board settings

The main sketch documents these settings for the ESP32-S3-WROOM-1-N4 assembly. The board menu wording may vary by core version.

| Arduino IDE setting | Reference configuration |
| --- | --- |
| Board | ESP32S3 Dev Module |
| USB Mode | Hardware CDC and JTAG |
| USB CDC On Boot | Enabled |
| CPU Frequency | 240 MHz |
| Flash Frequency | 80 MHz |
| Flash Mode | QIO (80 MHz) |
| Flash Size | 4 MB |
| PSRAM | Disabled |
| Arduino Runs On | Core 1 |
| Processor configuration | Dual core |

The sketch explicitly rejects disabled USB CDC on boot and a single-core configuration or Arduino running on a core other than core 1. Do not remove these compile-time checks to get a successful build. Confirm the installed module and record all other relevant menu settings, including partition scheme, rather than inventing defaults for settings not specified by the source.

Keep `build_opt.h` in the original V3 sketch directory. It defines the USB manufacturer (`Open Source Neuro`), product (`Spikeling`) and serial macro (`__MAC__`). Preserve its escaping and verify the actual USB descriptors if diagnosing enumeration; descriptor text alone does not identify a firmware version.

### V2 and V2.5 board settings

Select **ESP32 Dev Module**, not the ESP32-S3 target. Both modernised V2 targets use an ESP32-WROOM-32 with a USB-to-UART bridge. Use Arduino-ESP32 3.3.12, dual core, Arduino core 1 and Core Debug Level None for the accepted compile configuration. Use the actual installed module's flash and board configuration; do not copy the V3 native USB or PSRAM settings. For board-specific compile-only commands and binary provenance, see [Build and flash](build-and-flash.md).

## ESP32‑S3 drivers

| | V2.5 | V3.2 |
| --- | --- | --- |
| USB connector | Mini-USB | USB-C |
| Transport | CP210x USB-to-UART | Native USB Serial/JTAG (hardware CDC) |
| Serial API parameter | 500000 baud | 500000; not a physical UART line speed |
| Host driver | CP210x driver if needed | Generally native OS support; check OS permissions and enumeration |

For V3.2, a missing port does not normally indicate a missing CP210x driver. Use a known-good data cable, verify native USB settings, and check the port before and after connecting the board. The bootloader and application can enumerate differently. On Linux, check serial device permissions under the distribution's normal rules; avoid broad permissions changes or running the GUI as root as a workaround.

See [Hardware setup](../quickstart/hardware-setup.md) for identifying ports on Windows, macOS and Linux, and [Firmware troubleshooting](troubleshooting.md) for build and runtime diagnosis.

## Dependencies

The repository intentionally uses the existing directory spelling [`Firmware/Librairies/`](https://github.com/OpenSourceNeuro/Spikeling/tree/d0414d929ed159027a60d3016fe23f8c4a1a94f5/Firmware/Librairies). The version labels below were read from each bundled `library.properties` file at the audited commit; the checkout itself identifies the precise library source content.

The dependency table applies to the archived V2.5 and current V3 implementations. The modernised V2 targets use the bundled MCP_ADC and SerialCommand Advanced libraries; the internal DAC and noise sampler require neither MCP_DAC nor Gaussian.

| Directory | Library | Version | Archived V2.5 | V3 | Purpose |
| --- | --- | --- | --- | --- | --- |
| `Arduino-SerialCommand` | SerialCommand Advanced | 1.0.0 | Required | Required | Text command parsing |
| `Gaussian` | Gaussian | 1.0.7 | Required | Not required | Legacy V2.5 noise generation |
| `MCP_ADC` | MCP_ADC | 0.5.1 | Required | Required | MCP3208 ADC access |
| `MCP_DAC` | MCP_DAC | 0.5.3 | Not required | Required | MCP4922 DAC access |
| `ArduinoJson` | ArduinoJson | 7.4.2 | Optional | Optional | Experimental Wi-Fi data exchange |
| `WebSockets` | WebSockets | 2.7.2 | Optional | Optional | Experimental Wi-Fi transport |

V3 uses its self-contained `Noise_functions.h` sampler; do not install Gaussian merely to satisfy the older V3 instructions. Older V3 commits did use the bundled Gaussian library. The [V3 developer reference](https://github.com/OpenSourceNeuro/Spikeling/blob/d0414d929ed159027a60d3016fe23f8c4a1a94f5/Firmware/Spikeling_V3/README.md) takes precedence over the historical general firmware README. The core supplies Arduino, SPI and ESP32 platform headers. Do not install unrelated libraries with the same header names. The main sketches currently comment out Wi-Fi includes and service calls, so the two optional libraries are not dependencies of the ordinary serial build. Enabling Wi-Fi requires a separate integration and acceptance exercise.

### Install the bundled libraries

In Arduino IDE Preferences, identify the sketchbook location. Copy each required library directory individually into its `libraries` subdirectory (not the enclosing `Librairies` folder). For example, on Windows, if your sketchbook is the default `Documents/Arduino`:

```powershell
$source = Join-Path (Get-Location) 'Firmware/Librairies'
$destination = Join-Path $HOME 'Documents/Arduino/libraries'
New-Item -ItemType Directory -Force $destination | Out-Null
# V3.2 (current V3 firmware)
$required = 'Arduino-SerialCommand', 'MCP_ADC', 'MCP_DAC'
# For archived V2.5 instead, use:
# $required = 'Arduino-SerialCommand', 'Gaussian', 'MCP_ADC'
foreach ($name in $required) {
    $target = Join-Path $destination $name
    if (Test-Path $target) {
        Write-Warning "Existing library: $target. Compare or back up before replacing."
    } else {
        Copy-Item (Join-Path $source $name) $destination -Recurse
    }
}
```

Run this from the repository root and adapt the sketchbook path to your actual IDE configuration. The example installs the V3 set; select the alternative list for archived V2.5 (or install the union if maintaining both implementations); existing directories are deliberately not overwritten. Check duplicate library copies under other names as well. Restart the IDE if necessary, open the correct `.ino` from its original directory, and enable verbose compilation output to confirm the actual selected libraries and core paths. A matching version label does not guarantee matching source content.

### Arduino CLI workflow

Arduino CLI is optional. Configure a separate environment for repeatable builds if you wish to avoid changing your interactive IDE setup. With the official Espressif package index configured, the following commands illustrate installing the pinned V3 core and inspecting the available targets and menus:

```powershell
arduino-cli version
arduino-cli core update-index
arduino-cli core install esp32:esp32@3.3.12
arduino-cli core list
arduino-cli board details --fqbn esp32:esp32:esp32s3
arduino-cli lib list
```

Use the installed CLI's configuration to select the intended sketchbook and package index; install or point to the bundled libraries as described above. The bare board identifier is not a complete build profile. Record and explicitly pass the board options corresponding to the V3 settings above when constructing a compile or upload command. Inspect the resolved options with `arduino-cli board details`; do not assume menu option keys from a different core version. The CLI route has not been independently compiled or uploaded for this documentation pass.

## Reproducible build record

Keep a record alongside each accepted firmware binary or experimental dataset. Example fields (fill with actual values, not assumed defaults):

```yaml
pcb_revision: "3.2"
firmware_commit: "<full commit hash>"
working_tree_changes: "<clean or archived diff>"
arduino_ide_or_cli_version: "<observed version>"
esp32_core_version: "3.3.12"
board_fqbn_and_options: "<complete resolved configuration>"
partition_scheme: "<selected scheme>"
library_source_commit: "<full commit hash>"
library_resolution_log: "<compiler log filename>"
binary_sha256: "<hash of the actual firmware binary>"
gui_version_or_commit: "<tested GUI version>"
compile_upload_acceptance: "<observed results>"
```

Capture compiler output, actual build options, artifacts and checksums; retain any local source changes and identify the physical board used for acceptance. A source-based version pin, successful compilation, successful flashing and functional acceptance are four distinct levels of evidence. Neither an IDE screenshot nor a compilation log alone establishes timing or scientific validity.

Continue to [Build and flash](build-and-flash.md) for the upload and verification sequence. See [Firmware overview](index.md) for architecture, [Configuration](configuration.md) for numerical and runtime settings, and the [firmware repository README](https://github.com/OpenSourceNeuro/Spikeling/tree/d0414d929ed159027a60d3016fe23f8c4a1a94f5/Firmware) for source entry points and licence notices.
