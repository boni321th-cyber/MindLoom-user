# AI/TTS Provider Budget, Retry, Circuit-Breaker & Concurrency Admission Audit

**Document ID:** MINDLOOM-ARCH-PROVIDER-241  
**Research batch:** 236  
**Status:** IN_RESEARCH / DRAFT — source and provider-policy audit only  
**Source baseline:** main HEAD 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Scope:** AIEngine, ai_provider_policy, Groq model fallback, assessment generation, VoiceEngine, voice job API and rate-limit boundary.

## 1. Executive finding

MindLoom already has useful local safeguards:
- three configured Groq model IDs;
- per-level/per-model output token caps;
- one schema-correction retry per model for lesson generation;
- provider error classification and bounded/redacted diagnostics;
- daily-quota model blocking within the current request;
- per-user/guest HTTP rate limits;
- same-text voice synthesis locks and file cache;
- voice provider fallback and timeouts for some paths.

But the system does **not** yet have a global provider budget/admission layer:
- no shared provider-account token reservation or usage reconciliation;
- no global in-flight concurrency cap across serverless instances;
- no circuit breaker/cooldown shared across requests;
- retry_after_seconds is captured but not used by AIEngine;
- minute-token/rate-limit errors do not create a shared cooldown;
- lesson generation may attempt up to 3 models × 2 calls/model;
- generate_response tries up to 3 models with a fixed 4,000 completion-token cap each;
- assessment generation can try 3 models with a 3,000-token cap each;
- model output caps are not global token accounting;
- TTS fallback can traverse Gemini → Piper → Edge, and no shared global synthesis concurrency/budget is present.

Per-user rate limits do not protect the shared provider account or serverless concurrency.

## 2. Current Groq policy

### 2.1 Models and token caps
AIEngine.models currently contains:
- openai/gpt-oss-120b;
- openai/gpt-oss-20b;
- qwen/qwen3.8-27b.

ai_provider_policy.model_token_budgets returns level-specific completion caps:
- GPT-OSS 120B: 2,800 / 2,400 / 2,000;
- GPT-OSS 20B: 2,800 / 2,400 / 2,000;
- Qwen 3.8 27B: 600 / 560 / 520;
for beginner/intermediate/advanced, respectively, before bounded exact-ID environment overrides.

The override accepts 256–8,192 tokens. These are per-model completion caps, not global account budget and not actual usage tracking.

### 2.2 Lesson generation fan-out
generate_lesson loops over the three models. For each model it can:
- make an initial completion call;
- if output is truncated or invalid, make one correction call with a completion cap up to 1.25× the first cap, max 8,192;
- if the model still fails validation, continue to the next model.

Worst-case provider call count is six for one lesson request. With configured defaults, theoretical output reservation across all attempts can reach approximately:
- beginner: 2 × (2,800 + 3,500) + 2 × (600 + 750) = 15,300 tokens;
- intermediate: 2 × (2,400 + 3,000) + 2 × (560 + 700) = 13,320 tokens;
- advanced: 2 × (2,000 + 2,500) + 2 × (520 + 650) = 11,340 tokens.

These are upper-bound completion-token caps if every model consumes both attempts; actual usage may be lower. Environment overrides can raise per-model caps to 8,192 and therefore substantially increase the request ceiling.

### 2.3 Other Groq endpoints
- generate_response loops through up to three models with max_completion_tokens=4000 each; it does not use model_token_budgets.
- assessment generation loops through up to three models with max_completion_tokens=3000 each; it has no shared provider budget or retry policy.
- The three model IDs use one Groq client/account. This is model fallback, not independent provider failover.

### 2.4 Error classification
classify_provider_error:
- reads HTTP status and Retry-After;
- classifies daily token quota, minute token limit, generic 429, request rejection and provider error;
- captures bounded provider code/type/param/message and redacts common API key patterns.

AIEngine:
- records retry_after_seconds in diagnostics;
- blocks a model for daily_quota_exhausted only within the current generation call;
- immediately moves to the next model;
- does not use Retry-After to delay/cool down;
- does not create a shared provider/model/account circuit breaker;
- does not treat 401/403/400/422 as permanently unhealthy in shared state.

This can create repeated 429 calls across models/requests when the underlying limit is account-wide or shared.

## 3. Provider quota semantics

Groq documents limits in RPM, RPD, TPM, TPD, ASH, ASD, ITPM and OTPM. It states rate limits apply at the organization level, and exposes limit/remaining/reset headers plus Retry-After for 429 responses. Current exact values are account/model-dependent and should be read from provider headers/account settings, not hardcoded into MindLoom architecture. Sources:
- https://console.groq.com/docs/rate-limits
- https://console.groq.com/docs/rate-limits#rate-limit-headers

Implications:
- per-user rate limits cannot enforce organization-level provider quotas;
- a different model on the same Groq organization may still share an account-level or overlapping limit;
- output-token caps do not reserve input tokens or aggregate account usage;
- use provider response usage and rate-limit headers to reconcile the internal budget;
- do not infer current quota from an old source comment.

Google's Gemini platform documents quota/capacity-related 429 responses and recommends truncated exponential backoff for retryable capacity/quota errors. Its SDK may automatically retry transient errors up to four times by default depending on client configuration. Sources:
- https://docs.cloud.google.com/gemini/platform/models/deploy/error-code-429
- https://docs.cloud.google.com/gemini/platform/models/retry-strategy

Therefore, a single application-level TTS fallback may contain SDK-internal retries before the app catches the error. The total attempt budget must account for SDK retries or explicitly configure them.

## 4. Current TTS behavior

VoiceEngine supports:
- Gemini TTS when MINDLOOM_VOICE_PROVIDER=gemini;
- Piper for selected Bengali inputs;
- Edge-TTS fallback for Bengali/English and chunked long narration.

Observed behavior:
- Gemini TTS is attempted first when selected; if it fails, code continues to Piper/Edge.
- Piper may load/download a model and then synthesize locally.
- Edge-TTS provides word-boundary events.
- Gemini TTS returns audio but no word timestamps, so alignment_complete=false.
- Same-text requests are serialized by a per-cache-key lock.
- Per-key locks are not a global concurrency cap; different texts can run concurrently.
- Gemini client call has no explicit application timeout in the inspected code.
- Piper/Edge generation uses worker threads and timeouts that may scale with chunk count, up to 300 seconds.
- Voice cache writes files, but no shared provider budget or global cache-size/TTL policy is evident in this scope.

API voice limits are per user. The voice generation job path uses FastAPI BackgroundTasks and the same server process; this is not a durable distributed worker queue. Provider concurrency can still spike across multiple serverless instances.

## 5. Missing admission controls

The following shared controls are absent or not demonstrated:
- global provider/account request-per-minute budget;
- global input/output token-per-minute budget;
- global token-per-day budget;
- per-model request/token budget;
- global max-in-flight requests;
- per-model max-in-flight;
- TTS synthesis concurrency and audio-seconds budget;
- request-level maximum provider attempts;
- shared Retry-After cooldown;
- circuit breaker keyed by provider/account/model/endpoint;
- idempotent request deduplication for client retries;
- provider usage reconciliation;
- central cost/usage telemetry with secrets/prompts excluded.

## 6. Recommended provider admission architecture

### 6.1 Separate limits
Use four separate controls:
1. HTTP user/guest rate limits (existing).
2. Pre-auth/IP ingress and authentication admission (Batch 235).
3. Global provider-account budget and concurrency admission.
4. Per-request attempt/token/audio budget.

These protect different resources and must not be collapsed.

### 6.2 Reservation flow
Before each provider call:
1. estimate input tokens from the actual serialized system/prompt/context;
2. choose the model-specific output cap;
3. reserve input + maximum output budget atomically in shared storage;
4. acquire a bounded provider/model concurrency lease;
5. check circuit-breaker state;
6. invoke provider with explicit timeout and retry configuration;
7. reconcile reservation with actual provider usage/headers;
8. release unused reservation only when it is known safe;
9. record bounded telemetry without raw prompts or secrets.

If provider usage is unavailable after timeout/disconnect, do not assume zero tokens were consumed. Charge a conservative reservation or mark usage unknown and prevent repeated unlimited retries.

### 6.3 Shared storage
For the current free-tier design, evaluate using the existing Supabase Postgres service-role RPC for atomic provider admission:
- one provider_budget_state row per provider/account/model/window;
- one expiring lease per in-flight request;
- atomic reserve/release/reconcile RPC;
- no direct browser access;
- short lease TTL and crash recovery;
- indexes by provider/model/window;
- strict RLS and service-role-only access.

Do not add Redis or a paid queue without a measured need. Supabase RPC itself has capacity/latency limits, so benchmark before increasing write frequency. A lightweight local semaphore may be an additional per-instance guard but cannot replace shared global admission.

### 6.4 Circuit breaker
States:
- closed: normal admission;
- open: stop calls until cooldown/reset;
- half-open: allow a small probe request;
- closed after successful probe.

Key by provider/account/endpoint and optionally model:
- daily quota exhausted: open until provider reset/manual recheck;
- organization-level TPM/OTPM/RPM: open relevant account/endpoint scope for Retry-After/reset;
- model-specific 404/unsupported model: disable only that model until configuration change;
- 401/403: open provider credentials/config circuit and alert; do not retry all models;
- 400/422: request rejected; do not retry unchanged payload;
- 408/5xx/transient network: bounded retry with backoff and jitter.

Do not open one global circuit for every failure; distinguish model-specific, account-wide and request-specific errors.

### 6.5 Retry budget
Recommended policy:
- maximum total provider attempts per lesson request: bounded, centrally configured;
- at most one schema-correction retry per request, not per model, unless evidence justifies more;
- no retry for permanent 4xx errors;
- respect Retry-After;
- exponential backoff with jitter for 408/429/5xx;
- do not immediately cascade through all models after an account-wide quota error;
- if all safe attempts are exhausted, return a stable provider-unavailable response, never a synthetic lesson.

Exact attempt count and backoff durations should be approved and load-tested against the target latency budget. Do not hardcode provider-specific quota assumptions.

## 7. Request-level budgets

Every request should have a single budget object:
- request_id/idempotency_key;
- max_provider_calls;
- max_total_input_tokens;
- max_total_output_tokens;
- max_wall_time;
- allowed providers/models;
- correction_retry_budget;
- estimated/reserved/actual usage;
- final provider outcome.

The budget must cover all endpoint paths:
- lesson generation;
- generic response;
- assessment generation;
- lesson rewrite/continuation if any;
- TTS generation.

A path must not bypass the common budget by calling the Groq SDK directly.

## 8. TTS-specific budget and concurrency

Separate audio admission:
- maximum input characters/bytes per request;
- maximum chunk count and total synthesis duration;
- maximum audio output bytes;
- per-user daily audio seconds;
- global provider QPM/ASD/ASH budget where applicable;
- per-provider max-in-flight;
- bounded Piper CPU worker count;
- explicit Gemini SDK timeout/retry configuration;
- cache TTL/size cap and safe eviction;
- cache key includes text digest, language, provider, model, voice, style, rate and alignment version.

A TTS fallback should be a single bounded policy chain, not an unbounded retry cascade. Track which provider actually produced the audio and whether word alignment is exact or approximate.

## 9. Idempotency and duplicate requests

- Client retries after timeout can duplicate paid/free provider calls.
- Create a request-scoped idempotency key bound to authenticated user or guest ephemeral scope, endpoint and canonical payload digest.
- Reuse a completed response for a short, documented TTL only if privacy/retention permits.
- For in-flight duplicates, attach to the existing job or return a stable pending response.
- Do not deduplicate across users or different payload digests.
- Never let client-supplied request IDs bypass authorization or quota accounting.

## 10. Observability

Track bounded metrics:
- requests by endpoint/provider/model/status;
- attempts per request;
- input/output token reservations and actual usage;
- budget denials;
- Retry-After/cooldown time;
- circuit state transitions;
- in-flight leases;
- timeout/5xx/429/401/400 rates;
- fallback path and provider chosen;
- TTS audio seconds/bytes/chunk count;
- cache hit/miss and cache size;
- per-user quota and global provider quota.

Never log raw prompts, bearer tokens, API keys, full audio, private learner data or unbounded provider error bodies. Redact provider messages and use request/response digests.

## 11. Acceptance criteria

- Every Groq call path uses one shared provider budget.
- Global account-level and per-model limits are separately represented.
- Actual usage and rate-limit headers reconcile reservations.
- Invalid request/credential errors do not trigger repeated model fallbacks.
- Retry-After and exponential backoff/jitter are respected.
- Daily quota/circuit state is shared across instances.
- Max in-flight provider requests are enforced globally.
- TTS has separate concurrency/audio budget and explicit SDK retries/timeouts.
- Same-text cache lock remains but is not mistaken for global concurrency control.
- Idempotency prevents accidental duplicate provider calls on client retry.
- Provider failure returns safe unavailable status; no synthetic content.
- Per-user limits remain separate from global provider budget.

## 12. Status and next work

- Source audit: AIEngine, ai_provider_policy, VoiceEngine, API lesson/assessment/voice paths and rate-limit layer inspected.
- Provider docs: Groq rate-limit headers/organization scope and Gemini retry guidance reviewed.
- Current global provider budget: not implemented.
- Current global concurrency admission: not demonstrated.
- Retry-After use: captured but not enforced by AIEngine.
- No live provider quota/account state was inspected.
- No provider request or TTS generation was run.
- No code, test, dependency, database, migration, CI or deployment change.

**Status remains IN_RESEARCH / DRAFT.**

**Next:** Batch 237 — reconcile provider budget requirements with the zero-cost deployment topology and current Vercel/Render execution model; define what can be enforced on the free tier without introducing an unavailable worker/Redis dependency. No implementation before owner approval.
