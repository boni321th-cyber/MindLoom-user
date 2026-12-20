"""Fail-closed validation for generated lesson payloads.

A lesson is usable only when every spoken step has meaningful, bounded board
content. This keeps narration and the visible teaching surface in sync.
"""
from __future__ import annotations

from typing import Any

_MAX_BOARD_LINES = 4
_MAX_BOARD_LINE_CHARS = 240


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
        content = draw.get("content")
        if not isinstance(content, str) or not content.strip():
            return False
        lines = [line.strip() for line in content.splitlines() if line.strip()]
        if (not lines or len(lines) > _MAX_BOARD_LINES
                or any(len(line) > _MAX_BOARD_LINE_CHARS for line in lines)):
            return False
        if kind == "graph" and (
            not isinstance(draw.get("expression"), str)
            or not draw["expression"].strip()
        ):
            return False
    return True
