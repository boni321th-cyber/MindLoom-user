"""Shared process-local admission primitives for executable MindLoom capabilities.

This module bounds JSON structures and concurrent execution. It does not provide
hard CPU/RAM isolation or kill synchronous handlers that exceed a deadline.
"""
from __future__ import annotations

from dataclasses import dataclass
import json
from math import isfinite
from threading import BoundedSemaphore
from typing import Any


@dataclass(frozen=True)
class CapabilityResourceProfile:
    """Conservative per-capability JSON and concurrency admission limits."""

    max_input_bytes: int = 65_536
    max_input_nodes: int = 16_384
    max_input_depth: int = 16
    max_input_string_chars: int = 16_000
    max_output_bytes: int = 262_144
    max_output_nodes: int = 32_768
    max_output_depth: int = 20
    max_output_string_chars: int = 65_536
    max_concurrency: int = 2
    admission_wait_seconds: float = 0.05

    def __post_init__(self) -> None:
        integer_fields = (
            "max_input_bytes", "max_input_nodes", "max_input_depth",
            "max_input_string_chars", "max_output_bytes", "max_output_nodes",
            "max_output_depth", "max_output_string_chars", "max_concurrency",
        )
        for field_name in integer_fields:
            value = getattr(self, field_name)
            if isinstance(value, bool) or not isinstance(value, int) or value < 1:
                raise ValueError(f"{field_name} must be a positive integer.")
        wait = self.admission_wait_seconds
        if isinstance(wait, bool) or not isinstance(wait, (int, float)) or not isfinite(wait) or wait < 0 or wait > 5:
            raise ValueError("admission_wait_seconds must be between 0 and 5 seconds.")


# Shared by subject engines and callable EngineRegistry entries in this process.
GLOBAL_CAPABILITY_SEMAPHORE = BoundedSemaphore(6)


def json_resource_error(
    value: Any, *, max_bytes: int, max_nodes: int, max_depth: int, max_string_chars: int
) -> str | None:
    """Bound structure before serialization, then verify the exact JSON byte size."""
    stack: list[tuple[Any, int]] = [(value, 0)]
    node_count = 0
    estimated_bytes = 0

    while stack:
        current, depth = stack.pop()
        node_count += 1
        if node_count > max_nodes:
            return "payload_node_limit_exceeded"
        if depth > max_depth:
            return "payload_nesting_exceeds_limit"

        if isinstance(current, str):
            if len(current) > max_string_chars:
                return "payload_string_limit_exceeded"
            try:
                encoded_length = len(current.encode("utf-8"))
            except UnicodeError:
                return "payload_not_json_compatible"
            estimated_bytes += encoded_length + 2
            estimated_bytes += sum(1 for char in current if char in ('"', "\\"))
            estimated_bytes += 5 * sum(1 for char in current if ord(char) < 0x20)
        elif isinstance(current, dict):
            if node_count + len(stack) + len(current) > max_nodes:
                return "payload_node_limit_exceeded"
            estimated_bytes += 2 + max(0, len(current) - 1)
            for key, item in current.items():
                if not isinstance(key, str):
                    return "payload_not_json_compatible"
                if len(key) > max_string_chars:
                    return "payload_string_limit_exceeded"
                try:
                    encoded_key_length = len(key.encode("utf-8"))
                except UnicodeError:
                    return "payload_not_json_compatible"
                estimated_bytes += encoded_key_length + 3
                estimated_bytes += sum(1 for char in key if char in ('"', "\\"))
                estimated_bytes += 5 * sum(1 for char in key if ord(char) < 0x20)
                stack.append((item, depth + 1))
        elif isinstance(current, list):
            if node_count + len(stack) + len(current) > max_nodes:
                return "payload_node_limit_exceeded"
            estimated_bytes += 2 + max(0, len(current) - 1)
            stack.extend((item, depth + 1) for item in current)
        elif current is None:
            estimated_bytes += 4
        elif isinstance(current, bool):
            estimated_bytes += 5
        elif isinstance(current, int):
            if current.bit_length() > max_bytes * 4:
                return "payload_too_large"
            estimated_bytes += len(str(current))
        elif isinstance(current, float):
            if not isfinite(current):
                return "payload_not_json_compatible"
            estimated_bytes += len(repr(current))
        else:
            return "payload_not_json_compatible"

        if estimated_bytes > max_bytes:
            return "payload_too_large"

    try:
        encoded_size = len(json.dumps(
            value, ensure_ascii=False, allow_nan=False, separators=(",", ":")
        ).encode("utf-8"))
    except (TypeError, ValueError, OverflowError, RecursionError):
        return "payload_not_json_compatible"
    return "payload_too_large" if encoded_size > max_bytes else None
