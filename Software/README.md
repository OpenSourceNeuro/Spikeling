<img align="left" src="../Documentation/Images/README/spikeling-logo.png" alt="Spikeling logo" width="160">

<a name="spikeling-software"></a>

<h1 align="center">Spikeling Software</h1>
<p align="center"><strong>Experiment, simulate, record and analyse neuronal activity</strong></p>
<p align="center">The shared desktop application and software development resources for Spikeling.</p>
<br clear="all">

<p align="center">
  <a href="https://github.com/OpenSourceNeuro/Spikeling/releases/tag/v3.2.1"><img src="https://img.shields.io/badge/Desktop%20GUI-v3.2.1-268BD2" alt="Published desktop GUI v3.2.1"></a>
  <a href="GUI%20-%20PyQt6-PySide6/requirements.txt"><img src="https://img.shields.io/badge/GUI-PySide6-073642" alt="PySide6 desktop application"></a>
  <a href="GUI%20-%20PyQt6-PySide6/requirements-build.txt"><img src="https://img.shields.io/badge/build-Python%203.12-268BD2" alt="Python 3.12 reference build environment"></a>
  <a href="../LICENSES/GPL-3.0-or-later.txt"><img src="https://img.shields.io/badge/licence-GPL--3.0--or--later-586E75" alt="Software licence GPL-3.0-or-later"></a>
</p>

<p align="center">
  <a href="../">Home</a> · <strong>Software</strong> · <a href="../Hardware/">Hardware</a> · <a href="../Firmware/">Firmware</a> · <a href="../Documentation/">Documentation</a> · <a href="../Archives/">Archives</a> · <a href="../Distribution/">Distribution</a> · <a href="../Governance/">Governance</a>
</p>

The **Spikeling Desktop GUI** is a cross-platform experimental environment for neuroscience teaching and outreach. It connects physical model neurons to live acquisition and analysis, provides hardware-free emulation, and introduces simulated calcium imaging and extracellular recordings. A separate Android source project is also available in this directory as a future-development placeholder.

> [!NOTE]
> This page describes the development source in this checkout. Screenshots illustrate the interface and may reflect earlier revisions; a published GUI release may not contain every feature shown here. The application models neuronal activity and measurement processes; it is not a clinical instrument or a biological electrophysiology acquisition system.

> [!IMPORTANT]
> The existing v3.2.1 desktop release remains available. The [desktop build and release workflow](../.github/workflows/build.yml) is disabled; new binary publication is blocked pending [redistribution review](../Governance/REDISTRIBUTION.md). Availability of editable source does not establish complete corresponding-source delivery for a binary.

## Start here

| Objective | Resource |
| --- | --- |
| Install the desktop application | [Desktop downloads and checksums](#desktop-downloads) · [Installation guide](../Documentation/docs/quickstart/install-gui.md) |
| Connect an appropriately commissioned physical board | [Compatibility and limitations](#hardware-and-firmware-compatibility) · [Hardware setup](../Documentation/docs/quickstart/hardware-setup.md) · [First experiment](../Documentation/docs/quickstart/first-experiment.md) |
| Experiment without hardware | [Neuron Emulator](#neuron-emulator) |
| Analyse recorded data | [Data analysis](#data-analysis) |
| Prepare a teaching practical | [Teaching Hub](../Documentation/docs/teaching-hub/index.md) |
| Develop the desktop GUI | [Running from source](#running-from-source) · [Desktop architecture](#desktop-architecture) |
| Explore the Android project | [Android application](#android-application) |
| Identify source matching a published desktop package | [Historical source and licence assistance](../Distribution/V3.2.1-SOURCE-ASSISTANCE.md) · [Distribution index](../Distribution/) · [Redistribution](../Governance/REDISTRIBUTION.md) |

## Desktop downloads

The currently published desktop GUI release is [v3.2.1](https://github.com/OpenSourceNeuro/Spikeling/releases/tag/v3.2.1). Select the archive matching your operating system and CPU architecture and verify its SHA-256 digest against the [published hashes](https://github.com/OpenSourceNeuro/Spikeling/releases/download/v3.2.1/SHA256SUMS.txt) before extraction.

| Platform | Desktop archive |
| --- | --- |
| Windows x86-64 | [Spikeling-v3.2.1-Windows-x86_64.zip](https://github.com/OpenSourceNeuro/Spikeling/releases/download/v3.2.1/Spikeling-v3.2.1-Windows-x86_64.zip) |
| Linux x86-64 | [Spikeling-v3.2.1-Linux-x86_64.zip](https://github.com/OpenSourceNeuro/Spikeling/releases/download/v3.2.1/Spikeling-v3.2.1-Linux-x86_64.zip) |
| macOS ARM64 (Apple silicon) | [Spikeling-v3.2.1-macOS-arm64.zip](https://github.com/OpenSourceNeuro/Spikeling/releases/download/v3.2.1/Spikeling-v3.2.1-macOS-arm64.zip) |

The [independent Windows x86-64 recovery executable](https://github.com/OpenSourceNeuro/Spikeling/releases/download/v3.2.1/Spikeling-Recovery-v3.2.1-Windows-x86_64.exe) is for recovery, not normal GUI installation. See [Updater qualification and recovery](../Documentation/docs/gui/updater-qualification.md) before using it. Other OS or CPU combinations are not implied by this table.

For other desktop packages on [GitHub Releases](https://github.com/OpenSourceNeuro/Spikeling/releases), identify the exact package (source-only releases are not GUI installers) and match it to your board, firmware and teaching files. The v3.2.1 label was also used for an earlier 5 December 2026 build. The replacement packages published on 6 December have a recorded application source revision of [`737a7d3b`](https://github.com/OpenSourceNeuro/Spikeling/commit/737a7d3bb458b391e1a5af545a52ef8da961b16f). Consult the [version-specific source and licence assistance](../Distribution/V3.2.1-SOURCE-ASSISTANCE.md) for the replacement-package checksums, source access and notices, including the updated-link offline supplement and the preserved original download. If your digest differs or is unknown, follow the [historical request route](../Distribution/HISTORICAL-SOURCE-ASSISTANCE.md). This assistance is partial, not complete corresponding source or an assertion of redistribution compliance.

## Install and launch

Use the verified archive for your platform. A packaged application does not require separate Python or Python dependency installation. Consult the [installation guide](../Documentation/docs/quickstart/install-gui.md) for platform-specific details.

1. Extract the complete archive into a writable directory. Keep the executable and its accompanying `Data/` directory together. Back up existing recordings and settings before moving or updating an installation.
2. Launch the Spikeling executable. On macOS or Linux, if the extracted executable lacks permission to run, use `chmod +x Spikeling` in its directory, then `./Spikeling`.
3. For a hardware experiment, first establish the board revision and follow the [hardware limitations](../Hardware/KNOWN_LIMITATIONS.md) and [compatibility guidance](#hardware-and-firmware-compatibility). Only connect existing hardware independently commissioned for the intended configuration; do not connect a V3.2 battery or power/upload to unremediated original V2 boards. Open Neuron Interface, select the serial port and click **Connect**. For a hardware-free experiment, open Neuron Emulator and start its simulation instead.
4. Select a neuron preset, apply a controlled input and observe the membrane-voltage and stimulus traces. Choose a recording filename and check the destination shown before recording; stop and finalise the recording before closing or moving files. The current shared recording controls use `Data/Recordings/`; **Open folder** opens that destination, rather than selecting another one. Older releases may behave differently.

If an appropriately commissioned board is not detected, check the cable, serial-port permissions and generation-specific driver requirements. Close other applications using the same serial port. Do not flash firmware simply to launch the emulator. See the [quickstart troubleshooting guide](../Documentation/docs/quickstart/troubleshooting.md).

## Desktop application

### Neuron Interface

The Neuron Interface connects to compatible physical Spikeling hardware and provides real-time signal visualisation, experiment control and recording. Learners can examine firing patterns, excitability, adaptation, synaptic integration and responses to current injection or light stimulation. Compatible firmware also supports current-clamp and voltage-clamp modelling, short-term plasticity and probabilistic-release or pharmacology-related experiments.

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

> [!IMPORTANT]
> Original, unremediated 5 V V2.0–V2.4 interfaces must not be powered or used for firmware upload pending independently verified electrical remediation. V2.5 hardware is an unmanufactured through-hole development design (ESP32-WROOM-32 planned, no battery circuit). V3.2 is a documented reference design with a known battery-circuit defect: no battery operation; USB-only use of existing units requires independent commissioning. V3.3 is a separate power-circuit correction in development. See [hardware limitations](../Hardware/KNOWN_LIMITATIONS.md) and [hardware readiness](../Governance/OSHWA_READINESS.md). No software test or firmware acceptance record constitutes electrical or manufacturing approval.

| Board or workflow | Firmware target | Connection / status |
| --- | --- | --- |
| [Spikeling V2.0–V2.4](../Archives/Spikeling_V2/) (historical) | [Spikeling_V2](../Firmware/Spikeling_V2/) — [H7 functional acceptance](../Firmware/V2-H7-migration-acceptance.md) on representative V2.2 | ESP32, USB-to-UART; original unremediated 5 V interfaces restricted |
| [Spikeling V2.5](../Hardware/Spikeling_V2/) (development; never manufactured, sold or used) | [Spikeling_V2.5](../Firmware/Spikeling_V2.5/) — [historical M2.5 acquisition record](../Firmware/V2-M2.5-acquisition-acceptance.md); actual test-board revision unconfirmed | ESP32-WROOM-32 planned; not a manufactured board |
| [Spikeling V3.2](../Hardware/Spikeling_V3/PCB/V3.2/) (reference design) | [Spikeling_V3](../Firmware/Spikeling_V3/) | ESP32-S3 native USB; known battery-circuit defect |
| [Spikeling V3.3](../Hardware/Spikeling_V3/) (development correction) | No separately qualified V3.3 firmware target identified | Successor design not qualified |
| Spikeling V4 | Not yet documented | Future generation |
| No physical board | None | Neuron Emulator |

Check [hardware status and electrical restrictions](../Hardware/#hardware-status-and-electrical-restrictions) and [Firmware](../Firmware/) before powering, connecting, flashing or testing generation-specific features. The [archived V2.5 firmware](../Documentation/Archives/Spikeling%20v2.5/Firmware/Spikeling_V2.5/) is an earlier development snapshot, not a field recovery target. Record the hardware revision, firmware source or release, GUI version and source commit or archive checksum, relevant acquisition settings and recording schema when sharing results. See the [GUI version declaration](GUI%20-%20PyQt6-PySide6/spikeling_gui/version.py) for the version string of the checked-out source; a matching version label alone does not establish binary correspondence.

## Desktop source

The [desktop source project](GUI%20-%20PyQt6-PySide6/) uses **PySide6** (Qt for Python), despite the historical directory name `GUI - PyQt6-PySide6`. Start at [`Main.py`](GUI%20-%20PyQt6-PySide6/Main.py) and the [pinned runtime requirements](GUI%20-%20PyQt6-PySide6/requirements.txt).

### Running from source

Python 3.12 is the reference development environment used by the historical release workflow. Install Python before following these commands. Use a disposable or dedicated source environment and run the commands from the repository root. Record the checked-out commit (`git rev-parse HEAD`) separately from the reported software version. Do not install dependencies into a shared interpreter or overwrite an existing validated environment. Stop on command failure.

#### Windows (PowerShell)

```powershell
cd "Software/GUI - PyQt6-PySide6"
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe Main.py
```

#### macOS and Linux (shell)

```bash
cd "Software/GUI - PyQt6-PySide6"
python3.12 -m venv .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python Main.py
```

The explicit virtual-environment interpreter avoids activation and PowerShell execution-policy issues. Native Qt platform libraries or serial-port permissions may need to be configured on Linux. Do not run the GUI as root to bypass port permissions.

Runtime dependencies are maintained in [requirements.txt](GUI%20-%20PyQt6-PySide6/requirements.txt): PySide6 for the interface, PyQtGraph for plotting, NumPy and SciPy for numerical processing, pandas for tabular data and PySerial for board communication. [requirements-build.txt](GUI%20-%20PyQt6-PySide6/requirements-build.txt) adds PyInstaller for packaging. Use the version pins in those files instead of independently installing the latest packages. These are direct requirements, not a complete transitive lockfile or proof of historical binary reproducibility. See the [development installation guide](../Documentation/docs/gui/install.md) for revision-specific details.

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

Spikeling uses a portable `Data/` directory beside `Main.py` or the packaged executable. The historical packaging configuration and [`tools/package_release.py`](GUI%20-%20PyQt6-PySide6/tools/package_release.py) assemble committed teaching data beside the executable, excluding every entry below `Data/Recordings/`, even if tracked. The packager also creates the standard `Neurons`, `Stimuli`, `Recordings` and `Tutorials` directories when empty. This describes the retained tooling and historical package layout, not authorisation to package or redistribute new files. The portable directory is distinct from bundled read-only resources, which are resolved through [`paths.py`](GUI%20-%20PyQt6-PySide6/spikeling_gui/paths.py).

| Directory or format | Use |
| --- | --- |
| `Data/Neurons/` | Neuron parameter sets; initially empty unless presets are committed |
| `Data/Recordings/` | Default recording location in the current shared controls; keep the directory writable and check the destination before recording |
| `Data/Stimuli/` | Stimulus protocols; initially empty unless examples are committed |
| `Data/Tutorials/` | Committed tutorial resources, including provenance-labelled synthetic demonstration data |
| `resources/` and `resources.qrc` | Application assets and Qt resources |
| CSV recordings | Portable time-series data for external analysis |
| `.spikeling` sessions | Development extracellular recording format with acquisition and event context; retain the complete session |

Do not modify raw recordings during analysis. Save processing outputs separately; preserve associated metadata and event data. Check the recording schema, units and timestamps before comparing sessions or loading data into external tools. See [Recording and export](../Documentation/docs/user-guide/recording-and-export.md).

## Localisation

English is the base language. French, Greek, Italian, Spanish, German and European Portuguese (`pt_PT`) Qt catalogues are present in [`translations/`](GUI%20-%20PyQt6-PySide6/translations/) and listed in the [application preferences](GUI%20-%20PyQt6-PySide6/spikeling_gui/preferences.py). The development tree also contains Tengwar catalogue and font tooling; Tengwar is a script representation, not an additional natural-language translation. The presence of a catalogue or flag icon does not establish complete translation coverage or availability in every release. The Settings page and application preference code determine which options can actually be selected.

Maintain editable `.ts` files and their compiled `.qm` counterparts. Preserve scientific notation, variables, placeholders, units, shortcuts and links. Use `pyside6-lrelease` to compile a changed Qt catalogue and test switching languages, layout sizing and persistence. For Tengwar-specific development, consult [`tools/tengwar_catalogue.py`](GUI%20-%20PyQt6-PySide6/tools/tengwar_catalogue.py) and the corresponding catalogue tests; do not overwrite transcribed text with ordinary automated translation.

## Testing and validation

The [tests directory](GUI%20-%20PyQt6-PySide6/tests/) contains regression coverage for neuron presets, localisation, tutorials, imaging analysis, extracellular acquisition, geometry, session recording and offline processing.

From the desktop source directory, with the runtime environment active (or use its interpreter explicitly):

```bash
python -m pip install pytest
python -m pytest tests
```

For GUI tests on a headless Linux environment, try `QT_QPA_PLATFORM=offscreen python -m pytest tests`; tests requiring an actual display or hardware may need a different environment. Use a disposable test environment and preserve experimental recordings. Where a feature test fails, inspect the affected test and its fixtures rather than treating a partial test run as complete acceptance.

Before any future software publication, manually verify the affected workflows: application launch, connect/disconnect with qualified hardware, recording finalisation, numerical or protocol behaviour, theme and language switching, and representative packaged builds when separately authorised. Hardware-specific acceptance must use the correct physical board and firmware; software tests alone do not establish scientific validation or redistribution compliance.

## Packaging and releases

> [!IMPORTANT]
> New desktop binary publication is blocked and the [GUI release workflow](../.github/workflows/build.yml) is disabled. The commands and workflow behaviour below are retained for historical reproducibility and separately authorised private engineering; they are not instructions to start a new build, re-enable CI, tag a release or distribute a package. See [redistribution status and obligations](../Governance/REDISTRIBUTION.md) and [third-party notices](../Governance/THIRD_PARTY_NOTICES.md).

The historical desktop reference build installed the pinned build requirements into a dedicated Python 3.12 environment and selected the platform-specific spec file:

```bash
python -m pip install -r requirements-build.txt
python -m PyInstaller --clean Spikeling-win.spec   # Windows
python -m PyInstaller --clean Spikeling-mac.spec   # macOS
python -m PyInstaller --clean Spikeling-linux.spec # Linux
```

PyInstaller builds are platform-specific. The independent Windows recovery specification is [`Spikeling-recovery-win.spec`](GUI%20-%20PyQt6-PySide6/Spikeling-recovery-win.spec). See the [historical build workflow](../.github/workflows/build.yml) and [packaging guide](../Documentation/docs/gui/packaging.md) for the configuration and prerequisites. `tools/package_release.py` builds architecture-labelled archives from the executable and committed teaching data, excluding even tracked recording contents. Data included for teaching must be reviewed and cleared for distribution under its own applicable terms, outside recording namespaces. The updater is designed to preserve current and legacy recordings; other managed data, including tutorials, use add-only merge behaviour. Preserve backups and consult the exact release evidence.

Historically the workflow assembled three platform ZIPs, an independent Windows recovery executable and `SHA256SUMS.txt`; branch dispatch produced review artifacts only, while tag builds enforced embedded-version identity and could publish a draft release. That workflow is now disabled. Do not run these publication routes or tag a release without a separate maintainer decision and completed applicable release review.

The [updater qualification record](../Documentation/docs/gui/updater-qualification.md) records native Windows frozen acceptance and the operator-reported unscoped production HTTPS installation from CI #114 to the earlier 5 December stable v3.2.1 build. The 6 December replacement packages carry the same version label but different digests; do not extend the earlier acceptance to the replacement payload solely on the basis of its tag. The release description and retained implementation provide user-confirmed installation of newer compatible stable releases for eligible native Windows x86-64 frozen builds. There is no new release authorisation and no guarantee of future automatic update eligibility. Use manual installation for older gate-disabled builds, ineligible releases and unsupported platforms. The qualification pre-release retains its disabled gate. See the [updater qualification and recovery record](../Documentation/docs/gui/updater-qualification.md) and [historical source assistance](../Distribution/V3.2.1-SOURCE-ASSISTANCE.md) to identify the relevant evidence and package.

## Android application

[`App - AndroidStudioProjects/`](App%20-%20AndroidStudioProjects/) contains a separate Android Studio / Gradle development project. It is a placeholder for future development, not a released or qualified mobile application. It is not required for desktop installation or board experiments. Its current distribution, device compatibility and feature parity with the desktop GUI are not established by this README.

## Contributing

Contributions are welcome in experimental workflows, numerical analysis, usability, serial communication, accessibility, localisation, tutorials and packaging. Open an [issue](https://github.com/OpenSourceNeuro/Spikeling/issues) or a focused [pull request](https://github.com/OpenSourceNeuro/Spikeling/pulls).

Include the GUI version or commit, operating system, hardware and firmware revision if relevant, a reproducible procedure, expected and observed behaviour, and relevant logs or screenshots. For scientific or acquisition changes, document parameters, units, assumptions, fixtures and the scope of validation. For interface changes, review layout and tooltips, both themes and translations, and keep editable and generated UI files consistent.

Further resources: [Teaching Hub](../Documentation/docs/teaching-hub/index.md) · [Full documentation](https://opensourceneuro.github.io/Spikeling/) · [Scientific provenance and acknowledgements](../#scientific-provenance-and-citation).

## Licence

Project software is distributed under [GNU General Public License v3.0 or later (GPL-3.0-or-later)](../LICENSES/GPL-3.0-or-later.txt), subject to file-level and third-party notices. Original hardware design is licensed separately under CERN-OHL-S-2.0, subject to design-specific and third-party notices. See the [main README](../) for attribution and citation guidance.

Original rights-cleared documentation prose is licensed under [CC BY-SA 4.0](../LICENSES/CC-BY-SA-4.0.txt); design files, software, firmware and third-party materials retain their own terms. See the [repository licensing policy](../Governance/LICENSING.md).

Principal desktop GUI developer: Maxime J. Y. Zimmermann, with software contributions by Paul Rignanese. See [authors and contributors](../Governance/AUTHORS.md), [project provenance](../Governance/PROVENANCE.md) and the [third-party notices](../Governance/THIRD_PARTY_NOTICES.md). The [redistribution register](../Governance/REDISTRIBUTION.md) and [historical desktop source assistance](../Distribution/V3.2.1-SOURCE-ASSISTANCE.md) record version-specific sources, notices and remaining obligations; a repository checkout is not automatically complete corresponding source for a packaged executable.
