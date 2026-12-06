"""Post-activation launch and startup acknowledgement (no Qt dependency)."""
from __future__ import annotations

import os
from pathlib import Path
import re
import subprocess
import sys
import time
import uuid

from . import activation, instance, worker
from .transaction import PreparationTransaction, TransactionError

STARTUP_FLAG = "--update-startup"
STARTUP_TIMEOUT = 120
STABILITY_SECONDS = 2


def _context(transaction, token):
    record = transaction.read()
    if record["state"] != "ACTIVATED" or not re.fullmatch(r"[0-9a-f]{32}", token):
        raise TransactionError("Invalid startup confirmation state")
    directory = transaction.lock_dir / worker.WORKER_DIR
    request = worker._read(directory / "startup-request.json")
    expected = {"id": transaction.id, "token": token,
                "version": record["archive"]["version"],
                "binary": activation._metadata(record)["new"]}
    if request != expected:
        raise TransactionError("Startup request does not match activation")
    return record, directory, request


def startup_context(args, version):
    """Validate the special startup invocation before importing Qt."""
    if (len(args) != 2 or not getattr(sys, "frozen", False)
            or not re.fullmatch(r"[0-9a-f]{32}", args[0])):
        raise TransactionError("Invalid replacement startup invocation")
    transaction = PreparationTransaction(Path(sys.executable).resolve().parent, args[0])
    record, _, request = _context(transaction, args[1])
    if (version != request["version"] or
            Path(sys.executable).resolve() != activation._target(transaction, record).resolve()):
        raise TransactionError("Unexpected replacement executable or version")
    if activation._regular_digest(Path(sys.executable)) != request["binary"]:
        raise TransactionError("Replacement executable digest mismatch")
    return transaction, args[1], version


def acknowledge_startup(context):
    """Call only after the fully constructed main window has been displayed."""
    transaction, token, version = context
    _, directory, request = _context(transaction, token)
    if version != request["version"]:
        raise TransactionError("Startup version mismatch")
    worker._publish_authorisation(directory / "startup-confirmed.json", {
        "id": transaction.id, "token": token, "version": version,
        "binary": request["binary"],
    })


def _launch(target, transaction, token):
    env = dict(os.environ, PYINSTALLER_RESET_ENVIRONMENT="1")
    # Do not leak the helper's temporary library search path into the new bundle.
    if os.name == "posix" and "LD_LIBRARY_PATH" in env:
        if "LD_LIBRARY_PATH_ORIG" in env:
            env["LD_LIBRARY_PATH"] = env["LD_LIBRARY_PATH_ORIG"]
        else:
            env.pop("LD_LIBRARY_PATH", None)
    return subprocess.Popen([str(target), STARTUP_FLAG, transaction.id, token],
                            cwd=str(transaction.install_dir), env=env, close_fds=True,
                            stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                            stderr=subprocess.DEVNULL)


def _recovery_required(transaction, reason):
    # Keep the active executable, backup and all evidence. In particular never
    # terminate a live replacement or roll back under a possibly running GUI.
    transaction.transition("RECOVERY_REQUIRED", error=reason)
    return 1


def launch_and_confirm(transaction, *, timeout=STARTUP_TIMEOUT,
                       stability=STABILITY_SECONDS):
    """Confirm replacement startup, or restore old bytes after observed exit.

    Assumes the calling worker has established exclusive application ownership.
    A live but unresponsive replacement is not killed. Both the completed and
    failed transaction directories are retained for subsequent safe cleanup.
    """
    record = transaction.read()
    if record["state"] != "ACTIVATED":
        raise TransactionError("Startup confirmation requires activation")
    directory = transaction.lock_dir / worker.WORKER_DIR
    target = activation._target(transaction, record)
    token = uuid.uuid4().hex
    request = {"id": transaction.id, "token": token,
               "version": record["archive"]["version"],
               "binary": activation._metadata(record)["new"]}
    process = None
    # No retry of an already launched/ambiguous replacement. An existing
    # request means recovery needs inspection, not a second launch.
    if activation._regular_digest(target) != request["binary"]:
        return _recovery_required(transaction, "Activated executable changed before relaunch")
    # The exclusive publication itself is the launch claim. A collision or
    # failure here must not trigger rollback of someone else's replacement.
    worker._publish_authorisation(directory / "startup-request.json", request)
    try:
        worker._log(directory, "replacement_launch_requested")
        process = _launch(target, transaction, token)
        deadline = time.monotonic() + timeout
        first_confirmed = None
        marker = directory / "startup-confirmed.json"
        while True:
            if process.poll() is not None:
                raise TransactionError("Replacement exited before startup was confirmed")
            now = time.monotonic()
            if marker.exists() or marker.is_symlink():
                if worker._read(marker) != request:
                    raise TransactionError("Invalid replacement startup acknowledgement")
                if first_confirmed is None:
                    first_confirmed = now
                if now - first_confirmed >= stability:
                    if activation._regular_digest(target) != request["binary"]:
                        raise TransactionError("Replacement changed during startup")
                    if process.poll() is not None:
                        raise TransactionError("Replacement exited during startup verification")
                    transaction.transition("COMMITTED")
                    # Completion is authoritative; logging failure cannot undo it.
                    try:
                        worker._log(directory, "startup_confirmed")
                    except (OSError, TransactionError):
                        pass
                    return 0
            if now >= deadline:
                raise TransactionError("Replacement startup confirmation timed out")
            time.sleep(min(0.1, max(0, deadline - now)))
    except Exception as error:
        # An observed exit (or failed Popen) is the prerequisite to rollback.
        # If process state is uncertain, preserve the current installation.
        if process is not None:
            try:
                exited = process.poll() is not None
            except Exception:
                exited = False
            if not exited:
                return _recovery_required(transaction, str(error))
        try:
            # A process exit is necessary but not sufficient: the replacement
            # GUI (or another cooperating process) must also release its lease.
            with instance.acquire_instance(transaction.install_dir):
                activation.rollback_executable(transaction)
        except instance.InstanceError as recovery_error:
            return _recovery_required(transaction, str(recovery_error))
        except Exception as recovery_error:
            # The rollback engine persists RECOVERY_REQUIRED when possible.
            worker._log(directory, "startup_rollback_failed", error=str(recovery_error))
            return 1
        worker._log(directory, "startup_rolled_back", error=str(error))
        return 1
