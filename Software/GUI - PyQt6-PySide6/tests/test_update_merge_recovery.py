"""Offline pre-activation recovery, including interrupted real add-only merges."""
import hashlib
import os
import sys
from pathlib import Path
from unittest.mock import Mock

import pytest
from spikeling_gui.updates import activation, data_merge, instance, recovery, transaction as tx, worker


@pytest.fixture
def staged(tmp_path, monkeypatch):
    root = tmp_path / 'install'
    root.mkdir()
    binary = root / 'Spikeling.exe'
    binary.write_bytes(b'old executable')
    recording = root / 'Data/Recordings/session.csv'
    recording.parent.mkdir(parents=True)
    recording.write_bytes(b'user recording')
    archive = tmp_path / 'asset.zip'
    archive.write_bytes(b'archive')
    t = tx.PreparationTransaction.begin(root, tx.VerifiedArchive(
        archive, hashlib.sha256(b'archive').hexdigest(), 7, 'v2'), 'v1')
    payload = t.lock_dir.parent / 'stage-test' / 'payload'
    for name, content in [('Spikeling.exe', b'new executable'),
                          ('Data/Recordings/session.csv', b'distributed'),
                          ('Data/Neurons/new.csv', b'new model'),
                          ('Data/Stimuli/new.csv', b'new stimulus')]:
        path = payload / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
    digest = data_merge.record_inventory(t, payload, binary.name)
    t.transition('STAGED', plan={'executable_name': binary.name,
                                 'payload_dir': str(payload.relative_to(root)),
                                 'data_inventory_sha256': digest,
                                 'binary_sha256': hashlib.sha256(b'new executable').hexdigest()})
    monkeypatch.setattr(sys, 'frozen', True, raising=False)
    monkeypatch.setattr(sys, 'executable', str(binary))
    monkeypatch.setattr(worker.subprocess, 'Popen', Mock(return_value=Mock()))
    _, token = worker.launch_worker(t)
    claim = t.lock_dir / worker.WORKER_DIR
    (claim / 'running').mkdir()
    worker._write_once(claim / 'ready.json', {'id': t.id, 'token': token})
    worker.authorise_shutdown(t, token)
    return root, binary, t, recording, token


def data_snapshot(root):
    return {p.relative_to(root): p.read_bytes() for p in (root / 'Data').rglob('*') if p.is_file()}


def assert_recovered(staged):
    root, binary, t, recording, token = staged
    before = data_snapshot(root)
    previous = t.read()
    lock = t.lock_dir
    evidence = {p.relative_to(lock): p.read_bytes() for p in lock.rglob('*')
                if p.is_file() and p.name != tx.JOURNAL_NAME}
    assert 'abandon-merge' in recovery.recovery_report(root).action
    with pytest.raises(instance.InstanceError):
        instance.acquire_gui(root)
    result = recovery.recovery_command(root, ['abandon-merge', t.id])
    history = root / tx.WORKSPACE / f'transaction-{t.id}'
    assert str(history) in result
    archived = tx._read_journal(history)
    assert archived['state'] == 'MERGE_ABANDONED'
    assert archived['merge_abandoned_from'] == previous.get('merge_abandoned_from', previous['state'])
    assert not lock.exists()
    assert {p.relative_to(history): p.read_bytes() for p in history.rglob('*')
            if p.is_file() and p.name != tx.JOURNAL_NAME} == evidence
    assert data_snapshot(root) == before
    assert recording.read_bytes() == b'user recording'
    assert binary.read_bytes() == b'old executable'
    with instance.acquire_gui(root):
        pass
    with pytest.raises(tx.TransactionError):
        worker.run_worker(t, token)
    return history


def test_completed_merge_abandoned(staged):
    root, _, t, _, _ = staged
    data_merge.merge_verified_data(t)
    assert t.read()['state'] == 'DATA_MERGED'
    assert_recovered(staged)
    assert (root / 'Data/Neurons/new.csv').read_bytes() == b'new model'


def test_interruption_after_publication_before_event(staged, monkeypatch):
    root, _, t, _, _ = staged
    original = data_merge._event
    def interrupted(log, entry, event):
        if event == 'added' and entry['path'] == 'Data/Neurons/new.csv':
            raise KeyboardInterrupt('simulated abrupt interruption')
        original(log, entry, event)
    monkeypatch.setattr(data_merge, '_event', interrupted)
    with pytest.raises(KeyboardInterrupt):
        data_merge.merge_verified_data(t)
    assert t.read()['state'] == 'MERGING'
    assert (root / 'Data/Neurons/new.csv').read_bytes() == b'new model'
    assert not (root / 'Data/Stimuli/new.csv').exists()
    # A torn final event must not cause deletion or replay.
    with (t.lock_dir / data_merge.MERGE_LOG).open('ab') as log:
        log.write(b'{"event":')
    assert_recovered(staged)


def test_merge_failure_retains_added_files(staged, monkeypatch):
    root, _, t, _, _ = staged
    original = os.link
    def fail(source, target):
        if Path(target).parent.name == 'Stimuli' and Path(target).name == 'new.csv':
            raise OSError('simulated failure')
        return original(source, target)
    monkeypatch.setattr(os, 'link', fail)
    with pytest.raises(OSError):
        data_merge.merge_verified_data(t)
    assert t.read()['state'] == 'MERGE_FAILED'
    assert (root / 'Data/Neurons/new.csv').is_file()
    assert_recovered(staged)


def test_interrupted_before_merging_transition(staged):
    _, _, t, _, _ = staged
    (t.lock_dir / data_merge.MERGE_LOG).touch()
    assert_recovered(staged)


def test_legacy_request_recovery(staged):
    _, _, t, _, _ = staged
    data_merge.merge_verified_data(t)
    (t.lock_dir / worker.ORIGINAL_EVIDENCE).unlink()
    assert_recovered(staged)


@pytest.mark.parametrize('lease', [instance.acquire_instance, instance.acquire_worker])
def test_busy_veto(staged, lease):
    root, _, t, _, _ = staged
    data_merge.merge_verified_data(t)
    with lease(root), pytest.raises(instance.InstanceError):
        recovery.abandon_merge(root, t.id)
    assert t.read()['state'] == 'DATA_MERGED'


@pytest.mark.parametrize('fault', ['target', 'missing-target', 'copy', 'request', 'evidence',
                                    'ready', 'authorised', 'running', 'log', 'log-directory',
                                    'activation-claim', 'activation-log', 'backup', 'activation-meta',
                                    'history', 'id', 'no-claim', 'staged-nonempty-log'])
def test_refuses_untrusted_state(staged, fault):
    root, binary, t, _, _ = staged
    if fault != 'staged-nonempty-log':
        data_merge.merge_verified_data(t)
    lock = t.lock_dir
    claim = lock / worker.WORKER_DIR
    identifier = t.id
    if fault == 'target': binary.write_bytes(b'unknown')
    elif fault == 'missing-target': binary.unlink()
    elif fault == 'copy': (claim / binary.name).write_bytes(b'unknown')
    elif fault == 'request': (claim / 'request.json').write_text('{}')
    elif fault == 'evidence': (lock / worker.ORIGINAL_EVIDENCE).write_text('{}')
    elif fault == 'ready': (claim / 'ready.json').write_text('{}')
    elif fault == 'authorised': (claim / 'authorised.json').unlink()
    elif fault == 'running': (claim / 'running').rmdir()
    elif fault == 'log': (lock / data_merge.MERGE_LOG).unlink()
    elif fault == 'log-directory':
        (lock / data_merge.MERGE_LOG).unlink()
        (lock / data_merge.MERGE_LOG).mkdir()
    elif fault == 'activation-claim': (lock / activation.CLAIM).mkdir()
    elif fault == 'activation-log': (lock / activation.LOG).touch()
    elif fault == 'backup': (lock / activation.BACKUP).touch()
    elif fault == 'activation-meta':
        record = t.read()
        record['activation'] = {}
        tx._write_journal(lock, record)
    elif fault == 'history': (lock.parent / f'transaction-{t.id}').mkdir()
    elif fault == 'id': identifier = '0' * 32
    elif fault == 'no-claim': claim.rename(lock / 'other')
    elif fault == 'staged-nonempty-log': (lock / data_merge.MERGE_LOG).write_text('unexpected')
    before = data_snapshot(root)
    journal = t.read()
    with pytest.raises(tx.TransactionError):
        recovery.abandon_merge(root, identifier)
    assert t.read() == journal
    assert data_snapshot(root) == before


def test_rename_failure_retry_stays_blocked(staged, monkeypatch):
    root, _, t, _, token = staged
    data_merge.merge_verified_data(t)
    with monkeypatch.context() as m:
        m.setattr(Path, 'rename', Mock(side_effect=PermissionError('locked')))
        with pytest.raises(PermissionError):
            recovery.abandon_merge(root, t.id)
    assert t.read()['state'] == 'MERGE_ABANDONED'
    with pytest.raises(instance.InstanceError):
        instance.acquire_gui(root)
    with pytest.raises(tx.TransactionError):
        worker.run_worker(t, token)
    with pytest.raises(tx.TransactionError):
        recovery.archive_terminal(root, t.id)
    assert_recovered(staged)


def test_transition_failure_retains_original_state(staged, monkeypatch):
    root, _, t, _, _ = staged
    data_merge.merge_verified_data(t)
    with monkeypatch.context() as m:
        m.setattr(tx, '_write_journal', Mock(side_effect=OSError('journal write failed')))
        with pytest.raises(OSError):
            recovery.abandon_merge(root, t.id)
    assert t.read()['state'] == 'DATA_MERGED'
    assert_recovered(staged)


def test_missing_staged_payload_not_needed_for_abandonment(staged):
    import shutil
    _, _, t, _, _ = staged
    data_merge.merge_verified_data(t)
    shutil.rmtree(t.lock_dir.parent / 'stage-test')
    assert_recovered(staged)


def test_new_transaction_can_begin_after_recovery(staged):
    root, _, t, _, _ = staged
    data_merge.merge_verified_data(t)
    record = t.read()
    assert_recovered(staged)
    another = tx.PreparationTransaction.begin(root, tx.VerifiedArchive(**record['archive']), 'v1')
    assert another.id != t.id
    assert another.read()['state'] == 'PREPARING'
