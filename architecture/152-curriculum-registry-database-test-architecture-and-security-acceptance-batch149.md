# 152 — Curriculum Registry Database Test Architecture & Security Acceptance Matrix (Batch 149)

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 149 — registry database test strategy and release gates  
**Document ID:** MINDLOOM-REGISTRY-DB-TEST-ARCHITECTURE-152  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — test design only; no SQL tests or CI workflow added  
**Parent documents:** 147–151  
**Change type:** Documentation only. No application code, tests, dependencies, database, CI workflow, merge or deployment changed.

---

## 0. Executive decision

The repository currently has Python tests for application behavior but no Supabase database test directory or committed pgTAP suite in the inspected branch. The registry cannot safely be migrated until database authorization, state transitions, append-only history, rights gates and projection consistency have executable database-level tests.

The test design must be split into four layers:

1. **Schema contract tests:** table/column/FK/check/index/enum/function/ACL existence and absence.
2. **Database security tests:** role grants, RLS, function EXECUTE ACL, actor identity, reviewer separation and service-role bypass handling.
3. **State-machine tests:** legal transitions, illegal transitions, version races, replay, source hash invalidation and rights revocation.
4. **End-to-end projection tests:** transactional outbox, idempotent RAG projection, rights recheck, revocation and failure recovery.

Supabase's official database testing guide recommends pgTAP tests in supabase/tests and running them with supabase test db. The CLI runs tests against a local Supabase database by default; remote execution is a separate, explicitly targeted action. References:
- https://supabase.com/docs/guides/database/testing
- https://supabase.com/docs/reference/cli/supabase-test
- https://supabase.com/docs/guides/database/extensions/pgtap

No test file has been created or executed in this batch.

---

## 1. Repository baseline and test gap

The inspected branch contains nine SQL migration files and Python tests such as tests/test_rag_knowledge_base.py and tests/test_pdf_knowledge_ingestion.py.

The inspected repository tree does not contain:
- supabase/tests;
- a pgTAP test suite;
- a database RLS role-impersonation suite;
- a dedicated database-test CI workflow;
- a registry migration or registry test fixture.

Python unit tests cannot prove Postgres RLS, table grants, function EXECUTE ACLs, Storage object policies or transaction locking behavior. These require database-level tests using actual Postgres roles/JWT claim context.

---

## 2. Proposed test suite layout

Do not create these files until the schema and owner approval exist. Candidate layout:

| Test file | Main responsibility |
|---|---|
| supabase/tests/database/registry_schema_contract_test.sql | entities, columns, FKs, checks, enums, indexes |
| supabase/tests/database/registry_default_acl_test.sql | effective default privileges and object grants |
| supabase/tests/database/registry_rls_learner_isolation_test.sql | anon/learner deny paths and private source isolation |
| supabase/tests/database/registry_reviewer_roles_test.sql | role grant scope, expiry, revocation and separation |
| supabase/tests/database/registry_review_transition_test.sql | legal/illegal transitions and required evidence |
| supabase/tests/database/registry_review_event_immutability_test.sql | append-only and replay prevention |
| supabase/tests/database/registry_rights_operation_gate_test.sql | per-operation permission and expiry/revocation |
| supabase/tests/database/registry_function_acl_test.sql | EXECUTE grants, security mode, search_path and function exposure |
| supabase/tests/database/registry_projection_outbox_test.sql | atomic outbox, idempotency and projection state |
| supabase/tests/database/registry_source_hash_invalidation_test.sql | source/page/extraction hash invalidation |
| supabase/tests/database/registry_storage_policy_test.sql | private bucket/object access policies |
| supabase/tests/database/registry_concurrency_test.sql | version races and concurrent reviewer transactions |

A test file may contain multiple related assertions, but keep actor/role setup deterministic and avoid order-dependent test state.

---

## 3. Schema contract test matrix

### 3.1 Required objects

Assert the approved tables exist in the intended schema:
- blob_objects;
- source_assets;
- acquisition_events;
- edition_records;
- page_locators;
- extraction_runs;
- evidence_spans;
- claim_evidence;
- claim_evidence_links;
- term_entries;
- term_claim_links;
- unit_definitions;
- unit_aliases;
- rights_records;
- rights_operations;
- reviewer_role_grants;
- review_events;
- review_event_evidence_links;
- projection_outbox;
- retrieval_projection_versions.

Names are provisional and must match the final approved schema.

### 3.2 Required constraints

- UUID primary keys exist and are non-null.
- SHA-256 fields have exact 32-byte or 64-hex representation.
- source and edition FKs are valid.
- page_index is zero-based and nonnegative.
- page number relationship is consistent.
- source/edition/page references cannot be null where required.
- evidence span end_codepoint > start_codepoint >= 0.
- unit denominator > 0.
- rights operation uses an allowlisted operation ID.
- operation permission defaults to deny.
- review event target is referentially valid.
- review event idempotency key is unique in its intended scope.
- entity version is positive and increments on every accepted transition.
- no JSON array of foreign IDs substitutes for relational evidence links.
- no generic verified Boolean is used for source, edition, page, semantic, standard and rights dimensions.

### 3.3 Required indexes

Only test indexes justified by actual query plans and cardinality:
- source hash lookup;
- source/edition/page ordering;
- claim-to-evidence reverse lookup;
- term normalization/locale lookup;
- unit alias profile collision lookup;
- rights operation active lookup;
- reviewer role scope/expiry lookup;
- review event aggregate/version ordering;
- outbox pending/next_attempt_at lookup.

Avoid creating many indexes speculatively; benchmark write amplification and query plans after the schema is populated with synthetic fixtures.

---

## 4. Default ACL and object exposure tests

### 4.1 Table privileges

For each registry table, inspect effective privileges for:
- PUBLIC;
- anon;
- authenticated;
- service_role;
- any dedicated worker/reviewer roles.

Assert:
- anon has no private registry table access;
- learner/authenticated has no direct write access to authoritative state;
- extraction worker cannot insert ReviewEvents or update claim/rights states;
- reviewers cannot directly UPDATE/DELETE ReviewEvents;
- only the intended service/RPC path has required access;
- service_role grants are explicit and not inherited accidentally from broad defaults.

### 4.2 Default privileges

Test pg_default_acl for the object-creating roles and schemas. A migration must not pass if future tables/functions silently inherit broad grants.

The repository contains no ALTER DEFAULT PRIVILEGES statement in its nine inspected migrations. Live project defaults remain unknown and must be captured before migration.

### 4.3 Function ACL

For each privileged function assert:
- exact schema and signature;
- expected owner;
- SECURITY INVOKER/DEFINER mode;
- pinned search_path;
- fully qualified object references if SECURITY DEFINER;
- EXECUTE revoked from PUBLIC/anon unless explicitly public;
- EXECUTE granted only to intended roles;
- no exposed SECURITY DEFINER RPC can be called by an unintended role.

A function ACL test must not be replaced by checking table RLS alone.

---

## 5. Actor and RLS security matrix

### 5.1 Actor fixtures

Use deterministic test identities:
- anonymous;
- learner A;
- learner B;
- source custodian;
- Physics reviewer;
- Bangla reviewer;
- metrology reviewer;
- rights reviewer;
- extraction worker;
- registry admin;
- server/service role.

Do not use production user accounts. Use local Supabase Auth fixtures or explicit test JWT claim contexts.

### 5.2 Required deny/allow assertions

| Scenario | Expected |
|---|---|
| anon reads source asset | DENY |
| learner reads private source bytes | DENY |
| learner A reads learner B personal upload | DENY |
| learner reads reviewer grant rows | DENY |
| extraction worker reads assigned job | ALLOW only within scope |
| extraction worker writes OCR proposal | ALLOW |
| extraction worker writes ReviewEvent as human | DENY |
| source custodian records acquisition evidence | ALLOW within scope |
| source custodian promotes same source to NCTB_VERIFIED | DENY |
| Physics reviewer submits assigned semantic review | ALLOW |
| Bangla reviewer is same user as Physics reviewer | DENY for dual-person gate |
| term author approves their own high-risk term | DENY |
| rights reviewer approves own authored license record | DENY |
| expired reviewer grant submits event | DENY |
| revoked reviewer grant submits event | DENY |
| admin bypasses two-person gate | DENY; admin may suspend only |
| service_role reads table | BYPASS behavior expected; application/service authorization must still be tested |

The service_role case is not a success criterion for human authorization. It explicitly proves why service_role must remain server-only.

---

## 6. State-machine transition tests

For every state dimension, create a table-driven transition matrix:
- allowed prior state;
- requested next state;
- required actor role(s);
- required source/page/extraction hashes;
- required evidence links;
- rights prerequisites;
- expected state/version;
- expected ReviewEvent.

### 6.1 Source acquisition

- pointer → acquired requires exact bytes;
- acquired → hash verified requires local hash recomputation;
- hash verified → official source verified requires official listing/redirect chain evidence;
- third-party metadata cannot jump to official source verified;
- changed bytes create a new SourceAsset/blob revision.

### 6.2 Edition and page

- page number without source_id/edition_id is rejected;
- edition publication status cannot be set by OCR;
- page image hash change invalidates prior page review;
- PDF page index and printed page label remain separate;
- old edition review cannot promote new edition.

### 6.3 Transcription and semantic review

- OCR output starts as draft only;
- agent_checked cannot promote to human transcription verified;
- human transcription must bind exact extraction/source hashes;
- Physics and Bangla reviewers must be distinct for bilingual adjudication;
- conflicting reviewers leave state disputed/pending;
- a correction appends a new event; it does not rewrite history.

### 6.4 Unit aliases

- candidate → source classified;
- candidate collision keeps alias disabled;
- display-only alias cannot be used by parser;
- dimension mismatch blocks approval;
- rational denominator zero is rejected;
- exact factor mismatch blocks approval;
- alias registry version change invalidates old parser evidence.

### 6.5 Rights

- no operation row means deny;
- OCR allowed does not imply embeddings allowed;
- internal retrieval allowed does not imply external model prompt allowed;
- commercial SaaS not allowed when licence only covers non-commercial classroom use;
- expired/revoked licence blocks future retrieval;
- third-party embedded component without clearance blocks affected operations.

---

## 7. Append-only event and replay tests

Required:
- INSERT valid event succeeds through authorized function;
- direct UPDATE denied;
- direct DELETE denied;
- duplicate event UUID rejected;
- duplicate idempotency key with identical payload returns same receipt;
- same idempotency key with different payload is rejected;
- stale entity version rejected;
- wrong prior state rejected;
- source hash mismatch rejected;
- page image hash mismatch rejected;
- expired reviewer role rejected;
- event from old edition rejected;
- reviewer role change does not rewrite historical event role;
- source revocation does not delete review history;
- admin correction creates superseding event.

Hash-chain tests should verify tamper detection but must not claim that a hash chain alone prevents a privileged database owner from rewriting all history.

---

## 8. Concurrency and transaction tests

Use two concurrent transactions against the same entity version.

Required cases:
1. Two reviewers submit the same state transition at once.
2. One reviewer approves while another rejects.
3. Rights revocation races with projection UPSERT.
4. Source hash revision races with page review.
5. Duplicate outbox delivery.
6. Worker crashes after projection write but before acknowledgement.
7. Worker acknowledges before projection commit (must be impossible or safely recoverable).
8. A state transition fails after ReviewEvent insert but before projection outbox insert (transaction must roll back both).
9. A rights state change succeeds but projection worker is offline (authoritative eligibility check must immediately deny retrieval).

Acceptance:
- no double promotion;
- no lost event;
- no state without an event;
- no event without a state transition receipt where one is required;
- no outbox event missing from a committed state change;
- idempotent projection rebuild;
- revoked content never re-enters retrieval because of an old queued UPSERT.

---

## 9. RAG projection and external prompt tests

A projected chunk is eligible only for the requested operation.

Test separate decisions for:
- internal reviewer preview;
- internal retrieval;
- external model prompt;
- embedding generation;
- RAG index;
- learner paraphrase;
- learner quotation;
- public display;
- translation/audio;
- training/evaluation.

The lesson API must not add a retrieved chunk to engine_context if EXTERNAL_MODEL_PROMPT is denied or if the source/claim/rights digest is stale.

Test:
- registry record revoked between retrieval and lesson prompt assembly;
- signed eligibility receipt expires before use;
- stale RAG chunk remains in index after rights revocation;
- RAG index worker processes old UPSERT after newer REVOKE;
- outbox event order is reconciled by aggregate version, not arrival order;
- RAG index contains projection version and source/evidence digests;
- legacy RAG approved chunks are LEGACY_UNCLASSIFIED and never auto-promoted.

---

## 10. Storage policy tests

If Supabase Storage is selected:
- bucket is private;
- anon cannot list/download/upload;
- learner A cannot access learner B's object;
- reviewer can access only assigned object under policy;
- signed URL is short-lived and operation-scoped;
- public URL download is not available;
- object path cannot be supplied as arbitrary filesystem path;
- object version/hash matches SourceAsset;
- delete/revoke policy handles page images, OCR artifacts and projections;
- Storage object policies are tested independently from database table RLS.

Supabase documents that private bucket downloads are policy-checked and signed URLs remain usable until expiry; a public bucket exposes files by public URL. Therefore public bucket configuration is a release-blocking condition for private curriculum files.

---

## 11. CI and local test execution policy

Recommended order after explicit implementation approval:
1. build local Supabase stack;
2. apply all repository migrations to a clean local database;
3. run schema contract tests;
4. run ACL/default privilege tests;
5. run RLS role matrix;
6. run function ACL/search_path tests;
7. run transition and replay tests;
8. run concurrency tests;
9. run Storage policy tests where local Storage is available;
10. run API integration tests with user JWTs;
11. run migration upgrade test from a representative existing schema;
12. produce a test artifact with migration SHA, database version and result counts.

Use Supabase CLI pgTAP tests locally first. Do not run database tests against the production project without explicit approval: the CLI may enable/drop pgTAP extension and executes test SQL against the selected target. Always verify the printed target before any remote test.

The current Supabase CLI documentation distinguishes local test execution from remote targeting and documents the supabase/tests location:
- https://supabase.com/docs/reference/cli/supabase-test
- https://supabase.com/docs/guides/database/testing

No CI workflow or test runner is added in this batch.

---

## 12. Release gate

Registry DB release is blocked unless all conditions are true:
- live schema/default ACL inventory completed;
- migration drift reconciled;
- every registry table has explicit grants and RLS plan;
- every privileged function has reviewed owner/security mode/search_path/EXECUTE ACL;
- role separation tests pass;
- state transition and replay tests pass;
- source hash invalidation tests pass;
- rights operation matrix tests pass;
- outbox/revoke consistency tests pass;
- private Storage tests pass where applicable;
- local migration upgrade tests pass;
- owner approves additive migration;
- production target is explicitly identified and separately approved.

No test count target can replace these qualitative gates. A large number of tests that do not exercise the actual database role boundary is not sufficient.

---

## 13. Evidence status

| Evidence | Status |
|---|---|
| Database test design | SPECIFIED |
| Supabase pgTAP capability | DOCUMENTED by official platform |
| Repository pgTAP suite | NOT FOUND |
| Registry schema | NOT IMPLEMENTED |
| RLS tests | NOT WRITTEN |
| Function ACL tests | NOT WRITTEN |
| Concurrency tests | NOT WRITTEN |
| Storage policy tests | NOT WRITTEN |
| CI database test job | NOT ADDED |
| Tests run | NONE |
| Production database state | UNKNOWN |

**Final status:** IN_RESEARCH / DRAFT. This document defines the database test architecture and release gates. It does not claim database security or production readiness.
