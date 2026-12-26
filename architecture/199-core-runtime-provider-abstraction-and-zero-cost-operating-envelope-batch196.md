# Core Runtime, AI Provider Abstraction & $0 Operating Envelope

**Document ID:** MINDLOOM-ARCH-RUNTIME-199  
**Research batch:** 196  
**Status:** IN_RESEARCH / DRAFT — source audit and runtime/provider design; no implementation  
**Code baseline:** main at 56bb17cee4f6416a10aa33e1bd8664a921ac86aa  
**Parent documents:** 00-architecture-plan, 184–198  
**Scope:** Finalize the runtime boundary, AI provider abstraction, router/planner/validator single source of truth, resource admission and realistic $0 operating envelope.

## 1. Executive decision

Current MindLoom is **Groq-model configurable, not provider-abstracted**:
- AIEngine constructs the Groq SDK client directly from GROQ_API_KEY;
- the three lesson-generation models are openai/gpt-oss-120b, openai/gpt-oss-20b and qwen/qwen3.8-27b, all accessed through Groq;
- ai_provider_policy.py contains Groq-specific token budgets, request options and provider-error classification, not a provider-neutral adapter contract;
- QuestionRouter and assessment generation call the Groq client directly;
- TTS has separate Edge-TTS, Piper and optional Gemini paths, with different alignment capabilities;
- no shared provider registry/model profile or task-level data-rights routing layer is present.

Current runtime has useful foundations:
- lazy GlobalCore subject factories;
- lazy capability handler loading;
- deterministic capability catalogue and manifest hash;
- shared Supabase RPC rate-limit counters across instances;
- provider token budgets and bounded error diagnostics;
- API failure instead of synthetic lesson output when all Groq models fail.

But capability execution remains synchronous in-process, without per-capability wall-time/CPU/RAM/concurrency admission. The catalogue explicitly reports resource_profile=unmeasured and timeout_policy=not_enforced.

**Decision:** introduce a provider-neutral adapter contract and a task-specific policy registry, but keep the current Groq adapter as the first implementation. Do not add multiple providers merely for the appearance of abstraction. Every provider/model must pass capability, rights, language, structured-output, quota and cost checks before use.

## 2. Current provider/runtime audit

### 2.1 Text model provider

AIEngine:
- initializes Groq directly;
- hardcodes a list of three Groq model IDs;
- uses model-specific request options for GPT-OSS and Qwen;
- uses JSON object mode for some response paths and prompt-only JSON parsing for lesson generation;
- retries one schema/sequence correction per model;
- tries the next model after a failed response;
- blocks a model after daily_quota_exhausted;
- parses Retry-After but does not implement a bounded wait/backoff policy in the inspected lesson-generation loop;
- returns an explicit generation_failed response if all models fail, not a synthetic/dummy lesson.

QuestionRouter:
- calls the same Groq client directly;
- loops through the same model list;
- uses a fixed 700-token output cap;
- does not use the centralized provider-error classifier or model-specific token budget in its own loop.

Assessment generation:
- calls the Groq client directly;
- loops through the same models;
- has its own response validation/fallback loop;
- does not share one provider-call policy.

ai_provider_policy.py currently provides:
- classify_provider_error for daily quota, minute token limit, generic rate limit, request rejected and provider error;
- bounded provider diagnostics and API-key redaction;
- Retry-After extraction;
- per-model output token budgets;
- model-specific reasoning parameters.

It is a useful Groq policy helper, but it is not a provider abstraction.

### 2.2 Current model token budgets

Current defaults from ai_provider_policy.py:
- GPT-OSS 120B/20B: beginner 2,800; intermediate 2,400; advanced 2,000 output tokens;
- Qwen 3.8 27B: beginner 600; intermediate 560; advanced 520;
- exact-ID environment overrides are bounded to 256–8,192.

AIEngine also has internal level token defaults of 8,192/7,000/6,000, but the API passes model-specific budgets when calling generate_lesson. Keep one authoritative budget calculation; do not allow two defaults to drift.

### 2.3 Voice providers are separate

- Edge-TTS: remote speech endpoint and word-boundary events;
- Piper: local model/native runtime and phoneme/sample alignment;
- Gemini TTS: optional provider path with no word-boundary metadata in the current adapter.

Text LLM routing and TTS routing require separate provider profiles, rights operations, quotas, alignment modes and failure states. A provider that can generate text is not automatically a supported TTS provider.

### 2.4 Shared API rate limiting

Current API rate-limit behavior:
- counters are stored in Supabase through the consume_rate_limit RPC, so limits are shared across instances;
- default mode is enforce and fails closed when the counter store is unavailable;
- authenticated lessons default to 6/minute and 100/day;
- guest lessons default to 3/minute and 20/day;
- assessments default to a 30-second cooldown and 20/day;
- voice limits are separate from lesson limits;
- guest IP buckets are SHA-256 hashed; IPv6 clients are grouped by /64;
- trusted proxy hops are configurable;
- service-role access is server-only and used for the counter RPC.

This avoids a paid Redis dependency, but it makes Supabase a shared rate-limit dependency and adds database RPC load. Measure contention and failure behavior. Do not disable rate limiting in production.

## 3. Provider-neutral architecture

### 3.1 ProviderAdapter interface

One adapter contract for text-generation providers:
- generate_text(request, model_profile);
- generate_structured(request, schema, model_profile);
- stream_text(request, model_profile), only if supported;
- health(model_profile);
- normalize_error(exception);
- normalize_usage(response);
- cancel(request_id), only if provider supports it.

A separate SpeechProviderAdapter contract:
- synthesize(text, voice_profile);
- synthesize_with_alignment(text, voice_profile), only if supported;
- get_audio_metadata;
- normalize_error;
- delete_or_expire_audio, if supported.

Adapters do not decide which model to use. The provider policy selects an approved profile and passes a typed request.

### 3.2 ModelProfile

Required fields:
- provider_id and model_id;
- model/version snapshot;
- supported tasks;
- supported languages/locales;
- context/input/output limits;
- structured-output mode (json_schema, json_object, prompt_only);
- tool/function calling support;
- streaming support;
- vision/audio support;
- reasoning parameters;
- rate-limit/Retry-After behavior;
- quota scope (account/model/minute/day);
- cost tier and usage units;
- data retention/training policy;
- region/data-processing constraints;
- SLA/availability evidence;
- rights and privacy requirements;
- known failure modes;
- last health check and review date.

A model is not selected only because it is present in the provider's model list.

### 3.3 TaskPolicy

Separate policy per task:
- question_routing;
- lesson_generation;
- assessment_generation;
- claim_extraction;
- claim_entailment_triage;
- translation;
- summarization;
- TTS;
- OCR/vision;
- code/science assistance.

Each policy declares:
- minimum model capabilities;
- maximum context/output tokens;
- allowed providers/models;
- data classification and external-processing rights;
- latency and concurrency budget;
- per-user/day and per-task budget;
- retry and fallback rules;
- whether deterministic fallback is possible;
- release/verification requirement.

A claim verifier must not be treated as independent if it uses the same model/context as the generator without a separate oracle/reference.

## 4. Provider selection, retry and circuit-breaker policy

### 4.1 Selection

1. identify task and data classification;
2. verify external provider operation is allowed;
3. filter models by required features, language, structured output and region;
4. filter by available quota and current circuit state;
5. apply per-user/account budget;
6. choose the lowest-cost model that meets the task's quality floor;
7. record provider/model/profile version and request digest.

### 4.2 Error policy

| Error category | Action | Forbidden behavior |
|---|---|---|
| daily_quota_exhausted | mark model unavailable until quota reset or operator refresh; try another approved compatible model once | repeated retry against same exhausted model |
| minute_token_limit | respect Retry-After if within request deadline; otherwise try another compatible model or return provider_busy | tight retry loop |
| generic rate_limit | bounded backoff with jitter, then one compatible fallback | unbounded retry |
| request_rejected (400/401/403/404/422) | classify schema/auth/model mismatch; correct configuration or stop | blindly retry same request across all models |
| output_truncated | adjust prompt/token budget once within cap; validate completeness | accept partial JSON/lesson |
| provider_timeout/5xx | one bounded retry or fallback if budget remains | unlimited fan-out |
| invalid_structured_output | one schema correction retry; then next approved model or fail | repair by inventing missing facts |
| rights_denied | stop external processing and explain limitation | fallback to another provider without rechecking rights |

### 4.3 Circuit breaker and concurrency

Per provider/model:
- closed: normal traffic;
- open: temporarily stop after repeated quota/availability failures;
- half-open: allow a small probe after cooldown.

Concurrency:
- per-model semaphore;
- per-user concurrency cap;
- per-task queue/admission;
- request deadline propagated to all nested calls;
- one total provider-attempt budget across router + planner + lesson + assessment, not independent unlimited loops.

No background retries after the learner request deadline unless a durable job has been approved.

## 5. Resource and assurance classes

The previous B0–B4 naming combines compute cost and assurance risk. Separate these dimensions.

### 5.1 Runtime resource class

- **B0 — scalar/light:** bounded scalar math and small deterministic operations; inline only after measurement.
- **B1 — bounded input:** limited text/list/formula processing; inline only with measured input, wall-time, memory and concurrency caps.
- **B2 — dependency/heavy:** native/scientific libraries, large inputs or nonlinear/exponential work; isolated worker/offline profile required.
- **B3 — long/untrusted workload:** OCR, large document parsing, embeddings, model inference, rendering or long simulations; isolated worker with OS/platform quotas required.

### 5.2 Assurance overlay (not a compute tier)

- A0: low-risk deterministic result;
- A1: independent software/oracle/reference required;
- A2: authoritative source plus qualified human review;
- A3: high-impact/regulated claim blocked unless a separately approved policy and reviewer exist.

A capability can be B0+A2 (cheap computation, high review requirement) or B2+A0 (heavy computation, low-risk result). Do not use B4 as a memory/CPU tier.

## 6. $0 operating envelope

Current Render Free constraints documented in prior research:
- 0.1 CPU;
- 512 MB RAM;
- one instance/no horizontal scaling;
- ephemeral filesystem;
- no separate free background worker;
- spin-down after idle and cold restart.

Safe policy:
- B0: candidate inline after measured benchmark;
- B1: only small bounded inputs and low concurrency after measurement;
- B2: deferred from Render Free API;
- B3: disabled until an isolated worker exists;
- A2/A3: human/source review regardless of compute tier.

No claim of 100–10,000 active AI/TTS requests on this topology is permitted. Static CDN traffic, idle browser connections and active generation are different workloads.

## 7. Capability execution admission

Before a subject capability runs:
1. resolve canonical subject/capability/version;
2. validate typed input schema and max input sizes;
3. check dependency profile/platform readiness;
4. check rights/privacy and network policy;
5. check resource class and deployment profile;
6. check concurrency and request deadline;
7. admit inline, enqueue to an approved worker, or return deferred_worker_required;
8. execute with enforceable cancellation/isolation where required;
9. validate output schema and oracle/review state;
10. record measured wall/CPU/RSS/input/output and release permits.

Current DemandDrivenSubjectEngine.execute performs required-field checks, lazy handler load and synchronous execution. It has no hard wall-time, memory, CPU, cancellation or per-capability concurrency controls. A Python thread timeout cannot terminate a stuck native function; hard isolation requires process/container/worker controls.

## 8. Single source of truth for routing and validation

Current drift:
- QuestionRouter._ENGINE_CONTRACTS is hardcoded and incomplete;
- TaskPlanner uses capability_catalog and manifest_hash;
- EngineOutputValidator._SUBJECT_ENGINE_CAPABILITIES is another hardcoded list and recognizes only 18 of 58 subject-specific IDs;
- GlobalCore routes declared capabilities independently of whether the router/validator can release them.

Required architecture:
- CapabilityContract is the sole declaration source;
- capability_catalog is a deterministic read-only projection;
- QuestionRouter receives only generated active/routable contracts;
- TaskPlanner validates against the same manifest hash;
- ExecutionOrchestrator resolves aliases and checks the same contract;
- EngineOutputValidator policy is generated from the same contract;
- missing policy defaults to blocked;
- disabled/deferred states are visible to planner and executor consistently.

The router must not select a capability unless its full required inputs are present in the question or explicitly clarified. The LLM may not infer missing numbers, units, dates or parameters.

## 9. Provider data and rights gate

Before any external model/TTS call:
- identify whether the request includes learner personal data, private notes, copyrighted source material, uploaded documents or sensitive content;
- evaluate EXTERNAL_MODEL_PROMPT or AUDIO_TTS permission for the selected provider/model;
- send only the minimum permitted text/context;
- record provider/model/version and rights decision ID;
- do not fall back to a different provider without repeating the rights check;
- do not store raw prompts/audio in logs;
- keep provider secrets server-side.

A source permitted for internal retrieval is not automatically permitted for model prompting, embeddings, TTS or export.

## 10. Failure and user-facing states

Use explicit states:
- provider_unavailable;
- provider_busy;
- daily_quota_exhausted;
- request_budget_exhausted;
- model_output_invalid;
- generation_failed;
- dependency_missing;
- deferred_worker_required;
- resource_budget_exceeded;
- rights_denied;
- oracle_unverified;
- human_review_required.

Never return a synthetic lesson or dummy calculation after provider failure. Existing AIEngine failure behavior is correct and must be preserved.

## 11. Observability and cost controls

Per request record:
- request_id/trace_id;
- task and subject;
- provider/model/profile version;
- input/output token estimates and actual usage when returned;
- model attempts and normalized error category;
- Retry-After and fallback decision;
- per-user and account budget remaining;
- latency and timeout;
- rights decision ID;
- no raw question, source document or audio.

Metrics must use bounded labels and must not include user IDs, lesson IDs, raw prompts or source locators.

Cost guardrails:
- daily account token ceiling;
- per-user daily lesson/voice/assessment limits;
- per-request output cap;
- per-model concurrency;
- provider fallback attempt ceiling;
- budget reservation before generation;
- release unused reservation after request;
- fail closed when usage store unavailable unless explicitly approved for a low-risk mode.

## 12. Required implementation sequence (after architecture approval)

1. Define ProviderAdapter/ModelProfile/TaskPolicy types without changing current Groq behavior.
2. Wrap Groq in the first adapter; preserve existing model IDs and token budgets.
3. Route QuestionRouter, AIEngine and assessment generation through one policy client.
4. Add normalized provider errors, Retry-After handling, bounded retry and circuit state.
5. Add request/provider usage budget and idempotency.
6. Extend CapabilityContract with B0–B3 and A0–A3.
7. Generate router/planner/validator policies from one catalogue.
8. Add admission wrapper and explicitly defer B2/B3 on Render Free.
9. Add provider/TTS rights and provenance receipt checks.
10. Run shadow parity tests and rollback before enabling new routing.

No implementation begins until the architecture package is approved.

## 13. Final status

**IN_RESEARCH / DRAFT.** Current AIEngine is Groq-only with three Groq models and model-specific budgets; provider error classification exists but no provider-neutral adapter. The API uses shared Supabase RPC rate-limit counters, which are a useful $0 primitive but add database dependency. Capability execution has no hard runtime budgets. The B0–B3 compute tiers must be separated from the A0–A3 assurance overlay.

No code, provider, model, dependency, rate limit, database, worker, service, merge or deployment changed.

**Next:** Batch 197 — learning/pedagogy architecture audit: lesson sequence, assessment, learner model (BKT+FSRS), anti-crutch safeguards and measurable learning outcomes.
