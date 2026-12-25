# MindLoom Complete System Failure Audit — Initial Evidence Pass

**Audit date:** 2026-12-21  
**Audited ref:** `architecture/autonomous-teaching-contract-batch`  
**Audited head:** `eaaa113c7647e4a5158d80742ce7d0b2faeb5280`  
**Status:** historical code-inspection audit with a current disposition appended (2026-12-25); not a production security audit, learner study, or proof of 25-domain teaching quality.

## Executive decision

MindLoom has a useful foundation: 25 subject factories, a shared AI lesson generator, a subject-engine abstraction, a small shared executable tool registry, evidence-gated source retrieval, output validation, and a learner-response diagnostic helper.

However, the current implementation does **not** yet justify the claim that 25 subjects are independently capable teaching engines, that the planner governs execution, or that all important answers are independently verified. The most important work is not adding more libraries. It is making the existing routing, capability declarations, execution, evidence, and pedagogy contracts truthful and enforceable.

No production deployment, migration, or PR merge was performed during this audit.

## Evidence inspected

The audit inspected the current PR branch and the following implementation areas:

- `src/engines/global_core.py`
- `src/engines/question_router.py`
- `src/engines/task_planner.py`
- `src/engines/execution_orchestrator.py`
- `src/engines/engine_registry.py`
- `src/engines/demand_driven_subject_engine.py`
- `src/engines/source_grounded_subject_engine.py`
- `src/engines/output_validator.py`
- `src/engines/diagnostic_reasoning.py`
- `src/engines/cross_discipline_capabilities.py`
- `src/ai_engine.py`
- representative subject modules: mathematics, physics, chemistry, biology, statistics, English, history, law, engineering, accounting/finance, business/management and psychology
- `api/index.py` lesson creation path

The engine directory contains 25 subject engine modules, in addition to shared infrastructure modules. The 25 registered subject names are declared in `GlobalCore._ENGINE_MODULES`.

## Findings by severity

### Critical — planner output is not the execution contract

**Evidence:** `api/index.py::_create_lesson` calls `TaskPlanner().plan(route)`, then separately calls `_orchestrator().execute(route)`. `ExecutionOrchestrator.execute` accepts the route, not the plan. The plan is returned for response metadata but does not constrain the executed candidate list.

**Failure mode:** the planner can describe an action that is not the action executed. Stale capability declarations, plan dependencies, budget, stop conditions and plan ordering cannot be enforced by the orchestrator because the plan is not its input.

**Required fix:** define a typed, versioned plan from a canonical manifest; make the orchestrator accept that plan, revalidate it against the current manifest, and reject stale or malformed plans. Keep route extraction and execution separate. Do not merely pass the current advisory dictionary through and call it enforcement.

### Critical — capability truth is fragmented across multiple registries

**Evidence:** capability information exists in at least four places:
- subject engine declarations via `CapabilitySpec`;
- `QuestionRouter._ENGINE_CONTRACTS`, a separately maintained subject/capability/field map;
- `EngineRegistry`, a separate registry for shared arithmetic, symbolic and graph tools;
- `EngineOutputValidator._SUBJECT_ENGINE_CAPABILITIES`, another capability-name collection.

**Failure mode:** one registry can say a capability exists while another omits it or declares different required fields. A route can be accepted by the LLM-facing contract but fail at execution, or a validator can apply the wrong policy. This is a drift and false-readiness risk.

**Required fix:** one runtime manifest assembled from actual engine declarations and shared tool declarations. Router, planner, orchestrator and validator policy should consume that manifest or a derived immutable snapshot. Retain explicit ownership and namespace shared tools separately from subject capabilities.

### Critical — 25 registered engines do not establish 25 deep domain engines

**Evidence:** `GlobalCore` registers 25 subject factories. Several domain modules (for example history, law, engineering, accounting/finance, business/management and psychology) are very small wrappers around `SourceGroundedSubjectEngine` and `register_discipline_capabilities`. The shared base supplies `domain_query` and `knowledge_search`; these retrieve reviewed passages. Other subjects have more concrete deterministic capabilities, such as mathematics, physics, chemistry, biology, statistics, geography, ICT, economics, electronics, astronomy, language and music operations.

**Failure mode:** engine registration or a generic `domain_query` can be mistaken for domain-specific reasoning or teaching competence. Source retrieval can support an answer, but token overlap or the presence of a reviewed passage is not proof that the answer is correct, comprehensive, current or pedagogically effective.

**Required fix:** publish a per-capability coverage matrix with declared, executable, tested, oracle-verified, reviewed and learner-evaluated states. A subject with only reviewed-source retrieval must be described as source-backed retrieval, not as a fully implemented expert engine. Do not invent domain operations to fill a count.

### High — manifest schema is too weak for safe planning

**Evidence:** the current demand-driven manifest exposes capability ID, state, version, description and required field names. It does not expose complete typed input/output schemas, units, optional fields, bounds, preconditions, risk, dependency/license/runtime details, resource budgets, or verification evidence.

**Failure mode:** the router cannot validate the exact payload contract; the planner cannot estimate cost/risk; the orchestrator cannot enforce resource limits; downstream components cannot reliably interpret outputs.

**Required fix:** extend existing declarations (do not add a second registry) with typed schemas and metadata. Use JSON Schema or an equivalent already-supported schema representation only after checking current dependencies and runtime constraints. Validate both input and output at the boundary.

### High — orchestrator has no enforceable execution budgets in its current contract

**Evidence:** `ExecutionOrchestrator.execute` executes selected registry and subject capabilities sequentially. The inspected method does not accept a plan, deadline, cancellation token, aggregate budget, retry policy, or per-capability resource budget.

**Failure mode:** a slow or stuck capability can consume the request lifetime; multiple operations can exceed a combined budget; there is no policy-level way to stop a plan before the next expensive operation. Provider timeout behavior is not equivalent to an orchestrator-wide deadline.

**Required fix:** add bounded execution context, per-call timeout, aggregate deadline/cost limits, cancellation, and explicit transient/idempotent retry classification. Never retry invalid input or non-idempotent side effects automatically.

### High — independent verification coverage is incomplete

**Evidence:** `EngineOutputValidator` has explicit recomputation paths for selected calculations (including kinematics, projectile motion, work/energy, market equilibrium, price elasticity and great-circle distance). It also maintains a separate capability-name set. The validator itself documents that structural checks are not scientific or factual correctness. Several outputs are necessarily marked for review rather than independently checked.

**Failure mode:** a successful output or shape validation may be misread as a verified result. Recomputing with a second formula implementation in the same codebase is useful defense-in-depth, but is not automatically an independent external oracle; shared assumptions and shared mistakes remain possible.

**Required fix:** record verification class per capability: schema, independent library/reference, metamorphic, source support, expert review and learner outcome. For numerical capabilities, use independently specified test vectors and external trusted implementations where appropriate. Keep unsupported scopes explicitly unverified.

### High — source-grounded retrieval is not yet a complete knowledge-quality system

**Evidence:** `SourceGroundedSubjectEngine` stores reviewed passages and combines them with shared RAG retrieval. Its local in-memory passage search uses token overlap. It explicitly says retrieval overlap and content integrity are not proof of factual truth.

**Failure mode:** weak retrieval can miss relevant material or rank irrelevant passages; human approval can be mistaken for proof; source freshness, conflicting sources, jurisdiction and version can be mishandled.

**Required fix:** keep source provenance, jurisdiction/edition/date and review status; evaluate retrieval recall and precision; surface conflicts and stale evidence; separate source-supported claims from model-generated explanation. Do not require RAG for every lesson where it adds no value, but do require authoritative evidence in high-stakes or rapidly changing domains.

### High — teaching quality is primarily prompt-guided, not yet measured

**Evidence:** `AIEngine` has subject-specific teaching guide text and level rules. This is a useful prompt-level teaching policy, but it is not a validated pedagogical controller. The lesson schema and prompt are not by themselves proof of correct sequencing, appropriate scaffolding or learning.

**Failure mode:** the model can follow the requested format while skipping prerequisites, giving an incorrect analogy, overexplaining, leaking practice answers, or failing to adapt after a student says they are stuck.

**Required fix:** represent lesson segments, spoken narration and board content separately; implement free-text stuck-point interpretation; choose a different explanation strategy when the learner is stuck; add voluntary MCQ with exactly four selectable choices and explicit submission; evaluate unaided mastery, delayed retention and transfer. Do not infer a misconception from one wrong answer.

### High — voice and board synchronization is approximate

**Evidence:** current UI uses browser SpeechSynthesis and speech-boundary events where available, with a timed fallback. The existing contract already acknowledges that boundary events are not reliable across browsers.

**Failure mode:** a word may appear before/after it is spoken, Bengali voice availability and pronunciation vary by device, and equations/code-mixed text may be read unnaturally.

**Required fix:** benchmark candidate TTS models with native Bengali speakers and code-mixed/math test sets; use real audio word/phrase alignment timestamps where available; keep board text distinct from spoken explanations; disclose fallback limitations. Do not claim exact sync from timer estimates.

### High — shared tool registry is narrow compared with the intended system

**Evidence:** the inspected `EngineRegistry.build_default_registry()` registers three shared executable capabilities: safe arithmetic, symbolic math and graph engine. Domain modules also lazy-import domain packages and the cross-discipline module contains additional deterministic operations.

**Failure mode:** tools implemented in subject modules and shared tools are not discoverable through one consistent registry; cross-subject reuse is difficult to reason about, and dependency/license/budget policies are not centrally visible.

**Required fix:** create one discoverable tool catalogue from actual declarations, including subject tools and shared tools, with capability-based access control. Reuse tools across subjects only where schemas, semantics and verification fit. Do not load every package for every question.

### Medium — on-demand manifest inspection still constructs an engine

**Evidence:** `GlobalCore.capability_manifest(subject)` invokes the subject factory to call `capability_manifest()`, though it avoids storing that instance in `_instances`.

**Failure mode:** importing a subject module or constructing an engine may have side effects or cost; repeated manifest reads may repeat construction. This has not yet been benchmarked across all 25 engines.

**Required fix:** measure import and construction latency/memory and inspect module side effects. If material, move static declarations to side-effect-free metadata or cache immutable manifests with explicit invalidation/versioning. Do not pre-import all heavy optional packages.

### Medium — subject selection and route trust need stronger boundaries

**Evidence:** the LLM router proposes subject, capability and payload; code validates fields against the duplicate contract and checks that extracted values are grounded in the student's question. The UI-selected subject can override the detected subject and selects `domain_query`.

**Failure mode:** model-generated payloads remain untrusted; string-substring grounding is not semantic proof; aliases and optional defaults can be misinterpreted; user-selected subject mismatch may yield poor retrieval.

**Required fix:** use typed manifest schemas and source-span-aware extraction for numeric/scientific inputs. Treat the router as an untrusted proposer. Validate subject ownership, units, ranges and all required fields again immediately before execution.

### Medium — current CI does not cover the whole quality claim

**Evidence:** GitHub Actions run **#2334** on the audited head completed successfully for `unit-tests` and `web-build`. The `topic-benchmark` job was skipped by its workflow condition.

**Failure mode:** passing unit/build jobs cannot establish 25-engine coverage, independent correctness, learner outcomes, natural voice quality, production capacity or full benchmark readiness.

**Required fix:** add per-capability test discovery and benchmark reports, but only from real executable declarations. Keep topic benchmark skipped status visible until its condition and dataset are genuinely ready.

## What is already useful and should be preserved

- The 25 subject factory map and lazy per-subject instance cache are a reasonable foundation.
- Topic-independent engine boundaries are aligned with the project requirement.
- `SourceGroundedSubjectEngine` has conservative review gating and provenance fields; preserve these safeguards.
- Guest learning and the existing Supabase authentication/rate-limit path must not be broken by architecture work.
- The output validator's explicit limited scope is safer than claiming every output is verified.
- Subject-specific teaching guidance in `AIEngine` is a useful initial policy, provided it is later tested rather than treated as proof.
- Optional dependencies are often imported inside capability functions, which supports lazy loading.

## First-principles target and next implementation sequence

1. **Inventory and capability truth:** enumerate every engine and every actual handler from runtime declarations. Report generic retrieval separately from domain computation. Identify duplicate capability IDs, missing handlers, import side effects and dependency failures.
2. **Canonical typed manifest:** enrich existing capability declarations with typed input/output schemas, optional fields, units, bounds, preconditions, risk, dependencies, resource budget and evidence status.
3. **Router migration:** replace `_ENGINE_CONTRACTS` with manifest-derived contracts while preserving current extraction/grounding checks. Fail closed on unknown capability or schema mismatch.
4. **Planner/orchestrator binding:** make the planner return a manifest hash/version and typed action graph. Make the orchestrator execute only that plan after revalidation, enforcing deadlines, aggregate budgets, cancellation and safe retry rules.
5. **Capability evidence:** build independent oracle and metamorphic suites by capability; do not mark a whole subject verified from smoke tests.
6. **Teaching lifecycle:** implement the structured lesson/board/narration contract, free-text stuck-point adaptation and optional four-choice MCQ flow; preserve learner agency.
7. **Voice evaluation:** compare lightweight TTS candidates under license, pronunciation, prosody, code-mixed, latency, memory and device tests before choosing one.
8. **Reliability and learning evaluation:** test privacy/security, concurrency, cold starts, load, rollback, delayed retention and transfer.

## Acceptance rules

- No topic hardcoding inside engines.
- No dummy handlers, fabricated test data presented as proof, fake oracle, or silent fallback to unverified results.
- No new library unless a measured capability need, license review, platform fit and resource benchmark justify it.
- Every capability has an explicit readiness state and evidence provenance.
- The plan that is shown is the plan that is executed.
- No merge, production migration or deployment without explicit approval.
- A successful build is not a teaching-quality or learner-outcome claim.


## Follow-up implementation — planner-bound execution

The initial Critical finding about the planner/executor mismatch has now received a first, deliberately narrow fix:

- `api/index.py::_create_lesson` passes the exact plan returned by `TaskPlanner.plan(route)` to `ExecutionOrchestrator.execute(route, plan=plan)`.
- The orchestrator validates that the plan is successful, matches the route's subject and question, has consistent action/capability lists, contains no duplicate actions, and names exactly the executable candidates present in the route.
- Only the planned shared tools and subject capability are executed. Invalid or mismatched plans fail closed before tool execution.
- Existing callers that omit a plan remain compatible, but the orchestrator generates and validates a plan internally rather than bypassing planning.
- The planner no longer schedules both the subject's `linear_equation` capability and the shared `symbolic_math` capability for the same equation route.

Regression coverage was added for real safe-arithmetic execution, route/plan mismatch, omitted actions, inconsistent declarations, and the legacy call path. This code change is not yet CI-verified at the latest branch head. It does not yet bind plans to a manifest hash/version or add aggregate budgets, cancellation, timeouts or retry enforcement; those remain open.


---

## Current disposition — 2026-12-25

**Current source baseline:** main at 56bb17cee4f6416a10aa33e1bd8664a921ac86aa.  
**Purpose:** preserve the original 2026-12-21 findings while recording which findings have changed in source. This section does not rewrite the historical audit.

| Original finding | Current source disposition | Remaining gap |
|---|---|---|
| Planner output was not passed to the orchestrator | **NARROW SOURCE FIX PRESENT.** api/index.py::_create_lesson now calls execute(route, plan=plan); the orchestrator validates and executes the supplied plan. | Verify CI at the exact source SHA; bind plan to canonical manifest digest/version; add aggregate budgets, cancellation, deadlines and retry semantics. |
| Capability declarations fragmented across engine, router, shared registry and validator | **OPEN.** Separate declarations/contracts remain in current source. | Complete one canonical source-derived manifest and parity tests. |
| 25 registrations do not mean 25 expert engines | **STILL TRUE, WITH MORE DETERMINISTIC TOOLS.** Current source registers 25 engines; 11 engines now use cross_discipline_capabilities.py with 31 bounded helper declarations. | Full domain coverage, independent oracles, API route parity, expert review and learner outcomes remain incomplete. |
| Manifest lacks complete typed input/output and resource metadata | **OPEN.** Current declarations still do not expose a complete canonical typed contract for all capabilities. | Typed schemas, units, bounds, dependency/license readiness, resource budget and verification evidence. |
| Orchestrator lacks enforceable aggregate budgets/cancellation | **OPEN.** Plan binding does not itself provide aggregate resource/deadline enforcement. | Per-call and aggregate deadline, cancellation, concurrency, resource and safe retry policies. |
| Independent verification coverage incomplete | **OPEN.** Validator has selected recomputation paths; this is not independent verification for every capability. | External oracle/reference evidence per capability and explicit release-state enforcement. |
| Source-grounded retrieval is not a complete knowledge-quality system | **OPEN.** Review-gated passages and SQLite-backed shared RAG remain limited evidence mechanisms. | Retrieval evaluation, freshness/conflict handling, durable deployment storage and high-stakes source policy. |
| Teaching quality mostly prompt-guided | **OPEN.** Structured write/pronounce/explain sequence exists, but no learner-outcome proof is implied. | Human educator review, stuck-point adaptation evaluation, unaided mastery, delayed retention and transfer. |
| Voice/board synchronization approximate | **UPDATED DETAIL IN docs/VOICE_ENGINE_RELIABILITY.md AND architecture/154–158.** Provider word-to-source mapping and synthetic unit-start tests exist. | Exact word-to-grapheme/semantic board-event alignment, real provider timing corpus, Bangla grapheme safety and perceptual review. |
| Shared tool registry narrow | **OPEN.** Shared EngineRegistry remains distinct from subject capability declarations. | Canonical discovery and access policy across subject and shared tools. |
| Manifest inspection constructs engine | **OPEN / NEEDS MEASUREMENT.** GlobalCore manifest inspection constructs an engine instance without retaining it. | Import/construction cost and side-effect audit; immutable manifest caching if measured necessary. |
| Router/subject selection trust boundary | **OPEN.** Router is still a proposer and explicit UI subject selection currently selects domain_query for registered subjects. | Manifest-derived schema validation and semantic/unit grounding before execution. |
| CI did not run live topic benchmark | **WORKFLOW-DISPATCH-ONLY BY DESIGN.** The benchmark remains provider-secret/quota dependent and is not part of ordinary PR CI. | Report exact latest workflow run and artifact before making benchmark claims. |

### Current voice and teaching references

The initial audit's voice paragraph described an earlier browser SpeechSynthesis path. The current backend voice implementation and its frontend timeline are documented in:
- docs/VOICE_ENGINE_RELIABILITY.md;
- docs/TEACHING_SEQUENCE_ARCHITECTURE.md;
- architecture/154-learner-runtime-voice-audit-batch151.md;
- architecture/155–158.

Do not use the 2026-12-21 voice description as the current provider inventory.

### Disposition rule

A finding may be marked **fixed** only when:
1. the current source contains the correction;
2. a focused regression test covers the failure mode;
3. the test result is tied to the same commit SHA;
4. the correction does not introduce a new security/resource regression.

A source-level change without a verified test is “source fix present; verification pending,” not fully fixed.
