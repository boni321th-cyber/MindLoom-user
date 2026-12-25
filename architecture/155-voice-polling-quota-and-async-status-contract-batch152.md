# 155 — Voice Polling Quota Isolation & Asynchronous Status Protocol (Batch 152)

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 152 — voice polling and rate-budget contract research  
**Document ID:** MINDLOOM-VOICE-POLLING-CONTRACT-155  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — source-derived design and test contract; no implementation  
**Parent:** 154 — Learner-Facing Capability Execution, Voice Reliability & Release-Boundary Audit  
**Application baseline:** main at 56bb17cee4f6416a10aa33e1bd8664a921ac86aa  
**Change type:** Documentation only. No API, frontend, SQL, tests, database, merge or deployment changed.

---

## 0. Decision summary

The immediate safe fix is to separate **voice generation admission** from **voice status polling** without changing the database schema.

The current generic rate-limit RPC already accepts an arbitrary bucket string. The current API can therefore use separate scopes while preserving the same Supabase-backed atomic fixed-window mechanism:

- generation: voice_generate:user:<user_id>
- polling: voice_poll:user:<user_id>

The legacy synchronous voice route and asynchronous job-create route must share the generation bucket. Otherwise a client could bypass the expensive synthesis limit by switching endpoint. The status endpoint must use only the poll bucket.

The frontend must stop polling every 800 ms. It should follow a bounded, jittered delay schedule, accept server guidance for pending jobs, and honor Retry-After on 429/503. The API should return a small, private, non-cacheable status representation and never return audio until the job is terminal and owned by the authenticated user.

**No numeric poll quota is approved in this document.** The correct ceiling must be selected from measured per-user concurrent-job assumptions, Supabase RPC/query budget and real load tests. The design must not fix a client polling defect by simply raising the current generation quota.

---

## 1. Source baseline and exact current behavior

### 1.1 Shared helper

In api/index.py, _authenticated_voice_user() authenticates the account and enforces:

- bucket: user_bucket("voice", user_id);
- limits: voice_limits(True).

The helper is called by:
- POST /api/lesson/voice — synchronous voice generation;
- POST /api/lesson/voice/jobs — asynchronous voice-job creation;
- GET /api/lesson/voice/jobs/{job_id} — status polling.

In src/api_rate_limit.py, voice_limits(True) defaults to:
- 30 requests / 60 seconds;
- 300 requests / 86,400 seconds.

The client in app/page.tsx waits 800 ms before each GET while the job remains queued/processing. It exits the loop for every status other than 202. A 429 therefore becomes a user-visible terminal voice error, even if the synthesis job itself is still active.

### 1.2 Shared fixed-window store

The API calls the service-only consume_rate_limit RPC. The current migration implementation uses an epoch-aligned fixed window and atomically increments a bucket counter. The later migration moves the table into the private schema and keeps the public RPC service-role-only.

Because the bucket is a text parameter, operation isolation can be achieved by changing the bucket scope. A table/schema migration is not inherently required for this correction.

### 1.3 Exact arithmetic

At 800 ms per poll:

- 60 / 0.8 = 75 polls per minute per active client.
- The current voice bucket allows 30 requests per minute.
- The initial POST also consumes one request from that bucket.
- A pending job can therefore be throttled at approximately 24 seconds if requests land in one fixed window.

The limiter's window is aligned to wall-clock epoch boundaries, so the exact elapsed time depends on the start phase. The arithmetic proves the configured request-rate mismatch; it does not prove every production job fails at exactly 24 seconds.

For 100 simultaneously active clients, a fixed 800 ms loop would generate approximately 7,500 status GETs per minute. Each request also performs authentication, a rate-limit RPC and a status lookup. This is an avoidable database/API load multiplier.

---

## 2. Required rate-budget separation

### 2.1 Operation classification

| Operation | Cost profile | Budget scope | Counts toward daily synthesis allowance? |
|---|---|---|---|
| POST /api/lesson/voice | Expensive provider synthesis | voice_generate:user | YES |
| POST /api/lesson/voice/jobs | Expensive synthesis admission | voice_generate:user | YES |
| GET /api/lesson/voice/jobs/{id} | Lightweight status read, but still DB/API work | voice_poll:user | NO |
| Internal worker status update | Internal system operation | Not a learner request bucket | NO |

The synchronous and asynchronous generation endpoints must share the same generation bucket. Polling must not consume generation allowance.

### 2.2 Naming and compatibility

Preferred bucket names:

- voice_generate:user:<id>
- voice_poll:user:<id>

Do not keep the old voice:user:<id> bucket as an accidental shared bucket. If compatibility requires a transition, explicitly document the overlap period and avoid double-counting the same request in both buckets.

The rate-limit table key is already generic. Do not add a migration solely to create two new bucket categories.

### 2.3 Limit configuration

Proposed helper separation:

- voice_generation_limits(authenticated=True)
- voice_poll_limits(authenticated=True)

Keep the current generation defaults initially unless benchmark evidence justifies a change. The polling budget should be calibrated from:
- max simultaneous voice jobs per learner;
- max poll frequency after backoff;
- status lookup and RPC latency;
- expected concurrent learner count;
- provider generation duration distribution;
- daily and per-minute Supabase request budget.

A per-user polling limit protects one account; it does not protect the entire project. Add a global admission/concurrency budget only if measurements show the project needs it. Do not confuse request rate with active synthesis concurrency.

### 2.4 Authentication and ownership order

Keep authentication mandatory for all three routes. Preserve the current owner-filtered job lookup and uniform 404 for another user's job.

For the poll path:
1. authenticate the learner;
2. apply the poll request budget;
3. fetch the job using both job ID and owner ID and expiry;
4. return only the minimal status/result shape.

Applying the poll budget before the database lookup protects the status store from random-ID enumeration. It may count an invalid ID against the caller's own poll budget; that is acceptable if the response remains uniform and the behavior is documented.

The job-create path must continue to enforce generation quota before inserting a row or scheduling any worker. A failed rate check must create no job.

---

## 3. Polling protocol

### 3.1 Client schedule

Replace the fixed 800 ms loop with bounded backoff and jitter. A candidate schedule for testing is:

1. first status check after approximately 1 second;
2. increase delay after each pending response;
3. cap the delay at a small, measured maximum (candidate 8 seconds);
4. add bounded random jitter to prevent synchronized clients;
5. reset only when the server explicitly asks for a shorter delay or a meaningful state transition occurs.

These are test starting values, not production-approved constants. The maximum delay must be balanced against learner experience and expected job duration.

Do not poll more quickly because the client UI rerendered. One job should have at most one active poll loop per browser session. Abort the request and clear the pending timer when the user cancels, leaves the lesson, signs out or starts a replacement voice job.

### 3.2 Server guidance for HTTP 202

The status endpoint can include a JSON field such as:

~~~json
{
  "ok": true,
  "job_id": "uuid",
  "status": "processing",
  "next_poll_after_ms": 3000
}
~~~

The field should be bounded by server policy and treated as a recommendation, not a promise of completion time. The client may add small jitter but must not poll more frequently than the server minimum.

Avoid using Retry-After on 202 as though its semantics were mandatory under RFC 9110. Some asynchronous request-reply patterns use Retry-After on 202, but a versioned JSON field is unambiguous for this application. Use the standard Retry-After header for 429 and 503 responses.

### 3.3 Retry-After handling

The client must:
- parse Retry-After as either delay-seconds or an HTTP date;
- wait at least the server-provided delay;
- apply a safe maximum wait to prevent unbounded timers, while not retrying earlier than the server's value;
- preserve cancellation;
- avoid retry storms after the timer expires;
- stop when the job becomes completed, failed, cancelled, expired or not found.

A 429 response should not be treated as proof that synthesis failed. The client should wait and retry the status read within the overall job deadline. A 503 caused by rate-limit-store unavailability should use a bounded recovery policy; it must not be retried in a tight loop.

### 3.4 Pending versus terminal state

The client must distinguish:

- 202 + queued/processing: wait and poll again;
- 200 + completed: validate payload and play audio;
- 503 + failed: show stable provider/job error and preserve text-only lesson;
- 404: stop; job is unknown, expired or not owned;
- 429: wait according to Retry-After and retry status only;
- 503 rate-limit/database unavailable: bounded retry, then text-only fallback;
- network timeout/abort: retry only if the same job remains valid and within deadline.

Do not infer a terminal failed job from a transient HTTP status.

### 3.5 Response cache and privacy

All status responses should explicitly use Cache-Control: private, no-store. The completed status response contains audio data and owner-specific content; it must not be cached by a shared intermediary.

Do not include raw user IDs, access tokens, provider secrets, local file paths or raw exception text in poll responses. Use stable public error codes and safe Bangla messages.

---

## 4. Duplicate submission and cancellation boundaries

This batch focuses on poll budgets, but the protocol must not accidentally worsen duplicate generation:

- the frontend should retain one active job ID for one lesson voice request;
- rerenders must not start another POST;
- user retry after a network timeout must not blindly create another paid synthesis;
- a later job-lifecycle batch should add a scoped idempotency key bound to authenticated user, canonical input digest and voice configuration;
- cancellation should stop future polling immediately; actual provider cancellation is a separate worker/runtime capability and must not be falsely claimed.

Do not let the browser supply the authoritative user ID or job owner. The server derives ownership from the authenticated principal.

---

## 5. Test plan — deterministic and adversarial

### 5.1 Rate helper tests

- generation and poll buckets are different for the same user;
- synchronous and asynchronous generation share the same generation bucket;
- generation daily/minute limits are not consumed by polling;
- poll limits are not consumed by generation;
- two different users never share a user bucket;
- the existing private RPC remains atomic across concurrent API instances;
- environment overrides are clamped and invalid values fall back safely.

### 5.2 API tests

- create job consumes generation budget before DB insert;
- poll consumes only poll budget;
- polling a pending job for five minutes does not exhaust generation quota;
- poll 429 includes Retry-After and does not change job state;
- failed/expired/foreign job remains uniform 404;
- unauthenticated create/poll remains 401;
- owner can retrieve completed audio only;
- no audio payload is returned for queued/processing/failed jobs;
- poll responses include private, no-store cache policy;
- rate-limit-store failure returns controlled 503 and no job creation.

### 5.3 Frontend tests

- first poll respects server-provided next_poll_after_ms;
- exponential backoff reaches and respects the cap;
- jitter remains inside defined bounds;
- Retry-After seconds and HTTP-date are both parsed;
- 429 is retried without turning the job into failed;
- 503 transient status is bounded and does not tight-loop;
- terminal states stop polling;
- abort/unmount/sign-out stops timer and in-flight fetch;
- only one polling loop exists per job;
- 202 responses do not trigger audio decode;
- a completed response is validated before base64 decode/playback.

### 5.4 Load and cost tests

Run a deterministic simulation at 1, 10, 100 and 500 simultaneous active learners. Use a fake clock and fake status store first; then repeat against a disposable Postgres/Supabase stack.

Record:
- polls per job;
- polls per learner per minute;
- RPC calls;
- status SELECT calls;
- p50/p95/p99 response latency;
- 429/503 frequency;
- database connection/CPU usage;
- time-to-notice completion;
- cancellation waste;
- duplicate job count.

Pass criteria:
- no generation quota consumed by poll traffic;
- no tight polling loop;
- no unbounded client retry;
- status request volume stays within the explicitly chosen service budget;
- no cross-user data exposure;
- completion is observed within the selected latency objective after it is persisted.

Do not claim 500-user capacity from mocked tests. The real deployment's DB and API limits remain unknown until measured.

---

## 6. Proposed file-level change map (not authorized implementation)

| File | Proposed responsibility |
|---|---|
| src/api_rate_limit.py | Split generation and poll limit configuration; keep existing generic Limit model and bucket helper |
| api/index.py | Add operation-specific voice authentication/rate-limit helpers; generation routes share generation bucket; poll route uses poll bucket; set private no-store headers |
| app/page.tsx | Replace fixed 800 ms polling with one cancellable bounded backoff loop; parse next_poll_after_ms and Retry-After |
| tests/test_rate_limiting.py | Add voice generation/poll bucket and fixed-window tests |
| tests/test_voice_job_api.py | Stop mocking away every rate-limit assertion in dedicated integration tests; test actual bucket selection |
| app/tests/lesson-audio.test.mjs | Test backoff schedule, Retry-After parsing and cancellation logic (extract pure helpers if needed) |
| app/tests/e2e/lesson-playback.spec.ts | Simulate 429 then 202 then 200; assert no duplicate POST and no false terminal failure |

No SQL migration is expected for the bucket split. If the implementation discovers that the deployed RPC differs from repository migrations, stop and reconcile drift rather than altering production SQL.

---

## 7. Implementation acceptance gates

Do not begin the code change until the following are checked:
- current main still has the inspected helper/route behavior;
- branch containing this work is rebased or compared against the intended base;
- exact existing error response contract is preserved;
- no test relies on rate limiting being globally disabled;
- no frontend path can create two simultaneous poll loops;
- create/sync routes share the same generation budget;
- polling cannot decrement or consume daily voice generation allowance;
- no live SQL or environment variable is changed.

After implementation:
1. run focused Python tests;
2. run Node lesson-audio tests;
3. run Playwright playback test;
4. run full unit suite;
5. run web build;
6. inspect diff for accidental lesson/voice behavior changes;
7. verify the fixed-window boundary with fake time;
8. verify 429 retry and terminal error handling;
9. report exact tests and results; do not claim load capacity without load-test evidence.

Merge and deployment remain separate approvals.

---

## 8. External standards and platform references

- RFC 9110 §10.2.3 defines Retry-After and its date/seconds formats: https://www.rfc-editor.org/rfc/rfc9110.html#section-10.2.3
- MDN documents Retry-After usage with 429 and 503 and the two value formats: https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Retry-After
- Microsoft Azure Asynchronous Request-Reply pattern describes 202 responses with a polling Location and suggested Retry-After: https://learn.microsoft.com/en-us/azure/architecture/patterns/asynchronous-request-reply
- Supabase/Postgres RPC and private-schema permissions remain governed by existing migrations; this document proposes no new RPC.

The standard header and JSON application field have different roles: Retry-After handles throttling/service unavailability; next_poll_after_ms is the explicit normal-pending interval for MindLoom's 202 status response.

---

## 9. Evidence status

| Item | Status |
|---|---|
| Shared create/poll/sync helper | CONFIRMED in source |
| 30/min and 300/day voice defaults | CONFIRMED in source |
| 800 ms polling loop | CONFIRMED in source |
| Atomic fixed-window RPC | CONFIRMED in migration |
| Bucket separation without schema change | SUPPORTED by current RPC input contract; not implemented |
| 202 polling hint | PROPOSED |
| Retry-After client parsing | NOT IMPLEMENTED in inspected loop |
| Retry-After 429/503 semantics | CONFIRMED by HTTP references |
| Poll load profile | NOT MEASURED |
| Actual Supabase quota/latency | UNKNOWN |
| API/frontend changes | NONE |
| Tests run in this batch | NONE |

**Final status: IN_RESEARCH / DRAFT.** This document is a source-derived implementation design. It is not an approval to change application code or production settings.
