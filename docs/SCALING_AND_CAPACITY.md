# MindLoom Scaling and Capacity Controls

## Current verified boundary

The API's original rate limiter and queue manager are process-local. A process-local
lock protects threads in one Python process only; it does not coordinate separate
Render instances or Vercel serverless invocations. A thread pool is not a durable
distributed job queue. No concurrent-user capacity number is currently certified.

## Shared provider admission control

`src/distributed_limits.py` adds an optional Redis-backed provider admission gate:

- Atomic sliding-window request limit across instances (default 60 requests/minute).
- Atomic provider concurrency semaphore across instances (default 12 active calls).
- Lease release in a `finally` path; Redis lease TTL is a crash-recovery backstop.
- Redis is configured with `MINDLOOM_REDIS_URL`.
- `GET /api/health` reports `provider_capacity.mode` without exposing credentials.
- Without Redis, the API explicitly reports `process_local_fallback`; this is not
  distributed protection.
- Set `MINDLOOM_REQUIRE_DISTRIBUTED_LIMITS=true` to fail closed if Redis is absent
  or unavailable. Do this only after provisioning Redis and validating connectivity.

Both lesson generation and assessment model calls use this gate before each provider operation. Requests
rejected by the provider RPM/concurrency gate receive HTTP 429. If required shared
capacity control is unavailable, generation fails closed with HTTP 503.

## Cost controls still required

Provider token usage is now recorded from provider responses for lesson and assessment calls. With Redis, daily and monthly counters are shared; without it, telemetry is process-local and explicitly non-global. Counters include prompt/completion/total tokens, request counts and model-operation counts. Prompts and student identifiers are not stored.

The request/concurrency gate and token telemetry are not a dollar budget. Accurate cost accounting
requires recording actual provider token usage/model and reconciling it with
provider invoices. Do not infer spend from request count alone. The current
implementation does not yet implement a hard daily/monthly provider spend cap,
automatic provider failover, or per-model token budgeting.

## Durable lesson queue and worker

A Redis-backed RQ queue now provides an optional asynchronous lesson path:

- `POST /api/jobs/lesson` requires a valid authenticated session, consumes the
  normal Free Tier lesson quota, and returns HTTP 202 with a job ID.
- `GET /api/jobs/{job_id}` verifies the job's owner before returning status or
  the finished result. Unknown and other users' jobs both return 404.
- Queue name: `mindloom-lessons`; JSON serialization is used rather than
  RQ's default pickle serializer.
- Job timeout: 150 seconds; successful result retention: 15 minutes; failed
  job retention: 24 hours.
- Worker entrypoint: `python -m src.job_worker`.
- Worker and API must share the same trusted Redis database and
  `MINDLOOM_REDIS_URL`. Run the worker as a separate background service.
- The synchronous `POST /api/lesson` remains supported for existing clients.
- Optional `Idempotency-Key` (8-128 safe characters) on enqueue is scoped to the authenticated owner and canonical request payload; repeat submissions with the same payload return the original job without consuming quota again. Reusing a key with a different payload receives HTTP 409. A concurrent in-flight duplicate receives HTTP 409.
- Completed idempotency mappings are retained for 24 hours. If the RQ job result expires before the mapping, replay returns HTTP 410 rather than silently creating a second job. A crash between enqueue and mapping persistence leaves a short-lived pending reservation (5 minutes); both lesson and assessment retries check the deterministic job ID and recover an already-enqueued job when present. Quota consumption and Redis enqueue are still not a cross-database transaction.
- Queue submission fails with HTTP 503 if Redis is not configured/available;
  it never silently falls back to an in-process queue.

The durable worker now handles lesson generation and assessment generation in separate Redis queues (`mindloom-lessons` and `mindloom-assessments`). Assessment jobs re-check ownership and lesson availability before quota consumption, then generate and persist the five validated questions in the worker. The existing synchronous assessment endpoint remains available. CPU-heavy scientific simulations and media rendering are not yet moved into workers. Failed lesson and assessment jobs currently consume quota at enqueue time. Automatic retry/dead-letter policy is intentionally not enabled until idempotent provider charging and retry semantics are defined. Assessment queue submissions accept an optional owner-scoped idempotency key; see the Assessment enqueue idempotency section below. Configure worker
count and deployment plan only after measuring memory and provider limits.

## Database and load testing

Database connection pooling and query optimization require inspection of the
actual Supabase project limits, PostgREST query plans, connection usage and
traffic patterns. The API currently uses HTTP/PostgREST rather than a direct
PostgreSQL connection pool; do not add PgBouncer settings blindly.

A load test is valid only when run against a controlled staging deployment with
provider spend caps and synthetic accounts. Increase concurrency in stages:
100, 500, 1,000, 5,000 and 10,000. Record p50/p95/p99 latency, throughput,
HTTP 429/5xx rates, provider latency/errors/tokens, CPU, memory, database
latency/connections and cost per successful lesson. Stop automatically when
error rate, latency, resource saturation or spend crosses a predefined guardrail.

## Deployment notes

Install Redis (the Python client is in the base requirements) and set the
Redis URL in the deployment secret store. Start with the non-fail-closed mode,
verify `/api/health` reports `redis_shared`, then enable
`MINDLOOM_REQUIRE_DISTRIBUTED_LIMITS=true`. The repository's Render blueprint
adds the environment variable placeholders but does not provision a paid Redis
service or change the Render plan. Never commit Redis credentials.


## Queue observability and recovery signals

GET /api/health includes an aggregate job_queues section. It reports whether Redis-backed queues are disabled, reachable or unavailable; per-queue queued/started/failed counts; worker count; and heartbeat age/staleness. It never returns job payloads, student identifiers, Redis keys, credentials or exception text. A queue with pending/started work but no visible worker, or a worker heartbeat older than 120 seconds, is marked degraded. These are operational signals, not proof that a worker can complete a lesson.

Failed jobs remain in RQ's failed registry for the configured failure TTL (24 hours). The API deliberately does not expose arbitrary requeue/retry controls: retrying a task after an uncertain provider response could duplicate provider usage or database writes. Operators should inspect the failed job in the protected Redis/RQ operations environment, identify whether side effects completed, and only then recover it. Student-facing job status returns a generic failure message and never exposes stack traces.

A Redis outage or expired job record can still make status temporarily unavailable or return not found; no persistent application-level job ledger or dead-letter reconciliation exists yet.


### Assessment enqueue idempotency

`POST /api/jobs/assessment` accepts the same optional `Idempotency-Key` header contract as lesson enqueue (8–128 safe characters). The mapping is owner-scoped and uses a canonical fingerprint of session ID plus skill key. Repeating the same key and payload returns the original assessment job without consuming quota again; reusing the key with a different payload returns 409; a concurrent pending reservation with the same payload checks the deterministic job ID and returns the existing job if enqueue already completed; a different payload under that pending key returns 409; an expired mapped job returns 410. Requests without a key retain the previous at-least-once submission behavior.

The Redis reservation has a short pending TTL and a 24-hour completed mapping. Assessment job IDs are deterministic for an owner/key pair; when a retry sees a pending reservation it checks that exact job ID and returns the existing job if enqueue had already succeeded. This closes the common lost-response/failed-mapping duplicate window. A crash between quota consumption and enqueue remains outside a cross-system transaction, and a pending reservation can temporarily block a retry when no job exists. Use the same key when retrying an uncertain response. No automatic task retries or public requeue endpoint is enabled.


### Fair worker scheduling

The shared RQ worker now uses RQ's `round_robin` dequeue strategy across the lesson and assessment queues. This avoids strict queue-order priority, so a continuously busy lesson queue does not indefinitely starve assessment jobs (and vice versa). Each worker still executes one job at a time; throughput increases by running additional worker processes, subject to Redis, memory and provider concurrency limits. RQ documents this strategy for multi-queue workers; it is not a latency or capacity guarantee.


Lesson and assessment idempotency now both bind pending reservations to canonical request fingerprints and use deterministic owner/key-derived RQ job IDs. A retry with a matching payload can recover the job if enqueue succeeded but mapping persistence was interrupted; a different payload under the same pending key is rejected with 409.
