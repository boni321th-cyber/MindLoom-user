"""Small, privacy-conscious learner-history summaries for adaptive lesson generation."""
from __future__ import annotations
import json
import math
from typing import Any

def _safe_label(value: Any, limit: int = 80) -> str:
    if not isinstance(value, str):
        return ""
    return " ".join("".join(ch for ch in value if ch.isprintable()).split())[:limit]

def _number(value: Any) -> float | None:
    if isinstance(value, bool):
        return None
    try:
        result = float(value)
    except (TypeError, ValueError, OverflowError):
        return None
    return result if math.isfinite(result) else None

def build_learner_context(subject: str, mastery_rows: list[dict[str, Any]] | None, error_rows: list[dict[str, Any]] | None) -> str:
    """Return bounded same-subject skill signals; omit identity and free-form notes."""
    selected_subject = _safe_label(subject, 48).lower()
    if not selected_subject:
        return ""
    low_mastery = []
    already_confident = []
    for row in (mastery_rows or [])[:30]:
        if not isinstance(row, dict) or _safe_label(row.get("subject"), 48).lower() != selected_subject:
            continue
        score, attempts = _number(row.get("mastery_score")), _number(row.get("attempts_total"))
        key = _safe_label(row.get("skill_key"))
        if not key or score is None or not 0 <= score <= 100 or attempts is None:
            continue
        if score < 65 and attempts >= 2:
            low_mastery.append({"skill": key, "mastery_percent": round(score, 2), "attempts": min(int(attempts), 10000)})
        elif score >= 85 and attempts >= 3:
            already_confident.append({"skill": key, "mastery_percent": round(score, 2), "attempts": min(int(attempts), 10000)})
    recurring_errors = []
    for row in (error_rows or [])[:30]:
        if not isinstance(row, dict) or _safe_label(row.get("subject"), 48).lower() != selected_subject:
            continue
        occurrences = _number(row.get("occurrences"))
        key, code = _safe_label(row.get("skill_key")), _safe_label(row.get("error_code"), 32)
        if key and code and occurrences is not None and occurrences >= 2:
            recurring_errors.append({"skill": key, "pattern": code, "occurrences": min(int(occurrences), 10000)})
    summary = {"subject": selected_subject, "revisit_gently": low_mastery[:5], "already_confident": already_confident[:5], "recurring_misconceptions": recurring_errors[:5]}
    if not summary["revisit_gently"] and not summary["already_confident"] and not summary["recurring_misconceptions"]:
        return ""
    return json.dumps(summary, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
