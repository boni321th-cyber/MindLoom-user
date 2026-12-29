# D-01 Database Queue Transaction Semantics, Atomic Claim RPC and Lease-Fencing Contract — Batch 417

**Document ID:** MINDLOOM-ARCH-422  
**Research batch:** 417  
**Status:** IN_RESEARCH / DRAFT — database transaction/RPC design; no SQL or database changes  
**Application source baseline:** main 9fc8cbb210a758fcd88481487e007f64ad81f6ac (revalidate before implementation)  
**Parent:** Documents 411, 415, 416 and 421  
**Decision:** D-01 remains PENDING owner approval

---

## 1. Executive result

The current Supabase/PostgREST job flow cannot implement a correct multi-worker queue by adding separate REST reads and PATCH calls. Claim, lease renewal, completion, cancellation and capacity reservation require atomic database operations.

This batch defines transaction semantics for:
- durable enqueue and capacity reservation;
- atomic job claim;
- lease renewal and fencing;
- start/complete/fail;
- cancellation races;
- retry scheduling;
- expiry and reconciliation;
- role/function authorization.

The preferred V1 architecture remains Postgres-backed to avoid introducing a separate broker. Queue operations must be implemented as narrow database functions/transactions, not a sequence of client-side REST calls. No SQL or RPC was created.

## 2. Transactional invariants

1. A job cannot be QUEUED without a durable payload reference and committed capacity reservation.
2. A job can have at most one current lease token/generation.
3. A worker may mutate a job only when worker identity, lease token and expected state match.
4. A stale worker cannot heartbeat, complete, fail, cancel or release a newer attempt.
5. A job cannot be SUCCEEDED without a durable output reference/digest and required verification/display metadata.
6. Terminal states cannot transition back to active.
7. Cancellation and completion are serialized so only one terminal decision wins.
8. Retry is allowed only when the operation's idempotency class permits it.
9. All timestamps for lease/expiry decisions use a consistent database time source.
10. Every successful mutation increments a monotonic state_version/transition_sequence and creates an auditable event.
11. Capacity reservation and release are idempotent and cannot underflow/overbook.
12. No worker may change owner, job_type, contract identity or immutable request fingerprint.

## 3. Durable enqueue and capacity reservation

### 3.1 Cross-store limitation
Object storage and Postgres do not share one ACID transaction. Therefore enqueue requires a staged protocol:
1. validate/authenticate request and calculate idempotency fingerprint;
2. reserve a staging object key;
3. upload payload to private storage and verify size/digest;
4. invoke one DB transaction that checks idempotency, reserves queue capacity and inserts the QUEUED job with payload_ref/digest;
5. commit;
6. return 202 only after commit;
7. if DB commit fails, schedule orphan payload cleanup;
8. if response is lost after commit, retry returns the same job via idempotency key.

The API must not return accepted/queued before the database confirms both job row and capacity reservation.

### 3.2 Atomic DB transaction
The enqueue function/transaction must:
- validate job type and owner;
- validate exact contract/registry version is admissible;
- validate idempotency key/fingerprint;
- reject same key with different fingerprint;
- atomically check/increment per-user and global/class capacity;
- insert job metadata and payload reference;
- insert an outbox event or state-transition row;
- commit all DB mutations together.

A capacity counter update should use a conditional UPDATE ... WHERE current_count < limit RETURNING operation, or an equivalent lock-safe reservation table. A read-then-write check across separate HTTP requests is race-prone.

### 3.3 Idempotent enqueue result
Return:
- CREATED with new job_id;
- EXISTING with prior job_id/status for same key/fingerprint;
- CONFLICT for same key/different fingerprint;
- USER_LIMIT/GLOBAL_LIMIT/CLASS_LIMIT when reservation fails;
- STORAGE_UNAVAILABLE if payload/DB commit cannot complete.

## 4. Atomic claim operation

### 4.1 Claim transaction
A claim operation should run in one database transaction:
1. authenticate worker identity and allowed job classes;
2. select one eligible QUEUED/RETRY_WAIT row in deterministic scheduling order;
3. lock the selected row;
4. atomically update state to CLAIMED;
5. assign worker_id, fresh lease token/generation, lease_expires_at and attempt_id;
6. increment attempt_count;
7. bind the job to current contract/registry/worker build digests;
8. insert a claim event;
9. commit and return the claimed job reference.

PostgreSQL SELECT ... FOR UPDATE SKIP LOCKED can reduce lock contention among concurrent consumers of queue-like tables. Its result is intentionally not a globally consistent view, so it must be paired with deterministic ordering, starvation tests and bounded transactions. [PostgreSQL SELECT locking clause](https://www.postgresql.org/docs/current/sql-select.html).

### 4.2 Ordering
- order by scheduling class/priority, next_attempt_at, queued_at and a unique final tie-breaker (job_id);
- use per-owner fairness policy from Batch 413;
- do not use OFFSET for queue claims;
- avoid holding locks while the worker performs computation;
- claim one bounded batch/slot per transaction.

### 4.3 Claim response
Return only:
- job_id, attempt_id;
- lease token/generation;
- owner-scoped payload reference and digest;
- contract/registry snapshot;
- resource budget;
- deadline;
- cancellation generation;
- output policy.

Do not return arbitrary database columns or service credentials.

## 5. Lease and heartbeat transactions

Heartbeat mutation must include:
- job_id;
- attempt_id;
- worker_id;
- current lease token/generation;
- expected active state;
- progress stage.

The database update succeeds only when all fields match and the lease has not already been superseded/revoked. It sets heartbeat_at and lease_expires_at using database time, subject to a maximum job deadline.

Rules:
- worker clock is informational; database clock is authoritative;
- expired lease cannot be resurrected;
- renewal cannot extend beyond max_deadline;
- duplicate heartbeat is idempotent for the same token;
- stale token returns LEASE_LOST;
- worker must stop or quarantine work on LEASE_LOST;
- heartbeat must not change payload, owner, contract or resource budget.

## 6. Fencing token and stale-worker protection

Use both:
- unguessable lease token for authorization of the active attempt;
- monotonic lease_generation/state_version for ordering and stale-write detection.

Every worker mutation includes the current token/generation. Completion uses a compare-and-set condition:
- current state is RUNNING;
- lease token matches;
- generation matches;
- worker_id matches;
- contract/registry/runtime digest matches;
- cancellation has not won;
- output reference/digest is valid.

If any condition fails, the update affects zero rows and returns a stable stale-attempt result. The worker must discard its output and must not attempt a second unconditional PATCH.

A random UUID alone is not a complete fencing protocol if downstream side effects are not also idempotency-bound. The attempt generation must be included in result writes and any external side-effect idempotency key.

## 7. Start, complete and fail transitions

### 7.1 Start
CLAIMED → RUNNING only when:
- lease is current;
- worker build/lock/native/model digests match approved policy;
- payload digest verified;
- contract and registry snapshot accepted;
- budget admission succeeds;
- no cancellation/revocation/expiry is present.

### 7.2 Complete
RUNNING → SUCCEEDED only when:
- current lease/fencing token matches;
- output is durable and digest verified;
- output byte/cardinality budget passed;
- schema/semantic verification receipt exists at required level;
- display decision is recorded;
- cancellation has not already won;
- state transition and outbox event commit atomically.

A completed computation with no durable output is not SUCCEEDED. A valid output with failed verification is not a learner-visible verified success; use a separate completed-but-withheld state only if the approved job state machine defines it.

### 7.3 Fail
RUNNING → RETRY_WAIT or FAILED_FINAL only when:
- current lease matches;
- error code is stable and sanitized;
- retry classification is R0/R1/R2 from Batch 411;
- attempt count/max attempts and next_attempt_at are checked;
- ambiguous side effects route to manual review/DEAD_LETTER.

## 8. Cancellation and completion race

Both cancellation and completion must lock/update the same job row under a transaction.

- If completion commits first, cancellation returns ALREADY_TERMINAL and cannot retroactively claim the output was never produced.
- If cancellation commits first, state becomes CANCEL_REQUESTED; completion predicate fails and output must be withheld.
- Worker acknowledgement transitions CANCEL_REQUESTED → CANCELLED only when process/provider stop is confirmed.
- If stop cannot be confirmed, mark cancellation pending/DEAD_LETTER and retain the fence; do not release capacity as if the process stopped.
- Cancellation request is owner-authorized and idempotent.
- Terminal state cannot be reopened.

The transaction race must be tested under concurrent sessions, not simulated only with unit tests.

## 9. Retry transaction

Retry scheduling must atomically:
- check current lease token;
- classify failure as retryable;
- verify idempotency policy;
- increment attempt history;
- calculate next_attempt_at using server-side policy;
- release current lease;
- reserve future capacity or mark RETRY_WAIT;
- persist stable failure reason and retry event.

If the external provider may have completed a non-idempotent operation but the response was lost, state becomes AMBIGUOUS/DEAD_LETTER; no automatic retry.

## 10. Expiry and reconciliation

Expiry operation:
- marks eligible job EXPIRED;
- denies payload/output retrieval immediately;
- schedules protected object deletion;
- releases capacity only after active execution is confirmed stopped;
- writes an expiry event and deletion tombstone.

Reconciliation operation:
- identifies expired leases;
- compares worker heartbeat/build and attempt state;
- fences stale attempts;
- requeues only idempotent safe work;
- marks ambiguous work DEAD_LETTER;
- detects orphan payload/output objects;
- repairs capacity counters from authoritative job states;
- reports mismatch without silently changing unrelated jobs.

Reconciliation must be idempotent and safe to run repeatedly.

## 11. Supabase/PostgREST trust boundary

Current API uses Supabase REST with a service-role key. The service_role is broad and bypasses ordinary RLS protections. Therefore:
- never send the service-role key to browser/mobile clients;
- do not treat RLS as a protection boundary for service_role requests;
- prefer a narrowly scoped RPC interface for queue operations;
- revoke direct mutation rights from any dedicated worker role where feasible;
- if SECURITY DEFINER is used, give the function a dedicated least-privilege owner, fixed search_path and explicit argument checks;
- revoke EXECUTE from PUBLIC/anon/authenticated and grant only the intended role;
- ensure the worker cannot call arbitrary table mutation endpoints;
- keep user-facing reads owner-scoped and preferably enforceable through RLS or narrow owner-check RPC.

A queue RPC executed by the broad service_role does not itself make that credential least-privileged. The deployment must either isolate the credential behind a trusted server-side boundary or use a dedicated database identity with only the required function permissions.

## 12. Transaction and concurrency acceptance scenarios

- [ ] two simultaneous claimers cannot acquire the same current lease;
- [ ] claim rollback leaves job QUEUED/RETRY_WAIT and no capacity leak;
- [ ] enqueue rollback leaves no accepted job and orphan payload is cleaned;
- [ ] lost HTTP response after enqueue returns the same job on retry;
- [ ] same idempotency key with different fingerprint returns conflict;
- [ ] stale heartbeat/complete/fail/cancel returns LEASE_LOST;
- [ ] lease generation monotonically increases;
- [ ] worker cannot resurrect expired lease;
- [ ] cancellation/completion concurrent transaction yields one truthful winner;
- [ ] no SUCCEEDED row exists without durable output reference/digest;
- [ ] no retry is scheduled for ambiguous non-idempotent side effect;
- [ ] capacity reservation/release cannot overbook or underflow;
- [ ] reconciliation is idempotent across repeated runs;
- [ ] worker role cannot mutate unrelated tables;
- [ ] RPC search_path and grants resist function/table shadowing.

## 13. Findings

| ID | Severity | Finding |
|---|---|---|
| TX417-01 | BLOCKER | separate REST reads/PATCH calls cannot provide atomic claim/lease/state transition |
| TX417-02 | HIGH | job claim requires transaction + row lock/conditional update + deterministic scheduling |
| TX417-03 | HIGH | fencing token/generation must be checked by DB on every worker mutation |
| TX417-04 | HIGH | enqueue and capacity reservation must commit atomically |
| TX417-05 | HIGH | completion/cancellation race must serialize on one state record |
| TX417-06 | HIGH | broad service_role RPC caller remains privileged; narrow worker identity is required |
| TX417-07 | MEDIUM | SKIP LOCKED reduces contention but requires starvation/fairness and transaction-duration tests |

## 14. Status and next batch

D-01 remains PENDING. Database transaction boundaries, atomic claim, lease/fencing, heartbeat, completion, cancellation, retry and expiry semantics are specified. No queue RPC or SQL has been implemented.

No SQL, database, RLS, RPC, source, tests, dependency, API, migration, PR, merge, activation or deployment changed.

**Next Batch 418 — D-01 Database State-Machine Enforcement, RPC Privilege Matrix and Supabase RLS/Service-Role Isolation Design.**

- Define role-by-operation access matrix for API, worker, user and operator.
- Specify database-enforced transition graph and immutable job fields.
- Reconcile service_role bypass, RLS, SECURITY DEFINER owner and dedicated worker role options.
- Define grants/revokes and adversarial authorization acceptance tests.
- Documentation-only; no SQL or policy changes.
