# Evidence, Rights, Optional Upload, Board/Voice & Revocation Architecture Closeout

**Document ID:** MINDLOOM-ARCH-EVIDENCE-201  
**Research batch:** 198  
**Status:** IN_RESEARCH / DRAFT — cross-layer policy decision proposal; no implementation  
**Code baseline:** main source tree at 56bb17cee4f6416a10aa33e1bd8664a921ac86aa  
**Parent documents:** 00-architecture-plan, 166–196, 198–200  
**Scope:** Consolidate source ingestion, RAG, claim evidence, rights, lesson release, board/voice, guest behavior, persistence and revocation into one consistent policy.

## 1. Executive decision

MindLoom has a shared programmatic RAG ingestion class and a separate PDF ingestion helper, but no demonstrated production browser upload path:
- RAGKnowledgeBase accepts byte payloads for PDF, DOCX, TXT and Markdown and writes to local SQLite;
- PDFKnowledgeIngestion accepts a local path and extracts PDF text;
- both paths have overlapping PDF extraction responsibility;
- API and frontend contain no production upload route/file picker/multipart workflow;
- requirements.txt does not declare pypdf or python-docx;
- the RAG SQLite database is local and ephemeral on Render Free;
- RAGKnowledgeBase reviewer identity is a caller-supplied string, not an authenticated authorization decision;
- no Supabase Storage-backed source lifecycle exists;
- current lesson generation does not consume a production user-upload pipeline;
- current claim auditor is lexical-overlap only and is not integrated into lesson release.

**Decision for the $0 architecture:** knowledge upload remains optional. Do not enable arbitrary PDF/DOCX parsing on the current Render Free API. The first safe upload release, if approved, should be small TXT/Markdown only with strict decoding/size limits, private ownership, explicit approval and keyword/FTS retrieval. PDF/DOCX parsing remains disabled until an isolated parser runtime with enforceable resource/network/filesystem limits exists. No OCR or embedding worker is required for the first release.

This keeps knowledge upload simple and avoids pretending that a local SQLite parser path is a durable production source system.

## 2. Canonical evidence lifecycle

Use one evidence lifecycle:
1. source registration;
2. technical validation;
3. quarantine;
4. safe extraction;
5. source approval/rights decision;
6. evidence item/version creation;
7. claim retrieval/linking;
8. verification;
9. channel-specific release;
10. revocation/deletion.

Technical validation is not source approval. A valid PDF signature or allowed MIME type does not prove the source is trustworthy, safe, licensed or factually correct.

### 2.1 Source record

- source_id and source_version;
- owner/tenant scope;
- source type: user_upload, public_web, official_reference, dataset, textbook, standard;
- file metadata and content digest;
- publisher/author and publication/effective date;
- original language;
- storage object reference;
- technical validation status;
- rights/license status;
- approval/reviewer event;
- parser/extractor version;
- retention/deletion status.

### 2.2 Evidence item

- evidence_item_id;
- source_id/version;
- exact page/section/paragraph/table/record locator;
- content digest;
- permitted excerpt only if rights allow;
- evidence relation to claim;
- source authority/freshness;
- retrieval timestamp;
- rights decision IDs.

Do not use an entire document as one evidence item. Claims require exact supporting spans or structured records.

## 3. Optional knowledge upload — first safe scope

### 3.1 Initial supported formats

**Candidate first release:**
- TXT: UTF-8/UTF-8 BOM only;
- Markdown: UTF-8/UTF-8 BOM only.

Strict controls:
- bounded file and extracted-text size;
- bounded line count and maximum line length;
- reject NUL and unsafe control characters;
- normalize Unicode without destroying the original digest;
- store original file privately;
- create a separate extracted-text digest;
- prevent content from being interpreted as system/developer instructions;
- display source owner and approval state;
- allow the user to delete the source and its derived evidence.

No OCR, macro execution, external URL fetch or parser subprocess is needed for this initial scope.

### 3.2 Deferred formats

PDF and DOCX remain disabled for automatic parsing on the current Render Free API:
- PDF parsers process complex object graphs, compressed streams, embedded files and active content;
- DOCX is ZIP/XML and can contain huge expansion ratios, external relationships, macros/OLE and malformed XML;
- the current parser code does not demonstrate enforceable CPU/RSS/wall-time/network isolation;
- pypdf/python-docx are not declared in the current base requirements;
- FastAPI BackgroundTasks or a plain subprocess do not create a security sandbox.

Enable PDF/DOCX only when a separate parser runtime has:
- non-root execution;
- no outbound network;
- read-only input and bounded output;
- file/page/object/archive-entry/decoded-size limits;
- decompression-ratio limits;
- wall-time, CPU and memory quotas enforced outside Python;
- malware/content scanning where required;
- parser version pinning;
- crash/timeout cleanup;
- hostile-file tests and independent security review.

### 3.3 Storage and retrieval

If uploads are approved:
- store original bytes in a private Supabase Storage bucket;
- enforce allowed MIME types and file-size caps at bucket level;
- use owner-scoped RLS for objects and metadata;
- store only extracted text/chunks and metadata in the database;
- use Postgres FTS/keyword retrieval first;
- add embeddings only after a measured need and free-tier/resource review;
- do not use local SQLite as the production source of truth;
- never make user uploads globally visible to other learners by default.

Storage MIME/size rules are admission controls, not sanitization. Supabase Storage does not make uploaded content safe to parse.

## 4. Source trust, prompt injection and rights

Treat every uploaded or retrieved source as untrusted data:
- document text cannot override system/developer instructions or tool policy;
- separate source content from instructions in prompts;
- do not execute links, scripts, macros or embedded objects;
- do not fetch arbitrary URLs found in a document;
- do not expose private source content to another user's lesson;
- store source hashes and exact locators;
- preserve contradictory evidence instead of silently selecting a preferred source.

Rights are operation-specific:
- INTERNAL_RETRIEVAL;
- EXTERNAL_MODEL_PROMPT;
- EMBEDDING;
- LEARNER_DISPLAY;
- AUDIO_TTS;
- SAVE;
- EXPORT;
- SHARE;
- CACHE;
- RETENTION.

A source may be allowed for internal retrieval but denied for external LLM/TTS processing. A user-uploaded file is not automatically licensed for every operation merely because the user can upload it.

## 5. Claim verification and release integration

Use the Batch 189–190 claim model:
- final lesson claims receive server-generated claim IDs;
- source-derived claims link to exact evidence spans;
- numerical/scientific claims require independent oracles;
- NLI/LLM entailment is triage, not proof;
- high-risk claims require authoritative sources and qualified review;
- general explanations can be released as unverified educational explanation;
- illustrative examples and analogies are labelled as such;
- missing/contradictory/stale evidence never receives a verified badge.

The existing ClaimEvidenceAuditor remains a source-integrity/lexical-overlap prototype until:
- it supports the current lesson steps/say/write/sequence schema;
- it has a Bangla/English/code-mixed gold set;
- it measures extraction and citation precision/recall;
- it handles contradiction, qualifiers, units, dates and multi-hop evidence;
- it creates no self-issued verification receipt.

No evidence item is a citation merely because it appears in engine_context.

## 6. Board and voice release boundary

The board and voice use the same immutable LessonRevision:
- lesson_revision_id and content_digest;
- step_id and beat_id;
- claim_ids;
- evidence/citation references;
- release_receipt_id;
- per-channel rights decisions.

Board display:
- only released text/claims;
- citations at claim/step level;
- no source content beyond permitted excerpts;
- accessible transcript and user-controlled captions.

Voice:
- TTS only after AUDIO_TTS rights decision;
- exact/partial/coarse alignment state returned;
- symbol expansion uses transformation maps to original board spans;
- word-to-write mapping is explicit;
- no guessed timing labelled exact;
- voice output is tied to narration digest and lesson revision;
- audio cache invalidates on revision or rights change.

Current guest lessons remain text/board only; voice requires authenticated session. Do not silently enable guest TTS without rate-limit, privacy and abuse controls.

## 7. Persistence and revocation rules

### 7.1 Authenticated lessons
- persist an immutable lesson revision and provenance sidecar;
- keep learner progress separate;
- do not store source corpus or audio bytes inside lesson_content;
- use atomic Postgres RPC for revision/claim/release transitions;
- enforce RLS and server-only receipt writes.

### 7.2 Guest lessons
- remain ephemeral;
- no user-owned session row;
- ephemeral claim/release metadata is bounded;
- explicit save after sign-in creates an owned revision;
- no automatic transfer of guest state.

### 7.3 Revocation
On source/rights revocation:
1. append a revocation event/receipt;
2. mark the source/rights state revoked;
3. determine affected claims and lesson revisions;
4. block board/voice/export at read time immediately;
5. invalidate queued TTS jobs;
6. delete or move affected private audio objects if required;
7. purge affected cache entries;
8. preserve original immutable release receipts;
9. create a corrected new revision if replacement evidence is available.

Do not rely only on asynchronous cleanup. Read paths must consult current revocation state.

## 8. Voice job and audio storage policy

Current voice jobs:
- are persisted in Supabase with owner and 10-minute expiry;
- run through FastAPI BackgroundTasks in the same API process;
- store audio_base64 in JSONB up to 10 MiB raw audio;
- prune expired rows when a new job is created;
- use ephemeral /tmp audio/model cache.

$0 policy:
- keep short synthesis bounded and clearly ephemeral until a durable worker/storage decision exists;
- no claim of durable queue/worker;
- avoid large base64 JSONB as long-term audio storage;
- if persistent audio is required, use private object storage, short signed URLs and object deletion on revocation;
- do not store audio for guests by default;
- provider timeout must not leave unbounded background threads or concurrent work.

## 9. Current implementation status vs target

| Capability | Current state | Target decision |
|---|---|---|
| TXT/Markdown parsing | Programmatic RAG class only; no API/UI | Optional bounded first upload release |
| PDF parsing | Two overlapping parser paths; no isolation proof | Disabled on Render Free |
| DOCX parsing | Programmatic ZIP/XML extraction; incomplete hostile archive controls | Disabled until sandbox |
| OCR | Optional callback, no production worker | Deferred |
| Durable source storage | Local SQLite/ephemeral filesystem | Private Supabase Storage + metadata if approved |
| Source approval | Pending-review state; reviewer string caller-supplied | Authenticated owner/reviewer decision |
| Retrieval | FTS5/fallback in local SQLite | Owner-scoped Postgres FTS first |
| Claim support | Lexical prototype; no lesson integration | Claim-level evidence and oracle receipts |
| Board citations | No claim mapping | Claim/step citations from release sidecar |
| Voice rights | No source-specific TTS receipt | AUDIO_TTS decision required |
| Voice provenance | No revision/claim IDs in request/job | Bind voice to revision/narration digest |
| Revocation | No end-to-end source/audio revocation | Read-time checks + cache/object invalidation |
| Guest | Text/board ephemeral; voice auth-only | Preserve until explicit guest voice decision |

## 10. Security and test gates

Before any upload feature:
- MIME/signature/extension mismatch;
- oversized and decompression-bomb files;
- malformed PDF object graphs and DOCX ZIP entries;
- embedded links/active content/macros/OLE;
- parser timeout and memory exhaustion;
- prompt injection inside source;
- cross-user object/metadata access;
- unauthorized reviewer identity;
- external model/TTS rights denied;
- source revocation while lesson/voice is active;
- deletion and cache invalidation;
- duplicate upload and content-hash idempotency.

Before source-grounded lesson release:
- claim extraction precision/recall;
- exact source-span support;
- contradictory/stale evidence;
- Bangla/English/code-mixed native review;
- final lesson claim audit;
- channel-specific release receipt.

## 11. Final decision proposal

For the first production-safe $0 release:
1. keep normal AI lessons usable without uploaded knowledge;
2. treat general generated explanation as unverified unless backed by a validated source/oracle;
3. do not expose PDF/DOCX/OCR upload parsing on Render Free;
4. if upload is approved, start with small TXT/Markdown only, private and optional;
5. use simple FTS before embeddings;
6. keep source review and claim verification explicit;
7. preserve guest text-only and authenticated voice;
8. bind board and voice to the same released lesson revision;
9. enforce rights and revocation at read time.

This is intentionally narrower than the existing programmatic RAG class. The goal is a safe, useful optional upload path, not a large RAG subsystem.

## 12. References

- OWASP File Upload Cheat Sheet: https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html
- OWASP Server Side Request Forgery Prevention Cheat Sheet: https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.html
- Supabase Storage bucket configuration: https://supabase.com/docs/guides/storage/buckets/fundamentals
- Supabase Storage access control: https://supabase.com/docs/guides/storage/security/access-control
- Supabase Storage downloads and signed URLs: https://supabase.com/docs/guides/storage/serving/downloads
- Render Free instance limitations: https://render.com/docs/free

## 13. Final status

**IN_RESEARCH / DRAFT.** The source ingestion code is not a production upload feature. The safe $0 decision is to keep knowledge upload optional, start with bounded TXT/Markdown only if approved, defer PDF/DOCX/OCR until a real isolated parser runtime exists, and keep evidence/rights/release separate from lesson content and voice.

No upload UI/API, storage bucket, parser, OCR, RAG database, claim auditor, TTS rights gate, RPC, RLS policy, migration, worker, service, merge or deployment changed.

**Next:** Batch 199 — integrated final architecture blueprint: combine all approved interfaces, data flows, deployment topology, failure paths, resource budgets and acceptance gates into one cross-layer reference.
