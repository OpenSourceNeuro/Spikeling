"""Verified inventory and add-only data merge; never replace existing data.

The caller must coordinate normal application shutdown before merging. This
module does not launch a helper, replace the executable or remove merged data.
The current and legacy Recordings roots are user-owned namespaces: update
payloads may supply their root directories, but never publish their contents.
"""
from __future__ import annotations

import hashlib
import json
import os
import stat
import tempfile
import unicodedata
from pathlib import Path

from .transaction import TransactionError, _sync_directory
from .space import remaining_bytes, require_free

INVENTORY = "data-inventory.json"
MERGE_LOG = "data-merge.jsonl"
MAX_INVENTORY_BYTES = 64 * 1024**2
DATA_ROOTS = {"Recordings", "Neurons", "Stimuli"}
DATA_CHILDREN = DATA_ROOTS | {"Tutorials"}


def _kind(path):
    try:
        info = path.lstat()
    except FileNotFoundError:
        return None
    if (stat.S_ISLNK(info.st_mode) or
            getattr(info, "st_file_attributes", 0) & 0x400):
        raise TransactionError(f"Redirected data path: {path}")
    if stat.S_ISDIR(info.st_mode):
        return "directory"
    if stat.S_ISREG(info.st_mode):
        return "file"
    raise TransactionError(f"Unsupported data path: {path}")


def _digest(path, output=None):
    checksum = hashlib.sha256()
    count = 0
    with path.open("rb") as stream:
        if not stat.S_ISREG(os.fstat(stream.fileno()).st_mode):
            raise TransactionError(f"Not a regular data file: {path}")
        while chunk := stream.read(1024 * 1024):
            count += len(chunk)
            checksum.update(chunk)
            if output is not None and output.write(chunk) != len(chunk):
                raise OSError("Short data copy write")
    return {"size": count, "sha256": checksum.hexdigest()}


def _inventory(payload, binary):
    """Record every managed directory and file, including empty directories."""
    if _kind(payload) != "directory":
        raise TransactionError("Missing staged payload")
    entries = []

    def visit(path):
        kind = _kind(path)
        relative = path.relative_to(payload).as_posix()
        entry = {"path": relative, "kind": kind}
        if kind == "directory":
            entries.append(entry)
            for child in sorted(path.iterdir(), key=lambda p: p.name):
                if path == payload / "Data" and child.name not in DATA_CHILDREN:
                    raise TransactionError(f"Unexpected data entry: {child}")
                visit(child)
        elif kind == "file":
            if path.parent in (payload, payload / "Data"):
                raise TransactionError(f"Expected a managed directory: {path}")
            entries.append({**entry, **_digest(path)})
        else:
            raise TransactionError(f"Missing staged data: {path}")

    for child in sorted(payload.iterdir(), key=lambda p: p.name):
        if child.name == binary:
            continue
        if child.name not in DATA_ROOTS | {"Data"} or _kind(child) != "directory":
            raise TransactionError(f"Unexpected payload entry: {child}")
        visit(child)
    return entries


def _check_remaining_space(transaction, payload, binary, entries, *, worker_copy,
                           inventory_bytes=0):
    original = transaction.install_dir / binary
    replacement = payload / binary
    if _kind(original) != "file" or _kind(replacement) != "file":
        raise TransactionError("Missing or unsafe executable for disk-space preflight")
    required = remaining_bytes(entries, original.stat().st_size, replacement.stat().st_size,
                               worker_copy=worker_copy, inventory_bytes=inventory_bytes)
    require_free(transaction.lock_dir, required, phase="remaining update transaction",
                 entries=len(entries) + 8)


def check_worker_space(transaction, record):
    """Recheck the complete remaining budget before the worker is copied."""
    payload = _payload(transaction, record)
    entries = _verified_inventory(transaction, record, payload)
    _check_remaining_space(transaction, payload, record["plan"]["executable_name"],
                           entries, worker_copy=True)


def record_inventory(transaction, payload, binary):
    """Write immutable preparation evidence; anchor its digest in the journal."""
    if transaction.read()["state"] != "PREPARING":
        raise TransactionError("Inventory requires a preparation transaction")
    entries = _inventory(payload, binary)
    content = json.dumps(entries, ensure_ascii=True,
                         separators=(",", ":"), sort_keys=True).encode("utf-8")
    if len(content) > MAX_INVENTORY_BYTES:
        raise TransactionError("Data inventory too large")
    _check_remaining_space(transaction, payload, binary, entries, worker_copy=True,
                           inventory_bytes=len(content))
    with (transaction.lock_dir / INVENTORY).open("xb") as stream:
        stream.write(content)
        stream.flush()
        os.fsync(stream.fileno())
    _sync_directory(transaction.lock_dir)
    return hashlib.sha256(content).hexdigest()


def _payload(transaction, record):
    relative = Path(record["plan"]["payload_dir"])
    if relative.is_absolute() or ".." in relative.parts or len(relative.parts) < 3:
        raise TransactionError("Invalid staged payload path")
    if relative.parts[0] != ".spikeling_update" or not relative.parts[1].startswith("stage-"):
        raise TransactionError("Payload outside staging workspace")
    path = transaction.install_dir
    for part in relative.parts:
        path = path / part
        if _kind(path) != "directory":
            raise TransactionError("Missing or redirected staged payload")
    return path


def _verified_inventory(transaction, record, payload):
    path = transaction.lock_dir / INVENTORY
    if _kind(path) != "file" or path.stat().st_size > MAX_INVENTORY_BYTES:
        raise TransactionError("Missing or invalid data inventory")
    content = path.read_bytes()
    if hashlib.sha256(content).hexdigest() != record["plan"].get("data_inventory_sha256"):
        raise TransactionError("Data inventory digest mismatch")
    entries = json.loads(content)
    # Rebuild from the staged tree, checking exact paths, kinds and contents.
    if entries != _inventory(payload, record["plan"]["executable_name"]):
        raise TransactionError("Staged data differs from verified inventory")
    return entries


def _portable_key(name):
    return unicodedata.normalize("NFC", name).casefold()


def _recording_content(relative):
    """Recognise descendants of either managed recording root.

    Do not infer recording sets from extensions: incomplete, nested, future
    and unknown formats are just as user-owned as complete CSV/session sets.
    Only the root directory itself may be created by an update.
    """
    parts = tuple(_portable_key(part) for part in relative.parts)
    return ((len(parts) > 1 and parts[0] == "recordings") or
            (len(parts) > 2 and parts[:2] == ("data", "recordings")))


def _destination_kind(root, relative):
    """Reject redirected parents, aliases and file/directory conflicts."""
    current = root
    if _kind(current) != "directory":
        raise TransactionError("Missing installation root")
    for index, part in enumerate(relative.parts):
        names = [entry.name for entry in current.iterdir()
                 if _portable_key(entry.name) == _portable_key(part)]
        if names and names != [part]:
            raise TransactionError(f"Ambiguous existing data path: {relative}")
        current = current / part
        kind = _kind(current)
        if kind is None:
            return None
        if index < len(relative.parts) - 1 and kind != "directory":
            raise TransactionError(f"Data parent is not a directory: {current}")
    return kind


def _event(stream, entry, event):
    stream.write(json.dumps({"event": event, **entry}, ensure_ascii=True,
                            sort_keys=True) + "\n")
    stream.flush()
    os.fsync(stream.fileno())


def merge_verified_data(transaction):
    """Add only absent managed data, retaining durable per-entry recovery evidence.

    Internal API for a future shutdown-coordinated helper. Existing files are
    never replaced, even if they appear after preflight. No descendants of
    the two managed Recordings roots are published, even when absent.
    Hard-link publication
    is atomic and no-clobber; unsupported filesystems fail closed. No automatic
    deletion is attempted after a partial merge or an ambiguous interruption.
    """
    record = transaction.read()
    if record["state"] != "STAGED":
        raise TransactionError("Data merge requires a staged transaction")
    payload = _payload(transaction, record)
    entries = _verified_inventory(transaction, record, payload)
    root = transaction.install_dir
    # Detect structural conflicts on paths we may actually modify. Never
    # traverse user-owned recording contents: conflicting or redirected
    # descendants are outside the merge policy, not installation errors.
    # The recording roots themselves still undergo the normal safety checks.
    for entry in entries:
        relative = Path(entry["path"])
        if _recording_content(relative):
            continue
        kind = _destination_kind(root, relative)
        if kind is not None and kind != entry["kind"]:
            raise TransactionError(f"Data type conflict: {entry['path']}")
    _check_remaining_space(transaction, payload, record["plan"]["executable_name"],
                           entries, worker_copy=False)
    with (transaction.lock_dir / MERGE_LOG).open("x", encoding="utf-8") as log:
        _sync_directory(transaction.lock_dir)
        transaction.transition("MERGING")
        try:
            for entry in entries:
                relative = Path(entry["path"])
                if _recording_content(relative):
                    # Keep verified inventory and durable evidence of every
                    # exclusion without inspecting the destination subtree.
                    _event(log, entry, "excluded")
                    continue
                target = root / relative
                kind = _destination_kind(root, relative)
                if kind is not None:
                    if kind != entry["kind"]:
                        raise TransactionError(f"Data type conflict: {relative}")
                    _event(log, entry, "preserved")
                    continue
                _event(log, entry, "intent")
                if entry["kind"] == "directory":
                    try:
                        target.mkdir()
                    except FileExistsError:
                        if _destination_kind(root, relative) != "directory":
                            raise TransactionError(f"Data type conflict: {relative}")
                        _event(log, entry, "preserved")
                        continue
                else:
                    # Build complete verified bytes in the transaction workspace.
                    fd, name = tempfile.mkstemp(prefix="merge-", dir=transaction.lock_dir)
                    temporary = Path(name)
                    try:
                        with os.fdopen(fd, "wb") as output:
                            actual = _digest(payload / relative, output)
                            output.flush()
                            os.fsync(output.fileno())
                        if actual != {key: entry[key] for key in ("size", "sha256")}:
                            raise TransactionError(f"Staged data changed: {relative}")
                        kind = _destination_kind(root, relative)
                        if kind is not None:
                            if kind != "file":
                                raise TransactionError(f"Data type conflict: {relative}")
                            _event(log, entry, "preserved")
                            continue
                        try:
                            os.link(temporary, target)
                        except FileExistsError:
                            if _destination_kind(root, relative) != "file":
                                raise TransactionError(f"Data type conflict: {relative}")
                            _event(log, entry, "preserved")
                            continue
                    finally:
                        temporary.unlink(missing_ok=True)
                _sync_directory(target.parent)
                _event(log, entry, "added")
            transaction.transition("DATA_MERGED")
        except Exception as error:
            try:
                transaction.transition("MERGE_FAILED", error=str(error))
            except (OSError, ValueError, TransactionError):
                pass  # Keep the last durable state and per-entry log.
            raise
