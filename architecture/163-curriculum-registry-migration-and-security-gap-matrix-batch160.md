# 163 — Curriculum Registry Schema, Migration & Security Gap Matrix (Batch 160)

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 160 — registry schema/security acceptance versus current database audit  
**Document ID:** MINDLOOM-REGISTRY-MIGRATION-GAP-163  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — repository migration comparison; live database unverified  
**Audited source:** main at 56bb17cee4f6416a10aa33e1bd8664a921ac86aa  
**Design sources:** architecture documents 147–153  
**Research date:** 2026-12-25  
**Change type:** Documentation only. No SQL, Supabase connection, database, pgTAP, RLS, Storage, migration, merge or deployment changed.

---

## 0. Executive decision

The registry design in documents 147–153 is substantially more mature than the current implementation, but it remains a design-only architecture.

Current repository facts:
- main has ten committed Supabase migration files;
- none creates curriculum registry entities;
- none creates source rights, edition/page evidence, claim evidence, term/unit alias review, reviewer role grants, append-only registry review events or registry projection outbox;
- no registry-specific pgTAP tests or supabase/tests directory were found;
- no ALTER DEFAULT PRIVILEGES statement exists in the migration set;
- the current RAG SQLite database is not a Supabase registry and has no tenant/owner boundary;
- the current lesson API has no registry source acquisition/review endpoints or mandatory claim-release gate;
- live Supabase schema, grants, RLS, default ACL, function ACL/search_path and Storage policies remain uninspected.

**Decision:** do not write or apply registry SQL yet. The correct next step is a read-only live project inventory and migration reconciliation, followed by a disposable local database security test suite. Production DDL remains blocked until owner approval.

---

## 1. Current migration inventory

The current main migration directory contains ten files:

1. 20261216041131_mindloom_rls_access_hardening.sql
2. 20261216041230_mindloom_admin_foreign_key_indexes.sql
3. 20261216043000_mindloom_general_subject_sessions.sql
4. 20261216043500_mindloom_persist_lesson_content.sql
5. 20261216050000_mindloom_assessment_mastery_pipeline.sql
6. 20261216050500_mindloom_adaptive_recommendations.sql
7. 20261220000000_mindloom_api_rate_limits.sql
8. 20261222052619_mindloom_voice_generation_jobs.sql
9. 20261222090000_restore_private_api_rate_limit_rpc.sql
10. 20261223160045_mindloom_voice_job_ownership.sql

The older security audit documents 151–152 refer to nine migrations because they predate the voice-job ownership migration. Their nine-migration count is a historical snapshot, not the current main count.

### 1.1 Registry objects not present in current migrations

No migration creates the proposed:
- source_asset;
- edition_record;
- page_locator;
- evidence_span;
- claim_evidence;
- term_entry;
- unit_definition;
- unit_alias;
- rights_record;
- reviewer_role_grant;
- review_event;
- source_acquisition_receipt;
- extraction_artifact;
- registry_transition_receipt;
- projection_outbox;
- RAG projection version/receipt.

No registry-specific state-transition functions, role grants, RLS policies, indexes, triggers, or append-only event protections were found.

This is a repository statement only. The live Supabase project may contain out-of-band objects; that must be inspected rather than inferred.

---

## 2. Design-to-implementation gap matrix

| Design requirement (147–153) | Current repository evidence | Gap / status |
|---|---|---|
| Immutable SourceAsset identity | No registry table | NOT IMPLEMENTED |
| EditionRecord and publication status | No registry table | NOT IMPLEMENTED |
| PageLocator and original page hash | PDF extractor returns page numbers; no registry relation | PARTIAL EXTRACTION ONLY |
| EvidenceSpan | RAG chunks and local text chunks exist, but no canonical source-bound span | NOT IMPLEMENTED |
| ClaimEvidence | Lexical auditor produces transient results; no persisted claim registry | NOT IMPLEMENTED |
| TermEntry bilingual semantic record | No canonical registry table | NOT IMPLEMENTED |
| UnitDefinition/UnitAlias adjudication | Unit aliases exist in engine logic/docs; no reviewed registry | NOT IMPLEMENTED |
| RightsRecord action-specific permissions | NCTB rights research only; no rights table | NOT IMPLEMENTED |
| Reviewer role grants | No registry role-grant table | NOT IMPLEMENTED |
| Append-only ReviewEvent | RAG SQLite stores reviewer string/rationale on chunks; no immutable event stream | NOT IMPLEMENTED |
| Guarded state transitions | Local methods update review status; no authoritative Postgres transition service | NOT IMPLEMENTED |
| Source acquisition receipts/SSRF controls | No registry acquisition service/API | NOT IMPLEMENTED |
| Extraction/OCR artifacts | PDF callback seam and local ingestion exist; no versioned artifact table | PARTIAL PRIMITIVES |
| Transactional outbox | No registry outbox | NOT IMPLEMENTED |
| RAG projection/reconciliation | SQLite retrieval exists; no Postgres-to-RAG projection worker | NOT IMPLEMENTED |
| Tenant separation | SQLite RAG tables have no owner/tenant ID | NOT IMPLEMENTED FOR PRIVATE UPLOADS |
| Live default ACL inspection | No connector result | UNKNOWN |
| pgTAP/role impersonation tests | No committed suite | NOT IMPLEMENTED |

---

## 3. Migration security review

### 3.1 Existing hardening migration is point-in-time

The initial RLS hardening migration revokes/grants privileges on objects that exist when it runs. It does not automatically establish default privileges for future tables/functions.

No ALTER DEFAULT PRIVILEGES statement exists in the ten current migrations.

Later migrations explicitly revoke access on newly created objects. This is a safer pattern, but registry security cannot rely only on that historical migration.

### 3.2 Required migration preflight

Before creating any registry object, inspect the live project for:
- current project reference/environment;
- Postgres version;
- applied migration versions;
- tables, columns, constraints and indexes;
- table/schema grants;
- RLS enabled/forced state;
- all policies, roles, commands and USING/WITH CHECK expressions;
- functions, owner, language, volatility, SECURITY INVOKER/DEFINER, search_path and EXECUTE ACL;
- pg_default_acl for relevant object-creating roles/schemas;
- exposed schemas and Data API configuration;
- Storage buckets, visibility, object policies and grants;
- extensions and extension versions;
- out-of-band objects not represented by repository migrations.

A migration preflight must compare the live state to all ten repository migrations and report:
- missing applied migrations;
- extra live objects;
- changed columns/constraints;
- changed grants/policies/functions;
- unexpected default privileges;
- extension/version differences.

Do not automatically apply missing migrations during this audit.

### 3.3 Grants and RLS are separate

For each table:
- explicitly revoke table privileges from PUBLIC, anon and authenticated first;
- grant only required operations to the intended role;
- enable and test RLS separately;
- verify schema USAGE separately;
- inspect view/function exposure separately.

A passing RLS test does not prove the caller has no table grants. A denied table grant does not prove an exposed SECURITY DEFINER function is safe.

### 3.4 SECURITY DEFINER and actor identity

Prefer SECURITY INVOKER by default.

If a registry transition function genuinely requires SECURITY DEFINER:
- SET search_path = '';
- fully qualify every table/function reference;
- revoke EXECUTE from PUBLIC, anon and authenticated;
- grant EXECUTE only to the intended principal;
- derive the human actor from a verified auth context such as auth.uid(), not a request-body reviewer_id;
- check reviewer_role_grants, scope, expiry and separation of duties inside the transition;
- lock entity version and validate current state before transition;
- append ReviewEvent and update the projection/outbox atomically;
- include explicit anon/authenticated/reviewer/service_role tests.

Service_role bypasses RLS. It is a server credential, not a human reviewer identity. If the server calls a service-role function, the server must authenticate the human and pass a verifiable, narrowly scoped actor assertion that the database validates; it must not trust arbitrary client fields.

---

## 4. Proposed minimum relational model

The architecture's entities should remain separate. A source file, edition, page, evidence span, claim, term, unit, rights record and review event are not one document row with status flags.

Minimum ownership boundaries:

| Entity family | Primary responsibility | Mutable state? |
|---|---|---|
| SourceAsset / EditionRecord | Immutable source identity and exact publication version | Identity immutable; status changes via event |
| PageLocator / EvidenceSpan | Stable page and fragment provenance | Append new extraction revisions; never overwrite source bytes |
| ExtractionArtifact | OCR/parser/model version and raw/normalized output | Immutable per attempt |
| ClaimEvidence | Claim-to-source span relationship and verification state | State changes only through guarded event |
| TermEntry / UnitDefinition / UnitAlias | Canonical concept, language variant and unit semantics | Reviewed versioned records |
| RightsRecord | Action-specific legal/permission state | Versioned, revocable and auditable |
| ReviewerRoleGrant | Actor, role, scope, validity and revocation | Admin-controlled, auditable |
| ReviewEvent | Append-only human decision and rationale | INSERT only |
| TransitionReceipt | Previous/new state, actor, policy version, entity version | Append-only |
| ProjectionOutbox | Durable event for RAG/search projections | Retryable/idempotent delivery |

The RAG index must be a projection of approved registry evidence, not the authority for source rights or review state.

---

## 5. Reviewer identity and separation of duties

The design requires distinct identities for:
- Physics subject-matter reviewer;
- Bangla language reviewer;
- metrology/unit reviewer;
- rights/legal reviewer;
- source custodian/acquisition worker;
- OCR/extraction worker.

Required invariants:
- Physics and Bangla reviewers are distinct identities where bilingual semantic adjudication is required;
- rights reviewer is independent of the source/term author;
- no reviewer can grant themselves a role;
- expired/revoked grants cannot approve;
- historical role at event time is retained;
- reviewers submit events, not direct state overwrites;
- service_role cannot be represented as a human reviewer;
- LLM/OCR accounts have no reviewer role and cannot promote state.

The current RAG SQLite review method does not meet this boundary. It remains a local primitive and must not be exposed as the registry review API.

---

## 6. pgTAP and database test gate

Python tests cannot prove Postgres grants, RLS, function EXECUTE ACL, default ACL, Storage object policies or transaction concurrency.

Before registry migration, the disposable local Supabase/Postgres test suite must include:

1. registry schema/constraint/index tests;
2. table/schema grant tests;
3. pg_default_acl tests for future objects;
4. anon/learner/reviewer/service_role RLS tests;
5. function owner/security mode/search_path/EXECUTE tests;
6. reviewer role separation and expiry tests;
7. state-machine legal/illegal transition tests;
8. stale entity-version and concurrent reviewer race tests;
9. append-only ReviewEvent update/delete denial;
10. duplicate idempotency key tests;
11. source hash and page locator tampering tests;
12. rights revocation and release-block tests;
13. transactional outbox atomicity and duplicate delivery tests;
14. RAG projection idempotency and rebuild tests;
15. Storage private-bucket and cross-user object tests;
16. migration upgrade/rollback tests from a representative existing schema.

Run these against a disposable local database first. Do not run remote Supabase database tests against production without explicit approval and exact target confirmation.

---

## 7. RAG projection and consistency

The architecture correctly treats RAG as a retrieval projection:
- registry Postgres is the source of truth;
- only rights-eligible, reviewer-approved evidence is projected;
- projection events carry source/evidence revision and policy version;
- projection is idempotent;
- rights revocation/withdrawal invalidates future retrieval;
- reconciliation can rebuild the projection from canonical records.

Because SQLite is not in the same transaction as Supabase Postgres, use a transactional outbox:
- registry transition and outbox insert occur in one Postgres transaction;
- projection worker consumes outbox events;
- worker is idempotent by aggregate/version;
- failed projection is retried;
- stale projection is detectable;
- revocation events have priority;
- RAG retrieval rechecks current rights/release state where needed.

Do not store a second authoritative copy of rights or reviewer approval in SQLite.

---

## 8. Current implementation/deployment constraints

- Render Free blueprint has no persistent disk and no background worker.
- The default RAG SQLite path is local/ephemeral in that blueprint unless an external durable path is configured.
- The connected Render workspace did not show a MindLoom-linked service; actual deployment remains unknown.
- No Supabase connection was available for live catalog/grant/RLS/default ACL inspection.
- No pgTAP suite exists in the current repository.
- No curriculum registry migration has been authored.
- No registry migration should be drafted until live state and owner approvals are available.

---

## 9. Required next sequence

1. Obtain the live Supabase connection and perform read-only project/schema/grant/RLS/function/default-ACL/Storage inspection.
2. Reconcile live objects against the ten current migrations.
3. Resolve source rights, reviewer identity, role separation and tenant boundaries.
4. Freeze a machine-readable schema/state-transition contract.
5. Create pgTAP tests in a disposable local database.
6. Review migration/rollback/outbox design.
7. Obtain explicit owner approval for an additive migration PR.
8. Only then author migrations and API adapters.
9. Keep registry integration shadow-only until claim release and revocation tests pass.

No SQL mutation or remote test is part of this research.

---

## 10. Evidence status

| Item | Status |
|---|---|
| Current migration files | 10 enumerated |
| Registry entities in current migrations | NONE FOUND |
| Registry API endpoints | NONE FOUND |
| ALTER DEFAULT PRIVILEGES | NOT FOUND |
| Registry pgTAP suite | NOT FOUND |
| Existing RLS hardening | PRESENT, point-in-time |
| Later object-level grants | PRESENT on selected later migrations |
| Existing SECURITY DEFINER registry function | NONE |
| Current RAG SQLite tenant boundary | NONE |
| Reviewer identity model | NOT IMPLEMENTED |
| Live Supabase schema | NOT INSPECTED |
| Live grants/RLS/default ACL/function ACL | NOT INSPECTED |
| Live Storage policy | NOT INSPECTED |
| Owner approval for registry migration | NOT GRANTED in reviewed design package |

**Final status: IN_RESEARCH / DRAFT.** The registry's schema/security/test architecture is documented, but no migration is ready to apply. Live Supabase inspection and explicit owner approval remain mandatory gates.
