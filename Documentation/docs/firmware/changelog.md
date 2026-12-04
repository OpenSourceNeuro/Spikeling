# Firmware changelog

This page tracks firmware source changes and their consequences for experiments and host compatibility. PCB revisions, firmware source commits, desktop release tags and hardware acceptance results are separate identifiers. See [Firmware overview](index.md) for target selection.

## Unreleased

The current development reference is [`dev_max` at d0414d92](https://github.com/OpenSourceNeuro/Spikeling/tree/d0414d929ed159027a60d3016fe23f8c4a1a94f5/Firmware), audited on 1 December 2026. The principal V3 firmware redevelopment is recorded in [880a8a5](https://github.com/OpenSourceNeuro/Spikeling/commit/880a8a5ce16cfddee19e04e9d481cd0cc8e24065) (30 November 2026, UTC). The following describes source behaviour, not a released binary or a completed hardware qualification.

### V2 modernisation (M1A)

[Commit `f98a4a0`](https://github.com/OpenSourceNeuro/Spikeling/commit/f98a4a098eeba516d5341a1c98c3f46869088215) archived the original V2.5 sketch byte-for-byte and created separate V3-derived skeletons for PCB v2.0–v2.4 and v2.5. At M1A, the source headers were inherited and both sketches deliberately rejected compilation pending hardware and UART adaptation. V3 and the desktop GUI are unchanged. No new V2 build, electrical calibration or hardware acceptance was claimed at M1A. See [Firmware overview](index.md).

### V2 modernisation (M1B–M1G)

Both original-ESP32 targets received board mappings, logical ADC/DAC I/O, provisional calibration, V2 indicator startup and capacity-checked 500000-baud UART. The maintainer's second clean compilation after `83b79eb` succeeded on both targets using Arduino CLI 1.6.0 and Arduino-ESP32 3.3.12, without reported warnings. V2.5 used 386623 bytes flash, V2 used 386635 bytes, both reported 24296 bytes global RAM. The temporary build gate has been retired. Physical acceptance starts with V2.5; older 5 V boards require electrical remediation. See the [M2 checklist](https://github.com/OpenSourceNeuro/Spikeling/blob/dev_max/Firmware/V2-M2-bring-up.md).

### Original V2 functional modernisation (H2–H8, 4 December 2026)

The original V2 target completed the firmware-only migration on representative V2.2-class hardware: shared UART/physical preset selection, static Charlieplex display, fixed nominal Current-In zero and low-input loss heuristic, and final optical sensitivity (40 counts, `I_full = 40.0f`). H7 recorded 246 PASS and 2 N/A. H8d reported successful builds of all three firmware targets; H8f reviewed the local source diff. The genuine V2.5 and V3 firmware sources were unchanged by these original V2 changes. V2.5 has separate M2.5 acquisition acceptance. Windows RC3 recorded 357 passing tests, 5 skipped, 114 passing subtests and 40/40 manual checks; final committed builds and native Linux/macOS qualification remain pending. Electrical approval of original 5 V interfaces is not established. See [Firmware overview](index.md) and the target acceptance records there.

### Added and changed in V3

| Area | Current development behaviour | Consequence for users and maintainers |
| --- | --- | --- |
| Architecture | Explicit control-source enums, separate current-clamp, noise, spike-I/O, validation and transport modules | Keep hardware mappings, immutable configuration and runtime state separate. |
| Conventional CC | Explicit numerical reset events; recovery initialised to `b*v_rest` at startup | A rendered +30 mV sample represents a reset event, not the internal post-reset Vm. |
| Axonal output | Distinct rising edges for consecutive spike events, requested minimum HIGH/LOW dwell of 10 us | Verify physical pulse timing; neither a rendered sample nor a GPIO request is a measurement. |
| Incoming synapses | Rising-edge interrupt counters, atomically consumed in batches | More than one event can be processed per model tick; events within a batch share model time. |
| STP and release | Each event advances STP and, when enabled, stochastic release; decay occurs once per tick | Do not assume one event per received sample or infer individual event timestamps. |
| Gaussian noise | Self-contained Box–Muller sampler with independent RNG and correct sigma scaling | Historical noise recordings and settings may not be quantitatively comparable. Gaussian library remains an archived V2.5 dependency. |
| Current-In | Independent wall-clock zero qualification, fixed learned zero during acquisition | Establish a genuinely neutral input before calibration. |
| Ownership | Physical/host and default/host sources; stale physical filters refreshed after handover | A host command of zero retains ownership; physical movement does not override it. |
| Clamp transitions | Independently stored CC command; entering VC inherits CC ownership and initialises holding from Vm | Returning to CC preserves its command; re-entering VC is not a restoration of an earlier holding setting. |
| Voltage clamp | Transactional state reset/backend selection; rejected solves retain the last valid membrane state and omit telemetry | Model protocol time advances on rejected steps; do not treat absent samples as zero current. |
| Stimulus | Common 5 percent activation threshold, waveform history reset on actual mode transition | Built-in settings persist; repeated custom commands preserve filter history. |
| Serial validation | Explicit accepted numerical domains and argument validation | Invalid commands should not transfer ownership or change the targeted parameter. |
| Status protocol | Dedicated AA 57 through AA 5C status frames, integrity checks and request IDs except receptor status | Use a matching GUI decoder; status data are observational, not scientific samples. |
| Acquisition | Non-blocking sample submission, capacity-aware status replies, cumulative BDG counters | Counters describe device-side events, not verified delivery or a complete missing-sample count. |
| Toolchain | Guarded hardware CDC path requires ESP32 Arduino core 3.3.12 | Preserve the exact core and board configuration for the audited build. |

See [Configuration](configuration.md), [Modes and features](modes-and-features.md) and [Serial protocol](serial-protocol.md) for the numerical and wire-level references.

### Compatibility and migration notes

- At the audited V3 baseline the original V2.5 was a separate ESP32/CP210x implementation with legacy PI voltage clamp. It is now archived. Do not flash V3 onto V2 hardware. Modernised V2 targets remain in development.
- Standard scientific frames remain AA 55 (18 bytes); extended VC frames remain AA 56 (20 bytes). Identical layout does not imply identical current units or scientific meaning across generations.
- In the historical V3 snapshot `b8657ae6`, pharmacology status also used AA 56. Current V3 uses AA 59 and the matching desktop decoder recognises it separately. The older parser and new firmware must not be presumed interoperable for status queries.
- `NO1`, `VCINFO`, `VCT`, `VCPR` and `PHQ` are not registered in current V3; the old VC1/VC2 diagnostic streams are retired. `VPID` is rejected and `VIL` is an alias for `VCL`. See the current command registry and [command reference](serial-protocol.md#command-set).
- The requested wall interval is 200–1,000,000 us; the normal GUI board-speed ceiling is x0.2 (500 us). Acceptance of a faster command is not evidence of sustainable acquisition. Model time remains 0.1 ms per tick.
- A validated serial connection and replay of configuration are not restoration of the complete numerical state. Treat a disconnect/reset as a potential discontinuity in an experiment.

### Resolved observations from the earlier audit

The following are source-level corrections relative to the historical `b8657ae6` snapshot, not new measurements or a claim that every regression has passed.

| Earlier observation | Current disposition |
| --- | --- |
| Incorrect Gaussian variance scaling and possible log(0) | Corrected sampler using open-interval uniform variates. |
| Post-reset voltage used for ordinary spike indication | Explicit reset event now drives rendered peak and axonal output. |
| Polled synaptic input could miss pulses between updates | Interrupt counting replaces polling, with bounded pending counts; physical capture still requires testing. |
| Unbounded stimulus, photodiode and synaptic retention commands | Explicit validation domains introduced. |
| Divergent built-in and custom optical thresholds | Common activation threshold. |
| Retained waveform history on mode change | Actual mode transitions reset history and pending marker. |
| Shared AA 56 status/scientific identifier | Dedicated AA 59 receptor-status response. |
| Limited numerical/ownership reporting | BST, BOW, BNV and BDG interfaces plus matching GUI handling. |
| Rejected VC solve could publish stale data | Rejected solver sample now omitted and counted. |

### Outstanding limitations and maintenance backlog

Priority here is a proposed maintenance order, not an assigned issue tracker severity or a release commitment. Existing identifiers FW-16 and FW-19 are retained from the [V3 developer reference](https://github.com/OpenSourceNeuro/Spikeling/blob/d0414d929ed159027a60d3016fe23f8c4a1a94f5/Firmware/Spikeling_V3/README.md).

| Priority | Outstanding item | Acceptance or next action |
| --- | --- | --- |
| High | Scientific frames have no CRC, sample sequence or device timestamp | Design a versioned protocol and matching decoder if exact gap detection is required; retain recording uncertainty meanwhile. |
| High | Quantitative hardware/numerical regression incomplete | Measure both VC backends, TTL pulse capture and throughput at supported speeds; retain actual results. |
| High | HH gate-table generator not found in audited source tree | Recover generation code and reproduce existing table before modifying kinetics or substep duration. |
| Medium | FW-16: pharmacology switching may adopt a legacy current tail or clear conductances | Specify reset/transition expectations and test deterministic and stochastic histories. |
| Medium | Overlong ASCII command lines may be truncated by bundled parser | Reject whole overlong lines in a coordinated future update; enforce length in host clients. |
| Medium | Partial host command writes and non-atomic configuration replay | Check enqueue results and reconciling actual board state; test fragmented and failed writes. |
| Medium | Current-In qualification cannot prove true electrical neutrality; optical baseline is ambient-dependent | Keep calibration assumptions visible and use measured references where required. |
| Medium | Trigger coalescing, bounded GPIO counters and polled buttons | Test relevant event rates and pulse durations; report overflow separately from missed interrupts. |
| Medium | BDG has no boot nonce, status replies can be omitted, scientific continuity unverified | Preserve conditional counter deltas and explicit unavailable status; do not infer missing data as zero. |
| Deferred | FW-19: Wi-Fi parity | Keep disabled until command validation, scheduling, VC and telemetry are reviewed. |
| Functional acceptance recorded; release pending | Original V2 and genuine V2.5 modernisation | H7 original V2 and M2.5 genuine V2.5 are separate results; original V2 electrical approval, broader V2.5 qualification, final source-based artifacts and cross-platform GUI qualification remain pending. |

Scientific caveats remain: drug concentrations and receptor dynamics are teaching-model parameters; STP and stochastic release are separate phenomenological processes; active VC and pharmacological CC are distinct models; ideal VC is not a physical amplifier. See [Modes and features](modes-and-features.md) and [Hardware calibration](../hardware/calibration.md).

## Release history

### Selected firmware development milestones

Dates are Git author dates in UTC, not release dates. This is a selected history of the V3 source, not a complete log of every change or a mapping from GUI tags to firmware builds.

| Date (UTC) | Commit | Development milestone |
| --- | --- | --- |
| 26 Nov 2026 | [3408569](https://github.com/OpenSourceNeuro/Spikeling/commit/3408569a0ebd52fbacbb4c6098afeba50c15825d) | Module reorganisation and USB handshake fix. |
| 26 Nov 2026 | [c76c70f](https://github.com/OpenSourceNeuro/Spikeling/commit/c76c70fcf973a01c8fed3f8d9543e6e0644205af) | Separate stimulus and telemetry modules; unify outputs and improve signal processing. |
| 27 Nov 2026 | [ff61dc7](https://github.com/OpenSourceNeuro/Spikeling/commit/ff61dc7ab35010e9f08adf1f71649696bc861a2e) | Clamp refactor and wall-time Current-In acquisition. |
| 27 Nov 2026 | [50bd02c](https://github.com/OpenSourceNeuro/Spikeling/commit/50bd02cd7d8960c4fc6fc2b9c3b51cc0edf484e9) | Preserve the acquired Current-In zero during stimulation. |
| 27 Nov 2026 | [8941d27](https://github.com/OpenSourceNeuro/Spikeling/commit/8941d274ed42a834192836a5553c8d70c5419898) | Indicator optimisation, PWM initialisation checks and telemetry protocol separation. |
| 29 Nov 2026 | [592f05d](https://github.com/OpenSourceNeuro/Spikeling/commit/592f05d06a2f6fd11d1f9d0d3c271d71879f36f7) | Separate immutable configuration from mutable state. |
| 29 Nov 2026 | [209c1a8](https://github.com/OpenSourceNeuro/Spikeling/commit/209c1a85a1fc4eb25a4cb54323ba18cde310507f) | Align minimum wall scheduling interval with GUI configuration. |
| 30 Nov 2026 | [880a8a5](https://github.com/OpenSourceNeuro/Spikeling/commit/880a8a5ce16cfddee19e04e9d481cd0cc8e24065) | V3 numerical robustness, acquisition and architecture refactor. |

### Published application releases

The repository's [release listing](https://github.com/OpenSourceNeuro/Spikeling/releases) was checked on 1 December 2026. The most recent non-prerelease entry listed was [v3.1.4](https://github.com/OpenSourceNeuro/Spikeling/releases/tag/v3.1.4), published 14 October 2026 UTC, with Linux, macOS and Windows desktop ZIP assets. This predates the November firmware refactor. It is not evidence that the audited firmware or its matching decoder is included in those assets. No independently verified firmware binary/version compatibility matrix is established by this audit. Consult release-specific source and validation evidence before selecting a firmware/GUI combination.

## Documentation acceptance

The D4 firmware documentation covers eight pages: [overview](index.md), [toolchain](getting-source-and-toolchain.md), [build and flash](build-and-flash.md), [configuration](configuration.md), [models](modes-and-features.md), [serial protocol](serial-protocol.md), [troubleshooting](troubleshooting.md) and this changelog. D4H reconciles the earlier source descriptions to the November V3 refactor while retaining explicitly historical notes and revision-specific hardware references.

Before accepting or publishing the documentation:

- [ ] Apply all intended documentation patches to the actual checkout; inspect `git diff --check` and the file list. Do not mix unrelated hardware or firmware changes into the documentation commit.
- [ ] Confirm the firmware and GUI source revisions match the documented reference, or review any later changes affecting units, commands, ownership or numerical behaviour.
- [ ] Run `python -m mkdocs build --strict` in the documented environment; review all warnings. Check rendered navigation, diagrams, tables, code examples and cross-reference anchors.
- [ ] Check the hardware/setup pages and general firmware README for matching board, library and calibration instructions.
- [ ] Run the appropriate build, upload, numerical, protocol and hardware acceptance checks in [Build and flash](build-and-flash.md), [Serial protocol](serial-protocol.md) and [Troubleshooting](troubleshooting.md). Record pass, fail, pending or not applicable per test, not a blanket pass.
- [ ] Identify the exact source revisions and validation evidence in release notes; publish only the supported combinations and retain outstanding limitations.

Documentation completion is not firmware release acceptance. Local MkDocs rendering, compilation and live hardware regression require the actual build environment and board. This documentation audit does not certify electrical specifications, scientific performance or data continuity.
