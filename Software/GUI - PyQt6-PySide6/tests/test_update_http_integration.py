"""Real Qt HTTP integration on loopback; no external network or installation.

Only request destinations are substituted. The production request builder,
QNetworkAccessManager, signals, response readers and publication code run unchanged.
"""
import hashlib
import io
import json
import threading
import time
import zipfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from types import SimpleNamespace
from urllib.parse import urlsplit

import pytest
from PySide6.QtNetwork import QNetworkProxy
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication

from spikeling_gui.updates import service as module


NAME = "Spikeling-v99.0.0-Windows-x86_64.zip"
MANIFEST = "SHA256SUMS.txt"


def wait_for(predicate, description, timeout=10):
    deadline = time.monotonic() + timeout
    while not predicate():
        if time.monotonic() >= deadline:
            pytest.fail(f"Timed out waiting for {description}")
        QTest.qWait(10)  # Pump the actual Qt event loop, not a mocked signal.


def response(body=b"", *, status=200, declared=None, close_delimited=False,
             split=None, gate=None, location=None):
    def send(handler):
        handler.send_response(status)
        handler.send_header("Connection", "close")
        if not close_delimited:
            handler.send_header("Content-Length", str(len(body) if declared is None else declared))
        if location is not None:
            handler.send_header("Location", location)
        handler.end_headers()
        if split is not None:
            handler.wfile.write(body[:split])
            handler.wfile.flush()
            if gate is not None and not gate.wait(15):
                return
            handler.wfile.write(body[split:])
        else:
            # Write in chunks larger than some test limits and across Qt's buffer.
            for i in range(0, len(body), 32768):
                handler.wfile.write(body[i:i + 32768])
        handler.wfile.flush()
    return send


@pytest.fixture
def http_client(monkeypatch, tmp_path):
    app = QApplication.instance() or QApplication([])
    routes, requests, gates = {}, [], []

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *_):
            pass

        def do_GET(self):
            path = urlsplit(self.path).path
            requests.append((path, dict(self.headers.items())))
            route = routes.get(path, response(status=404))
            try:
                route(self)
            except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
                # Expected when Qt cancels or rejects a response mid-stream.
                pass
            finally:
                self.close_connection = True

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    server.daemon_threads = True
    origin = f"http://127.0.0.1:{server.server_port}"
    thread = threading.Thread(target=lambda: server.serve_forever(poll_interval=0.05), daemon=True)
    thread.start()

    class LoopbackService(module.UpdateService):
        def _request(self, url):
            parsed = urlsplit(url)
            if parsed.hostname == "api.github.com" and parsed.path.endswith("/releases"):
                path = "/releases"
            elif parsed.hostname == "example.invalid" and parsed.path in {"/manifest", "/archive"}:
                path = parsed.path
            else:
                raise AssertionError(f"Unexpected network destination: {url}")
            return super()._request(origin + path)

    monkeypatch.setattr(module, "host_platform_key", lambda: "Windows")
    monkeypatch.setattr(module.platform, "machine", lambda: "AMD64")
    monkeypatch.setattr(module, "TRANSFER_TIMEOUT_MS", 5000)
    client = LoopbackService()
    client._network.setProxy(QNetworkProxy(QNetworkProxy.ProxyType.NoProxy))
    ready, failed, checked, check_failed, progress, stages = [], [], [], [], [], []
    client.downloadFinished.connect(ready.append)
    client.downloadFailed.connect(failed.append)
    client.checkFinished.connect(checked.append)
    client.checkFailed.connect(check_failed.append)
    client.downloadProgress.connect(lambda received, total: progress.append((received, total)))
    client.stageChanged.connect(stages.append)

    # A real ZIP, with a large stored member to cross several read buffers.
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", compression=zipfile.ZIP_STORED) as archive:
        archive.writestr("Spikeling.exe", b"test payload" * 24000)
    data = buffer.getvalue()
    digest = hashlib.sha256(data).hexdigest()
    manifest = f"{digest}  {NAME}\n".encode()
    rel = module.ReleaseInfo("v99.0.0", "Loopback fixture", "", "", "", False,
                             module.ReleaseAsset(NAME, "https://example.invalid/archive", len(data)),
                             module.ReleaseAsset(MANIFEST, "https://example.invalid/manifest", len(manifest)))
    payload = json.dumps([{"tag_name": rel.tag, "assets": [
        {"name": a.name, "size": a.size, "browser_download_url": a.url}
        for a in (rel.asset, rel.checksums)]}]).encode()

    def defaults():
        routes.update({"/releases": response(payload), "/manifest": response(manifest),
                       "/archive": response(data)})

    def new_gate():
        gate = threading.Event()
        gates.append(gate)
        return gate

    defaults()
    folder = tmp_path / "download"
    folder.mkdir()
    unrelated = folder / "keep.zip"
    unrelated.write_bytes(b"existing unrelated data")
    try:
        yield SimpleNamespace(service=client, routes=routes, requests=requests, ready=ready,
                              failed=failed, checked=checked, check_failed=check_failed,
                              progress=progress, stages=stages, release=rel, payload=payload,
                              data=data, manifest=manifest, digest=digest, folder=folder,
                              unrelated=unrelated, defaults=defaults, new_gate=new_gate)
    finally:
        client.cancel()
        for gate in gates:
            gate.set()
        server.shutdown()
        server.server_close()
        thread.join(timeout=3)
        QTest.qWait(20)


def assert_failed_download(c):
    wait_for(lambda: c.failed or c.ready, "download terminal signal")
    assert len(c.failed) == 1 and not c.ready
    assert c.service.stage is module.UpdateStage.FAILED
    assert c.service.verified_archive is None
    assert not list(c.folder.glob("*.part"))
    assert not (c.folder / NAME).exists()
    assert c.unrelated.read_bytes() == b"existing unrelated data"


def assert_ready(c):
    wait_for(lambda: c.ready or c.failed, "download terminal signal")
    path = c.folder / NAME
    assert c.ready == [str(path)] and not c.failed
    assert c.service.stage is module.UpdateStage.READY
    assert path.read_bytes() == c.data
    assert not list(c.folder.glob("*.part"))
    verified = c.service.verified_archive
    assert (verified.path, verified.sha256, verified.size, verified.version) == (
        path, c.digest, len(c.data), c.release.tag)
    assert c.unrelated.read_bytes() == b"existing unrelated data"


@pytest.mark.parametrize("redirect", [False, True])
def test_http_discovery_and_streamed_download(http_client, redirect):
    c = http_client
    gate = c.new_gate()
    streamed = response(c.data, split=8192, gate=gate)
    if redirect:
        c.routes["/archive"] = response(status=302, location="/redirected")
        c.routes["/redirected"] = streamed
    else:
        c.routes["/archive"] = streamed
    c.service.check_for_updates()
    wait_for(lambda: c.checked or c.check_failed, "release discovery")
    assert len(c.checked) == 1 and not c.check_failed
    release = c.checked[0]
    assert release.asset == c.release.asset and release.checksums == c.release.checksums
    c.service.download(release, c.folder)
    wait_for(lambda: c.service._archive_received > 0 or c.failed, "first archive bytes")
    assert not c.failed and c.service.stage is module.UpdateStage.DOWNLOADING
    assert not (c.folder / NAME).exists()
    assert len(list(c.folder.glob("*.part"))) == 1
    gate.set()
    assert_ready(c)
    assert c.progress and all(0 <= n <= total == len(c.data) for n, total in c.progress)
    assert [path for path, _ in c.requests][:3] == ["/releases", "/manifest", "/archive"]
    headers = {k.lower(): v for k, v in c.requests[0][1].items()}
    assert headers["user-agent"] == module.USER_AGENT
    assert headers["x-github-api-version"] == "2022-11-28"
    if redirect:
        assert any(path == "/redirected" for path, _ in c.requests)


@pytest.mark.parametrize("kind", ["malformed", "oversized", "403", "truncated"])
def test_http_release_rejection(http_client, monkeypatch, kind):
    c = http_client
    if kind == "malformed":
        c.routes["/releases"] = response(b"not-json")
    elif kind == "oversized":
        monkeypatch.setattr(module, "MAX_RELEASE_LIST_BYTES", 128)
        c.routes["/releases"] = response(b"[" + b" " * 128 + b"]", close_delimited=True)
    elif kind == "403":
        c.routes["/releases"] = response(status=403)
    else:
        c.routes["/releases"] = response(b"[", declared=100)
    c.service.check_for_updates()
    wait_for(lambda: c.checked or c.check_failed, "release rejection")
    assert len(c.check_failed) == 1 and not c.checked
    assert c.service.stage is module.UpdateStage.FAILED
    assert not c.service._release_data
    assert not c.failed and not c.ready


@pytest.mark.parametrize("kind", ["oversized", "malformed", "missing"])
def test_http_manifest_rejection(http_client, monkeypatch, kind):
    c = http_client
    if kind == "oversized":
        monkeypatch.setattr(module, "MAX_CHECKSUM_MANIFEST_BYTES", 128)
        c.routes["/manifest"] = response(b"x" * 129, close_delimited=True)
    elif kind == "malformed":
        c.routes["/manifest"] = response(b"bad manifest")
    else:
        c.routes["/manifest"] = response(status=404)
    c.service.download(c.release, c.folder)
    assert_failed_download(c)
    assert not any(path == "/archive" for path, _ in c.requests)
    assert not c.service._manifest_data


@pytest.mark.parametrize("kind", ["oversized", "disconnect", "short", "digest", "timeout"])
def test_http_archive_rejection(http_client, monkeypatch, kind):
    c = http_client
    if kind == "oversized":
        c.routes["/archive"] = response(c.data + b"surplus", close_delimited=True)
    elif kind == "disconnect":
        c.routes["/archive"] = response(c.data[:8192], declared=len(c.data))
    elif kind == "short":
        c.routes["/archive"] = response(c.data[:-1])
    elif kind == "digest":
        c.routes["/archive"] = response(b"x" + c.data[1:])
    else:
        monkeypatch.setattr(module, "TRANSFER_TIMEOUT_MS", 500)
        c.routes["/archive"] = response(c.data, split=8192, gate=c.new_gate())
    c.service.download(c.release, c.folder)
    assert_failed_download(c)
    assert any(path == "/archive" for path, _ in c.requests)


@pytest.mark.parametrize("phase", ["check", "manifest", "archive"])
def test_http_cancel_and_restart(http_client, phase):
    c = http_client
    gate = c.new_gate()
    if phase == "check":
        c.routes["/releases"] = response(c.payload, split=8, gate=gate)
        c.service.check_for_updates()
        received = lambda: bool(c.service._release_data)
    elif phase == "manifest":
        c.routes["/manifest"] = response(c.manifest, split=8, gate=gate)
        c.service.download(c.release, c.folder)
        received = lambda: bool(c.service._manifest_data)
    else:
        c.routes["/archive"] = response(c.data, split=8192, gate=gate)
        c.service.download(c.release, c.folder)
        received = lambda: c.service._archive_received > 0
    wait_for(received, f"first {phase} bytes")
    c.service.cancel()
    assert c.service.stage is module.UpdateStage.IDLE
    assert not c.service._release_data and not c.service._manifest_data
    assert not list(c.folder.glob("*.part"))
    assert not (c.folder / NAME).exists()
    c.defaults()
    gate.set()
    c.service.download(c.release, c.folder)
    assert_ready(c)
    assert not c.checked and not c.check_failed
