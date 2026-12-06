
########################################################################
#                          Libraries import                            #

from __future__ import annotations
from dataclasses import dataclass
from PySide6.QtCore import QSignalBlocker, Qt
from PySide6.QtWidgets import QMessageBox


from spikeling_gui.widgets.recording import prepare_recording, recording_path, style_recording_button
from spikeling_gui.appearance.dialogs import show_popup, themed_message_box
from spikeling_gui.widgets.sliders import SliderBinding

from .i18n import tr
from .recording_schema import SUFFIX

LEGACY_RECORDING_INDEX = 0

@dataclass(frozen=True)
class SliderReadout:
    """
    Declarative binding between a parameter slider, its toggle and its readout.

    Attributes
    ----------
    slider, toggle, readout : str
        Widget attribute names on the generated UI object.
    reset_value : int
        Raw default restored when the slider is disabled.
    display_scale : float
        Multiplier converting the raw slider value to the displayed quantity.
    """

    slider: str
    toggle: str
    readout: str
    reset_value: int
    display_scale: float


EXTRACELLULAR_CONTROLS = {
    "spread": SliderReadout(
        "ExtraCellular_Spread_Slider", "ExtraCellular_Spread_toggleButton",
        "ExtraCellular_Spread_Readings", reset_value=12, display_scale=0.1),
    "baseline_noise": SliderReadout(
        "ExtraCellular_BaselineNoise_Slider", "ExtraCellular_BaselineNoise_toggleButton",
        "ExtraCellular_BaselineNoise_Readings", reset_value=2, display_scale=1.0),
    "shared_noise": SliderReadout(
        "ExtraCellular_SharedNoise_Slider", "ExtraCellular_SharedNoise_toggleButton",
        "ExtraCellular_SharedNoise_Readings", reset_value=2, display_scale=1.0),
    "hum_noise": SliderReadout(
        "ExtraCellular_HumNoise_Slider", "ExtraCellular_HumNoise_toggleButton",
        "ExtraCellular_HumNoise_Readings", reset_value=0, display_scale=1.0),
}


class Scope():

    def __init__(self, parent):
        self.parent = parent
        self.ui = parent.ui


    # ------------------------------------------------------------------
    # Page selection
    # ------------------------------------------------------------------
    def ShowPage(self):
        self.ui.mainbody_stackedWidget.setCurrentWidget(self.ui.page_ExtraCellular_Scope)


    # ------------------------------------------------------------------
    # Source selection: hardware vs emulator
    # ------------------------------------------------------------------
    def UpdateSource(self) -> None:
        """Apply a source change at a recording boundary."""
        extracellular_graph = getattr(self.parent, "extracellular_graph", None)
        if extracellular_graph is None:
            print("UpdateSource: extracellular_graph not found on MainWindow")
            return

        # 0 -> Spikeling hardware, 1 -> Emulator
        mode = "emulator" if self.ui.ExtraCellular_Source_comboBox.currentIndex() == 1 else "spikeling"
        extracellular_graph.set_source_mode(mode)

    def ToggleConnection(self, checked: bool | None = None) -> None:
        """
        Start or stop the extracellular pipeline from the connect button.

        The current source selection is applied first, so a session always
        begins in the mode shown by the combobox.

        Parameters
        ----------
        checked : bool, optional
            State supplied by ``QAbstractButton.toggled``. When omitted the
            button is queried directly, which allows programmatic calls.
        """
        extracellular_graph = getattr(self.parent, "extracellular_graph", None)
        if extracellular_graph is None:
            print("ToggleConnection: extracellular_graph not found on MainWindow")
            return

        if checked is None:
            checked = self.ui.ExtraCellular_ConnectButton.isChecked()

        self.UpdateSource()

        if checked:
            extracellular_graph.connect()
        else:
            extracellular_graph.disconnect()

    def apply_tetrode_geometry(self, payload: dict) -> None:
        eg = getattr(self.parent, "extracellular_graph", None) or getattr(self.parent, "ExtracellularGraph", None)
        if eg is None:
            print("apply_tetrode_geometry: extracellular_graph not found on MainWindow")
            return

        if eg.apply_tetrode_geometry(payload):
            self.tetrode_geometry = payload

    # ------------------------------------------------------------------
    # Data Recording Functions
    # ------------------------------------------------------------------            self.RecordFolderText()
    def RecordButton(self):
        graph = self.parent.extracellular_graph
        self.refresh_recording()
        if graph.recording_state == "session_failed":
            self._acknowledge_session_failure()
            return
        if graph.recording_active:
            graph.stop_recording()
            return

        filename = self.ui.ExtraCellular_DataRecording_RecordFolder_value.text()
        if graph.recording_state == "error":
            path = prepare_recording(self.parent, filename, ("_meta.json",))
            if path is not None and graph.recording_state == "error":
                self._recording_filename = filename
                graph.stop_recording(retry=True, path=path)
            return

        generation = graph.source_generation
        if not graph.source_ready():
            self._show_source_required()
            return
        use_session = self.ui.ExtraCellular_RecordingFormat_comboBox.currentIndex() != LEGACY_RECORDING_INDEX
        if use_session:
            try:
                name = filename.strip()
                if name.lower().endswith(SUFFIX):
                    name = name[:-len(SUFFIX)]
                path = recording_path(name).with_suffix(SUFFIX)
                if path.exists() or path.is_symlink():
                    raise FileExistsError(tr("Session already exists. Choose a new filename."))
            except (OSError, ValueError) as error:
                show_popup(self.parent, Title=tr("Cannot start recording"), Text=str(error))
                return
        else:
            path = prepare_recording(self.parent, filename, ("_meta.json",))
        if path is None:
            return
        if graph.source_generation != generation or not graph.source_ready():
            self._show_source_required()
            return
        try:
            start = graph.start_session_recording if use_session else graph.start_recording
            if start(path):
                self._recording_filename = filename
        except OSError as error:
            show_popup(self.parent, Title=tr("Cannot start recording"), Text=str(error))

    def _acknowledge_session_failure(self):
        session = self.parent.extracellular_graph.session_recording
        if not session.can_acknowledge_failure:
            return
        failure = session.failure
        box = themed_message_box(
            self.parent, tr("Acknowledge failed session"),
            tr("The session did not finish successfully. Some samples may be lost. "
               "Acknowledging this failure does not repair or delete the session. "
               "Keep any partial session for recovery or offline inspection. Continue?")
            + "\n\n" + failure.detail(), QMessageBox.Icon.Warning,
        )
        box.setStandardButtons(QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        box.setDefaultButton(QMessageBox.StandardButton.No)
        if box.exec() == QMessageBox.StandardButton.Yes:
            session.acknowledge_failure(failure)

    def _show_source_required(self):
        show_popup(
            self.parent, Title=tr("Extracellular source unavailable"),
            Text=tr("Connect the Scope and start the selected hardware or emulator source."),
        )

    def refresh_acquisition_status(self):
        graph = self.parent.extracellular_graph
        button = self.ui.ExtraCellular_ConnectButton
        if graph.acquisition is None:
            message = summary = tr("Acquisition stopped")
        else:
            if graph.acquisition.source == "spikeling":
                summary = tr("Nominal model time")
                message = tr("Nominal model time. Board packet continuity is unknown.")
                if graph._input_adapter.local_losses:
                    message += " " + tr("Local rows lost: %1").replace("%1", str(graph._input_adapter.local_losses))
            else:
                summary = tr("Emulator model time")
                message = tr("Emulator model time, independent of playback speed.")
            if graph.input_stalled:
                status = tr("Stalled")
            elif graph.latest_block is None:
                status = tr("Waiting")
            else:
                status = tr("Receiving")
            summary += " · " + status
            message += " " + status
            if graph.last_discontinuity is not None:
                message += " " + tr(graph.last_discontinuity.reason)
        action = (tr("Start acquisition from the selected live source.") if graph.acquisition is None
                  else tr("Stop acquisition and finalise any active recording."))
        message = action + "\n" + message
        if button.toolTip() != message:
            self.ui.ExtraCellular_AcquisitionStatus_label.setText(summary)
            button.setToolTip(message)
            button.setAccessibleDescription(message)

    def refresh_recording(self):
        graph = self.parent.extracellular_graph
        state = graph.recording_state
        locked = graph.recording_active or state == "saving"
        scientific_locked = locked and graph.session_recording.writer is None
        self.ui.ExtraCellular_RecordingFormat_comboBox.setEnabled(not locked and state not in ("error", "session_failed"))
        button = self.ui.ExtraCellular_DataRecording_Record_pushButton
        button.setChecked(graph.recording_active)
        button.setEnabled(state != "saving" and (state != "session_failed"
                          or graph.session_recording.can_acknowledge_failure))
        label = {"armed": tr("Stop recording"), "recording": tr("Stop recording"),
                 "saving": tr("Saving…"), "error": tr("Retry save"),
                 "session_failed": tr("Acknowledge failed session")}.get(state, tr("Save recording"))
        button.setText(label)
        style_recording_button(button, graph.recording_active)

        filename = self.ui.ExtraCellular_DataRecording_Record_label_2
        path = graph.recording_path
        show_filename = path is not None and state not in ("idle", "empty")
        filename.setText(path.name if show_filename else "")
        filename.setToolTip(str(path) if show_filename else "")

        status = self.ui.ExtraCellular_SelectedFolderLabel
        status.setText({
            "armed": tr("Armed · waiting for samples"),
            "recording": tr("Recording"),
            "saving": tr("Finalising session…") if graph.session_recording.writer else tr("Saving recording…"),
            "saved": tr("Saved") + " · " + graph.recording_detail,
            "empty": tr("Stopped · no samples recorded"),
            "error": tr("Save failed · samples retained"),
            "session_failed": tr("Session failed · see details"),
            "session_acknowledged": tr("Session failure acknowledged · see details"),
        }.get(state, tr("Ready to record")))
        reason = graph.recording_stop_reason
        if reason in ("Hardware disconnected", "Emulator stopped"):
            interruption = {
                "Hardware disconnected": tr("Hardware disconnected"),
                "Emulator stopped": tr("Emulator stopped"),
            }[reason]
            status.setText(interruption + " · " + status.text())
        status.setToolTip(graph.recording_detail)
        button.setToolTip(
            tr("Correct the destination or enter another filename, then retry saving.")
            + "\n" + graph.recording_detail if state == "error" else
            tr("Review and acknowledge the failed session before recording or updating.")
            + "\n" + graph.recording_detail if state == "session_failed" else
            tr("Stop collecting samples and finalise the recording.") if graph.recording_active else
            tr("Wait for the recording to finish saving.") if state == "saving" else
            tr("Start a recording in the selected format. Connect the Scope and start its source first.")
        )

        self.ui.ExtraCellular_DataRecording_RecordFolder_value.setEnabled(
            not locked and state != "session_failed")
        # Keep the existing folder-opening action available for inspection.
        self.ui.ExtraCellular_DataRecording_RecordFolderDir_pushButton.setEnabled(not locked)
        for widget in (
            self.ui.ExtraCellular_SignalMode_toggleButton,
            self.ui.ExtraCellular_CAR_toggleButton,
            self.ui.ExtraCellular_HumPickup_comboBox,
            self.ui.ExtraCellular_Bandpass_comboBox,
            self.ui.ExtraCellular_Cutoffs_frame,
            self.ui.ExtraCellular_Threshold_edit,
            self.ui.ExtraCellular_Tetrode_pushButton,
            self.parent.tetrode_window,
        ):
            widget.setEnabled(not scientific_locked)
        for control in EXTRACELLULAR_CONTROLS.values():
            toggle = getattr(self.ui, control.toggle)
            toggle.setEnabled(not scientific_locked)
            editable = not scientific_locked and toggle.isChecked()
            getattr(self.ui, control.slider).setEnabled(editable)
            editor = getattr(self.ui, control.readout)
            with QSignalBlocker(editor):
                editor.setEnabled(editable)

    def _apply_signal_mode(self, mode: str) -> None:
        """
        mode:
          - "template"
          - "dvdt"
        """
        eg = getattr(self.parent, "extracellular_graph", None) or getattr(self.parent, "ExtracellularGraph", None)
        if eg is None:
            return

        # Prefer explicit API if present
        if hasattr(eg, "set_signal_mode"):
            eg.set_signal_mode(mode)
        else:
            # Fallback attribute
            eg.signal_mode = mode

            # Redraw if possible
            if hasattr(eg, "_update_plots"):
                eg._update_plots()
            elif hasattr(eg, "update"):
                eg.update()

        # Optional: update the toggle label so user knows what "ON" means
        # (keep if you like; otherwise remove)
        try:
            if mode == "dvdt":
                self.ui.ExtraCellular_Mode_Template_label.setStyleSheet("color: rgb(190, 205, 205); font-weight: normal;")
                self.ui.ExtraCellular_Mode_dVdT_label.setStyleSheet("color: rgb(42, 161, 152); font-weight: bold;")
            else:
                self.ui.ExtraCellular_Mode_Template_label.setStyleSheet("color: rgb(38, 139, 210); font-weight: bold;")
                self.ui.ExtraCellular_Mode_dVdT_label.setStyleSheet("color: rgb(190, 205, 205); font-weight: normal;")
        except Exception:
            pass

    def SignalMode_toggleButton(self, checked: bool):
        """
        Single toggle mapping:
          checked   -> dV/dT
          unchecked -> Template
        """

        mode = "dvdt" if checked else "template"
        self._apply_signal_mode(mode)


    # ------------------------------------------------------------------
    # Electrode Parameters
    # ------------------------------------------------------------------
    def _retranslate_help(self):
        for toggle, name, tip in (
            (self.ui.ExtraCellular_SignalMode_toggleButton, tr("Waveform mode"),
             tr("Choose a standard waveform or a gated dV/dt proxy to generate the four-contact signal.")),
            (self.ui.ExtraCellular_CAR_toggleButton, tr("Common-average referencing"),
             tr("Subtract the four-contact mean from each trace. This can remove shared noise and shared neural signal.")),
        ):
            toggle.setAccessibleName(name)
            toggle.setToolTip(tip)
        for combo, tips in (
            (self.ui.ExtraCellular_Source_comboBox, (
                tr("Use live samples from a board connected through the Neuron Interface."),
                tr("Use live samples from the running Neuron Emulator."),
            )),
            (self.ui.ExtraCellular_TraceStage_comboBox, (
                tr("Show the voltages after the current Scope reference and filter settings."),
                tr("Show contact voltages before referencing and filtering."),
                tr("Overlay processed traces with dashed broadband traces."),
            )),
            (self.ui.ExtraCellular_RecordingFormat_comboBox, (
                tr("Save processed contact traces as CSV with accompanying metadata."),
                tr("Save a versioned session with broadband, live processed traces and acquisition metadata for offline analysis."),
            )),
            (self.ui.ExtraCellular_Bandpass_comboBox, (
                tr("Keep frequencies from 300 to 3,000 Hz for detecting spikes."),
                tr("Keep a wider band from 100 to 4,750 Hz."),
                tr("Keep slower variations from 1 to 300 Hz."),
                tr("Turn off bandpass filtering. Referencing still applies when enabled."),
                tr("Set your own lower and upper cutoff frequencies."),
            )),
            (self.ui.ExtraCellular_HumPickup_comboBox, (
                tr("Apply the same 50 Hz pickup amplitude to all four contacts."),
                tr("Apply 100%, 75%, 50% and 25% of the chosen 50 Hz amplitude to E1–E4."),
            )),
        ):
            for index, tip in enumerate(tips):
                combo.setItemData(index, tip, Qt.ItemDataRole.ToolTipRole)

        override_names = {
            "spread": tr("Spatial fall-off"),
            "baseline_noise": tr("Independent contact noise"),
            "shared_noise": tr("Shared noise"),
            "hum_noise": tr("50 Hz pickup"),
        }
        for key, control in EXTRACELLULAR_CONTROLS.items():
            toggle = getattr(self.ui, control.toggle)
            default = f"{control.reset_value * control.display_scale:g}"
            toggle.setAccessibleName(tr("{parameter} override", parameter=override_names[key]))
            toggle.setToolTip(tr("Enable manual adjustment. Switch off to restore the default value of {value}.",
                                 value=default))

    def retranslate(self):
        self._retranslate_help()
        self.ui.ExtraCellular_DataRecording_RecordFolder_value.setPlaceholderText(tr("Enter a file name"))
        self.ui.ExtraCellular_DataRecording_RecordFolderDir_pushButton.setText(tr("Open folder"))
        for binding in self.slider_bindings.values():
            binding.retranslate_disabled_text()
        self.parent.extracellular_graph.retranslate()
        self.refresh_acquisition_status()
        self.refresh_recording()

    def bind_sliders(self):
        self.slider_bindings = {}
        for key, control in EXTRACELLULAR_CONTROLS.items():
            toggle = getattr(self.ui, control.toggle)
            editor = getattr(self.ui, control.readout)
            scale = control.display_scale
            default = f"{control.reset_value * scale:g}"
            binding = SliderBinding(
                slider=getattr(self.ui, control.slider),
                editor=editor,
                active=toggle.isChecked(),
                default_position=control.reset_value,
                disabled_text=lambda default=default: tr("Default %1").replace("%1", default),
                disabled_editor_style=editor.styleSheet(),
                to_display=lambda value, scale=scale: value * scale,
                to_slider=lambda value, scale=scale: value / scale,
                interval_ms=0,
            )
            toggle.toggled.connect(binding.set_active)
            self.slider_bindings[key] = binding
