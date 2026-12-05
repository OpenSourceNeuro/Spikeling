"""Ownership reconciliation guards and genuinely silent Qt updates."""
from types import SimpleNamespace
from unittest.mock import Mock
from spikeling_gui.features.neuron_interface.override_reconciliation import (
    position_from_board, reconcile_group,
)


def test_native_command_resolution():
    assert position_from_board(0.9950001, 1000) == 995
    assert position_from_board(0.00125, 100000) == 125
    assert position_from_board(-2.75, 4) == -11
    assert position_from_board(-100, -1) == 100
    assert position_from_board(1.23, 4) is None
    assert position_from_board(float("nan"), 1) is None


def parent_fixture():
    toggle = Mock(); toggle.isEnabled.return_value = True
    toggle.isDown.return_value = False; toggle.isChecked.return_value = True
    ui = SimpleNamespace(PhotoGain_toggleButton=toggle, PatchClampMode_toggleButton=Mock())
    ui.PatchClampMode_toggleButton.isChecked.return_value = False
    binding = Mock(); binding.reported_state_busy.return_value = False
    binding.slider.minimum.return_value = -100; binding.slider.maximum.return_value = 100
    binding.reconcile_reported_state.return_value = True
    return SimpleNamespace(ui=ui, photo_gain_binding=binding), binding


def test_two_matches_and_command_revision():
    parent, binding = parent_fixture(); candidates = {}
    values, ownership = {"photo_gain": 4.2}, {"photo_gain": "host"}
    def apply(revision):
        reconcile_group(parent, 0, values, ownership, candidates, revision)
    apply(1); apply(2)
    binding.reconcile_reported_state.assert_not_called()
    apply(2)
    binding.reconcile_reported_state.assert_called_once_with(True, 42)
    binding.reconcile_reported_state.reset_mock()
    binding.reported_state_busy.return_value = True
    apply(2)
    binding.reported_state_busy.return_value = False
    apply(2)
    binding.reconcile_reported_state.assert_not_called()
    apply(2)
    binding.reconcile_reported_state.assert_called_once_with(True, 42)


def test_unsupported_values_and_playback():
    parent, binding = parent_fixture(); candidates = {}
    for value in (10.8, 1.234, float("nan")):
        for _ in range(2):
            reconcile_group(parent, 0, {"photo_gain": value}, {"photo_gain": "host"}, candidates, 1)
    parent.custom_stimulus_controller = SimpleNamespace(running=True)
    for _ in range(2):
        reconcile_group(parent, 0, {"photo_gain": 4.2}, {"photo_gain": "host"}, candidates, 1)
    binding.reconcile_reported_state.assert_not_called()


def test_silent_binding_and_animated_toggle():
    from PySide6.QtWidgets import QApplication, QSlider, QLineEdit
    from spikeling_gui.widgets.sliders import SliderBinding
    from spikeling_gui.widgets.toggle_buttons import PyToggle
    app = QApplication.instance() or QApplication([])
    slider, editor, toggle = QSlider(), QLineEdit(), PyToggle()
    slider.setRange(-100, 100)
    binding = SliderBinding(slider, editor, active=False, default_position=0)
    toggle.toggled.connect(binding.set_active)
    apply, release, remembered = Mock(), Mock(), Mock()
    binding.applyRequested.connect(apply); binding.disableRequested.connect(release)
    binding.valueChanged.connect(remembered)
    ui = SimpleNamespace(PhotoGain_toggleButton=toggle, PatchClampMode_toggleButton=PyToggle())
    parent = SimpleNamespace(ui=ui, photo_gain_binding=binding)
    candidates = {}
    for _ in range(2):
        reconcile_group(parent, 0, {"photo_gain": 4.2}, {"photo_gain": "host"}, candidates, 1)
    assert toggle.isChecked() and binding.active and binding.value == 42
    assert slider.value() == 42 and editor.text() == "42" and editor.isEnabled()
    remembered.assert_called_once_with(42)
    for _ in range(2):
        reconcile_group(parent, 0, {"photo_gain": 2.1}, {"photo_gain": "physical"}, candidates, 2)
    assert not toggle.isChecked() and not binding.active and binding.value == 0
    assert not slider.isEnabled() and not editor.isEnabled()
    apply.assert_not_called(); release.assert_not_called()
