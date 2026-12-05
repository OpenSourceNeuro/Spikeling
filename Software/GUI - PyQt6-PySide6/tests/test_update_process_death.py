"""Kill an independent process at real updater mutation boundaries.

Only synthetic pytest installations are used. The child pauses at a test-only
hook while holding real leases; the parent kills and reaps it. No production
fault-injection switches are introduced. Set SPIKELING_RECOVERY_EXE to repeat
these tests with the Windows frozen companion instead of the source CLI.
"""
import os
from pathlib import Path
import subprocess
import sys
import time

import pytest
from spikeling_gui.updates import activation, instance, transaction as tx, worker
from test_update_merge_recovery import staged, data_snapshot

PYTHON = sys.executable
REAL_POPEN = subprocess.Popen
GUI = Path(__file__).resolve().parents[1]
CHILD = r'''
import os, sys, time
from pathlib import Path
from spikeling_gui.updates import activation as a, data_merge as d, instance as i, recovery as r, transaction as tx
root, marker = map(Path, sys.argv[1:3])
t = tx.PreparationTransaction(root, sys.argv[3])
point = sys.argv[4]
binary = root / 'Spikeling.exe'

def pause():
    marker.write_text(point, encoding='ascii')
    while True:
        time.sleep(1)

transition = tx.PreparationTransaction.transition

def boundary(self, state, **fields):
    if point == 'merge-log' and state == 'MERGING':
        pause()
    transition(self, state, **fields)
    if (point, state) in {('merged', 'DATA_MERGED'), ('activated', 'ACTIVATED'),
                           ('committed', 'COMMITTED')}:
        pause()

tx.PreparationTransaction.transition = boundary
event = d._event

def merge_event(log, entry, name):
    if point == 'merge-publication' and name == 'added' and entry['path'] == 'Data/Neurons/new.csv':
        pause()
    return event(log, entry, name)

d._event = merge_event
copy = a._copy_verified

def copy_boundary(source, destination, expected):
    copy(source, destination, expected)
    if point == 'backup' and destination == t.lock_dir / a.BACKUP:
        pause()

a._copy_verified = copy_boundary
replace = os.replace

def replace_boundary(source, target):
    is_binary = Path(target) == binary
    if is_binary and point == 'before-swap':
        pause()
    result = replace(source, target)
    if is_binary and (point == 'after-swap' or
                      (point == 'rollback-swap' and t.read()['state'] == 'ROLLING_BACK')):
        pause()
    return result

os.replace = replace_boundary
rename = Path.rename

def rename_boundary(self, target):
    if point == 'archive' and self == t.lock_dir:
        pause()
    return rename(self, target)

Path.rename = rename_boundary
with i.acquire_worker(root), i.acquire_instance(root):
    if point == 'worker':
        pause()
    d.merge_verified_data(t)
    a.activate_executable(t)
    if point == 'committed':
        t.transition('COMMITTED')
# Independent recovery acquires both leases itself.
if point in {'rollback-swap', 'archive'}:
    r.recover_activation(root, t.id)
raise RuntimeError('Fault boundary not reached: ' + point)
'''


def recovery_cli():
    value = os.environ.get('SPIKELING_RECOVERY_EXE')
    if not value:
        return [PYTHON, str(GUI / 'Recovery.py')]
    path = Path(value)
    assert os.name == 'nt' and path.is_absolute() and path.is_file()
    assert path.name == 'Spikeling-Recovery.exe'
    return [str(path)]


@pytest.mark.parametrize('point,state,action,terminal,active', [
    ('worker', 'STAGED', 'abandon-worker', 'ABORTED', b'old executable'),
    ('merge-log', 'STAGED', 'abandon-merge', 'MERGE_ABANDONED', b'old executable'),
    ('merge-publication', 'MERGING', 'abandon-merge', 'MERGE_ABANDONED', b'old executable'),
    ('merged', 'DATA_MERGED', 'abandon-merge', 'MERGE_ABANDONED', b'old executable'),
    ('backup', 'DATA_MERGED', 'recover-activation', 'ACTIVATION_ABANDONED', b'old executable'),
    ('before-swap', 'ACTIVATING', 'recover-activation', 'ROLLED_BACK', b'old executable'),
    ('after-swap', 'ACTIVATING', 'recover-activation', 'ROLLED_BACK', b'new executable'),
    ('activated', 'ACTIVATED', 'recover-activation', 'ROLLED_BACK', b'new executable'),
    ('rollback-swap', 'ROLLING_BACK', 'recover-activation', 'ROLLED_BACK', b'old executable'),
    ('archive', 'ROLLED_BACK', 'recover-activation', 'ROLLED_BACK', b'old executable'),
    ('committed', 'COMMITTED', 'recover-activation', 'COMMITTED', b'new executable'),
])
def test_process_death(staged, monkeypatch, point, state, action, terminal, active):
    root, binary, t, recording, _ = staged
    # The fixture simulates a frozen launch while creating the journal. Undo
    # its process mocks before actually launching independent interpreters.
    monkeypatch.setattr(subprocess, 'Popen', REAL_POPEN)
    monkeypatch.setattr(sys, 'executable', PYTHON)
    monkeypatch.delattr(sys, 'frozen', raising=False)
    marker = root.parent / 'fault-boundary.txt'
    log = root.parent / 'child.log'
    with log.open('wb') as output:
        child = subprocess.Popen([PYTHON, '-c', CHILD, str(root), str(marker), t.id, point],
                                 cwd=GUI, stdout=output, stderr=subprocess.STDOUT)
        try:
            deadline = time.monotonic() + 30
            while not marker.exists() and child.poll() is None and time.monotonic() < deadline:
                time.sleep(0.02)
            assert marker.exists() and child.poll() is None, log.read_text(errors='replace')
            assert t.read()['state'] == state
            assert binary.read_bytes() == active
            # Both leases must remain unavailable while the process is paused.
            for lease in (instance.acquire_instance, instance.acquire_worker):
                with pytest.raises(instance.InstanceError):
                    with lease(root):
                        pass
            before = data_snapshot(root)
            assert recording.read_bytes() == b'user recording'
            if point == 'merge-publication':
                assert (root / 'Data/Neurons/new.csv').read_bytes() == b'new model'
                assert not (root / 'Data/Stimuli/new.csv').exists()
            if point in {'worker', 'merge-log'}:
                assert len(before) == 1
            if point not in {'worker', 'merge-log', 'merge-publication'}:
                assert (root / 'Data/Stimuli/new.csv').read_bytes() == b'new stimulus'
        finally:
            if child.poll() is None:
                child.kill()  # TerminateProcess on Windows, SIGKILL on POSIX.
            child.wait(timeout=15)
    assert child.returncode != 0
    assert marker.read_text(encoding='ascii') == point
    assert t.read()['state'] == state
    assert data_snapshot(root) == before
    if point in {'backup', 'before-swap', 'after-swap', 'activated'}:
        assert (t.lock_dir / activation.CLAIM).is_dir()
    with instance.acquire_instance(root), instance.acquire_worker(root):
        pass  # Kernel must release both locks after abrupt process death.
    if state not in {'COMMITTED', 'ROLLED_BACK'}:
        with pytest.raises(instance.InstanceError):
            with instance.acquire_gui(root):
                pass
    command = [*recovery_cli(), '--install-dir', str(root)]
    result = subprocess.run([*command, action, t.id, '--confirm'], cwd=root.parent,
                            capture_output=True, text=True, errors='replace', timeout=120)
    assert result.returncode == 0, (result.stdout, result.stderr)
    history = root / tx.WORKSPACE / f'transaction-{t.id}'
    assert tx._read_journal(history)['state'] == terminal
    assert (history / worker.WORKER_DIR).is_dir()
    if point in {'backup', 'before-swap', 'after-swap', 'activated'}:
        assert (history / activation.CLAIM).is_dir()
    assert not t.lock_dir.exists()
    assert binary.read_bytes() == (b'new executable' if terminal == 'COMMITTED' else b'old executable')
    assert data_snapshot(root) == before
    with instance.acquire_gui(root):
        pass
