# Current-clamp analysis fixture — v1

!!! warning "Artificial numerical fixture — not a board or emulator recording"
    This deterministic independent Izhikevich-style calculation is intended for import, quality control, threshold detection, firing-rate and step-alignment exercises. The physical board, current desktop emulator and classroom delivery have not been tested with these files. Do not use them to validate hardware or biological fidelity.

## Files and provenance

- [Clean CSV](raw/cc_steps.csv): 12,000 rows, 0.1 ms model grid, six signed command steps.
- [QC-only CSV](raw/cc_qc_only.csv): intentionally incomplete excerpt of the clean file, 7,997 rows, one gap and one missing Vm value. Do not pool it with the clean data.
- [Protocol](protocol/steps.csv): six half-open 100 ms active windows and commanded levels in model-current units.
- [Reset-event reference](expected/reset_events.csv), [expected step results](expected/steps.csv), [QC expectations](expected/checks.json) and [executed checks](expected/validation.json). Reference labels are public; withhold them during an instructional exercise if desired. They are not a blinded evaluation or native GUI flags.
- [Generator](analysis/generate_fixture.py) and [manifest](manifest.json): generation recipe and SHA-256 payload identities.

Each block has 50 ms neutral baseline, 100 ms constant command and 50 ms neutral recovery. The independent solver runs continuously across blocks, with sequential Euler updates, dt 0.1 ms, initial v = -70 mV, u = -14, a = 0.02, b = 0.2, c = -65, d = 6, lower voltage bound -110 mV and reset threshold +30 mV. A +30 mV display marker replaces the post-reset voltage on a reset row; the row label is the nominal update index times dt, not an instrument timestamp. The independently recorded reset event may occur later than the upward -20 mV crossing. No noise, synapses, optical drive or physical stimuli are generated. `Stimulus (%)` is zero throughout; the explicit `Command current (a.u.)` is the planned independent variable and equals total drive only in this isolated fixture. Trigger marks step onset, not a spike. No native acquisition sidecar is included because the file was not acquired from the board or the desktop emulator. The package manifest supplies the artificial origin and clocks.

## Analysis recipe

Use the separate environment and scripts in [Python examples and notebooks](../../../../../data-analysis/example-notebooks.md). Download `inspect_recording.py` and `analyse_electrophysiology.py` into the same working folder. Copy the two CSV files to that folder or use their full paths. In an activated analysis environment, run the following in a fresh output location:

```powershell
python inspect_recording.py cc_steps.csv --output inspect-clean
python inspect_recording.py cc_qc_only.csv --output inspect-qc
python analyse_electrophysiology.py cc_steps.csv --axis command-current --threshold -20 --baseline 0 --tolerance 0.05 --pre-ms 10 --post-ms 20 --output clean-analysis
python analyse_electrophysiology.py cc_qc_only.csv --axis command-current --threshold -20 --baseline 0 --tolerance 0.05 --pre-ms 10 --post-ms 20 --output qc-analysis
```

The two scripts were checked against their exact reviewed Git blobs and executed on both inputs. Compare numerical outputs to the references with absolute tolerance 1e-8 Hz for rates and exact counts/statuses; record your environment. Use the named command column, not the zero stimulus marker. Do not add a fabricated acquisition sidecar or treat the original files as modifiable working copies.

| Command (a.u.) | Eligible steps | Rate (Hz) | Response fraction |
| ---: | ---: | ---: | ---: |
| -5 | 1 | 0 | 0 |
| 1 | 1 | 0 | 0 |
| 8 | 2 | 30 | 1 |
| 12 | 2 | 50 | 1 |

There are 16 independent-generator resets and 16 detector crossings at the declared threshold, not necessarily coincident in time. Both silence trials have undefined first-spike latency. Sample SD is undefined for the one-trial groups and zero for the repeated rate values. Repeats are from one deterministic model trajectory, not independent boards or biological replicates.

For the QC exercise, the +8 a.u. step is split into two incomplete candidates by the gap (original ticks 4700–4702 removed), and the +12 a.u. step is excluded for missing Vm at original tick 6700. Five candidate rows remain, but only two steps are eligible and aligned. Invalid rate values are blank, not zero. The QC excerpt is neither independent evaluation data nor a model of real packet loss.

For regeneration, save the generator and run `python generate_fixture.py NEW_DIRECTORY` with a nonexistent output directory. It creates the raw, protocol and independent reference files; the executed validation record and release manifest are maintained separately. Never regenerate over an accepted version. See [Teaching resources](../../../../../teaching-hub/teaching-resources.md) for the wrapper contract and release checks. These original generated numerical data contain no third-party recordings or personal information. Proposed repository distribution terms for the generator and data are recorded separately in the manifest; maintainer approval is still required before public release.
