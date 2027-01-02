"""Verify production voice-job owner isolation and completed audio payload integrity.

This script creates exactly one short-lived production voice job for user A.
It verifies that user B receives the same 404 response as an unknown job ID,
then waits for user A's job to complete and validates the returned audio bytes
and alignment metadata without printing credentials or audio.
"""
from __future__ import annotations

import base64
import binascii
import json
import math
import os
import time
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


def _has_audio_signature(audio: bytes, mime: str) -> bool:
    if mime in {"audio/mpeg", "audio/mp3"}:
        return audio.startswith(b"ID3") or (
            len(audio) >= 2 and audio[0] == 0xFF and (audio[1] & 0xE0) == 0xE0
        )
    if mime in {"audio/wav", "audio/x-wav"}:
        return len(audio) >= 12 and audio[:4] == b"RIFF" and audio[8:12] == b"WAVE"
    return False


def validate_completed_audio_result(result: dict, expected_locale: str | None = None) -> dict:
    """Validate a completed voice result without returning or printing audio bytes."""
    if result.get("ok") is not True:
        raise ValueError("completed voice result did not declare ok=true")

    encoded = result.get("audio_base64")
    if not isinstance(encoded, str) or not encoded:
        raise ValueError("completed voice result has no audio payload")
    try:
        audio = base64.b64decode(encoded, validate=True)
    except (binascii.Error, ValueError) as exc:
        raise ValueError("completed voice result contains invalid base64 audio") from exc
    if len(audio) < 128:
        raise ValueError("audio payload is unexpectedly small")

    mime = result.get("audio_mime")
    if not isinstance(mime, str) or not _has_audio_signature(audio, mime):
        raise ValueError("audio container signature does not match its MIME type")

    provider = result.get("voice_provider")
    model = result.get("voice_model")
    locale = result.get("voice_locale")
    if not all(isinstance(value, str) and value.strip() and value != "unknown"
               for value in (provider, model, locale)):
        raise ValueError("voice provider/model/locale metadata is missing")
    if expected_locale is not None and locale != expected_locale:
        raise ValueError(f"voice locale mismatch: expected {expected_locale}")

    alignment_complete = result.get("alignment_complete")
    boundaries = result.get("word_boundaries")
    if not isinstance(alignment_complete, bool) or not isinstance(boundaries, list):
        raise ValueError("alignment metadata has an invalid shape")
    for boundary in boundaries:
        if not isinstance(boundary, dict):
            raise ValueError("word boundary is not an object")
        start, end, text = boundary.get("start"), boundary.get("end"), boundary.get("text")
        if (
            isinstance(start, bool) or not isinstance(start, (int, float))
            or isinstance(end, bool) or not isinstance(end, (int, float))
            or not math.isfinite(float(start)) or not math.isfinite(float(end))
            or start < 0 or end <= start
            or not isinstance(text, str) or not text.strip()
        ):
            raise ValueError("word boundary has invalid timing or text")
    if alignment_complete and not boundaries:
        raise ValueError("alignment is marked complete but contains no word boundaries")

    return {
        "audio_mime": mime,
        "audio_bytes": len(audio),
        "voice_provider": provider,
        "voice_model": model,
        "voice_locale": locale,
        "alignment_complete": alignment_complete,
        "word_boundary_count": len(boundaries),
    }


def poll_for_completed_audio(api_base: str, job_id: str, token: str,
                             timeout_seconds: int = 30,
                             expected_locale: str | None = None) -> dict:
    deadline = time.monotonic() + timeout_seconds
    while time.monotonic() < deadline:
        status, result = request_json(
            f"{api_base}/api/lesson/voice/jobs/{job_id}",
            headers={"Authorization": f"Bearer {token}"},
        )
        if status == 200:
            try:
                return validate_completed_audio_result(result, expected_locale=expected_locale)
            except ValueError as exc:
                raise SystemExit(f"FAIL: owner job returned invalid audio result ({exc}).") from exc
        if status == 202:
            time.sleep(1)
            continue
        if status == 503:
            raise SystemExit("FAIL: owner voice job completed with synthesis failure (HTTP 503); details redacted.")
        raise SystemExit(f"FAIL: owner could not retrieve voice job (HTTP {status}).")
    raise SystemExit(f"FAIL: voice job did not complete within {timeout_seconds} seconds.")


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
            "text": "বাংলাদেশের রাজধানী ঢাকা।",
            "language": "bengali",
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
    if "audio_base64" in b_result or "result" in b_result:
        raise SystemExit("FAIL: user B response exposed voice-job data.")

    metadata = poll_for_completed_audio(api_base, job_id, token_a, expected_locale="bn-BD")
    print("PASS: user A created and retrieved a completed voice job.")
    print("PASS: user B receives the same 404 as an unknown job ID.")
    print(
        f"PASS: audio payload validated ({metadata['audio_mime']}, "
        f"{metadata['audio_bytes']} bytes; provider={metadata['voice_provider']}, "
        f"model={metadata['voice_model']}, locale={metadata['voice_locale']})."
    )
    print(
        f"Alignment complete: {metadata['alignment_complete']}; "
        f"word boundaries: {metadata['word_boundary_count']}."
    )
    print("No credentials or audio were printed. The test job expires after its configured TTL.")


if __name__ == "__main__":
    main()
