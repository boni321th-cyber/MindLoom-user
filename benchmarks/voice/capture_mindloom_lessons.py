"""Capture real MindLoom-generated lessons for the Bengali-English voice benchmark.

This calls the normal FastAPI /api/lesson route. It does not synthesize speech,
construct lesson content, or use unit-test fixtures. Generated lesson JSON is
kept outside Git by default; only reviewed narration records belong in corpus.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
import sys
import time
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from src.engines.speech_plan import detect_language_spans
from src.engines.lesson_output_quality import evaluate_lesson_quality


DEFAULT_TOPICS = {
    "mathematics": "linear equations and why the same operation must be applied to both sides",
    "physics": "Newton's second law and the relationship between force, mass and acceleration",
    "biology": "photosynthesis: how plants make food using light",
    "computer_science": "binary search and why a sorted list makes searching faster",
}
ALLOWED_SUBJECTS = set(DEFAULT_TOPICS)


def _canonical_json(value: object) -> bytes:
    return json.dumps(
        value, ensure_ascii=False, sort_keys=True, separators=(",", ":"),
        allow_nan=False,
    ).encode("utf-8")


def _narration_from_lesson(lesson: object) -> str:
    """Extract the actual ordered say/pronounce/explain fields from a valid lesson."""
    if not isinstance(lesson, dict) or not isinstance(lesson.get("steps"), list):
        raise ValueError("API response did not contain a lesson step list")
    utterances: list[str] = []
    for step in lesson["steps"]:
        if not isinstance(step, dict):
            raise ValueError("lesson contains a malformed step")
        say = step.get("say")
        sequence = step.get("sequence")
        if not isinstance(say, str) or not say.strip() or not isinstance(sequence, list):
            raise ValueError("lesson step is missing say/sequence narration")
        utterances.append(say.strip())
        for unit in sequence:
            if not isinstance(unit, dict):
                raise ValueError("lesson sequence contains a malformed unit")
            for field in ("pronounce", "explain"):
                value = unit.get(field)
                if not isinstance(value, str) or not value.strip():
                    raise ValueError(f"lesson sequence is missing {field}")
                utterances.append(value.strip())
    narration = " ".join(utterances)
    if len(narration) < 100:
        raise ValueError("generated narration is unexpectedly short; refusing corpus capture")
    return narration


def _visible_text_from_lesson(lesson: object) -> str:
    """Extract the actual visible lesson title and board content, not narration."""
    if not isinstance(lesson, dict) or not isinstance(lesson.get("steps"), list):
        raise ValueError("API response did not contain a lesson step list")
    visible_parts: list[str] = []
    title = lesson.get("title")
    if isinstance(title, str) and title.strip():
        visible_parts.append(title.strip())
    for step in lesson["steps"]:
        if not isinstance(step, dict):
            raise ValueError("lesson contains a malformed step")
        draw = step.get("draw")
        if isinstance(draw, str):
            content = draw
        elif isinstance(draw, dict):
            content = draw.get("content")
        else:
            content = None
        if not isinstance(content, str) or not content.strip():
            raise ValueError("lesson step is missing visible draw.content")
        visible_parts.append(content.strip())
    visible_text = " ".join(visible_parts)
    if len(visible_text) < 12:
        raise ValueError("visible lesson content is unexpectedly short")
    return visible_text


def _request_api_health(api_base_url: str) -> dict:
    request = Request(api_base_url.rstrip("/") + "/api/health",
                      headers={"Accept": "application/json"}, method="GET")
    try:
        with urlopen(request, timeout=15) as response:
            health = json.loads(response.read().decode("utf-8"))
    except Exception as exc:
        raise RuntimeError(f"MindLoom health provenance unavailable: {type(exc).__name__}") from exc
    if not isinstance(health, dict) or health.get("status") != "ok":
        raise RuntimeError("MindLoom health endpoint did not report status=ok")
    if not isinstance(health.get("version"), str) or not health["version"].strip():
        raise RuntimeError("MindLoom health endpoint omitted API version")
    return health


def _request_lesson(api_base_url: str, subject: str, topic: str, level: str) -> dict:
    level_bn = {
        "beginner": "নতুন", "intermediate": "মাঝারি স্তরের", "advanced": "উন্নত স্তরের",
    }[level]
    question = (
        f"{topic} বিষয়ে একজন {level_bn} শিক্ষার্থীর জন্য একটি পূর্ণাঙ্গ পাঠ শেখাও। "
        "সব say, pronounce ও explain বাক্য প্রাঞ্জল বাংলাদেশি বাংলায় লিখবে। "
        "শুধু অপরিহার্য technical terms, proper nouns, variables, formulas ও code ইংরেজিতে থাকবে; "
        "কোনো English explanatory sentence বা বাংলা শব্দের Latin transliteration লিখবে না। "
        "প্রতিটি ধাপে একটিমাত্র নতুন ধারণা শেখাবে, একই শব্দ/বাক্য পুনরাবৃত্তি করবে না। "
        "সম্ভব হলে ৬টি সংক্ষিপ্ত ধাপ রাখবে এবং প্রতি ধাপে একটি sequence unit ব্যবহার করবে। "
        "প্রতিটি ধাপে কী করছি এবং কেন করছি তা সহজ ভাষায় বুঝিয়ে দাও।"
    )
    payload = json.dumps({
        "question": question,
        "subject": subject,
        "level": level,
    }, ensure_ascii=False).encode("utf-8")
    request = Request(
        api_base_url.rstrip("/") + "/api/lesson",
        data=payload,
        headers={"Content-Type": "application/json", "Accept": "application/json"},
        method="POST",
    )
    try:
        with urlopen(request, timeout=180) as response:
            result = json.loads(response.read().decode("utf-8"))
    except HTTPError as exc:
        detail = exc.read(2000).decode("utf-8", errors="replace")
        raise RuntimeError(f"MindLoom lesson API returned HTTP {exc.code}: {detail}") from exc
    except (URLError, TimeoutError) as exc:
        raise RuntimeError(f"MindLoom lesson API unavailable: {exc}") from exc
    if not isinstance(result, dict) or result.get("ok") is not True:
        stage = result.get("stage", "unknown") if isinstance(result, dict) else "invalid_response"
        reason = result.get("reason", "unspecified") if isinstance(result, dict) else "invalid_response"
        diagnostic = result.get("diagnostic_summary", []) if isinstance(result, dict) else []
        safe_diagnostic = ",".join(str(item)[:64] for item in diagnostic[:8] if isinstance(item, str))
        suffix = f"; reason={reason}"
        if safe_diagnostic:
            suffix += f"; provider_diagnostics={safe_diagnostic}"
        raise RuntimeError(f"MindLoom did not generate a lesson (stage={stage}{suffix}); no record written")
    if not isinstance(result.get("lesson"), dict):
        raise RuntimeError("MindLoom API response has no lesson object")
    return result


def _make_record(result: dict, subject: str, topic: str, level: str, api_base_url: str, api_health: dict, generator_revision: str) -> dict:
    lesson = result["lesson"]
    narration = _narration_from_lesson(lesson)
    visible_text = _visible_text_from_lesson(lesson)
    lesson_model = lesson.get("_model")
    if not isinstance(lesson_model, str) or not lesson_model.strip():
        raise ValueError("MindLoom lesson omitted its model identifier; refusing incomplete provenance")
    lesson_digest = hashlib.sha256(_canonical_json(lesson)).hexdigest()
    source_identity = f"mindloom-generated-lesson-v1:{subject}:{topic}:{lesson_digest}"
    source_ref = hashlib.sha256(source_identity.encode("utf-8")).hexdigest()
    spans = detect_language_spans(narration, default_language="bn-BD")
    route = result.get("route") if isinstance(result.get("route"), dict) else {}
    execution = result.get("engine_execution") if isinstance(result.get("engine_execution"), dict) else {}
    executions = execution.get("executions")
    engine_names = sorted({
        str(item.get("name") or item.get("capability"))
        for item in executions if isinstance(item, dict) and
        (item.get("name") or item.get("capability"))
    }) if isinstance(executions, list) else []
    origin = urlsplit(api_base_url)
    safe_origin = f"{origin.scheme}://{origin.netloc}" if origin.scheme and origin.netloc else "local"
    generated_at = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    local_id = hashlib.sha256((subject + "\0" + topic + "\0" + lesson_digest).encode()).hexdigest()[:20]
    return {
        "id": f"ml-{local_id}",
        "source_ref_sha256": source_ref,
        "source_kind": "mindloom_generated_lesson",
        "source_permission": "project_owned",
        "visible_text": visible_text,
        "spoken_text": narration,
        "quality_signals": evaluate_lesson_quality(lesson, subject),
        "language_spans": [
            {"start": span.start, "end": span.end, "language": span.language, "text": span.text}
            for span in spans
        ],
        "language_span_method": "speech_plan.detect_language_spans/v1 (provisional; requires human review)",
        "tags": [],
        "review": {"status": "pending"},
        "notes": [
            "Visible text is extracted from the actual lesson title and per-step draw.content fields.",
            "Spoken text is extracted verbatim from the ordered say/pronounce/explain fields of the normal MindLoom /api/lesson response.",
            "Language spans are provisional script-based labels, not human-verified pronunciation annotations.",
            "The same spoken_text must be sent unchanged to each TTS provider.",
        ],
        "provenance": {
            "generator": "MindLoom /api/lesson",
            "api_origin": safe_origin,
            "api_version": str(api_health["version"]),
            "generator_revision": generator_revision,
            "lesson_model": lesson_model,
            "generated_at": generated_at,
            "requested_subject": subject,
            "requested_topic": topic,
            "requested_level": level,
            "routed_subject": str(route.get("subject") or ""),
            "engine_execution_status": str(execution.get("status") or "not_reported"),
            "engine_names": engine_names,
            "lesson_title": str(lesson.get("title") or ""),
            "lesson_sha256": lesson_digest,
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--api-base-url", required=True,
                        help="Running MindLoom API origin, e.g. http://127.0.0.1:8000")
    parser.add_argument("--output", type=Path, default=Path("artifacts/voice-benchmark/generated-lessons.jsonl"))
    parser.add_argument("--level", choices=("beginner", "intermediate", "advanced"), default="beginner")
    parser.add_argument("--delay-seconds", type=float, default=65.0,
                        help="Pause between requests; default respects guest rate limits and the observed Groq TPM envelope.")
    parser.add_argument("--topic", action="append", default=[],
                        metavar="SUBJECT=TOPIC",
                        help="Repeat to override/add topics; defaults cover Mathematics, Physics, Biology and Computer Science.")
    parser.add_argument("--subjects", nargs="+", choices=sorted(ALLOWED_SUBJECTS),
                        help="Capture only selected subjects; defaults to all four benchmark subjects.")
    parser.add_argument("--allow-http", action="store_true",
                        help="Permit non-loopback HTTP for a trusted private network; HTTPS is preferred.")
    args = parser.parse_args()

    parsed = urlsplit(args.api_base_url)
    if parsed.scheme not in {"https", "http"} or not parsed.netloc or parsed.path not in {"", "/"} or parsed.query or parsed.fragment:
        parser.error("--api-base-url must be an HTTP(S) origin without a path, query, or fragment")
    if parsed.scheme == "http" and parsed.hostname not in {"localhost", "127.0.0.1", "::1"} and not args.allow_http:
        parser.error("non-loopback HTTP is refused; use HTTPS or explicitly pass --allow-http")

    topics = list(DEFAULT_TOPICS.items())
    overridden_subjects: set[str] = set()
    for item in args.topic:
        subject, separator, topic = item.partition("=")
        subject, topic = subject.strip().lower(), topic.strip()
        if not separator or subject not in ALLOWED_SUBJECTS or not topic:
            parser.error(f"invalid --topic {item!r}; use one of {sorted(ALLOWED_SUBJECTS)}=TOPIC")
        if subject not in overridden_subjects:
            topics = [(existing_subject, existing_topic) for existing_subject, existing_topic in topics
                      if existing_subject != subject]
            overridden_subjects.add(subject)
        topics.append((subject, topic))

    if args.subjects:
        selected_subjects = set(args.subjects)
        topics = [(subject, topic) for subject, topic in topics if subject in selected_subjects]
    api_health = _request_api_health(args.api_base_url)
    generator_revision = (
        os.getenv("GITHUB_SHA", "").strip()
        or os.getenv("MINDLOOM_GENERATOR_REVISION", "").strip()
        or "local-unpinned"
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    records: list[dict] = []
    failures: list[str] = []
    for index, (subject, topic) in enumerate(topics):
        if index and args.delay_seconds > 0:
            time.sleep(args.delay_seconds)
        print(f"GENERATING subject={subject} level={args.level} topic={topic}", flush=True)
        try:
            result = _request_lesson(args.api_base_url, subject, topic, args.level)
            record = _make_record(
                result, subject, topic, args.level, args.api_base_url, api_health, generator_revision
            )
            with args.output.open("a", encoding="utf-8", newline="\n") as handle:
                handle.write(json.dumps(record, ensure_ascii=False, separators=(",", ":")) + "\n")
                handle.flush()
            records.append(record)
            print(
                f"CAPTURED subject={subject} chars={len(record['visible_text'])} "
                f"model={record['provenance']['lesson_model']} id={record['id']}",
                flush=True,
            )
        except Exception as exc:
            failures.append(f"{subject}: {exc}")
            print(f"UNAVAILABLE subject={subject}: {exc}", file=sys.stderr, flush=True)

    print(f"unavailable_subjects={len(failures)}")
    if failures:
        print("No placeholder or substitute record was written for failed generation.")
    return 0 if records else 1


if __name__ == "__main__":
    raise SystemExit(main())
