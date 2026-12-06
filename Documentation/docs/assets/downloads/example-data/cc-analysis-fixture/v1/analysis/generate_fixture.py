"""Deterministic artificial CC example; NOT a Spikeling acquisition.

Usage: python generate_fixture.py NEW_DIRECTORY
Creates raw/, protocol/ and expected/ under a new directory. No dependencies.
"""
import argparse
import csv
import json
from pathlib import Path

DT = 0.1
LEVELS = (-5, 1, 8, 12, 8, 12)
BLOCK = 2000
PRE = 500
ACTIVE = 1000
HEADER = ('Time (ms)', 'Spikeling Vm (mV)', 'Stimulus (%)',
          'Total Current Input (a.u.)', 'Synapse 1 Vm (mV)',
          'Synapse 1 Input (a.u.)', 'Synapse 2 Vm (mV)',
          'Synapse 2 Input (a.u.)', 'Trigger', 'Command current (a.u.)')


def write_csv(path, header, rows):
    with path.open('x', encoding='utf-8', newline='') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(header)
        writer.writerows(rows)


def generate(root):
    root.mkdir(exist_ok=False)
    for name in ('raw', 'protocol', 'expected'):
        (root / name).mkdir()
    v, u = -70.0, -14.0
    rows, events, steps = [], [], []
    for k in range(BLOCK * len(LEVELS)):
        block, phase = divmod(k, BLOCK)
        current = LEVELS[block] if PRE <= phase < PRE + ACTIVE else 0
        # One sequential Euler update, then reset. Row k is the post-update
        # observation labelled k*dt; no claim of matching firmware conventions.
        vn = max(-110.0, v + DT * (.04*v*v + 5*v + 140 - u + current))
        un = u + DT * .02 * (.2*vn - u)
        spike = vn >= 30
        if spike:
            v, u = -65.0, un + 6
            events.append((k, f'{k*DT:.1f}', block + 1))
        else:
            v, u = vn, un
        # Explicit +30 display marker on reset row, distinct from solver state.
        rows.append((f'{k*DT:.1f}', f'{30.0 if spike else v:.6f}', 0,
                     current, 0, 0, 0, 0, int(phase == PRE), current))
    for i, level in enumerate(LEVELS):
        lo = i*BLOCK + PRE
        hi = lo + ACTIVE
        native = sum(lo <= k < hi for k, _, _ in events)
        crossings = sum(float(rows[k-1][1]) <= -20 < float(rows[k][1])
                        for k in range(lo, hi))
        steps.append((i+1, f'{lo*DT:.1f}', f'{hi*DT:.1f}', level,
                      native, crossings, crossings*1000/(ACTIVE*DT)))
    write_csv(root/'raw/cc_steps.csv', HEADER, rows)
    write_csv(root/'protocol/steps.csv', ('trial','onset_ms','offset_ms','command_au'),
              [r[:4] for r in steps])
    write_csv(root/'expected/reset_events.csv', ('original_tick','time_ms','block'), events)
    write_csv(root/'expected/steps.csv', ('trial','onset_ms','offset_ms','command_au',
              'generator_resets','threshold_crossings','rate_hz'), steps)
    # Separate QC-only excerpt: drop three rows during trial 3, blank one Vm
    # during trial 4. No acquisition sidecar is created for either file.
    qc = []
    for k, row in enumerate(rows[:4*BLOCK]):
        if 4700 <= k < 4703:
            continue
        if k == 6700:
            row = (row[0], '', *row[2:])
        qc.append(row)
    write_csv(root/'raw/cc_qc_only.csv', HEADER, qc)
    summary = {'clean_rows':len(rows), 'qc_rows':len(qc), 'qc_gap_boundaries':1,
               'qc_missing_vm':1, 'clean_threshold_crossings':sum(
                   float(rows[k-1][1]) <= -20 < float(rows[k][1])
                   for k in range(1,len(rows))), 'clean_resets':len(events),
               'qc_dropped_original_ticks':[4700,4701,4702], 'qc_blank_vm_tick':6700,
               'expected_clean_included_steps':6,'expected_clean_aligned_steps':6,
               'expected_qc_included_steps':2,'expected_qc_candidate_steps':5,
               'expected_qc_aligned_steps':2}
    (root/'expected/checks.json').write_text(json.dumps(summary,indent=2)+'\n',encoding='utf-8')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    generate(parser.parse_args().output)
