# D-01 Worker/Queue Security Boundary, Database RPC Authorization and Job State Mutation Audit — Batch 416

**Document ID:** MINDLOOM-ARCH-421  
**Research batch:** 416  
**Status:** IN_RESEARCH / DRAFT — database security/source audit; no SQL or policy changes  
**Application source baseline:** main 9fc8cbb210a758fcd88481487e007f64ad81f6ac (revalidate root tree before implementation)  
**Parent:** Documents 411, 412, 415 and 420  
**Decision:** D-01 remains PENDING owner approval

---

## 1. Executive result

This batch inspects the actual Supabase migrations behind the current voice-job and API rate-limit paths. It replaces the earlier schema uncertainty with concrete source evidence.

Confirmed:
- voice_generation_jobs is created with UUID id, four statuses (queued/processing/completed/failed), JSON result/error, created_at and expires_at defaulting to ten minutes;
- the first migration enables RLS, revokes table privileges from anon/authenticated and grants all table privileges to service_role;
- a later migration adds user_id with an auth.users foreign key and owner/expiry index; existing rows intentionally remain NULL and are inaccessible through the owner-filtered API;
- the API creates voice jobs using service_role and includes the authenticated user_id;
- polling uses service_role but explicitly filters job ID + user_id + unexpired row;
- worker update uses service_role and filters only by job ID; Python code rejects attempts to change user_id, but that immutability rule is not enforced by a database transition function/trigger in the inspected migrations;
- there is no voice-job claim/lease/heartbeat/cancellation/attempt RPC in the inspected migration set;
- current worker state mutation is application-controlled and the table check constraint validates only membership in the four status strings, not legal transition order;
- rate-limit history creates public.api_rate_limits and later replaces consume_rate_limit to use private.api_rate_limits, with function execution restricted to service_role.

No SQL, RLS policy, database function, API or worker change was made.

## 2. Exact migration evidence

| Migration | Blob SHA | Relevant behavior |
|---|---|---|
| 20261216041131_mindloom_rls_access_hardening.sql | 3346d5031a24e6805d978d49251cdba4384595a5 | revokes public table privileges from anon/authenticated; grants broad table privileges to service_role; creates owner policies for selected learner tables |
| 20261220000000_mindloom_api_rate_limits.sql | a82d08fef05df212a4a87348961f032b7a661f46 | creates public.api_rate_limits; RLS enabled; service_role grants; SECURITY INVOKER consume_rate_limit |
| 20261222052619_mindloom_voice_generation_jobs.sql | 54fb4b0bc6beae410fedbf0b2e7e4eb367f11618 | creates voice_generation_jobs; RLS enabled; anon/authenticated revoked; service_role all; status enum-like CHECK |
| 20261222090000_restore_private_api_rate_limit_rpc.sql | b4edb1f96dd8d1807693985e24f2469794d8ed6a | creates private.api_rate_limits; private schema/table inaccessible to anon/authenticated; replaces public.consume_rate_limit; service_role-only EXECUTE |
| 20261223160045_mindloom_voice_job_ownership.sql | be28259f7ac17ab4dddae929a5bb7b95263afefb | adds user_id FK ON DELETE CASCADE and owner/expiry index; existing rows remain NULL |

The migration directory was enumerated from the GitHub Contents API. These are source migration definitions; the live Supabase catalog and deployed migration ledger were not queried.

## 3. Current voice job table contract

The inspected creation migration defines:
- id UUID primary key;
- status CHECK in queued, processing, completed, failed;
- result JSONB object or NULL;
- error JSONB object or NULL;
- created_at default now();
- expires_at default now() + 10 minutes.

The later ownership migration adds:
- user_id UUID REFERENCES auth.users(id) ON DELETE CASCADE;
- index on (user_id, expires_at).

Not present in the inspected table definition:
- payload_ref or payload_digest;
- job_type;
- contract/registry/runtime digest;
- attempt_count/max_attempts;
- worker_id;
- lease_token/generation;
- lease_expires_at/heartbeat_at;
- cancel_requested_at/cancel_acknowledged_at;
- next_attempt_at;
- output_ref/output_digest;
- resource_budget_ref;
- explicit state-transition version/sequence;
- idempotency key/fingerprint.

The JSON result constraint verifies only that result is an object. It does not bound bytes, nested cardinality, base64 size, MIME type, ownership or verification receipt.

## 4. RLS and grants: current boundary

The voice-job migration:
- enables RLS;
- revokes all table privileges from anon and authenticated;
- grants all table privileges to service_role.

The broad RLS hardening migration also grants service_role SELECT/INSERT/UPDATE/DELETE on all public tables/sequences. No authenticated-user policy for direct voice_generation_jobs access appears in the inspected migrations.

Consequences:
- browser clients cannot directly read/write the table under the declared grants;
- API uses service_role for job create, poll, update and expiry pruning;
- owner authorization for result polling is enforced in application query construction, not by an authenticated-user RLS policy;
- service_role is a high-privilege boundary and must remain server-side;
- worker/API code using service_role must use narrow, validated database operations and must not trust caller-supplied owner/job references.

This is not by itself proof of a current cross-tenant exploit: the polling query includes user_id. It is a design limitation because object-level authorization depends on every privileged code path constructing the correct predicate.

## 5. Job state mutation audit

### 5.1 Current transitions in source
- create endpoint inserts status=queued;
- _run_voice_job sets status=processing;
- success sets status=completed and writes result/error;
- failure sets status=failed and writes error.

### 5.2 Database enforcement
The table CHECK constraint restricts the status value to four allowed strings. It does not enforce:
- queued → processing → completed/failed only;
- no terminal-state reopening;
- no update from expired/failed to processing;
- only a current worker/attempt can complete;
- owner immutability;
- result only on completed;
- error only on failed;
- lease ownership;
- cancellation precedence;
- attempt sequencing.

The API helper rejects user_id in its values dictionary, but a different privileged code path or direct SQL/service-role client could bypass that Python guard. The DB migration does not add a trigger or RPC to enforce immutable owner or legal transitions.

### 5.3 Worker update predicate
The inspected _update_voice_job sends PATCH with filter id=eq.<job_id> only. It does not include:
- user_id;
- expected current status;
- worker ID;
- lease token;
- attempt ID;
- registry/contract snapshot.

This is acceptable only under the current narrow same-process trusted-code assumption. It is insufficient for a multi-worker queue with lease expiry and stale workers.

## 6. Rate-limit RPC security review

### 6.1 Initial public-table version
The earlier migration creates public.api_rate_limits and defines consume_rate_limit as SECURITY INVOKER with search_path public, pg_temp. It revokes function execution from PUBLIC/anon/authenticated and grants service_role.

### 6.2 Later private-table version
The later migration:
- creates schema private;
- revokes schema usage from PUBLIC/anon/authenticated;
- grants private schema usage to service_role;
- creates private.api_rate_limits;
- enables RLS and revokes table privileges from public/anon/authenticated;
- replaces public.consume_rate_limit;
- uses search_path pg_catalog, pg_temp;
- revokes function EXECUTE from PUBLIC/anon/authenticated;
- grants EXECUTE only to service_role.

The latest migration definition uses the private table. The earlier public.api_rate_limits table may now be unused/orphaned, but this must be confirmed from the live database catalog and migration history before cleanup. Do not delete it based on source inspection alone.

### 6.3 RPC lessons for job queue
- use an atomic database operation for claim/admission/state transitions;
- use fixed search_path and fully qualified table names;
- explicitly revoke EXECUTE from PUBLIC/anon/authenticated;
- grant only to the intended service identity;
- validate every function argument;
- avoid dynamic SQL;
- do not expose service_role key to workers/clients;
- audit function owner, SECURITY DEFINER/INVOKER behavior and RLS bypass explicitly.

## 7. Required database mutation API for a future durable queue

The future queue should expose a narrow set of operations, not general-purpose table PATCH access:

| Operation | Required DB-side validation |
|---|---|
| enqueue_job | authenticated owner or trusted API identity; schema; capacity reservation; payload ref/digest; idempotency uniqueness |
| claim_next_job | worker role/job-type allowlist; atomic row claim; lease token/generation; bounded batch size |
| heartbeat_job | matching job + current lease token + worker identity; bounded lease extension |
| start_attempt | legal state transition; current lease; pinned contract/runtime digest |
| complete_job | current lease; valid terminal state; output ref/digest; result schema/completeness receipt |
| fail_job | current lease; stable error class; retry eligibility and attempt count |
| request_cancel | owner or authorized operator; legal transition; cancellation generation |
| acknowledge_cancel | current lease/worker; process-stop evidence |
| expire_job | expiry and retention policy; remove/deny payload/output refs |
| reconcile_jobs | authorized operator; deterministic stale-lease/orphan handling |

Every operation returns a stable result code and transition sequence. A caller cannot supply a new owner_id or overwrite immutable job identity fields.

## 8. SECURITY DEFINER/INVOKER decision rules

Prefer SECURITY INVOKER when the caller's database role can safely access only the required rows/tables. If SECURITY DEFINER is necessary for a narrowly scoped RPC:
- function owner must be a dedicated least-privilege role, not a broad human/admin role;
- set an explicit safe search_path (prefer pg_catalog plus pg_temp, and schema-qualify application objects);
- revoke default PUBLIC EXECUTE;
- grant EXECUTE only to the required role;
- validate caller/worker identity and all arguments;
- avoid dynamic SQL and untrusted identifier interpolation;
- make owner/lease/state checks inside the function;
- include adversarial tests for role escalation and search-path shadowing.

Do not make the whole worker a database superuser or grant broad table privileges simply to call one queue function.

## 9. Required database security tests

- [ ] anon cannot SELECT/INSERT/UPDATE/DELETE voice jobs.
- [ ] authenticated user cannot directly read another user's job.
- [ ] user A cannot access user B payload/output through API or storage object reference.
- [ ] service_role key is never returned to client or written to logs.
- [ ] worker role cannot mutate owner_id or job identity fields.
- [ ] stale lease token cannot heartbeat/complete/fail/cancel another attempt.
- [ ] invalid status transition is rejected in database, not only Python.
- [ ] complete_job cannot set SUCCEEDED without output reference/digest and required receipt.
- [ ] cancelled/expired/revoked job cannot become active.
- [ ] claim operation cannot issue two active leases for one job.
- [ ] RPC EXECUTE is denied to PUBLIC/anon/authenticated.
- [ ] function search_path cannot be shadowed by attacker-controlled schema objects.
- [ ] private schema/table remains inaccessible to ordinary roles.
- [ ] rate-limit RPC is callable only by approved server identity.
- [ ] public.api_rate_limits is classified as active or obsolete using live catalog evidence before cleanup.

## 10. Findings

| ID | Severity | Finding |
|---|---|---|
| DBSEC416-01 | HIGH | voice job table has only four statuses and no DB-enforced legal transition graph |
| DBSEC416-02 | HIGH | owner immutability currently relies on a Python helper guard for service-role updates |
| DBSEC416-03 | HIGH | worker update filters by job ID only; no lease/attempt/expected-state fencing |
| DBSEC416-04 | HIGH | service_role has broad table privileges; future workers need narrow mutation RPC boundary |
| DBSEC416-05 | HIGH | no claim/heartbeat/cancel/complete job RPC exists in inspected migrations |
| DBSEC416-06 | MEDIUM | rate-limit migration history contains public and private counter tables; live usage must be verified before cleanup |
| DBSEC416-07 | MEDIUM | existing voice job owner filtering is present on polling, but DB-side owner RLS policy is not present in inspected migrations |

## 11. Status and next batch

D-01 remains PENDING. The actual voice job schema, RLS/grants, ownership migration, status constraints and rate-limit RPC privilege model have been inspected. The current implementation is a service-role-mediated, same-process background task flow; it is not yet a lease-based multi-worker queue.

No SQL, RLS policy, RPC, source, test, database, queue, worker, API, migration, PR, merge, activation or deployment changed.

**Next Batch 417 — D-01 Database Queue Transaction Semantics, Atomic Claim RPC and Lease-Fencing Contract.**

- Define transaction boundaries for enqueue, capacity reservation, claim, heartbeat, completion and cancellation.
- Specify Postgres row-locking/conditional-update semantics and idempotent RPC results.
- Define lease token/generation and stale-worker fencing at DB level.
- Address Supabase REST/RPC constraints and service-role trust boundary.
- Documentation-only; no SQL or database change.
