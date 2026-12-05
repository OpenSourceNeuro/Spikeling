"""Disk-space refusals at transaction boundaries; all installations disposable."""
import errno
import hashlib
import sys
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from spikeling_gui.updates import activation, data_merge, installer, space, transaction as tx, worker
from test_update_activation import ready, merged
from test_update_transaction import installation
from test_update_download import client, release, assert_failed


def set_free(monkeypatch, count):
    monkeypatch.setattr(space.shutil, 'disk_usage', lambda path: SimpleNamespace(free=count))


def test_exact_budget_and_one_byte_short(tmp_path, monkeypatch):
    required = space.RESERVE_BYTES + space.ENTRY_ALLOWANCE * 2 + 100
    set_free(monkeypatch, required)
    space.require_free(tmp_path, 100, phase='test', entries=2)
    set_free(monkeypatch, required - 1)
    with pytest.raises(OSError) as exc:
        space.require_free(tmp_path, 100, phase='test', entries=2)
    assert exc.value.errno == errno.ENOSPC
    assert str(required) in str(exc.value)


def test_budget_includes_worker_backup_candidate_rollback_inventory_and_data():
    entries = [{'path': 'Data/Neurons/a.csv', 'kind': 'file', 'size': 100, 'sha256': 'a' * 64},
               {'path': 'Data/Neurons', 'kind': 'directory'}]
    old, new, inventory = 1000, 1500, 200
    after = space.remaining_bytes(entries, old, new, worker_copy=False)
    before = space.remaining_bytes(entries, old, new, worker_copy=True, inventory_bytes=inventory)
    assert space.activation_bytes(old, new) == 3500
    assert after > 3500 + 100  # Includes merge-log evidence.
    assert before - after == old + inventory


def test_download_refused_before_network(client, tmp_path, monkeypatch):
    set_free(monkeypatch, 0)
    client.service.download(release(), tmp_path)
    assert_failed(client, tmp_path)
    assert not client.network.requests


def test_download_rechecks_after_manifest(client, tmp_path, monkeypatch):
    rel = release()
    client.service.download(rel, tmp_path)
    manifest = client.network.replies[-1]
    set_free(monkeypatch, 0)
    manifest.complete(f'{hashlib.sha256(b"abcdef").hexdigest()}  {rel.asset.name}\n'.encode())
    assert_failed(client, tmp_path)
    assert len(client.network.requests) == 1
    assert not (tmp_path / rel.asset.name).exists()


def test_snapshot_refusal_retains_failed_transaction(installation, monkeypatch):
    root, archive = installation
    set_free(monkeypatch, 0)
    with pytest.raises(installer.InstallError, match='archive snapshot'):
        installer.prepare_verified_update(archive, root)
    assert tx.inspect_transaction(root).state == 'FAILED'
    assert not (root / tx.WORKSPACE / tx.LOCK_NAME / 'verified.zip').exists()
    assert archive.path.is_file()
    assert (root / 'Spikeling.exe').read_bytes() == b'old'
    assert (root / 'Data/Recordings/a.csv').read_bytes() == b'private'


def test_extraction_includes_implicit_directory_overhead(installation, monkeypatch):
    root, archive = installation
    # 3 executable bytes + 11 data bytes, but no room for directory entries.
    set_free(monkeypatch, installer.EXTRA_DISK_RESERVE_BYTES + 14)
    with pytest.raises(installer.InstallError, match='Not enough free disk space'):
        installer.stage_update(archive.path, root)
    assert not list((root / tx.WORKSPACE).glob('stage-*'))
    assert (root / 'Spikeling.exe').read_bytes() == b'old'


def test_remaining_budget_refusal_before_staged(installation, monkeypatch):
    root, archive = installation
    original = space.require_free
    def check(directory, payload_bytes, **kwargs):
        set_free(monkeypatch, 0)
        return original(directory, payload_bytes, **kwargs)
    monkeypatch.setattr(data_merge, 'require_free', check)
    with pytest.raises(installer.InstallError, match='remaining update transaction'):
        installer.prepare_verified_update(archive, root)
    assert tx.inspect_transaction(root).state == 'FAILED'
    lock = root / tx.WORKSPACE / tx.LOCK_NAME
    assert (lock / 'verified.zip').exists()
    assert not (lock / data_merge.INVENTORY).exists()
    assert (root / 'Data/Recordings/a.csv').read_bytes() == b'private'


def test_worker_refusal_before_claim(ready, monkeypatch):
    root, binary, transaction, _ = ready
    monkeypatch.setattr(sys, 'frozen', True, raising=False)
    monkeypatch.setattr(sys, 'executable', str(binary))
    launch = Mock()
    monkeypatch.setattr(worker.subprocess, 'Popen', launch)
    set_free(monkeypatch, 0)
    with pytest.raises(OSError, match='remaining update transaction'):
        worker.launch_worker(transaction)
    assert transaction.read()['state'] == 'STAGED'
    assert not (transaction.lock_dir / worker.WORKER_DIR).exists()
    assert not (transaction.lock_dir / worker.ORIGINAL_EVIDENCE).exists()
    launch.assert_not_called()
    assert binary.read_bytes() == b'previous application'


def test_merge_refusal_before_any_data_publication(ready, monkeypatch):
    root, binary, transaction, _ = ready
    set_free(monkeypatch, 0)
    with pytest.raises(OSError, match='remaining update transaction'):
        data_merge.merge_verified_data(transaction)
    assert transaction.read()['state'] == 'STAGED'
    assert not (transaction.lock_dir / data_merge.MERGE_LOG).exists()
    assert not (root / 'Data/Neurons/new.csv').exists()
    assert (root / 'Data/Recordings/session.csv').read_bytes() == b'experiment'


def test_activation_refusal_before_backup(ready, monkeypatch):
    root, binary, transaction, _ = merged(ready)
    set_free(monkeypatch, 0)
    with pytest.raises(OSError, match='activation and rollback'):
        activation.activate_executable(transaction)
    assert transaction.read()['state'] == 'DATA_MERGED'
    assert not (transaction.lock_dir / activation.BACKUP).exists()
    assert not (transaction.lock_dir / activation.CLAIM).exists()
    assert binary.read_bytes() == b'previous application'
    assert (root / 'Data/Neurons/new.csv').read_bytes() == b'new data'


def test_worker_rechecks_after_authorised_owner_exit(ready, monkeypatch):
    from test_update_worker import simulate_wait
    from spikeling_gui.updates import recovery

    root, binary, transaction, _ = ready
    monkeypatch.setattr(sys, 'frozen', True, raising=False)
    monkeypatch.setattr(sys, 'executable', str(binary))
    monkeypatch.setattr(worker.subprocess, 'Popen', Mock(return_value=Mock()))
    _, token = worker.launch_worker(transaction)
    simulate_wait(monkeypatch, transaction, token)
    set_free(monkeypatch, 0)
    assert worker.run_worker(transaction, token, confirm_startup=False) == 1
    assert transaction.read()['state'] == 'STAGED'
    assert not (transaction.lock_dir / data_merge.MERGE_LOG).exists()
    assert binary.read_bytes() == b'previous application'
    assert (root / 'Data/Recordings/session.csv').read_bytes() == b'experiment'
    assert recovery.abandon_worker(root, transaction.id).is_dir()
    assert tx.inspect_transaction(root).state == 'NONE'
