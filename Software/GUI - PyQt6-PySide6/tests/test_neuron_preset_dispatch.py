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
                    self.assertEqual(combo.count(), 20)
                    canonical = [combo.itemData(index) for index in range(combo.count())]
                    # Both files have the same display name but different parameters.
                    tests = (
                        ((0.02, 0.2, -65, 6, 1, 0.8, 0.9, 2, 0.75, -3, 0.5),
                         ["NE 0.02 0.2 -65.0 6.0\n"] + ["PG0\n", "PD0\n", "PR0\n", "SG10\n", "SD10\n", "SG20\n", "SD20\n"]),
                        ((0.05, 0.25, -60, 4, -2, 0.7, 0.8, -4, 0.5, 5, 0.25),
                         ["NE 0.05 0.25 -60.0 4.0\n"] + ["PG0\n", "PD0\n", "PR0\n", "SG10\n", "SD10\n", "SG20\n", "SD20\n"]),
                    )
                    for index, (parameters, expected) in enumerate(tests):
                        port.write.reset_mock()
                        path = temp / str(index) / "Modèle de test.csv"
                        path.parent.mkdir()
                        with path.open("w", encoding="utf-8", newline="") as file:
                            writer = csv.writer(file)
                            writer.writerow(NEURON_COLUMNS)
                            writer.writerow(parameters)
                        with patch.object(page.QFileDialog, "getOpenFileName", return_value=(str(path), "")):
                            ui.Spikeling_NeuronBrowsePushButton.click()
                        self.assertEqual(combo.currentIndex(), 20 + index)
                        self.assertEqual([call.args[0] for call in port.write.call_args_list], expected)
                    self.assertEqual(combo.count(), 22)
                    port.write.reset_mock()
                    with patch.object(page.QFileDialog, "getOpenFileName", return_value=("", "")):
                        ui.Spikeling_NeuronBrowsePushButton.click()
                    self.assertEqual(combo.count(), 22)
                    port.write.assert_not_called()
                    for toggle in (ui.PhotoGain_toggleButton, ui.PhotoDecay_toggleButton,
                                   ui.PhotoRecovery_toggleButton, ui.Synapse1_Gain_toggleButton,
                                   ui.Synapse1Decay_toggleButton, ui.Synapse2_Gain_toggleButton,
                                   ui.Synapse2Decay_toggleButton):
                        toggle.setChecked(False)
                    port.write.reset_mock()

                    for code in ("en", "fr", "en"):
                        port.write.reset_mock()
                        languages.setCurrentIndex(languages.findData(code))
                        ui.Settings_Apply_pushButton.click()
                        app.processEvents()
                        port.write.assert_not_called()
                        self.assertEqual(app._spikeling_language, code)
                        expected_caption = "Décharge tonique" if code == "fr" else "Tonic Spiking"
                        self.assertEqual(combo.itemText(0), expected_caption)
                        self.assertEqual([combo.itemData(i) for i in range(20)], canonical)
                        for index in range(20):
                            combo.setCurrentIndex(index)
                            port.write.reset_mock()
                            combo.activated.emit(combo.currentIndex())
                            port.write.assert_called_once_with(f"NEU {index}\n")
                        for index, (_, expected) in enumerate(tests, start=20):
                            combo.setCurrentIndex(index)
                            self.assertEqual(combo.currentText(), "Modèle de test")
                            port.write.reset_mock()
                            combo.activated.emit(combo.currentIndex())
                            self.assertEqual([call.args[0] for call in port.write.call_args_list], expected)

                    port.write.reset_mock()
                    combo.setCurrentIndex(-1)
                    combo.activated.emit(combo.currentIndex())
                    combo.setCurrentIndex(0)
                    port.is_open = False
                    combo.activated.emit(combo.currentIndex())
                    port.write.assert_not_called()
                finally:
                    serial_patch.stop()
                    window.close()
                    settings.clear()
                    initialise_language(app, settings)

    def test_custom_model_respects_peripheral_ownership(self):
        from spikeling_gui.features.neuron_interface import page

        commands = []
        port = SimpleNamespace(is_open=True, write=commands.append)
        preset = (0.02, 0.2, -65.0, 6.0, 12.0, 0.001, 0.025, -8.0, 0.995, 9.0, 0.990)
        combo = SimpleNamespace(currentData=lambda role: preset)
        host = SimpleNamespace(ui=SimpleNamespace(Spikeling_NeuronModeComboBox=combo))
        settings = (
            ("photo_gain_binding", True, -100, 100, 12, "PG1 12\n"),
            ("photo_decay_binding", True, 0, 1000, 100, "PD1 0.00100\n"),
            ("photo_recovery_binding", False, 0, 100, None, "PR0\n"),
            ("synapse1_gain_binding", False, -100, 100, None, "SG10\n"),
            ("synapse1_decay_binding", True, 0, 1000, 995, "SD11 995\n"),
            ("synapse2_gain_binding", True, -100, 100, 9, "SG21 9\n"),
            ("synapse2_decay_binding", False, 0, 1000, None, "SD20\n"),
        )
        for name, active, low, high, _, command in settings:
            binding = Mock()
            binding.active = active
            binding.slider.minimum.return_value = low
            binding.slider.maximum.return_value = high
            binding.apply_current.side_effect = lambda command=command: commands.append(command)
            setattr(host, name, binding)
        with patch.object(page, "serial_port", port):
            page.Spikeling.SelectNeuronMode(host)
            self.assertEqual(commands, ["NE 0.02 0.2 -65.0 6.0\n"] + [x[5] for x in settings])
            for name, active, _, _, position, _ in settings:
                binding = getattr(host, name)
                binding.cancel_pending.assert_called_once_with()
                if active:
                    binding.set_value.assert_called_once_with(position, send=False)
                    binding.apply_current.assert_called_once_with()
                else:
                    binding.set_value.assert_not_called()
                    binding.apply_current.assert_not_called()
            # Invalid enabled control values must not partly apply a model.
            commands.clear()
            host.photo_gain_binding.slider.maximum.return_value = 10
            with patch.object(page, "show_popup") as popup:
                page.Spikeling.SelectNeuronMode(host)
                popup.assert_called_once()
            self.assertEqual(commands, [])
