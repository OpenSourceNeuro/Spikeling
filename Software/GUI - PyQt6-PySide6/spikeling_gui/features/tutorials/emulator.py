"""Neuron Emulator tutorial content."""
from PySide6.QtCore import QT_TRANSLATE_NOOP

from .definitions import Tutorial, TutorialStep


TUTORIALS = (
    Tutorial(
        id="EM-01",
        title=QT_TRANSLATE_NOOP("NeuronLesson", "Start and use the emulator"),
        module="Neuron Emulator",
        description=(
            QT_TRANSLATE_NOOP("NeuronLesson", "Start the simulation and learn to display its signals. No board is needed.")
        ),
        duration_minutes=4,
        requires_hardware=False,
        page="page_Spikeling_NeuronEmulator",
        steps=(
            TutorialStep(
                "EM-01-01", QT_TRANSLATE_NOOP("NeuronLesson", "Start the live model"),
                QT_TRANSLATE_NOOP("NeuronLesson", "Press Start Spikeling Emulator. The software model advances and streams its "
                "signals to the plots."),
                target="Emulator_Connect_pushButton",
                completion="emulator_running",
            ),
            TutorialStep(
                "EM-01-02", QT_TRANSLATE_NOOP("NeuronLesson", "Read the live traces"),
                QT_TRANSLATE_NOOP("NeuronLesson", "In CC, toggle Vm, Stimulus and Total current. The auxiliary voltage and synaptic current "
                "traces become useful when you connect auxiliary neurons."),
                target="Emulator_VmCheckbox",
            ),
            TutorialStep(
                "EM-01-07", QT_TRANSLATE_NOOP("NeuronLesson", "Try the simulation speed"),
                QT_TRANSLATE_NOOP("NeuronLesson", "Move the speed control briefly and watch how fast the plots update in real time. "
                "Restore your original setting. Use the start/stop button again when you want to "
                "stop the live simulation."),
                target="Emulator_Speed_slider",
            ),
        ),
    ),
    Tutorial(
        id="EM-02",
        title=QT_TRANSLATE_NOOP("NeuronLesson", "Choose and load an emulator neuron mode"),
        module="Neuron Emulator",
        description=(
            QT_TRANSLATE_NOOP("NeuronLesson", "Compare two firing patterns with the same input in CC. Start the emulator first.")
        ),
        duration_minutes=4,
        requires_hardware=False,
        page="page_Spikeling_NeuronEmulator",
        steps=(
            TutorialStep(
                "EM-02-01", QT_TRANSLATE_NOOP("NeuronLesson", "Apply a built-in mode"),
                QT_TRANSLATE_NOOP("NeuronLesson", "Choose Tonic Spiking and press Apply. The mode sets model parameters that shape "
                "the timing of spikes."),
                target="Emulator_NeuronMode_pushButton",
            ),
            TutorialStep(
                "EM-02-02", QT_TRANSLATE_NOOP("NeuronLesson", "Compare firing patterns"),
                QT_TRANSLATE_NOOP("NeuronLesson", "Enable the Patch toggle before increasing Injected Current. Apply Tonic Bursting "
                "with the same input and compare Vm. You may need to vary the input to reveal a "
                "firing pattern. Turn the Patch toggle off to restore zero current."),
                target="EmulatorPatchClamp_toggleButton",
                panel="Emulator_NeuronParameter_pushButton",
            ),
            TutorialStep(
                "EM-02-03", QT_TRANSLATE_NOOP("NeuronLesson", "Load a custom mode"),
                QT_TRANSLATE_NOOP("NeuronLesson", "Use Browse to add a compatible neuron CSV to the list. Select the new entry and "
                "press Apply to use its parameters. A custom file can also change the configured "
                "defaults for the photoreceptor and synapses."),
                target="Emulator_NeuronBrowsePushButton",
            ),
        ),
    ),
    Tutorial(
        id="EM-03",
        title="Inject current in emulator current clamp (CC)",
        module="Neuron Emulator",
        description=(
            "Adjust the constant current delivered to the main neuron and watch its voltage "
            "response."
        ),
        duration_minutes=4,
        requires_hardware=False,
        page="page_Spikeling_NeuronEmulator",
        steps=(
            TutorialStep(
                "EM-03-01", "Set CC and activate current",
                "In Neuron, select CC and enable the Patch toggle before moving Injected Current. "
                "CC sets the current and lets Vm respond.",
                target="EmulatorPatchClamp_toggleButton",
                panel="Emulator_NeuronParameter_pushButton",
            ),
            TutorialStep(
                "EM-03-02", "Compare responses",
                "Try negative current, then small positive current and finally a larger positive "
                "current. Follow the change from hyperpolarisation to depolarisation and, with "
                "sufficient drive, spikes. Switch Patch off to reset current to zero.",
                target="Emulator_PatchClamp_slider",
                panel="Emulator_NeuronParameter_pushButton",
            ),
        ),
    ),
    Tutorial(
        id="EM-04",
        title="Use emulator voltage clamp (VC)",
        module="Neuron Emulator",
        description=(
            "Change the holding-voltage command and inspect active and passive clamp responses."
        ),
        duration_minutes=5,
        requires_hardware=False,
        page="page_Spikeling_NeuronEmulator",
        steps=(
            TutorialStep(
                "EM-04-01", "Enable the voltage command",
                "Select VC in Neuron. Show Vm and Input Current. Switch Patch on before changing "
                "Holding Voltage. The command sets the target voltage and the current trace shows "
                "the model's clamp response.",
                target="Emulator_PatchClampMode_toggleButton",
                panel="Emulator_NeuronParameter_pushButton",
            ),
            TutorialStep(
                "EM-04-02", "Compare active and passive responses",
                "Repeat a similar holding-voltage change with Passive and Active. The passive model "
                "shows capacitive and leak currents. The active model also includes "
                "voltage-dependent currents.",
                target="Emulator_PatchClamp_MembraneModel_comboBox",
                panel="Emulator_NeuronParameter_pushButton",
            ),
            TutorialStep(
                "EM-04-03", "Restore the clamp defaults",
                "Switch Patch off to reset the holding-voltage slider to its VC default, then "
                "return to CC.",
                target="EmulatorPatchClamp_toggleButton",
                panel="Emulator_NeuronParameter_pushButton",
            ),
        ),
    ),
    Tutorial(
        id="EM-05",
        title="Route and adjust a periodic stimulus",
        module="Neuron Emulator",
        description=(
            "Send the built-in periodic waveform to the model as current or simulated light."
        ),
        duration_minutes=4,
        requires_hardware=False,
        page="page_Spikeling_NeuronEmulator",
        steps=(
            TutorialStep(
                "EM-05-01", "Choose the current route",
                "In Stimulus, enable Current for direct injection and leave Light off. Show "
                "Stimulus and Vm to follow the waveform and response together.",
                target="EmulatorStimChoiceCurrent_toggleButton",
                panel="Emulator_StimulusParameter_pushButton",
            ),
            TutorialStep(
                "EM-05-02", "Set the amplitude and frequency",
                "Enable Amplitude and Frequency individually before editing the sliders. Amplitude "
                "sets pulse size and sign. Frequency sets pulse spacing. Try changing one at a "
                "time. Switch each off to restore its default.",
                target="EmulatorStimStr_toggleButton",
                panel="Emulator_StimulusParameter_pushButton",
            ),
            TutorialStep(
                "EM-05-03", "Find the light route",
                "Light sends the same waveform to the simulated photoreceptor. Turn Current off to "
                "isolate that route. The live stimulus may be visible even when photogain is zero. "
                "The photoreceptor tutorial shows how to enable a light response. Restore the "
                "routes to your starting settings when finished.",
                target="EmulatorStimChoiceLight_toggleButton",
                panel="Emulator_StimulusParameter_pushButton",
            ),
        ),
    ),
    Tutorial(
        id="EM-06",
        title="Play a custom stimulus in the emulator",
        module="Neuron Emulator",
        description=(
            "Use a compatible CSV exported from Stimulus Generator with the emulator running."
        ),
        duration_minutes=4,
        requires_hardware=False,
        page="page_Spikeling_NeuronEmulator",
        steps=(
            TutorialStep(
                "EM-06-01", "Load and preview",
                "Load the CSV in Custom Stimulus. Inspect the waveform preview and choose a loop "
                "count. For direct injection, enable Current in Stimulus.",
                target="Emulator_CustomStimulus_Load_pushButton",
                panel="Emulator_StimulusParameter_pushButton",
            ),
            TutorialStep(
                "EM-06-02", "Run the waveform",
                "Switch on Apply Stimulus. The CSV temporarily takes over from the regular "
                "amplitude and frequency controls. Follow the live Stimulus trace. Turn playback "
                "off to stop early. The regular controls become available again with their "
                "overrides off.",
                target="EmulatorStimCus_toggleButton",
                panel="Emulator_StimulusParameter_pushButton",
            ),
        ),
    ),
    Tutorial(
        id="EM-07",
        title="Add noise in the emulator",
        module="Neuron Emulator",
        description=(
            "Add random current to the main neuron and observe the fluctuations in the live plots."
        ),
        duration_minutes=3,
        requires_hardware=False,
        page="page_Spikeling_NeuronEmulator",
        steps=(
            TutorialStep(
                "EM-07-01", "Enable the noise slider",
                "Switch Noise on before editing the slider. Compare two settings in the Input "
                "Current and Vm traces, keeping the other inputs steady.",
                target="EmulatorNoise_toggleButton",
                panel="Emulator_NeuronParameter_pushButton",
            ),
            TutorialStep(
                "EM-07-02", "Restore zero noise",
                "Switch Noise off. The slider returns to zero and the random current contribution "
                "ends.",
                target="EmulatorNoise_toggleButton",
                panel="Emulator_NeuronParameter_pushButton",
            ),
        ),
    ),
    Tutorial(
        id="EM-08",
        title="Drive the emulator photoreceptor",
        module="Neuron Emulator",
        description=(
            "Route the stimulus through simulated light and tune the photoreceptor response."
        ),
        duration_minutes=5,
        requires_hardware=False,
        page="page_Spikeling_NeuronEmulator",
        steps=(
            TutorialStep(
                "EM-08-01", "Set up light stimulation",
                "Turn on Light and turn off Current. Enable Amplitude before choosing a visible "
                "stimulus level. Leave the waveform settings steady while you test the "
                "photoreceptor.",
                target="EmulatorStimChoiceLight_toggleButton",
                panel="Emulator_StimulusParameter_pushButton",
            ),
            TutorialStep(
                "EM-08-02", "Enable and adjust photogain",
                "In Neuron, enable Photogain before adjusting the coupling between light and "
                "current. Enable Decay or Recovery before adjusting them. Repeat the same waveform "
                "to compare how the light response builds, decays and recovers.",
                target="EmulatorPhotoGain_toggleButton",
                panel="Emulator_NeuronParameter_pushButton",
            ),
            TutorialStep(
                "EM-08-03", "Restore defaults",
                "Switch off Photogain, Decay and Recovery to reset them to their configured "
                "defaults. If you changed the stimulus amplitude, switch it off as well.",
                target="EmulatorPhotoGain_toggleButton",
                panel="Emulator_NeuronParameter_pushButton",
            ),
        ),
    ),
    Tutorial(
        id="EM-09",
        title="Build a two-input emulator circuit",
        module="Neuron Emulator",
        description=(
            "Connect the auxiliary neurons, drive them and control the sign and duration of their "
            "synaptic effects on the main neuron."
        ),
        duration_minutes=6,
        requires_hardware=False,
        page="page_Spikeling_NeuronEmulator",
        steps=(
            TutorialStep(
                "EM-09-01", "Enable an auxiliary neuron",
                "Open Auxiliary Neuron 1 and switch on its connection. Choose and apply a neuronal "
                "mode. Show Aux 1 Vm. Enable its Injected Current before adjusting it until the "
                "auxiliary neuron fires, or route the periodic waveform through Current or Light.",
                target="EmulatorSyn1_Synapse_toggleButton",
                panel="Emulator_AuxiliaryNeuron1Parameter_pushButton",
            ),
            TutorialStep(
                "EM-09-02", "Tune the first synapse",
                "Open Synapse 1. Enable Gain before editing it and try positive and negative "
                "values. Enable Decay before changing how long the spike-driven current persists. "
                "Show Synapse 1 Input to see what reaches the main neuron.",
                target="EmulatorSynapse1_toggleButton",
                panel="Emulator_Synapse1Parameter_pushButton",
            ),
            TutorialStep(
                "EM-09-03", "Add a second input",
                "Use the matching connection, mode and drive controls on Auxiliary Neuron 2. Adjust "
                "Synapse 2 Gain and Decay after enabling each respective toggle. Use the two "
                "auxiliary Vm and synaptic input traces to distinguish the two pathways.",
                target="EmulatorSyn2_Synapse_toggleButton",
                panel="Emulator_AuxiliaryNeuron2Parameter_pushButton",
            ),
            TutorialStep(
                "EM-09-04", "Remove the inputs",
                "Switch off any Gain, Decay or auxiliary parameter toggles you changed to restore "
                "their defaults. Disconnect each auxiliary neuron with its connection toggle.",
                target="EmulatorSyn1_Synapse_toggleButton",
                panel="Emulator_AuxiliaryNeuron1Parameter_pushButton",
            ),
        ),
    ),
    Tutorial(
        id="EM-10",
        title="Explore emulator short-term plasticity (STP)",
        module="Neuron Emulator",
        description=(
            "Start with a connected, repeatedly spiking auxiliary neuron and a visible synaptic "
            "current."
        ),
        duration_minutes=5,
        requires_hardware=False,
        page="page_Spikeling_NeuronEmulator",
        steps=(
            TutorialStep(
                "EM-10-01", "Choose an STP mode",
                "Open the active synapse's parameters. Compare Off, Facilitation, Depression and "
                "Combined while keeping the presynaptic drive fixed. Watch how the size of "
                "successive current peaks changes with recent spike history.",
                target="Emulator_Synapse1_STP_comboBox",
                panel="Emulator_Synapse1Parameter_pushButton",
            ),
            TutorialStep(
                "EM-10-02", "Try advanced settings and reset",
                "With a mode active, open Advanced STP Settings. Resting utilisation sets the "
                "starting fraction used per spike. The mode-specific time constants set how quickly "
                "effects change between spikes. Press Reset STP State before repeating a trial. "
                "Restore defaults if you changed them, then select Off.",
                target="Emulator_Synapse1_STP_Advanced_pushButton",
                panel="Emulator_Synapse1Parameter_pushButton",
            ),
        ),
    ),
    Tutorial(
        id="EM-11",
        title="Try probabilistic release in the emulator",
        module="Neuron Emulator",
        description=(
            "Use a connected auxiliary neuron firing regularly with nonzero synapse gain and STP "
            "Off."
        ),
        duration_minutes=4,
        requires_hardware=False,
        page="page_Spikeling_NeuronEmulator",
        steps=(
            TutorialStep(
                "EM-11-01", "Enable release probability",
                "Turn on Probabilistic Release before adjusting probability. Compare the incoming "
                "auxiliary spikes with the current peaks. At lower probability, responses can be "
                "smaller or absent even though the auxiliary neuron keeps firing.",
                target="Emulator_Synapse1_Release_toggleButton",
                panel="Emulator_Synapse1Parameter_pushButton",
            ),
            TutorialStep(
                "EM-11-02", "Inspect advanced release settings",
                "Open Advanced Release Settings to inspect release sites and the seed. Site count "
                "sets the number of release opportunities per spike. The seed controls the random "
                "sequence and is shared by the two synapses. Close the settings, then switch "
                "release off to reset the slider and restore default release.",
                target="Emulator_Synapse1_Release_Advanced_pushButton",
                panel="Emulator_Synapse1Parameter_pushButton",
            ),
        ),
    ),
    Tutorial(
        id="EM-12",
        title="Change emulator membrane excitability with virtual drugs",
        module="Neuron Emulator",
        description=(
            "Use a steady firing condition and change one drug at a time."
        ),
        duration_minutes=4,
        requires_hardware=False,
        page="page_Spikeling_NeuronEmulator",
        steps=(
            TutorialStep(
                "EM-12-01", "Try a membrane drug",
                "Switch TTX on before setting its concentration. TTX reduces model sodium "
                "availability. Observe the Vm trace and any available readouts. Turn it off to "
                "reset the concentration to zero.",
                target="Emulator_Pharmacology_TTX_toggleButton",
                panel="Emulator_PharmacologyParameter_pushButton",
            ),
            TutorialStep(
                "EM-12-02", "Try potassium blockers and clear the panel",
                "Enable TEA, 4-AP or Apamin individually before adjusting it. Compare the spike "
                "pattern at a fixed drive. Turn the drug off to restore zero, or use Clear all "
                "drugs to remove all virtual drugs together.",
                target="Emulator_Pharmacology_TEA_toggleButton",
                panel="Emulator_PharmacologyParameter_pushButton",
            ),
        ),
    ),
    Tutorial(
        id="EM-15",
        title="Apply synaptic blockers in the emulator",
        module="Neuron Emulator",
        description=(
            "Use a regularly firing auxiliary neuron and a synaptic current visible on the main "
            "neuron."
        ),
        duration_minutes=5,
        requires_hardware=False,
        page="page_Spikeling_NeuronEmulator",
        steps=(
            TutorialStep(
                "EM-15-01", "Set up an active synapse",
                "Show Aux 1 Vm and Synapse 1 Input. Turn Gain on before adjusting it. Choose "
                "positive gain to demonstrate an excitatory input with NBQX or negative gain to "
                "demonstrate an inhibitory input with Gabazine.",
                target="EmulatorSynapse1_toggleButton",
                panel="Emulator_Synapse1Parameter_pushButton",
            ),
            TutorialStep(
                "EM-15-02", "Adjust a blocker concentration",
                "Enable the chosen drug before adjusting its concentration. Compare the incoming "
                "spike trace with the synaptic current. APV and omega-GVIA are also available for "
                "synaptic experiments. Change one drug at a time.",
                target="Emulator_Pharmacology_NBQX_toggleButton",
                panel="Emulator_PharmacologyParameter_pushButton",
            ),
            TutorialStep(
                "EM-15-03", "Clear the drug and gain settings",
                "Switch the blocker off to reset it to zero, or press Clear all drugs. Switch "
                "Synapse 1 Gain off if you want to return it to the configured default.",
                target="Emulator_Pharmacology_Clear_pushButton",
                panel="Emulator_PharmacologyParameter_pushButton",
            ),
        ),
    ),
    Tutorial(
        id="EM-13",
        title="Save an emulator recording",
        module="Neuron Emulator",
        description=(
            "Capture live model signals in a CSV that you can open in Neuron Data Analysis."
        ),
        duration_minutes=4,
        requires_hardware=False,
        page="page_Spikeling_NeuronEmulator",
        steps=(
            TutorialStep(
                "EM-13-01", "Pick the destination",
                "Use Browse under Data Recording and enter a file name. Choose a new name to "
                "preserve an existing recording.",
                target="Emulator_DataRecording_Folder_pushButton",
            ),
            TutorialStep(
                "EM-13-02", "Record and save",
                "With the emulator running, press Record, let several seconds of signals accumulate "
                "and press the button again to stop. Wait for the save status. The CSV can contain "
                "the main neuron and auxiliary channels used during the run.",
                target="Emulator_DataRecording_Record_pushButton",
            ),
        ),
    ),
    Tutorial(
        id="EM-14",
        title="Drive an auxiliary neuron with light and noise",
        module="Neuron Emulator",
        description=(
            "Use the controls on an auxiliary neuron to change its firing without changing the main "
            "neuron's settings."
        ),
        duration_minutes=5,
        requires_hardware=False,
        page="page_Spikeling_NeuronEmulator",
        steps=(
            TutorialStep(
                "EM-14-01", "Route the stimulus to Auxiliary Neuron 1",
                "Switch the Auxiliary Neuron 1 connection on, enable its Light route and leave its "
                "Current route off. In Stimulus, enable Amplitude and set a visible waveform. Show "
                "Aux 1 Vm to follow the auxiliary response.",
                target="EmulatorSyn1_StimLight_toggleButton",
                panel="Emulator_AuxiliaryNeuron1Parameter_pushButton",
            ),
            TutorialStep(
                "EM-14-02", "Tune its photoreceptor",
                "Enable the auxiliary Photogain, Decay and Recovery toggles individually before "
                "editing the sliders. Photogain scales the light response. Decay and Recovery "
                "control how the light response changes over time. Switch the toggles off to "
                "restore their configured defaults.",
                target="EmulatorSyn1_PhotoGain_toggleButton",
                panel="Emulator_AuxiliaryNeuron1Parameter_pushButton",
            ),
            TutorialStep(
                "EM-14-03", "Try independent noise",
                "Enable the auxiliary Noise toggle before raising its slider. This adds fluctuating "
                "current to that auxiliary neuron. Switch it off to restore zero noise. Switch off "
                "the amplitude override to reset it if you changed it. The same controls are "
                "available on Auxiliary Neuron 2.",
                target="EmulatorSyn1_Noise_toggleButton",
                panel="Emulator_AuxiliaryNeuron1Parameter_pushButton",
            ),
        ),
    ),
)
