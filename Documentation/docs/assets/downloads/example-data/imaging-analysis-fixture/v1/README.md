# Imaging analysis fixture — v1

!!! warning "Artificial teaching data — release review pending"
    These two triplets are constructed numerical fixtures, not recordings from a board, the production Neuron Emulator, or biological tissue. The optical response is a simple triangle, not a GECI model or a reconstruction of membrane current. The required schema-2 `source: emulator` field is a compatibility token; `fixture_origin` records the true origin. Do not use the example to certify GUI acquisition, validate spike inference, calibrate an indicator, or estimate biological variability.

## Download and keep together

| Package member | Role |
| --- | --- |
| [Clean model samples](raw/imaging_clean.csv), [camera frames](raw/imaging_clean_frames.csv), [metadata](raw/imaging_clean_meta.json) | Complete reference triplet |
| [QC model samples](raw/imaging_qc_only.csv), [camera frames](raw/imaging_qc_only_frames.csv), [metadata](raw/imaging_qc_only_meta.json) | Deliberately incomplete observations; never substitute for clean data |
| [Manifest](manifest.json), [protocol](protocol/conditions.csv) | Provenance, hashes, conditions and timing |
| [Generator](analysis/generate_fixture.py), [reference events](expected/reference_events.csv), [clean peak table](expected/clean_peaks.csv), [checks](expected/checks.json), [validation record](expected/validation.json) | Reproduction and instructor reference |

Retain filenames and relative paths. Use a fresh output directory outside this package. The SHA-256 manifest covers each payload, and each metadata file separately hashes its two CSV companions. No native acquisition start time, GUI build or board revision is asserted. The schema declarations and counts follow the reviewed imaging reader.

## Construction and clocks

There are 2,001 model rows at integer milliseconds from 0 to 2,000 inclusive, with 201 independent camera frames at 0, 10, ..., 2,000 ms (100 Hz). The model-sample interval is 1 ms; these are deliberately distinct clocks with exact aligned frame-source times. A 2,000 ms timestamp span is not 2,001 ms. The frame file contains acquired observations; held F values repeated in the model-sample CSV do not create extra optical samples.

Two identical 20 ms stimulus plateaux begin at 500 and 1,300 ms. One binary trigger and one constructed calcium event per channel occur at each onset. Vm is an illustrative -70 mV baseline with a +30 mV marker at those events. Calcium starts at 0.1 µM, rises linearly for 20 ms, then decays linearly for 100 ms; its added peak is 0.1, 0.2 or 0.3 µM for channels 1–3. These reference traces are constructed independently of the optical pulses, not outputs of a coupled neuron/calcium/indicator solver.

For each onset a, define the causal dimensionless optical triangle as max(0, min((t-a)/100, (a+200-t)/100)). The fluorescence is a corrected baseline of 100 a.u. plus an additive background of 10 a.u. and the triangle multiplied by 20, 40 or 60 a.u. for channels 1–3. The known background-corrected ΔF/F0 peaks are therefore 20%, 40% and 60% at 600 and 1,400 ms. The recorded ΔF/F0 is calculated from this known corrected baseline. There is no random noise, bleaching, spatial ROI, motion, detector integration or genuine calcium-to-fluorescence coupling. These choices make arithmetic and observation coverage independently checkable.

## QC-only triplet

The second triplet is derived from the same artificial timeline, not independent evaluation data. Model rows at 251, 252 and 253 ms are omitted; the 600 ms camera frame is omitted and all frame/nearest-sample indices and held values are rebuilt consistently; channel 2 fluorescence and its recorded ΔF/F0 are blank at 1,400 ms. Its model file has 1,998 rows, its frame file 200 frames, and both clocks contain one apparent discontinuity. A removed frame is absent, not a zero-valued frame. The held model fluorescence for channel 2 is blank until the next available frame. The model gap occurs outside both alignment windows. The frame gap invalidates the first trial in every channel; the missing channel-2 observation invalidates its second trial. A structurally consistent recording is not necessarily scientifically eligible for a particular measurement.

## Run the standalone analysis

Use the analysis environment and script described in [Python examples and notebooks](../../../../../data-analysis/example-notebooks.md). Download the reviewed `analyse_imaging.py` from that page. It requires NumPy, pandas, SciPy and Matplotlib. The validation record names the exact Git blob and dependency versions used. With the script available in the working directory, run (substitute the actual path to each package member and choose new output directories):

```powershell
python analyse_imaging.py raw/imaging_clean.csv --output imaging-clean-analysis --background 10 --percentile 20 --prominence 5 --separation-ms 150 --source trigger --pre-ms 100 --post-ms 500
python analyse_imaging.py raw/imaging_qc_only_frames.csv --output imaging-qc-analysis --background 10 --percentile 20 --prominence 5 --separation-ms 150 --source trigger --pre-ms 100 --post-ms 500
```

The reader accepts any member of a complete triplet. Use the actual camera timestamps for optical detection and averaging, and the sample clock only for stimulus/trigger anchors. The requested windows are [400,1000] and [1200,1800] ms, with a 61-point grid from -100 to +500 ms inclusive. All required observations must be finite and in continuous runs; no interpolation across gaps or missing optical values is permitted. The percentile baseline is estimated per finite continuous optical run after background subtraction. In this example each run contains enough quiet frames for the 20th percentile to equal 100 a.u.

| Observation | Clean | QC-only |
| --- | ---: | ---: |
| Model rows | 2001 | 1998 |
| Camera frames | 201 | 200 |
| Optical peaks, N1/N2/N3 | 2 / 2 / 2 | 1 / 0 / 1 |
| Eligible aligned trials, N1/N2/N3 | 2 / 2 / 2 | 1 / 0 / 1 |
| Mean peak ΔF/F0 (%) | 20 / 40 / 60 | 20 / unavailable / 60 |
| Sample SD at mean peak (percentage points) | 0 / 0 / 0 | unavailable / unavailable / unavailable |

The optical peaks are not the constructed event times: the triangle peaks 100 ms after each event. No event inference is performed by this script. The QC channel with no eligible trials has an undefined mean, not a zero response. The absence of a local maximum at an interrupted peak is not evidence that the underlying constructed pulse was absent.

As a sensitivity exercise, omit the background subtraction in a new analysis. The uncorrected denominator is then 110 a.u., giving peaks of 18.1818%, 36.3636% and 54.5455%. Compare with the known correct baseline, without choosing the recipe after inspecting an evaluation dataset. The artificial stimulus and trigger anchors coincide; their general interchangeability is not implied.

## Reproduce the inputs

The generator uses standard-library Python (3.10+). From the package directory:

```powershell
python analysis/generate_fixture.py regenerated
```

Choose a new directory. It regenerates the six raw companions, protocol and independent reference tables/checks; it does not recreate the editorial README, validation record or final manifest. Compare each regenerated payload's bytes against its manifest entry, using a fresh output location. The generation and both CLI analyses were executed in an isolated environment, with numerical comparisons at absolute tolerance 1e-8 for derived amplitudes and times. The expected tables provide public labels and are not a blinded inference benchmark. The actual GUI loader/inference and classroom acceptance remain untested. The `indicator-inference-reference` backlog still needs distinct calibration and evaluation recordings and a validated forward model.

Use these data for clock and provenance teaching (DAT-02, EPI-01), optical observation/normalisation (IMG-02/03) and the distinction between optical peaks and reference events (IMG-01/05, partial outcomes only). This fixture does not establish IMG-04 indicator kinetics or complete IMG-05 deconvolution outcomes. No third-party or personal data are included. Proposed data/code licensing and redistribution require maintainer approval; see the manifest. Cite the package ID, version, manifest digest and reviewed repository revision in derivative reports.
