# F–I curves — NPH-04 pilot worksheet

!!! warning "Pilot protocol — not yet an instructor-ready handout"
    This worksheet is a proposed implementation of [NPH-04 — Input–output and firing-rate curve](../modules/neurophysiology.md#nph-04). The numerical example is invented; actual board and emulator pilots, a validated dataset, an answer key and a Jupyter notebook are not yet available. Time-derived analysis depends on [EPH-04 — Sampling and timebase validation](../modules/electrophysiology.md#eph-04).

**Question:** Does firing rate depend on the input level, and do two model presets transform the same inputs differently? Allow approximately 60–90 minutes after completing [NPH-03](../../experiments/excitability-and-threshold.md#part-a-threshold-with-direct-dc-injection-fastest-demonstration). Work in groups of two to four using one board with compatible GUI or the emulator. Follow [Part E — Compare excitability across neuron modes](../../experiments/excitability-and-threshold.md#part-e-compare-excitability-across-neuron-modes) for the full procedure, review criteria and calculation definitions.

## Before recording

- Write a prediction for each preset: silent region, firing region and possible saturation or non-monotonic response.
- Identify the input axis you can actually measure: recorded command current (a.u.), recorded stimulus (%), or documented nominal Patch command (a.u.). Do not report stimulus percentage as current, total drive as command or model current as pA/nA.
- Record board revision or emulator, firmware and GUI version, preset, clamp, speed, input route, fixed Patch bias, noise, other inputs, virtual drugs, baseline, active and recovery durations, detector and stimulus file. Verify delivery and a quiet reference.
- Pilot the range and recovery, then fix them for both presets. Use the same detector when appropriate, inspect traces and record any deviation. Retain the recording CSV, optional sidecar and stimulus definition unchanged.

## Acquisition and review

Generate a family of isolated intensity steps. The initial proposed recipe is 14–36% in increments of two percentage points, 500 ms active, 500 ms zero-stimulus gaps and pre/post periods, three loops. Adjust this during the pilot if it does not span silent and responsive levels or recovery is inadequate. The final protocol must be identical across conditions. A manual Patch experiment is a separate plateau-rate alternative; consult Part E for its different timing and latency interpretation.

Load each recording in Neuron Data Analysis. Review individual steps and exclude incomplete, interrupted, nonfinite or otherwise invalid trials using the protocol's quality criteria. An eligible trial with no spike is a valid zero response. Record attempted, excluded and eligible counts separately. Use the recorded model-time duration, not elapsed wall time. Calculate the number of main-neuron spike crossings within the active half-open window; count neither an offset event nor a recovery spike in the active rate.

| Preset | Trial | Input and unit | Duration (ms) | Count | Rate (Hz) | First-spike latency (ms) | Included? Reason |
| --- | --- | --- | ---: | ---: | ---: | ---: | --- |
| | | | | | | | |
| | | | | | | | |
| | | | | | | | |
| | | | | | | | |

Use additional rows or the exported individual trial table. Leave undefined values blank, not zero.

## Analyse and report

In Step Summary, export per-point and summary data for each required metric with the appropriate axis, duration group and tolerance. Calculate active-window rate $1000N/T$ (duration $T$ in ms). Include silent trials in the mean; use sample SD for two or more eligible trials. Report response fraction as responders divided by eligible trials; report first-spike latency only for responding trials.

| Preset | Input and unit | Eligible / attempted | Mean rate (Hz) | SD (Hz) | Response fraction | Responding n / conditional latency (ms) |
| --- | --- | --- | ---: | ---: | --- | --- |
| | | | | | | |
| | | | | | | |
| | | | | | | |

Plot individual observations and group mean ± sample SD, distinguishing presets. Mark the threshold bracket or unbracketed result and choose two distinct, shared responsive levels for a descriptive slope. Report its interval, value and units (Hz/a.u. or Hz per percentage point), or explain why no comparable interval is supported. A slope is not necessarily constant across the curve.

### Optional independent analysis in Python

Follow the [Python quickstart](../../data-analysis/python-quickstart.md) to create the analysis environment and obtain `inspect_recording.py` and `analyse_electrophysiology.py` from the checkout or linked examples. Keep the two scripts together. In an activated analysis environment, run from the repository root in PowerShell:

```powershell
$script = "Documentation/docs/assets/downloads/python/analyse_electrophysiology.py"
Add-Type -AssemblyName System.Windows.Forms
$dialog = New-Object System.Windows.Forms.OpenFileDialog
$dialog.Filter = "Electrophysiology recording (*.csv)|*.csv"
$recording = $null
if ($dialog.ShowDialog() -eq "OK") { $recording = $dialog.FileName }
$dialog.Dispose()
if ($recording -and (Test-Path -LiteralPath $recording)) {
    $output = Join-Path $env:TEMP ("spikeling-fi-" + [guid]::NewGuid().ToString("N"))
    python $script $recording --output $output --axis stimulus --threshold -30 --baseline 0 --pre-ms 100 --post-ms 100
    if ($LASTEXITCODE -eq 0) {
        Import-Csv "$output/step_summary.csv" | Format-Table
        Invoke-Item $output
    }
}
```

Adjust the detector to the reviewed value. The script expects isolated rectangular steps and a regular time grid; its criteria are not identical to the GUI review. A complete-window GUI trial can be rejected by the stricter standalone extraction. Inspect `steps.csv`, `spikes.csv`, `step_summary.csv`, `aligned_means.csv` and `provenance.json`; separately check baseline spikes, protocol delivery and recovery before reporting scalar rates. Use `--axis command-current` only for an available explicit, stable command-current column, adapting the baseline and tolerance in those units. If command conditioning prevents stable rectangular steps, retain the stimulus axis or the reviewed GUI measurement instead. Compare rates only for equivalent valid windows and event definitions. Repeat for the second preset using a new output directory. This is a script exercise, not a released Jupyter notebook.

## Interpretation and submission

Submit the protocol and original recordings, an annotated raw trace and quality/exclusion log, per-trial measurements, response curves, gain calculation or justified omission, and one evidence-based claim with a limitation. Explain why a finite-duration first-spike threshold is not necessarily rheobase, why the mean over the active interval is not a steady-state rate, why silence differs from missing data, and why model current cannot automatically be expressed in amperes. Explain any history or preset effect rather than assuming all response curves are monotonic.

**Instructor pilot guidance:** use the C2-01–C2-07 checks in Part E, verify timing and detector against the intended recordings, and compare the student calculations to the exported tables. Record settings, deviations and actual observations for each backend separately; do not treat the predicted trend as the answer key. Assess the learner evidence using [Assessment and learner evidence](../assessment-rubrics.md).
