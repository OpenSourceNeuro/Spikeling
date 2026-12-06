# Features

This reference describes the desktop feature implementations and their integration points. The audited development snapshot is [`d0414d92`](https://github.com/OpenSourceNeuro/Spikeling/tree/d0414d929ed159027a60d3016fe23f8c4a1a94f5). Source support is not a guarantee of release availability, hardware compatibility or scientific validation. See [GUI overview](index.md), [Installation](install.md) and the [user guide](../user-guide/index.md) for entry points.

## Real-time plotting

### Neuron Interface and Emulator

The two environments expose related experimental workflows but run different backends. The Neuron Interface configures and observes a physical board; the Emulator integrates a numerical model in Python. The firmware remains authoritative for board state. A displayed GUI control is not proof of an accepted board command, and a visible trace is not proof of lossless acquisition.

| Layer | Neuron Interface | Emulator |
| --- | --- | --- |
| Feature entry | `features/neuron_interface/page.py` | `features/emulator/page.py` |
| Controls | `Spikeling` methods and shared `SliderBinding` | `EmulatorControls` |
| Scope | `SpikelingGraph` | Functions in `features/emulator/scope.py` |
| Numerical integration | Firmware | `features/emulator/models.py` |
| Time source | Received samples and requested firmware cadence | Elapsed wall time and fixed model steps |
| Inputs | Physical controls, ADC and TTL, host commands | Soma and two independently configurable auxiliary model neurons |
| Data export | Recorded received samples and metadata | Locally generated samples and metadata |

Source references: [Neuron Interface](https://github.com/OpenSourceNeuro/Spikeling/tree/d0414d929ed159027a60d3016fe23f8c4a1a94f5/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/features/neuron_interface), [Emulator](https://github.com/OpenSourceNeuro/Spikeling/tree/d0414d929ed159027a60d3016fe23f8c4a1a94f5/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/features/emulator), [firmware modes](../firmware/modes-and-features.md).

### Hardware acquisition path

`SpikelingGraph` owns the connection-supervision workflow and the hardware scope's recording state. The shared `SerialPortManager` decodes the wire stream; it distributes scientific samples and status replies separately. The scope checks for eight finite numerical values, appends each channel to its display buffer and, when recording, appends the sample to the recording storage. Optional applied command voltage is separate from the eight-channel vector. Plot refresh uses a Qt timer and does not create additional scientific observations.

```mermaid
flowchart TD
  A[Physical Spikeling] --> B[Shared serial manager]
  B --> C[Scientific sample signal]
  B --> D[Status signals]
  C --> E[SpikelingGraph]
  E --> F[Rolling display buffers]
  E --> G[Recording storage]
  E --> H[Custom stimulus advancement]
  D --> I[Board state reconciliation]
  I --> J[GUI controls and readouts]
  J -->|Explicit host commands| B
  C --> K[Other enabled hardware consumers]
```

The diagram is conceptual: the serial manager also exposes a separate eight-value data signal for consumers that do not use the appended VC command. Hardware discovery, framing, status layouts and connection recovery are specified in the [serial protocol reference](../firmware/serial-protocol.md). The host does not acquire a board boot identifier, sample sequence number or device timestamp from ordinary scientific frames.

| Neuron Interface source | Responsibility |
| --- | --- |
| `page.py` | Page navigation, serial command bindings, neuron selection and `CustomStimulusController` |
| `scope.py` | Connection lifecycle, received samples, plotting, recording and polling coordination |
| `operating_reconciliation.py` | Reconcile observed operating settings |
| `override_reconciliation.py` | Reconcile numerical values and ownership for supported control bindings |
| `physical_readouts.py` | Presentation of observed physical/default control values |
| `acquisition_monitor.py` | Solicited diagnostics and recording-boundary observations |
| `short_term_plasticity.py` | STP configuration and shared parameter dialog |
| `probabilistic_release.py` | Release configuration dialog |

Status polling is observational. Distinguish device-reported configuration from a pending GUI write, physical/default ownership from host ownership, and an unavailable reply from an observed zero. The [firmware configuration](../firmware/configuration.md) documents the wire domains and ownership semantics; the GUI communication lifecycle will be developed further in this section's developer and performance references.

### Emulator execution path

`EmulatorControls` manages the selected soma and auxiliary models, controls and waveform playback. `EmulatorPlot`, `SetInitParameters`, `UpdatePlot` and `GetData` in `scope.py` coordinate a local model session. Start creates fresh numerical state: soma voltage at its selected reference, recovery `u = b*v`, auxiliary state, two synapses, intrinsic pharmacology and voltage-clamp objects. It also creates a NumPy random generator and resets the fractional step scheduler. Release seeding is separate from the default noise generator; a new session is not necessarily a reproducible noise trace.

On each nominal GUI update, `UpdatePlot` measures elapsed wall time (with an upper cap), calculates the number of fixed 0.1 ms integration steps, snapshots the controls, synchronises model settings and creates a block of Gaussian noise for the soma and both auxiliary neurons. Each call to `GetData` advances one model step. The scope publishes local observations, updates recording storage and forwards batches to enabled imaging or extracellular consumers whose source is the emulator. Plot redraw and numerical integration cadence are distinct.

```mermaid
flowchart TD
  A[Elapsed wall time and speed factor] --> B[Fractional step scheduler]
  C[EmulatorControls snapshot] --> D[Model step loop]
  B --> D
  E[Gaussian noise block] --> D
  D --> F[Two auxiliary neurons and synapses]
  F --> G[Soma CC or VC]
  G --> H[Display and recording]
  G --> I[Enabled imaging and extracellular consumers]
```

The soma supports conventional Izhikevich CC, pharmacological intrinsic dynamics and a local voltage-clamp model. Auxiliary neurons generate simulated presynaptic activity and do not require a separate physical board. Virtual current and light pathways represent experiment inputs, not electrical or optical measurements. The emulator's ordinary eight-value vector uses the shared conceptual channel order; additional native event information can be passed internally and is not part of the ordinary hardware wire format.

### Shared speed model

[`speed_model.py`](https://github.com/OpenSourceNeuro/Spikeling/blob/d0414d929ed159027a60d3016fe23f8c4a1a94f5/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/speed_model.py) defines speed as simulated milliseconds per wall-clock millisecond. Both environments start at factor 0.05. Hardware sends `DT` in microseconds; the emulator schedules fixed integration steps against elapsed wall time. The nominal emulator GUI timer is 50 ms.

| Hardware factor | Requested period (us) |
| ---: | ---: |
| 0.005 | 20000 |
| 0.01 | 10000 |
| 0.025 | 4000 |
| 0.05 | 2000 |
| 0.1 | 1000 |
| 0.2 | 500 |

The emulator ladder instead contains 0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1 and 2. Do not copy raw slider indices between the two environments beyond the common rungs. The V3 firmware accepts a 200 us minimum period; that does not make factor 0.5 a supported board-slider setting. Neither requested speed nor nominal timer interval is a measurement of realised throughput. At factor 0.005, a nominal 50 ms emulator update owes 2.5 steps; the scheduler carries fractional steps rather than systematically truncating them.

## Controls and presets

### Shared configuration

| Shared module | Responsibility |
| --- | --- |
| `neuron_presets.py` | Built-in Izhikevich parameter sets |
| `neuron_csv.py` | Read custom neuron CSV and preflight board-specific domains |
| `stimulus_schedule.py` | Stimulus schedule parsing and recording annotations |
| `widgets/sliders.py` | Styled controls and binding infrastructure |
| `features/neuron_interface/short_term_plasticity.py` | Shared STP presets and parameter editing |
| `features/neuron_interface/probabilistic_release.py` | Shared release settings dialog |

[`neuron_csv.py`](https://github.com/OpenSourceNeuro/Spikeling/blob/d0414d929ed159027a60d3016fe23f8c4a1a94f5/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/neuron_csv.py) reads the first nonempty parameter row, requires one of each expected column, handles whitespace variations in headers and rejects missing, nonnumeric or nonfinite values. It retains backward-compatible generic reading for emulator imports. The separate `validate_board_neuron` checks the complete eleven-value preset against V3 command domains before serial transmission. In particular, gain values are percentages, and stored synaptic decay is a retention fraction rather than the thousandths used in the wire command. Do not interpret the legacy decay column label as a time constant. Refer to [Configuration](../firmware/configuration.md) for conversions. A readable emulator CSV is not necessarily a valid hardware preset.

### Hardware custom stimulus playback

`CustomStimulusController` in the Neuron Interface loads a stimulus, checks that the board is connected and that the loop count is valid (1 to 1000000), and requires VC for voltage protocols. During playback it sends changed intensity values as `SC1` integer commands or changed voltage values as `VCMD` with two decimal places. Intensity playback requests `TR` at loop onset and progresses with accepted incoming packets. The board conditions the physical intensity waveform; it must be routed through a compatible physical input to affect the neuron. A voltage protocol instead uses direct VC commands.

For voltage protocols the controller waits for reported applied command voltage within 0.005 mV of the last sent value, with a 1000 ms timeout. This is command-value correlation, not an acknowledgement sequence, solver-settling test or proof of host sample continuity. Repeated equal values are not resent. A host-paced waveform can be affected by scheduling, transport and missing samples; do not treat it as equivalent to a board-local timed `VSTEP` protocol. Normal competing controls are locked during playback. The corrected host lifecycle distinguishes restoring GUI controls, requesting board restoration and verifying board output; these are not equivalent. Review disconnection and restoration behaviour before making changes.

### Emulator controls

The emulator uses local bindings rather than serial commands. It provides independent soma and auxiliary-neuron parameter selection, synaptic gains and retention, virtual current/light stimulation, noise, STP and pharmacology controls. The model-step path applies an intensity threshold of 5 percent and a virtual DAC/ADC deadband conversion for current stimulation. Custom waveform playback is consumed by numerical steps, not incoming USB packets. See [Emulator mode](../user-guide/emulator-mode.md) and [stimulus recipes](../experiments/stimulus-recipes.md).

### Backend parity audit

The current Python implementation is not a line-by-line port of the newer V3 numerical firmware. Shared captions and settings must not be used as evidence of equal trajectories or event semantics. The following differences are source-level findings, not measured error rates.

| Mechanism | Current V3 | Current emulator | Consequence |
| --- | --- | --- | --- |
| Conventional CC spike flag | Explicit pre-reset threshold event | Explicit pre-reset event after `9c70f14` | Event semantics reconciled; complete numerical and physical-output parity is not established |
| Synaptic event handling | Atomic GPIO count batches | One event per spike-producing model tick after `9c70f14` | Consecutive virtual events remain distinct; multiple physical edges per receiving tick have no direct emulator equivalent |
| Receptor representation | Explicit current/conductance selection and receptor mapping | Current-like return when NMDA is off; conductance-based return when on | Enabling NMDA changes more than the NMDA component; do not assume matching receptor mode |
| Presynaptic CaV release | Configurable N-type fraction per synapse and independent controls | Release calculation uses `(1 - 0.35 * block[7])**3` | Same drug concentration does not guarantee same release efficiency when firmware settings differ |
| VC | Configurable access/ideal solver with acceptance checks | Separate Python access-clamp calculation | Compare only matching supported circuit settings; solver parity is not established |
| Noise | Independent firmware Gaussian sampler | NumPy normal draws for three cells | Equal sigma means a statistical comparison, not identical random sequences |

Sources: [emulator models](https://github.com/OpenSourceNeuro/Spikeling/blob/d0414d929ed159027a60d3016fe23f8c4a1a94f5/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/features/emulator/models.py), [current-clamp firmware](https://github.com/OpenSourceNeuro/Spikeling/blob/d0414d929ed159027a60d3016fe23f8c4a1a94f5/Firmware/Spikeling_V3/CurrentClamp_functions.h), [spike I/O](https://github.com/OpenSourceNeuro/Spikeling/blob/d0414d929ed159027a60d3016fe23f8c4a1a94f5/Firmware/Spikeling_V3/SpikeIO_functions.h) and [pharmacology](https://github.com/OpenSourceNeuro/Spikeling/blob/d0414d929ed159027a60d3016fe23f8c4a1a94f5/Firmware/Spikeling_V3/Pharmacology_functions.h).

For example, with reset voltage -65 mV, an integrated voltage
at or above +30 mV triggers a numerical reset to -65 mV.
The historical emulator evaluated its event flag after that
reset and could return false. The FA6 correction captures
the event before reset and updates the downstream virtual
synapse path. Dedicated tests cover reset boundaries,
consecutive events, firmware-kernel comparison, recording
and imaging event propagation.

The source references above describe the historical audit
baseline; the corrected emulator is identified by `9c70f14`.
The correction does not establish complete parity for
pharmacology, stochastic release, noise, clamp solvers or
extracellular waveform generation.

### Proposed Neuron Interface and Emulator regression checks

These checks are a proposed acceptance matrix, not executed results. Keep software-only tests separate from board acceptance.

| ID | Check | Evidence to retain |
| --- | --- | --- |
| C1-01 | Manual hardware connection and repeated disconnect | Connection state and port release |
| C1-02 | One valid received sample enters scope/recording once | Synthetic decoder/recording test with known rows |
| C1-03 | Board CSV preflight rejects one invalid field before writes | Mock serial transcript and unchanged controls |
| C1-04 | Hardware intensity and voltage playback | Command transcript, loop markers, applied command and recording |
| C1-05 | Fractional emulator scheduling and speed ladder | Deterministic step budgets and expected indices |
| C1-06 | Explicit reset and consecutive spike events | FA6 targeted kernel/event regression passed; broader backend parity remains outstanding |
| C1-07 | Synaptic STP and release across consecutive events | Event counts, state transitions and seeded statistics |
| C1-08 | CC/VC transitions with matched inputs | Backend-specific model/solver tests and physical traces |
| C1-09 | Downstream source selection | Hardware/emulator acquisition isolation and native events |
| C1-10 | Record and stop/disconnect/close | Saved rows, metadata and failure-recovery behaviour |

## Recording and export

Recording is a separate lifecycle from plotting and model execution. The four acquisition environments share conventions and some controls, but use modality-specific persistence and provenance. The recording implementation was reviewed at [`7c4507b8`](https://github.com/OpenSourceNeuro/Spikeling/tree/7c4507b8b780d0c1ae152250289fa007e9adf08a); the intervening V2 hardware-mapping commit does not change the desktop source. See [Recording and export](../user-guide/recording-and-export.md), [CSV format](../data-analysis/csv-format.md) and [firmware serial protocol](../firmware/serial-protocol.md). The detailed analysis algorithms remain in the data-analysis reference.

### Shared controls and portable destinations

| Source | Responsibility |
| --- | --- |
| `paths.py` | Portable `Data/Recordings` beside the source entry point or frozen executable |
| `widgets/recording.py` | Folder display and open action, portable filename validation, writability probe, replacement confirmation and button styling |
| `recording_metadata.py` | Board/emulator schema 1 metadata, settings timeline, SHA-256 association and staged pair export |
| `stimulus_schedule.py` | Optional scheduled event columns aligned to captured sample rows |
| Feature scopes and controllers | Capture readiness, buffering, mode boundaries, format-specific save and retry |
| `main_window.py` | Coordinated recording finalisation on window close |

Source references: [recording controls](https://github.com/OpenSourceNeuro/Spikeling/blob/7c4507b8b780d0c1ae152250289fa007e9adf08a/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/widgets/recording.py), [metadata](https://github.com/OpenSourceNeuro/Spikeling/blob/7c4507b8b780d0c1ae152250289fa007e9adf08a/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/recording_metadata.py), [main window](https://github.com/OpenSourceNeuro/Spikeling/blob/7c4507b8b780d0c1ae152250289fa007e9adf08a/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/main_window.py).

The shared CSV destination helper strips an optional `.csv` extension, rejects empty names, path separators, invalid Windows filename characters, reserved device names and trailing dots/spaces after normalisation. It creates the portable folder if needed and checks that a temporary file can be created there. The folder control opens the file manager, not an arbitrary destination picker; keep the application in a writable location. A successful initial writability check does not reserve disk space, exclude concurrent writers or guarantee a successful final save. The board confirms an existing CSV, and the emulator uses `prepare_recording` without an explicit sidecar suffix. Imaging passes both sidecar suffixes. A metadata-only collision is not covered by the current board/emulator confirmation checks; review this separately. Never test these paths using valuable recordings.

### Recording contracts

| Environment | Output | Capture and timebase |
| --- | --- | --- |
| Neuron Interface | `name.csv` + `name.metadata.json` (schema 1) | Received valid samples; nominal 0.1 ms sample index, not device timestamps |
| Emulator | Same pair and schema | Executed model steps, 0.1 ms |
| Imaging | `name.csv`, `name_frames.csv`, `name_meta.json` (schema 2) | Neuronal/calcium samples and a distinct camera frame grid |
| Extracellular session | `name.spikeling/` (schema 1.0) | Aligned acquisition blocks and accepted sample spans, with clock provenance |
| Extracellular legacy | CSV and metadata sidecar | Processed contacts and sample-aligned observations; not a substitute for saved broadband |

Do not infer identical provenance from identical column names. A visible waveform or matching checksum is not proof of acquisition continuity, numerical equivalence or biological validity. Keep all companion files together and save derived analyses separately.

### Board and emulator recording lifecycle

The hardware scope requires an open serial port and validated CONNECTED state. It rechecks readiness after the destination dialog because modal dialogs can process events. It records each valid eight-channel sample once, with optional applied command voltage and scheduled intensity/voltage steps. The row axis is generated from accepted row count, so unknown losses cannot be located from that axis alone. CC current uses legacy model units (a.u.); VC current is labelled nA for the supported model. A change in the recorded clamp mode or membrane model ends the capture. The emulator requires a running local model and records its own samples, command current or voltage, presynaptic rising-edge flags and optional scheduled intensity steps. Those event flags inherit the emulator event semantics discussed above; they are not independent measurements.

`RecordingMetadata.observe` stores changed settings at sample indices, replacing an entry if multiple updates target the same index and dropping entries beyond the captured sample count. Metadata includes source, start UTC, clamp mode, sample interval, timebase kind, settings provenance, optional channel descriptions and CSV SHA-256. Board settings are GUI observations sampled every 250 ms, with board application unverified; emulator settings refer to applied local sample-boundary state. A settings timeline is not a full simulator checkpoint or guaranteed reproducible RNG state.

The board's `AcquisitionMonitor` requests BDG at recording start and, when ready, at a normal explicit stop. Capture freezes before waiting for a stop reply. Forced stops save immediately or cancel a pending diagnostic request. Missing diagnostics remain unavailable, not zero. Counter differences require received snapshots in the same connection generation and valid nondecreasing, nonsaturated counters; metadata explicitly labels the same-boot assumption unverified and the boundary alignment approximate. `continuity_verified` remains false even for zero differences. See the [serial protocol](../firmware/serial-protocol.md) for individual counter semantics and [troubleshooting](../firmware/troubleshooting.md) for interpretation.

`write_recording` stages both files, flushes and fsyncs them, hashes the staged CSV, removes the previous sidecar to a temporary backup, then replaces CSV and sidecar sequentially. If CSV publication fails it attempts to restore the prior sidecar. A failure at the final sidecar replacement can leave the new CSV without metadata; the two-file operation is not an atomic transaction. The loader tolerates absent metadata and ignores unreadable, unsupported, mismatched or incomplete metadata with an appropriate warning where applicable. A legacy-readable CSV after a failed sidecar write is not a successfully completed pair. Failed saves retain the captured samples in memory; retry before quitting. Empty recordings do not create an ordinary recording file.

### Imaging capture and publication

`ImagingGraph` drains pre-start hardware backlog, then captures model samples and frame observations separately. Sample rows carry held fluorescence values only after a frame has been recorded, with explicit frame indices/time; frame rows retain their source sample index/time and observed fluorescence and normalised values. Calcium event flags represent the events actually used by the forward model, not an independent recording of biological spikes. Metadata records source, clock kinds, event provenance, indicator settings, initial normalisation, timing interruptions, transport pauses, counts and both CSV hashes. Parameter metadata at capture start must not be interpreted as a full per-sample parameter history.

Stopping normally drains queued hardware packets before freezing capture. A clamp-mode boundary ends the recording; interruptions can reset model state and leave explicit timing evidence. The export stages all three files in a temporary directory, copies previous outputs as backups, replaces the two CSV files and publishes metadata last. On replacement failure it attempts to roll back already published files. This is best-effort rollback, not a crash-atomic multi-file commit; rollback itself can fail. The loader checks schema, counts, timing and cross-references, and validates declared hashes. A failed save keeps the sample/frame buffers for retry. Keep the complete three-file acquisition together.

### Extracellular session capture and publication

`SessionRecordingController` creates a capture identity within an existing acquisition, preserving initial filter/detector context, and offers aligned blocks or discontinuities to `SessionWriter`. The versioned session path records synthetic broadband before reference/filter, processed contacts, neuronal observations, model time and typed events (optional native truth kept separate). It also preserves acquisition identities, settings epochs, segments and boundaries. It does not record a direct biological extracellular signal.

```mermaid
flowchart TD
  A[Source ready and destination chosen] --> B[Armed capture]
  B --> C[Aligned acquisition blocks]
  C --> D[Bounded writer queue]
  D --> E[Partial session and committed chunks]
  C --> F[Live plots]
  E --> G[Stop and drain accepted queue]
  G --> H[Validate session]
  H --> I[Publish final directory]
  D --> J[Writer failure]
  H --> J
  J --> K[Preserve available committed prefix]
```

The writer uses a background thread, default queue of 16 blocks and chunk target of 4096 rows (format maximum 8192 rows per block/chunk). Queue exhaustion, incompatible spans, or storage errors fail the capture instead of silently reporting a complete session. Accepted rows and durably committed rows are different counters; the latter can lag. The worker drains accepted work on normal finalisation, verifies the partial session with `SessionReader`, updates the manifest and publishes the directory through a no-overwrite rename on supported filesystems. A directory-sync warning after publication is distinct from failure to publish. A failed session can preserve an inspectable committed prefix in a partial directory; recovery is subject to reader validation and available files, not a promise that every offered row survives. The legacy CSV path instead buffers processed rows in memory, verifies staged outputs, checks destination identity and attempts rollback on replacement failure. Use the session path for offline reprocessing of broadband.

Source references: [extracellular recording controller](https://github.com/OpenSourceNeuro/Spikeling/blob/7c4507b8b780d0c1ae152250289fa007e9adf08a/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/features/extracellular/recording_controller.py), [session writer](https://github.com/OpenSourceNeuro/Spikeling/blob/7c4507b8b780d0c1ae152250289fa007e9adf08a/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/features/extracellular/session_writer.py).

### Integration and shutdown coordination

`MainWindow.closeEvent` first lets the extracellular session controller defer closing while finalisation is active. The Qt timer polls the worker; successful completion schedules another close attempt, whereas failure returns the user to the extracellular page. The remaining shutdown order is extracellular legacy capture, imaging, emulator, then board capture. A failed synchronous save vetoes close; an active custom voltage protocol is stopped before the final base-class close. This is coordinated normal window closure, not recovery from process termination, power loss or a crash. Other captures may remain active while an asynchronous extracellular save is finishing. Explicit supervisor/timer teardown should be verified separately.

| State or condition | Expected action |
| --- | --- |
| No source ready | Refuse capture and show the source status |
| Active capture | Append scientific samples/blocks independently of redraw |
| Normal Stop | Freeze capture, finish modality-specific save and expose result |
| Disconnect or source boundary | Finalise or segment according to the modality contract; do not silently concatenate incompatible timebases |
| CSV save failed | Retain in-memory samples and expose Retry save; keep the application open |
| Session save in progress | Keep the event loop alive and defer shutdown |
| Session failure | Report failure and available committed prefix; inspect recovery separately |

### Proposed recording regression checks and maintenance

The following checks are proposed acceptance criteria, not newly executed tests. Use disposable files, induced failures and known synthetic data before testing physical devices.

| ID | Check | Evidence to retain |
| --- | --- | --- |
| C5-01 | Reject invalid or reserved filenames; test read-only destination | Error and unchanged destination |
| C5-02 | Refuse capture without a ready source; disconnect during confirmation | No unexpected capture or overwritten file |
| C5-03 | Save board and emulator captures with known row counts and command/event markers | Exact rows, timebase and channel metadata |
| C5-04 | Change settings during capture and change clamp/model | Settings indices, capture boundary and provenance |
| C5-05 | BDG success, timeout and forced stop | Availability, generation and continuity fields |
| C5-06 | Fail CSV or sidecar publication and retry | Prior/new file hashes, retained samples and warning |
| C5-07 | Save imaging at lower frame rate and interrupt source timing | Sample/frame cross-references, gaps and hashes |
| C5-08 | Fail each imaging replacement in turn | Rollback result and retained samples |
| C5-09 | Exhaust extracellular writer queue or inject disk failure | Failed status, accepted/committed counts, recoverable prefix |
| C5-10 | Attempt session publication over existing destination | Original session untouched, failure reported |
| C5-11 | Stop or close with all acquisition environments active | Finalisation order, deferred close and retry behaviour |
| C5-12 | Open completed outputs in the matching analysis loaders | Validation, provenance and source files unchanged |

Recommended maintenance: include metadata-only destination collisions in confirmation, standardise finalisation state and error vocabulary, evaluate bounded streaming for long memory-backed captures and improve crash/rollback recovery where needed. Keep format-specific writers and loaders; sharing a lifecycle interface is more appropriate than forcing all observations into one schema. Do not silently change existing scientific file contracts. Further investigation of scheduling, worker responsiveness and memory growth belongs in the performance audit; detailed file-format analysis and scientific validation belong in D6.

## Imaging simulation integration

The Imaging and Extracellular controllers can consume the hardware stream or batches from the emulator, subject to their own source selection and acquisition state. Emulator batches can carry native event flags and, for extracellular simulation, model ticks and source settings. Hardware samples do not carry the same native-event or tick information. These are simulated measurement environments, not direct acquisition of biological fluorescence or extracellular potentials.

The measurement controllers were reviewed at [`0c755859`](https://github.com/OpenSourceNeuro/Spikeling/tree/0c755859b0586021c867103248734d195505b579). The intervening commits from the earlier Neuron Interface and Emulator source revision modify firmware targets and documentation, not the GUI implementation. The earlier GUI source references therefore remain valid. Subsequent original V2 H7 functional acceptance and the separate V2.5 M2.5 acquisition acceptance are recorded in [Firmware overview](../firmware/index.md). Windows RC3 passed the reported manual imaging, extracellular, recording and analysis checks and the full automated suite (357 passed, 5 skipped, 114 subtests passed). These results do not establish numerical equivalence, every historical board revision or native Linux/macOS compatibility.

### Imaging simulation: controllers and source selection

| Source module | Responsibility |
| --- | --- |
| `imaging/page.py` | Feature page and interaction wiring |
| `imaging/scope.py` | Source lifecycle, model advancement, plotting and recording (`ImagingGraph`) |
| `imaging/controls.py` | Slider scaling, parameter bindings and preset application |
| `imaging/presets.py` | Indicator parameter catalogue (`GECI`) |
| `imaging/geci_parameter_panel.py` | Indicator-specific parameter interface |
| `imaging/protein_hover.py`, `structures.py` | Indicator artwork and structural preview support |
| `imaging/i18n.py` | Feature translation helpers |

Source: [imaging package](https://github.com/OpenSourceNeuro/Spikeling/tree/0c755859b0586021c867103248734d195505b579/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/features/imaging). For the user workflow, see [Fluorescence imaging simulation](../user-guide/fluorescence-imaging-sim.md).

The controller accepts three neuronal voltage observations, stimulus and trigger. Its source is independently selected as physical Spikeling, emulator or none. It subscribes to the shared serial manager rather than opening another port. Hardware samples are queued and processed in batches (at most 5000 packets per normal receive-timer iteration); emulator batches are delivered directly to the enabled consumer. An explicit drain may process a larger backlog. Each valid input advances the imaging model separately from plot redraw.

### Imaging forward model and frame scheduling

```mermaid
flowchart TD
  A[Hardware sample queue] --> C[Decode and timing checks]
  B[Emulator samples and optional flags] --> C
  C --> D[Select events and apply clamp gate]
  D --> E[Calcium state per neuron]
  E --> F[Indicator state per neuron]
  F --> G[Frame scheduler and optical observation]
  G --> H[Fluorescence and delta F over F0]
  E --> I[Sample records]
  H --> J[Frame records and display]
```

`_update_model` advances calcium, indicator state and bleaching on accepted neuronal samples. When supplied, emulator event flags drive calcium directly; otherwise the controller infers upward Vm crossings at -20 mV with a 3 ms refractory interval. Soma events are suppressed when the source reports a clamped soma. A first input or a discontinuity primes previous Vm, avoiding an artificial threshold crossing caused by initialisation. Native flags are suppressed at an interruption boundary. Hardware telemetry does not carry native event flags, and an inferred event is not a recorded TTL edge. The limitations described in the backend parity audit above apply to these source-provided flags.

The calcium kernel maintains two states for each neuron. In the following equations, A is the configured event amplitude in micromolar, not the maximum of the resulting transient:

```text
tau_dr = tau_d * tau_r / (tau_d + tau_r)
x_d  = x_d  * exp(-dt / tau_d)  + A * event
x_dr = x_dr * exp(-dt / tau_dr) + A * event
Ca   = max(0, C_baseline + x_d - x_dr + noise)
```

Both states receive the same increment at an event; the subsequent difference produces the rising and decaying transient. Optional calcium noise is scaled by sqrt(dt in seconds) in this implementation. Indicator dynamics include Hill or sigmoid equilibrium mapping, optional relaxation and an optional kinetic binding model with an Euler update in seconds and bound-fraction clipping. Optical observation supports a linear or saturating mapping, laser/PMT/fluorescence gain, an additive offset, optical gain bleaching and noise. These are teaching-model parameters rather than measured optical calibration. The displayed normalised fluorescence uses the model's baseline reference, not necessarily a rolling experimental baseline estimate.

The model advances at a nominal 0.1 ms per received hardware sample (10 kHz model sampling); an emulator timestamp, when supplied, provides the local source interval. The requested fluorescence frame rate is separate from neuronal sampling and redraw cadence. At the model rate one optical frame is generated per model sample. At lower rates the next scheduled frame is produced when an accepted sample reaches the frame time; the actual state is evaluated at that source sample, not interpolated to a continuously integrated camera exposure. Scheduled frame time and source sample time are distinct. A 10 kHz model frame rate is not a measured physical camera rate or USB throughput.

### Imaging timing interruptions and export

The controller distinguishes locally discarded hardware packets, changes of clock provenance, emulator clock reset and large emulator timestamp gaps. It marks interruptions, resets the calcium/indicator model, primes Vm, and advances the lower-rate frame schedule past skipped deadlines. A host delivery pause is recorded separately: it need not represent lost model samples. The ordinary hardware stream lacks exact device timestamps or sequence numbers, so upstream loss cannot be inferred exactly from its nominal model grid. Clamp changes stop an active recording. A detected gap can reset bleaching as well as the calcium state; avoid interpreting the resulting trace as continuous biology.

Imaging recordings use a sample CSV, a companion `_frames.csv` and `_meta.json`. The sample table includes model time, stimulus, trigger, three Vm values, three calcium values, fluorescence values, frame index/time and calcium-driving event fields. The frame table records frame index/time, nearest sample index, fluorescence, source sample time and normalised fluorescence. Keep the companion files together and check the timing-interruption and source metadata. Detailed analysis and schema validation belong to D6.

### Extracellular simulation: components

| Source module | Responsibility |
| --- | --- |
| `extracellular/page.py` | Controls and scope-page interaction |
| `extracellular/scope.py` | Source intake, synthetic broadband generation, live processing and detection |
| `extracellular/input_adapters.py` | Validate input rows and establish clock provenance |
| `extracellular/acquisition.py` | Acquisition, sample-span, epoch, stream and event identities |
| `extracellular/tetrode_window.py`, `geometry_view.py` | Geometry interaction and presentation |
| `extracellular/recording_controller.py` | Session recording lifecycle |
| `extracellular/recording_schema.py`, `session_writer.py`, `session_reader.py` | Portable versioned sessions |
| `extracellular/offline_processing.py`, `offline_detection.py` | Reprocessing and event detection |
| `extracellular/analysis_page.py`, `recording_page.py` | Offline analysis and recording inspection |
| `extracellular/spatial_bank.py` | Validated spatial waveform bank loader/evaluator; not a claim of live scope integration |

Source: [extracellular package](https://github.com/OpenSourceNeuro/Spikeling/tree/0c755859b0586021c867103248734d195505b579/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/features/extracellular).

### Extracellular acquisition identities and clocks

`InputAdapter` separates local reception evidence from simulated model time. Hardware rows contain eight finite values. A receive ordinal and host monotonic timestamp are assigned at enqueue, not at device acquisition. Missing local ordinals, invalid rows and host stalls (over 1 second in this scope) produce discontinuity records; a host stall alone does not establish missing model ticks. Emulator rows contain nine values including model time; optional integer model ticks and three aligned binary flags are checked. Timestamp-derived ticks use a 0.001 ms tolerance to the 0.1 ms grid. Identical duplicate rows are ignored, conflicting duplicates rejected and reversed clocks or missing steps reported.

`Acquisition`, `SampleSpan`, `Epoch` and `Discontinuity` retain separate identifiers for source sessions, accepted row indices, model ticks, segments, configuration epochs and host receipt evidence. The three clock labels are `nominal_model_upstream_unknown`, `emulator_model_tick` and `emulator_timestamp_derived_tick`. The hardware ordinal is not a device sample sequence. Each published block aligns neuronal observations, synthetic broadband, processed contact traces and typed events to the same span. Arrays are shape-checked and marked read-only when published.

### Synthetic extracellular processing pipeline

```mermaid
flowchart TD
  A[Validated neuronal input block] --> B[Infer waveform launches from Vm]
  B --> C[Template or gated voltage derivative]
  C --> D[Distance based projection to four contacts]
  D --> E[Contact noise shared noise and hum]
  E --> F[Synthetic broadband before reference]
  F --> G[Optional common average reference]
  G --> H[Optional causal bandpass]
  H --> I[Contact threshold crossings]
  I --> J[Grouped detections]
  A --> K[Native model event records when available]
  B --> L[Waveform launch event records]
  F --> M[Versioned session]
  H --> M
  J --> M
  K --> M
  L --> M
```

The live scope implements template and `dvdt` source modes. For each of three neurons, the synthetic source is projected onto four contacts E1-E4 through a cached distance-dependent gain matrix. The nominal reference distance is 25 micrometres, minimum modelled separation 5 micrometres and default exponent 1.2; source-specific relative gains and clipping bound the projection. Independent contact noise, shared noise and optional 50 Hz hum are added before referencing. The hum option can use unequal contact gains. These synthetic signals are in microvolts and are not electrical recordings from the board's analogue outputs.

Common average reference (CAR) subtracts each row's four-contact mean. It can remove a shared component but also suppress spatially similar neural contributions. The causal bandpass uses persistent filter state; available presets include 300-3000 Hz, 100-4750 Hz, 1-300 Hz and bypass on the nominal 10 kHz model grid. Downward threshold crossings use contact-specific refractory bookkeeping, followed by grouping within an anchored 0.4 ms window. Filter warm-up rows suppress detection. The grouped event is not automatically a sorted neuronal unit or a true biological spike.

### Event provenance and recording boundaries

A particularly important distinction is that the current live scope generates synthetic waveforms from **inferred Vm threshold crossings even when native emulator flags are available**. It records both `native_model_spike` (when supplied and available for that channel) and `waveform_launch` separately. Trigger transitions, individual contact crossings and grouped detections are separate event kinds. Do not equate any two of these event series without verifying their relationship. Legacy ground-truth labels in the scope refer to waveform launches, not independent evidence of true model resets. The soma clamp gate suppresses inferred somatic launches.

Changes in source, synthetic signal parameters, processing, detection or pacing are represented by acquisition epochs; source discontinuities create new segments and clear display continuity. Signal-dependent and filter state are reset at a discontinuity, with noise RNG and hum phase preserved in that path. The current versioned session may retain documented segment and epoch boundaries; legacy CSV acquisition stops on incompatible changes, and clock provenance changes or reversals can stop session recording too. Do not join traces across boundaries without explicitly handling the context.

The `.spikeling` directory session format is `spikeling.extracellular` version 1.0. It records aligned synthetic pre-reference broadband, processed contacts, neuronal observations and model time as numerical arrays, with JSON metadata and JSONL events; native truth is optional. The writer uses bounded queued blocks and chunked storage (default 4096 rows per chunk, 16 queue blocks), and publishes a complete session through a same-filesystem no-overwrite directory operation. Availability of that publication primitive is platform-dependent. Preserve the entire session, not merely the processed trace, to permit independent reference, filter and detection comparisons. See [Data analysis](../data-analysis/index.md) for the analysis section.

The spatial-bank evaluator is a separate capability: it checks bank metadata, approved/provisional status and spatial queries. Its presence does not establish that the biological-reference bank is approved for redistribution or wired into the live template/dvdt scope. The current `_generate_raw_block` uses the geometric projection and synthetic source functions described above. Keep spatial bank validation and deployment separate from the live scope's current capabilities.

### Proposed simulated measurement regression checks

These are proposed checks based on source inspection, not newly executed GUI tests.

| ID | Check | Evidence to retain |
| --- | --- | --- |
| C2-01 | Independent hardware/emulator source selection | No duplicate consumption or unintended source switch |
| C2-02 | Native versus inferred imaging events, including clamped soma | Known event series and calcium-driving flags |
| C2-03 | Calcium impulse, indicator dynamics and frame schedule | Numerical traces and frame/source time pairs |
| C2-04 | Imaging queue loss, clock reset and host pause | Interruption metadata and frame gaps |
| C2-05 | Extracellular adapter rejects malformed/conflicting rows | Accepted spans and discontinuity evidence |
| C2-06 | Geometry projection, independent/shared noise and CAR | Pre-reference and processed contact arrays |
| C2-07 | Filter warm-up, crossing refractory and anchored grouping | Expected contact and group events |
| C2-08 | Native model flags versus synthetic waveform launches | Independent event kinds with provenance |
| C2-09 | Session boundaries and offline replay | Matching spans, epochs, events and preserved broadband |
| C2-10 | Save failure, disconnect and window close | Complete session or recoverable failure state |

### Maintenance observations

The two measurement controllers have different source adaptation and interruption semantics; consider sharing clock/provenance validation only after identifying intentional differences. Imaging's emulator intake pairs packets and event rows with `zip`, unlike the explicit alignment checks in the extracellular adapter; malformed mismatched batches can truncate consumption. Verify a rejection/diagnostic policy before changing it. The distinction between native event flags and inferred launches is essential when resolving the emulator parity issue. A future versioned hardware scientific frame could supply model ticks, event identities and continuity evidence, but the existing format does not. Detailed analysis algorithms, biological-reference validation and any changes to Python code remain separate tasks.

## Offline data analysis environments

The offline analysis environments were reviewed at [`2a518af`](https://github.com/OpenSourceNeuro/Spikeling/tree/2a518affe3090f612698377728df444df95199e9). The intervening commit reconciles firmware documentation with the V2 migration and does not change the GUI. The three analysis environments operate on saved recordings; they do not need a connected board or running emulator. Their input contracts, event definitions and analysis parameters are distinct. See [Data analysis](../data-analysis/index.md) for the numerical-method reference and [Recording and export](../user-guide/recording-and-export.md) for user workflows.

| Environment | Input contract | Main controller | Analysis navigation |
| --- | --- | --- | --- |
| Electrophysiology | Neuronal CSV; compatible acquisition metadata when available | `Spikeling103` in `electrophysiology_data_analysis/page.py` | Recording, Align & Average (sweeps), Compare; nested STA, timing and step-summary views |
| Imaging | Schema-2 sample CSV, frame CSV and metadata JSON | `ImagingDataAnalysisPage` | Recording, Processing, Align & Average, Transients, Inference, Compare |
| Extracellular | Versioned `.spikeling` directory session; legacy CSV for inspection | `RecordingPage` and `AnalysisPage` | Recording, Processing, Detection, Waveforms, Comparison, Spectrum |

Analysis views consume source data and settings rather than modifying the acquisition. Keep raw inputs and their associated metadata together; export derived results separately. An analysis result is conditional on the selected source, channel, interval, settings, gap policy and recording schema.

### Electrophysiology Data Analysis

Source: [electrophysiology_data_analysis](https://github.com/OpenSourceNeuro/Spikeling/tree/2a518affe3090f612698377728df444df95199e9/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/features/electrophysiology_data_analysis).

The main form is part of `UI_Spikeling`. `Spikeling103.ConfigurePage` wires the three primary navigation buttons and recording controls to methods operating on the main window. The more specialised analysis views are separate controller classes, instantiated when required. This is a mixed legacy/main-window and controller-based architecture rather than three independent application windows.

| Source module(s) | Responsibility |
| --- | --- |
| `page.py`, `recording.py` | Recording selection, validation, raw traces, spike detection and cycle alignment |
| `spike_timing.py`, `timing_view.py` | Spike-time measurements and raster/timing presentation |
| `sta.py`, `sta_view.py` | Spike-triggered stimulus analysis |
| `sweep_analysis.py`, `sweep_view.py` | Step/sweep identification, preview, inclusion, alignment and response display |
| `step_summary.py`, `step_summary_view.py` | Summarise responses by step and condition |
| `comparison.py`, `train_analysis.py`, `compare_view.py` | Condition comparisons, differences, I–V and train analysis |
| `translation.py` | Captions and translated UI messages |

The Recording page loads a CSV via `load_recording`, which identifies CC or VC headers, validates required columns and finite strictly increasing time, derives gap flags and checks associated metadata against the recording digest, row count and mode. Invalid metadata can be ignored with a warning; it must not be interpreted as verified acquisition provenance. Mixed CC/VC headers are rejected. Numeric missing values and time discontinuities require explicit treatment. Sampled Vm threshold crossings are analysis-derived events, not necessarily native numerical reset events. Presynaptic event columns, when available, are interpreted separately from voltage crossings. A gap in recorded time is evidence on the available time axis, not proof that all physical or USB losses can be counted.

Recording includes raw traces, metadata inspection and access to spike-triggered averaging. Align & Average supports repeated trigger cycles and step sweeps; Step Summary and Spike Timing are subordinate views, not additional primary navigation tabs. Cycle alignment excludes incomplete or discontinuous cycles rather than treating every trigger as a complete repetition. Sweep previews and inclusion decisions precede summary and comparison. Compare supports reference/comparison assignments, trace overlays, subtraction, difference I–V measurements, paired responses and trains. Keep the subtraction order, measurement interval and stimulus/voltage basis explicit. The optional voltage command and schedule-marker fields must not be inferred simply from a stimulus percentage if the required mapping is absent.

A change to recording or analysis settings can invalidate existing results. Use the existing invalidation mechanisms and keep controller state separate from generated widgets when adding new analyses. Do not equate an exported plot with the complete numerical result or its provenance.

### Imaging Data Analysis

Source: [imaging_data_analysis](https://github.com/OpenSourceNeuro/Spikeling/tree/2a518affe3090f612698377728df444df95199e9/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/features/imaging_data_analysis).

`ImagingDataAnalysisPage` coordinates a validated `ImagingRecording`, an optional `ProcessedImaging` result and five specialised views. Loading a new recording resets the processing, alignment, transients, inference and comparison views. The recording overview draws the three optical readouts with optional reference calcium/Vm traces; NaN separators prevent drawing across flagged gaps. This is a three-neuron time-series analysis, not a microscopy image-stack or ROI segmentation application.

| Navigation | Implementation | Responsibility |
| --- | --- | --- |
| Recording | `page.py`, `recording.py` | Validate input files, show traces and acquisition metadata |
| Processing | `processing.py`, `processing_view.py` | Background subtraction, baseline selection, optional bleaching correction and smoothing, recomputed delta F/F0 |
| Align & Average | `align.py`, `align_view.py` | Align repeated stimulus responses and aggregate on a common time basis |
| Transients | `transients.py`, `transients_view.py` | Detect and quantify fluorescence transients |
| Inference | `inference.py`, `inference_view.py` | Nonnegative sparse activity estimation with AR1/AR2 kernels and reference validation |
| Compare | `compare.py`, `compare_view.py` | Compare selected optical responses and derived measurements |

`load_imaging_recording` resolves the same acquisition from any of the sample CSV, `_frames.csv` or `_meta.json` filenames. It requires all three files and supported `schema_version` 2. Validation includes source type, sample and frame counts, declared columns, finite increasing time axes, sequential frame indices, cross-references between source samples and frames, event flags, and file hashes when declared. Do not mix sidecars between acquisitions or silently replace the camera-frame time axis with the faster model-sample axis. Keep the recorded and processed fluorescence quantities distinct, including the baseline used to calculate delta F/F0. Processing and inference settings are represented by explicit settings/result objects; the views coordinate those calculations and presentation.

Inference estimates innovations from optical traces, not directly observed membrane spikes. Optional reference validation must identify the provenance of the comparison events. The calcium-driving event fields may originate from native emulator flags or from inferred Vm crossings (see the preceding imaging simulation section). A good fit to fluorescence does not establish exact event recovery. Sparse penalties, decay/rise constants, optional temporal coarsening and matching tolerance affect interpretation. Detailed algorithms and numerical examples belong in [Fluorescence analysis](../data-analysis/fluorescence-analysis.md).

### Extracellular Data Analysis

Source: [extracellular](https://github.com/OpenSourceNeuro/Spikeling/tree/2a518affe3090f612698377728df444df95199e9/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/features/extracellular).

`RecordingPage` is a separate `QWidget` using `Ui_ExtracellularRecording`. It provides recording overview, metadata, stream/contact selection, a bounded accepted-row interval and preview. Opening a session manifest creates a `SessionReader` for its containing directory; opening a CSV creates a `LegacyRecording`. The reader is passed to `AnalysisPage`. A legacy CSV may be inspected, but full offline re-analysis is enabled only for a nonempty `SessionReader`; processed legacy traces cannot reconstruct the original pre-reference broadband.

| Navigation | Responsibility |
| --- | --- |
| Recording | Preview saved streams and inspect provenance, capture identity and available intervals |
| Processing | Configure reference and filter recipe independently of the original live processing |
| Detection | Configure threshold polarity, magnitude, refractory and event grouping |
| Waveforms | Inspect event-aligned multichannel waveform measurements |
| Comparison | Pin an analysis result and compare a new recipe or available source events |
| Spectrum | Inspect spectral measurements on the selected analysed signal |

The controller calls `offline_analysis.analyse` with an explicit `Recipe` containing `Processing`, `Detector` and `WaveformSettings`. `offline_processing.py` handles processing and valid runs; `offline_detection.py` handles detection; `waveform_analysis.py` extracts waveforms; `analysis_comparison.py` and `analysis_measurements.py` provide matching and measurements. `offline_analysis.py` combines these results, checks comparison identity and exports derived analysis. `session_reader.py` retains the recording's stream and boundary information. A spectrum or event count is conditional on the selected interval, processing, contact selection and valid segments. Do not filter across acquisition gaps or treat filter-settling rows as ordinary eligible events.

The recording inspector loads and previews asynchronously. The analysis controller queues work using a `Future`, worker thread, cancellation `Event` and a generation token; a Qt timer polls completion. A result from an invalidated generation is not delivered as current. This is important when a recording, interval or recipe changes during a long calculation. Keep GUI widget operations on the GUI thread. Preserve the reference analysis when comparing recipes and retain its capture/interval identity; source-event comparison is a separate operation that can use `native_model_spike` or `waveform_launch` only where available and eligible. Neither grouped contact detections nor waveform launches are independently measured biological spikes. Export derived results separately from source session files.

### Shared analysis design and limitations

```mermaid
flowchart TD
  A[Saved acquisition and metadata] --> B[Recording-specific loader]
  B --> C[Validated arrays clocks and events]
  C --> D[Explicit analysis settings and interval]
  D --> E[Numerical analysis]
  E --> F[Result views and measurements]
  E --> G[Derived export]
  H[Changed recording or settings] --> I[Invalidate stale results]
  I --> D
```

All three environments use Qt controllers and PyQtGraph display, but their loaders, settings and provenance models are modality-specific. Maintain scientific units and identifiers independently of translated labels. Preserve gaps, source clocks and native versus inferred events instead of normalising away these distinctions. Reuse shared widgets, appearance and path services where appropriate; do not force dissimilar recording schemas into a single loader without a defined compatibility contract. The extracellular worker-generation mechanism is a useful reference for future expensive operations, but the presence of that mechanism does not establish equivalent concurrency in the other two analysis environments. See [Data analysis](../data-analysis/index.md) for the modality-specific numerical reference. Detailed parameter ranges, quantitative algorithm benchmarks and cross-modality validation require separate review and acceptance.

### Proposed data analysis regression checks

These are proposed acceptance checks, not a report of newly executed tests.

| ID | Check | Evidence to retain |
| --- | --- | --- |
| C3-01 | Load CC and VC recordings, reject mixed headers and invalid time | Loaded mode, error and metadata warning |
| C3-02 | Align repeated cycles and steps with gaps/incomplete trials | Accepted and excluded sweeps and event indices |
| C3-03 | Compare known paired conditions and subtraction direction | Reference/comparison identity, interval and expected difference |
| C3-04 | Open a complete imaging acquisition via each supported filename | Identical sample/frame identities and counts |
| C3-05 | Reject missing or mismatched imaging sidecars | Error without stale displayed results |
| C3-06 | Process recorded fluorescence with known gaps and baseline | Recorded and derived traces, settings and gap masks |
| C3-07 | Validate inferred events against explicit reference provenance | Event matches, tolerance and exclusions |
| C3-08 | Preview a legacy extracellular CSV; disable full re-analysis | Available stages and capability gating |
| C3-09 | Compare two recipes on the same saved extracellular interval | Recipe identities, valid runs, measurements and agreement |
| C3-10 | Change analysis selection while an extracellular worker runs | Stale completion not presented or exported as current |
| C3-11 | Export each modality's derived results without changing source files | Source hashes before/after and exported settings |

## Experimental design tools

The Neuron Generator and Stimulus Generator prepare reusable CSV inputs; neither starts an acquisition or sends a protocol to the board merely by drawing a preview. The user must import the resulting file into a compatible experimental controller. The descriptions below refer to development commit [`2a518aff`](https://github.com/OpenSourceNeuro/Spikeling/tree/2a518affe3090f612698377728df444df95199e9).

### Neuron Generator

Source: [neuron_generator/page.py](https://github.com/OpenSourceNeuro/Spikeling/blob/2a518affe3090f612698377728df444df95199e9/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/features/neuron_generator/page.py), [neuron_presets.py](https://github.com/OpenSourceNeuro/Spikeling/blob/2a518affe3090f612698377728df444df95199e9/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/neuron_presets.py) and [neuron_csv.py](https://github.com/OpenSourceNeuro/Spikeling/blob/2a518affe3090f612698377728df444df95199e9/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/neuron_csv.py).

`NeuronGenerator` coordinates the main form, model selection, preview, reference comparison and CSV import/export. `EditAdvancedParameters` uses the separate `Ui_NeuronGeneratorAdvanced` dialog. `_read_inputs` and `_validated_advanced` validate numerical inputs; `_simulate` and `_measure` calculate the preview and summary independently of the live experimental scopes. The preset list contains 20 Izhikevich parameter sets with a reference voltage and identifier. The generator is a deterministic drug-free model preview, not a simulation of the board's complete input chain, photodiode, synapses or clamp circuit.

| Generator input | Accepted domain |
| --- | --- |
| `a` | 0 to 1 |
| `b` | -2 to 2 |
| `c` (mV) | -100 to 29 |
| `d` | -100 to 100 |
| Preview current (legacy model units) | -1000 to 1000 |
| Advanced gain settings (%) | -100 to 100 |
| Advanced decay/recovery/retention coefficients | 0 to 1 |

The preview has 2501 sample points from 0 to 250 ms inclusive, with 2500 integration steps of 0.1 ms. The initial state is `v = v_rest`, `u = b*v_rest`. The Euler update uses the new voltage for the recovery equation, checks finite and bounded state, renders a +30 mV peak on a reset event and otherwise floors voltage at -110 mV. Nonfinite state or magnitude above 1e6 in either integrated variable is rejected. This preview is not a general stability proof outside the chosen protocol.

| Protocol | Model-time input |
| --- | --- |
| Step | Constant amplitude from 50 to 200 ms (end exclusive) |
| Ramp | Linear ramp over the 50 to 200 ms input interval |
| Paired pulses | Two 10 ms pulses starting at 50 and 100 ms |
| Rebound | Negative absolute amplitude from 50 to 150 ms |

The measurements report the number of reset events and mean rate over the full 250 ms preview, latency from 50 ms (150 ms for rebound) to the first event at or after that time, and, for the step only when at least two interspike intervals exist, the ratio of last to first interval using spikes within 50–200 ms inclusive. These are preview-specific quantities, not necessarily steady-state firing rate or a latency confined to the active stimulus. The reference overlay is useful for comparisons under the same protocol; it is not proof of equivalence to a physical board.

### Neuron CSV contract and backend limits

The current writer exports one parameter row under the shared `NEURON_COLUMNS` header. The following is an illustrative, valid parameter file, not a captured recording:

```csv
a,b,c,d,PhotoGain (%),PhotoDecay (1/ms),PhotoRecovery (1/ms),Syn1 Gain (%),Syn1 Decay (1/ms),Syn2 Gain (%),Syn2 Decay (1/ms)
0.02,0.2,-65,6,0,0.001,0.025,0,0.995,0,0.995
```

The header spellings are historical: synaptic decay fields represent per-tick retention fractions, not continuous decay rates; the photodiode coefficients and gain conversions are described in [firmware configuration](../firmware/configuration.md). The file does **not** store the preview current, protocol, initial reference voltage, noise, STP, release, drug settings or clamp settings. Preserve those separately when reproducing an experiment. `read_neuron_csv` accepts UTF-8 with optional BOM, matches headers ignoring whitespace, requires exactly one of each required column, reads the first nonempty parameter row, and rejects missing, nonnumeric or nonfinite parameters. The generator applies its own bounds and uses -65 mV as the reference when opening a CSV. A board import uses `validate_board_neuron` before sending commands; a custom V3 `NE` command retains the board's reference voltage. The generic CSV parser does not impose the board-specific ranges on historical emulator imports. Do not equate equal CSV coefficients with identical initial state or accepted physical controls. The exact board control ownership and command conversions remain backend-specific.

`SaveNeuron` validates inputs and runs the selected preview before offering a file destination, then uses `QSaveFile` to commit the CSV; failed validation does not replace an existing file. The generator and the corrected conventional emulator both use explicit numerical reset events, although their numerical implementations have not been fully unified. A future parity review should reuse or reconcile the deterministic kernel and test event sequences, not simply compare plotted shapes.

### Stimulus Generator

Source: [stimulus_generator](https://github.com/OpenSourceNeuro/Spikeling/tree/2a518affe3090f612698377728df444df95199e9/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/features/stimulus_generator), [stimulus_schedule.py](https://github.com/OpenSourceNeuro/Spikeling/blob/2a518affe3090f612698377728df444df95199e9/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/stimulus_schedule.py).

| Module | Responsibility |
| --- | --- |
| `page.py` | Mode selection, build dispatch, preview and save actions |
| `cycle.py` | Decimal input validation, 0.1 ms sample grid, CSV frame and preview drawing |
| `intensity_steps.py` | Intensity and absolute voltage-step schedules |
| `waveforms.py` | Sine, triangle and chirp generation |
| `binary_noise.py` | Seeded two-level stimulus with a fixed hold interval |
| Shared `stimulus_schedule.py` | Step marker parsing and propagation into recordings |

The six modes are intensity steps, sine, triangle, chirp, binary noise and voltage steps. Chirp options are linear frequency sweep, logarithmic frequency sweep and fixed-frequency amplitude ramp. The generator builds one complete cycle; repetitions belong to the playback controller. Intensity levels are whole percentages in [-100, 100]; voltage commands are in [-110, 80] mV with 0.01 mV resolution. All durations use the 0.1 ms model grid. One cycle contains at most 6,000,000 samples (600 s of model time), including pre/post segments. Step count is limited to 1000. Periodic frequency must be below 5000 Hz (strictly positive for periodic waves and logarithmic chirps; a linear sweep can have one zero endpoint). The 5000 Hz limit is a numerical Nyquist bound on the generated grid, not a guarantee of DAC, LED, ADC, USB or host playback bandwidth. Periodic amplitudes are peak amplitudes, whereas chirp amplitude is peak-to-peak. Mean plus amplitude bounds are checked before rounding intensity to whole percent. Binary noise uses NumPy `default_rng(seed)` with seed 0 to 4294967295, holds a randomly selected level for an integer number of samples and truncates the final hold if necessary; adjacent holds can have the same value. Binary noise here is a stimulus protocol, not the additive Gaussian current noise control.

```mermaid
flowchart TD
  A[Generator parameters] --> B[Validate and build one cycle]
  B --> C[Quantised samples and optional step schedule]
  C --> D[Preview]
  C --> E[Stimulus CSV]
  E --> F[Hardware custom stimulus controller]
  E --> G[Emulator intensity loader]
  F --> H[Received sample driven playback]
  G --> I[Model step driven playback]
```

The preview compresses constant runs and limits the displayed transitions to 100,000, marking a truncated preview when appropriate; the saved CSV contains the full cycle. Saving uses pandas `to_csv` directly rather than the generator's `QSaveFile` transaction. Validate overwrite and interrupted-write behaviour independently; a large cycle and full imported preview can still consume substantial memory and GUI time.

### Stimulus CSV contract and playback compatibility

A generated intensity CSV uses `Stim` and `Trigger`. The trigger is 1 on the first row and 0 thereafter. A voltage-step CSV replaces `Stim` with `Command voltage (mV)`. A step cycle additionally contains `Step onset` (0/1) and `Step duration (samples)` (positive duration at onset rows, zero elsewhere in generated files). Row order defines the schedule, without a separate timestamp column. For example, a short intensity cycle containing a two-sample step could be represented as:

```csv
Stim,Trigger,Step onset,Step duration (samples)
0,1,0,0
20,0,1,2
20,0,0,0
0,0,0,0
```

`read_step_schedule` requires binary onset flags and finite integer positive durations that do not extend beyond the next step or cycle end. For legacy onset-only files it attempts to infer a unique common duration from visible transitions; ambiguity is rejected. Explicit duration markers support steps that do not have a visible level change. Playback associates the scheduled onset, level and duration with recorded rows via `save_step_channels`; these identify the programmed schedule, not an independently measured physical onset or settled voltage. Generated `Trigger` marks the first row; the hardware controller sends `TR` for intensity loop boundaries and the emulator generates its own loop marker rather than replaying arbitrary CSV trigger values. See [serial protocol](../firmware/serial-protocol.md) and [stimulus recipes](../experiments/stimulus-recipes.md).

| Imported file | Neuron Interface | Emulator |
| --- | --- | --- |
| Whole-percent `Stim` | Supported | Supported |
| Intensity step markers | Supported | Supported |
| Absolute command-voltage CSV with step markers | Supported in VC on compatible firmware | Not supported by `load_stimulus` |

The hardware loader rejects simultaneous `Stim` and command-voltage columns and requires step markers for absolute voltage protocols. The emulator's loader requires `Stim`; it is not an absolute voltage-waveform player even though it has a local VC model. The two loaders validate finite values and precision before adopting an imported array. Neither loader shown here enforces the generator's 6,000,000-row cap before reading the CSV. Hardware playback advances on received packets (matching reported Vcmd for voltage protocols), whereas the emulator advances per executed model step. Emulator intensity playback holds the previous command unless the change exceeds two percentage points, applies an IIR update with coefficient 0.25 per step, then rounds the output. A scheduled step level can therefore differ from the actual delivered stimulus, even without transport losses. Thus the designed waveform's nominal model time is not proof of realised board timing. Keep actual stimulus traces, command reports and acquisition diagnostics in the resulting recording.

### Proposed generator regression checks

These are proposed checks, not newly executed test results. Existing `tests/test_neuron_generator_phase1.py` and `tests/test_neuron_preset_dispatch.py` contain relevant regression cases.

| ID | Check | Evidence to retain |
| --- | --- | --- |
| C4-01 | Compare preview reset events for all 20 presets and supported protocols | Event times, finite state and preview measurements |
| C4-02 | Round-trip a neuron CSV through generator, board preflight and emulator import | Coefficients, reference voltage, ownership and effective settings |
| C4-03 | Reject malformed/out-of-range neuron input and unstable preview without replacing an existing file | Prior file hash and displayed error |
| C4-04 | Validate step grid, zero-duration gaps and explicit same-level step markers | Exact sample counts and marker positions |
| C4-05 | Compare periodic/chirp bounds and amplitude conventions | Quantised levels, frequency settings and duration |
| C4-06 | Generate binary noise twice with the same seed and hold interval | Identical saved samples in the pinned NumPy environment |
| C4-07 | Test preview truncation and maximum cycle size | Preview extent versus exported row count |
| C4-08 | Import the same intensity file in both backends | Scheduled marker alignment and observed stimulus |
| C4-09 | Load a voltage-step file on compatible hardware in VC and reject it in emulator custom playback | Command agreement, timeout handling and explicit import error |
| C4-10 | Verify generator output and recorded schedules are not changed by language or theme switches | CSV headers, numeric arrays and marker identities |

Recommended maintenance: extend numerical parity and downstream event-provenance qualification across generator, emulator and firmware; consider a shared stimulus loader with explicit backend capabilities and bounded file input; record generator parameters and reference state in a future versioned design-file format rather than altering the current CSV contract silently. These recommendations are deferred implementation work.
