# D-01 Database State-Machine Enforcement, RPC Privilege Matrix and Supabase RLS/Service-Role Isolation Design — Batch 418

**Document ID:** MINDLOOM-ARCH-423  
**Research batch:** 418  
**Status:** IN_RESEARCH / DRAFT — database authorization/state-machine design; no SQL or policy changes  
**Application source baseline:** main 9fc8cbb210a758fcd88481487e007f64ad81f6ac (revalidate before implementation)  
**Parent:** Documents 416, 417, 421 and 422  
**Decision:** D-01 remains PENDING owner approval

---

## 1. Executive result

The current voice-job design relies on service_role for database operations and application code for owner filtering/state mutation. Supabase confirms that service_role bypasses RLS; RLS policies therefore do not constrain service_role queries. The current source has an owner filter in polling and a Python guard against changing user_id, but the database does not enforce the complete job state machine or worker lease.

The target must combine:
- least-privilege table/function grants;
- RLS for user-owned reads;
- narrow queue RPC operations;
- immutable job identity fields;
- database-enforced legal transitions;
- dedicated worker/API identities where practical;
- append-only transition/audit history.

Supabase recommends keeping service_role/secret keys server-side because they bypass RLS, using RLS for user-row authorization, and preferring SECURITY INVOKER functions; SECURITY DEFINER requires an explicit safe search_path. [Supabase API keys](https://supabase.com/docs/guides/getting-started/api-keys), [Supabase RLS](https://supabase.com/docs/guides/database/postgres/row-level-security), [Supabase database functions](https://supabase.com/docs/guides/database/functions).

No database, SQL, grant, policy or API change was made.

## 2. Role-by-operation matrix

| Principal | Enqueue | Read own status | Read output | Claim | Heartbeat | Complete/fail | Cancel own | Admin/reconcile |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| anon | no | no | no | no | no | no | no | no |
| authenticated user | via API/RPC only | yes, sanitized | owner-authorized result endpoint | no | no | no | via API/RPC | no |
| API application role | narrow enqueue/cancel/read RPC | owner-scoped | owner-scoped retrieval RPC | no | no | no | yes after owner check | no |
| queue_worker role | no arbitrary enqueue | only claimed job payload ref | only current job output refs | yes, allowlisted classes | current lease only | current lease only | acknowledge only | no |
| operator role | no ordinary learner job mutation | audited support scope | audited support scope | no | no | no direct state override | audited emergency action | approved reconciliation only |
| migration/schema owner | schema migration | not runtime | not runtime | no | no | no | no | schema-only |
| service_role | current broad access; target should avoid routine direct job DML | no routine bypass | no routine bypass | only through approved RPC if retained | only through approved RPC | only through approved RPC | only through approved RPC | restricted/audited |

The service_role row is deliberately qualified: the current migration grants it broad table privileges. The future design must reduce direct job-table use by ordinary API/worker code. A role with BYPASSRLS is not made least-privileged by adding RLS policies.

## 3. User access: RLS and column boundaries

Recommended user access:
- enable RLS on job metadata table;
- SELECT policy uses authenticated user identity = job owner;
- no direct INSERT/UPDATE/DELETE for authenticated clients;
- expose only sanitized status fields;
- do not expose payload_ref, raw result JSON/base64, lease token, worker identity, internal error details or service metadata;
- output retrieval occurs through an owner-authorized API/RPC that checks job state, expiry, display policy and output digest.

A policy can restrict rows but does not automatically restrict columns. Use column-level grants or a narrow view/RPC response to prevent a user selecting internal columns.

Legacy rows with NULL user_id remain inaccessible to ordinary users and should be handled through an explicit cleanup/retention decision, not silently assigned to an owner.

## 4. API and worker identity separation

### 4.1 API application
- authenticates learner through Supabase Auth;
- derives owner_id from verified JWT, never from arbitrary request body;
- calls narrow enqueue/status/cancel functions;
- cannot claim/complete jobs;
- cannot change immutable owner/contract/payload identity;
- does not expose service-role key.

### 4.2 Queue worker
Preferred:
- dedicated custom Postgres role with no BYPASSRLS and only EXECUTE on required queue functions;
- no direct DML on arbitrary application tables;
- worker identity bound to allowlisted job classes and build/lock digest;
- each function validates worker identity, current lease token/generation and expected state.

If a dedicated custom role cannot be used through the current Supabase deployment, place a narrow trusted server-side RPC gateway between worker and database. Do not give an isolated parser/native/model worker a general service_role key.

### 4.3 Operator
- read-only diagnostic access by default;
- emergency revoke/disable action is separately authenticated and audited;
- no manual status update that skips the transition graph;
- manual reconciliation produces a reasoned event and evidence reference.

## 5. RPC privilege strategy

Preferred order:
1. SECURITY INVOKER with explicit table grants and RLS where the caller's role can perform the required operation safely.
2. Narrow SECURITY DEFINER function only when privilege elevation is genuinely needed.
3. Dedicated function owner with minimum table/column privileges, not postgres/superuser.
4. Fixed empty search_path (or other explicitly reviewed safe path) and schema-qualified object names.
5. REVOKE EXECUTE from PUBLIC, anon and authenticated by default; GRANT only to exact caller role.
6. Validate every argument, role/worker identity, job owner, lease, state and immutable digest inside the function.
7. Keep functions in a non-exposed schema where possible; if exposed for PostgREST, execute grants must remain narrowly restricted.
8. No dynamic SQL or untrusted identifier interpolation.
9. Test function owner, role membership, BYPASSRLS and search_path behavior from live pg_catalog.

Supabase's RLS documentation warns that SECURITY DEFINER runs as its creator and can bypass RLS when owned by a privileged role; it recommends setting search_path to empty and schema-qualifying references. A function in an exposed schema is callable through the Data API when execute privileges allow it. [Supabase RLS — security definer guidance](https://supabase.com/docs/guides/database/postgres/row-level-security).

## 6. Database-enforced state machine

### 6.1 Allowed transitions

| From | To | Actor |
|---|---|---|
| CREATED | QUEUED / FAILED_FINAL | API enqueue function |
| QUEUED | CLAIMED / CANCELLED / EXPIRED | queue claim / owner cancel / expiry function |
| RETRY_WAIT | CLAIMED / CANCELLED / EXPIRED / DEAD_LETTER | queue claim / owner cancel / expiry/reconcile |
| CLAIMED | RUNNING / CANCEL_REQUESTED / RETRY_WAIT / DEAD_LETTER | current lease worker / owner cancel |
| RUNNING | SUCCEEDED / RETRY_WAIT / FAILED_FINAL / CANCEL_REQUESTED / DEAD_LETTER | current lease worker / owner cancel |
| CANCEL_REQUESTED | CANCELLED / DEAD_LETTER | current worker acknowledgement / operator reconciliation |
| terminal | no transition | none; immutable |

The database must reject every other transition, even if the caller is service_role or a privileged worker function.

### 6.2 Immutable fields
- job_id;
- owner_id;
- job_type;
- request idempotency key and fingerprint;
- payload_ref/digest after enqueue;
- contract_id/version;
- registry snapshot digest;
- creation timestamp;
- max_attempts and original budget class;
- tenant identity where applicable.

A new semantic request creates a new job. It does not mutate the old job's contract or payload.

### 6.3 Conditional invariants
- QUEUED requires payload_ref/digest and capacity reservation.
- CLAIMED/RUNNING requires worker_id, attempt_id, lease_token and lease expiry.
- SUCCEEDED requires output_ref/digest and successful persistence; verification/display receipt status is separate and must be present where required.
- FAILED_FINAL requires stable error_code.
- CANCELLED requires cancellation request and worker/queue acknowledgement as applicable.
- EXPIRED requires expiry timestamp and retrieval denial.
- RETRY_WAIT requires retryable classification, next_attempt_at and attempt budget remaining.
- state_version increments on every successful transition.

### 6.4 Enforcement layers
- CHECK constraints for local field invariants;
- unique constraints for idempotency/active lease invariants where possible;
- transition functions for transactional state changes;
- trigger as defense-in-depth for immutable fields/illegal status change if direct DML remains possible;
- revoke direct table UPDATE/DELETE from application and worker roles;
- append-only job_transition_events with actor, previous/new state, attempt, lease generation, reason and timestamp.

A trigger alone is not enough if broad privileged roles can disable triggers or mutate the table. The grant/function boundary is primary; trigger is secondary.

## 7. Privilege matrix for database objects

| Object | anon | authenticated | API role | worker role | operator |
|---|---:|---:|---:|---:|---:|
| job metadata table | none | SELECT own sanitized columns via RLS | no direct DML | no direct DML | read-only audited |
| payload/output object table | none | none | narrow owner RPC | claimed-job only through RPC | audited support |
| transition event table | none | none | no write | append via transition RPC | read-only |
| enqueue RPC | none | none/direct no | EXECUTE | none | none |
| read-status RPC/view | none | owner-scoped | EXECUTE | claimed-job scope | audited |
| claim RPC | none | none | none | EXECUTE | none |
| heartbeat RPC | none | none | none | EXECUTE current lease | none |
| complete/fail RPC | none | none | none | EXECUTE current lease | none |
| cancel RPC | none | none/direct no | EXECUTE after verified owner | acknowledge only | emergency revoke path |
| expire/reconcile RPC | none | none | none | no | EXECUTE audited role |
| rate-limit RPC | none | none | server role only | only if specifically required | none |

Exact role names and grants must be checked against the live Supabase catalog before writing migrations.

## 8. Service-role isolation decision

Current source/migrations grant service_role broad table access and use it for voice job reads/writes. Supabase documents that service_role/secret keys map to a BYPASSRLS role. Therefore:
- RLS cannot protect against a leaked or misused service_role credential;
- application owner filters are a critical current control but easy to omit in new endpoints;
- do not give this credential to third-party/native workers;
- do not assume an RPC wrapper restricts service_role if it can still call direct table endpoints;
- if direct DML is revoked on the queue table, ensure the new function owner/role can perform only the required operations;
- keep the service key in the API secret store and rotate if exposure is suspected.

Supabase API-key documentation states that the service_role/secret key bypasses RLS and must remain in server-controlled components. [Supabase API keys](https://supabase.com/docs/guides/getting-started/api-keys), [Supabase secure data](https://supabase.com/docs/guides/database/secure-data).

## 9. Security acceptance tests

- [ ] anon cannot access any job data or RPC.
- [ ] authenticated user can read only own sanitized status.
- [ ] authenticated user cannot select payload/result/lease/internal error columns.
- [ ] authenticated user cannot directly insert/update/delete job rows.
- [ ] API role can enqueue/read/cancel only through narrow RPC.
- [ ] queue_worker cannot access unrelated tables or claim unapproved job classes.
- [ ] queue_worker cannot update table directly.
- [ ] service_role direct job DML is removed from normal worker path.
- [ ] custom role has no BYPASSRLS and no unintended inherited privileges.
- [ ] SECURITY DEFINER owner is not postgres/superuser and has least privileges.
- [ ] SECURITY DEFINER uses fixed safe search_path and qualified names.
- [ ] RPC EXECUTE grants are exact and PUBLIC/anon/authenticated are revoked.
- [ ] illegal status transition is rejected in database.
- [ ] immutable owner/payload/contract fields cannot be changed.
- [ ] stale lease cannot heartbeat/complete/fail/cancel.
- [ ] transition event is append-only and state_version is monotonic.
- [ ] RLS and grants are both tested; missing grants and policy failures are distinguished.
- [ ] service-role secret is absent from client bundles/logs.

## 10. Migration strategy

1. Query live pg_roles, role memberships, table grants, RLS flags/policies, function owners/SECURITY settings and exposed schemas.
2. Inventory every code path that reads/writes voice_generation_jobs with service_role.
3. Design new schema/state machine additively; preserve current job reads during migration.
4. Create private/narrow functions and grants in a migration reviewed separately.
5. Backfill/expire legacy rows with NULL user_id according to retention policy.
6. Move API reads to owner-scoped access and worker mutations to lease RPC.
7. Revoke direct DML only after all callers are migrated and tested.
8. Add DB transition tests and cross-tenant adversarial tests.
9. Deploy behind a disabled per-identity/queue flag; verify no jobs are lost.
10. Roll back by restoring the prior compatible schema/function version; never remove audit evidence.

No migration is authored or applied by this batch.

## 11. Findings

| ID | Severity | Finding |
|---|---|---|
| RLS418-01 | HIGH | service_role bypasses RLS; existing owner filters are application-enforced |
| RLS418-02 | HIGH | direct job-table mutation must be replaced by narrow transition RPCs |
| RLS418-03 | HIGH | current service_role has broad table privileges; dedicated worker role is preferred |
| RLS418-04 | HIGH | database does not currently enforce legal state transitions/immutable job identity |
| RLS418-05 | HIGH | RLS and grants must be tested as separate authorization layers |
| RLS418-06 | MEDIUM | SECURITY DEFINER requires low-privilege owner, fixed search_path and explicit EXECUTE grants |

## 12. Acceptance gates

- [ ] Role-by-operation matrix is implemented and reviewed against live roles.
- [ ] User reads are owner-scoped by database policy or narrow RPC, not only application filters.
- [ ] Worker has no broad service-role credential where a restricted role is feasible.
- [ ] Direct table mutation is revoked from runtime roles after migration.
- [ ] State machine and immutable fields are enforced in database.
- [ ] RPCs validate actor, owner, state, lease and digests.
- [ ] RLS, grants, role membership, function owner and search_path tests pass.
- [ ] Existing API and voice job paths are migrated without data loss.
- [ ] No SQL, grant, policy, API, schema, test or deployment change is made by this batch.

## 13. Status and next batch

D-01 remains PENDING. The target database role model, RLS/column boundaries, RPC grants, state-machine enforcement and service-role isolation are specified. Current implementation remains service-role mediated and is not yet a least-privilege multi-worker queue.

No SQL, grant, RLS policy, RPC, source, test, dependency, API, database, migration, PR, merge, activation or deployment changed.

**Next Batch 419 — D-01 Supabase Live Catalog Verification Checklist and Safe Migration/Backfill Plan.**

- Define exact live-catalog queries to reconcile migrations with deployed roles, grants, RLS and functions.
- Identify migration drift and legacy voice job handling.
- Specify safe backfill, validation and rollback gates before any queue schema migration.
- Separate source migration evidence from deployed database evidence.
- Documentation-only; no live database query or migration applied.
