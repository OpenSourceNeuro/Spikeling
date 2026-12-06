"""Check language switching for the imaging catalogue and active lessons."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from PySide6.QtWidgets import QApplication
from PySide6.QtCore import QSettings

from spikeling_gui.appearance.theme_manager import theme_manager
from spikeling_gui.features.settings import page as settings_page
from spikeling_gui.features.tutorials.catalogue import IMAGING_TUTORIALS
from spikeling_gui.features.tutorials.progress import TutorialProgress
from spikeling_gui.main_window import MainWindow
from spikeling_gui.preferences import LANGUAGE_KEY, initialise_language


class ImagingTutorialLocalisationTest(TestCase):
    def test_language_switch_keeps_open_lesson_and_translates_each_step(self):
        app = QApplication.instance() or QApplication([])
        with TemporaryDirectory() as directory:
            settings = QSettings(str(Path(directory) / "tutorials.ini"), QSettings.Format.IniFormat)
            settings.setValue(LANGUAGE_KEY, "el")
            with (patch.object(settings_page, "preference_store", return_value=settings),
                  patch.object(theme_manager, "apply_and_save")):
                initialise_language(app, settings)
                window = MainWindow()
                controller = window.tutorials
                controller.progress = TutorialProgress(settings)
                ui, catalogue, panel = window.ui, controller.catalogue_ui, controller.panel_ui
                try:
                    ui.ImagingStimulation_pushButton.click()
                    ui.ImagingTutorial_pushButton.click()
                    self.assertEqual(catalogue.titleLabel.text(), "Οδηγοί απεικόνισης")
                    self.assertEqual(catalogue.tutorialList.count(), len(IMAGING_TUTORIALS))
                    catalogue.imagingAnalysisTab.click()
                    catalogue.searchEdit.setText("IA-02")
                    self.assertEqual(catalogue.tutorialList.count(), 1)
                    controller.start_selected()
                    lesson = controller._active
                    step = controller._current_step()
                    self.assertEqual(step.id, "IA-02-01")
                    controller.verify_step()
                    self.assertIn(step.id, controller._done_steps)

                    for language, title, explanation in (
                        ("fr", "Traiter la fluorescence et estimer F₀", "Percentile par segment"),
                        ("es", "Procesar la fluorescencia y estimar F₀", "Percentil por segmento"),
                        ("it", "Elaborare la fluorescenza e stimare F₀", "Percentile per segmento"),
                        ("el", "Επεξεργασία φθορισμού και εκτίμηση F₀", "Εκατοστημόριο ανά τμήμα"),
                        ("en", "Process fluorescence and estimate F₀", "one baseline per uninterrupted segment"),
                    ):
                        with self.subTest(language=language):
                            selector = ui.Settings_Language_comboBox
                            selector.setCurrentIndex(selector.findData(language))
                            ui.Settings_Apply_pushButton.click()
                            app.processEvents()
                            self.assertIs(controller._active, lesson)
                            self.assertIs(controller._current_step(), step)
                            self.assertEqual(controller.progress.get_resume(), (lesson.id, step.id))
                            self.assertIn(step.id, controller._done_steps)
                            self.assertEqual(catalogue.searchEdit.text(), "IA-02")
                            self.assertTrue(catalogue.imagingAnalysisTab.isChecked())
                            self.assertEqual(catalogue.nameLabel.text(), title)
                            self.assertEqual(panel.tutorialTitle.text(), title)
                            self.assertIn(explanation, panel.instructionText.text())
                            if language != "en":
                                for item in IMAGING_TUTORIALS:
                                    for source in (item.title, item.description,
                                                   *(field for s in item.steps for field in
                                                     (s.title, s.instruction, s.hint) if field)):
                                        self.assertNotEqual(controller._lesson_text(source, imaging=True), source)
                finally:
                    controller.panel.reject()
                    window.close()
                    settings.setValue(LANGUAGE_KEY, "en")
                    initialise_language(app, settings)
