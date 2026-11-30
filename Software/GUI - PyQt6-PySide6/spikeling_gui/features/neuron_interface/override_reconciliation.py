"""Reconcile only representable, stable board overrides, never send commands."""
import math

# (binding, toggle, owner, native value, conversion to GUI slider position)
FIELDS = {
    0: (
        ("noise_binding", "Noise_toggleButton", "noise", "noise_gui_amp", 1),
        ("photo_gain_binding", "PhotoGain_toggleButton", "photo_gain", "photo_gain", 10),
        ("photo_decay_binding", "PhotoDecay_toggleButton", "photo_decay", "photo_decay", 100000),
        ("photo_recovery_binding", "PhotoRecovery_toggleButton", "photo_recovery", "photo_recovery", 1000),
        ("synapse1_gain_binding", "Synapse1_Gain_toggleButton", "syn1_gain", "syn1_gain", 4),
        ("synapse1_decay_binding", "Synapse1Decay_toggleButton", "syn1_decay", "syn1_decay", 1000),
        ("synapse2_gain_binding", "Synapse2_Gain_toggleButton", "syn2_gain", "syn2_gain", 4),
        ("synapse2_decay_binding", "Synapse2Decay_toggleButton", "syn2_decay", "syn2_decay", 1000),
    ),
    1: (
        ("stimulus_strength_binding", "StimStr_toggleButton", "stim_strength", "stim_strength_analog", 1),
        ("stimulus_frequency_binding", "StimFre_toggleButton", "stim_frequency", "stim_period_modifier", -1),
        ("patch_clamp_binding", "PatchClamp_toggleButton", "cc_patch", "cc_patch_current", 1),
    ),
}


def position_from_board(value, scale):
    """Accept only representable integer commands (tolerate float32 roundoff)."""
    if not isinstance(value, (int, float)) or not math.isfinite(value):
        return None
    raw = value * scale
    if not math.isfinite(raw):
        return None
    position = round(raw)
    return position if abs(raw - position) <= 0.001 else None


def reconcile_group(parent, group, values, ownership, candidates, revision, *, noise_amplitude_known=False):
    """Require two consecutive equivalent observations and no local edit.

    Candidates are per-binding, include context and command revision, and are
    discarded on missing data or unavailable controls. Never quantise an
    unsupported host command into a different command that could be replayed.
    """
    controller = getattr(parent, "custom_stimulus_controller", None)
    running = bool(getattr(controller, "running", False))
    gui_vc = parent.ui.PatchClampMode_toggleButton.isChecked()
    for name, toggle_name, owner, field, scale in FIELDS[group]:
        previous = candidates.pop(name, None)
        if values is None or ownership is None or running:
            continue
        binding = getattr(parent, name, None)
        toggle = getattr(parent.ui, toggle_name, None)
        if binding is None or toggle is None or not toggle.isEnabled() or toggle.isDown():
            continue
        if binding.reported_state_busy():
            continue
        if name.startswith("stimulus_") and ownership.get("stimulus") != "built-in":
            continue
        if name == "patch_clamp_binding":
            if ownership.get("clamp") != ("VC" if gui_vc else "CC"):
                continue
            if gui_vc:
                if ownership.get("vc_pathway") != "holding+input":
                    continue
                owner, field = "vc_hold", "vc_hold_mV"
        source = ownership.get(owner)
        if source not in ("host", "physical", "default"):
            continue
        active = source == "host"
        position = None
        if active:
            if name == "noise_binding" and not noise_amplitude_known:
                continue
            if name == "stimulus_strength_binding" and (
                    values.get("stim_strength_analog") != values.get("stim_strength_digital")):
                continue
            position = position_from_board(values.get(field), scale)
            if position is None or not binding.slider.minimum() <= position <= binding.slider.maximum():
                continue
        signature = (revision, owner, source, position)
        candidates[name] = signature
        if previous != signature:
            continue
        # Apply the board state via a dedicated silent binding API. The toggle
        # remains blocked while updating, with its visual transition explicit.
        if binding.reconcile_reported_state(active, position):
            if toggle.isChecked() != active:
                from PySide6.QtCore import QSignalBlocker
                with QSignalBlocker(toggle):
                    toggle.setChecked(active)
                toggle.start_transition(int(active))
