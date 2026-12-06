"""Exercise the worker protocol without launching a real application binary."""
from contextlib import contextmanager
import os
import subprocess
import sys
import time
from unittest.mock import Mock

import pytest
from spikeling_gui.updates import activation, transaction as tx, worker
from test_update_activation import ready, assert_data_preserved


@pytest.fixture
def requested(ready, monkeypatch):
    root, binary, transaction, plan = ready
    monkeypatch.setattr(sys, "frozen", True, raising=False)
    monkeypatch.setattr(sys, "executable", str(binary))
    launch = Mock(return_value=Mock())
    monkeypatch.setattr(worker.subprocess, "Popen", launch)
    process, token = worker.launch_worker(transaction)
    return root, binary, transaction, plan, token, launch


def marker(transaction, token, name):
    worker._write_once(transaction.lock_dir / worker.WORKER_DIR / name,
                       {"id": transaction.id, "token": token})


def simulate_wait(monkeypatch, transaction, token, *, exited=True, authorised=True):
    @contextmanager
    def waiter(pid):
        assert pid == os.getpid()
        def wait(timeout):
            if authorised:
                worker.authorise_shutdown(transaction, token)
            return exited
        yield wait
    monkeypatch.setattr(worker, "_owner_waiter", waiter)


def test_launcher_copies_current_executable_and_detaches(requested):
    root, binary, transaction, _, token, launch = requested
    copy = transaction.lock_dir / worker.WORKER_DIR / binary.name
    assert copy.read_bytes() == binary.read_bytes()
    args = launch.call_args.args[0]
    assert args == [str(copy), worker.WORKER_FLAG, str(root), transaction.id, token]
    kwargs = launch.call_args.kwargs
    assert kwargs["env"]["PYINSTALLER_RESET_ENVIRONMENT"] == "1"
    assert kwargs["cwd"] == str(copy.parent) and kwargs["close_fds"]
    if os.name == "nt":
        assert kwargs["creationflags"] == subprocess.DETACHED_PROCESS
    else:
        assert kwargs["start_new_session"] is True
    assert transaction.read()["state"] == "STAGED"


def test_requires_frozen_owner(ready, monkeypatch):
    _, _, transaction, _ = ready
    monkeypatch.setattr(sys, "frozen", False, raising=False)
    with pytest.raises(tx.TransactionError):
        worker.launch_worker(transaction)
    assert not (transaction.lock_dir / worker.WORKER_DIR).exists()


def test_duplicate_launch_rejected(requested):
    _, _, transaction, _, _, launch = requested
    with pytest.raises(FileExistsError):
        worker.launch_worker(transaction)
    assert launch.call_count == 1


def test_authorisation_requires_ready(requested):
    _, _, transaction, _, token, _ = requested
    with pytest.raises(tx.TransactionError):
        worker.authorise_shutdown(transaction, token)
    assert not (transaction.lock_dir / worker.WORKER_DIR / "authorised.json").exists()


def test_authorised_exit_activates_and_retains_backup(requested, monkeypatch):
    root, binary, transaction, _, token, _ = requested
    simulate_wait(monkeypatch, transaction, token)
    assert worker.run_worker(transaction, token, confirm_startup=False) == 0
    assert transaction.read()["state"] == "ACTIVATED"
    assert binary.read_bytes() == b"replacement application"
    assert (transaction.lock_dir / activation.BACKUP).read_bytes() == b"previous application"
    assert_data_preserved(root)
    assert "activated_awaiting_startup_confirmation" in (transaction.lock_dir / worker.WORKER_DIR / "worker.jsonl").read_text()


@pytest.mark.parametrize("exited,authorised", [(False, True), (True, False)])
def test_requires_both_exit_and_authorisation(requested, monkeypatch, exited, authorised):
    root, binary, transaction, _, token, _ = requested
    simulate_wait(monkeypatch, transaction, token, exited=exited, authorised=authorised)
    assert worker.run_worker(transaction, token) == 1
    assert transaction.read()["state"] == "STAGED"
    assert binary.read_bytes() == b"previous application"
    assert not (root / "Data/Neurons/new.csv").exists()


def test_invalid_token_and_duplicate_worker(requested, monkeypatch):
    _, binary, transaction, _, token, _ = requested
    with pytest.raises(tx.TransactionError):
        worker.run_worker(transaction, "0" * 32)
    (transaction.lock_dir / worker.WORKER_DIR / "running").mkdir()
    with pytest.raises(FileExistsError):
        worker.run_worker(transaction, token)
    assert binary.read_bytes() == b"previous application"


def test_tampered_copy_rejected_before_wait(requested, monkeypatch):
    _, binary, transaction, _, token, _ = requested
    (transaction.lock_dir / worker.WORKER_DIR / binary.name).write_bytes(b"corrupt")
    wait = Mock()
    monkeypatch.setattr(worker, "_owner_waiter", wait)
    assert worker.run_worker(transaction, token) == 1
    wait.assert_not_called()
    assert binary.read_bytes() == b"previous application"


def test_worker_entrypoint_refuses_source_or_active_executable(requested, monkeypatch):
    root, _, transaction, _, token, _ = requested
    assert worker.worker_main([str(root), transaction.id, token]) == 1
    monkeypatch.setattr(sys, "frozen", False)
    assert worker.worker_main([str(root), transaction.id, token]) == 1
    assert worker.worker_main([]) == 1


def test_native_waiter_observes_process_exit():
    # Use a harmless independent Python process; no synthetic PID or real GUI.
    process = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(30)"])
    try:
        with worker._owner_waiter(process.pid) as wait:
            assert not wait(0.01)
            process.terminate()
            process.wait(timeout=10)
            assert wait(2)
    finally:
        if process.poll() is None:
            process.kill()
            process.wait(timeout=10)


def test_launch_failure_keeps_claim_and_original(ready, monkeypatch):
    _, binary, transaction, _ = ready
    monkeypatch.setattr(sys, "frozen", True, raising=False)
    monkeypatch.setattr(sys, "executable", str(binary))
    monkeypatch.setattr(worker.subprocess, "Popen", Mock(side_effect=OSError("launch failed")))
    with pytest.raises(OSError):
        worker.launch_worker(transaction)
    directory = transaction.lock_dir / worker.WORKER_DIR
    assert directory.is_dir()
    assert "launch_failed" in (directory / "worker.jsonl").read_text()
    assert binary.read_bytes() == b"previous application"


def test_worker_claim_prevents_preparation_abandonment(requested):
    _, _, transaction, _, _, _ = requested
    with pytest.raises(tx.TransactionError):
        transaction.abandon_preparation()
    assert transaction.read()["state"] == "STAGED"


def test_independent_worker_waits_for_owner_before_activation(ready):
    # Simulate the future shutdown handshake with real independent processes.
    # Test-only journal authorisation; production uses authorise_shutdown().
    from pathlib import Path
    root, binary, transaction, _ = ready
    parent = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"])
    child = None
    try:
        record = transaction.read()
        record["owner_pid"] = parent.pid
        tx._write_journal(transaction.lock_dir, record)
        directory = transaction.lock_dir / worker.WORKER_DIR
        directory.mkdir()
        token = "a" * 32
        expected = activation._regular_digest(binary)
        activation._copy_verified(binary, directory / binary.name, expected)
        worker._write_once(directory / "request.json", {
            "id": transaction.id, "owner_pid": parent.pid, "token": token,
            "worker_digest": expected,
        })
        package_root = Path(worker.__file__).resolve().parents[2]
        code = ("import sys; from pathlib import Path; "
                "sys.path.insert(0, sys.argv[1]); "
                "from spikeling_gui.updates.worker import run_worker; "
                "from spikeling_gui.updates.transaction import PreparationTransaction; "
                "sys.exit(run_worker(PreparationTransaction(Path(sys.argv[2]), sys.argv[3]), sys.argv[4], timeout=20, confirm_startup=False))")
        child = subprocess.Popen([sys.executable, "-c", code, str(package_root),
                                  str(root), transaction.id, token])
        deadline = time.monotonic() + 10
        while time.monotonic() < deadline:
            if child.poll() is not None:
                pytest.fail(f"Worker exited early: {child.returncode}")
            try:
                if worker._read(directory / "ready.json") == {"id": transaction.id, "token": token}:
                    break
            except (OSError, ValueError, tx.TransactionError):
                pass
            time.sleep(0.02)
        else:
            pytest.fail("Worker did not become ready")
        marker(transaction, token, "authorised.json")
        time.sleep(0.15)
        assert child.poll() is None
        assert binary.read_bytes() == b"previous application"
        assert transaction.read()["state"] == "STAGED"
        parent.terminate()
        parent.wait(timeout=10)
        assert child.wait(timeout=10) == 0
        assert binary.read_bytes() == b"replacement application"
        assert transaction.read()["state"] == "ACTIVATED"
        assert_data_preserved(root)
    finally:
        for process in (child, parent):
            if process is not None and process.poll() is None:
                process.kill()
                process.wait(timeout=10)
