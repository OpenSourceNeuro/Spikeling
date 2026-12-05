"""Acknowledgement is not repair: terminal writer evidence remains on disk."""
from dataclasses import replace
from types import SimpleNamespace
from unittest.mock import Mock
from uuid import uuid4

import pytest
from PySide6.QtCore import QObject
from PySide6.QtWidgets import QApplication

from spikeling_gui.features.extracellular.recording_controller import SessionRecordingController
from spikeling_gui.features.extracellular.session_writer import SessionWriter
from spikeling_gui.features.extracellular.session_reader import SessionReader
from spikeling_gui.features.extracellular.acquisition import Capture
from spikeling_gui.updates import shutdown
from test_extracellular_session import acquisition, block


class Graph(QObject):
    def __init__(self):
        super().__init__()
        self.parent = SimpleNamespace(extracellular_page=Mock(), close=Mock())
        self.parent.extracellular_graph = self
        self.recording_state = "saving"
        self.detail = ""
        self.session_recording = SessionRecordingController(self)

    @property
    def recording_active(self):
        return self.recording_state in ("armed", "recording")

    def _set_recording_state(self, state, detail=""):
        self.recording_state, self.detail = state, detail


@pytest.fixture
def graph():
    app = QApplication.instance() or QApplication([])
    result = Graph()
    yield result
    result.session_recording.timer.stop()


def failed(graph, tmp_path, *, joined=True, present=True):
    partial = tmp_path / "test.spikeling.partial"
    if present:
        partial.mkdir()
        (partial / "failure.json").write_bytes(b"diagnostic evidence")
    session = graph.session_recording
    writer = SimpleNamespace(status="failed", wait=Mock(return_value=joined),
                             committed_end=13, accepted_end=17,
                             capture=SimpleNamespace(first_index=10),
                             partial=partial, error="Disk write failed")
    session.writer = writer
    session.poll()
    return writer


def test_failed_writer_not_joined_remains_blocked(graph, tmp_path):
    writer = failed(graph, tmp_path, joined=False)
    session = graph.session_recording
    assert session.writer is writer
    assert not session.can_acknowledge_failure
    assert not session.acknowledge_failure(None)
    assert shutdown._async_recording_pending(graph.parent)
    writer.wait.return_value = True
    session.poll()
    assert session.can_acknowledge_failure


@pytest.mark.parametrize("present", [True, False])
def test_failure_details_and_acknowledgement_are_nonmutating(graph, tmp_path, present):
    writer = failed(graph, tmp_path, present=present)
    session = graph.session_recording
    failure = session.failure
    assert graph.recording_state == "session_failed"
    assert (failure.committed_rows, failure.accepted_rows) == (3, 7)
    assert str(writer.partial) in failure.detail()
    assert failure.partial_present is present
    assert shutdown._async_recording_pending(graph.parent)
    before = {p.relative_to(tmp_path): p.read_bytes() for p in tmp_path.rglob('*') if p.is_file()}
    assert session.acknowledge_failure(failure)
    assert graph.recording_state == "session_acknowledged"
    assert graph.detail() == failure.detail()
    assert not shutdown._recordings_pending(graph.parent)
    assert not session.acknowledge_failure(failure)
    assert {p.relative_to(tmp_path): p.read_bytes() for p in tmp_path.rglob('*') if p.is_file()} == before
    assert writer.partial.exists() is present


@pytest.mark.parametrize("condition", ["writer", "close", "stale", "wrong_state"])
def test_acknowledgement_refuses_invalid_context(graph, tmp_path, condition):
    failed(graph, tmp_path)
    session = graph.session_recording
    failure = session.failure
    if condition == "writer":
        session.writer = object()
    elif condition == "close":
        session.close_requested = True
    elif condition == "stale":
        session.failure = replace(failure)  # same values, different failure identity
    else:
        graph.recording_state = "recording"
    state = graph.recording_state
    assert not session.acknowledge_failure(failure)
    assert graph.recording_state == state


def test_failed_deferred_close_returns_to_scope_without_closing(graph, tmp_path):
    graph.session_recording.close_requested = True
    failed(graph, tmp_path)
    assert not graph.session_recording.close_requested
    assert graph.session_recording.can_acknowledge_failure
    graph.parent.extracellular_page.ShowPage.assert_called_once_with()
    graph.parent.close.assert_not_called()


def test_controller_cannot_start_over_unacknowledged_failure(graph, tmp_path):
    failed(graph, tmp_path)
    with pytest.raises(RuntimeError, match="previous recording"):
        graph.session_recording.start(tmp_path / "new.spikeling")
    assert graph.recording_state == "session_failed"
    assert not (tmp_path / "new.spikeling").exists()


def test_real_writer_failure_retains_readable_partial_after_ack(graph, tmp_path, monkeypatch):
    def fail_publish(writer):
        raise OSError("Injected final publication failure")
    monkeypatch.setattr(SessionWriter, "_publish", fail_publish)
    acq = acquisition()
    writer = SessionWriter(tmp_path / "capture.spikeling", Capture(uuid4(), acq, 10), chunk_rows=4)
    try:
        assert writer.offer(block(acq, 10, 9))
    finally:
        writer.stop()
        assert writer.wait(10)
    assert writer.status == "failed", writer.error
    graph.session_recording.writer = writer
    graph.session_recording.poll()
    before = {p.relative_to(writer.partial): p.read_bytes()
              for p in writer.partial.rglob('*') if p.is_file()}
    assert before and SessionReader(writer.partial).sample_count == 9
    assert graph.session_recording.acknowledge_failure(graph.session_recording.failure)
    assert not writer.target.exists()
    assert SessionReader(writer.partial).sample_count == 9
    assert {p.relative_to(writer.partial): p.read_bytes()
            for p in writer.partial.rglob('*') if p.is_file()} == before


@pytest.mark.parametrize("accept", [False, True])
def test_record_button_confirms_failure_even_without_source(graph, tmp_path, monkeypatch, accept):
    # Native module and actual RecordButton path. Acknowledging never starts a capture.
    from PySide6.QtWidgets import QMessageBox
    from spikeling_gui.features.extracellular import page
    failed(graph, tmp_path)
    graph.source_ready = Mock(return_value=False)
    graph.start_recording = Mock()
    graph.start_session_recording = Mock()
    graph.parent.ui = SimpleNamespace()
    scope = page.Scope(graph.parent)
    scope.refresh_recording = Mock()
    box = Mock()
    box.exec.return_value = QMessageBox.StandardButton.Yes if accept else QMessageBox.StandardButton.No
    dialog = Mock(return_value=box)
    monkeypatch.setattr(page, "themed_message_box", dialog)
    scope.RecordButton()
    dialog.assert_called_once()
    box.setDefaultButton.assert_called_once_with(QMessageBox.StandardButton.No)
    graph.source_ready.assert_not_called()
    graph.start_recording.assert_not_called()
    graph.start_session_recording.assert_not_called()
    assert graph.recording_state == ("session_acknowledged" if accept else "session_failed")


@pytest.mark.parametrize("method", ["start_recording", "start_session_recording"])
def test_scope_cannot_start_before_ack(graph, tmp_path, method):
    from spikeling_gui.features.extracellular.scope import ExtraCellularGraph
    failed(graph, tmp_path)
    graph.source_ready = Mock(return_value=True)
    assert not getattr(ExtraCellularGraph, method)(graph, tmp_path / "new.spikeling")
    graph.source_ready.assert_not_called()
    assert graph.recording_state == "session_failed"


def test_ordinary_close_refuses_unacknowledged_failure(graph, tmp_path, monkeypatch):
    from spikeling_gui import main_window
    from PySide6.QtGui import QCloseEvent
    failed(graph, tmp_path)
    graph.recording_detail = graph.detail()
    graph.stop_recording = Mock()
    window = main_window.MainWindow(defer_initialisation=True)
    window.extracellular_graph = graph
    window.extracellular_page = Mock()
    monkeypatch.setattr(main_window, "themed_message_box", Mock())
    event = QCloseEvent()
    try:
        window.closeEvent(event)
        assert not event.isAccepted()
        window.extracellular_page.ShowPage.assert_called_once_with()
        graph.stop_recording.assert_not_called()
    finally:
        window.hide()
        window.deleteLater()


def test_update_guard_requires_ack_then_allows_normal_close(graph, tmp_path):
    failed(graph, tmp_path)
    window = graph.parent
    window._update_close_attempt = shutdown._CloseAttempt()
    event = Mock()
    normal = Mock()
    shutdown.guard_close(window, event, normal)
    normal.assert_not_called()
    event.ignore.assert_called_once()
    assert not window._update_close_attempt.approved
    assert graph.session_recording.acknowledge_failure(graph.session_recording.failure)
    window._update_close_attempt = shutdown._CloseAttempt()
    event = Mock()
    event.isAccepted.return_value = True
    shutdown.guard_close(window, event, normal)
    normal.assert_called_once_with(event)
    assert window._update_close_attempt.approved
    event.ignore.assert_not_called()


def test_native_scope_controls_acknowledge_without_source(tmp_path, monkeypatch):
    from PySide6.QtWidgets import QMessageBox
    from spikeling_gui.features.extracellular import page
    from spikeling_gui.main_window import MainWindow
    app = QApplication.instance() or QApplication([])
    window = MainWindow()
    graph = window.extracellular_graph
    session = graph.session_recording
    ui = window.ui
    button = ui.ExtraCellular_DataRecording_Record_pushButton
    try:
        writer = failed(graph, tmp_path)
        assert not graph.source_ready()
        assert button.isEnabled()
        assert not ui.ExtraCellular_RecordingFormat_comboBox.isEnabled()
        assert not ui.ExtraCellular_DataRecording_RecordFolder_value.isEnabled()
        assert ui.ExtraCellular_DataRecording_RecordFolderDir_pushButton.isEnabled()
        assert str(writer.partial) in button.toolTip()
        box = Mock()
        box.exec.return_value = QMessageBox.StandardButton.No
        monkeypatch.setattr(page, "themed_message_box", Mock(return_value=box))
        button.click()
        assert graph.recording_state == "session_failed"
        box.exec.return_value = QMessageBox.StandardButton.Yes
        button.click()
        assert graph.recording_state == "session_acknowledged"
        assert not graph.recording_active and session.writer is None
        assert ui.ExtraCellular_RecordingFormat_comboBox.isEnabled()
        assert ui.ExtraCellular_DataRecording_RecordFolder_value.isEnabled()
        assert str(writer.partial) in ui.ExtraCellular_SelectedFolderLabel.toolTip()
        assert (writer.partial / "failure.json").read_bytes() == b"diagnostic evidence"
    finally:
        if session.can_acknowledge_failure:
            session.acknowledge_failure(session.failure)
        window.close()
        window.deleteLater()
        app.processEvents()
