"""Verify the board commands behind the Neuron Interface preset selector."""
import csv
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import Mock, patch

from PySide6.QtCore import QSettings
from PySide6.QtWidgets import QApplication


class NeuronPresetDispatchTest(TestCase):
    def test_preset_commands_survive_language_switch(self):
        from spikeling_gui.appearance.theme_manager import theme_manager
        from spikeling_gui.features.neuron_interface import page
        from spikeling_gui.features.settings import page as settings_page
        from spikeling_gui.main_window import MainWindow
        from spikeling_gui.neuron_csv import NEURON_COLUMNS
        from spikeling_gui.preferences import initialise_language

        app = QApplication.instance() or QApplication([])
        with TemporaryDirectory() as folder:
            temp = Path(folder)
            settings = QSettings(str(temp / "preferences.ini"), QSettings.Format.IniFormat)
            port = SimpleNamespace(is_open=True, write=Mock(return_value=True))
            with (
                patch.object(settings_page, "preference_store", return_value=settings),
                patch.object(theme_manager, "apply_and_save"),
            ):
                initialise_language(app, settings)
                window = MainWindow()
                serial_patch = patch.object(page, "serial_port", port)
                serial_patch.start()
                try:
                    ui = window.ui
                    combo = ui.Spikeling_NeuronModeComboBox
                    languages = ui.Settings_Language_comboBox
                    apply = ui.Spikeling_NeuronMode_pushButton
                    self.assertEqual(combo.count(), 20)
                    canonical = [combo.itemData(index) for index in range(combo.count())]
                    # Both files have the same display name but different parameters.
                    tests = (
                        ((0.02, 0.2, -65, 6, 1, 0.8, 0.9, 2, 0.75, -3, 0.5),
                         ["NE 0.02 0.2 -65.0 6.0\n", "PG1 1.0\n", "PD1 0.8\n", "PR1 0.9\n",
                          "SG11 2.0\n", "SD11 750.0\n", "SG21 -3.0\n", "SD21 500.0\n"]),
                        ((0.05, 0.25, -60, 4, -2, 0.7, 0.8, -4, 0.5, 5, 0.25),
                         ["NE 0.05 0.25 -60.0 4.0\n", "PG1 -2.0\n", "PD1 0.7\n", "PR1 0.8\n",
                          "SG11 -4.0\n", "SD11 500.0\n", "SG21 5.0\n", "SD21 250.0\n"]),
                    )
                    for index, (parameters, _) in enumerate(tests):
                        path = temp / str(index) / "Modèle de test.csv"
                        path.parent.mkdir()
                        with path.open("w", encoding="utf-8", newline="") as file:
                            writer = csv.writer(file)
                            writer.writerow(NEURON_COLUMNS)
                            writer.writerow(parameters)
                        with patch.object(page.QFileDialog, "getOpenFileName", return_value=(str(path), "")):
                            ui.Spikeling_NeuronBrowsePushButton.click()
                        self.assertEqual(combo.currentIndex(), 20 + index)
                    self.assertEqual(combo.count(), 22)
                    port.write.assert_not_called()

                    for code in ("en", "fr", "en"):
                        languages.setCurrentIndex(languages.findData(code))
                        ui.Settings_Apply_pushButton.click()
                        app.processEvents()
                        self.assertEqual(app._spikeling_language, code)
                        expected_caption = "Décharge tonique" if code == "fr" else "Tonic Spiking"
                        self.assertEqual(combo.itemText(0), expected_caption)
                        self.assertEqual([combo.itemData(i) for i in range(20)], canonical)
                        for index in range(20):
                            combo.setCurrentIndex(index)
                            port.write.reset_mock()
                            apply.click()
                            port.write.assert_called_once_with(f"NEU {index}\n")
                        for index, (_, expected) in enumerate(tests, start=20):
                            combo.setCurrentIndex(index)
                            self.assertEqual(combo.currentText(), "Modèle de test")
                            port.write.reset_mock()
                            apply.click()
                            self.assertEqual([call.args[0] for call in port.write.call_args_list], expected)

                    port.write.reset_mock()
                    combo.setCurrentIndex(-1)
                    apply.click()
                    combo.setCurrentIndex(0)
                    port.is_open = False
                    apply.click()
                    port.write.assert_not_called()
                finally:
                    serial_patch.stop()
                    window.close()
                    settings.clear()
                    initialise_language(app, settings)
