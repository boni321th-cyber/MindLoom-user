"""Manually verify production voice-job owner isolation with two dedicated test accounts.

This script creates exactly one short-lived voice job for user A. It verifies
that user B receives the same 404 response as an unknown job ID, while user A
can still poll their own job. It never prints credentials or audio.
"""
from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from uuid import uuid4


def require_env(name: str) -> str:
    value = os.environ.get(name, "").strip()
    if not value:
        raise SystemExit(f"Missing required GitHub Actions secret: {name}")
    return value


def request_json(url: str, *, method: str = "GET", payload: dict | None = None,
                 headers: dict[str, str] | None = None) -> tuple[int, dict]:
    body = json.dumps(payload).encode("utf-8") if payload is not None else None
    request = urllib.request.Request(
        url,
        data=body,
        headers=headers or {},
        method=method,
    )
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            raw = response.read().decode("utf-8", errors="replace")
            status = response.status
    except urllib.error.HTTPError as error:
        raw = error.read().decode("utf-8", errors="replace")
        status = error.code
    try:
        result = json.loads(raw) if raw else {}
    except json.JSONDecodeError:
        result = {"_non_json_response": True}
    return status, result if isinstance(result, dict) else {"_unexpected_json_type": True}


def sign_in(supabase_url: str, publishable_key: str, email: str, password: str) -> tuple[str, str]:
    status, result = request_json(
        f"{supabase_url.rstrip('/')}/auth/v1/token?grant_type=password",
        method="POST",
        payload={"email": email, "password": password},
        headers={
            "apikey": publishable_key,
            "Content-Type": "application/json",
        },
    )
    token = result.get("access_token")
    user = result.get("user")
    user_id = user.get("id") if isinstance(user, dict) else None
    if status != 200 or not isinstance(token, str) or not token or not isinstance(user_id, str):
        raise SystemExit(f"Supabase test-account sign-in failed (HTTP {status}); response details redacted.")
    return token, user_id


def main() -> None:
    api_base = os.environ.get(
        "MINDLOOM_API_BASE_URL", "https://mindloom-6uy2.onrender.com"
    ).rstrip("/")
    supabase_url = require_env("SUPABASE_URL")
    publishable_key = require_env("SUPABASE_PUBLISHABLE_KEY")
    email_a = require_env("MINDLOOM_VOICE_TEST_USER_A_EMAIL")
    password_a = require_env("MINDLOOM_VOICE_TEST_USER_A_PASSWORD")
    email_b = require_env("MINDLOOM_VOICE_TEST_USER_B_EMAIL")
    password_b = require_env("MINDLOOM_VOICE_TEST_USER_B_PASSWORD")

    token_a, user_a_id = sign_in(supabase_url, publishable_key, email_a, password_a)
    token_b, user_b_id = sign_in(supabase_url, publishable_key, email_b, password_b)
    if user_a_id == user_b_id:
        raise SystemExit("The two configured credentials resolve to the same Supabase user; no voice job was created.")

    create_status, created = request_json(
        f"{api_base}/api/lesson/voice/jobs",
        method="POST",
        payload={
            "text": "MindLoom voice ownership isolation check.",
            "language": "english",
        },
        headers={
            "Authorization": f"Bearer {token_a}",
            "Content-Type": "application/json",
        },
    )
    job_id = created.get("job_id")
    if create_status != 202 or not isinstance(job_id, str):
        raise SystemExit(f"User A could not create a voice job (HTTP {create_status}); response details redacted.")

    b_status, b_result = request_json(
        f"{api_base}/api/lesson/voice/jobs/{job_id}",
        headers={"Authorization": f"Bearer {token_b}"},
    )
    unknown_id = str(uuid4())
    unknown_status, unknown_result = request_json(
        f"{api_base}/api/lesson/voice/jobs/{unknown_id}",
        headers={"Authorization": f"Bearer {token_b}"},
    )
    if b_status != 404:
        raise SystemExit(f"FAIL: user B received HTTP {b_status} for user A's job; expected uniform 404.")
    if unknown_status != 404 or b_result != unknown_result:
        raise SystemExit("FAIL: cross-user and unknown-job responses are not indistinguishable.")

    a_status, a_result = request_json(
        f"{api_base}/api/lesson/voice/jobs/{job_id}",
        headers={"Authorization": f"Bearer {token_a}"},
    )
    if a_status not in (200, 202, 503):
        raise SystemExit(f"FAIL: owner A could not poll their own job (HTTP {a_status}).")
    if "audio_base64" in b_result or "result" in b_result:
        raise SystemExit("FAIL: user B response exposed voice-job data.")

    print("PASS: user A created and can poll their voice job.")
    print("PASS: user B receives the same 404 as an unknown job ID.")
    print(f"Owner A poll HTTP status: {a_status} (503 means synthesis failed; ownership check still passed).")
    print("No credentials or audio were printed. The test job expires after its configured TTL.")


if __name__ == "__main__":
    main()
