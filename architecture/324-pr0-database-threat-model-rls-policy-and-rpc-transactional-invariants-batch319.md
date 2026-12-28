# PR0 Database Threat Model, RLS Policy Matrix and RPC Transactional Invariant Review — Batch 319

**Document ID:** MINDLOOM-ARCH-324  
**Research batch:** 319  
**Status:** IN_RESEARCH / DRAFT — threat model and database policy specification; no DB access or SQL changes  
**Repository:** boni321th-cyber/MindLoom-user  
**Source baseline:** main 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Parent:** Documents 321–323

---

## 1. Executive result

This batch turns the eight-table/two-RPC inventory into an explicit security model.

The most important distinction is between:
- **user-JWT requests**, where Postgres should enforce row ownership through RLS;
- **service-role requests**, which bypass RLS and therefore depend on strict server authorization, row scoping and database-level invariants;
- **guest lesson requests**, which are intentionally public but must not gain learner-data or privileged database access;
- **admin requests**, which may access aggregate cross-user data only after a trusted server-side role check;
- **background voice tasks**, which use privileged database access but must be bound to a server-created job ID and immutable owner.

The source confirms that the API uses service-role credentials for rate-limit RPC, voice job lifecycle, assessment storage/RPC and admin overview. This is not inherently incorrect, but the SQL functions, grants, ownership constraints and concurrency behavior are not available in the checked-in evidence so far. Therefore, no RLS or RPC security claim is certified.

The highest-priority transactional risk is assessment replay: the API checks `submitted_at` before calling `record_assessment_result`. That pre-read is raceable. The database function must atomically claim the question and apply the result inside one transaction.

## 2. Assets and security objectives

### 2.1 Protected assets

- Learner identity and email;
- student profile and preferences;
- lesson sessions and generated lesson content;
- assessment questions, correct answers and explanations;
- mastery scores and learning weaknesses;
- recommendations and learner activity history;
- voice-job ownership, audio result and provider diagnostics;
- rate-limit counters and abuse-control state;
- admin aggregate data;
- Supabase secret/service-role credentials and RPC execution privileges.

### 2.2 Security objectives

1. A student can read or mutate only their own learner rows.
2. A guest can generate a lesson but cannot read or create persisted learner records.
3. A student cannot access another student's session, assessment question, voice job, progress or profile by guessing UUIDs.
4. Correct answers and assessment internals are not directly exposed to browser roles.
5. Privileged RPCs cannot be called by anon/authenticated clients.
6. A question can be submitted at most once, even under concurrent requests.
7. Rate limits remain atomic across multiple API instances.
8. Voice job owner identity cannot be changed after creation.
9. Admin cross-user access requires trusted server-managed authorization claims.
10. A compromised client cannot escalate to service-role privileges.
11. All database operations are bounded, auditable and fail closed where security depends on them.

## 3. Principals and trust boundaries

| Principal | Identity proof | Expected database authority | Trust level |
|---|---|---|---|
| Anonymous internet visitor | No Supabase user JWT | No direct learner-data access; public lesson endpoint only | Untrusted |
| Supabase anon role | Publishable key without user JWT | Explicitly granted public operations only; no learner rows | Untrusted |
| Authenticated student | Valid Supabase Auth JWT | Own-row operations through RLS | Authenticated but untrusted input |
| Admin user | Valid Auth JWT plus trusted `app_metadata.role=admin` | Admin API path; privileged server reads after role check | Elevated user, still validate every request |
| API server | Server environment and verified user token | User JWT for ordinary data; service role for explicitly privileged workflows | Trusted service boundary |
| Background voice task | Internal task closure with server-created job ID | Update/read only its voice job; no caller-controlled owner | Trusted worker execution, limited scope |
| Supabase service_role | Secret/service key held by backend | Bypasses RLS; full database authority permitted by grants | Critical secret boundary |
| CI migration test | Disposable PostgreSQL credentials | Disposable test schema only | Isolated test principal |

### 3.1 Guest boundary

The `POST /api/lesson` route permits no Authorization header and applies guest rate limits. If a token is supplied, it validates the token rather than silently downgrading an invalid token to guest access.

The guest path must remain separate from:
- Supabase user profile bootstrap;
- session persistence;
- progress;
- assessment;
- voice jobs, which are account-only;
- admin endpoints.

A guest request must never reach a service-role table/RPC path merely because the user supplies a forged `user_id`, `session_id` or other JSON field.

### 3.2 Authenticated student boundary

The API validates the bearer token with Supabase Auth. For ordinary learner-table operations, it forwards the student's JWT to PostgREST. The browser client uses a publishable key and PKCE session flow.

RLS must enforce ownership in the database. Application query filters are additional defense, not a substitute for database policy.

### 3.3 Service-role boundary

Supabase secret/service-role credentials bypass RLS. Treat every service-role call as a privileged internal API:
- authenticate the caller first;
- authorize the exact operation;
- derive owner IDs from verified identity or trusted stored rows;
- scope all row access;
- constrain RPC arguments;
- restrict EXECUTE grants;
- audit the SQL function body and its transaction behavior.

Do not assume that an endpoint is safe because its function name is not exposed in the frontend.

### 3.4 Admin boundary

The inspected `admin_overview` route checks `user.app_metadata.role == "admin"` before using service-role queries. This is the correct class of trusted claim to review; user-editable `user_metadata` must never grant admin access.

Still required:
- confirm no user-facing route can modify app_metadata;
- test non-admin JWTs with forged user_metadata role;
- test expired/revoked admin JWTs;
- test admin claim removal;
- verify the route never accepts an admin ID/role supplied in request JSON.

## 4. Threat catalogue

| Threat ID | Attack | Impact | Primary controls | Required proof |
|---|---|---|---|---|
| THR001 | Student A guesses Student B's profile/session UUID | Cross-user data disclosure/modification | RLS + owner filter | two-user DB tests |
| THR002 | Student changes `student_id` or `user_id` in request body | Write rows under another identity | derive identity from JWT; RLS WITH CHECK | forged-owner tests |
| THR003 | Guest sends forged Authorization/body identity | Unauthorized persistence | strict token validation; guest path has no learner writes | guest route integration tests |
| THR004 | Client calls service-only RPC directly | Rate-limit or mastery manipulation | EXECUTE ACL; private schema if suitable | role-level RPC denial tests |
| THR005 | Concurrent duplicate assessment submissions | Double mastery increments or duplicate events | row lock + atomic submitted claim | concurrent transaction test |
| THR006 | Student supplies mismatched session/subject/skill RPC args | Poisoned mastery records | derive fields from locked question/session row | tampered argument tests |
| THR007 | Rate-limit RPC uses non-atomic read/write | Parallel requests exceed quota | atomic UPSERT/locking | concurrent bucket stress test |
| THR008 | Attacker chooses arbitrary rate-limit bucket | Quota bypass or counter poisoning | backend-generated bucket; strict input validation | bucket injection tests |
| THR009 | Service key leaks to browser/build output | Full data exposure | server-only env, secret scanning, bundle inspection | build artifact scan |
| THR010 | Admin role granted through user-editable metadata | Full learner data exposure | app_metadata only; server-managed role provisioning | forged metadata tests |
| THR011 | Voice job IDOR | Another user's audio/result exposed | owner filter in poll query; no direct client grants | cross-user job tests |
| THR012 | Voice job owner reassignment | Job takeover/data leak | immutable user_id FK/trigger and restricted updates | DB mutation rejection test |
| THR013 | Stale worker overwrites terminal job state | Result/status corruption | compare-and-set state transition | concurrent worker/state tests |
| THR014 | Expiry cleanup deletes active job | Lost in-flight audio | expiry predicate and state-aware cleanup | boundary-time tests |
| THR015 | Public SECURITY DEFINER RPC leaks tables | Data exfiltration or privilege escalation | safe search_path, explicit grants, function audit | role invocation tests |
| THR016 | Missing grants mistaken for RLS denial | Deployment failure or accidental broad grants | explicit grant matrix | pg_catalog privilege tests |
| THR017 | SQL injection through dynamic PostgREST filters | Unauthorized row access | URL encoding, allowlisted identifiers, parameterized SQL in RPC | malicious ID/query tests |
| THR018 | Overbroad admin list query leaks more data than intended | Unnecessary PII exposure | field allowlist, row limit, audited admin scope | response-field tests |
| THR019 | Database schema drift outside migration history | Undocumented policy/function changes | tree + remote schema diff + migration list | schema snapshot comparison |
| THR020 | RPC transaction partially applies mastery updates | Inconsistent learner model | single transaction and rollback tests | failure-injection test |

## 5. RLS and grants matrix

The matrix below is the **target policy contract**, not a statement that current policies exist.

Legend:
- **Own** — only rows whose owner equals `auth.uid()`;
- **Deny** — no direct role access;
- **Backend** — service-role only after API authorization;
- **Admin** — server-side trusted admin path;
- **Verify** — exact grants/policies still need SQL evidence.

| Table | anon | authenticated student | service_role | Admin API |
|---|---|---|---|---|
| `student_profiles` | Deny | SELECT/INSERT/limited UPDATE Own | Backend only if required | SELECT limited fields |
| `learning_sessions` | Deny | SELECT/INSERT/UPDATE Own | Backend only if required | SELECT limited fields |
| `skill_mastery` | Deny | SELECT Own; direct writes Deny | Backend/RPC | aggregate only |
| `error_patterns` | Deny | SELECT Own; direct writes Deny | Backend/RPC | aggregate only |
| `learning_recommendations` | Deny | SELECT Own; direct writes Deny | Backend/RPC | limited aggregate |
| `activity_events` | Deny | INSERT Own; SELECT Deny unless required | Backend | SELECT limited recent events |
| `assessment_questions` | Deny | Deny | Backend only | Deny unless explicit admin use |
| `voice_generation_jobs` | Deny | Deny direct; poll via authenticated API | Backend worker | Deny unless explicit admin use |

### 5.1 Required policy predicates

For a table with `user_id`:
- SELECT policy: `USING (user_id = (select auth.uid()))`;
- INSERT policy: `WITH CHECK (user_id = (select auth.uid()))`;
- UPDATE policy: `USING (user_id = (select auth.uid())) WITH CHECK (user_id = (select auth.uid()))`;
- DELETE: deny unless product explicitly requires it.

For `learning_sessions`, owner column is `student_id`, so equivalent policies must compare `student_id` to `auth.uid()`.

For `activity_events`, authenticated insert must bind `user_id` to the caller; browser must not be able to insert an event for another user.

The exact SQL must use the actual column names and table ownership model. Do not copy this conceptual matrix into migrations without schema verification.

### 5.2 Table grants

RLS does not grant table privileges. For every exposed table, verify grants independently:
- anon: no learner-table access;
- authenticated: only required SELECT/INSERT/UPDATE operations;
- service_role: only backend-required privileges;
- admin UI: do not create a broad direct browser grant merely because the API has an admin endpoint.

Do not rely on broad default privileges. Explicitly review existing project defaults and table-specific grants.

## 6. Assessment transactional state machine

### 6.1 Source-observed sequence

The API currently:
1. authenticates a user;
2. reads `assessment_questions` using service-role credentials, filtered by question ID and authenticated student ID;
3. checks `submitted_at` is empty;
4. checks expiry;
5. compares selected option to stored correct option;
6. calls `record_assessment_result` with service role and question/student/session/subject/topic/skill/result metadata;
7. records an activity event using the user's JWT.

The initial owner filter is good evidence of application-level scoping. It does not close the concurrent duplicate-submit race.

### 6.2 Required database state machine

<CodeBlock language="mermaid" editable>
stateDiagram-v2
    [*] --> Issued
    Issued --> Submitted: atomic claim before expiry
    Issued --> Expired: expiry reached
    Submitted --> [*]
    Expired --> [*]
    Submitted --> Submitted: duplicate rejected (no second mutation)
</CodeBlock>

Required invariant:

`one assessment_question row → at most one committed submission result`.

### 6.3 Required transaction algorithm

The SQL function should:
1. lock the question row using its primary key and owner identity;
2. reject if no row exists;
3. reject if `submitted_at IS NOT NULL`;
4. reject if `expires_at <= transaction_timestamp()`;
5. verify session/student linkage against the stored row;
6. derive subject/topic/skill/difficulty/error code from the stored row, not caller-supplied values;
7. validate the selected option and response-time bounds;
8. compute correctness from the stored correct answer;
9. atomically set submitted timestamp and selected option;
10. update mastery/error/recommendation state in the same transaction;
11. return only the minimum safe result required by the API.

A second concurrent transaction must wait for the row lock, then observe the submitted state and fail without changing mastery a second time.

The current API sends `p_is_correct`, `p_subject`, `p_topic_key` and `p_skill_key`. The database function must either independently verify them against the locked question row or be redesigned under a separately approved API/SQL change. A service-role caller is privileged; function arguments are not automatically trustworthy.

### 6.4 Required concurrency tests

- two simultaneous submissions of the same question, same answer;
- two simultaneous submissions, different answers;
- submission racing with expiry;
- submission racing with question deletion/cleanup;
- submission where student_id is forged;
- session_id does not match question;
- skill_key/subject/topic arguments are forged;
- transaction fails after question claim but before mastery update;
- transaction retry after connection loss;
- replay after successful response but before client receives response.

Expected result: at most one committed state transition and one mastery update; all losing requests return a stable conflict/expired/not-found outcome.

## 7. Rate-limit RPC invariant

### 7.1 Source-observed contract

`consume_rate_limit` is called with:
- `p_bucket`;
- `p_window_seconds`;
- `p_limit`.

The API expects a JSON object with boolean `allowed` and may use `retry_after`. The service-role key is used because counters must be shared across serverless instances.

### 7.2 Required invariant

For a given bucket and time window, accepted requests must never exceed the configured limit under concurrency.

The SQL function must:
- use database time as the authoritative window clock;
- perform atomic insert/update or explicit row locking;
- validate bucket length/format and window/limit ranges;
- prevent callers from selecting unlimited or negative limits;
- use a unique key for the logical counter bucket/window;
- return a deterministic allowed/retry_after contract;
- expire or prune old counters safely;
- avoid exposing raw IP/email/user IDs in public counter keys or logs;
- restrict EXECUTE to the intended backend role.

A read-then-write counter is not acceptable because parallel requests can all observe the same previous count.

### 7.3 Abuse tests

- limit N with N+1 sequential requests;
- N+1 concurrent requests;
- same user across multiple API instances;
- guest requests behind trusted/untrusted proxy configurations;
- bucket collision and bucket injection;
- invalid zero/negative/oversized windows and limits;
- database outage under fail-closed and fail-open modes;
- boundary at window rollover;
- cleanup concurrent with counter updates.

## 8. Voice-job state machine and ownership

### 8.1 Source-observed behavior

- API requires an authenticated user for voice-job creation/polling.
- Creation generates a UUID server-side and inserts `user_id` with `queued` status using service role.
- Polling filters by job ID, authenticated user ID and non-expired timestamp.
- Worker updates by job ID using service role and rejects any values containing `user_id`.
- Expiry cleanup deletes rows whose `expires_at` is in the past.
- The checked-in migration adds nullable owner FK and owner/expiry index.

### 8.2 Required state machine

<CodeBlock language="mermaid" editable>
stateDiagram-v2
    [*] --> Queued
    Queued --> Processing
    Processing --> Completed
    Processing --> Failed
    Queued --> Expired
    Processing --> Failed: bounded worker timeout
    Completed --> [*]
    Failed --> [*]
    Expired --> [*]
</CodeBlock>

### 8.3 Required database invariants

- `user_id` is immutable after insert.
- `id` is unique and unguessable (UUID generation remains server-side).
- status values are constrained.
- only valid state transitions are accepted.
- completed jobs require a result; failed jobs require a safe error object.
- polling is owner-scoped and does not expose provider secrets/internal stack traces.
- cleanup never removes unexpired active work.
- terminal records expire according to a documented retention period.
- direct anon/authenticated access to the table is denied unless a future design explicitly permits a narrowly scoped read policy.

The current worker update is keyed by job UUID and checks owner immutability at application level, but the inspected source does not demonstrate a database-level state-transition constraint or compare-and-set status predicate. These remain verification requirements, not confirmed defects.

## 9. RPC function privilege checklist

For both RPCs, and every additional function discovered in the complete SQL inventory:

- [ ] Exact signature and argument types recorded.
- [ ] Function body fetched and SHA-bound.
- [ ] Owner role recorded.
- [ ] SECURITY INVOKER/DEFINER recorded.
- [ ] search_path fixed and safe.
- [ ] All relation/function names schema-qualified where required.
- [ ] EXECUTE grants enumerated for PUBLIC, anon, authenticated, service_role and other roles.
- [ ] PUBLIC/anon/authenticated access revoked where backend-only.
- [ ] Intended backend role has only necessary EXECUTE privilege.
- [ ] Function input sizes and numeric ranges bounded.
- [ ] Transaction behavior and locks documented.
- [ ] Errors do not disclose private rows or internal SQL details.
- [ ] Concurrent/replay behavior tested.
- [ ] No dynamic SQL concatenates untrusted identifiers or SQL fragments.
- [ ] Security-definer functions do not create a public data-exfiltration path.

Supabase notes that SECURITY DEFINER executes with the function owner's privileges and that public-schema function EXECUTE privileges can expose RPC endpoints. This must be checked from actual database metadata, not inferred from Python call sites.

## 10. Evidence collection and test protocol

The next authorized database audit should produce:
- migration path/hash inventory;
- remote migration-history comparison;
- schema-only dump or catalog projection;
- table/column/constraint/index matrix;
- RLS enabled/forced matrix;
- policy definition matrix;
- grants matrix;
- RPC function definition/owner/security/ACL matrix;
- two-user authorization test results;
- assessment and rate-limit concurrency results;
- voice-job ownership/state-transition results.

Use synthetic identities and disposable database state. Never include real learner rows, email addresses, access tokens, API keys or private provider payloads in the report.

## 11. Findings and current status

- THR001–THR020 — threat catalogue created for IDOR, forged ownership, guest boundary, RPC exposure, replay, rate-limit concurrency, service-role misuse, voice job takeover/state corruption and schema drift.
- RLS001 — target row ownership policy defined for all eight known tables; current SQL policy state is unverified.
- ACL001 — grants must be reviewed separately from RLS.
- RPC001 — `record_assessment_result` requires atomic question claim and one-time state transition.
- RPC002 — `consume_rate_limit` requires atomic cross-instance counter mutation.
- RPC003 — both service-role RPCs require explicit EXECUTE restrictions and function security review.
- VOICE001 — voice-job owner and status invariants require database-level proof in addition to current API checks.
- ADMIN001 — admin route uses trusted `app_metadata.role` in source; provisioning path and metadata immutability still require review.
- DB access: NOT PERFORMED.
- SQL/migrations/tests/source: NOT CHANGED.
- Architecture freeze: NOT APPROVED.
- PR0 implementation: NOT AUTHORIZED.

## 12. External technical references

- Supabase Row Level Security: https://supabase.com/docs/guides/database/postgres/row-level-security
- Supabase API keys and Postgres roles: https://supabase.com/docs/guides/getting-started/api-keys
- Supabase secure data guidance: https://supabase.com/docs/guides/database/secure-data
- Supabase Postgres roles: https://supabase.com/docs/guides/database/postgres/roles
- Supabase database advisors: https://supabase.com/docs/guides/observability/advisors

## 13. Next batch

**Batch 320 — PR0 Database Evidence Acquisition Plan, Read-Only Catalog Queries and Synthetic Security Test Design.**

- Specify the exact PostgreSQL catalog queries needed to extract tables, constraints, indexes, policies, grants, functions and function ACLs.
- Define a least-privilege read-only database access profile and safe evidence redaction.
- Build synthetic two-user fixtures and transaction schedules for IDOR, assessment replay, rate-limit races and voice ownership.
- Define evidence receipts and acceptance thresholds.
- Documentation-only; no remote database connection, SQL execution, migration, tests, source, workflow, merge or deployment changes.
