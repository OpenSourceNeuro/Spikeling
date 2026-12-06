# Python examples and notebooks

This practical catalogue complements the scientific [Data analysis](index.md) reference. The examples below are downloadable standalone Python scripts, not interactive notebooks or packaged experimental datasets. They can also be imported into a notebook. The archived notebooks from older Spikeling releases may use different CSV conventions.

## Available examples

| Example | Files | Scope |
| --- | --- | --- |
| [Recording inspection](python-quickstart.md) | [inspect_recording.py](../assets/downloads/python/inspect_recording.py) | Core CC/VC CSV import, integrity, timebase and plots |
| Current-clamp spike and step analysis | [analyse_electrophysiology.py](../assets/downloads/python/analyse_electrophysiology.py) and the inspection script above | Threshold events, ISIs, isolated steps, response curves and aligned means |
| Calcium imaging | [analyse_imaging.py](../assets/downloads/python/analyse_imaging.py) | Schema-2 triplet integrity, empirical normalisation, optical peaks and stimulus-aligned averages |
| Extracellular A/B recipe comparison | [analyse_extracellular.py](../assets/downloads/python/analyse_extracellular.py) plus a compatible Spikeling source checkout | Versioned broadband sessions, CAR, detection, waveforms and spectra |

Do not feed imaging or extracellular files to the electrophysiology examples.

## How to run locally

Use the separate analysis environment described in the [Python quickstart](python-quickstart.md). For electrophysiology, download both corresponding scripts into the same directory. The imaging example is self-contained. To work interactively, optionally install `jupyterlab` and launch it from that directory; the functions may then be imported in a notebook cell. The scripts do not require a GUI connection or an attached board. The first three use Matplotlib's noninteractive backend and save figures to disk. The extracellular example instead imports the repository's GUI-independent analysis modules and saves numerical results; it requires a compatible source checkout.

## Current-clamp spike timing and isolated steps

The example is intentionally conservative: it uses the main neuron's Vm only, and accepts simple rectangular positive or negative departures from a specified input baseline. It is not a reconstruction of every custom stimulus, voltage-clamp protocol or synaptic event supported by the GUI. Read [Spike detection](spike-detection.md), [Alignment and averaging](alignment-and-averaging.md) and [Step measurements](step-measurements.md) for the full methodological context.

Use the bundled synthetic `tutorial_CC_spikes.csv` introduced in the quickstart. Its three pulse markers are 35%, 55%, and 35%, not calibrated current commands. The following command assumes that both scripts and the recording are in the working directory:

```powershell
python analyse_electrophysiology.py tutorial_CC_spikes.csv --output cc-analysis-01 --threshold -20 --axis stimulus --baseline 0 --tolerance 0.05 --pre-ms 10 --post-ms 20
```

This produces a stimulus-intensity versus active-spike-rate curve. It is not a current-calibrated F–I curve. For a CC recording containing a verified `Command current (a.u.)` channel, use `--axis command-current` and an appropriate command baseline and tolerance in those same units. The example refuses to substitute `Total Current Input (a.u.)`, which may include additional inputs. Even command-current units are model units, not nA.

### Threshold events and interspike intervals

An event is the later sample of a finite adjacent Vm pair satisfying `previous <= threshold` and `current > threshold`; an apparent gap invalidates the pair. This agrees with the GUI's basic electrophysiology threshold crossing convention. There is no interpolated time, native event substitution or added refractory interval. An ISI is calculated only when the entire edge sequence between consecutive events is finite and gap-free; the first event in each continuous observation region has no preceding ISI. The reciprocal ISI is in Hz and is not a continuous firing-rate estimate or the active-window spike count divided by duration.

### Complete isolated step selection

The chosen input is classified as baseline within the declared tolerance, positive above it, negative below it, or missing. Runs split at state changes and apparent gaps. An active run is retained only if it has observed baseline immediately before and after it, no boundary gap, a peak-to-peak input variation no greater than twice the tolerance, a full baseline pre-window and finite Vm throughout the baseline and active windows. A strict regular-grid check compares each timestamp against the nominal grid with an absolute tolerance of 1% of the median sample interval (minimum 1e-8 ms). This is more restrictive than the GUI and avoids interpolating irregular recordings. Very short or interrupted records may therefore yield no eligible steps.

The active interval is half-open, from the first active sample to the first following baseline sample. The step-level estimate is the median active input, not a calibrated change in injected current. Count crossings within this interval, compute `1000 * count / duration_ms`, retain the first-event latency when a spike occurs, and calculate the pre-window mean Vm and the signed largest absolute change from that baseline. A valid silent step has a zero rate and an undefined latency; an excluded step has undefined measurements and an explicit reason.

### Step-triggered averages and response curves

The requested pre- and post-windows are converted to sample counts by rounding to the nearest nominal sample (pre-window minimum one sample). Steps are grouped by identical active sample count and a bounded range of median active input levels: the maximum minus minimum is no greater than the input tolerance. The group level is the arithmetic mean of the included step levels. Different durations are displayed separately.

The average uses the observed Vm samples aligned to step onset, with no interpolation or baseline subtraction. A complete finite regular-grid recovery window at baseline is additionally required for each aligned trace. A step may contribute to the rate summary but not to the waveform average. Sample SD is calculated across included steps when at least two are available. The response fraction is the proportion of included steps containing at least one threshold event. These descriptive measures are not estimates of between-animal variability.

For the synthetic example, two nominal 35% pulses can be grouped if both are complete and equally long; the 55% pulse belongs to a separate group. Inspect the exclusion and contributor counts before interpreting the resulting curves. There are only two stimulus levels and three pulses, so the example does not establish a reliable physiological F–I relation.

### Output files

| File | Contents |
| --- | --- |
| `spikes.csv` | Zero-based sample index, event time, preceding ISI and reciprocal ISI |
| `steps.csv` | Candidate steps, boundaries, input levels, response measurements and inclusion/alignment statuses |
| `step_summary.csv` | Included groups, mean active rates, sample SD, response fractions and counts |
| `aligned_means.csv` | Group, relative time, mean Vm, sample SD and contributing steps |
| `responses.png` | Rate curves by duration and aligned Vm means |
| `provenance.json` | Input CSV digest and core metadata checks, environment versions, analysis settings and counts |

Blank numeric cells are undefined; they are not zero. Empty tables retain their column names. The output directory must be new. Keep the original recording and sidecar, and retain the exact script version with the results. The example does not export individual aligned traces or reconstruct settings epochs from the sidecar; review acquisition settings and avoid comparing mixed conditions without further checks.

### Suggested checks

Use small synthetic CC fixtures to test finite upward crossings, missing samples, gaps, valid silent steps, incomplete steps, repeated levels and distinct durations. Confirm that alignment excludes interrupted recovery windows, that missing command-current evidence raises an error, and that changing input axis does not silently change units. The introductory script was tested independently on synthetic fixtures, not a hardware recording or the full bundled tutorial file. It is a teaching example and does not replace full GUI acceptance testing.


## Calcium imaging: fluorescence and stimulus-aligned responses

The standalone [imaging example](../assets/downloads/python/analyse_imaging.py) requires NumPy, pandas, SciPy and Matplotlib in the analysis environment. Record a schema-2 imaging acquisition containing at least three acquired camera frames, and keep `run.csv`, `run_frames.csv` and `run_meta.json` together. The filename `run` is illustrative; use your own recording name. No new experimental dataset is distributed with this example. See [Fluorescence analysis](fluorescence-analysis.md) and [CSV format](csv-format.md) for the full methodological context.

```powershell
python analyse_imaging.py run.csv --output imaging-analysis-01 --percentile 20 --background 0 --prominence 5 --separation-ms 150 --source trigger --pre-ms 100 --post-ms 500
```

Use an actual saved acquisition: `run.csv` above is an illustrative filename, not a bundled file. On Windows, if running from the folder containing `analyse_imaging.py`, the following file picker avoids typing a placeholder path. It requires the analysis environment to be activated. The script will still validate all three associated files.

```powershell
Add-Type -AssemblyName System.Windows.Forms
$dialog = New-Object System.Windows.Forms.OpenFileDialog
$dialog.Title = "Select a Spikeling imaging frames CSV"
$dialog.Filter = "Imaging frames (*_frames.csv)|*_frames.csv"
try {
    if ($dialog.ShowDialog() -eq [System.Windows.Forms.DialogResult]::OK) {
        $output = Join-Path $env:TEMP ("spikeling-imaging-" + [guid]::NewGuid().ToString("N"))
        python .\analyse_imaging.py $dialog.FileName --output $output --source trigger
        if ($LASTEXITCODE -eq 0) { Invoke-Item $output }
    }
} finally {
    $dialog.Dispose()
}
```

You may select any member of the triplet when invoking the script directly. Use `--source stimulus --stim-threshold 0` to align to upward stimulus transitions instead of triggers. This example analyses three independent one-pixel optical channels, not a spatial image stack.

### Acquisition integrity and clocks

The reader checks the version-2 metadata, declared CSV columns, source, sample/frame counts, positive nominal intervals, finite increasing clocks, sequential frame indices, increasing source-sample indices, cross-referenced timestamps and binary calcium-event flags. It also checks the two CSV digests against the declared SHA-256 values when present. Older schema-2 recordings without declared hashes remain readable, but `declared_csv_hashes_verified` is false. The provenance records SHA-256 digests of all three input files as read, not independent proof of their original authenticity.

Each camera frame is an independent optical observation. Use the frame CSV fluorescence and camera time for normalisation and peak detection, not repeated held values from the model-sample CSV. Model-sample time and stimulus/trigger values are used for alignment only. Vm, intracellular calcium and calcium-event flags are not passed into the analysis function. They are checked for schema consistency, not used as response or event labels. No native-event comparison or deconvolution is performed.

Gaps are flagged independently on both clocks when the interval exceeds 1.5 times the declared nominal interval plus 1e-8 ms. Reported acquisition timing interruptions are retained in provenance. These checks cannot establish upstream hardware continuity.

### Empirical normalisation and optical peaks

For each finite gap-free optical segment and channel, subtract the shared background offset `B` from the measured fluorescence. Estimate the constant corrected baseline `F0` as the selected percentile (default 20) of that segment. The empirical signal is `100 * ((F - B) - F0) / F0`. A baseline at or below 1e-10 a.u. is excluded, with a warning; missing values stay undefined. The recorded simulator ΔF/F₀ is retained separately in the output and is not substituted for empirical normalisation.

A long response occupying most of a segment may bias the percentile baseline. This introductory example does not perform bleaching correction, smoothing, rolling baseline estimation or indicator calibration. Choose a quiet baseline and appropriate analysis settings when evaluating experimental effects.

Within each segment, SciPy `find_peaks` identifies local maxima at nonnegative height with at least the requested prominence in ΔF/F₀ percentage points. Candidates are considered in descending prominence (ties in frame order); a candidate is retained only when its timestamp is at least the requested separation from every previously selected peak in that segment. Segment endpoints are not local maxima for this detector. The exported time is the acquired peak frame time. Separation does not extend across segments. These are optical peaks, not action-potential times, fitted calcium kinetics or counts of neuronal spikes.

### Stimulus-aligned means

An anchor is a finite adjacent transition from inactive to active on the model-sample clock, without a gap: trigger `>= 0.5` or stimulus `> stim_threshold`. An initially active sample does not count as a transition. The relative grid uses the declared nominal frame interval, with the pre/post duration rounded down to whole frame intervals and the zero sample included. The total grid must contain 3–20,000 points.

A trial is eligible per channel only if the entire requested window is covered by one finite, gap-free optical segment and one continuous finite anchor-signal segment. The script linearly interpolates only inside that optical segment; it never extrapolates or crosses missing observations. Overlapping trial windows are allowed, and all detected anchors are pooled rather than grouped by stimulus level or protocol. Inspect the stimulus protocol before pooling responses of different conditions.

The result is the mean empirical ΔF/F₀ and sample SD across eligible trials. With one trial, SD is undefined; with no trial, mean and SD are undefined. The contributing count is constant across the grid for each channel because whole-window eligibility is required. This is intentionally more restrictive than the GUI and does not use its cycle inference, per-bin partial contribution or interpolation policies. It does not make overlapping trials independent.

### Output files

| File | Contents |
| --- | --- |
| `processed_frames.csv` | Camera timestamps, gap flags, raw F, recorded ΔF/F₀, empirical F₀ and empirical ΔF/F₀ |
| `transients.csv` | Channel, zero-based acquired frame index, optical peak time, height and prominence |
| `trials.csv` | Channel, anchor time, inclusion and exclusion reason |
| `aligned_means.csv` | Channel, relative time, mean, sample SD and valid trial count |
| `imaging.png` | Processed optical traces, detected peaks and aligned means |
| `provenance.json` | Input digests, acquisition summary, settings, warnings and numerical package versions |

Blank numeric cells are undefined, not zero. The output directory must be new; the original triplet is never edited. Individual aligned traces and full metadata are not copied into the derivative, so retain the original triplet and script revision. An interrupted write may leave an incomplete output directory; rerun into a new directory.

### Executed synthetic checks

The script was exercised using a synthetic schema-2 triplet with 1 ms model samples, 10 ms camera frames, two trigger onsets (500 and 1300 ms), and triangular optical transients peaking 100 ms after each onset. Baseline F was 100 a.u. and peak changes were 20, 40 and 60 a.u. across the three channels. Both trials were eligible and yielded identical per-channel responses, six optical peaks at the expected frame times and zero sample SD. Background subtraction, alternative stimulus anchors, missing values, model/camera gap flags, nonpositive baselines, absent/mismatched hashes, inconsistent frame cross-references, reference-value independence and command-line output/overwrite protection were also exercised. These checks used synthetic fixtures, not a recording exported from a running GUI or physical hardware.


## Extracellular broadband: controlled A/B recipe comparison

Download [analyse_extracellular.py](../assets/downloads/python/analyse_extracellular.py) or use the copy in the source checkout. This example requires Python 3.12 or later, NumPy, SciPy and the Spikeling source tree. It deliberately reuses `SessionReader`, `analyse`, `compare`, `compare_source`, `measure`, `spectrum` and `export_analysis` from the application rather than maintaining a second implementation of the session format or detection algorithm. It does not import the desktop window or start Qt. Use a checkout compatible with the recording; the example was source-reviewed against revision `2f6d4c7`. The complete scientific methodology is described in [Extracellular analysis](extracellular-analysis.md).

### Run without a pre-existing recording

From the repository root in an activated analysis environment, run the following PowerShell commands. The output and session paths must be new and their parent directories must exist.

```powershell
$script = "Documentation/docs/assets/downloads/python/analyse_extracellular.py"
$gui = "Software/GUI - PyQt6-PySide6"
$stamp = Get-Date -Format yyyyMMdd-HHmmss
$session = Join-Path $env:TEMP "spikeling-car-demo-$stamp.spikeling"
$output = Join-Path $env:TEMP "spikeling-car-analysis-$stamp"
python $script $session --gui-root $gui --output $output --create-demo --baseline 10 500
```

The `--create-demo` option writes a new artificial session through the repository's `SessionWriter` and reopens it using `SessionReader`. It contains 8,000 samples at the nominal 10 kHz model rate, accepted indices `[10, 8010)`, identical contact voltages, 2 µV peak 50 Hz interference and four negative pulses of 40 µV superimposed on the interference. The positive recovery lobe is 10 µV above the interference. The source settings and stop reason identify an artificial teaching fixture. The Vm channels are constant and there are no native model spike flags or waveform-launch references. This is a deliberately constructed input to the analysis algorithms, not a run of the emulator, hardware or a biophysical forward model. The manifest uses the emulator clock convention only to produce a valid session structure.

With the default detector and no filter, the analytical expectation is four A groups (16 contact crossings), no B groups and four A-only groups, because full CAR cancels identical contact voltages. The script checks this prediction when analysing the complete generated demo with default processing and detection settings. The quiet baseline starts at accepted row 10 and covers 500 samples before the first pulse; the expected A RMS is approximately 1.414 µV per contact and B RMS is zero. The 8,000-sample spectrum has 1.25 Hz bin spacing. These are predicted results of the constructed fixture, not evidence of hardware or biological validity.

### Analyse a saved session

Choose an existing completed `.spikeling` directory, not an individual `.npy` or CSV file. Keep its manifest, chunks, epochs and event datasets together. Replace the `$session` variable with the actual directory path, and use a new output directory. For example, after the demo above, reanalyse the existing demo with the shared spike-band filter:

```powershell
$output = Join-Path $env:TEMP "spikeling-filtered-$stamp"
python $script $session --gui-root $gui --output $output --bandpass 300 3000
```

The default interval is the entire accepted range. For a longer session, set `--start` to an actual accepted acquisition-row index and `--count` to a positive number no greater than 40,000; the script rejects oversized or out-of-range intervals rather than silently truncating them. It deliberately excludes partial sessions and legacy processed-only CSV exports. The reader validates the original versioned session before analysis. No source files are edited by the analysis.

A is unreferenced and B uses full four-contact CAR. The default bypasses filtering in both recipes to isolate the reference effect. `--bandpass LOW HIGH` and `--notch 50` or `--notch 60` apply identical causal filters to both. The negative threshold is `--threshold-uv -15` by default, with 0.6 ms per-contact refractory and 0.4 ms anchored grouping; `--refractory-ms`, `--grouping-ms` and `--tolerance-ms` expose these choices (matching tolerance defaults to 2 ms). Waveforms use the core default 1 ms pre- and 2 ms post-event windows. Source events are not read for detection; add `--source waveform_launch` or `--source native_model_spike` only to request separate validation. An unavailable source is not equivalent to zero activity. The demonstration has no source evidence, so it is intended for comparing A against B rather than estimating biological detection accuracy.

The core checks equal input identity and matching run boundaries, and compares detections only over common eligible rows. Processed data and waveform means can differ even when event counts are equal. `--baseline START COUNT` selects at least two quiet accepted rows entirely within a common settled block; omit it if no quiet interval is known. The spectrum uses the longest common settled block of at least 0.5 s, with `--spectrum-contact E1` (or E2–E4). It uses the same Hann periodogram as the GUI; see the spectral reference for its interpretation. Warm-up rows are flagged in the processed export and are not eligible for event detection; preserve segment/epoch boundaries in subsequent plotting and analysis.

### Outputs and reproducibility

| File | Contents |
| --- | --- |
| `reference_a.json` | Standard derivative for A alone (`analysis_b` is the current analysis slot in the core schema), optional A/source agreement |
| `comparison.json` | Standard A/B derivative with recipes, run boundaries, group IDs and contact crossings, mean waveforms, matches, scalar measurements and optional B/source agreement |
| `processed.csv` | Accepted indices, segment/epoch, tick/time, per-recipe warm-up flags and all four processed signals per recipe |
| `spectrum.csv` | Selected contact's common-block A/B PSD (µV²/Hz); omitted if no eligible block |
| `provenance.json` | Input interval and broadband digest, analysis IDs, counts, baseline measurements, spectrum settings and interval, Python/NumPy/SciPy versions and hashes of example and extracellular source modules |

Keep the original session, exact code and dependency environment with the derivative. Source hashes provide a reproducibility check, not a guarantee of matching floating-point calculations across environments. The standard export omits the individual waveform snippets; the additional CSV files provide processed signals and spectral arrays that are not in the GUI derivative. This wrapper refuses existing output paths and outputs inside the session directory. The output set is not atomic; an interruption may leave incomplete results. Re-run into a new folder. The artificial session's source metadata and epoch reason must travel with the data.

### Local acceptance checks

Run the default demo and compare the reported counts and RMS with the predictions above. Reopen the same session in a new output folder and check that `analysis_ids` and `broadband_sha256` are unchanged. Run with the shared spike-band filter and inspect the changed warm-up flags, eligible comparisons and spectrum. Check that selecting an invalid interval, invalid filter, invalid baseline or existing output fails. Attempting to write inside the source session must fail. Confirm with file hashes that reanalysis leaves the source unchanged. The new wrapper was syntax-checked and exercised against an isolated test double for the engine interface; the actual repository writer/reader round trip and numerical analysis must be run locally against the checkout. The artificial fixture is not a replacement for GUI or hardware acceptance.


## Validation and reproducibility

The checks described for each example distinguish standalone numerical tests from execution against actual GUI exports. A command that exits with code 0 establishes successful execution, not correctness of every metric. Inspect the results, input identity, units, and any warnings or excluded observations. Run the following acceptance checks on the checkout used for teaching or research.

| Example | Minimum local acceptance | Evidence boundary |
| --- | --- | --- |
| Recording inspection | Run on the bundled tutorial CSV; inspect the summary, time axis, signal units and absence of an acquisition sidecar | Synthetic tutorial, not hardware acceptance |
| CC analysis | Run on the same tutorial; verify three complete stimulus pulses at 35%, 55%, 35% and two level groups, then inspect event counts and aligned traces | Simple isolated steps, not all GUI protocols or calibrated F–I |
| Imaging analysis | Select an actual schema-2 triplet; check checksums, frame/model clocks, peaks, trial exclusions and mean contributor counts | Standalone synthetic checks passed; GUI-exported recording acceptance must be performed separately |
| Extracellular analysis | Execute the artificial CAR demo through the actual checkout's writer and reader; check 4 A and 0 B groups, 4 A-only events, baseline RMS and PSD, then repeat against the same saved session | Wrapper interface-double checks do not establish repository integration; actual session round trip required |

For every example, keep input files unchanged and choose a new output directory. Test malformed inputs and output-collision rejection using disposable copies. If a command fails, diagnose its first error before importing outputs; subsequent missing-file errors may simply indicate that the output directory was never created. Do not copy a partial derivative into an accepted dataset.

Record the following alongside the results:

- Source identity and complete file set, exact input digests, acquisition source and timing provenance.
- Repository revision, example script digest, Python and numerical dependency versions (for example save `python -m pip freeze` output separately from the input directory).
- Exact invocation, settings and units, including selected contact or neuron, observation windows, gap and warm-up policy, and event reference definition.
- Valid and excluded counts, warnings, output filenames and the acceptance cases actually executed. Never report a proposed test as passed.

Reopen the original observations when repeating an analysis; do not substitute a processed derivative for raw data. Reproducibility requires the recording and compatible software, not just a JSON fingerprint. Compare numeric results with documented tolerances across environments, rather than assuming byte-identical floating-point results.

### Known application follow-ups at the reviewed revision

These are source-review findings, not fixes delivered by the documentation examples.

| Finding | Current precaution or next test |
| --- | --- |
| Imaging Compare difference CSV labels do not follow the selected subtraction direction | Check the provenance setting; test both directions after a software fix. See [fluorescence analysis](fluorescence-analysis.md#independent-imaging-comparison). |
| Imaging Align export does not guard the source triplet against an output-name collision | Export to a fresh directory; test overwrite protection on disposable copies only. See [export limitations](fluorescence-analysis.md#transient-alignment-and-comparison-exports). |
| Imaging inference uses greedy nearest-first matching and does not constrain matches to one fitted segment | Treat agreement as method-specific; compare against an ordered maximum-cardinality matcher and test boundary cases separately. See [spike inference](fluorescence-analysis.md#spike-inference-and-deconvolution). |
| Electrophysiology difference I–V plotting looks up a translated key in a dictionary with English field names | Verify in a translated UI with a valid difference I–V dataset; use stable keys and translate labels only in a separate fix. See [comparative analysis](comparative-analysis.md). |
| Extracellular derivative JSON omits PSD arrays and individual snippets; publication is not crash-atomic | Preserve the source and compatible engine, retain the wrapper's supplementary processed/spectrum CSVs, and check completed exports. See [recipe export](extracellular-analysis.md#reproducible-ab-recipe-comparison-and-derivative-exports). |

Do not infer that these issues have been resolved by the documentation update. The full application regression suite and hardware acceptance remain separate activities.
