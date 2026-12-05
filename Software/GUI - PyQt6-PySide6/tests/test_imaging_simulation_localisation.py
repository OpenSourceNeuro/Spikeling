"""Check live imaging localisation without a physical acquisition source."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from PySide6.QtCore import QPoint, QSettings, Qt
from PySide6.QtWidgets import QApplication

from spikeling_gui.appearance.theme_manager import theme_manager
from spikeling_gui.features.imaging import scope
from spikeling_gui.features.settings import page as settings_page
from spikeling_gui.main_window import MainWindow
from spikeling_gui.preferences import LANGUAGE_KEY, initialise_language
from spikeling_gui.recording_publication import RecordingDestination


class ImagingSimulationLocalisationTest(TestCase):
    def test_switching_language_preserves_the_live_session(self):
        app = QApplication.instance() or QApplication([])
        with TemporaryDirectory() as folder:
            settings = QSettings(str(Path(folder) / "prefs.ini"), QSettings.Format.IniFormat)
            settings.setValue(LANGUAGE_KEY, "el")
            with (patch.object(settings_page, "preference_store", return_value=settings),
                  patch.object(theme_manager, "apply_and_save")):
                initialise_language(app, settings)
                window = MainWindow()
                graph = window.imaging_graph
                try:
                    ui = window.ui
                    ui.ImagingStimulation_pushButton.click()
                    self.assertIs(ui.mainbody_stackedWidget.currentWidget(), ui.page_Imaging_ImagingSimulation)
                    self.assertEqual(ui.Imaging_Laser_Label.text(), "Ισχύς λέιζερ (%)")
                    self.assertEqual(ui.Imaging_Vm2_Checkbox.text(), "Vm σύναψης 1")
                    self.assertEqual(ui.Imaging_Vm3_Checkbox.text(), "Vm σύναψης 2")
                    source = ui.Imaging_Source_comboBox
                    source.setCurrentIndex(source.findData("emulator"))
                    ui.Imaging_ConnectButton.click()
                    self.assertTrue(window.ImagingConnectionFlag)
                    self.assertEqual(ui.Imaging_ConnectButton.text(), "Αναμονή δειγμάτων")

                    ui.Imaging_GECI_comboBox.setCurrentText("GCaMP6f")
                    graph.apply_indicator_preset("GCaMP6f")
                    graph._ready = True
                    graph._update_record_button()
                    graph._set_source_status("Receiving · timing interrupted", "Missing samples")
                    ui.Imaging_DataRecording_File_lineEdit.setText("session-01")
                    with patch.object(scope, "prepare_recording",
                                      side_effect=lambda *args: RecordingDestination.capture(
                                          Path(folder) / "session-01.csv", scope.SIDECAR_SUFFIXES)):
                        ui.Imaging_DataRecording_Record_pushButton.click()
                    self.assertTrue(graph.record_flag)
                    curve = graph.Fluocurve1
                    params = dict(graph._imaging_params)
                    records = graph._samples
                    preview = window.geci_hover.preview
                    with patch.object(preview._cache, "frames", return_value=[]):
                        preview.show_indicator("GCaMP6f", QPoint(200, 200))

                    cases = {
                        "fr": ("Émulateur logiciel", "Réception", "Échantillons manquants", "Temps simulé",
                               "Arrêter l’enregistrement", "Ouvrir le dossier", "Structure", "Émulateur"),
                        "es": ("Emulador de la aplicación", "Recepción", "Faltan muestras", "Tiempo de simulación",
                               "Detener la grabación", "Abrir carpeta", "Estructura", "Emulador"),
                        "it": ("Emulatore software", "Ricezione", "Campioni mancanti", "Tempo di simulazione",
                               "Ferma registrazione", "Apri cartella", "Struttura", "Emulatore"),
                        "el": ("Εξομοιωτής εφαρμογής", "Λήψη", "Λείπουν δείγματα", "Χρόνος προσομοίωσης",
                               "Διακοπή καταγραφής", "Άνοιγμα φακέλου", "δομή", "Εξομοιωτής"),
                        "en": ("from GUI emulator", "Receiving", "Missing samples", "Simulation time",
                               "Stop recording", "Open folder", "structure", "Emulator"),
                    }
                    languages = ui.Settings_Language_comboBox
                    tip_english = "Receive live samples from the running Neuron Emulator."
                    for lang, (item, status, detail, clock, stop, folder_label, structure, origin) in cases.items():
                        with self.subTest(lang=lang):
                            languages.setCurrentIndex(languages.findData(lang))
                            ui.Settings_Apply_pushButton.click()
                            app.processEvents()
                            self.assertEqual(source.currentText().strip(), item)
                            self.assertEqual(source.currentData(), "emulator")
                            tip = source.itemData(source.currentIndex(), Qt.ItemDataRole.ToolTipRole)
                            self.assertEqual(tip == tip_english, lang == "en")
                            self.assertIn(status, ui.Imaging_ConnectButton.text())
                            self.assertIn(detail, ui.Imaging_ConnectButton.toolTip())
                            axis = ui.Imaging_Oscilloscope_widget.getPlotItem().getAxis("bottom")
                            self.assertEqual(axis.labelText, clock)
                            self.assertEqual(ui.Imaging_DataRecording_Record_pushButton.text(), stop)
                            self.assertEqual(ui.Imaging_DataRecording_Folder_pushButton.text(), folder_label)
                            self.assertIn(origin, ui.Imaging_DataRecording_Record_label_2.text())
                            self.assertIn("session-01.csv", ui.Imaging_DataRecording_Record_label_2.text())
                            self.assertIn(structure, preview.image_label.text())
                            self.assertIn("GCaMP6f", preview.image_label.toolTip())
                            self.assertIs(graph.Fluocurve1, curve)
                            self.assertIs(graph._samples, records)
                            self.assertEqual(graph._imaging_params, params)
                            self.assertEqual(ui.Imaging_GECI_comboBox.currentText(), "GCaMP6f")
                            self.assertTrue(graph.record_flag)
                    graph.stop_recording("Stopped")
                    self.assertEqual(graph._rec_meta["stop_reason"], "Stopped")
                    self.assertIn("no samples received", ui.Imaging_DataRecording_Record_label.text())
                finally:
                    window.geci_hover.preview.hide_preview()
                    window.close()
                    settings.setValue(LANGUAGE_KEY, "en")
                    initialise_language(app, settings)
