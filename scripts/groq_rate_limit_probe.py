"""Safe Groq model-catalog authentication check and optional completion preflight.

The default workflow mode lists models only. It never prints API keys, response
bodies, prompts, or generated text. Completion requests run only when explicitly
selected in the manually dispatched workflow.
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
    return {name: headers.get(name) or headers.get(name.title()) for name in RATE_LIMIT_HEADERS}


def classify_http_status(status: int | None) -> str:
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
    error = payload.get("error")
    if isinstance(error, dict):
        code, error_type = error.get("code"), error.get("type")
    else:
        code, error_type = payload.get("code"), payload.get("type")
    safe_code = code if isinstance(code, str) and SAFE_CODE.fullmatch(code) else None
    safe_type = error_type if isinstance(error_type, str) and SAFE_CODE.fullmatch(error_type) else None
    return safe_code, safe_type


def model_catalog_summary(status: int | None, payload: dict) -> dict:
    """Expose only whether required IDs are visible, never the full response body."""
    available_ids = {
        item.get("id") for item in payload.get("data", [])
        if isinstance(item, dict) and isinstance(item.get("id"), str)
    } if isinstance(payload.get("data"), list) else set()
    required_ids = [model for model, _ in MODELS]
    code, error_type = _safe_provider_error(payload)
    return {
        "http_status": status,
        "classification": classify_http_status(status),
        "model_count": len(available_ids) if status == 200 else None,
        "required_models": {
            model: model in available_ids for model in required_ids
        } if status == 200 else {model: None for model in required_ids},
        "provider_error_code": code,
        "provider_error_type": error_type,
    }


def probe_model_catalog(api_key: str) -> dict:
    request = urllib.request.Request(
        "https://api.groq.com/openai/v1/models",
        headers={"Authorization": f"Bearer {api_key}"},
        method="GET",
    )
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            status = response.status
            raw = response.read(2 * 1024 * 1024)
    except urllib.error.HTTPError as error:
        status = error.code
        raw = error.read(2 * 1024 * 1024)
    except (urllib.error.URLError, TimeoutError):
        return model_catalog_summary(None, {})
    try:
        payload = json.loads(raw.decode("utf-8")) if raw else {}
    except (UnicodeDecodeError, json.JSONDecodeError):
        payload = {}
    return model_catalog_summary(status, payload if isinstance(payload, dict) else {})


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
        "usage": {key: usage.get(key) for key in ("prompt_tokens", "completion_tokens", "total_tokens")},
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
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            status, headers = response.status, response.headers
            raw = response.read(1024 * 1024)
    except urllib.error.HTTPError as error:
        status, headers = error.code, error.headers
        raw = error.read(1024 * 1024)
    except (urllib.error.URLError, TimeoutError):
        return {
            "model": model, "http_status": None, "classification": "network_error",
            "rate_limits": {name: None for name in RATE_LIMIT_HEADERS},
            "usage": {"prompt_tokens": None, "completion_tokens": None, "total_tokens": None},
            "provider_error_code": None, "provider_error_type": None, "quota_available": False,
        }
    try:
        data = json.loads(raw.decode("utf-8")) if raw else {}
    except (UnicodeDecodeError, json.JSONDecodeError):
        data = {}
    return response_summary(model, status, headers, data if isinstance(data, dict) else {})


def failed_models(results: list[dict]) -> list[str]:
    return [item["model"] for item in results if item.get("http_status") != 200]


def main() -> None:
    api_key = os.environ.get("GROQ_API_KEY", "").strip()
    if not api_key:
        raise SystemExit("Missing GROQ_API_KEY GitHub Actions secret; no provider request was sent.")

    mode = os.environ.get("GROQ_PROBE_MODE", "auth_only").strip()
    if mode not in {"auth_only", "completion"}:
        raise SystemExit("Invalid GROQ_PROBE_MODE; choose auth_only or completion.")

    catalog = probe_model_catalog(api_key)
    print(json.dumps({"check": "model_catalog_authentication", **catalog}, sort_keys=True))
    if catalog["http_status"] != 200:
        raise SystemExit("Authentication/model-catalog check failed; no completion request was sent.")
    missing = [model for model, visible in catalog["required_models"].items() if not visible]
    if missing:
        raise SystemExit("Required models not visible to this API key: " + ", ".join(missing))
    if mode == "auth_only":
        print("Groq API key authenticated and all configured model IDs are visible. No completion request was sent.")
        return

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
        raise SystemExit("Completion preflight blocked; non-200 models: " + ", ".join(failures))
    if missing_headers:
        raise SystemExit("Groq did not return token-limit headers for: " + ", ".join(missing_headers))
    print("Groq completion preflight passed for every configured model. This is not a lesson-generation test.")


if __name__ == "__main__":
    main()
