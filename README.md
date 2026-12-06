<img align="left" src="Documentation/Images/README/spikeling-logo.png" alt="Spikeling logo" width="160">

<h1 align="center">Spikeling</h1>
<p align="center"><strong>An open-source experimental platform for neuroscience education</strong></p>
<p align="center">Stimulate a neuron. Observe its activity. Connect a circuit. Record and interpret the data.</p>
<br clear="all">

<p align="center">
  <a href="https://github.com/OpenSourceNeuro/Spikeling/releases/latest"><img src="https://img.shields.io/github/v/release/OpenSourceNeuro/Spikeling?label=Desktop%20GUI" alt="Latest GUI release"></a>
  <a href="https://opensourceneuro.github.io/Spikeling/"><img src="https://img.shields.io/badge/documentation-MkDocs-073642" alt="Documentation"></a>
  <a href="LICENSES/GPL-3.0-or-later.txt"><img src="https://img.shields.io/badge/software%20%26%20firmware-GPL--3.0--or--later-586E75" alt="Software and firmware licence GPL-3.0-or-later"></a>
  <a href="LICENSES/CERN-OHL-S-2.0.txt"><img src="https://img.shields.io/badge/hardware-CERN--OHL--S--2.0-B58900" alt="Hardware licence CERN-OHL-S-2.0"></a>
  <a href="LICENSING.md"><img src="https://img.shields.io/badge/documentation-CC%20BY--SA%204.0-2AA198" alt="Documentation licence CC BY-SA 4.0"></a>
</p>

<!-- Shared GUI above; hardware and firmware badges organised by board generation. -->
<table align="center">
  <thead>
    <tr>
      <th align="center" width="300">Spikeling V2<br><sub>ESP32 · Mini-USB</sub></th>
      <th align="center" width="300">Spikeling V3<br><sub>ESP32-S3 · USB-C</sub></th>
      <th align="center" width="300">Spikeling V4<br><sub>Future generation</sub></th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td align="center" width="300"><a href="Hardware/PCB/Spikeling%202.5/"><img src="https://img.shields.io/badge/Hardware-2.5-586E75" alt="V2 hardware revision 2.5"></a> <a href="Firmware/Spikeling_V2.5/"><img src="https://img.shields.io/badge/Firmware-V2.5-268BD2" alt="V2.5 firmware source"></a></td>
      <td align="center" width="300"><a href="Hardware/PCB/Spikeling%203.2/"><img src="https://img.shields.io/badge/Hardware-3.2-859900" alt="V3 hardware revision 3.2"></a> <a href="Firmware/Spikeling_V3/"><img src="https://img.shields.io/badge/Firmware-V3-268BD2" alt="V3 firmware source"></a></td>
      <td align="center" width="300"><img src="https://img.shields.io/badge/Hardware-Pending-777777" alt="V4 hardware not yet documented"> <img src="https://img.shields.io/badge/Firmware-Pending-777777" alt="V4 firmware not yet documented"></td>
    </tr>
  </tbody>
</table>

<p align="center"><img src="Documentation/Images/README/SpikelingGUI.gif" alt="Animated demonstration of the Spikeling graphical interface" width="900"></p>
<p align="center"><sub>Earlier Spikeling GUI demonstration; the current interface may differ.</sub></p>

<p align="center">
  <strong>Home</strong> · <a href="Software/">Software</a> · <a href="Hardware/">Hardware</a> · <a href="Firmware/">Firmware</a> · <a href="Documentation/">Documentation</a>
</p>

Spikeling brings experimental neuroscience into the classroom through a physical, programmable model neuron and a desktop application for stimulation, acquisition, simulation and analysis. The platform builds on the [Izhikevich spiking neuron model](https://doi.org/10.1109/TNN.2003.820440) and the original [Spikeling publication in PLOS Biology (2018)](https://doi.org/10.1371/journal.pbio.2006760).

It is designed for university teaching, computational neuroscience training, laboratory-methods education and public outreach. Spikeling is an **in silico educational model**, not a biological preparation, a clinical instrument or a research-grade electrophysiology acquisition system.

## Start here

Identify your board using the generation-specific hardware and firmware links above. The desktop GUI is the shared application, not a separate download for each board generation. Check the [compatibility guidance](#hardware-firmware-and-software-compatibility) before flashing firmware or using generation-specific features.

| I want to… | Go to |
| --- | --- |
| Install the desktop application | [Download the latest stable GUI](https://github.com/OpenSourceNeuro/Spikeling/releases/latest) · [Installation guide](Documentation/docs/quickstart/install-gui.md) |
| Run my first hardware experiment | [Hardware setup](Documentation/docs/quickstart/hardware-setup.md) · [First experiment](Documentation/docs/quickstart/first-experiment.md) |
| Explore without a physical board | [Desktop neuron emulator](Documentation/docs/user-guide/emulator-mode.md) |
| Teach a course or practical | [Teaching Hub](Documentation/docs/teaching-hub/index.md) · [Experiments](Documentation/docs/experiments/index.md) |
| Build my own unit | [Hardware design and manufacturing files](Hardware/) |
| Flash or modify firmware | [Firmware](Firmware/) · [Flashing guide](Documentation/docs/quickstart/flash-firmware.md) |
| Develop the software or documentation | [Software source](Software/) · [Documentation source](Documentation/) |

> [!NOTE]
> This repository contains development source as well as released work. The latest stable GUI download may not include every capability described here. Consult the release notes and component-specific instructions before a class or reproducibility-sensitive experiment.

## What is Spikeling?

A Spikeling unit computes neuronal activity on a microcontroller and exposes that activity through physical controls, analogue signals and digital spike events. Students can change inputs, manipulate neuronal parameters and examine the resulting membrane dynamics in real time.

<p align="center"><img src="Documentation/Images/README/spikeling-v3.2-hero.png" alt="Spikeling v3.2 physical teaching device" width="720"></p>
<p align="center"><sub>Spikeling v3.2 — physical teaching device.</sub></p>

The desktop GUI extends the board into a wider experimental environment. It supports hardware-based workflows, hardware-free emulation, the simulation of measurement modalities and the analysis of recorded data. The objective is not simply to reproduce a spike trace: it is to practise the reasoning that connects a scientific question to an experimental protocol, a measurement and an interpretation.

<p align="center"><img src="Documentation/Images/README/platform-architecture.svg" alt="Platform architecture: physical inputs and board firmware or a software emulator feed desktop experimental workflows, with recordings and analysis supporting teaching." width="900"></p>

### The experimental workflow

| Stimulate | Observe | Connect | Record | Analyse |
| --- | --- | --- | --- | --- |
| Define and apply an input or protocol | Explore membrane activity and spikes | Combine excitatory and inhibitory inputs | Save signals and experimental context | Quantify responses and evaluate hypotheses |

## Experimental capabilities

The following overview covers the platform and its current development direction. Availability varies with hardware, firmware and GUI version; the advanced development features are identified separately below.

### Electrophysiology and neuronal dynamics

- Explore neuronal excitability, firing patterns, adaptation, threshold behaviour and responses to controlled input.
- Apply current injection, noise, generated stimuli or light-driven input through the photodiode.
- Investigate excitatory and inhibitory integration through the two synaptic inputs and physical inter-unit connections.
- Use current-clamp-style workflows and investigate simulated voltage-clamp behaviour on compatible firmware.
- Record membrane voltage, stimulus and current-related channels for quantitative analysis.

The Izhikevich model offers a compact representation of firing dynamics. It does not, by itself, identify a biological cell type or resolve the full molecular mechanisms of membrane conductances.

<p align="center"><img src="Documentation/Images/README/neuron-interface.png" alt="Spikeling Desktop GUI Neuron Interface" width="900"></p>
<p align="center"><sub>Neuron Interface — electrophysiology-style interaction and live signal visualisation.</sub></p>

<p align="center"><img src="Documentation/Images/README/spikeling-v3.2-network.png" alt="Physically connected Spikeling v3.2 units" width="720"></p>
<p align="center"><sub>Spikeling v3.2 units connected for neuronal network experiments.</sub></p>

### Calcium imaging simulation

The imaging environment transforms model activity into simulated intracellular calcium dynamics and indicator-dependent fluorescence. It provides a controlled setting in which to explore calcium transients, indicator kinetics, saturation, acquisition rate, noise and the interpretation of indirect measurements.

The corresponding analysis workflow can compare fluorescence-derived quantities and inferred activity with the model signals used to generate the simulated measurements. This is model-generated ground truth, not measured calcium concentration in a living cell.

<p align="center"><img src="Documentation/Images/README/imaging-simulation.png" alt="Spikeling calcium imaging simulation interface" width="900"></p>
<p align="center"><sub>Imaging Simulation — model-generated calcium and fluorescence signals.</sub></p>

### Extracellular recording simulation

The current development software contains a dedicated extracellular environment for simulated multichannel acquisition, electrode geometry, recording sessions and offline analysis. It provides a route to introduce extracellular waveform variability, detection, measurement and the limitations of inferring neuronal activity from extracellular signals.

The extracellular signals are simulated, not acquired from a biological electrode. Advanced spatial and biological-reference models require model-specific validation; inclusion in the source does not constitute scientific acceptance.

<p align="center"><img src="Documentation/Images/README/extracellular-scope.png" alt="Spikeling extracellular scope interface" width="900"></p>
<p align="center"><sub>Extracellular Scope — simulated multichannel acquisition, not a biological recording.</sub></p>

### Advanced neuronal and synaptic models

The V3 development firmware and GUI source include ongoing work on voltage-clamp modelling, short-term synaptic plasticity and probabilistic release or pharmacology-related models. These extensions provide opportunities to investigate protocol-dependent responses and the assumptions underlying mechanistic interpretations.

<p align="center"><img src="Documentation/Images/README/voltage-clamp.png" alt="Spikeling voltage-clamp interface" width="900"></p>
<p align="center"><sub>Voltage-clamp workflow in the development GUI; availability and model limitations depend on firmware and software versions.</sub></p>

Their release status, operating constraints and numerical or empirical validation must be assessed for each model before they are used as quantitative reference standards.

## Experimental design, emulation and analysis

| Tool | Educational purpose |
| --- | --- |
| Neuron Interface | Control a physical unit and acquire its signals |
| Neuron Emulator | Explore neuronal dynamics without connecting a board |
| Neuron Generator | Investigate model parameters and create neuronal presets |
| Stimulus Generator | Design and preview reproducible stimulus protocols |
| Electrophysiology Data Analysis | Detect events, examine recordings and compare responses |
| Imaging Data Analysis | Explore fluorescence processing, transients and inference |
| Extracellular Data Analysis | Investigate simulated multichannel recordings and event measurements |
| Guided tutorials | Develop skills through modality-specific activities |

The newer development source also includes modular analysis tools, a compartmentalised tutorial system and localisation resources. These are evolving alongside the experimental models; see the [Software directory](Software/) and [GUI source package](Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/) for implementation details.

For reproducible work, record the hardware revision, firmware and GUI version or commit, protocol parameters, units, timing information and analysis settings together with the data. Model time, wall-clock time and acquisition sampling should not be assumed to be interchangeable.

## Education and outreach

Spikeling is intended to support active experimentation, including in settings where a conventional wet-lab practical is difficult to organise. Activities can progress from a first encounter with neuronal excitability to controlled comparisons, simple circuits and quantitative analysis.

The [Teaching Hub](Documentation/docs/teaching-hub/index.md) provides a curriculum framework spanning neurophysiology, instrumentation, sensory neuroscience, computation, data analysis and experimental methodology. Consult its [development status](Documentation/docs/teaching-hub/development-status.md) before planning a class: a catalogue entry is not necessarily a complete, validated teaching resource.

<table>
  <tr>
    <td width="50%"><img src="Documentation/Images/README/workshop-south-africa-2022.jpg" alt="Spikeling teaching workshop in South Africa"><br><sub>Teaching workshop, South Africa (2022).</sub></td>
    <td width="50%"><img src="Documentation/Images/README/workshop-ghana-2025.jpg" alt="Spikeling outreach demonstration in Ghana"><br><sub>School outreach, Ghana (2025).</sub></td>
  </tr>
  <tr>
    <td><img src="Documentation/Images/README/workshop-rwanda-2024.jpg" alt="Small-group practical in Rwanda"><br><sub>Small-group practical, Rwanda (2024).</sub></td>
    <td><img src="Documentation/Images/README/workshop-zambia-2025.jpg" alt="Hands-on experiment in Zambia"><br><sub>Hands-on experiments, Zambia (2025).</sub></td>
  </tr>
</table>

Educators are encouraged to adapt activities, document outcomes and share protocols, datasets and teaching material that others can reproduce.

## Hardware, firmware and software compatibility

Spikeling has several independent version identifiers. The platform generation, PCB revision, firmware source or release and desktop GUI release are not interchangeable. Read the PCB revision marking where available; the USB connector is an initial identification aid, not proof of the exact board revision. The shared desktop GUI is intended to support the hardware generations, but firmware and feature compatibility must be verified for each board.

| Hardware | Microcontroller and USB | Firmware source |
| --- | --- | --- |
| [Spikeling v3.2](Hardware/PCB/Spikeling%203.2/) — current design | ESP32-S3, native USB-C | [V3 firmware](Firmware/Spikeling_V3/) |
| [Spikeling v2.5](Hardware/PCB/Spikeling%202.5/) — earlier design | ESP32, Mini-USB via USB-to-UART | [V2.5 development firmware](Firmware/Spikeling_V2.5/) — M2.5 acquisition acceptance; broader qualification pending |
| Spikeling v2.0–v2.4 — archived hardware | ESP32, USB-to-UART | [V2 development firmware](Firmware/Spikeling_V2/) — H7 functional acceptance on representative V2.2; electrical acceptance blocked |
| Spikeling V4 — future generation | Not yet documented | Not yet documented |

- **Desktop GUI:** use the [latest stable release](https://github.com/OpenSourceNeuro/Spikeling/releases/latest) for ordinary installation, or the [source version declaration](Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/version.py) when building from source.
- **Firmware:** use the target matching your hardware and confirm feature and protocol compatibility before updating.
- **Documentation:** the [published MkDocs site](https://opensourceneuro.github.io/Spikeling/) may differ from the source on a development branch.

The original V2.5 firmware is preserved in [Documentation/Archives](Documentation/Archives/Spikeling%20v2.5/Firmware/Spikeling_V2.5/).
The modernised V2 target has [H7 functional acceptance](Firmware/V2-H7-migration-acceptance.md)
on representative V2.2-class hardware, and the separate V2.5 target has
[M2.5 acquisition acceptance](Firmware/V2-M2.5-acquisition-acceptance.md).
These are scoped development qualification records, not electrical
certification or comprehensive validation of every board revision.

**Legacy electrical restriction:** original, unremediated 5 V V2.0–V2.4
interfaces must not be powered or used for firmware upload until the
relevant ESP32 logic-level compatibility issues have been addressed and
independently checked. See the [V2 target notes](Firmware/Spikeling_V2/README.md).

The final audit retains the existing electrical hardware revisions.
The ongoing V2.5 through-hole redesign is excluded from this release
scope. See [Hardware qualification and known limitations](Hardware/KNOWN_LIMITATIONS.md).
No blanket guarantee of feature parity between generations or development
and released components is implied by this table.

## Repository guide

| Directory | Contents |
| --- | --- |
| [Software](Software/) | PySide6 desktop GUI, scientific simulation and analysis modules, tests, translations, packaging configuration and a separate Android project |
| [Hardware](Hardware/) | PCB design sources, revision-specific production files, bills of materials and mechanical design resources |
| [Firmware](Firmware/) | Board-specific Arduino/C++ firmware and bundled libraries |
| [Documentation](Documentation/) | MkDocs source, reference material, experiments, teaching resources and archived designs |

The [published documentation](https://opensourceneuro.github.io/Spikeling/) is the primary user guide. For source development, use the matching files on your checked-out branch. Some detailed reference pages remain under development.

## Scientific provenance and citation

If you use Spikeling in academic work, please cite the original publication and identify the hardware, firmware and software versions used in your work.

- Baden T, James B, Zimmermann MJY, Bartel P, Grijseels D, Euler T, Lagnado L, Maravall M. (2018). **Spikeling: A low-cost hardware implementation of a spiking neuron for neuroscience teaching and outreach.** *PLOS Biology*, 16(10), e2006760. [DOI: 10.1371/journal.pbio.2006760](https://doi.org/10.1371/journal.pbio.2006760).
- Izhikevich EM (2003). **Simple model of spiking neurons.** *IEEE Transactions on Neural Networks*, 14(6), 1569–1572. [DOI: 10.1109/TNN.2003.820440](https://doi.org/10.1109/TNN.2003.820440).

These papers establish the original platform and model foundations. Subsequent extensions should be cited and evaluated against their own implementation, scientific references and validation evidence.

## Contributing

Spikeling welcomes contributions to hardware, firmware, software, scientific models, documentation and teaching resources.

- [Report a bug or propose an improvement](https://github.com/OpenSourceNeuro/Spikeling/issues).
- [Submit a focused pull request](https://github.com/OpenSourceNeuro/Spikeling/pulls) with a description, reproducible evidence and any necessary documentation updates.
- Share exercises, neuron presets, stimulus protocols, datasets or analysis workflows with clear learning objectives and version information.

For bug reports, include your operating system, board revision (if applicable), firmware and GUI versions or commit hashes, steps to reproduce, expected versus observed behaviour, and relevant logs or recordings. Remove personal information from shared data.

For scientific changes, document assumptions, units, test conditions, validation evidence and known limitations. For documentation changes, follow the [README conventions](.github/README_STYLE.md).

## Licences and acknowledgements

- **Software and firmware:** [GPL-3.0-or-later](LICENSES/GPL-3.0-or-later.txt), subject to applicable file-level and third-party notices.
- **Hardware:** CERN Open Hardware Licence Version 2 — Strongly Reciprocal ([CERN-OHL-S-2.0](LICENSES/CERN-OHL-S-2.0.txt)). See the [definitive CERN licence resources](https://cern-ohl.web.cern.ch/) and applicable design-file notices.

- **Documentation and original teaching material:** [CC BY-SA 4.0](LICENSES/CC-BY-SA-4.0.txt), for first-party material the project is entitled to license.

The licences apply to their respective components. Preserve applicable notices; third-party material, archives, data, graphical assets and trademarks are not automatically relicensed. See the [repository licensing policy](LICENSING.md) for scope, exclusions and contribution requirements.

The modern Spikeling platform is developed by Maxime J. Y. Zimmermann under Open Source Neuro, building on the original collaborative Baden Lab project initiated by Tom Baden. Paul Rignanese contributes software development; Artemis Koumoundourou co-authors educational material and contributes teaching feedback; Lucia Zanetti contributes testing and teaching feedback; A. Berenger contributes logo and acrylic cover artwork. See [authors and contributors](AUTHORS.md), [project provenance](PROVENANCE.md), [citation metadata](CITATION.cff) and the [preliminary third-party register](THIRD_PARTY_NOTICES.md). We acknowledge the wider community of original authors, contributors, educators and students.

[Open Source Neuro](https://www.opensourceneuro.com/) · [Documentation](https://opensourceneuro.github.io/Spikeling/) · [GitHub Releases](https://github.com/OpenSourceNeuro/Spikeling/releases)
