# Supplemental Appendix — Non-Capability Import and Call-Site Audit

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Document ID:** MINDLOOM-NON-CAPABILITY-IMPORT-AUDIT  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — source and deployment configuration audit  
**Scope:** document/OCR ingestion, retrieval, visualization/rendering, accessibility, audio and optional-library import/call-site alignment.  
**Change type:** Documentation only. No application code, dependencies, tests, database, merge or deployment changed.

---

## 0. Audit method and evidence boundary

This pass compared:
- requirements.txt and requirements-optional groups;
- Render build/start configuration;
- API imports/routes;
- engine imports and call sites;
- PDF/RAG/voice/rendering modules;
- relevant repository tests.

This is a source/configuration audit, not a live Render container import test. No production runtime package probe, load test, OCR execution or TTS benchmark was run. Statements about deployed package availability are derived from the committed Render build command, not from direct access to the live container.

---

## 1. Optional dependency groups versus actual code use

### 1.1 Documents/OCR

Optional group: requirements-optional/documents-ocr.txt
- pypdf
- python-docx
- python-pptx
- openpyxl
- Pillow
- pytesseract

Observed code use:
- pypdf is imported lazily by PDFKnowledgeIngestion and RAGKnowledgeBase.
- python-docx is imported lazily by RAGKnowledgeBase for DOCX extraction.
- No active import/call site found for python-pptx, openpyxl, Pillow or pytesseract in the inspected runtime modules.
- No Tesseract executable installation, PDF rasterizer, or image-to-page adapter is declared in Render configuration.
- pytesseract is a Python wrapper; installing it alone does not install the native Tesseract binary or convert a pypdf PageObject into an OCR-ready image.

### 1.2 Visualization

Optional group: requirements-optional/visualization.txt
- matplotlib, plotly, altair, seaborn, schemdraw.

No imports/call sites for these packages were found in the inspected active runtime. Current Next.js frontend uses React, KaTeX, CSS/HTML and browser-native rendering. The graph code uses NumPy/SymPy and has incomplete frontend integration; it does not use Plotly/Matplotlib.

### 1.3 Accessible content and readability

Optional groups:
- requirements-optional/accessible-content.txt: markdown-it-py, bleach, beautifulsoup4.
- requirements-optional/readability-accessibility.txt: textstat, regex, python-bidi, Unidecode.

No active imports/call sites for these packages were found in the inspected application/engine files. This does not mean the UI has no accessibility support: app/page.tsx contains ARIA labels/live regions, app/layout.tsx declares lang="bn", and globals.css includes prefers-reduced-motion rules. It means these optional libraries are not currently implementing the accessibility/readability behavior.

### 1.4 Audio worker

Optional group: requirements-optional/audio-worker.txt lists edge-tts, faster-whisper, soundfile and librosa.

Observed code use:
- edge-tts is used by VoiceEngine.
- faster-whisper, soundfile and librosa have no active import/call site in the inspected code.
- The active VoiceEngine also uses piper-tts[alignment], lameenc, miniaudio and google-genai, which are installed in base requirements.txt rather than being isolated in the optional audio group.
- No speech-to-text route/worker using faster-whisper was found.

### 1.5 Animation/rendering

Optional group includes manim, CairoSVG and svgwrite. No active import/call site was found in the inspected app/engine files. Current board writing uses React/HTML/CSS and browser rendering. A legacy HandwritingEngine embeds Canvas JavaScript, but no active API/Next.js call site was found.

### 1.6 Science and domain libraries

- SymPy and NumPy are imported by graph_spec, graph_lesson and symbolic_math_executor.
- SciPy is imported lazily by StatisticsEngine.
- RDKit, ChemPy and Cantera are imported lazily by ChemistryEngine.
- Current DNA sequence, geography, astronomy, MIDI and many engineering calculations use Python standard library, not Biopython/scikit-bio, GeoPandas/Cartopy, Astropy/Skyfield, music21/pretty_midi or PyVista.
- Pint, Pymunk and Z3 are listed in optional inventory but are not integrated into the current 58 capability handlers audited here.

---

## 2. Render deployment alignment

Source: [render.yaml](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/render.yaml)

- Render build installs only requirements.txt.
- Render declares one web service, started with Uvicorn.
- No separate audio worker, OCR worker, rendering worker or durable job worker is declared.
- No persistent disk is declared for SQLite knowledge storage or local audio cache.

Consequences:
1. Optional dependency groups are not installed by the committed Render build command.
2. pypdf/python-docx document ingestion is not available in the base Render image unless separately installed through an unrecorded deployment action.
3. SymPy/NumPy/SciPy/RDKit/ChemPy/Cantera readiness is not established by requirements.txt; capability execution can fail when optional handlers are called.
4. Local SQLite knowledge storage and /tmp audio cache are not durable across Render restarts/deploys and are not shared between multiple service instances.
5. A package appearing in library_readiness.py does not mean a worker is deployed.

---

## 3. Library readiness is discoverability, not integration

Source: [library_readiness.py](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/src/engines/library_readiness.py)

The readiness inventory uses importlib.util.find_spec and labels many groups as inventory_only. find_spec proves only that Python can discover a module spec in the current interpreter. It does not prove:
- module import succeeds;
- native DLL/shared-library loading succeeds;
- model files are present;
- adapter/handler is wired;
- API route calls the adapter;
- worker is deployed;
- target Render image has the dependency;
- capability correctness or resource limits.

Readiness should be represented as separate states: declared, discoverable, importable, adapter-integrated, target-image-ready, smoke-tested, independently-verified and production-admitted.

---

## 4. Document ingestion and OCR — multiple partial paths, no single active upload flow

### 4.1 PDFKnowledgeIngestion

Source: [pdf_knowledge_ingestion.py](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/src/engines/pdf_knowledge_ingestion.py)

- Uses pypdf lazily.
- Source bounds include PDF bytes up to 25 MiB, page count up to 500, per-page extracted text up to 20,000 characters and aggregate extracted text up to 10 million characters.
- Image-only/scanned pages require an injected ocr_callback.
- No OCR implementation is provided by the class itself.
- The callback receives a pypdf page object and page index. pytesseract does not directly OCR a pypdf PageObject; a page rasterizer/image conversion path is required.
- No active production call site was found in the API/GlobalCore/Next.js entry paths inspected.
- Tests verify that scanned pages are marked OCR-required when no callback is supplied; they do not establish a real Tesseract end-to-end OCR deployment.

### 4.2 UniversalKnowledgeIngestion

Source: [universal_knowledge_ingestion.py](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/src/engines/universal_knowledge_ingestion.py)

- Handles text/Markdown content and chunking.
- No DOCX/PPTX/XLSX/PDF OCR adapter is provided by this module.
- No active API upload route was found that calls it and persists user-uploaded content into the deployed RAG store.

### 4.3 RAGKnowledgeBase

Source: [rag_knowledge_base.py](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/src/engines/rag_knowledge_base.py)

- Supports PDF, DOCX, TXT and Markdown extraction.
- PDF extraction uses pypdf; DOCX uses python-docx.
- No OCR is performed. Pages with no embedded text are marked/skipped as OCR-required.
- PPTX and XLSX are not supported by the current extraction code despite being listed in documents-ocr.txt.
- Uses a local SQLite database (default path under data/knowledge) with FTS5 where available and lexical fallback; this is not a vector/embedding implementation.
- Source-level ingestion caps include 50 MiB document bytes, up to 1,000 PDF pages and up to 25 million extracted characters; large extraction is materialized in memory before persistence.
- RAGKnowledgeBase is used by the subject-engine knowledge_search path, but no authenticated document-upload API/UI route was found. Repository tests populate the store directly from Python.
- The SQLite path is ephemeral on the current Render configuration and is not shared between instances.

### 4.4 Architectural duplication and deployment gap

There are at least three separate ingestion/extraction shapes:
1. UniversalKnowledgeIngestion for text/Markdown chunking;
2. PDFKnowledgeIngestion for PDF pages plus optional injected OCR callback;
3. RAGKnowledgeBase with its own PDF/DOCX/TXT/Markdown extraction and SQLite persistence.

These do not form one wired ingestion contract. PDFKnowledgeIngestion's OCR callback is not integrated into RAGKnowledgeBase; the same PDF extraction concern is implemented twice; no API upload flow connects user files to the RAG store.

Required architecture decision:
- select one canonical extraction interface and make PDF/DOCX/TXT/MD adapters feed it;
- OCR must be a real adapter with page rasterization, native binary/model readiness, size/time limits and a worker boundary;
- persist approved chunks in a durable/shared store;
- keep user upload optional and separate from lesson generation;
- do not install every parser/OCR package in the API image.

---

## 5. Visualization and graph rendering

### 5.1 Current graph code is only partially wired

Sources:
- [graph_spec.py](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/src/engines/graph_spec.py)
- [graph_lesson.py](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/src/engines/graph_lesson.py)
- [graph_topic.py](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/src/engines/graph_topic.py)
- [ai_engine.py](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/src/ai_engine.py)
- [app/page.tsx](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/app/page.tsx)

- graph_spec imports NumPy and SymPy at module import.
- AIEngine tries to import graph_spec._clean and catches failure.
- If _clean_expr is unavailable, the current graph normalization condition treats the expression as valid rather than failing closed. This contradicts the adjacent comment that unavailable graph support should downgrade graph steps to text.
- app/page.tsx renders graph-kind board content as text/KaTeX content; it does not plot graph coordinates or mount a chart/graph renderer.
- graph_lesson and graph_topic generate graph lesson steps, but no active API/Next.js call path was established in this audit.
- Legacy LessonPlayer embeds JSXGraph from a jsDelivr CDN, but the current Next.js app does not import that Python-generated player and package.json does not declare JSXGraph.

### 5.2 Consequences

- Plotly/Matplotlib/Altair/Schemdraw are not current rendering dependencies.
- The current frontend is largely browser-native HTML/CSS/KaTeX/ARIA and does not need those heavy server-side libraries for its existing board.
- A registered graph capability is not proof of a visible graph.
- If NumPy/SymPy are absent in Render, graph expression validation can be disabled while graph-kind steps remain accepted.
- A future graph renderer should consume a strict declarative graph schema (bounded domain, bounded samples, supported functions/expressions, output dimensions), not evaluate arbitrary model text in the browser.

### 5.3 Legacy rendering modules

- LessonPlayer uses remote JSXGraph CDN assets.
- HandwritingEngine embeds a separate HTML Canvas player.
- No active API/Next.js import/call site was found for either in the inspected entry paths.
- These should be classified as legacy/unwired until a call graph and runtime test prove otherwise; do not count them as active browser-native visual teaching.

---

## 6. Accessibility and bilingual presentation

Positive evidence:
- app/layout.tsx sets html lang="bn".
- app/page.tsx has labelled controls, status/error roles, board/caption live regions and aria labels.
- app/globals.css includes prefers-reduced-motion rules.
- KaTeX is used for mathematical rendering.

Gaps to verify:
- board-writing and caption live regions update frequently; per-word updates may overwhelm screen-reader announcements. Use a concise step-level announcement channel and keep decorative progressive writing out of the live region.
- board options use role=menu/menuitem; inspect keyboard arrow-key/focus behavior or use a simpler disclosure pattern.
- bilingual English spans inside a Bengali document may need lang="en" annotations for correct pronunciation.
- no automated axe/accessibility browser suite was found in the inspected tests.
- optional readability/accessibility libraries are not imported; they are not substitutes for semantic HTML, keyboard, screen-reader, contrast and reduced-motion testing.

---

## 7. Audio pipeline — active but not isolated

### 7.1 Dependency placement

Sources:
- [requirements.txt](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/requirements.txt)
- [audio-worker.txt](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/requirements-optional/audio-worker.txt)
- [voice_engine.py](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/src/engines/voice_engine.py)

- Base requirements install edge-tts, piper-tts[alignment], lameenc, miniaudio and google-genai for every API deploy.
- The optional audio-worker group lists edge-tts, faster-whisper, soundfile and librosa, but the latter three have no active code call site found.
- Piper/lameenc/miniaudio/google-genai are not consistently placed in the optional audio group.
- VoiceEngine is used in the API process; no separately deployed audio worker exists in render.yaml.

### 7.2 Provider and model lifecycle

- VoiceEngine is cached as a process singleton via lru_cache(maxsize=1); Piper model object is cached in that process.
- Piper model/config can be downloaded at runtime from Hugging Face; each file has a 200 MiB cap, but no pinned immutable revision or SHA-256 verification was found.
- Environment variables can override model/config URLs.
- Cache files are stored under /tmp/mindloom-audio in the API path; no TTL, size quota or eviction policy was found.
- _key_locks is a dictionary keyed by cache hash and has no eviction policy.
- Process restart loses the local audio cache/model files; a cold process may download the model again.

### 7.3 Timeout, cancellation and concurrency

- Voice generation is run in a worker thread with a timeout.
- On timeout, the caller returns and signals a timed_out event, but Python cannot forcibly terminate the already-running thread. Provider/network/native work may continue after the API reports timeout.
- No hard process/container kill boundary or bounded audio semaphore was found.
- Multiple concurrent Piper synthesis requests can share the process-cached model; no global resource reservation/queue is defined.
- Audio chunk accumulation uses a bytearray before final API size validation; there is no pre-generation output budget.
- The API caps raw audio after generation at 10 MiB. Base64 expansion makes the JSON representation about 13.3 MiB before metadata and framework copies.

### 7.4 Word alignment and frontend timing

Sources:
- [voice_engine.py](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/src/engines/voice_engine.py)
- [api/index.py](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/api/index.py)
- [lesson-audio.mjs](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/app/lesson-audio.mjs)
- [page.tsx](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/app/page.tsx)

- Edge-TTS and Piper can provide word/phoneme timing; VoiceEngine maps those boundaries back to source text.
- Gemini TTS returns no word boundaries in the current adapter; alignment_complete=false.
- prepare_text transforms symbols and normalizes pronunciation. Spoken replacements such as “সমান” do not always map to the original source symbol “=”, so partial alignment is expected.
- API converts Python codepoint offsets to JavaScript UTF-16 code-unit offsets; tests cover Unicode alignment. This is a correct compatibility boundary.
- Frontend preserves exact provider boundaries where spans match and estimates only unmatched words.
- estimateTeachingBoundaries distributes time by segment/character length; it is an approximation, not measured phoneme/word alignment.
- The UI notice describes the fallback as sentence-based, but the implementation is character-weighted within segments.
- Existing reliability documentation claims no guessed timer substitutes for missing word timestamps; that statement is contradicted by the active fallback. Documentation/UI wording should say exact provider alignment where available, estimated timing for unmatched words, and no exact-sync claim for Gemini mode.

### 7.5 Voice job lifecycle and persistence

Sources:
- [api/index.py](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/api/index.py)
- render.yaml
- Supabase migration tree

- API creates voice job records in voice_generation_jobs and schedules work with FastAPI BackgroundTasks.
- BackgroundTasks is an in-process post-response task, not a durable queue. A process restart can interrupt work; no separate worker claim/lease/heartbeat/recovery loop exists.
- The repository tree contains no committed migration defining voice_generation_jobs; live schema existence and constraints are therefore unverified.
- Job results store base64 audio in a JSONB result field; there is no explicit DB result-size constraint in the code contract.
- The insert payload does not bind a user_id/owner; the GET path retrieves by job UUID using service-role access. The UUID therefore behaves as a bearer capability. Add owner binding or short-lived signed access, and rate-limit polling.
- Expiry is 10 minutes in application logic; cleanup is triggered during new job creation, not by a scheduled sweeper.
- No idempotency key/attempt counter/lease recovery is present in the inspected voice job contract.

### 7.6 Voice tests and missing evidence

Existing tests cover:
- provider fallback and cache behavior;
- long text chunking;
- word-boundary mapping and partial alignment;
- UTF-16 offset conversion;
- job state transitions and failure isolation.

Missing:
- hard termination of timed-out native/provider work;
- concurrent Piper memory/CPU stress;
- model hash/signature verification;
- cache size/TTL eviction;
- worker restart/recovery and duplicate-job idempotency;
- actual Render image/provider readiness;
- max-output generation budget before synthesis;
- job ownership/access-control tests;
- exact synchronization accuracy benchmark against forced alignment/audio annotation.

---

## 8. High-priority architecture corrections

| Priority | Finding | Required architecture response |
|---|---|---|
| P0 | Categorical crosstab can materialize up to 100M dense cells | Sparse output or category-product admission cap before allocation |
| P0 | OCR package list does not create a working OCR path | Add page rasterizer + Tesseract/native binary or supported OCR service; bounded worker; integration tests |
| P0 | Document ingestion paths are duplicated and not connected to upload API | One canonical extraction interface and one authenticated optional upload path |
| P0 | RAG SQLite path is ephemeral/unshared on Render | Durable shared storage or explicitly non-persistent guest-only scope |
| P0 | Audio BackgroundTasks is not a durable worker; timeout cannot kill thread | Bounded process/worker queue with lease, hard kill, retry/idempotency and recovery |
| P0 | Voice result base64 can exceed 13 MiB and is only capped after synthesis | Pre-generation audio duration/byte budget; object storage URL instead of JSONB base64 |
| P0 | Voice job has no owner binding in insert/read contract | Bind user/guest principal and authorize polling; signed short-lived guest capability if needed |
| P0 | Graph validation fails open when NumPy/SymPy import unavailable | Fail closed: downgrade graph step to text or return unavailable; never treat missing validator as valid |
| P1 | Graph board renders caption text, not a plot | Implement bounded declarative browser SVG/canvas renderer or disable graph capability claim |
| P1 | Voice alignment docs overstate exactness | Explicit exact/estimated/unaligned states; do not label estimated timing as true word alignment |
| P1 | Optional dependency groups are not reflected in Render deployment | Explicit per-service dependency manifests; base API must not install unused heavy libraries |
| P1 | piper model downloads are not hash-pinned | Pin immutable revision and verify SHA-256 before loading |
| P1 | Voice cache and keyed locks are unbounded | Add TTL, disk quota, lock eviction and cache observability |
| P1 | Library readiness only checks module discoverability | Separate discoverability/import/adapter/target-image/verified states |
| P2 | Legacy LessonPlayer/HandwritingEngine are unreferenced in active UI | Mark legacy or integrate with explicit ownership and tests |
| P2 | Accessibility libraries unused; UI has partial native support | Automated axe + keyboard + screen-reader + reduced-motion regression suite |

---

## 9. Release posture

- Document/OCR: not production-integrated as a user upload feature; OCR is not implemented end-to-end.
- RAG retrieval: subject-engine knowledge_search can query a local SQLite store, but upload, durability and multi-instance persistence are not established.
- Visualization: graph sanitization/rendering path is incomplete; optional plotting packages are not used.
- Accessibility: native ARIA/reduced-motion support exists, but automated accessibility evidence is incomplete.
- Audio: TTS is active, but runs in the API process with non-durable BackgroundTasks, unbounded caches and estimated timing for missing provider boundaries.
- Optional dependency readiness: no capability is target-image-ready solely because find_spec reports a package.

No production readiness claim should be made until these gaps are closed or explicitly accepted with a documented lower-risk scope.


### Target Render verification limitation

The Render workspace connected in this session is not the MindLoom deployment workspace. No service, environment variable, metric or deploy in that separate workspace was inspected or changed. Target-image package readiness therefore remains UNVERIFIED; conclusions here are based on the repository's committed Render configuration and source code only.
