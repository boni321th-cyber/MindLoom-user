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
from rq.registry import FailedJobRegistry, StartedJobRegistry
from rq.worker import Worker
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
    token = "pending:" + uuid.uuid4().hex + ":" + payload_fingerprint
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
    if value.startswith("pending:"):
        pending_parts = value.split(":", 2)
        if len(pending_parts) == 3 and pending_parts[2] != payload_fingerprint:
            return {"state": "conflict"}
        return {"state": "pending", "candidate_job_id": digest[:32]}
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


def enqueue_lesson_job(payload: dict[str, Any], owner_id: str, job_id: str | None = None) -> Job:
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
        job_id=job_id,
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



def reserve_assessment_idempotency(owner_id: str, idempotency_key: str, payload_fingerprint: str) -> dict[str, str]:
    """Reserve an owner-scoped assessment idempotency key or return its prior job."""
    if not owner_id or not idempotency_key:
        raise RuntimeError("Invalid idempotency identity.")
    digest = hashlib.sha256(
        (owner_id + "\\0" + idempotency_key).encode("utf-8")
    ).hexdigest()
    redis_key = f"{os.getenv('MINDLOOM_REDIS_PREFIX', 'mindloom:prod')}:assessment:idempotency:{digest}"
    if not re.fullmatch(r"[0-9a-f]{64}", payload_fingerprint):
        raise RuntimeError("Invalid idempotency payload fingerprint.")
    token = "pending:" + uuid.uuid4().hex + ":" + payload_fingerprint
    client = _connection()
    if client.set(redis_key, token, nx=True, ex=_IDEMPOTENCY_PENDING_TTL_SECONDS):
        return {"state": "reserved", "redis_key": redis_key, "token": token,
                "payload_fingerprint": payload_fingerprint, "candidate_job_id": digest[:32]}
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
    if value.startswith("pending:"):
        pending_parts = value.split(":", 2)
        if len(pending_parts) == 3 and pending_parts[2] != payload_fingerprint:
            return {"state": "conflict"}
        return {"state": "pending", "candidate_job_id": digest[:32]}
    return {"state": "pending"}


def complete_assessment_idempotency(reservation: dict[str, str], job_id: str) -> bool:
    """Atomically map the caller's assessment reservation to its RQ job."""
    client = _connection()
    return bool(client.eval(
        _IDEMPOTENCY_COMPLETE_SCRIPT, 1, reservation["redis_key"],
        reservation["token"], "job:" + job_id + ":" + reservation["payload_fingerprint"],
        _IDEMPOTENCY_TTL_SECONDS,
    ))


def release_assessment_idempotency(reservation: dict[str, str]) -> None:
    """Release only the assessment reservation owned by this request."""
    try:
        _connection().eval(
            _IDEMPOTENCY_RELEASE_SCRIPT, 1,
            reservation["redis_key"], reservation["token"],
        )
    except Exception:
        # The pending reservation has a short TTL and self-expires.
        pass

def enqueue_assessment_job(session_id: str, skill_key: str | None, owner_id: str, job_id: str | None = None) -> Job:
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
        job_id=job_id,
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


def job_queue_health() -> dict[str, Any]:
    """Return aggregate queue depth and worker heartbeat health without job payloads."""
    redis_url = os.getenv("MINDLOOM_REDIS_URL", "").strip()
    if not redis_url:
        return {"status": "disabled", "redis_configured": False,
                "queues": {}, "worker_count": 0, "stale_worker_count": 0}
    connection = None
    try:
        from datetime import datetime, timezone

        connection = _connection()
        queues: dict[str, Any] = {}
        total_queued = total_started = total_failed = 0
        for name in (QUEUE_NAME, ASSESSMENT_QUEUE_NAME):
            queue = Queue(name, connection=connection, serializer=JSONSerializer)
            queued = int(queue.count)
            started = int(StartedJobRegistry(queue=queue).count)
            failed = int(FailedJobRegistry(queue=queue).count)
            queues[name] = {"queued": queued, "started": started, "failed": failed}
            total_queued += queued
            total_started += started
            total_failed += failed

        workers = Worker.all(connection=connection)
        now = datetime.now(timezone.utc)
        heartbeat_ages: list[int] = []
        for worker in workers:
            heartbeat = getattr(worker, "last_heartbeat", None)
            if heartbeat is None:
                continue
            if heartbeat.tzinfo is None:
                heartbeat = heartbeat.replace(tzinfo=timezone.utc)
            heartbeat_ages.append(max(0, int((now - heartbeat).total_seconds())))
        stale_workers = sum(age > 120 for age in heartbeat_ages)
        active_workers = sum(age <= 120 for age in heartbeat_ages)
        status = "ready"
        if (total_queued > 0 or total_started > 0) and active_workers == 0:
            status = "degraded"
        elif stale_workers:
            status = "degraded"
        return {
            "status": status, "redis_configured": True, "queues": queues,
            "worker_count": active_workers, "stale_worker_count": stale_workers,
            "oldest_heartbeat_age_seconds": max(heartbeat_ages) if heartbeat_ages else None,
            "totals": {"queued": total_queued, "started": total_started, "failed": total_failed},
        }
    except Exception:
        return {"status": "unavailable", "redis_configured": True,
                "queues": {}, "worker_count": 0, "stale_worker_count": 0}
    finally:
        if connection is not None:
            try:
                connection.close()
            except Exception:
                pass
