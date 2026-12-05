"""Exercise live Stimulus Generator localisation and playback CSV compatibility."""
from csv import reader
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

import numpy as np
from PySide6.QtCore import QSettings, Qt
from PySide6.QtWidgets import QApplication

from spikeling_gui.appearance.theme_manager import theme_manager
from spikeling_gui.features.settings import page as settings_page
from spikeling_gui.features.stimulus_generator import cycle, page
from spikeling_gui.main_window import MainWindow
from spikeling_gui.preferences import initialise_language
from spikeling_gui.stimulus_schedule import VOLTAGE_COLUMN


class StimulusGeneratorLocalisationTest(TestCase):
    def test_language_switch_preserves_preview_and_csv(self):
        app = QApplication.instance() or QApplication([])
        with TemporaryDirectory() as folder:
            settings = QSettings(str(Path(folder) / "prefs.ini"), QSettings.Format.IniFormat)
            with (patch.object(settings_page, "preference_store", return_value=settings),
                  patch.object(theme_manager, "apply_and_save")):
                initialise_language(app, settings)
                window = MainWindow()
                try:
                    ui = window.ui
                    ui.StimuluGeneratorMenu_pushButton.click()
                    mode = ui.StimulusGenerator_Selection_comboBox
                    ui.StimulusGenerator_PreDuration_edit.setText("20,1")
                    for index in range(mode.count()):
                        with self.subTest(mode=index):
                            mode.setCurrentIndex(index)
                            samples, steps = page.build_cycle(window)
                            self.assertGreater(samples.size, 201)
                            if steps is not None:
                                self.assertEqual(steps.onsets[0], 201)
                    mode.setCurrentIndex(1)
                    ui.SineWave_Frequency_Value.setText("12.5")
                    samples, _ = page.build_cycle(window)
                    ui.SineWave_Frequency_Value.setText("12,5")
                    np.testing.assert_array_equal(samples, page.build_cycle(window)[0])

                    mode.setCurrentIndex(page.VOLTAGE_MODE_INDEX)
                    ui.StimulusGenerator_Display_pushButton.click()
                    plot = ui.StimulusGenerator_Oscilloscope_widget.getPlotItem()
                    curves = plot.listDataItems()
                    self.assertEqual(len(curves), 2)
                    preview = window._stimulus_preview
                    self.assertIsNotNone(preview)
                    english_tip = mode.itemData(mode.currentIndex(), Qt.ItemDataRole.ToolTipRole)
                    ui.StimulusGenerator_VoltageCount_edit.setText("0")

                    cases = {
                        "fr": ("Afficher le stimulus", "Commande de tension (mV)", "Tension de commande",
                               "Les points marquent", "Réglages du stimulus invalides", "nombre de paliers"),
                        "es": ("Mostrar estímulo", "Comando de voltaje (mV)", "Voltaje de comando",
                               "Los puntos marcan", "Ajustes del estímulo no válidos", "número de escalones"),
                        "it": ("Mostra stimolo", "Comando di tensione (mV)", "Tensione di comando",
                               "I punti indicano", "Impostazioni dello stimolo non valide", "numero di gradini"),
                        "el": ("Εμφάνιση ερεθίσματος", "Εντολή τάσης (mV)", "Τάση εντολής",
                               "Οι τελείες δείχνουν", "Μη έγκυρες ρυθμίσεις ερεθίσματος", "πλήθος βαθμίδων"),
                        "en": ("Display Stimulus", "Voltage command (mV)", "Command voltage",
                               "Dots mark", "Invalid stimulus settings", "step count"),
                    }
                    for lang, (button, mode_text, axis, title, error, detail) in cases.items():
                        with self.subTest(language=lang):
                            selector = ui.Settings_Language_comboBox
                            selector.setCurrentIndex(selector.findData(lang))
                            ui.Settings_Apply_pushButton.click()
                            app.processEvents()
                            self.assertEqual(ui.StimulusGenerator_Display_pushButton.text(), button)
                            self.assertEqual(mode.currentIndex(), page.VOLTAGE_MODE_INDEX)
                            self.assertEqual(mode.currentText(), mode_text)
                            tip = mode.itemData(mode.currentIndex(), Qt.ItemDataRole.ToolTipRole)
                            self.assertEqual(tip == english_tip, lang == "en")
                            self.assertEqual(plot.getAxis("left").labelText, axis)
                            self.assertEqual(plot.getAxis("left").labelUnits, "mV")
                            self.assertIn(title, plot.titleLabel.text)
                            self.assertEqual(ui.StimulusGenerator_PreDuration_edit.text(), "20,1")
                            self.assertEqual(ui.StimulusGenerator_VoltageCount_edit.text(), "0")
                            self.assertIs(window._stimulus_preview, preview)
                            self.assertEqual(plot.listDataItems(), curves)
                            with patch.object(page, "show_popup") as popup:
                                ui.StimulusGenerator_Display_pushButton.click()
                            self.assertEqual(popup.call_args.args[1], error)
                            self.assertIn(detail, popup.call_args.args[2])

                    selector.setCurrentIndex(selector.findData("fr"))
                    ui.Settings_Apply_pushButton.click()
                    app.processEvents()
                    ui.StimulusGenerator_VoltageCount_edit.setText("2")
                    output = Path(folder) / "stimulus"
                    with patch.object(cycle.QFileDialog, "getSaveFileName", return_value=(str(output), "")) as dialog:
                        ui.StimulusGenerator_Save_pushButton.click()
                    self.assertEqual(dialog.call_args.args[1], "Enregistrer le stimulus")
                    self.assertEqual(dialog.call_args.args[3], "Fichiers CSV (*.csv)")
                    with output.with_suffix(".csv").open(newline="") as saved:
                        self.assertEqual(next(reader(saved)), [VOLTAGE_COLUMN, "Trigger", "Step onset", "Step duration (samples)"])
                finally:
                    window.close()
                    settings.setValue("language", "en")
                    initialise_language(app, settings)
