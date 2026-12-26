# Shared RAG Integration, 25-Engine Call-Site & Evidence-Flow Audit

**Document ID:** MINDLOOM-ARCH-RAG-169  
**Research batch:** 166  
**Status:** IN_RESEARCH / DRAFT — source-derived audit of `main` at `56bb17cee4f6416a10aa33e1bd8664a921ac86aa`; not an approved production design  
**Documentation branch:** `docs/mindloom-architecture-plan`  
**Scope:** Trace the shared RAG lifecycle from the 25 Subject Engines through Global Core, routing, evidence output, ingestion, review, storage, dependencies and tests. This batch changes documentation only.

## 1. Executive finding

The current repository has a real shared RAG retrieval path inherited by all 25 dedicated Subject Engines. The 25 engine modules import `SourceGroundedSubjectEngine`; that base declares both `domain_query` and `knowledge_search`, and its shared handler calls `RAGKnowledgeBase().retrieve(query, self.subject_id, limit=20)`. The Global Core also exposes all 25 dedicated engine factories and lazily routes capability execution.

That is meaningful integration, but it is not a complete production knowledge lifecycle. The audit found five separate boundaries that must not be conflated:

1. **Engine inheritance/retrieval reachability:** present in source for all 25 engines.
2. **Shared database ingestion:** present as a programmatic Python method accepting bytes; not evidence of a learner-facing upload endpoint.
3. **Authenticated review:** not enforced by the shared SQLite review method; reviewer identity is caller-supplied text.
4. **Durable, tenant-safe storage:** not established; default RAG store is a local SQLite file.
5. **Evidence-to-lesson correctness:** retrieval emits provenance and review metadata, but retrieval overlap and human approval do not establish factual truth or prove the lesson generator uses citations correctly.

Therefore, the accurate status is **25-engine shared retrieval inheritance: source-confirmed; 25-engine end-to-end evidence-to-lesson validation: not demonstrated; production upload/review/storage: not ready**.

## 2. Source baseline and inspected files

Repository: `boni321th-cyber/MindLoom-user`  
Audited source ref: `main`  
Audited main SHA: `56bb17cee4f6416a10aa33e1bd8664a921ac86aa`

Inspected source and tests:

- `src/engines/global_core.py`
- `src/engines/source_grounded_subject_engine.py`
- `src/engines/rag_knowledge_base.py`
- `src/engines/rag_reasoning.py`
- `src/engines/knowledge_retriever.py`
- `src/engines/pdf_knowledge_ingestion.py`
- `src/engines/question_router.py`
- `src/engines/engine_registry.py`
- all 25 files named `src/engines/*_engine.py` for the canonical Subject Engine set
- `tests/test_rag_knowledge_base.py`
- `tests/test_global_core_manifest.py`
- `docs/SUBJECT_ENGINE_EXECUTION_MATRIX.md`
- `requirements.txt`
- `api/index.py` route source inspection

The recursive Git tree was complete (`truncated=false`) and contained 226 entries. The 25 dedicated engine modules and the shared RAG modules listed above were present.

## 3. Exact 25-engine integration inventory

Every engine below imports and subclasses `SourceGroundedSubjectEngine`. Each therefore inherits the same source-passage lifecycle, `domain_query` and `knowledge_search` declarations, and shared-RAG retrieval call in the base class. This avoids 25 independent RAG implementations.

| # | Subject Engine | Module | Shared base |
|---:|---|---|---|
| 1 | Mathematics | `mathematics_engine.py` | `SourceGroundedSubjectEngine` |
| 2 | Physics | `physics_engine.py` | same |
| 3 | Chemistry | `chemistry_engine.py` | same |
| 4 | Biology | `biology_engine.py` | same |
| 5 | Statistics | `statistics_engine.py` | same |
| 6 | Geography | `geography_engine.py` | same |
| 7 | History | `history_engine.py` | same |
| 8 | Economics | `economics_engine.py` | same |
| 9 | ICT | `ict_engine.py` | same |
| 10 | English | `english_engine.py` | same |
| 11 | Bangla | `bangla_engine.py` | same |
| 12 | Astronomy | `astronomy_engine.py` | same |
| 13 | Electronics | `electronics_engine.py` | same |
| 14 | Music | `music_engine.py` | same |
| 15 | Computer Science | `computer_science_engine.py` | same |
| 16 | Business Management | `business_management_engine.py` | same |
| 17 | Accounting & Finance | `accounting_finance_engine.py` | same |
| 18 | Psychology | `psychology_engine.py` | same |
| 19 | Sociology & Anthropology | `sociology_anthropology_engine.py` | same |
| 20 | Political Science | `political_science_engine.py` | same |
| 21 | Philosophy & Ethics | `philosophy_ethics_engine.py` | same |
| 22 | Law | `law_engine.py` | same |
| 23 | Engineering | `engineering_engine.py` | same |
| 24 | Health & Sports Science | `health_sports_science_engine.py` | same |
| 25 | Arts & Design | `arts_design_engine.py` | same |

**Evidence limit:** this is a static inheritance/call-path finding. It does not mean all 25 paths have an independent integration test. The inspected RAG test suite contains one direct Subject Engine → shared database test using ICT. The subject-engine execution matrix's 55 deterministic calls are not 55 RAG lifecycle tests.

## 4. Runtime call graph

Observed shared retrieval path:

1. A caller invokes `GlobalCore.route(subject, capability, payload)`.
2. Global Core normalizes aliases, selects one of the 25 factories and lazily caches the Subject Engine.
3. The engine inherits `SourceGroundedSubjectEngine`.
4. The base capability loader maps both `domain_query` and `knowledge_search` to `_search_knowledge`.
5. `_search_knowledge` checks the query type, emptiness, 4,096-character bound and searchable terms.
6. It searches the engine instance's in-memory approved passages.
7. It creates a new `RAGKnowledgeBase()` and retrieves up to 20 shared-store matches scoped to the engine subject (plus `general` documents).
8. It combines shared and in-memory passages, creates citation metadata, and returns evidence status, matches, provenance and a warning when no approved evidence is found.

The shared store is therefore called from the inherited base, not separately from 25 wrappers and not directly from Global Core.

### Important distinction: two review stores

- The Subject Engine base has an in-memory `_knowledge` dictionary and `review_passage()`. It has a configurable reviewer-authorizer callback; default is deny.
- `RAGKnowledgeBase` has SQLite `documents` and `chunks` tables and `review_document()`. That method currently accepts a reviewer string and rationale and writes them to the database without an injected authorization callback.

Global Core injects its authorizer into the Subject Engine base when a runtime engine is first routed. The callback signature includes subject, reviewer, passage ID, approval decision and rationale. This protects the in-memory review method when configured. **It does not authorize calls to `RAGKnowledgeBase.review_document()`.** These are distinct code paths and the first must not be treated as protection for the second.

## 5. Retrieval and evidence semantics

### Observed strengths

- The SQLite schema separates documents and chunks and keeps review state on chunks.
- New documents and chunks start in pending-review state.
- Retrieval filters to `review_status='approved'`.
- Subject-specific retrieval includes only that subject and `general`; this supports deliberately shared general sources without exposing another subject's private scoped material through the ordinary subject filter.
- FTS5 is used when available, with a lexical fallback.
- Results include title, filename, locator, document hash, reviewer and review timestamp.
- `SourceGroundedSubjectEngine` does not auto-approve extracted pages and carries provenance into citation records.
- The response explicitly states that attribution and content integrity are not proof of factual truth.

### Critical limitations

1. **Review is not authentication.** A string such as `"reviewer"` is not an authenticated identity. The shared SQLite method has no server-side authorizer or permission context.
2. **Review is document-wide.** `review_document()` approves or rejects every still-pending chunk for a document. There is no demonstrated claim-level verification or partial-chunk approval workflow in this method.
3. **Approval is not correctness.** A human review event must record what was checked, reviewer authority, source rights, edition/freshness, subject suitability and claim scope. Even then, approval is a governance decision, not a universal truth score.
4. **Retrieval score is not confidence.** FTS rank or lexical overlap is relevance evidence only. It must not be surfaced as factual confidence.
5. **No source conflict resolution.** `rag_reasoning.compare_evidence()` flags a narrow set of possible numeric/negation conflicts using lexical overlap. It is a warning heuristic, not a contradiction solver, chronology resolver or domain verifier.
6. **Context truncation can lose provenance.** `SharedRAGReasoner` caps concatenated context at 12,000 characters; a downstream consumer must receive the exact citation-to-text mapping and truncation state, not a free-standing text string.
7. **Citation propagation to final lesson is unproven.** This batch confirms retrieval returns citation objects. It does not establish that every answer/lesson route preserves claim-level citation IDs through generation, verification, UI rendering and learner-visible correction.
8. **Duplicate ingestion identity is global by content hash.** The document ID is the payload SHA-256. Re-uploading identical bytes under another subject returns the existing document and does not update its subject. This can create subject-ownership ambiguity if one identical document is intentionally assigned to multiple subject scopes. The intended ownership/association model must be explicit.
9. **General scope is intentionally broad but needs policy.** A `general` document is visible to all subject searches. That is useful only if its source rights, tenant visibility and subject suitability are explicitly governed.

## 6. Parser and ingestion call-site reconciliation

Two separate PDF ingestion implementations exist:

- `RAGKnowledgeBase.ingest(filename, payload, subject, title)` accepts bytes and supports PDF, DOCX, TXT and Markdown before chunking into SQLite.
- `PDFKnowledgeIngestion.ingest(file_path, ...)` reads a local PDF path and returns page extraction records; `SourceGroundedSubjectEngine.ingest_document_result()` can convert those records to in-memory pending passages.

These are not one unified parser contract. They have different limits, error behavior, supported formats and storage destinations. The RAG path's parser limits are mostly logical post-parse limits; the local PDF path has its own signature/encryption/page/per-page limits. Neither implementation proves process-level CPU/RSS/time/network isolation.

The inspected `api/index.py` source did not establish a learner upload endpoint or a route calling `RAGKnowledgeBase.ingest`, `pending_documents`, `pending_chunks` or `review_document`. The current browser UI source was not evidence of a production upload lifecycle. Thus byte ingestion is a programmatic library API, not a proven user-facing product flow.

## 7. Storage, deployment and dependency boundary

- Default database path: `data/knowledge/mindloom_rag.sqlite3`, overridable by `MINDLOOM_RAG_DB`.
- SQLite uses WAL and a 30-second busy timeout. The Python lock is instance-local; each subject retrieval constructs a new RAGKnowledgeBase object, so it is not one process-wide lock across all engine instances.
- This is local filesystem persistence, not a durable shared database contract. A Render Free ephemeral filesystem cannot be treated as durable learner knowledge storage.
- `requirements.txt` inspected on main does not declare `pypdf` or `python-docx`, although the parser imports them lazily. A passing local test environment or installed transitive package does not prove production availability.
- The architecture's previously documented Supabase Storage and R2 investigations remain separate from this SQLite implementation. No evidence in this call path binds uploaded object identity, tenant ownership, upload-intent state, object retention or deletion to RAG document rows.

**Architecture consequence:** the 25 engines should depend on a storage-neutral knowledge interface, not directly instantiate a filesystem-backed SQLite implementation inside the retrieval handler. The interface must make tenant, subject scope, evidence status, provenance, cancellation/deadline and failure state explicit. Storage adapter choice is a deployment decision gated by durability, quota, privacy, recovery and cost evidence.

## 8. Routing and contract parity finding

The inherited base declares `knowledge_search` for all 25 engines. The inspected `question_router.py` has a manually maintained `_ENGINE_CONTRACTS` table. It lists `knowledge_search` for 22 subjects but not Mathematics, Physics or Chemistry, whose entries contain only `domain_query` plus their deterministic capabilities.

This is a second source of truth and a route-parity gap. Direct `GlobalCore.route()` can execute inherited `knowledge_search` for those engines, but a caller path gated by `QuestionRouter._ENGINE_CONTRACTS` may reject or fail to plan that same capability. This is not evidence that the direct Global Core path is broken; it is evidence that the capability contract is not consistently generated or consumed across all routes.

Required architecture rule: one canonical typed capability manifest must define capability ID, subject eligibility, input/output schemas, evidence requirements, permissions, dependency profile and route availability. QuestionRouter, Global Core, validators, lesson planners and tests must consume or generate from that source; do not hand-maintain parallel allowlists.

## 9. Test coverage: what is and is not proven

The inspected `tests/test_rag_knowledge_base.py` covers:
- empty store and no seeded content;
- pending-review default and explicit review;
- general-document retrieval;
- provenance/citation generation through SharedRAGReasoner;
- one ICT engine reading the shared database;
- separate ICT and Computer Science scopes;
- a narrow negation-conflict signal;
- idempotent duplicate upload;
- non-bytes, file-size, missing-filename and query-length validation.

It does **not** establish:
- authenticated reviewer identity or reviewer-role authorization;
- tenant isolation or cross-user data access control;
- all 25 Subject Engine retrieval paths;
- all 25 subject-to-general scope rules;
- API upload authorization and request-size enforcement;
- safe parsing of hostile PDF/DOCX/ZIP/XML structures;
- hard CPU/RSS/time/temp-disk/network isolation;
- production parser dependency availability;
- durable storage on Render or any connected provider;
- upload-intent/Storage/Postgres reconciliation;
- deletion, retention, export or backup recovery;
- claim-level citation preservation into final lessons;
- factual correctness or learner outcomes.

No tests were run in this documentation batch.

## 10. Corrected target architecture contract

Keep one shared knowledge service and 25 subject-specific consumers. Do not create 25 RAG databases or 25 parsers.

The target boundary should be:

```text
Learner / trusted curator
       |
Authenticated API + tenant/subject authorization
       |
Upload intent + durable object storage (quarantine)
       |
Admission validation -> isolated parser -> normalized source records
       |
Knowledge service (canonical document/chunk/evidence registry)
       |                         |
Human review + source rights     Evidence verification
       |                         |
Approved evidence index <--------+
       |
Subject-scoped retrieval interface
       |
25 Subject Engines (shared adapter; subject-specific policy)
       |
Global Core plan + domain verification
       |
Claim-to-source provenance envelope
       |
Teaching Delivery / learner-visible citations and limitations
```

This is a boundary diagram, not a claim that the components currently exist or that a provider has been selected.

### Required interface invariants

- The subject engine passes a normalized subject ID and authenticated tenant context; caller-supplied reviewer labels never grant authority.
- A knowledge document has a stable identity distinct from a tenant/subject association. Identical bytes may have multiple authorized subject associations without mutating the original document's ownership.
- Upload, parser validation, source-rights review, human approval, factual verification and retrieval eligibility are separate states.
- Retrieval returns typed evidence objects with immutable document/chunk hashes, source locator, source edition/date, tenant and subject scope, rights status, review actor/authority, review rationale, verification state, freshness and limitations.
- No evidence is not a parser error and must not trigger fabricated citations. It must produce an explicit no-evidence state and use a separately approved non-source-grounded teaching policy if one exists.
- Retrieval rank is relevance metadata only. Verification state is separately represented.
- A final lesson claim must refer to exact evidence IDs or be labelled unsupported/qualified. Context strings without citation bindings are insufficient.
- All adapters must fail closed on unknown tenant, subject scope, revoked approval, expired rights, unavailable durable storage or malformed provenance.
- Delete/revoke must remove or invalidate retrieval eligibility across every index/cache and preserve only the legally required audit record.

## 11. Decisions and unresolved questions

| ID | Finding / decision | Status |
|---|---|---|
| RAG-166-01 | Reuse one shared knowledge retrieval service across all 25 engines. | Confirmed architecture direction |
| RAG-166-02 | Static inheritance confirms all 25 have the shared retrieval hook. | Source-confirmed; end-to-end tests incomplete |
| RAG-166-03 | Do not treat Global Core's in-memory reviewer callback as authorization for SQLite review. | Required security correction |
| RAG-166-04 | Do not treat caller-supplied reviewer strings as authenticated identity. | Required security correction |
| RAG-166-05 | Replace direct SQLite construction inside the engine base with a storage-neutral injected interface. | Proposed; implementation not approved |
| RAG-166-06 | Generate router/validator/planner capability parity from one canonical manifest. | Required consistency rule |
| RAG-166-07 | Reconcile or retire duplicate PDF parser paths only after capability and data migration analysis. | Open |
| RAG-166-08 | Decide tenant/subject association semantics for identical document hashes. | Open |
| RAG-166-09 | Decide whether general documents are global, tenant-shared or explicitly opted-in per subject. | Open |
| RAG-166-10 | Select durable storage only after live quota, access, recovery and cost checks. | Open |
| RAG-166-11 | Define source-rights, edition freshness, review role and claim-verification state model. | Open |
| RAG-166-12 | Prove evidence IDs survive the actual lesson generation path and render to the learner. | Open |

## 12. Acceptance criteria for closing the RAG architecture workstream

The RAG workstream is not complete until all are true:

1. One canonical knowledge interface and ownership model are documented.
2. All 25 Subject Engines are mapped to that interface and route availability is generated from canonical contracts.
3. Tenant, user, subject, general-scope and reviewer authorization semantics are explicit and testable.
4. Upload-intent, object-storage, parser, evidence registry, review, approval, revocation, retention and deletion states are consistent with the previously documented state machine.
5. Parser isolation and supported formats are justified against the actual deployment runtime and dependencies.
6. Evidence provenance is represented as typed objects and preserved from retrieval through claim verification, lesson generation and UI.
7. The distinction between human review, source rights, factual verification and retrieval relevance is enforced in state and output contracts.
8. All 25 engine paths have real integration tests using isolated stores and subject-scope fixtures; no dummy data or fake claims of correctness.
9. Negative tests cover unauthenticated review, cross-tenant access, wrong subject, revoked evidence, stale/unsupported source rights, no-evidence behavior and partial failure.
10. Storage durability, backup, recovery, deletion and quota behavior are demonstrated on the selected provider.
11. Dependency manifests and CI install the actual supported parser/runtime set; lazy imports are not accepted as readiness evidence.
12. Independent domain verification and claim-to-source acceptance tests pass for the supported subject/capability scope.

## 13. Next research batch

**Batch 167 — Canonical Knowledge Interface & Evidence-to-Lesson Provenance Contract.**

It must resolve the knowledge service's typed interface, document identity versus subject/tenant associations, evidence envelope, review/rights/verification state separation, canonical capability manifest parity, and the exact lesson-generation call graph. It must reconcile prior documents 147–165 rather than invent a second registry or upload state machine.

No source code, dependency, test, database, storage bucket, policy, account, merge or deployment was changed in Batch 166.
