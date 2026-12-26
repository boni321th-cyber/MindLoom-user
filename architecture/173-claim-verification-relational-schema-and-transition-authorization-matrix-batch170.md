# Claim Verification Relational Schema & Transition Authorization Matrix

**Document ID:** MINDLOOM-ARCH-VERIFY-173  
**Research batch:** 170  
**Status:** IN_RESEARCH / DRAFT — relational extension and authorization design; no deployable SQL or migration  
**Source baseline:** main at 56bb17cee4f6416a10aa33e1bd8664a921ac86aa  
**Documentation branch:** docs/mindloom-architecture-plan  
**Parent documents:** 147–152, 169–172  
**Scope:** Reconcile claim-level verification and oracle lifecycle with the existing curriculum evidence registry, relational model, reviewer identity, RLS and database-test architecture. Define the minimum additive schema and guarded authorization transitions. No implementation.

## 1. Executive decision

The registry model already specified in documents 147–152 must remain the canonical source/rights/evidence authority. Do not create a second source registry, second generic review-event system, or a second RAG approval system.

Batch 170 adds only the missing layer needed for generated lesson claims and independent verification:

- a lesson-claim instance is distinct from a curriculum/source claim;
- evidence links connect a generated claim to exact existing evidence spans or canonical registry claims;
- oracle definitions are immutable and versioned;
- oracle validation runs prove that an oracle itself is fit for its declared scope;
- claim verification runs record the result of applying a specific oracle version to a specific claim/input/evidence snapshot;
- claim release decisions are immutable, policy-versioned and audience-specific;
- existing append-only review_events, reviewer_role_grants and projection_outbox remain the governance and projection backbone.

**Critical invariant:** no actor or service may set a claim to verified by directly writing a status field. Only the guarded transition operation may append the event and update the current-state projection after all authorization and evidence preconditions pass.

## 2. Reconciliation with documents 147–152

### 2.1 Reuse existing canonical entities

| Existing entity from docs 147–152 | Reuse in this design | Do not duplicate |
|---|---|---|
| blob_objects, source_assets, acquisition_events | Byte identity and acquisition provenance | No second upload/source table |
| edition_records, page_locators | Edition and exact page context | No lesson-local copy of edition authority |
| extraction_runs, evidence_spans | Parser/OCR version and exact source span | No new OCR truth status |
| claim_evidence, claim_evidence_links | Canonical MindLoom-authored curriculum/terminology/standards claims | Do not overload these rows with every generated lesson sentence |
| rights_records, rights_operations | Operation-specific source-use permission | No licensed=true shortcut on lesson claim |
| reviewer_role_grants, review_events | Human actor roles and append-only human decisions | No free-text reviewer identity as authorization |
| projection_outbox, retrieval_projection_versions | Transactional downstream projection and revocation | No direct dual-write from Postgres to SQLite/RAG |

The curriculum registry claim_evidence is a curated source-grounded assertion (for example, a terminology or curriculum claim). A generated lesson sentence is a **claim instance**: it may paraphrase, combine, qualify or apply one or more canonical claims. They need a separate identity and lifecycle to preserve exact lesson revision and learner-visible span.

### 2.2 Additive entity map

Existing canonical registry:
- source_assets / edition_records / page_locators;
- extraction_runs → evidence_spans;
- claim_evidence ← claim_evidence_links;
- rights_records / rights_operations;
- reviewer_role_grants → review_events.

New verification extension:
- lesson_revisions → lesson_claim_instances;
- lesson_claim_evidence_links → evidence_spans / claim_evidence;
- claim_verification_runs → oracle_versions and oracle_validation_runs;
- claim_release_decisions.

All accepted human state transitions reuse existing review_events. All eligible evidence/revocation changes reuse existing projection_outbox.

No generic polymorphic foreign key without referential integrity. Use explicit typed foreign keys or a reviewed supertype with subtype constraints.

## 3. Minimum additive relational schema

Names are proposals, not owner-approved SQL. Exact columns, enums, constraints, indexes and partitioning remain subject to migration review.

### 3.1 lesson_claim_instances

One row per exact factual or normative claim version emitted in a lesson revision.

Required fields:
- lesson_claim_id UUID primary key;
- lesson_id and immutable lesson_revision_id;
- step_id and stable claim_span_id / text offsets;
- subject_id (canonical registry subject);
- claim_type and risk_tier;
- exact claim_text, locale and normalization-profile version;
- structured scope: units, conditions, jurisdiction, population, effective time and assumptions;
- claim_version, content_sha256 and created_at;
- lifecycle_state as a projection only, not the verification verdict.

Constraints:
- unique exact claim version within lesson revision and stable span;
- edits create a new version and preserve previous text/hash;
- no generated text can write a verified state directly;
- claim extraction records model/prompt version as provenance, not authority.

### 3.2 lesson_claim_evidence_links

Many-to-many relation between a lesson claim and canonical source evidence.

Required fields:
- lesson_claim_id;
- one typed target: evidence_span_id or claim_evidence_id;
- relation: supports, contradicts, qualifies, defines or contextualizes;
- exact evidence content/hash snapshot or immutable evidence revision ID;
- source applicability decision ID and link-creation method/version;
- created timestamp and actor/service identity.

A check must require exactly one target type. Do not put arrays of evidence IDs in JSONB. Preserve contradicting and qualifying links; never discard them because one source has a higher retrieval rank.

### 3.3 verification_oracle_versions

One immutable row per oracle version.

Required fields:
- oracle_version_id, stable oracle_id and semantic version;
- supported subject IDs, capability IDs and claim types through relational association tables;
- method_kind, independence class A–E and written independence rationale;
- implementation/artifact digest and dependency fingerprint;
- input/output schema digests;
- declared domain bounds, assumptions, exclusions, units and conventions;
- tolerance policy (exact, absolute, relative, ULP or interval) with rationale;
- reference dataset/standard version and acquisition timestamp;
- test-suite digest, accountable owner and independent approver;
- status: candidate, validated, suspended or retired;
- created/reviewed/expiry timestamps.

Oracle versions are immutable after activation. Corrections create a new version; suspension and retirement are append-only events. A version may be used only for claims inside its declared scope.

### 3.4 oracle_validation_runs

Tests the oracle's own readiness independently of a learner claim.

Fields:
- run ID and exact oracle version;
- test-suite digest and execution environment/dependency fingerprint;
- expected/actual output digests and comparison policy;
- independent reviewer/attestation where required;
- pass/fail/inconclusive, diagnostics and run timestamp.

A registry entry is not executable/eligible merely because it exists. It must have a current successful validation run for its declared scope. Oracle validation does not verify every future claim.

### 3.5 claim_verification_runs

One immutable execution record per claim/oracle application.

Fields:
- run ID, lesson claim ID/version/hash;
- oracle version ID and oracle validation run ID;
- exact input snapshot digest and bounded reproducible input reference;
- evidence snapshot digest and referenced evidence IDs;
- runtime, dependency fingerprint, seed and relevant environment;
- tolerance/units/conventions used;
- result: passed, failed, inconclusive, timed_out, invalid_scope or stale_reference;
- structured failure/warning codes, timestamps and execution actor.

Store minimum data necessary for reproducibility. Sensitive learner inputs must be minimized and protected; do not duplicate full learner records into the verification log. A run must fail closed if its claim hash or evidence snapshot changes before release.

### 3.6 claim_release_decisions

Immutable release receipt for a specific lesson revision and audience.

Fields:
- decision ID, lesson claim ID/version/hash;
- audience/use case;
- policy version/digest and risk tier;
- decision: blocked, qualified_release, release or human_review_required;
- required and satisfied verification modes;
- evidence, oracle-run and review-event snapshot references;
- reason codes, limitations and expiry/recheck time;
- actor/service identity and timestamp.

A later source revocation, oracle suspension, law/standard update, claim edit or rights change creates a new decision and invalidates the old receipt for future release. Preserve the old decision for audit.

### 3.7 Relationship to existing review_events

Reuse the existing append-only review_events design for human review and guarded state transitions. Extend the reviewed typed-target design to include lesson_claim_instances and verification_oracle_versions only after exact FK design is approved.

Automated oracle runs are not human review events. Keep them in claim_verification_runs; a review event may reference the run when a human accepts, disputes or supersedes its result.

## 4. State projections and transition contract

Keep the independent dimensions from Batch 169. A compact current-state projection may cache them for reads, but it must be derivable from immutable events and current source/oracle status.

### 4.1 Permitted transition families

| Transition | Required authority | Preconditions | Forbidden shortcut |
|---|---|---|---|
| Create candidate claim | Lesson-generation service | Authenticated request context, immutable lesson revision, claim text/hash and extraction provenance | AI directly writes an approved/verified claim |
| Normalize/classify | Bounded policy service; subject policy owner for disputed mapping | Preserve original, normalization/profile version, claim type/scope/risk reason | Unicode normalization silently alters meaning or negation |
| Link evidence | Retrieval/proposal service may propose; policy service accepts eligible links | Evidence exists, exact hash/locator, tenant/subject/rights applicability | Similarity score alone makes evidence adequate |
| Validate oracle version | Oracle maintainer + independent technical approver | Artifact/dependency digest, scope, test suite, passing validation run, independence review | Oracle author self-approves high-risk oracle |
| Execute oracle | Restricted worker/service identity | Validated oracle version, claim/input/evidence snapshot, resource budget and scope | Worker receives reviewer role or rights-promotion permission |
| Record verification result | Oracle execution service, append-only | Exact run identity, input/output digest and reproducible result | Service chooses its own policy exception |
| Human adjudication | Active subject/domain reviewer role | Role grant scope, independence from author/source custodian, expected version and rationale | Caller-supplied reviewer name/UUID |
| Rights decision | Rights reviewer role; dual approval where required | Exact source/edition/version, permitted operation, territory/term and evidence | Subject SME or system admin grants rights |
| Release decision | Deterministic release-policy service | Current evidence, oracle, rights, claim and review snapshots; risk policy satisfied | Model self-critique or document approval releases claim |
| Suspend/revoke/withdraw | Authorized governance/rights actor or emergency policy | Reason, affected dependencies, event and revocation outbox | Delete history or silently overwrite current state |

### 4.2 Transaction protocol

For each human adjudication or state-changing operation:

1. Authenticate request and derive actor from verified JWT or verified service identity.
2. Resolve active reviewer_role_grants for the exact operation, subject and source scope.
3. Load the target projection FOR UPDATE; verify expected version and current state.
4. Validate claim/evidence/oracle/source hashes and current rights/applicability state.
5. Enforce separation of duties and distinct-person requirements.
6. Validate all required previous events and verification runs.
7. Insert immutable review_events record with actor, exercised role, decision, reason, hashes, idempotency key and supersession reference.
8. Update the current-state projection and increment its version.
9. Insert any required projection_outbox event in the same transaction.
10. Commit one transition receipt; any failed guard rolls back the event, state and outbox together.

Use optimistic expected-version checks and row-level locking for the target aggregate. A unique constraint on aggregate ID + resulting version prevents two successful transitions from the same prior version. Retry serialization failures only with the exact same idempotency key and payload digest.

PostgreSQL documents row locks and Serializable isolation as tools for concurrent consistency, but neither removes the need for explicit state/version invariants and tested retry handling. See [PostgreSQL transaction isolation](https://www.postgresql.org/docs/current/transaction-iso.html).

### 4.3 Idempotency and replay rules

- Unique idempotency key scoped to actor + operation + aggregate.
- Same key + same payload digest returns the original receipt.
- Same key + different payload digest is rejected.
- Old expected version returns conflict; it never silently replays onto a newer state.
- A stale source hash, oracle version, rights record or claim hash cannot reinstate eligibility.
- Revocation has priority over delayed projection UPSERT events; consumers compare aggregate versions, not arrival order.
- Duplicate outbox deliveries are expected and must be idempotent.
- Audit events are never deleted to roll back; compensating events supersede them.

## 5. Reviewer identity and least-privilege matrix

Existing document 151 leaves the actual identity architecture unresolved. This batch does not select user-JWT RPC versus server-authorized service RPC; both must satisfy the same invariants.

| Actor / service | May propose | May verify/adjudicate | May grant rights | May release |
|---|---:|---:|---:|---:|
| Learner | Submit source/flag issue | No | No | No |
| AI/LLM | Candidate claim/evidence links only | No | No | No |
| Parser/OCR worker | Extraction run only | No | No | No |
| Retrieval/index worker | Projection only | No | No | No |
| Oracle execution worker | Verification run only | No human adjudication | No | No |
| Source custodian | Source acquisition metadata | Not final semantic review of own source | No | No |
| Subject SME | Subject-scope evidence/claim review | Yes, within active grant | No | Only if separate release role is explicitly granted |
| Bilingual/terminology reviewer | Language/semantic adjudication | Yes, within scope | No | No |
| Rights reviewer | Rights evidence | Rights decisions only | Yes, within scope and dual-control rules | No |
| Oracle maintainer | Oracle proposal and test artifacts | Cannot self-approve high-risk oracle | No | No |
| Independent oracle approver | Oracle readiness review | Yes, oracle-specific only | No | No |
| Release-policy service | No source edits | No human review | No | Deterministic policy decision only |
| Registry administrator | Suspend/disable/revoke access | No bypass of required review | No self-grant | No manual override to release |
| service_role | Server-only DB access | Not a human identity | Only through separately authorized server path | Cannot itself stand in for a reviewer |

Supabase RLS uses auth.uid() from the JWT; it is null when the request lacks a user subject. Never accept an arbitrary actor ID or caller-supplied reviewer string as identity. Supabase recommends SECURITY INVOKER by default; any required SECURITY DEFINER function must use a safe empty/fixed search path, schema-qualified references and narrowly revoked/granted EXECUTE privileges. References: [Supabase RLS](https://supabase.com/docs/guides/database/postgres/row-level-security), [Supabase database functions](https://supabase.com/docs/guides/database/functions).

**Unresolved design choice:**
- User-JWT RPC best preserves auth.uid() at the database boundary but requires carefully designed grants/private-table access.
- Server-authorized service RPC is compatible with the existing API's trusted-server pattern but makes the API process, token validation and actor-to-role assertion part of the security boundary.
- Neither is approved until the live project, API trust boundary and database function ownership/ACLs are inspected.

## 6. RLS, grants and append-only requirements

1. Registry tables live in a non-public schema unless a reviewed Data API exposure is required.
2. Revoke default privileges from PUBLIC and anon; grant only the operations required by each API/RPC path.
3. RLS must be enabled on every tenant/user-scoped table; RLS alone is not enough if direct table privileges are broad.
4. Human review writes occur only through the guarded transition function; no direct INSERT/UPDATE/DELETE on review_events by browser roles.
5. No UPDATE/DELETE grant on immutable oracle versions, verification runs or release decisions; corrections append new versions/events.
6. A service-role path must repeat actor, grant, scope, separation-of-duties and expected-version checks inside the trusted server/database boundary because service_role bypasses RLS.
7. Any SECURITY DEFINER function must have fixed empty search_path, fully qualified names, explicit owner and EXECUTE ACL, plus direct anon/authenticated/non-reviewer/reviewer/service-role tests.
8. Foreign-key columns used by RLS and reverse invalidation need indexes; use least-privilege SELECT policies and avoid broad policies that accidentally permit list/download or cross-tenant access.
9. Do not expose reviewer role grants, confidential rights evidence, learner private source text or internal oracle artifacts through public views.
10. Current live schema, grants, RLS and function ACLs remain UNKNOWN until read-only project inspection; repository migrations are not proof of live state.

## 7. Transactional projection and revocation

The canonical registry and claim-verification tables remain authoritative. RAG/FTS/vector indexes are derived projections.

- Only eligible evidence spans with current rights and scope may be projected.
- A source/rights/claim revocation writes a REVOKE event to the existing projection_outbox in the same database transaction.
- Projection consumers process at least once and compare entity/version digests; older UPSERT events cannot resurrect a revoked record.
- Every projection record stores canonical evidence ID, source/edition version, content digest, policy version and projection version.
- Claim release receipts reference the exact evidence and oracle snapshots. A change in any referenced state triggers re-evaluation and new release decision.
- Outbox lag or failed revocation blocks new release from stale projection content; alerting and measurable revocation SLO are mandatory.
- SQLite local RAG remains a non-authoritative retrieval adapter until a durable, tenant-safe projection contract is proven.

This reuses the transactional outbox and RAG projection design from document 150; it does not add a second outbox.

## 8. Database test and acceptance architecture

Extend the four layers in document 152; do not replace them with Python-only tests.

### 8.1 Schema/contract tests
- all additive tables, FKs, typed target checks, unique constraints and indexes;
- immutable oracle version and append-only run/release/event behavior;
- all status values and legal transition function signatures;
- no public-schema exposure or unintended default grants.

### 8.2 Security tests
- anon, authenticated learner, expired/revoked reviewer, wrong-subject reviewer, source custodian, SME, bilingual reviewer, rights reviewer, oracle maintainer, independent approver, admin and service_role;
- arbitrary actor UUID/name cannot impersonate a reviewer;
- actor cannot self-grant, self-approve, satisfy two-person rules using two roles, or approve their own source/claim/oracle when separation is required;
- service_role bypasses RLS in the expected way but still cannot bypass the guarded transition invariants.

### 8.3 State/concurrency tests
- valid and invalid transition matrix for every state dimension;
- stale entity version, same idempotency key/same payload, same key/different payload;
- two concurrent reviewers against one expected version: exactly one accepted transition;
- rights revocation races with release/projection UPSERT;
- source hash changes invalidate dependent evidence and claim release;
- oracle suspension or dependency fingerprint change invalidates future use;
- out-of-order and duplicate outbox deliveries cannot resurrect old state;
- failed transaction leaves no event, projection state or outbox fragment committed.

### 8.4 End-to-end claim release tests
- claim text/hash → evidence links → oracle runs → review events → release receipt → API serialization → lesson/board rendering;
- edited lesson claim gets a new claim version and cannot reuse stale receipt;
- citations remain attached to the exact text span through voice/board segmentation;
- missing oracle, conflicting evidence, stale source, revoked rights and storage outage produce the declared risk-tier outcome;
- all 25 subjects have policy-profile coverage; each capability requires its own oracle tests.

Supabase documents pgTAP under supabase/tests and local execution via supabase test db. The current repository audit found no committed pgTAP suite. Use local database tests first and inspect the CLI target before any remote execution; remote testing is a separate action and is not authorized here. References: [Supabase database testing](https://supabase.com/docs/guides/database/testing), [Supabase CLI test db](https://supabase.com/docs/reference/cli/supabase-test).

## 9. Migration dependency order and release gates

Do not write SQL until owner-approved entity names and live-project inspection exist. If approved later, the migration sequence should be:

1. M0 — Baseline/preflight: export schema/ACL/RLS/function-owner inventory; compare live state to migrations; record Postgres version and Supabase project identity.
2. M1 — Additive claim tables: lesson revision/claim instance and typed evidence links; no state promotion functions.
3. M2 — Oracle registry: immutable oracle versions, dependency edges, validation runs and reviewer grants.
4. M3 — Verification runs: append-only run records and evidence/input digests.
5. M4 — Transition function: guarded expected-version, identity, role, scope, independence and idempotency checks; append-only event.
6. M5 — Release receipt: audience/policy-versioned release decision; no UI integration yet.
7. M6 — Projection outbox extension: only after authoritative state and revocation tests pass.
8. M7 — pgTAP/security/concurrency tests: run against local Supabase/Postgres with test users and actual JWT role context.
9. M8 — Shadow mode: write candidate claims and oracle runs without affecting learner output; compare against human adjudication.
10. M9 — Controlled rollout: only after independent review, privacy/rights review, rollback plan and explicit production authorization.

Each migration must be additive and reversible where possible. Rollback must never delete append-only audit history; disable new transitions and rebuild projections from canonical state instead.

## 10. Open decisions

| Decision | Status | Evidence needed |
|---|---|---|
| Reuse/extend exact claim_evidence vs new lesson claim table naming | OPEN | Owner review of distinction between curated curriculum claim and generated claim instance |
| Generic ReviewEvent typed target strategy | OPEN | Choose registry supertype vs explicit typed FKs; prove database referential integrity |
| User-JWT RPC vs server-authorized service RPC | OPEN | Live Supabase/API trust boundary, role model and function ACL audit |
| Oracle artifact execution sandbox | OPEN | Worker/runtime feasibility, CPU/RAM/network isolation and cost |
| Claim granularity and voice/board spans | OPEN | Actual Bangla/English lessons, tables, equations, diagrams and accessibility |
| Oracle approver role and independence policy | OPEN | Named accountable owners and distinct-person governance |
| Event retention/export | OPEN | Privacy, audit, deletion, legal and storage policy |
| Remote pgTAP execution | NOT AUTHORIZED | Explicit approval and target verification required |

## 11. Final status

**IN_RESEARCH / DRAFT.** Batch 170 reconciles the claim/oracle layer with existing registry documents 147–152 and reuses their source entities, reviewer grants, append-only events and transactional outbox. It adds a minimal relational extension for generated lesson claims and oracle runs without turning RAG into the source of truth.

No application code, SQL migration, test, dependency, database, account, bucket, policy, merge or deployment changed.

**Next:** Batch 171 — source-level compatibility and impact map for the proposed claim/oracle schema against lesson JSON contracts, voice/board segmentation, persistence limits and current API response shape. This remains documentation-only until the owner approves a concrete implementation batch.
