"""Qualification-gate and one-shot worker handoff tests; no GUI or binary launch."""
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from spikeling_gui.updates import qualification as q
from spikeling_gui.updates.transaction import TransactionError


def test_exact_directory_and_tag(tmp_path):
    env = {q.DIRECTORY_ENV: str(tmp_path), q.TAG_ENV: "v99.0.0-rc.1"}
    assert q.qualification_enabled(tmp_path, "v99.0.0-rc.1", environ=env)
    assert not q.qualification_enabled(tmp_path / "other", "v99.0.0-rc.1", environ=env)
    assert not q.qualification_enabled(tmp_path, "v99.0.0", environ=env)


@pytest.mark.parametrize("env", [{}, {q.TAG_ENV: "v99"},
                                 {q.DIRECTORY_ENV: ".", q.TAG_ENV: "v99"}])
def test_gate_defaults_closed(tmp_path, env):
    assert not q.qualification_enabled(tmp_path, "v99", environ=env)


@pytest.fixture
def bridge(tmp_path, monkeypatch):
    claim = tmp_path / q.worker.WORKER_DIR
    claim.mkdir()
    transaction = SimpleNamespace(lock_dir=tmp_path)
    process = Mock()
    process.poll.return_value = None
    clock = Mock(return_value=10)
    handoff = q.Handoff(transaction, process, "token", clock=clock)
    window = Mock()
    window.isVisible.return_value = True
    app = Mock()
    shutdown = Mock()
    monkeypatch.setattr(q.shutdown, "request_update_shutdown", shutdown)
    return SimpleNamespace(handoff=handoff, transaction=transaction, process=process,
                           clock=clock, window=window, app=app, shutdown=shutdown,
                           marker=claim / "ready.json")


def test_wait_then_one_shot_handoff(bridge):
    b = bridge
    assert not b.handoff.poll(b.window, b.app)
    b.shutdown.assert_not_called()
    b.marker.write_text("{}")  # actual metadata validation delegated to shutdown
    assert b.handoff.poll(b.window, b.app)
    b.shutdown.assert_called_once_with(b.window, b.transaction, b.process, "token", b.app)
    with pytest.raises(TransactionError):
        b.handoff.poll(b.window, b.app)
    b.shutdown.assert_called_once()


@pytest.mark.parametrize("failure", ["exited", "hidden", "timeout"])
def test_reject_unsafe_handoff(bridge, failure):
    b = bridge
    b.marker.write_text("{}")
    if failure == "exited":
        b.process.poll.return_value = 1
    elif failure == "hidden":
        b.window.isVisible.return_value = False
    else:
        b.clock.return_value = 10 + q.READY_TIMEOUT
    with pytest.raises(TransactionError):
        b.handoff.poll(b.window, b.app)
    assert b.handoff.finished
    b.shutdown.assert_not_called()


def test_shutdown_veto_is_terminal(bridge):
    b = bridge
    b.marker.write_text("{}")
    b.shutdown.side_effect = TransactionError("save failed")
    with pytest.raises(TransactionError, match="save failed"):
        b.handoff.poll(b.window, b.app)
    with pytest.raises(TransactionError, match="already finished"):
        b.handoff.poll(b.window, b.app)
    b.shutdown.assert_called_once()


def test_nested_poll_during_close_is_rejected(bridge):
    b = bridge
    b.marker.write_text("{}")
    def nested(*args):
        with pytest.raises(TransactionError, match="already finished"):
            b.handoff.poll(b.window, b.app)
    b.shutdown.side_effect = nested
    assert b.handoff.poll(b.window, b.app)
    b.shutdown.assert_called_once()


def test_offline_status_and_invalid_command(tmp_path):
    from spikeling_gui.updates.recovery import recovery_command
    assert "State: NONE" in recovery_command(tmp_path, ["status"])
    with pytest.raises(TransactionError, match="independent offline"):
        recovery_command(tmp_path, ["restore", "selected-id"])
    with pytest.raises(TransactionError):
        recovery_command(tmp_path, ["archive"])
    assert not list(tmp_path.iterdir())


@pytest.mark.parametrize("action, function", [("archive", "archive_terminal"),
                         ("abandon", "abandon_preparation")])
def test_explicit_recovery_dispatch(tmp_path, monkeypatch, action, function):
    from spikeling_gui.updates import recovery
    operation = Mock(return_value=None)
    monkeypatch.setattr(recovery, function, operation)
    assert action in recovery.recovery_command(tmp_path, [action, "selected-id"])
    operation.assert_called_once_with(tmp_path, "selected-id")
