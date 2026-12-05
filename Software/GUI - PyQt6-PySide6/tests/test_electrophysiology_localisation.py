"""Exercise localisation while electrophysiology analysis results are open."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

import numpy as np
import pandas as pd
from PySide6.QtCore import QSettings
from PySide6.QtWidgets import QApplication, QFileDialog

from spikeling_gui.appearance.theme_manager import theme_manager
from spikeling_gui.features.electrophysiology_data_analysis import page
from spikeling_gui.features.electrophysiology_data_analysis.comparison import CC, COMMAND, STIM, VC
from spikeling_gui.features.electrophysiology_data_analysis.recording import load_recording
from spikeling_gui.features.settings import page as settings_page
from spikeling_gui.main_window import MainWindow
from spikeling_gui.preferences import initialise_language


def make_recording(path, peak=0):
    time = np.arange(0, 150, 0.1)
    active = ((time >= 25) & (time < 45)) | ((time >= 75) & (time < 95))
    trigger = (time == 25) | (time == 75) | (time == 125)
    zeros = np.zeros(time.size)
    pd.DataFrame({
        "Time (ms)": time, "Stimulus (%)": np.where(active, 20, 0), "Trigger": trigger.astype(int),
        "Spikeling Vm (mV)": np.where(active, peak, -65),
        "Synapse 1 Vm (mV)": zeros - 65, "Synapse 2 Vm (mV)": zeros - 65,
        "Total Current Input (a.u.)": zeros, "Synapse 1 Input (a.u.)": zeros,
        "Synapse 2 Input (a.u.)": zeros,
    }).to_csv(path, index=False)


class ElectrophysiologyLocalisationTest(TestCase):
    def test_switch_languages_with_loaded_recording_and_matched_groups(self):
        app = QApplication.instance() or QApplication([])
        with TemporaryDirectory() as folder:
            root = Path(folder)
            settings = QSettings(str(root / "settings.ini"), QSettings.Format.IniFormat)
            reference, other = root / "reference.csv", root / "other.csv"
            make_recording(reference)
            make_recording(other, peak=-5)
            with (patch.object(settings_page, "preference_store", return_value=settings),
                  patch.object(theme_manager, "apply_and_save")):
                initialise_language(app, settings)
                window = MainWindow()
                try:
                    ui = window.ui
                    page.Spikeling103.ShowPage(window)
                    with patch.object(QFileDialog, "getOpenFileName", return_value=(str(reference), "")):
                        page.Spikeling103.LoadData(window)
                    ui.Spikeling_DataAnalysis_Spike_lineEdit.setText("-20")
                    page.Spikeling103.FindSpike(window)
                    self.assertEqual(len(window.analysis_spikes.indices[0]), 2)
                    page.Spikeling103.AverageTraces(window)
                    self.assertIsNotNone(window.analysis_cycles)
                    page.Spikeling103.ShowSTA(window)
                    sta = window.analysis_sta_view
                    sta.form.windowEdit.setText("5")
                    sta.form.shuffleEdit.setText("0")
                    sta.calculate()
                    self.assertIsNotNone(sta.result, sta.form.summaryLabel.text())
                    sta_result = sta.result
                    page.Spikeling103.ShowSweeps(window)
                    sweeps = window.analysis_sweep_view
                    self.assertTrue(sweeps.sweeps, sweeps.form.summaryLabel.text())
                    sweeps.show_step_summary()
                    sweeps.show_timing()
                    page.Spikeling103.ShowCompare(window)
                    compare = window.analysis_compare_view
                    compare.form.presetCombo.setCurrentIndex(compare.form.presetCombo.findData(CC))
                    compare.assign(0, window.analysis_recording)
                    compare.assign(1, load_recording(other))
                    compare.form.refName.setText("Untreated")
                    compare.form.cmpName.setText("With TTX")
                    compare.run_comparison()
                    self.assertTrue(compare.groups, compare.form.summaryLabel.text())
                    groups = compare.groups
                    spikes = window.analysis_spikes
                    recording = window.analysis_recording
                    cases = {
                        "fr": ("Charger un enregistrement", "Fréquence (Hz)"),
                        "es": ("Cargar grabación", "Frecuencia (Hz)"),
                        "it": ("Carica registrazione", "Frequenza (Hz)"),
                        "el": ("Φόρτωση καταγραφής", "Συχνότητα (Hz)"),
                        "en": ("Load recording", "Rate (Hz)"),
                    }
                    for code, (load_label, rate) in cases.items():
                        with self.subTest(language=code):
                            selector = ui.Settings_Language_comboBox
                            selector.setCurrentIndex(selector.findData(code))
                            ui.Settings_Apply_pushButton.click()
                            app.processEvents()
                            self.assertEqual(ui.Spikeling_DataAnalysis_LoadData_pushButton.text(), load_label)
                            self.assertEqual(compare.form.presetCombo.currentData(), CC)
                            self.assertEqual(compare.form.sourceCombo.currentData(), STIM)
                            self.assertEqual(compare.form.metricCombo.currentData(), "Rate (Hz)")
                            self.assertEqual(compare.form.metricCombo.currentText(), rate)
                            self.assertEqual(compare.form.refName.text(), "Untreated")
                            self.assertEqual(compare.form.cmpName.text(), "With TTX")
                            self.assertEqual(compare.metric_label("Rate (Hz)", translated=False), "Rate (Hz)")
                            self.assertIs(compare.groups, groups)
                            self.assertIs(window.analysis_spikes, spikes)
                            self.assertIs(window.analysis_recording, recording)
                            self.assertIs(sta.result, sta_result)
                            self.assertTrue(sweeps.sweeps)
                            self.assertEqual(sta.form.signalCombo.currentData(), "")
                    selector = ui.Settings_Language_comboBox
                    selector.setCurrentIndex(selector.findData("fr"))
                    ui.Settings_Apply_pushButton.click()
                    compare.form.presetCombo.setCurrentIndex(compare.form.presetCombo.findData(VC))
                    self.assertEqual(compare.form.sourceCombo.currentData(), COMMAND)
                    self.assertEqual(compare.form.windowFieldLabel.text(), "Fenêtre de fin de créneau (ms)")
                finally:
                    window.close()
