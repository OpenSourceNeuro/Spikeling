# CSV format

This reference describes the recording contracts used by the desktop application, including companion JSON files and the versioned extracellular session format. The source review is pinned to [development revision `2f6d4c7`](https://github.com/OpenSourceNeuro/Spikeling/tree/2f6d4c7). It describes implemented writers and loaders, not independent validation of a board, biological experiment or all released binaries. See [Recording and export](../user-guide/recording-and-export.md) for acquisition procedures and [Data analysis](index.md) for the analysis pathways.

## Identify the recording before analysis

| Acquisition | Files to preserve | Contract |
| --- | --- | --- |
| Neuron Interface or Neuron Emulator | `run.csv`, `run.metadata.json` | Electrophysiology CSV; metadata schema 1 |
| Imaging Simulation | `run.csv`, `run_frames.csv`, `run_meta.json` | Imaging schema 2; model samples and optical frames |
| Extracellular Scope | Entire `run.spikeling/` directory | `spikeling.extracellular`, schema 1.0 |
| Legacy extracellular export | Original CSV | Processed traces; not equivalent to a versioned session |

A common extension does not imply a common schema. Do not feed an imaging CSV or a legacy extracellular CSV to the electrophysiology loader. Preserve original filenames, case, headers, companion files and relative paths. Record the GUI release or commit and firmware revision separately when relevant; not every recording embeds both versions.

## Electrophysiology CSV: columns and units

The Neuron Interface and Emulator write numeric CSVs without an extra pandas index. The analysis loader identifies VC by `Clamp current (nA)` and rejects a file containing both that header and `Total Current Input (a.u.)`. The following nine fields are required for either mode. The examples below use the exact English machine-readable header strings, regardless of the interface language.

| Role | CC header | VC header | Meaning |
| --- | --- | --- | --- |
| Time | `Time (ms)` | `Time (ms)` | Model-time coordinate |
| Soma voltage | `Spikeling Vm (mV)` | `Spikeling Vm (mV)` | Reported main-neuron voltage |
| Stimulus | `Stimulus (%)` | `Stimulus (%)` | Stimulus value on the percentage scale |
| Main current | `Total Current Input (a.u.)` | `Clamp current (nA)` | Summed model drive in CC; simulated clamp current in VC |
| Synapse 1 voltage | `Synapse 1 Vm (mV)` | `Synapse 1 Vm (mV)` | First presynaptic voltage observation |
| Synapse 1 input | `Synapse 1 Input (a.u.)` | `Synapse 1 Input (nA)` | First synaptic contribution |
| Synapse 2 voltage | `Synapse 2 Vm (mV)` | `Synapse 2 Vm (mV)` | Second presynaptic voltage observation |
| Synapse 2 input | `Synapse 2 Input (a.u.)` | `Synapse 2 Input (nA)` | Second synaptic contribution |
| Marker | `Trigger` | `Trigger` | Stimulus/protocol marker, not a spike counter |

The loader uses header names rather than column position. CC arbitrary units are not measured nA; VC model current is also not a measurement from biological tissue. An inactive auxiliary or unconnected input may produce a zero-valued observation. Trace visibility in the GUI does not determine the CSV column set.

### Optional electrophysiology columns

Availability depends on the source, mode, protocol and application revision. Absence of an optional field is not evidence that the underlying quantity was zero.

| Header | Interpretation |
| --- | --- |
| `Command current (a.u.)` | Emulator CC command: patch plus direct stimulus, not the summed drive |
| `Command voltage (mV)` | Voltage command; distinct from recorded membrane voltage |
| `Presynaptic events` | Legacy event field recognised by the loader; establish its encoding from provenance |
| `Presynaptic events 1`, `Presynaptic events 2` | Source-specific presynaptic events or flags |
| `Scheduled step onset` | Scheduled intensity-step marker |
| `Scheduled step level (%)` | Intensity level, not necessarily the observed stimulus |
| `Scheduled step duration (samples)` | Step duration in model samples |
| `Voltage protocol loop start` | Scheduled voltage-protocol cycle marker |
| `Scheduled voltage step onset` | Scheduled voltage-step marker |
| `Scheduled step voltage (mV)` | Scheduled command level |
| `Scheduled voltage step duration (samples)` | Scheduled duration in model samples |

A scheduled marker is protocol evidence, not proof of electrical timing or successful board command execution. Unused schedule values may be missing (NaN). Convert a duration in samples using the appropriate model interval, not the GUI refresh period. Keep the original custom stimulus definition with the recording.

The presynaptic event decoder uses positive finite values as events by default. When validated metadata identifies an emulator channel with `encoding: sample_flag`, it instead extracts low-to-high transitions between adjacent valid samples without crossing recorded gaps. It does not interpret every positive sample as an independent event in that case. Do not substitute voltage-threshold crossings for source event fields without reporting the change in definition; see [GUI features](../gui/features.md) for backend event limitations.

### Metadata schema 1

The sidecar replaces the `.csv` suffix with `.metadata.json`. Its fields are:

| Key | Meaning |
| --- | --- |
| `schema_version` | Integer `1` |
| `csv_sha256` | SHA-256 digest of the original CSV bytes |
| `sample_count` | Number of CSV sample rows |
| `source` | `board` or `emulator` |
| `recording_started_utc` | UTC recording-start timestamp, not a timestamp for each sample |
| `clamp_mode` | `CC` or `VC` |
| `timebase.kind` | `nominal_sample_index` (board) or `emulator_integration_step` |
| `timebase.sample_interval_ms` | Declared model step |
| `settings_provenance` | Description of settings observation/application |
| `channels` | Additional channel descriptors where provided |
| `settings_at_sample` | Settings snapshots with `sample_index`, `time_ms` and `settings` |
| `acquisition_integrity` | Optional acquisition diagnostic evidence |

Board settings are observed by the GUI approximately every 250 ms; application by the firmware is unverified. Emulator settings refer to applied sample-boundary state. The writer removes unchanged consecutive snapshots, replaces entries at the same sample index, and excludes entries at or beyond the captured sample count. Neither timeline is a complete numerical checkpoint, a history of all physical potentiometers, or a record of every RNG state. A diagnostic field must be interpreted according to its capabilities and availability; it is not proof of lossless transport.

The loader hashes the CSV bytes before parsing, checks the sidecar schema, digest, count, clamp mode and selected structural fields, and attaches compatible metadata. A missing sidecar is accepted without a metadata warning; unreadable, unsupported, mismatched or incomplete metadata is ignored with a warning. A successful CSV load therefore does not imply complete provenance. The sidecar check does not validate every nested setting or prove scientific correctness.

The writer stages and flushes CSV and JSON files, then publishes them separately. A failure during final sidecar publication can leave a readable CSV without metadata. Treat this as an incomplete save, not a successfully published pair. Do not edit the source CSV to make an invalid sidecar appear valid.

### Optional experimental-integrity fields

The corrected Neuron Interface source retains metadata
schema version 1 and adds optional fields. Older files may
not contain these fields; absence is not evidence that an
experiment completed normally.

| Field | Relevant contents |
| --- | --- |
| `termination` | `reason`, `completed_normally`, `host_detection_time_utc`, `samples_recorded`, optional `finalisation_interruption` |
| `operating_state_observations` | Initial, first and latest observed contexts, `transitions`, `unverified_intervals`, optional capture incompatibility |
| `host_decoder_integrity` | Validation rule, counter scope, start and stop counts, rejected-candidate delta |
| `playback_events` | Host event, detection time and sample count, playback state and restoration information where applicable |

Stable termination reason identifiers include
`user_stopped`, `user_disconnected`, `connection_lost`,
`transport_uncertain`, `application_closed`,
`operating_state_changed`, `completed`, `recording_error`
and `unknown`.

The `completed_normally` field records the classification
of the host capture termination. It does not certify data
continuity, stimulus delivery, successful final publication
or biological validity.

Operating-state transitions have
`application_sample_index: null` and
`application_time_verified: false`. Observation positions
are accepted host sample counts at detection, rather than
verified firmware application boundaries.

Host decoder counters use the serial manager's
application-lifetime counter. A recording-specific delta
requires a valid start and stop count. A missing delta is
unavailable, not zero. The decoder explicitly reports that
continuity is not verified and the exact missing-sample
count is unknown.

Playback events may occur after capture has ended but before
the recording metadata is published. Such events are
identified separately and must not be interpreted as
additional acquired samples.

The legacy sidecar loader does not validate every nested
integrity field. Analyse these fields explicitly and preserve
the distinction between missing, false and unknown values.

## Timestamps and synchronisation

The nominal model interval is 0.1 ms in the audited acquisition paths. The corresponding nominal model sampling rate is 10 kHz. A board speed factor changes the requested rate of progression relative to wall time, not the numerical model step. The board and emulator CSV writers construct time from sample indices; the board has no device timestamps in the ordinary scientific frame. A missing board packet can leave no visible timestamp discontinuity.

For electrophysiology, the loader requires at least two finite strictly increasing time samples. It estimates the nominal recorded interval and flags gaps as

$$
\widehat{\Delta t}=\operatorname{median}_i(t_i-t_{i-1}),\qquad
\text{gap}_i=(t_i-t_{i-1}>1.5\widehat{\Delta t}).
$$

For example, with a median interval of 0.1 ms, a 0.3 ms interval is flagged. This identifies a discontinuity on the available time axis, not the exact number or cause of lost physical samples. Non-time numeric fields may contain NaN; infinite values and nonnumeric fields are rejected by the loader. Do not silently fill missing observations with zero, interpolate across discontinuities or calculate rates across invalid edges.

Trigger onset, numerical reset, presynaptic event, inferred voltage crossing, optical frame and extracellular detection are different event definitions. State which one is used for alignment. The shared nominal model interval does not establish a common start time between independently started recordings. To compare modalities, establish a shared protocol anchor and inspect source-specific timing evidence; do not align by row number alone.

## Calcium imaging: three-file schema 2

The acquisition records three simulated neuronal/optical channels, not a microscopy image stack. The loader requires all three sibling files and accepts the path of any one as the entry point.

### Model-sample CSV (`run.csv`)

| Exact headers | Meaning |
| --- | --- |
| `Time (ms)` | Model-sample time |
| `Stim`, `Trigger` | Source stimulus and protocol marker |
| `Vm1 (mV)`, `Vm2 (mV)`, `Vm3 (mV)` | Neuronal observations (soma and two presynaptic channels) |
| `Ca1 (uM)`, `Ca2 (uM)`, `Ca3 (uM)` | Simulated calcium concentration in µM |
| `F1 (a.u.)`, `F2 (a.u.)`, `F3 (a.u.)` | Held fluorescence values associated with the most recent frame |
| `FrameIdx`, `FrameTime (ms)` | Associated optical frame index and time; `-1` index before a frame is available |
| `Calcium event 1`, `Calcium event 2`, `Calcium event 3` | Binary flags for the events actually driving calcium |

The 17 headers above are the schema's required sample fields. Held fluorescence values are not independent measurements; never calculate optical sampling rate or observation count from the number of sample rows.

### Independent frame CSV (`run_frames.csv`)

| Exact headers | Meaning |
| --- | --- |
| `FrameIdx` | Consecutive frame index, starting at zero |
| `FrameTime (ms)` | Optical frame time on the model clock |
| `NearestSampleIdx` | Index of the model sample associated with the frame |
| `F1 (a.u.)`, `F2 (a.u.)`, `F3 (a.u.)` | Fluorescence observations |
| `SourceSampleTime (ms)` | Time of the source sample used for the observation |
| `DF/F0 1 (%)`, `DF/F0 2 (%)`, `DF/F0 3 (%)` | Recorded normalised fluorescence as percentages |

The 10 required frame fields retain the distinction between the requested frame schedule and the model sample at which the state was observed. For optical inference, use the independent frame table. See [Calcium imaging simulation](../user-guide/fluorescence-imaging-sim.md) for the observation model and [Calcium imaging analysis](fluorescence-analysis.md) for the analysis pathway.

### Imaging metadata and validation

The JSON sidecar declares `schema_version: 2`, `source` (`spikeling` or `emulator`), `imaging_params`, `sample_interval_ms_fallback`, `n_samples`, `n_frames`, and the ordered schema header lists in `columns.samples_csv` and `columns.frames_csv`. It records acquisition settings, event provenance, known timing interruptions, transport pauses and baseline information. `imaging_params.frame_rate` is in Hz even though the GUI control displays kHz. The current writer includes `file_sha256.samples_csv` and `file_sha256.frames_csv`.

The loader checks the declared columns and counts, positive finite sample interval and frame rate, finite increasing time axes, sequential frame indices, valid sample cross-references, and binary calcium events. Source sample and held frame timestamps are checked against the referenced tables (absolute tolerance 0.000001 ms). When hashes are declared, both must match. Older schema-2 recordings without hashes remain supported with a warning. An empty frame table may load with a warning if consistent with the sample table; it is not useful for optical inference.

Sample and frame gaps are evaluated independently against the declared fallback sample interval and requested frame period, respectively, using a factor of 1.5 and a small numerical tolerance. Known interruptions and mixed event provenance are additional warnings. Treat these warnings as scientific context, not merely cosmetic messages. Source flags from the conventional emulator do not necessarily represent numerical resets; inferred board Vm crossings are not measured calcium influx. Preserve the entire acquisition and do not infer reference events from fluorescence peaks.

## Extracellular recording: versioned session 1.0

The preferred format is a directory ending in `.spikeling` rather than a single CSV. Open its manifest using the application. The session contains chunked numerical arrays, JSON metadata and UTF-8 JSON Lines event datasets. Keep the whole directory intact, including optional native-event files.

### Numerical streams

The manifest declares `format: spikeling.extracellular`, version `{"major": 1, "minor": 0}`, `clock_domain: model_time` and a nominal rate of 10000 Hz. Arrays use little-endian float64 (`<f8`) in samples-by-channels layout, with aligned accepted rows across streams.

| Stream key | Columns in order | Units |
| --- | --- | --- |
| `broadband` | `E1`, `E2`, `E3`, `E4` | µV; synthetic pre-reference broadband |
| `processed` | `E1`, `E2`, `E3`, `E4` | µV; recorded processed contacts |
| `observations` | `main`, `aux1`, `aux2`, `stimulus`, `trigger` | mV, mV, mV, %, flag |
| `model_time` | `time` | ms |

Broadband is already a synthetic measurement generated by the model; it is not raw biological extracellular voltage. Keep it to permit offline recipe comparisons. The processed stream cannot be inverted in general to recover pre-reference broadband.

### Events, settings and segments

| Event kind | Interpretation |
| --- | --- |
| `waveform_launch` | Inferred source event that launches a synthetic waveform |
| `native_model_spike` | Source event supplied by the emulator where available; optional companion truth dataset |
| `trigger_rise`, `trigger_fall` | Trigger transitions |
| `contact_crossing` | Contact-level detection from processed voltage |
| `grouped_detection` | Temporally grouped contact crossings, not necessarily a sorted neuronal unit |

Public events and optional native-model flags are distinct datasets. The reader validates event sample, channel, stream, acquisition identity, segment, epoch and provenance. Availability of native events is explicit; missing truth is not a spike-free interval. Epochs identify settings changes, while segments and accepted spans describe acquisition boundaries and source timing. Native model ticks are available for the emulator, not the ordinary board stream. Hardware upstream continuity remains unknown.

The session writer normally uses 4096-row chunks and a 16-block bounded queue. The reader validates the format, schema major version, required features, stream descriptors, chunk shapes, dtypes, checksums, timing and event identities. The supported schema does not imply that arbitrary future minor-version extensions will be readable. Complete sessions must be distinguished from `.partial` directories; recovery can expose only a validated prefix, and strict partial validation can reject corruption. Never relabel a partial directory as a complete recording. Keep the original failure evidence and report the recovered interval and incomplete status.

See [Extracellular simulation](../user-guide/extracellular-simulation.md) and [Extracellular analysis](extracellular-analysis.md). Legacy processed CSVs remain useful for inspection but lack the broadband, event and settings contracts required for full offline recipe comparison.

## Backward compatibility and integrity policy

| Input | Current loader behaviour | Scientific limitation |
| --- | --- | --- |
| Electrophysiology CSV with compatible headers, no sidecar | Loads | Settings and source not independently verified |
| Electrophysiology CSV with mismatched sidecar | CSV may load; metadata ignored with warning | Do not attribute sidecar settings to the data |
| Imaging schema 2 without hashes | Loads with warning if otherwise valid | Byte integrity not verified |
| Imaging with missing companion or mismatched declared digest | Rejected | Recover the original matching files; do not fabricate metadata |
| Extracellular complete session | Validated against manifest and committed records | Synthetic acquisition, source-specific limitations remain |
| Extracellular partial session | Validated prefix may be available | Incomplete, not equivalent to a successful capture |
| Legacy extracellular CSV | Limited inspection | No reconstruction of original broadband or full offline recipe comparison |

SHA-256 matching establishes consistency with a supplied digest, not authenticity, successful physical acquisition or correct scientific interpretation. Changing CSV line endings, formatting, headers or numeric precision changes the byte digest even when the displayed values appear identical. Save processed or converted data under a new name, record the parent recording identity and analysis settings, and keep the original file set untouched.

### Example: check a neuronal CSV sidecar in Python

This minimal check uses only the standard library. It is not a replacement for the application loader and does not check all schema fields or time continuity.

```python
import hashlib
import json
from pathlib import Path

csv_path = Path("run.csv")
meta_path = csv_path.with_suffix(".metadata.json")
metadata = json.loads(meta_path.read_text(encoding="utf-8"))
with csv_path.open("rb") as handle:
    digest = hashlib.file_digest(handle, "sha256").hexdigest()
if metadata.get("schema_version") != 1 or metadata.get("csv_sha256") != digest:
    raise ValueError("Unsupported or mismatched recording metadata")
print("CSV digest matches; scientific validation is still required.")
```

### Proposed acceptance checks

These are validation cases to execute on a disposable copy, not results from this source review.

| ID | Case | Expected evidence |
| --- | --- | --- |
| D6A-01 | Load CC and VC files | Correct headers, mode and units; mixed headers rejected |
| D6A-02 | Remove or mismatch neuronal sidecar | Legacy loading versus metadata warning distinguished |
| D6A-03 | Duplicate timestamp, nonfinite time, deliberate gap | Invalid time rejected; valid gaps retained |
| D6A-04 | Missing numeric observation or optional marker | Missingness retained, no invented zeros |
| D6A-05 | Imaging capture at reduced frame rate | Independent frame count, matching source indices and timestamps |
| D6A-06 | Modify imaging CSV on a copy or remove a companion | Integrity or missing-file error |
| D6A-07 | Complete and interrupted extracellular capture | Manifest validation, accepted bounds and recovery status |
| D6A-08 | Compare offline recipe on stored broadband | Original recording unchanged and event provenance retained |

Record the source version, loader version, file hashes, validation warnings, selected time interval, and processing parameters. See [Python quickstart](python-quickstart.md) for further independent analysis.

## Implementation references

All paths below refer to the immutable audit snapshot. For a different release, review the corresponding writer and loader rather than assuming the latest schema.

- [Electrophysiology recording loader](https://github.com/OpenSourceNeuro/Spikeling/blob/2f6d4c7/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/features/electrophysiology_data_analysis/recording.py) and [metadata](https://github.com/OpenSourceNeuro/Spikeling/blob/2f6d4c7/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/recording_metadata.py).
- [Stimulus schedule](https://github.com/OpenSourceNeuro/Spikeling/blob/2f6d4c7/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/stimulus_schedule.py).
- [Imaging writer](https://github.com/OpenSourceNeuro/Spikeling/blob/2f6d4c7/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/features/imaging/scope.py) and [imaging loader](https://github.com/OpenSourceNeuro/Spikeling/blob/2f6d4c7/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/features/imaging_data_analysis/recording.py).
- [Extracellular schema](https://github.com/OpenSourceNeuro/Spikeling/blob/2f6d4c7/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/features/extracellular/recording_schema.py), [writer](https://github.com/OpenSourceNeuro/Spikeling/blob/2f6d4c7/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/features/extracellular/session_writer.py) and [reader](https://github.com/OpenSourceNeuro/Spikeling/blob/2f6d4c7/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/features/extracellular/session_reader.py).
