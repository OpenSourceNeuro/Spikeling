"""Detached, Qt-free update worker. Not connected to GUI shutdown yet.

Only a cooperating preparation owner may launch and authorise this worker.
This protocol is not a security boundary against other local processes, and
it excludes only cooperating application instances using the OS instance lock.
Older binaries and other local processes are outside this protocol.
"""
from __future__ import annotations

from contextlib import contextmanager
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import time
import uuid

from . import activation, data_merge, instance
from .transaction import PreparationTransaction, TransactionError, _sync_directory

WORKER_FLAG = "--update-worker"
WORKER_DIR = "worker.claim"
ORIGINAL_EVIDENCE = "worker-original.json"
WAIT_SECONDS = 120


def _write_once(path, value):
    with path.open("x", encoding="utf-8") as stream:
        json.dump(value, stream, sort_keys=True)
        stream.write("\n")
        stream.flush()
        os.fsync(stream.fileno())
    _sync_directory(path.parent)


def _read(path):
    if data_merge._kind(path) != "file" or path.stat().st_size > 16 * 1024:
        raise TransactionError("Missing or invalid worker metadata")
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise TransactionError("Invalid worker metadata")
    return value


def _request(transaction, token):
    record = transaction.read()
    directory = transaction.lock_dir / WORKER_DIR
    if data_merge._kind(directory) != "directory":
        raise TransactionError("Missing worker claim")
    request = _read(directory / "request.json")
    pid = request.get("owner_pid")
    if (request.get("token") != token or not re.fullmatch(r"[0-9a-f]{32}", token)
            or request.get("id") != transaction.id
            or type(pid) is not int or pid <= 0 or pid != record.get("owner_pid")
            or record["state"] != "STAGED"):
        raise TransactionError("Worker request does not match staged transaction")
    return record, directory, request


def _log(directory, event, **fields):
    path = directory / "worker.jsonl"
    if data_merge._kind(path) not in (None, "file"):
        raise TransactionError("Invalid worker log")
    with path.open("a", encoding="utf-8") as stream:
        stream.write(json.dumps({"event": event, **fields}, sort_keys=True) + "\n")
        stream.flush()
        os.fsync(stream.fileno())
    _sync_directory(directory)


def launch_worker(transaction):
    """Start a verified copy of the running frozen executable; no shutdown yet.

    Return (process, token). An unsuccessful launch retains its claim and
    diagnostics for inspection. The GUI must not call this until G2c.4.
    """
    record = transaction.read()
    if (not getattr(sys, "frozen", False) or record["state"] != "STAGED"
            or record.get("owner_pid") != os.getpid()):
        raise TransactionError("Worker launch requires the frozen preparation owner")
    target = activation._target(transaction, record)
    if Path(sys.executable).resolve() != target.resolve():
        raise TransactionError("Running executable does not match installation")
    directory = transaction.lock_dir / WORKER_DIR
    if directory.exists() or directory.is_symlink():
        raise FileExistsError(str(directory))
    data_merge.check_worker_space(transaction, record)
    # Publish original identity before the claim: even a failed worker copy
    # then has independent evidence for explicit offline abandonment.
    expected = activation._regular_digest(target)
    _publish_authorisation(transaction.lock_dir / ORIGINAL_EVIDENCE, {
        "id": transaction.id, "owner_pid": os.getpid(), "worker_digest": expected,
    })
    directory.mkdir()  # Exclusive launch claim; never steal or delete it.
    _sync_directory(directory.parent)
    token = uuid.uuid4().hex
    copy = directory / target.name
    activation._copy_verified(target, copy, expected)
    _publish_authorisation(directory / "request.json", {
        "id": transaction.id, "owner_pid": os.getpid(), "token": token,
        "worker_digest": expected,
    })
    args = [str(copy), WORKER_FLAG, str(transaction.install_dir), transaction.id, token]
    env = dict(os.environ, PYINSTALLER_RESET_ENVIRONMENT="1")
    kwargs = {"cwd": str(directory), "env": env, "close_fds": True,
              "stdin": subprocess.DEVNULL, "stdout": subprocess.DEVNULL,
              "stderr": subprocess.DEVNULL}
    if os.name == "nt":
        kwargs["creationflags"] = subprocess.DETACHED_PROCESS
    else:
        kwargs["start_new_session"] = True
    try:
        process = subprocess.Popen(args, **kwargs)
    except OSError as error:
        _log(directory, "launch_failed", error=str(error))
        raise
    return process, token


def require_ready(transaction, token, process):
    """Check readiness and liveness without changing the transaction."""
    _, directory, request = _request(transaction, token)
    if request["owner_pid"] != os.getpid() or process.poll() is not None:
        raise TransactionError("Update worker is not running for this owner")
    if _read(directory / "ready.json") != {"id": transaction.id, "token": token}:
        raise TransactionError("Worker is not ready")
    marker = directory / "authorised.json"
    if marker.exists() or marker.is_symlink():
        raise TransactionError("Shutdown has already been authorised")


def _publish_authorisation(path, value):
    """Publish only a completely written marker, without replacing an old one."""
    fd, filename = tempfile.mkstemp(prefix=".authorise-", dir=path.parent)
    temporary = Path(filename)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            json.dump(value, stream, sort_keys=True)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.link(temporary, path)  # Atomic no-overwrite publication.
        _sync_directory(path.parent)
    finally:
        # Never turn a successfully published authorisation into a reported
        # failure just because its temporary hard link cannot be removed.
        try:
            temporary.unlink(missing_ok=True)
        except OSError:
            pass


def authorise_shutdown(transaction, token):
    """Called only after all recording and instance checks have succeeded.

    Future GUI integration must prevent any subsequent acquisition or save
    before exit. This function does not perform those checks itself.
    """
    _, directory, request = _request(transaction, token)
    if request["owner_pid"] != os.getpid():
        raise TransactionError("Only the preparation owner may authorise shutdown")
    if _read(directory / "ready.json") != {"id": transaction.id, "token": token}:
        raise TransactionError("Worker is not ready")
    _publish_authorisation(directory / "authorised.json", {"id": transaction.id, "token": token})


@contextmanager
def _owner_waiter(pid):
    """Acquire owner-liveness observation before publishing readiness.

    Windows uses a process handle, not a process-name or tasklist search.
    POSIX PID reuse can delay the operation, never intentionally bypass it.
    """
    if pid == os.getpid():
        raise TransactionError("Worker cannot wait for itself")
    if os.name == "nt":
        import ctypes
        from ctypes import wintypes
        kernel = ctypes.WinDLL("kernel32", use_last_error=True)
        kernel.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
        kernel.OpenProcess.restype = wintypes.HANDLE
        kernel.WaitForSingleObject.argtypes = [wintypes.HANDLE, wintypes.DWORD]
        kernel.WaitForSingleObject.restype = wintypes.DWORD
        kernel.CloseHandle.argtypes = [wintypes.HANDLE]
        kernel.CloseHandle.restype = wintypes.BOOL
        handle = kernel.OpenProcess(0x00100000, False, pid)  # SYNCHRONIZE
        if not handle:
            raise ctypes.WinError(ctypes.get_last_error())
        try:
            if kernel.WaitForSingleObject(handle, 0) != 0x102:
                raise TransactionError("Owner is not running at worker handshake")
            def wait(timeout):
                result = kernel.WaitForSingleObject(handle, int(timeout * 1000))
                if result == 0:
                    return True
                if result == 0x102:
                    return False
                raise ctypes.WinError(ctypes.get_last_error())
            yield wait
        finally:
            kernel.CloseHandle(handle)
    else:
        # Fail closed on permission errors and if the owner exited before ready.
        os.kill(pid, 0)
        def wait(timeout):
            deadline = time.monotonic() + timeout
            while True:
                try:
                    os.kill(pid, 0)
                except ProcessLookupError:
                    return True
                if time.monotonic() >= deadline:
                    return False
                time.sleep(min(0.1, max(0, deadline - time.monotonic())))
        yield wait


def run_worker(transaction, token, *, timeout=WAIT_SECONDS, confirm_startup=True):
    """Internal worker engine; tests may isolate activation from relaunch."""
    with instance.acquire_worker(transaction.install_dir):
        return _run_worker(transaction, token, timeout=timeout, confirm_startup=confirm_startup)


def _run_worker(transaction, token, *, timeout, confirm_startup):
    record, directory, request = _request(transaction, token)
    # Reject duplicate invocations before either can start a merge.
    (directory / "running").mkdir()
    _sync_directory(directory)
    try:
        target = activation._target(transaction, record)
        copy = directory / target.name
        if (activation._regular_digest(copy) != request.get("worker_digest")
                or activation._regular_digest(target) != request.get("worker_digest")):
            raise TransactionError("Worker or original executable changed")
        with _owner_waiter(request["owner_pid"]) as wait:
            _publish_authorisation(directory / "ready.json", {"id": transaction.id, "token": token})
            if not wait(timeout):
                raise TransactionError("Owner did not exit before worker timeout")
        if _read(directory / "authorised.json") != {"id": transaction.id, "token": token}:
            raise TransactionError("Shutdown was not authorised")
        # Verify ownership and state again after the wait, before any mutation.
        record, _, _ = _request(transaction, token)
        if activation._regular_digest(target) != request["worker_digest"]:
            raise TransactionError("Original executable changed during shutdown")
        _log(directory, "authorised_owner_exit")
        # Acquire after owner exit. Ordinary GUI launches are barred by the
        # unresolved worker claim; a contending lock must abort before writes.
        with instance.acquire_instance(transaction.install_dir):
            data_merge.merge_verified_data(transaction)
            activation.activate_executable(transaction)
        _log(directory, "activated_awaiting_startup_confirmation")
        if confirm_startup:
            from .health import launch_and_confirm
            return launch_and_confirm(transaction)
        return 0
    except Exception as error:
        _log(directory, "worker_failed", error=str(error))
        return 1


def worker_main(args):
    """Strict early entry point for the copied frozen binary, before Qt imports."""
    try:
        if len(args) != 3 or not getattr(sys, "frozen", False):
            raise TransactionError("Invalid frozen worker invocation")
        directory, transaction_id, token = args
        if not re.fullmatch(r"[0-9a-f]{32}", transaction_id):
            raise TransactionError("Invalid transaction identifier")
        transaction = PreparationTransaction(Path(directory).resolve(), transaction_id)
        record, claim, _ = _request(transaction, token)
        expected = claim / activation._target(transaction, record).name
        if Path(sys.executable).resolve() != expected.resolve():
            raise TransactionError("Worker must run from its verified copy")
        return run_worker(transaction, token)
    except Exception:
        # The launcher observes a non-zero exit; never fall through to GUI startup.
        return 1
