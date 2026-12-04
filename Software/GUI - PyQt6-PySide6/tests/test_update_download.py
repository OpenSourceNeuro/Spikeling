"""Deterministic update download lifecycle tests; no live network or installation."""
import hashlib
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from PySide6.QtWidgets import QApplication
from PySide6.QtNetwork import QNetworkReply
from spikeling_gui.updates import service as module


class Event:
    def __init__(self):
        self.callbacks = []

    def connect(self, callback):
        self.callbacks.append(callback)

    def emit(self, *args):
        for callback in list(self.callbacks):
            callback(*args)


class Reply:
    def __init__(self):
        self.readyRead, self.finished, self.downloadProgress = Event(), Event(), Event()
        self.buffer = b""
        self.code = QNetworkReply.NetworkError.NoError
        self.aborted = False
        self.deleted = False

    def readAll(self):
        data, self.buffer = self.buffer, b""
        return SimpleNamespace(data=lambda: data)

    def error(self):
        return self.code

    def attribute(self, key):
        return None

    def errorString(self):
        return "test network error"

    def deleteLater(self):
        self.deleted = True

    def abort(self):
        self.aborted = True
        self.code = QNetworkReply.NetworkError.OperationCanceledError
        self.finished.emit()  # Also exercise a synchronous abort callback.

    def chunk(self, data):
        self.buffer += data
        self.readyRead.emit()

    def complete(self, data=b"", error=None):
        self.buffer += data
        if error is not None:
            self.code = error
        self.finished.emit()


class Network:
    def __init__(self):
        self.replies = []
        self.requests = []

    def get(self, request):
        reply = Reply()
        self.requests.append(request)
        self.replies.append(reply)
        return reply


@pytest.fixture
def client():
    app = QApplication.instance() or QApplication([])
    service = module.UpdateService()
    network = Network()
    service._network = network
    ready, failed, checked, check_failed, progress = (Mock() for _ in range(5))
    service.downloadFinished.connect(ready)
    service.downloadFailed.connect(failed)
    service.checkFinished.connect(checked)
    service.checkFailed.connect(check_failed)
    service.downloadProgress.connect(progress)
    yield SimpleNamespace(service=service, network=network, ready=ready, failed=failed,
                          checked=checked, check_failed=check_failed, progress=progress)
    service.cancel()


def release(data=b"abcdef", *, name="Spikeling-v3.3.0-Windows.zip", checksums=True):
    asset = module.ReleaseAsset(name, "https://example.invalid/archive", len(data))
    manifest = module.ReleaseAsset("SHA256SUMS", "https://example.invalid/checksums", 0)
    return module.ReleaseInfo("v3.3.0", "test", "", "", "", False, asset,
                              manifest if checksums else None)


def verified_download(client, folder, rel=None, digest=None):
    rel = rel or release()
    client.service.download(rel, folder)
    if client.service.stage is module.UpdateStage.VERIFYING:
        digest = digest or hashlib.sha256(b"abcdef").hexdigest()
        client.network.replies[-1].complete(f"{digest}  {rel.asset.name}\n".encode())
    return rel


def assert_failed(client, folder):
    assert client.service.stage is module.UpdateStage.FAILED
    assert not list(folder.glob("*.part"))
    client.failed.assert_called_once()
    client.ready.assert_not_called()


def test_publish_after_final_drain(client, tmp_path):
    rel = release(checksums=True)
    client.service.download(rel, tmp_path)
    manifest = client.network.replies[-1]
    digest = hashlib.sha256(b"abcdef").hexdigest()
    manifest.complete(f"{digest}  {rel.asset.name}\n".encode())
    reply = client.network.replies[-1]
    reply.chunk(b"abc")
    assert not (tmp_path / rel.asset.name).exists()
    assert len(list(tmp_path.glob("*.part"))) == 1
    reply.complete(b"def")
    path = tmp_path / rel.asset.name
    assert path.read_bytes() == b"abcdef"
    assert not list(tmp_path.glob("*.part"))
    assert client.service.stage is module.UpdateStage.READY
    client.ready.assert_called_once_with(str(path))
    client.failed.assert_not_called()
    client.service.cancel()
    assert path.read_bytes() == b"abcdef"
    assert all(r.transferTimeout() == module.TRANSFER_TIMEOUT_MS for r in client.network.requests)


@pytest.mark.parametrize("failure", ["network", "size", "digest"])
def test_failed_transfer_removes_only_partial(client, tmp_path, failure):
    unrelated = tmp_path / "other.zip"
    unrelated.write_bytes(b"keep")
    rel = release()
    verified_download(client, tmp_path, rel, digest="0" * 64 if failure == "digest" else None)
    reply = client.network.replies[-1]
    reply.chunk(b"abc")
    if failure == "network":
        reply.complete(error=QNetworkReply.NetworkError.TimeoutError)
    else:
        reply.complete(b"def" if failure == "digest" else b"")
    assert_failed(client, tmp_path)
    assert not (tmp_path / rel.asset.name).exists()
    assert unrelated.read_bytes() == b"keep"


@pytest.mark.parametrize("phase", ["check", "manifest", "archive"])
def test_cancel_and_ignore_stale_callbacks(client, tmp_path, phase):
    service = client.service
    if phase == "check":
        service.check_for_updates()
    elif phase == "manifest":
        service.download(release(), tmp_path)
    else:
        verified_download(client, tmp_path)
    old = client.network.replies[-1]
    service.cancel()
    assert old.aborted and old.deleted
    assert service.stage is module.UpdateStage.IDLE
    assert not list(tmp_path.glob("*.part"))
    count = len(client.network.replies)
    verified_download(client, tmp_path)
    new = client.network.replies[-1]
    old.chunk(b"bad")
    old.downloadProgress.emit(1, 2)
    old.complete(b"bad")
    assert service.stage is module.UpdateStage.DOWNLOADING
    assert len(client.network.replies) == count + 2
    new.complete(b"abcdef")
    assert (tmp_path / release().asset.name).read_bytes() == b"abcdef"
    client.ready.assert_called_once()
    client.failed.assert_not_called()
    client.checked.assert_not_called()
    client.check_failed.assert_not_called()
    client.progress.assert_not_called()


@pytest.mark.parametrize("name", ["../escape.zip", "dir\\escape.zip", "/abs.zip",
                                  "C:escape.zip", "CON.zip", "bad name.zip"])
def test_unsafe_asset_name(client, tmp_path, name):
    client.service.download(release(name=name), tmp_path)
    assert_failed(client, tmp_path)
    assert not client.network.replies
    assert not list(tmp_path.iterdir())


def test_existing_archive_not_overwritten(client, tmp_path):
    path = tmp_path / release().asset.name
    path.write_bytes(b"original")
    client.service.download(release(), tmp_path)
    assert_failed(client, tmp_path)
    assert not client.network.replies
    assert path.read_bytes() == b"original"


@pytest.mark.parametrize("failure", ["open", "write", "short_write", "close", "rename"])
def test_disk_errors(client, tmp_path, monkeypatch, failure):
    if failure == "open":
        monkeypatch.setattr(module.tempfile, "NamedTemporaryFile", Mock(side_effect=OSError("open failed")))
    service = client.service
    verified_download(client, tmp_path)
    if failure != "open":
        real = service._handle
        if failure in ("write", "short_write", "close"):
            wrapper = Mock(wraps=real)
            if failure == "write":
                wrapper.write.side_effect = OSError("disk full")
            elif failure == "short_write":
                wrapper.write.return_value = 0
            else:
                def bad_close():
                    real.close()
                    raise OSError("flush failed")
                wrapper.close.side_effect = bad_close
            service._handle = wrapper
        else:
            monkeypatch.setattr(module.Path, "rename", Mock(side_effect=OSError("rename failed")))
        client.network.replies[-1].complete(b"abcdef")
    assert_failed(client, tmp_path)
    assert not (tmp_path / release().asset.name).exists()


def test_failed_cleanup_reported(client, tmp_path, monkeypatch):
    verified_download(client, tmp_path)
    partial = client.service._partial_path
    original_unlink = module.Path.unlink
    def deny_owned(path, *args, **kwargs):
        if path == partial:
            raise PermissionError("locked partial")
        return original_unlink(path, *args, **kwargs)
    with monkeypatch.context() as context:
        context.setattr(module.Path, "unlink", deny_owned)
        client.service.cancel()
    assert client.service.stage is module.UpdateStage.FAILED
    assert "cleanup failed" in str(client.failed.call_args.args[0]).lower()
    assert partial.exists()
    assert not (tmp_path / release().asset.name).exists()
    partial.unlink()


def test_destination_created_during_transfer_preserved(client, tmp_path):
    rel = release()
    verified_download(client, tmp_path, rel)
    path = tmp_path / rel.asset.name
    path.write_bytes(b"other operation")
    client.network.replies[-1].complete(b"abcdef")
    assert_failed(client, tmp_path)
    assert path.read_bytes() == b"other operation"


def test_manifest_network_failure_rejects_download(client, tmp_path):
    client.service.download(release(), tmp_path)
    client.network.replies[-1].complete(error=QNetworkReply.NetworkError.TimeoutError)
    assert_failed(client, tmp_path)
    assert len(client.network.replies) == 1


def test_missing_manifest_rejects_download(client, tmp_path):
    client.service.download(release(checksums=False), tmp_path)
    assert_failed(client, tmp_path)
    assert not client.network.replies


@pytest.mark.parametrize("kind", ["missing", "malformed", "duplicate", "case_collision",
                                  "path", "non_utf8", "oversized"])
def test_manifest_rejected_before_archive_request(client, tmp_path, kind):
    rel = release()
    digest = hashlib.sha256(b"abcdef").hexdigest()
    good = f"{digest}  {rel.asset.name}\n"
    manifests = {
        "missing": f"{digest}  another.zip\n".encode(),
        "malformed": f"not-a-digest  {rel.asset.name}\n".encode(),
        "duplicate": (good + good).encode(),
        "case_collision": (good + f"{digest}  {rel.asset.name.upper()}\n").encode(),
        "path": f"{digest}  ../{rel.asset.name}\n".encode(),
        "non_utf8": b"\xff\xfe",
        "oversized": b" " * (module.MAX_CHECKSUM_MANIFEST_BYTES + 1),
    }
    client.service.download(rel, tmp_path)
    client.network.replies[-1].complete(manifests[kind])
    assert_failed(client, tmp_path)
    assert len(client.network.replies) == 1


def test_manifest_accepts_binary_marker_and_uppercase_digest(client, tmp_path):
    rel = release()
    client.service.download(rel, tmp_path)
    digest = hashlib.sha256(b"abcdef").hexdigest().upper()
    client.network.replies[-1].complete(f"{digest} *{rel.asset.name}\r\n".encode())
    client.network.replies[-1].complete(b"abcdef")
    client.ready.assert_called_once_with(str(tmp_path / rel.asset.name))
