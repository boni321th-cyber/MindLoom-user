"""Validate the real-lesson voice benchmark corpus without third-party dependencies."""
from __future__ import annotations

import argparse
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
PHONE = re.compile(r"(?<!\w)(?:\+?\d[\d\s().-]{7,}\d)(?!\w)")
EMAIL = re.compile(r"(?i)\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b")


def validate_record(record: object, line_number: int) -> list[str]:
    errors: list[str] = []
    prefix = f"line {line_number}"
    if not isinstance(record, dict):
        return [f"{prefix}: record must be a JSON object"]

    required = {
        "id", "source_ref_sha256", "source_kind", "source_permission",
        "visible_text", "spoken_text", "language_spans", "tags", "review",
    }
    missing = sorted(required - record.keys())
    if missing:
        errors.append(f"{prefix}: missing required fields: {', '.join(missing)}")
        return errors

    if not re.fullmatch(r"[a-z0-9][a-z0-9_-]{2,63}", str(record["id"])):
        errors.append(f"{prefix}: invalid corpus-local id")
    if not re.fullmatch(r"[a-f0-9]{64}", str(record["source_ref_sha256"])):
        errors.append(f"{prefix}: source_ref_sha256 must be a lowercase SHA-256 hex digest")
    if record["source_kind"] not in {"mindloom_generated_lesson", "mindloom_curated_lesson"}:
        errors.append(f"{prefix}: source_kind is not an approved real-lesson source")
    if record["source_permission"] not in {"project_owned", "explicitly_authorized"}:
        errors.append(f"{prefix}: source_permission is missing or not approved")

    visible = record["visible_text"]
    spoken = record["spoken_text"]
    if not isinstance(visible, str) or len(visible.strip()) < 12:
        errors.append(f"{prefix}: visible_text must contain at least 12 real characters")
        visible = ""
    if not isinstance(spoken, str) or len(spoken.strip()) < 12:
        errors.append(f"{prefix}: spoken_text must contain at least 12 real characters")
        spoken = ""
    for field, value in (("visible_text", visible), ("spoken_text", spoken)):
        if EMAIL.search(value) or PHONE.search(value):
            errors.append(f"{prefix}: likely personal contact information found in {field}")

    spans = record["language_spans"]
    if not isinstance(spans, list) or not spans:
        errors.append(f"{prefix}: language_spans must be a non-empty list")
    else:
        previous_end = 0
        for index, span in enumerate(spans):
            if not isinstance(span, dict):
                errors.append(f"{prefix}: language span {index} must be an object")
                continue
            start, end, language, text = (
                span.get("start"), span.get("end"), span.get("language"), span.get("text")
            )
            if (isinstance(start, bool) or not isinstance(start, int)
                    or isinstance(end, bool) or not isinstance(end, int)
                    or start < previous_end or end <= start or end > len(visible)):
                errors.append(f"{prefix}: language span {index} has invalid/overlapping source offsets")
                continue
            if language not in {"bn-BD", "en", "und"}:
                errors.append(f"{prefix}: language span {index} has unsupported language")
            if not isinstance(text, str) or visible[start:end] != text:
                errors.append(f"{prefix}: language span {index} text does not match visible_text offsets")
            previous_end = end

    tags = record["tags"]
    if not isinstance(tags, list) or any(tag not in ALLOWED_TAGS for tag in tags):
        errors.append(f"{prefix}: tags must contain only recognized observed phenomena")
    elif len(tags) != len(set(tags)):
        errors.append(f"{prefix}: tags must be unique")

    review = record["review"]
    if not isinstance(review, dict) or review.get("status") not in {"pending", "reviewed", "rejected"}:
        errors.append(f"{prefix}: review.status must be pending, reviewed, or rejected")
    elif review["status"] == "reviewed":
        if not review.get("reviewed_on") or not review.get("reviewer_code"):
            errors.append(f"{prefix}: reviewed records require reviewed_on and reviewer_code")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--corpus", type=Path, required=True, help="UTF-8 JSONL real-lesson corpus")
    parser.add_argument("--strict-coverage", action="store_true",
                        help="require broad observed phenomenon coverage before provider comparison")
    args = parser.parse_args()

    if not args.corpus.is_file():
        print(f"Corpus file not found: {args.corpus}", file=sys.stderr)
        return 2

    raw = args.corpus.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    records = []
    errors = []
    seen_ids = set()
    seen_sources = set()
    for line_number, line in enumerate(raw.decode("utf-8-sig").splitlines(), 1):
        if not line.strip():
            continue
        try:
            record = json.loads(line)
        except json.JSONDecodeError as exc:
            errors.append(f"line {line_number}: invalid JSON: {exc.msg}")
            continue
        line_errors = validate_record(record, line_number)
        errors.extend(line_errors)
        if isinstance(record, dict):
            if record.get("id") in seen_ids:
                errors.append(f"line {line_number}: duplicate corpus id")
            seen_ids.add(record.get("id"))
            source = record.get("source_ref_sha256")
            if source in seen_sources:
                errors.append(f"line {line_number}: duplicate source lesson fingerprint")
            seen_sources.add(source)
            if not line_errors:
                records.append(record)

    if not records:
        errors.append("corpus contains no admissible real lesson records")
    if args.strict_coverage and records:
        observed = {tag for record in records for tag in record.get("tags", [])}
        minimum = {
            "conversational_bangla", "bangla_english_code_switch",
            "technical_terms", "numbers_dates_decimals", "multi_sentence",
        }
        missing = sorted(minimum - observed)
        if missing:
            errors.append("strict coverage missing observed phenomena: " + ", ".join(missing))

    print(f"records_admissible={len(records)}")
    print(f"corpus_sha256={digest}")
    print(f"errors={len(errors)}")
    for error in errors:
        print(f"ERROR: {error}", file=sys.stderr)
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
