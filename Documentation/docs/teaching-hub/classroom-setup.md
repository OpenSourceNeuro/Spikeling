# Prepare a class

Use this page to turn a selected Spikeling curriculum module or course bundle into a local teaching plan. The instructor owns the decision to release each pathway for use; a working USB connection is not a validated experiment.

!!! warning "Pilot before teaching"
    These are proposed instructor preparation procedures, not a record of completed classroom acceptance. Test the actual combination of board revision, firmware, GUI, recording format, teaching environment and audience. Do not copy a PASS from another station, modality or version without applicable evidence.

## 1. Select the learning route

Start with the [course pathways and bundles](course-module-outlines.md), the [module catalogue](modules/index.md) and [current practical guides](teaching-resources.md#current-practical-guides). For a first encounter use [FND-01](modules/foundations.md#fnd-01) and the [first experiment](../quickstart/first-experiment.md). For public demonstrations use [OSC-01](modules/educator-practice.md#osc-01); for educator training use [OSC-02](modules/educator-practice.md#osc-02). Apply the [module-development template](development-status.md#template-for-later-full-module-development) and [assessment guidance](assessment-rubrics.md) before release.

Complete a planning record before booking equipment. Identify what learners must *do*, not just which screens they must see.

| Planning field | Instructor entry |
| --- | --- |
| Programme / module IDs and target audience | |
| Class size, groups, facilitator(s), station allocation | |
| Entry competencies and prework / alternative | |
| Learning outcome and required evidence | |
| Full modules vs explicitly shortened activities | |
| Contact time, installation, transitions, breaks and recovery allowance | |
| Primary pathway and exact supported hardware/software combination | |
| Applicable acceptance checks and unresolved limits | |
| Fallback pathway, actual files and revised outcome | |
| Assessment, accessibility, data retention and responsible instructor | |

### Choose an implementation pathway

| Pathway | Requirements | What cannot be inferred |
| --- | --- | --- |
| Board only | Known-good assembled board, compatible power/data cable and accessible indicator or alternative observation | Calibrated rates or voltages from light or sound alone |
| Board + GUI | Compatible firmware and desktop GUI, verified live data and effective command ownership | Biological recordings or complete device-time telemetry |
| Emulator | Installed GUI, verified source configuration and simulation timestamps | Physical optical, electrical or inter-board transmission |
| Multiple boards | Verified output-to-input routing and compatible boards; sufficient power, individual USB access and appropriate acquisition | A shared clock from USB alone; emulator substitutes only for implemented routes, not physical recurrent circuits |
| Imaging / extracellular simulation | Running neuronal source, verified observation model, active settings, recording and appropriate offline workspace | Real microscopy, tissue electrode voltages, or a validated biological sorter |
| Saved-data or arithmetic activity | Actual accessible compatible files, declared provenance, verified loader and defined analysis window | New acquisition or independent hardware validation |

A live board, an emulator and a prepared dataset can support different evidence for the same concept. Do not automatically award hardware competencies for a software-only alternative. Identify revised outcomes and record them in the session plan.

### Allocate equipment and staff

Use the largest simultaneous board requirement of the scheduled activity, not the number of learners. For $L$ learners and a maximum group size $g$, plan $S=\lceil L/g\rceil$ stations if all groups work concurrently. If each live station needs $b$ boards, the active board count is $Sb$; add a deliberately chosen spare pool. For staggered rotations use only the simultaneous station count, but ensure each group has the intended activity time. These are planning counts, not a prescribed class size or support ratio.

Illustrative plan for 24 learners in groups of three (eight simultaneous stations), with two spare boards and two spare matching data cables. The different rows are alternative activities, not equipment totals to be added together.

| Activity | Boards per station | Active + spare boards | Active + spare USB data cables | Active signal accessories |
| --- | ---: | ---: | ---: | --- |
| Single-board CC | 1 | 8 + 2 = 10 | 8 + 2 = 10 | None |
| Two-board one-way coupling | 2 | 16 + 2 = 18 | 16 + 2 = 18 | 8 compatible TRS cables |
| Two-board reciprocal coupling | 2 | 16 + 2 = 18 | 16 + 2 = 18 | 16 compatible TRS cables |
| Two inputs into one receiver | 3 | 24 + 2 = 26 | 24 + 2 = 26 | 16 compatible TRS cables |
| Optical stimulus with compatible LED accessory | 1 | 8 + 2 = 10 | 8 + 2 = 10 | 8 compatible LED accessories |

Budget at least one usable computer per concurrent GUI group for a single source. Multi-board groups may require additional computers or independently tested GUI instances and serial-port assignments; do not assume one GUI can acquire all boards simultaneously. Count ports and power for each host/hub, provide spare signal accessories, and test the actual topology before class. A powered USB hub may help, but verify its power and data capacity with all intended boards connected; never assume a hub solves timing or grounding issues. Keep revision-matched USB and signal accessories labelled. No battery, external supply or test instrument is required for the introductory USB-only activity.

For limited equipment, use rotations with operator, observer and recorder roles, or an instructor-controlled demonstration plus an independently analysed dataset. A sequential single-source exercise does not reproduce two-input coincidence. Assign a session lead to release/stop activities, station assistants to isolate faults, and a named person to preserve results. The same person can fulfil several roles in a small class. Pilot staffing and station turnaround locally.

## 2. Validate each teaching station

Prepare stations before learners arrive, on the same accounts, computers and devices that will actually be used. Follow [what you need](../quickstart/what-you-need.md), [hardware setup](../quickstart/hardware-setup.md), [GUI installation](../quickstart/install-gui.md), [controls and I/O](../user-guide/controls-and-io.md) and [recording and export](../user-guide/recording-and-export.md). Keep a known-good reference station and labelled spare equipment. Do not update drivers, firmware or dependencies across the fleet during an acquisition session merely to resolve one fault.

### Physical preparation

- Identify the actual PCB revision and firmware target; the USB connector alone is not definitive. Match firmware, GUI and supported controls to that revision. See [Hardware revisions](../hardware/revisions.md). Keep different revision classes separately identified.
- Inspect boards, cables and connectors for damage; use stable, dry, non-conductive work surfaces, strain relief and tidy cable routing. Keep food and drink away. Keep exposed conductors inaccessible to accidental contact.
- Start with USB power and no external signal wiring. Use a matching data-capable cable. Never attach a person, animal or biological preparation. Disconnect every power source before changing signal wiring; a battery-equipped board may remain powered after USB removal. Never join outputs, substitute mono/headset plugs for verified TRS, or defeat instrument protective earth.
- Only an instructor or trained assistant should change firmware or external wiring during a class. A board with a battery or external supply requires the appropriate revision-specific instructions. For calibration work follow [Calibration](../hardware/calibration.md) with suitable instruments; ordinary GUI traces are not a calibrated meter.
- Confirm the learning area's accessibility. Offer visual/text alternatives to sound, no-flash or reduced-stimulation activities where needed, stable lighting, readable contrast and labels, keyboard or partner-assisted operation, and a quiet option. Do not make hearing, colour discrimination or response speed the only way to demonstrate learning. Avoid direct viewing of bright or rapidly flashing accessories; if indicators cannot be used comfortably, switch to traces or non-live evidence.

### Software and acquisition commissioning

| Check | Evidence to retain | Stop / remedy if unsuccessful |
| --- | --- | --- |
| ST-01 — Identity | Board label and PCB revision, firmware/build, GUI version, host/OS, cable/port assignment | Resolve mismatch before connection or mark unsupported |
| ST-02 — Installation | GUI opens under the learner account; source and intended controls available; writable output location and adequate disk space | Use reference install or prepared-data activity |
| ST-03 — Communication | Individually identified serial port and actual updating traces; emulator starts where intended | Follow connection triage; an LED or open port alone is insufficient |
| ST-04 — Effective input | CC/preset, ownership, neutral reference, other inputs disabled or explicitly controlled; signed command and recovery checked | Diagnose overrides or other drive; no unsupported command inference |
| ST-05 — Repeat and recovery | Reference and response reproduced under the stated settings; return to neutral; observed deviations recorded | Preserve failure, revise local protocol, do not force expected outcome |
| ST-06 — Save and reopen | Unique test capture, complete companion files, appropriate loader, verified time/units/provenance and output destination | Resolve data permissions or integrity; use reviewed fallback if necessary |
| ST-07 — End/restart | Stop/finalise before disconnect; restart/reconnect and recheck reference and source identity | Quarantine unstable equipment or downgrade pathway |
| ST-08 — Modality and timing | Applicable gate records below, with supporting files; not just a connection check | Suspend affected quantitative activity |
| ST-09 — Learner access | Test the exact handout, example code and actual analysis environment under learner permissions; accessible alternative available | Adapt activity and verify revised outcome |
| ST-10 — Handoff | Named assistant can reproduce setup and reset; spare route and fallback rehearsed | Retain instructor-led demonstration or defer class activity |

Use [Lab 01](lab-handouts/lab-01-getting-started.md) for a reference CC exercise with the compatible board or emulator. Keep the actual effective settings and reference response: disabling a GUI override may restore a physical command. Confirm source updating throughout a test; a stationary plot may be stopped data rather than a quiet neuron. Use a dedicated test basename and save outside distributed source files. For quantitative work, verify actual durations and timing via EPH-04 rather than imposing a wall-clock-to-model-time conversion by assumption.

### Copyable station record

Use one record per computer/board combination or emulator station, with a separate run/connection record for a multi-board topology. Recheck affected items after replacing a cable, board, computer, firmware, GUI, environment or settings relevant to the activity. Do not reuse a timing acceptance record for an altered clock or source path without establishing applicability.

| Field | Entry |
| --- | --- |
| Station ID / date / tester / intended modules | |
| Hardware IDs, revisions, firmware; host and GUI versions | |
| USB ports, cable IDs; signal route and receiving inputs if used | |
| Source, model mode/preset, speed, effective ownership and reference settings | |
| ST-01–10 status, evidence path and deviation for each | |
| Applicable EPH-04 / practical check IDs, clock and eligibility | |
| Saved recording test path, companions and analysis environment | |
| Permitted pathway/outcomes; restrictions and fallback | |
| Reviewer and local release decision | |

Record each check as PASS, FAIL, NOT TESTED, BLOCKED or N/A with justification, consistent with the [experimental acceptance register](experimental-acceptance.md). A station may be released for qualitative board exploration but blocked for a timed or advanced acquisition. Do not mark the entire station quantitatively ready solely because ST-03 passed.

## 3. Apply the validation gates

Use the [course readiness gates](course-module-outlines.md#readiness-gates). Complete [EPH-04](modules/electrophysiology.md#eph-04) before interpreting latency, firing rate, ISIs, spectra, phase or kinetic constants. A nominal model-time axis is not evidence that every upstream sample arrived; the board and emulator have different clock provenance. Verify timing on the intended route and preserve the acceptance evidence. See [Development status and validation gates](development-status.md#recommended-development-order-and-validation-gates).

| Gate | Local evidence | If blocked |
| --- | --- | --- |
| Entry competency | Learner can demonstrate prerequisite outcomes or complete prepared prework | Teach prerequisite or remove dependent outcome |
| Station and input | ST-01–07 with applicable settings, supported feature, safe wiring, isolated command and stable baseline | Qualitative supported route or approved spare station |
| Timing and QC | EPH-04 checks, valid source/model time, coverage, event and measurement rules | No quantitative temporal result; reviewed file with its own clock evidence or qualitative observation |
| Modality | Relevant checks below and complete valid recording | Substitute only a verified alternative with explicit revised evidence |
| Resource and teaching | Actual files, instructions, learner access, fallback and assessment rehearsed | Delay or reduce scope; do not present draft assets as validated |

### Modality-specific commissioning

| Activity | Additional checks before use |
| --- | --- |
| Current clamp / model voltage clamp | Confirm compatible solver and command ownership, distinct CC a.u. and VC current units, applied mode and valid response; do not equate reported controller current with ionic currents. Use [patch-clamp-style labs](../experiments/patch-clamp-style-labs.md). |
| Physical synapses / networks | Verify every directed connection with power off, distinguish Tip event from Ring analogue signal per revision, establish sender and receiver reference, zero and signed gain controls, and actual event delivery. Fixed speed does not synchronise two clocks; require independently justified shared timing for delays, coincidence or phase. Use [network practicals](../experiments/network-two-units.md). |
| Sensory pathway | Check compatible optical accessory, stable ambient light and geometry, actual illumination and effective signed photo gain; zero-gain control. Do not translate stimulus percentage into calibrated irradiance. |
| Imaging | Verify active calcium and indicator settings, event provenance, frame schedule and separate source-sample/frame clocks. Save and reopen all three schema-2 files; held fluorescence is not an independent frame. Follow [Lab 04](lab-handouts/lab-04-imaging.md). |
| Extracellular | Verify geometry, source launches, effective reference/filter/detection settings, complete versioned `.spikeling` session and accepted observation runs. Compare offline recipes on the same saved broadband and eligible settled intervals. Legacy processed CSV is not a substitute for broadband. Follow [extracellular practicals](../experiments/extracellular-practicals.md). |
| Saved analysis | Confirm actual file identity, units, schema, companion files, known gaps, settings and eligible windows. Separate synthetic fixtures, acquired emulator data and board captures. No missing companion or missing interval is proof of silence. See [recording formats](../data-analysis/csv-format.md). |

For a class with mixed stations, keep outcomes separate until compatibility and comparison assumptions are demonstrated. Record any unsupported pathway as BLOCKED or justified N/A; avoid silently merging different firmware and source histories into an apparent repeatability dataset.

## 4. Prepare the teaching package

Use a per-module folder or other locally managed equivalent, with a versioned instructor copy, learner instructions, validated acquisition/analysis examples where available, and blank result sheets. Suggested names below are an organisational convention, not a new Spikeling recording schema.

```text
class-package/
  instructor/       # version, protocol, setup, acceptance, answers
  learner/          # activity, variable dictionary, blank sheets
  examples/         # read-only, labelled source recordings and companions
  analysis/         # tested scripts/notebooks or non-code instructions
  fallback/         # checked alternative plus revised outcome
  submissions/      # separate learner-owned writable workspaces
```

Include the module and source version, applicable gate records, equipment and wiring, tested parameters, units and timebase, expected *qualitative* outcomes or independently labelled numerical reference, invalid-window criteria, evidence questions, assessed artefact, and accessibility adaptations. Maintain instructor answers separately from learner submissions. The live documentation does not yet ship instructor-validated fallback datasets or notebooks merely because they are named in the catalogue. Test the actual files and software in the learner environment, including opening without a live source where appropriate.

Use [Python quickstart](../data-analysis/python-quickstart.md) for a separate analysis environment, record the installed versions, and test code without changing the GUI environment. Provide a non-code route for outcomes that do not require coding; if coding is an assessed competency, schedule a replacement exercise instead of granting automatic equivalence. Keep a local copy of required instructions and permitted datasets for network outages. Preserve original CC/VC CSV and metadata if present, imaging triplets and entire extracellular session directories. Derived exports belong in separate locations. Do not alter source files to remove inconvenient observations.

### Fallback ladder

| Failure | Suitable next route | Outcome restriction |
| --- | --- | --- |
| One station unavailable | Tested spare or redistribute groups with protected activity time | Recheck affected station and data identity |
| Physical board route unavailable | Tested emulator for supported model behaviour | No credit for measured physical input/output or recurrent board wiring |
| Live acquisition unavailable or time gate blocked | Locally checked compatible saved recording with its own provenance | Analysis competency only; no new acquisition credit |
| No suitable recording | Clearly labelled artificial worked example, prediction/discussion or hand calculation | Method/concept competency only; do not claim empirical measurements |
| No accessible/safe route or required outcome cannot be met | Reschedule or formally omit outcome | Report unmet competency, not a PASS |

Rehearse the transition and ensure the substitute is available before the session. A link to an untested external file is not a fallback. Agree assessment changes before learners undertake the alternative; avoid penalising a learner for a station failure.

### Data management and accessibility

Assign anonymous group/station IDs rather than names in recording filenames. Do not put personal details in shared recordings, screenshots, issue reports or public teaching repositories. Follow institutional rules for retention, consent, accessibility and sharing; use licensed/attributed resources and check permissions for redistribution. Where learner identities are needed for assessment, keep that mapping separately in an approved restricted location. Supply readable variable labels, plain-language instructions, and equivalent observation channels; pilot accommodations with intended users rather than assuming a GUI or colour scheme is accessible.

## 5. Plan support during the session

Before learners arrive, commission all stations, compare the actual inventory with the allocation, review gate restrictions with assistants and stage the fallback. Allow learners to predict before manipulation. Rotate roles and keep an observation record: actual controls, valid windows, file identity, unexpected responses and scientific limitation. Check understanding at handoff rather than expecting the predicted response as the only acceptable answer.

At transitions, stop and finalise recordings, check saved results, return commands to a safe reference, clear only the settings required by the next protocol, and verify the new baseline. Do not erase a previous group's files. At a wiring transition disconnect all power and have the instructor verify the new route before powering. Budget recovery and reconfiguration separately from the active model-time window.

Use [Troubleshooting at scale](troubleshooting-at-scale.md) for triage and [quickstart troubleshooting](../quickstart/troubleshooting.md) for operational checks. If an issue consumes the locally agreed troubleshooting allowance, transfer the group to a rehearsed fallback or stop the affected activity; do not spend the class repeatedly reinstalling or changing untracked settings. Preserve evidence before recovery attempts when it is safe to do so.

### End-of-session and next-use review

| Review item | Evidence |
| --- | --- |
| Data integrity | Finalised original recordings and companions, derivatives, settings and exclusion notes preserved |
| Outcomes | Actual artefacts, assessment route, missing/blocked outcomes and learner feedback |
| Logistics | Actual time by stage, station utilisation, assistant workload and fallback usage |
| Equipment | Boards returned to safe state, powered down, inspected and labelled; faults isolated |
| Improvements | Failed checks and deviations, action owner, retest requirement and affected modules |

Use the session record to improve the next pilot. Mark instructor validation only for the specific audience, version and activity actually tested. A classroom pilot is not a claim of biological validity or acceptance of every module in a course.
