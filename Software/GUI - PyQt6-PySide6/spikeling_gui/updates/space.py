"""Conservative, non-reserving free-space checks for the update transaction.

Budgets are incremental: files already on disk are not charged twice. Never
assume that existing user data or retained recovery evidence can be deleted.
"""
from __future__ import annotations

import errno
import json
import shutil

RESERVE_BYTES = 64 * 1024**2
# Allow for directory entries, allocation rounding and small journal files.
# This is an estimate, not a filesystem-specific allocation guarantee.
ENTRY_ALLOWANCE = 4096


def require_free(directory, payload_bytes, *, phase, entries=0):
    required = payload_bytes + entries * ENTRY_ALLOWANCE + RESERVE_BYTES
    free = shutil.disk_usage(directory).free
    if free < required:
        raise OSError(errno.ENOSPC, f"Insufficient disk space for {phase}: "
                      f"need {required} bytes, available {free} bytes", str(directory))


def activation_bytes(old_size, new_size):
    # Backup, activation candidate and a full independent rollback copy.
    return 2 * old_size + new_size


def remaining_bytes(entries, old_size, new_size, *, worker_copy, inventory_bytes=0):
    # Charge all staged data, even files presently preserved: they could be
    # removed before merge. Hard-link publication itself needs no second copy.
    data = sum(entry["size"] for entry in entries if entry["kind"] == "file")
    # At most two events per entry on the normal merge path. Budget three
    # complete JSON records to include race-related preservation and newlines.
    logs = 3 * sum(len(json.dumps({"event": "preserved", **entry},
                                  ensure_ascii=True, sort_keys=True)) + 1
                   for entry in entries)
    return (data + logs + inventory_bytes + activation_bytes(old_size, new_size)
            + (old_size if worker_copy else 0))
