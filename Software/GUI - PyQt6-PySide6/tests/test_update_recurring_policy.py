"""Recurring update evidence and platform policy (no native GUI required)."""
import ctypes
import hashlib
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from spikeling_gui.updates import activation, instance, qualification as q, transaction as tx


def terminal(root, old=b"old", new=b"new", state="COMMITTED", current="v3.2.0", target="v3.2.1"):
    binary = root / "Spikeling.exe"
    binary.write_bytes(new if state == "COMMITTED" else old)
    archive = root / "release.zip"
    archive.write_bytes(b"archive")
    owner = tx.PreparationTransaction.begin(root, tx.VerifiedArchive(
        archive, hashlib.sha256(b"archive").hexdigest(), 7, target), current)
    owner.transition("STAGED", plan={"executable_name": binary.name,
                                      "binary_sha256": hashlib.sha256(new).hexdigest()})
    owner.transition("MERGING")
    owner.transition("DATA_MERGED")
    (owner.lock_dir / activation.BACKUP).write_bytes(old)
    evidence = {k: {"size": len(v), "sha256": hashlib.sha256(v).hexdigest()}
                for k, v in (("old", old), ("new", new))}
    owner.transition("ACTIVATING", activation=evidence)
    owner.transition("ACTIVATED")
    if state == "ROLLED_BACK":
        owner.transition("ROLLING_BACK")
    owner.transition(state)
    return owner


@pytest.mark.parametrize("state", ["COMMITTED", "ROLLED_BACK"])
def test_ordinary_start_archives_complete_evidence(tmp_path, state):
    owner = terminal(tmp_path, state=state)
    recording = tmp_path / "capture.csv"
    recording.write_bytes(b"experiment")
    claim = owner.lock_dir / "worker.claim"
    claim.mkdir()
    (claim / "worker.jsonl").write_bytes(b"evidence")
    before = {p.relative_to(owner.lock_dir): p.read_bytes()
              for p in owner.lock_dir.rglob("*") if p.is_file()}
    with instance.acquire_gui(tmp_path, archive_completed=True):
        assert tx.inspect_transaction(tmp_path).state == "NONE"
        with pytest.raises(instance.InstanceError):
            instance.acquire_instance(tmp_path)
        history = owner.lock_dir.parent / f"transaction-{owner.id}"
        assert {p.relative_to(history): p.read_bytes()
                for p in history.rglob("*") if p.is_file()} == before
        assert recording.read_bytes() == b"experiment"
        assert (tmp_path / "Spikeling.exe").read_bytes() == (b"new" if state == "COMMITTED" else b"old")
    with instance.acquire_worker(tmp_path):
        pass


def test_two_successive_transactions_retain_both_histories(tmp_path):
    first = terminal(tmp_path)
    with instance.acquire_gui(tmp_path, archive_completed=True):
        second = terminal(tmp_path, old=b"new", new=b"newer", current="v3.2.1", target="v3.2.2")
    with instance.acquire_gui(tmp_path, archive_completed=True):
        assert tx.inspect_transaction(tmp_path).state == "NONE"
        for owner, expected in ((first, b"old"), (second, b"new")):
            history = owner.lock_dir.parent / f"transaction-{owner.id}"
            assert (history / activation.BACKUP).read_bytes() == expected
        assert first.id != second.id
        assert (tmp_path / "Spikeling.exe").read_bytes() == b"newer"


def test_busy_worker_defers_archive_until_next_start(tmp_path):
    owner = terminal(tmp_path)
    with instance.acquire_worker(tmp_path):
        with instance.acquire_gui(tmp_path, archive_completed=True):
            assert owner.read()["state"] == "COMMITTED"
    with instance.acquire_gui(tmp_path, archive_completed=True):
        assert tx.inspect_transaction(tmp_path).state == "NONE"


@pytest.mark.parametrize("fault", ["target", "backup", "collision", "claim", "malformed-plan", "wrong-root", "rename-failure"])
def test_untrusted_terminal_retained(tmp_path, monkeypatch, fault):
    owner = terminal(tmp_path)
    if fault == "target":
        (tmp_path / "Spikeling.exe").write_bytes(b"unknown")
    elif fault == "backup":
        (owner.lock_dir / activation.BACKUP).write_bytes(b"unknown")
    elif fault == "collision":
        (owner.lock_dir.parent / f"transaction-{owner.id}").mkdir()
    elif fault == "claim":
        (owner.lock_dir / activation.CLAIM).mkdir()
    elif fault == "rename-failure":
        monkeypatch.setattr(type(owner.lock_dir), "rename", Mock(side_effect=PermissionError("busy")))
    else:
        record = owner.read()
        if fault == "malformed-plan":
            record["plan"] = None
        else:
            record["install_dir"] = str(tmp_path / "other")
        tx._write_journal(owner.lock_dir, record)
    journal = (owner.lock_dir / tx.JOURNAL_NAME).read_bytes()
    with instance.acquire_gui(tmp_path, archive_completed=True):
        assert (owner.lock_dir / tx.JOURNAL_NAME).read_bytes() == journal
        assert tx.inspect_transaction(tmp_path).state == "COMMITTED"


@pytest.mark.parametrize("state", ["PREPARING", "STAGED", "FAILED", "ABORTED"])
def test_other_states_never_auto_archive(tmp_path, state):
    owner = terminal(tmp_path)
    record = owner.read()
    record["state"] = state
    tx._write_journal(owner.lock_dir, record)
    with instance.acquire_gui(tmp_path, archive_completed=True):
        assert owner.read()["state"] == state


def test_activated_startup_not_archived(tmp_path, monkeypatch):
    owner = terminal(tmp_path)
    record = owner.read()
    record["state"] = "ACTIVATED"
    tx._write_journal(owner.lock_dir, record)
    from spikeling_gui.updates import health
    monkeypatch.setattr(health, "_context", lambda *a: (None, None, {"version": "v3.2.1"}))
    archive = Mock()
    monkeypatch.setattr(instance, "_archive_completed", archive)
    with instance.acquire_gui(tmp_path, (owner, "token", "v3.2.1"), archive_completed=True):
        archive.assert_not_called()
        assert owner.read()["state"] == "ACTIVATED"


@pytest.fixture
def policy(tmp_path, monkeypatch):
    monkeypatch.setattr(q.sys, "frozen", True, raising=False)
    monkeypatch.setattr(q.sys, "executable", str(tmp_path / "Spikeling.exe"))
    monkeypatch.setattr(q, "_native_windows_x64", lambda: True)
    release = SimpleNamespace(tag="v3.2.1", prerelease=False, is_newer_than_running=True,
                              checksums=object(), asset=SimpleNamespace(name="Spikeling-v3.2.1-Windows-x86_64.zip"))
    return tmp_path, release


def test_production_switch_is_enabled(policy):
    assert q.PRODUCTION_INSTALLATION_ENABLED is True
    assert q.installation_enabled(*policy, environ={})


def test_production_switch_can_be_closed(policy, monkeypatch):
    monkeypatch.setattr(q, "PRODUCTION_INSTALLATION_ENABLED", False)
    assert not q.installation_enabled(*policy, environ={})


def test_qualified_stable_windows_policy(policy, monkeypatch):
    monkeypatch.setattr(q, "PRODUCTION_INSTALLATION_ENABLED", True)
    assert q.installation_enabled(*policy, environ={})


@pytest.mark.parametrize("fault", ["source", "architecture", "directory", "binary", "prerelease", "tag", "older", "no-manifest", "no-asset", "arm-archive", "legacy-archive"])
def test_production_policy_refuses_unqualified_configuration(policy, monkeypatch, fault):
    root, release = policy
    monkeypatch.setattr(q, "PRODUCTION_INSTALLATION_ENABLED", True)
    if fault == "source":
        monkeypatch.setattr(q.sys, "frozen", False)
    elif fault == "architecture":
        monkeypatch.setattr(q, "_native_windows_x64", lambda: False)
    elif fault == "directory":
        root = root / "other"
    elif fault == "binary":
        monkeypatch.setattr(q.sys, "executable", str(root / "other.exe"))
    elif fault == "prerelease":
        release.prerelease = True
    elif fault == "tag":
        release.tag = "v3.2.1+build"
        release.asset.name = "Spikeling-v3.2.1+build-Windows-x86_64.zip"
    elif fault == "older":
        release.is_newer_than_running = False
    elif fault == "no-manifest":
        release.checksums = None
    elif fault == "no-asset":
        release.asset = None
    elif fault == "arm-archive":
        release.asset.name = "Spikeling-v3.2.1-Windows-arm64.zip"
    else:
        release.asset.name = "Spikeling-v3.2.1-Windows.zip"
    assert not q.installation_enabled(root, release, environ={})


def test_scoped_permission_preserved(policy, monkeypatch):
    root, release = policy
    env = {q.DIRECTORY_ENV: str(root), q.TAG_ENV: release.tag}
    assert q.installation_enabled(root, release, environ=env)
    monkeypatch.setattr(q.sys, "frozen", False)
    assert not q.installation_enabled(root, release, environ=env)


@pytest.mark.parametrize("env", [{q.TAG_ENV: "v3.2.1"}, {q.DIRECTORY_ENV: "."}, {q.DIRECTORY_ENV: ".", q.TAG_ENV: "v3.2.1"}])
def test_bad_test_scope_does_not_fall_back_to_production(policy, monkeypatch, env):
    monkeypatch.setattr(q, "PRODUCTION_INSTALLATION_ENABLED", True)
    assert not q.installation_enabled(*policy, environ=env)


@pytest.mark.parametrize("process,native,ok,expected", [(0, 0x8664, True, True), (0x8664, 0xaa64, True, False), (0, 0xaa64, True, False), (0x14c, 0x8664, True, False), (0, 0x8664, False, False)])
def test_native_architecture_query(monkeypatch, process, native, ok, expected):
    def query(handle, process_ptr, native_ptr):
        process_ptr._obj.value = process
        native_ptr._obj.value = native
        return ok
    kernel = SimpleNamespace(GetCurrentProcess=Mock(return_value=1), IsWow64Process2=Mock(side_effect=query))
    monkeypatch.setattr(ctypes, "WinDLL", lambda *a, **k: kernel, raising=False)
    monkeypatch.setattr(q.sys, "platform", "win32")
    monkeypatch.setattr(q.sys, "maxsize", 2**63-1)
    assert q._native_windows_x64() is expected


def test_native_architecture_api_missing(monkeypatch):
    monkeypatch.setattr(q.sys, "platform", "win32")
    monkeypatch.setattr(q.sys, "maxsize", 2**63-1)
    monkeypatch.setattr(ctypes, "WinDLL", lambda *a, **k: SimpleNamespace(), raising=False)
    assert not q._native_windows_x64()
