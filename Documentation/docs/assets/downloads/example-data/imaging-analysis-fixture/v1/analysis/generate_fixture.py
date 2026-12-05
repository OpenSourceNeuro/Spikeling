"""Generate deterministic artificial schema-2 imaging teaching inputs.

Not a recording from Spikeling, its GUI emulator, or a biological preparation.
The schema requires source='emulator'; that is a compatibility token only.
"""
import argparse
import csv
from hashlib import sha256
import json
from pathlib import Path

SAMPLES = ('Time (ms)', 'Stim', 'Trigger', *(f'Vm{i} (mV)' for i in range(1, 4)),
           *(f'Ca{i} (uM)' for i in range(1, 4)), *(f'F{i} (a.u.)' for i in range(1, 4)),
           'FrameIdx', 'FrameTime (ms)', *(f'Calcium event {i}' for i in range(1, 4)))
FRAMES = ('FrameIdx', 'FrameTime (ms)', 'NearestSampleIdx', *(f'F{i} (a.u.)' for i in range(1, 4)),
          'SourceSampleTime (ms)', *(f'DF/F0 {i} (%)' for i in range(1, 4)))
ANCHORS = (500, 1300)
PEAKS = (20, 40, 60)


def write_csv(path, header, rows):
    with path.open('w', encoding='utf-8', newline='') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(header)
        writer.writerows(rows)


def dump(path, value):
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + '\n', encoding='utf-8', newline='\n')


def triangle(t, rise, fall):
    return sum(max(0, min((t-a)/rise, (a+rise+fall-t)/fall)) for a in ANCHORS)


def make_triplet(raw, stem, qc):
    times = [t for t in range(2001) if not (qc and 251 <= t <= 253)]
    camera = [t for t in range(0, 2001, 10) if not (qc and t == 600)]
    sample_indices = {t: i for i, t in enumerate(times)}
    camera_indices = {t: i for i, t in enumerate(camera)}
    frame_values = {}
    frame_rows = []
    for t in camera:
        dff = [round(p*triangle(t, 100, 100), 6) for p in PEAKS]
        f = [round(110 + p, 6) for p in dff]  # baseline 100 + additive background 10
        if qc and t == 1400:
            f[1] = dff[1] = ''
        frame_values[t] = f
        frame_rows.append([camera_indices[t], t, sample_indices[t], *f, t, *dff])
    sample_rows = []
    held = None
    for t in times:
        if t in camera_indices:
            held = t
        event = int(t in ANCHORS)
        # Constructed reference traces, not a numerical neuron or indicator solver.
        vm = 30 if event else -70
        ca = [f'{0.1 + 0.1*k*triangle(t, 20, 100):.6f}' for k in (1, 2, 3)]
        stim = 1 if any(a <= t < a+20 for a in ANCHORS) else 0
        sample_rows.append([t, stim, event, vm, vm, vm, *ca, *frame_values[held],
                            camera_indices[held], held, event, event, event])
    samples = raw / f'{stem}.csv'
    frames = raw / f'{stem}_frames.csv'
    write_csv(samples, SAMPLES, sample_rows)
    write_csv(frames, FRAMES, frame_rows)
    dump(raw / f'{stem}_meta.json', {
        'schema_version': 2,
        'source': 'emulator',
        'fixture_origin': 'independent artificial teaching data; source is schema compatibility only, not a GUI acquisition',
        'indicator_name': 'Artificial triangular reference (not a GECI)',
        'fluorescence_model': 'Constructed triangular optical pulses, independent of the illustrative calcium trace',
        'imaging_params': {'frame_rate': 100},
        'sample_interval_ms_fallback': 1,
        'n_samples': len(sample_rows), 'n_frames': len(frame_rows),
        'columns': {'samples_csv': list(SAMPLES), 'frames_csv': list(FRAMES)},
        'file_sha256': {'samples_csv': sha256(samples.read_bytes()).hexdigest(),
                        'frames_csv': sha256(frames.read_bytes()).hexdigest()},
        'event_provenance': ['constructed_protocol_event'],
        'timing_interruptions': [],
        'fixture_modifications': ['remove model rows 251-253 ms; omit camera frame at 600 ms; blank F2 and recorded DFF2 at 1400 ms'] if qc else [],
        'fixture_baseline_corrected_au': [100, 100, 100],
        'fixture_background_au': 10,
    })


def generate(root):
    root.mkdir(parents=True, exist_ok=False)
    for folder in ('raw', 'protocol', 'expected'):
        (root / folder).mkdir()
    make_triplet(root/'raw', 'imaging_clean', False)
    make_triplet(root/'raw', 'imaging_qc_only', True)
    write_csv(root/'protocol/conditions.csv', ('trial', 'anchor_ms', 'stimulus_end_ms', 'analysis_start_ms', 'analysis_end_ms'),
              [(i, a, a+20, a-100, a+500) for i,a in enumerate(ANCHORS,1)])
    write_csv(root/'expected/reference_events.csv', ('channel', 'model_time_ms', 'reference_kind'),
              [(k,a,'constructed_calcium_event') for k in (1,2,3) for a in ANCHORS])
    write_csv(root/'expected/clean_peaks.csv', ('channel', 'peak_ms', 'peak_dff_percent', 'expected_latency_from_anchor_ms'),
              [(k,a+100,p,100) for k,p in enumerate(PEAKS,1) for a in ANCHORS])
    dump(root/'expected/checks.json', {
        'recipe': {'percentile': 20, 'background': 10, 'prominence': 5, 'separation_ms': 150,
                   'pre_ms': 100, 'post_ms': 500, 'source': 'trigger'},
        'clean': {'model_samples': 2001, 'camera_frames': 201, 'sample_gaps': 0, 'frame_gaps': 0,
                  'peaks_per_channel': [2,2,2], 'eligible_trials_per_channel': [2,2,2],
                  'mean_peak_dff_percent': list(PEAKS), 'sample_sd_at_mean_peak_pp': [0,0,0]},
        'qc': {'model_samples': 1998, 'camera_frames': 200, 'sample_gaps': 1, 'frame_gaps': 1,
               'missing_frame_fluorescence_per_channel': [0,1,0], 'eligible_trials_per_channel': [1,0,1],
               'peaks_per_channel': [1,0,1], 'mean_peak_dff_percent': [20,None,60],
               'sample_sd_at_mean_peak_pp': [None,None,None]},
    })


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('output', type=Path, help='New directory for generated files')
    generate(p.parse_args().output)
