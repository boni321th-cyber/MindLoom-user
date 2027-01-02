"""One-token-per-model Groq rate-limit probe for a manual pre-production gate.

Never prints API keys, response bodies, prompts, or generated text. It reports
only model IDs, HTTP status, rate-limit headers, and token usage counters.
"""
from __future__ import annotations

import json
import os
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


def rate_limit_summary(headers) -> dict[str, str | None]:
    """Read only documented quota headers; never dump all response headers."""
    return {
        name: headers.get(name) or headers.get(name.title())
        for name in RATE_LIMIT_HEADERS
    }


def response_summary(model: str, status: int, headers, payload: dict) -> dict:
    usage = payload.get("usage")
    if not isinstance(usage, dict):
        usage = {}
    error = payload.get("error")
    if not isinstance(error, dict):
        error = {}
    return {
        "model": model,
        "http_status": status,
        "rate_limits": rate_limit_summary(headers),
        "usage": {
            key: usage.get(key)
            for key in ("prompt_tokens", "completion_tokens", "total_tokens")
        },
        "provider_error_code": error.get("code") if isinstance(error.get("code"), str) else None,
        "provider_error_type": error.get("type") if isinstance(error.get("type"), str) else None,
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
            "rate_limits": {name: None for name in RATE_LIMIT_HEADERS},
            "usage": {"prompt_tokens": None, "completion_tokens": None, "total_tokens": None},
            "provider_error_code": "network_error",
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


def main() -> None:
    api_key = os.environ.get("GROQ_API_KEY", "").strip()
    if not api_key:
        raise SystemExit("Missing GROQ_API_KEY GitHub Actions secret; no provider request was sent.")

    results = []
    for model, options in MODELS:
        result = probe_model(api_key, model, options)
        results.append(result)
        print(json.dumps(result, ensure_ascii=False, sort_keys=True))

    failures = [item for item in results if item["http_status"] not in (200, 429)]
    missing_headers = [
        item["model"] for item in results
        if not item["rate_limits"].get("x-ratelimit-limit-tokens")
        or not item["rate_limits"].get("x-ratelimit-remaining-tokens")
    ]
    if failures:
        raise SystemExit(
            "Probe could not verify every model; inspect only the sanitized status summaries above."
        )
    if missing_headers:
        raise SystemExit(
            "Groq did not return token-limit headers for: " + ", ".join(missing_headers)
        )
    print("Groq rate-limit probe completed. This is not a lesson-generation test.")
    if any(item["http_status"] == 429 for item in results):
        print("At least one model is currently rate-limited; do not run the production lesson smoke yet.")


if __name__ == "__main__":
    main()
