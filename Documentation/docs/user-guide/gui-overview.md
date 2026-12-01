# GUI overview

The Spikeling desktop graphical user interface (GUI) provides live model control, signal visualisation, recording, offline analysis and tools for designing neuronal parameters and stimulus protocols. The interface is organised by experimental domain rather than by a single acquisition workflow.

## Applicability and prerequisites

This overview describes the development application at commit [`b8657ae`](https://github.com/OpenSourceNeuro/Spikeling/tree/b8657ae6f069321f6cc683c34aa8d6272b151798), which declares GUI version 3.2.0. Older releases may have different labels, controls, analysis features or compatibility. Subsequent local development changes must be reconciled against the release that ultimately accompanies this guide. Labels in this page refer to the English interface; some descriptive names are used where the exact visible wording varies.

Complete [GUI installation](../quickstart/install-gui.md) first. For physical experiments, also complete [Hardware setup](../quickstart/hardware-setup.md). No board is required to use the emulator or the offline analysis tools. Imaging and extracellular simulation require the appropriate running neuronal source.

## Mental model: what the GUI is doing

The application performs several distinct functions. Select a model or hardware source, configure its inputs, observe the output, record the data and analyse that recording. The live plot is not itself a recording, and choosing a waveform in a generator is not the same as delivering it to the neuron.

```mermaid
flowchart LR
    A[Neuron Generator] --> C[Neuron Interface or Emulator]
    B[Stimulus Generator] --> C
    C --> D[Electrophysiology recording]
    C --> E[Imaging Simulation]
    C --> F[Extracellular simulation]
    E --> G[Imaging recording]
    F --> H[Extracellular recording]
    D --> I[Neuron Data Analysis]
    G --> J[Imaging Data Analysis]
    H --> K[Extracellular analysis]
```

This is a conceptual workflow, not a wiring diagram or a guarantee of identical acquisition formats across workspaces. The physical stimulus generator needs a suitable electrical or optical route to affect the board's neuronal model; see [Controls and I/O](controls-and-io.md).

## Left-hand navigation: workspaces

Use the main menu to choose a domain. The corresponding submenu provides access to its experimental and analysis pages. Select the home/title control to return to the application homepage. Use menu-collapse controls to make space for the plots; this is a layout operation, not a way of starting or stopping an experiment.

| Domain | Workspace | Purpose |
| --- | --- | --- |
| Spikeling | Neuron Interface | Connect a physical board, control the experiment and observe live telemetry. |
| Spikeling | Neuron Emulator | Run a software neuronal model, including auxiliary neuronal inputs. |
| Spikeling | Data Analysis | Load an electrophysiology recording, detect spikes, align, average and compare responses. |
| Spikeling | Tutorial | Guided activities for the neuronal workspaces and analysis. |
| Imaging | Imaging Simulation | Derive simulated calcium and fluorescence from the selected neuronal source. |
| Imaging | Data Analysis | Inspect, align and compare imaging recordings. |
| Imaging | Tutorial | Guided imaging simulation and analysis activities. |
| Extracellular | Scope | Simulate multichannel extracellular potentials, inspect the live traces and record data. |
| Extracellular | Recording / analysis | Inspect saved recordings and compare event detection and processing settings. |

The Extracellular submenu and analysis labels may evolve. In the audited implementation, the scope and saved-recording page are separate destinations, and the tetrode geometry editor opens in an auxiliary window.

| Shared destination | Purpose |
| --- | --- |
| Neuron Generator | Create and save custom model-parameter definitions. |
| Stimulus Generator | Design, preview and save stimulus protocols. |
| Settings | Change appearance, plot preferences and available application language. |
| About | Project and application information. |
| GitHub | Access the repository and application update functionality. |

The web documentation's [Teaching Hub](../teaching-hub/index.md) and [Experiments](../experiments/index.md) complement the in-app tutorials; they are not additional experimental acquisition pages.

## Anatomy of an experimental workspace

```mermaid
flowchart TB
    A[Top controls: connection or source, speed, model selection]
    B[Left navigation: workspace and submenu]
    C[Live plots: axes, traces and display controls]
    D[Right controls: grouped experimental parameters]
    E[Recording controls: filename, Record, status, Open folder]
    A --> C
    B --> C
    D --> C
    C --> E
```

Conceptual layout of the neuronal workspaces. The exact positioning and available controls vary by page, version and window size. A change to a trace's display colour or visibility is not a change to the experimental model. Do not infer the contents of the recording solely from the visible traces.

### Hide/Show menus

Collapse the main menu, submenu or parameter panels when you need more plot space. Expand the relevant parameter group when changing a setting. Do not treat closing a menu, switching pages or hiding a trace as a substitute for stopping a recording, disconnecting a source or resetting a model.

## Spikeling → Neuron Interface (hardware mode)

For the full control reference, experimental procedures and validation limits, see [Neuron Interface](neuron-interface.md).

### Connect to a device

1. Connect the correct hardware revision using a USB data cable.
2. Open **Neuron Interface** and identify the correct serial port by comparing available ports before and after connecting the board.
3. Select the port and click **Connect**. Wait for successful telemetry and an updating live plot.
4. Check the clamp mode and input settings before applying a stimulus.
5. Stop the recording and wait for the save status before clicking **Disconnect** or unplugging the board.

A listed port indicates USB enumeration, not a completed serial handshake. Selecting a port alone does not establish a connection in the audited manual-connection implementation. If the port opens but no valid data arrive, follow [Troubleshooting](../quickstart/troubleshooting.md) rather than repeatedly reflashing the board.

### What you see on the oscilloscope (central plot)

| Signal | Interpretation |
| --- | --- |
| Vm | Model membrane potential, normally expressed in mV. |
| Stimulus | Generated stimulus command or marker; its presence does not establish that the neuron received a current or optical input. |
| Total input current | Summed model drive in current clamp (CC); interpret the displayed current according to the active clamp mode and recorded units. |
| Synapse 1 and Synapse 2 | Presynaptic voltage and/or synaptic contribution, according to the selected trace. |

Use the trace checkboxes and axis labels to choose the quantities relevant to the question. Colours are configurable in Settings: identify a trace by its label and units, not only its colour. Consult [Concepts](concepts.md) for the distinction between neuronal threshold, spike indication and offline detection.

### Speed control (display rate)

Despite its location near the oscilloscope, the speed control changes the requested rate of model-time progression, not merely the graphical redraw rate. The reference numerical integration interval is $\Delta t_{\mathrm{model}}=0.1\,\mathrm{ms}$ in the audited V3 firmware and emulator.

$$
s=\frac{\Delta t_{\mathrm{model}}}{\Delta t_{\mathrm{wall}}}
$$

Here $s$ is the nominal speed factor and $\Delta t_{\mathrm{wall}}$ is the requested wall-clock interval between integration steps. On compatible hardware, the GUI requests a firmware loop interval. The emulator schedules integration steps from elapsed wall time and uses a separate display redraw cadence.

| Setting | Nominal interpretation |
| --- | --- |
| x 0.05 (default) | 50 ms model time per second of wall-clock time; 2 ms nominal wall-clock interval per step. |
| x 0.1 | 100 ms model time per second of wall-clock time. |
| x 0.2 | Maximum exposed board slider factor in the audited implementation; 0.5 ms nominal wall-clock interval. |
| x 1 | Model time equals wall-clock time if the requested rate is sustained; available in the emulator ladder, not the board slider. |

The audited board ladder is x 0.005, x 0.01, x 0.025, x 0.05, x 0.1 and x 0.2; the emulator ladder extends to x 2. A requested factor does not certify achieved cadence, sampling rate or serial throughput. Keep the speed constant when comparing conditions and use the recording's timebase for quantitative analysis. Never infer firing rate directly from the animation speed.

### Neuron mode selection

For the Neuron Interface (with a connected board) and the main neuron in Neuron Emulator, select a built-in model parameter set directly from the neuron mode selector. The user selection applies the preset without a separate Apply button in the implementation at `2f6d4c7`. The Browse control imports and applies a compatible custom neuron definition for the main neuron. Emulator auxiliary neurons retain their own Apply buttons; older desktop releases may also require Apply for the main neuron. Verify the effective model and response before beginning a recording.

Keep the stimulus and other controls unchanged when comparing different intrinsic model parameters. See [Concepts](concepts.md) for the meaning of the Izhikevich parameters and their limitations.

### LED and buzzer controls (classroom ergonomics)

On supported board firmware, the indicator controls enable or disable visual and audible feedback. On V3 the LED enable state governs both onboard RGB indicators; the external optical stimulus is a separate output. Disabling an indicator does not silence model spiking or stop recording. Use the live trace or recorded data rather than the presence of a flash or sound as the sole evidence of neuronal activity.

### The right-hand parameter panel (where most teaching happens)

The neuronal interface groups controls into Stimulus, Neuron, Pharmacology, Synapse 1 and Synapse 2. Expand one group at a time to locate the relevant control. GUI overrides and physical controls are alternative sources for individual commands, not two independent contributions from the same knob. Disabling a physical-control override may restore a non-neutral knob setting. Confirm the effective value and clamp mode before and after switching sources.

| Group | Typical controls and purpose |
| --- | --- |
| Stimulus | Built-in frequency and strength, custom stimulus and protocol preview. Confirm physical routing on hardware. |
| Neuron | Patch control, CC/VC selection, optical gain and dynamics, noise and membrane model options as supported. |
| Pharmacology | Modelled drug-dependent effects on intrinsic or synaptic behaviour; not a biological dose-response measurement. |
| Synapse 1 / 2 | Gain, decay and short-term plasticity (STP); additional release and receptor settings where supported. |

In CC, Patch specifies injected current. In voltage clamp (VC), it sets a voltage command; compatible implementations provide passive or active membrane options. Do not interpret VC current as the same quantity as CC input drive. Detailed workspace instructions and validation limits are covered in subsequent pages and experiments.

### Recording (CSV logging)

The shared recording controls on the neuronal and imaging pages use a portable recording directory, `Data/Recordings/`, beside the packaged executable or under the GUI source directory when running from source.

1. Enter a new filename (not an absolute path); the shared control adds `.csv` when necessary.
2. With the appropriate source running, press **Record**.
3. Keep the relevant experimental settings constant, or document exactly when a protocol changes them.
4. Stop the recording using the recording control and wait for confirmation of a successful save.
5. Use **Open folder** to locate the files. Preserve the accompanying metadata when generated.

The folder display is read-only in the audited shared widget. **Open folder** opens the destination; it does not select a different one. Existing filenames may prompt for replacement; use unique names and decline replacement unless intended. The extracellular recorder has its own format and lifecycle, so use its saved-recording guidance rather than assuming every acquisition has the neuronal CSV schema.

See [Recording and export](recording-and-export.md) and [Data analysis](../data-analysis/index.md).

## Spikeling → Neuron Emulator (no hardware required)

Open Neuron Emulator and start its model. Select a neuron and clamp mode, establish a controlled baseline, and apply the relevant simulated inputs. No physical serial connection or TRS cable is needed. The emulator supports model-based experiments and auxiliary neuronal activity, but its timing, initial conditions, random sources and electrical assumptions are not a physical board calibration. See [Emulator mode](emulator-mode.md) for the dedicated workflow.

## Spikeling → Data Analysis (quick classroom analysis)

The electrophysiology analysis page operates on saved neuronal recordings. Use the Recording view to inspect a file and establish the timebase, units and detector configuration. Align and average repeated trials where trigger or step information supports the procedure, examine step responses and compare conditions with an explicit reference. Do not assume that a single threshold or an analysis preset is appropriate to all neuron modes. Preserve the raw recording separately from exported results.

## Imaging → Imaging Simulation

Select the hardware or emulator source and ensure that it is running before receiving live samples in Imaging Simulation. The workspace provides modelled calcium and fluorescence responses, indicator and acquisition settings and recording. The fluorescence signal is a transformed observation of model activity, not a direct voltage measurement. Use Imaging Data Analysis for saved imaging recordings. See [Calcium imaging simulation](fluorescence-imaging-sim.md) and [Imaging analysis](../data-analysis/fluorescence-analysis.md).

## Extracellular → Scope and saved-recording analysis

Select the appropriate running hardware or emulator source and connect the scope. Inspect multichannel simulated potentials and, where needed, use the tetrode geometry window to change probe geometry. Reference, filter, noise and detection settings change the observed signal or its processing; they do not necessarily change the underlying neuronal model. Distinguish the raw acquisition from a processed view and detected events. Stop and finalise the recording before moving to the saved-recording analysis page. See [Extracellular simulation](extracellular-simulation.md) and [Extracellular analysis](../data-analysis/extracellular-analysis.md).

## Neuron Generator (build and save neuron modes)

Select a suitable starting model, modify the parameters deliberately, and preview the response under a controlled input. Save the resulting custom neuron definition for use in Neuron Interface or Neuron Emulator. A saved parameter definition is not a recording or a proof that a particular biological cell is reproduced. Record the complete parameter set when comparing custom modes.

## Stimulus Generator (design waveforms for experiments)

Choose a waveform family and configure its amplitude, timing and other relevant parameters. Preview the protocol, verify its baseline and sign, then save it for use in the appropriate experimental workspace. Load the saved protocol using that workspace's custom stimulus controls and confirm that it is enabled. On a physical board, verify the electrical or optical path to the neuron before interpreting the response. A displayed stimulus preview is not evidence that the stimulus has been delivered. Use [Common workflows](common-workflows.md) to relate waveform choice to an experimental question.

## Tutorials and contextual help

The audited application includes separate neuronal and imaging tutorial catalogues. Choose a short activity appropriate to the current workspace and follow its step guide while using the application. Some steps check application state; others require manual observation or completion. A passed tutorial step does not automatically constitute scientific validation of an experiment. Hover over controls for contextual tooltips, and consult the website for deeper scientific context. Do not assume that an extracellular tutorial catalogue is present in this version.

## Settings, appearance and localisation

The Settings page provides built-in theme presets, configurable trace colours, plot appearance and a language selector. Inspect the preview, then use **Apply** to commit pending preferences. **Revert** and **Defaults** support returning to previous or default settings; inspect the resulting preview before applying. Available languages depend on installed translation catalogues. Unavailable entries may be disabled. Theme and language choices change presentation, not the numerical model, experimental inputs or recorded units. The documentation uses English labels as a reference.

## Troubleshooting: connection and “nothing is moving”

First establish whether the selected workspace's source is running and whether the plot is actually updating. A stable baseline can be a valid result. Verify the trace visibility, source, connection status, clamp mode and effective inputs. If the plot has stopped updating or the save fails, use [Troubleshooting](../quickstart/troubleshooting.md). Do not use a reset as a normal substitute for ending recordings and disconnecting cleanly.

## Validation record and sources

This page was originally implementation-reviewed against development commit `b8657ae6f069321f6cc683c34aa8d6272b151798`. The main-neuron preset interaction has subsequently been checked against [`navigation.py`](https://github.com/OpenSourceNeuro/Spikeling/blob/2f6d4c7/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/navigation.py), the [Neuron Interface controller](https://github.com/OpenSourceNeuro/Spikeling/blob/2f6d4c7/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/features/neuron_interface/page.py) and [Emulator controls](https://github.com/OpenSourceNeuro/Spikeling/blob/2f6d4c7/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/features/emulator/controls.py) at `2f6d4c7`. The earlier references below document the original review; they are not evidence that the old Apply button still exists. This targeted source review does not certify all operating systems, hardware combinations, GUI labels or numerical performance.

Source references (immutable development snapshot):

- [Application navigation](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/navigation.py)
- [Shared speed model](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/speed_model.py)
- [Recording controls](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/widgets/recording.py)
- [Settings implementation](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/features/settings/page.py)
- [Tutorial catalogue](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/features/tutorials/catalogue.py)
- [Extracellular workspace](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/features/extracellular/page.py)

## What to read next

Return to the [User guide](index.md) for the relevant workspace, [Concepts](concepts.md) for scientific interpretation, [Controls and I/O](controls-and-io.md) for physical routing and [Recording and export](recording-and-export.md) for data management.

For a control-specific lookup, see the [GUI controls reference](../reference/gui-controls-reference.md). For implementation details, use the [Desktop software overview](../gui/index.md), [Features](../gui/features.md), [Settings, themes and language](../gui/settings-themes-language.md), [Performance, acquisition and rendering](../gui/performance-tips.md) and [Packaging](../gui/packaging.md).
