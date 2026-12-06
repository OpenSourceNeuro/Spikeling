"""Short walkthroughs of the live calcium imaging simulation."""
from .definitions import Tutorial, TutorialStep


MODULE = "Imaging"
PAGE = "page_Imaging_ImagingSimulation"
IMAGING_PANEL = "Imaging_ImagingParameter_pushButton"
CALCIUM_PANEL = "Imaging_CalciumParameter_pushButton"
FLUORESCENCE_PANEL = "Imaging_FluoParameter_pushButton"


TUTORIALS = (
    Tutorial(
        "IM-01", "Connect a live imaging source", MODULE,
        "Start imaging with the Neuron Emulator or a connected Spikeling board.",
        4, False, PAGE,
        (
            TutorialStep(
                "IM-01-01", "Choose an active source",
                "Start the Neuron Emulator from the Neuron menu, or connect the board from "
                "Neuron Interface. Come back with Return to tutorial module if you left "
                "Imaging. Choose the matching source in the imaging source list.",
                "Imaging_Source_comboBox",
            ),
            TutorialStep(
                "IM-01-02", "Start receiving data",
                "Press Connect imaging to source. Wait for Receiving. The voltage stream "
                "comes from the selected source. Imaging uses it to simulate calcium and "
                "fluorescence live as the neuron runs.",
                "Imaging_ConnectButton", completion="imaging_receiving",
                hint="If Imaging stays on Waiting for source, check that the selected board "
                     "or emulator is already streaming.",
            ),
            TutorialStep(
                "IM-01-03", "Show and scale the traces",
                "Tick the main neuron's Vm, [Ca²⁺] and Fluorescence checkboxes to follow "
                "the electrical signal, simulated calcium and optical readout. Show Stimulus "
                "if your source has a waveform. Use Auto Range Y axis to fit the visible "
                "signals. Additional channels are useful when your source supplies their activity.",
                "Imaging_AutoRange_pushButton",
            ),
        ),
    ),
    Tutorial(
        "IM-02", "Choose a calcium indicator preset", MODULE,
        "Switch between two indicator presets during live imaging and read their parameter values.",
        4, False, PAGE,
        (
            TutorialStep(
                "IM-02-01", "Select an indicator",
                "With Imaging receiving, open Imaging Parameters. Choose GCaMP6s in "
                "Calcium Indicator. Selection applies the preset immediately. The readouts "
                "summarise affinity (Kd), cooperativity, rise and decay times, and dynamic range.",
                "Imaging_GECI_comboBox", panel=IMAGING_PANEL,
            ),
            TutorialStep(
                "IM-02-02", "Compare with another preset",
                "Use the Hill equilibrium model for this comparison. With the source and "
                "stimulus steady, choose GCaMP6f and compare the new readouts and the live "
                "fluorescence. Use equivalent stimulus runs when comparing separate recordings. "
                "Reselect your starting indicator when finished.",
                "Imaging_GECI_comboBox", panel=IMAGING_PANEL,
            ),
        ),
    ),
    Tutorial(
        "IM-03", "Compare fluorescence models and display units", MODULE,
        "Explore how the same calcium activity is mapped to fluorescence.",
        4, False, PAGE,
        (
            TutorialStep(
                "IM-03-01", "Compare the calcium-to-fluorescence models",
                "Show both calcium and fluorescence for an active source. In Imaging "
                "Parameters, try Linear, Hill equilibrium and Logistic with the same input. "
                "Linear scales with calcium. Hill and Logistic use saturating curves. "
                "Switching models changes fluorescence while the calcium source stays the same.",
                "Imaging_Equilibrium_toggleButton", panel=IMAGING_PANEL,
            ),
            TutorialStep(
                "IM-03-02", "Switch between raw and normalised fluorescence",
                "Turn on ΔF/F₀ to display the change in fluorescence relative to the model "
                "baseline F₀, expressed as a percentage. Switch it off for raw fluorescence. "
                "Restore your original fluorescence model when you finish.",
                "Imaging_Df_toggleButton", panel=IMAGING_PANEL,
            ),
        ),
    ),
    Tutorial(
        "IM-04", "Shape the calcium transient", MODULE,
        "Use the calcium controls to change how a spike contributes to a calcium transient.",
        5, False, PAGE,
        (
            TutorialStep(
                "IM-04-01", "Set resting calcium and spike amplitude",
                "Show Vm and [Ca²⁺] on a source producing occasional spikes. In Calcium "
                "Parameters, enable Calcium Baseline and Calcium jump per spike individually "
                "before moving their sliders. Baseline sets the resting concentration. "
                "The per-spike parameter scales the calcium transient after a spike.",
                "Imaging_CalciumJump_toggleButton", panel=CALCIUM_PANEL,
            ),
            TutorialStep(
                "IM-04-02", "Change the rise and decay times",
                "Enable Calcium rise before changing how quickly the transient develops. "
                "Enable Calcium decay before changing how long it persists. Try one change "
                "at a time, then switch off the overrides you used to restore their defaults.",
                "Imaging_CalciumRise_toggleButton", panel=CALCIUM_PANEL,
            ),
        ),
    ),
    Tutorial(
        "IM-05", "Tune indicator response and kinetics", MODULE,
        "Adjust the selected indicator in the Hill model and restore its preset values.",
        5, False, PAGE,
        (
            TutorialStep(
                "IM-05-01", "Adjust affinity and cooperativity",
                "Choose Hill equilibrium and show calcium and fluorescence for a spiking source. "
                "In Fluorescence Parameters, enable Kd and Cooperativity individually before "
                "adjusting them. A lower Kd shifts half-saturation to a lower calcium level. "
                "Hill n changes the steepness of the response around that level.",
                "Imaging_kd_toggleButton", panel=FLUORESCENCE_PANEL,
            ),
            TutorialStep(
                "IM-05-02", "Adjust kinetics and dynamic range",
                "Enable Indicator rise and Indicator decay individually before adjusting "
                "the speed of the fluorescence response. Enable Dynamic range before "
                "changing the maximum fractional response relative to the calcium-free indicator. "
                "Switch off each override to "
                "restore that parameter to the selected indicator's preset value.",
                "Imaging_IndRise_toggleButton", panel=FLUORESCENCE_PANEL,
            ),
        ),
    ),
    Tutorial(
        "IM-06", "Change the fluorescence frame rate", MODULE,
        "Sample the optical signal at different rates while the neuron runs at the same settings.",
        3, False, PAGE,
        (
            TutorialStep(
                "IM-06-01", "Sample at a lower rate",
                "Show Vm and fluorescence during repeated activity. In Imaging Parameters, "
                "enable Frame rate before adjusting the slider. Select a lower rate in kHz. "
                "It changes how often fluorescence is sampled in model time.",
                "Imaging_FrameRate_toggleButton", panel=IMAGING_PANEL,
            ),
            TutorialStep(
                "IM-06-02", "Restore the default frame rate",
                "Compare how much detail you see in the optical trace at a higher rate "
                "under the same stimulus. Switch off Frame rate to restore the default, "
                "which follows model samples at 10 kHz, one frame per 0.1 ms model step.",
                "Imaging_FrameRate_toggleButton", panel=IMAGING_PANEL,
            ),
        ),
    ),
    Tutorial(
        "IM-07", "Set illumination and detector gain", MODULE,
        "Explore brightness and baseline changes in the raw fluorescence trace.",
        4, False, PAGE,
        (
            TutorialStep(
                "IM-07-01", "Adjust simulated illumination and detection",
                "Use raw fluorescence and keep the source steady. In Imaging Parameters, "
                "enable Laser power or Photo-detection gain before moving its slider. "
                "Both scale the optical signal. Above 100%, simulated laser power can "
                "cause photobleaching and detector gain can add noise.",
                "Imaging_Laser_toggleButton", panel=IMAGING_PANEL,
            ),
            TutorialStep(
                "IM-07-02", "Separate scaling from offset",
                "In Fluorescence Parameters, enable Brightness / Gain and Detector baseline "
                "individually before adjusting them. Gain scales the signal. Offset shifts "
                "its baseline. Switch off each override you used to restore its default.",
                "Imaging_FluoOffset_toggleButton", panel=FLUORESCENCE_PANEL,
            ),
        ),
    ),
    Tutorial(
        "IM-08", "Distinguish calcium and detector noise", MODULE,
        "Compare fluctuations in the simulated calcium signal and in the optical readout.",
        4, False, PAGE,
        (
            TutorialStep(
                "IM-08-01", "Add noise to calcium",
                "Show both calcium and fluorescence. In Calcium Parameters, enable Calcium "
                "noise before increasing it. This adds fluctuations to calcium itself, "
                "which can also pass through to fluorescence. Switch it off to restore its default.",
                "Imaging_CalciumNoise_toggleButton", panel=CALCIUM_PANEL,
            ),
            TutorialStep(
                "IM-08-02", "Add noise to the optical readout",
                "In Fluorescence Parameters, enable Detector noise or Photon shot noise "
                "before adjusting its slider. Detector noise adds a background fluctuation. "
                "The simulated shot-noise contribution depends on brightness. Compare the "
                "fluorescence trace with calcium, then switch the overrides off to reset them.",
                "Imaging_PhotoShotNoise_toggleButton", panel=FLUORESCENCE_PANEL,
            ),
        ),
    ),
    Tutorial(
        "IM-09", "Record a live imaging run", MODULE,
        "Save the sample and frame data from the live simulation for Imaging Data Analysis.",
        4, False, PAGE,
        (
            TutorialStep(
                "IM-09-01", "Set the recording file name",
                "Start live imaging and wait for Receiving. Enter a new file name in Data "
                "Recording. Open folder shows where the files will be saved. Set the indicator "
                "and acquisition parameters before starting the recording.",
                "Imaging_DataRecording_File_lineEdit",
            ),
            TutorialStep(
                "IM-09-02", "Capture and save",
                "Press Record, capture several seconds, then press the same button to "
                "stop. Wait for the message showing how many samples were saved. Open the main CSV in Imaging Data "
                "Analysis. Keep its companion frame CSV and metadata JSON in the same folder.",
                "Imaging_DataRecording_Record_pushButton",
                hint="If the GUI offers Retry save, correct the filename or check that the "
                     "recording folder is writable, then retry before confirming this step.",
            ),
        ),
    ),
)
