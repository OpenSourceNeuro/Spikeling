"""Operating reconciliation: exact settings, custom identity and silent Qt UI."""
from types import SimpleNamespace
from unittest.mock import Mock
from spikeling_gui.features.neuron_interface.operating_reconciliation import (
    stable, exact_speed, matching_custom, clamp_target, reconcile_operating_state,
)


def test_stable_observations_and_revision():
    c = {}
    assert not stable(c, "model", 1, 0)
    assert not stable(c, "model", 2, 0)
    assert stable(c, "model", 2, 0)
    assert not stable(c, "model", 2, None)
    assert not stable(c, "model", 2, 0)


def test_speed_and_custom_identity():
    ladder = [SimpleNamespace(index=0, firmware_dt_us=2000),
              SimpleNamespace(index=1, firmware_dt_us=500)]
    assert exact_speed(500, ladder, 0, 1) is ladder[1]
    assert exact_speed(750, ladder, 0, 1) is None
    assert exact_speed(500, ladder, 0, 0) is None
    preset = (0.02, 0.2, -65, 6, 0, 0, 0, 0, 0, 0, 0)
    values = dict(a=0.01999999955, b=0.200000003, c=-65, d=6)
    assert matching_custom(preset, values)
    assert not matching_custom(preset, dict(values, d=2))
    assert not matching_custom(0, values)


def test_clamp_target():
    owner = dict(clamp="VC", vc_backend="active", vc_pathway="holding+input", vc_hold="physical")
    assert clamp_target(owner, {"vc_hold_mV": -139.9}) == (True, "active", False, None)
    assert clamp_target(dict(owner, vc_hold="host"), {"vc_hold_mV": -29}) == (True, "active", True, -29)
    assert clamp_target(dict(owner, vc_hold="host"), {"vc_hold_mV": -139.9}) == (True, "active", True, None)
    assert clamp_target(dict(owner, vc_hold="host"), {"vc_hold_mV": -63.625}) == (True, "active", True, None)
    assert clamp_target(dict(owner, vc_hold="host"), {"vc_hold_mV": float("nan")}) is None
    assert clamp_target(dict(owner, vc_pathway="direct"), {}) is None
    assert clamp_target(dict(owner, vc_pathway="step"), {}) is None
    assert clamp_target(dict(owner, clamp="CC", cc_patch="host"), {"cc_patch_current": 16}) == (False, "active", True, 16)


def test_silent_qt_reconciliation():
    from PySide6.QtWidgets import QApplication, QSlider, QComboBox, QLabel, QLineEdit
    from spikeling_gui.widgets.toggle_buttons import PyToggle
    from spikeling_gui.widgets.sliders import SliderBinding
    from spikeling_gui.features.neuron_interface.page import NEURON_PRESET_ROLE
    from spikeling_gui.speed_model import HARDWARE_SPEED_LADDER
    app = QApplication.instance() or QApplication([])
    speed, combo, backend = QSlider(), QComboBox(), QComboBox()
    speed.setRange(0, len(HARDWARE_SPEED_LADDER)-1)
    for i in range(20):
        combo.addItem(str(i)); combo.setItemData(i, i, NEURON_PRESET_ROLE)
    backend.addItem("Active", "Active"); backend.addItem("Passive", "Passive")
    mode, override = PyToggle(), PyToggle()
    patch_slider, editor = QSlider(), QLineEdit()
    patch_slider.setRange(-100, 100)
    binding = SliderBinding(patch_slider, editor, active=False, default_position=0)
    ui = SimpleNamespace(Spikeling_Speed_slider=speed, Spikeling_Speed_value=QLabel(),
                         Spikeling_NeuronModeComboBox=combo, PatchClampMode_toggleButton=mode,
                         PatchClamp_toggleButton=override, Spikeling_PatchClamp_MembraneModel_comboBox=backend)
    def present(vc, *, send):
        assert not send
        binding.reconfigure(minimum=-110 if vc else -100, maximum=30 if vc else 100,
                            default_position=-70 if vc else 0)
    parent = SimpleNamespace(ui=ui, patch_clamp_binding=binding, _present_reported_clamp_mode=present)
    graph = SimpleNamespace(parent=parent, record_flag=False)
    echo = Mock()
    for signal in (speed.valueChanged, combo.currentIndexChanged, backend.currentIndexChanged,
                   mode.toggled, override.toggled, binding.applyRequested, binding.disableRequested):
        signal.connect(echo)
    values = dict(step_us=HARDWARE_SPEED_LADDER[-1].firmware_dt_us, model_id=2, vc_hold_mV=-29)
    ownership = dict(clamp="VC", vc_backend="passive", vc_pathway="holding+input", vc_hold="host")
    c = {}
    assert not reconcile_operating_state(graph, values, ownership, c, 1)
    assert reconcile_operating_state(graph, values, ownership, c, 1)
    assert speed.value() == HARDWARE_SPEED_LADDER[-1].index and combo.currentIndex() == 2
    assert backend.currentData() == "Passive" and mode.isChecked() and override.isChecked()
    assert binding.active and binding.value == -29 and patch_slider.maximum() == 30
    echo.assert_not_called()
    graph.record_flag = True
    for _ in range(2):
        reconcile_operating_state(graph, dict(values, model_id=0), ownership, c, 2)
    assert combo.currentIndex() == 2 and not c
    graph.record_flag = False
    custom = dict(values, model_id=-1, a=.02, b=.2, c=-55, d=2, v_rest=-70)
    for _ in range(2):
        reconcile_operating_state(graph, custom, ownership, c, 2)
    assert combo.currentIndex() == -1 and combo.currentData(NEURON_PRESET_ROLE) is None
    echo.assert_not_called()


def test_fractional_host_clamp_entry_and_recovery():
    from PySide6.QtWidgets import QApplication, QSlider, QComboBox, QLabel, QLineEdit
    from spikeling_gui.widgets.toggle_buttons import PyToggle
    from spikeling_gui.widgets.sliders import SliderBinding
    from spikeling_gui.speed_model import HARDWARE_SPEED_LADDER
    app = QApplication.instance() or QApplication([])
    speed, combo, backend = QSlider(), QComboBox(), QComboBox()
    speed.setRange(0, len(HARDWARE_SPEED_LADDER)-1)
    backend.addItem("Active", "Active"); backend.addItem("Passive", "Passive")
    mode, override = PyToggle(), PyToggle()
    override.setChecked(True)
    patch_slider, editor = QSlider(), QLineEdit()
    patch_slider.setRange(-100, 100)
    binding = SliderBinding(patch_slider, editor, active=True, default_position=0)
    binding.set_value(16, send=False)
    ui = SimpleNamespace(Spikeling_Speed_slider=speed, Spikeling_Speed_value=QLabel(),
                         Spikeling_NeuronModeComboBox=combo, PatchClampMode_toggleButton=mode,
                         PatchClamp_toggleButton=override, Spikeling_PatchClamp_MembraneModel_comboBox=backend)
    def present(vc, *, send):
        assert not send
        binding.reconfigure(minimum=-110 if vc else -100, maximum=30 if vc else 100,
                            default_position=-70 if vc else 0)
    parent = SimpleNamespace(ui=ui, patch_clamp_binding=binding, _present_reported_clamp_mode=present)
    graph = SimpleNamespace(parent=parent, record_flag=False)
    echo = Mock()
    for signal in (speed.valueChanged, combo.currentIndexChanged, backend.currentIndexChanged,
                   mode.toggled, override.toggled, binding.applyRequested, binding.disableRequested):
        signal.connect(echo)
    values = dict(step_us=2000, model_id=0, vc_hold_mV=-63.625)
    owner = dict(clamp="VC", vc_backend="passive", vc_pathway="holding+input", vc_hold="host")
    c = {}
    assert not reconcile_operating_state(graph, values, owner, c, 1)
    assert reconcile_operating_state(graph, values, owner, c, 1)
    assert mode.isChecked() and override.isChecked() and binding.active
    assert patch_slider.minimum() == -110 and patch_slider.maximum() == 30
    assert not patch_slider.isEnabled() and not editor.isEnabled()
    assert float(editor.text()) == -63.625
    assert binding.has_unrepresented_reported_value
    binding.apply_current()
    echo.assert_not_called()
    # Confirmed representable command restores editing even if it equals
    # the internal slider placeholder (-70), without sending any command.
    for _ in range(2):
        reconcile_operating_state(graph, dict(values, vc_hold_mV=-70), owner, c, 2)
    assert not binding.has_unrepresented_reported_value
    assert patch_slider.isEnabled() and editor.isEnabled() and binding.value == -70
    echo.assert_not_called()
    # Another unsupported host value can be released by the user.
    for _ in range(2):
        reconcile_operating_state(graph, dict(values, vc_hold_mV=-63.625), owner, c, 3)
    assert binding.has_unrepresented_reported_value
    binding.set_active(False)
    assert not binding.has_unrepresented_reported_value and not binding.active
    assert not patch_slider.isEnabled() and not editor.isEnabled()
    echo.assert_called_once_with()
    echo.reset_mock()
    binding.set_active(True)
    echo.assert_called_once_with(-70)
    assert patch_slider.isEnabled() and editor.isEnabled()
    # On a mode change, clear the temporary read-only state and apply the
    # retained exact CC command through silent reconciliation.
    for _ in range(2):
        reconcile_operating_state(graph, values, owner, c, 4)
    echo.reset_mock()
    cc = dict(owner, clamp="CC", cc_patch="host")
    for _ in range(2):
        reconcile_operating_state(graph, dict(values, cc_patch_current=16), cc, c, 5)
    assert not mode.isChecked() and binding.value == 16
    assert not binding.has_unrepresented_reported_value and patch_slider.isEnabled()
    echo.assert_not_called()
