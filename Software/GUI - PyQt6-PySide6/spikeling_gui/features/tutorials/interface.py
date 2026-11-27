"""Neuron Interface tutorial content."""
from PySide6.QtCore import QT_TRANSLATE_NOOP

from .definitions import Tutorial, TutorialStep


TUTORIALS = (
    Tutorial(
        id="NI-04",
        title=QT_TRANSLATE_NOOP("NeuronLesson", "Connect and use the board"),
        module="Neuron Interface",
        description=(
            QT_TRANSLATE_NOOP("NeuronLesson", "Connect by USB, read the live plots and try the board's basic controls.")
        ),
        duration_minutes=5,
        requires_hardware=True,
        page="page_Spikeling_NeuronInterface",
        steps=(
            TutorialStep(
                "NI-04-01", QT_TRANSLATE_NOOP("NeuronLesson", "Connect by USB"),
                QT_TRANSLATE_NOOP("NeuronLesson", "Use a USB data cable. Select the board's serial port and press Connect Spikeling. Wait for "
                "samples to appear in the live plots."),
                target="Spikeling_ConnectButton",
                completion="board_connected",
            ),
            TutorialStep(
                "NI-04-02", QT_TRANSLATE_NOOP("NeuronLesson", "Choose live traces"),
                QT_TRANSLATE_NOOP("NeuronLesson", "Turn Vm off and back on. Vm is the model's membrane potential. In CC, show Stimulus and "
                "Total current. Each synapse also has separate Vm and current traces."),
                target="Spikeling_VmCheckbox",
            ),
            TutorialStep(
                "NI-04-22", QT_TRANSLATE_NOOP("NeuronLesson", "Try the speed control"),
                QT_TRANSLATE_NOOP("NeuronLesson", "Note the starting speed. Move Speed briefly to slow down or speed up the board's "
                "model in real time, then restore the starting setting. The multiplier shows the "
                "selected speed."),
                target="Spikeling_Speed_slider",
            ),
            TutorialStep(
                "NI-04-23", QT_TRANSLATE_NOOP("NeuronLesson", "Try the board indicators"),
                QT_TRANSLATE_NOOP("NeuronLesson", "Use LED and Buzzer to switch the board's visible and audible feedback off and on. "
                "Restore the settings you started with."),
                target="LED_pushButton",
            ),
            TutorialStep(
                "NI-04-24", QT_TRANSLATE_NOOP("NeuronLesson", "Disconnect the board"),
                QT_TRANSLATE_NOOP("NeuronLesson", "Use the connection button again to stop the stream and release the serial port. "
                "You can reconnect when you start the next tutorial."),
                target="Spikeling_ConnectButton",
                completion="board_disconnected",
            ),
        ),
    ),
    Tutorial(
        id="NI-01",
        title=QT_TRANSLATE_NOOP("NeuronLesson", "Choose and load a neuronal mode"),
        module="Neuron Interface",
        description=(
            QT_TRANSLATE_NOOP("NeuronLesson", "Compare two built-in firing patterns and learn how to load a custom neuron. Start with "
            "a connected board in CC.")
        ),
        duration_minutes=5,
        requires_hardware=True,
        page="page_Spikeling_NeuronInterface",
        steps=(
            TutorialStep(
                "NI-01-01", QT_TRANSLATE_NOOP("NeuronLesson", "Apply a mode"),
                QT_TRANSLATE_NOOP("NeuronLesson", "Select Tonic Spiking under Neuron Type, then press Apply. This loads the model parameters "
                "for that firing pattern."),
                target="Spikeling_NeuronMode_pushButton",
            ),
            TutorialStep(
                "NI-01-02", QT_TRANSLATE_NOOP("NeuronLesson", "Compare two modes"),
                QT_TRANSLATE_NOOP("NeuronLesson", "With the GUI Patch override off, turn the physical Patch knob gently clockwise to "
                "get a sustained response. Apply Tonic Bursting with the knob at the same setting "
                "and compare the spacing of spikes. A mode may need a different input to reveal its "
                "firing pattern. Centre the knob afterwards."),
                target="Spikeling_NeuronModeComboBox",
            ),
            TutorialStep(
                "NI-01-03", QT_TRANSLATE_NOOP("NeuronLesson", "Browse for a custom neuron"),
                QT_TRANSLATE_NOOP("NeuronLesson", "Use Browse to add a compatible neuron CSV to the list. For example, select a "
                "supplied preset in Data/Neurons. Press Apply to send the selected parameters to "
                "the board. A custom file can also set photoreceptor and synapse parameters, so "
                "apply a custom preset when you are ready to change those inputs."),
                target="Spikeling_NeuronBrowsePushButton",
            ),
        ),
    ),
    Tutorial(
        id="NI-02",
        title="Inject current in current clamp (CC)",
        module="Neuron Interface",
        description=(
            "Use the Patch knob and GUI override to change model voltage and elicit spikes. Connect "
            "the board first."
        ),
        duration_minutes=5,
        requires_hardware=True,
        page="page_Spikeling_NeuronInterface",
        steps=(
            TutorialStep(
                "NI-02-01", "Set current clamp",
                "Select CC in Neuron. Switch off the Patch override to reset its slider to zero and "
                "restore the physical Patch potentiometer. Centre that knob for approximately zero "
                "current and use Vm as the baseline.",
                target="PatchClampMode_toggleButton",
                panel="Spikeling_NeuronParameter_pushButton",
                completion="cc_ready",
                confirmation="I centred the physical Patch knob.",
            ),
            TutorialStep(
                "NI-02-02", "Try both directions",
                "Turn the Patch knob anticlockwise for negative current and watch Vm move below "
                "baseline. Try a small clockwise turn to depolarise Vm. Centre the knob again.",
                target="Spikeling_VmCheckbox",
                physical_cc=True,
            ),
            TutorialStep(
                "NI-02-03", "Elicit a spike",
                "Increase positive current gradually until a spike appears. If the detector misses "
                "a visible spike, use Confirm visual observation manually. Centre the Patch knob "
                "afterwards.",
                target="Spikeling_VmCheckbox",
                completion="spike_seen",
                physical_cc=True,
            ),
            TutorialStep(
                "NI-02-04", "Override the knob",
                "Enable the Patch toggle before moving Injected Current. The board uses the GUI "
                "value and ignores the Patch potentiometer while this is on. Switch it off to reset "
                "the slider to zero and return control to the centred knob.",
                target="PatchClamp_toggleButton",
                panel="Spikeling_NeuronParameter_pushButton",
            ),
        ),
    ),
    Tutorial(
        id="NI-03",
        title="Set a holding voltage in voltage clamp (VC)",
        module="Neuron Interface",
        description=(
            "Use the holding-voltage command and compare the active and passive membrane models. "
            "Start with a connected board."
        ),
        duration_minutes=5,
        requires_hardware=True,
        page="page_Spikeling_NeuronInterface",
        steps=(
            TutorialStep(
                "NI-03-01", "Switch to VC",
                "Select Voltage Clamp (VC) in Neuron. Show Vm and Input Current. The command sets "
                "the target voltage and the reported current shows the model's response under "
                "clamp.",
                target="PatchClampMode_toggleButton",
                panel="Spikeling_NeuronParameter_pushButton",
            ),
            TutorialStep(
                "NI-03-02", "Change the holding command",
                "Enable the Patch toggle before moving Holding Voltage. The board ignores the Patch "
                "potentiometer while the override is on. Change the voltage in small steps and look "
                "at the current during and after each change.",
                target="PatchClamp_toggleButton",
                panel="Spikeling_NeuronParameter_pushButton",
            ),
            TutorialStep(
                "NI-03-03", "Compare membrane models",
                "Repeat a similar voltage change with Passive and Active. The passive model shows "
                "capacitive and leak responses. The active model includes voltage-dependent "
                "currents. Turn off the Patch override to reset its slider to the VC default and "
                "restore the physical knob. Return to CC.",
                target="Spikeling_PatchClamp_MembraneModel_comboBox",
                panel="Spikeling_NeuronParameter_pushButton",
            ),
        ),
    ),
    Tutorial(
        id="NI-05",
        title="Set a periodic stimulus",
        module="Neuron Interface",
        description=(
            "Use the stimulus amplitude and frequency overrides. Connect the board and make the "
            "Stimulus trace visible."
        ),
        duration_minutes=4,
        requires_hardware=True,
        page="page_Spikeling_NeuronInterface",
        steps=(
            TutorialStep(
                "NI-05-01", "Change amplitude",
                "In Stimulus, turn on the amplitude toggle before editing its slider. Amplitude "
                "sets the size and sign of the regular stimulus. The board ignores the amplitude "
                "potentiometer while this override is on.",
                target="StimStr_toggleButton",
                panel="Spikeling_StimulusParameter_pushButton",
            ),
            TutorialStep(
                "NI-05-02", "Change frequency",
                "Enable the frequency toggle before editing its slider. Frequency sets the number "
                "of cycles per second. The board ignores the frequency potentiometer during the "
                "override. Watch the pulse spacing change.",
                target="StimFre_toggleButton",
                panel="Spikeling_StimulusParameter_pushButton",
            ),
            TutorialStep(
                "NI-05-03", "Return control to the board",
                "Turn both toggles off. Each slider returns to its configured default and the board "
                "resumes reading the corresponding potentiometer.",
                target="StimFre_toggleButton",
                panel="Spikeling_StimulusParameter_pushButton",
            ),
        ),
    ),
    Tutorial(
        id="NI-06",
        title="Play a custom stimulus CSV",
        module="Neuron Interface",
        description=(
            "Have a compatible stimulus CSV from Stimulus Generator and a connected board."
        ),
        duration_minutes=4,
        requires_hardware=True,
        page="page_Spikeling_NeuronInterface",
        steps=(
            TutorialStep(
                "NI-06-01", "Load and preview the waveform",
                "In Stimulus, use Load in the Custom Stimulus section. The preview shows the "
                "selected waveform. Set Number of loop to choose how many times it will run.",
                target="Spikeling_CustomStimulus_Load_pushButton",
                panel="Spikeling_StimulusParameter_pushButton",
            ),
            TutorialStep(
                "NI-06-02", "Start and stop playback",
                "Switch on Apply Stimulus to begin playback and check the live Stimulus trace. "
                "During playback the sequence takes over from both GUI amplitude and frequency "
                "controls and the board potentiometers. Turn it off to stop early. At the end, the "
                "board returns to physical stimulus control.",
                target="StimCus_toggleButton",
                panel="Spikeling_StimulusParameter_pushButton",
            ),
        ),
    ),
    Tutorial(
        id="NI-07",
        title="Add current noise",
        module="Neuron Interface",
        description=(
            "Use the Noise slider to add fluctuating input. Start with a connected board in CC."
        ),
        duration_minutes=3,
        requires_hardware=True,
        page="page_Spikeling_NeuronInterface",
        steps=(
            TutorialStep(
                "NI-07-01", "Enable noise",
                "In Neuron, switch Noise on before increasing its slider. The board ignores the "
                "Noise potentiometer while the override is active. Compare Input Current and Vm at "
                "a low and a higher setting.",
                target="Noise_toggleButton",
                panel="Spikeling_NeuronParameter_pushButton",
            ),
            TutorialStep(
                "NI-07-02", "Restore knob control",
                "Turn Noise off. The GUI slider returns to its default and the board resumes "
                "reading the Noise potentiometer. Centre the physical knob to minimise noise.",
                target="Noise_toggleButton",
                panel="Spikeling_NeuronParameter_pushButton",
            ),
        ),
    ),
    Tutorial(
        id="NI-08",
        title="Use the photodiode and photoreceptor",
        module="Neuron Interface",
        description=(
            "Vary the light reaching the board's photodiode and adjust how it drives the neuron."
        ),
        duration_minutes=5,
        requires_hardware=True,
        page="page_Spikeling_NeuronInterface",
        steps=(
            TutorialStep(
                "NI-08-01", "Adjust light sensitivity",
                "In Neuron, switch Photogain on before changing sensitivity. The board ignores the "
                "photogain potentiometer while the override is active. Cover and uncover the "
                "photodiode and follow Vm or Input Current.",
                target="PhotoGain_toggleButton",
                panel="Spikeling_NeuronParameter_pushButton",
            ),
            TutorialStep(
                "NI-08-02", "Adjust decay and recovery",
                "Enable Decay and Recovery individually before editing them. Decay shapes the "
                "response during illumination and Recovery shapes how sensitivity recovers after "
                "the light changes. Repeat the same light change at two settings and compare.",
                target="PhotoDecay_toggleButton",
                panel="Spikeling_NeuronParameter_pushButton",
            ),
            TutorialStep(
                "NI-08-03", "Restore the defaults",
                "Switch off all three toggles. Their GUI sliders reset. The board reads the "
                "physical gain knob again and restores the built-in decay and recovery values.",
                target="PhotoRecovery_toggleButton",
                panel="Spikeling_NeuronParameter_pushButton",
            ),
        ),
    ),
    Tutorial(
        id="NI-09",
        title="Connect and tune a synapse",
        module="Neuron Interface",
        description=(
            "Have a second Spikeling or compatible source of spikes. Use either input on the "
            "receiving board."
        ),
        duration_minutes=5,
        requires_hardware=True,
        page="page_Spikeling_NeuronInterface",
        steps=(
            TutorialStep(
                "NI-09-01", "Connect and display two signals",
                "Connect the source to Synapse 1. Show Synapse 1 Vm and Synapse 1 Input on the "
                "receiver. For a compatible board connection these show the incoming voltage and "
                "the synaptic current contributed to the receiving neuron.",
                target="Spikeling_Syn1InputCheckbox",
            ),
            TutorialStep(
                "NI-09-02", "Change gain and sign",
                "Enable Gain before moving its slider. Positive gain is excitatory and negative "
                "gain is inhibitory. The board ignores that synapse's Gain potentiometer during the "
                "GUI override.",
                target="Synapse1_Gain_toggleButton",
                panel="Spikeling_Synapse1Parameter_pushButton",
            ),
            TutorialStep(
                "NI-09-03", "Adjust decay and restore control",
                "Enable Decay before adjusting it. It sets how long spike-driven synaptic current "
                "persists. Turn both overrides off to reset the sliders, restore default decay and "
                "return gain to the physical knob. Synapse 2 has its own matching Gain and Decay "
                "controls.",
                target="Synapse1Decay_toggleButton",
                panel="Spikeling_Synapse1Parameter_pushButton",
            ),
        ),
    ),
    Tutorial(
        id="NI-10",
        title="Explore short-term plasticity (STP)",
        module="Neuron Interface",
        description=(
            "Use a repeated spike input on either synapse. Keep a visible synaptic current with the "
            "same gain throughout."
        ),
        duration_minutes=5,
        requires_hardware=True,
        page="page_Spikeling_NeuronInterface",
        steps=(
            TutorialStep(
                "NI-10-01", "Choose an STP mode",
                "Start with STP Off and inspect repeated input peaks. Try Facilitation, Depression "
                "and Combined. These modes make the response depend on recent presynaptic spikes. "
                "Use repeated spikes close enough in time to see this history dependence.",
                target="Spikeling_Synapse1_STP_comboBox",
                panel="Spikeling_Synapse1Parameter_pushButton",
            ),
            TutorialStep(
                "NI-10-02", "Set the time constants",
                "With a mode active, open Advanced STP Settings. Resting utilisation sets the "
                "starting fraction used at a spike. Facilitation and recovery time constants govern "
                "how effects persist between spikes. The fields available depend on the mode. Use "
                "Restore defaults to recover the built-in settings.",
                target="Spikeling_Synapse1_STP_Advanced_pushButton",
                panel="Spikeling_Synapse1Parameter_pushButton",
            ),
            TutorialStep(
                "NI-10-03", "Reset the synaptic state",
                "Press Reset STP State before repeating the same spike train. This clears "
                "accumulated changes while keeping the selected settings. Choose Off to disable "
                "STP. The second synapse has an independent STP selector, settings and reset.",
                target="Spikeling_Synapse1_STP_Reset_pushButton",
                panel="Spikeling_Synapse1Parameter_pushButton",
            ),
        ),
    ),
    Tutorial(
        id="NI-11",
        title="Try probabilistic transmitter release",
        module="Neuron Interface",
        description=(
            "Use a repeated spike input and a visible synaptic current. Set STP to Off to make "
            "release variability easier to see."
        ),
        duration_minutes=5,
        requires_hardware=True,
        page="page_Spikeling_NeuronInterface",
        steps=(
            TutorialStep(
                "NI-11-01", "Enable probability control",
                "Switch on Probabilistic Release before moving the probability slider. Compare high "
                "and low probability with similar incoming spikes. Lower probability can reduce the "
                "response or leave a spike with no visible postsynaptic current.",
                target="Synapse1Release_toggleButton",
                panel="Spikeling_Synapse1Parameter_pushButton",
            ),
            TutorialStep(
                "NI-11-02", "Inspect sites and seed",
                "Open Advanced Release Settings. The site count controls the number of release "
                "opportunities per spike and the random seed is shared by the two synapses. Cancel "
                "to preserve your existing settings or apply a deliberate change.",
                target="Spikeling_Synapse1_Release_Avanced_pushButton",
                panel="Spikeling_Synapse1Parameter_pushButton",
            ),
            TutorialStep(
                "NI-11-03", "Disable probabilistic release",
                "Switch the probability toggle off to reset the slider and return to the default "
                "release behaviour. Synapse 2 has a separate probability and site count.",
                target="Synapse1Release_toggleButton",
                panel="Spikeling_Synapse1Parameter_pushButton",
            ),
        ),
    ),
    Tutorial(
        id="NI-12",
        title="Change membrane excitability with virtual drugs",
        module="Neuron Interface",
        description=(
            "Start with a connected board firing steadily in CC. Keep the stimulus and other inputs "
            "steady."
        ),
        duration_minutes=5,
        requires_hardware=True,
        page="page_Spikeling_NeuronInterface",
        steps=(
            TutorialStep(
                "NI-12-01", "Enable and adjust one drug",
                "Open Pharmacology and switch TTX on before adjusting its concentration. TTX "
                "reduces model sodium availability. Follow Vm and any available target readout "
                "while you vary concentration. Turn TTX off to reset its slider to zero and remove "
                "its effect.",
                target="TTX_toggleButton",
                panel="Spikeling_PharmacologyParameter_pushButton",
            ),
            TutorialStep(
                "NI-12-02", "Try the potassium controls",
                "Use TEA or explore 4-AP and Apamin to vary the model's potassium-related "
                "excitability. Enable only the drug you want to adjust before setting its "
                "concentration. Compare the spike waveform and firing pattern with the same drive, "
                "then switch the drug off to reset it to zero.",
                target="TEA_toggleButton",
                panel="Spikeling_PharmacologyParameter_pushButton",
            ),
            TutorialStep(
                "NI-12-03", "Clear the drug condition",
                "Press Clear all drugs to disable every drug and restore zero concentrations "
                "together. Use the live plots to check the return to your starting condition.",
                target="Spikeling_Pharmacology_Clear_pushButton",
                panel="Spikeling_PharmacologyParameter_pushButton",
            ),
        ),
    ),
    Tutorial(
        id="NI-14",
        title="Apply virtual synaptic blockers",
        module="Neuron Interface",
        description=(
            "Connect a source of repeated spikes and use a visible synaptic current on the board. "
            "Keep the presynaptic drive steady."
        ),
        duration_minutes=5,
        requires_hardware=True,
        page="page_Spikeling_NeuronInterface",
        steps=(
            TutorialStep(
                "NI-14-01", "Test a blocker with a synaptic input",
                "Use an excitatory synapse for NBQX or an inhibitory synapse for Gabazine. Show the "
                "synaptic current and the receiving neuron's Vm. Enable the chosen blocker before "
                "adjusting concentration. Compare the synaptic response with the same presynaptic "
                "drive.",
                target="NBQX_toggleButton",
                panel="Spikeling_PharmacologyParameter_pushButton",
            ),
            TutorialStep(
                "NI-14-02", "Find the other synaptic drug controls",
                "Locate APV and omega-GVIA among the synaptic controls. Enable a drug before "
                "changing its concentration. Change one setting at a time to relate changes in the "
                "trace to that intervention.",
                target="APV_toggleButton",
                panel="Spikeling_PharmacologyParameter_pushButton",
            ),
            TutorialStep(
                "NI-14-03", "Return to the original drug condition",
                "Switch a blocker off to reset its own concentration to zero or use Clear all drugs "
                "to remove all enabled drugs together.",
                target="Spikeling_Pharmacology_Clear_pushButton",
                panel="Spikeling_PharmacologyParameter_pushButton",
            ),
        ),
    ),
    Tutorial(
        id="NI-13",
        title="Record a board experiment",
        module="Neuron Interface",
        description=(
            "Save a short recording from the connected board in either CC or VC."
        ),
        duration_minutes=4,
        requires_hardware=True,
        page="page_Spikeling_NeuronInterface",
        steps=(
            TutorialStep(
                "NI-13-01", "Choose the recording destination",
                "Under Data Recording, use Browse to select a folder and enter a file name. Use a "
                "new name to preserve existing recordings.",
                target="Spikeling_DataRecording_Folder_pushButton",
            ),
            TutorialStep(
                "NI-13-02", "Capture and save data",
                "Press Record, capture several seconds of live data and press the same button to "
                "stop. Keep the same clamp mode during the recording. Wait for the Saved status. "
                "The CSV can then be opened in Neuron Data Analysis.",
                target="Spikeling_DataRecording_Record_pushButton",
                completion="recording_saved",
            ),
        ),
    ),
)
