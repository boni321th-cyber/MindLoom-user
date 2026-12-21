"""Configuration and client identification helpers for API rate limiting.

Counters live in Supabase (see supabase/migrations/*_api_rate_limits.sql) so limits
hold across serverless instances. This module only holds pure helpers.
"""
from __future__ import annotations

import hashlib
import ipaddress
import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Limit:
    window_seconds: int
    limit: int
    scope: str  # "minute", "day" or "cooldown"; selects the user-facing message


def _int_env(name: str, default: int, minimum: int = 1, maximum: int = 1_000_000) -> int:
    try:
        value = int((os.getenv(name) or "").strip() or default)
    except ValueError:
        return default
    return max(minimum, min(maximum, value))


def rate_limit_mode() -> str:
    """enforce (default, fails closed), fail_open (allow if the store is down) or off."""
    mode = (os.getenv("MINDLOOM_RATE_LIMIT_MODE") or "enforce").strip().lower()
    return mode if mode in {"enforce", "fail_open", "off"} else "enforce"


def lesson_limits(authenticated: bool) -> list[Limit]:
    prefix = "MINDLOOM_LESSON_USER" if authenticated else "MINDLOOM_LESSON_GUEST"
    per_minute = _int_env(f"{prefix}_PER_MINUTE", 6 if authenticated else 3)
    per_day = _int_env(f"{prefix}_PER_DAY", 100 if authenticated else 20)
    return [Limit(60, per_minute, "minute"), Limit(86400, per_day, "day")]


def assessment_limits() -> list[Limit]:
    limits: list[Limit] = []
    cooldown = _int_env("MINDLOOM_ASSESSMENT_COOLDOWN_SECONDS", 30, minimum=0, maximum=86400)
    if cooldown:
        limits.append(Limit(cooldown, 1, "cooldown"))
    limits.append(Limit(86400, _int_env("MINDLOOM_ASSESSMENT_PER_DAY", 20), "day"))
    return limits


def _normalize_ip(candidate: str | None) -> str:
    text = (candidate or "").strip().strip("[]")
    for attempt in (text, text.rsplit(":", 1)[0] if text.count(":") == 1 else ""):
        try:
            address = ipaddress.ip_address(attempt)
        except ValueError:
            continue
        if address.version == 6:
            if address.ipv4_mapped:
                return str(address.ipv4_mapped)
            # Group IPv6 clients by /64 so rotating host bits does not evade limits.
            return str(ipaddress.ip_network(f"{address}/64", strict=False).network_address)
        return str(address)
    return "unknown"


def client_ip(forwarded_for: str | None, peer: str | None) -> str:
    """Best-effort client address that a caller cannot freely spoof.

    MINDLOOM_TRUSTED_PROXY_HOPS (default 1) is how many proxies we trust in front of
    the API. The Nth entry from the RIGHT of X-Forwarded-For is the address the
    nearest trusted proxy saw; entries to its left are client-controlled and ignored.
    Use 0 when there is no proxy (e.g. local development).
    """
    hops = _int_env("MINDLOOM_TRUSTED_PROXY_HOPS", 1, minimum=0, maximum=10)
    candidate = peer
    if hops and forwarded_for:
        parts = [part.strip() for part in forwarded_for.split(",") if part.strip()]
        if len(parts) >= hops:
            candidate = parts[-hops]
    return _normalize_ip(candidate)


def guest_bucket(ip: str) -> str:
    # Hash the address so raw IPs are not stored in the rate-limit table.
    return "lesson:ip:" + hashlib.sha256(ip.encode("utf-8")).hexdigest()[:32]


def user_bucket(scope: str, user_id: str) -> str:
    return f"{scope}:user:{str(user_id)[:64]}"


def voice_limits(authenticated: bool) -> list[Limit]:
    """Separate TTS budget so playback does not consume lesson-generation quota."""
    prefix = "MINDLOOM_VOICE_USER" if authenticated else "MINDLOOM_VOICE_GUEST"
    per_minute = _int_env(f"{prefix}_PER_MINUTE", 30 if authenticated else 12)
    per_day = _int_env(f"{prefix}_PER_DAY", 300 if authenticated else 100)
    return [Limit(60, per_minute, "minute"), Limit(86400, per_day, "day")]
