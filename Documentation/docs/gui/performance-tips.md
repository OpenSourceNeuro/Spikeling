# Performance, acquisition and rendering

The Spikeling desktop GUI combines interactive controls, live acquisition, numerical simulation, visualisation and recording. These operations have different timing requirements. A responsive interface is desirable, but smooth plots alone do not demonstrate that every scientific sample was acquired.

This page describes the acquisition architecture and gives practical guidance for interpreting performance. Source-defined settings are distinguished from measured performance: a timer interval, configured serial rate or buffer capacity is not a benchmark.

## Understand the different clocks

| Quantity | Meaning |
| --- | --- |
| Model integration step | Time advanced by the numerical neuron model per integration step; nominally 0.1 ms. |
| Board loop period | Requested wall-clock scheduling period on the hardware, controlled by Board speed. |
| Sample arrival rate | Number of scientific frames actually decoded by the host per wall-clock second. |
| Plot refresh interval | Requested interval between display updates in the Qt event loop. |
| Recording duration | Time represented by captured samples; distinguish the nominal model-time axis from elapsed wall-clock time. |

The GUI's shared speed model (`speed_model.py`) distinguishes the nominal model step from the requested hardware loop period. For example, a board speed of `x 0.05` requests a 2,000 µs period, whereas `x 0.2` requests 500 µs. Under an ideal schedule these represent 500 and 2,000 steps per wall-clock second respectively. These are calculated targets, not observed sample rates. The firmware's minimum accepted period and the maximum setting exposed by the GUI are separate constraints.

A live display may therefore cover several seconds of nominal model time while taking considerably longer to fill in wall-clock time. The ordinary hardware scientific stream does not carry an individual device timestamp or sequence number; the nominal model-time axis cannot independently reveal missing samples or scheduling delays.

## Qt event loop and acquisition

The GUI uses PySide6 (Qt) to dispatch interface events, serial notifications and timer callbacks. The hardware path is event-driven rather than dependent on a plot-refresh timer reading one sample at a time.

```mermaid
flowchart TD
    A[Board scientific and status frames] --> B[QSerialPort readyRead]
    B --> C[SerialPortManager byte buffer and decoder]
    C --> D[Recent sample cache]
    C --> E[Scientific sample signals]
    C --> F[Status and diagnostic signals]
    E --> G[Rolling numerical buffers]
    E --> H[Recording storage when enabled]
    G --> I[Live curves]
    J[Plot refresh timer] --> I
    H --> K[Recording export]
```

This is a logical data-flow diagram, not a diagram of separate threads. In the hardware acquisition path the serial manager owns a `QSerialPort`, listens to `readyRead` and processes available frames in its callback. The Neuron Interface receives scientific samples through a Qt signal. The plot timer updates curves independently of the arrival of individual packets.

Asynchronous I/O does not imply a dedicated acquisition worker. Long-running computation, excessive plotting work or synchronous processing in the GUI thread can delay other Qt events, including serial handling. A `QMutex` protects access to the serial manager's recent-sample cache, but does not by itself move acquisition to another thread.

### Serial frame processing

The serial manager is shared by the GUI features that consume board data. Its configured rate is 500,000 baud with eight data bits, no parity, one stop bit and no flow control. For native USB CDC this baud setting is not a direct measurement of transport throughput.

The hardware stream contains binary scientific frames and separate status frames:

| Scientific frame | Size | Contents |
| --- | ---: | --- |
| Standard sample (`AA 55`) | 18 bytes | Two-byte header and eight little-endian signed 16-bit values. |
| Extended VC sample (`AA 56`) | 20 bytes | Standard scientific payload plus a signed 16-bit command-voltage field. |

The eight scientific values represent membrane potential, stimulus state, total current, synapse 1 membrane potential and current, synapse 2 membrane potential and current, and trigger state. Current units depend on the operating mode and channel; see the relevant acquisition and analysis documentation.

A single serial notification can contain part of a frame, one complete frame or several frames. The manager appends incoming bytes to a `bytearray`, searches for recognised headers, retains incomplete frames for later input and decodes complete frames. Diagnostic and other status frames are dispatched separately rather than appended as scientific samples. Status decoders apply their protocol-specific validation; the ordinary scientific frames have no per-sample checksum or sequence number.

For each decoded scientific frame the manager emits `sample_received` (including optional command voltage) and `data_received` (the eight-channel vector). These are two interfaces to the same scientific sample, not two independent measurements. A new consumer should subscribe to the appropriate interface without double-counting frames.

The current Neuron Interface subscribes to `sample_received`, checks the channel count and finite values, updates its rolling buffers and appends recording data when capture is active. The plot callback does not append another copy of the scientific sample.

### Timer-driven operations

The following intervals are defined in the current hardware GUI implementation. They describe requested scheduling, not guaranteed callback frequency or latency.

| Operation | Requested interval or timeout |
| --- | ---: |
| Neuron Interface plot refresh | 10 ms |
| Indicator status polling, when active | 200 ms |
| Ownership status polling, when active | 500 ms |
| Recording status display | 250 ms |
| Port selector refresh | 2,000 ms |
| Connection supervisor polling (default) | 750 ms |
| USB settling delay (Windows / other platforms) | 900 / 400 ms |
| Connection handshake timeout | 2,500 ms |
| Acquisition diagnostic request timeout | 1,000 ms |

Qt timers depend on event-loop availability. The 10 ms plot interval requests approximately 100 updates per second; the actual rate may be lower. A plot update may represent many newly decoded samples, and plot updates do not define the scientific sample interval.

The connection supervisor distinguishes an open serial handle from a validated connection that has received scientific traffic. Connection begins with user selection and Connect; recovery after unexpected link loss belongs to the authorised connection session. Deliberate disconnection ends that session.

## Buffer architecture

The acquisition path uses several forms of storage with different responsibilities and lifetimes.

| Storage | Purpose | Capacity or lifetime |
| --- | --- | --- |
| Serial byte buffer | Assemble and decode incoming binary frames. | Variable; incomplete data can persist between notifications. |
| Recent-sample cache | Retain recently decoded scientific vectors. | Bounded deque of 1,000 samples; oldest entries are discarded as it fills. |
| Rolling plot buffers | Maintain a chronological window for numerical display. | Eight fixed-capacity arrays in the Neuron Interface, each retaining 20,000 samples. |
| Recording storage | Accumulate captured scientific channels and associated recording fields independently of the visible window. | Grows with capture duration; not limited by the rolling window. |

The recent-sample deque is a cache, not a lossless acquisition queue or a recording. Eviction from this cache is expected and does not by itself indicate missing recorded samples. The raw byte buffer and Qt/OS transport buffering are distinct from the deque; its 1,000-sample limit does not bound their backlog.

### Numerical ring buffers

The shared `RingBuffer` class in `plotting/graph_core.py` uses a doubled NumPy backing array. Each sample is written at the current circular index and at the corresponding index in the second half. Advancing the write head then makes the most recent window accessible as a contiguous slice, ordered from oldest to newest.

For example, a logical capacity of six samples can hold a window `[3, 4, 5, 6, 7, 8]` as a contiguous view of the duplicated backing array `[7, 8, 3, 4, 5, 6, 7, 8, 3, 4, 5, 6]`, starting at index two.

Appending a scalar and retrieving the contiguous view both take constant time with respect to the window length. Extending by a block still scales with the number of inserted values; subsequent plotting also has its own cost. The returned array is a view into mutable storage, not an immutable snapshot. Consumers retaining data independently of future writes must make a copy when necessary.

The hardware scope defines a nominal 2,000 ms history at a 0.1 ms model step, resulting in 20,000 samples per channel. Its initial visible range is 250 model ms. These are nominal model-time windows, not wall-clock acquisition durations.

With eight channels, two backing copies and eight bytes per float64 value, the backing arrays require 2,560,000 bytes (approximately 2.44 MiB). This calculation excludes the time vector, Python objects, Qt and pyqtgraph structures, temporary arrays and recording storage. It is not a measurement of total process memory.

The hardware rolling buffers are initially zero-filled. Initial display values therefore include padding before the history has been populated by received scientific samples; they should not be treated as recorded baseline observations.

### Plot decimation and visibility

The shared scope helper `configure_scope()` calls `setDownsampling(auto=True, mode="peak")` and `setClipToView(True)` on a pyqtgraph `PlotItem`. Peak mode represents local extrema rather than selecting only every nth sample, reducing the risk that a narrow action potential disappears from a zoomed-out display. Clipping restricts display work to the visible x-range. Neither operation changes the underlying numerical samples or recording.

The Neuron Interface, Emulator and Imaging call this helper on their main plot items. Do not assume that the same configuration automatically applies to every separately constructed `PlotCurveItem` in a secondary `ViewBox`. The current Extracellular scope uses stacked contact plots and explicitly masks invalid time entries, but does not call `configure_scope()`; uniform decimation across all curves is not a verified property of the current implementation.

Visible-channel checks avoid calling `setData()` for hidden traces. Hiding a trace does not disable its underlying scientific computation or remove that channel from the recording schema. A contiguous ring-buffer view also does not imply zero-copy rendering: pyqtgraph may create display arrays, and imaging/extracellular timestamp transformations, validity masks and event overlays incur additional work.

For visual inspection, narrow the displayed time range or hide unused traces before changing experimental parameters. Reducing board speed changes the relationship between model time and wall-clock time; it is not equivalent to changing plot decimation. If comparing spike shapes or amplitudes, inspect the saved samples or zoom into the original trace rather than measuring from a decimated screen representation.

## Emulator: fixed-step integration and wall-clock pacing

The Emulator uses a nominal 50 ms Qt update interval and a fixed 0.1 ms integration step. `UpdatePlot()` measures elapsed wall-clock time with `perf_counter()` and requests a number of steps proportional to the selected speed factor:

`requested_steps = min(elapsed_wall_ms, 100) * speed_factor / 0.1`

`FractionalStepScheduler` retains the fractional remainder between updates. For example, at a constant 50 ms callback interval and speed `x 0.005`, the requested 2.5 steps per callback become a sequence of 2, 3, 2, 3 steps rather than systematically truncating to two. At `x 1` the target is 500 steps per 50 ms callback, not 500 steps per second.

| Emulator speed | Ideal steps per 50 ms callback | Ideal steps per wall-clock second |
| --- | ---: | ---: |
| `x 0.005` | 2.5 | 50 |
| `x 0.05` | 25 | 500 |
| `x 0.1` | 50 | 1,000 |
| `x 0.5` | 250 | 5,000 |
| `x 1` | 500 | 10,000 |
| `x 2` | 1,000 | 20,000 |

These rates are scheduling targets. They are not benchmarks or guarantees that a given computer can sustain the corresponding workload. The elapsed time used for scheduling is capped at two nominal callback intervals (100 ms). After a long stall or sleep, excess elapsed time is not recovered; the simulator may fall behind its requested wall-clock pacing. Integrated model steps still have their fixed nominal duration.

Each emulator update samples the UI controls once, generates a block of Gaussian noise for three sources, and advances the models one step at a time. Each step is appended to the display buffers and, if enabled, the recording. The plot is updated after the integration loop. Downstream imaging and extracellular consumers receive timestamped batches only when connected to the emulator; extracellular forwarding also carries model tick indices, native event evidence and source settings.

The eight emulator buffers each retain 50,000 samples (5,000 nominal model ms), with an initial visible range of 500 ms. Their doubled float64 backing arrays require 6,400,000 bytes (approximately 6.10 MiB), excluding ancillary objects and recording data. This larger display history is not a larger integration step or a slower sample rate.

The emulator and its downstream synchronous batch consumers share the GUI callback path. Connecting another simulation adds work; it does not automatically start a separate worker. If the interface becomes unresponsive, compare the same experiment at a lower emulator speed and with downstream simulations disconnected, while documenting changes to pacing.

## Imaging: source samples, optical frames and display updates

The imaging model advances calcium and indicator dynamics for three neurons at each accepted source sample. The hardware path infers spikes from voltage threshold crossings with a refractory condition; emulator input can supply native spike events. Somatic spike-driven calcium is suppressed while the soma is voltage clamped. Photobleaching and indicator state advance with the model; fluorescence is sampled at the configured optical frame times.

The Frame rate control represents simulated optical sampling frequency, displayed in kHz. The current default is 10 kHz (10,000 frames per model second), corresponding to the 0.1 ms nominal model step. At this setting each accepted model sample produces a fluorescence frame. At a lower frame rate, calcium and indicator state still advance per accepted source sample, while fluorescence is evaluated when the frame schedule is reached. The model does not manufacture intermediate independent voltage samples or integrate a separate camera exposure.

For example, 1 kHz optical sampling has a nominal frame period of 1 model ms, while 0.1 kHz (100 Hz) has a 10 model ms frame period. These quantities describe the simulated acquisition, not monitor refresh or the number of frames processed per wall-clock second. Fluorescence uses a separate frame-history buffer; the scope plots the acquired frame values with their sample-time coordinates rather than presenting interpolated points as new measurements. The default initial x-range is 1,000 ms, expanded when necessary to cover at least three optical frame periods.

For hardware input, the serial callback queues packets and a 16 ms Qt timer drains at most 5,000 packets per normal processing callback. The queue holds at most 20,000 entries. At capacity the current imaging implementation clears the pending queue and associates a discard count with the newly enqueued packet. Before normal draining, a backlog above 10,000 entries is trimmed to 5,000; discard evidence is propagated to the retained input. These are explicit overload policies, not lossless buffering. A 20,000-entry queue is a number of packets, not a fixed wall-clock duration.

Emulator input bypasses this hardware queue and is consumed directly in forwarded batches. Imaging renders once after each nonempty hardware drain or emulator batch when the plots are ready. The 16 ms interval requests approximately 62.5 callbacks per second on the hardware path; it is neither the optical frame rate nor a guaranteed display cadence.

Known queue losses, source-clock changes or missing emulator samples can interrupt the model timeline. The implementation resets the affected model state and inserts a non-finite fluorescence marker so the plot does not bridge the interruption. Host delivery pauses above 250 ms are logged during recording but do not by themselves establish missing model samples. Imaging interruption metadata is evidence of detected problems, not certification that all other samples arrived.

Lowering the optical frame rate may reduce fluorescence evaluation, frame storage and plotting work, but does not eliminate per-source-sample calcium and indicator updates. It also changes the scientific optical sampling protocol. Prefer hiding unused traces or reducing downstream workload when the experimental frame rate must remain fixed.

## Extracellular: block processing and acquisition stages

The live Extracellular scope implements a reduced educational forward model, not a direct measurement of biological extracellular voltage. Three neuronal inputs are used to generate synthetic four-contact tetrode broadband traces. The processing path separates broadband data, referencing, bandpass filtering and detection.

```mermaid
flowchart TD
    A[Accepted neuronal samples] --> B[Waveform generation and geometry]
    B --> C[Independent and shared noise plus hum]
    C --> D[Synthetic broadband before reference]
    D --> E[Optional common average reference]
    E --> F[Optional causal bandpass]
    F --> G[Processed contact traces]
    G --> H[Threshold crossings and grouped events]
    D --> I[Aligned acquisition blocks and recording]
    G --> I
    H --> I
    D --> J[Selectable display stages]
    G --> J
    H --> J
```

The forward model uses a per-row neuronal waveform calculation and a geometric projection to four contacts. Independent noise, shared noise, hum and common average reference (CAR) use NumPy block operations. CAR subtracts the mean across contacts at each sample. It is a scientific transformation, not a rendering optimisation.

The causal bandpass uses SciPy's `sosfilt()` along the time axis of a block of contact samples, with separate filter state for each contact. Carrying the second-order-section delay state between contiguous blocks avoids restarting the filter on every callback and avoids one SciPy invocation per channel per sample. Filter or acquisition boundaries can reset this state; warm-up rows are excluded from live detection as configured. Bypass returns the input block without applying the bandpass. The nominal signal-processing sample rate is 10 kHz in model time, irrespective of how quickly blocks arrive in wall-clock time.

Threshold crossings, per-contact refractory handling and event grouping operate on processed numerical samples before plot rendering. Native emulator spike evidence, inferred waveform launches, contact detections and grouped events are distinct. A graphical marker is a display of event information; hiding it does not turn off detection. The selectable Broadband, Processed and overlay display stages do not by themselves replace the underlying acquisition data.

### Queue handling and discontinuities

The hardware Extracellular path also uses a 20,000-entry deque, a 16 ms processing timer and a normal drain limit of 5,000 packets. Unlike Imaging, a full Extracellular deque evicts the oldest entry, and the input adapter counts each capacity loss. A timer callback takes up to 5,000 oldest entries for processing; if more than 5,000 remain it trims the excess oldest pending entries. This keeps at most 5,000 pending entries after that trim, before new arrivals. Local rejection, eviction and trim counts are tracked separately in the adapter.

Host receive ordinals are assigned as samples enter the Extracellular queue. They allow detection of local queue loss but are not firmware-generated sequence numbers. Host stalls over one second, invalid input and ordinal gaps produce discontinuity evidence. Emulator batches carry source ticks or timestamp-derived clock evidence and are checked for invalid rows, duplicates, reversed clocks and gaps. Segment boundaries reset relevant waveform, filter and detection state; the display history is cleared to avoid drawing across the boundary.

Contiguous blocks are processed and published synchronously as aligned acquisition stages, with rendering after each accepted block when plots are ready. A single timer callback can therefore lead to multiple block updates; 16 ms is not a hard upper bound on redraw frequency or callback processing time. Versioned recordings preserve broadband and event evidence independently of the selected display stage. Recording scalability and asynchronous writing are discussed separately.

## Compare the live paths

| Setting | Neuron Interface | Emulator | Imaging | Extracellular |
| --- | ---: | ---: | ---: | ---: |
| Nominal model step | 0.1 ms | 0.1 ms | 0.1 ms | 0.1 ms |
| Main requested timer interval | 10 ms (plot) | 50 ms (integration and plot) | 16 ms (hardware drain) | 16 ms (hardware drain) |
| Nominal rolling sample history | 2,000 ms | 5,000 ms | 2,000 ms | 2,000 ms |
| Initial visible x-range | 250 ms | 500 ms | 1,000 ms or larger for slow optical frames | 500 ms |
| Hardware receive queue | Direct sample callback | Not applicable | 20,000 entries | 20,000 entries |
| Normal hardware drain limit | Not applicable | Not applicable | 5,000 | 5,000 |

The table describes source-defined defaults and capacities. Imaging frame history is separate from its model-sample history, and time gaps can change the duration represented by a fixed number of accepted rows. Emulator-fed downstream scopes are updated by forwarded batches, not by the hardware drain timer. The queue drain limits are overload-management settings, not measured processing capacities.

| Change | Scientific consequence |
| --- | --- |
| Hide a trace or narrow the visible range | Display-only change; underlying computation continues. |
| Change plot decimation | Display-only change; saved numerical samples are unaffected. |
| Change board or emulator speed | Changes requested wall-clock pacing; it does not change the nominal model step. |
| Change imaging frame rate | Changes simulated optical sampling. |
| Change CAR, bandpass or detection threshold | Changes the relevant processed signal or event stream. |
| Lose packets from a receive queue | Changes available scientific input and may introduce discontinuities. |

When investigating slow performance, isolate the source scope, then reconnect imaging and extracellular processing individually. Compare saved data and interruption evidence with the same model parameters. Use the actual experimental acquisition settings for the final recording rather than reducing scientific sampling or changing filters solely to achieve smoother graphics.

## Acquisition integrity

The Neuron Interface exposes optional board acquisition diagnostics. The request is asynchronous, scoped to the current validated connection and subject to a finite timeout. Diagnostic replies are separate from scientific samples; unavailable diagnostics do not stop scientific acquisition.

Supported firmware can report cumulative counts of complete, zero-byte and short writes, capacity-skipped status responses, omitted solver samples, discarded voltage-clamp wall periods and synaptic counter overflows. Recording metadata can include diagnostic snapshots around the host capture boundaries and a counter delta when the snapshots can be compared.

These snapshots approximately bracket the host recording; they are not synchronised to individual device ticks. The metadata explicitly does not certify continuity, and even comparable snapshots cannot establish that the board did not reboot between them. A successful device write return also does not prove receipt by the host.

When assessing a capture, distinguish the following:

- A responsive plot demonstrates that the display is being updated, not that every sample arrived.
- A validated serial connection demonstrates that scientific traffic has been observed, not that traffic is continuous.
- Zero diagnostic errors do not establish end-to-end sample continuity.
- A missing or timed-out diagnostic response is not a zero-valued counter.
- A sample-index-derived nominal time axis is not an independent hardware clock measurement.

Document the firmware and GUI versions, operating mode, board speed, capture conditions and any observed diagnostic limitations when reporting an experiment.

## Recording architecture and thread ownership

A Qt signal, timer or deferred callback is not in itself a background worker. In the live paths described above, the serial callbacks, numerical processing and display updates run through the GUI event loop. Long callbacks can delay other callbacks, including serial reads and interaction. The mutex around the serial manager's recent-packet cache does not make the entire acquisition pipeline a separate thread.

The current recording paths have different storage and finalisation strategies:

| Module | Capture storage | Finalisation | Disk writer |
| --- | --- | --- | --- |
| Neuron Interface | Growing per-channel Python lists, including protocol annotations | CSV and JSON metadata | Synchronous |
| Emulator | Growing per-channel Python lists, including command/event channels | CSV and JSON metadata | Synchronous |
| Imaging | Growing sample and optical-frame row lists | Sample CSV, frame CSV and JSON metadata | Synchronous |
| Extracellular | Bounded queue of acquisition blocks and discontinuities | Versioned `.spikeling` session directory | Dedicated Python thread |

The first three paths assemble their export data on stopping. This includes DataFrame construction, CSV formatting, metadata generation and file operations. In the Neuron Interface, an optional stop diagnostic can be requested asynchronously before export; capture is frozen while awaiting that reply. The deferred save callback still runs on the GUI thread. Do not equate asynchronous diagnostics with asynchronous file writing.

### CSV recordings and save failures

The shared electrophysiology export helper (`recording_metadata.write_recording()`) stages the CSV and JSON in the destination directory, flushes and synchronises the files, calculates a CSV SHA-256 digest and replaces the destinations. If publication of the sidecar fails after CSV replacement, the new CSV can remain without matching metadata. This is not a single atomic transaction across both files; the reader checks the digest, sample count and clamp mode before trusting the metadata.

Imaging stages both CSV files and their JSON metadata in a temporary directory on the destination filesystem, includes hashes of the sample and frame files, publishes metadata last and attempts rollback of earlier replacements on a publication error. These steps reduce the risk of mismatched files but do not make a multi-file export immune to abrupt process termination or power failure.

The three in-memory capture paths retain samples for a retry if normal export fails. Keep the application open, resolve the destination problem and retry the save. Closing normally invokes recording finalisation and can be refused if a save fails. Forced termination, a system crash or loss of power can lose unsaved in-memory samples. A status message indicating that samples are retained is not confirmation of a successful save.

## Extracellular: bounded asynchronous session writing

The versioned Extracellular recording path hands read-only numerical acquisition blocks and typed discontinuity evidence to `SessionWriter`. One dedicated Python `Thread` owns the session I/O. The Qt-side `SessionRecordingController` submits items and polls the writer every 50 ms; it does not wait for each disk write. Numerical forward modelling, live filtering, detection and publication of blocks still execute in the acquisition callback path.

```mermaid
flowchart TD
    A[GUI acquisition and processing] --> B[Aligned acquisition block or boundary]
    B --> C[Bounded writer queue]
    C --> D[Background session writer]
    D --> E[Partial session and chunk files]
    E --> F[Validated checkpoint]
    F --> G[Final validation and directory publication]
    C --> H[Queue full: stop accepting recording items]
    H --> I[Finalise accepted prefix and report failure]
```

The failure branch represents a writer error or overload, not the normal stop path. Checkpoints may also remain after other I/O failures. A failed partial session is not equivalent to a completed recording.

| Writer setting | Source-defined value |
| --- | ---: |
| Target chunk size | 4,096 rows |
| Default queued-item capacity | 16 blocks or discontinuities |
| Maximum accepted block size | 8,192 rows |
| Qt status poll interval | 50 ms |

The queue capacity counts items, not samples or seconds. The number of rows per item varies with the source, pacing and acquisition boundaries. A chunk can also end early when an epoch changes, a discontinuity occurs or recording stops. The worker holds pending rows, an item under processing, serialization arrays and metadata in addition to the queue. The row payload is bounded by the queue and chunk policies, but this is not a fixed bound on total process memory or validation cost.

The writer validates acquisition identity and contiguous accepted indices at submission. When its queue is full, it rejects the new item, stops accepting further recording items and records the failure instead of silently evicting an earlier accepted item. This is distinct from the hardware receive queue's local-loss policy described above. Live acquisition can continue independently of a failed writer.

The worker writes little-endian float64 NumPy arrays for broadband, processed contacts, neuronal observations and model time. It writes event evidence separately as JSON Lines, with optional native truth when requested. Chunks carry spans, processing epochs, checksums and a checkpoint record; the manifest tracks the committed prefix. A normal stop drains accepted items, flushes the remaining rows, validates the session and publishes the final directory without overwriting an existing target. Failures are reported with committed-row information and a partial directory when available; the committed prefix must still be inspected and validated before use.

Normal window closure is deferred while this writer finalises, allowing the Qt event loop to keep polling. A failed finalisation returns the user to the Extracellular page rather than treating the session as saved. Do not forcibly close the application while saving or assume that a partial directory contains every sample. The background thread is a daemon, not a guarantee of persistence after abrupt exit.

## Estimate recording size and memory requirements

Use accepted rows rather than nominal display refresh frequency to estimate recording size. For an approximately steady rate of `R` accepted samples per wall-clock second and duration `T` in wall-clock seconds, the expected count is `N = R * T`. For `C` float64 values per row, the equivalent dense numerical payload is `8 * C * N` bytes. Actual accepted counts must be measured, especially with a hardware source.

For example, a ten-minute capture at 2,000 accepted samples per wall-clock second contains approximately 1,200,000 rows. Nine float64 columns (time plus eight primary channels) represent 86,400,000 bytes, or about 82.4 MiB. This is a payload illustration, not a measured memory requirement or CSV file-size prediction.

| Path | Example numerical payload per row | Exclusions |
| --- | ---: | --- |
| Electrophysiology base schema | 72 bytes (9 float64 values) | Additional command, event and protocol columns, Python objects and metadata |
| Imaging sample table | 136 bytes (17 values treated as float64) | Separate optical frames, Python objects, metadata and mixed storage types |
| Imaging optical-frame table | 80 bytes (10 values treated as float64) | Sample table, metadata and mixed storage types |
| Extracellular binary streams | 112 bytes (14 float64 values) | NumPy headers, events, spans, checksums, epochs, checkpoints and filesystem overhead |

The Imaging figures assume dense eight-byte storage only for comparison; they are not the actual representation of the mixed-type Python rows. At the maximum nominal frame rate, approximately one optical frame is generated per model sample on an uninterrupted stream. Reducing the optical rate changes the optical experiment and reduces frame storage, not the number of neuronal sample rows.

The Extracellular binary stream figure consists of four broadband contacts, four processed contacts, five observation channels and one model-time column. At 2,000 accepted rows per wall-clock second the numerical payload is about 0.224 MB/s, or 134.4 MB for ten minutes, excluding the additional session files. Actual disk activity can be higher due to metadata, file synchronization, checksums and verification. Use measured output size and writer status to assess storage requirements.

Python list/object overhead, temporary NumPy arrays, DataFrame construction, export formatting and optional channels can substantially increase peak RAM in the synchronous recording paths. The rolling display buffer is independent of recording length and does not limit this accumulation. Reserve disk space for temporary files and, when replacing an existing capture, staging or backup copies. Do not use any of these estimates as a supported maximum recording duration.

## Practical performance checks

If the interface becomes sluggish, first identify whether the symptom affects the display alone, the connection or the saved recording. Hide unnecessary live curves, narrow the visible range and repeat a short representative capture. Compare the saved data and available diagnostic metadata rather than relying solely on the visual appearance of the scope.

On Windows, an enumerated COM port can appear before the USB driver is ready. The connection supervisor therefore applies a platform-dependent settling delay and validates scientific traffic. The serial manager asserts DTR and holds RTS low on opening, which is important for native USB CDC operation. Use the GUI's explicit Connect and Disconnect controls and avoid another application opening the same serial port concurrently.

For long captures, first test a representative shorter recording with the intended source, speed, processing settings, recording destination and concurrent live scopes. Prefer a local writable disk with sufficient free space for the first baseline test; compare removable, network or synchronised storage separately if it is required. Stop cleanly, wait for the saved status, reopen the recording and inspect metadata, counts and discontinuities. Do not disable scientific processing or alter an experimental frame rate merely to make a benchmark pass.

## Reproducible performance benchmarking

The following is a proposed developer and acceptance-test procedure, not a report of measured performance. It can be repeated after changes to the GUI, firmware, rendering backend or recording format.

### Test matrix

| Scenario | Configuration | Purpose |
| --- | --- | --- |
| A | Hardware Neuron Interface alone, at each intended board-speed setting | Serial acquisition, rendering and diagnostic baseline |
| B | Emulator alone, low/default/maximum speed | Fixed-step pacing and callback workload |
| C | Hardware and emulator sources separately with Imaging connected | Optical processing and frame-sampling workload |
| D | Hardware and emulator sources separately with Extracellular connected | Block processing, referencing, filtering and detection |
| E | Emulator or hardware with both supported downstream paths enabled | Combined GUI-thread workload |
| F | Repeat representative scenarios with recording active, then stop and reopen | Capture memory growth, save time and scientific integrity |
| G | Longer representative capture and a controlled temporary stall, using disposable data | Sustained performance, queue policy and explicit loss evidence |
| H | Extracellular writer unit/integration test with deliberately constrained queue or slow storage | Backpressure, failure handling and committed-prefix verification |

Use a fixed neuron preset, stimulus, clamp mode and processing recipe. Use controlled random seeds where the implementation exposes them; otherwise record the noise settings and acknowledge nondeterminism. Separate hardware runs from emulator runs and keep the scientific settings identical when comparing display changes. For an initial baseline, use a short warm-up, a fixed 60-second wall-clock observation window and at least three repeats; record the actual duration. For sustained tests use a duration representative of the intended teaching or recording session. Do not infer a maximum safe duration from a short run.

### Measurements

| Metric | Measurement method |
| --- | --- |
| Accepted samples per wall-clock second | Count the actual accepted rows in a monotonic-clock interval; report source and stage. |
| Model-to-wall pacing | Divide the model-time advance by elapsed wall time; identify nominal hardware time separately from emulator ticks. |
| GUI callback duration and jitter | Instrument callback start/end with a monotonic high-resolution clock; report median, 95th percentile and maximum durations and intervals. |
| Rendering frequency | Count actual plot updates, rather than assuming the configured Qt timer rate. |
| Local queue loss and backlog | Read available adapter counters or add bounded instrumentation; distinguish hardware receive queues from the session-writer queue. |
| Acquisition integrity | Check available board counter deltas, source ticks, discontinuities, saved row counts, channel alignment and event provenance. |
| Memory usage | Measure process resident/working-set memory at baseline, during capture, at finalisation and after save. |
| Recording throughput and finalisation | Measure total output bytes, wall-clock capture duration, time from stop to saved/failed state and accepted versus committed rows where available. |
| User responsiveness | Repeat the same zoom, visibility and control actions; record visible stalls or measured event-loop latency. |

Record the Git commit/build, firmware version, OS, CPU, RAM, display configuration, storage type, power mode, source, requested speed, visible traces, frame rate, reference/filter/detection settings and whether recording is enabled. Record the instrumentation method and its overhead. Some metrics require developer-only instrumentation; not all are currently available through the GUI. A local receive ordinal or board write counter is not an end-to-end sequence number.

### Acceptance and interpretation

Define performance thresholds for the intended use case before comparing results. For an uninterrupted representative run, require a valid saved capture, aligned channels and event evidence where applicable, no unexpected local receive-queue losses, no writer failure and no unreported discontinuities. For deliberately overloaded runs, require explicit loss or failure evidence rather than a falsely successful complete capture. Where source continuity cannot be established, report it as unknown rather than asserting zero loss.

Compare the measured distributions across repeats and distinguish CPU-bound simulation, rendering overhead, USB delivery limitations, in-memory export pauses and disk-writer backlog. Do not publish a sample-rate, latency, maximum recording duration or platform-wide performance guarantee based solely on source constants. A successful strict documentation build verifies the site, not runtime performance.

## Future performance work

For developers, profile serial handling, numerical computation, rendering and recording separately before changing execution architecture. Candidate follow-up work includes auditing per-curve decimation, profiling combined downstream workloads, moving synchronous export or long-duration capture to a bounded writer, and adding bounded instrumentation for callback timings and queue occupancy. Keep Qt widget access in its owning thread; if numerical processing moves to workers, use explicit ownership or read-only data, bounded transfer queues, ordered delivery, cancellation and clean shutdown. For stateful filters and detectors, preserve state across contiguous blocks and reset it only at defined boundaries. Any refactor must retain scientific sample/event alignment and expose losses explicitly. These are development proposals, not features claimed to exist in all current modules.

## Source reference

Paths below are relative to `Software/GUI - PyQt6-PySide6/spikeling_gui/` in the repository.

| Source | Responsibility |
| --- | --- |
| `hardware/serial_manager.py` | Qt serial I/O, frame decoding, sample cache and scientific/status signals. |
| `hardware/connection_supervisor.py` | Connection validation, polling, USB settling and recovery. |
| `hardware/protocol.py` | Shared sample representation and packet parsing helpers. |
| `hardware/acquisition_diagnostics.py` | Diagnostic frame decoding and counter comparison. |
| `features/neuron_interface/acquisition_monitor.py` | Asynchronous diagnostic requests and recording integrity metadata. |
| `features/neuron_interface/scope.py` | Per-sample accumulation, hardware scope refresh and recording lifecycle. |
| `plotting/graph_core.py` | Numerical ring buffers and shared display configuration. |
| `speed_model.py` | Nominal model time and requested hardware/emulator speed settings. |
| `features/emulator/scope.py` | Wall-clock step scheduling, fixed-step integration, batch forwarding and rendering. |
| `features/imaging/controls.py` | Nominal model sampling and optical frame-rate controls. |
| `features/imaging/scope.py` | Source queues, calcium and indicator dynamics, frame sampling and rendering. |
| `features/extracellular/input_adapters.py` | Hardware receive ordinals, local queue losses, emulator tick validation and discontinuities. |
| `features/extracellular/acquisition.py` | Typed acquisition stages, spans and event evidence. |
| `features/extracellular/scope.py` | Forward modelling, referencing, causal block filtering, detection and stacked scope rendering. |
| `recording_metadata.py` | Synchronous electrophysiology CSV/JSON staging, digest and metadata validation. |
| `features/extracellular/session_writer.py` | Bounded writer queue, chunk creation, checkpoints, finalisation and failure reporting. |
| `features/extracellular/recording_controller.py` | Qt recording lifecycle, writer polling and deferred closure. |
| `features/extracellular/recording_schema.py` | Session schema, stream types, file synchronization and directory publication. |
| `features/extracellular/session_reader.py` | Validation and reading of completed or partial versioned sessions. |
| `main_window.py` | Normal shutdown and recording finalisation coordination. |

## Related documentation

- [Desktop software overview](index.md) and [Developer notes](developer-notes.md): implementation responsibilities and maintenance.
- [GUI features](features.md) and [GUI controls reference](../reference/gui-controls-reference.md): experimental controls and applicable workspace descriptions.
- [Serial protocol](../firmware/serial-protocol.md): board packet formats and transport limitations.
- [Recording and export](../user-guide/recording-and-export.md) and [Data analysis](../data-analysis/index.md): capture lifecycle, scientific interpretation and saved-recording workflows.
- [Installation](install.md) and [Packaging](packaging.md): environment, frozen builds and release acceptance.
