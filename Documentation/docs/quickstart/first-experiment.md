# First experiment

Investigate how a model neuron's membrane potential responds to a change in injected current. You will observe hyperpolarisation, depolarisation and spike generation, then save and reopen a short recording. Allow about 15 minutes, excluding installation and hardware setup.

## Applicability and prerequisites

The two pathways below use the current development desktop application. The hardware pathway targets a compatible Spikeling V3 (PCB v3.2); the same qualitative exercise can be attempted on V2 (PCB v2.5) with compatible firmware and GUI, but control and recording features may differ. The emulator needs no board. See [What you need](what-you-need.md), [Hardware setup](hardware-setup.md) and [Install the GUI](install-gui.md).

!!! note "What is being measured?"
    Spikeling implements a computational neuron. The displayed membrane potential is a model variable, not a recording from a living cell. Injected current is a model input; do not assign biological current units unless the implementation and scaling justify them.

## Question and prediction

How does changing the sign and magnitude of a constant input affect the membrane potential $V_m$ and spike generation in current clamp (CC)? Before starting, predict the response to a negative input, a small positive input and a larger positive input.

| Experimental role | Quantity |
| --- | --- |
| Independent variable | Signed injected current (Patch control) |
| Dependent variables | Model membrane potential (mV) and visible spike events |
| Controlled conditions | Neuron mode, clamp mode, speed, noise, other inputs and model parameters |
| Reference condition | Approximately zero injected current, with other inputs minimised |

Keep the same neuron mode and speed throughout each recording. Use a tonic-spiking preset and allow the model to settle. The numerical threshold depends on the preset, initial state and input history; there is no universal injected-current threshold.

## Step 1 — Establish a baseline

=== "Physical Spikeling"

    1. Disconnect external signal cables and LED stimulus cables for this exercise. Centre the physical Patch knob and minimise noise and photodiode gain using the relevant controls. Avoid unintended illumination changes. Disable custom stimuli and additional GUI-driven inputs.
    2. Connect the board by USB, open **Neuron Interface**, select the correct serial port and press **Connect Spikeling** (the connection button). Wait for valid live samples; a serial port alone is not evidence that data are streaming.
    3. In **Neuron**, select current clamp (**CC**), not voltage clamp. Switch the **Patch** GUI override off so the physical knob controls the injected current. Select **Tonic Spiking** under Neuron Type and apply it if the selected release requires an Apply action.
    4. Display **Vm** and **Total current** (the CC current trace). Keep the starting speed unchanged. Check that Vm is updating and note the baseline voltage and current.

    ![Annotated Spikeling v3.2 with the physical Patch control and input/output positions](../assets/images/spikeling-v3.2.png)

    *Spikeling v3.2. The Patch potentiometer is associated with the pipette drawing. The photograph identifies controls, not electrical pin assignments.*

=== "Neuron Emulator"

    1. Open **Neuron Emulator**, select CC in **Neuron**, and select **Tonic Spiking** (apply it if your release requires an Apply action).
    2. Disable auxiliary-neuron connections, stimulus playback and other nonessential inputs. Minimise noise and optical drive. Switch **Patch** off to reset the injected-current command to zero.
    3. Press **Start Spikeling Emulator**. Display Vm and the CC total-current trace, and wait for the model to settle.
    4. Note the starting speed and baseline voltage/current. Enable Patch only when ready to alter the injected-current value.

!!! tip "A quiet trace can be correct"
    A flat baseline is not a failed connection if samples continue to update. A centred Patch knob represents nominal zero direct injection, not necessarily zero total model input. Check other inputs and the selected mode before interpreting a baseline offset.

## Step 2 — Change injected current

First perform an unrecorded practice run. Use small changes, observe the response and return to baseline between conditions.

=== "Physical Spikeling"

    - With CC selected and Patch override off, turn the physical Patch knob gently anticlockwise to apply negative current.
    - Return to the centre detent and let the response settle.
    - Turn slightly clockwise for a small positive input, then increase it gradually until a spike or sustained spiking appears.
    - Return the knob to centre. If using the GUI instead, enable the Patch override before adjusting **Injected Current**; switch it off again only after centring the physical knob.

=== "Neuron Emulator"

    - Enable **Patch** in Neuron and adjust **Injected Current** to a small negative value.
    - Return the command to zero and allow the model to settle.
    - Try a small positive value; increase the value gradually until a spike or sustained spiking appears.
    - Return the command to zero and switch Patch off.

| Condition | Qualitative expected response |
| --- | --- |
| Reference | Quiet or stable baseline for the selected preset |
| Negative drive | Vm shifts towards more negative values |
| Small positive drive | Vm shifts towards more positive values, possibly without spiking |
| Sufficient positive drive | One or more model spikes |
| Return to reference | Recovery towards the baseline, potentially with a transient |

These are predictions for the chosen tonic-spiking regime, not universal responses for every neuron mode. If repeated spikes are observed during a sustained fixed input, compare early and late interspike intervals qualitatively. Adaptation can depend on the preset, stimulus and observation window; its absence is not a failed first experiment.

## Step 3 — Record the experiment

Under **Data Recording**, enter a new filename (for example `first_cc_board_01` or `first_cc_emulator_01`). The current shared recording controls save in `Data/Recordings/` beside the application executable (or `Main.py` for a source run). **Open folder** opens that location in the file manager; it does not select a different destination. The CSV extension is added automatically. Older versions may offer a folder selector instead.

1. Check the model is running or the board connected, CC is selected and the reference condition is established.
2. Press **Record**. Keep the same clamp mode and speed throughout the recording.
3. Record a few seconds of reference, negative drive, reference, small positive drive, stronger positive drive producing spikes, then reference again. Allow each condition to settle and note the order and approximate wall-clock duration. Aim for roughly 20–40 seconds of elapsed wall-clock time, extending if needed at a slow speed.
4. Press the recording button again to stop. Wait for the saved status before disconnecting or stopping the simulation. Use Open folder to locate the output.
5. Keep the CSV and its `.metadata.json` companion together if the selected application writes one. Do not overwrite an existing file unintentionally; choose a new filename for each repeat.

!!! important "Model time is not elapsed wall-clock time"
    The speed factor controls how quickly model time advances relative to elapsed wall time. In the audited source the integration interval is 0.1 ms and the initial speed factor is x0.05 (nominally 50 ms of model time per elapsed second). Hardware telemetry can be incomplete and actual execution cadence can differ from the requested speed. The elapsed recording timer, model time in the CSV and measured acquisition interval are not interchangeable. Do not calculate physiological rates or timing precision from the stopwatch alone. Validate the recording timebase before quantitative temporal analysis.

## Step 4 — Reopen and interpret

Open **Neuron Data Analysis** and use its Recording tab to load the newly saved CSV. Inspect the available Vm and current traces; the [recording and export guide](../user-guide/recording-and-export.md) and [Data analysis](../data-analysis/index.md) provide further context. Preserve the original recording and metadata; save derived data separately.

Check the following before proceeding:

- [ ] The hardware connection or emulator ran and valid live traces were visible.
- [ ] Negative and small positive drive produced interpretable changes relative to the reference condition.
- [ ] Sufficient positive drive produced visible spikes in the selected tonic-spiking regime.
- [ ] The current command was returned to the reference condition.
- [ ] A nonempty CSV was saved and reopened; the expected sequence of conditions is visible.
- [ ] The recording's source, preset, clamp mode, speed and relevant settings are noted.

Check the time axis is ordered and the file contains the expected segments. A nominal model-time column is not proof of uninterrupted wall-clock acquisition; review metadata and acquisition quality before calculating frequency, latency or adaptation quantitatively.

### Questions to discuss

1. Which variable did you manipulate, and which did you observe?
2. Did every positive input produce a spike? What does that suggest about excitability?
3. Did the response recover immediately after you restored the reference input? What might account for a transient?
4. Which aspects of this experiment model current clamp in a biological neuron, and which do not?

## Optional extensions

After the USB-only exercise, try a separate recording of periodic stimulation or optical stimulation using [Hardware setup](hardware-setup.md) and [Controls and I/O](../user-guide/controls-and-io.md). For electrical coupling, use a verified compatible TRS connection from Stimulus Output to Current-In; start with neutral stimulus and confirm CC, port direction and electrical compatibility first. For optical stimulation, use the compatible LED cable on Stimulus Output and direct light to the photodiode. Do not connect outputs together or attach living preparations. Emulator stimulus controls instead supply model inputs without a physical cable.

## Finish and continue

Stop the recording first, return input controls to their reference settings, then disconnect via the connection button or stop the emulator. Preserve your files. If the response was unexpected, use [Troubleshooting](troubleshooting.md) rather than reflashing immediately.

Continue with the [User guide](../user-guide/index.md), [Experiments](../experiments/index.md) or [Teaching Hub](../teaching-hub/index.md).

## Validation record and sources

This is a proposed introductory protocol, reviewed against the development implementation at commit `b8657ae6f069321f6cc683c34aa8d6272b151798`: [interface tutorials](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/features/tutorials/interface.py), [emulator tutorials](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/features/tutorials/emulator.py), [recording widget](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/widgets/recording.py) and [speed model](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/speed_model.py). The recording widget supersedes older tutorial wording about browsing for a destination. Earlier or locally modified releases may differ.

Scientific background: [Baden et al. (2018)](https://doi.org/10.1371/journal.pbio.2006760) and [Izhikevich (2003)](https://doi.org/10.1109/TNN.2003.820440). The qualitative expectations are not a newly collected acceptance dataset. Pilot both pathways with the intended versions before classroom use; record observed outcomes and deviations. Quantitative timing and adaptation validation belong to later protocols.
