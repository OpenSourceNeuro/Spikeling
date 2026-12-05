"""Coverage for the Settings and Neuron Interface language batch."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from PySide6.QtCore import QSettings
from PySide6.QtWidgets import QApplication, QDialogButtonBox


class SettingsNeuronLocalesTest(TestCase):
    def test_switch_every_language_with_an_open_introductory_lesson(self):
        from spikeling_gui.appearance.theme_manager import theme_manager
        from spikeling_gui.features.settings import page as settings_page
        from spikeling_gui.main_window import MainWindow
        from spikeling_gui.preferences import initialise_language

        app = QApplication.instance() or QApplication([])
        captions = {
            "fr": ("Paramètres", "Décharge tonique", "Courant total", "Ouvrir le dossier", "Connexion USB"),
            "el": ("Ρυθμίσεις", "Τονική εκφόρτιση", "Συνολικό ρεύμα", "Άνοιγμα φακέλου", "Σύνδεση μέσω USB"),
            "it": ("Impostazioni", "Scarica tonica", "Corrente totale", "Apri cartella", "Collegamento USB"),
            "es": ("Ajustes", "Disparo tónico", "Corriente total", "Abrir carpeta", "Conexión por USB"),
            "pt_PT": ("Definições", "Disparo tónico", "Corrente total", "Abrir pasta", "Ligar por USB"),
            "en": ("Settings", "Tonic Spiking", "Total current", "Open folder", "Connect by USB"),
        }
        with TemporaryDirectory() as temp:
            file = Path(temp) / "settings.ini"
            settings = QSettings(str(file), QSettings.Format.IniFormat)
            with patch.object(settings_page, "preference_store", return_value=settings), patch.object(
                theme_manager, "apply_and_save"
            ):
                initialise_language(app, settings)
                window = MainWindow()
                tutorials = window.tutorials
                try:
                    tutorials.show_neuron_catalogue()
                    with patch.object(tutorials.progress, "get_resume", return_value=None), patch.object(
                        tutorials.progress, "save_resume"
                    ):
                        tutorials.start_selected()
                    self.assertEqual(tutorials._active.id, "NI-04")
                    step = tutorials._current_step().id
                    for code, (settings_title, preset, current, folder, lesson) in captions.items():
                        with self.subTest(language=code):
                            ui = window.ui
                            languages = ui.Settings_Language_comboBox
                            index = languages.findData(code)
                            self.assertTrue(languages.model().item(index).isEnabled())
                            languages.setCurrentIndex(index)
                            ui.Settings_Apply_pushButton.click()
                            app.processEvents()
                            self.assertEqual(ui.Settings_Header_Title.text(), settings_title)
                            self.assertEqual(ui.Spikeling_NeuronModeComboBox.itemText(0), preset)
                            self.assertEqual(ui.Spikeling_NeuronModeComboBox.itemData(0), "Tonic Spiking")
                            self.assertEqual(ui.Spikeling_InputCurrentCheckbox.text(), current)
                            self.assertEqual(ui.Settings_RecordingFolderBrowse_pushButton.text(), folder)
                            self.assertEqual(ui.Spikeling_DataRecording_Folder_pushButton.text(), folder)
                            self.assertEqual(tutorials.panel_ui.stepTitle.text(), lesson)
                            self.assertEqual(tutorials._current_step().id, step)
                            if code == "pt_PT":
                                self.assertEqual(initialise_language(app, settings), "pt_PT")
                            if code == "el":
                                buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Cancel)
                                self.assertEqual(buttons.button(QDialogButtonBox.StandardButton.Cancel).text(), "Ακύρωση")
                finally:
                    tutorials.panel.close()
                    window.close()
                    settings.clear()
                    initialise_language(app, settings)
