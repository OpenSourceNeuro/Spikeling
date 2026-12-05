"""Shared sample grid, input validation and preview for custom stimuli."""

from dataclasses import dataclass
from decimal import Decimal, DecimalException

import numpy as np
import pandas as pd
from PySide6.QtCore import QCoreApplication
from PySide6.QtWidgets import QFileDialog

from spikeling_gui.appearance.dialogs import show_popup
from spikeling_gui.appearance.theme_manager import theme_manager
from spikeling_gui.stimulus_schedule import VOLTAGE_RANGE
from spikeling_gui.paths import data_directory, save_dialog_directory


STEP_MS = 0.1
MAX_SAMPLES = 6_000_000
MAX_PREVIEW_TRANSITIONS = 100_000


@dataclass(frozen=True)
class Preview:
    duration: float
    until: float | None
    has_step_onsets: bool


def tr(source, **values):
    text = QCoreApplication.translate("StimulusGenerator", source)
    return text.format(**values) if values else text


def read_integer(editor, scale, label, limit):
    try:
        value = Decimal(editor.text().strip().replace(",", ".")) * scale
    except DecimalException as error:
        raise ValueError(tr("Enter a valid value for {field}.", field=label)) from error
    if not value.is_finite() or abs(value) > limit or value != value.to_integral_value():
        raise ValueError(tr("Enter a valid value for {field} within the supported range.", field=label))
    return int(value)


def read_duration(editor, label):
    field = tr(label)
    duration = read_integer(editor, 10, tr("{field} in multiples of 0.1 ms", field=field), MAX_SAMPLES)
    if duration < 0:
        raise ValueError(tr("{field} must be zero or greater.", field=field))
    return duration


def read_pre_stimulus(ui):
    duration = read_duration(ui.StimulusGenerator_PreDuration_edit, "pre-stimulus duration")
    level = read_integer(ui.StimulusGenerator_PreLevel_edit, 1, tr("pre-stimulus level in whole percent"), 100)
    return duration, level


def check_cycle_size(sample_count):
    if not 1 <= sample_count <= MAX_SAMPLES:
        raise ValueError(tr("One loop must last between 0.1 ms and 600 seconds."))


def stimulus_frame(samples):
    trigger = np.zeros(len(samples), dtype=np.int8)
    trigger[0] = 1
    return pd.DataFrame({"Stim": samples, "Trigger": trigger})


def refresh_plot_text(window, *, voltage):
    plot = window.ui.StimulusGenerator_Oscilloscope_widget
    plot.setLabel("left", tr("Command voltage") if voltage else tr("Stimulus"), units="mV" if voltage else "%")
    plot.setLabel("bottom", tr("Model time"), units="ms")
    preview = getattr(window, "_stimulus_preview", None)
    captions = []
    if preview is not None:
        captions.append(tr("{duration:g} ms per loop", duration=preview.duration))
        if preview.until is not None:
            captions.append(tr("Preview of first {duration:g} ms", duration=preview.until))
        if preview.has_step_onsets:
            captions.append(tr("Dots mark step onsets"))
    plot.setTitle(" · ".join(captions))


def draw_cycle(window, samples, onsets=None, *, voltage=False):
    plot = window.ui.StimulusGenerator_Oscilloscope_widget
    plot.clear()
    theme_manager.set_plot_background_role(plot, "panel_background")
    transitions = np.r_[0, np.flatnonzero(np.diff(samples)) + 1, len(samples)]
    time = transitions[:MAX_PREVIEW_TRANSITIONS + 1] * STEP_MS
    theme_manager.themed_plot(plot, time, samples[transitions[:len(time) - 1]],
                              "neuron_stimulus", stepMode="center")
    if onsets is not None:
        theme_manager.themed_plot(plot, onsets * STEP_MS, samples[onsets],
                                  "text_primary", symbol="o", symbol_size=5)
    window._stimulus_preview = Preview(
        len(samples) * STEP_MS, time[-1] if len(time) < len(transitions) else None, onsets is not None,
    )
    refresh_plot_text(window, voltage=voltage)
    plot.setXRange(0, time[-1], padding=0.02)
    plot.setYRange(*(VOLTAGE_RANGE if voltage else (-100, 100)), padding=0.04)
    theme_manager.style_traces()


def save_cycle(window, build_frame):
    path, _ = QFileDialog.getSaveFileName(
        window, tr("Save stimulus"), save_dialog_directory(data_directory("Stimuli")), tr("CSV files (*.csv)"),
    )
    if not path:
        return False
    if not path.lower().endswith(".csv"):
        path += ".csv"
    try:
        build_frame().to_csv(path, index=False)
    except (OSError, ValueError) as error:
        show_popup(window, tr("Cannot save stimulus"), str(error))
        return False
    return True
