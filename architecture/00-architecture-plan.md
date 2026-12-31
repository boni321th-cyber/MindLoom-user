# MindLoom Universal Teaching Intelligence Architecture — Master Plan

**Document ID:** MINDLOOM-ARCH-PLAN-001  
**Architecture name:** MindLoom Universal Teaching Intelligence Architecture  
**Plan version:** 12.36  
**Status:** IN_RESEARCH / DRAFT — detailed research history updated through Batch 585; Batch 264 supplementary CI/source verification incorporated; overall architecture not ready for owner approval; scoped G1 package pending owner approval  
**Initial repository source baseline:** `main` at `718a804fde8716289373b67d6e187ac02f135c3b` (historical starting snapshot). Historical `main` HEAD reverified at Batches 316/323: `58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443`; root tree `60c7a46e0a10fffacf5b85f347ea25ff51f5c875`. This historical source baseline is superseded for current audits. Current `main` HEAD reverified at Batch 375: `9fc8cbb210a758fcd88481487e007f64ad81f6ac`; root tree `a14be715cb0614d1564bf00812a373df8ab0809e`; 36 commits ahead and 0 behind relative to the historical baseline. The delta changes 11 paths, including AI lesson prompt/token budgeting, provider diagnostics, tests and the dependency-audit workflow. Current tree: 227 entries / 209 blobs / 18 directories; 65 test modules. Ten module-level test functions in two modules are not collected by the current unittest-only workflow. The earlier 41-file source map and CI evidence remain historical to the 58b2f baseline. Documentation branch at audit start `5d7d4a5a3fb646ca770bad1cfa2a1a7a6f5203f4` is historical; current documentation branch is `docs/mindloom-architecture-plan`.  
**Scope:** master architecture roadmap and evidence-gated batch history. Current research batches remain documentation-only; no application code, engine implementation, tests, database, or deployment configuration is changed by this plan.

---

## 1. Purpose

This plan establishes one controlled path for finalizing MindLoom's architecture. The work will proceed in small, reviewable batches. Each batch must be researched, designed, challenged for weaknesses, documented, and checked against the existing repository before the next batch begins.

The objective is not to invent more architecture layers. It is to close the unresolved contracts and integration weaknesses in the already selected architecture, then use those contracts to guide real implementation and verification across the 25 subject engines.

The target product is a universal teaching intelligence: it should help learners understand, practice, explain, transfer, and retain knowledge across STEM, humanities, languages, social sciences, law, business, health, arts, music, and practical disciplines. It is not merely a general chatbot, answer generator, or lesson-template generator.

## 2. Outcomes this plan must produce

At the end of the architecture-finalization programme, the repository should contain:

1. A coherent architecture baseline with explicit scope and boundaries.
2. Component contracts defining responsibilities, inputs, outputs, permissions, state ownership, failure behavior, and observability.
3. A complete Global Core execution lifecycle with safe planning, routing, execution, verification, and recovery.
4. A consistent integration contract for all 25 topic-independent Subject Engines and reusable shared capabilities.
5. A demand-driven runtime policy that selects the smallest suitable capability path and loads optional dependencies only when needed.
6. A domain-appropriate verification model that distinguishes schema checks, independent oracles, source support, expert review, and learner-outcome evidence.
7. An autonomy model that discovers topics/capabilities and adapts execution without expanding its own permissions or silently changing learner data.
8. A teaching-delivery contract for stepwise board presentation, natural narration, synchronization, learner interaction, and accessibility.
9. A governance and release model in which the system cannot self-authorize privileged actions or approve its own production release.
10. A traceable implementation and evaluation roadmap. A design document alone does not satisfy implementation or verification.

## 3. Canonical target architecture

The baseline has **six primary components** and **four cross-cutting responsibilities**. These are logical responsibilities, not a mandate to create ten deployable services. The initial deployment may remain a modular monolith with bounded workers where resource isolation or asynchronous execution is necessary.

### 3.1 Six primary components

| ID | Component | Primary responsibility | Must not own |
|---|---|---|---|
| C1 | Universal Learning Interface | Learner interaction, request capture, lesson navigation, board/audio controls, accessible presentation | Domain truth, authorization policy, hidden learner-state inference |
| C2 | Global Core | Intent understanding, planning, subject/capability routing, orchestration, policy enforcement, recovery coordination | Domain-specific implementations duplicated from Subject Engines; unilateral privilege grants |
| C3 | Subject Engine Registry — 25 Engines | Discover and invoke topic-independent domain capabilities through stable contracts | Hardcoded chapter/topic catalogues; learner UI; shared global tool duplication |
| C4 | Demand-driven Capability Runtime | Load and execute selected capabilities with schema, dependency, isolation, timeout, cancellation, and resource controls | Unbounded execution; loading every library at startup |
| C5 | Domain Verification | Apply domain-specific correctness checks and attach evidence, limitations, and uncertainty | Treating model self-critique as an independent oracle; universal truth score |
| C6 | Teaching Delivery | Convert verified/qualified results into pedagogical steps, board operations, narration, interaction, and accessibility behavior | Silently changing source results; presenting unverified claims as established facts |

### 3.2 Four cross-cutting responsibilities

| ID | Responsibility | Scope |
|---|---|---|
| X1 | Shared Knowledge | Source provenance, retrieval, knowledge ingestion, licensing, freshness, and evidence traceability |
| X2 | Learner Intelligence | Learner state, mastery/retention hypotheses, uncertainty, personalization, consent, and correction |
| X3 | Independent Evaluation | Capability benchmarks, subject-expert review, learner-outcome evaluation, regression and release evidence |
| X4 | Governance Control Plane | Identity, permissions, policy, audit, data lifecycle, risk controls, and release authorization |

These responsibilities may be implemented through modules or services according to measured operational need. They do not become additional top-level architecture layers.

### 3.3 Conceptual interaction

```text
Learner
  |
  v
Universal Learning Interface
  |
  v
Global Core
  |-- interprets intent and constraints
  |-- discovers eligible subject/capability contracts
  |-- plans a bounded execution
  |-- requests policy authorization
  |
  v
Subject Engine Registry (one or more of 25 engines)
  |
  v
Demand-driven Capability Runtime
  |-- validates input and preconditions
  |-- loads only selected dependencies
  |-- enforces deadline, resource and isolation limits
  |-- executes and returns structured results
  |
  v
Domain Verification
  |-- independent oracle/property/source/expert checks as appropriate
  |-- records evidence, uncertainty and limitations
  |
  v
Teaching Delivery
  |-- pedagogical sequencing
  |-- board operations and narration
  |-- optional practice and learner clarification
  |
  v
Universal Learning Interface

Cross-cutting throughout: Shared Knowledge, Learner Intelligence,
Independent Evaluation, Governance Control Plane.
```

This diagram is a target interaction model, not a claim that the full flow is currently implemented.

## 4. Non-negotiable architecture principles

1. **Research before change.** Inspect existing code, tests, dependency manifests, runtime constraints, licences, security boundaries, and credible external references before proposing implementation.
2. **No fabricated capability.** Registration is not expertise; declaration is not execution; execution is not correctness; a passing structural test is not independent verification.
3. **Topic-independent engines.** Engines expose reusable domain capabilities. Topics, chapters, questions, and curricula are inputs to evaluation or execution, never hardcoded engine identities.
4. **One source of truth for contracts.** Avoid separate manually maintained catalogues for the same capability metadata. The final design must identify the authoritative manifest and how routers/planners consume it.
5. **Shared capability reuse.** Cross-subject tools are implemented once where their semantics are genuinely shared. Subject-specific adapters remain responsible for domain constraints.
6. **Demand-driven resources.** Optional libraries are loaded only for selected operations. Package presence or import discoverability does not prove that an adapter works.
7. **Independent evidence.** Use separately implemented trusted references, scientific oracles, authoritative sources, domain-expert review, or well-defined properties as appropriate. Label weaker checks honestly.
8. **Fail closed on unsafe or unknown execution.** Missing permission, unsupported inputs, invalid schemas, exhausted budgets, malformed outputs, or unverified high-risk operations must not silently proceed.
9. **Uncertainty is explicit.** Unknown is not false; disagreement is not automatically an error; confidence is not truth. Preserve competing evidence where relevant.
10. **Learner model is evidence-based.** No single score defines a learner. Keep mastery, retention, confidence/calibration, preferences, and misconception hypotheses distinct, uncertain, and correctable.
11. **Pedagogy is not answer dumping.** Teach progressively, explain why, use examples and learner attempts appropriately, and measure transfer/retention where valid.
12. **Security and privacy by design.** Least privilege, server-side authorization, tenant isolation, consent, data minimization, retention and deletion rules are architecture requirements.
13. **Measured resource targets.** Latency, CPU, memory, concurrency, cost and bundle-size claims require reproducible benchmarks on stated hardware/runtime.
14. **Reversible delivery.** Prefer small changes, compatibility boundaries, migrations with rollback, and controlled rollout.
15. **No self-authorization.** The AI may propose changes and prepare evidence; it cannot expand its own permissions, approve privileged actions, or unilaterally authorize production release.
16. **No unapproved release.** No merge to the protected production line, database migration, or deployment without explicit approval and a verified preflight.

## 5. Scope and non-goals

### In scope

- Finalizing architecture contracts for the six primary components and four cross-cutting responsibilities.
- Global Core planning/routing/orchestration/recovery boundaries.
- Registry and capability contracts for the 25 canonical Subject Engines.
- Shared capability ownership and cross-engine composition.
- Capability discovery, lazy loading, isolation and resource policy.
- Domain verification and evidence provenance.
- Autonomous topic discovery and controlled adaptation.
- Learner intelligence and pedagogical delivery boundaries.
- Security, governance, observability, evaluation, release and deployment constraints.
- Reconciliation of existing documentation and code evidence.

### Out of scope for this documentation plan

- Rewriting the application or replacing the current architecture wholesale.
- Creating a microservice for every logical component.
- Adding libraries simply to make the architecture appear comprehensive.
- Creating topic-specific engines or bundling a complete curriculum into engines.
- Claiming all 25 engines are fully capable because they are registered.
- Creating fake data, placeholder adapters, superficial tests, or empty capability manifests.
- Deploying, merging, migrating production data, or changing provider configuration.
- Treating the Mathematics taxonomy draft as the main architecture workstream.

## 6. The 25 canonical Subject Engines

The registry remains broad and topic-independent. This is the canonical list for architecture planning:

1. Mathematics
2. Physics
3. Chemistry
4. Biology
5. Statistics
6. Geography
7. History
8. Economics
9. ICT
10. English
11. Bangla
12. Astronomy
13. Electronics
14. Music
15. Computer Science
16. Business Management
17. Accounting & Finance
18. Psychology
19. Sociology & Anthropology
20. Political Science
21. Philosophy & Ethics
22. Law
23. Engineering
24. Health & Sports Science
25. Arts & Design

The architecture work must define common contracts and domain-specific extension points. It must not invent capability coverage. The actual implementation inventory and readiness of every engine will be established from source inspection and capability-level evidence in the later engine workstream.

## 7. Architecture workstream roadmap (not research-batch numbering)

**Important numbering rule:** the phases below are architecture workstreams, not sequential research Batch IDs. Actual evidence/research batches are recorded in the batch history and change log. Never call Phase 6 “Batch 6”; actual Batch 6 is the capability correctness/dependency/resource evidence audit.

| Phase order | Architecture workstream | Main questions to resolve | Existing / planned documents | Exit gate |
|---:|---|---|---|---|
| 0 | Architecture baseline and documentation governance | What is canonical? How are decisions, status and evidence recorded? | Existing: 00 master plan; 01 contracts | Scope, structure and sequence accepted |
| 1 | Architecture Contract Finalization | What are each component's responsibilities, inputs/outputs, state, permissions, invariants and failure boundaries? | Existing: 01-architecture-contracts.md | Contracts are internally consistent and reconciled with code/docs |
| 2 | Global Core Execution Architecture | How do intent, planning, routing, policy checks, execution, verification, recovery and response fit together? | Existing: 02-global-core-execution-architecture.md; 03-policy-runtime-claim-release-review.md; 04-runtime-execution-contract.md; 05-claim-verification-and-lesson-release-contract.md | Lifecycle, authorization/runtime boundaries, claim verification and lesson release are specified; source and implementation gaps remain visible |
| 3 | Subject Engine Integration Architecture | How do 25 engines publish capabilities, share tools, compose cross-subject work and avoid duplication? | Existing: 06-subject-engine-integration.md | Registry, manifest, adapter and composition contracts are unambiguous |
| 4 | Demand-driven Capability Runtime | How are dependencies selected, lazily loaded, isolated, budgeted, cancelled and safely retried? | Existing: 07-capability-runtime-architecture.md | Runtime policy and resource controls are testable |
| 5 | Capability Correctness, Dependency, Resource and Release Evidence | Which oracle, source, expert, test, dependency and resource evidence is required for each capability? | Existing: 08-capability-dependency-and-readiness-matrix.md; 09-capability-correctness-dependency-resource-evidence.md; 10-direct-capability-handler-contracts.md; 11-shared-helper-capability-contracts.md; 12-subsystem-import-callsite-runtime-audit.md; 13-oracle-tracker-and-benchmark-protocol.md; 14-test-reference-and-oracle-gap-audit.md; 15-ci-test-environment-and-benchmark-checkpoint-audit.md; 16-capability-evidence-dashboard-and-release-gates.md | Capability-level evidence and release states are explicit; unknowns are not converted to passes |
| 6 | Autonomous Intelligence | How are new topics discovered, capability plans proposed, uncertainty detected and improvements controlled? | Future workstream document — not yet authored; do not reserve a filename already used by an existing document | Autonomy boundaries, approvals and recovery are explicit |
| 7 | Learner Intelligence and Pedagogy | How are mastery, retention, uncertainty, misconceptions, scaffolding and learner agency represented? | Future workstream document — not yet authored | Learner model and teaching policy are evidence-based and privacy-safe |
| 8 | Teaching Delivery and Multimodal Synchronization | How do board operations, narration, word/phrase timing, captions, interaction and accessibility stay coherent? | Partial contract in 01; dedicated workstream document not yet authored | Delivery contract handles timing, fallback and degraded modes |
| 9 | Governance, Security, Privacy and Content Rights | Who can do what, under which identity, consent, source licence, data policy and audit trail? | Partial evidence in 01, 03, 04 and 16; docs 95–100 add source-rights research; integrated workstream document not yet authored | Privilege, source-rights and data lifecycle boundaries are explicit |
| 10 | Evaluation, Observability and Release | How are capability correctness, learning outcomes, system reliability and release readiness measured? | Existing: 13-oracle-tracker-and-benchmark-protocol.md; 14-test-reference-and-oracle-gap-audit.md; 15-ci-test-environment-and-benchmark-checkpoint-audit.md; 16-capability-evidence-dashboard-and-release-gates.md | Evidence gates, telemetry and human release authorization are defined |
| 11 | Deployment and Scaling Constraints | How does the modular architecture fit free-tier/low-cost hosting, workers, database limits and load growth? | Partial evidence in 07 and 15; one authoritative topology decision and full workstream document not yet authored | Deployment topology is evidence-based and cost-aware |
| 12 | Architecture Decision Records and Traceability | Which decisions were made, alternatives rejected, and code/tests linked to each contract? | Owner decision brief in 18; dedicated ADR index/records not yet authored | Every material decision has rationale and traceability |

The phase order may be adjusted only when a documented dependency or safety issue requires it. Research batches may address several workstreams, but their sequential IDs must remain unique and must not reuse phase numbers.

## 8. Required structure for every detailed architecture document

Every future document must use the following outline where relevant:

1. **Status and scope** — planned/draft/reviewed/approved; what is and is not covered.
2. **Problem statement** — concrete system need, not aspirational wording alone.
3. **Current-state evidence** — exact repository paths, symbols, tests, runtime facts, and known gaps.
4. **External research** — authoritative references, dates/versions, licence and platform constraints where relevant.
5. **Responsibilities and boundaries** — owns/does not own, upstream/downstream dependencies.
6. **Contracts** — inputs, outputs, schemas, invariants, state, identity and permission requirements.
7. **Normal execution flow** — ordered steps and sequence diagram where helpful.
8. **Failure and recovery analysis** — invalid input, missing dependency, timeout, cancellation, provider outage, disagreement, partial result, retry and rollback.
9. **Security and privacy analysis** — threat surfaces, trust boundaries, consent and data lifecycle.
10. **Resource analysis** — CPU, memory, latency, concurrency, network, storage and cost; measured vs estimated clearly separated.
11. **Alternatives and trade-offs** — options considered and why one is preferred.
12. **Verification strategy** — independent oracles, negative/boundary/property tests, expert review and evaluation criteria.
13. **Implementation mapping** — exact current files and proposed target files; no code changes unless separately authorized.
14. **Open questions and decision log** — unresolved matters are visible, not hidden.
15. **Acceptance criteria** — observable conditions required to close the batch.

A document must distinguish facts, proposals, assumptions and unresolved questions. Use explicit labels such as **Observed**, **Proposed**, **Assumption**, and **Not yet verified**.

## 9. Batch workflow and review gates

Each batch follows this sequence:

1. **Inspect:** read relevant repository code, existing docs, tests, dependency declarations and deployment constraints.
2. **Inventory:** record what exists, what is duplicated, what is missing, and what is only declared.
3. **Research:** consult credible primary/official/academic sources for unresolved technical or domain questions.
4. **Challenge:** test the design against edge cases, misuse, failure, scale, security, resource limits and conflicting requirements.
5. **Refine:** resolve weaknesses or record a specific decision/blocker. Do not hide uncertainty.
6. **Document:** write the complete batch document and update the index/status.
7. **Cross-check:** ensure the document does not contradict the canonical architecture or another approved contract.
8. **Review:** present findings, trade-offs, unresolved questions and acceptance evidence.
9. **Close:** mark reviewed/approved only when the gate is met; otherwise leave the batch open.
10. **Proceed:** begin the next batch only after closure or an explicit decision to carry a named blocker forward.

Architecture documentation batches are read-only with respect to application behavior. Any implementation change must be a separate, explicitly scoped batch.

## 10. Evidence and readiness vocabulary

The project must keep these states separate:

- **Proposed:** design idea, not yet supported by implementation evidence.
- **Declared:** metadata or registration exists.
- **Executable:** callable handler and input/output boundary exist.
- **Structurally tested:** shape, validation, boundary and failure tests pass.
- **Independently verified:** a separately implemented oracle or suitable external reference supports the result within a declared scope.
- **Expert reviewed:** a qualified reviewer assessed the specified capability/version.
- **Production authorized:** required governance and release approvals are recorded.
- **Production observed:** deployed behavior has been checked in the target environment.

Do not use a generic `verified=true` label to conceal which evidence was actually collected. Verification is capability- and version-specific.

## 11. Existing documentation reconciliation

The repository already contains relevant documents under `docs/`, including:

- `docs/SUBJECT_FIRST_ENGINE_ARCHITECTURE.md`
- `docs/AUTONOMOUS_TEACHING_INTELLIGENCE_CONTRACT.md`
- `docs/AUTONOMOUS_TEACHING_SYSTEM_BLUEPRINT.md`
- `docs/ADAPTIVE_CAPABILITY_RUNTIME.md`
- `docs/SUBJECT_ENGINE_EXECUTION_MATRIX.md`
- `docs/SUBJECT_ENGINE_BATCH_STATUS.md`
- `docs/CROSS_SUBJECT_DIAGNOSTIC_REASONING.md`
- `docs/TEACHING_SEQUENCE_ARCHITECTURE.md`
- `docs/SHARED_LEARNING_ANALYTICS.md`
- `docs/MINDLOOM_SYSTEM_FAILURE_AUDIT.md`

These files are evidence and prior work, not automatically canonical. Some use a different six-layer grouping or describe partial implementation. During the relevant batch, each will be reviewed and classified as:

- reusable and compatible;
- reusable after correction;
- historical evidence only;
- superseded by an approved architecture decision; or
- conflicting and requiring explicit resolution.

Do not copy them wholesale into this directory. Do not silently rewrite or delete them. The new architecture documents must cite exact paths and explain reconciliation decisions. The six primary components and four cross-cutting responsibilities in this plan are the working baseline unless an evidence-backed decision is explicitly approved to change them.

## 12. Known risks to address during the programme

| Risk | Required treatment |
|---|---|
| Registry count mistaken for real capability coverage | Audit each engine and capability from executable source and independent evidence |
| Multiple capability catalogues drift apart | Identify one authoritative contract source and migration path |
| Global Core route bypasses subject engines | Trace actual request paths and define one governed routing boundary |
| Shared tools duplicated inside engines | Define ownership and composition rules; remove duplication only after usage review |
| Lazy dependency metadata mistaken for runtime readiness | Verify import, native loading, adapter execution and target-platform behavior separately |
| Model self-critique called independent verification | Require a genuinely independent oracle/reference or label evidence weaker |
| Autonomy gains excessive authority | Separate proposal, execution permission and human release authorization |
| Learner profile over-inference | Track provenance, uncertainty, consent, correction and data minimization |
| Teaching output becomes generic answer/slide dump | Define pedagogical step, board and narration contracts with learner interaction |
| Low-cost deployment becomes a false scale promise | Benchmark real limits; use bounded queues/workers and graceful degradation |
| Existing documents conflict | Reconcile explicitly through the relevant batch and ADRs |

## 13. Completion criteria for architecture finalization

The architecture programme is complete only when:

- all six primary component contracts and four cross-cutting responsibilities are reviewed and approved;
- Global Core execution, failure and recovery paths are explicit;
- all 25 Subject Engines have a source-backed inventory and consistent integration contract;
- shared capability ownership and cross-engine composition are defined;
- runtime resource and security boundaries are measurable;
- verification levels are tied to appropriate independent evidence;
- autonomy cannot expand permissions or authorize its own release;
- learner intelligence and teaching delivery contracts meet privacy, accessibility and pedagogy requirements;
- evaluation, observability, release and rollback gates are documented;
- all conflicting prior documents are reconciled or explicitly marked unresolved;
- every material decision has a rationale and traceable evidence;
- no design claim is presented as implementation or production proof.

Architecture finalization does not itself mean all 25 engines are implemented. The subsequent engine implementation programme must use the approved contracts and independently verify real domain capabilities.

## 14. Current batch record

### Batch 0 — Architecture baseline and documentation governance

- **Status:** DOCUMENTED on the documentation branch; owner review pending.
- **Repository inspection:** current `main` branch and existing architecture-related documents inspected.
- **Changes in this batch:** architecture documentation workspace and master plan only.
- **Application code changes:** none.
- **Tests run:** none; no executable code changed.
- **Implementation claims:** none.
- **Merge/deployment:** not performed.
- **Open items:** owner acceptance of the baseline and continued reconciliation as each batch starts.

### Batch 1 — Architecture Contract Finalization

- **Status:** DRAFT created; owner review required.
- **Document:** `architecture/01-architecture-contracts.md`.
- **Repository inspection:** Global Core, capability catalogue, subject engine base, router, planner, orchestrator, output/evidence validators, API entry point and related architecture documents inspected on the recorded main baseline.
- **Scope covered:** six primary components, four cross-cutting responsibilities, trust zones, contract envelopes, state ownership, permissions, failure/recovery, observability and architectural gaps.
- **Application code changes:** none.
- **Tests run:** none; documentation-only batch.
- **Merge/deployment:** not performed.
- **Open items:** owner review of contract baseline and decision candidates; Batch 2 must refresh code evidence before execution-flow design.

### Batch 2 — Global Core Execution Architecture

- **Status:** IN_RESEARCH / DRAFT; owner review and formal acceptance pending.
- **Documents:** `architecture/02-global-core-execution-architecture.md`, `architecture/03-policy-runtime-claim-release-review.md`, `architecture/04-runtime-execution-contract.md`, and `architecture/05-claim-verification-and-lesson-release-contract.md`.
- **Scope covered:** source-grounded lifecycle, authorization boundaries, runtime admission/execution contract, claim-level evidence and oracle strategy, conflict handling, risk-tiered lesson release, and current presentation-path observations.
- **Source audit:** the claim auditor is a lexical evidence candidate mechanism, not a truth verifier; the inspected `/api/lesson` path has no claim-level release gate; the frontend has synchronized spoken and written surfaces that must be audited together.
- **Open evidence:** live database/RLS state, repository-wide privileged-call audit, complete renderer/surface inventory, assessment/voice consumer version binding, source policies for every claim family, capability-by-capability oracle readiness, and independent review.
- **Application code changes:** none.
- **Tests run:** none; documentation-only batch.
- **Merge/deployment:** not performed.
- **Implementation claims:** none. No claim is made that all 25 Subjects or their capabilities are verified.

### Batch 3 — Subject Engine Integration Architecture

- **Status:** IN_RESEARCH / DRAFT; owner review and formal acceptance pending.
- **Document:** `architecture/06-subject-engine-integration.md`.
- **Repository inspection:** all 25 engine module declarations were sampled; GlobalCore, demand-driven/source-grounded bases, capability catalogue, shared registry, execution orchestrator, cross-discipline registration, subject-engine documentation and integration tests were inspected.
- **Scope covered:** canonical 25-engine inventory, 14 direct-declaration and 11 shared-registration patterns, capability namespace, typed manifest contract, lifecycle state separation, versioning, lazy dependencies, source-grounded knowledge boundaries, composition and acceptance tests.
- **Key source gaps:** current capability schemas are not typed; resource/timeout/verification metadata are placeholders; shared/subject execution use different paths; `domain_query` and `knowledge_search` currently share a handler; stale engine status documentation conflicts with current source.
- **Open evidence:** complete call-site audit, 55-case oracle classification, dependency graph, manifest cache invalidation, source knowledge multi-process lifecycle, schema/version decisions and independent review.
- **Application code changes:** none.
- **Tests run:** none; documentation-only batch.
- **Merge/deployment:** not performed.
- **Implementation claims:** none. No claim is made that all 25 Subjects are complete or all capabilities independently verified.

### Batch 4 — Capability Runtime Architecture

- **Status:** IN_RESEARCH / DRAFT; owner review and formal acceptance pending.
- **Document:** `architecture/07-capability-runtime-architecture.md`.
- **Existing documents reconciled:** `architecture/04-runtime-execution-contract.md`, `architecture/06-subject-engine-integration.md`, `docs/ADAPTIVE_CAPABILITY_RUNTIME.md`, and `docs/CANONICAL_CAPABILITY_CONTRACT_MIGRATION.md`. No duplicate registry/runtime contract was introduced.
- **Repository inspection:** current branch head `2c928049348faf037d439f07745c72a95ae2173a`; GlobalCore, all 25 Subject module imports, demand-driven base, catalogue, shared registry, orchestrator, source-grounded retrieval, API blocking/background execution, optional dependency groups, Render blueprint and runtime tests inspected.
- **Key findings:** Mathematics module imports SymPy transitively during manifest discovery although SymPy is optional; API blocking work shares Starlette/AnyIO thread capacity; current rate limits are not concurrency admission; voice BackgroundTasks are process-local despite persisted job rows; voice timeout returns while its inner daemon thread may still run; voice key-lock/cache growth is not bounded in inspected code; Piper model assets can download at runtime; audio response size is checked after full file read; local SQLite RAG uses per-instance locks, a 30-second busy timeout and a 5,000-chunk lexical fallback, with no verified cross-instance shared disk; catalogue LRU caches do not provide dynamic operational-state invalidation; no general worker service/manager is declared in the inspected tree.
- **Scope covered:** 25-engine dependency graph, execution classes A–E, multidimensional resource budgets, local versus cross-instance concurrency, authoritative admission, executor adapters, process isolation, durable job leases/fencing, retry/idempotency, manifest cache, deployment constraints, observability and non-dummy tests.
- **Application code changes:** none.
- **Dependencies/database/tests:** unchanged; tests not run because this was a documentation-only batch.
- **Merge/deployment:** not performed.
- **Additional source scan:** all 64 Python files under `src/`, `api/index.py` and operator-only `scripts/grant_admin.py` were scanned for runtime entry points, direct engine calls, thread/process executors, queue primitives and dependency imports. No generic process/thread executor, capability limiter, or worker manager was found; direct low-level calls in tests are distinguished from the API production path.
- **Open evidence:** complete capability-to-dependency-to-handler map and confirmed callers for graph/retrieval/voice helpers; clean base-environment import proof; actual Render limits and instance count; capability resource benchmarks; cross-instance reservation/queue feasibility; voice-job migration/retention and two-worker recovery proof; RAG persistence topology; cache eviction/resource tests; and independent review.
- **Implementation claims:** none. No worker, isolation, resource limit or durable queue is claimed to exist.

### Batch 5 — Capability Dependency & Readiness Matrix

- **Status:** IN_RESEARCH / DRAFT; owner review and formal acceptance pending.
- **Document:** `architecture/08-capability-dependency-and-readiness-matrix.md`.
- **Repository inspection:** all 25 Subject Engine declarations were reconciled into 14 direct-declaration modules and 11 shared-helper modules; the 1,026-line shared helper, 20 optional dependency groups, library readiness inventory, shared registry, 55-case capability matrix and targeted capability tests were inspected.
- **Inventory result:** 58 domain-specific capability IDs (27 direct + 31 shared-helper), 50 inherited subject-scoped retrieval declarations (two per engine, one shared handler), and three callable shared registry tools.
- **Key findings:** only a small subset of optional scientific packages are demonstrably wired into current Subject Engine handlers; the optional library inventory is discoverability-only; the 55-case matrix omits three declared domain capability IDs (one has a separate direct test); Mathematics still has an eager SymPy import defect; Chemistry RDKit/Cantera targeted test evidence remains open.
- **Scope covered:** per-Subject capability IDs and handlers, actual dependency edges, optional package group versus adapter mapping, test evidence boundaries, unmeasured execution profiles and readiness gaps.
- **Application code/dependencies/database changes:** none.
- **Tests run:** none; documentation-only batch.
- **Merge/deployment:** not performed.
- **Open evidence:** complete repository-wide optional-package import-edge reconciliation, exact handler schema/bounds inventory, Chemistry native adapter verification, independent oracle implementation, resource benchmarks and independent review.
- **Implementation claims:** none. No optional group is claimed to be a deployed worker or fully integrated merely because it appears in the readiness inventory.

### Batch 6 — Capability Correctness, Dependency & Resource Evidence

- **Status:** IN_RESEARCH / DRAFT; owner review and formal acceptance pending.
- **Document:** `architecture/09-capability-correctness-dependency-resource-evidence.md`.
- **Baseline:** branch `docs/mindloom-architecture-plan`, source baseline commit `31f4ab660ee5e29687e2217ecb0140e87c10d1fc`; the document itself was added in commit `3f3d5a04d8605bde3ffa8d970dfa9a3b9644bc33`.
- **Repository inspection:** refreshed branch/tree; reviewed the existing 58-capability inventory, common 55-case matrix, cross-discipline tests, subject-engine tests and targeted Chemistry, Statistics, Mathematics, ICT, Physics, Astronomy, Biology and Python static-analysis handlers.
- **Test-reference result:** 55 unique domain capability IDs appear in the common execution matrix; all 31 shared-helper IDs are referenced in the dedicated cross-discipline test module; `one_sample_t_test` has a separate direct-engine test; `molecule_analysis` and `chemical_equilibrium` lack dedicated capability tests in the targeted audit.
- **Correctness result:** existing expected-value and contract tests are useful, but no canonical per-capability independent oracle registry or reproducible oracle-run evidence was established. No oracle status is promoted from test presence.
- **Dependency/resource result:** confirmed selected source edges for SymPy, RDKit, ChemPy, Cantera, SciPy, NumPy and optional spaCy; Mathematics has an eager SymPy import path; English text profiling can load a caller-selected installed spaCy model during a request; several handlers have source-level input bounds, but CPU, peak RSS, target-runtime latency and concurrency profiles remain unmeasured for all 58. All 20 optional groups were classified as integrated, partial, inventory-only or requiring a separate repository path audit; declared worker labels are not evidence of deployed workers.
- **Scope covered:** independent-oracle strategy by capability family, test-reference coverage, source-confirmed input bounds, dependency readiness distinctions, provisional execution classes, risk-tier release gates and evidence-driven Runtime Admission sequence. A follow-up handler pass confirmed additional hard bounds for symbolic math, AST analysis, geography polygons, DNA, Boolean expressions and chemistry reaction balancing; it also found a request-triggered spaCy model-loading risk in English text profiling and confirmed the outer registry schema is only required-field presence, not full typed/bounded validation.
- **Application code/dependencies/database/tests:** unchanged; no tests run; no resource benchmarks run.
- **Merge/deployment:** not performed.
- **Open evidence:** remaining non-capability repository import/call-site graph (notably document/OCR, rendering, accessibility and audio paths), exact schema/bounds review for every handler, Chemistry native adapter tests on target image, independent oracle corpus, benchmark harness/data, and final capability-by-capability execution class.
- **Implementation claims:** none. All 58 remain uncertified for production by this audit.

### Batch 7 — Direct Capability Handler Contracts

- **Status:** IN_RESEARCH / DRAFT; owner review and formal acceptance pending.
- **Document:** `architecture/10-direct-capability-handler-contracts.md`.
- **Scope:** source-level contracts for all 27 direct capability IDs, exact handler mappings, declared keys versus actual validation, output fields, complexity and oracle requirements.
- **Key findings:** required-field validation is presence-only; Python AST node cap is post-parse; English accepts request-selected spaCy model loading; Chemistry native/iterative solver risks; Statistics aggregate limits; DNA/output amplification; Ohm's law conditional-field mismatch.
- **Application code/dependencies/database/tests:** unchanged; no tests or benchmarks run.
- **Merge/deployment:** not performed.
- **Open evidence:** target-image dependency probes, independent oracle implementation/runs, measured resource benchmarks and formal review.
- **Production status:** all 27 remain uncertified.

### Batch 8 — Shared-Helper Capability Contracts & Complexity Audit

- **Status:** IN_RESEARCH / DRAFT; owner review and formal acceptance pending.
- **Document:** `architecture/11-shared-helper-capability-contracts.md`.
- **Repository inspection:** all 31 functions in `cross_discipline_capabilities.py`, shared numeric/text validators, canonical registration map and all 11 delegating Subject Engine modules.
- **Scope:** exact required keys, handler-level bounds, nested schemas, output cardinality, formula conventions, complexity and independent-oracle requirements for all 31 shared-helper capabilities.
- **Key findings:** categorical crosstab can construct a dense 100-million-cell output matrix from a 10,000-record input under its current cardinality rules; Cronbach alpha permits up to two million matrix cells; D'Hondt can perform about one million quotient comparisons and emits up to 10,000 allocation rows; Gini sorts up to 100,000 values; numeric magnitude and output-byte caps are incomplete.
- **Application code/dependencies/database/tests:** unchanged; no tests or benchmarks run.
- **Merge/deployment:** not performed.
- **Open evidence:** document/OCR, visualization/rendering, accessibility/sanitization and audio/voice repository path audit; target image dependency probes; independent oracle corpus; benchmark measurements.
- **Production status:** all 31 remain uncertified; resource profiles unmeasured.

### Batch 9 — Non-Capability Subsystem Import, Call-Site & Runtime Boundary Audit

- **Status:** IN_RESEARCH / DRAFT; owner review and formal acceptance pending.
- **Document:** `architecture/12-subsystem-import-callsite-runtime-audit.md`.
- **Repository inspection:** recursive repository tree; API routes and imports; Render blueprint; document/OCR/RAG/local ingestion modules; GlobalCore and EngineRegistry; graph/diagram/HTML renderers; voice engine, job routes and rate limits; base and optional requirements.
- **Key findings:** GlobalCore health advertises eight shared capability labels while the separate EngineRegistry contains three actual definitions; no document-upload/OCR route was found in the inspected API surface; OCR remains callback-only; RAG uses local SQLite with no persistent disk declared in Render blueprint; VoiceEngine timeout returns without killing its inner daemon thread, per-content locks/cache have no demonstrated eviction, and BackgroundTasks runs in the API process; graph rendering uses SymPy parse_expr after a narrow allowlist; legacy LessonPlayer has an innerHTML sink requiring taint review and a CDN script without SRI.
- **Dependency status:** Render blueprint installs requirements.txt only; optional groups are not installed by that build command. Optional package declarations are not evidence of import adapters or workers.
- **Application code/dependencies/database/tests:** unchanged; no tests or benchmarks run.
- **Merge/deployment:** not performed.
- **Open evidence:** 58-row oracle tracker, benchmark protocol and measurements, complete repository-wide optional-import proof, target deployment probes, and explicit legacy callsite reachability proof.
- **Production status:** no subsystem or capability is certified by this audit.

### Batch 10 — Canonical 58-Capability Oracle Tracker & Benchmark Protocol

- **Status:** IN_RESEARCH / DRAFT; owner review and formal acceptance pending.
- **Document:** `architecture/13-oracle-tracker-and-benchmark-protocol.md`.
- **Scope:** all 58 domain capability IDs; independent oracle strategy, existing test-reference state, oracle lifecycle states, benchmark profiles, raw measurement schema and admission gates.
- **Key findings:** 58 oracle rows are now tracked; 55 IDs have common-matrix test references, all 31 shared IDs have a dedicated test module reference, one_sample_t_test has a separate direct test, and molecule_analysis/chemical_equilibrium lack dedicated capability tests in the targeted audit. None is promoted to an independent oracle pass.
- **Benchmark design:** cold/warm, representative, max-valid, pathological-valid, invalid-near-boundary, concurrency, cancellation, recovery and output-amplification profiles; capture wall/CPU/RSS/input/output/cache/termination evidence.
- **Application code/dependencies/tests/benchmarks:** unchanged; no oracle or benchmark executed.
- **Merge/deployment:** not performed.
- **Production status:** all 58 remain unverified for independent correctness and unmeasured for target resource profiles.

### Batch 11 — Test Reference, Fixture Quality & Oracle Gap Reconciliation

- **Status:** IN_RESEARCH / DRAFT; owner review and formal acceptance pending.
- **Document:** `architecture/14-test-reference-and-oracle-gap-audit.md`.
- **Scope:** exact test-function map for all shared helper tests and targeted direct/subsystem tests; assertion strength, fixture quality and independent-oracle gaps.
- **Key findings:** the 55-case matrix is smoke execution, not numerical correctness; shared helpers have dedicated assertion tests but no pinned independent reference provenance; Geography tests assert success without numeric geodesic values; reaction balance is smoke-only; molecule analysis and chemical equilibrium lack dedicated tests; Python AST, crosstab, Cronbach, voice cancellation and browser E2E stress cases are missing.
- **Tests/benchmarks:** no tests or benchmarks run in this batch.
- **Application code/dependencies/database:** unchanged.
- **Merge/deployment:** not performed.
- **Production status:** no capability certified by source-level test references.

### Batch 12 — CI Workflow, Test Environment & Benchmark Checkpoint Audit

- **Status:** IN_RESEARCH / DRAFT; owner review and formal acceptance pending.
- **Document:** `architecture/15-ci-test-environment-and-benchmark-checkpoint-audit.md`.
- **Scope:** GitHub Actions trigger/job topology, Python dependency parity, frontend Chromium mocks, live topic benchmark semantics, checkpoint reuse and deployment-documentation consistency.
- **Key findings:** Python CI installs optional science-core and pypdf packages absent from Render base requirements; Playwright uses a real browser but mocks backend and Audio; live topic benchmark explicitly records subject_engine_executed_for_lesson=false and concurrency=1; checkpoint identity omits source/model/prompt/schema/evaluator digests and can reuse stale mechanically valid cases.
- **Workflow execution:** none; source inspection only.
- **Application code/dependencies/workflows/tests:** unchanged.
- **Merge/deployment:** not performed.
- **Production status:** CI source configuration is not proof of a successful current run or target-image parity.

### Batch 13 — Capability Evidence Dashboard Schema & Release-Gate State Machine

- **Status:** IN_RESEARCH / DRAFT; owner review and formal acceptance pending.
- **Document:** `architecture/16-capability-evidence-dashboard-and-release-gates.md`.
- **Scope:** canonical 58-capability identity, 19 independent evidence gates, append-only evidence runs, freshness invalidation, computed eligibility and shadow/canary/production state transitions.
- **Key principle:** unknown evidence blocks eligibility; registration, smoke success, dependency discovery and a single health flag cannot substitute for independent correctness/resource/security evidence.
- **Implementation:** not started; proposed schema/dashboard only.
- **Application code/dependencies/database/tests:** unchanged.
- **Merge/deployment:** not performed.
- **Production status:** no capability marked eligible or approved.

### Batch 14 — Architecture Contradiction Register & Cross-Document Reconciliation

- **Status:** IN_RESEARCH / DRAFT; owner review pending.
- **Document:** `architecture/17-architecture-contradiction-register.md`.
- **Scope:** cross-document reconciliation of architecture ownership, counts, dependency groups, test evidence, health/registry semantics, deployment topology and batch status.
- **Resolved documentation defects:** master plan status/version and duplicated change-log structure normalized; stale README Batch 7 open-evidence summary updated; optional dependency count corrected from 16 to 20; reaction_balance test status clarified.
- **Remaining high-impact decisions:** registry-derived health, public document/OCR ingestion and OCR worker, voice hard cancellation/dedicated worker, durable RAG storage, parser/native isolation, CI target-image parity and Vercel/Render topology.
- **Application code/dependencies/tests/database:** unchanged.
- **Merge/deployment:** not performed.
- **Production status:** all batches remain IN_RESEARCH / DRAFT; no capability is production-approved.

### Batch 15 — Architecture Owner Decision Brief

- **Status:** IN_RESEARCH / DRAFT; no owner decision approved.
- **Document:** `architecture/18-owner-decision-brief.md`.
- **Scope:** options, trade-offs, recommended directions and dependencies for health registry, optional ingestion/OCR, voice execution, durable storage, parser/native isolation, legacy rendering, CI parity, deployment topology and claim verification.
- **Recommendations:** use the existing canonical catalogue rather than add a registry; keep upload optional/simple; use bounded supervised execution only where benchmarks justify it; prefer durable storage already available; avoid vector infrastructure and worker fleets until required by evidence.
- **Owner decisions:** D01–D10 remain NEEDS_OWNER_CONFIRMATION.
- **Application code/dependencies/tests/database:** unchanged.
- **Merge/deployment:** not performed.
- **Production status:** no architecture option or capability approved for production.

### Batch 16 — API Lesson Execution Call Graph & Capability Reachability Audit

- **Status:** IN_RESEARCH / DRAFT; owner review pending.
- **Document:** `architecture/19-api-lesson-execution-and-capability-reachability.md`.
- **Scope:** actual /api/lesson route from QuestionRouter through TaskPlanner, CapabilityCatalog, ExecutionOrchestrator, EngineRegistry/GlobalCore, EngineOutputValidator and AIEngine.
- **Key findings:** 16/58 domain capability IDs are both routeable and output-allowlisted; six direct IDs are routeable but validator-blocked; five direct IDs are absent from QuestionRouter; all 31 shared helpers are absent from QuestionRouter contracts; 22 knowledge_search contracts are not output-allowlisted.
- **Runtime gap:** orchestration and manifest-hash binding exist, but full document 04 Runtime Admission (typed schema, authorization receipt, resource reservation, dependency readiness, isolation and hard cancellation) is not integrated into the API handler path.
- **Tests:** common matrix calls GlobalCore directly; no dedicated ExecutionOrchestrator integration test file found in inspected test tree.
- **Application code/tests/dependencies/database:** unchanged.
- **Merge/deployment:** not performed.
- **Production status:** manifest presence is not learner-facing reachability; no new capability is certified.

### Batch 17 — Canonical Route & Output-Validation Contract Matrix

- **Status:** IN_RESEARCH / DRAFT; owner review pending.
- **Document:** `architecture/20-route-and-output-validation-matrix.md`.
- **Scope:** exact 58 capability routeability/validator intersection, input key contracts, validation strength and test references; plus all 50 inherited retrieval declarations.
- **Key findings:** 16 direct capabilities are routeable and allowlisted; six are routeable but validator-blocked; five direct capabilities and all 31 shared helpers are not routeable; 22 knowledge_search contracts are not allowlisted; explicit subject selection overwrites the route to domain_query.
- **Implementation:** no route, schema, validator or API code changed.
- **Production status:** no expanded learner-facing capability claim is justified.

### Batch 18 — Final Lesson Claim, Verification & Learner-Visible Release Audit

- **Status:** IN_RESEARCH / DRAFT; owner review pending.
- **Document:** `architecture/21-lesson-claim-and-release-path-audit.md`.
- **Scope:** end-to-end status flow from EngineOutputValidator through prompt, final lesson normalization, API response, frontend rendering, persistence and ClaimEvidenceAuditor.
- **Key findings:** needs_review warning is a prompt instruction, not a post-generation invariant; frontend does not render engine_execution release metadata; lesson persistence omits execution evidence; ClaimEvidenceAuditor is not called by /api/lesson and only produces lexical overlap candidates; _model remains in the lesson object despite a comment saying model details are not returned/persisted.
- **Implementation:** no prompt, API, UI, schema, database or test changes.
- **Production status:** final lesson claim-release gate remains incomplete.

### Batch 19 — First Safe Vertical Slice Plan: Linear Kinematics

- **Status:** IN_RESEARCH / DRAFT; implementation not authorized.
- **Document:** `architecture/22-linear-kinematics-vertical-slice-plan.md`.
- **Candidate:** physics:linear_kinematics — already routeable/allowlisted, deterministic, low-dependency and internally recomputed.
- **Scope:** one capability end-to-end; no new Subject Engine, no new dependency and no bulk activation.
- **Required evidence:** typed input/output schema, independent Decimal oracle, Runtime Admission, API orchestration test, post-generation release validation, learner-visible status and privacy-reviewed persistence.
- **Application code/tests/dependencies/database:** unchanged.
- **Merge/deployment:** not performed.
- **Production status:** candidate only; no capability promotion.

### Batch 20 — Linear Kinematics File-Level Impact & Rollback Review

- **Status:** IN_RESEARCH / DRAFT; implementation not authorized.
- **Document:** `architecture/23-linear-kinematics-file-impact-and-rollback-review.md`.
- **Scope:** exact source symbols/digests, existing test functions, proposed new test files, shared-code impact, Supabase persistence constraint and rollback boundary.
- **Additional finding:** validator checks final velocity/displacement only; average velocity/equations/assumption remain unchecked. ready_with_checks has independent_truth_verification=false, while explicit AI disclaimer logic triggers only for needs_review.
- **Persistence:** current lesson_content JSONB cap is 256 KiB; evidence summary placement needs review.
- **Application code/tests/schema/dependencies/database:** unchanged.
- **Merge/deployment:** not performed.

### Batch 21 — Canonical Capability Contract Metadata Design

- **Status:** IN_RESEARCH / DRAFT; not implemented or approved.
- **Document:** `architecture/24-canonical-capability-contract-metadata-design.md`.
- **Scope:** canonical CapabilitySpec metadata for typed input/output, route contract, verification policy and resource profile; generated projections for catalogue, router, planner, validator and Runtime Admission.
- **Recommendation:** use CapabilitySpec/CapabilityCatalog as one source of truth; do not create a second registry or schema allowlist.
- **Open evidence:** inspect all CapabilitySpec constructors, manifest consumers, exact tests and serialized fixtures before choosing the final type shape.
- **Application code/tests/dependencies/database:** unchanged.
- **Merge/deployment:** not performed.

### Batch 22 — CapabilitySpec Constructor & Manifest Consumer Compatibility Audit

- **Status:** IN_RESEARCH / DRAFT; no code change authorized.
- **Document:** `architecture/25-capabilityspec-compatibility-audit.md`.
- **Scope:** 14 direct-declaration modules, 11 shared-helper delegators, inherited SourceGroundedSubjectEngine declarations, central helper registration, CapabilityCatalog consumers and manifest tests.
- **Key finding:** 108 Subject Engine CapabilitySpec instances (58 domain-specific + 50 inherited retrieval) plus three separate EngineRegistry tools.
- **Compatibility:** inspected constructors support appending optional metadata after version; repository-wide automated grep remains mandatory before implementation.
- **Application code/tests/dependencies/database:** unchanged.
- **Merge/deployment:** not performed.

### Batch 23 — Pydantic v2 Contract Reuse Decision

- **Status:** IN_RESEARCH / DRAFT; not implemented or approved.
- **Document:** `architecture/26-pydantic-contract-reuse-decision.md`.
- **Scope:** assess existing Pydantic v2 dependency for canonical input/output models, JSON Schema projection, strict validation and shared route/planner/validator consumption.
- **Recommendation:** reuse Pydantic v2; no new schema package; keep independent oracle, authorization, resource admission and release policy separate.
- **Open evidence:** exact linear_kinematics model contract, strict number semantics, schema serialization and target validation overhead.
- **Application code/tests/dependencies/database:** unchanged.
- **Merge/deployment:** not performed.

### Batch 24 — Linear Kinematics Pydantic Contract & JSON Schema Projection

- **Status:** IN_RESEARCH / DRAFT; not implemented or approved.
- **Document:** `architecture/27-linear-kinematics-pydantic-contract.md`.
- **Scope:** proposed strict Pydantic v2 input/output models, SI unit metadata, t=0 nullable average velocity, cross-field checks and JSON Schema projection.
- **Technical finding:** constrained int|float union emitted a non-standard ge keyword in an exploratory Pydantic 2.13.5 schema; float with strict=False plus explicit before-validator produced standard number/minimum and rejected bool/string/non-finite.
- **Open evidence:** target Pydantic version, magnitude bounds, non-SI conversion policy and Decimal tolerance.
- **Application code/tests/dependencies/database:** unchanged.
- **Merge/deployment:** not performed.

### Batch 25 — Linear Kinematics Independent Oracle & Tolerance Policy

- **Status:** IN_RESEARCH / DRAFT; no repository tests added or run.
- **Document:** `architecture/28-linear-kinematics-oracle-tolerance-policy.md`.
- **Scope:** Fraction/Decimal exact reference arithmetic, gamma_n floating-point error bounds, fixed vectors, metamorphic properties and invalid/underflow/overflow boundaries.
- **Exploratory result:** 100,000 mathematical samples in non-production ranges passed the proposed tolerance; this is not a repository test or target benchmark.
- **Open evidence:** educational magnitude/time bounds and underflow policy.
- **Application code/tests/dependencies/database:** unchanged.
- **Merge/deployment:** not performed.

### Batch 26 — QuestionRouter Grounding, Quantity Semantics & Unit Safety Audit

- **Status:** IN_RESEARCH / DRAFT; no routing code changed.
- **Document:** `architecture/29-question-router-unit-grounding-audit.md`.
- **Scope:** QuestionRouter contract prompt, numeric grounding algorithm, field/unit association, semantic defaults, sign handling, Bengali/English units and global-tool claims.
- **Key findings:** numeric-presence check does not prove field association; units are not validated/converted; “from rest” zero is not grounded; deceleration sign is not verified; OCR/document/diagram prompt claims exceed actual EngineRegistry registrations.
- **Recommendation:** quantity evidence with exact source spans/units, deterministic conversion/semantic rules, and prompt tool descriptions generated from actual registrations.
- **Application code/tests/dependencies/database:** unchanged.
- **Merge/deployment:** not performed.

### Batch 27 — QuantityEvidence & Deterministic Unit-Normalization Contract

- **Status:** IN_RESEARCH / DRAFT; no parser or route code changed.
- **Document:** `architecture/30-quantity-evidence-and-unit-normalization.md`.
- **Scope:** source-span quantity mentions, field assignments, dimension validation, exact rational unit conversion, semantic aliases and route-evaluation corpus metrics.
- **Recommendation:** the model proposes mention-to-field mapping; deterministic parser/normalizer validates unit, dimension, sign and source evidence before Pydantic admission.
- **Open evidence:** labelled English/Bangla corpus, approved unit conversions and semantic-rule review.
- **Application code/tests/dependencies/database:** unchanged.
- **Merge/deployment:** not performed.

### Batch 28 — Quantity Grounding Evaluation Corpus Specification

- **Status:** IN_RESEARCH / DRAFT; no corpus/test files created.
- **Document:** `architecture/31-quantity-grounding-evaluation-corpus.md`.
- **Scope:** 200-case English/Bangla quantity-grounding corpus, dual annotation, adjudication, source spans, field/unit/sign labels, hard negatives and metrics.
- **Safety gates:** zero false accepts for wrong dimensions, unsupported units, invented values, unapproved conversions and wrong-sign adjudicated cases.
- **Open decision:** SI-only initial slice vs approved minimal rational conversions.
- **Application code/tests/dependencies/database:** unchanged.
- **Merge/deployment:** not performed.

### Batch 29 — Linear Kinematics Unit Conversion & Semantic Rule Catalogue

- **Status:** IN_RESEARCH / DRAFT; owner/domain review pending.
- **Document:** `architecture/32-kinematics-unit-and-semantic-rule-catalogue.md`.
- **Scope:** exact rational conversion set, English/Bangla unit aliases, semantic zero/sign rules and unsupported inverse-kinematics boundary.
- **Recommendation:** small deterministic unit table; no new dependency; no LLM unit conversion.
- **Open review:** approved conversion set, Bangla aliases and one-dimensional sign convention.
- **Application code/tests/dependencies/database:** unchanged.
- **Merge/deployment:** not performed.

### Batch 30 — Linear Kinematics Runtime Validation Gap & Evidence Reconciliation

- **Status:** IN_RESEARCH / DRAFT; source audit only; no tests executed.
- **Document:** `architecture/33-linear-kinematics-runtime-validation-gap-audit.md`.
- **Scope:** reconciles the independent oracle/tolerance proposal with the real PhysicsEngine handler, EngineOutputValidator, ExecutionOrchestrator and existing tests.
- **Critical finding:** current validator performs same-formula float recomputation, not independent Fraction/Decimal verification; successful kinematics numeric checks bypass generic output-structure validation; average velocity, echoed inputs, equations and assumption are not validated.
- **Evidence status:** handler and basic tests exist; independent oracle and full output schema enforcement do not.
- **Application code/tests/dependencies/database:** unchanged; no tests run.
- **Merge/deployment:** not performed.

### Batch 31 — Linear Kinematics Learner-Visible Release Path & API/UI Reconciliation

- **Status:** IN_RESEARCH / DRAFT; source audit only; no tests run.
- **Document:** `architecture/43-linear-kinematics-learner-visible-release-audit.md`.
- **Scope:** re-audited QuestionRouter/subject override, ExecutionOrchestrator, AIEngine context/prompt/normalization, API response/persistence, Next.js lesson state/rendering and lesson-context tests.
- **Critical findings:** explicit UI subject can replace a router-selected deterministic capability with domain_query; ready_with_checks does not trigger the needs_review-only independent-verification disclosure; frontend does not render engine release evidence; authenticated persistence stores lesson content without the matching evidence envelope; _model remains in the lesson object.
- **Application code/tests/dependencies/database:** unchanged; no tests run.
- **Merge/deployment:** not performed.

### Batch 32 — Linear Kinematics End-to-End Release State Machine & Failure Contract

- **Status:** IN_RESEARCH / DRAFT; proposed contract, not implemented or approved.
- **Document:** `architecture/44-linear-kinematics-end-to-end-release-state-machine.md`.
- **Scope:** ten ordered gates, monotonic state transitions, per-gate evidence dimensions, failure matrix, release truth table and API/UI/persistence envelope.
- **Core rule:** VERIFIED_WITHIN_SCOPE requires independent oracle evidence bound to exact handler/schema/corpus digests; missing/stale oracle allows provisional disclosure only.
- **Application code/tests/dependencies/database:** unchanged.
- **Merge/deployment:** not performed.

### Batch 33 — Linear Kinematics Release Contract Traceability & Test Impact Matrix

- **Status:** IN_RESEARCH / DRAFT; source/test/migration mapping only; no tests run.
- **Document:** `architecture/45-linear-kinematics-release-traceability-and-test-impact.md`.
- **Scope:** map ten release gates to exact source functions, existing test functions, missing test cases, Supabase JSONB/RLS constraints, shared-code blast radius and reversible implementation slices.
- **Key finding:** current tests prove selected isolated paths and mocked playback, not independent oracle correctness, full output contract, final learner disclosure, UI release state or evidence persistence.
- **Application code/tests/dependencies/database:** unchanged.
- **Merge/deployment:** not performed.

### Batch 34 — Linear Kinematics Domain Decision Register & Approval Boundaries

- **Status:** IN_RESEARCH / DRAFT; no owner decisions recorded.
- **Document:** `architecture/46-linear-kinematics-domain-decision-register.md`.
- **Scope:** 14 decisions across physical input scope, precision, unit/sign semantics, oracle execution, provisional display, guest privacy and persistence.
- **Key distinction:** owner/domain decisions, non-negotiable engineering invariants and evidence-gated numeric parameters are separated; no magnitude limits or tolerances are guessed.
- **Application code/tests/dependencies/database:** unchanged.
- **Merge/deployment:** not performed.

### Batch 35 — Linear Kinematics Canonical Schema, Release Envelope & Error Taxonomy

- **Status:** IN_RESEARCH / DRAFT; target-generated schemas not available and owner decisions remain open.
- **Document:** `architecture/38-linear-kinematics-canonical-schema-and-release-envelope.md`.
- **Scope:** QuantityEvidence, strict Pydantic input/output, OracleEvidence, server-owned LessonReleaseEnvelope, stable error taxonomy, version/digest rules and golden fixture requirements.
- **Open blockers:** magnitude bounds, decimal semantics, conversion/alias approval, sign convention, oracle frequency, provisional display and guest retention.
- **Application code/tests/dependencies/database:** unchanged.
- **Merge/deployment:** not performed.

### Batch 36 — Pre-Implementation Contract Consistency & Threat-Model Review

- **Status:** IN_RESEARCH / DRAFT; review only; no tests run.
- **Document:** `architecture/39-linear-kinematics-contract-consistency-and-threat-review.md`.
- **Scope:** reconcile QuantityEvidence field/offset names, release-state enums, numeric grounding trust boundaries, output/serialization amplification, request idempotency, stale evidence and data privacy.
- **Critical blockers:** canonical field/enum registry, full output validation before oracle checks, independent oracle evidence, and preserving compatible deterministic route selection.
- **Application code/tests/dependencies/database:** unchanged.
- **Merge/deployment:** not performed.

### Batch 37 — Canonical Linear Kinematics Contract Baseline & Pre-Coding Approval Package

- **Status:** IN_RESEARCH / DRAFT; not approved for implementation.
- **Document:** `architecture/40-linear-kinematics-canonical-contract-baseline.md`.
- **Scope:** canonical QuantityEvidence fields, Pydantic input/output models, OracleEvidence tuple, release envelope/enums, error taxonomy, request identity/idempotency and requirements-to-evidence mapping.
- **Resolution:** this baseline is the latest proposed naming/state contract; earlier drafts remain historical and are not deleted.
- **Application code/tests/dependencies/database:** unchanged.
- **Merge/deployment:** not performed.

### Batch 38 — Linear Kinematics Adversarial Acceptance Matrix & State-Transition Challenge

- **Status:** IN_RESEARCH / DRAFT; test design only; no tests created or run.
- **Document:** `architecture/41-linear-kinematics-adversarial-acceptance-matrix.md`.
- **Scope:** 44 adversarial route/quantity/schema/output/lesson/API/privacy scenarios, numerical/metamorphic property groups, release-state challenges and zero-false-accept gates.
- **Acceptance principle:** unsafe quantity mappings, malformed outputs, false disclosures and stale evidence must have zero false accepts; overall accuracy cannot mask these failures.
- **Application code/tests/dependencies/database:** unchanged.
- **Merge/deployment:** not performed.

### Batch 39 — Linear Kinematics Owner Approval Brief & Controlled Implementation Gate

- **Status:** IN_RESEARCH / DRAFT; owner decisions not recorded; implementation not authorized.
- **Document:** `architecture/42-linear-kinematics-owner-approval-brief.md`.
- **Scope:** owner/domain decisions, mandatory engineering invariants, five scoped implementation slices, test/evidence requirements, rollback controls and separate implementation/merge/deployment approvals.
- **Current decision:** architecture is ready for owner review only; no coding, merge or deployment approval is inferred.
- **Application code/tests/dependencies/database:** unchanged.
- **Merge/deployment:** not performed.

### Batch 40 — Linear Kinematics Learner-Visible Release Envelope & Numeric Claim Binding

- **Status:** IN_RESEARCH / DRAFT; not implemented or approved.
- **Document:** `architecture/35-kinematics-learner-release-envelope.md`.
- **Scope:** server-owned release envelope, canonical calculation object, numeric claim references, post-generation checks, API/UI/persistence contract.
- **Key finding:** model instructions do not bind every displayed numeric claim to a canonical result; structured result references are required.
- **Application code/tests/schema/database:** unchanged.
- **Merge/deployment:** not performed.

### Batch 41 — Lesson API Payload Budgets, Persistence Size & Evidence Retention Audit

- **Status:** IN_RESEARCH / DRAFT; no limits changed or benchmarks run.
- **Document:** `architecture/36-lesson-api-payload-and-retention-audit.md`.
- **Scope:** request/response byte limits, AI output normalization, Supabase JSONB cap, evidence-envelope budget and privacy retention.
- **Key findings:** no explicit API request body byte cap was found; the 6,000-character question limit applies after body parsing; lesson_content has a 262,144-byte cap and requires preflight sizing.
- **Candidate budgets:** 64 KiB lesson request, 16 MiB voice request, 200 KiB persisted lesson with 8 KiB evidence target; all provisional and unmeasured.
- **Application code/tests/schema/database:** unchanged.
- **Merge/deployment:** not performed.

### Batch 42 — Lesson Persistence Failure Semantics, Idempotency & Response Recovery

- **Status:** IN_RESEARCH / DRAFT; no persistence behavior changed.
- **Document:** `architecture/37-lesson-persistence-failure-and-idempotency.md`.
- **Critical finding:** lesson-session insert and activity-event insert are separate writes; telemetry failure can return 5xx after session creation, leaving the client without a session ID and enabling duplicate retries. The representation response may echo full lesson_content.
- **Recommendation:** decouple lesson delivery from secondary telemetry, add request idempotency, return narrow session metadata and preserve the generated lesson if save fails.
- **Application code/tests/schema/database:** unchanged.
- **Merge/deployment:** not performed.

### Batch 43 — QuantityEvidence JSON Contract, Corpus Record Shape & Unicode Collision Audit

- **Status:** IN_RESEARCH / DRAFT; schema/corpus proposal only; no parser or dataset created.
- **Document:** `architecture/34-quantity-evidence-json-and-unicode-contract.md`.
- **Scope:** machine-readable evidence receipt, JSONL gold-corpus row shape, code-point offset semantics, Bengali/English digit normalization, longest-match unit aliases and collision rejection.
- **Key rule:** preserve original Unicode source text and offsets; normalize only captured tokens and retain a reversible mapping.
- **Open decisions:** Arabic-Indic digit support, comma decimals, scientific notation, mixed Bangla/English aliases and raw-question retention.
- **Application code/tests/schema/database:** unchanged.
- **Merge/deployment:** not performed.

### Batch 44 — Learner Release, API Payload & Persistence Reliability Integration Audit

- **Status:** IN_RESEARCH / DRAFT; source audit only; no limits/tests/database changes.
- **Document:** `architecture/47-release-payload-and-persistence-integration-audit.md`.
- **Scope:** raw request/response limits, AI output bounds, Supabase JSONB size, partial persistence writes, activity telemetry, idempotency and response minimization.
- **Critical findings:** no application raw body-byte cap identified; activity-event failure can return 5xx after session insert; return=representation may echo full lesson_content; no idempotency key exists.
- **Contract correction:** canonical release envelope now separates request_id/idempotency_key, six release states, canonical result/claim references, persistence_status and event_status.
- **Application code/tests/dependencies/database:** unchanged.
- **Merge/deployment:** not performed.

### Batch 45 — FastAPI Request Body Limit Feature & Dependency Compatibility Audit

- **Status:** IN_RESEARCH / DRAFT; official release-note/documentation review only; no dependency/runtime changes.
- **Document:** `architecture/48-fastapi-request-body-limit-compatibility.md`.
- **Finding:** FastAPI release notes identify native configurable request-body limits in 0.164.0; MindLoom declares fastapi>=0.115.0, which does not guarantee the feature.
- **Recommendation:** verify exact CI/Render resolved version and actual enforcement before using max_body_size; otherwise use a tested ASGI/ingress limit.
- **Application code/tests/dependencies/database:** unchanged.
- **Merge/deployment:** not performed.

### Batch 46 — Final Pre-Implementation Readiness, Evidence Checklist & Branch Hygiene

- **Status:** IN_RESEARCH / DRAFT; implementation not authorized.
- **Document:** `architecture/49-linear-kinematics-final-readiness-and-branch-hygiene.md`.
- **Scope:** final evidence matrix, open owner decisions, engineering invariants, implementation exit gates, controlled sequence and branch hygiene.
- **Branch finding:** docs/mindloom-architecture-plan is diverged from main (230 ahead, 53 behind); the 51-file comparison is architecture-only. Use a fresh branch from current main for future implementation after approval.
- **Application code/tests/dependencies/database:** unchanged.
- **Merge/deployment:** not performed.

## 15. Change log

| Version | Change |
|---|---|
| 1.0 | Established the canonical architecture documentation workspace, six-component/four-cross-cutting baseline, sequential work programme, evidence vocabulary and batch gates. |
| 1.1 | Reconciled the Global Core batch documents and separated claim-level lesson release design from future capability-by-capability verification coverage. |
| 1.2 | Added source-reconciled capability runtime architecture: dependency graph, execution placement, admission, resource/concurrency controls, cache and durable-job recovery. |
| 1.3 | Added the 58-capability dependency/readiness inventory and reconciled actual optional package imports with the 20-group discoverability catalogue. |
| 1.4 | Added the capability correctness, dependency and resource evidence matrix; separated test-reference presence from independent oracle verification and measured resource readiness. |
| 1.5 | Added source-grounded contracts for 27 direct capability handlers and recorded parser, model-loading, native-solver, aggregate-complexity and output-amplification gaps. |
| 1.6 | Added source-grounded contracts for all 31 shared-helper handlers and identified crosstab matrix amplification and aggregate matrix/collection risks. |
| 1.7 | Added document/OCR, RAG, rendering, accessibility, voice/audio and deployment-path audit; recorded capability-health/registry mismatch and same-process voice cancellation gaps. |
| 1.8 | Added the canonical 58-row independent-oracle tracker and reproducible benchmark protocol; no oracle or benchmark was run. |
| 1.9 | Reconciled exact test references and classified smoke, expected-value, metamorphic, mocked-integration and missing evidence; confirmed no test run in this batch. |
| 2.0 | Audited CI/test environment and benchmark checkpoint semantics; identified optional-dependency parity and stale cross-version checkpoint reuse gaps. |
| 2.1 | Defined a draft 19-gate evidence dashboard and release state machine with immutable evidence, freshness invalidation and explicit eligibility semantics. |
| 2.2 | Reconciled cross-document contradictions, normalized batch history, corrected the optional dependency group count and recorded unresolved owner/runtime decisions. |
| 2.3 | Prepared an owner decision brief with options and trade-offs for unresolved runtime, ingestion, voice, storage, parser, CI and deployment decisions; none approved. |
| 2.4 | Traced the actual lesson API execution path and reconciled 58 declared capability IDs against QuestionRouter and EngineOutputValidator reachability; documented the missing Runtime Admission integration. |
| 2.5 | Created the canonical route/output-validation matrix for all 58 domain capabilities and 50 inherited retrieval declarations. |
| 2.6 | Traced engine validation warnings through final lesson generation, frontend rendering and persistence; documented the missing enforced learner-visible release state. |
| 2.7 | Prepared a single-capability linear-kinematics vertical slice with an independent Decimal oracle and end-to-end release evidence; no implementation authorized. |
| 2.8 | Completed file-level impact, existing-test and rollback review; identified incomplete average-velocity validation and the ready_with_checks disclosure gap. |
| 2.9 | Designed a single-source CapabilitySpec metadata contract to eliminate router/validator drift without adding another registry. |
| 3.0 | Audited CapabilitySpec constructor patterns and manifest consumers; reconciled 108 Subject Engine declarations and three separate EngineRegistry tools. |
| 3.1 | Selected existing Pydantic v2 as the preferred input/output schema mechanism for the first slice; no new dependency added. |
| 3.2 | Specified the linear-kinematics Pydantic contract and identified a JSON Schema generation pitfall for constrained numeric unions. |
| 3.3 | Defined a Fraction/Decimal oracle and operation-count-based floating-point tolerance policy for linear kinematics; no repository tests run. |
| 3.4 | Audited QuestionRouter quantity grounding and unit semantics; identified wrong-field/unit risks, missing semantic defaults and false global-tool descriptions. |
| 3.5 | Designed QuantityEvidence and deterministic unit normalization so source quantities remain linked to canonical fields and units. |
| 3.6 | Specified a 200-case English/Bangla gold corpus and zero-false-accept safety gates for natural-language quantity grounding. |
| 3.7 | Proposed a small exact-rational unit table and narrow semantic aliases for linear kinematics; no code or dependency added. |
| 4.8 | Added the learner-visible release envelope, canonical calculation object and structured numeric-claim binding requirements. |
| 4.9 | Audited API request/response byte budgets, AI output limits, Supabase JSONB cap and evidence retention; budgets remain provisional. |
| 5.0 | Audited persistence failure sequencing and retry recovery; identified session/event partial-write and duplicate-session risks. |
| 5.1 | Specified machine-readable QuantityEvidence receipts, JSONL corpus records and Unicode/source-span collision rules. |
| 5.2 | Integrated learner release, payload budgets and persistence failure/idempotency evidence; corrected the canonical release envelope and retry contract. |
| 5.3 | Verified FastAPI native request-body limit availability begins at 0.164.0; recorded incompatibility risk with the repository's >=0.115.0 lower bound. |
| 5.4 | Completed the first-slice readiness and branch-hygiene review; implementation remains blocked pending owner decisions and evidence gates. |


## Batch 47 — Linear Kinematics Numerical Domain, Magnitude & Precision Policy Research

- **Status:** IN_RESEARCH / DRAFT; D01 remains OPEN; no numeric endpoints approved.
- **Document:** [50 — Numerical Domain, Magnitude & Precision Policy Research](50-linear-kinematics-numerical-domain-and-precision-policy-research.md).
- **Research result:** one global numeric range and finite-only binary64 validation are insufficient. Separate lexical/resource admission, representation checks, physical-domain profiles and numerical result-quality checks.
- **Evidence:** NIST DLMF floating-point/error/interval arithmetic; Python official float/math/Decimal documentation; NIST SI formatting and uncertainty guidance; regional XI–XII measurement learning outcomes (not a substitute for Bangladesh NCTB approval).
- **Recommendation:** versioned capability-specific educational profile; preserve original numeric token where available; controlled conversion; explicit overflow/underflow/subnormal handling; per-field reviewed physical bounds; operation-specific conditioning/error analysis; separate roundoff, measurement uncertainty and significant-figure reporting.
- **Open gates:** reconcile current Bangladesh NCTB curriculum/grade band; establish sourced realistic value envelope; define lexical/exponent resource budgets; derive operation-specific error bounds; obtain owner/domain approval.
- **Implementation:** none. Documentation-only research; no tests, dependencies, application code, database, merge or deployment changed.


## Batch 48 — Bangladesh Physics Curriculum & Kinematics Numeric-Envelope Research

- **Status:** IN_RESEARCH / DRAFT; D01 remains OPEN; no numeric bounds approved.
- **Document:** [51 — Bangladesh Physics Curriculum & Kinematics Numeric-Envelope Research](51-bangladesh-physics-curriculum-and-kinematics-numeric-envelope.md).
- **Curriculum evidence:** 2026 SSC cohort's rearranged Physics syllabus under National Curriculum 2022; 2025 Class 9–10 science-stream Physics subject structure; 2026 regular HSC full-syllabus notice; Class 9–10 Physics textbook and Bangladesh Open University HSC Unit 2.
- **Numeric evidence:** observed Class 9–10 examples include 60 km/h, 60 miles/hour, 1.5 km/s, 10 km/s orbital-speed discussion and 11,250,000 m/s² derived deceleration; HSC examples include 40 m/s projectile and 300 m/s horizontal speed at 5 km altitude. These are examples, not distributions or policy endpoints.
- **Key architecture result:** curriculum profile and capability/model profile must be separate. The current 1D constant-acceleration capability must not silently accept projectile, circular-orbit or variable-gravity problems by widening its numeric range.
- **Open gates:** compare full official textbook PDF pages; verify 2027 curriculum transition; build source-tagged corpus by model type; obtain Physics teacher review; measure runtime.
- **Implementation:** none. Documentation-only research; no tests, dependencies, application code, database, merge or deployment changed.


## Batch 49 — Bangladesh 2027 SSC Curriculum Version & Textbook Drift Audit

- **Status:** IN_RESEARCH / DRAFT; D01 remains OPEN; no numeric bounds approved.
- **Document:** [52 — Bangladesh 2027 SSC Curriculum Version & Textbook Drift Audit](52-bangladesh-2027-ssc-curriculum-version-and-textbook-drift-audit.md).
- **Primary evidence:** NCTB-hosted Government Cloud Drive PDF confirms the 2027 SSC/equivalent examination uses the full syllabus and defines Physics as 100 marks (75 theory + 25 practical; theory 40 creative + 10 short answer + 25 MCQ).
- **Cohort distinction:** 2026 SSC regular cohort used a rearranged syllabus; 2027 SSC cohort is full syllabus.
- **Unresolved source discrepancy:** independent index reports 2026–2027 Physics textbook as 14 chapters (including “Physics to Save Life”), while the 2026 guide lists 13. The official PDF was not retrieved/page-verified; do not alter canonical taxonomy yet.
- **Architecture recommendation:** curriculum profile must version academic year, exam year/type, curriculum, stream, textbook edition and assessment syllabus independently from capability/model profiles.
- **Implementation:** none. Documentation-only research; no tests, dependencies, application code, database, merge or deployment changed.


## Batch 50 — Kinematics Capability/Model Boundary & Source-Tagged Corpus Mapping

- **Status:** IN_RESEARCH / DRAFT; D01 remains OPEN; no numeric bounds approved.
- **Document:** [53 — Kinematics Capability/Model Boundary & Source-Tagged Corpus Mapping](53-kinematics-capability-model-boundary-and-corpus-mapping.md).
- **Evidence:** OpenStax College Physics/University Physics references for 1D constant acceleration, free fall, projectile motion, circular motion, average velocity and average speed.
- **Boundary:** current vertical slice is 1D straight-line single-interval constant acceleration. Free fall is a conditional specialization; piecewise motion requires segment composition; projectile requires 2D components; circular motion requires vector/radial dynamics; variable acceleration requires integration/ODE; graph interpretation is a separate capability.
- **Semantic guard:** average velocity is signed displacement divided by elapsed time; average speed is total distance divided by elapsed time. Direction reversal can leave displacement correct while making distance-based speed a separate calculation.
- **Architecture recommendation:** shared Physics mathematical kernel plus capability-specific model contracts/adapters; no topic-specific engines and no silent model widening.
- **Open gates:** official 2026–2027 textbook page verification, source-tagged example corpus, owner-approved initial scope, and measured numerical/resource limits.
- **Implementation:** none. Documentation-only research; no tests, dependencies, application code, database, merge or deployment changed.


## Batch 51 — Kinematics Interval, Reversal, Piecewise & Average-Speed Semantics

- **Status:** IN_RESEARCH / DRAFT; D01 remains OPEN; no numeric bounds approved.
- **Document:** [54 — Kinematics Interval, Reversal, Piecewise & Average-Speed Semantics](54-kinematics-interval-reversal-piecewise-and-average-speed-semantics.md).
- **Evidence:** OpenStax definitions of average velocity vs average speed; constant-acceleration and piecewise-segment assumptions; acceleration sign and reversal; Python math.fma version/semantics.
- **Formalization:** elapsed time < 0 invalid; elapsed time = 0 yields zero displacement/final velocity u but undefined average velocity/speed; reversal occurs only when the zero-velocity time lies strictly inside the interval; total path distance splits at the turning point.
- **Piecewise semantics:** segment position/velocity continuity; total displacement and time are summed; whole-event average velocity and average speed use total displacement/path distance divided by total time.
- **Numerical risk:** near-zero endpoint velocity can make reversal classification unstable; exact/reference sign classification and independent oracle required.
- **Recommendation:** do not expose average_speed or piecewise support before the specified acceptance matrix passes; FMA is optional and requires runtime compatibility verification.
- **Implementation:** none. Documentation-only research; no tests, dependencies, application code, database, merge or deployment changed.


## Batch 52 — Linear Kinematics Operation-Specific Error Bounds & Source Audit

- **Status:** IN_RESEARCH / DRAFT; D01 remains OPEN; no numeric bounds approved.
- **Document:** [55 — Linear Kinematics Operation-Specific Error Bounds & Source Audit](55-linear-kinematics-operation-specific-error-bounds-and-source-audit.md).
- **Source:** main branch src/engines/physics_engine.py, blob SHA 532ac1668edc4c65babfef0f270a6125536a85d2.
- **Numerical analysis:** binary64 unit roundoff ε = 2^-53; γ_n = nε/(1−nε); final-velocity normal-range bound γ2(|u|+|aT|); displacement source-order bound γ4(|uT|+|0.5aT²|); average-velocity propagated error; cancellation/conditioning and exact sign classification.
- **Concrete source risk:** numeric token 1e-10000 can convert to 0.0 and pass finite-only checks. The original token is not preserved by the handler.
- **Concrete underflow failure mode:** current expression order computes 0.5*a before multiplying by time. For a=5e-324 and t=1e200, this intermediate rounds to zero and the handler returns zero displacement, whereas exact arithmetic on the same binary64 inputs gives about 2.4703282292062326e76. The returned average velocity also fails the independent identity (u+v)/2.
- **Qualification:** these are adversarial numerical cases, not educational physical inputs. They prove finite-only final checks are insufficient when no explicit domain/resource profile exists.
- **Recommendation:** preserve tokens, detect underflow, derive operation-specific error bounds, use reference-based sign classification, and keep roundoff/measurement/model uncertainty separate.
- **Implementation:** none. Documentation-only research; no tests added/run, no dependencies, application code, database, merge or deployment changed.


## Batch 53 — Scaled Arithmetic, Fraction, Decimal & FMA Strategy Research

- **Status:** IN_RESEARCH / DRAFT; D01 remains OPEN; no production arithmetic strategy approved.
- **Document:** [56 — Scaled Arithmetic, Fraction, Decimal & FMA Strategy Research](56-scaled-arithmetic-fraction-decimal-and-fma-strategy-research.md).
- **Evidence:** Python official Fraction/Decimal/math docs; NIST DLMF exact rational/interval arithmetic; local exploratory microbenchmark.
- **Options compared:** ordinary binary64; scaled binary64 via frexp/ldexp; FMA; Decimal with explicit context; exact Fraction from binary floats or decimal lexemes.
- **Exploratory results:** approximately 0.156 µs float, 2.30 µs scaled float, 1.98 µs FMA+scaled, 8.85 µs Fraction-from-float, 3.0 µs Decimal(50), 10.24 µs Fraction-from-decimal-string. Python 3.13.5 notebook only; not Render or load-test evidence.
- **Recommendation:** Fraction is the leading oracle candidate; scaled float may be a fast path; Decimal is a decimal-intent option with explicit context; FMA is optional and requires runtime compatibility.
- **Open gates:** deployed Python version; Render latency/RSS/concurrency benchmark; raw JSON token preservation; scaled-product error proof; output conversion/underflow contract.
- **Implementation:** none. Documentation-only research; no tests added/run, no dependencies, application code, database, merge or deployment changed.


## Batch 54 — Python Runtime & Render FMA Compatibility Audit

- **Status:** IN_RESEARCH / DRAFT; D01 remains OPEN; no production arithmetic strategy approved.
- **Document:** [57 — Python Runtime & Render FMA Compatibility Audit](57-python-runtime-and-render-fma-compatibility-audit.md).
- **Repository config:** .python-version declares 3.12; render.yaml sets PYTHON_VERSION=3.12.0 and plan=free.
- **FMA compatibility:** Python math.fma was added in 3.13; it is not available in the declared 3.12 target. The Batch 53 FMA benchmark was run in Python 3.13.5 and is not a target-runtime benchmark.
- **Render account inspection:** connected workspace inventory contained three unrelated web services and no MindLoom service; actual deployed Python patch version and CPU/RSS/concurrency metrics remain unverified. No unrelated service was opened or changed.
- **Recommendation:** retain Python 3.12 baseline; evaluate frexp/ldexp, fsum, Fraction and Decimal; runtime upgrade is a separate approval and compatibility task.
- **Implementation:** none. Documentation-only research; no tests, dependencies, runtime config, Render service, database, merge or deployment changed.


## Batch 55 — Scaled Product-Sum Error Analysis & Python 3.12 Options

- **Status:** IN_RESEARCH / DRAFT; D01 remains OPEN; no production arithmetic strategy approved.
- **Document:** [58 — Scaled Product-Sum Error Analysis & Python 3.12 Options](58-scaled-product-sum-error-analysis-and-python312-options.md).
- **Research result:** a signed mantissa/exponent product-sum is a stronger Python 3.12 fast-path candidate than separately converting each product to float. It can avoid premature product underflow and can combine individually unrepresentable terms before final scaling.
- **Error proof:** exact operation count, gamma_k bound, exponent-alignment error and cancellation/sign classification still require formal proof.
- **Reference strategy:** bounded Fraction exact arithmetic for binary-float or original-decimal semantics.
- **Runtime:** FMA excluded from Python 3.12 baseline. No Python 3.12 interpreter was available; no 3.12 benchmark run.
- **Implementation:** none. Documentation-only research; no tests, dependencies, runtime config, Render service, database, merge or deployment changed.


---

## Supplemental evidence appendices — current research

These appendices extend the numbered batch history without creating new numbered batches. They remain IN_RESEARCH / DRAFT.

- [58-Capability Handler Contract Inventory](appendix-58-capability-handler-contract-inventory.md) — first-pass source audit of all 58 capabilities; handler fields, bounds, outputs, dependencies, tests and risks.
- [58-Capability Independent Oracle Tracker](appendix-58-capability-oracle-implementation-tracker.md) — 58-row oracle strategy/status tracker; no full independent oracle suite has been implemented.
- [58-Capability Benchmark Protocol](appendix-58-capability-benchmark-protocol.md) — reproducible resource measurement design; no benchmarks have been run.
- [Non-Capability Import and Call-Site Audit](appendix-non-capability-import-callsite-audit.md) — document/OCR, visualization, accessibility, audio, deployment and call-site gaps.
- [Chemistry Adapter Deep Audit](appendix-chemistry-adapter-deep-audit.md) — RDKit, ChemPy/SymPy and Cantera parser/solver semantics, deployment readiness and isolation.
- [Session Schema, RLS & Idempotency Audit](appendix-session-schema-rls-idempotency-audit.md) — live-schema evidence requirements and read-only Supabase query pack.

**Evidence state:** 58/58 capabilities have a first-pass handler-level source inventory. Independent oracle implementations, target-image readiness and measured CPU/RSS/latency/resource budgets remain incomplete. No capability is production-admitted by these appendices.

- [P0 Resource Amplification Threat Review](appendix-p0-resource-amplification-threat-review.md) — worst-case input→output complexity analysis and P0 admission blockers.


## Batch 56 — Question Numeric-Token & Unit-Evidence Pipeline Audit

- **Status:** IN_RESEARCH / DRAFT; D01/D04 remain OPEN; no input schema or unit policy approved.
- **Document:** [59 — Question Numeric-Token & Unit-Evidence Pipeline Audit](59-question-numeric-token-unit-evidence-pipeline-audit.md).
- **Source audit:** API, QuestionRouter, TaskPlanner, ExecutionOrchestrator, EngineRegistry, DemandDrivenSubjectEngine, GlobalCore and PhysicsEngine on main; exact blob SHAs recorded in doc 59.
- **Confirmed parser gaps:** scientific notation, grouping, leading decimal and Unicode minus are mishandled; decimal trailing zeros are normalized away; token spans and units are not retained.
- **Confirmed grounding gap:** numbers are checked for presence anywhere in the question, not bound to semantic fields or dimensions. Unit-converted values may be rejected while unconverted values with incorrect SI interpretation may be accepted.
- **Key correction:** user numbers are inside the question string and survive initial API/Pydantic validation. Loss occurs during LLM JSON parsing and later number normalization, not at the user's JSON numeric boundary.
- **Recommendation:** deterministic source-span-preserving numeric/unit scanner; LLM returns token-ID field mapping only; server builds QuantityEvidence and canonical engine payload after unit/dimension validation.
- **Implementation:** none. Documentation-only research; no tests, dependencies, application code, database, merge or deployment changed.


## Batch 57 — Bangla/English Numeric Grammar & Kinematics Unit Registry Research

- **Status:** IN_RESEARCH / DRAFT; D01/D04 remain OPEN; no unit allowlist approved.
- **Document:** [60 — Bangla/English Numeric Grammar & Kinematics Unit Registry Research](60-bangla-english-numeric-grammar-and-kinematics-unit-registry.md).
- **Evidence:** Unicode CLDR Bangla locale data; Python 3.12 Unicode database; BIPM SI Brochure; NIST conversion factors.
- **Grammar:** Bengali/Latin digits; Bangla 3+2 grouping; decimal point; locale-specific comma grouping; sign variants; E/× scientific notation; superscript unit exponents kept separate from decimal digits.
- **Candidate unit registry:** velocity and acceleration aliases with dimension vectors and exact rational conversion factors; D04 approval pending.
- **Architecture recommendation:** deterministic locale-aware numeric scanner, case-sensitive unit parser, exact dimension validation, rational conversion provenance; no model-generated numeric literals.
- **Dependency policy:** standard-library parser candidate for first kinematics slice; no Babel/Pint dependency added.
- **Implementation:** none. Documentation-only research; no tests, dependencies, application code, database, merge or deployment changed.


## Batch 58 — Bangladesh Textbook Unit Vocabulary & Conversion Discrepancy Audit

- **Status:** IN_RESEARCH / DRAFT; D04 remains OPEN; no unit allowlist approved.
- **Document:** [61 — Bangladesh Textbook Unit Vocabulary & Conversion Discrepancy Audit](61-bangladesh-textbook-unit-vocabulary-and-conversion-discrepancy-audit.md).
- **Sources:** NCTB-published Class 9–10 textbook prescribed from 2018 (hosted PDF copy); 2026 Motion chapter transcription; Bangladesh Open University HSC Unit 2; NIST 2026 unit tables.
- **Vocabulary:** km/hour, miles/hour, km/s, m/s, m/s², km h⁻¹, m s⁻¹, rad s⁻¹, rad s⁻², rad/hr, cm/s, cm² and Bengali unit names.
- **Conversion discrepancy:** textbook states 1 mile=1.6 km=1600 m but reports 60 miles/hour=26.8 m/s. The written approximation yields 26.666… m/s; exact international mile yields 26.8224 m/s. Canonical conversion must use exact international-mile factor; textbook approximation remains source-specific.
- **OCR conflict:** 2018 PDF text extraction shows 60 s in a question specifying 5 minutes, while 2026 transcription shows 300 s; the result matches 300 s. Page-image review required.
- **Correction to Batch 49:** NCTB-published 2018 book already lists 14 chapters including “Physics to Save Life”; the chapter is not historically new. 2026–2027 official PDF remains unverified.
- **Implementation:** none. Documentation-only research; no tests, dependencies, application code, database, merge or deployment changed.


## Batch 59 — Bangladesh Source-Tagged Kinematics Example Corpus

- **Status:** IN_RESEARCH / DRAFT; not a gold test set; D01/D04 remain OPEN.
- **Document:** [62 — Bangladesh Source-Tagged Kinematics Example Corpus](62-bangladesh-source-tagged-kinematics-example-corpus.md).
- **Sources:** NCTB-published 2018 Class 9–10 Physics copy; 2026 Motion transcription; BOU HSC Physics 1st Paper Unit 2; NIST 2026 conversion tables.
- **Coverage:** 8 NCTB and 7 BOU examples mapped to 1D constant acceleration/deceleration, vertical free fall, variable-gravity boundary, graph interpretation, piecewise braking, projectile, circular motion and scientific notation.
- **High-value piecewise case:** bus accelerates over 4000 m at 0.05 m/s² for 400 s to 20 m/s, then brakes for 28 s at −5/7 m/s², covering 280 m and stopping 20 m before the stand.
- **Quality flags:** 60 mph conversion inconsistency; 2018 PDF OCR denominator conflict; π=3.14 approximation; intermediate rounding; distance/displacement semantics.
- **Recommendation:** corpus is research-only until page-image verification, exact oracle and teacher review; do not promote directly to gold tests.
- **Implementation:** none. Documentation-only research; no tests, dependencies, application code, database, merge or deployment changed.


## Batch 60 — Exact Precision, Rounding & Measurement-Uncertainty Contract

- **Status:** IN_RESEARCH / DRAFT; D01/D03/D09 remain OPEN; no global display precision or rounding mode approved.
- **Document:** [63 — Exact Precision, Rounding & Measurement-Uncertainty Contract](63-exact-precision-rounding-and-measurement-uncertainty-contract.md).
- **Evidence:** NCTB measurement chapter; NIST Guide to the SI; BIPM/JCGM GUM and Monte Carlo guidance.
- **Five independent dimensions:** exact mathematical value; numerical computation error; measurement uncertainty; model approximation; display rounding.
- **NCTB:** retrieved textbook teaches absolute/relative error and worst-case intervals; no universal significant-figure policy identified in retrieved text.
- **NIST:** exact conversion factors through the calculation; round at the end; half-even for exact ties; precision guided by source uncertainty.
- **GUM:** sensitivity coefficients and covariance for standard uncertainty; Monte Carlo only for justified nonlinear/distribution cases.
- **Recommendation:** preserve exact oracle; separate source-reproduction rounding and NCTB interval mode; no universal rounding/display rule.
- **Implementation:** none. Documentation-only research; no tests, dependencies, application code, database, merge or deployment changed.


## Batch 61 — Exact Interval Propagation & Reversal Classification

- **Status:** IN_RESEARCH / DRAFT; D01/D09 and interval policy remain OPEN.
- **Document:** [64 — Exact Interval Propagation & Reversal Classification](64-exact-interval-propagation-and-reversal-classification.md).
- **Mathematical result:** final-velocity and average-velocity interval extrema occur at corners for independent rectangular intervals with nonnegative time; displacement may have an interior stationary point at t* = −u/a.
- **Reversal:** exact sign/turning-time interval statuses proposed; total path distance distinguished from signed displacement and average speed from average velocity.
- **Numerical boundary:** exact Fraction endpoints with outward float conversion; signed-zero source metadata retained separately.
- **Example:** u=10, a=−2, T∈[0,10] has displacement maximum 25 m at 5 s although both endpoints give zero.
- **Implementation:** none. Documentation-only research; no tests, dependencies, application code, database, merge or deployment changed.


## Batch 62 — Branch-Aware Path-Distance Interval Bounds

- **Status:** IN_RESEARCH / DRAFT; D01/D09 remain OPEN; correlated-input interval support unresolved.
- **Document:** [65 — Branch-Aware Path-Distance Interval Bounds](65-branch-aware-path-distance-interval-bounds.md).
- **Result:** nominal total path distance uses a piecewise reversal formula; it is distinct from signed displacement and average speed is distinct from average velocity.
- **Interval method:** path distance is nondecreasing in T and convex in (u,a). Maximum over a rectangle occurs at a corner; minimum can occur at an interior edge stationary point.
- **Interior candidates:** a*=−√2u/T for fixed-u edges; u*=−aT/2 for fixed-a edges; origin gives zero when admissible.
- **Exactness:** use rational bounds for √2 via integer square-root; correlated/ambiguous cases require fallback.
- **Implementation:** none. Documentation-only research; no tests, dependencies, application code, database, merge or deployment changed.


## Batch 63 — Path-Distance Edge-Minimum Proof & Degenerate Cases

- **Status:** IN_RESEARCH / DRAFT; D01/D09 remain OPEN; correlated-input support unapproved.
- **Document:** [66 — Path-Distance Edge-Minimum Proof & Degenerate Cases](66-path-distance-edge-minimum-proof-and-degenerate-cases.md).
- **Proof:** path distance is convex in (u,a) and monotone in T; maximum occurs at four corners; no nonzero smooth interior minimum exists.
- **Minimum candidates:** rectangle corners; origin if admissible; fixed-u edge stationary a*=−√2u/T; fixed-a edge stationary u*=−aT/2.
- **Degenerate handling:** T=0, zero velocity/acceleration, endpoint turn, point intervals and intervals containing origin explicitly specified.
- **Exactness:** squared rational comparisons for stationary membership and integer-square-root rational enclosure for √2.
- **Scope:** independent rectangular intervals only; correlated inputs remain out of scope.
- **Implementation:** none. Documentation-only research; no tests, dependencies, application code, database, merge or deployment changed.


## Batch 64 — Correlation Semantics & Conservative Interval Envelopes

- **Status:** IN_RESEARCH / DRAFT; D01 and uncertainty-model policy remain OPEN.
- **Document:** [67 — Correlation Semantics & Conservative Interval Envelopes](67-correlation-semantics-and-conservative-interval-envelopes.md).
- **Core correction:** rectangular bounds do not require statistical independence to be safe outer enclosures. If the true joint feasible set is a subset of the marginal box, box bounds remain conservative but may not be tight.
- **Statistical uncertainty:** GUM propagation requires covariance terms when inputs are correlated; covariance matrices need symmetry, PSD and unit validation.
- **v1 candidate:** exact values and bounded intervals; explicit RECTANGULAR_OUTER_BOUND when correlation is unmodeled; covariance/joint-set support advanced-only.
- **Correction addenda:** docs 64–66 now distinguish exact extrema over a box from conservative bounds over correlated subsets.
- **Implementation:** none. Documentation-only research; no tests, dependencies, application code, database, merge or deployment changed.


## Batch 65 — Zero, Signed Zero, Time-Zero & Endpoint-Turn Semantics

- **Status:** IN_RESEARCH / DRAFT; D01/D09 remain OPEN.
- **Document:** [68 — Zero, Signed Zero, Time-Zero & Endpoint-Turn Semantics](68-zero-signed-zero-time-and-endpoint-turn-semantics.md).
- **Evidence:** IEEE 754-2019 signed-zero rules; Python 3.12 math.copysign; PhysicsEngine source audit.
- **Confirmed hazard:** float("-1e-10000") becomes -0.0 and -0.0 < 0 is False; current handler's post-conversion time check can accept a negative nonzero token that underflowed.
- **State distinctions:** exact zero, explicit signed zero, input/arithmetic underflow-to-zero, subnormal, zero duration, starts-from-rest, endpoint turn and return-to-origin.
- **Semantics:** average velocity/speed undefined at T=0; endpoint turn is not reversal within the interval; zero displacement may coexist with positive path distance; IEEE sign bit is not physical direction.
- **Implementation:** none. Documentation-only research; no tests, dependencies, application code, database, merge or deployment changed.

## Batch 66 — Educational Numeric Domain Profiles & Pre-Allocation Admission

- **Status:** IN_RESEARCH / DRAFT; D01 remains OPEN; no numeric owner limits approved.
- **Document:** [69 — Educational Numeric Domain Profiles & Pre-Allocation Admission](69-educational-numeric-domain-profiles-and-preallocation-admission.md).
- **Completed research:** NCTB/BOU source-corpus range audit; Python 3.12 float/Decimal/Fraction/integer-conversion behavior; pre-allocation numeric-token and arbitrary-precision resource risks.
- **Core architecture result:** numeric admission has four separate gates—transport/source-text budget, lexical complexity preflight, exact value plus domain admission, and derived arithmetic/resource admission.
- **Critical curriculum counterexample:** NCTB's idealized 1.5 km/s stopping-distance example yields 11,250,000 m/s²; a narrow “school values are small” cap is unsound. A 10 km/s constant-g example is a model-limit lesson, not permission to extend the constant-g model.
- **Recommendation:** versioned capability/curriculum profiles with per-field dimensions and bounds; separate lexical and computational budgets; no global magnitude cap, no silent clamping.
- **Open gates:** owner-approved curriculum/source scope, page-image verification, coefficient/exponent/bit-length budgets, Python 3.12 target-runtime CPU/RSS/concurrency benchmarks and Physics reviewer sign-off.
- **Implementation:** none. Documentation-only research; no tests, dependencies, application code, database, merge or deployment changed.

## Batch 67 — Numeric Lexeme Preflight, Exact-Parse Complexity & Allocation Guards

- **Status:** IN_RESEARCH / DRAFT; no parser or arithmetic budgets approved.
- **Document:** [70 — Numeric Lexeme Preflight, Exact-Parse Complexity & Allocation Guards](70-numeric-lexeme-preflight-exact-parse-complexity-and-allocation-guards.md).
- **Source audit:** CPython 3.12 `Fraction(string)` implementation confirms coefficient/exponent integer parsing and exponent-driven `10**abs(exp)` allocation; Decimal constructor preserves input coefficient digits independently of arithmetic context precision.
- **Security evidence:** CVE-2020-10735 and Python's integer-string conversion limit establish a real CPU availability risk; the global limit does not protect Fraction's exponent expansion or application output formatting.
- **Core result:** use a bounded lexical FSM, saturating exponent comparison, conservative integer-only bit-length estimates, per-operation arithmetic-DAG budgets and separate output/logging caps before exact construction.
- **Required adversarial case:** `1e1000000000` and `1e-1000000000` must fail before any power-of-ten allocation.
- **Open gates:** approved token/bit/operation limits, target Python 3.12 CPU/RSS/concurrency benchmarks, parser prototype and independent security review.
- **Implementation:** none. Documentation-only research; no tests, dependencies, application code, database, merge or deployment changed.

## Batch 68 — Exact Kinematics Arithmetic DAG & Intermediate Bit-Growth Proof

- **Status:** IN_RESEARCH / DRAFT; symbolic growth bounds proposed; no numeric resource budgets approved.
- **Document:** [71 — Exact Kinematics Arithmetic DAG & Intermediate Bit-Growth Proof](71-exact-kinematics-arithmetic-dag-and-intermediate-bit-growth-proof.md).
- **Source audit:** CPython 3.12 Fraction arithmetic uses GCD-based cross-cancellation and internal products; returned-result checks cannot prevent intermediate allocation.
- **Symbolic result:** for each normalized input numerator/denominator bit length ≤ B, conservative nominal bounds are approximately 3B for final velocity, 5B for displacement, 6B for average velocity through s/T, and 3B for the equivalent u+aT/2 expression.
- **Core recommendation:** a budget-aware rational arithmetic layer preflights each product/sum before allocation; nominal and interval/path-distance calculations require separate operation budgets.
- **Risk correction:** a small final displacement may follow large cancelling intermediate terms; resource admission must bound the complete arithmetic DAG.
- **Open gates:** formal proof review, checked-arithmetic prototype, Python 3.12 target CPU/RSS/concurrency measurements and independent numerical review.
- **Implementation:** none. Documentation-only research; no tests, dependencies, application code, database, merge or deployment changed.

## Batch 69 — Exact Unit Conversion, Rational Factor Growth & Canonicalization Order

- **Status:** IN_RESEARCH / DRAFT; D04 remains OPEN; no conversion allowlist approved.
- **Document:** [72 — Exact Unit Conversion, Rational Factor Growth & Canonicalization Order](72-exact-unit-conversion-rational-factor-growth-and-canonicalization-order.md).
- **Completed research:** reconciled candidate unit aliases with NIST/BIPM exact factors; derived factor numerator/denominator bit lengths; integrated unit factors into the exact kinematics arithmetic DAG.
- **Critical semantic finding:** `km/h/s` and `km/h²` both have acceleration dimension but their exact factors differ by 3600; distinct unit IDs and grammar productions are mandatory.
- **Historical ambiguity:** international and U.S. survey mile/foot definitions must not share an unqualified alias.
- **Architecture recommendation:** validate dimensions, normalize each source quantity once to canonical SI using exact rational factors, preserve source-to-SI receipts, and preflight factor multiplication with checked cross-cancellation.
- **Open gates:** owner D04 decision on unit scope/aliases, Physics and Bangla review, historical-unit policy, parser adversarial corpus and target-runtime budget measurements.
- **Implementation:** none. Documentation-only research; no tests, dependencies, application code, database, merge or deployment changed.

## Batch 70 — Kinematics Equation-Coverage Audit & D01 Input-Envelope Dependency

- **Status:** IN_RESEARCH / DRAFT; D01 and new owner decision D15 remain OPEN.
- **Document:** [73 — Kinematics Equation-Coverage Audit & D01 Input-Envelope Dependency](73-kinematics-equation-coverage-audit-and-d01-input-envelope-dependency.md).
- **Source audit:** current PhysicsEngine accepts only `(u,a,t)ightarrow(v,s)`; NCTB Boi 2027 secondary transcription describes an any-three equation solver.
- **Coverage analysis:** enumerated all ten combinations of three known quantities from `u,v,a,t,s`; identified singular, inconsistent, underdetermined and quadratic/multiple-root branches.
- **Oracle consequence:** Fraction-only rational reference does not exactly cover irrational quadratic roots; full any-three support requires algebraic-number or certified-interval evidence.
- **D01 correction:** the NCTB high-acceleration `(u,v,s)` example demonstrates wider curriculum scope but is not a direct input case for the current `(u,a,t)` handler.
- **New decision D15:** first-slice equation coverage. Recommendation is staged expansion; owner choice pending. D01 physical input bounds must wait for D15.
- **Implementation:** none. Documentation-only research; no tests, dependencies, application code, database, merge or deployment changed.

## Batch 71 — NCTB Source Provenance Audit: Textbook Content vs Platform-Added Solver

- **Status:** IN_RESEARCH / DRAFT; D15 remains OPEN as a MindLoom product decision.
- **Document:** [74 — NCTB Source Provenance Audit: Textbook Content vs Platform-Added Solver](74-nctb-source-provenance-textbook-content-vs-platform-added-solver.md).
- **Critical correction:** NCTB Boi's any-three solver text is part of a website-added interactive widget, not proven printed NCTB textbook content or an official curriculum requirement.
- **Answer provenance:** NCTB Boi states its displayed sample-question answers are the site's own. Question stems remain candidate transcriptions until checked against official page images.
- **2026 PDF metadata:** third-party NCTB-MCP index records official listing URL, PDF filename/hash/size/page count and Motion page range, but chapter review is `verified=false`; metadata is a locator, not content verification.
- **Source limitation:** government-cloud download endpoint returned a database connection-limit error during this audit; no printed page image was verified.
- **D15 correction:** solver coverage is a MindLoom product choice. Staged expansion remains recommended for verifiability, not curriculum compliance.
- **Implementation:** none. Documentation-only research; no tests, dependencies, application code, database, merge or deployment changed.

## Batch 72 — Certified Quadratic Roots with Rational Arithmetic & Integer Square Roots

- **Status:** IN_RESEARCH / DRAFT; no root precision/resource budgets approved.
- **Document:** [75 — Certified Quadratic Roots with Rational Arithmetic & Integer Square Roots](75-certified-quadratic-roots-rational-arithmetic-and-integer-square-roots.md).
- **Core result:** Python 3.12 `math.isqrt` and bounded rational arithmetic are sufficient in principle to classify rational quadratic discriminants, detect rational roots and construct certified rational intervals for irrational roots.
- **Method:** exact discriminant sign, exact root-sign comparison, perfect-square detection, bounded integer-square-root enclosure and interval-certified display rounding.
- **Safety:** no float sqrt for branch decisions; never silently choose between two admissible roots; preflight scale/intermediate bit growth and stop at a measured resource budget.
- **D15 impact:** quadratic branches are feasible without adding a symbolic-algebra dependency, but full any-three support still requires branch policy, algebraic evidence, independent tests and learner-facing ambiguity behavior.
- **Implementation:** none. Documentation-only research; no tests, dependencies, application code, database, merge or deployment changed.

## Batch 73 — Quadratic Time-Branch Semantics, Turning Points & Distance/Displacement Separation

- **Status:** IN_RESEARCH / DRAFT; D16 proposed and OPEN.
- **Document:** [76 — Quadratic Time-Branch Semantics, Turning Points & Distance/Displacement Separation](76-quadratic-time-branch-semantics-turning-points-and-distance-displacement.md).
- **Core result:** quadratic kinematics can yield two positive times for the same signed displacement; choosing the earliest root by default can be wrong for return-time questions.
- **Exact example:** u=10 m/s, a=−2 m/s², s=20 m gives t=5±√5 s, with roots on opposite sides of the turning point.
- **Semantic result:** at the later crossing, displacement remains +20 m while path distance is 30 m. These must be distinct typed quantities.
- **D16:** multiple-root selection. Recommended explicit learner constraints; if ambiguity remains, show both roots and ask. No LLM branch choice.
- **Piecewise motion:** represent changing acceleration as ordered continuous segments, not a single averaged constant acceleration.
- **Implementation:** none. Documentation-only research; no tests, dependencies, application code, database, merge or deployment changed.

## Batch 74 — Piecewise Constant-Acceleration Segments, Continuity & Event Composition

- **Status:** IN_RESEARCH / DRAFT; D17 proposed and OPEN.
- **Document:** [77 — Piecewise Constant-Acceleration Segments, Continuity & Event Composition](77-piecewise-constant-acceleration-segments-continuity-and-event-composition.md).
- **Core result:** accelerate-then-brake motion must be represented as separate constant-acceleration segments; a single averaged acceleration is invalid.
- **Exact candidate:** segment 1: 400 s at +1/20 m/s², displacement 4000 m, end velocity 20 m/s; segment 2: 28 s at −5/7 m/s², displacement 280 m; total path/displacement 4280 m, 20 m short of the bus stand.
- **Architecture:** ordered segment composer with position/velocity continuity, explicit gaps/overlaps rejection, exact state propagation, per-segment turning/path-distance calculation and target-event deduplication.
- **D17:** piecewise constant-acceleration scope. Recommendation: exclude from first narrow slice; add a bounded Physics segment composer later.
- **Implementation:** none. Documentation-only research; no tests, dependencies, application code, database, merge or deployment changed.

## Batch 75 — Piecewise Rational Denominator Invariants & Segment-Count Resource Bounds

- **Status:** IN_RESEARCH / DRAFT; no numeric budgets approved.
- **Document:** [78 — Piecewise Rational Denominator Invariants & Segment-Count Resource Bounds](78-piecewise-rational-denominator-invariants-and-segment-resource-bounds.md).
- **Core result:** with decimal-only numeric lexemes and 2/3/5-smooth exact unit denominators, nominal piecewise time/velocity/displacement denominators remain smooth; LCM addition uses maximum prime exponents rather than multiplying all segment denominators.
- **Symbolic implication:** nominal denominator exponents are bounded by expression degree and maximum input exponents, independent of segment count; numerator growth is O(B+E+log n) under the stated preconditions.
- **Critical preconditions:** reject arbitrary slash fractions and unsupported unit denominator primes; enforce exact reduction and version-bind the parser/unit registry.
- **Exception split:** path-distance turning-time denominators can include acceleration-numerator primes; target-event roots add algebraic interval work. Nominal, path-distance and event-root budgets remain separate.
- **Implementation:** none. Documentation-only research; no tests, dependencies, application code, database, merge or deployment changed.

## Batch 76 — Path-Distance Denominator Growth & Certified Fixed-Scale Aggregation

- **Status:** IN_RESEARCH / DRAFT; no scale/precision/resource limits approved.
- **Document:** [79 — Path-Distance Denominator Growth & Certified Fixed-Scale Aggregation](79-path-distance-denominator-growth-and-certified-fixed-scale-aggregation.md).
- **Core risk:** exact path-distance terms at reversal points may introduce distinct acceleration-numerator primes; their common denominator can grow with segment count.
- **Proposed solution:** keep each segment's exact rational term, convert it to outward-rounded integer ticks at a shared scale S, and accumulate lower/upper integer sums.
- **Certified property:** for m terms, the aggregate interval width is at most m/S; learner display is certified only when both endpoints round identically.
- **Evidence contract:** per-segment exact terms remain linked; aggregate is a certified interval, not an exact Fraction unless separately constructed.
- **Implementation:** none. Documentation-only research; no tests, dependencies, application code, database, merge or deployment changed.

## Batch 77 — Piecewise Target-Position Events, Root Ordering & Boundary Deduplication

- **Status:** IN_RESEARCH / DRAFT; no event precision/resource budgets approved.
- **Document:** [80 — Piecewise Target-Position Events, Root Ordering & Boundary Deduplication](80-piecewise-target-position-events-root-ordering-and-boundary-deduplication.md).
- **Core result:** each non-stationary constant-a segment has at most two point roots; a stationary segment at the target is represented as a time interval.
- **Algorithm:** solve locally, filter roots exactly within segment duration, translate to global time, deduplicate only proven shared-boundary equality, classify direction using exact signs.
- **Safety:** overlapping coarse intervals do not prove root equality; refine or return NEEDS_REVIEW. No rounded-float root ordering.
- **Semantic rule:** target-position events are distinct from path-distance target queries.
- **Implementation:** none. Documentation-only research; no tests, dependencies, application code, database, merge or deployment changed.

## Batch 78 — End-to-End Numeric Provenance & Semantic Quantity-Binding Audit

- **Status:** IN_RESEARCH / DRAFT; D18 proposed and OPEN.
- **Document:** [81 — End-to-End Numeric Provenance & Semantic Quantity-Binding Audit](81-end-to-end-numeric-provenance-and-semantic-quantity-binding-audit.md).
- **Source audit:** traced the full main-branch flow from API question through QuestionRouter, ExecutionOrchestrator, PhysicsEngine, OutputValidator and AI lesson context.
- **Critical finding:** current LLM numeric payload is checked for number presence somewhere in the question, not semantic binding to the correct field or unit. Numeric token regex does not reliably support scientific notation, grouped values, leading decimals or Unicode minus.
- **Precision/verification gap:** JSON numeric extraction and PhysicsEngine convert values to float; OutputValidator repeats the same float formulas and returns `independent_truth_verification=false`; lesson serialization cannot recover lost source lexemes.
- **Recommended architecture:** deterministic source tokenization, server-issued token IDs, LLM-proposed roles only, server validation of spans/units/dimensions, exact QuantityEvidence and independent oracle verification.
- **D18:** numeric source binding and extraction trust. D18 is a prerequisite for D01 token budgets and D04 unit normalization.
- **Implementation:** none. Documentation-only research; no tests, dependencies, application code, database, merge or deployment changed.

## Batch 79 — Bangla/English Numeric Lexeme Grammar, Locale Grouping & Unicode Sign Contract

- **Status:** IN_RESEARCH / DRAFT; D19 proposed and OPEN.
- **Document:** [82 — Bangla/English Numeric Lexeme Grammar, Locale Grouping & Unicode Sign Contract](82-bangla-english-numeric-lexeme-grammar-locale-grouping-and-unicode-sign-contract.md).
- **Source:** pinned Unicode CLDR 49 (2026-10-22) Bangla and English locale data plus Bengali numbering-system definition.
- **Locale result:** Bangla uses native Bengali digits and 3-2 grouping; English uses 3-3 grouping; both use period decimal and comma grouping symbols.
- **Core contract:** source-preserving tokenization, narrow script/sign normalization, strict grouping validation, whole-token scientific notation, separate unit exponents, and codepoint/UTF-8/UTF-16 offsets.
- **Safety:** mixed-script token rejection, invisible-control rejection, no broad NFKC, no blind comma stripping, no Unicode sign loss.
- **D19:** locale and mixed-script policy; controlled dual-profile acceptance recommended. D19 precedes final D18 and D01 limits.
- **Implementation:** none. Documentation-only research; no tests, dependencies, application code, database, merge or deployment changed.

## Batch 80 — Bangla/English Physics Semantic Lexicon, Unit Aliases & Deceleration Sign Semantics

- **Status:** IN_RESEARCH / DRAFT; D20 proposed and OPEN; D05 refined.
- **Document:** [83 — Bangla/English Physics Semantic Lexicon, Unit Aliases & Deceleration Sign Semantics](83-bangla-english-physics-semantic-lexicon-unit-aliases-and-deceleration-sign.md).
- **Source audit:** BOU HSC Physics Unit 2, Bangladesh Teachers Portal and Unicode CLDR 49 Bangla unit data.
- **Semantic result:** দ্রুতি/speed is scalar; বেগ/velocity is vector; দূরত্ব/distance is path length; সরণ/displacement is signed position change.
- **Sign correction:** deceleration is acceleration opposite to velocity; it is not synonymous with a<0. Deceleration magnitude is nonnegative; signed acceleration depends on velocity direction and axis.
- **Unit candidates:** localized CLDR display names for m/s, m/s², km/h, mph, seconds, minutes, gram and g-force are candidate aliases, not auto-approved parser inputs.
- **D20:** reviewed bilingual Physics semantic lexicon and alias scope. D20 precedes final D18 field binding and D04 unit alias approval.
- **Implementation:** none. Documentation-only research; no tests, dependencies, application code, database, merge or deployment changed.

## Batch 81 — Bangla/English Kinematics Field-Binding Grammar & Ambiguity State Machine

- **Status:** IN_RESEARCH / DRAFT; D18/D20 review pending.
- **Document:** [84 — Bangla/English Kinematics Field-Binding Grammar & Ambiguity State Machine](84-bangla-english-kinematics-field-binding-grammar-and-ambiguity-state-machine.md).
- **Core result:** unit dimension cannot distinguish initial/final velocity or speed/velocity; semantic role and temporal evidence are required.
- **Binding design:** server-issued numeric/unit/cue token IDs; deterministic bilingual grammar; LLM proposes roles only; server validates spans, units, dimensions, sign and contradictions.
- **Safety:** deceleration is nonnegative magnitude plus opposite-to-velocity relation; never map মন্দন directly to negative acceleration. Keep distance/displacement and speed/velocity distinct.
- **Ambiguity:** duplicate/conflicting field mappings trigger one concise clarification; no silent LLM numeric fallback.
- **Implementation:** none. Documentation-only research; no tests, dependencies, application code, database, merge or deployment changed.

## Batch 82 — Typed Physical Quantities, Dimensional Contracts & Capability Schema

- **Status:** IN_RESEARCH / DRAFT; D21 proposed and OPEN.
- **Document:** [85 — Typed Physical Quantities, Dimensional Contracts & Capability Schema](85-typed-physical-quantities-dimensional-contracts-and-capability-schema.md).
- **Source audit:** main EngineRegistry and DemandDrivenSubjectEngine enforce required field presence but do not declare typed field schemas; capability_catalog explicitly reports field_types=not_declared, output type=not_declared, resource_profile=unmeasured and timeout_policy=not_enforced.
- **Core design:** dimension vectors and semantic quantity kinds are separate. Speed/velocity, distance/displacement, and deceleration/signed acceleration cannot be implicitly coerced.
- **CapabilityContract:** typed inputs/outputs, accepted input combinations, model assumptions, unit/parser/lexicon versions, frame/axis policy, numeric/resource budgets and independent verification policy.
- **Architecture:** one broad Physics Subject Engine; scientific functions remain internal capabilities, not topic-specific engines.
- **D21:** strict semantic quantity typing; explicit server-owned conversions only.
- **Implementation:** none. Documentation-only research; no tests, dependencies, application code, database, merge or deployment changed.

## Batch 83 — Independent Oracle Portfolio, Common-Mode Failure & Release Verification

- **Status:** IN_RESEARCH / DRAFT; D22 proposed and OPEN.
- **Document:** [86 — Independent Oracle Portfolio, Common-Mode Failure & Release Verification](86-independent-oracle-portfolio-common-mode-failure-and-release-verification.md).
- **Source finding:** current Physics handler and OutputValidator share the same float payload and formulas; validator reports independent_truth_verification=false.
- **Verification portfolio:** source binding, unit conversion, semantic schema, model assumptions, arithmetic oracle, output consistency, lesson claim linkage, resource validity and freshness.
- **Forward-kernel oracle:** exact rational primary result; separate trapezoidal and velocity-displacement invariants; exact integer residual checks; optional offline SymPy/Decimal reference.
- **Release rule:** same-formula recomputation is INTERNAL_CROSS_CHECK only; ORACLE_VERIFIED_WITHIN_SCOPE requires every mandatory verification dimension and version to pass.
- **D22:** independent oracle threshold. Recommendation B.
- **Implementation:** none. Documentation-only research; no tests, dependencies, application code, database, merge or deployment changed.

## Batch 84 — Decimal Precision, Significant Figures, Measurement Uncertainty & Rounding

- **Status:** IN_RESEARCH / DRAFT; D23 proposed and OPEN; D03/D09 refined.
- **Document:** [87 — Decimal Precision, Significant Figures, Measurement Uncertainty & Rounding](87-decimal-precision-significant-figures-measurement-uncertainty-and-rounding.md).
- **Core distinction:** exact nominal value, lexical precision, measurement uncertainty and display/numerical error are separate.
- **Key rule:** preserve source precision metadata (e.g. 1.2 vs 1.20); do not infer ±half the last digit automatically; exact conversion factors do not limit significant figures.
- **Measurement mode:** explicit uncertainty uses typed uncertainty and NIST sensitivity/covariance propagation; idealized textbook mode does not fabricate uncertainty.
- **Rounding:** exact internal values, one final display rounding; uncertainty reports align the estimate with uncertainty precision under the chosen standard.
- **D23:** precision and uncertainty semantics. D03 now recommends exact rational Quantity; D09 preserves negative-zero source metadata but canonicalizes exact zero.
- **Implementation:** none. Documentation-only research; no tests, dependencies, application code, database, merge or deployment changed.

## Batch 85 — Constant, Average & Instantaneous Acceleration: Model-Validity Gate

- **Status:** IN_RESEARCH / DRAFT; D24 proposed and OPEN; doc 85 typed schema extended.
- **Document:** [88 — Constant, Average & Instantaneous Acceleration: Model-Validity Gate](88-constant-average-instantaneous-acceleration-model-validity-gate.md).
- **Core result:** average acceleration Δv/Δt does not determine displacement; constant-a equations require constant acceleration over the interval.
- **Counterexample:** u=0, v=10 m/s, T=5 s has average acceleration 2 m/s²; constant-a displacement is 25 m while accelerate-then-coast displacement is 45 m.
- **Typed model:** acceleration temporal behavior is part of its semantic kind: constant, average, instantaneous, piecewise, time-varying or unknown.
- **Dispatch:** average-a-only may determine endpoint velocity; displacement is not determined without a profile. Piecewise/time-varying motion is routed separately.
- **D24:** explicit or reviewed curriculum-profile constant-a assumption; otherwise clarify or label conditional.
- **Implementation:** none. Documentation-only research; no tests, dependencies, application code, database, merge or deployment changed.

## Batch 86 — Reference Frames, Coordinate Axes, Dimensionality & Newtonian Validity Gate

- **Status:** IN_RESEARCH / DRAFT; D25 proposed and OPEN.
- **Document:** [89 — Reference Frames, Coordinate Axes, Dimensionality & Newtonian Validity Gate](89-reference-frames-coordinate-axes-dimensionality-and-newtonian-validity-gate.md).
- **Core result:** position/velocity are frame-dependent; signed components require a fixed axis; first slice is one-dimensional and classical.
- **Relative motion:** constant-velocity frame shifts change velocity but not acceleration; accelerating/rotating frames need separate handling.
- **Scope:** projectile, curved-path, rotational, non-inertial and relativistic problems route to separate capabilities or clarification.
- **Safety:** no invented c-fraction cutoff; any future regime threshold must derive from an approved approximation/error profile.
- **D25:** first-slice frame/axis/classical regime. Recommendation A.
- **Implementation:** none. Documentation-only research; no tests, dependencies, application code, database, merge or deployment changed.

## Batch 87 — Ten-Combination Kinematics Solver Matrix, Degeneracy & Staged Capability Release

- **Status:** IN_RESEARCH / DRAFT; D15 remains OPEN.
- **Document:** [90 — Ten-Combination Kinematics Solver Matrix, Degeneracy & Staged Capability Release](90-ten-combination-kinematics-solver-matrix-degeneracy-and-staged-release.md).
- **Core result:** all ten triples of (u,v,a,t,s) require one-dimensional constant acceleration, consistent frame and fixed axis.
- **Average acceleration:** can determine endpoint velocity but not displacement without a full velocity-time profile.
- **Quadratic branches:** only (u,a,s) and (v,a,s) require quadratic time roots; retain all admissible nonnegative roots unless learner intent selects one.
- **Release staging:** forward kernel → definition-only average-a capabilities → unique non-quadratic combinations → singular/quadratic branches.
- **Implementation:** none. Documentation-only research; no tests, dependencies, application code, database, merge or deployment changed.

## Batch 88 — NCTB Physics Edition Provenance, OCR Status & Curriculum-Claim Confidence Audit

- **Status:** IN_RESEARCH / DRAFT; D26 proposed and OPEN; docs 73/90 corrected.
- **Document:** [91 — NCTB Physics Edition Provenance, OCR Status & Curriculum-Claim Confidence Audit](91-nctb-physics-edition-provenance-ocr-and-curriculum-claim-confidence-audit.md).
- **Critical correction:** the 2027-labelled secondary page is not verified against an official 2027 PDF; inspected official file metadata identifies the 2026 NCTB Physics edition.
- **Source evidence:** official listing URL, 2026 PDF file name/hash/size/pages; scanned file has no text layer and the OCR dataset reports zero human-verified items.
- **Curriculum claims:** “any three quantities” and the high-deceleration example remain secondary leads, not verified NCTB requirements.
- **D15/D01:** mathematical solver research remains valid; NCTB attribution and high-deceleration range evidence remain pending.
- **D26:** verified curriculum claims require official PDF page-image review by a named human.
- **Implementation:** none. Documentation-only research; no tests, dependencies, application code, database, merge or deployment changed.

### Batch 89 — Kinematics Source-Discrepancy, Cross-Edition & Numerical-Consistency Audit

- **Status:** IN_RESEARCH / DRAFT; car-braking example marked SOURCE_CONFLICT; official 2026 page-image review remains outstanding.
- **Document:** [92 — Kinematics Source-Discrepancy, Cross-Edition & Numerical-Consistency Audit](92-kinematics-source-discrepancy-cross-edition-and-numeric-consistency-audit.md).
- **Finding:** legacy searchable 2018 PDF copies disagree on a 60 s versus 300 s denominator; the stated five-minute duration and reported -0.089 m/s² are consistent with 300 s.
- **Finding:** stated 1600 m/mile conversion conflicts with the 26.8 m/s intermediate value; exact international-mile conversion rounds to 26.8 m/s.
- **Edition gate:** the legacy PDF is not evidence of the exact 2026 page; 2026 OCR metadata remains unverified until official page-image review.
- **D01/D15/D26:** remain OPEN; no corpus item promoted to GOLD.
- **Implementation:** documentation-only research. No tests, dependencies, application code, database, merge or deployment changed.

### Batch 90 — NCTB 2026 Physics Chapter 2 Bilingual Page-Pointer Reconciliation & Human Review Queue

- **Status:** IN_RESEARCH / DRAFT; metadata reconciliation complete; official page-image review outstanding.
- **Document:** [93 — NCTB 2026 Physics Chapter 2 Bilingual Page-Pointer Reconciliation & Human Review Queue](93-nctb-2026-physics-chapter2-bilingual-page-pointer-review-queue.md).
- **Finding:** Bangla and English books have distinct printed-page maps; both use a five-page PDF offset.
- **Coverage:** eight worked-example pointers mapped in each language; all remain unverified.
- **Bilingual gap:** 2.6 Acceleration has concept_key_checked=false in both datasets.
- **Review queue:** exact language-specific PDF page pointers and claim-level human-review requirements recorded.
- **Metadata caution:** global manifest version and per-book JSON versions differ; pin commit and file hashes.
- **Implementation:** documentation-only. No tests, dependencies, application code, database, merge or deployment changed.

### Batch 91 — NCTB Curriculum Human-Review Pipeline Integrity & Verification-State Audit

- **Status:** IN_RESEARCH / DRAFT; static source audit complete; no external scripts/tests executed.
- **Document:** [94 — NCTB Curriculum Human-Review Pipeline Integrity & Verification-State Audit](94-nctb-human-review-pipeline-integrity-and-verification-state-audit.md).
- **Critical:** the generated review CSV omits individual worked-example and exercise rows; the chapter aggregate cannot verify child items.
- **Critical:** invalid verdicts and incomplete fix requests can reach verified=true; unmatched IDs do not fail closed.
- **Evidence gap:** reviewer name is not authenticated identity; source/page-image hashes are absent; schema permits verified=true with null reviewer/time.
- **Test gap:** no review/apply pipeline tests were found in the inspected test tree.
- **MindLoom policy:** external verified booleans are not sufficient gold evidence.
- **Implementation:** documentation-only. No external or MindLoom code, tests, dependencies, database, merge or deployment changed.

### Batch 92 — Bangladesh NCTB Content Rights, Educational Exceptions & AI Ingestion Risk Audit

- **Status:** IN_RESEARCH / DRAFT; statutory and secondary-source research complete; no legal opinion or licence obtained.
- **Document:** [95 — Bangladesh NCTB Content Rights, Educational Exceptions & AI Ingestion Risk Audit](95-bangladesh-nctb-content-rights-educational-exceptions-and-ai-ingestion-risk-audit.md).
- **Finding:** free PDF distribution is not a reuse licence; NCTB's rights statement reserves publisher rights.
- **Legal boundary:** Copyright Act 2023 includes electronic reproduction/storage, translation/adaptation and retrievable digital publication; section 70 depends on rules and is not blanket fair use.
- **AI/TDM:** 2026 legal analysis reports no dedicated TDM exception or express AI-training permission; no Bangladesh court ruling identified.
- **Policy proposal:** block full OCR/page-image persistence, full-text embeddings/RAG and model training until licence or counsel approval; use original teaching explanations and minimal source locators.
- **Implementation:** documentation-only; no code, tests, dependencies, database, merge or deployment changed.

### Batch 93 — Copyright Act 2023 Section 70 & Copyright Rules 2006 Implementing-Rule Crosswalk

- **Status:** IN_RESEARCH / DRAFT; rule text inspected; legal compatibility unresolved.
- **Document:** [96 — Section 70 & Copyright Rules 2006 Implementing-Rule Crosswalk](96-section70-copyright-rules-2006-implementing-rule-crosswalk.md).
- **Finding:** Rules 2006 were made under the 2000 Act and define “the Act” as the 2000 Act; searchable text contains no explicit education/research/TDM exception or section 70 reference.
- **Status conflict:** WIPO Lex/Copyright Office list the 2006 Rules as operative with the 2023 Act; Chambers 2026 says no new rules exist. Exact section 70 mapping remains unclear.
- **Decision:** no blanket educational permission may be inferred from section 70(1); obtain written legal interpretation.
- **Implementation:** documentation only; no code, tests, dependencies, database, merge or deployment changed.

### Batch 94 — NCTB Textbook Copyright Chain-of-Title: 1983 Ordinance, 2018 Act & 2023 Copyright Act

- **Status:** IN_RESEARCH / DRAFT; statutory chain mapped; author/publisher contracts not obtained.
- **Document:** [97 — NCTB Textbook Copyright Chain-of-Title](97-nctb-textbook-copyright-chain-of-title-1983-2018-2023-audit.md).
- **Finding:** old 1983 section 15(2) expressly vested textbook copyright in the Board; the 2018 Act repealed it, section 16(2) refers to covers, and section 22(2)(b) transfers existing IP.
- **Post-2018 ownership:** government-work/first-owner rules may apply; exact owner and contracts need legal confirmation.
- **Product gate:** obtain documented chain-of-title and operation-specific permission before ingesting or exposing full NCTB content.
- **Implementation:** documentation-only; no code, tests, dependencies, database, merge or deployment changed.

### Batch 95 — NCTB Rights-Evidence Acquisition, Registry Verification & Permission Workflow

- **Status:** IN_RESEARCH / DRAFT; public procedures identified; no request sent and no rights evidence obtained.
- **Document:** [98 — NCTB Rights-Evidence Acquisition, Registry Verification & Permission Workflow](98-nctb-rights-evidence-acquisition-registry-verification-and-permission-workflow.md).
- **Official routes:** NCTB Member (Textbook) and Copyright Office Registrar/register-information service.
- **Registry caution:** registration is not mandatory; a register extract is evidence, not a licence.
- **Request scope:** chain-of-title, contributor/assignment evidence, signatory authority and operation-specific permission for every digital/AI use.
- **Status:** no request sent, response received or licence obtained; full-text NCTB operations remain blocked.
- **Implementation:** documentation-only; no code, tests, dependencies, database, merge or deployment changed.

### Batch 96 — NCTB Chain-of-Title Records: RTI Request Route & Disclosure Limits

- **Status:** IN_RESEARCH / DRAFT; public-record procedure mapped; no request submitted.
- **Document:** [99 — NCTB Chain-of-Title Records: RTI Request Route & Disclosure Limits](99-nctb-rti-chain-of-title-records-and-disclosure-limits.md).
- **Finding:** NCTB is a statutory-body Authority under RTI Act 2009; contracts/electronic records are within the information definition.
- **Limits:** third-party IP/commercial information may be withheld; reasonably separable non-exempt records should be supplied.
- **Process:** 20/30 working-day deadlines and appeal/complaint route recorded; applicant must be a Bangladeshi citizen.
- **Request scope:** rights-owner, contract, assignment, registration, digital licence and authorised signatory records.
- **Status:** no request submitted or records received.
- **Implementation:** documentation-only; no code, tests, dependencies, database, merge or deployment changed.

### Batch 97 — Copyright-Safe Independent Curriculum Authoring & Clean-Room Lesson Pipeline

- **Status:** IN_RESEARCH / DRAFT; legal review required.
- **Document:** [100 — Copyright-Safe Independent Curriculum Authoring](100-copyright-safe-independent-curriculum-authoring-clean-room-pipeline.md).
- **Finding:** TRIPS Article 9(2) protects expression, not ideas/methods/mathematical concepts; Article 10(2) protects original data selection/arrangement.
- **Architecture:** source locator → factual claim → original lesson artifact, with separate source-rights gate, expression quarantine, independent authoring, oracle and rights review.
- **Critical caveat:** original output does not cure unlicensed source OCR/storage/RAG/provider processing.
- **Implementation:** documentation-only; no code, tests, dependencies, database, merge or deployment changed.


### Batch 117 — Direct 27 Capability Input Schema, Dependency & Resource Audit

- **Status:** IN_RESEARCH / DRAFT; source-level inventory only; no benchmarks/tests run.
- **Document:** [120 — Direct 27 Capability Input Schema, Dependency & Resource Audit](120-direct-capability-input-schema-dependency-resource-audit-batch117.md).
- **Critical findings:** ChemPy reaction-balance path bypasses formula parser bounds; hypothesis_test permits up to 10M aggregate values and unbounded binomial trials; English text_profile accepts request-supplied spaCy model/path and loads it per request.
- **Additional gaps:** Ohm's law requires all three keys but handler needs exactly two non-null; MIDI tuning has no upper bound/derived finite check; Cantera composition lacks explicit size/species limits; SymPy is eager at Mathematics engine import; Python AST depth is not capped.
- **Next:** consolidate 58 capability input/output schemas, fix path-dependent bounds, and define resource budgets only after measurement.
- **Implementation:** none. No code/tests/dependencies/database/merge/deployment changed.

## Batch 116 — Shared Helper Input Schemas, Bounds & Resource Audit

- **Status:** IN_RESEARCH / DRAFT; source-level inventory only; no benchmark/test run.
- **Document:** [119 — Shared Helper Input Schemas, Bounds & Resource Audit](119-shared-helper-input-schemas-bounds-and-resource-audit-batch116.md).
- **Scope:** all 31 shared helper capabilities; required fields, types, bounds, assumptions and algorithmic complexity.
- **Critical finding:** categorical_crosstab caps input at 10,000 records but builds a dense row-category × column-category matrix without a category-product cap; worst valid shape can request 100 million cells.
- **Other large valid inputs:** Cronbach alpha up to 2M numeric cells; Gini up to 100k values; D'Hondt up to 1M quotient comparisons and 10k allocation rows.
- **Schema gaps:** inline validation only; no central typed nested schemas, unit/currency metadata, unknown-field rejection or common output-byte cap.
- **Next:** direct 27 capability handler input/output schema audit and source-bound reconciliation.
- **Implementation:** none. No code/tests/dependencies/database/merge/deployment changed.

## Batch 115 — Canonical Capability Manifest & Generated Routing Contract

- **Status:** IN_RESEARCH / DRAFT; design only.
- **Document:** [118 — Canonical Capability Manifest & Generated Routing Contract](118-canonical-capability-manifest-and-generated-routing-contract-batch115.md).
- **Recommendation:** one versioned CCM should define capability identity, subject, route policy, typed input/output schemas, adapter binding, validation/oracle profiles, dependency requirements, execution/resource class and admission state.
- **Generated consumers:** QuestionRouter, TaskPlanner, EngineOutputValidator, dependency audit and test coverage must use the same manifest digest.
- **Explicit subject:** constrain subject but preserve a valid selected capability; fall back to domain_query only when no valid capability exists.
- **Migration:** report-only → metadata-only → generated contracts → explicit-subject fix → staged capability cohorts → remove legacy lists.
- **Implementation:** none. No code/tests/dependencies/database/merge/deployment changed.

## Batch 114 — Complete 58-Capability Lesson-Route Reachability Matrix

- **Status:** IN_RESEARCH / DRAFT; static source crosswalk.
- **Document:** [117 — Complete 58-Capability Lesson-Route Reachability Matrix](117-complete-58-capability-reachability-matrix-batch114.md).
- **Results:** 16 direct IDs appear in both router and validator; 6 are router-only; 2 validator-only; 3 missing from both; all 31 shared helpers are missing from both.
- **Explicit-subject behavior:** even the 16 overlapping IDs are overwritten by domain_query when a non-general subject is selected.
- **Important:** validator name presence does not equal independent oracle correctness; only seven subject calculations have explicit independent recomputation in the current output validator.
- **Next:** use this exact matrix to drive one canonical capability manifest and end-to-end route/validator tests.
- **Implementation:** none. No code/tests/dependencies/database/merge/deployment changed.

## Batch 113 — Lesson API Capability Reachability & Validator Parity

- **Status:** IN_RESEARCH / DRAFT; current main call-graph audit only.
- **Document:** [116 — Lesson API Capability Reachability & Validator Parity Audit](116-lesson-api-capability-reachability-and-validator-parity-batch113.md).
- **Finding:** QuestionRouter lists 22/27 direct capability IDs and 0/31 shared-helper IDs. Explicit non-general subject selection overwrites router-selected capability with domain_query. EngineOutputValidator supports only 18 direct IDs plus domain_query and blocks missing names.
- **Impact:** registered capabilities can be visible in manifests but unreachable or blocked in lesson generation. 25-engine registration is not proof of end-to-end use.
- **Recommendation:** one canonical versioned capability manifest must drive router, planner and validator; preserve valid direct capability under explicit subject selection; prove Question→route→execute→validate→lesson for all 58.
- **Implementation:** none. No code, tests, dependencies, database, merge or deployment changed.

## Batch 112 — 25-Subject Engine Topology & Capability Coverage

- **Status:** IN_RESEARCH / DRAFT; current main source audit only.
- **Document:** [115 — 25-Subject Engine Topology & Capability Coverage Audit](115-25-subject-engine-topology-and-capability-coverage-batch112.md).
- **Finding:** 25 dedicated lazy subject factories exist; 14 direct engine modules provide 27 domain capability IDs; 11 subject wrappers selectively register 31 shared helper IDs; total 58 domain capability IDs.
- **Base layer:** each subject inherits domain_query and knowledge_search, but both currently point to the same _search_knowledge handler (50 declarations, 25 distinct subject-bound behaviors).
- **Assessment:** shared base/helper modules are a sound reuse pattern, not duplicate engines. The 25-engine retrieval test proves safe empty-evidence routing, not 58-capability correctness or pedagogical completeness.
- **Next:** prove lesson API→GlobalCore routing, source review API wiring, and independent correctness for each domain capability.
- **Implementation:** none. No code/tests/dependencies/database/merge/deployment changed.

## Batch 111 — Lesson Claim Verification & Release-Gate Audit

- **Status:** IN_RESEARCH / DRAFT; source call-graph audit only.
- **Document:** [114 — Lesson Claim Verification & Release-Gate Audit](114-lesson-claim-verification-and-release-gate-audit-batch111.md).
- **Finding:** ClaimEvidenceAuditor is standalone and not called by API/AIEngine lesson generation. It checks URL/hash integrity and lexical overlap, explicitly not truth.
- **Current gate:** AIEngine._verify_grounded checks local quote presence, number presence and rough board-word overlap; it does not verify pronounce/explain claims, semantic entailment or independent calculation correctness.
- **Learner disclosure:** lesson can be returned with _source_supported=false and _grounded=false; frontend does not read these flags, so unverified status is not visible.
- **Recommendation:** claim-level evidence envelope, independent oracles, risk-tiered release and concise localized learner disclosure.
- **Implementation:** none. No code/tests/lesson generation/dependencies/database/merge/deployment changed.

## Batch 110 — Teaching Sequence Schema-to-Runtime Conformance

- **Status:** IN_RESEARCH / DRAFT; source/prompt/test audit only.
- **Document:** [113 — Teaching Sequence Schema-to-Runtime Conformance Audit](113-teaching-sequence-schema-to-runtime-conformance-batch110.md).
- **Finding:** prompt asks for 1–8 sequence units while server validator accepts 1–12. Frontend combines pronounce+explain into one audio segment and reveals board writing over the combined duration.
- **Semantic gap:** validator proves write fragments reconstruct draw.content, but does not prove pronounce corresponds to write or explain is correct.
- **Recommendation:** versioned TeachingSequence schema; distinct write/reveal, pronounce and explain phases; explicit fragment-to-spoken-token reveal events; fail-closed graph sanitization.
- **Legacy:** lesson_pipeline uses a different say/text/more schema; no active call site found in inspected paths.
- **Implementation:** none. No code, lesson generation, tests, dependencies, database, merge or deployment changed.

## Batch 109 — Language-Aware Pronunciation Normalization & Source Alignment

- **Status:** IN_RESEARCH / DRAFT; source-level audit; no audio generated.
- **Document:** [112 — Language-Aware Pronunciation Normalization & Source Alignment Audit](112-language-aware-pronunciation-normalization-and-source-alignment-batch109.md).
- **Finding:** prepare_text globally replaces math symbols with Bengali words regardless of narration language; English "a + b" can become "a যোগ b". Short Bengali Piper uses raw source while long Bengali Piper/Edge/Gemini use transformed text.
- **Alignment gap:** provider boundary mapping uses normalized text equality; inserted words such as "সমান" cannot map back to source "=".
- **Recommendation:** structured SpeechTextPlan with semantic token IDs, language spans, source/speech spans, unit-aware pronunciation and board-fragment links; all providers consume the same plan.
- **Implementation:** none. No code/tests/audio/dependencies/database/merge/deployment changed.

## Batch 108 — Accessible Live Regions & Bilingual Voice Audit

- **Status:** IN_RESEARCH / DRAFT; no screen-reader or browser accessibility test run.
- **Document:** [111 — Accessible Live Regions & Bilingual Voice Audit](111-accessible-live-regions-bilingual-voice-audit-batch108.md).
- **Findings:** full chalkboard, board-writing and visual captions use polite live regions during progressive updates; possible repeated announcements. Board menu uses menu/menuitem roles without verified arrow-key behavior. Mixed Bangla-English narration is routed as one Bengali voice if any Bengali character exists.
- **Recommendation:** visual animation aria-live off; one concise announcement channel; proper disclosure/menu keyboard pattern; language spans and bilingual routing; reduced-motion complete-fragment mode; semantic accessible math.
- **Implementation:** none. No code/tests/dependencies/audio/database/merge/deployment changed.

## Batch 107 — Voice-to-Board Word Synchronization Contract Audit

- **Status:** IN_RESEARCH / DRAFT; frontend source/test audit only.
- **Document:** [110 — Voice-to-Board Word Synchronization Contract Audit](110-voice-to-board-word-synchronization-contract-audit-batch107.md).
- **Finding:** captions can reveal by word boundaries, but board writing uses overall segment progress and write-string character count; it does not map each spoken word to its corresponding symbol/fragment.
- **Additional gap:** exact and estimated boundaries are merged without per-word timing_source; global alignment_complete is trusted without client-side coverage validation.
- **Recommendation:** explicit write_fragments/reveal_events mapping; validate spans and order; retain PROVIDER_WORD/PHONEME_DERIVED/FORCED_ALIGNER/ESTIMATED provenance; animate each fragment at its spoken anchor.
- **Tests:** existing tests use synthetic boundaries/fake audio and do not prove real word-to-symbol synchronization.
- **Implementation:** none. No code, tests, audio, dependencies, database, merge or deployment changed.

## Batch 106 — Bengali Piper Voice Profile & Alignment Audit

- **Status:** IN_RESEARCH / DRAFT; no audio generated or human listening test performed.
- **Document:** [109 — Bengali Piper Voice Profile & Alignment Audit](109-bengali-piper-voice-profile-and-alignment-audit-batch106.md).
- **Model evidence:** bn_BD-google-medium has 16 speakers, medium quality and 22,050 Hz sample rate; model card default noise_scale=0.5 and noise_w=0.333.
- **Source discrepancy:** MindLoom defaults to speaker 0, length_scale 1.12 and hardcoded noise_scale 0.667; no A/B evaluation.
- **Alignment:** current greedy per-token phoneme subsequence search is phoneme-derived but not independently accuracy-verified; complete token coverage does not prove correct timestamps.
- **Next:** blind 16-speaker Bangla teacher-voice test, parameter A/B, human word-boundary corpus, and full-utterance alignment comparison.
- **Implementation:** none. No model download, audio, code, tests, dependencies, database, merge or deployment changed.

## Batch 105 — TTS Provider Cost, Alignment & Bengali Coverage

- **Status:** IN_RESEARCH / DRAFT; provider calls and audio benchmarks not run.
- **Document:** [108 — TTS Provider Cost, Alignment & Bengali Coverage Audit](108-tts-provider-cost-alignment-and-bengali-coverage-batch105.md).
- **Current default:** Piper for Bengali; Edge-TTS for English/fallback. Gemini is opt-in and requires GOOGLE_CLOUD_PROJECT; Render manifest does not configure it.
- **Cost:** Google Gemini 3.8 TTS has no free usage allowance on the current pricing page; keep disabled under strict $0 unless budget approved.
- **Alignment:** Piper phoneme-derived, Edge provider word boundaries, Gemini no boundaries in current adapter; exact/estimated states must be explicit.
- **Dependency:** google-genai is in base requirements despite optional Gemini route; move to optional provider group after approval.
- **Owner decisions:** Gemini paid budget, Edge-TTS best-effort status, Piper model/license/quality and exact synchronization policy remain open.
- **Implementation:** none. No code, provider request, dependency, test, database, merge or deployment changed.

## Batch 104 — Piper Model Supply-Chain & Cache Integrity

- **Status:** IN_RESEARCH / DRAFT; source-level audit only; no model download or runtime benchmark.
- **Document:** [107 — Piper Model Supply-Chain & Cache Audit](107-piper-model-supply-chain-and-cache-audit-batch104.md).
- **Findings:** model/config URLs point to mutable Hugging Face main; no immutable revision/SHA-256; existing files trusted by size only; audio cache key omits actual model/config digest; /tmp cache and keyed locks lack eviction; Piper materializes all PCM/MP3 chunks before final output check.
- **Recommendation:** pinned model manifest with immutable revision and hashes, paired model/config verification, content-addressed cache, disk quota/TTL, bounded streaming and isolated inference.
- **Research source:** Hugging Face supports full commit-hash revision pinning; mutable main is not reproducible.
- **Implementation:** none. No code, model, dependency, tests, database, merge or deployment changed.

## Batch 103 — Voice Job Polling Quota Collision

- **Status:** IN_RESEARCH / DRAFT; source-level defect analysis; no implementation/test change.
- **Document:** [106 — Voice Job Polling Quota Collision](106-voice-job-polling-quota-collision-batch103.md).
- **Finding:** frontend polls every 800 ms for up to 5 minutes; GET job status uses the same authenticated 30/min + 300/day voice bucket as synthesis creation.
- **Impact:** rate limit can be reached after roughly 24 seconds (or sooner with other requests), causing the frontend to treat 429 as terminal while the background job may continue.
- **Correction:** separate voice_generate and voice_poll buckets; server-directed Retry-After/backoff; 100-poll regression test and DB-load measurement.
- **Implementation:** none. No code/tests/database/merge/deployment changed.

## Batch 102 — Supabase Queue Eligibility & Voice Schema Evidence Pack

- **Status:** IN_RESEARCH / DRAFT; connected project not introspected.
- **Document:** [105 — Supabase Queue Eligibility & Voice Schema Evidence Pack](105-supabase-queue-eligibility-and-voice-schema-evidence-batch102.md).
- **Public evidence:** Supabase pgmq is pull-based with visibility timeout/redelivery, set_vt and queue metrics; Queues is currently Public Alpha. Render Background Worker is not available on the free compute tier.
- **Next evidence:** actual Supabase PostgreSQL version, pgmq extension/version, queue RLS/grants, voice_generation_jobs schema/policies, storage limits and DB headroom.
- **Safety:** read-only SQL pack only; no extension enablement, queue creation, migration or storage change.
- **Live project:** no Supabase connector is available in this context; connected database was not queried.

## Batch 101 — Durable Voice Queue & Free-Tier Execution Architecture

- **Status:** IN_RESEARCH / DRAFT; no queue, worker or migration implemented.
- **Document:** [104 — Durable Voice Queue & Free-Tier Execution Architecture](104-durable-voice-queue-free-tier-architecture-batch101.md).
- **Research:** Supabase pgmq provides durable Postgres queue storage with visibility-timeout redelivery; Render Background Worker services have no free compute tier in current pricing/docs.
- **Recommendation:** logged Supabase Queue for durable work delivery; consumer runtime remains a separate decision. A single bounded consumer inside the existing web service is only a $0 transitional option, not isolated production execution.
- **Critical caveat:** exactly-once queue delivery within a visibility window does not guarantee exactly-once provider billing/side effects.
- **Additional findings:** voice polling consumes generation quota; split rate-limit buckets. Base64 audio cap occurs after synthesis; pre-generation streaming/output budget and artifact storage remain open.
- **Implementation:** none. No code, tests, dependencies, database, merge or deployment changed.

## Batch 100 — Explicit Capability Adapter Binding Contract

- **Status:** IN_RESEARCH / DRAFT; design only.
- **Document:** [103 — Explicit Capability Adapter Binding Contract](103-explicit-capability-adapter-binding-contract-batch100.md).
- **Current source:** main 56bb17cee4f6416a10aa33e1bd8664a921ac86aa.
- **Finding:** current adapter_binding is inferred from loader bytecode names/globals/closures and first callable; it is not a canonical handler identity for all loader shapes.
- **Recommendation:** explicit adapter_id + implementation_ref + adapter_version + schema refs, with dependency/fallback policy declared and runtime readiness/oracle/benchmark states kept separate.
- **CI:** split declaration/source linkage, optional adapter matrix, independent correctness and exact target-image readiness; run target Python 3.12 before forward-compatibility Python 3.13.
- **Implementation:** none. No code/tests/dependencies/database/merge/deployment changed.

## Batch 99 — Current Main Source-Drift Audit: Capability Metadata, Chemistry CI & Voice Ownership

- **Status:** IN_RESEARCH / DRAFT; source/config review only; CI pass and live deployment not verified.
- **Document:** [102 — Current Main Source-Drift Audit](102-current-main-source-drift-audit-batch99.md).
- **Source delta:** main advanced 53 commits beyond historical baseline; GitHub compare reports 18 changed files.
- **Positive changes:** lazy SymPy import; capability adapter metadata; static dependency/test-binding audit and CI; Chemistry optional-adapter smoke tests; authenticated voice-job owner binding; guest text-only playback path.
- **Residual gaps:** Python 3.13 Chemistry CI vs Render Python 3.12; ChemPy fallback not forced; adapter-binding resolution is heuristic; static test bindings are not correctness evidence; voice polling consumes synthesis quota; BackgroundTasks remain non-durable; guest voice is an owner decision.
- **Migration evidence:** voice ownership migration is tested against synthetic PostgreSQL schema; live Supabase migration/RLS not verified.
- **Implementation:** none. No tests, dependencies, database, merge or deployment changed.

## Batch 98 — Architecture Responsibility & Status Reconciliation Update Through Batch 97

- **Status:** IN_RESEARCH / DRAFT; owner approval pending.
- **Document:** `architecture/101-architecture-responsibility-and-status-reconciliation-through-batch97.md`.
- **Plan version:** 5.5.
- **Status correction:** detailed research history now indexed through Batch 97.
- **Roadmap correction:** architecture workstream phases are explicitly separated from sequential research batch IDs; stale/nonexistent filenames removed.
- **Governance correction:** proposed G20 source-rights/operation-permission gate and D14 owner decision added to the architecture follow-up.
- **Source freshness:** initial main baseline is historical; current main HEAD has not been comprehensively re-audited.
- **Link integrity:** four stale kinematics paths were corrected; README local Markdown links resolve against the repository tree.
- **Branch diff:** all changed paths are under architecture/ or docs/; no application source, tests, dependencies, database migrations, merge or deployment changed.
- **Implementation:** documentation only. No code, tests, dependencies, database, merge or deployment changed.


### Supplemental numeric lexer threat model

- **Status:** IN_RESEARCH / DRAFT; no parser implementation.
- **Document:** `architecture/61-numeric-lexer-adversarial-and-exact-value-policy.md`.
- **Scope:** locale/script ambiguity, grouping validation, Unicode signs, scientific notation, exact rational conversion, significant-figure metadata and bounded parser resource policy.
- **Key rule:** complete-token parsing with fail-closed ambiguity; never split malformed grouped/scientific numbers into smaller tokens.
- **Open decisions:** D01/D03/D04/D06, token/exponent budgets, mixed-script policy and display rounding.
- **Implementation:** none.


### Supplemental numeric evidence consistency audit

- **Status:** IN_RESEARCH / DRAFT; no owner decision inferred.
- **Document:** `architecture/62-numeric-evidence-cross-document-consistency-audit.md`.
- **Scope:** reconcile docs 30/32/34/38/40/42/50/51/59/60/61 for field names, unit scope, locale grammar, precision and semantic rules.
- **Key result:** document 40 remains canonical; doc 34 is historical; doc 60 extended units remain research candidates; doc 42's smaller D04 table is the owner decision proposal, not an approved allowlist.
- **Status:** D01/D03/D04/D05/D06/D09/D10/D11/D12/D13 remain OPEN; not ready for coding.

### Supplemental numeric research indexes

- [61 — Numeric Lexer Adversarial Grammar & Exact-Value Policy](61-numeric-lexer-adversarial-and-exact-value-policy.md).
- [62 — Numeric Evidence Cross-Document Consistency Audit](62-numeric-evidence-cross-document-consistency-audit.md).


## Batch 118 — Canonical Typed Capability Schema Contract & Admission Preflight

- **Status:** IN_RESEARCH / DRAFT; source-grounded schema architecture only.
- **Document:** [121 — Canonical Typed Capability Schema Contract & Admission Preflight Design](121-canonical-typed-capability-schema-contract-and-preflight-design-batch118.md).
- **Finding:** CapabilitySpec and EngineCapability store only required/input/output field names; DemandDrivenSubjectEngine and EngineRegistry check key presence and accept unknown fields; capability_catalog publishes field_types=not_declared and output type=not_declared.
- **Mismatches:** price_elasticity research field names differ from handler keys; python_static_analysis uses code, not source_code; Ohm's law declaration says all three required while handler needs exactly two non-null; probability_distribution declares operation required although handler default exists; projectile/work-energy and MIDI optional defaults are omitted from required-only manifest.
- **Contract:** one CCM should define namespaced identity, typed input/output schemas, null/default/union rules, units, limits, implementation identity, oracle/dependency/resource references and admission state. Generate Pydantic v2 validators and JSON Schema 2020-12 projections; retain handler validation as defense in depth.
- **Preflight:** raw body byte cap → strict JSON parse (duplicate keys and NaN/Infinity rejected) → identity/manifest → typed schema → semantic normalization → measured resource admission → handler → output schema/oracle → learner release.
- **Next:** reconcile these mismatches against current main, all route/client call sites and tests; then design a two-capability shadow-schema pilot. No code, tests, dependencies, database, merge or deployment changed.


## Batch 119 — Main-Branch Route/Client Compatibility & Schema Pilot Audit

- **Status:** IN_RESEARCH / DRAFT; read-only main-branch audit.
- **Document:** [122 — Main-Branch Route/Client Compatibility & Two-Capability Schema Pilot Audit](122-main-branch-route-client-compatibility-and-schema-pilot-audit-batch119.md).
- **Audited main:** `56bb17cee4f6416a10aa33e1bd8664a921ac86aa`.
- **Finding:** frontend sends only question + subject; model-generated capability payload is server-side. The schema gate belongs after QuestionRouter and must be repeated immediately before handler invocation.
- **Critical route issue:** `api/index.py` overwrites any direct calculator with `domain_query` whenever a non-general subject is explicitly selected. Direct calculators therefore do not work through the normal UI subject-selection path.
- **Pipeline gap:** TaskPlanner checks declaration/plan membership, GlobalCore checks required-key presence, and EngineOutputValidator has selected hand-maintained recomputations plus structural-only review; no generated typed output schema exists.
- **Pilot candidates:** `physics:linear_kinematics` (scalar physical inputs, units, t=0 nullable output) and `ict:base_conversion` (digit string, base enums, output-digit bounds). Both remain shadow-only until route compatibility is fixed and owner approval is given.
- **API boundary:** LessonRequest max question length is not a raw HTTP body byte cap; no request body limit middleware/config was found in api/index.py.
- **Next:** audit all GlobalCore/EngineRegistry call sites, define exact two-pilot JSON Schema/Pydantic contracts and raw JSON parsing boundary. No code, tests, dependencies, database, merge or deployment changed.


## Batch 120 — Complete Execution Call-Site, Bypass & Two-Pilot Contract Crosswalk

- **Status:** IN_RESEARCH / DRAFT; read-only source/test call-site audit and schema examples.
- **Document:** [123 — Complete Execution Call-Site, Bypass & Two-Pilot Contract Crosswalk](123-execution-callsite-bypass-and-two-pilot-schema-crosswalk-batch120.md).
- **Finding:** production has two execution paths: Orchestrator→GlobalCore→DemandDrivenSubjectEngine for subject capabilities, and Orchestrator→EngineRegistry for shared tools. Manifest/catalog calls are metadata-only.
- **Bypass:** GlobalCore.route and EngineRegistry.execute are callable below the orchestrator; both currently validate only payload type/key presence and neither enforces a typed schema or admission state. The subject engine validates required-key presence only.
- **Tests:** direct GlobalCore/engine/registry calls are intentional unit tests and do not prove API-to-lesson end-to-end reachability.
- **Pilot schemas:** draft JSON Schema projections for physics:linear_kinematics and ict:base_conversion. Base conversion's current Python arbitrary-precision integer output is not a safe cross-language exact JSON-number contract at the 4,096-character input ceiling; a versioned string output or numeric ceiling is required.
- **Required enforcement:** early router proposal validation plus authoritative revalidation at GlobalCore/EngineRegistry boundaries and output-schema validation before release.
- **Next:** audit the exact FastAPI/Starlette raw JSON parser boundary and define manifest digest propagation; then complete pilot compatibility/CI gate design. No code, tests, dependencies, database, merge or deployment changed.


## Batch 121 — Raw HTTP/JSON Parser Boundary & Manifest Digest Propagation Audit

- **Status:** IN_RESEARCH / DRAFT; read-only source and official documentation audit.
- **Document:** [124 — Raw HTTP/JSON Parser Boundary & Manifest Digest Propagation Audit](124-raw-http-json-parser-and-manifest-digest-propagation-audit-batch121.md).
- **Transport finding:** FastAPI app has no body-byte limit or strict JSON decoder. LessonRequest's 6,000-character limit applies after JSON parsing; it does not cap raw request bytes.
- **Parser finding:** Starlette Request.json calls Python json.loads(body); default Python JSON accepts NaN/Infinity and does not reject duplicate keys. No parse_constant/object_pairs_hook policy is configured.
- **Version finding:** FastAPI request-body limits are documented from 0.164.0, while requirements.txt only specifies fastapi>=0.115.0; exact FastAPI/Pydantic/Starlette versions are not locked. Do not trust a constructor argument without an ASGI-stack regression test.
- **Platform finding:** Vercel documents 4.5 MB default request and non-streamed response limits; these are platform ceilings, not MindLoom application policy. Render ingress cap remains unknown.
- **Digest finding:** TaskPlanner carries manifest_hash and manifest_schema_version; orchestrator checks hash, but not explicit schema version. Neither digest nor schema/payload identity is passed to GlobalCore/EngineRegistry or output validator.
- **Next:** specify exact strict-parser integration and the end-to-end immutable CCM digest/receipt envelope; then define tests that prove raw byte enforcement before parsing. No code, tests, dependencies, database, merge or deployment changed.


## Batch 122 — Strict JSON Boundary, CCM Digest Envelope & Admission Receipt Architecture

- **Status:** IN_RESEARCH / DRAFT; protocol specification only.
- **Document:** [125 — Strict JSON Boundary, CCM Digest Envelope & Admission Receipt Architecture](125-strict-json-boundary-ccm-digest-and-admission-receipt-architecture-batch122.md).
- **Transport design:** pure-ASGI byte counting before FastAPI parsing; strict UTF-8/JSON policy; duplicate keys, NaN/Infinity, oversized numeric tokens, nesting and node budgets rejected before capability execution.
- **Parser design:** compare a version-pinned custom route/request parser with bounded strict pre-parse/replay; avoid undocumented Starlette internals and unmeasured double parsing.
- **CCM identity:** immutable manifest digest binds capability, input/output schemas, adapter source digest, normalization, oracle, dependency, resource and release policy versions.
- **Receipts:** server-owned RouteProposal, InputValidation, Admission, Execution, OutputValidation and LessonRelease receipts; no client-supplied validation booleans. Revalidate at GlobalCore/EngineRegistry boundaries before handler invocation.
- **Cache policy:** schema/adapter/evidence caches keyed by immutable digests; mutable dependency readiness and kill-switch state remain per-run admission checks.
- **Next:** design the schema-pilot shadow telemetry, test harness and CI gate without application changes; then reconcile the explicit-subject override and API route tests. No code, tests, dependencies, database, merge or deployment changed.


## Batch 123 — Shadow Schema Telemetry, CI Gates & Target-Runtime Test Matrix

- **Status:** IN_RESEARCH / DRAFT; workflow/test audit and proposed CI only.
- **Document:** [126 — Shadow Schema Telemetry, CI Gates & Target-Runtime Test Matrix](126-schema-shadow-telemetry-ci-gates-and-target-runtime-test-matrix-batch123.md).
- **Existing CI:** core workflow runs Python 3.12 unittest discovery and API route import checks; dependency audit/optional adapter matrix runs Python 3.13; web playback and DB migration tests are separate.
- **Gaps:** no CCM schema generation, strict JSON/body-limit tests, direct GlobalCore/EngineRegistry schema enforcement tests, digest/payload receipt tests or successful full lesson route E2E test.
- **Shadow mode:** validates a copy of route payload, records bounded error codes/schema versions only, never changes route/output or invokes handlers twice, and does not store learner question/payload.
- **Pilot harness:** linear_kinematics and base_conversion remain internal shadow-only until the explicit subject-selection override is separately resolved.
- **Target parity:** exact FastAPI/Pydantic/Starlette lock absent; Python 3.12 is production target while optional adapter CI currently uses 3.13.
- **Next:** design deterministic API route tests and explicit-subject override compatibility matrix, then finish 58-schema parity baseline. No code, tests, workflows, dependencies, database, merge or deployment changed.


## Batch 124 — Deterministic Lesson API Route Tests & Explicit Subject Selection Policy

- **Status:** IN_RESEARCH / DRAFT; route policy and test design only.
- **Document:** [127 — Deterministic Lesson API Route Tests & Explicit Subject Selection Policy](127-deterministic-lesson-api-route-tests-and-explicit-subject-selection-policy-batch124.md).
- **Finding:** the public API can be tested without live AI/Supabase by using TestClient + FakeAI + real planner/orchestrator/GlobalCore/output validator in guest mode.
- **Current defect:** explicit dedicated subject selection unconditionally replaces a valid direct subject capability with domain_query.
- **Policy:** selected subject is authoritative; preserve a direct capability only when CCM ownership matches selected subject and schema/grounding pass. Reject cross-subject capability proposals. Missing/invalid calculation inputs should trigger clarification, not fabricated calculation output.
- **Test matrix:** Physics kinematics, ICT base conversion, cross-subject mismatch, missing inputs, unknown capability, Mathematics equation, shared arithmetic, Science/global AI, aliases and no duplicate handler invocation.
- **Migration:** characterize current behavior first, add policy tests, shadow without changing output, obtain owner approval, then implement behind a rollback path.
- **Next:** finish 58-capability CCM parity inventory and draft canonical schemas for both pilot capabilities, including exact field/output semantics. No code, tests, workflows, dependencies, database, merge or deployment changed.


## Batch 125 — Complete 58-Capability Contract Parity & Schema Migration Baseline

- **Status:** IN_RESEARCH / DRAFT; consolidated source evidence only.
- **Document:** [128 — Complete 58-Capability Contract Parity & Schema Migration Baseline](128-complete-58-capability-contract-parity-and-schema-migration-baseline-batch125.md).
- **Central schema state:** 0/58 complete typed input schemas and 0/58 complete typed output schemas. Handler-local checks exist but remain decentralized.
- **Route parity:** 16 direct R+V, 6 router-only, 2 validator-only, 3 missing from both; all 31 shared helper wrappers are missing from both.
- **Verification:** 7 direct capabilities have independent recomputation paths; this is not full oracle coverage. All 58 still lack measured target resource profiles.
- **Contract conflicts:** Ohm's law two-of-three, price_elasticity key mismatch, python_static_analysis code/source_code mismatch, probability_distribution operation default, physics optional defaults, MIDI concert_a_hz/tuning_hz alias, ChemPy/SymPy parser bounds, request-controlled spaCy model and test-specific hypothesis_test schemas.
- **P0 resource risks:** categorical_crosstab dense output, hypothesis_test aggregate 10M observations, DNA output amplification, frequency/mode rows, Python AST depth/findings, native Chemistry parsing/solver.
- **Next:** complete exact schema source reconciliation for the shared helper outlier z_score_standardization and derive output schema candidates from handler returns/fixtures; then design the two-pilot CCM registry records. No code, tests, dependencies, database, merge or deployment changed.


## Batch 126 — Source-Derived Success Output Shape Inventory for All 58 Capabilities

- **Status:** IN_RESEARCH / DRAFT; source-derived output inventory only.
- **Document:** [129 — Source-Derived Success Output Shape Inventory for All 58 Capabilities](129-source-derived-success-output-shape-inventory-for-58-capabilities-batch126.md).
- **Scope:** first-pass extraction of success keys and nested shapes from all 27 direct and 31 shared-helper handlers.
- **New exact reconciliation:** psychology:z_score_standardization requires only `values`, 2–10,000 finite numeric values, rejects zero population SD and returns mean, population_standard_deviation, z_scores, method and limitations. Document 128 corrected accordingly.
- **Output variants:** ChemPy/SymPy reaction_balance differ; probability_distribution and hypothesis_test require discriminated unions; Ohm's law output depends on which two values are supplied; English text profile differs by spaCy path.
- **Nullable outputs:** kinematics average velocity at t=0, statistics sample variance for n=1, training monotony/strain at zero SD, and selected statistical boundary results.
- **Output risks:** DNA full-length strings, crosstab dense matrix, 100K frequency/mode rows, D'Hondt 10K allocation trace, Python static-analysis findings and raw-input echoes.
- **Next:** design exact CCM registry records for the two pilot capabilities, with output union/nullable semantics and adapter mapping; then create source-to-schema parity acceptance fixtures. No code, tests, dependencies, database, merge or deployment changed.


## Batch 127 — Two-Pilot Canonical Capability Manifest Records & Schema Adapter Design

- **Status:** IN_RESEARCH / DRAFT; candidate CCM records only.
- **Document:** [130 — Two-Pilot Canonical Capability Manifest Records & Schema Adapter Design](130-two-pilot-canonical-capability-manifest-records-and-schema-adapter-design-batch127.md).
- **Pilot A:** physics:linear_kinematics — typed SI scalar inputs; t=0 nullable average velocity; output cross-field invariants; stdlib adapter; oracle/resource remain unverified/unmeasured.
- **Pilot B:** ict:base_conversion — bounded digit string + base enums; current Python big-int output requires versioned decimal_text output v2 adapter for cross-language exactness.
- **Exact output ceilings:** for 4,096 hex digits, decimal output is at most 4,933 digits and binary output at most 16,384 digits; these are mathematical output-length bounds, not resource budgets.
- **CCM records:** identity, input/output schema refs, adapter digest, normalization/validation/oracle/dependency/resource profiles, route state and admission state specified for both.
- **Current route limitation:** both are shadow-only because explicit subject selection still overwrites direct capability with domain_query.
- **Next:** build source-to-schema acceptance fixture design for both pilots and define deterministic cross-language digest vectors. No CCM/schema/application code or tests were generated or run.


## Batch 128 — Two-Pilot Source-to-Schema Acceptance Fixtures & Cross-Language Digest Vectors

- **Status:** IN_RESEARCH / DRAFT; fixture specification only.
- **Document:** [131 — Two-Pilot Source-to-Schema Acceptance Fixtures & Cross-Language Digest Vectors](131-two-pilot-source-schema-acceptance-fixtures-and-cross-language-digest-vectors-batch128.md).
- **Physics fixtures:** five exact kinematics cases, including negative displacement and t=0 nullable average; invalid type/unit/source-grounding cases and cross-field output invariants.
- **Base-conversion fixtures:** all 16 source/target base pairs, invalid digit/base cases, leading zeros, case normalization and max-length behavior.
- **Exact max output:** 4,096 hex digits can yield 4,933 decimal digits or 16,384 binary digits; these are output-length ceilings, not CPU/RSS budgets.
- **Parser fixtures:** duplicate keys, NaN/Infinity, UTF-8, oversized body, numeric token and nesting/node limits.
- **JCS vectors:** seven canonical UTF-8 JSON/SHA-256 vectors include key order, Bengali text, big integer string, null, array order, negative zero and exponent formatting.
- **Next:** design deterministic source-to-schema parity checks and the generated CCM artifact format, then decide the lock-file and canonicalization implementation. No tests or code were added/run.

## Batch 129 — CCM Artifact Layout, Deterministic Generation, Schema Parity Gates & Python Lock Strategy

- **Status:** IN_RESEARCH / DRAFT; artifact/build design only.
- **Document:** [132 — CCM Artifact Layout, Deterministic Generation, Schema Parity Gates & Python Lock Strategy](132-ccm-artifact-layout-deterministic-generation-schema-parity-and-python-lock-strategy-batch129.md).
- **Canonical source:** versioned JSON CCM records + versioned input/output schemas and rule/profile references. Separate 58 domain capabilities, 3 shared global tools and 50 retrieval declarations.
- **Adapter safety:** manifest IDs resolve only through a code-owned static adapter registry; no dynamic imports from manifest strings.
- **Generation:** build-time Pydantic v2 models, JSON Schema 2020-12 projections, router/planner/validator maps, digest and parity report; generated outputs are immutable and CI-checked.
- **Canonicalization:** RFC 8785 JCS for manifest/payload digests; exact large integers/decimals remain strings; runtime readiness remains in admission receipts.
- **Dependency strategy:** pip-tools proposed as build-time compiler; requirements.in source → exact-pinned/hash-generated requirements.txt; optional dependency locks stay separate; Python 3.12 is required production parity.
- **Next:** finish the two pilot's rule-ID registry and exact error model, then define migration/rollback and shadow telemetry storage. No code, lockfiles, workflows or tests changed.


### Batch 129 canonical-source consistency correction

The initial Batch 129 draft proposed hand-authored JSON CCM records as the source and generated Pydantic models from them. That conflicted with the previously reviewed decisions in documents 24, 26 and 40. Document 132 was corrected:
- **Canonical source:** CapabilitySpec declarations + Pydantic v2 input/output model classes referenced by each spec.
- **Generated artifacts:** CapabilityCatalog serializes the CCM manifest and Pydantic emits JSON Schema projections.
- **No duplicate FieldContract/JSON registry:** do not maintain a second hand-authored field schema.
- **Static model classes:** first-slice default; no per-request/dynamically generated model classes.
- D68/D69 are resolved accordingly. This correction is part of Batch 129, not a new implementation decision.

## Batch 130 — Pilot Validation Rule IDs, Canonical Error Taxonomy & Failure Mapping

- **Status:** IN_RESEARCH / DRAFT; rule metadata and error mapping only.
- **Document:** [133 — Pilot Validation Rule IDs, Canonical Error Taxonomy & Failure Mapping](133-pilot-validation-rule-ids-canonical-error-taxonomy-and-failure-mapping-batch130.md).
- **No duplicate numeric evidence:** reuse document 40 QuantityEvidence field names, document 32 semantic/conversion rule IDs and document 40 formula/assumption IDs.
- **ICT-specific rules:** allowed radix set, digit grammar, sign/whitespace policy, uppercase output, exact decimal_text v2 and output length ceilings.
- **Error model:** extend existing ExecutionResult.error and document 40 failure_code; preserve existing retry_advice and release/execution/verification states.
- **Error semantics:** distinguish malformed HTTP request from internal LLM route proposal failure; invalid model proposals must not become learner-facing 422 responses or unverified calculation prose.
- **Next:** design per-capability migration/rollback and privacy-minimized shadow telemetry persistence; then produce the implementation approval checklist. No code, tests, dependencies, database, merge or deployment changed.


## Batch 131 — Per-Capability Schema Migration, Rollback, Shadow Telemetry & Approval Gates

- **Status:** IN_RESEARCH / DRAFT; governance/rollout design only.
- **Document:** [134 — Per-Capability Schema Migration, Rollback, Shadow Telemetry & Approval Gates](134-per-capability-schema-migration-rollback-shadow-telemetry-and-approval-gates-batch131.md).
- **Lifecycle:** LEGACY_TRANSITION → REPORT_ONLY → SHADOW → ENFORCE → CANARY → PRODUCTION_ADMITTED, with route state and production admission tracked independently.
- **No fail-open:** once ENFORCE is active, schema failure blocks handler invocation; kill switch disables the capability and returns clarification/conceptual fallback, never the untyped legacy handler.
- **Telemetry:** structured logs/aggregate metrics first; schema IDs, capability, error code, field path, size/latency buckets only. Raw learner question, payload, values, tokens and provider prompts are prohibited.
- **Rollback:** revert the full contract bundle (CapabilitySpec/model, manifest digest, schemas, adapter, route and release policy), not just the handler. Base conversion v2 needs explicit decimal_text consumer migration.
- **Approval:** complete owner checklist includes D01 physical bounds, strict parser/body cap, target Python 3.12 lock, independent oracle, resource/cancellation profile, route E2E and subject-selection fix.
- **Next:** produce a consolidated architecture consistency/decision register and final pre-implementation gate; do not implement until owner approval. No code, tests, dependencies, database, merge or deployment changed.


## Batch 132 — Architecture Consistency Audit, Namespaced Decision Register & Pre-Implementation Gate

- **Status:** IN_RESEARCH / DRAFT; consistency audit and gate definition only.
- **Document:** [135 — Architecture Consistency Audit, Namespaced Decision Register & Pre-Implementation Gate](135-architecture-consistency-audit-namespaced-decision-register-and-preimplementation-gate-batch132.md).
- **Canonical-source reconciliation:** CapabilitySpec + referenced Pydantic v2 input/output models are canonical; CapabilityCatalog emits CCM and JSON Schema projections. Early FieldContract/JSON-source proposals are explicitly superseded.
- **Numeric evidence:** document 40 QuantityEvidence/release envelope and document 32 semantic/conversion rule catalogue remain canonical. Kinematics output uses formula_ids/assumption_id.
- **Decision namespace:** existing domain D01–D26 remain separate; new architecture decisions use CCM-D23 onward to avoid ID collisions.
- **Remaining blockers:** 0/58 typed central schemas, no strict body/parser boundary, no exact dependency lock, no independent oracle completion, 0 measured resource profiles, explicit-subject route override unresolved, no full successful lesson route E2E.
- **Implementation gate:** BLOCKED. Documentation/research may continue, but no runtime implementation, lockfile, DB, merge or deployment until explicit owner approval.
- **Next:** verify source parity for pilot Pydantic model requirements and produce a file-by-file implementation plan with exact acceptance criteria; keep it research-only pending approval.


## Batch 133 — Two-Pilot Pydantic Source-Parity Audit & File-Level Implementation Plan

- **Status:** IN_RESEARCH / DRAFT; source audit and implementation planning only.
- **Document:** [136 — Two-Pilot Pydantic Source-Parity Audit & File-Level Implementation Plan](136-two-pilot-pydantic-source-parity-and-file-level-implementation-plan-batch133.md).
- **Audited main:** `56bb17cee4f6416a10aa33e1bd8664a921ac86aa`; source SHAs recorded in document 136.
- **Kinematics:** strict Pydantic numeric semantics must match JSON Schema number semantics and actual Python-dict route validation; output adapter must map handler equation/assumption strings to canonical formula/assumption IDs; D01 magnitude policy remains open.
- **Base conversion:** the 4,096-hex-digit maximum produces exactly 4,933 decimal digits, not 4,934. CPython 3.12 defaults to a 4,300-digit int→decimal-string conversion limit, so the proposed `str(decimal)` adapter fails at the advertised maximum. Do not disable the global interpreter limit; choose a bounded decimal conversion or a lower input ceiling.
- **Compatibility:** current handler coercion is broader than proposed strict schemas; output v2 changes legacy `decimal:int` to `decimal_text:str`; existing output-validator and route consumers require explicit migration.
- **Implementation plan:** static Pydantic models, CapabilitySpec model references, static adapter mapping, generated CCM/JSON Schema, route/validator integration, exact dependency lock, oracle and API serialization tests are sequenced file-by-file.
- **No implementation approval:** no code, tests, dependencies, lockfiles, database, merge or deployment changed. Production admission remains NONE.
- **Next:** reconcile all source and consumer paths for the two pilot outputs, then produce the final owner decision package and exact staged PR acceptance checklist. Do not start runtime edits without explicit approval.


## Batch 134 — Pilot Output Consumer Call-Graph & Staged PR Acceptance Plan

- **Status:** IN_RESEARCH / DRAFT; read-only call-graph and release planning.
- **Document:** [137 — Pilot Output Consumer Call-Graph & Staged PR Acceptance Plan](137-pilot-output-consumer-callgraph-and-staged-pr-acceptance-plan-batch134.md).
- **Consumer trace:** handler → output validator → `format_engine_context` → lesson generation → API response → frontend. The frontend currently renders lesson steps and has no direct typed/rendered capability-result panel.
- **Base conversion:** the teacher-context formatter drops any serialized result above 6,000 characters. A 16,384-digit binary result is therefore silently omitted; the 4,933-digit integer also triggers the CPython 4,300-digit decimal conversion guard during JSON context serialization.
- **Verification correction:** current kinematics and base-conversion output-validator recomputations are second code-path consistency checks, not independent oracles; base conversion repeats the same `int(value, base)` + `divmod` approach.
- **Kinematics:** canonical formula/assumption IDs need a code-owned presentation projection so the teacher model can explain them without restoring free-form handler provenance.
- **Reachability:** explicit non-general subject selection currently replaces direct capability proposals with `domain_query`; CCM-D55/60 approval is still required.
- **PR sequence:** separate decision freeze, typed models, output adapters/oracles, generated CCM/route parity, teacher context/UI, and lock/CI/rollout stages. Exact acceptance and rollback conditions are documented.
- **No implementation:** no application code, tests, dependencies, lockfiles, database, merge or deployment changed.
- **Next:** finalize a consolidated owner decision package, evidence checklist and PR-0 scope. Continue research only; no runtime changes without explicit approval.


## Batch 135 — Consolidated Pilot Owner Decision Brief & PR-0 Contract Freeze

- **Status:** IN_RESEARCH / DRAFT; owner decision package only.
- **Document:** [138 — Consolidated Pilot Owner Decision Brief & PR-0 Freeze Checklist](138-consolidated-pilot-owner-decision-brief-and-pr0-freeze-checklist-batch135.md).
- **Numeric boundary reconciliation:** exact raw decimal lexeme, lexical precision and rational SI value remain in QuantityEvidence; Pydantic validates normalized payload structure; a checked float bridge is only a compatibility boundary for the current float-only v1 handler. It is not an exact-rational calculation claim.
- **Physics decisions:** D01 depends on D15; D03/D09/D23 must be approved together; D04/D18/D19/D20/D21 control units, tokenization and field binding; D22/D10 control oracle evidence.
- **ICT decisions:** input grammar, strict radix types, decimal_text v2, CPython 3.12 digit limit, maximum input and long-result learner presentation must be resolved together.
- **Architecture decisions:** CCM-D39, D55/D60, D61–D64, D82–D89 are mapped to the exact implementation/rollout gates.
- **PR-0:** documentation/decision freeze only; no code until mandatory decisions are approved or explicitly deferred with affected capability disabled/narrowed.
- **No approvals inferred:** no owner decisions recorded as approved; implementation approval NOT GRANTED; production admission NONE.
- **No implementation:** no code, tests, dependencies, lockfiles, database, merge or deployment changed.
- **Next:** prepare a final source-to-decision traceability audit: each owner decision must point to the exact source contract, runtime enforcement point, independent evidence and rollback trigger. Continue research only.


## Batch 136 — Pilot Owner-Decision-to-Source Traceability & Rollback Evidence Matrix

- **Status:** IN_RESEARCH / DRAFT; read-only traceability audit.
- **Document:** [139 — Pilot Decision-to-Source Traceability & Rollback Evidence Matrix](139-pilot-owner-decision-source-traceability-and-rollback-evidence-matrix-batch136.md).
- **Coverage:** D01–D26, ICT-01–09 and relevant CCM decisions mapped to current source state, authoritative enforcement point, independent evidence, implementation PR and rollback trigger.
- **Current gaps:** exact numeric evidence/field binding, approved unit registry, semantic sign/frame gates, independent oracles, typed models/adapters, large-output learner delivery, strict route reachability and exact dependency lock are absent or partial.
- **Verification classification:** existing kinematics/base-conversion output-validator calculations are internal consistency checks, not independent oracles.
- **Evidence contract:** every passing decision must bind source/schema/adapter/dependency/fixture/oracle/environment digests, run ID, reviewer and rollback target.
- **PR-0:** remains BLOCKED; no owner decisions approved, no implementation approval, no production admission.
- **No implementation:** no code, tests, dependencies, database, merge or deployment changed.
- **Next:** audit the source-level numeric lexer and QuantityEvidence implementation/reachability against the canonical contract, then define a no-loss exact-token bridge acceptance corpus. Continue research only.


## Batch 137 — Numeric Lexer & QuantityEvidence Reachability Audit

- **Status:** IN_RESEARCH / DRAFT; source audit and corpus design only.
- **Document:** [140 — Numeric Lexer & QuantityEvidence Reachability Audit](140-numeric-lexer-quantity-evidence-reachability-and-exact-token-corpus-batch137.md).
- **Source finding:** no numeric lexer, QuantityEvidence, FieldAssignment, unit registry or semantic quantity module exists in audited main source. The current QuestionRouter asks the LLM to create numeric payload values and checks only whether values appear somewhere in the question.
- **Confirmed defects:** scientific notation split, trailing-zero precision lost, Bangla grouping split, leading-decimal missed, Unicode minus lost, no source spans, no unit conversion, no semantic token-to-field binding.
- **Critical examples:** a wrong field swap can pass if values all occur in the question; 60 km/h may be accepted as 60 m/s, while a correct 50/3 m/s conversion can fail presence matching.
- **QuantityEvidence:** canonical receipt/field assignment exists in docs only; no runtime record is constructed or bound to execution.
- **Offset correction:** document 82 now explicitly defers to document 40: persist codepoint offsets only; derive UTF-8/UTF-16 offsets from the original string at the boundary that needs them.
- **Acceptance corpus:** exact lexeme, Bangla/English grouping, sign/exponent, unit/dimension, semantic binding, source offsets, float underflow/overflow and pre-allocation limits specified.
- **No implementation:** no code, tests, dependencies, database, merge or deployment changed.
- **Next:** perform an independent numeric-grammar and unit-alias collision audit against CLDR/BIPM/NIST and the candidate MindLoom unit table; then produce a versioned D04/D19/D20 approval-ready unit/locale profile with ambiguity and unsupported-unit rules. Continue research only.


## Batch 138 — D04/D19/D20 CLDR/BIPM/NIST Locale & Unit Profile

- **Status:** IN_RESEARCH / DRAFT; standards audit and candidate profile only.
- **Document:** [141 — D04/D19/D20 CLDR/BIPM/NIST Locale & Unit Profile](141-d04-d19-d20-cldr-bipm-nist-locale-and-unit-profile-batch138.md).
- **CLDR correction:** Bangla `bn` default is `latn`; native is `beng`. The default/Latin decimal pattern is 3-3; native Bengali-digit pattern is 3-2. D19 must use explicit profiles and must not infer grouping from language alone.
- **BIPM correction:** repeated slash notation such as `km/h/s` and `mph/s` is not an approved canonical unit expression without brackets. `km/h²` and `km/(h·s)` differ by 3,600 and must never be conflated.
- **Exact factors:** km/h→m/s = 5/18; international mi/h→m/s = 1397/3125; ft/s→m/s = 381/1250; km/h²→m/s² = 1/12960; km/(h·s)→m/s² = 5/18. All remain candidate factors until D04 approval.
- **Rounding:** NIST requires conversion rounding consistent with the original quantity's maximum possible rounding error; do not blindly copy the input significant-figure count.
- **Unicode:** avoid broad NFKC over source text because superscript/unit/fraction compatibility characters may be transformed.
- **Docs corrected:** documents 60 and 82 now carry CLDR default/native and repeated-slash clarification notes.
- **Owner decisions:** D04, D19 and D20 remain OPEN; no code, tests, dependencies, database, merge or deployment changed.
- **Next:** construct a collision-tested canonical unit/alias table with source evidence and reviewer fields, then prepare a separate bilingual term adjudication corpus from official textbook pages. Continue research only.


## Batch 139 — Collision-Tested Kinematics Unit/Alias Register & NCTB Term-Review Queue

- **Status:** IN_RESEARCH / DRAFT; candidate registry and review packet only.
- **Document:** [142 — Kinematics Unit/Alias Collision Register & NCTB Term-Review Queue](142-collision-tested-kinematics-unit-alias-table-and-nctb-term-review-queue-batch139.md).
- **Unit registry:** candidate canonical units, exact rational factors, alias classes, case sensitivity, reviewer/provenance fields and 15 collision classes recorded.
- **Standards corrections:** repeated-slash aliases disabled; `km/h²` and `km/(h·s)` kept separate (3,600× factor difference); colloquial aliases such as sec/hr/mps/kmph/mph/g are disabled by default.
- **NCTB evidence limitation:** 2026 Physics page pointers come from third-party OCR metadata and all remain `verified:false`; official PDF page-image review was not completed. A private 2025 guide was excluded as non-authoritative/copyrighted.
- **Term queue:** candidate Bangla/English concepts (দ্রুতি/বেগ, দূরত্ব/সরণ, ত্বরণ, মন্দন, etc.) mapped to review page targets; no term marked official/verified.
- **Owner decisions:** D04, D19 and D20 remain OPEN.
- **No implementation:** no code, tests, dependencies, database, merge or deployment changed.
- **Next:** build the reviewer-ready official NCTB page verification protocol and rights-safe evidence record; resolve PDF access/source hash and page-image review before approving any Bangla term. Continue research only.


## Batch 140 — NCTB Official Page Verification, Statutory Rights Correction & AI Licence Gate

- **Status:** IN_RESEARCH / DRAFT; legal/source workflow only; no licence obtained.
- **Document:** [143 — NCTB Official Page Verification, Statutory Rights Correction & AI Licence Gate](143-nctb-official-page-verification-statutory-rights-correction-and-ai-licence-gate-batch140.md).
- **Critical legal correction:** NCTB Act 2018 section 16(2) expressly vests copyright (`গ্রন্থস্বত্ব`) in all textbooks and other books **published by the Board**. Earlier docs 97–99 misread this as `প্রচ্ছদ` (cover); the error is corrected in all three documents.
- **Scope distinction:** section 16(1) covers published or approved textbooks for prescription; section 16(2) copyright vesting applies to Board-published books. Exact 2026 edition publication/imprint must be verified.
- **Copyright Rules 2026:** the official Copyright Office PDF is explicitly a preliminary draft; proposed Rule 44 is not treated as current law or general commercial AI permission.
- **NCTB page review:** official PDF source/imprint/hash/page-image verification is still pending; third-party OCR page pointers remain unverified.
- **Rights status:** NCTB is the statutory rightsholder if section 16(2) applies, but MindLoom has no operation-specific licence. Full-text OCR/storage/embedding/RAG/translation/public display/vendor processing/model training remain BLOCKED.
- **Docs corrected:** 97, 98, 99 and 142 contain statutory/rights-gate addenda.
- **No implementation:** no code, tests, dependencies, database, merge or deployment changed.
- **Next:** perform a final cross-document consistency and citation audit of the NCTB rights correction; verify that every earlier “cover-only” claim is removed or explicitly superseded, and update the legal decision register/README with the corrected conditional ownership rule. Continue research only.


## Batch 141 — NCTB Rights Cross-Document Consistency & Citation Audit

- **Status:** IN_RESEARCH / DRAFT; legal/source consistency review.
- **Document:** [144 — NCTB Rights Cross-Document Consistency Audit](144-nctb-rights-cross-document-consistency-audit-batch141.md).
- **Scan:** NCTB/rights documents 91, 93–100, 142–143 reviewed for conflicting ownership and exception claims.
- **Correction propagation:** the only operative cover-only claim was in document 95's supplemental section and document 97's earlier analysis; both are corrected. Documents 98/99/142/143 reflect the corrected section 16(2) position.
- **Canonical rule:** NCTB Act 2018 s16(2) vests copyright in Board-published textbooks/books; s16(1) published-or-approved wording is not the same as s16(2) Board-publication condition.
- **Rules status:** Copyright Rules 2026 PDF is preliminary draft only; proposed Rule 44 is not current law. The 2006 Rules/2023 s70(1) mapping remains unresolved.
- **2026 edition:** exact Board-publication/imprint status and third-party component rights remain UNKNOWN; MindLoom licence NOT OBTAINED.
- **No implementation:** no code, tests, dependencies, database, merge or deployment changed.
- **Next:** perform final evidence provenance and claim-status audit for the 2026 NCTB metadata and term review queue; downgrade any OCR-derived or third-party assertion that is not backed by an official page image or primary record. Continue research only.


## Batch 142 — NCTB 2026 Metadata Provenance, OCR Claim-State & Bilingual Page-Pointer Audit

- **Status:** IN_RESEARCH / DRAFT; third-party metadata audit only.
- **Document:** [145 — NCTB 2026 Metadata Provenance & OCR/Page-Pointer Audit](145-nctb-2026-metadata-provenance-ocr-and-bilingual-page-pointer-audit-batch142.md).
- **Manifest:** nctb-mcp v0.3.0 reports 57 books, 1,299 topics, 955 objectives, 218 worked examples, 1,610 exercise pointers and 0 human-verified items.
- **Physics:** Bangla and English each have 190 topics and 0 verified; 52 Bangla and 3 English agent-checked rows remain unverified. Bangla review flags include OCR-digit confusion, English-number pairing and added-by-hand items.
- **Page pointers:** Bangla/English printed and PDF pages differ; 2.4, 2.5 and 2.6 mappings are recorded separately. Bangla 2.6 title_alt is null and must not be copied from English.
- **PDF provenance:** hashes/file sizes/page counts are third-party assertions; MindLoom did not retrieve bytes or recompute hashes. Official listing/title/imprint still require primary verification.
- **Rights:** metadata CC BY 4.0 does not automatically license copied NCTB headings/objectives or underlying textbook content.
- **Term status:** all Bangla/English candidate terms remain CANDIDATE/PENDING; none verified.
- **No implementation:** no code, tests, dependencies, database, merge or deployment changed.
- **Next:** final audit the NCTB source/rights/term-review claim states and reconcile the unit/locale tables with the unverified textbook evidence; do not promote any NCTB term until official page-image and human review. Continue research only.


## Batch 143 — NCTB Source-Tier, Rights-State & Bangla Physics Lexicon Claim Audit

- **Status:** IN_RESEARCH / DRAFT; evidence classification only.
- **Document:** [146 — NCTB Source-Tier & Bangla Physics Lexicon Claim-State Audit](146-nctb-source-tier-rights-state-and-bangla-physics-lexicon-claim-audit-batch143.md).
- **Source tiers:** primary legislation/standards, official NCTB page images, other official educational sources, third-party copies/transcriptions, OCR metadata and model hypotheses are now separate evidence classes.
- **NCTB term state:** no Bangla Physics term is verified against an official 2026 NCTB page image. BOU/Teachers Portal support general educational semantics but cannot prove NCTB wording.
- **Unit alias correction:** CLDR `mph/kph/sec/মি/সেক/সেঃ/মিঃ` forms are display candidates only, not canonical parser aliases.
- **Document 61 corrected:** 2018/2026 third-party source discrepancies are provisional until official NCTB page-image review; not confirmed NCTB printing errors.
- **Rights:** section 16(2) ownership is conditional on Board publication; exact 2026 edition and third-party components remain unverified; MindLoom licence not obtained.
- **No implementation:** no code, tests, dependencies, database, merge or deployment changed.
- **Next:** finalize the source-evidence registry schema and the exact status-transition rules so no third-party OCR/LLM result can be promoted to official or verified by mistake. Continue research only.


## Batch 144 — Curriculum Source Evidence Registry Schema & Claim-State Machine

- **Status:** IN_RESEARCH / DRAFT; schema/state-machine design only.
- **Document:** [147 — Curriculum Source Evidence Registry & Claim-State Machine](147-curriculum-source-evidence-registry-schema-and-claim-state-machine-batch144.md).
- **Entities:** immutable SourceAsset, EditionRecord, PageLocator, EvidenceSpan, ClaimEvidence, TermEntry, UnitDefinition/UnitAlias, RightsRecord and append-only ReviewEvent.
- **Status dimensions:** source acquisition, edition identity, page review, transcription, semantic adjudication, standard verification, rights and claim state remain orthogonal; no generic `verified` boolean.
- **No-promotion guards:** OCR/agent_checked/LLM/third-party metadata cannot transition to NCTB_VERIFIED; BOU/Teachers Portal corroboration remains non-NCTB; Board-approved-only does not satisfy section16(2) Board-published condition.
- **Rights:** license operation scope is separate from statutory owner identity; expiry/revocation invalidates dependent use.
- **Unit aliases:** CLDR display-only forms cannot become parser aliases without D04 approval; exact rational factors and collision tests required.
- **No implementation:** no source code, JSON Schema, DB migration, tests, dependencies, merge or deployment changed.
- **Next:** threat-model the evidence registry and source-acquisition pipeline for forged sources, stale hashes, SSRF/redirect abuse, OCR prompt injection, Unicode confusables, replay and reviewer-role abuse. Continue research only.


## Batch 145 — Curriculum Evidence Registry Threat Model & Source-Acquisition Security

- **Status:** IN_RESEARCH / DRAFT; threat model only.
- **Document:** [148 — Curriculum Evidence Registry Threat Model](148-curriculum-evidence-registry-threat-model-and-source-acquisition-security-batch145.md).
- **Threats covered:** SSRF/DNS rebinding/redirects, forged official mirrors, malicious PDF objects/actions/decompression bombs, hidden-text and OCR prompt injection, Unicode confusables/bidi controls, reviewer-role abuse, stale-hash replay, false/expired licences and parser/OCR supply chain.
- **Controls specified:** exact host/path allowlists, per-hop redirect checks, DNS/IP pinning, isolated fetch/parser/OCR workers, hard resource limits, visible-page/OCR comparison, no LLM write/tool authority, dual human review, append-only events, source/page hash binding, operation-specific licence checks and revocation invalidation.
- **Security standards:** OWASP SSRF/file upload/LLM prompt-injection, Unicode UTS #39/UAX #15, NIST FIPS 180-4 and SLSA provenance.
- **No implementation/tests:** no security control has been implemented or tested; resource limits remain UNKNOWN pending isolated benchmarks.
- **Next:** map this threat model to existing MindLoom runtime/source boundaries and current controls, identify controls already present versus missing, then produce a minimum secure implementation order without duplicating existing policy/runtime code.

- [149 — Curriculum Evidence Registry Runtime Integration Audit (Batch 146)](149-curriculum-evidence-registry-runtime-integration-audit-batch146.md) — compares the canonical registry design with current RAG, PDF/OCR, API and Supabase migration sources; defines a safe adapter and additive migration boundary.

- [150 — Curriculum Evidence Registry Relational Model & Transition Design (Batch 147)](150-curriculum-evidence-registry-relational-model-and-transition-design-batch147.md) — normalized entities, source/blob identity, rights operations, reviewer grants, atomic transitions, RAG outbox and migration dependency graph.

- [151 — Supabase Migration Security & Reviewer Identity Boundary (Batch 148)](151-supabase-migration-security-and-reviewer-identity-boundary-batch148.md) — audits all nine committed migrations, default-privilege gaps, private-schema pattern, RPC ACLs and human reviewer identity requirements.

- [152 — Curriculum Registry Database Test Architecture (Batch 149)](152-curriculum-registry-database-test-architecture-and-security-acceptance-batch149.md) — pgTAP/schema/RLS/function ACL/reviewer separation/replay/concurrency/rights/outbox/Storage test matrix; no tests written or run.

- [153 — Shared RAG Runtime Durability & Ingestion Reachability Audit (Batch 150)](153-shared-rag-runtime-durability-and-ingestion-reachability-audit-batch150.md) — confirms the Render Free blueprint has ephemeral local storage, traces all 25 subject-engine retrieval paths, and distinguishes reachable retrieval code from durable production ingestion.


## Batch 151 — Supabase Free-Tier & R2 Durable Storage Feasibility Assessment

- **Status:** IN_RESEARCH / DRAFT; public official-plan research and repository architecture assessment only.
- **Document:** [154 — Supabase Free-Tier & R2 Durable Storage Feasibility Assessment](154-supabase-free-tier-and-r2-durable-storage-assessment-batch151.md).
- **Supabase Free constraints:** 500 MB database quota, 1 GB Storage quota, 50 MB global upload limit, shared 500 MB RAM class, possible pause after seven days of low activity, and no automatic daily database backups.
- **Disk distinction:** Free's 2 GB physical disk is separate from the 500 MB database-size quota; WAL can exhaust physical disk independently and 95% disk usage can trigger read-only mode.
- **Backup gap:** Supabase database backups do not include Storage object bytes; complete recovery needs a database export plus independently verified object inventory and binary copies.
- **R2 option:** Cloudflare R2 Standard publishes 10 GB-month, 1 million Class A, 10 million Class B and free Internet egress per month. It is a candidate object store, not a replacement for Postgres metadata, RLS, registry or review policy.
- **Architecture direction:** Postgres owns source metadata/rights/review; a private object store owns original bytes; search/RAG is a rebuildable projection. No embeddings are approved for the initial registry because vectors can consume the Free database quota rapidly.
- **Unknowns:** actual Supabase organization/project plan and usage, backup/export status, Storage policies, Cloudflare R2 account/usage, live Render configuration and real source-data growth remain UNKNOWN.
- **No implementation:** no code, SQL, migration, bucket, account setting, tests, dependency, merge or deployment changed.
- **Next:** obtain explicit authorization for the correct Supabase project and conduct a read-only quota/security/backup inspection; inspect R2 only if the owner wants it considered. Then produce an actual $0 capacity forecast and recovery drill design before choosing the provider.


## Batch 152 — RAG Ingestion, Storage Ownership & API Boundary Audit

- **Status:** IN_RESEARCH / DRAFT; source-code and test-reference audit only.
- **Document:** [155 — RAG Ingestion, Storage Ownership & API Boundary Audit](155-rag-ingestion-storage-ownership-and-api-boundary-audit-batch152.md).
- **API/UI reachability:** re-read all 11 FastAPI route declarations and Supabase REST call sites in `api/index.py`, plus the complete frontend/config/test file inventory; no document upload, source ingestion, passage review, object upload or signed-download route/control exists in the inspected UI/API surface.
- **Storage integration:** the inspected API does not call Supabase Storage; `requirements.txt` does not declare a Supabase SDK, S3 SDK or R2 client. Render config declares Supabase environment variable names but no R2 configuration.
- **Local RAG boundary:** `RAGKnowledgeBase` persists extracted chunks in local SQLite, hashes but does not retain original binary bytes, has no owner/tenant fields, and accepts a free-form reviewer string.
- **Review integrity defect:** repeated review can update the parent document status while leaving previously approved chunks unchanged; retrieval filters chunk approval but not parent document status. This is a dormant adapter defect, not a confirmed public route vulnerability.
- **Parser gap:** the PDF helper allows up to 500 × 20,000 characters (10 million characters) in returned page text without an aggregate output cap; injected OCR callback has no isolation/timeout contract in this class.
- **Documentation mismatch:** `docs/RAG_KNOWLEDGE_BASE.md` describes a visible upload control and upload/review workflow that are absent from the inspected frontend/API. This user-facing claim must be corrected before it is relied on.
- **Test status:** existing RAG/PDF/local-knowledge tests exercise local adapters only. Reviewer authorization, tenant isolation, object retention, backup, orphan reconciliation, re-review integrity and production API reachability are not established. No tests were run.
- **No implementation:** no application code, database, tests, dependency, bucket, account setting, merge or deployment changed.
- **Next:** obtain explicit authorization for the correct MindLoom Supabase project and perform read-only quota/security/backup inspection; verify whether another service outside the audited FastAPI app handles uploads; then specify one canonical registry/object-store lifecycle before any implementation.


## Batch 153 — Read-Only Supabase Project Inventory & Quota Verification Protocol

- **Status:** IN_RESEARCH / DRAFT; read-only inspection protocol only. No live SQL or account query executed.
- **Document:** [156 — Read-Only Supabase Project Inventory & Quota Verification Protocol](156-read-only-supabase-project-inventory-protocol-batch153.md).
- **Identity gate:** exact MindLoom Supabase organization/project must be confirmed by the owner before any query; the unrelated Render workspace is explicitly out of scope.
- **Safe query pack:** defines SELECT-only inspection for database identity/size, installed extensions, relation footprint, RLS state, policies, table grants, default ACLs, function security/ACL metadata and aggregate Storage bucket/object usage.
- **Dashboard-only evidence:** plan, quotas, physical disk/WAL, compute/RAM, egress, MAU, pause state and backup eligibility cannot be inferred from repository files or `pg_database_size`; record these from the confirmed dashboard/Management API.
- **Privacy:** no learner rows, document contents, object paths, secrets, passwords or signed URLs are to be queried or printed. Storage schema remains read-only; no SQL mutation is permitted.
- **Execution status:** Supabase connector is not connected in this session; no live project, Storage bucket, quota, backup or RLS state has been inspected.
- **No implementation:** no code, SQL, migration, database, bucket, account setting, test, merge or deployment changed.
- **Next:** connect the correct Supabase project and explicitly authorize read-only inspection; then run the gates in order and produce a live evidence report. If the project is not connected, continue only with repository/public-source research and keep all account-specific values UNKNOWN.


## Batch 154 — R2 Presigned Upload Threat & Free-Quota Admission Review

- **Status:** IN_RESEARCH / DRAFT; official public-doc research only; no R2 account inspection or upload test.
- **Document:** [157 — R2 Presigned Upload Threat & Free-Quota Admission Review](157-r2-presigned-upload-threat-and-free-quota-admission-review-batch154.md).
- **Reusable bearer URL:** Cloudflare documents that the same presigned PUT URL can be reused until expiry; it is not a one-time upload token.
- **Overwrite semantics:** ordinary PUT to an existing key overwrites it unless a supported conditional operation is used. Client write access must never target the immutable final object key.
- **Size enforcement:** public R2 presigned-URL guidance documents Content-Type signing and CORS but does not establish a browser-safe hard byte-range policy. R2 does not support presigned HTML-form POST. Exact signed Content-Length behavior must be tested before direct browser upload is approved.
- **Provider limits:** R2 supports 5 GiB single-part uploads and up to 4.995 TiB multipart uploads, while its Standard free tier is 10 GB-month. Provider limits are not MindLoom file admission limits.
- **Candidate design:** unique private staging key → short-lived presigned PUT → server-side size/hash/type verification → server-controlled immutable finalization → Postgres registry/outbox → isolated parser. Do not approve a source from a mutable staging object.
- **Quota controls:** reserve declared bytes, hard-stop before free allowance, count staging/retries/orphans and operation classes, and keep the upload service isolated from ordinary lessons/calculations.
- **No implementation:** no R2 account, bucket, token, URL, upload, test, dependency, code, database, merge or deployment changed.
- **Next:** inspect actual R2 account availability/usage only if the owner wants it considered; validate signed size-header behavior and conditional finalization in a non-production test bucket after explicit approval. Otherwise prefer the simpler Supabase Storage pilot if its actual quotas and RLS policies are adequate.


## Batch 155 — R2 Retention, Versioning, Lifecycle & Recovery Audit

- **Status:** IN_RESEARCH / DRAFT; official public-doc review only; no R2 account/bucket inspection.
- **Document:** [158 — R2 Retention, Versioning, Lifecycle & Recovery Audit](158-r2-retention-versioning-lifecycle-and-recovery-audit-batch155.md).
- **S3 compatibility:** R2's S3 API marks bucket versioning and S3 Object Lock operations unsupported. Do not design around S3 version IDs or S3 Object Lock headers.
- **Cloudflare Bucket Lock:** separate Cloudflare-specific prefix retention can block overwrites/deletes and takes precedence over lifecycle expiration. Global/indefinite locks can conflict with learner deletion, copyright removal and quota cleanup.
- **Lifecycle hazard:** lifecycle rules typically remove objects within 24 hours after expiry; replacing a lifecycle configuration can remove the default seven-day incomplete-multipart-abort rule if it is omitted.
- **Storage class:** Infrequent Access has a 30-day minimum and retrieval fees; it is not included in Standard free allowance and is unsuitable for short-lived staging.
- **Consistency:** direct R2 API is strongly consistent, but custom-domain caching can serve stale/deleted content; private objects should not be served through public cached domains.
- **Audit evidence:** R2 Data Access Logs are asynchronous, best-effort and omit HTTP 400+ requests; they cannot replace application-level append-only audit events.
- **Recovery:** use immutable source keys, registry version records and an independent object backup copy. Bucket Lock is not versioning or backup.
- **No implementation:** no account, bucket, lock, lifecycle, object, API token, database, code, dependency, test, merge or deployment changed.
- **Next:** if the owner wants R2 considered, inspect existing bucket/lock/lifecycle/usage metadata read-only; decide retention/deletion policy before any test bucket or configuration change.


## Batch 156 — R2 Credential Delegation & Least-Privilege Security Audit

- **Status:** IN_RESEARCH / DRAFT; official public-doc research only; no token/account inspection.
- **Document:** [159 — R2 Credential Delegation & Least-Privilege Security Audit](159-r2-credential-delegation-and-least-privilege-security-audit-batch156.md).
- **Parent token model:** Cloudflare supports account/user R2 tokens, bucket-scoped Object Read & Write and Object Read Only, and broader Admin permissions. Runtime must not use Admin Read & Write.
- **Temporary credentials:** a delegated credential can be scoped to one bucket and exact object/prefix paths; explicit S3 `actions` can restrict operations (e.g. `PutObject` only) via local signing, not currently through the Temporary Credentials API.
- **Candidate upload security:** a server-only bucket-scoped parent token can mint a short-lived exact-object PutObject-only credential; combine with conditional `If-None-Match: *` and server-side immutable finalization. This reduces replay scope but does not enforce maximum body size.
- **Secret handling:** parent secret remains server-only; temporary credentials are bearer tokens; parent rotation immediately invalidates derived temporary credentials. Use dual-token rotation to avoid outage.
- **Activation gate:** Cloudflare's R2 authentication docs state that R2 must be purchased/enabled before an API token can be generated. The user's actual activation and billing setup are UNKNOWN; free usage quota does not prove no-cost activation.
- **No implementation:** no token, credential, bucket, Worker, code, dependency, test, account setting, database, merge or deployment changed.
- **Next:** if R2 is considered, inspect account activation/usage read-only and only then run an owner-approved non-production test of exact-key PutObject-only credentials, conditional writes, CORS and strict body-size enforcement.


## Batch 157 — Cloudflare Worker Streaming Ingress & R2 Binding Feasibility

- **Status:** IN_RESEARCH / DRAFT; official public-doc research only; no Worker, domain or R2 account inspection.
- **Document:** [160 — Cloudflare Worker Streaming Ingress & R2 Binding Feasibility](160-cloudflare-worker-streaming-ingress-and-r2-binding-feasibility-batch157.md).
- **Candidate architecture:** Browser → authenticated Cloudflare Worker → R2 bucket binding. The Worker streams `request.body` directly to R2, so the browser receives no R2 API key, temporary credential or reusable presigned URL.
- **Known-length contract:** R2 binding `put()` accepts ReadableStream only when length is known; request bodies without Content-Length/chunked streams are rejected. Worker can enforce a MindLoom cap below the domain's 100 MB Free request limit and verify returned object size.
- **Free Worker constraints:** 10 ms CPU/request, 128 MB memory/isolate, 100,000 requests/day/account, 50 subrequests/invocation; network wait does not count toward CPU.
- **Security:** upload route must fail closed when the Worker daily quota is exhausted; fail-open would bypass authentication/size enforcement. No parser/OCR runs inside this Worker.
- **Conditional writes:** R2 binding supports conditional `put()` and checksum metadata; exact create-only condition and browser request behavior must be tested.
- **Trade-off:** avoids client R2 credentials and presigned URL replay but introduces a Worker runtime and tight CPU/request quotas. Worker auth + quota + streaming path must be benchmarked.
- **No implementation:** no Worker, route, binding, bucket, code, dependency, test, account setting, database, merge or deployment changed.
- **Next:** if the owner approves R2 and the correct Cloudflare domain/account is connected, inspect account/domain eligibility read-only; then design a non-production Worker test for body limits, streaming, auth, conditional write and fail-closed behavior.


## Batch 158 — Supabase Storage vs Worker+R2 Upload Architecture Decision Review

- **Status:** IN_RESEARCH / DRAFT; official public-doc comparison only; no live account inspection.
- **Document:** [161 — Supabase Storage vs Worker+R2 Upload Architecture Decision Review](161-supabase-storage-vs-worker-r2-upload-architecture-decision-review-batch158.md).
- **Supabase authorization semantics:** Standard uploads with a user JWT check Storage RLS at start and completion; resumable/TUS uploads check policy on each POST/PATCH/DELETE and at completion; signed upload URLs check policy at creation, remain valid for two hours, and cannot be individually revoked.
- **Preferred initial pilot candidate:** Supabase Storage with private bucket, user JWT/RLS, no upsert, server-generated immutable paths and resumable upload for larger files, if actual Free quota headroom (1 GB Storage, 50 MB per file) is sufficient.
- **R2 alternative:** Worker+R2 binding provides more storage/egress headroom and avoids client R2 credentials, but adds Worker auth, domain and 10 ms CPU / 100k daily request constraints.
- **Durability:** both paths require separate database and object-byte backup/recovery; Supabase DB backups exclude Storage objects, and R2's durability is not an independent backup.
- **Selection gate:** actual Supabase plan, Storage usage, RLS, backup and upload requirements must be inspected before final provider selection.
- **No implementation:** no bucket, Worker, token, API, policy, code, dependency, test, database, merge or deployment changed.
- **Next:** connect the correct MindLoom Supabase project and authorize read-only inspection; if quota is sufficient, finalize the simpler Supabase Storage pilot; otherwise inspect R2/Worker eligibility.


## Batch 159 — Supabase Storage Authorization, Quota, Versioning & Recovery Deep Audit

- **Status:** IN_RESEARCH / DRAFT; official public-documentation research only; live project not inspected.
- **Document:** [162 — Supabase Storage Authorization, Quota, Versioning & Recovery Deep Audit](162-supabase-storage-authorization-quota-versioning-and-recovery-deep-audit-batch159.md).
- **RLS detail:** Storage operations require `storage.objects` policies; secret/service-role keys bypass RLS. A SELECT policy can cover both listing and downloading, so operation-aware helpers must separate those capabilities where needed.
- **Ownership:** JWT determines `owner_id`, but ownership itself grants no access. Path-prefix ownership and owner_id checks are separate controls; tenant authorization must use trusted membership state.
- **TUS:** user-JWT policies are checked on each POST/PATCH/DELETE and at completion; upload URLs last up to 24 hours; same-URL concurrency returns 409; different URLs targeting the same path use first-completion-wins unless upsert is enabled.
- **Quota correction:** dedicated bandwidth guide describes 10 GB total (5 GB cached + 5 GB uncached) across DB, Storage and Functions; billing table separately lists 5 GB Egress. Do not call this 10 GB Storage egress; use conservative 5 GB planning until live metering confirms labels.
- **Database distinction:** 500 MB database-size quota differs from 2 GB physical disk; read-only safeguard is tied to physical disk reaching 95%.
- **New feature:** Supabase Storage Object Versioning is Public Alpha (December 2026); prior versions can be retained/restored after overwrite/delete, but versions count toward Storage quota, S3 versioning semantics are not supported, and this is not independent backup.
- **Deletion:** delete objects through Storage API, not direct SQL against `storage.objects`, which can orphan bytes. Bucket emptying is destructive and includes versions.
- **Recovery:** database export, object versioning and independent object-byte backup are three separate layers.
- **No implementation:** no project, bucket, policy, object, token, SQL, code, dependency, test, merge or deployment changed.
- **Next:** connect Supabase official app to ChatGPT and identify the exact MindLoom project; run read-only plan/usage/bucket/RLS/backup inspection only. Any mutations or test upload require separate approval.


## Batch 160 — Supabase Storage Operation Permission Matrix & Owner Integrity Audit

- **Status:** IN_RESEARCH / DRAFT; official documentation only; no live project inspection.
- **Document:** [163 — Supabase Storage Operation Permission Matrix & Owner Integrity Audit](163-supabase-storage-operation-permission-matrix-and-owner-integrity-audit-batch160.md).
- **Exact permission mapping:** documents new upload INSERT; upsert SELECT+INSERT+UPDATE; download SELECT; list SELECT with distinct operation names; signed URL creation SELECT; signed upload URL creation INSERT (upsert adds SELECT+UPDATE); copy source SELECT + destination INSERT; move SELECT+UPDATE; remove SELECT+DELETE.
- **Signed URL authority:** signed URLs skip later RLS checks until expiry; individual URL cannot be revoked. Signing-key rotation is broad emergency revocation and affects all URLs signed by that key.
- **Owner integrity:** authenticated JWT determines owner_id; API-key-only/service-role/Dashboard-created objects may have owner_id NULL. Registry must preserve application-level user/tenant ownership independently.
- **Versioned move edge case:** when move is performed without a user JWT and either bucket has versioning ENABLED or SUSPENDED, the new object receives owner_id NULL. Verify ownership after server-side promotion.
- **Least privilege:** learner clients default to immutable-path INSERT only; no upsert, update, copy, move, delete, generic signed URL or bucket-admin permission. TUS recommended for files >6 MB or unstable networks.
- **File limits:** Free global maximum 50 MB, with lower per-bucket limits possible. Application byte cap and parser-specific decompression/page limits remain separate.
- **No implementation:** no SQL, policy, bucket, object, token, code, dependency, test, merge or deployment changed.
- **Next:** connect official Supabase app and inspect actual Storage policies/buckets and API service-role usage read-only; any policy mutation or test upload requires separate approval.


## Batch 161 — MindLoom Repository Storage Upload & Knowledge Ingestion Boundary Audit

- **Status:** IN_RESEARCH / DRAFT; read-only GitHub source audit of main branch at 56bb17cee4f6416a10aa33e1bd8664a921ac86aa.
- **Document:** [164 — MindLoom Repository Storage Upload & Knowledge Ingestion Boundary Audit](164-mindloom-repository-storage-upload-and-knowledge-ingestion-boundary-audit-batch161.md).
- **Browser client:** lib/supabase.ts uses NEXT_PUBLIC Supabase URL/publishable key, PKCE, persisted session and token refresh. No Storage upload call is established by this file.
- **API:** api/index.py has authenticated JWT and server-only service-role/secret PostgREST/Auth request paths. No Storage endpoint, TUS manager, signed upload URL, R2 binding or upload-intent API was found in the audited file.
- **RLS:** the inspected 2026-12-16 migration hardens public student-data tables but defines no storage.objects or storage.buckets policy. Public-schema RLS hardening is not Storage security.
- **PDF ingestion:** local path only, 25 MiB input, 500 pages, 20,000 chars/page; reads complete bytes into memory, so file cap does not prove peak RSS or parser CPU.
- **Universal ingestion:** local Markdown/text only, 2 MB source cap, 2,400-character chunks; no binary upload or Storage persistence.
- **Docs:** universal ingestion explicitly excludes PDF/OCR/DOCX/web crawling; PDF OCR is an optional callback and no production OCR provider is assumed.
- **Implementation status:** Auth/PostgREST and local ingestion utilities exist; a production Supabase Storage upload lifecycle is not established in audited source paths.
- **No implementation:** no app source, SQL, test, dependency, account, bucket, policy, database, merge or deployment changed.
- **Next:** audit the full browser/API call graph for ingestion/upload references, then design upload-intent state machine and consistency model before any implementation.


## Batch 162 — Upload Intent State Machine & Storage/Database Reconciliation Contract

- **Status:** IN_RESEARCH / DRAFT; protocol/provider documentation research only.
- **Document:** [165 — Upload Intent State Machine & Storage/Database Reconciliation Contract](165-upload-intent-state-machine-and-storage-database-reconciliation-contract-batch162.md).
- **Core consistency rule:** Postgres is authoritative for workflow state; Storage is authoritative for binary bytes/existence. They are not one atomic transaction; every cross-system transition needs idempotency and reconciliation.
- **Ambiguous completion:** Supabase documents that client can lose final response after bytes are sent while upload still completes. Client callback is notification, not proof.
- **In-progress visibility:** in-progress resumable sessions are not queryable as ordinary Storage objects; maintain an application upload-intent ledger.
- **TUS:** unique URL per upload, up to 24h; same URL concurrent requests conflict; different URLs to same path first completion wins unless upsert changes semantics. Negotiate optional TUS extensions rather than assume checksum/expiration support.
- **Events:** Supabase webhook delivery is at-least-once and may be out of order; deduplicate by event ID, verify signature, process asynchronously, treat events as wake-up signals and reconcile authoritative state.
- **State machine:** requested → admitted → upload_authorized → uploading → uploaded_unconfirmed → uploaded_quarantined → verifying → verified_pending_review → approved → promoting → ready, with rejected/expired/cancelled/cleanup/recovery branches.
- **Crash recovery:** documents intent/session/object/DB/webhook/verifier/promotion/cleanup failure windows and idempotent recovery paths.
- **No implementation:** no schema, SQL, bucket, policy, object, API, code, dependency, test, account, merge or deployment changed.
- **Next:** inspect full repository call graph for upload intents, Storage triggers/webhooks and knowledge-upload APIs; connect Supabase for read-only configuration audit; any implementation needs separate approval.


## Batch 163 — Untrusted File Validation & Isolated Parser Execution Contract

- **Status:** IN_RESEARCH / DRAFT; repository-source audit plus OWASP/Supabase public-documentation research.
- **Document:** [166 — Untrusted File Validation & Isolated Parser Execution Contract](166-untrusted-file-validation-and-isolated-parser-execution-contract-batch163.md).
- **Core boundary:** Supabase Storage stores bytes; it does not sanitize or certify them. Bucket MIME/file-size limits are admission controls, not content-safety validation.
- **Repository evidence:** UniversalKnowledgeIngestion is a local Markdown/text indexer with a 2,000,000-byte cap. PDFKnowledgeIngestion is a local-path pypdf utility with 25 MiB/500-page/20,000-character-per-page logical limits, whole-file in-memory reading and optional OCR callback. Neither is proof of production upload or parser isolation.
- **Format policy:** initial narrow allowlist proposal is UTF-8 TXT/Markdown; PDF only after isolated parser evidence; generic archives, HTML/SVG/XML, office packages, executable/script formats and media remain disabled until dedicated validators exist.
- **Validation:** server-side allowlist, trusted object byte count/hash, magic/signature plus structure validation, parser-specific limits; never trust extension or Content-Type alone.
- **Parser isolation:** separate process/container, no secrets, no outbound network, bounded filesystem, non-root, CPU/RSS/time/PID/temp-disk limits, terminate process tree and fail closed. Document parsers must not fetch embedded URLs.
- **PDF:** explicitly inspect active actions, attachments, encryption, object/stream expansion and image dimensions; parser success is not a safety verdict. Proposed numerical budgets are benchmark targets only, not proven production limits.
- **Extraction:** text is untrusted data; prompt injection, OCR errors, Unicode controls and deceptive citations cannot become model instructions or source approval.
- **Release gates:** technical validation, malware risk, provenance, rights, curriculum correctness, reviewer approval, tenant scope and retrieval permission remain separate.
- **No implementation:** no code, dependency, test, bucket, policy, database, account, merge or deployment changed.
- **Next:** reconcile with upload-intent state machine and curriculum registry, then inspect full current PDF implementation/call sites and prove whether a $0 runtime can enforce parser isolation before choosing supported formats.


## Batch 164 — Render Free Parser Isolation & PDF Ingestion Feasibility Audit

- **Status:** IN_RESEARCH / DRAFT; current main-branch source audit plus official Render documentation.
- **Document:** [167 — Render Free Parser Isolation & PDF Ingestion Feasibility Audit](167-render-free-parser-isolation-and-pdf-ingestion-feasibility-audit-batch164.md).
- **Current Render Blueprint:** one Python Free web service, Uvicorn API; no separate worker, queue, persistent disk or parser-specific isolation configuration.
- **Compute:** Render Free web service documents 0.1 CPU and 512 MB RAM, single instance, no persistent disk, no one-off jobs or SSH; it spins down after 15 minutes idle and takes about one minute to restart.
- **Worker economics:** Render background workers do not have a Free compute plan; a FastAPI BackgroundTasks callback remains inside the API service, not an isolated worker.
- **Dependency:** current requirements.txt does not list pypdf or an OCR runtime; PDF module lazily imports pypdf, and the docs say no OCR provider/binary is assumed.
- **PDF code:** reads the entire 25 MiB file into memory, then constructs PdfReader; checks page count after reader construction; no proven hard CPU/RSS/decoded-stream/object/image/time/network limits.
- **Decision:** arbitrary learner PDF parsing is not approved on current Render Free API; do not add pypdf or wrap parsing in BackgroundTasks as a substitute for isolation.
- **$0 candidates:** narrow TXT/Markdown decoding after request/resource measurement; trusted offline PDF processing; or a separately proven isolated compute runtime if one is available and acceptable.
- **No implementation:** no source, requirements, Render config, service, environment, test, account, merge or deployment changed.
- **Next:** reconcile learner upload requirements and inspect existing request body limits/endpoints before designing a text-only upload path.


## Batch 165 — Shared RAG Binary Ingestion & Local SQLite Boundary Correction Audit

- **Status:** IN_RESEARCH / DRAFT; current main-branch source/test inspection.
- **Document:** [168 — Shared RAG Binary Ingestion & Local SQLite Boundary Correction Audit](168-shared-rag-binary-ingestion-and-local-sqlite-boundary-correction-audit-batch165.md).
- **Important correction:** current main contains RAGKnowledgeBase.ingest(filename, payload, subject, title), a programmatic byte-payload ingestion class supporting PDF, DOCX, TXT and Markdown. Earlier Batch 161 language that implied all ingestion was local-path-only was incomplete.
- **Parser details:** RAGKnowledgeBase uses pypdf strict=False, up to 50 MiB and 1,000 pages; DOCX uses zipfile + python-docx with only aggregate expanded-size check. PDF page count and aggregate extracted-text caps are checked after parser work; no proven object/decompression/CPU/RSS/network sandbox limits.
- **Persistence:** SQLite defaults to relative data/knowledge/mindloom_rag.sqlite3. It is local, not Supabase Storage; Render Free filesystem is ephemeral.
- **Review identity:** review_document accepts a caller-supplied reviewer string; the class itself does not authenticate or authorize reviewer identity.
- **Reachability:** no upload or ingestion route references were found in the inspected api/index.py, and no file-upload UI was found in app/page.tsx. Programmatic ingestion is present; production browser upload lifecycle is not established.
- **Dependencies:** pypdf and python-docx are absent from inspected requirements.txt; lazy imports do not prove runtime dependency readiness.
- **Tests:** existing tests cover local temporary SQLite, pending review, retrieval, idempotency and basic input limits; they do not establish hostile parser isolation, API auth, durable Storage or reviewer identity.
- **No implementation:** no code, dependencies, database, test, account, merge or deployment changed.
- **Next:** inspect all RAGKnowledgeBase call sites and shared-RAG engine hooks; reconcile both PDF parser implementations and dependency/CI state.


## Batch 166 — Shared RAG Integration, 25-Engine Call-Site & Evidence-Flow Audit

- **Status:** IN_RESEARCH / DRAFT; complete static source inventory of all 25 Subject Engine modules plus shared RAG, Global Core, router, parser, tests and dependency manifest at main SHA `56bb17cee4f6416a10aa33e1bd8664a921ac86aa`.
- **Document:** [169 — Shared RAG Integration, 25-Engine Call-Site & Evidence-Flow Audit](169-shared-rag-integration-25-engine-callsite-and-evidence-flow-audit-batch166.md).
- **25-engine finding:** all 25 dedicated engine modules inherit `SourceGroundedSubjectEngine`; its shared `_search_knowledge` handler calls `RAGKnowledgeBase().retrieve(query, subject_id, limit=20)`. This confirms a common source-level retrieval hook, not 25 independently validated end-to-end flows.
- **Review boundary:** Global Core injects reviewer authorization into the in-memory Subject Engine passage store. SQLite `RAGKnowledgeBase.review_document()` accepts a caller-provided reviewer string and has no equivalent authorizer in the inspected implementation. These review paths are separate; one does not secure the other.
- **Routing parity:** the base declares `knowledge_search` for all 25 engines, while the manually maintained QuestionRouter contract omits it for Mathematics, Physics and Chemistry. Canonical manifest parity remains unresolved.
- **Evidence semantics:** approved-chunk filtering and provenance metadata exist, but retrieval relevance is not factual verification; the conflict detector is heuristic; citation propagation into final learner lessons is not proven.
- **Ingestion/storage:** the shared byte-ingestion class and local SQLite store exist, but a learner-facing upload/review API and durable hosted RAG lifecycle are not established. Duplicate PDF parser paths remain.
- **Test boundary:** RAG tests cover one direct ICT engine integration and basic store behavior, not all 25 engines, tenant/reviewer authorization, hostile parser isolation, durability, or claim-to-lesson citation preservation.
- **Architecture correction:** retain one shared knowledge service; use a storage-neutral injected interface; separate tenant/subject associations from document content identity; separate technical validation, source rights, human review, factual verification and retrieval relevance; generate routing/validator/planner contracts from one canonical manifest.
- **No implementation:** no application code, dependencies, tests, database, storage, API, account, merge or deployment changed.
- **Next:** Batch 167 — Canonical Knowledge Interface & Evidence-to-Lesson Provenance Contract; reconcile documents 147–165 and prove the exact lesson-generation citation call graph.


## Batch 167 — Canonical Knowledge Interface & Evidence-to-Lesson Provenance Contract

- **Status:** IN_RESEARCH / DRAFT; exact API → router → planner → orchestrator → Global Core → shared RAG → context formatter → lesson-generator call graph inspected at main SHA `56bb17cee4f6416a10aa33e1bd8664a921ac86aa`.
- **Document:** [170 — Canonical Knowledge Interface & Evidence-to-Lesson Provenance Contract](170-canonical-knowledge-interface-and-evidence-to-lesson-provenance-contract-batch167.md).
- **Critical finding:** `POST /api/lesson` executes `domain_query`, which reaches shared RAG through all 25 engines. The returned matches/citations are embedded in `engine_context`, but the API does not pass them as the lesson generator's `reference`.
- **Source mismatch:** `AIEngine.generate_lesson()` loads local `knowledge/<subject>/*.md|*.txt` when reference is omitted. The prompt labels `engine_context` as computation, not source citation. Therefore RAG retrieval is reachable but not wired as the lesson's trusted source-reference channel.
- **Verification gap:** `ClaimEvidenceAuditor`, `EvidenceVerifier` and RAG conflict heuristics exist, but their invocation between shared RAG retrieval and `/api/lesson` release was not demonstrated. Their lexical/hash checks do not establish truth.
- **Architecture contract:** split retrieved evidence from computation results; define provider-neutral knowledge interface, immutable document/chunk/evidence IDs, tenant and subject associations, separate object/technical/rights/review/factual-verification/retrieval states, claim-to-evidence provenance and explicit no-evidence/conflict behavior.
- **25-engine direction:** one shared knowledge interface, subject-specific evidence policy extensions, and one canonical capability manifest generating router/planner/orchestrator/validator/lesson mappings.
- **No implementation:** no source code, dependencies, tests, database, storage, API, account, merge or deployment changed.
- **Next:** Batch 168 — 25-Subject Evidence Policy Matrix & Claim Verification Requirements.


## Batch 168 — 25-Subject Evidence Policy Matrix & Claim Verification Requirements

- **Status:** IN_RESEARCH / DRAFT; subject-level policy research using official standards/reference anchors, with domain-expert and Bangladesh-context review still required.
- **Document:** [171 — 25-Subject Evidence Policy Matrix & Claim Verification Requirements](171-25-subject-evidence-policy-matrix-and-claim-verification-requirements-batch168.md).
- **Scope:** all 25 canonical engines receive task-dependent evidence classes, independent verification modes, freshness/scope caveats and high-risk boundaries; no topic catalogue was added.
- **Core rule:** source authority depends on claim type and intended use; one global source ranking or numeric confidence score is unsafe. Separate normative authority, official primary data, peer-reviewed synthesis, validated reference data, primary artifacts, secondary explanations and unverified contributions.
- **External anchors:** NIST metrology; IUPAC and NIST Chemistry WebBook; NASA/JPL Horizons; WHO/GRADE; AERA/APA/NCME testing standards and APA ethics; IPCC calibrated confidence; IFRS licensing/versioning; IEEE/ISO standards catalogues.
- **Important caveats:** IUPAC Gold Book entries may be superseded; IFRS standards integration can require licensing; law/accounting/standards require jurisdiction/version/effective date; health/psychology require population validity and professional boundaries; model confidence and lexical overlap are not truth.
- **No implementation:** no code, dependencies, tests, database, storage, account, merge or deployment changed.
- **Next:** Batch 169 — Canonical Claim Verification State Machine & Independent Oracle Registry.


## Batch 169 — Canonical Claim Verification State Machine & Independent Oracle Registry

- **Status:** IN_RESEARCH / DRAFT; source-derived architecture and standards research. No implementation authorized.
- **Document:** [172 — Canonical Claim Verification State Machine & Independent Oracle Registry](172-canonical-claim-verification-state-machine-and-independent-oracle-registry-batch169.md).
- **Core decision:** verify claims in scope, not whole documents or lessons with one boolean. Separate claim lifecycle, evidence coverage, source integrity, applicability/freshness, verification outcome, dispute state and audience-specific release decision.
- **Provenance:** use explicit entities, activities and responsible agents following the W3C PROV-DM conceptual model; provenance supports trust assessment but does not certify truth.
- **Oracle registry:** define immutable oracle identity/version, applicable subjects/capabilities/claim types, implementation digest, dependency fingerprint, input/output schema, domain bounds, units/conventions, tolerance, reference version, tests and review freshness.
- **Independence classes:** A independent implementation, B independent authoritative reference, C independent proof/property, D correlated differential check, E same-path/self-check. D/E cannot satisfy independent verification alone; shared data/dependencies must be recorded.
- **25-subject scope:** each engine receives a minimum verification profile, including primary-record, expert-review, reference-data, formal-method, property, statistical and reproducibility requirements where appropriate. This is not a claim that these oracles are already integrated.
- **Risk tiers:** R0 creative/illustrative, R1 low-risk descriptive, R2 consequential academic/technical, R3 high-impact; risk depends on actionability and harm, not subject name alone.
- **Repository gaps:** current claim auditors mostly perform allowlist/hash/freshness-input/lexical checks; output validator independently recomputes only a limited capability set; no canonical oracle registry exists; lesson citation handoff remains unproven.
- **Standards research:** W3C PROV-DM, NIST IV&V, GRADE outcome-specific certainty, and NASA/JPL Horizons' explicit time/frame/query conditions inform the contract.
- **No implementation:** no application code, tests, dependencies, database, migration, storage, account, merge or deployment changed.
- **Next:** Batch 170 — relational/event schema and transition authorization matrix for claim/evidence/oracle records, reconciled against curriculum evidence registry documents 147–152 before any implementation.


## Batch 170 — Claim Verification Relational Schema & Transition Authorization Matrix

- **Status:** IN_RESEARCH / DRAFT; additive relational/authorization design reconciled against curriculum evidence registry documents 147–152. No SQL or implementation authorized.
- **Document:** [173 — Claim Verification Relational Schema & Transition Authorization Matrix](173-claim-verification-relational-schema-and-transition-authorization-matrix-batch170.md).
- **Reuse decision:** keep existing source assets, editions, page locators, extraction runs, evidence spans, curated claim_evidence, rights records, reviewer_role_grants, append-only review_events and transactional projection_outbox as canonical.
- **Additive layer:** separate generated lesson_claim_instances from curated curriculum claims; add typed lesson_claim_evidence_links, immutable oracle versions, oracle validation runs, claim verification runs and audience-specific claim release receipts.
- **Authorization:** identity must derive from verified JWT or verified service identity; reviewer scope, distinct-person rules, source/oracle hashes, rights, expected version and idempotency are enforced inside one guarded transaction. A caller-supplied reviewer name/UUID is not identity.
- **Concurrency/replay:** row-level locking plus expected-version checks; unique idempotency scope; same key/different payload rejected; stale events cannot restore newer source/oracle/rights state; existing transactional outbox is reused.
- **RLS/function safety:** no broad browser writes; SECURITY INVOKER preferred; any SECURITY DEFINER requires fixed empty search_path, schema-qualified references and narrow EXECUTE ACLs. Live Supabase schema/ACL/RLS remain UNKNOWN.
- **Testing:** extend document 152's schema, security, transition, concurrency and projection test layers with claim/oracle-specific cases. Current repo has no committed pgTAP suite.
- **External anchors:** PostgreSQL transaction isolation/locking; Supabase auth.uid(), RLS, function security and pgTAP guidance.
- **No implementation:** no code, SQL migration, tests, dependency, database, account, bucket, policy, merge or deployment changed.
- **Next:** Batch 171 — source-level compatibility and impact map for claim/oracle schema against lesson JSON, voice/board segmentation, persistence limits and API response shape.


## Batch 171 — Claim Provenance Lesson/Voice/Board Contract Compatibility Audit

- **Status:** IN_RESEARCH / DRAFT; read-only source audit of main lesson generator, API, persistence migration, frontend board, voice timeline and tests.
- **Document:** [174 — Claim Provenance Lesson/Voice/Board Contract Compatibility Audit](174-claim-provenance-lesson-voice-board-contract-compatibility-audit-batch171.md).
- **Current lesson contract:** AIEngine normalizes a compact title/steps object; steps contain say, draw and sequence write/pronounce/explain, plus optional kind/source. Unknown model-supplied claim IDs/evidence states are not preserved by the normalizer.
- **API gap:** /api/lesson executes shared RAG through engine context but does not pass typed RAG evidence as generate_lesson reference; only the lesson object is saved in learning_sessions.lesson_content.
- **Persistence constraint:** lesson_content must remain a JSON object at or below 262,144 bytes. Store claim/evidence/oracle/release records in normalized sidecars; do not embed full evidence text or raw oracle logs into lesson JSON.
- **Board/voice finding:** frontend renders say/draw/sequence; voice timeline concatenates say + pronounce + explain and maps word boundaries to source offsets. Existing UTF-16 conversion synchronizes audio to text but does not create claim/source provenance.
- **Compatibility decision:** preserve lesson v1; server generates claim IDs after normalization and exposes optional versioned claim_provenance sidecar keyed by immutable lesson revision and exact text hash. Existing clients continue to render without metadata.
- **Testing gaps:** existing teaching-sequence, voice alignment and browser playback tests do not prove claim-to-source-to-word-to-board mapping, stale-span invalidation, sidecar atomicity or 256 KiB worst-case compatibility.
- **No implementation:** no code, SQL, dependency, test, database, account, storage, policy, merge or deployment changed.
- **Next:** Batch 172 — claim extraction quality benchmark and span-identity failure analysis using real lesson outputs and independently adjudicated labels; no fabricated benchmark fixtures.


## Batch 172 — Claim Extraction Benchmark Readiness & Real Lesson Corpus Audit

- **Status:** IN_RESEARCH / DRAFT; downloaded and SHA-256-verified historical GitHub Actions artifact; no human labels or implementation.
- **Document:** [175 — Claim Extraction Benchmark Readiness & Real Lesson Corpus Audit](175-claim-extraction-benchmark-readiness-and-real-lesson-corpus-audit-batch172.md).
- **Artifact:** workflow run 50836246532, artifact ID 17456651595, source SHA aeb23e5d47b0d0e4a8da010d5027c6ebe960811e; archive digest matched GitHub SHA-256.
- **Corrected result:** 215 prompts across 25 subject contexts; 54 lessons generated, 53 mechanical sequence passes, 1 mechanical failure, 161 no usable lesson. Only 10 subject contexts generated outputs; 15 had zero.
- **Engine coverage:** subject_engine_executed_for_lesson=false for all 215 cases. This was a shared lesson-generator benchmark, not a 25-engine capability benchmark.
- **Evidence/human review:** all 54 generated lessons were source_supported=false and grounded=false; human_review_completed=0; learning_gain_measured=false. Claim extraction accuracy is NOT MEASURED.
- **Workflow result:** unit-tests and web-build passed; topic-benchmark failed because the 215-case run was incomplete. Provider attempt records contain 447 rate-limit errors, 59 bad requests, 34 truncations and 1 invalid sequence output.
- **Corpus:** 54 actual outputs, 440 steps and 1,041 sequence units provide a pilot annotation corpus only. The document defines double annotation, adjudication, span/claim metrics, Unicode rules and coverage gates.
- **Critical correction:** structural teaching-sequence success does not establish factual accuracy; the corpus contains subject claims requiring expert correction.
- **No implementation:** no code, tests, dependencies, SQL, database, account, storage, policy, merge or deployment changed.
- **Next:** Batch 173 — claim-annotation handbook and adversarial span benchmark design using real artifact failures, with adjudication and source-grounding instructions.


## Batch 173 — Claim Annotation Handbook & Real-Output Adversarial Span Benchmark Design

- **Status:** IN_RESEARCH / DRAFT; annotation and adversarial benchmark design based on the real SHA-verified 54-output corpus. No gold labels or extractor implementation.
- **Document:** [176 — Claim Annotation Handbook & Real-Output Adversarial Span Benchmark Design](176-claim-annotation-handbook-and-real-output-adversarial-span-benchmark-design-batch173.md).
- **Annotation model:** atomic independently assessable propositions with necessary conditions/qualifiers; separate factual, normative, mathematical, interpretive, analogy, hypothetical, opinion, learner-supplied and pedagogical-meta content.
- **Independence:** two independent subject/language annotators, third adjudicator, separate source reviewer and oracle reviewer; model suggestions cannot become gold labels.
- **Real artifact seeds:** identical-string minimal-pair example; water molecular geometry claim; mixed Bangla/English math board; Latin transliteration; board/sequence duplication; absolute quantifiers; pedagogical meta-text; ungrounded outputs.
- **Span rules:** revision-scoped IDs; exact field hashes; stable step/field paths; explicit code-point vs UTF-16 coordinate conversion; separate conceptual claim identity and multiple display-span anchors.
- **Scoring:** exact and overlap span F1, segmentation, false split/merge/omission, classification, scope/negation preservation, evidence relation and per-subject/language coverage; no single global score.
- **Anti-shortcuts:** structural pass is not truth; hash/lexical overlap is not entailment; repeated board/voice rendering is not independent evidence; no model-generated verified status.
- **No implementation:** no code, tests, dependencies, SQL, database, account, storage, policy, merge or deployment changed.
- **Next:** Batch 174 — pilot annotation sampling, annotator agreement protocol and gold-set freeze criteria.


## Batch 174 — Pilot Annotation Sampling, Agreement Protocol & Gold-Set Freeze Criteria

- **Status:** IN_RESEARCH / DRAFT; reproducible sampling/annotation plan only. No annotators assigned, labels created or gold set frozen.
- **Document:** [177 — Pilot Annotation Sampling, Agreement Protocol & Gold-Set Freeze Criteria](177-pilot-annotation-sampling-agreement-and-gold-set-freeze-criteria-batch174.md).
- **Sampling:** two actual calibration outputs plus 18 main outputs, stratified over the 10 represented subject contexts and both output languages where available; preserve one sequence-invalid real output as a separate stress case.
- **Coverage limitation:** no generated outputs exist for 15 subjects; the English subject context has only Bengali output. These are NOT EVALUATED, not zero-quality.
- **Gold separation:** Span Gold (claim boundaries/types/representations) is distinct from Truth/Evidence Gold (source support, correctness and oracle review). The historical corpus is ungrounded and cannot supply Truth Gold by itself.
- **Agreement:** exact/overlap span measures, categorical agreement, raw agreement/prevalence, third-party adjudication and explicit unresolved labels. No arbitrary thresholds set before the pilot.
- **Freeze:** immutable artifact/case hashes, manual/normalization versions, double labels, adjudication history, Unicode span validation; Truth Gold additionally requires rights-cleared source snapshots and independent review.
- **No implementation:** no code, tests, dependencies, SQL, database, account, storage, policy, merge or deployment changed.
- **Next:** Batch 175 — rights-cleared source evidence acquisition and reference-pack requirements across represented and not-yet-generated subjects.


## Batch 175 — Rights-Cleared Evidence Acquisition & 25-Subject Reference Pack Architecture

- **Status:** IN_RESEARCH / DRAFT; source code audit and reference-pack/rights model. No provider pack approved or ingestion enabled.
- **Document:** [178 — Rights-Cleared Evidence Acquisition & 25-Subject Reference Pack Architecture](178-rights-cleared-evidence-acquisition-and-25-subject-reference-pack-architecture-batch175.md).
- **Current code finding:** TrustedSourceRetriever is Wikipedia-only (English/Bengali); ClaimEvidenceAuditor and EvidenceVerifier share that allowlist and perform integrity/lexical checks only. A scan of API, AIEngine, GlobalCore, retriever, registry, planner and orchestrator found no call sites for those three components.
- **Integration gap:** SourceGroundedSubjectEngine and local SQLite RAG accept pending passages but do not carry a complete operation-specific rights model; they are not the canonical source/rights registry.
- **Decision:** reuse existing source_assets, edition_records, rights_records, rights_operations, review_events and projection_outbox from documents 147–152. Do not create a second source catalog or expand a Wikipedia allowlist into a giant hard-coded list.
- **25-subject matrix:** defines primary/reference/research/academic/teaching source classes for all 25 subjects and subject-specific controls for jurisdiction, version, units, language, population, data lineage and safety.
- **Rights model:** separate permission for fetch, retain, extract, chunk, embed, retrieve, summarize, quote, display, TTS, export, cache, commercial use and redistribution. Unknown means deny; public access does not imply every operation is allowed.
- **External licensing evidence:** OSM ODbL attribution/share-alike, World Bank dataset-specific license variation, NCBI third-party-content exceptions and WIPO CC policy scope demonstrate source-specific obligations.
- **No implementation:** no code, tests, source catalog, dependency, SQL, database, account, bucket, policy, merge or deployment changed.
- **Next:** Batch 176 — secure multi-provider source acquisition threat model (redirect/DNS/SSRF, rate limits, snapshot identity and rights-aware cache).


## Batch 176 — Multi-Provider Source Acquisition Threat Model & Secure Fetch Contract

- **Status:** IN_RESEARCH / DRAFT; read-only threat model and secure-fetch contract. No fetcher or acquisition worker implemented.
- **Document:** [179 — Multi-Provider Source Acquisition Threat Model & Secure Fetch Contract](179-multi-provider-source-acquisition-threat-model-and-secure-fetch-contract-batch176.md).
- **Interface decision:** accept provider ID + provider-native resource/query + operation, not arbitrary URL. Any future arbitrary URL path requires a separate hardened gateway.
- **Threat model:** SSRF, DNS rebinding, URL parser confusion, cross-origin redirects, credential leakage, oversized/decompressed responses, quota exhaustion, source poisoning, rights expiry, stale cache and cross-tenant leakage.
- **Controls:** exact host allowlist, A/AAAA validation, connection-time IP pinning, TLS/SNI validation, redirect denial by default, egress firewall, bounded streaming/time/decompression, provider quotas, immutable snapshot identity and rights-aware cache invalidation.
- **Current retriever finding:** fixed Wikipedia hosts, 1 MB response read cap, 8-second timeout and 7,000-character extract; no explicit redirect-hop audit or DNS connection pinning. No application call sites found.
- **RAG security:** retrieved documents remain untrusted data; prompt injection/poisoning must not grant tool or policy authority. Source → evidence → claim → lesson traceability is required.
- **Free-tier gate:** do not run arbitrary parsing/fetching in Render Free API or relax isolation because no separate worker is available; defer until a safe runtime exists.
- **External anchors:** OWASP SSRF Prevention, OWASP RAG Security and OWASP LLM Prompt Injection guidance.
- **No implementation:** no code, tests, dependencies, source catalog, SQL, database, account, storage, policy, merge or deployment changed.
- **Next:** Batch 177 — provider adapter contract and source snapshot/revision lifecycle state machine.


## Batch 177 — Provider Adapter Contract & Source Version Lifecycle State Machine

- **Status:** IN_RESEARCH / DRAFT; adapter/lifecycle design only. No provider adapter or schema migration implemented.
- **Document:** [180 — Provider Adapter Contract & Source Version Lifecycle State Machine](180-provider-adapter-contract-and-source-version-lifecycle-state-machine-batch177.md).
- **Provider interface:** versioned provider profile; provider-native IDs/queries; deterministic request construction; secure fetch boundary; schema validation; source identity/version normalization; typed locators; bounded failure classification and attribution.
- **Registry reuse:** SourceAsset, EditionRecord, AcquisitionEvent, BlobObject, ExtractionRun, EvidenceSpan, RightsRecord/RightsOperations, ReviewEvent and ProjectionOutbox remain canonical.
- **Open schema gap:** API records/datasets and live web revisions do not always fit book-style EditionRecord or PDF PageLocator. A generalized source-version and typed-locator mapping must be decided before migration; do not force record IDs into page fields.
- **Lifecycle:** separate acquisition attempt, source-version lifecycle, identity, rights, integrity, applicability, extraction, review, evidence eligibility and projection dimensions.
- **Duplicate handling:** same source/revision/digest reuses exact version; same revision with changed digest is quarantined; same blob digest from different providers may share bytes only while preserving separate source/rights identity.
- **Outage behavior:** 401/403 never triggers scraping bypass; 404 is not automatic withdrawal; 410/verified withdrawal revokes; 429 obeys bounded Retry-After; malformed provider schema quarantines.
- **No implementation:** no code, tests, adapters, dependencies, source catalog, SQL, database, account, storage, policy, merge or deployment changed.
- **Next:** Batch 178 — source-version schema collision audit and provider locator compatibility matrix using representative real APIs/datasets.


## Batch 178 — Source-Version Schema Collision & 25-Subject Provider Locator Matrix

- **Status:** IN_RESEARCH / DRAFT; schema collision analysis and provider locator matrix only. No migration.
- **Document:** [181 — Source-Version Schema Collision & 25-Subject Provider Locator Matrix](181-source-version-schema-collision-and-25-subject-provider-locator-matrix-batch178.md).
- **Correction to Batch 177:** SourceAsset is already an immutable acquired-byte identity; changed bytes create a new source_id/revision. It is not the stable logical provider resource. EditionRecord is book/publication-specific; PageLocator is PDF-specific.
- **Recommended model:** add stable ProviderResource; preserve SourceAsset as immutable payload snapshot; keep EditionRecord publication-specific; add typed SourceLocator supertype with PageLocator plus API record, dataset row/cell, web section, legal provision, media time, astronomy query, code reference and other typed locators.
- **Reuse:** AcquisitionEvent, BlobObject, ExtractionRun, EvidenceSpan, RightsRecord/RightsOperations, ReviewEvent and ProjectionOutbox; generalize ExtractionRun/EvidenceSpan targets through SourceLocator.
- **Provider evidence:** PubChem CID/SID/AID; NCBI database + accession/UID; World Bank source + country + indicator + period + vintage; JPL Horizons target + epoch + observer + frame + quantities; RFC/W3C versioned sections.
- **25-subject coverage:** complete locator compatibility matrix for Mathematics, Physics, Chemistry, Biology, Statistics, Geography, History, Economics, ICT, English, Bangla, Astronomy, Electronics, Music, Computer Science, Business Management, Accounting & Finance, Psychology, Sociology & Anthropology, Political Science, Philosophy & Ethics, Law, Engineering, Health & Sports Science, Arts & Design.
- **No implementation:** no code, tests, dependencies, provider adapters, SQL, database, source catalog, account, storage, policy, merge or deployment changed.
- **Next:** Batch 179 — typed SourceLocator/EvidenceSpan schema and migration compatibility proof.


## Batch 179 — Typed SourceLocator/Evidence Model & PageLocator Migration Compatibility Proof

- **Status:** IN_RESEARCH / DRAFT; relational contract and migration proof plan only. No SQL/migration.
- **Document:** [182 — Typed SourceLocator/Evidence Model & PageLocator Migration Compatibility Proof](182-typed-source-locator-evidence-model-and-page-locator-migration-compatibility-batch179.md).
- **Model:** ProviderResource is logical provider identity; SourceAsset remains immutable bytes; EditionRecord remains publication-specific; SourceLocator is a typed parent with PageLocator and API/dataset/legal/astronomy/code/media/score/archive subtypes.
- **Evidence:** preserve EvidenceSpan for exact text spans; add EvidenceValue for structured numeric/API data; use a typed EvidenceItem parent or exact typed link FKs, never an unvalidated polymorphic target ID.
- **Extraction:** generalize ExtractionRun to SourceLocator + extraction_kind, preserving page/OCR behavior and adding API normalization/dataset parsing without pretending those are PDFs.
- **Rights:** support stored payload, transient processing/no retention, and metadata-only source cases; no durable span/value if rights do not allow retention/use.
- **Migration:** additive ProviderResource/SourceLocator parent; exact PageLocator backfill; dual-read; typed locators; EvidenceItem/EvidenceValue; staged consumer migration; legacy deprecation only after zero legacy-only reads.
- **Tests:** backfill count/hash/offset invariants, typed locator resolution, rights/RLS, cross-tenant, concurrency, outbox ordering and rollback.
- **No implementation:** no code, SQL, migration, tests, dependencies, provider adapters, database, account, storage, policy, merge or deployment changed.
- **Next:** Batch 180 — source locator rights and evidence-item release policy matrix.


## Batch 180 — Rights Operation Matrix & Evidence-Item Release Policy

- **Status:** IN_RESEARCH / DRAFT; operation-specific rights policy design only. No legal approval or enforcement code.
- **Document:** [183 — Rights Operation Matrix & Evidence-Item Release Policy](183-rights-operation-matrix-and-evidence-item-release-policy-batch180.md).
- **Operation granularity:** separate ACQUIRE, STORE_SOURCE_BYTES, STORE_METADATA, EXTRACT_TEXT, OCR, INTERNAL_RETRIEVAL, CHUNK_AND_INDEX, EMBEDDING, EXTERNAL_MODEL_PROMPT, PARAPHRASE, QUOTE, PUBLIC_DISPLAY, TRANSLATION, AUDIO_TTS, EXPORT, CACHE, BACKUP, EVALUATION and MODEL_TRAINING.
- **Default:** unknown/expired/revoked/ambiguous rights deny the operation. Access or citation permission does not imply storage, embedding, external model prompt, TTS or redistribution permission.
- **Content-specific controls:** text/data, standards/books, API data, music/audio/score/artwork, images/figures and personal/sensitive datasets require separate treatment.
- **Privacy separation:** copyright/license rights do not establish privacy/legal basis; psychology, health, survey, ethnographic and learner data need separate minimization, consent/processor/retention review.
- **Enforcement:** canonical RightsRecord/RightsOperations gate each operation; revocation invalidates release receipts and RAG projections through existing ProjectionOutbox.
- **External policy anchors:** OSM ODbL, World Bank dataset-specific licensing, NCBI third-party content, WIPO Open Access policy.
- **No implementation:** no code, tests, dependencies, source catalog, SQL, database, account, storage, policy, merge or deployment changed.
- **Next:** Batch 181 — end-to-end rights enforcement decision-point map across acquisition, parser, RAG, lesson, board, voice, export and deletion.


## Batch 181 — End-to-End Evidence Rights Enforcement Decision-Point Map

- **Status:** IN_RESEARCH / DRAFT; enforcement map only. No policy engine or legal approval.
- **Document:** [184 — End-to-End Evidence Rights Enforcement Decision-Point Map](184-end-to-end-evidence-rights-enforcement-decision-point-map-batch181.md).
- **Pattern:** one deterministic Rights Policy Decision Point (PDP), with policy enforcement points at every operation boundary. Decisions bind exact source/version, operation, actor, tenant, vendor, audience and policy version.
- **Lifecycle coverage:** discovery, fetch, raw storage, parser/OCR, source review, evidence spans, chunking/indexing/embedding, external model prompts, oracle verification, lesson generation, citations, board, TTS, save, assessment, export and deletion.
- **Critical distinction:** INTERNAL_RETRIEVAL does not authorize EXTERNAL_MODEL_PROMPT, EMBEDDING or AUDIO_TTS. Each operation requires its own rights decision.
- **Race handling:** recheck rights before persistence/release; revoke mid-generation, cancel/discard/regenerate; invalidate RAG, cache, audio and export derivatives via existing outbox.
- **Current gaps:** source retriever/auditors not API-integrated; RAG lacks demonstrated operation-level rights; lesson API has no typed evidence manifest; board/voice/export do not show rights enforcement.
- **Fail-closed:** missing/expired/revoked rights or PDP outage deny new content operations; no LLM/UI flag may grant rights.
- **No implementation:** no code, tests, policy engine, SQL, database, account, storage, merge or deployment changed.
- **Next:** Batch 182 — end-to-end rights/provenance failure-injection test architecture.


## Batch 182 — End-to-End Rights & Provenance Failure-Injection Test Architecture

- **Status:** IN_RESEARCH / DRAFT; test architecture only. No test suite implemented.
- **Document:** [185 — End-to-End Rights & Provenance Failure-Injection Test Architecture](185-end-to-end-rights-provenance-failure-injection-test-architecture-batch182.md).
- **Layered proof:** policy unit/contract, DB RLS/grants/RPC, provider/egress, parser isolation, claim/oracle, API/lesson/board/voice E2E, revocation/deletion/concurrency and monitored canary.
- **Failure families:** unknown/expired/revoked rights; external prompt vs internal retrieval; TTS/export restrictions; SSRF/DNS/redirect; response/decompression limits; source identity conflicts; poisoned RAG; cross-tenant leakage; oracle correlation; stale citation; source revocation during model/TTS; stale UPSERT after REVOKE.
- **Test data integrity:** controlled fake providers are allowed only for protocol/security tests; factual claims use real rights-cleared sources and real lesson artifacts. Historical 54-output artifact remains ungrounded pilot data, not truth gold.
- **Database tests:** local Supabase/Postgres, pgTAP, JWT roles, service-role bypass checks, concurrency/idempotency and transactional rollback. Remote production testing remains separately unauthorized.
- **Observability:** rights allow/deny, external provider transmissions, evidence/release coverage, stale reads blocked, revocation propagation, cache/audio/export invalidation and zero cross-tenant successes.
- **No implementation:** no code, tests, dependencies, policy engine, SQL, database, account, storage, merge or deployment changed.
- **Next:** Batch 183 — runtime enforcement architecture and free-tier feasibility review under the $0 constraint.


## Batch 183 — Runtime Enforcement Architecture & Free-Tier Feasibility Audit

- **Status:** IN_RESEARCH / DRAFT; read-only repository/platform/account audit. No infrastructure changes.
- **Document:** [186 — Runtime Enforcement Architecture & Free-Tier Feasibility Audit](186-runtime-enforcement-and-free-tier-feasibility-audit-batch183.md).
- **Render Blueprint:** one Python web service, plan free; no worker/cron/queue service declared. API dependencies install Piper/Edge TTS/audio libraries; optional audio and embedding worker manifests exist but are not wired into Render.
- **Rate limiting:** positive finding — current API uses Supabase-backed shared counters, default fail-closed; defaults 6/min+100/day authenticated lessons, 3/min+20/day guest; separate voice limits. Must still load-test DB pressure.
- **RAG persistence:** RAGKnowledgeBase uses local SQLite; Render Free filesystem is ephemeral, so it is not durable across spin-down/restart/redeploy.
- **Render account inspection:** accessible workspace shows three web services, zero background workers and no service named mindloom-api. This does not rule out another workspace; no resources were changed.
- **Current Render Free constraints:** 0.1 CPU/512 MB, 15-minute idle spin-down, ~1-minute wake, 750 workspace instance hours, one instance only, no persistent disk/one-off jobs/SSH; Render says Free instances are not for production.
- **Supabase Free constraints:** 500 MB DB, 500 MB shared RAM, 1 GB file storage, 5 GB egress, 50 MB max file size, project pause after one week inactivity; daily backups are listed on Pro, not Free.
- **Decision:** strict $0 can support a constrained prototype/demo: lightweight synchronous API, Supabase metadata/auth/shared limits, candidate Postgres FTS, small deterministic oracles. Defer arbitrary file parsing/OCR, durable jobs, local embeddings/Qdrant, bulk acquisition, heavy scientific/audio workloads and 1,000–10,000 concurrency promises.
- **No implementation:** no code, dependency, service, environment variable, database, storage bucket, queue, migration, merge or deployment changed.
- **Next:** Batch 184 — $0-compatible capability admission and resource-budget matrix across all 25 Subject Engines.


## Batch 184 — $0-Compatible Capability Admission & Resource-Budget Matrix — All 25 Subject Engines

- **Status:** IN_RESEARCH / DRAFT; static source inventory and admission design only. No runtime measurements or implementation.
- **Document:** [187 — $0-Compatible Capability Admission & Resource-Budget Matrix](187-zero-cost-capability-admission-and-25-engine-resource-budget-matrix-batch184.md).
- **Verified inventory:** 58 subject-specific capabilities across all 25 engines: 31 registered through cross_discipline_capabilities.py for 11 subjects + 27 directly declared by 14 subjects.
- **Duplicate finding:** every engine inherits domain_query and knowledge_search; both use the same _search_knowledge handler and query contract. This creates 50 generic manifest entries but only one shared behavior per engine. Preserve compatibility until call-site audit; do not count aliases as separate implementations.
- **Separate shared tools:** EngineRegistry defines safe_arithmetic, symbolic_math and graph_engine; these are outside the 58 subject-specific capability count.
- **Runtime gap:** CapabilitySpec has no CPU/RAM/wall-time/concurrency/dependency/oracle budget; DemandDrivenSubjectEngine executes synchronously. Lazy loading does not provide hard timeout or process isolation.
- **Admission:** B0 small scalar inline candidate; B1 bounded text/list only after measurement; B2 scientific/native/large input deferred; B3 OCR/embedding/large model worker required; B4 high-risk claims require source/oracle/human review.
- **Optional dependency audit:** SymPy/NumPy/SciPy/Z3, RDKit/ChemPy/Cantera, Biopython, GeoPandas, Astropy, PySpice, spaCy, OCR, sentence-transformers/Qdrant and multimodal stacks are in optional manifests, not the Render base API image (except audio packages).
- **No implementation:** no code, tests, dependencies, registrations, migrations, database, account, worker, service, merge or deployment changed.
- **Next:** Batch 185 — independent oracle and capability correctness coverage matrix for all 58 capabilities.


## Batch 185 — Independent Oracle & Correctness Coverage Matrix — All 58 Subject-Specific Capabilities

- **Status:** IN_RESEARCH / DRAFT; current source/test audit and proposed oracle matrix. No correctness scores or implementation.
- **Document:** [188 — Independent Oracle & Correctness Coverage Matrix](188-independent-oracle-and-correctness-coverage-matrix-58-capabilities-batch185.md).
- **Current main:** 58 subject-specific capabilities across 25 engines; 31 cross-discipline + 27 directly declared. Plus 50 generic manifest rows (two aliases per subject, same knowledge-search handler) and three separate shared registry tools.
- **Test evidence:** 55-case matrix checks execution success, not most numerical outputs; Chemistry optional tests cover two more capabilities; one_sample_t_test has a direct execution test. All 58 have an execution test source, but this is not independent correctness proof.
- **Stronger current tests:** 200 independent formula regression cases cover 8 capabilities; 8 metamorphic tests cover 8 capabilities. Other known-answer/smoke tests vary in strength.
- **Dependency artifact:** run 51395873185 at older source SHA ee83fd4 reports 108 declarations and declaration_only verification; workflow conclusion was cancelled. Science-core smoke succeeded; Chemistry test step passed but job cancelled during cleanup; language-NLP smoke failed due missing SymPy/SciPy in that job's dependency set.
- **Historical divergence:** prior quality branch had 77 subject-specific capabilities; 19 are absent from current main, including Mathematics linear_algebra/numerical_ode/symbolic_calculus and Statistics ordinary_least_squares. This is branch divergence and requires owner reconciliation, not an assumed deletion.
- **Oracle matrix:** all 58 mapped to independent formulas, software libraries, authoritative references or qualified human review, with units, assumptions and forbidden claims.
- **Key issues:** mathematics.linear_equation handles polynomials up to degree four; one_sample_t_test overlaps hypothesis_test one_sample_t; Chemistry reaction_balance may fall back to SymPy, absent from chemistry optional manifest.
- **No implementation:** no code, tests, dependencies, registrations, SQL, database, account, worker, service, merge or deployment changed.
- **Next:** Batch 186 — reconcile historical capability divergences and missing priorities, then freeze the canonical 58-capability inventory.


## Batch 186 — Capability Scope Reconciliation & Canonical Inventory Decision Matrix

- **Status:** IN_RESEARCH / DRAFT; scope proposal only. No code restored or removed.
- **Document:** [189 — Capability Scope Reconciliation & Canonical Inventory Decision Matrix](189-capability-scope-reconciliation-and-canonical-inventory-decision-matrix-batch186.md).
- **Inventory states:** current main remains 58 active subject-specific capabilities; 19 historical quality-branch candidates remain separate and owner-decision-required.
- **P0 target gaps:** Mathematics linear_algebra, numerical_ode, symbolic_calculus; Statistics ordinary_least_squares. All four were explicit priorities and have historical independent-oracle test sources, but are not active on current main.
- **Other 15 candidates:** Astronomy coordinate transform/TLE; Bangla normalization/pronunciation; Biology DNA translation; Business critical path; Computer Science SQL static analysis; Electronics RC response; English reading-level/pronunciation; Geography ellipsoidal distance/area and planar topology; Music chord analysis; Physics unit conversion.
- **Historical evidence:** 12 of 19 candidates had independent-oracle test sources, 2 required external references, 5 needed an oracle. Historical PASS labels are not copied into current main.
- **No blind merge:** old branch requires dependency/wheel/resource revalidation and integration with current rights, provenance and resource admission contracts.
- **Shared/duplicate decisions:** unit conversion may be a GlobalCore tool; Bangla/English pronunciation should share an interface with separate locale data; spherical vs ellipsoidal geography remain separate models; domain_query/knowledge_search are aliases; one_sample_t_test overlaps hypothesis_test; linear_equation naming mismatch remains open.
- **Freeze decision:** do not freeze 58 as final target until P0 and other candidate decisions are recorded. Keep 58 active, 19 historical candidates and 3 shared registry tools separately traceable.
- **No implementation:** no code, tests, dependencies, registrations, branch merge, SQL, database, account, worker, service or deployment changed.
- **Next:** Batch 187 — canonical capability schema/version and evidence contract.


## Batch 187 — Canonical Capability Contract, Versioning & Evidence Schema

- **Status:** IN_RESEARCH / DRAFT; contract design only. No registry code/schema.
- **Document:** [190 — Canonical Capability Contract, Versioning & Evidence Schema](190-canonical-capability-contract-versioning-and-evidence-schema-batch187.md).
- **Contract:** stable capability ID + SemVer; subject/global identity; input/output schemas; dependency profile; runtime ExecutionBudget; network/side-effect policy; rights/evidence contract; independent VerificationProfile; risk/privacy; tests/ownership; alias/deprecation lifecycle.
- **Execution:** explicit input/output byte/item bounds, wall/CPU/RAM/concurrency/temp storage, cancellation and runtime profile. B2/B3 cannot run on Render Free API.
- **Evidence:** source locator/rights operations, freshness, claim scope and attribution requirements are declared per capability.
- **Verification:** independent oracle identity/version, independence rationale, reference data, tolerance/units, test vector digest and verification state.
- **Aliases:** domain_query/knowledge_search share one handler; one canonical ID plus compatibility alias proposed. one_sample_t_test overlaps hypothesis_test; preserve only if its extra CI/effect-size contract is distinct. linear_equation is a misleading ID for a degree-four polynomial solver.
- **Versioning:** breaking semantics require major version/new ID; deprecation uses telemetry, migration mapping and no silent deletion.
- **Inventory:** separate 58 active, 19 historical candidates, 4 required backlog, 3 global tools, aliases and deprecated records.
- **No implementation:** no code, tests, schema, registry, aliases, dependencies, IDs, database, account, worker, service, merge or deployment changed.
- **Next:** Batch 188 — incremental capability-contract migration/rollout without breaking existing routes or API contracts.


## Batch 188 — Capability Contract Migration & Compatibility Rollout Plan

- **Status:** IN_RESEARCH / DRAFT; rollout design only. No source changes.
- **Document:** [191 — Capability Contract Migration & Compatibility Rollout Plan](191-capability-contract-migration-and-compatibility-rollout-plan-batch188.md).
- **Existing foundations preserved:** CapabilitySpec IDs/versions, lazy handlers, GlobalCore 25-subject registry, capability_catalog manifest hash, TaskPlanner hash binding, ExecutionOrchestrator exact plan validation, capability_version in execution result.
- **Critical parity gaps:** QuestionRouter uses a hardcoded subset and omits all 31 cross-discipline capabilities; EngineOutputValidator recognizes only 18 of 58 subject-specific IDs, leaving 40 without a validator policy; router/validator sets disagree.
- **Release ambiguity:** structure-only validation can return needs_review with display_allowed=true. High-risk output must not be treated as verified or released solely from shape validation.
- **State divergence:** capability_catalog builds/caches declarations through a separate GlobalCore instance from runtime get_global_core(), so runtime disable state can diverge from planner state.
- **Rollout:** baseline snapshot → backward-compatible CapabilitySpec extension → additive catalogue → generated router contract → generated validator policy registry → execution admission → version pinning → evidence/rights receipts → aliases/deprecation → shadow release.
- **Compatibility:** preserve existing GlobalCore.route/execute signatures, manifest keys, plan fields, API lesson request/response and guest/auth behavior; add metadata only.
- **No implementation:** no code, tests, schemas, API contracts, dependencies, database, account, worker, service, merge or deployment changed.
- **Next:** Batch 189 — lesson-level evidence/release receipt schema and API integration boundary.


## Batch 189 — Lesson-Level Claim, Evidence & Release Receipt Schema

- **Status:** IN_RESEARCH / DRAFT; provenance schema and API boundary design only. No DB/API changes.
- **Document:** [192 — Lesson-Level Claim, Evidence & Release Receipt Schema](192-lesson-level-claim-evidence-and-release-receipt-schema-batch189.md).
- **Current gap:** AIEngine.format_engine_context serializes capability results as text; lesson JSON has no server-issued claim IDs/evidence links; LessonPlayer has no claim-to-step map; voice API receives text but no source/release identifiers; saved lesson_content has no normalized provenance sidecar.
- **Design:** immutable LessonRevision + LessonClaim + EvidenceItem/ClaimEvidenceLink + VerificationReceipt + RightsDecisionReceipt + LessonReleaseReceipt + step/voice claim maps.
- **Claim types:** calculations, source facts, standards, statistics, legal/health/engineering, structural feedback, examples, analogies, quotations and general explanations each have different release rules.
- **Channel-specific rights:** board display, external model prompt, TTS, save, export, cache and retention are separate operations.
- **Persistence:** keep lesson_content compact; store provenance sidecars separately with RLS, immutable receipts and revocation propagation. Guest lessons may return ephemeral receipts.
- **No implementation:** no code, API response, database table, migration, RLS policy, account, worker, service, merge or deployment changed.
- **Next:** Batch 190 — claim extraction and final-lesson validation strategy.


## Batch 190 — Claim Extraction & Final-Lesson Validation Strategy

- **Status:** IN_RESEARCH / DRAFT; research/design only. No implementation.
- **Document:** [193 — Claim Extraction & Final-Lesson Validation Strategy](193-claim-extraction-and-final-lesson-validation-strategy-batch190.md).
- **Research basis:** FActScore, ALCE, WiCE, A Closer Look at Claim Decomposition, Multilingual FActScore, AttributionBench, VERISCORE and ICAT.
- **Core findings:** claim decomposition itself is fallible; citation presence does not prove support; NLI/LLM attribution is not a sole truth oracle; factual precision must be paired with recall/coverage; Bangla/code-mixed verification cannot rely on English translation alone.
- **Pipeline:** intended claim plan → final lesson claim extraction → server-issued IDs → exact evidence spans → independent oracles/NLI triage/human review → final release receipt.
- **Metrics:** extraction precision/recall, decomposition coherence, evidence Recall@k, citation precision/recall, false-support rate, contradiction recall, numeric oracle agreement, factual precision, expected-content coverage and abstention quality.
- **$0 profile:** deterministic checks and existing oracles first; batched extraction/triage only within provider budget; no per-claim LLM call or local NLI model on Render Free; unresolved claims remain unverified/deferred.
- **No implementation:** no code, prompt, model, dataset, API, database, table, migration, account, worker, service, merge or deployment changed.
- **Next:** Batch 191 — provenance-aware lesson/board/voice rendering and synchronized claim-to-word alignment.


## Batch 191 — Provenance-Aware Lesson, Board & Voice Rendering Contract

- **Status:** IN_RESEARCH / DRAFT; source audit and design only. No UI/API changes.
- **Document:** [194 — Provenance-Aware Lesson, Board & Voice Rendering Contract](194-provenance-aware-lesson-board-voice-and-word-alignment-contract-batch191.md).
- **Existing foundation:** Edge-TTS word boundaries, Piper phoneme/sample alignment, UTF-16 source offsets, audio.currentTime-driven timeline, pause/seek/speed/captions, sequence write/pronounce/explain, tests for Bangla source-span mapping.
- **Gap:** no stable step/beat/claim IDs or claim-to-word map; voice API receives only text/language; job rows lack lesson revision/content digest/rights receipts.
- **Alignment issue:** write text is currently revealed proportionally over the spoken segment, not through explicit write-token-to-spoken-token pairs. Incomplete alignment falls back to proportional estimated word timing, despite a UI notice that describes sentence-level fallback.
- **Symbol mapping issue:** prepare_text expands operators to spoken Bangla but provider words are mapped back by token equality against the original formula, so symbols can produce unmatched spans.
- **Job/runtime:** Supabase voice job records are persisted, but execution uses FastAPI BackgroundTasks in the same API process; this is not a durable external worker. Audio base64 is stored in JSONB up to 10 MiB raw audio, and /tmp cache is ephemeral.
- **Design:** preserve audio-clock/timestamp architecture; add TeachingBeat, transformation maps, explicit alignment status, claim/rights/release IDs, and coarse fallback when exact mapping is unavailable.
- **No implementation:** no code, UI, API, database, migration, RLS, provider, voice model, worker, service, merge or deployment changed.
- **Next:** Batch 192 — end-to-end lesson release state machine and transactional persistence/revocation.


## Batch 192 — End-to-End Lesson Release State Machine, Persistence & Revocation

- **Status:** IN_RESEARCH / DRAFT; lifecycle/security design only. No migration/API changes.
- **Document:** [195 — End-to-End Lesson Release State Machine, Persistence & Revocation](195-end-to-end-lesson-release-state-machine-persistence-and-revocation-batch192.md).
- **Current persistence:** authenticated /api/lesson writes learning_sessions.lesson_content and activity_events through separate REST requests; guest lessons are ephemeral. lesson_content is capped at 262,144 bytes.
- **Voice jobs:** Supabase rows have user ownership and 10-minute expiry, but processing uses FastAPI BackgroundTasks in the same API process; audio_base64 is stored in JSONB up to 10 MiB raw audio; cleanup runs when new jobs are created.
- **Design:** separate lesson revision, claim, rights, voice render and learner session state machines; immutable content digests and receipts; atomic Postgres RPC transitions; idempotency; read-time revocation.
- **Security:** owner-scoped RLS, service-role server-only, restricted SECURITY DEFINER if required, private audio storage and short signed URLs; source revocation blocks reads immediately.
- **Semantics:** Save Lesson persists immutable revision/provenance; Save Progress updates session only; guest-to-account save requires explicit action.
- **No implementation:** no code, database table, RPC, migration, RLS policy, storage bucket, API, account, worker, service, merge or deployment changed.
- **Next:** Batch 193 — end-to-end test and observability matrix across 25 engines, claims, evidence, board/voice and lifecycle failures.


## Batch 193 — System E2E Test, Observability & Load Validation Matrix — 25 Engines

- **Status:** IN_RESEARCH / DRAFT; audit/design only. No tests or telemetry implemented.
- **Document:** [196 — System E2E Test, Observability & Load Validation Matrix](196-system-e2e-observability-and-load-validation-matrix-batch193.md).
- **Latest core CI:** run 51943820199 succeeded — 655 Python tests, migration validation, browser voice mapping, 2 Chromium E2E tests and Next.js build. Manual live topic benchmark was skipped.
- **Optional adapters:** run 51396157445 succeeded for contract audit, science-core, Chemistry and language-NLP smoke groups. Artifact still marks all 108 declarations declaration_only and input/output schemas not declared.
- **215 live Groq benchmark:** run 50836246532 generated 54/215; 53 sequence-contract passes; 161 unavailable/failed; 447 rate-limit errors, 59 bad requests, 34 truncations, 1 invalid lesson; 0 human review; 0 learning-gain measurement; subject-specific engine execution was false for all 215.
- **190 prompt structure set:** covers all 25 subject contexts but is mechanical lesson structure, not factual accuracy.
- **Claim auditor:** current prototype is lexical overlap over Wikipedia allowlisted sources, SHA256 integrity and number-presence checks; explicitly not independent truth verification; no integration in current API/AIEngine path found.
- **Observability/load:** no Locust/k6/Artillery suite or dedicated OpenTelemetry/Prometheus/Sentry instrumentation found. Define trace propagation, bounded metrics, privacy-safe logs and isolated 100–10,000 concurrency stages; do not run high concurrency on Render Free or real provider quotas.
- **No implementation:** no code, tests, benchmark, telemetry, workflow, dependency, database, account, worker, service, merge or deployment changed.
- **Next:** Batch 194 — architecture completion checklist and evidence-based finalization gate.


## Batch 194 — Architecture Completion Checklist & Evidence-Based Finalization Gate

- **Status:** IN_RESEARCH / DRAFT; completion audit only.
- **Document:** [197 — Architecture Completion Checklist & Finalization Gate](197-architecture-completion-checklist-and-finalization-gate-batch194.md).
- **Decision:** architecture is not yet complete. Research now covers major subsystems, but 19 critical product/architecture decisions remain open.
- **Scope blockers:** 58 active + 19 historical candidates; four P0 capability gaps; 25-subject taxonomy; router/validator parity; optional knowledge upload/RAG policy; BKT+FSRS learner model; provider/runtime/cost envelope; voice guest/job durability; claim/release and persistence lifecycle.
- **Freeze criteria:** stable interfaces, capability inventory, resource budgets, rights/evidence, guest/auth, lesson/board/voice, test/observability/load plan, no cross-document contradictions.
- **Closeout sequence:** Batch 195 scope decisions; 196 runtime/provider; 197 learning/pedagogy; 198 evidence/rights/multimodal; 199 integrated blueprint; 200 independent consistency audit; 201 sign-off package.
- **No implementation:** no code, tests, database, API, model, prompt, dependency, worker, service, merge or deployment changed.
- **Next:** Batch 195 — resolve scope/product decisions and freeze the 25-subject taxonomy boundary plus active/candidate capability inventory.


## Batch 195 — 25-Subject Scope, Taxonomy Boundary & Capability Inventory Freeze Proposal

- **Status:** IN_RESEARCH / DRAFT; scope/taxonomy proposal only. No taxonomy data or UI.
- **Document:** [198 — 25-Subject Scope, Taxonomy Boundary & Capability Inventory](198-25-subject-scope-taxonomy-boundary-and-capability-inventory-freeze-proposal-batch195.md).
- **Subject scope:** all 25 GlobalCore subjects are mapped to sector responsibilities and cross-subject boundaries; general/science remain global AI subjects, not subject engines.
- **Active inventory:** 58 current-main capabilities mapped across 25 subjects. Eight subjects currently have only one subject-specific capability; breadth gaps are explicit.
- **Candidate inventory:** 19 historical candidates remain visible; four P0 gaps (Math linear algebra, numerical ODE, symbolic calculus; Statistics OLS) are required target backlog; 15 remain candidate/deferred.
- **Taxonomy boundary:** Subject → Domain → Topic → Subtopic → Concept → Learning Objective; curriculum mapping is a separate overlay.
- **Engine rule:** topics are opaque runtime inputs; taxonomy nodes and topic-to-capability mappings live outside engines. Dynamic discovery creates provisional candidates and requires review before canonical promotion.
- **No implementation:** no taxonomy database/node, capability, code, API, UI, dependency, migration, account, worker, service, merge or deployment changed.
- **Next:** Batch 196 — core runtime/provider architecture, router/validator single source of truth, B0–B4 admission and $0 operating limits.


## Batch 196 — Core Runtime, AI Provider Abstraction & $0 Operating Envelope

- **Status:** IN_RESEARCH / DRAFT; source audit and architecture only. No provider/runtime implementation.
- **Document:** [199 — Core Runtime, AI Provider Abstraction & $0 Operating Envelope](199-core-runtime-provider-abstraction-and-zero-cost-operating-envelope-batch196.md).
- **Provider audit:** AIEngine, QuestionRouter and assessment generation call Groq directly. Three Groq models are configured; ai_provider_policy is Groq-specific budgeting/error classification, not a provider-neutral abstraction.
- **Existing strengths:** model-specific token budgets, bounded provider error diagnostics, daily quota model blocking, no synthetic lesson fallback, shared Supabase RPC rate-limit counters.
- **Provider gaps:** no common adapter/model profile/task policy; QuestionRouter and assessment do not share the same retry/error policy; Retry-After is parsed but not used in a bounded backoff loop; no account token/cost budget or circuit breaker.
- **Runtime gap:** capability execution remains synchronous in-process; catalogue says resource unmeasured and timeout not enforced. B2/B3 must be deferred on Render Free.
- **Classification correction:** B0–B3 are compute/resource tiers; A0–A3 are assurance/review overlays. Assurance is not a CPU/RAM tier.
- **Routing:** CapabilityContract must generate router, planner, validator and executor policy; missing validator policy defaults to blocked.
- **No implementation:** no code, provider, model, dependency, rate limit, database, worker, service, merge or deployment changed.
- **Next:** Batch 197 — learning/pedagogy architecture: lesson sequence, assessment, BKT+FSRS learner model, anti-crutch safeguards and learning outcomes.


## Batch 197 — Learning & Pedagogy Architecture: BKT, FSRS and Anti-Crutch

- **Status:** IN_RESEARCH / DRAFT; audit/design only. No model or assessment changes.
- **Document:** [200 — Learning & Pedagogy Architecture: BKT, FSRS and Anti-Crutch](200-learning-pedagogy-bkt-fsrs-and-anti-crutch-architecture-batch197.md).
- **Current lesson strengths:** level-based step ranges, teacher-style say/draw/write/pronounce/explain sequence, final practice question without answer, sequence normalization and voice/writing tests.
- **Mastery defects:** current skill_mastery is raw accuracy; one correct answer can create 100% mastery and next_topic recommendation. No BKT/FSRS module or concept-level review schedule exists.
- **Subject coverage defect:** assessment mastery constraints cover 13 subjects plus general and exclude 12 of the 25 engines.
- **Assessment integrity:** LLM-generated correct_option has no independent answer-key receipt; unverified items must not update mastery.
- **Diagnostic gap:** single wrong answer correctly remains unresolved, but the discriminating-probe loop is not integrated into API.
- **Architecture:** six layers (learner state, concept graph, pedagogical planner, subject intelligence, multimodal runtime, assessment/memory/adaptation); BKT estimates skill acquisition, FSRS schedules memory retention as separate state variables.
- **Anti-crutch:** progressive hints, worked-example fading, optional self-explanation/retrieval, step-anchored help and learner access to full explanations; no forced quiz or punitive delay.
- **No implementation:** no model, prompt, database, assessment item, mastery logic, FSRS library, BKT module, UI, API, migration, account, worker, service, merge or deployment changed.
- **Next:** Batch 198 — evidence, rights and multimodal architecture closeout.


## Batch 198 — Evidence, Rights, Optional Upload, Board/Voice & Revocation Closeout

- **Status:** IN_RESEARCH / DRAFT; policy/design only. No upload or provenance implementation.
- **Document:** [201 — Evidence, Rights, Optional Upload, Board/Voice & Revocation Architecture](201-evidence-rights-upload-board-voice-and-revocation-architecture-batch198.md).
- **Current ingestion:** RAGKnowledgeBase accepts bytes for PDF/DOCX/TXT/Markdown into local SQLite; PDFKnowledgeIngestion is a separate local-path parser. No production browser upload API/UI or Supabase Storage lifecycle was found.
- **Security gaps:** pypdf/python-docx are not declared in base requirements; parser isolation/resource quotas are not proven; DOCX hostile archive controls are incomplete; reviewer identity is caller-supplied; SQLite is ephemeral on Render Free.
- **$0 decision proposal:** optional TXT/Markdown only with strict limits and private ownership; PDF/DOCX/OCR remain disabled until isolated parser runtime; use FTS before embeddings.
- **Evidence/rights:** exact source spans, claim-level receipts and operation-specific rights for retrieval, external model, display, TTS, cache, export and retention.
- **Multimodal:** board and voice bind to one immutable lesson revision; TTS requires AUDIO_TTS rights; revocation blocks reads immediately and invalidates cached audio.
- **Guest:** preserve ephemeral text/board and authenticated-only voice until an explicit guest TTS decision.
- **No implementation:** no upload UI/API, storage bucket, parser, OCR, RAG database, claim auditor, TTS rights gate, RPC, RLS policy, migration, worker, service, merge or deployment changed.
- **Next:** Batch 199 — integrated final architecture blueprint.


## Batch 199 — Integrated MindLoom Final Architecture Blueprint

- **Status:** IN_RESEARCH / DRAFT; integrated reference, not approved for implementation.
- **Document:** [202 — Integrated MindLoom Final Architecture Blueprint](202-integrated-mindloom-final-architecture-blueprint-batch199.md).
- **Contents:** six-layer system architecture; 25 subject engines; 58 active + 19 candidate capabilities; canonical contract/routing; external taxonomy; provider abstraction; B0–B3 resource and A0–A3 assurance; optional upload; claim/evidence/release; teacher-style lesson/TeachingBeat; BKT+FSRS; board/voice; persistence/RLS/revocation; observability/load; deployment and failure flows.
- **Deployment clarification:** repository supports both Vercel FastAPI function (30s maxDuration) and Render Free web service. Canonical API host must be explicit; recommended current profile is Vercel frontend + Render API via NEXT_PUBLIC_API_BASE_URL, with Vercel function as separate fallback/preview.
- **Current evidence included:** 655 Python tests + 2 browser E2E pass; optional adapter smoke groups pass; live 215-case benchmark generated 54, not 215, and did not execute subject engines.
- **No implementation:** no code, API, database, migration, provider, model, dependency, worker, service, branch merge or deployment changed.
- **Next:** Batch 200 — independent consistency audit across architecture documents and source tree.


## Batch 200 — Independent Architecture Consistency Audit & Correction Ledger

- **Status:** IN_RESEARCH / DRAFT; cross-document/source consistency audit and documentation corrections.
- **Document:** [203 — Independent Architecture Consistency Audit & Correction Ledger](203-independent-architecture-consistency-audit-and-correction-ledger-batch200.md).
- **Canonical corrections:** 19 historical engine-candidate assignments represent 18 unique IDs; B0–B3 are compute classes and A0–A3 assurance overlays; ClaimEvidenceAuditor is lexical/source-integrity prototype only; frontend voice timing estimates unmatched words; source_supported is reference presence, not verified claims.
- **Benchmark correction:** 215 prompts attempted, 54 lessons generated, 53 passed, 161 unavailable/failed; no subject-engine execution, human review or learning gain.
- **Assessment correction:** current mastery is raw accuracy, one correct answer can create 100%, 12 subject IDs are absent from assessment constraints, and generated answer keys lack independent validation.
- **Deployment correction:** Vercel FastAPI function and Render API are both configured; one canonical API host must be selected per environment using NEXT_PUBLIC_API_BASE_URL.
- **Documentation:** root README, voice reliability and live benchmark docs corrected on the research branch to match source/artifact evidence.
- **No implementation:** no source code, tests, prompts, models, database, migration, dependency, account, worker, service, merge or deployment changed.
- **Next:** Batch 201 — final architecture sign-off package and user approval decisions.


## Batch 201 — Final Architecture Sign-Off Package & Implementation Roadmap

- **Status:** SUPERSEDED — NOT READY FOR OWNER APPROVAL; later audits identified material blockers.
- **Document:** [204 — Final Architecture Sign-Off Package & Implementation Roadmap](204-final-architecture-signoff-package-and-implementation-roadmap-batch201.md).
- **Integrated reference:** Document 202; **consistency corrections:** Document 203.
- **Historical recommendation (superseded):** keep 25 engines and 58 subject-specific IDs; retain 19 candidate assignments/18 unique IDs; preserve four P0 gaps. Later inventory corrected the total to 111 canonical identities (108 subject-scoped + 3 shared). external taxonomy; one CapabilityContract source; Groq-first provider adapter; B0/B1 inline only after measurement; TXT/Markdown optional upload; BKT+FSRS; authenticated voice; Vercel frontend + Render API; no 10k active AI/TTS claim on Render Free.
- **Implementation order:** contract/duplicate cleanup → 25-engine real capability activation/oracles → provider abstraction → lesson/evidence release → visual/voice → assessment/learner model → optional upload → free-tier hardening → real learner evaluation.
- **Gate:** this sign-off package is historical only. Do not request approval from it; use the current blocker register and revised readiness audit.
- **No implementation:** no code, test, database, API, provider, model, dependency, worker, service, merge or deployment changed.


## Current architecture research status — through Batch 223

**Plan version:** 8.65  
**Status:** IN_RESEARCH / DRAFT — consistency audit completed through Batch 220; not ready for owner approval.  
**Code baseline:** main HEAD 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443. Research branch remains documentation-only and is behind/diverged from main; do not merge without a fresh three-way review.

### Batch 202 — Capability Contract, Router and Validator Deep Audit
- **Document 205:** 25 engines and 55 direct deterministic cases exist, but catalogue is declarations_only; router/validator maintain separate hardcoded lists; direct execution does not prove end-to-end routeability.
- No source implementation was approved.

### Batch 203 — Exact 25-Engine Capability Inventory & Parity Matrix
- **Document 206:** 58 subject-specific declarations, 55 direct cases, 3 missing direct cases (molecule_analysis, chemical_equilibrium, one_sample_t_test).
- Correction: 50 inherited subject-scoped declarations (25 domain_query + 25 knowledge_search) bring the effective subject-scoped count to 108; plus 3 shared callable handlers = 111 canonical capability identities.

### Batch 204 — Capability Routing Disposition
- **Document 207:** all 58 subject-specific declarations have proposed route/assurance dispositions; prompt-explicit, prompt-or-structured and structured-input-only classifications are distinct.
- This is a proposed policy, not approved routing.

### Batch 205 — Exact Handler Semantics, Integrated Test Harness and Safe Rollout
- **Document 208:** line-by-line handler behavior, input bounds, optional fields, algorithm assumptions, integrated route tests, rollout and rollback requirements.
- Direct handler success is not independent correctness.

### Batch 206 — Cross-Layer Capability Identity, Alias and Policy Consistency
- **Document 209:** 111 canonical identities; 19 GlobalCore aliases; router admits only math among aliases; 69 router entries (25 domain_query + 22 knowledge_search + 22 custom); 39 subject-scoped routes missing; validator has 19 bare names and loses subject scope.
- **Document 210** (Batch 207) defines canonical CapabilityRef, alias resolution and owner approval checklist.

### Batch 207 — Canonical Capability Identity Contract and Owner Approval
- **Document 210:** canonical identity envelope and approval checklist; no source implementation authorized.
- Supporting appendices A/B preserve oracle and resource-budget research.

### Batch 208 — Production Learner API Route-Chain and Capability Reachability
- **Document 211:** orchestration path exists, but knowledge_search and six router-exposed capabilities are validator-blocked; 36 custom capabilities are not router-selectable; 11 engines are absent from the learner picker; explicit subject selection forces domain_query; failed execution can still continue to AI lesson generation.
- Follow-up correction: API accepts 25 subjects while lesson/assessment database constraints permit only 13 plus general, leaving 12 authenticated persistence failures. Frontend does not surface engine/assurance metadata.

### Batch 209 — Lesson Route Security, Trust-Boundary and Resource-Budget Audit
- **Document 212:** semantic field grounding, indirect prompt injection, no-evidence fallback, body-size limits, proxy trust, fail-open/off rate-limit modes, logging and provider/resource budgets require remediation.

### Batch 210 — Phase 1 Consolidated Architecture Blocker Register
- **Document 213:** 20 blockers with severity, evidence, dependencies and exit criteria; later correction adds B-21 for 25-subject database parity.
- Phase 1 remains gated.

### Batch 211 — End-to-End Lesson Output Provenance and Assurance
- **Document 224:** traces execution/source metadata through AIEngine, API response, frontend, saved lesson, voice and assessment; no final claim audit, immutable revision or user-visible assurance chain exists. Addendum: RAG engine_context is not passed to the local-reference grounding checker; final claim audit must bind to server-owned RAG evidence manifests.
- Appendix F adds prompt-injection/evidence-laundering threat detail.

### Batch 212 — Immutable Lesson Revision, Claim Release and Revocation
- **Document 215:** immutable lesson revisions, claim/evidence/rights/release receipts, voice/assessment binding, immediate read-time revocation and asynchronous cache cleanup.

### Batch 213 — Revision API, Migration Sequence and Rollback
- **Document 216:** additive schema, legacy backfill, dual-read/dual-write, revision-bound voice/assessment APIs, idempotent RPCs and rollback gates. Addendum: committed migration constraints cover 13 subjects + general while API accepts 25; 12 are missing. Live schema is unverified; read-only inspection required. CI currently validates only the voice ownership migration, not the full chain.

### Batch 214 — Assessment Integrity, BKT and FSRS
- **Document 217:** generated answer keys need independent validation; raw accuracy is not mastery; 12 subjects are absent from assessment constraints; BKT tracks KC mastery and FSRS tracks atomic memory separately.

### Batch 215 — 25-Subject Taxonomy and KC Mapping
- **Document 218:** no canonical taxonomy exists; defines 25 roots, concept/KC graph, multilingual labels, curriculum overlays, external capability mappings and provisional topic discovery.

### Batch 216 — Taxonomy Governance, Provenance and Discovery Evaluation
- **Document 219:** immutable releases, curator roles, source provenance, split/merge migration and per-language discovery evaluation.

### Batch 217 — TeachingBeat, Pedagogy, Board Reveal and Voice Synchronization
- **Document 220:** current prompt has strong guidance, but no stable beat/objective/claim IDs; pronunciation and explanation are merged; board reveal is proportional, not exact write-to-speech mapping; Bengali grapheme-safe reveal is missing.

### Batch 218 — Bangla/English Voice Quality and Pronunciation
- **Document 221:** Piper, Edge and optional Gemini paths; native-speaker/educator quality review, notation normalization, prosody and alignment metrics required.

### Batch 219 — End-to-End Lesson Evaluation and Real Learner Study
- **Document 222:** separates contract, capability, correctness, pedagogy, multimodal, learning outcome and equity evidence; defines 25-subject benchmark, educator review, controlled study, delayed retention and transfer.


### Batch 221 — Canonical Capability Identity, Router/Validator Parity and Routeability Remediation
- **Document 226:** remediation spec preserves the established source-of-truth direction: CapabilitySpec + referenced Pydantic v2 models → generated CCM → JSON Schema 2020-12 projection.
- Defines subject-qualified CapabilityRef, one alias resolver, execution receipts, digest propagation, generated router/planner/validator projections, strict transport parsing and staged migration.
- Reconciles retrieval declarations: domain_query and knowledge_search currently share one handler; prior canonical-manifest recommendation is knowledge_search canonical with domain_query as a deprecated alias unless distinct semantics are implemented.
- Preserves the two existing pilot candidates (physics:linear_kinematics and ict:base_conversion); no pilot schema or implementation was created.
- No source, dependency, parser, test, API, database, migration, merge or deployment changed.


### Batch 222 — Report-Only CCM Inventory and Two-Pilot Compatibility
- **Document 227:** source impact matrix for CapabilitySpec, SourceGroundedSubjectEngine, Physics/ICT pilots, CCM, GlobalCore, router/planner/orchestrator/validator, API and tests.
- Defines a deterministic report-only CCM artifact that enumerates source declarations, duplicate IDs, aliases, schema readiness, router/validator gaps and test evidence without executing handlers or importing optional scientific libraries.
- Preserves two existing pilots: physics:linear_kinematics and ict:base_conversion. Their current handler outputs require compatibility adapters; ICT's arbitrary-precision decimal integer should become a decimal string in a versioned output adapter, not a silent type change.
- No Pydantic model, schema, report artifact, dependency, test or source change.


### Batch 223 — Owner Decision Record and Report-Only CCM Acceptance Protocol
- **Document 228:** records 14 recommended owner decisions as PENDING; no approval inferred.
- Defines a read-only CCM inventory generator: enumerate 25 subjects, 108 raw subject registrations and 3 shared callables; report aliases, duplicate bare IDs, route/validator drift, schemas, dependencies, resource profiles and declared test evidence.
- Generator must not execute handlers, import optional scientific packages, call AI providers, access databases or change runtime behavior.
- Distinguishes 111 raw registration IDs from 86 normalized behavior identities only under the proposed knowledge_search/domain_query alias assumption.
- Defines report-only PR acceptance gates and prohibits route/schema enforcement switches in the first PR.
- No source, schema, dependency, test, API, database, migration, merge or deployment changed.

## Supporting research appendices (not numbered batches)
- **Appendix A:** independent oracle and golden-vector source inventory.
- **Appendix B:** resource/complexity/admission-budget audit.
- **Appendix C:** retry/circuit-breaker/concurrency/cancellation audit.
- **Appendix D:** persistence/idempotency/retention/privacy threat model.
- **Appendix E:** end-to-end privacy/authorization/data-flow matrix.
- **Appendix F:** untrusted-source/prompt-injection/evidence trust boundary.
- **Appendix G:** 58-capability benchmark protocol.
- **Appendix H:** 58-capability handler contract inventory.
- **Appendix I:** 58-capability oracle implementation tracker.
- **Appendix J:** Chemistry adapter deep audit.
- **Appendix K:** Non-capability import/callsite audit.
- **Appendix L:** P0 resource-amplification threat review.
- **Appendix M:** Session schema, RLS and idempotency audit.

## Batch 220 — Independent Architecture Consistency Audit & Readiness Decision
- **Document 225:** cross-document reconciliation confirms the architecture is NOT READY FOR OWNER APPROVAL. The duplicate research artifacts were reconciled into canonical Documents 224 and 216; temporary duplicate files 214–216 were removed.
- Latest branch comparison: 954 commits ahead, 55 behind, 244 changed files, no changed paths outside architecture/, docs/ and root README.md. Do not merge without a fresh three-way review.

## Current blockers before any new sign-off
1. Preserve all 111 canonical capability identities end-to-end; eliminate bare-name identity loss.
2. Resolve router/validator parity and explicit-subject override.
3. Fix 11-subject UI omission and 12-subject authenticated persistence gap.
4. Enforce evidence-aware fallback and final claim audit; expose assurance status in UI.
5. Add measured resource admission, hard cancellation and safe worker lifecycle.
6. Implement immutable lesson revision/provenance/revocation contracts.
7. Validate assessment answer keys and replace raw accuracy with validated BKT/FSRS state.
8. Populate and govern the 25-subject taxonomy before building its browser.
9. Implement exact write-to-speech mapping and native-speaker quality evaluation.
10. Complete real learner evaluation before making effectiveness claims.

**Next:** Batch 221 — canonical capability identity, router/validator parity and 25-subject routeability remediation specification. No source implementation, merge or deployment is authorized by this research.


### Batch 220 — Independent Architecture Consistency Audit & Readiness Decision
- **Document 225:** reconciles Batches 202–219, confirms 111 canonical capability identities, 55 direct cases, router/validator drift, 11 missing picker subjects, 12 database subject gaps, output-provenance and learner-model blockers.
- **Decision:** NOT READY FOR OWNER APPROVAL. Batch 201 sign-off package is superseded.
- GitHub compare shows the research branch diverged from main (954 ahead, 55 behind) with 244 changed files and no non-document paths; do not merge without a fresh three-way review.
- **Next:** Batch 221 — canonical capability identity, router/validator parity and 25-subject routeability remediation specification.



### Batch 224 — Retrieval Canonicalization & Explicit-Subject Routing Compatibility
- **Document 229:** all 25 engines inherit both domain_query and knowledge_search, but both names invoke the same _search_knowledge handler.
- Raw registration count is 111 (50 retrieval names + 58 domain-specific + 3 shared); under the pending alias decision this normalizes to 86 behavior identities (25 retrieval + 58 domain-specific + 3 shared) with 25 legacy aliases.
- Router prompts select domain_query; knowledge_search is present in 22 router contract maps but absent from the validator allowlist. The three first subjects (Mathematics, Physics, Chemistry) lack the knowledge_search router entry.
- API explicit-subject selection forcibly replaces a valid same-subject direct capability with domain_query. Proposed policy: explicit subject constrains ownership; preserve a grounded same-subject capability; otherwise use canonical subject-scoped retrieval or clarification.
- Owner decisions remain pending. No source/tests/API/database/migration/merge/deployment changed.
- **Next:** Batch 225 — reconcile owner decisions, report-only source inventory and current branch diff/compatibility status.


### Batch 225 — Owner Decision Reconciliation, Report-Only CCM and Branch Hygiene
- **Document 230:** all 14 owner decisions in Document 228 remain PENDING; no approval is inferred.
- Latest compare main...docs/mindloom-architecture-plan: diverged, 1,010 commits ahead, 55 behind, 250 changed files; 245 architecture files, 4 docs files and root README only. No source/test/config/migration paths changed.
- Branch remains unsuitable for direct merge; recommended future integration is a fresh docs-only branch from current main with curated approved files.
- Report-only CCM generator is not created; its required source-derived fields, prohibited side effects and acceptance gates are documented.
- No source, test, dependency, API, database, migration, merge or deployment changed.
- **Next:** Batch 226 — finalize report-only CCM artifact schema, deterministic inventory fields and cross-language digest golden vectors.


### Batch 226 — Report-Only CCM Schema, Static Inventory and JCS Digest Protocol
- **Document 231:** defines a read-only JSON inventory report, subject/registration/alias/router/validator/evidence records, AST extraction constraints and explicit unresolved states.
- RFC 8785 JCS + SHA-256 is recommended for cross-language digesting; Python sort_keys alone is not JCS. Digest excludes generated_at and report_digest; includes source commit and generator version.
- Defines Python/TypeScript golden vectors including Bengali Unicode, UTF-16 property sorting, array order, duplicate keys, non-finite values, unsafe integers and timestamp exclusion.
- Pydantic v2 remains the proposed canonical capability schema source, pending owner approval; no placeholder schemas or models created.
- No source, dependency, test, CI, API, database, migration, merge or deployment changed.
- **Next:** Batch 227 — import-graph audit for all 25 subject modules and shared registry to prove report-only enumeration does not import optional dependencies.


### Batch 227 — 25-Engine Import Graph & Manifest-Only Enumeration Safety
- **Document 232:** static import audit of all 25 subject engine modules and shared base/registry.
- No optional scientific dependency was found at module scope in the inspected engine modules; RDKit, SymPy, SciPy and RAG imports are handler-local/lazy.
- EngineRegistry creates lazy closures; imports of arithmetic/symbolic/graph helpers occur only when handlers execute.
- Report-only inventory may use capability_catalog per subject (include_shared=false) plus one general/shared call, subject to a clean-subprocess import guard.
- QuestionRouter should be parsed statically in the first report generator because importing it imports AIEngine/provider-facing code.
- No import-guard test was run; this remains a required acceptance gate.
- **Next:** Batch 228 — clean-subprocess import guard, report determinism and exact-commit evidence-binding test specification.


### Batch 228 — Clean-Subprocess Import Guard & Report Determinism Test Specification
- **Document 233:** defines a fresh Python 3.12 subprocess, forbidden-import guard, handler/DB/network/filesystem instrumentation, manifest-only invariants, JCS determinism and exact-commit CI evidence binding.
- Tests must verify all 25 manifest calls leave GlobalCore runtime caches empty and do not execute handlers.
- Report generation must never mark tests passed from static test names; missing exact-commit CI artifact means unknown.
- No test harness was created or run; no code/dependency/CI changes.
- **Next:** Batch 229 — reconcile exact report records and counts against all 25 manifests, three shared tools, router and validator.


### Batch 229 — Exact 25-Manifest and Cross-Layer Report Count Reconciliation
- **Document 234:** reconciles 25 subjects, 19 aliases, 50 inherited retrieval registrations, 58 subject-specific declarations, 108 subject-scoped registrations, 3 shared callables and 111 raw registrations.
- The 55 direct test case pairs are unique; per-subject counts and the three missing declarations are recorded.
- Router has 69 entries (25 domain_query + 22 knowledge_search + 22 custom), 28 allowed subject values; validator has 19 subject allowlist entries plus 3 shared branches.
- Candidate 86 behavior identities remains pending owner approval; current raw catalogue remains 111 registrations.
- Static count reconciliation only; report not generated and tests not run.
- **Next:** Batch 230 — reconcile the count model with capability_catalog's exact source output and record the execution-verification limitation.


### Batch 230 — Capability Catalogue Output-Shape and Execution Verification Boundary
- **Document 235:** reconciles current capability_catalog source behavior with the 111-row raw registration model.
- Current catalogue is subject-local and declarations_only; it returns untyped input/output placeholders, unmeasured resource profile and unenforced timeout policy.
- Existing manifest_hash uses Python json.dumps(sort_keys=True), not RFC 8785 JCS; it remains a legacy subject-local hash, separate from proposed report_digest.
- Source inspection supports import-light manifest enumeration, but catalogue execution and clean-subprocess guard were not run.
- No report JSON, hash, test pass or production state is claimed.
- **Next:** Batch 231 — final report-only CCM acceptance checklist and architecture freeze-readiness decision.


### Batch 231 — Architecture Research Closure & Freeze-Readiness Decision
- **Document 236:** consolidates the architecture boundaries, 14 owner decisions, report-only CCM acceptance, critical blockers and dependency-ordered implementation sequence.
- Research is consolidated enough to request owner approval, but architecture is **NOT FROZEN / NOT APPROVED**.
- Critical blockers remain: canonical contract/route parity, 12-subject database migration mismatch (live state unknown), frontend assurance metadata, assessment answer-key verification, calibrated mastery, 25-subject skill graph, oracle/resource evidence.
- Research branch is a documentation archive and not merge-ready; refresh diff before integration.
- **Next:** Batch 232 — final contradiction/link/duplicate-ID audit across master plan, README and Documents 202–236.


### Batch 232 — Final Architecture Index, Link, Duplicate-ID & Branch Consistency
- **Document 237:** checked 163 local Markdown links in the master plan and 318 in architecture README; all targets exist.
- Documents 202–236 have unique Document IDs among present files. Numeric gaps 214 and 223 remain unassigned; no renumbering.
- Latest branch comparison: 1,031 commits ahead, 55 behind, 257 documentation-only changed files (252 architecture, 4 docs, root README); no source/test/config/API/database/migration paths.
- Branch remains a research archive, not merge-ready. Architecture remains IN_RESEARCH / DRAFT; owner decisions pending.
- **Next:** Batch 233 — prepare the owner approval record with exact defaults, alternatives, risks and approval/revision mechanism.


### Batch 233 — Owner Architecture Approval Record
- **Document 238:** single approval record for D-01 through D-14 with recommended defaults, alternatives and revision semantics.
- All decisions remain PENDING; no owner approval is inferred.
- Architecture approval would authorize only the approved report-only PR0 preparation and offline/CI validation, not runtime changes, migrations, merge or deployment.
- **Next:** Batch 234 — continue non-mutating research on remaining API raw JSON/request-boundary risks while owner approval is pending.


### Batch 234 — API Raw JSON Boundary, Request-Body Admission & Pre-Parse Rate Limit
- **Document 239:** current FastAPI app installs CORSMiddleware only; no application-level raw body cap or strict duplicate-key/non-finite JSON parser was found.
- Pydantic field bounds exist (lesson question 6,000 chars; voice text 12,000), but body parsing/model validation occurs before endpoint-level rate-limit calls.
- Vercel's default 4.5 MB body cap is a platform ceiling, not an application admission policy; proposed 192 KiB raw JSON cap requires worst-case Unicode tests before adoption.
- requirements.txt does not pin the transitive Starlette version, so middleware availability must be verified before choosing maintained RequestBodyLimitMiddleware vs a custom ASGI receive wrapper.
- No code/dependency/test/CI changes.
- **Next:** Batch 235 — authentication, proxy-derived client identity and shared rate-limit ordering audit.


### Batch 235 — Authentication, Proxy Identity & Shared Rate-Limit Ordering
- **Document 240:** shared Supabase fixed-window rate limiter is atomic and service-role-only; authenticated user and guest buckets are separate.
- Invalid Authorization requests call Supabase Auth before any rate limit and return 401 without consuming a bucket. A coarse pre-auth IP admission layer is required before auth/body parsing.
- Vercel documents that it overwrites X-Forwarded-For with the public client IP; trusted_proxy_hops=1 is plausible for the current direct Vercel path but not live-verified.
- Guest IP bucket uses unsalted SHA-256 and user bucket includes raw UUID; recommend keyed HMAC pseudonyms and production enforcement of rate_limit_mode=enforce.
- No source/SQL/dependency/CI/deployment change.
- **Next:** Batch 236 — provider budget, retry/circuit-breaker and concurrency admission audit.


### Batch 236 — AI/TTS Provider Budget, Retry, Circuit-Breaker & Concurrency
- **Document 241:** current Groq lesson generation may issue up to 3 models × 2 calls/model; generic response can issue 3 × 4,000-token calls; assessment can issue 3 × 3,000-token calls.
- Per-model completion caps are not a global account budget. Retry-After is captured but not used; no shared circuit breaker, global provider token reservation or in-flight concurrency cap was found.
- Voice fallback may traverse Gemini → Piper → Edge; same-text locks are not global concurrency control. Gemini SDK retry behavior must be explicitly bounded.
- Recommends shared provider/account budget + leases, request attempt budget, retry/backoff/circuit-breaker and separate TTS audio budget. No provider request was run.
- No source/test/dependency/database/CI changes.
- **Next:** Batch 237 — reconcile provider budget controls with the $0 Vercel/Render topology and available shared storage/worker constraints.


### Batch 237 — Zero-Cost Deployment Topology & Provider Admission Feasibility
- **Document 242:** repo defines Vercel FastAPI function maxDuration=30 and Render Free web service, but connected-account inspection found no MindLoom-user Vercel project or mindloom-api Render service in accessible workspaces.
- Render Free sleeps after 15 minutes, has ephemeral filesystem and no free background-worker service; it is prototype/preview, not production SLA.
- Vercel Hobby Fluid Compute offers higher platform duration/auto-scaling, but current repo's explicit 30-second override remains; usage quotas are not unlimited.
- Supabase Free can host small shared admission state but has DB quota/shared compute/pause limits; not an unlimited Redis replacement.
- Recommended one authoritative API host, shared Supabase provider budget, no durable worker claims, and block heavy parser/long TTS until isolation exists.
- No host/project/service/deployment or code changes.
- **Next:** Batch 238 — R0–R3 capability resource-admission matrix across all 58 capabilities and 25 engines.


### Batch 238 — 58-Capability Runtime Admission Matrix
- **Document 243:** assigns provisional B0–B3 compute classes and A0–A3 assurance targets to all 58 subject-specific capabilities.
- No capability is currently admitted inline/worker because resource profiles are unmeasured and timeouts unenforced.
- B2/B3 remain deferred until isolated runtime exists; B0/B1 still require exact target-runtime measurement.
- Corrects prior B0–B4 mixing: human review is assurance A2/A3, not compute tier B4.
- Shared retrieval and three shared tools remain separate from the 58; local SQLite RAG is not durable/shared across serverless instances.
- **Next:** Batch 239 — dependency graph of all blockers and a single sequenced implementation roadmap.


### Batch 239 — Architecture Blocker Dependency Graph & Single Implementation Roadmap
- **Document 244:** consolidates all blockers into one dependency graph and sequenced PR0–PR11 plan.
- Owner decisions precede report-only CCM; strict ingress/provider admission and subject DB compatibility precede learner-facing rollout; canonical contract precedes route parity; assessment verification and skill graph precede calibrated mastery.
- B2/B3 remain deferred without isolated worker; one authoritative API host required.
- Architecture freeze, implementation, merge and deployment remain NOT APPROVED/NOT AUTHORIZED.
- **Next:** Batch 240 — executive freeze summary and exact first approved work package.


### Batch 240 — Executive Architecture Freeze Summary & PR0 Approval Gate
- **Document 245:** consolidates the architecture into one executive decision record, P0 blockers, $0 topology and first work package.
- Research is consolidated through Batch 240; architecture is not approved or frozen.
- All 14 owner decisions remain pending.
- If approved, only PR0 report-only CCM generator and safety tests are authorized; no runtime route changes, database migrations, merge or deployment.
- No source/test/dependency/CI/API/database/migration/merge/deployment changed.


## Batch 204 — 58-Capability Routing, Schema and Assurance Register

- **Document:** [207 — Capability Routing, Schema and Assurance Register](207-capability-routing-schema-assurance-register-batch204.md).
- All 58 declarations across 25 subject engines receive a conservative initial disposition, assurance target and schema/verification gate.
- Most deterministic operations are STRUCTURED_INPUT_ONLY; a small set of scalar/text operations may be LLM_SELECTABLE only when every value is explicit and grounded. Chemistry equilibrium, statistical distributions/hypothesis tests, secure Python analysis and weekly training-load output remain blocked pending exact review.
- Schema design must use explicit JSON Schema dialect, typed inputs/outputs, units, bounds and semantic validation. JSON Schema format alone is not enough for domain constraints.
- Validator/router parity: 16 overlapping subject IDs; six router IDs absent from validator allowlist; two validator IDs not explicit router choices.
- No code, test, dependency, database, migration, merge or deployment changed. Status remains IN_RESEARCH / DRAFT.
- **Next:** Batch 205 — integrated parity test harness, independent oracle protocol, migration/canary/rollback and evidence template.


## Batch 205 — Integrated Verification Harness and Migration Protocol

- **Document:** [208 — Integrated Capability Verification and Migration Protocol](208-integrated-capability-verification-and-migration-protocol-batch205.md).
- Separates manifest, direct execution, schema, router grounding, planner integrity, orchestration, validator/release, browser/API and resource/security test layers.
- Defines independent oracle receipts and source/review evidence requirements.
- Defines additive shadow migration, router/validator shadow comparison, narrow canary, kill switch and immutable policy rollback.
- No tests were run and no code/runtime changes were made. Status remains IN_RESEARCH / DRAFT.
- **Next:** Batch 206 — source-level audit of each handler's actual validation, output shape, edge cases, imports and resource hazards.


## Batch 206 — Priority Handler Source Audit

- **Document:** [209 — Priority Handler Source Audit: Chemistry, Statistics and Python Static Analysis](209-priority-handler-source-audit-chemistry-statistics-python-batch206.md).
- Inspected the three declarations missing from the 55-case direct matrix, plus Statistics distribution/hypothesis handlers and Python AST analyzer.
- Found real safeguards: lazy scientific imports, finite numeric validation, bounded arrays/AST and non-execution of submitted Python code.
- Open risks: Cantera free-form composition/mechanism constraints and no enforced resource budgets; chemistry solver bounds/oracle; Statistics family-specific assumptions and missing integrated tests; AST parser resource isolation and incomplete static detection semantics.
- A3 law/health/psychology/finance tools are descriptive calculators, not professional advice or authoritative truth.
- Static inspection only; no tests run and no implementation changes.
- **Next:** Batch 207 — remaining shared registration handlers and the rest of the subject engine handler audit.


## Batch 241 — Subject Handler, Shared Execution and Knowledge-Layer Source Audit

- **Document:** [246 — Subject Handler, Shared Execution and Knowledge-Layer Source Audit](246-subject-handler-source-audit-batch241.md).
- Source-inspected nine direct engines: Mathematics, Physics, Biology, Geography, Astronomy, Electronics, Economics, ICT and Music; additionally inspected the shared demand-driven lifecycle, source-grounded knowledge layer and the shared cross-discipline registration function.
- Positive controls include lazy loading, finite-value checks, explicit scientific model assumptions, DNA alphabet/length validation, coordinate bounds, pending-review ingestion, default-deny reviewer authorization and several bounded shared tools.
- Main unresolved risks include missing typed input/output schemas and enforced resource budgets; missing cancellation/timeouts; shallow output validation; aggregate knowledge-memory exposure; retrieval degradation/deduplication semantics; geographic spherical-model limitations; parser/AST depth; numerical overflow/tolerance; and shared crosstab category/output amplification.
- No tests were executed. No source, test, dependency, database, migration, CI, merge or deployment changes.
- **Next:** Batch 242 — complete shared 31-handler contract and resource audit.


## Batch 242 — Complete Shared 31-Handler Contract and Resource Audit

- **Document:** [247 — Shared 31-Handler Contract and Resource Audit](247-shared-31-handler-contract-resource-audit-batch242.md).
- Reconciled all 31 registered shared handlers across 11 broad disciplines and reviewed each implementation's input constraints, formulas, outputs, resource growth and assurance requirements.
- Identified a reproducible normalization collision defect in `shannon_diversity`; high-priority unbounded dense-output risk in `categorical_crosstab`; recursive-depth risks in propositional logic; and significant matrix/memory and numerical-stability evidence gaps in psychometric/statistical handlers.
- Exact integer arithmetic and explicit professional-domain limitations are positive controls, but do not replace typed contracts, independent oracles or runtime admission.
- No tests or benchmarks were run. No source, test, dependency, database, migration, CI, merge or deployment changes.
- **Next:** Batch 243 — reconcile all 58 declarations to actual handlers, router, planner, validator and test coverage.


## Batch 243 — 58-Capability Declaration, Router, Planner, Validator and Test Reconciliation

- **Document:** [248 — 58-Capability Routing, Validator and Test Reconciliation](248-58-capability-routing-validator-test-reconciliation-batch243.md).
- Reconciled 27 direct engine declarations plus 31 shared discipline registrations across 25 engine modules.
- Found five direct capabilities absent from QuestionRouter contracts and all 31 shared discipline handlers absent from router contracts. The direct matrix has 55 cases but omits Chemistry molecule_analysis, Chemistry chemical_equilibrium and Statistics one_sample_t_test.
- Router/validator mismatch remains: six router-exposed subject/capability pairs are not in the validator allowlist; frequency_table and pearson_correlation are validator-listed but not router-selectable; knowledge_search has no validator policy.
- Confirmed impossible ohms_law route semantics: router requires all three fields and rejects null, while the handler requires exactly two non-null values.
- Catalogue schemas remain untyped, resource profiles unmeasured and timeouts unenforced. The 55-case test matrix calls GlobalCore directly and does not cover the integrated learner request path or independent oracle correctness.
- No tests were executed. No source, test, dependency, database, migration, CI, merge or deployment changes.
- **Next:** Batch 244 — route provenance, grounding integrity and learner-request trust boundary audit.


## Batch 244 — Learner Request Provenance, Grounding and Lesson-Release Trust Boundary

- **Document:** [249 — Learner Request Provenance, Grounding and Lesson-Release Trust Boundary Audit](249-learner-request-provenance-grounding-trust-audit-batch244.md).
- Traced the actual `POST /api/lesson` path from Pydantic request through QuestionRouter, subject override, planner, orchestrator, output validator, context formatter and AI lesson generation.
- Confirmed the public request does not accept arbitrary route/plan/engine payloads; route is constructed internally and the API applies authentication/rate-limit before AI generation.
- Identified a high-priority failure-propagation gap: failed/blocked deterministic execution is omitted from engine context but lesson generation still proceeds without an explicit failure state.
- Identified a retrieval/computation semantic mismatch: reviewed source passages and citation provenance from `domain_query` are labelled as computation and explicitly described as not citations/external evidence in the AI prompt.
- Explicit subject selection currently overwrites any deterministic route capability with `domain_query`; this requires an owner/product decision.
- Positive control: successful `needs_review` outputs retain their release label/warning in context and prompt instructions require disclosure.
- No tests were run. No source, test, dependency, database, migration, CI, merge or deployment changes.
- **Next:** Batch 245 — final lesson claim provenance, evidence binding and failure-safe release contract.


## Batch 245 — Final Lesson Claim Provenance, Evidence Binding and Learner-Facing Release

- **Document:** [250 — Final Lesson Claim Provenance, Evidence Binding and Learner-Facing Release Audit](250-final-lesson-claim-provenance-evidence-binding-release-audit-batch245.md).
- Traced local teacher-note retrieval, lesson prompt construction, normalization, source-grounding checks, API response/persistence and frontend rendering.
- Confirmed local notes and subject-engine RAG are separate channels; engine RAG is passed as generic computation context, not as the structured source-reference argument.
- Source quote checks cover selected step fields but not sequence pronunciation/explanation; lexical overlap is not claim entailment or authoritative verification.
- Frontend lesson types/rendering do not consume engine_execution, release_status, source quotes or evidence metadata; the model's verbal disclaimer is not a machine-enforced learner-visible status.
- Defines a claim/evidence/computation receipt graph and explicit UI release contract as required architecture.
- No tests were executed. No source, frontend, test, dependency, database, migration, CI, merge or deployment changes.
- **Next:** Batch 246 — final architecture contradiction and decision register reconciliation.


## Batch 246 — Architecture Contradiction Register and Freeze Readiness

- **Document:** [251 — Architecture Contradiction Register, Owner Decision Dependencies and Freeze Readiness](251-architecture-contradiction-register-and-freeze-readiness-batch246.md).
- Reconciles the 14 pending owner decisions D-01–D-14 with source evidence from Batches 241–245 and existing PR0–PR11 roadmap.
- Consolidates 14 cross-layer contradictions, including missing canonical typed contracts, retrieval alias/prompt semantics, ID and digest mismatch, raw JSON admission, explicit-subject override, router/validator parity, resource admission and learner-facing evidence release.
- Adds 12 newly evidenced blockers, including Shannon key collision, crosstab output amplification, impossible Ohm's-law route, deterministic execution failure propagation and missing frontend release state.
- Confirms architecture is not frozen; user permission for continued research is not owner approval. PR0 remains the first package only after explicit approval and is report-only.
- No tests were run. No source, test, dependency, database, migration, CI, merge or deployment changes.
- **Next:** Batch 247 — PR0 report-only CCM static inventory completeness and evidence-binding audit.


## Batch 247 — PR0 Report-Only CCM Static Inventory and Evidence Binding

- **Document:** [252 — PR0 CCM Static Inventory Completeness and Evidence-Binding Audit](252-pr0-ccm-static-inventory-completeness-and-evidence-binding-batch247.md).
- Reconciles exact expected counts: 25 subject manifests, 19 aliases, 50 inherited retrieval rows, 58 subject-specific declarations, 108 subject-scoped rows, 3 global shared tools, 111 raw rows, 69 router entries, 28 allowed subjects, 19 validator entries plus 3 shared branches, and 55 unique direct test references.
- Defines separate record types, non-double-counting rules, source provenance, AST plus manifest-only inventory, clean-subprocess boundary and JCS/CI evidence binding.
- 86 normalized behavior identities remain conditional on pending D-02; no test definitions are marked as passing.
- No report was generated and no tests/import guard were run. No source, test, dependency, CI, API, database, migration, merge or deployment changes.
- **Next:** Batch 248 — PR0 static parser grammar and source-provenance completeness specification.


## Batch 248 — PR0 Static Parser Grammar and Source-Provenance Completeness

- **Document:** [253 — PR0 Static Parser Grammar and Source-Provenance Completeness Specification](253-pr0-static-parser-grammar-and-source-provenance-spec-batch248.md).
- Defines non-executing AST grammar for GlobalCore maps, 11 shared engine registrations, 31 shared handler tuples, 27 direct CapabilitySpec declarations, 50 inherited retrieval rows, 3 global shared tools, router/validator literals and 55 direct test references.
- Defines exact source provenance, AST allowlist, parser failure taxonomy, source-to-manifest parity and clean-process constraints.
- The shared registration function is statically structured as literal subject-keyed tuples and can be parsed without invoking handlers; no parser was implemented or run.
- No report, tests or import guard were executed. No source, dependency, CI, API, database, migration, merge or deployment changes.
- **Next:** Batch 249 — PR0 source-map, alias collision and manifest parity acceptance matrix.


## Batch 249 — PR0 Source Map, Alias Collision and Manifest Parity

- **Document:** [254 — PR0 Static Parser Source Map, Alias Collision and Manifest Parity Acceptance Matrix](254-pr0-source-map-alias-collision-and-manifest-parity-batch249.md).
- Adds a 25-module source map with source SHAs and declaration/registration line ranges; confirms 14 direct modules/27 declarations and 11 shared modules/31 registrations.
- Reconciles inherited 50 rows, 108 subject-scoped rows, 3 global shared tools and 111 raw registration rows.
- Finds subject-boundary drift: GlobalCore has 19 aliases, Router accepts only math, API accepts no aliases, and persisted subject IDs are canonical-only. Router's geo normalization branch is unreachable because geo is rejected before alias normalization.
- Defines AST-to-manifest parity, alias normalization invariants, cross-boundary test vectors and PR0 source-map acceptance.
- No parser/report/tests/import guard were run. No source, dependency, CI, API, database, migration, merge or deployment changes.
- **Next:** Batch 250 — static-vs-runtime manifest parity failure model and report severity matrix.


## Batch 250 — PR0 Static/Runtime Manifest Parity Failure Model and Severity Matrix

- **Document:** [255 — PR0 Static-vs-Runtime Manifest Parity Failure Model and Report Severity Matrix](255-pr0-manifest-parity-failure-model-and-severity-matrix-batch250.md).
- Defines exact primary/qualified parity fields, P0/P1/P2/UNKNOWN severity, partial-report semantics, router/validator disposition rules, CI/test evidence requirements and resource-admission status.
- Confirms runtime manifest is a declaration snapshot; adapter_binding is heuristic metadata, state is instance-specific, and no runtime manifest/import-guard execution was performed.
- Source commit baseline 58b2f5a... remains historical; branch-head commit SHA was not re-established in this batch.
- PR0 acceptance requires complete inventory, verified source commit, AST/runtime parity, clean subprocess and exact-commit evidence; production_readiness remains false.
- No report, parser, tests or import guard were run. No source, dependency, CI, API, database, migration, merge or deployment changes.
- **Next:** Batch 251 — PR0 final evidence artifact schema and cross-process determinism receipt.


## Batch 251 — PR0 Final Evidence Artifact Schema and Cross-Process Determinism Receipt

- **Document:** [256 — PR0 Final Evidence Artifact Schema and Cross-Process Determinism Receipt](256-pr0-final-evidence-artifact-schema-and-determinism-receipt-batch251.md).
- Defines report/evidence-bundle/owner-approval separation, top-level JSON Schema 2020-12 envelope, nested record requirements, status dimensions and digest inclusion/exclusion.
- Specifies RFC 8785 JCS + SHA-256, safe integer/decimal-string/Unicode policy, duplicate-key/non-finite rejection and Python/TypeScript golden vectors.
- Defines two-process PYTHONHASHSEED determinism receipt and exact source/CI artifact binding.
- No schema file, generator, report or test was created/run. No source, dependency, CI, API, database, migration, merge or deployment changes.
- **Next:** Batch 252 — PR0 evidence bundle verification, CI run identity and artifact retention policy.


## Batch 252 — PR0 CI Evidence Bundle, Run Identity and Artifact Retention

- **Document:** [257 — PR0 Evidence Bundle Verification, CI Run Identity and Artifact Retention Audit](257-pr0-ci-evidence-bundle-and-artifact-retention-audit-batch252.md).
- Inspected exact-commit GitHub Actions run #2613 / run ID 51945077672 for source commit 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443.
- Unit job passed 655 tests in 4.314 seconds, including the 55-case capability matrix, 25-engine registration/retrieval tests, router/planner/validator component tests and selected orchestrator-validator integrations.
- Chemistry optional tests passed their dependency-aware contract, but RDKit/Cantera success paths are not established; ChemPy was absent and SymPy fallback was available.
- Frontend voice/E2E/build and disposable PostgreSQL migration-validation jobs succeeded; topic-benchmark was skipped; workflow artifacts list was empty.
- Clarifies 3 missing direct-matrix cases are not absent from the entire test suite; separate tests exist, including one_sample_t_test.
- No new workflow was run. No code, tests, dependency, CI workflow, database, migration, merge or deployment changed.
- **Next:** Batch 253 — exact-commit CI coverage map and integrated learner-path test gap matrix.


## Batch 253 — Exact-Commit CI Coverage Map and Integrated Learner-Path Test Gap Matrix

- **Document:** [258 — Exact-Commit CI Coverage Map and Integrated Learner-Path Test Gap Matrix](258-exact-commit-ci-coverage-and-integrated-learner-path-gaps-batch253.md).
- Maps 655 unittest-reported results (654 named verbose lines across 63 modules) into engine/capability, lesson, evidence/RAG, API/security, voice, pedagogy/learning, libraries and Chemistry adapter coverage.
- Identifies 200 generated formula-regression cases across eight tools and eight metamorphic properties; these are meaningful regression tests but not independent external oracle receipts.
- Confirms separate tests for all three capabilities missing from the 55-case matrix; RDKit/Cantera/ChemPy success paths remain unproven in the CI environment.
- Clarifies component and selected orchestrator-validator integration tests exist, but no complete API→router→planner→orchestrator→validator→lesson→frontend path was established.
- Topic benchmark job was skipped; no artifacts were attached.
- No new tests/workflows were run. No source, test, dependency, CI, database, migration, merge or deployment changes.
- **Next:** Batch 254 — capability-by-capability test adequacy, oracle independence and missing boundary matrix.


## Batch 254 — Capability-by-Capability Test Adequacy, Oracle Independence and Missing Boundary Matrix

- **Document:** [259 — Capability Test Adequacy, Oracle and Boundary Matrix](259-capability-test-adequacy-oracle-and-boundary-matrix-batch254.md).
- Maps all 27 direct and 31 shared declarations to test evidence and known boundaries.
- Confirms 55 direct matrix pairs executed, three absent from that matrix but separately tested; one_sample_t_test passed separately; RDKit/Cantera success paths remain unknown.
- Maps 200 generated formula-regression cases across eight shared tools and eight metamorphic properties; neither is an external independent oracle receipt.
- Identifies untested Shannon collision, crosstab amplification, recursive parser depth, extreme numerical/memory/geometry and optional adapter success boundaries.
- No tests were run. No source, test, dependency, CI, API, database, migration, merge or deployment changes.
- **Next:** Batch 255 — oracle candidate selection and domain reference protocol for all 25 subjects.


## Batch 255 — Independent Oracle Candidate Selection and Domain Reference Protocol for All 25 Subjects

- **Document:** [260 — Independent Oracle Candidate Selection and Domain Reference Protocol for All 25 Subjects](260-independent-oracle-candidate-selection-all-25-subjects-batch255.md).
- Defines A0–A3 assurance levels, independence criteria, metamorphic-testing rules and per-capability evidence receipts.
- Maps independent oracle/reference strategies across all 25 subjects and the 58 declarations, including SymPy/Z3, SciPy/R, RDKit/Open Babel/PubChem, Cantera/NASA CEA/NIST, Biopython/NCBI, PROJ/GeographicLib, JPL Horizons, ngspice/Xyce, W3C WCAG, MIDI, IFRS, Bangla corpora and expert-reviewed humanities/education rubrics.
- Synthesizes peer-reviewed software-oracle/metamorphic-testing research and AI tutoring benchmark/RCT/rubric research; interactive SciSpace paper table was presented.
- No dependency or test changes; no capability promoted to A1/A2; D-01–D-14 remain pending.
- **Next:** Batch 256 — oracle independence audit for existing 58 capabilities and test fixture provenance.


## Batch 256 — Oracle Independence and Fixture Provenance Audit

- **Document:** [261 — Oracle Independence Audit for Existing 58 Capabilities and Test Fixture Provenance](261-oracle-independence-and-fixture-provenance-audit-batch256.md).
- Audits the 55 direct matrix cases, 36 shared tests, 200 generated regression cases, eight metamorphic properties and validator secondary checks.
- Finds no complete A1 independent-oracle or A2 authoritative/human-review receipt for any of the 58 capabilities in inspected test evidence.
- Distinguishes fixed hand-calculated fixtures, formula-correlated regression cases, metamorphic properties, secondary validator checks and optional dependency-unavailable tests.
- Defines fixture provenance schema and assurance acceptance rules.
- No tests were run. No source, test, dependency, CI, API, database, migration, merge or deployment changes.
- **Next:** Batch 257 — 58-capability oracle fixture backlog, dataset licensing and offline reference snapshot plan.


## Batch 257 — Oracle Fixture Backlog, Dataset Licensing and Offline Reference Snapshots

- **Document:** [262 — 58-Capability Oracle Fixture Backlog, Dataset Licensing and Offline Reference Snapshot Plan](262-oracle-fixture-backlog-licensing-and-offline-snapshots-batch257.md).
- Defines a free/local-first fixture acquisition plan across all 25 subjects and 58 capabilities, with source manifests, raw/normalized/derived digest separation and offline deterministic CI.
- Audits licensing: BanglaNLG and ScienceQA are non-commercial; Universal Dependencies treebanks have mixed licenses; PubChem/NCBI rights are source/submitter-dependent; IFRS/MIDI text redistribution is restricted; NIST/NASA data remain dataset-specific.
- Flags Open Babel GPL-2.0 for legal review; RDKit BSD, SciPy BSD, SymPy New BSD and Z3 MIT are candidates subject to release/dependency checks.
- No datasets downloaded, no fixture/dependency/test changes.
- **Next:** Batch 258 — offline fixture manifest schema, reference snapshot versioning and refresh controls.


## Batch 258 — Offline Fixture Manifest Schema, Snapshot Versioning and Refresh Controls

- **Document:** [263 — Offline Fixture Manifest Schema, Reference Snapshot Versioning and Refresh Controls](263-offline-fixture-manifest-schema-versioning-and-refresh-controls-batch258.md).
- Defines separate ReferenceManifest, RawReferenceSnapshot, NormalizedFixture, ExpectedResultFixture and EvidenceReceipt artifacts.
- Specifies rights/redistribution gates, SHA digest chain, immutable snapshot versions, offline CI, manual refresh/diff/review and data protection rules.
- No data or fixture files were downloaded/created; no tooling or tests changed.
- **Next:** Batch 259 — oracle snapshot refresh security, supply-chain integrity and reference drift detection.


## Batch 259 — Oracle Snapshot Security, Supply-Chain Integrity and Drift Detection

- **Document:** [264 — Oracle Snapshot Refresh Security, Supply-Chain Integrity and Reference Drift Detection](264-oracle-snapshot-security-supply-chain-and-drift-detection-batch259.md).
- Defines external-source threat model, allowlisted HTTPS acquisition, SSRF/redirect controls, archive/parser isolation, hash/signature/attestation binding and immutable promotion/rollback.
- Separates publisher version, content, API schema, license, transformation, oracle and semantic drift; stale snapshots remain historical but cannot silently support current claims.
- Aligns with GitHub Artifact Attestations, Sigstore/in-toto, SLSA provenance, full-SHA GitHub Action pinning and NIST SSDF; attestations are not correctness proof.
- No acquisition pipeline or tooling implemented. No source, dependency, CI workflow, API, database, migration, merge or deployment changes.
- **Next:** Batch 260 — final oracle evidence readiness matrix and PR0/PR5 dependency boundary.


## Batch 260 — Final Oracle Readiness Matrix and PR0/PR5 Boundary

- **Document:** [265 — Final Oracle Evidence Readiness Matrix and PR0/PR5 Dependency Boundary](265-final-oracle-readiness-matrix-and-pr0-pr5-boundary-batch260.md).
- Consolidates readiness across all 25 subjects and 58 declarations: all have test references, but no A1/A2 oracle receipt or measured/enforced resource budget is established.
- Separates PR0 report-only inventory from PR5 pilot oracle/resource admission and PR6 lesson evidence/UI release work.
- Identifies all blockers to capability promotion and confirms no production-ready status.
- No code, test, dependency, dataset, CI, API, database, migration, merge or deployment changes.
- **Next:** Batch 261 — final architecture decision pack, owner approval checklist and implementation authorization boundary.


## Batch 261 — Final Architecture Decision Pack and Approval Boundary

- **Document:** [266 — Final Architecture Decision Pack, Owner Approval Checklist and Implementation Authorization Boundary](266-final-architecture-decision-pack-and-approval-boundary-batch261.md).
- Consolidates all D-01–D-14 recommended defaults, rationale, affected source areas, consequences and package dependencies.
- Confirms architecture approval, PR0 implementation, later PRs, merge and deployment remain separate authorization gates.
- Canonical owner record Document 238 remains unchanged; all 14 decisions are PENDING.
- No source, test, dependency, database, CI, merge or deployment changes.
- **Next:** Batch 262 — final research closure audit and master architecture cross-reference integrity.


## Batch 262 — Final Research Closure Audit and Master Architecture Cross-Reference Integrity

- **Document:** [267 — Final Research Closure Audit and Master Architecture Cross-Reference Integrity](267-final-research-closure-and-cross-reference-integrity-audit-batch262.md).
- Verified all 21 document paths for Batches 241–261, unique sequential IDs MINDLOOM-ARCH-246 through MINDLOOM-ARCH-266, non-empty content, file SHAs and matching README/master-plan links.
- Corrected stale README Current status. Batch 263 subsequently re-established main HEAD at 58b2f5a... and verified 41 critical source/test file SHAs.
- Confirms D-01–D-14 remain pending, architecture is not frozen and PR0 remains unauthorized.
- No source, test, dependency, dataset, CI, API, database, migration, merge or deployment changes.
- **Next:** Batch 263 — current main baseline revalidation and PR0 preflight evidence checklist.


## Batch 263 — Current Main Baseline Revalidation and PR0 Preflight Evidence Checklist

- **Document:** [268 — Current Main Baseline Revalidation and PR0 Preflight Evidence Checklist](268-current-main-baseline-revalidation-and-pr0-preflight-checklist-batch263.md).
- Re-queried current main and verified HEAD 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443; docs branch HEAD before this batch's updates was 11979d57d13b0f7141d92c7828ecef208b99c1bc.
- Re-fetched 25/25 engine files, 7/7 shared/global/router/validator/API files and 9/9 core test files; all 41 SHAs match.
- Clarifies the 2-commit compare response and latest docs-only deletion; does not claim the entire repository had zero changed files.
- Defines PR0 preflight gates for owner authorization, source binding, AST inventory, guarded manifest enumeration, JCS determinism, evidence artifacts and scope control.
- PR0 remains NOT AUTHORIZED. No parser, import guard, report, test, dependency, CI workflow, API, database, migration, merge or deployment changed.
- **Next:** Batch 264 — PR0 static parser implementation risk review and minimal safe file/module impact map.


## Batch 264 — PR0 Static Parser Risk Review and Minimal File Impact Map

- **Document:** [269 — PR0 Static Parser Implementation Risk Review and Minimal Safe File/Module Impact Map](269-pr0-static-parser-risk-review-and-minimal-file-impact-map-batch264.md).
- Audits scripts/audit_engine_dependencies.py: it imports GlobalCore, capability_catalog and library_readiness and therefore is not a safe pure-static parser entrypoint.
- Proposes 5–6 new report-only files plus one verified existing CI workflow change; zero changes to engines, API, frontend, database or production dependencies.
- The exact CI workflow path remains unidentified and must not be guessed.
- Separates pure AST parsing, report validation and optional guarded manifest-only runtime parity.
- Supplementary source inspection confirmed unbounded AST parsing, silent skip-on-error behavior, import-time sys.path mutation and runtime GlobalCore calls in the existing dependency audit; it is unsuitable as a static-only parser.
- Exact push CI run 51945077672 passed 655 Python tests, 2 browser tests, Next.js build and disposable PostgreSQL migration validation; topic-benchmark was skipped. The CI Python job installed science-core optional dependencies, which the proposed minimal PR0 job must avoid.
- No implementation, tests, dependencies, CI workflow, API, database, migration, merge or deployment changed.
- **Next:** Batch 265 — PR0 parser test fixture catalogue and static grammar coverage matrix.


## Batch 265 — PR0 Parser Test Fixture Catalogue and Static Grammar Coverage Matrix

- **Document:** [270 — PR0 Parser Test Fixture Catalogue and Static Grammar Coverage Matrix](270-pr0-parser-test-fixture-catalogue-and-grammar-coverage-batch265.md).
- Defines 30 positive grammar fixtures, 38 negative/unresolved fixtures and 15 cross-file integration fixtures for the static parser.
- Adds restricted non-executing grammar for the eight generated regression templates (200 cases) and separates synthetic parser tests from pinned-source integration tests.
- Requires AST branch/grammar coverage, mutation tests, source-span/Unicode checks and no application imports.
- No tests, fixtures, parser or dependencies created.
- **Next:** Batch 266 — PR0 static parser output contract, finding code registry and error precedence.


## Batch 264 supplementary verification — PR0 parser boundary

- Re-fetched `scripts/audit_engine_dependencies.py`, `tests/test_engine_dependency_audit.py`, `requirements-optional/science-core.txt` and `src/engines/library_readiness.py` from main 58b2f5a...; hashes match the recorded source map.
- Confirmed the dependency audit script modifies `sys.path`, imports runtime modules, constructs GlobalCore, silently skips some parse/read failures, has no pre-parse size or AST limits and invokes runtime registry data. It is not a safe static-only parser.
- Inspected exact GitHub Actions run 51945077672 and job logs: 655 Python tests in 4.314s; 2 browser playback tests; Next.js build; disposable PostgreSQL migration validation; topic benchmark skipped.
- The existing Python CI job installs the optional science-core dependency group. PR0's dedicated static job should use the standard library only and must not copy that broad installation.
- Exact workflow YAML path and permissions remain unverified; do not guess or edit a workflow.


## Batch 266 — PR0 Static Parser Output Contract, Finding Code Registry and Error Precedence

- **Document:** [271 — PR0 Static Parser Output Contract, Finding Code Registry and Error Precedence](271-pr0-static-parser-output-contract-finding-code-registry-and-error-precedence-batch266.md).
- Defines the report envelope, source snapshot, parser identity, records, relationships, unresolved syntax, invariant results and integrity digest.
- Establishes stable finding-code families for source integrity, parser safety, syntax/grammar, identity, relationships, parity, schema and digest failures.
- Defines precedence from source integrity through parser safety, syntax, grammar, identity, relationship, parity/count, schema and canonical digest; includes cascade suppression and PARTIAL/FAILED derivation.
- Requires RFC 8785 JCS conformance, I-JSON restrictions, Unicode preservation and array-order rules; current sorted `json.dumps` is not JCS.
- Separates static AST evidence from runtime manifest, CI pass, oracle correctness, resource readiness and learner-facing release evidence.
- No schema, parser, test, fixture, dependency, CI, source, API, database, migration, merge or deployment changes.
- **Next:** Batch 267 — PR0 report schema draft, JSON Schema validator compatibility and JCS library selection.


## Batch 267 — PR0 Report Schema, Validator Compatibility and JCS Library Selection

- **Document:** [272 — PR0 Report Schema Draft, JSON Schema Validator Compatibility and JCS Library Selection](272-pr0-report-schema-jsonschema-and-jcs-library-selection-batch267.md).
- Recommends JSON Schema Draft 2020-12 as the report contract, with strict object properties and a separate semantic validator for cross-record identity, source-span, digest and count checks.
- Evaluates Python jsonschema Draft202012Validator for development/CI only; Pydantic generation is not treated as full arbitrary JSON Schema validation.
- Re-fetches exact v0.3.0 tag and PyPI artifacts: jcs 0.3.0 is the leading JCS candidate (Apache-2.0 plus PSF-derived file, no runtime dependencies, 2026 release with RFC/reference vectors, multi-OS/Python CI and PyPI provenance); rfc8785 0.1.4 remains a comparator with an older published artifact and a current-main/source metadata discrepancy. jsonschema 4.26.0 is the Draft 2020-12 dev-only validator candidate (MIT; attrs/jsonschema-specifications/referencing/rpds-py transitive dependencies). Exact wheel/sdist SHA-256 values are recorded in Document 272; nothing installed.
- Requires RFC 8785 vectors, upstream corpus and differential testing; explicitly rejects custom JCS and json.dumps(sort_keys=True) as substitutes.
- Keeps schema/JCS dependencies out of production and scientific optional requirements.
- No schema, parser, tests, dependencies, workflow, source, API, database, migration, merge or deployment changes.
- **Next:** Batch 268 — PR0 dependency provenance, exact release pinning and cross-implementation conformance test plan.


## Batch 267 supplementary — exact package provenance

- Verified jcs v0.3.0 source tag, pyproject, license files, changelog, test source, CI and release workflows. PyPI wheel SHA-256: `c8e0113e717873f22ea7090cf877eed45a8715997eedc60c18ff789a3e89106d`; sdist SHA-256: `92fecdd084a3e2cf896d11fdd5e2c52b6b86996061a3455fb3a4885cf651c6d6`.
- Verified jcs release's RFC Appendix B/upstream reference corpus and first-100,000 ES6 float vector checksum coverage, Python 3.8–3.15 / three-OS CI and PyPI provenance metadata.
- Verified rfc8785 PyPI 0.1.4 hashes and the discrepancy between published release metadata and current main source metadata; do not install from branch or assume release parity.
- Verified jsonschema 4.26.0 metadata: MIT, Python >=3.10, Draft 2020-12 support, and exact transitive dependency set; candidate remains dev-only.
- Updated candidate recommendation: jcs 0.3.0 + jsonschema 4.26.0 as proposed audit-only pins, conditional on local RFC vector reproduction and owner approval. No packages installed.


## Batch 268 — PR0 Dependency Lock Provenance and JCS Conformance Test Plan

- **Document:** [273 — PR0 Dependency Lock Provenance and JCS Conformance Test Plan](273-pr0-dependency-lock-provenance-and-jcs-conformance-test-plan-batch268.md).
- Verifies jcs 0.3.0 exact tag commit, PyPI wheel/sdist hashes, Apache-2.0 + PSF license files, RFC/reference test sources and multi-platform Python CI.
- Verifies jsonschema 4.26.0 MIT metadata, Draft 2020-12 support, wheel/sdist hashes and transitive dependency set.
- Records rfc8785 0.1.4 hashes as a comparator and documents the published artifact/current-main metadata discrepancy.
- Defines the full RFC Appendix B numeric vectors, Unicode UTF-16 property-order vector, strict invalid-input tests, differential/metamorphic checks and JSON Schema/semantic validation suites.
- Requires JCS golden bytes to come from RFC expected vectors; two implementations with shared reference lineage are not independent oracles.
- No packages installed; no tests run; no lockfile, schema, parser, CI, source, API, database, migration, merge or deployment changes.
- **Next:** Batch 269 — PR0 strict JSON input, duplicate-key rejection and canonical payload boundary.


## Batch 269 — PR0 Strict JSON Input, Duplicate-Key Rejection and Canonical Payload Boundary

- **Document:** [274 — PR0 Strict JSON Input, Duplicate-Key Rejection and Canonical Payload Boundary](274-pr0-strict-json-input-duplicate-key-and-canonical-payload-boundary-batch269.md).
- Defines strict serialized-report ingestion: byte cap, strict UTF-8, nesting preflight, duplicate-aware object-pairs hook, non-finite/float rejection, safe integer range, Unicode scalar validation and post-parse limits.
- Separates source-manifest, canonical report-content and execution-receipt digests using distinct domain prefixes and non-recursive payload projections.
- Proposes configurable limits (8 MiB report, depth 64, 64 KiB string, 20k members, 100k array items, 500k nodes, 10s wall time) explicitly marked unmeasured and subject to 3× headroom calibration.
- Adds strict-input and digest finding codes; no code/schema/tests/lockfile/workflow changed.
- **Next:** Batch 270 — PR0 source manifest acquisition, repository-root containment and symlink/path threat model.


## Batch 270 — PR0 Source Manifest Acquisition and Path Containment Threat Model

- **Document:** [275 — PR0 Source Manifest Acquisition, Repository-Root Containment and Symlink/Path Threat Model](275-pr0-source-manifest-acquisition-and-path-containment-threat-model-batch270.md).
- Recommends exact-commit Git object acquisition: resolve commit/tree, inspect recursive tree modes, reject symlink (120000), submodule (160000), unexpected types and missing required paths, then read exact bytes by blob SHA.
- Separates Git commit/tree/blob identity from raw SHA-256; prohibits mutable working-tree reads, Git filters, LFS fetching and automatic network fetch.
- Defines path traversal, case-fold/Unicode collisions, Windows reparse-point and Git replacement/alternate-object threat handling.
- Records that the GitHub file connector returns individual file SHAs but does not expose recursive tree mode enumeration; CI preflight must use Git plumbing before claiming symlink safety.
- Adds source-manifest finding codes SRC014–SRC025.
- No Git source commands, parser, schema, tests, dependencies, CI, API, database, migration, merge or deployment changes.
- **Next:** Batch 271 — PR0 source manifest coverage, explicit path set and commit-to-report traceability matrix.


## Batch 271 — PR0 Source Manifest Coverage and Commit-to-Report Traceability Matrix

- **Document:** [276 — PR0 Source Manifest Coverage, Explicit Path Set and Commit-to-Report Traceability Matrix](276-pr0-source-manifest-coverage-explicit-path-set-and-traceability-matrix-batch271.md).
- Defines 33 fixed application source files: 25 subject engines and 8 central factory/inheritance/registry/router/validator/API modules.
- Defines the test-source set as every regular Git-tree path under tests/ matching test_*.py; exact baseline count/path digest remains UNKNOWN until tree preflight, avoiding guessed file counts.
- Maps 18 extractor IDs to source files and record kinds; includes 25 factories, 19 aliases, 27 direct declarations, 31 shared registrations, 50 inherited expansions, 3 global tools, 69 router entries, 28 router subject values, 19 validator IDs, 3 shared branches, API mappings and test execution references.
- Defines commit→tree→blob→raw hash→AST span→record→relationship→finding→report digest→execution receipt traceability.
- Separates source declarations, router reachability, validator support, direct test cases, generated templates, CI pass and oracle evidence.
- No manifest file, parser, tests, dependencies, CI, source, API, database, migration, merge or deployment changes.
- **Next:** Batch 272 — PR0 static parser source-span semantics, Unicode columns and raw blob mapping.


## Batch 272 — PR0 Static Parser Source-Span Semantics and Raw Blob Mapping

- **Document:** [277 — PR0 Static Parser Source-Span Semantics, Unicode Columns and Raw Blob Mapping](277-pr0-source-span-utf8-byte-column-and-raw-blob-mapping-batch272.md).
- Confirms Python AST columns are UTF-8 byte offsets while tokenize columns count Unicode code points; these must not be mixed.
- Defines raw Git blob byte line maps, LF/CRLF/CR behavior, strict UTF-8 policy, absolute offsets, end-exclusive spans and span SHA-256.
- Adds Bangla, emoji, combining-character, tab and line-ending fixtures; preserves source bytes without normalization.
- Defines multi-file provenance for inherited/shared records and stable source locator IDs.
- Adds source-span finding codes SRC026–SRC034.
- No parser, tests, source, dependencies, CI, schema, API, database, migration, merge or deployment changes.
- **Next:** Batch 273 — PR0 parser runtime version pin, AST grammar compatibility and cross-version reproducibility.


## Batch 273 — PR0 Python Runtime Pin and AST Grammar Compatibility

- **Document:** [278 — PR0 Parser Runtime Version Pin, AST Grammar Compatibility and Cross-Version Reproducibility](278-pr0-python-runtime-pin-ast-grammar-and-cross-version-reproducibility-batch273.md).
- Inspected the exact historical GitHub Actions Python job log: CPython 3.12.16 at /opt/hostedtoolcache/Python/3.12.16/x64.
- Recommends CPython 3.12.16 as the initial canonical PR0 runtime, with exact patch recorded in parser identity and receipt.
- Separates Python runtime, grammar/AST contract, MindLoom extractor grammar, report schema and JCS version domains.
- Documents PEP 695/701 changes in 3.12, AST field/API changes in 3.13 and TemplateStr/Interpolation plus legacy node removals in 3.14.
- Defines 3.13/3.14 shadow-only compatibility runs and semantic projection comparison; no canonical report switching.
- No parser, tests, dependency, CI, source, API, database, migration, merge or deployment changes.
- **Next:** Batch 274 — PR0 AST extractor grammar: literal resolution, unsupported syntax and confidence classification.


## Batch 274 — PR0 AST Extractor Grammar and Resolution Classification

- **Document:** [279 — PR0 AST Extractor Grammar: Literal Resolution, Unsupported Syntax and Confidence Classification](279-pr0-ast-extractor-grammar-literal-resolution-and-confidence-classification-batch274.md).
- Defines exact EX01–EX18 patterns for GlobalCore factory comprehension/aliases, direct CapabilitySpec declarations, shared registration tuple loops, inherited capabilities, global tools, router sets/contracts, validator branches, API regex/persistence mapping and test references.
- Introduces R0–R5 evidence classes: exact literal, exact local symbol, exact pattern, partial static, dynamic unresolved and unsupported syntax. These are not production assurance levels.
- Prohibits arbitrary expression evaluation; f-strings, dynamic imports, conditionals and unsupported calls remain unresolved.
- Confirms source-specific syntax variants: compact/spaced calls, keyword CapabilitySpec fields, lambda self-method, shared default-bound lambda, router empty set(), API IfExp and test helper forwarding.
- No parser, test, fixture, CI, dependency, source, API, database, migration, merge or deployment changes.
- **Next:** Batch 275 — PR0 extractor scope control, unsupported syntax coverage and false-positive/negative evaluation plan.


## Batch 275 — PR0 Extractor Scope Control and FP/FN Evaluation

- **Document:** [280 — PR0 Extractor Scope Control, Unsupported Syntax Coverage and False-Positive/Negative Evaluation Plan](280-pr0-extractor-scope-control-coverage-and-fp-fn-evaluation-batch275.md).
- Separates source-scope completeness, broad candidate discovery, exact resolution and semantic completeness.
- Defines terminal classifications for every candidate AST node; no silent skip/ignore status.
- Defines scope/candidate/resolved coverage and gold precision/recall, with zero unclassified candidates and zero baseline FP/FN as acceptance targets.
- Requires independent manual gold inventory across all source-derived baseline records, plus mutation-based fixtures for new/dynamic syntax and drift.
- Clarifies unsupported-but-surfaced candidates cause PARTIAL; silent omission causes FAILED.
- No parser, tests, fixtures, CI, dependency, source, API, database, migration, merge or deployment changes.
- **Next:** Batch 276 — PR0 candidate discovery grammar and broad AST sweep: preventing silent omission.


## Batch 276 — PR0 Broad AST Candidate Discovery and Silent-Omission Controls

- **Document:** [281 — PR0 Candidate Discovery Grammar and Broad AST Sweep: Preventing Silent Omission](281-pr0-candidate-discovery-broad-ast-sweep-and-silent-omission-controls-batch276.md).
- Defines a two-pass pipeline: broad deterministic AST candidate sweep, then exact EX01–EX18 resolution.
- Defines 33 candidate detector rules across ID ranges CD001–CD011, CD020–CD025, CD030–CD036 and CD040–CD048; the intervening ID gaps are reserved.
- Defines scope trees, tracked bindings, shadowing, instance receiver rules and control-flow ancestry.
- Requires one terminal classification for every candidate, deterministic deduplication and per-file/per-extractor coverage matrix; no silent omission.
- No parser, tests, fixtures, CI, dependency, source, API, database, migration, merge or deployment changes.
- **Next:** Batch 277 — PR0 scope/binding resolution proofs and interprocedural boundary for shared registrations and tests.


## Batch 277 — PR0 Binding Resolution Proofs and Interprocedural Boundary

- **Document:** [282 — PR0 Scope/Binding Resolution Proofs and Interprocedural Boundary for Shared Registrations and Tests](282-pr0-binding-resolution-proofs-and-interprocedural-boundary-batch277.md).
- Defines a bounded lexical binding model and six explicit static proof patterns: GlobalCore factory comprehension, subject ID propagation, shared registration tuple/lambda capture, direct CapabilitySpec handler binding, EngineRegistry local handlers and one-level test helper forwarding.
- Specifies the subject constructor chain from subclass → SourceGroundedSubjectEngine → DemandDrivenSubjectEngine, including normalized literal fixed-point and call order.
- Distinguishes default-bound lambda capture from closure capture; rejects arbitrary helper chains, alias chains, dynamic imports and mutations.
- Adds proof receipts with binding edges, scope IDs, source locators, shadowing/mutation scans and interprocedural depth.
- No parser, tests, fixtures, CI, dependencies, source, API, database, migration, merge or deployment changes.
- **Next:** Batch 278 — PR0 source-scope mutation and adversarial binding test catalogue.


## Batch 278 — PR0 Source-Scope Mutation and Adversarial Binding Test Catalogue

- **Document:** [283 — PR0 Source-Scope Mutation and Adversarial Binding Test Catalogue](283-pr0-binding-mutation-and-adversarial-scope-test-catalogue-batch278.md).
- Defines 80 adversarial mutations across module/function shadowing, duplicate bindings, lambda closure capture, shared registration loops, subject-ID propagation, registry constructors, test-helper forwarding, regression templates and decorators/scope bindings.
- Adds BND001–BND020 binding findings and deterministic fixture requirements.
- Separates source locator identity, semantic record identity and proof receipt identity; formatting-only changes preserve semantic records but change source locators/report digest.
- No parser, tests, fixtures, CI, dependencies, source, API, database, migration, merge or deployment changes.
- **Next:** Batch 279 — PR0 source-to-report proof graph, dependency ordering and incremental revalidation.


## Batch 279 — PR0 Source-to-Report Proof Graph and Incremental Revalidation

- **Document:** [284 — PR0 Source-to-Report Proof Graph, Dependency Ordering and Incremental Revalidation](284-pr0-source-to-report-proof-graph-and-incremental-revalidation-batch279.md).
- Defines typed graph nodes/edges from commit/tree/blob through AST, scopes, bindings, candidates, records, relationships, invariants, findings, report digest and execution receipt.
- Establishes topological resolution order and cycle detection for aliases, inheritance, helpers and proof dependencies.
- Defines source/config-specific invalidation sets for all 25 engines, central registries, router, validator, API and tests.
- Recommends full scans for initial PR0; incremental cache is deferred until clean/full equivalence is proven.
- Adds GRF001–GRF010 graph/invalidation findings.
- No parser, tests, fixtures, cache, CI, dependencies, source, API, database, migration, merge or deployment changes.
- **Next:** Batch 280 — PR0 error recovery, partial reports and failure-atomic artifact publication.


## Batch 280 — PR0 Error Recovery and Failure-Atomic Artifact Publication

- **Document:** [285 — PR0 Error Recovery, Partial Reports and Failure-Atomic Artifact Publication](285-pr0-error-recovery-partial-reports-and-failure-atomic-publication-batch280.md).
- Defines fatal vs recoverable source/extractor errors, per-file worker isolation and bounded recovery.
- Establishes COMPLETE/PARTIAL/FAILED report states and blocking CI outcomes; partial/failed diagnostics are never labelled as publishable CCMs.
- Defines single-archive atomic publication, hash verification, unique run/attempt artifact names, stale-artifact prevention, cancellation and retry rules.
- Adds recovery scenarios for syntax errors, worker crashes/timeouts, schema/JCS failures and upload failures.
- No parser, tests, fixtures, artifact, workflow, dependencies, source, API, database, migration, merge or deployment changes.
- **Next:** Batch 281 — PR0 CI workflow integration, permissions, action pinning and artifact retention design.


## Batch 281 — PR0 CI Workflow Security and Artifact Retention

- **Document:** [286 — PR0 CI Workflow Integration, Permissions, Action Pinning and Artifact Retention Design](286-pr0-ci-workflow-permissions-action-pinning-and-artifact-retention-batch281.md).
- Verified current core workflow run ID 51945077672/workflow ID 449945844 and resolved historical action commits for checkout/setup-python; logs emit Node 20 deprecation warnings.
- Exact current workflow YAML path remains UNVERIFIED because available GitHub connector actions expose run/job/logs but not workflow listing/tree enumeration; no guessed path or edit.
- Proposes separate PR0 workflow, pull_request only, contents:read, no secrets/write/OIDC, full-SHA action pins, CPython 3.12.16, audit-only hashed wheels, 30-day artifact retention and explicit required check.
- Records GitHub-hosted runner network egress is not disabled by workflow permissions; hard no-egress requires additional enforcement.
- No workflow, branch protection, dependency, parser, source, API, database, migration, merge or deployment changes.
- **Next:** Batch 282 — PR0 required-check semantics, merge gate and CI evidence provenance.


## Batch 282 — PR0 Required-Check Semantics and CI Evidence Provenance

- **Document:** [287 — PR0 Required-Check Semantics, Merge Gate and CI Evidence Provenance](287-pr0-required-check-semantics-merge-gate-and-ci-provenance-batch282.md).
- Establishes the exact required-check success contract: COMPLETE report, all source/candidate/invariant gates, schema/semantic/JCS pass and verified artifact upload.
- Incorporates GitHub status behavior: skipped jobs report Success; skipped/neutral can satisfy dependencies; merge queues need merge_group; avoids conditional jobs and path filters.
- Defines one stable non-skippable gate job, native Actions check provenance and no duplicate manual check runs.
- Separates in-archive execution receipt from post-upload artifact ID/archive digest metadata to avoid circular digests.
- Records merge queue, expected App source, current required checks and workflow path remain unverified.
- No workflow, branch protection, source, tests, dependencies, merge or deployment changes.
- **Next:** Batch 283 — PR0 merge queue, branch protection and required-check configuration audit.


## Batch 283 — PR0 Branch Protection, Merge Queue and Required-Check Audit

- **Document:** [288 — PR0 Merge Queue, Branch Protection and Required-Check Configuration Audit](288-pr0-branch-protection-merge-queue-and-required-check-audit-batch283.md).
- Re-queried current workflow run jobs: migration-validation, web-build and unit-tests succeeded; topic-benchmark was skipped.
- Confirms job names/outcomes but not required-check configuration.
- Classic branch protection, rulesets, merge queue, expected GitHub App source and required contexts remain UNKNOWN because available GitHub connector actions do not expose those settings.
- Defines future safe branch-protection baseline and exact owner-approved activation sequence; no settings changed.
- No workflow, source, test, dependency, merge or deployment changes.
- **Next:** Batch 284 — PR0 CI run evidence reconciliation, test-count discrepancy and artifact gap.


## Batch 284 — PR0 CI Test Count Reconciliation and Artifact Gap

- **Document:** [289 — PR0 CI Run Evidence Reconciliation, Test Count Discrepancy and Artifact Gap](289-pr0-ci-run-test-count-reconciliation-and-artifact-gap-batch284.md).
- Re-fetched unit-test job logs and steps: python -m unittest discover -s tests -v, CPython 3.12.16, 655 tests in 4.314s, final OK.
- Resolved 655-vs-654 discrepancy: 654 complete verbose records plus one test record split across two lines by an ONNX Runtime warning; 655 fully qualified unique test identities, no duplicates, failures or skips.
- Reconfirmed workflow jobs: migration-validation, web-build and unit-tests succeeded; topic-benchmark skipped.
- Reconfirmed no workflow artifacts were attached: no JUnit/JSON, CCM, dependency receipt or benchmark artifact.
- No tests rerun; no workflow, source, dependency, branch protection, merge or deployment changes.
- **Next:** Batch 285 — PR0 machine-readable test evidence receipt and test-result reconciliation schema.


## Batch 285 — PR0 Machine-Readable Test Evidence Receipt and Result Schema

- **Document:** [290 — PR0 Machine-Readable Test Evidence Receipt and Test-Result Reconciliation Schema](290-pr0-machine-readable-test-evidence-receipt-and-result-schema-batch285.md).
- Recommends canonical strict JSON evidence generated from CPython unittest TestResult callbacks; JUnit XML is optional derivative only.
- Separates discovered/started/body-executed, pass/fail/error/skip/expected-failure/unexpected-success and subtest counts.
- Defines unique fully qualified test IDs, loader-error handling, duplicate detection, stable test-result digest and volatile execution receipt digest.
- Records the historical 655/654 ONNX interleaving as a regression fixture and keeps application tests separate from PR0 parser conformance tests.
- No test runner, schema, dependency, workflow, source, API, database, migration, merge or deployment changes.
- **Next:** Batch 286 — PR0 historical CI evidence bundle reconstruction and provenance completeness matrix.


## Batch 286 — PR0 Historical CI Evidence Provenance Completeness Matrix

- **Document:** [291 — PR0 Historical CI Evidence Bundle Reconstruction and Provenance Completeness Matrix](291-pr0-historical-ci-evidence-provenance-completeness-matrix-batch286.md).
- Re-fetched job steps/logs for migration-validation, web-build and unit-tests, plus run metadata and artifact list.
- Captures PostgreSQL 16.11.1 migration validation, Node 24.11.1/npm 11.6.2 voice/E2E/build, and Python 3.12.16/Git 2.56.1/Ubuntu 26.04 unit tests.
- Records existing checkout persist-credentials=true, action tags/resolved SHAs, read-only token permissions and science-core dependency installation; PR0 should use a separate minimal no-credential path.
- Separates DIRECT, RECONSTRUCTED, MISSING, UNKNOWN and NOT_APPLICABLE fields; no historical artifact was fabricated.
- Confirms no artifacts attached, no benchmark result, and workflow YAML path/run attempt/tree SHA remain unavailable.
- No tests rerun, no dependencies installed, no workflow/source/branch protection/merge/deployment changes.
- **Next:** Batch 287 — PR0 audit-only dependency lock, wheel provenance and minimal SBOM.


## Batch 287 — PR0 Audit-Only Dependency Lock, Wheel Provenance and Minimal SBOM

- **Document:** [292 — PR0 Audit-Only Dependency Lock, Wheel Provenance and Minimal SBOM](292-pr0-audit-only-dependency-lock-wheel-provenance-and-minimal-sbom-batch287.md).
- Current package research recommends jcs 0.3.0 (PyPI Trusted Publishing provenance, wheel SHA-256 recorded) and jsonschema 4.26.0 (Draft 2020-12, stable; four required transitive dependencies).
- Compares rfc8785 0.1.4 (older, beta, no provenance) and cyclonedx-bom/pip-audit (larger separate tooling dependency sets).
- Defines audit-only standard-library parser + JCS/schema validation boundary, hash-locked wheel-only offline install and minimal CycloneDX 1.6 generation/validation without adding a large SBOM generator to the parser environment.
- Restricts JCS numbers to safe IEEE-754 integer range; IDs use strings; rejects duplicate keys and non-finite numbers.
- Exact transitive versions/hashes remain unselected pending resolver/lock review; no packages installed and no lockfile changed.
- No parser, tests, CI, production dependencies, source, API, database, migration, merge or deployment changes.
- **Next:** Batch 288 — PR0 JCS canonicalization edge cases, RFC 8785 golden vectors and cross-language parity.


## Batch 288 — PR0 JCS Canonicalization Edge Cases and Cross-Language Parity

- **Document:** [293 — PR0 JCS Canonicalization Edge Cases, RFC 8785 Golden Vectors and Cross-Language Parity](293-pr0-jcs-canonicalization-edge-cases-and-cross-language-parity-batch288.md).
- Specifies I-JSON admission, duplicate-key rejection, lone-surrogate rejection, no Unicode normalization, UTF-16 code-unit property ordering, ECMAScript number serialization, UTF-8 bytes and no whitespace.
- Requires full RFC 8785 Appendix B number vectors, Section 3.2.3 Unicode property order vectors and cross-language Python jcs 0.3.0 vs RFC Appendix A ECMAScript reference.
- Separates JCS-valid numbers from MindLoom safe-integer domain; large IDs remain strings.
- Defines JCS001–JCS015 failure codes and domain-separated digest protocols.
- No package installed, tests, parser, source, dependencies, CI, API, database, migration, merge or deployment changes.
- **Next:** Batch 289 — PR0 strict JSON parsing, duplicate-key detection and I-JSON admission boundary.


## Batch 289 — PR0 Strict JSON Parsing and I-JSON Admission Boundary

- **Document:** [294 — PR0 Strict JSON Parsing, Duplicate-Key Detection and I-JSON Admission Boundary](294-pr0-strict-json-parsing-duplicate-key-and-ijson-admission-batch289.md).
- Defines strict UTF-8/BOM/depth/byte limits before JSON decode, recursive duplicate-key detection through object_pairs_hook, parse_int/parse_float/parse_constant policies and strict control-character handling.
- Rejects NaN/Infinity, unsafe report integers, lone surrogates, non-string keys, custom Python types and remote schema retrieval.
- Defines worker stdout as one bounded strict JSON envelope; pickle and default JSON fallback are prohibited.
- Provisional resource caps remain unmeasured and must be validated against actual report size.
- No parser, schema, tests, packages, workflow, source, API, database, migration, merge or deployment changes.
- **Next:** Batch 290 — PR0 JSON Schema contract architecture, structural vs semantic validation and local reference registry.


## Batch 290 — PR0 JSON Schema Contract Architecture and Semantic Validation

- **Document:** [295 — PR0 JSON Schema Contract Architecture, Structural vs Semantic Validation and Local Reference Registry](295-pr0-json-schema-contract-architecture-and-semantic-validation-batch290.md).
- Defines separate report/diagnostic/worker/receipt/test/SBOM schema modules, Draft 2020-12 immutable IDs and schema manifest hashes.
- Specifies local-only referencing.Registry, no remote $ref retrieval, check_schema meta-validation and no deprecated RefResolver.
- Separates structural constraints from semantic referential integrity, source spans, graph cycles, counts and status derivation.
- Notes jsonschema format is annotation-only by default; no broad FormatChecker/extras; domain formats require explicit semantic validators.
- Defines deterministic error ordering/caps and COMPLETE/PARTIAL/FAILED variants.
- No schema files, parser, validator code, tests, dependencies, workflow, source, API, database, migration, merge or deployment changes.
- **Next:** Batch 291 — PR0 semantic validator invariants, cross-record referential integrity and status derivation.


## Batch 291 — PR0 Semantic Validator Invariants and Status Derivation

- **Document:** [296 — PR0 Semantic Validator Invariants, Cross-Record Referential Integrity and Status Derivation](296-pr0-semantic-validator-invariants-and-status-derivation-batch291.md).
- Defines S0–S10 semantic validation phases for source, subject/alias, capability/handler, inheritance/shared registration, router, validator, API, test, proof graph, count and digest consistency.
- Reconciles 27 direct + 31 shared + 50 inherited expansions + 3 global tools = 111 raw registration rows; inherited templates (2) remain separate.
- Preserves known router/validator parity: six routed IDs missing validator policy and two validator IDs not explicit router choices.
- Separates source-derived semantic consistency from historical baseline drift; counts are derived, not hard-coded permanently.
- Defines deterministic COMPLETE/PARTIAL/FAILED precedence and SEM001–SEM025 findings.
- No semantic validator, schema, tests, parser, dependencies, source, workflow, API, database, migration, merge or deployment changes.
- **Next:** Batch 292 — PR0 semantic validator adversarial fixtures, mutation testing and false-status prevention.


## Batch 292 — PR0 Semantic Validator Adversarial Fixtures and Status Safety

- **Document:** [297 — PR0 Semantic Validator Adversarial Fixtures, Mutation Testing and False-Status Prevention](297-pr0-semantic-validator-adversarial-fixtures-and-status-safety-batch292.md).
- Defines positive/negative semantic fixtures for SEM001–SEM025, including duplicate identities, dangling references, count drift, graph cycles, source spans and digest corruption.
- Establishes deterministic status derivation; report_status is never trusted from input.
- Defines FAILED > PARTIAL > COMPLETE precedence and false-COMPLETE adversarial cases.
- Requires independent gold review and deterministic semantic error aggregation.
- No validator, schema, tests, fixtures, parser, dependencies, source, workflow, API, database, migration, merge or deployment changes.
- **Next:** Batch 293 — PR0 canonical report field-level contract and record identity schema.


## Batch 293 — PR0 Canonical Report Field-Level Contract and Record Identity Schema

- **Document:** [298 — PR0 Canonical Report Field-Level Contract and Record Identity Schema](298-pr0-canonical-report-field-contract-and-record-identity-schema-batch293.md).
- Defines canonical report top-level fields, source snapshot/files/locators, parser identity, subjects/aliases, capability templates/records, router/validator/API/test references, candidates, proofs, graph, invariants, findings and summary.
- Separates semantic record IDs from source locator, candidate, proof, relationship and finding IDs; proposes domain-separated JCS hashing.
- Defines omission/null policy, derived counters and report digest boundary outside the canonical report to avoid circularity.
- D-03 ID grammar remains a proposal pending owner approval.
- No schema files, parser, IDs, tests, dependencies, workflow, source, API, database, migration, merge or deployment changes.
- **Next:** Batch 294 — PR0 stable ID hashing, canonical report projection and schema evolution compatibility.


## Batch 294 — PR0 Stable ID Hashing, Canonical Projection and Schema Evolution

- **Document:** [299 — PR0 Stable ID Hashing, Canonical Report Projection and Schema Evolution Compatibility](299-pr0-stable-id-hashing-canonical-projection-and-schema-evolution-batch294.md).
- Defines domain-separated JCS/SHA-256 identity payloads for source locators, scopes, bindings, candidates, proofs, graph edges and findings; semantic record IDs remain human-readable domain keys.
- Specifies canonical array ordering vs meaningful order, report projection contents/exclusions and separate report/receipt/SBOM/test-result digest domains.
- Defines strict schema versioning, historical verification and explicit migration without overwriting old reports.
- D-03 capability ID grammar remains pending owner approval.
- No serializer, schema, ID generator, tests, dependencies, workflow, source, API, database, migration, merge or deployment changes.
- **Next:** Batch 295 — PR0 canonical serialization pipeline, deterministic ordering and digest golden-file protocol.


## Batch 295 — PR0 Canonical Serialization and Digest Golden-File Protocol

- **Document:** [300 — PR0 Canonical Serialization Pipeline, Deterministic Ordering and Digest Golden-File Protocol](300-pr0-canonical-serialization-ordering-and-digest-golden-file-protocol-batch295.md).
- Defines a pure build→normalize→order→validate→JCS→digest→read-back pipeline.
- Specifies UTF-16 string comparators and explicit ordered/unordered array policies for all report arrays.
- Defines golden-file structure, full baseline report fixtures, hash-seed/fresh-process determinism and Python/ECMAScript byte comparison.
- Separates source manifest, report, test results, execution receipt and SBOM digest domains; no self-referential artifact hash.
- No serializer, fixtures, tests, schema, package, workflow, source, API, database, migration, merge or deployment changes.
- **Next:** Batch 296 — PR0 report/receipt/artifact integrity chain and post-upload verification protocol.


## Batch 296 — PR0 Report/Receipt/Artifact Integrity and Post-Upload Verification

- **Document:** [301 — PR0 Report/Receipt/Artifact Integrity Chain and Post-Upload Verification Protocol](301-pr0-report-receipt-artifact-integrity-and-post-upload-verification-batch296.md).
- Defines Git source → source manifest → canonical report → execution receipt → artifact manifest/member hashes → GitHub artifact ID/digest → post-upload receipt.
- Uses one immutable artifact, overwrite=false, exact artifact ID download, digest-mismatch=error, raw archive SHA check and member read-back validation.
- Separates in-archive report/receipt/member hashes from external archive digest and post-upload metadata to avoid circularity.
- Defines safe extraction, retention, expiry and tamper failure handling.
- No workflow, artifact, serializer, tests, dependencies, source, API, database, migration, merge or deployment changes.
- **Next:** Batch 297 — PR0 artifact threat model, archive extraction safety and retention/deletion controls.


## Batch 297 — PR0 Artifact Threat Model, Safe Extraction and Retention

- **Document:** [302 — PR0 Artifact Threat Model, Archive Extraction Safety and Retention/Deletion Controls](302-pr0-artifact-threat-model-safe-extraction-and-retention-controls-batch297.md).
- Defines threat actors/trust boundaries, path traversal/ZIP bomb/symlink/duplicate-file/TOCTOU risks and bounded safe extraction.
- Requires exact artifact ID, outer digest, member allowlist, member hashes, strict JSON read-back and no execution/pickle.
- Separates immutable artifact identity, retention/expiry/deletion and integrity hashes from cryptographic provenance.
- Recommends no OIDC/signing/attestation in initial untrusted PR job; separate trust-policy review later.
- No workflow, artifact, storage, source, tests, dependencies, API, database, migration, merge or deployment changes.
- **Next:** Batch 298 — PR0 artifact attestation, OIDC permissions and provenance trust-policy decision.


## Batch 298 — PR0 Artifact Attestation, OIDC and Provenance Trust Policy

- **Document:** [303 — PR0 Artifact Attestation, OIDC Permissions and Provenance Trust-Policy Decision](303-pr0-artifact-attestation-oidc-and-provenance-trust-policy-batch298.md).
- Verified repository is public and owned by a personal user account; GitHub documents artifact attestations are available on public repositories for Free/Pro/Team plans.
- GitHub attestation requires contents:read, id-token:write and attestations:write; the PR parser job must not receive OIDC or attestation permissions.
- GitHub recommends not attesting frequent automated test builds; decision is NO attestation for each PR, OPTIONAL separate protected-main baseline attestation after approval.
- Defines exact signer workflow/ref/event/commit/subject digest trust policy and verification.
- No OIDC permission, signing, attestation, workflow, source, merge or deployment changes.
- **Next:** Batch 299 — PR0 architecture research closure, unresolved decisions and owner approval readiness.


## Batch 299 — PR0 Architecture Research Closure and Owner Approval Readiness

- **Document:** [304 — PR0 Architecture Research Closure, Unresolved Decisions and Owner Approval Readiness](304-pr0-architecture-research-closure-unresolved-decisions-and-owner-approval-readiness-batch299.md).
- Consolidates PR0 research across source inventory, 25 engines, 58 capabilities/111 registration rows, routing/API/validator/test parity, parser safety, EX01–EX18, CD001–CD048, binding proofs/adversarial cases, proof graph, recovery/publication, canonical serialization, artifact integrity and attestation trust policy.
- Marks the tranche **DRAFT CLOSED FOR REVIEW**, not architecture-frozen or implementation-ready. D-01–D-14 remain PENDING; current main/source manifest and exact CI workflow path must be reverified before any implementation.
- Defines ten minimum authorization-packet requirements and preserves separate approvals for parser implementation, CI, merge and deployment.
- No parser, schema, tests, fixtures, CI, OIDC, attestation, dependencies, source, API, database, migration, merge or deployment changes.
- **Next:** owner review of the canonical D-01–D-14 decision register. No automatic implementation transition.


## Batch 300 — PR0 Owner Decision Impact Brief D-01–D-14

- **Document:** [305 — PR0 Owner Decision Impact Brief: D-01–D-14 Dependencies, Trade-offs and Evidence Gaps](305-pr0-owner-decision-impact-brief-d01-d14-batch300.md).
- Expands the canonical 14 pending decisions into plain-language questions, recorded defaults, supporting evidence, trade-offs, dependencies and implementation blockers.
- Defines a logical review order while preserving independent approval of each decision; D-14 remains a governance boundary throughout.
- Does not change the canonical owner register or record any approval. D-01–D-14 remain PENDING; architecture freeze and PR0 implementation remain unauthorized.
- No parser, schemas, tests, fixtures, CI, OIDC, attestation, dependencies, source, API, database, migration, merge or deployment changes.
- **Next:** owner review of Document 238 or identification of a specific remaining research gap; no automatic implementation transition.


## Batch 301 — D-03 Canonical Capability ID Grammar Conflict Audit

- **Document:** [306 — D-03 Canonical Capability ID Grammar Conflict Audit and Resolution Gate](306-d03-canonical-capability-id-grammar-conflict-audit-batch301.md).
- Identifies a material mismatch: Documents 238/266/305 recommend subject:<subject_id>:<capability_id> and shared:shared:<capability_id>, while Document 226's concrete CapabilityRef examples use <subject_id>:<capability_id> and shared:<capability_id>.
- Explains cross-layer impact on registry keys, router/validator, API, persistence, TypeScript, parser identity and digest vectors.
- Presents options A/B/C for owner consideration without selecting or changing D-03. D-03 and all other decisions remain PENDING.
- No canonical IDs, schema, code, tests, dependencies, API, database, merge or deployment changes.
- **Next:** Batch 302 — D-01 canonical capability contract source audit: CapabilitySpec and Pydantic model coverage.


## Batch 301 — PR0 Workflow Dependency Lock, Action SHA Pinning and Runner Reproducibility

- **Document:** [306 — PR0 Workflow Dependency Lock, Action SHA Pinning and Runner Reproducibility Audit](306-pr0-workflow-dependency-lock-action-sha-and-runner-reproducibility-audit-batch301.md).
- Re-fetched historical job logs and verified checkout@v4 → 11d5960a..., setup-python@v5 → a26af69b..., setup-node@v4 → 49933ea5....
- Exact workflow YAML path/content remains unavailable through current connector actions; no path is guessed.
- Checked .github/workflows/actions.lock on main; exact path is NOT_FOUND.
- Reviews GitHub's generated actions.lock/gh actions-lock model for direct/transitive action dependency locking, with limits around reusable workflows and runner images.
- Requires full SHA pins or reviewed generated lock, Node24-compatible exact action commits, persist-credentials=false and minimal permissions for future PR0.
- No workflow, action lock, source, tests, dependencies, branch protection, merge or deployment changes.
- **Next:** Batch 302 — PR0 implementation preflight evidence packet and final technical blocker matrix.


## Batch 302 — D-01 CapabilitySpec and Pydantic Model Coverage Audit

- **Document:** [307 — D-01 Canonical Capability Contract Source Audit: CapabilitySpec and Pydantic Model Coverage](307-d01-capabilityspec-and-pydantic-model-coverage-audit-batch302.md).
- Reverified main HEAD 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443 and statically inspected the 25 subject engine module files.
- CapabilitySpec currently has five fields and no input/output model references. The 25 subject modules contain zero capability-specific Pydantic model declarations; 27 direct CapabilitySpec calls were counted. Four API Pydantic models are transport models, not capability contracts.
- capability_catalog emits field_types=not_declared/output_schema.type=not_declared and is runtime-backed (constructs subject engines/shared registry); it is not a static PR0 parser.
- Pydantic is declared as pydantic>=2.9.0, but no exact lock is established in requirements.txt.
- D-01 remains PENDING; no models, schemas, tests, dependencies, source, CI, API, database, merge or deployment changes.
- **Next:** Batch 303 — D-02 retrieval identity audit: domain_query and knowledge_search behavioral equivalence.


## Batch 303 — D-02 Retrieval Identity Audit

- **Document:** [308 — D-02 Retrieval Identity Audit: domain_query and knowledge_search Behavioral Equivalence](308-d02-retrieval-identity-domain-query-knowledge-search-audit-batch303.md).
- Source audit confirms both declarations use the same _search_knowledge handler, identical query field and version; handler does not receive the capability ID.
- Finds 25 domain_query entries versus 22 explicit knowledge_search entries in QuestionRouter (missing from mathematics, physics and chemistry); output validator allowlist includes domain_query but omits knowledge_search.
- The only inspected knowledge_search test is direct ICTEngine.execute; no integrated router→planner→orchestrator→validator equivalence test was found in the reviewed files.
- D-02 remains PENDING; recommends one canonical retrieval identity with compatibility alias only if approved. No ID, router, validator, API, tests, source, merge or deployment changes.
- **Next:** Batch 304 — D-04 Subject Registry and alias normalization audit: canonical IDs, collisions and API/router drift.


## Batch 304 — D-04 Subject Registry and Alias Normalization Audit

- **Document:** [309 — D-04 Subject Registry and Alias Normalization Audit: Canonical IDs, Collisions and API/Router Drift](309-d04-subject-registry-alias-normalization-and-api-router-drift-batch304.md).
- Reconciles 25 canonical engine IDs and 19 GlobalCore aliases against QuestionRouter's 28 allowed values, LessonRequest's 27-value regex, persistence's 25-ID allowlist and library_health.
- Finds only math alias accepted by QuestionRouter, no aliases accepted by LessonRequest, and an unreachable geo normalization branch because geo is rejected before mapping.
- Finds only one alias test (math) in inspected tests; no full 25-subject/19-alias parity test.
- D-04 remains PENDING; no registry, alias, API, persistence, tests, source, merge or deployment changes.
- **Next:** Batch 305 — D-05 schema dialect and validation compatibility audit: Pydantic v2, JSON Schema 2020-12 and OpenAPI 3.1.2.


## Batch 305 — D-05 Schema Dialect and Validation Compatibility Audit

- **Document:** [310 — D-05 Schema Dialect and Validation Compatibility Audit: Pydantic v2, JSON Schema 2020-12 and OpenAPI 3.1.2](310-d05-schema-dialect-pydantic-openapi-compatibility-audit-batch305.md).
- Rechecks Python 3.12, unpinned FastAPI/Pydantic lower bounds and FastAPI app creation with no OpenAPI version override.
- Official FastAPI default OpenAPI output is 3.1.0, while D-05 currently recommends 3.1.2; changing only the version string is not a conformance proof.
- Specifies Draft 2020-12 standalone schema validation, format annotation/assertion distinction, Pydantic input/output schema modes and strict JSON-vs-Python behavior.
- D-05 remains PENDING; no dependencies, schemas, models, tests, CI, API or source changes.
- **Next:** Batch 306 — D-06 canonical digest audit: RFC 8785 JCS, Python json.dumps and cross-language numeric semantics.


## Batch 306 — D-06 Canonical Digest Audit: RFC 8785 JCS and Cross-Language Semantics

- **Document:** [311 — D-06 Canonical Digest Audit: RFC 8785 JCS, Python json.dumps and Cross-Language Numeric Semantics](311-d06-canonical-digest-rfc8785-jcs-and-cross-language-semantics-batch306.md).
- Confirms capability_catalog uses sorted compact Python json.dumps, not RFC 8785 JCS; records Unicode escaping, UTF-16 key ordering, number serialization, NaN/Infinity, duplicate-key ingress and array-order distinctions.
- Separates catalog declaration fingerprint from source/schema/policy/report/receipt/artifact digests and proposes domain-separated SHA-256 projections.
- D-06 remains PENDING; no serializer, package, schema, tests, dependencies, source, CI, API, merge or deployment changes.
- **Next:** Batch 307 — D-07 raw JSON ingress audit: duplicate keys, body limits, non-finite numbers and parse-before-validation risks.


## Batch 307 — D-07 Raw JSON Ingress Audit

- **Document:** [312 — D-07 Raw JSON Ingress Audit: Duplicate Keys, Body Limits, Non-Finite Numbers and Parse-Before-Validation Risks](312-d07-raw-json-ingress-duplicate-keys-body-limits-and-parse-order-audit-batch307.md).
- Finds no application-level raw request byte cap, duplicate-key rejection, non-finite token rejection or custom JSON parser in the inspected API module; Pydantic field limits apply after body parsing.
- Endpoint rate limiting occurs after FastAPI has parsed/validated request models. Upstream Render/Vercel/proxy limits remain unknown.
- Defines a one-parser strict ingress design, bounded chunk counting/decompression/depth/node limits and adversarial request cases.
- Preserves guest lesson access, authenticated-user rate limiting, invalid-token rejection, and voice/assessment policies.
- D-07 remains PENDING; no middleware, decoder, tests, dependency, API, source, CI, merge or deployment changes.
- **Next:** Batch 308 — D-08 explicit subject selection and capability routing audit: subject ownership, grounding and retrieval fallback.


## Batch 308 — D-08 Explicit Subject Selection and Capability Routing Audit

- **Document:** [313 — D-08 Explicit Subject Selection and Capability Routing Audit: Subject Ownership, Grounding and Retrieval Fallback](313-d08-explicit-subject-selection-and-capability-routing-audit-batch308.md).
- Confirms router payload grounding, planner catalog membership and orchestrator plan binding block unregistered/cross-subject capability execution in the reviewed flow.
- Finds explicit dedicated-subject API selection unconditionally overwrites any valid same-subject grounded capability with domain_query, matching the less-preferred always-retrieval alternative rather than the D-08 recommended default.
- Inspected tests cover router grounding and plan integrity but not the explicit-subject API override matrix.
- D-08 remains PENDING; no route/planner/orchestrator/API/test/source/persistence changes.
- **Next:** Batch 309 — D-09 capability routing disposition audit: LLM-selectable, structured-input-only, internal and blocked states.


## Batch 309 — D-09 Capability Routing Disposition and Policy Enforcement Audit

- **Document:** [314 — D-09 Capability Routing Disposition Audit: LLM-Selectable, Structured-Input-Only, Internal and Blocked States](314-d09-capability-routing-disposition-and-policy-enforcement-audit-batch309.md).
- Reconciles the 58-row register (8 LS, 45 SIO, 5 BLOCKED) with current router, catalog, planner and validator source.
- Finds chemical_equilibrium is BLOCKED but remains LLM-selectable in QuestionRouter and allowlisted by EngineOutputValidator; planner checks declaration membership only, not disposition.
- Finds 16 SIO capability IDs exposed through free-text model extraction without typed capability schemas; 3 LS rows are not router-exposed and 3 route-visible LS rows lack validator allowlist entries.
- Inherited domain_query/knowledge_search and 3 global shared tools lack explicit disposition in the 58-row register.
- D-09 remains PENDING; no policy, allowlist, schema, tests, planner, validator, source, API, merge or deployment changes.
- **Next:** Batch 310 — D-10 validator policy source audit: structural validation, semantic checks and pre-execution authorization boundary.


## Batch 310 — D-10 Validator Policy Source Audit

- **Document:** [315 — D-10 Validator Policy Source Audit: Structural Validation, Semantic Checks and Pre-Execution Authorization Boundary](315-d10-validator-structural-semantic-and-authorization-boundary-audit-batch310.md).
- Audits all 19 allowlist entries and seven deterministic formula branches; only five of seven recomputation branches have direct tests in the inspected validator test file.
- Finds safe_arithmetic validation reuses the same SafeMathExecutor, symbolic_math only checks a verification string, and generic outputs receive bounded structure checks rather than capability schemas.
- needs_review remains display_allowed=true; validation runs after handler execution and cannot enforce BLOCKED disposition or runtime admission.
- Finds 40 of 58 subject-specific rows absent from the validator allowlist and no aggregate output byte/node cap.
- D-10 remains PENDING; no validator, policy, schema, tests, planner, source, API, merge or deployment changes.
- **Next:** Batch 311 — D-11 runtime admission and resource budget audit: dependency readiness, concurrency, timeouts and cancellation.


## Batch 311 — D-11 Runtime Admission and Resource Budget Audit

- **Document:** [316 — D-11 Runtime Admission and Resource Budget Audit: Dependency Readiness, Concurrency, Timeouts and Cancellation](316-d11-runtime-admission-resource-budget-and-worker-audit-batch311.md).
- Confirms lazy loading but no per-capability timeout, CPU/memory budget, concurrency admission or cancellation in DemandDrivenSubjectEngine, EngineRegistry or ExecutionOrchestrator.
- library_readiness uses find_spec only and marks worker locations declared_only_unverified; Render manifest contains one free web service and no separate Python worker.
- API rate limits control request frequency, not in-flight execution concurrency. Voice BackgroundTasks run in the web process, not a durable worker.
- D-11 remains PENDING; no worker, queue, timeout, resource budget, dependency, code, tests, API or infrastructure changes.
- **Next:** Batch 312 — D-12 pilot capability selection audit: Physics linear_kinematics and ICT base_conversion.


## Batch 312 — D-12 Pilot Capability Selection and Evidence Audit

- **Document:** [317 — D-12 Pilot Capability Selection Audit: Physics linear_kinematics and ICT base_conversion](317-d12-pilot-capability-selection-and-evidence-audit-batch312.md).
- Confirms Physics linear_kinematics is SIO but currently exposed via free-text router; pilot must use typed structured input unless D-09 changes.
- Confirms ICT base_conversion accepts up to 4,096 digits and returns arbitrary-precision decimal as JSON integer, creating JavaScript/JCS exactness risk; requires safe-range or string representation decision.
- Existing tests assert execution and selected validator vectors, but no independent external oracle, cross-language BigInt tests or measured resource budgets exist.
- Pair remains suitable for report-only evidence pilot only; D-12 remains PENDING and pilot activation is not authorized.
- No schemas, tests, oracle dependencies, code, route, API, source, merge or deployment changes.
- **Next:** Batch 313 — D-13 rollout sequence audit: report-only, shadow schema, shadow routing, canary and rollback gates.


## Batch 313 — D-13 Rollout Sequence, CI Trust and Rollback Audit

- **Document:** [318 — D-13 Rollout Sequence Audit: Report-Only, Shadow Schema, Shadow Routing, Canary and Rollback Gates](318-d13-staged-rollout-ci-trust-and-rollback-audit-batch313.md).
- Reviews both existing GitHub Actions workflows; neither deploys, and both use read-only permissions. engine-dependency-audit uses Python 3.13 while app runtime/main tests use Python 3.12.
- Finds live Groq benchmark secret use in workflow_dispatch without an explicit main-ref/protected-environment guard; no OIDC permission declared.
- Rulesets endpoint returned empty list; branch protection API was inaccessible (403), so required-check enforcement remains unverified. Render/Vercel auto-deploy settings are external and unverified.
- Defines six staged rollout gates and zero-tolerance rollback triggers; passing report does not authorize live routing, merge or deployment.
- D-13 remains PENDING; no workflow, branch, secret, OIDC, route, source, merge or deployment changes.
- **Next:** Batch 314 — D-14 approval boundary audit: architecture freeze, implementation, merge and deployment as separate authorizations.


## Batch 314 — D-14 Approval Boundary Audit

- **Document:** [319 — D-14 Approval Boundary Audit: Architecture Freeze, Implementation, Merge and Deployment as Separate Authorizations](319-d14-approval-boundary-architecture-implementation-merge-deployment-audit-batch314.md).
- Defines non-transitive approvals for research, architecture freeze, implementation, CI/security, PR creation, merge, deployment, database migration and secrets/OIDC.
- Main branch API reports protected=false and repository rulesets endpoint is empty; branch protection details endpoint returned 403. Render/Vercel auto-deploy settings remain external and unverified.
- Binds every approval to exact commit, PR, path allowlist, target environment, permitted operations and rollback.
- Explicitly records that current allow/next permission covers docs-only research, not source, CI, merge or deployment.
- D-14 remains PENDING; no branch settings, secrets, OIDC, code, tests, merge or deployment changes.
- **Next:** Batch 315 — PR0 research-to-implementation handoff checklist: source refresh, owner decisions, scope freeze and safe first commit.


## Batch 315 — PR0 Research-to-Implementation Handoff Checklist

- **Document:** [320 — PR0 Research-to-Implementation Handoff Checklist: Source Refresh, Owner Decisions, Scope Freeze and Safe First Commit](320-pr0-research-to-implementation-handoff-checklist-batch315.md).
- Defines the minimum static-only first implementation slice, preflight source refresh, D-01–D-14 decision reconciliation, G0–G9 gates and hard-stop conditions.
- Proposes isolated scripts/pr0_inventory paths as a draft only; first commit excludes runtime routing, API, DB, dependencies, CI workflow, OIDC, merge and deployment unless separately authorized.
- D-01–D-14 remain PENDING; PR0 implementation remains NOT AUTHORIZED.
- No parser, tests, schema, workflow, source, dependency, branch, merge or deployment changes.
- **Next:** Batch 316 — PR0 source manifest refresh and critical-file coverage audit.


## Batch 316 — PR0 Source Manifest Refresh and Critical-File Coverage Audit

- **Document:** [321 — PR0 Source Manifest Refresh and Critical-File Coverage Audit](321-pr0-source-manifest-refresh-and-critical-file-coverage-audit-batch316.md).
- Reverified main HEAD 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443 and tree 60c7a46e0a10fffacf5b85f347ea25ff51f5c875.
- Re-fetched all 41 historical critical files: 25 subject modules, 7 shared/global/router/validator/API files and 9 core tests; all 41/41 blob SHAs match Batch 263 records.
- Added 20 supplementary current-SHA records for catalog/planner/orchestrator/readiness/base engine, API rate limiter, 8 additional tests, requirements/Python/Render config, 2 workflows and existing runtime audit script.
- Expanded minimum candidate source scope to at least 61 files; frontend, migrations/RPCs, further API/tests and deployment config still need review.
- No parser, tests, schemas, workflows, dependencies, source, DB, merge or deployment changes.
- **Next:** Batch 317 — PR0 frontend, migration and deployment scope audit: closing remaining 61-file manifest gaps.


## Batch 317 — PR0 Frontend, Migration and Deployment Scope Audit

- **Document:** [322 — PR0 Frontend, Migration and Deployment Scope Audit: Closing the Remaining 61-File Manifest Gaps](322-pr0-frontend-migration-and-deployment-scope-audit-batch317.md).
- Inspected and SHA-bound the Next.js workspace, root layout/styles, audio timeline/test, Supabase browser client, package/config, Vercel/Render manifests, environment example, CI workflows, FastAPI API and GlobalCore.
- Confirmed the UI picker exposes 14/25 canonical engine subjects; 11 canonical engines are absent from the picker. FastAPI separately accepts 25 canonical subjects plus general/science; GlobalCore defines general/science as global-AI subjects.
- Mapped seven browser API calls to FastAPI routes; identified eight Supabase table references and two RPC names.
- Inspected the voice-job ownership migration and CI's synthetic-baseline validation. The full Supabase schema, RLS/grants and RPC SQL definitions remain unresolved.
- No conventional npm/yarn/pnpm/bun lockfile found among six probed root names; full-tree confirmation is still pending.
- Full recursive repository tree remains unavailable through the connector path used; source manifest remains PARTIAL and no absence claims are made for unenumerated directories.
- No source, tests, package, migrations, CI, deployment, merge or runtime changes.
- **Next:** Batch 318 — PR0 full Git-tree enumeration strategy and database contract closure matrix.


## Batch 318 — PR0 Full Git-Tree Enumeration Strategy and Database Contract Closure Matrix

- **Document:** [323 — PR0 Full Git-Tree Enumeration Strategy and Database Contract Closure Matrix](323-pr0-git-tree-enumeration-and-database-contract-closure-matrix-batch318.md).
- Defines exact pinned-commit Git Trees enumeration, recursive truncation handling, subtree traversal, mode/type/blob verification and source-set digest rules.
- Confirms the current GitHub connector lacks a tree/directory listing action; recursive tree acquisition remains NOT EXECUTED and the source manifest remains PARTIAL.
- Separates checked-in migrations, remote migration history, actual live schema, grants/RLS, RPC function security and behavior/concurrency proof.
- Builds an eight-table and two-RPC closure matrix; highlights service-role RLS bypass, required per-call authorization, atomic rate limiting and atomic one-time assessment submission.
- Defines safe future Supabase evidence collection; no remote database access or migration/SQL operation performed.
- No source, tests, dependencies, database, migration, workflow, merge or deployment changes.
- **Next:** Batch 319 — PR0 database threat model, RLS policy matrix and RPC transactional invariant review.


## Batch 319 — PR0 Database Threat Model, RLS Policy Matrix and RPC Transactional Invariants

- **Document:** [324 — PR0 Database Threat Model, RLS Policy Matrix and RPC Transactional Invariant Review](324-pr0-database-threat-model-rls-policy-and-rpc-transactional-invariants-batch319.md).
- Defines guest, anon, authenticated student, admin, API server, background worker and service-role trust boundaries.
- Adds THR001–THR020 covering IDOR, forged ownership, guest escalation, RPC exposure, assessment replay, rate-limit races, service-key misuse, voice-job takeover and schema drift.
- Defines target CRUD/RLS/grants matrix for all eight known tables; current live policy state remains unverified.
- Specifies atomic assessment submission, rate-limit counter and voice-job state/ownership invariants; highlights that application pre-read checks alone cannot prevent concurrent duplicate submissions.
- Requires explicit function owner/security mode/search_path/EXECUTE ACL review for service-role RPCs and trusted admin metadata provisioning.
- No database access, SQL, migration, tests, source, workflow, merge or deployment changes.
- **Next:** Batch 320 — PR0 database evidence acquisition plan, read-only catalog queries and synthetic security test design.


## Batch 320 — PR0 Database Evidence Acquisition and Synthetic Security Test Plan

- **Document:** [325 — PR0 Database Evidence Acquisition Plan, Read-Only Catalog Queries and Synthetic Security Test Design](325-pr0-database-readonly-catalog-query-and-synthetic-security-test-plan-batch320.md).
- Defines a least-privilege read-only database boundary and 15 PostgreSQL catalog query templates covering database identity, relations, columns, constraints, indexes, RLS policies, grants, functions, RPC ACLs, triggers, extensions, roles, default privileges and migration history.
- Requires effective privilege checks in addition to grant listings; notes that role_table_grants omits PUBLIC-derived grants.
- Defines evidence redaction/receipts and synthetic two-user, guest, admin and service-role tests.
- Specifies concurrent transaction schedules for assessment replay, atomic rate limiting and voice-job lifecycle.
- Recommends pgTAP plus app-level tests; no live DB connection, SQL, Supabase CLI, migration, test, source or CI operation was performed.
- **Next:** Batch 321 — PR0 source manifest closure decision, database evidence blockers and safe handoff criteria.


## Batch 321 — PR0 Source Manifest Closure Decision and Safe Handoff Gates

- **Document:** [326 — PR0 Source Manifest Closure Decision, Database Evidence Blockers and Safe Handoff Criteria](326-pr0-source-manifest-closure-decision-and-safe-handoff-gates-batch321.md).
- Separates Git source manifest, frontend/API contract, checked-in migrations, remote migration history, live schema, RLS/grants, RPC behavior, deployment and owner approval evidence.
- Defines COMPLETE/PARTIAL/FAILED criteria for source manifest and database evidence independently.
- Consolidates G0–G13 gates: pinned tree, path classification, blob integrity, migration inventory, remote schema, RLS/ACL, RPC, transaction safety, frontend parity, lockfile, CI/deployment, owner decisions and implementation authorization.
- Confirms source manifest remains PARTIAL, database assurance UNVERIFIED and PR0 implementation NO-GO.
- Preserves the verified 41-file historical set and 20 supplementary files without incorrectly adding overlapping Batch 317 paths.
- No source, tests, dependencies, database, migrations, workflows, merge or deployment changes.
- **Next:** Batch 322 — PR0 source manifest handoff packet and owner decision dependency map.


## Batch 322 — PR0 Source Manifest Handoff Packet and Owner Decision Dependency Map

- **Document:** [327 — PR0 Source Manifest Handoff Packet and Owner Decision Dependency Map](327-pr0-source-manifest-handoff-and-owner-decision-dependency-map-batch322.md).
- Consolidates current source, frontend, migration, database, RLS/RPC, CI and deployment evidence for owner review.
- Maps D-01–D-14 to raw static inventory needs and later runtime packages; identifies which decisions may be deferred only under an explicitly raw, local-only PR0 scope.
- Requires raw source-bound identities if D-03 is pending and noncanonical hashes if D-06/JCS is pending; no silent normalization or canonical digest claim.
- Defines exact read-only Git-tree, read-only database evidence and separate PR0 implementation approval packet requirements.
- D-01–D-14 remain PENDING; source manifest PARTIAL; database evidence UNVERIFIED; PR0 remains NOT AUTHORIZED.
- No source, tests, database, migrations, dependencies, CI, merge or deployment changes.
- **Next:** Batch 323 — PR0 evidence ledger normalization and cross-document consistency audit.


## Batch 323 — PR0 Evidence Ledger Normalization and Cross-Document Consistency Audit

- **Document:** [328 — PR0 Evidence Ledger Normalization and Cross-Document Consistency Audit](328-pr0-evidence-ledger-normalization-and-cross-document-consistency-audit-batch323.md).
- Rechecked main HEAD and the master plan, README, latest six research documents and their exact links.
- Corrected stale README statements about the main HEAD verification batch, exact CI workflow paths and the documentation-only research range.
- Preserves the 41 critical, 20 supplementary and 22 Batch 317 path counts as overlapping sets; no unique source count is claimed before full-tree deduplication.
- Defines normalized source snapshot/path/artifact/claim/finding/decision/gate ledger records and E0–E5 evidence levels.
- Confirms source manifest PARTIAL, database evidence UNVERIFIED, D-01–D-14 PENDING and PR0 implementation NOT AUTHORIZED.
- No application source, tests, dependencies, database, migrations, CI workflows, merge or deployment changes.
- **Next:** Batch 324 — PR0 evidence ledger schema validation, provenance and status transition rules.


## Batch 324 — PR0 Evidence Ledger Schema Validation, Provenance and Status Transitions

- **Document:** [329 — PR0 Evidence Ledger Schema Validation, Provenance and Status Transition Rules](329-pr0-evidence-ledger-schema-validation-provenance-and-status-transitions-batch324.md).
- Defines field-level constraints for snapshots, path entries, acquisition receipts, artifacts, claims, findings, decisions and gates.
- Specifies stable domain-separated, length-prefixed record IDs without claiming JCS or changing D-06.
- Defines typed provenance edges, anti-orphan/cycle checks, separate evidence/action authorization state machines and forbidden status promotions.
- Adds 20 schema-validation vectors and privacy/data-minimization constraints.
- No parser, schema, report generator, tests, dependencies, source, database, CI, merge or deployment changes.
- **Next:** Batch 325 — PR0 evidence ledger threat model, tamper detection and reproducible acquisition receipts.


## Batch 325 — PR0 Evidence Ledger Threat Model, Tamper Detection and Reproducible Acquisition Receipts

- **Document:** [330 — PR0 Evidence Ledger Threat Model, Tamper Detection and Reproducible Acquisition Receipts](330-pr0-evidence-ledger-threat-model-tamper-detection-and-reproducible-receipts-batch325.md).
- Separates content integrity, source identity, acquisition provenance, authenticity and freshness.
- Defines GitHub API, local checkout and read-only database acquisition receipt fields; preserves exact raw bytes and hashes.
- Specifies stale-evidence invalidation across cross-file dependencies, branch movement, CI artifacts, submodules, symlinks and LFS pointers.
- Adds 20 replay/tamper/reproducibility test vectors.
- Confirms the compact GitHub commit action does not expose signature verification, parent list or tree fields; no cryptographic signer verification is claimed.
- No parser, tests, signing infrastructure, CI, dependencies, source, database, merge or deployment changes.
- **Next:** Batch 326 — PR0 source snapshot diff, dependency invalidation and incremental re-audit rules.


## Batch 326 — PR0 Source Snapshot Diff, Dependency Invalidation and Incremental Re-Audit Rules

- **Document:** [331 — PR0 Source Snapshot Diff, Dependency Invalidation and Incremental Re-Audit Rules](331-pr0-source-snapshot-diff-dependency-invalidation-and-incremental-reaudit-batch326.md).
- Defines commit/tree/content/database snapshot identities and exact path change classes for additions, deletions, content/mode/type changes, potential renames/copies, submodules, LFS and symlinks.
- Specifies reverse dependency closure from changed paths through artifacts, claims, findings and gates.
- Defines safe reuse rules for immutable blobs/AST results and prohibits transferring commit-bound CI evidence across commits.
- Establishes full path inventory on every commit and conditions for incremental extraction versus full re-audit.
- Adds 20 snapshot-diff/invalidation validation scenarios.
- No parser, cache, tests, dependencies, source, database, CI, merge or deployment changes.
- **Next:** Batch 327 — PR0 evidence cache safety, deterministic replay and resource-bounded incremental processing.


## Batch 327 — PR0 Evidence Cache Safety, Deterministic Replay and Resource-Bounded Incremental Processing

- **Document:** [332 — PR0 Evidence Cache Safety, Deterministic Replay and Resource-Bounded Incremental Processing](332-pr0-evidence-cache-deterministic-replay-and-resource-bounds-batch327.md).
- Defines stage-specific cache keys across tree, blob, AST, candidate, extractor, proof graph, report, CI and database evidence.
- Specifies cache isolation, content re-hashing, no executable cache deserialization and trust-domain boundaries.
- Defines deterministic replay inputs/order, timestamp separation and UTF-8 byte-offset handling.
- Defines resource-limit parameters, calibration method, process isolation, checkpoints and recovery; numeric caps await full source measurement.
- Adds cache, replay and resource test vectors; no tests were created or run.
- No cache, parser, source, dependencies, CI, database, merge or deployment changes.
- **Next:** Batch 328 — PR0 static parser isolation boundary, threat model and CI execution policy.


## Batch 328 — PR0 Static Parser Isolation Boundary, Threat Model and CI Execution Policy

- **Document:** [333 — PR0 Static Parser Isolation Boundary, Threat Model and CI Execution Policy](333-pr0-static-parser-isolation-threat-model-and-ci-execution-policy-batch328.md).
- Defines untrusted source inputs, language-level non-execution, OS process/filesystem/network isolation and import/runtime guards.
- Inspected both current workflows: the main test workflow imports application modules, installs optional dependencies and has a manually dispatched Groq benchmark with a secret; the dependency workflow runs a runtime-backed audit and pip cache.
- Defines a separate local-only first PR0 release; any future CI job requires separate approval, least-privilege token, no secrets/cache/OIDC, trusted refs, SHA-pinned actions and redacted artifacts.
- Adds parser/CI threat catalogue ISO001–ISO020 and acceptance gates.
- No workflow, parser, source, tests, dependencies, secrets, permissions, OIDC, database, merge or deployment changes.
- **Next:** Batch 329 — PR0 parser test strategy, adversarial corpus design and CI acceptance evidence.


## Batch 329 — PR0 Parser Test Strategy, Adversarial Corpus Design and CI Acceptance Evidence

- **Document:** [334 — PR0 Parser Test Strategy, Adversarial Corpus Design and CI Acceptance Evidence](334-pr0-parser-test-strategy-adversarial-corpus-and-ci-acceptance-evidence-batch329.md).
- Defines T0–T10 test layers for source acquisition, AST, candidates, extractors, binding, reconciliation, ledger, determinism, isolation, resource bounds and CI evidence.
- Separates pinned-source gold fixtures, synthetic one-mutation adversarial fixtures and resource/safety fixtures.
- Reconciles the Batch 275 baseline populations without summing unlike record types.
- Corrects detector-count ambiguity: 33 defined CD rules across four ranges; reserved ID gaps are not rules. Batch 276 document and master-plan summary corrected.
- Sets zero FP/FN and zero silent omissions on the independently reviewed finite gold baseline; unresolved dynamic syntax remains visible and yields PARTIAL.
- No tests, fixtures, parser, workflow, dependencies, source, database, merge or deployment changes.
- **Next:** Batch 330 — PR0 gold fixture source-span register and manual review protocol.


## Batch 330 — PR0 Gold Fixture Source-Span Register and Manual Review Protocol

- **Document:** [335 — PR0 Gold Fixture Source-Span Register and Manual Review Protocol](335-pr0-gold-fixture-source-span-register-and-manual-review-protocol-batch330.md).
- Fetches and SHA-binds source anchors for EX01–EX13, EX15 and EX17; EX18 remains partial pending complete manifest.
- Locates all 27 direct CapabilitySpec declarations across 14 engine modules, 31 shared registration tuples and 11 shared subject constructor call sites.
- Records exact source spans for GlobalCore factories/aliases, base engine classes, EngineRegistry, router/validator maps, API subject schema/persistence, direct matrix, shared helpers and optional adapter tests.
- EX14 regression-template and EX16 metamorphic-test source locators remain pending; no guessed filenames accepted.
- Confirms 33 defined candidate detector rules and maps real-source versus synthetic-positive requirements.
- Defines independent Reviewer A/B gold-source review and dispute protocol.
- No fixtures, tests, parser, workflow, dependencies, source, database, merge or deployment changes.
- **Next:** Batch 331 — PR0 missing gold locator investigation and full test-tree discovery recovery.


## Batch 331 — PR0 Missing Gold Locator Investigation and Full Test-Tree Discovery Recovery

- **Document:** [336 — PR0 Missing Gold Locator Investigation and Full Test-Tree Discovery Recovery](336-pr0-missing-gold-locator-investigation-and-test-tree-discovery-recovery-batch331.md).
- Recovered EX14 from tests/test_engine_regression_200.py (blob SHA 274753439b426dd227dc758f7b29ca58cb1c562c): eight literal top-level range(25) templates and 200 dynamically installed test methods.
- Recovered EX16 from tests/test_engine_metamorphic_properties.py (blob SHA 95dfd43934b27bc9063c3ad5cf85fdcba05f8caa): eight named metamorphic test methods and their source spans.
- Both files were fetched from pinned main commit 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443; blob SHAs match the earlier Batch 253 source evidence.
- Corrected Document 335's EX14/EX16 pending status and refined EX14 grammar: extract eight templates only; never execute loops, closures, setattr or synthesize 200 runtime methods.
- Full recursive Git tree and complete test/Python manifest remain unavailable; EX18 remains PARTIAL. Directory fetch, known-symbol code search and public tree API routes did not yield a complete listing.
- No parser, fixtures, tests, workflow, dependencies, source, database, merge or deployment changes.
- **Next:** Batch 332 — PR0 complete test-tree manifest recovery, path-set reconciliation and EX18 import inventory closure.


## Batch 332 — PR0 Complete Test-Tree Manifest Recovery and Path-Set Reconciliation

- **Document:** [337 — PR0 Complete Test-Tree Manifest Recovery, Path-Set Reconciliation and EX18 Import Inventory Closure](337-pr0-complete-test-tree-manifest-path-set-reconciliation-and-ex18-import-inventory-batch332.md).
- Reconciles Set A (41 critical files), Set B (20 supplementary files) and Set C (22 Batch 317 paths); identifies ten exact overlaps and a 73-path union across these documented sets only.
- Explicitly does not claim 73 is the repository's total file count or a complete source/test manifest.
- Re-tests acquisition boundaries: known-file fetch works, directory fetch fails, known-positive code searches return zero, commit/repo metadata lacks recursive tree entries, web Git Trees route is inaccessible and local Git transport fails DNS.
- Defines exact Git Trees API/local object-database fallback, tree truncation handling, mode/type/blob inventory and manifest record schema.
- EX18 remains PARTIAL because the full repository tree and complete tests/test_*.py set remain unavailable.
- No parser, fixtures, tests, workflow, dependencies, source, database, migrations, merge or deployment changes.
- **Next:** Batch 333 — PR0 known-path Python import inventory, import-target graph and test-source role reconciliation.


## Batch 333 — PR0 Known-Path Python Import Inventory and Target Graph

- **Document:** [338 — PR0 Known-Path Python Import Inventory, Import-Target Graph and Test-Source Role Reconciliation](338-pr0-known-path-python-import-inventory-and-target-graph-batch333.md).
- Screened 55 Python paths in Batch 333 and separately fetched/inspected scripts/audit_engine_dependencies.py in Batch 336, correcting the Python subset to 56 files in the 73-path evidence union at pinned main commit 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443.
- Followed observed local import edges and fetched 12 additional Python targets with exact blob SHAs; known import closure now contains 85 paths, including 68 known Python files and 17 previously known non-Python paths.
- Maps subject-engine, registry, router/validator, orchestrator, API, RAG, graph, AI-provider and test-to-production import edges.
- Identifies dynamic __import__ in GlobalCore, literal __import__ version probes in Statistics, scope-local optional imports, and a string payload that resembles code but is not an AST import/call.
- Detects UTF-8 BOM in graph_lesson.py and graph_spec.py; requires tokenize.detect_encoding and raw-byte offset preservation.
- This is manual source-text inspection, not a completed AST import parser; full Git tree and EX18 remain PARTIAL.
- No parser, tests, fixtures, workflow, dependencies, source, database, migration, merge or deployment changes.
- **Next:** Batch 334 — PR0 import AST grammar, encoding-safe source decoding and local-target resolution rules.


## Batch 334 — PR0 Import AST Grammar, Encoding-Safe Decoding and Local-Target Resolution

- **Document:** [339 — PR0 Import AST Grammar, Encoding-Safe Source Decoding and Local-Target Resolution Rules](339-pr0-import-ast-grammar-encoding-safe-decoding-and-local-target-resolution-batch334.md).
- Defines exact AST Import/ImportFrom/alias records, lexical/control-flow placement and dynamic-import Call candidates as separate categories.
- Specifies raw-byte acquisition, tokenize.detect_encoding, UTF-8 BOM/cookie conflict handling and AST UTF-8 byte-column mapping.
- Defines bounded absolute/relative local-target resolution, namespace-package candidate status, imported-symbol separation and standard-library/third-party classification.
- Adds exact path checks: src/__init__.py exists; src/engines/__init__.py, api/__init__.py and root ai_provider_policy.py are absent at their exact pinned paths. These results do not prove full-tree absence beyond the exact paths.
- Known path closure expands to 86 paths / 69 Python files / 17 non-Python paths; full tree and EX18 remain PARTIAL.
- Python 3.12.16 AST, tokenize, import-system and PEP 263 sources were consulted; no parser, tests, fixtures, workflow, dependencies, source, database, migration, merge or deployment changes.
- **Next:** Batch 335 — PR0 import-target resolution audit, package-root assumptions and known-path closure reconciliation.


## Batch 335 — PR0 Import-Target Resolution and Optional Dependency Manifest Audit

- **Document:** [340 — PR0 Import-Target Resolution Audit, Package-Root Assumptions and Known-Path Closure Reconciliation](340-pr0-import-target-resolution-package-root-and-known-path-closure-batch335.md).
- Reconciles observed local imports against the known source paths and defines a bounded static target set for GlobalCore's lazy dynamic factory import: 25 possible modules under the exact EX01 proof.
- Separates src.ai_engine's relative import from its sys.path-dependent absolute fallback; records src.engines and api as namespace-package candidates pending complete tree evidence.
- Fetches three optional manifests: science-core, chemistry and language-nlp; compares their distributions to source import names and CI smoke groups.
- Identifies pypdf/python-docx as source-imported and directly installed in CI, but not present in fetched base/optional manifests; target runtime readiness remains unverified.
- Records Python 3.12 base/unit test versus Python 3.13 optional-adapter CI matrix divergence.
- Known-path closure expands to 89 paths / 69 Python / 20 non-Python; this is not a complete repository manifest. EX18 remains PARTIAL.
- No parser, tests, fixtures, workflow, dependencies, source, database, migration, merge or deployment changes.
- **Next:** Batch 336 — PR0 import graph integrity, duplicate module identity and source-root ambiguity audit.


## Batch 336 — PR0 Import Graph Identity, Source-Root Ambiguity and Duplicate Module Audit

- **Document:** [341 — PR0 Import Graph Integrity, Duplicate Module Identity and Source-Root Ambiguity Audit](341-pr0-import-graph-identity-source-root-and-duplicate-module-audit-batch336.md).
- Defines module identity as source path + candidate module name + package context + search-root assumption; prevents merging src.ai_engine and ai_engine or src.engines.* and engines.* without evidence.
- Confirms src/__init__.py and tests/__init__.py; records src.engines, api and scripts as namespace-package candidates due exact __init__.py paths not found.
- Inspects the runtime dependency audit script's sys.path insertion and application imports; explicitly excludes it from the static parser.
- Separates Render api.index and Vercel api/index.py entrypoint contexts; defines import graph SCC reporting separately from proof-DAG cycle failure.
- Known-path closure expands to 90 paths / 70 Python / 20 non-Python; full tree and EX18 remain PARTIAL.
- No parser, tests, fixtures, workflow, dependencies, source, database, migration, merge or deployment changes.
- **Next:** Batch 337 — PR0 import graph cycle, duplicate-name and unresolved-edge reconciliation across the known source closure.


## Batch 337 — PR0 Import Graph Cycle, Duplicate-Name and Unresolved-Edge Reconciliation

- **Document:** [342 — PR0 Import Graph Cycle, Duplicate-Name and Unresolved-Edge Reconciliation Across the Known Source Closure](342-pr0-import-graph-cycle-duplicate-name-and-unresolved-edge-reconciliation-batch337.md).
- Recovered 18 additional exact test-module paths from the earlier Batch 253 CI inventory and one new production dependency, src/engines/lesson_pipeline.py.
- Corrected source-count omission: the 73-path evidence union contains 56 Python / 17 non-Python files because scripts/audit_engine_dependencies.py is Python.
- Known-path closure expands to 109 paths / 89 Python / 20 non-Python; still not a complete Git tree.
- Reconciles new test-to-production edges, test-local imports, source-string false positives and runtime audit-tool boundaries.
- Manual review found no confirmed direct static production import cycle in the known edges; no automated SCC computation was run. Source import SCCs remain separate from proof-DAG acyclicity.
- No parser, tests, fixtures, workflow, dependencies, source, database, migration, merge or deployment changes.
- **Next:** Batch 338 — PR0 known-path test-tree expansion, remaining CI test modules and source-manifest completeness gate.


## Batch 338 — PR0 Known Test-Tree Expansion and CI Discovery Completeness Gate

- **Document:** [343 — PR0 Known-Path Test-Tree Expansion, Remaining CI Test Modules and Source-Manifest Completeness Gate](343-pr0-known-test-tree-expansion-ci-discovery-and-completeness-gate-batch338.md).
- Fetches tests/test_symbolic_math_executor.py, tests/subject_topic_benchmark.py and tests/benchmark_checkpoint.py at the pinned main commit.
- Known-path closure expands to 112 paths / 92 Python / 20 non-Python; known test_*.py modules: 36, not proven exhaustive.
- Reconciles main CI's unittest discover -s tests (default test*.py) with the narrower immediate test_*.py glob in scripts/audit_engine_dependencies.py.
- Separates live provider benchmark and checkpoint helper from unittest discovery; records possible mismatch between benchmark docstring's -m invocation and its unqualified helper import.
- Python 3.12 unittest discovery docs confirm test files are imported during discovery; static inventory must not run discovery.
- No parser, tests, fixtures, workflow, dependencies, source, database, migration, merge or deployment changes.
- **Next:** Batch 339 — PR0 test module import identity, discovery collision and dynamic test-registration audit.


## Batch 339 — PR0 Test Module Identity, Discovery Collision and Dynamic Registration Audit

- **Document:** [344 — PR0 Test Module Import Identity, Discovery Collision and Dynamic Test-Registration Audit](344-pr0-test-module-import-identity-discovery-and-dynamic-registration-audit-batch339.md).
- Screens 36 known test_*.py modules for dynamic registration, load_tests hooks, test loader customization, subTest loops and source-like string payloads.
- Confirms EX14's eight templates are the only known dynamic test method registrar (200 represented methods); EX16 has eight ordinary methods with subTest loops.
- Distinguishes main unittest discovery module names from explicit tests.* module invocation contexts; no test modules were imported or executed.
- Records the benchmark docstring's possible -m/helper import mismatch without running the benchmark.
- Known closure remains 112 paths / 92 Python / 20 non-Python; full test tree and EX18 remain PARTIAL.
- No parser, tests, fixtures, workflow, dependencies, source, database, migration, merge or deployment changes.
- **Next:** Batch 340 — PR0 static test-discovery manifest schema, import-identity receipt and dynamic-template evidence contract.


## Batch 340 — PR0 Static Test-Discovery Manifest Schema and Import-Identity Receipt

- **Document:** [345 — PR0 Static Test-Discovery Manifest Schema, Import-Identity Receipt and Dynamic-Template Evidence Contract](345-pr0-static-test-discovery-manifest-schema-and-import-identity-receipt-batch340.md).
- Defines TestPathRecord, TestModuleIdentityRecord, TestMethodRecord, TestTemplateRecord, SubTestFamilyRecord and RuntimeOutcomeRecord.
- Captures invocation-specific module identities for unittest discovery versus explicit tests.* module commands.
- Separates dynamic EX14 templates, EX16 methods, subTest families, benchmark scripts and support modules.
- Specifies static completeness gates, error states, deterministic IDs and validation fixtures; no test import or discovery run.
- Known closure remains 112 paths / 92 Python / 20 non-Python; full tree and EX18 remain PARTIAL.
- No parser, tests, fixtures, workflow, dependencies, source, database, migration, merge or deployment changes.
- **Next:** Batch 341 — PR0 CI test-path reconciliation, historical run evidence and static manifest completeness decision.


## Batch 341 — PR0 CI Test-Path Reconciliation and Historical Evidence

- **Document:** [346 — PR0 CI Test-Path Reconciliation, Historical Run Evidence and Static Manifest Completeness Decision](346-pr0-ci-test-path-historical-evidence-and-manifest-completeness-batch341.md).
- Verifies all 27 previously missing test modules from the Batch 253 historical CI list and fetches nine additional production modules referenced by them.
- All 63/63 historical CI-named test modules now have exact paths and blob SHAs at the pinned commit.
- Known closure expands to 148 paths / 128 Python / 20 non-Python; full repository test tree remains PARTIAL.
- Records likely same-process duplicate module identity for tests/subject_topic_benchmark.py under subject_topic_benchmark and tests.subject_topic_benchmark.
- Preserves historical 655-test summary versus 654 named-result discrepancy as unresolved; no new CI/test/benchmark run.
- No parser, fixtures, workflow, dependencies, source, database, migration, merge or deployment changes.
- **Next:** Batch 342 — PR0 known import graph expansion, namespace/package alias collision and test benchmark module de-duplication policy.


## Batch 342 — PR0 Known Import Graph Expansion and Benchmark Module Alias Audit

- **Document:** [347 — PR0 Known Import Graph Expansion, Namespace/Package Alias Collision and Test Benchmark Module De-duplication Policy](347-pr0-known-import-graph-expansion-and-benchmark-module-alias-audit-batch342.md).
- Inspects the nine additional production modules and finds no further local Python targets in their import screen.
- Fetches requirements-optional/learning-science.txt; maps lazy pandas/pyBKT/river imports and notes the CI optional matrix does not smoke-test this group.
- Confirms learning-analytics tests patch fake dependencies, so they do not establish real package readiness.
- Records likely same-process duplicate module identity for tests/subject_topic_benchmark.py under package-qualified and bare names.
- Known closure expands to 149 paths / 128 Python / 21 non-Python; all 63 historical CI-named modules remain mapped; full tree and EX18 remain PARTIAL.
- No parser, tests, fixtures, workflow, dependencies, source, database, migration, merge or deployment changes.
- **Next:** Batch 343 — PR0 module identity collision register, alias canonicalization and runtime-load risk classification.


## Batch 343 — PR0 Module Identity Collision Register and Alias Canonicalization

- **Document:** [348 — PR0 Module Identity Collision Register, Alias Canonicalization and Runtime-Load Risk Classification](348-pr0-module-identity-collision-register-and-alias-canonicalization-batch343.md).
- Defines separate SourcePathIdentity, ModuleIdentity and InvocationContext records; alias relations never merge module identities.
- Registers 18 known identity/alias relations, including the likely same-process duplicate load of tests/subject_topic_benchmark.py as tests.subject_topic_benchmark and subject_topic_benchmark.
- Separates test invocation aliases, __main__ entrypoints, search-root-dependent aliases and package-submodule bindings.
- Known closure remains 149 paths / 128 Python / 21 non-Python; full tree and repository-wide module identity remain PARTIAL.
- No parser, tests, fixtures, workflow, dependencies, source, database, migration, merge or deployment changes.
- **Next:** Batch 344 — PR0 import graph node/edge canonicalization, SCC computation contract and unresolved-edge report schema.


## Batch 344 — PR0 Import Graph Canonicalization, SCC and Unresolved-Edge Contract

- **Document:** [349 — PR0 Import Graph Node/Edge Canonicalization, SCC Computation Contract and Unresolved-Edge Report Schema](349-pr0-import-graph-canonicalization-scc-and-unresolved-edge-report-contract-batch344.md).
- Separates source import graph, module-identity alias graph and parser proof-dependency graph.
- Defines canonical node/edge schemas, graph projections, deterministic Tarjan/Kosaraju SCC inputs, cycle risk classes and unresolved-edge receipts.
- Records coverage honestly: 128/128 known Python blobs fetched, but AST import extraction remains 0/128 parser-extracted; SCC computation remains 0 projections computed.
- Known closure remains 149 paths / 128 Python / 21 non-Python; full Git tree and EX18 remain PARTIAL.
- No parser, tests, fixtures, workflow, dependencies, source, database, migration, merge or deployment changes.
- **Next:** Batch 345 — PR0 source-import graph edge ledger for the 149-path known closure.


## Batch 345 — PR0 Source-Import Graph Edge Ledger and Full-Tree Reconciliation

- **Document:** [350 — PR0 Source-Import Graph Edge Ledger and Full-Tree Reconciliation](350-pr0-source-import-edge-ledger-and-full-tree-reconciliation-batch345.md).
- Recovered the complete, non-truncated recursive Git tree for pinned main commit `58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443`; commit metadata confirms root tree `60c7a46e0a10fffacf5b85f347ea25ff51f5c875`.
- Full tree: 226 entries, 208 blobs, 134 Python files and 74 non-Python files; 64 Python test-prefixed files and 25 GlobalCore subject-engine targets.
- All 134 Python blobs were individually fetched at the pinned commit and SHA-matched to the tree; a line-oriented import screen was completed, while AST import extraction remains 0/134.
- Documents core production/test/tooling import edges, 25 bounded lazy GlobalCore factory targets, namespace/package identities and benchmark alias risks.
- Identifies a confirmed missing local import target: `src/engines/graph_topic.py:7` imports absent `src.engines.equation_lesson`; no repair was made.
- Supersedes the prior 149-path known-closure limitation for the pinned commit; exact historical 63-module CI versus 64 current test-file set reconciliation remains open.
- No parser, tests, fixtures, workflows, dependencies, application source, database, migrations, merge or deployment changes.
- **Next:** Batch 346 — PR0 full-tree test manifest reconciliation and Python/frontend discovery boundary.


## Batch 346 — PR0 Full-Tree Test Manifest and Python/Frontend Discovery Boundary

- **Document:** [351 — PR0 Full-Tree Test Manifest Reconciliation and Python/Frontend Discovery Boundary](351-pr0-full-tree-test-manifest-and-python-frontend-discovery-boundary-batch346.md).
- Reconciles the complete pinned tree's 64 `tests/test*.py` files with the historical unit job's 63 result modules and 654 visible verbose outcomes.
- Identifies `tests/test_ai_engine_generation_retry.py` as the sole unmatched module: it contains five module-level pytest-style functions but no unittest.TestCase; the workflow invokes unittest and has no pytest step. These five functions were not collected.
- Preserves the independent `Ran 655 tests` versus 654 verbose result-line discrepancy as UNKNOWN; no 655th result was invented.
- Reads historical run 51945077672 (push on main, 2026-12-26): unit-tests, migration-validation and web-build succeeded; topic-benchmark skipped. Node voice tests report 10/10 pass and Playwright E2E 2/2 pass; E2E uses fake Audio and stubbed API responses.
- Distinguishes Python 3.12 main test workflow from Python 3.13 dependency-audit workflow; no pytest execution or full migration-sequence claim.
- No test execution, test/source/workflow edits, fixtures, dependencies, database, merge or deployment changes.
- **Next:** Batch 347 — PR0 historical CI result-count anomaly and test collection semantics deep audit.


## Batch 347 — PR0 Historical CI Result-Count Reconciliation and Test Collection Semantics

- **Document:** [352 — PR0 Historical CI Result-Count Reconciliation and Test Collection Semantics](352-pr0-historical-ci-result-count-reconciliation-and-test-collection-semantics-batch347.md).
- Resolves Batch 346's apparent 655-versus-654 discrepancy: one successful test's `... ok` output was split across physical log lines by an ONNX Runtime warning emitted between unittest's separate start/status writes.
- Confirms 655 module-qualified test starts and 655 successful outcomes; 654 same-line status records plus one separate `ok` line.
- Independently reconciles source count: 455 static TestCase methods + eight `range(25)` regression templates = 655 test cases.
- Confirms successful subTests are not separate default test cases; no custom `load_tests`, TestSuite, FunctionTestCase, custom runner or result hook found in the 64 test-prefixed files.
- Keeps the five module-level functions in `test_ai_engine_generation_retry.py` as a separate uncollected test gap.
- References Python 3.12 unittest documentation and CPython 3.12 runner/result source; no tests were executed.
- No source, test, fixture, workflow, dependency, database, migration, merge or deployment changes.
- **Next:** Batch 348 — PR0 test inventory oracle, collection-receipt schema and CI manifest completeness contract.


## Batch 348 — PR0 Test Inventory Oracle and Collection-Receipt Contract

- **Document:** [353 — PR0 Test Inventory Oracle, Collection-Receipt Schema and CI Manifest Completeness Contract](353-pr0-test-inventory-oracle-and-collection-receipt-contract-batch348.md).
- Separates source-declared intent, discovered/collected test IDs, executed cases and recorded outcomes.
- Defines TestInventoryRecord, TestModuleIdentityRecord, TestCollectionReceipt and TestExecutionReceipt schemas.
- Specifies state transitions for static methods, dynamic EX14 templates, module-level free functions, subTest families, Node tests and Playwright E2E.
- Defines count invariants: one terminal outcome per started TestCase, subTests separate, exact 8 × 25 dynamic method mapping, and no silent uncollected source test.
- Binds receipts to commit/tree/workflow/job/runtime/search-root/loader and exact test IDs; console logs are supporting evidence, not the canonical count.
- Records five free functions as NOT_COLLECTED under current unittest command; no framework decision made.
- No tests, fixtures, harness, JSON artifact, workflow, dependencies, source, database, merge or deployment changes.
- **Next:** Batch 349 — PR0 test collection gap decision packet and CI receipt adoption plan.


## Batch 349 — PR0 Test Collection Gap Decision and CI Receipt Adoption

- **Document:** [354 — PR0 Test Collection Gap Decision Packet and CI Receipt Adoption Plan](354-pr0-test-collection-gap-decision-and-ci-receipt-adoption-plan-batch349.md).
- Compares four explicit remedies for the five uncollected module-level test functions: convert to unittest.TestCase (recommended), add load_tests + FunctionTestCase, add an isolated pytest job, or explicitly leave them uncollected.
- Recommends TestCase conversion as the lowest-complexity fit with current standard-library CI; no owner decision or implementation was made.
- Uses Python 3.12 unittest documentation and pytest discovery/subTest documentation to ground framework trade-offs; whole-suite pytest requires compatibility review (subTest support from pytest 9.0).
- Defines phased CI receipt adoption: source inventory → same-suite collection receipt → structured execution receipt → artifact/completeness gate → separate Node/Playwright/migration/benchmark receipts.
- No test, fixture, workflow, dependency, harness, source, database, migration, merge or deployment changes.
- **Next:** Batch 350 — PR0 test inventory drift, duplicate execution and cross-runner identity threat model.


## Batch 350 — PR0 Test Inventory Drift, Duplicate Execution and Cross-Runner Identity Threat Model

- **Document:** [355 — PR0 Test Inventory Drift, Duplicate Execution and Cross-Runner Identity Threat Model](355-pr0-test-inventory-drift-duplicate-execution-and-cross-runner-identity-threat-model-batch350.md).
- Separates source identity, module identity, invocation identity and test execution identity.
- Confirms a source-level alias collision candidate: `tests/subject_topic_benchmark.py` imported bare as `subject_topic_benchmark` and package-qualified as `tests.subject_topic_benchmark`; runtime module-object duplication remains unverified.
- Defines cross-workflow repeats as separate receipts when jobs/Python versions/optional dependencies differ, not automatic duplicate failures.
- Adds INVDRIFT001–015 and duplicate/module-alias findings, with full-tree completeness gates.
- Keeps Python unittest, Node, Playwright, migration and benchmark evidence in separate count domains.
- No runtime probes, tests, fixtures, parser, workflow, dependency, source, database, migration, merge or deployment changes.
- **Next:** Batch 351 — PR0 module alias runtime-proof design and import-mode-safe test manifest.


## Batch 351 — PR0 Module Alias Runtime-Proof and Import-Mode-Safe Manifest

- **Document:** [356 — PR0 Module Alias Runtime-Proof Design and Import-Mode-Safe Test Manifest](356-pr0-module-alias-runtime-proof-and-import-mode-safe-test-manifest-batch351.md).
- Defines a read-only `sys.modules` snapshot schema to distinguish one module object under multiple keys from distinct module objects loaded from the same source.
- Records `__name__`, `__package__`, `__file__`, `__spec__.name`, `__spec__.origin`, loader and package search locations; handles namespace packages, zip origins and `__main__`.
- Prohibits imports, reload, sys.modules/sys.path mutation and `find_spec` on unloaded dotted names; Python 3.12 docs confirm that such find_spec can import the parent.
- Defines MODR001–009 and same-process before/after discovery capture; no runtime probe was run.
- Analyzes normalizing the benchmark helper import to package-qualified form as the smallest possible remediation, pending runtime proof and owner approval.
- No runtime probe, tests, fixtures, parser, workflow, source, dependencies, database, migration, merge or deployment changes.
- **Next:** Batch 352 — PR0 static-to-runtime import graph reconciliation, lazy import coverage and custom finder boundary.


## Batch 352 — PR0 Static-to-Runtime Import Graph, Lazy Imports and Custom Finder Boundary

- **Document:** [357 — PR0 Static-to-Runtime Import Graph Reconciliation, Lazy Import Coverage and Custom Finder Boundary](357-pr0-static-runtime-import-graph-lazy-import-and-custom-finder-boundary-batch352.md).
- Line-screened all 134 Python source blobs for direct `sys.path`, `sys.modules`, importlib, dynamic import, ModuleSpec and custom finder/loader patterns.
- Identifies two module-level `sys.path` mutation sites: `scripts/audit_engine_dependencies.py` has a conditional repository-root insertion; `tests/subject_topic_benchmark.py` has an unconditional insertion at line 20. Batch 355 corrected the earlier conditional description.
- Records one GlobalCore dynamic import site with 25 bounded engine targets, two SciPy `__import__` calls, test-only FastAPI/pathlib calls, and top-level `find_spec` checks.
- Identifies temporary `sys.modules` patch contexts in learning analytics, PDF ingestion and voice-alignment tests.
- No direct repository custom meta-path finder/path-hook/loader implementation or repository-level .pth/sitecustomize/conftest/pytest configuration found; external environment hooks remain out of scope.
- Defines static/runtime edge statuses and warns that absent runtime module observations do not prove a lazy edge was never attempted.
- No runtime probe, tests, fixtures, parser, workflow, source, dependencies, database, migration, merge or deployment changes.
- **Next:** Batch 353 — PR0 runtime import receipt event model, lazy activation evidence and failure attribution.


## Batch 353 — PR0 Runtime Import Receipt Event Model and Failure Attribution

- **Document:** [358 — PR0 Runtime Import Receipt Event Model, Lazy Activation Evidence and Failure Attribution](358-pr0-runtime-import-receipt-event-model-lazy-activation-and-failure-attribution-batch353.md).
- Defines runtime import event stages, RuntimeImportEvent schema and three-phase module snapshots.
- Uses CPython 3.12 `import` audit event as request/search-state evidence only; distinguishes it from spec resolution, cache observation, execution success and failure.
- Requires a sentinel to verify audit-hook installation and confines the non-removable hook to a dedicated CI subprocess.
- Defines lazy activation receipts for the 25 GlobalCore engines and optional science/voice/knowledge libraries without forcing imports.
- Defines failure attribution levels; `find_spec` results, cache absence and console logs cannot be mistaken for import success/failure.
- No audit hook, runtime probe, tests, fixtures, parser, workflow, source, dependency, database, migration, merge or deployment changes.
- **Next:** Batch 354 — PR0 import telemetry strategy selection, audit-hook completeness and runtime probe acceptance plan.


## Batch 354 — PR0 Import Audit-Hook Coverage and Runtime Probe Acceptance

- **Document:** [359 — PR0 Import Telemetry Strategy Selection, Audit-Hook Completeness and Runtime Probe Acceptance Plan](359-pr0-import-audit-hook-coverage-and-runtime-probe-acceptance-plan-batch354.md).
- Deep CPython 3.12/3.13 source review proves the `import` audit event occurs only after a `sys.modules` cache miss; normal cache hits bypass `import_find_and_load` and emit no event.
- Confirms `importlib.import_module` uses `_gcd_import` directly and bypasses the C audit-event path; `find_spec`, reload and direct loader operations are also not complete import-request telemetry.
- Corrects Batch 353's overly broad cache-hit sentence; audit telemetry is now strictly cache-miss-only.
- Separates G-STATIC source import graph, G-AUDIT cache-miss event graph and G-CACHE module snapshot graph; no single projection is a complete runtime import call graph.
- Defines 10 acceptance vectors across Python 3.12/3.13, including cache hits, importlib calls, find_spec, failed imports, sys.modules fakes and manual loader execution.
- No audit hook, runtime probe, tests, fixtures, parser, workflow, source, dependencies, database, migration, merge or deployment changes.
- **Next:** Batch 355 — PR0 import event caller attribution, test discovery path mutations and runtime receipt integrity.




## Supplementary PR0 Research Addenda (Non-Batch)

The following documents deepen existing PR0 design areas without changing the historical batch sequence. They are not implementation evidence and do not advance the next batch number.

- [Addendum 001 — Error Recovery and Failure-Atomic Publication](addenda/001-pr0-error-recovery-and-atomic-publication.md): report terminal states, recovery codes, diagnostic-only partial outputs, immutable generations and last-known-good preservation.
- [Addendum 002 — Report Schema and Canonical Projection](addenda/002-pr0-report-schema-and-canonical-projection.md): canonical inventory versus diagnostic/receipt/manifest separation, typed records, schema versioning and I-JSON/JCS rules.
- [Addendum 003 — Schema Adversarial Validation and Canonicalization](addenda/003-pr0-schema-adversarial-validation-and-canonicalization.md): three independent validation gates, malformed payload/tamper cases and consumer status-forgery protection.
- [Addendum 004 — Untrusted Source Threat Model and Trust Boundaries](addenda/004-pr0-untrusted-source-threat-model-and-trust-boundaries.md): trust zones, Git object/path policy, parser isolation, CI privilege and artifact trust.
- [Addendum 005 — Resource Budget and Isolation Verification](addenda/005-pr0-resource-budget-and-isolation-verification.md): bounded adversarial corpus, measurement-first resource limits and Linux/Windows isolation evidence.
- [Addendum 006 — Reproducibility and Independent Run Equivalence](addenda/006-pr0-reproducibility-and-independent-run-equivalence.md): deterministic input envelope, runtime/toolchain pinning and independent-run equivalence.

These addenda are supplementary research only. They do not replace or renumber Batches 279–354. Batches 355–361 are complete; the next sequential research batch is **Batch 362 — PR0 transitive test import closure, import-time side effects and environment-loading audit**.


## Batch 355 — PR0 Import Event Caller Attribution, Test Discovery Path Mutations and Runtime Receipt Integrity

- **Document:** [360 — PR0 Import Event Caller Attribution, Test Discovery Path Mutations and Runtime Receipt Integrity](360-pr0-import-event-caller-attribution-test-discovery-path-mutations-and-runtime-receipt-integrity-batch355.md).
- Defines caller attribution levels for CPython cache-miss import events; confirms the event has no caller frame and its filename argument is None in the inspected 3.12.16 C implementation.
- Specifies optional bounded sys._getframe capture, including its own audit event, reentrancy guard, frame redaction and C/native caller limitations.
- Reconciles CPython 3.12.16 TestLoader.discover path insertion with the current workflow command; the tests directory is inserted at sys.path[0] when absent and remains for ordinary directory discovery.
- Corrects Batch 352: tests/subject_topic_benchmark.py line 20 inserts the repository root unconditionally; scripts/audit_engine_dependencies.py remains conditional. Maps bare and package-qualified imports to a runtime alias candidate, not a confirmed duplicate.
- Defines phase-boundary sys.path/sys.modules snapshots, path transition states, event buffer/sequence/overflow rules, parent-side receipt verification and explicit non-attestation limitations.
- Adds CALL001–CALL004, PATH001–PATH007 and RINT001–RINT006 findings plus 24 future acceptance vectors.
- No audit hook, runtime probe, tests, parser, workflow, dependencies, source, database, migration, merge or deployment changes.
- **Next:** Batch 356 — PR0 runtime import receipt end-to-end verification and test-discovery parity plan.


## Batch 356 — PR0 Runtime Import Receipt End-to-End Verification and Test-Discovery Parity Plan

- **Document:** [361 — PR0 Runtime Import Receipt End-to-End Verification and Test-Discovery Parity Plan](361-pr0-runtime-import-receipt-end-to-end-verification-and-test-discovery-parity-batch356.md).
- Defines two runner options and selects a TestProgram-compatible launcher as the preferred parity candidate, preserving one TestLoader.discover call and one suite execution.
- Specifies exact current workflow arguments: start_dir=tests, default test*.py pattern, implicit top-level directory, repository-root cwd and verbosity 2.
- Defines receipt phases from hook installation through discovery, execution and child exit; records bootstrap perturbation and limits event coverage to the confirmed hook boundary.
- Specifies bounded suite enumeration, stable test identity, loader-error handling, TestResult lifecycle counters and result reconciliation.
- Defines same-process module alias verification for bare/package-qualified benchmark imports and path transition classification without over-attributing source lines.
- Adds parent-side verification, Q0–Q4 receipt integrity levels, baseline parity matrix and failure states.
- No runtime experiment, tests, parser, workflow, dependencies, source, database, migration, merge or deployment changes.
- **Next:** Batch 357 — PR0 runtime probe harness bootstrap, audit-hook self-import control and non-invasive receipt capture.


## Batch 357 — PR0 Runtime Probe Harness Bootstrap, Audit-Hook Self-Import Control and Non-Invasive Receipt Capture

- **Document:** [362 — PR0 Runtime Probe Harness Bootstrap, Audit-Hook Self-Import Control and Non-Invasive Receipt Capture](362-pr0-runtime-probe-harness-bootstrap-self-import-control-and-non-invasive-receipt-capture-batch357.md).
- Defines the minimal bootstrap boundary after standard unittest imports and before TestProgram discovery.
- Specifies hook installation/sentinel verification, no-import/no-I/O callback rules, reentrancy guard for sys._getframe and deferred serialization after capture closes.
- Defines bounded event buffering, thread-safe sequence assignment, event-argument normalization, ordered path/finder snapshots and safe sys.modules snapshots.
- Specifies one-call TestLoader subclass and TestResult/TextTestRunner integration while preserving current CLI arguments and TestProgram exit semantics.
- Defines harness self-import attribution and no-network/no-secret subprocess contract. A later workflow review found actions/checkout@v4 persists the read-only GITHUB_TOKEN in local Git config by default; the worker must not see .git or credentials.
- No runtime probe, hook, runner, tests, parser, workflow, dependencies, source, database, migration, merge or deployment changes.
- **Next:** Batch 358 — PR0 runtime probe result schema, event-to-module join and alias confirmation decision rules.


## Batch 358 — PR0 Runtime Probe Result Schema, Event-to-Module Join and Alias Confirmation Decision Rules

- **Document:** [363 — PR0 Runtime Probe Result Schema, Event-to-Module Join and Alias Confirmation Decision Rules](363-pr0-runtime-probe-result-schema-event-to-module-join-and-alias-confirmation-batch358.md).
- Defines normalized import-event and module-observation records, exact-key joins, process/phase binding and event-to-origin verification.
- Distinguishes ModuleSpec.name, ModuleSpec.origin and module.__file__; records that origin/file values are not synchronized and must be compared.
- Defines alias decision rules: same object under two keys is an alias; distinct objects with the same verified source origin confirm duplicate module identities, not exact execution count.
- Handles namespace, built-in, frozen, extension, custom-origin, failed import, cache-hit, importlib API and transient sys.modules patch cases.
- Adds JOIN001–JOIN007, ALIAS001–ALIAS006 and PATH008–PATH009 findings with 15 consistency/acceptance controls.
- No runtime probe, tests, parser, workflow, dependencies, source, database, migration, merge or deployment changes.
- **Next:** Batch 359 — PR0 runtime probe acceptance gate, evidence review checklist and stop/go decision.


## Batch 359 — PR0 Runtime Probe Acceptance Gate, Evidence Review Checklist and Stop/Go Decision

- **Document:** [364 — PR0 Runtime Probe Acceptance Gate, Evidence Review Checklist and Stop/Go Decision](364-pr0-runtime-probe-acceptance-gate-evidence-review-and-stop-go-decision-batch359.md).
- Re-fetches the pinned Git tree: 226 entries, 208 blobs, 64 test Python files, 64 src Python files, 60 engine Python files, no symlink/gitlink entries, and no recursive-tree truncation.
- Audits the current mindloom-tests workflow: unit-tests uses Python selector 3.12, contents/actions read permissions, no GROQ key in that job, separate API import process, and separate migration/live-benchmark jobs.
- Identifies a material credential boundary: actions/checkout@v4 persists GITHUB_TOKEN in local Git config by default unless persist-credentials is disabled. The token is read-only but still a credential visible to a worker that can read .git/config.
- Confirms current unit-test workflow has no explicit network sandbox or unit-tests timeout; dependencies are installed before the test process.
- Records a formal NO-GO for the first runtime probe until exact runtime, .git credential isolation, no-network sandbox, resource bounds, hook/wrapper/parent-verifier checks and explicit owner authorization are satisfied.
- No workflow, runtime probe, tests, parser, source, dependency, database, migration, merge or deployment changes.
- **Next:** Batch 360 — PR0 runtime probe read-only source snapshot, credential separation and sandbox architecture.


## Batch 360 — PR0 Runtime Probe Read-Only Source Snapshot, Credential Separation and Sandbox Architecture

- **Document:** [365 — PR0 Runtime Probe Read-Only Source Snapshot, Credential Separation and Sandbox Architecture](365-pr0-runtime-probe-read-only-source-snapshot-credential-separation-and-sandbox-architecture-batch360.md).
- Defines the parent/child trust boundary: parent retains Git metadata/credentials; child receives only verified read-only source bytes, preinstalled dependencies and bounded output.
- Compares checkout with persist-credentials disabled against parent materialization from immutable Git blobs; selects source-only materialization without .git as preferred.
- Specifies digest-pinned container, network=none, read-only root/source, non-root UID, dropped capabilities, no-new-privileges, cgroup CPU/memory/PIDs, output limits and parent verification.
- Requires static audit of tests for .git/Git CLI, writable-source, environment, network and local-service dependencies before selecting source-only snapshot.
- Adds SBOX001–SBOX012 findings and explicit stop/acceptance gates.
- No workflow, container, Dockerfile, source snapshot, runtime probe, tests, dependencies, source, database, migration, merge or deployment changes.
- **Next:** Batch 361 — PR0 test-suite filesystem, Git-metadata, environment and network dependency audit.


## Batch 361 — PR0 Test-Suite Filesystem, Git-Metadata, Environment and Network Dependency Audit

- **Document:** [366 — PR0 Test-Suite Filesystem, Git-Metadata, Environment and Network Dependency Audit](366-pr0-test-suite-filesystem-git-metadata-environment-and-network-dependency-audit-batch361.md).
- Audits all 67 Python files under tests/: 64 default-pattern test modules and three support modules.
- Finds no direct .git/Git CLI dependency, actual subprocess launch, direct socket/network client or PostgreSQL driver usage in the test Python files; API TestClient use is in-process and external request paths are patched or gated.
- Identifies tracked root inputs required by tests: requirements.txt, render.yaml and optional dependency manifests; recommends full tracked source snapshot without .git.
- Identifies temporary-file/local-SQLite tests and requires bounded TMPDIR, separate output mount and disabled bytecode writes for read-only source.
- Finds transitive import-time dotenv behavior in src/ai_engine.py: load_dotenv() or a fallback .env reader can populate os.environ. The child must have no .env/parent/home credential files and an allowlisted environment.
- Separates unit tests from PostgreSQL migration validation and the live Groq topic-benchmark job.
- No tests, runtime probe, parser, workflow, source, dependency, database, migration, merge or deployment changes.
- **Next:** Batch 362 — PR0 transitive test import closure, import-time side effects and environment-loading audit.


## Batch 362 — PR0 Transitive Test Import Closure and Import-Time Side Effects

- **Document:** [367 — PR0 Transitive Test Import Closure, Import-Time Side Effects and Environment-Loading Audit](367-pr0-transitive-test-import-closure-import-time-side-effects-and-environment-audit-batch362.md).
- Reconciles the 64 default-discovery test modules and three support modules against the pinned recursive tree; separates test-discovery imports from test-execution and separate benchmark/service closures.
- Traces the shared API/AI/orchestrator/router/registry/GlobalCore path and all 25 lazy GlobalCore factory targets, distinguishing module import from factory invocation and handler execution.
- Confirms import-time dotenv loading in src.ai_engine.py; python-dotenv or fallback .env discovery can mutate the process environment. Requires file isolation and pre-start environment allowlisting.
- Confirms src.ai_engine.py attempts graph_spec import at module import; graph_spec imports NumPy/SymPy at top level, while AIEngine catches failures and silently disables graph cleaning. Optional scientific test coverage must explicitly choose the dependency-present or dependency-absent mode.
- Confirms GlobalCore factory closures are lazy; API app construction does not itself instantiate AI/voice/provider clients or make HTTP requests. API CORS origins are read at import.
- Confirms RAG DB path is captured in module-level DEFAULT_DB and RAGKnowledgeBase construction creates directories/SQLite schema; VoiceEngine construction creates audio cache directories. Both paths must be redirected before process start.
- Identifies sys.path mutation in tests.subject_topic_benchmark and scripts.audit_engine_dependencies; requires path-order capture and pinned source precedence.
- Classifies RDKit/ChemPy/Cantera/SciPy/spaCy, pypdf/python-docx, pyBKT/River, Edge-TTS/Piper/Gemini and Groq as lazy execution dependencies, not blanket import-time requirements.
- Adds IMP001–IMP012 findings and a fresh-child runtime import/filesystem/network/process/environment probe design.
- No tests, parser, runtime probe, workflow, dependency, source, database, migration, PR, merge or deployment changes.
- **Next:** Batch 363 — PR0 runtime probe instrumentation design: import, filesystem, network, process and environment evidence.


## Batch 363 — PR0 Runtime Probe Instrumentation Design

- **Document:** [368 — PR0 Runtime Probe Instrumentation Design: Import, Filesystem, Network, Process and Environment Evidence](368-pr0-runtime-probe-instrumentation-import-filesystem-network-process-environment-batch363.md).
- Defines a three-layer model: parent-controlled kernel/container enforcement, parent-side OS telemetry and Python audit-hook context.
- Explicitly rejects Python audit hooks or seccomp as standalone sandbox guarantees; requires mount/network/PID namespaces, read-only root/source, dropped capabilities, no-new-privileges and tested seccomp policy.
- Defines Python audit-event groups for import, file operations, network/DNS, process/thread, SQLite and dynamic/native loading; records event-version and argument-schema limitations.
- Defines parent-owned event schema, redaction, hash-chained receipt, overflow/integrity failure behavior and bounded output.
- Defines negative controls for source writes, outside-root access, network/DNS, exec/fork, allowed threads, RAG SQLite and audio cache.
- Establishes separate P0–P5 probe modes and instrumentation-overhead/fidelity comparison.
- Cites Python 3.12 audit-event documentation, PEP 578, OCI Runtime Specification, Linux seccomp and cgroup v2.
- No instrumentation, runtime probe, tests, workflow, source, dependencies, database, migration, merge or deployment changes.
- **Next:** Batch 364 — PR0 runtime probe policy matrix, OCI profile and negative-control acceptance specification.


## Batch 364 — PR0 Runtime Probe Policy Matrix and OCI Profile

- **Document:** [369 — PR0 Runtime Probe Policy Matrix, OCI Profile and Negative-Control Acceptance Specification](369-pr0-runtime-probe-policy-matrix-oci-profile-and-negative-control-acceptance-batch364.md).
- Converts the test import/filesystem findings into a concrete mount, environment, network, process, dependency and resource policy matrix.
- Confirms full tracked source snapshot is required, excluding .git/.env/untracked files; source/rootfs read-only; TMPDIR only writable; no child output mount for initial probe.
- Pins pre-start RAG DB and audio cache paths; confirms default suite graph execution requires NumPy/SymPy and statistics paths require SciPy, while other scientific/voice/document packages remain separate optional groups.
- Specifies Python 3.12 isolated launch (-I -B) with an explicit verified source-root bootstrap; no inherited PYTHON* configuration or PYTHONPATH.
- Defines external network/DNS denial, host socket absence, exec/fork/clone policy constraints, cgroup resource placeholders and policy-to-event cross-checks.
- Adds NC01–NC12 negative-control acceptance, host preflight and POL001–POL016 findings.
- Explicitly states unsupported host must return NOT_RUN / UNSUPPORTED_HOST, never fall back to unsandboxed Python.
- No OCI profile, runtime, test, dependency lock, source, workflow, database, migration, merge or deployment changes.
- **Next:** Batch 365 — PR0 host capability preflight, runtime compatibility and unsupported-environment decision matrix.


## Batch 365 — PR0 Host Capability Preflight and Runtime Compatibility

- **Document:** [370 — PR0 Host Capability Preflight, Runtime Compatibility and Unsupported-Environment Decision Matrix](370-pr0-host-capability-preflight-runtime-compatibility-and-unsupported-environment-decision-matrix-batch365.md).
- Defines a pre-child host preflight covering Linux/kernel/architecture, OCI runtime, user/mount/PID/network/IPC/cgroup namespaces, cgroup v2 controllers/delegation, seccomp, no-new-privileges, capability drop, read-only mounts and independent telemetry.
- Distinguishes unsupported host features from configuration failures; any mandatory UNSUPPORTED/NOT_EVALUATED result prevents test-child launch.
- Prefers rootless runtime but does not assume rootless implies complete isolation; checks subordinate UID/GID mapping, network egress and delegated controllers.
- Documents rootless cgroup v2 limitation: memory/PID controllers are commonly delegated by default, while CPU/IO may require explicit delegation; controller availability must be checked in the effective subtree.
- Defines Linux-only support boundary; Windows/macOS clients require a separately verified Linux VM/runner, and WSL/remote runtimes are not accepted without the same evidence.
- Adds HST001–HST018 findings and a parent-owned preflight report schema.
- No host probe, container launch, runtime, tests, source, workflow, dependencies, database, migration, merge or deployment changes.
- **Next:** Batch 366 — PR0 Host Preflight Evidence Collection, Rootless/Rootful Runtime Decision and CI Runner Suitability Audit.


## Batch 366 — PR0 Host Preflight Evidence and GitHub Runner Suitability

- **Document:** [371 — PR0 Host Preflight Evidence Collection, Rootless/Rootful Runtime Decision and CI Runner Suitability Audit](371-pr0-host-preflight-evidence-rootless-runtime-and-github-actions-runner-suitability-batch366.md).
- Inspects the exact main-branch workflow files and SHAs: mindloom-tests.yml and engine-dependency-audit.yml.
- Confirms the current unit job uses standard `ubuntu-latest`, installs dependencies online, imports the API before unittest discovery, then runs tests directly on the runner workspace; it has no explicit job timeout or isolated child.
- Separates migration/PostgreSQL, live Groq benchmark and frontend/Playwright jobs from the PR0 Python test child.
- Identifies checkout@v4's default credential persistence in local Git config; requires child to consume a separate source-only snapshot without .git or checkout credentials.
- Identifies floating Python 3.12 patch selection and mutable runner image; requires exact runtime/image receipts.
- Compares rootless Podman, rootless Docker and runc for the actual profile; rejects runtime selection by brand and requires effective cgroup/network/seccomp/telemetry evidence.
- GitHub standard hosted runners are a viable parent-host candidate; ubuntu-slim is rejected for low-level host isolation; no actual host capability has been tested.
- Overall status remains NO_GO / NOT_RUN. No host probe, workflow, container, runtime, source, dependency, database, migration, merge or deployment changes.
- **Next:** Batch 367 — PR0 parent supervisor lifecycle, source snapshot materialization and credential-separation protocol.


## Batch 367 — PR0 Parent Supervisor, Source Snapshot Materialization and Credential Separation

- **Document:** [372 — PR0 Parent Supervisor Lifecycle, Source Snapshot Materialization and Credential-Separation Protocol](372-pr0-parent-supervisor-lifecycle-source-snapshot-materialization-and-credential-separation-batch367.md).
- Defines the parent supervisor state machine from authorization/source acquisition through child execution, receipt verification, artifact publication and cleanup.
- Inspects the pinned recursive Git tree: truncated=false; 226 entries, 208 blobs, 18 directories; no symlinks, submodules, case-fold collisions or unsafe paths; only regular 100644 blobs.
- Records .gitattributes/.gitmodules absence and scans the tracked .env.example template; exact .env is absent and .env.example has blank credential slots plus a public project URL. Refines Batch 364's overly broad "exclude every .env variant" wording: include reviewed tracked .env.example as a template, never activate it.
- Specifies GitHub tree/blob API materialization, raw-byte preservation, Git blob ID + SHA-256 verification, LFS detection, path/mode validation, staging/fsync/atomic rename and read-only mount sealing.
- Defines parent-only contents:read GitHub credential use; child receives no .git, token, credential file, host socket or inherited environment.
- Specifies failure/cancellation/timeout/parent-crash/cleanup behavior and parent-only artifact publication.
- No source snapshot, supervisor, runtime, workflow, tests, dependency lock, database, migration, merge or deployment changes.
- **Next:** Batch 368 — PR0 source snapshot adversarial integrity catalogue and materializer acceptance tests.


## Batch 368 — PR0 Source Snapshot Adversarial Integrity Catalogue

- **Document:** [373 — PR0 Source Snapshot Adversarial Integrity Catalogue and Materializer Acceptance Tests](373-pr0-source-snapshot-adversarial-integrity-catalogue-and-materializer-acceptance-tests-batch368.md).
- Defines 20 tree-response mutations, 14 blob-integrity mutations, six Git LFS/filter cases, ten environment/secret-injection cases, fifteen filesystem race/mode/special-file cases and ten atomic-publication/recovery cases.
- Requires strict tree/blob identity, raw-byte preservation, Git object ID + SHA-256 verification, path/mode parity and zero unresolved LFS/special-file cases.
- Requires two independent clean parent materializations to produce identical canonical manifest digests, with host paths/timestamps excluded.
- Defines no-child-start behavior for any tree/blob/path/env failure and read-only snapshot negative controls.
- No materializer, tests, workflow, source, dependency, runtime, database, migration, merge or deployment changes.
- **Next:** Batch 369 — PR0 parent supervisor fault-injection, crash consistency, cancellation and artifact publication protocol.


## Batch 369 — PR0 Parent Supervisor Fault-Injection and Crash Consistency

- **Document:** [374 — PR0 Parent Supervisor Fault-Injection, Crash Consistency, Cancellation and Artifact Publication Protocol](374-pr0-parent-supervisor-fault-injection-crash-consistency-cancellation-and-artifact-publication-batch369.md).
- Defines parent write-ahead journal with durable intent/completion records and hash-chain integrity.
- Establishes at-most-once child launch per run ID; ambiguous start after supervisor crash is INCOMPLETE and never automatically relaunched under the same ID.
- Specifies concurrent bounded stdout/stderr/telemetry draining, output caps, backpressure and event-loss failure.
- Requires monotonic deadlines, graceful stop then whole-cgroup/container kill, cgroup-empty verification, separate OOM classification and cancellation cleanup.
- Defines fsync + same-filesystem atomic no-overwrite artifact publication, directory fsync, GitHub artifact identity/retention and ambiguous upload reconciliation.
- Adds FI01–FI24 fault-injection cases and SUP011–SUP026 findings.
- No supervisor, workflow, runtime, tests, dependencies, source, database, migration, merge or deployment changes.
- **Next:** Batch 370 — PR0 end-to-end supervisor acceptance matrix, run identity, concurrency and reproducibility contract.


## Batch 370 — PR0 End-to-End Acceptance, Run Identity, Concurrency and Reproducibility

- **Document:** [375 — PR0 End-to-End Supervisor Acceptance Matrix, Run Identity, Concurrency and Reproducibility Contract](375-pr0-end-to-end-supervisor-acceptance-run-identity-concurrency-and-reproducibility-contract-batch370.md).
- Consolidates all previous sandbox/materializer/supervisor work into E00–E15 end-to-end acceptance stages.
- Separates deterministic request_key, unique run_id and per-launch execution_nonce; parent-side lease is authoritative for duplicate launch protection.
- Documents GitHub Actions concurrency semantics as scheduler behavior only, not an exactly-once lock.
- Defines runtime test inventory: 64 test modules, three support modules, dynamic regression test ID capture and exact terminal outcomes for every test.
- Defines reproducibility tiers R0–R5; requires source/environment/discovery/outcome/policy parity before claiming reproducibility while separating run-specific timing/PID/event-order fields.
- Defines canonical parent-owned report schema and NO-GO to GO transition; current state remains NO_GO / NOT_RUN.
- Cites RFC 8785 JCS, Python 3.12 unittest, GitHub Actions concurrency, subprocess, cgroup v2 and Linux filesystem durability.
- No supervisor, workflow, runtime, test, source, dependency, database, migration, merge or deployment changes.
- **Next:** Batch 371 — PR0 test nondeterminism inventory, hermetic fixture boundaries and deterministic execution contract.


## Batch 371 — PR0 Test Nondeterminism and Hermetic Fixture Audit

- **Document:** [376 — PR0 Test Nondeterminism Inventory, Hermetic Fixture Boundaries and Deterministic Execution Contract](376-pr0-test-nondeterminism-inventory-hermetic-fixtures-and-deterministic-execution-contract-batch371.md).
- Performs a lexical sweep across all 64 test modules and targeted source inspection of clock, set iteration, dynamic tests, optional adapters, temp files, SQLite, voice caches, environment patches and TestClient threading.
- Finds no direct random/UUID/secrets/OS entropy, sleep, subprocess launch or direct socket/network client calls in test modules; this is a static lexical result, not a runtime guarantee.
- Identifies the 30-second UTC expiry timestamp assertion, two set-iteration sources, 200 deterministic dynamically generated regression methods, environment-dependent chemistry/library readiness paths and symlink-test skip behavior.
- Confirms FastAPI TestClient may create internal worker threads; seccomp must not blindly deny clone/clone3 without measured compatibility.
- Defines deterministic profile requirements: pinned image/dependencies, UTC/locale, fixed hash seed, serial unittest, per-run RAG/audio paths, test ID inventory, provider mocks and no-network enforcement.
- No tests, source, dependencies, runtime, workflow, database, migration, merge or deployment changes.
- **Next:** Batch 372 — PR0 hermetic test fixture and shared-state isolation matrix.


## Batch 372 — PR0 Hermetic Test Fixture and Shared-State Isolation Matrix

- **Document:** [377 — PR0 Hermetic Test Fixture and Shared-State Isolation Matrix](377-pr0-hermetic-test-fixture-and-shared-state-isolation-matrix-batch372.md).
- Audits fixture lifecycle across all 64 test modules: 13 TestClient constructions in seven modules, 23 TemporaryDirectory constructions in ten modules, four setUp-owned temp fixtures with tearDown, and seven addCleanup calls.
- Identifies setUp-failure cleanup risk for TemporaryDirectory fixtures; recommends registering cleanup immediately after allocation.
- Defines lifecycle verification for TestClient portals/threads, environment patches, sys.modules fakes, sys.path changes and API cached factories.
- Reconciles explicit RAG DB fixtures with subject-engine routes that use the shared default DB; requires unique MINDLOOM_RAG_DB per run and post-run SQLite/WAL/SHM cleanup.
- Specifies audio cache cleanup, per-test fixture ownership, serial execution and no parallelization until process-global state is isolated.
- Adds FIX001–FIX015 fixture/state-leak findings.
- No tests, source, runtime, workflow, dependencies, database, migration, merge or deployment changes.
- **Next:** Batch 373 — PR0 test order-dependence, state-leak detection and serial-to-parallel readiness protocol.


## Batch 373 — PR0 Test Order-Dependence and State-Leak Protocol

- **Document:** [378 — PR0 Test Order-Dependence, State-Leak Detection and Serial-to-Parallel Readiness Protocol](378-pr0-test-order-dependence-state-leak-detection-and-parallel-readiness-protocol-batch373.md).
- Defines module/method order permutations in fresh child processes and per-test state snapshots for environment, sys.modules, sys.path, API caches, file descriptors, threads, SQLite and temp paths.
- Identifies stateful hotspots: shared RAG DB, module-level FastAPI app, cached API factories, environment/sys.modules patches, sys.path mutation and optional dependency branches.
- Requires canonical, reverse and deterministic shuffled runs with per-TestCase outcome comparison; raw event timestamps/PIDs/order are not compared byte-for-byte.
- Keeps in-process parallelism NO-GO; process-level sharding requires per-worker DB/audio/TMP paths, cgroups, telemetry and identical serial outcomes.
- Adds ORD001–ORD016 order/state/parallel findings and source-blob evidence for the RAG WAL lifecycle, import-time API configuration, cached factories, unclosed TestClient constructions, set-based subtest ordering and sys.path mutations.
- No tests, source, runtime, workflow, dependencies, database, migration, merge or deployment changes.
- **Next:** Batch 374 — PR0 runtime test result schema, flaky-test triage and failure attribution protocol.


## Batch 374 — PR0 Runtime Test Results, Flaky Triage and Failure Attribution

- **Document:** [379 — PR0 Runtime Test Result Schema, Flaky-Test Triage and Failure Attribution Protocol](379-pr0-runtime-test-result-schema-flaky-triage-and-failure-attribution-protocol-batch374.md).
- Defines per-TestCase and suite result schemas based on Python 3.12 TestResult callbacks, including subTest, setup/teardown/cleanup and duration.
- Establishes terminal outcomes and strict failure precedence: integrity/policy, infrastructure, timeout/OOM/cancellation, environment, test regression, then PASS.
- Defines stable failure fingerprints with run-specific noise and secrets excluded.
- Specifies flaky-test diagnosis across independent same-input runs; no automatic retries, no overwriting the first failure, and quarantine cannot convert a required test into PASS.
- Defines skip/expected-failure policy and RES001–RES010 / FLK001–FLK007 findings.
- No tests, source, runtime, workflow, dependencies, database, migration, merge or deployment changes.
- **Next:** Batch 375 — PR0 final evidence report, consolidated Go/No-Go gate and research-to-implementation handoff.


## Batch 375 — PR0 Final Evidence Report and Consolidated Go/No-Go Handoff

- **Document:** [380 — PR0 Final Evidence Report, Consolidated Go/No-Go Gate and Research-to-Implementation Handoff](380-pr0-final-evidence-report-consolidated-go-no-go-gate-and-research-to-implementation-handoff-batch375.md).
- Consolidates the PR0 source snapshot, materializer, sandbox, host preflight, supervisor, test determinism, fixture isolation, order-dependence and result-schema evidence across Documents 365–379.
- Separates four independent approvals: architecture review, implementation approval, runtime execution authorization and production integration approval.
- Records 17 open blockers, including missing materializer/supervisor implementation, unpinned OCI/runtime/dependencies, no host preflight, no conformance child, no runtime discovery/test receipt and no reproducibility evidence.
- Defines G0–G7 gates from documentation review through production integration; implementation and runtime execution remain unauthorized.
- Specifies a bounded PR0 tooling handoff that does not modify MindLoom product engines, tests, dependencies or workflows until separately approved.
- **Next:** Batch 376 — PR0 owner decision register reconciliation and architecture approval readiness audit.


## Batch 375 — Current-Main Delta and Unittest Collection Gap

- **Document:** [380 — PR0 Current-Main 36-Commit Delta Audit and Unittest Collection Gap](380-pr0-current-main-36-commit-delta-audit-and-unittest-collection-gap-batch375.md).
- Re-pins current main to 9fc8cbb210a758fcd88481487e007f64ad81f6ac and tree a14be715cb0614d1564bf00812a373df8ab0809e; the previous 58b2f5a baseline remains historical.
- Compares 36 commits / 11 changed paths and updates the current source tree to 227 entries, 209 blobs, 18 directories and 65 test modules.
- Finds ten top-level test functions across test_ai_engine_generation_retry.py (six) and test_model_output_budgets.py (four) that are not collected by the current python -m unittest discover workflow.
- Audits new AI lesson prompt/validator mismatch, duplicated intent guidance, character-based token estimation, non-finite Retry-After handling and provider-message redaction.
- Clarifies that previous 64-module inventories and 58b2f tree counts remain correct only for their historical pinned commit.
- No tests, source, workflow, dependency, runtime, database, migration, merge or deployment changes.
- **Next:** Batch 376 — PR0 current-main test collection reconciliation and source-baseline documentation refresh.


## Batch 376 — PR0 Owner Decision Register Reconciliation and Approval Readiness

- **Document:** [381 — PR0 Owner Decision Register Reconciliation and Architecture Approval Readiness Audit](381-pr0-owner-decision-register-reconciliation-and-approval-readiness-audit-batch376.md).
- Re-fetches canonical Document 238, final decision pack 266, detailed identity specification 226, D-03 conflict audit 306, D-14 approval audit 319, handoff checklist 320 and raw inventory decision map 327.
- Confirms D-01–D-14 remain PENDING; architecture remains NOT FROZEN; no owner approval is inferred from continued research.
- Reconciles the D-03 contradiction: Document 226 examples use physics:linear_kinematics / shared:safe_arithmetic, while Documents 238/266/305 recommend subject:physics:linear_kinematics / shared:shared:safe_arithmetic. Options A/B/C remain unselected.
- Identifies PR0 scope expansion: original PR0 is report-only CCM/static inventory and import/determinism tests; later Documents 360–380 add materializer, supervisor, OCI sandbox and runtime test probe.
- Recommends separating original PR0-CCM from additional PR0-VERIFY infrastructure; both remain unauthorized pending explicit scope approval.
- Defines what can be reported as raw source facts while decisions remain pending; canonical IDs/digests and product behavior must not be guessed.
- **Next:** Batch 382 — D-05 JSON Schema 2020-12, OpenAPI dialect and Pydantic projection compatibility audit.


## Batch 377 — D-03 Capability Identity Grammar Cross-Layer Compatibility

- **Document:** [382 — D-03 Capability Identity Grammar: Cross-Layer Compatibility, Collision and Migration Proofs](382-d03-capability-identity-grammar-cross-layer-compatibility-collision-and-migration-proof-batch377.md).
- Reconciles Options A/B/C against current source: capability_catalog.py emits two-segment subject:capability and shared:capability IDs, while GlobalCore, QuestionRouter, Validator, API and frontend still use structured subject plus bare capability or subject-only requests.
- Confirms D-03 remains PENDING; current catalogue output is not owner approval and must not be treated as end-to-end canonical identity.
- Defines semantic tuple (scope, subject_id|null, capability_id, contract_version), namespace collision cases, aliases, malformed identity vectors and additive migration/rollback requirements.
- Records D-02 retrieval alias, D-04 subject alias and D-06 JCS dependencies; no ID migration or cross-layer code change.
- **Next:** Batch 378 — D-04 SubjectRegistry canonicalization, alias resolution and Unicode/case boundary proofs.


## Batch 378 — D-04 SubjectRegistry Canonicalization and Alias Boundary Audit

- **Document:** [383 — D-04 SubjectRegistry Canonicalization, Alias Resolution and Unicode/Case Boundary Proofs](383-d04-subject-registry-canonicalization-alias-resolution-and-unicode-boundary-proofs-batch378.md).
- Reconciles 25 canonical engine IDs, two global-AI subjects and 19 GlobalCore aliases against QuestionRouter, API validation, frontend and persistence payload.
- Finds layer mismatch: GlobalCore accepts all 19 aliases; QuestionRouter only allows math and contains an unreachable geo normalization branch; API regex accepts canonical IDs only; frontend exposes 14/25 engines; persistence writes canonical subject or general.
- Defines ASCII canonical-ID and exact-alias policy proposals, Unicode/confusable boundaries, a versioned SubjectRegistry model and 20 resolver test scenarios.
- D-04 remains PENDING; no registry, API, UI, persistence, tests or migrations changed.
- **Next:** Batch 379 — D-01 CapabilitySpec and Pydantic input/output contract coverage audit.


## Batch 379 — D-01 CapabilitySpec and Pydantic Input/Output Contract Coverage Audit

- **Document:** [384 — D-01 CapabilitySpec and Pydantic Input/Output Contract Coverage Audit](384-d01-capabilityspec-pydantic-input-output-contract-coverage-audit-batch379.md).
- Re-fetches all 25 subject engine modules, CapabilitySpec, EngineCapability, shared 31-capability registration, catalogue, validator, API models and dependency declaration.
- Confirms 0/58 explicit capability-level Pydantic input-model refs and 0/58 output-model refs in the audited declarations; the three global EngineCapability tools also have no model refs.
- CapabilitySpec has only ID/description/loader/required_fields/version; EngineCapability has field-name tuples only. Execution boundaries check required-key presence and shallow output shape; handlers contain distributed manual validation.
- CapabilityCatalog explicitly emits field_types=not_declared and output_schema.type=not_declared. API BaseModels are transport-level, not capability contracts.
- Defines strict input/output model requirements, validation/serialization schema projection, version separation and S01–S16 acceptance gates; no model code or dependencies added.
- D-01 remains PENDING.
- **Next:** Batch 380 — D-01 input/output schema design patterns and domain-specific validation boundaries.


## Batch 380 — D-01 Input/Output Schema Patterns and Domain Validation Boundaries

- **Document:** [385 — D-01 Input/Output Schema Design Patterns and Domain-Specific Validation Boundaries](385-d01-input-output-schema-patterns-and-domain-validation-boundaries-batch380.md).
- Defines V0–V7 responsibility separation: raw JSON boundary, structural input model, semantic/domain validation, policy/resource admission, handler, output model, independent verification and display policy.
- Specifies strict required/optional/null/default semantics, field constraints, domain validators, discriminated distribution/hypothesis models, output unions, verification envelopes and stable errors.
- Maps schema families across all 58 declarations and three shared tools; keeps structural validity separate from scientific/legal/clinical truth and oracle assurance.
- Defines Pydantic validation/serialization JSON Schema projection, dialect/version pinning, golden-vector and no-eager-heavy-import requirements.
- D-01 remains PENDING; no model code, schema, test or dependency change.
- **Next:** Batch 381 — D-01 58-capability input/output model coverage blueprint and schema golden-vector strategy.


## Batch 381 — D-01 58-Capability Input/Output Model Coverage Blueprint

- **Document:** [386 — D-01 58-Capability Input/Output Model Coverage Blueprint and Schema Golden-Vector Strategy](386-d01-58-capability-input-output-model-coverage-blueprint-and-schema-golden-vectors-batch381.md).
- Maps all 27 direct declarations, 31 shared registrations and three global tools to required fields, input model patterns, semantic gates, output model patterns and assurance dependencies.
- Separates source-declared required fields from optional/default behavior discovered in handlers; includes XOR, discriminated-union, bounded-array, scientific parser, date, finance and unit-sensitive patterns.
- Defines reviewed golden-vector identity, input/output schema comparison, cross-layer parity and S01–S16-style coverage gates; identifies a critical ohms_law declaration/handler contradiction (all three required by executor, exactly two accepted by handler) plus its validator allowlist gap.
- D-01 remains PENDING; route dispositions unchanged.
- **Next:** Batch 382 — D-05 JSON Schema 2020-12, OpenAPI dialect and Pydantic projection compatibility audit.


## Batch 381 — D-01 58-Capability Input/Output Model Coverage and Schema Golden Vectors

- **Document:** [386 — D-01 58-Capability Input/Output Model Coverage Blueprint and Schema Golden-Vector Strategy](386-d01-58-capability-input-output-model-coverage-and-schema-golden-vectors-batch381.md).
- Defines 61 contract identities: 58 subject capabilities plus three global tools; minimum coverage is 61 input and 61 output model references.
- Provides a complete per-capability input/output model-family and semantic-validation blueprint across all 25 subjects; exact fields remain source-reconciliation facts, not guessed schema.
- Defines G0–G9 golden-vector evidence classes, minimum structural vector dimensions, independent oracle separation and schema projection receipts.
- Separates transport, structural, semantic, admission, execution, output, verification and display errors.
- Adds COV01–COV16 release gates; D-01 remains PENDING owner approval.
- No models, schema files, fixtures, tests, dependencies, source, API, database, migration, PR, merge or deployment changed.
- **Next:** Batch 382 — D-01 exact handler payload/output reconciliation for the 58 capabilities and three global tools.


## Batch 382 — D-01 Exact Handler Payload/Output Reconciliation

- **Document:** [387 — D-01 Exact Handler Payload/Output Reconciliation for 58 Capabilities and Three Global Tools](387-d01-exact-handler-payload-output-reconciliation-batch382.md).
- Reconciles all 58 subject capability declarations and three global tools against actual handler reads, required_fields, defaults, coercions, bounds, conditional branches and success/error output shapes.
- Identifies important declaration/handler gaps: Ohm's law requires all three keys but exactly two non-null; probability_distribution has operation-specific x/q; hypothesis_test has 12 branch-specific payloads; Chemistry reaction backend output differs; English NLP has fallback output union.
- Records exact source blob evidence and 31 shared-handler contracts; confirms that required_fields is not a full typed schema.
- D-01 remains PENDING. No models, schemas, fixtures, tests, dependencies, source, API, database, migration, PR, merge or deployment changed.
- **Next:** Batch 383 — D-01 distribution/hypothesis branch contracts and global graph input/output boundary audit.


## Batch 383 — D-01 Distribution/Hypothesis Branch Contracts and Global Graph Boundary

- **Document:** [388 — D-01 Distribution/Hypothesis Branch Contracts and Global Graph Input/Output Boundary Audit](388-d01-distribution-hypothesis-branch-contracts-and-global-graph-boundary-audit-batch383.md).
- Enumerates all 16 SciPy distribution families, 10 allowed operations, family-specific parameters/bounds, operation compatibility and scalar/vector/moment/interval output unions.
- Enumerates all 12 hypothesis-test branches, exact branch fields, optional defaults, statistic output keys, CI branches and handler-level coercion gaps.
- Audits graph_spec, graph_lesson and EngineRegistry: graph expressions are filtered to a constrained language but pass through SymPy parse_expr and lambdify.
- Records BLOCKER findings because official SymPy documentation states parse_expr uses eval and lambdify uses exec; graph path cannot be represented as a non-executing parser until replaced or separately isolated/reviewed.
- D-01 remains PENDING. No models, schemas, fixtures, tests, source, dependencies, database, migration, PR, merge or deployment changed.
- **Next:** Batch 384 — D-01 schema compatibility, legacy coercion migration and runtime enforcement boundary.


## Batch 384 — D-01 Contract Scope Correction and Runtime Enforcement Migration

- **Document:** [389 — D-01 Contract Scope Correction, Legacy-Coercion Migration and Runtime Enforcement Boundary](389-d01-contract-scope-correction-compatibility-migration-and-runtime-enforcement-boundary-batch384.md).
- Corrects the D-01 contract universe from the earlier 61-row subtotal to 111 identities: 50 inherited base capabilities (25 × domain_query/knowledge_search), 58 custom subject capabilities and 3 global tools.
- Establishes 222 contract-to-model references (111 input + 111 output); model classes may be reused only when exact schema equivalence is proven.
- Audits the runtime path: required-key presence checks, incomplete QuestionRouter map, declaration-only catalogue, plan hash check without payload schema validation, and incomplete OutputValidator parity.
- Finds 36/58 custom subject capability identities absent from QuestionRouter's static map; all 31 shared-handler capabilities are absent from OutputValidator's allowlist; knowledge_search is mapped for 22 subjects but absent from output validation.
- Identifies ohms_law as currently unroutable through the LLM path because all three keys must be present, exactly two must be non-null, and router grounding rejects null.
- Defines per-field legacy coercion classes, V0/V1/V2 contract migration, shadow validation, compatibility adapters, typed enforcement sequence and release gates CMP01–CMP18.
- No source code, models, schemas, fixtures, tests, dependencies, API, database, migration, PR, merge or deployment changed.
- **Next:** Batch 385 — D-01 full 111-identity contract inventory, shared-model reuse proof and router/validator parity closure plan.


## Batch 385 — D-01 Full 111-Identity Inventory and Router/Validator Parity

- **Document:** [390 — D-01 Full 111-Identity Contract Inventory, Shared-Model Reuse Proof and Router/Validator Parity Closure Plan](390-d01-111-identity-contract-inventory-model-reuse-and-router-validator-parity-batch385.md).
- Enumerates 50 inherited base contracts (25 subjects × domain_query/knowledge_search), 27 direct custom declarations, 31 shared-handler registrations and three global tools.
- Confirms the 111 identity / 222 model-reference coverage target and permits model-class reuse only after structural and semantic equivalence proof.
- Reconciles current QuestionRouter map: 22/58 custom IDs mapped, 36 missing; domain_query mapped for 25, knowledge_search for 22.
- Reconciles OutputValidator: 19 IDs (domain_query +18 custom); 16 custom IDs intersect router, six router-only, two validator-only; all 31 shared custom capabilities and all 25 knowledge_search identities absent.
- Proposes one immutable contract registry as the sole source for router, planner, orchestrator, GlobalCore, EngineRegistry and OutputValidator.
- No registry code, models, fixtures, tests, source, dependencies, API, database, migration, PR, merge or deployment changed.
- **Next:** Batch 386 — D-01 contract registry canonical record schema, immutable snapshot and digest design.


## Batch 386 — D-01 Canonical Contract Records and Immutable Snapshot Design

- **Document:** [391 — D-01 Canonical Contract Record Schema, Immutable Snapshot and Digest Design](391-d01-canonical-contract-record-immutable-snapshot-and-digest-design-batch386.md).
- Defines canonical subject/global contract IDs and record groups for identity, ownership, engine/handler provenance, input/output models, semantic validation, routing, authorization, admission/resource, verification, display, compatibility, dependencies and evidence.
- Defines model, contract, subject-manifest, registry-snapshot, runtime-build and execution-receipt digest layers.
- Separates the existing Python sorted-JSON catalogue hash from any future RFC 8785 JCS digest; JCS remains pending D-06 approval and RFC test vectors.
- Specifies immutable snapshot build/activation, per-request generation pinning, stale-plan rejection, cache keys and multi-worker digest consistency.
- No registry code, models, canonicalizer, tests, dependencies, API, database, migration, PR, merge or deployment changed.
- **Next:** Batch 387 — D-01 canonicalization test vectors, digest compatibility and snapshot failure/recovery state machine.


## Batch 387 — D-01 Canonicalization Vectors and Snapshot Recovery State Machine

- **Document:** [392 — D-01 Canonicalization Test Vectors, Digest Compatibility and Snapshot Failure/Recovery State Machine](392-d01-canonicalization-vectors-and-snapshot-recovery-state-machine-batch387.md).
- Defines separate legacy Python sorted-JSON and proposed RFC 8785 JCS algorithm IDs; includes 20 MindLoom-specific JCS vector classes and official RFC Appendix B/C/G conformance requirements.
- Defines canonicalization rejection behavior for duplicate keys, non-finite numbers, invalid Unicode, precision and digest mismatch.
- Adds snapshot states/transitions, atomic activation, crash recovery, worker digest consistency, in-flight request pinning, stale-plan rejection and revocation behavior.
- No canonicalizer, registry code, fixtures, tests, dependencies, source, API, database, migration, PR, merge or deployment changed.
- **Next:** Batch 388 — D-01 registry static declaration format, model symbol resolution and lazy-import safety.


## Batch 388 — D-01 Static Contract Declarations and Lazy-Import Safety

- **Document:** [393 — D-01 Registry Static Declaration Format, Model Symbol Resolution and Lazy-Import Safety](393-d01-static-contract-declarations-model-symbol-resolution-and-lazy-import-safety-batch388.md).
- Audits top-level imports across all 25 subject engines and core registry modules; confirms current declaration modules are lightweight and scientific dependencies are generally lazy.
- Identifies graph_lesson/graph_spec and symbolic_math_executor as heavy top-level import modules that must remain behind handler execution.
- Defines static code-owned model symbol mapping, no request-controlled import paths, schema package purity, declaration ownership across CapabilitySpec/shared registrations/EngineCapability, and build/runtime import safety checks.
- No registry/model code, tests, dependencies, API, database, migration, PR, merge or deployment changed.
- **Next:** Batch 389 — D-01 static declaration source-of-truth mapping and 111-identity build-time reconciliation algorithm.


## Batch 389 — D-01 Static Declaration Source Mapping and 111-Identity Reconciliation

- **Document:** [394 — D-01 Static Declaration Source Mapping and 111-Identity Build-Time Reconciliation Algorithm](394-d01-static-declaration-source-mapping-and-111-identity-build-reconciliation-batch389.md).
- Defines the four source owners: 50 inherited base identities, 27 direct CapabilitySpec declarations, 31 shared registration rows and three global EngineCapability records.
- Specifies build-time AST extraction, identity assembly, duplicate/ownership checks, cross-layer parity, metadata binding and deterministic registry output.
- Adds per-subject count matrix and REG001–REG018 reconciliation findings.
- Separates static source proof from isolated runtime manifest smoke and handler execution tests.
- Confirms ContractRegistry is a derived immutable aggregate, not a fourth handwritten capability list.
- No parser, registry code, models, tests, dependencies, API, database, migration, PR, merge or deployment changed.
- **Next:** Batch 390 — D-01 registry record schema validation, cross-reference integrity and model reuse equivalence rules.


## Batch 390 — D-01 Registry Record Integrity and Model Reuse Equivalence

- **Document:** [395 — D-01 Registry Record Validation, Cross-Reference Integrity and Model Reuse Equivalence Rules](395-d01-registry-record-validation-cross-reference-integrity-and-model-reuse-equivalence-batch390.md).
- Defines record validation layers R0–R9 and identity/source/model/validator/policy/lifecycle invariants.
- Specifies cross-reference integrity across model schemas, semantic validators, route/auth/admission/verification/display policies, dependency profiles and source hashes.
- Defines E0 primitive, E1 structural and E2 full semantic model equivalence; schema digest equality alone cannot prove domain equivalence.
- Adds REF001–REF020 blocker findings and registry COMPLETE/PARTIAL/FAILED/NOT_RELEASEABLE semantics.
- No registry implementation, models, validators, tests, dependencies, API, database, migration, PR, merge or deployment changed.
- **Next:** Batch 391 — D-01 contract registry validation error taxonomy, deterministic diagnostics and safe failure mapping.


## Batch 391 — D-01 Deterministic Diagnostics and Safe Failure Mapping

- **Document:** [396 — D-01 Contract Registry Validation Error Taxonomy, Deterministic Diagnostics and Safe Failure Mapping](396-d01-registry-error-taxonomy-deterministic-diagnostics-and-safe-failure-mapping-batch391.md).
- Defines severity/status, stable source/identity/model/policy/input/execution/output/verification/snapshot error namespaces and deterministic ordering/deduplication.
- Specifies root-cause grouping, safe public error envelope, retryability/idempotency rules, redaction and separate internal diagnostics.
- Defines PARTIAL inventory as inspectable but non-executable.
- No validator/error implementation, tests, models, dependencies, API, database, migration, PR, merge or deployment changed.
- **Next:** Batch 392 — D-01 contract-specific semantic validator interface, pure validation rules and error-path contract.


## Batch 392 — D-01 Semantic Validator Interface and Pure Validation Rules

- **Document:** [397 — D-01 Contract-Specific Semantic Validator Interface, Pure Validation Rules and Error-Path Contract](397-d01-semantic-validator-interface-pure-rules-and-error-path-contract-batch392.md).
- Separates transport, Pydantic structural validation, normalization, pure semantic validation, external preflight, admission, handler execution, output validation, independent verification and display.
- Defines deterministic validator callable/result, immutable context, JSON Pointer-like field paths, issue ordering and bounded pure-validation rules.
- Maps validator responsibilities across 50 inherited, 27 direct, 31 shared and three global identities.
- Keeps graph_engine blocked pending removal/review of the SymPy eval/exec path; separates external parser preflight from pure validators.
- No validators, models, tests, dependencies, source, API, database, migration, PR, merge or deployment changed.
- **Next:** Batch 393 — D-01 field-level numeric precision, units, coercion and default provenance matrix.


## Batch 393 — D-01 Numeric Precision, Units, Coercion and Default Provenance

- **Document:** [398 — D-01 Field-Level Numeric Precision, Units, Coercion and Default Provenance Matrix](398-d01-field-level-numeric-precision-units-coercion-and-default-provenance-batch393.md).
- Defines N0–N7 numeric categories for exact integers, finite measurements, probabilities, ratios, decimal money, exact rationals, vectors and display numbers.
- Maps SI and domain units across direct scientific and shared engineering capabilities; identifies missing currency/period metadata.
- Confirms DCF discount_rate is a decimal fraction per period (not a percent divided by 100), D'Hondt/largest remainder use exact integer arithmetic and input-order tie-breaks, and shared numeric handlers reject bool.
- Documents legacy numeric-string/string coercions, bool gaps, default provenance, output rounding inconsistencies and decimal-money precision concerns.
- No models, validators, source, tests, dependencies, API, database, migration, PR, merge or deployment changed.
- **Next:** Batch 394 — D-01 field-level string, date, enum, array/matrix and parser-grammar contract matrix.


## Batch 394 — D-01 String, Date, Enum, Array/Matrix and Parser Grammar Contracts

- **Document:** [399 — D-01 Field-Level String, Date, Enum, Array/Matrix and Parser-Grammar Contract Matrix](399-d01-string-date-enum-array-matrix-and-parser-grammar-contract-matrix-batch394.md).
- Maps text normalization/limits, enums, date parsing, array/matrix cardinality and expression grammars across the 111 identities.
- Finds chronology/timeline use date.fromisoformat with length checks rather than exact YYYY-MM-DD; Python 3.11+ accepts basic and ISO week dates, so V1 needs a canonical format.
- Records Python static-analysis and ICT AST caps checked after parse, recursive grammar bounds and graph parse_expr/lambdify eval/exec blocker.
- Defines nested object, array ordering, date, Unicode and parser acceptance gates.
- No models, validators, source, tests, dependencies, API, database, migration, PR, merge or deployment changed.
- **Next:** Batch 395 — D-01 output model union, error variant and serialization contract for all 111 identities.


## Batch 395 — D-01 Output Model Unions and Serialization Contract

- **Document:** [400 — D-01 Output Model Union, Error Variant and Serialization Contract for All 111 Identities](400-d01-output-model-unions-error-variants-and-serialization-contract-batch395.md).
- Defines output layers: handler result, subject/global execution envelope, OutputValidator receipt, ExecutionOrchestrator result and lesson/API display projection.
- Maps output model unions for 50 inherited, 27 direct, 31 shared and three global identities.
- Identifies strict-bool mismatch in EngineRegistry, dynamic Chemistry/English/Statistics/Python output variants and nullable fields.
- Finds OutputValidator's 10,000 list cap conflicts with Statistics handlers accepting up to 100,000 modes/table rows; categorical_crosstab can theoretically materialize 100 million cells; DNA/RAG/graph outputs lack total byte caps.
- No output models, serializers, validators, source, tests, dependencies, API, database, migration, PR, merge or deployment changed.
- **Next:** Batch 396 — D-01 output complexity budgets, streaming/truncation semantics and bounded materialization design.


## Batch 396 — D-01 Output Complexity Budgets and Bounded Materialization

- **Document:** [401 — D-01 Output Complexity Budgets, Streaming/Truncation Semantics and Bounded Materialization Design](401-d01-output-complexity-budgets-streaming-truncation-and-bounded-materialization-batch396.md).
- Defines per-contract OutputBudget fields for bytes, strings, arrays, matrices, depth, graph points/steps, retrieval passages, findings, memory and serialization time; values remain UNMEASURED pending profiling.
- Quantifies 100-million-cell worst-case dense crosstab, 100k Statistics result lists, ~6m DNA transform characters, up to 30 large retrieval passages and unbounded static-analysis findings.
- Defines safe sparse crosstab, pagination, explicit truncation/completeness, sequence chunking, bounded findings, graph payload de-duplication and streaming requirements.
- No implementation, models, endpoints, tests, dependencies, API, database, migration, PR, merge or deployment changed.
- **Next:** Batch 397 — D-01 output verification receipt, evidence provenance and display-gate contract.


## Batch 397 — D-01 Output Verification Receipt, Provenance and Display Gates

- **Document:** [402 — D-01 Output Verification Receipt, Evidence Provenance and Display-Gate Contract](402-d01-output-verification-receipt-evidence-provenance-and-display-gate-contract-batch397.md).
- Separates output schema/semantic validation, deterministic recomputation, independent oracle, authoritative evidence and qualified human review.
- Defines A0–A3 assurance, I0–I5 independence, immutable receipt fields and display decisions DISPLAY_VERIFIED / DISPLAY_WITH_WARNING / DISPLAY_RETRIEVAL_ONLY / HUMAN_REVIEW / WITHHOLD.
- Maps verification/display requirements across 50 inherited, 27 direct, 31 shared and three global identities.
- Confirms current OutputValidator reports independent_truth_verification=false on all paths; safe_arithmetic reuses the same executor; symbolic_math only checks a verification string; no-evidence retrieval is ok=true and requires retrieval-only display.
- No verifier, UI, model, source, test, dependency, API, database, migration, PR, merge or deployment changes.
- **Next:** Batch 398 — D-01 end-to-end contract enforcement placement, request/response sequence and bypass analysis.


## Batch 398 — D-01 End-to-End Enforcement Placement and Bypass Analysis

- **Document:** [403 — D-01 End-to-End Contract Enforcement Placement, Request/Response Sequence and Bypass Analysis](403-d01-end-to-end-contract-enforcement-sequence-and-bypass-analysis-batch398.md).
- Maps the exact /api/lesson path from LessonRequest → QuestionRouter → subject override → TaskPlanner → ExecutionOrchestrator → GlobalCore/EngineRegistry → OutputValidator → AIEngine → lesson response.
- Finds that explicit subject selection overwrites custom capability routing with domain_query; no-matching capability becomes a general AI lesson fallback; format_engine_context trusts display_allowed without a verification receipt.
- Confirms the main lesson path does not call ClaimEvidenceAuditor, EvidenceVerifier or TrustedSourceRetriever; local-note grounding is lexical only, _NOTES_REQUIRED is not enforced, and factual generation may proceed without notes as ungrounded.
- Identifies direct internal bypass surfaces in GlobalCore.route, DemandDrivenSubjectEngine.execute and EngineRegistry.execute; requires defense-in-depth gates.
- **Corrects Batch 388:** api/index.py imports AIEngine; ai_engine.py imports graph_spec at module load; graph_spec imports NumPy and SymPy. The full API cold-start path can therefore load heavy packages before handler execution. Correction appended to Document 393.
- No middleware, models, source, tests, dependencies, API, database, migration, PR, merge or deployment changed.
- **Next:** Batch 399 — D-01 per-intent fallback policy, capability unavailability semantics and lesson evidence mode contract.


## Batch 399 — D-01 Intent-Aware Fallback and Lesson Evidence Modes

- **Document:** [404 — D-01 Per-Intent Fallback Policy, Capability Unavailability Semantics and Lesson Evidence Mode Contract](404-d01-intent-aware-fallback-capability-unavailability-and-lesson-evidence-mode-contract-batch399.md).
- Defines intent-specific capability/evidence requirements for explain, solve, calculate, prove, compare, analyze, summarize, translate, create and other.
- Replaces source_supported/grounded booleans with typed evidence modes: VERIFIED_COMPUTATION, CALCULATION_UNVERIFIED, APPROVED_SOURCE_GROUNDED, LOCAL_REFERENCE_UNVERIFIED, USER_MATERIAL_DERIVED, RETRIEVAL_ONLY, GENERAL_MODEL_UNVERIFIED, NO_APPROVED_EVIDENCE, CAPABILITY_UNAVAILABLE and BLOCKED.
- Prohibits general AI final calculations when a required capability is blocked/unavailable; allows bounded general teaching fallback only under explicit policy.
- Corrects explicit subject override behavior: subject selection must not erase custom capability selection; domain_query is not a generic replacement.
- Documents that local-note presence is not approved source evidence, lexical grounding is not entailment, and _NOTES_REQUIRED is unused in the current lesson generator.
- No prompts, code, models, tests, dependencies, API, database, migration, PR, merge or deployment changed.
- **Next:** Batch 400 — D-01 111-identity readiness classification and safe enablement/blocklist matrix.


## Batch 400 — D-01 111-Identity Readiness Classification

- **Document:** [405 — D-01 111-Identity Readiness Classification and Safe Enablement/Blocklist Matrix](405-d01-111-identity-readiness-classification-and-safe-enablement-blocklist-matrix-batch400.md).
- Classifies 50 inherited retrieval identities, 27 direct custom capabilities, 31 shared custom capabilities and three global tools.
- Preserves all 58 LS/SIO/BLOCKED route dispositions from Document 207; explicitly separates route selection from execution/release readiness.
- Confirms no identity is production-ready, canary-eligible or approved for execution. Six identities remain explicitly blocked: five subject-scoped plus graph_engine.
- Defines readiness dimensions, G0–G9 release gates, static/isolated/canary/active stages, per-contract kill switch and fail-closed semantics.
- No code, models, validators, tests, dependencies, API, database, migration, PR, merge, capability activation or deployment changed.

## Batch 401 — D-01 Initial Shadow/Canary Candidate Selection and Rollback Drill

- **Document:** [406 — D-01 Initial Shadow/Canary Candidate Selection, Risk Ordering and Rollback Drill Protocol](406-d01-initial-shadow-canary-candidate-selection-and-rollback-drill-protocol-batch401.md).
- Separates non-executing static shadow, isolated synthetic execution shadow and production canary.
- Proposes a future isolated-test shortlist led by ICT base conversion and MIDI pitch frequency, with linear kinematics in a later wave; all remain NOT_READY and no canary is approved.
- Defines hard eligibility gates, risk dimensions, independent-oracle comparison, stop conditions, per-identity flags, privacy-safe telemetry and one-canary-at-a-time policy.
- Specifies ten rollback drills covering flag failure, stale registry, worker drift, verification failure, cancellation, provider outage, runtime rollback, cache invalidation, cohort assignment and shared dependency failure.
- Numerical canary thresholds remain unset until baseline traffic/resource measurements exist.
- No source, tests, dependencies, flags, API, database, migration, PR, merge, activation or deployment changed.
- **Next:** Batch 402 — D-01 per-identity evidence ledger schema, gate state machine and expiry/revocation propagation.


## Batch 402 — D-01 Per-Identity Evidence Ledger and Gate Lifecycle

- **Document:** [407 — D-01 Per-Identity Evidence Ledger Schema, Gate State Machine and Expiry/Revocation Propagation](407-d01-per-identity-evidence-ledger-gate-state-machine-and-revocation-propagation-batch402.md).
- Defines immutable evidence records for exact contract/schema/handler/runtime/dependency/oracle versions and maps G0–G9 to authoritative evidence producers and reviewers.
- Defines UNKNOWN/PENDING/PASS/FAIL/INDETERMINATE/EXPIRED/REVOKED/NOT_APPLICABLE states and disallows PASS by manual toggle or clock manipulation.
- Adds event-based freshness invalidation, append-only supersession, dependency-graph revocation propagation, cache/display invalidation and a separate owner activation-decision receipt.
- Aligns software build provenance with SLSA/in-toto concepts while explicitly separating provenance from mathematical/domain correctness.
- No source, schema, tests, dependencies, API, database, migration, PR, merge, capability activation or deployment changed.
- **Next:** Batch 403 — D-01 evidence independence, reviewer separation and contradictory-result adjudication protocol.


## Batch 403 — D-01 Evidence Independence and Conflict Adjudication

- **Document:** [408 — D-01 Evidence Independence, Reviewer Separation and Contradictory-Result Adjudication Protocol](408-d01-evidence-independence-reviewer-separation-and-conflict-adjudication-batch403.md).
- Extends I0–I5 with implementation, algorithm, library, data, convention, environment, reviewer and failure-mode independence dimensions.
- Defines oracle profiles, domain-specific reference strategies, reviewer/producer/approver separation, qualification scope and COI0–COI3 handling.
- Adds CONFLICT_OPEN/TRIAGED/RESOLVED/UNRESOLVABLE/REVOKED states and a freeze→classify→quarantine→independent reproduction→adjudicate→new evidence lifecycle.
- Requires tolerances and conventions to be frozen before comparison; conflicting results cannot become PASS by averaging or choosing the result matching the handler.
- No oracle, fixtures, tests, reviewer workflow, source, dependency, API, database, migration, PR, merge, activation or deployment changed.
- **Next:** Batch 404 — D-01 capability-specific oracle evidence plan and cross-oracle coverage matrix.


## Batch 404 — D-01 Capability-Specific Oracle Evidence and Coverage Matrix

- **Document:** [409 — D-01 Capability-Specific Oracle Evidence Plan and Cross-Oracle Coverage Matrix](409-d01-capability-specific-oracle-evidence-plan-and-cross-oracle-coverage-matrix-batch404.md).
- Maps all 27 direct, 31 shared and three global identities to independent oracle methods, golden-vector/property coverage, assurance targets and domain limitations.
- Separates existing test references from independent oracle evidence; all rows remain strategy-only, with no A1/A2/A3 receipt claimed.
- Defines a separate provenance/freshness/claim-alignment evidence plan for all 50 inherited retrieval identities.
- Prioritizes semantic freeze, small deterministic oracles, mathematics/statistics, physical sciences, high-risk domains, global tools and retrieval evidence.
- No oracle code, fixtures, tests, dependencies, API, database, migration, PR, merge, activation or deployment changed.
- **Next:** Batch 405 — D-01 oracle implementation independence audit and golden-vector provenance workflow.


## Batch 405 — D-01 Oracle Independence and Golden-Vector Provenance

- **Document:** [410 — D-01 Oracle Implementation Independence Audit and Golden-Vector Provenance Workflow](410-d01-oracle-independence-and-golden-vector-provenance-workflow-batch405.md).
- Defines separate oracle authorship, immutable golden-vector provenance, anti-leakage controls and independent reviewer checks.
- Distinguishes golden vectors, properties, metamorphic relations, differential testing, fuzz/adversarial cases and resource profiles.
- Specifies failure preservation and correction lifecycle; expected values must not be generated from production handler output.
- Defines detailed first evidence-package coverage for ICT base conversion and MIDI pitch frequency without inventing expected outputs.
- No oracle code, fixtures, tests, dependencies, API, database, migration, PR, merge, activation or deployment changed.
- **Next:** Batch 406 — D-01 oracle work-package execution order, coverage exit criteria and evidence-debt burn-down.


## Batch 406 — D-01 Oracle Work-Package Order and Evidence Debt

- **Document:** [411 — D-01 Oracle Work-Package Execution Order, Coverage Exit Criteria and Evidence-Debt Burn-Down](411-d01-oracle-work-package-order-coverage-exit-criteria-and-evidence-debt-burn-down-batch406.md).
- Defines WP00–WP14 from source/identity freeze through contract closure, deterministic oracle packages, domain families, retrieval evidence, integrated route/display and per-identity release.
- Establishes family-specific completeness criteria; partial operation/family coverage cannot promote an entire capability to verified.
- Adds per-contract/per-gate evidence-debt accounting and explicit stop/escalation rules.
- Confirms 61 oracle strategies remain unexecuted, 50 retrieval evidence plans remain unapproved and no work package is complete from this research alone.
- No oracle, fixture, tests, dependencies, API, database, migration, PR, merge, activation or deployment changed.
- **Next:** Batch 407 — D-01 cross-capability shared dependency, oracle reuse and evidence scope isolation audit.


## Batch 407 — D-01 Cross-Capability Dependencies and Oracle Reuse

- **Document:** [412 — D-01 Cross-Capability Shared Dependency, Oracle Reuse and Evidence Scope Isolation Audit](412-d01-cross-capability-shared-dependency-oracle-reuse-and-evidence-scope-isolation-batch407.md).
- Separates source-call, package, schema-primitive, oracle, reference-data, policy, infrastructure and build-environment dependency edges.
- Maps common contract infrastructure, 50 inherited retrieval and 31 shared-registration blast-radius groups, plus scientific/optional package families.
- Defines safe primitive reuse versus unsafe correctness-receipt reuse; an oracle must be independently assessed against every production handler it verifies.
- Adds dependency-change evidence invalidation matrix and scoped failure containment.
- Corrects the lazy-import boundary: API cold-start NumPy/SymPy imports via AIEngine → graph_spec must be profiled separately from handler-level lazy dependencies.
- No dependency, oracle, fixture, test, source, API, database, migration, PR, merge, activation or deployment changed.
- **Next:** Batch 408 — D-01 runtime dependency graph closure, native/model artifact provenance and cold-start boundary audit.


## Batch 408 — D-01 Runtime Dependency Graph and Cold-Start Boundary Audit

- **Document:** [413 — D-01 Runtime Dependency Graph Closure, Native/Model Artifact Provenance and Cold-Start Boundary Audit](413-d01-runtime-dependency-graph-native-artifact-provenance-and-cold-start-boundary-audit-batch408.md).
- Re-fetched the current source manifests, Render config, API/AIEngine/graph_spec, GlobalCore/EngineRegistry, library_readiness, optional dependency groups and CI workflows.
- Confirms Render installs only base requirements; optional groups are not automatically present in the API deployment. Core CI installs science-core and document packages, creating an environment mismatch.
- Confirms API startup imports AIEngine, which attempts graph_spec and NumPy/SymPy imports under try/except; missing packages can silently disable graph-expression cleaning.
- Finds optional-adapter smoke CI covers only science-core, chemistry and language-nlp among 20 inspected optional groups.
- Clarifies library_readiness is find_spec/inventory-only and declared worker locations are unverified; maps native/model/system artifact provenance needs.
- No dependency, lockfile, code, test, CI, API, database, migration, PR, merge, activation or deployment changed.
- **Next:** Batch 409 — D-01 dependency lock/constraints strategy, reproducible build provenance and worker environment separation.


## Batch 409 — D-01 Dependency Lock and Reproducible Build Strategy

- **Document:** [414 — D-01 Dependency Lock/Constraints Strategy, Reproducible Build Provenance and Worker Environment Separation](414-d01-dependency-lock-constraints-reproducible-build-and-worker-environment-separation-batch409.md).
- Recommends a low-friction pip-tools lock-generation approach compatible with existing pip/Render deployment, subject to owner approval.
- Separates API base lock from only those optional worker locks that correspond to real deployed/owned services.
- Distinguishes requirements inputs, constraints, resolved locks, SBOMs, build provenance and native/model artifact manifests.
- Defines hash-checking, binary/source-build policy, Python/OS/ABI-specific lock targets, CI drift checks and staged migration.
- No dependency installation, lockfile, code, tests, CI, API, database, migration, PR, merge or deployment changed.
- **Next:** Batch 410 — D-01 runtime dependency readiness states, worker deployment truth and capability availability contract.


## Batch 410 — D-01 Runtime Dependency Readiness and Capability Availability

- **Document:** [415 — D-01 Runtime Dependency Readiness States, Worker Deployment Truth and Capability Availability Contract](415-d01-runtime-dependency-readiness-worker-deployment-truth-and-capability-availability-contract-batch410.md).
- Defines separate package declaration/presence/import, native/model asset, adapter integration, contract, worker, resource, verification, display and owner-approval states.
- Confirms current library_readiness is discoverability-only; GlobalCore health reports registration/instance state; /api/health configuration flags do not prove provider/database connectivity.
- Inspected Render config declares one API web service and no separate worker service; worker execution locations remain unverified.
- Defines liveness/startup/readiness vs per-capability health and typed unavailability propagation; optional package failure must not make the whole API dead.
- No source, health endpoint, worker, dependency, test, API, database, migration, PR, merge, activation or deployment changed.
- **Next:** Batch 411 — D-01 worker lifecycle, job admission, heartbeat expiry and safe shutdown contract.


## Batch 411 — D-01 Worker Lifecycle and Durable Job Contract

- **Document:** [416 — D-01 Worker Lifecycle, Job Admission, Heartbeat Expiry and Safe Shutdown Contract](416-d01-worker-lifecycle-job-admission-heartbeat-expiry-and-safe-shutdown-contract-batch411.md).
- Defines job lifecycle states, durable Postgres-backed queue candidate, atomic claims, lease/fencing, heartbeat, bounded admission, idempotency-aware retries, cancellation and worker drain/shutdown.
- Audits the current voice job source path: Supabase status row + same-process FastAPI BackgroundTasks; no durable payload recovery, worker lease/heartbeat, cancellation endpoint, attempts/backoff or drain protocol in the inspected flow.
- Recommends using existing Postgres/Supabase as the initial durable queue candidate before adding Redis/broker, subject to measured contention.
- No queue, worker, schema, source, test, dependency, API, database, migration, PR, merge, activation or deployment changed.
- **Next:** Batch 412 — D-01 job payload privacy, retention, idempotency and result-storage threat model.


## Batch 412 — D-01 Job Payload Privacy, Retention and Idempotency

- **Document:** [417 — D-01 Job Payload Privacy, Retention, Idempotency and Result-Storage Threat Model](417-d01-job-payload-privacy-retention-idempotency-and-result-storage-threat-model-batch412.md).
- Defines D0–D4 job data classes, payload/result separation, private object storage, owner-scoped access, expiry/deletion and privacy-safe telemetry.
- Audits current voice path: text is passed in process memory without a durable payload reference; result contains base64 audio stored in JSON; Supabase RLS/schema/backup policies remain unverified.
- Adds scoped idempotency, duplicate/conflict semantics, external-provider uncertain-outcome handling and 14 job privacy/storage threats.
- Applies OWASP object-level authorization, file-upload and logging controls.
- No storage, database, API, source, tests, dependencies, PR, merge, activation or deployment changed.
- **Next:** Batch 413 — D-01 job-type resource budgets, queue fairness and multi-tenant admission isolation.


## Batch 413 — D-01 Job Resource Budgets and Queue Fairness

- **Document:** [418 — D-01 Job-Type Resource Budgets, Queue Fairness and Multi-Tenant Admission Isolation](418-d01-job-type-resource-budgets-queue-fairness-and-multi-tenant-admission-isolation-batch413.md).
- Defines J0–J7 execution classes and per-job CPU, memory, wall, disk, parser, network, provider, output and concurrency budgets.
- Audits current rate limits: authenticated voice defaults to 30/minute and 300/day, but these do not bound queue depth, concurrency, CPU/memory or fairness.
- Proposes per-owner subqueues with round-robin/deficit-round-robin as a low-infrastructure candidate, plus user/tenant/class/global admission and overload shedding.
- Requires measured resource calibration; no numeric queue/concurrency budgets are invented.
- No queue, worker, schema, code, tests, dependencies, API, database, migration, PR, merge, activation or deployment changed.
- **Next:** Batch 414 — D-01 job observability, SLO/error-budget model and queue/worker incident response.


## Batch 414 — D-01 Job Observability, SLO and Incident Response

- **Document:** [419 — D-01 Job Observability, SLO/Error-Budget Model and Queue/Worker Incident Response](419-d01-job-observability-slo-error-budget-and-incident-response-batch414.md).
- Defines end-to-end job SLIs for acceptance, queue wait, execution, verification, result delivery, cancellation, lease recovery and resource compliance.
- Establishes per-job-class SLO/error-budget design but leaves numerical targets unset pending baseline measurements and owner approval.
- Adds trace/metric correlation, low-traffic alerting safeguards, queue/worker/capability dashboards and SEV0–SEV3 response.
- Defines incident runbooks for queue saturation, stale worker/lease, provider outage, false verification, privacy incident and data loss.
- No monitoring, alerting, tracing, source, test, dependency, queue, worker, API, database, migration, PR, merge, activation or deployment changed.
- **Next:** Batch 415 — D-01 worker/queue failure-injection and recovery verification catalogue.


## Batch 415 — D-01 Worker/Queue Failure-Injection and Recovery Catalogue

- **Document:** [420 — D-01 Worker/Queue Failure-Injection and Recovery Verification Catalogue](420-d01-worker-queue-failure-injection-and-recovery-verification-catalogue-batch415.md).
- Defines 60 deterministic fault-injection scenarios across enqueue/payload, concurrent claims, lease/fencing, provider side effects, cancellation races, result persistence, shutdown/overload/fairness, authorization and disaster recovery.
- Specifies reconciliation and evidence receipt requirements; explicitly rejects exactly-once execution promises and requires effectively-once behavior only where idempotency/fencing can prove it.
- Aligns Postgres SKIP LOCKED queue use with its documented concurrency benefit and inconsistent-view caveat.
- No fault injection, tests, queue, worker, schema, source, dependency, API, database, migration, PR, merge, activation or deployment changed.
- **Next:** Batch 416 — D-01 worker/queue security boundary, database RPC authorization and job state mutation audit.


## Batch 416 — D-01 Worker/Queue Database Security and State Mutation Audit

- **Document:** [421 — D-01 Worker/Queue Security Boundary, Database RPC Authorization and Job State Mutation Audit](421-d01-worker-queue-security-boundary-database-rpc-authorization-and-job-state-mutation-audit-batch416.md).
- Inspects five actual Supabase migrations covering RLS hardening, rate-limit RPC, voice job table, private rate-limit RPC and voice-job ownership.
- Confirms voice_generation_jobs has four states, JSON result/error, ten-minute expiry and owner_id migration, but no payload ref, attempts, lease/heartbeat, cancellation, fencing or DB transition enforcement.
- Finds polling owner filter and Python owner-immutability guard, but service-role worker update filters only by job ID; this is not sufficient for a future multi-worker queue.
- Audits service_role grants and the public→private rate-limit table/function migration history; flags public counter table for live-catalog verification before any cleanup.
- Defines narrow future DB mutation RPCs, grants, search_path and SECURITY DEFINER/INVOKER controls.
- No SQL, RLS, RPC, source, tests, database, queue, worker, API, migration, PR, merge, activation or deployment changed.
- **Next:** Batch 417 — D-01 database queue transaction semantics, atomic claim RPC and lease-fencing contract.


## Batch 417 — D-01 Database Queue Transactions and Lease Fencing

- **Document:** [422 — D-01 Database Queue Transaction Semantics, Atomic Claim RPC and Lease-Fencing Contract](422-d01-database-queue-transaction-semantics-atomic-claim-rpc-and-lease-fencing-batch417.md).
- Defines atomic enqueue/capacity reservation, Postgres row-locked claim, deterministic ordering, lease heartbeat, fencing token/generation, start/complete/fail, cancellation race, retry and expiry/reconciliation transactions.
- Clarifies that PostgREST read/PATCH sequences are not atomic queue claims and that service_role RPC execution remains a broad trust boundary unless isolated behind a restricted identity.
- Aligns SKIP LOCKED with PostgreSQL's documented queue-consumer use and inconsistent-view caveat.
- No SQL, RPC, database, RLS, source, tests, dependency, API, migration, PR, merge, activation or deployment changed.
- **Next:** Batch 418 — D-01 database state-machine enforcement, RPC privilege matrix and Supabase RLS/service-role isolation design.


## Batch 418 — D-01 Database State-Machine and RLS Isolation

- **Document:** [423 — D-01 Database State-Machine Enforcement, RPC Privilege Matrix and Supabase RLS/Service-Role Isolation Design](423-d01-database-state-machine-enforcement-rpc-privilege-matrix-and-supabase-rls-isolation-design-batch418.md).
- Defines API/user/worker/operator/migration role-by-operation matrix, owner-scoped RLS/column boundaries, narrow RPC grants and database-enforced job state transitions.
- Incorporates current Supabase guidance: service_role bypasses RLS; SECURITY DEFINER must use a least-privilege owner, fixed safe search_path and exact EXECUTE grants.
- Requires direct job-table mutation to move to narrow transition RPCs, with immutable fields, append-only transition events and stale-lease fencing.
- No SQL, grants, RLS, RPC, source, test, dependency, API, database, migration, PR, merge, activation or deployment changed.
- **Next:** Batch 419 — D-01 Supabase live catalog verification checklist and safe migration/backfill plan.


## Batch 419 — D-01 Supabase Live Catalog Verification and Safe Migration Plan

- **Document:** [424 — D-01 Supabase Live Catalog Verification Checklist and Safe Migration/Backfill Plan](424-d01-supabase-live-catalog-verification-and-safe-migration-backfill-plan-batch419.md).
- Provides read-only SQL to verify applied migrations, voice-job columns/constraints/indexes, RLS/policies/grants, roles/memberships, function owners/security/search_path/ACL and aggregate job/result state.
- Explicitly separates repository migration definitions from live Supabase catalog; no live DB connector/query was used.
- Prohibits inferring owners for legacy NULL user_id rows; defines additive schema, shadow validation, staged worker cutover, delayed direct-DML revocation and forward-safe rollback.
- Flags public.api_rate_limits for live dependency verification before cleanup.
- No live query, SQL, migration, backfill, RLS, grants, API, source, tests, PR, merge, activation or deployment changed.
- **Next:** Batch 420 — D-01 API/worker service identity, secret rotation and credential boundary audit.


## Batch 420 — D-01 API/Worker Identity and Credential Boundary

- **Document:** [425 — D-01 API/Worker Service Identity, Secret Rotation and Credential Boundary Audit](425-d01-api-worker-service-identity-secret-rotation-and-credential-boundary-audit-batch420.md).
- Audits Render, .env.example, .gitignore, API Supabase request helper, rate-limit policy and GitHub Actions secret use without reading any secret values.
- Confirms user-scoped calls use publishable key + user JWT; privileged calls use server-side service_role/secret via apikey only; API already supports SUPABASE_SECRET_KEY fallback.
- Confirms Render still declares legacy SUPABASE_SERVICE_ROLE_KEY; documents Supabase early-2027 legacy-key deprecation and staged migration/rotation plan.
- Defines dedicated worker identity, least-privilege access, credential inventory, safe validation and leakage response.
- No credential, source, workflow, environment, database, API, worker, test, dependency, PR, merge, activation or deployment changed.
- **Next:** Batch 421 — D-01 credential usage call-site closure, secret leakage scan scope and environment parity verification.


## Batch 421 — D-01 Credential Call-Site Closure and Environment Parity

- **Document:** [426 — D-01 Credential Usage Call-Site Closure, Secret Leakage Scan Scope and Environment Parity Verification](426-d01-credential-usage-callsite-closure-secret-leakage-scan-and-environment-parity-batch421.md).
- Audits frontend, API, admin page, scripts, voice/RAG, Render and GitHub workflow credential/config call sites without accessing values.
- Finds scripts/grant_admin.py sends SUPABASE_SECRET_KEY as a Bearer token, incompatible with the API helper's modern secret-key handling (apikey only).
- Finds .env.example uses NEXT_SUPABASE_PUBLISHABLE_KEY while lib/supabase.ts reads NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY; also corrects service-secret purpose documentation.
- Defines environment parity, secret-scan scope and runtime redaction checks; full git-history/Render/Vercel scan remains outstanding.
- No credential, source, config, workflow, environment, database, API, worker, test, dependency, PR, merge, activation or deployment changed.
- **Next:** Batch 422 — D-01 Supabase secret-key compatibility, admin script safety and credential rotation test plan.


## Batch 422 — D-01 Supabase Secret-Key Compatibility and Admin Script Safety

- **Document:** [427 — D-01 Supabase Secret-Key Compatibility, Admin Script Safety and Credential Rotation Test Plan](427-d01-supabase-secret-key-compatibility-admin-script-safety-and-rotation-test-plan-batch422.md).
- Confirms existing API tests cover modern sb_secret_ apikey-only behavior and user JWT/publishable separation.
- Specifies missing compatibility coverage for scripts/grant_admin.py, which currently sends any selected key as Bearer, and adds dry-run/explicit confirmation requirements for admin role mutation.
- Defines frontend bundle checks, legacy/new key rotation matrix and secret-safe audit evidence.
- No credential, source, test, script, environment, database, API, PR, merge, activation or deployment changed.
- **Next:** Batch 423 — D-01 secret-scanning coverage, Git-history/artifact exposure audit and runtime redaction verification plan.


## Batch 423 — D-01 Secret Scanning and Runtime Redaction

- **Document:** [428 — D-01 Secret-Scanning Coverage, Git-History/Artifact Exposure Audit and Runtime Redaction Verification Plan](428-d01-secret-scanning-coverage-git-history-artifact-exposure-and-runtime-redaction-plan-batch423.md).
- Checks Git history for eleven common secret-file paths; all returned zero matching commits, with alternate/renamed paths still outside scope.
- Downloads and scans three representative Actions JSON artifacts (dependency inventory, stress-1000 and topic benchmark); zero matches for common Supabase/Groq/Google/GitHub token and PEM patterns.
- GitHub secret-scanning alerts endpoint was inaccessible through the connected fetch route; alert/push-protection status remains UNKNOWN, not zero.
- Defines full-tree/history/artifact scan pipeline, runtime redaction tests, worker credential inheritance and confirmed-exposure response.
- No credential, source, artifact, environment, workflow, test, database, API, PR, merge, activation or deployment changed.
- **Next:** Batch 424 — D-01 credential rotation readiness, secret inventory ownership and deployment rollback matrix.


## Batch 424 — D-01 Credential Rotation Readiness and Rollback

- **Document:** [429 — D-01 Credential Rotation Readiness, Secret Inventory Ownership and Deployment Rollback Matrix](429-d01-credential-rotation-readiness-secret-inventory-ownership-and-deployment-rollback-matrix-batch424.md).
- Defines secret metadata inventory, lifecycle states, accountable owners, consumer mapping, rotation receipts and emergency compromise response.
- Establishes Supabase legacy-to-secret migration sequence and rollback matrix across API, admin script, Render and CI.
- Confirms rotation remains NOT_READY until grant_admin.py compatibility, Render variable mapping and staging verification are completed.
- No credential, source, environment, test, workflow, database, API, PR, merge, activation or deployment changed.
- **Next:** Batch 425 — D-01 credential boundary threat model, compromise blast radius and least-privilege migration prioritization.


## Batch 425 — D-01 Credential Threat Model and Least-Privilege Priorities

- **Document:** [430 — D-01 Credential Boundary Threat Model, Compromise Blast Radius and Least-Privilege Migration Prioritization](430-d01-credential-boundary-threat-model-compromise-blast-radius-and-least-privilege-prioritization-batch425.md).
- Maps compromise capabilities/blast radius for Supabase service/secret and publishable keys, user JWT, Groq, Google service account, GitHub Actions/repository access and Render access.
- Prioritizes broad service_role reduction, worker credential isolation, early-2027 Supabase key migration, admin script hardening, full secret scanning and provider-specific scopes.
- Defines active-job/worker/cache revocation propagation; routine rotation is distinguished from compromise response.
- No credential, source, role, policy, workflow, environment, database, API, worker, test, PR, merge, activation or deployment changed.
- **Next:** Batch 426 — D-01 end-to-end credential and authorization test matrix across API, admin, queue and frontend.


## Batch 426 — D-01 End-to-End Credential and Authorization Test Matrix

- **Document:** [431 — D-01 End-to-End Credential and Authorization Test Matrix Across API, Admin, Queue and Frontend](431-d01-end-to-end-credential-and-authorization-test-matrix-api-admin-queue-frontend-batch426.md).
- Maps existing tests and gaps across user JWT, Supabase key headers, admin app_metadata, voice job ownership, rate-limit RPC, DB RLS/grants, queue workers, frontend bundles and rotation.
- Defines AUTH426, KEY426 and ROT426 scenarios plus S0–S9 release-blocking security evidence gates.
- Confirms current voice tests use fake storage and do not prove live RLS/DB enforcement; no queue/worker authorization test exists because durable queue is not implemented.
- No tests, credentials, source, database, API, worker, dependency, PR, merge, activation or deployment changed.
- **Next:** Batch 427 — D-01 security evidence execution readiness, test ownership and release gate integration plan.


## Batch 427 — D-01 Security Evidence Execution and CI Gate Integration

- **Document:** [432 — D-01 Security Evidence Execution Readiness, Test Ownership and Release Gate Integration Plan](432-d01-security-evidence-execution-readiness-test-ownership-and-release-gate-integration-batch427.md).
- Reconciles current workflows: deterministic unit suite, disposable PostgreSQL 17 ownership-migration validation, manual Groq benchmark, browser E2E, dependency audit and three optional adapter groups.
- Defines T0–T7 test tiers, accountable owner/reviewer roles, CI sequencing and immutable evidence artifacts.
- Confirms current migration CI validates owner FK/index/cascade/legacy NULL behavior but not RLS/grants/RPC/state-machine/queue fencing.
- Defines S0–S9 release-blocking integration; UNKNOWN/FAIL/SKIP blocks activation.
- No tests, workflows, dependencies, code, credentials, database, API, PR, merge, activation or deployment changed.
- **Next:** Batch 428 — D-01 security gate coverage gap analysis and minimal test suite design.


## Batch 428 — D-01 Security Gate Coverage Gaps and Minimal Test Suite

- **Document:** [433 — D-01 Security Gate Coverage Gap Analysis and Minimal Test Suite Design](433-d01-security-gate-coverage-gap-analysis-and-minimal-test-suite-design-batch428.md).
- Maps S0–S9 against existing tests and workflows; identifies six major gaps: admin script safety, app_metadata role cases, real RLS/grants, redaction, frontend artifact scan and future queue RPC authorization.
- Defines minimal additions/extensions without duplication: grant_admin safety tests, admin role extension, disposable DB RLS suite, secret redaction tests and frontend bundle scanner.
- Explicitly defers queue tests until actual schema/RPC implementation; no dummy queue tests or fixtures created.
- No tests, fixtures, scripts, CI, source, credentials, database, API, PR, merge, activation or deployment changed.
- **Next:** Batch 429 — D-01 security test dependency graph, environment cost and CI runtime budget.


## Batch 429 — D-01 Security Test Dependencies and CI Runtime Budget

- **Document:** [434 — D-01 Security Test Dependency Graph, Environment Cost and CI Runtime Budget](434-d01-security-test-dependency-graph-environment-cost-and-ci-runtime-budget-batch429.md).
- Maps T0–T7 suite dependencies, prerequisites and parallelism boundaries.
- Audits current CI footprint: core unit, disposable Postgres 17 migration validation, manual Groq benchmark, Node/Playwright build, Python 3.12/3.13 dependency audit and six optional adapter smoke cells.
- Notes core CI installs science-core unlike base-only Render, and not all core jobs have explicit timeouts.
- Defines runner-minute/provider/artifact accounting and free-tier optimization without inventing cost/runtime targets.
- No CI, tests, source, dependencies, credentials, database, API, PR, merge, activation or deployment changed.
- **Next:** Batch 430 — D-01 API base-only runtime verification and CI/Render environment parity test design.


## Batch 430 — D-01 API Base-Only Runtime Verification and CI/Render Parity

- **Document:** [435 — D-01 API Base-Only Runtime Verification and CI/Render Environment Parity](435-d01-api-base-only-runtime-verification-and-ci-render-parity-batch430.md).
- Audits the exact Render base build command and compares it with the main API unit job, which currently installs science-core plus pypdf/httpx before importing the API.
- Confirms the separate dependency-contract job already installs base requirements only and inventories all 25 subject manifests, but does not import the FastAPI entrypoint or call its HTTP health route.
- Identifies Python patch drift: Render declares 3.12.0 while `.python-version` and CI select only 3.12.
- Finds graph validation fail-open behavior when optional NumPy/SymPy imports fail: `_clean_expr=None` is treated as permission to accept graph expressions, while graph execution still requires those libraries.
- Defines P0–P8 parity, API liveness, dependency inventory, optional adapter, voice/model and production-readiness evidence lanes.
- No source, tests, CI, dependencies, credentials, database, API, worker, PR, merge, activation or deployment changed.
- **Next:** Batch 431 — D-01 graph capability dependency contract, fail-closed validation and worker readiness evidence.


## Batch 431 — D-01 Graph Capability Dependency Contract and Fail-Closed Readiness

- **Document:** [436 — D-01 Graph Capability Dependency Contract, Fail-Closed Validation and Worker Readiness Evidence](436-d01-graph-capability-dependency-fail-closed-and-worker-readiness-batch431.md).
- Traces graph expression routing → TaskPlanner → shared graph_engine → graph_lesson → output validator → API lesson generation → Next.js board.
- Confirms missing `_clean_expr` is treated as graph-expression acceptance, while graph execution still requires NumPy/SymPy; API continues AI generation after graph execution failure.
- Confirms graph-engine `step.graph` geometry is not preserved in AI lesson `draw` schema; current Next.js board renders graph content as text, while a separate JSXGraph Python renderer is not wired to the API/Next path.
- Defines GraphCapabilityContract v1, fail-closed readiness states, strict graph output bounds, independent mathematical verification, API/UI payload integration and separate worker ownership.
- References official SymPy warnings that `parse_expr` uses eval and `lambdify` uses exec; no exploitability claim is made.
- No source, frontend, tests, dependencies, CI, worker, credentials, database, PR, merge, activation or deployment changed.
- **Next:** Batch 432 — D-01 graph payload canonicalization, API lesson schema integration and browser renderer contract.


## Batch 432 — D-01 Graph Payload Canonicalization and Browser Renderer Contract

- **Document:** [437 — D-01 Graph Payload Canonicalization, API Lesson Schema Integration and Browser Renderer Contract](437-d01-graph-payload-canonicalization-api-lesson-schema-and-browser-renderer-batch432.md).
- Defines a canonical GraphLesson v1 asset stored once and referenced by stable graph/state IDs from a Lesson v2 envelope.
- Establishes graph-engine geometry as authoritative; AI may enrich narration/writing only through a step-ID-bound overlay and cannot change coordinates or states.
- Maps API response and JSONB persistence: only the lesson object is persisted; database enforces a 262,144-byte lesson_content size ceiling.
- Proposes native React SVG in the current Next.js board using validated numeric samples, with no raw expression evaluation or external CDN dependency.
- Defines graph timeline/audio alignment, text-only fallback, legacy-v1 compatibility and 15 end-to-end evidence tests.
- No source, frontend, tests, dependencies, CI, worker, database, PR, merge or deployment changed.
- **Next:** Batch 433 — D-01 graph schema field-level limits, JSONB size budget and deterministic serialization.


## Batch 433 — D-01 Graph Field Limits, JSONB Budget and Deterministic Serialization

- **Document:** [438 — D-01 Graph Schema Field-Level Limits, JSONB Size Budget and Deterministic Serialization](438-d01-graph-schema-field-limits-jsonb-size-budget-and-deterministic-serialization-batch433.md).
- Consolidates source-derived bounds: 80-character expression, six-digit numeric tokens, 240 default samples, y magnitude 1,000,000, four-decimal sample rounding, up to six feature records and 5–11 graph lesson states.
- Identifies unbounded caller-supplied sample count, a signed one-digit exponent restriction but no AST depth/operator budget, silent x-axis fallback, permissive numeric type checks and absent graph-array limits.
- Defines strict numeric types, finite values, monotonic x samples, feature/state reference checks, stable digest boundaries and measured JSONB size budget under 262,144 bytes.
- Distinguishes the existing Python sorted-key manifest hash from cross-language RFC 8785 canonicalization; no JCS implementation is claimed.
- No code, tests, dependencies, migrations, frontend, CI, worker, PR, merge or deployment changed.
- **Next:** Batch 434 — D-01 graph correctness oracle, property-based boundary matrix and numerical tolerance protocol.


## Batch 434 — D-01 Graph Correctness Oracle and Numerical Tolerance

- **Document:** [439 — D-01 Graph Correctness Oracle, Property-Based Boundary Matrix and Numerical Tolerance Protocol](439-d01-graph-correctness-oracle-property-boundary-and-numeric-tolerance-batch434.md).
- Identifies four-decimal x rounding that can collapse narrow-domain samples and four-decimal y rounding that can erase small-amplitude functions while axis bounds remain unrounded.
- Identifies unsegmented tan/rational poles and approximate nroots classification using a fixed 1e-9 imaginary threshold.
- Defines a separate bounded scalar reference evaluator, rational/Sturm polynomial root oracle, feature checks and measured cross-platform tolerance protocol.
- Recommends full-precision float64 samples for the not-yet-implemented GraphLesson v1, keeping display rounding separate; strict continuous-domain behavior is preferred initially.
- Cites official SymPy documentation for approximate nroots behavior; no arbitrary-code execution claim is made.
- No code, tests, dependencies, frontend, worker, CI, migration, PR, merge or deployment changed.
- **Next:** Batch 435 — D-01 graph domain analysis, discontinuity segmentation and safe expression grammar.


## Batch 435 — D-01 Graph Domain Analysis and Safe Expression Grammar

- **Document:** [440 — D-01 Graph Domain Analysis, Discontinuity Segmentation and Safe Expression Grammar](440-d01-graph-domain-analysis-discontinuity-and-safe-expression-grammar-batch435.md).
- Defines a dependency-independent bounded AST/Pratt parser, preserves the current 80-character, six-digit token and signed one-digit exponent limits, and requires explicit equation-left-side semantics.
- Defines conservative interval/domain analysis for division, negative powers, tan poles, sqrt/log domains and exp output bounds.
- Recommends strict continuous-domain GraphLesson v1: if continuity over the full requested interval cannot be proven, reject with a precise state; defer segmented curves to a later version.
- Avoids raw learner text in parse_expr/lambdify and proposes AST-only numeric execution with explicit error states.
- Corrects Batch 433 source interpretation: exponent syntax is already limited to -9 through 9; AST depth/operator budgets remain unspecified.
- No parser, code, tests, dependencies, frontend, CI, worker, migration, PR, merge or deployment changed.
- **Next:** Batch 436 — D-01 graph interval arithmetic soundness, domain proof cases and discontinuity false-negative audit.


## Batch 436 — D-01 Graph Interval Arithmetic Soundness and False-Negative Audit

- **Document:** [441 — D-01 Graph Interval Arithmetic Soundness, Domain Proof Cases and Discontinuity False-Negative Audit](441-d01-graph-interval-arithmetic-soundness-and-domain-false-negative-audit-batch436.md).
- Defines PROVEN_SAFE / PROVEN_UNSAFE / UNVERIFIED domain states and requires proof before sample generation.
- Specifies exact rational interval primitives, parity-aware powers, outward rounding, tan pole checks, sqrt/log constraints and exact polynomial denominator root isolation with complexity budgets.
- Defines adversarial poles at sample points, between points, endpoints and just outside the domain; preserves removable singularities and makes sample-grid size irrelevant to domain proof.
- Evaluates mpmath.iv cautiously because its documentation labels interval support experimental; nextafter alone is not a transcendental enclosure proof.
- Requires zero unsafe acceptance and a source-bound proof receipt; no implementation or tests created.
- No parser, code, tests, dependencies, frontend, CI, worker, migration, PR, merge or deployment changed.
- **Next:** Batch 437 — D-01 graph domain proof corpus, independent differential oracle and release evidence receipt.


## Batch 437 — D-01 Graph Domain Proof Corpus and Release Evidence Receipt

- **Document:** [442 — D-01 Graph Domain Proof Corpus, Independent Differential Oracle and Release Evidence Receipt](442-d01-graph-domain-proof-corpus-independent-oracle-and-release-evidence-batch437.md).
- Defines five independent evidence layers: grammar gold, domain proof, scalar sample oracle, polynomial root/feature oracle and API/browser delivery.
- Adds a finite 25-case mathematical/domain corpus, manually reviewed AST gold fixtures and exact rational/Sturm root completeness protocol.
- Defines full 240-sample differential checks, cross-platform numeric tolerance receipt and graph release evidence receipt.
- Requires zero unsafe domain acceptance; any missing proof leaves graph UNVERIFIED, not READY.
- No code, tests, dependencies, frontend, CI, worker, migration, PR, merge or deployment changed.
- **Next:** Batch 438 — D-01 graph runtime resource bounds, adaptive sampling decision and free-tier execution isolation.


## Batch 438 — D-01 Graph Runtime Resource Bounds and Free-Tier Isolation

- **Document:** [443 — D-01 Graph Runtime Resource Bounds, Adaptive Sampling Decision and Free-Tier Execution Isolation](443-d01-graph-runtime-resource-bounds-adaptive-sampling-and-free-tier-isolation-batch438.md).
- Audits the actual synchronous graph handler path, Starlette threadpool offload, Supabase lesson quotas and missing graph-specific concurrency/deadline/resource controls.
- Confirms Render Free has no separate background-worker service, spins down after 15 minutes, has ephemeral storage and single-instance limits; published plan details report 512 MB RAM and 0.1 CPU.
- Compares dependency-light standard-library graph, minimal NumPy/SymPy group, browser-local AST execution and paid/other worker options; rejects installing full science-core solely for graph.
- Proves 240 uniform samples can severely under-sample sin(100*x) over [-5,5]; defines sampling adequacy guard and adaptive-sampling v2 evidence path.
- No benchmark executed and no source, tests, dependencies, worker, CI, Render service, database, PR, merge or deployment changed.
- **Next:** Batch 439 — D-01 graph performance benchmark protocol, cold/warm import cost and concurrency admission thresholds.


## Batch 439 — D-01 Graph Performance Benchmark and Concurrency Admission

- **Document:** [444 — D-01 Graph Performance Benchmark Protocol, Cold/Warm Import Cost and Concurrency Admission Thresholds](444-d01-graph-performance-benchmark-cold-warm-import-and-concurrency-admission-batch439.md).
- Defines B0–B11 benchmark phases separating Render platform cold start, API import, lazy graph import, first execution, warm execution, validation, serialization and concurrency.
- Specifies real graph workload corpus, dependency comparison (base, NumPy, SymPy, minimal graph, full science-core), CPU/RSS instrumentation and 512 MiB/0.1 CPU simulation.
- Defines concurrency 1/2/3 measurements and evidence-based admission formula; no concurrency or latency threshold is guessed.
- Requires independent correctness pass for every benchmarked graph and separate sampling adequacy measurements.
- No benchmark executed and no source, tests, dependencies, worker, CI, Render service, database, PR, merge or deployment changed.
- **Next:** Batch 440 — D-01 graph benchmark artifact schema, reproducibility hashes and CI evidence integration.


## Batch 440 — D-01 Graph Benchmark Artifact Schema and CI Evidence

- **Document:** [445 — D-01 Graph Benchmark Artifact Schema, Reproducibility Hashes and CI Evidence Integration](445-d01-graph-benchmark-artifact-schema-reproducibility-and-ci-evidence-batch440.md).
- Defines GraphBenchmarkArtifact v1 with source/runtime/dependency/corpus/resource fingerprints, raw measurements, correctness outcomes, percentiles and distinct config/raw/summary/artifact hashes.
- Separates PR correctness smoke, scheduled/manual cold/warm/concurrency benchmark and Render-equivalent constrained simulation.
- Keeps the live Groq topic benchmark separate and requires secret-free deterministic graph workloads.
- Defines comparable-run policy, robust baseline/MAD comparison and advisory-only performance regression until sufficient measurements exist.
- No workflow, test, benchmark, dependency, source, worker, CI or deployment changed.
- **Next:** Batch 441 — D-01 graph benchmark harness source audit, instrumentation feasibility and safe execution plan.


## Batch 441 — D-01 Graph Benchmark Harness Source Audit and Safe Execution Plan

- **Document:** [446 — D-01 Graph Benchmark Harness Source Audit, Instrumentation Feasibility and Safe Execution Plan](446-d01-graph-benchmark-harness-source-audit-and-safe-execution-plan-batch441.md).
- Audits the existing atomic benchmark checkpoint helper, live 215-request Groq benchmark, static dependency audit and current CI artifact upload patterns.
- Confirms the live topic benchmark uses wall elapsed timing/provider retries and is not a graph CPU/RSS benchmark; it remains separate.
- Defines a standard-library-only graph harness with cold import, first graph, warm execution, concurrency, wall/process/thread CPU, Linux RSS and strict artifact validation.
- Defines five staged implementation/measurement steps and preserves the explicit approval boundary; no benchmark or code was run.
- No source, tests, benchmark, workflow, dependencies, worker, CI or deployment changed.
- **Next:** Batch 442 — D-01 graph benchmark baseline risk review, benchmark gate sequencing and approval checklist.


## Batch 442 — D-01 Graph Risk Review, Gate Sequencing and Approval Checklist

- **Document:** [447 — D-01 Graph Benchmark Baseline Risk Review, Benchmark Gate Sequencing and Approval Checklist](447-d01-graph-benchmark-baseline-risk-gates-and-approval-checklist-batch442.md).
- Consolidates critical risks: validator fail-open, API continuation after graph failure, unsafe parser boundary, missing domain proof, precision loss, no independent oracle, API/persistence/UI disconnect, under-sampling and free-tier limits.
- Defines dependency-present/absent readiness outcomes and G0–G8 implementation/release gates.
- Recommends the first implementation be a narrow fail-closed safety batch, followed by parser/domain proof, oracle, payload/API, SVG, resource benchmark and CI.
- Provides separate approval checklists for source/tests, parser, numeric/payload, frontend, runtime/CI and deployment; no approval is inferred.
- No source, tests, dependencies, benchmark, workflow, frontend, migration, worker, PR, merge or deployment changed.
- **Next:** Batch 443 — D-01 graph first-stage fail-closed test design and source change scope.


## Batch 443 — D-01 Graph First-Stage Fail-Closed Test Design

- **Document:** [448 — D-01 Graph First-Stage Fail-Closed Test Design and Source Change Scope](448-d01-graph-first-stage-fail-closed-test-design-and-source-scope-batch443.md).
- Audits exact AIEngine._normalize fail-open expression and API lesson route continuation after graph execution failure.
- Defines a default-deny graph visual gate; public API removes graph_expression from a copied execution route until the full graph pipeline is ready, while preserving other capabilities.
- Requires validator callable/result/exception checks and default-false graph authorization in lesson normalization; model-generated graph draws become text-only.
- Defines G1-01–G1-20 real regression/integration cases, exact source boundary (ai_engine.py, api/index.py and focused tests) and explicit status/persistence behavior.
- No source, tests, dependencies, frontend, CI, migration, worker, PR, merge or deployment changed.
- **Next:** Batch 444 — D-01 G1 fail-closed test dependency graph, isolation matrix and regression impact audit.


## Batch 444 — D-01 G1 Test Dependency, Isolation and Regression Impact Audit

- **Document:** [449 — D-01 G1 Fail-Closed Test Dependency Graph, Isolation Matrix and Regression Impact Audit](449-d01-g1-test-dependency-isolation-and-regression-impact-audit-batch444.md).
- Audits the exact normalizer, optional graph dependency, planner, orchestrator, API and persistence test paths.
- Confirms root requirements.txt does not declare NumPy or SymPy while graph_spec imports both; optional import failure sets _clean_expr=None, and the current normalizer accepts graph when that validator is missing.
- Identifies four existing graph normalization tests that expect graph retention and must be deliberately refactored under default-deny; preserves axis-bound test coverage through an explicitly authorized internal test path.
- Defines T0–T7 dependency tiers, G1 test dependency matrix, subprocess isolation for optional-import failure, cache/environment/monkeypatch cleanup, real planner/orchestrator consistency proof, API test seams and regression matrix.
- Requires no live provider/Supabase/network, no new NumPy/SymPy dependency, and CI collection verification.
- No source, tests, dependencies, CI, frontend, migration, worker, PR, merge or deployment changed.
- **Next:** Batch 445 — D-01 G1 route-copy contract, API response compatibility and persistence schema review.


## Batch 445 — D-01 G1 Route-Copy, Response Compatibility and Persistence Review

- **Document:** [450 — D-01 G1 Route-Copy Contract, API Response Compatibility and Persistence Schema Review](450-d01-g1-route-copy-response-compatibility-and-persistence-review-batch445.md).
- Defines one sanitized execution-route copy used by both TaskPlanner and ExecutionOrchestrator while preserving the original route and selected-subject override.
- Recommends additive nested status: engine_execution.graph_capability for execution diagnostics and lesson.visual_status for successful text-only lesson state; status is attached by API code, not model output.
- Confirms existing lesson_content JSONB object supports additive nested metadata within its 262,144-byte constraint; no migration/column/RLS/grant/activity-event change is needed.
- Audits app/page.tsx runtime spreads: additive keys are preserved but no graph-unavailable UI banner is rendered; G1 does not change frontend and must not claim visible status.
- Defines RC-01–RC-10 compatibility cases, including guest/authenticated, graph-only, mixed graph+arithmetic, generation failure and persistence behavior.
- No source, frontend, tests, migration, dependency, CI, worker, PR, merge or deployment changes.
- **Next:** Batch 446 — D-01 G1 full consumer/contract inventory and backward-compatibility test design.


## Batch 446 — D-01 G1 Full Consumer Inventory and Backward-Compatibility Test Design

- **Document:** [451 — D-01 G1 Full Consumer/Contract Inventory and Backward-Compatibility Test Design](451-d01-g1-full-consumer-inventory-and-backward-compatibility-test-design-batch446.md).
- Audits the pinned full repository tree and identifies app/page.tsx as the production browser consumer; maps Python API tests, E2E fixture, planner/orchestrator tests, normalizer tests and persistence-adjacent tests.
- Finds the important non-graph route identity assertion in tests/test_engine_lesson_context.py; G1 route copy must be conditional on an actual graph request.
- Preserves TaskPlanner graph planning and direct EngineRegistry graph-handler tests as internal contracts; G1 is an API boundary gate.
- Defines BC-01–BC-20 for legacy/missing/unknown additive fields, invalid status combinations, graph route-copy, selected-subject override, mixed execution, persistence, guest and voice behavior.
- Requires new generate_lesson authorization argument to be keyword-only, appended after existing parameters, and default-false; no request model or environment override.
- No source, tests, frontend, schema, migration, CI, worker, PR, merge or deployment changes.
- **Next:** Batch 447 — D-01 G1 response-state machine, error precedence and status transition invariants.


## Batch 447 — D-01 G1 Response-State Machine and Status Transition Invariants

- **Document:** [452 — D-01 G1 Response-State Machine, Error Precedence and Status Transition Invariants](452-d01-g1-response-state-machine-and-status-transition-invariants-batch447.md).
- Separates graph request/policy, non-graph execution, lesson generation and persistence into independent state dimensions.
- Defines G1 reachable graph states, transition rules T01–T11, status invariants, error precedence and 12 contradictory-state rejection conditions.
- Defines SM-01–SM-15 deterministic transition cases for graph-only, mixed arithmetic/subject execution, planner/orchestrator failure, AI failure, guest/authenticated persistence and model-generated graph draws on non-graph routes.
- Explicitly preserves non-graph route identity and the no_matching_capability compatibility conversion; graph diagnostics never overwrite overall non-graph execution status.
- No source, tests, dependencies, CI, frontend, migration, worker, PR, merge or deployment changes.
- **Next:** Batch 448 — D-01 G1 state-machine invariant coverage, test oracle and failure-injection matrix.


## Batch 448 — D-01 G1 State-Invariant Coverage, Independent Test Oracle and Failure Injection

- **Document:** [453 — D-01 G1 State-Machine Invariant Coverage, Test Oracle and Failure-Injection Matrix](453-d01-g1-state-invariant-coverage-oracle-and-failure-injection-batch448.md).
- Maps I-01–I-20 invariants to normalizer, AI generation, planner/orchestrator, API, persistence and adjacent regression tests.
- Defines independent O0–O5 test-oracle tiers; expected statuses/route states must be test-owned literals and cannot be computed by production helpers.
- Defines FI-01–FI-20 fault injections across auth, rate limits, router, optional imports, validator, planner, orchestrator, graph handler, AI generation and persistence.
- Adds bounded state-combination property tests and explicit CI collection evidence requirements; forbids synthetic graph geometry or fake graph success.
- No source, tests, fixtures, dependencies, CI, frontend, migration, worker, PR, merge or deployment changes.
- **Next:** Batch 449 — D-01 G1 security/trust boundary review and graph authorization non-bypass analysis.


## Batch 449 — D-01 G1 Security/Trust Boundary and Authorization Non-Bypass Review

- **Document:** [454 — D-01 G1 Security/Trust Boundary Review and Graph Authorization Non-Bypass Analysis](454-d01-g1-security-trust-boundary-and-authorization-non-bypass-review-batch449.md).
- Separates execution denial (sanitized route) from output denial (default-deny AI normalizer); both are required.
- Enumerates request-field injection, router prompt influence, selected-subject override, planner/orchestrator split-brain, direct handler calls, model-generated graph draws, optional dependency failure, cached-instance concurrency, environment override and status spoofing.
- Defines SEC-01–SEC-18 invariants and SEC-T01–SEC-T20 negative tests.
- Confirms current API LessonRequest has no graph authorization field; AIEngine instance is cached, so authorization must be per-call and never mutable shared state.
- Clarifies GlobalCore health metadata naming is not the same as the EngineRegistry graph handler; complete call-site/alternate-route closure remains pending Batch 450.
- No source, tests, dependencies, CI, frontend, migration, worker, PR, merge or deployment changes.
- **Next:** Batch 450 — D-01 G1 complete graph call-site inventory, API route enumeration and scope closure.


## Batch 450 — D-01 G1 Complete Graph Call-Site and API Route Scope Closure

- **Document:** [455 — D-01 G1 Complete Graph Call-Site Inventory, API Route Enumeration and Scope Closure](455-d01-g1-complete-graph-callsite-api-route-and-scope-closure-batch450.md).
- Audits all 63 non-package-marker Python source modules under src at the pinned baseline, the API module and targeted test callsites.
- Enumerates all 11 FastAPI routes and confirms only POST /api/lesson reaches TaskPlanner/ExecutionOrchestrator and the EngineRegistry graph handler.
- Traces QuestionRouter → capability_catalog → TaskPlanner → ExecutionOrchestrator → EngineRegistry; distinguishes registry declarations, output validation and GlobalCore health metadata from execution callsites.
- Confirms voice, progress, completion, assessment submission and admin routes do not execute graph_engine.
- Identifies POST /api/assessment/generate as a persisted-lesson consumer that currently serializes all lesson_content into an AI prompt. Adds a required content-only title/steps projection so persisted visual_status is not treated as lesson facts.
- Updates Batch 445/446 documents with assessment metadata isolation and the assessment-generation test inventory.
- No source, tests, frontend, migration, dependencies, CI, worker, PR, merge or deployment changes.
- **Next:** Batch 451 — D-01 G1 implementation readiness gate, exact diff checklist and owner approval record.


## Batch 451 — D-01 G1 Implementation Readiness and Exact Diff Approval Gate

- **Document:** [456 — D-01 G1 Implementation Readiness Gate, Exact Diff Checklist and Owner Approval Record](456-d01-g1-implementation-readiness-and-exact-diff-approval-gate-batch451.md).
- Consolidates G1 source/test boundaries, exact code behavior, status contract, persistence/assessment prompt projection and stop conditions.
- Splits any future implementation into G1-A normalizer, G1-B API route gate and G1-C persistence/assessment metadata isolation.
- Defines pre-implementation baseline tests and post-implementation evidence requirements; no test run is claimed.
- Explicitly records research/documentation permission as granted while source/test/dependency/CI/frontend/database/PR/merge/deployment permission remains ungranted.
- **Readiness:** READY FOR OWNER REVIEW, NOT AUTHORIZED FOR IMPLEMENTATION.
- No source, tests, fixtures, dependencies, CI, frontend, migration, worker, PR, merge or deployment changes.
- **Next:** Batch 452 — D-01 G1 remaining risk register, rollback contract and operational monitoring requirements.


## Batch 452 — D-01 G1 Residual Risk, Rollback and Operational Monitoring

- **Document:** [457 — D-01 G1 Remaining Risk Register, Rollback Contract and Operational Monitoring Requirements](457-d01-g1-risk-register-rollback-and-operational-monitoring-batch452.md).
- Consolidates RSK-01–RSK-20 with qualitative likelihood/impact and mitigation gates.
- Establishes the critical rollback invariant: never return to pre-G1 fail-open behavior; use a G1-safe rollback target or forward-fix/safe failure.
- Defines component-level rollback, safe fixed-field event logging, privacy/retention rules, alert conditions and post-deployment verification.
- Requires no new metrics service or dependency; numeric alert thresholds await measured baseline.
- Post-deployment verification and rollback drill are documented only and have not been executed.
- No source, tests, frontend, migration, CI, PR, merge or deployment changes.
- **Next:** Batch 453 — D-01 G1 cross-document consistency audit and final decision ledger.


## Batch 453 — D-01 G1 Cross-Document Consistency Audit and Final Decision Ledger

- **Document:** [458 — D-01 G1 Cross-Document Consistency Audit and Final Decision Ledger](458-d01-g1-cross-document-consistency-and-final-decision-ledger-batch453.md).
- Cross-checks Batches 443–452 and consolidates 21 canonical decisions.
- Resolves route-copy semantics, persisted assessment metadata, public-vs-internal graph scope and exact test-file boundary.
- Final proposed diff: src/ai_engine.py and api/index.py; tests/test_lesson_graph_normalization_safety.py, tests/test_api_graph_fail_closed.py (new), tests/test_assessment_generation_limits.py. Existing test_engine_lesson_context.py remains unchanged as regression evidence.
- **Decision:** G1 architecture/test design READY FOR OWNER REVIEW; implementation and deployment NOT AUTHORIZED.
- Remaining evidence gaps: CI test collection, pre-change baseline execution, runtime dependency-tier execution and production traffic baseline.
- No source, tests, fixtures, dependencies, CI, frontend, migration, worker, PR, merge or deployment changes.
- **Next:** Batch 454 — D-01 G1 CI workflow collection audit and test execution command verification.


## Batch 454 — D-01 G1 CI Workflow Collection and Test Command Audit

- **Document:** [459 — D-01 G1 CI Workflow Collection Audit and Test Execution Command Verification](459-d01-g1-ci-workflow-collection-and-command-audit-batch454.md).
- Inspects both workflow files at pinned baseline: mindloom-tests.yml and engine-dependency-audit.yml.
- Confirms core Python command is python -m unittest discover -s tests -v on Python 3.12; the proposed new test_api_graph_fail_closed.py will be collected if it uses unittest.TestCase and test_ methods.
- Confirms root + optional science-core dependencies are installed in the core job, so G1 missing-import behavior requires the isolated subprocess test.
- Distinguishes core unittest job, dependency contract job, optional adapter smoke matrix, frontend E2E/build and manual live topic benchmark.
- No CI workflow change is required; no workflow run or test execution was performed.
- **Next:** Batch 455 — D-01 G1 baseline test risk, optional-dependency environment matrix and CI gap closure plan.


## Batch 455 — D-01 G1 Dependency-Tier Matrix and CI Gap Closure Plan

- **Document:** [460 — D-01 G1 Baseline Test Risk, Optional-Dependency Environment Matrix and CI Gap Closure Plan](460-d01-g1-dependency-tier-and-ci-gap-closure-plan-batch455.md).
- Defines T0 root-only, T1/T2 partial NumPy/SymPy, T3 science-core, validator-invalid/raising and isolated internal-authorized test tiers.
- Separates G1-focused tests from the direct EngineRegistry graph-handler test, which remains a T3 internal diagnostic.
- Defines a root-only focused verification procedure using an isolated interpreter; the commands are planned, not run.
- Confirms no workflow change is required; core CI's optional science-core installation means G1-09 subprocess import isolation remains necessary.
- No source, tests, dependencies, CI, frontend, migration, worker, PR, merge or deployment changes.
- **Next:** Batch 456 — D-01 G1 test fixture design, real AIEngine normalization integration and safe API test harness.


## Batch 456 — D-01 G1 Real AIEngine Normalizer Test Harness and Fixture Design

- **Document:** [461 — D-01 G1 Test Fixture Design, Real AIEngine Normalization Integration and Safe API Test Harness](461-d01-g1-real-ai-normalizer-test-harness-and-fixture-design-batch456.md).
- Designs a deterministic fake completion client while keeping real AIEngine.generate_lesson, prompt construction, JSON parsing, normalization, retry and sequence validation active.
- Defines a valid advanced-level lesson fixture, retry response queue, per-call normalizer spy, and real TaskPlanner/ExecutionOrchestrator recording subclasses.
- Requires graph-handler spy to remain uncalled while real safe_arithmetic may execute in mixed requests; no synthetic graph coordinates or fake graph success.
- Defines API/persistence/assessment seams with no live provider, network or Supabase writes; recording state is per test instance.
- No source, tests, fixtures, dependencies, CI, frontend, migration, PR, merge or deployment changes.
- **Next:** Batch 457 — D-01 G1 test fixture contract validation, retry/failure semantics and API threadpool isolation.


## Batch 457 — D-01 G1 Test Fixture Contract Validation, Retry/Failure Semantics and API Threadpool Isolation

- **Document:** [462 — D-01 G1 Test Fixture Contract Validation, Retry/Failure Semantics and API Threadpool Isolation](462-d01-g1-test-fixture-contract-validation-retry-failure-and-threadpool-isolation-batch457.md).
- Re-audits pinned application source baseline `9fc8cbb210a758fcd88481487e007f64ad81f6ac` and records exact blob SHAs/line locations for AIEngine, provider policy, API, planner, orchestrator and rate-limit helpers.
- Confirms advanced prompt count is four steps; normalizer minimum/maximum is 3/14; sequence units are 1–4 in the base schema/normalizer but 1–3 in the correction prompt. Canonical retry fixture is narrowed to 1–3 units pending an owner decision to reconcile the prompt.
- Defines 12 deterministic retry/failure cases, including the important distinction that finish_reason=`length` stops the same-model correction loop and advances to the next model.
- Records process-local LRU singleton behavior for `_ai` and `_orchestrator`, explicit rate-limit/Supabase isolation, request-keyed thread-safe fake responses, worker-thread identity proof, concurrency controls and cancellation limitations.
- Notes Batch 456's `allow_graph_draw` recording wrapper is post-G1-A only: the pinned baseline still exposes `_normalize(lesson)` without that parameter.
- External runtime references: Starlette thread pool, AnyIO worker/cancellation semantics and FastAPI async testing; current upstream thread limit is not assumed to be the deployed project limit because dependencies are not pinned.
- No source, tests, fixtures, dependencies, CI, frontend, database, PR, merge or deployment changes; no tests executed.
- **Next:** Batch 458 — D-01 G1 test-to-requirement traceability, exact case IDs and independent assertion oracles.


## Batch 458 — D-01 G1 Test-to-Requirement Traceability and Independent Assertion Oracles

- **Document:** [463 — D-01 G1 Test-to-Requirement Traceability, Exact Case IDs and Independent Assertion Oracles](463-d01-g1-test-to-requirement-traceability-and-independent-oracles-batch458.md).
- Reconciles G1-01–20, I-01–20, FI-01–20, SEC-01–18/SEC-T01–20, BC-01–20 and SM-01–15 into canonical executable case IDs.
- Defines independent oracle tiers O0–O9 and anti-circular assertion rules for route immutability, planner/orchestrator validation, normalizer output, graph-handler non-invocation, persistence equality and threadpool dispatch.
- Establishes canonical NRM-001–010, GEN-001–012, API-001–021, PERSIST-001–008, CONC-001–006 and COMPAT-001–007 case families.
- Preserves the exact G1 diff boundary and distinguishes unchanged regression evidence from approved future test edit targets.
- Adds test collection/status semantics and zero-tolerance gates; static collection is not a passing test result.
- No source, tests, fixtures, dependencies, CI, frontend, database, PR, merge or deployment changes; no tests executed.
- **Next:** Batch 459 — D-01 G1 test fixture inventory, deterministic payload goldens and test-data/oracle separation.


## Batch 459 — D-01 G1 Test Fixture Inventory and Deterministic Payload Golden

- **Document:** [464 — D-01 G1 Test Fixture Inventory, Deterministic Payload Goldens and Test-Data/Oracle Separation](464-d01-g1-test-fixture-inventory-and-deterministic-payload-goldens-batch459.md).
- Pins the actual advanced lesson fixture to four steps and exactly one sequence unit per step, matching the base prompt at src/ai_engine.py:461.
- Corrects the earlier mistaken summary: base prompt requires exactly one unit; correction prompt permits 1–3; normalizer accepts 1–4. Batch 456/457 documents and Batch 458 traceability were updated accordingly.
- Adds the G1-ADV-GRAPH-01 canonical lesson fixture with graph/math/text draws, no graph coordinates and no real learner/source data.
- Records canonical compact JSON length 1,313 bytes and SHA-256 `7bc9f963fd23cd3f531aed157835a244163911b8f4f176395bf5a8b048a66475`; digest algorithm is explicitly Python JSON serialization, not JCS.
- Defines invalid JSON/sequence/truncation/metadata/expression variants and separates input goldens from expected normalization, provider-call and persistence oracles.
- Confirms graph_spec imports NumPy/SymPy at module import and _clean is a syntax filter, not a graph correctness oracle.
- No fixture file, source, tests, dependencies, CI, frontend, database, PR, merge or deployment changes; no tests executed.
- **Next:** Batch 460 — D-01 G1 test harness architecture, patch topology and fixture execution order.


## Batch 460 — D-01 G1 Test Harness Architecture, Patch Topology and Fixture Execution Order

- **Document:** [465 — D-01 G1 Test Harness Architecture, Patch Topology and Fixture Execution Order](465-d01-g1-test-harness-patch-topology-and-fixture-execution-order-batch460.md).
- Defines patch targets at the exact production lookup sites for validator, provider transport, reference lookup, router, planner, orchestrator, registry, API factories, rate limiting, auth, persistence and threadpool.
- Preserves real AIEngine generation/normalization, TaskPlanner, ExecutionOrchestrator, _validate_plan and non-graph arithmetic execution; graph handler is guarded by a spy.
- Specifies route identity/copy assertions, guest/authenticated persistence capture and worker-thread observation.
- Corrects LRU lifecycle assumptions: warm cached objects are shared; concurrent cold misses may call the underlying factory more than once.
- Defines LIFO cleanup ordering so patches restore before original LRU caches are cleared; covers assertion failure, setUp failure, concurrency and cancellation cleanup.
- Confirms IsolatedAsyncioTestCase/HTTPX ASGITransport is an in-process option and the pinned API has no lifespan hooks.
- External references: Python functools/unittest, FastAPI async tests, Starlette threadpool and AnyIO threads.
- No source, tests, fixtures, dependencies, CI, frontend, database, PR, merge or deployment changes; no tests executed.
- **Next:** Batch 461 — D-01 G1 source-to-test call graph, patch interaction audit and hidden bypass closure.


## Batch 461 — D-01 G1 Source-to-Test Call Graph, Patch Interaction Audit and Hidden Bypass Closure

- **Document:** [466 — D-01 G1 Source-to-Test Call Graph, Patch Interaction Audit and Hidden Bypass Closure](466-d01-g1-source-to-test-call-graph-patch-interaction-and-bypass-closure-batch461.md).
- Re-traces the pinned public route: API auth/rate limit → _create_lesson → QuestionRouter → selected-subject override → TaskPlanner → ExecutionOrchestrator → AIEngine.generate_lesson → _normalize → persistence.
- Confirms the public AIEngine.generate_lesson call site at api/index.py:276 and exact router/planner/orchestrator/registry/output-validator source locations.
- Confirms a baseline fail-open defect: when graph_spec import fails, _clean_expr=None is treated as valid by the current normalizer. G1 must explicitly default-deny missing validators.
- Clarifies route snapshot timing: the G1 original route is post-selected-subject override and post-level assignment; the sanitized copy is created immediately before planning.
- Finds downstream metadata exposure: /api/assessment/generate serializes full lesson_content at api/index.py:647. Requires title/steps projection so visual_status and operational metadata are not sent to assessment generation.
- Confirms the browser currently renders graph draws through the generic preformatted-text branch; no graph plot renderer is present in the pinned frontend.
- Notes ten module-level tests across tests/test_ai_engine_generation_retry.py (six) and tests/test_model_output_budgets.py (four) are not collected by unittest discovery; new GEN tests must be class-based.
- Corrects Batch 460 route-snapshot wording. No source, tests, dependencies, CI, frontend, database, PR, merge or deployment changes; no tests executed.
- **Next:** Batch 462 — D-01 G1 exact source diff design, status placement and assessment projection contract.


## Batch 462 — D-01 G1 Exact Source Diff, Status Placement and Assessment Projection Contract

- **Document:** [467 — D-01 G1 Exact Source Diff Design, Status Placement and Assessment Projection Contract](467-d01-g1-exact-source-diff-status-placement-and-assessment-projection-batch462.md).
- Defines the exact internal normalizer signature and strict graph predicate: allow_graph_draw must be literal True, validator must be callable, exception-free and return a non-empty string; all other cases downgrade to text.
- Confirms generate_lesson never exposes a graph authorization parameter and the public API always uses default false.
- Specifies post-selected-subject route handling, one sanitized shallow copy, same-object planner/orchestrator use, and preservation of non-graph identity.
- Pins graph diagnostic fields requested=true, executed=false, status=UNAVAILABLE, reason=graph_visual_pipeline_not_ready; lesson.visual_status=DEGRADED_TEXT_ONLY only after successful generation.
- Defines failure precedence and preserves no_matching conversion, execution status, guest no-write and authenticated exact persistence.
- Specifies assessment prompt projection to title/steps only, excluding visual_status, graph/execution metadata and provider diagnostics.
- Preserves G1-A/B/C staged scope and exact source/test file boundary. No source, tests, fixtures, dependencies, CI, frontend, database, PR, merge or deployment changes; no tests executed.
- **Next:** Batch 463 — D-01 G1 adversarial source-diff review, error-precedence matrix and minimal regression blast radius.


## Batch 463 — D-01 G1 Adversarial Source-Diff Review and Error Precedence

- **Document:** [468 — D-01 G1 Adversarial Source-Diff Review, Error-Precedence Matrix and Minimal Regression Blast Radius](468-d01-g1-adversarial-source-diff-error-precedence-and-regression-blast-radius-batch463.md).
- Corrects graph-request route sanitization from shallow to deep copy: ExecutionOrchestrator passes nested engine_payload through GlobalCore to subject handlers by reference, so a shallow copy cannot guarantee original-route immutability.
- Preserves non-graph route object identity; graph route uses copy.deepcopy after selected-subject override and level assignment, then removes only graph_expression.
- Clarifies validator tests G1-01–03 must explicitly set allow_graph_draw=True to exercise missing/None/raising validator behavior; default-false tests are separate.
- Defines request-to-assessment failure precedence and all FI-01–20 stage outcomes, including router, planner, execution, generation, persistence and later assessment.
- Records that planner/orchestrator failures preserve their status, graph diagnostic remains separate, visual_status is success-only, guest no-write and persistence exceptions cannot claim saved=true.
- Reconciles route-copy and validator-test recommendations across documents 450, 452, 456, 458, 461 and 462.
- No source, tests, fixtures, dependencies, CI, frontend, database, PR, merge or deployment changes; no tests executed.
- **Next:** Batch 464 — D-01 G1 source patch pseudocode, exact function-level change order and review checklist.


## Batch 464 — D-01 G1 Source Patch Pseudocode and Function-Level Change Order

- **Document:** [469 — D-01 G1 Source Patch Pseudocode, Exact Function-Level Change Order and Review Checklist](469-d01-g1-source-patch-pseudocode-and-function-change-order-batch464.md).
- Defines function-level pseudocode for AIEngine._normalize, _create_lesson and generate_assessment; no executable patch was applied.
- Pins normalizer validation to literal allow_graph_draw=True plus callable validator returning a non-empty string; missing/None/False/empty/non-string/raising outcomes deny.
- Specifies graph-route copy.deepcopy after selected-subject override/level, removal of only graph_expression, and identical copy object to planner/orchestrator.
- Defines diagnostic placement after no_matching conversion and success-only lesson.visual_status; preserves failure, execution, persistence and guest semantics.
- Defines assessment title/steps projection without mutating stored lesson and exact test order for G1-A/B/C.
- No source, tests, fixtures, dependencies, CI, frontend, database, PR, merge or deployment changes; no tests executed.
- **Next:** Batch 465 — D-01 G1 code-review threat model, mutation matrix and negative-control completeness.


## Batch 465 — D-01 G1 Code-Review Threat Model and Negative-Control Completeness

- **Document:** [470 — D-01 G1 Code-Review Threat Model, Mutation Matrix and Negative-Control Completeness](470-d01-g1-code-review-threat-model-mutation-matrix-and-negative-controls-batch465.md).
- Defines authorization, validator, expression, request/model/environment, route/plan, status, persistence, assessment and concurrency threat controls.
- Adds negative controls for non-boolean/truthy allow_graph_draw values, validator False/empty/non-string/exception results, malformed expressions, environment/request spoofing and forged graph plans.
- Requires deep route copy for graph requests and nested payload non-aliasing; non-graph route identity remains unchanged.
- Documents authenticated partial-write nuance: learning_sessions may commit before activity_events fails; G1 does not claim transaction rollback or saved=true.
- Separates fixed safety invariants from out-of-scope renderer, frontend, dependency, CI and operational work.
- No source, tests, fixtures, dependencies, CI, frontend, database, PR, merge or deployment changes; no tests executed.
- **Next:** Batch 466 — D-01 G1 owner-approval package, fixed safety invariants and unresolved decision register.


## Batch 466 — D-01 G1 Owner-Approval Package and Fixed Safety Invariants

- **Document:** [471 — D-01 G1 Owner-Approval Package, Fixed Safety Invariants and Unresolved Decision Register](471-d01-g1-owner-approval-package-fixed-invariants-and-decision-register-batch466.md).
- Consolidates 20 fixed safety invariants, exact five-file implementation/test scope, G1-A/B/C stages and deterministic test/evidence requirements.
- Separates non-negotiable fail-closed constraints from ten owner decisions (prompt sequence contract, internal positive test branch, frontend status, graph renderer, internal graph-engine retention, persistence idempotency, timeouts, dependency pinning, logging and deployment).
- Explicitly states that research permission does not authorize implementation, merge or deployment.
- No source, tests, fixtures, dependencies, CI, frontend, database, PR, merge or deployment changes; no tests executed.
- **Next:** Batch 467 — D-01 G1 approval-package consistency audit, source/document version lock and final evidence index.


## Batch 467 — D-01 G1 Approval-Package Consistency and Source Version Lock

- **Document:** [472 — D-01 G1 Approval-Package Consistency Audit, Source/Document Version Lock and Final Evidence Index](472-d01-g1-approval-package-consistency-source-version-lock-and-evidence-index-batch467.md).
- Revalidates current main at `9fc8cbb210a758fcd88481487e007f64ad81f6ac`, production blobs for `src/ai_engine.py` and `api/index.py`, and the current documentation branch head at audit start.
- Confirms the documentation branch remains diverged from main and is not a safe implementation base; the two production source blobs differ between branches. A fresh implementation branch from then-current main is mandatory after explicit approval.
- Reconciles 64 canonical scenarios (10 NRM, 12 GEN, 21 API, 8 PERSIST, 7 COMPAT and 6 CONC), plus three unchanged regression references; these are not 64 new test methods.
- Reconciles G1-01–20, SM-01–15, I-01–20, FI-01–20, SEC-01–18, SEC-T01–20 and BC-01–20. Adds a separate FSI-01–20 to I/case crosswalk without conflating the namespaces.
- Records the BC-01/BC-06 existing-E2E-only limitation, exact five-file proposed diff, current source locations, persistence partial-write nuance and prompt sequence mismatch.
- No source, tests, fixtures, dependencies, CI, frontend, database, migration, PR, merge, rebase or deployment changes; no tests executed.
- **Next:** Batch 468 — D-01 G1 owner-approval decision semantics, approval evidence and implementation-branch handoff gate.


## Batch 468 — D-01 G1 Approval Semantics and Implementation-Branch Handoff

- **Document:** [473 — D-01 G1 Owner-Approval Decision Semantics, Approval Evidence and Implementation-Branch Handoff Gate](473-d01-g1-owner-approval-decision-semantics-approval-evidence-and-branch-handoff-batch468.md).
- Defines explicit approval states and prohibits inferring source/test permission from general "allow", "next" or research-continuation messages.
- Separates G1-A/B/C stage approvals, stage exit gates, partial approval/rejection, stale approval and source-drift handling.
- Defines fresh implementation branch creation from the exact approved current-main SHA; the documentation branch remains a hard no-go as implementation base.
- Separates source/test edits, deterministic test execution, dependency/CI/frontend/database changes, PR creation, merge and deployment permissions.
- Adds an approval receipt schema and current approval ledger; all G1 stages remain PENDING/BLOCKED pending explicit owner approval.
- No implementation branch, source/test edits, test execution, CI/dependency/frontend/database changes, PR, merge, rebase or deployment.
- **Next:** Batch 469 — D-01 G1 implementation handoff preflight checklist and Stage-A baseline evidence receipt design.


## Batch 469 — D-01 G1 Implementation Preflight and Stage-A Evidence Receipt

- **Document:** [474 — D-01 G1 Implementation Handoff Preflight Checklist and Stage-A Baseline Evidence Receipt Design](474-d01-g1-implementation-handoff-preflight-and-stage-a-evidence-receipt-design-batch469.md).
- Revalidates current-main CI workflow behavior: a `work/**` push triggers unit tests, disposable PostgreSQL migration validation and frontend build; the live Groq topic benchmark is manual-dispatch-only.
- Clarifies that G1 tests must not call live provider/Supabase services, while existing CI setup may install packages over the network and run unrelated disposable PostgreSQL/frontend jobs.
- Defines P0–P8 fail-fast preflight, exact stage path allowlists, baseline/focused/full unittest commands, immutable evidence receipt fields and workflow run receipt.
- Requires source/blob lock, clean tree, approved branch ancestry, independent oracle, test discovery and no-live-service assertions before stage acceptance.
- No implementation branch created; no source/test edits or test execution; no CI, dependency, frontend, database, PR, merge or deployment changes.
- **Next:** Batch 470 — D-01 G1 evidence receipt semantic validation, reproducibility and tamper-detection rules.


## Batch 470 — D-01 G1 Evidence Receipt Validation and Tamper Detection

- **Document:** [475 — D-01 G1 Evidence Receipt Semantic Validation, Reproducibility and Tamper-Detection Rules](475-d01-g1-evidence-receipt-semantic-validation-reproducibility-and-tamper-detection-batch470.md).
- Defines strict receipt schema and semantic consistency across approval, stage, source tree/blob IDs, branch ancestry, diff, runtime, dependency tier, test IDs and results.
- Defines unittest result-count reconciliation, required-case collection/pass rules and separate BASELINE_RECORDED versus PASS semantics.
- Specifies digest domains, artifact retrieval verification, duplicate/superseded/tampered receipt handling and deterministic rerun comparison.
- Adds RCP001–RCP024 failure codes and independent review checklist; does not claim SHA-256 alone proves authorship.
- No receipt, schema, fixture, parser, test, artifact, CI or implementation created; no tests executed.
- **Next:** Batch 471 — D-01 G1 evidence receipt adversarial mutation catalogue and golden-vector protocol.


## Batch 471 — D-01 G1 Receipt Adversarial Mutations and Golden Vectors

- **Document:** [476 — D-01 G1 Evidence Receipt Adversarial Mutation Catalogue and Golden-Vector Protocol](476-d01-g1-evidence-receipt-adversarial-mutation-catalogue-and-golden-vector-protocol-batch471.md).
- Defines `G1-PYJSON-CANON-v1` as a Python-only canonical receipt profile, explicitly not RFC 8785/JCS.
- Adds four exact UTF-8/byte-length/SHA-256 golden vectors and eight rejection vectors for duplicate keys, invalid types, floats, NaN, surrogate and Unicode handling.
- Defines RM-001–RM-046 one-defect mutations across approval, branch/source, command/runtime, test counts, artifacts, lifecycle and reviewer evidence.
- Adds receipt state-machine cases, synthetic-fixture restrictions, failure precedence and reproducibility rules.
- No receipt schema, fixture, validator, tests, CI, implementation branch or source changes; no tests executed.
- **Next:** Batch 472 — D-01 G1 evidence receipt cross-run reconciliation and stage acceptance decision matrix.


## Batch 472 — D-01 G1 Cross-Run Evidence Reconciliation and Stage Acceptance

- **Document:** [477 — D-01 G1 Evidence Receipt Cross-Run Reconciliation and Stage Acceptance Decision Matrix](477-d01-g1-evidence-receipt-cross-run-reconciliation-and-stage-acceptance-matrix-batch472.md).
- Separates baseline, focused, full-suite, CI, source/diff, safety and independent-review evidence; no layer substitutes for another.
- Defines stage-specific G1-A/B/C canonical case and receipt requirements, including API-010/persistence being completed in G1-C rather than counted as G1-B.
- Defines local-vs-CI disagreement handling, required-case skip/failure behavior, rerun/flakiness handling and existing workflow job reconciliation.
- Separates EVIDENCE_VALIDATED, REVIEWED, STAGE_ACCEPTED, MERGE_READY and DEPLOY_READY; stage acceptance is not merge/deploy permission.
- No receipt, implementation, test or CI run created; no source/test/CI/dependency/frontend/database/merge/deployment changes.
- **Next:** Batch 473 — D-01 G1 Stage-A test/source traceability and minimal change review matrix.


## Batch 473 — D-01 G1 Stage-A Source/Test Traceability and Minimal Change Review

- **Document:** [478 — D-01 G1 Stage-A Test/Source Traceability and Minimal Change Review Matrix](478-d01-g1-stage-a-source-test-traceability-and-minimal-change-review-matrix-batch473.md).
- Re-audits the pinned normalizer at `src/ai_engine.py:504–585`, the public generation call at line 742, the optional graph cleaner and the four existing graph-axis tests.
- Defines the exact G1-A default-deny predicate and maps NRM-001–010 to independent assertions.
- Requires the four existing axis tests to use the explicit internal test branch with a deterministic cleaner stub; keeps the five teaching-sequence tests unchanged.
- Specifies NRM-009 as a fresh child-process import-blocking proof, distinct from a parent-process `_clean_expr=None` unit case.
- Defines production/test diff review and forbidden scope; no source/test edits, fixtures, tests or receipts created; no tests executed.
- **Next:** Batch 474 — D-01 G1 Stage-A adversarial normalizer mutation matrix and validator-exception precedence.


## Batch 474 — D-01 G1 Stage-A Adversarial Normalizer and Validator Precedence

- **Document:** [479 — D-01 G1 Stage-A Adversarial Normalizer Mutation Matrix and Validator-Exception Precedence](479-d01-g1-stage-a-adversarial-normalizer-mutation-and-validator-exception-precedence-batch474.md).
- Defines strict authorization-value and expression-shape matrices, validator availability/return-type cases and exact gate precedence.
- Requires ordinary `Exception` containment while not swallowing `BaseException` process-control exceptions.
- Preserves the two-graph limit and axis behavior; records the existing graph-count-before-sequence-validation nuance as out of G1-A scope.
- Defines independent literal assertions for downgrade, validator call counts, internal positive branch, graph count, axes and sequence preservation.
- No source/test edits, fixtures, test execution, dependency/CI/frontend/database changes or deployment.
- **Next:** Batch 475 — D-01 G1 Stage-A regression blast-radius and existing-test compatibility audit.


## Batch 475 — D-01 G1 Stage-A Regression Blast-Radius and Existing-Test Compatibility

- **Document:** [480 — D-01 G1 Stage-A Regression Blast-Radius and Existing-Test Compatibility Audit](480-d01-g1-stage-a-regression-blast-radius-and-existing-test-compatibility-audit-batch475.md).
- Scans all 65 tracked `tests/test_*.py` modules for `_normalize(`, `allow_graph_draw` and `_clean_expr`.
- Finds direct normalizer calls in exactly three files: graph-normalization safety (four graph-retention tests need refactor), teaching-sequence contract (five unchanged math/text/sequence calls), and generation-retry (four text-only call expressions in six uncollected module-level tests).
- Confirms no existing test uses the proposed authorization keyword or cleaner patch seam; the keyword-only signature preserves existing one-argument calls.
- Corrects Document 471's regression-only inventory to include the uncollected generation-retry and model-output-budget modules, explicitly not counting them as CI evidence.
- No source/test edits or execution; no tests, fixtures, CI, dependencies, frontend, database or deployment changes.
- **Next:** Batch 476 — D-01 G1 Stage-A test collection, optional-import isolation and baseline regression evidence closure.


## Batch 476 — D-01 G1 Stage-A Test Collection and Optional-Import Isolation

- **Document:** [481 — D-01 G1 Stage-A Test Collection, Optional-Import Isolation and Baseline Regression Evidence Closure](481-d01-g1-stage-a-test-collection-optional-import-isolation-and-baseline-evidence-closure-batch476.md).
- Defines unittest collection requirements and distinguishes collected methods from ten uncollected module-level legacy test functions.
- Specifies NRM-009 fresh child-process import blocking, temporary cwd, minimal environment, import-finder order, bounded timeout and exact downgrade assertion.
- Defines pre-change baseline, focused normalizer, teaching-sequence, full-suite and exact-commit CI receipt matrix.
- Clarifies no-live-provider/Supabase requirements for G1 test code versus existing CI package-install, disposable PostgreSQL and frontend jobs.
- No child process, test command, fixture or implementation was executed/created; no source/test/CI/dependency changes.
- **Next:** Batch 477 — D-01 G1 Stage-A test oracle independence and fixture minimality audit.


## Batch 477 — D-01 G1 Stage-A Oracle Independence and Fixture Minimality

- **Document:** [482 — D-01 G1 Stage-A Test Oracle Independence and Fixture Minimality Audit](482-d01-g1-stage-a-test-oracle-independence-and-fixture-minimality-audit-batch477.md).
- Defines a minimal three-step graph/math/text normalizer fixture with one valid sequence unit per step.
- Records the 736-byte Python-JSON fixture digest `653e42711fb40ef5196a2525b300a48e3727978b3a3d573e72a6f2ffbcc21421`; explicitly not JCS.
- Separates input fixture, literal expected output and controlled validator behavior; maps NRM-001–010 and eight additional validator-return subcases.
- Keeps axis regression fixtures separate and defines immutable fixture isolation and oracle independence.
- No fixture file, source/test edit or test execution; G1-A remains PENDING OWNER APPROVAL.
- **Next:** Batch 478 — D-01 G1 Stage-A test fixture mutation isolation and property-boundary review.


## Batch 478 — D-01 G1 Stage-A Fixture Mutation Isolation and Property Boundaries

- **Document:** [483 — D-01 G1 Stage-A Test Fixture Mutation Isolation and Property-Boundary Review](483-d01-g1-stage-a-fixture-mutation-isolation-and-property-boundary-review-batch478.md).
- Defines ISO-01–08 fixture mutation-isolation checks and deterministic finite property matrices for authorization, expression type, validator result and exception behavior.
- Adds graph-count boundary cases GC-01–07 and preserves the existing graph-count-before-sequence-validation nuance as out of G1-A scope.
- Recommends standard-library unittest subTests instead of adding Hypothesis/Faker/random dependencies.
- Reaffirms fixture digest/version and literal expected-value independence.
- No fixture, test, source, dependency, CI or implementation changes; no tests executed.
- **Next:** Batch 479 — D-01 G1 Stage-A normalizer change pseudocode, review diff boundary and rollback safety.


## Batch 479 — D-01 G1 Stage-A Normalizer Pseudocode and Safe Rollback

- **Document:** [484 — D-01 G1 Stage-A Normalizer Change Pseudocode, Review Diff Boundary and Rollback Safety](484-d01-g1-stage-a-normalizer-change-pseudocode-review-boundary-and-rollback-safety-batch479.md).
- Defines the minimal default-deny normalizer control flow, strict validator result contract and ordinary Exception containment.
- Preserves original expression output, graph count, axis behavior, sequence logic and the public one-argument `generate_lesson` call.
- Confirms the two-file G1-A diff boundary and exact review checklist.
- Defines safe rollback/forward-fix paths; explicitly prohibits reverting to the pre-G1 fail-open `_clean_expr is None` behavior.
- No source patch or test execution; G1-A remains PENDING OWNER APPROVAL.
- **Next:** Batch 480 — D-01 G1 Stage-A review-ready requirement-to-diff traceability and final owner decision brief.


## Batch 480 — D-01 G1-A Review-Ready Traceability and Owner Decision Brief

- **Document:** [485 — D-01 G1 Stage-A Review-Ready Requirement-to-Diff Traceability and Final Owner Decision Brief](485-d01-g1-stage-a-review-ready-traceability-and-owner-decision-brief-batch480.md).
- Consolidates G1-01–10, NRM-001–010, invariants/security mapping, exact one-function source change and two-file allowlist.
- Reconfirms the pinned main SHA/tree and G1-A source/test blob IDs.
- Explicitly states G1-A alone does not block public graph execution before G1-B route sanitization; it must not be deployed as a complete safety release.
- Defines baseline/focused/full-suite/CI evidence and no-go conditions; G1-A remains PENDING OWNER APPROVAL.
- No source/test edits, test execution, implementation branch, PR, merge or deployment.
- **Next:** Batch 481 — D-01 G1-A owner decision record semantics, approval expiry and reconfirmation checklist.


## Batch 481 — D-01 G1-A Owner Decision, Expiry and Reconfirmation

- **Document:** [486 — D-01 G1-A Owner Decision Record Semantics, Approval Expiry and Reconfirmation Checklist](486-d01-g1a-owner-decision-record-semantics-expiry-and-reconfirmation-batch481.md).
- Defines APPROVE/REJECT/DEFER/REVISE_SCOPE outcomes and exact minimum approval content for G1-A only.
- Adds explicit/event-based expiry, source/main/test/workflow drift invalidation, revocation and reconfirmation procedure.
- Requires a fresh implementation branch from the approved exact main SHA; approval and branch creation are separate events.
- Reaffirms G1-A does not block public route execution and cannot be deployed as the complete public safety fix without G1-B.
- No approval request sent, no implementation branch, source/test edit or test execution.
- **Next:** Batch 482 — D-01 G1-A owner approval preflight simulation and stale-baseline decision table.


## Batch 482 — D-01 G1-A Approval Preflight Simulation and Stale-Baseline Decisions

- **Document:** [487 — D-01 G1-A Owner Approval Preflight Simulation and Stale-Baseline Decision Table](487-d01-g1a-owner-approval-preflight-simulation-and-stale-baseline-decision-table-batch482.md).
- Defines AP-01–20 approval/preflight scenarios and exact stale-baseline outcomes.
- Clarifies that a precise reference to Document 485 can scope approval, but bare "allow/next/approve G1" does not authorize edits.
- Simulates source/test/workflow/runtime drift, revocation, partial approval and stage sequencing.
- No approval request or decision, implementation branch, source/test edit or test execution.
- **Next:** Batch 483 — D-01 G1-A final source-baseline revalidation and approval-package drift audit.


## Batch 483 — D-01 G1-A Source-Baseline Revalidation and Drift Audit

- **Document:** [488 — D-01 G1-A Final Source-Baseline Revalidation and Approval-Package Drift Audit](488-d01-g1a-final-source-baseline-revalidation-and-approval-package-drift-audit-batch483.md).
- Re-fetches current main, root tree, AIEngine, G1-A test, graph_spec, workflow and science-core manifest.
- Confirms all pinned source/workflow blob IDs match and main remains at the approved baseline.
- Confirms normalizer call-site inventory and two-file G1-A scope remain unchanged.
- Package remains READY FOR OWNER REVIEW but PENDING OWNER APPROVAL; no branch, source/test edit or test execution.
- **Next:** Batch 484 — D-01 G1-A approval-package cross-document consistency and final no-go audit.


## Batch 484 — D-01 G1-A Cross-Document Consistency and Final No-Go Audit

- **Document:** [489 — D-01 G1-A Approval-Package Cross-Document Consistency and Final No-Go Audit](489-d01-g1a-approval-package-cross-document-consistency-and-final-no-go-audit-batch484.md).
- Reconciles G1-A requirements, NRM cases, invariants, source/test paths, normalizer signature, optional-import proof, fixture/digest, CI and approval semantics across Documents 463–488.
- Resolves Document 486/487 approval wording: an explicit G1-A approval referencing Document 485 and its source/test/test-execution scope is sufficient; bare "approve G1-A" remains ambiguous.
- Confirms the exact two-file G1-A scope and no hidden G1-B/C, dependency, CI, frontend, database, PR, merge or deployment permission.
- Final state remains READY FOR OWNER REVIEW, PENDING OWNER APPROVAL; no source/test edits or test execution.
- **Next:** Batch 485 — D-01 G1-A approval-package final integrity check and implementation handoff readiness.


## Batch 485 — D-01 G1-A Approval-Package Final Integrity and Handoff Readiness

- **Document:** [490 — D-01 G1-A Approval-Package Final Integrity Check and Implementation Handoff Readiness](490-d01-g1a-approval-package-final-integrity-and-handoff-readiness-batch485.md).
- Re-fetches main SHA/tree and exact AIEngine, G1-A test and CI workflow blobs; all match the approval package.
- Confirms Document 485–489 cross-references and master plan/README indexing are aligned.
- Marks the package READY TO BEGIN IMPLEMENTATION PREFLIGHT only after explicit G1-A approval.
- No branch, source/test edit, test execution, PR, merge or deployment; G1-A remains PENDING OWNER APPROVAL.
- **Next:** Batch 486 — D-01 G1-A post-approval branch preflight receipt and source-diff review protocol.


## Batch 486 — D-01 G1-A Post-Approval Branch Preflight and Source-Diff Review

- **Document:** [491 — D-01 G1-A Post-Approval Branch Preflight Receipt and Source-Diff Review Protocol](491-d01-g1a-post-approval-branch-preflight-receipt-and-source-diff-review-protocol-batch486.md).
- Defines exact branch ancestry, initial tree/blob, clean-tree and zero-diff checks before any edit.
- Adds PowerShell preflight command examples and a preflight receipt schema.
- Separates branch creation, baseline test execution and source editing into gated steps; dirty trees are never auto-cleaned.
- No branch, preflight receipt, test execution or source/test change; G1-A remains PENDING OWNER APPROVAL.
- **Next:** Batch 487 — D-01 G1-A source-diff review rubric and patch-impact evidence map.


## Batch 487 — D-01 G1-A Source-Diff Review Rubric and Patch-Impact Evidence Map

- **Document:** [492 — D-01 G1-A Source-Diff Review Rubric and Patch-Impact Evidence Map](492-d01-g1a-source-diff-review-rubric-and-patch-impact-evidence-map-batch487.md).
- Defines permitted production/test hunks, forbidden changes, exact G1-01–10 → H1–H7 → NRM-001–010 mapping and semantic review questions.
- Reaffirms FSI-01 public route denial is not completed by G1-A; it remains G1-B.
- Defines mechanical diff checks and ACCEPT/REQUEST_CHANGE/REJECT_SCOPE/REJECT_SAFETY/INCOMPLETE outcomes.
- No patch, diff, test execution or implementation; G1-A remains PENDING OWNER APPROVAL.
- **Next:** Batch 488 — D-01 G1-A Stage-A test failure triage and baseline-delta classification protocol.


## Batch 488 — D-01 G1-A Failure Triage and Baseline-Delta Classification

- **Document:** [493 — D-01 G1-A Stage-A Test Failure Triage and Baseline-Delta Classification Protocol](493-d01-g1a-test-failure-triage-and-baseline-delta-classification-protocol-batch488.md).
- Defines baseline-preexisting, product regression, contract failure, test-design, collection, environment, infrastructure, nondeterministic, external-CI, isolation and source-drift categories.
- Adds exact failure-signature requirements and baseline/post-change comparison matrix.
- Prohibits retry-until-green; preserves first failure and limits default diagnostic attempts to three total.
- Separates G1 test failures from unrelated CI migration/web-build failures and defines safe rollback decisions.
- No tests executed or failures classified; no source/test/CI changes; G1-A remains PENDING OWNER APPROVAL.
- **Next:** Batch 489 — D-01 G1-A failure evidence redaction, log retention and privacy-safe review.


## Batch 489 — D-01 G1-A Failure Evidence Redaction and Privacy-Safe Review

- **Document:** [494 — D-01 G1-A Failure Evidence Redaction, Log Retention and Privacy-Safe Review](494-d01-g1a-failure-evidence-redaction-log-retention-and-privacy-safe-review-batch489.md).
- Defines safe evidence allowlist/prohibited data, redaction-before-hashing, child-process output limits and CI log privacy handling.
- Avoids assumptions about GitHub Actions retention; storage duration/access policy must be confirmed before real artifacts are uploaded.
- Adds reviewer privacy checklist and compromised-artifact response.
- No logs/artifacts, test execution, source/test/CI/storage changes; G1-A remains PENDING OWNER APPROVAL.
- **Next:** Batch 490 — D-01 G1-A Stage-A evidence retention, artifact access and review handoff decision matrix.


## Batch 490 — D-01 G1-A Evidence Retention and Reviewer Handoff

- **Document:** [495 — D-01 G1-A Stage-A Evidence Retention, Artifact Access and Review Handoff Decision Matrix](495-d01-g1a-evidence-retention-artifact-access-and-review-handoff-matrix-batch490.md).
- Defines public-safe vs restricted evidence, owner/implementer/reviewer access, evidence index layout and artifact failure handling.
- Requires repository visibility, Actions retention and storage policy to be checked rather than guessed; no new artifact-upload workflow or storage integration is authorized.
- Defines expiry/deletion and compromised-artifact handling without losing non-sensitive audit metadata.
- No artifact, test, CI, storage or source/test change; G1-A remains PENDING OWNER APPROVAL.
- **Next:** Batch 491 — D-01 G1-A Stage-A evidence index and review handoff checklist.


## Batch 491 — D-01 G1-A Evidence Index and Review Handoff

- **Document:** [496 — D-01 G1-A Stage-A Evidence Index and Review Handoff Checklist](496-d01-g1a-stage-a-evidence-index-and-review-handoff-checklist-batch491.md).
- Defines the consolidated stage evidence index and required receipt set: approval, preflight, baseline, focused, sequence, full-suite, CI, diff, privacy and reviewer.
- Adds missing/expired/inaccessible/compromised artifact handling and exact review handoff order.
- Separates REVIEWED from STAGE_ACCEPTED; missing canonical cases or CI evidence block acceptance.
- No receipt, artifact, branch, test run or source/test change; G1-A remains PENDING OWNER APPROVAL.
- **Next:** Batch 492 — D-01 G1-A review handoff dry-run and evidence completeness simulation.


## Batch 492 — D-01 G1-A Evidence Handoff Dry-Run and Completeness Simulation

- **Document:** [497 — D-01 G1-A Review Handoff Dry-Run and Evidence Completeness Simulation](497-d01-g1a-review-handoff-dry-run-and-evidence-completeness-simulation-batch492.md).
- Defines SIM-01–20 synthetic cases for missing NRM, source mismatch, expired/corrupt artifacts, invalid approval, CI disagreement and stage acceptance.
- Uses explicit NOT RUN placeholders; synthetic evidence cannot be promoted to PASS or STAGE_ACCEPTED.
- Defines actual reviewer handoff replacement requirements and missing/expired artifact behavior.
- No real receipt, artifact, branch, test or CI run; G1-A remains PENDING OWNER APPROVAL.
- **Next:** Batch 493 — D-01 G1-A owner-facing approval summary and implementation stop/go gate.


## Batch 493 — D-01 G1-A Owner-Facing Approval Summary and Stop/Go Gate

- **Document:** [498 — D-01 G1-A Owner-Facing Approval Summary and Implementation Stop/Go Gate](498-d01-g1a-owner-facing-approval-summary-and-implementation-stop-go-gate-batch493.md).
- Consolidates the G1-A fail-open problem, exact two-file scope, NRM-001–010 evidence gate and explicit approval example.
- States G1-A alone does not block public route execution; G1-B is required before claiming public graph safety.
- Defines GO/NO-GO conditions and current permission ledger; current state remains PENDING OWNER APPROVAL.
- No approval request, branch, source/test edit or test execution.
- **Next:** Batch 494 — D-01 G1-A final owner-decision baseline refresh and documentation freeze protocol.


## Batch 494 — D-01 G1-A Final Baseline Refresh and Documentation Freeze

- **Document:** [499 — D-01 G1-A Final Owner-Decision Baseline Refresh and Documentation Freeze Protocol](499-d01-g1a-final-owner-decision-baseline-refresh-and-documentation-freeze-batch494.md).
- Re-fetches main HEAD/tree, AIEngine, G1-A test and core workflow blobs; all match the frozen approval baseline.
- Defines the versioned G1-A package freeze and correction/reconfirmation rules.
- Confirms package consistency and baseline refresh PASS, but owner approval, branch creation, test execution and source edits remain NOT AUTHORIZED.
- No implementation or deployment actions.
- **Next:** Batch 495 — D-01 G1-A post-freeze scope-drift watch and main-branch revalidation protocol.


## Batch 495 — D-01 G1-A Post-Freeze Scope-Drift Watch

- **Document:** [500 — D-01 G1-A Post-Freeze Scope-Drift Watch and Main-Branch Revalidation Protocol](500-d01-g1a-post-freeze-scope-drift-watch-and-main-revalidation-protocol-batch495.md).
- Defines event-triggered read-only checks for main/source/test/cleaner/workflow/dependency/call-site drift.
- Separates documentation-only changes from application-baseline changes and requires versioned addenda for frozen-scope corrections.
- No scheduled monitor, webhook, branch, test execution or source edit created; G1-A remains PENDING OWNER APPROVAL.
- **Next:** Batch 496 — D-01 G1-A final review scope and approval receipt field-level validation.


## Batch 496 — D-01 G1-A Approval Receipt Field-Level Validation

- **Document:** [501 — D-01 G1-A Final Review Scope and Approval Receipt Field-Level Validation](501-d01-g1a-final-review-scope-and-approval-receipt-field-validation-batch496.md).
- Defines required approval receipt fields and exact G1-A values for stage, base SHA, target blobs, two-file allowlist, permitted/prohibited actions and exit gates.
- Adds approval text ambiguity checks, expiry/revocation/downstream linkage rules and APR001–APR020 rejection codes.
- Clarifies receipt digest is not a digital signature or independent owner-identity proof.
- No approval receipt, validator, fixture, source/test edit or test execution; G1-A remains PENDING OWNER APPROVAL.
- **Next:** Batch 497 — D-01 G1-A approval receipt adversarial mutation and scope-escalation test catalogue.


## Batch 497 — D-01 G1-A Approval Receipt Adversarial Mutation and Scope Escalation

- **Document:** [502 — D-01 G1-A Approval Receipt Adversarial Mutation and Scope-Escalation Test Catalogue](502-d01-g1a-approval-receipt-adversarial-mutation-and-scope-escalation-catalogue-batch497.md).
- Defines AM-001–035 approval-field mutations and ST-01–10 state-transition scenarios.
- Covers wrong stage, extra/wildcard paths, stale SHA/blob, contradictory permissions, missing gates, revocation, downstream linkage and merge/deploy escalation.
- Requires all invalid receipts to fail closed; synthetic positive controls cannot become real approval.
- No approval receipt, validator, fixture, branch or test execution; G1-A remains PENDING OWNER APPROVAL.
- **Next:** Batch 498 — D-01 G1-A approval receipt state-machine and revocation race-condition review.


## Batch 498 — D-01 G1-A Approval State Machine and Revocation Race Review

- **Document:** [503 — D-01 G1-A Approval Receipt State-Machine and Revocation Race-Condition Review](503-d01-g1a-approval-receipt-state-machine-and-revocation-race-review-batch498.md).
- Defines lifecycle states and restrictive precedence for revocation, source drift, expiry and rejection.
- Adds RC-01–18 race scenarios for branch/preflight/test/review transitions, process interruption and downstream receipt invalidation.
- Requires atomic state transitions and rechecking approval before each gated action; cached approval cannot authorize continuation.
- No approval/state service, branch, source/test edit or test execution; G1-A remains PENDING OWNER APPROVAL.
- **Next:** Batch 499 — D-01 G1-A revocation/expiry adversarial event catalogue and transition invariants.


## Batch 499 — D-01 G1-A Revocation/Expiry Adversarial Events and Invariants

- **Document:** [504 — D-01 G1-A Revocation/Expiry Adversarial Event Catalogue and Transition Invariants](504-d01-g1a-revocation-expiry-adversarial-event-catalogue-and-transition-invariants-batch499.md).
- Defines AI-01–AI-15 monotonic authorization invariants and EV-01–EV-18 adversarial event sequences.
- Requires revoked/stale/expired approvals to remain non-reusable; late test results are historical only and cannot authorize continuation.
- Adds idempotent duplicate/out-of-order event handling and per-action approval-state recheck.
- No approval service, validator, branch, test run or implementation; G1-A remains PENDING OWNER APPROVAL.
- **Next:** Batch 500 — D-01 G1-A approval/revocation model-checking coverage and invariant proof matrix.


## Batch 500 — D-01 G1-A Approval/Revocation Model-Checking Coverage and Invariant Proof Matrix

- **Document:** [505 — D-01 G1-A Approval/Revocation Model-Checking Coverage and Invariant Proof Matrix](505-d01-g1a-approval-revocation-model-checking-coverage-invariant-proof-matrix-batch500.md).
- Converts AI-01–AI-15 and EV-01–EV-18 into a finite-state verification specification.
- Separates authorization, operational, baseline, time, receipt and action domains; defines allowed transitions, terminal restrictive states and forbidden combinations.
- Defines exhaustive reachability exploration, state-space reduction constraints, event-order equivalence classes, transition coverage and reproducible counterexample requirements.
- Explicitly limits the proof to the finite abstraction; no model checker was run and no implementation or owner approval was created.
- G1-A remains PENDING OWNER APPROVAL; no branch, test execution, source edit, PR, merge or deployment.
- **Next:** Batch 501 — D-01 G1-A model-checking test oracle, counterexample minimization and state-space bound.


## Batch 501 — D-01 G1-A Model-Checking Oracle, Counterexample Minimization and State-Space Bound

- **Document:** [506 — D-01 G1-A Model-Checking Test Oracle, Counterexample Minimization and State-Space Bound](506-d01-g1a-model-checking-oracle-counterexample-and-state-space-bound-batch501.md).
- Specifies a pure deterministic transition oracle, complete canonical state key, finite event alphabet and BFS explorer contract.
- Derives a raw abstract state-key upper bound of 1,088,640 and a coarse 21,772,800 state/event evaluation bound from explicit domain cardinalities; these are design bounds, not measured run results.
- Defines fail-closed state validation, total transition-table requirements, shortest reproducible counterexamples and independent transition-table review.
- References TLA+/TLC as a future portable option, not a required dependency.
- No oracle, explorer, model, tests, approval, branch, source edit, PR, merge or deployment created/executed; G1-A remains PENDING OWNER APPROVAL.
- **Next:** Batch 502 — D-01 G1-A persistence/concurrency semantics for approval events and atomic action gates.


## Batch 502 — D-01 G1-A Persistence/Concurrency Semantics and Atomic Action Gates

- **Document:** [507 — D-01 G1-A Persistence and Concurrency Semantics for Approval Events and Atomic Action Gates](507-d01-g1a-persistence-concurrency-atomic-action-gates-batch502.md).
- Defines logical approval-stream, immutable event, action-outbox and receipt records; event/projection updates must commit atomically.
- Specifies unique event identity, canonical payload digest, monotonic sequence/version, CAS or row-lock admission, fencing epochs and worker leases.
- Defines the remote-side-effect boundary: local transactions cannot guarantee cancellation of an already-dispatched external request; ambiguous outcomes become UNKNOWN and late completion is HISTORICAL_ONLY.
- Adds 20 concurrency interleavings and PST001–PST016 failure findings, plus crash/retry and outbox recovery rules.
- No schema, migration, queue, worker, race test, approval, branch, source edit, PR, merge or deployment; G1-A remains PENDING OWNER APPROVAL.
- **Next:** Batch 503 — D-01 G1-A crash-recovery, remote-outcome reconciliation and cancellation semantics.


## Batch 503 — D-01 G1-A Crash-Recovery, Remote-Outcome Reconciliation and Cancellation

- **Document:** [508 — D-01 G1-A Crash-Recovery, Remote-Outcome Reconciliation and Cancellation Semantics](508-d01-g1a-crash-recovery-remote-reconciliation-cancellation-batch503.md).
- Separates ADMITTED, DISPATCHED, REMOTE_ACCEPTED and COMPLETED; defines remote outcome states including SENT_UNKNOWN and HISTORICAL_ONLY.
- Adds recovery protocol for timeouts, lost responses, worker restarts, leases, cancellation and manual reconciliation.
- Specifies action-specific read-back for Git branch creation, file edits/commits and test dispatch; no unsupported exactly-once or universal GitHub idempotency claim.
- Defines CR01–CR20 adversarial traces and operator evidence requirements.
- No worker, queue, persistence, branch, test, source edit, PR, merge or deployment; G1-A remains PENDING OWNER APPROVAL.
- **Next:** Batch 504 — D-01 G1-A recovery runbook, manual reconciliation authority and evidence closure protocol.


## Batch 504 — D-01 G1-A Recovery Runbook and Manual Reconciliation Authority

- **Document:** [509 — D-01 G1-A Recovery Runbook, Manual Reconciliation Authority and Evidence Closure Protocol](509-d01-g1a-recovery-runbook-manual-reconciliation-evidence-closure-batch504.md).
- Converts RCV-01–RCV-15 into operator runbooks and separates read-only diagnosis from external side effects.
- Defines incident-specific recovery for UNKNOWN outcomes, branch/file/test conflicts, stale workers and event/projection inconsistency.
- Establishes manual authority boundaries, escalation paths and evidence closure criteria; manual recovery cannot grant new authorization or rewrite immutable events.
- No incident, recovery operation, cancellation, branch, test, source edit or deployment occurred; G1-A remains PENDING OWNER APPROVAL.
- **Next:** Batch 505 — D-01 G1-A evidence package integrity, retention, redaction and audit-chain verification.


## Batch 505 — D-01 G1-A Evidence Package Integrity, Retention, Redaction and Audit Chain

- **Document:** [510 — D-01 G1-A Evidence Package Integrity, Retention, Redaction and Audit-Chain Verification](510-d01-g1a-evidence-integrity-retention-redaction-audit-chain-batch505.md).
- Defines immutable evidence package manifests, artifact descriptors, canonical serialization and domain-separated digests.
- Specifies per-stream hash chaining, optional independently anchored Merkle checkpoints and explicit limits: tamper-evident is not tamper-proof.
- Defines original-versus-redacted artifact separation, secret exclusion, least-privilege access, retention/legal-hold states and independent verification.
- Adds EVD001–EVD020 findings and per-artifact PASS/FAIL/NOT_EVALUATED verification.
- No artifact store, evidence package, signature, checkpoint, retention rule, access policy or automation created; G1-A remains PENDING OWNER APPROVAL.
- **Next:** Batch 506 — D-01 G1-A evidence schema, canonical manifest and verification report contract.


## Batch 506 — D-01 G1-A Evidence Schema, Canonical Manifest and Verification Report Contract

- **Document:** [511 — D-01 G1-A Evidence Schema, Canonical Manifest and Verification Report Contract](511-d01-g1a-evidence-schema-canonical-manifest-verification-contract-batch506.md).
- Defines ten logical schema families for approval packages, manifests, artifacts, events, action intents/receipts, test receipts, reviews, recovery incidents and verification reports.
- Separates required, optional, nullable, unknown, not-present and not-evaluated semantics; unknown enum values fail closed.
- Defines provenance, canonicalization, digest, compatibility and deterministic failure precedence.
- Verification reports use per-check PASS/FAIL/NOT_EVALUATED/INCOMPLETE/NOT_APPLICABLE; a missing required check cannot produce PASS.
- No schema file, validator, fixture, evidence package or test created; G1-A remains PENDING OWNER APPROVAL.
- **Next:** Batch 507 — D-01 G1-A evidence verification test matrix, negative cases and independent reviewer protocol.


## Batch 507 — D-01 G1-A Evidence Verification Matrix, Negative Cases and Independent Review

- **Document:** [512 — D-01 G1-A Evidence Verification Test Matrix, Negative Cases and Independent Reviewer Protocol](512-d01-g1a-evidence-verification-test-matrix-negative-cases-independent-review-batch507.md).
- Defines EVR001–EVR045 checks across schema, manifest, artifact, provenance, approval, action, test, review, recovery, privacy, retention and report consistency.
- Adds NEG01–NEG36 adversarial evidence mutations and CI-01–CI-14 cross-artifact invariants.
- Establishes independent structural/integrity, provenance/authorization and privacy/recovery reviewer roles; unresolved disagreement yields INCOMPLETE.
- No validator, schema, fixtures, tests or evidence package created/run; G1-A remains PENDING OWNER APPROVAL.
- **Next:** Batch 508 — D-01 G1-A evidence verification architecture, trust boundaries and validator threat model.


## Batch 508 — D-01 G1-A Evidence Verification Trust Boundaries and Threat Model

- **Document:** [513 — D-01 G1-A Evidence Verification Architecture, Trust Boundaries and Validator Threat Model](513-d01-g1a-evidence-verifier-trust-boundaries-threat-model-batch508.md).
- Defines TB01–TB08 trust boundaries and THR01–THR30 threats across repository, GitHub/CI, operators, artifact store, verifier runtime and report consumers.
- Specifies a read-only verification pipeline, hostile artifact parsing limits, SSRF/path traversal/decompression/secret protections and downgrade resistance.
- Separates byte integrity, producer authenticity, source provenance, authorization, semantic truth and completeness claims.
- No validator, sandbox, parser, policy or access control implemented/tested; G1-A remains PENDING OWNER APPROVAL.
- **Next:** Batch 509 — D-01 G1-A verifier isolation, resource-budget measurement plan and hostile-artifact corpus design.


## Batch 509 — D-01 G1-A Verifier Isolation, Resource-Budget Measurement and Hostile Corpus

- **Document:** [514 — D-01 G1-A Verifier Isolation, Resource-Budget Measurement Plan and Hostile-Artifact Corpus Design](514-d01-g1a-verifier-isolation-resource-budget-hostile-corpus-batch509.md).
- Defines a read-only verifier capability profile, forbidden privileges, network-deny proof and safe artifact parsing boundaries.
- Defines a measurement protocol across manifest/artifact size, JSON depth/tokens, AST nodes, CPU, memory, I/O, report amplification and concurrency; numerical limits remain unapproved until real package measurements exist.
- Specifies a deterministic synthetic non-secret hostile corpus and ISO001–ISO015 failure findings.
- No sandbox, corpus, benchmark, resource limit or test execution created; G1-A remains PENDING OWNER APPROVAL.
- **Next:** Batch 510 — D-01 G1-A evidence acquisition adapter and read-only provider snapshot contract.


## Batch 510 — D-01 G1-A Read-Only Provider Evidence Acquisition and Snapshot Contract

- **Document:** [515 — D-01 G1-A Evidence Acquisition Adapter and Read-Only Provider Snapshot Contract](515-d01-g1a-evidence-acquisition-read-only-provider-snapshot-contract-batch510.md).
- Separates a narrow read-only provider acquisition adapter from the offline verifier; prohibits repository writes, workflow dispatch/cancel and deployment capabilities.
- Defines immutable ref→commit→tree→blob snapshotting, ref-movement detection, workflow run identity, pagination completeness, ETag reuse and rate-limit handling.
- Adds IMMUTABLE_OBJECT/STABLE_REF_WINDOW and explicit incomplete/stale snapshot classes plus ACQ001–ACQ018 findings.
- No adapter, token, network request, snapshot or provider action created; G1-A remains PENDING OWNER APPROVAL.
- **Next:** Batch 511 — D-01 G1-A provider evidence snapshot adversarial tests and cross-source consistency rules.


## Batch 511 — D-01 G1-A Provider Snapshot Adversarial Tests and Cross-Source Consistency

- **Document:** [516 — D-01 G1-A Provider Evidence Snapshot Adversarial Tests and Cross-Source Consistency Rules](516-d01-g1a-provider-snapshot-adversarial-tests-cross-source-consistency-batch511.md).
- Defines XS-01–XS-25 cross-source invariants and XS-A01–XS-A30 adversarial snapshot cases.
- Separates authority by fact: GitHub refs/objects, CI run metadata, approval event ledger, action admission and remote receipts each prove different claims.
- Specifies immutable acquisition sessions, restart/invalidation rules and detailed consistency reports.
- No adapter, network request, fixture or test created/executed; G1-A remains PENDING OWNER APPROVAL.
- **Next:** Batch 512 — D-01 G1-A evidence acquisition request schema, endpoint allowlist and permission proof.


## Batch 512 — D-01 G1-A Evidence Acquisition Request, Endpoint Allowlist and Permission Proof

- **Document:** [517 — D-01 G1-A Evidence Acquisition Request Schema, Endpoint Allowlist and Permission Proof](517-d01-g1a-acquisition-request-endpoint-allowlist-permission-proof-batch512.md).
- Defines a typed immutable acquisition request, finite resource classes and candidate GET-only endpoint families.
- Separates code-level endpoint allowlisting from actual credential permission proof; a GET-only client does not prove the token lacks write permissions.
- Requires least-privilege Contents/Actions/Checks read permissions as applicable, credential isolation, request validation and host/redirect/pagination allowlists.
- Adds PER001–PER015 findings. No token inspected, permission changed, adapter created or provider endpoint called; G1-A remains PENDING OWNER APPROVAL.
- **Next:** Batch 513 — D-01 G1-A acquisition adapter error taxonomy, retry budget and snapshot completeness proof.


## Batch 513 — D-01 G1-A Acquisition Error Taxonomy, Retry Budget and Snapshot Completeness

- **Document:** [518 — D-01 G1-A Acquisition Adapter Error Taxonomy, Retry Budget and Snapshot Completeness Proof](518-d01-g1a-acquisition-error-taxonomy-retry-completeness-batch513.md).
- Defines typed provider outcomes across success, 304, redirects, auth/permission, 404 ambiguity, rate limits, validation, conflicts, transient failures and snapshot drift.
- Specifies bounded retry/backoff/circuit-breaker behavior and exact completeness proofs for refs, trees, blobs, workflows, runs and pagination.
- Adds COMPLETE/INCOMPLETE/STALE/CONFLICT/NOT_EVALUATED/FAILED states and RET001–RET018 findings.
- No adapter, retry, circuit breaker, provider request, fixture or test created/executed; G1-A remains PENDING OWNER APPROVAL.
- **Next:** Batch 514 — D-01 G1-A acquisition snapshot reproducibility, cache integrity and revalidation protocol.


## Batch 514 — D-01 G1-A Acquisition Snapshot Reproducibility, Cache Integrity and Revalidation

- **Document:** [519 — D-01 G1-A Acquisition Snapshot Reproducibility, Cache Integrity and Revalidation Protocol](519-d01-g1a-acquisition-snapshot-cache-integrity-revalidation-batch514.md).
- Separates immutable Git object bytes from mutable refs, workflow status, paginated collections and provider metadata.
- Defines content-addressed cache keys, ETag/304 body verification, credential-scope binding, invalidation and clean reacquisition comparison.
- Adds CAC001–CAC016 findings and reproducibility receipt requirements; no URL/branch/timestamp/ETag alone can identify evidence.
- No cache, adapter, provider request, benchmark or test created/executed; G1-A remains PENDING OWNER APPROVAL.
- **Next:** Batch 515 — D-01 G1-A acquisition snapshot manifest, provenance graph and evidence-to-approval binding.


## Batch 515 — D-01 G1-A Acquisition Snapshot Manifest, Provenance Graph and Approval Binding

- **Document:** [520 — D-01 G1-A Acquisition Snapshot Manifest, Provenance Graph and Evidence-to-Approval Binding](520-d01-g1a-acquisition-manifest-provenance-graph-approval-binding-batch515.md).
- Defines provenance graph node/edge identities for repository objects, CI runs, approval events, action intents, remote receipts, review decisions and verification reports.
- Specifies exact source-file, CI, approval/action and review evidence paths; adds PG-01–PG-15 graph invariants.
- Defines orphan/mismatch detection, path completeness, graph supersession and cross-package isolation; no guessed edges from filenames/timestamps.
- No manifest, graph, adapter, cache or test created/executed; G1-A remains PENDING OWNER APPROVAL.
- **Next:** Batch 516 — D-01 G1-A evidence graph adversarial mutations, orphan detection and cross-package isolation tests.


## Batch 516 — D-01 G1-A Evidence Graph Adversarial Mutations and Cross-Package Isolation

- **Document:** [521 — D-01 G1-A Evidence Graph Adversarial Mutations, Orphan Detection and Cross-Package Isolation Tests](521-d01-g1a-evidence-graph-adversarial-orphan-cross-package-isolation-batch516.md).
- Defines GAT01–GAT40 adversarial graph mutations and ORP01–ORP12 orphan classes.
- Specifies cross-package and cross-approval isolation, shared immutable object reuse without authority transfer, deterministic node/edge identity and provenance cycle rules.
- Adds GAT001–GAT012 findings; no orphan/mismatch may be silently discarded.
- No graph implementation, fixture, adapter or test created/executed; G1-A remains PENDING OWNER APPROVAL.
- **Next:** Batch 517 — D-01 G1-A provenance graph verification report, coverage proof and release gate.


## Batch 517 — D-01 G1-A Provenance Graph Verification Report and Release Gate

- **Document:** [522 — D-01 G1-A Provenance Graph Verification Report, Coverage Proof and Release Gate](522-d01-g1a-provenance-graph-verification-report-coverage-release-gate-batch517.md).
- Defines node/edge reconciliation equations, per-path completeness, deterministic status precedence and GG01–GG15 release gates.
- PASS is a strict conjunction of all required checks; no percentage or weighted score can mask a missing required provenance path.
- Requires independent review against exact graph/report digest and separates graph PASS from owner approval/action authorization.
- No graph verifier, schema, fixture or test created/executed; G1-A remains PENDING OWNER APPROVAL.
- **Next:** Batch 518 — D-01 G1-A end-to-end evidence package assembly, review handoff and approval readiness simulation.


## Batch 518 — D-01 G1-A End-to-End Evidence Package Assembly and Approval Handoff

- **Document:** [523 — D-01 G1-A End-to-End Evidence Package Assembly, Review Handoff and Approval Readiness Simulation](523-d01-g1a-end-to-end-package-review-handoff-readiness-simulation-batch518.md).
- Defines the end-to-end assembly order from frozen scope and provider acquisition through provenance graph, offline verification, independent review and owner handoff.
- Separates NOT_READY, READY_FOR_INDEPENDENT_REVIEW, READY_FOR_OWNER_DECISION and OWNER_APPROVED; readiness never grants action authority.
- Adds SIM01–SIM15 abstract scenarios and HOF001–HOF010 handoff findings.
- No real package, approval event, branch, test, source edit, PR, merge or deployment created; G1-A remains PENDING OWNER APPROVAL.
- **Next:** Batch 519 — D-01 G1-A final approval package consistency audit, scope drift and preflight freeze protocol.


## Batch 519 — D-01 G1-A Final Approval Package Consistency Audit and Preflight Freeze

- **Document:** [524 — D-01 G1-A Final Approval Package Consistency Audit, Scope Drift and Preflight Freeze Protocol](524-d01-g1a-final-package-consistency-scope-drift-preflight-freeze-batch519.md).
- Audits Batches 500–518 and records 15 cross-document consistency decisions C-01–C-15.
- Identifies and corrects terminal-state precedence, finite event-dedup model scope, global event identity, canonical hash envelope, lifecycle separation, outbox/remote state separation and cross-system baseline race limitations.
- Verdict: NOT READY FOR IMPLEMENTATION. This is a design readiness decision, not an approval; owner approval remains absent.
- Defines the final preflight freeze package and scope-drift triggers.
- No implementation, approval, branch, test, PR, merge or deployment.
- **Next:** Batch 520 — D-01 G1-A normative state-machine and evidence-integrity reconciliation addendum.


## Batch 520 — D-01 G1-A Normative State-Machine and Evidence-Integrity Reconciliation Addendum

- **Document:** [525 — D-01 G1-A Normative State-Machine and Evidence-Integrity Reconciliation Addendum](525-d01-g1a-normative-state-machine-evidence-integrity-reconciliation-addendum-batch520.md).
- Establishes the normative authorization order INVALID > REVOKED > STALE > EXPIRED > REJECTED > APPROVED_STAGE > NO_APPROVAL and monotonic event folding.
- Separates the 1,088,640 core quotient bound from the two-ID dedupe ledger model and conservative 9,797,760 composed bound.
- Defines global event_id uniqueness, canonical structured hash envelope, separate readiness/authorization/operational/outbox/remote state domains, and the cross-system GitHub ref race stop rule.
- Clarifies evidence, graph and authorization precedence as separate systems; retention purge cannot silently rewrite event history.
- No model, schema, database, verifier, adapter, token, test, approval event, branch, PR, merge or deployment created; G1-A remains PENDING OWNER APPROVAL and NOT READY FOR IMPLEMENTATION.
- **Next:** Batch 521 — D-01 G1-A complete authorization transition table, event-deduplication model and counterexample catalogue.


## Batch 521 — D-01 G1-A Complete Authorization Transition Table and Bounded Deduplication Model

- **Document:** [526 — D-01 G1-A Complete Authorization Transition Table, Event-Deduplication Model and Counterexample Catalogue](526-d01-g1a-complete-authorization-transition-table-dedupe-counterexamples-batch521.md).
- Expands all seven authorization states across authorization-changing, delivery/order and operational event classes.
- Defines the two-ID/two-digest bounded dedupe ledger with exactly nine configurations; third ID yields OUT_OF_MODEL/INCOMPLETE rather than evicting history.
- Reconciles the 1,088,640 core quotient bound with the conservative 9,797,760 composed bound and 195,955,200 coarse transition-evaluation bound.
- Adds CE01–CE16 and maps coverage to AI-01–AI-15 / EV-01–EV-18.
- No model checker, oracle, fixture, test, database or approval event created/executed; G1-A remains PENDING OWNER APPROVAL and NOT READY FOR IMPLEMENTATION.
- **Next:** Batch 522 — D-01 G1-A transition model independent review, state-bound recalculation and formal verification readiness gate.


## Batch 522 — D-01 G1-A Transition Model Independent Review and State-Bound Recalculation

- **Document:** [527 — D-01 G1-A Transition Model Independent Review, State-Bound Recalculation and Formal Verification Readiness Gate](527-d01-g1a-transition-model-independent-review-state-bound-formal-readiness-batch522.md).
- Independently recalculates the 7×8×3×3×4×6×3×6×5 core quotient bound (1,088,640), two-ID ledger (9), composed bound (9,797,760) and coarse 20-event evaluation bound (195,955,200).
- Corrects Batch 521's event-count mismatch: the normative input alphabet is 5 authorization + 11 operational + 4 delivery/order = 20; INTEGRITY_CONFLICT and LEDGER_CAPACITY_EXCEEDED are derived outcomes, not input events.
- Keeps delivery equivalence and bounded event-ID ledger as separate dimensions; model checking has not been executed.
- No oracle, explorer, fixture, test, database or approval event created/executed; G1-A remains PENDING OWNER APPROVAL and NOT READY FOR IMPLEMENTATION.
- **Next:** Batch 523 — D-01 G1-A transition oracle input schema, canonical state key and model explorer proof obligations.


## Batch 523 — D-01 G1-A Transition Oracle Input Schema and Explorer Proof Obligations

- **Document:** [528 — D-01 G1-A Transition Oracle Input Schema, Canonical State Key and Model Explorer Proof Obligations](528-d01-g1a-transition-oracle-schema-canonical-state-explorer-proof-obligations-batch523.md).
- Defines pure oracle input/output, conditional event fields and canonical state key including the bounded event ledger.
- Separates 20 event-kind classes from parameterized input dimensions; identifies a coarse 1,200-input envelope and 11,757,312,000 loose state/input Cartesian bound, not measured results.
- Specifies compositional verification across authorization, delivery, dedupe ledger, operational, outbox and remote automata; requires queue exhaustion and collision-safe state equality.
- No oracle, explorer, model, fixture, test or approval created/executed; G1-A remains PENDING OWNER APPROVAL and NOT READY FOR IMPLEMENTATION.
- **Next:** Batch 524 — D-01 G1-A compositional model proof obligations, event-partition completeness and state-space reduction review.


## Batch 524 — D-01 G1-A Compositional Model Proof, Event-Partition Completeness and State Reduction

- **Document:** [529 — D-01 G1-A Compositional Model Proof Obligations, Event-Partition Completeness and State-Space Reduction Review](529-d01-g1a-compositional-model-proof-event-partition-state-reduction-batch524.md).
- Defines A/D/E/O/X/R/B/T/C component contracts and GLUE01–GLUE12 cross-component invariants.
- Specifies disjoint event-parameter partitions, assume-guarantee proof requirements and fallback to a combined model when composition cannot be proved.
- Defines safe abstraction and symmetry-reduction conditions; unsafe reductions and invariant-hiding state pruning are prohibited.
- No model checker, oracle, test or implementation created/executed; G1-A remains PENDING OWNER APPROVAL and NOT READY FOR IMPLEMENTATION.
- **Next:** Batch 525 — D-01 G1-A provider baseline conditionality, branch-creation race and external action safety decision.


## Batch 525 — D-01 G1-A Provider Baseline Conditionality and Branch-Creation Race Decision

- **Document:** [530 — D-01 G1-A Provider Baseline Conditionality, Branch-Creation Race and External Action Safety Decision](530-d01-g1a-provider-baseline-conditionality-branch-race-safety-decision-batch525.md).
- Official GitHub REST documentation confirms Create a reference takes the new ref and target SHA and requires Contents: write; no expected-current-main-SHA precondition is documented. Update a reference's force=false prevents non-fast-forward updates but does not provide compare-and-swap on the old SHA.
- Strict atomic "create only if main still equals approved SHA" remains NOT PROVEN. Defines strict-block Policy A and bounded-race Policy B, with mandatory pre/post ref checks, no follow-on edits after drift, and no force-update/delete recovery.
- Confirms acquisition adapter must remain read-only; branch creation requires a separate separately approved write-capable executor.
- No API request, branch, token inspection, permission change, source edit or test performed; G1-A remains PENDING OWNER APPROVAL and NOT READY FOR IMPLEMENTATION.
- **Next:** Batch 526 — D-01 G1-A branch-creation decision record, residual-race acceptance template and alternative workflow evaluation.


## Batch 526 — D-01 G1-A Branch-Creation Decision Record and Alternative Workflow Evaluation

- **Document:** [531 — D-01 G1-A Branch-Creation Decision Record, Residual-Race Acceptance Template and Alternative Workflow Evaluation](531-d01-g1a-branch-creation-decision-residual-race-acceptance-alternatives-batch526.md).
- Evaluates seven alternatives: strict conditional create, REST pre/post checks, Git push lease, workflow serialization, repository write freeze, immutable-commit approval and stop-on-drift.
- Establishes that Git push lease/workflow serialization do not prove main-ref equality; repository write freeze requires separate governance approval.
- Defines owner decision fields and explicit residual-risk acceptance wording; silence or generic allow is not risk acceptance.
- Defines strict no-branch fallback. No owner decision, branch, API request, permission change or implementation performed; G1-A remains PENDING OWNER APPROVAL and NOT READY FOR IMPLEMENTATION.
- **Next:** Batch 527 — D-01 G1-A full approval/execution threat model and abuse-case review.


## Batch 527 — D-01 G1-A Full Approval/Execution Threat Model

- **Document:** [532 — D-01 G1-A Full Approval/Execution Threat Model and Abuse-Case Review](532-d01-g1a-full-approval-execution-threat-model-abuse-cases-batch527.md).
- Consolidates AB01–AB40 across approval, acquisition, verification, persistence, action execution, recovery and review.
- Defines control ownership and SEC001–SEC015 findings; identifies critical blockers including owner identity proof, branch baseline race policy, effective token permissions, database atomicity and verifier isolation.
- No security test, token inspection, branch, provider action or implementation performed; G1-A remains PENDING OWNER APPROVAL and NOT READY FOR IMPLEMENTATION.
- **Next:** Batch 528 — D-01 G1-A security control verification matrix, evidence requirements and residual-risk acceptance gate.


## Batch 528 — D-01 G1-A Security Control Verification Matrix and Residual-Risk Gate

- **Document:** [533 — D-01 G1-A Security Control Verification Matrix, Evidence Requirements and Residual-Risk Acceptance Gate](533-d01-g1a-security-control-verification-matrix-residual-risk-gate-batch528.md).
- Maps AB01–AB40 to SCV01–SCV22 with concrete static, configuration, dynamic, provider, cryptographic and owner-decision evidence requirements.
- Defines non-waivable blockers, candidate residual risks, scoped risk-acceptance records and final security review gate.
- Separates security readiness from owner approval; no control can be marked VERIFIED from design prose alone.
- No security test, token inspection, branch, provider operation or implementation performed; G1-A remains PENDING OWNER APPROVAL and NOT READY FOR IMPLEMENTATION.
- **Next:** Batch 529 — D-01 G1-A implementation readiness dependency graph, critical path and evidence closure audit.


## Batch 529 — D-01 G1-A Implementation Readiness Dependency Graph and Evidence Closure

- **Document:** [534 — D-01 G1-A Implementation Readiness Dependency Graph, Critical Path and Evidence Closure Audit](534-d01-g1a-implementation-readiness-dependency-critical-path-evidence-closure-batch529.md).
- Defines G0–G15 gates and their dependency edges, conservative critical path, parallelizable read-only research and hard implementation stop gates.
- Audits evidence closure: owner identity, branch policy, effective credential permissions, DB/runtime behavior, verifier isolation, measured resource limits, formal model, evidence package and independent review remain open/not evaluated.
- Verdict: NOT READY FOR IMPLEMENTATION; documentation branch commits do not close runtime gates.
- No implementation, branch, test, token inspection, permission change or approval event performed.
- **Next:** Batch 530 — D-01 G1-A actual repository/provider/database configuration evidence inventory plan.


## Batch 530 — D-01 Actual Repository, Provider and Database Evidence Inventory

- **Document:** [535 — D-01 G1-A Actual Repository, Provider and Database Configuration Evidence Inventory Plan](535-d01-g1a-actual-repository-provider-database-configuration-evidence-inventory-plan-batch530.md).
- Records current read-only repository facts: public repo, main SHA `9fc8cbb210a758fcd88481487e007f64ad81f6ac`, root tree `a14be715cb0614d1564bf00812a373df8ab0809e`, branch metadata `protected=false`, empty accessible ruleset list, and connector-visible role flags.
- Inspects two pinned Actions workflow files and records their declared token permissions; identifies the manually dispatched live Groq benchmark path without dispatching it.
- Inspects `render.yaml`, `.env.example` and ten Supabase migration files; clearly separates source declarations from live provider/database state.
- Defines E0–E6 evidence classes, provenance schema, Render/Supabase/GitHub read-only acquisition boundaries, environment-group limitations, database catalog scope, redaction, stop conditions and INV-01–INV-14 evidence sequence.
- Findings D01-REPO-001–003, D01-CI-001–002, D01-RENDER-001, D01-DB-001–002 and D01-LINK-001 keep credential, production DB and cross-provider linkage gates open.
- No token, secret value, Render workspace/service, Supabase project or production database was accessed; no workflow, branch, permission, source, database, PR, merge or deployment was changed.
- **Next:** Batch 531 — D-01 G1-A evidence acquisition decision matrix and minimal-privilege read-only collection protocol.


## Batch 531 — D-01 Evidence Acquisition Decision Matrix and Minimal-Privilege Protocol

- **Document:** [536 — D-01 G1-A Evidence Acquisition Decision Matrix and Minimal-Privilege Read-Only Collection Protocol](536-d01-g1a-evidence-acquisition-decision-matrix-minimal-privilege-protocol-batch531.md).
- Defines separate GH-SRC and GH-POLICY read-only identities; requires Contents/Metadata read for source and isolates Administration read for branch protection; excludes all write, Secrets and Variables permissions.
- Defines Render RD-SVC scoped to one owner-confirmed workspace and excludes general environment/secret-value read; key-name-only inventory remains the preferred path.
- Rejects Supabase `supabase_read_only_user` for this task because it can read every table and bypass RLS; prefers sanitized exports or a metadata-only role with no application-row SELECT or elevated membership.
- Defines ordered INV-01–INV-15 acquisition phases, pagination/drift controls, evidence package/digest/signature boundaries, stop rules and AR0–AR9 gates.
- Findings D01-ACQ-001–007 highlight connected GitHub push access, Render secret-read exposure, Supabase broad read-only role/RLS bypass and provider-account separation.
- No credentials created/changed, no workspace selected, no Supabase project accessed, no workflow dispatched, no provider/source/database/branch/PR/deployment mutation.
- **Next:** Batch 532 — D-01 G1-A provider evidence schema, canonical manifest and integrity verification protocol.


## Batch 532 — D-01 Provider Evidence Schema and Integrity Protocol

- **Document:** [537 — D-01 G1-A Provider Evidence Schema, Canonical Manifest and Integrity Verification Protocol](537-d01-g1a-provider-evidence-schema-canonical-manifest-integrity-protocol-batch532.md).
- Defines versioned evidence schemas for common records, GitHub policy/CI, Render, Supabase, linkage, findings, manifest and attestations using JSON Schema Draft 2020-12.
- Defines E0–E6 class constraints, provenance, claims, redaction and provider-specific prohibited data.
- Separates raw artifact, sanitized record and package manifest digests; defines RFC 8785 JCS/I-JSON constraints, domain separation and no self-referential digest.
- Recommends DSSE for authenticated payload-type + exact-byte signatures; clarifies that digest/signature authenticity does not establish truth, owner identity or action authority.
- Adds semantic integrity checks, stale/conflict handling, verification receipt and EVD001–EVD020 failure codes.
- No schema files, verifier, canonicalizer, signing keys or provider actions created; no credentials/database/workflow/source/branch/PR/merge/deployment changed.
- **Next:** Batch 533 — D-01 G1-A evidence claim registry, evidence-class entailment and contradiction resolution rules.


## Batch 533 — D-01 Evidence Claim Registry, Entailment and Contradiction Rules

- **Document:** [538 — D-01 G1-A Evidence Claim Registry, Evidence-Class Entailment and Contradiction Resolution Rules](538-d01-g1a-evidence-claim-registry-entailment-contradiction-rules-batch533.md).
- Defines finite claim groups REP-001–010, CI-001–008, RND-001–010, DB-001–012, LINK-001–006 and EVI-001–008.
- Establishes claim-specific minimum evidence classes E0–E6 and prohibits source-to-runtime, migration-file-to-applied-state, read-only-transaction-to-confidentiality and signature-to-truth/authority inferences.
- Defines C0–C8 contradiction classes, preservation/adjudication rules, claim-specific freshness and dependency-aware stale states.
- Maps mandatory claim groups to G0–G15; NOT_EVALUATED/STALE/CONFLICT/REFUTED cannot close gates.
- Adds PI-001–PI-018 invalid inference catalogue and adversarial claim tests.
- No registry/verifier implementation, provider access, credentials, secrets, database, workflow, source, branch, PR, merge or deployment changed.
- **Next:** Batch 534 — D-01 G1-A evidence freshness, snapshot coherence and cross-provider temporal consistency protocol.


## Batch 534 — D-01 Evidence Freshness and Cross-Provider Temporal Consistency

- **Document:** [539 — D-01 G1-A Evidence Freshness, Snapshot Coherence and Cross-Provider Temporal Consistency Protocol](539-d01-g1a-evidence-freshness-snapshot-coherence-cross-provider-temporal-consistency-batch534.md).
- Separates event, observation, ingestion and verification times; preserves original provider timestamps and records clock source/uncertainty.
- Defines strict happens-before only when uncertainty intervals do not overlap or causal evidence exists; RFC 3339/NTP clock limits are documented.
- Defines anchor-before/read/anchor-after snapshots for GitHub, Render and Supabase; cross-provider collection is a bounded window, not a fictitious atomic snapshot.
- Models rolling Render deployments, Supabase migration overlap, pagination drift, wall-clock rollback and provider revision changes.
- Adds TMP001–TMP014 temporal findings and dependency-aware stale propagation; new package required after re-acquisition.
- No provider reads, verifier/freshness implementation, credential, secret, database, workflow, branch, source, PR, merge or deployment action.
- **Next:** Batch 535 — D-01 G1-A cross-provider snapshot state machine, reconciliation and recovery matrix.


## Batch 535 — D-01 Cross-Provider Snapshot State Machine and Recovery

- **Document:** [540 — D-01 G1-A Cross-Provider Snapshot State Machine, Reconciliation and Recovery Matrix](540-d01-g1a-cross-provider-snapshot-state-machine-reconciliation-recovery-batch535.md).
- Defines A0–A9 acquisition states plus PARTIAL, DRIFTED, CONFLICT, RETRY_WAIT, UNKNOWN and ABORTED terminal/exception states.
- Defines method-specific retry eligibility, HTTP status decision matrix, Retry-After handling, exponential backoff with jitter, retry budget and provider circuit breaker.
- Defines unknown-outcome reconciliation, provider drift invalidation, cross-provider reconciliation matrix and immutable package supersession.
- Explicitly prohibits unsafe retries, provider mutations, workflow dispatch, deploy/rollback, branch/PR writes and compensating actions.
- Adds ACQ001–ACQ018 failure codes and acceptance criteria.
- No provider requests, retries, credentials, source, branch, workflow, database, PR, merge or deployment changes.
- **Next:** Batch 536 — D-01 G1-A acquisition resource budget, provider rate-limit envelope and safe concurrency plan.


## Batch 536 — D-01 Acquisition Resource Budget and Provider Rate Limits

- **Document:** [541 — D-01 G1-A Acquisition Resource Budget, Provider Rate-Limit Envelope and Safe Concurrency Plan](541-d01-g1a-acquisition-resource-budget-provider-rate-limit-safe-concurrency-batch536.md).
- Researches provider limits: GitHub primary/secondary limits and headers; Render ordinary GET vs log limits; Supabase Management API standard/endpoint-specific limits.
- Separates Supabase Management API quotas from Auth/Data API and direct PostgreSQL session/query constraints.
- Defines conservative collector envelope: one global in-flight request, serial provider reads, <=1 request/sec target, 120 total request budget, per-provider budgets, bounded pagination/response/package sizes and 15-minute run deadline.
- Adds proposed 256 MiB memory, 250 MiB temporary disk, 50 MiB package, 1 DB connection and eight catalog-query ceilings; no benchmarks performed.
- Defines header-driven cooldown/stop thresholds, circuit-breaker integration and BUD001–BUD012 findings.
- No provider request, quota read, workspace selection, database query, benchmark, credential, source, branch, workflow, PR, merge or deployment change.
- **Next:** Batch 537 — D-01 G1-A evidence collection coverage matrix, completeness proof and independent audit sampling plan.


## Batch 537 — D-01 Evidence Coverage, Completeness and Independent Audit Sampling

- **Document:** [542 — D-01 G1-A Evidence Collection Coverage Matrix, Completeness Proof and Independent Audit Sampling Plan](542-d01-g1a-evidence-coverage-completeness-proof-independent-audit-sampling-batch537.md).
- Defines eight coverage dimensions and a machine-auditable matrix for INV-01–INV-15.
- Specifies independent completeness proofs for GitHub source/policy/CI, Render services/deploys/environment groups, Supabase migration history/catalog/roles/RLS and cross-provider linkage.
- Defines migration reconciliation sets (source vs applied, extra, checksum mismatch, order and incomplete history).
- Requires full census for all security-critical evidence; sampling is restricted to repetitive low-risk metadata with deterministic seed and explicit statistical limitations.
- Adds D01 finding closure matrix, G0–G15 closure checklist and COV001–COV020 failure codes.
- No provider collection, sample, audit, query, verifier implementation, credential, source, branch, workflow, PR, merge or deployment changed.
- **Next:** Batch 538 — D-01 G1-A owner approval record, independent reviewer attestation and authority-boundary protocol.


## Batch 538 — D-01 Owner Approval, Reviewer Attestation and Authority Boundaries

- **Document:** [543 — D-01 G1-A Owner Approval Record, Independent Reviewer Attestation and Authority-Boundary Protocol](543-d01-g1a-owner-approval-reviewer-attestation-authority-boundary-batch538.md).
- Separates product owner, GitHub admin, Render workspace owner, Supabase project owner, PostgreSQL database owner, collector, reviewer and action operator authority.
- Defines non-transitive scope classes S0–S9; records that current "allow/approve/next" permits continued documentation-only work, not G12 or production actions.
- Defines digest/baseline/resource/action-bound approval schema, AP0–AP12 lifecycle, revocation/expiry/drift checks and independent reviewer attestation.
- Adds multi-owner conflict handling and AUTH001–AUTH020 failure codes.
- No approval request/event, credential, provider, database, workflow, branch, source, PR, merge or deployment action.
- **Next:** Batch 539 — D-01 G1-A action-scope risk classification, approval granularity and preflight decision matrix.


## Batch 539 — D-01 Action Risk Classification and Preflight Decision Matrix

- **Document:** [544 — D-01 G1-A Action-Scope Risk Classification, Approval Granularity and Preflight Decision Matrix](544-d01-g1a-action-scope-risk-approval-granularity-preflight-matrix-batch539.md).
- Defines R0–R6 action risk classes from public research/documentation through production operations and per-action approval granularity.
- Defines exact action envelope, P0–P16 preflight lifecycle and PD/PH/PU/PX deny/hold/unknown/abort states; READY does not execute.
- Requires two-person review for production DB, provider configuration, deployment, credentials and security policy changes.
- Adds provider-specific GitHub/Render/Supabase preflight, idempotency/duplicate action controls, risk acceptance boundaries and PRE001–PRE020.
- No approval request, action envelope, preflight, provider access, credential, workflow, source, branch, PR, database, merge or deployment action.
- **Next:** Batch 540 — D-01 G1-A action execution isolation, credential separation and non-repudiable operation receipt design.


## Batch 540 — D-01 Action Execution Isolation and Credential Separation

- **Document:** [545 — D-01 G1-A Action Execution Isolation, Credential Separation and Non-Repudiable Operation Receipt Design](545-d01-g1a-action-execution-isolation-credential-separation-operation-receipts-batch540.md).
- Separates read-only collector, offline verifier and isolated action executor; defines no ambient credentials, ephemeral runtime, egress allowlist, bounded filesystem/network/resources and secret-safe logging.
- Researches provider credential lifetimes/scopes: GitHub App installation tokens (one hour), Render workspace/resource API keys and revocation, Supabase scoped expiring PATs; distinguishes app service-role keys from migration credentials.
- Defines credential broker lifecycle, provider-specific unknown-outcome reconciliation, DSSE-signed operation receipts, hash-chain checkpoints and limits of non-repudiation claims.
- Adds emergency stop/credential revocation and EXE001–EXE020 failure codes.
- No credential, broker, executor, signer or provider action created; no workflow, database, source, branch, PR, merge or deployment changed.
- **Next:** Batch 541 — D-01 G1-A action failure taxonomy, partial-commit recovery and post-execution reconciliation protocol.


## Batch 541 — D-01 Action Failure, Partial-Commit Recovery and Post-Execution Reconciliation

- **Document:** [546 — D-01 G1-A Action Failure Taxonomy, Partial-Commit Recovery and Post-Execution Reconciliation Protocol](546-d01-g1a-action-failure-taxonomy-partial-commit-recovery-post-execution-reconciliation-batch541.md).
- Defines F0–F15/FX recovery states and FAI001–FAI028 failure taxonomy; separates NO_EFFECT_PROVEN, COMMITTED, PARTIAL_COMMIT and UNKNOWN.
- Specifies GitHub blob/tree/commit/ref recovery with non-force fast-forward semantics and exact ref SHA checks.
- Specifies Render asynchronous deploy/live-serving/overlap behavior and rollback side effects (auto-deploy disabled; saved config not fully reverted).
- Specifies Supabase migration history/schema reconciliation, no blind rerun, no automatic migration repair and separate approval for PITR/forward recovery.
- Defines compensation vs forward recovery, recovery action envelope and post-execution closure evidence; adds REC001–REC020.
- No GitHub ref operation, Render deploy/rollback, Supabase query/migration, recovery, source, branch, workflow, PR, merge or deployment action.
- **Next:** Batch 542 — D-01 G1-A recovery test matrix, failure-injection scenarios and provider-specific acceptance evidence.


## Batch 542 — D-01 Recovery Test Matrix and Failure-Injection Plan

- **Document:** [547 — D-01 G1-A Recovery Test Matrix, Failure-Injection Scenarios and Provider-Specific Acceptance Evidence](547-d01-g1a-recovery-test-matrix-failure-injection-provider-acceptance-batch542.md).
- Defines L0 deterministic simulation, L1 provider contract simulation, L2 owner-approved sandbox integration and L3 passive production verification boundaries.
- Adds shared X01–X15, GitHub GH01–GH10, Render RN01–RN12 and Supabase SB01–SB14 failure-injection scenarios with exact expected state/recovery/receipt.
- Defines deterministic fixture contract, provider-specific acceptance evidence, destructive production exclusions, coverage exit criteria and RFT001–RFT016.
- Explicitly requires real state-transition assertions; no dummy tests or placeholder success.
- No test/fixture/mock, provider sandbox, failure injection, GitHub ref operation, Render deploy, Supabase migration, credential, source, branch, workflow, PR, merge or deployment changed.
- **Next:** Batch 543 — D-01 G1-A recovery verification oracle, independent state comparison and evidence acceptance protocol.


## Batch 543 — D-01 Recovery Verification Oracles and Independent Acceptance

- **Document:** [548 — D-01 G1-A Recovery Verification Oracle, Independent State Comparison and Evidence Acceptance Protocol](548-d01-g1a-recovery-verification-oracle-independent-state-comparison-acceptance-batch543.md).
- Defines oracle independence O0–O5 and requires separate read-only verification rather than executor self-assertion.
- Specifies GitHub REST + Git protocol ref/commit/tree/path checks; Render deploy/Live/health and runtime build-identity limitations; Supabase disposable schema reconstruction plus independent migration-history/catalog/RLS/role checks.
- Defines no-unintended-side-effect inventory diff, receipt chain, exact post-action package acceptance and ORA001–ORA014.
- Clarifies that generic Render `/api/health` HTTP 200 does not prove deployed commit; build identity is a future option, not an existing verified capability.
- No oracle implementation, test, provider query, ref operation, deploy, migration, recovery, source, credential, branch, PR, merge or deployment action.
- **Next:** Batch 544 — D-01 G1-A full readiness dependency graph, critical-path closure and owner decision package.


## Batch 544 — D-01 Full Readiness Dependency Graph and Owner Decision Package

- **Document:** [549 — D-01 G1-A Full Readiness Dependency Graph, Critical-Path Closure and Owner Decision Package](549-d01-g1a-full-readiness-dependency-graph-critical-path-owner-decision-package-batch544.md).
- Consolidates D-01 Batches 530–543 into GitHub, Render and Supabase workstreams and the critical path from owner/resource identity through evidence acquisition, verification, review and later action gates.
- Records current observed baseline and unresolved findings; distinguishes G0–G15 status and Stage A documentation, Stage B read-only inventory, Stage C implementation and Stage D production action.
- Prepares an informational owner decision brief without requesting or recording approval.
- Defines evidence readiness separately from implementation/deployment readiness and lists critical/high blockers.
- No approval, provider access, credential, source, workflow, branch policy, database, PR, merge or deployment action.
- **Next:** Batch 545 — D-01 G1-A architecture consistency audit, cross-document contradiction register and design-freeze criteria.


## Batch 545 — D-01 Architecture Consistency Audit and Design-Freeze Criteria

- **Document:** [550 — D-01 G1-A Architecture Consistency Audit, Cross-Document Contradiction Register and Design-Freeze Criteria](550-d01-g1a-architecture-consistency-audit-cross-document-contradiction-design-freeze-batch545.md).
- Audits D-01 documents 535–549 (Batches 530–544) across evidence classes, claims, gates, provider boundaries, budgets, temporal coherence, approvals, executor/recovery and acceptance.
- Corrects Supabase migration proof semantics in Documents 542, 546, 547, 548 and 549: provider migration history is compared by version/name/timestamp (the CLI documents timestamp comparison); source Git blob digest and live schema are separate evidence, not remote SQL checksum attestation.
- Clarifies the global 120-request budget takes precedence over per-provider maxima 60+40+30 in Document 541.
- Records DF-001–DF-012 unresolved decisions and D-01 design-freeze/implementation-entry criteria.
- No provider access, credential, schema implementation, verifier, test, source, workflow, branch, PR, merge, database or deployment change.
- **Next:** Batch 546 — D-01 G1-A open decision resolution research: GitHub branch protection, Render environment-group visibility and Supabase migration provenance.


## Batch 546 — D-01 Open Decision Resolution Research

- **Document:** [551 — D-01 G1-A Open Decision Resolution Research: GitHub Branch Protection, Render Environment-Group Visibility and Supabase Migration Provenance](551-d01-g1a-open-decision-research-github-branch-protection-render-envgroup-supabase-provenance-batch546.md).
- Resolves DF-001 by specification: separate read-only GitHub App/unauthenticated public reads; existing push-capable connector is not the collector.
- Resolves DF-002 by distinguishing classic branch protection (Administration read) from active branch rules (Metadata read); bypass actors require owner-sanitized export because read-only ruleset response omits them.
- Resolves DF-004 safe boundary: Render group metadata can be listed without values, but group variable key names have no verified key-only connector/API path; owner-sanitized key-name export or PARTIAL.
- Resolves DF-006 provenance: Git source blob digest + provider migration version/name/timestamp history + live schema fingerprint + future signed execution receipt; no remote SQL checksum assumed.
- Leaves DF-003 Render workspace/service and DF-005 Supabase export-vs-metadata-role as owner decisions.
- No provider resource, workspace, environment group, Supabase project/database, credential, source, workflow, branch, PR, merge or deployment accessed/changed.
- **Next:** Batch 547 — D-01 G1-A evidence gap closure plan, owner-supplied export contracts and safe resource identity confirmation.


## Batch 547 — D-01 Evidence Gap Closure and Owner-Supplied Export Contracts

- **Document:** [552 — D-01 G1-A Evidence Gap Closure Plan, Owner-Supplied Export Contracts and Safe Resource Identity Confirmation](552-d01-g1a-evidence-gap-closure-owner-supplied-export-contracts-safe-resource-identity-batch547.md).
- Defines owner confirmation contracts for exact Render workspace/service and Supabase project identity, separating target selection from authority.
- Defines sanitized Render environment-group key-name export and Supabase project/migration/schema/security/pooling metadata exports; no values, secrets, credentials or application rows.
- Clarifies migration history version/name/timestamp vs source Git blob digests and prohibits assuming a remote checksum.
- Adds strict export provenance/schema/redaction/digest validation, completeness matrix and DF-003/004/005 closure states.
- No export requested/received, no provider resource or database accessed, no credential/source/workflow/branch/PR/merge/deployment change.
- **Next:** Batch 548 — D-01 G1-A evidence export validation threat model, secret-scanning rules and data-minimization assurance.


## Batch 548 — D-01 Evidence Export Validation Threat Model and Data Minimization

- **Document:** [553 — D-01 G1-A Evidence Export Validation Threat Model, Secret-Scanning Rules and Data-Minimization Assurance](553-d01-g1a-evidence-export-validation-threat-model-secret-scanning-data-minimization-batch548.md).
- Defines untrusted-export threat model, strict intake/schema/parser limits, provider-specific and generic secret detection, student/PII/data-row rejection, screenshot/PDF OCR and malicious-file controls.
- Defines quarantine→scan→allowlist projection→manual review→rescan→canonicalize→digest pipeline and V0–V4 assurance levels.
- Explicitly prohibits printing/hashing/retaining secret values; distinguishes Supabase publishable vs secret/service-role key classes.
- Adds incident response and EXP001–EXP020; no export requested/received/scanned and no implementation.
- **Next:** Batch 549 — D-01 G1-A evidence schema implementation readiness audit and validator test specification.


## Batch 549 — D-01 Evidence Schema Validator Readiness and Test Specification

- **Document:** [554 — D-01 G1-A Evidence Schema Implementation Readiness Audit and Validator Test Specification](554-d01-g1a-evidence-schema-validator-readiness-audit-test-specification-batch549.md).
- Audits implementation maturity for common/provider schemas, E0–E6, claims, manifests, JCS, SHA-256, DSSE, provenance, temporal, coverage and redaction.
- Defines staged validator pipeline and strict parser rules including duplicate-key rejection before schema validation.
- Specifies positive/negative tests for schema, JCS official vectors, digest boundaries, DSSE exact-byte/trust/authority, provenance, claims, temporal drift, completeness and secret/student-data scanning.
- Defines synthetic canary tests as security fixtures only, not dummy engine tests or fabricated production evidence.
- Lists implementation blockers: schema IDs/fields, trust root, signer authorization, owner approval channel, export shapes, detector corpus and resource isolation.
- No schema, parser, canonicalizer, verifier, scanner, dependency, test, fixture, CI, provider, source, branch, PR, database or deployment change.
- **Next:** Batch 550 — D-01 G1-A evidence validator implementation sequencing, dependency lockfile policy and zero-secret test harness design.


## Batch 550 — D-01 Validator Dependency, Lockfile and Zero-Secret Harness Plan

- **Document:** [555 — D-01 G1-A Evidence Validator Implementation Sequencing, Dependency Lockfile Policy and Zero-Secret Test Harness Design](555-d01-g1a-evidence-validator-implementation-sequencing-dependency-lockfile-zero-secret-harness-batch550.md).
- Inspects the frozen main dependency baseline: FastAPI/Pydantic v2 and current audio/AI packages; no `pyproject.toml`, `uv.lock`, `poetry.lock` or dedicated evidence lockfile at checked paths.
- Researches candidates: `jsonschema` 4.26.0 for Draft 2020-12, `jcs` 0.3.0 vs `rfc8785` 0.1.4, `in-toto` 3.1.0, `securesystemslib` 1.6.0 and `cryptography` 51.0.1; no package installed/selected.
- Defines standard-library-first parsing/SHA-256, dedicated exact lockfiles/SBOM/license/provenance policy, offline zero-secret canary harness and staged I0–I11 implementation sequence.
- No dependency, lockfile, schema, test, code, CI, provider, credential, source, branch, PR, database, merge or deployment changed.
- **Next:** Batch 551 — D-01 G1-A dependency candidate compatibility matrix, transitive footprint and standards-conformance gate.


## Batch 551 — D-01 Dependency Compatibility and Standards-Conformance Gate

- **Document:** [556 — D-01 G1-A Dependency Candidate Compatibility Matrix, Transitive Footprint and Standards-Conformance Gate](556-d01-g1a-dependency-candidate-compatibility-transitive-footprint-standards-conformance-batch551.md).
- Compares Python compatibility, license, wheel size, transitive dependencies, maintenance and provenance for jsonschema 4.26.0, jcs 0.3.0, rfc8785 0.1.4, securesystemslib 1.6.0, cryptography 51.0.1 and in-toto 3.1.0.
- Recommends standard-library-first parsing/hash, jsonschema for Draft 2020-12, jcs candidate with differential tests, securesystemslib verify-only profile, and a separate signer/KMS/HSM boundary.
- Rejects full in-toto as default for envelope-only use due unnecessary transitive footprint/provenance concerns; DSSE PAE adapter remains conditional and must use established crypto primitives.
- Defines separate verifier/signer/dev lockfiles, SBOM and conformance gates; no package installed and no lockfile/dependency changed.
- **Next:** Batch 552 — D-01 G1-A JSON Schema/Pydantic source-of-truth decision, contract generation and runtime validation architecture.


## Batch 552 — D-01 JSON Schema/Pydantic Source-of-Truth Decision

- **Document:** [557 — D-01 G1-A JSON Schema/Pydantic Source-of-Truth Decision, Contract Generation and Runtime Validation Architecture](557-d01-g1a-jsonschema-pydantic-source-of-truth-contract-generation-runtime-validation-batch552.md).
- Decides hand-authored JSON Schema Draft 2020-12 is the single source of truth for evidence contracts; jsonschema Draft202012Validator validates untrusted records after strict byte parsing.
- Keeps Pydantic for existing application/API models only; avoids a parallel Pydantic evidence model and schema drift.
- Defines local-only $ref registry, strict object closure with unevaluatedProperties at composition boundaries, tagged oneOf/const unions, explicit format checks and separate semantic/provenance validation.
- Specifies strict parser → schema → semantic → redaction → JCS/digest → DSSE → claim graph pipeline and schema release process.
- No schema, Pydantic model, dependency, validator, test, CI, provider, source, branch, PR, database, merge or deployment changed.
- **Next:** Batch 553 — D-01 G1-A schema contract partitioning, shared definitions and provider-specific record union design.


## Batch 553 — D-01 Schema Partitioning and Provider Record Unions

- **Document:** [558 — D-01 G1-A Schema Contract Partitioning, Shared Definitions and Provider-Specific Record Union Design](558-d01-g1a-schema-contract-partition-shared-definitions-provider-record-unions-batch553.md).
- Separates provider EvidenceRecord observations from ControlArtifact authority/review/action receipts, resolving the missing OWNER_APPROVAL/ACTION_RECEIPT/VERIFIER_RECEIPT types in the initial record union.
- Defines common IDs/digests/timestamps/resource identities, finite tagged provider record union and provider field ownership for GitHub, Render, Supabase and linkage.
- Defines separate control artifact union, manifest composition, namespaced extensions and pinned local-only schema reference resolution.
- Preserves no-value Render environment records and no-assumed-remote-checksum Supabase migration records.
- No schema files, models, dependencies, tests, validator, provider, credential, source, branch, workflow, PR, database, merge or deployment changed.
- **Next:** Batch 554 — D-01 G1-A common EvidenceRecord and ControlArtifact field-level contract, requiredness and conditional invariants.


## Batch 554 — D-01 Common EvidenceRecord and ControlArtifact Field Contract

- **Document:** [559 — D-01 G1-A Common EvidenceRecord and ControlArtifact Field-Level Contract, Requiredness and Conditional Invariants](559-d01-g1a-common-evidencerecord-controlartifact-field-contract-requiredness-conditional-invariants-batch554.md).
- Defines the common EvidenceRecord envelope, ControlArtifact envelope, typed provider/resource identity and field-level requiredness.
- Separates record acquisition status, claim evaluation status and package decision; distinguishes missing, empty, not returned, not visible, redacted and not evaluated.
- Defines proposed timestamp semantics, normalized UTC representation, provider raw timestamp retention and explicit leap-second decision gate.
- Defines method/revision/provenance/redaction contracts and artifact-specific conditions for owner confirmation/approval, reviewer attestation, verifier receipt, action plan, preflight/action/recovery receipts and export/redaction attestations.
- Adds provider/resource matching, JSON Schema versus semantic-validation boundary, claim/gate traceability and CTR001–CTR015 proposed findings.
- Documents unresolved enum/bound/trust/authority/digest/owner-approval decisions. D-01 remains NOT DESIGN-FROZEN; G1-A remains PENDING OWNER APPROVAL and NOT READY FOR IMPLEMENTATION.
- No schema, model, validator, signer, scanner, dependency, lockfile, test, fixture, CI, provider, source, workflow, branch, PR, database, merge or deployment changed.
- **Next:** Batch 555 — D-01 G1-A provider-specific EvidenceRecord field contracts and export-to-schema mapping.


## Batch 555 — D-01 Provider-Specific EvidenceRecord Contracts and Export Mapping

- **Document:** [560 — D-01 G1-A Provider-Specific EvidenceRecord Field Contracts and Export-to-Schema Mapping](560-d01-g1a-provider-specific-evidencerecord-field-contracts-export-to-schema-mapping-batch555.md).
- Maps GitHub repository/source, classic branch protection, rulesets, active branch rules and Actions runs to separate evidence records; distinguishes endpoint permissions, parent ruleset inclusion, bypass-actor visibility, run status/conclusion and pagination.
- Maps Render workspace/service/deploy and separate direct-service versus linked-environment-group key inventories; prohibits variable values, value hashes and secret-file contents.
- Maps Supabase project and migration-history Management API fields; explicitly prohibits inventing applied_at or remote SQL checksums from version/name.
- Defines metadata-only Supabase catalog/security query contracts, read-only/least-privilege constraints, query-set/schema-fingerprint provenance and no application-row capture.
- Adds cross-provider linkage, provider pagination/snapshot/freshness rules, permission visibility semantics, PRV001–PRV020 proposed findings and provider-specific adversarial tests.
- Research references include official GitHub, Render and Supabase documentation. No provider account was queried and no export was requested.
- No schema, export, credential, query, code, dependency, lockfile, test, fixture, workflow, branch, PR, merge, database or deployment changed.
- **Next:** Batch 556 — D-01 G1-A provider export intake, pagination receipt and snapshot-consistency protocol.


## Batch 556 — D-01 Provider Export Intake, Pagination and Snapshot Consistency

- **Document:** [561 — D-01 G1-A Provider Export Intake, Pagination Receipt and Snapshot-Consistency Protocol](561-d01-g1a-provider-export-intake-pagination-receipts-snapshot-consistency-batch556.md).
- Separates request completion, pagination completion, identity completeness, snapshot coherence and evidence completeness.
- Defines immutable acquisition runs and endpoint-specific pagination receipts; GitHub Link-header, Render cursor and Supabase endpoint-specific single-response/pagination semantics are kept distinct.
- Defines cursor-loop/duplicate identity checks, bounded retry/backoff and provider-specific rate-limit handling.
- Specifies GitHub immutable commit/tree pinning, Render service/group/deploy anchor rechecks and Supabase read-only catalog/migration observation intervals.
- Adds quarantine/projection/redaction, failure-atomic publication, immutable run state machine and PAG/SNP/PUB finding families.
- Research references include official GitHub, Render and Supabase pagination/rate-limit documentation. No provider account was accessed.
- No export, credential, schema, parser, scanner, test, fixture, dependency, workflow, source, branch, PR, database, merge or deployment changed.
- **Next:** Batch 557 — D-01 G1-A provider snapshot identity, freshness, drift and contradiction adjudication.


## Batch 557 — D-01 Provider Snapshot Identity, Freshness, Drift and Contradiction Adjudication

- **Document:** [562 — D-01 G1-A Provider Snapshot Identity, Freshness, Drift and Contradiction Adjudication](562-d01-g1a-provider-snapshot-identity-freshness-drift-contradiction-adjudication-batch557.md).
- Defines typed snapshot identities for immutable Git objects, mutable Git refs/GitHub policy/CI, Render service/deploy/environment inventories, Supabase migration/catalog/security records and ControlArtifacts.
- Defines claim-specific freshness classes F0–F6 without inventing universal TTLs; adds clock-uncertainty and acquisition-interval evaluation.
- Specifies provider-specific drift handling, ETag/304 limitations, Render deploy lifecycle rechecks and cross-provider coherence requirements.
- Adds contradiction taxonomy C1–C10, source-authority boundaries, invalidation/revalidation matrix and FSH001–FSH018 findings.
- Important security finding: Supabase documents built-in supabase_read_only_user as reading all tables through pg_read_all_data and bypassing RLS; it is incompatible with the no-application-row evidence policy. Use a narrower approved role or sanitized metadata export; otherwise leave claims PARTIAL.
- No provider account/resource, DB role, credential, migration, export, schema, query, code, dependency, test, fixture, workflow, branch, PR, merge or deployment changed.
- **Next:** Batch 558 — D-01 G1-A claim-specific freshness matrix, evidence entailment and gate evaluation rules.


## Batch 558 — D-01 Claim-Specific Freshness Matrix and Gate Evaluation

- **Document:** [563 — D-01 G1-A Claim-Specific Freshness Matrix, Evidence Entailment and Gate Evaluation Rules](563-d01-g1a-claim-specific-freshness-matrix-evidence-entailment-gate-evaluation-batch558.md).
- Operationalizes all 54 registered claims across REP, CI, RND, DB, LINK and EVI families with minimum evidence, F0–F6 freshness class, anchor, dependencies and gate closure.
- Preserves Batch 533 initial TTL proposals (60-second main-ref preflight, 5-minute credential/service/deploy state, 15-minute database identity/schema, immutable artifacts no expiry) as unmeasured/unapproved values.
- Defines claim-state semantics, registered entailment rules, G0–G15 mandatory claim groups, fail-closed gate closure, S0–S3 contradiction severity and dependency invalidation.
- Explicitly blocks prohibited inference and ACCEPTED_RISK gate bypass; adds ENT/FRS/GAT findings and 54-claim positive/negative test requirements.
- Reconciles the Supabase broad read-only-role prohibition and Render direct/group inventory split with claim closure requirements.
- No machine-readable registry, schema, verifier, freshness/gate engine, provider access, export, credential, code, dependency, test, fixture, workflow, branch, PR, database, merge or deployment changed.
- **Next:** Batch 559 — D-01 G1-A claim registry consistency audit, gate coverage and contradiction/freshness rule validation.


## Batch 559 — D-01 Claim Registry Consistency, Gate Coverage and Rule Validation

- **Document:** [564 — D-01 G1-A Claim Registry Consistency Audit, Gate Coverage and Contradiction/Freshness Rule Validation](564-d01-g1a-claim-registry-consistency-gate-coverage-contradiction-freshness-validation-batch559.md).
- Reconciles all 54 claims and G0–G15 gates against EvidenceRecord/ControlArtifact types, provider field contracts, snapshot/freshness rules and claim entailment.
- Identifies critical gate issues: G0/G1/G2/G12 owner-identity/action-approval circularity; G5 incorrectly includes EVI-006 action approval; G4 lacks an explicit Render permission claim; G8 lacks database recovery prerequisites when DB actions are in scope; G10 lacks a finite formal-verification claim.
- Flags DB-008 overbroad "cannot read student rows" proposition, LINK-004 migration equivalence overclaim, EVI-008 audit-surface coverage gap and record-status/field-availability overlap.
- Corrects the unsupported Render group-key API/pagination statements in Documents 560 and 561: group metadata is safe, but group key names require owner-sanitized export or remain PARTIAL.
- Distinguishes Supabase Management API migration version/name evidence from CLI migration metadata and source Git digests; no remote SQL checksum inferred.
- Adds CC001–CC012 and CA-001–CA-012 consistency findings/corrective actions; D-01 remains NOT DESIGN-FROZEN and G1-A PENDING OWNER APPROVAL.
- No claim registry, schema, verifier, provider collector, credentials, provider resources, tests, dependencies, workflows, source, branch, PR, database, merge or deployment changed.
- **Next:** Batch 560 — D-01 G1-A owner identity, resource confirmation, scope approval and action approval separation protocol.


## Batch 560 — D-01 Owner Identity, Resource Confirmation, Scope and Action Approval Separation

- **Document:** [565 — D-01 G1-A Owner Identity, Resource Confirmation, Scope Approval and Action Approval Separation Protocol](565-d01-g1a-owner-identity-resource-confirmation-scope-approval-action-approval-separation-batch560.md).
- Separates OWNER_IDENTITY_ATTESTATION, OWNER_CONFIRMATION, EVIDENCE_SCOPE_APPROVAL and action-specific OWNER_APPROVAL.
- Defines provider-specific authority domains for GitHub, Render and Supabase; a principal's identity/authority on one provider cannot be inferred for another.
- Removes G0/G1/G2/G12 circularity with provisional target discovery, authenticated owner authority, immutable resource binding, bounded read-only scope approval, later independent action approval and fresh preflight.
- Specifies least-privilege provider scopes, no-secret/no-application-row prohibitions, expiry/revocation/nonce anti-replay and artifact-to-claim/gate mapping.
- Adds AUTH001–AUTH015 proposed findings and identity/scope/action/gate negative-test requirements.
- No identity proof, owner confirmation, scope approval or action approval requested/recorded; no provider access, credential, schema, code, test, dependency, workflow, branch, PR, database, merge or deployment changed.
- **Next:** Batch 561 — D-01 G1-A authority artifact schema, trust binding, revocation and anti-replay field-level contract.


## Batch 561 — D-01 Authority Artifact Schema, Trust Binding, Revocation and Anti-Replay

- **Document:** [566 — D-01 G1-A Authority Artifact Schema, Trust Binding, Revocation and Anti-Replay Field-Level Contract](566-d01-g1a-authority-artifact-schema-trust-binding-revocation-antireplay-batch561.md).
- Defines common issuer/trust fields and field-level contracts for OWNER_IDENTITY_ATTESTATION, OWNER_CONFIRMATION, EVIDENCE_SCOPE_APPROVAL and OWNER_APPROVAL.
- Separates OIDC ID Token identity validation (only when actually available) from provider-native principal identity and provider-specific role evidence; no provider access token is treated as an ID Token.
- Defines immutable authority artifacts with append-only revocation/consumption events, expiry, invalidation, nonce replay controls and unknown-outcome handling.
- Specifies DSSE/JWT trust boundaries, exact payload/type binding, algorithm allowlist, issuer/subject/audience/nonce checks and least-privilege permission boundaries.
- Adds AUTHORITY_REVOCATION/AUTHORITY_CONSUMPTION artifact proposals and TRU001–TRU018 findings.
- No identity provider configured, identity authenticated, key/trust root created, approval requested/recorded, schema, code, dependency, test, fixture, workflow, provider, credential, branch, PR, database, merge or deployment changed.
- **Next:** Batch 562 — D-01 G1-A provider authority evidence mapping and least-privilege role proof matrix.


## Batch 562 — D-01 Provider Authority Evidence and Least-Privilege Role Proof

- **Document:** [567 — D-01 G1-A Provider Authority Evidence Mapping and Least-Privilege Role Proof Matrix](567-d01-g1a-provider-authority-evidence-least-privilege-role-proof-matrix-batch562.md).
- Defines effective permission as the intersection of principal role ceiling, credential scope, resource allowlist, endpoint requirement and organization policy; PostgreSQL additionally requires inherited role/grant/ownership/RLS/function closure.
- GitHub: separates source reader from policy/CI reader; records current connector-visible push=true as disqualifying for read-only collector; branch protection Administration read and Actions read/log capability remain explicit constraints.
- Render: scoped API keys are workspace-bound and role-capped; global Read only preset is rejected because it exposes env/group-env/secret-file values and Postgres credentials; recommends Clear all then narrowly selecting non-sensitive metadata/deploy reads.
- Supabase: scoped PAT only; separates Project settings/Migrations read from Database Read-only; Database Read-only exposes execute_sql and is not accepted for no-row collection absent a restricted SQL role; excludes API key secrets/Auth signing keys/env secrets and legacy full-access PATs.
- Adds provider permission receipt, G4/G13 mapping, PERM001–PERM022 findings and adversarial permission tests.
- Research references include current official GitHub, Render, Supabase and PostgreSQL permission documentation.
- No provider account/principal/resource queried; no credential/key/role created or changed; no schema, code, dependency, test, workflow, source, branch, PR, database, merge or deployment changed.
- **Next:** Batch 563 — D-01 G1-A provider permission drift, credential rotation and point-of-use revalidation protocol.


## Batch 563 — D-01 Provider Permission Drift, Credential Rotation and Point-of-Use Revalidation

- **Document:** [568 — D-01 G1-A Provider Permission Drift, Credential Rotation and Point-of-Use Revalidation Protocol](568-d01-g1a-provider-permission-drift-credential-rotation-point-of-use-revalidation-batch563.md).
- Defines 18 permission-drift events and required invalidation/revalidation behavior across GitHub, Render, Supabase PAT and PostgreSQL role privileges.
- Specifies G4 acquisition permission checks and G13 point-of-use preflight; permission evidence is recomputed from principal role, credential scope, resource allowlist and endpoint policy.
- GitHub: separates fine-grained PAT/App token lifetimes; Render: key revocation is immediate and member-role changes alter effective access; Supabase: scoped PAT scopes are fixed at creation, replacement required, current role checked on every request.
- Defines planned vs compromise rotation, unknown-outcome handling, immutable historical package supersession, permission drift receipts and affected claim/gate invalidation.
- Adds DRF001–DRF022 and rotation/revocation/preflight adversarial test requirements.
- No provider credential created/inspected/rotated/revoked/used; no provider account/resource or DB role accessed; no schema, code, dependency, test, workflow, source, branch, PR, database, merge or deployment changed.
- **Next:** Batch 564 — D-01 G1-A permission drift threat model, rotation failure scenarios and recovery acceptance matrix.


## Batch 564 — D-01 Permission Drift Threat Model and Rotation Failure Recovery

- **Document:** [569 — D-01 G1-A Permission Drift Threat Model, Rotation Failure Scenarios and Recovery Acceptance Matrix](569-d01-g1a-permission-drift-threat-model-rotation-failure-recovery-acceptance-batch564.md).
- Defines 24 STRIDE-style threats covering credential theft, overprivilege, principal-role drift, scope escalation, confused deputy, cross-provider authority, revocation delay, replay, unknown outcomes, audit gaps and DB role inheritance.
- Defines 16 rotation/recovery failure scenarios, provider-specific recovery acceptance for GitHub/Render/Supabase/PostgreSQL, S0–S4 incident severity and fail-closed recovery state machine.
- Requires reconciliation of unknown create/revoke outcomes, old-credential revocation proof, replacement scope proof, new evidence run and independent review; no blind retry or credential overlap during compromise.
- Adds recovery receipt fields and THR001–THR020 findings plus fault-injection acceptance scenarios.
- No credential/key/token created, inspected, rotated, revoked or used; no provider account/resource or database role accessed; no schema, code, dependency, test, fixture, workflow, source, branch, PR, database, merge or deployment changed.
- **Next:** Batch 565 — D-01 G1-A permission receipt canonicalization, digest binding and provider scope comparison rules.


## Batch 565 — D-01 Permission Receipt Canonicalization and Scope Comparison

- **Document:** [570 — D-01 G1-A Permission Receipt Canonicalization, Digest Binding and Provider Scope Comparison Rules](570-d01-g1a-permission-receipt-canonicalization-digest-binding-provider-scope-comparison-batch565.md).
- Defines five permission evidence layers: source receipt, normalized manifest, effective permission evaluation, scope diff and gate binding.
- Specifies canonical permission atoms, deterministic semantic set ordering before RFC 8785 JCS, raw-provider-value preservation, opaque ID case preservation, duplicate-key rejection and domain-separated digest boundaries.
- Defines provider normalization for GitHub/Render/Supabase/PostgreSQL and an effective-permission proof that keeps principal role, credential scope, resource ACL, org policy and endpoint requirements distinct.
- Defines ADDED_ALLOW/REMOVED_ALLOW/CONDITION_CHANGED/RESOURCE_SCOPE_BROADENED/CREDENTIAL_ROTATED/UNKNOWN_CHANGED/INCOMPARABLE comparison outcomes and G4/G13 consequences.
- Adds CAN001–CAN020 and canonicalization/effective-permission acceptance tests.
- No canonicalizer, schema, digest service, signer, verifier, permission evaluator, credential, provider resource, DB role, test, dependency, workflow, source, branch, PR, database, merge or deployment changed.
- **Next:** Batch 566 — D-01 G1-A permission vocabulary registry, provider adapter conformance and semantic version migration rules.


## Batch 566 — D-01 Permission Vocabulary, Provider Adapter Conformance and Version Migration

- **Document:** [571 — D-01 G1-A Permission Vocabulary Registry, Provider Adapter Conformance and Semantic Version Migration Rules](571-d01-g1a-permission-vocabulary-registry-provider-adapter-conformance-version-migration-batch566.md).
- Defines canonical identity/metadata, operational evidence, sensitive-read, mutation and control permission vocabularies with confidentiality/integrity/availability risk domains.
- Maps GitHub, Render, Supabase Management API and PostgreSQL permissions to conservative composite capabilities; preserves raw provider tokens and source/API versions.
- Explicitly maps GitHub Actions read to run/result/log/artifact residual capabilities, Render global Read only to secret-value exposure, and Supabase Database Read-only to SQL/application-row read capability.
- Defines adapter conformance, positive/negative fixtures, unknown permission fail-closed behavior, separate vocabulary/API/adapter/digest versions and breaking migration protocol.
- Adds VOC001–VOC020; no vocabulary file, adapter, schema, fixture, evaluator, credential, provider resource, DB role, test, dependency, workflow, source, branch, PR, database, merge or deployment changed.
- **Next:** Batch 567 — D-01 G1-A permission vocabulary coverage audit, endpoint-to-atom exhaustiveness and unknown-scope adversarial catalogue.


## Batch 567 — D-01 Permission Vocabulary Coverage and Endpoint-to-Atom Exhaustiveness

- **Document:** [572 — D-01 G1-A Permission Vocabulary Coverage Audit, Endpoint-to-Atom Exhaustiveness and Unknown-Scope Adversarial Catalogue](572-d01-g1a-permission-vocabulary-endpoint-atom-coverage-unknown-scope-adversarial-batch567.md).
- Audits selected GitHub, Render, Supabase and PostgreSQL endpoints against canonical permission atoms and maps claim coverage for all 54 claims.
- Separates GitHub repository rulesets (Metadata/Rulesets read), active branch rules (Metadata read), rule suites (Administration/Rulesets read) and classic branch protection (Administration read).
- Confirms GitHub Actions read retains LOG_READ/ARTIFACT_READ residual capability; G4 cannot claim strict least privilege without owner-sanitized metadata or explicit approved residual risk.
- Corrects Render key-name boundary: both direct service and linked group variable endpoints are value-bearing or omit values without permission; neither is a key-name-only API. Direct and group key names require separate owner-sanitized exports.
- Maps Render services/deploys/projects/groups, logs, workflow secrets, Postgres credentials and write/run scopes; excludes sensitive-value and mutation permissions.
- Maps Supabase Project settings/Migrations read separately from Database Read-only (SQL/application-row capability), env variables, secret names, API keys, JWT secrets, function secrets and logs.
- Adds U01–U20 unknown-scope adversarial catalogue and CA-013–CA-020 corrective actions; Documents 560/561/563/567/571 updated for Render direct/group key export correction.
- No provider endpoint/account/credential/database role accessed; no adapter, schema, code, dependency, test, fixture, workflow, source, branch, PR, database, merge or deployment changed.
- **Next:** Batch 568 — D-01 G1-A evidence export sanitization, owner-supplied manifest and redaction receipt conformance protocol.


## Batch 568 — D-01 Evidence Export Sanitization, Owner-Supplied Manifest and Redaction Receipt

- **Document:** [573 — D-01 G1-A Evidence Export Sanitization, Owner-Supplied Manifest and Redaction Receipt Conformance Protocol](573-d01-g1a-evidence-export-sanitization-owner-manifest-redaction-receipt-conformance-batch568.md).
- Defines owner-controlled sanitized exports for GitHub branch policy/CI metadata, Render direct/group key names and Supabase catalog/security metadata.
- Requires source values to be removed before serialization/transfer; no Render direct/group env endpoint use, no GitHub raw logs/artifacts, no Supabase application rows/secrets.
- Defines common export manifest, source provenance, completeness/pagination, owner attestation, redaction receipt, digest and reviewer conformance.
- Corrects redaction digest boundary in Document 559: never persist raw digest for secret-bearing source artifacts; use source event reference and digest only the sanitized projection.
- Adds EXP001–EXP020 and export acceptance requirements; no export requested/generated/received.
- No provider account, credential, DB role, secret, env value, log, application row, schema, exporter, scanner, code, dependency, test, fixture, workflow, source, branch, PR, database, merge or deployment changed.
- **Next:** Batch 569 — D-01 G1-A owner export authenticity, completeness attestation and independent reproduction protocol.


## Batch 569 — D-01 Owner Export Authenticity, Completeness and Independent Reproduction

- **Document:** [574 — D-01 G1-A Owner Export Authenticity, Completeness Attestation and Independent Reproduction Protocol](574-d01-g1a-owner-export-authenticity-completeness-independent-reproduction-batch569.md).
- Defines evidence-origin subtypes without inventing new E0–E6 classes; distinguishes direct provider API, owner-sanitized API/UI export, manual transcription, screenshot and verifier-derived evidence.
- Defines independent reviewer duties for identity, scope, source, completeness, pagination/counts, redaction, digest and provenance without receiving secrets/logs/application rows.
- Adds reproduction receipt, X0–X5 export confidence/disposition grades, provider-specific review procedures, manual export constraints and dispute/reissue workflow.
- Requires reviewer to preserve limitations and not promote E2 owner exports into E4/E5 merely by signing; E6 is acceptance of exact package digest.
- Adds REP001–REP020 findings and independent reproduction acceptance tests.
- No owner export requested/received/reviewed; no provider account, credential, database role, secret, environment value, log, application row, schema, reviewer tool, code, dependency, test, fixture, workflow, source, branch, PR, database, merge or deployment changed.
- **Next:** Batch 570 — D-01 G1-A evidence export conformance fixtures, independent reviewer test matrix and redaction failure injection plan.


## Batch 570 — D-01 Evidence Export Conformance, Reviewer Tests and Redaction Failure Injection

- **Document:** [575 — D-01 G1-A Evidence Export Conformance Fixtures, Independent Reviewer Test Matrix and Redaction Failure Injection Plan](575-d01-g1a-export-conformance-fixtures-reviewer-test-matrix-redaction-failure-injection-batch570.md).
- Defines offline synthetic non-secret fixture catalogues for common manifests, GitHub policy/CI, Render direct/group key exports and Supabase catalog/security exports.
- Defines source-side sanitizer, collector quarantine, independent reviewer and output-channel failure injection; includes 16 redaction injection cases and 20 common manifest conformance cases.
- Requires 0 canary values in logs/errors/telemetry/artifacts/final packages, 100% blocking of prohibited-field cases, and no real credentials/application rows in fixtures.
- Clarifies synthetic conformance tests prove only defined sanitizer/verifier behavior, not live provider export truth/completeness.
- No fixture/test/scanner/sanitizer/exporter/schema/code/workflow created; no provider account, credential, secret, env value, log or application row accessed; no dependency/source/branch/PR/database/merge/deployment changed.
- **Next:** Batch 571 — D-01 G1-A export retention, quarantine deletion, data minimization and privacy lifecycle rules.


## Batch 571 — D-01 Export Retention, Quarantine Deletion and Privacy Lifecycle

- **Document:** [576 — D-01 G1-A Export Retention, Quarantine Deletion, Data Minimization and Privacy Lifecycle Rules](576-d01-g1a-export-retention-quarantine-deletion-data-minimization-privacy-lifecycle-batch571.md).
- Defines D0–D7 data classes, purpose/claim-specific retention policy records and artifact-specific retention handling without inventing numeric durations.
- Specifies quarantine lifecycle for accidental secrets/application rows, no raw secret digest, no indexing/preview, immediate incident handling and separate legal-hold vault boundary.
- Defines logical deletion, cryptographic erasure preconditions, media sanitization, backup/replica/cache/index coverage, deletion receipt and explicit residual backup expiry.
- Adds privacy minimization for principal IDs, Render key names, database object names, logs/telemetry and reviewer access.
- Adds RET001–RET020 findings and lifecycle/deletion acceptance tests; cites NIST SP 800-88 Rev. 2 and NIST SP 800-53 retention controls.
- No export, storage object, quarantine item or deletion operation performed; no provider access, credential, secret, env value, log, application row, schema, storage, KMS, code, dependency, test, fixture, workflow, source, branch, PR, database, merge or deployment changed.
- **Next:** Batch 572 — D-01 G1-A retention schedule decision matrix, legal hold boundaries and deletion proof requirements.


## Batch 572 — D-01 Retention Schedule Decision Matrix, Legal Hold and Deletion Proof

- **Document:** [577 — D-01 G1-A Retention Schedule Decision Matrix, Legal Hold Boundaries and Deletion Proof Requirements](577-d01-g1a-retention-schedule-decision-matrix-legal-hold-deletion-proof-requirements-batch572.md).
- Defines artifact-specific retention decision template and D0–D7 schedule matrix; numeric retention durations remain owner/privacy/legal decisions.
- Defines legal hold scope/authority/review/release, separate-vault boundary for prohibited content, and retention calculation template.
- Defines DLV0–DLV6 deletion proof levels separating request, primary deletion, all known copies, backup expiry, cryptographic erasure and independent review.
- Specifies backup/replica/cache/index residual retention, cryptographic erase preconditions, retention approval matrix and SCH001–SCH020 findings.
- No retention duration approved, legal hold created, export/storage/backup/replica/cache/KMS/deletion operation performed; no schema, code, dependency, test, fixture, workflow, source, branch, PR, database, merge or deployment changed.
- **Next:** Batch 573 — D-01 G1-A privacy threat model, re-identification risk and metadata exposure review.


## Batch 573 — D-01 Privacy Threat Model, Re-Identification Risk and Metadata Exposure

- **Document:** [578 — D-01 G1-A Privacy Threat Model, Re-Identification Risk and Metadata Exposure Review](578-d01-g1a-privacy-threat-model-reidentification-metadata-exposure-review-batch573.md).
- Defines P0–P4 privacy classes and 22 metadata exposure threats across GitHub, Render, Supabase/PostgreSQL, principals, timestamps, small counts, key names, schema/role names and stable pseudonyms.
- Defines re-identification/linkability assessment, restricted canonical evidence vs aliased general reports, keyed per-purpose pseudonymization and prohibition on plain hashes of low-entropy IDs.
- Specifies field-level minimization, small-count suppression, metadata privacy by provider and privacy risk dimensions.
- Explicitly states pseudonymization is not anonymization; exact IDs remain in restricted signed evidence where necessary; differential privacy is excluded from exact evidence claims.
- Adds PRVY001–PRVY018 and privacy acceptance tests; cites NIST SP 800-188 and SP 800-226.
- No real personal/provider data, environment keys, database objects, accounts, credentials, pseudonym keys, alias maps, schema, code, dependency, test, fixture, workflow, source, branch, PR, database, merge or deployment accessed/created/changed.
- **Next:** Batch 574 — D-01 G1-A metadata disclosure review matrix, report projection contract and safe UI output rules.


## Batch 574 — D-01 Metadata Disclosure Review, Report Projection and Safe UI Output

- **Document:** [579 — D-01 G1-A Metadata Disclosure Review Matrix, Report Projection Contract and Safe UI Output Rules](579-d01-g1a-metadata-disclosure-report-projection-safe-ui-output-rules-batch574.md).
- Defines A0–A5 audience classes (custodian, owner, reviewer, operator, general user, public) and one exact canonical evidence record with purpose-bound projections.
- Adds field-level disclosure matrix for GitHub/Render/Supabase metadata, aliases, key names, role/schema details, principal IDs, timestamps, counts and findings.
- Defines scoped alias/tokenization, count/timestamp coarsening, safe UI/chat rendering, untrusted provider text handling, download controls and projection validation.
- Ensures projections cannot promote canonical claim/gate status; no public sharing/report generation is authorized.
- Adds OUT001–OUT016 and projection acceptance tests; no report generator, alias map, key, real data, provider access, schema, code, dependency, test, fixture, workflow, source, branch, PR, database, merge or deployment changed.
- **Next:** Batch 575 — D-01 G1-A privacy review governance, disclosure approval and external sharing decision protocol.


## Batch 575 — D-01 Privacy Review Governance, Disclosure Approval and External Sharing

- **Document:** [580 — D-01 G1-A Privacy Review Governance, Disclosure Approval and External Sharing Decision Protocol](580-d01-g1a-privacy-review-governance-disclosure-approval-external-sharing-protocol-batch575.md).
- Defines owner, evidence custodian, privacy/security reviewer, independent reviewer, legal/records authority, release approver and recipient separation of duties.
- Defines R0–R6 disclosure tiers from canonical restricted through public; owner evidence-scope approval is not disclosure approval.
- Adds DISCLOSURE_REVIEW, EXTERNAL_RELEASE_APPROVAL, SHARE_RECEIPT and WITHDRAWAL_RECEIPT artifact contracts.
- Proposes G16 Disclosure/External Sharing Gate for external/public release, with exact projection digest, audience, recipient, purpose, channel, expiry and privacy review.
- Defines recipient-bound release/withdrawal, re-identification and onward-use conditions, DISC001–DISC016 and negative tests.
- No report, share link, external release, recipient access or approval created; no real data, provider access, schema, code, dependency, test, fixture, workflow, source, branch, PR, database, merge or deployment changed.
- **Next:** Batch 576 — D-01 G1-A disclosure review test catalogue, external release failure injection and withdrawal verification.


## Batch 576 — D-01 Disclosure Review Tests, External Release Failure Injection and Withdrawal Verification

- **Document:** [581 — D-01 G1-A Disclosure Review Test Catalogue, External Release Failure Injection and Withdrawal Verification](581-d01-g1a-disclosure-review-test-catalogue-external-release-failure-withdrawal-verification-batch576.md).
- Defines deterministic synthetic test catalogues for disclosure artifacts, R0–R6 audience escalation, projection privacy failures, share-channel security, withdrawal/deletion and G16 gate outcomes.
- Requires exact projection/recipient/channel/expiry binding, no open/public links by default, no prohibited content, no real recipients/data, and zero external network calls in tests.
- Distinguishes platform link revocation from recipient-side copy deletion; withdrawal cannot claim all-copy erasure without proof.
- Adds DSH-COM/DSH-AUD/DSH-CH/DSH-WD/DSH-G16 cases and DFX001–DFX016; no test fixtures or reports created.
- No real data, recipient, external channel, share link, release, withdrawal, schema, code, dependency, test, fixture, workflow, source, branch, PR, database, merge or deployment changed.
- **Next:** Batch 577 — D-01 G1-A external disclosure risk scoring, recipient trust and release tier calibration.


## Batch 577 — D-01 External Disclosure Risk Scoring, Recipient Trust and Release Tier Calibration

- **Document:** [582 — D-01 G1-A External Disclosure Risk Scoring, Recipient Trust and Release Tier Calibration](582-d01-g1a-external-disclosure-risk-scoring-recipient-trust-release-tier-calibration-batch577.md).
- Defines RT0–RT4 recipient trust and R0–R6 disclosure tiers; recipient authentication alone is not sufficient for external sharing.
- Defines disclosure risk dimensions (sensitivity, identifiability, linkability, rarity, recipient capability, purpose, retention, onward sharing, withdrawal and security posture) without unapproved numeric weights.
- Establishes hard denial conditions, R4/R5/R6 rules, recipient terms, residual-risk acceptance boundaries and G16 decision algorithm.
- Owner risk acceptance cannot waive D0/D1 secret/application-row prohibitions or unresolved authority/privacy hard stops.
- Adds RSK001–RSK020 and recipient/risk acceptance tests; no recipient, release, report, share link or risk acceptance created.
- No real data/provider access, schema, code, dependency, test, fixture, workflow, source, branch, PR, database, merge or deployment changed.
- **Next:** Batch 578 — D-01 G1-A G16 disclosure gate dependency graph, risk acceptance state machine and release revocation semantics.


## Batch 578 — D-01 G16 Disclosure Gate Dependencies, Risk Acceptance and Release Revocation

- **Document:** [583 — D-01 G1-A G16 Disclosure Gate Dependency Graph, Risk Acceptance State Machine and Release Revocation Semantics](583-d01-g1a-g16-disclosure-gate-dependency-risk-acceptance-release-revocation-batch578.md).
- Defines G16 as a separate release gate, not provider acquisition or mutation; separates it from G2 evidence scope and G12/G13/G14 action authorization.
- Defines base/conditional G0–G15 prerequisites, non-circular gate algorithm, G16 states and risk acceptance states.
- Defines release lifecycle, expiry/revocation triggers, recipient-copy deletion limits and propagation when source claims become stale/conflicted/refuted after release.
- Adds G16-001–G16-016 and gate-cycle/release lifecycle acceptance tests; G16 remains a proposal pending design freeze.
- No release, report, recipient, link, approval or risk acceptance created; no provider data, credentials, personal data, schema, gate engine, code, dependency, test, fixture, workflow, source, branch, PR, database, merge or deployment changed.
- **Next:** Batch 579 — D-01 G1-A G16 gate coverage audit, cross-gate dependency cycle detection and release lifecycle consistency review.


## Batch 579 — D-01 G16 Gate Coverage and Cross-Gate Consistency Audit

- **Document:** [584 — D-01 G1-A G16 Gate Coverage Audit, Cross-Gate Dependency Cycle Detection and Release Lifecycle Consistency Review](584-d01-g1a-g16-gate-coverage-crossgate-cycle-release-lifecycle-consistency-audit-batch579.md).
- Audits G16 against G0–G15, 54 current claims and ControlArtifact/EvidenceRecord contracts; identifies missing finite DISC claim family and RISK_ACCEPTANCE artifact.
- Defines proposed DISC-001–DISC-005 for privacy review, owner release approval, share event, withdrawal/copy status and residual risk acceptance; adoption would change claim count 54→59 and gate count 16→17.
- Defines non-circular dependency order: G9 freezes canonical package, G11 reviews it, then projection/review/release approval/G16, then share/withdrawal receipts.
- Corrects Batch 578: G16 APPROVED is distinct from RELEASED; gate decision and release lifecycle states are separate; action gates G12–G15 are conditional only when the projection makes action-related claims.
- Prevents self-referential digest by keeping disclosure/release artifacts separate and append-only; distinguishes platform access revocation from recipient-copy deletion.
- No claim registry, gate engine, schema, report, release, recipient, share link or risk acceptance created; no provider/data access, code, dependency, test, fixture, workflow, source, branch, PR, database, merge or deployment changed.
- **Next:** Batch 580 — D-01 G1-A DISC claim registry and disclosure ControlArtifact field-level contract.


## Batch 580 — D-01 DISC Claim Registry and Disclosure ControlArtifact Field-Level Contract

- **Document:** [585 — D-01 G1-A DISC Claim Registry and Disclosure ControlArtifact Field-Level Contract](585-d01-g1a-disc-claim-registry-disclosure-controlartifact-field-contract-batch580.md).
- Defines proposed DISC-001–DISC-005 and field-level contracts for DISCLOSURE_REVIEW, EXTERNAL_RELEASE_APPROVAL, SHARE_RECEIPT, WITHDRAWAL_RECEIPT and RISK_ACCEPTANCE.
- Separates factual evidence classes E0–E6 from control/authority artifacts; E6 reviewer acceptance does not substitute for owner release authorization.
- Separates shared/delivered/accessed/downloaded channel events; platform revocation and recipient-copy status are separate, with no universal deletion claim.
- Defines freshness, contradiction, digest binding, append-only lifecycle events, G16 dependencies and DCL001–DCL016 findings.
- Adoption would increase claim count 54→59; claims/artifacts remain proposals pending owner approval.
- No registry/schema/ControlArtifact implementation/gate engine/release workflow, report, recipient, link, approval, risk acceptance or withdrawal created; no real data/provider access, code, dependency, test, fixture, workflow, source, branch, PR, database, merge or deployment changed.
- **Next:** Batch 581 — D-01 G1-A DISC claim entailment, freshness, contradiction and evidence-class conformance matrix.


## Batch 581 — D-01 DISC Claim Entailment, Freshness, Contradiction and Evidence-Class Matrix

- **Document:** [586 — D-01 G1-A DISC Claim Entailment, Freshness, Contradiction and Evidence-Class Conformance Matrix](586-d01-g1a-disc-claim-entailment-freshness-contradiction-evidence-class-matrix-batch581.md).
- Defines exact propositions, minimum evidence, freshness and contradictions for DISC-001–005.
- Separates E0–E6 factual evidence from CONTROL_AUTHORITY, CHANNEL_EVENT and RECIPIENT_ATTESTATION roles; E6 cannot substitute for owner release authority.
- Separates SHARED/DELIVERED/ACCESSED/DOWNLOADED, and platform revocation from recipient-copy deletion; recipient attestation is not universal erasure.
- Defines claim status, contradiction adjudication, G16 closure rules and ENL001–ENL016.
- No claim registry, schema, verifier, gate engine, release, recipient or risk acceptance created; no data/provider access, code, dependency, test, fixture, workflow, source, branch, PR, database, merge or deployment changed.
- **Next:** Batch 582 — D-01 G1-A DISC claim freshness policy, trusted time, expiry and revocation race conditions.


## Batch 582 — D-01 DISC Freshness, Trusted Time, Expiry and Revocation Races

- **Document:** [587 — D-01 G1-A DISC Claim Freshness Policy, Trusted Time, Expiry and Revocation Race Conditions](587-d01-g1a-disc-claim-freshness-trusted-time-expiry-revocation-race-conditions-batch582.md).
- Defines time semantics for issue/not-before/expiry/authentication/provider-event/observation/receipt/effective timestamps; separates wall-clock UTC from monotonic local durations.
- Defines trusted time health receipt, clock uncertainty/rollback behavior and policy-owned freshness windows without inventing numeric values.
- Defines one-time release permit, pre-share revalidation, nonce/idempotency separation, delayed revocation and race scenarios.
- Overlapping time uncertainty or unknown share outcome fails closed; unknown release is reconciled and never blindly retried.
- Adds TIME001–TIME016 and time/race acceptance tests; no clock service, release permit or approval created.
- No provider access, report/share channel, recipient, credential, personal data, secret, env value, DB row, log, schema, code, dependency, test, fixture, workflow, source, branch, PR, database, merge or deployment changed.
- **Next:** Batch 583 — D-01 G1-A trusted time threat model, clock failure injection and event-ordering conformance matrix.


## Batch 583 — D-01 Trusted Time Threat Model, Clock Failure Injection and Event Ordering

- **Document:** [588 — D-01 G1-A Trusted Time Threat Model, Clock Failure Injection and Event-Ordering Conformance Matrix](588-d01-g1a-trusted-time-threat-model-clock-failure-injection-event-ordering-batch583.md).
- Defines 20 clock/time threats covering NTP spoofing/manipulation, rollback/jump, source outage, provider skew, delayed/replayed events, timestamp truncation, timezone/leap-second ambiguity, monotonic resets and clock uncertainty.
- Defines trusted clock health receipt and event-ordering hierarchy; interval overlap produces EVENT_ORDER_UNKNOWN.
- Adds 24 clock failure-injection scenarios and state-machine acceptance rules; delayed revocation effective before share triggers incident, unknown outcome never blindly retries.
- References RFC 3339, RFC 5905, RFC 8633 and RFC 8915.
- No clock source/service configured/manipulated; no provider event, release, approval, report, recipient, schema, code, dependency, test, fixture, workflow, source, branch, PR, database, merge or deployment changed.
- **Next:** Batch 584 — D-01 G1-A release channel capability matrix, recipient authentication and revocation guarantees.


## Batch 584 — D-01 Release Channel Capability, Recipient Authentication and Revocation Guarantees

- **Document:** [589 — D-01 G1-A Release Channel Capability Matrix, Recipient Authentication and Revocation Guarantees](589-d01-g1a-release-channel-capability-recipient-authentication-revocation-guarantees-batch584.md).
- Defines CH-A–CH-K channel capabilities: recipient binding/authentication/authorization, expiry, access logs, download controls, revocation, idempotency, event ordering, copy limits and retention/deletion.
- Defines channel classes (controlled portal, enterprise storage, authenticated API, encrypted transfer, email/chat, bearer link, public site) and R4/R5/R6 eligibility.
- Requires named recipient authentication, exact projection ACL, expiry, access logs, revocation and reconciliation for R5; public release treated as irreversible R6.
- Defines channel profile receipt, selection algorithm, CHN001–CHN018 and conformance tests; no channel selected or integrated.
- No recipient, report, share link, credential, provider account, personal data, secret, env value, DB row, log, schema, adapter, code, dependency, test, fixture, workflow, source, branch, PR, database, merge or deployment changed.
- **Next:** Batch 585 — D-01 G1-A release channel threat model, access-control failure injection and recipient isolation test matrix.


## Batch 585 — D-01 Release Channel Threat Model, Access-Control Failure Injection and Recipient Isolation

- **Document:** [590 — D-01 G1-A Release Channel Threat Model, Access-Control Failure Injection and Recipient Isolation Test Matrix](590-d01-g1a-release-channel-threat-model-access-control-failure-recipient-isolation-batch585.md).
- Defines 24 channel threats across bearer-link leakage, recipient impersonation, cross-recipient access, inherited ACLs, expiry/revocation, caches, downloads/forwarding, event forgery/replay, audit gaps and retention.
- Defines synthetic offline failure-injection cases CH-FI-001–040 and recipient-isolation model across listed/unlisted/revoked/expired recipients.
- Specifies channel rejection by R4/R5/R6, revocation propagation and access-log completeness; unknown access is NOT_VISIBLE, not proof of no access.
- Requires R5 channels to meet recipient binding/authentication, exact ACL, expiry, logs, revocation, idempotency/event ordering and copy/retention limits.
- No channel/account/recipient inspected or used; no report, link, credential, schema, code, dependency, test, fixture, workflow, source, branch, PR, database, merge or deployment changed.
- **Next:** Batch 586 — D-01 G1-A channel profile evidence, provider capability verification and R4/R5/R6 release decision matrix.
