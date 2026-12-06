"""Coverage for the Spikeling catalogue and live tutorial language switching."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from PySide6.QtCore import QSettings, Qt
from PySide6.QtWidgets import QApplication

from spikeling_gui.appearance.theme_manager import theme_manager
from spikeling_gui.features.settings import page as settings_page
from spikeling_gui.features.tutorials.catalogue import IMAGING_TUTORIALS, NEURON_TUTORIALS
from spikeling_gui.features.tutorials.progress import TutorialProgress
from spikeling_gui.main_window import MainWindow
from spikeling_gui.preferences import initialise_language


class SpikelingTutorialLocalisationTest(TestCase):
    def test_language_switch_preserves_open_tutorial_and_progress(self):
        app = QApplication.instance() or QApplication([])
        with TemporaryDirectory() as directory:
            settings = QSettings(str(Path(directory) / "tutorials.ini"), QSettings.Format.IniFormat)
            with (patch.object(settings_page, "preference_store", return_value=settings),
                  patch.object(theme_manager, "apply_and_save")):
                initialise_language(app, settings)
                window = MainWindow()
                controller = window.tutorials
                controller.progress = TutorialProgress(settings)
                ui = window.ui
                catalogue = controller.catalogue_ui
                panel = controller.panel_ui
                try:
                    controller.show_neuron_catalogue()
                    catalogue.neuronAnalysisTab.click()
                    catalogue.searchEdit.setText("DA-01")
                    self.assertEqual(catalogue.tutorialList.count(), 1)
                    self.assertEqual(catalogue.tutorialList.currentItem().data(Qt.ItemDataRole.UserRole), "DA-01")
                    controller.start_selected()
                    controller.skip_step()
                    controller.verify_step()
                    step = controller._current_step()
                    self.assertEqual(step.id, "DA-01-02")
                    self.assertIn(step.id, controller._done_steps)

                    expectations = {
                        "fr": ("Ouvrir et examiner un enregistrement", "Choisir les tracés et les canaux"),
                        "es": ("Abrir y examinar una grabación", "Elegir trazados y canales"),
                        "it": ("Aprire ed esaminare una registrazione", "Scegliere tracce e canali"),
                        "el": ("Άνοιγμα και εξέταση καταγραφής", "Επιλογή ιχνών και καναλιών"),
                        "en": ("Open and inspect a recording", "Choose traces and channels"),
                    }
                    for language, (title, step_title) in expectations.items():
                        with self.subTest(language=language):
                            selector = ui.Settings_Language_comboBox
                            selector.setCurrentIndex(selector.findData(language))
                            ui.Settings_Apply_pushButton.click()
                            app.processEvents()
                            self.assertEqual(panel.tutorialTitle.text(), title)
                            self.assertEqual(panel.stepTitle.text(), step_title)
                            self.assertIs(controller._current_step(), step)
                            self.assertIn(step.id, controller._done_steps)
                            self.assertIn("DA-01-01", controller._skipped_steps)
                            self.assertEqual(controller.progress.get_resume(), ("DA-01", step.id))
                            self.assertTrue(panel.nextButton.isEnabled())
                            self.assertEqual(catalogue.nameLabel.text(), title)
                            self.assertEqual(catalogue.searchEdit.text(), "DA-01")
                            if language != "en":
                                for lesson in NEURON_TUTORIALS:
                                    self.assertNotEqual(controller._lesson_text(lesson.title), lesson.title)
                                    self.assertNotEqual(controller._lesson_text(lesson.description), lesson.description)
                                    for item in lesson.steps:
                                        self.assertNotEqual(controller._lesson_text(item.instruction), item.instruction)
                            else:
                                self.assertEqual(panel.instructionText.text(), step.instruction)

                    controller.panel.reject()
                    controller.show_neuron_catalogue()
                    self.assertEqual(catalogue.tutorialList.count(), 1)
                    self.assertEqual(controller._selected_id(), "DA-01")
                    controller.show_imaging_catalogue()
                    self.assertEqual(catalogue.tutorialList.count(), len(IMAGING_TUTORIALS))
                    self.assertEqual(controller._catalogue_tutorials, IMAGING_TUTORIALS)
                finally:
                    controller.panel.reject()
                    window.close()
