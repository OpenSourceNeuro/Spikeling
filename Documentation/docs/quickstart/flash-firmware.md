# Flash firmware

Firmware runs the neuronal model and controls the physical Spikeling board. This guide explains how to compile and upload the matching firmware using the Arduino IDE, then verify that the board communicates with the Spikeling Desktop GUI.

!!! tip "Already have a working board?"
    Firmware flashing is optional. If your board already communicates with a compatible GUI, proceed to the [first experiment](first-experiment.md). You do not need Arduino IDE to run the packaged desktop application or Neuron Emulator.

## Applicability and prerequisites

This procedure covers the archived V2.5 firmware and Spikeling V3 (PCB v3.2); the new V2 targets are compiled development builds, not covered by this routine upload procedure. It describes the firmware source reviewed at [commit `b8657ae`](https://github.com/OpenSourceNeuro/Spikeling/tree/b8657ae6f069321f6cc683c34aa8d6272b151798/Firmware), not a guarantee that all development features are in a stable release.

Flash firmware when commissioning an unprogrammed board, deliberately updating to a compatible firmware revision, or testing a source change. Do not reflash a board simply because its USB cable, driver or serial port is not working.

Before starting, obtain the assembled board, a known-good USB data cable, Arduino IDE, the matching firmware source and libraries, and a compatible desktop application for verification. Save any open recordings, record the currently working firmware version or source commit, and retain a known-good source and build configuration for recovery.

!!! warning "Use the correct firmware"
    The PCB silkscreen and fitted microcontroller determine which firmware to use. USB connector shape is only a clue. V2 and V3 use different pin mappings and output circuitry. Do not upload a V3 sketch to V2 hardware. Disconnect external signal connections before uploading. Never connect Spikeling to living subjects or biological preparations.

!!! warning "V2 modernisation — functional acceptance is not electrical approval"
    Original V2.0–V2.4 firmware (`Firmware/Spikeling_V2/`) completed [H7 functional acceptance](https://github.com/OpenSourceNeuro/Spikeling/blob/dev_max/Firmware/V2-H7-migration-acceptance.md) on representative V2.2-class hardware (246 PASS, 2 N/A, maintainer-reported). Genuine V2.5 (`Firmware/Spikeling_V2.5/`) has separate [M2.5 acquisition acceptance](https://github.com/OpenSourceNeuro/Spikeling/blob/dev_max/Firmware/V2-M2.5-acquisition-acceptance.md); the original V2 corrections do not apply to it. Both targets remain development candidates, not public release approval. The original 5 V V2 interfaces remain outside guaranteed logic specifications; the proposed retrofit was cancelled, not completed. Do not power or upload to unremediated original 5 V boards. Follow the [M2 electrical preflight](https://github.com/OpenSourceNeuro/Spikeling/blob/dev_max/Firmware/V2-M2-bring-up.md), retain board-matched recovery firmware and do not infer electrical compliance from successful tests. The original V2.5 sketch remains [archived unchanged](https://github.com/OpenSourceNeuro/Spikeling/tree/f98a4a098eeba516d5341a1c98c3f46869088215/Documentation/Archives/Spikeling%20v2.5/Firmware/Spikeling_V2.5).

## Board families and USB differences

| | Archived Spikeling V2.5 | Spikeling V3 |
| --- | --- | --- |
| PCB revision | v2.5 | v3.2 |
| Controller | ESP32-WROOM-32 family | ESP32-S3-WROOM-1-N4 |
| USB connector | Mini-USB | USB-C |
| Communication | CP210x USB-to-UART bridge | Native USB Serial/JTAG |
| Arduino target | ESP32 Dev Module | ESP32S3 Dev Module |
| Sketch | Archived `Spikeling_V2.5.ino` | `Spikeling_V3.ino` |

V4 is reserved for future hardware. No V4 firmware target is available in the reviewed source. For earlier revisions, identify the board using the [hardware revision guide](../hardware/revisions.md). The modernised original V2 target is `Firmware/Spikeling_V2/`; genuine V2.5 uses `Firmware/Spikeling_V2.5/`. The table above describes archived V2.5 recovery and V3, not the modernised V2 upload workflow. See [Build and flash](../firmware/build-and-flash.md) for target-specific compile-only instructions and the unresolved electrical gate.

## Step 1 — Install CP210x driver (v2.x only)

V2 uses a CP210x USB-to-UART bridge. If the operating system does not already recognise it, install the appropriate [Silicon Labs CP210x VCP driver](https://www.silabs.com/developers/usb-to-uart-bridge-vcp-drivers) for your operating system. Reconnect the board and confirm that a serial port appears.

V3 uses native USB. It normally does not require a CP210x driver. Follow [Hardware setup](hardware-setup.md) to identify the serial port and resolve cable or permission issues before continuing.

## Step 2 — Install Arduino IDE

Download Arduino IDE from the [official Arduino software page](https://www.arduino.cc/en/software). Install it using the instructions for your operating system.

Obtain the Spikeling repository from [GitHub](https://github.com/OpenSourceNeuro/Spikeling). For a reproducible build, select a known source revision instead of silently tracking the latest development changes. If downloading a source ZIP, extract the complete archive before opening the sketch. Keep a separate copy of your known-good source.

## Step 3 — Install the ESP32 add-on (Espressif Arduino core)

1. Open Arduino IDE Preferences (the menu location depends on your operating system and IDE version).

    <figure markdown="span">
      ![Arduino IDE Preferences menu](../assets/images/Arduino01.png){ loading=lazy }
      <figcaption>Arduino IDE Preferences. Menu appearance may differ in newer versions.</figcaption>
    </figure>

2. Add the official Espressif package index to **Additional Boards Manager URLs**, retaining any existing URLs.

    ```text
    https://raw.githubusercontent.com/espressif/arduino-esp32/gh-pages/package_esp32_index.json
    ```

    <figure markdown="span">
      ![Additional Boards Manager URLs field](../assets/images/Arduino02.png){ loading=lazy }
      <figcaption>Espressif package index configuration.</figcaption>
    </figure>

3. Confirm the preferences. Open **Tools → Board → Boards Manager**, search for `esp32` and install **esp32 by Espressif Systems**. If reproducing a known build, select its recorded core version rather than automatically upgrading.

    <figure markdown="span">
      ![Espressif ESP32 package in Boards Manager](../assets/images/Arduino03.png){ loading=lazy }
      <figcaption>ESP32 board package selection. The screenshot is illustrative, not a pinned core version.</figcaption>
    </figure>

Consult the [official Arduino-ESP32 installation guide](https://docs.espressif.com/projects/arduino-esp32/en/latest/installing.html) for platform-specific details.

!!! note "Toolchain reproducibility"
    The repository does not yet specify a complete, independently validated firmware toolchain lock. The V3 telemetry source refers to Arduino-ESP32 core 3.3.12, but that reference alone does not establish a minimum version or a verified build profile. Record the exact core and IDE versions used in your successful build.

## Step 4 — Select the correct board target (FQBN)

Open the appropriate sketch (see Step 6) before finalising the settings, since Arduino IDE may remember board options separately for each sketch.

=== "Archived V2.5 — PCB v2.5"

    Select **Tools → Board → esp32 → ESP32 Dev Module**.

    <figure markdown="span">
      ![ESP32 Dev Module selected in Arduino IDE](../assets/images/Arduino04.png){ loading=lazy }
      <figcaption>Board target for Spikeling V2.5.</figcaption>
    </figure>

    Use flash and processor settings appropriate to the actual ESP32 module and the known-good firmware build profile. Do not copy the ESP32-S3 options below into this target. V2 uses the CP210x bridge, not native USB CDC.

=== "Spikeling V3 — PCB v3.2"

    Select **Tools → Board → esp32 → ESP32S3 Dev Module**.

    <figure markdown="span">
      ![ESP32S3 Dev Module selected in Arduino IDE](../assets/images/Arduino05.png){ loading=lazy }
      <figcaption>Board target for Spikeling V3. Menu appearance may differ with the installed core.</figcaption>
    </figure>

    The documented configuration for the v3.2 N4 module is:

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

    Menu names and available options may differ between core versions. Check the installed module and preserve the compatible partition and remaining settings of your known-good build. The V3 sketch explicitly requires two CPU cores and Arduino running on core 1. Keep `build_opt.h` beside the sketch: it defines the USB manufacturer, product and serial branding.

## Step 5 — Install required Arduino libraries

Use the copies supplied in `Firmware/Librairies/` (the existing repository spelling is intentional). They provide a more reproducible starting point than installing arbitrary latest library versions.

The V2.5 column refers only to the archived sketch. Dependencies for the new V2 targets will be finalised during adaptation.

| Library folder | Bundled version | Archived V2.5 | Current V3 | Purpose |
| --- | --- | --- | --- | --- |
| `Arduino-SerialCommand` | 1.0.0 | Required | Required | Serial command parsing |
| `Gaussian` | 1.0.7 | Required | Not required | Historical noise generation; current V3 uses its own sampler |
| `MCP_ADC` | 0.5.1 | Required | Required | MCP3208 ADC communication |
| `MCP_DAC` | 0.5.3 | Not required | Required | MCP4922 DAC communication |

`ArduinoJson` and `WebSockets` are optional dependencies for experimental Wi-Fi functionality. Wi-Fi is disabled in both reviewed main sketches and these libraries are not required for the ordinary serial workflow. SPI is supplied by the ESP32 Arduino platform.

### Manual library installation

1. In IDE Preferences, locate the **Sketchbook location**.
2. Create its `libraries` subdirectory if it does not already exist.
3. Copy the required individual library folders from `Firmware/Librairies/` into that subdirectory, preserving their internal files and structure.
4. Restart Arduino IDE if the libraries are not detected.

For a default Windows sketchbook, the resulting structure will typically resemble:

```text
Documents/Arduino/libraries/
├── Arduino-SerialCommand/
├── Gaussian/
├── MCP_ADC/
└── MCP_DAC/                 # V3 only
```

Do not place all libraries inside one extra `Librairies/` folder. Avoid duplicate installations of the same library. If the compiler reports multiple matching libraries, inspect which directory it selected; remove or isolate conflicting copies only after checking their use by other projects.

## Step 6 — Open the firmware sketch

Open the matching `.ino` file inside its original sketch directory:

=== "Archived V2.5 (recovery only)"

    ```text
    Documentation/Archives/Spikeling v2.5/Firmware/Spikeling_V2.5/Spikeling_V2.5.ino
    ```

    Use only with a verified matching board and known-good build settings. Do not select the new V2 targets for routine end-user upload.

=== "V3"

    ```text
    Firmware/Spikeling_V3/Spikeling_V3.ino
    ```

Keep all accompanying headers and configuration files in place. Do not paste only the `.ino` file into an empty sketch. The firmware uses a modular header-based architecture.

Recheck the board target and settings in Step 4. Click **Verify** to compile before uploading. Resolve compiler errors rather than changing hardware mappings, disabling core checks or deleting dependencies simply to obtain a successful compilation. The historical M1A build guard was retired after M1G; retain the board/core checks.

## Step 7 — Select the port and upload

1. Stop recording and disconnect the board in the desktop GUI. Close the GUI, Arduino Serial Monitor and any other serial terminal that might own the port.
2. Connect the board over USB and select its serial device under **Tools → Port**. Check the port again if the board is reset or enters download mode.
3. Confirm the selected board target and settings, then click **Upload**.
4. Wait for the IDE to report successful upload. Do not disconnect power while flash memory is being written.
5. If the board remains in download mode, return it to normal boot using its documented reset procedure. Reidentify the serial port.

Successful compilation and upload are distinct checks. Neither alone confirms that the neuronal model, converters or telemetry operate correctly.

## If upload fails: bootloader (download) mode

Check the USB data cable, port, driver, board target, USB configuration and serial-port ownership first. For boards with accessible BOOT and RESET/EN controls, the usual ESP32 download-mode sequence is to hold BOOT, briefly press and release RESET/EN, then release BOOT. Select the bootloader port if it changes, and retry upload.

Use this sequence only if it matches the documented controls of your actual board. Do not guess which PCB pads to short or use the V2 procedure on a different revision. Consult the [Espressif boot-mode selection guide](https://docs.espressif.com/projects/esptool/en/latest/esp32s3/advanced-topics/boot-mode-selection.html) for the ESP32-S3 and the corresponding documentation for the ESP32.

| Symptom | First action |
| --- | --- |
| Missing header or library | Check the individual bundled library folders and compiler-selected paths |
| V3 core configuration error | Verify ESP32S3 Dev Module, dual-core configuration and Arduino Runs On Core 1 |
| No port | Return to [Hardware setup](hardware-setup.md); check the cable, driver and permissions |
| Failed to connect or upload timeout | Close other serial applications, reselect the port and use the supported download-mode procedure if needed |
| Upload succeeds but no telemetry | Check firmware target, V3 USB CDC On Boot, normal boot mode and compatible GUI |

Do not select full flash erase as a routine troubleshooting step. It can remove stored device data. Retain a recovery build and consult the board-specific documentation before erasing flash.

## Verify firmware after flashing

1. Reconnect the board if necessary and identify its normal operating serial port.
2. Launch the compatible Spikeling Desktop GUI. Open **Neuron Interface**, select the port, then click **Connect** explicitly.
3. Check that live membrane-potential and input traces appear. A port appearing in the list does not establish a valid telemetry connection.
4. In current clamp, with a suitable neuronal preset and other inputs controlled, change the injected current gradually and observe the model response. Restore the baseline afterwards. Follow the [first experiment](first-experiment.md) for a structured procedure.
5. Stop any recording, click **Disconnect**, then verify that reconnecting works.

!!! important "Acceptance scope"
    These checks establish basic board operation. They do not validate voltage-clamp accuracy, timing, every synaptic or pharmacological mode, or electrical calibration. Do not infer the acquisition rate from the successful upload or the numerical integration interval.

## Validation record and sources

Record the following for each newly verified build:

| Field | Record |
| --- | --- |
| Hardware | PCB revision and fitted module |
| Firmware | Source commit or release; sketch target |
| Toolchain | Arduino IDE/CLI, ESP32 core and actual library versions |
| Configuration | Board menu options, flash settings and USB mode |
| Host | Operating system and desktop GUI version |
| Acceptance | Compile, upload, serial enumeration, valid telemetry, response to controlled input and reconnect results |
| Evidence | Build output, recorded observations and any relevant saved data |

This page is based on the reviewed source and documented settings; it is not a new compilation or upload acceptance record. The screenshots are retained from the existing documentation and illustrate the menus rather than defining an exact toolchain version.

- [Firmware source and build guidance at the reviewed commit](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Firmware/README.md)
- [Archived V2.5 sketch](https://github.com/OpenSourceNeuro/Spikeling/tree/f98a4a098eeba516d5341a1c98c3f46869088215/Documentation/Archives/Spikeling%20v2.5/Firmware/Spikeling_V2.5)
- [V2.0–V2.4 development target](https://github.com/OpenSourceNeuro/Spikeling/tree/dev_max/Firmware/Spikeling_V2) and [V2.5 development target](https://github.com/OpenSourceNeuro/Spikeling/tree/dev_max/Firmware/Spikeling_V2.5) (separate functional acceptance records; electrical and release qualification are not established)
- [V3 sketch](https://github.com/OpenSourceNeuro/Spikeling/tree/b8657ae6f069321f6cc683c34aa8d6272b151798/Firmware/Spikeling_V3)
- [Bundled libraries](https://github.com/OpenSourceNeuro/Spikeling/tree/b8657ae6f069321f6cc683c34aa8d6272b151798/Firmware/Librairies)

## Next steps

- [First experiment](first-experiment.md): establish a reproducible response to a controlled input.
- [Troubleshooting](troubleshooting.md): diagnose connection or experimental difficulties.
- [Firmware reference](../firmware/index.md): technical documentation, developed separately from this operational guide.

