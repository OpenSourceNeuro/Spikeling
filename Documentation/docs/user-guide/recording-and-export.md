# Recording and export

Save the observations, experimental commands and contextual information needed to interpret an investigation after acquisition has ended. Spikeling supports three different recording architectures; choose the appropriate one before starting an experiment.

!!! info "Applicability and evidence"
    The scientific file-format descriptions use the development baseline `b8657ae6f069321f6cc683c34aa8d6272b151798` (GUI v3.2 development). The recording-protection section records subsequent G2d changes. Board features depend on hardware revision and compatible firmware. Older releases can use different controls, columns and file formats. Source-reviewed; the procedures still require runtime acceptance. These are recordings of model systems, not biological tissue measurements.

Start with the [first experiment](../quickstart/first-experiment.md) if you have not yet acquired a recording. For domain-specific controls, see the [Neuron Interface](neuron-interface.md), [Neuron Emulator](emulator-mode.md), [Calcium imaging simulation](fluorescence-imaging-sim.md) and [Extracellular recording simulation](extracellular-simulation.md).

## Recording protection before an update

The G2d development recording backend approves the complete destination set before recording (including metadata and imaging frames), records the expected filesystem identities and rejects changed destinations rather than silently replacing newly created or changed files. For the CSV-based workspaces, the publication helper stages the complete set and attempts to restore prior files if publication fails. Individual file replacements are atomic, not an atomic multi-file transaction or power-loss recovery guarantee. Preserve recovery evidence if restoration fails.

Finish recording and verify every companion file before closing or updating. A failed save can leave samples pending for retry; do not assume that closing a recording dialog has saved the data. A failed extracellular session may retain a partial session directory and requires explicit acknowledgement before update shutdown can proceed; acknowledgement is not proof of completeness or scientific validity. Preserve the entire partial session for inspection. The update close guard rejects pending recording/protocol finalisation. Back up files independently even though the updater protects the current and legacy recording namespaces. See [Updater qualification and recovery](../gui/updater-qualification.md) for accepted Windows scenarios and limitations.

## What gets recorded

| Workspace | Main output | Companion files | Appropriate use |
| --- | --- | --- | --- |
| Neuron Interface or Neuron Emulator | `run.csv` | `run.metadata.json` | Electrophysiology, CC/VC, synaptic and stimulus protocols |
| Imaging Simulation | `run.csv` | `run_frames.csv`, `run_meta.json` | Calcium dynamics, fluorescence, sampling and normalisation |
| Extracellular Scope, versioned session | `run.spikeling/` | All files inside the directory | Broadband, referencing, filtering, detection and offline comparison |
| Extracellular Scope, legacy CSV | `run.csv` | `run_meta.json` | Compatibility with older processed-data workflows |

Use a new basename for each acquisition, including each domain if recording from a common neuronal source. The directory layouts are not interchangeable. Preserve the entire file set; a sample CSV alone may omit independent frames, provenance or events.

Plot visibility and acquisition are separate. In the audited implementation, trace checkboxes control the display; the recorder exports its defined channels even when a trace is hidden. A hidden trace is not proof that an input is disabled. A zero-valued presynaptic trace is not proof that a physical connection has been verified.

## Where recordings are saved

The shared **Open folder** control opens the portable `Data/Recordings/` directory, relative to the installed application or its source directory. It does not choose an alternative folder. Use a writable installation location, and consult [Install the GUI](../quickstart/install-gui.md) for portable data management.

Enter a filename without a directory path. For CSV outputs, `.csv` is added automatically if omitted. For a versioned extracellular session, enter a basename and let the recorder create the `.spikeling` directory. Avoid path separators, Windows reserved names and punctuation forbidden in filenames. Existing CSV output sets require explicit replacement confirmation; an existing versioned session cannot be replaced by a new capture with the same name.

### Filename conventions

Use a consistent basename such as `YYYY-MM-DD_group_source_mode_protocol_condition_runNN`. Examples (without extensions):

- `2026-11-30_A01_board_CC_steps_control_run01`
- `2026-11-30_A01_emu_VC_steps_TTX100nM_run02`
- `2026-11-30_B02_imaging_GCaMP6f_20Hz_run01`
- `2026-11-30_C03_extra_geometryA_run01`

The name identifies the run, not every setting. Keep the actual stimulus and neuron CSVs, complete metadata, and a laboratory record. Do not label arbitrary model current as pA or nA unless the relevant model defines those units.

## Common acquisition procedure

```mermaid
flowchart TD
    A[Choose source and protocol] --> B[Verify live signal and baseline]
    B --> C[Set unique filename and recording format]
    C --> D[Record baseline, intervention and recovery]
    D --> E[Stop and verify save status]
    E --> F[Reopen complete recording]
    F --> G[Preserve original files and document analysis]
```

1. Start the selected source and confirm that the relevant workspace is receiving valid data.
2. Establish the initial conditions: neuron mode, CC or VC, control ownership, input routing, noise, stimulus and any pharmacology or synaptic settings.
3. Set the acquisition and observation parameters before recording. Use a separate run for each experimental condition unless a timed intervention within a recording is part of the protocol.
4. Enter a unique filename and select the recording format where applicable. Press **Record** (or **Save recording** in the extracellular Scope).
5. Capture a sufficiently long baseline, intervention and recovery in **model time**. Choose windows according to the response kinetics, not an arbitrary number of wall-clock seconds.
6. Stop recording, wait for the successful save status and inspect the files using **Open folder**. Do not close the application during finalisation.
7. Reopen the recording in the corresponding Data Analysis workspace. Verify source, units, timing, expected channels and the experimental intervention before calculating metrics.

!!! warning "Saving is not the same as stopping"
    A failed write is not a successful recording. If **Retry save** is offered, correct the filename or destination problem and retry while the samples remain in memory. For a failed versioned session, preserve the partial directory and failure information; do not assume recovery includes all samples. Back up only after finalisation, and keep the original files unchanged.

## Electrophysiology recordings

### How to record

In Neuron Interface, establish a manual serial connection and wait for valid telemetry. In Neuron Emulator, start the simulation. Select the clamp mode and membrane model before recording; do not combine CC and VC under a single current unit. Record and stop using the shared recording controls. Verify the resulting CSV and `.metadata.json` companion.

### Standard CSV channels

| Exact column | Meaning |
| --- | --- |
| `Time (ms)` | Time relative to the recording start, reconstructed at 0.1 ms per accepted row or integration step |
| `Spikeling Vm (mV)` | Main model-neuron membrane potential |
| `Stimulus (%)` | Generated stimulus command; not necessarily the delivered current |
| `Total Current Input (a.u.)` | CC total model-current drive |
| `Clamp current (nA)` | VC model clamp current, replacing the CC total-current column |
| `Synapse 1 Vm (mV)` / `Synapse 2 Vm (mV)` | Presynaptic voltage observations |
| `Synapse 1 Input (a.u.)` / `Synapse 2 Input (a.u.)` | CC synaptic contributions; corresponding VC headers use `(nA)` |
| `Trigger` | Protocol marker; inspect the actual waveform and protocol to establish its meaning |

Compatible VC recordings may include `Command voltage (mV)`. Emulator CC recordings include `Command current (a.u.)` (patch plus direct stimulus, not total current). Emulator recordings also include `Presynaptic events 1` and `Presynaptic events 2`. Scheduled-step and confirmed voltage-step channels may be included for compatible protocols; use their metadata rather than inferring every onset from the trigger.

### Metadata and limitations

The sidecar stores source, clamp mode, sample count, timebase, settings provenance, settings snapshots and additional channel descriptions. A SHA-256 digest associates it with the corresponding CSV. Preserve both files under their original names. A checksum mismatch means the sidecar cannot be assumed to describe that file; a matching checksum establishes file identity, not scientific validity.

Board metadata records GUI settings sampled every 250 ms, with board application unverified. It cannot reliably establish the physical knob positions, the exact sample of a firmware state change or complete USB packet continuity. Emulator metadata associates settings with integration sample boundaries, but manual intervention timing can vary across runs. Keep an independent laboratory record for both sources.

### Experimental integrity and interrupted recordings

The corrected Neuron Interface source adds optional
acquisition provenance to the existing schema-1
electrophysiology metadata without changing the CSV columns.

A recording can contain useful data even when it did not
complete normally. Preserve interrupted recordings and their
metadata, but do not treat them as uninterrupted repetitions
of the intended protocol.

| Metadata field | Interpretation |
| --- | --- |
| `termination` | First capture stop reason, host detection UTC and accepted sample count |
| `operating_state_observations` | Board-reported context observations, transitions and unverified intervals |
| `host_decoder_integrity` | Rejected scientific-frame candidate counts at capture boundaries |
| `playback_events` | Host custom-stimulus lifecycle events and restoration status |

The original termination reason is retained across save
retries. An interruption during subsequent finalisation
can be recorded separately from the capture termination.

The board-state observation mechanism records host detection
positions, not the exact samples at which firmware changes
were applied. An incompatible clamp mode or applicable VC
backend stops capture when detected; earlier samples may
already have been affected.

Detected model, parameter or board-speed changes are relevant
experimental context transitions. Divide or exclude affected
data only when the available observations and experimental
record justify the analysis boundary.

Do not infer continuous state from the absence of a detected
transition. Missing or stale observations remain unverified.

### Custom stimulus completion and restoration

Host waveform completion and confirmed board restoration
are distinct outcomes. Acceptance of a restoration command
by the host serial interface is not confirmation of the
board output.

A failed write, connection loss or incompatible operating
context can stop host playback while the physical board
continues operating.

Inspect the playback termination status and retain the
original stimulus definition. When the application reports
uncertain output or transport, do not assume the previous
stimulus has been restored. Follow the reset and recovery
guidance in [Troubleshooting](../quickstart/troubleshooting.md).

These integrity additions were implemented for the Neuron
Interface recording path. Do not assume identical metadata
fields or interruption behaviour in the emulator, imaging
or extracellular recording formats.

## Calcium imaging recordings

Connect Imaging Simulation to an already running source and wait for **Receiving**. Configure the indicator, observation model, calcium and optical parameters and frame rate before starting. The imaging parameter panel is locked during recording in the audited implementation. Record comparable conditions separately; a change in source clamp state can end the recording.

| File | Content |
| --- | --- |
| `run.csv` | Model time, stimulus, trigger, three Vm and calcium traces, held fluorescence, frame index/time and calcium-driving event flags |
| `run_frames.csv` | Independent fluorescence frames, frame times, nearest sample index, source sample time, raw fluorescence and model-baseline ΔF/F₀ |
| `run_meta.json` | Source, indicator, observation model, acquisition parameters, normalisation, event provenance, known timing interruptions, transport pauses, counts and file hashes |

Use `FrameTime (ms)` in the frames CSV for fluorescence timing, and `SourceSampleTime (ms)` to examine the corresponding source sample. The main CSV repeats the latest frame on subsequent model rows; do not count repeated values as independent camera measurements. Before the first recorded frame, the frame index can be `-1` and fluorescence unavailable. Preserve missing values rather than replacing them with zeros. The recorded time is source-session model time and need not start at zero.

The displayed ΔF/F₀ uses the model resting baseline and background-offset correction (see [imaging normalisation](fluorescence-imaging-sim.md)). Preserve raw fluorescence so another explicitly documented normalisation can be tested. The recorded event flags distinguish inferred Vm crossings from native source events in the metadata; neither makes the simulation a biological calcium measurement.

Open the main CSV and its companions in the Imaging Data Analysis workspace. For quantitative interpretation see [Fluorescence analysis](../data-analysis/fluorescence-analysis.md).

## Extracellular recordings

Choose the source, connect the Scope and confirm that valid samples are arriving. In the recording format selector choose the versioned session for offline analysis of broadband data, or legacy CSV for processed-data compatibility. Enter a unique basename, start capture, record the required model-time interval, then stop and wait for finalisation.

### Versioned session

The `.spikeling` directory is a portable recording, not a single CSV. Its schema (`spikeling.extracellular`, version 1.0 in the audited source) includes a manifest, chunked numerical arrays, event records, settings epochs and acquisition information. Its four main numerical streams are:

| Stream | Meaning |
| --- | --- |
| `broadband` | Four synthetic contact voltages in µV, before reference and filtering, including generated noise |
| `processed` | Four live processed voltages in µV |
| `observations` | Three neuronal voltages in mV, stimulus and trigger |
| `model_time` | Model-time coordinates in ms |

Events distinguish native model spikes (where available), inferred waveform launches, trigger transitions, contact crossings and grouped detections. Preserve these distinctions when evaluating a detector. A grouped detection is not necessarily a unique biological spike. Settings changes can create separate epochs; acquisition interruptions can create separate segments. Analyse valid continuous intervals rather than joining unrelated segments.

Open `manifest.json` from the saved directory in Extracellular Data Analysis (Recording), or use **Open Last** where provided. Check the validation status, source evidence, available stages and selected interval. The offline processing recipe can change reference, filter and threshold without changing the saved broadband signal. Save derived results separately.

During capture the writer uses a partial directory. Only a successfully finalised session is complete. If an incomplete capture is recovered, record its status and retained interval; do not silently treat it as complete. Keep all files and their names together, including the manifest and event records.

### Legacy CSV

The older CSV and `_meta.json` store processed contact traces and their associated information. They cannot reconstruct broadband voltages lost through referencing or filtering. Do not compare alternative broadband recipes using only a legacy processed recording. See [Extracellular analysis](../data-analysis/extracellular-analysis.md).

## Scientific timebases

A nominal model timestep of 0.1 ms corresponds to a nominal model sampling rate of 10 kHz. This does not imply 10,000 received hardware packets per wall-clock second.

| Source | Time interpretation |
| --- | --- |
| Board electrophysiology | `nominal_sample_index`: 0.1 ms per accepted row, without independent device-clock verification |
| Emulator electrophysiology | `emulator_integration_step`: one row per model integration step |
| Imaging | Nominal board model time or emulator simulation time, with separately scheduled fluorescence frames |
| Extracellular | Model ticks, accepted row indices and acquisition spans; board upstream continuity is unknown |

The requested speed factor is the ratio of model time to elapsed real time. At x0.05, 1 s of wall-clock time corresponds nominally to 50 ms of model time. Scheduling, USB transport and processing can affect achieved speed. Use the actual valid model-time interval for model firing rates, not the elapsed duration of the recording button.

For a continuous analysis window of duration $T$ in milliseconds, with $N$ detected events:

$$
f = \frac{1000N}{T}\quad\text{Hz}.
$$

Define the window boundaries and detector, and exclude invalid gaps and filter settling periods. Do not infer continuity solely from a regularly spaced reconstructed time column. For fluorescence, use actual frame times rather than the number of main CSV rows.

## Good recording practice

Before acquisition, write a prediction and define the independent variable, dependent metric, control conditions and intended analysis windows. Include a baseline and, where relevant, recovery or a matched control. Change one experimental factor at a time for introductory studies. Keep comparison axes fixed, retain raw values and distinguish display clipping from measurement or model saturation.

### Minimum laboratory record

| Field | Record |
| --- | --- |
| Identity | Run ID, date, operator/group and objective |
| Platform | GUI version/commit, source, board revision and firmware when applicable |
| Initial state | Neuron preset/custom CSV, CC/VC, membrane model, speed and warm-up |
| Inputs | Physical knob positions, override states, connections, stimulus CSV and routing, noise |
| Synapses and drugs | Gain, decay, STP, release probability/sites/seed, receptor/drug configuration |
| Observation | Indicator, calcium and optical parameters, frame rate; or geometry, reference, filter, threshold |
| Timing | Model-time windows, relevant trigger meaning and known interruptions |
| Output | File set, save status, sample/frame counts and exclusions |
| Analysis | Software version, detector, alignment, normalisation and aggregation recipe |

Mark unknown settings as unknown. Do not reconstruct a missing parameter from the filename. A fixed synaptic release seed does not seed every noise process in the emulator or observation models.

### Preserve and analyse

Maintain a read-only copy of each original acquisition and its sidecars or session directory. Keep derived tables, figures, scripts and analysis settings in a separate project directory. When sharing data, include the necessary context and permission to redistribute any accompanying files. Do not replace original observations with filtered, averaged or normalised results.

## Troubleshooting recording

| Symptom | Check |
| --- | --- |
| Record unavailable | Start the source, verify valid data and enter a valid filename |
| Save fails | Check writable portable directory, available disk space and filename; use Retry save if offered |
| Empty or short recording | Check source and sample count; do not equate wall-clock and model time |
| Unexpected missing companion | Verify the save completed and the complete file set was copied |
| Sidecar fails validation | Reunite the correct original files; preserve the mismatched copies for diagnosis |
| Fluorescence appears repeated | Inspect the independent frames CSV, not repeated held values |
| Cannot reprocess broadband | Confirm that a versioned extracellular session, not a legacy CSV, was saved |
| Unexpected rate or timing | Inspect units, model timebase, gaps, trigger definition and analysis window |

## What to read next

- [Common workflows](common-workflows.md) — plan controlled experiments.
- [Data analysis](../data-analysis/index.md) — choose the appropriate analysis pathway.
- [Spike detection](../data-analysis/spike-detection.md) and [Python quickstart](../data-analysis/python-quickstart.md) — work with electrophysiology recordings.
- [Troubleshooting](../quickstart/troubleshooting.md) — resolve source or application problems.

## Implementation references

Source baseline: [GUI source at b8657ae](https://github.com/OpenSourceNeuro/Spikeling/tree/b8657ae6f069321f6cc683c34aa8d6272b151798/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui). Relevant files: `widgets/recording.py`, `recording_metadata.py`, `features/neuron_interface/scope.py`, `features/emulator/scope.py`, `features/imaging/scope.py`, `features/extracellular/recording_schema.py`, `session_writer.py`, `recording_controller.py` and `recording_page.py`. Verify these behaviours again against the release used in a practical.
