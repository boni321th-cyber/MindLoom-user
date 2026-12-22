"""Shared Groq model budget and provider-limit classification policy."""
from __future__ import annotations

import json
import os


def classify_provider_error(exc: Exception) -> dict:
    """Return bounded provider metadata; never persist raw exception messages."""
    response = getattr(exc, "response", None)
    status = getattr(exc, "status_code", None) or getattr(response, "status_code", None)
    headers = getattr(response, "headers", None) or getattr(exc, "headers", None) or {}
    try:
        retry_after = float(headers.get("retry-after")) if headers.get("retry-after") is not None else None
    except (TypeError, ValueError):
        retry_after = None
    message = str(exc).lower()
    if status == 429 and any(term in message for term in ("tokens per day", "token per day", "tpd", "daily token")):
        category, scope = "daily_quota_exhausted", "daily"
    elif status == 429 and any(term in message for term in ("tokens per minute", "token per minute", "otpm", "tpm")):
        category, scope = "minute_token_limit", "minute"
    elif status == 429:
        category, scope = "rate_limit", "unknown"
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
    """Conservative per-model output caps with bounded, exact-ID overrides."""
    if level not in ("beginner", "intermediate", "advanced"):
        level = "beginner"
    defaults = {
        "openai/gpt-oss-120b": {"beginner": 2800, "intermediate": 2400, "advanced": 2000},
        "openai/gpt-oss-20b": {"beginner": 2800, "intermediate": 2400, "advanced": 2000},
        # Observed account OTPM limit was 1,000; leave headroom for provider accounting.
        "qwen/qwen3.8-27b": {"beginner": 600, "intermediate": 560, "advanced": 520},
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


def model_request_options(model_name: str) -> dict:
    """Return only reasoning parameters supported by the selected Groq model."""
    if model_name in {"openai/gpt-oss-120b", "openai/gpt-oss-20b"}:
        return {"include_reasoning": False}
    if model_name == "qwen/qwen3.8-27b":
        return {"reasoning_format": "hidden", "reasoning_effort": "medium"}
    return {}
