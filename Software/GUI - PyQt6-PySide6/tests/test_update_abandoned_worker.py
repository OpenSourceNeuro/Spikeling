"""Offline abandonment with real OS leases and synthetic executables."""
import hashlib
import os
import sys
from pathlib import Path
from unittest.mock import Mock

import pytest
from spikeling_gui.updates import activation, data_merge, instance, recovery, transaction as tx, worker


@pytest.fixture
def staged(tmp_path, monkeypatch):
    binary = tmp_path / 'Spikeling.exe'
    binary.write_bytes(b'old executable')
    archive = tmp_path / 'release.zip'
    archive.write_bytes(b'a')
    t = tx.PreparationTransaction.begin(tmp_path, tx.VerifiedArchive(
        archive, hashlib.sha256(b'a').hexdigest(), 1, 'v2'), 'v1')
    payload = t.lock_dir.parent / 'stage-test' / 'payload'
    payload.mkdir(parents=True)
    replacement = b'new executable'
    (payload / binary.name).write_bytes(replacement)
    digest = data_merge.record_inventory(t, payload, binary.name)
    t.transition('STAGED', plan={'executable_name': binary.name,
                                 'payload_dir': str(payload.relative_to(tmp_path)),
                                 'data_inventory_sha256': digest,
                                 'binary_sha256': hashlib.sha256(replacement).hexdigest()})
    recording = tmp_path / 'Data' / 'Recordings' / 'session.csv'
    recording.parent.mkdir(parents=True)
    recording.write_bytes(b'experiment')
    monkeypatch.setattr(sys, 'frozen', True, raising=False)
    monkeypatch.setattr(sys, 'executable', str(binary))
    monkeypatch.setattr(worker.subprocess, 'Popen', Mock(return_value=Mock()))
    return tmp_path, binary, t, recording


def launch(staged):
    root, binary, t, recording = staged
    _, token = worker.launch_worker(t)
    return root, binary, t, recording, token


def test_abandon_claimed_worker_and_preserve_evidence(staged):
    root, binary, t, recording, token = launch(staged)
    with pytest.raises(instance.InstanceError):
        instance.acquire_gui(root)
    with pytest.raises(tx.TransactionError):
        recovery.abandon_preparation(root, t.id)
    assert 'abandon-worker' in recovery.recovery_report(root).action
    claim = t.lock_dir / worker.WORKER_DIR
    worker._write_once(claim / 'ready.json', {'id': t.id, 'token': token})
    evidence = {p.name: p.read_bytes() for p in claim.iterdir()}
    result = recovery.recovery_command(root, ['abandon-worker', t.id])
    history = root / tx.WORKSPACE / f'transaction-{t.id}'
    assert str(history) in result
    assert tx._read_journal(history)['state'] == 'ABORTED'
    assert {p.name: p.read_bytes() for p in (history / worker.WORKER_DIR).iterdir()} == evidence
    assert binary.read_bytes() == b'old executable'
    assert recording.read_bytes() == b'experiment'
    with instance.acquire_gui(root):
        pass
    with pytest.raises(tx.TransactionError):
        worker.run_worker(t, token)


@pytest.mark.parametrize('lease', [instance.acquire_instance, instance.acquire_worker])
def test_busy_veto(staged, lease):
    root, _, t, _, _ = launch(staged)
    with lease(root), pytest.raises(instance.InstanceError):
        recovery.abandon_worker(root, t.id)
    assert t.read()['state'] == 'STAGED'


def test_copy_failure_recoverable(staged, monkeypatch):
    root, binary, t, _ = staged
    monkeypatch.setattr(activation, '_copy_verified', Mock(side_effect=OSError('copy failed')))
    with pytest.raises(OSError):
        worker.launch_worker(t)
    assert not (t.lock_dir / worker.WORKER_DIR / 'request.json').exists()
    assert recovery.abandon_worker(root, t.id).is_dir()
    assert binary.read_bytes() == b'old executable'


def test_launch_failure_recoverable(staged, monkeypatch):
    root, _, t, _ = staged
    monkeypatch.setattr(worker.subprocess, 'Popen', Mock(side_effect=OSError('launch failed')))
    with pytest.raises(OSError):
        worker.launch_worker(t)
    assert recovery.abandon_worker(root, t.id).is_dir()


def test_legacy_request_recoverable(staged):
    root, _, t, _, _ = launch(staged)
    (t.lock_dir / worker.ORIGINAL_EVIDENCE).unlink()
    assert recovery.abandon_worker(root, t.id).is_dir()


@pytest.mark.parametrize('fault', ['target', 'missing-evidence', 'bad-request', 'bad-evidence',
                                   'merge-log', 'activation-claim', 'backup', 'history', 'id', 'legacy-copy'])
def test_refuses_untrusted_state(staged, fault):
    root, binary, t, _, _ = launch(staged)
    claim = t.lock_dir / worker.WORKER_DIR
    evidence = t.lock_dir / worker.ORIGINAL_EVIDENCE
    identifier = t.id
    if fault == 'target':
        binary.write_bytes(b'unknown')
    elif fault == 'missing-evidence':
        evidence.unlink()
        (claim / 'request.json').unlink()
    elif fault == 'bad-request':
        (claim / 'request.json').write_text('{}')
    elif fault == 'bad-evidence':
        evidence.write_text('{}')
    elif fault == 'merge-log':
        (t.lock_dir / 'data-merge.jsonl').touch()
    elif fault == 'activation-claim':
        (t.lock_dir / activation.CLAIM).mkdir()
    elif fault == 'backup':
        (t.lock_dir / activation.BACKUP).touch()
    elif fault == 'history':
        (t.lock_dir.parent / f'transaction-{t.id}').mkdir()
    elif fault == 'id':
        identifier = '0' * 32
    elif fault == 'legacy-copy':
        evidence.unlink()
        (claim / binary.name).write_bytes(b'corrupt')
    with pytest.raises(tx.TransactionError):
        recovery.abandon_worker(root, identifier)
    assert t.read()['state'] == 'STAGED'
    assert claim.is_dir()


def test_refuses_interrupted_merge(staged):
    root, _, t, _, _ = launch(staged)
    t.transition('MERGING')
    with pytest.raises(tx.TransactionError):
        recovery.abandon_worker(root, t.id)
    assert t.read()['state'] == 'MERGING'


def test_retry_after_archive_failure(staged, monkeypatch):
    root, _, t, _, token = launch(staged)
    with monkeypatch.context() as m:
        m.setattr(Path, 'rename', Mock(side_effect=PermissionError('locked')))
        with pytest.raises(PermissionError):
            recovery.abandon_worker(root, t.id)
    assert t.read()['state'] == 'ABORTED'
    with pytest.raises(tx.TransactionError):
        worker.run_worker(t, token)
    assert recovery.abandon_worker(root, t.id).is_dir()


@pytest.mark.parametrize('authorised', [False, True])
def test_failed_handoff_recovery(staged, monkeypatch, authorised):
    from contextlib import contextmanager
    root, binary, t, recording, token = launch(staged)
    @contextmanager
    def waiter(pid):
        def wait(timeout):
            if authorised:
                worker.authorise_shutdown(t, token)
            # Authorised but owner timeout, or owner exit without authorisation.
            return not authorised
        yield wait
    monkeypatch.setattr(worker, '_owner_waiter', waiter)
    assert worker.run_worker(t, token) == 1
    assert t.read()['state'] == 'STAGED'
    history = recovery.abandon_worker(root, t.id)
    assert 'worker_failed' in (history / worker.WORKER_DIR / 'worker.jsonl').read_text()
    assert binary.read_bytes() == b'old executable'
    assert recording.read_bytes() == b'experiment'
    with instance.acquire_gui(root):
        pass


def test_legacy_claim_cannot_gain_new_identity(staged):
    root, _, t, _ = staged
    (t.lock_dir / worker.WORKER_DIR).mkdir()
    with pytest.raises(FileExistsError):
        worker.launch_worker(t)
    assert not (t.lock_dir / worker.ORIGINAL_EVIDENCE).exists()
    with pytest.raises(tx.TransactionError):
        recovery.abandon_worker(root, t.id)
