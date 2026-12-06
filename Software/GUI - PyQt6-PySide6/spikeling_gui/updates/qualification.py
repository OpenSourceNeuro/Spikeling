"""Scoped qualification and controlled production installation policy."""
from __future__ import annotations

import os
import re
import sys
from pathlib import Path
import time

from . import worker, shutdown
from .transaction import TransactionError
from .releases import matches_archive

DIRECTORY_ENV = "SPIKELING_UPDATE_QUALIFY_DIR"
TAG_ENV = "SPIKELING_UPDATE_QUALIFY_TAG"
READY_TIMEOUT = 90
# Enabled after recurring frozen updates, release CI and scoped HTTPS qualification.
# The production path remains restricted to native Windows x86-64 stable releases.
PRODUCTION_INSTALLATION_ENABLED = True
_STABLE_TAG = re.compile(r"v(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)")


def qualification_enabled(directory, tag, *, environ=None):
    env = os.environ if environ is None else environ
    selected = env.get(DIRECTORY_ENV)
    if not selected or not tag or env.get(TAG_ENV) != tag:
        return False
    try:
        path = Path(selected)
        return path.is_absolute() and path.resolve() == Path(directory).resolve()
    except (OSError, ValueError, RuntimeError):
        return False


def _native_windows_x64():
    """Reject emulation, 32-bit processes and unknown native architectures."""
    if sys.platform != "win32" or sys.maxsize <= 2**32:
        return False
    try:
        import ctypes
        from ctypes import wintypes

        kernel = ctypes.WinDLL("kernel32", use_last_error=True)
        current = kernel.GetCurrentProcess
        current.argtypes = []
        current.restype = wintypes.HANDLE
        query = kernel.IsWow64Process2
        query.argtypes = [wintypes.HANDLE, ctypes.POINTER(ctypes.c_ushort),
                          ctypes.POINTER(ctypes.c_ushort)]
        query.restype = wintypes.BOOL
        process, native = ctypes.c_ushort(), ctypes.c_ushort()
        return bool(query(current(), ctypes.byref(process), ctypes.byref(native))
                    and process.value == 0 and native.value == 0x8664)
    except (AttributeError, OSError, TypeError, ValueError):
        return False


def installation_enabled(directory, release, *, environ=None):
    """Production remains opt-in at build time; scoped tests stay separate."""
    if not getattr(sys, "frozen", False):
        return False
    env = os.environ if environ is None else environ
    # An explicitly scoped test must never fall back to production permission.
    if DIRECTORY_ENV in env or TAG_ENV in env:
        return qualification_enabled(directory, release.tag, environ=env)
    if not PRODUCTION_INSTALLATION_ENABLED or not _native_windows_x64():
        return False
    try:
        if (Path(sys.executable).name != "Spikeling.exe"
                or Path(sys.executable).resolve().parent != Path(directory).resolve()):
            return False
        return bool(not release.prerelease and _STABLE_TAG.fullmatch(release.tag)
                    and release.is_newer_than_running and release.checksums is not None
                    and release.asset is not None
                    and matches_archive(release.asset.name, release.tag, "Windows", "amd64", 64))
    except (OSError, ValueError, RuntimeError, TypeError):
        return False


class Handoff:
    """Poll without pumping nested GUI events; authorise only via normal close."""

    def __init__(self, transaction, process, token, *, clock=time.monotonic):
        self.transaction = transaction
        self.process = process
        self.token = token
        self.clock = clock
        self.deadline = clock() + READY_TIMEOUT
        self.finished = False

    def poll(self, window, app):
        if self.finished:
            raise TransactionError("Update handoff has already finished")
        try:
            if self.process.poll() is not None:
                raise TransactionError("Update worker exited before shutdown")
            if not window.isVisible():
                raise TransactionError("Main window closed before update authorisation")
            if self.clock() >= self.deadline:
                raise TransactionError("Update worker readiness timed out")
            marker = self.transaction.lock_dir / worker.WORKER_DIR / "ready.json"
            if not marker.exists() and not marker.is_symlink():
                return False
            # Consume this handoff before any modal recording dialog can re-enter.
            self.finished = True
            shutdown.request_update_shutdown(window, self.transaction, self.process,
                                             self.token, app)
            return True
        except Exception:
            self.finished = True
            raise
