"""Verify localisation of the shared window, navigation and dialogs."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import Mock, patch

from PySide6.QtCore import QSettings
from PySide6.QtWidgets import QApplication

from spikeling_gui.appearance import dialogs
from spikeling_gui.appearance.theme_manager import theme_manager
from spikeling_gui.features.settings import page as settings_page
from spikeling_gui.main_window import MainWindow
from spikeling_gui.preferences import LANGUAGE_KEY, initialise_language
from spikeling_gui.splash import SplashScreen
from spikeling_gui.version import __version__
from spikeling_gui.widgets.recording import recording_path


class SharedGuiLocalisationTest(TestCase):
    def test_language_switch_updates_chrome_without_changing_navigation(self):
        app = QApplication.instance() or QApplication([])
        with TemporaryDirectory() as directory:
            settings = QSettings(str(Path(directory) / "prefs.ini"), QSettings.Format.IniFormat)
            settings.setValue(LANGUAGE_KEY, "fr")
            with (patch.object(settings_page, "preference_store", return_value=settings),
                  patch.object(theme_manager, "apply_and_save")):
                initialise_language(app, settings)
                window = MainWindow()
                try:
                    ui = window.ui
                    self.assertEqual(ui.AboutMenu_pushButton.text(), "À propos")
                    self.assertIn("faire découvrir les neurosciences", ui.mainbody_header_text.text())
                    window.imaging_analysis_page.show_page()
                    window.imaging_analysis_page.open_tab(1)
                    current_page = ui.mainbody_stackedWidget.currentWidget()
                    tabs = ui.ImagingAnalysis_processing_resultsTabs
                    tabs.setCurrentIndex(1)
                    shell = {
                        "fr": ("À propos", "Qualité", "Restaurer la fenêtre", "Le fichier existe déjà"),
                        "es": ("Acerca de", "Calidad", "Restaurar ventana", "El archivo ya existe"),
                        "it": ("Informazioni", "Qualità", "Ripristina finestra", "Il file esiste già"),
                        "el": ("Πληροφορίες", "Ποιότητα", "Επαναφορά παραθύρου", "Το αρχείο υπάρχει ήδη"),
                        "en": ("About", "Quality", "Restore window", "File Already Exists"),
                    }
                    footer = ui.mainbody_footer_license_label
                    self.assertIn("Le matériel est distribué sous la", footer.text())
                    footer_text = {
                        "fr": ('Ce projet est distribué sous la ', 'Le matériel est distribué sous la '),
                        "es": ('Este proyecto se distribuye bajo la ', 'El hardware se distribuye bajo la '),
                        "it": ('Questo progetto è distribuito con la ', 'L’hardware è distribuito con la '),
                        "el": ('Το έργο διανέμεται με την άδεια ', 'Το υλικό διανέμεται με την άδεια '),
                        "en": ("This project is licensed under the ", "The hardware is licensed under the "),
                    }
                    window.showMaximized()
                    app.processEvents()
                    for locale, (about, quality, restore, exists) in shell.items():
                        with self.subTest(locale=locale):
                            language = ui.Settings_Language_comboBox
                            language.setCurrentIndex(language.findData(locale))
                            ui.Settings_Apply_pushButton.click()
                            app.processEvents()
                            self.assertEqual(ui.AboutMenu_pushButton.text(), about)
                            self.assertEqual(tabs.tabText(1), quality)
                            for sentence in footer_text[locale]:
                                self.assertIn(sentence, footer.text())
                            self.assertIn("GNU General Public License v3.0", footer.text())
                            self.assertIn("CERN OHL S 2.0", footer.text())
                            self.assertEqual(ui.expand_pushButton.toolTip(), restore)
                            self.assertEqual(ui.expand_pushButton.accessibleName(), restore)
                            name = "Σπάικλινγκ" if locale == "el" else "Spikeling"
                            self.assertEqual(ui.appTitle_pushButton.text(), f"{name} {__version__}")
                            self.assertEqual(window.windowTitle(), f"{name} {__version__}")
                            self.assertEqual(ui.SpikelingMenu_pushButton.text(), name)
                            self.assertIn(name, ui.mainbody_header_text.text())
                            self.assertIn(name, ui.Imaging_Source_comboBox.itemText(0))
                            self.assertEqual(ui.Imaging_Source_comboBox.itemData(0), "spikeling")
                            self.assertIn(name, ui.About_OriginLabel.text())
                            self.assertIn("https://github.com/OpenSourceNeuro/Spikeling",
                                          ui.mainbody_footer_github_label.text())
                            self.assertIn(__version__, ui.mainbody_header_text.text())
                            self.assertNotIn("{version}", ui.mainbody_header_text.text())
                            self.assertIs(ui.mainbody_stackedWidget.currentWidget(), current_page)
                            self.assertEqual(ui.ImagingAnalysis_stack.currentIndex(), 1)
                            self.assertEqual(tabs.currentIndex(), 1)
                            box = Mock()
                            box.addButton.side_effect = [object(), object(), object()]
                            box.clickedButton.return_value = None
                            path = Path(directory) / "experiment {1}.csv"
                            with patch.object(dialogs, "themed_message_box", return_value=box) as message:
                                self.assertEqual(dialogs.confirm_overwrite(window, path), ("cancel", path))
                            self.assertEqual(message.call_args.args[1], exists)
                            self.assertIn(path.name, message.call_args.args[2])
                    self.assertEqual(
                        tabs.tabToolTip(1),
                        "Review frame coverage, noise estimates and processing warnings.",
                    )
                    self.assertEqual(ui.license_label.text(),
                                     "This project is licensed under the GNU General Public License v3.0")
                    window.showNormal()
                    app.processEvents()
                    self.assertEqual(ui.expand_pushButton.toolTip(), "Maximise window")

                    language.setCurrentIndex(language.findData("fr"))
                    ui.Settings_Apply_pushButton.click()
                    app.processEvents()
                    self.assertIn("avertissements de traitement", tabs.tabToolTip(1))
                    self.assertIn("licence publique générale GNU", ui.license_label.text())
                    with self.assertRaisesRegex(ValueError, "Saisissez un nom de fichier valide"):
                        recording_path("folder/file")
                    with patch("spikeling_gui.splash.QTimer.singleShot") as schedule:
                        splash = SplashScreen(lambda: None)
                        try:
                            splash.timer.stop()
                            schedule.call_args_list[0].args[1]()
                            self.assertIn("base de données", splash.ui.Status_Label.text())
                            self.assertIn("faire découvrir les neurosciences", splash.ui.label_3.text())
                            self.assertIn(__version__, splash.ui.label_3.text())
                            self.assertNotIn("{release_date}", splash.ui.label_3.text())
                        finally:
                            splash.close()
                finally:
                    window.close()
