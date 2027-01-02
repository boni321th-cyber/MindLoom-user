import pytest
from types import SimpleNamespace

from src.ai_provider_policy import classify_provider_error


@pytest.mark.parametrize(
    "status,category,scope",
    [
        (401, "authentication_error", "credentials"),
        (403, "permission_or_access_denied", "permissions"),
        (404, "model_or_endpoint_not_found", "configuration"),
        (400, "invalid_request", "request"),
        (422, "invalid_request", "request"),
        (429, "rate_limit", "unknown"),
        (503, "provider_server_error", "provider"),
    ],
)
def test_http_statuses_have_distinct_actionable_categories(status, category, scope):
    exc = RuntimeError("private provider detail")
    exc.status_code = status
    result = classify_provider_error(exc)
    assert result["http_status"] == status
    assert result["category"] == category
    assert result["quota_scope"] == scope
    assert "private provider detail" not in str(result)


def test_403_extracts_only_safe_provider_error_identifiers():
    exc = RuntimeError("Forbidden")
    exc.status_code = 403
    exc.body = {
        "error": {
            "code": "model_access_denied",
            "type": "permission_error",
            "message": "do not persist this provider message",
        }
    }
    result = classify_provider_error(exc)
    assert result["category"] == "permission_or_access_denied"
    assert result["provider_code"] == "model_access_denied"
    assert result["provider_type"] == "permission_error"
    assert "message" not in result
    assert "do not persist" not in str(result)


def test_429_daily_quota_is_still_distinguished_from_minute_limit():
    daily = RuntimeError("tokens per day quota exceeded")
    daily.status_code = 429
    minute = RuntimeError("tokens per minute quota exceeded")
    minute.status_code = 429
    assert classify_provider_error(daily)["category"] == "daily_quota_exhausted"
    assert classify_provider_error(minute)["category"] == "minute_token_limit"


def test_status_is_read_from_response_when_exception_does_not_expose_it():
    response = SimpleNamespace(status_code=403, headers={"retry-after": "5"})
    exc = RuntimeError("Forbidden")
    exc.response = response
    result = classify_provider_error(exc)
    assert result["http_status"] == 403
    assert result["category"] == "permission_or_access_denied"
    assert result["retry_after_seconds"] == 5
