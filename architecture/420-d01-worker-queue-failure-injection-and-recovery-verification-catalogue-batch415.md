# D-01 Worker/Queue Failure-Injection and Recovery Verification Catalogue — Batch 415

**Document ID:** MINDLOOM-ARCH-420  
**Research batch:** 415  
**Status:** IN_RESEARCH / DRAFT — failure-injection test design; no fault injection or tests executed  
**Application source baseline:** main 9fc8cbb210a758fcd88481487e007f64ad81f6ac (revalidate before implementation)  
**Parent:** Documents 407, 411–419  
**Decision:** D-01 remains PENDING owner approval

---

## 1. Executive result

A durable queue is not proven by a happy-path job. It must be tested at every point where the database, worker, provider, output store and cancellation lifecycle can disagree about whether a job has run or completed.

This batch defines deterministic failure-injection scenarios for:
- enqueue/payload persistence;
- concurrent claims and duplicate delivery;
- lease expiry, stale workers and fencing;
- worker crash before/during/after side effects;
- cancellation races;
- database/storage/provider outages;
- retry/idempotency;
- shutdown/drain;
- fairness/overload;
- privacy/authorization and deletion;
- post-recovery reconciliation.

**Exactly-once execution is not promised.** The target is effectively-once externally visible behavior where operations are idempotent and fenced; otherwise uncertain side effects must enter manual review. PostgreSQL documents SKIP LOCKED as unsuitable for a general consistent view but useful for reducing contention among multiple consumers of queue-like tables. A queue implementation must still provide atomic claim, unique ordering where required, fencing and idempotency. [PostgreSQL SELECT locking clause](https://www.postgresql.org/docs/current/sql-select.html).

No fault-injection test or queue implementation is created.

## 2. Test harness principles

- Use a disposable database/schema and isolated worker process.
- Use a fake clock for lease/expiry transitions; avoid arbitrary sleeps.
- Use deterministic barriers/latches to coordinate concurrent workers.
- Use a fake provider with programmable outcomes: success, timeout-before-response, response-lost-after-side-effect, 429, 5xx and delayed completion.
- Use a fake object store that can fail before/after write acknowledgement.
- Use payloads that are synthetic and privacy-classified.
- Bind each scenario to exact queue/job schema and worker build.
- Preserve every failed run and minimized reproducer.
- Do not call live paid providers or production databases.
- Never inject faults into production or user-facing deployments.

## 3. Failure-injection catalogue

### 3.1 Enqueue and durable payload

| ID | Injection point | Expected result | Safety invariant |
|---|---|---|---|
| QF01 | payload object write fails before job insert | request rejected; no QUEUED job | no orphan accepted job |
| QF02 | payload write succeeds; DB insert fails | orphan object queued for cleanup; request not accepted | no runnable job without committed metadata |
| QF03 | DB insert succeeds; HTTP response lost | client retry with same idempotency key returns same job | no duplicate logical job |
| QF04 | payload digest mismatch at worker read | job FAILED_FINAL/security incident | corrupted payload never executed |
| QF05 | payload object missing after enqueue | job fails with stable PAYLOAD_UNAVAILABLE; no handler call | no empty/default payload substitution |
| QF06 | payload exceeds byte cap after UTF-8 encoding | reject before queue | character limit cannot bypass byte budget |
| QF07 | object path contains traversal/control characters | server-generated key used; request metadata safely stored | user filename never controls storage path |
| QF08 | database unavailable during admission | reject with STORAGE_UNAVAILABLE/503 | no false 202 acceptance |

### 3.2 Concurrent claim and duplicate delivery

| ID | Injection point | Expected result | Safety invariant |
|---|---|---|---|
| QF09 | N workers claim one queued job concurrently | exactly one active lease token | no two current owners |
| QF10 | worker crashes after claim before RUNNING | lease expiry/recovery policy applies | claim not lost permanently |
| QF11 | worker receives duplicate delivery | same job/attempt deduplicated | no duplicate side effect |
| QF12 | two jobs have same priority/timestamp | deterministic tie-breaker | no undefined claim ordering |
| QF13 | row remains locked by slow transaction | other workers skip/timeout safely | no unbounded queue stall |
| QF14 | SKIP LOCKED consumer sees partial queue view | scheduler remains fair under repeated polling | locked oldest row cannot starve indefinitely |
| QF15 | idempotency key reused with different payload digest | conflict response | original job immutable |

PostgreSQL SKIP LOCKED may support concurrent queue consumers, but the documentation explicitly notes the inconsistent view. The application must therefore test starvation, ordering and transaction duration rather than treating SKIP LOCKED as a complete queue design.

### 3.3 Lease expiry, heartbeat and fencing

| ID | Injection point | Expected result | Safety invariant |
|---|---|---|---|
| QF16 | heartbeat stops; worker process terminated | lease expires; safe retry only if idempotent | no lost durable job |
| QF17 | heartbeat stops; worker process remains alive | stale worker fenced; no reassignment until side effects are safe | no concurrent old/new attempt |
| QF18 | old worker completes after new lease issued | stale completion rejected by fencing token | stale result cannot overwrite current result |
| QF19 | worker renews after lease expired | renewal rejected | no resurrection of expired lease |
| QF20 | worker reports wrong build/lock digest | worker STALE; no claim | unapproved runtime cannot execute |
| QF21 | worker heartbeat timestamp is in future or clock-skewed | heartbeat rejected/marked uncertain | clock manipulation cannot extend lease |
| QF22 | database clock differs from worker clock | server-authoritative lease decision | worker clock cannot control ownership |

### 3.4 Execution and external side effects

| ID | Injection point | Expected result | Safety invariant |
|---|---|---|---|
| QF23 | worker crashes before provider dispatch | safe retry if attempt state proves no dispatch | no false completed state |
| QF24 | provider completes work but response is lost | classify outcome uncertain; use provider idempotency or manual review | no blind duplicate dispatch |
| QF25 | provider returns 429 with Retry-After | bounded RETRY_WAIT | no retry storm |
| QF26 | provider returns 5xx repeatedly | circuit opens; new dispatch paused | no unbounded provider calls |
| QF27 | handler exceeds wall deadline | supervisor terminates process; output withheld | cooperative timeout not trusted alone |
| QF28 | native library hangs/crashes | isolated worker dies; API remains alive | failure contained to worker class |
| QF29 | output exceeds byte/cardinality budget | explicit partial or WITHHOLD per contract | no silent truncation |
| QF30 | output schema invalid after handler success | result withheld; verification FAIL | handler success is not output approval |

### 3.5 Cancellation races

| ID | Race | Expected result | Safety invariant |
|---|---|---|---|
| QF31 | cancel while QUEUED | immediate CANCELLED | job never claimed |
| QF32 | cancel after CLAIMED before RUNNING | worker sees cancellation; no execution | no late start |
| QF33 | cancel during RUNNING | CANCEL_REQUESTED then worker acknowledgement | cancellation not falsely reported |
| QF34 | cancel races with SUCCEEDED commit | one serialized terminal decision; if success committed first, cancellation reports already complete; if cancel wins, output withheld | no contradictory terminal states |
| QF35 | cancel during blocking native/provider call | process/provider cancellation or quarantine; no display | unresponsive thread not called cancelled |
| QF36 | repeated cancel requests | idempotent acknowledgement | no duplicate state mutation |
| QF37 | non-owner requests cancellation | authorization denied | cross-tenant isolation |
| QF38 | cancel after result retrieval | no retroactive claim that output was never delivered; revoke future access per policy | audit history remains truthful |

### 3.6 Result persistence and storage failures

| ID | Injection point | Expected result | Safety invariant |
|---|---|---|---|
| QF39 | output object write fails | job not SUCCEEDED; retry commit only if output still available | no success without durable output |
| QF40 | object write succeeds; DB reference update fails | orphan object cleanup/reconciliation | no unreferenced output leak |
| QF41 | DB says SUCCEEDED but output digest mismatches | result withheld; integrity incident | corrupt result never served |
| QF42 | result store returns wrong MIME/size | response rejected | content metadata validated |
| QF43 | result expires during retrieval | access denied/EXPIRED | no stale result after expiry |
| QF44 | cache contains revoked contract result | cache invalidated/read denied | revoked output not redisplayed |
| QF45 | output store unavailable | status remains retryable/failed according to commit semantics | no fake result reference |

### 3.7 Shutdown, overload and fairness

| ID | Injection point | Expected result | Safety invariant |
|---|---|---|---|
| QF46 | worker receives SIGTERM while idle | DRAINING; no new claims | graceful stop |
| QF47 | worker receives SIGTERM while running idempotent job | finish within deadline or safe retry | no duplicate side effect |
| QF48 | worker receives SIGTERM during non-idempotent job | manual/uncertain state if outcome unknown | no blind retry |
| QF49 | global queue full | reject new job with stable overload response | no unbounded backlog |
| QF50 | one tenant floods queue | fair-share cap/round-robin preserves other tenants | no starvation |
| QF51 | low-priority jobs age while high-priority arrivals continue | aging eventually admits eligible low-priority jobs | no indefinite starvation |
| QF52 | cleanup task competes with job workers | bounded reserved capacity allows expiry/lease cleanup | queue cannot self-poison |
| QF53 | database connection pool exhausted | admission/claim fail safely; connections recover | no cascading retry storm |

### 3.8 Authorization, retention and disaster recovery

| ID | Injection point | Expected result | Safety invariant |
|---|---|---|---|
| QF54 | Account B reads Account A job | denied without object existence leak | object-level authorization |
| QF55 | worker update changes owner_id | update rejected | immutable owner |
| QF56 | expired job payload remains in object store | deletion reconciler removes/marks inaccessible | retention applies to object not only row |
| QF57 | cache/replica contains deleted payload | deletion tombstone blocks read | deletion not undone by replica |
| QF58 | backup restore reintroduces deleted object | tombstones reapplied before service resumes | no backup resurrection |
| QF59 | worker credential revoked during job | new claims stop; current job safely terminates/withholds | credential revocation enforced |
| QF60 | audit ledger unavailable or corrupt | new activation/admission requiring evidence fails closed | integrity outage cannot create approval |

## 4. State reconciliation after recovery

After any injected failure, reconcile all jobs by state:
- QUEUED: payload exists, digest matches, expiry valid;
- CLAIMED/RUNNING: one current lease and worker identity; stale attempts fenced;
- RETRY_WAIT: retryable reason, idempotency policy and next_attempt_at valid;
- CANCEL_REQUESTED: worker/process acknowledgement or quarantine;
- SUCCEEDED: durable output exists, digest/schema/verification receipt match;
- FAILED_FINAL: stable reason and no hidden active worker;
- DEAD_LETTER: owner/operator review and explicit resolution;
- EXPIRED/CANCELLED: payload/output access denied and deletion workflow scheduled.

The reconciliation report must include counts by job class/state, orphan payloads/outputs, duplicate active leases, stale workers, missing receipts and unresolved ambiguous side effects.

## 5. Recovery acceptance criteria

A recovery scenario passes only if:
- the final job state is legal under the state machine;
- no two workers retain active ownership;
- stale worker cannot mutate current job;
- side effects are not duplicated or are proven idempotent;
- payload/output integrity and owner authorization remain intact;
- cancellation and expiry are honored;
- no job is silently lost;
- no false SUCCEEDED or VERIFIED state appears;
- every transition is traceable to a receipt;
- post-recovery queue fairness and service health are restored.

"Worker process restarted" is not a recovery acceptance criterion by itself.

## 6. Determinism and reproducibility

- Use barriers to create race windows, not timing sleeps.
- Inject failures at named transaction boundaries.
- Use fake clock to advance lease/expiry deterministically.
- Record test seed and environment fingerprint for randomized scheduling tests.
- Repeat concurrency scenarios under serial and parallel execution.
- Capture database transaction isolation and pool configuration.
- Keep provider fakes deterministic and record dispatch/ack state.
- Every test maps to one QF ID and one expected state transition.
- Preserve failing run receipts and do not weaken expected states to get a green suite.

## 7. Evidence receipt for each scenario

Required fields:
- scenario_id;
- queue/job schema version;
- worker build and lock digest;
- database engine/version and transaction settings;
- fake clock seed/current time;
- injected failure point;
- initial job state;
- worker/lease identities;
- expected transition;
- actual transition;
- side-effect count;
- payload/output integrity;
- owner authorization result;
- reconciliation result;
- test runner and fixture digest;
- reviewer decision.

No real learner payloads or production secrets may be used.

## 8. Findings

| ID | Severity | Finding |
|---|---|---|
| FAIL415-01 | BLOCKER | queue reliability cannot be claimed from happy-path completion tests |
| FAIL415-02 | HIGH | stale worker/fencing and provider response-loss races are critical |
| FAIL415-03 | HIGH | cancellation races must have one authoritative terminal decision |
| FAIL415-04 | HIGH | storage/DB partial failures can create orphan payloads or false success |
| FAIL415-05 | HIGH | shutdown and overload must preserve accepted jobs and tenant fairness |
| FAIL415-06 | HIGH | backup restoration must reapply deletion/revocation tombstones |
| FAIL415-07 | MEDIUM | Postgres SKIP LOCKED needs starvation/order tests as well as concurrency tests |

## 9. Acceptance gates

- [ ] QF01–QF60 are mapped to future deterministic test cases.
- [ ] Every failure injection has an expected state and invariant.
- [ ] Concurrent claim and stale-worker fencing are proven.
- [ ] Provider response-loss scenarios do not create blind duplicate side effects.
- [ ] Cancellation races produce one truthful terminal outcome.
- [ ] Storage/DB partial writes are reconciled.
- [ ] Shutdown, overload, fairness and cleanup are covered.
- [ ] Cross-tenant and deletion/backup scenarios are covered.
- [ ] Test receipts bind exact schema, worker, database and fixture versions.
- [ ] No failure injection, queue test or runtime implementation was executed/created.

## 10. Status and next batch

D-01 remains PENDING. Sixty deterministic failure-injection scenarios and their expected recovery invariants are documented. No queue or worker reliability claim is made until these scenarios are implemented and executed in an isolated environment.

No fault injection, tests, queue, worker, schema, source, dependency, API, database, migration, PR, merge, activation or deployment changed.

**Next Batch 416 — D-01 Worker/Queue Security Boundary, Database RPC Authorization and Job State Mutation Audit.**

- Audit who can enqueue, claim, heartbeat, complete, cancel and delete jobs.
- Define Postgres function grants, row-level security and service-role separation.
- Specify job-state transition enforcement in database rather than trusted worker code alone.
- Define replay/fencing and cross-tenant authorization tests.
- Documentation-only; no database or policy changes.
