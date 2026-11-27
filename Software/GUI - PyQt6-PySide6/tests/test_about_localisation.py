"""Verify live About translations and preserve the underlying reference data."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from PySide6.QtCore import QSettings
from PySide6.QtWidgets import QApplication

from spikeling_gui.appearance.theme_manager import theme_manager
from spikeling_gui.features.settings import page as settings_page
from spikeling_gui.main_window import MainWindow
from spikeling_gui.preferences import initialise_language


class AboutLocalisationTest(TestCase):
    def test_about_content_and_chirp_follow_the_selected_language(self):
        app = QApplication.instance() or QApplication([])
        with TemporaryDirectory() as folder:
            settings = QSettings(str(Path(folder) / "prefs.ini"), QSettings.Format.IniFormat)
            with (patch.object(settings_page, "preference_store", return_value=settings),
                  patch.object(theme_manager, "apply_and_save")):
                initialise_language(app, settings)
                window = MainWindow()
                try:
                    ui = window.ui
                    ui.AboutMenu_pushButton.click()
                    about = window._about_page_controller
                    about.show_reference("izhikevich")
                    citation = about.citation("izhikevich")
                    bibtex = about.bibtex("izhikevich")
                    about.show_topic("imaging")
                    ui.About_articleTabs.setCurrentIndex(1)
                    ui.About_modelSearch.setText("calcium")
                    source = about._articles["imaging"]["source"]
                    stimulus = ui.StimulusGenerator_Selection_comboBox
                    stimulus.setCurrentIndex(3)
                    selector = ui.Settings_Language_comboBox
                    cases = {
                        "fr": ("À propos", "Calcium et fluorescence", "Noyau de montée", "Système d’exploitation",
                               "La science ouverte", "Copié dans le presse-papiers."),
                        "es": ("Acerca de", "Calcio y fluorescencia", "Núcleo de ascenso", "Sistema operativo",
                               "Ciencia abierta", "Copiado al portapapeles."),
                        "it": ("Informazioni", "Calcio e fluorescenza", "Nucleo di salita", "Sistema operativo",
                               "Scienza aperta", "Copiato negli appunti."),
                        "el": ("Πληροφορίες", "Ασβέστιο και φθορισμός", "Πυρήνας ανόδου", "Λειτουργικό σύστημα",
                               "Ανοικτή επιστήμη στο Σπάικλινγκ", "Αντιγράφηκε στο πρόχειρο."),
                        "en": ("About", "Calcium & fluorescence", "Calcium rise/decay", "Operating system",
                               "Open science in Spikeling", "Copied to clipboard."),
                    }
                    for language, (menu, topic, heading, diagnostic, open_science, copied) in cases.items():
                        with self.subTest(language=language):
                            selector.setCurrentIndex(selector.findData(language))
                            ui.Settings_Apply_pushButton.click()
                            app.processEvents()
                            self.assertEqual(ui.AboutMenu_pushButton.text(), menu)
                            self.assertEqual(ui.About_articleTitle.text(), topic)
                            self.assertIn(heading, ui.About_browserEquations.toPlainText())
                            self.assertEqual(about._articles["imaging"]["equations"].count("data:image/png;"), 8)
                            self.assertEqual(about._articles["imaging"]["source"], source)
                            self.assertEqual(ui.About_articleTabs.currentIndex(), 1)
                            self.assertEqual(ui.About_stack.currentIndex(), 1)
                            self.assertEqual(ui.About_modelSearch.text(), "calcium")
                            self.assertEqual(about._reference, "izhikevich")
                            self.assertIn(diagnostic, ui.About_diagnostics.toPlainText())
                            self.assertIn(open_science, ui.About_scienceBrowser.toPlainText())
                            self.assertIn("https://doi.org/10.1371/journal.pbio.2006760", ui.About_scienceBrowser.toHtml())
                            self.assertEqual(about.citation("izhikevich"), citation)
                            self.assertEqual(about.bibtex("izhikevich"), bibtex)
                            ui.About_CopyBibtex.click()
                            self.assertEqual(ui.About_statusLabel.text(), copied)
                            self.assertEqual(stimulus.currentIndex(), 3)
                            self.assertEqual(stimulus.currentText(), "Σάρωση / ράμπα" if language == "el" else "Chirp")
                finally:
                    window.close()
                    settings.setValue("language", "en")
                    initialise_language(app, settings)
