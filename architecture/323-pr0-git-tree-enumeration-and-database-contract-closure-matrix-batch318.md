# PR0 Full Git-Tree Enumeration Strategy and Database Contract Closure Matrix — Batch 318

**Document ID:** MINDLOOM-ARCH-323  
**Research batch:** 318  
**Status:** IN_RESEARCH / DRAFT — repository tree and database evidence protocol; no remote database access or implementation  
**Repository:** boni321th-cyber/MindLoom-user  
**Pinned main commit:** 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Pinned main tree:** 60c7a46e0a10fffacf5b85f347ea25ff51f5c875  
**Parent:** Documents 321 and 322

---

## 1. Executive result

Batch 317 proved that the repository-wide source manifest cannot be marked complete from a list of individually fetched files. The current GitHub connector exposes file retrieval and code search but no dedicated recursive Git-tree or directory-list action. Directory paths passed to the file fetch action fail, and repository code-search probes returned no indexed results.

The correct repository-level evidence primitive is the **Git tree object**, not guessed directory paths or filename search. The pinned main tree SHA is known from Batch 316, so a read-only Git Trees API request can enumerate the exact commit snapshot.

The database audit must also separate:
- migration files checked into Git;
- migration versions recorded by the remote database;
- actual live PostgreSQL schema;
- grants and RLS policies;
- RPC function bodies, owners, security mode and execute privileges;
- external dashboard-managed configuration.

A single SQL migration test or a migration-history list is not proof that all six categories agree.

No GitHub tree, Supabase database or dashboard operation was executed in this batch. This document defines the exact closure method and the evidence matrix.

## 2. Git-tree enumeration: authoritative method

### 2.1 Pinned input

Use:
- repository: `boni321th-cyber/MindLoom-user`;
- commit: `58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443`;
- tree: `60c7a46e0a10fffacf5b85f347ea25ff51f5c875`.

Do not enumerate `main` as a mutable ref and then assume it represents this snapshot. Resolve the commit first, then enumerate the tree SHA from that commit.

### 2.2 Git Trees REST endpoint

GitHub documents the endpoint:

`GET /repos/{owner}/{repo}/git/trees/{tree_sha}?recursive=1`

The response includes tree entries with:
- path;
- mode;
- object type;
- object SHA;
- size for blobs;
- URL.

Relevant modes:
- `100644`: regular file;
- `100755`: executable file;
- `040000`: subtree;
- `120000`: symbolic link;
- `160000`: submodule commit.

The recursive response has a documented maximum of 100,000 entries and 7 MB. It can return `truncated: true`; that flag must never be ignored. If truncated, fetch the root tree non-recursively and recursively enumerate each subtree by its own SHA until all leaf entries are accounted for.

### 2.3 Required tree algorithm

1. Fetch the commit object for the pinned commit and verify its tree SHA equals the recorded tree.
2. Request the tree recursively by the exact tree SHA.
3. If `truncated=false`, accept the returned path set as the tree snapshot only after validating unique normalized paths and all entry types/modes.
4. If `truncated=true`, restart from the root tree non-recursively and perform deterministic depth-first traversal of each subtree.
5. For every subtree, bind its path prefix and subtree SHA; detect repeated tree SHAs at different paths without conflating the paths.
6. Record blobs, executable blobs, symlinks and submodules distinctly.
7. For each required blob, fetch bytes and independently calculate raw SHA-256; compare the Git blob SHA with the tree entry SHA.
8. Record LFS pointer blobs as pointers; do not claim the referenced LFS payload was inspected unless separately retrieved and hash-verified.
9. Sort the canonical manifest by normalized UTF-8 path bytes, then mode, object type and object SHA.
10. Compute a source-set digest over canonical manifest bytes and retain the exact tree response as a noncanonical acquisition receipt.

### 2.4 Tree integrity invariants

- Every returned entry path is unique.
- Every tree entry's mode and type combination is valid.
- Every directory traversal ends in a leaf or explicit error.
- Every subtree is fetched at most once per unique path+tree SHA pair.
- No path escapes the repository root through normalization.
- No submodule is treated as an ordinary source file.
- No symlink target is followed implicitly.
- No truncated response can produce COMPLETE.
- No source file is fetched from a branch ref after the commit snapshot is pinned.

### 2.5 Current connector limitation

The GitHub tool set available in this session contains `fetch_file`, code `search`, commit and repository metadata actions, but no tree-fetch/directory-list action. `fetch_file` successfully returns known files but returns an action failure for directory paths; code search returned no indexed matches for the targeted SQL/RPC searches.

Therefore, the exact tree enumeration remains **NOT EXECUTED**. The correct next action is to use an authorized GitHub API client/action that supports the Git Trees endpoint, or a verified local checkout at the pinned commit. Do not replace this with guessed paths or treat 404 probes as a directory inventory.

## 3. Repository path inventory contract

After tree retrieval, classify every path under these groups:

| Path group | Required purpose | Classification |
|---|---|---|
| `app/**` | UI pages, client/server components, API calls, auth, lesson/board/audio, forms | frontend contract |
| `lib/**`, `utils/**` | shared client/server SDKs and contract helpers | frontend/data access |
| `public/**` | static assets, fonts, manifests, service workers | browser delivery |
| `src/engines/**` | subject engines, GlobalCore, handlers | core extraction/runtime |
| `api/**` | HTTP schemas, routes, auth, persistence, service-role usage | API/database contract |
| `supabase/migrations/**` | ordered schema and function migrations | database source of truth |
| `supabase/schemas/**` | declarative schema definitions if present | database source of truth |
| `supabase/functions/**` | Edge Functions and their contracts | backend execution |
| `tests/**`, `app/tests/**` | unit, integration, security and browser tests | test evidence |
| `scripts/**` | inventory/build/release/audit scripts | toolchain and execution trust |
| `.github/workflows/**` | CI triggers, permissions, secrets, artifacts | CI trust |
| root manifests | Python/Node package manifests, lockfiles, version files | reproducibility |
| deployment manifests | Vercel, Render, Docker, hosting and worker declarations | deployment compatibility |
| docs/architecture/** | approved decisions, canonical contracts, source references | owner decision evidence |

Every path must receive one or more roles. Unknown source-like extensions or new paths must be surfaced as scope drift, not silently excluded.

## 4. Database contract closure: evidence layers

### DBC-0 — Git migration source

For each SQL migration:
- timestamp and filename;
- blob SHA and raw SHA-256;
- full SQL text;
- referenced objects;
- object creation/alteration order;
- transaction assumptions;
- grants and policies;
- idempotency characteristics;
- dependencies on extensions or managed Supabase schemas.

### DBC-1 — Remote migration history

Obtain the remote migration history and compare it with the checked-in local migration filenames/timestamps. A matching timestamp list is useful but does not prove the live schema has not been modified outside migrations.

### DBC-2 — Actual live schema

With separately authorized, read-only database access, capture:
- table/view/materialized-view definitions;
- columns, data types, nullability, defaults and generated columns;
- primary/foreign/unique/check constraints;
- indexes;
- triggers;
- RLS enabled/forced state;
- policies and role targets;
- schema/table/sequence/function grants;
- function signatures, bodies, owners, language, volatility, security mode and search_path;
- extensions and relevant Postgres version.

Do not expose row data, secrets, auth tokens or personal learner records in the architecture report.

### DBC-3 — Effective privilege proof

For each table and function, test effective permissions for:
- `anon`;
- `authenticated`;
- `service_role`;
- application owner/admin role where applicable.

Grants and RLS are separate controls: table privileges decide whether an operation is permitted at all, while RLS policies determine which rows are visible or mutable. A policy review without grants is incomplete.

### DBC-4 — Behavior and concurrency proof

Use disposable local PostgreSQL or an isolated test project to verify:
- cross-user reads/writes are denied;
- a user can access only their own rows;
- admin operations require trusted server-side role claims;
- service-only RPCs cannot be called by anon/authenticated;
- duplicate assessment submission is atomic;
- rate-limit counters are concurrency-safe;
- expired voice-job cleanup does not affect active rows;
- FK cascades and legacy NULL behavior match the contract.

No production write, migration, schema change or data mutation is authorized by this research.

## 5. Table-to-API contract matrix

The table names below are source-derived from `api/index.py` and `app/page.tsx`. The schema fields and policies remain to be confirmed from SQL and the live catalog.

| Table | Source usage | Required owner boundary | Required database evidence |
|---|---|---|---|
| `student_profiles` | Browser reads/inserts; API reads own profile; admin overview reads all | `user_id = auth.uid()` for browser/student access; admin server path only | PK/unique user_id, FK to auth.users, RLS SELECT/INSERT/UPDATE, grants |
| `learning_sessions` | API creates, reads and completes sessions | `student_id = auth.uid()` for user paths | PK, student FK, status constraint, RLS CRUD, indexes on student_id/started_at |
| `skill_mastery` | API reads mastery; assessment RPC likely updates | user-scoped reads and constrained server/RPC writes | unique student+subject+skill key, score bounds, write path and RLS |
| `error_patterns` | API reads weaknesses; assessment flow may write | user-scoped reads and trusted writes | user ownership, error-code constraints, update semantics, RLS |
| `learning_recommendations` | API reads pending recommendations | user-scoped reads; trusted generation/update path | status/type constraints, ownership, expiry/index strategy, RLS |
| `activity_events` | User JWT inserts lesson/assessment events; admin service reads | user insert must bind `user_id` to auth.uid(); admin aggregate read only | RLS INSERT/SELECT, grants, immutable event policy, indexes/retention |
| `assessment_questions` | Service role creates/reuses/submits; API returns only question/options | private to backend; never expose correct option/explanation directly | student/session FK, expiry/submitted constraints, indexes, no anon/authenticated access |
| `voice_generation_jobs` | Service role creates/updates/prunes; owner-scoped polling | `user_id` immutable and poll filter bound to authenticated user | known owner FK/index migration, status constraints, expiry/index, service-only grants |

### Table-specific high-risk questions

**student_profiles**
- Does `user_id` have a unique/primary key and Auth FK?
- Does the insert policy require `WITH CHECK (auth.uid() = user_id)`?
- Can a student update only their own allowed profile columns?

**learning_sessions**
- Does the database independently enforce `student_id = auth.uid()` for all browser/JWT paths?
- Are status transitions constrained, or can a student set arbitrary status through direct API access?
- Is the `lesson_content` JSON payload size bounded?

**assessment_questions**
- Is `correct_option`, explanation, and diagnostic metadata unavailable to direct client roles?
- Is question reuse scoped to student, session, skill and expiry?
- Can two concurrent submissions both pass the API's pre-read check?

**voice_generation_jobs**
- Does the owner FK and index exist in the actual remote schema?
- Are browser roles denied direct SELECT/UPDATE?
- Are job status transitions restricted to the backend worker?
- Does the expiry cleanup delete only expired records?

## 6. RPC-to-SQL closure matrix

### 6.1 `consume_rate_limit`

Source caller:
- `_consume_rate_limit` invokes `/rest/v1/rpc/consume_rate_limit` with `p_bucket`, `p_window_seconds`, and `p_limit` using service-role credentials.

Required SQL evidence:
- exact function signature and return type;
- atomic concurrency-safe increment/insert behavior;
- fixed allowed window values and maximum counter limits;
- uniqueness/locking strategy for bucket+window;
- expiry/cleanup behavior;
- safe handling of negative, zero, extreme and malformed inputs;
- explicit EXECUTE grants only to the intended backend role;
- function owner, security mode and pinned search_path;
- proof that user-controlled HTTP input cannot choose arbitrary cross-user buckets.

The rate limiter must remain effective across concurrent serverless instances. A read-then-write counter without transactional locking/upsert is not sufficient.

### 6.2 `record_assessment_result`

Source caller:
- `submit_assessment` authenticates the caller;
- loads an assessment row filtered by question ID and authenticated student ID;
- rejects already-submitted and expired questions;
- computes correctness;
- invokes the RPC with question/student/session/subject/topic/skill/result/response-time fields using service-role credentials;
- then records an activity event using the user's JWT.

Required SQL evidence:
- exact function signature and return type;
- validates question ownership and session association again inside the transaction;
- atomically claims/marks the question submitted;
- rejects duplicate/concurrent submissions;
- validates score/response-time bounds and enum values;
- updates mastery/error/recommendation state transactionally;
- prevents caller-supplied student/session/subject/skill values from changing the question's stored identity;
- has explicit EXECUTE grants only to the intended backend role;
- has reviewed function owner, SECURITY INVOKER/DEFINER choice and pinned search_path;
- defines a safe and stable response payload.

**Race-condition gate:** the API's pre-read `submitted_at` check is not sufficient by itself. Two concurrent requests can both read an unsubmitted question before either RPC commits. The SQL function must enforce one-time submission atomically, or the API/database contract remains BLOCKED.

## 7. Service-role call-site authorization review

The API's service-role credential bypasses RLS. Every service-role path must therefore be treated as privileged code requiring explicit authentication/authorization and query scoping.

| Call site | Current source behavior | Required verification |
|---|---|---|
| `consume_rate_limit` | service-role RPC; bucket built by backend | function grants, atomicity, bucket construction and input bounds |
| `_prune_voice_jobs` | deletes all jobs whose expiry is before current time | cleanup predicate, index and retention policy |
| `_update_voice_job` | updates row by job UUID; rejects attempts to change user_id in values | job UUID must originate only from server-created task; status transition allowlist and owner immutability |
| `_get_voice_job` | filters by job UUID, authenticated user_id and unexpired time | cross-user negative tests and owner index |
| voice-job create | requires authenticated voice user; inserts generated UUID and user_id | create authorization and uniqueness |
| assessment question reads | service-role read filtered by authenticated student_id/session/question | no direct client exposure of answer fields |
| assessment question writes | service-role inserts rows bound to authenticated student/session | ownership fields derived only from verified session |
| `record_assessment_result` | service-role RPC after owner-filtered question lookup | transactional ownership recheck, one-time claim and grants |
| admin overview | checks trusted `app_metadata.role == admin`, then reads cross-user aggregates | admin claim provenance, no user-editable metadata, explicit route tests |

This table does not certify the live database policies. The SQL function and role grants must be inspected before approval.

## 8. Function security and PostgREST exposure requirements

For each public-schema RPC:
- determine whether the function is SECURITY INVOKER or SECURITY DEFINER;
- prefer invoker semantics when sufficient;
- if SECURITY DEFINER is necessary, pin `search_path` to an empty or explicitly safe value and schema-qualify every object reference;
- review owner privileges and whether the owner bypasses RLS;
- revoke default EXECUTE from PUBLIC/anon/authenticated where the function is backend-only;
- grant EXECUTE only to the minimum required role;
- test direct PostgREST RPC access for anon/authenticated/service_role;
- check that no helper function accidentally exposes learner data through a public RPC.

A function being called only by backend source code does not make it private. PostgREST can expose any function available to a role through EXECUTE privileges in exposed schemas.

## 9. Supabase CLI evidence workflow (future authorized audit only)

Supabase documentation distinguishes local migration files, remote migration history and actual schema state.

A future read-only audit may use:
1. `supabase migration list --remote` to compare local migration timestamps with the linked remote migration history;
2. a read-only database catalog query or `supabase db dump --remote` to capture the actual schema;
3. a separate schema-diff review to identify out-of-band remote changes;
4. local disposable Postgres tests to replay all checked-in migrations from an empty baseline.

Important cautions:
- `migration list` compares timestamps; it does not prove schema equivalence.
- `db pull` can create a migration file and update migration-history state; do not use it during a documentation-only audit without explicit authorization.
- `db push`, `migration repair`, `migration up` and schema-changing SQL are mutations and are out of scope.
- A remote schema dump must not include application row data, auth secrets or private learner records.
- The current workflow's manual migration test creates a synthetic pre-existing table; it is not equivalent to replaying every migration from an empty database.

## 10. Migration replay and baseline completeness

A complete migration test should start from an empty disposable PostgreSQL/Supabase-compatible environment and apply every checked-in migration in timestamp order.

Acceptance:
- every migration applies exactly once;
- replay is deterministic;
- schema objects match expected definitions;
- policies and grants are present;
- RPC signatures and bodies match source;
- a second reset/replay yields the same schema projection;
- migration ordering has no hidden dependency on dashboard-only objects;
- managed Supabase schemas are treated as prerequisites, not recreated by app migrations;
- external extensions and functions are explicitly declared.

If the repo intentionally relies on an externally provisioned baseline, that baseline must be represented as a versioned schema snapshot or a documented external dependency with owner approval.

## 11. Evidence status and gaps

| Evidence item | Current status |
|---|---|
| Pinned Git commit/tree | known and revalidated by commit search / Batch 316 |
| Recursive Git tree path inventory | NOT EXECUTED; connector has no tree action |
| Frontend/API/GlobalCore selected files | fetched and SHA-bound in Batch 317 |
| Full Supabase migration list | NOT VERIFIED |
| Actual remote migration history | NOT ACCESSED |
| Actual remote schema | NOT ACCESSED |
| RLS policies/grants | NOT VERIFIED |
| RPC definitions/ACLs | NOT VERIFIED |
| Full empty-database migration replay | NOT PERFORMED |
| Cross-user authorization tests at DB level | NOT PROVEN |
| Assessment duplicate-submission atomicity | NOT PROVEN |

## 12. Findings

- TREE001 — Git Trees REST API is the correct authoritative path/mode/blob inventory primitive for the pinned commit.
- TREE002 — recursive responses can be truncated; a truncated response cannot support COMPLETE and requires subtree traversal.
- TREE003 — current GitHub connector does not expose a tree/directory listing action; path guessing and failed directory fetches cannot close the source manifest.
- DB001 — migration timestamps, actual schema, RLS/grants and RPC security are distinct evidence layers.
- DB002 — current CI's voice migration test uses a synthetic baseline and does not replay a complete migration chain.
- DB003 — API uses two service-role RPCs; their SQL bodies and grants are not present in the fetched source evidence.
- DB004 — service-role calls bypass RLS and require explicit backend authorization, row scoping, RPC grants and function-level invariants.
- DB005 — assessment submit has a read-before-RPC duplicate check; the database function must provide atomic one-time submission to close the concurrency race.
- DB006 — `consume_rate_limit` must use atomic database operations to preserve cross-instance rate limiting.
- DB007 — RLS and grants must be tested separately for each exposed table and role.
- DB008 — no remote database query, migration, repair, push, SQL mutation or deployment action was performed.

## 13. External technical references

- GitHub REST Git Trees API: https://docs.github.com/en/rest/git/trees — recursive tree retrieval, entry modes, 100,000-entry/7 MB limit and truncated-response handling.
- GitHub REST Repository Contents API: https://docs.github.com/en/rest/repos/contents — directory listing is limited to 1,000 entries; recursive tree enumeration is the documented alternative.
- Supabase CLI reference: https://supabase.com/docs/reference/cli/introduction — migration list, db pull/dump and remote database commands.
- Supabase migration deployment guide: https://supabase.com/docs/guides/deployment/database-migrations — checked-in migration history and avoiding out-of-band schema changes.
- Supabase local migration guide: https://supabase.com/docs/guides/local-development/database-migrations — schema diff, migration replay and remote deployment workflow.
- Supabase RLS guide: https://supabase.com/docs/guides/database/postgres/row-level-security — auth.uid(), policies, grants and SECURITY DEFINER considerations.
- Supabase API key guide: https://supabase.com/docs/guides/getting-started/api-keys — publishable/secret key privilege model and service_role bypass of RLS.
- Supabase secure-data guide: https://supabase.com/docs/guides/database/secure-data — frontend publishable-key and RLS requirements.

## 14. Next batch

**Batch 319 — PR0 Database Threat Model, RLS Policy Matrix and RPC Transactional Invariant Review.**

- Formalize attacker capabilities and trust boundaries for anon, authenticated, service_role, admin and background worker.
- Define per-table CRUD policy matrix and row ownership invariants.
- Define transactional state machines for assessment questions and voice jobs.
- Specify race, replay, cross-user IDOR, RPC privilege and service-role misuse tests.
- Documentation-only; no database access, SQL, migrations, tests, source, workflow, merge or deployment changes.
