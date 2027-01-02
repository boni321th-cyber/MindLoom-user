"""One-token-per-model Groq rate-limit probe for a manual pre-production gate.

Never prints API keys, response bodies, prompts, or generated text. It reports
only model IDs, HTTP status, a safe status classification, quota headers, and
token usage counters.
"""
from __future__ import annotations

import json
import os
import re
import urllib.error
import urllib.request


MODELS = (
    ("openai/gpt-oss-120b", {"include_reasoning": False, "reasoning_effort": "low"}),
    ("openai/gpt-oss-20b", {"include_reasoning": False, "reasoning_effort": "low"}),
    ("qwen/qwen3.8-27b", {"reasoning_format": "hidden", "reasoning_effort": "none"}),
)
RATE_LIMIT_HEADERS = (
    "x-ratelimit-limit-requests",
    "x-ratelimit-remaining-requests",
    "x-ratelimit-limit-tokens",
    "x-ratelimit-remaining-tokens",
    "x-ratelimit-reset-requests",
    "x-ratelimit-reset-tokens",
    "retry-after",
)
SAFE_CODE = re.compile(r"^[a-zA-Z0-9_.-]{1,80}$")


def rate_limit_summary(headers) -> dict[str, str | None]:
    """Read only documented quota headers; never dump all response headers."""
    return {
        name: headers.get(name) or headers.get(name.title())
        for name in RATE_LIMIT_HEADERS
    }


def classify_http_status(status: int | None) -> str:
    """Classify transport outcomes without guessing the provider's root cause."""
    if status is None:
        return "network_error"
    if status == 200:
        return "success"
    if status == 401:
        return "authentication_error"
    if status == 403:
        return "permission_or_access_denied"
    if status == 404:
        return "model_or_endpoint_not_found"
    if status == 429:
        return "rate_limit_or_quota_exceeded"
    if 500 <= status <= 599:
        return "provider_server_error"
    if 400 <= status <= 499:
        return "request_rejected"
    return "unexpected_http_status"


def _safe_provider_error(payload: dict) -> tuple[str | None, str | None]:
    """Extract only short identifier fields; never include provider messages."""
    error = payload.get("error")
    if isinstance(error, dict):
        code = error.get("code")
        error_type = error.get("type")
    elif isinstance(error, str):
        code = None
        error_type = None
    else:
        code = payload.get("code")
        error_type = payload.get("type")

    safe_code = code if isinstance(code, str) and SAFE_CODE.fullmatch(code) else None
    safe_type = (
        error_type
        if isinstance(error_type, str) and SAFE_CODE.fullmatch(error_type)
        else None
    )
    return safe_code, safe_type


def response_summary(model: str, status: int, headers, payload: dict) -> dict:
    usage = payload.get("usage")
    if not isinstance(usage, dict):
        usage = {}
    error_code, error_type = _safe_provider_error(payload)
    return {
        "model": model,
        "http_status": status,
        "classification": classify_http_status(status),
        "rate_limits": rate_limit_summary(headers),
        "usage": {
            key: usage.get(key)
            for key in ("prompt_tokens", "completion_tokens", "total_tokens")
        },
        "provider_error_code": error_code,
        "provider_error_type": error_type,
        "quota_available": status == 200,
    }


def probe_model(api_key: str, model: str, options: dict) -> dict:
    payload = {
        "model": model,
        "messages": [{"role": "user", "content": "Reply with only the digit 1."}],
        "temperature": 0,
        "max_completion_tokens": 8,
        **options,
    }
    request = urllib.request.Request(
        "https://api.groq.com/openai/v1/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            status = response.status
            headers = response.headers
            raw = response.read(1024 * 1024)
    except urllib.error.HTTPError as error:
        status = error.code
        headers = error.headers
        raw = error.read(1024 * 1024)
    except (urllib.error.URLError, TimeoutError):
        return {
            "model": model,
            "http_status": None,
            "classification": "network_error",
            "rate_limits": {name: None for name in RATE_LIMIT_HEADERS},
            "usage": {"prompt_tokens": None, "completion_tokens": None, "total_tokens": None},
            "provider_error_code": None,
            "provider_error_type": None,
            "quota_available": False,
        }

    try:
        data = json.loads(raw.decode("utf-8")) if raw else {}
    except (UnicodeDecodeError, json.JSONDecodeError):
        data = {}
    if not isinstance(data, dict):
        data = {}
    return response_summary(model, status, headers, data)


def failed_models(results: list[dict]) -> list[str]:
    """Fail closed: every configured production model must answer HTTP 200."""
    return [item["model"] for item in results if item.get("http_status") != 200]


def main() -> None:
    api_key = os.environ.get("GROQ_API_KEY", "").strip()
    if not api_key:
        raise SystemExit("Missing GROQ_API_KEY GitHub Actions secret; no provider request was sent.")

    results = []
    for model, options in MODELS:
        result = probe_model(api_key, model, options)
        results.append(result)
        print(json.dumps(result, ensure_ascii=False, sort_keys=True))

    failures = failed_models(results)
    missing_headers = [
        item["model"] for item in results
        if not item["rate_limits"].get("x-ratelimit-limit-tokens")
        or not item["rate_limits"].get("x-ratelimit-remaining-tokens")
    ]
    if failures:
        raise SystemExit(
            "Preflight blocked: every production model must return HTTP 200; unavailable models: "
            + ", ".join(failures)
        )
    if missing_headers:
        raise SystemExit(
            "Groq did not return token-limit headers for: " + ", ".join(missing_headers)
        )
    print("Groq rate-limit preflight passed for every configured model. This is not a lesson-generation test.")


if __name__ == "__main__":
    main()
