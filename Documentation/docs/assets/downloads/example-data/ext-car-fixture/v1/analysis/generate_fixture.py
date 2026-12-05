"""Generate and independently measure two artificial broadband input tables.

No dependency on the GUI. These CSVs are generator inputs, NOT session exports.
"""
from argparse import ArgumentParser
import csv
import json
from math import sin, pi, sqrt
from pathlib import Path

RATE = 10000
N = 8000
FIRST = 10
TICK = 110
ANCHORS = (1000, 3000, 5000, 7000)
CONTACTS = ('E1', 'E2', 'E3', 'E4')
HEADER = ('accepted_index', 'model_tick', 'model_time_ms', *(f'{c}_uV' for c in CONTACTS))
PATTERNS = {'symmetric': (-40, -40, -40, -40), 'asymmetric': (-64, -32, -32, -32)}


def write_csv(path, header, rows):
    with path.open('x', encoding='utf-8', newline='') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(header)
        writer.writerows(rows)


def make_values(pattern):
    # Repeat a quantised 200-row sine cycle so all four events have exactly
    # the same interference phase. Decimal precision is explicit.
    cycle = [round(2 * sin(2 * pi * j / 200), 6) for j in range(200)]
    result = []
    for i in range(N):
        amplitude = next((1 if a <= i < a+4 else -.25 for a in ANCHORS if a <= i < a+8), 0)
        result.append(tuple(round(cycle[i % 200] + amplitude * x, 6) for x in pattern))
    return result


def reference(values):
    return [tuple(x - sum(row)/4 for x in row) for row in values]


def groups(values, threshold=-15):
    # Independent reference, no calls to the production offline engine.
    crossings = []
    for c in range(4):
        last = -100
        for i in range(1, len(values)):
            if values[i-1][c] > threshold >= values[i][c] and i-last >= 6:
                crossings.append((i, c)); last = i
    result = []
    for i, c in sorted(crossings):
        if not result or i-result[-1][0][0] >= 4:
            result.append([])
        result[-1].append((i, c))
    return result


def measure(values):
    events = groups(values)
    offsets = range(-10, 21)
    snippets = [[values[group[0][0]+j] for j in offsets] for group in events
                if group[0][0] >= 10 and group[0][0]+20 < len(values)]
    pp = None
    if snippets:
        mean = [[sum(s[i][k] for s in snippets)/len(snippets) for k in range(4)] for i in range(31)]
        pp = [max(r[c] for r in mean)-min(r[c] for r in mean) for c in range(4)]
    return dict(group_count=len(events), contact_crossings=sum(map(len, events)),
                group_indices=[FIRST+g[0][0] for g in events],
                crossing_contacts=[[CONTACTS[c] for _,c in g] for g in events],
                baseline_rms_uV=[sqrt(sum(r[c]**2 for r in values[:500])/500) for c in range(4)],
                waveform_count=len(snippets), mean_waveform_peak_to_peak_uV=pp)


def generate(root):
    root.mkdir(exist_ok=False)
    for sub in ('raw','protocol','expected'):
        (root/sub).mkdir()
    result = dict(rate_hz=RATE, first_index=FIRST, end_index=FIRST+N, first_tick=TICK,
                  baseline_interval=[FIRST,FIRST+500], spectrum_bin_spacing_hz=RATE/N,
                  threshold_uv=-15, refractory_ms=.6, grouping_ms=.4, tolerance_ms=2,
                  waveform_window_ms=[1,2], numeric_atol=1e-8, cases={})
    ref_rows = []
    for name, pattern in PATTERNS.items():
        raw = make_values(pattern)
        car = reference(raw)
        a, b = measure(raw), measure(car)
        assert a['group_indices'] == [FIRST+i for i in ANCHORS]
        assert a['contact_crossings'] == 16
        assert b['group_count'] == (0 if name=='symmetric' else 4)
        assert b['contact_crossings'] == (0 if name=='symmetric' else 4)
        assert max(abs(sum(row)) for row in car) < 1e-10
        shared = set(a['group_indices']) & set(b['group_indices'])
        result['cases'][name] = dict(a=a,b=b,agreement={'matched':len(shared),
              'left_only':a['group_count']-len(shared),'right_only':b['group_count']-len(shared), 'ambiguous_right':0},
              car_event_residual_uV=[x-sum(pattern)/4 for x in pattern],
              car_positive_lobe_residual_uV=[-.25*(x-sum(pattern)/4) for x in pattern])
        write_csv(root/'raw'/f'{name}_broadband.csv', HEADER,
            ((FIRST+i,TICK+i,f'{(TICK+i)/10:.1f}',*(f'{x:.6f}' for x in row)) for i,row in enumerate(raw)))
        for g in ANCHORS:
            ref_rows.append((name,FIRST+g,TICK+g,f'{(TICK+g)/10:.1f}', 'constructed_pulse_onset'))
    write_csv(root/'expected'/'pulse_onsets.csv', ('case','accepted_index','model_tick','model_time_ms','provenance'), ref_rows)
    write_csv(root/'protocol'/'conditions.csv', ('case','E1_negative_uV','E2_negative_uV','E3_negative_uV','E4_negative_uV','positive_lobe_factor','common_interference_peak_uV','common_interference_hz'),
        ((name,*pattern,-.25,2,50) for name,pattern in PATTERNS.items()))
    (root/'expected'/'checks.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n',encoding='utf-8')


if __name__ == '__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('--output',type=Path,required=True,help='New directory for generated input tables and references')
    generate(p.parse_args().output)
