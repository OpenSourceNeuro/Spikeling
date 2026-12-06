# Troubleshooting

Diagnose the first failed stage rather than changing several settings at once. This page covers the desktop application, USB connection, model controls, recording and introductory simulations. It is based on the current development implementation; older releases may use different controls.

!!! warning "Electrical safety"
    Disconnect power if the board is unusually hot, damaged or smells of burning. Do not connect outputs together, bypass electrical protections, use unverified power supplies or connect Spikeling to a living preparation. Consult the revision-specific design before attaching external instrumentation.

## Quick triage checklist (do this first)

- Identify the board revision, firmware and GUI version.
- If the application does not launch, start with [application startup](#application-does-not-launch).
- If using hardware, test a known-good USB data cable, one board and no external signal cables. Close other serial applications.
- If using software only, use Neuron Emulator; do not attempt to repair USB or flash firmware to run it.
- Reproduce the problem with a simple tonic-spiking CC configuration and save your data before resetting or updating anything.

| Symptom | First diagnostic step |
| --- | --- |
| Application will not start | [Application startup](#application-does-not-launch) |
| Board absent from OS serial list | [USB enumeration](#no-serial-port) |
| Port visible but connection fails | [Port access](#port-present-but-cannot-connect) |
| Port opened but no samples | [Telemetry handshake](#port-opened-but-sent-no-data) |
| Live trace not responding | [Current clamp and controls](#flat-traces-or-no-response) |
| Spikes absent or unexpected | [Excitability and preset](#no-spikes-or-unexpected-firing) |
| Unstable baseline | [Noise and inputs](#noisy-signal-or-unstable-baseline) |
| Slow or frozen display | [Speed and performance](#slow-or-unresponsive-application) |
| Cannot save or reopen data | [Recording](#recording-and-analysis-problems) |
| Optical or other simulations fail | [Optical and simulation checks](#optical-stimulation-and-simulation) |
| Compilation or upload fails | [Firmware flashing](#firmware-build-or-upload-fails) |

## Application does not launch

1. Verify the selected archive is for your operating system and compatible processor architecture. Extract the entire distribution to a writable directory; do not run the executable inside the ZIP or move it away from `Data/`.
2. On macOS/Linux, check executable permissions and launch from a terminal to capture errors. Follow the operating system's security guidance; do not disable protections globally or run as administrator/root as a workaround.
3. If running from source, use a dedicated Python 3.12 GUI environment, install the GUI directory's `requirements.txt`, run `python -m pip check` and launch `Main.py` from that directory. The MkDocs environment is separate.
4. Preserve the error output and the archive/release identity. Reinstall into a fresh directory if extraction was incomplete. Keep recordings backed up.

See [Install the GUI](install-gui.md). A successful launch does not establish serial compatibility.

## No serial port

1. Check the board is powered and try a known-good USB **data** cable, another direct USB port or a suitable powered hub.
2. Compare the operating-system serial list before and after plugging in the board.
3. For PCB v2.5 (mini-USB), check whether the [CP210x driver](https://www.silabs.com/developers/usb-to-uart-bridge-vcp-drivers) is needed. For PCB v3.2 (USB-C), native USB CDC normally requires no CP210x driver.

| OS | Where to check | Illustrative devices |
| --- | --- | --- |
| Windows | Device Manager, Ports (COM & LPT) | COM3, COM5 |
| macOS | `ls /dev/cu.* /dev/tty.* 2>/dev/null` | `cu.SLAB_USBtoUART`, `cu.usbmodem...` |
| Linux | `ls /dev/ttyUSB* /dev/ttyACM* 2>/dev/null` | `/dev/ttyUSB0`, `/dev/ttyACM0` |

If no device appears, the problem precedes the GUI. See [Hardware setup](hardware-setup.md). After a firmware upload, check whether native USB has enumerated under a different port. Do not install unrelated drivers on V3.

## Port present but cannot connect

- Select the correct device in **Neuron Interface** and explicitly press the connection button. Selecting a port alone does not connect.
- Close Arduino Serial Monitor, other serial terminals and other GUI instances. Check Linux device ownership and group permissions according to your distribution (often `dialout`); use normal user access, not root or globally permissive device settings.
- Disconnect the existing session before choosing another device. Reconnect the intended board and check the newly enumerated port.

If the board is visible in the OS but absent from the GUI list, record its device description and the GUI version. Do not assume every serial device is a Spikeling.

## Serial command transmission uncertain

!!! warning "Reset before reconnecting"
    In the corrected desktop source, a partial command
    transmission or related transport fault can interrupt
    an experiment and disable automatic reconnection.
    The board may still be operating.

    Stop the experiment and safely disconnect the affected
    setup. Fully reset the affected board, accounting for
    any independent power supply, before confirming the
    reset and attempting another manual connection.

    Reopening the serial port, restarting the application
    or sending another command is not evidence that the
    board's command parser has been reset.

Preserve any interrupted recording and its metadata. Note
the operating context, stimulus protocol and reason for
interruption. A recording that was stopped by a transport
fault is not a completed experimental repetition.

The application's reset confirmation relies on the operator.
It is not independent proof of electrical output cessation
or a verified device reboot.

## Port opened but sent no data

The current connection supervisor waits for valid telemetry; a serial port opening is not sufficient. An error such as `COM5 opened but sent no data` indicates that the expected handshake did not complete, not necessarily that the USB cable or board is defective.

1. End the connection session with the Disconnect control if available. Ensure no recording is active before unplugging.
2. Check the correct port and compatible board/firmware/GUI combination. Retry the explicit connection after reconnecting USB.
3. If the board remains unresponsive, reset it using its designated reset control, allow it to boot, reselect the port if it changes, and reconnect. Record whether reset was necessary.
4. If repeated failures remain, preserve the full console log, firmware identity and reproduction steps. Check V3 native USB settings in [Flash firmware](flash-firmware.md) only if firmware mismatch or upload configuration is suspected.

During an explicitly started connection session the supervisor may attempt recovery after unexpected loss. Explicit disconnection ends that session. After any interruption, check whether the recording was finalised and start a new recording if necessary; never assume missing samples were recovered.

## Flat traces or no response

A stable flat baseline can be normal. Distinguish a moving live display with constant values from a frozen plot or a hidden channel.

| Check | Expected action |
| --- | --- |
| Correct workspace | Neuron Interface for hardware, Neuron Emulator for software |
| Simulation or connection | Start the emulator or connect to the board |
| Channel visibility | Enable Vm and the relevant CC current trace |
| Clamp mode | Select CC for current injection; VC controls holding voltage instead |
| Hardware Patch knob | Centre the knob and turn off the GUI Patch override before testing physical control |
| GUI Patch command | Enable Patch before adjusting Injected Current; in the emulator, switch off to restore zero |

Follow the [first experiment](first-experiment.md) with small negative and positive inputs. If the current responds but Vm does not, check clamp mode, model parameters and the display range. If the physical knob fails while GUI injection works, report that distinction; it helps separate control-source problems from model integration problems.

## No spikes or unexpected firing

Use Tonic Spiking in CC and apply the preset if the installed release has an Apply button. Minimise noise and other drives, then increase positive current gradually. Some presets are silent, phasic or bursting and do not produce continuous firing at every current level. Active pharmacology, altered model parameters, synaptic input and noise can change excitability. Restore a known simple configuration rather than treating every unexpected pattern as a software fault.

If visible spikes occur without LED/buzzer feedback, check the indicator controls. They are optional feedback; use Vm and recorded data to assess spike generation. Adaptation is not required in every preset. If no response persists under a controlled configuration, record the settings and compare hardware and emulator qualitatively.

## Noisy signal or unstable baseline

First distinguish deliberately generated model noise from unwanted physical electrical noise or an uncontrolled input. Minimise the Noise control; centre Patch, reduce photodiode drive, disconnect external signal cables and disable GUI stimuli/auxiliary inputs. Keep CC and the same preset. Compare the baseline with the unwanted drive removed.

For electrical experiments, use suitable short TRS cables, confirm signal direction and a compatible reference/ground arrangement. For optical experiments, reduce ambient light and stabilise LED placement. A centred knob does not guarantee zero total input. Do not try to compensate a hardware offset by arbitrarily changing model parameters; report repeatable offsets and the startup control positions.

## Slow or unresponsive application

Check whether the issue is a frozen GUI, slow redraw, dropped telemetry or simply deliberately slowed model time. Restore the initial speed or reduce the requested speed using the available speed control (Board speed on the hardware interface). Do not equate a faster display with a higher measured acquisition rate. Close unrelated heavy applications and try a simple one-neuron workload with fewer visible traces.

If possible, stop and save the recording before restarting. Note the workspace, speed, whether recording was active, and whether the issue follows a particular dataset or control change. Compare a clean emulator session and a single-board connection. Changing speed during a recording complicates timing interpretation; start a fresh run after changing it.

## Recording and analysis problems

| Symptom | Check |
| --- | --- |
| Record cannot start | Use a valid, nonempty filename without directory separators; ensure a running model/connection and a writable recording directory. |
| Cannot choose a different recording folder | In the audited shared widget, Open folder displays `Data/Recordings/`; it is not a folder selector. Older releases may behave differently. |
| File not visible | Stop recording, wait for the saved status, then open the recording folder beside the executable or `Main.py`. Check free space and permissions. |
| Existing filename warning | Choose a new name unless intentionally replacing the existing recording and sidecars. |
| Cannot open a recording | Use the matching analysis workspace and supported file format. Preserve the original files, including metadata and extracellular companion files where supplied. |
| Unexpected time axis or rates | Check the timebase and metadata, not just elapsed recording time. Do not assume all telemetry samples arrived. |
| Missing or inconsistent metadata | Retain the CSV unchanged and note the limitation. Do not attach a metadata file from another recording or invent missing settings. |

The board and emulator recording implementation can write checksum-bound `.metadata.json` alongside a CSV. Keep the matching pair when moving or sharing files. A missing sidecar may indicate a legacy file or an incomplete save; it does not necessarily make the CSV unreadable. See [Recording and export](../user-guide/recording-and-export.md) and [Data analysis](../data-analysis/index.md).

## Optical stimulation and simulation

### Physical LED or photodiode

Use the compatible LED stimulus cable at **Stimulus Output**, not an input jack. Check LED polarity and intended wiring with power disconnected. Verify positive optical stimulus amplitude and frequency or an appropriate stimulus protocol, align the LED with the photodiode, and reduce ambient light. Check photogain and its override state. Observe the model response or total-current trace while covering/uncovering the sensor; do not assume a dedicated photodiode trace exists in every release. The RGB status indicators are distinct from the external stimulus LED.

### Neuron Emulator

If no traces appear, start the emulator, enable the relevant traces and check CC/VC and input controls. Restore the baseline settings from the [first experiment](first-experiment.md). No USB connection or firmware upload is needed.

### Calcium imaging

Check that the simulation is running, its indicator/model settings are appropriate and the selected traces are visible. A flat fluorescence trace can reflect a lack of neuronal activity, sampling choices, baseline or indicator dynamics; it is not automatically a failed model. Compare the model activity with calcium and fluorescence before changing multiple parameters. See [Calcium imaging simulation](../user-guide/fluorescence-imaging-sim.md).

### Extracellular recording simulation

Check the simulated source activity, electrode geometry, channel visibility, reference, filtering and detector threshold. Absence of detected events is not proof that the source did not spike. Referencing can suppress shared signals and geometry changes amplitudes. Preserve the recording and its associated events/metadata for analysis; do not infer biological unit identity from a detection alone. See [Extracellular simulation](../user-guide/extracellular-simulation.md) and [Extracellular analysis](../data-analysis/extracellular-analysis.md).

## Firmware build or upload fails

Separate compilation errors from upload errors. For compilation, confirm the exact board target, bundled required libraries, sketch directory and toolchain version. For upload, close serial clients, select the correct port and follow the board-specific bootloader procedure if necessary. For V3, verify the native USB configuration and dual-core Arduino settings. See [Flash firmware](flash-firmware.md). Reflashing is not the first remedy for an ordinary control or plot problem.

## If you need help (what to include)

Use the [issue tracker](https://github.com/OpenSourceNeuro/Spikeling/issues) and provide a minimal reproducible report. Do not publish personal data, private file paths, device identifiers or recordings without permission.

```text
Board generation / PCB revision (or emulator):
Firmware version or source commit:
GUI release / development commit:
Operating system and architecture:
Workspace and clamp mode:
Neuron preset, speed, control/override settings:
Steps to reproduce:
Expected result:
Actual result:
Connection status / error log:
Recording and metadata (if shareable):
What was already tried:
```

Include a screenshot where helpful and whether the issue persists in a fresh minimal configuration. For classroom deployment, pilot the same setup before distributing it to students.

## Validation record and sources

Source-reviewed against development commit `b8657ae6f069321f6cc683c34aa8d6272b151798`: [connection supervisor](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/hardware/connection_supervisor.py), [recording widget](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/widgets/recording.py), [recording metadata](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/recording_metadata.py), [hardware reference](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Hardware/README.md) and [firmware reference](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Firmware/README.md). Diagnostic suggestions are not newly reproduced failure tests; verify against the actual release, hardware and operating system.
