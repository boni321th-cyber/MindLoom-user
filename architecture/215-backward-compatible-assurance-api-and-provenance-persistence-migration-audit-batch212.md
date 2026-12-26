# Backward-Compatible Assurance API and Provenance Persistence Migration Audit

**Document ID:** MINDLOOM-ARCH-ASSURANCE-215  
**Research batch:** 212  
**Status:** IN_RESEARCH / DRAFT — migration research and response contract proposal; no database or API changes  
**Source baseline:** main HEAD 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443

## 1. Executive finding

The existing lesson response already contains route, plan and engine_execution, but the frontend ignores most of this metadata. The AI lesson normalizer intentionally returns a small lesson object and does not accept model-authored top-level provenance as authoritative. This is good: provenance must be server-authored.

A backward-compatible additive response contract can preserve existing clients while adding a server-generated assurance object. Persistence should store the assurance/evidence manifest separately from lesson_content, with a bounded JSONB column and explicit RLS/column grants.

A second major issue emerged from the committed migration chain: subject constraints on learning_sessions and assessment-related tables still enumerate only 13 subject engines plus general. The API's subject allowlist and persistence code include all 25 canonical subjects. If these migrations represent the deployed database schema, 12 new subject engines will be rejected during authenticated session persistence and assessment writes.

This is a repository migration-chain finding. The actual live Supabase schema must be inspected before any migration; no live database state was read or changed.

## 2. Current response and normalization

The successful _create_lesson response includes ok, route, plan, engine_execution, lesson, engine_architecture, and optional session/saved fields for authenticated users.

AIEngine._normalize validates title and steps, normalizes say/draw/sequence, optionally retains step kind/source, and returns only title and steps. It does not trust arbitrary model-authored top-level assurance metadata. Provenance must be assembled from trusted server receipts.

AIEngine adds _source_supported, _grounded and _model internally. _source_supported reflects only whether the separate local-note reference exists; _grounded is always false. These are not a complete evidence/verification model and must not be promoted into a public verified status.

The assessment endpoint reads lesson_content from the persisted session and generates five questions using only that lesson JSON. It does not load original route, engine_execution, citations or assurance metadata. Assessment may therefore be generated from a lesson that was ungrounded or had a failed tool unless an assurance gate is added.

## 3. Recommended additive response contract v2

Preserve legacy fields and add a server-generated versioned envelope:

~~~json
{
  "ok": true,
  "response_schema_version": "2.0.0",
  "route": {},
  "plan": {},
  "engine_execution": {},
  "lesson": {"title": "...", "steps": []},
  "assurance": {
    "content_status": "generated",
    "verification_status": "not_assessed",
    "release_status": "needs_review",
    "evidence_status": "no_approved_evidence",
    "subject_id": "mathematics",
    "capability_refs": [],
    "warnings": [],
    "citations": [],
    "verification_receipts": [],
    "policy_version": "..."
  },
  "session": null,
  "saved": false
}
~~~

Rules:
- assurance fields are produced by trusted API/orchestrator code;
- model output cannot set content_status, verification_status, release_status, evidence_status, citations or receipts;
- preserve legacy fields during rollout;
- response_schema_version identifies the additive contract;
- old clients may ignore unknown fields;
- new clients treat unknown/missing assurance as unverified, never verified;
- verified status is forbidden unless an actual independent receipt exists and passes.

Suggested enums:
- content_status: generated, source_supported, computed, mixed, ungrounded;
- verification_status: not_assessed, structural_only, independent_check, authoritative_review;
- release_status: ready_with_checks, needs_review, blocked;
- evidence_status: approved_evidence_found, no_approved_evidence, not_required, unavailable.

## 4. Provenance manifest

Persist a compact server-generated manifest, not full raw RAG results.

Fields:
- provenance_schema_version;
- canonical subject ID;
- canonical capability refs and versions;
- plan manifest/contract/schema digests;
- execution status and release decision;
- source passage IDs and document SHA-256 digests;
- source title and locator (bounded);
- review status/reviewer identity reference/review time;
- oracle ID/version, algorithm/config and tolerance;
- input/output digests;
- warning and assumption codes;
- created_at and policy version.

Do not persist bearer tokens, API keys, provider secrets, full retrieved page bodies unless retention policy requires them, or model-generated citations that do not match server-side evidence IDs.

Citations returned to UI must resolve against the persisted manifest. If source content is deleted or inaccessible, preserve a non-sensitive tombstone/digest and show source unavailable rather than fabricate a link.

## 5. Database migration findings

### 5.1 Existing lesson_content migration
supabase/migrations/20261216043500_mindloom_persist_lesson_content.sql:
- adds learning_sessions.lesson_content JSONB NOT NULL DEFAULT {};
- requires JSON object;
- caps pg_column_size(lesson_content) at 262,144 bytes;
- grants authenticated INSERT on lesson_content.

### 5.2 Existing subject constraints
supabase/migrations/20261216043000_mindloom_general_subject_sessions.sql sets learning_sessions_subject_check to:
mathematics, physics, chemistry, biology, geography, ict, statistics, economics, bangla, english, electronics, astronomy, music, general.

supabase/migrations/20261216050000_mindloom_assessment_mastery_pipeline.sql sets the same 13-engine-plus-general subject set for assessment_attempts, skill_mastery, error_patterns and learning_recommendations.

supabase/migrations/20261216050500_mindloom_adaptive_recommendations.sql sets the same list for assessment_questions.

The other migration files inspected do not modify these subject constraints. No later committed migration in current main expands these constraints to all 25 subject engines.

### 5.3 Missing 12 subjects
Absent from those constraints:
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
- arts_design;
- history.

The API LessonRequest pattern accepts all 25. _create_lesson's subject_value allowlist also includes all 25 and attempts to persist the selected canonical subject. Therefore, if the committed migrations represent the deployed schema, authenticated lesson persistence for these 12 subjects will violate learning_sessions_subject_check. Assessment generation/submission/mastery updates may also encounter matching constraints.

This is a migration-chain incompatibility, not a confirmed live database incident. Inspect actual Supabase constraints and migration history before writing a repair migration.

### 5.4 Proposed migration
After verifying live schema:
1. add a migration replacing subject constraints on learning_sessions, assessment_questions, assessment_attempts, skill_mastery, error_patterns and learning_recommendations with the approved canonical 25 + general list;
2. add lesson_provenance JSONB NOT NULL DEFAULT {} with object-type and bounded-size check (recommend an independently measured 64 KiB initial cap);
3. grant authenticated INSERT on lesson_provenance only if API writes through the user JWT path; preserve RLS ownership checks;
4. retain service-role access only for server-side administrative/assessment operations;
5. add schema_version inside the JSON object;
6. add GIN indexes only if queries actually filter provenance keys; do not add by default;
7. backfill existing rows as unknown/unavailable, never infer past assurance;
8. test rollback and old-client behavior.

Do not add separate columns for every assurance enum unless a proven query/reporting requirement exists. A bounded JSONB manifest is a lighter initial design; frequently queried status can be promoted later.

## 6. RLS and write-path constraints

Current RLS migration restricts learning_sessions insert to the authenticated user's own student_id and update to own rows. Column grants are explicit. Adding a provenance column requires a deliberate grant decision; adding a column does not automatically grant authenticated insert rights.

The API currently inserts using the student's JWT, not the service-role key, for learning_sessions. Preserve user ownership and RLS. Do not move lesson persistence to service_role merely to bypass column grants or constraints.

For provenance:
- validate manifest server-side before insert;
- cap serialized bytes before database write;
- ensure citations belong to the same subject/session;
- reject unknown capability refs and malformed digests;
- prevent learner-supplied reviewer identity or assurance status;
- ensure service-role paths do not expose other students' data.

## 7. Assessment assurance gate

Before /api/assessment/generate reads lesson_content:
- load lesson_provenance;
- require an allowed content_status and release_status;
- do not create assessments testing unsupported factual claims;
- if lesson is ungrounded, either block factual assessment or generate only from self-contained verified calculations/logic under a separate policy;
- persist assessment question source provenance and contract version;
- include source lesson ID and assurance version in assessment rows or a linked manifest.

The assessment prompt labels lesson content as source data, never instructions, but does not currently enforce lesson assurance status.

## 8. Backward-compatible rollout

P0 — read-only live schema inspection:
- inspect actual table constraints, columns, RLS and grants;
- compare with repository migration chain;
- record deployed migration version and schema diff;
- do not apply changes.

P1 — additive response:
- add server-generated assurance while preserving old fields;
- update TypeScript response types;
- UI defaults unknown/missing status to unverified;
- test old-client behavior.

P2 — provenance persistence:
- apply additive migration only after live-schema reconciliation and approval;
- insert compact provenance manifest with lesson content;
- test owner-only read/write and size limits.

P3 — assessment integration:
- make assessment generation consume lesson assurance;
- test ungrounded/no-evidence lessons and legacy sessions.

P4 — cleanup:
- remove legacy ambiguous internal flags only after clients migrate;
- retain historical lesson records as unknown when old evidence cannot be reconstructed.

## 9. Acceptance tests

1. All 25 canonical subjects pass API request validation.
2. All 25 can be persisted to learning_sessions under updated schema.
3. All 25 can flow through assessment subject constraints where assessment is enabled.
4. RLS blocks a user from inserting provenance for another student's session.
5. Authenticated user can insert only a valid bounded provenance object.
6. Guest lesson remains non-persistent.
7. Legacy client accepts additive response fields.
8. New client treats absent assurance as unverified.
9. Model cannot inject a verified status or citation ID.
10. Provenance size cap rejects oversized manifests before DB write.
11. Legacy sessions backfill to unknown, not fabricated source_supported.
12. Assessment generation refuses or downgrades ungrounded lessons according to policy.
13. API response, persisted manifest and UI status agree.
14. Database rollback restores prior constraints/columns without losing lesson_content.

No database query, migration, API change or test was run in this research batch.

## 10. Status and next work

**Status remains IN_RESEARCH / DRAFT.** No source, test, API, database, migration, merge or deployment changed.

**Next:** Batch 213 — inspect live-vs-repository migration governance and define a read-only verification checklist, then perform a final completeness audit across 25 subjects, 108 subject declarations, 3 shared tools, API, database, UI, voice, evidence and test layers.
