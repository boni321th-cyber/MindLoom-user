# Supplemental Appendix — Learning Session Schema, RLS & Idempotency Migration Audit

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** Session Schema and RLS Compatibility  
**Document ID:** MINDLOOM-SESSION-RLS-APPENDIX  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — repository migration audit; live database introspection not available  
**Parent documents:** 00–46, especially canonical contract baseline 40 and owner approval brief 42  
**Repository:** boni321th-cyber/MindLoom-user  
**Branch:** docs/mindloom-architecture-plan  
**Scope:** exact session/event grants and policies present in repository migrations, schema gaps, idempotency column/index requirements and PostgREST response projection compatibility.  
**Change type:** Documentation only. No migration, database, API, policy, test or deployment changed.

---

## 0. Executive findings

1. The repository migrations do not contain the original CREATE TABLE definitions for learning_sessions or activity_events. The complete live column list and all baseline constraints cannot be reconstructed from the committed migrations alone.
2. The RLS hardening migration grants authenticated SELECT on learning_sessions and INSERT on selected learning_sessions columns; it also grants UPDATE on status/completed_at.
3. That migration creates learning_sessions INSERT and UPDATE policies scoped to auth.uid() = student_id. It does not create a SELECT policy in the inspected migration. A pre-existing live policy may exist, but it is not established by the repository migration history.
4. The lesson_content migration adds a JSONB object check and a pg_column_size ceiling of 262,144 bytes, then grants authenticated INSERT on lesson_content.
5. The activity_events migration grants authenticated INSERT on user_id/event_type/subject/resource_key/metadata and creates an INSERT policy scoped to auth.uid() = user_id. It does not grant authenticated SELECT in the inspected hardening migration.
6. The session insert uses return=representation with no select projection, so if permitted it can return the full row, including lesson_content.
7. No request_id/idempotency column or unique index is present in the inspected migrations.
8. An idempotency migration must update column-level INSERT grants; adding a column alone is insufficient.
9. The smallest likely design is a nullable UUID request_id plus a unique partial index on (student_id, request_id), with a request fingerprint to detect reuse of the same key for a different payload. This remains conditional on live schema/RLS inspection.
10. Do not create a migration until the live Supabase schema, policies, grants and PostgREST version are captured.

---

## 1. Repository migration inventory

Inspected:
- 20261216041131_mindloom_rls_access_hardening.sql;
- 20261216041230_mindloom_admin_foreign_key_indexes.sql;
- 20261216043000_mindloom_general_subject_sessions.sql;
- 20261216043500_mindloom_persist_lesson_content.sql;
- 20261216050000_mindloom_assessment_mastery_pipeline.sql.

The migration inventory does not include the original CREATE TABLE statements for learning_sessions or activity_events. Therefore this document distinguishes repository-confirmed grants/policies from live-schema facts that remain unknown.

---

## 2. learning_sessions access confirmed by migration

The RLS hardening migration performs:
- REVOKE ALL PRIVILEGES ON ALL TABLES IN SCHEMA public FROM anon, authenticated;
- GRANT SELECT ON learning_sessions TO authenticated;
- GRANT INSERT on student_id, subject, topic_key, topic_title, level, status;
- GRANT UPDATE on status, completed_at;
- creates INSERT policy with auth.uid() = student_id;
- creates UPDATE policy with auth.uid() = student_id in USING and WITH CHECK.

The lesson_content migration then:
- adds lesson_content jsonb NOT NULL DEFAULT {};
- checks jsonb_typeof(lesson_content) = object;
- checks pg_column_size(lesson_content) <= 262144;
- grants authenticated INSERT on lesson_content.

### 2.1 Unknown from repository migrations

- complete column list and defaults;
- exact primary/foreign keys;
- all unique constraints and indexes;
- whether RLS is enabled in the base schema;
- SELECT policy definition;
- whether SELECT is restricted to owner rows;
- exact PostgREST schema cache state;
- existing triggers/defaults;
- current live migration application state.

The API's own-session read endpoints suggest that a working SELECT path exists in the deployed project, but the corresponding policy is not present in the inspected repository migration set. Do not assume its exact predicate.

---

## 3. activity_events access confirmed by migration

The hardening migration:
- grants authenticated INSERT on user_id, event_type, subject, resource_key and metadata;
- creates INSERT policy with auth.uid() = user_id;
- does not grant authenticated SELECT in that migration;
- does not create an event idempotency key or unique event constraint in the inspected migration set.

The current lesson_started event is telemetry after the session insert. It should remain best-effort unless a product requirement explicitly makes it transactional.

No authenticated SELECT is needed for the current return=minimal activity event insert.

---

## 4. Idempotency migration requirements

### 4.1 Candidate columns

Add only after live schema review and owner approval:
- request_id: server-generated correlation ID, not the idempotency key;
- idempotency_key: optional bounded client token, exact type/TTL pending approval;
- request_fingerprint: stable digest of canonical request/schema versions.

Nullable fields preserve compatibility with existing rows and legacy clients.

### 4.2 Candidate unique index

If permanent deduplication is approved, create a unique partial index over the approved scope columns plus idempotency_key, with predicate idempotency_key IS NOT NULL. If a finite TTL is required, do not assume a simple unique index provides expiry; design a cleanup/claim table or another explicit expiration mechanism. PostgreSQL unique indexes allow multiple NULL values, preserving legacy rows.

### 4.3 Fingerprint behavior

Server computes a stable request fingerprint from canonical request fields and relevant schema/prompt versions. It must not store raw secrets or access tokens.

On retry:
- same approved idempotency scope + idempotency_key + same fingerprint → return the existing session;
- same approved idempotency scope + idempotency_key + different fingerprint → conflict, do not overwrite;
- different idempotency scope + same idempotency_key → independent key space.

Do not include transient provider/model diagnostics in the fingerprint.

### 4.4 Column-level grants

Because the hardening migration uses column-level INSERT grants, the migration must explicitly grant INSERT on idempotency_key and request_fingerprint to authenticated if these columns are written with the user token. request_id generation/storage must follow the approved server-side trust boundary.

If a fingerprint is computed server-side but inserted using the user token, its column grant is still required.

Do not grant authenticated UPDATE on lesson_content or request_fingerprint merely to make an upsert convenient. Prefer INSERT ... ON CONFLICT DO NOTHING followed by an owner-scoped SELECT, or a carefully reviewed RPC.

---

## 5. Narrow session response

Current API:
- POST /rest/v1/learning_sessions;
- Prefer: return=representation;
- no select query parameter.

Candidate:
- POST /rest/v1/learning_sessions?select=id,started_at,status;
- Prefer: return=representation.

This should return only the fields required by the frontend and avoid echoing lesson_content.

Before adopting:
- verify PostgREST supports the selected projection for insert representation in the deployed version;
- verify authenticated SELECT privilege/RLS permits the returned fields;
- test the actual response shape in a staging project;
- do not use service_role to bypass owner RLS merely to return a session ID.

If a narrow representation cannot be used safely, use a reviewed RPC that returns a minimal record while respecting the user's identity.

---

## 6. RPC vs PostgREST upsert

### Option A — PostgREST insert with conflict-ignore

Advantages:
- smaller migration;
- uses existing table/RLS;
- no new database function.

Risks:
- duplicate conflict may return no representation;
- a second owner-scoped SELECT may be needed;
- conflict/fingerprint mismatch needs explicit handling.

### Option B — SECURITY INVOKER RPC

A database function can:
1. insert session with ON CONFLICT DO NOTHING;
2. select the matching owner row;
3. compare request fingerprint;
4. return minimal session metadata;
5. commit atomically.

Advantages:
- deterministic idempotent behavior in one transaction;
- can return a narrow shape;
- can make duplicate handling explicit.

Risks:
- function EXECUTE grants and RLS behavior need careful review;
- schema/function privileges add complexity;
- function must use a safe search_path and SECURITY INVOKER;
- do not use SECURITY DEFINER unless separately justified and audited.

Recommendation: prefer PostgREST insert-ignore plus owner-scoped select if it can be made correct and simple. Use SECURITY INVOKER RPC only if the response/idempotency semantics cannot be implemented safely with the existing API.

---

## 7. activity_events idempotency

Do not add an event unique key for the first slice unless telemetry duplication has a concrete consequence.

Initial policy:
- session persistence is idempotent;
- activity event is best-effort;
- event failure is logged and does not fail lesson delivery;
- a duplicate lesson_started event is tolerated.

If future analytics requires exactly-once events, introduce an event_id/outbox design with a separate review. Do not make this a prerequisite for a correct lesson.

---

## 8. Required live Supabase pre-migration evidence

Before any SQL change, capture from the connected project:
- columns and types for learning_sessions;
- primary/foreign keys;
- all unique constraints and indexes;
- RLS enabled state;
- all policies on learning_sessions;
- grants for authenticated/service_role;
- columns/types/constraints for activity_events;
- all activity_events policies and grants;
- PostgREST version/schema cache status;
- whether all repository migrations have been applied.

If live introspection cannot be performed, request the schema/policy export. Do not guess.

---

## 9. Required migration tests

- existing legacy session inserts still work without request_id;
- authenticated user cannot insert another user's student_id;
- authenticated user cannot read another user's session;
- same request_id/same fingerprint returns same session;
- same request_id/different fingerprint returns conflict;
- different request_id creates new session;
- request_id NULL rows do not conflict;
- only required insert columns are granted;
- no unintended UPDATE/DELETE privileges are added;
- return projection excludes lesson_content;
- activity event failure does not roll back session or fail lesson delivery;
- guest route does not write a learning_sessions row;
- JSONB lesson_content cap remains enforced;
- RLS and grant behavior is verified using an actual authenticated user token, not service_role.

---

## 10. Conclusions and next batch

The repository proves column-level grants and INSERT/UPDATE policies, but not the complete base schema or SELECT policy. A safe idempotency migration cannot be finalized from the repository alone.

**Next batch:** prepare a live-schema evidence checklist/query pack for an authorized Supabase owner to run, and audit the API's response projection requirements. Then finalize a minimal migration proposal with rollback. No database or code change until the live evidence is available and the owner approves.

**Current conclusion:** a nullable request_id plus a unique partial index is the likely minimal idempotency mechanism, but it depends on live schema/RLS facts. The current PostgREST return=representation should be narrowed so the full lesson_content is not echoed to the client.


## 11. Canonical baseline alignment

Document 40 is the canonical contract baseline:
- request_id is server-generated correlation/evidence identity;
- idempotency_key is a separate optional client token;
- scope, TTL and duplicate-response semantics require owner approval;
- QuantityEvidence uses start_codepoint/end_codepoint;
- display_state and persistence_state use the canonical enums in document 40.

This document is a supplemental repository migration/RLS audit only. It does not define the canonical API contract and does not authorize a migration. The original file number 38 is retained by the canonical schema document. This file is a supplemental appendix and does not create a new numbered batch.
