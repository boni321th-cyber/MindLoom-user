#!/usr/bin/env python3
"""Measure resource use while executing the real capability evidence tests.

The harness runs the deterministic capability matrix, independent-oracle tests,
and shared EngineRegistry tests. It records wall/CPU time, Python allocation
peaks, JSON sizes, status, and the canonical resource profile. It does not seed
or mutate the persistent knowledge base.
"""
from __future__ import annotations

import argparse
from collections import defaultdict
from datetime import datetime, timezone
import json
import platform
import statistics
import sys
import time
import tracemalloc
from pathlib import Path
from typing import Any

from src.engines.demand_driven_subject_engine import DemandDrivenSubjectEngine
from src.engines.engine_registry import EngineRegistry, build_default_registry
from src.engines.global_core import GlobalCore


MEASURED_PATTERNS = (
    "test_subject_engine_capability_matrix.py",
    "test_subject_engine_independent_oracles.py",
    "test_engine_registry.py",
)


def _json_bytes(value: Any) -> int | None:
    try:
        return len(json.dumps(
            value, ensure_ascii=False, allow_nan=False, separators=(",", ":")
        ).encode("utf-8"))
    except (TypeError, ValueError, OverflowError, RecursionError, UnicodeError):
        return None


def _profile_dict(profile: Any) -> dict[str, Any] | None:
    if profile is None:
        return None
    fields = (
        "max_input_bytes", "max_input_nodes", "max_input_depth",
        "max_input_string_chars", "max_output_bytes", "max_output_nodes",
        "max_output_depth", "max_output_string_chars", "max_concurrency",
        "admission_wait_seconds",
    )
    return {name: getattr(profile, name) for name in fields if hasattr(profile, name)}


def _install_measurement_wrappers(records: list[dict[str, Any]]) -> None:
    subject_execute = DemandDrivenSubjectEngine.execute
    shared_execute = EngineRegistry.execute

    def measure(kind: str, original, owner, capability: str, payload: dict[str, Any], *args, **kwargs):
        profile = None
        subject = None
        if kind == "subject":
            spec = getattr(owner, "_specs", {}).get(str(capability).strip().lower())
            profile = getattr(spec, "resource_profile", None)
            subject = getattr(owner, "subject_id", None)
        else:
            spec = owner.get(capability)
            profile = getattr(spec, "resource_profile", None)
            subject = ",".join(getattr(spec, "subjects", ())) if spec else None

        input_bytes = _json_bytes(payload)
        current_before, _ = tracemalloc.get_traced_memory()
        tracemalloc.reset_peak()
        wall_start = time.perf_counter()
        cpu_start = time.process_time()
        result = original(owner, capability, payload, *args, **kwargs)
        wall_ms = (time.perf_counter() - wall_start) * 1000
        cpu_ms = (time.process_time() - cpu_start) * 1000
        current_after, peak_after = tracemalloc.get_traced_memory()
        output_bytes = _json_bytes(result)

        records.append({
            "engine_type": kind,
            "subject": subject,
            "capability": str(capability),
            "ok": bool(result.get("ok")) if isinstance(result, dict) else False,
            "status": result.get("status") if isinstance(result, dict) else "invalid_result",
            "wall_ms": round(wall_ms, 3),
            "cpu_ms": round(cpu_ms, 3),
            "python_peak_delta_bytes": max(0, peak_after - current_before),
            "python_retained_delta_bytes": current_after - current_before,
            "input_json_bytes": input_bytes,
            "output_json_bytes": output_bytes,
            "resource_profile": _profile_dict(profile),
        })
        return result

    def subject_wrapper(self, capability, payload):
        return measure("subject", subject_execute, self, capability, payload)

    def shared_wrapper(self, name, payload, subject=None):
        return measure("shared", shared_execute, self, name, payload, subject=subject)

    DemandDrivenSubjectEngine.execute = subject_wrapper
    EngineRegistry.execute = shared_wrapper


def _build_suite():
    import unittest

    loader = unittest.defaultTestLoader
    suite = unittest.TestSuite()
    for pattern in MEASURED_PATTERNS:
        suite.addTests(loader.discover("tests", pattern=pattern))
    return suite


def _summarize(records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    grouped: dict[tuple[str, str, str], list[dict[str, Any]]] = defaultdict(list)
    for record in records:
        grouped[(record["engine_type"], record.get("subject") or "", record["capability"])].append(record)

    summary = []
    for (engine_type, subject, capability), items in sorted(grouped.items()):
        walls = [item["wall_ms"] for item in items]
        cpus = [item["cpu_ms"] for item in items]
        peaks = [item["python_peak_delta_bytes"] for item in items]
        summary.append({
            "engine_type": engine_type,
            "subject": subject,
            "capability": capability,
            "calls": len(items),
            "successful_calls": sum(item["ok"] for item in items),
            "failed_calls": sum(not item["ok"] for item in items),
            "wall_ms_median": round(statistics.median(walls), 3),
            "wall_ms_max": round(max(walls), 3),
            "cpu_ms_median": round(statistics.median(cpus), 3),
            "cpu_ms_max": round(max(cpus), 3),
            "python_peak_delta_bytes_max": max(peaks),
            "input_json_bytes_max": max(
                (item["input_json_bytes"] or 0 for item in items), default=0
            ),
            "output_json_bytes_max": max(
                (item["output_json_bytes"] or 0 for item in items), default=0
            ),
            "resource_profile": items[-1]["resource_profile"],
        })
    return summary


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default="artifacts/capability-resource-profile.json")
    args = parser.parse_args()

    records: list[dict[str, Any]] = []
    tracemalloc.start()
    _install_measurement_wrappers(records)
    suite = _build_suite()
    import unittest
    test_result = unittest.TextTestRunner(verbosity=2).run(suite)
    if not test_result.wasSuccessful():
        print("Resource profile aborted: correctness suite did not pass.", file=sys.stderr)
        return 1

    core = GlobalCore()
    expected_subject = {
        (subject, item["capability_id"])
        for subject in core.subjects
        for item in core.capability_manifest(subject).get("capabilities", [])
    }
    measured_subject = {
        (item["subject"], item["capability"])
        for item in records if item["engine_type"] == "subject"
    }
    expected_shared = {
        item["name"] for item in build_default_registry().list_capabilities()
    }
    measured_shared = {
        item["capability"] for item in records if item["engine_type"] == "shared"
    }

    report = {
        "schema_version": 1,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "python_version": platform.python_version(),
        "platform": platform.platform(),
        "measurement_scope": {
            "wall_time": "per capability call, including admission and handler execution",
            "cpu_time": "process CPU time around each call",
            "python_memory": "tracemalloc peak delta; native C allocations are not captured",
            "input_output_bytes": "UTF-8 JSON size of the call payload and returned wrapper",
            "coverage": list(MEASURED_PATTERNS),
            "persistent_knowledge_base": "not seeded or mutated by this benchmark",
        },
        "test_counts": {
            "run": test_result.testsRun,
            "failures": len(test_result.failures),
            "errors": len(test_result.errors),
            "skipped": len(test_result.skipped),
        },
        "coverage": {
            "expected_subject_capabilities": len(expected_subject),
            "measured_subject_capabilities": len(measured_subject),
            "missing_subject_capabilities": [
                f"{subject}:{capability}"
                for subject, capability in sorted(expected_subject - measured_subject)
            ],
            "expected_shared_capabilities": sorted(expected_shared),
            "measured_shared_capabilities": sorted(measured_shared),
            "missing_shared_capabilities": sorted(expected_shared - measured_shared),
            "subject_coverage_complete": expected_subject <= measured_subject,
            "shared_coverage_complete": expected_shared <= measured_shared,
        },
        "capability_summary": _summarize(records),
        "measurements": records,
    }

    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Resource profile written: {output} ({len(records)} capability calls)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
