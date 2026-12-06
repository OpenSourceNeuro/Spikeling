"""Cover live German selection, compiled catalogues and startup persistence."""

from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from PySide6.QtCore import QCoreApplication, QSettings
from PySide6.QtWidgets import QApplication

from spikeling_gui.appearance.theme_manager import theme_manager
from spikeling_gui.features.settings import page as settings_page
from spikeling_gui.main_window import MainWindow
from spikeling_gui.preferences import LANGUAGE_KEY, initialise_language


class GermanLocalisationTest(TestCase):
    def test_german_is_selectable_and_survives_startup(self):
        app = QApplication.instance() or QApplication([])
        with TemporaryDirectory() as folder:
            settings = QSettings(str(Path(folder) / "prefs.ini"), QSettings.Format.IniFormat)
            settings.setValue(LANGUAGE_KEY, "en")
            with (patch.object(settings_page, "preference_store", return_value=settings),
                  patch.object(theme_manager, "apply_and_save")):
                initialise_language(app, settings)
                window = MainWindow()
                try:
                    ui = window.ui
                    combo = ui.Settings_Language_comboBox
                    german = combo.findData("de")
                    self.assertGreaterEqual(german, 0)
                    self.assertEqual(combo.itemText(german), "Deutsch")
                    self.assertFalse(combo.itemIcon(german).isNull())
                    self.assertTrue(combo.model().item(german).isEnabled())
                    self.assertEqual(combo.itemText(combo.findData("tengwar")), "Tengwar")

                    combo.setCurrentIndex(german)
                    ui.Settings_Apply_pushButton.click()
                    app.processEvents()
                    self.assertEqual(settings.value(LANGUAGE_KEY), "de")
                    self.assertEqual(ui.SettingsMenu_pushButton.text().strip(), "Einstellungen")
                    self.assertEqual(ui.Spikeling_CustomStimulus_Label.text(), "Reiz anwenden")
                    self.assertEqual(
                        QCoreApplication.translate("SharedDialogs", "Overwrite"), "Überschreiben",
                    )
                    self.assertEqual(
                        QCoreApplication.translate("ImagingAnalysis", "No imaging recording loaded"),
                        "Keine Bildgebungsaufzeichnung geladen",
                    )
                    ui.ExtraCellularSpikes_pushButton.click()
                    recording = window.extracellular_recording_page
                    self.assertEqual(recording.ui.analysisHeading.text(), "Analyse extrazellulärer Daten")

                    combo.setCurrentIndex(combo.findData("en"))
                    ui.Settings_Apply_pushButton.click()
                    app.processEvents()
                    self.assertEqual(ui.SettingsMenu_pushButton.text().strip(), "Settings")
                    self.assertEqual(recording.ui.analysisHeading.text(), "Extracellular Data Analysis")
                    settings.setValue(LANGUAGE_KEY, "de")
                    self.assertEqual(initialise_language(app, settings), "de")
                    restarted = MainWindow()
                    try:
                        self.assertEqual(restarted.ui.SettingsMenu_pushButton.text().strip(), "Einstellungen")
                        self.assertEqual(restarted.ui.Spikeling_CustomStimulus_Label.text(), "Reiz anwenden")
                    finally:
                        restarted.close()
                finally:
                    window.close()
                    settings.setValue(LANGUAGE_KEY, "en")
                    initialise_language(app, settings)
