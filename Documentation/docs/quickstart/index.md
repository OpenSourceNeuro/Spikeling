# Quickstart

!!! note "Revision status"
    V2.5 is the through-hole design in development. It has never been manufactured, sold or used and will have no battery circuit. The archived V2.5 firmware is an earlier development snapshot. V3.2 is a documented reference design with a known battery-circuit defect. V3.3 is a separate development effort to correct that circuit.

Start here to run your first Spikeling experiment, with a physical board or entirely in software. You will establish a working connection or simulation, observe the response of a model neuron to stimulation, and save a short recording for later analysis.

Spikeling is an educational model of neuronal activity, not an amplifier for recording from living cells. The membrane potential displayed by the application represents a model state.

## Choose your starting pathway

=== "Physical Spikeling"

    Use this pathway if you have an assembled board with compatible firmware.

    1. [Check your equipment and identify your board](what-you-need.md).
    2. [Connect the board and identify its serial port](hardware-setup.md).
    3. [Install and launch the desktop application](install-gui.md).
    4. [Run the first experiment](first-experiment.md) using Neuron Interface.

    You do not need to reflash a working board simply to start a practical. If the installed firmware is missing or incompatible, follow the [firmware flashing guide](flash-firmware.md) for your exact hardware revision before continuing.

=== "Software only"

    No board, USB cable, serial driver or firmware upload is required.

    1. [Check the computer requirements](what-you-need.md).
    2. [Install and launch the desktop application](install-gui.md).
    3. Open **Neuron Emulator** and follow the [emulator guide](../user-guide/emulator-mode.md).
    4. Observe a model neuron's response to stimulation, then save a recording and inspect it in [Data analysis](../data-analysis/index.md).

    The emulator is useful for remote learning, class preparation and repeatable demonstrations. It does not reproduce every electrical or timing property of the physical board.

=== "Preparing a class"

    Follow either pathway on a representative teaching station before the class. Check that the selected application release includes the required workspaces, that recordings can be saved and reopened, and that the intended hardware and firmware combinations work.

    Continue with [Classroom setup](../teaching-hub/classroom-setup.md), [course pathways](../teaching-hub/course-module-outlines.md) and the [Teaching Hub](../teaching-hub/index.md).

## Recommended path (follow in order)

Use the following pages as a reference sequence. The hardware setup and firmware steps only apply to physical boards.

| Step | Page | Completion check |
| --- | --- | --- |
| 1 | [What you need](what-you-need.md) | You have the required equipment and know your intended mode of use. |
| 2 | [Hardware setup](hardware-setup.md) | A physical board appears as an identifiable serial device. |
| 3 | [Install the GUI](install-gui.md) | The application launches from a writable directory. |
| 4 (if required) | [Flash firmware](flash-firmware.md) | The correct revision-specific firmware has been uploaded and the board reconnects. |
| 5 | [First experiment](first-experiment.md) | A model-neuron response is observed and a short recording is saved. |
| Recovery | [Troubleshooting](troubleshooting.md) | The cause of an unsuccessful step is isolated before proceeding. |

## Board-specific notes (read once)

| Generation | Documented PCB | USB interface | Firmware target |
| --- | --- | --- | --- |
| V2.5 development | Design only | No units | Source comparison only |
| Spikeling V3 | v3.2 | USB-C, ESP32-S3 native USB serial | `Spikeling_V3` |

Check the PCB marking before selecting firmware. USB connector type is a useful clue, not definitive identification. Earlier revisions may differ; V4 is future work. See [hardware revisions](../hardware/revisions.md).

The desktop GUI is shared between generations, but features and compatibility depend on the actual board, firmware and GUI version. A development build may offer features not yet available in a published release.

## Common pitfalls (avoid these)

- A charge-only USB cable can power the board without providing a serial connection.
- A visible serial port does not establish that Spikeling data are being received: select the correct port, explicitly connect and check for live traces.
- Close Arduino Serial Monitor or other programs using the port before connecting the GUI.
- Do not flash firmware intended for a different hardware revision.
- Extract the entire application archive rather than opening the executable inside the ZIP. Keep a supplied `Data/` folder alongside the executable.

If a step fails, use [Troubleshooting](troubleshooting.md) rather than changing several settings at once.

## After Quickstart

Once you can run an experiment and reopen a recording, choose the next scientific task:

- [User guide](../user-guide/index.md): neuronal dynamics, physical controls and simulation workspaces.
- [Calcium imaging simulation](../user-guide/fluorescence-imaging-sim.md): connect model activity to indirect optical readouts.
- [Extracellular recording simulation](../user-guide/extracellular-simulation.md): explore simulated multichannel signals and electrode geometry.
- [Data analysis](../data-analysis/index.md): inspect and quantify recordings with attention to units, timebase and provenance.
- [Experiments](../experiments/index.md) and [Teaching Hub](../teaching-hub/index.md): choose activities appropriate to your equipment and their stated validation status.

## Validation and sources

This overview is based on the [hardware reference](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Hardware/README.md) and [desktop software reference](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Software/README.md). The pathways describe the development implementation; check the chosen release and the validation record of each procedure before using it in class. This overview is not itself a cross-generation hardware acceptance test.
