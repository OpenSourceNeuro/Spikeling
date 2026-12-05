"""Executable-only activation and rollback for a shutdown-coordinated helper.

Internal API. The caller must establish that all application instances have
exited and must prevent new instances from starting. No GUI or process launch
is performed here. Retain all backup and journal evidence until qualification.
"""
from __future__ import annotations

from contextlib import contextmanager
import json
import os
import re
import stat
import tempfile
from pathlib import Path

from .data_merge import _digest, _kind, _payload
from .transaction import TransactionError, _sync_directory
from .space import activation_bytes, require_free

BACKUP = "previous-executable"
LOG = "activation.jsonl"
CLAIM = "activation.claim"


@contextmanager
def _claim(transaction):
    """Serialise cooperating activation/rollback workers; never steal a claim."""
    transaction.read()
    claim = transaction.lock_dir / CLAIM
    try:
        claim.mkdir()
    except FileExistsError as error:
        raise TransactionError("An activation worker owns this transaction") from error
    _sync_directory(claim.parent)
    try:
        yield
    finally:
        claim.rmdir()
        _sync_directory(claim.parent)


def _log(transaction, event, **fields):
    """Persistent diagnostics. Journal state, not log presence, is authoritative."""
    path = transaction.lock_dir / LOG
    if _kind(path) not in (None, "file"):
        raise TransactionError("Invalid activation log")
    with path.open("a", encoding="utf-8") as stream:
        stream.write(json.dumps({"event": event, **fields}, sort_keys=True) + "\n")
        stream.flush()
        os.fsync(stream.fileno())
    _sync_directory(path.parent)


def _regular_digest(path):
    if _kind(path) != "file":
        raise TransactionError(f"Missing or unsafe executable: {path}")
    result = _digest(path)
    if result["size"] <= 0:
        raise TransactionError(f"Empty executable: {path}")
    return result


def _copy_verified(source, destination, expected):
    """Create a fresh, complete file; never copy over the active executable."""
    if _kind(source) != "file":
        raise TransactionError("Invalid executable source")
    mode = stat.S_IMODE(source.stat().st_mode) & 0o777
    with destination.open("xb") as output:
        actual = _digest(source, output)
        output.flush()
        os.fsync(output.fileno())
    if actual != expected or _regular_digest(destination) != expected:
        raise TransactionError("Executable changed during verified copy")
    destination.chmod(mode)
    _sync_directory(destination.parent)


def _target(transaction, record):
    name = record["plan"]["executable_name"]
    if name not in {"Spikeling.exe", "Spikeling"}:
        raise TransactionError("Invalid executable name")
    if _kind(transaction.install_dir) != "directory":
        raise TransactionError("Unsafe installation directory")
    return transaction.install_dir / name


def _metadata(record):
    activation = record.get("activation")
    if not isinstance(activation, dict):
        raise TransactionError("Missing activation evidence")
    for key in ("old", "new"):
        value = activation.get(key)
        if (not isinstance(value, dict) or set(value) != {"size", "sha256"}
                or type(value["size"]) is not int or value["size"] <= 0
                or not isinstance(value["sha256"], str)
                or not re.fullmatch(r"[0-9a-f]{64}", value["sha256"])):
            raise TransactionError("Invalid activation evidence")
    if (activation["old"] == activation["new"] or
            activation["new"]["sha256"] != record["plan"]["binary_sha256"]):
        raise TransactionError("Activation evidence disagrees with staged plan")
    return activation


def _rollback(transaction):
    record = transaction.read()
    if record["state"] not in {"ACTIVATING", "ACTIVATED", "ROLLING_BACK", "RECOVERY_REQUIRED"}:
        raise TransactionError("Rollback requires an activation transaction")
    meta = _metadata(record)
    target = _target(transaction, record)
    backup = transaction.lock_dir / BACKUP
    if record["state"] != "ROLLING_BACK":
        transaction.transition("ROLLING_BACK")
    try:
        if _regular_digest(backup) != meta["old"]:
            raise TransactionError("Previous executable backup verification failed")
        kind = _kind(target)
        current = _regular_digest(target) if kind is not None else None
        if current == meta["old"]:
            pass  # Failed swap left the previous executable untouched.
        elif current is None or current == meta["new"]:
            # Keep the original backup even after rollback. Use a private
            # temporary directory so the copy has an exclusive filename.
            with tempfile.TemporaryDirectory(prefix="restore-", dir=transaction.lock_dir) as folder:
                replacement = Path(folder) / "executable"
                _copy_verified(backup, replacement, meta["old"])
                # Refuse to overwrite an unexpected third executable.
                kind = _kind(target)
                observed = _regular_digest(target) if kind is not None else None
                if observed != current:
                    raise TransactionError("Active executable changed before rollback")
                os.replace(replacement, target)
                _sync_directory(target.parent)
            if _regular_digest(target) != meta["old"]:
                raise TransactionError("Restored executable verification failed")
        else:
            raise TransactionError("Unknown active executable; manual recovery required")
        transaction.transition("ROLLED_BACK")
    except Exception as error:
        try:
            transaction.transition("RECOVERY_REQUIRED", error=str(error))
        except (OSError, ValueError, TransactionError):
            pass
        raise
    _log(transaction, "rolled_back")


def rollback_executable(transaction):
    """Restore known old bytes only; refuse unknown files or a competing worker."""
    with _claim(transaction):
        _rollback(transaction)


def activate_executable(transaction):
    """Verify replacement and backup, then atomically replace only the binary.

    This is not a successful update: ACTIVATED means a replacement is on disk,
    not that it has started. The previous binary and all evidence are retained.
    On an ordinary activation failure attempt rollback, without deleting data.
    """
    with _claim(transaction):
        record = transaction.read()
        if record["state"] != "DATA_MERGED":
            raise TransactionError("Activation requires a completed data merge")
        target = _target(transaction, record)
        staged = _payload(transaction, record) / target.name
        old, new = _regular_digest(target), _regular_digest(staged)
        if new["sha256"] != record["plan"]["binary_sha256"] or old == new:
            raise TransactionError("Replacement executable does not match staged plan or is unchanged")
        require_free(transaction.lock_dir, activation_bytes(old["size"], new["size"]),
                     phase="activation and rollback", entries=3)
        backup = transaction.lock_dir / BACKUP
        _copy_verified(target, backup, old)
        with tempfile.TemporaryDirectory(prefix="activate-", dir=transaction.lock_dir) as folder:
            candidate = Path(folder) / "executable"
            _copy_verified(staged, candidate, new)
            _log(transaction, "prepared", old=old, new=new)
            transaction.transition("ACTIVATING", activation={"old": old, "new": new})
            try:
                if _regular_digest(target) != old or _regular_digest(backup) != old:
                    raise TransactionError("Previous executable changed before activation")
                os.replace(candidate, target)
                _sync_directory(target.parent)
                if _regular_digest(target) != new:
                    raise TransactionError("Activated executable verification failed")
                transaction.transition("ACTIVATED")
                _log(transaction, "activated")
            except Exception as error:
                try:
                    _rollback(transaction)
                except Exception as recovery_error:
                    raise TransactionError(f"Activation failed: {error}; recovery failed: {recovery_error}") from error
                raise
