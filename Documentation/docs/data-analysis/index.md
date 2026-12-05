# Data analysis

The Spikeling desktop application provides distinct analysis environments for electrophysiology, calcium imaging and simulated extracellular recordings. Choose the workflow that matches the original acquisition modality, not simply the file extension.

## Choose an analysis workflow

<div class="grid cards spk-home-cards" markdown>

-   **[Electrophysiology](spike-detection.md)**

    Inspect membrane-potential traces and detect spikes, then use [Alignment and averaging](alignment-and-averaging.md) to review stimulus cycles and individual steps, and [Step measurements and response curves](step-measurements.md) to quantify input–output relationships. Use [Comparative experimental analysis](comparative-analysis.md) for pharmacology, paired pulses and stimulus trains.

-   **[Calcium imaging](fluorescence-analysis.md)**

    Inspect simulated optical readouts, normalise fluorescence, detect transients, align responses, compare conditions and evaluate spike inference against separately revealed reference events.

-   **[Extracellular recordings](extracellular-analysis.md)**

    Inspect multichannel synthetic broadband, compare referencing and causal filtering, detect events, extract waveforms, measure spectra and compare recipes on identical saved observations.

</div>

## Recommended workflow

1. Identify the acquisition mode, software version, units and timing information.
2. Keep the raw data and any accompanying metadata or event files together.
3. Inspect the recorded signals before choosing analysis settings.
4. Record the settings used and save analysis outputs separately from the original data.

See [Recording and export](../user-guide/recording-and-export.md), [CSV format](csv-format.md) and the [Python quickstart](python-quickstart.md).

## Python examples

Start with the [Python quickstart](python-quickstart.md) for recording inspection. The [practical Python catalogue](example-notebooks.md) links four downloadable scripts: recording inspection, current-clamp spike and step analysis, calcium imaging analysis, and extracellular A/B analysis. The extracellular example can generate an artificial session locally. These are standalone scripts, not a set of validated experimental datasets or interactive notebooks.

## Keep observation types and units distinct

| Analysis domain | Observable and clock | Event interpretation |
| --- | --- | --- |
| Electrophysiology | Vm in mV on the neuronal sample clock; CC current in model a.u., VC current in nA | Offline upward Vm crossing, not necessarily a numerical reset event or a recorded presynaptic flag |
| Calcium imaging | Acquired camera-frame fluorescence in a.u.; ΔF/F₀ in percent | Optical peak or model-based inferred event, not an independently measured spike |
| Extracellular | Synthetic broadband and processed contact voltages in µV on the nominal model clock; PSD in µV²/Hz | Contact threshold crossing or grouped candidate event, not a uniquely identified neuron |

Use recorded time and its provenance, not display refresh or board speed, for rates, timing and spectra. Distinguish true zero from missing or excluded observations. For optical amplitudes, a difference of two percentages is expressed in percentage points. For step response curves, stimulus (%) and model command current (a.u.) are different quantities; do not infer a calibrated F–I relationship from stimulus percentage or total input current alone.

## Scientific acceptance and reproducibility

The detailed reference pages describe source reviewed at revision `2f6d4c7`. The numerical checks and proposed acceptance cases in those pages are not interchangeable with hardware tests. Use the [practical validation checklist](example-notebooks.md#validation-and-reproducibility) when testing examples or reporting quantitative results. Retain the original recording, all sidecars or session files, the selected interval, parameters, source revision and dependency versions. Record exclusion counts and the reference-event definition before interpreting agreement.

!!! note "Evidence boundary"
    Source review, synthetic numerical checks, a successful documentation build, GUI integration, hardware acceptance and biological validation are distinct levels of evidence. A simulated response or artificial fixture does not establish hardware accuracy, biological validity or clinical applicability. See the [Teaching Hub](../teaching-hub/index.md) for curriculum and validation requirements. Current application behaviour may differ from the audited revision; verify the checkout used for any experiment.
