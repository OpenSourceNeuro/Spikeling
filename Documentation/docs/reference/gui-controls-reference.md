# GUI controls

Use this page to find the operational and scientific descriptions of desktop controls. It is a reference index rather than a complete list of Qt widget identifiers. For the application layout, see the [GUI overview](../user-guide/gui-overview.md); for implementation and capability limits, see [Desktop software features](../gui/features.md).

## Control groups

| Control group | Where to find its description |
| --- | --- |
| Connection, source selection and board controls | [Neuron Interface](../user-guide/neuron-interface.md), [Controls and I/O](../user-guide/controls-and-io.md) |
| Neuron modes, inputs, current clamp and voltage clamp | [Neuron Interface](../user-guide/neuron-interface.md), [Modes and features](../firmware/modes-and-features.md) |
| Model parameters, stimulus design and simulation speed | [Emulator mode](../user-guide/emulator-mode.md), [GUI features](../gui/features.md), [Performance](../gui/performance-tips.md) |
| Recording destinations, capture and export | [Recording and export](../user-guide/recording-and-export.md) |
| Appearance, language and tutorials | [Settings, themes and language](../gui/settings-themes-language.md) |
| Software version and updates | [Packaging](../gui/packaging.md) |

## Workspace reference

| Workspace | Live controls | Analysis controls |
| --- | --- | --- |
| Neuron Interface | [Hardware acquisition](../user-guide/neuron-interface.md) | [Electrophysiology analysis](../data-analysis/index.md) |
| Neuron Emulator | [Software-only simulation](../user-guide/emulator-mode.md) | [Electrophysiology analysis](../data-analysis/index.md) |
| Imaging | [Calcium and fluorescence simulation](../user-guide/fluorescence-imaging-sim.md) | [Calcium imaging analysis](../data-analysis/fluorescence-analysis.md) |
| Extracellular | [Electrode geometry, noise, reference and detection](../user-guide/extracellular-simulation.md) | [Extracellular analysis](../data-analysis/extracellular-analysis.md) |
| Neuron and Stimulus Generators | [GUI features](../gui/features.md), [Stimulus recipes](../experiments/stimulus-recipes.md) | [Common workflows](../user-guide/common-workflows.md) |

## Defaults, units and applicability

Do not treat every displayed value as a factory default: the current neuron preset, source, clamp mode, board generation, control ownership and application state can affect which values are effective. A GUI control may also have a different role in a live simulation and in analysis of a saved recording. Check the relevant workspace description and its stated validation scope before comparing experiments.

For timing, distinguish the requested board or emulator speed from the model timebase and plot refresh cadence; see [Performance, acquisition and rendering](../gui/performance-tips.md). For board-specific electrical limits, use [Hardware revisions](../hardware/revisions.md), [Pinout and connectors](pinout-and-connectors.md) and [Firmware configuration](../firmware/configuration.md).

Record the actual experimental settings and applicable source or firmware version alongside the data. A complete per-widget inventory and generation-specific default matrix remain outside this reference index; use the linked feature and workspace descriptions rather than assuming unlisted controls are supported.
