# Troubleshooting at scale

This page routes instructors and teaching assistants to operational documentation and scientific stop conditions. Use it with [Prepare a class](classroom-setup.md), the [experimental acceptance register](experimental-acceptance.md) and the appropriate module. It is a proposed classroom triage procedure, not a record of successful recovery tests.

## Fast triage route

1. **Check safety first.** If there is damage, heat, an electrical fault or an unsafe connection, stop use and isolate the station. Disconnect all power before external wiring changes (USB removal alone may not isolate a battery-equipped board). Never attach a person, animal or preparation. Do not attempt repairs in a live student station.
2. **Preserve evidence where safe.** Note station, group, time, source, settings, symptoms and affected recording. Stop/finalise normally if possible before disconnecting. Preserve original files and mark interrupted or partial acquisitions; do not delete, overwrite or silently promote a partial recording to complete. Safety takes priority over saving.
3. **Confirm scope.** Is the problem one board, cable, computer, source, module or whole class? Compare against a known-good reference station using the same intended version and pathway. Check actual updates, not only port names or indicator status.
4. **Return to a known reference.** Consult [Quickstart troubleshooting](../quickstart/troubleshooting.md). Re-establish the intended supported mode, neutral command, effective ownership and inactive unrelated inputs before retrying. Do not make simultaneous untracked changes to several settings.
5. **Isolate one variable.** After preserving the capture and stopping safely, swap one known-compatible component at a time; log the result and recheck affected commissioning steps. For a common failure, stop duplicating the same unproven fix across the class.
6. **Protect the learning outcome.** If the locally allocated diagnostic time is exhausted, use a commissioned spare or a rehearsed fallback. Do not proceed to quantitative interpretation when timing, settings, provenance or coverage are unresolved.
7. **Record disposition.** Retest the affected checks before returning a station to learners. A fix to communication alone does not clear a timing, modality or data-integrity failure.

### Symptom-to-action matrix

| Symptom | First check and action | Scientific consequence / fallback |
| --- | --- | --- |
| Board not listed | Check revision, correct data cable, power, port identification and [hardware setup](../quickstart/hardware-setup.md); swap known-good cable/host one at a time | No acquisition; use tested spare/emulator |
| Port opens but no samples / plot stationary | Confirm application firmware and selected source, update status, serial ownership and connection workflow; close competing serial application after saving | Do not interpret stale data as resting state |
| GUI will not start / dependencies fail | Compare known-good install and learner permissions with [GUI installation](../quickstart/install-gui.md); avoid class-wide updates without a tested reference | Use verified alternate station or non-live task |
| Unexpected response to Patch or other command | Verify clamp mode, preset, override ownership, input route, other currents and baseline/recovery | Command not necessarily delivered; no causal claim until checked |
| Buzzer or LED absent | Check indicator enable state and accessible trace alternative; indicators are not proof of serial data or the event definition | Observe confirmed model response instead |
| Inter-board input absent or reversed | Stop recording, remove all power and inspect verified directed TRS route, revision compatibility and effective gain; use [controls and I/O](../user-guide/controls-and-io.md) | No network coupling claim without verified delivery; no timing claim without common clock |
| Optical response absent or variable | Check accessory, illumination, ambient light, orientation, photo gain, reference and adaptation | No absolute irradiance claim; use controlled optical analogy or saved data |
| Missing or failed save | Check permissions, unique basename, disk space and actual saved companions; use supported retry procedure in [recording and export](../user-guide/recording-and-export.md) if available | No reproducible acquisition claim without verified files; preserve evidence and label incomplete |
| Recording interrupted / unexpected timing | Inspect source, time provenance, metadata, coverage, mode/speed/settings changes; use EPH-04 | Exclude affected windows or defer temporal analysis; never fill missing observations with zero |
| Imaging trace or inference inconsistent | Check active indicator overrides, source event channels, frames CSV and source-sample times, baseline and processing settings | Held fluorescence does not establish optical frame count; do not claim exact spike inference |
| Extracellular amplitude or detections inconsistent | Check geometry, broadband vs processed stage, CAR, filter settling, detector, source launches and saved interval | CAR may remove genuine signal; no event or unit claim from threshold groups alone |
| Analysis will not load | Check modality schema, original companions, software versions and file identity; do not edit originals to force import | Use appropriate loader or validated fallback; record blocked result |

### Isolate a recurring fault

Use an instructor-controlled comparison after recording has stopped. Example diagnostic sequence for a USB connection fault: confirm a known-good compatible board/cable/host combination; test the suspect cable with the reference board and host; restore the reference cable before testing the suspect board; then test the suspect host using the reference equipment. Do not energise visibly damaged or electrically suspect equipment. Record each combination and whether the symptom recurs. A fault that appears only with a specific combination remains a compatibility problem until resolved; a single successful swap does not prove a component is universally reliable. Recommission the recovered combination for its intended pathway before release.

For common computer-image faults, test any proposed driver/install remedy on the reference or isolated test station first, document the change, then coordinate deployment outside active acquisitions. If the whole class is affected, the session lead should switch the activity rather than allow every group to attempt independent uncontrolled fixes.

## Curriculum-specific stop conditions

| Condition | Required decision |
| --- | --- |
| Unsafe or incompatible equipment | Stop physical use; quarantine and label, refer to trained staff |
| Unsupported mode, unknown effective command or unstable reference | Stop claimed intervention; resolve or change outcome |
| EPH-04 missing or invalid for the intended timing claim | Stop time-derived quantitative measures; use independently checked file or qualitative route |
| Unverified delivery / shared clock in multi-board experiment | Stop claimed coupling or timing result as applicable; do not substitute sequential runs for coincidence |
| Unchecked imaging preset or frame provenance | Stop indicator comparison or optical timing/inference claim until checked |
| Extracellular timestamps, geometry, processing or broadband not established | Stop affected spectra, recipe comparison or reference validation; do not substitute a processed legacy CSV |
| Missing/invalid coverage or incomplete recording | Preserve exclusions, no false zero; report unavailable endpoint |
| Required resource, accessible pathway or valid fallback absent | Reschedule or explicitly remove the affected outcome |

A contrary scientific result is not itself a stop condition if the experimental procedure and measurements are valid. A technical failure is not a negative biological result. Use [Development status and validation gates](development-status.md) and the [classroom validation gates](classroom-setup.md#3-apply-the-validation-gates). A prepared dataset needs its own provenance/coverage verification. A synthetic arithmetic exercise may support reasoning but cannot clear a hardware check.

### Incident and recovery log

| Field | Entry |
| --- | --- |
| Incident ID / date / station / module | |
| Affected hardware IDs, firmware, host, GUI and source | |
| Expected behaviour and observed symptom, exact error if available | |
| Actual mode, command/ownership, wiring and timing context | |
| Original recording location / integrity / affected intervals | |
| One-variable diagnostic steps and outcomes | |
| Fault scope, evidence, remaining uncertainty | |
| Learner fallback and revised assessed outcome | |
| Applicable failed/blocked checks; retest status and evidence | |
| Disposition, owner and reviewer | |

Use anonymous station/group identifiers. Keep any necessary student identity mapping private under institutional rules. Preserve source files before attempting recovery, and make diagnostic copies rather than editing originals. Mark PASS only for an actually rerun applicable check; mark FAIL, NOT TESTED, BLOCKED or justified N/A otherwise. An intermittent problem that cannot be reproduced is unresolved, not automatically fixed. Keep quarantined equipment out of the spare pool until rechecked.

## Escalation

If operational guides do not resolve a reproducible problem, search or open an issue in the [Spikeling GitHub repository](https://github.com/OpenSourceNeuro/Spikeling/issues). Provide a minimal reproducible description: affected version(s), environment, source, relevant settings and steps, expected and actual results, error text and a small permitted/redacted reproduction if needed. Do not share student-identifiable data, private file paths containing names or unlicensed recordings. Retain the full original evidence privately according to the institutional policy. Hardware safety issues go to the local responsible instructor or qualified technician first.

At session close, summarise incidents by affected pathway and version, unresolved faults, lost activity time, fallback effectiveness and necessary retests. Use this evidence to revise the next teaching plan rather than infer platform-wide reliability from one class.
