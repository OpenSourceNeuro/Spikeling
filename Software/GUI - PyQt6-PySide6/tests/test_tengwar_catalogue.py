from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch
import subprocess
import xml.etree.ElementTree as ET

from PySide6.QtCore import QSettings
from PySide6.QtGui import QFont, QTextLayout
from PySide6.QtWidgets import QApplication

from spikeling_gui import preferences
from spikeling_gui.appearance.theme_manager import theme_manager
from spikeling_gui.features.settings import page as settings_page
from spikeling_gui.main_window import MainWindow
from tools import tengwar_catalogue


# Font specimen from the mock-up. This is a shaping fixture only.
SPECIMEN = "\ue01a\ue040 \ue010\ue027\ue040\ue007"


class TengwarCatalogueTest(TestCase):
    def test_text_round_trip_preserves_html_units_and_arguments(self):
        source = '<p>Elapsed {duration:g} ms<br/>Vm %1 mV</p>'
        plan = tengwar_catalogue.transcription_plan([("Test", source, "note")])
        self.assertEqual(plan["lines"], ["Elapsed"])
        with self.assertRaisesRegex(ValueError, "Alcarin"):
            tengwar_catalogue.validate_output(plan["lines"], ["English"])
        with self.assertRaisesRegex(ValueError, "Expected 1 lines"):
            tengwar_catalogue.validate_output(plan["lines"], [])
        with TemporaryDirectory() as directory:
            path = Path(directory) / "test.ts"
            rendered = tengwar_catalogue.validate_output(plan["lines"], [SPECIMEN])
            tengwar_catalogue.write_ts(plan, rendered, path)
            message = ET.parse(path).find(".//message")
            self.assertEqual(message.findtext("source"), source)
            self.assertEqual(message.findtext("comment"), "note")
            self.assertEqual(message.findtext("translation"), source.replace("Elapsed", SPECIMEN))

    def test_tecendil_spacing_and_scientific_notation(self):
        sources = ["< low < high <", "Shaded band: pointwise 95% range", "S 2.0"]
        angle = "< \ue022\ue04a\ue017 < \ue028\ue044\ue007\ue00a <"
        lines = [angle, "", SPECIMEN + " \ue07b\ue07d\ue077% " + SPECIMEN, "",
                 SPECIMEN + " \ue072 \ue061\ue070"]
        output = tengwar_catalogue.validate_output(sources, lines)
        self.assertEqual(output, [angle, SPECIMEN + " 95% " + SPECIMEN, SPECIMEN + " 2.0"])
        with self.assertRaisesRegex(ValueError, "Numerals do not match"):
            tengwar_catalogue.validate_output([sources[1]], [SPECIMEN + " \ue071"])

        head = '<head><style>p, li { white-space: pre-wrap; }</style></head>'
        plan = tengwar_catalogue.transcription_plan([("Test", head + "<p>Example</p>", "")])
        self.assertEqual(plan["lines"], ["Example"])
        self.assertIn(head, plan["messages"][0][3])

    def test_settings_require_catalogue_and_apply_local_font(self):
        app = QApplication.instance() or QApplication([])
        with TemporaryDirectory() as directory:
            folder = Path(directory)
            settings = QSettings(str(folder / "prefs.ini"), QSettings.Format.IniFormat)
            settings.setValue(preferences.LANGUAGE_KEY, "en")
            qm = folder / "spikeling_tengwar.qm"
            original_path = preferences.translation_path
            prior = QFont.substitutes("Segoe UI")
            with (
                patch.object(settings_page, "preference_store", return_value=settings),
                patch.object(theme_manager, "apply_and_save"),
                patch.object(preferences, "translation_path",
                             side_effect=lambda code: qm if code == "tengwar" else original_path(code)),
            ):
                preferences.initialise_language(app, settings)
                window = MainWindow()
                try:
                    ui = window.ui
                    combo = ui.Settings_Language_comboBox
                    item = combo.findData("tengwar")
                    self.assertGreaterEqual(item, 0)
                    self.assertFalse(combo.itemIcon(item).isNull())
                    self.assertFalse(combo.model().item(item).isEnabled())

                    ts = qm.with_suffix(".ts")
                    plan = tengwar_catalogue.transcription_plan([("SpikelingShell", "Settings", "")])
                    tengwar_catalogue.write_ts(plan, [SPECIMEN], ts)
                    lrelease = tengwar_catalogue.lrelease_path()
                    if lrelease is None:
                        lrelease = str(tengwar_catalogue.GUI_DIR / ".venv/Scripts/pyside6-lrelease.exe")
                    subprocess.run([lrelease, str(ts), "-qm", str(qm)], check=True, capture_output=True)
                    window.settings_page.retranslate()
                    self.assertTrue(combo.model().item(item).isEnabled())
                    combo.setCurrentIndex(item)
                    ui.Settings_Apply_pushButton.click()
                    app.processEvents()
                    self.assertEqual(settings.value(preferences.LANGUAGE_KEY), "tengwar")
                    self.assertEqual(ui.SettingsMenu_pushButton.text(), SPECIMEN)

                    layout = QTextLayout(SPECIMEN + " 12 mV", QFont("Segoe UI", 11))
                    layout.beginLayout()
                    line = layout.createLine()
                    line.setLineWidth(1000)
                    layout.endLayout()
                    runs = layout.glyphRuns()
                    self.assertIn("alcarin tengwar", {r.rawFont().familyName().casefold() for r in runs})
                    self.assertTrue(all(all(index > 0 for index in r.glyphIndexes()) for r in runs))

                    combo.setCurrentIndex(combo.findData("en"))
                    ui.Settings_Apply_pushButton.click()
                    app.processEvents()
                    self.assertEqual(ui.SettingsMenu_pushButton.text(), "Settings")
                    self.assertEqual(QFont.substitutes("Segoe UI"), prior)
                finally:
                    window.close()
                    settings.setValue(preferences.LANGUAGE_KEY, "en")
                    preferences.initialise_language(app, settings)
