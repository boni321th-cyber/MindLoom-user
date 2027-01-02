# ULIA Architecture Weakness Audit and Remediation

**Status:** Architecture remediation specification; not a claim that every target capability is implemented.
**Baseline:** `main` source inspected on 2026-12-22.
**Scope:** GlobalCore, capability catalogue, router/planner/orchestrator, output validation, optional-library runtime, teaching and learner evaluation.

## Executive decision

MindLoom should retain its 25 topic-independent subject engines as reusable domain adapters, but must not treat that fixed list as the boundary of the knowledge universe. The target architecture is an open knowledge taxonomy plus a governed, extensible capability system. A new topic must not require a new engine. A genuinely new domain capability may be proposed as a versioned extension, but it cannot execute until its contract, handler, tests, permissions and verification policy are approved.

Do not replace the existing architecture wholesale. Migrate in small batches while preserving guest lesson access, Supabase authentication/RLS, the existing lesson sequence contract, voice timing behavior and production routes.

## Evidence-based weaknesses found

| ID | Weakness | Repository evidence | Risk | Required correction |
|---|---|---|---|---|
| W1 | Capability truth is duplicated | `question_router.py` has `_ENGINE_CONTRACTS`; `output_validator.py` has `_SUBJECT_ENGINE_CAPABILITIES`; subject manifests and shared registry also declare capabilities. | Drift, false acceptance or false rejection. | Reconcile declarations into one canonical typed contract; keep validation/evidence policy as distinct fields, not duplicate allowlists. |
| W2 | Catalogue is declarations-only | `capability_catalog.py` explicitly uses `not_declared`, `unmeasured`, `not_enforced`, and `declarations_only`. | A declared capability may be mistaken for a tested executable one. | Separate declared, handler-resolved, executable, structurally-valid, independently-verified and learner-evaluated states. |
| W3 | Planner is route-driven, not generally compositional | `task_planner.py` starts with `response_generation` and adds a small set of candidates from known route fields. | Novel cross-domain tasks cannot reliably form a complete dependency plan. | Add a bounded task-graph planner that selects only catalogue-backed capability IDs and explicit dependency edges. Keep deterministic route extraction as a safe compatibility path. |
| W4 | Orchestrator handles a narrow linear action list | `execution_orchestrator.py` validates action names and executes arithmetic/graph/one subject capability in fixed branches. | Dependencies, parallel-safe tasks, aggregate budgets and cancellation are not represented. | Add typed DAG validation, topological scheduling, bounded parallelism, aggregate deadline/budget, cancellation and retry classification. |
| W5 | Manifest schemas are incomplete | `demand_driven_subject_engine.py` declares required field names only; catalogue marks field types/output types as undeclared. | Wrong types, non-finite values, invalid units and extra fields may reach handlers. | Add JSON Schema 2020-12 structural schemas plus explicit semantic constraints for units, ranges, preconditions and size limits. |
| W6 | Verification is uneven | `output_validator.py` has independent recomputation for a limited set of deterministic capabilities; other output paths may be structural-only or unassessed. | Fluent but incorrect results can be released without an honest evidence label. | Attach a verification policy to each capability and gate release by evidence level; unknown verification must remain unverified/qualified. |
| W7 | Open knowledge is not the same as open execution | `GlobalCore` uses a fixed `_ENGINE_MODULES` mapping and `general/science` global subjects. | New disciplines can be misrouted or rejected. | Add an open taxonomy and extension proposal registry separate from executable handlers. Unknown domains may be researched/clarified, but cannot invoke arbitrary code. |
| W8 | Library readiness is easy to overinterpret | `library_readiness.py` reports `find_spec` discoverability and labels it inventory-only; optional groups do not prove working adapters. | Installed/discoverable package may be treated as production-ready. | Track package discovery, import test, adapter integration, license review, data/model availability, benchmark and verification separately. |
| W9 | Runtime budgets are incomplete | Catalogue marks resource profile unmeasured and timeout not enforced; orchestrator lacks aggregate deadline/cancellation contracts. | Heavy or repeated calls can exhaust CPU/RAM or hang requests. | Require measured profiles, per-action and aggregate limits, bounded queue/concurrency, worker isolation and safe cancellation. |
| W10 | Execution failures need a consistent boundary | Subject engine catches handler errors, but outer boundaries should not rely on every handler implementing identical protection. | Unexpected exception/result shape can break the request lifecycle. | Normalize exceptions and malformed outputs at the GlobalCore/orchestrator boundary; never expose raw exception text. |
| W11 | Teaching output and verified knowledge are not fully separated end-to-end | Teaching sequence contract is strong for board/narration shape, but factual verification and pedagogy quality are separate gates. | Well-paced lessons may still teach unsupported facts. | Compile teaching only from verified/qualified content and attach evidence references to claims/board units. |
| W12 | Learner outcome is not yet a proven quality gate | Existing assessment/mastery pipeline is not equivalent to delayed retention, transfer or independent problem-solving evidence. | Quiz completion may be mistaken for learning gain. | Measure comprehension, transfer, retention and independent solving separately; voluntary checks remain optional. |
| W13 | Observability is not a complete execution trace contract | Blueprint specifies tracing, but current end-to-end evidence for manifest hash, plan, tool, budgets, verification and stop reason is incomplete. | Failures and regressions are difficult to diagnose. | Add redacted correlated run events and trace spans with retention/privacy limits. |
| W14 | Continuous improvement can be confused with self-modifying production | Architecture proposes gap detection and improvements, but safe release gates must remain explicit. | Unreviewed generated code or policy could reach production. | AI may propose patches; tests, security review and human approval are required before release/deploy. |

## Corrected target architecture

Use four planes with twelve logical layers. These are logical responsibilities, not a requirement to deploy twelve separate services.

### A. Learner and Knowledge Plane
1. Universal learner interface: text, voice, image, document, code, practical task and accessibility inputs.
2. Open knowledge system: versioned taxonomy, concepts, prerequisites, relations, source provenance, jurisdiction/freshness and uncertainty.

### B. Intelligence and Execution Plane
3. Global control plane: intent, context, policy, budget, deadline and bounded state machine.
4. Capability intelligence: canonical registry, 25 reusable subject adapters, shared capabilities and reviewed extensions.
5. Multi-engine coordinator: dependency-aware task DAG, deterministic scheduling and bounded parallelism.
6. Adaptive tool runtime: device/capability-specific light, medium or heavy execution; lazy loading; worker isolation; measured resource profiles.
7. Evidence and verification: structural validation, independent oracles, metamorphic checks, trusted sources and explicit evidence levels.

### C. Teaching and Learner Plane
8. Teaching intelligence: subject-appropriate pedagogy, lesson plan, examples, misconception hypotheses and optional practice.
9. Multimodal teaching studio: board, narration, actual audio timing, diagrams, graphs, simulations and accessibility.
10. Adaptive learner intelligence: consent-governed learner state, mastery evidence, retention schedule and correctable preferences.
11. Learning outcome evaluation: comprehension, transfer, delayed retention and independent problem solving.

### D. Improvement Plane
12. Continuous improvement: gap detection, research, proposed changes, regression/evaluation, human approval, staged release and monitoring.

### Cross-cutting governance
Default-deny permissions, scoped file/network access, prompt-injection resistance, privacy, guest/auth boundaries, rate limits, resource budgets, observability, audit trails and human approval for destructive or externally visible actions.

## Canonical capability contract

There must be one authoritative, versioned contract consumed by discovery, planning, execution, validation, readiness reporting and telemetry. Do not merge capability existence with correctness evidence: they are distinct dimensions.

Minimum fields:

- Identity: stable `capability_id`, semantic version, owner, subject applicability and cross-domain tags.
- Lifecycle: declared, handler-resolved, enabled/disabled, executable.
- Inputs/outputs: JSON Schema 2020-12, required and optional fields, strict extra-field policy, maximum sizes.
- Semantics: units, allowed ranges, preconditions, assumptions and missing-input behavior.
- Runtime: implementation entry point, package group, execution target, cold/warm profile, CPU/RAM/network estimate, timeout, concurrency, cancellation and idempotency.
- Governance: risk, permissions, data classification and approval requirement.
- Verification: structural tests, independent oracle, metamorphic checks, source requirements, expert review and known limitations.
- Teaching: supported board object types, explanation requirements, audio/visual affordances and accessibility metadata.

Never store executable Python, arbitrary imports, secrets or user records in manifest data. A package's presence is not proof that a callable adapter exists.

## Capability lifecycle and release states

Use explicit independent status dimensions rather than one misleading `ready` boolean:

1. `declared`: contract exists.
2. `handler_resolved`: trusted implementation entry point resolves.
3. `integration_tested`: real adapter call passes bounded tests.
4. `structurally_validated`: input/output schemas pass.
5. `independently_verified`: declared oracle/property/source checks pass.
6. `expert_reviewed`: required domain review completed.
7. `learner_evaluated`: teaching outcome has evidence.

A capability may execute only when its execution and policy gates pass. A learner-facing factual claim must carry its evidence status. Do not collapse these states into one score.

## Open-ended knowledge without unsafe dynamic code

- Taxonomy nodes are data, not executable modules.
- Unknown subject/topic: classify, research or ask one essential clarification.
- Resolve candidate capabilities by declared IDs, tags, input compatibility and evidence status.
- If no suitable capability exists, create a `build_required` proposal with required tests, sources, license review, security review and human approval.
- Never let the model install packages, import arbitrary modules or synthesize production handlers during a learner request.
- Adding a new taxonomy node must not require a new subject engine. Adding a truly new executable capability requires a reviewed adapter/contract.

## Bounded planning and execution contract

The planner emits a DAG, not an unrestricted tool-call transcript. Each node contains capability ID/version, validated input reference, dependencies, expected output schema, risk, resource budget, timeout, idempotency and stop conditions.

The deterministic orchestrator must:
1. Re-resolve the capability and current contract immediately before execution.
2. Validate all inputs, units, permissions and policy.
3. Reject stale manifest/implementation versions.
4. Enforce per-node and aggregate deadline, CPU/RAM, token, network, output-size and concurrency limits.
5. Schedule only dependency-ready nodes; parallelize only independent, safe operations.
6. Retry only classified transient and retry-safe operations.
7. Propagate cancellation and stop on budget exhaustion.
8. Normalize exceptions and malformed outputs into safe typed failures.
9. Verify each result before it can feed a downstream node or teaching compiler.
10. Return a traceable stop reason and evidence summary.

A model-generated plan is never an authorization token.

## Library and runtime policy

- Select execution target per capability, not per subject or whole request.
- Prefer browser-native JS/SVG/Canvas for small interactions; use WASM only for compatible measured operations; use isolated Python/native workers for native scientific packages and heavy computation.
- Keep base API dependencies small. Optional requirement groups remain optional and are installed only in the relevant build/worker image.
- Do not install a package solely because it appears in a research list.
- Measure cold import, warm latency, peak RSS, CPU time, network bytes, correctness and failure rate on low-end Android, entry-level laptop and desktop.
- Light/medium/heavy is a selection hint, not a substitute for measured budgets.
- Cache only deterministic, versioned results with normalized inputs and verification state; never mix learner-private state with global capability caches.
- If no candidate meets correctness, safety and resource constraints, abstain or queue with progress rather than silently weakening verification.

## Teaching and learner outcome policy

- Keep source facts, computed results, model interpretation and teaching narration as distinct typed objects.
- Every factual or computed claim used in the lesson should retain provenance/evidence metadata.
- The teaching compiler must not invent missing facts to make the board flow smoother.
- Preserve the existing write → pronounce → explain sequence and real provider timing; never fabricate word timestamps.
- Choose pedagogy by task type, not by a hardcoded topic/chapter list.
- Misconceptions are hypotheses supported by multiple observations, not labels inferred from one wrong answer.
- Quizzes and self-explanation remain optional unless the learner explicitly chooses an assessment.
- Measure immediate comprehension separately from transfer, delayed retention and independent solving.

## Implementation order and acceptance gates

### Batch 0 — Freeze baseline
Generate a discrepancy report from all engine manifests, router contracts, shared registry, validator policies, optional dependency groups and tests. No runtime behavior changes.

**Gate:** every mismatch is explained; no declaration is silently dropped.

### Batch 1 — Canonical contract
Extend existing declarations with typed input/output schema, optional fields, units, preconditions, risk, runtime and verification metadata. Migrate only capabilities whose real implementation and tests prove the schema.

**Gate:** existing valid routes pass; missing, extra, wrong-type, non-finite, out-of-range and wrong-unit inputs fail safely.

### Batch 2 — Open taxonomy and extension proposals
Add non-executable taxonomy nodes, cross-domain relationships and a reviewed extension proposal path.

**Gate:** unknown topic can be classified/researched/clarified without importing arbitrary code; unknown executable capability fails closed.

### Batch 3 — DAG planner and bounded orchestrator
Introduce explicit dependency edges, aggregate budgets, deadlines, cancellation and retry classes.

**Gate:** stale plans, forged nodes, dependency cycles, budget exhaustion, cancellation, unsafe retry and prompt-injection attempts are rejected.

### Batch 4 — Runtime and package readiness
Separate package discoverability, importability, adapter integration, license, data/model availability and measured performance.

**Gate:** a package cannot be marked executable from `find_spec` alone; worker resource limits and fallback behavior are tested.

### Batch 5 — Evidence-aware teaching compiler
Attach verification evidence to lesson claims and board units while preserving existing teacher-sequence and audio contracts.

**Gate:** unverified claims are labelled/withheld according to policy; no synthetic audio timing; existing guest and authenticated lesson flows remain intact.

### Batch 6 — Learner outcomes and observability
Add redacted run traces and real learning evaluation protocol.

**Gate:** trace completeness, privacy tests, educator review and learner outcome metrics are available; no claim of learning gain without measured evidence.

### Batch 7 — Production readiness
Load, security, recovery and cost tests; explicit human approval for production changes.

**Gate:** production rollout is staged, reversible and monitored. No database migration or deployment is implied by this architecture document.

## Non-goals and prohibitions

- No one-agent-per-subject swarm by default.
- No hardcoded topic/chapter routing inside engines.
- No giant mandatory dependency set.
- No arbitrary model-directed package installation or imports.
- No fake tests, placeholder handlers, fabricated timestamps or synthetic learner scores.
- No automatic self-modification/deployment.
- No weakening of verification to improve latency or benchmark pass rate.
- No production deployment or database migration as part of architecture-only work.

## Current implementation truth

The source inspection confirms a demand-driven subject capability declaration path, a declaration-only capability catalogue, a route-driven planner, a narrow orchestrator and a conservative output validator with independent recomputation for selected calculations. The repository also contains research/architecture documents for autonomous teaching, adaptive runtime and canonical contract migration.

This document corrects the target architecture and makes the missing gates explicit. It does **not** claim that the canonical contract, open extension registry, DAG execution, aggregate budgets, full evidence pipeline, device-adaptive runtime or learner-outcome evaluation have been implemented. Each requires its own code change and passing tests.
