"""
In-place installation of a downloaded Spikeling release.

A running executable cannot replace itself: Windows holds an exclusive lock
on it, and on POSIX the kernel keeps the original inode mapped even after an
unlink. The update is therefore applied by an external helper script that
waits for this process to exit, swaps the files, and relaunches.

Division of labour
------------------
Everything that benefits from being testable happens in Python: archive
extraction, path validation, and pruning of files that must not overwrite
user data. The generated shell script is deliberately trivial, because a bug
in it surfaces only on the user's machine, after the application has already
quit.

Safety properties
-----------------
* Archive members are validated against directory traversal before extraction.
* The previous executable is kept as ``.backup`` and restored if the new one
  is missing after the swap.
* ``Recordings``, ``Neurons`` and ``Stimuli`` are merged, never replaced: a
  file already present on disk is pruned from the payload, so a user's
  recordings survive the update.
* Installation is refused outright when the target directory is not writable,
  rather than half-applied.
"""

from __future__ import annotations

import hashlib
import os
import shutil
import stat
import subprocess
import sys
import tempfile
import unicodedata
import zipfile
import zlib
from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional

from .i18n import Message
from .service import host_platform_key, install_root, is_frozen
from .transaction import PreparationTransaction, TransactionError, VerifiedArchive, inspect_transaction
from .data_merge import record_inventory
from .space import ENTRY_ALLOWANCE
from spikeling_gui.version import __version__


STAGING_DIRNAME = ".spikeling_update"
PAYLOAD_DIRNAME = "payload"
BACKUP_SUFFIX = ".backup"

#: Directories shipped in the archive that hold user data after first launch.
#: Members already present on disk are dropped from the payload.
USER_DATA_DIRS = (
    "Data/Recordings", "Data/Neurons", "Data/Stimuli",
    "Recordings", "Neurons", "Stimuli",
)

#: Seconds the helper waits for this process to exit before giving up.
EXIT_TIMEOUT_SECONDS = 60


class InstallError(RuntimeError):
    """Raised when an update cannot be staged or launched."""


@dataclass(frozen=True)
class InstallPlan:
    """
    A staged, ready-to-apply update.

    Attributes
    ----------
    payload_dir : pathlib.Path
        Extracted tree whose contents are copied over the install root.
    install_dir : pathlib.Path
        Destination directory.
    executable_name : str
        Name of the application binary inside the payload.
    staging_dir : pathlib.Path
        Parent scratch directory, removed by the helper when it finishes.
    preserved : tuple of str
        User files that were pruned from the payload.
    """

    payload_dir: Path
    install_dir: Path
    executable_name: str
    staging_dir: Path
    preserved: tuple


def executable_name() -> str:
    """Return the application binary name for this platform."""
    return "Spikeling.exe" if host_platform_key() == "Windows" else "Spikeling"


def can_install(target: Optional[Path] = None) -> tuple[bool, Message | None]:
    """
    Report whether an in-place update is possible.

    Parameters
    ----------
    target : pathlib.Path, optional
        Directory to test; defaults to the install root.

    Returns
    -------
    (bool, Message or None)
        Whether installation may proceed, and an explanatory reason when it
        may not.
    """
    if not is_frozen():
        return False, Message("Running from source: update the working copy with git "
                              "instead of installing a release archive.")

    directory = Path(target or install_root())
    if not directory.is_dir():
        return False, Message("Install directory does not exist: {directory}", directory=directory)
    if not os.access(directory, os.W_OK | os.X_OK):
        return False, Message(
            "No write permission for {directory}. Move the application to a writable location, "
            "or download the release manually.", directory=directory,
        )
    return True, None


def _is_within(base: Path, candidate: Path) -> bool:
    """Return ``True`` when ``candidate`` resolves inside ``base``."""
    try:
        candidate.resolve().relative_to(base.resolve())
        return True
    except ValueError:
        return False


MAX_ARCHIVE_MEMBERS = 50_000
MAX_EXPANDED_BYTES = 2 * 1024**3
EXTRA_DISK_RESERVE_BYTES = 64 * 1024**2
_RESERVED_COMPONENTS = frozenset({"CON", "PRN", "AUX", "NUL", "CONIN$", "CONOUT$"} |
                                 {f"{prefix}{n}" for prefix in ("COM", "LPT")
                                  for n in "123456789¹²³"})


def _member_parts(member: zipfile.ZipInfo) -> tuple[str, ...]:
    """Validate portable names without relying on zipfile's path sanitisation."""
    name = member.orig_filename
    parts = tuple(name.rstrip("/").split("/")) if member.is_dir() else tuple(name.split("/"))
    if (name != member.filename or len(name) > 1024 or len(parts) > 32
            or "\\" in name or name.startswith("/")
            or (member.is_dir() and name.endswith("//")) or not parts):
        raise InstallError(Message("Archive contains an unsafe path and was rejected: {filename}", filename=name))
    for part in parts:
        if (part in ("", ".", "..") or len(part.encode("utf-8")) > 255
                or part.endswith((".", " "))
                or any(c in '<>:"|?*' or ord(c) < 32 or ord(c) == 127 for c in part)
                or part.split(".", 1)[0].rstrip(" .").upper() in _RESERVED_COMPONENTS):
            raise InstallError(Message("Archive contains an unsafe path and was rejected: {filename}", filename=name))
    return parts


def _preflight_members(bundle: zipfile.ZipFile, destination: Path):
    """Reject ambiguous paths, special members and excessive expansion before writes."""
    members = bundle.infolist()
    if not members or len(members) > MAX_ARCHIVE_MEMBERS:
        raise InstallError(Message("Archive member count is outside the permitted range."))
    total = sum(member.file_size for member in members)
    if total > MAX_EXPANDED_BYTES:
        raise InstallError(Message("Expanded update archive is too large."))
    if total + EXTRA_DISK_RESERVE_BYTES > shutil.disk_usage(destination.parent).free:
        raise InstallError(Message("Not enough free disk space to extract the update archive."))
    # Record implicit parent directories as well as explicitly listed entries.
    # Compare NFC/casefold keys on every platform to reject portable collisions.
    paths = {}
    explicit = set()
    validated = []
    for member in members:
        parts = _member_parts(member)
        mode = member.external_attr >> 16
        kind = stat.S_IFMT(mode) if member.create_system == 3 else 0
        expected = stat.S_IFDIR if member.is_dir() else stat.S_IFREG
        if (kind not in (0, expected) or member.flag_bits & 1
                or member.compress_type not in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED)
                or (member.is_dir() and member.file_size != 0)):
            raise InstallError(Message("Unsupported archive member: {filename}", filename=member.filename))
        for depth in range(1, len(parts) + 1):
            prefix = parts[:depth]
            key = tuple(unicodedata.normalize("NFC", part).casefold() for part in prefix)
            directory = depth < len(parts) or member.is_dir()
            previous = paths.get(key)
            if previous is not None and previous != (prefix, directory):
                raise InstallError(Message("Conflicting archive path: {filename}", filename=member.filename))
            paths[key] = (prefix, directory)
        if key in explicit:
            raise InstallError(Message("Duplicate archive member: {filename}", filename=member.filename))
        explicit.add(key)
        target = destination.joinpath(*parts)
        if not _is_within(destination, target):
            raise InstallError(Message("Archive contains an unsafe path and was rejected: {filename}",
                                       filename=member.filename))
        validated.append((member, target))
    # Include implicit directories and per-entry allocation overhead.
    if total + len(paths) * ENTRY_ALLOWANCE + EXTRA_DISK_RESERVE_BYTES > shutil.disk_usage(destination.parent).free:
        raise InstallError(Message("Not enough free disk space to extract the update archive."))
    return validated


def _safe_extract(archive: Path, destination: Path) -> None:
    """Preflight the whole ZIP, then extract only regular files and directories."""
    with zipfile.ZipFile(archive) as bundle:
        members = _preflight_members(bundle, destination)
        destination.mkdir(parents=True, exist_ok=False)
        for member, target in members:
            if member.is_dir():
                target.mkdir(parents=True, exist_ok=True)
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            # zipfile verifies CRC when the member is read to completion.
            with bundle.open(member) as source, target.open("xb") as output:
                shutil.copyfileobj(source, output, length=1024 * 1024)
            if target.stat().st_size != member.file_size:
                raise InstallError(Message("Incomplete archive member: {filename}", filename=member.filename))
            # Never restore setuid/setgid/sticky or group/world write bits.
            execute = (member.external_attr >> 16) & 0o111 if member.create_system == 3 else 0
            target.chmod(0o644 | execute)


def _collapse_single_root(directory: Path) -> Path:
    """
    Descend through a redundant top-level folder, if the archive has one.

    The release workflow produces archives whose members sit at the root on
    Windows but under a ``release/`` prefix on macOS and Linux. Collapsing
    here means the installer does not need to know which platform produced
    the archive it is applying.

    Parameters
    ----------
    directory : pathlib.Path
        Freshly extracted tree.

    Returns
    -------
    pathlib.Path
        Directory that actually holds the application files.
    """
    entries = [item for item in directory.iterdir() if item.name != "__MACOSX"]
    if len(entries) == 1 and entries[0].is_dir():
        return entries[0]
    return directory


def _prune_existing_user_data(payload: Path, install_dir: Path) -> List[str]:
    """
    Remove payload files that would overwrite existing user data.

    Parameters
    ----------
    payload : pathlib.Path
        Extracted application tree.
    install_dir : pathlib.Path
        Current installation.

    Returns
    -------
    list of str
        Relative paths that were preserved on disk.
    """
    preserved: List[str] = []

    for folder in USER_DATA_DIRS:
        source = payload / folder
        if not source.is_dir():
            continue

        for item in sorted(source.rglob("*")):
            if item.is_dir():
                continue
            relative = item.relative_to(payload)
            if (install_dir / relative).exists():
                item.unlink()
                preserved.append(str(relative))

        # Leave the directory itself when every file in it was pruned, so an
        # empty folder is still created on a first-time layout change.
        for child in sorted(source.rglob("*"), reverse=True):
            if child.is_dir() and not any(child.iterdir()):
                child.rmdir()

    return preserved


def _new_workspace(install_dir: Path, prefix: str) -> Path:
    """Allocate an attempt-owned directory without replacing existing state."""
    root = install_dir.resolve() / STAGING_DIRNAME
    # Refuse redirected workspace roots (including Windows directory junctions).
    if root.is_symlink() or root.resolve() != root:
        raise InstallError(Message("Unsafe update workspace: {directory}", directory=root))
    root.mkdir(exist_ok=True)
    return Path(tempfile.mkdtemp(prefix=prefix, dir=root))


def new_download_directory(install_dir: Optional[Path] = None) -> Path:
    """Reserve a unique download directory, separate from extraction/helper state."""
    directory = Path(install_dir or install_root()).resolve()
    permitted, reason = can_install(directory)
    if not permitted:
        raise InstallError(reason)
    return _new_workspace(directory, "download-")


def stage_update(archive: Path, install_dir: Optional[Path] = None, *,
                 prune_existing: bool = True) -> InstallPlan:
    """
    Extract and prepare a downloaded archive for installation.

    Parameters
    ----------
    archive : pathlib.Path
        Verified ``.zip`` produced by :class:`update_service.UpdateService`.
    install_dir : pathlib.Path, optional
        Destination; defaults to the install root.

    Returns
    -------
    InstallPlan
        Staged update, ready for :func:`launch_installer`.

    Raises
    ------
    InstallError
        If the destination is unwritable or the archive has no executable.
    """
    install_dir = Path(install_dir or install_root()).resolve()

    permitted, reason = can_install(install_dir)
    if not permitted:
        raise InstallError(reason)

    # Only this attempt owns this directory. The downloaded archive and any
    # previous helper/recovery state are deliberately outside its lifetime.
    staging = _new_workspace(install_dir, "stage-")
    extract_dir = staging / "extracted"

    try:
        _safe_extract(Path(archive), extract_dir)
        payload = _collapse_single_root(extract_dir)

        binary = executable_name()
        if not (payload / binary).is_file():
            raise InstallError(Message(
                "The downloaded archive does not contain {binary}; it may have "
                "been built for a different platform.", binary=binary,
            ))

        # Current portable releases contain the executable and managed data only.
        allowed = {"Data", "Recordings", "Neurons", "Stimuli"}
        for item in payload.iterdir():
            if item.name == binary:
                continue
            if item.name not in allowed or not item.is_dir():
                raise InstallError(Message("Unexpected update payload entry: {filename}", filename=item.name))
            if item.name == "Data":
                for child in item.iterdir():
                    if child.name not in {"Recordings", "Neurons", "Stimuli", "Tutorials"} or not child.is_dir():
                        raise InstallError(Message("Unexpected update payload entry: {filename}",
                                                   filename=str(child.relative_to(payload))))
        if (payload / binary).stat().st_size == 0:
            raise InstallError(Message("The update executable is empty."))
        os.chmod(payload / binary, os.stat(payload / binary).st_mode | stat.S_IEXEC
                 | stat.S_IXGRP | stat.S_IXOTH)

        # Transactional preparation retains the full verified tree. Existing
        # files are protected at merge time, not by an early snapshot.
        preserved = _prune_existing_user_data(payload, install_dir) if prune_existing else []

        return InstallPlan(
            payload_dir=payload,
            install_dir=install_dir,
            executable_name=binary,
            staging_dir=staging,
            preserved=tuple(preserved),
        )
    except Exception as error:
        # Cleanup is best effort, and must not hide the original error.
        shutil.rmtree(staging, ignore_errors=True)
        if isinstance(error, InstallError):
            raise
        if isinstance(error, (zipfile.BadZipFile, zipfile.LargeZipFile,
                              RuntimeError, NotImplementedError, zlib.error)):
            raise InstallError(Message("Could not extract update archive: {error}",
                                       error=error)) from error
        raise


def prepare_verified_update(archive: VerifiedArchive, install_dir: Optional[Path] = None):
    """Bind a verified archive to an exclusive preparation transaction.

    Nothing in the active installation is replaced. Failure retains the lock
    and journal; only the owner may explicitly abandon preparation.
    """
    directory = Path(install_dir or install_root()).resolve()
    permitted, reason = can_install(directory)
    if not permitted:
        raise InstallError(reason)
    transaction = None
    try:
        transaction = PreparationTransaction.begin(directory, archive, __version__)
        snapshot = transaction.snapshot(archive)
        plan = stage_update(snapshot, directory, prune_existing=False)
        with (plan.payload_dir / plan.executable_name).open("rb") as binary:
            checksum = hashlib.sha256()
            while chunk := binary.read(1024 * 1024):
                checksum.update(chunk)
            digest = checksum.hexdigest()
        inventory_digest = record_inventory(transaction, plan.payload_dir, plan.executable_name)
        transaction.transition("STAGED", snapshot=snapshot.name, plan={
            "staging_dir": plan.staging_dir.relative_to(directory).as_posix(),
            "payload_dir": plan.payload_dir.relative_to(directory).as_posix(),
            "executable_name": plan.executable_name, "binary_sha256": digest,
            "data_inventory_sha256": inventory_digest,
        })
        return transaction, plan
    except Exception as error:
        if transaction is not None:
            try:
                transaction.transition("FAILED", error=str(error))
            except (OSError, ValueError, TransactionError):
                # Preserve the last durable state if journal persistence fails.
                pass
        if isinstance(error, InstallError):
            raise
        raise InstallError(Message("Could not prepare update transaction: {error}", error=error)) from error


# =============================================================================
# Helper script generation
# =============================================================================

_POSIX_HELPER = """#!/bin/sh
# Applies a staged Spikeling update once the running instance has exited.
set -u

PID="$1"
PAYLOAD="$2"
INSTALL="$3"
BINARY="$4"
STAGING="$5"

waited=0
while kill -0 "$PID" 2>/dev/null; do
    sleep 0.2
    waited=$((waited + 1))
    if [ "$waited" -gt {timeout_ticks} ]; then
        exit 1
    fi
done

# Keep the old binary: if the copy below fails halfway, the application must
# still be launchable.
if [ -f "$INSTALL/$BINARY" ]; then
    mv -f "$INSTALL/$BINARY" "$INSTALL/$BINARY{backup}"
fi

cp -R "$PAYLOAD/." "$INSTALL/"

if [ ! -f "$INSTALL/$BINARY" ]; then
    mv -f "$INSTALL/$BINARY{backup}" "$INSTALL/$BINARY"
    exit 1
fi

chmod +x "$INSTALL/$BINARY"

# A download inherits the quarantine attribute, which makes Gatekeeper refuse
# an unsigned binary outright rather than offering the usual override.
if command -v xattr >/dev/null 2>&1; then
    xattr -dr com.apple.quarantine "$INSTALL" 2>/dev/null || true
fi

rm -f "$INSTALL/$BINARY{backup}"
cd "$INSTALL" && ./"$BINARY" &

sleep 2
rm -rf "$STAGING"
"""

_WINDOWS_HELPER = """@echo off
rem Applies a staged Spikeling update once the running instance has exited.
setlocal

set "PID=%~1"
set "PAYLOAD=%~2"
set "INSTALL=%~3"
set "BINARY=%~4"
set "STAGING=%~5"
set /a WAITED=0

:waitloop
tasklist /FI "PID eq %PID%" 2>nul | find "%PID%" >nul
if errorlevel 1 goto swap
timeout /t 1 /nobreak >nul
set /a WAITED+=1
if %WAITED% GTR {timeout_seconds} exit /b 1
goto waitloop

:swap
rem Windows permits renaming a locked executable but not overwriting it, so
rem the old binary is moved aside rather than replaced in place.
if exist "%INSTALL%\\%BINARY%" move /y "%INSTALL%\\%BINARY%" "%INSTALL%\\%BINARY%{backup}" >nul

xcopy "%PAYLOAD%\\*" "%INSTALL%\\" /E /I /Y >nul

if not exist "%INSTALL%\\%BINARY%" (
    move /y "%INSTALL%\\%BINARY%{backup}" "%INSTALL%\\%BINARY%" >nul
    exit /b 1
)

del /q "%INSTALL%\\%BINARY%{backup}" 2>nul

cd /d "%INSTALL%"
start "" "%INSTALL%\\%BINARY%"

timeout /t 2 /nobreak >nul
rmdir /s /q "%STAGING%" 2>nul
"""


def _write_helper(plan: InstallPlan) -> Path:
    """Write the platform helper script and return its path."""
    windows = host_platform_key() == "Windows"
    name = "apply_update.cmd" if windows else "apply_update.sh"
    path = plan.staging_dir / name

    template = _WINDOWS_HELPER if windows else _POSIX_HELPER
    body = template.format(
        backup=BACKUP_SUFFIX,
        timeout_seconds=EXIT_TIMEOUT_SECONDS,
        timeout_ticks=EXIT_TIMEOUT_SECONDS * 5,
    )

    path.write_text(body, encoding="utf-8", newline="\r\n" if windows else "\n")
    if not windows:
        path.chmod(0o755)
    return path


def launch_installer(plan: InstallPlan) -> None:
    """Fail closed until the transactional replacement helper is qualified."""
    raise InstallError(Message("Automatic installation is temporarily disabled. Install releases manually."))


def cleanup_staging(install_dir: Optional[Path] = None) -> None:
    """Inspect recovery state at startup without deleting or resuming anything."""
    if not is_frozen():
        return
    recovery = inspect_transaction(Path(install_dir or install_root()))
    if recovery.state != "NONE":
        print(f"Update recovery: {recovery.state}; workspace retained.")
