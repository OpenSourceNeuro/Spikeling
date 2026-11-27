"""Exercise the Neuron Generator through its normal GUI controls."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from PySide6.QtCore import QSettings
from PySide6.QtWidgets import QApplication, QDialog, QDialogButtonBox, QLabel, QLineEdit

from spikeling_gui.appearance.theme_manager import theme_manager
from spikeling_gui.features.neuron_generator import page as generator
from spikeling_gui.features.settings import page as settings_page
from spikeling_gui.main_window import MainWindow
from spikeling_gui.neuron_presets import IzhikevichNeurons
from spikeling_gui.preferences import initialise_language


class NeuronGeneratorLocalisationTest(TestCase):
    def test_language_switch_preserves_last_preview_and_presets(self):
        app = QApplication.instance() or QApplication([])
        with TemporaryDirectory() as folder:
            settings = QSettings(str(Path(folder) / "prefs.ini"), QSettings.Format.IniFormat)
            with (patch.object(settings_page, "preference_store", return_value=settings),
                  patch.object(theme_manager, "apply_and_save")):
                initialise_language(app, settings)
                window = MainWindow()
                try:
                    ui = window.ui
                    ui.NeuronGeneratorMenu_pushButton.click()
                    presets = ui.LoadNeuron_comboBox
                    self.assertEqual(presets.count(), len(IzhikevichNeurons) + 1)
                    self.assertEqual(presets.itemText(0), "Select a neuron preset")
                    presets.setCurrentIndex(presets.count() - 1)
                    self.assertEqual(window._neuron_generator_reference, tuple(IzhikevichNeurons[-1][:5]))
                    presets.setCurrentIndex(1)
                    self.assertEqual(window._neuron_generator_reference, tuple(IzhikevichNeurons[0][:5]))
                    ui.a_value.setText("0.025")
                    ui.NeuronGenerator_protocol_combo.setCurrentIndex(3)
                    ui.DisplayNeuron_pushButton.click()
                    result = window._neuron_generator_measurements
                    self.assertEqual(result[1], 3)
                    ui.NeuronGenerator_protocol_combo.setCurrentIndex(2)
                    curve = window.NeuronCurve
                    cases = {
                        "fr": ("Afficher le neurone", "Latence après inhibition", "Décharge tonique",
                               "Paramètres avancés du neurone", "saisissez un nombre fini"),
                        "es": ("Mostrar neurona", "Latencia tras la inhibición", "Disparo tónico",
                               "Parámetros avanzados de la neurona", "introduce un número finito"),
                        "it": ("Mostra neurone", "Latenza dopo l’inibizione", "Scarica tonica",
                               "Parametri avanzati del neurone", "inserisci un numero finito"),
                        "el": ("Εμφάνιση νευρώνα", "Λανθάνων χρόνος μετά την αναστολή", "Τονική εκφόρτιση",
                               "Σύνθετες παράμετροι νευρώνα", "εισαγάγετε πεπερασμένο αριθμό"),
                        "en": ("Display Neuron", "Release latency", "Tonic Spiking",
                               "Advanced neuron parameters", "enter a finite number"),
                    }
                    for language, (display, latency, preset, title, validation) in cases.items():
                        with self.subTest(language=language):
                            selector = ui.Settings_Language_comboBox
                            selector.setCurrentIndex(selector.findData(language))
                            ui.Settings_Apply_pushButton.click()
                            app.processEvents()
                            self.assertEqual(ui.DisplayNeuron_pushButton.text(), display)
                            self.assertIn(latency, ui.NeuronGenerator_metrics_label.text())
                            self.assertEqual(presets.currentText(), preset)
                            self.assertEqual(ui.a_value.text(), "0.025")
                            self.assertEqual(ui.NeuronGenerator_protocol_combo.currentIndex(), 2)
                            self.assertIs(window._neuron_generator_measurements, result)
                            self.assertIs(window.NeuronCurve, curve)

                            def inspect_dialog(dialog):
                                self.assertEqual(dialog.windowTitle(), title)
                                field = dialog.findChild(QLineEdit, "photoGain")
                                field.setText("invalid")
                                box = dialog.findChild(QDialogButtonBox)
                                box.button(QDialogButtonBox.StandardButton.Ok).click()
                                self.assertIn(validation, dialog.findChild(QLabel, "validationMessage").text())
                                return 0

                            with patch.object(QDialog, "exec", new=inspect_dialog):
                                generator.EditAdvancedParameters(window)
                finally:
                    window.close()
