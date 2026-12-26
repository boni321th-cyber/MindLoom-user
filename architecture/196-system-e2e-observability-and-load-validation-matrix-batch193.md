# System E2E Test, Observability & Load Validation Matrix — 25 Engines

**Document ID:** MINDLOOM-ARCH-VERIFY-196  
**Research batch:** 193  
**Status:** IN_RESEARCH / DRAFT — test/observability audit and release gates; no test or telemetry implementation  
**Code baseline reviewed:** main tree at 56bb17cee4f6416a10aa33e1bd8664a921ac86aa (latest CI run also tested the same code tree plus a docs-only commit)  
**Parent documents:** 00-architecture-plan, 184–195  
**Scope:** Consolidate current test evidence, identify missing integration/load/observability layers, and define the E2E matrix across all 25 subject engines, 58 current capabilities, lesson claims, evidence, board, voice, persistence and release lifecycle.

## 1. Executive decision

MindLoom has a substantial unit/integration test base and a successful latest CI run, but it does not yet have an end-to-end proof of all 25 subject engines, factual correctness, claim provenance, voice quality or production concurrency.

Current strongest evidence:
- latest MindLoom core test run 51943820199 completed successfully;
- 655 Python unit tests passed;
- browser voice-mapping test passed;
- 2 Chromium E2E tests passed;
- PostgreSQL voice-ownership migration validation passed;
- Next.js production build passed;
- a successful engine-dependency-audit run 51396157445 passed contract audit plus science-core, chemistry and language-NLP adapter smoke jobs.

Important limits:
- the latest core workflow's live topic benchmark job was skipped because it is manual/workflow_dispatch only;
- the prior 215-request live Groq benchmark generated only 54 lessons, with 53 sequence-contract passes and 161 unavailable/failed cases;
- all 215 benchmark cases had subject_engine_executed_for_lesson=false;
- no human review was completed and no learning gain was measured;
- the claim-evidence auditor is a narrow lexical-overlap prototype, not a semantic fact checker, and no integration into the current API/AIEngine lesson path was found;
- there is no Locust/k6/Artillery load-test suite in the current repository tree;
- no dedicated OpenTelemetry, Prometheus or Sentry instrumentation, request_id/trace_id propagation or metrics endpoint was found in the inspected code/search;
- the dependency inventory reports 108 declarations and 108 static test-source bindings, but every verification field remains declaration_only.

**Decision:** report quality in separate dimensions: engine execution, independent correctness, teaching structure, claim/evidence support, language quality, voice alignment, learner outcomes, security and load. A green unit-test badge must never be interpreted as “25 engines verified” or “lessons factually accurate.”

## 2. Current CI and benchmark evidence

### 2.1 Latest core CI run

Run: https://github.com/boni321th-cyber/MindLoom-user/actions/runs/51943820199  
Source SHA: 575aedb06c405bf153760ac0e3cefbaa4fc5592e (the code tree was the same as parent 56bb17; the commit contained a documentation-only file later removed from main).

Results:
- unit-tests: success; 655 tests in 5.351 seconds;
- migration-validation: success; voice ownership migration validated against disposable PostgreSQL;
- web-build: success;
- browser lesson voice mapping: success;
- Chromium E2E: 2 passed:
  1. complete lesson playback reveals captions and cumulative board writing in sync;
  2. guest lesson stays text-only and keeps every sequence write available;
- Next.js production build: success;
- topic-benchmark: skipped (manual workflow only).

This proves the current test suite and two mocked/browser playback scenarios pass on that code tree. It does not prove real provider reliability, all 58 oracle results, human pronunciation quality, source grounding or production load.

### 2.2 Successful optional dependency audit

Run: https://github.com/boni321th-cyber/MindLoom-user/actions/runs/51396157445  
All jobs passed:
- contract-audit;
- optional science-core adapter smoke;
- optional chemistry adapter smoke;
- optional language-NLP adapter smoke.

The artifact reports:
- 25 subject engines;
- 108 capability declarations;
- static test-source bindings for all 108;
- verification=declaration_only for every declaration;
- typed input fields and output schemas not declared;
- runtime topology: single API process with no verified background workers;
- package groups and execution locations are candidate/declaration mappings, not proof of deployed workers.

The earlier run 51395873185 was cancelled; a later successful run 51396157445 is the correct successful optional-adapter evidence. The successful run still does not provide independent-oracle correctness.

### 2.3 215-case live Groq benchmark — critical failure evidence

Run: https://github.com/boni321th-cyber/MindLoom-user/actions/runs/50836246532  
Artifact: mindloom-subject-topic-benchmark, 215 cases, source SHA aeb23e5d47b0d0e4a8da010d5027c6ebe960811e.

Results:
- total prompts: 215;
- lessons generated: 54;
- sequence-contract passed: 53;
- failed/unavailable or invalid: 162 (161 provider/fallback unavailable plus 1 invalid sequence);
- model attempts: 595;
- accepted attempts: 54;
- rejected attempts: 35;
- errors: 506;
- error reasons: 447 RateLimitError, 59 BadRequestError;
- 34 output_truncated rejections and 1 invalid_lesson_or_sequence_contract;
- human_review_completed: 0;
- learning_gain_measured: false;
- subject_engine_executed_for_lesson: false for all 215 cases;
- source_supported=false and grounded=false for all 215 cases.

The 25 subject contexts were present, but generation was not achieved for all subjects. The first ten contexts received some accepted lessons; the later fifteen had zero generated lessons in this run after provider quota/rate-limit failures.

This benchmark is valuable evidence of provider/quota fragility and teaching-sequence contract behavior. It is **not** a 25-engine execution benchmark, factuality benchmark or student-learning study.

### 2.4 190-case offline lesson-structure benchmark

tests/test_learning_benchmark.py verifies that prompt coverage matches all 25 registered subjects and totals 190 unique prompts. It checks lesson structure and a ten-dimension human review template. The mechanical score explicitly says not_factual_accuracy.

This is a useful structural test set, not a correctness or learning-gain result.

## 3. Claim/evidence prototype audit

Current source: src/engines/claim_evidence_auditor.py. Tests: tests/test_claim_evidence_auditor.py.

What it actually does:
- extracts sentence-sized candidate claims from response blocks, lists and table cells;
- caps extraction at 40 claims and truncates each candidate to 500 characters;
- permits only HTTPS Wikipedia hosts (English and Bangla);
- checks source content SHA-256;
- calculates lexical token overlap;
- checks whether numeric strings in the claim occur in source text;
- labels high overlap as text_overlap_candidate;
- explicitly returns independent_truth_verification=false.

It does not:
- perform semantic entailment or contradiction checking;
- verify source authority, freshness, context or rights;
- handle multi-hop evidence;
- validate equations/units or domain calculations;
- measure extraction precision/recall;
- map claim IDs to current lesson step.say/write/sequence fields;
- produce release/rights receipts;
- prove that all factual claims were extracted.

The tests cover five simple cases: prose/list extraction, lexical-overlap candidate, missing numeric value, bad hash/unapproved host and empty input. The current lesson schema uses title/steps/say/draw/sequence, while this prototype expects response.blocks. No integration into api/index.py or AIEngine.generate_lesson was found in the current lesson path.

**Decision:** retain this as a conservative source-integrity/overlap prototype only. Do not call it a semantic fact checker or lesson verification engine. Adapt it to the current lesson schema only after the claim/evidence contract and gold evaluation set are approved.

## 4. Canonical E2E test layers

| Layer | Test target | Required evidence | Release interpretation |
|---|---|---|---|
| T0 Contract/static | 25 subjects, 58 capabilities, aliases, schemas, dependency/resource/rights metadata | deterministic manifest + schema tests | Declared only |
| T1 Capability execution | each of 58 direct GlobalCore routes | input/output/edge tests and runtime result | Executable for tested inputs |
| T2 Independent correctness | each numerical/scientific capability | independent oracle/reference/human receipt | Verified only within tested scope |
| T3 Routing parity | QuestionRouter → TaskPlanner → ExecutionOrchestrator → GlobalCore → validator | every active ID selectable or intentionally blocked; no drift | Routeable and releasable |
| T4 API contract | /api/lesson, guest/auth, health, voice jobs, progress | request/response compatibility and auth tests | API compatible |
| T5 Lesson generation | AIEngine across 25 subjects and Bangla/English/code-mixed | structural + semantic + factual review | Teaching output quality |
| T6 Claim/evidence | extraction, retrieval, citation, contradiction, release | annotated gold set + oracle/reference/human review | Claim-level support |
| T7 Board/voice | write/pronounce/explain, audio boundaries, claim spans, captions, speed/seek | browser E2E + real provider/native-speaker review | Synchronized and understandable |
| T8 Persistence/security | sessions, revisions, claims, receipts, RLS, revocation, guest | transaction rollback, owner isolation, deletion/revocation tests | Safe lifecycle |
| T9 Resilience/load | provider errors, queue/job expiry, DB pressure, concurrency | isolated load/fault tests and resource telemetry | Capacity envelope |
| T10 Human/learner | factuality, pedagogy, pronunciation, misconception prevention, learning gain | blind subject-expert/native-speaker/learner evaluation | Educational effectiveness |

T0–T4 must be deterministic CI gates. T5–T7 combine automated checks with human review. T8 is security/release blocking. T9 runs only in isolated performance staging. T10 is a separate evaluation program.

## 5. Coverage matrix — all 25 subjects

Every subject must have a row with:
- subject_id and engine version;
- active capability IDs;
- historical candidate IDs and decision state;
- direct execution test IDs;
- independent oracle/reference test IDs;
- dependency profile and platform status;
- resource tier and max input;
- router policy;
- output-validator policy;
- lesson-generation cases in Bangla/English;
- claim/evidence test set;
- board/voice sample;
- rights and source policy;
- owner/reviewer and last passing commit.

Coverage rules:
- all 25 subjects must have a valid generic domain_query route;
- all 58 current capabilities must have direct execution tests;
- all 58 must have a validator policy or an explicit blocked/deferred state;
- no subject is marked “complete” from a generic domain_query test alone;
- the 19 historical candidates remain separately tracked;
- 4 P0 target capabilities (Math linear_algebra/numerical_ode/symbolic_calculus and Statistics ordinary_least_squares) remain backlog until implemented and verified;
- no topics are hardcoded into engines; benchmark topics are runtime test inputs only.

## 6. Capability test contract — all 58

For each capability:
1. schema valid/invalid cases;
2. minimum, maximum and boundary values;
3. invalid type, missing field, extra field and non-finite value;
4. exact known-answer vectors;
5. independent oracle or authoritative reference;
6. metamorphic/property tests where mathematically appropriate;
7. units, rounding, precision and assumptions;
8. adversarial/ambiguous input;
9. dependency missing/fallback behavior;
10. CPU/RAM/wall/output budget;
11. GlobalCore direct route;
12. QuestionRouter selection and TaskPlanner plan;
13. ExecutionOrchestrator output-validator policy;
14. lesson-context handoff;
15. claim/evidence/release state.

No single generic test should claim to verify all capabilities. The 55-case execution matrix, two Chemistry adapter tests and one_sample_t_test direct test are execution coverage, not 58 independent oracle proofs.

## 7. Cross-layer E2E scenarios

### 7.1 Numerical lesson
- learner asks a calculation question;
- router selects the exact capability;
- planner binds manifest hash and version;
- handler executes within budget;
- independent oracle verifies result and units;
- validator issues verification receipt;
- AIEngine receives result as computation, not citation;
- final lesson claim maps to the receipt;
- board formula and spoken explanation map to the same claim;
- voice uses exact released text digest;
- saved revision and progress remain separate.

### 7.2 Source-grounded lesson
- retrieval returns versioned source records;
- rights are checked for retrieval, external model prompt, display and TTS separately;
- claims link to exact source spans;
- contradiction/staleness is detected;
- final lesson is re-audited;
- citations appear at claim/step level;
- source revocation blocks future display/voice/export.

### 7.3 Guest lesson
- guest can generate/read the lesson;
- no user-owned session is created;
- voice remains text-only under current auth policy;
- no guest content is attached to an account without explicit save;
- provenance is ephemeral and bounded.

### 7.4 Voice/board lesson
- provider returns exact/partial/no alignment;
- exact spans map to write/speech/claim spans;
- approximate fallback is visibly labelled coarse;
- pause/resume/seek/speed/caption toggles preserve audio-clock alignment;
- provider outage preserves readable written lesson;
- audio and claim map invalidate on content digest change.

### 7.5 Revocation/deletion
- source or rights receipt is revoked;
- release state changes and reads fail immediately;
- voice jobs queued for the old revision are invalidated;
- cached audio/object is removed or inaccessible;
- immutable original receipt remains with a revocation event;
- user deletion cascades/anonymizes according to retention policy.

## 8. Observability contract

### 8.1 Trace identity

Propagate:
- request_id and trace_id;
- lesson_revision_id;
- plan_id and manifest_hash;
- subject_id;
- capability_id/version and execution_id;
- claim_id and evidence_item_id;
- verification_receipt_id and release_receipt_id;
- voice_job_id and voice_render_id.

Do not use high-cardinality IDs as Prometheus metric labels. Keep them in logs/traces.

### 8.2 Bounded metrics

API/provider:
- request count, status, p50/p95/p99 latency;
- rate-limit, timeout, retry, provider fallback and quota failures;
- token budget requested/used and provider cost where available.

Capability:
- execution count, latency, failure, dependency_missing, budget_exceeded;
- input/output size and peak memory;
- oracle pass/fail/partial and validator state.

Claims/evidence:
- claims extracted, supported, unsupported, disputed and blocked;
- evidence retrieval Recall@k and citation support metrics;
- false-support and unsupported-release rate;
- human review queue and adjudication rate.

Voice:
- queued/processing/completed/expired jobs;
- provider/model failure and synthesis latency;
- exact/partial/coarse alignment ratio;
- unmatched word spans and transformation-map failures;
- audio bytes, cache hit and stale/revoked render count.

Persistence/security:
- insert/transaction failure and rollback;
- RLS/owner-denial counts;
- source/rights revocation propagation time;
- expired job/object cleanup;
- database connection/statement latency and storage usage.

Frontend:
- audio playback interruptions;
- alignment drift and missing boundary rate;
- board reveal mode (exact/phrase/coarse);
- browser/device failure categories.

### 8.3 Privacy and low-cost logging

- Never log raw learner questions, full lesson text, audio_base64, source documents, private notes, passwords or provider secrets.
- Use digests, bounded lengths, status codes and redacted error categories.
- Keep 100% error/security/revocation events; sample low-risk success traces if necessary.
- Keep metric labels bounded to subject, capability, status, provider, language and runtime profile.
- Do not write every metric to Supabase on every request; use runtime/provider logs and bounded aggregates to avoid database amplification.
- No paid observability service is required for the initial profile; structured JSON logs and platform metrics are the minimum. Add full distributed tracing only when the architecture and budget justify it.

## 9. Load and capacity test plan

### 9.1 Distinguish user concurrency types

- connected_idle: browser sessions connected but not generating;
- active_reading: lesson content retrieval and progress updates;
- active_generation: simultaneous AI lesson requests;
- active_voice: simultaneous TTS generation/polling;
- mixed_peak: generation + voice + progress + retrieval.

A target of 10,000 connected idle clients is not the same as 10,000 simultaneous AI/TTS requests.

### 9.2 Staged profiles

| Stage | Concurrency target | Environment | Provider behavior |
|---|---:|---|---|
| L0 | 1–10 | local/unit | deterministic mocks |
| L1 | 10–50 | isolated free staging, if safe | mock provider and bounded DB |
| L2 | 100–500 | dedicated staging with explicit resource budget | simulated provider latency; small real-provider spot checks |
| L3 | 1,000–5,000 | horizontally scalable performance environment | synthetic provider; no production traffic |
| L4 | 10,000 | approved scalable staging only | synthetic provider; no real provider quota burn |

Do not run L2–L4 against Render Free production or a real Groq quota. Render Free's 0.1 CPU/512 MB single-instance topology is not a credible target for 10,000 simultaneous active AI/voice requests. Static CDN delivery and idle connections must be measured separately from dynamic API capacity.

### 9.3 Load dimensions

- ramp-up and ramp-down;
- steady-state duration;
- request mix and payload sizes;
- p50/p95/p99 latency;
- throughput and error rate;
- CPU/RSS and memory growth;
- event-loop/thread saturation;
- DB connection/statement latency;
- rate-limit RPC contention;
- provider quota/retry behavior;
- voice job backlog/stuck state;
- cache hit/miss and audio size;
- duplicate session/revision writes;
- RLS isolation under concurrency.

### 9.4 Fault injection

- provider 429/daily quota exhausted;
- provider 5xx/timeout/invalid JSON/truncated output;
- Supabase unavailable or slow;
- database connection pool exhausted;
- job process restart after queued/processing;
- voice provider timeout while background thread continues;
- stale manifest hash;
- missing dependency/native wheel;
- rights service unavailable;
- source revocation during playback;
- audio object deletion/expiry;
- memory pressure and oversized input.

Pass criteria must be approved after baseline measurements. Do not invent p95/error-rate targets before measuring the real topology. At minimum: no data leakage, no unbounded memory growth, no duplicate immutable release, no unsupported verified claim and no silent job loss.

## 10. CI workflow changes proposed (not implemented)

- Keep standard unit tests and browser E2E on pull requests.
- Keep live provider benchmark manual and quota-aware.
- Add a separate manual performance workflow using k6 or Locust with mock providers; do not add these packages to API runtime dependencies.
- Add a contract-parity job: 58 active IDs vs router vs validator vs catalogue.
- Add a claim-evidence gold-set job, split by language and subject.
- Add an oracle test report artifact with PASS/FAIL/PARTIAL/BLOCKED per capability.
- Add a real-provider smoke sample with very low concurrency and explicit quota ceiling.
- Add scheduled cleanup/revocation tests only when a worker/cron design exists.
- Upload machine-readable artifacts even on failure, with no learner PII or raw source/audio payloads.

## 11. Release gates

A production release must not claim:
- “25 subject engines verified” unless every engine/capability has direct execution and correctness evidence;
- “all lessons factual” unless claim-level evidence/oracle and final-lesson audits pass;
- “word-by-word synchronized” when alignment is estimated/coarse;
- “10,000 concurrent users supported” without an isolated L4 load test and documented resource topology;
- “voice worker durable” while jobs are processed only by process-local BackgroundTasks.

Required minimum gates:
- all 58 active capabilities have a validator policy or explicit disabled/deferred state;
- all 25 subjects have routing and lesson-generation coverage;
- P0 capability backlog is visible and not falsely marked active;
- high-risk claims have evidence/oracle/human review;
- board/voice uses exact revision and release digest;
- RLS, guest and owner isolation pass;
- source/rights revocation blocks reads immediately;
- load tests run only in isolated environments;
- resource budgets and cost ceilings are explicit.

## 12. Final status

**IN_RESEARCH / DRAFT.** The current suite is stronger than a basic prototype: 655 Python tests and two browser E2E tests pass, and all three optional dependency smoke groups passed in the successful audit run. But the live benchmark shows severe provider quota fragility (54/215 generated), no subject-specific engine execution, no human review, and no learning-gain evidence. The claim auditor remains lexical-only. There are no load tests or dedicated tracing/metrics layer.

No code, tests, benchmark, telemetry, workflow, dependency, database, account, worker, service, merge or deployment changed.

**Next:** Batch 194 — architecture completion checklist and evidence-based finalization gate: identify exactly which architecture documents are complete, which decisions remain open, and what must be approved before implementation begins.
