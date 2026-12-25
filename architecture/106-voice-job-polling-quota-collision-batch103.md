# 106 — Voice Job Polling Quota Collision & Client Backoff Audit

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 103  
**Document ID:** MINDLOOM-VOICE-POLL-106  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — source-level defect analysis; no code/test change  
**Repository:** boni321th-cyber/MindLoom-user  
**Source:** main 56bb17cee4f6416a10aa33e1bd8664a921ac86aa  
**Scope:** verify the interaction between voice job polling cadence, authenticated voice rate limits, API RPC writes, and client job state handling.  
**Change type:** Documentation only. No application code, tests, dependencies, database, merge or deployment changed.

---

## 0. Executive finding

A concrete voice-job reliability defect exists in current main.

Frontend polling:
- after POST /api/lesson/voice/jobs returns 202, app/page.tsx polls GET /api/lesson/voice/jobs/{job_id};
- it waits a fixed 800 milliseconds between polls;
- it continues for up to 300 seconds.

API polling:
- GET uses _authenticated_voice_user;
- that helper applies voice_limits(True) to the user_bucket("voice", user_id);
- voice_limits(True) is 30 requests per 60 seconds and 300 requests per 24 hours;
- the same bucket is used by synchronous synthesis, async job creation and job polling.

Therefore the polling loop can consume the synthesis quota and hit the rate limit before a long-running job finishes.

With an 800 ms interval:
- approximately 75 poll requests/minute are attempted;
- the shared rate bucket allows 30 total requests/60 seconds, including job creation and any other voice requests;
- the limit can be reached in roughly 24 seconds or sooner depending on other requests;
- the 5-minute frontend deadline would attempt up to about 375 polls if no other limit stopped it.

When GET returns 429, the frontend treats it as a non-202 terminal response, breaks the polling loop, and then throws an error because response.ok is false. The TTS background task may continue, but the learner is told voice generation failed.

This is a source-level high-priority reliability issue. No runtime reproduction was performed.

---

## 1. Source evidence

### 1.1 Frontend polling

Source: app/page.tsx, current main, voice preparation loop.

Observed:
- POST voice job;
- if response status is 202 and job_id exists, start polling;
- deadline = Date.now() + 300_000;
- fixed delay = 800 ms;
- GET job status;
- if response status is not 202, break;
- if still 202 after deadline, show timeout;
- if any non-OK response, show generic voice-generation error.

No Retry-After or retry_after_ms handling is present in the inspected loop. No exponential backoff or jitter is present.

### 1.2 API shared limiter

Source: api/index.py and src/api_rate_limit.py.

The helper _authenticated_voice_user:
1. authenticates the user;
2. calls _enforce_user_rate_limits(voice_limits(True), bucket=user_bucket("voice", user_id));
3. returns the user ID.

It is used by:
- POST /api/lesson/voice;
- POST /api/lesson/voice/jobs;
- GET /api/lesson/voice/jobs/{job_id}.

The authenticated voice limits in src/api_rate_limit.py:
- 30 requests per 60 seconds;
- 300 requests per 24 hours.

The shared Postgres RPC consumes each configured window. Polling is therefore counted against both generation windows.

### 1.3 API rate-limit persistence

The rate limiter uses a server-side Postgres RPC and per-user bucket. This gives shared accounting across API instances, but every poll also performs rate-limit database work. With two configured windows, each poll can produce two RPC calls/upserts in addition to the job status lookup.

This is an additional database load multiplier.

---

## 2. Failure sequence

1. User starts one voice job; POST consumes one voice quota request.
2. TTS job is queued in FastAPI BackgroundTasks.
3. Frontend polls every 800 ms.
4. Each GET consumes the same voice quota.
5. At the shared 30/minute threshold, API returns 429.
6. Frontend sees status !=202 and exits the polling loop.
7. Because 429 is not OK, it throws the generic voice error.
8. The background task may still be generating or may later complete.
9. The learner has no successful playback path from that client attempt, despite the job possibly completing.
10. Further retries may also be rate-limited by the daily bucket.

This can happen even when the provider is healthy and the job is making progress.

---

## 3. Severity and affected behavior

| Area | Impact |
|---|---|
| Long TTS jobs | likely premature 429 before completion |
| Large lesson narration | higher probability of hitting the limit |
| Multiple voice jobs | one job's polling consumes quota for other jobs |
| Daily quota | repeated status polls can exhaust 300/day |
| Multi-instance API | shared Postgres bucket correctly shares the problem across instances |
| Database load | two rate-limit RPC calls per poll plus job lookup |
| Learner UX | background job may succeed but frontend reports failure |
| Retry behavior | user retries may be blocked by already-consumed quota |

The exact failure threshold depends on other requests in the user's bucket. The 24-second estimate assumes no other voice traffic and one initial POST.

---

## 4. Required correction design

### 4.1 Separate quota classes

Do not use one bucket for all voice actions.

- voice_generate: synchronous and asynchronous synthesis creation; consumes provider-cost quota.
- voice_job_create: optional stricter creation/abuse limit if distinct from voice_generate.
- voice_poll: status reads only; must not consume synthesis daily allowance.
- voice_cancel: separate low-frequency mutation throttle if cancellation is added.

The poll bucket may have a per-minute request throttle to protect the database, but it must not decrement the voice generation daily budget.

### 4.2 Server-directed polling

GET 202 responses should include:
- Retry-After HTTP header;
- optionally retry_after_ms in JSON;
- job status phase;
- updated_at or monotonic progress version.

The client must:
- respect Retry-After;
- use exponential backoff with jitter when the server does not provide a delay;
- stop polling on cancellation/unmount;
- treat 429 as retryable only when Retry-After is present and deadline remains;
- distinguish terminal 4xx/5xx from temporary throttling;
- not convert every non-202 response into a terminal failure without examining status.

Do not hardcode a universal polling interval until measured job completion distribution and database capacity are known.

### 4.3 Reduce polling cost

Options to evaluate:
- conditional GET using ETag/If-None-Match or a job version;
- status endpoint that avoids writes;
- Supabase Realtime subscription if owner-scoped RLS and plan limits are verified;
- long-poll/SSE only if hosting lifecycle and connection budgets support it.

Realtime is not automatically safer; it requires verified RLS and correct owner policies.

### 4.4 Preserve one synthesis budget across sync and async

Synchronous and asynchronous creation should share the same provider-cost quota so users cannot bypass limits by switching endpoints.

Polling must be excluded from that provider-cost bucket.

---

## 5. Required regression tests

### API tests
1. One voice generation request consumes generation quota.
2. 100 authenticated job polls do not decrement generation daily quota.
3. Poll requests consume only the poll bucket.
4. Poll rate limit returns 429 with Retry-After.
5. Generation endpoint still returns 429 after its actual generation quota is exhausted.
6. Cross-user job poll returns 404 and does not reveal job existence.
7. Unknown job IDs are rate-limited before expensive lookup.
8. Polling does not mutate job state or extend job expiry unintentionally.

### Frontend tests
1. 202 responses honor Retry-After.
2. 429 with Retry-After does not immediately mark the job failed.
3. Terminal 4xx stops polling and reports the correct error.
4. Temporary 5xx/network errors use bounded retry/backoff.
5. 5-minute deadline is respected without unbounded request loops.
6. Cancellation/unmount aborts current poll and prevents future polls.
7. Successful completion after a prior 429 can still be retrieved.

### Load tests
- measure DB RPC calls per completed voice job;
- compare fixed 800 ms polling with server-directed backoff;
- measure poll requests/job, p95 completion detection lag and DB CPU;
- test multiple simultaneous jobs for one user;
- confirm polling cannot starve generation requests.

---

## 6. Other quota and lifecycle issues to keep separate

This finding does not resolve:
- FastAPI BackgroundTasks durability;
- thread/native hard cancellation;
- no queue lease/recovery;
- no audio output cap before synthesis;
- base64 audio response amplification;
- guest voice product decision;
- job retention and owner-scoped live Supabase migration verification.

Do not confuse poll-quota correction with durable job processing.

---

## 7. Acceptance gate

The polling defect is resolved only when:
- GET polling no longer consumes synthesis generation quota;
- client respects server-directed backoff;
- 100-poll regression test passes;
- frontend can recover from transient 429 without falsely failing the job;
- load test confirms DB request volume is bounded;
- generation quota still applies equally to synchronous and asynchronous synthesis.

No numeric polling quota is approved in this document.

**Final status:** IN_RESEARCH / DRAFT. The current fixed 800 ms client poll interval and shared 30/min + 300/day server voice bucket create a concrete rate-limit collision. Fix design is specified; no implementation or runtime test was performed.
