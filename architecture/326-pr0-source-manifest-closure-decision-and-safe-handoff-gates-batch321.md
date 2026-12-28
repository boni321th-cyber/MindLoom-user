# PR0 Source Manifest Closure Decision, Database Evidence Blockers and Safe Handoff Criteria — Batch 321

**Document ID:** MINDLOOM-ARCH-326  
**Research batch:** 321  
**Status:** IN_RESEARCH / DRAFT — closure decision and handoff gates; no implementation authorized  
**Repository:** boni321th-cyber/MindLoom-user  
**Pinned application baseline:** main 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Pinned tree:** 60c7a46e0a10fffacf5b85f347ea25ff51f5c875  
**Parent:** Documents 268, 320–325

---

## 1. Executive decision

The PR0 source manifest and database evidence are **not ready to be declared complete**.

The available evidence supports a reliable partial baseline:
- 41/41 historical critical source/test files were re-fetched and matched their earlier blob SHAs in Batch 316.
- 20 supplementary runtime/test/toolchain/deployment files were fetched and SHA-bound in Batch 316.
- Batch 317 directly fetched additional frontend, Supabase client, browser audio, API, package, workflow, deployment and migration files.
- The latest main commit lookup still resolves to the pinned commit.
- Frontend subject selection is missing 11 of the 25 canonical GlobalCore subjects.
- Eight Supabase table names and two RPC names are referenced by source, but the complete SQL definitions, RLS policies, grants and function ACLs have not been inspected.
- The one directly identified migration is additive and its CI test uses a synthetic baseline, not a complete empty-database replay.

The remaining blockers are not cosmetic documentation gaps. They prevent a truthful claim that every relevant source path, migration, database contract and security boundary has been inventoried.

**Decision:** keep the source manifest PARTIAL, keep database evidence UNVERIFIED, keep D-01–D-14 PENDING, and keep PR0 implementation NOT AUTHORIZED.

## 2. Evidence streams must remain separate

Do not compress every result into a single "architecture complete" status.

| Evidence stream | What it proves | Current state |
|---|---|---|
| Git source manifest | Exact commit/tree/path/mode/blob coverage | PARTIAL |
| Static extractor grammar | Known source syntax and bounded resolution rules | DRAFT / specified |
| Frontend/API contract | Browser request/response and subject compatibility | PARTIAL; one subject-picker gap confirmed |
| Checked-in SQL migrations | Versioned database change history in Git | PARTIAL / not enumerated |
| Remote migration history | Which migration versions the live database records as applied | NOT ACCESSED |
| Actual database schema | Tables, columns, constraints, indexes and triggers | NOT ACCESSED |
| Database authorization | RLS, policies, grants, function ACLs and effective privileges | NOT VERIFIED |
| RPC transaction behavior | Atomicity, ownership checks, concurrency and replay safety | NOT VERIFIED |
| External deployment settings | Actual Vercel/Render configuration and auto-deploy state | NOT VERIFIED |
| Owner approval | Explicit authorization of decisions and implementation | PENDING |

A complete Git manifest does not prove the live database matches it. A successful migration test does not prove all live policies are correct. A complete API route list does not prove browser-to-database end-to-end correctness.

## 3. Canonical manifest assembly rules

### 3.1 Do not add historical counts arithmetically

Known evidence:
- Batch 263/316 critical set: 41 paths (25 subject engines + 7 shared/global/router/validator/API + 9 core tests).
- Batch 316 supplementary set: 20 paths.
- Batch 317 additional directly fetched set: 22 paths in its evidence table.

These are overlapping sets. They must not be reported as 83 distinct files.

The canonical manifest must be built by:
1. collecting every path from the historical 41-file map;
2. collecting every path from the 20-file supplementary map;
3. collecting every path fetched in Batch 317;
4. obtaining the complete pinned Git tree;
5. normalizing paths and deduplicating by exact path;
6. comparing each observed blob SHA to the tree entry SHA;
7. adding file mode, object type, size and role;
8. recording one or more extractor/compatibility consumers;
9. marking scope as REQUIRED, OPTIONAL, EXTERNAL_DEPENDENCY or EXCLUDED_WITH_APPROVAL;
10. calculating the final unique count only after deduplication.

### 3.2 Path roles

Each source path receives one or more explicit roles:
- CORE_ENGINE_DECLARATION;
- GLOBAL_ROUTING_AND_REGISTRY;
- API_SCHEMA_AND_AUTH;
- FRONTEND_SUBJECT_AND_LESSON_CONTRACT;
- AUDIO_AND_BROWSER_RUNTIME;
- DATABASE_MIGRATION;
- DATABASE_TEST;
- TOOLCHAIN_AND_LOCKFILE;
- CI_TRUST;
- DEPLOYMENT_MANIFEST;
- DOCUMENTATION_DECISION;
- EXTERNAL_SCHEMA_REFERENCE;
- NON_RUNTIME_ASSET.

A path may be required for compatibility evidence but not parsed by EX01–EX18. Do not feed every repository file into one generic extractor.

### 3.3 Scope exclusions

An exclusion is valid only when it records:
- exact path or path pattern;
- reason;
- evidence showing why it cannot affect the PR0 claim;
- owner/reviewer approval;
- expiry or re-review trigger if the architecture changes.

No path may be excluded solely because it was not returned by code search.

## 4. Source-manifest completion states

### COMPLETE

Only when all are true:
- exact commit and tree SHA are pinned;
- recursive tree enumeration is complete and non-truncated, or every subtree is separately traversed;
- every tree entry is accounted for by path, mode, object type and SHA;
- every required blob is fetched and hash-verified;
- every path has a role and extractor/compatibility dependency mapping;
- every external dependency is explicitly recorded;
- every exclusion has an approved rationale;
- no unknown source-like path remains;
- source-set digest is deterministic and reproducible.

### PARTIAL

Use when:
- tree enumeration is unavailable or truncated;
- known paths are fetched but directory/path-set coverage is incomplete;
- migration or test filenames remain unknown;
- a file is inaccessible due to permissions;
- an external schema dependency is identified but not evidenced;
- any required source path is unverified.

### FAILED

Use when:
- a fetched blob SHA differs from the pinned tree;
- duplicate normalized paths conflict;
- tree traversal silently drops a subtree;
- an invalid file mode/type is accepted;
- a required source path is replaced by a guessed path;
- a stale blob is reused under a new commit;
- a source-set digest cannot be reproduced.

A source manifest must never be upgraded from PARTIAL to COMPLETE because "all known files" were fetched. Complete means all paths in the pinned tree were accounted for.

## 5. Database evidence completion states

### COMPLETE

Only when:
- all checked-in migrations and declarative schemas are enumerated;
- remote migration history is compared;
- actual live schema is captured with read-only evidence;
- all application tables, views, functions, triggers and extensions are mapped;
- every learner table has RLS state, policies and effective grants recorded;
- every public RPC has exact signature, body, owner, security mode, search_path and EXECUTE ACL;
- service-role call sites map to authorization and row-scoping evidence;
- full migration replay from an empty disposable baseline succeeds;
- synthetic cross-user and concurrency tests pass;
- no undocumented dashboard-only schema object remains.

### PARTIAL

Use when migration source is incomplete, live schema is unavailable, RLS/ACLs are not verified, RPC bodies are missing, or any security test is not run.

### FAILED

Use when cross-user data access succeeds unexpectedly, an unauthorized RPC executes, assessment submission applies twice, rate-limit counters exceed configured limits, service-only data is directly exposed, or migration replay produces a conflicting schema.

## 6. Consolidated gate matrix

| Gate | Required evidence | Current status | Blocks |
|---|---|---|---|
| G0 — pinned tree | exact recursive tree, no truncation, all subtrees accounted | BLOCKED: connector has no tree action | source manifest COMPLETE |
| G1 — path classification | all paths assigned roles and scope | PARTIAL: selected files only | source manifest COMPLETE |
| G2 — blob integrity | every required path SHA matches tree | PARTIAL: 41 historical + 20 supplement + selected Batch 317 files verified | source manifest COMPLETE |
| G3 — migration inventory | all SQL/declarative schema paths and ordering | BLOCKED: only one migration path identified from workflow | database source COMPLETE |
| G4 — remote migration history | remote/local migration list reconciliation | NOT ACCESSED | database evidence COMPLETE |
| G5 — live schema | read-only catalog snapshot | NOT ACCESSED | database evidence COMPLETE |
| G6 — RLS and grants | table policies, role grants, effective privileges | NOT VERIFIED | database security approval |
| G7 — RPC contract | function bodies, ACL, security mode, search_path | NOT VERIFIED | database security approval |
| G8 — transactional safety | assessment/rate-limit/voice concurrency tests | NOT RUN | RPC assurance |
| G9 — frontend/API parity | browser subjects and API contracts | PARTIAL; 11 canonical subjects missing from picker | frontend contract closure |
| G10 — package reproducibility | complete tree confirms lockfile state | PARTIAL; six common lockfile paths probed, no full-tree confirmation | reproducible build claim |
| G11 — CI/deployment trust | all workflows and actual hosting settings | PARTIAL; manifests fetched, external dashboards unverified | CI/deployment approval |
| G12 — owner decisions | D-01–D-14 and explicit scope approval | PENDING | architecture freeze |
| G13 — implementation authorization | exact base commit and allowed path list | NOT AUTHORIZED | all code/test changes |

## 7. Confirmed frontend compatibility blocker

The current frontend subject picker exposes 14 of 25 canonical GlobalCore engine subjects and the global choices `general` and `science`.

The 11 canonical IDs not currently selectable are:
- computer_science;
- business_management;
- accounting_finance;
- psychology;
- sociology_anthropology;
- political_science;
- philosophy_ethics;
- law;
- engineering;
- health_sports_science;
- arts_design.

The FastAPI schema separately accepts all 25 canonical IDs plus general/science. GlobalCore contains the 25 engine factory keys and classifies general/science as global-AI subjects.

This is a verified UI selection gap. It should be resolved through an owner-approved frontend/API contract package after the manifest and architecture decisions are frozen. It must not be silently "fixed" inside the PR0 static inventory tool.

## 8. Confirmed database assurance blockers

Eight table names and two RPC names are referenced by current source. The following evidence is still absent:
- complete SQL definition of all learner tables;
- schema/constraint/index definitions for sessions, profiles, mastery, errors, recommendations and activity;
- full assessment_questions definition and answer-field access policy;
- full voice_generation_jobs baseline schema and current RLS/grants;
- SQL bodies for consume_rate_limit and record_assessment_result;
- function owners, security mode, search_path and EXECUTE ACLs;
- remote migration history and schema diff;
- full migration replay from an empty database;
- two-user and concurrent RPC tests.

The voice-job owner migration is one additive migration. Its CI test creates a synthetic pre-existing table, so it does not close these gaps.

## 9. Safe next-action order

1. **Repository tree:** obtain the exact pinned Git tree through a GitHub action/client that supports the Git Trees API or a verified local checkout at the pinned commit.
2. **Manifest merge:** merge 41 + 20 + Batch 317 evidence by normalized path; compute the unique path count only after deduplication.
3. **Migration source:** enumerate every SQL migration and schema file; map API table/RPC references to exact definitions.
4. **Remote database approval:** obtain a read-only access method from the project owner/administrator; do not use service-role credentials.
5. **Catalog snapshot:** execute only the approved read-only queries in Batch 320; redact all sensitive data.
6. **Security tests:** build a disposable local Supabase/Postgres environment and run the synthetic RLS/RPC test matrix.
7. **Frontend contract review:** document a single canonical subject source and generate/verify frontend/backend mappings only after owner decision.
8. **Lockfile and deployment:** confirm root lockfile/path set and all workflow/deployment files from the complete tree.
9. **Owner review:** review findings, unknowns, exclusions and proposed architecture changes.
10. **Separate authorization:** request exact implementation scope only after all required research and owner decisions are reconciled.

No step above is automatically authorized by the words "allow" or "next" when it requires source, database, CI, merge or deployment mutation. The current permission remains documentation-only research.

## 10. PR0 go/no-go decision

<badge color="warning">NO-GO — research closure not reached</badge>

PR0 implementation must not start because:
- the exact source path set is not enumerated;
- frontend/migration/SQL scope is incomplete;
- remote database schema and RLS are not evidenced;
- RPC atomicity/security is unknown;
- D-01–D-14 remain pending;
- architecture freeze is not approved;
- exact implementation path allowlist is not authorized.

This does not invalidate the existing 41-file and 20-file source evidence. It limits the claim to what was actually fetched and verified.

## 11. Current status

- Main source commit: 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443.
- Main tree: 60c7a46e0a10fffacf5b85f347ea25ff51f5c875.
- Historical critical files: 41/41 hash matches.
- Supplementary files: 20 additional paths fetched and SHA-bound.
- Batch 317 frontend/deployment/migration evidence: selected paths fetched and SHA-bound.
- Unique full-tree manifest count: NOT CALCULATED; deduplication awaits tree.
- Source manifest: PARTIAL.
- Database schema/RLS/RPC evidence: UNVERIFIED.
- Frontend/API subject parity: PARTIAL; 11 canonical subjects not selectable.
- D-01–D-14: PENDING.
- Architecture freeze: NOT APPROVED.
- PR0 implementation: NOT AUTHORIZED.
- No source, tests, database, migrations, dependencies, workflows, merge or deployment changes.

## 12. External technical references

- GitHub Git Trees API: https://docs.github.com/en/rest/git/trees
- Supabase migration deployment: https://supabase.com/docs/guides/deployment/database-migrations
- Supabase database testing: https://supabase.com/docs/guides/database/testing
- Supabase RLS: https://supabase.com/docs/guides/database/postgres/row-level-security
- PostgreSQL 17 system catalogs: https://www.postgresql.org/docs/17/catalogs.html

## 13. Next batch

**Batch 322 — PR0 Source Manifest Handoff Packet and Owner Decision Dependency Map.**

- Prepare one concise but complete owner-facing packet containing source status, database blockers, frontend subject mismatch, CI/deployment limitations and exact approvals required.
- Map each D-01–D-14 decision to affected PR0 evidence/implementation gates.
- Define which decisions may be explicitly deferred for a static-only inventory and which are mandatory before any later runtime work.
- Specify the minimum information required from the owner to authorize a read-only tree/database evidence acquisition.
- Documentation-only; no source, database, tests, workflow, merge or deployment changes.
