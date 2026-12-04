# Legacy V2 firmware migration — hardware and scientific acceptance

**Status (2026-12-04): H7 functional acceptance and local Windows RC3 acceptance complete; source consolidation and public release qualification remain open.**

This record concerns `Firmware/Spikeling_V2`, the firmware target intended for original V2.0–V2.4 boards using an ESP32-WROOM-32 DevKit and legacy 5 V peripheral circuitry. Representative testing was performed on V2.2-class hardware (V2.2c is the reference design). The maintainer reported successful second-board testing; the revision of the second board was not specified. This record does not establish compatibility with every historical revision or electrical safety/compliance. Genuine V2.5 and V3 are separate firmware targets. See [V2.5 acquisition acceptance](V2-M2.5-acquisition-acceptance.md) for the separate V2.5 results.

## Migration scope

The objective is to extend the modern scientific firmware and GUI workflow to existing original V2 classroom boards without changing their hardware. The proposed electrical retrofit was cancelled by the maintainer. The migration retains the legacy ADC and DAC interfaces and physical controls while adapting the modern model, control ownership, preset management, acquisition and scientific modules. No new hardware feature is implied by software compatibility.

### Accepted implementation and configuration

| Item | Accepted configuration |
| --- | --- |
| Sketch | `Firmware/Spikeling_V2/Spikeling_V2.ino` |
| Arduino target | ESP32 Dev Module; Arduino-ESP32 3.3.12 used during acceptance |
| ADC reference | 5000 mV nominal; legacy MCP3208 acquisition path |
| Model timestep | 0.1 ms |
| Board speed requests | x0.05, x0.10, x0.20 (500, 1000, 2000 nominal samples/s respectively) |
| Serial baud rate | 500000 |
| Physical presets | First 12 presets; shared physical and serial selection |
| Mode indication | Charlieplex driver; inactive pins high impedance, break-before-make switching in accepted design |
| Photodiode full-scale displacement | 40 ADC counts above calibrated baseline |
| Photodiode current scale | `I_full = 40.0f` |
| Photodiode default adaptation/recovery | `0.001f` / `0.025f` |
| Current-In zero | Fixed nominal reference, not a learned active command |
| Current-In loss threshold | 40 raw ADC counts |
| Current-In loss confirmation | 20000 us, maximum inter-observation gap 4000 us |
| Runtime Current-In neutral qualification | 100000 us |

The photodiode constants were directly confirmed in the local H8a audit. The H8f.1 diff inspection subsequently confirmed the Current-In lifecycle, mode driver, debouncer, shared selection path and final photodiode constants; see the H8 closure record below. Earlier experimental ADC buffering was rejected; no additional throughput optimisation is planned. The high-speed request is best-effort, not a guarantee of real-time cadence. The V2.5 benchmark numbers must not be presented as measurements of this final original V2 build.

### Photodiode

The optical signal uses the positive displacement above the startup dark/ambient baseline, a moving average, a bounded normalisation, signed gain and an adaptation multiplier. The accepted scale gives an unadapted current magnitude of up to 40 model current units per unit gain (400 at effective gain magnitude 10). At a nominal 5 V ADC reference, a displacement of 40 counts is approximately 48.8 mV at the ADC, not an absolute optical irradiance calibration. The final configuration passed H7a optical checks. Do not equate peak current with sustained current: adaptation and recovery affect the latter. The nominal coefficients remain unchanged, but stronger current can drive stronger adaptation.

### Current-In lifecycle

The accepted V2-specific correction prevents a stable active input from being adopted as electrical zero. Startup and runtime neutral qualification arm the input using a fixed nominal zero; observed candidates seed the filter. The normal raw ADC observation is reused to suppress suspected low-input loss immediately, confirm disarming after a continuous qualifying interval and allow subsequent neutral requalification. In CC the external contribution is neutralised; in VC the holding command is retained. The change is a compatibility heuristic, not a physical connection sensor.

The diagnostic observations during development included disconnected readings in the 0–27 count range and valid full negative commands at or above 68 counts in the observed tests. The selected 40-count threshold separates those observed ranges but is not a universal electrical discriminator. Valid signals below the threshold may be suppressed, a floating input may fall outside the low range, and a sustained non-neutral startup signal may remain unarmed until neutral qualification. Periodic active startup passed; sustained non-neutral DC startup remains untested. Exact detection latency was not established from the sparse diagnostic snapshots. Fixed nominal calibration does not remove all board-to-board offset differences.

## Development acceptance history

| Phase | Recorded disposition |
| --- | --- |
| H1 | Hardware compatibility audit completed |
| H2 | Accepted mode indicator/button changes consolidated into original V2 target |
| H3 | Proposed hardware retrofit cancelled |
| H4 | 30/30 scheduled diagnostic acceptance checks passed after retest; earlier intermittent absent-signal observation retained as historical issue |
| H5 | 90/90 applicable lifecycle and production regression checks passed; diagnostic instrumentation removed by maintainer report |
| H6 | 22/22 functional checks passed on earlier optical configuration; subsequent calibration candidates superseded by final 40/40 configuration |
| H7 | Final integrated acceptance: 246 PASS, 2 N/A, no reported failures |
| H8 | Local diff reviewed, three target compilations reported successful, Windows RC3 accepted, MkDocs strict build passed; final traceability, commits and cross-platform qualification pending |

Counts are phase-specific reported check results, not independent samples or statistical reliability estimates. Do not add them together as a claim about the number of unique experiments.

## H7 — Integrated hardware and scientific acceptance

All results in this table are maintainer-reported functional acceptance. Two passive membrane parameter tests originally marked PASS were reclassified N/A because the GUI does not expose those adjustments.

| Phase | PASS | N/A | FAIL | Scope |
| --- | ---: | ---: | ---: | --- |
| H7a | 23 | 0 | 0 | Neuronal dynamics, combined inputs, final photodiode, preset management |
| H7b | 27 | 2 | 0 | Passive/active voltage clamp, protocols, ownership and input transitions |
| H7c | 32 | 0 | 0 | Both synaptic channels, STP, ownership and integration |
| H7d | 32 | 0 | 0 | Intrinsic, postsynaptic and presynaptic pharmacology |
| H7e | 31 | 0 | 0 | Analogue/optical stimulus, independent ownership and custom playback |
| H7f | 33 | 0 | 0 | Preset synchronisation, ownership, lifecycle and operating state |
| H7g | 35 | 0 | 0 | Acquisition, recordings, metadata, analysis and recording lifecycle |
| H7h | 33 | 0 | 0 | Autonomous/connected endurance, repeated transitions, cross-board smoke test |
| **Total** | **246** | **2** | **0** | **248 scheduled checks** |

### H7a — Neuronal dynamics and current clamp (23/23)

- A: 8/8 — tonic/phasic spiking and bursting, spike-frequency adaptation, rebound spiking/bursting and inhibition-induced spiking.
- B: 7/7 — mixed patch, noise, photodiode and Current-In contributions, including unplugging Current-In while other inputs remain active.
- C: 4/4 — final 40/40 optical current, ambient baseline, adaptation/recovery and maximum response without adaptation.
- D: 4/4 — physical and GUI preset selection, custom parameters and return to a predefined preset.

### H7b — Integrated voltage clamp (27 PASS, 2 N/A)

- A: 7 PASS, 2 N/A — passive VC, holding and steps, access resistance and ideal/access switching. A6 (membrane resistance) and A7 (membrane capacitance) are N/A because dedicated GUI controls are absent.
- B: 6/6 — active VC, depolarising/hyperpolarising responses, repeated protocol and transitions.
- C: 6/6 — constant holding, Holding + Input, steps, ramp, repeated pulses and stop/recovery.
- D: 8/8 — physical/GUI holding control, photodiode/noise during VC, Current-In loss/reconnection and return to CC.

### H7c — Synaptic chaining and STP (32/32)

- A and B: 8/8 each — zero, positive and negative gains; presynaptic Vm; disconnected-input stability and reconnection on both channels.
- C: 8/8 — conventional transmission, depression, facilitation, recovery and frequency dependence.
- D: 8/8 — independent overrides, decay and STP settings, combined excitatory/inhibitory inputs and GUI disconnection.

### H7d — Pharmacology (32/32)

- A: 9/9 — drug-free control, TTX, TEA, apamin, 4-AP and washout.
- B: 9/9 — NBQX, gabazine, NMDA/APV, washout and automatic/manual receptor selection.
- C: 6/6 — presynaptic release, GVIA, washout, STP and random-seed reproducibility.
- D: 8/8 — master switch, current/conductance modes, reversal potential, VC and connection lifecycle.

### H7e — Stimulus protocols (31/31)

- A: 9/9 — neutral and bipolar analogue output, live strength and frequency, loopback loss recovery.
- B: 6/6 — optical pulses, intensity, frequency, negative/zero light suppression and photodiode response.
- C: 6/6 — independent physical/GUI ownership and release.
- D: 10/10 — steps, bipolar steps, ramp, binary noise, markers, repeated playback, stop and reconnect.

### H7f — GUI ownership and synchronisation (33/33)

- A: 10/10 — physical/GUI preset reconciliation, preservation across reconnect, custom presets, physical preset updates during recording (A8) and custom playback (A9), and post-session preservation.
- B: 8/8 — independent mixed ownership and override release.
- C: 7/7 — autonomous connection, disconnect/reconnect, reset, USB loss/recovery and repeated connection cycles.
- D: 8/8 — three board speeds, speed/clamp transitions, LED/buzzer control and physical responsiveness.

A8 and A9 are retained as maintainer-reported observations, not proof of continuous mid-session reconciliation. The H8f.1 inspection confirmed that reconnect restoration no longer replays NEU/NE, but the base `operating_reconciliation.py` still rejects adoption during recording or custom playback, and the local audit lists no changes to that module. Continuous model reconciliation in these states is not established; use a fixed preset throughout recording/playback. This limitation requires separate resolution and regression tests.

### H7g — Recording and acquisition (35/35)

- A: 6/6 — three speeds, time scaling, live plotting and transitions.
- B: 10/10 — tonic, bipolar, optical, synaptic/STP, passive/active VC and custom stimulus recordings, channel values and ordering.
- C: 6/6 — preset, parameter and ownership metadata, trigger information and independent recordings.
- D: 8/8 — import, trace inspection, trigger/spike alignment, average steps, Step Summary, Compare and I–V analysis.
- E: 5/5 — recording lifecycle, data preservation on disconnect and subsequent recording.

### H7h — Extended operation (33/33)

- A: 9/9 — cold startup, 15 minutes autonomous, all controls and mode indicators, reset and power cycle.
- B: 8/8 — 10 minutes each at x0.05, x0.10 and x0.20; stable and responsive acquisition, no reported reset or progressive degradation, autonomous recovery.
- C: 8/8 — repeated connection, clamp, stimulus, ownership, Current-In, synaptic, recording and pharmacology transitions.
- D: 8/8 — second-board upload, startup, controls, indicators, photodiode, Current-In, acquisition and chaining.

## Build and update procedure

Use the original V2 sketch, not the genuine V2.5 sketch. Confirm the hardware revision against its schematic before flashing. Preserve the previous firmware and any relevant local data. Use the supported ESP32 Dev Module board settings and the correct serial port; the port number is host-dependent.

From the repository root in PowerShell, compile without upload:

```powershell
& .\Firmware\compile-v2.ps1 -Target 'Spikeling_V2'
```

A successful compile is not an upload. The original 5 V interfaces remain outside guaranteed electrical specifications; do not power or upload to unremediated boards. The completed functional observations do not remove this restriction. For electrically qualified hardware, use the matching sketch, board and port and perform a representative functional smoke test. Preserve the previous known-good firmware. H8d compilation and Windows RC3 smoke acceptance are recorded below; final firmware binary sizes, hashes and source identity have not been established.

## Known limitations and release considerations

- Original V2 hardware uses nominal 5 V peripheral circuits and ESP32 3.3 V GPIO. Legacy MCP3208 logic thresholds and 5 V signals at ESP32 inputs, including legacy button circuitry, are documented electrical concerns. Successful functional testing does not establish compliance with input absolute maximum ratings or guarantee long-term reliability. Firmware cannot correct these electrical limitations. The hardware retrofit was declined; no electrical certification is claimed.
- Original V2 digital synaptic inputs lack a defined disconnected bias in the reference circuit. Disconnected stability passed the reported tests, not all possible environments.
- Current-In detection has the heuristic limitations described above. No physical cable sensor or universal offset calibration is implemented.
- x0.20 is a nominal best-effort request. Actual cadence depends on workload and hardware; precise wall-time experiments require measured timing. Final original V2 quantitative throughput and integrity verification are not implied by H7g.
- Recorded settings are sampled independently of scientific samples; exact parameter-change times are not guaranteed. H7g results are reported functional checks, not an independent analysis of all raw recordings.
- Passive membrane resistance and capacitance are not currently exposed as GUI controls. Their interactive validation is deferred to a separate enhancement.
- Pharmacological models are educational phenomenological models, not quantitative predictions of a specific preparation. Functional H7 acceptance is not solver-reference or laboratory validation.
- Revision coverage is limited. Do not generalise V2.2-class acceptance to all V2.0–V2.4 variants without checking their hardware and firmware compatibility.

## Release gate and repository scope (H8)

H8a local audit reported `dev_max` at `14340aa` (also the local `origin/dev_max` tracking ref at the time). Only original V2 firmware files were listed as modified/untracked under `Firmware`; V2.5 and V3 had no outstanding local changes. Seven original V2 files were identified: `Clamp_functions.h`, `Hardware_calibration.h`, `ModeIndicator_functions.h`, `ModeButton_functions.h` (new), `Model_settings.h`, `Serial_functions.h`, and `Spikeling_V2.ino`. The final photodiode constants were verified. The working tree also contains unrelated GUI localisation and hardware/archive changes; they must not be staged indiscriminately.

### H8 acceptance closure (4 December 2026)

Evidence basis: maintainer checklists, the local `Spikeling-H8f-final-audit.txt` (base `14340aa`, branch `dev_max`), independent serial probe output, and RC3 pytest/build summaries. This is a working-tree acceptance record, not a clean-commit build attestation. No additional tests were run in creating this record.

| Phase | Evidence / result | Disposition |
| --- | --- | --- |
| H8a / H8b / H8f.1 | Seven original V2 source files reviewed in local diff; H8b incorporated into H8f.1 | Reviewed, limitations retained |
| H8c | H7 acceptance report present in local working tree | Recorded |
| H8d | 15/15 checklist PASS reported, including all three firmware compilations; full raw compiler logs not supplied | Reported, exact binary identity pending |
| H8e.2c | Dedicated Python 3.12 environment, pinned PySide6, pip check and absence of competing Qt bindings verified by supplied output | PASS |
| H8e.2d.1–2 | Initially both Qt environments failed COM8 with PermissionError; later isolated Qt and PySerial open/close at 500000 baud each exited 0 | PASS on retest; initial cause unconfirmed |
| H8e.2d.3 | RC2: 18/18 reported checks, including ten source and ten frozen connection cycles | PASS |
| H8e.2e | Three spec files parse; identical 23 exclusions; dependency and workflow consolidation applied | Static PASS |
| H8e.2f | RC3: 40/40 reported acceptance checks; pytest and build summary supplied | Local Windows PASS |
| H8f.1a | Comment and CI warning-path corrections proposed | Application not explicitly confirmed |
| H8f.2a | Firmware README patch delivered | Application not explicitly confirmed |
| H8f.2b | MkDocs documentation patch applied; strict build exit 0, no new warnings; 6/6 PASS reported | PASS |
| H8f.2c | This updated acceptance record | Prepared, local inclusion pending |
| H8f.3–4 | Selective commit/push and native platform qualification | Pending |

H8d's earlier environment report was superseded by the dependency audit, which found global Python 3.10.11 with PySide6 6.12.0. The RC3 regression below is the accepted software baseline, not the earlier global environment. Firmware compilation acceptance remains maintainer-reported; no final firmware memory usage or binary digest is asserted.

### Local source verification

- `Clamp_functions.h`: fixed nominal zero, raw ADC suppression at <= 40 counts, 20 ms confirmed loss with 4 ms maximum observation gap, 100 ms runtime neutral qualification. No extra ADC observation introduced by the loss detector.
- `ModeIndicator_functions.h` and `ModeButton_functions.h`: break-before-make Charlieplex display, 30 ms wall-clock debounce, startup-held press consumed, first twelve physical presets.
- `Serial_functions.h` and `Spikeling_V2.ino`: shared validated preset application, startup and loop integration; serial command processing precedes physical press handling in a tick.
- `Hardware_calibration.h` and `Model_settings.h`: final optical normalisation 40 counts and full-scale current 40; old 20-count comment required correction. The temporary diagnostic grep returned no matches for BCI/current_in_probe/current_in_diag in tracked V2 source; this is a targeted check, not an exhaustive audit of every diagnostic identifier.
- No local source changes in `Firmware/Spikeling_V2.5` or `Firmware/Spikeling_V3` in the H8f audit. This does not imply identical hardware or transfer the original V2 acceptance to either target.
- GUI `scope.py` and `test_connection_state_restore.py`: preset replay removed on reconnect, regression test asserts `SelectNeuronMode` is not invoked. Mid-recording/playback reconciliation limitation remains as described in H7f.

### Windows packaging baseline

| Dependency | Validated RC3 environment |
| --- | --- |
| Python | 3.12.16 (64-bit Windows Conda environment `spikeling-build`) |
| PySide6 / Shiboken6 | 6.11.3 |
| PyInstaller | 6.17.0 |
| pyinstaller-hooks-contrib | 2026.10 |
| setuptools | 80.9.0 |
| NumPy | 2.3.2 |
| SciPy | 1.16.1 |
| pandas | 2.3.2 |
| pyqtgraph | 0.13.7 |
| PySerial | 3.5 |

The runtime pins are preserved in `requirements.txt`; build-specific pins are consolidated in `requirements-build.txt`. The three active specs exclude PyQt5, PyQt6 and PySide2 in addition to the original 20 Qt module exclusions. All three CI jobs install the shared requirements, run `pip check`, reject competing bindings and report the resolved environment. Python patch versions, indirect dependencies and runner images may vary. Cross-platform reproducibility is not established.

RC1 was built using the original global environment and failed startup with a `pyi_rth_pkgres` / missing `backports` error. RC2 used the isolated environment and passed, but the Windows spec had inadvertently lost existing exclusions. RC3 restored them. Neither the transient COM8 access denial nor the precise reason for the size changes was isolated. No driver or firmware change was needed to pass the repeated serial probes.

| Candidate | Size (MiB, rounded) | Disposition |
| --- | ---: | --- |
| RC1 | 238.03 | Runtime startup failure |
| RC2 | 164.74 | 18/18 functional/packaging checks passed; incomplete Qt exclusions |
| RC3 | 167.11 | Consolidated spec; 40/40 checks passed |

RC3 is 70.92 MiB (approximately 29.8%) smaller than RC1. It is 2.37 MiB larger than RC2; size is secondary to functional integrity. The maintainer reported RC3 created on 4 December 2026 at 13:59:54 local time. File SHA-256 and exact byte count remain to be collected. The RC3 build log confirms successful executable generation in `V2-H8-RC3/GUI` and identifies `Build/Spikeling-win/warn-Spikeling-win.txt`; the complete warning report was not supplied. The CI path correction to `build/**/warn-*.txt` requires confirmation.

### RC3 automated and manual regression

Actual pytest summary supplied in H8f audit:

```text
357 passed, 5 skipped, 114 subtests passed in 692.08s (0:11:32)
```

Zero failures were reported. Skip reasons and exact pytest version were not supplied in that summary. The earlier reference was 310 passed, 5 skipped, 112 subtests passed in 1901.63 s; the suite and environment changed, so the duration difference is not a controlled benchmark.

| RC3 group | PASS | Scope |
| --- | ---: | --- |
| A | 5/5 | Python 3.12 regression, dependency check, collection, results and retained log |
| B | 6/6 | Clean build, executable, Qt isolation, packaging log, size and portable Data directory |
| C | 7/7 | Splash/handover, navigation, themes, languages, graphical resources, tutorials |
| D | 10/10 | Enumeration, ten reconnect cycles, live data, controls, presets, CC/VC, emulator, imaging and extracellular simulation |
| E | 8/8 | Save/reopen recording, Align & Average, step/Compare, imaging and extracellular analysis, committed tutorial data |
| F | 4/4 | HTTPS update discovery, disconnect, shutdown and restart |
| **Total** | **40/40** | **Maintainer-reported Windows functional acceptance** |

HTTPS discovery is not installation or rollback acceptance. The portable Data test used a committed export; no claim is made about private/untracked files. RC3 includes the local working-tree GUI changes, including concurrent localisation/resources; a migration-only commit may not reproduce that exact binary. Rebuild and smoke-test the intended committed source before distribution.

### Remaining release and engineering gates

- [x] H7 scheduled functional acceptance (246 PASS, 2 N/A), restricted to observed scope.
- [x] H8 local firmware/GUI diff inspection and reported compile regression; RC3 Windows regression complete.
- [x] H8f.2b strict MkDocs build passed by maintainer report.
- [ ] Confirm H8f.1a corrections and H8f.2a README application; confirm this report is included and its separate V2.5 record link resolves.
- [ ] Inspect full PyInstaller warning report and classify skipped tests; retain actual compiler summaries, environment freeze, test and build logs locally.
- [ ] Record exact source commit(s), working-tree state, platform, binary filenames/lengths/SHA-256, firmware build configuration and flash offsets where relevant. Keep raw logs and private recordings outside public source unless deliberately reviewed.
- [ ] Selectively commit original V2 firmware, GUI reconnect change, packaging and documentation. Keep Portuguese localisation/generated UI resources and PCB archive relocation separate. Do not stage caches, unrelated hardware work or personal notebooks indiscriminately.
- [ ] Build from the intended clean committed source, including any separately reviewed changes needed for the final GUI; rerun applicable regressions and smoke checks, preserve exact artifact provenance.
- [ ] Run native Linux/macOS builds and platform smoke tests; use branch dispatch for artifact-only CI until release gates are satisfied.
- [ ] Separately qualify automatic update installation and rollback before claiming updater acceptance; resolve mid-session preset reconciliation before claiming support for that workflow.
- [ ] Electrical qualification remains unresolved; functional results cannot waive legacy GPIO/SPI voltage limitations. Do not present this firmware-only migration as electrical remediation or blanket approval for all boards.

This report is not public release approval. No repository write, commit, push or release tag is implied by its creation.
