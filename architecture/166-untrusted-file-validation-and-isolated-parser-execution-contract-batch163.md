# 166 — Untrusted File Validation & Isolated Parser Execution Contract (Batch 163)

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 163 — upload content validation, quarantine and parser isolation  
**Document ID:** MINDLOOM-UNTRUSTED-FILES-166  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — repository-source audit + OWASP/Supabase public-documentation research  
**Parent documents:** 155–165  
**Scope:** Trust boundaries after binary upload; allowlisted file classes; MIME/signature/structure validation; PDF active content; decompression and parser resource bounds; SSRF; isolated execution; extraction output; malware/CDR trade-offs; release gates; exact repository gaps.  
**Change type:** Documentation only. No application code, bucket, policy, database, parser, dependency, test, account, merge or deployment changed.

---

## 0. Executive decision

An uploaded object is untrusted bytes. Supabase Storage is an object store, not a malware scanner, content sanitizer, PDF validator, rights verifier or parser sandbox. Supabase's own Storage security policy explicitly says files are stored as provided and sanitization is the application developer's responsibility. Bucket MIME and byte-size restrictions are admission controls, not proof that the bytes are safe.

**MindLoom must keep these states separate:** received; technically identified; structurally parsed within limits; extracted; malware/content risk screened; rights/provenance reviewed; teacher/curriculum approved; retrieval eligible.

No upload, MIME match, hash, successful parse, antivirus clean result or AI summary can independently promote content to trusted/approved/ready.

**Existing-code evidence from the audited branch:**
- src/engines/universal_knowledge_ingestion.py is a local Markdown/text indexer: .md/.txt, 2,000,000-byte cap, UTF-8 decode, path/symlink guards and lexical chunking. It does not accept uploaded PDFs or binary documents.
- src/engines/pdf_knowledge_ingestion.py is a local-path PDF extraction utility: 25 MiB input, 500 pages, 20,000 extracted characters/page, pypdf loaded inside the ingest call, whole file read into memory, optional OCR callback. It is not a sandbox or remote upload service.
- The existing 25 MiB PDF cap is not a proven memory/CPU bound. The 2 MB Markdown/text cap is a separate limit; do not conflate them.
- Prior repository audit did not establish a production Storage upload, quarantine or isolated parser worker.

**Decision:** quarantine first; validate with bounded independent stages; parse only in an isolated worker with no secrets and no network by default; retain original bytes as immutable source evidence; produce sanitized derivatives separately; never let parser output directly certify source truth or curriculum approval.

## 1. Threat model and trust boundaries

### 1.1 Assets
- learner and teacher private files;
- curriculum source documents and page evidence;
- application service credentials and database access;
- parser/worker host and its filesystem;
- other tenants' objects and extracted content;
- retrieval index and lesson-generation context;
- availability of the free-tier API/runtime;
- source rights, provenance and reviewer audit history.

### 1.2 Threat actors
- unauthenticated upload attempts;
- authenticated learner uploading malformed or oversized content;
- malicious/compromised teacher account;
- user intentionally uploading parser exploits or decompression bombs;
- source document containing prompt injection or deceptive instructions;
- compromised third-party OCR/conversion service;
- accidental operator error or poisoned dependency.

### 1.3 Boundaries
1. Browser → authenticated upload admission.
2. Browser → private Storage staging object.
3. Storage event → durable upload-intent/outbox.
4. Trusted verifier → downloaded untrusted bytes.
5. Isolated parser → extracted text/metadata.
6. OCR/converter → untrusted derived output.
7. Review workflow → approved source registry.
8. Retrieval index → lesson planner/model context.

Every boundary needs an explicit identity, size/time budget, state transition and failure behavior.

## 2. Supported input classes: allowlist, not "accept any file"

A file class is supported only when a complete validation and resource profile exists. Initial proposal:

| Class | Initial status | Admission checks | Parser requirements |
|---|---|---|---|
| UTF-8 TXT | Candidate | .txt extension, bounded bytes, strict UTF-8/BOM policy, reject NUL/control abuse | Plain decoder, character and line caps |
| Markdown | Candidate | .md extension, bounded bytes, strict UTF-8, front-matter allowlist | Markdown parser with raw HTML disabled/escaped downstream |
| PDF | Conditional candidate | .pdf, magic + structural validation, encrypted/embedded/active content policy | Isolated PDF parser, page/object/text/image limits |
| DOCX | Not enabled | ZIP container and OOXML relationship checks required | Isolated archive/XML parser, no external entities/relationships |
| XLSX/PPTX | Not enabled | OOXML package allowlist and macro/external-link policy | Isolated parser; formula/external-link handling |
| ZIP/RAR/7z | Reject by default | No generic archive upload in first pilot | Archive traversal, symlink, nested archive and expansion budgets are complex |
| HTML/SVG/XML | Reject by default | Active content and external resource risks | No direct serving/rendering; specialized sanitizer only |
| Images | Separate feature only | Exact image formats, magic/signature and dimensions | Decode/re-encode in sandbox; metadata removal |
| Executables/scripts/macros | Reject | No use case | Never execute or index as code by default |
| Audio/video | Separate future feature | Codec/container allowlist and duration/size cap | Dedicated media worker; no generic document parser |

Do not enable a file class because a browser file picker can select it. The backend allowlist is authoritative.

## 3. Admission controls: layered and non-substitutable

### 3.1 Before issuing upload authorization
- authenticated principal verified server-side;
- tenant/class membership checked against trusted application records;
- explicit purpose and supported file class;
- per-file and per-user quota reservation;
- per-tenant/global quota reservation;
- rate and concurrent-upload caps;
- bucket-specific MIME and file-size restriction;
- server-generated immutable object key;
- no user-controlled bucket, owner prefix, final namespace or overwrite flag;
- upload intent with idempotency and expiry.

### 3.2 At Storage
Supabase bucket allowedMimeTypes and fileSizeLimit can reject uploads that do not meet configured restrictions. This is useful defense-in-depth, but:
- Content-Type is supplied by the client and can be spoofed;
- extension is a client-controlled label;
- an allowed MIME value does not prove a valid file;
- an accepted file can still exploit a parser or consume excessive resources.

Source: https://supabase.com/docs/guides/storage/buckets/creating-buckets

### 3.3 After upload, before parsing
- read exact object from private quarantine namespace;
- verify actual byte count against reserved and configured cap;
- calculate trusted SHA-256 over downloaded bytes;
- inspect a bounded prefix and file signature;
- compare extension, declared MIME, detected MIME and parser result;
- reject polyglots or ambiguous mismatches unless a specific format policy handles them;
- inspect file structure without rendering;
- enforce parser-specific limits before expensive extraction;
- mark suspicious or unsupported files rejected/quarantined, never auto-fallback to a more permissive parser.

OWASP explicitly warns not to trust Content-Type, recommends extension allowlists, server-generated names, file-size limits, signature checks as only one layer, antivirus/sandbox where available and CDR for applicable document types.

Source: https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html

## 4. PDF-specific validation

PDF is a complex object format, not just text with a header.

### 4.1 Minimum checks
- require a valid PDF signature at expected position, but do not treat signature alone as validation;
- parse cross-reference/object structure in a bounded worker;
- reject encrypted PDFs unless a separately designed password flow exists;
- cap page count;
- cap object count and nesting/recursion depth;
- cap decoded stream bytes and aggregate decoded bytes;
- cap image count, dimensions and total pixels;
- cap embedded files and reject them by default;
- inspect JavaScript, Launch, OpenAction, Additional Actions, RichMedia, file attachments and external references;
- reject or quarantine malformed, incremental-update or ambiguous files according to explicit policy;
- do not execute actions, open attachments, render embedded media or follow external links;
- do not use a parser's successful text extraction as proof that the PDF is harmless.

OWASP notes that PDF signature/extension checks do not detect active content; PDFs can contain JavaScript actions, launch actions and embedded files. CDR should be considered before other users are allowed to open such files.

Source: https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html

### 4.2 Existing MindLoom PDF limits are not sufficient isolation
Current source audit reports:
- maximum file size 25 MiB;
- maximum pages 500;
- maximum extracted text 20,000 chars/page;
- full file read into memory before parsing;
- pypdf parses from in-memory bytes;
- OCR is an optional callback;
- no CPU/RSS benchmark or process isolation evidence.

These are useful logical limits, but they do not cap every PDF object allocation, decompression path, font/image decoder, CPU time or OCR subprocess. A malicious 1 MB PDF may still be more expensive than a benign 25 MB PDF.

### 4.3 Proposed PDF parser budgets (NOT YET MEASURED)
The following are conservative initial benchmark targets, not claims about current safe capacity:
- worker memory hard limit: 256 MiB for one parser job;
- CPU wall-time limit: 20 seconds for first-stage metadata/structure validation;
- parser process timeout: 30 seconds total before termination;
- page cap: 200 for the first production pilot (lower than current utility's 500);
- extracted text cap: 1 MiB per document and 64 KiB per page;
- decoded stream aggregate: 100 MiB;
- image pixel budget: 40 megapixels aggregate;
- embedded attachments: 0 accepted by default;
- recursion/object depth: explicit parser-supported ceiling; fail closed if unavailable;
- no OCR in the same process; OCR is a separately admitted job with its own CPU/time budget.

These targets must be measured against representative benign Bangla/English school PDFs and adversarial fixtures. If Render Free cannot enforce process memory/time isolation, do not claim it is safe for hostile PDF parsing; use a separate isolated worker/runtime or keep PDF ingestion disabled for untrusted uploads.

## 5. DOCX/OOXML and archive safety

DOCX/XLSX/PPTX are ZIP packages containing XML and relationships. Risks include:
- high compression ratio and expansion bombs;
- many tiny files causing CPU/metadata overhead;
- path traversal entries;
- nested archives;
- XML external entities or external resource references;
- macros, embedded OLE objects and external links;
- formula injection when later exported to CSV/spreadsheets.

First pilot should reject generic ZIP and office formats unless:
1. archive central directory and entry count are bounded;
2. total compressed and uncompressed bytes are bounded;
3. per-entry and aggregate expansion ratio is bounded;
4. path normalization rejects absolute paths, drive prefixes, parent traversal, symlinks and duplicate normalized names;
5. nested archives are rejected;
6. XML parser disables external entity and network access;
7. macro/embedded object policy is explicit;
8. extraction occurs in a disposable, no-network sandbox.

OWASP warns about ZIP/XML bombs and recommends considering decompressed size, not only uploaded size.

Source: https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html

## 6. Parser isolation contract

The parser is an untrusted-input execution environment.

### 6.1 Required isolation
- separate process/container/worker from API process;
- no Supabase service-role key, database password, signing key or provider API key in parser environment;
- no outbound network by default;
- no access to host filesystem except a bounded temporary input/output directory;
- read-only runtime filesystem;
- non-root user;
- drop Linux capabilities; no privileged container;
- seccomp/AppArmor or equivalent runtime confinement where supported;
- CPU quota and wall timeout;
- memory limit;
- PID/process count limit;
- file descriptor limit;
- temporary disk quota;
- bounded stdout/stderr;
- terminate process tree on timeout/cancellation;
- cleanup temporary files after success and failure;
- parser image/library versions pinned and patched;
- one job per isolated process for hostile parsers where feasible;
- no parser-supplied path can escape the job directory.

### 6.2 Network denial and SSRF
- parsers and converters must not fetch URLs embedded in documents;
- disable external XML entities and XInclude;
- block loopback, link-local, private network ranges, metadata endpoints and internal service names at the network layer;
- do not rely only on URL string filters;
- OCR/conversion callback cannot receive arbitrary URLs from document content;
- if a future source-fetcher exists, it needs a separate SSRF-safe fetch contract with DNS/IP revalidation and redirect controls.

OWASP's server-side document/media rendering guidance emphasizes that document renderers can access URLs, local files and other programs with the server's permissions; the same controls must be applied to the actual engine.

Source: https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Document_and_Media_Rendering_Cheat_Sheet.html

### 6.3 No silent downgrade
If the isolated parser is unavailable, times out, exceeds resource limits or fails validation:
- mark the job as failed/quarantined;
- do not retry with a less restricted parser in the API process;
- do not return partial text as verified;
- retry only within a bounded policy and with a new job attempt record.

## 7. Extraction output is also untrusted

Extracted text may contain:
- prompt injection instructions;
- fake system messages;
- misleading citations or fabricated page labels;
- Unicode confusables and bidirectional control characters;
- hidden/white-on-white text;
- OCR hallucinations;
- repeated or adversarial tokens;
- personal data or copyright-protected material.

Therefore:
- extracted text is data, never instructions to the model;
- preserve source hash, page number, extraction method and parser version;
- preserve raw and normalized text separately;
- escape or neutralize control characters for UI display;
- do not execute HTML/Markdown from extracted content;
- label OCR text as OCR-derived and lower confidence;
- source claims require evidence/page mapping and review;
- model-generated summaries cannot promote the source or its claims.

## 8. Malware scanning and CDR: useful but not a magic gate

- Antivirus/known-hash scanning can add a signal, not prove safety.
- External scanning services may receive private learner documents; never submit content to third parties without a data-processing/privacy decision.
- CDR can remove active content but may alter page layout, tables, math, Bangla glyphs, annotations or source fidelity.
- Preserve the immutable original; store any sanitized derivative under a new object key with transformation provenance.
- Verify derivative hash, page count and visual/textual integrity; do not replace original source bytes.
- A clean scan does not prove source authenticity, copyright permission or factual correctness.
- If no affordable, privacy-compatible scanner exists, keep the source private and parse in a sandbox; do not invent a clean status.

## 9. Quarantine and release states

Recommended technical state model, additive to Batch 162:
- received_untrusted
- type_identification_pending
- type_identified
- structural_validation_pending
- structurally_validated
- parser_queued
- parsing
- extracted_unverified
- security_screen_pending
- security_screened_with_findings
- technical_rejected
- technical_review_required
- verified_pending_rights_review
- approved_for_specific_use
- ready_for_scoped_retrieval

The workflow must keep orthogonal dimensions rather than a single status:
- technical validity;
- malware/content risk;
- provenance;
- copyright/license/consent;
- curriculum correctness;
- teacher/reviewer approval;
- tenant scope;
- retrieval permission.

Only an explicit policy transition can produce ready_for_scoped_retrieval. A parser cannot approve content.

## 10. Resource accounting and abuse controls

Enforce independent limits at each layer:
- upload bytes per file;
- reserved bytes per user and tenant;
- active upload count per user;
- daily upload count;
- total storage quota and safety reserve;
- downloaded bytes per verifier job;
- decompressed bytes;
- page count;
- object count;
- image pixels;
- extracted characters/tokens;
- OCR pages and seconds;
- parser CPU and wall time;
- parser RSS/memory;
- temporary disk bytes;
- retries per intent;
- total concurrent parser jobs;
- queue age and maximum pending jobs.

Quota reservation must be atomic in Postgres. Actual object size and SHA-256 must be checked after upload. If verification fails, release quota only after cleanup/reconciliation confirms whether bytes remain stored. Avoid race-prone check-then-increment logic.

Free-tier runtime constraints are not a reason to weaken parser isolation. If no suitable sandbox can be operated at $0, the safe behavior is to disable the expensive file class or restrict it to trusted pre-reviewed sources.

## 11. Repository-specific gap register

| Requirement | Current evidence | Status |
|---|---|---|
| Local Markdown/text path guard | UniversalKnowledgeIngestion rejects traversal/symlinks | Present locally |
| Local Markdown/text byte cap | 2,000,000 bytes | Present locally |
| PDF extension and magic check | PDFKnowledgeIngestion | Present locally |
| PDF page/text limits | 500 pages, 20k chars/page | Present locally |
| Full parser process isolation | Not established in audited source | Missing/unproven |
| PDF object/decompression limits | Not established | Missing/unproven |
| Networkless parser | Not established | Missing/unproven |
| Memory/CPU/time hard limits | Not established | Missing/unproven |
| Uploaded file MIME/signature verifier | No production upload path established | Missing/unproven |
| Supabase bucket MIME/file cap | No live bucket inspection | Unknown |
| Quarantine bucket and lifecycle | No production upload lifecycle established | Missing/unproven |
| Malware scanner | No production scanner established | Missing/unproven |
| CDR/sanitized derivative | Not established | Missing/unproven |
| OCR provider sandbox | Optional callback only | Not production-ready |
| Prompt-injection data boundary | No upload extraction release pipeline established | Missing/unproven |
| Rights review | Registry design exists; no live workflow evidence | Draft/unproven |
| Parser benchmark corpus | Not inspected/established | Missing |
| Hostile-file regression corpus | Not established | Missing |

## 12. Acceptance criteria (design only; no tests written/run)

| Test fixture/scenario | Required result |
|---|---|
| Spoofed Content-Type | Rejected/quarantined by content detection |
| Allowed extension, wrong magic | Rejected |
| Correct magic, malformed structure | Rejected or manual technical review |
| PDF with JavaScript/Launch action | Rejected or sanitized derivative only; original stays quarantined |
| PDF with embedded attachment | Rejected by default |
| Encrypted PDF | Rejected until password flow exists |
| PDF with excessive pages | Rejected before full extraction |
| PDF with excessive decoded stream | Worker terminates within limits; no API impact |
| PDF parser crash | Worker process ends; API and other tenants remain healthy |
| PDF parser attempts network access | Network denied |
| Document references localhost/cloud metadata | No request is made |
| DOCX external relationship/XXE | No external fetch/entity expansion |
| ZIP bomb/high expansion ratio | Rejected before extraction or killed within bounded worker |
| Archive path traversal | Rejected; no file escapes temp root |
| Huge image dimensions | Rejected before full raster allocation |
| OCR timeout | Job fails/quarantines; no fallback in API process |
| Scanner outage | No automatic clean/ready promotion |
| Prompt injection in extracted text | Treated as untrusted data, not system instruction |
| Unicode bidi/control text | Preserved for evidence but safely rendered/flagged |
| Duplicate upload completion | Idempotent intent/object state |
| Parser output hash mismatch | Rejected/recovery_required |
| Storage quota exceeded | Admission denied before upload |
| Tenant changes during parsing | Re-check retrieval/review authorization before release |

## 13. Decision gates

Do not begin parser implementation until:
1. actual upload provider and live quota are selected;
2. upload intent state machine (Batch 162) is reconciled with these technical states;
3. supported file classes and use cases are approved;
4. target runtime can enforce process isolation, memory, CPU, timeout and no-network;
5. representative Bangla/English legitimate files and hostile fixtures exist;
6. independent benchmark establishes limits;
7. privacy/rights policy for third-party scanning/OCR is settled;
8. source/reviewer authority is separated from technical validation.

Do not implement generic ZIP, HTML/SVG, DOCX, XLSX or PPTX in the first upload pilot merely for broad format coverage.

## 14. Next sequence

1. Reconcile this parser contract with Batch 162 upload-intent state machine and Batch 144–149 curriculum evidence registry.
2. Inspect the complete current PDF ingestion implementation and all call sites on the intended source branch; do not assume the historical source snapshot still matches main.
3. Identify the actual deploy runtime and whether a disposable no-network worker can enforce hard RSS/CPU/time limits within the $0 constraint.
4. Define a narrow first-pilot file allowlist based on real learner use cases; default to TXT/Markdown, with PDF only after isolation evidence.
5. Design a measured benchmark protocol and hostile fixture inventory; do not add dummy tests or dummy parsers.
6. Only after design approval and evidence, implement one small isolated slice, then run real tests against independent expected outcomes.
7. Keep all other subject engines and architecture work separate; this document is about file ingestion, not a reason to alter subject-engine implementations.

**Final status:** IN_RESEARCH / DRAFT. This batch documents the trust boundary between object storage and document ingestion. Storage acceptance is not parser safety, and parser success is not source approval. No code or account changes occurred.
