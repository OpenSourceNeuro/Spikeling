"""Qt lifecycle adapter for the extracellular session writer."""
from dataclasses import dataclass, replace
from pathlib import Path
from uuid import uuid4

from PySide6.QtCore import QObject, QTimer

from .acquisition import Capture
from .i18n import tr
from .session_writer import SessionWriter


@dataclass(frozen=True)
class SessionFailure:
    error: str
    accepted_rows: int
    committed_rows: int
    partial: Path
    partial_present: bool | None

    def detail(self):
        committed = tr("Committed rows: %1").replace("%1", f"{self.committed_rows:,}")
        accepted = tr("Accepted rows: %1").replace("%1", f"{self.accepted_rows:,}")
        location = (tr("Partial session: %1") if self.partial_present is True else
                    tr("No partial session found at: %1") if self.partial_present is False else
                    tr("Partial session location (if present): %1")).replace("%1", str(self.partial))
        return f"{tr(self.error)}\n{committed}\n{accepted}\n{location}"


class SessionRecordingController(QObject):
    def __init__(self, graph):
        super().__init__(graph)
        self.graph = graph
        self.writer = None
        self.failure = None
        self.close_requested = False
        self.timer = QTimer(self, interval=50)
        self.timer.timeout.connect(self.poll)

    def start(self, path):
        graph = self.graph
        if (self.writer is not None or self.close_requested
                or graph.recording_state not in ("idle", "saved", "empty", "session_acknowledged")):
            raise RuntimeError("Cannot start a session before the previous recording is resolved")
        capture = Capture(uuid4(), graph.acquisition, graph._next_index)
        self.writer = SessionWriter(path, capture, start_context={
            "filter_sos": None if graph._filter_sos is None else graph._filter_sos.tolist(),
            "filter_zi": None if graph._filter_zi_block is None else graph._filter_zi_block.tolist(),
            "previous_group": graph._group_id,
            "last_group_time_ms": graph._last_event_ms,
            "last_contact_crossing_ms": graph._t_last_detect_ms.tolist(),
            "previous_contact_uV": graph._prev_channel_sample.tolist(),
            "prime_detector": graph._prime_detector,
            "warmup_rows": graph._warmup_rows,
        })
        self.failure = None
        graph.recording_path = path
        graph.recording_stop_reason = ""
        graph.capture = capture
        graph._set_recording_state("armed")
        self.timer.start()

    def offer(self, item):
        if self.writer is None:
            return
        if self.writer.offer(item):
            if self.graph.recording_state == "armed" and self.writer.accepted_end > self.writer.capture.first_index:
                self.graph._set_recording_state("recording")
            if self.writer.accepted_end > self.writer.capture.first_index:
                self.graph.capture = replace(self.graph.capture, end_index=self.writer.accepted_end)
        elif self.graph.recording_active:
            self.graph._set_recording_state("saving", self.writer.error)

    def stop(self, reason):
        if self.writer is None:
            return
        self.writer.stop(reason)
        if self.graph.recording_active:
            self.graph.recording_stop_reason = reason
            self.graph.capture = replace(self.graph.capture, stop_reason=reason)
            self.graph._set_recording_state("saving")

    def defer_close(self):
        """Keep the Qt loop alive until asynchronous finalisation has finished."""
        if self.writer is None:
            return False
        self.close_requested = True
        self.graph.disconnect("Window closed")
        return True

    @property
    def can_acknowledge_failure(self):
        return (self.writer is None and not self.close_requested
                and self.graph.recording_state == "session_failed"
                and self.failure is not None)

    def acknowledge_failure(self, failure):
        """Acknowledge this exact terminal failure; never alter session files."""
        if not self.can_acknowledge_failure or self.failure is not failure:
            return False
        self.graph._set_recording_state("session_acknowledged", failure.detail)
        return True

    def poll(self):
        writer = self.writer
        if writer is None or writer.status not in ("complete", "failed") or not writer.wait(0):
            return
        self.timer.stop()
        self.writer = None
        count = writer.committed_end - writer.capture.first_index
        close_requested = self.close_requested
        self.close_requested = False
        if writer.status == "complete":
            def detail():
                caption = tr("%1 samples").replace("%1", f"{count:,}")
                return caption + "\n" + tr(writer.error) if writer.error else caption

            self.graph._set_recording_state("saved", detail)
        else:
            # Snapshot terminal evidence, not the writer or its in-memory buffers.
            try:
                partial_present = writer.partial.exists()
            except OSError:
                partial_present = None
            self.failure = SessionFailure(
                writer.error, writer.accepted_end - writer.capture.first_index,
                count, writer.partial, partial_present,
            )
            self.graph._set_recording_state("session_failed", self.failure.detail)
        if close_requested:
            if writer.status == "complete":
                QTimer.singleShot(0, self.graph.parent.close)
            else:
                self.graph.parent.extracellular_page.ShowPage()
