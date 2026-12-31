"""Shared Groq model budget and provider-limit classification policy."""
from __future__ import annotations

import json
import math
import os
import re
import threading
import time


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
    error_body = getattr(exc, "body", None)
    if not isinstance(error_body, dict):
        try:
            error_body = response.json() if response is not None else {}
        except Exception:
            error_body = {}
    if not isinstance(error_body, dict):
        error_body = {}
    provider_error = error_body.get("error", error_body)
    if not isinstance(provider_error, dict):
        provider_error = {}
    diagnostic = {}
    for field in ("code", "type", "param"):
        value = provider_error.get(field)
        if isinstance(value, str) and value.strip():
            diagnostic["provider_" + field] = re.sub(r"[^A-Za-z0-9_.:/-]", "_", value.strip())[:120]
    provider_message = provider_error.get("message")
    if isinstance(provider_message, str) and provider_message.strip():
        safe_message = re.sub(r"(?i)(gsk_[A-Za-z0-9_-]+|sk-[A-Za-z0-9_-]+)", "[REDACTED]", provider_message)
        safe_message = re.sub(r"(?i)\borg_[A-Za-z0-9]+\b", "[REDACTED_ORG]", safe_message)
        diagnostic["provider_message"] = safe_message[:240]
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
        **diagnostic,
    }


DEFAULT_GROQ_MODELS = (
    "openai/gpt-oss-120b",
    "openai/gpt-oss-20b",
    "qwen/qwen3.8-27b",
)


def configured_groq_models() -> list[str]:
    """Return the default model chain or a bounded explicit allowlisted order."""
    raw = os.getenv("MINDLOOM_GROQ_MODELS", "").strip()
    if not raw:
        return list(DEFAULT_GROQ_MODELS)
    allowed = set(DEFAULT_GROQ_MODELS)
    selected = []
    for item in raw.split(","):
        model = item.strip()
        if model in allowed and model not in selected:
            selected.append(model)
    return selected or list(DEFAULT_GROQ_MODELS)


# These are MindLoom's hard per-request safety ceilings, not the model vendors'
# published maximums or estimates of the account's remaining minute quota.
# Qwen's completion cap is bounded by MindLoom's shared TPM envelope, not the model's published maximum.
_MODEL_OUTPUT_CEILINGS = {
    "openai/gpt-oss-120b": 3600,
    "openai/gpt-oss-20b": 3000,
    "qwen/qwen3.8-27b": 3500,
}


def model_token_budgets(level: str) -> dict[str, int]:
    """Return conservative per-model output caps with bounded, ceiling-safe overrides."""
    if level not in ("beginner", "intermediate", "advanced"):
        level = "beginner"
    defaults = {
        "openai/gpt-oss-120b": {"beginner": 3500, "intermediate": 3300, "advanced": 3000},
        "openai/gpt-oss-20b": {"beginner": 3000, "intermediate": 2800, "advanced": 2500},
        "qwen/qwen3.8-27b": {"beginner": 3000, "intermediate": 3000, "advanced": 3000},
    }
    budgets = {model: limits[level] for model, limits in defaults.items()}
    raw = os.getenv("MINDLOOM_GROQ_MODEL_TOKEN_BUDGETS", "").strip()
    if raw:
        try:
            overrides = json.loads(raw)
            if isinstance(overrides, dict):
                for model, value in overrides.items():
                    ceiling = _MODEL_OUTPUT_CEILINGS.get(model)
                    if ceiling and isinstance(value, int) and not isinstance(value, bool) and 256 <= value <= ceiling:
                        budgets[model] = value
        except (ValueError, TypeError):
            pass
    return budgets


def fit_completion_budget(prompt: str, configured_budget: int, *,
                          tpm_limit: int | None = None,
                          reserve_tokens: int | None = None) -> int:
    """Fit output tokens under a conservative prompt+completion TPM envelope.

    Character-based estimation deliberately errs high for mixed Bengali/English
    prompts. The default request envelope leaves headroom for recent account usage
    under the observed 8,000-token/minute ceiling. Set MINDLOOM_GROQ_TPM_BUDGET and
    MINDLOOM_GROQ_TPM_RESERVE when the provider account's published limits differ.
    Returns 0 when no safe request of at least 256 completion tokens fits.
    """
    if not isinstance(configured_budget, int) or isinstance(configured_budget, bool):
        return 0
    if configured_budget < 256 or configured_budget > 8192:
        return 0
    try:
        limit = tpm_limit if tpm_limit is not None else int(os.getenv("MINDLOOM_GROQ_TPM_BUDGET", "5500"))
        reserve = reserve_tokens if reserve_tokens is not None else int(os.getenv("MINDLOOM_GROQ_TPM_RESERVE", "700"))
    except (TypeError, ValueError):
        return 0
    if limit < 512 or reserve < 0 or reserve >= limit:
        return 0
    estimated_prompt_tokens = math.ceil(len(str(prompt or "")) / 2.5)
    available_completion = limit - reserve - estimated_prompt_tokens
    if available_completion < 256:
        return 0
    return min(configured_budget, available_completion)


def estimate_prompt_tokens(prompt: str) -> int:
    """Conservative character-based token estimate for mixed Bengali/English text."""
    return math.ceil(len(str(prompt or "")) / 2.5)


class GroqTokenPacer:
    """Thread-safe per-process model-aware pacing based on reserved prompt+output tokens.

    This prevents concurrent requests in one API worker from bursting through the
    configured TPM envelope. It is intentionally not described as a distributed
    quota lock: serverless instances still share the provider account independently.
    """

    def __init__(self, *, tpm_limit: int | None = None, reserve_tokens: int | None = None,
                 max_wait_seconds: float = 120.0, clock=None, sleep=None):
        self.tpm_limit = tpm_limit
        self.reserve_tokens = reserve_tokens
        self.max_wait_seconds = max_wait_seconds
        self._clock = clock or time.monotonic
        self._sleep = sleep or time.sleep
        self._lock = threading.Lock()
        self._next_allowed: dict[str, float] = {}

    def wait(self, model_name: str, estimated_tokens: int) -> dict:
        if model_name not in DEFAULT_GROQ_MODELS:
            raise ValueError("unsupported_groq_model")
        if isinstance(estimated_tokens, bool) or not isinstance(estimated_tokens, int) or estimated_tokens < 1:
            raise ValueError("estimated_tokens_must_be_positive_integer")
        try:
            limit = self.tpm_limit if self.tpm_limit is not None else int(
                os.getenv("MINDLOOM_GROQ_TPM_BUDGET", "5500")
            )
            reserve = self.reserve_tokens if self.reserve_tokens is not None else int(
                os.getenv("MINDLOOM_GROQ_TPM_RESERVE", "700")
            )
        except (TypeError, ValueError):
            raise ValueError("invalid_groq_tpm_configuration")
        available = limit - reserve
        if limit < 512 or reserve < 0 or available < 256:
            raise ValueError("invalid_groq_tpm_configuration")
        if estimated_tokens > available:
            raise ValueError("request_exceeds_reserved_tpm_budget")

        interval = max(0.25, (estimated_tokens / available) * 60.0)
        with self._lock:
            now = self._clock()
            start_at = max(now, self._next_allowed.get(model_name, now))
            delay = max(0.0, start_at - now)
            self._next_allowed[model_name] = start_at + interval
        if delay > self.max_wait_seconds:
            raise TimeoutError("groq_request_pacing_wait_exceeds_limit")
        if delay:
            self._sleep(delay)
        return {
            "model": model_name,
            "reserved_tokens": estimated_tokens,
            "wait_seconds": round(delay, 3),
            "scheduled_interval_seconds": round(interval, 3),
        }


def model_request_options(model_name: str) -> dict:
    """Return only reasoning parameters supported by the selected Groq model."""
    if model_name in {"openai/gpt-oss-120b", "openai/gpt-oss-20b"}:
        return {"include_reasoning": False, "reasoning_effort": "low"}
    if model_name == "qwen/qwen3.8-27b":
        return {"reasoning_format": "hidden", "reasoning_effort": "none"}
    return {}
