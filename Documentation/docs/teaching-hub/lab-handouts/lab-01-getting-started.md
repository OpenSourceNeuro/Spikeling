# Getting started — first contact practical

!!! warning "Pilot worksheet — not an instructor-ready release"
    This is a proposed, source-reviewed practical implementing part of [FND-01 — First contact: make a neuron respond](../modules/foundations.md#fnd-01). No new hardware or emulator pilot has been performed for this worksheet. The numerical suggestions below are starting conditions to test locally, not validated universal settings. The GUI-based recording pathway is more structured than the board-only outreach variant of FND-01.

**Audience:** introductory university neuroscience or an adapted school workshop. **Duration:** approximately 30 minutes excluding installation. **Group:** 2–6 learners sharing a compatible board and computer, or a computer running the Neuron Emulator. No signal loopback or LED cable is required.

## Question and prediction

How does a signed direct current command affect model membrane potential and spike generation? Predict the direction of the voltage change under a negative command, a small positive command and a stronger positive command. Identify the independent variable, two dependent variables and at least three controlled conditions.

The model membrane potential is expressed in mV. The current-clamp (CC) injection command uses model-current units (a.u.), not a calibrated physical current in pA or nA. The LED/buzzer can indicate model activity but does not measure a biological action potential.

## Establish the reference condition

Read [First experiment](../../quickstart/first-experiment.md), [Neuron Interface](../../user-guide/neuron-interface.md) or [Emulator mode](../../user-guide/emulator-mode.md) for the applicable controls. The hardware pathway targets a compatible V3 board (PCB v3.2); pilot earlier revisions separately.

=== "Physical Spikeling"

    1. Disconnect external stimulus and synaptic cables. Connect the board over USB, select the serial port, connect and verify live samples.
    2. Choose CC and the Tonic Spiking preset. Centre the physical Patch knob. Enable the GUI Patch override and set Injected Current to zero. Verify the total-current trace rather than assuming it is zero.
    3. Minimise noise and photodiode gain, disable stimulus playback, and remove unrelated synaptic and pharmacological contributions. Check effective settings; physical controls may resume when overrides are disabled.
    4. Display Vm and Total current. Keep the requested board speed unchanged and let the reference settle.

=== "Neuron Emulator"

    1. Open Neuron Emulator, select CC and Tonic Spiking, disable auxiliary connections and unrelated stimuli, noise, optical and pharmacological contributions.
    2. Start the emulator, enable Patch and set Injected Current to zero. Display Vm and Total current.
    3. Keep the requested speed unchanged and let the reference settle.

Record the following before acquiring observations:

| Item | Entry |
| --- | --- |
| Source (board/emulator), hardware revision if applicable | |
| Firmware and GUI version/build | |
| Neuron preset or parameter file, CC | |
| Requested speed | |
| Patch ownership, zero-command Vm and total current | |
| Noise, optical, synaptic and other input settings | |
| Learner prediction | |

## Run the practical

Allow about 5 minutes for the prediction and setup, 15 minutes for exploration and acquisition, and 10 minutes for reviewing and interpreting the result. Rotate the operator, observer and recorder roles where useful.

1. Observe the reference (zero direct command). Confirm that samples are updating. If spontaneous spiking or an unexplained total-current offset prevents a quiet reference, inspect the other inputs and preset before proceeding.
2. In an unrecorded pilot, try a small negative command (for example −5 a.u.), return to zero and allow recovery. Try a small positive command (for example +5 a.u.), then return to zero. These example values are within the audited V3 GUI range but are not guaranteed to be subthreshold in every configuration.
3. Explore positive input in modest increments until model spikes are visible. Record the actual chosen levels; if +5 a.u. already evokes spikes, choose a smaller positive command for the subthreshold observation if such a condition exists. Do not keep increasing merely to obtain the prediction. Restore zero between conditions and note any recovery or history effects.
4. Record a formal sequence with a new filename: zero, negative, zero, small positive, zero, stronger positive, zero. Hold each command long enough to inspect a settled response or a reproducible firing pattern. Aim for at least 200 ms of recorded model time at each observation plateau, where practical; at x0.05 this is nominally 4 s of elapsed time per plateau, not a guaranteed acquisition duration. Extend as needed and verify the resulting CSV time axis. Mark the condition order and actual command levels in the observation sheet.
5. Stop recording, restore the zero command, and verify that the CSV has been saved. Preserve the `.metadata.json` companion if present. Reopen the recording in Neuron Data Analysis and locate the intended observations; if an exact manual onset cannot be reconstructed, do not report spike latency from it.
6. Repeat the stronger positive condition after restoring and recovering at the reference. Keep the mode, other inputs and speed fixed. Save the repeat separately or mark its interval in a reproducible manner. Note whether the response is repeatable under the chosen recovery rule.

## Student observation sheet

Record observed values rather than copying the predictions. Write `not measurable` with a reason when the observation is missing or unsuitable. A confirmed quiet interval with no voltage crossings is a valid zero-event observation.

| Condition | Actual command (a.u.) | Observation interval (model ms) | Vm change relative to reference | Spikes observed? | Notes |
| --- | ---: | --- | --- | --- | --- |
| Initial reference | 0 | | | | |
| Negative input | | | | | |
| Return to reference | 0 | | | | |
| Small positive input | | | | | |
| Return to reference | 0 | | | | |
| Stronger positive input | | | | | |
| Final reference | 0 | | | | |
| Stronger positive repeat | | | | | |

**Evidence:** recording filename(s), one annotated screenshot or trace excerpt with labelled axes, and one claim supported by the observed response. Note the source, actual commands, any missing data and deviations from the procedure.

### Optional quantitative extension

For introductory university groups, select comparable settled, continuous observation windows of a fixed duration (for example 200 ms of model time) before measuring. Identify the interval boundaries in the saved recording. Compare the mean Vm of quiet windows; do not describe an average of a spiking waveform as a resting potential. For spiking windows, choose and record a Vm threshold using [Spike detection](../../data-analysis/spike-detection.md). Count upward crossings using that rule and divide by the valid observation duration in seconds. Use the same threshold and window definition across comparable conditions. Do not bridge known gaps or missing Vm values, and exclude windows whose timing or condition assignment cannot be established. If the threshold detector misses visible model events, report the discrepancy rather than treating the count as native spike truth.

## Discuss and interpret

1. Which command was changed, and what was held constant? Was the measured total input necessarily identical to that command?
2. Did every positive input produce a spike? How does this relate to an operational threshold?
3. Was recovery immediate? Did the stronger-input repeat resemble the first response?
4. Which observations belong to the mathematical model, which belong to the physical instrument, and what would require independent measurements from a biological neuron?

## Instructor guidance and pilot acceptance

The expected qualitative pattern in a suitable tonic-spiking regime is a quiet reference, hyperpolarisation with negative drive, depolarisation with small positive drive and one or more spikes with sufficient positive drive. The exact commands, kinetics and persistence of spiking depend on the preset, initial state and history. A quiet reference is not proof of complete acquisition; compare the trace and metadata. No exact threshold value or answer-key dataset has been validated for this activity.

Use the following proposed acceptance checklist on each intended pathway before classroom release:

- [ ] The actual hardware/firmware/GUI or emulator versions and effective control settings are recorded.
- [ ] The baseline and signed input changes are observable; unexpected behaviour is documented.
- [ ] At least one suitable stronger positive condition and its repeat have been acquired, or a justified deviation is recorded.
- [ ] The input is restored to the reference and the recording is saved and reopened with its companions.
- [ ] The observation sheet distinguishes observed absence of spikes from missing or unsuitable evidence.
- [ ] The learner's claim refers to the evidence and acknowledges that the displayed Vm and spike are model variables, not a biological recording.

Record pass/fail/not tested with the file identity and any deviation for each pathway. Do not mark the hardware pathway passed on the basis of an emulator result. For release, refine the timing and settings using pilot results, check the worksheet and instructor guidance with the intended audience, and apply the [module-development template](../development-status.md#template-for-later-full-module-development) and [assessment guidance](../assessment-rubrics.md).

## Continue

Proceed to [Experiments](../../experiments/index.md), [Excitability and threshold](../../experiments/excitability-and-threshold.md) and [F–I curves — pilot worksheet](lab-02-f-i-curves.md). The optional quantitative extension uses the scientific methods from [Data analysis](../../data-analysis/index.md).
