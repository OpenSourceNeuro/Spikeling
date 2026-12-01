# Developer notes

Contributor-facing notes: architecture, modules, and coding conventions. Use the [desktop architecture overview](index.md) for startup and package relationships, [Features](features.md) for scientific capabilities, and [Performance, acquisition and rendering](performance-tips.md) for timing and worker ownership.

## Code structure

The desktop source lives in `Software/GUI - PyQt6-PySide6/`; the active Qt binding is PySide6. The following responsibility map is based on [revision `2f6d4c7`](https://github.com/OpenSourceNeuro/Spikeling/tree/2f6d4c7/Software/GUI%20-%20PyQt6-PySide6). It complements, rather than replaces, the detailed architecture and backend references on this site.

| Location relative to the GUI directory | Responsibility |
| --- | --- |
| `Main.py`, `spikeling_gui/splash.py` | Application entry and initial presentation |
| `spikeling_gui/main_window.py`, `navigation.py` | Main-window lifecycle, feature wiring and workspace navigation (both modules inside the package) |
| `spikeling_gui/features/` | Feature controllers, simulation models, analysis and tutorials |
| `spikeling_gui/hardware/` | Serial ownership, discovery, decoding and connection supervision |
| `spikeling_gui/plotting/`, `widgets/` | Shared plotting and control infrastructure |
| `spikeling_gui/appearance/`, `preferences.py` | Theme, dialogs, language and non-experimental preferences |
| `spikeling_gui/ui/forms/`, `ui/generated/` | Designer source and generated Qt Python code |
| `spikeling_gui/paths.py`, `recording_metadata.py` | Asset/data resolution and neuronal recording provenance |
| `spikeling_gui/neuron_csv.py`, `neuron_presets.py`, `speed_model.py`, `stimulus_schedule.py` | Shared parameter, timing and protocol conventions |
| `spikeling_gui/updates/`, `version.py` | Release discovery, installation and embedded version |
| `tests/`, `tests/fixtures/` | Regression tests and committed test data |
| `resources/`, `translations/`, `Data/` | Bundled assets, language catalogues and portable data; see [Packaging](packaging.md) for the distinction |

### Where to make a change

- Modify Designer forms for layout changes and regenerate affected Python files with the matching PySide6 tools. Review the generated diff and preserve resource imports; do not put experimental behaviour into generated code.
- Place widget binding, unit conversion and UI state handling in the relevant controller or shared widget. Keep numerical operations separate from widget access where feasible so deterministic model tests can exercise them directly.
- Use stable preset IDs, protocol tokens and schema fields rather than translated display labels as scientific identifiers. See [Settings, themes and language](settings-themes-language.md).
- Reuse the shared serial manager for board interaction. Do not introduce a second serial owner for an additional workspace.
- Resolve bundled assets through `resource_path()` and writable data through the application path helpers. Do not assume the working directory is the install directory.
- Treat a change to units, sample clocks, event definitions or persistence schemas as a scientific interface change. Record the compatibility implications and add regression cases before changing downstream consumers.

Use [Install](install.md) to prepare a source environment and [Testing and CI](#testing-and-ci) below to select the relevant checks. Update the operational guide and technical reference when behaviour changes; retain immutable source links for claims reviewed against a specific revision.

## Hardware communication and experimental backends

This section describes the desktop implementation, not a second specification of the firmware wire protocol. Read it with the [GUI architecture](index.md), [feature inventory](features.md), [firmware serial protocol](../firmware/serial-protocol.md) and [firmware troubleshooting](../firmware/troubleshooting.md). Source audit: [`7c4507b8`](https://github.com/OpenSourceNeuro/Spikeling/tree/7c4507b8b780d0c1ae152250289fa007e9adf08a) on `dev_max`. The V2/V2.5 hardware-mapping work in that revision does not constitute qualification of those boards with this GUI.

### Serial transport and device discovery

The desktop application has one shared `SerialPortManager` instance. It owns a `QSerialPort`; Qt signals deliver serial input without a blocking polling loop in the feature controllers. The connection supervisor manages the selected-device lifecycle. Opening a port, observing a scientific sample, applying a configuration and verifying acquisition continuity are different operations.

| Source module | Responsibility |
| --- | --- |
| [`hardware/spikeling_discovery.py`](https://github.com/OpenSourceNeuro/Spikeling/blob/7c4507b8b780d0c1ae152250289fa007e9adf08a/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/hardware/spikeling_discovery.py) | Enumerate and rank plausible USB serial devices, represent their identity |
| [`hardware/connection_supervisor.py`](https://github.com/OpenSourceNeuro/Spikeling/blob/7c4507b8b780d0c1ae152250289fa007e9adf08a/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/hardware/connection_supervisor.py) | Manual session initiation, open probation, liveness checks, same-identity recovery |
| [`hardware/serial_manager.py`](https://github.com/OpenSourceNeuro/Spikeling/blob/7c4507b8b780d0c1ae152250289fa007e9adf08a/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/hardware/serial_manager.py) | Serial port configuration, byte stream decoder, scientific and status signals, command submission |
| [`hardware/protocol.py`](https://github.com/OpenSourceNeuro/Spikeling/blob/7c4507b8b780d0c1ae152250289fa007e9adf08a/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/hardware/protocol.py) | Adapt already decoded scientific vectors to named fields |
| [`hardware/acquisition_diagnostics.py`](https://github.com/OpenSourceNeuro/Spikeling/blob/7c4507b8b780d0c1ae152250289fa007e9adf08a/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/hardware/acquisition_diagnostics.py) | Decode BDG responses and compute conditional counter differences |
| [`features/neuron_interface/scope.py`](https://github.com/OpenSourceNeuro/Spikeling/blob/7c4507b8b780d0c1ae152250289fa007e9adf08a/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/features/neuron_interface/scope.py) | Selected-port UI, supervisor construction, state restoration, acquisition and status polling |

#### Discovery is not authentication

`QSerialPortInfo.availablePorts()` supplies the candidate descriptors. Null entries and ports without a matching rule are excluded.

| Confidence | Matching rule | Interpretation |
| --- | --- | --- |
| 2 | Case-insensitive product/description or manufacturer contains `spikeling` or `open source neuro` | Branded candidate |
| 1 | Vendor ID `0x303A` (Espressif) | Possible native ESP32 USB device |
| 0 | Vendor ID `0x10C4`, `0x1A86`, `0x0403` or `0x067B` | Possible CP210x, CH34x, FTDI or PL2303 bridge |

Generic bridges are included by default for older hardware; they are not necessarily Spikeling devices. No product-ID allowlist is applied. Candidates are sorted by a preferred USB serial-string match, decreasing confidence, then port name. The `SpikelingPort` value includes port name, system location, description, manufacturer, serial string, VID, PID and confidence. The port selector refreshes every 2000 ms; enumeration at startup does not open a port.

Use the serial string for reconnecting to the same selected identity, not the COM number alone. An absent, duplicated or misleading USB serial string weakens identity guarantees. Matching a descriptor and decoding a scientific frame is not cryptographic device authentication or firmware version negotiation.

#### Port configuration and receive path

| Setting | Desktop implementation |
| --- | --- |
| Nominal baud | 500,000 |
| Serial format | 8 data bits, no parity, 1 stop bit, no flow control |
| Modem lines on supervised open | DTR asserted, RTS deasserted |
| Initialisation | Clear Qt buffers in both directions and clear host parser/cache |
| Serial receive | `readyRead` → `readAll()` → append to byte buffer → decode available frames |
| Recent decoded data | `deque(maxlen=1000)` and last valid sample, protected by a `QMutex` |

The nominal baud is significant for external USB-UART hardware; do not infer native USB throughput from that setting. DTR/RTS wiring is hardware-dependent, especially for bridges with auto-reset circuits. The cache is a rolling convenience buffer, not a recording queue or an end-to-end loss detector. Qt event-driven input does not imply a dedicated acquisition thread; the mutex alone does not establish that the manager can safely be called from arbitrary threads.

```mermaid
flowchart TD
    A[QSerialPort readyRead] --> B[Append bytes to persistent parser buffer]
    B --> C[Find earliest recognised header]
    C --> D{Complete frame available?}
    D -->|No| E[Keep incomplete data for next callback]
    D -->|Yes| F{Scientific or status?}
    F -->|Scientific| G[Decode signed fields and optional command]
    F -->|Status| H[Validate version and integrity fields]
    H -->|Valid| I[Emit dedicated status signal]
    H -->|Invalid| J[Discard one byte and rescan]
    G --> K[Update recent sample cache]
    K --> L[Emit sample_received then data_received]
    J --> C
    I --> C
    L --> C
```

The decoder searches the eight recognised two-byte headers (`AA 55` through `AA 5C`), discards bytes before the earliest match, and waits for that frame's fixed length. If there is no header it retains the last byte in case a header straddles callbacks. Invalid status frames advance by one byte instead of consuming the whole candidate. A callback can carry part of a frame, one frame or many frames; it is not a sample boundary. Scientific frames have no checksum, sequence number or device timestamp, so a dropped or inserted byte can produce false synchronisation and apparently valid samples. Recovery is best effort rather than a guarantee of correct alignment.

| Signal | Payload and intended use |
| --- | --- |
| `sample_received` | Eight scientific values plus optional applied voltage-command value (or `None`); emitted first |
| `data_received` | The same eight values without the optional command; live consumers and connection probation |
| `indicator_status_received` | Request ID, LED and buzzer enable states |
| `ownership_status_received` | Request ID, host ownership mask and context |
| `numerical_status_received` | Request ID, group and numerical settings |
| `pharm_status_received` | Receptor IDs, flags and gains |
| `acquisition_diagnostics_received` | Decoded BDG snapshot |
| `connection_changed` | Port-handle open/close state, not validated scientific readiness |
| `device_lost` / `error_occurred` | Unexpected loss / serial or processing error information |

Subscribe to only one scientific signal for a given recording path; connecting both to the same accumulator would count each frame twice. The status paths do not append scientific samples. Use the [wire-format reference](../firmware/serial-protocol.md) for field layouts, lengths, checksums and unit interpretation. The eight-field vector carries neither clamp mode nor model time. `parse_spikeling_packet` accepts a vector with at least eight fields, or at least nine interpreted as timestamp-prefixed; it truncates extra fields and does not check finiteness itself. This is a convenience adapter, not strict input validation. The feature consumer must validate shape, finite values and provenance (hardware versus emulator) before using it. In VC the current field is clamp current, not conventional CC total current.

#### Connection supervision and recovery

```mermaid
stateDiagram-v2
    [*] --> IDLE
    IDLE --> SEARCHING: User selects port and clicks Connect
    SEARCHING --> SEARCHING: Settle, open, probation or retry
    SEARCHING --> CONNECTED: Scientific sample observed
    CONNECTED --> LOST: Unexpected loss with serial identity
    LOST --> LOST: Wait for identity, reopen and probation
    LOST --> CONNECTED: Scientific sample observed
    CONNECTED --> IDLE: Loss without serial identity
    SEARCHING --> IDLE: Disconnect
    CONNECTED --> IDLE: Disconnect
    LOST --> IDLE: Disconnect
```

The four public states do not include a separate probation state. The supervisor stores a probationary port internally while it waits for scientific traffic. The same loss handler can also act during initial searching: with a serial identity it enters `LOST`, without one it returns to `IDLE`. Opening a silent port or receiving only a status reply does not complete the handshake.

| Timing or threshold | Value |
| --- | --- |
| Supervisor enumeration poll | 750 ms |
| Driver settle delay | 900 ms on Windows; 400 ms otherwise |
| Scientific sample handshake timeout | 2500 ms |
| Consecutive failed attempts before intervention hint | 4 |
| Port selector refresh | 2000 ms |

1. `start(port)` is accepted only from `IDLE`. It pins the selected USB serial string, starts polling and searches for that candidate. Without an identity the initial selection uses the port name.
2. A delayed open checks that its attempt generation and selected descriptor are still valid. The manager configures the port and clears buffers. The supervisor sends `CON` and starts the handshake timer. Current V3 `CON` resets stream-extension negotiation; it is not a reset of the numerical model, a proof of board identity or a guaranteed LED flash.
3. The first decoded scientific sample completes probation. Registered restorers replay GUI parameters before the supervisor sends `VCSTRM` and announces `CONNECTED`. Replay errors are logged; this is not an acknowledged atomic configuration transaction. Older firmware may ignore unsupported commands.
4. A handshake timeout closes the port and records a failed attempt. Repeated failures produce an intervention hint, not a hard retry limit. No alternate board is probed automatically.
5. A fatal serial error or failed enumeration liveness check closes the link. If the selected identity is available, polling attempts recovery of that same identity even when its port name changes. Without one, the supervisor stops and requires another explicit user selection. The liveness check is not a continuous scientific-sample watchdog: a still-enumerated but silent device can remain in `CONNECTED`.
6. `stop()` stops both supervisor timers, invalidates delayed callbacks, clears selected identity and closes the port. No further automatic reconnect should occur until another manual Connect. This differs from unexpected loss during a requested session.

The initial port-handle `connection_changed(True)` signal precedes successful probation. Consumers that need scientific readiness should use the supervisor state, not `is_open` alone. Likewise, a successful command write is a host enqueue result, not a board acknowledgement: ordinary writes accept a positive byte count, whereas the BDG request path requires the full encoded length. The command-dispatch and ownership reconciliation details are covered in the next communication subsection.

#### Diagnostic and maintenance boundaries

- Use the [Quickstart troubleshooting](../quickstart/troubleshooting.md) and [firmware troubleshooting](../firmware/troubleshooting.md) for the operator workflow. Keep GUI revision, firmware revision, OS, USB identity, failure message and observed connection state in the report.
- The first scientific frame can be a false sync; there is no explicit capability/version handshake. Do not equate transport compatibility with validated model behaviour, particularly for the ongoing V2 migration.
- A validated connection can lose samples upstream of the parser. The hardware timeline reconstructed from received rows is nominal model time. Cache length, zero error messages and zero diagnostic counter deltas do not prove continuity. See [Recording and export](../user-guide/recording-and-export.md).
- `connection_supervisor.py` still describes automatic initial connection in its module docstring, and the `CON` write comment describes an older LED cue. The implementation and current firmware semantics take precedence. Review those comments during a code maintenance pass.
- Preserve the single port owner and explicit manual connection intent. A future refactor should add strict vector validation, identity ambiguity handling, bounded scientific-silence detection and capability negotiation with matching firmware changes. These are proposed improvements, not features of the current implementation.

#### Proposed desktop transport regression checks

Use a fake manager, controlled enumeration and deterministic byte streams for the host checks, then repeat applicable tests on supported operating systems and hardware. These are proposed acceptance cases, not test results. No dedicated serial/connection/discovery test module was identified by filename under the current GUI tree; this is not proof that other tests provide no coverage.

| ID | Scenario | Expected observation |
| --- | --- | --- |
| D1-01 | Launch GUI with a board already plugged in | Enumerate only; no port open or parameter write before Connect |
| D1-02 | Brand, Espressif, bridge and unrelated descriptors | Correct scores, filtering and deterministic ordering; no automatic probe of unrelated devices |
| D1-03 | Split headers and frames at each byte boundary; coalesce mixed frames | Exactly one scientific emission pair per intact sample; status routed separately |
| D1-04 | Leading garbage and invalid status checksum before a good frame | Best-effort resync, invalid status not emitted |
| D1-05 | Partial scientific frame or header-like payload after byte loss | Characterise failure/recovery; do not claim corruption detection |
| D1-06 | Silent open or status-only traffic | No `CONNECTED`; close on handshake timeout and retry selected target |
| D1-07 | Valid sample after open | Restore configuration, send `VCSTRM`, then publish connected state |
| D1-08 | Disconnect during delayed open or probation | Cancel session; no stale delayed reopen |
| D1-09 | Unexpected loss; same serial returns on another port | Reconnect to that identity; no switch to another candidate |
| D1-10 | Loss without serial identity | Return to manual selection; do not reopen by recycled COM number |
| D1-11 | Stop or restart acquisition repeatedly | No duplicate subscriptions, stale buffered samples or automatic reconnect after explicit stop |
| D1-12 | Fatal versus nonfatal serial error and silent enumerated device | Fatal loss follows lifecycle; nonfatal error is reported; document current silence limitation |
| D1-13 | Short host write and unsupported command | Distinguish enqueue result from command acceptance; BDG requires full enqueue |
| D1-14 | Both decoded scientific signals and live feature subscribers | No double recording; source-specific readiness and recording boundaries respected |

### Command dispatch, ownership and board-state reconciliation

Source audit: [`15ef0a970`](https://github.com/OpenSourceNeuro/Spikeling/tree/15ef0a97091b0125cacbeb78e13203bdc0932c02). The GUI distinguishes user intent, queued commands, reported board values and confirmed local presentation. A serial write is not a firmware acknowledgement; a reported value is not a new command. See the [firmware configuration](../firmware/configuration.md) and [serial protocol](../firmware/serial-protocol.md) for wire units and accepted domains.

| Source module | Responsibility |
| --- | --- |
| [`widgets/sliders.py`](https://github.com/OpenSourceNeuro/Spikeling/blob/15ef0a97091b0125cacbeb78e13203bdc0932c02/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/widgets/sliders.py) | `SliderBinding`: editable position, validation, scheduled apply, release and silent presentation APIs |
| [`neuron_interface/page.py`](https://github.com/OpenSourceNeuro/Spikeling/blob/15ef0a97091b0125cacbeb78e13203bdc0932c02/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/features/neuron_interface/page.py) | Construct commands, apply presets, configure clamp and peripheral bindings |
| [`neuron_interface/scope.py`](https://github.com/OpenSourceNeuro/Spikeling/blob/15ef0a97091b0125cacbeb78e13203bdc0932c02/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/features/neuron_interface/scope.py) | Restore configuration, poll board status, pair observations and coordinate presentation |
| [`physical_readouts.py`](https://github.com/OpenSourceNeuro/Spikeling/blob/15ef0a97091b0125cacbeb78e13203bdc0932c02/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/features/neuron_interface/physical_readouts.py) | Convert physical values into passive text without changing editable values |
| [`override_reconciliation.py`](https://github.com/OpenSourceNeuro/Spikeling/blob/15ef0a97091b0125cacbeb78e13203bdc0932c02/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/features/neuron_interface/override_reconciliation.py) | Confirm representable peripheral overrides per binding |
| [`operating_reconciliation.py`](https://github.com/OpenSourceNeuro/Spikeling/blob/15ef0a97091b0125cacbeb78e13203bdc0932c02/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/features/neuron_interface/operating_reconciliation.py) | Confirm speed, preset identity and clamp context |
| [`hardware/serial_manager.py`](https://github.com/OpenSourceNeuro/Spikeling/blob/15ef0a97091b0125cacbeb78e13203bdc0932c02/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/hardware/serial_manager.py) | Submit writes, track mutating-write revision and noise amplitude knowledge, decode status |

#### User intent and configuration dispatch

`SliderBinding` keeps an integer command position distinct from its formatted display value and from any passive report. It exposes `applyRequested(int)` and `disableRequested()`; the default apply timer interval is 40 ms (individual bindings can configure it). `set_active()` represents an intentional override transition, `apply_current()` intentionally reapplies an active representable value, and `set_value(..., send=False)` updates local state without sending a command. Do not use the user-action API when reflecting a report. A focused or modified editor, active slider drag or pending command prevents reconciliation through `reported_state_busy()`.

The page handlers map controls to commands (`NOA`/`NO0`, `PG1`/`PG0`, `PD1`/`PD0`, `PR1`/`PR0`, `SG11`/`SG10`, `SD11`/`SD10`, the corresponding synapse-2 commands, `ST1`/`ST0`, `FR1`/`FR0`, `PC1`/`PC0`). The off command returns ownership to a physical or default source, not necessarily zero. Preserve the distinction between clamp mode, backend and patch ownership: send `VCM` before a mode-dependent `PC1`, and select `VCA` in VC. A fractional unrepresentable reported holding is not replayed as an integer placeholder.

Preset dispatch uses stable item data rather than translated labels. The built-in preset issues `NEU` with its ID; a custom preset issues `NE` and the enabled peripheral values or their release commands. Board CSV preflight validates finite parameter domains; enabled peripheral controls must fit their slider ranges before the preset sequence is submitted. Custom values are converted to integer slider positions, so the file is not necessarily replayed at full floating-point precision. Disabled overrides remain released. Multiple commands are sequential submissions, not an atomic transaction; acceptance by the firmware is not guaranteed by `write()` returning true. See [generator and playback details](features.md).

After the first scientific packet on an explicitly opened or recovered connection, the registered restorer sends `CON`, restores custom stimulus controller state, then invokes speed, model, patch, noise, photoreceptor, drug and synapse handlers in order and reapplies active stimulus frequency and strength bindings. The supervisor subsequently requests `VCSTRM`. This is a replay of GUI configuration, not a restored numerical checkpoint; a model command can reset neuronal state. Restorer exceptions are reported to the console and do not necessarily prevent a connected state. The earlier transport section defines the connection boundary.

#### Polling and observation pairing

| Query | Nominal cadence while connected | Interpretation |
| --- | --- | --- |
| `BST id` | 200 ms | Actual LED and buzzer enable bits |
| `BOW id` | 500 ms | Ownership mask and retained mode/context |
| `BNV id 0` | Alternating, about 1000 ms per group | Noise sigma/amplitude, photodiode and synapse values |
| `BNV id 1` | Alternating, about 1000 ms per group | Stimulus strength/period, patch, VC span, neuronal coefficients, speed and model ID |
| `PHS2 ?` | Optional on ownership poll | Receptor/gain status trace, not an ownership acknowledgement |
| `BDG id` | On demand, including recording boundaries | Separate acquisition diagnostic monitor |

The ownership timer issues BOW and the next BNV group in the same polling round. Each numerical group has independent pending IDs and miss counts. Valid responses must match the pending request for the connected session. After three missed ownership responses the ownership state is unavailable and passive readouts are cleared; after three missed responses of a numerical group its cached values are unavailable. A missing group breaks that group's candidate sequence. Ownership/context changes clear the reconciliation candidates. Connection-state changes reset pending observations and clear passive readouts. Polling is nonblocking; no exact response latency or atomic ADC sampling is implied.

The serial manager increments `control_write_revision` for mutating submissions even when enqueueing fails, provided the port is open. Single-line observational BST, BOW, BNV, PHS2 and BDG forms are excluded by token/arity classification. This is a host-local invalidation marker, not a board configuration version. For reconciliation, BOW must have arrived for the same polling round as BNV and the write revision must still match. Physical readout text can still be presented from a same-round pair even if that revision changed; such text is not adopted as an editable setting.

```mermaid
flowchart TD
    A[Ownership poll: capture write revision] --> B[Send BOW and alternating BNV]
    B --> C{Matching pending replies and same round?}
    C -->|No| D[Clear affected candidates and passive text]
    C -->|Yes| E[Present eligible physical values as passive text]
    C -->|Yes| F{Write revision unchanged?}
    F -->|No| G[Discard reconciliation candidates]
    F -->|Yes| H{Representable and controls not busy?}
    H -->|No| G
    H -->|Yes| I{Second equivalent observation?}
    I -->|No| J[Retain candidate for next matching poll]
    I -->|Yes| K[Adopt silently without serial command]
```

This diagram summarises ordinary override adoption; the clamp-specific read-only exception is described below. BOW and BNV are separate firmware responses, not a simultaneous snapshot. Physical knobs, physical switches and commands from outside the GUI can change between them. The 8-bit poll IDs wrap; the checks reduce stale-response risk but do not provide an unbounded unique transaction identity. BDG uses a separate request-lifetime policy.

#### Passive physical readouts

`physical_readouts()` is a Qt-independent formatter. `present_physical_readouts()` passes strings to `set_reported_text()`; inactive bindings may show them without moving the slider, enabling it, acquiring ownership or transmitting anything. Missing observations or an incompatible context restore the fallback display. Values below or above host command limits are not generally clipped.

| Physical source | Display convention |
| --- | --- |
| Noise | `σ` followed by `noise_sigma` to two decimals; not the host amplitude |
| Photodiode gain | `photo_gain * 10`, one decimal, in GUI-equivalent command units |
| Synaptic gains | `syn*_gain * 4`, one decimal, in GUI-equivalent command units |
| Built-in stimulus strength | Equal analogue/digital numerical values, rounded display |
| Built-in stimulus frequency | Rounded `10000 / (510 + 5 * stim_period_modifier)` Hz in model time when period is positive |
| CC patch | `cc_patch_current`, one decimal, in legacy model units |
| VC holding plus input | `vc_hold_mV`, one decimal if in range; raw-to-bounded text if outside -110 to +80 mV |

Do not interpret the gain readouts as percentages of potentiometer travel. The VC physical readout is the holding target before the Current-In increment; it is not the final applied voltage command. Built-in stimulus readouts are suppressed during custom playback or incompatible mode. A displayed frequency is not a measured physical output frequency.

#### Silent override and operating-state adoption

The ordinary override reconciler tracks a separate candidate for each binding. Its signature includes write revision, owner, source and position. Two consecutive matching eligible observations are required. The raw report multiplied by the conversion scale must lie within 0.001 of an integer position and that position must be within the actual slider range. This tolerance admits float32 roundoff rather than rounding arbitrary external commands. For default/physical ownership, adopt inactive state rather than copying the physical readout into the editable command position.

| Report field | Conversion to candidate slider position |
| --- | --- |
| `noise_gui_amp` | x1; only if local `noise_amplitude_known` is true |
| `photo_gain`, `photo_decay`, `photo_recovery` | x10, x100000, x1000 respectively |
| `syn1_gain`, `syn2_gain` | x4 |
| `syn1_decay`, `syn2_decay` | x1000 |
| `stim_strength_analog` | x1; analogue and digital reports must agree |
| `stim_period_modifier` | x-1 (slider direction is reversed) |
| `cc_patch_current`, `vc_hold_mV` | x1 in compatible clamp context |

A full enqueue of a valid local `NOA` amplitude in [0,100] establishes the local noise-amplitude knowledge flag; opening the port or a mutating noise command invalidates it. This flag does not establish board acceptance. The ordinary reconciler does not adopt overrides while custom playback runs and skips controls being edited. It does not impose a blanket recording lock; do not generalise the operating-state guard to all bindings.

Operating-state adoption uses independent confirmation keys for speed, model and clamp. Speed must exactly match a supported slider rung; model IDs 0–19 must match a unique combo item. For model ID -1, a matching selected custom CSV's a,b,c,d values are evidence of compatible coefficients, not file identity. Confirmation includes the reported resting voltage. Otherwise use the neutral `NE (-1)` placeholder, which is not a dispatchable preset. Operating-state adoption is disabled during recording and running custom protocols.

The clamp reconciler accepts CC or VC with the appropriate context and, in VC, only the holding-plus-input pathway. Direct and timed-step command sources cannot be mapped to the ordinary patch slider. A finite host holding that is fractional or outside the GUI slider range (-110 to +30 mV in VC) may still establish mode and ownership. In this case `reconcile_unrepresented_value()` displays the value read-only and disables the editor/slider while retaining explicit override release. Do not replay the internal placeholder position. A later representable report or explicit user release resolves the read-only state.

The silent APIs (`reconcile_reported_state`, `reconcile_unrepresented_value`, blocked widget changes and explicit toggle animation) must not issue board commands. Local display/value-change signals can still maintain GUI state. `BST` similarly updates LED/buzzer artwork and check state with signals blocked; those buttons use checked = OFF. Local indicator commands supersede pending status. An unanswered BST is not evidence that the hardware is disabled.

#### Existing tests and remaining acceptance checks

Dedicated regression tests for these status and ownership paths are present at revision `2f6d4c7`. Under `Software/GUI - PyQt6-PySide6/tests/`, `test_indicator_status.py`, `test_ownership_status.py`, `test_numerical_status.py` and `test_pharmacology_status.py` exercise valid/invalid status payloads and mixed fragmented streams. `test_operating_reconciliation.py`, `test_override_reconciliation.py` and `test_physical_readouts.py` exercise confirmation, revisions, representation, passive text and silent Qt updates; `test_neuron_preset_dispatch.py` checks language-independent preset identity and custom ownership. These are source-inspected tests, not newly executed results. See [Testing and CI](#testing-and-ci) for execution guidance and the wider regression inventory.

| ID | Proposed integrated regression | Expected observation |
| --- | --- | --- |
| D2-01 | Physical to host to physical for each control | Correct explicit commands; passive text never moves editable slider or reclaims ownership |
| D2-02 | Custom CSV with mixed override states | Enabled fields applied, disabled fields released, invalid enabled value rejected before model dispatch |
| D2-03 | Mutating write between BOW and BNV, including failed enqueue | No silent adoption from stale pair |
| D2-04 | Missing, delayed, invalid or wrong-ID report | Reject mismatched reports, clear candidates and expire affected cache after three missed polls |
| D2-05 | Two equal reports, then moving physical input or focused editor | Only eligible stable binding adopted; unrelated keys remain independent |
| D2-06 | Unequal stimulus strengths, unknown noise amplitude or fractional peripheral command | No unsupported host override adoption |
| D2-07 | External exact/unsupported DT and built-in/custom neuron changes | Exact supported state only; no preset reset from reporting; no invented CSV identity |
| D2-08 | External CC/VC transitions, direct and timed commands, fractional VC holding | Holding-plus-input only; valid unrepresented holding read-only; no placeholder replay |
| D2-09 | Active recording or custom protocol | Operating adoption blocked; ordinary override behaviour tested separately |
| D2-10 | Physical LED/buzzer toggle and delayed response after local write | Correct inverted check state, no echoed command or stale adoption |
| D2-11 | Disconnect during pending polling and reconnect | Old candidates cleared; state replay distinct from report-driven adoption |
| D2-12 | External control change between BOW and BNV or request-ID wrap | Characterise limitations; do not claim atomic snapshots or total stale-reply exclusion |

Maintenance proposals: introduce explicit command acceptance and capability/version negotiation, consider wider transaction IDs and board configuration revisions, and clarify which recording-time external control changes are supported. Validate the new tests in the pinned GUI environment and exercise handovers on each supported firmware target. No GUI or firmware implementation changes are part of this documentation phase.

### Firmware–emulator compatibility and shared experimental abstractions

Source reference: [`27d0115d`](https://github.com/OpenSourceNeuro/Spikeling/tree/27d0115d156ed56d0c729437e87543f5c2b89021). The scientific reference is the current V3 implementation, not a released desktop binary or a historical V2 sketch. The intervening V2 analogue-acquisition migration does not change the V3 or Python source. See [models and features](../firmware/modes-and-features.md), [configuration](../firmware/configuration.md), [feature inventory](features.md) and [recording and export](../user-guide/recording-and-export.md) for the corresponding user and firmware contracts.

The emulator is a separate numerical implementation, not a firmware interpreter. Matching widgets or parameter names do not prove numerical equivalence. Establish parity for shared scientific mechanisms, while retaining explicitly different physical and virtual input adapters. V2 and V2.5 are guarded development targets at migration stage M1C at this revision; their README files explicitly prohibit compilation/flashing. Neither target is qualified by this comparison. Consult the [V2](https://github.com/OpenSourceNeuro/Spikeling/blob/27d0115d156ed56d0c729437e87543f5c2b89021/Firmware/Spikeling_V2/README.md) and [V2.5](https://github.com/OpenSourceNeuro/Spikeling/blob/27d0115d156ed56d0c729437e87543f5c2b89021/Firmware/Spikeling_V2.5/README.md) migration notes before any target-specific acceptance.

#### Source and responsibility map

| Source | Responsibility |
| --- | --- |
| [`features/emulator/models.py`](https://github.com/OpenSourceNeuro/Spikeling/blob/27d0115d156ed56d0c729437e87543f5c2b89021/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/features/emulator/models.py) | Conventional and pharmacological CC, synaptic state, release, access-clamp and active gates |
| [`features/emulator/scope.py`](https://github.com/OpenSourceNeuro/Spikeling/blob/27d0115d156ed56d0c729437e87543f5c2b89021/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/features/emulator/scope.py) | UI snapshots, integration loop, virtual input routing, state transitions and downstream publication |
| [`features/emulator/controls.py`](https://github.com/OpenSourceNeuro/Spikeling/blob/27d0115d156ed56d0c729437e87543f5c2b89021/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/features/emulator/controls.py) | Local settings, presets, pharmacology, custom stimulus playback |
| [`CurrentClamp_functions.h`](https://github.com/OpenSourceNeuro/Spikeling/blob/27d0115d156ed56d0c729437e87543f5c2b89021/Firmware/Spikeling_V3/CurrentClamp_functions.h) | Conventional CC reset-event reference |
| [`VoltageClamp_functions.h`](https://github.com/OpenSourceNeuro/Spikeling/blob/27d0115d156ed56d0c729437e87543f5c2b89021/Firmware/Spikeling_V3/VoltageClamp_functions.h) | Configurable passive and active circuit solvers |
| [`Core_functions.h`](https://github.com/OpenSourceNeuro/Spikeling/blob/27d0115d156ed56d0c729437e87543f5c2b89021/Firmware/Spikeling_V3/Core_functions.h), [`SpikeIO_functions.h`](https://github.com/OpenSourceNeuro/Spikeling/blob/27d0115d156ed56d0c729437e87543f5c2b89021/Firmware/Spikeling_V3/SpikeIO_functions.h) | Input processing, per-event accumulation, rendering and physical edge capture |
| [`Pharmacology_functions.h`](https://github.com/OpenSourceNeuro/Spikeling/blob/27d0115d156ed56d0c729437e87543f5c2b89021/Firmware/Spikeling_V3/Pharmacology_functions.h), [`STP_functions.h`](https://github.com/OpenSourceNeuro/Spikeling/blob/27d0115d156ed56d0c729437e87543f5c2b89021/Firmware/Spikeling_V3/STP_functions.h), [`Noise_functions.h`](https://github.com/OpenSourceNeuro/Spikeling/blob/27d0115d156ed56d0c729437e87543f5c2b89021/Firmware/Spikeling_V3/Noise_functions.h) | Receptor, intrinsic, stochastic and plasticity reference mechanisms |

#### Conventional CC and event semantics (P-01)

Both implementations use a 0.1 ms sequential Euler update: recovery is advanced with the updated pre-reset voltage. V3 captures the boolean `v >= v_peak` before assigning the reset state, then renders a separate +30 mV peak when an event occurs. The -30 mV LED brightness endpoint is not a spike criterion. The emulator's `izhikevich()` instead resets before returning `v >= -30`, which can miss a mathematical reset (e.g. c = -65) or report a non-reset supra-threshold sample as an event. `GetData()` uses the returned flag for rendering, auxiliary-neuron synaptic transmission, rising-edge recording flags and forwarded optical events. Fix this contract first. The Neuron Generator already separates the reset event and displayed voltage, and is a useful independent reference; it does not simulate the entire board.

```mermaid
flowchart TD
    A[Integrate voltage and recovery] --> B{Voltage reaches reset criterion?}
    B -->|Yes| C[Capture event and reset internal state]
    B -->|No| D[Retain integrated state]
    C --> E[Render peak and publish event]
    D --> F[Render voltage with no event]
    E --> G[Event-aware downstream consumers]
    F --> G
```

This diagram describes the intended common event contract, not the current conventional emulator behaviour. A native event is not the same as a rendered voltage crossing or a detector crossing. Imaging consumes supplied emulator flags; extracellular waveform generation currently infers launches from Vm while retaining native flags separately. An event-contract change must therefore be tested through all consumers rather than only the soma trace.

#### Mechanism-by-mechanism comparison

| ID | Mechanism | V3 reference | Current emulator and implications |
| --- | --- | --- | --- |
| P-02 | Synaptic event batching | Interrupt-captured counts consumed at receiver tick; STP and release per event, decay once | Boolean rising edge of auxiliary flag; consecutive true steps coalesce. Use explicit events or counts at numerical boundary, not a voltage-level test. Hardware interrupt losses are separate from mathematical parity. |
| P-03 | STP | Event-time recovery of utilisation/resources, normalised first response, independent state | Same broad equations and per-synapse state. Compare prescribed event trains, including multiple events at one tick; do not infer equality from a single pulse. |
| P-04 | Release and pharmacology | Independent current/conductance representation, receptor selection, NMDA and presynaptic CaV control | Gain polarity selects receptor, APV toggle selects NMDA and conductance path, fixed CaV fraction 0.35. Common IC50 values, xorshift release family and normalised binomial scale do not establish parity. Compare deterministic and stochastic modes independently, and audit switching/tail continuity (FW-16). |
| P-05 | Gaussian noise | Zero-mean per-tick sample, sigma = 0.5 times effective amplitude; own Box–Muller RNG | NumPy standard normal multiplied by UI-derived sigma; independent auxiliary noise inputs. Host soma scaling matches the nominal V3 mapping algebraically: sigma = level/100 * 25 * 14/15 * 0.5. Compare empirical moments and autocorrelation, not identical random sequences. |
| P-06 | Photodiode | Baseline-corrected ADC observations, ten-sample mean, 400-count normalisation, adaptation | Virtual positive stimulus directly drives adapting current `0.01 * stimulus * gain * recovery`; no measured baseline or ADC window. Match a defined idealised optical input mapping before comparing adaptation. Physical sensor and calibration remain adapter concerns. |
| P-07 | Current-In | Learned ADC zero, model-time input filtering, dead zone and CC/VC unit conversion | Virtual cable maps stimulus to rounded counts, subtracts 273-count dead zone and scales to CC or VC; lacks the physical input IIR/zero acquisition. Compare at the decoded-current or command boundary, then separately characterise optional virtual cable dynamics. |
| P-08 | Passive VC | Configurable Cm, Rm, Ra, EL, compliance and ideal/access mode | Exact piecewise RC access solver with fixed defaults: 20 pF, 500 MΩ, 5 MΩ, -70 mV, ±20 nA. No independent ideal mode or equivalent parameter surface. Clamp current is a model-interval mean in nA, not an instantaneous electrode sample. |
| P-09 | Active VC | HH gates, split substeps, configurable clamp circuit, table or analytic rates, transactional rejection | Same Na/K conductances/reversals and nominal substep bound; cached analytic rates at voltage rounded to 0.01 mV. No equivalent explicit rejected-step/rollback contract in the Python step method. Compare default access solver first, then implement configuration and failure parity. |
| P-10 | Stimulus | Model-time built-in cycles; custom intensity hold/filter; direct and timed voltage commands | Shared cycle grid and intensity deadband/smoothing; emulator playback advances per integration step, board protocol by host received samples/confirmed command. Absolute voltage CSV not accepted by emulator. Test intended command and actual applied command separately. |
| P-11 | Transitions and configuration | Independent control ownership, retained CC/VC context and explicit model/clamp resets | Local revision tracking; `SyncModelSettings()` updates model/receptor states at GUI tick boundary. Compare rest voltage, model reset, STP/release seed changes, mode switches and effects on retained state. CSV a,b,c,d alone do not encode rest voltage or complete experiment. |
| P-12 | Time and observation | Requested wall scheduling, nominal model interval, quantised scientific stream without device sequence/timestamp | Fixed numerical steps scheduled from elapsed wall time, fractional carry, 100 ms elapsed cap; timestamp and model tick available in forwarded batches. Wall pacing and lost periods are not equivalent to executed model steps. Do not equate transport integrity with numerical correctness. |

The firmware and emulator both use 0.01 nA per legacy current unit for the VC input conversion. Compare in consistent units and signs, with the same clamp path and input configuration. Do not compare CC legacy current values directly with VC nA. V3 rejects invalid solver updates and omits the corresponding scientific sample; a rejected update must not be hidden by repeating a preceding sample in a future shared contract.

#### Proposed shared abstractions (design, not implemented)

Keep the two languages and hardware targets independent for now. A common scientific contract can be specified by parameter schemas, event definitions, state transitions and portable test vectors rather than sharing a binary or making the GUI depend on Arduino libraries.

| Boundary | Proposed contract |
| --- | --- |
| Model configuration | Explicit model ID, coefficients, initial state, units, parameter domains, solver and feature capabilities |
| Step input | Model tick, decoded currents/command, per-channel event counts, optional supplied stochastic variates |
| Step output | Internal Vm, rendered Vm, recovery, explicit soma event, auxiliary events, current components, validity |
| State transition | Defined reset and retention rules for presets, CC/VC, STP, release RNG and pharmacological representations |
| Observation adapter | Quantisation, host transport, physical ADC/TTL, virtual stimulus routing and timing provenance outside the numerical kernel |
| Recording | Record settings, actual command where available, event provenance and timing integrity limitations |

```mermaid
flowchart LR
    A[Physical input adapter] --> C[Shared scientific contract]
    B[Virtual input adapter] --> C
    C --> D[C++ reference implementation]
    C --> E[Python numerical implementation]
    D --> F[Portable test vectors]
    E --> F
    D --> G[Board output and telemetry adapter]
    E --> H[Emulator samples and event adapter]
```

This is a proposed architecture, not an existing shared implementation. Shared UI components such as `SliderBinding`, neuron CSV parsing, the speed model, step schedules, STP and release dialogs already provide useful conventions but cannot enforce numerical equivalence by themselves.

#### Recommended parity redevelopment order

1. Establish small deterministic reference vectors and explicit spike semantics; repair conventional CC before changing other mechanisms.
2. Separate event-driven synapse inputs from level-based edge detection and test native events through recording, imaging and extracellular simulation.
3. Reconcile STP, release, receptor representation and state transitions with the V3 configuration. Retain the known pharmacology-switching limitation until tested rather than asserting continuity.
4. Extend the emulator VC configuration and direct/step pathways; compare passive analytical cases before active-gate trajectories and failure behaviour.
5. Reconcile idealised photodiode and virtual Current-In mappings, custom stimulus scheduling and actual-command recording. Keep electrical calibration and real TTL timing in hardware-specific acceptance.
6. Run cross-backend numerical, statistical and end-to-end GUI tests, then qualify each supported hardware/firmware combination separately. Do not flash development-guarded V2 targets as part of this phase.

#### Proposed acceptance matrix

These are regression specifications, not executed tests. Use the existing Neuron Generator and GUI control tests where relevant; add independent model-level tests rather than making GUI widget manipulation the only numerical test harness. Establish numerical tolerances before testing, accounting for firmware precision, telemetry quantisation and solver approximations. The following cases use the executed model clock, not the nominal GUI refresh rate.

| ID | Case | Evidence required |
| --- | --- | --- |
| EP-01 | Single CC step crosses +30 mV and resets to -65 mV; another remains between -30 and +30 mV | Exactly one reset event for first case, no event for second, correct internal and rendered voltages |
| EP-02 | Drug-free deterministic CC on all 20 presets | Identical initial configuration; compare short trajectories, event indices and longer-term spike statistics within declared tolerances |
| EP-03 | Isolated, consecutive and multi-event synaptic inputs | Event counts preserved in common numerical interface, STP/release once per event and decay once per model step |
| EP-04 | Facilitation, depression, combined STP and reset | Event multipliers and recovered state agree for fixed event trains |
| EP-05 | Release and pharmacological receptor states | Fixed-seed test vectors where RNG contract matches; otherwise mean/variance and drug concentration response; switch/tail tests |
| EP-06 | Gaussian zero, intermediate and maximum amplitude | Exact zero at zero amplitude; compare mean, SD and serial correlation with statistical uncertainty |
| EP-07 | Positive/negative photodiode gain, optical step and recovery | Defined equivalent normalised input; compare adaptation and recovery; distinguish sensor preprocessing |
| EP-08 | CC Current-In, VC holding plus input and neutral command | Units, sign, dead zone, optional filter and actual command documented at each boundary |
| EP-09 | Passive access clamp and ideal mode | Analytical RC step, average current, compliance and parameter sweeps; ideal mode only once implemented |
| EP-10 | Active VC step, sodium/potassium blockade, rejected step | Gate and current trajectories with agreed precision; explicit failure and state-retention behaviour |
| EP-11 | Built-in and custom intensity, absolute voltage steps | Model-tick stimulus, trigger, intended/applied command and scheduled marker correspondence |
| EP-12 | Model/CC/VC transitions and custom preset | Correct initial/rest state, retained/reinitialised quantities, unsupported settings rejected or reported |
| EP-13 | Forward native events to imaging and extracellular modules | Native event identity preserved; inferred launch and detected crossings remain separately labelled |
| EP-14 | Recording and reconnect across hardware targets | Metadata and command provenance retained; transport gaps and board capabilities explicit; independent hardware qualification |

The proposed backend maintenance roadmap prioritises correctness of event and numerical contracts over implementation consolidation. Remaining differences require model regression and hardware acceptance; a shared teaching interface is not a claim of quantitative equivalence.

## Signals/slots patterns

### User intent and observed state

Qt signal handlers can change local model state, submit a serial command, or merely update presentation. Keep these responsibilities distinguishable. `navigation.py` binds the main-neuron combo boxes through their user-activation paths (the emulator binding itself is in its controls controller); auxiliary emulator presets retain explicit Apply actions. Programmatic selection is not equivalent to a user activation.

The shared slider binding in `widgets/sliders.py` uses a timer, signal blocking and explicit send/apply paths. `set_value(..., send=False)` is suitable for silent presentation updates where appropriate. Follow the binding's existing validation and formatting rather than adding a second handler that bypasses it. Verify the semantics of each binding before reusing it for a physical command.

```python
from PySide6.QtCore import QSignalBlocker

# Illustrative pattern for updating presentation from a reported state.
with QSignalBlocker(toggle):
    toggle.setChecked(reported_enabled)
```

This pattern suppresses Qt notifications from the blocked object for the scope of the blocker; it does not itself reconcile command queues or establish that a firmware value is current. Do not manually invoke a sending handler after a status-only update. Preserve request identity, ownership, clamp context and invalidation rules from the preceding communication sections.

| Situation | Recommended boundary |
| --- | --- |
| User changes an enabled override | Validate the value, then submit through the existing binding/command path |
| Firmware reports an effective state | Update the appropriate confirmed state and presentation without echoing a command |
| Programmatic preset or language change | Preserve stable identifiers and avoid accidental command emission |
| Source is disconnected or status is stale | Invalidate confirmation according to the connection lifecycle; do not infer applied state from a widget |
| Long numerical or file operation | Use an appropriate worker when needed, with bounded inputs and result ownership |

### Thread affinity, callbacks and shutdown

`hardware/serial_manager.py` owns `QSerialPort` and binds its `readyRead` and `errorOccurred` signals. It exposes scientific sample signals and separate status signals; consumers should subscribe to the correct contract rather than parse status text as a sample. Qt timers, signal delivery and queued GUI callbacks are not evidence of background execution.

Keep widgets on the GUI thread. If work runs elsewhere, use immutable snapshots or explicit ownership of copied buffers and deliver results back through an appropriate GUI-thread callback. The extracellular analysis controller's cancellation and generation-token mechanism is an example of rejecting stale results; its writer uses bounded queued blocks. Do not assume these mechanisms are implemented in every feature. See [Performance](performance-tips.md) for actual acquisition and recording execution paths.

Connect feature handlers once for the intended lifetime. Where a subscription is transient, disconnect the specific connection when that source is released; avoid broad disconnection that removes another consumer's handler. Do not leave a recurring callback referring to a replaced controller or invalid source. During close, respect recording finalisation and failure recovery before releasing resources; test reconnect, repeated page visits and shutdown with work pending. The existing close coordination is described in the [architecture overview](index.md); complete shutdown acceptance still requires runtime tests.

## Testing and CI

### Existing regression inventory

The [test directory at `2f6d4c7`](https://github.com/OpenSourceNeuro/Spikeling/tree/2f6d4c7/Software/GUI%20-%20PyQt6-PySide6/tests) contains both `unittest.TestCase` suites and pytest-style tests/fixtures. The following inventory is by responsibility, not a claim that every mechanism has complete coverage or that the suite has just passed.

| Domain | Representative files or families |
| --- | --- |
| Transport and status | `test_indicator_status.py`, `test_ownership_status.py`, `test_numerical_status.py`, `test_pharmacology_status.py` |
| State reconciliation | `test_operating_reconciliation.py`, `test_override_reconciliation.py`, `test_physical_readouts.py` |
| Presets and generator | `test_neuron_preset_dispatch.py`, `test_neuron_generator_phase1.py` |
| Imaging analysis | `test_imaging_data_analysis_phase1.py`, `test_imaging_data_analysis_processing.py`, `test_imaging_data_analysis_align.py`, `test_imaging_data_analysis_compare.py`, `test_imaging_data_analysis_transients.py`, `test_imaging_data_analysis_inference.py` |
| Extracellular | `test_extracellular_acquisition.py`, `test_extracellular_geometry.py`, `test_extracellular_recording.py`, `test_extracellular_session.py`, `test_extracellular_offline_processing.py`, `test_extracellular_offline_analysis.py`, `test_extracellular_offline_ui.py`, `test_extracellular_spatial_bank.py` |
| Language and appearance | Workspace-specific `*_localisation.py` tests (with `test_` prefixes), `test_french_pilot.py`, `test_german_localisation.py`, `test_tengwar_catalogue.py`, `test_localisation_completion.py` |
| Guided tutorials | `test_tutorials_phase1.py`, `test_tutorials_phase2a.py`, `test_tutorials_phase2a_appearance.py` |

Committed extracellular fixtures include `fixtures/extracellular/analytic-regression-v1/` and `fixtures/extracellular/phase3c-launches-v1.json`. Treat fixture manifests and expected outputs as part of the scientific test contract. Do not regenerate them to conceal a numerical regression; explain changes to reference assumptions and retain the original baseline when needed.

### Run tests locally

Use a disposable source environment, separate from the documentation environment and production recordings/preferences. The release reference is Python 3.12. Install the runtime requirements and pytest (pytest is not a runtime dependency in `requirements.txt`). Record the exact test dependency versions; the current repository does not supply a complete test lockfile.

From the repository root in PowerShell, with Python 3.12 available via the Windows launcher:

```powershell
Set-Location 'Software/GUI - PyQt6-PySide6'
py -3.12 -m venv .venv-test
$python = '.\.venv-test\Scripts\python.exe'
& $python -m pip install -r requirements.txt pytest
& $python -m pip check
& $python -m pytest --collect-only -q tests
& $python -m pytest -q tests
```

For a focused check after changing status or preset handling:

```powershell
& $python -m pytest -q tests/test_ownership_status.py tests/test_neuron_preset_dispatch.py
```

On Linux/macOS, from the GUI directory, use the corresponding virtual-environment interpreter:

```sh
python3.12 -m venv .venv-test
.venv-test/bin/python -m pip install -r requirements.txt pytest
.venv-test/bin/python -m pytest -q tests
```

For headless Linux, `QT_QPA_PLATFORM=offscreen .venv-test/bin/python -m pytest -q tests` may allow Qt widget tests to run. This does not substitute for an actual display, platform integration or USB hardware check. Some tests construct `QApplication`, use mocks, temporary paths or fixtures; inspect a test's prerequisites before treating a skipped or failed run as conclusive. Keep local test environments and generated files out of commits. Save the command, exit code, pass/fail/skip counts, source commit, interpreter, OS and dependency versions with the acceptance record.

### Continuous integration and release gates

At the audited revision the [desktop build workflow](https://github.com/OpenSourceNeuro/Spikeling/blob/2f6d4c7/.github/workflows/build.yml) builds and packages the three platform executables, checks selected sources and collected modules, and validates ZIP integrity. The separate [documentation workflow](https://github.com/OpenSourceNeuro/Spikeling/blob/2f6d4c7/.github/workflows/docs.yml) runs a strict MkDocs build. Neither runs the complete Python GUI regression suite. See [Packaging](packaging.md) for current release limitations and proposed acceptance gates.

| Acceptance level | Required evidence |
| --- | --- |
| Source review | Relevant code, units, lifecycle and schema checked against a named commit |
| Automated regression | Test collection and results with skips/failures documented |
| Interactive GUI | Real display, controls, navigation, recording and error handling |
| Frozen package | Launch from extracted release, resources, writable paths and version |
| Hardware | Explicit board/firmware combination, electrical setup, connection and acquisition tests |
| Scientific validation | Model-time traces, event definitions, analytical or reference cases and declared numerical tolerances |
| Documentation | Strict MkDocs build and affected pages visually inspected |

For future CI work, introduce a dedicated regression job with an explicit test dependency specification, suitable Qt platform support and retained failure reports; qualify native executables and hardware separately. Do not present a green packaging job as scientific or hardware acceptance. No new test execution or workflow change accompanies these developer notes.
