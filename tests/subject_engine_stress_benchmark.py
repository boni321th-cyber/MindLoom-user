"""Balanced 1,000-prompt subject-engine stress benchmark.

The 1,000 prompts are generated at runtime from the existing ephemeral 190-topic
benchmark seeds. They are evaluation inputs only; no topic, curriculum, passage,
or lesson is ingested into any engine. By default this exercises the subject
engines' domain_query route without requiring an AI-provider key. Add
--include-lessons for 1,000 sequential live AI lesson generations.
"""
from __future__ import annotations

import argparse
import json
import math
import statistics
import sys
import time
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.engines.global_core import GlobalCore
from tests.subject_topic_benchmark import (
    ADDITIONAL_SUBJECT_CASES,
    TOPIC_CASES,
    assess_lesson_structure,
    human_review_template,
)

_ENGLISH_FOCI = (
    "Identify prerequisite concepts and define the essential terms before explaining the topic.",
    "Trace the causal or mechanistic chain step by step and distinguish cause from correlation.",
    "Compare at least two relevant models or approaches, including where each one fails.",
    "Work through a representative example, state every assumption, and check units or logical consistency.",
    "Probe boundary cases, limiting conditions, and cases where a familiar rule no longer applies.",
    "Apply the concept to an unfamiliar real-world scenario and justify each transfer step.",
    "Diagnose a plausible but incorrect learner explanation and correct it with explicit reasoning.",
    "Evaluate what evidence would support the explanation, what remains uncertain, and what cannot be inferred.",
    "Derive the central relationship or conclusion step by step rather than presenting it as a memorized rule.",
    "Connect the topic to a neighbouring subfield while stating where the analogy or connection breaks down.",
)
_BANGLA_FOCI = (
    "ব্যাখ্যার আগে প্রয়োজনীয় পূর্বজ্ঞান ও মূল পরিভাষাগুলো সংজ্ঞাসহ পরিষ্কার করো।",
    "কারণ বা কার্যপ্রক্রিয়াটি ধাপে ধাপে দেখাও এবং কারণ ও সহসম্পর্কের পার্থক্য বোঝাও।",
    "প্রাসঙ্গিক অন্তত দুটি মডেল বা পদ্ধতির তুলনা করো এবং কোন পরিস্থিতিতে কোনটি সীমাবদ্ধ তা বলো।",
    "একটি বাস্তবসম্মত উদাহরণ সমাধান করো, প্রতিটি অনুমান লেখো এবং একক বা যুক্তির সামঞ্জস্য যাচাই করো।",
    "সীমান্তবর্তী অবস্থা, বিশেষ শর্ত এবং পরিচিত নিয়ম যেখানে আর কাজ করে না তা বিশ্লেষণ করো।",
    "অপরিচিত একটি বাস্তব পরিস্থিতিতে ধারণাটি প্রয়োগ করো এবং প্রতিটি ধাপের যুক্তি দেখাও।",
    "শিক্ষার্থীর একটি সম্ভাব্য ভুল ব্যাখ্যা শনাক্ত করে কারণসহ সঠিক ব্যাখ্যা দাও।",
    "কোন প্রমাণ ব্যাখ্যাকে সমর্থন করবে, কোথায় অনিশ্চয়তা আছে এবং কী সিদ্ধান্ত টানা যায় না তা বোঝাও।",
    "মুখস্থ সূত্র না দিয়ে মূল সম্পর্ক বা সিদ্ধান্তটি ধাপে ধাপে নির্ণয় করো।",
    "নিকটবর্তী অন্য একটি শাখার সঙ্গে সম্পর্ক দেখাও এবং তুলনাটির সীমা কোথায় তা ব্যাখ্যা করো।",
)


def build_prompt_suite():
    """Create exactly 40 distinct challenge prompts for each registered subject."""
    seeds = {**TOPIC_CASES, **ADDITIONAL_SUBJECT_CASES}
    if set(TOPIC_CASES) & set(ADDITIONAL_SUBJECT_CASES):
        raise ValueError("duplicate_subject_seed_maps")
    if len(seeds) != 25:
        raise ValueError(f"expected_25_subjects_got_{len(seeds)}")
    suite = []
    for subject in sorted(seeds):
        questions = seeds[subject]
        if not questions:
            raise ValueError(f"empty_seed_topics:{subject}")
        foci = _BANGLA_FOCI if subject == "bangla" else _ENGLISH_FOCI
        seen = set()
        for index in range(40):
            seed = questions[index % len(questions)]
            focus = foci[(index // len(questions)) % len(foci)]
            prompt = f"Topic: {seed}\nEvaluation challenge: {focus}"
            normalized = prompt.casefold().strip()
            if normalized in seen:
                raise ValueError(f"duplicate_generated_prompt:{subject}")
            seen.add(normalized)
            suite.append({
                "case_id": f"{subject}-{index + 1:03d}",
                "subject": subject,
                "seed_topic": seed,
                "prompt": prompt,
                "level": ("beginner", "intermediate", "advanced")[index % 3],
                "language": "Bengali" if subject == "bangla" else "English",
            })
    if len(suite) != 1000 or len({item["prompt"] for item in suite}) != 1000:
        raise ValueError("stress_suite_must_contain_1000_unique_prompts")
    return suite, seeds


def percentile(values, fraction):
    if not values:
        return None
    ordered = sorted(values)
    index = min(len(ordered) - 1, max(0, math.ceil(fraction * len(ordered)) - 1))
    return round(ordered[index], 4)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default="subject-engine-stress-1000.json")
    parser.add_argument("--include-lessons", action="store_true",
                        help="Also generate 1,000 live AI lessons; requires GROQ_API_KEY.")
    args = parser.parse_args()

    suite, seed_map = build_prompt_suite()
    core = GlobalCore()
    if set(seed_map) != set(core.subjects):
        raise SystemExit("prompt_subjects_do_not_match_registered_engines")

    ai = None
    if args.include_lessons:
        import os
        if not os.getenv("GROQ_API_KEY"):
            raise SystemExit("GROQ_API_KEY is required for --include-lessons.")
        from src.ai_engine import AIEngine
        ai = AIEngine()
        if not ai.client:
            raise SystemExit("AI provider client initialization failed.")

    health = core.health()
    report = {
        "created_at": datetime.now(timezone.utc).isoformat(),
        "benchmark_version": "1.0",
        "prompt_count": len(suite),
        "unique_prompt_count": len({item["prompt"] for item in suite}),
        "underlying_seed_topic_count": sum(len(values) for values in seed_map.values()),
        "subject_count": len(seed_map),
        "prompts_per_subject": 40,
        "registered_engine_count": len(core.subjects),
        "registered_engines": list(core.subjects),
        "mode": "subject_engine_retrieval_plus_live_lessons" if ai else "subject_engine_retrieval_only",
        "capability_exercised": "domain_query",
        "test_inputs_persisted_as_knowledge": False,
        "curriculum_or_engine_topics_created": False,
        "engine_health_before": health,
        "scope_note": (
            "This run sends 1,000 unique topic-task prompts through each subject's domain_query route. "
            "The 1,000 prompts are generated from 190 existing ephemeral subject-topic seeds using ten "
            "different evaluation lenses; they are not 1,000 unrelated base concepts. Retrieval execution "
            "and approved evidence are reported separately. Retrieval success is not factual correctness. "
            "When --include-lessons is enabled, lesson structure is scored mechanically; human expert "
            "review, audio listening QA and student learning gain are not automated."
        ),
        "cases": [],
    }
    durations = []
    per_subject = defaultdict(lambda: {
        "total": 0, "engine_executed": 0, "engine_failures": 0,
        "evidence_found": 0, "no_approved_evidence": 0,
        "shared_store_unavailable": 0, "shared_store_errors": 0,
        "lesson_generated": 0, "lesson_failed": 0, "fallback_or_unavailable": 0,
        "structure_score_total": 0, "structure_checks": Counter(),
        "engine_latencies": [], "lesson_latencies": [],
    })
    weak_samples = defaultdict(list)

    for position, item in enumerate(suite, 1):
        subject = item["subject"]
        started = time.monotonic()
        try:
            routed = core.route(subject, "domain_query", {"query": item["prompt"]})
        except Exception as exc:
            routed = {"ok": False, "status": "benchmark_exception",
                      "error": type(exc).__name__}
        engine_elapsed = round(time.monotonic() - started, 4)
        durations.append(engine_elapsed)
        payload = routed.get("result") if isinstance(routed, dict) else None
        route_ok = (
            isinstance(routed, dict)
            and routed.get("ok") is True
            and routed.get("status") == "executed"
            and isinstance(payload, dict)
            and payload.get("ok") is True
        )
        evidence_status = payload.get("status") if isinstance(payload, dict) else None
        matches = payload.get("matches", []) if isinstance(payload, dict) else []
        if not isinstance(matches, list):
            matches = []
        shared_status = payload.get("shared_rag_status") if isinstance(payload, dict) else None

        stats = per_subject[subject]
        stats["total"] += 1
        stats["engine_executed"] += int(route_ok)
        stats["engine_failures"] += int(not route_ok)
        stats["evidence_found"] += int(evidence_status == "evidence_found")
        stats["no_approved_evidence"] += int(evidence_status == "no_approved_evidence")
        stats["shared_store_unavailable"] += int(shared_status == "shared_store_unavailable")
        stats["shared_store_errors"] += int(shared_status in ("shared_store_error", "shared_store_invalid_response", "shared_store_invalid_matches"))
        stats["engine_latencies"].append(engine_elapsed)

        case = {
            **item,
            "engine_query": {
                "executed": route_ok,
                "execution_status": routed.get("status") if isinstance(routed, dict) else "invalid_response",
                "engine_version": routed.get("engine_version") if isinstance(routed, dict) else None,
                "evidence_status": evidence_status,
                "approved_matches": len(matches),
                "approved_passage_count": payload.get("approved_passage_count", 0) if isinstance(payload, dict) else 0,
                "shared_rag_status": shared_status,
                "elapsed_seconds": engine_elapsed,
                "error": routed.get("error") if isinstance(routed, dict) else "invalid_response",
            },
        }

        if ai is not None:
            lesson_started = time.monotonic()
            try:
                lesson = ai.generate_lesson(
                    subject=subject,
                    topic=item["prompt"],
                    voice_lang=item["language"],
                    level=item["level"],
                    reference=None,
                    intent="analyze" if position % 3 == 0 else "explain",
                )
            except Exception as exc:
                lesson = {"_benchmark_error": type(exc).__name__}
            lesson_elapsed = round(time.monotonic() - lesson_started, 4)
            stats["lesson_latencies"].append(lesson_elapsed)
            usable = isinstance(lesson, dict) and isinstance(lesson.get("steps"), list)
            assessment = assess_lesson_structure(lesson, item["level"]) if usable else {
                "checks": {}, "score": 0, "max_score": 5, "step_count": 0,
                "score_semantics": "structure_only_not_factual_accuracy_or_learning_gain",
            }
            fallback = (
                not usable or lesson.get("_model") == "fallback"
                or lesson.get("_reason") is not None
                or "_benchmark_error" in lesson
            )
            stats["lesson_generated"] += int(usable)
            stats["lesson_failed"] += int(not usable)
            stats["fallback_or_unavailable"] += int(fallback)
            stats["structure_score_total"] += assessment["score"]
            for key, passed in assessment["checks"].items():
                stats["structure_checks"][key] += int(bool(passed))
            case["lesson"] = {
                "generated": usable,
                "model": lesson.get("_model") if usable else None,
                "fallback_or_unavailable": bool(fallback),
                "error": lesson.get("_benchmark_error") if isinstance(lesson, dict) else None,
                "structure_assessment": assessment,
                "source_supported": bool(lesson.get("_source_supported", False)) if usable else False,
                "grounded": bool(lesson.get("_grounded", False)) if usable else False,
                "elapsed_seconds": lesson_elapsed,
            }
            weak_samples[subject].append({
                "score": assessment["score"],
                "case_id": item["case_id"],
                "prompt": item["prompt"],
                "lesson": lesson if usable else None,
                "structure_assessment": assessment,
                "human_review": human_review_template(),
            })
        report["cases"].append(case)
        if position % 25 == 0:
            print(f"[{position}/1000] subject={subject} engine={'OK' if route_ok else 'FAIL'} evidence={evidence_status} lesson={'ON' if ai else 'OFF'}", flush=True)

    subject_summary = {}
    for subject, stats in sorted(per_subject.items()):
        total = max(1, stats["total"])
        row = {
            "total": stats["total"],
            "engine_executed": stats["engine_executed"],
            "engine_failures": stats["engine_failures"],
            "engine_execution_rate": round(stats["engine_executed"] / total, 4),
            "evidence_found": stats["evidence_found"],
            "no_approved_evidence": stats["no_approved_evidence"],
            "shared_store_unavailable": stats["shared_store_unavailable"],
            "shared_store_errors": stats["shared_store_errors"],
            "engine_latency_p50_seconds": percentile(stats["engine_latencies"], 0.50),
            "engine_latency_p95_seconds": percentile(stats["engine_latencies"], 0.95),
            "engine_latency_max_seconds": round(max(stats["engine_latencies"]), 4) if stats["engine_latencies"] else None,
        }
        if ai is not None:
            row.update({
                "lesson_generated": stats["lesson_generated"],
                "lesson_failed": stats["lesson_failed"],
                "fallback_or_unavailable": stats["fallback_or_unavailable"],
                "average_structure_score": round(stats["structure_score_total"] / total, 4),
                "structure_check_pass_rates": {
                    key: round(value / total, 4) for key, value in stats["structure_checks"].items()
                },
                "lesson_latency_p50_seconds": percentile(stats["lesson_latencies"], 0.50),
                "lesson_latency_p95_seconds": percentile(stats["lesson_latencies"], 0.95),
            })
        subject_summary[subject] = row

    report["summary"] = {
        "total_prompts": len(suite),
        "unique_prompts": len({item["prompt"] for item in suite}),
        "seed_topics": report["underlying_seed_topic_count"],
        "subjects_tested": len(subject_summary),
        "prompts_per_subject": 40,
        "engine_executed": sum(row["engine_executed"] for row in subject_summary.values()),
        "engine_failures": sum(row["engine_failures"] for row in subject_summary.values()),
        "evidence_found": sum(row["evidence_found"] for row in subject_summary.values()),
        "no_approved_evidence": sum(row["no_approved_evidence"] for row in subject_summary.values()),
        "shared_store_unavailable": sum(row["shared_store_unavailable"] for row in subject_summary.values()),
        "shared_store_errors": sum(row["shared_store_errors"] for row in subject_summary.values()),
        "engine_latency_p50_seconds": percentile(durations, 0.50),
        "engine_latency_p95_seconds": percentile(durations, 0.95),
        "engine_latency_max_seconds": round(max(durations), 4) if durations else None,
        "live_lessons_included": ai is not None,
        "human_review_completed": 0,
        "learning_gain_measured": False,
        "per_subject": subject_summary,
    }
    if ai is not None:
        report["summary"].update({
            "lesson_generated": sum(row["lesson_generated"] for row in subject_summary.values()),
            "lesson_failed": sum(row["lesson_failed"] for row in subject_summary.values()),
            "fallback_or_unavailable": sum(row["fallback_or_unavailable"] for row in subject_summary.values()),
            "average_structure_score": round(
                sum(row["average_structure_score"] * row["total"] for row in subject_summary.values()) / len(suite), 4
            ),
            "weak_samples_per_subject": 3,
        })
        report["weak_samples"] = {
            subject: sorted(samples, key=lambda sample: sample["score"])[:3]
            for subject, samples in weak_samples.items()
        }

    report["automated_findings"] = []
    if report["summary"]["engine_failures"]:
        report["automated_findings"].append("One or more subject engine domain_query routes failed.")
    if report["summary"]["no_approved_evidence"]:
        report["automated_findings"].append("Some topic prompts had no approved evidence; retrieval must not be mistaken for verified knowledge.")
    if report["summary"]["shared_store_unavailable"]:
        report["automated_findings"].append("Shared RAG store was unavailable for some or all prompts; check database configuration and connectivity.")
    if report["summary"]["shared_store_errors"]:
        report["automated_findings"].append("Shared RAG retrieval returned errors or an invalid response.")
    if ai is None:
        report["automated_findings"].append("Live teaching quality was not measured in this retrieval-only run; use --include-lessons for model output and structure checks.")
    else:
        report["automated_findings"].append("Automated lesson scores measure structure only; they do not certify factual accuracy, pedagogy, natural voice, visual correctness or learning gain.")
    capability_inventory = {}
    total_capabilities = 0
    engines_without_specialist_capabilities = []
    for subject, engine in sorted(core._instances.items()):
        manifest_fn = getattr(engine, "capability_manifest", None)
        declared = manifest_fn() if callable(manifest_fn) else []
        if not isinstance(declared, list):
            declared = []
        rows = [row for row in declared if isinstance(row, dict)]
        specialist = [
            row.get("capability_id") for row in rows
            if row.get("capability_id") not in ("domain_query", "knowledge_search")
        ]
        total_capabilities += len(rows)
        if not specialist:
            engines_without_specialist_capabilities.append(subject)
        capability_inventory[subject] = {
            "engine_version": getattr(engine, "version", None),
            "declared_capability_count": len(rows),
            "specialist_capability_count": len(specialist),
            "retrieval_capabilities_are_aliases": (
                "domain_query" in {row.get("capability_id") for row in rows}
                and "knowledge_search" in {row.get("capability_id") for row in rows}
            ),
            "specialist_capabilities": specialist,
            "capabilities": rows,
        }
    report["capability_inventory"] = capability_inventory
    report["summary"]["declared_capabilities"] = total_capabilities
    report["summary"]["engines_without_specialist_capabilities"] = engines_without_specialist_capabilities
    if engines_without_specialist_capabilities:
        report["automated_findings"].append(
            "Some registered subject engines expose no specialist capability beyond shared retrieval."
        )
    report["automated_findings"].append(
        "The 1,000-prompt route suite exercises domain_query only; deterministic specialist calculators "
        "still require capability-specific valid-input and independent-reference evaluation."
    )
    report["engine_health_after"] = core.health()
    Path(args.output).write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report["summary"], ensure_ascii=False, indent=2))
    return 1 if report["summary"]["engine_failures"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
