"""Fail-closed validation for generated lesson payloads.

A provider failure marker must never be mistaken for a successful lesson,
even when its human-readable status text has the same shape as lesson steps.
"""
from __future__ import annotations

from typing import Any


def is_usable_generated_lesson(value: Any) -> bool:
    """Return True only for a structurally usable, non-fallback lesson payload."""
    if not isinstance(value, dict):
        return False
    if value.get("_model") == "fallback" or value.get("_reason"):
        return False
    steps = value.get("steps")
    if not isinstance(steps, list) or not 3 <= len(steps) <= 30:
        return False
    for step in steps:
        if not isinstance(step, dict):
            return False
        spoken = step.get("say")
        draw = step.get("draw")
        if not isinstance(spoken, str) or not spoken.strip():
            return False
        if not isinstance(draw, dict):
            return False
        kind = draw.get("type", "text")
        if not isinstance(kind, str) or kind not in {"text", "graph"}:
            return False
        if not isinstance(draw.get("content", ""), str):
            return False
        if kind == "graph" and (
            not isinstance(draw.get("expression"), str)
            or not draw["expression"].strip()
        ):
            return False
    return True
