# Install the GUI

The Spikeling Desktop GUI is a shared application for connecting to a physical model neuron, running software-only simulations, recording signals and analysing data. Most learners and educators should use a packaged application rather than install Python dependencies.

## Applicability and prerequisites

- A Windows, macOS or Linux computer compatible with the selected release asset, a graphical desktop and a writable directory for the application and experimental data.
- For hardware operation, an assembled Spikeling with compatible firmware, a USB data cable and any required serial driver. See [What you need](what-you-need.md) and [Hardware setup](hardware-setup.md).
- For the Neuron Emulator and other software-only simulation workspaces, no board or firmware upload is required.

!!! note "Development documentation and published releases"
    The development instructions describe the historical implementation, reviewed against commit `b8657ae6f069321f6cc683c34aa8d6272b151798` (GUI source version `v3.2.0`). The latest stable release at the time of review (30 November 2026) was `v3.1.4`. Older releases can have different controls, data-folder layouts and workspace availability. Verify the selected release before preparing a class. A development build is not a published stable release.

## Choose an installation method

| Method | Intended use | Python required? |
| --- | --- | --- |
| Packaged release | Learning, teaching and everyday operation | No separate Python installation |
| Development build artifact | Testing recent changes before release | No separate Python installation |
| Run from source | Software development or testing a specific source revision | Yes; Python 3.12 is the reference GUI build environment |

## Option A — Install from a pre-built release (recommended)

### Download the correct archive

1. Open [Latest GUI release](https://github.com/OpenSourceNeuro/Spikeling/releases/latest), or [All GUI releases](https://github.com/OpenSourceNeuro/Spikeling/releases) to select a specific version.
2. Expand the **Assets** section. Select the Spikeling ZIP for your operating system and CPU architecture, rather than the automatically generated **Source code** archives.
3. Check the release notes, operating-system and processor compatibility. The platform name alone does not guarantee compatibility with every processor architecture or operating-system version. Use the same approved release across teaching stations.
4. Extract the complete archive into a directory you own and can write to. Keep the executable and associated files together. Do not launch directly from the ZIP viewer.

| Platform | Typical distribution filename | Executable |
| --- | --- | --- |
| Windows | `Spikeling-<version>-Windows-<arch>.zip` | `Spikeling.exe` |
| macOS | `Spikeling-<version>-macOS-<arch>.zip` | `Spikeling` |
| Linux | `Spikeling-<version>-Linux-<arch>.zip` | `Spikeling` |

The earlier packaging workflow built a portable executable, not an installer or a macOS `.app` bundle. New filenames include `x86_64` or `arm64`; older assets may differ. Match the CPU architecture and verify the exact archive entry in the published `SHA256SUMS.txt` before extracting when supplied. The separate Windows recovery EXE is not the ordinary GUI download.

### Launch the application

=== "Windows"

    1. Right-click the ZIP and select **Extract All…**.
    2. Open the extracted directory, or its `release` subdirectory if present.
    3. Double-click `Spikeling.exe`.

    If Windows reports that the publisher is unrecognised, check that the archive came from the official repository and verify the release information. Do not disable SmartScreen or antivirus protection; follow your institution's software approval procedure if necessary.

=== "macOS"

    1. Extract the ZIP using Archive Utility or an equivalent tool.
    2. Open Terminal in the directory containing `Spikeling` (usually `release/` in current builds).
    3. Run:

        ```bash
        chmod u+x Spikeling
        ./Spikeling
        ```

    The first command is needed only if the executable permission was lost during extraction. If macOS blocks the launch, verify the source, release compatibility and any signing information; consult your administrator or the [official Apple guidance](https://support.apple.com/102445) for approved software. Do not disable Gatekeeper.

=== "Linux"

    1. Extract the ZIP into a writable location.
    2. Open a terminal in the directory containing `Spikeling` (usually `release/` in current builds).
    3. Run:

        ```bash
        chmod u+x Spikeling
        ./Spikeling
        ```

    If the application reports a missing system library or a Qt platform-plugin error, record the terminal output. The packaged application still depends on a compatible operating system and graphical environment. Use a distribution-appropriate solution rather than running the GUI as root.

!!! tip "Serial drivers are separate from installation"
    A packaged GUI can launch successfully even when a physical board is not detected. CP210x drivers may be needed for V2; V3 normally uses native USB serial. Follow [Hardware setup](hardware-setup.md) if the operating system cannot see the board.

### Keep the portable data directory

Current development archives contain reviewed committed teaching data and standard working directories beside the executable, with `Data/Recordings/` distributed empty. The following tree represents the extracted application directory, regardless of whether the archive has an outer `release/` folder:

```text
Spikeling application directory/
├── Spikeling.exe       # Windows; Spikeling on macOS/Linux
└── Data/
    ├── Neurons/        # Neuron parameter sets
    ├── Stimuli/        # Stimulus protocols
    ├── Recordings/     # Default experimental recording location
    └── Tutorials/      # Distributed tutorial resources
```

The number and names of distributed datasets depend on the build. Some folders may be empty. Older archives may omit the directory entirely; do not infer missing teaching resources from a successful executable launch.

The current application resolves `Data/` relative to the executable, or to `Main.py` when running from source, rather than the terminal's working directory. Do not move the executable away from its companion directory. In the current shared recording controls, files are saved in `Data/Recordings/`; **Open folder** opens that directory rather than selecting another one. Older releases may offer a separate folder selector.

Keep personal recordings backed up outside the application folder. Tutorial data are distributed resources, not a safe location for personal recordings or edited originals. When analysing a provided dataset, preserve its original file and save derived results separately.

## Development build artifacts

Development archives are generated by the [GitHub Actions build workflow](https://github.com/OpenSourceNeuro/Spikeling/actions/workflows/build.yml). They are intended for acceptance testing, not routine classroom deployment.

1. Choose a successful build of the intended branch and commit.
2. Sign in to GitHub if required, and download the artifact for your platform from the run's **Artifacts** section. Artifacts expire according to the run's retention policy.
3. Extract the outer artifact ZIP, then extract the distribution ZIP inside it if present.
4. Follow the same launch and data-directory instructions as for a packaged release. Use a separate directory from your stable installation.
5. Record the workflow run, source commit and displayed GUI version when reporting results.

## Option B — Install from source (developers)

The cited source uses PySide6, despite its historical directory name `GUI - PyQt6-PySide6`. The disabled GUI workflow used Python 3.12; the separate MkDocs environment is not the GUI environment. Use a dedicated Python 3.12 environment and the checked-out GUI requirements file. PyInstaller is a build dependency, not necessary for running `Main.py` from source.

The commands below select the public main branch. Select the corresponding release tag when investigating a packaged application. For a reproducible investigation, use the exact commit or tag appropriate to the code being investigated and record `git rev-parse HEAD`. If you already have a checkout, use that directory and do not clone over or reset local work. Earlier release tags may have different source layouts.

### Get the source code

```bash
git clone --branch main https://github.com/OpenSourceNeuro/Spikeling.git
cd Spikeling
git rev-parse HEAD
```

### Create a separate environment and launch

Run the appropriate commands from the repository root. Stop if installation or `pip check` fails.

=== "Windows (Python)"

    ```powershell
    Set-Location "Software/GUI - PyQt6-PySide6"
    py -3.12 -m venv .venv
    $python = ".\.venv\Scripts\python.exe"
    & $python -m pip install -r requirements.txt
    & $python -m pip check
    & $python Main.py
    ```

    If `py` is unavailable, use the full path to an installed Python 3.12 interpreter or the Conda alternative below.

=== "Windows (Conda)"

    ```powershell
    # Use the actual path of your Conda installation if not on PATH.
    $conda = "$env:USERPROFILE\anaconda3\Scripts\conda.exe"
    & $conda create -n spikeling-gui python=3.12 pip -y
    Set-Location "Software/GUI - PyQt6-PySide6"
    & $conda run -n spikeling-gui python -m pip install -r requirements.txt
    & $conda run -n spikeling-gui python -m pip check
    & $conda run --no-capture-output -n spikeling-gui python Main.py
    ```

    Choose an unused environment name for a clean installation. Do not recreate an existing working development environment. Anaconda's installation path is an example; substitute yours as necessary.

=== "macOS / Linux"

    ```bash
    cd "Software/GUI - PyQt6-PySide6"
    python3.12 -m venv .venv
    .venv/bin/python -m pip install -r requirements.txt
    .venv/bin/python -m pip check
    .venv/bin/python Main.py
    ```

The explicit interpreter avoids activation and PATH ambiguity. Native Qt libraries and operating-system serial permissions may still require platform-specific configuration. Use [Desktop software development notes](../gui/developer-notes.md) for later development procedures.

## Release and development-source distinction

The published stable v3.2.1 release and the subsequent
corrected final-audit development source have distinct
source identities.

New experimental-integrity safeguards, emulator event
corrections and associated localisation updates require a
build containing those changes. Do not assume they are
present in an older executable merely because its displayed
version or installation layout is similar.

For ordinary installation, use the published release assets
and their corresponding checksums. For development testing,
record the exact source commit and build identity.

The later local Windows audit build is not a replacement for
the published v3.2.1 archive. Final release archives require
fresh packaging, checksum generation and platform-specific
qualification.

See [Updater qualification and recovery](../gui/updater-qualification.md)
for the distinction between historical production acceptance
and subsequent development qualification.

## Verify the GUI is working

### First-run checklist

- [ ] The application opens and displays its main window.
- [ ] The installed version is identified in the application (GitHub/updates page where available) or from the release used.
- [ ] A writable recording directory can be selected.
- [ ] The required workspaces for the intended teaching activity are present.

### Connect to hardware

1. Follow [Hardware setup](hardware-setup.md) and identify the serial port.
2. Open **Neuron Interface**, select the port and explicitly click **Connect** in the current implementation.
3. Confirm live membrane-potential traces and response to a controlled input.
4. Stop recording before clicking **Disconnect** and unplugging the board.

### Use emulator mode (no hardware)

1. Open **Neuron Emulator** and start the simulation using the workspace controls.
2. Select a neuron preset and check that model activity is plotted.
3. Record a short session into a writable location; stop the recording and confirm that its data file is present and readable.

Continue with [First experiment](first-experiment.md). Launching the GUI or observing a plot is a functional check, not scientific validation of a protocol.

## Updating Spikeling

### Checking for updates

The GitHub/updates page checks published releases, displays release notes and provides access to release downloads. Stable v3.2.1 enables user-confirmed installation for eligible native Windows x86-64 frozen applications with a newer stable release, a compatible archive and a checksum manifest. The ordinary production HTTPS update from CI #114 (v3.2.0) to stable v3.2.1 passed qualification. Older gate-disabled builds, including v3.2.1-rc.1, and unsupported platforms use the manual procedure below. Source installations use the normal Git workflow, not binary replacement.

1. Back up the complete application data directory, including complete recording sets and recordings stored elsewhere. Stop acquisition, confirm that all saves have finished, resolve failed or partial sessions, and disconnect hardware.
2. Open the GitHub page and its updates section. Review the installed and available version, release notes, platform and destination. Leave pre-releases excluded for routine teaching unless intentionally testing one.
3. If an approved enabled build offers **Install update**, review and explicitly confirm the destination. Allow the application to close and reopen normally; do not terminate its update worker. Otherwise open the release page and follow the manual procedure below. Verify manually downloaded archives against the published SHA-256 manifest where available and check OS and CPU architecture compatibility.
4. Confirm the displayed version and repeat the first-run checks. Verify that personal data remain accessible.

Never set maintainer qualification environment variables on an operational installation. Automatic updates preserve existing recordings and other existing managed data files; new managed files may be added. If installation fails, retain the previous installation and transaction evidence rather than deleting the hidden updater directory. Maintainers can consult the [transactional updater qualification and recovery procedure](../gui/updater-qualification.md). Use manual installation on unsupported platforms or if the application does not offer an eligible update.

### Manual update

Download and extract the desired release into a **new** directory. Keep the previous installation until the new version has passed its launch and recording checks. Copy your personal files into the corresponding new data folders without blindly overwriting distributed files; resolve name collisions deliberately. Preserve a backup of the original recording files.

Do not update firmware merely because a GUI release is available. Check the requirements of your board and intended experiment before deciding whether [firmware flashing](flash-firmware.md) is necessary.

## Common issues

| Symptom | First checks |
| --- | --- |
| Packaged application does not start | Verify complete extraction, OS/architecture compatibility, permissions and any security message. Try launching from a terminal to capture the error. |
| `py` or `python` not recognised | Only relevant to source installation; use the appropriate installed interpreter or Conda path. |
| Missing Python module in source mode | Confirm the dedicated GUI interpreter, correct GUI directory and successful requirements installation. |
| No serial port | Check USB data cable, board detection, driver requirements and port permissions. |
| Port present but connection fails | Close other serial applications and check GUI/firmware compatibility. |
| Cannot save or open teaching data | Confirm the application directory is writable, `Data/` remains beside the executable and the required file was included in the selected archive. |
| Update not available or fails | Check network access, published asset, release compatibility and write permissions; retain the working installation. |

See [Troubleshooting](troubleshooting.md) for the broader diagnostic workflow.

## Validation record and sources

This page is a source-reviewed guide, not a new platform acceptance test. A Windows packaged application was reported to launch successfully during the development acceptance process, and portable data packaging was subsequently reported to work. macOS and Linux compilation passed in the release workflow; their standalone launch and complete functionality have not been independently confirmed. No minimum OS versions or complete CPU architecture compatibility matrix are established here. Subsequent CI-produced Windows runtime acceptance, scoped public HTTPS pre-release installation and unscoped stable HTTPS installation to v3.2.1 are recorded in [Updater qualification and recovery](../gui/updater-qualification.md).

Implementation references at the reviewed commit:

- [Desktop source and README](https://github.com/OpenSourceNeuro/Spikeling/tree/b8657ae6f069321f6cc683c34aa8d6272b151798/Software)
- [Runtime dependencies](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Software/GUI%20-%20PyQt6-PySide6/requirements.txt) and [entry point](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Software/GUI%20-%20PyQt6-PySide6/Main.py)
- [Build and archive workflow](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/.github/workflows/build.yml)
- [Portable data-path implementation](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/paths.py)
- Current transactional updater implementation and validation: [Updater qualification and recovery](../gui/updater-qualification.md) and [Packaging](../gui/packaging.md).

## Next steps

- For a physical board, complete [Hardware setup](hardware-setup.md) if not already done.
- If compatible firmware is not installed, follow [Flash firmware](flash-firmware.md).
- Run the [First experiment](first-experiment.md) with a board or the emulator.


## Version 3.2.1 downloads



Choose the build for your operating system and CPU from [v3.2.1](https://github.com/OpenSourceNeuro/Spikeling/releases/tag/v3.2.1). Check the archive against the [published hashes](https://github.com/OpenSourceNeuro/Spikeling/releases/download/v3.2.1/SHA256SUMS.txt) before extraction. Keep the application and its Data directory together.

- [Linux x86_64](https://github.com/OpenSourceNeuro/Spikeling/releases/download/v3.2.1/Spikeling-v3.2.1-Linux-x86_64.zip)
- [macOS arm64](https://github.com/OpenSourceNeuro/Spikeling/releases/download/v3.2.1/Spikeling-v3.2.1-macOS-arm64.zip)
- [Windows x86_64](https://github.com/OpenSourceNeuro/Spikeling/releases/download/v3.2.1/Spikeling-v3.2.1-Windows-x86_64.zip)
