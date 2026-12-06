"""Shared, recoverable publication of synchronous recording file sets.

Each file replacement is atomic, not the entire set. Roll back ordinary
publication failures and retain the staging directory if rollback fails.
A process/power loss may leave a staging directory requiring manual review.
"""

from contextlib import contextmanager
from dataclasses import dataclass
import json
import os
from pathlib import Path
import shutil
import stat
from tempfile import mkdtemp


class PublicationRolledBack(OSError):
    """Publication failed, but all completed replacements were reversed."""


class PublicationRecoveryRequired(OSError):
    """Publication failed and recovery artifacts must not be deleted."""


def file_identity(path):
    try:
        info = Path(path).lstat()
    except FileNotFoundError:
        return None
    if (not stat.S_ISREG(info.st_mode)
            or getattr(info, "st_file_attributes", 0) & 0x400):
        raise OSError(f"Not a regular recording file: {path}")
    return (info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns)


def target_identities(paths):
    return tuple(file_identity(path) for path in paths)


@dataclass(frozen=True)
class RecordingDestination:
    """An exact, user-approved output set and its pre-confirmation identities."""

    path: Path
    outputs: tuple
    expected: tuple

    @classmethod
    def capture(cls, path, sidecar_suffixes=()):
        path = Path(path).absolute()
        outputs = (path, *(path.with_name(path.stem + suffix) for suffix in sidecar_suffixes))
        return cls(path, outputs, target_identities(outputs))

    def verify(self, outputs=None):
        if outputs is not None and tuple(Path(p).absolute() for p in outputs) != self.outputs:
            raise ValueError("Recording destination does not match the approved file set.")
        if target_identities(self.outputs) != self.expected:
            raise FileExistsError("Destination changed since confirmation. Confirm again or choose a different filename.")
        return self.expected


def confirm_destination(path, sidecar_suffixes, confirm):
    """Snapshot before showing a modal dialog; reject changes during it."""
    destination = RecordingDestination.capture(path, sidecar_suffixes)
    existing = [p.name for p, identity in zip(destination.outputs, destination.expected)
                if identity is not None]
    if existing and not confirm(existing):
        return None
    destination.verify()
    return destination


@contextmanager
def recording_stage(parent):
    stage = Path(mkdtemp(prefix=".spikeling-recording-", dir=parent))
    preserve = False
    try:
        yield stage
    except PublicationRecoveryRequired:
        preserve = True
        raise
    finally:
        if not preserve:
            shutil.rmtree(stage, ignore_errors=True)


def _sync(path):
    with path.open("r+b") as handle:
        os.fsync(handle.fileno())


def _publish_new(source, destination):
    # Windows rename is no-replace. POSIX rename would overwrite, so use a
    # same-filesystem hard link instead. No unsafe fallback on other filesystems.
    if os.name == "nt":
        os.rename(source, destination)
    else:
        os.link(source, destination)


def publish_recording(stage, files, *, expected=None):
    """Publish staged files in order, metadata last; preserve originals on error.

    Call inside recording_stage. Expected identities may be captured at user
    confirmation; otherwise capture at publication start. Concurrent writers
    to existing files are not fully excluded by these optimistic checks.
    """
    stage = Path(stage)
    files = tuple((Path(src), Path(dst)) for src, dst in files)
    destinations = tuple(dst for _, dst in files)
    if (not files or len({p.name.casefold() for p in destinations}) != len(files)
            or len({src for src, _ in files}) != len(files)
            or any(src.parent != stage or dst.parent != stage.parent
                   for src, dst in files)):
        raise ValueError("Invalid recording publication plan")
    actual = target_identities(destinations)
    if expected is not None and actual != tuple(expected):
        raise FileExistsError("Destination changed since confirmation. Use a different filename.")
    expected = actual
    staged_ids = target_identities(src for src, _ in files)
    if any(identity is None for identity in staged_ids):
        raise FileNotFoundError("Staged recording file missing")
    for src, _ in files:
        _sync(src)
    # Private backup namespace avoids collisions with user-selected filenames.
    backups = stage / "previous"
    backups.mkdir()
    for i, (_, dst) in enumerate(files):
        if expected[i] is not None:
            backup = backups / str(i)
            shutil.copy2(dst, backup)
            _sync(backup)
    # Keep a mapping with the backups for manual recovery if interrupted.
    manifest = stage / "publication.json"
    # Staged filenames are fixed by callers, not the user-selected names.
    manifest.write_text(json.dumps({"files": [
        {"staged": src.name, "destination": dst.name,
         "backup": f"previous/{i}" if expected[i] is not None else None}
        for i, (src, dst) in enumerate(files)]}, indent=2), encoding="utf-8")
    _sync(manifest)
    if target_identities(destinations) != expected:
        raise FileExistsError("Destination changed during recording preparation.")
    published = []
    try:
        for i, (src, dst) in enumerate(files):
            if file_identity(dst) != expected[i] or file_identity(src) != staged_ids[i]:
                raise FileExistsError("Recording file changed during publication.")
            if expected[i] is None:
                _publish_new(src, dst)
            else:
                os.replace(src, dst)
            published.append(i)
    except BaseException as error:
        failures = []
        restored = list(expected)
        for i in reversed(published):
            _, dst = files[i]
            try:
                if file_identity(dst) != staged_ids[i]:
                    raise OSError(f"Published destination changed: {dst}")
                if expected[i] is None:
                    dst.unlink()
                else:
                    # Keep backup bytes even if restoration fails.
                    restore = backups / f"restore-{i}"
                    shutil.copy2(backups / str(i), restore)
                    _sync(restore)
                    os.replace(restore, dst)
                restored[i] = file_identity(dst)
            except BaseException as rollback_error:
                failures.append(str(rollback_error))
        if failures:
            raise PublicationRecoveryRequired(
                f"Recording publication and rollback failed. Recovery files are in {stage}. "
                f"Save to a different filename. {'; '.join(failures)}"
            ) from error
        if published and isinstance(error, Exception):
            rolled_back = PublicationRolledBack(str(error))
            rolled_back.restored_identities = tuple(restored)
            raise rolled_back from error
        raise
