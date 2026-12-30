# D-01 G1-A Acquisition Resource Budget, Provider Rate-Limit Envelope and Safe Concurrency Plan — Batch 536

**Document ID:** MINDLOOM-ARCH-541  
**Research batch:** 536  
**Status:** IN_RESEARCH / DRAFT — provider rate-limit and resource-budget design; no provider request or benchmark executed  
**Frozen application baseline:** `main` = `9fc8cbb210a758fcd88481487e007f64ad81f6ac`  
**Parent:** Documents 530–540  
**Current state:** G1-A PENDING OWNER APPROVAL; NOT READY FOR IMPLEMENTATION

---

## 1. Executive result

The acquisition runbook must be conservative enough not to stress GitHub, Render, Supabase or a production database, even when the collector encounters pagination, transient errors or repeated evidence requests.

Official provider limits differ by API:
- GitHub has primary limits dependent on authentication and secondary limits for concurrency/compute/endpoint pressure.
- Render's REST API documents up to 400 GET requests/minute for ordinary GET endpoints, with lower special limits for logs.
- Supabase Management API documents 120 requests/minute per user, project/organization and endpoint, with stricter exceptions for expensive database-context/analytics operations.
- Supabase Management API quotas are not Supabase Auth, Data API or direct PostgreSQL connection limits.

The inventory should run far below published ceilings:
- one in-flight request globally by default;
- serial requests within each provider;
- one request/second target rate;
- strict per-provider and global call budgets;
- no log streaming, bulk export or expensive analytics by default;
- bounded response bytes, pagination, parse depth, memory and run duration;
- stop on rate-limit headers rather than trying to consume the remaining theoretical quota.

Published ceilings are not targets. Provider plans, account policies and abuse controls may impose lower limits.

## 2. Official rate-limit facts and interpretation

### 2.1 GitHub REST API

Official documentation distinguishes primary and secondary limits. Secondary controls include concurrency and endpoint/compute pressure. GitHub currently documents a maximum of 100 concurrent requests shared across REST and GraphQL, and a per-endpoint points limit; exceeding limits can return 403 or 429. When rate-limited, the client must honor `Retry-After`, `X-RateLimit-Reset` or the documented minimum wait and stop increasing load. [GitHub REST rate limits](https://docs.github.com/en/rest/using-the-rest-api/rate-limits-for-the-rest-api) [GitHub REST best practices](https://docs.github.com/en/rest/using-the-rest-api/best-practices-for-using-the-rest-api).

Important:
- the 100-concurrent figure is a provider ceiling, not a safe operating target;
- primary quotas vary with authentication type and account/installation context;
- the current connector-visible role is not a separate read-only credential attestation;
- `GET /rate_limit` is useful for periodic overview, but per-response `X-RateLimit-*` headers are authoritative for the request just made;
- secondary limits may occur even when primary quota remains.

### 2.2 Render REST API

Render documents:
- ordinary GET endpoints: 400 requests/minute;
- GET logs/log subscriptions/log values: 30 requests/minute;
- other method categories have distinct limits, including per-service deploy limits;
- rate-limit headers include `Ratelimit-Limit`, `Ratelimit-Remaining` and `Ratelimit-Reset`;
- 429 responses should be handled with exponential backoff and random jitter.

The exact limits may be reduced or increased by Render. [Render API rate limiting](https://api-docs.render.com/reference/rate-limiting).

For this inventory:
- no log endpoint is required by default;
- ordinary GET quota is not a reason to issue 400 requests/minute;
- service-level and environment-group pagination must be bounded;
- use the key-name-only tool contract rather than any endpoint that exposes secret values.

### 2.3 Supabase Management API

Supabase documents a standard limit of 120 requests per minute, scoped per user, project or organization, and endpoint. The Management API has stricter endpoint exceptions, including database-context and analytics endpoints. Rate-limit headers include `X-RateLimit-Limit`, `X-RateLimit-Remaining` and `X-RateLimit-Reset`. [Supabase Management API introduction and rate limits](https://supabase.com/docs/reference/api/introduction).

Critical distinctions:
- Management API quotas apply to `api.supabase.com`.
- Requests to a project's own `*.supabase.co` URL do not consume this Management API quota in the same way.
- Supabase Auth limits are a different subsystem and must not be used to size the Management API collector.
- Direct PostgreSQL sessions are governed by connection, query, compute and pooler constraints, not by the Management API request count.
- The collector should avoid expensive database-context/analytics endpoints unless an explicit evidence requirement justifies them.

### 2.4 Published limits versus safe envelope

| Provider/API | Published reference | Proposed collector envelope | Reason |
|---|---:|---:|---|
| GitHub REST | primary varies; secondary controls include 100 concurrent and 900 points/min per endpoint | 1 in-flight; target <= 1 request/sec; <= 60 requests/run | serial low-impact collection |
| Render REST ordinary GET | 400/min | 1 in-flight; target <= 1 request/sec; <= 40 requests/run | far below provider ceiling |
| Render logs | 30/min | 0 by default; <= 2 requests/run only if separately approved | logs can contain secrets and are not needed for baseline |
| Supabase Management API standard | 120/min per user/scope/endpoint | 1 in-flight; target <= 1 request/sec; <= 30 requests/run | low-volume metadata inventory |
| Supabase database catalog session | no single universal API quota | 1 connection; <= 8 allowlisted catalog queries; no concurrent sessions | avoid production DB load and data exposure |

These are proposed internal ceilings, not provider quotas or measured performance claims.

## 3. Request and pagination budgets

### 3.1 Per-run budgets

| Budget | GitHub | Render | Supabase Management API | Direct DB metadata path |
|---|---:|---:|---:|---:|
| Max GET/read requests | 60 | 40 | 30 | 8 queries |
| Concurrent requests/connections | 1 | 1 | 1 | 1 |
| Target spacing | >= 1 sec | >= 1 sec | >= 1 sec | >= 2 sec between queries |
| Max pagination pages per resource | 20 | 20 | 20 | n/a |
| Max records per page | provider-supported up to 100; request smaller where possible | provider-supported page size; prefer compact list | provider-supported page size | max 500 catalog rows/query |
| Max response body (decompressed) | 5 MiB | 2 MiB | 2 MiB | 2 MiB per result |
| Max total sanitized package | 50 MiB | 10 MiB | 10 MiB | 5 MiB |
| Default logs | no | no | no | no |
| Max total provider run time | 15 min | 10 min | 10 min | 5 min |

The global request budget is 120 read requests. The per-provider maxima (60 + 40 + 30) are independent upper bounds, not additive entitlements; the global 120-request cap takes precedence, so all three per-provider maxima cannot be consumed in one run. Provider-specific budgets and the total 15-minute acquisition deadline apply simultaneously. Unused quota in one provider does not transfer to another.

### 3.2 Pagination policy
- Use provider page sizes that minimize request count without producing oversized responses.
- Record every cursor/page, item count and terminal state.
- Stop when page count, response size or run deadline is reached.
- Never assume an empty page is terminal unless the provider contract says so.
- Do not use concurrent page fetches by default.
- If a page response is truncated, do not parse the partial JSON as a valid complete response.
- Recheck provider anchors after pagination.
- If pagination spans a resource revision change, mark the resource snapshot DRIFTED/PARTIAL.

### 3.3 Response-size controls
- Enforce both compressed and decompressed body limits.
- Reject unexpected content types.
- Bound JSON nesting depth (proposed max 64).
- Bound string length and array/object member counts.
- Reject duplicate JSON keys.
- Do not download artifacts/logs unless a separate evidence record and redaction plan requires them.
- Never stream an unbounded response to memory or a temporary file.

## 4. Runtime resource budget

Candidate limits for the future offline collector/verifier process:

| Resource | Proposed cap | Notes |
|---|---:|---|
| CPU | 1 vCPU | serial provider reads and JSON validation |
| Memory | 256 MiB | reject oversized payload before parse |
| Temporary disk | 250 MiB | only sanitized evidence and bounded intermediate files |
| Total sanitized evidence | 50 MiB | across providers |
| Wall-clock run | 15 min | includes bounded retries and review preparation |
| Open sockets | 4 | one active provider request plus minimal support |
| Database sessions | 1 | catalog-only, if owner-authorized |
| Retry attempts | 4 total per read | from Batch 535 |
| Retry budget | 10% of requests | stop when exhausted |
| Log retention | none by default | metadata only; no raw logs |

These limits are design ceilings and must be measured in a later isolated test. If the evidence package cannot fit within them, split it into separately identified packages rather than silently raising resource caps.

## 5. Concurrency and backpressure

### 5.1 Global scheduler
- One active provider request at a time by default.
- No parallel page fetching.
- No parallel GitHub/Render/Supabase requests.
- Provider-specific cooldown state is shared across all requests to that provider.
- A request queue enforces the minimum spacing and run deadline.
- Backpressure pauses acquisition when the response queue or artifact writer approaches its memory/disk budget.

GitHub's best-practice documentation recommends serial requests to avoid secondary rate limits. The conservative global serial scheduler also reduces cross-provider ambiguity and simplifies timestamp/anchor tracking. [GitHub REST best practices](https://docs.github.com/en/rest/using-the-rest-api/best-practices-for-using-the-rest-api).

### 5.2 Optional concurrency
Concurrency greater than one is prohibited in the initial G1-A inventory. A later design may consider two concurrent reads only if:
- both requests are independent and read-only;
- provider headers show adequate quota;
- no shared resource anchor/pagination order is affected;
- load testing demonstrates no adverse impact;
- owner/security review explicitly approves it.

No concurrency increase may be based only on unused rate quota.

### 5.3 Circuit breaker
Use Batch 535 circuit-breaker states:
- CLOSED: normal low-rate reads;
- OPEN: stop calls after persistent provider failures/429;
- HALF_OPEN: one bounded probe after cooldown and permission revalidation.

A provider in OPEN state must not be bypassed by switching to another credential or endpoint that has broader permissions.

## 6. Header-driven quota tracking

For every response, record only safe quota metadata:
- provider;
- endpoint class;
- status;
- limit;
- remaining;
- reset timestamp/seconds;
- retry-after;
- response time;
- attempt number.

Never retain authorization headers, cookies, API keys or secret values.

### 6.1 Header interpretation
- GitHub: use `X-RateLimit-Remaining`, `X-RateLimit-Reset`, `Retry-After`, and provider error message classification.
- Render: use `Ratelimit-Limit`, `Ratelimit-Remaining`, `Ratelimit-Reset`.
- Supabase Management API: use `X-RateLimit-Limit`, `X-RateLimit-Remaining`, `X-RateLimit-Reset`.
- If a provider omits headers, use the conservative static collector envelope and do not infer remaining quota.
- If headers conflict with a generic documentation ceiling, headers for the actual request take precedence for immediate rate control.

### 6.2 Stop thresholds
- Remaining quota <= 20%: slow to one request every 5 seconds.
- Remaining quota <= 5%: stop new optional reads and finish only essential anchor checks.
- Remaining quota = 0: stop until reset/retry instructions permit.
- 429: enter RETRY_WAIT; honor Retry-After/reset.
- GitHub secondary limit: stop at least the documented interval; if repeated, exponential backoff and abort after bounded retries.
- Repeated 429 across two windows: mark provider PARTIAL and end the run.

Thresholds are conservative internal policy, not provider defaults.

## 7. Direct database query budget

Direct database inspection is optional and requires separate approval.

If the owner provides a metadata-only database role:
- one connection;
- one transaction at a time;
- transaction READ ONLY;
- statement_timeout and lock_timeout;
- only allowlisted catalog queries;
- no application table SELECT;
- no function invocation;
- no EXPLAIN ANALYZE;
- no concurrent queries;
- maximum eight queries;
- maximum 500 returned catalog rows per query;
- stop immediately on unexpected role membership or privilege;
- close session after query set.

If catalog results exceed the limit, use a schema-only owner export or split into explicitly scoped snapshots. Do not remove filters or increase row limits without review.

## 8. Cost and free-tier protections

- No provider benchmark or live AI/model call.
- No Render log streaming or one-off job.
- No Supabase database-context/analytics call unless explicitly required.
- No deployment, migration, branch or workflow action.
- No paid observability, external queue or paid storage.
- Use provider-native metadata endpoints and sanitized owner exports.
- Do not run production load tests for the purpose of evidence collection.
- Avoid repeated reads of immutable commit/blob content after digest verification.
- Cache only immutable content by exact digest; mutable metadata must be revalidated per snapshot.

## 9. Budget exhaustion and safe stop

When any budget is exhausted:
1. stop issuing new requests;
2. finish no additional optional reads;
3. if safe and within quota, capture one final anchor only where needed to classify drift;
4. mark incomplete resources PARTIAL/NOT_EVALUATED;
5. seal a diagnostic partial package if its contents are safe and internally consistent;
6. record exact budget that ended the run;
7. schedule a new package/run only after cooldown and scope revalidation.

Never exceed a provider quota to make the package look complete.

## 10. Findings

- **BUD001:** provider limit treated as target rather than ceiling.
- **BUD002:** concurrent request count exceeds approved collector envelope.
- **BUD003:** response decompression/JSON size exceeds cap.
- **BUD004:** pagination exceeded page or run budget.
- **BUD005:** logs/artifacts fetched without separate approval/redaction.
- **BUD006:** provider rate-limit headers ignored or misinterpreted.
- **BUD007:** Supabase Management API limit confused with Auth/Data API/direct DB limits.
- **BUD008:** database query budget exceeded.
- **BUD009:** provider circuit breaker bypassed.
- **BUD010:** free-tier or resource budget exceeded.
- **BUD011:** unused provider quota transferred across scopes.
- **BUD012:** package size exceeded without splitting/snapshot revalidation.

## 11. Acceptance criteria

- [ ] Provider-specific official limits are distinguished from internal budgets.
- [ ] GitHub primary/secondary limits and response headers are handled.
- [ ] Render ordinary GET and log endpoint limits are distinguished.
- [ ] Supabase Management API, Auth/Data API and direct DB constraints are not conflated.
- [ ] Global concurrency is one by default.
- [ ] Request/page/response/package/time/memory/disk limits are enforced.
- [ ] Header-driven cooldown and stop thresholds are defined.
- [ ] No raw logs, secrets, application rows or benchmark artifacts are collected by default.
- [ ] Database catalog query count/rows/time are bounded.
- [ ] Budget exhaustion creates PARTIAL, never false COMPLETE.
- [ ] No provider request or benchmark was executed in this documentation batch.

## 12. Current state

- Documentation-only provider quota and resource budget plan.
- No provider rate-limit endpoint called; no quota counters read.
- No workspace selected; no provider request, database query, benchmark or retry executed.
- No resource limit implementation or performance benchmark created.
- No credential, secret, workflow, branch, source, PR, database, merge or deployment changed.
- G1-A remains PENDING OWNER APPROVAL and NOT READY FOR IMPLEMENTATION.

## 13. Next batch

**Batch 537 — D-01 G1-A Evidence Collection Coverage Matrix, Completeness Proof and Independent Audit Sampling Plan.**

- Convert INV-01–INV-15 and claim registry into a source-to-evidence coverage matrix.
- Define completeness proofs for all required resources, pages, migrations, roles, policies and provider relationships.
- Specify independent sampling and review for large evidence sets.
- Define explicit closure criteria for every OPEN D01 finding and G0–G15 gate.
- Documentation-only; no provider collection, verifier implementation or audit execution.
