# User guide

Use this guide to operate the Spikeling platform, design controlled investigations and interpret its signals. It covers three complementary experimental domains: electrophysiology, calcium imaging and extracellular recording. The physical board is a computational model neuron, not a biological preparation; the imaging and extracellular workspaces simulate additional measurement processes.

If you have not installed the application, identified your board or completed an initial recording, start with [Getting started](../quickstart/index.md). The [First experiment](../quickstart/first-experiment.md) provides both hardware and software-only pathways.

## What you will learn here

By working through the guide you will learn to select an experimental workspace, establish an appropriate baseline, control one variable at a time, recognise the relevant signals, save a recording and choose a suitable analysis. Distinguish the model's internal state, the electrical or simulated measurement, the displayed trace and the recorded data. These are related but not interchangeable.

## Choose an experimental workspace

<div class="grid cards" markdown>

-   **Electrophysiology — physical board**

    ---

    Use a USB-connected Spikeling in Neuron Interface, with physical inputs and GUI overrides. Investigate current clamp, voltage clamp, excitability and synaptic coupling.

    [Neuron Interface](neuron-interface.md) · [Device overview](device-overview.md) · [Controls and I/O](controls-and-io.md)

-   **Electrophysiology — software only**

    ---

    Use Neuron Emulator to investigate model dynamics without a board, and explore auxiliary neuronal inputs and controlled protocols.

    [Neuron Emulator](emulator-mode.md) · [Electrophysiology analysis](../data-analysis/index.md)

-   **Calcium imaging**

    ---

    Use Imaging Simulation to transform neuronal activity into simulated calcium and fluorescence signals. Explore indicator kinetics, sampling and the limits of spike inference.

    [Calcium imaging simulation](fluorescence-imaging-sim.md) · [Imaging analysis](../data-analysis/fluorescence-analysis.md)

-   **Extracellular recording**

    ---

    Use the Extracellular workspace to explore simulated multichannel potentials, probe geometry, references, filtering and event detection. No physical extracellular electrode is required.

    [Extracellular simulation](extracellular-simulation.md) · [Extracellular analysis](../data-analysis/extracellular-analysis.md)

</div>

## Recommended reading order

| Step | Page | Outcome |
| --- | --- | --- |
| 1 | [Concepts](concepts.md) | Distinguish neuronal dynamics, stimuli, measurement models and timebases. |
| 2 | [Device overview](device-overview.md) | Identify the physical controls and signal pathways, if using a board. |
| 3 | [Controls and I/O](controls-and-io.md) | Connect the appropriate output to the intended input, when required. |
| 4 | [GUI overview](gui-overview.md) | Navigate the application and understand shared controls. |
| 5 | The workspace guide above | Configure the appropriate experimental model or source. |
| 6 | [Recording and export](recording-and-export.md) | Preserve the recording, metadata and experimental conditions. |
| 7 | [Common workflows](common-workflows.md) | Apply the controls to a scientific question and select an analysis. |

## When to use emulator vs hardware

| Objective | Recommended starting point |
| --- | --- |
| Explore intrinsic model dynamics or prepare a class without equipment | Neuron Emulator |
| Investigate physical controls, USB acquisition or inter-unit electrical coupling | Neuron Interface |
| Compare the relationship between spikes and an optical readout | Imaging Simulation, with a running compatible source |
| Explore probe position, reference and event detection | Extracellular simulation, with a running compatible source |
| Reanalyse a previously recorded experiment | The corresponding data analysis workspace |

The emulator and physical board share model concepts, but their inputs, acquisition timing and execution constraints differ. A result obtained in one does not automatically validate the other. Likewise, simulated fluorescence and extracellular signals are not measurements from biological tissue.

## Where to go next

- [Data analysis](../data-analysis/index.md): choose a workflow appropriate to the recorded signals and timebase.
- [Experiments](../experiments/index.md): investigate a scientific question with an explicit protocol and expected outcomes; check each page's validation status.
- [Teaching Hub](../teaching-hub/index.md): prepare classes, choose curriculum modules and define learning outcomes.
- [Hardware revisions](../hardware/revisions.md): identify generation-specific applicability before following electrical or firmware instructions.

## Quick help

Use [Troubleshooting](../quickstart/troubleshooting.md) for startup, USB, recording and unexpected trace behaviour. Record the GUI release or commit, firmware and board revision (if relevant), workspace, source, clamp mode and settings before reporting a problem. The [documentation style guide](../community/documentation-style-guide.md) defines evidence and validation conventions used throughout the website.
