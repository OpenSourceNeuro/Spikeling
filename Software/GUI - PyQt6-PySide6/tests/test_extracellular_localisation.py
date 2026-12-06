"""Check language switching while the Scope is acquiring and recording."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from PySide6.QtCore import QSettings, Qt
from PySide6.QtWidgets import QApplication

from spikeling_gui.appearance.theme_manager import theme_manager
from spikeling_gui.features.settings import page as settings_page
from spikeling_gui.main_window import MainWindow
from spikeling_gui.preferences import LANGUAGE_KEY, initialise_language


class ExtracellularLocalisationTest(TestCase):
    def test_language_switch_preserves_acquisition_filter_and_geometry(self):
        app = QApplication.instance() or QApplication([])
        with TemporaryDirectory() as folder:
            settings = QSettings(str(Path(folder) / "prefs.ini"), QSettings.Format.IniFormat)
            settings.setValue(LANGUAGE_KEY, "el")
            with (patch.object(settings_page, "preference_store", return_value=settings),
                  patch.object(theme_manager, "apply_and_save")):
                initialise_language(app, settings)
                window = MainWindow()
                graph, tetrode, ui = window.extracellular_graph, window.tetrode_window, window.ui
                try:
                    ui.ExtraCellularScope_pushButton.click()
                    self.assertIs(ui.mainbody_stackedWidget.currentWidget(), ui.page_ExtraCellular_Scope)
                    self.assertEqual(ui.ExtraCellular_ConnectButton.text(), "Έναρξη λήψης")
                    tetrode.ui.Tetrode_Parameters_View_GridSize_doubleSpinBox.setValue(4)
                    tetrode._update_selected_readout("Aux Neuron 1")
                    geometry = tetrode.get_geometry_payload()
                    changes = []
                    tetrode.geometryChanged.connect(changes.append)

                    selector = ui.ExtraCellular_Source_comboBox
                    selector.setCurrentIndex(1)
                    ui.Emulator_Connect_pushButton.setChecked(True)
                    ui.ExtraCellular_Bandpass_comboBox.setCurrentIndex(4)
                    ui.ExtraCellular_LowCut_edit.setText("300,5")
                    ui.ExtraCellular_HighCut_edit.setText("3000")
                    ui.ExtraCellular_HighCut_edit.editingFinished.emit()
                    self.assertEqual(graph.bandpass_low_hz, 300.5)
                    ui.ExtraCellular_ConnectButton.click()
                    graph._rx_timer.stop()
                    board_fields = [-65, 0, 0, -70, 0, -75, 0, 0]
                    graph.on_emulator_data([[.1, *board_fields]], ticks=[1])
                    path = Path(folder) / "capture.csv"
                    self.assertTrue(graph.start_recording(path))
                    graph.on_emulator_data([[.2, *board_fields]], ticks=[2])
                    acquisition, capture, block = graph.acquisition, graph.capture, graph.latest_block
                    source_plot = graph.source_plots[0][0]

                    cases = {
                        "fr": ("Émulateur logiciel", "Arrêter l’acquisition", "Temps du modèle", "Neurone auxiliaire", "échantillons"),
                        "es": ("Emulador de la aplicación", "Detener adquisición", "Tiempo del modelo", "Neurona auxiliar", "muestras"),
                        "it": ("Emulatore software", "Ferma acquisizione", "Tempo del modello", "Neurone ausiliario", "campioni"),
                        "el": ("Εξομοιωτής εφαρμογής", "Διακοπή λήψης", "Χρόνος μοντέλου", "Βοηθητικός νευρώνας", "δείγματα"),
                        "en": ("from GUI emulator", "Stop acquisition", "Model time", "Auxiliary Neuron", "samples"),
                    }
                    languages = ui.Settings_Language_comboBox
                    english_tip = "Use live samples from the running Neuron Emulator."
                    for lang, (source, stopped, clock, auxiliary, _) in cases.items():
                        with self.subTest(lang=lang):
                            languages.setCurrentIndex(languages.findData(lang))
                            ui.Settings_Apply_pushButton.click()
                            app.processEvents()
                            self.assertEqual(selector.currentText().strip(), source)
                            self.assertEqual(selector.currentIndex(), 1)
                            tip = selector.itemData(1, Qt.ItemDataRole.ToolTipRole)
                            self.assertEqual(tip == english_tip, lang == "en")
                            self.assertEqual(ui.ExtraCellular_ConnectButton.text(), stopped)
                            self.assertEqual(graph.time_axis_widget.getAxis("bottom").labelText, clock)
                            self.assertIn(auxiliary, tetrode.readout_selected.text())
                            self.assertEqual(tetrode.get_geometry_payload(), geometry)
                            self.assertFalse(changes)
                            self.assertIs(graph.acquisition, acquisition)
                            self.assertIs(graph.capture, capture)
                            self.assertIs(graph.latest_block, block)
                            self.assertIs(graph.source_plots[0][0], source_plot)
                            self.assertEqual(graph.bandpass_low_hz, 300.5)
                            self.assertTrue(graph.recording_active)
                    self.assertTrue(graph.stop_recording())
                    self.assertTrue(path.exists())
                    for lang, (_, _, _, _, samples) in cases.items():
                        languages.setCurrentIndex(languages.findData(lang))
                        ui.Settings_Apply_pushButton.click()
                        app.processEvents()
                        self.assertIn(samples, graph.recording_detail)
                        self.assertEqual(ui.ExtraCellular_DataRecording_Record_label_2.text(), path.name)
                finally:
                    graph.disconnect()
                    ui.Emulator_Connect_pushButton.setChecked(False)
                    tetrode.close()
                    window.close()
                    settings.setValue(LANGUAGE_KEY, "en")
                    initialise_language(app, settings)
