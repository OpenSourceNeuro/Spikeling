"""Adopt confirmed operating settings without replaying model or clamp commands."""
import math
from .override_reconciliation import position_from_board


def stable(candidates, key, revision, value):
    """Require two consecutive identical observations within one write revision."""
    previous = candidates.pop(key, None)
    if value is None:
        return False
    signature = (revision, value)
    candidates[key] = signature
    return previous == signature


def exact_speed(step_us, ladder, minimum, maximum):
    """Never substitute a neighbouring slider rung for an external DT command."""
    return next((s for s in ladder if s.firmware_dt_us == step_us
                 and minimum <= s.index <= maximum), None)


def matching_custom(preset, values):
    """A matching current CSV is compatible, not proof of its filename/identity."""
    if not isinstance(preset, (tuple, list)) or len(preset) != 11:
        return False
    try:
        return all(math.isclose(float(preset[i]), float(values[key]),
                                rel_tol=2e-7, abs_tol=1e-8)
                   for i, key in enumerate(("a", "b", "c", "d")))
    except (KeyError, ValueError, TypeError, OverflowError):
        return False


def clamp_target(ownership, values):
    """Resolve clamp context; a finite unrepresentable host value uses position=None."""
    mode = ownership.get("clamp")
    backend = ownership.get("vc_backend")
    if mode not in ("CC", "VC") or backend not in ("active", "passive"):
        return None
    vc = mode == "VC"
    if vc and ownership.get("vc_pathway") != "holding+input":
        return None
    source = ownership.get("vc_hold" if vc else "cc_patch")
    if source not in ("host", "physical"):
        return None
    position = None
    if source == "host":
        raw = values.get("vc_hold_mV" if vc else "cc_patch_current")
        if not isinstance(raw, (int, float)) or not math.isfinite(raw):
            return None
        position = position_from_board(raw, 1)
        low, high = (-110, 30) if vc else (-100, 100)
        if position is None or not low <= position <= high:
            # Mode/ownership is valid even when the initial host holding
            # voltage inherited from Vm cannot be represented by the slider.
            position = None
    return vc, backend, source == "host", position


def reconcile_operating_state(graph, values, ownership, candidates, revision):
    """Use the same confirmed poll pairs as Phase 3F.4b, never write to serial.

    Separate candidate keys prevent a moving physical knob from delaying model
    or speed confirmation. External operating changes during recording or a
    custom protocol are unsupported and are not adopted mid-experiment.
    """
    from PySide6.QtCore import QSignalBlocker
    from spikeling_gui.speed_model import HARDWARE_SPEED_LADDER
    from .page import NEURON_PRESET_ROLE

    parent = graph.parent
    ui = parent.ui
    controller = getattr(parent, "custom_stimulus_controller", None)
    if (values is None or ownership is None or graph.record_flag
            or getattr(controller, "running", False)):
        candidates.clear()
        return False

    speed = ui.Spikeling_Speed_slider
    setting = exact_speed(values.get("step_us"), HARDWARE_SPEED_LADDER,
                          speed.minimum(), speed.maximum())
    speed_key = setting.index if setting is not None and speed.isEnabled() and not speed.isSliderDown() else None
    if stable(candidates, "speed", revision, speed_key):
        if speed.value() != setting.index:
            with QSignalBlocker(speed):
                speed.setValue(setting.index)
        ui.Spikeling_Speed_value.setText(setting.label)

    combo = ui.Spikeling_NeuronModeComboBox
    model = values.get("model_id")
    model_key = None
    index = None
    if combo.isEnabled() and not combo.view().isVisible():
        if isinstance(model, int) and 0 <= model <= 19:
            matches = [i for i in range(combo.count())
                       if type(combo.itemData(i, NEURON_PRESET_ROLE)) is int
                       and combo.itemData(i, NEURON_PRESET_ROLE) == model]
            if len(matches) == 1:
                index = matches[0]
                model_key = (model, index)
        elif model == -1:
            # Include actual parameters in confirmation, including inherited rest.
            coeffs = tuple(values.get(k) for k in ("a", "b", "c", "d", "v_rest"))
            if all(isinstance(x, (int, float)) and math.isfinite(x) for x in coeffs):
                index = (combo.currentIndex() if matching_custom(
                    combo.currentData(NEURON_PRESET_ROLE), values) else -1)
                model_key = (model, coeffs, index)
    if stable(candidates, "model", revision, model_key):
        if index != combo.currentIndex() or (index == -1 and combo.placeholderText() != "NE (-1)"):
            with QSignalBlocker(combo):
                if index == -1:
                    # No CSV identity exists on the wire. A neutral, language-
                    # independent placeholder is not a dispatchable preset.
                    combo.setPlaceholderText("NE (-1)")
                combo.setCurrentIndex(index)

    mode = ui.PatchClampMode_toggleButton
    override = ui.PatchClamp_toggleButton
    backend_combo = ui.Spikeling_PatchClamp_MembraneModel_comboBox
    binding = getattr(parent, "patch_clamp_binding", None)
    present = getattr(parent, "_present_reported_clamp_mode", None)
    target = clamp_target(ownership, values)
    if (binding is None or not callable(present) or not mode.isEnabled()
            or mode.isDown() or not override.isEnabled() or override.isDown()
            or binding.reported_state_busy() or backend_combo.view().isVisible()):
        target = None
    # Confirm context and representability, not an integer-only holding.
    # A finite fractional host target must not prevent the CC/VC transition.
    if not stable(candidates, "clamp", revision, target):
        return False
    vc, backend, active, position = target
    backend_index = backend_combo.findData("Active" if backend == "active" else "Passive")
    if backend_index < 0:
        candidates.pop("clamp", None)
        return False
    changed = mode.isChecked() != vc
    if backend_combo.currentIndex() != backend_index:
        with QSignalBlocker(backend_combo):
            backend_combo.setCurrentIndex(backend_index)
    if changed:
        # Preserve animation explicitly: blocked stateChanged cannot animate.
        with QSignalBlocker(mode):
            mode.setChecked(vc)
        mode.start_transition(int(vc))
        present(vc, send=False)
    # Adopt unsupported host targets as read-only, with correct ownership.
    # Never replay the internal integer placeholder as a firmware command.
    if active and position is None:
        raw = values["vc_hold_mV" if vc else "cc_patch_current"]
        reconciled = binding.reconcile_unrepresented_value(raw)
    elif changed or binding.has_unrepresented_reported_value:
        reconciled = binding.reconcile_reported_state(active, position)
    else:
        reconciled = False  # Ordinary updates remain with Phase 3F.4b.
    if reconciled and override.isChecked() != active:
        with QSignalBlocker(override):
            override.setChecked(active)
        override.start_transition(int(active))
    return changed
