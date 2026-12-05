"""Regression coverage for switching language during a Neuron Interface session."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import PropertyMock, patch

from PySide6.QtCore import QSettings, QSignalBlocker, QTimer
from PySide6.QtWidgets import QApplication, QDialog, QDialogButtonBox

from spikeling_gui.recording_publication import RecordingDestination


def check_language_switch(test, tmp_path):
    from spikeling_gui.appearance.theme_manager import theme_manager
    from spikeling_gui.features.settings import page as settings_page
    from spikeling_gui.hardware.connection_supervisor import ConnectionState
    from spikeling_gui.hardware.serial_manager import serial_manager
    from spikeling_gui.hardware.spikeling_discovery import SpikelingPort
    from spikeling_gui.main_window import MainWindow
    from spikeling_gui.preferences import LANGUAGE_KEY, initialise_language

    app = QApplication.instance() or QApplication([])
    preferences = QSettings(str(tmp_path / "preferences.ini"), QSettings.Format.IniFormat)
    test.enter_patch(patch.object(settings_page, "preference_store", return_value=preferences))
    test.enter_patch(patch.object(theme_manager, "apply_and_save"))
    assert initialise_language(app, preferences) == "en"
    window = MainWindow()
    ui = window.ui
    graph = window.spikeling_graph
    languages = ui.Settings_Language_comboBox
    model = ui.Spikeling_PatchClamp_MembraneModel_comboBox
    file_editor = ui.Spikeling_DataRecording_File_lineEdit
    output = tmp_path / "pilot.csv"
    test.enter_patch(patch.object(graph, "_recording_path",
        side_effect=lambda: RecordingDestination.capture(output, (".metadata.json",))))

    def apply_language(code):
        languages.setCurrentIndex(languages.findData(code))
        ui.Settings_Apply_pushButton.click()
        app.processEvents()
        assert preferences.value(LANGUAGE_KEY) == code

    try:
        assert languages.model().item(languages.findData("fr")).isEnabled()
        assert all(languages.model().item(languages.findData(code)).isEnabled() for code in ("el", "it", "es"))
        languages.setCurrentIndex(languages.findData("fr"))
        assert ui.Settings_Header_Title.text() == "Settings"
        ui.Settings_Revert_pushButton.click()
        assert languages.currentData() == "en"

        port = SpikelingPort("COM99", "COM99", "Spikeling", "", "PILOT", 0x303A, 0x1001, 2)
        ports = ui.Spikeling_SelectPortComboBox
        ports.addItem(port.label, port)
        ports.setCurrentIndex(ports.count() - 1)
        graph.supervisor._state = ConnectionState.CONNECTED
        graph.set_init_parameters()
        graph.set_plot()
        graph._refresh_connection_caption()
        graph.timer.start(60000)
        with QSignalBlocker(ui.Spikeling_ConnectButton):
            ui.Spikeling_ConnectButton.setChecked(True)

        with (
            patch.object(type(serial_manager), "is_open", new_callable=PropertyMock, return_value=True),
            patch.object(serial_manager, "write", return_value=True) as serial_write,
        ):
            ui.PatchClampMode_toggleButton.setChecked(True)
            model.setCurrentIndex(1)
            assert "VCA 0\n" in [call.args[0] for call in serial_write.call_args_list]
            file_editor.setText("pilot")
            graph.start_recording()
            with QSignalBlocker(ui.LED_pushButton):
                ui.LED_pushButton.setChecked(True)
            graph.refresh_indicator_captions()
            graph.on_data_received([-68.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0])
            samples = graph.spikeling_data
            plot = ui.Spikeling_Oscilloscope_widget
            plot.setXRange(-200, -50, padding=0)
            x_range = plot.getViewBox().viewRange()[0]
            plot_curves = tuple(plot.listDataItems())

            serial_write.reset_mock()
            apply_language("fr")
            assert ui.Settings_Header_Title.text() == "Paramètres"
            assert ui.Settings_Apply_pushButton.text() == "Appliquer"
            assert ui.Settings_Language_comboBox.toolTip().startswith("Choisissez")
            assert ui.Spikeling_DataRecording_box.title() == "Enregistrement des données"
            assert ui.Spikeling_ConnectButton.text() == "Connecté"
            assert ui.LED_pushButton.isChecked()
            assert ui.LED_pushButton.text().strip() == "LED éteinte"
            assert ui.Spikeling_NeuronModeComboBox.itemText(0) == "Décharge tonique"
            assert graph._recording_settings()["neuron_preset"] == "Tonic Spiking"
            assert ui.Spikeling_StimFre_readings.text() == "Potentiomètre"
            assert ui.Spikeling_DataRecording_Record_pushButton.text() == "Arrêter l’enregistrement"
            assert ui.Spikeling_DataRecording_Record_label.text().startswith("Enregistrement en cours")
            assert plot.getAxis("left").labelText == "Potentiel de membrane"
            assert plot.getAxis("right").labelText == "Courant"
            assert ui.Spikeling_InputCurrentCheckbox.text() == "Courant de clamp"
            assert plot.getViewBox().viewRange()[0] == x_range
            assert tuple(plot.listDataItems()) == plot_curves
            assert graph.timer.isActive()
            assert graph.record_flag and graph.spikeling_data is samples
            assert len(samples[1]) == 1
            assert ports.currentData() == port
            assert model.currentData() == "Passive"
            assert graph._recording_mode() == (True, "Passive")
            assert file_editor.text() == "pilot"
            serial_write.assert_not_called()

            # The modal release editor is created in the currently applied language.
            from spikeling_gui.features.neuron_interface.probabilistic_release import edit_release_settings
            displayed = []

            def inspect_dialog():
                dialog = app.activeModalWidget()
                if isinstance(dialog, QDialog):
                    buttons = dialog.findChild(QDialogButtonBox)
                    displayed.extend((dialog.windowTitle(), buttons.button(
                        QDialogButtonBox.StandardButton.Cancel).text()))
                    dialog.reject()

            QTimer.singleShot(0, inspect_dialog)
            assert edit_release_settings(window, 1, 4, 0) is None
            assert displayed == ["Synapse 1 · Paramètres avancés de libération", "Annuler"]

            apply_language("en")
            assert ui.Settings_Header_Title.text() == "Settings"
            assert ui.Spikeling_ConnectButton.text() == "Connected"
            assert ui.Spikeling_DataRecording_Record_pushButton.text() == "Stop recording"
            assert plot.getAxis("left").labelText == "Membrane potential"
            assert graph.record_flag and graph.spikeling_data is samples
            serial_write.assert_not_called()
            assert graph.stop_recording()

        assert output.is_file()
        apply_language("fr")
        assert initialise_language(app, preferences) == "fr"
        reopened = MainWindow()
        try:
            assert reopened.ui.Settings_Language_comboBox.currentData() == "fr"
            assert reopened.ui.Settings_Header_Title.text() == "Paramètres"
            assert reopened.ui.Spikeling_NeuronModeComboBox.itemText(0) == "Décharge tonique"
            assert reopened.ui.Emulator_NeuronModeComboBox.itemText(0) == "Décharge tonique"
            assert reopened.ui.Spikeling_ConnectButton.text() == "Connecter Spikeling"
        finally:
            reopened.close()
    finally:
        graph.record_flag = False
        graph.timer.stop()
        graph.supervisor._state = ConnectionState.IDLE
        window.close()
        preferences.setValue(LANGUAGE_KEY, "en")
        initialise_language(app, preferences)



class FrenchPilotTest(TestCase):
    def enter_patch(self, patcher):
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_language_apply_preserves_live_board_state(self):
        with TemporaryDirectory() as temp:
            check_language_switch(self, Path(temp))
