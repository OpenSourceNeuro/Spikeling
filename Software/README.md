<img align="left" src="../Documentation/Images/README/spikeling-logo.png" alt="Spikeling logo" width="160">

<h1 align="center">Spikeling Software</h1>
<p align="center"><strong>Experiment, simulate, record and analyse neuronal activity</strong></p>
<p align="center">The shared desktop application and software development resources for Spikeling.</p>
<br clear="all">

<p align="center">
  <a href="https://github.com/OpenSourceNeuro/Spikeling/releases/latest"><img src="https://img.shields.io/github/v/release/OpenSourceNeuro/Spikeling?label=Desktop%20GUI" alt="Latest stable GUI release"></a>
  <a href="GUI%20-%20PyQt6-PySide6/requirements.txt"><img src="https://img.shields.io/badge/GUI-PySide6-073642" alt="PySide6 desktop application"></a>
  <a href="GUI%20-%20PyQt6-PySide6/requirements-build.txt"><img src="https://img.shields.io/badge/build-Python%203.12-268BD2" alt="Python 3.12 reference build environment"></a>
  <a href="../LICENSES/GPL-3.0-or-later.txt"><img src="https://img.shields.io/badge/licence-GPL--3.0--or--later-586E75" alt="Software licence GPL-3.0-or-later"></a>
</p>

<p align="center">
  <a href="../">Home</a> · <strong>Software</strong> · <a href="../Hardware/">Hardware</a> · <a href="../Firmware/">Firmware</a> · <a href="../Documentation/">Documentation</a>
</p>

The **Spikeling Desktop GUI** is a cross-platform experimental environment for neuroscience teaching and outreach. It connects physical model neurons to live acquisition and analysis, provides hardware-free emulation, and introduces simulated calcium imaging and extracellular recordings. A separate Android source project is also available in this directory.

> [!NOTE]
> This page describes the development source in this checkout. A published GUI release may not contain every feature shown here. The application models neuronal activity and measurement processes; it is not a clinical instrument or a biological electrophysiology acquisition system.

## Start here

| Objective | Resource |
| --- | --- |
| Install the desktop application | [Latest stable GUI release](https://github.com/OpenSourceNeuro/Spikeling/releases/latest) · [Installation guide](../Documentation/docs/quickstart/install-gui.md) |
| Connect a physical Spikeling | [Hardware setup](../Documentation/docs/quickstart/hardware-setup.md) · [First experiment](../Documentation/docs/quickstart/first-experiment.md) |
| Experiment without hardware | [Neuron Emulator](#neuron-emulator) |
| Analyse recorded data | [Data analysis](#data-analysis) |
| Prepare a teaching practical | [Teaching Hub](../Documentation/docs/teaching-hub/index.md) |
| Develop the desktop GUI | [Running from source](#running-from-source) · [Desktop architecture](#desktop-architecture) |
| Explore the Android project | [Android application](#android-application) |

## Install and launch

Download the archive for your operating system and CPU architecture from [GitHub Releases](https://github.com/OpenSourceNeuro/Spikeling/releases/latest). Windows, macOS and Linux builds are produced by the [release workflow](../.github/workflows/build.yml); check the selected release for the actual assets and platform requirements.

1. Extract the archive into a writable directory.
2. Launch the Spikeling executable. On macOS or Linux, if the extracted executable lacks permission to run, use `chmod +x Spikeling` in its directory, then `./Spikeling`.
3. For a hardware experiment, connect your board with a data-capable USB cable, open Neuron Interface, select the serial port and click **Connect**. For a software-only experiment, open Neuron Emulator and start its simulation instead.
4. Select a neuron preset, apply a controlled input and observe the membrane-voltage and stimulus traces. Choose a recording folder and filename before recording; stop the recording before closing or moving the files.

If a board is not detected, check the cable, serial-port permissions and generation-specific driver requirements. Close other applications using the same serial port. Do not flash firmware simply to launch the emulator. See the [quickstart troubleshooting guide](../Documentation/docs/quickstart/troubleshooting.md).

## Desktop application

### Neuron Interface

The Neuron Interface connects to a physical Spikeling and provides real-time signal visualisation, experiment control and recording. Learners can examine firing patterns, excitability, adaptation, synaptic integration and responses to current injection or light stimulation. Compatible firmware also supports current-clamp and voltage-clamp modelling, short-term plasticity and probabilistic-release or pharmacology-related experiments.

<p align="center"><img src="../Documentation/Images/README/neuron-interface.png" alt="Spikeling Desktop GUI Neuron Interface" width="900"></p>
<p align="center"><sub>Neuron Interface — live signals and experimental controls.</sub></p>

<p align="center"><img src="../Documentation/Images/README/voltage-clamp.png" alt="Spikeling simulated voltage-clamp interface" width="900"></p>
<p align="center"><sub>Voltage-clamp modelling — command and response on compatible firmware.</sub></p>

Advanced model functionality and its validation status depend on the firmware and GUI revision. A simulated clamp current must not be interpreted as a measurement from a living cell.

### Neuron Emulator

The emulator provides an interactive model neuron without a physical board. Use it for demonstrations, remote learning, protocol design and development. It supports model parameter exploration, stimulus application and recording. It does not reproduce all electrical properties of a physical Spikeling, including converter behaviour, physical inter-unit coupling or USB acquisition timing.

<p align="center"><img src="../Documentation/Images/README/neuron-emulator.png" alt="Spikeling Neuron Emulator" width="900"></p>
<p align="center"><sub>Neuron Emulator — model-neuron experimentation without a physical board.</sub></p>

### Imaging Simulation

The imaging environment maps model activity to simulated calcium dynamics and indicator-dependent fluorescence. Students can investigate indicator properties, temporal sampling, noise, saturation and bleaching, and compare indirect optical readouts with the model activity that produced them.

<p align="center"><img src="../Documentation/Images/README/imaging-simulation.png" alt="Calcium and fluorescence simulation in the Spikeling GUI" width="900"></p>
<p align="center"><sub>Imaging Simulation — simulated membrane, calcium and fluorescence signals.</sub></p>

### Extracellular recording simulation

The extracellular environment introduces multichannel simulated signals, electrode geometry, referencing, filtering and spike detection. The development application supports recording sessions and offline analysis, allowing learners to compare detection settings and waveform measurements while retaining acquisition context. Spatial or biological-reference models must be interpreted within their documented validation scope.

<p align="center"><img src="../Documentation/Images/README/extracellular-scope.png" alt="Simulated multichannel extracellular recording in Spikeling" width="900"></p>
<p align="center"><sub>Extracellular Scope — simulated electrode signals, not biological recordings.</sub></p>

### Data analysis

The three analysis environments connect experimental design to quantitative interpretation. Availability of individual operations depends on the selected release and recording format.

| Environment | Development capabilities |
| --- | --- |
| Electrophysiology | Recording inspection, spike timing and rasters, alignment and averaging, step summaries, stimulus-triggered comparisons, train analysis and spike-triggered averaging |
| Imaging | Signal processing, transient measurements, alignment and averaging, comparisons and inference of activity from fluorescence |
| Extracellular | Session inspection, offline referencing and filtering, event detection, waveform measurements and comparison of detection or processing choices |

A common learning objective is to compare results under controlled conditions, document processing parameters, retain source data and consider limitations rather than accepting an automated measurement uncritically.

#### Electrophysiology data analysis

<p align="center"><img src="../Documentation/Images/README/electrophysiology-analysis.png" alt="Electrophysiology Data Analysis page" width="900"></p>
<p align="center"><sub>Electrophysiology Data Analysis — inspect and quantify neuronal recordings.</sub></p>

<p align="center"><img src="../Documentation/Images/README/electrophysiology-analysis-compare.png" alt="Electrophysiology Data Analysis comparison page" width="900"></p>
<p align="center"><sub>Compare — evaluate differences between recorded experimental conditions.</sub></p>

#### Imaging data analysis

<p align="center"><img src="../Documentation/Images/README/imaging-analysis.png" alt="Imaging Data Analysis page" width="900"></p>
<p align="center"><sub>Imaging Data Analysis — investigate simulated fluorescence recordings.</sub></p>

#### Extracellular data analysis

<p align="center"><img src="../Documentation/Images/README/extracellular-analysis.png" alt="Extracellular Data Analysis page" width="900"></p>
<p align="center"><sub>Extracellular Data Analysis — inspect recorded sessions, process multichannel signals and analyse detected events.</sub></p>

### Experimental design tools and tutorials

| Tool | Purpose |
| --- | --- |
| Neuron Generator | Explore Izhikevich parameters and create reusable neuron presets. |
| Stimulus Generator | Design and preview current or light stimulation protocols, including steps, periodic waveforms and noise-like inputs. |
| Tutorials | Guided, thematic activities for neuron interaction, emulation, data analysis and imaging; use the catalogue associated with the relevant modality. |
| Settings | Configure appearance and available language catalogues; use Apply to commit preferences. |
| About / GitHub | Project information, source links and release information. |

#### Neuron and Stimulus Generators

<p align="center"><img src="../Documentation/Images/README/neuron-generator.png" alt="Neuron Generator" width="900"></p>
<p align="center"><sub>Neuron Generator — explore model parameters and firing regimes.</sub></p>

<p align="center"><img src="../Documentation/Images/README/stimulus-generator.png" alt="Stimulus Generator" width="900"></p>
<p align="center"><sub>Stimulus Generator — define and preview an experimental protocol.</sub></p>

#### Guided tutorials

<p align="center"><img src="../Documentation/Images/README/tutorials.png" alt="Spikeling tutorial interface" width="900"></p>
<p align="center"><sub>Guided tutorials — thematic activities within the application.</sub></p>

## Hardware and firmware compatibility

The desktop application is a shared software project across hardware generations. This does not imply feature parity or universal protocol compatibility across all board and firmware revisions.

| Board generation | Firmware target | Connection |
| --- | --- | --- |
| Spikeling V2 (v2.5) | [Spikeling_V2.5](../Firmware/Spikeling_V2.5/) | USB-to-UART (CP210x) |
| Spikeling V3 (v3.2) | [Spikeling_V3](../Firmware/Spikeling_V3/) | ESP32-S3 native USB |
| Spikeling V4 | Not yet documented | Future shared GUI support intended |
| No physical board | None | Neuron Emulator |

Check [Hardware](../Hardware/) and [Firmware](../Firmware/) before flashing or testing generation-specific features. Record the hardware revision, firmware source or release, GUI version, relevant acquisition settings and recording schema when sharing results. See [GUI version declaration](GUI%20-%20PyQt6-PySide6/spikeling_gui/version.py) for the version of the checked-out source; use [Releases](https://github.com/OpenSourceNeuro/Spikeling/releases) to identify published binaries.

## Running from source

The desktop application uses **PySide6** (Qt for Python), despite the historical directory name `GUI - PyQt6-PySide6`. Python 3.12 is the reference environment used by the release workflow. Install Python before following these commands. Run them from the repository root.

### Windows (PowerShell)

```powershell
cd "Software/GUI - PyQt6-PySide6"
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe Main.py
```

### macOS and Linux (shell)

```bash
cd "Software/GUI - PyQt6-PySide6"
python3.12 -m venv .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python Main.py
```

The explicit virtual-environment interpreter avoids activation and PowerShell execution-policy issues. Native Qt platform libraries or serial-port permissions may need to be configured on Linux. Do not run the GUI as root to bypass port permissions.

Runtime dependencies are maintained in [requirements.txt](GUI%20-%20PyQt6-PySide6/requirements.txt): PySide6 for the interface, PyQtGraph for plotting, NumPy and SciPy for numerical processing, pandas for tabular data and PySerial for board communication. [requirements-build.txt](GUI%20-%20PyQt6-PySide6/requirements-build.txt) adds PyInstaller for packaging. Use the version pins in those files instead of independently installing the latest packages.

## Desktop architecture

The desktop code is organised into a Python package with feature-specific controllers and shared services. The [desktop source directory](GUI%20-%20PyQt6-PySide6/) contains:

```text
GUI - PyQt6-PySide6/
├── Main.py                     # application entry point
├── spikeling_gui/
│   ├── main_window.py          # window and feature integration
│   ├── navigation.py           # application navigation
│   ├── appearance/             # themes, styling and dialogs
│   ├── features/               # experimental pages and analysis
│   ├── hardware/               # serial, discovery and protocol
│   ├── plotting/                # shared plotting utilities
│   ├── ui/
│   │   ├── forms/               # editable Qt Designer forms
│   │   └── generated/           # generated Python UI and resources
│   ├── widgets/                 # shared UI components
│   ├── updates/                 # update management
│   ├── paths.py                 # asset and writable-data paths
│   ├── preferences.py           # application preferences
│   └── version.py               # application version
├── Data/                       # portable teaching and recording data
├── resources/                  # graphical and application assets
├── resources.qrc               # Qt resource manifest
├── translations/               # Qt translation source and catalogues
├── tools/                      # development utilities
├── tests/                      # automated regression tests
├── requirements.txt
├── requirements-build.txt
└── Spikeling-*.spec             # platform-specific packaging
```

### Feature modules

| Package under `spikeling_gui/features/` | Responsibility |
| --- | --- |
| [neuron_interface](GUI%20-%20PyQt6-PySide6/spikeling_gui/features/neuron_interface/) | Physical-board interaction and acquisition |
| [emulator](GUI%20-%20PyQt6-PySide6/spikeling_gui/features/emulator/) | Hardware-free model experiments |
| [electrophysiology_data_analysis](GUI%20-%20PyQt6-PySide6/spikeling_gui/features/electrophysiology_data_analysis/) | Neuronal recording analysis |
| [imaging](GUI%20-%20PyQt6-PySide6/spikeling_gui/features/imaging/) · [imaging_data_analysis](GUI%20-%20PyQt6-PySide6/spikeling_gui/features/imaging_data_analysis/) | Calcium and fluorescence simulation and analysis |
| [extracellular](GUI%20-%20PyQt6-PySide6/spikeling_gui/features/extracellular/) | Simulated scope, geometry, acquisition, recording and offline processing |
| [neuron_generator](GUI%20-%20PyQt6-PySide6/spikeling_gui/features/neuron_generator/) · [stimulus_generator](GUI%20-%20PyQt6-PySide6/spikeling_gui/features/stimulus_generator/) | Preset and protocol design |
| [tutorials](GUI%20-%20PyQt6-PySide6/spikeling_gui/features/tutorials/) · [settings](GUI%20-%20PyQt6-PySide6/spikeling_gui/features/settings/) · [about](GUI%20-%20PyQt6-PySide6/spikeling_gui/features/about/) | Guided learning, preferences and project information |

The [hardware package](GUI%20-%20PyQt6-PySide6/spikeling_gui/hardware/) separates board discovery, connection supervision, serial communication and protocol handling from the feature pages. Firmware and GUI protocol changes should be reviewed together. Keep model time, wall-clock time, acquisition timestamps and display refresh rates distinct.

### GUI development

Edit layout sources in [`ui/forms/`](GUI%20-%20PyQt6-PySide6/spikeling_gui/ui/forms/) with Qt Designer. The corresponding Python classes are in [`ui/generated/`](GUI%20-%20PyQt6-PySide6/spikeling_gui/ui/generated/). Regenerate the affected forms with `pyside6-uic` from the same PySide6 environment, preserving package-relative resource imports. Regenerate `resources_rc.py` with `pyside6-rcc` when the Qt resource manifest changes. Review generated diffs before committing; avoid maintaining independent changes to generated layout code that will disappear on regeneration.

Keep event handling and scientific processing in the relevant feature or shared service rather than in generated forms. Use the existing appearance, widget and localisation utilities for new controls, dialogs and labels. Check the layout in both themes and at realistic window sizes.

## Data and resources

Spikeling uses a portable `Data/` directory beside `Main.py` or the packaged executable. Development and release archives produced by the build workflow include approved committed contents of `Data/` beside the executable, excluding every entry below `Data/Recordings/`. The workflow also creates the standard `Neurons`, `Stimuli`, `Recordings` and `Tutorials` directories when empty. The portable directory is distinct from bundled read-only resources, which are resolved through [`paths.py`](GUI%20-%20PyQt6-PySide6/spikeling_gui/paths.py).

| Directory or format | Use |
| --- | --- |
| `Data/Neurons/` | Neuron parameter sets; initially empty unless presets are committed |
| `Data/Recordings/` | Default recording location; choose a writable destination for experiments |
| `Data/Stimuli/` | Stimulus protocols; initially empty unless examples are committed |
| `Data/Tutorials/` | Committed tutorial resources, including provenance-labelled synthetic demonstration data |
| `resources/` and `resources.qrc` | Application assets and Qt resources |
| CSV recordings | Portable time-series data for external analysis |
| `.spikeling` sessions | Development extracellular recording format with acquisition and event context; retain the complete session |

Do not modify raw recordings during analysis. Save processing outputs separately; preserve associated metadata and event data. Check the recording schema, units and timestamps before comparing sessions or loading data into external tools. See [Recording and export](../Documentation/docs/user-guide/recording-and-export.md).

## Localisation

English is the base language. French, Greek, Italian, Spanish and German Qt catalogues are present in [`translations/`](GUI%20-%20PyQt6-PySide6/translations/). The development tree also contains Tengwar catalogue and font tooling; Tengwar is a script representation, not an additional natural-language translation. The presence of a catalogue or flag icon does not establish complete translation coverage or availability in every release. The Settings page and application preference code determine which options can actually be selected.

Maintain editable `.ts` files and their compiled `.qm` counterparts. Preserve scientific notation, variables, placeholders, units, shortcuts and links. Use `pyside6-lrelease` to compile a changed Qt catalogue and test switching languages, layout sizing and persistence. For Tengwar-specific development, consult [`tools/tengwar_catalogue.py`](GUI%20-%20PyQt6-PySide6/tools/tengwar_catalogue.py) and the corresponding catalogue tests; do not overwrite transcribed text with ordinary automated translation.

## Testing and validation

The [tests directory](GUI%20-%20PyQt6-PySide6/tests/) contains regression coverage for neuron presets, localisation, tutorials, imaging analysis, extracellular acquisition, geometry, session recording and offline processing.

From the desktop source directory, with the runtime environment active (or use its interpreter explicitly):

```bash
python -m pip install pytest
python -m pytest tests
```

For GUI tests on a headless Linux environment, try `QT_QPA_PLATFORM=offscreen python -m pytest tests`; tests requiring an actual display or hardware may need a different environment. Use a disposable test environment and preserve experimental recordings. Where a feature test fails, inspect the affected test and its fixtures rather than treating a partial test run as complete acceptance.

Before publishing changes, manually verify the affected workflows: application launch, connect/disconnect, recording finalisation, numerical or protocol behaviour, theme and language switching, and representative packaged builds. Hardware-specific acceptance must use the correct physical board and firmware; software tests alone do not establish scientific validation.

## Packaging and releases

Install the build requirements into the same Python environment, then select the spec file for the operating system on which you are building:

```bash
python -m pip install -r requirements-build.txt
python -m PyInstaller --clean Spikeling-win.spec   # Windows
python -m PyInstaller --clean Spikeling-mac.spec   # macOS
python -m PyInstaller --clean Spikeling-linux.spec # Linux
```

Run only the command for your current platform. PyInstaller builds are platform-specific. See the [build workflow](../.github/workflows/build.yml) and [packaging guide](../Documentation/docs/gui/packaging.md). `tools/package_release.py` builds architecture-labelled archives from the executable and committed teaching data, excluding even tracked recording contents. Distributed recordings must instead be reviewed teaching assets in an appropriate non-recording directory. Updates never publish into current or legacy recording namespaces; other managed data, including tutorials, are add-only.

The workflow assembles three platform ZIPs, an independent Windows recovery executable and `SHA256SUMS.txt`. Branch dispatch produces artifacts only; tag builds enforce embedded-version identity and publish a complete verified draft. Test extracted packages and review the exact candidate before tagging. The transactional updater has passed native Windows frozen acceptance and unscoped production HTTPS installation from CI #114 to stable v3.2.1. Stable v3.2.1 enables user-confirmed installation of newer compatible stable releases for eligible native Windows x86-64 frozen builds. The qualification pre-release retains its disabled gate. Use manual installation for older gate-disabled builds and unsupported platforms. See [Updater qualification and recovery](../Documentation/docs/gui/updater-qualification.md) for evidence, recovery and remaining limitations.

## Android application

[`App - AndroidStudioProjects/`](App%20-%20AndroidStudioProjects/) contains a separate Android Studio / Gradle source project. Open that directory in Android Studio for mobile development. It is not required for desktop installation or board experiments. Its current distribution, device compatibility and feature parity with the desktop GUI are not established by this README.

## Contributing

Contributions are welcome in experimental workflows, numerical analysis, usability, serial communication, accessibility, localisation, tutorials and packaging. Open an [issue](https://github.com/OpenSourceNeuro/Spikeling/issues) or a focused [pull request](https://github.com/OpenSourceNeuro/Spikeling/pulls).

Include the GUI version or commit, operating system, hardware and firmware revision if relevant, a reproducible procedure, expected and observed behaviour, and relevant logs or screenshots. For scientific or acquisition changes, document parameters, units, assumptions, fixtures and the scope of validation. For interface changes, review layout and tooltips, both themes and translations, and keep editable and generated UI files consistent.

Further resources: [Teaching Hub](../Documentation/docs/teaching-hub/index.md) · [Full documentation](https://opensourceneuro.github.io/Spikeling/) · [Scientific provenance and acknowledgements](../#scientific-provenance-and-citation).

## Licence

Project software is distributed under [GNU General Public License v3.0 or later (GPL-3.0-or-later)](../LICENSES/GPL-3.0-or-later.txt), subject to file-level and third-party notices. Hardware is licensed separately under CERN-OHL-S-2.0. See the [main README](../) for attribution and citation guidance.

Original rights-cleared documentation prose is licensed under [CC BY-SA 4.0](../LICENSES/CC-BY-SA-4.0.txt); design files, software, firmware and third-party materials retain their own terms. See the [repository licensing policy](../LICENSING.md).

Principal desktop GUI developer: Maxime J. Y. Zimmermann, with software contributions by Paul Rignanese. See [authors and contributors](../AUTHORS.md) and the [preliminary third-party register](../THIRD_PARTY_NOTICES.md).
