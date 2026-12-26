# 155 — RAG Ingestion, Storage Ownership & API Boundary Audit (Batch 152)

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 152 — source-ingestion reachability, ownership and review boundary  
**Document ID:** MINDLOOM-RAG-OWNERSHIP-155  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — source-code and test-reference audit only  
**Parent documents:** 149–154, especially 151–153  
**Change type:** Documentation only. No API, engine, database, file, test, dependency, storage bucket, account, merge or deployment changed.

---

## 0. Executive result

This batch re-opened the exact source files behind the Batch 150 RAG reachability finding and traced the current API routes, Supabase REST call sites, ingestion adapters and their tests.

**Confirmed repository state:**
- The FastAPI application has 11 route decorators in the inspected `api/index.py`; none is a document upload, source ingestion, passage review, source approval, Storage upload or signed-download route.
- Supabase REST calls in the API target learning sessions, activity events, voice jobs, assessment questions and two RPCs. No `/storage/v1/` call or Storage bucket API is present in the inspected API file.
- `requirements.txt` contains 11 runtime dependencies and does not declare a Supabase SDK, boto3/AWS SDK or R2 client. The existing API uses Python's standard-library `urllib` for Supabase REST.
- `RAGKnowledgeBase` stores extracted chunks and metadata in local SQLite. It hashes the original bytes but does not persist the original binary object.
- `PDFKnowledgeIngestion` reads a local filesystem path and returns extracted pages; it does not persist a source object or write to the registry.
- `UniversalKnowledgeIngestion` reads local Markdown/text files under the repository knowledge directory; it is not a learner-upload service.
- RAG tests directly call the local SQLite methods. They do not prove a production upload route, Supabase Storage integration, tenant isolation, human reviewer authorization, object retention or backup recovery.

**Critical dormant-code finding:** `RAGKnowledgeBase.review_document()` accepts a free-form reviewer string and has a parent/child status inconsistency on repeat review. The method is not exposed through the inspected API, so this is not a confirmed public endpoint vulnerability; it is a correctness and authorization blocker if this adapter is reused.

The durable source registry and object-store integration remain unimplemented. Do not connect learner uploads to the current shared SQLite store.

## 1. Source files and immutable source references

| File | Blob SHA | Audited responsibility |
|---|---|---|
| `api/index.py` | `808cb69f474dcd10e5d2ab587dcc5e01ec721833` | API route and Supabase REST boundary |
| `src/engines/rag_knowledge_base.py` | `744791a46bfcf80e1b333f552cb4c5c62e4240d0` | Local SQLite RAG ingest/review/retrieve |
| `src/engines/pdf_knowledge_ingestion.py` | `aad722d49aa082ad58e001528f6e25bf65778735` | Local-path PDF extraction and optional OCR callback |
| `src/engines/universal_knowledge_ingestion.py` | `513e579853460be6a7b1bbe3d6d2859ebf061b52` | Local repository Markdown/text ingestion |
| `render.yaml` | `02f46afd35cf1c6254127a2d6b5ea41846ce4f02` | Render web service and environment-name declaration |
| `requirements.txt` | `90fda6a87ec984f543e9f3d4bb28be4e973110d3` | Runtime dependency declaration |
| `tests/test_rag_knowledge_base.py` | `dbffb46a792ac76e81a32c167ff6fa9030693fda` | Local RAG store tests |
| `tests/test_pdf_knowledge_ingestion.py` | `cf798dbfdac5e8aba7f68927a2ff1a8da3ba587b` | PDF parser tests |
| `tests/test_universal_knowledge_ingestion.py` | `7d79c870794a3003d6291adb5f28a93cb9ecf7ba` | Local knowledge-folder tests |

Blob SHAs identify the exact file content inspected. They are not claimed to be the branch HEAD commit.

## 2. API and Supabase call-site audit

### 2.1 Routes present in `api/index.py`

| Route | Purpose | Source-upload relevance |
|---|---|---|
| `GET /api/health/libraries` | Optional library readiness | None |
| `GET /api/health` | Service/engine health | None |
| `POST /api/lesson` | Generate lesson and optionally persist learner session | Not a file-upload route |
| `POST /api/lesson/voice` | Synchronous voice generation | None |
| `POST /api/lesson/voice/jobs` | Queue voice generation metadata/result | None |
| `GET /api/lesson/voice/jobs/{job_id}` | Poll voice job | None |
| `GET /api/progress` | Read learner progress | None |
| `PATCH /api/sessions/{session_id}/complete` | Complete learner session | None |
| `POST /api/assessment/generate` | Generate assessment | None |
| `POST /api/assessment/submit` | Submit assessment result | None |
| `GET /api/admin/overview` | Admin summary | None |

No inspected route accepts a document body, multipart upload, source ID, passage review action, object key, signed upload request or signed download request.

### 2.2 Supabase REST paths present

The inspected API's REST paths are:
- `/rest/v1/rpc/consume_rate_limit`;
- `/rest/v1/learning_sessions`;
- `/rest/v1/activity_events`;
- `/rest/v1/voice_generation_jobs`;
- `/rest/v1/assessment_questions`;
- `/rest/v1/rpc/record_assessment_result`;
- generic table helpers used by the above and admin reads.

No Supabase Storage endpoint (`/storage/v1/`) is called in `api/index.py`. The configured service key is used for server-side table/RPC operations such as rate limiting, voice jobs and admin reads; no object-store integration was found in this API source.

### 2.3 Dependency and deployment evidence

- `requirements.txt` lists FastAPI, Pydantic, Groq, dotenv, Uvicorn, edge-tts, Piper TTS, lameenc, miniaudio and Google GenAI.
- No Supabase Python SDK, boto3, AWS SDK or R2 client is declared.
- `render.yaml` declares Supabase URL, publishable key and service-role key environment variable names; it does not declare R2 account/bucket configuration.
- Environment variable names do not prove the corresponding live values are present, valid or attached to the current deployed service.

**Finding:** current application persistence is a limited Supabase REST integration for learner/session/assessment/voice metadata. It is not a general-purpose file/object-storage integration.

## 3. Ingestion adapters: what each one actually owns

### 3.1 `RAGKnowledgeBase`

**Storage**
- Defaults to `data/knowledge/mindloom_rag.sqlite3`, overridable by `MINDLOOM_RAG_DB`.
- Creates local SQLite tables `documents` and `chunks`, plus FTS5 where available.
- Uses SQLite WAL and a per-instance `RLock`.
- Does not write original uploaded bytes to a durable object store.
- Persists filename, title, subject, SHA-256, byte size, timestamps, document status and extracted chunk text.

**Ingestion bounds**
- Raw document maximum: 50 MiB.
- Page/section maximum: 1,000.
- Extracted text maximum: 25,000,000 characters.
- Supports PDF, DOCX, TXT and Markdown.
- PDF pages without extractable text are marked `ocr_required`; this method does not invoke the separate PDF OCR callback.
- DOCX expanded archive size is checked against four times the extracted-text limit.

**Ownership gaps**
- No `user_id`, `tenant_id`, owner, retention, deletion-request, rights-operation or object-store reference field exists in the local schema.
- One global database is shared by all Subject Engines.
- The document key is the raw-file SHA-256. The document row has one subject; duplicate bytes uploaded under a different subject are treated as already ingested and do not create a second subject association.
- Original bytes are not retained, so re-extraction with a new parser or source-page review requires the original file from an external source.

**Review boundary**
- `review_document(document_id, approved, reviewer, rationale)` accepts reviewer identity as a caller-supplied string.
- No authenticated principal, reviewer role grant, authorization receipt, expiry, separation-of-duties rule or append-only review event is checked by this method.
- Reviewer/rationale fields are stored on each chunk; no immutable decision history is maintained.

**Repeat-review inconsistency**
1. The method updates chunks only where `review_status='pending'`.
2. If no chunk was updated, it checks only whether the document exists.
3. If the document exists, it still updates the parent `documents.status` to the new requested status.
4. `retrieve()` filters on `chunks.review_status='approved'`; it does not also require `documents.status='approved'`.

Therefore, a second review call can change the parent document to rejected while previously approved chunks remain approved and retrievable. This is a source-level integrity defect in the local adapter. It is not shown to be reachable from a public API route.

### 3.2 `PDFKnowledgeIngestion`

- Accepts a local filesystem path, not an uploaded byte stream or object-store key.
- Requires a non-symlink regular file with a PDF signature.
- Maximum PDF size: 25 MiB.
- Maximum pages: 500.
- Maximum extracted/OCR text per page: 20,000 characters.
- A caller may inject an `ocr_page` callback; no built-in OCR worker, process boundary, timeout or cancellation guarantee is defined here.
- The method returns page text, page citations, source SHA-256 and an `ingested_not_verified` status; it does not persist the original PDF or extracted pages.
- The per-page cap permits up to 10,000,000 returned characters across 500 pages before Python object overhead. No separate aggregate-output cap is present in this class.
- OCR output is converted to string before truncation to 20,000 characters; a callback may therefore allocate a larger string before the page cap is applied.

The adapter is a local extraction helper, not a complete ingestion pipeline or a safe worker boundary.

### 3.3 `UniversalKnowledgeIngestion`

- Reads only local `.md` and `.txt` files under the repository's `knowledge/` root.
- Maximum individual file size: 2,000,000 bytes.
- Rejects absolute paths, parent traversal, symlinked path components and unsupported suffixes.
- Returns content chunks with file SHA-256, relative path, title/publisher/edition/source URL/page metadata and a metadata-derived review state.
- Its `teacher_verified`, `reviewed_by` and `reviewed_on` front matter is file metadata; it is not a cryptographic human identity or authenticated approval receipt.
- The result explicitly warns that ingestion, hashing and metadata do not prove factual correctness or teacher approval.
- `search()` walks local subject folders and calls `ingest_file()` on files during search; it is not a durable indexed remote store.
- No API route or Supabase Storage integration invokes this class in the inspected API path.

## 4. Existing tests: what they prove and do not prove

### 4.1 RAG tests

`tests/test_rag_knowledge_base.py` covers:
- empty local store;
- pending review before retrieval;
- explicit approval and retrieval;
- general subject sharing;
- subject scope for Computer Science and ICT;
- subject engine reading the same test SQLite store;
- reasoner provenance/citation behavior;
- duplicate byte upload idempotency;
- non-bytes, oversized payload and missing filename rejection;
- oversized/empty/punctuation-only queries.

It does not cover:
- reviewer authentication or role authorization;
- owner/tenant isolation;
- private learner uploads;
- immutable review-event history;
- re-review parent/child state consistency;
- multiple subject associations for identical source bytes;
- source binary retention or re-extraction;
- Storage bucket policies or signed URLs;
- object deletion/retention/backup;
- concurrent reviewer races;
- production Render or Supabase deployment.

### 4.2 PDF tests

`tests/test_pdf_knowledge_ingestion.py` covers non-PDF input, bad PDF signature, page-count bounds, missing dependency and scanned-page OCR-required behavior. It does not establish OCR worker isolation, callback timeouts, aggregate output bounds, adversarial PDF safety, peak RSS, cancellation or persistent source storage.

### 4.3 Local knowledge tests

`tests/test_universal_knowledge_ingestion.py` covers front matter, provenance/review metadata, lexical search, traversal/symlink rejection, unsupported PDF, empty query and explicit review metadata. It does not prove that metadata is a trusted human approval, nor that this local file-based path is available to learners in production.

### 4.4 Test execution status

This was a static source/test review. No tests were executed. Test references are not evidence of a passing CI run or target-image behavior.

## 5. Architecture implications and non-duplicating direction

1. Keep the existing local SQLite RAG implementation as a bounded development/test adapter only until a durable source owner is selected.
2. Do not expose `RAGKnowledgeBase.review_document()` through an API. Its caller-supplied reviewer string and repeat-review state inconsistency must be resolved by the canonical registry transition boundary, not by adding a second local authorization layer.
3. Do not route personal learner uploads into the shared Subject Engine SQLite corpus; there is no tenant/user isolation.
4. Do not create a second source-of-truth document table in Supabase or R2. Reuse the canonical registry model in docs 147–150 after live database inspection and owner approval.
5. The registry must store immutable source identity, edition/provenance, rights, owner/tenant, review events, object key/hash/size and retention/deletion state.
6. Original source bytes must be stored in a private object store; extracted text, chunks and embeddings are derived artifacts.
7. PDF/OCR parsing must execute in a bounded isolated worker. The local PDF helper's 500 × 20k per-page ceiling is not an aggregate memory or CPU budget.
8. Use a transactional outbox from Postgres to a rebuildable retrieval projection. Do not pretend Postgres and object storage share an atomic transaction.
9. The current local parser adapters should be reused only behind a common ingestion contract if their parser semantics, aggregate bounds, source locators and output shape are reconciled. Avoid parallel duplicate PDF parsers without a clear ownership reason.
10. Keep deterministic subject-engine calculations independent from knowledge-store availability. Missing or paused storage must not prevent formula/solver capabilities from operating.

## 6. Blockers

| Priority | Blocker | Why it matters |
|---|---|---|
| P0 | No production upload/ingestion/review API | No learner or curriculum ingestion lifecycle is reachable |
| P0 | No durable object-store adapter | Original source bytes cannot be reliably retained/reprocessed |
| P0 | No tenant/owner model in local RAG | Unsafe for private learner documents |
| P0 | Free-form reviewer string in local review method | No trusted reviewer identity boundary |
| P0 | Repeat-review parent/child state inconsistency | Rejected parent can retain retrievable approved chunks |
| P1 | No append-only review history | Cannot reconstruct who changed approval and why |
| P1 | No rights/edition/license metadata in local RAG schema | Not sufficient for official curriculum source governance |
| P1 | PDF aggregate output cap absent | Per-page cap does not bound total result memory |
| P1 | OCR callback has no execution isolation contract | Native/slow OCR may exceed API worker budget |
| P1 | Duplicate same-content/multi-subject association unsupported | One digest is bound to one subject row |
| P1 | No object orphan reconciliation/backup | Cross-store failure can leave missing or orphaned objects |

## 7. Evidence ledger

| Claim | Evidence | State |
|---|---|---|
| No upload/review API route in inspected FastAPI app | 11 route decorators in `api/index.py` | SOURCE_CONFIRMED |
| No Storage API call in inspected API file | Supabase REST call-site scan | SOURCE_CONFIRMED |
| No Supabase/R2 SDK dependency declared | `requirements.txt` | SOURCE_CONFIRMED |
| RAG is local SQLite | `DEFAULT_DB`, SQLite schema and connection code | SOURCE_CONFIRMED |
| Original binary not persisted by RAG ingest | `ingest()` hashes bytes and writes only document/chunk rows | SOURCE_CONFIRMED |
| Local RAG has no tenant/owner field | SQLite schema | SOURCE_CONFIRMED |
| Review identity is caller-supplied text | `review_document()` signature and body | SOURCE_CONFIRMED |
| Repeat-review parent/child mismatch is possible | update predicates and retrieval predicate | SOURCE_CONFIRMED |
| PDF helper lacks aggregate output cap | 500 page cap × 20k char/page; no aggregate counter | SOURCE_CONFIRMED |
| Tests prove local adapter only | Test setup uses temporary SQLite/local files | SOURCE_CONFIRMED |
| Production upload exists elsewhere | No such route found in inspected API; other uninspected service surfaces remain UNKNOWN | UNKNOWN |
| Live Supabase Storage buckets/policies/usage | No live account inspection | UNKNOWN |
| Live Render service matches repository blueprint | No correct MindLoom Render workspace connected | UNKNOWN |

## 8. Next sequence

1. Obtain explicit authorization and connect the correct MindLoom Supabase project for read-only inspection.
2. Inspect actual project identity, plan, database size/disk/RAM, Storage buckets/usage, RLS policies, default ACLs, backup/export state and pause status; never print secret values or learner file content.
3. Confirm whether any other frontend/backend service outside the inspected FastAPI route set provides uploads.
4. If no production ingestion path exists, design one adapter to the canonical registry rather than reviving local SQLite as a second source of truth.
5. Define the upload-intent → private object → quarantine → isolated parse → source review → outbox → retrieval projection lifecycle.
6. Add exact regression fixtures for re-review state integrity, reviewer authorization, owner isolation, binary hash/size verification and orphan reconciliation only after the owner approves implementation.
7. Measure parser aggregate CPU/RSS/output limits in the exact target worker image before selecting file/page caps.
8. Do not create buckets, SQL migrations, API routes, workers or tests until the storage provider and registry design are approved.

**Final status:** IN_RESEARCH / DRAFT. The inspected repository has local ingestion utilities and a local SQLite RAG adapter, but no production document-upload/approval route or Supabase Storage/R2 integration in the audited API path. Several dormant adapter gaps block safe reuse. No code, database, tests, dependencies, storage bucket, account, merge or deployment changed.


## 9. Frontend and product-documentation reconciliation

A recursive Git tree inspection of the exact documentation branch found 389 tracked tree entries and seven TypeScript/JavaScript files:
- `app/page.tsx`;
- `app/admin/page.tsx`;
- `app/layout.tsx`;
- `app/lesson-audio.mjs`;
- `app/lesson-audio.d.mts`;
- `lib/supabase.ts`;
- `next.config.ts`;
- `playwright.config.ts`;
- `app/tests/e2e/lesson-playback.spec.ts`.

The list contains eight files, not seven; all eight frontend/config/test files were included in the path inventory. The inspected UI sources establish:

- `app/page.tsx` contains email/password sign-in, lesson chat, subject selection, lesson board, voice controls and quiz controls. It has no `input type="file"`, `FormData` upload, document upload action or source-review form.
- `app/admin/page.tsx` loads an admin overview (students, sessions and activity); it has no document queue or source review controls.
- `lib/supabase.ts` only initializes the Supabase browser client from public URL/publishable-key environment variables; it does not implement Storage upload/download or review operations.
- The only API route surface remains the 11 routes inventoried in Section 2.

### 9.1 Documentation contradiction

`docs/RAG_KNOWLEDGE_BASE.md` (blob SHA `a63f85c68431bc1805c993311a8530947b1cbe18`) describes a **ডকুমেন্ট আপলোড** control and a seven-step upload/review workflow. It also states that upload/review controls remain available when the database is empty.

Those statements do not match the inspected frontend or API source. No such upload/review controls or endpoints were found in the exact branch. This is a user-facing documentation mismatch and must not be treated as a hidden or implemented feature.

The same document correctly warns that the SQLite knowledge space is shared and not multi-tenant, and says not to upload confidential student records until isolation is implemented. Preserve that warning.

`docs/PDF_OCR_INGESTION.md` correctly states that OCR is callback-driven and that extraction is not verification; it also says a later review workflow is required. No production review workflow is currently reachable through the audited UI/API.

### 9.2 Required documentation correction (not applied)

When documentation changes are approved, update `docs/RAG_KNOWLEDGE_BASE.md` to:
- label upload/review as a proposed/manual local-development capability only if that accurately matches the actual CLI/development workflow;
- remove claims that a user-facing upload control is currently available;
- distinguish local SQLite testing from deployed durable storage;
- explicitly state that Render Free cannot mount the persistent disk required by the generic container example;
- retain the multi-tenant/confidential-data warning;
- link to the future canonical registry/object-store design only after it is implemented.

No README product claim or UI code was changed in this audit.

## 10. Batch amendment and status

The frontend and documentation check strengthens the Batch 152 conclusion:

- No user-facing document upload or review workflow was found in the inspected frontend.
- The RAG design document describes controls that are not present in the audited branch.
- The local RAG store remains an internal adapter/test utility, not a reachable production learner-upload product feature.
- Do not tell learners or administrators that document upload/review is available until the UI, API, authorization, durable storage and reviewer workflow are implemented and tested.

The exact frontend and documentation files inspected:
- `app/page.tsx`: `983c3dc4b1a59227925fd49d77f3f2311cf7d7ba`
- `app/admin/page.tsx`: `72a731d31fe84626234aec804e6edec644ecff35`
- `lib/supabase.ts`: `5a5827b3fdd2d6b99dd7a8536661d03d854058c5`
- `docs/RAG_KNOWLEDGE_BASE.md`: `a63f85c68431bc1805c993311a8530947b1cbe18`

**Amended final status:** IN_RESEARCH / DRAFT. The upload/review product documentation is inconsistent with the current frontend/API source. No application code, tests, dependencies, database, storage bucket, account, merge or deployment changed.
