"""Active VC entry default without overriding a reported board backend."""
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import Mock, patch

from PySide6.QtCore import QSettings, QSignalBlocker
from PySide6.QtWidgets import QApplication


def test_active_vc_default_and_passive_selection():
    from spikeling_gui.appearance.theme_manager import theme_manager
    from spikeling_gui.features.neuron_interface import page
    from spikeling_gui.features.settings import page as settings_page
    from spikeling_gui.main_window import MainWindow
    from spikeling_gui.preferences import initialise_language

    app = QApplication.instance() or QApplication([])
    with TemporaryDirectory() as folder:
        settings = QSettings(str(Path(folder) / "preferences.ini"), QSettings.Format.IniFormat)
        port = SimpleNamespace(is_open=True, write=Mock(return_value=True))
        with (patch.object(settings_page, "preference_store", return_value=settings),
              patch.object(theme_manager, "apply_and_save")):
            initialise_language(app, settings)
            window = MainWindow()
            try:
                ui = window.ui
                mode = ui.PatchClampMode_toggleButton
                backend = ui.Spikeling_PatchClamp_MembraneModel_comboBox
                assert backend.currentData() == "Active"
                mode.setChecked(False)
                ui.PatchClamp_toggleButton.setChecked(False)
                with patch.object(page, "serial_port", port):
                    # Board telemetry in CC may have selected Passive silently.
                    with QSignalBlocker(backend):
                        backend.setCurrentIndex(backend.findData("Passive"))
                    mode.setChecked(True)
                    assert backend.currentData() == "Active"
                    assert [c.args[0] for c in port.write.call_args_list] == [
                        "VCM 1\n", "VCA 1\n", "PC0\n"]

                    port.write.reset_mock()
                    backend.setCurrentIndex(backend.findData("Passive"))
                    assert backend.currentData() == "Passive"
                    assert [c.args[0] for c in port.write.call_args_list] == [
                        "VCM 1\n", "VCA 0\n", "PC0\n"]
                    mode.setChecked(False)
                    port.write.reset_mock()
                    mode.setChecked(True)
                    assert backend.currentData() == "Active"
                    assert [c.args[0] for c in port.write.call_args_list] == [
                        "VCM 1\n", "VCA 1\n", "PC0\n"]

                    # Mirror the blocked widgets + presentation callback used
                    # by reconcile_operating_state for externally entered VC.
                    mode.setChecked(False)
                    port.write.reset_mock()
                    with QSignalBlocker(mode), QSignalBlocker(backend):
                        mode.setChecked(True)
                        backend.setCurrentIndex(backend.findData("Passive"))
                    window._present_reported_clamp_mode(True, send=False)
                    assert backend.currentData() == "Passive"
                    port.write.assert_not_called()

                # The local emulator follows the same manual-entry default.
                controls = window.emulator_controls
                emode = ui.Emulator_PatchClampMode_toggleButton
                ebackend = ui.Emulator_PatchClamp_MembraneModel_comboBox
                assert controls.active_membrane
                emode.setChecked(False)
                with QSignalBlocker(ebackend):
                    ebackend.setCurrentIndex(ebackend.findData(False))
                revision = controls.membrane_revision
                emode.setChecked(True)
                assert controls.active_membrane
                assert controls.membrane_revision == revision + 1
                ebackend.setCurrentIndex(ebackend.findData(False))
                assert not controls.active_membrane
                emode.setChecked(False)
                emode.setChecked(True)
                assert controls.active_membrane
            finally:
                window.close()
                settings.clear()
                initialise_language(app, settings)
