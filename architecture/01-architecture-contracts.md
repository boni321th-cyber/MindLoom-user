# MindLoom Architecture Contracts — Component Boundaries and System Invariants

**Document ID:** MINDLOOM-ARCH-CONTRACT-001  
**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 1 — Architecture Contract Finalization  
**Version:** 1.0  
**Status:** DRAFT — repository-reconciled proposal; owner review required  
**Inspection baseline:** main at 718a804fde8716289373b67d6e187ac02f135c3b  
**Scope:** Six primary components and four cross-cutting responsibilities.  
**Change type:** Documentation only. No runtime code, tests, schema, secrets, or deployment settings changed.

---

## 0. Executive decision

MindLoom will use **six primary logical components** and **four cross-cutting responsibilities**. These are architecture boundaries, not ten mandatory processes or services. They may initially live in a modular monolith, with bounded workers only where isolation, native dependencies, long-running work, or concurrency justify them.

The six primary components are:

1. Universal Learning Interface
2. Global Core
3. Subject Engine Registry — 25 topic-independent engines
4. Demand-driven Capability Runtime
5. Domain Verification
6. Teaching Delivery

The four cross-cutting responsibilities are Shared Knowledge, Learner Intelligence, Independent Evaluation, and Governance Control Plane.

The key design rule is separation of authority:

- The interface captures intent; it does not decide domain truth.
- Global Core coordinates; it does not invent capabilities or grant permissions.
- Subject Engines own domain operations; they do not own the learner UI or global authorization.
- Runtime executes bounded operations; it does not decide whether outputs are true.
- Domain Verification assesses evidence; it does not rewrite a result to make it pass.
- Teaching Delivery explains qualified results; it does not silently change their factual meaning.
- Governance authorizes sensitive actions; the AI cannot authorize itself.
- Independent Evaluation supplies release evidence; a component cannot certify itself merely by reporting success.

This is a target contract, not a claim that all boundaries are already enforced in code.

## 1. Evidence and status conventions

Every statement belongs to one of four classes:

- **Observed:** directly supported by inspected source or documentation at the stated baseline.
- **Target contract:** behavior the architecture must enforce after implementation.
- **Gap:** difference between observed behavior and target contract.
- **Decision required:** a question that cannot safely be settled from current evidence alone.

Implementation readiness must remain explicit:

| State | Meaning |
|---|---|
| proposed | Design proposal only |
| declared | Metadata or registration exists |
| executable | A callable implementation exists |
| structurally_tested | Valid, invalid, boundary and failure contract tests pass |
| independently_verified | An appropriate independent oracle/reference passes |
| expert_reviewed | Qualified human review covers the named version and scope |
| production_authorized | Human governance has approved release |
| production_observed | Behavior has been checked in the actual target environment |

No state may be inferred from a higher-level label. Engine registration does not imply executable capability; executable does not imply correct; correctness on a narrow fixture does not imply complete domain expertise.

## 2. System context and trust boundaries

### 2.1 Logical context

    Learner / Educator
            |
            v
    C1 Universal Learning Interface
            |
            v
    C2 Global Core <------> X4 Governance Control Plane
            |
            v
    C3 Subject Engine Registry (25 engines)
            |
            v
    C4 Demand-driven Capability Runtime
            |
            v
    C5 Domain Verification <------ X1 Shared Knowledge
            |
            v
    C6 Teaching Delivery <------ X2 Learner Intelligence
            |
            v
    Learner Interface

    X3 Independent Evaluation assesses all components and release evidence.

This diagram expresses responsibilities and trust relationships. It does not mandate synchronous calls or separate deployment units.

### 2.2 Trust zones

| Zone | Contents | Trust level | Required controls |
|---|---|---|---|
| Z0 — Untrusted input | Learner text, uploads, pasted code, URLs, client subject selection and metadata | Untrusted | Size/type validation, parsing, prompt-injection resistance, no direct authority |
| Z1 — Model proposal | LLM-extracted intent, route, plan and generated response | Untrusted proposal | Schema validation, grounding checks, allowlisted capability resolution and policy recheck |
| Z2 — Application control | Global Core, registry, runtime policy and server validators | Trusted code boundary, not infallible | Least privilege, deterministic validation, bounded execution and audit |
| Z3 — Isolated execution | Native/scientific packages, parsers, simulations and code analysis | Potentially hazardous | Narrow adapters, isolation as required, deadlines and resource/input/output caps |
| Z4 — External evidence/providers | Websites, APIs, TTS/model providers and package registries | Variable and revocable | Provenance, TLS, licensing, freshness, timeout and response validation |
| Z5 — Persistent data | Student records, source passages, audit events and configuration | Sensitive | Authentication, RLS/tenant isolation, server-only secrets and retention/deletion controls |
| Z6 — Release authority | Human-approved repository and release workflow | Privileged | Explicit human authorization, preflight, review and rollback |

A model-generated instruction, JSON field, reviewer name or client-supplied role never enters a trusted zone merely because it is well-formed.

### 2.3 Non-delegable trust rules

1. A client cannot choose an arbitrary module, package, import path, filesystem path, shell command, URL-fetch policy or handler.
2. A planner can propose only capabilities visible in the trusted manifest snapshot; the executor resolves them again immediately before execution.
3. Capability input is untrusted even when extracted by a model or generated by another engine.
4. A subject engine cannot approve its own source material, elevate a reviewer or change global permissions.
5. Verification cannot be upgraded by changing a string or setting a boolean in model output.
6. A learner model cannot silently create durable profiles for guest learners.
7. An AI-generated patch, test result, benchmark report or deployment message is not human release authorization.
8. Source integrity, lexical overlap or citation presence is not proof that a claim is true.

## 3. Global contract envelopes

The architecture should converge on typed internal envelopes. These are target shapes, not claims that the repository currently uses these exact schemas.

### 3.1 Request envelope

| Field | Type/rule | Purpose |
|---|---|---|
| request_id | Server-generated opaque identifier | Trace one learner request |
| session_id | Optional authorized session reference | Link only when persistence is permitted |
| actor | Server-resolved identity or guest state | Never trust client role claims |
| input | Typed text or multimodal reference | Original user content |
| intent | Model/system proposal with provenance | Interpret the task |
| subject | Canonical registry ID plus selection provenance | Domain context |
| constraints | Validated language, level, accessibility and device hints | Task constraints |
| consent | Server-verifiable action-scoped state | Control persistence/external actions |
| deadline | Server-enforced absolute deadline | Bound total work |
| policy_context | Server-generated policy snapshot/reference | Authorization decisions |
| trace_context | Correlation identifiers | Observability |

The original input remains immutable evidence for the request lifetime. Inferred intent must not overwrite it.

### 3.2 Capability execution envelope

| Field | Rule |
|---|---|
| capability_ref | Canonical subject/shared scope, ID and version |
| manifest_hash | Exact manifest snapshot used to plan |
| input | Typed, size-bounded payload |
| input_provenance | User text span, uploaded source, trusted upstream result or explicit assumption |
| authorization | Server-generated decision, scope, actor and expiry |
| budget | Remaining deadline, calls, CPU/memory/output and provider budget |
| idempotency_key | Required only for operations that can safely be retried/deduplicated |
| trace_id | Correlates execution and evidence |

A model cannot supply or override authorization, budget ceilings, actor identity or manifest hash. The server constructs these fields.

### 3.3 Result envelope

Every result should distinguish:

- status: execution lifecycle state;
- value: typed domain output;
- errors: stable machine-readable codes and safe user-facing messages;
- assumptions: explicit assumptions used;
- limitations: unsupported scope and caveats;
- provenance: input and source lineage;
- verification: separate evidence records, not a single boolean;
- runtime: implementation/version and measured resource facts;
- trace_id: diagnostic correlation.

Successful execution is not a truth assertion. Partial results must be marked partial and must not be silently merged with failed or missing outputs.

### 3.4 Error taxonomy

Use stable categories: invalid_input, missing_input, unsupported_subject, capability_unavailable, capability_disabled, manifest_stale, authorization_denied, consent_required, dependency_unavailable, load_failed, execution_failed, deadline_exceeded, resource_limit_exceeded, cancelled, invalid_output, verification_failed, evidence_insufficient, provider_unavailable, partial_result and internal_error.

Learner-facing errors must be safe and actionable. Stack traces, secrets, internal paths, tokens and sensitive payloads belong only in protected diagnostics, if retained at all.

## 4. Primary component contracts

# C1 — Universal Learning Interface

### Mission

Provide the learner-facing entry point and presentation surface for questions, explanations, lesson steps, board writing, narration, captions, optional practice, feedback, accessibility and session navigation.

The interface accurately presents system state. It does not decide domain truth, user roles or action authorization.

### Owns

- Capturing learner questions and explicit follow-up/stuck-point references.
- Capturing explicit subject selection while preserving the difference between user-selected and model-detected subject.
- Displaying clarification requests, progress, partial completion, errors and limitations.
- Rendering typed board operations and lesson segments in stable order.
- User-controlled play, pause, resume, stop, restart, captions, speed and accessibility controls.
- Capturing optional learner feedback, practice attempts and explicit consent actions.
- Showing generated/source-supported/independently-checked/reviewed states only from server-supplied evidence.
- Preserving the association between a follow-up and the exact lesson step or segment identified.

### Does not own

Authentication truth, authorization, tenant ownership, admin roles, subject routing, domain computation, correctness verification, persistent learner updates without server authorization, source approval, release approval, provider credentials, tool execution or invented word timestamps.

### Inputs and outputs

Inputs: learner text/media references, trusted session or guest context, server result envelopes, lesson delivery objects with stable IDs, and user-controlled accessibility preferences.

Outputs: original request, explicit subject selection and provenance, action-specific consent/refusal, optional practice/feedback linked to a step ID, and presentation commands. The browser must not send direct executable handler names.

### Invariants

1. Never mutate the original question when adding inferred context.
2. Distinguish pending from completed operations.
3. Voice failure must not erase written lesson content.
4. Board, narration, caption and follow-up share stable step/segment identity.
5. Claim only the synchronization precision supported by actual timing metadata.
6. Learners can request a different explanation without being forced into a quiz.
7. Non-participation in optional practice is not evidence of low mastery.
8. Unsupported/degraded behavior is exposed accessibly.
9. No browser field confers privileged identity or policy rights.

### Failure behavior

| Failure | Required behavior |
|---|---|
| API unavailable | Preserve unsent text only under explicit privacy policy; show retry state and suppress duplicate submission |
| Streaming interrupted | Mark response incomplete; never present partial content as final |
| Voice unavailable | Keep board/text; disclose failure and offer a supported fallback |
| Word timing unavailable | Use segment timing or unsynchronized narration; never fabricate word timing |
| Board renderer rejects operation | Keep safe text fallback and record rendering failure |
| Session expires | Request re-authentication; do not silently switch account or guest persistence |
| Ambiguous stuck-point | Ask one concise question only if the target step cannot be resolved |
| Duplicate click/retry | Use idempotency or safe duplicate suppression |

### Security, privacy and observability

Treat client values as untrusted. Browser code receives public/publishable configuration only. Do not send complete learner records when a minimal projection is enough. Guest learning must not create a durable profile. Consent names the action and scope. Log correlation IDs, render errors, audio fallback and safe interaction metrics; avoid raw learner text/audio by default.

### Repository evidence and gaps

**Observed:** Next.js 15/React 19 application and teaching workspace exist; api/index.py defines bounded request models and guest/authenticated flows. Lesson-player and voice documentation describes controls and mapping helpers.

**Observed limitation:** existing tests distinguish mapping/controller behavior from actual pronunciation, cross-browser timing and human-rated voice quality.

**Gap:** a canonical typed board/narration segment model with stable IDs and timing provenance must be finalized in the Teaching Delivery batch.

# C2 — Global Core

### Mission

Coordinate the learning request: interpret the task, establish canonical subject, discover eligible capabilities, create a bounded plan, request authorization, delegate execution, collect verification evidence, select teaching strategy and return a coherent outcome.

Global Core is coordinator, not universal domain oracle or unrestricted agent.

### Owns

Request lifecycle/correlation; canonical subject resolution; planning state and bounded replanning; capability selection from the authoritative manifest; manifest snapshot/hash binding; coordination of policy/runtime/verification/teaching; stop conditions, partial-result semantics and recovery; explicit separation of shared and subject-owned capabilities.

### Does not own

Domain algorithms belonging to Subject Engines, duplicated routing schemas, arbitrary package installation, model-requested dynamic imports, authentication/privileged role assignment, self-approval, or correctness evidence merely because it invoked a tool.

### Inputs and outputs

Inputs: validated request envelope, canonical registry snapshot, manifest/hash, policy context, permitted learner-state projection, server deadline and budgets.

Outputs: validated plan with dependencies/risk/cost/stop conditions; authorization requests; execution requests; verification requests with original inputs and versions; teaching package with evidence and limitations; structured trace and stop reason.

### Invariants

1. Planner proposes; executor/policy decides. A plan does not authorize execution.
2. Every action resolves to an existing enabled capability.
3. Plan subject and capability ownership must match.
4. Manifest version/hash is rechecked before execution.
5. Every plan has maximum steps, planning iterations, deadline, tool calls and resource budget.
6. Replanning is triggered by new evidence or classified failure, not unlimited self-reflection.
7. Original question and inferred-field provenance remain traceable.
8. Never invent missing scientific, financial, legal, health or engineering values.
9. Unknown capability means unavailable/build-required, never model-generated tool creation.
10. Partial success must not conceal failed actions.

### Failure behavior

Ambiguous route: one discriminating clarification or safe conceptual path. Stale manifest: invalidate and bounded re-plan. Disabled capability: block. Tool failure: retry only when transient, idempotent, authorized and within budget. Conflicting results: preserve disagreement and seek independent evidence/review. Exhausted budget: stop with explicit partial result. Weak verification: qualify or withhold high-risk output. Provider outage: use only an approved compatible fallback.

### Repository evidence and gaps

**Observed:** global_core.py registers 25 subject factories and lazily caches executed instances. General/science are separately identified as shared Global AI contexts. TaskPlanner binds a plan to capability catalogue hash. ExecutionOrchestrator checks that hash, validates planned actions against route, executes selected shared and subject tools, and applies output validation.

**Observed gaps:**
- question_router.py maintains a manual _ENGINE_CONTRACTS map while capability_catalog.py separately aggregates runtime declarations; they can drift.
- The catalogue reports declarations_only, untyped fields, unmeasured resource profiles and unenforced timeout policy.
- GlobalCore.capability_manifest() constructs an engine to read its manifest even though it does not cache that instance; construction cost/side effects remain possible.
- GlobalCore.route() calls the subject engine directly and relies on engine-level validation; the direct route boundary must align with orchestration authorization/schema/budget/verification.
- Planner/orchestrator have action-shape and manifest-hash checks, but the inspected files do not establish complete aggregate CPU/memory/deadline/cancellation enforcement.
- The visible candidate execution path is narrower than the full autonomous lifecycle. The Global AI lesson-generation path and subject-tool path need explicit separation in Batch 2.

These are source observations at the inspected commit, not claims about current production deployment.

### Additional API lifecycle evidence

The inspected `api/index.py` lesson path clarifies how the pieces are composed:

1. `_create_lesson()` asks `QuestionRouter` to interpret the original question.
2. An explicit non-general UI subject selection overrides automatic subject detection. For a registered subject it sets `domain_query` with the original question as the query payload.
3. `TaskPlanner` creates a manifest-bound plan; `ExecutionOrchestrator` validates and executes the declared subject/shared capability actions.
4. If no matching capability exists, the API changes the execution context to `handled_by_global_ai_engine`.
5. The API then separately calls `ai.generate_lesson()`, passing the question and formatted engine execution context.
6. A durable learning session and activity event are written only when a validated user token and user object are present; guest lesson generation does not enter this persistence branch.

This establishes a two-part response path—capability execution/context followed by AI lesson generation—not a single verified-answer pipeline. The inspected `_create_lesson()` flow does not call the separately named `EvidenceVerifier` before accepting the generated lesson. Output validation in the orchestrator is therefore not equivalent to independent verification of every lesson claim.

The same API file has meaningful existing controls that must be preserved during future architecture changes:
- Guest requests without an Authorization header are allowed; a supplied invalid token is rejected rather than silently downgraded to guest.
- Authenticated requests are rate-limited by user identity; guests are bucketed using client IP handling.
- The rate-limit counter is delegated to a Supabase RPC so counters can be shared across serverless instances.
- Supabase service-role credentials are used only in server-side service operations; public/publishable credentials are used for user-scoped requests.
- Rate-limit infrastructure failure is handled as an unavailable service rather than silently allowing unbounded requests.

These observations are from source code only. They do not prove the current deployed environment has matching variables, RPC migrations, policies, or runtime behavior. Any future Global Core refactor must preserve guest access, invalid-token rejection, user-scoped persistence, server-side service-role isolation and shared rate limiting unless a separately reviewed decision changes them.

# C3 — Subject Engine Registry: 25 topic-independent engines

### Mission

Provide a stable collection of 25 domain adapters. Each exposes reusable subject operations and domain constraints. Engines may compose with other engines through explicit capability contracts.

A Subject Engine is not a topic catalogue, lesson template or autonomous agent with independent authority.

### Canonical subject IDs

1. mathematics
2. physics
3. chemistry
4. biology
5. statistics
6. geography
7. history
8. economics
9. ict
10. english
11. bangla
12. astronomy
13. electronics
14. music
15. computer_science
16. business_management
17. accounting_finance
18. psychology
19. sociology_anthropology
20. political_science
21. philosophy_ethics
22. law
23. engineering
24. health_sports_science
25. arts_design

Aliases may be accepted at the input boundary, but internal records, traces, policy decisions and persisted references use canonical IDs.

### Owns

Subject-specific capability declarations and implementations; domain input semantics, units, preconditions and limitations; narrow adapters over optional specialist libraries; subject interpretation constraints; dependency and verification requirements; evidence for the scope in which a handler is valid.

### Does not own

Topics/chapters/curriculum lists; global planning, authentication, UI or release approval; private duplicates of genuinely shared capabilities; automatic dependency installation; model-generated code execution; global source approval or learner profile state; professional conclusions beyond validated scope.

### Capability contract

Every capability must eventually declare:

| Field | Requirement |
|---|---|
| Subject ownership | One canonical owner or explicit shared scope |
| ID/version | Stable normalized identifier and compatible version |
| Purpose/scope | Operation and non-goals |
| Input schema | Types, required/optional fields, units, bounds, enums and nested constraints |
| Output schema | Types, units, nullability, error shape and output-size limit |
| Preconditions | Mathematical/domain assumptions |
| Risk | Low/medium/high/critical with rationale and controls |
| Dependency/runtime | Exact adapter entry point, package/API version, platform, licence and lazy-load group |
| Resource profile | Measured cold/warm latency, CPU, memory, input/output limits and concurrency |
| Execution policy | Timeout, cancellation, retry/idempotency and sandbox requirements |
| Verification | Independent oracle/reference, properties, source/expert requirements |
| Limitations | Unsupported inputs, assumptions, uncertainty and professional boundary |
| Provenance | Implementation version, data/source version and evidence references |

A package declaration is not an executable capability. Import success is not adapter correctness. A successful fixture is not full domain coverage.

### Cross-subject composition

- Represent cross-disciplinary work as a plan with explicit capabilities from multiple canonical engines.
- Each action retains owner, version, input provenance, output schema and verification state.
- Dependencies are typed; downstream actions receive only required fields.
- No engine receives the entire learner profile or all upstream outputs by default.
- Intermediate values are not verified merely because an upstream handler returned successfully.
- Preserve conflicting assumptions and results.
- Register shared algorithms once where semantics are identical; domain wrappers may enforce units/assumptions without duplicating the algorithm.
- Reject cycles unless a separately designed iterative solver defines convergence, iteration limits and termination evidence.
- Bound fan-out, depth, action count, time and resources.

### Repository evidence and gaps

**Observed:** global_core.py maps 25 canonical IDs to lazy factories. DemandDrivenSubjectEngine declares and lazy-loads handlers, checks required-field presence and returns build_required for unknown capabilities. SourceGroundedSubjectEngine supplies shared source-passage operations.

**Gap:** current CapabilitySpec contains ID, description, loader, required field names and version only. It lacks complete typed schemas, risk, dependency, resource, permission and verification metadata. Shared EngineRegistry is separate from subject declarations. The router contains a duplicate contract map. Reconcile these; do not create another competing catalogue.

# C4 — Demand-driven Capability Runtime

### Mission

Execute the smallest safe set of approved capabilities that meets task correctness and teaching requirements while loading optional dependencies only when needed.

Runtime is an execution boundary, not merely a lazy-import helper.

### Owns

Capability resolution from trusted manifest; input/output schema validation; dependency/platform readiness; lazy loading and bounded initialization; runtime target selection only where supported by evidence; deadlines, cancellation, resource ceilings, concurrency/output limits; retry/idempotency; result normalization and telemetry; isolation for native packages, untrusted parsing and code operations.

### Does not own

Truth decisions; package installation at model request; capability selection without validated plan/policy; permission expansion; blind retry of side effects; operational readiness claims based only on requirements or find_spec.

### Runtime selection rules

1. Select only after capability, schema, preconditions, permission and evidence requirements are known.
2. Prefer the lightest suitable path satisfying correctness, privacy, safety and compatibility.
3. Do not initialize GPU/WASM/workers for work a small safe browser-native operation can perform.
4. Do not move heavy native/scientific computation into browsers without measured size, compatibility, security and device evidence.
5. Optional packages remain capability-specific and lazy.
6. Use only declared fallbacks with compatible semantics and evidence class.
7. Never silently weaken verification to meet latency.
8. Estimates are not measurements; record benchmark conditions and sample size.

### Resource contract

Every invocation is bounded by applicable request, user, capability, deployment and provider limits:

- absolute deadline and per-capability timeout;
- planner steps and tool calls;
- input bytes, item count, recursion depth and output bytes;
- CPU and wall-clock time;
- memory where enforceable;
- concurrent tasks per user/capability/worker/deployment;
- provider request/token/cost budget;
- queue wait and job lifetime;
- retries/backoff;
- cancellation propagation.

The effective budget is the minimum applicable ceiling. A child task cannot increase its parent's remaining budget.

### Retry and idempotency

Validation errors, unsupported inputs, permission denial and deterministic failures are not transient. Retry only when the failure is transient, operation is retry-safe, authorization remains valid and deadline/budget permit. External writes, notifications, payments, publishing, scheduling and profile mutations require idempotency plus explicit consent. Repeated deterministic failures trigger bounded fallback or disable/circuit-breaker policy, not infinite loops. Cancellation is a distinct terminal outcome.

### Repository evidence and gaps

**Observed:** subject handlers use lazy loaders. Optional dependency readiness is documented as discoverability, not proof of adapter functionality. The capability catalogue says resource profiles are unmeasured and timeout policy is not enforced.

**Gap:** lazy loading alone does not satisfy schema, budget, cancellation, isolation and retry enforcement. Runtime must be the single enforcement point.

# C5 — Domain Verification

### Mission

Assess whether a result is supported by evidence appropriate to its domain, assumptions, risk and declared scope. Return evidence and limitations separately from the raw result.

Verification is not a universal AI fact-checker. The method must match the claim.

### Owns

Capability/version-specific verification policy; independent references for deterministic operations; domain-valid invariant/metamorphic checks; units/dimensions/conservation/range checks; claim-to-source provenance and freshness; expert-review requirements; evidence records, uncertainty and scope limitations; display/review decisions.

### Does not own

Mutating results to make them pass; treating self-critique or same-function recomputation as independent; treating lexical overlap/hash integrity as truth; treating citations as proof; declaring professional conclusions outside scope; collapsing all evidence into one boolean.

### Evidence dimensions

Represent each as passed, failed, not_run, not_applicable or inconclusive, with method/version/scope:

1. schema_validated
2. deterministic_oracle_passed
3. metamorphic_checks_passed
4. unit_and_domain_invariants_passed
5. source_integrity_checked
6. claim_source_support_assessed
7. human_reviewed
8. learner_outcome_evaluated

These are not interchangeable. A math oracle does not assess pedagogy; learner satisfaction does not prove factual correctness; source integrity does not prove claim truth.

### Risk-aware policy

- Low-risk deterministic formatting/transform: strict schema and deterministic behavior may suffice.
- Deterministic scientific/math operation: independent oracle/reference and boundary/property tests required for verified status.
- History/social science/language explanation: traceable sources, date/context/jurisdiction where relevant, claim-level support and expert review for disputed/high-impact claims.
- Legal/health/psychology/finance: scope restriction, jurisdiction/population/time context, explicit professional boundary and qualified review where consequential.
- Engineering/safety calculations: assumptions, units, safety factors, standards/edition and qualified engineering review; never certify a design from a toy formula.
- Generative pedagogy: factual review separate from pedagogical review; learner outcomes require suitable evaluation design.

### Result policy

A result may be shown as qualified/unverified, shown with source support and caveats, shown after independent deterministic verification, held for human review, or blocked for insufficient evidence/high risk. Absence of evidence must never be represented as success.

### Repository evidence and gaps

**Observed:** EngineOutputValidator performs structural checks and selected deterministic recomputations; its module documentation says most domain outputs are not independently proven. EvidenceVerifier checks allowlisted URL host, content hash, age and lexical overlap, and explicitly warns these checks do not prove truth.

**Gap:** verification policy must be capability-specific and sourced from the canonical manifest. Existing checks must not be generalized beyond exact capabilities and assumptions. Oracle identity/version and evidence provenance need stable representation.

# C6 — Teaching Delivery

### Mission

Transform domain results and evidence into an understandable progressive learning experience: board operations, narration, captions, examples, optional practice and follow-up.

Teaching Delivery is a pedagogical/presentation compiler. It preserves the meaning and evidence state of the source result.

### Owns

Step sequencing; separate board content and spoken explanation; stable lesson/step/segment IDs; pedagogical strategy based on task and permitted learner evidence; typed visual operations; narration segments and actual timing; optional practice/hints/attempt capture/targeted reteaching; accessibility and degraded modes.

### Does not own

Changing verified results; inventing evidence/citations/timestamps/pronunciation quality; forcing quizzes or storing mastery from exposure; diagnosing misconception from one wrong answer; persisting learner profiles without authorization; forcing every subject into one teaching template.

### Teaching package contract

A lesson package should contain lesson_id, request_id, canonical subject/language, evidence_state and source-result references, ordered steps with stable step_id, distinct board_operations and narration_segments, optional timing with source/provider/alignment method/precision class, optional examples/hints/practice/transfer prompts, accessibility alternatives/fallbacks, and limitations.

Board text need not duplicate narration. The board contains concise useful writing; narration explains why each step matters. Both reference the same step/segment identity.

### Pedagogical invariants

1. Explain why a step matters, not only what operation occurs.
2. Present prerequisites before relying on them.
3. Use analogies that preserve domain accuracy.
4. Fade scaffolding based on repeated evidence, not one correct response.
5. Self-explanation and practice remain optional unless the task explicitly requires assessment.
6. A specific stuck-point triggers a different explanation, not an unchanged replay.
7. Separate content exposure, practice attempt, demonstrated mastery, delayed retention and transfer.
8. Preserve learner agency at consequential checkpoints.
9. Use domain-appropriate teaching forms: proof, experiment, source comparison, language production, musical listening and design critique.

### Voice and timing invariants

Exact word synchronization requires actual word-level alignment. If only sentence/segment timing exists, label that precision. Browser speech boundary events are not universal guarantees. Bengali and code-mixed speech require normalization and native-speaker evaluation. Mathematical notation requires controlled verbalization. A fallback discloses reduced voice/timing quality. Audio failure cannot remove or rewrite board content.

### Repository evidence and gaps

**Observed:** lesson pipeline, voice engine and lesson player exist. Existing docs state tests of mapping/controller behavior do not prove real pronunciation, browser timing, voice availability or native-speaker quality.

**Gap:** one canonical board/narration/timing contract must be confirmed across backend and frontend in Batch 8.

## 5. Cross-cutting responsibility contracts

# X1 — Shared Knowledge

### Mission and ownership

Manage traceable sources used across engines: ingestion, parsing provenance, source identity/version, retrieval permissions, freshness, licensing and source lifecycle.

Storing a source does not make it true. Retrieval does not equal verification. Uploaded content is not auto-approved.

### Required controls

- Stable source ID, type, title, locator, publisher/author where available, edition/version, publication/retrieval date, content hash, licence/usage state and provenance.
- Extracted passages retain source and page/section linkage.
- Uploaded content is pending review/untrusted until an authorized workflow approves it.
- Review requires authenticated, subject-scoped authorization and auditable decision; reviewer text is not identity.
- Prompt injection inside documents is data, never instruction.
- Retrieval returns lineage, relevance method and freshness.
- Access is tenant/subject scoped where applicable.
- Deletion, correction, supersession and revocation are explicit lifecycle events.
- Distinguish integrity, credibility, claim support and factual truth.

**Observed:** SourceGroundedSubjectEngine stores passages in an in-memory per-engine dictionary and uses reviewer-authorizer callback with default-deny. Existing docs say the public API does not currently provide authenticated approval workflow. This does not establish durable cross-instance knowledge storage or production review.

### Source-rights contract (Batch 98 proposal)

Source rights are separate from:
- user/tenant authorization (who may access an item inside MindLoom);
- factual verification (whether a claim is true or supported);
- provenance (where a claim came from).

For every third-party or user-supplied source, X1 must retain an operation-specific rights state:
- source/work/edition identity and exact file hash;
- asserted and confirmed rightsholder;
- licence or legal-basis evidence and document digest;
- permitted/prohibited operations (OCR, extraction, temporary processing, storage, indexing, embeddings, retrieval, prompt/provider transmission, quotation/display, translation/adaptation, audio/accessibility, training/fine-tuning);
- vendors/subprocessors, territory, term, retention, deletion and attribution constraints;
- legal reviewer/approval reference and revocation state.

Default rights state is UNKNOWN. UNKNOWN/EXPIRED/WITHDRAWN blocks the affected source operation. A user upload or free PDF download does not establish permission to place the source in a shared corpus or train a model on it. NOT_APPLICABLE requires a written rationale and authorized reviewer.

The Governance Control Plane owns policy and approval; X1 owns source/rights metadata and operation-level enforcement hooks. Do not create a new top-level component or a second knowledge registry. See docs 95–100 and proposed gate G20 in doc 16.

# X2 — Learner Intelligence

### Mission and ownership

Maintain a bounded, interpretable and correctable model of learning state when the learner has an account and data use is authorized.

Keep separate: current demonstrated mastery by skill, retention/forgetting, confidence/calibration, misconception hypotheses, preferences/accessibility settings, and practice history/evidence provenance.

### Invariants

1. No single score represents the learner.
2. Misconceptions are hypotheses; one wrong answer is insufficient.
3. Every update records evidence, timestamp, model/version, uncertainty and reason.
4. Learners can correct relevant assumptions/preferences.
5. Guest learning remains possible without durable profile.
6. Reading a lesson is not mastery evidence.
7. Practice, assessment, delayed retention and transfer are distinct.
8. Sensitive attributes are not used for personalization absent a lawful, necessary and governed basis; default is minimization.
9. Model output cannot silently mutate stored mastery/recommendations.
10. Scheduling/reminders are side effects requiring explicit user action.

**Observed:** repository docs describe Supabase RLS and student session/progress structures. This does not prove all learner algorithms or learning outcomes are validated. Inspect those in the learner-intelligence batch.

# X3 — Independent Evaluation

### Mission and ownership

Establish whether capabilities, teaching experiences and the system meet declared acceptance criteria. Own evaluation design, data governance, independent oracles, expert-review records, learner-outcome studies, reliability/security tests and release evidence.

### Independence rules

- Implementation under test cannot be its only oracle.
- Expected values cannot be generated by the same function being tested.
- Model self-grading is advisory, not independent.
- Split by learner where leakage is possible.
- Expert review records qualification, scope, version and conflicts.
- Learner-outcome studies require consent, suitable baseline/comparison, uncertainty and retention/transfer measures.
- Reports include sample size, exclusions, failures, model/provider/version and environment.
- Passing unit tests do not establish truth, learning gain, production scale or voice quality.

# X4 — Governance Control Plane

### Mission and ownership

Govern identity, permissions, consent, risk policy, source approval, audit, data lifecycle, operational kill switches and release authorization. This is a server-side authority boundary, not an LLM prompt.

### Permission decision inputs

Every sensitive action checks authenticated actor or guest state, tenant/user ownership, action/resource scope, subject/document/capability scope, purpose/consent, risk, policy version, expiry/revocation and audit requirements.

Use deny-by-default for privileged operations. Check at point of use, not only when UI renders a button or plan is created.

### Human-only or explicitly governed actions

AI may propose/explain/prepare, but cannot independently grant privileges, approve passages under a human identity, alter production security policy, migrate/delete production data, merge protected production branches, deploy/promote a release, approve its own release evidence, or perform external side effects without explicit authorization.

### Audit requirements

Record actor, action, resource, scope, decision, policy version, time, outcome and correlation ID. Do not log secrets or full sensitive content unnecessarily. Ordinary users cannot modify audit records.

## 6. Component interaction contracts

| Producer | Consumer | Contract |
|---|---|---|
| C1 Interface | C2 Global Core | Original request, explicit selections, consent and client hints; client values remain untrusted |
| C2 Global Core | C3 Registry | Canonical subject and capability discovery bound to manifest version |
| C3 Registry | C4 Runtime | Capability spec, narrow handler, schemas, dependencies, risk and verification requirements |
| C2 Global Core | X4 Governance | Action-specific authorization request; no model-supplied role |
| X4 Governance | C2/C4/C3 | Server-generated allow/deny/conditions with scope and expiry |
| C2 Global Core | C4 Runtime | Authorized execution envelope, input provenance and remaining budget |
| C4 Runtime | C5 Domain Verification | Typed result, original input, implementation/version, runtime and provenance |
| X1 Shared Knowledge | C5 Verification | Source metadata, content identity, claim/passage lineage, freshness and licence |
| C5 Verification | C2/C6 | Evidence dimensions, uncertainty, limitations and display/review decision |
| X2 Learner Intelligence | C2/C6 | Minimal authorized learner-state projection with provenance and uncertainty |
| C2 Global Core | C6 Teaching Delivery | Qualified result, evidence state, pedagogical intent and learner constraints |
| C6 Teaching Delivery | C1 Interface | Ordered board/narration package and fallback/timing semantics |
| C1 Interface | X2 Learner Intelligence | Explicit attempt/feedback event with consent and step/skill provenance |
| X3 Independent Evaluation | All components | Test/evaluation evidence and scoped readiness assessment |
| X4 Governance | All components | Identity, permission, policy, consent, retention and release controls |

No component bypasses these contracts through client-controlled function names or unvalidated internal dispatch.

## 7. State ownership and persistence

| State | Authoritative owner | Persistence rule |
|---|---|---|
| Original request/run context | C2 request lifecycle | Ephemeral by default; retention policy applies |
| UI playback/accessibility preference | C1/user settings | Persist only as user preference with controls |
| Capability declarations/versions | C3 registry and approved manifest source | Versioned, deterministic and auditable |
| Runtime-loaded handler cache | C4 runtime | Process-local cache; never readiness source of truth |
| Execution result | C2 run record/result contract | Persist only when required and authorized |
| Verification evidence | C5 + X3 | Versioned and traceable to exact result/capability |
| Source passages/review state | X1 | Governed, subject-scoped lifecycle |
| Learner mastery/retention hypotheses | X2 | Authorized durable profile only; guest remains ephemeral |
| Consent/authorization decisions | X4 | Auditable, scope-bound and revocable |
| Operational traces/metrics | X3/observability | Data-minimized, access-controlled and retention-limited |
| Release approval | Human governance/repository workflow | Immutable or tamper-evident approval record |

A cache is not authoritative. A manifest hash proves snapshot identity, not declaration correctness. A database row does not prove consent or accuracy.

## 8. System-wide invariants

1. Canonical identity: internal subject/capability IDs are normalized and versioned.
2. Traceability: every execution links request, route, plan, manifest, capability version, inputs and result.
3. Provenance: inferred values and assumptions differ from explicit learner inputs.
4. Least privilege: each component receives only required data/permissions.
5. Fail closed: unknown, disabled, stale, unauthorized or unsafe capabilities cannot execute.
6. Budget monotonicity: downstream work cannot increase time, cost, calls or resource ceilings.
7. No hidden side effects: durable writes/external actions require policy and consent.
8. No false verification: evidence labels describe only checks actually performed.
9. No false completion: partial execution/teaching is visible as partial.
10. No unbounded autonomy: plans, loops, retries, calls and fan-out are bounded.
11. No model authority escalation: generated content cannot change trusted policy.
12. No engine-topic coupling: new topics do not require new engine identities.
13. No duplicated shared semantics without documented reason.
14. No unsupported fallback: fallback preserves semantics or discloses loss.
15. No silent learner diagnosis: inferences remain uncertain and correctable.
16. No self-release: independent evidence and human release approval remain separate.

## 9. Failure and recovery contract

| Failure | Detection | Recovery | Must not do |
|---|---|---|---|
| Invalid/missing input | Typed schema/precondition | Ask essential clarification or explain unsupported input | Invent values |
| Unknown subject/capability | Registry/manifest lookup | Safe conceptual route or build-required | Guess similar tool |
| Stale manifest | Hash/version mismatch | Discard plan and bounded re-plan | Execute stale action |
| Authorization denied | Governance decision | Stop and explain safe alternative | Retry under another identity |
| Dependency unavailable | Runtime loader/readiness | Approved compatible fallback or clear failure | Install dynamically |
| Timeout/resource exhaustion | Runtime monitor | Cancel, preserve safe partial result, report limit | Continue unapproved background work |
| Handler exception | Error classification | Bounded retry only if transient/idempotent | Leak traceback or retry forever |
| Malformed output | Output schema | Reject; bounded regeneration only if policy permits | Display as valid |
| Oracle disagreement | Independent verification | Preserve disagreement and seek stronger evidence/review | Choose model-preferred answer |
| Stale/contradictory source | Provenance/freshness | Surface dates/conflict; retrieve newer authority if allowed | Hide contradiction |
| Provider outage | Provider error class | Approved fallback with disclosed differences | Claim equivalent quality |
| Partial multi-engine result | Action graph status | Return partial result and failed branches | Present plan as complete |
| Cancellation | User/deadline token | Stop and clean up | Persist unrequested work |
| Store unavailable | Transaction/health result | Fail safely or keep ephemeral guest state | Claim persistence succeeded |
| UI/audio failure | Client runtime event | Accessible text/segment fallback | Delete valid source lesson |

Recovery is bounded. Failure does not authorize invented tools, broader permissions or unreviewed code changes.

## 10. Observability contract

Each request should trace: accepted request/actor class; subject selection/provenance; route proposal and validation; manifest hash/planner iterations; policy decisions/consent; capability resolution/load/runtime; duration/resource use/timeout/cancel/retry; output validation/evidence; teaching compilation/board/audio; delivery/fallback/feedback; final completion/partial/failure and stop reason.

Privacy-safe telemetry:
- Prefer IDs, counts, durations, sizes and status codes over raw learner content.
- Redact tokens, secrets, uploaded document bodies and personal identifiers.
- Separate research/evaluation data from operational telemetry.
- Apply retention and access controls.
- Mark unavailable metrics as unavailable; never fabricate measurements.
- Correlate by opaque trace IDs, not personal data.

## 11. Security and abuse cases

Later implementation/security batches must test:

1. Prompt injection in learner questions, retrieved pages, uploaded documents and code comments.
2. Forged subject/capability IDs, aliases and manifest hashes.
3. Client attempts to set reviewer/admin roles or consent flags.
4. Cross-user/session/tenant access and IDOR.
5. Deeply nested JSON, huge arrays, oversized text and parser/decompression bombs.
6. Resource exhaustion via symbolic, scientific or graph requests.
7. Dependency confusion, import side effects and native library load failures.
8. SSRF and unsafe URL/document ingestion.
9. Secret leakage through exceptions, traces, browser bundles and build artifacts.
10. Repeated provider retries, queue flooding and concurrent duplicate actions.
11. Stale authorization and time-of-check/time-of-use races.
12. Poisoned/misleading passages and false reviewer attribution.
13. Output injection into HTML/Markdown/diagram/code renderers.
14. Unauthorized learner profile mutation or retention beyond consent.
15. AI-generated code attempting to modify policy, tests, release gates or audit records.

These are threat-model requirements, not claims that all are currently tested.

## 12. Architectural gap and conflict register

| ID | Finding | Evidence | Required resolution |
|---|---|---|---|
| G-01 | Capability contract incomplete | CapabilitySpec has required field names, not full typed schemas/risk/budget/evidence | Define canonical manifest and derive consumers from it |
| G-02 | Duplicate routing contract | question_router.py has _ENGINE_CONTRACTS; capability_catalog.py reads engine declarations separately | Remove duplicate source only after compatibility tests/migration plan |
| G-03 | Shared and subject registries separate | EngineRegistry lists callable shared tools; subject engines use base declarations | Define one discovery contract with explicit ownership |
| G-04 | Resource controls incompletely represented/enforced | Catalogue says timeout not enforced and resource profile unmeasured | Measured budgets and runtime enforcement in Batch 4 |
| G-05 | Manifest inspection constructs engine | GlobalCore.capability_manifest() calls subject factory | Measure cost/side effects; use side-effect-free metadata if justified |
| G-06 | Direct route may differ from orchestrated path | GlobalCore.route() invokes engine directly | Decide supported entry points; use one policy boundary |
| G-07 | Verification varies by capability | OutputValidator covers selected deterministic cases; EvidenceVerifier checks integrity/overlap | Capability-specific evidence policies and oracle inventory |
| G-08 | Source review not fully wired to authenticated public API | Source engine defaults deny; docs say public approval workflow absent | Identity-bound subject/document review and immutable audit |
| G-09 | Architecture vocabulary conflicts | Existing docs use six layers/planes; this plan uses six primary components plus four cross-cutting responsibilities | Reconcile vocabulary without adding layers |
| G-10 | Global AI and Subject Engine paths need separation | GlobalCore has general/science contexts; API has shared AI lesson generation and subject execution tooling | Trace actual paths in Batch 2 |
| G-11 | Teaching timing evidence uneven | Existing docs distinguish mapping tests from real timing/pronunciation | Define timing provenance and degraded modes in Batch 8 |
| G-12 | Production state not proven by source inspection | Repository source inspected, not live deployment | Separate authorized production audit |
| G-13 | Lesson generation follows capability execution without an explicit evidence-verification gate in the inspected API flow | `api/index.py::_create_lesson` calls `ExecutionOrchestrator.execute()` then `ai.generate_lesson()`; no EvidenceVerifier call is visible in this path | Define claim/evidence hand-off and capability-specific verification gates in Batch 2/5 |
| G-14 | Request path has existing guest/auth/rate-limit guarantees that could regress during refactor | `api/index.py` guest branch, invalid-token rejection, user/IP buckets and Supabase RPC rate limiter | Preserve and regression-test these contracts before any routing/auth changes |
| G-15 | API execution status may be mistaken for final lesson correctness | Orchestrator validates selected tool outputs; API separately generates lesson text and returns `ok: true` when lesson shape passes minimum-step check | Separate lesson-shape validation, factual verification and learner-facing release state |

## 13. Decision candidates for owner review

These are proposals, not approved decisions:

- ADR candidate 001: one canonical capability manifest generated from subject/shared declarations; no independent router-maintained capability map.
- ADR candidate 002: one governed execution entry point; direct engine methods remain internal or pass through the same policy boundary.
- ADR candidate 003: six primary components plus four cross-cutting responsibilities remain logical boundaries; no mandatory microservice split.
- ADR candidate 004: verification evidence is structured dimensions, not one boolean.
- ADR candidate 005: AI planning is proposal-only; policy authorization and human release approval are separate.
- ADR candidate 006: teaching content uses stable step/segment IDs and truthful timing precision.

Each ADR requires alternatives, consequences, migration impact and approval before becoming binding.

## 14. Batch 1 acceptance criteria

Batch 1 may be APPROVED only when the owner confirms:

- [ ] Six primary components and four cross-cutting responsibilities are the accepted baseline.
- [ ] Responsibilities/non-responsibilities prevent ownership duplication.
- [ ] Input/output, state ownership, permissions and trust boundaries are explicit.
- [ ] Request, execution and result envelopes are acceptable.
- [ ] Failure categories and recovery constraints are explicit.
- [ ] Shared Knowledge, Learner Intelligence, Independent Evaluation and Governance contracts are accepted.
- [ ] Conflict register accurately captures observed repository gaps.
- [ ] The contract does not overstate implementation or production status.
- [ ] Batch 2 can trace the actual Global Core lifecycle using these boundaries.

Approval of this document approves the architecture contract baseline only. It does not approve code changes, migrations, merge, production deployment, or claims that all contracts are implemented.

## 15. Batch record

- Batch: 1 — Architecture Contract Finalization
- Status: DRAFT; ready for owner review
- Repository inspected: main at 718a804fde8716289373b67d6e187ac02f135c3b
- Key source files inspected: global_core.py, capability_catalog.py, engine_registry.py, demand_driven_subject_engine.py, source_grounded_subject_engine.py, question_router.py, task_planner.py, execution_orchestrator.py, output_validator.py, evidence_verifier.py, response_contract.py and api/index.py.
- Related docs inspected: subject-engine architecture, autonomous teaching intelligence contract/blueprint, adaptive capability runtime, subject execution matrix, engine batch status, teaching sequence, shared learning analytics and system failure audit.
- Application code changed: No.
- Tests run: No; documentation-only batch.
- Merge/deployment: Not performed.
- Next batch: Batch 2 — Global Core Execution Architecture, after Batch 1 review/approval.

## 16. Change log

| Version | Change |
|---|---|
| 1.0 | Defined component ownership, trust boundaries, contract envelopes, state ownership, failure/recovery, cross-cutting responsibilities, observed repository gaps and Batch 1 acceptance criteria. |
| 1.1 | Added source-grounded API lifecycle findings: capability execution versus lesson generation, absence of a visible verification gate in that path, and guest/authenticated persistence plus shared rate-limit guarantees to preserve. |


### Supplemental update — Batch 98

The X1 source-rights contract is an extension of the existing licensing/provenance responsibility, not a new architecture component. Legal permission must be checked before the relevant source-processing operation, not only before the final lesson is displayed. Factual correctness and legal permission remain independent.
