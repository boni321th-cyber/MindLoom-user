"""Safe checkpoint and provider-limit helpers for the live lesson benchmark.

Checkpoint data is evaluation output only. It is not learner history or curriculum.
"""
from __future__ import annotations

import hashlib
import json
import os
import tempfile
from pathlib import Path


def case_id(subject: str, round_number: int, question: str, level: str, language: str) -> str:
    identity = {
        "subject": subject,
        "round": int(round_number),
        "question": question,
        "level": level,
        "language": language,
    }
    encoded = json.dumps(identity, ensure_ascii=False, sort_keys=True).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def atomic_write_json(path: str | Path, payload: dict) -> None:
    destination = Path(path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix=destination.name + ".", suffix=".tmp", dir=str(destination.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            json.dump(payload, stream, ensure_ascii=False, indent=2)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, destination)
    except Exception:
        try:
            os.unlink(temporary)
        except OSError:
            pass
        raise


def load_checkpoint(path: str | Path | None) -> dict:
    if not path:
        return {"checkpoint_version": 1, "cases": {}}
    source = Path(path)
    if not source.exists():
        return {"checkpoint_version": 1, "cases": {}}
    with source.open("r", encoding="utf-8") as stream:
        data = json.load(stream)
    if isinstance(data, dict) and isinstance(data.get("cases"), dict):
        return data
    # Import a previous benchmark report. Only mechanically valid cases are reusable.
    reusable = {}
    for case in data.get("cases", []) if isinstance(data, dict) else []:
        if not isinstance(case, dict):
            continue
        identifier = case.get("case_id") or case_id(
            case.get("subject", ""), case.get("round", 0), case.get("question", ""),
            case.get("level", "beginner"), case.get("language", "English")
        )
        if case.get("teaching_sequence_contract_valid") is True:
            reusable[identifier] = case
    return {"checkpoint_version": 1, "cases": reusable}


def reusable_cases(checkpoint: dict) -> dict:
    cases = checkpoint.get("cases", {}) if isinstance(checkpoint, dict) else {}
    return {
        key: value for key, value in cases.items()
        if isinstance(value, dict) and value.get("teaching_sequence_contract_valid") is True
    }


def classify_provider_error(exc: Exception) -> dict:
    """Return a bounded, non-secret classification; never persist raw exception text."""
    response = getattr(exc, "response", None)
    status = getattr(exc, "status_code", None) or getattr(response, "status_code", None)
    headers = getattr(response, "headers", None) or getattr(exc, "headers", None) or {}
    try:
        retry_after = float(headers.get("retry-after")) if headers.get("retry-after") is not None else None
    except (TypeError, ValueError):
        retry_after = None
    message = str(exc).lower()
    if status == 429:
        if any(term in message for term in ("tokens per day", "token per day", "tpd", "daily token")):
            category = "daily_quota_exhausted"
            scope = "daily"
        elif any(term in message for term in ("tokens per minute", "token per minute", "otpm", "tpm")):
            category = "minute_token_limit"
            scope = "minute"
        else:
            category = "rate_limit"
            scope = "unknown"
    elif status in (400, 401, 403, 404, 422):
        category, scope = "request_rejected", "request"
    else:
        category, scope = "provider_error", "unknown"
    return {
        "category": category,
        "quota_scope": scope,
        "http_status": status if isinstance(status, int) else None,
        "retry_after_seconds": retry_after if retry_after is not None and retry_after >= 0 else None,
    }


def model_token_budgets(level: str) -> dict[str, int]:
    """Conservative output caps; caller may override with a validated JSON env map."""
    defaults = {
        "openai/gpt-oss-120b": {"beginner": 2800, "intermediate": 2400, "advanced": 2000},
        "openai/gpt-oss-20b": {"beginner": 2800, "intermediate": 2400, "advanced": 2000},
        # Observed account OTPM limit was 1,000; leave headroom for provider accounting.
        "qwen/qwen3.8-27b": {"beginner": 850, "intermediate": 800, "advanced": 700},
    }
    budgets = {model: limits[level] for model, limits in defaults.items()}
    raw = os.getenv("MINDLOOM_GROQ_MODEL_TOKEN_BUDGETS", "").strip()
    if raw:
        try:
            overrides = json.loads(raw)
            if isinstance(overrides, dict):
                for model, value in overrides.items():
                    if model in budgets and isinstance(value, int) and 256 <= value <= 8192:
                        budgets[model] = value
        except (ValueError, TypeError):
            pass
    return budgets
