"""Independent recovery console: explicit selection and real filesystem recovery."""
import hashlib
from pathlib import Path
import subprocess
import sys

import pytest

from Recovery import main
from spikeling_gui.updates import activation, instance, transaction as tx, worker
from test_update_activation_recovery import merged, activated
from test_update_merge_recovery import staged, data_snapshot


def invoke(root, *args):
    return main(['--install-dir', str(root), *args])


def test_status_no_transaction_is_read_only(tmp_path, capsys):
    assert invoke(tmp_path, 'status') == 0
    assert 'State: NONE' in capsys.readouterr().out
    assert list(tmp_path.iterdir()) == []


def test_invalid_directory(tmp_path):
    missing = tmp_path / 'missing'
    assert invoke(missing, 'status') == 1
    assert not missing.exists()
    assert invoke(Path('relative'), 'status') == 1


def test_corrupt_status_retains_evidence(tmp_path, capsys):
    lock = tmp_path / tx.WORKSPACE / tx.LOCK_NAME
    lock.mkdir(parents=True)
    journal = lock / tx.JOURNAL_NAME
    journal.write_bytes(b'broken')
    assert invoke(tmp_path, 'status') == 1
    assert journal.read_bytes() == b'broken'
    assert 'UNRECOGNISED' in capsys.readouterr().out


def test_status_rejects_wrong_installation(tmp_path):
    asset = tmp_path / 'asset.zip'
    asset.write_bytes(b'a')
    t = tx.PreparationTransaction.begin(tmp_path, tx.VerifiedArchive(
        asset, hashlib.sha256(b'a').hexdigest(), 1, 'v2'), 'v1')
    record = t.read()
    record['install_dir'] = str(tmp_path / 'elsewhere')
    tx._write_journal(t.lock_dir, record)
    assert invoke(tmp_path, 'status') == 1
    assert tx._read_journal(t.lock_dir) == record


@pytest.mark.parametrize('bad_args', [[], ['recover-activation'],
    ['recover-activation', '0'*32], ['force', '0'*32, '--confirm']])
def test_missing_confirmation_or_invalid_action(tmp_path, bad_args):
    with pytest.raises(SystemExit) as error:
        invoke(tmp_path, *bad_args)
    assert error.value.code == 2
    assert not list(tmp_path.iterdir())


def test_unknown_id_no_mutation(merged):
    root, binary, t, _, _ = activated(merged)
    before = t.read(), binary.read_bytes(), data_snapshot(root)
    assert invoke(root, 'recover-activation', '0'*32, '--confirm') == 1
    assert before == (t.read(), binary.read_bytes(), data_snapshot(root))


@pytest.mark.parametrize('state,expected', [('ACTIVATED', b'old executable'),
                                          ('COMMITTED', b'new executable')])
def test_real_activation_recovery(merged, state, expected, capsys):
    root, binary, t, _, _ = activated(merged, state)
    before = data_snapshot(root)
    assert invoke(root, 'status') == 0
    assert 'recover-activation' in capsys.readouterr().out
    assert invoke(root, 'recover-activation', t.id, '--confirm') == 0
    assert binary.read_bytes() == expected
    assert data_snapshot(root) == before
    history = root / tx.WORKSPACE / f'transaction-{t.id}'
    assert (history / activation.CLAIM).is_dir()
    assert not t.lock_dir.exists()
    assert invoke(root, 'status') == 0
    with instance.acquire_gui(root):
        pass


def test_missing_main_executable(merged):
    root, binary, t, _, _ = activated(merged)
    binary.unlink()
    assert invoke(root, 'recover-activation', t.id, '--confirm') == 0
    assert binary.read_bytes() == b'old executable'


@pytest.mark.parametrize('lease', [instance.acquire_instance, instance.acquire_worker])
def test_live_lease_refuses_action(merged, lease):
    root, binary, t, _, _ = activated(merged)
    before = t.read(), binary.read_bytes()
    with lease(root):
        assert invoke(root, 'recover-activation', t.id, '--confirm') == 1
    assert before == (t.read(), binary.read_bytes())


@pytest.mark.parametrize('location', ['active', 'worker'])
def test_refuse_nonindependent_binary(merged, monkeypatch, location):
    root, binary, t, _, _ = activated(merged)
    executable = binary if location == 'active' else t.lock_dir / worker.WORKER_DIR / binary.name
    monkeypatch.setattr(sys, 'executable', str(executable))
    assert invoke(root, 'recover-activation', t.id, '--confirm') == 1
    assert binary.read_bytes() == b'new executable'


def test_corrupt_backup_refused(merged):
    root, binary, t, _, _ = activated(merged)
    (t.lock_dir / activation.BACKUP).write_bytes(b'bad')
    assert invoke(root, 'recover-activation', t.id, '--confirm') == 1
    assert binary.read_bytes() == b'new executable'
    assert t.read()['state'] == 'ACTIVATED'


def test_abandon_unclaimed_preparation(tmp_path):
    asset = tmp_path / 'asset.zip'
    asset.write_bytes(b'a')
    t = tx.PreparationTransaction.begin(tmp_path, tx.VerifiedArchive(
        asset, hashlib.sha256(b'a').hexdigest(), 1, 'v2'), 'v1')
    assert invoke(tmp_path, 'abandon', t.id, '--confirm') == 0
    assert not t.lock_dir.exists()


def test_abandon_merge_cli(merged):
    root, binary, t, _, _ = merged
    before = data_snapshot(root)
    assert invoke(root, 'abandon-merge', t.id, '--confirm') == 0
    assert binary.read_bytes() == b'old executable'
    assert data_snapshot(root) == before


def test_archive_terminal_cli(merged):
    root, binary, t, _, _ = activated(merged, 'COMMITTED', stale=False)
    assert invoke(root, 'archive', t.id, '--confirm') == 0
    assert binary.read_bytes() == b'new executable'


def test_abandon_worker_cli(staged, monkeypatch):
    root, binary, t, _, _ = staged
    monkeypatch.setattr(sys, 'executable', str(root.parent / 'independent-recovery.exe'))
    assert invoke(root, 'abandon-worker', t.id, '--confirm') == 0
    assert binary.read_bytes() == b'old executable'


def test_entrypoint_from_unrelated_cwd(tmp_path):
    entry = Path(__file__).resolve().parents[1] / 'Recovery.py'
    install = tmp_path / 'installation with spaces'
    install.mkdir()
    result = subprocess.run([sys.executable, str(entry), '--install-dir', str(install), 'status'],
                            cwd=tmp_path, capture_output=True, text=True, timeout=30)
    assert result.returncode == 0, result.stderr
    assert 'State: NONE' in result.stdout
    assert not list(install.iterdir())
