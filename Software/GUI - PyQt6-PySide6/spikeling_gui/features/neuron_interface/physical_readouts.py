"""Convert confirmed physical controls to passive display strings only.

No Qt dependency, parameter writes, slider position changes or ownership changes.
Values outside GUI command ranges are deliberately not clipped, except the VC
holding target where both the raw target and bounded baseline are shown.
"""
import math

GROUP_BINDINGS = {
    0: ("noise_binding", "photo_gain_binding", "synapse1_gain_binding", "synapse2_gain_binding"),
    1: ("stimulus_strength_binding", "stimulus_frequency_binding", "patch_clamp_binding"),
}


def physical_readouts(group, values, ownership, *, gui_vc, custom_locked=False):
    """Return passive display text for physical controls, None for fallback."""
    result = dict.fromkeys(GROUP_BINDINGS[group])
    if values is None or ownership is None:
        return result

    def get(name):
        value = values.get(name)
        return value if isinstance(value, (int, float)) and math.isfinite(value) else None

    def gain(binding, owner, field, scale):
        value = get(field)
        if ownership.get(owner) == "physical" and value is not None:
            # GUI-equivalent command units, not a percentage of physical travel.
            result[binding] = f"{value * scale:.1f}"

    if group == 0:
        sigma = get("noise_sigma")
        if ownership.get("noise") == "physical" and sigma is not None and sigma >= 0:
            result["noise_binding"] = f"σ {sigma:.2f}"
        gain("photo_gain_binding", "photo_gain", "photo_gain", 10)
        gain("synapse1_gain_binding", "syn1_gain", "syn1_gain", 4)
        gain("synapse2_gain_binding", "syn2_gain", "syn2_gain", 4)
    else:
        if not custom_locked and ownership.get("stimulus") == "built-in":
            analog = get("stim_strength_analog")
            digital = get("stim_strength_digital")
            if (ownership.get("stim_strength") == "physical" and analog is not None
                    and digital is not None and analog == digital):
                result["stimulus_strength_binding"] = f"{analog:.0f}"
            modifier = get("stim_period_modifier")
            if ownership.get("stim_frequency") == "physical" and modifier is not None:
                period_steps = 510 + 5 * modifier
                if period_steps > 0:
                    result["stimulus_frequency_binding"] = str(round(10000 / period_steps))
        if ownership.get("clamp") == ("VC" if gui_vc else "CC"):
            if not gui_vc:
                gain("patch_clamp_binding", "cc_patch", "cc_patch_current", 1)
            elif (ownership.get("vc_hold") == "physical"
                  and ownership.get("vc_pathway") == "holding+input"):
                raw = get("vc_hold_mV")
                if raw is not None:
                    bounded = max(-110.0, min(80.0, raw))
                    result["patch_clamp_binding"] = (f"{raw:.0f}→{bounded:.0f}"
                                                     if raw != bounded else f"{raw:.1f}")
    return result


def present_physical_readouts(parent, group, values, ownership):
    """Only inactive bindings receive passive text; preserve all editable state."""
    gui_vc = parent.ui.PatchClampMode_toggleButton.isChecked()
    controller = getattr(parent, "custom_stimulus_controller", None)
    texts = physical_readouts(group, values, ownership, gui_vc=gui_vc,
                              custom_locked=bool(getattr(controller, "running", False)))
    for name, text in texts.items():
        binding = getattr(parent, name, None)
        if binding is not None:
            binding.set_reported_text(text)
