# Python quickstart

Use Python to inspect a saved Spikeling electrophysiology recording independently of the desktop GUI. This first example covers the required core CSV schema, basic integrity checks, recording time and introductory plotting. The later analysis examples build on these observations rather than assuming a uniformly sampled, noise-free signal.

Read [CSV format](csv-format.md) first. Imaging recordings and versioned extracellular sessions have different contracts; do not pass them to this electrophysiology loader just because some of their files are CSVs.

## Setup

Create a separate analysis environment, rather than installing analysis dependencies into the desktop GUI or documentation environment. For example, using Conda from an environment-aware terminal:

```powershell
conda create -n spikeling-analysis python=3.12
conda activate spikeling-analysis
python -m pip install numpy pandas matplotlib scipy
```

Only NumPy, pandas and Matplotlib are required by the introductory script. SciPy is useful for subsequent signal-processing examples. Optionally install `jupyterlab` in the same environment to work interactively by importing the examples into a notebook. The Python 3.12 environment above is a suggested setup; the isolated checks for this example were performed with Python 3.13.5, NumPy 2.3.5, pandas 2.2.3 and Matplotlib 3.10.8. Record the versions actually used rather than assuming that a future installation resolves to these versions.

```powershell
python --version
python -m pip freeze
```

## Load data

Download the standalone [recording inspection script](../assets/downloads/python/inspect_recording.py). It does not import the desktop GUI or require a connected board.

For an introductory experiment, either record a current-clamp experiment in the GUI or use `Software/GUI - PyQt6-PySide6/Data/Tutorials/tutorial_CC_spikes.csv` in the repository ([synthetic tutorial CSV at the reviewed revision](https://github.com/OpenSourceNeuro/Spikeling/blob/2f6d4c7/Software/GUI%20-%20PyQt6-PySide6/Data/Tutorials/tutorial_CC_spikes.csv)). Read its [provenance README](https://github.com/OpenSourceNeuro/Spikeling/blob/2f6d4c7/Software/GUI%20-%20PyQt6-PySide6/Data/Tutorials/README.md).

!!! note "Synthetic teaching data"
    The tutorial recording is an illustrative regular-spiking Izhikevich simulation with three current pulses (8, 12 and 8 model units). The stimulus markers of 35%, 55% and 35% are not a calibrated mapping between hardware percentage and model current. Unused synaptic signals are zeros; no acquisition sidecar is supplied. This is neither a board recording nor a capture from the current emulator implementation.

Copy the script to a working directory of your choice. From that directory, run (replace the example input path with your own):

```powershell
python inspect_recording.py "C:\path\to\tutorial_CC_spikes.csv" --output "inspection-01"
```

On Linux and macOS, use the same command with the appropriate path to the CSV. Choose an output directory that does not already exist. The script creates it and writes `overview.png` and `summary.json`; it never opens the input CSV or sidecar for writing.

For interactive use, the same loader may be imported from the script's directory:

```python
from inspect_recording import load_recording

frame, gap_before, summary = load_recording("tutorial_CC_spikes.csv")
print(summary)
print(frame.head())
```

### Required signal columns

| Quantity | CSV column |
| --- | --- |
| Time | `Time (ms)` |
| Stimulus | `Stimulus (%)` |
| Trigger | `Trigger` |
| Main membrane voltage | `Spikeling Vm (mV)` |
| Auxiliary voltages | `Synapse 1 Vm (mV)`, `Synapse 2 Vm (mV)` |
| Main CC current | `Total Current Input (a.u.)` |
| Main VC current | `Clamp current (nA)` |
| Synaptic inputs | `Synapse 1 Input (a.u.)`, `Synapse 2 Input (a.u.)` in CC; corresponding `(nA)` headers in VC |

The loader rejects duplicate headers, missing required columns, ambiguous clamp-mode headers, nonnumeric or infinite required signals, and invalid timestamps. Missing (NaN) signal values remain missing. Optional channels are retained in the DataFrame but are not validated or interpreted by this introductory example. Do not equate arbitrary model current units with calibrated nA.

### Recording integrity and metadata

The SHA-256 digest is computed from the exact input CSV bytes before parsing. If `recording.metadata.json` accompanies `recording.csv`, the example checks schema version 1, digest, sample count, clamp mode and basic acquisition-provenance fields. The sidecar check is deliberately limited; it is not a full metadata schema validator or an authenticity signature. A mismatched, malformed or unsupported sidecar causes the example to stop, rather than silently accepting uncertain provenance. Unlike the GUI's legacy fallback behaviour, this tutorial chooses to fail closed when an existing sidecar cannot be trusted. A missing sidecar is accepted with unknown provenance.

Preserve the original recording pair and investigate inconsistencies before continuing. Do not edit the digest to make mismatched files appear valid.

## Plot and basic metrics

The generated figure plots the main membrane potential, stimulus and main current against the recorded time axis. Each apparent timing gap begins a separate line segment; NaN samples break the line. The script does not fill gaps, resample, infer spikes or impose a fixed integration interval.

The nominal sample interval is the median of consecutive positive timestamp differences. An apparent gap begins where the next difference exceeds 1.5 times that median, matching the GUI electrophysiology loader's rule. For example, timestamps `[0, 0.1, 0.2, 0.5, 0.6]` ms give a median interval of approximately 0.1 ms and a gap before 0.5 ms. This is a descriptive heuristic, not a reconstruction of omitted device packets. A regular but nominal hardware clock may conceal upstream sample loss.

The reported time span is the last timestamp minus the first; it is not a continuous observation duration if gaps exist. The nominal rate derived from the median interval is not a measurement of wall-clock acquisition throughput. A board speed multiplier changes wall-clock progression, not necessarily the recorded model interval.

Inspect the stimulus and trigger evidence, clamp mode, missing values and voltage range before choosing detection or response-measurement parameters. Continue to [Spike detection](spike-detection.md), [Alignment and averaging](alignment-and-averaging.md), and [Step measurements](step-measurements.md) for the corresponding scientific definitions.

## Export results

The output directory contains:

- `overview.png`: a descriptive figure, not the original recording or a complete analysis.
- `summary.json`: input basename, SHA-256, clamp mode, metadata check status, source and timebase where available, timestamp span, sample count, median interval, apparent gap count, missing-value counts, main current column and Python/package versions.

Keep the original data separately. Save analysis settings and derived files under new names. The output directory must be unused; if execution is interrupted, inspect the partial output and choose another directory for a fresh run. The script does not publish an atomic set of results or perform a complete session integrity audit.

## Suggested checks

| Case | Expected behaviour |
| --- | --- |
| Valid CC or VC recording | Correct clamp mode and current units |
| No acquisition sidecar | Import with unknown acquisition provenance |
| Matching schema-1 sidecar | Core metadata checks pass |
| Mismatched digest or row count | Reject the pair |
| Repeated or reversed timestamp | Reject the recording |
| Timing gap or missing voltage | Preserve the discontinuity in the plot |
| Existing output directory | Refuse to overwrite |

The standalone example was exercised on small synthetic CC and VC fixtures with these conditions. It is not a hardware acceptance test and does not establish that the tutorial CSV reproduces current firmware dynamics. The full bundled tutorial file was not executed in this check.

See the [Python examples and notebooks](example-notebooks.md) for the practical analysis catalogue and its [validation checklist](example-notebooks.md#validation-and-reproducibility). The core CSV rules are source-reviewed against [the desktop recording loader](https://github.com/OpenSourceNeuro/Spikeling/blob/2f6d4c7/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/features/electrophysiology_data_analysis/recording.py) and [metadata reader](https://github.com/OpenSourceNeuro/Spikeling/blob/2f6d4c7/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/recording_metadata.py).

For a runnable CC example, continue with [current-clamp spike timing and isolated steps](example-notebooks.md#current-clamp-spike-timing-and-isolated-steps).

For schema-2 fluorescence recordings, use the separate [calcium imaging example](example-notebooks.md#calcium-imaging-fluorescence-and-stimulus-aligned-responses). Do not use the electrophysiology CSV loader on an imaging triplet.

For versioned extracellular broadband sessions, use the [extracellular A/B recipe comparison](example-notebooks.md#extracellular-broadband-controlled-ab-recipe-comparison). It requires a compatible GUI source checkout and includes an artificial session generator; do not use the introductory CSV loader for these sessions.
