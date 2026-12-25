# 12 — Non-Capability Subsystem Import, Call-Site & Runtime Boundary Audit

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** Non-Capability Repository Path Audit  
**Document ID:** MINDLOOM-SUBSYSTEM-PATH-AUDIT-012  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — source-grounded; not approved for implementation  
**Parent documents:** 00 Architecture Plan; 04 Runtime Execution Contract; 07 Capability Runtime Architecture; 08 Capability Dependency & Readiness Matrix; 09 Capability Correctness, Dependency & Resource Evidence Matrix; 10 Direct Capability Handler Contracts; 11 Shared-Helper Capability Contracts  
**Repository:** boni321th-cyber/MindLoom-user  
**Branch:** docs/mindloom-architecture-plan  
**Scope:** document/OCR ingestion, local knowledge ingestion and retrieval, graph/diagram rendering, HTML/SVG output, accessibility-related dependencies, voice/audio and Render deployment boundary.  
**Change type:** Documentation only. No application code, dependencies, tests, database, merge or deployment changed.

> This is a source-path and deployment-configuration audit, not a live Render account inspection. Where a full repository call-site graph could not be proven from the inspected paths, the result is explicitly marked unresolved rather than “unused”.

---

## 0. Executive findings

### 0.1 Most important findings

1. **GlobalCore health advertises eight shared capabilities without deriving the list from a live registry.** Its health method returns a hard-coded list containing safe_arithmetic, symbolic_math, graph_engine, diagram_lesson, pdf_knowledge_ingestion, voice, ocr and translation. The separate EngineRegistry currently registers only three definitions: safe_arithmetic, symbolic_math and graph_engine. GlobalCore.route routes to the 25 Subject Engines and does not route through this EngineRegistry. The health list is therefore a declared label set, not proof that all eight handlers are registered, reachable, dependency-ready or executable.
2. **No document-upload or OCR endpoint appears in the inspected FastAPI route surface.** The API routes include lesson, voice, voice jobs, progress, session completion, assessment and admin overview. There is no document-ingestion route in api/index.py. The PDF/OCR classes and RAG store exist as separate source modules, but their end-to-end public API reachability is not established.
3. **OCR is a callback contract, not a configured provider.** PDFKnowledgeIngestion accepts an optional ocr_page callback; without it, scanned pages return ocr_required. RAGKnowledgeBase also marks scanned PDF pages ocr_required and skips them for chunking. pytesseract appears in the optional dependency list, but no configured Tesseract adapter or binary path was established in the inspected runtime path.
4. **There are multiple overlapping knowledge-ingestion implementations.** PDFKnowledgeIngestion, UniversalKnowledgeIngestion and RAGKnowledgeBase have different file formats, size/page limits, storage models and review semantics. The first two are page-aware or local-file utilities; RAGKnowledgeBase is a SQLite document/chunk store. Their end-to-end ownership and public call-site boundaries are not unified by the API route surface inspected here.
5. **RAGKnowledgeBase can parse large documents and create large local state.** It accepts up to 50 MiB, 1,000 pages/sections and 25 million extracted characters; DOCX expanded archive size is capped at 100 MiB. PDF parsing uses pypdf with strict=False. A page-count cap is checked after PdfReader has been constructed and its page collection enumerated. OCR is not performed. The default database is a local SQLite file; render.yaml declares no persistent disk.
6. **Voice generation runs in the API process and its timeout does not kill its inner thread.** VoiceEngine starts a daemon thread for provider work, joins for a computed timeout (up to 300 seconds), and returns timeout if the thread remains alive. The worker thread can continue after the request returns; it only removes the temporary file when it eventually exits. This is not hard cancellation.
7. **Voice caches and per-request locks have no demonstrated eviction.** VoiceEngine stores a lock per unique content hash in _key_locks and does not remove it. Generated audio and metadata are written to cache_dir without a demonstrated size/TTL policy. The singleton engine is shared by API requests, while last_error, last_provider and last_model are mutable instance fields; concurrent calls may race when reporting provider/error metadata.
8. **Voice result-size enforcement occurs after synthesis.** API limits input narration text to 12,000 characters and checks the generated audio file against 10 MiB only after generation. The response base64-encodes the file, expanding binary payload by roughly one-third before JSON overhead. This output cap does not bound synthesis CPU, intermediate audio, temporary files or provider work.
9. **The voice job endpoint uses FastAPI BackgroundTasks, not a separate worker queue.** It persists a queued row, then schedules _run_voice_job as a background task in the API process. render.yaml defines one web service and no dedicated voice worker. FastAPI documents BackgroundTasks as same-process work and recommends a separate queue/worker for heavy computation. Process restart, deployment and concurrency recovery semantics remain unproven.
10. **The legacy lesson HTML template has an untrusted-data HTML sink and an external CDN dependency.** lesson_player.py builds a table string and assigns it to innerHTML using values derived from widget data; data provenance must be proven before this is treated as safe. It also loads JSXGraph from jsDelivr without an integrity hash. The Next.js page uses KaTeX with trust=False in its dangerouslySetInnerHTML call, which is a narrower controlled renderer path; this does not sanitize arbitrary HTML elsewhere.
11. **Graph parsing uses SymPy parse_expr.** graph_spec.py restricts the expression to 80 characters, a narrow character/identifier allowlist and bounded numeric/exponent patterns, but then calls parse_expr. SymPy explicitly documents that parse_expr uses eval and must not be used on unsanitized input. The allowlist is a useful filter, but this parser path needs a dedicated adversarial review and process/resource boundary.
12. **Optional dependency groups are not installed by the Render blueprint.** render.yaml installs requirements.txt only. The optional document/OCR, visualization, accessibility, audio-worker and animation-rendering requirement files are not included in that build command. The base requirements include Edge-TTS, Piper alignment, audio encoders and Google GenAI; they do not include pypdf, python-docx, pytesseract, Matplotlib, Plotly, Bleach, markdown-it-py, BeautifulSoup, faster-whisper, librosa or soundfile.

---

## 1. Runtime and deployment boundary

### 1.1 Render blueprint

The inspected render.yaml declares:
- one service: type web, name mindloom-api;
- Python runtime, free plan;
- build command: pip install -r requirements.txt;
- start command: uvicorn api.index:app;
- health check: /api/health;
- no worker service;
- no persistent disk declaration;
- no separate document/OCR, visualization, audio or animation worker.

Consequences:
- Optional requirement files are not installed merely because they exist in the repository.
- The blueprint does not establish a persistent local SQLite volume for RAGKnowledgeBase.
- A BackgroundTasks voice job is not a durable external worker job.
- A deployment diagram must not list worker names as deployed services unless a deployment resource proves their existence.

### 1.2 Base versus optional dependencies

Base requirements include FastAPI, Pydantic, Groq, Uvicorn, Edge-TTS, Piper TTS with alignment, lameenc, miniaudio and Google GenAI.

Optional groups inspected:
- documents-ocr: pypdf, python-docx, python-pptx, openpyxl, Pillow, pytesseract;
- accessible-content: markdown-it-py, Bleach, BeautifulSoup;
- visualization: Matplotlib, Plotly, Altair, Seaborn, Schemdraw;
- audio-worker: Edge-TTS, faster-whisper, soundfile, librosa;
- animation-rendering: Manim, CairoSVG, svgwrite;
- readability-accessibility: textstat, regex, python-bidi, Unidecode.

Source import observations:
- pypdf is imported inside document-extraction functions in the relevant ingestion modules.
- python-docx is imported inside the DOCX extraction branch.
- pytesseract is declared in the optional list but no actual OCR call/provider was established in the inspected paths.
- Matplotlib, Plotly, Altair, Seaborn, Schemdraw, Manim, CairoSVG, svgwrite, Bleach, markdown-it-py, BeautifulSoup, textstat, python-bidi, Unidecode, faster-whisper, librosa and soundfile were not found in the inspected execution modules.
- graph_lesson.py and graph_spec.py import NumPy and SymPy at module import time; EngineRegistry imports graph_lesson lazily inside the graph handler.

“Not found in inspected paths” is not a mathematically complete proof of absence from every repository file; the exact source/call-site mapping remains an audit item.

---

## 2. Document and knowledge ingestion

### 2.1 PDFKnowledgeIngestion

Source: src/engines/pdf_knowledge_ingestion.py

Observed contract:
- accepts a local file path with .pdf suffix;
- rejects missing files and symlink paths;
- maximum file size: 25 MiB;
- checks PDF magic header;
- imports pypdf lazily and constructs PdfReader(strict=True);
- rejects encrypted PDFs;
- maximum pages: 500;
- page extraction errors are isolated per page;
- if extracted page text is below 24 characters, an OCR callback is required;
- without callback, page status is ocr_required;
- OCR callback exceptions are isolated to that page and reported as ocr_failed;
- page output text is truncated to 20,000 characters;
- successful ingestion is labelled ingested_not_verified and includes SHA-256 and one-based page citations.

Important gaps:
- OCR provider, language packs and system binary are not configured in this class.
- The page cap is checked after PdfReader construction and page enumeration; it is not a pre-parser page-count admission control.
- No hard wall deadline, CPU limit, process kill, aggregate output-byte cap or page-count × text-size aggregate cap is enforced here.
- Path symlink check and subsequent stat/read are separate operations; filesystem mutation between check and open is a TOCTOU question if the path is writable by an untrusted actor.
- A file-size cap does not alone bound decompression, parser CPU or all intermediate allocations.

### 2.2 RAGKnowledgeBase.extract_document

Source: src/engines/rag_knowledge_base.py

Observed contract:
- supported formats: PDF, TXT, Markdown and DOCX;
- input bytes max 50 MiB;
- PDF max 1,000 pages;
- extracted text max 25,000,000 characters;
- PDF uses pypdf PdfReader(strict=False);
- PDF pages without text are marked ocr_required;
- DOCX archive expanded-size sum is capped at 100 MiB before python-docx opens it;
- DOCX paragraphs are emitted as section locators;
- page/section text is split into 1,200-character chunks with 160-character overlap;
- chunks are stored in SQLite and start with pending review;
- retrieval only selects approved chunks;
- query max 4,096 characters and up to 64 terms;
- FTS5 is preferred; lexical fallback scans up to 5,000 chunks and scores token overlap;
- result count is clamped to 1..30.

Risks and gaps:
- PdfReader is created before the page count check.
- No OCR is invoked; scanned pages are skipped from chunks until a separate OCR process exists.
- DOCX expanded-size cap does not establish per-entry, file-count, XML complexity, image count or parser CPU limits.
- Extracted text cap is 25 million characters; chunk creation and database insertion can create a large transient rows list before the transaction.
- SQLite is local file storage. The default path is data/knowledge/mindloom_rag.sqlite3; render.yaml declares no persistent disk or shared database service for this store.
- A per-instance local SQLite file is not a shared multi-instance knowledge store.
- The lexical fallback loads up to 5,000 chunks and tokenizes each for every query; this path needs latency/RSS profiling as the database grows.
- SQLite connection and busy timeout are 30 seconds; this does not prove multi-process or multi-instance transaction safety.
- review_document accepts a reviewer string and rationale but does not perform authorization itself. Any caller must enforce trusted reviewer identity and permission before invoking it.

### 2.3 UniversalKnowledgeIngestion

Source: src/engines/universal_knowledge_ingestion.py

Observed contract:
- local Markdown/text files only (.md, .txt);
- maximum file size: 2,000,000 bytes;
- rejects absolute paths, parent traversal and symlink components;
- resolves the candidate under a fixed knowledge root;
- decodes UTF-8 with BOM support;
- parses a deliberately small front-matter subset, not a full YAML implementation;
- chunks up to 2,400 characters with a minimum 80-character chunk;
- records SHA-256 and source metadata;
- search result count is clamped to 1..20.

Trust concern:
- _review_state derives teacher_reviewed_metadata_present from metadata fields teacher_verified=true, reviewed_by and reviewed_on.
- Those fields are parsed from the document's own front matter. The function itself does not authenticate the reviewer or verify a trusted review record.
- Do not treat document-supplied metadata as an authenticated teacher approval. A separate trusted review store or authorization receipt is required before any such status can affect evidence admission.

### 2.4 Ingestion overlap and reachability

The repository currently has three overlapping ingestion models:
- page-aware local PDF extraction with optional OCR callback;
- local Markdown/text file ingestion with chunking and front matter;
- shared SQLite RAG ingestion for PDF/DOCX/TXT/Markdown with review-gated chunks.

The inspected FastAPI route list contains no upload/document-ingestion route. The inspected api/index.py imports neither PDFKnowledgeIngestion, UniversalKnowledgeIngestion nor RAGKnowledgeBase. The inspected GlobalCore route handles Subject Engines; its health method lists pdf_knowledge_ingestion and ocr as labels but does not wire an ingestion route.

Conclusion: the code exists, but an end-to-end production ingestion path through the public API has not been established in this audit. The modules must not be advertised as a deployed document/OCR service until their callsites, authorization, storage, review and deployment boundaries are proven.

---

## 3. Voice and audio execution path

### 3.1 API request and provider selection

Source: api/index.py and src/engines/voice_engine.py

Observed:
- LessonVoiceRequest caps input at 12,000 characters.
- Language is restricted to Bengali/English aliases.
- API rate limits are stored in Supabase and applied before voice generation:
  - guest default: 12 requests/minute and 100/day;
  - authenticated default: 30/minute and 300/day.
- These are request-count limits, not concurrent execution limits or CPU reservations.
- VoiceEngine is a process singleton through lru_cache(maxsize=1).
- Provider selection may use Gemini, Piper and Edge-TTS.
- Piper model and config can be downloaded on first use from Hugging Face URLs.
- Each model asset download is capped at 200 MiB and has a 60-second URL timeout.
- The default Hugging Face URL references the mutable main branch; no model SHA-256 allowlist or signature check is performed before load.
- Edge-TTS depends on an external consumer endpoint; the existing voice reliability document correctly states there is no guaranteed SLA or free quota.

### 3.2 Thread timeout is not cancellation

VoiceEngine starts an inner daemon thread for provider generation and joins it for a calculated timeout. The timeout can reach 300 seconds. If the thread is still alive, the method sets a timeout status and returns None, but it does not terminate the thread.

The worker's finally block checks a timeout event and deletes the temporary file only after the provider function exits. This means:
- request-level timeout does not prove provider work stopped;
- repeated timed-out calls can leave background work consuming CPU/network/memory;
- thread count and provider concurrency are not globally bounded by this method;
- a process/worker supervisor is required for hard termination.

The legacy generate_voice path uses the same daemon-thread + join pattern and also returns while a timed-out worker may still be alive.

### 3.3 Cache and shared mutable state

- _key_locks retains one lock for each unique content hash; no eviction is visible.
- Audio and metadata files are content-addressed; no maximum cache bytes, TTL, LRU policy or cleanup worker is established in this module.
- The API shares one VoiceEngine instance across requests.
- last_error, last_provider and last_model are mutable instance fields. Concurrent calls can overwrite these values while another request is preparing its response or error code.
- PiperVoice is loaded once under _piper_lock, but synthesis calls are not shown under a global synthesis lock. Thread-safety of concurrent inference on the shared object is not established.

### 3.4 Output amplification and post-generation limit

The API reads the generated file and then checks it against 10 MiB. It subsequently base64-encodes the file into JSON. A 10 MiB audio file becomes about 13.33 MiB of base64 text, before JSON and transport overhead.

The check is after synthesis and file creation. It therefore does not prevent oversized intermediate output, disk/cache use, provider work or CPU consumption. The synchronous endpoint calls VoiceEngine in Starlette's threadpool; a long generation occupies a threadpool worker until the method returns.

### 3.5 Voice jobs are same-process background tasks

The /api/lesson/voice/jobs endpoint:
1. inserts a queued row in Supabase;
2. adds _run_voice_job to FastAPI BackgroundTasks;
3. returns HTTP 202.

The job runner executes the same VoiceEngine in the API process and patches the row to processing/completed/failed. render.yaml defines no separate voice worker. FastAPI's official documentation states BackgroundTasks run after the response in the same application process and recommends a separate queue/worker for heavy computation.

Unresolved reliability questions:
- process restart after queued row insert but before task completion;
- duplicate/retried task execution;
- stuck queued/processing row recovery;
- maximum simultaneous jobs and model loads;
- per-job deadline and hard cancellation;
- result storage size/retention and cache cleanup;
- cross-instance job polling and worker ownership.

The UUID job ID is used as an unguessable polling capability; authorization/ownership is not checked by the polling endpoint. This may be intentional bearer-capability behavior, but it needs a documented threat model, expiry, entropy and leakage controls.

### 3.6 Legacy lesson_pipeline

lesson_pipeline.py can call generate_voice() and base64-encode the resulting file. It has no audio-byte cap in _audio_payload. The inspected API route surface does not call prepare_lesson_step; this path is therefore recorded as a legacy/helper callsite until its production reachability is proven.

---

## 4. Rendering, graph and diagram path

### 4.1 Graph engine

- EngineRegistry registers safe_arithmetic, symbolic_math and graph_engine.
- The graph handler imports graph_lesson_steps lazily.
- graph_lesson.py and graph_spec.py import NumPy and SymPy at module import time.
- graph_spec._clean limits expression length to 80 characters, restricts allowed characters and identifiers, caps numeric token length and limits certain exponent patterns.
- build_graph samples 240 x-values by default and resets overly wide ranges to [-5,5].
- It rejects non-finite y-values and values with absolute magnitude above 1e6.
- Polynomial root finding is limited to degree <=4.

Security qualification:
- graph_spec calls SymPy parse_expr after the character/identifier allowlist.
- SymPy documentation warns parse_expr uses eval and must not be used on unsanitized input.
- The allowlist is a mitigating control, not proof of parser safety. Require adversarial fuzzing against the exact SymPy version, AST/token-level validation, CPU/memory benchmarks and a killable process boundary for public untrusted expressions.
- Module-level NumPy/SymPy imports are lazy only because the graph handler itself is lazily imported; once loaded, the module retains them in the process.

### 4.2 Dynamic diagram generation

diagram_lesson.py:
- accepts topic text length 2..60 and a fixed level enum;
- requests JSON from the AI provider with max_completion_tokens=4000;
- validates title/intro/overview, 3..7 nodes, 2..12 edges, IDs, labels, colours and step narration;
- uses a second model call as an automated reviewer, with up to four reported problems;
- labels output as AI-written and not human-verified;
- caches JSON under a topic/level MD5-derived filename in cache/lessons.

The automated model review is not an independent factual oracle. The cache has no TTL/size eviction or durable-store guarantee in the inspected module. It is not evidence of a validated reusable subject-specific diagram library.

### 4.3 Static diagram catalogue

diagrams.py contains a small hard-coded diagram catalogue for photosynthesis and water cycle. Its current callsite and production ownership were not established in the inspected API path. Do not expand this catalogue as a substitute for topic-independent engine capability; treat it as existing presentation data requiring a separate content-ownership decision.

### 4.4 Legacy LessonPlayer HTML template

lesson_player.py contains a full HTML/JS template and imports JSXGraph from jsDelivr. The script tag has no Subresource Integrity hash. MDN documents SRI as a way to verify that CDN-delivered resources have not been unexpectedly modified.

The template also constructs table HTML by string concatenation and assigns it to innerHTML. One interpolated value is the element label from widget data. If that value can originate from AI-generated or otherwise untrusted lesson payloads, this is an HTML injection sink. The source-to-sink trust path has not been fully proven in this pass, so record it as a security review item rather than a confirmed exploitable vulnerability.

The Python generate_html method JSON-serializes step/meta/diagram objects and escapes closing-script prefixes by replacing </ with </. This helps prevent embedded JSON from terminating the script element, but it does not make later innerHTML assignments safe.

The inspected API route list and imports do not call LessonPlayer.generate_html. This template may be legacy or a separate consumer; production reachability remains unresolved.

### 4.5 Current Next.js lesson rendering

app/page.tsx uses KaTeX renderToString inside dangerouslySetInnerHTML with trust=false. This is a constrained math-rendering path, not a general user-authored HTML renderer. React text rendering elsewhere should remain text-only; do not infer a repository-wide sanitization guarantee from this one call.

---

## 5. Accessibility and sanitization

- The optional accessible-content group lists markdown-it-py, Bleach and BeautifulSoup.
- The optional readability-accessibility group lists textstat, regex, python-bidi and Unidecode.
- No actual import or adapter edge for these packages was established in the inspected API, Next.js page, lesson-player, diagram, graph or ingestion modules.
- The colour contrast helper is a deterministic calculation, not a complete accessibility audit.
- WCAG 2.2 requires at least 4.5:1 contrast for normal text and 3:1 for large text at AA; colour must not be the only means of conveying information.
- The lesson UI still requires keyboard navigation, focus order, screen-reader semantics, zoom/reflow, captions/transcripts, reduced motion, contrast and audio-control evaluation.
- A general sanitization service is not established. The optional package list is not evidence that HTML sanitization is active.

---

## 6. Cross-cutting architecture corrections required

### 6.1 Capability health must be derived

Replace the conceptual hard-coded shared capability list with a registry-derived health report. Each entry should distinguish:
- declared;
- registered;
- handler importable;
- dependency ready;
- target worker available;
- authorized;
- resource policy available;
- oracle verified;
- production eligible.

A static label must never imply a live handler.

### 6.2 Separate ingestion responsibilities

Before implementation:
- select one canonical upload/ingestion entry point;
- make PDF, DOCX and plain-text parsers adapters behind a shared file admission contract;
- keep OCR as an explicit optional worker with language-pack and binary readiness;
- preserve page/paragraph provenance;
- keep extracted material pending review until a trusted reviewer action is authenticated;
- choose durable shared storage rather than unverified local SQLite on a serverless API;
- isolate parsing/OCR with CPU, RSS, wall-time and output-byte budgets.

### 6.3 Separate voice synthesis from the API process

Required design:
- bounded durable queue and dedicated worker;
- process-level concurrency and model-memory admission;
- provider-specific deadlines and hard process termination;
- model asset digest/licence/readiness records;
- bounded cache with eviction and disk quota;
- output-size streaming cap during generation, not only after;
- atomic job state transitions, retries, idempotency and stale-job recovery;
- per-job immutable provider metadata, not shared mutable last_* fields;
- load/throughput testing on the actual free-tier resource envelope.

### 6.4 Rendering trust boundary

- Treat model-generated text, diagram labels, chemistry symbols and document-derived content as untrusted display data.
- Prefer textContent/React text nodes for plain text.
- If rich HTML is truly required, sanitize with a maintained sanitizer at the final output boundary and re-sanitize after transformations.
- Pin and verify third-party scripts with SRI or bundle them locally; use a restrictive CSP.
- Validate SVG attribute names/values and URL-bearing attributes, not only text labels.

---

## 7. External technical references

- pypdf security documentation: decompression output and PDF object recovery limits: https://pypdf.readthedocs.io/en/6.6.1/user/security.html
- FastAPI BackgroundTasks: same-process execution and recommendation to use a queue/worker for heavy computation: https://fastapi.tiangolo.com/tutorial/background-tasks/
- SymPy parsing documentation: parse_expr uses eval and should not be used on unsanitized input: https://docs.sympy.org/latest/modules/parsing.html
- OWASP DOM-based XSS Prevention: use textContent for untrusted text and avoid innerHTML: https://cheatsheetseries.owasp.org/cheatsheets/DOM_based_XSS_Prevention_Cheat_Sheet.html
- MDN Subresource Integrity: integrity hashes protect externally loaded CDN resources against unexpected modification: https://developer.mozilla.org/en-US/docs/Web/Security/Practical_implementation_guides/SRI
- W3C WCAG 2.2: contrast, use of colour and audio control criteria: https://www.w3.org/TR/WCAG22/

External documentation supports the security and reliability principles. It does not prove the exact pypdf/SymPy versions installed in the target deployment.

---

## 8. Audit limitations and next batch

This pass did not:
- inspect every file in the repository for every possible optional-package import;
- run the API, parser, OCR, voice or browser code;
- test malicious PDF/DOCX/HTML/SVG payloads;
- measure CPU/RSS/latency/concurrency/cache growth;
- inspect live Render service settings or connected account resources;
- prove whether legacy LessonPlayer or the three ingestion modules have external callers outside the inspected API path;
- create or deploy a worker, queue, persistent disk or OCR provider.

**Next batch:** create a canonical 58-row independent-oracle implementation tracker and a reproducible benchmark protocol/data schema. Then complete a targeted callsite proof for legacy ingestion/rendering helpers and reconcile health/registry declarations against actual runtime capability state. Only after that should Runtime Admission implementation sequencing be frozen.

**Current conclusion:** optional package groups, source modules and health labels are not proof of deployed services. The most important cross-cutting blockers are hard voice cancellation/worker isolation, durable shared ingestion storage, OCR adapter readiness, crosstab-like output limits in ingestion/retrieval, SymPy parse_expr security review, and a derived capability health registry. No code or deployment changes were made.


## 9. Supplemental API call-graph reconciliation

A later focused source pass traced the actual /api/lesson route through QuestionRouter, TaskPlanner, ExecutionOrchestrator, CapabilityCatalog, EngineRegistry, GlobalCore, EngineOutputValidator and AIEngine.generate_lesson.

Important correction to the earlier subsystem summary:
- GlobalCore.route is not called directly by the API route handler; it is called by ExecutionOrchestrator.
- ExecutionOrchestrator validates the plan and catalogue hash, but it does not enforce the complete Runtime Admission contract in document 04.
- QuestionRouter currently exposes 22 direct capability names; 31 shared-helper IDs are absent from its route contracts.
- EngineOutputValidator accepts 18 direct capability IDs plus domain_query. Six routeable direct IDs are blocked by the validator; five direct IDs are not routeable.
- The 22 knowledge_search route contracts are not accepted by EngineOutputValidator.
- The 55-case matrix calls GlobalCore directly and therefore does not test this full production path.

See architecture/19-api-lesson-execution-and-capability-reachability.md for the exact counts and capability lists.

This is a high-priority integration gap, not evidence that the 58 direct handlers are absent from source. No code or tests were changed.


## 10. Supplemental QuestionRouter prompt truthfulness finding

QuestionRouter's prompt describes graph, diagram, arithmetic, OCR and document capabilities as global tools. The current EngineRegistry has only three callable tools: safe_arithmetic, symbolic_math and graph_engine. Diagram generation is a separate module/path; PDF ingestion and OCR modules are not callable EngineRegistry registrations or exposed through the current upload API.

The prompt therefore overstates current tool availability for diagram/OCR/document. Only registered and admitted tools should be described as callable. See architecture/29-question-router-unit-grounding-audit.md.
