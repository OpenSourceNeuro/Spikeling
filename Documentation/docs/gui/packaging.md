# Packaging

Spikeling is distributed as a portable desktop application for Windows, Linux and macOS. This page documents how to construct and validate the application bundle. For ordinary installation and source execution, see [Installation](install.md); for the application layout, see [Developer notes](developer-notes.md).

The reference environment below retains the V2-H8e Windows packaging correction. The release and updater sections describe the integrated G2d implementation and G2e production activation candidate; see the qualification record for exact source identities. See [Updater qualification and recovery](updater-qualification.md) for the operator-reported acceptance and outstanding release gates. This is not a declaration of current public release availability.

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

The V2-H8e RC2 Windows candidate passed local source and frozen startup, live acquisition and ten connection/disconnection cycles in each application using Python 3.12.16 and the versions above. This is operator-reported acceptance of the local candidate, not cross-platform release qualification. PyInstaller 6.17.0 addresses the vendored Setuptools dependency collection issue encountered with 6.15; use a clean, PySide6-only build environment rather than adding arbitrary `backports` packages to a shared interpreter. Subsequent native Windows frozen qualification and the revised artifact-only CI run #112 passed; tagged pre-release run #113 also passed.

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

The three desktop `.spec` files are executable build definitions, not merely lists of dependencies. Use them instead of generating a new generic specification from `Main.py`.

| Target | Specification | Executable |
| --- | --- | --- |
| Windows | `Spikeling-win.spec` | `Spikeling.exe` |
| Linux | `Spikeling-linux.spec` | `Spikeling` |
| macOS | `Spikeling-mac.spec` | `Spikeling` |
| Windows independent recovery | `Spikeling-recovery-win.spec` | `Spikeling-Recovery.exe` |

Each desktop specification runs PyInstaller analysis on `Main.py`, collects Python modules and binaries, adds loose application resources and constructs a one-file executable. None uses a separate `COLLECT` stage. UPX compression is disabled; the application is configured without a console window where that option is applicable. The Windows specification uses `resources/Spikeling.ico` when present; macOS prefers `Spikeling.icns` and falls back to the ICO file. The Linux specification does not define a desktop launcher or executable icon.

The desktop specifications enforce the updater module and Qt collection contract via `tools/frozen_contract.py`. The independent Windows recovery specification uses `Recovery.py` and a restricted recovery dependency closure, without the desktop Qt or scientific stack. Build it separately with `python -m PyInstaller --clean Spikeling-recovery-win.spec`. Collection checks do not replace runtime tests.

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

PyInstaller builds the executable; the release workflow performs the separate ZIP assembly. `tools/package_release.py` exports the committed `Data/` tree at HEAD using `git archive`, excludes `.gitignore` and every entry below `Data/Recordings/` (even tracked files), and creates the four standard subdirectories. Uncommitted and ignored files are not distributed.

The extracted executable and its sibling directory should have the following relationship (older archives may wrap them in a `release/` folder; new archives use the root layout):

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

Only reviewed committed resources in `Neurons`, `Stimuli` and `Tutorials` are candidates for distribution. `Recordings` is distributed empty; its historical tracked README is not included. Inspect the actual candidate archive to establish its contents.

Do not add personal recordings to Git or copy an entire local `Data/` tree into a release archive. To distribute additional teaching files, review their provenance, privacy, licensing and intended contents, adjust the ignore rules if necessary, and explicitly commit the approved files. Use the same packager as CI for candidate archives.

### Local distribution smoke test

A raw `dist/` executable does not reproduce the entire release archive. For a meaningful local test, build and package with the same tool used by CI, then extract the resulting archive into a fresh writable directory. For example, on Windows from the GUI directory: `python tools/package_release.py package --version=dev-local --platform Windows --binary dist/Spikeling.exe --output release-assets`. Keep this staging directory separate from your personal data and the source tree. Run the executable from the staged distribution, preferably also launching from a different working directory to test resource path resolution.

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

The desktop workflow (`.github/workflows/build.yml`) is separate from the MkDocs workflow (`.github/workflows/docs.yml`). A documentation push does not itself publish a desktop release. Production documentation deployment is restricted to `main` pushes or manual runs on `main`.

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

The three native builds run sequentially, followed by one assembly job and a tag-only publication job.

```mermaid
flowchart TD
    A[Tag push or manual dispatch] --> B[macOS build]
    B --> C[Linux build]
    C --> D[Windows build and recovery tests]
    B --> E[Assemble and verify complete release]
    C --> E
    D --> E
    E --> F[Complete release workflow artifact]
    F --> G[Tag only: create draft]
    G --> H[Verify remote asset inventory]
    H --> I[Publish release]
```

| Job | Runner label | Dependency |
| --- | --- | --- |
| `build-macos` | `macos-latest` | None |
| `build-linux` | `ubuntu-latest` | `build-macos` |
| `build-windows` | `windows-latest` | `build-linux` |
| `assemble-release` | `ubuntu-latest` | All three builds |
| `publish-release` | `ubuntu-latest` | Assembly; tag refs only |

Each build checks out the selected ref, installs pinned dependencies, checks required source files and the release label, builds its native specification, packages with `tools/package_release.py` and uploads artifacts. Warning reports are uploaded before cleanup. Linux retains its pre-build XCB/PyQtGraph smoke check. Windows also builds `Spikeling-Recovery.exe` and requires at least 16 passing frozen recovery/process-death cases with no skips, failures or errors in that test report.

The assembly job validates exactly one archive per platform and one Windows recovery executable of matching architecture, and generates `SHA256SUMS.txt`. The checksum manifest is ordered by case-sensitive filename strings, independent of host path ordering. All four source checkouts are pinned to the triggering commit. It uploads `spikeling-complete-release`. A branch dispatch ends at artifacts. On tags only, the publication job verifies checksums, refuses an existing release for the tag, creates a draft with all five files, compares remote uploaded asset names, sizes and count with the local inventory, then publishes. Only this final job has release-write permission. A failed upload or inventory check can leave a draft for explicit review; remote assets are not re-downloaded and rehashed by this step.

The historical CI1 run at `8f94d1d` produced three platform builds but reported Linux dependency problems and built macOS for ARM64 only. The revised pipeline subsequently passed in runs #112 and #113. These built macOS ARM64, Linux x86-64 and Windows x86-64; complete native Linux/macOS application runtime acceptance remains outstanding. Runner labels are not CPU-architecture guarantees.

### Archive names and layout

| Platform | Asset name | Archive executable |
| --- | --- | --- |
| macOS | `Spikeling-<version>-macOS-<arch>.zip` | `Spikeling` |
| Linux | `Spikeling-<version>-Linux-<arch>.zip` | `Spikeling` |
| Windows | `Spikeling-<version>-Windows-<arch>.zip` | `Spikeling.exe` |
| Windows recovery | `Spikeling-Recovery-<version>-Windows-<arch>.exe` | Standalone executable |
| Checksums | `SHA256SUMS.txt` | SHA-256 for the four binary assets |

`<arch>` is `x86_64` or `arm64`, derived from the executable's PE, ELF or Mach-O header and checked against the build host. The packager rejects unsupported headers, nonportable paths and invalid archive contents. It does not produce universal or 32-bit binaries. The ZIP root contains the executable and sibling `Data/`; older assets may use another layout. The manifest is an integrity check, not a publisher signature. A development archive label does not change the embedded version.

### Embedded version and release tag consistency

`spikeling_gui/version.py` defines the application version, release date and repository used by the updater. The packager validates portable labels and, for tagged builds, requires the parseable tag to match the embedded version exactly. The workflow performs this check before freezing each platform and during assembly. A branch label need not match the embedded version. Stable production automatic installation has the narrower `vMAJOR.MINOR.PATCH` policy.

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

| Check | Expected evidence |
| --- | --- |
| R1 | Intended committed source, version and tag identity reviewed |
| R2 | Branch dispatch completes with no public release created |
| R3 | Three native builds pass; warning reports and Windows recovery test report reviewed |
| R4 | Complete artifact contains three ZIPs, standalone Windows recovery EXE and manifest |
| R5 | Extracted applications pass applicable native smoke tests; no research recordings distributed |
| R6 | Correct release channel and latest designation on explicitly approved tag |
| R7 | Draft contains exactly five uploaded assets before publication; published inventory checked |
| R8 | Running GUI version and architecture match candidate metadata and recorded hashes |

These checks apply to every candidate; see [Updater qualification and recovery](updater-qualification.md) for completed CI and tagged pre-release evidence. A tag dispatch publishes; use a branch dispatch first. Do not create or move a tag merely to exercise the build. Inspect a failed draft before any retry.

## Application updates and installation lifecycle

The updater handles the desktop application, not firmware. `updates/page.py` coordinates user interaction; `service.py` handles Qt networking; `releases.py` implements metadata and version selection; `installer.py`, `transaction.py`, `data_merge.py`, `worker.py`, `activation.py`, `health.py`, `shutdown.py`, `instance.py`, `space.py` and `recovery.py` implement the staged transaction and recovery contract.

### Discovery and version ordering

The GitHub page requests the first 30 releases when opened or explicitly refreshed. Drafts are excluded and prereleases are excluded by default. Numeric versions and prerelease identifiers determine precedence; build metadata does not make an otherwise equal release newer. Legacy one/two-component numeric tags remain parseable. No pagination is implemented. The newest eligible release is reported even if it has no compatible asset; the service does not silently select an older version. Automatic selection requires a unique exact product/tag/platform/architecture archive declaration and a unique valid checksum asset with bounded HTTPS metadata. Legacy OS-only assets remain manual.

### Download and verification

A published `SHA256SUMS.txt` (or `SHA256SUMS`) entry for the exact archive basename is mandatory for automatic installation. Missing, invalid, ambiguous or mismatched manifests fail closed. Archive size and SHA-256 must both match; partial downloads are not executable payloads. The service bounds release-list data to 4 MiB, manifests to 1 MiB and archives to 2,147,483,647 bytes, with 64 KiB download reads and a 60-second inactivity timeout. ZIP validation limits members to 50,000 and expanded bytes to 2 GiB and rejects unsafe paths, unsupported entries and unexpected payloads. Free-space checks are repeated before critical stages. HTTPS and SHA-256 do not constitute independent publisher authentication.

### Transaction lifecycle and preservation

```mermaid
flowchart TD
    A[Discover compatible release] --> B[Explicit confirmation and verified download]
    B --> C[Validate archive and stage transaction]
    C --> D[Worker ready and recording-aware close]
    D --> E[Owner exits; add-only data merge]
    E --> F[Backup and activate executable]
    F --> G[Authenticated replacement startup]
    G --> H[Confirmed startup and integrity: COMMITTED]
    G --> I[Failed startup: verified rollback or recovery required]
    H --> J[Next ordinary launch: verify and archive history]
    I --> K[Offline recovery if unresolved]
```

| Relative directory | Update policy |
| --- | --- |
| `Data/Recordings/`, legacy `Recordings/` | Entire contents are user-owned; update never publishes payload files here |
| `Data/Neurons/`, `Data/Stimuli/`, `Data/Tutorials/` | Add only; preserve existing files, including official tutorial files |
| Legacy `Neurons/`, `Stimuli/` | Add only; preserve existing files |
| Other installation paths | Not arbitrary payload destinations; do not assume the updater manages them |

Authorisation requires a successful recording-aware close and actual owner exit. Pending asynchronous saves, failed saves, unresolved failed extracellular sessions and pending voltage protocol finalisation prevent authorisation. After a successful authenticated startup, the worker verifies stability and binary integrity before committing. Ordinary startup archives valid `COMMITTED` or `ROLLED_BACK` journals using both leases and verified executable/backup identity. It does not recover an unresolved activation or purge evidence. Rollback restores the executable, not the entire data tree; newly merged files may remain. Keep independent scientific backups.

### Installation policy

The G2e development candidate sets `PRODUCTION_INSTALLATION_ENABLED = True`; the published `v3.2.1-rc.1` qualification pre-release has the gate disabled. The enabled policy permits only native Windows x86-64 frozen `Spikeling.exe` in its actual installation directory, a newer stable tag, a matching archive and manifest. Source mode, emulated/unknown architectures and prereleases are excluded from normal production permission. Installation requires explicit user confirmation. Final gate-enabled frozen CI and an unscoped stable HTTPS update remain outstanding. Use [manual update](../quickstart/install-gui.md#manual-update) until an approved enabled release is available, or whenever eligibility checks fail. Qualification overrides are scoped to a disposable directory and exact tag, not a security boundary or public feature. See [Updater qualification and recovery](updater-qualification.md) for recorded results and recovery instructions.

## Release reproducibility and handover

A repeatable release procedure is not the same as a bit-identical build. Direct dependency pins and a clean PyInstaller build provide a starting point, but moving runners, interpreter patch versions, indirect dependencies, system libraries and archive metadata can differ. The current workflow validates packages, requires frozen Windows recovery tests, and produces checksums; it does not run the full scientific GUI acceptance matrices on frozen applications or publish an independent provenance attestation.

For each candidate, retain the exact source SHA and tag, embedded version and release date, workflow run identifier, OS and CPU architecture, Python patch version, resolved dependency list (`python -m pip freeze --all`), `pip check` result, PyInstaller warning reports, archive filenames and hashes, and the results of P1–P9, R1–R8 and applicable updater qualification checks. Record any untested platform explicitly. Use a clean, disposable environment and test from the extracted archive rather than the source checkout. Record manual hardware tests separately from software-only tests.

For example, from a directory holding the downloaded binary release assets, use the following read-only PowerShell command to calculate local SHA-256 digests:

```powershell
Get-ChildItem -File | Where-Object { $_.Name -match '^Spikeling-.*\.(zip|exe)$' } | Get-FileHash -Algorithm SHA256
```

Compare each digest with the exact basename entry in the published `SHA256SUMS.txt`. Computing a digest without a trusted expected value does not authenticate a file. Signing and notarisation remain separate work.

### Outstanding release qualification

- Qualify the final gate-enabled artifact-only CI build and native Windows runtime; validate native frozen Linux and macOS startup and scientific smoke checks separately.
- Scoped production HTTPS installation and tagged pre-release publication passed. Qualify an ordinary unscoped stable HTTPS installation and record the stable publication separately.
- Retain transaction evidence and backups; automatic retention/pruning and independent publisher signatures are not implemented.
- Keep incomplete general localisation and incremental Tengwar work recorded as deferred; see [Settings, themes and language](settings-themes-language.md).

## Source references

Current implementation references are repository-relative source paths, not links to older revisions that predate the G2d changes. Review `tools/package_release.py`, `tools/frozen_contract.py`, the four specifications, `spikeling_gui/updates/`, `Recovery.py` and `.github/workflows/build.yml` in the candidate checkout. For historical environment and scientific references, see [Developer notes](developer-notes.md).
