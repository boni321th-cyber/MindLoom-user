# 154 — Learner-Facing Capability Execution, Voice Reliability & Release-Boundary Audit (Batch 151)

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 151 — learner-facing execution and voice reliability deep audit  
**Document ID:** MINDLOOM-LEARNER-RUNTIME-VOICE-AUDIT-154  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — source-grounded audit and proposed acceptance contract; no runtime implementation  
**Parent documents:** 04–24 and 128–153  
**Application baseline:** main at 56bb17cee4f6416a10aa33e1bd8664a921ac86aa  
**Architecture baseline:** docs/mindloom-architecture-plan at c96b047aff2b819ef766ec329ba689cc2837645c  
**Change type:** Documentation only. No application code, SQL, database, dependency, test, workflow, merge or deployment changed.

> This audit extends the existing architecture work; it does not create another registry, executor, job system or lesson pipeline. Documents 04–07 and 19–24 remain the governing contracts. This document records newly reconciled source evidence, corrects unsafe assumptions, and defines the next narrow evidence gates.

---

## 0. Executive decision

MindLoom's main risk is no longer merely missing capability declarations. The deeper problem is that several learner-facing paths do not yet enforce the same execution, correctness, reliability and release guarantees.

The audit confirms five high-priority findings:

1. **Capability declarations are not equivalent to a learner-reachable verified capability.** Existing router, planner, GlobalCore, shared registry, output validator and lesson release paths still have distinct contracts. The existing 58 subject-capability declaration-pair inventory (57 unique ID strings; documents 19–20) remains the source inventory; no new parallel inventory should be created.
2. **Voice polling can consume the same per-user quota as voice-job creation.** The client polls every 800 ms; both job creation and status polling call the same authenticated voice helper and the same voice:user:<id> bucket. The default fixed-window allowance is 30 requests per 60 seconds. A continuously pending job can therefore hit 429 at roughly 24 seconds when requests fall in the same minute window. This is a deterministic configuration/code-path conflict, not a claim that every request will fail at exactly 24 seconds: the SQL limiter uses wall-clock-aligned fixed windows, so the exact failure point depends on when polling begins.
3. **A database job row plus FastAPI BackgroundTasks is not a durable worker.** The API inserts a queued row, then attaches the actual synthesis function to an in-process response background task. The database persists status, not the execution itself. There is no observed worker claim lease, heartbeat, attempt counter, reclaim loop, fencing token or durable queue consumer in the inspected path.
4. **The teaching board does not yet have word-to-write-unit synchronization.** Provider word boundaries are mapped to narration source spans, but each teaching unit's pronunciation and explanation are merged into one segment. The board then reveals the full written fragment proportionally across the segment's overall audio interval. This is segment-level animation, not verified word-to-grapheme teaching alignment.
5. **Voice model and cache identity are not reproducible enough.** Piper model and config are fetched from Hugging Face's moving main revision without a pinned commit or content digest; the cache identity does not include model/config hashes. The voice engine also retains per-text locks in an unbounded dictionary, and its timeout path can return while a daemon synthesis thread is still alive.

**Release conclusion:** Do not claim voice production reliability, durable background processing, word-synchronized handwriting, or full capability readiness based on the current implementation. The safe next step is a focused documentation/contract batch followed by isolated implementation slices and measurable acceptance tests. Do not add a paid worker, Redis, Celery, new queue service or new model provider as a shortcut.

---

## 1. Evidence method and scope

### 1.1 Source set

The following main files were inspected directly:

- api/index.py
- src/api_rate_limit.py
- src/engines/voice_engine.py
- app/page.tsx
- app/lesson-audio.mjs
- supabase/migrations/20261220000000_mindloom_api_rate_limits.sql
- supabase/migrations/20261222090000_restore_private_api_rate_limit_rpc.sql
- supabase/migrations/20261222052619_mindloom_voice_generation_jobs.sql
- supabase/migrations/20261223160045_mindloom_voice_job_ownership.sql
- src/engines/global_core.py
- src/engines/question_router.py
- src/engines/task_planner.py
- src/engines/execution_orchestrator.py
- src/engines/engine_registry.py
- src/engines/output_validator.py
- src/engines/capability_catalog.py
- src/engines/learning_analytics.py
- src/engines/diagnostic_reasoning.py
- render.yaml, requirements.txt, and relevant test modules.

The architecture review also reconciled documents 04–24 and 128–153. Documents 147–153 already contain curriculum evidence registry schema, threat model, runtime integration, relational model, migration security and database test strategy. This audit does not re-specify those registry entities.

### 1.2 Evidence labels

- **CONFIRMED — source:** directly visible in the inspected source/migration.
- **CONFIRMED — official behavior:** documented by the upstream platform/library.
- **INFERRED RISK:** follows from combined source and documented behavior but has not been reproduced against a running deployment.
- **NOT VERIFIED:** requires local tests, actual Render configuration or live Supabase inspection.
- **PROPOSED:** target contract, not implemented.

A code-path audit is not a production runtime test. No live Render instance, Supabase project, provider quota, device performance or learner session was exercised in this batch.

---

## 2. Voice quota collision — exact request arithmetic

### 2.1 Current code path

The authenticated helper _authenticated_voice_user():

1. authenticates the bearer token;
2. calls _enforce_rate_limits();
3. uses user_bucket("voice", user_id);
4. supplies voice_limits(True).

Both of these routes call that helper:

- POST /api/lesson/voice/jobs — creates a job;
- GET /api/lesson/voice/jobs/{job_id} — polls the same job.

The default voice_limits(True) is 30 requests per 60 seconds and 300 per day. The frontend waits 800 ms between status requests. It does not inspect Retry-After; after a non-202 response it exits the loop, then treats the non-OK response as a voice error.

### 2.2 Exact calculation

At a continuous 0.8-second interval:

60 / 0.8 = 75 polling requests per minute.

The same bucket permits 30 total voice requests per 60-second window. The initial POST consumes one request. Therefore a continuously pending job can exceed the quota well before the five-minute client deadline. If the requests all fall in one aligned window, the first denied request occurs around the 24-second mark; if polling starts near a window boundary, the precise elapsed time changes.

The limiter migration aligns the window using epoch-time floor division, increments a shared row atomically and returns retry_after. The later migration moves the counter to the private schema while preserving fixed-window semantics.

### 2.3 Classification

**CONFIRMED — source:** shared bucket and rate policy; 800 ms client loop; 429 handling without retry logic.  
**INFERRED RISK:** jobs taking longer than the quota horizon can fail in the learner UI even when synthesis itself is still processing.  
**NOT VERIFIED:** live environment overrides for MINDLOOM_VOICE_USER_PER_MINUTE, actual Supabase RPC deployment and real production polling traces.

### 2.4 Required correction

Do not simply raise the per-user quota to 75/minute. That hides the coupling and increases request/database load.

Separate operation classes:

- **Create budget:** expensive voice-job submissions, per-user and global admission.
- **Poll budget:** lightweight status reads, with a lower request frequency and a separate bucket.
- **Concurrency budget:** maximum active synthesis jobs per user and globally.
- **Provider budget:** provider-specific in-flight calls and daily/monthly cost ceiling.

Preferred polling design:
- initial poll delay around 1–2 seconds, then bounded exponential backoff with jitter while status is queued/processing;
- respect Retry-After for 429/503 responses;
- stop polling on terminal states or explicit cancellation;
- consider server-sent events only if hosting/lifecycle cost is measured; do not add a WebSocket service by default;
- return next_poll_after_ms or equivalent server guidance if useful, but never make the client infer provider state.

Acceptance:
- a 5-minute pending job must not fail merely because status polling consumed the create quota;
- polling must be bounded under many concurrent clients;
- tests must cover fixed-window boundary conditions, 429, 503, abort, tab close and duplicate job creation.

---

## 3. Voice job durability and recovery

### 3.1 Current persisted schema

The current voice migration defines:
- UUID primary key;
- status constrained to queued, processing, completed or failed;
- JSONB result and error;
- created_at and expires_at;
- expiry index;
- RLS enabled;
- direct anon/authenticated table access revoked;
- service_role granted table access.

A later migration adds nullable user_id referencing auth.users(id) and an owner/expiry index. The API filters reads by both job ID and authenticated owner.

This is a useful ownership boundary. It does not create a durable execution system.

### 3.2 Current execution lifecycle

The route:
1. inserts the queued row through the service-role REST path;
2. calls background_tasks.add_task(_run_voice_job, ...);
3. returns HTTP 202.

The background function:
1. patches status to processing;
2. calls synchronous voice synthesis;
3. stores completed result or failed error.

There is no atomic job claim and no observed mechanism to recover a queued/processing row after the process exits.

### 3.3 Failure windows

| Failure point | Current likely outcome | Required target behavior |
|---|---|---|
| Process exits after row insert, before task starts | queued row remains until expiry/pruning | durable message remains claimable |
| Process exits during synthesis | processing row can remain stranded | lease expires; another worker safely reclaims |
| Worker completes synthesis but dies before result update | repeated synthesis possible | idempotent completion/attempt receipt |
| Completion update fails | job may remain processing | retry completion without losing generated result where possible |
| Two workers start same job | no atomic claim shown | one valid lease/fencing token owns the attempt |
| User retries after uncertain response | duplicate job may be created | idempotency key binds equivalent request |
| Job expires while worker is active | pruning can race with work | retention and active lease semantics prevent premature deletion |

### 3.4 Target state machine

Proposed state transitions:

queued → leased → processing → completed

Retryable failure:

processing → retry_wait → queued

Terminal outcomes:

failed_permanent, cancelled, expired

A separate attempt record or append-only event should capture:
- attempt ID;
- worker identity;
- lease owner and expiry;
- fencing token / monotonically increasing attempt number;
- started_at, heartbeat_at, completed_at;
- bounded, redacted failure code;
- provider/model revision;
- idempotency key;
- input digest and output digest.

A worker must claim atomically, heartbeat while processing and conditionally complete only if it still owns the current fencing token. A stale worker must not overwrite a newer attempt's result.

### 3.5 Queue choice under the $0 constraint

Do not assume Supabase Queues is universally available. Current official Supabase documentation describes Queues as Public Alpha. The quickstart states pgmq requires a supported Postgres version (15.6.1.143 or later), and queue type matters: unlogged queues sacrifice message durability. Regular logged PGMQ queues are the only candidate to evaluate for durable work.

The preferred low-infrastructure candidate is a **Postgres-backed queue/outbox**, but only after:
1. live Supabase project identity and Postgres version/plan are read-only verified;
2. pgmq availability and plan limits are checked;
3. queue schema/function ACL and RLS are reviewed;
4. message claim/visibility/ack semantics are verified;
5. duplicate delivery and worker crash recovery are tested locally;
6. no client role can invoke privileged queue operations;
7. the queue and authoritative job row are updated transactionally where required.

Do not equate “exactly once within a visibility window” with exactly-once external side effects. Provider calls can succeed while acknowledgement fails. The worker must be idempotent, and duplicate synthesis must be controlled with a stable job/input key.

If pgmq is unavailable, the fallback should be a small Postgres lease/outbox implementation with FOR UPDATE SKIP LOCKED, explicit lease expiry and fencing—not a new Redis/Celery dependency. That fallback itself requires concurrency tests and database review.

A single free Render web process is not a reliable continuously running worker. If the hosting plan cannot keep a worker alive, the architecture must not promise immediate background completion. Evaluate bounded inline synthesis or opportunistic API-triggered queue draining only as an explicit trade-off; neither is a substitute for a durable always-on worker. Never silently assume a paid Render worker.

---

## 4. Voice timeout, thread and cache resource risks

### 4.1 Timeout does not terminate the work

The voice engine starts daemon threads for provider synthesis and calls thread.join(timeout). If the thread remains alive, it sets a timeout event and returns None; the worker thread may continue running until the provider call returns. The timeout event helps cleanup a temporary file, but it does not cancel the underlying network call or terminate CPU/native work.

**Impact:** request/job can be marked failed while synthesis continues consuming thread, CPU, network and memory. Repeated timeouts can accumulate orphan work.

**Required:** use provider-native async cancellation/timeouts where available; otherwise move non-cooperative synthesis behind a process boundary that can be terminated, with strict process count and memory admission. A Python thread timeout is not a hard execution timeout.

### 4.2 Unbounded per-input lock retention

_key_locks stores one lock for each unique content-derived cache key and does not evict it. An authenticated user can submit many distinct texts. Even if audio cache files are later pruned, the lock dictionary can retain keys indefinitely for the process lifetime.

**Required:** use bounded single-flight coordination with safe lock lifecycle, or a bounded cache/lock map with race-safe reference counting. Do not naïvely remove a lock while another caller is waiting on it.

### 4.3 Cache and temporary disk

The cache defaults to /tmp/mindloom-audio on the API path. Render's ephemeral filesystem can be cleared on restart/redeploy; cache persistence is therefore an optimization, never authoritative job storage. The current synthesis path builds chunk output in memory in some branches and later encodes audio as base64 in the response.

**Required:**
- enforce text, output byte, duration and total per-process cache limits before unbounded allocation;
- stream to a bounded temporary file where practical;
- verify actual encoded file size before reading/base64 encoding;
- cap JSON response bytes and avoid unnecessarily large base64 responses;
- implement TTL + total-byte LRU cleanup with concurrent-writer safety;
- keep job metadata/result durability separate from local cache;
- include provider/model/config/normalizer/voice parameters in cache identity;
- never rely on ephemeral local files for cross-instance retrieval.

### 4.4 Piper model supply-chain integrity

The Piper model and JSON config default to Hugging Face URLs resolving from the mutable main branch. The loader checks file size but does not verify an expected SHA-256 or immutable commit revision. The model/config are loaded as a pair.

Hugging Face documents revision support and recommends a full commit hash for reproducibility. A branch name can move; separate file fetches can resolve to different revisions if the repository changes between calls.

**Required model manifest:**
- model repository ID;
- immutable full commit SHA;
- exact model and config file paths;
- expected SHA-256 for each file;
- model license and attribution record;
- voice locale and architecture;
- preprocessing/normalization version;
- runtime/provider package versions;
- compatibility test fixture hash.

The runtime must fail closed if a downloaded artifact digest differs. Do not silently fetch main at request time. For the $0 tier, decide between packaging a permitted model artifact in an appropriate release/cache, prewarming a bounded cache, or disabling Piper fallback when verified assets are unavailable. Model download must not block the first learner request.

---

## 5. Word-to-board synchronization contract

### 5.1 Existing pipeline

The frontend builds one narration text by combining:
- optional step introduction;
- each sequence unit's pronounce;
- the unit's explain.

For a sequence unit, the builder constructs a single spoken segment containing both pronunciation and explanation, then associates the entire segment with unit.write.

The provider returns word-boundary events. The API maps provider word events to source spans. The frontend indexes those spans by segment. The board reveal function:
- takes all timed words in a pronounce segment;
- computes the first start and last end;
- calculates one overall progress ratio;
- reveals a proportional number of characters from the full write string.

This is a visual approximation. The first matched word can start a board unit, but the code does not know which subsequent spoken word corresponds to which grapheme, formula token or board operation. Existing JavaScript tests verify unit-level reveal at a synthetic first-word boundary; they do not prove intra-unit token-to-board mapping or natural-provider timing accuracy.

### 5.2 Why this matters pedagogically

For a teacher-like experience, the student should see a meaningful writing action at the same time that the teacher explains that action. Proportional character reveal can:
- reveal half of a mathematical symbol or Bangla grapheme cluster;
- expose an entire formula before the corresponding explanation;
- reveal the final word late even if the spoken word occurred early;
- fail on pronunciation expansions (for example, a symbol spoken as multiple words);
- drift when punctuation, normalization or provider word segmentation differs;
- show a fragment without a semantic teaching boundary.

The issue is not just animation smoothness. It is a mismatch between linguistic time and semantic board operations.

### 5.3 Required canonical teaching event

Do not infer the board schedule from raw narration text. The lesson generator should produce an explicit, versioned teaching-event sequence. Proposed shape:

~~~json
{
  "schema_version": "teaching_timeline.v1",
  "events": [
    {
      "event_id": "stable-id",
      "step_id": "step-1",
      "unit_id": "unit-1",
      "operation": "write",
      "board_payload": "v = u + at",
      "spoken_text": "এখন আমরা বেগের সূত্রটি লিখি।",
      "language": "bn-BD",
      "alignment_policy": "word_to_event",
      "depends_on": [],
      "release_condition": "verified_audio_alignment"
    }
  ]
}
~~~

The final schema must be designed before implementation; this example is illustrative, not an approved API contract.

Each event must separate:
- what the teacher says;
- what is written/drawn;
- why the board operation happens;
- the exact semantic unit being taught;
- the audio span / word events;
- the board reveal operation;
- whether timing is exact, estimated or unavailable.

A phrase such as “pronounce then explain” may be two speech events, not one. A formula should be represented as tokens/operations (write symbol, write relation, substitute value, simplify) rather than arbitrary character percentages.

### 5.4 Alignment algorithm and failure policy

Provider alignment must map back to canonical source spans. It must not invent missing spans. The API must report:
- alignment_status = exact | partial | estimated | unavailable;
- provider/model revision;
- normalization version;
- source text digest;
- unmatched token count and spans;
- timebase and offset unit.

For exact alignment:
1. tokenize normalized speech while preserving source-span mapping;
2. map provider word boundaries to original text spans;
3. map spoken phrase/word IDs to one or more board-event IDs;
4. validate monotonic offsets, bounds and coverage;
5. ensure each reveal operation is tied to a whole grapheme/token or semantic board action;
6. reject stale alignment if source text or model/normalizer version changed.

For partial alignment:
- preserve exact matched spans;
- do not distribute unmatched time across arbitrary board characters;
- use event-level fallback only if explicitly marked estimated;
- allow captions/voice to continue while showing a stable completed board unit, not malformed partial glyphs.

For unavailable alignment:
- disable word-by-word handwriting synchronization;
- use step-level board progression or user-controlled reveal;
- never claim synchronized teaching.

### 5.5 Unicode and Bangla specifics

Python code-point offsets and browser UTF-16 offsets are not interchangeable. The API already has a helper to convert code-point indices to UTF-16 units; every payload contract must state which offset system it uses. JavaScript string slicing uses UTF-16 code units, while visible grapheme clusters may consist of multiple code points and combining marks.

Required tests:
- Bangla vowel signs and conjuncts;
- ZWJ/ZWNJ and virama;
- Arabic/Latin digits mixed with Bangla;
- mathematical superscripts/subscripts;
- LaTeX and Unicode math symbols;
- repeated words;
- punctuation and abbreviations;
- provider normalization that expands a symbol into multiple spoken words;
- supplementary Unicode characters;
- duplicate/omitted word-boundary events.

Board reveal should operate on grapheme-safe or semantic token boundaries, never blindly slice a visible Bangla word by UTF-16 index.

---

## 6. Language-aware narration normalization

The current prepare_text() globally replaces mathematical symbols with Bangla spoken words, regardless of requested narration language. This can inject Bangla words into an English narration. It also changes the text before synthesis while alignment must map back to the original lesson source.

Required correction:
- normalize using explicit BCP-47 locale and a versioned language-specific rule set;
- separate spoken rendering from board source;
- represent symbol expansions as source-to-speech mappings, not destructive replacements;
- preserve original source spans and token IDs;
- handle English, Bangla and mixed-language narration per segment, not by one whole-text regex;
- make pronunciation dictionary changes versioned and testable;
- do not infer the entire lesson language from the presence of one Bangla character.

The voice request receives a language field, but frontend language inference currently selects Bengali if any Bangla-range character appears in the entire narration. Mixed Bangla/English lessons therefore need segment-level language metadata.

---

## 7. Capability execution and final lesson release

Documents 19–21 already establish that declarations, routing, validation and final lesson release are different stages. This audit confirms that this separation must remain explicit.

### 7.1 Required result envelope

A capability execution result should carry, at minimum:
- fully qualified capability ID;
- capability contract version and manifest digest;
- input digest and validated schema version;
- execution adapter and version;
- dependency readiness receipt;
- resource admission receipt;
- bounded execution status;
- result schema version and output digest;
- independent verification state and oracle/reference identity;
- evidence/provenance references;
- warnings and stable error codes;
- execution timestamp and expiry/freshness.

The result must not claim that execution success means factual correctness. Runtime success, numerical verification, source support and pedagogical approval are independent dimensions.

### 7.2 Release states

Use the release contract already defined in documents 05, 35, 38, 40 and 44. Do not invent a second enum. The API must derive release state server-side and expose it to the frontend. The frontend must not infer verified from the presence of a result, a green check, or a successful HTTP response.

At minimum, preserve these distinctions:
- verified deterministic result;
- provisional / needs review;
- AI-only explanation;
- unavailable / failed execution.

A lesson that uses a Global AI fallback must not be presented as though a dedicated deterministic engine ran. A result with an unresolved warning must not be silently rewritten into a fully verified lesson by the language model.

### 7.3 End-to-end test requirement

The relevant test is not only GlobalCore.route(). It is the learner-facing path:

request → auth/admission → QuestionRouter → canonical CapabilitySpec → TaskPlanner → runtime executor → handler → output validation → independent verification → claim/evidence binding → lesson generation → release decision → API payload → frontend rendering → persisted audit record

Tests must assert both positive and negative paths:
- supported and unsupported capability;
- missing/extra/ill-typed input;
- route ambiguity;
- stale manifest;
- unavailable optional dependency;
- timeout/cancellation;
- output validator mismatch;
- independent oracle disagreement;
- source evidence revoked/stale;
- AI fallback;
- persistence failure;
- UI disclosure of release state.

No capability becomes learner-facing VERIFIED solely because its handler returned a value.

---

## 8. Adaptive learner model boundary

The inspected code includes a BKT adapter based on pyBKT and an ADWIN drift detector, but this does not constitute the full explainable BKT + FSRS learner model in the target architecture.

Keep responsibilities separate:
- **BKT / knowledge tracing:** estimate latent skill mastery from a sequence of learning opportunities and responses.
- **FSRS / spaced repetition:** estimate memory stability/difficulty/retrievability and schedule review.
- **Diagnostic reasoning:** identify likely error causes from observed responses.
- **Recommendation policy:** choose a learning action and record why it was selected.

Do not use a mastery probability as though it were a calibrated confidence score for factual answers. Do not use a scheduler as a diagnostic model. Do not train or personalize from raw learner events without consent, retention limits, purpose limitation and a way to inspect/correct derived learner state.

Before any learner-facing adaptive intervention:
- define the skill ontology and item-to-skill mapping;
- distinguish missing response, timeout, hint use, guess and correct independent response;
- evaluate calibration, discrimination, predictive validity and subgroup error;
- compare against simple baselines;
- prevent one lucky guess from creating mastery;
- model forgetting and repeated exposure explicitly;
- preserve explanations for recommendations;
- provide a non-personalized fallback when evidence is sparse.

FSRS adoption requires its own versioned scheduler contract and offline replay corpus. Do not silently claim FSRS exists because the architecture mentions it.

---

## 9. Free-tier deployment implications

The repository's Render blueprint declares a single free web service and no separate worker service. This creates a deployment constraint:

- no architecture may assume an always-on independent worker;
- in-process background tasks can be interrupted by process lifecycle;
- ephemeral local audio/model cache is not authoritative;
- adding a dedicated worker may require a paid service or a different hosting topology;
- Postgres-backed queue reduces infrastructure count but does not create compute capacity by itself;
- queue backlog and worker execution rate must be measured under actual free-tier CPU/memory constraints.

Proposed deployment modes:

| Mode | When acceptable | Limitation |
|---|---|---|
| Bounded inline synthesis | Short, small, predictable narration | Ties request latency and thread capacity to provider latency |
| Opportunistic queue drain in API process | Best-effort only, with durable job rows and reclaimable leases | No guaranteed continuous worker availability |
| Separate always-on worker | Only if a genuinely free and reliable worker host is verified | Do not assume Render free web service includes this |
| Managed Postgres queue + API-triggered worker | Candidate if live Supabase version/plan and execution capacity support it | Queue durability does not guarantee prompt processing |

The product must expose an honest state such as “voice is preparing” and allow text-only teaching if the voice worker is unavailable. It must not block the lesson board on an unreliable voice job.

---

## 10. Required evidence and acceptance matrix

| ID | Requirement | Test/evidence | Pass condition |
|---|---|---|---|
| VQ-01 | Create and poll quota isolation | API test with fixed-window clock | Long pending job does not hit create quota through polling |
| VQ-02 | Retry-After handling | Client/API contract test | 429 is retried with bounded delay; no tight loop |
| VQ-03 | Poll load | Multi-client simulation | Request rate remains within documented server budget |
| JOB-01 | Durable job claim | Postgres integration test | Two workers cannot own same lease concurrently |
| JOB-02 | Crash recovery | Kill worker after lease claim | Lease expiry makes job safely reclaimable |
| JOB-03 | Fencing | Stale worker completion after re-claim | Stale attempt cannot overwrite current result |
| JOB-04 | Idempotency | Duplicate create/retry | One logical job for same scoped idempotency key |
| JOB-05 | Outbox atomicity | Transaction rollback test | No job without corresponding committed enqueue intent |
| JOB-06 | Owner isolation | RLS/API integration test | Other learner cannot read result/audio |
| VR-01 | Hard timeout | Provider that never returns | Work is actually cancelled/terminated or remains bounded by an enforced process limit |
| VR-02 | Lock retention | Many unique text keys | Lock/cache metadata remains bounded |
| VR-03 | Cache byte ceiling | Large generated audio | No unbounded memory/base64 allocation |
| VR-04 | Model pinning | Artifact manifest test | Exact commit + SHA-256 verified before load |
| AL-01 | Word-to-source alignment | Bangla/English gold corpus | Exact spans, no invented missing spans |
| AL-02 | Word-to-board alignment | Timeline event corpus | Every exact word maps to intended board event(s) |
| AL-03 | Unicode safety | Grapheme/UTF-16 tests | No split grapheme or invalid reveal span |
| AL-04 | Partial alignment | Drop/duplicate/reorder provider events | Honest partial status and safe fallback |
| LN-01 | Language-aware normalization | English/Bangla/mixed symbols | No wrong-language expansions |
| LN-02 | Segment language | Mixed-language lesson fixture | Each speech segment uses its declared locale |
| CAP-01 | Learner-route reachability | API integration test per pilot | Correct route, schema, executor, validator and release |
| CAP-02 | Independent oracle | Exact/independent reference | Numerical claims match approved tolerance |
| CAP-03 | AI fallback disclosure | Force engine unavailable | UI marks AI-only/provisional correctly |
| CAP-04 | Stale manifest | Change capability contract digest | Execution fails closed or re-plans safely |
| LM-01 | BKT evaluation | Held-out learner sequences | Calibrated and better than baseline before personalization |
| LM-02 | FSRS evaluation | Offline review replay | Versioned scheduler metrics beat simple baseline |
| LM-03 | Consent/retention | Data lifecycle tests | No unauthorized profiling or indefinite raw-event retention |

No pass is claimed in this document. The matrix defines work to be executed later.

### 10.1 Existing tests — what they do and do not prove

The current repository already has useful voice tests; this audit does not label the entire voice subsystem untested.

| Existing test file | Existing coverage | Missing proof relevant to this audit |
|---|---|---|
| tests/test_rate_limiting.py | Config defaults, guest/lesson endpoint behavior, trusted-proxy/IP bucketing and Retry-After on lesson rate limit | No voice endpoint test proving create and poll use separate budgets; no sustained 800 ms poll simulation; no fixed-window boundary integration |
| tests/test_voice_job_api.py | Authentication, owner isolation, expiry filter, job insertion ordering, status response and worker scheduling | Tests patch _enforce_rate_limits; no process-restart recovery, durable claim, lease, retry, fencing or duplicate-create idempotency |
| tests/test_voice_engine_reliability.py | Cache reuse, provider metadata, failure isolation and chunked Piper output decoding | No hard cancellation proof, bounded lock-map test, cache byte ceiling, model digest or immutable revision check |
| tests/test_voice_alignment.py | Provider word boundaries, source-span mapping, missing-span handling and one UTF-16 offset conversion | No board-event mapping, grapheme-safe reveal or mixed-locale expansion mapping |
| app/tests/lesson-audio.test.mjs | Synthetic timeline tests; board unit begins at its first synthetic word boundary; partial alignment fallback and caption reveal | No per-word-to-grapheme/board-operation alignment, natural provider timestamp corpus or Bangla grapheme segmentation oracle |
| app/tests/e2e/lesson-playback.spec.ts | Browser-level UI path with mocked lesson API, mocked audio, synthetic word boundaries, caption and cumulative board assertions | Does not exercise real provider timing, rate-limit behavior, process restart or whether each written token is revealed at its own spoken-word event |
| tests/test_writing_voice_integration.py | Structured lesson writing and backend audio fallback behavior | Tests older lesson_pipeline.prepare_lesson_step behavior; it does not prove the frontend's word-to-board synchronization |

The test suite demonstrates several component behaviors, but the gaps above remain. In particular, voice-job API tests deliberately mock the limiter, so they cannot detect the shared create/poll quota collision. A test that asserts BackgroundTasks.add_task was called proves task scheduling, not durable execution.

---

## 11. Adversarial scenarios that must be included

### 11.1 Polling and job lifecycle
- 100 clients start voice jobs at once;
- one job remains queued for 4 minutes;
- poller receives 429 with Retry-After;
- API restarts after DB insert but before task execution;
- API restarts during synthesis;
- duplicate create request arrives after client timeout;
- worker loses lease while provider call continues;
- stale worker returns after a replacement worker has completed;
- expired job is pruned while a worker is writing completion;
- one user submits unique text at high frequency to grow lock map.

### 11.2 Audio and alignment
- provider emits repeated word tokens;
- provider omits one Bangla word boundary;
- provider emits an expanded symbol pronunciation;
- text contains Bangla grapheme clusters and ZWJ/ZWNJ;
- source uses × but narration expands it to “গুণ”;
- source uses English + but current normalization would speak Bangla;
- mixed-language lesson switches locale per unit;
- punctuation changes tokenization;
- audio is valid but alignment is partial;
- cache entry exists for old model revision;
- model file is truncated, mismatched with config or hash-invalid.

### 11.3 Capability release
- route picks a capability with no validator contract;
- dependency probe says discoverable but native import fails;
- handler returns a syntactically valid but mathematically wrong result;
- independent oracle disagrees;
- lesson model omits the verification warning;
- evidence is revoked between verification and final prompt;
- persistence fails after learner receives a verified-looking response.

---

## 12. Ordered implementation sequence — one bounded batch at a time

The documents 154–158 are research/design batches 151–155. They do not mean the implementation work has been completed. To prevent research-batch numbers from colliding with implementation-batch numbers, the implementation sequence starts at **Batch 156**:

### Batch 156 — Voice quota and polling correction
- split generation and poll buckets;
- implement bounded backoff and Retry-After handling;
- add fixed-window boundary and concurrent-client tests;
- preserve account ownership checks;
- no schema migration if the existing rate-limit RPC supports new bucket names.

**Exit:** VQ-01–03 pass.

### Batch 157 — Lease-backed voice job recovery
- verify live Supabase project/version/plan read-only;
- prototype the existing job table as an atomic lease-backed queue;
- add attempt token, expiry, heartbeat and conditional completion;
- trigger claim/recovery from create and owner status-poll requests;
- test concurrent claims, crash, stale worker and fencing;
- do not add PGMQ or a new service unless the prototype fails measured requirements.

**Exit:** JOB-01–06 pass locally; no production migration yet.

### Batch 158 — Bounded audio output and private persistence
- measure actual output size distribution;
- enforce size limits while writing, before unbounded read/base64 allocation;
- remove audio_base64 from JSONB result;
- validate private Storage vs authenticated download vs API streaming;
- implement object metadata, digest, owner check and cleanup only after live Storage inspection.

**Exit:** VR-03 and storage security/lifecycle tests pass.

### Batch 159 — Worker resource and concurrency containment
- per-user active-job cap and global slot admission;
- local semaphore as secondary guard;
- hard timeout/cancellation or killable process for non-cooperative synthesis;
- bound lock map, cache bytes/entries/TTL and temporary files;
- implement idempotent worker state transitions.

**Exit:** JOB and VR tests pass under restart, memory, disk and load fault injection.

### Batch 160 — Reproducible model and language normalization
- pin model/config revisions and SHA-256;
- define model manifest and license/attribution record;
- version normalization by locale;
- keep board source separate from spoken text.

**Exit:** VR-04 and LN-01/02 pass.

### Batch 161 — Canonical teaching event and alignment
- define typed teaching timeline schema;
- map word boundaries to semantic board events;
- add Bangla grapheme and mixed-language corpus;
- retain honest exact/partial/estimated/unavailable states.

**Exit:** AL-01–04 pass on the gold corpus and browser tests.

### Batch 162 — Capability route and learner-visible release pilot
- use existing documents 22–24 contracts;
- select one deterministic pilot only after capability parity is reconciled;
- exercise the complete API-to-UI path;
- prove independent oracle and release-state disclosure.

**Exit:** CAP-01–04 pass; no claim of 25-engine readiness.

### Batch 163 — Learner model evaluation
- define BKT/FSRS separation and learner event semantics;
- create offline, consented evaluation corpus;
- compare calibrated models against baselines;
- implement only after evaluation criteria and retention controls are approved.

**Exit:** LM-01–03 pass before adaptive personalization is enabled.

Each implementation batch is gated by the previous batch's evidence and review. No merge or deployment is implied.
---

## 13. Decisions explicitly not made

- No approval to add Redis, Celery, a paid worker, microservices or another queue vendor.
- No approval to enable Supabase Queues in the live project.
- No approval to run remote SQL, migrations, pgTAP or Storage changes.
- No approval to change voice provider or model.
- No approval to claim exact word-to-handwriting synchronization.
- No approval to expose any additional capability to learners.
- No approval to enable BKT/FSRS personalization.
- No approval to merge or deploy.
- No assumption that Render Free provides persistent storage or an always-on worker.
- No assumption that a source declaration, test smoke pass or successful HTTP response proves correctness.

---

## 14. External technical references

1. Starlette Background Tasks — explicitly describes these as in-process tasks attached to a response: https://starlette.dev/background/
2. Supabase Queues — Postgres-native durable queue documentation: https://supabase.com/docs/guides/queues
3. Supabase Queues feature stage — currently marked Public Alpha: https://supabase.com/features/queues
4. Supabase PGMQ — message visibility, queue functions and archival: https://supabase.com/docs/guides/queues/pgmq
5. Supabase Queues quickstart — Postgres version requirement and logged/unlogged queue behavior: https://supabase.com/docs/guides/queues/quickstart
6. Hugging Face file download — pin a full commit hash with revision: https://huggingface.co/docs/huggingface_hub/package_reference/file_download
7. Hugging Face cache guide — resolve a revision once when loading multiple files: https://huggingface.co/docs/huggingface_hub/en/guides/manage-cache
8. pyBKT project and paper references: https://github.com/CAHLR/pyBKT and https://pypi.org/project/pyBKT/

External platform statements are time-sensitive and must be rechecked before implementation. Supabase queue stage/availability and Postgres compatibility must be checked against the actual project.

---

## 15. Final evidence status

| Area | Status |
|---|---|
| Source path inspection | DONE for listed files |
| Voice poll/create shared quota | CONFIRMED in source |
| Fixed-window rate-limit semantics | CONFIRMED in migration |
| 800 ms client polling | CONFIRMED in frontend |
| Approx. 24-second quota collision | INFERRED from exact configured arithmetic; runtime reproduction pending |
| BackgroundTasks in-process behavior | CONFIRMED by Starlette docs |
| Durable queue/worker in current voice path | NOT FOUND in inspected path |
| Worker crash recovery | NOT TESTED |
| Thread timeout hard cancellation | NOT PROVIDED by inspected thread join |
| Unbounded lock dictionary | CONFIRMED in source |
| Mutable model revision/no digest check | CONFIRMED in source |
| Word-to-board exact mapping | NOT IMPLEMENTED in inspected timeline path |
| Language-agnostic symbol normalization | CONFIRMED in source |
| BKT + FSRS production integration | NOT FOUND in inspected code |
| Live Supabase configuration | UNKNOWN |
| Live Render worker/process behavior | UNKNOWN |
| End-to-end learner route correctness | NOT PROVEN |
| Runtime benchmarks | NOT RUN |
| Application code/database/CI/deployment changes | NONE |

**Final status: IN_RESEARCH / DRAFT.** This document records source-grounded findings and a gated sequence. It does not certify production readiness.
