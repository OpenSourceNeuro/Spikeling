
########################################################################
#                          Libraries import                            #

from PySide6.QtWidgets import QFileDialog
from PySide6.QtGui import QIntValidator
from PySide6.QtCore import QCoreApplication, Qt, QSize, QObject, QSignalBlocker, QTimer
from spikeling_gui.widgets.toggle_buttons import PyToggle
from spikeling_gui.widgets.sliders import SliderBinding, configure_styled_slider

from spikeling_gui.hardware.serial_manager import serial_manager
from spikeling_gui.speed_model import setting_for_index
import os
import math
import numpy as np
import pandas as pd

from spikeling_gui.appearance.dialogs import show_popup
from spikeling_gui.features.neuron_interface.probabilistic_release import edit_release_settings
from spikeling_gui.appearance.palette import DarkSolarized
from spikeling_gui.appearance.theme_manager import theme_manager
from spikeling_gui.widgets import menu_animation
from spikeling_gui.neuron_presets import IzhikevichNeurons
from spikeling_gui.neuron_csv import read_neuron_csv, validate_board_neuron
from spikeling_gui.hardware.connection_supervisor import ConnectionState
from spikeling_gui.paths import data_directory
from spikeling_gui.stimulus_schedule import NO_STEP, VOLTAGE_COLUMN, VOLTAGE_RANGE, read_step_schedule


# Use the global serial_manager instance
serial_port = serial_manager

NEURON_PRESET_ROLE = Qt.ItemDataRole.UserRole + 1

from .experiment_observer import PlaybackContextGuard


def _note_playback_event(controller, event, **fields):
    """Report a playback event to an active recording, if present."""

    host = getattr(controller, "host", None)
    graph = getattr(host, "spikeling_graph", None)
    notify = getattr(graph, "note_playback_event", None)

    if not callable(notify):
        return

    notify(
        event,
        stimulus=controller.filename,
        protocol="voltage" if controller.voltage else "intensity",
        completed_loops=int(controller.completed_loops),
        requested_loops=int(controller.requested_loops),
        waveform_index=int(controller.index),
        board_output_verified=False,
        **fields,
    )


class CustomStimulusController(QObject):
    """Own custom-stimulus loading, playback and control lockout."""

    SAMPLE_INTERVAL_MS = 0.1

    def __init__(self, host):
        super().__init__(host)

        self.host = host
        self.ui = host.ui

        self.samples = None
        self.voltage = False
        self.command_timer = QTimer(self)
        self.command_timer.setSingleShot(True)
        self.command_timer.timeout.connect(self.voltage_command_timeout)
        self.step_schedule = {}
        self.filename = ""
        self._status = None
        self.running = False
        self._playback_context_guard = None
        self.board_output_unverified = False
        self.board_output_state = None
        self.last_output_stimulus = None

        self.index = 0
        self.completed_loops = 0
        self.requested_loops = 1
        self.last_sent_value = None
        self._locked_widgets = []

        loop_editor = self.ui.Spikeling_CustomStimulus_Loop_lineEdit
        loop_editor.setValidator(
            QIntValidator(1, 1000000, loop_editor)
        )
        loop_editor.setAlignment(Qt.AlignmentFlag.AlignCenter)

        if not loop_editor.text().strip():
            loop_editor.setText("1")

        with QSignalBlocker(self.ui.StimCus_toggleButton):
            self.ui.StimCus_toggleButton.setChecked(False)

        self.ui.Spikeling_CustomStimulus_Load_pushButton.clicked.connect(
            self.load
        )
        self.ui.StimCus_toggleButton.toggled.connect(
            self._on_apply_toggled
        )

        serial_port.connection_changed.connect(
            self._on_connection_changed
        )

        # Refresh availability after the connection handshake.
        graph = getattr(host, "spikeling_graph", None)

        if graph is not None:
            graph.supervisor.connected.connect(
                lambda port: self._refresh_controls()
            )
            graph.supervisor.reconnected.connect(
                lambda port: self._refresh_controls()
            )

        self._refresh_controls()

    def _connection_ready(self):
        graph = getattr(self.host, "spikeling_graph", None)

        return (
            serial_port.is_open
            and getattr(serial_port, "command_stream_uncertain", False) is not True
            and graph is not None
            and graph.supervisor.state == ConnectionState.CONNECTED
        )

    def _refresh_controls(self):
        self.ui.Spikeling_CustomStimulus_Load_pushButton.setEnabled(
            not self.running
        )
        self.ui.Spikeling_CustomStimulus_Loop_lineEdit.setEnabled(
            not self.running
        )

        self.ui.StimCus_toggleButton.setEnabled(
            self.running
            or (
                self.samples is not None
                and self._connection_ready()
            )
        )

        self._refresh_caption()

    def _refresh_caption(self):
        self.ui.Spikeling_CustomStimulus_Label.setText(
            self.tr("Stop stimulus") if self.running else self.tr("Apply stimulus")
        )

    def _set_status(self, source, **values):
        self._status = source, values
        self._show_status()

    def _show_status(self):
        if self._status is not None:
            source, values = self._status
            text = self.tr(source).format(**values)
        elif self.filename:
            text = self.filename
        else:
            text = ""

        guard = getattr(self, "_playback_context_guard", None)

        if self.running and guard is not None and guard.unverified:
            text += " | " + self.tr("Board context unverified")
        elif not self.running and getattr(
            self, "board_output_unverified", False
        ):
            text += " | " + self.tr("Board output may still be active")

        self.ui.Spikeling_CustomStimulus_StimLabel.setText(text)

    def retranslate(self):
        self._refresh_caption()
        self._show_status()
        if self.running and not self.voltage:
            for binding in (self.host.stimulus_frequency_binding, self.host.stimulus_strength_binding):
                binding.editor.setText(self.tr("Custom stimulus"))

    def _set_apply_checked(self, checked):
        # Avoid recursively calling the playback handler.
        with QSignalBlocker(self.ui.StimCus_toggleButton):
            self.ui.StimCus_toggleButton.setChecked(checked)

        # PyToggle uses stateChanged to animate its circle.
        self.ui.StimCus_toggleButton.start_transition(int(checked))

    def load(self, checked=False):
        if self.running:
            return

        path, _ = QFileDialog.getOpenFileName(
            self.host,
            caption=self.tr("Select a custom stimulus"),
            dir=str(data_directory("Stimuli")),
            filter=self.tr("CSV files (*.csv)"),
        )

        if not path:
            return

        try:
            frame = pd.read_csv(path)

            voltage = VOLTAGE_COLUMN in frame
            column = VOLTAGE_COLUMN if voltage else "Stim"
            if column not in frame or (voltage and "Stim" in frame):
                raise ValueError("Use either the Stim column for percentages or Command voltage (mV).")
            values = pd.to_numeric(frame[column], errors="raise").to_numpy(dtype=float)
            if not values.size or not np.isfinite(values).all():
                raise ValueError("The stimulus must contain finite samples.")
            low, high = VOLTAGE_RANGE if voltage else (-100, 100)
            if ((values < low) | (values > high)).any():
                raise ValueError(self.tr("Stimulus values must be between {low} and {high}.").format(low=low, high=high))
            rounded = np.round(values, 2 if voltage else 0)
            if not np.allclose(values, rounded, rtol=0, atol=1e-9):
                raise ValueError("Use 0.01 mV increments for voltage commands or whole percentages for intensity.")
            samples = rounded if voltage else rounded.astype(np.int16)
            step_schedule = read_step_schedule(frame, samples)
            if voltage and not step_schedule:
                raise ValueError("A voltage protocol needs step markers. Save it from Stimulus Generator.")

        except (
            OSError,
            ValueError,
            pd.errors.ParserError,
        ) as error:
            show_popup(
                self.host,
                self.tr("Cannot load stimulus"),
                self.tr(str(error)),
            )
            return

        # Commit only after the entire file has passed validation.
        self.samples = samples.copy()
        self.voltage = voltage
        self.step_schedule = step_schedule
        self.filename = os.path.splitext(
            os.path.basename(path)
        )[0]

        self._status = None
        self._show_status()

        x = (
            np.arange(samples.size, dtype=float)
            * self.SAMPLE_INTERVAL_MS
        )

        preview = self.ui.Spikeling_CustomStimulus_display
        preview.clear()
        preview.showGrid(x=False, y=False)
        self.host.spikeling_graph.retranslate_stimulus_preview(voltage)
        preview.plot(
            x=x,
            y=samples,
                pen=DarkSolarized[5],
        )

        self._refresh_controls()

    def _on_apply_toggled(self, checked):
        if checked:
            self.start()
        else:
            self.stop()

    def _operating_observation(self):
        graph = getattr(self.host, "spikeling_graph", None)
        observer = getattr(graph, "_experiment_observer", None)

        if observer is None:
            return None

        return observer.fresh(
            serial_port.operating_context_revision
        )

    def observe_operating_context(self):
        """Monitor playback whether or not scientific recording is active."""
        guard = getattr(self, "_playback_context_guard", None)

        if not self.running or guard is None:
            return

        was_unverified = guard.unverified
        changes = guard.observe(self._operating_observation())

        if changes:
            self.abort_for_operating_context()
        elif was_unverified != guard.unverified:
            self._show_status()

    def abort_for_operating_context(self):
        """Stop host playback without restoring stale board settings."""
        if not self.running:
            return

        self.board_output_unverified = True
        self.stop(
            send=False,
            reason="operating_state_changed",
        )
        self._set_status("Stopped: board operating context changed")

    def start(self):
        if self.running:
            return

        error = None
        editor = self.ui.Spikeling_CustomStimulus_Loop_lineEdit

        if self.samples is None:
            error = "Load a stimulus first."
        elif not self._connection_ready():
            error = "Connect the board before applying a stimulus."
        elif self.voltage and not self.ui.PatchClampMode_toggleButton.isChecked():
            error = "Switch to Voltage Clamp before applying a voltage protocol."
        elif not editor.hasAcceptableInput():
            error = "Enter a loop count between 1 and 1000000."

        if error is not None:
            self._set_apply_checked(False)
            self._refresh_controls()
            show_popup(
                self.host,
                self.tr("Cannot apply stimulus"),
                self.tr(error),
            )
            return

        expected_clamp = (
            "VC" if self.ui.PatchClampMode_toggleButton.isChecked()
            else "CC"
        )
        expected_backend = (
            self.ui.Spikeling_PatchClamp_MembraneModel_comboBox.currentData()
            if expected_clamp == "VC" else None
        )

        guard = PlaybackContextGuard(
            expected_clamp, expected_backend
        )

        if guard.observe(self._operating_observation()):
            self._set_apply_checked(False)
            self._refresh_controls()

            show_popup(
                self.host,
                self.tr("Cannot apply stimulus"),
                self.tr(
                    "The board-reported operating context conflicts "
                    "with the selected clamp configuration."
                ),
            )
            return

        self._playback_context_guard = guard
        self.requested_loops = int(editor.text())
        self.completed_loops = 0
        self.index = 0
        self.last_sent_value = None
        self.running = True

        _note_playback_event(
            self,
            "playback_start_requested",
            reason="user_started",
        )

        if self.voltage:
            self.host.patch_clamp_binding.cancel_pending()
            self._lock_normal_controls()

        # Enter custom mode before releasing the normal GUI overrides.
        if not self._send_next_sample():
            return

        if not self.voltage:
            if not self._write("TR\n"):
                return
            self._lock_normal_controls()
        if not self.running:
            return

        self.board_output_unverified = False
        self.board_output_state = None
        self.last_output_stimulus = None

        _note_playback_event(
            self,
            "playback_started",
            reason="initial_commands_accepted",
            operating_context_recently_observed=not guard.unverified,
        )

        self._set_apply_checked(True)
        self._update_progress()
        self._refresh_controls()

    def _lock_normal_controls(self):
        if self.voltage:
            for widget in (self.ui.PatchClamp_toggleButton, self.ui.Spikeling_PatchClamp_slider,
                           self.host.patch_clamp_binding.editor, self.ui.PatchClampMode_toggleButton,
                           self.ui.Spikeling_PatchClamp_MembraneModel_comboBox):
                self._locked_widgets.append((widget, widget.isEnabled()))
                widget.setEnabled(False)
            return
        for toggle, binding in (
            (
                self.ui.StimFre_toggleButton,
                self.host.stimulus_frequency_binding,
            ),
            (
                self.ui.StimStr_toggleButton,
                self.host.stimulus_strength_binding,
            ),
        ):
            binding.cancel_pending()

            # Allow normal toggle animation and binding synchronisation.
            toggle.setChecked(False)
            binding.set_active(False)

            self._locked_widgets.append(
                (toggle, toggle.isEnabled())
            )
            toggle.setEnabled(False)

            binding.editor.setText(self.tr("Custom stimulus"))

        # Prevent changing the waveform's interpretation mid-playback.
        for widget in (
            self.ui.PatchClampMode_toggleButton,
            self.ui.Spikeling_PatchClamp_MembraneModel_comboBox,
        ):
            self._locked_widgets.append(
                (widget, widget.isEnabled())
            )
            widget.setEnabled(False)

    def _unlock_normal_controls(self):
        for widget, was_enabled in self._locked_widgets:
            widget.setEnabled(was_enabled)

        self._locked_widgets.clear()

        if self.voltage:
            return

        # Refresh normal readings through their public binding API.
        for binding in (
            self.host.stimulus_frequency_binding,
            self.host.stimulus_strength_binding,
        ):
            binding.set_value(binding.value, send=False)

    def _write(self, command):
        if serial_port.is_open and serial_port.write(command):
            return True

        self.stop(send=False, reason="serial_write_failed")
        self._set_status("Stopped: serial write failed")
        return False

    def _send_next_sample(self):
        value = self.samples[self.index]

        # The firmware holds the last command between changes.
        if value != self.last_sent_value:
            command = f"VCMD {value:.2f}\n" if self.voltage else f"SC1 {int(value)}\n"
            if not self._write(command):
                return False

            self.last_sent_value = value
            if self.voltage:
                self.command_timer.start(1000)

        self.index += 1
        return True

    def voltage_sample_ready(self, command_mv):
        if command_mv is not None and abs(command_mv - self.last_sent_value) < 0.005:
            self.command_timer.stop()
            return True
        if not self.command_timer.isActive():
            self.command_timer.start(1000)
        return False

    def voltage_command_timeout(self):
        if not self.running:
            return

        self.stop(
            send=False,
            reason="voltage_confirmation_timeout",
        )
        self._set_status("Stopped: board did not confirm command voltage")

    def voltage_loop_start(self):
        return self.index == 1

    def scheduled_step(self):
        if self.running:
            return self.step_schedule.get(self.index - 1, NO_STEP)
        return NO_STEP

    def advance_after_packet(self):
        if not self.running:
            return

        # Wait until the following packet before advancing beyond
        # the final sample of a loop.
        if self.index >= self.samples.size:
            self.completed_loops += 1

            if self.completed_loops >= self.requested_loops:
                self.stop(completed=True)
                return

            self.index = 0

            if not self.voltage and not self._write("TR\n"):
                return

            self._update_progress()

        self._send_next_sample()

    def _update_progress(self):
        self._set_status(
            "{file} — loop {current}/{total}",
            file=self.filename, current=self.completed_loops + 1, total=self.requested_loops,
        )

    def stop(self, *, send=True, completed=False, reason=None):
        """End host playback without claiming verified board restoration."""

        was_running = self.running
        self.running = False
        self._playback_context_guard = None
        self.command_timer.stop()

        self._set_apply_checked(False)

        if not was_running:
            self.last_sent_value = None
            self._refresh_controls()
            return

        self._unlock_normal_controls()

        if reason is None:
            reason = "completed" if completed else "user_stopped"

        command = None
        accepted = None
        restoration = "not_requested"

        locked = (
            getattr(serial_port, "command_stream_uncertain", False)
            is True
        )

        if send:
            if locked or not serial_port.is_open:
                restoration = "unavailable"
            else:
                if self.voltage:
                    if self.ui.PatchClamp_toggleButton.isChecked():
                        command = f"PC1 {self.host.patch_clamp_binding.value}\n"
                    else:
                        command = "PC0\n"
                else:
                    command = "SC0\n"

                accepted = bool(serial_port.write(command))

                restoration = (
                    "accepted_unverified" if accepted else "rejected"
                )

        # A host write may have activated the transport latch.
        locked = (
            getattr(serial_port, "command_stream_uncertain", False)
            is True
        )

        if locked:
            reason = "transport_uncertain"
            if accepted:
                accepted = False
                restoration = "rejected"

        elif send and accepted is not True:
            reason = "restoration_failed"

        # Even a complete enqueue is not proof of board application.
        self.board_output_unverified = True
        self.board_output_state = (
            "restoration_requested"
            if accepted is True else "unverified_after_custom_abort"
        )
        self.last_output_stimulus = self.filename

        _note_playback_event(
            self,
            "playback_stopped",
            reason=reason,
            host_waveform_completed=bool(completed),
            restoration_status=restoration,
            restore_command_accepted=accepted,
            restore_command=command.strip() if command else None,
        )

        self.last_sent_value = None

        if send and accepted is not True:
            self._set_status(
                "Stopped: board restoration could not be confirmed"
            )

        elif completed and accepted is True:
            self._set_status(
                "{file} — host waveform completed; "
                "board restoration requested",
                file=self.filename,
            )

        elif accepted is True:
            self._set_status(
                "Stopped: board restoration requested"
            )

        else:
            self._set_status("Host playback stopped")

        self._refresh_controls()

    def _on_connection_changed(self, connected):
        if not connected:
            reason = (
                "transport_uncertain"
                if getattr(
                    serial_port, "command_stream_uncertain", False
                ) is True
                else "connection_lost"
            )

            self.stop(send=False, reason=reason)

        self._refresh_controls()

    def restore_after_connection(self):
        """Abort stale playback and restore the normal stimulus route."""
        self.stop(send=False)

        if serial_port.is_open:
            serial_port.write("SC0\n")
            serial_port.write("FR0\n")
            serial_port.write("ST0\n")

        self._refresh_controls()

def _physical_control_caption():
    return QCoreApplication.translate("NeuronInterface", "Knob control")


class Spikeling():

    def ShowPage(self):
        self.ui.Spikeling_rightMenuContainer.setMinimumSize(QSize(menu_animation.spikerightMenu_max, 16777215))
        self.ui.Spikeling_Oscilloscope_widget.setBackground(DarkSolarized[0])
        self.ui.Spikeling_CustomStimulus_display.setBackground(DarkSolarized[0])
        self.ui.mainbody_stackedWidget.setCurrentWidget(self.ui.page_Spikeling_NeuronInterface)
        menu_animation.toggleMenu(self, self.ui.Spikeling_rightMenuContainer, menu_animation.spikerightMenu_min, menu_animation.spikerightMenu_max, menu_animation.animation_speed,
                                     self.ui.Spikeling_rightMenuSubContainer_pushButton, self.icon_SpikelingMenuRight, self.icon_SpikelingDropMenuRight, True)

    # Serial Port Functions
    def ChangePort(self):
        """Remember the selected port; only an explicit Connect click opens it."""
        graph = getattr(self, "spikeling_graph", None)
        supervisor = getattr(graph, "supervisor", None)
        if supervisor is not None and supervisor.state is not ConnectionState.IDLE:
            return
        port = self.ui.Spikeling_SelectPortComboBox.currentData()
        self.COM = port.port_name if port is not None else ""

    def ChangeSpeed(self):
        """Send the selected board pacing period and display its speed factor."""
        setting = setting_for_index(self.ui.Spikeling_Speed_slider.value(), hardware=True)
        self.ui.Spikeling_Speed_value.setText(setting.label)

        if serial_port.is_open:
            serial_port.write(f"DT {setting.firmware_dt_us}\n")

    # Control buzzer sound
    def ControlBuzzer(self):
        global serial_port
        if self.ui.Sound_pushButton.isChecked():
            theme_manager.set_widget_artwork(self.ui.Sound_pushButton, "SoundOFF.png")
            if serial_port.is_open:
                serial_port.write('BZ0' + '\n')
        else:
            theme_manager.set_widget_artwork(self.ui.Sound_pushButton, "SoundON.png")
            if serial_port.is_open:
                serial_port.write('BZ1' + '\n')
        self.spikeling_graph.refresh_indicator_captions()
        # Supersede older in-flight status queries after a local button command.
        self.spikeling_graph.request_indicator_status()

    # Control LED light
    def ControlLED(self):
        global serial_port
        if self.ui.LED_pushButton.isChecked():
            theme_manager.set_widget_artwork(self.ui.LED_pushButton, "LEDOFF.png")
            if serial_port.is_open:
                serial_port.write('LED0' + '\n')
        else:
            theme_manager.set_widget_artwork(self.ui.LED_pushButton, "LEDON.png")
            if serial_port.is_open:
                serial_port.write('LED1' + '\n')
        self.spikeling_graph.refresh_indicator_captions()
        # Supersede older in-flight status queries after a local button command.
        self.spikeling_graph.request_indicator_status()



    # Stimulus Frequency
    ##################################################
    def ConfigureStimulusFrequency(self):
        """Connect the frequency slider, editable reading and serial commands."""

        if hasattr(self, "stimulus_frequency_binding"):
            return

        slider = self.ui.Spikeling_StimFre_slider

        # Preserve the constants used by the existing frequency conversion.
        self.Stim_DutyCycle = 500
        self.Stim_MinCycle = 10
        duty_cycle = self.Stim_DutyCycle
        minimum_cycle = self.Stim_MinCycle

        def period_from_position(position):
            return ( duty_cycle - position * duty_cycle / 100 + minimum_cycle )

        # Every available slider position must produce a positive period.
        if min(period_from_position(slider.minimum()), period_from_position(slider.maximum()),) <= 0:
            raise ValueError("Stimulus-frequency slider range produces a non-positive period.")

        def frequency_from_position(position):
            """Convert a slider position into the existing frequency units."""
            return 10000 / period_from_position(position)

        def format_frequency(frequency):
            """Preserve the existing integer frequency display."""
            return str(round(frequency))

        def position_from_frequency(frequency):
            """Select the slider position giving the nearest frequency."""
            endpoint_frequencies = (
                frequency_from_position(slider.minimum()),
                frequency_from_position(slider.maximum()),
            )

            lower = min(endpoint_frequencies)
            upper = max(endpoint_frequencies)

            if not lower <= frequency <= upper:
                raise ValueError("Frequency is outside the available range.")

            # Integer readings can represent several slider positions.
            # Re-entering the displayed value should preserve the current one.
            current_position = slider.value()
            current_text = format_frequency(frequency_from_position(current_position))

            if frequency == float(current_text):
                return current_position

            # Invert the existing frequency equation.
            raw_position = ( (duty_cycle + minimum_cycle - 10000 / frequency) * 100 / duty_cycle )

            # Compare neighbouring positions in frequency units.
            # Simply rounding raw_position is less accurate for this
            # nonlinear mapping.
            candidates = {
                max(
                    slider.minimum(),
                    min(slider.maximum(), math.floor(raw_position)),
                ),
                max(
                    slider.minimum(),
                    min(slider.maximum(), math.ceil(raw_position)),
                ),
            }

            return min(
                candidates,
                key=lambda position: (
                    abs(frequency_from_position(position) - frequency),
                    position,
                ),
            )

        binding = SliderBinding(
            slider=slider,
            editor=self.ui.Spikeling_StimFre_readings,
            alignment=Qt.AlignmentFlag.AlignCenter,
            active=self.ui.StimFre_toggleButton.isChecked(),
            default_position=0,
            disabled_text=_physical_control_caption,
            active_editor_style=( "color: rgb" + str(tuple(DarkSolarized[5])) + "; font: 700 10pt;" ),
            disabled_editor_style=( "color: rgb(88, 110, 117);" "font-size: 9pt;" "font-weight: 400;" ),
            to_display=frequency_from_position,
            to_slider=position_from_frequency,
            format_value=format_frequency,
            interval_ms=40,
        )

        self.stimulus_frequency_binding = binding

        def remember_value(position):
            # Preserve the existing attributes and their meanings.
            self.StimFreValue = -position
            self.setTextStimFre = format_frequency(frequency_from_position(position))

        def apply_value(position):
            if serial_port.is_open:
                serial_port.write(f"FR1 {-position}\n")

        def disable_control():
            if serial_port.is_open:
                serial_port.write("FR0\n")

        def connection_changed(connected):
            binding.cancel_pending()

        # Initialise application attributes without sending a command.
        remember_value(binding.value)

        binding.valueChanged.connect(remember_value)
        binding.applyRequested.connect(apply_value)
        binding.disableRequested.connect(disable_control)

        self.ui.StimFre_toggleButton.toggled.connect(binding.set_active)

        serial_port.connection_changed.connect(connection_changed)



    # Stimulus Strength
    ##################################################
    def ConfigureStimulusStrength(self):
        """Create and connect the stimulus-strength slider binding once."""

        # Avoid duplicate connections if setup is called again.
        if hasattr(self, "stimulus_strength_binding"):
            return

        binding = SliderBinding(
            slider=self.ui.Spikeling_StimStr_slider,
            editor=self.ui.Spikeling_StimStr_readings,
            alignment=Qt.AlignmentFlag.AlignCenter,
            active=self.ui.StimStr_toggleButton.isChecked(),
            default_position=0,
            disabled_text=_physical_control_caption,
            active_editor_style=("color: rgb" + str(tuple(DarkSolarized[5])) + "; font: 700 10pt;"),
            disabled_editor_style=("color: rgb(88, 110, 117);" "font-size: 9pt;" "font-weight: 400;"),
            to_display=float,
            to_slider=float,
            format_value=lambda value: f"{value:.0f}",
            interval_ms=40,
        )

        # Keep a reference and initialise the application value.
        self.stimulus_strength_binding = binding
        self.StimStrValue = binding.value

        def remember_value(value):
            self.StimStrValue = value

        def apply_value(value):
            if serial_port.is_open:
                serial_port.write(f"ST1 {value}\n")

        def disable_control():
            if serial_port.is_open:
                serial_port.write("ST0\n")

        def connection_changed(connected):
            # Discard updates scheduled before a connection transition.
            binding.cancel_pending()

        binding.valueChanged.connect(remember_value)
        binding.applyRequested.connect(apply_value)
        binding.disableRequested.connect(disable_control)

        self.ui.StimStr_toggleButton.toggled.connect(binding.set_active)

        serial_port.connection_changed.connect(connection_changed)


    # Custom Stimulus
    def ConfigureCustomStimulus(self):
        """Create the custom-stimulus controller once."""

        if hasattr(self, "custom_stimulus_controller"):
            return

        self.custom_stimulus_controller = CustomStimulusController(self)


    # Patch Clamp
    ##################################################
    def ConfigurePatchClamp(self):
        """Configure CC/VC presentation, slider binding and serial callbacks."""

        if hasattr(self, "patch_clamp_binding"):
            return

        slider = self.ui.Spikeling_PatchClamp_slider
        mode_toggle = self.ui.PatchClampMode_toggleButton
        override_toggle = self.ui.PatchClamp_toggleButton

        membrane_combo = self.ui.Spikeling_PatchClamp_MembraneModel_comboBox
        membrane_label = self.ui.Spikeling_PatchClamp_MembraneModel_label
        # Keep the canonical recording values and firmware mapping independent of the captions.
        membrane_combo.setItemData(0, "Active")
        membrane_combo.setItemData(1, "Passive")
        with QSignalBlocker(membrane_combo):
            membrane_combo.setCurrentIndex(membrane_combo.findData("Active"))

        modes = {
            False: {
                "minimum": -100,
                "maximum": 100,
                "default": 0,
                "colour": "rgb(133, 153, 0)",
                "fill": "#859900",
            },
            True: {
                "minimum": -110,
                "maximum": 30,
                "default": -70,
                "colour": "rgb(220, 50, 47)",
                "fill": "#DC322F",
            },
        }

        initial = modes[mode_toggle.isChecked()]

        # Set the correct initial range before constructing the binding.
        with QSignalBlocker(slider):
            slider.setRange(initial["minimum"], initial["maximum"])
            slider.setValue(initial["default"])

        binding = SliderBinding(
            slider=slider,
            editor=self.ui.Spikeling_PatchClamp_readings,
            alignment=Qt.AlignmentFlag.AlignCenter,
            active=override_toggle.isChecked(),
            default_position=initial["default"],
            disabled_text=_physical_control_caption,
            active_editor_style=(f"color: {initial['colour']}; font: 700 10pt;"),
            disabled_editor_style=("color: rgb(88, 110, 117);""font-size: 9pt;""font-weight: 400;"),
            to_display=float,
            to_slider=float,
            format_value=lambda value: f"{value:.0f}",
            interval_ms=40,
        )

        self.patch_clamp_binding = binding

        def remember_value(value):
            self.PatchClampValue = value

            # Preserve the attribute used by the previous implementation.
            self.InjectedCurrent = value

        def apply_value(value):
            if serial_port.is_open:
                serial_port.write(f"PC1 {value}\n")

        def disable_control():
            if serial_port.is_open:
                serial_port.write("PC0\n")

        def select_mode(is_vc, *, send=True):
            """Update the complete GUI before sending the new clamp mode."""
            # A user-requested CC -> VC transition defaults to Active. Board
            # status adoption uses send=False and must preserve its backend.
            # Block the combo callback so only the normal mode sync writes.
            if is_vc and send:
                with QSignalBlocker(membrane_combo):
                    membrane_combo.setCurrentIndex(membrane_combo.findData("Active"))
            settings = modes[bool(is_vc)]
            colour = settings["colour"]

            binding.reconfigure(
                minimum=settings["minimum"],
                maximum=settings["maximum"],
                default_position=settings["default"],
                active_editor_style=f"color: {colour}; font: 700 10pt;",
            )

            # Update labels inside Spikeling_PatchClampSelector_label.
            cc_colour = ("rgb(88, 110, 117)"if is_vc else "rgb(133, 153, 0)"
            )
            vc_colour = ("rgb(220, 50, 47)"if is_vc else "rgb(88, 110, 117)"
            )

            self.ui.Spikeling_CurrentClamp_label.setStyleSheet(f"color: {cc_colour}; font: 700 10pt;")
            self.ui.Spikeling_VoltageClamp_label.setStyleSheet(f"color: {vc_colour}; font: 700 10pt;")

            # Membrane-model selection is available only in VC.
            membrane_colour = ("rgb(190, 205, 205)" if is_vc else "rgb(88, 110, 117)")
            membrane_combo.setEnabled(bool(is_vc))
            membrane_combo.setStyleSheet(f"color: {membrane_colour};")
            membrane_label.setStyleSheet(f"color: {membrane_colour};")

            # Update contents of Spikeling_PatchClamp_Command_frame.
            self.spikeling_graph.retranslate_clamp_label()

            slider.set_fill_color(settings["fill"])
            override_toggle.set_active_color(settings["fill"])

            minimum = settings["minimum"]
            maximum = settings["maximum"]
            midpoint = (minimum + maximum) // 2

            self.ui.Spikeling_PatchClamp_values_min.setText(str(minimum))
            self.ui.Spikeling_PatchClamp_values_0.setText(str(midpoint))
            self.ui.Spikeling_PatchClamp_values_max.setText(str(maximum))

            # Update graph units even during initial UI configuration.
            graph = getattr(self, "spikeling_graph", None)

            if graph is not None:
                graph.configure_current_axis(voltage_clamp=bool(is_vc))

            if send:
                Spikeling.SyncPatchClampState(self)

        def connection_changed(connected):
            # Reconnection restoration happens after the board handshake.
            binding.cancel_pending()

        def select_membrane_model(index):
            # Change the backend without resetting the holding-voltage slider.
            if mode_toggle.isChecked():
                Spikeling.SyncPatchClampState(self)

        remember_value(binding.value)

        binding.valueChanged.connect(remember_value)
        binding.applyRequested.connect(apply_value)
        binding.disableRequested.connect(disable_control)

        override_toggle.toggled.connect(binding.set_active)
        mode_toggle.toggled.connect(select_mode)
        membrane_combo.currentIndexChanged.connect(select_membrane_model)

        serial_port.connection_changed.connect(connection_changed)

        # Initialise presentation without sending commands.
        self._present_reported_clamp_mode = select_mode
        select_mode(mode_toggle.isChecked(), send=False)

    def SyncPatchClampState(self):
        """
        Synchronise the patch-clamp mode with the firmware.

        The CC/VC toggle determines the graph's current units.
        The Patch Clamp override toggle determines whether PC1
        or the physical potentiometer controls the command.

        Called with the MainWindow instance as self.
        """

        binding = getattr(self, "patch_clamp_binding", None)

        if binding is None:
            return

        binding.cancel_pending()

        # The clamp mode is determined only by the CC/VC toggle.
        is_vc = self.ui.PatchClampMode_toggleButton.isChecked()

        # Update the existing graph object, not MainWindow.
        graph = getattr(self, "spikeling_graph", None)

        if graph is not None:
            graph.configure_current_axis(voltage_clamp=is_vc)

        # Allow local GUI presentation to update while disconnected.
        if not serial_port.is_open:
            return

        # Tell the firmware which model to use.
        # PC1 is interpreted in the correct units only after VCM.
        if not serial_port.write(f"VCM {int(is_vc)}\n"):
            return
        # Select the actual membrane backend when voltage clamp is active.
        if is_vc:
            combo = self.ui.Spikeling_PatchClamp_MembraneModel_comboBox
            active_model = {"Active": 1, "Passive": 0}[combo.currentData()]

            if not serial_port.write(f"VCA {active_model}\n"):
                return

        # Independently select GUI override or physical potentiometer.
        if self.ui.PatchClamp_toggleButton.isChecked():
            # An inherited fractional host holding is not a valid integer
            # slider command. Do not replay its placeholder on restore or
            # backend selection; explicit release/representable input resolves it.
            if not binding.has_unrepresented_reported_value:
                serial_port.write(f"PC1 {binding.value}\n")
        else:
            serial_port.write("PC0\n")


    # Noise
    ##################################################
    def ConfigureNoise(self):
        """Configure GUI noise level; samples are generated by the ESP32."""

        if hasattr(self, "noise_binding"):
            return

        binding = SliderBinding(
            slider=self.ui.Spikeling_Noise_slider,
            editor=self.ui.Spikeling_Noise_readings,
            alignment=Qt.AlignmentFlag.AlignCenter,
            active=self.ui.Noise_toggleButton.isChecked(),
            default_position=0,
            disabled_text=_physical_control_caption,
            active_editor_style=("color: rgb" + str(tuple(DarkSolarized[4])) + "; font: 700 10pt;" ),
            disabled_editor_style=( "color: rgb(88, 110, 117);" "font-size: 9pt;" "font-weight: 400;"),
            to_display=float,
            to_slider=float,
            format_value=lambda value: f"{value:.0f}",
            interval_ms=40,
        )

        self.noise_binding = binding
        self.NoiseValue = binding.value

        def remember_value(value):
            self.NoiseValue = value

        def apply_value(value):
            # Send the level once; the ESP32 generates subsequent samples.
            if serial_port.is_open:
                serial_port.write(f"NOA {value}\n")

        def disable_control():
            if serial_port.is_open:
                serial_port.write("NO0\n")

        def connection_changed(connected):
            binding.cancel_pending()

        binding.valueChanged.connect(remember_value)
        binding.applyRequested.connect(apply_value)
        binding.disableRequested.connect(disable_control)

        self.ui.Noise_toggleButton.toggled.connect(binding.set_active)

        serial_port.connection_changed.connect(connection_changed)

    def SyncNoiseState(self):
        """Restore the GUI noise level or physical control after connection."""
        binding = getattr(self, "noise_binding", None)

        if binding is None:
            return

        binding.cancel_pending()

        if not serial_port.is_open:
            return

        if binding.active:
            binding.apply_current()
        else:
            serial_port.write("NO0\n")




    # Photoreceptor Parameters
    ##################################################
    def ConfigurePhotoreceptors(self):
        """Configure gain, decay and recovery slider/editor bindings."""

        active_style = (
                "color: rgb"
                + str(tuple(DarkSolarized[4]))
                + "; font: 700 10pt;"
        )

        disabled_style = (
            "color: rgb(88, 110, 117);"
            "font-size: 9pt;"
            "font-weight: 400;"
        )

        def register(
                *,
                binding_name,
                slider,
                editor,
                toggle,
                value_attribute,
                default_position,
                scale,
                decimals,
                disabled_text,
                apply_command,
                disable_command,
        ):
            """Create one binding and its parameter-specific callbacks."""
            if hasattr(self, binding_name):
                return

            binding = SliderBinding(
                slider=slider,
                editor=editor,
                alignment=Qt.AlignmentFlag.AlignCenter,

                active=toggle.isChecked(),
                default_position=default_position,
                disabled_text=disabled_text,

                active_editor_style=active_style,
                disabled_editor_style=disabled_style,

                to_display=lambda position: position / scale,
                to_slider=lambda value: value * scale,
                format_value=lambda value: f"{value:.{decimals}f}",
                interval_ms=40,
            )

            setattr(self, binding_name, binding)

            # Preserve existing attributes in integer slider units.
            setattr(self, value_attribute, binding.value)

            def remember_value(position):
                setattr(self, value_attribute, position)

            def apply_value(position):
                if serial_port.is_open:
                    argument = f"{position / scale:.{decimals}f}"
                    serial_port.write(
                        f"{apply_command} {argument}\n"
                    )

            def disable_control():
                if serial_port.is_open:
                    serial_port.write(f"{disable_command}\n")

            def connection_changed(connected):
                binding.cancel_pending()

            binding.valueChanged.connect(remember_value)
            binding.applyRequested.connect(apply_value)
            binding.disableRequested.connect(disable_control)

            toggle.toggled.connect(binding.set_active)
            serial_port.connection_changed.connect(connection_changed)

        register(
            binding_name="photo_gain_binding",
            slider=self.ui.Spikeling_PR_PhotoGain_slider,
            editor=self.ui.Spikeling_PR_Photogain_readings,
            toggle=self.ui.PhotoGain_toggleButton,
            value_attribute="PhotoGain",
            default_position=0,
            scale=1,
            decimals=0,
            disabled_text=_physical_control_caption,
            apply_command="PG1",
            disable_command="PG0",
        )

        register(
            binding_name="photo_decay_binding",
            slider=self.ui.Spikeling_PR_Decay_slider,
            editor=self.ui.Spikeling_PR_Decay_readings,
            toggle=self.ui.PhotoDecay_toggleButton,
            value_attribute="PhotoDecay",
            default_position=100,
            scale=100000,
            decimals=5,
            disabled_text=lambda: QCoreApplication.translate("NeuronInterface", "Default: 0.001"),
            apply_command="PD1",
            disable_command="PD0",
        )

        register(
            binding_name="photo_recovery_binding",
            slider=self.ui.Spikeling_PR_Recovery_slider,
            editor=self.ui.Spikeling_PR_Recovery_readings,
            toggle=self.ui.PhotoRecovery_toggleButton,
            value_attribute="PhotoRecovery",
            default_position=25,
            scale=1000,
            decimals=3,
            disabled_text=lambda: QCoreApplication.translate("NeuronInterface", "Default: 0.025"),
            apply_command="PR1",
            disable_command="PR0",
        )

    def SyncPhotoreceptorState(self):
        """Restore photoreceptor overrides or defaults after connection."""
        if not serial_port.is_open:
            return

        controls = (
            ("photo_gain_binding", "PG0"),
            ("photo_decay_binding", "PD0"),
            ("photo_recovery_binding", "PR0"),
        )

        for binding_name, disable_command in controls:
            binding = getattr(self, binding_name, None)

            if binding is None:
                continue

            binding.cancel_pending()

            if binding.active:
                binding.apply_current()
            else:
                serial_port.write(f"{disable_command}\n")

    # Synapse 1 Parameters
    ##################################################
    def ConfigureSynapse1(self):
        """Configure synapse 1 gain and decay slider/editor bindings."""

        if hasattr(self, "synapse1_gain_binding"):
            return

        active_style = ("color: rgb" + str(tuple(DarkSolarized[7])) + "; font: 700 10pt;" )
        disabled_style = ( "color: rgb(88, 110, 117);" "font-size: 9pt;" "font-weight: 400;" )

        # Gain: displayed and transmitted in integer slider units.
        gain = SliderBinding(
            slider=self.ui.Spikeling_Synapse1_slider,
            editor=self.ui.Spikeling_Synapse1_Gain_readings,
            alignment=Qt.AlignmentFlag.AlignCenter,
            active=self.ui.Synapse1_Gain_toggleButton.isChecked(),
            default_position=0,
            disabled_text=_physical_control_caption,
            active_editor_style=active_style,
            disabled_editor_style=disabled_style,
            to_display=float,
            to_slider=float,
            format_value=lambda value: f"{value:.0f}",
            interval_ms=40,
        )

        # Decay: display the factor, but transmit the integer position.
        decay = SliderBinding(
            slider=self.ui.Spikeling_Synapse1_Decay_slider,
            editor=self.ui.Spikeling_Synapse1_Decay_readings,
            alignment=Qt.AlignmentFlag.AlignCenter,
            active=self.ui.Synapse1Decay_toggleButton.isChecked(),
            default_position=995,
            disabled_text=lambda: QCoreApplication.translate("NeuronInterface", "Default: 0.995"),
            active_editor_style=active_style,
            disabled_editor_style=disabled_style,
            to_display=lambda position: position / 1000,
            to_slider=lambda value: value * 1000,
            format_value=lambda value: f"{value:.3f}",
            interval_ms=40,
        )

        self.synapse1_gain_binding = gain
        self.synapse1_decay_binding = decay

        # Preserve existing application attributes in slider units.
        self.Synapse1Gain = gain.value
        self.Synapse1Decay = decay.value

        def remember_gain(position):
            self.Synapse1Gain = position

        def remember_decay(position):
            self.Synapse1Decay = position

        def apply_gain(position):
            if serial_port.is_open:
                serial_port.write(f"SG11 {position}\n")

        def apply_decay(position):
            if serial_port.is_open:
                serial_port.write(f"SD11 {position}\n")

        def disable_gain():
            if serial_port.is_open:
                serial_port.write("SG10\n")

        def disable_decay():
            if serial_port.is_open:
                serial_port.write("SD10\n")

        def connection_changed(connected):
            gain.cancel_pending()
            decay.cancel_pending()

        gain.valueChanged.connect(remember_gain)
        gain.applyRequested.connect(apply_gain)
        gain.disableRequested.connect(disable_gain)

        decay.valueChanged.connect(remember_decay)
        decay.applyRequested.connect(apply_decay)
        decay.disableRequested.connect(disable_decay)

        self.ui.Synapse1_Gain_toggleButton.toggled.connect(
            gain.set_active
        )
        self.ui.Synapse1Decay_toggleButton.toggled.connect(
            decay.set_active
        )

        serial_port.connection_changed.connect(connection_changed)

    def SyncSynapse1State(self):
        """Restore synapse 1 overrides or hardware/default control."""
        if not serial_port.is_open:
            return

        controls = (
            ("synapse1_gain_binding", "SG10"),
            ("synapse1_decay_binding", "SD10"),
        )

        for binding_name, disable_command in controls:
            binding = getattr(self, binding_name, None)

            if binding is None:
                continue

            binding.cancel_pending()

            if binding.active:
                binding.apply_current()
            else:
                serial_port.write(f"{disable_command}\n")



    # Synapse 2 Parameters
    ##################################################
    def ConfigureSynapse2(self):
        """Configure synapse 2 gain and decay slider/editor bindings."""

        if hasattr(self, "synapse2_gain_binding"):
            return

        active_style = ("color: rgb" + str(tuple(DarkSolarized[10])) + "; font: 700 10pt;")

        disabled_style = ("color: rgb(88, 110, 117);" "font-size: 9pt;" "font-weight: 400;")

        gain = SliderBinding(
            slider=self.ui.Spikeling_Synapse2_slider,
            editor=self.ui.Spikeling_Synapse2_Gain_readings,
            alignment=Qt.AlignmentFlag.AlignCenter,
            active=self.ui.Synapse2_Gain_toggleButton.isChecked(),
            default_position=0,
            disabled_text=_physical_control_caption,
            active_editor_style=active_style,
            disabled_editor_style=disabled_style,
            to_display=float,
            to_slider=float,
            format_value=lambda value: f"{value:.0f}",
            interval_ms=40,
        )

        decay = SliderBinding(
            slider=self.ui.Spikeling_Synapse2_Decay_slider,
            editor=self.ui.Spikeling_Synapse2_Decay_readings,
            alignment=Qt.AlignmentFlag.AlignCenter,
            active=self.ui.Synapse2Decay_toggleButton.isChecked(),
            default_position=990,
            disabled_text=lambda: QCoreApplication.translate("NeuronInterface", "Default: 0.990"),
            active_editor_style=active_style,
            disabled_editor_style=disabled_style,
            to_display=lambda position: position / 1000,
            to_slider=lambda value: value * 1000,
            format_value=lambda value: f"{value:.3f}",
            interval_ms=40,
        )

        self.synapse2_gain_binding = gain
        self.synapse2_decay_binding = decay

        # Preserve existing application attributes in slider units.
        self.Synapse2Gain = gain.value
        self.Synapse2Decay = decay.value

        def remember_gain(position):
            self.Synapse2Gain = position

        def remember_decay(position):
            self.Synapse2Decay = position

        def apply_gain(position):
            if serial_port.is_open:
                serial_port.write(f"SG21 {position}\n")

        def apply_decay(position):
            if serial_port.is_open:
                serial_port.write(f"SD21 {position}\n")

        def disable_gain():
            if serial_port.is_open:
                serial_port.write("SG20\n")

        def disable_decay():
            if serial_port.is_open:
                serial_port.write("SD20\n")

        def connection_changed(connected):
            gain.cancel_pending()
            decay.cancel_pending()

        gain.valueChanged.connect(remember_gain)
        gain.applyRequested.connect(apply_gain)
        gain.disableRequested.connect(disable_gain)

        decay.valueChanged.connect(remember_decay)
        decay.applyRequested.connect(apply_decay)
        decay.disableRequested.connect(disable_decay)

        self.ui.Synapse2_Gain_toggleButton.toggled.connect(
            gain.set_active
        )
        self.ui.Synapse2Decay_toggleButton.toggled.connect(
            decay.set_active
        )

        serial_port.connection_changed.connect(connection_changed)

    def SyncSynapse2State(self):
        """Restore synapse 2 overrides or hardware/default control."""
        if not serial_port.is_open:
            return

        controls = (
            ("synapse2_gain_binding", "SG20"),
            ("synapse2_decay_binding", "SD20"),
        )

        for binding_name, disable_command in controls:
            binding = getattr(self, binding_name, None)

            if binding is None:
                continue

            binding.cancel_pending()

            if binding.active:
                binding.apply_current()
            else:
                serial_port.write(f"{disable_command}\n")




    # Pharmacology Parameters
    ##################################################
    def ConfigureDrugSliders(self):
        """Create one independent slider/editor binding for each drug."""

        if getattr(self, "_drug_setup_complete", False):
            return

        self.drug_controls = []
        self._drug_last_commands = {}

        active_style = ("color: rgb" + str(tuple(DarkSolarized[8])) + "; font: 700 10pt;")
        disabled_style = ("color: rgb(88, 110, 117);" "font-size: 9pt;" "font-weight: 400;")

        def register(
                *,
                widget_key,
                toggle,
                drug_index,
                scale,
                decimals,
                label,
        ):
            """Create one drug binding with its own widgets and conversions."""
            prefix = f"Spikeling_Pharmacology_{widget_key}"

            slider = getattr(self.ui, f"{prefix}_slider")
            editor = getattr(self.ui, f"{prefix}_readings")

            # More positions allow decimal concentrations to be entered.
            with QSignalBlocker(slider):
                slider.setRange(0, 1000)
                slider.setSingleStep(1)
                slider.setPageStep(100)
                slider.setValue(0)

            binding = SliderBinding(
                slider=slider,
                editor=editor,
                alignment=Qt.AlignmentFlag.AlignCenter,
                active=toggle.isChecked(),
                default_position=0,
                disabled_text=f"{0:.{decimals}f}",
                active_editor_style=active_style,
                disabled_editor_style=disabled_style,
                to_display=lambda position: position / scale,
                to_slider=lambda value: value * scale,
                format_value=lambda value: f"{value:.{decimals}f}",
                interval_ms=40,
            )

            # Keep units visible without including them in editable text.
            getattr(self.ui, f"{prefix}_Label").setText(label)

            self.drug_controls.append({
                "binding": binding,
                "toggle": toggle,
                "index": drug_index,
                "label": label,
                "scale": scale,
                "decimals": decimals,
            })

            def apply_value(position):
                Spikeling.SyncDrugState(self)

            def disable_drug():
                Spikeling.SyncDrugState(self)

            binding.applyRequested.connect(apply_value)
            binding.disableRequested.connect(disable_drug)
            toggle.toggled.connect(binding.set_active)

            return binding

        self.ttx_binding = register(
            widget_key="TTX",
            toggle=self.ui.TTX_toggleButton,
            drug_index=0,
            scale=10,
            decimals=1,
            label="TTX (nM)",
        )

        self.tea_binding = register(
            widget_key="TEA",
            toggle=self.ui.TEA_toggleButton,
            drug_index=1,
            scale=100,
            decimals=2,
            label="TEA (mM)",
        )

        self.fourap_binding = register(
            widget_key="4AP",
            toggle=self.ui.FourAP_toggleButton,
            drug_index=3,
            scale=100,
            decimals=2,
            label="4-AP (mM)",
        )

        self.apamin_binding = register(
            widget_key="Apamin",
            toggle=self.ui.Apamin_toggleButton,
            drug_index=2,
            scale=10,
            decimals=1,
            label="Apamin (nM)",
        )

        self.nbqx_binding = register(
            widget_key="NBQX",
            toggle=self.ui.NBQX_toggleButton,
            drug_index=4,
            scale=100,
            decimals=2,
            label="NBQX (µM)",
        )

        self.apv_binding = register(
            widget_key="APV",
            toggle=self.ui.APV_toggleButton,
            drug_index=6,
            scale=10,
            decimals=1,
            label="APV (µM)",
        )

        self.gabazine_binding = register(
            widget_key="Gabazine",
            toggle=self.ui.Gabazine_toggleButton,
            drug_index=5,
            scale=100,
            decimals=2,
            label="Gabazine (µM)",
        )

        self.gvia_binding = register(
            widget_key="GVIA",
            toggle=self.ui.GVIA_toggleButton,
            drug_index=7,
            scale=10,
            decimals=1,
            label="ω-GVIA (nM)",
        )

        def connection_changed(connected):
            # Previously queued commands must not cross connection sessions.
            for control in self.drug_controls:
                control["binding"].cancel_pending()
            for control in getattr(self, "release_controls", {}).values():
                control["probability"].cancel_pending()

            # A new connection requires a complete configuration replay.
            self._drug_last_commands = {}

        serial_port.connection_changed.connect(connection_changed)

        clear_button = self.ui.Spikeling_Pharmacology_Clear_pushButton

        clear_button.setCheckable(False)
        clear_button.setCursor(Qt.CursorShape.PointingHandCursor)

        clear_button.setStyleSheet("""
            QPushButton#Spikeling_Pharmacology_Clear_pushButton {color: #B58900; background-color: #073642; border: 1px solid #586E75; border-radius: 4px;}

            QPushButton#Spikeling_Pharmacology_Clear_pushButton:hover {color: #002B36; background-color: #B58900; border-color: #B58900;}

            QPushButton#Spikeling_Pharmacology_Clear_pushButton:pressed {color: #FDF6E3; background-color: #806000; border-color: #806000;}

            QPushButton#Spikeling_Pharmacology_Clear_pushButton:disabled {color: #586E75; background-color: #073642; border-color: #073642;}
        """)

        clear_button.clicked.connect(lambda checked=False: Spikeling.ClearAllDrugs(self))

        self._drug_setup_complete = True


    def ConfigureProbabilisticRelease(self):
        """Bind each synapse's release probability and advanced settings."""
        self.release_controls = {}
        self.release_seed = 20261028  # Firmware default, shared by both synapses.

        for synapse in (1, 2):
            prefix = f"Spikeling_Synapse{synapse}_Release"
            slider = getattr(self.ui, f"{prefix}_slider")
            # This binding uses integer percentage points, even with an older form.
            slider.setRange(1, 100)
            default_probability_percent = 35
            slider.setValue(default_probability_percent)
            editor = getattr(self.ui, f"{prefix}_readings")
            toggle = getattr(self.ui, f"Synapse{synapse}Release_toggleButton")
            advanced_button = getattr(self.ui, f"{prefix}_Avanced_pushButton")
            binding = SliderBinding(
                slider, editor,
                alignment=Qt.AlignmentFlag.AlignCenter,
                active=toggle.isChecked(),
                default_position=default_probability_percent,
                disabled_text="",
                to_display=lambda position: position / 100,
                to_slider=lambda probability: probability * 100,
                format_value=lambda probability: f"{probability:.2f}",
            )
            self.release_controls[synapse] = {"probability": binding, "sites": 4}
            toggle.toggled.connect(binding.set_active)
            binding.applyRequested.connect(lambda _value: Spikeling.SyncDrugState(self))
            binding.disableRequested.connect(lambda: Spikeling.SyncDrugState(self))
            advanced_button.clicked.connect(
                lambda _checked=False, channel=synapse: Spikeling.EditProbabilisticRelease(self, channel)
            )

    def EditProbabilisticRelease(self, synapse):
        """Edit the site count for one synapse and the shared seed."""
        control = self.release_controls[synapse]
        settings = edit_release_settings(self, synapse, control["sites"], self.release_seed)
        if settings is None:
            return
        control["sites"], self.release_seed = settings
        if Spikeling.SyncDrugState(self) is False:
            show_popup(self, "Probabilistic release",
                       "The settings could not be sent. Check the connection and try again.")

    def SyncDrugState(self, force=False):
        """Synchronise pharmacology and probabilistic release on the board."""

        controls = getattr(self, "drug_controls", None)

        if controls is None:
            return

        # Apply all currently accepted values together.
        for control in controls:
            control["binding"].cancel_pending()

        if not serial_port.is_open:
            return

        cache = self._drug_last_commands

        if force:
            cache.clear()

        def send(command, argument):
            """Avoid repeating unchanged configuration commands."""
            argument = str(argument)

            if cache.get(command) == argument:
                return True

            if not serial_port.write(f"{command} {argument}\n"):
                cache.clear()
                return False

            # This records local write acceptance, not firmware acknowledgement.
            cache[command] = argument
            return True

        drug_enabled = any(
            control["binding"].active
            for control in controls
        )

        release_controls = getattr(self, "release_controls", {})
        release_enabled = any(control["probability"].active for control in release_controls.values())

        pharmacology_enabled = drug_enabled or release_enabled

        # On a new session, configure concentrations before enabling effects.
        # When the final user of pharmacology is disabled, turn effects off first.
        if not cache or not pharmacology_enabled:
            if not send("PH E", 0):
                return False

        # APV needs the NMDA/conductance synaptic model.
        use_nmda = self.apv_binding.active

        # GVIA needs the presynaptic CaV2.2 pathway.
        use_presynaptic_calcium = self.gvia_binding.active

        settings = (
            ("PH M", int(use_nmda)),
            ("PH N", int(use_nmda)),
            ("PH C", int(use_presynaptic_calcium)),
            ("PH R 1", 3),
            ("PH R 2", 3),
        )

        for command, argument in settings:
            if not send(command, argument):
                return False

        for control in controls:
            binding = control["binding"]

            concentration = (
                binding.value / control["scale"]
                if binding.active
                else 0.0
            )

            argument = (
                f"{concentration:.{control['decimals']}f}"
            )

            if not send(
                    f"PH D {control['index']}",
                    argument,
            ):
                return False

        # Set release parameters before enabling probabilistic release.
        for synapse, control in release_controls.items():
            binding = control["probability"]
            if binding.active:
                if not send(f"PH S {synapse}", control["sites"]):
                    return False
                if not send(f"PH P {synapse}", f"{binding.value / 100:.2f}"):
                    return False

        if release_enabled and not send("PH Z", self.release_seed):
            return False

        for synapse, control in release_controls.items():
            if not send(f"PH L {synapse}", int(control["probability"].active)):
                return False

        return send("PH E", int(pharmacology_enabled))

    def ClearAllDrugs(self):
        """Uncheck all drug toggles, reset concentrations and synchronise once."""

        controls = getattr(self, "drug_controls", None)

        if controls is None:
            return

        for control in controls:
            binding = control["binding"]
            toggle = control["toggle"]

            # Keep toggle signals active so PyToggle animates correctly.
            # Block binding signals to avoid individual serial updates.
            with QSignalBlocker(binding):
                toggle.setChecked(False)

                # Also reconcile the binding if it was already unchecked.
                binding.set_active(False)
                binding.set_value(0, send=False)

        Spikeling.SyncDrugState(self)


    def ConfigureNeuronPresets(self):
        """Bind the Designer items to the IDs in the firmware preset order."""
        combo = self.ui.Spikeling_NeuronModeComboBox
        for index, (*_, firmware_id) in enumerate(IzhikevichNeurons):
            combo.setItemData(index, firmware_id, NEURON_PRESET_ROLE)

    def SelectNeuronMode(self):
        if not serial_port.is_open:
            return

        combo = self.ui.Spikeling_NeuronModeComboBox
        preset = combo.currentData(NEURON_PRESET_ROLE)
        if preset is None:
            return
        if isinstance(preset, int):
            serial_port.write(f"NEU {preset}\n")
            return

        (
            self.a_Izhi, self.b_Izhi, self.c_Izhi, self.d_Izhi,
            self.PGain, self.PDecay, self.PRecovery,
            self.Syn1Gain, self.Syn1Decay, self.Syn2Gain, self.Syn2Decay,
        ) = preset
        # A custom model must not silently acquire peripheral control ownership.
        # CSV values use display units; SliderBinding uses integer slider positions.
        controls = (
            (self.photo_gain_binding, self.PGain, 1, "PG0", "PG1"),
            (self.photo_decay_binding, self.PDecay, 100000, "PD0", "PD1"),
            (self.photo_recovery_binding, self.PRecovery, 1000, "PR0", "PR1"),
            (self.synapse1_gain_binding, self.Syn1Gain, 1, "SG10", "SG11"),
            (self.synapse1_decay_binding, self.Syn1Decay, 1000, "SD10", "SD11"),
            (self.synapse2_gain_binding, self.Syn2Gain, 1, "SG20", "SG21"),
            (self.synapse2_decay_binding, self.Syn2Decay, 1000, "SD20", "SD21"),
        )
        # Validate every enabled override before changing any board or widget state.
        planned = []
        for binding, value, scale, release, command in controls:
            position = None
            if binding.active:
                scaled = value * scale
                if not math.isfinite(scaled) or not binding.slider.minimum() <= scaled <= binding.slider.maximum():
                    show_popup(self, QCoreApplication.translate("NeuronInterface", "Cannot load neuron"),
                               QCoreApplication.translate("NeuronInterface", "Custom parameter outside the enabled control range: ") + command)
                    return
                position = round(scaled)
            planned.append((binding, position, release))

        for binding, _, _ in planned:
            binding.cancel_pending()
        serial_port.write(f"NE {self.a_Izhi} {self.b_Izhi} {self.c_Izhi} {self.d_Izhi}\n")
        for binding, position, release in planned:
            if position is None:
                serial_port.write(f"{release}\n")
            else:
                binding.set_value(position, send=False)
                binding.apply_current()

    def BrowseNeuron(self):
        FileName, _= QFileDialog.getOpenFileName(caption=QCoreApplication.translate("NeuronInterface", "Select Neuron"),
                                                 dir=str(data_directory("Neurons")),
                                                 filter=QCoreApplication.translate('CustomStimulusController', 'CSV files (*.csv)'))

        if not FileName:
            return
        try:
            parameters = validate_board_neuron(read_neuron_csv(FileName))
        except (OSError, ValueError) as error:
            show_popup(self, QCoreApplication.translate("NeuronInterface", "Cannot load neuron"), str(error))
            return

        combo = self.ui.Spikeling_NeuronModeComboBox
        filename = os.path.splitext(os.path.basename(FileName))[0]
        combo.addItem(filename)
        index = combo.count() - 1
        combo.setItemData(index, parameters, NEURON_PRESET_ROLE)
        combo.setCurrentIndex(index)
        Spikeling.SelectNeuronMode(self)
