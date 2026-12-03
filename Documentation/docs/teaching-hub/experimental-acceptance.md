# Experimental acceptance and release gates

!!! warning "Pilot register, not a classroom acceptance certificate"
    The D7 practicals contain source-reviewed protocols, selected independently calculated references and proposed checks. Production regression results provide additional software evidence. None of these alone demonstrates that every practical works on an installed emulator, physical board or classroom station. This register preserves the D7I.3 evidence (2 December 2026) and adds the D8 consolidation evidence (3 December 2026). Update it with actual local observations before changing readiness claims.

Use the [experimental protocol standard](../experiments/index.md#experimental-protocol-standard), the [EPH-04 timing-validation gateway](modules/electrophysiology.md#eph-04) and the [module-development template](development-status.md#template-for-later-full-module-development). The [coverage map](teaching-resources.md#practical-coverage-map) identifies relevant curriculum modules, not completed acceptance tests.

## Evidence levels and status

| Evidence level | What is required | What it does not establish |
| --- | --- | --- |
| Source review | Versioned implementation, applicable control ranges, equations, units and limitations | Successful execution or hardware delivery |
| Numerical reference | Reproducible calculation or labelled synthetic fixture with expected values and numerical tolerances | Production integration, biological fidelity or device calibration |
| Production regression | Actual test command, revision/environment, results, skips and warnings | Successful real acquisition or instructor readiness |
| Emulator pilot | Actual GUI configuration, recorded observations, QC, repeated protocol and analysis outputs | Physical interface behaviour or hardware timing |
| Hardware pilot | Actual board/firmware/GUI combination, wiring, effective commands, measured timing and retained recordings | Other board revisions, or biological validity |
| Teaching release | Applicable pilot checks accepted, learner worksheet, instructor guidance, assessment and fallback resources tested for the intended audience | Validation for every other teaching setting |

Use **PASS**, **FAIL**, **NOT TESTED**, **BLOCKED** or **N/A** for each individual check and intended pathway. N/A requires a written justification; unsupported hardware features are not passes. Partial numerical evidence must not be copied into an emulator or hardware column. A failed prediction is not automatically a failed experiment if the protocol was valid and the scientific conclusion is appropriately revised; retain the observation and evaluate the stated acceptance criterion.

## Production regression evidence

The following results were reported by the developer from the local desktop GUI environment during D7H.3 and D7H.6. They are execution records, not independent reruns performed by this documentation change. The console paths identify Python 3.10; exact local Git SHA, dependency lock and the skipped-test identity were not included in the output. Capture these on subsequent acceptance runs.

| Suite | Passed | Skipped | Failed | Subtests passed | Runtime | Status |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| `tests/test_imaging_data_analysis_inference.py` | 24 | 0 | 0 | 11 | 6.77 s | Executed tests PASS |
| Six extracellular suites listed below | 71 | 1 | 0 | 8 | 54.13 s | Executed tests PASS; skip unresolved |

Both runs reported one `PydanticDeprecatedSince212` warning from the installed `app_model` dependency, concerning an after-model validator and future Pydantic 3 removal. Track dependency compatibility; the warning is not a failed regression. Do not count the skipped test as passed or subtests as independent top-level tests.

Reproduce from the GUI source directory in the installed GUI Python environment (PowerShell):

```powershell
cd "$HOME\Documents\GitHub\Spikeling-V2\Software\GUI - PyQt6-PySide6"
git rev-parse HEAD
python --version
python -m pip show pytest PySide6 numpy scipy pandas pydantic app-model
python -m pytest -q -rs tests/test_imaging_data_analysis_inference.py
python -m pytest -q -rs `
    tests/test_extracellular_acquisition.py `
    tests/test_extracellular_recording.py `
    tests/test_extracellular_session.py `
    tests/test_extracellular_offline_processing.py `
    tests/test_extracellular_offline_analysis.py `
    tests/test_extracellular_offline_ui.py
```

The `-rs` flag reports skip reasons. Preserve the output, including any changed dependency warnings. The reported tests do not establish acceptance of every extracellular test file, all GUI tests, the spatial bank, or the real-recording analysis scripts.

## Practical acceptance index

The following ranges index the 186 distinct numbered checks introduced by the D7 patches, plus six unnumbered introductory checks. The protocol pages retain the actual criteria and required evidence. This inventory is not a tally of independent experiments or a claim that these checks have passed. Verify the IDs against the installed documentation after applying all preceding patches.

| Phase and practical | Check IDs | Number | Local pilot disposition |
| --- | --- | ---: | --- |
| D7A — [Getting started](lab-handouts/lab-01-getting-started.md) | Instructor checklist (unnumbered) | 6 | Not yet recorded here |
| D7B.1 — [Signed current injection](../experiments/patch-clamp-style-labs.md) | CC-01–06 | 6 | Not tested in this register |
| D7B.2 — Passive VC | PVC-01–07 | 7 | Not tested; PVC-06 optional |
| D7B.3 — Active VC and pharmacology | AVC-01–07 | 7 | Not tested; compatible backend required |
| D7C.1 — [Threshold and strength–duration](../experiments/excitability-and-threshold.md) | C1-01–07 | 7 | Not tested |
| D7C.2 — F–I and [worksheet](lab-handouts/lab-02-f-i-curves.md) | C2-01–07 | 7 | Not tested |
| D7C.3 — Noise-dependent excitability | C3-01–07 | 7 | Not tested |
| D7D.1 — [Adaptation](../experiments/adaptation-and-firing-patterns.md) | AD-01–07 | 7 | Not tested |
| D7D.2 — Firing patterns | FP-01–07 | 7 | Not tested; backend preset difference |
| D7D.3 — Recovery, rebound and resonance | RD-01–07 | 7 | Not tested; delivered modulation check required |
| D7E.1 — [Signed synapses](../experiments/synapses-and-inputs.md) and [worksheet](lab-handouts/lab-03-synapses.md) | EI-01–07 | 7 | Not tested |
| D7E.2 — Summation and coincidence | SUM-01–07 | 7 | Not tested |
| D7E.3 — Short-term plasticity | STP-01–07 | 7 | Not tested |
| D7E.4 — Probabilistic release | REL-01–07 | 7 | Not tested |
| D7E.5 — Synaptic pharmacology | PH-01–07 | 7 | Not tested |
| D7F.1 — [Feedforward networks](../experiments/network-two-units.md) | NET-F1-01–07 | 7 | Not tested |
| D7F.2 — Recurrent motifs | NET-F2-01–07 | 7 | Not tested; physical recurrent wiring required |
| D7F.3 — Phase and logic | NET-F3-01–07 | 7 | Not tested; common clock or declared proxy |
| D7G.1 — [Steps, pulses and ramps](../experiments/stimulus-recipes.md) | G1-01–07 | 7 | Not tested |
| D7G.2 — Sines and chirps | G2-01–07 | 7 | Not tested; D7I.1 deadband correction |
| D7G.3 — Binary noise and STA | G3-01–07 | 7 | Not tested |
| D7G.4 — Custom CSV and provenance | G4-01–07 | 7 | Not tested in production playback |
| D7H.1 — [Calcium and GECIs](lab-handouts/lab-04-imaging.md) | IMG-P01–07 | 7 | Not tested |
| D7H.2 — Optical acquisition | IMG-P08–13 | 6 | Not tested |
| D7H.3 — Optical analysis and inference | IMG-P14–20 | 7 | Production inference tests passed; pilots pending |
| D7H.4 — [Extracellular source and geometry](../experiments/extracellular-practicals.md) | EXT-P01–07 | 7 | Not tested |
| D7H.5 — Processing and detection | EXT-P08–14 | 7 | Production regression evidence; pilots pending |
| D7H.6 — Offline comparison and replay | EXT-P15–20 | 6 | Production regression evidence; replay and pilots pending |

Total: 186 numbered criteria and 6 introductory checklist items. Local pilot disposition refers to evidence in this register, not to the absence of earlier firmware tests or teaching activities elsewhere. Some criteria have independently checked synthetic references; those references remain labelled as such on the protocol pages.

## D8 teaching-resource evidence and outstanding acceptance

The [development status](development-status.md#d8-consolidation-and-handoff) records the documentation review separately. The [resource index](teaching-resources.md) describes the packages, notebooks, manifests, licence proposals and known gaps. Preserve the D7 criteria and their original pilot dispositions; the following D8 evidence does not close any P1–P7 gate automatically.

| Evidence item | Review / execution status | Scope and next evidence |
| --- | --- | --- |
| CC analysis fixture v1 | PASS — artificial clean/QC calculations and standalone script checks | Actual GUI capture, command delivery, timing and independent acquisition references NOT TESTED by these checks |
| Imaging analysis fixture v1 | PASS — artificial schema-2 clean/QC triplet and standalone analysis checks | Real exported triplet, active indicator parameters and production GUI comparison NOT TESTED by these checks |
| Extracellular CAR fixture v1 | PASS — independent artificial broadband and CAR calculations | Native writer/reader and offline A/B integration NOT TESTED successfully in the recorded local acceptance; manifest field/role coverage incomplete |
| Three Jupyter notebooks | PASS — artificial-data exercises executed in fresh kernels during development | Local installed environment and optional native stage require separate execution; classroom delivery NOT TESTED |
| Ten editable resource masters and five archives | PASS — original archive and payload identity in reconstructed documentation | Windows working-tree mismatch reported; successful local recheck after repair not recorded |
| Curriculum and course review | PASS — source specifications, stable IDs, nominal duration and prerequisite checks | Empirical timing, logistics and instructor scoring NOT TESTED by these checks |
| Documentation publication | FAIL — last reported rendered audit | Strict build reached the rendered audit; source/ZIP README mismatch recorded. Repair supplied, fresh full build and audit PASS not recorded |
| Teaching release and redistribution | NOT TESTED / pending approval | Maintainer rights approval and applicable instructor/learner acceptance; no general classroom-readiness declaration |

The reported D8J.4 builder error occurred in payload verification (`README.md`), before native session generation. LF restoration is a prerequisite, not a native-session PASS. Run the compatible builder from a clean package, save the resulting `local_validation.json` and input/derivative identities, and then update the native-integration row. The two artificial CAR cases predict 4 → 0 and 4 → 4 grouped detections respectively; the constructed events are not native model spikes or launch truth.

The subsequent D8K.4 rendered-site audit reported a mismatch for `spikeling-teaching-resources-v1/README.md` inside the original ZIP versus its editable master. The repair preserves archive bytes and restores only provable CRLF-to-LF differences. Retain the failure and successful recheck as separate observations; do not lower or remove a checksum requirement to obtain a pass.

### Local documentation integrity and repair workflow

The development utilities are under `Documentation/tools/` in the repository. Use a standard-library Python environment and run the two recovery checks from the repository root before a fresh build. They validate original manifests/ZIP references and refuse non-line-ending differences. They do not repair arbitrary content edits or approve resource licensing.

```powershell
cd "$HOME\Documents\GitHub\Spikeling-V2"
python Documentation/tools/repair_teaching_data_line_endings.py --check
python Documentation/tools/repair_teaching_resource_line_endings.py --check
```

If a check reports only recoverable line endings, rerun the corresponding command without `--check`, inspect its output and retain the scoped `.gitattributes` rules. If a check fails on other changes, stop and inspect the files; do not overwrite edited masters or recalculate the original digests. Run a fresh strict MkDocs build from `Documentation` in the configured `spikeling-docs` environment with a new output directory. Then run `python tools/audit_rendered_site.py --site <built-site-directory>` (substitute the actual path). Record the exit codes, revision and complete audit output. Expect zero errors, 96 required anchors, 31 dataset payloads, three manifests, 47 archive members and five archives. Preserve the previous failed report as evidence; close D8-06 only after the actual build, audit and scoped diff all pass. For the scope of the published resource archives see [Teaching resources](teaching-resources.md).

## Priority pilot gates

| Gate | Required evidence before acceptance | Initial scope |
| --- | --- | --- |
| P1 — Timing and ownership | Recorded effective settings, source timebase, coverage and timing verification, no unsupported electrical connections | EPH-04 and introductory practical; repeat for each intended board revision/backend |
| P2 — Command delivery and CC | Quiet reference, signed delivery, complete windows, operational spike detection; verify custom hold deadband and Current-In activation separately | CC, C1–C3, G1–G4 and RD-06 |
| P3 — Model VC | Passive and active compatibility, actual Vm/current and command confirmation, clamp limits, recovery; do not infer acceptance from CC | PVC and AVC, relevant synaptic pharmacology conditions |
| P4 — Synapses and networks | Verified input events, gain signs and history, isolated routes, common timebase for inter-board latency/phase; no arbitrary emulator recurrent wiring | EI, SUM, STP, REL, PH and NET-F1–F3 |
| P5 — Imaging | Complete three-file recording, independent optical frame clock, reference event provenance, fixed settings per acquisition and processed outputs | IMG-P01–20 |
| P6 — Extracellular | Finalised versioned session, geometry and source stream, settled common interval, detector recipe, output integrity and native truth availability | EXT-P01–20 |
| P7 — Instructor review | Checked logistics, learner work, assessment criteria, troubleshooting/fallback resources, deviations and intended audience | Each module actually proposed for classroom release |

A small pilot can combine compatible checks and share a recording, provided each criterion has independently identifiable evidence. Do not force every hardware-only feature onto the emulator or vice versa. The planned V2/V2.5 hardware/firmware changes require their own applicability and timing acceptance before extending V3-based claims.

## Outstanding analysis execution

| Item | Status | Closure evidence |
| --- | --- | --- |
| Imaging Python workflow on a real export | Pending in this register | Run `analyse_imaging.py` on a complete schema-2 triplet; retain counts, gap checks, provenance and output set; compare equivalent settings with the GUI |
| Extracellular Python artificial replay | Native integration acceptance pending; independent CAR reference checked | Run the exact command in [extracellular practicals](../experiments/extracellular-practicals.md), Part I, with a new session and output directory; verify four versus zero grouped detections, baseline RMS, spectrum and output set |
| Extracellular Python workflow on real saved broadband | Pending | Match the GUI interval/recipes, compare processed values, groups and export provenance; use reference events only if available |
| Skipped extracellular regression | Reason not recorded | Run with `-rs`, document the reason and decide whether the skipped capability is required for the intended teaching pathway |
| Full documentation build and rendered-site audit | Final D8-06 acceptance open; last rendered audit failed | Fresh strict build, `audit_rendered_site.py` with zero errors, and scoped diff review; retain failure/repair history |

Use [Python practical examples](../data-analysis/example-notebooks.md) for the standalone scripts. Synthetic reference arrays and interface review do not close production execution requirements. A failed replay should be retained with the traceback and inputs, not silently treated as a successful numerical result.

## Deferred implementation register

The issues below are maintenance candidates, not changes made by D7I.3. Source observations refer to the reviewed `dev_max` baseline [`72d9e07e4717ccd79084392f06b6968ccee2a1bc`](https://github.com/OpenSourceNeuro/Spikeling/tree/72d9e07e4717ccd79084392f06b6968ccee2a1bc); recheck the installed revision before fixing or closing them. Priority is a proposed triage for teaching use, not a guarantee of severity on every path.

| ID | Priority | Finding and interim control | Closure criterion |
| --- | --- | --- | --- |
| D7-DEF-01 | P0 — source integrity | Imaging Align & Average export lacks the original-source-path protection of other imaging exporters. `align_view.py` writes CSV and metadata sequentially and asserts unchanged inputs. Export only to a new dedicated derivative directory; keep immutable copies and verify hashes. | Reject all acquisition paths and collisions, stage outputs safely, verify original hashes and exercise failure cases on disposable fixtures. |
| D7-DEF-02 | P1 — interpretation | Imaging Compare difference CSV header says comparison minus reference for both directions, although values follow the chosen direction. Read the provenance direction and inspect the sign. | Direction-aware labels and regression tests for both directions, metrics and exported trace. |
| D7-DEF-03 | P1 — localisation | Electrophysiology Compare stores a literal `Command voltage (mV)` key but one plot lookup translates it. Test non-English UI with disposable data; use English if the affected path fails. | Keep internal keys stable; translate only display labels, with CC/VC and language regression tests. |
| D7-DEF-04 | P1 — reference agreement | Imaging inference uses greedy nearest-first matching and may match across separate observable segments. This is a documented algorithmic limitation, not a numerical solver failure. Review ambiguous and cross-gap pairs and report tolerance. | Agree matching policy; add maximum-count/minimum-error and segment-boundary counterexamples if changing it; document any metric change. |
| D7-DEF-05 | P1 — backend comparability | Spike Frequency Adaptation preset uses b=0.20 in reviewed V3 firmware and b=0.22 in desktop emulator. Record actual parameters; retain separate predictions. | Agree intended preset definition, verify both implementations and rerun matched adaptation comparisons. |
| D7-DEF-06 | P2 — export robustness | Some multi-file derived exports publish outputs sequentially; extracellular analysis JSON is not crash-atomic and does not contain spectrum/processed arrays. Keep source immutable, choose fresh paths and verify the full output set. | Define transaction and derivative contract; add failure/recovery tests and explicit provenance for any additional spectral/processed exports. |

See the [imaging analysis reference](../data-analysis/fluorescence-analysis.md), [comparative analysis reference](../data-analysis/comparative-analysis.md), [adaptation practical](../experiments/adaptation-and-firing-patterns.md) and [extracellular analysis reference](../data-analysis/extracellular-analysis.md). The imaging matching limitation must not be confused with the extracellular ordered matcher, which matches within segment/epoch boundaries.

## Scientific and teaching boundaries

- Custom stimulus quantisation, the greater-than-two-percentage-point hold deadband and electrical Current-In dead zone are separate from neuronal sensitivity. Verify delivered amplitude before interpreting flat responses. The D7I.1 sine/chirp settings are unvalidated pilot choices, not guaranteed subthreshold stimulation.
- CC model units are not measured biological current; VC is a bounded model circuit. Physical inter-board timing needs its own reference clock. A nominal model sample interval does not establish uninterrupted acquisition.
- IMG-05 supports simulated optical inference and reference agreement, not image-stack ROI segmentation or neuropil reconstruction. A good optical fit is not proof of correct neuronal events.
- EXT-05 supports manual tetrode feature analysis, not a validated automatic sorter. The offline biological spatial bank is development work; do not advertise integration into the live Scope without a separate verified release.
- The 80-module curriculum contains developed specifications, pilot worksheets, standalone Python scripts, three artificial dataset packages, three draft notebooks and reusable assessment resources. These do not replace acquired reference datasets, missing instructor keys or applicable instructor-validated scoring and classroom evaluation.

## Local acceptance record template

Create a separate versioned record for each pilot run. Repeat the row for each applicable check; link shared recordings rather than duplicating or overwriting them.

| Check ID | Pathway | Tested revision / environment | Evidence files and SHA-256 | Observed result / tolerance | Status | Deviation / follow-up |
| --- | --- | --- | --- | --- | --- | --- |
| Example: G2-01 | Emulator | Enter exact GUI commit and Python version | Enter original CSV, recording and metadata identities | Enter delivered modulation and quiet-baseline check | NOT TESTED | Record any delivery failure or adjustment |

Record date, operator, board revision/firmware where applicable, actual effective controls, input route, timing evidence, source/derivative paths, repetition counts, exclusions, declared thresholds, uncertainty and instructor review. Store a complete result record, including failed and skipped cases. Never upgrade a protocol to instructor-ready solely because a patch applies, documentation builds or software regression tests pass.
