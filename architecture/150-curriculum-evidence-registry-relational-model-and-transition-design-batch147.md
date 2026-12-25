# 150 — Curriculum Evidence Registry Relational Model, Review Transactions & Migration Dependency Graph (Batch 147)

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 147 — normalized registry schema and transactional promotion design  
**Document ID:** MINDLOOM-CURRICULUM-REGISTRY-RELATIONAL-DESIGN-150  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — logical relational model; no SQL migration authored or run  
**Parent documents:** 147, 148, 149, 04, 05, 07  
**Change type:** Documentation only. No application code, SQL migration, database, tests, dependencies, merge or deployment changed.

---

## 0. Executive decision

Document 147 defines the canonical evidence entities; document 148 defines the threat model; document 149 shows why the current RAG schema cannot be the authority. This batch turns those requirements into a normalized relational design and an atomic review/promotion protocol.

Five design decisions:

1. **Separate byte identity from source identity.** A SHA-256 identifies acquired bytes, not a publisher, edition or source relationship. Add a content-addressed BlobObject record and let one blob be referenced by one or more immutable SourceAsset/source-registration records.
2. **Keep authoritative metadata in Postgres; keep source bytes in private object storage.** Do not store large PDFs/page images in JSONB or lesson tables.
3. **Use typed foreign keys and join tables.** Avoid JSON arrays of foreign IDs for source claims, evidence links, review events and operation permissions.
4. **ReviewEvent is append-only; current status is a projection.** A single guarded transaction checks actor, role, prior version, source/page hashes and required independent reviews before updating a current-state projection.
5. **RAG is a derived projection only.** It must be rebuilt/revoked from canonical eligibility, never treated as the registry.

No table names or field set in this document are owner-approved. It is a design baseline for independent database/security review, not deployable SQL.

---

## 1. Relational entity map

### 1.1 Proposed table families

| Family | Proposed tables | Purpose |
|---|---|---|
| Byte/source identity | blob_objects, source_assets, acquisition_events | exact bytes, origin, redirect/acquisition provenance |
| Publication identity | edition_records, edition_evidence_links | exact title/imprint/language/year and evidence |
| Page/transcription | page_locators, extraction_runs, evidence_spans | page hashes, parser/OCR versions, exact offsets |
| Claims/terms | claim_evidence, claim_evidence_links, term_entries, term_claim_links | MindLoom paraphrase and source-grounded bilingual concept |
| Units | unit_definitions, unit_aliases, alias_collision_sets, unit_claim_links | exact rational units, locale/script aliases and collision review |
| Rights | rightsholder_entities, rights_records, rights_operations, rights_evidence_links | operation-specific legal permissions |
| Human governance | reviewer_role_grants, review_events, review_event_evidence_links | actor roles, append-only review decisions |
| Projection | projection_outbox, retrieval_projection_versions | transactional downstream index updates/revocations |

### 1.2 Relationship overview

- One BlobObject can be referenced by multiple SourceAssets if the exact bytes are identical.
- One SourceAsset can have one or more EditionRecords only where the source file legitimately contains or evidences those editions; do not infer this from file name.
- One EditionRecord has many PageLocators.
- One PageLocator has many ExtractionRuns and EvidenceSpans.
- One ClaimEvidence may cite multiple EvidenceSpans through ClaimEvidenceLinks.
- One TermEntry may be supported/corroborated by multiple ClaimEvidence records.
- One UnitDefinition has many UnitAliases; each alias has its own state and locale/script collision context.
- One RightsRecord targets an exact SourceAsset/EditionRecord/BlobObject revision and has multiple allowed operation rows.
- One entity can have many ReviewEvents; a ReviewEvent is bound to one exact entity revision and one exact evidence snapshot.
- One registry transition may create one or more projection_outbox events in the same database transaction.

---

## 2. Primary-key and immutable identity policy

### 2.1 Stable IDs

Use UUID primary keys for registry entities and events, generated server-side. Do not derive entity IDs from file names, URL strings, user-provided IDs or LLM output.

Recommended key types:
- source_id, edition_id, page_locator_id, extraction_run_id, span_id, claim_id, term_id, unit_id, alias_id, rights_record_id, review_event_id, reviewer_role_grant_id: UUID;
- SHA-256: fixed 32-byte binary or normalized 64-character lowercase hex at API boundary;
- version: positive integer with optimistic concurrency;
- operation/status/role/source class: constrained enum or lookup table, not arbitrary free text.

### 2.2 BlobObject

Logical fields:
- blob_id UUID;
- sha256 unique;
- byte_size;
- observed_mime_type;
- object_storage_provider;
- private_bucket_id;
- opaque_object_key;
- object_version_id;
- created_at;
- retention_state;
- deletion_state.

Constraints:
- unique SHA-256 + byte_size, with collision-handling procedure;
- object key is generated by the server and is never a remote filename;
- a changed byte sequence creates a new blob record;
- blob rows do not claim official publisher identity or rights;
- no public URL column is authoritative source identity.

Hash verification proves byte identity only. It does not prove source authenticity, publication status, edition or permission.

### 2.3 SourceAsset and acquisition provenance

SourceAsset should preserve document 147's fields, with a FK to BlobObject:
- source_id;
- blob_id;
- source_class;
- canonical_url;
- discovery_url;
- final_url;
- host_domain;
- acquisition_method;
- retrieved_at_utc;
- source_status;
- supersedes_source_id;
- source_record_version.

Immutable after acquisition except append-only status/event projections. Corrected metadata creates a new source revision or a separate review event; never silently rewrite the origin/bytes.

AcquisitionEvents record each fetch attempt:
- acquisition_event_id;
- source_id or proposed source ID;
- requested fixed source/listing ID;
- requested URL and each redirect hop;
- resolved address evidence;
- final URL;
- response status and MIME;
- byte count;
- computed SHA-256;
- worker build/version;
- started/finished time;
- rejection code.

Do not store credentials, cookies, signed URLs or raw HTTP authorization headers.

---

## 3. Edition, page and extraction model

### 3.1 EditionRecord

Fields from document 147 remain, plus:
- edition_version;
- publication_status enum;
- language and script profile;
- exact title/imprint/rights evidence references;
- supersedes_edition_id where a new edition supersedes an old one.

Do not encode Board-published and Board-approved as a single boolean. Enforce allowed publication_status values with CHECK/enum.

### 3.2 PageLocator

Fields:
- page_locator_id;
- source_id;
- edition_id;
- blob_id;
- pdf_page_index (zero-based);
- pdf_page_number (one-based);
- printed_page_label;
- page_image_sha256 nullable;
- page_image_blob_id nullable;
- render_tool_version;
- page_state;
- version.

Constraints:
- unique (edition_id, pdf_page_index);
- pdf_page_index >= 0;
- pdf_page_number = pdf_page_index + 1, preferably generated or checked;
- printed_page_label is text because textbooks can use Roman numerals, front-matter labels or compound numbering;
- page image reference requires an eligible private object and rights basis;
- every page is tied to an exact source and edition.

### 3.3 ExtractionRun

Do not store parser/OCR provenance as mutable metadata on the page alone. Multiple parser versions may process the same page.

Fields:
- extraction_run_id;
- source_id;
- page_locator_id;
- parser_name/version;
- OCR provider/model/version if applicable;
- worker image digest;
- configuration digest;
- input page hash;
- output text hash;
- output language/script guess;
- extraction_state;
- resource measurements;
- started/finished timestamps.

An extraction output is a proposal. A new OCR model/version creates a new ExtractionRun; it does not overwrite old output or human review.

### 3.4 EvidenceSpan

Fields:
- span_id;
- extraction_run_id;
- page_locator_id;
- start_codepoint;
- end_codepoint;
- transcription_hash;
- short_span_text only if rights policy permits;
- span_type;
- transcription_state;
- version.

Constraints:
- start_codepoint >= 0;
- end_codepoint > start_codepoint;
- offsets are end-exclusive and refer to the exact immutable extracted-text hash;
- UTF-8 byte and UTF-16 code-unit offsets are derived at boundaries, never independently edited;
- a span must not silently point to text from a different ExtractionRun.

---

## 4. Claim, term and unit normalization

### 4.1 ClaimEvidence and evidence links

ClaimEvidence:
- claim_id;
- claim_type;
- MindLoom-authored claim_text/paraphrase;
- claim_state;
- limitation text or structured limitation codes;
- version;
- created_by_actor_id;
- created_at.

ClaimEvidenceLinks:
- claim_id;
- span_id;
- relation (supports, contradicts, qualifies, defines);
- source_class;
- evidence_weight/status as a reviewed categorical field, not an LLM confidence float.

A claim may have multiple supporting and contradicting spans. Do not place source_span IDs in a JSON array: a relational join enables referential integrity, reverse invalidation and efficient source takedown.

### 4.2 TermEntry and source links

TermEntry:
- term_id;
- language;
- script;
- term_raw;
- term_normalized;
- normalization_profile_version;
- english_gloss_candidate;
- semantic_concept_id;
- quantity_kind;
- dimension vector (structured, validated);
- sign_direction_policy;
- alias_class;
- term_state;
- version.

TermClaimLinks:
- term_id;
- claim_id;
- relation;
- review requirement.

One Bangla term may be corroborated by BOU and a separate NCTB page claim. These remain distinct linked sources and must not be collapsed into one source field.

### 4.3 UnitDefinition and UnitAlias

UnitDefinition:
- unit_id;
- canonical_symbol;
- dimension vector;
- quantity-kind constraints;
- exact_factor_numerator;
- exact_factor_denominator;
- canonical_si_unit_id;
- registry_version;
- state;
- version.

UnitAlias:
- alias_id;
- unit_id;
- raw alias;
- normalized comparison key;
- alias class;
- locale;
- script;
- case_sensitive;
- normalization profile;
- collision_set_id;
- alias_state;
- version.

Constraints:
- denominator > 0;
- no floating-point conversion factor;
- canonical symbols remain case-sensitive;
- alias uniqueness is scoped to locale + script + normalization profile + comparison key only where collision policy allows;
- collision candidates remain disabled until reviewed;
- display-only aliases are not accepted by parser matching;
- dimension and quantity kind are independently checked.

Do not store a Python regex or arbitrary executable parser rule in the database. Store data-only aliases and versioned rule IDs; parser code owns a fixed safe grammar.

---

## 5. Rights and operation-level permissions

### 5.1 RightsRecord

RightsRecord targets exact byte/source/edition revisions:
- rights_record_id;
- source_id;
- edition_id;
- blob_id;
- rightsholder_entity_id;
- publisher_status;
- legal_basis reference;
- license document hash and private object reference;
- authorized signatory evidence;
- territory;
- term_start and term_end;
- commercial scope;
- revocation state;
- legal review state;
- version.

Do not put all operation permissions in a JSON object or one broad license flag.

### 5.2 RightsOperations

One row per operation:
- rights_record_id;
- operation enum;
- allowed boolean;
- restrictions;
- vendor/subprocessor scope;
- attribution requirement;
- maximum retention;
- effective_from/effective_until;
- review_event_id.

Candidate operation enum:
- ACQUIRE;
- STORE_SOURCE_BYTES;
- EXTRACT_TEXT;
- RENDER_PAGE_IMAGE;
- OCR;
- INTERNAL_REVIEW;
- INTERNAL_RETRIEVAL;
- EXTERNAL_MODEL_PROMPT;
- EMBEDDING;
- RAG_INDEX;
- LEARNER_PARAPHRASE;
- LEARNER_QUOTE;
- PUBLIC_DISPLAY;
- TRANSLATION;
- AUDIO;
- EVALUATION;
- MODEL_TRAINING;
- BACKUP_RETENTION.

Default is deny for every operation not explicitly allowed. Do not infer EXTERNAL_MODEL_PROMPT from INTERNAL_RETRIEVAL, or EMBEDDING from RAG_INDEX. Legal reviewer must decide if these are separate operations for the specific licence.

### 5.3 Rights decision is time-dependent

Every retrieval eligibility check must consider:
- active rights record;
- current UTC time within term;
- no revocation;
- exact source/edition/blob hash;
- operation allowed;
- vendor scope allowed if a third party is involved;
- retention/attribution restrictions satisfied.

A previously issued projection receipt must have a bounded validity and be revocable. Rights revocation invalidates new access immediately at the authoritative decision layer; downstream projection deletion is asynchronous but must be measured and alerted.

---

## 6. Reviewer identity and role grants

### 6.1 ReviewerRoleGrant

Fields:
- grant_id;
- actor_user_id (FK to Supabase Auth user);
- role enum;
- subject_scope;
- source_scope;
- granted_by_user_id;
- approved_by_user_id where dual grant approval is required;
- valid_from;
- valid_until;
- revoked_at;
- grant_state;
- grant_version.

Constraints:
- no self-grant;
- no model/service identity receives human reviewer roles;
- reviewer roles are time-bounded and revocable;
- one actor may hold multiple roles operationally, but cannot satisfy distinct-person requirements by claiming two roles in one transaction;
- all decisions record the role actually exercised.

### 6.2 Role independence rules

- Source custodian cannot be the final NCTB source verifier for the same source.
- Physics SME and Bangla reviewer must be distinct actors for bilingual semantic adjudication.
- Rights reviewer must be distinct from term author.
- High-risk rights/license activation requires two distinct authorized actors.
- Registry administrator can suspend/disable but cannot bypass required review evidence by directly setting the verified state.

These rules must be enforced by the transition function, not merely by UI controls.

---

## 7. ReviewEvent and atomic state transition

### 7.1 ReviewEvent fields

- review_event_id UUID;
- target entity type and typed target FK;
- target entity version;
- prior state;
- new state;
- actor_user_id;
- exercised_role;
- decision;
- reason;
- reviewed_source_sha256;
- reviewed_page_image_sha256;
- parser/OCR/registry policy digest;
- idempotency key;
- created_at_utc;
- supersedes_event_id;
- event_digest;
- predecessor_event_digest.

Use a typed target design: either one generic RegistryEntity supertype with subtype FKs, or nullable typed target columns with a CHECK that exactly one target is set. A bare polymorphic (entity_type, entity_id) pair alone does not provide database foreign-key integrity.

### 7.2 Append-only enforcement

- reviewer grants permit INSERT only through a narrow function;
- no direct UPDATE/DELETE on ReviewEvent;
- triggers reject mutation as defence in depth;
- corrections create a superseding event;
- event IDs/idempotency keys are unique;
- source/page hashes are mandatory where the transition requires them;
- event history is retained according to a defined audit policy.

Hash chaining can provide tamper evidence but is not a substitute for database permissions, backups or independent audit export.

### 7.3 Guarded transition transaction

A single transaction should:

1. authenticate actor from the request JWT (or verify a trusted worker identity);
2. load active role grant and validate scope;
3. SELECT target entity FOR UPDATE;
4. compare expected entity version and prior state;
5. verify current source, edition, page and extraction hashes;
6. verify required prior review events and distinct actor IDs;
7. verify rights operation if this transition enables a downstream use;
8. reject revoked/expired grants or rights;
9. insert immutable ReviewEvent;
10. update the current state projection and increment version;
11. insert projection_outbox event(s);
12. commit.

If any check fails, no state or outbox row is committed. Concurrent reviewers using the same prior version cannot both promote the same entity.

### 7.4 Idempotency and replay

- idempotency key is unique per actor + operation scope;
- exact duplicate request returns the original transition receipt;
- same key with different payload digest is rejected;
- stale entity version returns conflict, not silent success;
- a replayed event for an old source/page hash cannot restore a newer state;
- a rights revocation event takes precedence over any stale active receipt.

---

## 8. Transactional outbox and RAG projection

### 8.1 Why direct dual-write is unsafe

Updating Postgres registry state and SQLite/FTS index in separate calls creates a failure window:
- registry promotes, projection fails → missing retrieval;
- projection updates, registry rolls back/revokes → stale content remains searchable;
- worker retries → duplicate chunks;
- rights revoke occurs while old projection remains.

### 8.2 Outbox contract

projection_outbox fields:
- outbox_id;
- aggregate/entity ID and version;
- event type (UPSERT_ELIGIBLE, REVOKE, DELETE_PROJECTION, REBUILD);
- target projection namespace;
- payload digest and minimal reference IDs;
- created_at;
- attempts;
- next_attempt_at;
- processed_at;
- last_error_code.

Outbox row is inserted in the same transaction as the authoritative state change. Worker delivery is at-least-once; projection operation must be idempotent by (entity_id, entity_version, projection_namespace).

### 8.3 Retrieval projection contract

Each RAG projection record must include:
- projection_id;
- source_id;
- edition_id;
- page_locator_id;
- claim_id/span_id;
- source/blob/page/transcription digests;
- registry version;
- rights_record_id and permitted operation;
- projection namespace;
- created_at and expiry/recheck time.

Before returning content to a lesson-generation path:
- verify projection is current;
- verify external-model-prompt permission;
- verify no rights revocation;
- verify source/claim release state;
- return only content allowed for the intended operation.

Do not trust an old RAG review_status field as an eligibility proof.

### 8.4 Revocation propagation

Revocation flow:
1. rights state changes transactionally;
2. outbox REVOKE event is written;
3. new retrieval is blocked by authoritative eligibility check immediately;
4. projection worker removes/deactivates chunks, embeddings and caches;
5. downstream cache/vendor deletion receipts are collected where required;
6. propagation lag is measured;
7. any failure creates an alert and keeps the source blocked.

The authoritative check must fail closed even if the asynchronous index cleanup is delayed.

---

## 9. Supabase/Postgres schema exposure strategy

Supabase documentation confirms that table grants and RLS are separate checks, that a table in an exposed schema needs explicit grants and policies, and that the service_role/secret key bypasses RLS. Private Storage access is also governed by policies, while signed URLs remain usable until expiry.

References:
- https://supabase.com/docs/guides/database/postgres/row-level-security
- https://supabase.com/docs/guides/database/secure-data
- https://supabase.com/docs/guides/storage/security/access-control
- https://www.postgresql.org/docs/current/ddl-rowsecurity.html

Proposed shape, subject to platform review:
- authoritative tables in a non-exposed schema such as curriculum_private;
- a narrowly scoped API surface for approved RPC functions only;
- no direct learner Data API access to source/rights/reviewer tables;
- private Storage bucket with opaque paths and exact object policies;
- service_role remains server-only and is never treated as a human reviewer identity.

Important implementation choice remains open: if the current API uses PostgREST only, a non-exposed schema is not automatically callable through the existing REST endpoint. A reviewed approach must choose between a direct database connection with least-privilege credentials, a tightly scoped exposed RPC schema, or a server-side Edge Function. Do not expose the whole private schema merely to make a function callable.

Security-definer RPC functions, if selected, require a fixed safe search_path, explicit execute grants, careful input validation and auth.uid()/role checks. A service-role caller has bypass privileges and must be separately authenticated/authorized by the server boundary.

No Supabase connection was available in this audit to inspect project-specific schema exposure, database roles or current Storage configuration.

---

## 10. Migration dependency graph

| Migration unit | Depends on | Must not happen before |
|---|---|---|
| M0 registry schema inventory | live schema and migration drift report | any write to production |
| M1 schema + enum/lookup baseline | approved logical schema | independent DB/security review |
| M2 BlobObject + SourceAsset + Edition | M1 | private Storage bucket and object lifecycle decision |
| M3 PageLocator + ExtractionRun + EvidenceSpan | M2 | isolated extraction output contract |
| M4 Claims + terms + unit registry | M3 | owner decisions on claim/unit states and normalization |
| M5 Rights + operation permissions | M2, M4 | legal review and operation taxonomy |
| M6 reviewer grants + ReviewEvent | M1–M5 | identity/RBAC and separation-of-duty approval |
| M7 guarded transition functions | M6 | concurrency/replay/RLS design review |
| M8 outbox/projection metadata | M7 | RAG adapter and revocation design |
| M9 read-only API adapter | M1–M8 | RLS tests and read-only live-schema parity |
| M10 extraction/reviewer routes | M2–M9 | security tests, worker isolation and rights gate |
| M11 RAG shadow projection | M8–M10 | shadow parity and revoke propagation evidence |
| M12 learner-facing release | M11 | rights, claim, correctness and owner approval |

All migration units are additive. No existing learning_sessions, lesson_content or voice_generation_jobs table should be repurposed.

---

## 11. RLS/grant design review checklist

For every table:
- enable RLS if it is in an exposed schema;
- revoke default anon/authenticated privileges before granting narrow operations;
- create separate SELECT/INSERT/UPDATE/DELETE policies as required;
- use auth.uid() for end-user identity, not request body user IDs;
- test grants and policies separately;
- deny learner access to reviewer/private-source records;
- prevent reviewer direct state updates;
- prevent extraction worker promotion;
- ensure service_role bypass is compensated by explicit server-side authorization;
- review views/functions for RLS bypass behavior;
- use pgTAP or equivalent role-impersonation tests;
- verify Storage object policies separately from database-table RLS.

PostgreSQL RLS is default-deny when enabled with no applicable policy, but table owners and BYPASSRLS roles can bypass it unless configured otherwise. Supabase service_role is a privileged server credential; it is not a reviewer role.

---

## 12. Rollback and recovery

- Registry migrations are additive; rollback should first disable new API/projection routes, not delete source evidence.
- Keep ReviewEvents append-only; never roll back by deleting events.
- If a schema migration must be reversed, prefer forward corrective migration over destructive down migration.
- Projection worker can rebuild RAG namespace from canonical eligible records.
- If outbox backlog grows, pause projection but keep authoritative registry state and block stale content.
- If role configuration is compromised, revoke grants and disable transitions immediately; preserve audit events.
- If source/rights state is uncertain, block external prompt, embedding and public display operations until re-reviewed.
- Source object deletion must respect retention/legal hold and backup lifecycle; do not promise instant erasure from immutable backups without a verified process.

---

## 13. Acceptance gates before SQL authoring

1. Live Supabase table/column/grant/RLS/policy/function/Storage inventory is captured read-only.
2. Repository migrations are reconciled against live schema; drift is reported, not auto-fixed.
3. Entity cardinalities and source/edition/blob identity model are approved.
4. Rights operation taxonomy and legal semantics are approved.
5. Reviewer roles, identity source and separation-of-duty rules are approved.
6. Append-only event and transition transaction are reviewed for concurrency.
7. RLS and grant model passes adversarial role tests.
8. Private object storage and deletion lifecycle are approved.
9. RAG outbox/projection and revocation SLO are defined.
10. SQL migration dependency graph and rollback plan are reviewed.
11. No legacy RAG row is silently promoted to official evidence.
12. Owner explicitly authorizes database migration work.

---

## 14. Evidence state and next work

| Item | State |
|---|---|
| Logical entity inventory | SPECIFIED in docs 147/150 |
| Relational cardinality and join model | PROPOSED |
| Blob/source identity separation | PROPOSED |
| Rights operation table | PROPOSED |
| Reviewer-role grant model | PROPOSED |
| Atomic transition protocol | PROPOSED |
| Transactional outbox | PROPOSED |
| RLS/grant principles | Standards-backed design |
| Actual live schema | NOT INSPECTED |
| SQL/JSON schemas | NOT AUTHORED |
| Database migration | NOT AUTHORIZED |
| RLS/security tests | NOT WRITTEN OR RUN |
| Production admission | NOT APPROVED |

**Next research:** complete the read-only live Supabase schema and Storage inventory, then compare it with committed migrations. A Supabase connection is required for that step. Until connected, continue repository-only source and migration analysis; do not infer live state from migration files.

**Final status:** IN_RESEARCH / DRAFT. This is a normalized relational and transactional design proposal, not executable SQL. No code, database, tests, dependencies, merge or deployment changed.
