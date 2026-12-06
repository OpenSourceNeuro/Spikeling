"""Persistent, fail-closed ownership for update preparation (no file replacement)."""
from __future__ import annotations

import hashlib
import json
import os
import re
import stat
import tempfile
import uuid
from dataclasses import asdict, dataclass
from pathlib import Path

from .space import require_free

WORKSPACE = ".spikeling_update"
LOCK_NAME = "update.lock"
JOURNAL_NAME = "transaction.json"
SCHEMA = 1
STATES = {"PREPARING", "STAGED", "FAILED", "ABORTED",
          "MERGING", "DATA_MERGED", "MERGE_FAILED", "MERGE_ABANDONED", "ACTIVATION_ABANDONED",
          "ACTIVATING", "ACTIVATED", "ROLLING_BACK", "ROLLED_BACK", "RECOVERY_REQUIRED", "COMMITTED"}
TRANSITIONS = {"PREPARING": {"STAGED", "FAILED", "ABORTED"},
               "STAGED": {"ABORTED", "MERGING", "MERGE_ABANDONED"}, "FAILED": {"ABORTED"},
               "MERGING": {"DATA_MERGED", "MERGE_FAILED", "MERGE_ABANDONED"},
               "DATA_MERGED": {"ACTIVATING", "MERGE_ABANDONED", "ACTIVATION_ABANDONED"},
               "MERGE_FAILED": {"MERGE_ABANDONED"}, "MERGE_ABANDONED": set(), "ABORTED": set(),
               "ACTIVATING": {"ACTIVATED", "ROLLING_BACK"},
               "ACTIVATED": {"ROLLING_BACK", "RECOVERY_REQUIRED", "COMMITTED"},
               "ROLLING_BACK": {"ROLLED_BACK", "RECOVERY_REQUIRED"},
               "RECOVERY_REQUIRED": {"ROLLING_BACK"}, "ROLLED_BACK": set(),
               "COMMITTED": set(), "ACTIVATION_ABANDONED": set()}


class TransactionError(RuntimeError):
    """Preparation cannot safely continue."""


@dataclass(frozen=True)
class VerifiedArchive:
    path: Path
    sha256: str
    size: int
    version: str

    def __post_init__(self):
        if (not re.fullmatch(r"[0-9a-f]{64}", self.sha256)
                or type(self.size) is not int or self.size <= 0 or not self.version):
            raise TransactionError("Invalid verified archive metadata")
        object.__setattr__(self, "path", Path(self.path).absolute())


@dataclass(frozen=True)
class RecoveryState:
    state: str
    transaction_id: str | None = None


def _workspace(install_dir: Path, *, create=False) -> Path:
    root = Path(install_dir).resolve() / WORKSPACE
    if root.is_symlink() or root.resolve() != root:
        raise TransactionError("Redirected update workspace")
    if create:
        root.mkdir(exist_ok=True)
    if root.exists() and not root.is_dir():
        raise TransactionError("Invalid update workspace")
    return root


def _read_journal(lock: Path) -> dict:
    path = lock / JOURNAL_NAME
    if (lock.is_symlink() or lock.resolve() != lock or not lock.is_dir()
            or path.is_symlink() or not path.is_file() or path.stat().st_size > 1024**2):
        raise TransactionError("Unrecognised update recovery state")
    data = json.loads(path.read_text(encoding="utf-8"))
    if (not isinstance(data, dict) or data.get("schema") != SCHEMA
            or not isinstance(data.get("id"), str)
            or not re.fullmatch(r"[0-9a-f]{32}", data["id"])
            or data.get("state") not in STATES):
        raise TransactionError("Invalid update journal")
    return data


def inspect_transaction(install_dir: Path) -> RecoveryState:
    """Read-only inspection; even malformed/abandoned locks block new attempts."""
    try:
        lock = _workspace(install_dir) / LOCK_NAME
        if not lock.exists() and not lock.is_symlink():
            return RecoveryState("NONE")
        data = _read_journal(lock)
        return RecoveryState(data["state"], data["id"])
    except (OSError, ValueError, TypeError, TransactionError):
        return RecoveryState("UNRECOGNISED")


def _sync_directory(path: Path) -> None:
    # Windows does not expose portable directory fsync. POSIX filesystems
    # can also reject it; journal contents have already been fsynced.
    if os.name == "posix":
        try:
            fd = os.open(path, os.O_RDONLY | getattr(os, "O_DIRECTORY", 0))
            try:
                os.fsync(fd)
            finally:
                os.close(fd)
        except OSError:
            pass


def _write_journal(lock: Path, data: dict) -> None:
    fd, filename = tempfile.mkstemp(prefix=".journal-", dir=lock)
    temporary = Path(filename)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            json.dump(data, stream, sort_keys=True, indent=2)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, lock / JOURNAL_NAME)
        _sync_directory(lock)
    finally:
        temporary.unlink(missing_ok=True)


@dataclass(frozen=True)
class PreparationTransaction:
    install_dir: Path
    id: str

    @property
    def lock_dir(self) -> Path:
        return _workspace(self.install_dir) / LOCK_NAME

    @classmethod
    def begin(cls, install_dir: Path, archive: VerifiedArchive, current_version: str):
        directory = Path(install_dir).resolve()
        lock = _workspace(directory, create=True) / LOCK_NAME
        transaction_id = uuid.uuid4().hex
        try:
            lock.mkdir()  # Exclusive across processes; no PID-based stale-lock deletion.
        except FileExistsError as error:
            raise TransactionError("An update transaction already exists; recovery required") from error
        _sync_directory(lock.parent)
        record = {"schema": SCHEMA, "id": transaction_id, "state": "PREPARING",
                  "owner_pid": os.getpid(), "install_dir": str(directory),
                  "current_version": current_version,
                  "archive": {**asdict(archive), "path": str(archive.path)},
                  "snapshot": None, "plan": None, "error": None}
        # If journal creation fails, leave the lock intact for inspection.
        _write_journal(lock, record)
        return cls(directory, transaction_id)

    def read(self) -> dict:
        record = _read_journal(self.lock_dir)
        if record["id"] != self.id or record.get("install_dir") != str(self.install_dir):
            raise TransactionError("Update transaction ownership mismatch")
        return record

    def transition(self, state: str, **fields) -> None:
        record = self.read()
        if state not in TRANSITIONS[record["state"]]:
            raise TransactionError("Invalid update transaction transition")
        if not set(fields) <= {"snapshot", "plan", "error", "activation"}:
            raise TransactionError("Invalid journal field")
        if state == "MERGE_ABANDONED":
            # Preserve the last durable merge phase in archived evidence.
            record["merge_abandoned_from"] = record["state"]
        record.update(fields, state=state)
        _write_journal(self.lock_dir, record)

    def snapshot(self, archive: VerifiedArchive) -> Path:
        """Copy and verify exact bytes in the owned workspace before extraction."""
        record = self.read()
        if (record["state"] != "PREPARING" or record["archive"] !=
                {**asdict(archive), "path": str(archive.path)}):
            raise TransactionError("Verified archive does not match the transaction")
        source = archive.path
        if source.is_symlink() or not source.is_file():
            raise TransactionError("Verified archive is not a regular file")
        require_free(self.lock_dir, archive.size, phase="archive snapshot", entries=1)
        destination = self.lock_dir / "verified.zip"
        digest = hashlib.sha256()
        count = 0
        with source.open("rb") as incoming, destination.open("xb") as outgoing:
            if not stat.S_ISREG(os.fstat(incoming.fileno()).st_mode):
                raise TransactionError("Verified archive is not a regular file")
            while chunk := incoming.read(1024 * 1024):
                count += len(chunk)
                if count > archive.size:
                    raise TransactionError("Verified archive size changed")
                if outgoing.write(chunk) != len(chunk):
                    raise OSError("Short archive snapshot write")
                digest.update(chunk)
            outgoing.flush()
            os.fsync(outgoing.fileno())
        if count != archive.size or digest.hexdigest() != archive.sha256:
            raise TransactionError("Verified archive changed before staging")
        return destination

    def abandon_preparation(self) -> Path:
        """Archive an owned, non-installing transaction; never delete recovery data."""
        record = self.read()
        claim = self.lock_dir / "worker.claim"
        if claim.exists() or claim.is_symlink():
            raise TransactionError("A worker claim requires explicit recovery")
        if record["state"] != "ABORTED":
            self.transition("ABORTED")
        lock = self.lock_dir
        history = lock.parent / f"transaction-{self.id}"
        if history.exists() or history.is_symlink():
            raise TransactionError("Transaction history already exists")
        lock.rename(history)
        _sync_directory(history.parent)
        return history
