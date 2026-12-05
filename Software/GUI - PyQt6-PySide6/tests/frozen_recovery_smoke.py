"""Opt-in Windows companion executable qualification on disposable installations.

Run explicitly after building Spikeling-Recovery.exe. Not collected by the
ordinary test_*.py suite. Never points the helper at a real installation.
"""
import os
from pathlib import Path
import subprocess

import pytest

from spikeling_gui.updates import activation, instance, transaction as tx
from test_update_activation_recovery import merged, activated
from test_update_merge_recovery import staged, data_snapshot

REAL_POPEN = subprocess.Popen


@pytest.fixture
def helper():
    value = os.environ.get('SPIKELING_RECOVERY_EXE')
    if not value:
        pytest.fail('Set SPIKELING_RECOVERY_EXE to the freshly built companion executable')
    path = Path(value)
    if os.name != 'nt' or not path.is_absolute() or not path.is_file() or path.name != 'Spikeling-Recovery.exe':
        pytest.fail('A Windows Spikeling-Recovery.exe build is required')
    return path


def run(helper, root, *args):
    return subprocess.run([str(helper), '--install-dir', str(root), *args],
                          cwd=root.parent, capture_output=True, text=True,
                          errors='replace', timeout=120)


def test_frozen_status(helper, tmp_path):
    root = tmp_path / 'empty installation with spaces'
    root.mkdir()
    result = run(helper, root, 'status')
    assert result.returncode == 0, (result.stdout, result.stderr)
    assert 'State: NONE' in result.stdout
    assert not list(root.iterdir())


@pytest.mark.parametrize('state,missing,expected', [
    ('ACTIVATED', False, b'old executable'),
    ('ACTIVATED', True, b'old executable'),
    ('COMMITTED', False, b'new executable'),
])
def test_frozen_activation_recovery(helper, merged, state, missing, expected, monkeypatch):
    root, binary, t, _, _ = activated(merged, state)
    # The fixture mocks the detached worker launch; restore real Popen for
    # this independent frozen subprocess.
    monkeypatch.setattr(subprocess, "Popen", REAL_POPEN)
    if missing:
        binary.unlink()
    before = data_snapshot(root)
    result = run(helper, root, 'status')
    assert result.returncode == 0, (result.stdout, result.stderr)
    assert f'Transaction: {t.id}' in result.stdout
    result = run(helper, root, 'recover-activation', t.id, '--confirm')
    assert result.returncode == 0, (result.stdout, result.stderr)
    assert binary.read_bytes() == expected
    assert data_snapshot(root) == before
    history = root / tx.WORKSPACE / f'transaction-{t.id}'
    assert (history / activation.CLAIM).is_dir()
    assert not t.lock_dir.exists()
    with instance.acquire_gui(root):
        pass


def test_frozen_busy_installation(helper, merged, monkeypatch):
    root, binary, t, _, _ = activated(merged)
    monkeypatch.setattr(subprocess, "Popen", REAL_POPEN)
    before = t.read(), binary.read_bytes(), data_snapshot(root)
    with instance.acquire_instance(root):
        result = run(helper, root, 'recover-activation', t.id, '--confirm')
    assert result.returncode == 1, (result.stdout, result.stderr)
    assert before == (t.read(), binary.read_bytes(), data_snapshot(root))
