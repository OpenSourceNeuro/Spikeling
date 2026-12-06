"""
Spikeling Graph Module

This module provides functionality for plotting and recording data from the Spikeling device.
It handles serial communication, data visualization, and data export.
"""

from PySide6.QtCore import QCoreApplication, QEvent, QObject, QTimer, Qt, QSignalBlocker
from PySide6.QtWidgets import QMessageBox
from spikeling_gui.widgets.recording import prepare_recording
from spikeling_gui.widgets.sliders import SliderBinding

import pyqtgraph as pg
from pathlib import Path

import numpy as np

from spikeling_gui.appearance.theme_manager import theme_manager
from spikeling_gui.appearance.palette import DarkSolarized
import os
from spikeling_gui.hardware.serial_manager import serial_manager, describe_ownership
from spikeling_gui.plotting.graph_core import RingBuffer, configure_scope, safe_reconnect

from spikeling_gui.stimulus_schedule import NO_STEP, VOLTAGE_LOOP_COLUMN, save_step_channels
from spikeling_gui.recording_metadata import RecordingMetadata, drug_setting, write_recording
from spikeling_gui.hardware.connection_supervisor import ConnectionState, SpikelingConnectionSupervisor
from spikeling_gui.hardware.spikeling_discovery import discover_spikeling_ports
from .acquisition_monitor import AcquisitionMonitor, recording_integrity, unavailable
from .experiment_observer import ExperimentObserver
from .experiment_history import ExperimentHistory

serial_port = serial_manager

# Constants
SAMPLE_INTERVAL = 0.1
TIME_WINDOW = 2000
TIME_WINDOW_DISPLAY = 250
VM_MIN, VM_MAX = -100, 40 # Membrane potential
CURRENT_MIN, CURRENT_MAX = -100, 100 # Current-clamp current, arbitrary units
VC_CURRENT_MIN, VC_CURRENT_MAX = -2.0, 2.0 # Voltage-clamp current, nanoamperes
STIMULUS_MIN, STIMULUS_MAX = -100.0, 100.0 # Stimulus amplitude, percentage
N_STREAM_CHANNELS = 8

# Suppress redundant serial writes when the custom stimulus value is unchanged
# (a 50 % duty square wave then costs 2 writes per period instead of ~10 000).

class ScopeOverlay(pg.ViewBox):
    """Draw linked traces while the main ViewBox handles mouse drags."""

    def mouseDragEvent(self, event, axis=None):
        event.ignore()


class SpikelingGraph(QObject):
    """
    Class for handling Spikeling device data visualization and recording.

    This class manages the connection to the Spikeling device, data acquisition,
    plotting, and recording of the data to CSV files.
    """
    def __init__(self, parent):
        super().__init__(parent)
        self.parent = parent
        self.ui = parent.ui

        # --- Data buffers (always exist, pre-filled with zeros) ---
        self._bufsize = int(TIME_WINDOW / SAMPLE_INTERVAL)
        self.databuffers = [RingBuffer(self._bufsize) for _ in range(N_STREAM_CHANNELS)]

        # state
        self.data = [0.0] * 8
        self.last_valid_data = None
        self.record_flag = False
        # Recording storage is independent of the rolling plot buffers.
        self.spikeling_data = [[] for _ in range(9)]
        self._scheduled_step_channels = [[], [], []]
        self._command_voltage = []
        self._voltage_loop_starts = []
        self._voltage_step_channels = [[], [], []]
        self._recording_save_pending = False
        self._diagnostic_stop_pending = False
        self._current_save_path = None
        self._recording_error = ""
        self._recording_stop_reason = ""
        self._experiment_stop_pending = None
        self._recording_result = None
        self.stim_counter = 0
        # Secondary plotting areas.
        self.current_plots = None
        self.stimulus_plots = None

        # Default display mode is current clamp.
        self.voltage_clamp_display = False

        # Prevent duplicate resize-signal connections.
        self._resize_connected = False


        # Set SerialFlag in parent for use in Page101
        self.parent.SerialFlag = False

        # Initialize attributes that will be set later
        self.df_Stim = None
        self.df_yStim = None


        # Timer for GUI updates
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_plot)
        self.ui.Spikeling_Oscilloscope_widget.viewport().installEventFilter(self)

        # Serial manager signals
        serial_manager.sample_received.connect(self.on_data_received)
        serial_manager.connection_changed.connect(self.on_connection_changed)
        serial_manager.command_stream_fault.connect(
            self._on_command_stream_fault
        )
        serial_manager.error_occurred.connect(self.on_error)
        self.setup_auto_connection()
        self.acquisition_monitor = AcquisitionMonitor(self, serial_manager)
        self._refresh_connection_caption()

    # -------------------------------------------------------------------------
    # Connection Management
    # -------------------------------------------------------------------------
    def connect_device(self):
        """Connect only to the device explicitly chosen in the COM selector."""
        selected = self.ui.Spikeling_SelectPortComboBox.currentData()
        candidates = discover_spikeling_ports()
        port = next((p for p in candidates if selected is not None
                     and p.port_name == selected.port_name
                     and p.serial_number == selected.serial_number), None)
        if port is None:
            self.populate_port_combobox()
            with QSignalBlocker(self.ui.Spikeling_ConnectButton):
                self.ui.Spikeling_ConnectButton.setChecked(False)
            self.supervisor.manual_action_required.emit(
                self.tr("Select an available Spikeling COM port before clicking Connect.")
            )
            return
        if getattr(serial_manager, "command_stream_uncertain", False) is True:
            # Recovery is explicitly authorised by the operator.
            # Opening the serial port is not a verified board reset.
            if (self.supervisor.state is not ConnectionState.IDLE
                    or serial_manager.is_open):
                with QSignalBlocker(self.ui.Spikeling_ConnectButton):
                    self.ui.Spikeling_ConnectButton.setChecked(False)
                return

            answer = QMessageBox.question(
                self.parent,
                self.tr("Serial command recovery"),
                self.tr(
                    "The previous command transmission was incomplete. "
                    "Disconnect and fully reset the affected board, including "
                    "any independent power supply, before reconnecting. "
                    "Have you completed the board reset?"
                ),
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No,
            )

            if (answer != QMessageBox.StandardButton.Yes
                    or not serial_manager.acknowledge_board_reset()):
                with QSignalBlocker(self.ui.Spikeling_ConnectButton):
                    self.ui.Spikeling_ConnectButton.setChecked(False)
                return

        if self.supervisor.start(port):
            self.ui.Spikeling_SelectPortComboBox.setEnabled(False)
            self._refresh_connection_caption()

    def disconnect_device(self):
        """Called when connect button is unchecked."""
        # user-initiated disconnect must not trigger auto-reconnect
        controller = getattr(self.parent, "custom_stimulus_controller", None)

        if controller is not None and controller.running:
            fault = (
                getattr(serial_manager, "command_stream_uncertain", False)
                is True
            )

            # Retain the previous voltage restoration policy, but
            # never restore through a latched command stream.
            controller.stop(
                send=bool(controller.voltage and not fault),
                reason="transport_uncertain" if fault else "user_disconnected",
            )

        if self.record_flag or self._diagnostic_stop_pending:
            self.stop_recording(reason="Disconnected")

        self.supervisor.stop()
        self.ui.Spikeling_Speed_slider.setEnabled(False)
        with QSignalBlocker(self.ui.Spikeling_ConnectButton):
            self.ui.Spikeling_ConnectButton.setChecked(False)
        self.populate_port_combobox()
        if self._disconnect_dialog is not None:
            self._disconnect_dialog.close()
            self._disconnect_dialog = None

        self.cleanup()
        if self.stimulus_plots is not None:
            self.stimulus_plots.clear()
        self.parent.SerialFlag = False

        if serial_port.is_open:
            serial_port.write('CON' + '\n')

        self._refresh_connection_caption()

    def on_connection_changed(self, is_connected: bool):
        """
        Reflect the serial manager state on the connect button.

        Parameters
        ----------
        is_connected : bool
            New port state reported by the manager.

        Notes
        -----
        An unexpected close must not call :meth:`disconnect_device`: that is
        the user-initiated path and it stops the supervisor, which would
        disable hot-plug recovery permanently. Unexpected losses reach the
        supervisor through ``device_lost`` instead.
        """
        button = self.ui.Spikeling_ConnectButton
        was_blocked = button.blockSignals(True)
        # A lost USB link does not cancel the user-authorised connection session.
        button.setChecked(self.supervisor.state is not ConnectionState.IDLE)
        button.blockSignals(was_blocked)

        if not is_connected:
            fault = (
                getattr(serial_manager, "command_stream_uncertain", False)
                is True
            )

            controller = getattr(
                self.parent, "custom_stimulus_controller", None
            )

            # Preserve the event before publishing the recording.
            # The controller's own connection callback is idempotent.
            if controller is not None and controller.running:
                controller.stop(
                    send=False,
                    reason="transport_uncertain" if fault else "connection_lost",
                )

            if self.record_flag or self._diagnostic_stop_pending:
                reason = (
                    "Serial command stream uncertain"
                    if fault else "Connection lost"
                )
                self.stop_recording(reason=reason)
            if self.timer.isActive():
                self.timer.stop()
            self.parent.SerialFlag = False

    def on_error(self, message: str):
        """Report errors without cancelling the supervisor's recovery session."""
        print("Serial error:", message)



    # -------------------------------------------------------------------------
    # Data Handling
    # -------------------------------------------------------------------------
    def _on_command_stream_fault(self, reason):
        """Freeze capture provenance before queued connection teardown.

        This handler performs no publication, dialogs or serial writes.
        """
        if not self.record_flag:
            return

        metadata = self._recording_metadata

        if metadata is None:
            return

        metadata.finish(
            "Serial command stream uncertain",
            len(self.spikeling_data[1]),
            decoder_rejections=getattr(
                serial_manager, "scientific_candidates_rejected", None
            ),
        )

    def on_data_received(self, data: list, command_mv=None):
        """Store each valid packet once for plotting and once for recording."""

        if getattr(serial_manager, "command_stream_uncertain", False) is True:
            return

        # A confirmed incompatibility has already frozen the capture count.
        # Wait for the deferred termination before processing another packet.
        if getattr(self, "_experiment_stop_pending", None) is not None:
            return

        if data is None or len(data) != N_STREAM_CHANNELS:
            return

        try:
            values = [float(value) for value in data]
        except (TypeError, ValueError):
            return

        if not all(np.isfinite(value) for value in values):
            return

        self.last_valid_data = values

        # One sample per channel enters the rolling display buffers.
        for index, value in enumerate(values):
            self.databuffers[index].append(value)

        controller = getattr(self.parent, "custom_stimulus_controller", None)
        voltage_protocol = controller is not None and controller.running and controller.voltage
        ready = not voltage_protocol or controller.voltage_sample_ready(command_mv)
        scheduled = controller.scheduled_step() if controller is not None and ready else NO_STEP
        voltage_loop_start = voltage_protocol and ready and controller.voltage_loop_start()
        if self.record_flag:
            # Keep one recording consistent in clamp mode and membrane model.
            if self._recording_mode() != self._recording_mode_at_start:
                self.stop_recording(reason="Clamp mode/model changed")
                if controller is not None and ready:
                    controller.advance_after_packet()
                return

            if voltage_loop_start and self._recording_metadata is not None:
                self._recording_metadata.observe(len(self.spikeling_data[1]), self._recording_settings())

            # One sample per channel enters the recording storage.
            for index, value in enumerate(values):
                self.spikeling_data[index + 1].append(value)
            if self._recording_mode_at_start[0]:
                self._command_voltage.append(np.nan if command_mv is None else command_mv)
            self._voltage_loop_starts.append(int(voltage_loop_start))
            intensity_step, voltage_step = (NO_STEP, scheduled) if voltage_protocol else (scheduled, NO_STEP)
            for channel, value in zip(self._scheduled_step_channels, intensity_step):
                channel.append(value)
            for channel, value in zip(self._voltage_step_channels, voltage_step):
                channel.append(value)

        if controller is not None and ready:
            controller.advance_after_packet()


    def eventFilter(self, watched, event):
        """Zoom the shared time axis before Qt routes wheel input to the scene."""
        if event.type() != QEvent.Type.Wheel or self.current_plots is None:
            return super().eventFilter(watched, event)

        # Some trackpads supply only pixel deltas. The graphics scene's
        # wheel event exposes an angle delta, losing that input.
        delta = event.angleDelta().y() or event.pixelDelta().y()
        if not delta:
            return super().eventFilter(watched, event)

        scope = self.ui.Spikeling_Oscilloscope_widget
        view = scope.getViewBox()
        cursor = view.mapSceneToView(scope.mapToScene(event.position().toPoint()))
        left, right = view.viewRange()[0]
        anchor_x = max(left, min(right, cursor.x()))
        view.scaleBy(x=0.75 ** (delta / 120.0), center=(anchor_x, cursor.y()))
        event.accept()
        return True

    def update_plot(self):
        """Main loop: called periodically by QTimer."""
        try:
            self.plot_curve()
        except Exception as e:
            print(f"Error in update_plot: {e}")



    # -------------------------------------------------------------------------
    # Initialization Methods
    # -------------------------------------------------------------------------
    def set_init_parameters(self):
        """
        Initialize parameters for Spikeling plotting.
        """
        self.trigger = 0
        self.last_valid_data = None  # Reset the last valid data
        self.ui.Spikeling_Oscilloscope_widget.clear()

        # Buffers for Vm, current and stimulus
        self._bufsize = int(TIME_WINDOW / SAMPLE_INTERVAL)

        # Initialize data buffers
        self._bufsize = int(TIME_WINDOW / SAMPLE_INTERVAL)
        for buffer in self.databuffers:
            buffer.fill_with(0.0)
        self.x = np.linspace(-TIME_WINDOW, 0.0, self._bufsize)

        self._refresh_connection_caption()

    def _refresh_connection_caption(self):
        state = self.supervisor.state
        if state is ConnectionState.CONNECTED:
            caption = self.tr("Connected")
        elif state is ConnectionState.LOST:
            caption = self.tr("Reconnecting...")
        elif state is ConnectionState.SEARCHING:
            caption = self.tr("Connecting...")
        else:
            caption = self.tr("Connect Spikeling Screen")
        self.ui.Spikeling_ConnectButton.setText(caption)

    def _trace_pharm_status(self, receptor1, receptor2, flags, gain1, gain2):
        """Optional read-only diagnostic. Gain values are effective model units."""
        if self.supervisor.state is not ConnectionState.CONNECTED:
            return
        state = (receptor1, receptor2, flags, gain1, gain2)
        if state != self._last_pharm_trace:
            self._last_pharm_trace = state
            names = ("Legacy", "AMPA", "GABAA")
            print(f"[PHS] syn1={names[receptor1]} gain1={gain1:.2f} "
                  f"syn2={names[receptor2]} gain2={gain2:.2f} flags=0x{flags:02X}", flush=True)

    def _clear_reconcile_group(self, group):
        if group == 1:
            self._operating_candidates.clear()
        from .override_reconciliation import FIELDS
        for name, *_ in FIELDS[group]:
            self._reconcile_candidates.pop(name, None)

    def _present_physical_readouts(self, group, values=None, ownership=None):
        from .physical_readouts import present_physical_readouts
        present_physical_readouts(self.parent, group, values, ownership)

    def _reset_numerical_status(self):
        self._experiment_observer = ExperimentObserver()
        self._readout_owner_request = {0: None, 1: None}
        self._readout_poll = None
        self._reconcile_revision = None
        self._reconcile_candidates = {}
        self._operating_candidates = {}
        self.numerical_status = {0: None, 1: None}
        self._numerical_pending = {0: None, 1: None}
        self._numerical_misses = {0: 0, 1: 0}
        self._numerical_group = 0

    def request_numerical_status(self):
        if self.supervisor.state is not ConnectionState.CONNECTED or not serial_manager.is_open:
            return
        group = self._numerical_group
        self._numerical_group = 1 - group
        if self._numerical_pending[group] is not None:
            self._numerical_misses[group] += 1
            self._clear_reconcile_group(group)
        if self._numerical_misses[group] >= 3:
            if self.numerical_status[group] is not None and self._numerical_trace:
                print(f"[numerical:{group}] unavailable", flush=True)
            self.numerical_status[group] = None
            self._clear_reconcile_group(group)
            self._present_physical_readouts(group)
        self._numerical_request_id = (self._numerical_request_id + 1) & 0xFF
        self._numerical_pending[group] = self._numerical_request_id
        self._readout_owner_request[group] = self._ownership_request_id

        if group == 1:
            self._experiment_observer.expect_numerical(
                self._numerical_request_id
            )

        accepted = serial_manager.write(
            f"BNV {self._numerical_request_id} {group}\n"
        )

        if group == 1 and not accepted:
            self._experiment_observer.reject()

    def _apply_numerical_status(self, request_id, group, state):
        if (self.supervisor.state is not ConnectionState.CONNECTED or group not in (0, 1)
                or request_id != self._numerical_pending[group]):
            return
        self._numerical_pending[group] = None
        self._numerical_misses[group] = 0
        changed = state != self.numerical_status[group]
        self.numerical_status[group] = state

        if group == 1:
            self._experiment_observer.accept_numerical(
                request_id,
                state,
                serial_manager.operating_context_revision,
            )

            if self.record_flag:
                self._observe_recording_context()

            self._observe_custom_playback_context()

        # Display only if the ownership response for the same polling round arrived.
        # BOW and BNV are separate observations, not an atomic board snapshot.
        if (self._readout_poll is not None and
                self._readout_poll == self._readout_owner_request[group] == self._ownership_request_id):
            # BOW and BNV share a poll, but not an atomic snapshot. Any
            # intervening mutating write invalidates the pair for reconciliation.
            if self._reconcile_revision == serial_manager.control_write_revision:
                from .override_reconciliation import reconcile_group
                if group == 1:
                    from .operating_reconciliation import reconcile_operating_state
                    if reconcile_operating_state(self, state, self.ownership_status,
                                                 self._operating_candidates, self._reconcile_revision):
                        self._reconcile_candidates.pop("patch_clamp_binding", None)
                reconcile_group(self.parent, group, state, self.ownership_status,
                                self._reconcile_candidates, self._reconcile_revision,
                                noise_amplitude_known=serial_manager.noise_amplitude_known)
            else:
                self._clear_reconcile_group(group)
            self._present_physical_readouts(group, state, self.ownership_status)
        else:
            self._clear_reconcile_group(group)
            self._present_physical_readouts(group)
        if changed and self._numerical_trace:
            print(f"[numerical:{group}] " + " ".join(
                f"{key}={value:.7g}" if isinstance(value, float) else f"{key}={value}"
                for key, value in state.items()), flush=True)

    def _sync_ownership_polling(self):
        """Begin polling only on a validated connection; discard stale state on loss."""
        self._reset_numerical_status()
        for group in (0, 1):
            self._present_physical_readouts(group)
        self.ownership_status = None
        self._last_pharm_trace = None
        self._pending_ownership_request = None
        self._ownership_misses = 0
        if self.supervisor.state is ConnectionState.CONNECTED:
            self._ownership_timer.start()
            self.request_ownership_status()
        else:
            self._ownership_timer.stop()

    def _observe_custom_playback_context(self):
        controller = getattr(
            self.parent, "custom_stimulus_controller", None
        )

        if controller is not None and controller.running:
            controller.observe_operating_context()

    def request_ownership_status(self):
        if self.supervisor.state is not ConnectionState.CONNECTED or not serial_manager.is_open:
            return

        # Periodic polling also exposes expired or missing observations,
        # including when no scientific samples are arriving.
        self._observe_custom_playback_context()
        if self._pending_ownership_request is not None:
            self._ownership_misses += 1
        if self._ownership_misses >= 3:
            if self.ownership_status is not None and self._ownership_trace:
                print("[ownership] unavailable", flush=True)
            self.ownership_status = None
            for group in (0, 1):
                self._present_physical_readouts(group)
        self._readout_poll = None
        self._ownership_request_id = (self._ownership_request_id + 1) & 0xFF
        self._pending_ownership_request = self._ownership_request_id
        # A failed enqueue is counted as a missed response on the next poll.
        self._reconcile_revision = serial_manager.control_write_revision

        self._experiment_observer.begin_poll(
            self._ownership_request_id,
            self._numerical_group,
            serial_manager.operating_context_revision,
        )

        if not serial_manager.write(f"BOW {self._ownership_request_id}\n"):
            self._experiment_observer.reject()

        self.request_numerical_status()
        if self._pharm_trace:
            serial_manager.write("PHS2 ?\n")

    def _apply_ownership_status(self, request_id, mask, context):
        if (self.supervisor.state is not ConnectionState.CONNECTED
                or request_id != self._pending_ownership_request):
            return
        self._pending_ownership_request = None
        self._ownership_misses = 0
        state = describe_ownership(mask, context)
        changed = state != self.ownership_status
        self.ownership_status = state
        self._readout_poll = request_id

        self._experiment_observer.accept_ownership(
            request_id, state
        )
        if changed:
            self._reconcile_candidates.clear()
            self._operating_candidates.clear()
            # A context or ownership transition invalidates earlier passive readouts.
            for group in (0, 1):
                self._present_physical_readouts(group)
        # No parameter writes, no toggle changes, no recording modifications.
        if changed and self._ownership_trace:
            print("[ownership] " + " ".join(f"{key}={value}" for key, value in state.items()), flush=True)

    def _sync_indicator_polling(self):
        """Poll only after a successful board handshake; stop on disconnect."""
        if self.supervisor.state is ConnectionState.CONNECTED:
            self._indicator_timer.start()
            self.request_indicator_status()
        else:
            self._indicator_timer.stop()
            self._pending_indicator_request = None

    def request_indicator_status(self):
        """Ask for the actual board state, without blocking the GUI or model."""
        if self.supervisor.state is not ConnectionState.CONNECTED or not serial_manager.is_open:
            return
        self._indicator_request_id = (self._indicator_request_id + 1) & 0xFF
        self._pending_indicator_request = None
        if serial_manager.write(f"BST {self._indicator_request_id}\n"):
            self._pending_indicator_request = self._indicator_request_id

    def _apply_indicator_status(self, request_id, led_enabled, buzzer_enabled):
        """Render a confirmed response without sending LED/BZ commands back."""
        if (self.supervisor.state is not ConnectionState.CONNECTED
                or request_id != self._pending_indicator_request):
            return
        self._pending_indicator_request = None
        led = self.ui.LED_pushButton
        buzzer = self.ui.Sound_pushButton
        # These checkable buttons use checked = OFF, not checked = enabled.
        for button, enabled, artwork in (
                (led, led_enabled, "LEDON.png" if led_enabled else "LEDOFF.png"),
                (buzzer, buzzer_enabled, "SoundON.png" if buzzer_enabled else "SoundOFF.png")):
            if button.isChecked() != (not enabled):
                with QSignalBlocker(button):
                    button.setChecked(not enabled)
                theme_manager.set_widget_artwork(button, artwork)
        self.refresh_indicator_captions()

    def refresh_indicator_captions(self):
        led = self.ui.LED_pushButton
        buzzer = self.ui.Sound_pushButton
        led.setText(self.tr("LED Off   ") if led.isChecked() else self.tr("LED On   "))
        buzzer.setText(self.tr("Buzzer Off   ") if buzzer.isChecked() else self.tr("Buzzer On   "))

    def retranslate_stimulus_preview(self, voltage):
        preview = self.ui.Spikeling_CustomStimulus_display
        preview.setLabel("bottom", self.tr("Model time"), units="ms")
        label = self.tr("Command voltage") if voltage else self.tr("Stimulus")
        preview.setLabel("left", label, units="mV" if voltage else "%")

    def retranslate_clamp_label(self):
        voltage_clamp = self.ui.PatchClampMode_toggleButton.isChecked()
        caption = self.tr("Holding Voltage (mV)") if voltage_clamp else self.tr("Injected Current (a.u.)")
        self.ui.Spikeling_PatchClamp_Label.setText(caption)

    def retranslate(self):
        """Refresh text on the live controls without touching acquisition."""
        self._refresh_connection_caption()
        self.retranslate_clamp_label()
        ports = self.ui.Spikeling_SelectPortComboBox
        if ports.count() and ports.itemData(0) is None:
            ports.setItemText(0, self.tr("Select a COM port..."))
        self.ui.Spikeling_DataRecording_Folder_pushButton.setText(
            QCoreApplication.translate("Recording", "Open folder"))
        self._retranslate_plot_axes()
        self.refresh_indicator_captions()
        for binding in self.ui.page_Spikeling_NeuronInterface.findChildren(SliderBinding):
            binding.retranslate_disabled_text()
        controller = getattr(self.parent, "custom_stimulus_controller", None)
        if controller is not None:
            controller.retranslate()
            if controller.samples is not None:
                self.retranslate_stimulus_preview(controller.voltage)
        self.ui.Spikeling_DataRecording_File_lineEdit.setPlaceholderText(self.tr("Enter a file name"))
        self._refresh_recording_button_caption()
        self.acquisition_monitor.retranslate()
        if self.record_flag:
            self._render_recording_details()
        else:
            self._render_recording_result()

    # -------------------------------------------------------------------------
    # Automatic connection management
    # -------------------------------------------------------------------------
    def setup_auto_connection(self) -> None:
        """Install a dormant supervisor; start it only on a manual Connect."""
        self.supervisor = SpikelingConnectionSupervisor(serial_manager, parent=self)
        self.supervisor.register_state_restorer(self.restore_device_state)
        self.supervisor.state_changed.connect(self._refresh_connection_caption)
        self._indicator_request_id = 0
        self._pending_indicator_request = None
        self._indicator_timer = QTimer(self)
        self._indicator_timer.setInterval(200)
        self._indicator_timer.timeout.connect(self.request_indicator_status)
        serial_manager.indicator_status_received.connect(self._apply_indicator_status)
        self.supervisor.state_changed.connect(self._sync_indicator_polling)
        self.ownership_status = None
        self._ownership_request_id = 0
        self._pending_ownership_request = None
        self._ownership_misses = 0
        self._ownership_trace = os.environ.get("SPIKELING_OWNERSHIP_TRACE") == "1"
        self._pharm_trace = os.environ.get("SPIKELING_PHS_TRACE") == "1"
        self._last_pharm_trace = None
        if self._pharm_trace:
            serial_manager.pharm_status_received.connect(self._trace_pharm_status)
        self._ownership_timer = QTimer(self)
        self._ownership_timer.setInterval(500)
        self._ownership_timer.timeout.connect(self.request_ownership_status)
        serial_manager.ownership_status_received.connect(self._apply_ownership_status)
        self._numerical_request_id = 0
        self._numerical_trace = os.environ.get("SPIKELING_NUMERICAL_TRACE") == "1"
        self._reset_numerical_status()
        serial_manager.numerical_status_received.connect(self._apply_numerical_status)
        self.supervisor.state_changed.connect(self._sync_ownership_polling)
        self.supervisor.connected.connect(self.on_device_connected)
        self.supervisor.reconnected.connect(self.on_device_reconnected)
        self.supervisor.disconnected.connect(self.on_device_disconnected)
        self._disconnect_dialog = None
        # Enumeration is read-only. Never open a serial port at GUI startup.
        self._port_refresh_timer = QTimer(self)
        self._port_refresh_timer.setInterval(2000)
        self._port_refresh_timer.timeout.connect(self.populate_port_combobox)
        self._port_refresh_timer.start()
        self.populate_port_combobox()

    def restore_device_state(self) -> None:
        """
        Restore GUI overrides without replaying the neuronal preset.

        A powered board may have changed preset while disconnected; a rebooted
        board may have selected its startup preset. In either case, adopt the
        board model through numerical status reconciliation rather than sending
        NEU/NE and resetting its state. Other GUI overrides retain their existing
        restoration policy.

        Notes
        -----
        This previously resolved the handlers with
        ``getattr(self.parent, name)``, but they are defined on
        ``Page_Spikeling_NeuronInterface.Spikeling``, not on the main window,
        so every lookup returned ``None`` and nothing was ever replayed,
        including the ``DT`` loop period. They are now resolved on the page
        class and invoked with the main window as ``self``, matching how the
        navigation buttons call them.

        The import is local because ``Page_Spikeling_NeuronInterface``
        imports ``NavigationButtons``, which imports this module.
        """
        from .page import Spikeling as SpikelingPage

        serial_manager.write("CON\n")

        controller = getattr(self.parent, "custom_stimulus_controller", None,)

        if controller is not None:
            controller.restore_after_connection()

        for name in ("ChangeSpeed",
                     "SyncPatchClampState",
                     "SyncNoiseState",
                     "SyncPhotoreceptorState",
                     "SyncDrugState",
                     "SyncSynapse1State", "SyncSynapse2State"):
            handler = getattr(SpikelingPage, name, None)
            if not callable(handler):
                continue
            try:
                handler(self.parent)
            except Exception as error:   # one broken restorer must not kill the link
                print(f"State restore failed for {name}: {error}")

        # Explicitly restore both sides of stimulus ownership, like the
        # other control restorers. The playback controller normally releases
        # both overrides first, but a missing controller must not leave a
        # disabled binding under stale host ownership after reconnecting.
        for attribute, release in (
                ("stimulus_frequency_binding", "FR0"),
                ("stimulus_strength_binding", "ST0"),
        ):
            binding = getattr(self.parent, attribute, None)
            if binding is None:
                continue
            try:
                binding.cancel_pending()
                if binding.active:
                    binding.apply_current()
                else:
                    serial_manager.write(f"{release}\n")
            except Exception as error:
                print(f"State restore failed for {attribute}: {error}")

    def on_device_connected(self, port) -> None:
        """
        Start acquisition on a validated connection.

        Parameters
        ----------
        port : spikeling_discovery.SpikelingPort
            Descriptor of the board that passed the handshake.

        Notes
        -----
        Refresh the displayed COM number without changing the user-selected
        board identity. A reconnect may re-enumerate under a new COM number.
        """
        self.parent.SerialFlag = True
        self.stim_counter = 0
        self.ui.Spikeling_Speed_slider.setEnabled(True)
        self._refresh_connection_caption()

        combo = self.ui.Spikeling_SelectPortComboBox
        with QSignalBlocker(combo):
            index = next((i for i in range(combo.count())
                          if (combo.itemData(i) is not None and
                              ((port.serial_number and combo.itemData(i).serial_number == port.serial_number)
                               or combo.itemData(i).port_name == port.port_name))), -1)
            if index < 0:
                combo.addItem(port.label, userData=port)
                index = combo.count() - 1
            else:
                combo.setItemText(index, port.label)
                combo.setItemData(index, port)
            combo.setCurrentIndex(index)
        combo.setEnabled(False)

        self.set_init_parameters()
        self.set_plot()
        if not self.timer.isActive():
            self.timer.start(10)

    def on_device_reconnected(self, port) -> None:
        """Resume acquisition after a hot-plug and dismiss the warning popup."""
        if self._disconnect_dialog is not None:
            self._disconnect_dialog.close()
            self._disconnect_dialog = None
        self.on_device_connected(port)

    def on_device_disconnected(self, reason: str) -> None:
        """
        Freeze acquisition and warn the user, without blocking the event loop.

        A non-modal dialog is used deliberately: a modal ``exec()`` would still
        pump timers, but it would also trap the user if the board is replugged
        while the dialog is up.
        """
        fault = getattr(
            serial_manager, "command_stream_uncertain", False
        ) is True

        if self.record_flag or self._diagnostic_stop_pending:
            self.stop_recording(
                reason="Serial command stream uncertain"
                if fault else "Connection lost"
            )

        if fault:
            controller = getattr(self.parent, "custom_stimulus_controller", None)
            if controller is not None and controller.running:
                controller.stop(send=False)

            self.ui.Spikeling_Speed_slider.setEnabled(False)

        self.parent.SerialFlag = False
        if self.timer.isActive():
            self.timer.stop()
        recovering = self.supervisor.state is ConnectionState.LOST
        self._refresh_connection_caption()
        if not recovering:
            with QSignalBlocker(self.ui.Spikeling_ConnectButton):
                self.ui.Spikeling_ConnectButton.setChecked(False)
            self.populate_port_combobox()

        if fault:
            message = self.tr(
                "Serial command transmission became uncertain. "
                "The experiment was interrupted and automatic reconnection "
                "has been disabled. The board may still be operating. "
                "Disconnect and fully reset the affected board before "
                "attempting a new connection."
            )

            if self._disconnect_dialog is not None:
                self._disconnect_dialog.setText(message)
                return

        if self._disconnect_dialog is None:
            dialog = QMessageBox(self.parent)
            dialog.setOption(QMessageBox.Option.DontUseNativeDialog)
            dialog.setIcon(QMessageBox.Warning)
            dialog.setWindowTitle(self.tr("Spikeling disconnected"))
            dialog.setText(
                message if fault else
                self.tr("The Spikeling board was disconnected ({reason}).").format(reason=reason)
                + "\n\n"
                + (self.tr("Plug the USB cable back in: the connection and current settings will be restored automatically.")
                   if recovering else self.tr(
                       "The board does not expose a unique USB serial number. Select its COM port and click Connect again."
                   ))
            )
            dialog.setStandardButtons(QMessageBox.Ok)
            self._style_recording_dialog(dialog)
            dialog.finished.connect(lambda _: setattr(self, "_disconnect_dialog", None))
            self._disconnect_dialog = dialog
            dialog.open()

    def populate_port_combobox(self) -> None:
        """Refresh available devices without triggering a connection or losing selection."""
        if self.supervisor.state is not ConnectionState.IDLE:
            return
        combo = self.ui.Spikeling_SelectPortComboBox
        if combo.view().isVisible():
            return  # Never rebuild the list while its menu is open.

        ports = discover_spikeling_ports()
        old_ports = [combo.itemData(i) for i in range(1, combo.count())]
        if (old_ports == ports and combo.count() == len(ports) + 1
                and combo.itemText(0) == self.tr("Select a COM port...")):
            combo.setEnabled(True)
            return

        current = combo.currentData()
        selected_name = current.port_name if current is not None else ""
        with QSignalBlocker(combo):
            combo.clear()
            combo.addItem(self.tr("Select a COM port..."), userData=None)
            for port in ports:
                combo.addItem(port.label, userData=port)
            index = next((i for i, port in enumerate(ports, 1)
                          if port.port_name == selected_name), 0)
            combo.setCurrentIndex(index)
        combo.setEnabled(True)



# -------------------------------------------------------------------------
# Plotting
# -------------------------------------------------------------------------

    def set_plot(self):
        """
        Build the Spikeling oscilloscope: Vm on the left axis, currents right.

        Start with the latest 250 ms visible. Wheel zoom and dragging
        change the shared time range while the y scales stay fixed.
        """
        pw = self.ui.Spikeling_Oscilloscope_widget
        # Remove secondary ViewBoxes from an earlier connection.
        # Clearing the PlotWidget does not remove these scene items.

        for attribute in ("current_plots", "stimulus_plots"):
            old_view = getattr(self, attribute, None)

            if old_view is not None:
                old_view.clear()

                scene = old_view.scene()
                if scene is not None:
                    scene.removeItem(old_view)

                old_view.deleteLater()
                setattr(self, attribute, None)

        plot_item = pw.getPlotItem()
        vb = plot_item.getViewBox()

        vb.setMouseMode(pg.ViewBox.PanMode)
        vb.setMouseEnabled(x=True, y=False)
        vb.disableAutoRange()
        vb.setLimits(xMin=-TIME_WINDOW, xMax=0, minXRange=SAMPLE_INTERVAL)
        vb.setYRange(VM_MIN, VM_MAX, padding=0.0)
        pw.showGrid(x=True, y=True)
        self._retranslate_plot_axes()
        pw.setAntialiasing(True)

        configure_scope(plot_item)
        # --- Secondary ViewBox: currents on the right axis ----------------
        self.current_plots = ScopeOverlay()
        # Independent stimulus plotting area.
        self.stimulus_plots = ScopeOverlay()
        self.stimulus_plots.setMouseEnabled(
            x=False,
            y=False
        )
        self.stimulus_plots.setMenuEnabled(False)
        pw.scene().addItem(self.stimulus_plots)
        self.stimulus_plots.setXLink(pw)
        self.stimulus_plots.enableAutoRange(
            axis=pg.ViewBox.YAxis,
            enable=False
        )
        self.stimulus_plots.setYRange(
            STIMULUS_MIN,
            STIMULUS_MAX,
            padding=0.0
        )
        self.current_plots.setMouseEnabled(x=False, y=False)
        self.current_plots.setMenuEnabled(False)
        pw.scene().addItem(self.current_plots)
        self.current_plots.setXLink(pw)
        # Zero padding here too: a padded current axis makes a +/-100 a.u.
        # trace render at a height that depends on the widget size.
        self.current_plots.enableAutoRange(axis=pg.ViewBox.YAxis, enable=False)
        self.current_plots.setYRange(CURRENT_MIN, CURRENT_MAX, padding=0.0)
        pw.getAxis("right").linkToView(self.current_plots)
        trace_width = theme_manager.active_trace_width

        zeros = np.zeros(self._bufsize, dtype=float)
        self.curve0 = pw.plot(self.x, zeros, pen=pg.mkPen(DarkSolarized[3], width=trace_width, cosmetic=True))
        self.curve3 = pw.plot(self.x, zeros, pen=pg.mkPen(DarkSolarized[6], width=trace_width, cosmetic=True))
        self.curve5 = pw.plot(self.x, zeros, pen=pg.mkPen(DarkSolarized[8], width=trace_width, cosmetic=True))

        self.curve1 = pg.PlotCurveItem(self.x, zeros, pen=pg.mkPen(DarkSolarized[5], width=trace_width, cosmetic=True))
        self.curve2 = pg.PlotCurveItem(self.x, zeros, pen=pg.mkPen(DarkSolarized[4], width=trace_width, cosmetic=True))
        self.curve4 = pg.PlotCurveItem(self.x, zeros, pen=pg.mkPen(DarkSolarized[7], width=trace_width, cosmetic=True))
        self.curve6 = pg.PlotCurveItem(self.x, zeros, pen=pg.mkPen(DarkSolarized[10], width=trace_width, cosmetic=True))

        # Stimulus has an independent percentage scale.
        self.stimulus_plots.addItem(self.curve1)

        # Current traces share the current scale.
        for curve in (self.curve2, self.curve4, self.curve6):
            self.current_plots.addItem(curve)

        self.configure_current_axis(
            self.voltage_clamp_display
        )

        self._update_views()
        vb.setXRange(-TIME_WINDOW_DISPLAY, 0, padding=0.0)

        # The main oscilloscope ViewBox survives device reconnects.
        # Connect the resize handler only once.
        if not self._resize_connected:
            pw.getViewBox().sigResized.connect(self._update_views)
            self._resize_connected = True

    def _update_views(self):
        """
        Align the secondary current and stimulus ViewBoxes
        with the main membrane-potential ViewBox.

        All three ViewBoxes share the same time axis.
        """

        pw = self.ui.Spikeling_Oscilloscope_widget
        main_vb = pw.getViewBox()
        geometry = main_vb.sceneBoundingRect()

        if self.current_plots is not None:
            self.current_plots.setGeometry(geometry)
            self.current_plots.linkedViewChanged(main_vb, self.current_plots.XAxis
            )

        if self.stimulus_plots is not None:
            self.stimulus_plots.setGeometry(geometry)
            self.stimulus_plots.linkedViewChanged(main_vb, self.stimulus_plots.XAxis
            )

    def plot_curve(self):
        """
        Push the visible rolling buffers to their curves.

        Reads use the contiguous :class:`RingBuffer` views, so no per-redraw
        deque-to-array copy is performed.
        """
        ui = self.ui
        channels = (
            (ui.Spikeling_VmCheckbox, self.curve0, 0),
            (ui.Spikeling_StimulusCheckbox, self.curve1, 1),
            (ui.Spikeling_InputCurrentCheckbox, self.curve2, 2),
            (ui.Spikeling_Syn1VmCheckbox, self.curve3, 3),
            (ui.Spikeling_Syn1InputCheckbox, self.curve4, 4),
            (ui.Spikeling_Syn2VmCheckbox, self.curve5, 5),
            (ui.Spikeling_Syn2InputCheckbox, self.curve6, 6),
        )
        try:
            for checkbox, curve, index in channels:
                visible = checkbox.isChecked()
                curve.setVisible(visible)
                if visible:
                    curve.setData(self.x, self.databuffers[index].data)
        except Exception as error:
            print(f"Error in plot_curve: {error}")

    def configure_current_axis(self, voltage_clamp=False):
        """
        Configure the current axis for CC or VC.

        CC: total current in legacy arbitrary units.
        VC: clamp current in nanoamperes.

        The independent stimulus axis is not modified.
        """

        self.voltage_clamp_display = bool(voltage_clamp)

        if self.voltage_clamp_display:
            minimum = VC_CURRENT_MIN
            maximum = VC_CURRENT_MAX
        else:
            minimum = CURRENT_MIN
            maximum = CURRENT_MAX

        self._retranslate_plot_axes()
        if self.current_plots is not None:
            self.current_plots.setYRange(
                minimum,
                maximum,
                padding=0.0
            )

    def _retranslate_plot_axes(self):
        scope = self.ui.Spikeling_Oscilloscope_widget
        scope.setLabel("left", self.tr("Membrane potential"), units="mV")
        scope.setLabel("bottom", self.tr("time"), units="ms")
        if self.voltage_clamp_display:
            caption, units = self.tr("Clamp Current"), "nA"
        else:
            caption, units = self.tr("Total current"), self.tr("a.u.")
        self.ui.Spikeling_InputCurrentCheckbox.setText(caption)
        # The right axis is shared with both synaptic current traces.
        scope.setLabel("right", self.tr("Current"), units=units)

    # -------------------------------------------------------------------------
    # Saving Data
    # -------------------------------------------------------------------------
    def configure_recording(self):
        """Configure the new recording widgets once."""
        self.ui.Spikeling_DataRecording_File_lineEdit.setPlaceholderText(self.tr("Enter a file name"))

        self.recording_status_timer = QTimer(self)
        self.recording_status_timer.setInterval(250)
        self.recording_status_timer.timeout.connect(self.update_recording_details)

        self._refresh_recording_theme()
        self._render_recording_result()

        theme_manager.themeChanged.connect(self._refresh_recording_theme)

    def _refresh_recording_theme(self, *_):
        self._set_recording_ui()

        self.ui.Spikeling_DataRecording_Record_label.setStyleSheet("color: rgb(220, 50, 47);")

        if getattr(self, "_disconnect_dialog", None) is not None:
            self._style_recording_dialog(self._disconnect_dialog)

    def _style_recording_dialog(self, dialog):
        """Apply the active GUI theme to recording-related dialogs."""
        colour = theme_manager.active_colour

        background = colour("window_background")
        panel = colour("panel_background")
        surface = colour("surface")
        text = colour("text_primary")
        muted = colour("text_muted")
        accent = colour("neuron_stimulus")

        dialog.setStyleSheet(f"""
            QDialog, QMessageBox, QFileDialog {{background-color: {background};color: {text};}}
            QLabel, QCheckBox {{color: {text}; background-color: transparent;}}
            QFrame {{background-color: transparent;}}
            QTreeView, QListView, QTableView {{background-color: {panel}; alternate-background-color: {surface}; color: {text}; border: 1px solid {muted}; selection-background-color: {accent}; selection-color: {text};}}
            QTreeView::item:selected,
            QListView::item:selected,
            QTableView::item:selected {{background-color: {accent}; color: {text};}}
            QHeaderView::section {{background-color: {surface}; color: {text}; border: 1px solid {muted}; padding: 4px;}}
            QLineEdit, QComboBox {{background-color: {panel}; color: {text}; border: 1px solid {muted}; border-radius: 4px; padding: 4px;}}
            QComboBox QAbstractItemView {{background-color: {panel}; color: {text}; selection-background-color: {accent};}}
            QPushButton, QToolButton {{ background-color: {surface}; color: {text}; border: 1px solid {muted}; border-radius: 5px; padding: 5px 10px;}}
            QPushButton:hover, QToolButton:hover {{background-color: {panel}; border-color: {accent};}}
            QPushButton:pressed, QToolButton:pressed {{background-color: {background};}}
            QPushButton:disabled, QToolButton:disabled {{color: {muted};}}
        """)

    def _recording_message(self, title, text, question=False):
        """Use the active GUI colours for recording messages."""
        box = QMessageBox(self.parent)
        box.setOption(QMessageBox.Option.DontUseNativeDialog)
        box.setWindowTitle(title)
        box.setTextFormat(Qt.TextFormat.PlainText)
        box.setText(text)
        box.setIcon(QMessageBox.Icon.Question if question else QMessageBox.Icon.Warning)


        if question:
            box.setStandardButtons(
                QMessageBox.StandardButton.Yes
                | QMessageBox.StandardButton.No
            )
            box.setDefaultButton(QMessageBox.StandardButton.No)
        else:
            box.setStandardButtons(QMessageBox.StandardButton.Ok)

        self._style_recording_dialog(box)
        return box.exec()

    def _recording_path(self):
        """Confirm both the CSV and its checksum-bound sidecar."""
        destination = prepare_recording(self.parent, self.ui.Spikeling_DataRecording_File_lineEdit.text(),
                                        (".metadata.json",))
        if destination is not None:
            self.ui.Spikeling_DataRecording_File_lineEdit.setText(destination.path.stem)
        return destination

    def _recording_mode(self):
        vc = self.ui.PatchClampMode_toggleButton.isChecked()

        model = (self.ui.Spikeling_PatchClamp_MembraneModel_comboBox.currentData() if vc else "")

        return vc, model


    def handle_record_button(self, checked=False):
        """Choose the action from recording state."""
        if self._diagnostic_stop_pending:
            return
        if self.record_flag:
            self._stop_with_diagnostics()

        elif self._recording_save_pending:
            try:
                path = self._recording_path()
            except (OSError, ValueError) as error:
                self._set_recording_ui()
                self._recording_message(
                    self.tr("Cannot save recording"),
                    str(error),
                )
                return

            if path is not None and self._recording_save_pending and not self.record_flag:
                self._recording_destination = path
                self._current_save_path = path.path
                self.stop_recording()
            else:
                self._set_recording_ui()

        else:
            self.start_recording()

    def start_recording(self):
        if self.record_flag or self._recording_save_pending or self._diagnostic_stop_pending:
            return
        if not (
            serial_manager.is_open
            and getattr(serial_manager, "command_stream_uncertain", False) is not True
            and self.supervisor.state == ConnectionState.CONNECTED
        ):
            self._set_recording_ui()
            self._recording_message(
                self.tr("Spikeling not connected"),
                self.tr("Connect a Spikeling board and wait until it is ready."),
            )
            return

        try:
            path = self._recording_path()
        except (OSError, ValueError) as error:
            self._set_recording_ui()
            self._recording_message(
                self.tr("Cannot start recording"),
                str(error),
            )
            return

        if path is None:
            self._set_recording_ui()
            return

        # Modal dialogs process events, so check the recording state and connection again.
        if self.record_flag or self._recording_save_pending or self._diagnostic_stop_pending:
            self._set_recording_ui()
            return
        if not (
            serial_manager.is_open
            and getattr(serial_manager, "command_stream_uncertain", False) is not True
            and self.supervisor.state == ConnectionState.CONNECTED
        ):
            self._set_recording_ui()
            self._recording_message(
                self.tr("Spikeling not connected"),
                self.tr("The board disconnected before recording started."),
            )
            return

        self.spikeling_data = [[] for _ in range(9)]
        self._scheduled_step_channels = [[], [], []]
        self._command_voltage = []
        self._voltage_loop_starts = []
        self._voltage_step_channels = [[], [], []]
        self._recording_destination = path
        self._current_save_path = path.path

        self._recording_mode_at_start = self._recording_mode()
        self._recording_metadata = RecordingMetadata(
            "board", "VC" if self._recording_mode_at_start[0] else "CC", SAMPLE_INTERVAL,
            "nominal_sample_index", "GUI settings sampled every 250 ms; board application unverified",
        )
        self._recording_stop_reason = ""
        self._recording_save_pending = False
        self._experiment_stop_pending = None

        vc, backend = self._recording_mode_at_start

        self._recording_metadata.operating_state_history = (
            ExperimentHistory("VC" if vc else "CC", backend)
        )

        self.record_flag = True
        metadata = self._recording_metadata
        metadata.begin_host_decoder_tracking(
            getattr(
                serial_manager, "scientific_candidates_rejected", None
            )
        )
        metadata.acquisition_integrity = recording_integrity(unavailable("pending"), unavailable("not_requested"))

        self._observe_recording_context(initial=True)

        if self._experiment_stop_pending is metadata:
            return

        self.acquisition_monitor.request(
            lambda result: self._diagnostic_boundary(metadata, "start", result),
            lambda: len(self.spikeling_data[1]),
        )

        # A failed write can latch a fault before queued teardown.
        if (
            not self.record_flag
            or getattr(serial_manager, "command_stream_uncertain", False) is True
        ):
            return
        self.recording_status_timer.start()
        self._set_recording_ui()
        self.update_recording_details()


    def _set_recording_ui(self):
        button = self.ui.Spikeling_DataRecording_Record_pushButton

        with QSignalBlocker(button):
            button.setChecked(self.record_flag)

        self._refresh_recording_button_caption()
        button.setEnabled(not self._diagnostic_stop_pending)
        self.acquisition_monitor.refresh()

        # Preserve the existing red idle / green recording convention.
        palette = theme_manager.palette()
        background = palette[4] if self.record_flag else palette[3]
        rgb = tuple(background)

        button.setStyleSheet(
            f"QPushButton {{"
            f"color: white;"
            f"background-color: rgb{rgb};"
            f"}}"
            "QPushButton:hover { border: 2px solid white; }"
            "QPushButton:pressed { border: 2px solid #586e75; }"
        )

        for widget in (self.ui.Spikeling_DataRecording_Folder_pushButton, self.ui.Spikeling_DataRecording_File_lineEdit,):
            widget.setEnabled(not self.record_flag and not self._diagnostic_stop_pending)

    def _refresh_recording_button_caption(self):
        if self._diagnostic_stop_pending:
            caption = self.tr("Saving…")
        elif self.record_flag:
            caption = self.tr("Stop recording")
        elif self._recording_save_pending:
            caption = self.tr("Retry save")
        else:
            caption = self.tr("Record")
        self.ui.Spikeling_DataRecording_Record_pushButton.setText(caption)

    def note_playback_event(self, event, **fields):
        """Retain events before recording publication, including finalisation."""

        if not (self.record_flag or self._diagnostic_stop_pending):
            return

        metadata = getattr(self, "_recording_metadata", None)

        if metadata is None:
            return

        metadata.note_playback_event(
            event,
            len(self.spikeling_data[1]),
            **fields,
        )

    def _recording_settings(self):
        host = self.parent
        vc, model = self._recording_mode_at_start
        stimulus = getattr(host, "custom_stimulus_controller", None)
        custom = stimulus is not None and stimulus.running
        controls = {}
        for key in ("patch_clamp", "stimulus_strength", "stimulus_frequency"):
            binding = getattr(host, f"{key}_binding", None)
            if binding is not None:
                controls[key] = {"gui_override": bool(binding.active),
                                 "slider_position": (int(binding.value) if binding.active
                                                     and not binding.has_unrepresented_reported_value else None)}
        if custom:
            source = {"kind": "custom", "name": stimulus.filename,
                      "samples_per_loop": len(stimulus.samples), "loops": stimulus.requested_loops,
                      "nominal_step_ms": stimulus.SAMPLE_INTERVAL_MS}
            if stimulus.voltage:
                source["units"] = "mV"

            guard = getattr(
                stimulus, "_playback_context_guard", None
            )

            source["operating_context_recently_observed"] = (
                guard is not None and not guard.unverified
            )
            source["board_output_verified"] = False

        elif stimulus is not None and getattr(
            stimulus, "board_output_unverified", False
        ):
            source = {
                "kind": (
                    "unverified_after_custom_stop"
                    if getattr(stimulus, "board_output_state", None)
                    == "restoration_requested"
                    else "unverified_after_custom_abort"
                ),
                "last_custom_stimulus": (
                    getattr(stimulus, "last_output_stimulus", None)
                    or stimulus.filename
                ),
                "board_output_verified": False,
            }

        else:
            source = {"kind": "built-in"}
        return {
            "clamp": {"mode": "VC" if vc else "CC", "membrane_model": model or None},
            "neuron_preset": (self.ui.Spikeling_NeuronModeComboBox.currentData()
                              or self.ui.Spikeling_NeuronModeComboBox.currentText()),
            "stimulus": source, "gui_controls": controls,
            "drugs": [drug_setting(c["label"], c["binding"], c["scale"])
                      for c in getattr(host, "drug_controls", [])],
            "synaptic_stp": {str(channel): control.recording_settings()
                             for channel, control in getattr(host, "synapse_stp_controls", {}).items()},
            "release_seed": getattr(host, "release_seed", None),
            "probabilistic_release": {str(channel): {
                "probability": c["probability"].value / 100 if c["probability"].active else None,
                "sites": c["sites"],
            } for channel, c in getattr(host, "release_controls", {}).items()},
        }

    def _observe_recording_context(self, *, initial=False):
        """Monitor capture independently of GUI control adoption."""

        if (
            not self.record_flag
            or getattr(serial_manager, "command_stream_uncertain", False) is True
        ):
            return

        if getattr(self, "_experiment_stop_pending", None) is not None:
            return

        metadata = self._recording_metadata
        history = getattr(metadata, "operating_state_history", None)

        if history is None:
            return

        observer = getattr(self, "_experiment_observer", None)

        observation = (
            observer.fresh(serial_manager.operating_context_revision)
            if observer is not None else None
        )

        count = len(self.spikeling_data[1])

        incompatible = history.observe(
            observation, count, initial=initial
        )

        if not incompatible:
            return

        # Freeze the scientific capture boundary immediately.
        # Do not publish files or enter dialogs from a serial callback.
        self._experiment_stop_pending = metadata
        metadata.finish(
            "Clamp mode/model changed", count,
            decoder_rejections=getattr(
                serial_manager, "scientific_candidates_rejected", None
            ),
        )

        QTimer.singleShot(
            0,
            lambda: self._finish_experiment_stop(metadata),
        )

    def _finish_experiment_stop(self, metadata):
        if (
            getattr(self, "_experiment_stop_pending", None) is metadata
            and self._recording_metadata is metadata
            and self.record_flag
        ):
            self.stop_recording(reason="Clamp mode/model changed")

    def update_recording_details(self):
        if (
            not self.record_flag
            or getattr(serial_manager, "command_stream_uncertain", False) is True
        ):
            return

        self._observe_recording_context()

        if getattr(self, "_experiment_stop_pending", None) is not None:
            return

        count = len(self.spikeling_data[1])
        self._recording_metadata.observe(count, self._recording_settings())
        self._render_recording_details()

    def _render_recording_details(self):
        count = len(self.spikeling_data[1])
        model_time_ms = max(0, count - 1) * SAMPLE_INTERVAL

        vc, model = self._recording_mode_at_start
        membrane_model = {"Active": self.tr("Active"), "Passive": self.tr("Passive")}
        mode = f"VC ({membrane_model.get(model, model)})" if vc else "CC"

        neuron = self.ui.Spikeling_NeuronModeComboBox.currentText()

        stimulus = getattr(self.parent, "custom_stimulus_controller", None,)

        if stimulus is not None and stimulus.running:
            source = self.tr("Custom: {filename} (GUI loop {current}/{total})").format(
                filename=stimulus.filename, current=stimulus.completed_loops + 1,
                total=stimulus.requested_loops,
            )
        elif stimulus is not None and getattr(
            stimulus, "board_output_unverified", False
        ):
            source = self.tr("Board stimulus output unverified")
        else:
            source = self.tr("Built-in stimulus")

        label = self.ui.Spikeling_DataRecording_Record_label
        label.setText(self.tr("Recording • {time:,.1f} ms model time • {count:,} samples").format(
            time=model_time_ms, count=count,
        ))
        self.ui.Spikeling_DataRecording_Record_label_2.setText(
            self.tr("{mode} • Neuron type: {neuron} • {source}").format(
                mode=mode, neuron=neuron, source=source,
            )
        )
        history = getattr(
            self._recording_metadata, "operating_state_history", None
        )

        if history is not None:
            details = self.ui.Spikeling_DataRecording_Record_label_2

            if history.unverified:
                qualification = self.tr("Board context unverified")
            elif history.transitions:
                qualification = self.tr(
                    "Board context changed; see recording metadata"
                )
            else:
                qualification = None

            if qualification is not None:
                details.setText(
                    details.text() + " | " + qualification
                )

        label.setToolTip(self.tr(
            "File: {path}\nTime in CSV is reconstructed from sample count. "
            "This stream cannot yet detect missing samples."
        ).format(path=self._current_save_path))

    def _render_recording_result(self):
        label = self.ui.Spikeling_DataRecording_Record_label
        label.setToolTip("")
        if self._diagnostic_stop_pending:
            text = self.tr("Stopped • Requesting diagnostics before save")
        elif self._recording_result is None:
            text = self.tr("Ready to record")
        elif self._recording_result == 0:
            text = self.tr("Stopped • No samples received")
        elif self._recording_save_pending:
            text = self.tr("Save failed • {count:,} samples retained • Retry save").format(
                count=self._recording_result,
            )
        else:
            text = self.tr("{reason} • Saved {count:,} samples").format(
                reason={
                    "Stopped": self.tr("Stopped"),
                    "Disconnected": self.tr("Disconnected"),
                    "Connection lost": self.tr("Connection lost"),
                    "Serial command stream uncertain": self.tr("Serial command stream uncertain"),
                    "Window closed": self.tr("Window closed"),
                    "Clamp mode/model changed": self.tr("Clamp mode/model changed"),
                }.get(self._recording_stop_reason, self._recording_stop_reason),
                count=self._recording_result,
            )
        label.setText(text)


    @property
    def recording_saved(self):
        """Whether the current recording completed a successful non-empty save."""
        return not self.record_flag and not self._recording_save_pending and bool(self._recording_result)

    def _diagnostic_boundary(self, metadata, boundary, result):
        if metadata is not self._recording_metadata:
            return
        integrity = metadata.acquisition_integrity
        start = result if boundary == "start" else integrity["start_snapshot"]
        stop = result if boundary == "stop" else integrity["stop_snapshot"]
        metadata.acquisition_integrity = recording_integrity(start, stop)
        if boundary == "stop" and self._diagnostic_stop_pending:
            # Never save or enter a modal error dialog inside the serial parser.
            QTimer.singleShot(0, lambda: self._finish_diagnostic_stop(metadata))

    def _finish_diagnostic_stop(self, metadata):
        if self._diagnostic_stop_pending and metadata is self._recording_metadata:
            self.stop_recording()

    def _stop_with_diagnostics(self):
        """Freeze capture immediately; wait asynchronously for the stop snapshot."""

        if getattr(self, "_experiment_stop_pending", None) is not None:
            return self.stop_recording(reason="Clamp mode/model changed")

        if getattr(serial_manager, "command_stream_uncertain", False) is True:
            return self.stop_recording(reason="Serial command stream uncertain")

        if not self.spikeling_data[1] or not self.acquisition_monitor.ready():
            return self.stop_recording()
        self._recording_stop_reason = "Stopped"
        self._recording_metadata.finish(
            "Stopped", len(self.spikeling_data[1]),
            decoder_rejections=getattr(
                serial_manager, "scientific_candidates_rejected", None
            ),
        )
        self.record_flag = False
        self.recording_status_timer.stop()
        self._recording_result = len(self.spikeling_data[1])
        self._recording_save_pending = True
        self._diagnostic_stop_pending = True
        self._set_recording_ui()
        self._render_recording_result()
        metadata = self._recording_metadata
        self.acquisition_monitor.request(
            lambda result: self._diagnostic_boundary(metadata, "stop", result),
            lambda: len(self.spikeling_data[1]),
        )
        return False  # Save is pending, not completed.

    def stop_recording(self, reason="Stopped"):
        """Stop capture, save, and retain samples if saving fails."""
        if not self.record_flag and not self._recording_save_pending:
            return True

        if self.record_flag:
            pending = getattr(self, "_experiment_stop_pending", None)

            if pending is self._recording_metadata:
                if reason not in ("Stopped", "Clamp mode/model changed"):
                    pending.note_finalisation_interruption(reason)

                reason = "Clamp mode/model changed"

                # Stop host playback without replaying stale board commands.
                controller = getattr(
                    self.parent, "custom_stimulus_controller", None
                )

                if controller is not None and controller.running:
                    controller.abort_for_operating_context()

            elif getattr(
                serial_manager, "command_stream_uncertain", False
            ) is True:
                reason = "Serial command stream uncertain"

            self._recording_stop_reason = reason
            self._recording_metadata.finish(
                reason, len(self.spikeling_data[1]),
                decoder_rejections=getattr(
                    serial_manager, "scientific_candidates_rejected", None
                ),
            )
            # Forced stops must save immediately, including when a port has gone.
            self.acquisition_monitor.cancel("recording_stopped")
            integrity = self._recording_metadata.acquisition_integrity
            self._recording_metadata.acquisition_integrity = recording_integrity(
                integrity["start_snapshot"], unavailable("forced_stop"),
            )
        elif self._diagnostic_stop_pending:
            self._diagnostic_stop_pending = False

            # Capture already ended normally. A later interruption affects
            # diagnostic finalisation, not the original capture stop reason.
            if reason != "Stopped":
                self._recording_metadata.note_finalisation_interruption(reason)

            # Cancel an outstanding stop request before saving on close/loss.
            self.acquisition_monitor.cancel("recording_finalised")
        self.record_flag = False
        self._experiment_stop_pending = None
        self.recording_status_timer.stop()

        count = len(self.spikeling_data[1])
        self._recording_save_pending = count > 0
        self._recording_result = count

        self._set_recording_ui()

        details_label = self.ui.Spikeling_DataRecording_Record_label_2
        details_label.clear()

        if not count:
            self._render_recording_result()
            self._recording_message(
                self.tr("No samples recorded"),
                self.tr("No samples were received. No recording file was created."),
            )
            return True

        if not self.export_data_to_csv(self._current_save_path):
            self._recording_save_pending = True
            self._set_recording_ui()

            self._render_recording_result()

            self._recording_message(
                self.tr("Recording could not be saved"),
                f"{self._recording_error}\n\n" + self.tr(
                    "Samples are still held in memory. Select another folder or file name if needed, "
                    "then click Retry save. Keep the application open until saving succeeds."
                ),
            )
            return False

        self._recording_save_pending = False
        self.spikeling_data = [[] for _ in range(9)]
        self._scheduled_step_channels = [[], [], []]
        self._command_voltage = []
        self._voltage_loop_starts = []
        self._voltage_step_channels = [[], [], []]

        self._set_recording_ui()

        self._render_recording_result()
        details_label.setText(self._current_save_path.name)

        return True


    def export_data_to_csv(self, file_path):
        """Stage the CSV and metadata before replacing either destination."""

        try:
            count = len(self.spikeling_data[1])

            if any(
                len(channel) != count
                for channel in self.spikeling_data[1:]
            ):
                raise ValueError(
                    "Recorded channels have different sample counts."
                )

            vc, _ = self._recording_mode_at_start
            unit = "nA" if vc else "a.u."
            current = "Clamp current" if vc else "Total Current Input"

            columns = [
                "Spikeling Vm (mV)",
                "Stimulus (%)",
                f"{current} ({unit})",
                "Synapse 1 Vm (mV)",
                f"Synapse 1 Input ({unit})",
                "Synapse 2 Vm (mV)",
                f"Synapse 2 Input ({unit})",
                "Trigger",
            ]

            frame = {
                "Time (ms)": (
                    np.arange(count, dtype=float) * SAMPLE_INTERVAL
                )
            }

            frame.update({
                name: self.spikeling_data[index + 1]
                for index, name in enumerate(columns)
            })

            channels = {}
            if vc and np.isfinite(self._command_voltage).any():
                if len(self._command_voltage) != count:
                    raise ValueError("Recorded voltage command has a different sample count.")
                command = "Command voltage (mV)"
                frame[command] = self._command_voltage
                channels[command] = {"units": "mV", "clock": "Time (ms)",
                                     "meaning": "applied board voltage clamp setpoint"}
            save_step_channels(frame, channels, self._scheduled_step_channels,
                               "host-scheduled step at next received board packet")
            save_step_channels(frame, channels, self._voltage_step_channels,
                               "scheduled step at confirmed board command voltage", voltage=True)
            if any(self._voltage_loop_starts):
                frame[VOLTAGE_LOOP_COLUMN] = self._voltage_loop_starts
                channels[VOLTAGE_LOOP_COLUMN] = {"meaning": "first confirmed sample of a voltage protocol loop",
                                                 "encoding": "sample_flag"}
            write_recording(file_path, frame, self._recording_metadata, channels,
                            destination=self._recording_destination)
            return True

        except (OSError, ValueError, TypeError) as error:
            self._recording_error = str(error)
            return False


# -------------------------------------------------------------------------
# Cleanup
# -------------------------------------------------------------------------

    def cleanup(self):
        """Release resources."""
        if self.record_flag or self._diagnostic_stop_pending:
            self.stop_recording(reason="Disconnected")

        if self.timer.isActive():
            self.timer.stop()

        self.last_valid_data = None

        for buffer in self.databuffers:
            buffer.fill_with(0.0)

        self.ui.Spikeling_Oscilloscope_widget.clear()
        if self.current_plots:
            self.current_plots.clear()

