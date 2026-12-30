<img align="left" src="Images/README/spikeling-logo.png" alt="Spikeling logo" width="160">

<a name="documentation"></a>

<h1 align="center">Spikeling Documentation</h1>
<p align="center"><strong>Learn, experiment, teach and develop with Spikeling</strong></p>
<p align="center">User guides, practical activities, technical reference and open educational resources.</p>
<br clear="all">

<p align="center">
  <a href="https://opensourceneuro.github.io/Spikeling/"><img src="https://img.shields.io/badge/documentation-MkDocs-073642" alt="Published MkDocs documentation"></a>
  <a href="docs/teaching-hub/index.md"><img src="https://img.shields.io/badge/education-Teaching%20Hub-859900" alt="Teaching Hub source"></a>
  <a href="https://github.com/OpenSourceNeuro/Spikeling/releases/tag/v3.2.1"><img src="https://img.shields.io/badge/Desktop%20GUI-v3.2.1-268BD2" alt="Published desktop GUI v3.2.1"></a>
  <a href="Archives/"><img src="https://img.shields.io/badge/resources-Archives-586E75" alt="Historical documentation and resources"></a>
</p>

<p align="center">
  <a href="../">Home</a> · <a href="../Software/">Software</a> · <a href="../Hardware/">Hardware</a> · <a href="../Firmware/">Firmware</a> · <strong>Documentation</strong> · <a href="../Archives/">Archives</a> · <a href="../Distribution/">Distribution</a> · <a href="../Governance/">Governance</a>
</p>

---

This directory contains the source of the Spikeling documentation website, educational material, repository illustrations and historical project resources. Spikeling connects an interactive computational neuron model to experimental workflows in electrophysiology, calcium-imaging simulation and extracellular-recording simulation.

**[Read the published documentation](https://opensourceneuro.github.io/Spikeling/)** for the normal reading experience, including navigation, search, figures and formatted scientific notes. Use the relative source links below to inspect or contribute to the documentation on the branch you are currently browsing.

> [!NOTE]
> The published website, this branch's documentation source and the installed GUI release are not necessarily synchronised. Choose the guides and firmware that match your hardware and software versions. A page or module in the navigation is not necessarily a completed or validated resource.

> [!IMPORTANT]
> Check [hardware status and electrical restrictions](../Hardware/#hardware-status-and-electrical-restrictions) before physical experiments or firmware uploads. Original, unremediated 5 V V2.0–V2.4 boards must not be powered or used for upload. V2.5 is unmanufactured, and V3.2 has a known battery-circuit defect (no battery operation; USB-only use limited to independently commissioned existing units). V3.3 is separately in development. Use the emulator without hardware.

## Start here

| I want to… | Recommended starting point |
|---|---|
| Install the desktop application | [Install the GUI](docs/quickstart/install-gui.md) · [Desktop downloads and checksums](../Software/#desktop-downloads) |
| Set up an appropriately commissioned physical Spikeling | [Hardware setup](docs/quickstart/hardware-setup.md) · [Board identification and hardware source](../Hardware/) |
| Identify firmware and flash only appropriately commissioned hardware | [Flashing quickstart](docs/quickstart/flash-firmware.md) · [Firmware source and build guide](../Firmware/) |
| Run my first physical experiment on an appropriately commissioned board | [First experiment](docs/quickstart/first-experiment.md) |
| Explore without hardware | [Emulator mode](docs/user-guide/emulator-mode.md) · [Software README](../Software/) |
| Record and analyse data | [Recording and export](docs/user-guide/recording-and-export.md) · [Data analysis](docs/data-analysis/index.md) |
| Prepare a practical, workshop or course | [Teaching Hub](docs/teaching-hub/index.md) · [Teaching resources](docs/teaching-hub/teaching-resources.md) · [Classroom setup](docs/teaching-hub/classroom-setup.md) |
| Obtain versioned source and educational downloads or licence assistance | [Distribution](../Distribution/) · [Licence guide](../Governance/LICENSING.md) |
| Build or extend the platform | [Hardware](../Hardware/) · [Firmware](../Firmware/) · [Software](../Software/) · [Extending](docs/extending/index.md) |
| Improve the documentation | [Contributing](#contributing-to-the-documentation) · [Local build](#preview-and-build-the-documentation) |

## Learning and experimentation

The documentation is organised around the experimental workflow: formulate a question, configure a model and stimulus, observe and record a response, analyse the data, and interpret the evidence within the limits of the model.

<p align="center"><img src="Images/README/neuron-interface.png" alt="Spikeling Desktop GUI Neuron Interface" width="900"></p>
<p align="center"><sub>Desktop neuronal experimentation. The screenshot illustrates the application, not a version-specific installation guide or a validated experimental dataset.</sub></p>

The [user guide](docs/user-guide/index.md) introduces the controls, concepts, software emulator, fluorescence simulation and recording workflows. The [experiment collection](docs/experiments/index.md) provides practical starting points for:

- [Patch-clamp-style investigations](docs/experiments/patch-clamp-style-labs.md), including the scope of the analogy;
- [Excitability and threshold](docs/experiments/excitability-and-threshold.md) and [adaptation and firing patterns](docs/experiments/adaptation-and-firing-patterns.md);
- [Synapses and inputs](docs/experiments/synapses-and-inputs.md) and [physical two-unit networks](docs/experiments/network-two-units.md);
- [Stimulus recipes](docs/experiments/stimulus-recipes.md) for controlled experimental protocols.

For the current desktop features, including extracellular simulation and modality-specific analysis, see the [Software README](../Software/). Detailed MkDocs coverage is evolving and may lag implementation.

## Teaching Hub

The [Spikeling Teaching Hub](docs/teaching-hub/index.md) is designed for lecturers, teaching-lab coordinators, workshop instructors and educators. It provides an evidence-mapped curriculum architecture of **80 short module specifications** across neurophysiology, instrumentation, sensory neuroscience, networks, computational neuroscience, data analysis, statistics, imaging, extracellular recording, experimental methodology and scientific reasoning.

<p align="center"><img src="Images/README/tutorials.png" alt="Spikeling desktop application tutorial interface" width="900"></p>
<p align="center"><sub>In-application tutorials complement the Teaching Hub's wider curriculum. They are separate resources with their own development and release status.</sub></p>

| Teaching objective | Resource |
|---|---|
| Prepare equipment and a classroom | [Classroom setup](docs/teaching-hub/classroom-setup.md) · [Troubleshooting at scale](docs/teaching-hub/troubleshooting-at-scale.md) |
| Find an existing practical | [Teaching resources](docs/teaching-hub/teaching-resources.md) |
| Select modules by scientific topic | [Module catalogue](docs/teaching-hub/modules/index.md) |
| Construct a course or workshop | [Course pathways and bundles](docs/teaching-hub/course-module-outlines.md) |
| Understand scientific scope and limitations | [Scope, evidence and teaching limits](docs/teaching-hub/scope-and-evidence.md) · [Sources](docs/teaching-hub/sources.md) |
| Design assessment and develop a module | [Learner evidence](docs/teaching-hub/assessment-rubrics.md) · [Development status and validation gates](docs/teaching-hub/development-status.md) |

### Resource maturity

| Resource | Status in the current documentation source |
|---|---|
| Curriculum catalogue and course pathways | Available as curriculum architecture and module specifications |
| Quickstart and selected experiment guides | Available as practical and operational guides; check version and local setup |
| Four selected lab-handout pages | Source-reviewed pilot student worksheets; local validation pending |
| Instructor resources and answer keys | Editable pilot resource pack available; complete instructor-validated answer keys remain outstanding |
| Teaching datasets and notebooks | Three generated artificial-data packages and three guided notebooks available; production acquisition and classroom validation remain separate |
| Assessment scoring rubrics | Learner-evidence requirements and draft assessment resources available; instructor validation remains outstanding |

Consult the [resource inventory](docs/teaching-hub/teaching-resources.md) and [development status](docs/teaching-hub/development-status.md) for the latest source-level status. The presence of a tutorial or recorded example in the GUI does not establish that a complete Teaching Hub module has been validated.

Before running timing-dependent activities, complete the [EPH-04 timing-validation gateway](docs/teaching-hub/modules/electrophysiology.md) using the actual board, firmware, GUI and acquisition settings. Record versions, units, timing assumptions, protocol and analysis decisions. Distinguish model behaviour, the representation of measured signals and biological interpretation.

The three generated dataset packages, guided notebook archive
and editable teaching-resource archive retain their original
version-1 byte identities. The final documentation baseline
audit verified all five ZIPs against their recorded SHA-256
digests and source-member inventories.

Archive integrity does not establish a new execution of the
notebooks or scientific, physical-board or classroom validation.

## Technical documentation and reference

| Documentation area | Scope | Complementary source guide |
|---|---|---|
| [Hardware](docs/hardware/index.md) | Assembly, revisions, calibration, mechanical design and safety | [Hardware README](../Hardware/) · [PCB directory](../Hardware/PCB/) |
| [Firmware](docs/firmware/index.md) | Toolchain, configuration, modes, serial communication and troubleshooting | [Firmware README](../Firmware/) |
| [GUI](docs/gui/index.md) | Installation, settings, operation, packaging and development | [Software README](../Software/) |
| [Data analysis](docs/data-analysis/index.md) | Recording formats, analysis concepts and future notebooks | [Software README](../Software/) |
| [Extending](docs/extending/index.md) | Custom stimuli, neuron models, networks and sensors | [Project source](../) |
| [Reference](docs/reference/index.md) | Glossary, specifications, connectors and controls | Revision-specific source and schematics |
| [About](docs/about/index.md) and [Community](docs/community/index.md) | Project history, roadmap, contribution and licensing | [Repository](../) |

**Technical references:** the following pages now contain developed source-based procedures and evidence, with revision-specific validation limitations: [bill of materials](docs/hardware/bom.md), [assembly](docs/hardware/assembly.md), [calibration](docs/hardware/calibration.md), [firmware build and flash](docs/firmware/build-and-flash.md), [serial protocol](docs/firmware/serial-protocol.md), [GUI installation](docs/gui/install.md), [GUI features](docs/gui/features.md) and [example notebooks](docs/data-analysis/example-notebooks.md). Use each reference within its stated scope. Detailed source documentation does not establish physical, scientific, manufacturing or release acceptance; use the corresponding quickstart and component README only within their restrictions.

## Directory structure

```text
Documentation/
├── README.md             # GitHub entry point (this file)
├── mkdocs.yml            # Site configuration and navigation
├── requirements.in       # Direct documentation dependencies
├── requirements.txt      # Pinned Linux reference dependency set
├── docs/                 # Editable website source
│   ├── quickstart/       # Setup and first experiment
│   ├── user-guide/       # Operation and concepts
│   ├── experiments/      # Practical activities
│   ├── teaching-hub/     # Curriculum and teaching resources
│   ├── hardware/         # Hardware reference
│   ├── firmware/         # Embedded software reference
│   ├── gui/              # Desktop application reference
│   ├── data-analysis/    # Data formats and analysis
│   ├── extending/        # Development and extensions
│   ├── reference/        # Technical reference
│   ├── about/            # Project information
│   ├── community/        # Contribution and licensing
│   ├── assets/           # Website assets
│   ├── overrides/        # Theme overrides
│   └── stylesheets/      # Solarized theme styling
├── Images/               # Repository illustrations and historical images
│   └── README/           # Curated images for GitHub README pages
├── Archives/             # Historical versions and resources
├── .venv-docs/           # Optional local environment (ignored by Git)
└── site/                 # Generated website output (ignored by Git)
```

The website is generated from `docs/`, not from this README. Use `docs/assets/` for images that must be served with the website; `Images/README/` is outside the MkDocs source directory and is used by the repository READMEs. Do not assume that an image in `Images/` is automatically published by MkDocs.

### Historical versions

| Archive | Contents and purpose |
|---|---|
| [Spikeling v1.0](Archives/Spikeling%20v1.0/) | Original manuals, exercises, design files and historical references |
| [Spikeling v2.4](Archives/Spikeling%20v2.4/) | Historical Arduino, GUI and PCB source |
| [Spikeling v3.1](Archives/Spikeling%20v3.1/) | Historical Arduino and PCB source |

Archives are retained for provenance, reproducibility and older hardware. They are not current installation instructions or evidence of compatibility with current releases. Keep archive content and its original notices intact. For active board revisions, start from [Hardware](../Hardware/) and [Firmware](../Firmware/).

## Preview and build the documentation

The website uses [MkDocs](https://www.mkdocs.org/) and [Material for MkDocs](https://squidfunk.github.io/mkdocs-material/), with a custom Solarized light/dark theme, Python API documentation, notebook rendering, Mermaid diagrams, image lightboxes and Git revision dates. Notebook execution is disabled in the current configuration; a successful build does not validate notebook computations.

Use a normal Git checkout with full history, rather than a source ZIP or a shallow clone, for reliable revision-date metadata. Python **3.11** matches the current [documentation workflow](../.github/workflows/docs.yml). The commands below start at the repository root and create a fresh virtual environment outside the checkout. Use a new environment directory if the proposed location already exists. Do not reuse an old `.venv-docs/` environment; create a clean environment instead. Local environments and generated site output are excluded from Git.

### Windows (PowerShell)

```powershell
py -3.11 -m venv "$HOME\.venvs\spikeling-docs-d0c"
$python = "$HOME\.venvs\spikeling-docs-d0c\Scripts\python.exe"
& $python -m pip install "pip==26.2.1"
& $python -m pip install -r Documentation/requirements.txt
& $python -m pip check
Set-Location Documentation
& $python -m mkdocs serve
```

If the Windows Python launcher is unavailable but Anaconda is installed, use a separate Conda environment instead (create it only once):

```powershell
$conda = "$env:USERPROFILE\anaconda3\Scripts\conda.exe"
& $conda create --name spikeling-docs python=3.11 pip -y
& $conda run -n spikeling-docs python -m pip install "pip==26.2.1"
& $conda run -n spikeling-docs python -m pip install -r Documentation/requirements.txt
& $conda run -n spikeling-docs python -m pip check
Set-Location Documentation
& $conda run --no-capture-output -n spikeling-docs python -m mkdocs serve
```

For the strict build below, replace `& $python` with `& $conda run --no-capture-output -n spikeling-docs python` when using Conda.

### macOS and Linux (shell)

```bash
python3.11 -m venv "$HOME/.venvs/spikeling-docs-d0c"
PYTHON="$HOME/.venvs/spikeling-docs-d0c/bin/python"
"$PYTHON" -m pip install "pip==26.2.1"
"$PYTHON" -m pip install -r Documentation/requirements.txt
"$PYTHON" -m pip check
cd Documentation
"$PYTHON" -m mkdocs serve
```

Open <http://127.0.0.1:8000/Spikeling/> while the local preview is running. Edit Markdown files in `docs/`; the preview normally refreshes as changes are saved. Stop the server with Ctrl+C. The direct dependencies are declared in [`requirements.in`](requirements.in). [`requirements.txt`](requirements.txt) pins the dependency set recovered from [the successful Linux documentation build of 13 October 2026](https://github.com/OpenSourceNeuro/Spikeling/actions/runs/38398290911). This reference uses Python 3.11; Windows and macOS may resolve additional platform-specific dependencies. Record `python -m pip freeze --all` after a successful clean build, and review any additional or different packages before declaring that platform reproducible. The documentation workflow installs the same pinned requirements and records the resolved environment in its build log. The Windows-specific `tzdata` dependency was pinned after the successful D0C strict build.

### Strict build and visual checks

From `Documentation/`, using the environment above:

**PowerShell**

```powershell
& $python -m mkdocs build --strict --site-dir "$env:TEMP\spikeling-docs-site"
```

**macOS / Linux**

```bash
"$PYTHON" -m mkdocs build --strict --site-dir "${TMPDIR:-/tmp}/spikeling-docs-site"
```

Do not use `--dirty` or suppress warnings for reference acceptance. Record the Python version, `pip check` result, resolved dependency list and strict build output. The default `site/` output is ignored by Git. Using a separate build destination also preserves any previous local preview or build. Review warnings, broken internal links, figures, equations, tables, navigation and both theme modes. Check edited pages in a narrow browser window as well. Run `git status --short` and `git diff --check` before committing; no environment or generated output should be included in a documentation-only change.

### Publication and versioning

The [GitHub Actions documentation workflow](../.github/workflows/docs.yml) validates relevant pushes and pull requests targeting `main` or `dev_max`, and supports manual dispatch. It checks out full Git history, installs `requirements.txt` on Python 3.11, runs `pip check` and a clean strict MkDocs build, and checks that the homepage and favicon are present.

Development-branch and pull-request builds produce a downloadable `mkdocs-preview-<run ID>` artifact (retained for 14 days). They do not publish a public preview or modify the live website. Only successful pushes to `main` or manual dispatches explicitly selecting `main` can deploy to GitHub Pages, subject to repository environment protection rules. For a manual validation run, select `dev_max`, not `main`.

The site is a single maintained documentation edition, with generation-specific hardware and firmware guidance and shared desktop software documentation. The unused `mike` version provider has been removed. Existing page paths remain stable; historical sources are retained separately in `Archives/`. Record the relevant hardware, firmware and GUI versions when using technical instructions. The base Solarized theme is in `docs/stylesheets/solarized.css`; accessibility and documentation layout refinements are in `docs/stylesheets/documentation.css`.

## Contributing to the documentation

Contributions are welcome from educators, students, researchers and developers. Use the [community contribution guide](docs/community/contribute.md) and the [repository issue tracker](https://github.com/OpenSourceNeuro/Spikeling/issues).

For new or revised pages:

1. Identify the intended audience and whether the page is a guide, technical reference, experiment or module specification. Keep operational instructions separate from theoretical explanations where possible.
2. Work in `docs/`; add a new page to the `nav` section of `mkdocs.yml` when it belongs in the site navigation. Use relative source links and check their targets.
3. Use British English, concise headings, descriptive links, accessible alternative text and captions. Use authentic screenshots with clear model/measurement labels and identify the relevant versions. Preserve attribution and permission for third-party material.
4. Verify commands, controls, units, file formats and claims against current source or a recorded acceptance test. Separate implemented features, published releases, functional tests, scientific validation and planned work.
5. For teaching material, follow the [module-development template](docs/teaching-hub/development-status.md#template-for-later-full-module-development): prerequisites, learning outcomes, instructor preparation, protocol, data specification, analysis, assessment, scientific limits and validation record. Do not mark a resource as released before the corresponding material and evidence are available.
6. Preview the edited pages, run the strict build, inspect the diff and submit a focused contribution with the affected version and any relevant test evidence.

The [documentation style guide](docs/community/documentation-style-guide.md) defines the editorial and scientific contract, including page templates, applicability, evidence labels, mathematical notation, figures and data provenance. Use the [Teaching Hub module contract](docs/teaching-hub/modules/index.md) for educational resources. Equations use MathJax with a pinned browser library loaded from a CDN; a strict build alone does not verify browser rendering.

## Licence and attribution

Spikeling software and firmware are licensed under [GPL-3.0-or-later](../LICENSES/GPL-3.0-or-later.txt). Hardware designs use the [CERN Open Hardware Licence – Strongly Reciprocal v2.0](../LICENSES/CERN-OHL-S-2.0.txt). Original maintained documentation and teaching material that the project is entitled to license are distributed under [CC BY-SA 4.0](../LICENSES/CC-BY-SA-4.0.txt). Archives, datasets, code, third-party assets and material with uncertain rights retain their applicable terms. See the [repository licensing policy](../LICENSING.md) and [licence reference](docs/community/license.md) for scope and attribution.

Cite the original Spikeling publication when appropriate: [Baden et al. (2018), *Spikeling: A low-cost hardware implementation of a spiking neuron for neuroscience teaching and outreach*](https://doi.org/10.1371/journal.pbio.2006760). See [scientific provenance and citation](../#scientific-provenance-and-citation) and the [Teaching Hub sources](docs/teaching-hub/sources.md) for further context. The original publication does not independently validate every later platform extension.

Educational documentation is developed by Maxime J. Y. Zimmermann and Artemis Koumoundourou, with teaching and testing feedback from Lucia Zanetti and the wider community. See [authors and contributors](../AUTHORS.md), [project provenance](../PROVENANCE.md) and [citation metadata](../CITATION.cff).


The [archived V2.5 firmware](../Archives/Spikeling_V2/V2.5/Firmware/) predates the current development sketch. V2.5 is the through-hole design in development. It has never been manufactured, sold or used and will have no battery circuit. The archived V2.5 firmware is an earlier development snapshot. V3.2 is a documented reference design with a known battery-circuit defect. V3.3 is a separate development effort to correct that circuit.
