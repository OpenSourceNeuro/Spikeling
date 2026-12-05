"""
Release discovery and download for the Spikeling GUI.

Queries the GitHub REST API for published releases, selects the asset
matching the host platform, and downloads it with progress reporting and
SHA-256 verification.

Networking uses :mod:`PySide6.QtNetwork` rather than ``urllib`` in a worker
thread: it is already a dependency, it is non-blocking on the Qt event loop
by construction, and it avoids the certificate-store differences between
CPython's ``ssl`` module on the three platforms.

Build requirement
-----------------
Qt resolves TLS through a plugin (``plugins/tls``). PyInstaller specs that
collect only ``platforms`` and ``imageformats`` produce a binary where every
HTTPS request fails with ``UnknownNetworkError`` and no further diagnostic.
See the spec changes shipped alongside this module.
"""

from __future__ import annotations

import hashlib
import platform
import re
import sys
import tempfile
from enum import Enum, auto
from pathlib import Path
from typing import Optional

from PySide6.QtCore import QByteArray, QObject, QUrl, Signal
from PySide6.QtNetwork import QNetworkAccessManager, QNetworkReply, QNetworkRequest

from spikeling_gui.paths import application_directory
from spikeling_gui.version import GITHUB_OWNER, GITHUB_REPO, __version__
from .i18n import Message
from .releases import (ReleaseAsset, ReleaseInfo, is_newer, parse_version,
                       release_from_payload as _parse_release, select_release)
from .transaction import TransactionError, VerifiedArchive
from .space import require_free

import json


API_ROOT = "https://api.github.com"
USER_AGENT = f"Spikeling-GUI/{__version__.lstrip('v')}"

#: GitHub rejects unauthenticated API calls without a User-Agent, and serves
#: a stable schema only when the version media type is requested explicitly.
API_HEADERS = {
    b"User-Agent": USER_AGENT.encode(),
    b"Accept": b"application/vnd.github+json",
    b"X-GitHub-Api-Version": b"2022-11-28",
}

MAX_RELEASE_LIST_BYTES = 4 * 1024 * 1024
MAX_CHECKSUM_MANIFEST_BYTES = 1024 * 1024
# Keep the transfer within the signed 32-bit Qt progress signal range.
MAX_ARCHIVE_DOWNLOAD_BYTES = 2**31 - 1
DOWNLOAD_READ_BYTES = 64 * 1024


def _manifest_digest(data: bytes, wanted: str) -> str:
    """Require a unique exact basename and a valid GNU-style SHA-256 entry."""
    if len(data) > MAX_CHECKSUM_MANIFEST_BYTES:
        raise ValueError("Checksum manifest is too large")
    entries = {}
    seen = set()
    for line in data.decode("utf-8").splitlines():
        if not line.strip():
            continue
        match = re.fullmatch(r"([0-9a-fA-F]{64})[ \t]+\*?([A-Za-z0-9][A-Za-z0-9._-]*)", line)
        if match is None:
            raise ValueError("Invalid checksum manifest entry")
        digest, name = match.groups()
        key = name.casefold()
        if key in seen:
            raise ValueError("Duplicate checksum manifest entry")
        seen.add(key)
        entries[name] = digest.lower()
    if wanted not in entries:
        raise ValueError("Archive is missing from checksum manifest")
    return entries[wanted]

TRANSFER_TIMEOUT_MS = 60_000  # Inactivity timeout, not a total download deadline.
RESERVED_ASSET_STEMS = frozenset({"CON", "PRN", "AUX", "NUL"} |
                                 {f"{prefix}{i}" for prefix in ("COM", "LPT")
                                  for i in range(1, 10)})


# =============================================================================
# Release model
# =============================================================================

def host_platform_key() -> str:
    """Return ``'Windows'``, ``'Darwin'`` or ``'Linux'`` for this host."""
    return platform.system()


def is_frozen() -> bool:
    """Return ``True`` when running from a PyInstaller bundle."""
    return bool(getattr(sys, "frozen", False))


def install_root() -> Path:
    """Return the executable directory or the source GUI directory."""
    return application_directory()


def release_from_payload(payload: dict) -> ReleaseInfo:
    """Build release metadata using the current runtime's compatibility policy."""
    return _parse_release(payload, host_platform_key(), platform.machine(),
                          64 if sys.maxsize > 2**32 else 32,
                          archive_limit=MAX_ARCHIVE_DOWNLOAD_BYTES,
                          manifest_limit=MAX_CHECKSUM_MANIFEST_BYTES)


# =============================================================================
# Service
# =============================================================================

class UpdateStage(Enum):
    """Lifecycle of an update operation, for status reporting."""

    IDLE = auto()
    CHECKING = auto()
    DOWNLOADING = auto()
    VERIFYING = auto()
    READY = auto()
    FAILED = auto()


class UpdateService(QObject):
    """
    Query GitHub for releases and download the archive for this platform.

    Parameters
    ----------
    owner, repo : str, optional
        Repository to query; defaults to the values in :mod:`version`.
    parent : PySide6.QtCore.QObject, optional
        Qt parent.

    Attributes
    ----------
    checkFinished : Signal(object)
        Emitted with the newest :class:`ReleaseInfo`, or ``None`` when the
        repository publishes nothing usable.
    checkFailed : Signal(object)
        Emitted with a user-facing reason when the query fails.
    downloadProgress : Signal(int, int)
        ``(received, total)`` in bytes; ``total`` is ``-1`` while unknown.
    downloadFinished : Signal(str)
        Emitted with the path of the verified archive.
    downloadFailed : Signal(object)
        Emitted with a user-facing reason when the download fails.
    stageChanged : Signal(object)
        Emitted on every :class:`UpdateStage` transition.
    """

    checkFinished = Signal(object)
    checkFailed = Signal(object)
    downloadProgress = Signal(int, int)
    downloadFinished = Signal(str)
    downloadFailed = Signal(object)
    stageChanged = Signal(object)

    def __init__(self, owner: str = GITHUB_OWNER, repo: str = GITHUB_REPO,
                 parent: Optional[QObject] = None) -> None:
        super().__init__(parent)
        self._owner = owner
        self._repo = repo
        self._network = QNetworkAccessManager(self)
        self._stage = UpdateStage.IDLE

        self._reply: Optional[QNetworkReply] = None
        self._destination: Optional[Path] = None
        self._partial_path: Optional[Path] = None
        self._handle = None
        self._digest = None
        self._expected_sha256: Optional[str] = None
        self._manifest_data = bytearray()
        self._release_data = bytearray()
        self._archive_received = 0
        self._pending_release: Optional[ReleaseInfo] = None
        self._verified_archive: Optional[VerifiedArchive] = None

    # ------------------------------------------------------------------
    # State
    # ------------------------------------------------------------------

    @property
    def stage(self) -> UpdateStage:
        """Current lifecycle stage."""
        return self._stage

    @property
    def verified_archive(self) -> Optional[VerifiedArchive]:
        """Metadata for the current completed, digest-verified download."""
        return self._verified_archive if self.stage is UpdateStage.READY else None

    @property
    def busy(self) -> bool:
        """Whether a request is in flight."""
        return self._stage in (UpdateStage.CHECKING, UpdateStage.DOWNLOADING,
                               UpdateStage.VERIFYING)

    def _set_stage(self, stage: UpdateStage) -> None:
        if stage is not self._stage:
            self._stage = stage
            self.stageChanged.emit(stage)

    def _request(self, url: str) -> QNetworkRequest:
        """Build a request carrying the mandatory GitHub headers."""
        request = QNetworkRequest(QUrl(url))
        for header, value in API_HEADERS.items():
            request.setRawHeader(QByteArray(header), QByteArray(value))
        request.setAttribute(QNetworkRequest.RedirectPolicyAttribute,
                             QNetworkRequest.NoLessSafeRedirectPolicy)
        request.setTransferTimeout(TRANSFER_TIMEOUT_MS)
        return request

    # ------------------------------------------------------------------
    # Release query
    # ------------------------------------------------------------------

    def check_for_updates(self, include_prereleases: bool = False) -> None:
        """
        Fetch the release list and report the newest usable entry.

        Parameters
        ----------
        include_prereleases : bool, optional
            Consider releases GitHub flagged as pre-release. The full list
            endpoint is used rather than ``/releases/latest`` because the
            latter omits pre-releases unconditionally and also omits any
            release not marked *latest*, which a pre-release never is.
        """
        if self.busy:
            return

        url = f"{API_ROOT}/repos/{self._owner}/{self._repo}/releases?per_page=30"
        self._release_data.clear()
        reply = self._network.get(self._request(url))
        self._reply = reply
        reply.setReadBufferSize(DOWNLOAD_READ_BYTES)
        reply.readyRead.connect(lambda: self._on_release_chunk(reply))
        reply.finished.connect(lambda: self._on_check_finished(reply, include_prereleases))
        self._set_stage(UpdateStage.CHECKING)

    def _on_release_chunk(self, reply: QNetworkReply) -> None:
        """Bound the release-list body before reading or storing surplus bytes."""
        if reply is not self._reply:
            return
        while reply.bytesAvailable() > 0:
            remaining = MAX_RELEASE_LIST_BYTES - len(self._release_data)
            if reply.bytesAvailable() > remaining:
                self._fail_check(Message("Malformed response from GitHub: {error}",
                                         error="Release list exceeds size limit"))
                return
            chunk = bytes(reply.read(min(DOWNLOAD_READ_BYTES, remaining)))
            if not chunk or len(chunk) > remaining:
                self._fail_check(Message("Malformed response from GitHub: {error}",
                                         error="Invalid response read"))
                return
            self._release_data.extend(chunk)

    def _fail_check(self, reason: Message) -> None:
        self._abort_reply()
        self._release_data.clear()
        self._set_stage(UpdateStage.FAILED)
        self.checkFailed.emit(reason)

    def _on_check_finished(self, reply: QNetworkReply, include_prereleases: bool) -> None:
        """Parse the bounded release list and emit the newest candidate."""
        if reply is not self._reply:
            return
        if reply.error() != QNetworkReply.NoError:
            reason = self._describe_error(reply)
            self._finish_reply(reply)
            self._fail_check(reason)
            return

        self._on_release_chunk(reply)
        if not self._finish_reply(reply):
            return
        data = bytes(self._release_data)
        self._release_data.clear()
        try:
            payload = json.loads(data.decode("utf-8"))
        except (ValueError, RecursionError) as error:
            self._fail_check(Message("Malformed response from GitHub: {error}", error=error))
            return

        if not isinstance(payload, list):
            self._set_stage(UpdateStage.FAILED)
            self.checkFailed.emit(Message("Unexpected response from GitHub."))
            return

        try:
            release = select_release(
                payload, include_prereleases, host_platform_key(), platform.machine(),
                64 if sys.maxsize > 2**32 else 32,
                archive_limit=MAX_ARCHIVE_DOWNLOAD_BYTES,
                manifest_limit=MAX_CHECKSUM_MANIFEST_BYTES,
            )
        except ValueError as error:
            self._set_stage(UpdateStage.FAILED)
            self.checkFailed.emit(Message("Malformed response from GitHub: {error}", error=error))
            return

        self._set_stage(UpdateStage.IDLE)
        self.checkFinished.emit(release)

    @staticmethod
    def _describe_error(reply: QNetworkReply) -> Message:
        """Turn a Qt network failure into an actionable message."""
        status = reply.attribute(QNetworkRequest.HttpStatusCodeAttribute)

        if status == 403:
            return Message("GitHub rate limit reached for this network. "
                    "Try again in an hour, or open the releases page manually.")
        if status == 404:
            return Message("Repository or release not found. Check the configured repository.")
        if reply.error() in (QNetworkReply.HostNotFoundError,
                             QNetworkReply.UnknownNetworkError,
                             QNetworkReply.NetworkSessionFailedError):
            return Message("Could not reach github.com. Check the network connection, "
                    "or a proxy if this machine sits behind one.")
        if reply.error() in (QNetworkReply.SslHandshakeFailedError,
                             QNetworkReply.UnknownServerError):
            return Message("Secure connection failed. This build may be missing its Qt "
                    "TLS plugin; please report it with your platform.")
        detail = reply.errorString()
        if detail:
            return Message("Network error: {error}", error=detail)
        return Message("Unknown network error.")

    # ------------------------------------------------------------------
    # Download
    # ------------------------------------------------------------------

    def download(self, release: ReleaseInfo, destination_dir: Path) -> None:
        """
        Download the platform archive only after obtaining its published SHA-256.

        The checksum manifest is fetched first when the release publishes
        one, so a truncated or tampered archive is rejected before anything
        is written over an installed application.

        Parameters
        ----------
        release : ReleaseInfo
            Release to fetch; must carry a platform asset.
        destination_dir : pathlib.Path
            Directory the archive is written into; created if absent.
        """
        if self.busy or release.asset is None:
            return

        self._verified_archive = None
        name = release.asset.name
        # The release workflow publishes simple, portable ZIP basenames.
        # Reject paths, Windows device names and alternate data streams.
        if (not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*\.zip", name, re.IGNORECASE)
                or name.split(".", 1)[0].upper() in RESERVED_ASSET_STEMS):
            self._fail_download(Message("Unsafe release archive name: {name}", name=name))
            return

        if release.checksums is None:
            self._fail_download(Message("No checksum manifest is published. Install this release manually."))
            return
        if (type(release.asset.size) is not int
                or not 0 < release.asset.size <= MAX_ARCHIVE_DOWNLOAD_BYTES):
            self._fail_download(Message("Could not complete the download: {error}",
                                        error="Invalid or unsupported archive size"))
            return
        if (type(release.checksums.size) is not int
                or not 0 <= release.checksums.size <= MAX_CHECKSUM_MANIFEST_BYTES):
            self._fail_download(Message("Checksum manifest is too large."))
            return

        try:
            destination_dir = Path(destination_dir)
            destination_dir.mkdir(parents=True, exist_ok=True)
            destination = destination_dir / name
            if destination.exists() or destination.is_symlink():
                raise FileExistsError(destination)
            require_free(destination_dir, release.asset.size, phase="archive download", entries=1)
        except OSError as error:
            self._fail_download(Message("Cannot write to {directory}: {error}",
                                        directory=destination_dir, error=error))
            return

        self._pending_release = release
        self._destination = destination
        self._expected_sha256 = None
        self._manifest_data.clear()
        self._archive_received = 0

        reply = self._network.get(self._request(release.checksums.url))
        self._reply = reply
        reply.setReadBufferSize(DOWNLOAD_READ_BYTES)
        reply.readyRead.connect(lambda: self._on_checksum_chunk(reply))
        reply.finished.connect(lambda: self._on_checksums_fetched(reply))
        self._set_stage(UpdateStage.VERIFYING)

    def _on_checksum_chunk(self, reply: QNetworkReply) -> None:
        """Drain the manifest incrementally, before allocating oversized data."""
        if reply is not self._reply:
            return
        while reply.bytesAvailable() > 0:
            remaining = MAX_CHECKSUM_MANIFEST_BYTES - len(self._manifest_data)
            if reply.bytesAvailable() > remaining:
                self._fail_download(Message("Checksum manifest is too large."))
                return
            chunk = bytes(reply.read(min(DOWNLOAD_READ_BYTES, remaining)))
            if not chunk or len(chunk) > remaining:
                self._fail_download(Message("Invalid checksum manifest: {error}",
                                            error="Invalid response read"))
                return
            self._manifest_data.extend(chunk)

    def _on_checksums_fetched(self, reply: QNetworkReply) -> None:
        """Reject missing, malformed or unavailable integrity information."""
        if reply is not self._reply:
            return
        if reply.error() != QNetworkReply.NoError:
            reason = self._describe_error(reply)
            self._finish_reply(reply)
            self._fail_download(Message("Could not retrieve checksum manifest: {error}",
                                        error=reason))
            return
        self._on_checksum_chunk(reply)
        if not self._finish_reply(reply):
            return
        release = self._pending_release
        if release is None or release.asset is None:
            self._fail_download(Message("Download completed with no destination recorded."))
            return
        try:
            self._expected_sha256 = _manifest_digest(bytes(self._manifest_data), release.asset.name)
        except (ValueError, UnicodeError) as error:
            self._fail_download(Message("Invalid checksum manifest: {error}", error=error))
            return
        self._manifest_data.clear()
        self._start_asset_download()

    def _start_asset_download(self) -> None:
        """Stream into a private partial file, never the final archive name."""
        release = self._pending_release
        if release is None or release.asset is None or self._destination is None:
            return
        if self._expected_sha256 is None:
            self._fail_download(Message("No verified checksum is available for this archive."))
            return

        try:
            require_free(self._destination.parent, release.asset.size,
                         phase="archive download", entries=1)
            self._handle = tempfile.NamedTemporaryFile(
                mode="wb", prefix=".download-", suffix=".part",
                dir=self._destination.parent, delete=False,
            )
            self._partial_path = Path(self._handle.name)
        except OSError as error:
            self._fail_download(Message("Cannot write to {directory}: {error}",
                                        directory=self._destination.parent, error=error))
            return

        self._digest = hashlib.sha256()
        self._archive_received = 0
        reply = self._network.get(self._request(release.asset.url))
        self._reply = reply
        reply.setReadBufferSize(DOWNLOAD_READ_BYTES)
        reply.readyRead.connect(lambda: self._on_chunk(reply))
        reply.downloadProgress.connect(lambda received, total: self._on_download_progress(
            reply, received, total))
        reply.finished.connect(lambda: self._on_download_finished(reply))
        self._set_stage(UpdateStage.DOWNLOADING)

    def _on_download_progress(self, reply, received, total):
        release = self._pending_release
        if reply is self._reply and release is not None and release.asset is not None:
            # Untrusted HTTP totals must not overflow Qt's signed int signal.
            # Published asset size is already validated before starting the transfer.
            expected = release.asset.size
            self.downloadProgress.emit(max(0, min(received, expected)), expected)

    def _on_chunk(self, reply: QNetworkReply) -> None:
        """Append received bytes; a stale callback cannot write a new transfer."""
        if reply is not self._reply or self._handle is None:
            return
        try:
            release = self._pending_release
            if release is None or release.asset is None:
                raise OSError("Missing archive size")
            while reply.bytesAvailable() > 0:
                remaining = release.asset.size - self._archive_received
                if reply.bytesAvailable() > remaining:
                    self._fail_download(Message("Could not complete the download: {error}",
                                                error="Archive exceeds published size"))
                    return
                chunk = bytes(reply.read(min(DOWNLOAD_READ_BYTES, remaining)))
                if not chunk or len(chunk) > remaining:
                    raise OSError("Invalid response read")
                if self._handle.write(chunk) != len(chunk):
                    raise OSError("Short write")
                self._digest.update(chunk)
                self._archive_received += len(chunk)
        except OSError as error:
            self._fail_download(Message("Could not write the download: {error}", error=error))

    def _on_download_finished(self, reply: QNetworkReply) -> None:
        """Drain the last bytes, verify and publish only a completed archive."""
        if reply is not self._reply:
            return
        if reply.error() != QNetworkReply.NoError:
            reason = self._describe_error(reply)
            self._finish_reply(reply)
            self._fail_download(reason)
            return

        # finished may be emitted with bytes still waiting in the reply.
        self._on_chunk(reply)
        if not self._finish_reply(reply):  # A disk error already failed the operation.
            return

        path, partial, release = self._destination, self._partial_path, self._pending_release
        if path is None or partial is None or release is None or self._handle is None:
            self._fail_download(Message("Download completed with no destination recorded."))
            return
        try:
            self._handle.close()  # Flush buffered data before checking size/publishing.
            self._handle = None
            actual = self._digest.hexdigest()
            if actual != self._expected_sha256:
                self._fail_download(Message(
                    "Checksum mismatch: the download is corrupt and was discarded."))
                return
            expected_size = release.asset.size
            actual_size = partial.stat().st_size
            if actual_size != expected_size or self._archive_received != expected_size:
                self._fail_download(Message("Download is incomplete and was discarded."))
                return
            # Same-directory rename in this attempt's private workspace.
            # Never replace an already existing completed archive.
            if path.exists() or path.is_symlink():
                raise FileExistsError(path)
            verified = VerifiedArchive(path, actual, actual_size, release.tag)
            partial.rename(path)
        except (OSError, TransactionError) as error:
            self._fail_download(Message("Could not complete the download: {error}", error=error))
            return

        self._clear_download_state()
        self._verified_archive = verified
        self._set_stage(UpdateStage.READY)
        self.downloadFinished.emit(str(path))

    def _finish_reply(self, reply: QNetworkReply) -> bool:
        """Retire the current reply; ignore callbacks from cancelled requests."""
        if reply is not self._reply:
            return False
        self._reply = None
        reply.deleteLater()
        return True

    def _abort_reply(self) -> None:
        reply, self._reply = self._reply, None
        if reply is not None:
            # abort() can emit finished synchronously; invalidate first.
            reply.abort()
            reply.deleteLater()

    def _clear_download_state(self) -> None:
        self._handle = None
        self._partial_path = None
        self._destination = None
        self._digest = None
        self._expected_sha256 = None
        self._pending_release = None
        self._manifest_data.clear()
        self._archive_received = 0

    def _discard_partial(self) -> str:
        """Clean only this attempt's partial file and report cleanup failures."""
        errors = []
        if self._handle is not None:
            try:
                self._handle.close()
            except OSError as error:
                errors.append(str(error))
        if self._partial_path is not None:
            try:
                self._partial_path.unlink(missing_ok=True)
            except OSError as error:
                errors.append(f"{self._partial_path}: {error}")
        self._clear_download_state()
        return "; ".join(errors)

    def _fail_download(self, reason: Message) -> None:
        """Abandon the attempt without deleting an existing completed archive."""
        self._abort_reply()
        cleanup_error = self._discard_partial()
        if cleanup_error:
            reason = Message("{reason} Partial download cleanup failed: {error}",
                             reason=reason, error=cleanup_error)
        self._set_stage(UpdateStage.FAILED)
        self.downloadFailed.emit(reason)

    def cancel(self) -> None:
        """Cancel check, manifest or archive requests without removing a ready ZIP."""
        self._verified_archive = None
        self._abort_reply()
        self._release_data.clear()
        cleanup_error = self._discard_partial()
        if cleanup_error:
            self._set_stage(UpdateStage.FAILED)
            self.downloadFailed.emit(Message("Partial download cleanup failed: {error}",
                                             error=cleanup_error))
            return
        self._set_stage(UpdateStage.IDLE)
