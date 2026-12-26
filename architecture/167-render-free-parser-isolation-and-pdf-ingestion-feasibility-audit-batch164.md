# 167 — Render Free Parser Isolation & PDF Ingestion Feasibility Audit (Batch 164)

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 164 — source-current parser and deployment-runtime feasibility audit  
**Document ID:** MINDLOOM-RENDER-PARSER-167  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — current public main-branch source read + official Render documentation  
**Parent documents:** 153–166  
**Scope:** Current PDF parser source, current Render Blueprint and requirements, actual free compute envelope, background-worker/job limitations, parser sandbox feasibility, $0-compatible supported-format decision.  
**Change type:** Documentation only. No source code, requirements, Render config, service, environment variable, deployment, test or account changed.

---

## 0. Executive decision

**The current Render Free deployment is not a credible isolated hostile-PDF parsing environment.** This is not a claim that PDF parsing can never run on a 512 MB machine; it is a conclusion that the current deployment shape does not provide a proven, separately isolated parser worker with hard per-job CPU/RSS/disk/network boundaries.

Current source evidence on main:
- Render Blueprint declares one Python Free web service, started as uvicorn api.index:app.
- It declares Python 3.12.0 and no separate worker service.
- requirements.txt does not include pypdf, OCR engine, or a document sandbox runtime.
- The PDF ingestion module imports pypdf lazily; the dependency is not present in the inspected requirements file.
- The PDF utility reads the complete file into memory, then parses from BytesIO.
- It allows 25 MiB input and up to 500 pages, but has no demonstrated hard CPU, RSS, decoded-stream, object-count, image-pixel or process timeout boundary.
- OCR is an optional callback; no production OCR provider/binary is configured in the inspected docs/source.

Official Render Free service constraints:
- 0.1 CPU and 512 MB RAM;
- Free web service spins down after 15 minutes without inbound traffic and takes about one minute to spin back up;
- filesystem is ephemeral and changes are lost on restart/redeploy/spin-down;
- no persistent disk;
- no scaling beyond one instance;
- no one-off jobs;
- no SSH/shell access for Free services;
- Render says Free instances are not intended for production;
- background workers have no Free compute plan.

Therefore, **do not enable untrusted PDF ingestion on the existing Render Free API as an in-process background task or FastAPI BackgroundTasks operation.** A Python subprocess alone is not evidence of a sandbox if the API and parser share the same service memory/CPU/host boundary and no enforceable per-job cgroup/container policy is established.

## 1. Exact current repository source snapshot

Repository: boni321th-cyber/MindLoom-user  
Branch: main  
Files read:
- render.yaml — blob SHA 02f46afd35cf1c6254127a2d6b5ea41846ce4f02
- requirements.txt — blob SHA 90fda6a87ec984f543e9f3d4bb28be4e973110d3
- api/index.py — blob SHA c288ab37654eb93cd88c575644b135dcce62fdee
- src/engines/pdf_knowledge_ingestion.py — blob SHA aad722d49aa082ad58e001528f6e25bf65778735
- docs/PDF_OCR_INGESTION.md — blob SHA 45c8dfa24594d9aef45ed36ae2e7143e5dffd085

This is a GitHub source audit of current main at inspection time. It does not inspect the live Render service's actual environment, process memory, runtime package installation, logs or account state.

## 2. Render Blueprint evidence

The current render.yaml contains:
- type: web;
- name: mindloom-api;
- runtime: python;
- plan: free;
- build command: pip install -r requirements.txt;
- start command: uvicorn api.index:app --host 0.0.0.0 --port $PORT;
- health path: /api/health;
- Python version: 3.12.0;
- Groq and Supabase environment entries.

There is no:
- background worker;
- parser service;
- job queue service;
- persistent disk;
- parser-specific environment;
- CPU/memory quota;
- per-job process/container profile;
- parser network-denial configuration.

The current service is a single web API. A BackgroundTasks callback would still execute inside the same service instance and is not an independent worker security boundary.

## 3. Current dependency evidence

requirements.txt contains FastAPI, Pydantic, Groq, python-dotenv, Uvicorn, edge-tts, piper-tts, lameenc, miniaudio and google-genai.

It does not list:
- pypdf;
- OCR engine/runtime such as Tesseract;
- PDFium/MuPDF/Ghostscript;
- ClamAV;
- a container runtime;
- a dedicated document conversion sandbox.

The PDF module's lazy import means the source file can exist while the dependency is absent from the inspected requirements file. The current docs correctly say no OCR provider, language pack or binary is assumed in production.

Do not add a parser dependency just to make an import pass. First decide whether the runtime can safely execute it and whether the feature is actually required.

## 4. Exact PDF parser behavior on current main

Source-confirmed:
- suffix must be .pdf;
- local path must exist, be a file and not be a symlink;
- input is rejected above 25 * 1024 * 1024 bytes;
- complete file is loaded by Path.read_bytes();
- bytes must begin with %PDF-;
- pypdf.PdfReader is created from BytesIO(raw) with strict=True;
- encrypted PDF is rejected;
- page count is limited by configurable max_pages capped at 500;
- page.extract_text() runs synchronously;
- exceptions per page become empty text;
- optional OCR callback receives the parsed page object and one-based page number;
- output text is truncated to 20,000 characters per page;
- hash is calculated over the complete raw bytes;
- success is labelled ingested_not_verified.

### 4.1 What these controls do not establish

They do not establish:
- memory bound for parser object graph;
- decoded PDF stream limit;
- xref/object count limit;
- recursion/depth limit;
- embedded file policy;
- JavaScript/Launch/OpenAction detection;
- image pixel/decode limit;
- CPU/wall timeout;
- process kill on timeout;
- network isolation;
- temporary disk quota;
- parser crash containment;
- OCR time/memory budget.

The 25 MiB file-size check occurs before reading, but the whole file is still copied into process memory. The 500-page limit is checked after constructing PdfReader and evaluating its page tree. It therefore cannot by itself bound all pre-page-count parser work.

## 5. Render Free compute feasibility

| Capability | Render Free documented state | Consequence |
|---|---|---|
| CPU | 0.1 CPU | Low throughput; parser CPU competes with API requests |
| RAM | 512 MB total service allocation | API, AI SDKs, voice libraries and parser share a small envelope |
| Separate background worker | No Free worker compute plan | No free Render-native parser worker |
| One-off isolated job | Not supported for Free web services | Cannot rely on Render one-off jobs |
| SSH/shell | Not available on Free service | No operational shell for manual parser diagnosis |
| Persistent disk | Not supported on Free web services | Parser temp files are ephemeral; no durable local staging |
| Scale out | Single instance only | Cannot isolate parser load by adding free replicas |
| Idle behavior | Spin down after 15 minutes; ~1 minute cold start | Not suitable for predictable async job SLA |
| Filesystem | Ephemeral; reset on restart/redeploy/spin-down | Local upload/temp files cannot be durable |

Sources:
- https://render.com/docs/free
- https://render.com/docs/compute-plans
- https://render.com/docs/background-workers
- https://render.com/docs/disks

## 6. Why API BackgroundTasks is not an isolation boundary

FastAPI/Starlette background tasks execute as part of the web service process lifecycle. Even if a callback is scheduled after the HTTP response:
- it shares the same service's CPU/RAM budget;
- a parser memory spike can cause the API process to be killed;
- CPU saturation delays lessons/auth/API responses;
- a native parser crash can destabilize the service;
- no per-job network namespace or filesystem sandbox is created by BackgroundTasks;
- process restart loses in-memory task state.

Moving synchronous parsing to a thread pool changes event-loop blocking behavior but does not create a security or resource boundary. A subprocess is also insufficient unless the platform can enforce and verify per-process memory/CPU/time/network restrictions and terminate the complete process tree.

## 7. $0 architecture options

### Option A — Safe narrow pilot on existing API
- accept only small UTF-8 TXT and Markdown;
- strict bytes/encoding/line/character limits;
- no archives, HTML, SVG, office formats, images, audio or video;
- no third-party parser or conversion engine;
- persist the source bytes and workflow metadata in a durable external store;
- perform only bounded text decoding/normalization in the API;
- keep source unverified and retrieval disabled until rights/review gates pass.

This is the only candidate that may fit the existing deployment without adding a new compute service, subject to measured request-body, memory and concurrency behavior. It is not yet implemented as an upload feature.

### Option B — PDF parsing outside Render Free
Possible only after a separate execution platform is selected that can enforce:
- hard memory and CPU limits;
- wall timeout and process-tree termination;
- no network;
- disposable filesystem;
- non-root execution;
- bounded temp storage;
- job concurrency and queue controls;
- durable job state and retries.

Cloudflare Workers can be useful for streaming ingress but are not automatically a drop-in PDF parser sandbox. The previously audited Worker Free CPU/memory/request constraints and lack of arbitrary native binaries mean a Worker should not be assumed capable of running pypdf/OCR safely or efficiently. A separate compatible compute platform may have no $0 production option.

### Option C — trusted pre-reviewed PDF corpus only
If $0 is a hard constraint:
- ingest trusted, curated PDFs from repository-controlled source acquisition;
- do not expose arbitrary learner PDF upload;
- process only during controlled offline development/research on a machine with resource isolation;
- publish approved extracted data through the evidence registry;
- clearly distinguish curated ingestion from learner upload.

This is a product limitation, not a dummy implementation. It is safer than pretending arbitrary PDF parsing is production-ready.

## 8. Decision matrix

| Option | Arbitrary user PDF | $0 on current Render | Isolation evidence | Decision |
|---|---|---|---|---|
| FastAPI BackgroundTasks | Technically possible to call parser | Yes, but same service | No | Reject |
| Thread pool | Technically possible | Yes, same service | No | Reject |
| Plain subprocess without OS/platform limits | Technically possible | Yes | Insufficient | Reject |
| Separate Render background worker | Yes, if hardened | No Free worker plan | Potentially, but paid | Not $0 |
| Cloudflare Worker parser | Unproven for pypdf/OCR | Free limits apply | Different runtime; no native parser assumption | Not selected |
| Small TXT/Markdown decoding | Yes, narrow types | Potentially | Low parser complexity, still needs request caps | Candidate |
| Trusted offline PDF ingestion | Controlled source set | Potentially using developer environment | Depends on controlled environment | Candidate, not learner upload |

## 9. Hard decision

**For the existing $0 Render Free deployment, arbitrary learner PDF upload and parsing must remain disabled until a separate isolated parser runtime is proven.**

Do not:
- call PDFKnowledgeIngestion from a public API route;
- wrap it in FastAPI BackgroundTasks and call it isolated;
- add pypdf to requirements solely to make the current code path execute;
- assume the 25 MiB/500-page caps protect the service;
- expose OCR callback as a public arbitrary code path;
- claim malware scanning, PDF sanitization or parser sandboxing exists.

Small TXT/Markdown ingestion can be evaluated separately with strict request limits and measured memory/concurrency. It still requires the upload intent, storage, owner, quota, rights and review lifecycle from Batches 162–163.

## 10. Required evidence before PDF feature can be reconsidered

1. Select a runtime with hard per-job RSS/CPU/time/network/filesystem isolation.
2. Verify whether the service can run a disposable container/process with no secrets and no outbound network.
3. Build a representative legitimate corpus: Bangla and English textbook PDFs, scanned PDFs, vector-text PDFs, tables, equations, multi-column pages and image-heavy pages.
4. Build adversarial corpus from safe, non-executable malformed PDFs, huge object trees, excessive streams, large images, encrypted PDFs and active-content examples.
5. Record p50/p95/p99 CPU, RSS, wall time, decoded bytes and output size by file class.
6. Set budgets below observed safe ceilings with a safety margin.
7. Verify parser timeout kills the entire child process tree and does not affect API health.
8. Verify concurrency admission prevents multiple parser jobs from exhausting the service.
9. Verify OCR separately; no OCR provider is assumed available at $0.
10. Run independent correctness checks for page count, page text and Bangla glyph preservation.
11. Only then enable PDF for a tightly capped allowlist.

No benchmark was run in this documentation batch.

## 11. Next sequence

1. Reconcile the parser contract with the actual product requirement: learner uploads vs trusted curriculum source ingestion.
2. If learner PDF upload is not essential for the first release, keep it disabled and finish the safe TXT/Markdown lifecycle first.
3. Inspect the current request body limits and any existing upload endpoints before designing the text-only path.
4. Assess whether an approved free-tier isolated compute service exists; do not assume one.
5. If none exists, document the no-PDF constraint as an explicit product boundary rather than weakening isolation.
6. No code, dependencies, tests or Render configuration should change until the owner approves the narrow feature scope and evidence gates.

**Final status:** IN_RESEARCH / DRAFT. Current Render Free deployment is not a proven isolated parser platform. Arbitrary user PDF ingestion is not approved for that runtime; narrow text-only ingestion and trusted offline PDF processing remain separate candidates. No implementation or deployment changed.
