"""One-shot close handshake; no actual installer or acquisition is launched."""
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from spikeling_gui.updates import shutdown, transaction as tx, worker
from test_update_worker import requested, marker
from test_update_activation import ready


class Event:
    def __init__(self):
        self.accepted = True

    def ignore(self):
        self.accepted = False

    def isAccepted(self):
        return self.accepted


class Window:
    def __init__(self):
        self.visible = True
        self.normal_close = Mock()
        self.close_calls = 0

    def isVisible(self):
        return self.visible

    def show(self):
        self.visible = True

    def close(self):
        self.close_calls += 1
        event = Event()
        shutdown.guard_close(self, event, self.normal_close)
        if event.isAccepted():
            self.visible = False
        return event.isAccepted()


class Application:
    def __init__(self):
        self.auto_quit = True
        self.quit = Mock()

    def quitOnLastWindowClosed(self):
        return self.auto_quit

    def setQuitOnLastWindowClosed(self, enabled):
        self.auto_quit = enabled


def authorisation(transaction):
    return transaction.lock_dir / worker.WORKER_DIR / "authorised.json"


@pytest.fixture
def close_case(requested):
    _, binary, transaction, _, token, launch = requested
    marker(transaction, token, "ready.json")
    process = launch.return_value
    process.poll.return_value = None
    window, app = Window(), Application()
    return window, app, transaction, process, token, binary


def request(case):
    window, app, transaction, process, token, _ = case
    shutdown.request_update_shutdown(window, transaction, process, token, app)


def assert_refused(case):
    window, app, transaction, _, _, binary = case
    assert window.isVisible()
    assert app.auto_quit
    app.quit.assert_not_called()
    assert not authorisation(transaction).exists()
    assert not hasattr(window, "_update_close_attempt")
    assert binary.read_bytes() == b"previous application"


def test_approved_close_authorises_only_after_guard_returns(close_case):
    window, app, transaction, _, token, binary = close_case
    def finish(event):
        assert not authorisation(transaction).exists()
        assert not app.auto_quit
    window.normal_close.side_effect = finish
    app.quit.side_effect = lambda: (
        not window.isVisible() and worker._read(authorisation(transaction))
        == {"id": transaction.id, "token": token}
    ) or pytest.fail("quit before authorisation")
    request(close_case)
    app.quit.assert_called_once_with()
    assert app.auto_quit and not window.isVisible()
    assert binary.read_bytes() == b"previous application"
    assert not hasattr(window, "_update_close_attempt")


def test_veto_and_later_normal_close_do_not_authorise(close_case):
    window, _, transaction, _, _, _ = close_case
    window.normal_close.side_effect = lambda event: event.ignore()
    with pytest.raises(tx.TransactionError):
        request(close_case)
    assert_refused(close_case)
    window.normal_close.side_effect = None
    assert window.close()  # A later ordinary close cannot authorise the worker.
    assert not authorisation(transaction).exists()


@pytest.mark.parametrize("writer,close_requested,state", [
    (object(), False, "recording"), (None, True, "saved"),
    (None, False, "saving"), (None, False, "session_failed"),
])
def test_async_session_refused_without_calling_close(close_case, writer, close_requested, state):
    window = close_case[0]
    window.extracellular_graph = SimpleNamespace(
        session_recording=SimpleNamespace(writer=writer, close_requested=close_requested),
        recording_state=state, recording_active=False,
    )
    with pytest.raises(tx.TransactionError, match="extracellular"):
        request(close_case)
    assert window.close_calls == 0
    window.normal_close.assert_not_called()
    assert_refused(close_case)


@pytest.mark.parametrize("pending", ["extracellular", "imaging", "emulator", "neuron", "protocol"])
def test_accepted_event_is_not_enough_if_finalisation_pending(close_case, pending):
    window = close_case[0]
    if pending == "extracellular":
        window.extracellular_graph = SimpleNamespace(
            session_recording=SimpleNamespace(writer=None, close_requested=False),
            recording_state="error", recording_active=False,
        )
    elif pending == "imaging":
        window.imaging_graph = SimpleNamespace(record_flag=False, _save_pending=True)
    elif pending == "emulator":
        window._emulator_save_pending = True
    elif pending == "neuron":
        window.spikeling_graph = SimpleNamespace(record_flag=False, _recording_save_pending=True,
                                                _diagnostic_stop_pending=False)
    else:
        window.custom_stimulus_controller = SimpleNamespace(running=True, voltage=True)
    with pytest.raises(tx.TransactionError):
        request(close_case)
    window.normal_close.assert_called_once()
    assert_refused(close_case)


def test_exception_during_recording_save(close_case):
    close_case[0].normal_close.side_effect = OSError("save failed")
    with pytest.raises(tx.TransactionError) as failure:
        request(close_case)
    assert isinstance(failure.value.__cause__, OSError)
    assert_refused(close_case)


def test_nested_close_is_vetoed(close_case):
    window = close_case[0]
    def save(event):
        assert not window.close()
        event.ignore()
    window.normal_close.side_effect = save
    with pytest.raises(tx.TransactionError):
        request(close_case)
    window.normal_close.assert_called_once()
    assert_refused(close_case)


@pytest.mark.parametrize("before_close", [True, False])
def test_worker_exits_before_authorisation(close_case, before_close):
    window, _, _, process, _, _ = close_case
    process.poll.side_effect = [1] if before_close else [None, 1]
    with pytest.raises(tx.TransactionError):
        request(close_case)
    assert window.close_calls == (0 if before_close else 1)
    assert_refused(close_case)


def test_missing_readiness_refused(close_case):
    transaction = close_case[2]
    (transaction.lock_dir / worker.WORKER_DIR / "ready.json").unlink()
    with pytest.raises(tx.TransactionError):
        request(close_case)
    assert close_case[0].close_calls == 0
    assert_refused(close_case)


@pytest.mark.parametrize("operation", ["fsync", "link"])
def test_authorisation_write_failure_leaves_no_marker(close_case, monkeypatch, operation):
    monkeypatch.setattr(worker.os, operation, Mock(side_effect=OSError("publication failed")))
    with pytest.raises(OSError):
        request(close_case)
    assert_refused(close_case)


def test_existing_authorisation_is_never_replaced(close_case):
    _, _, transaction, _, token, _ = close_case
    marker(transaction, token, "authorised.json")
    original = authorisation(transaction).read_bytes()
    with pytest.raises(FileExistsError):
        worker.authorise_shutdown(transaction, token)
    assert authorisation(transaction).read_bytes() == original


@pytest.mark.parametrize("failure", [None, "extracellular", "imaging", "emulator", "neuron"])
def test_native_main_window_close_guards(close_case, monkeypatch, failure):
    # Native Qt and the actual MainWindow.closeEvent are qualified here, not
    # by the isolated fake-window cases above. No Designer construction needed.
    pytest.importorskip("PySide6")
    from PySide6.QtWidgets import QApplication, QMainWindow
    from spikeling_gui import main_window as module
    _, _, transaction, process, token, _ = close_case
    qt_app = QApplication.instance() or QApplication([])
    app = Mock(wraps=qt_app)
    app.quit = Mock()
    window = module.MainWindow(defer_initialisation=True)
    window.extracellular_graph = SimpleNamespace(
        session_recording=SimpleNamespace(writer=None, close_requested=False,
                                          defer_close=Mock(return_value=False)),
        stop_recording=Mock(return_value=failure != "extracellular"),
        recording_state="saved", recording_active=False, recording_detail="test",
    )
    window.imaging_graph = SimpleNamespace(stop_recording=Mock(return_value=failure != "imaging"),
                                         record_flag=False, _save_pending=False)
    window.spikeling_graph = SimpleNamespace(stop_recording=Mock(return_value=failure != "neuron"),
                                           record_flag=False, _recording_save_pending=False,
                                           _diagnostic_stop_pending=False)
    finish = Mock(return_value=failure != "emulator")
    monkeypatch.setattr(module, "FinishRecording", finish)
    monkeypatch.setattr(module, "themed_message_box", Mock())
    window.show()
    try:
        if failure is None:
            shutdown.request_update_shutdown(window, transaction, process, token, app)
            assert authorisation(transaction).exists()
            app.quit.assert_called_once_with()
            assert not window.isVisible()
        else:
            with pytest.raises(tx.TransactionError):
                shutdown.request_update_shutdown(window, transaction, process, token, app)
            assert window.isVisible()
            assert not authorisation(transaction).exists()
            app.quit.assert_not_called()
    finally:
        window.hide()
        window.deleteLater()
