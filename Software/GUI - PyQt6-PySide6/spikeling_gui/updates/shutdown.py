"""One-shot recording-aware close handshake; no public installer entry point.

The caller must enforce ordinary-instance exclusion before using this bridge.
No authorisation is issued from a normal or asynchronously repeated close.
"""
from __future__ import annotations

from dataclasses import dataclass

from . import worker
from .transaction import TransactionError


@dataclass
class _CloseAttempt:
    in_close: bool = False
    approved: bool = False
    error: Exception | None = None


def _async_recording_pending(window):
    graph = getattr(window, "extracellular_graph", None)
    if graph is None:
        return False
    session = graph.session_recording
    return (session.writer is not None or session.close_requested
            or graph.recording_state in ("saving", "session_failed"))


def _recordings_pending(window):
    """Check state again after normal close hooks (which can run modal dialogs)."""
    if _async_recording_pending(window):
        return True
    extracellular = getattr(window, "extracellular_graph", None)
    if extracellular is not None and (extracellular.recording_active
                                     or extracellular.recording_state == "error"):
        return True
    imaging = getattr(window, "imaging_graph", None)
    if imaging is not None and (imaging.record_flag or imaging._save_pending):
        return True
    if getattr(window, "recordflag", False) or getattr(window, "_emulator_save_pending", False):
        return True
    graph = getattr(window, "spikeling_graph", None)
    if graph is not None and (graph.record_flag or graph._recording_save_pending
                             or graph._diagnostic_stop_pending):
        return True
    controller = getattr(window, "custom_stimulus_controller", None)
    return bool(controller is not None and controller.running and controller.voltage)


def guard_close(window, event, normal_close):
    """Run unchanged normal close guards; only an explicit update may approve."""
    attempt = getattr(window, "_update_close_attempt", None)
    if attempt is None:
        normal_close(event)
        return
    if attempt.in_close:
        event.ignore()
        return
    attempt.in_close = True
    attempt.approved = False
    try:
        # Do not let defer_close() schedule an ordinary, delayed window.close
        # during an update. The user must finish asynchronous saving first.
        if _async_recording_pending(window):
            raise TransactionError("Finish the extracellular session save before updating")
        normal_close(event)
        if event.isAccepted():
            if _recordings_pending(window):
                raise TransactionError("Recording or protocol finalisation is incomplete")
            attempt.approved = True
    except Exception as error:
        attempt.error = error
        event.ignore()
    finally:
        attempt.in_close = False


def request_update_shutdown(window, transaction, process, token, app):
    """Authorise exactly one successful, synchronous recording-aware close.

    The worker must already be ready. Disable implicit quit-on-last-window
    during the close so a failed authorisation can leave the window available.
    No retry is queued. A veto or failed authorisation leaves the worker
    unauthorised; its existing timeout or owner-exit check handles that case.
    This bridge remains disconnected from InstallUpdate until qualification.
    """
    if getattr(window, "_update_close_attempt", None) is not None:
        raise TransactionError("An update shutdown attempt is already in progress")
    if not window.isVisible():
        raise TransactionError("Update shutdown requires the visible main window")
    if _async_recording_pending(window):
        raise TransactionError("Finish the extracellular session save before updating")
    worker.require_ready(transaction, token, process)
    attempt = _CloseAttempt()
    quit_on_close = app.quitOnLastWindowClosed()
    app.setQuitOnLastWindowClosed(False)
    window._update_close_attempt = attempt
    authorised = False
    try:
        closed = window.close()
        if not closed or not attempt.approved or attempt.error is not None:
            raise TransactionError("Update shutdown was not accepted") from attempt.error
        # Close returned synchronously; do not process Qt events between this
        # check and authorisation. An exited worker cannot be authorised.
        if _recordings_pending(window):
            raise TransactionError("Recording or protocol finalisation is incomplete")
        worker.require_ready(transaction, token, process)
        worker.authorise_shutdown(transaction, token)
        authorised = True
    finally:
        del window._update_close_attempt
        try:
            if not authorised and not window.isVisible():
                window.show()
        finally:
            app.setQuitOnLastWindowClosed(quit_on_close)
    # Only after successful close and durable authorisation. The worker still
    # waits for actual owner exit before touching the installation.
    app.quit()
