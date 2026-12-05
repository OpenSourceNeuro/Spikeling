"""Deterministic update download lifecycle tests; no live network or installation."""
import hashlib
from dataclasses import replace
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
        self.read_buffer_size = None
        self.read_sizes = []

    def setReadBufferSize(self, size):
        self.read_buffer_size = size

    def bytesAvailable(self):
        return len(self.buffer)

    def read(self, size):
        self.read_sizes.append(size)
        data, self.buffer = self.buffer[:size], self.buffer[size:]
        return data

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
    verified = client.service.verified_archive
    assert verified.path == path and verified.sha256 == digest
    assert verified.size == 6 and verified.version == rel.tag
    client.service.cancel()
    assert client.service.verified_archive is None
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


@pytest.mark.parametrize("phase", ["readyRead", "finished"])
def test_manifest_stream_overrun(client, tmp_path, monkeypatch, phase):
    monkeypatch.setattr(module, "MAX_CHECKSUM_MANIFEST_BYTES", 128)
    client.service.download(release(), tmp_path)
    reply = client.network.replies[-1]
    reply.chunk(b" " * 128)
    assert client.service.stage is module.UpdateStage.VERIFYING
    assert len(client.service._manifest_data) == 128
    reads = list(reply.read_sizes)
    (reply.chunk if phase == "readyRead" else reply.complete)(b"x")
    assert_failed(client, tmp_path)
    assert reply.aborted and reply.deleted
    assert reply.read_sizes == reads  # Reject surplus without reading it.
    assert not client.service._manifest_data
    assert len(client.network.replies) == 1


@pytest.mark.parametrize("phase", ["readyRead", "finished"])
def test_archive_stream_overrun(client, tmp_path, phase):
    rel = verified_download(client, tmp_path)
    reply = client.network.replies[-1]
    reply.chunk(b"abc")
    handle = Mock(wraps=client.service._handle)
    client.service._handle = handle
    reads = list(reply.read_sizes)
    (reply.chunk if phase == "readyRead" else reply.complete)(b"defX")
    assert_failed(client, tmp_path)
    assert reply.aborted and reply.deleted
    assert reply.read_sizes == reads
    handle.write.assert_not_called()
    assert not (tmp_path / rel.asset.name).exists()
    assert client.service._archive_received == 0


@pytest.mark.parametrize("size", [0, -1, True, 1.5, 2**31])
def test_invalid_archive_size_refused_before_network(client, tmp_path, size):
    rel = release()
    rel = replace(rel, asset=replace(rel.asset, size=size))
    client.service.download(rel, tmp_path)
    assert_failed(client, tmp_path)
    assert not client.network.replies


@pytest.mark.parametrize("size", [-1, True, 1.5, 1024 * 1024 + 1])
def test_invalid_manifest_size_refused_before_network(client, tmp_path, size):
    rel = release()
    rel = replace(rel, checksums=replace(rel.checksums, size=size))
    client.service.download(rel, tmp_path)
    assert_failed(client, tmp_path)
    assert not client.network.replies


def test_bounded_reads_and_exact_size(client, tmp_path, monkeypatch):
    monkeypatch.setattr(module, "DOWNLOAD_READ_BYTES", 7)
    payload = b"abcdef" * 5
    rel = release(payload)
    client.service.download(rel, tmp_path)
    manifest = client.network.replies[-1]
    data = f"{hashlib.sha256(payload).hexdigest()}  {rel.asset.name}\n".encode()
    monkeypatch.setattr(module, "MAX_CHECKSUM_MANIFEST_BYTES", len(data))
    manifest.chunk(data[:20])
    manifest.complete(data[20:])
    archive = client.network.replies[-1]
    archive.chunk(payload[:17])
    archive.complete(payload[17:])
    assert client.service.stage is module.UpdateStage.READY
    assert (tmp_path / rel.asset.name).read_bytes() == payload
    for reply in (manifest, archive):
        assert reply.read_buffer_size == 7
        assert max(reply.read_sizes) <= 7


def test_cancel_clears_manifest_buffer(client, tmp_path):
    client.service.download(release(), tmp_path)
    old = client.network.replies[-1]
    old.chunk(b"partial manifest")
    assert client.service._manifest_data
    client.service.cancel()
    assert not client.service._manifest_data
    verified_download(client, tmp_path)
    old.chunk(b"stale")
    client.network.replies[-1].complete(b"abcdef")
    assert client.service.stage is module.UpdateStage.READY


def test_progress_uses_validated_size(client, tmp_path):
    verified_download(client, tmp_path)
    reply = client.network.replies[-1]
    reply.downloadProgress.emit(2, 2**40)
    client.progress.assert_called_with(2, 6)
    reply.downloadProgress.emit(2**40, 2**40)
    client.progress.assert_called_with(6, 6)
    reply.complete(b"abcdef")
    assert client.service.stage is module.UpdateStage.READY


def test_release_discovery_selects_exact_target(client, monkeypatch):
    import json
    monkeypatch.setattr(module, "host_platform_key", lambda: "Windows")
    monkeypatch.setattr(module.platform, "machine", lambda: "AMD64")
    monkeypatch.setattr(module.sys, "maxsize", 2**63 - 1)
    names = ["Spikeling-v3.3.0-Windows-arm64.zip", "Spikeling-v3.3.0-Windows.zip",
             "Spikeling-v3.3.0-Windows-x86_64.zip", "SHA256SUMS.txt"]
    assets = [dict(name=name, size=32, browser_download_url="https://example.invalid/" + name)
              for name in names]
    client.service.check_for_updates()
    client.network.replies[-1].complete(json.dumps([dict(tag_name="v3.3.0", assets=assets)]).encode())
    client.checked.assert_called_once()
    release_info = client.checked.call_args.args[0]
    assert release_info.asset.name == names[2]
    assert release_info.checksums.name == names[3]
    assert client.service.stage is module.UpdateStage.IDLE
    client.check_failed.assert_not_called()


@pytest.mark.parametrize("payload", [[None], [{"tag_name": "v3.3.0", "assets": [42]}],
                                     [{"tag_name": "v3.3.0", "prerelease": "false"}]])
def test_release_discovery_malformed_metadata(client, payload):
    import json
    client.service.check_for_updates()
    client.network.replies[-1].complete(json.dumps(payload).encode())
    client.check_failed.assert_called_once()
    client.checked.assert_not_called()
    assert client.service.stage is module.UpdateStage.FAILED


@pytest.mark.parametrize("final", [False, True])
def test_release_list_limit(client, monkeypatch, final):
    monkeypatch.setattr(module, "MAX_RELEASE_LIST_BYTES", 8)
    client.service.check_for_updates()
    reply = client.network.replies[-1]
    reply.chunk(b"[       ")
    assert len(client.service._release_data) == 8
    sizes = list(reply.read_sizes)
    (reply.complete if final else reply.chunk)(b"]")
    assert reply.read_sizes == sizes
    assert client.service.stage is module.UpdateStage.FAILED
    assert not client.service._release_data
    client.check_failed.assert_called_once()
    client.checked.assert_not_called()
    client.failed.assert_not_called()


def test_release_list_exact_limit(client, monkeypatch):
    monkeypatch.setattr(module, "MAX_RELEASE_LIST_BYTES", 8)
    monkeypatch.setattr(module, "DOWNLOAD_READ_BYTES", 3)
    client.service.check_for_updates()
    reply = client.network.replies[-1]
    reply.chunk(b"[   ")
    reply.complete(b"   ]")
    assert max(reply.read_sizes) <= 3
    assert reply.read_buffer_size == 3
    client.checked.assert_called_once_with(None)
    assert not client.service._release_data


def test_release_list_cancel_clears_buffer(client):
    client.service.check_for_updates()
    reply = client.network.replies[-1]
    reply.chunk(b"partial")
    assert client.service._release_data
    client.service.cancel()
    assert not client.service._release_data
    client.service.check_for_updates()
    reply.complete(b"old")
    client.network.replies[-1].complete(b"[]")
    client.checked.assert_called_once_with(None)
    client.check_failed.assert_not_called()


@pytest.mark.parametrize("body", [b"\xff", b"[" * 2000 + b"]" * 2000])
def test_release_list_invalid_encoding_or_depth(client, body):
    client.service.check_for_updates()
    client.network.replies[-1].complete(body)
    client.check_failed.assert_called_once()
    client.checked.assert_not_called()
    assert not client.service._release_data
    assert client.service.stage is module.UpdateStage.FAILED
