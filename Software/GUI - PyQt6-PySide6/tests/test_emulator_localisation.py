"""The Emulator may change captions while its model and recording continue."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from PySide6.QtCore import QCoreApplication, QSettings
from PySide6.QtWidgets import QApplication

from spikeling_gui.recording_publication import RecordingDestination


class EmulatorLocalisationTest(TestCase):
    def test_switch_running_emulator_and_retry_in_another_language(self):
        from spikeling_gui.appearance.theme_manager import theme_manager
        from spikeling_gui.features.emulator import controls as controls_module, page, scope
        from spikeling_gui.features.settings import page as settings_page
        from spikeling_gui.main_window import MainWindow
        from spikeling_gui.preferences import initialise_language

        app = QApplication.instance() or QApplication([])
        with TemporaryDirectory() as folder:
            root = Path(folder)
            settings = QSettings(str(root / "language.ini"), QSettings.Format.IniFormat)
            record = root / "emulator.csv"
            with (patch.object(settings_page, "preference_store", return_value=settings),
                  patch.object(theme_manager, "apply_and_save"),
                  patch.object(page, "prepare_recording",
                               side_effect=lambda *args: RecordingDestination.capture(
                                   record, (".metadata.json",)))):
                initialise_language(app, settings)
                window = MainWindow()
                try:
                    ui = window.ui
                    controls = window.emulator_controls
                    combo = ui.Emulator_NeuronModeComboBox
                    revision = controls.neuron_revision
                    combo.setCurrentIndex(1)
                    combo.activated.emit(1)
                    self.assertEqual(controls.neuron_revision, revision + 1)
                    preset = controls_module.IzhikevichNeurons[1]
                    self.assertEqual((ui.Emulator_a, ui.Emulator_b, ui.Emulator_c, ui.Emulator_d), tuple(preset[:4]))
                    custom = (0.05, 0.25, -60.0, 4.0, -2.0, 0.7, 0.8, -4.0, 0.5, 5.0, 0.25)
                    custom_path = root / "Custom neuron.csv"
                    with (patch.object(controls_module.QFileDialog, "getOpenFileName", return_value=(str(custom_path), "")),
                          patch.object(controls_module, "read_neuron_csv", return_value=custom)):
                        ui.Emulator_NeuronBrowsePushButton.click()
                    self.assertEqual(combo.currentText(), "Custom neuron")
                    self.assertEqual(controls.neuron_revision, revision + 2)
                    self.assertEqual((ui.Emulator_a, ui.Emulator_b, ui.Emulator_c, ui.Emulator_d), custom[:4])
                    neuron_revision = controls.neuron_revision
                    ui.Emulator_PatchClampMode_toggleButton.setChecked(True)
                    membrane = ui.Emulator_PatchClamp_MembraneModel_comboBox
                    membrane.setCurrentIndex(1)
                    self.assertFalse(controls.active_membrane)
                    membrane.setCurrentIndex(0)
                    self.assertTrue(controls.active_membrane)
                    ui.Emulator_Connect_pushButton.click()
                    self.assertTrue(ui.EmulatorConnectedFlag)
                    original_timer = window.Emulator_timer
                    original_timer.stop()
                    self.assertTrue(controls.active_membrane)
                    ui.Emulator_DataRecording_Record_pushButton.click()
                    self.assertTrue(window.recordflag)
                    window._emulator_last_update -= 0.025
                    scope.UpdatePlot(window)
                    self.assertGreater(len(window.EmulatorData[1]), 0)
                    original_data = window.EmulatorData
                    original_buffers = window.Emulator_buffers
                    count = len(original_data[1])
                    revision = controls.membrane_revision
                    aux = controls.neuron_selector(1)
                    aux.addItem("nom-importé.csv", (0.02,) * 11)
                    aux.setCurrentIndex(aux.count() - 1)

                    captions = {
                        "fr": ("Arrêter l’émulateur", "Décharge tonique", "Courant", "Démarrer le modèle"),
                        "el": ("Διακοπή εξομοιωτή", "Τονική εκφόρτιση", "Ρεύμα", "Έναρξη του μοντέλου"),
                        "it": ("Ferma emulatore", "Scarica tonica", "Corrente", "Avviare il modello"),
                        "es": ("Detener emulador", "Disparo tónico", "Corriente", "Iniciar el modelo"),
                    }
                    for code, (stop, preset, axis, lesson) in captions.items():
                        with self.subTest(language=code):
                            languages = ui.Settings_Language_comboBox
                            languages.setCurrentIndex(languages.findData(code))
                            ui.Settings_Apply_pushButton.click()
                            app.processEvents()
                            self.assertEqual(ui.Emulator_Connect_pushButton.text(), stop)
                            self.assertEqual(combo.itemText(0), preset)
                            self.assertEqual(combo.currentText(), "Custom neuron")
                            self.assertEqual(controls.neuron_revision, neuron_revision)
                            self.assertEqual(aux.itemText(1), preset)
                            self.assertEqual(aux.currentText(), "nom-importé.csv")
                            self.assertEqual(ui.Emulator_Oscilloscope_widget.getAxis("right").labelText, axis)
                            self.assertEqual(QCoreApplication.translate("NeuronLesson", "Start the live model"), lesson)
                            self.assertTrue(controls.active_membrane)
                            self.assertTrue(window.recordflag)
                            self.assertIs(window.Emulator_timer, original_timer)
                            self.assertIs(window.Emulator_buffers, original_buffers)
                            self.assertIs(window.EmulatorData, original_data)
                            self.assertEqual(len(original_data[1]), count)
                            self.assertEqual(controls.membrane_revision, revision)

                    with (patch.object(scope, "write_recording", side_effect=OSError("test failure")),
                          patch.object(scope, "show_popup")):
                        self.assertFalse(scope.FinishRecording(window))
                    self.assertTrue(window._emulator_save_pending)
                    self.assertEqual(ui.Emulator_DataRecording_Record_pushButton.text(), "Reintentar guardado")
                    languages.setCurrentIndex(languages.findData("it"))
                    ui.Settings_Apply_pushButton.click()
                    app.processEvents()
                    self.assertEqual(ui.Emulator_DataRecording_Record_pushButton.text(), "Riprova a salvare")
                    self.assertEqual(len(original_data[1]), count)
                    ui.Emulator_DataRecording_Record_pushButton.click()
                    self.assertFalse(window._emulator_save_pending)
                    self.assertTrue(record.is_file())
                    self.assertIn("Time (ms)", record.read_text(encoding="utf-8-sig").splitlines()[0])
                finally:
                    window.close()
                    settings.clear()
                    initialise_language(app, settings)
