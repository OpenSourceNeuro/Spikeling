"""Passive readouts: conversions, context, stale data and silent presentation."""
from types import SimpleNamespace
from unittest.mock import Mock
from spikeling_gui.features.neuron_interface.physical_readouts import (
    GROUP_BINDINGS, physical_readouts, present_physical_readouts,
)


def test_native_peripheral_values_and_no_clipping():
    owner = dict.fromkeys(("noise", "photo_gain", "syn1_gain", "syn2_gain"), "physical")
    values = dict(noise_sigma=8.25, photo_gain=-10.8, syn1_gain=21.6, syn2_gain=-25)
    assert physical_readouts(0, values, owner, gui_vc=False) == {
        "noise_binding": "σ 8.25", "photo_gain_binding": "-108.0",
        "synapse1_gain_binding": "86.4", "synapse2_gain_binding": "-100.0"}
    owner["photo_gain"] = "host"
    assert physical_readouts(0, values, owner, gui_vc=False)["photo_gain_binding"] is None
    values["noise_sigma"] = float("nan")
    assert physical_readouts(0, values, owner, gui_vc=False)["noise_binding"] is None


def test_stimulus_and_clamp_context():
    owner = dict(stimulus="built-in", stim_strength="physical", stim_frequency="physical",
                 clamp="VC", vc_hold="physical", vc_pathway="holding+input", cc_patch="physical")
    values = dict(stim_strength_analog=-92, stim_strength_digital=-92,
                  stim_period_modifier=-100, vc_hold_mV=-139.92, cc_patch_current=86.15)
    assert physical_readouts(1, values, owner, gui_vc=True) == {
        "stimulus_strength_binding": "-92", "stimulus_frequency_binding": "1000",
        "patch_clamp_binding": "-140→-110"}
    assert physical_readouts(1, values, owner, gui_vc=False)["patch_clamp_binding"] is None
    owner["vc_pathway"] = "step"
    assert physical_readouts(1, values, owner, gui_vc=True)["patch_clamp_binding"] is None
    owner["clamp"] = "CC"
    assert physical_readouts(1, values, owner, gui_vc=False)["patch_clamp_binding"] == "86.2"
    owner["stimulus"] = "custom"
    result = physical_readouts(1, values, owner, gui_vc=False)
    assert result["stimulus_strength_binding"] is result["stimulus_frequency_binding"] is None
    owner["stimulus"] = "built-in"
    assert physical_readouts(1, values, owner, gui_vc=False, custom_locked=True)["stimulus_strength_binding"] is None
    values["stim_strength_digital"] = 1
    assert physical_readouts(1, values, owner, gui_vc=False)["stimulus_strength_binding"] is None


def test_unavailable_and_presentation():
    parent = SimpleNamespace(ui=SimpleNamespace(PatchClampMode_toggleButton=Mock()))
    parent.ui.PatchClampMode_toggleButton.isChecked.return_value = False
    for name in GROUP_BINDINGS[0]:
        setattr(parent, name, Mock())
    present_physical_readouts(parent, 0, {"noise_sigma": 2.5}, {"noise": "physical"})
    parent.noise_binding.set_reported_text.assert_called_once_with("σ 2.50")
    assert len(parent.noise_binding.mock_calls) == 1
    present_physical_readouts(parent, 0, None, None)
    for name in GROUP_BINDINGS[0]:
        getattr(parent, name).set_reported_text.assert_called_with(None)


def test_slider_binding_passive_text(qt_app=None):
    from PySide6.QtWidgets import QApplication, QSlider, QLineEdit
    from spikeling_gui.widgets.sliders import SliderBinding
    app = QApplication.instance() or QApplication([])
    slider, editor = QSlider(), QLineEdit()
    slider.setRange(-100, 100)
    binding = SliderBinding(slider, editor, active=False, default_position=0,
                            disabled_text=lambda: "Knob control")
    apply, release, value = Mock(), Mock(), Mock()
    binding.applyRequested.connect(apply)
    binding.disableRequested.connect(release)
    binding.valueChanged.connect(value)
    binding.set_reported_text("-108.0")
    assert editor.text() == "-108.0" and not editor.isEnabled()
    assert binding.value == 0 and slider.value() == 0
    binding.retranslate_disabled_text()
    assert editor.text() == "-108.0"
    binding.set_reported_text(None)
    assert editor.text() == "Knob control"
    apply.assert_not_called(); release.assert_not_called(); value.assert_not_called()
    binding.set_reported_text("5.0")
    binding.set_active(True)
    assert editor.text() == "0" and editor.isEnabled()
    apply.assert_called_once_with(0)
    binding.set_reported_text("22")
    assert editor.text() == "0"
    binding.set_active(False)
    assert editor.text() == "Knob control"
    release.assert_called_once()
