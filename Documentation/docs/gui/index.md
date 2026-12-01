# GUI (Python)

The Spikeling desktop application is an experimental environment for model-neuron neuroscience. It provides hardware acquisition, software-only emulation, simulated calcium imaging and extracellular recording, experimental design tools, tutorials and offline analysis. It uses **PySide6 (Qt for Python)**, PyQtGraph and NumPy/SciPy/pandas; the historical directory name `GUI - PyQt6-PySide6` does not mean that both Qt bindings are required.

This developer overview describes the source at [`d0414d92`](https://github.com/OpenSourceNeuro/Spikeling/tree/d0414d929ed159027a60d3016fe23f8c4a1a94f5). The source declares application version `v3.2.0`; this is not a claim that a corresponding binary release has been published, or that every feature has passed hardware acceptance. For installation and experiments, start with the [Quickstart](../quickstart/index.md) and [User guide](../user-guide/index.md).

## Choose the appropriate desktop documentation

| If you need to ... | Read |
| --- | --- |
| Understand the application structure and lifecycle | This overview |
| Install a release or run from source | [Install](install.md) |
| Understand experimental controls and supported features | [Features](features.md) |
| Configure themes, languages and guided tutorials | [Settings, themes and language](settings-themes-language.md) |
| Understand model clocks, acquisition, rendering and recording scalability | [Performance, acquisition and rendering](performance-tips.md) |
| Build, package, distribute or update the desktop executable | [Packaging](packaging.md) |
| Maintain or extend the software and its scientific backends | [Developer notes](developer-notes.md) |

For an experiment, use the workspace guides rather than beginning with the implementation reference:

| Workspace | Operation | Analysis or export |
| --- | --- | --- |
| Neuron Interface | [Hardware interface](../user-guide/neuron-interface.md) | [Electrophysiology analysis](../data-analysis/index.md) |
| Neuron Emulator | [Emulator mode](../user-guide/emulator-mode.md) | [Electrophysiology analysis](../data-analysis/index.md) |
| Imaging | [Calcium imaging simulation](../user-guide/fluorescence-imaging-sim.md) | [Calcium imaging analysis](../data-analysis/fluorescence-analysis.md) |
| Extracellular | [Extracellular recording simulation](../user-guide/extracellular-simulation.md) | [Extracellular analysis](../data-analysis/extracellular-analysis.md) |

The [GUI controls reference](../reference/gui-controls-reference.md) routes readers to the relevant control descriptions. Use [Recording and export](../user-guide/recording-and-export.md) for recording lifecycle and file selection, and [Troubleshooting](../quickstart/troubleshooting.md) for operational problems.

## GUI overview

### Application architecture

The desktop application lives under `Software/GUI - PyQt6-PySide6/`. `Main.py` is the executable entry point and `spikeling_gui/` is the application package. The separate Android source project is outside this reference. The desktop application is a modular Qt Widgets application, not a browser application or a collection of independently launched laboratory programs.

```text
Main.py
spikeling_gui/
    main_window.py, splash.py, navigation.py
    features/          experimental and analysis controllers
    hardware/          serial transport, discovery and protocol
    plotting/          buffers and scope utilities
    appearance/        theme, palette, artwork and dialogs
    widgets/           shared controls and recording UI
    ui/forms/          editable Designer forms (.ui)
    ui/generated/      generated Python interfaces and resources
    updates/           release information and update handling
    paths.py, preferences.py, version.py
    neuron_csv.py, neuron_presets.py, speed_model.py
    stimulus_schedule.py, recording_metadata.py
resources/             loose application assets
translations/          language catalogues
Data/                  portable data directories
requirements.txt, requirements-build.txt
Spikeling-*.spec       platform-specific packaging definitions
tests/                 application regression tests
```

This abbreviated tree groups files by responsibility; it is not an exhaustive filesystem listing. Browse the [desktop source directory](https://github.com/OpenSourceNeuro/Spikeling/tree/d0414d929ed159027a60d3016fe23f8c4a1a94f5/Software/GUI%20-%20PyQt6-PySide6) and [software README](https://github.com/OpenSourceNeuro/Spikeling/blob/d0414d929ed159027a60d3016fe23f8c4a1a94f5/Software/README.md).

| Layer | Responsibility |
| --- | --- |
| Application shell | `Main.py`, `splash.py` and `main_window.py` create the application, windows and controllers and coordinate lifecycle events. |
| Composition and navigation | `navigation.py` constructs feature controllers, binds Qt signals and changes stacked-widget pages. |
| Presentation | `ui/forms`, `ui/generated`, `appearance`, `widgets` and `plotting` supply visual structure and reusable UI services. |
| Hardware | `hardware/serial_manager.py`, `connection_supervisor.py`, `spikeling_discovery.py`, `protocol.py` and `acquisition_diagnostics.py` implement the USB-facing boundary. |
| Features | `features/` contains experimental controls, simulation, acquisition and offline analysis. |
| Shared domain helpers | `neuron_presets.py`, `neuron_csv.py`, `speed_model.py`, `stimulus_schedule.py` and `recording_metadata.py` centralise reusable definitions and file conventions. |
| Application services | `paths.py`, `preferences.py`, `version.py` and `updates/` support asset resolution, persisted preferences, identity and releases. |

### Startup and lifecycle

`Main.py` creates the `QApplication`, selects the Fusion Qt style, loads the saved language, applies the theme, sets the icon and constructs a `SplashScreen(MainWindow)`. The Qt event loop is then started. The splash advances a progress counter with a 20 ms timer and constructs the main window when the counter exceeds 100. Its timed loading captions are presentation, not measurements of database loading or initialisation progress.

```mermaid
flowchart TD
  A[Main.py] --> B[QApplication and Fusion style]
  B --> C[Load language and apply theme]
  C --> D[Splash screen and Qt event loop]
  D --> E[Construct MainWindow]
  E --> F[Generated UI and auxiliary window]
  F --> G[Configure sliders and speed defaults]
  G --> H[Create toggles and wire navigation/controllers]
  H --> I[Tutorials, settings and translation refresh]
  I --> J[Theme binding and update page]
  J --> K[Display main window]
```

The order matters: shared speed sliders are configured before navigation binds their value-change callbacks. This prevents setting the initial value from attempting a command to a closed serial port. `navigation.Buttons(self)` selects the Home page and constructs the feature controllers; many components are therefore initialised eagerly rather than created on first visit. A dormant connection supervisor is created for the hardware interface, but a user must explicitly initiate Connect. See [serial protocol](../firmware/serial-protocol.md) for the validated connection, reconnect and state-reconciliation mechanisms.

`MainWindow.changeEvent` refreshes the designer text and feature-specific text on language changes. The theme manager binds the main and tetrode windows, applies theme-dependent artwork and repaints managed widgets. The main window coordinates closing: it may defer or reject a close while extracellular saving is pending or unsuccessful, then requests finalisation of imaging, emulator and hardware recordings. A failed save can keep the window open. The close handler also stops a running voltage custom-stimulus controller. These are explicit shutdown responsibilities, not proof of atomic multi-recording finalisation or complete cleanup of every worker or connection.

### Feature packages

| Package under `features/` | Main responsibility |
| --- | --- |
| `neuron_interface` | Physical-board controls, scope, acquisition diagnostics, status reconciliation, STP and release settings. |
| `emulator` | Software neuron models, experimental controls, simulation, plotting and recording. |
| `electrophysiology_data_analysis` | Electrophysiology recording inspection, alignment, spike timing, comparisons and quantitative measurements. |
| `imaging` | Calcium/fluorescence simulation, indicator parameters, source selection, scope and recording. |
| `imaging_data_analysis` | Fluorescence processing, alignment, comparisons, transients and inference. |
| `extracellular` | Simulated multichannel acquisition, input adapters, geometry, recording sessions, offline processing and detection. |
| `neuron_generator` | Model parameter exploration and reusable neuron definitions. |
| `stimulus_generator` | Waveform and protocol construction. |
| `tutorials` | Thematic lesson definitions, catalogue, progress and controller. |
| `settings` | Appearance and language preferences. |
| `about` | Project information. |

The update/GitHub page is implemented in the separate `updates/` package. Feature packages are organisational boundaries; not all are self-contained Qt widgets or pure numerical libraries. For example, the emulator still exposes functions operating on the main-window instance, and electrophysiology analysis retains legacy controller class names. The [features reference](features.md) covers user-visible functionality; [developer notes](developer-notes.md) cover extension and testing conventions.

### Experimental data pathways

```mermaid
flowchart TD
  Board[Physical Spikeling] --> USB[SerialPortManager]
  USB --> Scope[Neuron Interface]
  USB --> Img[Imaging simulation]
  USB --> Ext[Extracellular simulation]
  Emu[Neuron Emulator] --> Img
  Emu --> Ext
  Scope --> Rec[Electrophysiology recordings]
  Emu --> Rec
  Img --> Fluo[Imaging recordings]
  Ext --> Session[Extracellular sessions]
  Rec --> EA[Electrophysiology analysis]
  Fluo --> IA[Imaging analysis]
  Session --> XA[Extracellular analysis]
```

The arrows show conceptual data flow, not a universal broadcast bus or a requirement to activate all scopes simultaneously. The hardware manager is a singleton with a `QSerialPort`, `readyRead` handling, a receive buffer and distinct scientific/status signals. `data_received` exposes the eight-channel scientific vector; `sample_received` includes the optional command voltage. Status frames are dispatched separately. The hardware interface owns connection supervision; imaging and extracellular controllers subscribe to the shared stream and consume it according to their selected source and acquisition state. Do not open a second independent serial client for another page.

The emulator advances its own Python model and does not require USB. Imaging and extracellular simulation also expose emulator-input paths; the emulator can provide additional event information not present in the ordinary hardware sample. Keep the provenance of these inputs distinct. A hardware scientific sample lacks device timestamps, sequence numbers and checksum, so reconstructed sample time or detected events do not prove physical acquisition continuity. The simulated imaging and extracellular measurements are not biological recordings. See [Modes and features](../firmware/modes-and-features.md), [Emulator mode](../user-guide/emulator-mode.md) and [Data analysis](../data-analysis/index.md).

### Forms, generated code and shared controls

The seven `.ui` files in `spikeling_gui/ui/forms/` define the main application, splash screen, extracellular recording window, advanced neuron generator, tetrode geometry, tutorial catalogue and tutorial panel. Their Python counterparts and `resources_rc.py` are under `ui/generated/`. Treat the forms and `resources.qrc` as the editable layout/resource sources and keep generated counterparts synchronised. Put behaviour in controllers or reusable widgets rather than hand-editing generated classes. Retain Qt object names when changing a form unless all controller, translation and tutorial references are updated.

`widgets/sliders.py`, `toggle_buttons.py`, `recording.py` and `menu_animation.py` provide shared control behaviour. `plotting/graph_core.py` contains a NumPy ring buffer, scope configuration and timebase helpers. Shared controls and buffers do not imply that all scopes have identical acquisition or storage semantics. See [Performance tips](performance-tips.md) for the timing and rendering reference.

### Resources, preferences and recording paths

| Interface | Contract |
| --- | --- |
| `resource_path(...)` | Resolve loose assets relative to the GUI source directory or the PyInstaller bundle (`sys._MEIPASS`); absolute paths pass through. |
| `application_directory()` | Directory containing `Main.py` in source or the executable in frozen operation. |
| `data_directory(kind)` | Portable `Data/<kind>` next to the application, not the temporary extraction directory. |
| `recordings_directory()` | Shared default recording destination (`Data/Recordings`). |
| `save_dialog_directory(...)` | Try to create a starting directory; fall back to Qt's dialog default on filesystem failure. |
| `preference_store()` | User-scope INI `QSettings`, organisation `Spikeling`, application `SpikelingGUI`. |
| `version.py` | Committed version, release-date label and repository identity; not discovered from the current Git branch at runtime. |

Do not assume the process working directory is the source directory. Use resource helpers for bundled read-only assets and explicit user-selected destinations for writable recordings. Theme and language preferences are not a complete experimental checkpoint. A missing translation falls back to English at startup; translators are retained by the application. The Tengwar option additionally requires its font and catalogue. See [Settings](settings-themes-language.md), [Recording and export](../user-guide/recording-and-export.md) and [Packaging](packaging.md).

### Architecture maintenance observations

- `navigation.Buttons` remains a large composition function that couples Qt object names, shared controls and feature initialisation. Prefer small feature-specific setup functions for future changes, without rewriting the existing navigation during unrelated work.
- Some feature functions operate directly on `MainWindow` and legacy attributes rather than a narrow controller interface. The local import of `neuron_interface.page` in `scope.restore_device_state` explicitly avoids an import cycle. Preserve the current import boundary until an intentional refactor is tested.
- The splash timer is cosmetic; if startup performance becomes a concern, measure imports and main-window construction separately. The presence of an asynchronous event loop does not establish that numerical processing runs on worker threads.
- Closing coordinates separate recording finalisers and can be deferred. Verify each failure path and cleanup of timers and serial ownership rather than assuming a single transactional shutdown. `closeEvent` does not explicitly stop the connection supervisor in the inspected source; investigate actual teardown before claiming a resource leak or adding another stop call.
- Firmware and GUI version identifiers, recording schema versions and model configuration are separate concepts. Record all applicable provenance rather than treating an application release tag as a scientific configuration identifier.

These are source-review observations, not confirmed runtime defects or proposed changes to the code in this documentation phase.

## Supported platforms

The repository provides desktop packaging specifications for Windows, Linux and macOS. The [release workflow](https://github.com/OpenSourceNeuro/Spikeling/blob/d0414d929ed159027a60d3016fe23f8c4a1a94f5/.github/workflows/build.yml) and [published releases](https://github.com/OpenSourceNeuro/Spikeling/releases) establish the intended distribution targets and actual available binaries. A packaging specification is not a compatibility guarantee for every OS version, CPU architecture or USB driver combination. Record the platform and verify the actual asset and hardware configuration.

The source runtime requirements in this checkout pin PySide6 6.9.2, NumPy 2.3.2, pandas 2.3.2, PyQtGraph 0.13.7, SciPy 1.16.1 and pyserial 3.5. The Python 3.12 reference build environment and detailed dependency/install workflow are covered in [Install](install.md) and [Packaging](packaging.md). Do not substitute PyQt6 for PySide6. Hardware-free simulation requires no serial board, while physical experiments require the correct firmware and USB connection for the board generation.

### Architecture acceptance checklist

For a source or packaging change, record the source commit, GUI version, OS, Python/Qt versions and firmware where applicable. These are proposed checks, not results from this documentation audit.

| Check | Expected behaviour |
| --- | --- |
| A1 — Source startup | Splash and main window open, without unsolicited serial connection. |
| A2 — Navigation | Each feature page opens without duplicate initialisation or missing widgets. |
| A3 — Initial settings | Speed defaults are set without a command to a closed port. |
| A4 — Resources | Icons, forms and catalogues resolve when launched from a different working directory. |
| A5 — Shared hardware | Explicit connection and source selection work without independent competing port owners. |
| A6 — Emulator | Starts without physical hardware and supplies selected simulation sources. |
| A7 — Appearance | Theme and language changes preserve operational state and controller bindings. |
| A8 — Recording lifecycle | Normal close finalises captures; failed saves retain recoverable data. |
| A9 — Shutdown | Timers, connections and pending work terminate cleanly on exit; repeat with an active source. |
| A10 — Frozen build | Launch and resource resolution work from the actual platform release asset. |

For user-facing guidance, see [GUI overview](../user-guide/gui-overview.md). For firmware-dependent compatibility and acquisition limits, see [Firmware](../firmware/index.md). For scientific processing algorithms and recording formats, see [Data analysis](../data-analysis/index.md).
