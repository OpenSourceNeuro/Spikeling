"""Preserve real serialized recordings across disposable update transactions.

The executable contents are deliberately synthetic; startup is simulated. No
physical device, real installation, GUI close, or network is used here.
"""
import hashlib
import json
from pathlib import Path
from uuid import uuid4
import zipfile

import pandas as pd
import pytest

from spikeling_gui.recording_metadata import (
    RecordingMetadata, metadata_path, read_metadata, write_recording,
)
from spikeling_gui.features.extracellular.acquisition import Capture
from spikeling_gui.features.extracellular.session_reader import SessionReader
from spikeling_gui.features.extracellular.session_writer import SessionWriter
from spikeling_gui.updates import activation, data_merge, health, installer, recovery, transaction as tx, worker
from test_extracellular_session import acquisition, block


def snapshot(root):
    return {p.relative_to(root).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in root.rglob('*') if p.is_file()}


def capture_pair(folder, source):
    path = folder / (source + '.csv')
    frame = {'Time (ms)': [0., .1, .2], 'Vm (mV)': [-65., -63., -60.]}
    metadata = RecordingMetadata(source, 'CC', .1, 'nominal_sample_index', 'test')
    metadata.observe(0, {'gain': 1.0})
    write_recording(path, frame, metadata)
    return path


def capture_session(folder, capture, *, failed=False, monkeypatch):
    target = folder / ('failed.spikeling' if failed else 'complete.spikeling')
    with monkeypatch.context() as patch:
        if failed:
            def fail_publish(writer):
                raise OSError('injected final publication failure')
            patch.setattr(SessionWriter, '_publish', fail_publish)
        writer = SessionWriter(target, capture, chunk_rows=4)
        try:
            assert writer.offer(block(capture.acquisition, 10, 9))
        finally:
            writer.stop()
            assert writer.wait(10)
        assert writer.status == ('failed' if failed else 'complete'), writer.error
    return writer.partial if failed else writer.target


@pytest.mark.parametrize('timing', ['before-staging', 'after-staging'])
@pytest.mark.parametrize('outcome', ['commit', 'rollback', 'abandon'])
def test_scientific_data_survives_transaction(tmp_path, monkeypatch, timing, outcome):
    root = tmp_path / 'install'
    root.mkdir()
    binary = root / 'Spikeling.exe'
    binary.write_bytes(b'old executable')
    folder = root / 'Data/Recordings'
    folder.mkdir(parents=True)
    for name in ('Neurons/custom.csv', 'Stimuli/custom.csv', 'Tutorials/custom.txt'):
        path = root / 'Data' / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(b'user-edited resource\n')
    outside = tmp_path / 'external-recordings'
    outside.mkdir()
    external = capture_pair(outside, 'board')
    external_before = snapshot(outside)
    complete_capture = Capture(uuid4(), acquisition(), 10)
    partial_capture = Capture(uuid4(), acquisition(), 10)
    partial_name = f'failed.spikeling.{partial_capture.id.hex}.partial'

    def record():
        pairs = [capture_pair(folder, source) for source in ('board', 'emulator')]
        sessions = [capture_session(folder, complete_capture, monkeypatch=monkeypatch),
                    capture_session(folder, partial_capture, failed=True, monkeypatch=monkeypatch)]
        assert sessions[1].name == partial_name
        return pairs, sessions

    if timing == 'before-staging':
        pairs, sessions = record()
        before_staging = snapshot(root / 'Data')

    archive = tmp_path / 'release.zip'
    with zipfile.ZipFile(archive, 'w') as bundle:
        bundle.writestr('Spikeling.exe', b'new executable')
        for name in ('board.csv', 'board.metadata.json', 'emulator.csv',
                     'emulator.metadata.json', 'complete.spikeling/manifest.json',
                     partial_name + '/manifest.json'):
            bundle.writestr('Data/Recordings/' + name, b'conflicting distributed contents')
        for name in ('Neurons/custom.csv', 'Stimuli/custom.csv', 'Tutorials/custom.txt'):
            bundle.writestr('Data/' + name, b'distributed resource')
        bundle.writestr('Data/Neurons/new.csv', b'new distributed resource')
    contents = archive.read_bytes()
    monkeypatch.setattr(installer, 'is_frozen', lambda: True)
    monkeypatch.setattr(installer, 'host_platform_key', lambda: 'Windows')
    transaction, _ = installer.prepare_verified_update(tx.VerifiedArchive(
        archive, hashlib.sha256(contents).hexdigest(), len(contents), 'v99.0.0'), root)
    assert binary.read_bytes() == b'old executable'
    if timing == 'after-staging':
        pairs, sessions = record()
    else:
        assert snapshot(root / 'Data') == before_staging
    before = snapshot(root / 'Data')
    session_counts = [SessionReader(path, strict_partial=True).sample_count for path in sessions]
    assert session_counts == [9, 9]

    if outcome == 'abandon':
        history = recovery.abandon_preparation(root, transaction.id)
        assert snapshot(root / 'Data') == before
        expected_state, expected_binary = 'ABORTED', b'old executable'
    else:
        data_merge.merge_verified_data(transaction)
        assert transaction.read()['state'] == 'DATA_MERGED'
        expected = dict(before, **{'Neurons/new.csv': hashlib.sha256(b'new distributed resource').hexdigest()})
        assert snapshot(root / 'Data') == expected
        activation.activate_executable(transaction)
        assert binary.read_bytes() == b'new executable'
        assert snapshot(root / 'Data') == expected
        # Exercise the actual startup-confirmation state machine, with only
        # the executable process launch simulated (never execute fake bytes).
        (transaction.lock_dir / worker.WORKER_DIR).mkdir()
        class Process:
            def poll(self):
                return None if outcome == 'commit' else 1
        def launch(target, active, token):
            if outcome == 'commit':
                health.acknowledge_startup((active, token, 'v99.0.0'))
            return Process()
        monkeypatch.setattr(health, '_launch', launch)
        result = health.launch_and_confirm(transaction, timeout=1, stability=0)
        assert result == (0 if outcome == 'commit' else 1)
        expected_state = 'COMMITTED' if outcome == 'commit' else 'ROLLED_BACK'
        expected_binary = b'new executable' if outcome == 'commit' else b'old executable'
        assert transaction.read()['state'] == expected_state
        assert snapshot(root / 'Data') == expected
        history = recovery.archive_terminal(root, transaction.id)
        assert snapshot(root / 'Data') == expected
    assert json.loads((history / tx.JOURNAL_NAME).read_text(encoding='utf-8'))['state'] == expected_state
    assert tx.inspect_transaction(root).state == 'NONE'
    assert binary.read_bytes() == expected_binary
    assert snapshot(outside) == external_before
    assert external.is_file()
    for path in pairs:
        checksum = hashlib.sha256(path.read_bytes()).hexdigest()
        frame = pd.read_csv(path)
        metadata, diagnostic = read_metadata(path, checksum, len(frame), 'CC')
        assert not diagnostic and metadata['source'] == path.stem
        assert metadata['sample_count'] == 3
        assert metadata['settings_at_sample'][0]['settings'] == {'gain': 1.0}
        assert frame['Vm (mV)'].tolist() == [-65., -63., -60.]
        assert metadata_path(path).is_file()
    assert [SessionReader(path, strict_partial=True).sample_count for path in sessions] == session_counts
    assert SessionReader(sessions[1]).recovered
    assert SessionReader(sessions[1]).failure is not None


@pytest.mark.parametrize('backend', ['imaging', 'legacy-extracellular'])
def test_native_csv_set_survives_late_merge(tmp_path, monkeypatch, backend):
    """Use actual exporter methods, without starting acquisition or a GUI."""
    from types import SimpleNamespace
    from spikeling_gui.recording_publication import RecordingDestination
    from spikeling_gui.features.extracellular.legacy_import import LegacyRecording

    root = tmp_path / 'install'
    folder = root / 'Data/Recordings'
    folder.mkdir(parents=True)
    binary = root / 'Spikeling.exe'
    binary.write_bytes(b'old executable')
    path = folder / 'capture.csv'
    suffixes = ('_frames.csv', '_meta.json') if backend == 'imaging' else ('_meta.json',)
    destination = RecordingDestination.capture(path, suffixes)
    archive = tmp_path / 'release.zip'
    with zipfile.ZipFile(archive, 'w') as bundle:
        bundle.writestr('Spikeling.exe', b'new executable')
        for output in destination.outputs:
            bundle.writestr(output.relative_to(root).as_posix(), b'distributed conflict')
    contents = archive.read_bytes()
    monkeypatch.setattr(installer, 'is_frozen', lambda: True)
    monkeypatch.setattr(installer, 'host_platform_key', lambda: 'Windows')
    transaction, _ = installer.prepare_verified_update(tx.VerifiedArchive(
        archive, hashlib.sha256(contents).hexdigest(), len(contents), 'v99.0.0'), root)

    if backend == 'imaging':
        from spikeling_gui.features.imaging import scope
        graph = SimpleNamespace(_recording_path=path, _rec_meta={},
                                _recording_destination=destination,
                                _samples=[tuple(range(len(scope.SAMPLE_COLUMNS)))],
                                _frames=[tuple(range(len(scope.FRAME_COLUMNS)))])
        scope.ImagingGraph._export_csv(graph)
    else:
        from spikeling_gui.features.extracellular.scope import ExtraCellularGraph
        keys = ('stim', 'trig', 'vm1', 'vm2', 'vm3', 'gt_spike1', 'gt_spike2', 'gt_spike3',
                'ch1_uV', 'ch2_uV', 'ch3_uV', 'ch4_uV', 'threshold_uV', 'event')
        graph = SimpleNamespace(recording_path=path, _rec={k: [0., 0.] for k in keys},
                                _rec_metadata={'event_column': 'sample_aligned_merged_detection_v1'},
                                _recording_targets=destination.expected,
                                _output_paths=ExtraCellularGraph._output_paths)
        graph._rec['t_ms'] = [0., .1]
        ExtraCellularGraph._export_csv(graph)
    before = snapshot(folder)
    assert len(before) == len(destination.outputs)
    data_merge.merge_verified_data(transaction)
    activation.activate_executable(transaction)
    activation.rollback_executable(transaction)
    recovery.archive_terminal(root, transaction.id)
    assert snapshot(folder) == before
    assert binary.read_bytes() == b'old executable'
    if backend == 'imaging':
        meta = json.loads(path.with_name('capture_meta.json').read_text(encoding='utf-8'))
        assert meta['n_samples'] == meta['n_frames'] == 1
        for key, file in [('samples_csv', path), ('frames_csv', path.with_name('capture_frames.csv'))]:
            assert hashlib.sha256(file.read_bytes()).hexdigest() == meta['file_sha256'][key]
    else:
        assert LegacyRecording(path).sample_count == 2
