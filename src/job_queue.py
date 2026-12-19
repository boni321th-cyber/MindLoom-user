"""Redis-backed RQ queue for durable asynchronous lesson generation."""
from __future__ import annotations

import hashlib
import os
import re
import uuid
from typing import Any

from redis import Redis
from rq import Queue
from rq.job import Job
from rq.serializers import JSONSerializer

QUEUE_NAME = "mindloom-lessons"
ASSESSMENT_QUEUE_NAME = "mindloom-assessments"
JOB_TIMEOUT_SECONDS = 150
RESULT_TTL_SECONDS = 900
FAILURE_TTL_SECONDS = 86400


def _connection() -> Redis:
    url = os.getenv("MINDLOOM_REDIS_URL", "").strip()
    if not url:
        raise RuntimeError("Asynchronous lesson jobs require MINDLOOM_REDIS_URL.")
    client = Redis.from_url(
        url, decode_responses=False, socket_connect_timeout=2,
        socket_timeout=2, health_check_interval=30,
    )
    try:
        client.ping()
    except Exception as exc:
        raise RuntimeError("The asynchronous job queue is temporarily unavailable.") from exc
    return client


def check_lesson_queue() -> None:
    """Fail early before quota consumption if the shared queue is unavailable."""
    _connection().close()


def _queue() -> Queue:
    return Queue(
        QUEUE_NAME, connection=_connection(), serializer=JSONSerializer,
        default_timeout=JOB_TIMEOUT_SECONDS,
    )


_IDEMPOTENCY_TTL_SECONDS = 86400
_IDEMPOTENCY_PENDING_TTL_SECONDS = 300
_IDEMPOTENCY_COMPLETE_SCRIPT = """
if redis.call('GET', KEYS[1]) ~= ARGV[1] then return 0 end
redis.call('SET', KEYS[1], ARGV[2], 'EX', tonumber(ARGV[3]))
return 1
"""
_IDEMPOTENCY_RELEASE_SCRIPT = """
if redis.call('GET', KEYS[1]) == ARGV[1] then
  return redis.call('DEL', KEYS[1])
end
return 0
"""


def reserve_lesson_idempotency(owner_id: str, idempotency_key: str, payload_fingerprint: str) -> dict[str, str]:
    """Reserve a user-scoped idempotency key or return its existing job mapping."""
    if not owner_id or not idempotency_key:
        raise RuntimeError("Invalid idempotency identity.")
    digest = hashlib.sha256(
        (owner_id + "\\0" + idempotency_key).encode("utf-8")
    ).hexdigest()
    redis_key = f"{os.getenv('MINDLOOM_REDIS_PREFIX', 'mindloom:prod')}:lesson:idempotency:{digest}"
    if not re.fullmatch(r"[0-9a-f]{64}", payload_fingerprint):
        raise RuntimeError("Invalid idempotency payload fingerprint.")
    token = "pending:" + uuid.uuid4().hex
    client = _connection()
    if client.set(redis_key, token, nx=True, ex=_IDEMPOTENCY_PENDING_TTL_SECONDS):
        return {"state": "reserved", "redis_key": redis_key, "token": token,
                "payload_fingerprint": payload_fingerprint}
    current = client.get(redis_key)
    if current is None:
        raise RuntimeError("Idempotency reservation expired; retry the request.")
    value = current.decode("utf-8") if isinstance(current, bytes) else str(current)
    if value.startswith("job:"):
        parts = value.split(":", 2)
        if len(parts) != 3 or not re.fullmatch(r"[0-9a-f]{32}", parts[1]):
            raise RuntimeError("Stored idempotency mapping is malformed.")
        if parts[2] != payload_fingerprint:
            return {"state": "conflict"}
        return {"state": "existing", "job_id": parts[1]}
    return {"state": "pending"}


def complete_lesson_idempotency(reservation: dict[str, str], job_id: str) -> bool:
    """Atomically replace this caller's reservation with its created job ID."""
    client = _connection()
    return bool(client.eval(
        _IDEMPOTENCY_COMPLETE_SCRIPT, 1, reservation["redis_key"],
        reservation["token"], "job:" + job_id + ":" + reservation["payload_fingerprint"],
        _IDEMPOTENCY_TTL_SECONDS,
    ))


def release_lesson_idempotency(reservation: dict[str, str]) -> None:
    """Release only the reservation owned by this request."""
    try:
        _connection().eval(
            _IDEMPOTENCY_RELEASE_SCRIPT, 1,
            reservation["redis_key"], reservation["token"],
        )
    except Exception:
        # The pending reservation has a short TTL and will self-expire.
        pass


def enqueue_lesson_job(payload: dict[str, Any], owner_id: str) -> Job:
    """Enqueue a JSON-safe lesson request with a server-generated opaque ID."""
    if not isinstance(payload, dict) or not isinstance(owner_id, str) or not owner_id:
        raise RuntimeError("Invalid asynchronous lesson job payload.")
    queue = _queue()
    job = queue.enqueue_call(
        func="src.job_tasks.generate_lesson_job",
        args=(payload, owner_id),
        timeout=JOB_TIMEOUT_SECONDS,
        result_ttl=RESULT_TTL_SECONDS,
        failure_ttl=FAILURE_TTL_SECONDS,
        meta={"owner_id": owner_id},
    )
    return job


def fetch_lesson_job(job_id: str) -> Job | None:
    """Fetch only from the lesson queue's Redis connection."""
    try:
        return Job.fetch(job_id, connection=_connection(), serializer=JSONSerializer)
    except Exception as exc:
        # RQ raises NoSuchJobError for missing jobs; distinguish it from Redis outages.
        from rq.exceptions import NoSuchJobError
        if isinstance(exc, NoSuchJobError):
            return None
        raise RuntimeError("The asynchronous job queue is temporarily unavailable.") from exc


def _assessment_queue() -> Queue:
    return Queue(
        ASSESSMENT_QUEUE_NAME, connection=_connection(), serializer=JSONSerializer,
        default_timeout=JOB_TIMEOUT_SECONDS,
    )


def check_assessment_queue() -> None:
    """Fail early before consuming quota if the assessment queue is unavailable."""
    _connection().close()


def enqueue_assessment_job(session_id: str, skill_key: str | None, owner_id: str) -> Job:
    """Queue an owner-scoped assessment task without passing access tokens."""
    if not isinstance(session_id, str) or not isinstance(owner_id, str) or not owner_id:
        raise RuntimeError("Invalid asynchronous assessment job payload.")
    return _assessment_queue().enqueue_call(
        func="src.job_tasks.generate_assessment_job",
        args=(session_id, skill_key, owner_id),
        timeout=JOB_TIMEOUT_SECONDS,
        result_ttl=RESULT_TTL_SECONDS,
        failure_ttl=FAILURE_TTL_SECONDS,
        meta={"owner_id": owner_id},
    )


def fetch_assessment_job(job_id: str) -> Job | None:
    """Fetch only from the assessment queue's Redis connection."""
    try:
        return Job.fetch(job_id, connection=_connection(), serializer=JSONSerializer)
    except Exception as exc:
        from rq.exceptions import NoSuchJobError
        if isinstance(exc, NoSuchJobError):
            return None
        raise RuntimeError("The asynchronous assessment queue is temporarily unavailable.") from exc
