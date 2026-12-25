# 149 — Curriculum Evidence Registry ↔ Existing Ingestion Runtime Integration Audit (Batch 146)

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 146 — canonical evidence registry integration and migration boundary  
**Document ID:** MINDLOOM-CURRICULUM-REGISTRY-INTEGRATION-149  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — source-level integration audit and proposed migration design  
**Parent documents:** 147, 148, 140, 142–146, 04, 05, 07  
**Repository:** boni321th-cyber/MindLoom-user  
**Branch:** docs/mindloom-architecture-plan  
**Change type:** Documentation only. No application code, tests, database, storage bucket, dependency, merge or deployment changed.

---

## 0. Executive result

Batch 144–145 specified a canonical Curriculum Source Evidence Registry and its threat model. This audit compares those designs with the current repository implementation and defines the safest integration boundary.

**Primary finding:** the existing RAGKnowledgeBase is a useful retrieval/indexing component, but it is not the canonical source-evidence registry and must not be promoted into one by renaming its status fields.

The current implementation has:
- a local SQLite documents/chunks schema;
- a content SHA-256 used as document_id;
- PDF/DOCX/TXT/Markdown extraction;
- one pending/approved/rejected review state;
- a free-text reviewer identifier and rationale;
- lexical/FTS retrieval of approved chunks.

The canonical registry requires independent source, edition, page, evidence-span, claim, term, unit, rights and append-only review-event entities with orthogonal verification dimensions and role-separated transitions.

The current API does not expose source upload, registry review, curriculum source acquisition or evidence-registry endpoints. The current Supabase migrations inspected do not define the registry entities or a registry-specific RLS model.

**Architecture decision:** retain RAGKnowledgeBase as a bounded retrieval projection/adapter; make the new registry the authority for provenance, rights, claim and review state. Only eligible registry evidence may be projected into a RAG index. Never infer official curriculum verification from the RAG chunk's existing approved status.

No migration or implementation is authorized by this audit.

---

## 1. Scope and evidence basis

### 1.1 Repository source files inspected

- src/engines/rag_knowledge_base.py
- src/engines/pdf_knowledge_ingestion.py
- src/engines/universal_knowledge_ingestion.py
- src/engines/evidence_verifier.py
- src/engines/claim_evidence_auditor.py
- src/engines/engine_registry.py
- src/engines/global_core.py
- src/engines/demand_driven_subject_engine.py
- api/index.py
- supabase/migrations/20261216041131_mindloom_rls_access_hardening.sql
- supabase/migrations/20261216043000_mindloom_general_subject_sessions.sql
- supabase/migrations/20261216043500_mindloom_persist_lesson_content.sql
- supabase/migrations/20261222052619_mindloom_voice_generation_jobs.sql
- tests/test_rag_knowledge_base.py
- tests/test_pdf_knowledge_ingestion.py

This is a source-branch audit of the listed commit state, not a live Supabase schema inspection. It does not prove that every deployed database matches repository migrations.

### 1.2 Existing canonical design documents

- Document 147: entity graph, orthogonal claim/source/rights states, guarded promotion, review events.
- Document 148: SSRF, PDF/OCR isolation, prompt injection, reviewer separation, replay/stale evidence and rights abuse.
- Document 140: QuantityEvidence reachability and source-span provenance.
- Document 142: collision-tested candidate aliases and NCTB term-review queue.
- Documents 143–146: exact NCTB source identity, copyright/rights, source-tier and claim-state corrections.

---

## 2. Existing implementation inventory

### 2.1 RAGKnowledgeBase

Source: src/engines/rag_knowledge_base.py

| Existing component | Current behavior | Canonical registry mismatch |
|---|---|---|
| documents | document_id, filename, title, subject, SHA-256, byte size, uploaded_at, status | no SourceAsset/EditionRecord distinction, source class, official publisher proof, rights record or acquisition event |
| chunks | document_id, locator, ordinal, content, content hash, review status, reviewer, rationale, timestamp | no EvidenceSpan/ClaimEvidence; no page-image hash or source revision-bound review event |
| review | one approved/rejected decision updates every pending chunk | no reviewer role, separation of duties, dual approval or append-only event |
| retrieval | only approved chunks, FTS5 or lexical fallback | approved is not a sufficient rights/source/claim predicate |
| identity | document_id equals file SHA-256 | byte identity is conflated with source asset identity and metadata/use identity |
| persistence | SQLite file at configurable local path | no cross-instance consistency, Supabase RLS or immutable object-version contract |

### 2.2 Current extraction behavior

extract_document():
- accepts PDF, DOCX, TXT and Markdown;
- caps raw payload at 50 MiB;
- caps PDF/document sections at 1,000;
- caps extracted text at 25 million characters;
- PDF uses pypdf with strict=False;
- empty PDF pages are marked ocr_required, not OCR-processed;
- DOCX checks aggregate expanded ZIP size against 4× the extracted-text cap, then extracts paragraph text;
- content is materialized into page/paragraph arrays before chunk insertion.

This does not provide the full PDF worker boundary from document 148: no demonstrated process isolation, OS memory/CPU limits, wall-clock kill, pixel/render bounds, object-count bound or OCR integration.

### 2.3 Separate PDFKnowledgeIngestion

src/engines/pdf_knowledge_ingestion.py is a second PDF path:
- 25 MiB raw file;
- 500 pages;
- 20,000 characters per page;
- optional injected OCR callback;
- strict pypdf parse;
- returns extracted page text and a source SHA-256.

The OCR callback is not proof of an integrated OCR worker. The current code does not establish a single canonical pipeline between this class and RAGKnowledgeBase. These two PDF paths should not be merged by copy-pasting; a single bounded extraction service should eventually serve the appropriate downstream adapters.

### 2.4 UniversalKnowledgeIngestion

src/engines/universal_knowledge_ingestion.py is for local Markdown/text files under a repository knowledge directory:
- rejects absolute paths, parent traversal and symlinks;
- caps source files at 2 MB;
- creates section/paragraph chunks;
- reads teacher-review metadata from front matter.

Its teacher_reviewed_metadata_present state is derived from metadata fields and is not an authenticated review event. It must never be mapped to a canonical human approval state.

### 2.5 EvidenceVerifier and ClaimEvidenceAuditor

These modules explicitly limit their claims:
- HTTPS host allowlist currently covers English and Bangla Wikipedia;
- verify URL host, content digest and optional age;
- compute lexical token overlap and missing numeric values;
- state that lexical overlap does not prove entailment or truth.

They are retrieval/integrity heuristics, not curriculum source verification. They must remain separate from SourceAsset, EvidenceSpan, ClaimEvidence and reviewer-state transitions.

---

## 3. Confirmed integration and authorization gaps

### 3.1 No API route found for curriculum source workflows

The inspected api/index.py exposes lesson, voice, progress, session completion, assessment and admin overview routes. It imports GlobalCore, orchestration, QuestionRouter, TaskPlanner and VoiceEngine, but does not import RAGKnowledgeBase, PDFKnowledgeIngestion, UniversalKnowledgeIngestion or a curriculum registry service.

The API therefore does not currently expose:
- source upload/acquisition;
- source identity/hash verification;
- edition/page registration;
- OCR/transcription review;
- claim/term/unit adjudication;
- rights/license review;
- reviewer queue or append-only review event;
- registry-backed source citation lookup.

The GlobalCore health response advertises shared capability labels such as pdf_knowledge_ingestion and ocr; these labels are not evidence that the canonical registry or a complete OCR pipeline is reachable from the public API.

### 3.2 Current RAG review is not an authorization boundary

In RAGKnowledgeBase.review_document():
- caller supplies reviewer as arbitrary text;
- caller supplies approved as a Boolean;
- caller supplies a rationale;
- all pending chunks for the document are updated in one operation;
- no authenticated actor, role, source-custodian identity, second reviewer or role separation is checked;
- the existing test uses the literal string reviewer.

This is a local class API, not an exposed route in the inspected API file. It is therefore not evidence of a public unauthenticated endpoint. However, it cannot be reused as a privileged review service without a new authenticated authorization layer and database-enforced transition boundary.

### 3.3 A single approved state is semantically overloaded

RAG retrieval selects chunks where review_status='approved'. The schema has no independent fields for:
- source acquisition;
- official publisher/source authenticity;
- edition identity;
- page-image/transcription verification;
- semantic claim review;
- standards verification;
- rights permission for the intended operation.

A chunk could be approved for a private personal note and not be authorized for external model prompting, embeddings, public display or training. The current schema cannot express that distinction.

**Hard rule:** never treat RAG approved as NCTB_VERIFIED, RIGHTS_CLEARED, CLAIM_VERIFIED or permission for a specific downstream operation.

### 3.4 Shared SQLite store has no tenant boundary

RAGKnowledgeBase uses a shared local database and its tables contain no owner/tenant identifier. Its design describes one shared store across subject engines.

Consequences:
- it is suitable only for explicitly shared, centrally managed material under a trusted service boundary;
- it is not a safe default store for private learner uploads;
- the code itself does not establish multi-instance consistency or durable storage on the production host;
- horizontal scaling, ephemeral filesystem behavior and persistent-disk configuration were not verified in this audit.

Personal learner files and global curriculum-source records must not be mixed in this shared SQLite database.

### 3.5 Content hash is not source authenticity or full source identity

RAG sets document_id = SHA256(payload). This is useful for byte identity and duplicate detection, but:
- it does not prove that NCTB published the bytes;
- it does not prove the edition, language, publisher or rights;
- identical bytes submitted with a different title/subject are collapsed to one existing document;
- a source asset may have multiple edition/use/subject relationships that should be represented as separate records.

Canonical design must separate immutable byte identity from source asset, edition, acquisition attempt and contextual registration. A hash is one evidence attribute, not the complete identity record.

---

## 4. Canonical component boundary

### 4.1 Proposed ownership

| Component | Owns | Must not own |
|---|---|---|
| Source Acquisition Service | fixed source IDs, approved URLs, redirects, download receipts, raw-byte hashes | curriculum correctness or rights approval |
| Quarantine Object Store | immutable raw source bytes, version, retention/deletion controls | reviewer state or searchable public content |
| Document Extraction Worker | PDF/DOCX parsing, page rendering, OCR outputs, parser/model provenance | official source promotion or final claim approval |
| Curriculum Evidence Registry | SourceAsset, EditionRecord, PageLocator, EvidenceSpan, ClaimEvidence, TermEntry, UnitDefinition/Alias, RightsRecord, ReviewEvent | learner question history, lesson state, arbitrary generated content |
| Review Authorization Service | authenticated actor, role grants, separation-of-duty checks, state transition | direct model-driven approval |
| Retrieval Projection Adapter | approved, operation-eligible text chunks and metadata for FTS/vector retrieval | authoritative source/rights/review status |
| Claim/Quantity Consumer | reads immutable evidence references/digests for lesson and numeric grounding | copying the full source registry or changing review state |
| Audit/Observability | event IDs, hashes, actor IDs, policy decisions, resource metadata | raw textbook content in logs |

### 4.2 Data-flow

Fixed Source ID / Approved Upload
  → Source Acquisition Gateway
  → Private Quarantine Object Storage
  → Isolated Extraction Worker
  → Curriculum Evidence Registry
  → Role-separated Human Review
  → Guarded Promotion Service
  → Approved Claim/Quantity Evidence and Retrieval Projection
  → GlobalCore / Claim Release and FTS/vector index

No model or OCR worker writes directly to the Registry's authoritative state tables. Extraction outputs are proposals bound to source/page hashes.

---

## 5. Canonical entity mapping and schema constraints

Use document 147 as the logical model. Do not create a second competing schema in this appendix.

| Registry entity | Minimum integration constraint |
|---|---|
| SourceAsset | immutable source identity; raw-byte SHA-256; source class; acquisition evidence; source revision; supersession link |
| EditionRecord | exact title, language, edition/year, publisher/imprint evidence; Board-published vs Board-approved distinction |
| PageLocator | source_id + edition_id + PDF page + printed page + page-image hash |
| EvidenceSpan | page locator + exact transcription span + source hash + extraction/transcription provenance |
| ClaimEvidence | claim type + source class + evidence span IDs + support/contradiction state |
| TermEntry | canonical concept + language-specific term + transliteration/variant status + reviewer adjudication |
| UnitDefinition | canonical symbol, dimension vector, exact rational conversion basis, standards source |
| UnitAlias | raw alias, normalized comparison form, locale/script profile, collision result, approval state, version |
| RightsRecord | source/edition/hash + owner + covered operation + territory + duration + restrictions + proof + expiry/revocation |
| ReviewEvent | actor UUID, role, action, prior/new state, source/page hash, evidence refs, rationale, timestamp, policy version, predecessor/event digest |

### 5.1 Important schema separation

Do not store these as one verified Boolean:
- acquired bytes verified;
- official source authenticity verified;
- edition identity verified;
- page/transcription verified;
- semantic claim verified;
- standard/unit definition verified;
- rights cleared for a named operation.

Do not treat a source's public availability as a licence.

### 5.2 Immutable evidence and mutable projections

Authoritative source, page, claim, rights and review evidence should be append-only or revisioned. Search indexes and lesson-facing cache records are derived projections and may be rebuilt.

If a source hash, OCR model, parser version, alias registry or review policy changes:
- create a new source/evidence revision as appropriate;
- invalidate dependent claims and projections;
- do not silently rewrite old review history;
- keep old digests available for audit and rollback.

---

## 6. Supabase/Postgres authorization architecture

### 6.1 Use database-enforced RLS plus explicit grants

Supabase's current guidance requires both table grants and RLS policies. RLS is not a substitute for grants; a table with grants but no applicable policy can be exposed, and adding a policy does not revoke existing grants. The service_role/secret key bypasses RLS and must remain server-side.

Primary references:
- Supabase RLS: https://supabase.com/docs/guides/database/postgres/row-level-security
- Supabase securing data: https://supabase.com/docs/guides/database/secure-data
- PostgreSQL row security: https://www.postgresql.org/docs/current/ddl-rowsecurity.html

### 6.2 Proposed roles

Logical roles (not necessarily direct Postgres login roles):
- source_custodian
- physics_reviewer
- bangla_reviewer
- metrology_reviewer
- rights_reviewer
- registry_admin
- extraction_worker
- read_only_consumer

Use server-verified identity and role grants. A request body field named reviewer is never an identity source. Reviewer roles must be assigned through a trusted admin workflow, not by an LLM or document metadata.

### 6.3 Database and API boundary

Recommended access:
- ordinary authenticated learner: no read/write access to private curriculum source bytes or reviewer tables;
- public/guest: only published learner-safe derivative claims whose rights and release state allow public display;
- extraction worker: narrowly scoped insert of extraction proposals, no approval/promotion rights;
- reviewer: read assigned evidence and submit review events; no direct state overwrite;
- promotion service: execute one narrow transition function after checking all required role events and source digests;
- admin: explicit audited break-glass operations;
- service_role: server-only, authorization checked in application/service layer because it bypasses RLS.

Avoid giving the API's general service key broad CRUD over every registry table. Prefer narrowly scoped database functions and dedicated least-privilege roles where platform support permits.

### 6.4 Append-only event enforcement

Review events should be insert-only for reviewers. Updates/deletes should be denied through grants and, where appropriate, database triggers/constraints. State tables should be changed only by a guarded transition function that:
1. locks the target claim/alias/rights record;
2. verifies expected prior state and version;
3. verifies current source/page hash;
4. checks actor identity and role grant;
5. checks reviewer independence and distinct identities;
6. checks all required evidence refs;
7. checks no prior revocation/stale event;
8. appends the event;
9. updates the current projection/state in the same transaction;
10. emits an auditable transition receipt.

The state projection is mutable for efficient reads; the event history is immutable. A hash chain may improve tamper evidence but does not replace access control, backups or external audit retention.

### 6.5 Private Storage boundary

If Supabase Storage is selected for source bytes:
- use a private bucket;
- generate opaque object paths server-side;
- bind object path/version and SHA-256 to SourceAsset;
- deny direct public access;
- apply Storage object policies for each operation;
- create short-lived signed URLs only after authorization;
- do not store permanent signed URLs in registry records.

Supabase documents that private bucket downloads are policy-checked, while signed URLs remain usable until expiry; public buckets bypass download policy checks. Reference: https://supabase.com/docs/guides/storage/security/access-control

No Storage bucket or policy was inspected/created in this audit. Storage adoption remains a design choice, not an existing implementation fact.

---

## 7. RAG integration: adapter, not authority

### 7.1 Preserve the useful existing component

RAGKnowledgeBase can remain as a retrieval implementation while its authority is reduced:

- It receives only eligible, approved projections from the canonical Registry.
- It stores projection IDs and source/evidence digests.
- It never writes canonical source, rights or claim states.
- Retrieval returns registry references and projection version alongside content.
- Claim release rechecks evidence state and rights at response time or via a short-lived validated receipt.
- Revocation invalidates or removes projections and dependent caches.

### 7.2 Required retrieval predicate

A chunk is eligible for a given operation only when all relevant conditions hold, for example:

  retrieval_eligible =
    source_acquisition_state == HASH_VERIFIED
    AND edition_state satisfies requested source claim
    AND page/transcription state is approved
    AND claim state supports the requested claim type
    AND rights permit the exact operation
    AND source/evidence digest is current
    AND no revocation/supersession invalidates the record

This is a conceptual predicate, not SQL. It must be operation-specific:
- internal reviewer preview;
- internal retrieval;
- external model prompt;
- embedding generation;
- learner-visible quotation/paraphrase;
- public display;
- training/fine-tuning.

A licence for one operation must not imply permission for another.

### 7.3 Avoid duplicating source text

- Raw source bytes live in the controlled source store, if acquired.
- Extraction text is quarantined and access-limited.
- Registry stores only the minimum evidence spans/metadata permitted by rights.
- RAG stores only the projection needed for a permitted retrieval operation.
- Lesson responses store claim/evidence references and short permitted excerpts, not whole textbook chapters.
- No source text or secrets in logs, traces, metrics labels or benchmark records.

### 7.4 Personal knowledge versus shared curriculum

Two distinct product workflows must remain separate:

**A. Personal learner upload**
- belongs to one user/tenant;
- default private;
- no curriculum/official-source claim;
- never shared to other students by default;
- separate retention/deletion policy;
- no public retrieval projection unless the owner explicitly authorizes a lawful sharing operation.

**B. Shared curriculum/official source**
- centrally curated;
- source acquisition and rights gates;
- human source/subject/language/rights reviewers;
- only derivative evidence with explicit learner-release eligibility is exposed.

The current shared SQLite RAG model does not enforce this distinction and must not become the storage layer for private learner uploads.

---

## 8. Migration plan — staged and reversible

### Stage 0 — no-op inventory (current)

- freeze current RAG schema and behavior;
- identify every import/call site and data directory in the deployed target;
- identify whether SQLite is actually used in production;
- inspect actual Supabase schema, grants, RLS, Storage buckets and object policies read-only;
- record source commit/image digest.

**Exit:** complete runtime and live-schema map. No mutation.

### Stage 1 — schema design and security review

- formalize document 147 entities into SQL/JSON schemas;
- define primary/foreign keys and immutable revision strategy;
- define actor/role grants and reviewer separation;
- define rights operation enum;
- define state-transition function contracts;
- define data retention and source takedown behavior.

**Exit:** independent architecture, security and legal review.

### Stage 2 — additive database foundation

Only after explicit owner approval:
- add new tables in a dedicated non-public/private schema where feasible;
- enable RLS and revoke default grants;
- create narrowly scoped grants/policies;
- create append-only review event permissions;
- create guarded transition functions;
- add indexes only after expected query paths are defined;
- run schema and RLS tests before any API route uses the tables.

Do not alter the existing learning_sessions/lesson_content schema for this registry.

### Stage 3 — read-only registry adapter

- read source/evidence records;
- validate digests and state dimensions;
- expose no upload/review route yet;
- compare adapter output against fixtures;
- no writes to canonical state from the application.

### Stage 4 — extraction proposal pipeline

- fixed source IDs/approved upload paths;
- private quarantine;
- isolated parser/OCR worker;
- extraction outputs stored as untrusted proposals;
- no direct approval;
- source/page hashes attached to every result.

### Stage 5 — reviewer workflow

- authenticated role assignment;
- reviewer queue;
- append-only events;
- dual/independent reviewer requirements;
- source hash and policy version check;
- atomic guarded promotion.

### Stage 6 — RAG projection shadow mode

- project only eligible records into a separate index namespace;
- compare retrieval results with current RAG without changing lesson answers;
- monitor source/evidence digest mismatches and revocation lag;
- no learner-facing citations until correctness and rights gates pass.

### Stage 7 — limited learner release

- one reviewed non-sensitive source class first;
- no NCTB full-text release without operation-specific permission;
- claim/evidence references in the lesson;
- immediate disable/revoke path;
- rollback to no curriculum-source retrieval if any integrity gate fails.

---

## 9. Migration and rollback hazards

| Hazard | Why it matters | Required mitigation |
|---|---|---|
| RAG approved backfilled as registry verified | converts weak review into false authority | no automatic promotion; all legacy rows remain LEGACY_UNCLASSIFIED |
| source hash used as only primary key | collapses edition/use relationships | separate source bytes, source asset, edition and registration IDs |
| reviewer string trusted | self-approval and fabricated identities | auth-derived UUID + server role grant + DB transition |
| service_role used for all registry CRUD | RLS bypass removes DB row boundary | narrow functions/roles; application authz and audit |
| private source stored in public bucket | irreversible content exposure | private bucket, object RLS, signed URLs |
| registry and RAG updated separately | stale or revoked content remains searchable | transactional outbox/projection version + reconciliation worker |
| OCR model/parser updated | old reviews may refer to changed extraction | bind parser/OCR versions and source/page hashes; invalidate downstream review |
| source licence expires/revoked | derived chunks/embeddings/caches may persist | operation-specific takedown graph and deletion/retention workflow |
| shared SQLite used by multiple API instances | divergent state or data loss possible | verify runtime storage; use central DB/index for shared state |
| full textbook text copied to prompts | rights/privacy breach | operation-specific rights predicate and data minimization |

### 9.1 No destructive migration

Do not drop, rename or repurpose current RAG tables in the first registry rollout. Keep existing RAG behavior available for legacy/local development, but do not use its approval state for official curriculum evidence. A later retirement decision requires usage telemetry and data migration evidence.

### 9.2 Legacy record treatment

All existing RAG records must be classified as:
- LEGACY_RAG_PENDING;
- LEGACY_RAG_APPROVED_UNCLASSIFIED;
- LEGACY_RAG_REJECTED.

None maps automatically to official-source, claim-verified or rights-cleared states. If a record is worth migrating, reacquire/verify source provenance and create new registry evidence through the guarded process.

---

## 10. Required security and correctness acceptance tests

### 10.1 Authorization and reviewer separation

- anonymous user cannot read source bytes or registry internals;
- learner cannot access another learner's personal upload;
- extraction worker cannot approve a source/claim/rights record;
- model-generated output cannot create ReviewEvent as a human actor;
- source custodian cannot self-approve official source state;
- Physics SME and Bangla reviewer must be distinct identities where both are required;
- rights reviewer is independent of term author;
- stale/revoked reviewer role cannot approve;
- duplicate/replayed event ID is rejected;
- a stale source/page hash cannot be approved;
- concurrent review events cannot race a state transition;
- reviewer cannot directly UPDATE/DELETE historical ReviewEvent rows.

### 10.2 Rights and retrieval

- public retrieval rejects any source without public-display permission;
- model-prompt retrieval rejects any source without prompt permission;
- embedding projection rejects any source without embedding permission;
- rights expiry immediately blocks new retrieval;
- revocation invalidates all derived projection versions;
- public bucket misconfiguration is detected as a release-blocking failure;
- a signed URL expires and is never stored as permanent source identity.

### 10.3 Provenance and integrity

- same bytes with different edition metadata create one immutable byte object but distinct edition/source-use records;
- changed bytes create a new source revision;
- a source URL returning different bytes does not overwrite old source;
- page image hash change invalidates page review;
- OCR output change creates a new extraction version;
- source hash alone never marks publisher authenticity as verified;
- page number without source_id/edition_id is rejected;
- OCR confidence cannot promote a claim;
- third-party metadata cannot become PRIMARY_NCTB.

### 10.4 Extraction and resource safety

- malformed PDF, encrypted PDF, huge page count, decompression bomb, image bomb and deeply nested objects run only in isolated worker;
- parser wall-time/CPU/memory/disk bounds are enforced;
- PDF embedded actions/links cannot trigger outbound network fetch;
- DOCX ZIP entry count, expanded bytes and compression ratio are bounded;
- OCR page pixel count and DPI are bounded before raster allocation;
- cancellation confirms worker process exit;
- extraction logs never contain full source text.

### 10.5 Retrieval projection consistency

- only eligible registry evidence appears in projection;
- each chunk carries registry source/evidence IDs and digest;
- projection job is idempotent by source/evidence revision;
- duplicate events do not duplicate chunks;
- failed projection can be retried without changing registry state;
- revoked/expired rights are removed within an approved maximum propagation interval;
- a stale index version is detectable and fails closed for high-risk claims.

These are acceptance requirements, not executed tests.

---

## 11. Observability and operational controls

Record structured, content-minimized fields:
- run_id;
- source_id / edition_id;
- source_sha256 and page_hash;
- extraction_run_id;
- parser/OCR model version;
- registry_revision;
- review_event_id;
- actor UUID and role ID;
- transition policy version;
- RAG projection version;
- rights operation and decision;
- worker CPU/wall/RSS/output bytes;
- cancellation/termination status.

Do not log:
- full textbook passages;
- full learner questions;
- access tokens or signed URLs;
- private source bytes;
- OCR raw page content.

Required alerts:
- source hash mismatch;
- unauthorized state-transition attempt;
- stale reviewer role;
- review-event replay;
- rights expiry/revocation;
- projection lag or stale digest;
- extraction worker OOM/timeout;
- private object accessed through unexpected public route.

---

## 12. Decisions and evidence still missing

| Item | Current state |
|---|---|
| Canonical registry logical schema | Specified in doc 147; not machine-implemented |
| Threat model and abuse cases | Specified in doc 148; controls not implemented |
| Current RAG local schema | Source inspected |
| Current API registry routes | None found in inspected api/index.py |
| Current Supabase registry tables | Not found in inspected repository migrations |
| Actual live Supabase schema/grants/RLS | NOT INSPECTED |
| Supabase Storage buckets/policies | NOT INSPECTED |
| Production SQLite path/persistence | UNKNOWN |
| All RAG import/call sites across deployed build | Further call-site audit required |
| Reviewer identity/role provider | Not selected/implemented |
| Rights/legal approval | Not obtained |
| OCR worker implementation/deployment | Not established |
| Registry SQL/JSON schema | Not implemented |
| RLS/pgTAP/security tests | Not implemented/run |
| RAG projection shadow comparison | Not run |
| Production release | NOT APPROVED |

---

## 13. Recommended next research sequence

1. Complete repository-wide RAGKnowledgeBase/PDFKnowledgeIngestion import and call-site tracing, including tests, scripts, workers and build packaging.
2. Inspect the actual connected Supabase project read-only: table inventory, columns, constraints, grants, RLS, policies, functions, Storage buckets and object policies. Do not mutate it.
3. Compare live database state with every committed migration; report drift without applying migrations.
4. Define the exact role/claim model for source custodians, Physics/Bangla/metrology/rights reviewers and extraction workers.
5. Formalize operation-specific rights decisions and downstream takedown graph.
6. Convert doc 147 into a machine-readable schema design and migration dependency graph; do not yet write SQL migration files.
7. Design transactional outbox/projection consistency and revocation propagation.
8. Only after evidence and owner approval, prepare additive SQL and RLS tests.

**Do not begin with a new RAG engine or an immediate migration.** The correct next action is read-only live-schema and call-site verification.

---

## 14. References

### Repository sources

- [RAGKnowledgeBase](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/src/engines/rag_knowledge_base.py)
- [PDFKnowledgeIngestion](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/src/engines/pdf_knowledge_ingestion.py)
- [UniversalKnowledgeIngestion](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/src/engines/universal_knowledge_ingestion.py)
- [EvidenceVerifier](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/src/engines/evidence_verifier.py)
- [ClaimEvidenceAuditor](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/src/engines/claim_evidence_auditor.py)
- [GlobalCore](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/src/engines/global_core.py)
- [API](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/api/index.py)
- [RAG tests](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/tests/test_rag_knowledge_base.py)

### Platform/security references

- Supabase RLS: https://supabase.com/docs/guides/database/postgres/row-level-security
- Supabase securing data: https://supabase.com/docs/guides/database/secure-data
- Supabase Storage access control: https://supabase.com/docs/guides/storage/security/access-control
- PostgreSQL row security: https://www.postgresql.org/docs/current/ddl-rowsecurity.html
- PostgreSQL CREATE POLICY: https://www.postgresql.org/docs/current/sql-createpolicy.html

**Final status:** IN_RESEARCH / DRAFT. The existing RAG layer is classified as a retrieval projection, not an authoritative curriculum evidence registry. The integration boundary, authorization requirements and additive migration sequence are specified; live schema, storage and deployment verification remain open. No code, tests, dependencies, database, merge or deployment changed.


---

## 15. Runtime reachability correction — Batch 146 source call-graph expansion

A deeper call-site trace adds an important qualification to section 3.1.

### 15.1 Retrieval is indirectly reachable from lesson generation

Although api/index.py does not directly import RAGKnowledgeBase or expose a dedicated upload/review route, the normal lesson path is:

1. POST /api/lesson
2. _create_lesson()
3. QuestionRouter.understand()
4. TaskPlanner.plan()
5. ExecutionOrchestrator.execute()
6. GlobalCore.route(subject, capability, payload)
7. Subject engine's SourceGroundedSubjectEngine._search_knowledge()
8. RAGKnowledgeBase().retrieve(query, subject, limit=20)
9. Retrieved chunk text/citations return as engine result
10. execution result is formatted into engine_context for AIEngine.generate_lesson()

Therefore the statement “no API registry route” must not be interpreted as “RAG cannot affect lesson generation.” The shared RAG retrieval path is indirectly reachable through a planned subject-engine knowledge_search action for subjects whose QuestionRouter contract permits that capability.

The route contract table is asymmetric: knowledge_search is explicitly declared for many subjects but not for every subject (for example, Physics, Mathematics and Chemistry currently use domain_query plus their named calculations). A subject engine may declare knowledge_search while the router contract does not allow the LLM router to select it for that subject. This mismatch should be reconciled as part of the call-site audit, not by broadening all contracts automatically.

### 15.2 High-priority rights and provenance implication

SourceGroundedSubjectEngine._search_knowledge() combines:
- in-memory passages with an authorized review record; and
- shared persistent RAG chunks whose review_status is approved.

It then returns the matched passage text and citation metadata. The lesson API passes execution context into lesson generation. Thus, if the shared RAG store contains approved chunks, those chunks may be included in an external model prompt through the lesson-generation flow.

This creates a high-priority operation-specific rights gate requirement. Before any chunk is returned to the lesson context, the future projection adapter must check whether the exact source revision permits external model prompting. “Approved” or “reviewed” is not that permission.

No evidence was obtained that the production RAG database currently contains textbook content. The risk is a reachable data path, not a claim about current stored contents.

### 15.3 In-memory reviewer authorization is also default-deny

SourceGroundedSubjectEngine defaults reviewer_authorizer to None, and review_passage() rejects review when no authorizer is configured. GlobalCore supports injecting a reviewer authorizer, but get_global_core() creates the default GlobalCore without one.

This is a sound default-deny behavior for the in-memory passage review API. It does not secure RAGKnowledgeBase.review_document(), which remains a separate local method with caller-supplied reviewer text and no actor-role validation.

### 15.4 Import/call-site classification after trace

| Component | Runtime path found | Current classification |
|---|---|---|
| RAGKnowledgeBase | imported by SourceGroundedSubjectEngine and rag_reasoning; subject engine calls retrieve during knowledge_search | lesson-context retrieval reachable; no canonical registry gate |
| PDFKnowledgeIngestion | class + tests; no production route/import found in the inspected source set | not established as production ingestion path |
| UniversalKnowledgeIngestion | class + tests; no API/engine route found in the inspected source set | local repository ingestion utility, not learner upload |
| RAG document ingestion/review | class methods and tests; no API upload/review route found | callable local/service method; production operator path unknown |
| SourceGroundedSubjectEngine in-memory review | engine method; reviewer authorizer defaults to None; default GlobalCore does not inject one | default-deny review; not durable registry |
| EvidenceVerifier / ClaimEvidenceAuditor | independent utility modules; no curriculum registry transition call found in inspected call graph | lexical/integrity diagnostics only |

**Correction to section 12:** “Current API registry routes: none found” remains accurate. Add: “RAG retrieval: indirectly reachable from lesson generation via subject-engine knowledge_search; source ingestion/review API: not found.”

### 15.5 Required immediate control sequence

1. Read-only determine whether production RAG storage exists and whether it contains any content; do not dump passages.
2. Enumerate document metadata only: content hash, filename/title, subject, byte size, status, upload date, and count; redact paths and user content.
3. Classify all existing approved records as LEGACY_RAG_APPROVED_UNCLASSIFIED until provenance and operation-specific rights are verified.
4. Temporarily disable only the unverified curriculum/RAG projection path if rights cannot be established; do not break domain_query or deterministic subject calculations.
5. Add a registry-backed eligibility check before any retrieved chunk is added to lesson model context.
6. Keep the current retrieval path in shadow comparison until registry projection and rights revocation behavior are proven.

No production RAG store was inspected, changed or disabled during this audit.


### 15.6 Final 25-engine reachability correction

A further parity check across all 25 engine modules confirms each dedicated engine subclasses SourceGroundedSubjectEngine. That base class declares both:
- domain_query → loader=self._search_knowledge;
- knowledge_search → loader=self._search_knowledge.

QuestionRouter's contract table declares domain_query for all 25 subject engines. It declares the separate knowledge_search capability for 22 of 25, omitting Mathematics, Physics and Chemistry. However, that omission does **not** prevent RAG retrieval for those three subjects: their domain_query capability uses the exact same _search_knowledge handler.

**Correct final finding:** shared RAG retrieval is reachable through the lesson-generation route for all 25 subject engines whenever the validated route executes domain_query (or knowledge_search where declared). The 22/25 difference is a capability-label/route-contract distinction, not a retrieval coverage restriction.

Consequences:
- do not claim only 22 subjects can retrieve shared RAG;
- do not treat the absence of a knowledge_search label as evidence that a subject is isolated from RAG;
- the registry-backed rights/claim eligibility gate must cover domain_query and knowledge_search uniformly;
- lesson-context audit must inspect both capability IDs and their shared handler implementation;
- if RAG retrieval is disabled or gated, preserve the subject's non-RAG calculation capabilities and response generation.

This is source-level reachability only. It does not prove the live RAG database has documents, nor that every route chooses domain_query in every request.
