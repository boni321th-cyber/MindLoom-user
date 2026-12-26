# 168 — Shared RAG Binary Ingestion & Local SQLite Boundary Correction Audit (Batch 165)

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 165 — reconcile shared RAG ingestion implementation with upload/parser architecture  
**Document ID:** MINDLOOM-RAG-INGESTION-168  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — current main-branch source and test inspection  
**Parent documents:** 153–167  
**Scope:** RAGKnowledgeBase byte-payload ingestion, PDF/DOCX parser behavior, SQLite durability, review identity, API/UI reachability, dependency declaration and corrections to prior upload-boundary claims.  
**Change type:** Documentation only. No code, dependency, database, file, test, account, merge or deployment changed.

---

## 0. Executive correction

A deeper current-main audit found an important implementation that must not be omitted:

**MindLoom has a shared RAGKnowledgeBase class that accepts in-memory byte payloads and can parse PDF, DOCX, TXT and Markdown into a local SQLite database.** It is not merely the local-path PDF/Markdown utilities described in earlier batches.

This changes the precision of the architecture assessment:
- There is a real programmatic document-ingestion API at the Python class level: RAGKnowledgeBase.ingest(filename, payload, subject, title).
- It is not a production browser upload pipeline: the inspected API has no upload route, and the inspected frontend page has no file-upload UI.
- The RAG database defaults to data/knowledge/mindloom_rag.sqlite3, which is a local filesystem path. The current Render Free service has an ephemeral filesystem, so this database is not durable across restart/redeploy/spin-down.
- The RAG extractor supports PDF and DOCX but has weaker and different controls from PDFKnowledgeIngestion. It accepts up to 50 MiB, 1,000 pages/sections and 25,000,000 extracted characters; PDF uses pypdf with strict=False; DOCX opens ZIP and python-docx.
- requirements.txt on main does not declare pypdf or python-docx, so runtime availability is not established by the declared dependency file.
- RAGKnowledgeBase.review_document accepts reviewer as a caller-supplied string; the class itself does not authenticate or authorize reviewer identity.
- The current tests validate local class behavior, not a real browser-to-Storage upload lifecycle, hostile-file parser isolation, or durable production persistence.

Therefore, prior statements that MindLoom has no document-ingestion implementation were too broad. The accurate statement is: **MindLoom has a local/programmatic shared RAG ingestion and SQLite review store, but no established production upload API/UI or durable hosted binary/document lifecycle.**

## 1. Exact source snapshot inspected

Repository: boni321th-cyber/MindLoom-user  
Branch: main  
Files:
- src/engines/rag_knowledge_base.py — blob SHA 744791a46bfcf80e1b333f552cb4c5c62e4240d0
- tests/test_rag_knowledge_base.py — inspected
- src/engines/pdf_knowledge_ingestion.py — blob SHA aad722d49aa082ad58e001528f6e25bf65778735
- src/engines/knowledge_retriever.py — blob SHA 6af4524c51e16bdfe4c6b65aad0a64da8a9df12e
- api/index.py — blob SHA c288ab37654eb93cd88c575644b135dcce62fdee
- app/page.tsx — blob SHA f7d68ad56c91dab01ecaef646b1252cc7ca33fc1
- render.yaml — blob SHA 02f46afd35cf1c6254127a2d6b5ea41846ce4f02
- requirements.txt — blob SHA 90fda6a87ec984f543e9f3d4bb28be4e973110d3

This is a source snapshot inspection. It does not prove what is installed or running in the live Render instance.

## 2. RAGKnowledgeBase: actual ingestion contract

The class declares:
- default SQLite database: data/knowledge/mindloom_rag.sqlite3, overridable by MINDLOOM_RAG_DB;
- 50 MiB maximum input payload;
- 1,000 page/section limit;
- 25,000,000 extracted-character limit;
- 1,200-character chunks with 160-character overlap;
- SHA-256 document and chunk identity;
- SQLite WAL mode, busy timeout and foreign keys;
- FTS5 where available, deterministic lexical fallback otherwise;
- documents start pending_review;
- chunks start review_status=pending;
- retrieval filters for approved chunks only.

The ingest method takes bytes directly, so it can be called programmatically by another Python component. That does not mean a browser can upload to it or that it persists binary originals: it parses the payload and stores extracted text/metadata in SQLite; no Storage object integration appears in this class.

## 3. Format-specific parser audit

### 3.1 PDF path

Observed:
- filename suffix .pdf selects PDF parser;
- imports pypdf.PdfReader lazily;
- constructs PdfReader(BytesIO(payload), strict=False);
- checks page count after constructing the reader;
- rejects over 1,000 pages;
- extracts text from every page;
- empty-text pages receive status ocr_required;
- no OCR provider is invoked here;
- page text is accumulated and checked against 25,000,000 total extracted characters after extraction;
- no PDF signature check is performed in extract_document before PdfReader;
- no explicit encrypted-PDF handling is present in this extractor;
- no object count, decoded stream, recursion, embedded attachment, active action, image pixel, CPU, RSS or wall-time limit is established.

**Risk:** the input cap and page-count cap do not bound all parser work. The page count check happens after reader construction. The aggregate extracted-character cap is checked after extraction has already occurred. This is not suitable as a hostile-document sandbox.

### 3.2 DOCX path

Observed:
- suffix .docx selects DOCX parser;
- opens ZIP archive from BytesIO(payload);
- computes sum of ZipInfo.file_size across entries;
- rejects when expanded_size exceeds 4 × MAX_EXTRACTED_TEXT_CHARS (100 MB);
- then calls python-docx Document(BytesIO(payload));
- extracts non-empty paragraph text;
- no explicit archive entry-count limit;
- no per-entry expansion-ratio limit;
- no path traversal/symlink/duplicate-name policy;
- no nested archive policy;
- no explicit XML external entity / external relationship / external URL policy;
- no macro or embedded OLE policy;
- no page/section mapping beyond paragraph index;
- extracted character limit is checked after extraction.

**Risk:** an aggregate expanded-size threshold alone is insufficient to bound archive entry count, decompression CPU, XML complexity, relationship handling or parser allocations. The archive is opened and then parsed without an isolated worker boundary.

### 3.3 TXT/Markdown path

Observed:
- suffixes .txt, .md and .markdown accepted;
- payload decoded as UTF-8 with BOM support;
- no explicit NUL/control-character, line-count or per-line limit in extract_document;
- extracted text aggregate cap applies after decoding;
- raw HTML/Markdown rendering safety is not handled in this extractor.

Text formats are the lowest-complexity candidate but still need request byte caps, strict decoding, safe display and prompt-injection data separation.

## 4. Persistence and durability boundary

The default path is relative: data/knowledge/mindloom_rag.sqlite3.

The class:
- creates parent directories automatically;
- creates/opens SQLite file locally;
- uses WAL mode;
- does not upload original binary payloads to Supabase Storage;
- does not write object keys or provider version IDs;
- does not define an independent backup/export/restore path;
- does not itself reconcile local SQLite state with a durable remote object store.

Render Free web services have an ephemeral filesystem. Local file changes are lost on restart, redeploy or spin-down. Therefore, a live instance using this default path cannot be treated as durable persistent knowledge storage.

This does not mean the class is unusable: it is suitable for controlled local use, tests and development workflows. It must not be represented as durable production persistence on the current Render Free service.

Source: https://render.com/docs/free

## 5. Review identity and authorization boundary

The class exposes review_document(document_id, approved, reviewer, rationale).

Observed behavior:
- reviewer and rationale are converted to strings and checked non-empty;
- reviewer is truncated to 160 characters;
- rationale is truncated to 1,000 characters;
- status is changed to approved or rejected;
- chunks and document state are updated in SQLite;
- no JWT, role, reviewer grant, tenant membership or external authorizer is checked inside this method.

The caller can therefore supply an arbitrary reviewer label if no trusted wrapper enforces identity. The test suite passes the literal reviewer string "reviewer" directly.

**Architecture rule:** reviewer identity must be established by a trusted API/service boundary and bound to a durable reviewer principal/grant. A string parameter is audit metadata, not proof of authorization. Do not expose this method directly to a browser or treat its reviewer argument as authenticated identity.

The existing curriculum evidence registry and reviewer-authorization design should be the authority for any production approval transition.

## 6. API and frontend reachability

### API
A source scan of api/index.py for UploadFile, File, multipart, request.body, request.stream, upload and ingest returned no upload or ingestion route references.

The API uses FastAPI and has request models for lessons/voice/assessments; no production document upload endpoint was established in the inspected source.

### Frontend
The inspected app/page.tsx did not contain file-input, FormData, FileReader, upload or knowledge-ingestion UI references.

Therefore:
- the RAG class is programmatically callable inside Python;
- it is not exposed by a demonstrated public upload endpoint;
- no learner-facing upload workflow was found in the inspected page;
- no authenticated upload intent or quota reservation is connected to it.

## 7. Dependency declaration mismatch

The inspected requirements.txt does not list:
- pypdf;
- python-docx.

Both are imported lazily in RAGKnowledgeBase.extract_document. Their presence in a developer machine, test environment or transitive dependency set cannot be inferred from source imports. A production runtime that attempts these paths may return ImportError unless those packages are installed through some other declared build mechanism.

Do not add these dependencies automatically. First resolve:
- whether PDF/DOCX are in the first supported product scope;
- parser isolation and resource budget;
- exact versions and vulnerability/update policy;
- whether the free deployment can host them safely;
- independent correctness corpus and expected outputs.

## 8. Existing tests: what they prove and do not prove

tests/test_rag_knowledge_base.py uses tempfile.TemporaryDirectory and constructs RAGKnowledgeBase against a local SQLite path.

The tests cover:
- empty database and no seeded content;
- pending-review default;
- manual review transition;
- retrieval of approved chunks;
- shared use by a subject engine;
- subject scope;
- simple potential negation conflict;
- duplicate payload idempotency;
- payload type and byte-size validation;
- filename requirement;
- query length and empty query handling.

The inspected test file does not demonstrate:
- PDF/DOCX hostile fixture validation;
- pypdf/python-docx declared runtime dependency readiness;
- process/container isolation;
- CPU/RSS/wall-time termination;
- ZIP expansion-ratio or entry-count bounds;
- PDF active-content detection;
- network-denial/SSRF protection;
- durable remote Storage object integration;
- API auth/tenant authorization for upload;
- reviewer identity authentication;
- Render restart/deploy durability;
- backup and restore.

A test that passes on a temporary SQLite database is not proof of a durable hosted ingestion service.

## 9. Corrections to previous architecture claims

1. **Correction:** Batch 161's statement that PDF ingestion only reads local paths is true for PDFKnowledgeIngestion but incomplete for the repository as a whole. RAGKnowledgeBase accepts bytes and extracts PDF/DOCX/TXT/Markdown.
2. **Correction:** MindLoom does have a shared programmatic ingestion class and SQLite review store. It is not accurate to say there is no document-ingestion implementation at all.
3. **Still accurate:** no production browser upload UI or API route was established in the inspected main branch.
4. **Still accurate:** no Supabase Storage upload lifecycle, durable binary object registry, quarantine bucket, parser sandbox or independent object backup was established.
5. **Still accurate:** Render Free's ephemeral filesystem means the default local SQLite RAG database is not durable across service restarts/redeploys/spin-down.
6. **New risk:** RAGKnowledgeBase's PDF/DOCX parser path has broader formats and larger limits than PDFKnowledgeIngestion but does not provide the stronger signature/page/encryption checks present in that utility. The two parser paths have inconsistent security/limits and should not both be wired to public upload.
7. **New risk:** review_document accepts a caller-supplied reviewer label without authenticating reviewer identity in the class.

## 10. Consolidated implementation status

| Capability | Current source evidence | Status |
|---|---|---|
| Programmatic shared RAG ingestion | RAGKnowledgeBase.ingest(bytes) | Present locally |
| PDF extraction in RAG path | pypdf, strict=False, up to 1,000 pages | Present, not isolated |
| DOCX extraction in RAG path | zipfile + python-docx | Present, not isolated |
| TXT/Markdown extraction | UTF-8 decode | Present locally |
| Local SQLite persistence | WAL database at relative path | Present locally; ephemeral on Render Free |
| Pending-review gate | Default pending_review/pending | Present locally |
| Authenticated reviewer identity | reviewer string only in class | Not established |
| Public API upload endpoint | No matching route in inspected api/index.py | Not established |
| Frontend upload control | No matching UI in inspected app/page.tsx | Not established |
| Supabase Storage binary persistence | No integration in class | Not established |
| Parser sandbox | No separate worker/runtime | Not established |
| Hard resource isolation | No per-job CPU/RSS/time/network limits | Not established |
| pypdf declared dependency | Absent from inspected requirements.txt | Not established |
| python-docx declared dependency | Absent from inspected requirements.txt | Not established |
| Independent object backup | Not established | Missing/unproven |

## 11. Required architecture resolution

Before any upload implementation:
1. Decide whether first release supports only TXT/Markdown or includes PDF/DOCX.
2. If PDF/DOCX are excluded on the $0 Render Free runtime, enforce the allowlist at both UI and server; do not leave class methods accidentally exposed.
3. Preserve RAGKnowledgeBase only as a local/programmatic engine until its persistence and authorization boundaries are resolved.
4. Reconcile its parser limits with PDFKnowledgeIngestion; choose one canonical parser contract rather than creating a third parser.
5. Keep SQLite local DB for development/tests only unless a durable supported volume/database is selected.
6. Bind reviewer identity to the trusted reviewer authorization layer; never trust a raw reviewer string.
7. Keep uploaded bytes, parser output, technical verification, rights review and curriculum approval as separate evidence layers.
8. Run real parser correctness/security tests only after choosing the exact supported formats and isolated runtime. No dummy tests.

## 12. Next sequence

1. Inspect all direct RAGKnowledgeBase call sites and all subject-engine shared-RAG hooks on current main; verify whether any runtime route can call ingest or review_document.
2. Inspect test and CI dependency installation to establish whether pypdf/python-docx tests are skipped, unavailable or installed transitively.
3. Reconcile the two PDF ingestion implementations and decide whether one should remain local-only.
4. Inspect Render's actual deployed commit/environment only through the connected Render account; do not infer runtime package state from requirements alone.
5. Produce a narrow, source-backed feature matrix for TXT/Markdown vs PDF/DOCX.
6. No parser dependency, route, frontend control, database or deployment change until a separate implementation batch is approved.

**Final status:** IN_RESEARCH / DRAFT. This batch corrects an incomplete prior source claim: shared RAG ingestion exists programmatically, but its binary parsers and local SQLite persistence do not constitute a secure, durable production upload feature. No implementation or deployment changed.
