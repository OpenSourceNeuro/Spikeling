"""Exercise saved imaging analysis while switching languages."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from PySide6.QtCore import QSettings
from PySide6.QtWidgets import QApplication

from spikeling_gui.appearance.theme_manager import theme_manager
from spikeling_gui.features.imaging_data_analysis import page as analysis
from spikeling_gui.features.settings import page as settings_page
from spikeling_gui.main_window import MainWindow
from spikeling_gui.preferences import LANGUAGE_KEY, initialise_language
from test_imaging_data_analysis_compare import recording


class ImagingAnalysisLocalisationTest(TestCase):
    def test_loaded_recording_and_comparison_survive_language_switches(self):
        app = QApplication.instance() or QApplication([])
        with TemporaryDirectory() as folder:
            settings = QSettings(str(Path(folder) / "prefs.ini"), QSettings.Format.IniFormat)
            settings.setValue(LANGUAGE_KEY, "el")
            with (patch.object(settings_page, "preference_store", return_value=settings),
                  patch.object(theme_manager, "apply_and_save")):
                initialise_language(app, settings)
                window = MainWindow()
                try:
                    ui = window.ui
                    page = window.imaging_analysis_page
                    ui.ImagingDataAnalysis_pushButton.click()
                    self.assertEqual(ui.ImagingAnalysis_headerLabel.text(), "Ανάλυση δεδομένων απεικόνισης")
                    rec = recording()
                    with (patch.object(analysis.QFileDialog, "getOpenFileName", return_value=(str(rec.source), "")),
                          patch.object(analysis, "load_imaging_recording", return_value=rec)):
                        ui.ImagingAnalysis_recording_loadButton.click()
                    ui.ImagingAnalysis_compare_neuronCombo.setCurrentIndex(1)
                    page.compare_view.other = recording("comparison", increment=2.)
                    page.compare_view.calculate()
                    result = page.compare_view.result
                    self.assertIsNotNone(result)
                    page.open_tab(5)
                    tabs = ui.ImagingAnalysis_compare_resultsTabs
                    tabs.setCurrentIndex(1)
                    cases = {
                        "fr": ("Analyse des données d’imagerie", "Acquisitions indépendantes", "Référence"),
                        "es": ("Análisis de datos de imagen", "Adquisiciones independientes", "Línea basal"),
                        "it": ("Analisi dei dati di imaging", "Acquisizioni indipendenti", "Riferimento"),
                        "el": ("Ανάλυση δεδομένων απεικόνισης", "Ανεξάρτητες λήψεις", "Στάθμη αναφοράς"),
                        "en": ("Imaging Data Analysis", "Independent acquisitions", "Baseline"),
                    }
                    languages = ui.Settings_Language_comboBox
                    for lang, (title, summary, baseline) in cases.items():
                        with self.subTest(lang=lang):
                            languages.setCurrentIndex(languages.findData(lang))
                            ui.Settings_Apply_pushButton.click()
                            app.processEvents()
                            self.assertEqual(ui.ImagingAnalysis_headerLabel.text(), title)
                            self.assertEqual(ui.ImagingAnalysis_recording_fileLabel.text(), "reference.csv")
                            self.assertIn(summary, ui.ImagingAnalysis_compare_summaryLabel.text())
                            self.assertEqual(ui.ImagingAnalysis_compare_metricsTable.item(0, 0).text(), baseline)
                            self.assertEqual(ui.ImagingAnalysis_compare_neuronCombo.currentIndex(), 1)
                            self.assertEqual(ui.ImagingAnalysis_stack.currentIndex(), 5)
                            self.assertEqual(tabs.currentIndex(), 1)
                            self.assertIs(page.recording, rec)
                            self.assertIs(page.compare_view.result, result)
                finally:
                    window.close()
                    settings.setValue(LANGUAGE_KEY, "en")
                    initialise_language(app, settings)
