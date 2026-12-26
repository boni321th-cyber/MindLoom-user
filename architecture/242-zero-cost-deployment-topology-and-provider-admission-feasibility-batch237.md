# Zero-Cost Deployment Topology & Provider Admission Feasibility Audit

**Document ID:** MINDLOOM-ARCH-ZERO-242  
**Research batch:** 237  
**Status:** IN_RESEARCH / DRAFT — repository, connected-account and public-plan audit only  
**Source baseline:** main HEAD 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Scope:** render.yaml, vercel.json, README deployment notes, connected Vercel/Render resource visibility, Supabase Free limits and provider admission feasibility.

## 1. Executive finding

The intended $0 topology is not currently proven deployed:
- render.yaml defines a Render Free Python 3.12 FastAPI web service named mindloom-api.
- vercel.json defines a Next.js deployment with FastAPI rewritten through Vercel Functions and explicitly sets api/index.py maxDuration=30.
- README says no Vercel project is linked to this repository and Render has not been deployed/connected to the frontend.
- Read-only connected-account inspection confirms no Vercel project linked to boni321th-cyber/MindLoom-user in the accessible Hobby team and no mindloom-api service in the accessible Render workspace. These account results are limited to the connected accounts; they do not prove no other team/account exists.

Therefore the architecture must distinguish:
1. repository deployment configuration;
2. actual connected-host deployment state;
3. public plan limits;
4. measured production capacity.

Do not claim MindLoom is live on Vercel or Render until the exact deployment/service is visible and health checks pass.

## 2. Repository topology

### Vercel
vercel.json:
- Next.js framework;
- build/install commands;
- api/index.py deployed as a Python Function;
- maxDuration=30 seconds;
- /api/* rewritten to /api/index.py.

The 30-second function duration is an explicit project override. Vercel Hobby Fluid Compute now documents a 300-second default/maximum, but this repository config limits this function to 30 seconds unless changed and redeployed. Sources: https://vercel.com/docs/functions/limitations and https://vercel.com/docs/functions/configuring-functions.

### Render
render.yaml:
- one web service named mindloom-api;
- Python 3.12;
- plan: free;
- pip install -r requirements.txt;
- Uvicorn api.index:app;
- /api/health check;
- Supabase/Groq environment variables.

No background worker, queue or persistent disk is declared.

### Frontend API routing
README documents NEXT_PUBLIC_API_BASE_URL as an optional Render API origin. When empty, relative /api routing uses the Vercel FastAPI function. This means two possible hosting modes exist, but only one should be the authoritative production API origin at a time unless explicit failover/routing and shared budgets are implemented.

## 3. Connected-account snapshot (read-only)

- Accessible Vercel team reports Hobby plan.
- No project linked to boni321th-cyber/MindLoom-user was returned by the Vercel project query.
- Accessible Render workspace returned three services; none was named mindloom-api.
- No Vercel deployment was created, no Render service was created, and no environment variables were read or changed.

This snapshot is limited to the connected Vercel team and Render workspace visible to the current connection. Other teams/accounts are outside this inspection.

## 4. Vercel Hobby implications

Current Vercel docs:
- Fluid Compute is enabled by default for new projects.
- Hobby Function maximum duration is 300 seconds; Pro/Enterprise can go to 800 seconds and 1,800 seconds beta for eligible runtimes.
- Standard Function memory is 2 GB on Hobby.
- concurrency scales automatically based on demand.
- Hobby usage includes 4 hours Active CPU, 360 GB-hours Provisioned Memory and 1 million invocations; overage is not a free unlimited capacity guarantee.

Sources:
- https://vercel.com/docs/functions/limitations
- https://vercel.com/docs/fluid-compute
- https://vercel.com/docs/functions/usage-and-pricing

MindLoom's current vercel.json overrides the function duration to 30 seconds. Do not use the platform's 300-second maximum as evidence that this repo's current function can run for 300 seconds.

Vercel auto-scaling does not imply unlimited free provider concurrency. It can scale application invocations while the shared Groq/Gemini account quota and Supabase database remain bottlenecks. A shared provider admission limit is still required.

## 5. Render Free implications

Render's official Free docs state:
- free web services spin down after 15 minutes without inbound traffic;
- cold start is about one minute;
- local filesystem is ephemeral and changes are lost on restart, redeploy or spin-down;
- free web services are not intended for production;
- free web services consume a 750-hour monthly workspace allowance;
- other service types, including background workers, do not support Free instances.

Sources:
- https://render.com/docs/free
- https://render.com/pricing
- https://render.com/docs/disks

Implications:
- Render Free is suitable for preview/testing and a low-availability prototype, not a production always-on API or durable worker.
- local SQLite, voice cache, uploaded files and parser artifacts cannot be treated as durable shared storage.
- no free Render background worker can be assumed.
- a web-service BackgroundTask remains process-bound and can be interrupted by deploy/restart/sleep.
- Render Free cannot satisfy a long-running parser/TTS queue architecture by itself.

## 6. Supabase Free as shared admission state

Current Supabase Free docs report:
- 500 MB database quota per project;
- shared CPU/RAM resources;
- project pause after about one week of low activity;
- no automatic backups on Free.

Sources:
- https://supabase.com/pricing
- https://supabase.com/kb/faqs/platform/free-project-pausing
- https://supabase.com/docs/guides/platform/database-size

Supabase can support lightweight shared rate-limit/provider-budget RPCs, but it is not an unlimited Redis replacement. Keep admission state compact:
- fixed-window counters per provider/model/time window;
- a small number of shared in-flight leases with expiry;
- aggregate token/audio usage counters;
- short retention and bounded cleanup;
- no per-token/per-chunk event rows.

Measure database write/query load before increasing RPC frequency. If the free database pauses or is unavailable, provider admission must fail closed or return a safe degraded state rather than bypass global budgets.

## 7. Recommended $0 topology

### Primary recommendation
Use one authoritative API host:
- Vercel Hobby frontend + FastAPI Function for bounded synchronous requests;
- Supabase Free for durable learner data and small shared admission state;
- Groq provider under strict shared request/token budgets;
- browser-native speech or explicitly bounded TTS fallback where suitable.

Constraints:
- keep current 30-second API maxDuration unless changed through an approved, measured deployment decision;
- only R0/R1 bounded capabilities can be considered for synchronous execution after measurement;
- R2 heavy scientific parsing, arbitrary PDF/DOCX/OCR and long voice jobs remain disabled/deferred until an isolated worker exists;
- no durable background task claim based on FastAPI BackgroundTasks;
- no unbounded provider fallback/retry;
- no local SQLite persistence claim.

### Render Free alternative
If the owner prefers Render Free for the API:
- frontend must set NEXT_PUBLIC_API_BASE_URL to the exact Render service URL;
- Render CORS allowlist must include exact frontend origin;
- expect cold start and service sleep;
- use Supabase for durable state;
- keep API requests short and bounded;
- do not depend on local files, SQLite or background workers;
- treat as prototype/preview, not production SLA.

### Dual-host caution
Do not leave Vercel and Render serving the same API without an explicit origin policy. If both are active:
- both must share the same provider budget and rate-limit state;
- API version and contract digest must match;
- auth/CORS/proxy trust must be consistent;
- idempotency and request receipts must be shared;
- fallback behavior must not double-submit provider requests.

Prefer one primary and one explicit failover only after shared admission and health-aware routing are proven.

## 8. Provider budget feasible on $0

A low-cost shared Supabase RPC can enforce:
- maximum provider calls per request;
- global provider request/token windows;
- per-model in-flight count;
- daily token reservation;
- cooldown/circuit state;
- TTS audio-second and concurrency budgets.

Implementation must avoid one database write for every token/chunk. Reserve once before a provider call and reconcile once afterward. Use TTL leases for crashed invocations. Store aggregate counts, not raw prompts or secrets.

For Vercel serverless, in-memory semaphores alone are insufficient across instances. For Render Free, one instance may simplify local concurrency but it sleeps and is not production-reliable. The shared database is the common coordination layer, but its Free-plan limits must be measured.

## 9. Background-work decision

No current $0 host combination in the repository proves durable, always-on worker execution:
- Render Free has no Free background-worker service type.
- Vercel Functions are request-bounded; Vercel Workflows/Queues/Daemons have separate product/plan/beta constraints and must not be assumed free.
- FastAPI BackgroundTasks execute in the web process and are not durable.

Therefore:
- do not accept large document ingestion or long TTS as fire-and-forget jobs;
- use short synchronous requests only where they fit the configured function duration;
- otherwise defer/disable until a real durable worker/queue plan is approved;
- a queued status in Supabase is not proof a worker will execute the job.

## 10. Acceptance criteria

- Exact Vercel project and Render service are linked/visible before deployment claims.
- One authoritative API origin is selected.
- Vercel maxDuration is explicit and matches the intended synchronous request budget.
- Render Free is labelled prototype/preview only.
- Supabase provider admission state stays within measured DB limits.
- Provider budget is shared across all active API hosts.
- No durable worker claim without a durable worker/queue.
- R2/R3 capabilities remain blocked without isolation.
- TTS/parser operations fit configured host duration or are deferred.
- No provider call can bypass global budget when a host is unavailable.
- Current connected-account state is refreshed before release.

## 11. Status and next work

- Repository config: inspected.
- Vercel connected account: Hobby team; no MindLoom-user project found in accessible team.
- Render connected workspace: no mindloom-api service found.
- Supabase: public Free plan limits researched; user's live project configuration not queried.
- No host project/service/deployment/environment was changed.
- No code/test/dependency/database/migration change.

**Status remains IN_RESEARCH / DRAFT.**

**Next:** Batch 238 — synthesize the free-tier runtime admission matrix by capability resource class (R0–R3), provider cost/latency budget, and subject-engine disposition; identify which capabilities can run synchronously on the actual configured host and which must remain blocked. No implementation before owner approval.
