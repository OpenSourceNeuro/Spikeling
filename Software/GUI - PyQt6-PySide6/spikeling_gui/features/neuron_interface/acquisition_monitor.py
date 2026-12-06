# SPDX-License-Identifier: GPL-3.0-or-later
"""Opt-in, non-blocking board diagnostics; never gate the scientific stream."""
from datetime import datetime, timezone
from time import monotonic

from PySide6.QtCore import QObject, QTimer, Qt
from PySide6.QtWidgets import QPushButton, QMessageBox

from spikeling_gui.appearance.dialogs import themed_message_box
from spikeling_gui.hardware.acquisition_diagnostics import (
    AcquisitionSnapshot, FIELDS, VERSION, counter_delta, request_command,
)
from spikeling_gui.hardware.connection_supervisor import ConnectionState

TIMEOUT_MS = 1000


def utc_now():
    return datetime.now(timezone.utc).isoformat()


def unavailable(reason):
    return {"status": reason, "counters": None}


def recording_integrity(start, stop):
    """The snapshots bracket host capture only approximately, not device ticks."""
    delta = None
    if (start.get("status") == stop.get("status") == "received"
            and start["connection_generation"] == stop["connection_generation"]):
        a, b = (AcquisitionSnapshot(item["request_id"], tuple(item["counters"][key] for key in FIELDS))
                for item in (start, stop))
        delta = counter_delta(a, b)
    return {
        "protocol_version": VERSION,
        "start_snapshot": start,
        "stop_snapshot": stop,
        "counter_delta": delta,
        "delta_assumption": "same_boot_unverified" if delta is not None else None,
        "snapshot_alignment": "approximate_host_recording_boundaries",
        "continuity_verified": False,
    }


class AcquisitionMonitor(QObject):
    """One outstanding request, scoped to the current validated serial link.

    IDs are not reused within a connection: if exhausted, reconnect explicitly.
    The protocol has no boot nonce, so even matching replies cannot prove that
    two snapshots belong to the same board boot.
    """

    def __init__(self, graph, manager):
        super().__init__(graph)
        self.graph = graph
        self.manager = manager
        self.generation = 0
        self.next_id = 0
        self.used_ids = set()
        self.pending = None
        self.dialog = None
        self.timer = QTimer(self)
        self.timer.setSingleShot(True)
        self.timer.timeout.connect(self._timeout)
        manager.acquisition_diagnostics_received.connect(self.receive)
        manager.connection_changed.connect(self.connection_changed)
        graph.supervisor.state_changed.connect(self.state_changed)
        ui = graph.ui
        self.button = QPushButton(ui.Spikeling_DataRecording_Record_lempty_frame)
        self.button.setObjectName("Spikeling_AcquisitionDiagnosticsButton")
        self.button.setFont(ui.Spikeling_DataRecording_Folder_pushButton.font())
        # Override only geometry and typography; inherit themed state colours.
        self.button.setStyleSheet(
            "QPushButton#Spikeling_AcquisitionDiagnosticsButton {"
            " padding: 0px; font-size: 9pt; font-weight: normal; }"
        )
        self.button.setFixedHeight(20)
        # Match the Open folder / Record column and avoid the default Qt margins
        # consuming the height of the recording status row.
        ui.verticalLayout_16.setSpacing(0)
        ui.verticalLayout_16.setContentsMargins(10, 0, 0, 0)
        ui.verticalLayout_16.addWidget(self.button)
        # The generated form fixes this panel at 100 px. Allow three full rows
        # and let the existing fixed vertical size policy follow its size hint.
        ui.Spikeling_DataRecording_box.setMaximumHeight(16777215)
        ui.Spikeling_DataRecording_box.setMinimumHeight(110)
        self.button.clicked.connect(self.open_dialog)
        self.retranslate()
        self.refresh()

    def ready(self):
        return self.manager.is_open and self.graph.supervisor.state is ConnectionState.CONNECTED

    def refresh(self):
        self.button.setEnabled(self.ready() and self.pending is None
                               and not self.graph.record_flag
                               and not self.graph._diagnostic_stop_pending)

    def retranslate(self):
        self.button.setText(self.tr("Diagnostics"))
        self.button.setToolTip(self.tr("Request board acquisition diagnostics when not recording. "
                                       "Counters do not verify sample delivery."))
        if self.dialog is not None:
            self.dialog.close()

    def connection_changed(self, connected):
        self.generation += 1
        self.used_ids.clear()
        self.cancel("connection_changed")
        if self.dialog is not None:
            self.dialog.close()
        self.refresh()

    def state_changed(self, state):
        if state is not ConnectionState.CONNECTED:
            self.cancel("connection_changed")
        self.refresh()

    def request(self, callback, sample_count=None):
        """Complete via callback, including on failure/timeout. No nested event loop."""
        self.cancel("superseded")
        if not self.ready():
            callback(unavailable("not_connected"))
            return
        if len(self.used_ids) == 256:
            callback(unavailable("request_ids_exhausted"))
            return
        while self.next_id in self.used_ids:
            self.next_id = (self.next_id + 1) & 0xff
        request_id = self.next_id
        self.next_id = (request_id + 1) & 0xff
        self.used_ids.add(request_id)
        entry = {
            "request_id": request_id, "connection_generation": self.generation,
            "requested_utc": utc_now(),
            "host_samples_at_request": sample_count() if sample_count else None,
        }
        pending = (entry, callback, sample_count, monotonic() + TIMEOUT_MS / 1000)
        self.pending = pending
        self.timer.start(TIMEOUT_MS)
        self.refresh()
        if not self.manager.write(request_command(request_id)) and self.pending is pending:
            self.cancel("write_failed")

    def _finish(self, status, snapshot=None):
        pending = self.pending
        if pending is None:
            return
        self.pending = None
        self.timer.stop()
        entry, callback, sample_count, _ = pending
        entry.update(status=status, counters=snapshot.as_dict() if snapshot else None)
        if snapshot is not None:
            entry.update(received_utc=utc_now(),
                         host_samples_at_response=sample_count() if sample_count else None)
        self.refresh()
        callback(entry)

    def cancel(self, reason):
        self._finish(reason)

    def _timeout(self):
        self.cancel("timeout")

    def receive(self, snapshot):
        if self.pending is None:
            return
        entry, _, _, deadline = self.pending
        if (not self.ready() or entry["connection_generation"] != self.generation):
            self.cancel("connection_changed")
        elif monotonic() > deadline:
            self.cancel("timeout")
        elif snapshot.request_id == entry["request_id"]:
            self._finish("received", snapshot)

    def open_dialog(self):
        if (not self.ready() or self.pending is not None or self.graph.record_flag
                or self.graph._diagnostic_stop_pending):
            return
        if self.dialog is not None:
            self.dialog.close()
        dialog = themed_message_box(self.graph.parent, self.tr("Acquisition diagnostics"),
                                    self.tr("Requesting diagnostic counters…"), QMessageBox.Icon.Information)
        self.dialog = dialog
        dialog.finished.connect(lambda _result: self._dialog_closed(dialog))
        dialog.setWindowModality(Qt.WindowModality.NonModal)
        dialog.show()
        self.request(lambda result: self._show_result(dialog, result))

    def _dialog_closed(self, dialog):
        if self.dialog is dialog:
            self.dialog = None
        dialog.deleteLater()

    def _show_result(self, dialog, result):
        if self.dialog is not dialog:
            return
        if result["status"] == "request_ids_exhausted":
            dialog.setText(self.tr("Diagnostic request IDs exhausted for this connection. "
                                   "Disconnect and reconnect to request more diagnostics."))
            return
        if result["status"] != "received":
            dialog.setText(self.tr("Diagnostics unavailable. Firmware may not support BDG, "
                                   "or the response was not received. Scientific acquisition is unaffected."))
            return
        counters = result["counters"]
        labels = (
            self.tr("Complete sample write returns"), self.tr("Zero-byte sample writes"),
            self.tr("Short sample writes"), self.tr("Complete status write returns"),
            self.tr("Zero-byte status writes"), self.tr("Short status writes"),
            self.tr("Capacity-skipped status responses"), self.tr("Omitted solver samples"),
            self.tr("Discarded VC wall periods"), self.tr("Synapse 1 counter overflow"),
            self.tr("Synapse 2 counter overflow"),
        )
        text = "\n".join(f"{label}: {counters[key]:,}" for key, label in zip(FIELDS, labels))
        dialog.setText(self.tr("Cumulative board counters (since startup)") + "\n\n" + text + "\n\n" +
                       self.tr("Write returns do not confirm host delivery. Zero errors do not verify recording continuity."))
