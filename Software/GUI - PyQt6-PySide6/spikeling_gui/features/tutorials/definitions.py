"""Shared definitions for guided Spikeling tutorials."""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class TutorialStep:
    id: str
    title: str
    instruction: str
    target: str | None = None
    completion: str = "manual"
    hint: str = ""
    panel: str | None = None
    confirmation: str = ""
    physical_cc: bool = False


@dataclass(frozen=True)
class Tutorial:
    id: str
    title: str
    module: str
    description: str
    duration_minutes: int
    requires_hardware: bool
    page: str
    steps: tuple[TutorialStep, ...]
