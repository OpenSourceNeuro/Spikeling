# Install

Choose a published desktop release for ordinary teaching and experiments, or run the Python source for development, inspection and testing. This page documents the development checkout at [`d0414d92`](https://github.com/OpenSourceNeuro/Spikeling/tree/d0414d929ed159027a60d3016fe23f8c4a1a94f5); it is not a declaration that all current features are available in the most recent published application.

For the application structure, see [GUI overview](index.md). For a short learner-facing workflow, see [Install the GUI](../quickstart/install-gui.md).

## Install from release

Use [GitHub Releases](https://github.com/OpenSourceNeuro/Spikeling/releases) to select a version that is appropriate for your equipment. The [latest stable release](https://github.com/OpenSourceNeuro/Spikeling/releases/latest) is a convenient starting point, not a firmware compatibility guarantee. A release candidate or a manually generated branch-build artifact is a different distribution channel.

| Platform | Release asset | Launch from the extracted archive |
| --- | --- | --- |
| Windows | `Spikeling-<version>-Windows-<arch>.zip` | `Spikeling.exe` |
| macOS | `Spikeling-<version>-macOS-<arch>.zip` | `./Spikeling` |
| Linux | `Spikeling-<version>-Linux-<arch>.zip` | `./Spikeling` |

New asset names include `x86_64` or `arm64` architecture; older releases may have OS-only names. Inspect the actual release and match OS and CPU architecture. Verify the archive against the published `SHA256SUMS.txt` where supplied. The independent Windows recovery executable is not the normal GUI installer. A frozen application does not require the user to install Python or the Python requirements separately.

1. Extract the complete archive to a writable directory. Keep the executable and its sibling `Data/` directory together. If the archive contains a `release/` directory, open that directory after extraction.
2. Launch the executable from the extracted files, not from inside the ZIP archive. On macOS or Linux, restore execute permission with `chmod +x Spikeling` if necessary, then run `./Spikeling` in its directory.
3. Check that the home page, artwork and settings appear correctly. Open Neuron Emulator and start a short simulation before attempting hardware acquisition.
4. For a physical experiment, connect the correct board with a data-capable USB cable, select the port in Neuron Interface, and click Connect. Verify changing scientific samples, not merely port enumeration.
5. Choose a writable recording folder and a new filename; make a short test recording and reopen it in the appropriate analysis environment.

!!! note "Release and firmware compatibility"
    The GUI source version is declared in `spikeling_gui/version.py`. At the audited revision it is `v3.2.0`; this does not prove that a corresponding public binary has been released. Record both GUI version/source commit and PCB/firmware revision. Do not infer firmware compatibility from the GUI version label alone. See [Serial protocol](../firmware/serial-protocol.md).

### Platform considerations

- **Windows:** use the release built for your system. V2.5 USB-to-UART devices may require the [CP210x driver](https://www.silabs.com/developers/usb-to-uart-bridge-vcp-drivers); V3 native USB generally uses the operating system's USB serial support. Close serial monitors before connecting.
- **macOS:** confirm that the executable architecture is compatible with the host and that the downloaded file came from the official repository. Review any operating-system security warning before authorising a trusted executable; do not disable system security globally. The current workflow packages an executable, not an installer or a documented notarised application bundle.
- **Linux:** the graphical Qt platform backend requires the relevant system libraries and a graphical session. Check any missing-library error against your distribution's packages. Serial access may require membership of a device-access group or an appropriate udev rule. Do not run the application as root or make serial devices globally writable as a workaround.

The [V2-H8-CI1 development run](https://github.com/OpenSourceNeuro/Spikeling/actions/runs/47349045099) produced an ARM64 macOS executable (Apple Silicon). It does not provide an Intel macOS build. Check the architecture of each subsequent asset rather than assuming that a runner label implies universal compatibility.

For Ubuntu/Debian systems reporting missing EGL or XCB libraries, the following package set is a troubleshooting baseline for the libraries identified in CI1 (names may vary by distribution):

```bash
sudo apt-get update
sudo apt-get install -y libegl1 libgl1 \
  libxcb-icccm4 libxcb-util1 libxcb-shape0 libxcb-xkb1 \
  libxcb-cursor0 libxkbcommon-x11-0 libxcb-image0 \
  libxcb-keysyms1 libxcb-render-util0
```

See [Qt for Linux requirements](https://doc.qt.io/qt-6/linux-requirements.html). These native libraries are separate from Python dependencies. A frozen application may bundle some of them but still depend on host graphics libraries; this list is not a complete compatibility guarantee. Xvfb and xauth are used for CI testing, not required for normal desktop use.

The release workflow targets `windows-latest`, `macos-latest` and `ubuntu-latest`. Runner labels are not a minimum OS, CPU architecture or compatibility matrix. For classroom deployments, test the exact asset on a representative machine before distributing it.

## Install from source

### Obtain the source

The desktop application is under `Software/GUI - PyQt6-PySide6/`. Despite its historical name, the current source uses **PySide6**, not PyQt6. The separate Android source is outside the scope of this guide.

For a new checkout:

```bash
git clone https://github.com/OpenSourceNeuro/Spikeling.git
cd Spikeling
git checkout --detach d0414d929ed159027a60d3016fe23f8c4a1a94f5
```

This selects the audited snapshot for reproduction, not the latest development branch. For editing, create a working branch or use your existing development checkout instead. Do not detach or switch an existing checkout with uncommitted changes just to run these examples. Record `git rev-parse HEAD` from the repository root.

### Python version and environment policy

Python **3.12** is the reference environment used by all three release jobs. Other versions may work, but are not qualified here. The repository does not pin a Python patch version or supply a full transitive lockfile. Use a separate environment for the desktop GUI rather than reusing the MkDocs environment; consider a clean build environment for packaging.

Choose one of the following environment methods, not both. The commands below assume that the current directory is the repository root and that Python 3.12 (for venv) or Conda (for the Conda method) has already been installed.

### Windows — virtual environment (PowerShell)

```powershell
cd "Software/GUI - PyQt6-PySide6"
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe Main.py
```

Using the explicit interpreter avoids reliance on activation scripts and PowerShell execution-policy changes. If `py -3.12` is unavailable, install Python 3.12 or supply the absolute path to the intended Python executable.

### macOS and Linux — virtual environment (shell)

```bash
cd "Software/GUI - PyQt6-PySide6"
python3.12 -m venv .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m pip check
.venv/bin/python Main.py
```

On systems where creating a venv fails because the OS Python venv module is missing, install the matching system package or use a standalone Python or Conda environment. Do not install project packages into the system Python with elevated privileges.

### Alternative — Conda environment

The following environment name is a suggested convention; it is not a repository-defined environment or lockfile. From the repository root, in a shell with `conda` available:

```bash
conda create -n spikeling-gui python=3.12 pip
cd "Software/GUI - PyQt6-PySide6"
conda run -n spikeling-gui python -m pip install -r requirements.txt
conda run -n spikeling-gui python -m pip check
conda run --no-capture-output -n spikeling-gui python Main.py
```

Use the intended Conda executable explicitly if it is not on PATH. The Conda environment supplies Python and pip; the project's pip requirements supply the runtime packages. Avoid independently installing another Qt binding or changing NumPy/SciPy versions within that environment.

### Development tools and generated interfaces

The committed generated Python classes and compiled translation catalogues allow a normal source launch without first running Qt generation tools. The PySide6 distribution supplies the Qt development commands used for maintenance:

| Tool | Purpose |
| --- | --- |
| `pyside6-designer` | Edit the source `.ui` forms in `spikeling_gui/ui/forms/` |
| `pyside6-uic` | Generate Python UI classes in `spikeling_gui/ui/generated/` |
| `pyside6-rcc` | Compile `resources.qrc` into `spikeling_gui/ui/generated/resources_rc.py` |
| `pyside6-lupdate` | Extract/update translatable source strings |
| `pyside6-lrelease` | Compile `.ts` translation catalogues into `.qm` files |

Use tools from the same PySide6 environment as the application. Review generator output before committing, especially package-relative imports such as `from . import resources_rc`. Do not regenerate all forms or translations as a prerequisite for simply running the software; avoid overwriting manual source work. See [Developer notes](developer-notes.md) and [Settings, themes and language](settings-themes-language.md) for the corresponding development practices.

## Dependencies

The authoritative runtime requirements at this revision are in [`requirements.txt`](https://github.com/OpenSourceNeuro/Spikeling/blob/d0414d929ed159027a60d3016fe23f8c4a1a94f5/Software/GUI%20-%20PyQt6-PySide6/requirements.txt).

| Package | Pinned version | Responsibility |
| --- | --- | --- |
| PySide6 | 6.11.3 | Qt widgets, event loop, signals, serial-port interface and resources |
| NumPy | 2.3.2 | Numerical arrays, buffers and simulation |
| pandas | 2.3.2 | Tabular data and CSV analysis |
| pyqtgraph | 0.13.7 | Interactive scientific plots |
| SciPy | 1.16.1 | Numerical and signal-processing routines |
| pyserial | 3.5 | Declared serial dependency; the shared live manager uses Qt's `QSerialPort` |

The package pin names do not imply that every package is required by every feature. In particular, do not implement a second hardware connection using PySerial alongside the shared Qt serial manager. PySide6 installs its associated Qt Python components via dependencies; PyQt6 is not required by the current source.

The current checkout's `requirements-build.txt` includes the runtime file and adds `pyinstaller==6.17.0`, `pyinstaller-hooks-contrib==2026.10` and `setuptools==80.9.0`. Install that file only in an isolated Python 3.12 environment intended for building the desktop executable. Packaging details are covered in [Packaging](packaging.md).

### Reproducibility and dependency maintenance

The desktop build workflow (`.github/workflows/build.yml`) uses Python 3.12 and installs `requirements-build.txt` in all three platform jobs. Maintain runtime and build-tool pins in the requirements files rather than duplicating them in the workflow. The V2-H8e RC2 Windows candidate passed the local startup and serial smoke tests with these direct pins; the other platform builds still require validation.

Direct pins alone do not guarantee identical environments. Record the Python patch version, OS and architecture, pip version, resolved dependencies, source commit, relevant firmware revision and actual test results. With your chosen GUI interpreter active (or by substituting its absolute path for `python`):

```bash
python -VV
python -m pip --version
python -m pip check
python -m pip freeze
python -c "import sys, platform; print(sys.executable); print(platform.platform()); print(platform.machine())"
```

Keep the output with the acceptance record. A `pip freeze` is an environment snapshot, not automatically a cross-platform lockfile. Review dependency updates together with GUI, numerical and packaged-build regression tests. `pip check` verifies installed package metadata constraints, not application importability, numerical results or USB operation.

### Optional test environment

The `tests/` directory includes unittest-style tests and tests using pytest. Pytest is not pinned in either requirements file. Install it separately in a disposable development environment, record the installed version, and run tests from the GUI directory:

```bash
python -m pip install pytest
python -m pytest tests
```

For a headless Linux test runner, `QT_QPA_PLATFORM=offscreen python -m pytest tests` may allow Qt tests to run without a display server. On PowerShell use `$env:QT_QPA_PLATFORM = "offscreen"` before the test command; remove the variable with `Remove-Item Env:QT_QPA_PLATFORM` before an ordinary graphical launch. Offscreen testing is not a substitute for checking real window layout, USB hardware, drivers and packaged applications. Inspect test-specific fixtures and requirements rather than assuming that a partial test run validates the entire system.

## Application resources and writable data

The source and frozen application share the path helpers in [`paths.py`](https://github.com/OpenSourceNeuro/Spikeling/blob/d0414d929ed159027a60d3016fe23f8c4a1a94f5/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/paths.py).

| Directory | Source execution | Frozen execution |
| --- | --- | --- |
| Resource root | Directory containing `Main.py` | PyInstaller resource root (`sys._MEIPASS` when present) |
| `Data/` | Sibling of `Main.py` | Sibling of the executable |
| `Data/Recordings/` | Default recording destination | Default recording destination |
| Preferences | Qt user-scope INI settings | Same user-scope settings mechanism |

The revised release workflow packages reviewed committed `Data/` content alongside the executable, excluding all contents of `Data/Recordings/`, and creates the standard `Neurons`, `Stimuli`, `Recordings` and `Tutorials` directories. Do not confuse these writable directories with the internal bundled assets, and do not assume that a one-file PyInstaller executable includes your personal recordings or creates a portable archive by itself. Protect existing experimental data before replacing a checkout or release directory. A writable destination may also be selected in the application.

User preferences are not confined to the portable data directory. Source and frozen builds using the same Qt settings identifiers may share preferences on the same host; a clean Python environment alone is not necessarily a clean application-settings environment. Record the selected theme and language when investigating UI defects.

For updates, see [Updating Spikeling](../quickstart/install-gui.md#updating-spikeling). Stable v3.2.1 enables user-confirmed installation of newer compatible stable releases for eligible native Windows x86-64 frozen builds. Ordinary production HTTPS installation was qualified from the CI-produced v3.2.0 candidate to v3.2.1. Use manual installation on unsupported platforms or when automatic installation is unavailable, including older gate-disabled builds. See [Updater qualification and recovery](updater-qualification.md).

## Installation troubleshooting

| Symptom | Checks |
| --- | --- |
| Python or Conda command not found | Locate the intended Python 3.12 or Conda executable; verify its version |
| `ModuleNotFoundError` | Confirm `sys.executable`, install the matching requirements in that interpreter, check the working directory |
| Qt platform plugin cannot initialise | Inspect the actual Qt error and native library dependencies; test a graphical session; avoid mixing Qt installations |
| Plotting or numerical import failure | Check the pinned versions and `pip check`; reproduce in a fresh environment before upgrading individual packages |
| Missing icons or images | Verify that committed `resources/`, Qt resource code and translations are present, or inspect the extracted release; report missing assets rather than relying on a different working directory |
| Missing or incorrect language | Check compiled `.qm` files and saved preferences; return to English through Settings when possible |
| No serial port or access denied | Check the cable, board family, drivers and OS permissions; close other serial applications |
| Port opens but no scientific stream | Check the correct firmware and matching GUI, normal board boot and explicit Connect; see [Firmware troubleshooting](../firmware/troubleshooting.md) |
| Cannot save recording | Choose a writable folder and verify that the filename and data destination are valid; preserve unsaved data |

For Qt plugin diagnostics, temporarily enable `QT_DEBUG_PLUGINS=1` in the launching shell, capture the console output, and unset the variable afterwards. Do not add random system paths or replace Qt plugin files without identifying the failing dependency. For board-specific problems see [Hardware setup](../quickstart/hardware-setup.md) and [Quickstart troubleshooting](../quickstart/troubleshooting.md).

## Installation acceptance checklist

Use this proposed checklist on each intended platform and distribution type. These are acceptance criteria, not results from an executed test run.

| Check | Expected result |
| --- | --- |
| B1 — Interpreter | Intended Python 3.12 environment used for source runs |
| B2 — Dependencies | Installed direct pins match the requirements and `pip check` succeeds |
| B3 — Application launch | Splash and main window open, no fatal startup exception |
| B4 — Resources | Representative artwork, themes and available languages load |
| B5 — Offline operation | Emulator starts, displays changing signals and stops without hardware |
| B6 — Hardware | Correct port detected, manual connect/disconnect and scientific samples verified on a compatible board |
| B7 — Recording | Save to a writable directory and reopen a short recording |
| B8 — Persistence | Theme/language preferences survive relaunch; recordings remain separate from application resources |
| B9 — Test environment | Record the test command, dependencies, failures and skipped tests; do not claim a pass for unexecuted tests |
| B10 — Packaged distribution | Extract the target OS archive to a clean writable folder; launch without an external Python environment and verify sibling `Data/` |

Record the exact build or source revision and platform for each result. See [GUI overview](index.md) for architecture, [Performance tips](performance-tips.md) for acquisition and rendering, and [Developer notes](developer-notes.md) for software maintenance.
