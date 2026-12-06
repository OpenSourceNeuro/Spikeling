"""Neuron Data Analysis tutorial content."""
from PySide6.QtCore import QT_TRANSLATE_NOOP

from .definitions import Tutorial, TutorialStep


TUTORIALS = (
    Tutorial(
        id="DA-01",
        title=QT_TRANSLATE_NOOP("NeuronLesson", "Open and inspect a recording"),
        module="Neuron Data Analysis",
        description=(
            QT_TRANSLATE_NOOP("NeuronLesson", "Use a board or Emulator CSV. From the source checkout, you can also use "
            "Data/Tutorials/tutorial_CC_spikes.csv.")
        ),
        duration_minutes=4,
        requires_hardware=False,
        page="page_Spikeling_DataAnalysis",
        steps=(
            TutorialStep(
                "DA-01-01", QT_TRANSLATE_NOOP("NeuronLesson", "Load a CSV"),
                QT_TRANSLATE_NOOP("NeuronLesson", "In Recording, press Load recording and choose the CSV. The file summary identifies "
                "the recording and its clamp mode."),
                target="Spikeling_DataAnalysis_LoadData_pushButton",
                panel="DataAnalysis_navRecording",
                completion="recording_loaded",
            ),
            TutorialStep(
                "DA-01-02", QT_TRANSLATE_NOOP("NeuronLesson", "Choose traces and channels"),
                QT_TRANSLATE_NOOP("NeuronLesson", "Show Vm, Stimulus / command and Total current separately. Use the neuron selector "
                "to view any recorded auxiliary channels and the input selector to swap stimulus "
                "for the recorded clamp command when available."),
                target="DataAnalysis_voltageCheck",
                panel="DataAnalysis_navRecording",
            ),
            TutorialStep(
                "DA-01-08", QT_TRANSLATE_NOOP("NeuronLesson", "Inspect acquisition details and export the view"),
                QT_TRANSLATE_NOOP("NeuronLesson", "If Recording metadata is enabled, open it to see how the data were acquired, then "
                "use Back to recording. Export displayed plots saves an image of the traces you "
                "have chosen to show."),
                target="DataAnalysis_metadataButton",
                panel="DataAnalysis_navRecording",
            ),
        ),
    ),
    Tutorial(
        id="DA-02",
        title=QT_TRANSLATE_NOOP("NeuronLesson", "Detect and export spikes"),
        module="Neuron Data Analysis",
        description=(
            QT_TRANSLATE_NOOP("NeuronLesson", "Load a recording that contains full spikes in Vm. The supplied example in "
            "Data/Tutorials is suitable.")
        ),
        duration_minutes=4,
        requires_hardware=False,
        page="page_Spikeling_DataAnalysis",
        steps=(
            TutorialStep(
                "DA-02-01", QT_TRANSLATE_NOOP("NeuronLesson", "Choose a spike threshold"),
                QT_TRANSLATE_NOOP("NeuronLesson", "Enter a threshold in mV between the subthreshold fluctuations and the spike peaks. "
                "The detector finds upward voltage crossings. Set a condition label if you want it "
                "included with the exported results."),
                target="Spikeling_DataAnalysis_Spike_lineEdit",
                panel="DataAnalysis_navRecording",
            ),
            TutorialStep(
                "DA-02-02", QT_TRANSLATE_NOOP("NeuronLesson", "Check the detected events"),
                QT_TRANSLATE_NOOP("NeuronLesson", "Press Detect spikes. Compare the marks against the Vm peaks and enable Spike rate "
                "to see the estimated firing rate. Try another threshold and run detection again to "
                "see how the setting changes the result."),
                target="Spikeling_DataAnalysis_Spike_Display_pushButton",
                panel="DataAnalysis_navRecording",
            ),
            TutorialStep(
                "DA-02-03", QT_TRANSLATE_NOOP("NeuronLesson", "Export spike times and rate"),
                QT_TRANSLATE_NOOP("NeuronLesson", "Use Export spike CSVs and select a folder. One CSV contains events and another "
                "contains the time series of spike-rate estimates."),
                target="Spikeling_DataAnalysis_Spike_Export_pushButton",
                panel="DataAnalysis_navRecording",
            ),
        ),
    ),
    Tutorial(
        id="DA-03",
        title=QT_TRANSLATE_NOOP("NeuronLesson", "Calculate a spike-triggered average"),
        module="Neuron Data Analysis",
        description=(
            QT_TRANSLATE_NOOP("NeuronLesson", "Load a spiking recording with a varying input, such as a noise-driven recording with "
            "many spikes.")
        ),
        duration_minutes=5,
        requires_hardware=False,
        page="page_Spikeling_DataAnalysis",
        steps=(
            TutorialStep(
                "DA-03-01", QT_TRANSLATE_NOOP("NeuronLesson", "Open the spike-triggered view"),
                QT_TRANSLATE_NOOP("NeuronLesson", "From Recording, open Spike-triggered average. Select the neuron supplying events and "
                    "choose the recorded input signal to average, such as the stimulus or an available "
                    "clamp command."),
                target="DataAnalysis_staButton",
                panel="DataAnalysis_navRecording",
            ),
            TutorialStep(
                "DA-03-02", QT_TRANSLATE_NOOP("NeuronLesson", "Set the time window and calculate"),
                QT_TRANSLATE_NOOP("NeuronLesson", "Set a look-back window and adjust the voltage threshold if the view uses detected "
                "crossings. Press Calculate. The average shows the chosen signal leading up to time "
                "zero at each accepted spike. The shuffled reference, when available, gives a "
                "comparison with shifted event times."),
                target="DataAnalysis_STA_runButton",
            ),
            TutorialStep(
                "DA-03-03", QT_TRANSLATE_NOOP("NeuronLesson", "Export the average"),
                QT_TRANSLATE_NOOP("NeuronLesson", "Read the number of accepted events, then use Export CSV to save the curve and its "
                "settings. Use Back to recording to return to the raw traces."),
                target="DataAnalysis_STA_exportButton",
            ),
        ),
    ),
    Tutorial(
        id="DA-04",
        title=QT_TRANSLATE_NOOP("NeuronLesson", "Align and average stimulus cycles"),
        module="Neuron Data Analysis",
        description=(
            QT_TRANSLATE_NOOP("NeuronLesson", "Load a recording with repeated stimulus cycles and trigger markers. Use repeats of the "
            "same waveform for a meaningful average.")
        ),
        duration_minutes=4,
        requires_hardware=False,
        page="page_Spikeling_DataAnalysis",
        steps=(
            TutorialStep(
                "DA-04-01", QT_TRANSLATE_NOOP("NeuronLesson", "Choose cycle alignment"),
                QT_TRANSLATE_NOOP("NeuronLesson", "Open Align and Average and choose Stimulus cycle. A trigger marks time zero for "
                "each repetition. For a spike raster or rate plot, detect spikes in Recording "
                "first."),
                target="DataAnalysis_sweepModeCombo",
                panel="DataAnalysis_navSweeps",
            ),
            TutorialStep(
                "DA-04-02", QT_TRANSLATE_NOOP("NeuronLesson", "Average and inspect repetitions"),
                QT_TRANSLATE_NOOP("NeuronLesson", "Press Average stimulus cycles. Select the recorded neuron and use the trace "
                "checkboxes to show the stimulus, Vm, current or available synaptic and spike-rate "
                "data. The individual traces show variability and the mean shows their average."),
                target="DataAnalysis_Cycles_calculateButton",
                panel="DataAnalysis_navSweeps",
            ),
            TutorialStep(
                "DA-04-03", QT_TRANSLATE_NOOP("NeuronLesson", "Export the output"),
                QT_TRANSLATE_NOOP("NeuronLesson", "Use Export cycle plots for images or Export cycle CSVs for the aligned data."),
                target="DataAnalysis_Cycles_exportButton",
                panel="DataAnalysis_navSweeps",
            ),
        ),
    ),
    Tutorial(
        id="DA-05",
        title=QT_TRANSLATE_NOOP("NeuronLesson", "Find and inspect step onsets"),
        module="Neuron Data Analysis",
        description=(
            QT_TRANSLATE_NOOP("NeuronLesson", "Load a step recording that contains a changing stimulus or clamp command. The supplied "
            "CC example has three steps.")
        ),
        duration_minutes=5,
        requires_hardware=False,
        page="page_Spikeling_DataAnalysis",
        steps=(
            TutorialStep(
                "DA-05-01", QT_TRANSLATE_NOOP("NeuronLesson", "Choose an input and align by steps"),
                QT_TRANSLATE_NOOP("NeuronLesson", "Open Align and Average, choose Step onset and select an input channel that shows "
                "the steps. Use the recorded command when it is available and reflects the "
                "protocol."),
                target="DataAnalysis_sweepModeCombo",
                panel="DataAnalysis_navSweeps",
            ),
            TutorialStep(
                "DA-05-02", QT_TRANSLATE_NOOP("NeuronLesson", "Preview automatic step detection"),
                QT_TRANSLATE_NOOP("NeuronLesson", "Choose Detect step onsets and press Preview steps. Check the detected positions "
                "against actual command changes. Adjust detection settings if noise or small steps "
                "cause false or missed detections. Select a table row to inspect the aligned "
                "response. Use the Use checkbox to exclude a sweep from the group results."),
                target="DataAnalysis_Sweeps_previewButton",
                panel="DataAnalysis_navSweeps",
            ),
            TutorialStep(
                "DA-05-03", QT_TRANSLATE_NOOP("NeuronLesson", "Try known step timings"),
                QT_TRANSLATE_NOOP("NeuronLesson", "Choose Enter step timing if you know the protocol timings. Fill in the timing "
                "controls from the protocol and preview again. Export sweeps CSV after confirming "
                "that the displayed sweeps match the expected steps."),
                target="DataAnalysis_Sweeps_methodCombo",
                panel="DataAnalysis_navSweeps",
            ),
        ),
    ),
    Tutorial(
        id="DA-06",
        title=QT_TRANSLATE_NOOP("NeuronLesson", "Average repeated step traces"),
        module="Neuron Data Analysis",
        description=(
            QT_TRANSLATE_NOOP("NeuronLesson", "Load a recording with repeated steps at matching command levels.")
        ),
        duration_minutes=4,
        requires_hardware=False,
        page="page_Spikeling_DataAnalysis",
        steps=(
            TutorialStep(
                "DA-06-01", QT_TRANSLATE_NOOP("NeuronLesson", "Prepare aligned steps"),
                QT_TRANSLATE_NOOP("NeuronLesson", "In Align and Average, select Step onset and preview the detected steps for the "
                "chosen input. Select the recording channel you want to measure."),
                target="DataAnalysis_Sweeps_previewButton",
                panel="DataAnalysis_navSweeps",
            ),
            TutorialStep(
                "DA-06-02", QT_TRANSLATE_NOOP("NeuronLesson", "Compare average responses"),
                QT_TRANSLATE_NOOP("NeuronLesson", "Press Average step traces and compare the mean responses by input level. Return to "
                    "the sweep table to inspect individual responses. Export the average plots from the "
                    "results view."),
                target="DataAnalysis_Sweeps_averageButton",
                panel="DataAnalysis_navSweeps",
            ),
        ),
    ),
    Tutorial(
        id="DA-07",
        title=QT_TRANSLATE_NOOP("NeuronLesson", "Read step summary and I–V results"),
        module="Neuron Data Analysis",
        description=(
            QT_TRANSLATE_NOOP("NeuronLesson", "Use a multi-amplitude step recording. A VC recording with recorded voltage commands is "
            "appropriate for a current–voltage relationship.")
        ),
        duration_minutes=5,
        requires_hardware=False,
        page="page_Spikeling_DataAnalysis",
        steps=(
            TutorialStep(
                "DA-07-01", QT_TRANSLATE_NOOP("NeuronLesson", "Build the step summary"),
                QT_TRANSLATE_NOOP("NeuronLesson", "In Align and Average, choose Step onset and preview the sweeps. Press Step "
                "summary. Choose the relevant input and protocol where offered so the plot groups "
                "responses by the correct command."),
                target="DataAnalysis_Sweeps_stepSummaryButton",
                panel="DataAnalysis_navSweeps",
            ),
            TutorialStep(
                "DA-07-02", QT_TRANSLATE_NOOP("NeuronLesson", "Choose the response measure"),
                QT_TRANSLATE_NOOP("NeuronLesson", "Compare metrics appropriate to the recording, such as spike output in CC or late "
                "current in VC. For VC, plot the chosen current measurement against holding or step "
                "voltage and inspect the resulting I–V relation."),
                target="DataAnalysis_Summary_metricCombo",
            ),
            TutorialStep(
                "DA-07-03", QT_TRANSLATE_NOOP("NeuronLesson", "Inspect and export sweeps"),
                QT_TRANSLATE_NOOP("NeuronLesson", "Select a sweep and use Inspect selected sweep to see the trace that contributed to "
                "a result. Try Silent sweeps only when you want to restrict the display to sweeps "
                "without detected spikes. Export summary CSV saves the reported values."),
                target="DataAnalysis_Summary_inspectButton",
            ),
        ),
    ),
    Tutorial(
        id="DA-08",
        title=QT_TRANSLATE_NOOP("NeuronLesson", "Inspect spike timing across steps"),
        module="Neuron Data Analysis",
        description=(
            QT_TRANSLATE_NOOP("NeuronLesson", "Use a step recording containing spikes and follow their timing relative to each step.")
        ),
        duration_minutes=4,
        requires_hardware=False,
        page="page_Spikeling_DataAnalysis",
        steps=(
            TutorialStep(
                "DA-08-01", QT_TRANSLATE_NOOP("NeuronLesson", "Detect spikes in aligned sweeps"),
                QT_TRANSLATE_NOOP("NeuronLesson", "In Align and Average, select Step onset and preview the steps. Choose the neuron. "
                "Set the threshold in Recording so it separates spikes from the baseline, then "
                "press Detect spikes in the step view."),
                target="DataAnalysis_Sweeps_spikesButton",
                panel="DataAnalysis_navSweeps",
            ),
            TutorialStep(
                "DA-08-02", QT_TRANSLATE_NOOP("NeuronLesson", "Open the timing view"),
                QT_TRANSLATE_NOOP("NeuronLesson", "Select a sweep row to choose its matching group, then press Spike timing to open "
                "the timing view. Use the raster to see each spike relative to step onset. Switch "
                "between Rate and Spike counts to inspect the same timing distribution in different "
                "units. Export timing CSV if you need the values."),
                target="DataAnalysis_Sweeps_timingButton",
                panel="DataAnalysis_navSweeps",
            ),
        ),
    ),
    Tutorial(
        id="DA-09",
        title=QT_TRANSLATE_NOOP("NeuronLesson", "Compare current-clamp conditions"),
        module="Neuron Data Analysis",
        description=(
            QT_TRANSLATE_NOOP("NeuronLesson", "Use two CC recordings with the same step protocol, for example before and after "
            "applying a virtual drug. For practice, the supplied CC example has matching steps in "
            "non-overlapping ranges.")
        ),
        duration_minutes=5,
        requires_hardware=False,
        page="page_Spikeling_DataAnalysis",
        steps=(
            TutorialStep(
                "DA-09-01", QT_TRANSLATE_NOOP("NeuronLesson", "Load and label both conditions"),
                QT_TRANSLATE_NOOP("NeuronLesson", "Open Compare Conditions and select CC pharmacology. Use both Open CSV controls to "
                "load the reference and comparison. Give the conditions different names and select "
                "the input that marks the steps. To practise with the supplied example, open it in "
                "both slots and enter 0 to 600 ms for Reference and 1100 to 1700 ms for Comparison."),
                target="DataAnalysis_Compare_refLoad",
                panel="DataAnalysis_navCompare",
            ),
            TutorialStep(
                "DA-09-02", QT_TRANSLATE_NOOP("NeuronLesson", "Review matched steps and firing metrics"),
                QT_TRANSLATE_NOOP("NeuronLesson", "Set a suitable spike threshold, then run Compare. For the example ranges, use "
                "recorded Stimulus and leave Match step history off. Select a matched group and "
                "compare the Vm responses and spike metrics. Use Advanced settings to change the "
                "matching tolerances."),
                target="DataAnalysis_Compare_runButton",
                panel="DataAnalysis_navCompare",
            ),
            TutorialStep(
                "DA-09-03", QT_TRANSLATE_NOOP("NeuronLesson", "Inspect and export the comparison"),
                QT_TRANSLATE_NOOP("NeuronLesson", "Use Expand to inspect the plots at a larger size, then return to Compare "
                "Conditions. Spike timing opens the matched timing view and Export CSV saves the "
                "comparison results."),
                target="DataAnalysis_Compare_expandButton",
                panel="DataAnalysis_navCompare",
            ),
        ),
    ),
    Tutorial(
        id="DA-10",
        title=QT_TRANSLATE_NOOP("NeuronLesson", "Compare voltage-clamp currents"),
        module="Neuron Data Analysis",
        description=(
            QT_TRANSLATE_NOOP("NeuronLesson", "Use two VC recordings with matching voltage steps and a recorded command, such as "
            "before and after applying a blocker.")
        ),
        duration_minutes=6,
        requires_hardware=False,
        page="page_Spikeling_DataAnalysis",
        steps=(
            TutorialStep(
                "DA-10-01", QT_TRANSLATE_NOOP("NeuronLesson", "Set up a voltage-clamp comparison"),
                QT_TRANSLATE_NOOP("NeuronLesson", "Choose VC pharmacology, load the reference and comparison CSVs and give them "
                "distinct condition names. Select the recorded voltage command as the step-matching "
                "source. Set the late-current window so the measurement samples the intended part "
                "of each step."),
                target="DataAnalysis_Compare_presetCombo",
                panel="DataAnalysis_navCompare",
            ),
            TutorialStep(
                "DA-10-02", QT_TRANSLATE_NOOP("NeuronLesson", "Inspect current and subtraction"),
                QT_TRANSLATE_NOOP("NeuronLesson", "Run Compare, choose a matched step and enable Show current subtraction. Select a "
                    "subtraction direction and check the sign. Overlay matched voltages displays a "
                    "difference trace for each matched command voltage."),
                target="DataAnalysis_Compare_differenceCheck",
                panel="DataAnalysis_navCompare",
            ),
            TutorialStep(
                "DA-10-03", QT_TRANSLATE_NOOP("NeuronLesson", "View the difference-current I–V"),
                QT_TRANSLATE_NOOP("NeuronLesson", "Enable Show difference-current I–V and set a window within the step. Read the "
                "subtracted current as a function of the matched command voltage. Try another time "
                "window to see how the result depends on when current is measured. Use Export CSV "
                "to save the results."),
                target="DataAnalysis_Compare_differenceIvCheck",
                panel="DataAnalysis_navCompare",
            ),
        ),
    ),
    Tutorial(
        id="DA-11",
        title=QT_TRANSLATE_NOOP("NeuronLesson", "Compare paired-pulse responses"),
        module="Neuron Data Analysis",
        description=(
            QT_TRANSLATE_NOOP("NeuronLesson", "Use two recordings with clearly separated pairs of synaptic events and an identifiable "
            "event source.")
        ),
        duration_minutes=5,
        requires_hardware=False,
        page="page_Spikeling_DataAnalysis",
        steps=(
            TutorialStep(
                "DA-11-01", QT_TRANSLATE_NOOP("NeuronLesson", "Set the event source and pairing interval"),
                QT_TRANSLATE_NOOP("NeuronLesson", "Select STP paired pulse, load both recordings, give them distinct condition names "
                "and choose the signal to measure. Use the event source that marks the presynaptic "
                "pulses. Max pair interval is the largest first-to-second pulse gap you want to "
                "treat as a pair."),
                target="DataAnalysis_Compare_sourceCombo",
                panel="DataAnalysis_navCompare",
            ),
            TutorialStep(
                "DA-11-02", QT_TRANSLATE_NOOP("NeuronLesson", "Inspect the pair metrics"),
                QT_TRANSLATE_NOOP("NeuronLesson", "In Advanced settings, set a response window suitable for measuring each pulse and "
                "keep it short enough to distinguish adjacent responses. Run Compare and inspect "
                "the first and second amplitudes. The paired-pulse ratio is the second response "
                "divided by the first. Check the matched traces before exporting."),
                target="DataAnalysis_Compare_runButton",
                panel="DataAnalysis_navCompare",
            ),
        ),
    ),
    Tutorial(
        id="DA-12",
        title=QT_TRANSLATE_NOOP("NeuronLesson", "Compare pulse trains and recovery"),
        module="Neuron Data Analysis",
        description=(
            QT_TRANSLATE_NOOP("NeuronLesson", "Use two recordings with repeated synaptic trains. Use a protocol with a later probe "
            "pulse if you want to inspect recovery.")
        ),
        duration_minutes=5,
        requires_hardware=False,
        page="page_Spikeling_DataAnalysis",
        steps=(
            TutorialStep(
                "DA-12-01", QT_TRANSLATE_NOOP("NeuronLesson", "Define the train events"),
                QT_TRANSLATE_NOOP("NeuronLesson", "Choose STP train, load both recordings, give them distinct condition names and "
                "select the event source and measured signal. Set Max within-train gap to keep the "
                "train pulses together and split separate trains."),
                target="DataAnalysis_Compare_presetCombo",
                panel="DataAnalysis_navCompare",
            ),
            TutorialStep(
                "DA-12-02", QT_TRANSLATE_NOOP("NeuronLesson", "Set the measurement windows"),
                QT_TRANSLATE_NOOP("NeuronLesson", "Use Advanced settings to set the response window and, where relevant, the response "
                "threshold and probe interval. A probe is a later pulse outside the within-train "
                "gap and within the configured probe interval."),
                target="DataAnalysis_Compare_advancedButton",
                panel="DataAnalysis_navCompare",
            ),
            TutorialStep(
                "DA-12-03", QT_TRANSLATE_NOOP("NeuronLesson", "Review responses across the train"),
                QT_TRANSLATE_NOOP("NeuronLesson", "Run Compare. Follow the response metrics by pulse position, inspect the traces and "
                "use the probe result if your protocol included one. Export CSV to save the "
                "comparison."),
                target="DataAnalysis_Compare_runButton",
                panel="DataAnalysis_navCompare",
            ),
        ),
    ),
)
