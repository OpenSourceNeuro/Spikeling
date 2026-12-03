"""Build native sessions using the installed checkout's official writer.

Input CSVs are artificial broadband, not live model or hardware data. This
script also invokes the existing standalone A/B wrapper and checks results.
Requires Python 3.12+, NumPy, SciPy and a compatible Spikeling source checkout.
"""
from argparse import ArgumentParser
import csv
from hashlib import sha256
import json
from pathlib import Path
import platform
import subprocess
import sys
from uuid import uuid4

import numpy as np
import scipy

from generate_fixture import ANCHORS, FIRST, HEADER, N, PATTERNS, RATE, TICK

PACKAGE = Path(__file__).resolve().parents[1]
REASON = 'Artificial teaching fixture; no model or hardware acquisition'


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def payloads():
    meta = json.loads((PACKAGE/'manifest.json').read_text(encoding='utf-8'))
    seen = set()
    for entry in meta['files']:
        rel = Path(entry['path'])
        path = PACKAGE / rel
        require(not rel.is_absolute() and '..' not in rel.parts and path.resolve().is_relative_to(PACKAGE)
                and not path.is_symlink() and path.is_file(), f'Unsafe or missing payload: {rel}')
        require(rel.as_posix() not in seen, f'Duplicate payload: {rel}')
        seen.add(rel.as_posix())
        require(path.stat().st_size == entry['bytes'] and digest(path) == entry['sha256'],
                f'Payload integrity failure: {rel}')
    for name in PATTERNS:
        require(f'raw/{name}_broadband.csv' in seen, 'Missing raw manifest entry')
    require('expected/checks.json' in seen, 'Missing reference manifest entry')
    return meta


def read_input(name):
    with (PACKAGE/'raw'/f'{name}_broadband.csv').open(encoding='utf-8', newline='') as f:
        reader = csv.reader(f)
        require(tuple(next(reader)) == HEADER, 'Unexpected broadband input header')
        rows = np.array([[float(v) for v in r] for r in reader], dtype=np.float64)
    require(rows.shape == (N,7) and np.isfinite(rows).all(), 'Bad broadband input shape or values')
    require(np.array_equal(rows[:,0], np.arange(FIRST,FIRST+N)) and
            np.array_equal(rows[:,1], np.arange(TICK,TICK+N)) and
            np.allclose(rows[:,2], rows[:,1]/10, rtol=0, atol=1e-8), 'Bad accepted index or model clock')
    return np.ascontiguousarray(rows[:,3:]), np.ascontiguousarray(rows[:,2])


def build(path, name, values, time, root):
    from spikeling_gui.features.extracellular.acquisition import (
        Acquisition, AcquisitionBlock, BroadbandBlock, Capture, Clock, Epoch,
        Event, InputBlock, ProcessedBlock, SampleSpan, CONTACTS)
    from spikeling_gui.features.extracellular.session_writer import SessionWriter
    from spikeling_gui.features.extracellular.session_reader import SessionReader

    acq = Acquisition(uuid4(), 'emulator', 1)
    span = SampleSpan(acq, 0, 0, FIRST, N, TICK, Clock.EMULATOR_TICK,
                      host_observed_ns=123456)
    flags = np.zeros(N, dtype=np.uint8)
    events = []
    # Constructed live recipe A evidence; not native spikes or launch truth.
    for row in ANCHORS:
        flags[row] = 1
        group = Event('grouped_detection', span, FIRST+row, None, 'artificial_fixture')
        events.append(group)
        events.extend(Event('contact_crossing', span, FIRST+row, c, 'artificial_fixture', group.id)
                      for c in CONTACTS)
    # The settings shape follows the existing create_demo example. No claimed
    # geometry calibration, model or physical acquisition is represented.
    settings = (
        ('source', (False, (False, False), (False, False, False), 'artificial fixture')),
        ('synthetic', ('template', ((25,25,25,25),)*3, (), 0.0)),
        ('processing', (False, None, None, None)),
        ('detection', (-15,.6,.4,-20,3)),
        ('pacing', ('emulator',1)),
    )
    inputs = InputBlock(span, np.full((N,3),-65.), np.zeros(N), np.zeros(N),
                        time, None, (False,False,False), False)
    block = AcquisitionBlock(inputs, BroadbandBlock(span, values),
        ProcessedBlock(span, values.copy(), -15, flags, 0), tuple(events),
        Epoch(0,0,FIRST,settings,(),REASON+'; '+name))
    writer = SessionWriter(path, Capture(uuid4(),acq,FIRST), chunk_rows=4096, include_truth=False)
    try:
        require(writer.offer(block), writer.error or 'Fixture block rejected')
    finally:
        writer.stop(REASON)
        require(writer.wait(30) and writer.status == 'complete', writer.error or 'Fixture session failed')
    reader = SessionReader(path, strict_partial=True)
    require((reader.first_index,reader.end_index)==(FIRST,FIRST+N), 'Accepted interval differs')
    require(reader.manifest['status']=='complete' and not reader.manifest['native_truth'], 'Unexpected session status/truth')
    require(reader.manifest['stop_reason']==REASON, 'Missing artificial provenance')
    return reader


def snapshot(path):
    return {p.relative_to(path).as_posix():digest(p) for p in path.rglob('*') if p.is_file()}


def check_result(name, path, values, expected):
    result=json.loads((path/'provenance.json').read_text(encoding='utf-8'))
    details=json.loads((path/'comparison.json').read_text(encoding='utf-8'))
    require(result['accepted_interval']==[FIRST,FIRST+N], 'Wrong analysis interval')
    require(result['agreement']==expected['agreement'], 'A/B agreement differs')
    require(result['excluded_from_common_comparison']=={'a':0,'b':0}, 'Unexpected excluded detections')
    require(result['spectrum_interval']==[FIRST,FIRST+N], 'Spectrum interval differs')
    require(result['broadband_sha256']==sha256(values.astype('<f8',copy=False).tobytes(order='C')).hexdigest(),
            'Broadband bytes differ from input')
    require(result['measurements']['baseline_available'] and result['measurements']['baseline_interval']==[FIRST,FIRST+500], 'Baseline unavailable')
    for letter in ('a','b'):
        want=expected[letter]; measure=result['measurements'][letter]
        got=details[f'analysis_{letter}']['groups']
        require(result['group_counts'][letter]==want['group_count']==len(got), f'{letter} group count differs')
        require([g['sample'] for g in got]==want['group_indices'], f'{letter} group indices differ')
        require([[c['contact'] for c in g['crossings']] for g in got]==want['crossing_contacts'], f'{letter} crossing contacts differ')
        require(measure['waveform_count']==want['waveform_count'], f'{letter} waveform count differs')
        require(np.allclose(measure['baseline_rms_uV'],want['baseline_rms_uV'],rtol=0,atol=1e-8), f'{letter} baseline RMS differs')
        pp=measure['mean_waveform_peak_to_peak_uV']; ref=want['mean_waveform_peak_to_peak_uV']
        require((pp is None if ref is None else pp is not None and np.allclose(pp,ref,rtol=0,atol=1e-8)), f'{letter} mean waveform range differs')
    with (path/'processed.csv').open(encoding='utf-8',newline='') as f:
        rows=list(csv.DictReader(f))
    require(len(rows)==N and [int(r['sample']) for r in rows]==list(range(FIRST,FIRST+N)), 'Processed row coverage differs')
    contacts=('E1','E2','E3','E4')
    a=np.array([[float(r[f'a_{c}_uV']) for c in contacts] for r in rows]); b=np.array([[float(r[f'b_{c}_uV']) for c in contacts] for r in rows])
    require(np.array_equal(a,values), 'Recipe A did not preserve unreferenced broadband')
    require(np.allclose(b,values-values.mean(axis=1,keepdims=True),rtol=0,atol=1e-8), 'Recipe B differs from four-contact CAR')
    with (path/'spectrum.csv').open(encoding='utf-8',newline='') as f:
        s=list(csv.DictReader(f))
    hz=np.array([float(r['frequency_hz']) for r in s])
    require(len(hz)==N//2+1 and np.allclose(hz,np.arange(len(hz))*RATE/N,rtol=0,atol=1e-8), 'Spectrum grid differs')
    return {'case':name,'status':'PASS','provenance':result,'native_session_validation':'completed with local checkout'}


def main():
    p=ArgumentParser(description=__doc__)
    p.add_argument('--gui-root',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True)
    p.add_argument('--analysis-script',type=Path,help='Override path to existing standalone analyse_extracellular.py')
    args=p.parse_args()
    root=args.gui_root.resolve(); output=args.output.resolve()
    require(not output.exists() and output.parent.is_dir() and not output.is_relative_to(PACKAGE),
            'Choose a new directory outside the teaching package under an existing parent')
    engine=root/'spikeling_gui/features/extracellular'
    require((engine/'session_writer.py').is_file(), 'Invalid --gui-root')
    script=(args.analysis_script or root.parents[1]/'Documentation/docs/assets/downloads/python/analyse_extracellular.py').resolve()
    require(script.is_file(), 'Cannot locate existing standalone analysis script')
    payloads(); expected=json.loads((PACKAGE/'expected/checks.json').read_text(encoding='utf-8'))
    sys.path.insert(0,str(root))
    from spikeling_gui.features import extracellular
    require(Path(extracellular.__file__).resolve().parent==engine, 'Different Spikeling package imported')
    output.mkdir(exist_ok=False)
    records=[]
    for name in PATTERNS:
        values,time=read_input(name)
        session=output/f'{name}.spikeling'; analysis=output/f'{name}-analysis'
        build(session,name,values,time,root)
        before=snapshot(session)
        subprocess.run([sys.executable,str(script),str(session),'--gui-root',str(root),'--output',str(analysis),
                        '--baseline','10','500','--threshold-uv','-15','--refractory-ms','.6','--grouping-ms','.4',
                        '--tolerance-ms','2'],check=True)
        records.append(check_result(name,analysis,values,expected['cases'][name]))
        require(before==snapshot(session), 'Offline analysis modified source session')
    record={'status':'PASS','package_manifest_sha256':digest(PACKAGE/'manifest.json'),
            'python':platform.python_version(),'numpy':np.__version__,'scipy':scipy.__version__,
            'analysis_script_sha256':digest(script),'cases':records,
            'limitations':'Constructed artificial input only; no GUI acquisition, model, physical interface or teaching validation.'}
    (output/'local_validation.json').write_text(json.dumps(record,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    print('PASS: both native sessions, offline comparisons and source preservation')


if __name__=='__main__':
    main()
