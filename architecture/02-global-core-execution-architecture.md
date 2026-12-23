# MindLoom Global Core Execution Architecture

**Document ID:** MINDLOOM-GLOBAL-CORE-EXEC-001  
**Batch:** 2 — Global Core Execution Architecture  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — source-reconciled proposal; not production-approved  
**Parent documents:** 00-architecture-plan.md and 01-architecture-contracts.md  
**Change type:** Documentation only. No application code, tests, database, secrets or deployment settings changed.

---

## 0. Purpose and scope

This document defines the complete target lifecycle from learner request to learner-facing lesson. It reconciles the current QuestionRouter, TaskPlanner, capability catalogue, policy boundary, capability execution, output validation, factual/evidence verification, recovery and lesson generation.

The accepted six-component/four-cross-cutting architecture remains unchanged. This document does not introduce another top-level layer.

**Central rule:** a model may interpret and propose; deterministic application code validates; a trusted policy boundary authorizes; the runtime executes bounded capabilities; independent verification evaluates claims; Teaching Delivery presents with truthful status; governance—not the autonomous agent—authorizes privileged release.

This is architecture research, not proof that all stages currently exist.

### In scope
- Request normalization and subject/intent interpretation.
- Explicit learner subject choice versus automatic inference.
- Capability discovery and manifest binding.
- Plan construction and deterministic revalidation.
- Authorization and consent.
- Typed input validation and bounded execution.
- Output validation and domain verification.
- Multi-capability composition and recovery.
- Final lesson generation, release validation and persistence.
- Observability, idempotency, cancellation and release state.

### Out of scope
- Full implementation of all 25 engines and their oracle suites.
- Final 25-engine integration contract (Batch 3).
- Detailed learner modelling and board/voice synchronization.
- Production load testing or deployment changes.
- Changing the guest/Supabase authentication model.

## 1. Evidence inspected

Repository: boni321th-cyber/MindLoom-user  
Branch: docs/mindloom-architecture-plan

Source files inspected:
- src/engines/question_router.py
- src/engines/task_planner.py
- src/engines/capability_catalog.py
- src/engines/execution_orchestrator.py
- src/engines/engine_registry.py
- src/engines/global_core.py
- src/engines/output_validator.py
- src/engines/evidence_verifier.py
- src/engines/response_contract.py
- api/index.py
- architecture/00-architecture-plan.md
- architecture/01-architecture-contracts.md

These observations describe the inspected branch source, not live Render behavior.

## 2. Current execution lifecycle — observed, not endorsed as final

The inspected POST /api/lesson path is:

1. FastAPI validates the request model, question length and subject/level enums.
2. The endpoint resolves authentication when an Authorization header is supplied; no header follows the guest path.
3. Rate limiting runs before AI calls. Authenticated requests use a user bucket; guests use an IP-derived bucket.
4. _create_lesson() calls QuestionRouter.understand(question).
5. If the learner deliberately selected a non-general subject, the API overrides the inferred subject. For a registered subject it sets domain_query and passes the original question as query.
6. TaskPlanner.plan(route) reads the capability catalogue and creates a plan bound to the catalogue hash.
7. ExecutionOrchestrator.execute(route, plan) revalidates the plan and executes supported shared tools and one selected subject capability.
8. No matching capability is mapped to handled_by_global_ai_engine.
9. AIEngine.generate_lesson() generates the actual lesson from the original question and formatted engine execution context.
10. The API accepts a dictionary with at least three steps.
11. If authenticated, the API attempts to persist the learning session and activity event. Guest generation does not enter this user-persistence branch.

This is a real execution path, but not yet the complete target lifecycle: there is no explicit authorization stage in the inspected orchestrator, execution bounds are incomplete, and the generated lesson is not passed through a visible claim-level independent verification gate in this API flow.

## 3. Current source findings and weaknesses

### 3.1 QuestionRouter

**Observed**
- Rejects empty questions and questions longer than 6,000 characters.
- Requires an available AI client.
- Uses constrained JSON output and instructs the model not to answer the question.
- Allow-lists subject, intent and level.
- Extracts expression/equation/graph candidates only when the text is present in the original question and matches restricted character rules.
- Uses a manually maintained _ENGINE_CONTRACTS map.
- Checks required/optional keys and attempts to ground payload values in original text/numeric tokens.
- Returns the model identity and extracted route fields.

**Weaknesses**
1. Duplicate contract source: _ENGINE_CONTRACTS overlaps with engine manifests/catalogue and can drift.
2. Model controls candidate selection. Grounding is useful but does not prove semantic meaning, unit, sign, reference frame or field association.
3. Numeric token grounding is not semantic grounding. Finding 12 in a question does not prove it is the mass, time, angle or denominator.
4. String substring presence does not prove a valid identifier, formula, jurisdiction or entity.
5. Subject normalization and explicit subject override occur in different layers.
6. Clarification is represented, but calibrated ambiguity and alternative candidate subjects are not.
7. Prompt-injection wording is not a security boundary; deterministic enforcement is still required.
8. The final error path includes bounded exception detail. Public callers should receive stable safe error codes; provider/runtime details belong in protected logs.
9. No explicit end-to-end deadline or request budget is visible in this class.
10. Language/level defaults must be distinguished from detected evidence and user-selected preferences.

**Target:** Router returns an interpretation proposal, never executable authority. Preserve exact original text and source spans; mark fields as user-selected, text-extracted or model-inferred. Return candidate subjects, intent, ambiguity, extracted values, capability proposals and missing fields. Never authorize or execute.

### 3.2 Capability catalogue

**Observed**
- Reads one subject's declarations on demand and separately aggregates callable shared registry entries.
- Creates a manifest hash over schema version, subject, engine version and declarations.
- Explicitly reports declarations_only.
- Field types are not declared; resource profiles are unmeasured; timeout policy is not enforced.
- Manifest lookup constructs an engine instance.
- LRU caching is used.

**Weaknesses**
1. It is a declaration aggregation, not execution readiness.
2. Hash does not necessarily bind code artifact, dependency lock, verification policy, runtime image or external provider version.
3. Constructing engines for metadata can incur cost or side effects.
4. Cache invalidation across long-lived workers and deployments needs a policy.
5. Subject and shared capability names share a list; planner strips the namespace prefix, creating collision risk.
6. A declared capability may have unavailable dependencies or no independent verification.

**Target:** One canonical, immutable, typed, scope-qualified manifest per release, bound to code/schema and verification policy versions. Readiness must distinguish declared, executable, structurally tested, independently verified and production-authorized.

### 3.3 TaskPlanner

**Observed**
- Requires a successful route and non-empty question.
- Reads the catalogue for the selected subject.
- Adds response_generation as a planned action.
- Adds shared arithmetic, symbolic and graph actions from route fields.
- Adds a subject capability only when declared.
- Binds the plan to manifest hash/schema version.
- States planning does not execute tools.

**Weaknesses**
1. response_generation is a logical action not executed by the inspected orchestrator; API invokes AIEngine.generate_lesson separately.
2. Actions are loosely typed dictionaries, not typed operation nodes with dependency edges, inputs/outputs, risk, deadlines or budgets.
3. Cross-subject dependency planning is not represented.
4. Manifest hash is not authorization.
5. Catalogue readiness is declarations_only.
6. Missing capability behavior and safe global-AI fallback need explicit policy.
7. Purpose strings are descriptive, not executable semantics.

**Target:** Build the smallest sufficient typed DAG. Each action declares typed inputs, output bindings, preconditions, postconditions, risk, resource budget and verification policy. Planning proposes only; it never authorizes or executes.

### 3.4 ExecutionOrchestrator

**Observed**
- Re-fetches catalogue and verifies subject, question and manifest hash.
- Checks unique action names and consistency between action/capability lists.
- Derives expected executable candidates from the route.
- Executes shared arithmetic, symbolic and graph capabilities through EngineRegistry.
- Executes a subject capability through GlobalCore.
- Calls EngineOutputValidator for successful results.
- Preserves execution records and derives executed/partial/failed/no-match status.

**Weaknesses**
1. No explicit policy authorization call is visible before capability execution.
2. No per-action consent, tenant scope, principal, risk policy or authorization receipt is passed.
3. No explicit request deadline, aggregate CPU/memory budget, cancellation token, concurrency admission or bounded retry policy is visible.
4. Plan validation proves route consistency, not authority or capability readiness.
5. Catalogue may list shared capabilities without a corresponding orchestrator execution mapping.
6. Multi-capability execution is sequential and lacks DAG dependency, parallelism and compensation semantics.
7. Output validation is not general independent truth verification.
8. A successful action may coexist with failed or unverified actions; lesson release policy must handle this explicitly.
9. Direct GlobalCore routing must not become an alternate path around runtime policy.
10. Internal capability inventory exposure in API results requires review.

**Target:** Orchestrator coordinates but is not the enforcement boundary. Each action passes through runtime admission with an authorization receipt. Results are immutable and execution success is never treated as correctness.

### 3.5 EngineOutputValidator

**Observed**
- Blocks malformed/non-success payloads.
- Checks finite values and bounded structure.
- Recomputes selected calculations: kinematics, projectile motion, work/energy, market equilibrium, elasticity, great-circle distance and base conversion.
- Has limited arithmetic, symbolic-result and graph-structure checks.
- Explicitly sets independent_truth_verification false.
- Other structurally valid subject outputs may be marked needs_review.

**Weaknesses**
1. Same-codebase recomputation may share implementation assumptions and failure modes.
2. The symbolic branch checks for a substitution-check record; it does not itself visibly recompute every root against the original equation.
3. ready_with_checks can be misread as factually verified unless consumers preserve the exact warning and scope.
4. Safe structure is not semantic schema, unit/range correctness or truth.
5. Validator allowlists can drift from the canonical manifest.

**Target:** Structural validation and domain verification are separate records. Every check identifies tested properties, inputs, assumptions, tolerance, implementation identity and coverage.

### 3.6 EvidenceVerifier

**Observed**
- Checks HTTPS host against an allowlist, content hash, source age and lexical overlap.
- Explicitly warns these checks do not prove factual truth.

**Weaknesses**
1. Lexical overlap is not entailment, source authority or jurisdictional applicability.
2. Host allowlisting is not source-quality ranking.
3. Source age is supplied by caller; this class does not derive authoritative publication/update time.
4. Claims are plain strings without claim IDs, source spans, jurisdiction or temporal scope.
5. No sources returns no_sources_to_verify; callers must not treat this as a pass.
6. Citation completeness and conflicting-source resolution are not established.

**Target:** Claim-evidence verification returns supported, contradicted, insufficient, stale, jurisdiction mismatch or source conflict. Integrity checks must never be represented as proof of truth.

### 3.7 Final lesson generation

**Observed**
- API passes original question, subject, language, level, intent and formatted engine context to AIEngine.generate_lesson().
- A dictionary with at least three steps passes the visible minimum shape gate.
- API then returns ok true and may persist for authenticated users.
- No visible EvidenceVerifier or claim-level factual gate follows lesson generation in this path.
- response_contract.py validates a separate typed block format and explicitly states AI-generated content is not independently fact-verified; its integration with the lesson path is not established.

**Weaknesses**
1. Minimum step count is not pedagogical or factual quality validation.
2. Tool context may be unverified, partial or failed; generated text must preserve those states.
3. Lesson claims can extend beyond tool output/source evidence.
4. Steps do not necessarily carry stable claim IDs and provenance.
5. Persistence follows shape acceptance, not a visible policy-based verification/release decision.
6. Guest/authenticated persistence must remain unchanged.

**Target:** Lesson generation is constrained pedagogical synthesis over a typed evidence bundle. It may simplify and sequence but cannot invent facts, change units, hide disagreement or upgrade verification. Generated claims are then checked according to risk.

## 4. Target end-to-end execution lifecycle

### Stage 0 — Request ingress and identity
**Owner:** API boundary and Governance.
- Validate request schema, size and supported enums.
- Resolve identity from trusted authentication; derive guest only when no Authorization header exists.
- If a token is supplied but invalid, reject it; never downgrade silently to guest.
- Derive tenant/user scope server-side.
- Apply shared rate limits before provider calls.
- Establish request/correlation IDs, idempotency for writes and a deadline/budget envelope.
- Apply upload scanning and consent policy where relevant.

**Output:** trusted request context plus untrusted learner content.  
**Failure:** invalid request, unauthorized, rate-limited, identity/policy unavailable. Protected actions fail closed. Guest lesson generation remains allowed under current policy.

### Stage 1 — Question interpretation
**Owner:** QuestionRouter.
- Detect candidate subject, intent, topic and language.
- Preserve original text and source spans for extracted values.
- Identify ambiguity and missing information.
- Propose capability IDs only from a trusted manifest snapshot.
- Mark fields as user-selected, text-extracted or model-inferred.
- Return alternatives where ambiguity matters.

**Output:** InterpretationProposal.  
**Rule:** no execution or authorization.  
**Failure:** clarification, model unavailable, malformed output or unsupported intent. Never invent missing quantities.

### Stage 2 — Subject resolution and capability discovery
**Owner:** Global Core and canonical manifest.
- Normalize aliases to canonical subject IDs.
- Treat explicit subject selection as a user constraint, not proof a particular capability applies.
- Discover capabilities from one canonical manifest, not a manual duplicate map.
- Filter by readiness, schema, risk, dependency availability and scope.
- Namespace shared and subject capabilities.
- Record eligibility/rejection reasons.

**Output:** candidate capability set with manifest identity and readiness evidence.  
**Failure:** unknown subject, no eligible capability, stale manifest or unavailable dependency. Conceptual fallback may use approved Global AI, but must not claim an engine executed.

### Stage 3 — Planning
**Owner:** TaskPlanner.
- Construct the smallest sufficient plan.
- Represent operations as a typed DAG, usually a single action.
- Declare typed inputs/outputs, dependencies, pre/postconditions, units, risk, deadline, resource budget and verification requirements.
- Include only permitted fallback/clarification branches.
- Bind plan to manifest, schema, planner and policy versions.
- Calculate aggregate budget.

**Output:** immutable ExecutionPlanProposal.  
**Rule:** planning never grants permission or executes.  
**Failure:** infeasible plan, missing inputs or conflicting constraints; ask or stop.

### Stage 4 — Policy authorization
**Owner:** Governance Control Plane.
- Check principal, tenant, ownership, scope, purpose, consent and risk.
- Apply least privilege and deny-by-default for protected actions.
- Require human approval for designated high-impact/irreversible operations.
- Check external network, file, knowledge and persistence access separately.
- Issue short-lived scoped authorization bound to plan/action, principal, tenant, policy version and expiry.
- Re-check authorization at actual side-effect boundary.

**Output:** allow, deny, require clarification, require human approval or safe degraded-mode decision.  
**Rule:** model, planner, engine and orchestrator cannot mint or widen authority. Plan hash is not permission.  
**Failure:** unavailable policy, expired/revoked consent or ambiguous scope; protected execution fails closed.

### Stage 5 — Runtime admission and preparation
**Owner:** Demand-driven Capability Runtime.
- Re-resolve capability and version from trusted manifest.
- Validate typed schema, size, range, units and preconditions.
- Check dependency readiness; never install packages during request.
- Apply concurrency admission, deadline, CPU/memory/output/network limits.
- Use in-process execution only for trusted bounded handlers; isolate native/untrusted/long-running workloads as required.
- Load only selected handler/dependency.
- Establish cancellation and idempotency context.

**Output:** admitted execution handle or typed rejection.  
**Failure:** schema rejected, dependency unavailable, admission rejected, expired authorization or exhausted budget. No invocation after failed admission.

### Stage 6 — Capability execution
**Owner:** Subject Engine/shared capability through Runtime.
- Execute only the authorized action.
- Prevent hidden network, filesystem, learner-state or cross-tenant access.
- Return typed output, assumptions, units, warnings, provenance and side-effect receipt.
- Never self-assign verification pass.
- Separate deterministic computation from generative explanation.

**Output:** immutable ExecutionResult with completed/failed/partial/cancelled/timed_out state.  
**Failure:** handler error, worker loss, numerical instability, provider failure, overflow or cancellation.

### Stage 7 — Structural and semantic output validation
**Owner:** Runtime boundary and Output Validator.
- Validate exact output schema and size.
- Check finite numbers, units, bounds, required fields and domain invariants.
- Apply documented deterministic recomputation/property checks.
- Record validator identity, version, checks, tolerance and coverage.
- Block malformed outputs before downstream use.

**Output:** validated or blocked result.  
**Rule:** schema validity and recomputation do not equal independent truth verification.

### Stage 8 — Domain/evidence verification
**Owner:** Domain Verification.
- Select oracle/reference according to domain and risk.
- Evaluate claim records, not only whole-response similarity.
- Preserve source date/version, jurisdiction, units and assumptions.
- Detect disagreement, insufficient evidence, stale sources and oracle limitations.
- Record verifier independence and correlated failure risk.
- Return per-claim status.

**Output:** passed, failed, inconclusive, not_assessed or not_applicable.  
**Rule:** no oracle or verifier failure never becomes implicit pass.

### Stage 9 — Recovery and composition
**Owner:** Global Core and Runtime.
- Continue independent DAG branches only when safe.
- Retry classified transient failures within remaining budget and idempotency guarantees.
- Re-plan only inside original authorization; scope expansion requires fresh authorization.
- Preserve partial successes and failed branches.
- Ask learner for missing information where necessary.
- Escalate conflicts and high-risk uncertainty.
- Cancel downstream actions whose preconditions no longer hold.

**Output:** consolidated evidence/result bundle with completeness and limitations.  
**Rule:** recovery never fabricates output or upgrades unknown/failed to success.

### Stage 10 — Final lesson generation
**Owner:** AIEngine as constrained generator, coordinated by Global Core.
- Receive original question, subject, language/level, verified/provisional evidence, limitations and pedagogy constraints.
- Explain progressively and explain why each step is valid.
- Preserve units, assumptions, source claims and uncertainty.
- Mark examples as illustrative, not evidence.
- Do not add unsupported factual claims.
- Generate stable lesson segment and claim identifiers.

**Output:** lesson draft with claim-to-evidence references.  
**Rule:** generative fluency cannot upgrade evidence status.

### Stage 11 — Lesson release validation and persistence
**Owner:** Domain Verification, Governance and API boundary.
- Validate lesson structure, segment limits, language and accessibility.
- Check material claims against required evidence status for risk.
- Set truthful learner-facing status: verified within stated scope, partially verified, source-supported but not independently verified, or unverified explanation.
- Guest remains non-persistent under current policy.
- Authenticated persistence requires valid user-scoped authorization and tenant ownership.
- Use idempotency for durable writes.
- Report persistence outcome separately from generation success.

**Output:** learner-facing lesson and separate release/persistence states.  
**Failure:** invalid lesson, verification gate failure, revoked authorization or persistence failure. A safe ephemeral lesson may be returned only when policy allows.

### Stage 12 — Teaching Delivery
**Owner:** Teaching Delivery and Interface.
- Sequence progressive board writing, narration, captions, optional practice and segment-anchored clarification.
- Preserve verification metadata and limitations.
- Record learner interaction separately from mastery inference.

**Rule:** playback completion is not proof of comprehension; a quiz score is not a complete mastery measure.

## 5. Target lifecycle state machine

RECEIVED → IDENTITY_RESOLVED → INTERPRETED → CAPABILITIES_DISCOVERED → PLAN_PROPOSED → AUTHORIZED → ADMITTED → EXECUTING → OUTPUT_VALIDATED → VERIFYING → COMPOSED → LESSON_DRAFTED → RELEASE_CHECKED → RELEASED → DELIVERED.

Authenticated persistence is a separate branch/outcome, not a synonym for release or delivery.

Alternative states: CLARIFICATION_REQUIRED, REJECTED, UNAUTHORIZED, CAPABILITY_UNAVAILABLE, PARTIALLY_EXECUTED, VERIFICATION_INCONCLUSIVE, VERIFICATION_FAILED, CANCELLED, TIMED_OUT, DEGRADED_RELEASE (only if policy allows), PERSISTENCE_FAILED.

Invariants:
- Protected actions cannot skip authorization.
- EXECUTING cannot transition directly to RELEASED.
- OUTPUT_VALIDATED does not imply verification passed.
- Partial status must survive lesson generation and delivery.
- Persistence success cannot be inferred from generation success.
- Late worker output after cancellation must be rejected or reconciled by operation identity.

## 6. Logical data contracts

These are proposed internal contracts, not current serialized API models.

### InterpretationProposal
Request/correlation IDs; original text reference; candidate subjects with evidence and origin; intent candidates; language evidence; topic summary and source spans; extracted raw/normalized values, units, field candidates and source spans; capability candidates and manifest identity; missing fields; clarification state; router/model/schema versions.

### ExecutionPlanProposal
Plan ID/hash; subject/intent; manifest/schema/engine versions; planner version; typed action DAG; capability IDs/versions; input/output bindings; pre/postconditions; risk; required scopes; verification policy; deadline/budget; fallback/cancellation rules; proposal-only status.

### AuthorizationReceipt
Receipt ID; server-derived principal and tenant; plan/action IDs; permitted resources/operations; purpose/consent reference; policy version; issue/expiry/revocation reference; human approval reference when required; integrity/signature mechanism. Never accept a client-created receipt.

### ExecutionResult
Request/plan/action IDs; capability/runtime versions; status/failure code; input digest/schema; typed output or protected reference; units/assumptions/warnings/provenance; resource/timing measurements; side-effect receipt/idempotency key. No implicit verification pass.

### VerificationBundle
Verification ID; target result/claim IDs; policy version; checker identity/version/independence class; evidence references/spans; checks/tolerance/coverage/limitations; status; disagreement/escalation records.

### LessonReleaseRecord
Lesson/version and request/plan IDs; segment/claim IDs; claim-evidence map; per-claim verification state; release category (not a truth score); limitations; persistence state; generation model/version and validation policy.

## 7. Security and authorization invariants

1. Client supplies content/preferences, never trusted roles or permission receipts.
2. Subject selection is a constraint, not a capability grant.
3. Planner output remains untrusted until validation and authorization.
4. Manifest hash proves a declaration snapshot, not permission.
5. Executor resolves capability IDs from a trusted allowlist immediately before invocation.
6. Protected side effects re-check authorization at the resource boundary.
7. Engines cannot expand network, filesystem, database or learner-data scope.
8. Model-generated arguments are checked against original user input and typed domain schema.
9. Cross-tenant access is denied unless a narrow policy explicitly permits it.
10. Invalid supplied authentication is never silently converted to guest.
11. Guest lesson generation remains possible under current policy but must not create durable learner profiles.
12. Provider secrets and internal exceptions never enter learner-visible responses.
13. AI cannot approve its own permission escalation, reviewer identity or production release.
14. Cancellation/revocation must reach worker/resource boundaries where feasible.

## 8. Recovery policy

| Failure | Retry? | Correct recovery | Prohibited behavior |
|---|---|---|---|
| Invalid request | No | Ask learner to correct | Guess missing data |
| Transient router provider error | Bounded, within deadline | Safe error or provider-policy fallback | Expose raw exception |
| Ambiguous intent/subject | No automatic execution | Ask one focused clarification | Pick arbitrary engine |
| Manifest mismatch | Rebuild once from fresh manifest | Revalidate whole plan | Execute stale plan |
| Authorization denied/expired | No | Request legitimate approval or stop | Broaden permission |
| Capability undeclared | No | Approved global-AI explanation or unsupported notice | Pretend engine ran |
| Dependency unavailable | Usually no request-time retry/install | Approved alternative or unavailable status | Install arbitrary package |
| Budget/admission rejected | No | Smaller safe plan or explain limit | Exceed budget |
| Transient handler failure | Bounded if idempotent | Retry isolated action | Duplicate side effect |
| Invalid deterministic input | No | Return actionable error | Retry unchanged input |
| Worker timeout/crash | Conditional | Cancel/replace and reconcile operation receipt | Trust late output blindly |
| Invalid output schema | No | Block and record contract defect | Pass to lesson generator |
| Oracle unavailable | No implicit pass | Inconclusive/not assessed | Label verified |
| Oracle disagreement | No blind retry | Preserve both and inspect assumptions | Pick by model confidence |
| Unsupported lesson claim | No blind factual rewrite | Qualify/remove or seek evidence | Hide uncertainty |
| Persistence failure | Idempotent retry only | Report save failure separately | Claim saved |

## 9. Resource and latency budget

Do not invent numeric CPU/memory/time defaults. Every request should carry:
- total wall-clock deadline;
- per-provider timeout/retry allowance;
- aggregate model token budget;
- maximum capability count and DAG depth;
- worker concurrency quota;
- CPU/memory ceilings where enforceable;
- input/output size limits;
- external network call/host limits;
- persistence operation budget.

Budget is monotonic: downstream stages consume remaining budget, not a fresh full allowance. Retries consume the same budget. Exhaustion cancels remaining work and returns truthful partial/degraded status.

Free-tier constraints:
- Do not assume paid queue/cache/provider services.
- Use existing shared rate limiting and bounded in-process work for short tasks.
- Add workers only for measured long-running or native-risk workloads.
- Do not load all 25 engines or optional libraries for one request.
- Never install dependencies during a request.
- Measure on the actual deployment before setting numeric defaults.

## 10. Observability

Minimum events: request_received, identity_resolved, rate_limit_decision, interpretation_completed, subject_resolution_completed, manifest_resolved, plan_created, authorization_decision, execution_admission, capability_started/completed, output_validation_completed, verification_completed, recovery_decision, lesson_generation_completed, lesson_release_decision, persistence_completed/failed, delivery_started/completed.

Each event records correlation/request ID, stage, component/version, status, typed error, elapsed time and policy/evidence references. Avoid raw learner content, secrets and provider payloads in ordinary logs.

Never confuse:
- routing success with correct routing;
- plan creation with authorized execution;
- handler success with correct output;
- output validation with independent verification;
- lesson shape with teaching quality;
- generated with saved;
- voice generated with synchronized playback.

## 11. Key design decisions

| Decision | Proposed direction | Why | Evidence still required |
|---|---|---|---|
| Capability contract source | One canonical versioned manifest | Prevent drift | Schema and migration review |
| Router authority | Proposal only | LLM output is untrusted | Typed proposal model |
| Plan | Small typed DAG; single action by default | Future composition without needless complexity | DAG schema/executor |
| Authorization | Separate server-side gate and scoped receipt | Hash is not permission | Auth/RLS integration review |
| Execution | Every handler passes runtime admission | Prevent bypass | Runtime and resource measurements |
| Verification | Per-capability/per-claim policy | No universal verifier | Domain oracle research |
| Lesson generation | Constrained synthesis after evidence bundle | Separate facts from pedagogy | Prompt/output audit |
| Persistence | Separate post-release outcome | Guest privacy and truthful save status | DB/RLS/idempotency audit |
| Fallback | Explicit, labelled Global AI route | No false engine claims | Product policy |

## 12. Implementation acceptance criteria

Before implementation is accepted:
- [ ] One canonical manifest replaces duplicate manual capability contracts.
- [ ] Router emits a typed proposal and cannot execute.
- [ ] Explicit subject selection and inferred subject share one canonical resolution rule.
- [ ] Extracted values preserve source spans and units; semantic validation is capability-specific.
- [ ] Planner emits typed actions and dependency edges; no placeholder action.
- [ ] Plan binds manifest, code/schema and policy versions.
- [ ] Authorization is enforced before protected execution and at side-effect boundaries.
- [ ] Every capability executes only through bounded runtime admission.
- [ ] Deadlines, cancellation, concurrency and resource limits are measured/enforced.
- [ ] No direct engine route bypasses runtime policy.
- [ ] Structural validation and domain verification remain distinct.
- [ ] Lesson generation receives evidence status and cannot upgrade it.
- [ ] Material lesson claims map to evidence/verification policy.
- [ ] Partial, unknown, inconclusive, failed and cancelled states survive API/UI.
- [ ] Guest access, invalid-token rejection, shared rate limiting and authenticated persistence remain intact.
- [ ] Persistence success is not inferred from generation success.
- [ ] Meaningful lifecycle/failure tests exist; no dummy tests.
- [ ] No merge/deployment without explicit approval.

## 13. Unresolved questions

1. Should simple conceptual requests create a full plan record or use a smaller explicit Global AI path?
2. What policy interface integrates with existing guest/authenticated Supabase behavior without breaking RLS?
3. Which shared tools are actually callable versus merely advertised in GlobalCore health?
4. How should native scientific packages and long-running simulations be isolated on the free-tier deployment?
5. What are exact output schemas and verification policies for every capability?
6. Does the current lesson prompt faithfully preserve failed, partial and unverified execution status?
7. Which lesson claims require citations, deterministic oracles, expert review or explicit uncertainty?
8. Is durable operation state required for current synchronous API workloads?
9. What idempotency mechanism and unique constraints protect Supabase session/activity writes?
10. Which existing tests protect guest access, invalid token handling and distributed rate limits?

Resolve each with source evidence or a measured experiment. Do not guess defaults.

## 14. Batch record

- Batch: 2 — Global Core Execution Architecture.
- Status: IN_RESEARCH / DRAFT.
- Main source areas inspected: router, planner, catalogue, orchestrator, registry, GlobalCore, output validator, evidence verifier, response contract and lesson API.
- Application code changed: No.
- Tests run: No; documentation-only work.
- Merge/deployment: Not performed.
- Next: focused threat/edge-case review of policy authorization, runtime admission and claim-level lesson release; reconcile findings before Batch 2 approval.

## 15. Change log

| Version | Change |
|---|---|
| 0.1 | First source-reconciled end-to-end lifecycle proposal, current-code findings, stage contracts, state machine, security invariants, recovery, budget model, acceptance criteria and open decisions. |


---

## 16. Follow-up source reconciliation — existing claim auditor and database evidence

A deeper follow-up review is recorded in [03 — Policy, Runtime & Claim Release Review](03-policy-runtime-claim-release-review.md).

Important refinements to this lifecycle draft:
- A separate `src/engines/claim_evidence_auditor.py` already exists and has tests. It extracts candidate claims and checks source integrity/text overlap, but explicitly does not prove truth. It is not called by the inspected `/api/lesson` path. Future work should integrate and strengthen this existing module rather than create a duplicate auditor.
- The repository includes RLS hardening and rate-limit migrations, plus route/rate-limit unit tests. These are meaningful foundations. However, the migration set inspected does not prove the deployed RLS state or all SELECT/DELETE policies; no `supabase/tests/` pgTAP suite was found in the branch tree.
- The rate-limit RPC has database-side atomic upsert and service-role-only execution. Its final private-table migration leaves retention and the older public table cleanup as open maintenance questions.
- The focused review also records that the current output validator may allow display of structurally safe `needs_review` results. This is output-validation behavior, not lesson-level release approval.

This addendum changes no application code and does not change Batch 2's DRAFT status.
