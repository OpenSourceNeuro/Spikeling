"""Walkthroughs for analysing saved single-pixel imaging recordings."""
from .definitions import Tutorial, TutorialStep


MODULE = "Imaging Data Analysis"
PAGE = "page_Imaging_DataAnalysis"

TUTORIALS = (
    Tutorial(
        "IA-01", "Open and inspect an imaging recording", MODULE,
        "Review a saved live imaging run, its camera-frame traces and acquisition metadata.",
        4, False, PAGE,
        (
            TutorialStep(
                "IA-01-01", "Load the main CSV",
                "In Recording, select Load imaging recording and open the main CSV from a "
                "saved Imaging run. Keep the matching _frames.csv and _meta.json files next "
                "to it. The summary reports the source, indicator, sample count and frame count.",
                "ImagingAnalysis_recording_loadButton", completion="imaging_recording_loaded",
                panel="ImagingAnalysis_navRecording",
            ),
            TutorialStep(
                "IA-01-02", "Compare optical traces with the simulator reference",
                "Choose a neuron and inspect raw fluorescence and recorded ΔF/F₀. Enable "
                "Show simulator reference to reveal Vm, calcium and event markers where "
                "available. Fluorescence is sampled at camera-frame times, while the "
                "simulator references use model-sample times.",
                "ImagingAnalysis_recording_referenceCheck", panel="ImagingAnalysis_navRecording",
            ),
            TutorialStep(
                "IA-01-03", "Read the acquisition settings",
                "Open Metadata to check the recorded source, indicator and acquisition settings. "
                "Use Back to traces to return to the plots. Export plots saves the visible traces.",
                "ImagingAnalysis_recording_metadataButton", panel="ImagingAnalysis_navRecording",
            ),
        ),
    ),
    Tutorial(
        "IA-02", "Process fluorescence and estimate F₀", MODULE,
        "Use a loaded recording to compare a baseline estimated from fluorescence with the "
        "normalisation saved by the simulator.",
        5, False, PAGE,
        (
            TutorialStep(
                "IA-02-01", "Choose a baseline estimator",
                "Load an imaging recording in Recording, then open Processing. Select the neuron. In Settings, "
                "choose Global percentile for one baseline per uninterrupted segment, Rolling percentile "
                "for a changing baseline, or Fixed time window to use the median of a quiet interval. "
                "Use Apply processing to calculate empirical ΔF/F₀.",
                "ImagingAnalysis_processing_calculateButton", panel="ImagingAnalysis_navProcessing",
            ),
            TutorialStep(
                "IA-02-02", "Inspect the effect of processing",
                "Show empirical F₀ and Recorded ΔF/F₀. Try background subtraction, slow optical "
                "drift correction or a smoothing filter one at a time and apply processing again. "
                "Check how each setting affects baseline and peak shape. Export processed CSV "
                "saves the result.",
                "ImagingAnalysis_processing_calculateButton", panel="ImagingAnalysis_navProcessing",
            ),
        ),
    ),
    Tutorial(
        "IA-03", "Align and average stimulus repeats", MODULE,
        "Use an imaging recording with repeated stimulus events and compare responses on a common time axis.",
        4, False, PAGE,
        (
            TutorialStep(
                "IA-03-01", "Choose an alignment event",
                "Load the recording, then open Align & Average. Choose Trigger onsets if "
                "the recording has trigger markers, or Stimulus rising edges and set the "
                "threshold when the waveform itself marks each repeat.",
                "ImagingAnalysis_align_sourceCombo", panel="ImagingAnalysis_navAlign",
            ),
            TutorialStep(
                "IA-03-02", "Inspect repeats and their mean",
                "Choose the neuron and signal, then click Align & Average. Time zero is "
                "the selected alignment event. Enable Show repetitions to compare individual "
                "responses with the mean. If you need a processed signal, run Processing first. "
                "Use Export aligned CSV to save the result.",
                "ImagingAnalysis_align_calculateButton", panel="ImagingAnalysis_navAlign",
            ),
        ),
    ),
    Tutorial(
        "IA-04", "Detect fluorescence transients", MODULE,
        "Find optical events and review their timing and shape in a saved recording.",
        5, False, PAGE,
        (
            TutorialStep(
                "IA-04-01", "Run transient detection",
                "Load a recording with visible fluorescence responses. In Transients, choose "
                "the neuron and recorded or processed ΔF/F₀. Adjust the detection settings on Settings "
                "and click Detect transients. Use Show event markers and inspect detected peaks "
                "in the trace before relying on the event table.",
                "ImagingAnalysis_transients_calculateButton", panel="ImagingAnalysis_navTransients",
            ),
            TutorialStep(
                "IA-04-02", "Relate the events to the stimulus",
                "If the run has stimulus events, choose Recorded trigger or Stimulus rising "
                "edge as the response source in Settings. Set a response window and run detection again. "
                "Show stimulus onsets to check timing. Select an event row to inspect its "
                "waveform, then use Export event CSV to save the measurements.",
                "ImagingAnalysis_transients_calculateButton", panel="ImagingAnalysis_navTransients",
            ),
        ),
    ),
    Tutorial(
        "IA-05", "Infer activity from fluorescence", MODULE,
        "Estimate event timing from the optical trace, then check it against the simulator reference.",
        5, False, PAGE,
        (
            TutorialStep(
                "IA-05-01", "Choose a fluorescence response model",
                "Load a recording with fluorescence transients. In Inference, select a neuron "
                "and a ΔF/F₀ signal. In Settings, choose AR(1) for exponential decay or AR(2)-like for a "
                "response with distinct rise and decay. Set the timing parameters, then click "
                "Run inference and show the fit and inferred events.",
                "ImagingAnalysis_inference_calculateButton", panel="ImagingAnalysis_navInference",
            ),
            TutorialStep(
                "IA-05-02", "Check the inferred events",
                "Use Reveal reference & validate to compare inferred events with the recorded "
                "event reference. Inspect timing disagreements and missed or extra events. "
                "Inference uses frame-sampled fluorescence. For a board recording, the "
                "reference may come from Vm threshold crossings. "
                "Export CSV + metadata to keep the result and its settings.",
                "ImagingAnalysis_inference_validateButton", panel="ImagingAnalysis_navInference",
            ),
        ),
    ),
    Tutorial(
        "IA-06", "Compare two imaging runs", MODULE,
        "Use two independently saved runs, ideally with the same stimulus and one changed setting.",
        5, False, PAGE,
        (
            TutorialStep(
                "IA-06-01", "Load reference and comparison recordings",
                "Load the reference run in Recording. In Compare, use Load comparison to open "
                "the main CSV from the second run. Choose the neuron and a signal recipe "
                "appropriate to both recordings. Raw fluorescence is available for overlay.",
                "ImagingAnalysis_compare_loadButton", panel="ImagingAnalysis_navCompare",
            ),
            TutorialStep(
                "IA-06-02", "Align and compare the signals",
                "Choose a time origin or independent stimulus-cycle averages. For cycles, "
                "select the anchor event and inspect both averages. Press Compare and check "
                "the stimulus alignment. When enabled, Show difference uses the selected "
                "subtraction direction. Export data + provenance preserves the comparison settings.",
                "ImagingAnalysis_compare_calculateButton", panel="ImagingAnalysis_navCompare",
            ),
        ),
    ),
)
