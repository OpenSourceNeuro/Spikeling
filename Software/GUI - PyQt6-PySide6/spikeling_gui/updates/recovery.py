"""Conservative offline transaction recovery. Never delete experimental data.

Call only on an idle installation using cooperating binaries. Both persistent
OS leases are required. No age-based lock stealing or automatic purge.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import re
import sys

from . import activation, instance, worker
from .data_merge import _kind, MERGE_LOG
from .transaction import (PreparationTransaction, TransactionError,
                          inspect_transaction, _sync_directory, _workspace, LOCK_NAME)

TERMINAL = frozenset({"COMMITTED", "ROLLED_BACK", "ABORTED"})
PREPARATION = frozenset({"PREPARING", "STAGED", "FAILED"})
MERGE_RECOVERY = frozenset({"MERGING", "MERGE_FAILED", "DATA_MERGED", "MERGE_ABANDONED"})
ROLLBACK = frozenset({"ACTIVATING", "ACTIVATED", "ROLLING_BACK", "RECOVERY_REQUIRED"})


@dataclass(frozen=True)
class RecoveryReport:
    state: str
    transaction_id: str | None
    action: str


def recovery_report(install_dir) -> RecoveryReport:
    """Advisory only; all mutations recheck under both OS leases."""
    state = inspect_transaction(install_dir)
    action = "inspect-manually"
    if state.state == "NONE":
        action = "none"
    elif state.state in TERMINAL:
        action = "archive"
    elif state.state in PREPARATION:
        action = "inspect-preparation"
    elif state.state in ROLLBACK:
        action = "verify-rollback"
    if state.state in MERGE_RECOVERY:
        action = "abandon-merge (offline; verification required)"
    if state.state in {"STAGED", "ABORTED"}:
        claim = _workspace(Path(install_dir)) / LOCK_NAME / worker.WORKER_DIR
        if claim.exists() or claim.is_symlink():
            action = "abandon-worker (offline; verification required)"
            log = claim.parent / MERGE_LOG
            if state.state == "STAGED" and (log.exists() or log.is_symlink()):
                action = "abandon-merge (offline; verification required)"
    if state.state in ROLLBACK | {"ACTIVATION_ABANDONED"}:
        action = "recover-activation (independent offline process required)"
    elif state.state in {"DATA_MERGED", "COMMITTED", "ROLLED_BACK"}:
        lock = _workspace(Path(install_dir)) / LOCK_NAME
        names = (activation.CLAIM, activation.BACKUP, activation.LOG) if state.state == "DATA_MERGED" else (activation.CLAIM,)
        if any((lock / name).exists() or (lock / name).is_symlink() for name in names):
            action = "recover-activation (independent offline process required)"
    return RecoveryReport(state.state, state.transaction_id, action)


def _owned(install_dir, transaction_id):
    transaction = PreparationTransaction(Path(install_dir).resolve(), transaction_id)
    record = transaction.read()  # Check ID and installation before any mutation.
    if _kind(transaction.lock_dir / activation.CLAIM) is not None:
        raise TransactionError("Unresolved activation claim requires manual inspection")
    return transaction, record


def _archive(transaction, record):
    if record["state"] not in TERMINAL:
        raise TransactionError("Only a terminal transaction can be archived")
    if record["state"] in {"COMMITTED", "ROLLED_BACK"}:
        meta = activation._metadata(record)
        expected = meta["new" if record["state"] == "COMMITTED" else "old"]
        if activation._regular_digest(activation._target(transaction, record)) != expected:
            raise TransactionError("Installed executable does not match terminal journal")
        if activation._regular_digest(transaction.lock_dir / activation.BACKUP) != meta["old"]:
            raise TransactionError("Recovery backup does not match terminal journal")
    elif _kind(transaction.lock_dir / "worker.claim") is not None:
        raise TransactionError("Abandoned worker claim requires manual inspection")
    lock = transaction.lock_dir
    history = lock.parent / f"transaction-{transaction.id}"
    if _kind(history) is not None:
        raise TransactionError("Transaction history already exists")
    # Same-directory rename releases the preparation lock and preserves every
    # byte of evidence. Stage/download siblings and OS lock sentinels remain.
    lock.rename(history)
    _sync_directory(history.parent)
    return history


def archive_terminal(install_dir, transaction_id) -> Path:
    """Archive an explicitly selected terminal transaction, offline."""
    with instance.acquire_instance(install_dir), instance.acquire_worker(install_dir):
        transaction, record = _owned(install_dir, transaction_id)
        return _archive(transaction, record)


def abandon_preparation(install_dir, transaction_id) -> Path:
    """Abandon only an unclaimed, non-mutating preparation, offline."""
    with instance.acquire_instance(install_dir), instance.acquire_worker(install_dir):
        transaction, record = _owned(install_dir, transaction_id)
        if record["state"] not in PREPARATION | {"ABORTED"}:
            raise TransactionError("Not an abandonable preparation")
        return transaction.abandon_preparation()


def _original_digest(record, evidence):
    digest = evidence.get("worker_digest")
    if (evidence.get("id") != record["id"]
            or type(evidence.get("owner_pid")) is not int
            or evidence["owner_pid"] <= 0
            or evidence["owner_pid"] != record.get("owner_pid")
            or not isinstance(digest, dict) or set(digest) != {"size", "sha256"}
            or type(digest["size"]) is not int or digest["size"] <= 0
            or not isinstance(digest["sha256"], str)
            or not re.fullmatch(r"[0-9a-f]{64}", digest["sha256"])):
        raise TransactionError("Invalid original executable evidence")
    return digest


def abandon_worker(install_dir, transaction_id) -> Path:
    """Explicitly abandon a claimed, non-mutating preparation under both leases.

    Never remove a claim in place. A late worker cannot use an ABORTED or
    archived journal. The complete claim, logs and copies remain in history.
    Old claims without adequate original identity evidence fail closed.
    """
    with instance.acquire_instance(install_dir), instance.acquire_worker(install_dir):
        transaction, record = _owned(install_dir, transaction_id)
        lock = transaction.lock_dir
        if record["state"] not in {"STAGED", "ABORTED"}:
            raise TransactionError("Worker abandonment requires a non-mutating staged transaction")
        if (record.get("activation") is not None or any(
                _kind(lock / name) is not None for name in
                (MERGE_LOG, activation.LOG, activation.BACKUP))):
            raise TransactionError("Mutation evidence requires a different recovery procedure")
        claim = lock / worker.WORKER_DIR
        if _kind(claim) != "directory":
            raise TransactionError("Missing or invalid worker claim")
        evidence_path = lock / worker.ORIGINAL_EVIDENCE
        request_path = claim / "request.json"
        expected = None
        if _kind(evidence_path) is not None:
            expected = _original_digest(record, worker._read(evidence_path))
        target = activation._target(transaction, record)
        if _kind(request_path) is not None:
            request = worker._read(request_path)
            token = request.get("token")
            if not isinstance(token, str) or not re.fullmatch(r"[0-9a-f]{32}", token):
                raise TransactionError("Invalid worker request token")
            requested = _original_digest(record, request)
            if expected is None:
                # Legacy request: corroborate it with the verified worker copy.
                if activation._regular_digest(claim / target.name) != requested:
                    raise TransactionError("Legacy worker copy does not match request")
                expected = requested
            elif requested != expected:
                raise TransactionError("Original evidence and worker request disagree")
        if expected is None or activation._regular_digest(target) != expected:
            raise TransactionError("Installed executable does not match original evidence")
        history = lock.parent / f"transaction-{transaction.id}"
        if _kind(history) is not None:
            raise TransactionError("Transaction history already exists")
        if record["state"] != "ABORTED":
            transaction.transition("ABORTED")
        # If rename fails (e.g. Windows executable mapping), the ABORTED
        # journal invalidates any late worker. Retry this same explicit action.
        lock.rename(history)
        _sync_directory(history.parent)
        return history


def _authorised_original(transaction, record):
    """Corroborate original bytes and the completed shutdown handoff."""
    lock = transaction.lock_dir
    claim = lock / worker.WORKER_DIR
    if _kind(claim) != "directory" or _kind(claim / "running") != "directory":
        raise TransactionError("Missing or invalid running worker evidence")
    request = worker._read(claim / "request.json")
    expected = _original_digest(record, request)
    token = request.get("token")
    if not isinstance(token, str) or not re.fullmatch(r"[0-9a-f]{32}", token):
        raise TransactionError("Invalid worker request token")
    marker = {"id": transaction.id, "token": token}
    if any(worker._read(claim / name) != marker
           for name in ("ready.json", "authorised.json")):
        raise TransactionError("Missing or inconsistent shutdown authorisation evidence")
    evidence = lock / worker.ORIGINAL_EVIDENCE
    if (_kind(evidence) is not None and
            _original_digest(record, worker._read(evidence)) != expected):
        raise TransactionError("Original evidence and worker request disagree")
    target = activation._target(transaction, record)
    if activation._regular_digest(claim / target.name) != expected:
        raise TransactionError("Worker copy does not match original evidence")
    return expected


def abandon_merge(install_dir, transaction_id) -> Path:
    """Stop a pre-activation merge without undoing any published data.

    Both leases and the original executable identity are required. The merge
    log can be incomplete after a crash; it is retained, never replayed or used
    as a list of files to delete. No staged payload is installed by recovery.
    MERGE_ABANDONED remains startup-blocking until archival succeeds.
    """
    with instance.acquire_instance(install_dir), instance.acquire_worker(install_dir):
        transaction, record = _owned(install_dir, transaction_id)
        lock = transaction.lock_dir
        if record["state"] not in MERGE_RECOVERY | {"STAGED"}:
            raise TransactionError("Not an abandonable data merge")
        if (record.get("activation") is not None or any(
                _kind(lock / name) is not None for name in
                (activation.LOG, activation.BACKUP))):
            raise TransactionError("Activation evidence requires a different recovery procedure")
        log = lock / MERGE_LOG
        if _kind(log) != "file":
            raise TransactionError("Missing or invalid data merge log")
        origin = record["state"]
        if origin == "MERGE_ABANDONED":
            origin = record.get("merge_abandoned_from")
            if origin not in {"STAGED", "MERGING", "MERGE_FAILED", "DATA_MERGED"}:
                raise TransactionError("Invalid abandoned merge origin")
        if origin == "STAGED" and log.stat().st_size != 0:
            raise TransactionError("Unexpected merge events in a staged transaction")
        expected = _authorised_original(transaction, record)
        if activation._regular_digest(activation._target(transaction, record)) != expected:
            raise TransactionError("Installed executable does not match original evidence")
        history = lock.parent / f"transaction-{transaction.id}"
        if _kind(history) is not None:
            raise TransactionError("Transaction history already exists")
        if record["state"] != "MERGE_ABANDONED":
            transaction.transition("MERGE_ABANDONED")
        # Never clear a claim in place. A failed rename leaves a retryable,
        # startup-blocking state and retains all journal and merge evidence.
        lock.rename(history)
        _sync_directory(history.parent)
        return history


def recover_activation(install_dir, transaction_id) -> Path:
    """Resolve an interrupted activation and archive its complete evidence.

    Call only from an independent offline process, never the active executable.
    Both OS leases exclude cooperating workers; a stale directory claim is
    retained in history, not stolen or deleted. No data files are changed.
    """
    with instance.acquire_instance(install_dir), instance.acquire_worker(install_dir):
        transaction = PreparationTransaction(Path(install_dir).resolve(), transaction_id)
        record = transaction.read()
        lock = transaction.lock_dir
        state = record["state"]
        if state not in ROLLBACK | {"DATA_MERGED", "ACTIVATION_ABANDONED", "ROLLED_BACK", "COMMITTED"}:
            raise TransactionError("Not an activation recovery state")
        claim = lock / activation.CLAIM
        kind = _kind(claim)
        if kind is not None and (kind != "directory" or any(claim.iterdir())):
            raise TransactionError("Invalid activation claim")
        for name in (activation.BACKUP, activation.LOG):
            if _kind(lock / name) not in (None, "file"):
                raise TransactionError("Invalid activation evidence path")
        if _kind(lock / MERGE_LOG) != "file":
            raise TransactionError("Missing or invalid data merge log")
        original = _authorised_original(transaction, record)
        target = activation._target(transaction, record)
        executable = Path(sys.executable).resolve()
        if executable == target.resolve() or executable.is_relative_to(lock):
            raise TransactionError("Activation recovery requires an independent executable outside the transaction")
        current = activation._regular_digest(target) if _kind(target) is not None else None
        history = lock.parent / f"transaction-{transaction.id}"
        if _kind(history) is not None:
            raise TransactionError("Transaction history already exists")
        if state in {"DATA_MERGED", "ACTIVATION_ABANDONED"}:
            # Activation cannot swap before the ACTIVATING journal is durable.
            # Even a partial backup is retained; the original must still match.
            if (record.get("activation") is not None or current != original
                    or not any(_kind(lock / name) is not None for name in
                               (activation.CLAIM, activation.BACKUP, activation.LOG))):
                raise TransactionError("Cannot establish pre-swap activation state")
            if state != "ACTIVATION_ABANDONED":
                transaction.transition("ACTIVATION_ABANDONED")
        else:
            meta = activation._metadata(record)
            if meta["old"] != original:
                raise TransactionError("Activation metadata disagrees with original executable")
            if activation._regular_digest(lock / activation.BACKUP) != original:
                raise TransactionError("Recovery backup verification failed")
            if state in {"COMMITTED", "ROLLED_BACK"}:
                # Never undo an already committed release.
                expected = meta["new"] if state == "COMMITTED" else original
                if current != expected:
                    raise TransactionError("Installed executable disagrees with terminal state")
            else:
                if current not in (None, original, meta["new"]):
                    raise TransactionError("Unknown active executable; manual recovery required")
                if kind == "directory":
                    # The normal claim guard cannot enter a retained claim.
                    # Both lifetime leases are held here; preserve the claim.
                    activation._rollback(transaction)
                else:
                    activation.rollback_executable(transaction)
                if (transaction.read()["state"] != "ROLLED_BACK" or
                        activation._regular_digest(target) != original):
                    raise TransactionError("Rollback did not establish the previous executable")
        # A failed rename retains the journal and evidence; the same action
        # can retry without repeating an already completed executable swap.
        lock.rename(history)
        _sync_directory(history.parent)
        return history


def restore_previous(install_dir, transaction_id) -> None:
    """Explicit offline rollback of a known interrupted activation.

    Never force-close processes or remove stale claims. Archive separately
    after successful rollback so a failed rename cannot disguise restoration.
    """
    with instance.acquire_instance(install_dir), instance.acquire_worker(install_dir):
        transaction, record = _owned(install_dir, transaction_id)
        if record["state"] not in ROLLBACK:
            raise TransactionError("No interrupted activation to restore")
        activation.rollback_executable(transaction)


def recovery_command(install_dir, args):
    """Explicit offline operator actions; no automatic recovery on GUI startup."""
    if list(args) == ["status"]:
        report = recovery_report(install_dir)
        return (f"State: {report.state}\nTransaction: {report.transaction_id or '-'}"
                f"\nSuggested action: {report.action}")
    # The installed executable is itself running in this mode. In-place
    # restoration would conflict with Windows executable locking.
    if args and args[0] in {"restore", "recover-activation"}:
        raise TransactionError("Executable restoration requires an independent offline recovery process")
    actions = {"archive": archive_terminal, "abandon": abandon_preparation,
               "abandon-worker": abandon_worker, "abandon-merge": abandon_merge}
    if len(args) != 2 or args[0] not in actions:
        raise TransactionError("Use status, archive ID, abandon ID, abandon-worker ID, or abandon-merge ID")
    result = actions[args[0]](install_dir, args[1])
    return f"Recovery action completed: {args[0]}" + (f"\n{result}" if result else "")
