# Hardware setup

!!! note "Revision status"
    V2.5 is the through-hole design in development. It has never been manufactured, sold or used and will have no battery circuit. The archived V2.5 firmware is an earlier development snapshot. V3.2 is a documented reference design with a known battery-circuit defect. V3.3 is a separate development effort to correct that circuit.

Prepare an assembled Spikeling board, identify its USB serial device and establish a connection with the desktop application. The first experiment needs only the board, a computer and a matching USB data cable. Leave the external signal connectors unused until you need them.

!!! info "Applicability and prerequisites"
    This guide covers V3.2 and a compatible desktop application. The V2.5 column is a design comparison only. See [What you need](what-you-need.md). The connection sequence is based on the current development GUI; older releases may behave differently. For software-only use, skip this page and follow [Install the GUI](install-gui.md) and [Emulator mode](../user-guide/emulator-mode.md).

## Identify your board family

| Feature | V2.5 design only | Spikeling V3 |
| --- | --- | --- |
| Documented PCB | V2.5 (design only) | v3.2 |
| Controller | ESP32-DEVKITC-32D design | ESP32-S3-WROOM-1-N4 |
| USB connector | Mini-USB | USB-C |
| USB serial transport | CP210x USB-to-UART bridge | Native USB Serial/JTAG (hardware CDC) |
| Firmware target | `Spikeling_V2.5` | `Spikeling_V3` |

Read the PCB revision and check the assembled hardware. The USB connector is a useful clue, not definitive identification. See [Hardware revisions](../hardware/revisions.md) for generation-specific resources. V4 is a future generation, not a target for this procedure.

<figure markdown="span">
  ![Annotated photograph of the assembled Spikeling v3.2, identifying its seven knobs, reset and indicator controls, photodiode and signal connector positions](../assets/images/spikeling-v3.2.png)
  <figcaption>Figure 1. Spikeling v3.2 assembled board. Connector callouts indicate labelled edge positions rather than electrical pin assignments. This photograph does not describe the v2.5 layout. Source: project Hardware README illustration.</figcaption>
</figure>

The **Injected current** knob is the physical patch command on V3; its function depends on the active clamp mode and whether software control has overridden it. The photodiode receives light, the stimulus output drives compatible external stimuli, and the two synapse inputs receive signals from other compatible boards. Detailed controls are covered in [Controls and I/O](../user-guide/controls-and-io.md).

!!! warning "Electrical and handling precautions"
    Spikeling is an educational model, not a biological acquisition amplifier. Never connect it to a person, animal or biological preparation. Inspect for damage before powering, keep the board dry and use a stable, non-conductive surface. Disconnect power before changing external wiring; a board with a battery may remain powered after USB is unplugged. Do not connect a battery or external supply without revision-specific assembly and power instructions.

## Step 1 — Connect power and USB

1. Place the board on a dry, stable, non-conductive surface, with the connectors accessible.
2. Leave the TRS ports and external LED disconnected for the first experiment.
3. Use a known-good **data-capable** USB-C cable for V3.2. Connect it to a computer USB port.
4. Allow the board to start. An LED or buzzer response is not proof of successful USB communication; indicators may be disabled.
5. Identify the serial device using the checks below.

If several boards are used in a class, identify each one individually before connecting the others. A suitable powered USB hub may help when the host lacks sufficient ports or power, but is not required for a single board.

## Step 2 — Confirm the board appears as a serial device

### Earlier boards

Consult the [original V2 electrical limitations](../firmware/build-and-flash.md) before considering older hardware. The V2.5 design has no field units.

### V3.x (ESP32-S3 native USB) — confirm USB CDC port

V3 uses native USB serial and normally does not require a separate CP210x driver. Compatible firmware must expose the expected serial interface. The device name or port can change after a reset, firmware upload or entry into the bootloader. A bootloader port is not evidence that the application firmware is streaming data.

=== "Windows"

    1. Open **Device Manager** and expand **Ports (COM & LPT)**, if present.
    2. With no recording in progress, unplug and reconnect the board. Identify the port that disappears and returns.
    3. Note its COM number. V3 may appear as *USB Serial Device* or an Espressif device.

    Names and COM numbers vary between computers and USB ports.

=== "macOS"

    Open Terminal and compare the output before and after connecting the board:

    ```bash
    ls /dev/cu.* /dev/tty.* 2>/dev/null
    ```

    Typical examples are `/dev/cu.SLAB_USBtoUART` for a CP210x bridge and `/dev/cu.usbmodem*` for native USB. Exact names vary. Prefer the corresponding call-out (`cu`) device for an outgoing serial connection if both are listed.

=== "Linux"

    Open a terminal and compare the output before and after connecting the board:

    ```bash
    ls /dev/ttyUSB* /dev/ttyACM* 2>/dev/null
    ```

    A CP210x bridge often appears as `/dev/ttyUSB0`; native USB often appears as `/dev/ttyACM0`. The numbers may differ.

    Check the permissions of the identified device, substituting its actual path:

    ```bash
    ls -l /dev/ttyACM0
    id -nG
    ```

    If access is denied, follow your distribution's serial-device access policy (often membership of the `dialout` or `uucp` group). Log out and back in after an authorised group change. Do not run the GUI as root or permanently make a serial device world-writable to bypass permissions.

**Checkpoint:** a new serial device is visible when the board is connected. If none appears, try another known-good data cable and USB port, check the driver for V2, and consult [Troubleshooting](troubleshooting.md). Do not flash firmware as the first troubleshooting action.

## Step 2.5 — Choose the right port in the GUI

If the desktop application is not installed, follow [Install the GUI](install-gui.md) and return here. Close serial monitors and other applications that may hold the device open.

1. Launch Spikeling Desktop GUI and open **Neuron Interface**, not Neuron Emulator.
2. Select the serial port you identified. In the current development GUI, selecting a port alone does not open the connection.
3. Click **Connect** and allow the connection handshake to finish.
4. Check that live traces are updating. A stationary, silent model may be normal; an unchanging time axis or a connection error requires investigation.
5. Before disconnecting, stop any active recording. Click **Disconnect** and allow the connection to close before unplugging the board or opening another serial application.

### Typical port names (examples)

| OS | V2 (CP210x) | V3 (native USB) |
| --- | --- | --- |
| Windows | `COM3` | `COM4` |
| macOS | `/dev/cu.SLAB_USBtoUART` | `/dev/cu.usbmodem*` |
| Linux | `/dev/ttyUSB0` | `/dev/ttyACM0` |

These are examples, not fixed assignments.

### If the GUI cannot open the port

- Close Arduino Serial Monitor and other serial terminals or GUI instances using the same port.
- Check serial permissions and the selected port. If it changed, disconnect and select the new one.
- If the port opens but no valid data arrive, verify the board revision, application firmware and GUI compatibility. V3 native USB requires the correct firmware USB configuration.
- If the problem persists, record the exact status or error message and follow [Troubleshooting](troubleshooting.md). Do not send arbitrary serial commands while the GUI owns the port.

## Step 3 — Understand TRS I/O wiring

This section is optional for the first experiment. Spikeling uses 3.5 mm stereo TRS connectors with the following general signal convention:

| Contact | General function |
| --- | --- |
| Tip (T) | Digital signal, such as a spike event or stimulus marker |
| Ring (R) | Analogue signal, such as encoded membrane voltage or stimulus |
| Sleeve (S) | Signal ground/reference |

The convention is not a complete electrical pinout. Direction and the available signal(s) depend on the port and revision.

| Port or control | Intended role on v3.2 |
| --- | --- |
| Synapse Out (axon output) | Send encoded model voltage and spike events to a compatible synapse input |
| Synapse In 1 / 2 | Receive compatible presynaptic signals; corresponding gain knobs control the contribution |
| Current Input | Receive a compatible analogue command; behaviour depends on clamp mode and firmware |
| Stimulus Output | Provide a stimulus waveform or drive a compatible LED stimulus cable |
| Photoreceptor (photodiode) | Receive light; this is not a TRS input |

!!! warning "Check direction, voltage and ground before connecting"
    Consult the revision-specific schematic and [Hardware reference](../hardware/revisions.md) before attaching external equipment. Do not connect two outputs together or substitute a mono TS cable for a TRS cable without verifying the wiring. The model membrane potential displayed in mV is not the electrical voltage on a jack contact. Do not assume model current values are physical amperes. Verify the common reference and loading, especially when using separately powered equipment.

### Recommended cabling practice

Use short, known-good cables, connect one intended pathway at a time, and use a suitable TRS breakout for diagnostic measurements when necessary. For a physical network, begin with a compatible axon output to synapse input connection, after confirming electrical and firmware compatibility. See [Network with two units](../experiments/network-two-units.md) for the experimental context.

## Step 4 — Set up the LED light stimulus (photodiode workflow)

For an optical experiment only:

1. Identify the **Stimulus Output** and the onboard photodiode. Use an LED stimulus cable designed for the selected board, with correct wiring, polarity and current limiting.
2. With power disconnected, connect the compatible cable to the stimulus output, not Current Input or a synapse input.
3. Position the LED so it illuminates the photodiode consistently, without touching exposed circuitry or stressing the connector.
4. Restore power and connect the GUI. Begin with a low stimulus strength and a controlled photodiode gain; observe the response while varying one parameter at a time.
5. Keep ambient illumination and LED position fixed for comparisons. If the LED or photodiode response is absent, verify wiring, indicator versus stimulus controls, the active control source and gain before increasing the stimulus.

The optical stimulus LED is distinct from the RGB stimulus-status and membrane-voltage indicators. This demonstrates a light-sensitive input to a computational neuron; it is not fluorescence imaging or a biological photoreceptor measurement.

## Step 5 — Quick functional checks { #step-5-quick-functional-checks-before-opening-the-gui }

- [ ] The PCB revision is identified and the installed firmware is appropriate.
- [ ] The board is connected by a data-capable USB cable and its serial device is visible.
- [ ] The GUI connects explicitly to the correct port and live traces update.
- [ ] No external signal cable is attached unless required for a verified experiment.
- [ ] Recording is stopped before disconnecting and the port can be released normally.

The first three checks establish readiness for a USB-connected practical; they do not constitute an electrical calibration or quantitative timing validation.

## Validation and sources

This page is source-reviewed against development commit [`b8657ae`](https://github.com/OpenSourceNeuro/Spikeling/commit/b8657ae6f069321f6cc683c34aa8d6272b151798). Supporting references: [Hardware README](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Hardware/README.md), [Firmware README](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Firmware/README.md), [V3 hardware mapping](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Firmware/Spikeling_V3/Hardware_settings.h) and [GUI port selection](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/features/neuron_interface/page.py). The annotated photograph is the existing project image, retained byte-for-byte. Operating-system device names are illustrative. This page does not assert new hardware or cross-platform connection acceptance; complete the functional checks on your actual setup.

## Next steps

- If needed, [Install the GUI](install-gui.md).
- Run the [First experiment](first-experiment.md).
- For boards needing firmware, see [Flash firmware](flash-firmware.md).
- For a failed check, use [Troubleshooting](troubleshooting.md).
