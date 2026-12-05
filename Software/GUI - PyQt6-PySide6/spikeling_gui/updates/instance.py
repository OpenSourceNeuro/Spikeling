"""Installation-scoped OS lock shared by cooperating frozen GUIs and workers.

The sentinel is never unlinked: deleting a locked inode can split ownership.
OS locks are released on process exit, including abnormal termination. This
is not an exclusion mechanism for old binaries or hostile local processes.
"""
from __future__ import annotations

import logging
import os
import stat
from pathlib import Path

from .transaction import TransactionError, _workspace, inspect_transaction

INSTANCE_NAME = "instance.lock"
WORKER_LOCK_NAME = "worker.lock"


class InstanceError(TransactionError):
    """The installation cannot safely be used by this process."""


class InstanceLease:
    def __init__(self, fd):
        self._fd = fd

    def close(self):
        if self._fd is not None:
            fd, self._fd = self._fd, None
            os.close(fd)

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()


def _regular(info):
    return (stat.S_ISREG(info.st_mode)
            and not getattr(info, "st_file_attributes", 0) & 0x400)


def acquire_instance(install_dir):
    """Take a nonblocking exclusive OS lock, or fail without mutating payloads."""
    return _acquire_lock(install_dir, INSTANCE_NAME)


def acquire_worker(install_dir):
    """Protect worker lifetime, including startup monitoring and final logging."""
    return _acquire_lock(install_dir, WORKER_LOCK_NAME)


def _acquire_lock(install_dir, name):
    fd = None
    try:
        root = _workspace(Path(install_dir), create=True)
        path = root / name
        try:
            if not _regular(path.lstat()):
                raise InstanceError("Invalid installation lock file")
        except FileNotFoundError:
            pass
        fd = os.open(path, os.O_CREAT | os.O_RDWR | getattr(os, "O_NOFOLLOW", 0)
                     | getattr(os, "O_BINARY", 0), 0o600)
        if not _regular(os.fstat(fd)) or not os.path.samestat(path.lstat(), os.fstat(fd)):
            raise InstanceError("Installation lock file changed")
        if os.name == "nt":
            import msvcrt
            # Windows byte-range locks may extend beyond EOF. No initial write
            # is needed, and no truncation of the persistent sentinel occurs.
            os.lseek(fd, 0, os.SEEK_SET)
            msvcrt.locking(fd, msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        lease = InstanceLease(fd)
        fd = None
        return lease
    except (OSError, TransactionError) as error:
        raise InstanceError("Installation is busy or its instance lock is unavailable: "
                            + str(error)) from error
    finally:
        if fd is not None:
            os.close(fd)


def _archive_completed(install_dir, state):
    """Called only while the ordinary GUI owns its instance lease.

    The worker lease excludes final logging/commit and all offline recovery.
    Reuse the offline archive checks; never recover or delete a transaction.
    A failure leaves automatic installation blocked by the existing journal.
    """
    from . import recovery

    try:
        with acquire_worker(install_dir):
            if inspect_transaction(install_dir) != state:
                raise TransactionError("Previous update state changed")
            transaction, record = recovery._owned(install_dir, state.transaction_id)
            if record["state"] not in {"COMMITTED", "ROLLED_BACK"}:
                raise TransactionError("Previous update is not a completed activation")
            recovery._archive(transaction, record)
    except (OSError, ValueError, TypeError, KeyError, TransactionError) as error:
        logging.getLogger(__name__).warning("Previous update evidence retained: %s", error)


def acquire_gui(install_dir, startup=None, *, archive_completed=False):
    """Lock first, then inspect recovery state while ordinary starts are excluded.

    The authenticated replacement may enter ACTIVATED; ordinary launches may
    not enter an unresolved installation phase. Preparation without a worker
    is non-mutating and can be inspected from the normal GUI.
    """
    lease = acquire_instance(install_dir)
    try:
        state = inspect_transaction(install_dir)
        if startup is not None:
            from .health import _context
            transaction, token, version = startup
            if (transaction.install_dir != Path(install_dir).resolve()
                    or state.transaction_id != transaction.id
                    or state.state != "ACTIVATED"):
                raise InstanceError("Replacement startup no longer owns the transaction")
            _, _, request = _context(transaction, token)
            if request["version"] != version:
                raise InstanceError("Replacement startup version changed")
        elif state.state not in {"NONE", "COMMITTED", "ROLLED_BACK", "ABORTED"}:
            claim = _workspace(Path(install_dir)) / "update.lock" / "worker.claim"
            if (state.state not in {"PREPARING", "STAGED", "FAILED"}
                    or claim.exists() or claim.is_symlink()):
                raise InstanceError("An unfinished update requires recovery before normal startup")
        if (startup is None and archive_completed
                and state.state in {"COMMITTED", "ROLLED_BACK"}):
            _archive_completed(install_dir, state)
        return lease
    except BaseException:
        lease.close()
        raise
