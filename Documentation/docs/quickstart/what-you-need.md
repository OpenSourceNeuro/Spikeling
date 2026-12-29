# What you need

!!! note "Revision status"
    V2.5 is the through-hole design in development. It has never been manufactured, sold or used and will have no battery circuit. The archived V2.5 firmware is an earlier development snapshot. V3.2 is a documented reference design with a known battery-circuit defect. V3.3 is a separate development effort to correct that circuit.

Choose equipment according to the experiment you intend to run. A software-only practical needs no physical Spikeling, while an introductory hardware practical needs only an assembled board, a computer and a suitable USB data cable.

## Minimum requirements

| Requirement | Physical board | Software only |
| --- | --- | --- |
| Computer | Windows, macOS or Linux with a compatible desktop build | Same |
| Spikeling Desktop GUI | Required | Required |
| Writable installation and recording locations | Required | Required |
| Assembled Spikeling with compatible firmware | Required | Not required |
| USB data cable matching the board | Required | Not required |
| Serial driver or permission configuration | If needed for the OS and board | Not required |
| TRS patch cables | Only for external signal connections | Not required |
| LED stimulus cable | Only for optical stimulation | Not required |
| Arduino IDE and firmware toolchain | Only for flashing or development | Not required |
| Separate Python environment | Only for source development or external analysis | Same |

A packaged desktop application includes its Python runtime and internal application resources; a separate Python installation is not required to run it. Check the [release assets](https://github.com/OpenSourceNeuro/Spikeling/releases) for your operating system and architecture. Older releases may differ from the development application. See [Install the GUI](install-gui.md).

## Board-specific requirements

Identify your board using its PCB revision marking and actual assembly. The following table covers the two currently documented hardware designs, not every historical revision.

| | V2.5 design comparison | Spikeling V3 |
| --- | --- | --- |
| PCB revision | V2.5 (design only) | v3.2 |
| Controller | ESP32-DEVKITC-32D design | ESP32-S3-WROOM-1-N4 |
| USB connector | Mini-USB | USB-C |
| USB communication | CP210x USB-to-UART bridge | Native USB serial |
| Driver | CP210x virtual COM port driver if not already available | Typically no separate driver for USB CDC |
| Firmware target | `Spikeling_V2.5` | `Spikeling_V3` |

See [hardware revisions](../hardware/revisions.md) for source links and generation identification. V4 is not a documented setup target yet.

### V2 development history (reference only) { #spikeling-v2x-mini-usb-cp210x }

The CP210x entry records an earlier interface specification. For firmware development, first consult the [board history and limitations](../hardware/revisions.md).

### Spikeling V3 (USB-C, native USB CDC) { #spikeling-v3x-usb-c-native-usb-cdc }

Use a USB-C data cable. A separate CP210x driver is not normally required. Native USB serial detection depends on the firmware and operating system; a visible power indicator alone does not establish communication.

!!! warning "Use a data-capable USB cable"
    Some cables carry power but not data. If the board powers up without appearing as a serial device, try a known-good data cable before reinstalling software or flashing firmware.

## TRS connectors and cabling

Physical inter-unit connections use 3.5 mm tip-ring-sleeve (TRS) connectors. The general signal convention is:

| Contact | Typical function |
| --- | --- |
| Tip (T) | Digital signal, such as a spike event or stimulus marker |
| Ring (R) | Analogue signal, such as encoded membrane voltage or stimulus |
| Sleeve (S) | Signal ground/reference |

The precise function and direction depend on the port and board revision. A TRS cable is not needed for the first USB-only experiment. For later experiments, use short, known-good TRS cables; a breakout adapter can help identify the contacts.

!!! warning "Electrical compatibility"
    Check the relevant schematic, port direction, voltage range, scaling and ground reference before connecting external equipment or mixing board revisions. Do not connect two outputs together or assume that a mono (TS) cable is interchangeable with TRS. The model membrane potential displayed in mV is not the physical voltage on a jack contact. Do not connect Spikeling to living subjects or biological preparations.

## Recommended extras (high value in practice)

| Activity | Additional equipment or resource |
| --- | --- |
| Photodiode experiments | Compatible LED stimulus cable, stable LED positioning and controlled ambient light |
| Physical neuronal networks | Two or more compatible Spikeling units and suitable TRS cables |
| Classroom deployment | Spare USB data cables, spare patch cables and a suitable powered USB hub where needed |
| Electrical troubleshooting | Multimeter and, where appropriate, oscilloscope or logic analyser; use only with confirmed voltage and grounding arrangements |
| External numerical analysis | Dedicated Python/Jupyter environment and the relevant example dataset or your own recorded data |

A powered hub can be useful when available USB ports or power are insufficient; it is not a mandatory accessory. Do not assume that a hub will solve all intermittent communication problems.

## Software and data storage

Extract the complete distribution into a writable location. In the current development packaging workflow, the portable data directory sits beside the executable:

```text
Spikeling.exe (Windows) or Spikeling (macOS/Linux)
Data/
    Neurons/
    Stimuli/
    Recordings/
    Tutorials/
```

Contents depend on the selected release. Keep this layout if supplied and do not move the executable away from its associated data. Ensure the portable `Data/Recordings/` directory is writable and retain raw recordings separately from processed outputs. A separate firmware toolchain is only needed if you actually need to flash or modify a board.

## Before you start (quick checklist)

- [ ] I know whether I will use a physical board or the software-only emulator.
- [ ] I have a compatible desktop application and a writable installation location.
- [ ] If using hardware, I have identified the PCB revision and have a matching USB data cable.
- [ ] If using hardware, I can access the serial device with the necessary driver and permissions.
- [ ] I have only the additional cables or accessories needed for the chosen experiment.
- [ ] I have a writable destination for recordings.

## Validation and sources

Equipment identification and connector conventions follow the [hardware reference](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Hardware/README.md). Application requirements and the portable data layout follow the [software reference](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Software/README.md) and [build workflow](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/.github/workflows/build.yml). This is a source-reviewed equipment guide, not a claim of measured compatibility with every operating system, cable, hub or hardware revision.

## Next steps

- Physical board: [Hardware setup](hardware-setup.md), then [Install the GUI](install-gui.md).
- Software-only use: [Install the GUI](install-gui.md), then [Emulator mode](../user-guide/emulator-mode.md).
- Class preparation: [Classroom setup](../teaching-hub/classroom-setup.md).
