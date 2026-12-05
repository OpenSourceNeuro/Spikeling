"""Recording-aware update handoff; only disposable installations and test data.

The native cases use MainWindow.closeEvent with instrumented recording
controllers, not the real acquisition or serialization backends.
"""
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from spikeling_gui.updates import shutdown, transaction as tx, worker
from test_update_activation import ready
from test_update_worker import requested
from test_update_shutdown import close_case, authorisation, assert_refused, request


def pending(window, kind):
    if kind.startswith("extracellular"):
        window.extracellular_graph = SimpleNamespace(
            session_recording=SimpleNamespace(
                writer=object() if kind == "extracellular_writer" else None,
                close_requested=kind == "extracellular_close"),
            recording_active=kind == "extracellular_active",
            recording_state={"extracellular_error": "error",
                             "extracellular_failed": "session_failed",
                             "extracellular_saving": "saving"}.get(kind, "saved"))
    elif kind.startswith("imaging"):
        window.imaging_graph = SimpleNamespace(
            record_flag=kind == "imaging_active", _save_pending=kind == "imaging_save")
    elif kind.startswith("emulator"):
        window.recordflag = kind == "emulator_active"
        window._emulator_save_pending = kind == "emulator_save"
    elif kind.startswith("neuron"):
        window.spikeling_graph = SimpleNamespace(
            record_flag=kind == "neuron_active",
            _recording_save_pending=kind == "neuron_save",
            _diagnostic_stop_pending=kind == "neuron_diagnostic")
    else:
        assert kind == "voltage_protocol"
        window.custom_stimulus_controller = SimpleNamespace(running=True, voltage=True)


@pytest.mark.parametrize("kind", [
    "extracellular_writer", "extracellular_close", "extracellular_active",
    "extracellular_error", "extracellular_failed", "extracellular_saving",
    "imaging_active", "imaging_save", "emulator_active", "emulator_save",
    "neuron_active", "neuron_save", "neuron_diagnostic", "voltage_protocol",
])
def test_pending_state_after_close_guard_refuses_authorisation(close_case, kind):
    window, _, transaction, _, _, binary = close_case
    original_close = window.close

    def late_pending():
        assert original_close()  # The guard already approved the close.
        assert not authorisation(transaction).exists()
        pending(window, kind)  # Simulate a late synchronous close callback.
        return True

    window.close = late_pending
    with pytest.raises(tx.TransactionError, match="finalisation is incomplete"):
        request(close_case)
    assert_refused(close_case)
    assert transaction.read()["state"] == "STAGED"
    assert (binary.parent / "Data/Recordings/session.csv").read_bytes() == b"experiment"


def test_readiness_removed_during_close_refuses_authorisation(close_case):
    window, _, transaction, _, _, _ = close_case
    def finish(event):
        (transaction.lock_dir / worker.WORKER_DIR / "ready.json").unlink()
    window.normal_close.side_effect = finish
    with pytest.raises((tx.TransactionError, OSError)):
        request(close_case)
    assert_refused(close_case)


def test_nested_update_request_cannot_authorise_early(close_case):
    window, app, transaction, _, _, _ = close_case
    def finish(event):
        with pytest.raises(tx.TransactionError, match="already in progress"):
            request(close_case)
        assert not authorisation(transaction).exists()
        app.quit.assert_not_called()
    window.normal_close.side_effect = finish
    request(close_case)
    assert authorisation(transaction).exists()
    app.quit.assert_called_once_with()
    assert window.close_calls == 1


@pytest.mark.parametrize("failure", [None, "extracellular", "imaging", "emulator", "neuron", "protocol"])
def test_native_multi_workspace_handoff(close_case, monkeypatch, failure):
    pytest.importorskip("PySide6")
    from PySide6.QtWidgets import QApplication
    from spikeling_gui import main_window as module

    _, _, transaction, process, token, binary = close_case
    qt_app = QApplication.instance() or QApplication([])
    original_quit_setting = qt_app.quitOnLastWindowClosed()
    app = Mock(wraps=qt_app)
    app.quit = Mock()
    window = module.MainWindow(defer_initialisation=True)
    order = ["extracellular", "imaging", "emulator", "neuron", "protocol"]
    calls = []
    recordings = binary.parent / "Data/Recordings"

    def finish(name, clear):
        assert not authorisation(transaction).exists()
        app.quit.assert_not_called()
        calls.append(name)
        if failure == name:
            if name == "protocol":
                raise OSError("protocol stop failed")
            return False
        if name != "protocol":
            (recordings / (name + ".csv")).write_bytes(name.encode("ascii"))
        clear()
        return True

    extracellular = SimpleNamespace(
        session_recording=SimpleNamespace(writer=None, close_requested=False,
                                          defer_close=Mock(return_value=False)),
        recording_state="recording", recording_active=True, recording_detail="test")
    extracellular.stop_recording = Mock(side_effect=lambda *a, **k: finish(
        "extracellular", lambda: setattr(extracellular, "recording_active", False)))
    window.extracellular_graph = extracellular
    imaging = SimpleNamespace(record_flag=True, _save_pending=False)
    imaging.stop_recording = Mock(side_effect=lambda *a, **k: finish(
        "imaging", lambda: setattr(imaging, "record_flag", False)))
    window.imaging_graph = imaging
    window.recordflag = True
    window._emulator_save_pending = False
    monkeypatch.setattr(module, "FinishRecording", Mock(side_effect=lambda *a: finish(
        "emulator", lambda: setattr(window, "recordflag", False))))
    neuron = SimpleNamespace(record_flag=True, _recording_save_pending=False,
                             _diagnostic_stop_pending=False)
    neuron.stop_recording = Mock(side_effect=lambda *a, **k: finish(
        "neuron", lambda: setattr(neuron, "record_flag", False)))
    window.spikeling_graph = neuron
    controller = SimpleNamespace(running=True, voltage=True)
    controller.stop = Mock(side_effect=lambda: finish(
        "protocol", lambda: setattr(controller, "running", False)))
    window.custom_stimulus_controller = controller
    monkeypatch.setattr(module, "themed_message_box", Mock())
    window.show()
    try:
        if failure is None:
            shutdown.request_update_shutdown(window, transaction, process, token, app)
            assert calls == order
            assert not window.isVisible()
            assert authorisation(transaction).exists()
            app.quit.assert_called_once_with()
            completed = order[:-1]
        else:
            with pytest.raises(tx.TransactionError):
                shutdown.request_update_shutdown(window, transaction, process, token, app)
            assert calls == order[:order.index(failure) + 1]
            assert window.isVisible()
            assert not authorisation(transaction).exists()
            app.quit.assert_not_called()
            completed = order[:order.index(failure)]
        for name in order[:-1]:
            output = recordings / (name + ".csv")
            if name in completed:
                assert output.read_bytes() == name.encode("ascii")
            else:
                assert not output.exists()
        assert (recordings / "session.csv").read_bytes() == b"experiment"
        assert binary.read_bytes() == b"previous application"
        assert transaction.read()["state"] == "STAGED"
        assert not hasattr(window, "_update_close_attempt")
        assert qt_app.quitOnLastWindowClosed() == original_quit_setting
    finally:
        window.hide()
        window.deleteLater()
        qt_app.setQuitOnLastWindowClosed(original_quit_setting)
