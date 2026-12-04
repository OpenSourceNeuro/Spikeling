# Packaging

Spikeling is distributed as a portable desktop application for Windows, Linux and macOS. This page documents how to construct and validate the application bundle. For ordinary installation and source execution, see [Installation](install.md); for the application layout, see [Developer notes](developer-notes.md).

The broader packaging and updater audit refers to repository revision `2f6d4c7`. The build environment below incorporates the subsequent V2-H8e Windows packaging correction. It does not establish compatibility with every host or successful builds on all platforms.

## Reference build environment

The GUI directory retains the historical name `Software/GUI - PyQt6-PySide6`, but the application uses PySide6 (Qt for Python). `Main.py` is the desktop entry point. The release workflow uses Python 3.12 on all three platforms. Keep the GUI build environment separate from the MkDocs documentation environment.

| Direct dependency | Pinned version | Purpose |
| --- | --- | --- |
| PySide6 | 6.11.3 | Desktop widgets, serial port, graphics and networking |
| NumPy | 2.3.2 | Numerical arrays and simulation |
| pandas | 2.3.2 | Tabular data and CSV export |
| pyqtgraph | 0.13.7 | Interactive scientific plots |
| SciPy | 1.16.1 | Signal processing and scientific computation |
| PySerial | 3.5 | Serial support |
| PyInstaller | 6.17.0 | Executable freezing (build dependency only) |
| pyinstaller-hooks-contrib | 2026.10 | Tested build hook version |
| setuptools | 80.9.0 | Tested build dependency version |

`requirements.txt` contains the six runtime dependencies. `requirements-build.txt` includes that file and adds the three build-tool pins. All three release jobs install from `requirements-build.txt`. These are not a complete transitive lockfile: Python patch versions, indirect dependencies, operating-system libraries and runner images can vary. Matching these pins is necessary for the reference build, but does not establish bit-for-bit reproducibility.

The V2-H8e RC2 Windows candidate passed local source and frozen startup, live acquisition and ten connection/disconnection cycles in each application using Python 3.12.16 and the versions above. This is operator-reported acceptance of the local candidate, not cross-platform release qualification. PyInstaller 6.17.0 addresses the vendored Setuptools dependency collection issue encountered with 6.15; use a clean, PySide6-only build environment rather than adding arbitrary `backports` packages to a shared interpreter. The permanent specification and CI changes still require native build validation.

### Local build on Windows

From the repository root, using PowerShell and an installed Python 3.12:

```powershell
Set-Location 'Software/GUI - PyQt6-PySide6'
py -3.12 -m venv .venv-build
$python = '.\.venv-build\Scripts\python.exe'
& $python -m pip install -r requirements-build.txt
& $python -m pip check
& $python -m PyInstaller --clean Spikeling-win.spec
```

The expected executable is `dist/Spikeling.exe`. Use a clean build environment and stop if a command fails. Do not copy an old executable after a failed build.

Alternatively, use an existing Conda installation. From the repository root in PowerShell (replace the example Conda path with the actual installation path if `conda` is not on PATH):

```powershell
$conda = "$HOME\anaconda3\Scripts\conda.exe"
& $conda create -n spikeling-build python=3.12 pip -y
Set-Location 'Software/GUI - PyQt6-PySide6'
& $conda run -n spikeling-build python -m pip install -r requirements-build.txt
& $conda run -n spikeling-build python -m pip check
& $conda run -n spikeling-build python -c "import importlib.util as u; assert u.find_spec('PySide6') is not None; assert not any(u.find_spec(m) is not None for m in ('PyQt5', 'PyQt6', 'PySide2'))"
$env:QT_API = 'pyside6'
$env:PYQTGRAPH_QT_LIB = 'PySide6'
& $conda run --no-capture-output -n spikeling-build python -m PyInstaller --clean Spikeling-win.spec
```

Run commands sequentially and stop on any nonzero exit code. Reuse an existing validated `spikeling-build` environment instead of recreating it; do not install packaging dependencies into the general-purpose Python interpreter.

### Local build on Linux or macOS

From the repository root, using a shell and an installed Python 3.12:

```bash
cd 'Software/GUI - PyQt6-PySide6'
python3.12 -m venv .venv-build
.venv-build/bin/python -m pip install -r requirements-build.txt
.venv-build/bin/python -m pip check
```

Select **one** of the following platform-specific commands:

```bash
# Linux
.venv-build/bin/python -m PyInstaller --clean Spikeling-linux.spec
# macOS (instead of the Linux command)
.venv-build/bin/python -m PyInstaller --clean Spikeling-mac.spec
```

The expected executable on either platform is `dist/Spikeling`. Build on the target operating system with the intended Python architecture. The macOS specification produces a standalone executable, not an `.app` bundle, DMG or installer. The specifications do not establish universal-architecture support, minimum operating-system versions, signing or notarisation.

## PyInstaller specifications

The three checked-in `.spec` files are executable build definitions, not merely lists of dependencies. Use them instead of generating a new generic specification from `Main.py`.

| Target | Specification | Executable |
| --- | --- | --- |
| Windows | `Spikeling-win.spec` | `Spikeling.exe` |
| Linux | `Spikeling-linux.spec` | `Spikeling` |
| macOS | `Spikeling-mac.spec` | `Spikeling` |

Each specification runs PyInstaller analysis on `Main.py`, collects Python modules and binaries, adds loose application resources and constructs a one-file executable. None uses a separate `COLLECT` stage. UPX compression is disabled; the application is configured without a console window where that option is applicable. The Windows specification uses `resources/Spikeling.ico` when present; macOS prefers `Spikeling.icns` and falls back to the ICO file. The Linux specification does not define a desktop launcher or executable icon.

The specifications explicitly include selected application modules and verify that critical theme, settings, electrophysiology analysis, update and version modules appear in the analysed pure-Python module list. These checks detect some missing modules before a build is released, but do not establish that the corresponding pages work at runtime.

### Qt runtime plugins

Qt loads some platform-specific functionality dynamically. The specifications locate the Qt plugin directory using `QLibraryInfo` and copy the following plugin groups when present:

| Plugin group | Reason to retain |
| --- | --- |
| `platforms` | Native window-system integration |
| `imageformats` | Runtime image decoding |
| `tls` | HTTPS backend used by the update service |
| `networkinformation` | Network-state support |

A successful executable launch does not prove that TLS, image decoding or serial access works. Test the relevant functionality from the frozen build. Each specification explicitly excludes PyQt5, PyQt6 and PySide2 as alternative bindings, as well as several unused PySide6 modules; review them whenever introducing a new Qt feature. Do not assume the explicit plugin copy is the entire set of modules collected by PyInstaller's hooks.

## Assets and icons

The distribution has two separate resource domains: internal application assets and writable portable teaching or experimental data.

```mermaid
graph TD
    A[GUI source checkout] --> B[PyInstaller specification]
    B --> C[One-file executable]
    A --> D[Committed Data directory]
    C --> E[Release archive]
    D --> E
    E --> F[Extracted executable]
    E --> G[Sibling writable Data directory]
    F --> H[Temporary bundled resource root]
```

### Internal application resources

The specifications include the `resources/` tree, the source UI file `spikeling_gui/ui/forms/UI_Spikeling.ui` and the `translations/` directory when available. They exclude common editable artwork formats (`.psd`, `.blend`, `.xcf`, `.ai`) and selected operating-system metadata files from the resource tree.

The resource tree includes application icons, theme artwork, tetrode images, indicator preview frames and the Tengwar font. The application translation loader uses compiled `spikeling_<language>.qm` catalogues. The specifications copy existing catalogues; they do not compile translations or regenerate Python UI classes. Regenerate and review those files before packaging whenever their sources change.

Qt resources compiled into Python modules and files loaded from the filesystem are different mechanisms. Keep resource manifests, generated modules and loose-file references consistent. Test case-sensitive paths on Linux; a filename mismatch that happens to work on Windows can fail in the packaged Linux application.

### Resource resolution

`spikeling_gui/paths.py` separates the resource root from the executable directory:

| Helper | Source execution | Frozen execution |
| --- | --- | --- |
| `source_gui_directory()` | Directory containing `Main.py` | Source-layout helper; do not use it to locate portable data |
| `application_resource_root()` | GUI source directory | PyInstaller extraction directory (`sys._MEIPASS`) |
| `resource_path(...)` | Relative to source resource root | Relative to extracted resource root |
| `application_directory()` | GUI source directory | Directory containing `sys.executable` |
| `data_directory(kind)` | `Data/<kind>` beside `Main.py` | `Data/<kind>` beside the executable |

One-file PyInstaller builds extract internal assets at runtime. Never write recordings or persistent settings into the temporary resource directory. Use `resource_path()` to resolve bundled artwork and translations; use the portable data helpers for teaching files and recording destinations. User preferences use the separate Qt `QSettings` store, not the temporary bundle.

## Portable Data directory

PyInstaller builds the executable; the release workflow performs the separate ZIP assembly. It exports the committed contents of `Data/` using `git archive`, removes the packaging copy of `Data/.gitignore`, and ensures that the four standard subdirectories exist. Uncommitted and ignored personal files are not included by this mechanism.

The extracted executable and its sibling directory should have the following relationship (an archive may wrap them in a `release/` folder):

```text
Spikeling.exe or Spikeling
Data/
    Neurons/
    Stimuli/
    Recordings/
    Tutorials/
```

| Directory | Intended content |
| --- | --- |
| `Neurons/` | Portable neuron parameter CSV files |
| `Stimuli/` | Portable stimulus protocols |
| `Recordings/` | Default destination for experimental output |
| `Tutorials/` | Reviewed teaching assets and demonstration data |

At the audited revision, the committed `Data/` tree contains `Recordings/README.txt`, `Tutorials/README.md` and `Tutorials/tutorial_CC_spikes.csv`, in addition to its ignore rules. The tutorial recording is a provenance-labelled demonstration asset. There are no committed neuron or stimulus examples in those two directories at this revision, even though several example filenames are permitted by the ignore rules. An allowlisted name is not evidence that a file exists or is committed.

Do not add personal recordings to Git or copy an entire local `Data/` tree into a release archive. To distribute additional teaching files, review their provenance, privacy, licensing and intended contents, adjust the ignore rules if necessary, and explicitly commit the approved files. A separate data-staging script is not required by the current workflow.

### Local distribution smoke test

A raw `dist/` executable does not reproduce the entire release archive. For a meaningful local test, create a fresh writable directory, copy in the executable, and export only the tracked `Data/` content from the exact tested Git revision. Create the standard missing subdirectories. Keep this staging directory separate from your personal data and the source tree. Run the executable from the staged distribution, preferably also launching from a different working directory to test resource path resolution.

## Initial packaging validation

These are proposed acceptance checks, not results from an executed cross-platform build.

| Check | Expected evidence |
| --- | --- |
| P1 — Environment | Record interpreter version, architecture and installed dependency versions; `pip check` succeeds |
| P2 — Build | Correct native spec exits successfully; expected executable exists |
| P3 — Assets | Application starts outside the source checkout; icons, theme artwork, tetrode and indicator previews load |
| P4 — Localisation | Compiled catalogues load; switching language works; Tengwar glyphs render when available |
| P5 — Portable data | Sibling `Data/` layout and committed tutorial contents present; no private data distributed |
| P6 — Writable output | Save a short disposable recording to a writable destination; verify the files |
| P7 — Scientific modules | Exercise the emulator, imaging and extracellular views; inspect the analysis pages |
| P8 — Hardware | Where a board is available, test connection, acquisition and clean disconnection |
| P9 — Network | Verify update checking can complete over HTTPS; distinguish offline or service failures from missing Qt plugins |

Inspect PyInstaller warnings rather than assuming every missing optional import is a defect or that a green build proves the application works. Avoid disabling operating-system security features to run an unverified binary. See [Performance tips](performance-tips.md) for acquisition and recording limitations.

## Release automation and version checking

The desktop [build workflow](https://github.com/OpenSourceNeuro/Spikeling/blob/2f6d4c7/.github/workflows/build.yml) is separate from the [MkDocs workflow](https://github.com/OpenSourceNeuro/Spikeling/blob/2f6d4c7/.github/workflows/docs.yml). A documentation push to `dev_max` may validate the site and produce a preview; it does not, by itself, trigger a desktop release. Production documentation deployment is restricted to `main` pushes or manual runs on `main`.

### Workflow triggers and release channels

The workflow named **Build and Release Spikeling GUI** accepts tag pushes matching `v*.*.*` or `v*.*-*`, and manual dispatches. These are GitHub glob patterns, not strict semantic-version validators. Ordinary branch pushes are not desktop build triggers.

| Invocation | Archive label (`RELEASE_VERSION`) | Publication |
| --- | --- | --- |
| Manual dispatch on a branch, empty `version` input | `dev-<run number>` | Workflow artifacts only |
| Manual dispatch on a branch, nonempty `version` input | Input value | Workflow artifacts only |
| Version tag push | Actual tag name | Workflow artifacts and GitHub release assets |
| Manual dispatch on a tag | Actual tag name, regardless of `version` input | Workflow artifacts and GitHub release assets |

`release_type` accepts `auto`, `prerelease` and `stable`. With `auto`, a hyphen in the ref name marks the build as a prerelease; `prerelease` forces that designation, and `stable` overrides it. This designation affects public releases only on tag refs. Prereleases are not marked as the latest release by the publication action; stable releases are explicitly marked latest. Do not use the stable override to publish an unqualified release candidate. The manual Run workflow control requires the workflow to exist on the default branch.

To test the packaging pipeline without publishing, open the repository's Actions page, select **Build and Release Spikeling GUI**, select **Run workflow**, choose the intended branch (for example `dev_max`) rather than a tag, and optionally supply a development archive label. Review the selected ref and download the resulting platform artifacts from the run summary. A branch label changes archive names, not the application's embedded version.

### Job ordering and failure propagation

The workflow contains three sequential jobs, not a parallel matrix:

```mermaid
flowchart TD
    A[Tag push or manual dispatch] --> B[macOS build]
    B --> C[Linux build]
    C --> D[Windows build]
    B --> E[macOS artifact]
    C --> F[Linux artifact]
    D --> G[Windows artifact]
    E --> H[Release assets on tag refs only]
    F --> H
    G --> H
```

| Job | Runner label | Dependency |
| --- | --- | --- |
| `build-macos` | `macos-latest` | None |
| `build-linux` | `ubuntu-latest` | `build-macos` |
| `build-windows` | `windows-latest` | `build-linux` |

Each job checks out the selected ref with full history and without persisting checkout credentials, configures Python 3.12, installs pinned direct dependencies, verifies required source files, builds its native PyInstaller specification with `--clean --log-level=DEBUG`, assembles the distribution, checks ZIP member integrity and uploads the archive. PyInstaller warning reports are uploaded with `if: always()` if present, before cleanup. The workflow grants `contents: write` for release publication. The runner labels are moving targets; they are not a guarantee of CPU architecture, OS version or compatibility with every host.

The [V2-H8-CI1 run](https://github.com/OpenSourceNeuro/Spikeling/actions/runs/47349045099) at `8f94d1d` completed all three packaging jobs and produced six artifacts, but Linux analysis reported missing EGL/XCB libraries and failed PyQtGraph submodule collection. H8f.4b.1 adds native Qt dependencies to the Linux runner (see [Installation](install.md)) and installs `xvfb` and `xauth` for a pre-build graphical check. The check explicitly selects XCB, creates a PySide6 application and PyQtGraph plot, checks rendering and exits through the Qt event loop. A failed check blocks packaging. It runs in the Python build environment, not in the frozen executable; a passing result does not replace native distribution smoke tests. CI2 qualification is pending.

CI1's macOS build was ARM64 (Apple Silicon); no Intel or universal executable was generated. The existing OS-only archive names and updater selection are unchanged. Record the actual architecture for each candidate and do not advertise Intel compatibility without a separate qualified build.

Each job invokes `softprops/action-gh-release@v3` separately when the ref is a tag. There is no final all-platform publication gate. Consequently, a successful earlier platform can already have published a release before a later job fails. The later dependent jobs normally do not run after an upstream failure. A green platform build or a visible release page is not evidence that all three distributions are present or have been tested. A future improvement would be to assemble and verify all assets before publishing a release in one dedicated job (or publish a draft and promote it only after verification).

### Archive names and layout

The workflow uses the following filenames, with the selected label substituted for `<version>`:

| Platform | Archive | Executable within archive |
| --- | --- | --- |
| macOS | `Spikeling-<version>-macOS.zip` | `release/Spikeling` |
| Linux | `Spikeling-<version>-Linux.zip` | `release/Spikeling` |
| Windows | `Spikeling-<version>-Windows.zip` | `release/Spikeling.exe` |

Each archive also includes `release/Data/` as described above. The macOS and Linux jobs restore executable permission before archiving; Windows uses Python's `zipfile` CLI to preserve empty directories. All three use `ZipFile.testzip()` to check for corrupt members. This check is not a runtime smoke test, a signature, or an authenticity guarantee. The workflow does not currently generate or publish a separate `SHA256SUMS` manifest. The updater can use a checksum asset when one is provided, but the build workflow does not guarantee its availability.

Keep the executable and sibling data directory together after extraction. The workflow artifacts for manual branch runs are distinct from public release assets; neither an artifact label nor a ZIP filename changes the version embedded in the binary.

### Embedded version and release tag consistency

[`spikeling_gui/version.py`](https://github.com/OpenSourceNeuro/Spikeling/blob/2f6d4c7/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/version.py) defines the application version, release date and repository used by the update service. At the audited revision the version is `v3.2.0` and the release date is `2026-11-10`. These values describe that source revision, not the latest public release. The recommended format is `v<major>.<minor>.<patch>` with an optional prerelease suffix, such as `v3.3.0-rc.1`.

!!! warning "Tag/version enforcement is not implemented in the audited workflow"
    The version module's docstring says the release workflow fails when the version differs from the tag. The audited `build.yml` does not contain such a validation step. The tag is used to label archives and select release publication; PyInstaller freezes the version from the source independently. A mismatched tag could therefore label an archive with a different version from the running GUI. Verify the match manually until a separate workflow fix has been implemented and tested.

Before creating a release tag, inspect the intended committed version and date from the repository root. For example, in PowerShell, with a proposed tag that you explicitly choose:

```powershell
$tag = 'v3.3.0-rc.1' # Example only; replace with the intended tag.
$versionFile = 'Software/GUI - PyQt6-PySide6/spikeling_gui/version.py'
$source = git show "HEAD:$versionFile"
if ($LASTEXITCODE -ne 0) { throw 'Cannot read committed version file' }
$match = [regex]::Match(($source -join "`n"), '(?m)^__version__\s*=\s*"([^"\r\n]+)"')
if (-not $match.Success -or $match.Groups[1].Value -cne $tag) {
    throw 'Committed application version does not match the proposed release tag'
}
$source | Select-String 'RELEASE_DATE'
git status --short
git rev-parse HEAD
```

This read-only preflight assumes the current double-quoted version assignment format. It compares the committed file rather than an uncommitted edit. Review the release date, commit, branch, and remaining changes separately. Do not create or move a release tag solely to test packaging. Run a manual branch build first and test its extracted archives. Once release approval is explicit, tag the tested commit following the project's release process; a tag push triggers publication. Avoid moving a published tag to silently replace a release.

### Release workflow acceptance

The following are proposed gates, not reported test results:

| Check | Expected evidence |
| --- | --- |
| R1 — Source identity | Intended commit and tag recorded; embedded version and date reviewed |
| R2 — Development run | Manual branch run completes without creating a public release |
| R3 — Native builds | All three jobs succeed; warning reports reviewed |
| R4 — Distribution layout | Three correctly named ZIPs; each has the executable and expected tracked data |
| R5 — Runtime smoke tests | Extracted applications launch on the intended native platforms and pass P3–P9 where applicable |
| R6 — Release channel | Correct stable or prerelease flag and latest-release designation |
| R7 — Completeness | All three intended assets are present; no partially published release is advertised as complete |
| R8 — Version identity | Running application's reported version matches the intended tag and archive |

If a job fails, inspect the failing step, PyInstaller warning artifact, source ref and dependency versions. Check whether an earlier job already published an asset. Do not treat rerunning or overwriting public release assets as a substitute for resolving the underlying failure and reviewing release integrity.

## Application updates and installation lifecycle

The desktop updater operates on the GUI distribution, not board firmware. Its three main components are `updates/page.py` (user interaction), `updates/service.py` (release discovery and downloads) and `updates/installer.py` (staging and installation). The repository identity and running version come from `version.py`.

### Discovery and version ordering

The GitHub page initiates its first check when opened, not at application startup. Manual checks and changes to the prerelease selection also request release information. Network operations use `QNetworkAccessManager` and Qt signals; the requests are asynchronous, not a separate acquisition worker. A functional Qt HTTPS backend is required in the frozen application.

The service requests `/repos/<owner>/<repo>/releases?per_page=30`, excludes drafts and, by default, excludes GitHub-marked prereleases. It ranks the remaining parseable tags by numeric major, minor and patch values and suffix components, rather than publication date. There is no pagination beyond the first response. For equal numeric versions the unsuffixed release ranks above its release candidates; numeric suffix components put `rc.10` after `rc.2`. The parser accepts missing minor or patch components and treats `+` metadata as a suffix, so it is not a strict Semantic Versioning implementation.

The first ZIP asset whose name contains a matching operating-system token is selected. This is not a CPU-architecture check. The newest ranked release can lack an asset for the running platform; the page then reports that condition rather than automatically choosing an older release. An update is offered only for a newer version with a matching asset, subject to the installation permission check. Automatic installation is restricted to frozen applications with an existing writable installation directory. For source runs, update the checkout through Git; for a manual installation, use the official release archive and the procedure in [Installation](install.md).

### Download and verification

After explicit user confirmation, the service writes the archive to disk as data arrives while calculating SHA-256. It checks the advertised asset size when nonzero. When an asset named `SHA256SUMS.txt` or `SHA256SUMS` is present, the updater first attempts to retrieve it and locate the matching filename. If a digest is obtained, a mismatch rejects and deletes the archive. A failed manifest request or missing matching entry currently falls back to the size check: the digest is not mandatory. A successful download therefore does not imply a verified published SHA-256 digest. The workflow at the audited revision does not generate a checksum manifest.

A checksum provided with an archive can detect corruption but does not independently authenticate its publisher. The code does not establish a signature-based trust chain. Do not equate ZIP integrity, size checks, HTTPS, and signature verification. Preserve experimental recordings outside the installation before updating. Finish all acquisition and confirm that all saves have completed before starting the update; the confirmation dialog asks the user to stop acquisition, but it does not itself enforce that all recordings have been saved.

### Staging, preservation and external helper

The intended installation sequence is shown below. This is an architectural description, not evidence that the audited revision completes an update successfully.

```mermaid
flowchart TD
    A[Discover newer release] --> B[Confirm installation]
    B --> C[Download archive and check integrity]
    C --> D[Extract and validate payload]
    D --> E[Prune conflicting user-data files]
    E --> F[Launch external helper]
    F --> G[Application exits]
    G --> H[Replace executable and merge payload]
    H --> I[Relaunch application]
```

The installer checks archive paths against the extraction root, restores stored permission bits and collapses a single redundant top-level directory when present. It requires the expected executable name, not a validated executable architecture or signature. Extraction and staging are synchronous operations in the page callback; large archives or a slow filesystem can delay the interface.

The intended merge policy removes payload files that would overwrite existing files in the protected paths. This applies to the exact relative path, not to all arbitrary content in the install directory.

| Relative directory | Intended update policy |
| --- | --- |
| `Data/Recordings/` | Preserve existing files with matching paths; merge new files |
| `Data/Neurons/` | Preserve existing files with matching paths; merge new files |
| `Data/Stimuli/` | Preserve existing files with matching paths; merge new files |
| Legacy `Recordings/`, `Neurons/`, `Stimuli/` | Same conflict-pruning policy |
| `Data/Tutorials/` | Distributed content can be overwritten by the payload |
| Other installation paths | Not covered by the protected-directory policy |

Qt user preferences are stored separately through `QSettings`. The merge policy is not a backup mechanism for preferences, recordings or custom files. In particular it does not protect a file created after pruning and before copying, nor does it provide an atomic transaction for a multi-file session directory.

A detached platform helper waits for the application PID to exit, with a nominal 60-second timeout. It moves the previous executable to `.backup`, copies the payload into the installation directory, restores the old executable if the replacement is absent, and attempts to relaunch the new executable. The helpers remove the backup before proving the new application starts. They do not comprehensively check copy success or roll back the complete data tree. The POSIX helper also attempts recursive removal of the macOS quarantine attribute across the installation directory when `xattr` is available; this is broader than necessary and should be reviewed, not reproduced as a recommended manual security workaround. A full transactional rollback, launch-health check and automatic recovery are not implemented.

!!! warning "Automatic update staging defect at the audited revision"
    `updates/page.py` downloads into `install_root() / ".spikeling_update"`. `stage_update()` in `updates/installer.py` removes the entire directory of that name with `shutil.rmtree()` before opening the downloaded ZIP. If removal succeeds, the archive is deleted before extraction. An isolated temporary-directory reproduction of these filesystem operations yields `FileNotFoundError`; a complete live GUI update has not been tested for this documentation audit. Prefer manual installation of a trusted archive in a separate writable directory until this defect is fixed and the complete update path is accepted on each supported platform. A proposed correction is to separate the downloaded archive from the disposable extraction workspace, with explicit ownership and cleanup rules. This page does not modify the updater.

### Installation and update acceptance

Use disposable installations with synthetic recordings and no irreplaceable files. Keep the previous trusted distribution available. A source-level test or a successful archive download is not evidence that a frozen application can install an update. The following gates are proposed, not completed tests.

| Check | Expected evidence |
| --- | --- |
| U1 — Discovery | Stable/prerelease filtering, numeric candidate ordering, no-asset and offline responses |
| U2 — Platform | Correct archive and compatible host architecture; missing asset handled |
| U3 — Integrity | Valid digest accepted; mismatched digest and truncated archive rejected; missing digest explicitly reported |
| U4 — Staging | Actual download destination remains readable through staging; malformed and traversal archives rejected |
| U5 — Permissions | Source run and unwritable install refuse automatic replacement without damaging files |
| U6 — User data | Hashes of existing synthetic recordings, neuron CSVs and stimuli unchanged; new files merged; tutorial policy verified |
| U7 — Acquisition lifecycle | Active and pending saves handled safely; installation cannot discard unsaved acquisition |
| U8 — Restart | Correct version launches on each native platform after normal process exit |
| U9 — Failure recovery | Simulated copy failure, timeout and failed relaunch leave a recoverable installation; failures reported |
| U10 — Cleanup | Stale staging and interrupted downloads handled without deleting unrelated files |

U3, U4, U7 and U9 include desired hardening beyond the present implementation. Do not report them as passing on the strength of the source audit. Run updater tests only after the staging defect has been resolved or in an isolated regression-test fixture.

## Release reproducibility and handover

A repeatable release procedure is not the same as a bit-identical build. Direct dependency pins and a clean PyInstaller build provide a starting point, but moving runners, interpreter patch versions, indirect dependencies, system libraries and archive metadata can differ. The current workflow checks ZIP integrity and required module collection; it does not run the complete acceptance matrices on the frozen applications or publish an independent build provenance attestation.

For each candidate, retain the exact source SHA and tag, embedded version and release date, workflow run identifier, OS and CPU architecture, Python patch version, resolved dependency list (`python -m pip freeze --all`), `pip check` result, PyInstaller warning reports, archive filenames and hashes, and the results of P1–P9, R1–R8 and applicable U1–U10 checks. Record any untested platform explicitly. Use a clean, disposable environment and test from the extracted archive rather than the source checkout. Record manual hardware tests separately from software-only tests.

For example, from a directory holding the three downloaded release ZIPs, use the following read-only PowerShell command to calculate local SHA-256 digests:

```powershell
Get-ChildItem -File -Filter 'Spikeling-*.zip' | Get-FileHash -Algorithm SHA256
```

Compare the results with a trusted published manifest when available. Computing a digest locally without an expected value does not authenticate the file. The proposed future release gate should generate a manifest covering every intended archive, publish it with the complete release, and retain the evidence of the tested builds. Review platform signing and notarisation separately; no such process is demonstrated by the audited workflow.

### Follow-up engineering priorities

| Priority | Finding | Proposed change (not implemented here) |
| --- | --- | --- |
| High | Staging deletes the downloaded archive | Separate download and extraction ownership; regression-test the actual path |
| High | Backup removed before successful launch; incomplete copy failure handling | Validate copy, preserve recovery state and implement a tested rollback |
| High | Optional digest with silent fallback and no workflow manifest | Publish checksums, explicitly report verification status and define fail-closed installation policy |
| High | Tag/version mismatch not rejected; partial releases possible | Validate tag identity and publish only after complete platform acceptance |
| High | Acquisition shutdown depends on user action | Coordinate installation with recording finalisation and exit acceptance |
| Medium | OS-only asset selection and limited release list | Define architecture-aware names and selection; handle pagination and missing platform assets |
| Medium | Broad quarantine removal and no documented signing | Preserve platform security controls and review signing and notarisation |
| Medium | Synchronous extraction and incomplete environment capture | Profile staging and record exact build environments before further optimisation |

## Source references

The following links refer to the audited repository revision rather than a moving development branch.

- [Desktop source directory](https://github.com/OpenSourceNeuro/Spikeling/tree/2f6d4c7/Software/GUI%20-%20PyQt6-PySide6)
- [Runtime dependencies](https://github.com/OpenSourceNeuro/Spikeling/blob/2f6d4c7/Software/GUI%20-%20PyQt6-PySide6/requirements.txt) and [build dependencies](https://github.com/OpenSourceNeuro/Spikeling/blob/2f6d4c7/Software/GUI%20-%20PyQt6-PySide6/requirements-build.txt)
- [Windows specification](https://github.com/OpenSourceNeuro/Spikeling/blob/2f6d4c7/Software/GUI%20-%20PyQt6-PySide6/Spikeling-win.spec), [Linux specification](https://github.com/OpenSourceNeuro/Spikeling/blob/2f6d4c7/Software/GUI%20-%20PyQt6-PySide6/Spikeling-linux.spec) and [macOS specification](https://github.com/OpenSourceNeuro/Spikeling/blob/2f6d4c7/Software/GUI%20-%20PyQt6-PySide6/Spikeling-mac.spec)
- [Resource paths](https://github.com/OpenSourceNeuro/Spikeling/blob/2f6d4c7/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/paths.py) and [preferences and translations](https://github.com/OpenSourceNeuro/Spikeling/blob/2f6d4c7/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/preferences.py)
- [Portable data tree](https://github.com/OpenSourceNeuro/Spikeling/tree/2f6d4c7/Software/GUI%20-%20PyQt6-PySide6/Data) and [build workflow](https://github.com/OpenSourceNeuro/Spikeling/blob/2f6d4c7/.github/workflows/build.yml)
- [Update page](https://github.com/OpenSourceNeuro/Spikeling/blob/2f6d4c7/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/updates/page.py), [release service](https://github.com/OpenSourceNeuro/Spikeling/blob/2f6d4c7/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/updates/service.py) and [installer](https://github.com/OpenSourceNeuro/Spikeling/blob/2f6d4c7/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/updates/installer.py)
