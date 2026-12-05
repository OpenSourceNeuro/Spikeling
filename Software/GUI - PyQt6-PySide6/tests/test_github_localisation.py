"""Exercise the GitHub page without fetching or installing a release."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import Mock, patch

from PySide6.QtCore import QSettings
from PySide6.QtWidgets import QApplication, QMessageBox

from spikeling_gui.appearance.theme_manager import theme_manager
from spikeling_gui.features.settings import page as settings_page
from spikeling_gui.main_window import MainWindow
from spikeling_gui.preferences import LANGUAGE_KEY, initialise_language
from spikeling_gui.updates import page as github
from spikeling_gui.updates.service import ReleaseAsset, ReleaseInfo, UpdateStage


class GitHubLocalisationTest(TestCase):
    def test_live_translation_preserves_release_data_and_update_state(self):
        app = QApplication.instance() or QApplication([])
        with TemporaryDirectory() as folder:
            settings = QSettings(str(Path(folder) / "prefs.ini"), QSettings.Format.IniFormat)
            settings.setValue(LANGUAGE_KEY, "el")
            with (patch.object(settings_page, "preference_store", return_value=settings),
                  patch.object(theme_manager, "apply_and_save"),
                  patch.object(github, "cleanup_staging"),
                  patch.object(github, "is_frozen", return_value=False),
                  patch("spikeling_gui.updates.installer.is_frozen", return_value=False)):
                initialise_language(app, settings)
                window = MainWindow()
                try:
                    ui = window.ui
                    controller = window.github_page
                    self.assertEqual(ui.GitHub_Title_label.text(), "Το Σπάικλινγκ στο GitHub")
                    self.assertEqual(ui.GitHub_LatestValue_label.text(), "Δεν έχει γίνει έλεγχος")
                    with patch.object(controller.service, "check_for_updates") as check:
                        ui.GitHubMenu_pushButton.click()
                        check.assert_called_once_with(include_prereleases=False)
                        self.assertIn("Αναζήτηση", ui.GitHub_Status_label.text())

                        asset = ReleaseAsset("Spikeling-test.zip", "https://example.invalid/test.zip", 2 * 1024**2)
                        manifest = ReleaseAsset("SHA256SUMS", "https://example.invalid/checksums", 100)
                        release = ReleaseInfo("v99.0.0", "Test", "**Original notes**", "", "", True, asset, manifest)
                        controller.service.checkFinished.emit(release)
                        self.assertFalse(ui.GitHub_Install_pushButton.isEnabled())
                        ui.GitHub_tabWidget.setCurrentWidget(ui.GitHub_Project_tab)
                        controller.service.stageChanged.emit(UpdateStage.DOWNLOADING)
                        controller.service.downloadProgress.emit(1024**2, 2 * 1024**2)
                        failure = controller.service._describe_error(Mock(attribute=Mock(return_value=403)))

                        cases = {
                            "fr": ("Rechercher des mises à jour", "préversion", "depuis le code source", "limite de requêtes"),
                            "es": ("Buscar actualizaciones", "versión preliminar", "código fuente", "límite de solicitudes"),
                            "it": ("Controlla aggiornamenti", "versione preliminare", "codice sorgente", "limite di richieste"),
                            "el": ("Έλεγχος για ενημερώσεις", "δοκιμαστική έκδοση", "πηγαίο κώδικα", "όριο αιτημάτων"),
                            "en": ("Check for updates", "pre-release", "Running from source", "rate limit"),
                        }
                        languages = ui.Settings_Language_comboBox
                        for locale, (button, prerelease, source, rate_limit) in cases.items():
                            with self.subTest(locale=locale):
                                languages.setCurrentIndex(languages.findData(locale))
                                ui.Settings_Apply_pushButton.click()
                                app.processEvents()
                                self.assertEqual(ui.GitHub_Check_pushButton.text(), button)
                                self.assertEqual(ui.GitHub_tabWidget.currentWidget(), ui.GitHub_Project_tab)
                                self.assertEqual(ui.GitHub_LatestValue_label.text(), f"v99.0.0 ({prerelease})")
                                self.assertIn(source, ui.GitHub_Status_label.text())
                                self.assertIn(asset.name, ui.GitHub_Status_label.text())
                                self.assertEqual(ui.GitHub_Notes_textBrowser.toPlainText(), "Original notes")
                                self.assertEqual(ui.GitHub_Download_progressBar.value(), 50)
                                self.assertFalse(ui.GitHub_Check_pushButton.isEnabled())
                                self.assertIs(controller._latest, release)
                                controller.service.checkFailed.emit(failure)
                                self.assertIn(rate_limit, ui.GitHub_Status_label.text())
                                controller.service.checkFinished.emit(release)
                        check.assert_called_once()

                    controller.service.downloadFailed.emit(failure)
                    languages.setCurrentIndex(languages.findData("fr"))
                    ui.Settings_Apply_pushButton.click()
                    app.processEvents()
                    self.assertIn("limite de requêtes", ui.GitHub_Status_label.text())
                    self.assertIn("Mo", ui.GitHub_Download_progressBar.format())
                    dialog = Mock()
                    dialog.exec.return_value = QMessageBox.StandardButton.No.value
                    with (patch.object(github, "can_install", return_value=(True, None)),
                          patch.object(github, "themed_message_box", return_value=dialog) as display,
                          patch.object(controller, "_open") as open_release,
                          patch.object(github, "inspect_transaction", return_value=Mock(state="NONE")),
                          patch.object(controller.service, "download") as download):
                        controller._on_check_finished(release)
                        self.assertFalse(ui.GitHub_Install_pushButton.isEnabled())
                        controller.InstallUpdate()
                    self.assertIn("L’installation automatique est temporairement désactivée", display.call_args.args[2])
                    open_release.assert_called_once()
                    download.assert_not_called()

                    # Releases without published integrity metadata stay manual-only.
                    no_manifest = ReleaseInfo("v99.0.0", "Test", "", "", "", False, asset, None)
                    with (patch.object(github, "can_install", return_value=(True, None)),
                          patch.object(github, "themed_message_box", return_value=dialog),
                          patch.object(controller, "_open") as open_release,
                          patch.object(controller.service, "download") as download):
                        controller._on_check_finished(no_manifest)
                        self.assertFalse(ui.GitHub_Install_pushButton.isEnabled())
                        self.assertIn("Aucun fichier de sommes de contrôle", ui.GitHub_Status_label.text())
                        controller.InstallUpdate()
                        open_release.assert_called_once()
                        download.assert_not_called()
                finally:
                    window.close()
                    settings.setValue(LANGUAGE_KEY, "en")
                    initialise_language(app, settings)
