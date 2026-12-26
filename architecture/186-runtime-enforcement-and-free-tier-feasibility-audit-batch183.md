# Runtime Enforcement Architecture & Free-Tier Feasibility Audit

**Document ID:** MINDLOOM-ARCH-VERIFY-186  
**Research batch:** 183  
**Status:** IN_RESEARCH / DRAFT — read-only runtime and platform feasibility audit; no infrastructure changes  
**Source baseline:** main at 56bb17cee4f6416a10aa33e1bd8664a921ac86aa  
**Documentation branch:** docs/mindloom-architecture-plan  
**Parent documents:** 147–152, 166–185  
**Scope:** Reconcile rights/evidence/provider/parser/oracle architecture with the actual Render/Supabase free-tier configuration, repository runtime dependencies and currently visible Render workspace. Define what is feasible at $0 without pretending it is production-scale.

## 1. Executive decision

The current free-tier target can support a constrained prototype/demo and a small synchronous API workload. It cannot support the full target architecture as a reliable production system with durable ingestion workers, isolated arbitrary file parsing, embedding workers, heavy scientific verification and 1,000–10,000 concurrent users.

**Architecture decision under strict $0:**
- keep the Render Free service request path lightweight and bounded;
- use Supabase as the durable metadata/auth/rate-limit store, not local SQLite;
- do not enable arbitrary PDF/DOCX/OCR parsing on the Render API;
- do not run sentence-transformers/Qdrant/large audio models in the API;
- defer durable background jobs, large source ingestion, heavy oracle execution and bulk provider crawling;
- prefer Postgres FTS/structured lookups over local SQLite/vector workers until a safe durable worker exists;
- preserve source/rights/claim metadata and fail closed when an operation cannot be completed safely;
- label this configuration PROTOTYPE / LIMITED PREVIEW, not production-ready.

Do not remove safety controls to meet a $0 budget. If a feature requires a worker, persistent storage, isolation or throughput that the free plan does not provide, defer that feature.

## 2. Repository runtime audit

### 2.1 Render Blueprint

Current render.yaml on main declares:
- one web service named mindloom-api;
- runtime Python;
- plan free;
- build command pip install -r requirements.txt;
- start command uvicorn api.index:app;
- no background_worker, cron_job, workflow or private service;
- Supabase URL/publishable key/service-role key and AI provider keys as environment configuration.

This is a single web service, not a distributed application topology.

### 2.2 Dependencies installed in the API image

Current requirements.txt includes:
- FastAPI, Pydantic, Groq, python-dotenv, Uvicorn;
- edge-tts;
- piper-tts with alignment;
- lameenc and miniaudio;
- google-genai.

Optional worker manifests exist:
- requirements-optional/audio-worker.txt includes faster-whisper, soundfile and librosa;
- requirements-optional/embedding-worker.txt includes sentence-transformers, qdrant-client and rank-bm25.

Those optional files are not referenced by render.yaml. The base API requirements still install Piper/audio dependencies, so worker separation is incomplete for audio. The embedding stack is not installed by the current API build.

### 2.3 Rate limiting — positive existing capability

The current API rate-limit helpers explicitly state counters live in Supabase so limits are shared across serverless instances. api/index.py calls the Supabase RPC, and the repository contains migrations for the shared counter table/function.

Current default limits in src/api_rate_limit.py:
- lesson generation: authenticated 6/minute and 100/day; guest 3/minute and 20/day;
- voice: authenticated 30/minute and 300/day; guest 12/minute and 100/day;
- rate-limit mode defaults to enforce/fail-closed;
- guest IP bucket identifiers are hashed;
- IPv6 clients are grouped by /64;
- trusted proxy hop count defaults to one.

This is a stronger baseline than a process-local counter. It still adds database work to requests and must be load-tested against Supabase Free connection, CPU, storage and egress budgets.

### 2.4 Local persistence and queue findings

- RAGKnowledgeBase defaults to local SQLite at data/knowledge/mindloom_rag.sqlite3, overridable by MINDLOOM_RAG_DB.
- Render Free has an ephemeral filesystem; local SQLite, uploaded files and audio files disappear on spin-down/restart/redeploy.
- No durable queue or separate worker is declared in render.yaml.
- FastAPI BackgroundTasks in the API are used for request-associated cleanup tasks; they are not a durable job queue and do not survive process termination.
- The repository tree has no Supabase Storage bucket provisioning migration. This does not prove that no bucket exists in the Supabase dashboard; it means the repo does not currently declare it as infrastructure-as-code.
- The API's file-upload route/UI remains unproven; shared RAG programmatic byte ingestion is not a production browser upload lifecycle.

### 2.5 Current Render account visibility

Read-only inspection of the currently accessible Render workspace found:
- three services, all web services;
- zero background workers;
- no service named mindloom-api.

This means the repository's render.yaml is not represented by a MindLoom API service in the currently visible workspace. It does not prove that no MindLoom service exists in another Render workspace/account. No service was modified.

## 3. Current official platform limits

### 3.1 Render Free web service

Current Render documentation and compute-plan table state:
- 0.1 CPU and 512 MB RAM for the Free web service plan;
- 15 minutes without inbound traffic causes spin-down;
- wake-up takes about one minute;
- local filesystem changes are lost on spin-down, restart and redeploy;
- no persistent disks, no scaling beyond one instance, no one-off jobs, no shell/SSH access;
- 750 Free instance hours per workspace per month;
- unusually high service-initiated traffic to external databases/APIs/object storage may trigger suspension;
- Render explicitly says Free instances should not be used for production applications.

Sources: [Render Compute Plans](https://render.com/docs/compute-plans), [Render Deploy for Free](https://render.com/docs/free), [Render Background Workers](https://render.com/docs/background-workers), [Render Persistent Disks](https://render.com/docs/disks).

A background worker is a separate continuously running service that polls a queue. Render's Free plan list supports free web services, Postgres, Key Value and static sites; it does not provide a free background-worker compute plan. A free Key Value instance is in-memory and loses state on restart, so it is not a durable queue.

### 3.2 Supabase Free

Current Supabase pricing page lists:
- 500 MB database size;
- shared CPU and 500 MB RAM;
- 5 GB egress and 5 GB cached egress;
- 1 GB file storage;
- free projects pause after one week of inactivity;
- maximum two active projects.

Supabase Storage documentation states the Free global file-size limit cannot exceed 50 MB; per-bucket limits may be lower.

The Free pricing page lists daily backups under Pro, not Free. Therefore do not assume managed daily backup/point-in-time recovery on the Free plan.

Sources: [Supabase Pricing](https://supabase.com/pricing), [Supabase Storage Upload Limits](https://supabase.com/docs/guides/storage/uploads/file-limits).

These limits are shared platform budgets, not a guarantee of 50,000 active users or a particular concurrency level.

## 4. Runtime placement matrix

| Capability | $0 placement feasibility | Decision |
|---|---|---|
| Authentication and authorization | Supabase Auth/DB | Keep; enforce RLS and least privilege |
| Shared API rate limit | Supabase RPC/table | Keep; measure DB load and fail-closed behavior |
| Small API orchestration | Render Free web request | Keep bounded; short timeout and small response |
| Lesson generation through external LLM API | Request path | Possible within provider quotas; no guarantee of free quota/latency |
| Small deterministic calculations | API process | Allow only bounded, low-memory operations with independent checks |
| Heavy scientific computation | API process has 0.1 CPU/512 MB | Defer or restrict to tiny workloads; no blanket 25-engine capability claim |
| Source metadata lookup | Bounded provider API call | Possible if rights/SSRF/rate limits pass; no bulk crawling |
| Arbitrary PDF/DOCX parsing | No isolated free worker | Disabled/deferred |
| OCR | Heavy parser/model runtime | Disabled/deferred |
| Local SQLite RAG | Render ephemeral filesystem | Not durable; do not use as production source of truth |
| Postgres FTS | Supabase DB | Preferred low-cost retrieval candidate; benchmark query/DB limits |
| Local embeddings/reranking | Optional sentence-transformers/Qdrant worker not deployed | Defer |
| External embeddings | Provider cost/terms/egress | Only if explicitly budgeted and rights allow |
| Durable job queue | No free durable worker; free KV is volatile | Not available in current $0 topology |
| Audio TTS | Base API installs Piper/edge-tts dependencies | Limit to bounded requests; test RAM/CPU/provider quotas; move heavy alignment/Whisper to a worker when available |
| Heavy audio transcription/alignment | Optional worker dependencies not deployed | Defer |
| Rights PDP | Small deterministic DB/API check | Feasible as synchronous DB policy operation |
| Claim verification | Small exact oracles inline | Feasible only for bounded capabilities; long-running independent oracle jobs deferred |
| Outbox projection consumer | No worker declared | Use synchronous DB projections or read-time canonical checks for critical revocation; defer asynchronous bulk projection |
| Bulk source refresh/revalidation | No worker/cron declared | Defer; do not hide in request BackgroundTasks |
| Large source storage | Supabase Free 1 GB total, 50 MB per file | Strict quotas; only permitted content and metadata |
| 1,000–10,000 concurrent users | Single 0.1 CPU instance + shared Free DB | Not supportable as a credible guarantee; load-test only for measured limits |

## 5. Recommended $0 operating profile

### 5.1 Keep enabled

- Authenticated API endpoints and Supabase-backed shared rate limiting.
- Short synchronous lesson generation within explicit provider/request budgets.
- Small structured subject-engine operations that do not load heavy scientific packages.
- Lightweight source metadata and permitted excerpts, with operation-specific rights.
- Postgres FTS/structured filters as a candidate retrieval path, protected by RLS.
- Compact claim provenance and release metadata in normalized Supabase tables.
- Small voice requests only after measuring Piper/Edge TTS behavior and provider terms.

### 5.2 Disable or defer

- General browser file uploads and arbitrary PDF/DOCX ingestion.
- OCR, archive expansion and large document parsing.
- Local SQLite as durable RAG or learner knowledge storage on Render.
- Sentence-transformers, Qdrant and local reranking in the API.
- Long-running or durable background jobs and unbounded FastAPI BackgroundTasks.
- Bulk source acquisition/crawling and scheduled refresh without a real worker.
- Large-scale audio transcription/alignment.
- Heavy numerical/scientific jobs that exceed measured CPU/RAM budgets.
- Any promise of 1,000–10,000 concurrent users or production uptime on this free topology.

### 5.3 Retrieval fallback

If a safe durable worker is unavailable:
- use canonical Supabase registry tables and Postgres FTS for small permitted text/evidence records;
- avoid a separate local SQLite source of truth;
- store only rights-cleared metadata/excerpts;
- filter by tenant, source status, rights version, evidence status and claim scope at read time;
- block retrieval immediately when canonical rights are revoked, even if derived physical cleanup is pending;
- do not create embeddings unless storage, external provider and retention rights are explicitly approved.

This is a constrained retrieval mode, not a substitute for a full vector/RAG pipeline.

## 6. $0 architecture boundary

The following topology is the maximum safe baseline under the currently inspected plans:

- **Frontend:** static hosting (subject to bandwidth/build budgets).
- **API:** one Render Free web service, 0.1 CPU/512 MB, request-bound only.
- **Database/auth:** Supabase Free Postgres/Auth; shared rate-limit RPC and canonical metadata.
- **File storage:** Supabase Storage only for small, rights-cleared objects within 1 GB total and 50 MB per-file cap; no repo-declared bucket exists yet.
- **Retrieval:** Postgres FTS/structured lookups; no local SQLite persistence on Render.
- **Jobs:** none durable; no background worker/cron service in current Render Blueprint/account view.
- **Parser:** no untrusted document parser in API.
- **Embeddings:** none locally; external embedding use requires explicit cost/rights approval.
- **Verification:** short synchronous deterministic oracles only; high-risk claims remain blocked or require human review.
- **Voice:** bounded synthesis only; no long-running transcription/alignment worker.
- **Rate limiting:** existing Supabase-backed shared counter; load-test database pressure.
- **Revocation:** canonical DB status check/read-time denial; synchronous critical invalidation; no reliance on a nonexistent worker.

## 7. Production and scaling conclusion

Render explicitly describes Free instances as unsuitable for production. The Free web plan has one 0.1 CPU/512 MB instance, no horizontal scaling, no persistent disk and cold starts. Supabase Free has a 500 MB database, 500 MB shared RAM, 1 GB file storage, 5 GB egress and no daily backup feature listed on that plan.

Therefore the strict $0 configuration cannot honestly be described as:
- production-ready for a critical learning platform;
- durable for local SQLite or uploaded documents;
- capable of heavy 25-engine scientific computation;
- capable of reliable asynchronous ingestion/verification;
- proven for 100, 500, 1,000, 5,000 or 10,000 concurrent users.

The correct product status is a limited prototype/demo until real load, recovery, storage, rights, security and availability tests prove otherwise. A future production plan needs explicit budget for durable workers, compute, storage, backups and monitoring. This document does not authorize spending or upgrades.

## 8. Next architecture gates

1. Decide whether the $0 profile is explicitly prototype-only.
2. Confirm the intended Render workspace and whether a MindLoom service should exist there; no service was created here.
3. Remove reliance on local SQLite for durable data before any production claim.
4. Decide the minimal Postgres FTS schema and read-time rights filtering.
5. Measure actual API dependency import/memory footprint, especially Piper/audio packages.
6. Benchmark shared Supabase rate-limit RPC under realistic concurrency and pool limits.
7. Add storage bucket policies only after rights/tenant schema approval.
8. Defer parser/embedding workers until a suitable isolated runtime is approved.
9. Define a load test with concurrency steps and explicit success/error/latency/resource thresholds.
10. Do not enable a feature whose safety depends on a worker that is not deployed.

## 9. Final status

**IN_RESEARCH / DRAFT.** The free-tier architecture is a constrained prototype topology, not the final production architecture. The current repository has a single Render Free web service definition, optional audio/embedding worker dependency files but no worker services, a Supabase-backed shared rate limiter, and local SQLite RAG that cannot be durable on Render Free.

Read-only Render workspace inspection found three web services and zero background workers; no mindloom-api service is visible in that workspace. No resources were changed.

No code, dependencies, environment variables, service, database, storage bucket, queue, migration, merge or deployment changed.

**Next:** Batch 184 — $0-compatible capability admission policy and request-budget matrix across all 25 Subject Engines, including CPU/RAM/time/DB/API quotas and explicit defer/deny behavior for heavy capabilities.
