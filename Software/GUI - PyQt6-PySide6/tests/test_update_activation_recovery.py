"""Offline activation recovery with verified synthetic executable bytes."""
import sys
from pathlib import Path

import pytest
from spikeling_gui.updates import activation, data_merge, instance, recovery, transaction as tx, worker
from test_update_merge_recovery import staged, data_snapshot


@pytest.fixture
def merged(staged, monkeypatch):
    root, binary, t, recording, token = staged
    data_merge.merge_verified_data(t)
    monkeypatch.setattr(sys, 'executable', str(root.parent / 'independent-recovery.exe'))
    return staged


def activated(merged, state='ACTIVATED', stale=True):
    root, binary, t, _, _ = merged
    activation.activate_executable(t)
    if state == 'ROLLING_BACK':
        t.transition('ROLLING_BACK')
    elif state == 'RECOVERY_REQUIRED':
        t.transition('RECOVERY_REQUIRED')
    elif state == 'ROLLED_BACK':
        activation.rollback_executable(t)
    elif state == 'COMMITTED':
        t.transition('COMMITTED')
    if stale:
        (t.lock_dir / activation.CLAIM).mkdir()
    return merged


def recover(merged, state='ROLLED_BACK', expected=b'old executable'):
    root, binary, t, recording, token = merged
    data = data_snapshot(root)
    lock = t.lock_dir
    stale = (lock / activation.CLAIM).exists()
    history = recovery.recover_activation(root, t.id)
    assert tx._read_journal(history)['state'] == state
    assert binary.read_bytes() == expected
    assert data_snapshot(root) == data
    assert recording.read_bytes() == b'user recording'
    assert (history / worker.WORKER_DIR / binary.name).read_bytes() == b'old executable'
    assert (history / activation.CLAIM).is_dir() == stale
    assert not lock.exists()
    with instance.acquire_gui(root):
        pass
    return history


@pytest.mark.parametrize('state', ['ACTIVATED', 'ROLLING_BACK', 'RECOVERY_REQUIRED', 'ROLLED_BACK'])
@pytest.mark.parametrize('stale', [True, False])
def test_known_interrupted_state(merged, state, stale):
    activated(merged, state, stale)
    recover(merged)


@pytest.mark.parametrize('current', ['old', 'new', 'missing'])
def test_interruption_during_swap(merged, monkeypatch, current):
    root, binary, t, _, _ = merged
    original = activation.os.replace
    def interrupt(source, target):
        if Path(target) == binary:
            if current == 'new':
                original(source, target)
            elif current == 'missing':
                binary.unlink()
            raise KeyboardInterrupt('simulated termination at replacement')
        return original(source, target)
    with monkeypatch.context() as m:
        m.setattr(activation.os, 'replace', interrupt)
        with pytest.raises(KeyboardInterrupt):
            activation.activate_executable(t)
    assert t.read()['state'] == 'ACTIVATING'
    (t.lock_dir / activation.CLAIM).mkdir()  # abrupt death leaves finally unexecuted
    recover(merged)


@pytest.mark.parametrize('evidence', ['claim', 'partial-backup', 'prepared-log'])
def test_prejournal_activation_interruption(merged, evidence):
    root, binary, t, _, _ = merged
    if evidence == 'claim':
        (t.lock_dir / activation.CLAIM).mkdir()
    elif evidence == 'partial-backup':
        (t.lock_dir / activation.BACKUP).write_bytes(b'partial')
    else:
        (t.lock_dir / activation.LOG).write_bytes(b'{"event":')
    assert 'recover-activation' in recovery.recovery_report(root).action
    history = recover(merged, 'ACTIVATION_ABANDONED')
    if evidence == 'partial-backup':
        assert (history / activation.BACKUP).read_bytes() == b'partial'


def test_committed_release_not_rolled_back(merged):
    activated(merged, 'COMMITTED')
    recover(merged, 'COMMITTED', b'new executable')


@pytest.mark.parametrize('fault', ['unknown-target', 'backup', 'worker-copy', 'authorisation',
                                   'claim-file', 'nonempty-claim', 'history', 'id', 'merge-log'])
def test_reject_inconsistent_evidence(merged, fault):
    root, binary, t, _, _ = activated(merged)
    lock = t.lock_dir
    identifier = t.id
    if fault == 'unknown-target': binary.write_bytes(b'unknown')
    elif fault == 'backup': (lock / activation.BACKUP).write_bytes(b'corrupt')
    elif fault == 'worker-copy': (lock / worker.WORKER_DIR / binary.name).write_bytes(b'corrupt')
    elif fault == 'authorisation': (lock / worker.WORKER_DIR / 'authorised.json').unlink()
    elif fault == 'claim-file':
        (lock / activation.CLAIM).rmdir()
        (lock / activation.CLAIM).write_bytes(b'not a directory')
    elif fault == 'nonempty-claim': (lock / activation.CLAIM / 'unexpected').touch()
    elif fault == 'history': (lock.parent / f'transaction-{t.id}').mkdir()
    elif fault == 'id': identifier = '0' * 32
    elif fault == 'merge-log': (lock / data_merge.MERGE_LOG).unlink()
    before = binary.read_bytes(), data_snapshot(root), t.read()
    with pytest.raises(tx.TransactionError):
        recovery.recover_activation(root, identifier)
    assert before == (binary.read_bytes(), data_snapshot(root), t.read())
    assert lock.is_dir()


@pytest.mark.parametrize('lease', [instance.acquire_instance, instance.acquire_worker])
def test_live_lease_vetoes_recovery(merged, lease):
    root, binary, t, _, _ = activated(merged)
    with lease(root), pytest.raises(instance.InstanceError):
        recovery.recover_activation(root, t.id)
    assert binary.read_bytes() == b'new executable'


@pytest.mark.parametrize('pre_swap', [True, False])
def test_archive_failure_retry(merged, monkeypatch, pre_swap):
    root, binary, t, _, _ = merged
    if pre_swap:
        (t.lock_dir / activation.CLAIM).mkdir()
    else:
        activated(merged)
    expected = 'ACTIVATION_ABANDONED' if pre_swap else 'ROLLED_BACK'
    original = Path.rename
    def fail(source, destination):
        if source == t.lock_dir:
            raise PermissionError('simulated archival failure')
        return original(source, destination)
    with monkeypatch.context() as m:
        m.setattr(Path, 'rename', fail)
        with pytest.raises(PermissionError):
            recovery.recover_activation(root, t.id)
    assert t.read()['state'] == expected
    assert binary.read_bytes() == b'old executable'
    recover(merged, expected)


def test_rollback_replace_failure_retry(merged, monkeypatch):
    root, binary, t, _, _ = activated(merged)
    original = activation.os.replace
    def fail(source, target):
        if Path(target) == binary:
            raise PermissionError('simulated locked executable')
        return original(source, target)
    with monkeypatch.context() as m:
        m.setattr(activation.os, 'replace', fail)
        with pytest.raises(PermissionError):
            recovery.recover_activation(root, t.id)
    assert t.read()['state'] == 'RECOVERY_REQUIRED'
    assert (t.lock_dir / activation.CLAIM).is_dir()
    recover(merged)


@pytest.mark.parametrize('which', ['installed', 'worker'])
def test_independent_process_required(merged, monkeypatch, which):
    root, binary, t, _, _ = activated(merged)
    path = binary if which == 'installed' else t.lock_dir / worker.WORKER_DIR / binary.name
    monkeypatch.setattr(sys, 'executable', str(path))
    with pytest.raises(tx.TransactionError, match='independent executable'):
        recovery.recover_activation(root, t.id)
    assert binary.read_bytes() == b'new executable'


def test_installed_recovery_command_refuses_activation(merged):
    root, binary, t, _, _ = activated(merged)
    with pytest.raises(tx.TransactionError, match='independent offline'):
        recovery.recovery_command(root, ['recover-activation', t.id])
    assert binary.read_bytes() == b'new executable'


def test_prejournal_unknown_target_refused(merged):
    root, binary, t, _, _ = merged
    (t.lock_dir / activation.CLAIM).mkdir()
    binary.write_bytes(b'unknown')
    with pytest.raises(tx.TransactionError):
        recovery.recover_activation(root, t.id)
    assert t.read()['state'] == 'DATA_MERGED'


def test_committed_digest_mismatch_refused(merged):
    root, binary, t, _, _ = activated(merged, 'COMMITTED')
    binary.write_bytes(b'old executable')
    with pytest.raises(tx.TransactionError):
        recovery.recover_activation(root, t.id)
    assert t.read()['state'] == 'COMMITTED'
    assert binary.read_bytes() == b'old executable'


def test_no_activation_evidence_requires_merge_recovery(merged):
    root, binary, t, _, _ = merged
    assert 'abandon-merge' in recovery.recovery_report(root).action
    with pytest.raises(tx.TransactionError):
        recovery.recover_activation(root, t.id)
    assert t.read()['state'] == 'DATA_MERGED'


def test_activation_metadata_must_match_worker(merged):
    root, binary, t, _, _ = activated(merged)
    record = t.read()
    backup = t.lock_dir / activation.BACKUP
    backup.write_bytes(b'unrelated backup')
    record['activation']['old'] = activation._regular_digest(backup)
    tx._write_journal(t.lock_dir, record)
    with pytest.raises(tx.TransactionError, match='disagrees with original'):
        recovery.recover_activation(root, t.id)
    assert binary.read_bytes() == b'new executable'
