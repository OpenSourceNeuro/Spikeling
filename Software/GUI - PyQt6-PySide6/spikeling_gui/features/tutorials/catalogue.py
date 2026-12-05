"""The tutorial catalogue, in the order displayed within each module."""
from __future__ import annotations

from . import data_analysis, emulator, imaging, imaging_analysis, interface
from .definitions import Tutorial


NEURON_TUTORIALS = (*interface.TUTORIALS, *emulator.TUTORIALS, *data_analysis.TUTORIALS)
IMAGING_TUTORIALS = (*imaging.TUTORIALS, *imaging_analysis.TUTORIALS)
TUTORIALS = (*NEURON_TUTORIALS, *IMAGING_TUTORIALS)


def get_tutorial(identifier: str) -> Tutorial | None:
    return next((tutorial for tutorial in TUTORIALS if tutorial.id == identifier), None)


def validate_catalogue(tutorials: tuple[Tutorial, ...] = TUTORIALS) -> None:
    seen: set[str] = set()
    step_ids: set[str] = set()
    kinds = {"manual", "board_connected", "board_disconnected", "emulator_running", "recording_loaded",
             "cc_ready", "spike_seen", "recording_saved", "imaging_receiving", "imaging_recording_loaded"}
    for tutorial in tutorials:
        if not tutorial.id or tutorial.id in seen:
            raise ValueError(f"Duplicate/empty tutorial ID: {tutorial.id!r}")
        seen.add(tutorial.id)
        if not tutorial.steps or not tutorial.page:
            raise ValueError(f"Incomplete tutorial: {tutorial.id}")
        for step in tutorial.steps:
            if not step.id or step.id in step_ids:
                raise ValueError(f"Duplicate/empty tutorial step: {step.id!r}")
            if step.completion not in kinds:
                raise ValueError(f"Unknown completion type: {step.completion}")
            if step.physical_cc and not tutorial.requires_hardware:
                raise ValueError(f"Physical CC requires a board: {step.id}")
            step_ids.add(step.id)


validate_catalogue()
