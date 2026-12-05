# **Spikeling Documentation**

Welcome to the Spikeling documentation. Spikeling is an open hardware and software platform for hands-on neuroscience teaching and outreach, built to make spiking neuron dynamics interactive, measurable, and reproducible.

This site covers:

- **Getting started** (hardware setup, GUI install, firmware flashing)
- **Using Spikeling** for patch-clamp-style experiments and teaching labs
- **Fluorescence imaging simulation** driven by the membrane potential (Vm)
- **Extracellular recording simulation**, from probe geometry to multichannel signals
- **Recording and data analysis** for electrophysiology, calcium imaging and extracellular simulation
- **Hardware / Firmware / GUI** reference and developer extension points

## **Start here**

<div class="grid cards spk-home-cards" markdown>

-   **[Getting started](quickstart/index.md)**

    Identify your board, install the desktop application and run a [first experiment](quickstart/first-experiment.md).

-   **[User guide](user-guide/index.md)**

    Work with the physical neuron, the emulator and the simulation workspaces.

-   **[Data analysis](data-analysis/index.md)**

    Interpret neuronal, fluorescence and extracellular recordings; retain data and acquisition context.

-   **[Experiments](experiments/index.md)**

    Explore experimental protocols, expected outcomes and scientific limitations.

-   **[Teaching Hub](teaching-hub/index.md)**

    Plan classes and explore curriculum modules, course pathways and assessment resources.

-   **[Technical documentation](hardware/revisions.md)**

    Identify hardware generations and find [firmware](firmware/index.md), [desktop software](gui/index.md) and [extension](extending/index.md) resources.

</div>

## **What Spikeling is**

Spikeling is designed to let students and instructors run electrophysiology-inspired experiments without a full patch-clamp rig. A compact hardware device streams signals to a desktop GUI for real-time visualisation and interaction. Users can apply stimuli, observe membrane potential dynamics and spiking behaviour, and record sessions for later analysis.

Spikeling also includes:

- A **software emulator** for demonstrations, remote teaching, and development without hardware.
- A **[calcium imaging simulation](user-guide/fluorescence-imaging-sim.md)** that transforms Vm into simulated calcium and fluorescence readouts.
- An **[extracellular recording simulation](user-guide/extracellular-simulation.md)** for exploring electrode geometry, referencing, filtering and spike detection. These are simulated signals, not biological recordings.

## **Three-step quickstart**

1. **Connect**: power the device and connect over USB/serial  
   → [Quickstart: Hardware setup](quickstart/hardware-setup.md)

2. **Run**: launch the GUI and run a simple stimulus while watching Vm  
   → [Quickstart: First experiment](quickstart/first-experiment.md)

3. **Record**: export a short session to CSV and plot it in Python  
   → [User guide: Recording and export](user-guide/recording-and-export.md) and
   → [Data analysis: Python quickstart](data-analysis/python-quickstart.md)

## **What you will learn here**

By following this documentation, you will be able to:

- Set up hardware, install the GUI, and flash firmware reliably
- Run standard protocols (steps, pulse trains, noise) and interpret Vm/spiking responses
- Record and export data, then perform basic analysis (plots, spike features, F–I curves)
- Use emulator mode for rapid iteration or teaching without devices
- Understand how fluorescence simulation relates to the underlying Vm dynamics
- Explore how electrode geometry and signal processing affect simulated extracellular recordings
- Extend Spikeling by adding stimuli, models, or multi-unit/network experiments (advanced)

## **Who this documentation is for**

- **Students**: step-by-step guides and experiments with expected outcomes
- **Instructors / TAs**: class preparation, curriculum modules, practical guides and troubleshooting routes
- **Developers / contributors**: reference material for hardware, firmware, GUI, and extension points

## **Support and community**

- For bugs and feature requests, use the project **GitHub Issues** (include your OS, GUI version, firmware version, and steps to reproduce).
- For improvements to documentation, experiments, and teaching material, see **[Community → How to contribute](community/contribute.md)**.
- For common questions, start with **[Reference → FAQ](reference/faq.md)** and **[Quickstart → Troubleshooting](quickstart/troubleshooting.md)**.

## **See also**

- [Quickstart overview](quickstart/index.md)
- [User guide overview](user-guide/index.md)
- [Experiments](experiments/index.md)
- [Teaching hub](teaching-hub/index.md)
