"""Validate real MindLoom lesson corpora; visible board text and spoken narration are distinct streams."""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import re
import sys
from pathlib import Path

ALLOWED_TAGS = {
    "conversational_bangla", "formal_bangla", "conjuncts", "vowel_marks",
    "bangla_english_code_switch", "technical_terms", "proper_nouns",
    "numbers_dates_decimals", "currency_units", "abbreviations",
    "mathematical_notation", "question_intonation", "explanatory_emphasis",
    "correction", "recap", "multi_sentence", "long_form",
}
ALLOWED_FIELDS = {
    "id", "source_ref_sha256", "source_kind", "source_permission",
    "visible_text", "spoken_text", "language_spans", "language_span_method",
    "tags", "review", "notes", "provenance", "quality_signals",
}
PROVENANCE_FIELDS = {
    "generator", "api_origin", "api_version", "generator_revision", "lesson_model", "generated_at", "requested_subject",
    "requested_topic", "requested_level", "routed_subject",
    "engine_execution_status", "engine_names", "lesson_title", "lesson_sha256",
}
PHONE = re.compile(r"(?<!\d)(?:\+?880|0)1[3-9](?:[\s-]?\d){8}(?!\d)")
EMAIL = re.compile(r"(?i)\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b")


def validate_record(record: object, line_number: int) -> list[str]:
    errors: list[str] = []
    prefix = f"line {line_number}"
    if not isinstance(record, dict):
        return [f"{prefix}: record must be a JSON object"]

    missing = sorted(ALLOWED_FIELDS - {"notes", "quality_signals"} - record.keys())
    unknown = sorted(record.keys() - ALLOWED_FIELDS)
    if missing:
        errors.append(f"{prefix}: missing required fields: {', '.join(missing)}")
    if unknown:
        errors.append(f"{prefix}: unsupported fields: {', '.join(unknown)}")
    if missing:
        return errors

    if not isinstance(record["id"], str) or not re.fullmatch(r"[a-z0-9][a-z0-9_-]{2,63}", record["id"]):
        errors.append(f"{prefix}: invalid corpus-local id")
    fingerprint = record["source_ref_sha256"]
    if not isinstance(fingerprint, str) or not re.fullmatch(r"[a-f0-9]{64}", fingerprint):
        errors.append(f"{prefix}: source_ref_sha256 must be a lowercase SHA-256 hex digest")
    if record["source_kind"] != "mindloom_generated_lesson":
        errors.append(f"{prefix}: benchmark admits only real MindLoom-generated lesson output")
    if record["source_permission"] != "project_owned":
        errors.append(f"{prefix}: generated lesson provenance must be project_owned")

    visible = record["visible_text"]
    spoken = record["spoken_text"]
    if not isinstance(visible, str) or len(visible.strip()) < 100:
        errors.append(f"{prefix}: visible_text must contain at least 100 characters of lesson narration")
        visible = ""
    if not isinstance(spoken, str) or len(spoken.strip()) < 100:
        errors.append(f"{prefix}: spoken_text must contain at least 100 characters of lesson narration")
        spoken = ""
    for field, value in (("visible_text", visible), ("spoken_text", spoken)):
        if EMAIL.search(value) or PHONE.search(value):
            errors.append(f"{prefix}: likely personal contact information found in {field}")

    span_method = record["language_span_method"]
    if not isinstance(span_method, str) or not span_method.strip():
        errors.append(f"{prefix}: language_span_method must identify how spans were produced")

    spans = record["language_spans"]
    if not isinstance(spans, list) or not spans:
        errors.append(f"{prefix}: language_spans must be a non-empty list")
    else:
        previous_end = 0
        for index, span in enumerate(spans):
            if not isinstance(span, dict):
                errors.append(f"{prefix}: language span {index} must be an object")
                continue
            if set(span) != {"start", "end", "language", "text"}:
                errors.append(f"{prefix}: language span {index} has missing or unsupported fields")
                continue
            start, end, language, span_text = (
                span["start"], span["end"], span["language"], span["text"]
            )
            if (isinstance(start, bool) or not isinstance(start, int)
                    or isinstance(end, bool) or not isinstance(end, int)
                    or start < previous_end or end <= start or end > len(spoken)):
                errors.append(f"{prefix}: language span {index} has invalid/overlapping source offsets")
                continue
            if not isinstance(language, str) or language not in {"bn-BD", "en", "und"}:
                errors.append(f"{prefix}: language span {index} has unsupported language")
            if not isinstance(span_text, str) or spoken[start:end] != span_text:
                errors.append(f"{prefix}: language span {index} text does not match spoken_text offsets")
            previous_end = end

    tags = record["tags"]
    if (not isinstance(tags, list) or
            any(not isinstance(tag, str) or tag not in ALLOWED_TAGS for tag in tags)):
        errors.append(f"{prefix}: tags must contain only recognized observed phenomena")
    elif len(tags) != len(set(tags)):
        errors.append(f"{prefix}: tags must be unique")

    review = record["review"]
    if not isinstance(review, dict) or set(review) - {
        "status", "reviewed_on", "reviewer_code", "pronunciation_notes"
    }:
        errors.append(f"{prefix}: review must be an object with supported fields")
    elif not isinstance(review.get("status"), str) or review.get("status") not in {"pending", "reviewed", "rejected"}:
        errors.append(f"{prefix}: review.status must be pending, reviewed, or rejected")
    elif review["status"] == "reviewed":
        date = review.get("reviewed_on")
        reviewer = review.get("reviewer_code")
        try:
            dt.date.fromisoformat(date) if isinstance(date, str) else None
        except ValueError:
            date = None
        if not date or not isinstance(reviewer, str) or not re.fullmatch(r"[a-z0-9_-]{3,40}", reviewer):
            errors.append(f"{prefix}: reviewed records require a valid date and reviewer_code")
    if "notes" in record and (
        not isinstance(record["notes"], list)
        or any(not isinstance(note, str) for note in record["notes"])
    ):
        errors.append(f"{prefix}: notes must be a list of strings")

    quality_signals = record.get("quality_signals")
    if quality_signals is not None:
        required_quality_fields = {
            "status", "subject", "repetition", "spoken_characters",
            "visible_characters", "domain_verification",
            "original_lesson_mutated", "warning",
        }
        if not isinstance(quality_signals, dict) or not required_quality_fields.issubset(quality_signals):
            errors.append(f"{prefix}: quality_signals is malformed")
        elif (quality_signals.get("status") != "review_required"
              or quality_signals.get("original_lesson_mutated") is not False
              or quality_signals.get("domain_verification") != "not_run_without_explicit_structured_claims"):
            errors.append(f"{prefix}: quality_signals contains unsupported status or mutation claims")

    provenance = record["provenance"]
    if not isinstance(provenance, dict) or set(provenance) != PROVENANCE_FIELDS:
        errors.append(f"{prefix}: provenance must contain the exact required generator metadata fields")
    else:
        if provenance.get("generator") != "MindLoom /api/lesson":
            errors.append(f"{prefix}: generator must identify the normal MindLoom lesson API")
        for field in ("api_origin", "api_version", "generator_revision", "lesson_model",
                      "requested_subject", "requested_topic", "routed_subject",
                      "engine_execution_status", "lesson_title"):
            if not isinstance(provenance.get(field), str) or not provenance[field].strip():
                errors.append(f"{prefix}: provenance.{field} must be a non-empty string")
        if provenance.get("requested_level") not in {"beginner", "intermediate", "advanced"}:
            errors.append(f"{prefix}: provenance.requested_level is invalid")
        if not isinstance(provenance.get("engine_names"), list) or any(
            not isinstance(name, str) or not name.strip() for name in provenance.get("engine_names", [])
        ):
            errors.append(f"{prefix}: provenance.engine_names must be a list of names")
        try:
            dt.datetime.fromisoformat(str(provenance.get("generated_at", "")).replace("Z", "+00:00"))
        except ValueError:
            errors.append(f"{prefix}: provenance.generated_at must be an ISO-8601 timestamp")
        lesson_digest = provenance.get("lesson_sha256")
        if not isinstance(lesson_digest, str) or not re.fullmatch(r"[a-f0-9]{64}", lesson_digest):
            errors.append(f"{prefix}: provenance.lesson_sha256 must be a lowercase SHA-256 digest")

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--corpus", type=Path, required=True, help="UTF-8 JSONL real MindLoom lesson corpus")
    parser.add_argument("--strict-coverage", action="store_true",
                        help="require broad observed phenomenon coverage before provider comparison")
    parser.add_argument("--require-reviewed", action="store_true",
                        help="reject records not yet reviewed by a native Bangladesh Bengali reviewer")
    args = parser.parse_args()

    if not args.corpus.is_file():
        print(f"Corpus file not found: {args.corpus}", file=sys.stderr)
        return 2

    raw = args.corpus.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    try:
        source = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        print("Corpus must be valid UTF-8.", file=sys.stderr)
        return 2

    records = []
    errors = []
    seen_ids = set()
    for line_number, line in enumerate(source.splitlines(), 1):
        if not line.strip():
            continue
        try:
            record = json.loads(line)
        except json.JSONDecodeError as exc:
            errors.append(f"line {line_number}: invalid JSON: {exc.msg}")
            continue
        line_errors = validate_record(record, line_number)
        if args.require_reviewed and isinstance(record, dict):
            if (not isinstance(record.get("review"), dict)
                    or record["review"].get("status") != "reviewed"):
                line_errors.append(f"line {line_number}: human review is required before provider comparison")
        errors.extend(line_errors)
        if isinstance(record, dict):
            identifier = record.get("id")
            if isinstance(identifier, str):
                if identifier in seen_ids:
                    errors.append(f"line {line_number}: duplicate corpus id")
                seen_ids.add(identifier)
            if not line_errors:
                records.append(record)

    if not records:
        errors.append("corpus contains no admissible real MindLoom-generated lesson records")
    if args.strict_coverage and records:
        observed = {tag for record in records for tag in record.get("tags", [])}
        minimum = {
            "conversational_bangla", "bangla_english_code_switch",
            "technical_terms", "numbers_dates_decimals", "multi_sentence",
        }
        missing = sorted(minimum - observed)
        if missing:
            errors.append("strict coverage missing human-observed phenomena: " + ", ".join(missing))

    print(f"records_admissible={len(records)}")
    print(f"corpus_sha256={digest}")
    print(f"errors={len(errors)}")
    for error in errors:
        print(f"ERROR: {error}", file=sys.stderr)
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
