from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from PySide6.QtCore import QSettings
from PySide6.QtWidgets import QApplication

from spikeling_gui.appearance.theme_manager import theme_manager
from spikeling_gui.features.electrophysiology_data_analysis.page import Spikeling103
from spikeling_gui.features.extracellular.offline_processing import Processing, ProcessingError
from spikeling_gui.features.imaging_data_analysis.i18n import Message, display
from spikeling_gui.features.settings import page as settings_page
from spikeling_gui.main_window import MainWindow
from spikeling_gui.preferences import LANGUAGE_KEY, initialise_language


class LocalisationCompletionTest(TestCase):
    def test_language_switch_refreshes_runtime_text_and_accessibility(self):
        app = QApplication.instance() or QApplication([])
        with TemporaryDirectory() as directory:
            settings = QSettings(str(Path(directory) / "prefs.ini"), QSettings.Format.IniFormat)
            settings.setValue(LANGUAGE_KEY, "en")
            with (patch.object(settings_page, "preference_store", return_value=settings),
                  patch.object(theme_manager, "apply_and_save")):
                initialise_language(app, settings)
                window = MainWindow()
                try:
                    ui = window.ui
                    languages = ui.Settings_Language_comboBox
                    self.assertEqual(
                        {languages.itemData(i) for i in range(languages.count())},
                        {"en", "fr", "es", "it", "el", "de", "pt_PT", "tengwar"},
                    )
                    portuguese = languages.findData("pt_PT")
                    self.assertEqual(languages.itemText(portuguese), "Português (Portugal)")
                    self.assertFalse(languages.itemIcon(portuguese).isNull())
                    self.assertTrue(languages.model().item(portuguese).isEnabled())
                    stimulus = window.custom_stimulus_controller
                    stimulus.filename = "protocol"
                    stimulus.requested_loops = 4
                    stimulus.completed_loops = 1
                    stimulus._update_progress()
                    ui.NeuronDataAnalysis_pushButton.click()
                    Spikeling103.ShowCompare(window)
                    ui.DataAnalysis_Compare_cmpName.setText("Treatment")
                    window.imaging_analysis_page.show_page()
                    window.imaging_analysis_page.open_tab(5)
                    ui.ExtraCellularSpikes_pushButton.click()
                    recording = window.extracellular_recording_page
                    with self.assertRaisesRegex(ProcessingError, "5000 Hz") as failure:
                        Processing(bandpass=(300, 6000)).design(10000)
                    recording.analysis._set_notice(recording.ui.analysisStatus, "Analysis error", failure.exception)

                    cases = (
                        ("fr", "Appliquer le stimulus", "cycle 2/4", "Aucune référence", "fond de la fenêtre", "Référence", "passe-bande"),
                        ("es", "Aplicar estímulo", "ciclo 2/4", "Sin referencia", "fondo de la ventana", "Referencia", "pasabanda"),
                        ("it", "Applica stimolo", "ciclo 2/4", "Nessun riferimento", "sfondo della finestra", "Riferimento", "passa-banda"),
                        ("el", "Εφαρμογή ερεθίσματος", "κύκλος 2/4", "Χωρίς αναφορά", "φόντου κύριου παραθύρου", "Αναφορά", "ζωνοπερατού"),
                        ("pt_PT", "Aplicar estímulo", "ciclo 2/4", "Sem referência", "fundo da janela principal", "Referência", "passa-banda"),
                        ("en", "Apply stimulus", "loop 2/4", "No reference", "main window background", "Reference", "Bandpass"),
                    )
                    for code, caption, progress, empty, access, reference, band in cases:
                        with self.subTest(code=code):
                            languages.setCurrentIndex(languages.findData(code))
                            ui.Settings_Apply_pushButton.click()
                            app.processEvents()
                            self.assertEqual(ui.Spikeling_CustomStimulus_Label.text(), caption)
                            self.assertEqual(ui.Spikeling_CustomStimulus_StimLabel.text(), f"protocol — {progress}")
                            self.assertIn(empty, ui.ImagingAnalysis_compare_referenceLabel.text())
                            self.assertIn(access, ui.Settings_WindowColour_pushButton.accessibleName())
                            self.assertEqual(ui.DataAnalysis_Compare_refName.text(), reference)
                            self.assertEqual(ui.DataAnalysis_Compare_cmpName.text(), "Treatment")
                            self.assertIn(band, recording.ui.analysisStatus.text())
                            self.assertIn("5000 Hz", recording.ui.analysisStatus.text())
                            self.assertEqual(settings.value(LANGUAGE_KEY), code)
                            self.assertEqual(window.imaging_analysis_page.ui.ImagingAnalysis_stack.currentIndex(), 5)
                            value = Message("Neuron {0}: no valid optical frames", 2)
                            self.assertIn("2", display(ValueError(value)))
                            self.assertEqual(display(ValueError(value)) == str(value), code == "en")
                finally:
                    window.close()
                    settings.setValue(LANGUAGE_KEY, "en")
                    initialise_language(app, settings)
