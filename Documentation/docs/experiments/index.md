# Experiments

Use Spikeling to investigate how a computational neuron responds to controlled inputs. These experimental protocols complement the [Teaching Hub](../teaching-hub/index.md), which defines curriculum outcomes, module specifications and assessment requirements. The Experiments section specifies what to do, what to record, how to measure a response and what can be concluded from it.

!!! important "Model, instrument and biological interpretation"
    Spikeling runs a neuronal model; it does not record electrical activity from biological tissue. Hardware means a physical board running the model, not an in vitro preparation. The emulator supplies computational inputs without the physical electrical or optical interfaces. Demonstrating a model mechanism does not establish a quantitative biological prediction or independently validate a hardware interface.

## Start here

Complete [First experiment](../quickstart/first-experiment.md) if you have not used the board or emulator before. The [introductory pilot practical](../teaching-hub/lab-handouts/lab-01-getting-started.md) develops that exercise into a prediction, observation and evidence-based interpretation activity.

<div class="grid cards spk-home-cards" markdown>

-   **[Patch-clamp-style labs](patch-clamp-style-labs.md)**

    Investigate controlled injection, model voltage and clamp responses.

-   **[Excitability and threshold](excitability-and-threshold.md)**

    Define spiking operationally and investigate how input, duration, history and noise affect recruitment.

-   **[Adaptation and firing patterns](adaptation-and-firing-patterns.md)**

    Compare time-dependent firing and different intrinsic model presets.

-   **[Synapses and inputs](synapses-and-inputs.md)**

    Investigate presynaptic drive, excitation, inhibition and summation.

-   **[Network with two units](network-two-units.md)**

    Build and interpret minimal network motifs with compatible physical or simulated connections.

-   **[Stimulus recipes](stimulus-recipes.md)**

    Choose an appropriate input waveform and verify that it reaches the intended model pathway.

-   **[Calcium imaging practicals](../teaching-hub/lab-handouts/lab-04-imaging.md)**

    Follow electrical events through simulated calcium, optical acquisition and inference.

-   **[Extracellular practicals](extracellular-practicals.md)**

    Investigate virtual electrode geometry, processing, detection and reproducible offline analysis.

</div>

Find curriculum connections and pilot worksheets in the [Teaching Hub practical coverage map](../teaching-hub/teaching-resources.md#practical-coverage-map).

## Choose the experimental pathway

| Pathway | Requirements | What it can establish |
| --- | --- | --- |
| One physical board, USB only | Compatible firmware and GUI | Direct model-current injection, model responses and controls |
| One board with compatible stimulus loopback or LED accessory | Verified cable, ports and input/output compatibility | Model response to a physical electrical or optical input pathway |
| Two or more compatible boards | Verified output-to-input interconnections | Physical inter-board model coupling |
| Neuron Emulator | Compatible desktop application | Computational model behaviour and virtual inputs or connections |
| Saved-data analysis | Appropriate recordings and provenance | Quantitative analysis of the available observations, not a new acquisition |

Use the applicability statement on each protocol. Do not assume all V2, V2.5 and V3 firmware or emulator implementations share control ranges, clamp solvers, event semantics or recording features. For a first hardware pilot, use the compatible V3 (PCB v3.2) pathway described in the [Neuron Interface](../user-guide/neuron-interface.md). See [Emulator mode](../user-guide/emulator-mode.md) and [Controls and I/O](../user-guide/controls-and-io.md) before substituting a virtual or physical pathway. Never connect two outputs together or attach living preparations.

## Experimental protocol standard

Use the following structure for each practical, whether a short demonstration or a quantitative laboratory investigation.

| Element | Required information |
| --- | --- |
| Question and prediction | State a falsifiable prediction and the expected direction of change before acquisition. |
| Applicability and logistics | Board revision, firmware and GUI build, emulator alternative, accessories, prior knowledge, approximate session duration. |
| Independent variable | Exact control, command, units, ownership and tested levels; distinguish command from delivered input. |
| Dependent variable | Recorded signal or event, units, operational measurement definition and observation window. |
| Reference and controlled conditions | Preset/parameters, clamp mode, initial state, noise, other inputs, speed, recovery interval and fixed processing settings. |
| Procedure | Establish a reference, change one planned factor, observe the response, repeat where appropriate and restore a suitable reference. |
| Acquisition | File naming, recorded channels, onset markers, expected model-time coverage, source metadata and save verification. |
| Quality checks | Identify unsupported configurations, missing observations, interrupted trials and deviations before calculating statistics. |
| Analysis | Explicit threshold/event rule, time windows, units, contributing trial counts and handling of zero versus unavailable measurements. |
| Interpretation | Compare with the prediction; distinguish observed results from expectations and state model and measurement limitations. |
| Evidence and readiness | Record the source review, numerical tests and hardware/emulator pilot results separately. |

### Acquisition rules

1. Record the actual applied settings, including which GUI overrides are active. A disabled slider's displayed value is not proof of the physical command.
2. Distinguish model current (a.u.), stimulus percentage, command voltage (mV), model membrane potential (mV), and reported VC clamp current (nA where supported). Do not assign pA or nA to CC model-current units without independent calibration.
3. Keep the requested speed and clamp mode fixed within each trial series. Specify durations in recorded model time for quantitative analysis; wall-clock session length is a logistical quantity, not a physiological timebase.
4. Check the original observations, timestamp ordering, known gaps, settings changes and reference-event provenance. A nominal model clock does not prove complete upstream hardware telemetry. Exclude invalid measurement windows explicitly; a missing result is not a zero response.
5. Keep original files and companions together. Save derivatives separately, with the analysis settings, input identity, units and software versions needed to reproduce the result. See [Recording and export](../user-guide/recording-and-export.md) and [Recording schemas](../data-analysis/csv-format.md).

### Repeats and interpretation

For quantitative comparisons, decide the repeat count, stimulus ordering, recovery rule and measurement window before acquiring the formal series. A repeat is a new presentation under defined conditions, not another sample from the same trace. Repeated deterministic trials test repeatability, not biological variability; repeated stochastic trials estimate variability under the chosen model conditions. Report the number of eligible trials and exclusions with any mean or uncertainty statistic. Do not claim a population-level biological effect from repeats of one model configuration.

If a prediction fails, inspect the input pathway and acquisition first, then consider whether the model legitimately gives a different response. Retain the observation and document deviations rather than silently adjusting the protocol to obtain the expected answer.

## Recording and analysis

Choose the analysis appropriate to the acquired modality and question:

| Goal | Analysis reference |
| --- | --- |
| Count voltage crossings and measure timing | [Spike detection](../data-analysis/spike-detection.md) |
| Align repeated observations | [Alignment and averaging](../data-analysis/alignment-and-averaging.md) |
| Quantify step responses and curves | [Step measurements and response curves](../data-analysis/step-measurements.md) |
| Compare experimental conditions | [Comparative experimental analysis](../data-analysis/comparative-analysis.md) |
| Inspect simulated optical responses | [Calcium imaging analysis](../data-analysis/fluorescence-analysis.md) |
| Investigate multichannel synthetic electrode signals | [Extracellular analysis](../data-analysis/extracellular-analysis.md) |
| Work outside the GUI | [Python quickstart](../data-analysis/python-quickstart.md) and [practical examples](../data-analysis/example-notebooks.md) |

## Evidence and readiness

A source-reviewed protocol is a proposed activity. Numerical checks on synthetic examples verify specified calculations, not a board or complete acquisition workflow. An emulator pilot and a hardware pilot should be documented separately with the actual versions, settings, resulting files, observed measurements and deviations. Instructor-ready release additionally requires a checked student worksheet, assessment criteria and instructor guidance for the intended audience. See [Teaching Hub development status](../teaching-hub/development-status.md) and [Assessment and learner evidence](../teaching-hub/assessment-rubrics.md).

See the [experimental acceptance and release-gate register](../teaching-hub/experimental-acceptance.md) for check IDs, reported production regression evidence and outstanding pilot requirements.

The topic pages and four pilot worksheets are developed under this standard. Their proposed acceptance checks still require local reproduction. Do not treat their suggested observations or settings as a completed validation record. If a configuration behaves unexpectedly, consult [Troubleshooting](../quickstart/troubleshooting.md) and the [User guide](../user-guide/index.md) before changing several controls at once.
