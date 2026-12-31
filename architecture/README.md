# MindLoom Universal Teaching Intelligence Architecture

This directory is the canonical, version-controlled architecture workspace for MindLoom.

## Purpose

Define, review, and finalize the architecture in small, evidence-backed batches. The directory is intentionally separate from implementation code. Architecture documents describe target contracts and decisions; they must never be presented as proof that code exists or works.

## Current status

- Architecture name: **MindLoom Universal Teaching Intelligence Architecture**.
- Baseline: the six-component architecture and four cross-cutting responsibilities in [00-architecture-plan.md](00-architecture-plan.md).
- Current document stage: **Batch 1 contract DRAFT; Batches 2–585 IN_RESEARCH / DRAFT**.
- Batch 1 was explicitly authorized by the owner to proceed; formal contract acceptance remains pending.
- Latest research focus: 25 Subject Engines, 108 subject-scoped contract identities (50 inherited + 58 custom) plus three global tools; PR0 static-source inventory and evidence graph; and D-01 G1 fail-closed lesson graph handling, test fixtures, retry/failure semantics, threadpool isolation and API boundary evidence.
- Historical application `main` HEAD at Batches 316/323: `58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443`; this baseline is superseded for current audits. Current `main` HEAD reverified at Batch 375: `9fc8cbb210a758fcd88481487e007f64ad81f6ac`; root tree `a14be715cb0614d1564bf00812a373df8ab0809e`; 36 commits ahead, 11 changed paths. Current tree has 227 entries / 209 blobs / 18 directories and 65 test modules. Ten top-level test functions in two modules are not collected by the current unittest-only workflow.
- Historical GitHub Actions push run `51945077672` for the 58b2f5a commit succeeded: 655 Python unit tests, 2 browser playback tests, Next.js production build and disposable PostgreSQL migration validation passed; topic-benchmark was skipped. This is not validation of current main 9fc8cbb. The Python job installed optional science-core packages, so the future PR0 static job should use a narrower pinned environment.
- Existing `scripts/audit_engine_dependencies.py` is runtime-backed: it imports capability_catalog, GlobalCore and library_readiness, modifies `sys.path`, constructs runtime registries and silently skips some parse/read errors. It is not suitable as a pure static parser.
- PR0 proposal is a new static-only AST parser with pinned source hashes, explicit unresolved findings, strict byte/resource bounds, deterministic report and no application imports. Batches 316–317 directly fetched `.github/workflows/mindloom-tests.yml` and `.github/workflows/engine-dependency-audit.yml`; the complete workflow path set still awaits full Git-tree enumeration.
- All 58 capabilities have test references, but no complete A1 independent-oracle or A2 authoritative/human-review receipt has been established; resource budgets remain unmeasured.
- No complete API → QuestionRouter → TaskPlanner → ExecutionOrchestrator → EngineOutputValidator → lesson → frontend end-to-end path has been established.
- Owner decisions D-01–D-14 remain **PENDING**. Architecture is **not frozen**; PR0 implementation is **not authorized**.
- Documentation work is on `docs/mindloom-architecture-plan`. The 21 research documents for Batches 241–261 were individually fetched and verified. The branch ref advances with each documentation commit; the previously recorded SHA `11979d57d13b0f7141d92c7828ecef208b99c1bc` is a historical snapshot, not the current branch head.
- Research batches remain documentation-only. No application source, tests, dependencies, CI workflow, database migration, merge or deployment were changed in Batches 241–323.
- Canonical owner decisions remain in [238-owner-architecture-approval-record-and-decision-revision-protocol-batch233.md](238-owner-architecture-approval-record-and-decision-revision-protocol-batch233.md); latest scope/approval boundary is in [266-final-architecture-decision-pack-and-approval-boundary-batch261.md](266-final-architecture-decision-pack-and-approval-boundary-batch261.md).
- Next: **Batch 586 — D-01 G1-A channel profile evidence, provider capability verification and R4/R5/R6 release decision matrix**.

## Reading order

1. [00 — Architecture Plan](00-architecture-plan.md) — scope, principles, canonical structure, work sequence, evidence gates, and document roadmap.
2. [01 — Architecture Contracts](01-architecture-contracts.md) — deep component ownership, trust boundaries, request/result envelopes, permissions, state ownership, failure/recovery, and repository gaps.
3. [02 — Global Core Execution Architecture](02-global-core-execution-architecture.md) — current lifecycle evidence, target stages from routing to teaching delivery, authorization, runtime, verification, recovery and lesson release.
4. [03 — Policy, Runtime & Claim Release Review](03-policy-runtime-claim-release-review.md) — focused deep review of authorization, resource isolation, claim-level verification, service-role call sites, assessment concurrency and voice-job access boundaries.
5. [04 — Runtime Execution Contract](04-runtime-execution-contract.md) — typed execution context, authorization receipt, resource budget, cancellation, idempotency, execution result, admission and isolation contract.
6. [05 — Claim Verification & Lesson Release Contract](05-claim-verification-and-lesson-release-contract.md) — final-artifact claim extraction, evidence/provenance, independent oracle policy, 25-Subject verification strategy, conflict handling, risk tiers and deterministic lesson release.
7. [06 — Subject Engine Integration Architecture](06-subject-engine-integration.md) — canonical 25-engine inventory, namespaced capability contracts, manifests, lifecycle states, lazy dependencies, shared tools and cross-subject composition.
8. [07 — Capability Runtime Architecture](07-capability-runtime-architecture.md) — dependency graph, execution classes, resource budgets, concurrency, admission, process isolation, durable jobs, cache invalidation and recovery.
9. [08 — Capability Dependency & Readiness Matrix](08-capability-dependency-and-readiness-matrix.md) — 58 domain capability IDs, actual dependency edges, optional package inventory, test evidence and readiness gaps.
10. [09 — Capability Correctness, Dependency & Resource Evidence Matrix](09-capability-correctness-dependency-resource-evidence.md) — 58 capability test references, independent oracle plan, input-complexity evidence, dependency readiness, resource measurement gaps and Runtime Admission sequence.
11. [10 — Direct Capability Handler Contracts](10-direct-capability-handler-contracts.md) — source-level input/output contracts for 27 direct capabilities, handler validation gaps, parser/native-library risks, aggregate complexity and oracle requirements.
12. [11 — Shared-Helper Capability Contracts](11-shared-helper-capability-contracts.md) — handler-level contracts for all 31 shared capabilities, nested input bounds, aggregate complexity, crosstab matrix amplification, and independent oracle requirements.
13. [12 — Subsystem Import, Call-Site & Runtime Audit](12-subsystem-import-callsite-runtime-audit.md) — document/OCR, RAG, rendering, accessibility, voice/audio and deployment-path evidence, including capability-health/registry mismatch.
14. [13 — 58-Capability Oracle Tracker & Benchmark Protocol](13-oracle-tracker-and-benchmark-protocol.md) — one row per capability with independent oracle strategy, explicit status, benchmark profiles, measurement schema and admission gates.
15. [14 — Test Reference & Oracle Gap Audit](14-test-reference-and-oracle-gap-audit.md) — exact test function references, smoke-vs-correctness classification, fixture quality and highest-priority oracle/test gaps.
16. [15 — CI, Test Environment & Benchmark Checkpoint Audit](15-ci-test-environment-and-benchmark-checkpoint-audit.md) — workflow triggers, dependency parity, mocked browser coverage, live benchmark semantics and stale checkpoint reuse risks.
17. [16 — Capability Evidence Dashboard & Release Gates](16-capability-evidence-dashboard-and-release-gates.md) — canonical evidence dimensions, immutable run records, freshness rules, computed eligibility and release-state transitions.
18. [17 — Architecture Contradiction Register](17-architecture-contradiction-register.md) — reconciles component ownership, counts, status, optional groups, test evidence, deployment claims and remaining source/runtime gaps.
19. [18 — Architecture Owner Decision Brief](18-owner-decision-brief.md) — compares safe options for health registry, optional ingestion/OCR, voice isolation, durable storage, parser boundaries, legacy rendering, CI parity and deployment topology.
20. [19 — API Lesson Execution & Capability Reachability](19-api-lesson-execution-and-capability-reachability.md) — traces the actual learner-facing API path and reconciles the 58 declared capabilities against router and output-validator contracts.
21. [20 — Route & Output-Validation Contract Matrix](20-route-and-output-validation-matrix.md) — maps all 58 capabilities to input keys, QuestionRouter routeability, validator allowlist, validation strength and test references.
22. [21 — Final Lesson Claim & Release Path Audit](21-lesson-claim-and-release-path-audit.md) — follows needs_review, source support and engine evidence through prompt generation, API response, frontend display and persisted lesson.
23. [22 — Linear Kinematics Vertical Slice Plan](22-linear-kinematics-vertical-slice-plan.md) — proposes one deterministic, low-dependency capability end-to-end, with Decimal oracle, runtime admission, lesson release and UI/persistence evidence.
24. [23 — Linear Kinematics File Impact & Rollback Review](23-linear-kinematics-file-impact-and-rollback-review.md) — maps exact source/test/database files, shared-code blast radius, persistence options and rollback boundary.
25. [24 — Canonical Capability Contract Metadata Design](24-canonical-capability-contract-metadata-design.md) — proposes CapabilitySpec as the single source for typed input/output, route, verification and resource metadata.
26. [25 — CapabilitySpec Compatibility Audit](25-capabilityspec-compatibility-audit.md) — audits all 25 engine ownership patterns, 108 Subject Engine declarations, constructor compatibility and manifest consumers.
27. [26 — Pydantic Contract Reuse Decision](26-pydantic-contract-reuse-decision.md) — assesses using the existing Pydantic v2 dependency for canonical input/output schemas without another validation package.
28. [27 — Linear Kinematics Pydantic Contract](27-linear-kinematics-pydantic-contract.md) — specifies strict numeric input/output models, JSON Schema projection, SI units, zero-time semantics and validation tests.
29. [28 — Linear Kinematics Oracle & Tolerance Policy](28-linear-kinematics-oracle-tolerance-policy.md) — defines exact Fraction/Decimal reference arithmetic, operation-count error bounds, metamorphic tests and underflow/overflow boundaries.
30. [29 — QuestionRouter Unit & Grounding Audit](29-question-router-unit-grounding-audit.md) — audits numeric presence checks, field/unit association, semantic zero/sign rules and false global-tool prompt claims.
31. [30 — QuantityEvidence & Unit Normalization](30-quantity-evidence-and-unit-normalization.md) — defines quantity source spans, dimension checks, exact unit conversion, semantic aliases and route-evaluation metrics.
32. [31 — Quantity Grounding Evaluation Corpus](31-quantity-grounding-evaluation-corpus.md) — specifies a 200-case English/Bangla gold corpus, annotation protocol, hard negatives, metrics and safety gates.
33. [32 — Kinematics Unit & Semantic Rule Catalogue](32-kinematics-unit-and-semantic-rule-catalogue.md) — proposes exact rational conversions and narrow semantic rules for from-rest, constant velocity and deceleration.
34. [33 — Linear Kinematics Runtime Validation Gap Audit](33-linear-kinematics-runtime-validation-gap-audit.md) — reconciles the actual handler, validator, orchestrator and tests; identifies same-formula recomputation and output-validation bypass.
35. [34 — QuantityEvidence JSON & Unicode Contract](34-quantity-evidence-json-and-unicode-contract.md) — defines machine-readable evidence receipts, corpus row shape, source-span semantics, Unicode normalization and alias-collision rules.
36. [35 — Kinematics Learner-Visible Release Envelope](35-kinematics-learner-release-envelope.md) — defines server-owned release status, canonical result object, numeric claim binding and UI disclosure.
37. [36 — Lesson API Payload Budgets & Evidence Retention](36-lesson-api-payload-and-retention-audit.md) — audits request/response byte limits, AI output bounds, JSONB storage ceiling and evidence retention.
38. [37 — Lesson Persistence Failure & Idempotency](37-lesson-persistence-failure-and-idempotency.md) — audits Supabase write sequencing, retry duplicates, activity telemetry failure and response minimization.
39. [38 — Linear Kinematics Canonical Schema & Release Envelope](38-linear-kinematics-canonical-schema-and-release-envelope.md) — consolidates QuantityEvidence, Pydantic input/output, OracleEvidence, release envelope and stable error taxonomy.
40. [39 — Linear Kinematics Contract Consistency & Threat Review](39-linear-kinematics-contract-consistency-and-threat-review.md) — reconciles QuantityEvidence names, release enums, router trust boundaries, output amplification, replay/idempotency and stale evidence.
41. [40 — Linear Kinematics Canonical Contract Baseline](40-linear-kinematics-canonical-contract-baseline.md) — consolidates field names, schema ownership, verification tuple, release enums, error codes and safe interim policy.
42. [41 — Linear Kinematics Adversarial Acceptance Matrix](41-linear-kinematics-adversarial-acceptance-matrix.md) — defines 44 adversarial scenarios, numerical/metamorphic properties, state-transition challenges and zero-false-accept gates.
43. [42 — Linear Kinematics Owner Approval Brief](42-linear-kinematics-owner-approval-brief.md) — lists owner decisions, engineering invariants, scoped implementation slices, tests, rollback and separate implementation/merge/deploy approvals.
44. [43 — Linear Kinematics Learner-Visible Release Audit](43-linear-kinematics-learner-visible-release-audit.md) — re-verifies API, AIEngine, frontend and persistence paths; identifies route override and missing learner-visible evidence.
45. [44 — Linear Kinematics End-to-End Release State Machine](44-linear-kinematics-end-to-end-release-state-machine.md) — defines ten ordered gates, monotonic states, failure outcomes and verified/provisional/AI-only release classes.
46. [45 — Linear Kinematics Release Traceability & Test Impact](45-linear-kinematics-release-traceability-and-test-impact.md) — maps each release gate to source, tests, persistence impact, blast radius and rollback slices.
47. [46 — Linear Kinematics Domain Decision Register](46-linear-kinematics-domain-decision-register.md) — separates owner/domain decisions, engineering invariants and evidence-gated numeric parameters.
48. [47 — Release, Payload & Persistence Integration Audit](47-release-payload-and-persistence-integration-audit.md) — reconciles release states, API body limits, lesson output bounds, JSONB cap, save failures, idempotency and response minimization.
49. [48 — FastAPI Request Body Limit Compatibility](48-fastapi-request-body-limit-compatibility.md) — verifies native max_body_size availability, minimum FastAPI version and route-specific body-limit requirements.
50. [49 — Linear Kinematics Final Readiness & Branch Hygiene](49-linear-kinematics-final-readiness-and-branch-hygiene.md) — consolidates blockers, owner decisions, implementation gates, branch divergence and separate merge/deploy approvals.
51. [50 — Numerical Domain, Magnitude & Precision Policy Research](50-linear-kinematics-numerical-domain-and-precision-policy-research.md) — researches D01's separate lexical/resource, numeric-representation, physical-domain and result-quality limits; numeric endpoints remain unapproved.
52. [51 — Bangladesh Physics Curriculum & Kinematics Numeric-Envelope Research](51-bangladesh-physics-curriculum-and-kinematics-numeric-envelope.md) — reconciles 2026 SSC/HSC curriculum differences and extracts observed Class 9–10/HSC motion-example magnitudes; no limits approved.
53. [52 — Bangladesh 2027 SSC Curriculum Version & Textbook Drift Audit](52-bangladesh-2027-ssc-curriculum-version-and-textbook-drift-audit.md) — confirms the official 2027 full-syllabus assessment and records an unresolved 2026–2027 textbook chapter-count discrepancy.
54. [53 — Kinematics Capability/Model Boundary & Source-Tagged Corpus Mapping](53-kinematics-capability-model-boundary-and-corpus-mapping.md) — defines the current 1D constant-acceleration boundary and separates free fall, piecewise, projectile, circular, variable-acceleration and graph models.
55. [54 — Kinematics Interval, Reversal, Piecewise & Average-Speed Semantics](54-kinematics-interval-reversal-piecewise-and-average-speed-semantics.md) — formalizes zero-time, sign reversal, path distance, average speed and piecewise continuity.
56. [55 — Linear Kinematics Operation-Specific Error Bounds & Source Audit](55-linear-kinematics-operation-specific-error-bounds-and-source-audit.md) — derives gamma-based error bounds from current source order and documents a confirmed subnormal intermediate-underflow failure mode.
57. [56 — Scaled Arithmetic, Fraction, Decimal & FMA Strategy Research](56-scaled-arithmetic-fraction-decimal-and-fma-strategy-research.md) — compares scaled float, FMA, Decimal and exact Fraction, including a local non-production microbenchmark.
58. [57 — Python Runtime & Render FMA Compatibility Audit](57-python-runtime-and-render-fma-compatibility-audit.md) — confirms repository target Python 3.12/Render free plan and documents why FMA is unavailable; live Render service was not visible.
59. [58 — Scaled Product-Sum Error Analysis & Python 3.12 Options](58-scaled-product-sum-error-analysis-and-python312-options.md) — formalizes a scaled signed-product-sum candidate and its error proof requirements without relying on FMA.
60. [59 — Question Numeric-Token & Unit-Evidence Pipeline Audit](59-question-numeric-token-unit-evidence-pipeline-audit.md) — audits the API→LLM→router→engine numeric path and proposes token-ID mapping with deterministic unit validation.
61. [60 — Bangla/English Numeric Grammar & Kinematics Unit Registry Research](60-bangla-english-numeric-grammar-and-kinematics-unit-registry.md) — defines CLDR-backed Bangla grouping, Unicode digit/sign rules, scientific notation and candidate exact-rational kinematics unit conversions.
62. [61 — Bangladesh Textbook Unit Vocabulary & Conversion Discrepancy Audit](61-bangladesh-textbook-unit-vocabulary-and-conversion-discrepancy-audit.md) — reconciles NCTB/BOU unit notation, finds a mile-conversion inconsistency and corrects the 2026–2027 chapter-novelty assumption.
63. [62 — Bangladesh Source-Tagged Kinematics Example Corpus](62-bangladesh-source-tagged-kinematics-example-corpus.md) — maps NCTB/BOU examples to 1D, free-fall, piecewise, projectile, circular and graph models, with source-quality flags.
64. [63 — Exact Precision, Rounding & Measurement-Uncertainty Contract](63-exact-precision-rounding-and-measurement-uncertainty-contract.md) — separates exact values, numerical error, measured uncertainty, model approximation and display rounding.
65. [64 — Exact Interval Propagation & Reversal Classification](64-exact-interval-propagation-and-reversal-classification.md) — derives corner and interior-stationary-point bounds for 1D velocity/displacement and interval-aware reversal states.
66. [65 — Branch-Aware Path-Distance Interval Bounds](65-branch-aware-path-distance-interval-bounds.md) — derives exact nominal path distance and convex interval bounds, including non-corner minima involving √2.
67. [66 — Path-Distance Edge-Minimum Proof & Degenerate Cases](66-path-distance-edge-minimum-proof-and-degenerate-cases.md) — completes the analytic proof for independent rectangular inputs, including zero and degenerate intervals.
68. [67 — Correlation Semantics & Conservative Interval Envelopes](67-correlation-semantics-and-conservative-interval-envelopes.md) — clarifies that rectangular bounds safely enclose correlated subsets but may be conservative; distinguishes bounded intervals from covariance propagation.
69. [68 — Zero, Signed Zero, Time-Zero & Endpoint-Turn Semantics](68-zero-signed-zero-time-and-endpoint-turn-semantics.md) — distinguishes exact zero, explicit −0, underflow-to-zero, zero duration, starts-from-rest and endpoint turns.
70. [69 — Zero-State, Canonical Release & Numeric Admission Integration](69-zero-state-canonical-release-and-numeric-admission-integration.md) — maps zero/underflow semantics to QuantityEvidence, v1 API fields, release states and numeric admission gates.
71. Future documents will be added one at a time; no batch is marked approved without review.

## Document status vocabulary

- **PLANNED** — listed in the roadmap; not yet authored or validated.
- **IN_RESEARCH** — evidence gathering and weakness analysis are active.
- **DRAFT** — written but not reconciled or approved.
- **REVIEWED** — checked against repository evidence and relevant external references.
- **APPROVED** — accepted as the current architecture contract.
- **IMPLEMENTED** — code exists; this label requires exact repository evidence.
- **VERIFIED** — required tests/oracles/reviews passed for the stated scope.
- **SUPERSEDED** — replaced by a later decision with a recorded rationale.

A document may carry more than one status for different claims, but never collapse design, implementation, and verification into one status.

## Change discipline

- Work on one architecture batch at a time.
- Research and inspect existing code/docs before proposing changes.
- Record assumptions, unresolved questions, trade-offs, failure modes, and evidence.
- Do not create placeholder documents merely to fill the roadmap.
- Do not duplicate an existing contract: reconcile it, link it, or record why it must be replaced.
- Do not change application code as part of a documentation-only batch.
- No merge to `main`, production deployment, schema migration, or destructive change without explicit approval.


### Batch 7 — Direct Capability Handler Contracts

- **Status:** IN_RESEARCH / DRAFT; owner review and formal acceptance pending.
- **Document:** `architecture/10-direct-capability-handler-contracts.md`.
- **Repository inspection:** direct engine modules, `CapabilitySpec`, `DemandDrivenSubjectEngine.execute()`, Python static analysis, Chemistry RDKit/ChemPy/Cantera adapters, Statistics SciPy paths, and external Python/RDKit/Cantera/OWASP references.
- **Scope:** 27 directly declared capability handlers; exact declared required keys, observed validation behavior, successful output fields, source-level complexity and oracle requirements.
- **Key findings:** required-field validation is presence-only; Python AST node cap is post-parse; English accepts request-selected spaCy model loading; Chemistry adapters have native/iterative solver resource risks; Statistics group workloads need aggregate caps; DNA and list/array handlers can amplify output; Ohm's law has a conditional-field/descriptor mismatch.
- **Application code/dependencies/database/tests:** unchanged; no tests or benchmarks run.
- **Merge/deployment:** not performed.
- **Open evidence:** target-image dependency probes, independent oracle implementation/runs, measured resource benchmarks and formal review.
- **Production status:** all 27 remain uncertified; no resource profiles measured.

### Batch 8 — Shared-Helper Capability Contracts & Complexity Audit

- **Status:** IN_RESEARCH / DRAFT.
- **Document:** [11 — Shared-Helper Capability Contracts](11-shared-helper-capability-contracts.md).
- **Completed scope:** all 31 shared helper functions, their canonical registrations, per-handler bounds and output complexity.
- **Critical finding:** crosstab can allocate a dense 100-million-cell theoretical result from 10,000 records; Cronbach alpha permits two million matrix cells; D'Hondt can perform about one million comparisons.
- **Open evidence:** independent oracles, target resource benchmarks and admission enforcement.

### Batch 9 — Non-Capability Subsystem Path Audit

- **Status:** IN_RESEARCH / DRAFT.
- **Document:** [12 — Subsystem Import, Call-Site & Runtime Audit](12-subsystem-import-callsite-runtime-audit.md).
- **Completed scope:** document/OCR, RAG, graph/diagram, HTML/SVG, accessibility, voice/audio and Render blueprint source paths.
- **Critical finding:** GlobalCore health labels are not registry-derived; OCR is callback-only; voice timeout does not hard-kill its inner thread; no dedicated worker or persistent disk is declared in Render blueprint.
- **Open evidence:** target deployment probes, complete repository-wide import proof and actual worker/provider integration.

### Batch 10 — Oracle Tracker & Benchmark Protocol

- **Status:** IN_RESEARCH / DRAFT.
- **Document:** [13 — 58-Capability Oracle Tracker & Benchmark Protocol](13-oracle-tracker-and-benchmark-protocol.md).
- **Completed scope:** one oracle strategy row per capability and reproducible benchmark profiles/data schema.
- **Open evidence:** implement/run independent oracles and collect target-runtime measurements.

### Batch 11 — Test Reference & Oracle Gap Audit

- **Status:** IN_RESEARCH / DRAFT.
- **Document:** [14 — Test Reference & Oracle Gap Audit](14-test-reference-and-oracle-gap-audit.md).
- **Completed scope:** exact test function references and smoke/expected-value/metamorphic/mock classification.
- **Critical finding:** the 55-case matrix is smoke coverage, not numerical correctness; Geography numeric oracles, Chemistry tests, parser stress and voice cancellation tests remain gaps.

### Batch 12 — CI & Benchmark Checkpoint Audit

- **Status:** IN_RESEARCH / DRAFT.
- **Document:** [15 — CI, Test Environment & Benchmark Checkpoint Audit](15-ci-test-environment-and-benchmark-checkpoint-audit.md).
- **Completed scope:** workflow triggers, environment parity, mocked browser coverage, live topic benchmark semantics and checkpoint reuse.
- **Critical finding:** topic benchmark does not execute Subject Engine capabilities; checkpoint identity omits source/model/prompt/schema/evaluator versions.

### Batch 13 — Evidence Dashboard & Release Gates

- **Status:** IN_RESEARCH / DRAFT.
- **Document:** [16 — Capability Evidence Dashboard & Release Gates](16-capability-evidence-dashboard-and-release-gates.md).
- **Completed scope:** 19 evidence gates, immutable evidence records, freshness/invalidation and release state machine.
- **Open evidence:** owner review and future implementation authorization.

### Batch 14 — Architecture Contradiction Register & Cross-Document Reconciliation

- **Status:** IN_RESEARCH / DRAFT; owner review pending.
- **Document:** [17 — Architecture Contradiction Register](17-architecture-contradiction-register.md).
- **Completed scope:** reconciled subject/capability counts, optional dependency group count, test evidence semantics, master plan version/history, README batch status and runtime-health terminology.
- **Resolved documentation defects:** optional group count corrected to 20; master plan version/status and duplicate change-log structure normalized; Batch 7 summary updated.
- **Open owner/runtime decisions:** health registry derivation, document/OCR path, voice worker/cancellation, persistent RAG storage, parser isolation and Vercel/Render topology.
- **Implementation:** none; documentation-only consistency pass.

### Batch 15 — Architecture Owner Decision Brief

- **Status:** IN_RESEARCH / DRAFT; no decision approved.
- **Document:** [18 — Architecture Owner Decision Brief](18-owner-decision-brief.md).
- **Completed scope:** options, trade-offs, dependencies and recommended directions for health registry, simple optional ingestion, voice execution, durable knowledge storage, parser/native isolation, legacy rendering, CI parity, deployment topology and claim verification.
- **Recommended principle:** avoid new registries, vector infrastructure or worker fleets until source ownership and measured resource needs justify them.
- **Owner decisions:** D01–D10 remain NEEDS_OWNER_CONFIRMATION.
- **Implementation/deployment:** not authorized or performed.

### Batch 16 — API Lesson Execution Call Graph & Capability Reachability Audit

- **Status:** IN_RESEARCH / DRAFT; owner review pending.
- **Document:** [19 — API Lesson Execution & Capability Reachability](19-api-lesson-execution-and-capability-reachability.md).
- **Completed scope:** traced /api/lesson through QuestionRouter, TaskPlanner, CapabilityCatalog, ExecutionOrchestrator, EngineRegistry/GlobalCore, EngineOutputValidator and AIEngine.
- **Critical finding:** of 58 domain capability IDs, only 16 are both routeable and output-allowlisted; six are routeable but validator-blocked, five direct capabilities are not routeable, and all 31 shared helpers are absent from QuestionRouter contracts. 22 knowledge_search contracts are also missing from the output-validator allowlist.
- **Runtime gap:** ExecutionOrchestrator binds plans and validates outputs but does not enforce the full document 04 Runtime Admission contract.
- **Tests:** no full ExecutionOrchestrator integration test file found in the inspected tests tree; the 55-case matrix calls GlobalCore directly.
- **Implementation:** no code or tests changed.

### Batch 17 — Canonical Route & Output-Validation Contract Matrix

- **Status:** IN_RESEARCH / DRAFT; owner review pending.
- **Document:** [20 — Route & Output-Validation Contract Matrix](20-route-and-output-validation-matrix.md).
- **Completed scope:** all 58 domain capabilities and 50 inherited retrieval declarations reconciled across QuestionRouter and EngineOutputValidator.
- **Key finding:** 16 direct capability IDs are both routeable and allowlisted; six are routeable but blocked; five are not routeable; all 31 shared helpers are not routeable. Of 50 retrieval declarations, 25 domain_query are accepted, 22 knowledge_search are routeable but validator-blocked, and three knowledge_search declarations are not routeable.
- **Implementation:** no route, schema, validator or API code changed.

### Batch 18 — Final Lesson Claim, Verification & Learner-Visible Release Audit

- **Status:** IN_RESEARCH / DRAFT; owner review pending.
- **Document:** [21 — Final Lesson Claim & Release Path Audit](21-lesson-claim-and-release-path-audit.md).
- **Completed scope:** traced EngineOutputValidator → format_engine_context → AIEngine prompt/normalization → API response/persistence → Next.js rendering → ClaimEvidenceAuditor.
- **Critical finding:** needs_review warnings reach the prompt but are not enforced after generation or separately rendered; engine_execution evidence is not persisted with lesson_content; ClaimEvidenceAuditor is not integrated into /api/lesson; _model remains in lesson metadata despite the API comment.
- **Recommended direction:** server-computed release status, post-generation disclosure check, explicit UI status and privacy-minimized evidence persistence.
- **Implementation:** none; no prompt/UI/API/schema/database changes.

### Batch 19 — First Safe Vertical Slice Plan: Linear Kinematics

- **Status:** IN_RESEARCH / DRAFT; implementation not authorized.
- **Document:** [22 — Linear Kinematics Vertical Slice Plan](22-linear-kinematics-vertical-slice-plan.md).
- **Rationale:** physics:linear_kinematics is already routeable and allowlisted, deterministic, low-resource and has an internal recomputation path; it still lacks an independent oracle and complete API/UI release integration.
- **Scope:** one capability only; no new engine, no new dependencies and no bulk activation of 58 capabilities.
- **Required gates:** typed schema, Decimal oracle, Runtime Admission, orchestrator integration, post-generation release validation, learner-visible status and privacy-reviewed persistence.
- **Implementation:** none; owner approval required.

### Batch 20 — Linear Kinematics File-Level Impact & Rollback Review

- **Status:** IN_RESEARCH / DRAFT; implementation not authorized.
- **Document:** [23 — Linear Kinematics File Impact & Rollback Review](23-linear-kinematics-file-impact-and-rollback-review.md).
- **Completed scope:** exact source function/file map, current tests to extend, proposed new tests, shared-code blast radius, Supabase lesson_content constraints and rollback plan.
- **Additional finding:** current validator checks final velocity and displacement but not average velocity/equations/assumption; it returns ready_with_checks while independent_truth_verification=false, and the prompt's explicit disclaimer branch only applies to needs_review.
- **Persistence:** existing lesson_content JSONB has a 256 KiB cap; evidence summary placement needs a schema/size review.
- **Implementation:** no code/tests/schema/dependencies/database changes.

### Batch 21 — Canonical Capability Contract Metadata Design

- **Status:** IN_RESEARCH / DRAFT; not implemented or approved.
- **Document:** [24 — Canonical Capability Contract Metadata Design](24-canonical-capability-contract-metadata-design.md).
- **Completed scope:** one-source contract design for typed fields, input/output schema, route eligibility, verification policy and resource-profile references.
- **Recommendation:** extend existing CapabilitySpec additively and let CapabilityCatalog generate QuestionRouter, TaskPlanner, EngineOutputValidator and Runtime Admission views; do not add another registry.
- **Open evidence:** audit all CapabilitySpec constructors/manifest consumers and verify backward compatibility before implementation.
- **Implementation:** none.

### Batch 22 — CapabilitySpec Constructor & Manifest Consumer Compatibility Audit

- **Status:** IN_RESEARCH / DRAFT; no code change authorized.
- **Document:** [25 — CapabilitySpec Compatibility Audit](25-capabilityspec-compatibility-audit.md).
- **Completed scope:** 14 direct-declaration modules, 11 shared-helper delegators, 50 inherited retrieval declarations, central helper registration, catalogue/hash/cache behavior and manifest-related tests.
- **Key finding:** the Subject Engine declaration surface is 108 CapabilitySpec instances (58 domain + 50 inherited retrieval); 3 EngineRegistry tools remain separate.
- **Compatibility:** optional metadata can be appended after the existing version field for inspected constructor patterns; final automated repository-wide grep is still required before implementation.
- **Implementation:** none.

### Batch 23 — Pydantic v2 Contract Reuse Decision

- **Status:** IN_RESEARCH / DRAFT; not implemented or approved.
- **Document:** [26 — Pydantic Contract Reuse Decision](26-pydantic-contract-reuse-decision.md).
- **Finding:** requirements.txt already directly declares FastAPI and Pydantic v2; no new schema-validation dependency is needed for the first slice.
- **Recommendation:** use Pydantic input/output models referenced by CapabilitySpec, serialize model_json_schema() into CapabilityCatalog, and keep oracle/resource/release policy separate.
- **Open evidence:** exact model design, strict int/float behavior, target-runtime validation overhead and approved educational magnitude scope.
- **Implementation:** none.

### Batch 24 — Linear Kinematics Pydantic Contract & JSON Schema Projection

- **Status:** IN_RESEARCH / DRAFT; not implemented or approved.
- **Document:** [27 — Linear Kinematics Pydantic Contract](27-linear-kinematics-pydantic-contract.md).
- **Completed scope:** strict input/output model proposal, SI unit metadata, t=0 average-velocity semantics, cross-field checks and generated schema behavior.
- **Technical finding:** in exploratory Pydantic 2.13.5, constrained int|float union schema output used a non-standard ge keyword; float + strict=False + before-validator generated standard number/minimum while rejecting bool/string/non-finite values.
- **Open evidence:** target Pydantic version, approved magnitude bounds, unit conversion scope and Decimal tolerance.
- **Implementation:** none.

### Batch 25 — Linear Kinematics Independent Oracle & Tolerance Policy

- **Status:** IN_RESEARCH / DRAFT; no tests added or run against repository code.
- **Document:** [28 — Linear Kinematics Oracle & Tolerance Policy](28-linear-kinematics-oracle-tolerance-policy.md).
- **Completed scope:** exact Fraction/Decimal oracle, gamma_n-based floating-point tolerance, eight fixed vectors, six metamorphic properties and invalid/boundary suite.
- **Exploratory result:** 100,000 random mathematical cases in non-production sample ranges passed the proposed tolerance; this is not a repository test or production benchmark.
- **Open evidence:** approved educational magnitude bounds, minimum positive time, underflow policy and target runtime measurements.
- **Implementation:** none.

### Batch 26 — QuestionRouter Grounding, Quantity Semantics & Unit Safety Audit

- **Status:** IN_RESEARCH / DRAFT; no routing code changed.
- **Document:** [29 — QuestionRouter Unit & Grounding Audit](29-question-router-unit-grounding-audit.md).
- **Critical findings:** numeric presence does not prove correct field assignment; units are not parsed or normalized; “from rest” cannot currently ground zero; deceleration sign is not checked; non-SI values can be misinterpreted.
- **Additional finding:** QuestionRouter prompt claims OCR/document/diagram are callable global tools, while EngineRegistry exposes only three callable tools.
- **Recommendation:** introduce QuantityEvidence with source spans/units and deterministic normalization; describe only actually registered tools.
- **Implementation:** none.

### Batch 27 — QuantityEvidence & Deterministic Unit-Normalization Contract

- **Status:** IN_RESEARCH / DRAFT; no parser or route code changed.
- **Document:** [30 — QuantityEvidence & Unit Normalization](30-quantity-evidence-and-unit-normalization.md).
- **Completed scope:** source-span quantity mentions, field assignments, dimension checks, exact rational unit conversion, semantic aliases and evaluation metrics.
- **Recommendation:** model proposes field mapping; deterministic parser/normalizer validates units, signs and source spans before Pydantic input validation.
- **Open evidence:** labelled English/Bangla corpus, approved conversion set and semantic-rule review.
- **Implementation:** none.

### Batch 28 — Quantity Grounding Evaluation Corpus Specification

- **Status:** IN_RESEARCH / DRAFT; no dataset or tests created.
- **Document:** [31 — Quantity Grounding Evaluation Corpus](31-quantity-grounding-evaluation-corpus.md).
- **Completed scope:** 200-case English/Bangla corpus plan, double annotation/adjudication, exact source-span labels, unit/field/sign labels, hard negatives and evaluation metrics.
- **Safety gates:** zero false accepts for wrong dimensions, unsupported units, invented values, unapproved conversions and wrong-sign adjudicated cases.
- **Open decision:** SI-only first release vs a minimal rational conversion table.
- **Implementation:** none.

### Batch 29 — Linear Kinematics Unit Conversion & Semantic Rule Catalogue

- **Status:** IN_RESEARCH / DRAFT; owner/domain review pending.
- **Document:** [32 — Kinematics Unit & Semantic Rule Catalogue](32-kinematics-unit-and-semantic-rule-catalogue.md).
- **Recommendation:** small exact-rational conversion set (m/s, km/h, cm/s; m/s², cm/s²; seconds, minutes, hours), no new unit-library dependency.
- **Semantic rules:** narrow from-rest zero; constant velocity only with fixed direction; deceleration sign only under an explicit one-dimensional axis convention; no constant-speed shortcut or inverse-kinematics overloading.
- **Open review:** Bangla alias approval and conversion-scope approval.
- **Implementation:** none.

### Batch 30 — Linear Kinematics Runtime Validation Gap & Evidence Reconciliation

- **Status:** IN_RESEARCH / DRAFT; source audit only; no tests executed.
- **Document:** [33 — Linear Kinematics Runtime Validation Gap Audit](33-linear-kinematics-runtime-validation-gap-audit.md).
- **Critical findings:** the deployed code path currently uses same-formula float recomputation rather than the proposed independent Fraction/Decimal oracle; the kinematics branch returns before generic output-structure validation; average velocity, echoed inputs, equations and assumption are not checked.
- **Test evidence:** one matrix execution case and narrow validator tests exist; no complete output-contract or independent oracle test coverage was run in this batch.
- **Implementation:** none.

### Batch 31 — Linear Kinematics Learner-Visible Release Path & API/UI Reconciliation

- **Status:** IN_RESEARCH / DRAFT; source audit only; no tests run.
- **Document:** [34 — Linear Kinematics Learner-Visible Release Audit](43-linear-kinematics-learner-visible-release-audit.md).
- **Critical findings:** selected UI subject can overwrite a router-selected deterministic capability with domain_query; the prompt's independent-verification disclosure is conditional on needs_review, while linear_kinematics is ready_with_checks with independent_truth_verification=false; frontend does not render engine_execution/release evidence; persistence does not retain a corresponding evidence envelope; _model remains in lesson content despite API comment.
- **Recommendation:** status-aware server-generated release envelope, post-generation disclosure/result checks, typed UI rendering and minimal evidence persistence.
- **Implementation:** none.

### Batch 32 — Linear Kinematics End-to-End Release State Machine & Failure Contract

- **Status:** IN_RESEARCH / DRAFT; proposed contract, not implemented or approved.
- **Document:** [35 — Linear Kinematics End-to-End Release State Machine](44-linear-kinematics-end-to-end-release-state-machine.md).
- **Completed scope:** ten ordered gates from route selection to persistence; monotonic request states; per-gate evidence; full failure matrix; release truth table; API/UI/persistence envelope and implementation sequence.
- **Core rule:** only independent-oracle evidence bound to exact handler/schema/corpus digests can permit VERIFIED_WITHIN_SCOPE; missing oracle permits provisional disclosure only.
- **Implementation:** none.

### Batch 33 — Linear Kinematics Release Contract Traceability & Test Impact Matrix

- **Status:** IN_RESEARCH / DRAFT; source/test/migration mapping only; no tests run.
- **Document:** [36 — Linear Kinematics Release Traceability & Test Impact](45-linear-kinematics-release-traceability-and-test-impact.md).
- **Completed scope:** ten-gate source mapping, exact existing test references, missing coverage, persistence/RLS constraints, shared-code blast-radius ranking and five reversible implementation slices.
- **Key finding:** current tests cover isolated routing/execution/prompt propagation and mocked playback, not the complete release state, independent oracle, learner disclosure or evidence persistence.
- **Implementation:** none.

### Batch 34 — Linear Kinematics Domain Decision Register & Approval Boundaries

- **Status:** IN_RESEARCH / DRAFT; no owner decisions recorded.
- **Document:** [37 — Linear Kinematics Domain Decision Register](46-linear-kinematics-domain-decision-register.md).
- **Completed scope:** 14 decision records covering numeric bounds, input types, decimal precision, unit coverage, sign convention, semantic aliases, zero-time, signed zero, oracle frequency, provisional display, guest retention and persistence failure.
- **Important separation:** engineering invariants are distinguished from owner/domain decisions and parameters that require measured evidence; no numeric bounds were invented.
- **Implementation:** none.

### Batch 35 — Linear Kinematics Canonical Schema, Release Envelope & Error Taxonomy

- **Status:** IN_RESEARCH / DRAFT; schemas not generated by target runtime or approved.
- **Document:** [38 — Linear Kinematics Canonical Schema & Release Envelope](38-linear-kinematics-canonical-schema-and-release-envelope.md).
- **Completed scope:** four contracts (QuantityEvidence, input, output, release envelope), OracleEvidence metadata, status enums, 37 stable error codes, version/digest rules and golden-fixture requirements.
- **Open blockers:** numeric bounds, decimal semantics, conversion aliases, sign convention, oracle frequency, provisional display and guest retention.
- **Implementation:** none.

### Batch 36 — Pre-Implementation Contract Consistency & Threat-Model Review

- **Status:** IN_RESEARCH / DRAFT; review only; no tests run.
- **Document:** [39 — Linear Kinematics Contract Consistency & Threat Review](39-linear-kinematics-contract-consistency-and-threat-review.md).
- **Critical findings:** QuantityEvidence field/offset names drift across docs; release-state enums need one canonical vocabulary; current router numeric-presence grounding does not prove field/unit meaning; request_id is not idempotency; successful validator branch permits output-structure bypass and serialization amplification.
- **Blockers:** 4 critical, 4 high and 4 medium items listed with exit criteria.
- **Implementation:** none.

### Batch 37 — Canonical Linear Kinematics Contract Baseline & Pre-Coding Approval Package

- **Status:** IN_RESEARCH / DRAFT; not approved for implementation.
- **Document:** [40 — Linear Kinematics Canonical Contract Baseline](40-linear-kinematics-canonical-contract-baseline.md).
- **Completed scope:** one canonical proposal for QuantityEvidence, input/output schemas, OracleEvidence, release envelope, state enums, request identity, replay protection and requirements-to-evidence mapping.
- **Resolution:** this baseline supersedes inconsistent draft field names/status labels in earlier research documents while retaining them as historical evidence.
- **Open blockers:** owner/domain decisions, target-generated schema fixtures, independent oracle implementation and target-runtime measurements.
- **Implementation:** none.

### Batch 38 — Linear Kinematics Adversarial Acceptance Matrix & State-Transition Challenge

- **Status:** IN_RESEARCH / DRAFT; test design only; no tests created or run.
- **Document:** [41 — Linear Kinematics Adversarial Acceptance Matrix](41-linear-kinematics-adversarial-acceptance-matrix.md).
- **Completed scope:** 44 named routing/quantity/schema/output/lesson/API/privacy scenarios, eight numerical/metamorphic property groups, 14 state-transition invariants and zero-false-accept acceptance gates.
- **Key principle:** unsafe field/unit/sign mappings and stale/false verification must have zero false accepts; aggregate accuracy cannot hide these failures.
- **Implementation:** none.

### Batch 39 — Linear Kinematics Owner Approval Brief & Controlled Implementation Gate

- **Status:** IN_RESEARCH / DRAFT; owner decisions not recorded; implementation not authorized.
- **Document:** [42 — Linear Kinematics Owner Approval Brief](42-linear-kinematics-owner-approval-brief.md).
- **Completed scope:** finite decision list, non-negotiable engineering invariants, five scoped implementation slices, test/evidence plan, rollback controls and three separate approvals.
- **Current decision:** ready for owner/domain review, not ready for coding, merge or deployment.
- **Implementation:** none.

### Batch 40 — Linear Kinematics Learner-Visible Release Envelope & Numeric Claim Binding

- **Status:** IN_RESEARCH / DRAFT; not implemented or approved.
- **Document:** [35 — Kinematics Learner-Visible Release Envelope](35-kinematics-learner-release-envelope.md).
- **Completed scope:** server-owned LearnerReleaseEnvelope, canonical calculation object, numeric claim references, post-generation checks, API/UI/persistence contract.
- **Key finding:** model instructions do not bind every displayed numeric claim to a canonical result; a structured result reference is required.
- **Implementation:** none.

### Batch 41 — Lesson API Payload Budgets, Persistence Size & Evidence Retention Audit

- **Status:** IN_RESEARCH / DRAFT; no limits changed or benchmarks run.
- **Document:** [36 — Lesson API Payload Budgets & Evidence Retention](36-lesson-api-payload-and-retention-audit.md).
- **Completed scope:** request/response byte limits, AI output normalization, Supabase JSONB cap, evidence-envelope budget and privacy retention.
- **Key findings:** no explicit API request body byte cap was found; the 6,000-character question limit applies after body parsing; lesson_content has a 262,144-byte cap and requires preflight sizing.
- **Candidate budgets:** 64 KiB lesson request, 16 MiB voice request, 200 KiB persisted lesson with 8 KiB evidence target; all provisional and unmeasured.
- **Implementation:** none.

### Batch 42 — Lesson Persistence Failure Semantics, Idempotency & Response Recovery

- **Status:** IN_RESEARCH / DRAFT; no persistence behavior changed.
- **Document:** [37 — Lesson Persistence Failure & Idempotency](37-lesson-persistence-failure-and-idempotency.md).
- **Critical finding:** lesson-session insert and activity-event insert are separate writes; telemetry failure can return 5xx after session creation, leaving the client without a session ID and enabling duplicate retries. The representation response may also echo full lesson_content.
- **Recommendation:** decouple lesson delivery from secondary telemetry, add request idempotency, return narrow session metadata and preserve the generated lesson if save fails.
- **Implementation:** none.

### Batch 43 — QuantityEvidence JSON Contract, Corpus Record Shape & Unicode Collision Audit

- **Status:** IN_RESEARCH / DRAFT; schema/corpus proposal only; no parser or dataset created.
- **Document:** [34 — QuantityEvidence JSON & Unicode Contract](34-quantity-evidence-json-and-unicode-contract.md).
- **Completed scope:** machine-readable evidence receipt, JSONL gold-corpus record, original Unicode source spans, Bengali digit normalization, longest-match aliases and collision rejection.
- **Open decisions:** Arabic-Indic digits, comma decimals, scientific notation, mixed Bangla/English abbreviations and raw-question retention.
- **Implementation:** none.

### Batch 44 — Learner Release, API Payload & Persistence Reliability Integration Audit

- **Status:** IN_RESEARCH / DRAFT; source audit only; no limits/tests/database changes.
- **Document:** [47 — Release, Payload & Persistence Integration Audit](47-release-payload-and-persistence-integration-audit.md).
- **Completed scope:** current request/response limits, lesson normalizer bounds, 262,144-byte JSONB ceiling, two-write persistence sequence, activity telemetry failure, response minimization and request idempotency.
- **Critical findings:** no raw API body byte cap identified; activity-event failure can return 5xx after session creation; Supabase representation may echo full lesson_content; current route has no idempotency key.
- **Contract correction:** document 40 now distinguishes request_id from idempotency_key, uses six learner release states, carries canonical_result and structured numeric claim references, and separates persistence_status from event_status.
- **Implementation:** none.

### Batch 45 — FastAPI Request Body Limit Feature & Dependency Compatibility Audit

- **Status:** IN_RESEARCH / DRAFT; official release-note/documentation review only; no dependency/runtime changes.
- **Document:** [48 — FastAPI Request Body Limit Compatibility](48-fastapi-request-body-limit-compatibility.md).
- **Finding:** FastAPI's native configurable request-body limit is listed as added in 0.164.0, while MindLoom currently declares fastapi>=0.115.0; the minimum therefore does not guarantee the feature.
- **Recommendation:** verify exact CI/Render resolved version and enforcement before using native max_body_size; otherwise use a separately tested ASGI/ingress limit.
- **Implementation:** none.


## Supplemental research appendices

- [58-Capability Handler Contract Inventory](appendix-58-capability-handler-contract-inventory.md) — incremental source-grounded inventory of exact handler inputs/outputs, limits, dependencies, tests and correctness/resource gaps. Current progress: 58/58 capability IDs received a first-pass handler-level source audit (27 direct Subject Engine + 31 shared helpers). Independent-oracle implementation and resource benchmarks remain incomplete.
- [Session Schema, RLS & Idempotency Audit](appendix-session-schema-rls-idempotency-audit.md) — repository grant/policy evidence, unknown live-schema facts and read-only Supabase introspection query pack.

### Batch 46 — Final Pre-Implementation Readiness, Evidence Checklist & Branch Hygiene

- **Status:** IN_RESEARCH / DRAFT; implementation not authorized.
- **Document:** [49 — Linear Kinematics Final Readiness & Branch Hygiene](49-linear-kinematics-final-readiness-and-branch-hygiene.md).
- **Completed scope:** evidence status, owner decision blockers, engineering invariants, implementation exit criteria, controlled implementation order and branch hygiene.
- **GitHub branch comparison:** docs/mindloom-architecture-plan is diverged from main (230 ahead, 53 behind); the 51-file diff is architecture-only. Do not use this stale docs branch as the implementation base.
- **Recommendation:** after explicit owner approval, create a fresh implementation branch from latest main; keep implementation, merge and deployment approvals separate.
- **Implementation:** none.


### Batch 47 — Linear Kinematics Numerical Domain, Magnitude & Precision Policy Research

- **Status:** IN_RESEARCH / DRAFT; D01 remains OPEN; no owner/domain limits approved.
- **Document:** [50 — Numerical Domain, Magnitude & Precision Policy Research](50-linear-kinematics-numerical-domain-and-precision-policy-research.md).
- **Completed scope:** authoritative numerical/measurement evidence; four separate limit classes (lexical/resource, representation, physical-domain, numerical result quality); binary64/Decimal distinctions; cancellation, intermediate overflow/underflow, significant figures and uncertainty reporting; candidate policy architecture and acceptance matrix.
- **Key decision:** reject one global numeric range and finite-only validation as complete policies. Recommend a versioned capability-specific educational profile with separate resource, representation, physical-domain and result-quality controls.
- **Open evidence:** exact Bangladesh NCTB grade/curriculum scope, realistic problem envelope, per-field numeric endpoints, lexical/exponent budgets, target-runtime measurements and owner/domain approval.
- **Implementation:** none. No tests, dependencies, database, merge or deployment changed.


### Batch 48 — Bangladesh Physics Curriculum & Kinematics Numeric-Envelope Research

- **Status:** IN_RESEARCH / DRAFT; D01 remains OPEN; no numeric bounds approved.
- **Document:** [51 — Bangladesh Physics Curriculum & Kinematics Numeric-Envelope Research](51-bangladesh-physics-curriculum-and-kinematics-numeric-envelope.md).
- **Completed scope:** official 2026 SSC cohort notice and revised Physics syllabus; 2025 Class 9–10 subject framework; official 2026 HSC full-syllabus notice; Class 9–10 textbook chapter examples; Bangladesh Open University HSC motion examples; curriculum/model separation.
- **Key finding:** inspected Class 9–10 material includes 1.5 km/s and a derived 11,250,000 m/s² example, plus a 10 km/s orbital-speed model-limit discussion. HSC material includes 40 m/s projectile and 300 m/s horizontal motion examples. These are observed examples, not statistical distributions or approved bounds; several are outside the current 1D linear-kinematics model.
- **Architecture recommendation:** version curriculum profile and capability/model profile separately; route by physical model, not magnitude alone; keep the current 1D constant-acceleration capability narrow.
- **Open evidence:** full official textbook PDF page-by-page comparison; 2027 academic-year transition; source-tagged numerical corpus; teacher/domain review; target runtime measurements.
- **Implementation:** none. No tests, dependencies, database, merge or deployment changed.

- [58-Capability Independent Oracle Implementation Tracker](appendix-58-capability-oracle-implementation-tracker.md) — one row per capability, current test evidence, independent oracle strategy, P0/P1/P2 blocker and release gate.


### Batch 49 — Bangladesh 2027 SSC Curriculum Version & Textbook Drift Audit

- **Status:** IN_RESEARCH / DRAFT; D01 remains OPEN; no numeric bounds approved.
- **Document:** [52 — Bangladesh 2027 SSC Curriculum Version & Textbook Drift Audit](52-bangladesh-2027-ssc-curriculum-version-and-textbook-drift-audit.md).
- **Completed scope:** primary NCTB-hosted 2027 SSC assessment/mark-distribution PDF; 2026 vs 2027 cohort comparison; secondary 2026–2027 textbook edition discrepancy; 2028 reform horizon.
- **Confirmed:** 2027 SSC/equivalent full syllabus; Physics 100 marks (75 theory + 25 practical), theory split 40 creative + 10 short answer + 25 MCQ.
- **Unresolved discrepancy:** independent index claims 2026–2027 textbook has 14 chapters including “Physics to Save Life”; 2026 guide lists 13 chapters. Official PDF bytes not retrieved/page-verified, so no canonical change is made.
- **Architecture recommendation:** curriculum profiles must include academic year, exam cohort/type, curriculum version, stream, textbook edition and assessment syllabus version; keep these separate from capability/model profiles.
- **Implementation:** none. No tests, dependencies, database, merge or deployment changed.


### Batch 50 — Kinematics Capability/Model Boundary & Source-Tagged Corpus Mapping

- **Status:** IN_RESEARCH / DRAFT; D01 remains OPEN; no numeric bounds approved.
- **Document:** [53 — Kinematics Capability/Model Boundary & Source-Tagged Corpus Mapping](53-kinematics-capability-model-boundary-and-corpus-mapping.md).
- **Completed scope:** OpenStax evidence for constant-acceleration, free-fall, projectile, circular-motion and average-speed/velocity assumptions; Bangladesh textbook/HSC example classification; 1D reversal semantics; model-routing and acceptance scenarios.
- **Key result:** current vertical slice is one-dimensional, straight-line, single-interval constant acceleration. Free fall can reuse the kernel through a specialized adapter; projectile needs 2D components; circular motion needs vector/radial dynamics; piecewise motion needs segment composition; variable acceleration needs integration/ODE.
- **Critical semantic guard:** average velocity is signed displacement/time; average speed is total distance/time. Reversal does not invalidate displacement, but it changes path-distance calculation.
- **Architecture recommendation:** one shared Physics math kernel with capability-specific model contracts/adapters; do not add topic-specific engines or widen the handler silently.
- **Open evidence:** official 2026–2027 textbook PDF page verification, source-tagged corpus, owner approval for initial scope, and measured numeric/resource limits.
- **Implementation:** none. No tests, dependencies, database, merge or deployment changed.


### Batch 51 — Kinematics Interval, Reversal, Piecewise & Average-Speed Semantics

- **Status:** IN_RESEARCH / DRAFT; D01 remains OPEN; no numeric bounds approved.
- **Document:** [54 — Kinematics Interval, Reversal, Piecewise & Average-Speed Semantics](54-kinematics-interval-reversal-piecewise-and-average-speed-semantics.md).
- **Completed scope:** zero/negative elapsed-time semantics; constant-acceleration equations; reversal time and endpoint cases; total path-distance and average-speed formulas; piecewise segment continuity and aggregation; graph signed/absolute area; Python FMA compatibility note; 21 future acceptance scenarios.
- **Key semantic result:** average velocity = signed displacement / elapsed time; average speed = total path distance / elapsed time. If velocity reverses inside a constant-a interval, displacement remains valid but path distance must sum both legs.
- **Numerical risk:** near-zero final velocity can misclassify a reversal due cancellation; require reference-based sign classification and independent oracle.
- **Architecture recommendation:** keep average_speed unsupported until reversal and path-distance gates pass; piecewise motion requires segment composition and explicit continuity.
- **Implementation:** none. No tests, dependencies, database, merge or deployment changed.


### Batch 52 — Linear Kinematics Operation-Specific Error Bounds & Source Audit

- **Status:** IN_RESEARCH / DRAFT; D01 remains OPEN; no numeric bounds approved.
- **Document:** [55 — Linear Kinematics Operation-Specific Error Bounds & Source Audit](55-linear-kinematics-operation-specific-error-bounds-and-source-audit.md).
- **Source audited:** main branch src/engines/physics_engine.py, blob SHA 532ac1668edc4c65babfef0f270a6125536a85d2.
- **Completed scope:** exact Python expression order; binary64 unit roundoff and gamma_n; final-velocity gamma2 bound; displacement gamma4 bound; average-velocity propagated error; reversal sign interval; FMA compatibility; error-budget decomposition.
- **Confirmed source risk:** float("1e-10000") silently becomes 0.0 and passes a finite check. The handler does not preserve the original token.
- **Confirmed numerical counterexample:** with u=0, a=5e-324 and t=1e200, current expression order rounds 0.5*a to zero and returns zero displacement, while exact arithmetic on the same binary64 inputs gives approximately 2.4703282292062326e76. The average-velocity output also contradicts (u+v)/2.
- **Important qualification:** adversarial values are not curriculum inputs; they demonstrate the need for explicit input bounds and intermediate-underflow handling.
- **Implementation:** none. No tests were added/run, and no application code, dependencies, database, merge or deployment changed.


### Batch 53 — Scaled Arithmetic, Fraction, Decimal & FMA Strategy Research

- **Status:** IN_RESEARCH / DRAFT; D01 remains OPEN; no production arithmetic strategy approved.
- **Document:** [56 — Scaled Arithmetic, Fraction, Decimal & FMA Strategy Research](56-scaled-arithmetic-fraction-decimal-and-fma-strategy-research.md).
- **Completed scope:** official Python Fraction/Decimal/math docs; frexp/ldexp scaled-product design; FMA limitations; exact binary-vs-decimal semantics; local single-process microbenchmark.
- **Exploratory microbenchmark:** ordinary float ≈0.156 µs/call; scaled float ≈2.30 µs; FMA+scaled ≈1.98 µs; Fraction from binary64 ≈8.85 µs; Decimal(50) ≈3.0 µs; Fraction from decimal strings ≈10.24 µs. Python 3.13.5 notebook only; not Render/production/load-test evidence.
- **Recommendation:** Fraction is the leading independent oracle candidate; scaled float may be a fast path; Decimal preserves decimal semantics but needs explicit context; FMA is optional and runtime-gated.
- **Open gates:** exact deployed Python version, Render p50/p95/p99 CPU/RSS/concurrency benchmark, raw JSON numeric-token preservation, scaled-product error proof and final float conversion policy.
- **Implementation:** none. No tests added/run, no dependencies, application code, database, merge or deployment changed.
- [Non-Capability Import and Call-Site Audit](appendix-non-capability-import-callsite-audit.md) — document/OCR ingestion, rendering, accessibility, audio worker, dependency placement and active call-site gaps.


### Batch 54 — Python Runtime & Render FMA Compatibility Audit

- **Status:** IN_RESEARCH / DRAFT; D01 remains OPEN; no production arithmetic strategy approved.
- **Document:** [57 — Python Runtime & Render FMA Compatibility Audit](57-python-runtime-and-render-fma-compatibility-audit.md).
- **Repository evidence:** .python-version = 3.12; render.yaml sets PYTHON_VERSION=3.12.0 and plan=free.
- **Compatibility result:** Python math.fma was added in 3.13; it is unavailable under the declared Python 3.12 target. Batch 53's FMA benchmark was run on Python 3.13.5 and is not representative of the current target.
- **Render inspection:** connected workspace inventory returned three unrelated web services and no MindLoom service; actual deployed runtime and CPU/RSS metrics remain unverified. No unrelated service was inspected or changed.
- **Recommendation:** keep Python 3.12 baseline for now; evaluate frexp/ldexp, fsum, Fraction and Decimal; do not upgrade runtime or deploy without explicit approval.
- **Implementation:** none. No tests, dependencies, runtime config, Render service, database, merge or deployment changed.
- [Chemistry Adapter Deep Audit](appendix-chemistry-adapter-deep-audit.md) — RDKit, ChemPy/SymPy, Cantera, parser/solver semantics, target-image readiness and isolation requirements.


### Batch 55 — Scaled Product-Sum Error Analysis & Python 3.12 Options

- **Status:** IN_RESEARCH / DRAFT; D01 remains OPEN; no production arithmetic strategy approved.
- **Document:** [58 — Scaled Product-Sum Error Analysis & Python 3.12 Options](58-scaled-product-sum-error-analysis-and-python312-options.md).
- **Completed scope:** exact binary decomposition via frexp/ldexp; signed mantissa/exponent representation; premature product-underflow avoidance; exponent alignment and cancellation hazards; Python 3.12 standard-library options; Fraction oracle semantics.
- **Key result:** separately converting each product to float is insufficient; a signed scaled-product-sum must combine terms before final scaling to handle unrepresentable intermediate terms and cancellation.
- **Error proof status:** operation-count and gamma_k derivation requirements identified; final k and exponent-alignment bound remain unproven until the exact operation DAG is fixed.
- **Runtime:** no Python 3.12 interpreter was available; no 3.12 benchmark. FMA remains excluded from the declared 3.12 baseline.
- **Implementation:** none. No tests, dependencies, runtime config, Render service, database, merge or deployment changed.
- [58-Capability Benchmark Protocol](appendix-58-capability-benchmark-protocol.md) — reproducible CPU/RSS/latency/output/concurrency/cancellation measurement design; no benchmarks run yet.
- [P0 Resource Amplification Threat Review](appendix-p0-resource-amplification-threat-review.md) — source-level worst-case complexity and output-amplification risks; no benchmarks run.


### Batch 56 — Question Numeric-Token & Unit-Evidence Pipeline Audit

- **Status:** IN_RESEARCH / DRAFT; D01/D04 remain OPEN; no input schema or unit policy approved.
- **Document:** [59 — Question Numeric-Token & Unit-Evidence Pipeline Audit](59-question-numeric-token-unit-evidence-pipeline-audit.md).
- **Source audit:** main-branch API, QuestionRouter, TaskPlanner, ExecutionOrchestrator, EngineRegistry, DemandDrivenSubjectEngine, GlobalCore and PhysicsEngine; exact blob SHAs are in the document.
- **Confirmed parser gaps:** scientific notation split; grouped thousands split; leading decimal omitted; Unicode minus sign lost; trailing zeros normalized away; no source spans or unit metadata.
- **Confirmed semantic gap:** numeric grounding is presence-only, not field-bound. A number from 60 km/h may be accepted as 60 m/s; a correct converted value may fail grounding because it does not appear verbatim in the question.
- **Architecture recommendation:** deterministic source-span-preserving numeric/unit scanner; LLM maps fields to token IDs only; server validates units/dimensions and builds QuantityEvidence and canonical engine payload.
- **Important correction:** the public API receives numbers inside a question string, so original lexemes survive initial Pydantic validation. The loss occurs in LLM JSON extraction/float conversion and the regex grounding stage—not in the user's JSON numeric fields.
- **Implementation:** none. No tests, dependencies, database, merge or deployment changed.


### Batch 57 — Bangla/English Numeric Grammar & Kinematics Unit Registry Research

- **Status:** IN_RESEARCH / DRAFT; D01/D04 remain OPEN; no unit allowlist approved.
- **Document:** [60 — Bangla/English Numeric Grammar & Kinematics Unit Registry Research](60-bangla-english-numeric-grammar-and-kinematics-unit-registry.md).
- **Evidence:** Unicode CLDR Bangla locale (beng default, latn alternate; #,##,##0.### grouping; decimal dot; group comma; E/× scientific symbols); Python 3.12 unicodedata; BIPM SI Brochure; NIST unit conversion tables.
- **Key finding:** Bangla uses 3+2 grouping (e.g. ১,২৩,৪৫৬), and superscript ² must be parsed as a unit exponent, not a decimal digit.
- **Candidate unit registry:** m/s, km/h, mph, ft/s, cm/s; m/s², cm/s², ft/s², km/h/s, km/h²; s/min/h and m/km/cm. Exact rational conversion factors are documented, but none are approved.
- **Architecture recommendation:** locale-aware token grammar + case-sensitive unit parser + dimension checks + exact rational conversion provenance; LLM maps token IDs only.
- **Dependency policy:** Python standard library is sufficient for the first narrow kinematics grammar; no Babel/Pint installation proposed.
- **Implementation:** none. No tests, dependencies, database, merge or deployment changed.


### Batch 58 — Bangladesh Textbook Unit Vocabulary & Conversion Discrepancy Audit

- **Status:** IN_RESEARCH / DRAFT; D04 remains OPEN; no unit allowlist approved.
- **Document:** [61 — Bangladesh Textbook Unit Vocabulary & Conversion Discrepancy Audit](61-bangladesh-textbook-unit-vocabulary-and-conversion-discrepancy-audit.md).
- **Completed scope:** NCTB-published 2018 Class 9–10 book metadata and contents; current Motion chapter transcription; BOU HSC unit notation; NIST 2026 exact international-mile conversion; unit aliases and ambiguity.
- **Textbook vocabulary:** km/hour, miles/hour, km/s, m/s, m/s², km h⁻¹, m s⁻¹, rad s⁻¹, rad s⁻², rad/hr, cm/s, cm², and Bengali unit names.
- **Confirmed conversion inconsistency:** NCTB text states 1 mile=1.6 km=1600 m but reports 60 miles/hour=26.8 m/s. The written factor gives 26.666… m/s; the exact international mile gives 26.8224 m/s. Canonical conversion must use the exact factor; textbook approximation remains source-specific evidence.
- **OCR conflict:** 2018 PDF text extraction reads 60 s in the 5-minute stopping example; 2026 transcription reads 300 s and the result corresponds to 300 s. Page image review required before gold-fixture use.
- **Correction to Batch 49:** the NCTB-published 2018 book already has 14 chapters including “Physics to Save Life”; it is not historically new. 2026–2027 PDF remains unverified.
- **Implementation:** none. No tests, dependencies, database, merge or deployment changed.


### Batch 59 — Bangladesh Source-Tagged Kinematics Example Corpus

- **Status:** IN_RESEARCH / DRAFT; not a gold test set; D01/D04 remain OPEN.
- **Document:** [62 — Bangladesh Source-Tagged Kinematics Example Corpus](62-bangladesh-source-tagged-kinematics-example-corpus.md).
- **Completed scope:** 8 NCTB Class 9–10 examples and 7 BOU HSC examples; exact SI conversion calculations; model classification; source rounding; OCR/arithmetic discrepancy flags; proposed corpus schema.
- **Coverage:** 1D constant acceleration/deceleration, vertical free fall, variable-gravity model limit, graph-derived motion, piecewise bus braking, 2D projectile, circular/angular motion and scientific notation.
- **High-value fixture:** NCTB bus problem decomposes into 400 s acceleration at 0.05 m/s² (to 20 m/s), then 28 s braking at −5/7 m/s² (280 m stopping distance), leaving 20 m before the bus stand. It requires a piecewise model.
- **Quality flags:** 60 mph written approximation vs reported conversion; 2018 PDF OCR 60 s vs 2026 transcription 300 s; BOU π=3.14 approximation; intermediate rounding; distance/displacement wording.
- **Implementation:** none. No tests, dependencies, database, merge or deployment changed.


### Batch 60 — Exact Precision, Rounding & Measurement-Uncertainty Contract

- **Status:** IN_RESEARCH / DRAFT; D01/D03/D09 remain OPEN; no global display precision or rounding mode approved.
- **Document:** [63 — Exact Precision, Rounding & Measurement-Uncertainty Contract](63-exact-precision-rounding-and-measurement-uncertainty-contract.md).
- **Evidence:** NCTB measurement chapter; NIST Guide to the SI rounding/significant-digit rules; BIPM/JCGM GUM and Monte Carlo uncertainty guidance.
- **Key distinction:** exact mathematical value, floating-point error, measurement uncertainty, model approximation and display rounding are five separate evidence dimensions.
- **NCTB evidence:** teaches absolute/relative error and worst-case intervals (e.g. 4.0±0.5 cm, area and volume bounds); no explicit universal significant-figure rule found in retrieved text.
- **NIST guidance:** exact conversion factors carried through; round at the end; half-even for exact ties; display precision based on source uncertainty rather than a simplistic universal significant-figure rule.
- **Architecture recommendation:** exact oracle result retained; source-specific textbook reproduction profile; NCTB interval mode; optional GUM advanced uncertainty mode; explicit display policy.
- **Implementation:** none. No tests, dependencies, database, merge or deployment changed.


### Batch 61 — Exact Interval Propagation & Reversal Classification

- **Status:** IN_RESEARCH / DRAFT; D01/D09 and interval policy remain OPEN.
- **Document:** [64 — Exact Interval Propagation & Reversal Classification](64-exact-interval-propagation-and-reversal-classification.md).
- **Completed scope:** exact extrema for final velocity; displacement range including interior stationary time; average-velocity range; reversal certainty/possibility; path distance vs displacement; outward float conversion from exact Fraction endpoints.
- **Key mathematical result:** for independent rectangular intervals with nonnegative time, final velocity and average velocity extrema occur at corners; displacement may have an interior extremum at t* = −u/a, so endpoint-only propagation is unsafe.
- **Example:** u=10 m/s, a=−2 m/s², T∈[0,10] gives displacement maximum 25 m at t=5 s even though both time endpoints give zero.
- **Semantics:** reversal and total path distance are distinct from displacement and average velocity; signed zero is preserved as metadata, display remains pending D09.
- **Implementation:** none. No tests, dependencies, database, merge or deployment changed.


### Batch 62 — Branch-Aware Path-Distance Interval Bounds

- **Status:** IN_RESEARCH / DRAFT; D01/D09 remain OPEN; correlated-input interval support unresolved.
- **Document:** [65 — Branch-Aware Path-Distance Interval Bounds](65-branch-aware-path-distance-interval-bounds.md).
- **Completed scope:** exact nominal path-distance formula; monotonicity in time; convexity in (u,a); maximum at corners; minimum candidate set on rectangle edges; algebraic √2 handling.
- **Key result:** total path distance is not |displacement| when velocity reverses. For fixed T, path distance is convex in (u,a), but its minimum can occur inside a rectangle edge rather than at a corner.
- **Interior-minimum examples:** U=[10,10], A=[−3,−1], T=10 has a minimum at a=−√2; U=[5,15], A=[−2,−2], T=10 has a minimum at u=10.
- **Resource/precision:** rational enclosures for √2 can use integer-square-root bounds; ambiguous membership or correlated inputs require certified fallback/NEEDS_REVIEW.
- **Implementation:** none. No tests, dependencies, database, merge or deployment changed.


### Batch 63 — Path-Distance Edge-Minimum Proof & Degenerate Cases

- **Status:** IN_RESEARCH / DRAFT; D01/D09 remain OPEN; correlated-input support unapproved.
- **Document:** [66 — Path-Distance Edge-Minimum Proof & Degenerate Cases](66-path-distance-edge-minimum-proof-and-degenerate-cases.md).
- **Completed scope:** subgradient proof that no nonzero smooth interior minimum exists; convex maximum at four corners; edge stationary points; degenerate and zero-boundary cases; exact membership and rational √2 enclosure.
- **Candidate set:** fixed-u edges use a*=−√2u/T; fixed-a edges use u*=−aT/2; origin gives zero when admissible; time monotonicity reduces the interval to tL/tH.
- **Exactness:** stationary membership uses squared rational comparisons; algebraic minimum uses isqrt-based rational enclosure.
- **Scope limitation:** proof applies only to independent rectangular input intervals, nonnegative time and constant acceleration; correlated inputs are not covered.
- **Implementation:** none. No tests, dependencies, database, merge or deployment changed.


### Batch 64 — Correlation Semantics & Conservative Interval Envelopes

- **Status:** IN_RESEARCH / DRAFT; D01 and uncertainty-model policy remain OPEN.
- **Document:** [67 — Correlation Semantics & Conservative Interval Envelopes](67-correlation-semantics-and-conservative-interval-envelopes.md).
- **Completed scope:** distinguishes bounded marginal intervals from statistical standard uncertainty; proves a rectangular product box safely encloses any true joint subset; documents when bounds are conservative rather than tight.
- **GUM propagation:** covariance terms required for correlated standard uncertainties; covariance matrices must be symmetric, positive semidefinite and dimensionally valid.
- **v1 candidate:** exact values + bounded intervals + explicit RECTANGULAR_OUTER_BOUND status; covariance/joint feasible-set solver advanced-only.
- **Correction:** docs 64–66 now clarify that their extrema are exact for the box and safe outer bounds for correlated subsets, not exact joint extrema unless the box is the actual feasible set.
- **Implementation:** none. No tests, dependencies, database, merge or deployment changed.


### Batch 65 — Zero, Signed Zero, Time-Zero & Endpoint-Turn Semantics

- **Status:** IN_RESEARCH / DRAFT; D01/D09 remain OPEN.
- **Document:** [68 — Zero, Signed Zero, Time-Zero & Endpoint-Turn Semantics](68-zero-signed-zero-time-and-endpoint-turn-semantics.md).
- **Source evidence:** IEEE 754-2019 signed-zero rules; Python 3.12 math.copysign documentation; direct source audit of PhysicsEngine.
- **Confirmed handler hazard:** float("-1e-10000") becomes -0.0; -0.0 < 0 is False. The current post-float negative-time check can therefore accept a negative nonzero token that underflowed to signed zero.
- **Zero-state taxonomy:** exact zero, explicit signed zero, input underflow-to-zero, arithmetic underflow-to-zero, subnormal, endpoint turn, starts-from-rest, zero duration and return-to-origin.
- **Semantic rules proposed:** average velocity/speed undefined at T=0; endpoint rest is not a completed reversal; zero displacement does not imply zero path distance; signed zero is metadata, not physical direction.
- **Implementation:** none. No tests, dependencies, database, merge or deployment changed.

### Batch 66 — Educational Numeric Domain Profiles & Pre-Allocation Admission

- **Status:** IN_RESEARCH / DRAFT; D01 remains OPEN; no numeric owner limits approved.
- **Document:** [69 — Educational Numeric Domain Profiles & Pre-Allocation Admission](69-educational-numeric-domain-profiles-and-preallocation-admission.md).
- **Core result:** numeric admission must separate transport bytes, raw-token complexity, exact-value/domain validation and derived arithmetic/resource budgets.
- **Curriculum evidence:** NCTB 1D examples include both ordinary road speeds and an idealized 1.5 km/s, 10 cm stopping case yielding 11,250,000 m/s²; a narrow “school values are small” cap would reject a source example.
- **Python 3.12 risk:** Decimal construction preserves input digits regardless of context precision; Fraction parses exact decimal/scientific tokens; arbitrary precision therefore needs pre-allocation coefficient/exponent/bit-length budgets.
- **Recommendation:** versioned per-field capability/curriculum profiles, separate lexical/resource limits, no global magnitude cap, no silent clamping; final endpoints remain UNKNOWN pending owner curriculum choice and target-runtime benchmarks.
- **Implementation:** documentation only. No tests, dependencies, application code, database, merge or deployment changed.


### Batch 66 — Zero-State, Canonical Release & Numeric Admission Integration

- **Status:** IN_RESEARCH / DRAFT; D01/D03/D09 and numeric admission budgets remain OPEN.
- **Document:** [69 — Zero-State, Canonical Release & Numeric Admission Integration](69-zero-state-canonical-release-and-numeric-admission-integration.md).
- **Canonical crosswalk:** QuantityEvidence raw lexeme/sign/canonical_value_text; LinearKinematicsInputV1 strict finite JSON numbers; LinearKinematicsOutputV1 average_velocity=null at t=0; existing release-state enum remains unchanged.
- **Required ordering:** exact parse → exponent/token admission → unit normalization → exact domain check → bit-budget preflight → one float conversion → underflow/overflow/subnormal detection → handler → independent oracle.
- **Key policy:** explicit -0 is exact zero with metadata; negative nonzero underflow is not zero and must be blocked for float-only v1.
- **Scope guard:** path distance, average speed, piecewise motion, covariance propagation and algebraic-number serialization remain outside current v1 schema.
- **Canonical docs:** proposed addenda added to docs 40 and 46; no owner decision closed.
- **Implementation:** none. No tests, dependencies, database, merge or deployment changed.

### Batch 67 — Numeric Lexeme Preflight, Exact-Parse Complexity & Allocation Guards

- **Status:** IN_RESEARCH / DRAFT; parser and arithmetic budgets remain unapproved.
- **Document:** [70 — Numeric Lexeme Preflight, Exact-Parse Complexity & Allocation Guards](70-numeric-lexeme-preflight-exact-parse-complexity-and-allocation-guards.md).
- **Source audit:** CPython 3.12 `Fraction(string)` parses coefficient/exponent integers and constructs `10**abs(exponent)`; Decimal preserves input digits independently of context precision.
- **Security evidence:** CVE-2020-10735 documents costly decimal integer/string conversion; the interpreter's global digit limit does not cap exponent-driven Fraction allocation.
- **Core design:** bounded finite-state lexical scan; exponent comparison without unbounded int conversion; conservative numerator/denominator bit-length preflight; operation-DAG budgets; separately bounded output formatting.
- **Critical acceptance case:** `1e1000000000` and `1e-1000000000` must be rejected before constructing a power of ten.
- **Implementation:** documentation only. No tests, dependencies, application code, database, merge or deployment changed.

### Batch 68 — Exact Kinematics Arithmetic DAG & Intermediate Bit-Growth Proof

- **Status:** IN_RESEARCH / DRAFT; symbolic bounds proposed; no numeric bit/resource budgets approved.
- **Document:** [71 — Exact Kinematics Arithmetic DAG & Intermediate Bit-Growth Proof](71-exact-kinematics-arithmetic-dag-and-intermediate-bit-growth-proof.md).
- **Source audit:** CPython 3.12 Fraction addition/multiplication/division uses GCD cross-cancellation and internal integer products; post-operation bit checks occur too late to prevent large intermediate allocation.
- **Symbolic result:** for normalized input numerator/denominator bit lengths ≤ B, conservative bounds are approximately 3B for final velocity, 5B for displacement, 6B for average velocity via s/T, and 3B for the equivalent u+aT/2 path.
- **Architecture recommendation:** a small budget-aware rational arithmetic layer must preflight every product/sum before allocation; exact nominal and interval/path-distance DAGs need separate budgets.
- **Important caveat:** cancellation can make a small final result after large intermediate products; budget the full DAG, not only final output size.
- **Implementation:** documentation only. No tests, dependencies, application code, database, merge or deployment changed.

### Batch 69 — Exact Unit Conversion, Rational Factor Growth & Canonicalization Order

- **Status:** IN_RESEARCH / DRAFT; D04 remains OPEN; no unit alias or conversion approved.
- **Document:** [72 — Exact Unit Conversion, Rational Factor Growth & Canonicalization Order](72-exact-unit-conversion-rational-factor-growth-and-canonicalization-order.md).
- **Core result:** source values must be dimension-checked, converted once to canonical SI using exact reduced rational factors, and accompanied by a conversion receipt.
- **Exact factor audit:** km/h = 5/18; international mi/h = 1397/3125; ft/s = 381/1250; km/h/s = 5/18 m/s²; km/h² = 1/12960 m/s².
- **Critical parser hazard:** km/h/s and km/h² share acceleration dimension but differ by a factor of 3600; they require distinct unit IDs and grammar productions.
- **Historical ambiguity:** international and U.S. survey mile/foot definitions must not be collapsed under an unqualified alias.
- **Resource integration:** conversion factor numerator/denominator bit lengths are included in the exact arithmetic DAG; cross-cancellation may reduce intermediate growth but must be checked before allocation.
- **Implementation:** documentation only. No tests, dependencies, application code, database, merge or deployment changed.

### Batch 70 — Kinematics Equation-Coverage Audit & D01 Input-Envelope Dependency

- **Status:** IN_RESEARCH / DRAFT; D01 and new owner decision D15 remain OPEN.
- **Document:** [73 — Kinematics Equation-Coverage Audit & D01 Input-Envelope Dependency](73-kinematics-equation-coverage-audit-and-d01-input-envelope-dependency.md).
- **Source audit:** current MindLoom handler accepts only `(u,a,t)ightarrow(v,s)`; a secondary NCTB Boi 2027 transcription describes an equation solver accepting any three of `u,v,a,t,s`.
- **Coverage result:** five standard kinematics quantities create ten possible three-known-variable combinations; some are singular/underdetermined and two require quadratic roots with possible multiple branches.
- **Oracle gap:** Fraction-only exact arithmetic does not exactly represent irrational roots; full any-three support needs algebraic-root or certified-interval verification.
- **Critical D01 correction:** the NCTB 1.5 km/s / 10 cm example is a valid wider-curriculum `(u,v,s)` exercise, but it is not a direct input case for the current `(u,a,t)` handler.
- **New owner decision:** D15 — first-slice equation coverage. Recommended staged solver; no “any three” claim until all branches are verified.
- **Implementation:** documentation only. No tests, dependencies, application code, database, merge or deployment changed.

### Batch 71 — NCTB Source Provenance Audit: Textbook Content vs Platform-Added Solver

- **Status:** IN_RESEARCH / DRAFT; D15 remains OPEN as a MindLoom product decision.
- **Document:** [74 — NCTB Source Provenance Audit: Textbook Content vs Platform-Added Solver](74-nctb-source-provenance-textbook-content-vs-platform-added-solver.md).
- **Critical correction:** NCTB Boi's “any three quantities” solver is a website-added interactive widget, not proven printed textbook text or an official NCTB requirement.
- **Answer provenance:** the NCTB Boi sample-question page explicitly says the displayed answers are the site's own; question stems remain candidate transcriptions pending official page-image verification.
- **2026 edition metadata:** third-party NCTB-MCP dataset points to the official 2026 NCTB Physics PDF (366 pages; Chapter 2 pp. 31–60; eight worked examples), but marks the chapter `verified=false`; use as locator only.
- **Source access:** official government-cloud download endpoint returned a server-side database connection-limit error during this audit; no PDF page image was verified.
- **Architecture impact:** D15 remains a product decision; staged solver recommendation is based on engineering verifiability, not curriculum compliance.
- **Implementation:** documentation only. No tests, dependencies, application code, database, merge or deployment changed.

### Batch 72 — Certified Quadratic Roots with Rational Arithmetic & Integer Square Roots

- **Status:** IN_RESEARCH / DRAFT; no root-isolation precision or resource budgets approved.
- **Document:** [75 — Certified Quadratic Roots with Rational Arithmetic & Integer Square Roots](75-certified-quadratic-roots-rational-arithmetic-and-integer-square-roots.md).
- **Core result:** Python 3.12 `math.isqrt` plus bounded rational arithmetic can classify quadratic discriminants and produce certified rational intervals without a symbolic-algebra dependency.
- **Method:** exact discriminant sign; rational-square detection; exact root-sign comparison; bounded dyadic/decimal square-root enclosure; refine until both interval endpoints round identically.
- **Safety:** never use float sqrt for existence/branch selection; never silently choose between two nonnegative roots; stop refinement at a measured bit/CPU budget.
- **D15 impact:** quadratic branches are design-feasible in standard library, but any-three support still requires algebraic-root evidence, ambiguity UX and independent tests.
- **Implementation:** documentation only. No tests, dependencies, application code, database, merge or deployment changed.

### Batch 73 — Quadratic Time-Branch Semantics, Turning Points & Distance/Displacement Separation

- **Status:** IN_RESEARCH / DRAFT; D16 proposed and OPEN.
- **Document:** [76 — Quadratic Time-Branch Semantics, Turning Points & Distance/Displacement Separation](76-quadratic-time-branch-semantics-turning-points-and-distance-displacement.md).
- **Core result:** a constant-acceleration problem can have two positive times for the same signed displacement; earliest-root selection is not universally correct.
- **Exact example:** u=10 m/s, a=−2 m/s², s=20 m gives t=5±√5 seconds; one crossing is before and one after the turning point.
- **Semantic correction:** at the later crossing, displacement is +20 m but path distance is 30 m. Keep `displacement_m` and `path_distance_m` separate.
- **Branch policy:** new D16 recommends using explicit learner constraints; if multiple admissible roots remain, show both and ask. Never let the LLM silently choose.
- **Piecewise motion:** acceleration changes must be represented as separate continuous segments, not averaged into one constant value.
- **Implementation:** documentation only. No tests, dependencies, application code, database, merge or deployment changed.

### Batch 74 — Piecewise Constant-Acceleration Segments, Continuity & Event Composition

- **Status:** IN_RESEARCH / DRAFT; D17 proposed and OPEN.
- **Document:** [77 — Piecewise Constant-Acceleration Segments, Continuity & Event Composition](77-piecewise-constant-acceleration-segments-continuity-and-event-composition.md).
- **Core result:** a bus acceleration-then-braking problem must be represented as separate constant-acceleration segments, not one averaged acceleration.
- **Exact candidate:** first segment: 400 s, +1/20 m/s², 4000 m, ending at 20 m/s; braking segment: 28 s, −5/7 m/s², 280 m; total 4280 m, stopping 20 m short of a 4300 m bus stand.
- **Architecture:** ordered segment composer with derived continuity, no gaps/overlaps, exact cumulative state, per-segment turning/path-distance checks and deduplicated target events.
- **D17:** piecewise support. Recommended exclude from narrow first slice; add a bounded composer as a later Physics capability.
- **Implementation:** documentation only. No tests, dependencies, application code, database, merge or deployment changed.

### Batch 75 — Piecewise Rational Denominator Invariants & Segment-Count Resource Bounds

- **Status:** IN_RESEARCH / DRAFT; smooth-denominator invariant proposed; no numeric budgets approved.
- **Document:** [78 — Piecewise Rational Denominator Invariants & Segment-Count Resource Bounds](78-piecewise-rational-denominator-invariants-and-segment-resource-bounds.md).
- **Core result:** decimal-only numeric input plus the current exact unit-factor candidates keeps nominal rational denominators 2/3/5-smooth.
- **Resource implication:** for nominal piecewise time/velocity/displacement, denominator growth can be bounded by maximum input prime exponents rather than multiplying every segment denominator; numerator growth is symbolically O(B+E+log n).
- **Preconditions:** no arbitrary slash fractions, no unit factor with unsupported denominator primes, exact normalization after every operation, and registry/parser version binding.
- **Critical exception:** turning-point path distance may introduce acceleration-numerator primes; target-event roots add algebraic interval costs. Keep nominal, path-distance and event-root budgets separate.
- **Implementation:** documentation only. No tests, dependencies, application code, database, merge or deployment changed.

### Batch 76 — Path-Distance Denominator Growth & Certified Fixed-Scale Aggregation

- **Status:** IN_RESEARCH / DRAFT; scale/precision/resource budgets remain unapproved.
- **Document:** [79 — Path-Distance Denominator Growth & Certified Fixed-Scale Aggregation](79-path-distance-denominator-growth-and-certified-fixed-scale-aggregation.md).
- **Core risk:** summing exact reversal path-distance fractions can accumulate distinct acceleration-numerator primes into a large common denominator.
- **Proposed method:** preserve each segment's exact rational distance; enclose each at a shared integer scale S using exact floor/ceiling division; accumulate integer lower/upper ticks.
- **Certified bound:** for m terms, aggregate width is at most m/S; display is accepted only when both interval endpoints round identically.
- **Architecture:** retain per-segment exact evidence and a certified aggregate interval; do not claim an exact rational total unless it is actually constructed and verified.
- **Implementation:** documentation only. No tests, dependencies, application code, database, merge or deployment changed.

### Batch 77 — Piecewise Target-Position Events, Root Ordering & Boundary Deduplication

- **Status:** IN_RESEARCH / DRAFT; event precision/resource budgets remain open.
- **Document:** [80 — Piecewise Target-Position Events, Root Ordering & Boundary Deduplication](80-piecewise-target-position-events-root-ordering-and-boundary-deduplication.md).
- **Core result:** each constant-acceleration segment has at most two point roots; a stationary segment at the target is an interval event, not infinitely many point records.
- **Algorithm:** solve in local segment time; filter exactly against segment bounds; translate to global time; deduplicate only exact shared-boundary events; classify direction from exact signs.
- **Safety:** overlapping coarse root intervals do not prove equality; refine or return NEEDS_REVIEW. Do not use rounded floats for event ordering or boundary matching.
- **Semantic rule:** target position/displacement queries are distinct from total path-distance queries.
- **Implementation:** documentation only. No tests, dependencies, application code, database, merge or deployment changed.

### Batch 78 — End-to-End Numeric Provenance & Semantic Quantity-Binding Audit

- **Status:** IN_RESEARCH / DRAFT; new owner decision D18 OPEN.
- **Document:** [81 — End-to-End Numeric Provenance & Semantic Quantity-Binding Audit](81-end-to-end-numeric-provenance-and-semantic-quantity-binding-audit.md).
- **Source audit:** traced API question → LLM JSON extraction → presence-only number grounding → float Physics handler → same-formula float validator → lesson context serialization.
- **Critical finding:** current grounding checks whether numbers appear somewhere in the question, not whether the right token was bound to the right field/unit. Scientific notation, grouped values, leading decimals and Unicode-minus signs are not reliably preserved.
- **Verification gap:** handler and validator use the same float payload/formulas; validator explicitly reports `independent_truth_verification=false`. LLM lesson prompt cannot restore decimal precision already lost.
- **Recommendation:** server tokenizes first; LLM proposes server-issued token IDs/roles only; server validates source spans, units, dimensions and semantics; exact QuantityEvidence is created.
- **D18:** numeric source binding/extraction trust. Recommended deterministic token-ID binding with clarification fallback.
- **Implementation:** documentation only. No tests, dependencies, application code, database, merge or deployment changed.

### Batch 79 — Bangla/English Numeric Lexeme Grammar, Locale Grouping & Unicode Sign Contract

- **Status:** IN_RESEARCH / DRAFT; D19 proposed and OPEN.
- **Document:** [82 — Bangla/English Numeric Lexeme Grammar, Locale Grouping & Unicode Sign Contract](82-bangla-english-numeric-lexeme-grammar-locale-grouping-and-unicode-sign-contract.md).
- **Source:** pinned Unicode CLDR 49 (released 2026-10-22), including Bangla locale data and Bengali numbering-system digits.
- **Locale result:** Bangla uses native Bengali digits and South Asian 3-2 grouping (#,##,##0.###); English uses 3-3 grouping (#,##0.###); decimal separator is period and group separator comma.
- **Parser design:** preserve original spans; narrow digit/sign normalization; validate grouping; keep scientific notation whole; separate numeric exponents from unit superscripts; store codepoint, UTF-8 and UTF-16 offsets.
- **Safety:** reject mixed-script tokens, invisible controls and ambiguous grouping; do not blindly strip commas or apply whole-question NFKC.
- **D19:** locale/mixed-script policy. Recommended controlled dual-profile acceptance with explicit grouping validation.
- **Implementation:** documentation only. No tests, dependencies, application code, database, merge or deployment changed.

### Batch 80 — Bangla/English Physics Semantic Lexicon, Unit Aliases & Deceleration Sign Semantics

- **Status:** IN_RESEARCH / DRAFT; D20 OPEN; D05 refined.
- **Document:** [83 — Bangla/English Physics Semantic Lexicon, Unit Aliases & Deceleration Sign Semantics](83-bangla-english-physics-semantic-lexicon-unit-aliases-and-deceleration-sign.md).
- **Sources:** Bangladesh Open University HSC Physics Unit 2; Bangladesh Teachers Portal; Unicode CLDR 49 Bangla unit data.
- **Core semantic result:** দ্রুতি/speed is scalar; বেগ/velocity is vector; দূরত্ব/distance is path length; সরণ/displacement is signed position change.
- **Terminology:** আদিবেগ/প্রাথমিক বেগ, শেষবেগ, ত্বরণ and সমমন্দন mapped as candidate aliases with source review.
- **Critical sign rule:** deceleration means acceleration opposite to velocity; it is not universally negative acceleration. Deceleration magnitude is nonnegative; signed a depends on velocity direction and axis.
- **Unit candidates:** CLDR provides Bangla display names for m/s, m/s², km/h, mph, seconds, minutes, gram and g-force; aliases remain subject to D04 review.
- **D20:** reviewed bilingual Physics lexicon and alias scope; recommendation B with strict semantic types and clarification on ambiguity.
- **Implementation:** documentation only. No tests, dependencies, application code, database, merge or deployment changed.

### Batch 81 — Bangla/English Kinematics Field-Binding Grammar & Ambiguity State Machine

- **Status:** IN_RESEARCH / DRAFT; D18/D20 review pending.
- **Document:** [84 — Bangla/English Kinematics Field-Binding Grammar & Ambiguity State Machine](84-bangla-english-kinematics-field-binding-grammar-and-ambiguity-state-machine.md).
- **Core result:** unit dimension alone cannot distinguish initial velocity, final velocity, speed or velocity; semantic role cues and temporal relations are required.
- **Binding design:** server-issued numeric/unit/semantic token IDs; deterministic bilingual cue rules; LLM may propose roles only; server validates exact spans, units, dimensions, signs and conflicts.
- **Safety:** deceleration phrase maps to nonnegative magnitude plus opposite-to-velocity relation; no automatic a<0. Distance/displacement and speed/velocity remain distinct types.
- **Ambiguity:** duplicate or conflicting field mappings trigger one concise clarification; no silent fallback to LLM numeric payload.
- **Implementation:** documentation only. No tests, dependencies, application code, database, merge or deployment changed.

### Batch 82 — Typed Physical Quantities, Dimensional Contracts & Capability Schema

- **Status:** IN_RESEARCH / DRAFT; D21 proposed and OPEN.
- **Document:** [85 — Typed Physical Quantities, Dimensional Contracts & Capability Schema](85-typed-physical-quantities-dimensional-contracts-and-capability-schema.md).
- **Source audit:** main EngineRegistry and DemandDrivenSubjectEngine declare required field names but not typed schemas; capability_catalog explicitly reports field_types=not_declared, output type=not_declared, resource_profile=unmeasured and timeout_policy=not_enforced.
- **Core design:** separate SI dimension vectors from semantic quantity kinds. Speed/velocity, distance/displacement, and deceleration/signed acceleration share dimensions but are not interchangeable.
- **Contract:** versioned CapabilityContract with typed inputs/outputs, accepted input sets, model assumptions, unit/parser/lexicon versions, axis/frame rules, numeric/resource budgets and independent verification policy.
- **Architecture:** preserve one broad Physics Subject Engine; kinematics and piecewise motion remain internal capabilities.
- **D21:** strict semantic typing; only explicit server-owned conversions with evidence are allowed.
- **Implementation:** documentation only. No tests, dependencies, application code, database, merge or deployment changed.

### Batch 83 — Independent Oracle Portfolio, Common-Mode Failure & Release Verification

- **Status:** IN_RESEARCH / DRAFT; D22 proposed and OPEN.
- **Document:** [86 — Independent Oracle Portfolio, Common-Mode Failure & Release Verification](86-independent-oracle-portfolio-common-mode-failure-and-release-verification.md).
- **Source finding:** current Physics handler and OutputValidator use the same float payload/formulas; validator explicitly says independent_truth_verification=false.
- **Verification model:** separate source-binding, unit, semantic schema, model-assumption, arithmetic, output-consistency, lesson-claim and resource evidence.
- **Forward-kernel oracle:** exact rational primary result plus independent trapezoidal/invariant checks and integer residual verification; optional SymPy/Decimal offline oracles, not required in production.
- **Release rule:** same-formula recomputation is INTERNAL_CROSS_CHECK, never ORACLE_VERIFIED. All mandatory dimensions and versions must pass.
- **D22:** independent oracle threshold; recommendation B.
- **Implementation:** documentation only. No tests, dependencies, application code, database, merge or deployment changed.

### Batch 84 — Decimal Precision, Significant Figures, Measurement Uncertainty & Rounding

- **Status:** IN_RESEARCH / DRAFT; D23 proposed and OPEN; D03/D09 refined.
- **Document:** [87 — Decimal Precision, Significant Figures, Measurement Uncertainty & Rounding](87-decimal-precision-significant-figures-measurement-uncertainty-and-rounding.md).
- **Core distinction:** exact nominal value, lexical precision, measurement uncertainty and numerical/display error are separate data layers.
- **Key rule:** preserve 1.2 versus 1.20 metadata; do not infer ±half the last digit for every decimal; exact unit conversions do not limit significant figures.
- **Measurement mode:** explicit uncertainty uses typed uncertainty and NIST sensitivity/covariance propagation; idealized textbook values do not receive fabricated uncertainty.
- **Rounding:** retain exact values internally and round once for display; with uncertainty, align reported value to uncertainty precision under the chosen standard.
- **D23:** preserve exact nominal value plus lexical precision; attach uncertainty only when explicit or justified by a reviewed convention.
- **Implementation:** documentation only. No tests, dependencies, application code, database, merge or deployment changed.

### Batch 85 — Constant, Average & Instantaneous Acceleration: Model-Validity Gate

- **Status:** IN_RESEARCH / DRAFT; D24 proposed and OPEN; doc 85 typed quantity schema extended.
- **Document:** [88 — Constant, Average & Instantaneous Acceleration: Model-Validity Gate](88-constant-average-instantaneous-acceleration-model-validity-gate.md).
- **Core result:** average acceleration Δv/Δt does not determine displacement; constant-a equations require constant acceleration over the interval.
- **Counterexample:** same u=0, v=10 m/s and T=5 s gives average acceleration 2 m/s², but constant acceleration yields 25 m displacement while accelerate-then-coast yields 45 m.
- **Typed model:** constant, average, instantaneous, piecewise, time-varying and unknown acceleration are distinct semantic kinds despite sharing L/T² dimension.
- **Dispatch:** average-a-only may determine endpoint velocity; displacement is blocked without a profile. Piecewise/time-varying motion routes separately.
- **D24:** explicit or reviewed curriculum-profile constant-a assumption; otherwise ask or label conditional.
- **Implementation:** documentation only. No tests, dependencies, application code, database, merge or deployment changed.

### Batch 86 — Reference Frames, Coordinate Axes, Dimensionality & Newtonian Validity Gate

- **Status:** IN_RESEARCH / DRAFT; D25 proposed and OPEN.
- **Document:** [89 — Reference Frames, Coordinate Axes, Dimensionality & Newtonian Validity Gate](89-reference-frames-coordinate-axes-dimensionality-and-newtonian-validity-gate.md).
- **Core result:** position/velocity depend on reference frame; signed components depend on a fixed axis; the first solver is one-dimensional and non-relativistic.
- **Relative motion:** constant-velocity frame shifts change velocity but not acceleration; accelerating/rotating frames require separate treatment.
- **Scope gate:** projectile, curved-path, rotational, non-inertial and relativistic problems cannot silently enter the 1D scalar handler.
- **Safety:** no arbitrary fraction-of-c cutoff; any future classical/relativistic threshold must derive from an approved approximation/error profile.
- **D25:** first-slice frame/axis/regime policy; recommendation A.
- **Implementation:** documentation only. No tests, dependencies, application code, database, merge or deployment changed.

### Batch 87 — Ten-Combination Kinematics Solver Matrix, Degeneracy & Staged Capability Release

- **Status:** IN_RESEARCH / DRAFT; D15 remains OPEN; D15 decision brief refined.
- **Document:** [90 — Ten-Combination Kinematics Solver Matrix, Degeneracy & Staged Capability Release](90-ten-combination-kinematics-solver-matrix-degeneracy-and-staged-release.md).
- **Core result:** all ten (u,v,a,t,s) triples are only valid under a one-dimensional constant-acceleration model with consistent frame/axis.
- **Critical distinction:** average acceleration can determine endpoint velocity, but does not determine displacement without a velocity-time profile.
- **Branches:** only (u,a,s) and (v,a,s) require quadratic time roots; all nonnegative roots must be preserved unless learner intent selects one.
- **Staging:** forward kernel → definition-only average-a capabilities → unique non-quadratic combinations → singular/quadratic branches.
- **Implementation:** documentation only. No tests, dependencies, application code, database, merge or deployment changed.

### Batch 88 — NCTB Physics Edition Provenance, OCR Status & Curriculum-Claim Confidence Audit

- **Status:** IN_RESEARCH / DRAFT; D26 proposed and OPEN; docs 73/90 corrected.
- **Document:** [91 — NCTB Physics Edition Provenance, OCR Status & Curriculum-Claim Confidence Audit](91-nctb-physics-edition-provenance-ocr-and-curriculum-claim-confidence-audit.md).
- **Critical correction:** the secondary page labelled “NCTB 2027” is not verified against an official 2027 PDF; the official file metadata inspected identifies the 2026 Physics edition.
- **Source evidence:** official NCTB listing URL, 2026 PDF file name, SHA-256, 366 pages, scanned/no text layer; OCR dataset reports zero human-verified items.
- **Curriculum confidence:** “any three quantities” and the high-deceleration example remain secondary-transcription leads, not verified NCTB requirements.
- **D15/D01:** algebraic solver research remains valid mathematically, but NCTB curriculum attribution and high-deceleration range evidence remain pending.
- **D26:** official PDF plus named human page-image verification required for verified curriculum claims.
- **Implementation:** documentation only. No tests, dependencies, application code, database, merge or deployment changed.

### Batch 89 — Kinematics Source-Discrepancy, Cross-Edition & Numerical-Consistency Audit

- **Status:** IN_RESEARCH / DRAFT; car-braking example marked SOURCE_CONFLICT; official 2026 page-image review remains outstanding.
- **Document:** [92 — Kinematics Source-Discrepancy, Cross-Edition & Numerical-Consistency Audit](92-kinematics-source-discrepancy-cross-edition-and-numeric-consistency-audit.md).
- **Finding 1:** two searchable legacy 2018 PDF transcriptions disagree on the braking-equation denominator: 60 s versus 300 s; the stated five-minute duration and reported -0.089 m/s² agree with 300 s.
- **Finding 2:** the stated 1 mile = 1600 m conversion yields 26.667 m/s, not the intermediate 26.8 m/s; 26.8 m/s matches the exact international mile rounded.
- **Edition control:** legacy 2018 searchable text is historical comparison only; the 2026 official PDF remains scanned/OCR-derived and unverified at page-image level.
- **Bullet example:** the 1.5 km/s, 10 cm constant-acceleration arithmetic is independently reproducible, but its 2026 curriculum attribution is unverified.
- **D01/D15/D26:** remain OPEN; no owner decision or gold-corpus promotion.
- **Implementation:** documentation only. No tests, dependencies, application code, database, merge or deployment changed.

### Batch 90 — NCTB 2026 Physics Chapter 2 Bilingual Page-Pointer Reconciliation & Human Review Queue

- **Status:** IN_RESEARCH / DRAFT; metadata reconciliation complete; official page-image review outstanding.
- **Document:** [93 — NCTB 2026 Physics Chapter 2 Bilingual Page-Pointer Reconciliation & Human Review Queue](93-nctb-2026-physics-chapter2-bilingual-page-pointer-review-queue.md).
- **Finding:** Bangla and English editions have different printed-page offsets; both use PDF page = printed page + 5.
- **Coverage:** all eight worked-example pointers are mapped in both languages; every one remains verified=false and agent_checked=false.
- **Bilingual gap:** topic 2.6 Acceleration has concept_key_checked=false in both datasets; other chapter 2 topics are marked cross-language checked, but still not human-verified.
- **Review queue:** exact Bangla/English PDF pages for speed/velocity, acceleration, equations of motion and falling-body examples are listed.
- **Metadata caution:** manifest version 0.3.0 and per-book JSON version 0.1.0 differ; pin repository commit and book-file SHA-256.
- **Implementation:** documentation only. No tests, dependencies, application code, database, merge or deployment changed.

### Batch 91 — NCTB Curriculum Human-Review Pipeline Integrity & Verification-State Audit

- **Status:** IN_RESEARCH / DRAFT; static source audit complete; no external scripts/tests executed.
- **Document:** [94 — NCTB Curriculum Human-Review Pipeline Integrity & Verification-State Audit](94-nctb-human-review-pipeline-integrity-and-verification-state-audit.md).
- **Critical finding:** review.py does not emit item-level CSV rows for worked examples or exercise records; it aggregates their page pointers/counts into chapter rows.
- **Critical finding:** apply_review.py does not enforce the documented verdict allowlist; unexpected values can take the verification path.
- **Critical finding:** fix with unsupported/empty correction can still set verified=true and clear flags.
- **Additional gaps:** unmatched IDs silently no-op; reviewer identity is an unauthenticated string; review packets lack source/page-image hashes; schema permits verified=true with null reviewer/time; no review-script tests were found in the inspected test tree.
- **MindLoom policy:** do not treat the external verified boolean as a complete curriculum evidence certificate.
- **Implementation:** documentation only. No external repo or MindLoom code/tests/dependencies/database changed; no merge or deployment.

### Batch 92 — Bangladesh NCTB Content Rights, Educational Exceptions & AI Ingestion Risk Audit

- **Status:** IN_RESEARCH / DRAFT; statutory and secondary-source research complete; no legal opinion or licence obtained.
- **Document:** [95 — Bangladesh NCTB Content Rights, Educational Exceptions & AI Ingestion Risk Audit](95-bangladesh-nctb-content-rights-educational-exceptions-and-ai-ingestion-risk-audit.md).
- **Finding:** free NCTB PDF distribution is not, by itself, a reuse licence; the dataset records “All rights reserved by the Publisher”.
- **Current law:** Copyright Act 2023 covers electronic reproduction/storage, translation/adaptation and retrievable digital publication; section 70 depends on rules and is not a blanket fair-use clause.
- **AI/TDM:** 2026 DFDL analysis reports no dedicated TDM exception or express AI-training permission; no Bangladesh court ruling on AI training was identified.
- **Product gate:** proposed block on full OCR/page-image persistence, full-text embeddings/RAG and model training until written permission or counsel-approved legal basis; prefer original explanations and minimal source locators.
- **Accessibility:** section 70(2) is a narrow accessible-format exception with non-profit, cost and anti-commercialisation conditions; do not generalise it.
- **Implementation:** documentation only. No code, tests, dependencies, database, merge or deployment changed.

### Batch 93 — Copyright Act 2023 Section 70 & Copyright Rules 2006 Implementing-Rule Crosswalk

- **Status:** IN_RESEARCH / DRAFT; rule text inspected; legal compatibility unresolved.
- **Document:** [96 — Section 70 & Copyright Rules 2006 Implementing-Rule Crosswalk](96-section70-copyright-rules-2006-implementing-rule-crosswalk.md).
- **Finding:** the 2006 Rules were made under the repealed 2000 Act and define “the Act” as the 2000 Act; their searchable text contains no explicit educational/research/TDM exception or section 70 reference.
- **Status conflict:** WIPO Lex and Copyright Office list/use the 2006 Rules with the 2023 Act; Chambers 2026 says no new rules have been enacted. This does not explain the section 70(1) mapping.
- **Decision:** section 70(1) must not be treated as blanket educational permission until the exact operative rule is identified by counsel/Copyright Office.
- **Product gate:** keep full NCTB OCR, embeddings/RAG, translation, public display and model training blocked absent operation-specific permission/legal approval.
- **Implementation:** documentation only. No code, tests, dependencies, database, merge or deployment changed.

### Batch 94 — NCTB Textbook Copyright Chain-of-Title: 1983 Ordinance, 2018 Act & 2023 Copyright Act

- **Status:** IN_RESEARCH / DRAFT; statutory chain mapped; author/publisher contracts not obtained.
- **Document:** [97 — NCTB Textbook Copyright Chain-of-Title](97-nctb-textbook-copyright-chain-of-title-1983-2018-2023-audit.md).
- **Finding:** 1983 Ordinance section 15(2) expressly vested copyright of Board-published textbooks in the Board; the 2018 Act repealed it and section 16(2) refers to book covers, while section 22(2)(b) transfers pre-existing IP to the new Board.
- **Post-2018 ownership:** 2023 Copyright Act first-owner/government-work rules may apply because NCTB is a statutory body under Government control; exact legal owner and contract effects remain unresolved.
- **Product gate:** require chain-of-title and operation-specific licence from the actual owner; do not infer post-2018 ownership from the repealed 1983 clause.
- **Implementation:** documentation only. No code, tests, dependencies, database, merge or deployment changed.

### Batch 95 — NCTB Rights-Evidence Acquisition, Registry Verification & Permission Workflow

- **Status:** IN_RESEARCH / DRAFT; public procedures identified; no request sent and no rights evidence obtained.
- **Document:** [98 — NCTB Rights-Evidence Acquisition, Registry Verification & Permission Workflow](98-nctb-rights-evidence-acquisition-registry-verification-and-permission-workflow.md).
- **Official routes:** NCTB Member (Textbook) contact; Bangladesh Copyright Office Registrar and register-information service.
- **Registry caution:** copyright registration is not mandatory; no register entry does not mean no copyright. A register extract is evidence, not a licence.
- **Request scope:** actual rightsholder, contributor contracts, assignments, publisher/translation/image rights, signatory authority, and separate permission for OCR, storage, embeddings, RAG, provider processing, translation, display, accessibility and training.
- **Status:** no letter sent, no response received, no licence obtained. Full-text NCTB operations remain blocked.
- **Implementation:** documentation only; no code, tests, dependencies, database, merge or deployment changed.

### Batch 96 — NCTB Chain-of-Title Records: RTI Request Route & Disclosure Limits

- **Status:** IN_RESEARCH / DRAFT; public-record procedure mapped; no request submitted.
- **Document:** [99 — NCTB Chain-of-Title Records: RTI Request Route & Disclosure Limits](99-nctb-rti-chain-of-title-records-and-disclosure-limits.md).
- **Finding:** NCTB is a statutory-body Authority under the RTI Act; contracts and electronic records fall within “information”.
- **Limits:** section 7(d) may protect third-party IP/commercial secrets; section 9(9) requires reasonably separable non-exempt portions to be provided.
- **Process:** 20 working days (30 if multiple units), then appeal/Information Commission routes; applicant must be a Bangladeshi citizen.
- **Request scope:** redacted author/translator/illustrator/publisher rights clauses, registration/assignment records, digital rights policy and authorised licensor; not full textbook content.
- **Status:** no RTI request, email or communication sent; no records received.
- **Implementation:** documentation only; no code/tests/dependencies/database/merge/deployment changed.

### Batch 97 — Copyright-Safe Independent Curriculum Authoring & Clean-Room Lesson Pipeline

- **Status:** IN_RESEARCH / DRAFT; international principles and Bangladesh-law cross-check complete; legal review required.
- **Document:** [100 — Copyright-Safe Independent Curriculum Authoring](100-copyright-safe-independent-curriculum-authoring-clean-room-pipeline.md).
- **Finding:** TRIPS Article 9(2) distinguishes expression from ideas/methods/mathematical concepts; Article 10(2) separately protects original selection/arrangement of compilations.
- **Architecture:** separate source locator, factual claim, and original lesson artifact; use authorised source review, minimal fact extraction, expression quarantine, independent authoring, oracle verification and rights review.
- **Critical caveat:** original final lessons do not automatically legalise unlicensed OCR, storage, embeddings or prompt processing.
- **NCTB application:** preserve only minimal locators pending rights review; build original kinematics explanations/examples/diagrams from general scientific principles.
- **Implementation:** documentation only; no code, tests, dependencies, database, merge or deployment changed.

### Batch 98 — Architecture Responsibility & Status Reconciliation Update Through Batch 97

- **Status:** IN_RESEARCH / DRAFT; owner approval pending.
- **Document:** [101 — Architecture Responsibility & Status Reconciliation Update Through Batch 97](101-architecture-responsibility-and-status-reconciliation-through-batch97.md).
- **Status correction:** master plan/README now reflect the research history through Batch 97; plan version 5.5.
- **Roadmap correction:** architecture workstream phases are no longer labelled “batches”; existing document paths are corrected and future documents are marked not yet authored.
- **Rights governance:** proposed G20 source-rights/operation-permission gate is assigned to existing Shared Knowledge and Governance Control Plane responsibilities; D14 is added to the owner decision brief.
- **Evidence distinction:** G14 user authorization, G15 factual provenance/claim semantics and G20 legal source-use permission are separate gates.
- **Source freshness:** current main branch source delta remains to be re-audited before implementation.
- **Link integrity:** four stale kinematics paths were corrected; README local Markdown links now resolve.
- **Branch diff:** changes are confined to architecture/ and docs/; no application source/tests/dependencies/database migrations changed.
- **Implementation:** documentation only. No application code, tests, dependencies, database, merge or deployment changed.

- [Numeric Lexer Adversarial Grammar & Exact-Value Policy](61-numeric-lexer-adversarial-and-exact-value-policy.md) — locale/script threat model, grouping/scientific notation, Unicode signs, exact rational conversion, significant figures and parser resource bounds.

- [Numeric Evidence Cross-Document Consistency Audit](62-numeric-evidence-cross-document-consistency-audit.md) — reconciles canonical QuantityEvidence names, unit allowlist, locale grammar, precision, semantic sign rules and open owner decisions.

- [102 — Current Main Source-Drift Audit (Batch 99)](102-current-main-source-drift-audit-batch99.md) — compares historical main baseline with current main; reviews adapter metadata, dependency CI, Chemistry target parity, voice ownership and remaining queue/rate-limit risks.

- [103 — Explicit Capability Adapter Binding Contract (Batch 100)](103-explicit-capability-adapter-binding-contract-batch100.md) — replaces bytecode-inferred adapter identity with explicit stable metadata, dependency/fallback contracts and separated CI evidence.

- [104 — Durable Voice Queue & Free-Tier Execution Architecture (Batch 101)](104-durable-voice-queue-free-tier-architecture-batch101.md) — evaluates Supabase pgmq, Render worker costs, visibility leases, idempotency, polling quota and bounded $0 transitional topology.

- [105 — Supabase Queue Eligibility & Voice Schema Evidence Pack (Batch 102)](105-supabase-queue-eligibility-and-voice-schema-evidence-batch102.md) — read-only queries for Postgres/pgmq availability, queue RLS/grants, voice job schema, storage buckets and database headroom.

- [106 — Voice Job Polling Quota Collision (Batch 103)](106-voice-job-polling-quota-collision-batch103.md) — finds the fixed 800 ms frontend poll loop consumes the same 30/min + 300/day bucket as synthesis and can fail long jobs prematurely.

- [107 — Piper Model Supply-Chain & Cache Audit (Batch 104)](107-piper-model-supply-chain-and-cache-audit-batch104.md) — mutable Hugging Face main URLs, missing SHA-256, cache-key mismatch, unbounded cache/locks and synthesis memory amplification.

- [108 — TTS Provider Cost, Alignment & Bengali Coverage Audit (Batch 105)](108-tts-provider-cost-alignment-and-bengali-coverage-batch105.md) — audits Piper, Edge-TTS and Gemini 3.8; identifies paid Gemini, opt-in configuration, exact alignment gaps and default free-tier routing.

- [109 — Bengali Piper Voice Profile & Alignment Audit (Batch 106)](109-bengali-piper-voice-profile-and-alignment-audit-batch106.md) — audits 16-speaker model, model-card vs code noise settings, speaker selection and greedy phoneme-to-word alignment risks.

- [110 — Voice-to-Board Word Synchronization Contract Audit (Batch 107)](110-voice-to-board-word-synchronization-contract-audit-batch107.md) — shows board writing is segment-duration/character-progress based, not a spoken-word-to-symbol mapping; proposes explicit reveal events and per-boundary provenance.

- [111 — Accessible Live Regions & Bilingual Voice Audit (Batch 108)](111-accessible-live-regions-bilingual-voice-audit-batch108.md) — identifies duplicate live-region announcements, incomplete menu keyboard semantics, single-language routing for mixed Bangla-English text and reduced-motion gaps.

- [112 — Language-Aware Pronunciation Normalization & Source Alignment Audit (Batch 109)](112-language-aware-pronunciation-normalization-and-source-alignment-batch109.md) — identifies global Bengali symbol replacement in English narration, short/long provider inconsistency and missing source-to-speech token mapping.

- [113 — Teaching Sequence Schema-to-Runtime Conformance Audit (Batch 110)](113-teaching-sequence-schema-to-runtime-conformance-batch110.md) — identifies prompt/validator count mismatch, pronounce+explain phase collapse and missing semantic word-to-board mapping.

- [114 — Lesson Claim Verification & Release-Gate Audit (Batch 111)](114-lesson-claim-verification-and-release-gate-audit-batch111.md) — finds ClaimEvidenceAuditor is standalone/not invoked by lesson generation; current source grounding is lexical heuristic and unverified status is not surfaced in UI.

- [115 — 25-Subject Engine Topology & Capability Coverage Audit (Batch 112)](115-25-subject-engine-topology-and-capability-coverage-batch112.md) — reconciles 25 dedicated factories, 14 direct engines, 11 shared-helper wrappers, 58 domain capabilities and 50 inherited retrieval declarations.

- [116 — Lesson API Capability Reachability & Validator Parity Audit (Batch 113)](116-lesson-api-capability-reachability-and-validator-parity-batch113.md) — finds 22/27 direct capabilities in QuestionRouter, 0/31 shared helpers routable, explicit-subject override to domain_query and incomplete output-validator allowlist.

- [117 — Complete 58-Capability Lesson-Route Reachability Matrix (Batch 114)](117-complete-58-capability-reachability-matrix-batch114.md) — itemizes all 27 direct and 31 shared-helper entries against router and output-validator support.

- [118 — Canonical Capability Manifest & Generated Routing Contract (Batch 115)](118-canonical-capability-manifest-and-generated-routing-contract-batch115.md) — defines one versioned manifest to generate router, planner, validator, dependency and test contracts.

- [119 — Shared Helper Input Schemas, Bounds & Resource Audit (Batch 116)](119-shared-helper-input-schemas-bounds-and-resource-audit-batch116.md) — maps all 31 helper fields/types/bounds and finds a critical 100M-cell worst-case crosstab output risk.

- [120 — Direct 27 Capability Input Schema, Dependency & Resource Audit (Batch 117)](120-direct-capability-input-schema-dependency-resource-audit-batch117.md) — maps all 27 direct handlers and identifies ChemPy bound bypass, 10M-value hypothesis-test path, spaCy request model loading and schema mismatches.

- [121 — Canonical Typed Capability Schema Contract & Admission Preflight Design (Batch 118)](121-canonical-typed-capability-schema-contract-and-preflight-design-batch118.md) — confirms that current CapabilitySpec/EngineRegistry/catalog only validate key presence, not typed inputs/outputs; identifies field-name/default/union mismatches and defines the CCM, strict JSON/Pydantic/JSON Schema preflight and generated CI gates.

- [122 — Main-Branch Route/Client Compatibility & Two-Capability Schema Pilot Audit (Batch 119)](122-main-branch-route-client-compatibility-and-schema-pilot-audit-batch119.md) — audits main commit 56bb17c, confirms the UI sends only question/subject, identifies explicit-subject override of direct calculators, and defines shadow-only pilots for linear kinematics and base conversion.

- [123 — Complete Execution Call-Site, Bypass & Two-Pilot Contract Crosswalk (Batch 120)](123-execution-callsite-bypass-and-two-pilot-schema-crosswalk-batch120.md) — maps subject/shared execution boundaries, direct-call bypasses and draft schemas for linear kinematics/base conversion; flags arbitrary-precision JSON output interoperability.

- [124 — Raw HTTP/JSON Parser Boundary & Manifest Digest Propagation Audit (Batch 121)](124-raw-http-json-parser-and-manifest-digest-propagation-audit-batch121.md) — confirms default JSON parser behavior, missing body-byte/duplicate-key/non-finite rejection, FastAPI version gate and where the manifest digest currently stops.

- [125 — Strict JSON Boundary, CCM Digest Envelope & Admission Receipt Architecture (Batch 122)](125-strict-json-boundary-ccm-digest-and-admission-receipt-architecture-batch122.md) — specifies ASGI byte limiting, strict JSON parsing, immutable CCM/payload identity and server-owned validation/admission/execution/release receipts.

- [126 — Shadow Schema Telemetry, CI Gates & Target-Runtime Test Matrix (Batch 123)](126-schema-shadow-telemetry-ci-gates-and-target-runtime-test-matrix-batch123.md) — audits existing workflows and tests; defines offline shadow validation, privacy-minimized telemetry, Python 3.12 parity and required CI gates.

- [127 — Deterministic Lesson API Route Tests & Explicit Subject Selection Policy (Batch 124)](127-deterministic-lesson-api-route-tests-and-explicit-subject-selection-policy-batch124.md) — defines FakeAI/TestClient end-to-end tests and a CCM-based policy to preserve valid same-subject capabilities without allowing cross-subject execution.

- [128 — Complete 58-Capability Contract Parity & Schema Migration Baseline (Batch 125)](128-complete-58-capability-contract-parity-and-schema-migration-baseline-batch125.md) — consolidates all 27 direct + 31 shared helper IDs, typed input/output schema gaps, route/validator parity, field conflicts and migration states.

- [129 — Source-Derived Success Output Shape Inventory for All 58 Capabilities (Batch 126)](129-source-derived-success-output-shape-inventory-for-58-capabilities-batch126.md) — extracts success keys and nested shapes from all 58 handlers; flags solver-dependent unions, nullable outputs, raw-input echo and output amplification.

- [130 — Two-Pilot Canonical Capability Manifest Records & Schema Adapter Design (Batch 127)](130-two-pilot-canonical-capability-manifest-records-and-schema-adapter-design-batch127.md) — drafts complete CCM records for linear kinematics and base conversion, including schema versions, adapter mapping, nullable outputs and exact arbitrary-precision output ceilings.

- [131 — Two-Pilot Source-to-Schema Acceptance Fixtures & Cross-Language Digest Vectors (Batch 128)](131-two-pilot-source-schema-acceptance-fixtures-and-cross-language-digest-vectors-batch128.md) — specifies exact positive/negative/boundary fixtures for both pilots and seven RFC 8785 canonical JSON/SHA-256 golden vectors.

- [132 — CCM Artifact Layout, Deterministic Generation, Schema Parity Gates & Python Lock Strategy (Batch 129)](132-ccm-artifact-layout-deterministic-generation-schema-parity-and-python-lock-strategy-batch129.md) — proposes a single JSON CCM source, generated Pydantic/JSON Schema, static adapter registry, JCS digests, source-parity CI and Python 3.12 hash-locked dependencies.

- [133 — Pilot Validation Rule IDs, Canonical Error Taxonomy & Failure Mapping (Batch 130)](133-pilot-validation-rule-ids-canonical-error-taxonomy-and-failure-mapping-batch130.md) — reuses the canonical QuantityEvidence, kinematics rule IDs, ExecutionResult and release states; adds only ICT-specific rules and stable failure codes for the two pilots.

- [134 — Per-Capability Schema Migration, Rollback, Shadow Telemetry & Approval Gates (Batch 131)](134-per-capability-schema-migration-rollback-shadow-telemetry-and-approval-gates-batch131.md) — defines staged rollout, per-capability kill switches, privacy-minimized telemetry, safe rollback and owner approval gates.

- [135 — Architecture Consistency Audit, Namespaced Decision Register & Pre-Implementation Gate (Batch 132)](135-architecture-consistency-audit-namespaced-decision-register-and-preimplementation-gate-batch132.md) — reconciles canonical sources, schema/output contracts, error/release states, namespaced decisions and the implementation approval checklist.
- [136 — Two-Pilot Pydantic Source-Parity Audit & File-Level Implementation Plan](136-two-pilot-pydantic-source-parity-and-file-level-implementation-plan-batch133.md) — exact source comparison for kinematics/base conversion, strict validation semantics, CPython 3.12 big-integer serialization risk, and approval-gated implementation sequence.
- [137 — Pilot Output Consumer Call-Graph & Staged PR Acceptance Plan](137-pilot-output-consumer-callgraph-and-staged-pr-acceptance-plan-batch134.md) — full handler→validator→teacher-context→API→frontend trace, silent large-result loss, common-mode checks and separate PR gates.
- [138 — Consolidated Pilot Owner Decision Brief & PR-0 Freeze Checklist](138-consolidated-pilot-owner-decision-brief-and-pr0-freeze-checklist-batch135.md) — D01–D26 and CCM decisions, exact numeric-evidence/Pydantic boundary, ICT output choices and explicit pre-implementation gate.
- [139 — Pilot Decision-to-Source Traceability & Rollback Evidence Matrix](139-pilot-owner-decision-source-traceability-and-rollback-evidence-matrix-batch136.md) — D01–D26, ICT-01–09 and CCM decision mappings to current enforcement points, independent evidence, PR gates and rollback triggers.
- [140 — Numeric Lexer & QuantityEvidence Reachability Audit](140-numeric-lexer-quantity-evidence-reachability-and-exact-token-corpus-batch137.md) — current regex/presence-grounding gaps, missing source modules, canonical token→field→unit pipeline and exact-token acceptance corpus.
- [141 — D04/D19/D20 CLDR/BIPM/NIST Locale & Unit Profile](141-d04-d19-d20-cldr-bipm-nist-locale-and-unit-profile-batch138.md) — Bangla default/native numbering correction, exact kinematics unit factors, SI syntax collisions and approval-ready locale/unit profiles.
- [142 — Kinematics Unit/Alias Collision Register & NCTB Term-Review Queue](142-collision-tested-kinematics-unit-alias-table-and-nctb-term-review-queue-batch139.md) — candidate exact-rational units, alias classes, collision outcomes and page-targeted Bangla/English textbook review records.
- [143 — NCTB Official Page Verification, Statutory Rights Correction & AI Licence Gate](143-nctb-official-page-verification-statutory-rights-correction-and-ai-licence-gate-batch140.md) — correct NCTB Act 2018 s16(2), distinguish Board-published/approved works, classify 2026 Copyright Rules as preliminary draft, and define rights-safe page review/licensing.
- [144 — NCTB Rights Cross-Document Consistency Audit](144-nctb-rights-cross-document-consistency-audit-batch141.md) — verifies the s16(2) correction across all NCTB rights documents, separates Board-published from Board-approved works, and confirms 2026 Rules remain a preliminary draft.
- [145 — NCTB 2026 Metadata Provenance & OCR/Page-Pointer Audit](145-nctb-2026-metadata-provenance-ocr-and-bilingual-page-pointer-audit-batch142.md) — verifies third-party manifest review states, 0 human-verified Physics topics, bilingual page offsets, PDF hash provenance and metadata/text rights separation.
- [146 — NCTB Source-Tier & Bangla Physics Lexicon Claim-State Audit](146-nctb-source-tier-rights-state-and-bangla-physics-lexicon-claim-audit-batch143.md) — separates official NCTB evidence, BOU/Teachers Portal corroboration, CLDR display data, third-party OCR/transcriptions and unverified claims.
- [147 — Curriculum Source Evidence Registry & Claim-State Machine](147-curriculum-source-evidence-registry-schema-and-claim-state-machine-batch144.md) — immutable source/page/claim/term/unit/rights records, orthogonal verification dimensions and guarded no-OCR/no-LLM promotion transitions.
- [148 — Curriculum Evidence Registry Threat Model](148-curriculum-evidence-registry-threat-model-and-source-acquisition-security-batch145.md) — SSRF, malicious PDF/OCR, indirect prompt injection, Unicode confusables, reviewer abuse, replay, rights misuse and provenance controls.

- [149 — Curriculum Evidence Registry Runtime Integration Audit (Batch 146)](149-curriculum-evidence-registry-runtime-integration-audit-batch146.md) — compares the canonical registry design with current RAG, PDF/OCR, API and Supabase migration sources; defines a safe adapter and additive migration boundary.

- [150 — Curriculum Evidence Registry Relational Model & Transition Design (Batch 147)](150-curriculum-evidence-registry-relational-model-and-transition-design-batch147.md) — normalized entities, source/blob identity, rights operations, reviewer grants, atomic transitions, RAG outbox and migration dependency graph.

- [151 — Supabase Migration Security & Reviewer Identity Boundary (Batch 148)](151-supabase-migration-security-and-reviewer-identity-boundary-batch148.md) — audits all nine committed migrations, default-privilege gaps, private-schema pattern, RPC ACLs and human reviewer identity requirements.

- [152 — Curriculum Registry Database Test Architecture (Batch 149)](152-curriculum-registry-database-test-architecture-and-security-acceptance-batch149.md) — pgTAP/schema/RLS/function ACL/reviewer separation/replay/concurrency/rights/outbox/Storage test matrix; no tests written or run.

- [153 — Shared RAG Runtime Durability & Ingestion Reachability Audit (Batch 150)](153-shared-rag-runtime-durability-and-ingestion-reachability-audit-batch150.md) — confirms the Render Free blueprint has ephemeral local storage, traces all 25 subject-engine retrieval paths, and distinguishes reachable retrieval code from durable production ingestion.


- [154 — Supabase Free-Tier & R2 Durable Storage Feasibility Assessment (Batch 151)](154-supabase-free-tier-and-r2-durable-storage-assessment-batch151.md) — compares current Supabase Free quotas, inactivity pause, backup gaps and Cloudflare R2 free allowance; defines source-of-truth/object-store separation and live inspection gates.

- [155 — RAG Ingestion, Storage Ownership & API Boundary Audit (Batch 152)](155-rag-ingestion-storage-ownership-and-api-boundary-audit-batch152.md) — traces all 11 FastAPI routes and Supabase REST calls, distinguishes local SQLite/PDF/repository ingestion from production upload, and identifies reviewer identity, tenant, binary retention and review-state integrity gaps.

- [156 — Read-Only Supabase Project Inventory & Quota Verification Protocol (Batch 153)](156-read-only-supabase-project-inventory-protocol-batch153.md) — defines project identity gates and SELECT-only SQL for database size, RLS, policies, ACLs, Storage bucket aggregates and backup metadata; no live query executed.

- [157 — R2 Presigned Upload Threat & Free-Quota Admission Review (Batch 154)](157-r2-presigned-upload-threat-and-free-quota-admission-review-batch154.md) — documents reusable bearer URLs, R2 upload limits, missing documented size-range policy for presigned PUT, staging/final promotion, quota guards and acceptance tests.

- [158 — R2 Retention, Versioning, Lifecycle & Recovery Audit (Batch 155)](158-r2-retention-versioning-lifecycle-and-recovery-audit-batch155.md) — documents unsupported S3 versioning/Object Lock, Cloudflare-specific Bucket Lock, lifecycle replacement hazards, incomplete multipart cleanup, cache consistency and independent backup requirements.

- [159 — R2 Credential Delegation & Least-Privilege Security Audit (Batch 156)](159-r2-credential-delegation-and-least-privilege-security-audit-batch156.md) — compares account/user tokens, bucket-scoped permissions, short-lived exact-object credentials, PutObject-only action scoping, token rotation and R2 activation prerequisites.

- [160 — Cloudflare Worker Streaming Ingress & R2 Binding Feasibility (Batch 157)](160-cloudflare-worker-streaming-ingress-and-r2-binding-feasibility-batch157.md) — evaluates streamed Worker-to-R2 binding uploads, known Content-Length requirements, 100 MB domain limit, 10 ms CPU, 128 MB memory, fail-closed quota behavior and acceptance tests.

- [161 — Supabase Storage vs Worker+R2 Upload Architecture Decision Review (Batch 158)](161-supabase-storage-vs-worker-r2-upload-architecture-decision-review-batch158.md) — compares RLS timing, standard/TUS/signed upload behavior, Free quotas and a conditional initial-pilot decision.

- [162 — Supabase Storage Authorization, Quota, Versioning & Recovery Deep Audit (Batch 159)](162-supabase-storage-authorization-quota-versioning-and-recovery-deep-audit-batch159.md) — deepens operation-aware RLS, ownership, TUS concurrency/retry, cached/uncached egress accounting, database-vs-disk limits, Public Alpha object versioning, API-only deletion and three-layer recovery.

- [163 — Supabase Storage Operation Permission Matrix & Owner Integrity Audit (Batch 160)](163-supabase-storage-operation-permission-matrix-and-owner-integrity-audit-batch160.md) — maps SDK methods to exact SQL privileges and operation names; documents signed URL authority, service-role owner_id=NULL behavior, versioned move ownership edge cases and least-privilege learner permissions.

- [164 — MindLoom Repository Storage Upload & Knowledge Ingestion Boundary Audit (Batch 161)](164-mindloom-repository-storage-upload-and-knowledge-ingestion-boundary-audit-batch161.md) — audits main-branch source evidence for Supabase Auth/PostgREST, public-schema RLS, local-only PDF/Markdown ingestion, missing Storage upload lifecycle, owner metadata and parser resource caveats.

- [165 — Upload Intent State Machine & Storage/Database Reconciliation Contract (Batch 162)](165-upload-intent-state-machine-and-storage-database-reconciliation-contract-batch162.md) — defines durable upload states, idempotency, TUS expiry/concurrency handling, cross-system crash recovery, event inbox/outbox and periodic reconciliation.

- [166 — Untrusted File Validation & Isolated Parser Execution Contract (Batch 163)](166-untrusted-file-validation-and-isolated-parser-execution-contract-batch163.md) — defines allowlisted formats, quarantine, MIME/signature/structure checks, PDF active-content policy, parser isolation, SSRF denial, resource budgets and the boundary between technical validation and source approval.

- [167 — Render Free Parser Isolation & PDF Ingestion Feasibility Audit (Batch 164)](167-render-free-parser-isolation-and-pdf-ingestion-feasibility-audit-batch164.md) — audits current main source, Render Free's 0.1 CPU/512 MB and worker/job limitations; concludes arbitrary learner PDF parsing is not approved on the current API runtime.

- [168 — Shared RAG Binary Ingestion & Local SQLite Boundary Correction Audit (Batch 165)](168-shared-rag-binary-ingestion-and-local-sqlite-boundary-correction-audit-batch165.md) — corrects the earlier incomplete claim: RAGKnowledgeBase accepts PDF/DOCX/TXT/Markdown byte payloads into local SQLite, but has no proven production upload route/UI, durable hosted persistence, authenticated reviewer identity or parser isolation.


- [169 — Shared RAG Integration, 25-Engine Call-Site & Evidence-Flow Audit (Batch 166)](169-shared-rag-integration-25-engine-callsite-and-evidence-flow-audit-batch166.md) — confirms all 25 engines inherit the same shared retrieval hook, but identifies the SQLite reviewer-authorization gap, 3-subject router parity gap, missing proof of 25-engine end-to-end tests, local SQLite durability limits and unproven claim-to-lesson citation propagation.


- [170 — Canonical Knowledge Interface & Evidence-to-Lesson Provenance Contract (Batch 167)](170-canonical-knowledge-interface-and-evidence-to-lesson-provenance-contract-batch167.md) — traces the real API-to-lesson call graph and proves RAG citations are not passed as the lesson generator's trusted reference; defines typed evidence/computation separation, provenance, tenancy and state contracts.


- [171 — 25-Subject Evidence Policy Matrix & Claim Verification Requirements (Batch 168)](171-25-subject-evidence-policy-matrix-and-claim-verification-requirements-batch168.md) — defines task-dependent source classes, independent verification modes, freshness and risk policies for all 25 subjects, with official reference anchors and explicit domain-review requirements.


## Latest research update — Batch 169

- [172 — Canonical Claim Verification State Machine & Independent Oracle Registry](172-canonical-claim-verification-state-machine-and-independent-oracle-registry-batch169.md) defines claim-level verification, separate evidence/source/freshness/dispute/release states, a versioned oracle registry, independence classes A–E, risk tiers and minimum verification profiles for all 25 subjects.
- Main repository audit shows the current claim auditors primarily check source integrity and lexical overlap; a canonical independent-oracle registry and verified claim-to-lesson citation handoff are not yet demonstrated.
- **Status remains IN_RESEARCH / DRAFT.** No application implementation, test, dependency, database, migration, storage, account, merge or deployment changed.
- **Next:** Batch 170 — relational/event schema and transition authorization matrix, reconciled against the curriculum evidence registry before any implementation.


## Latest research update — Batch 170

- [173 — Claim Verification Relational Schema & Transition Authorization Matrix](173-claim-verification-relational-schema-and-transition-authorization-matrix-batch170.md) extends the existing curriculum registry rather than duplicating it. It separates generated lesson claims from curated source claims and adds versioned oracle/verification/release records.
- Reuses the existing append-only review events, reviewer role grants and transactional outbox. Defines JWT-derived identity, least-privilege actor permissions, expected-version concurrency, idempotency, revocation and database-level acceptance tests.
- **Status remains IN_RESEARCH / DRAFT.** No application code, SQL migration, test, dependency, database, account, bucket, policy, merge or deployment changed.
- **Next:** Batch 171 — compatibility and impact map for lesson JSON, voice/board segmentation, persistence limits and API response shape.


## Latest research update — Batch 171

- [174 — Claim Provenance Lesson/Voice/Board Contract Compatibility Audit](174-claim-provenance-lesson-voice-board-contract-compatibility-audit-batch171.md) maps the exact lesson JSON, API, 256 KiB persistence, board and voice timing contracts.
- The backward-compatible direction is a server-owned provenance sidecar keyed to immutable lesson revisions and text spans. Existing voice word-boundary offsets synchronize speech and writing; they are not citations or claim verification.
- **Status remains IN_RESEARCH / DRAFT.** No implementation or deployment changed.
- **Next:** Batch 172 — claim extraction quality benchmark and span-identity failure analysis with real outputs and independently adjudicated labels.


## Latest research update — Batch 172

- [175 — Claim Extraction Benchmark Readiness & Real Lesson Corpus Audit](175-claim-extraction-benchmark-readiness-and-real-lesson-corpus-audit-batch172.md) inspects a real, SHA-verified historical Actions artifact rather than inventing test lessons.
- The artifact contains 54 generated lessons (53 mechanical passes) from 215 attempted prompts; only 10 subject contexts generated outputs, 15 generated none, and no Subject Engine executed. All generated lessons lack source grounding and human review. Claim extraction accuracy remains **NOT MEASURED**.
- Defines the real-corpus annotation pilot, independent annotators/adjudication, span metrics, Unicode identity rules and all-25 coverage requirements.
- **Status remains IN_RESEARCH / DRAFT.** No application implementation or deployment changed.
- **Next:** Batch 173 — claim-annotation handbook and adversarial span benchmark design using real artifact failures.


## Latest research update — Batch 173

- [176 — Claim Annotation Handbook & Real-Output Adversarial Span Benchmark Design](176-claim-annotation-handbook-and-real-output-adversarial-span-benchmark-design-batch173.md) defines atomic-claim annotation, independent double review, adjudication, field-specific span rules, Unicode handling and separate extraction/evidence metrics.
- The adversarial seeds come from actual historical output patterns, not invented “passing” lesson fixtures. No gold labels or extraction accuracy are claimed.
- **Status remains IN_RESEARCH / DRAFT.** No application implementation or deployment changed.
- **Next:** Batch 174 — pilot annotation sampling, agreement protocol and gold-set freeze criteria.


## Latest research update — Batch 174

- [177 — Pilot Annotation Sampling, Agreement Protocol & Gold-Set Freeze Criteria](177-pilot-annotation-sampling-agreement-and-gold-set-freeze-criteria-batch174.md) defines a reproducible sample from actual benchmark outputs, two independent annotators, third-party adjudication and immutable gold-set requirements.
- Separates Span Gold from Truth/Evidence Gold; the historical corpus cannot establish factual correctness because it contains no source-grounded lessons or completed human review.
- **Status remains IN_RESEARCH / DRAFT.** No annotators or labels exist yet; no application implementation or deployment changed.
- **Next:** Batch 175 — rights-cleared source evidence acquisition and reference-pack requirements across all subject areas.


## Latest research update — Batch 175

- [178 — Rights-Cleared Evidence Acquisition & 25-Subject Reference Pack Architecture](178-rights-cleared-evidence-acquisition-and-25-subject-reference-pack-architecture-batch175.md) defines source authority, applicability, integrity and operation-specific rights as separate decisions.
- Audited current source code: Wikipedia-only retrieval and lexical auditors exist but have no API/AI/GlobalCore call sites. The 25-subject matrix proposes source classes and rights/safety controls without hardcoding facts or enabling ingestion.
- **Status remains IN_RESEARCH / DRAFT.** No source pack, crawler or production integration enabled.
- **Next:** Batch 176 — secure multi-provider source acquisition threat model.


## Latest research update — Batch 176

- [179 — Multi-Provider Source Acquisition Threat Model & Secure Fetch Contract](179-multi-provider-source-acquisition-threat-model-and-secure-fetch-contract-batch176.md) defines provider-native request interfaces, DNS/redirect/SSRF controls, bounded responses, snapshot identity, rights-aware caching and poisoning defenses.
- The existing Wikipedia retriever has useful request/response bounds but no explicit redirect-hop or connection-time DNS pinning; it has no API call sites. Arbitrary URL fetching remains prohibited.
- **Status remains IN_RESEARCH / DRAFT.** No fetcher or worker was implemented.
- **Next:** Batch 177 — provider adapter contract and source snapshot/revision lifecycle.


## Latest research update — Batch 177

- [180 — Provider Adapter Contract & Source Version Lifecycle State Machine](180-provider-adapter-contract-and-source-version-lifecycle-state-machine-batch177.md) defines provider-native adapters, immutable source versions, duplicate detection, revalidation, outage behavior and revocation.
- Identifies a schema gap: API/dataset records do not naturally fit the existing book edition/PDF page locator model. This must be reconciled before any migration.
- **Status remains IN_RESEARCH / DRAFT.** No adapters or database changes made.
- **Next:** Batch 178 — source-version schema collision and provider locator compatibility audit.


## Latest research update — Batch 178

- [181 — Source-Version Schema Collision & 25-Subject Provider Locator Matrix](181-source-version-schema-collision-and-25-subject-provider-locator-matrix-batch178.md) corrects the source identity model: SourceAsset remains immutable bytes, ProviderResource is the logical provider identity, EditionRecord remains publication-specific and PageLocator is one typed locator.
- Defines a SourceLocator model for APIs, datasets, legal provisions, standards, astronomy queries, code references, media and all 25 subject engines.
- **Status remains IN_RESEARCH / DRAFT.** No schema or application changes made.
- **Next:** Batch 179 — typed SourceLocator/EvidenceSpan schema and migration compatibility proof.


## Latest research update — Batch 179

- [182 — Typed SourceLocator/Evidence Model & PageLocator Migration Compatibility Proof](182-typed-source-locator-evidence-model-and-page-locator-migration-compatibility-batch179.md) defines typed locations for page, web, API, dataset, legal, astronomy, code, media, score and archive evidence.
- Preserves existing PageLocator data through a staged parent backfill and dual-read plan; distinguishes text EvidenceSpan from structured EvidenceValue.
- **Status remains IN_RESEARCH / DRAFT.** No SQL or migration was written.
- **Next:** Batch 180 — rights matrix for evidence storage, citation, embedding, TTS and export.


## Latest research update — Batch 180

- [183 — Rights Operation Matrix & Evidence-Item Release Policy](183-rights-operation-matrix-and-evidence-item-release-policy-batch180.md) separates permission for acquisition, storage, extraction, retrieval, embeddings, external prompts, paraphrase, quote, display, translation, TTS, export, cache, backup and training.
- Unknown/expired/revoked rights deny the operation. Privacy is a separate gate. Revocation must invalidate claim releases and derived RAG projections.
- **Status remains IN_RESEARCH / DRAFT.** No rights-enforcement code or legal approval exists yet.
- **Next:** Batch 181 — end-to-end rights enforcement decision-point map.


## Latest research update — Batch 181

- [184 — End-to-End Evidence Rights Enforcement Decision-Point Map](184-end-to-end-evidence-rights-enforcement-decision-point-map-batch181.md) maps policy checks from acquisition through parser, RAG, external model, lesson, board, voice, export and deletion.
- Establishes a deterministic PDP/PEP pattern, separate internal retrieval vs external prompt/embedding/TTS permissions, and fail-closed revocation handling.
- **Status remains IN_RESEARCH / DRAFT.** No policy engine or integration implemented.
- **Next:** Batch 182 — end-to-end rights/provenance failure-injection test architecture.


## Latest research update — Batch 182

- [185 — End-to-End Rights & Provenance Failure-Injection Test Architecture](185-end-to-end-rights-provenance-failure-injection-test-architecture-batch182.md) defines real boundary-level tests across rights, SSRF, RAG poisoning, claims/oracles, multi-tenancy, lesson, board, voice, export and deletion.
- It separates protocol test fixtures from factual evaluation data and requires real rights-cleared evidence for truth tests.
- **Status remains IN_RESEARCH / DRAFT.** No tests or enforcement code implemented.
- **Next:** Batch 183 — runtime enforcement architecture and $0/free-tier feasibility.


## Latest research update — Batch 183

- [186 — Runtime Enforcement Architecture & Free-Tier Feasibility Audit](186-runtime-enforcement-and-free-tier-feasibility-audit-batch183.md) reconciles the current Render Blueprint, Supabase limits, dependencies, SQLite RAG, shared rate limiting and connected Render workspace.
- The $0 topology is suitable only as a constrained prototype/demo, not a proven production platform. Heavy parsing, OCR, durable workers, embeddings and high concurrency must be deferred rather than run unsafely in the API.
- **Status remains IN_RESEARCH / DRAFT.** No service, database, bucket, queue or deployment changed.
- **Next:** Batch 184 — $0-compatible capability admission and resource-budget matrix across all 25 Subject Engines.


## Latest research update — Batch 184

- [187 — $0-Compatible Capability Admission & Resource-Budget Matrix](187-zero-cost-capability-admission-and-25-engine-resource-budget-matrix-batch184.md) confirms 58 subject-specific capabilities across all 25 engines and identifies duplicate generic retrieval aliases.
- Defines B0–B4 admission tiers and records the missing per-capability CPU/RAM/time/concurrency/dependency/oracle budget. Heavy work must be deferred rather than run unsafely in the Free API.
- **Status remains IN_RESEARCH / DRAFT.** No runtime benchmark or implementation has been completed.
- **Next:** Batch 185 — independent oracle and capability correctness coverage matrix for all 58 capabilities.


## Latest research update — Batch 185

- [188 — Independent Oracle & Correctness Coverage Matrix](188-independent-oracle-and-correctness-coverage-matrix-58-capabilities-batch185.md) maps independent verification methods for all 58 current subject-specific capabilities.
- Current test evidence is separated into declaration, execution, known-answer, metamorphic, independent formula, independent software, external reference and human adjudication levels.
- A historical quality branch contains 19 capabilities absent from current main; Mathematics linear algebra/ODE/symbolic calculus and Statistics OLS require an explicit keep/defer/retire decision.
- **Status remains IN_RESEARCH / DRAFT.** No implementation or correctness score has been claimed.
- **Next:** Batch 186 — reconcile capability divergences and freeze the canonical inventory.


## Latest research update — Batch 186

- [189 — Capability Scope Reconciliation & Canonical Inventory Decision Matrix](189-capability-scope-reconciliation-and-canonical-inventory-decision-matrix-batch186.md) keeps 58 current capabilities separate from 19 historical candidates.
- The four explicit priority gaps are Mathematics linear algebra, numerical ODE, symbolic calculus and Statistics OLS. They are retained in the target backlog, not falsely marked active.
- The old quality branch is not merged; its candidate tests/dependencies need revalidation.
- **Status remains IN_RESEARCH / DRAFT.** No code restoration or merge occurred.
- **Next:** Batch 187 — canonical capability schema/version and evidence contract.


## Latest research update — Batch 187

- [190 — Canonical Capability Contract, Versioning & Evidence Schema](190-canonical-capability-contract-versioning-and-evidence-schema-batch187.md) defines the full contract required for all subject and shared capabilities.
- It adds resource budgets, typed input/output schemas, dependency profiles, rights/evidence, independent-oracle metadata, aliases and deprecation policy to the design.
- **Status remains IN_RESEARCH / DRAFT.** No registry implementation has started.
- **Next:** Batch 188 — incremental contract migration and compatibility rollout.


## Latest research update — Batch 188

- [191 — Capability Contract Migration & Compatibility Rollout Plan](191-capability-contract-migration-and-compatibility-rollout-plan-batch188.md) defines a backward-compatible path from the current minimal CapabilitySpec to the full contract.
- It identifies route/validator parity gaps, separate catalogue/runtime state and the need for fail-closed release decisions.
- **Status remains IN_RESEARCH / DRAFT.** No code or API contract changed.
- **Next:** Batch 189 — lesson-level evidence/release receipt schema.


## Latest research update — Batch 189

- [192 — Lesson-Level Claim, Evidence & Release Receipt Schema](192-lesson-level-claim-evidence-and-release-receipt-schema-batch189.md) defines a provenance sidecar connecting capability outputs and sources to claims, lesson steps, board rendering, voice segments and saved sessions.
- It prevents the LLM from inventing claim/evidence IDs or verification states and keeps large source text out of lesson_content.
- **Status remains IN_RESEARCH / DRAFT.** No database/API implementation occurred.
- **Next:** Batch 190 — claim extraction and final-lesson validation strategy.


## Latest research update — Batch 190

- [193 — Claim Extraction & Final-Lesson Validation Strategy](193-claim-extraction-and-final-lesson-validation-strategy-batch190.md) uses research on atomic claims, citation attribution, NLI limitations, multilingual factuality and coverage metrics.
- It requires a second claim audit after lesson generation and keeps unsupported claims unverified or blocked.
- **Status remains IN_RESEARCH / DRAFT.** No model/prompt/API/data changes.
- **Next:** Batch 191 — claim-to-board/voice synchronization.


## Latest research update — Batch 191

- [194 — Provenance-Aware Lesson, Board & Voice Rendering Contract](194-provenance-aware-lesson-board-voice-and-word-alignment-contract-batch191.md) preserves the existing real word-boundary/audio-clock implementation while adding claim-aware mapping.
- It identifies approximate fallback timing, formula-symbol mapping gaps, and the difference between a database-backed job record and a durable worker.
- **Status remains IN_RESEARCH / DRAFT.** No UI/API/voice implementation changed.
- **Next:** Batch 192 — lesson release state machine, persistence and revocation.


## Latest research update — Batch 192

- [195 — End-to-End Lesson Release State Machine, Persistence & Revocation](195-end-to-end-lesson-release-state-machine-persistence-and-revocation-batch192.md) defines atomic revision/release transitions and immediate rights/source revocation.
- It distinguishes immutable lesson content from learner progress and from process-local voice-job execution.
- **Status remains IN_RESEARCH / DRAFT.** No database/API changes.
- **Next:** Batch 193 — system-level E2E testing and observability matrix.


## Latest research update — Batch 193

- [196 — System E2E Test, Observability & Load Validation Matrix](196-system-e2e-observability-and-load-validation-matrix-batch193.md) consolidates current CI, subject coverage, claim/voice testing, observability and load-test gates.
- Latest CI passes 655 unit tests and 2 browser E2E tests; optional adapter smoke groups also passed in the successful audit run.
- The 215-case live benchmark generated only 54 lessons and executed no subject-specific engine; human review and learning-gain evaluation remain absent.
- **Status remains IN_RESEARCH / DRAFT.** No tests/telemetry/load infrastructure added.
- **Next:** Batch 194 — architecture completion checklist and finalization gate.


## Latest research update — Batch 194

- [197 — Architecture Completion Checklist & Finalization Gate](197-architecture-completion-checklist-and-finalization-gate-batch194.md) defines the exact criteria for declaring the architecture complete.
- It prevents endless scope expansion and sets a seven-batch closeout sequence ending in a frozen blueprint and independent consistency audit.
- **Status remains IN_RESEARCH / DRAFT.** No implementation has started.
- **Next:** Batch 195 — freeze scope/product decisions and the 25-subject taxonomy boundary.


## Latest research update — Batch 195

- [198 — 25-Subject Scope, Taxonomy Boundary & Capability Inventory](198-25-subject-scope-taxonomy-boundary-and-capability-inventory-freeze-proposal-batch195.md) defines the subject boundaries and external taxonomy layer.
- It preserves all 25 topic-independent engines, keeps 58 current capabilities separate from 19 historical candidates, and makes the four priority gaps explicit.
- **Status remains IN_RESEARCH / DRAFT.** No taxonomy data/UI implementation.
- **Next:** Batch 196 — runtime/provider architecture and $0 operating limits.


## Latest research update — Batch 196

- [199 — Core Runtime, AI Provider Abstraction & $0 Operating Envelope](199-core-runtime-provider-abstraction-and-zero-cost-operating-envelope-batch196.md) audits the current Groq-only text provider path and defines a provider-neutral design.
- It separates compute tiers from assurance/review tiers and preserves the current free-tier rate-limit primitive while adding explicit limits.
- **Status remains IN_RESEARCH / DRAFT.** No provider or runtime code changed.
- **Next:** Batch 197 — learning/pedagogy and BKT+FSRS architecture.


## Latest research update — Batch 197

- [200 — Learning & Pedagogy Architecture: BKT, FSRS and Anti-Crutch](200-learning-pedagogy-bkt-fsrs-and-anti-crutch-architecture-batch197.md) audits lesson generation, assessment and mastery.
- It identifies the single-answer 100% mastery bug and 12-subject assessment persistence gap, then defines an explainable BKT+FSRS hybrid and supportive anti-crutch safeguards.
- **Status remains IN_RESEARCH / DRAFT.** No learner model or assessment code changed.
- **Next:** Batch 198 — evidence, rights, upload, board/voice and revocation closeout.


## Latest research update — Batch 198

- [201 — Evidence, Rights, Optional Upload, Board/Voice & Revocation Architecture](201-evidence-rights-upload-board-voice-and-revocation-architecture-batch198.md) consolidates the source-ingestion and release policy.
- The recommended first $0 upload scope is optional bounded TXT/Markdown; PDF/DOCX/OCR stay deferred until parser isolation is proven.
- **Status remains IN_RESEARCH / DRAFT.** No upload or provenance implementation.
- **Next:** Batch 199 — integrated final architecture blueprint.


## Latest research update — Batch 199

- [202 — Integrated MindLoom Final Architecture Blueprint](202-integrated-mindloom-final-architecture-blueprint-batch199.md) is the consolidated cross-layer architecture reference.
- It unifies engines, capabilities, providers, taxonomy, pedagogy, learner modeling, evidence, voice, persistence, security, deployment and testing.
- **Status remains IN_RESEARCH / DRAFT.** The next step is an independent contradiction/staleness audit, not implementation.
- **Next:** Batch 200 — independent architecture consistency audit.


## Batch 200 — Independent Consistency Audit

- [203 — Independent Architecture Consistency Audit & Correction Ledger](203-independent-architecture-consistency-audit-and-correction-ledger-batch200.md) records canonical corrections across the research history.
- Clarifies 19 historical candidate assignments vs 18 unique IDs; B0–B3 compute classes vs A0–A3 assurance; prototype-only ClaimEvidenceAuditor; approximate frontend voice timing; benchmark prompts vs generated lessons; source_supported vs verified; raw-accuracy mastery; and dual Vercel/Render API configuration.
- Root README and voice/benchmark docs were corrected on this research branch to match verified source/artifact behavior.
- **Status remains IN_RESEARCH / DRAFT.** No code or runtime behavior changed.
- **Next:** Batch 201 — final architecture sign-off package.


## Batch 201 — Final Architecture Sign-Off Package

- [204 — Final Architecture Sign-Off Package & Implementation Roadmap](204-final-architecture-signoff-package-and-implementation-roadmap-batch201.md) consolidates the recommended defaults, owner approval decisions, implementation phases, acceptance gates and risk register.
- **Status: READY FOR OWNER APPROVAL — not yet ARCHITECTURE_COMPLETE.** No implementation begins until the owner approves the defaults.


## Current numbered research map — Batches 202–223

**Status:** IN_RESEARCH / DRAFT. Batch 201's earlier owner sign-off package is superseded by later source audits. No implementation approval is implied.

- **Batch 202 — [205 Capability Contract, Router and Validator Deep Audit](205-capability-contract-router-validator-deep-audit-batch202.md):** declarations_only catalogue, hardcoded router/validator lists and direct-vs-integrated proof limits.
- **Batch 203 — [206 Exact 25-Engine Capability Inventory](206-exact-25-engine-capability-inventory-and-parity-matrix-batch203.md):** 58 subject-specific declarations, 55 direct cases and 3 missing direct cases. Effective inventory correction: 50 inherited + 58 subject-specific = 108 subject-scoped, plus 3 shared callable = 111 canonical identities.
- **Batch 204 — [207 Capability Routing Disposition](207-capability-routing-schema-and-assurance-disposition-batch204.md):** proposed route/assurance profile for all 58 subject-specific declarations.
- **Batch 205 — [208 Exact Handler Semantics and Integrated Test Harness](208-exact-handler-semantics-integrated-test-harness-and-rollout-batch205.md):** exact input/output behavior, assumptions, schema gaps and safe rollout.
- **Batch 206 — [209 Cross-Layer Capability Identity and Alias Audit](209-cross-layer-capability-identity-alias-and-policy-consistency-audit-batch206.md):** 111 identities, alias drift, 69 router entries, 39 missing route entries and identity loss.
- **Batch 207 — [210 Canonical Capability Identity Contract](210-canonical-capability-identity-contract-and-owner-approval-checklist-batch207.md):** canonical CapabilityRef and owner approval checklist.
- **Batch 208 — [211 Production Learner API Route-Chain Audit](211-production-learner-api-route-chain-and-capability-reachability-audit-batch208.md):** explicit subject override, validator-blocked paths, 11 missing picker subjects, permissive fallback and 12-subject persistence mismatch.
- **Batch 209 — [212 Lesson Route Security and Trust-Boundary Audit](212-lesson-route-security-trust-boundary-and-resource-budget-audit-batch209.md):** field-semantic grounding, indirect prompt injection, body limits, proxy trust, rate-limit modes and resource budgets.
- **Batch 210 — [213 Phase 1 Consolidated Blocker Register](213-phase1-consolidated-architecture-blocker-register-batch210.md):** 21 tracked blockers, dependencies and measurable exit criteria.
- **Batch 211 — [224 End-to-End Lesson Output Provenance and Assurance Audit](224-end-to-end-lesson-output-provenance-and-assurance-audit-batch211.md):** traces capability/source metadata through AIEngine, API, frontend, persistence, voice and assessment; addendum distinguishes RAG evidence from local-reference grounding.
- **Batch 212 — [215 Immutable Lesson Revision and Revocation State Machine](215-immutable-lesson-revision-claim-release-and-revocation-state-machine-batch212.md):** immutable revision, claim/evidence/rights/release and revocation lifecycle.
- **Batch 213 — [216 Revision API, Migration and Rollback Plan](216-lesson-revision-api-contract-migration-and-rollback-batch213.md):** additive schema, legacy backfill, dual-read/write, API contract and rollback; addendum records 12-subject DB constraint gap and full migration CI gap.
- **Batch 214 — [217 Assessment Integrity, BKT and FSRS](217-assessment-integrity-bkt-fsrs-and-learner-model-migration-batch214.md):** validated answer keys, separate skill mastery and memory retention state.
- **Batch 215 — [218 25-Subject Taxonomy and KC Requirements](218-25-subject-taxonomy-concept-graph-and-kc-mapping-requirements-batch215.md):** external taxonomy, concept/KC graph and dynamic topic discovery.
- **Batch 216 — [219 Taxonomy Governance and Versioning](219-taxonomy-governance-provenance-versioning-and-discovery-evaluation-batch216.md):** curator roles, provenance, immutable releases and discovery metrics.
- **Batch 217 — [220 TeachingBeat and Voice Synchronization Audit](220-teachingbeat-pedagogy-board-and-voice-sync-audit-batch217.md):** lesson schema, prompt/normalizer gaps, approximate write-to-speech reveal and Bengali grapheme safety.
- **Batch 218 — [221 Bangla/English Voice Quality Evaluation](221-bangla-english-voice-quality-prosody-and-pronunciation-evaluation-batch218.md):** Piper/Edge/Gemini paths, native-speaker evaluation, prosody and notation transforms.
- **Batch 219 — [222 End-to-End Lesson Evaluation and Learner Study](222-end-to-end-lesson-evaluation-and-real-learner-study-design-batch219.md):** 25-subject quality benchmark, educator review, delayed retention and transfer.

## Supporting research appendices (not numbered batches)

- [Appendix A — Independent Oracle and Golden-Vector Source Inventory](appendix-independent-oracle-and-golden-vector-source-inventory.md)
- [Appendix B — Resource, Complexity and Admission-Budget Audit](appendix-resource-complexity-and-admission-budget-audit.md)
- [Appendix C — Retry, Circuit Breaker, Concurrency and Cancellation](appendix-resilience-retry-circuit-breaker-concurrency-and-cancellation.md)
- [Appendix D — Persistence, Idempotency, Retention and Privacy](appendix-persistence-idempotency-retention-and-privacy-threat-model.md)
- [Appendix E — End-to-End Privacy and Authorization Matrix](appendix-end-to-end-privacy-authorization-and-data-flow-matrix.md)
- [Appendix F — Untrusted Source and Evidence Trust Boundary](appendix-untrusted-source-prompt-injection-and-evidence-trust-boundary.md)

## Current status and next work

- **Architecture status:** IN_RESEARCH / DRAFT — not ready for owner approval.
- **Current blocker set:** 111 capability identities and route parity; 25-subject UI/database coverage; evidence-aware fallback; output provenance; safe resource/cancellation; assessment integrity; taxonomy; exact voice/board mapping; learner evaluation.
- **Batch 220 — [225 Independent Architecture Consistency Audit & Readiness Decision](225-independent-architecture-consistency-audit-and-readiness-decision-batch220.md):** reconciles Batches 202–219 and confirms the architecture is NOT READY FOR OWNER APPROVAL.
- **Batch 221 — [226 Canonical Capability Identity and Routeability Remediation](226-canonical-capability-identity-router-validator-and-25-subject-routeability-remediation-batch221.md):** reconciles CapabilitySpec/Pydantic v2 as canonical source, qualified IDs, generated CCM, retrieval aliasing, strict parser and staged parity migration.
- **Batch 222 — [227 Report-Only CCM Inventory and Two-Pilot Compatibility](227-report-only-ccm-inventory-and-two-pilot-source-impact-compatibility-batch222.md):** defines source-file impact, report artifact, exact pilot compatibility and acceptance checklist.
- **Batch 223 — [228 Owner Decision Record and Report-Only CCM Acceptance](228-owner-decision-record-and-report-only-ccm-generation-acceptance-protocol-batch223.md):** records pending owner decisions and deterministic no-runtime-change inventory acceptance.
- **Next:** Batch 224 — retrieval canonicalization and explicit-subject routing compatibility audit.
- No source implementation, merge or deployment is authorized by documentation research.


## Additional supporting appendices

- [Appendix G — 58-Capability Benchmark Protocol](appendix-58-capability-benchmark-protocol.md)
- [Appendix H — 58-Capability Handler Contract Inventory](appendix-58-capability-handler-contract-inventory.md)
- [Appendix I — 58-Capability Oracle Implementation Tracker](appendix-58-capability-oracle-implementation-tracker.md)
- [Appendix J — Chemistry Adapter Deep Audit](appendix-chemistry-adapter-deep-audit.md)
- [Appendix K — Non-Capability Import/Callsite Audit](appendix-non-capability-import-callsite-audit.md)
- [Appendix L — P0 Resource-Amplification Threat Review](appendix-p0-resource-amplification-threat-review.md)
- [Appendix M — Session Schema, RLS & Idempotency Audit](appendix-session-schema-rls-idempotency-audit.md)

**Current readiness:** IN_RESEARCH / DRAFT — not ready for owner approval. The Batch 201 sign-off package is superseded by Batches 208–220 findings.



## Batch 224 — Retrieval Canonicalization & Explicit-Subject Routing Compatibility

- [229 — Retrieval Canonicalization and Explicit-Subject Routing Compatibility Audit](229-retrieval-canonicalization-and-explicit-subject-routing-compatibility-audit-batch224.md) confirms all 25 engines inherit domain_query and knowledge_search as duplicate names for the same handler.
- Recommends knowledge_search as canonical and domain_query as compatibility alias, pending owner approval.
- Confirms the API currently overwrites a valid direct capability when a learner explicitly selects a subject; proposed policy is subject-constrained routing, not forced retrieval.
- Raw 111 registration IDs normalize to 86 behavior identities only under the pending alias decision.
- No runtime changes. Status remains IN_RESEARCH / DRAFT.
- Next: Batch 225 — owner-decision reconciliation, report-only source inventory and branch diff/compatibility status.


## Batch 225 — Owner Decision Reconciliation & Branch Hygiene

- [230 — Owner Decision Reconciliation, Report-Only CCM Evidence Plan and Branch Hygiene](230-owner-decision-reconciliation-report-only-ccm-and-branch-hygiene-batch225.md) confirms all 14 owner decisions remain pending.
- Branch comparison: diverged, 1,010 ahead, 55 behind, 250 documentation-only changed files; no source/test/config/migration path changes. Direct merge is not recommended.
- The first CCM artifact remains report-only and has not been generated.
- No implementation or deployment authorized.
- Next: Batch 226 — report-only CCM artifact schema and deterministic digest protocol.


## Batch 226 — Report-Only CCM Schema and JCS Digest Protocol

- [231 — Report-Only CCM Artifact Schema, Static Inventory and Cross-Language Digest Protocol](231-report-only-ccm-schema-static-inventory-and-jcs-digest-protocol-batch226.md) defines the report schema, safe AST extraction, evidence-state separation and JCS hashing.
- RFC 8785 is required for cross-language digest consistency; Python sorted JSON is not equivalent. Pydantic v2 schemas remain canonical only after owner approval.
- No generator, schema model, dependency or runtime change was created.
- Next: Batch 227 — import-graph audit for all 25 subject modules and shared registry.


## Batch 227 — 25-Engine Import Graph and Manifest Safety

- [232 — 25-Engine Import-Graph and Manifest-Only Enumeration Safety Audit](232-25-engine-import-graph-and-manifest-only-enumeration-safety-audit-batch227.md) finds the current engine module imports are lightweight; optional scientific/RAG imports are handler-local.
- The report-only generator can use the capability catalogue without executing handlers, but must prove this in a fresh subprocess with import guards and an empty runtime cache.
- QuestionRouter policy should be parsed statically in the first report generator to avoid importing AIEngine/provider code.
- No test was run and no code/dependency/CI change occurred.
- Next: Batch 228 — clean-subprocess import guard and deterministic report acceptance tests.


## Batch 228 — Clean-Subprocess Import Guard and Report Determinism

- [233 — Clean-Subprocess Import Guard, Report Determinism and CI Evidence-Binding Test Specification](233-clean-subprocess-import-guard-and-report-determinism-test-spec-batch228.md) defines import isolation, no-handler/no-storage/no-network invariants and Python/TypeScript JCS conformance.
- Exact-commit CI evidence is required for pass labels; otherwise report evidence remains unknown.
- No test harness or runtime code was created.
- Next: Batch 229 — exact report record/count reconciliation.


## Batch 229 — Exact Manifest and Cross-Layer Count Reconciliation

- [234 — Exact 25-Manifest and Cross-Layer Report Count Reconciliation](234-exact-25-manifest-and-cross-layer-report-count-reconciliation-batch229.md) reconciles 111 raw registrations (108 subject-scoped + 3 shared), 19 aliases, 69 router entries, 28 allowed subject values and 19 validator allowlist entries.
- The 55 direct test pairs are unique; three declarations lack a direct case.
- 86 normalized behavior identities remains a pending proposal, not current catalogue output.
- No report or test run occurred.
- Next: Batch 230 — reconcile exact capability_catalog output shape and execution-verification limits.


## Batch 230 — Catalogue Output-Shape and Execution Verification Boundary

- [235 — Capability Catalogue Output-Shape Reconciliation and Execution Verification Boundary](235-capability-catalog-output-shape-and-execution-verification-boundary-batch230.md) confirms the current catalogue's declarations_only and untyped/unmeasured limits.
- Raw registration count remains 111; 86 normalized behaviors is only a pending alias proposal.
- The catalogue was not executed and no report JSON/hash or import-guard pass is claimed.
- No source or runtime change.
- Next: Batch 231 — final report-only CCM acceptance checklist and architecture freeze-readiness decision.


## Batch 231 — Architecture Research Closure & Freeze Readiness

- [236 — Architecture Research Closure and Freeze-Readiness Decision](236-architecture-research-closure-and-freeze-readiness-decision-batch231.md) consolidates all architecture boundaries, 14 pending owner decisions, critical blockers and staged implementation order.
- Research is ready for owner decision, but architecture is not frozen or approved.
- Live database state, report-only CCM execution, router/validator parity, answer-key verification, calibrated mastery, skill graph, oracle/resource and learner evidence remain incomplete.
- No implementation, merge or deployment authorization.
- Next: Batch 232 — final contradiction, link and duplicate-ID audit.


## Batch 232 — Final Architecture Index and Branch Consistency

- [237 — Final Architecture Index, Link, Duplicate-ID and Branch Consistency Audit](237-final-architecture-index-link-and-branch-consistency-audit-batch232.md) confirms all 481 local Markdown links in the master plan/README resolve; document IDs are unique in the 202–236 range.
- Document-number gaps 214 and 223 remain unassigned.
- Branch compare: 1,031 ahead, 55 behind, 257 documentation-only changed files; no source/runtime paths.
- No architecture freeze or owner approval is implied.
- Next: Batch 233 — owner approval record and decision mechanism.


## Batch 233 — Owner Architecture Approval Record

- [238 — Owner Architecture Approval Record and Decision Revision Protocol](238-owner-architecture-approval-record-and-decision-revision-protocol-batch233.md) records D-01 through D-14 with exact recommended defaults and alternatives.
- All 14 decisions remain pending. Architecture approval, implementation, merge and deployment are separate permissions.
- No source/runtime changes.
- Next: Batch 234 — API raw JSON and request-boundary risk audit.


## Batch 234 — API Raw JSON and Request-Body Admission

- [239 — API Raw JSON Boundary, Request-Body Admission and Pre-Parse Rate-Limit Audit](239-api-raw-json-body-limit-and-preparse-admission-audit-batch234.md) finds no application-level raw body limit or strict duplicate-key parser.
- Endpoint rate limits run after FastAPI has parsed the Pydantic request body. Vercel's 4.5 MB default is not a suitable application-level limit.
- Proposed 192 KiB cap needs Unicode boundary tests and runtime Starlette compatibility verification.
- No implementation or dependency changes.
- Next: Batch 235 — auth, proxy identity and shared rate-limit ordering audit.


## Batch 235 — Authentication, Proxy Identity and Rate Limits

- [240 — Authentication, Proxy Identity and Shared Rate-Limit Ordering Audit](240-auth-proxy-identity-and-shared-rate-limit-ordering-audit-batch235.md) finds invalid bearer requests are not rate-limited before Supabase Auth; recommends pre-auth IP admission plus existing post-auth per-user limits.
- Vercel overwrites X-Forwarded-For with the client IP in its documented deployment path; proxy-chain changes require revalidation.
- IP hashing is pseudonymization, not anonymization; HMAC and production enforce-mode guard are recommended.
- No implementation changes.
- Next: Batch 236 — provider budget, retry/circuit-breaker and concurrency admission audit.


## Batch 236 — AI/TTS Provider Budget and Concurrency

- [241 — AI/TTS Provider Budget, Retry, Circuit-Breaker and Concurrency Admission Audit](241-ai-tts-provider-budget-retry-and-concurrency-admission-audit-batch236.md) finds no shared provider-account budget or global in-flight cap; retries/fallbacks can multiply calls.
- Groq model token caps are per-request output caps, not aggregate account budget. Retry-After is recorded but not enforced.
- TTS same-text locks do not cap distinct concurrent requests; Gemini SDK retries/fallbacks need bounded configuration.
- No provider request or code change occurred.
- Next: Batch 237 — reconcile provider admission with the $0 Vercel/Render topology.


## Batch 237 — Zero-Cost Deployment and Provider Admission

- [242 — Zero-Cost Deployment Topology and Provider Admission Feasibility Audit](242-zero-cost-deployment-topology-and-provider-admission-feasibility-batch237.md) compares repo configuration, connected Vercel/Render visibility and public free-plan limits.
- No MindLoom-user Vercel project or mindloom-api Render service was visible in the connected accounts; this does not exclude other accounts.
- Render Free is not a durable worker/production SLA; current Vercel config explicitly caps API function at 30 seconds; Supabase Free is shared state with finite quota.
- No deployment or runtime change.
- Next: Batch 238 — R0–R3 capability resource-admission matrix for all 58 declarations.


## Batch 238 — 58-Capability Runtime Admission Matrix

- [243 — 58-Capability Runtime Admission Matrix and 25-Engine Runtime Disposition](243-58-capability-resource-admission-and-25-engine-runtime-disposition-matrix-batch238.md) assigns provisional compute B0–B3 and assurance A0–A3 to all 58 declarations.
- No capability is currently resource-admitted; all profiles remain unmeasured. B2/B3 are deferred without an isolated worker.
- Human review is an assurance gate, not a compute tier.
- No runtime changes.
- Next: Batch 239 — architecture blocker dependency graph and sequenced implementation roadmap.


## Batch 239 — Architecture Dependency Graph and Implementation Roadmap

- [244 — Architecture Blocker Dependency Graph and Single Sequenced Implementation Roadmap](244-architecture-blocker-dependency-graph-and-single-implementation-roadmap-batch239.md) consolidates dependencies and PR0–PR11.
- No new architecture layer was added. The sequence begins with owner decisions and report-only CCM; runtime changes remain gated.
- Architecture freeze/implementation/merge/deployment are not approved.
- Next: Batch 240 — executive freeze summary and first work package.


## Batch 240 — Executive Architecture Freeze Summary

- [245 — Executive Architecture Freeze Summary and PR0 Approval Gate](245-executive-architecture-freeze-summary-and-pr0-approval-gate-batch240.md) consolidates the 14 pending decisions, P0 blockers, $0 topology and first work package.
- Architecture research is consolidated through Batch 240 but is not owner-approved or frozen.
- Approval of the 14 defaults would authorize only PR0 report-only CCM and safety tests; implementation, merge and deployment remain separate approvals.
- No source/runtime changes.


## Batch 204 — Capability Routing, Schema and Assurance

[207 — Capability Routing, Schema and Assurance Register](207-capability-routing-schema-assurance-register-batch204.md) classifies all 58 capability declarations across 25 engines. It defines conservative LLM-selectable vs structured-input-only vs blocked dispositions, schema requirements, assurance levels and measured resource-admission gates. Router/validator parity is not complete. No implementation changes. Next: Batch 205 integrated parity test and oracle protocol.


## Batch 205 — Integrated Verification Harness

[208 — Integrated Capability Verification and Migration Protocol](208-integrated-capability-verification-and-migration-protocol-batch205.md) defines layered tests from manifest through resource/security, independent oracle receipts, deterministic CI, shadow migration, canary, kill switch and rollback. No tests were run; no implementation changed. Next: Batch 206 handler-level source audit.


## Batch 206 — Priority Handler Source Audit

[209 — Priority Handler Source Audit](209-priority-handler-source-audit-chemistry-statistics-python-batch206.md) inspects Chemistry, Statistics and Python static analysis. It identifies actual safeguards and remaining scientific, schema and resource gates. Static inspection only; no tests run. Next: Batch 207 remaining handler audit.


## Batch 241 — Subject Handler, Shared Execution and Knowledge-Layer Source Audit

- [246 — Subject Handler, Shared Execution and Knowledge-Layer Source Audit](246-subject-handler-source-audit-batch241.md) inspects nine direct Subject Engines plus the shared capability lifecycle, source-grounded retrieval and cross-discipline registration.
- The audit records positive controls and unresolved correctness, schema, numerical, parser, aggregate-memory, output-amplification and runtime-admission risks. No capability is promoted to production-ready.
- Source inspection only; no tests were executed and no implementation/runtime changes were made.
- Next: Batch 242 — complete shared 31-handler contract and resource audit.


## Batch 242 — Shared 31-Handler Contract and Resource Audit

- [247 — Shared 31-Handler Contract and Resource Audit](247-shared-31-handler-contract-resource-audit-batch242.md) reviews all 31 registered handlers across 11 disciplines.
- Identifies a reproducible Shannon category-normalization overwrite defect, crosstab output-amplification risk, recursive Boolean parser-depth risk, large Cronbach-alpha matrix cost, and numerical/domain-assurance gaps.
- Source inspection only; no tests or benchmarks were run and no implementation/runtime changes were made.
- Next: Batch 243 — full 58-capability declaration-to-handler/router/validator/test reconciliation.


## Batch 243 — Capability Routing, Validator and Test Reconciliation

- [248 — 58-Capability Routing, Validator and Test Reconciliation](248-58-capability-routing-validator-test-reconciliation-batch243.md) reconciles all 58 subject-specific declarations against router, planner, orchestrator, validator and direct tests.
- Identifies five direct router omissions, all 31 shared tools absent from router contracts, six router-exposed subject/capability pairs missing validator policy, three missing direct test cases, and an impossible Ohm's-law route contract.
- The 55 direct cases bypass the integrated learner request path and do not establish independent correctness.
- Source inspection only; no tests or implementation changes.
- Next: Batch 244 — route provenance, grounding integrity and learner-request trust boundary audit.


## Batch 244 — Learner Request Trust Boundary and Lesson Release

- [249 — Learner Request Provenance, Grounding and Lesson-Release Trust Boundary Audit](249-learner-request-provenance-grounding-trust-audit-batch244.md) traces the actual `POST /api/lesson` request path.
- Confirms route objects are server-created, but finds deterministic execution failures can be omitted from context while LLM lesson generation continues; source retrieval is mislabelled as non-citation computation; and explicit subject selection overwrites deterministic capability selection.
- `needs_review` warnings are preserved in the model context; frontend preservation remains unverified.
- Source inspection only; no tests or implementation changes.
- Next: Batch 245 — final lesson claim provenance, evidence binding and failure-safe release contract.


## Batch 245 — Lesson Claim Provenance and Release Binding

- [250 — Final Lesson Claim Provenance, Evidence Binding and Learner-Facing Release Audit](250-final-lesson-claim-provenance-evidence-binding-release-audit-batch245.md) traces local notes, subject-engine retrieval, lesson generation, normalization, API persistence and frontend rendering.
- Identifies missing claim-to-evidence linkage, incomplete spoken-field grounding, source/computation channel conflation and missing learner-visible release metadata.
- Defines a typed claim/evidence/computation receipt graph and frontend release-state contract.
- Source inspection only; no tests or implementation changes.
- Next: Batch 246 — final architecture contradiction and decision register reconciliation.


## Batch 246 — Architecture Contradiction Register and Freeze Readiness

- [251 — Architecture Contradiction Register, Owner Decision Dependencies and Freeze Readiness](251-architecture-contradiction-register-and-freeze-readiness-batch246.md) reconciles D-01–D-14 with the new source audits.
- Architecture is not frozen; all 14 owner decisions remain pending. PR0 remains the first report-only package only after explicit architecture approval.
- Consolidates routing, validator, schema, ID, JCS, raw-ingress, resource, evidence, lesson-failure and frontend release contradictions.
- No implementation, tests, merge or deployment.
- Next: Batch 247 — PR0 report-only CCM static inventory completeness and evidence-binding audit.


## Batch 247 — PR0 CCM Inventory and Evidence Binding

- [252 — PR0 CCM Static Inventory Completeness and Evidence-Binding Audit](252-pr0-ccm-static-inventory-completeness-and-evidence-binding-batch247.md) defines the exact source inventory, counts, non-double-counting rules, report records, AST/manifest comparison and evidence binding.
- Static expected counts are reconciled; the report, generator, tests and import guard remain unimplemented/unrun.
- D-01–D-14 remain pending; PR0 remains unauthorized.
- Next: Batch 248 — PR0 static parser grammar and source-provenance completeness specification.


## Batch 248 — PR0 Static Parser and Source Provenance

- [253 — PR0 Static Parser Grammar and Source-Provenance Completeness Specification](253-pr0-static-parser-grammar-and-source-provenance-spec-batch248.md) defines safe AST extraction for all inventory layers without importing or executing MindLoom modules.
- Defines parser node allowlist, registration grammar, source line/SHA provenance, unresolved-state behavior and parity checks.
- No parser/report/test/import guard was implemented or executed.
- Next: Batch 249 — PR0 source-map, alias collision and manifest parity acceptance matrix.


## Batch 249 — PR0 Source Map and Alias Parity

- [254 — PR0 Static Parser Source Map, Alias Collision and Manifest Parity Acceptance Matrix](254-pr0-source-map-alias-collision-and-manifest-parity-batch249.md) records all 25 subject modules, source hashes/registration spans, alias boundaries and AST-to-manifest parity.
- Confirms alias drift: 19 GlobalCore aliases, only math accepted by Router, none accepted by API, canonical-only persistence; geo normalization is unreachable under current router allowlist.
- No parser/report/tests/import guard were run.
- Next: Batch 250 — static-vs-runtime manifest parity failure model and report severity matrix.


## Batch 250 — PR0 Manifest Parity and Severity Model

- [255 — PR0 Static-vs-Runtime Manifest Parity Failure Model and Report Severity Matrix](255-pr0-manifest-parity-failure-model-and-severity-matrix-batch250.md) defines P0/P1/P2/UNKNOWN outcomes, partial report semantics, exact parity fields and evidence requirements.
- Report acceptance requires complete AST/runtime parity and clean-subprocess evidence; resource/production readiness remains false.
- No report/parser/tests/import guard were run.
- Next: Batch 251 — PR0 final evidence artifact schema and cross-process determinism receipt.


## Batch 251 — PR0 Evidence Artifact and Determinism Receipt

- [256 — PR0 Final Evidence Artifact Schema and Cross-Process Determinism Receipt](256-pr0-final-evidence-artifact-schema-and-determinism-receipt-batch251.md) specifies report JSON, evidence bundle, owner approval binding, JCS digest and cross-process determinism.
- Report status dimensions remain separate; missing runtime/CI/oracle/resource evidence stays unknown.
- No schema/generator/report/tests were created or run.
- Next: Batch 252 — PR0 evidence bundle verification, CI run identity and artifact retention policy.


## Batch 252 — PR0 CI Evidence and Artifact Retention

- [257 — PR0 Evidence Bundle Verification, CI Run Identity and Artifact Retention Audit](257-pr0-ci-evidence-bundle-and-artifact-retention-audit-batch252.md) inspects exact-commit GitHub Actions run #2613.
- 655 unit tests passed, the 55-case capability matrix ran, frontend voice/E2E/build and disposable migration validation passed; topic benchmark was skipped and no artifacts were attached.
- Clarifies optional Chemistry tests may pass through dependency-unavailable branches; successful RDKit/Cantera execution is not proven.
- No new workflow or code/test run was performed by this research.
- Next: Batch 253 — exact-commit CI coverage map and integrated learner-path test gap matrix.


## Batch 253 — Exact-Commit CI Coverage and Learner-Path Gaps

- [258 — Exact-Commit CI Coverage Map and Integrated Learner-Path Test Gap Matrix](258-exact-commit-ci-coverage-and-integrated-learner-path-gaps-batch253.md) maps the 655-test CI summary across 63 test modules and architecture layers.
- Clarifies regression/metamorphic coverage vs independent oracles, optional Chemistry dependency-unavailable paths, component integration vs full learner-path integration, and skipped topic benchmark.
- No new tests/workflows or implementation changes.
- Next: Batch 254 — capability-by-capability test adequacy, oracle independence and missing boundary matrix.


## Batch 254 — Capability Test Adequacy and Oracle Gaps

- [259 — Capability Test Adequacy, Oracle and Boundary Matrix](259-capability-test-adequacy-oracle-and-boundary-matrix-batch254.md) maps all 58 subject-specific capabilities to exact-commit test evidence and missing boundaries.
- Distinguishes direct matrix tests, optional adapter success paths, generated formula regression, metamorphic checks and independent external oracle evidence.
- No tests or implementation changes.
- Next: Batch 255 — oracle candidate selection and domain reference protocol for all 25 subjects.


## Batch 255 — Independent Oracle Strategy for All 25 Subjects

- [260 — Independent Oracle Candidate Selection and Domain Reference Protocol for All 25 Subjects](260-independent-oracle-candidate-selection-all-25-subjects-batch255.md) maps oracle/reference strategies for all 25 subject engines.
- Defines A0–A3, independent implementation criteria, metamorphic test rules, domain standards/reference data and human/learner evaluation.
- Includes peer-reviewed software testing and AI tutoring evidence; no dependency/test changes and no capability assurance promotion.
- Next: Batch 256 — oracle independence audit for existing 58 capabilities and test fixture provenance.


## Batch 256 — Oracle Independence and Fixture Provenance

- [261 — Oracle Independence Audit for Existing 58 Capabilities and Test Fixture Provenance](261-oracle-independence-and-fixture-provenance-audit-batch256.md) distinguishes exact-commit regression evidence from independent oracles.
- No complete A1/A2 oracle receipt was found for the 58 capabilities; fixture provenance and external reference binding are required.
- No tests or implementation changes.
- Next: Batch 257 — 58-capability oracle fixture backlog, dataset licensing and offline reference snapshot plan.


## Batch 257 — Oracle Fixture Backlog and Licensing

- [262 — 58-Capability Oracle Fixture Backlog, Dataset Licensing and Offline Reference Snapshot Plan](262-oracle-fixture-backlog-licensing-and-offline-snapshots-batch257.md) defines lawful fixture acquisition and offline snapshots.
- Identifies NC datasets, mixed treebank licenses, contributor-specific data rights, restricted standards and package license checks.
- No datasets or fixtures downloaded/created; no dependency or test changes.
- Next: Batch 258 — offline fixture manifest schema, reference snapshot versioning and refresh controls.


## Batch 258 — Offline Fixture Manifest and Refresh Controls

- [263 — Offline Fixture Manifest Schema, Reference Snapshot Versioning and Refresh Controls](263-offline-fixture-manifest-schema-versioning-and-refresh-controls-batch258.md) defines the reference/fixture schema, digest chain, rights gate and immutable refresh lifecycle.
- CI uses pinned offline fixtures; source refresh is a separate reviewed workflow.
- No data or fixtures downloaded/created.
- Next: Batch 259 — oracle snapshot refresh security, supply-chain integrity and reference drift detection.


## Batch 259 — Snapshot Security and Supply-Chain Integrity

- [264 — Oracle Snapshot Refresh Security, Supply-Chain Integrity and Reference Drift Detection](264-oracle-snapshot-security-supply-chain-and-drift-detection-batch259.md) specifies source acquisition isolation, signature/provenance, drift detection, promotion and rollback.
- No downloader, verifier, refresh tool or test was implemented.
- Next: Batch 260 — final oracle evidence readiness matrix and PR0/PR5 dependency boundary.


## Batch 260 — Final Oracle Readiness and PR0/PR5 Boundary

- [265 — Final Oracle Evidence Readiness Matrix and PR0/PR5 Dependency Boundary](265-final-oracle-readiness-matrix-and-pr0-pr5-boundary-batch260.md) consolidates all 25 subjects/58 capabilities.
- No A1/A2 oracle receipt or measured/enforced resource budget is established; PR0, PR5 and PR6 responsibilities are separated.
- No implementation or deployment changes.
- Next: Batch 261 — final architecture decision pack, owner approval checklist and implementation authorization boundary.


## Batch 261 — Final Architecture Decision Pack

- [266 — Final Architecture Decision Pack, Owner Approval Checklist and Implementation Authorization Boundary](266-final-architecture-decision-pack-and-approval-boundary-batch261.md) consolidates D-01–D-14 and the PR0–PR11 approval gates.
- All 14 decisions remain pending; architecture is not frozen and PR0 is not authorized.
- No implementation, merge or deployment changes.
- Next: Batch 262 — final research closure audit and master architecture cross-reference integrity.


## Batch 262 — Final Research Closure and Cross-Reference Audit

- [267 — Final Research Closure Audit and Master Architecture Cross-Reference Integrity](267-final-research-closure-and-cross-reference-integrity-audit-batch262.md) verifies all 21 documents for Batches 241–261, unique document IDs and matching links.
- Corrects stale status summaries and clarifies that the last recorded main SHA is historical, not a verified current branch head.
- D-01–D-14 remain pending; architecture is not frozen and PR0 is not authorized.
- No source, test, dependency, database, merge or deployment changes.
- Next: Batch 263 — current main baseline revalidation and PR0 preflight evidence checklist.


## Batch 263 — Current Main Baseline and PR0 Preflight

- [268 — Current Main Baseline Revalidation and PR0 Preflight Evidence Checklist](268-current-main-baseline-revalidation-and-pr0-preflight-checklist-batch263.md) re-establishes main HEAD and confirms 41 critical source/test file SHAs.
- PR0 preflight gates are specified; PR0 remains not authorized.
- No parser, import guard, report, tests or implementation changes.
- Next: Batch 264 — PR0 static parser implementation risk review and minimal safe file/module impact map.


## Batch 264 — PR0 Static Parser Risk and File Impact

- [269 — PR0 Static Parser Implementation Risk Review and Minimal Safe File/Module Impact Map](269-pr0-static-parser-risk-review-and-minimal-file-impact-map-batch264.md) separates pure AST parsing from the existing runtime dependency audit.
- Proposes a minimal report-only footprint; exact CI workflow path remains unresolved and must not be guessed.
- No implementation or tests changed.
- Next: Batch 265 — PR0 parser test fixture catalogue and static grammar coverage matrix.


## Batch 265 — PR0 Parser Grammar Test Catalogue

- [270 — PR0 Parser Test Fixture Catalogue and Static Grammar Coverage Matrix](270-pr0-parser-test-fixture-catalogue-and-grammar-coverage-batch265.md) defines positive/negative AST fixtures, cross-file invariants and restricted generated-test parsing.
- Parser tests remain non-executing and separate from runtime/handler tests.
- No tests or fixtures created.
- Next: Batch 266 — PR0 static parser output contract, finding code registry and error precedence.


## Batch 264 — PR0 Static Parser Risk Review

- [269 — PR0 Static Parser Implementation Risk Review and Minimal Safe File/Module Impact Map](269-pr0-static-parser-risk-review-and-minimal-file-impact-map-batch264.md) identifies the existing dependency audit as runtime-backed and unsafe to reuse as a static-only parser.
- Exact CI evidence confirms 655 Python tests, 2 browser tests, frontend build and disposable migration validation passed; topic-benchmark was skipped.
- PR0 should use a standard-library-only static parser and a separate CI job; exact workflow path remains unresolved.
- No implementation, tests, dependencies or workflow changes.

## Batch 265 — PR0 Parser Grammar Test Catalogue

- [270 — PR0 Parser Test Fixture Catalogue and Static Grammar Coverage Matrix](270-pr0-parser-test-fixture-catalogue-and-grammar-coverage-batch265.md) defines positive/negative AST fixtures, cross-file invariants and restricted generated-test parsing.
- Parser tests remain non-executing and separate from runtime/handler tests.
- No tests or fixtures created.
- Next: Batch 266 — PR0 static parser output contract, finding code registry and error precedence.


## Batch 266 — PR0 Static Parser Output Contract

- [271 — PR0 Static Parser Output Contract, Finding Code Registry and Error Precedence](271-pr0-static-parser-output-contract-finding-code-registry-and-error-precedence-batch266.md) defines the deterministic report envelope, record/relationship contracts, unresolved syntax and stable finding codes.
- Defines failure precedence, cascade suppression and COMPLETE/PARTIAL/FAILED status derivation.
- Separates source/AST evidence from runtime, CI, oracle, resource and learner-facing evidence.
- No schema, parser, tests, dependencies or workflow changes.
- Next: Batch 267 — PR0 report schema draft, JSON Schema validator compatibility and JCS library selection.


## Batch 267 — PR0 Report Schema and JCS Tooling

- [272 — PR0 Report Schema Draft, JSON Schema Validator Compatibility and JCS Library Selection](272-pr0-report-schema-jsonschema-and-jcs-library-selection-batch267.md) recommends Draft 2020-12 and a separate semantic validator.
- Compares jsonschema 4.26.0 (dev-only Draft 2020-12 validator) and exact JCS release artifacts; jcs 0.3.0 is the leading candidate, with rfc8785 0.1.4 as comparator pending local RFC vector reproduction.
- All tooling remains development-only; no dependency or schema was added.
- Next: Batch 268 — PR0 dependency provenance, exact release pinning and cross-implementation conformance test plan.


### Batch 267 supplementary provenance update

- jcs 0.3.0 release/tag, wheel/sdist hashes, Apache-2.0 + PSF license files, conformance test sources, multi-platform CI and PyPI provenance were verified.
- jsonschema 4.26.0 metadata and Draft 2020-12 support were verified; it remains development-only.
- rfc8785 0.1.4 published artifact metadata differs from its current main branch project metadata; do not assume the current branch is the published release.
- No dependencies installed; next: Batch 268 — dependency provenance and cross-implementation conformance test plan.


## Batch 268 — PR0 Dependency Provenance and JCS Conformance

- [273 — PR0 Dependency Lock Provenance and JCS Conformance Test Plan](273-pr0-dependency-lock-provenance-and-jcs-conformance-test-plan-batch268.md) records exact package artifacts, license/source provenance and test coverage.
- Defines RFC Appendix B numeric and Unicode/property-order vectors, differential/metamorphic tests and Draft 2020-12 schema validation.
- jcs 0.3.0 and jsonschema 4.26.0 remain proposed audit-only pins; no packages installed.
- Next: Batch 269 — PR0 strict JSON input, duplicate-key rejection and canonical payload boundary.


## Batch 269 — PR0 Strict JSON and Digest Boundaries

- [274 — PR0 Strict JSON Input, Duplicate-Key Rejection and Canonical Payload Boundary](274-pr0-strict-json-input-duplicate-key-and-canonical-payload-boundary-batch269.md) defines strict JSON parsing, duplicate-key rejection, safe numeric/Unicode rules and resource ceilings.
- Separates source-manifest, deterministic report-content and volatile execution-receipt digests using domain separation.
- Limits remain proposals pending measurement; no parser, schema, dependency or workflow changes.
- Next: Batch 270 — PR0 source manifest acquisition, repository-root containment and symlink/path threat model.


## Batch 270 — PR0 Source Manifest and Path Security

- [275 — PR0 Source Manifest Acquisition, Repository-Root Containment and Symlink/Path Threat Model](275-pr0-source-manifest-acquisition-and-path-containment-threat-model-batch270.md) specifies exact-commit Git object acquisition and Git tree mode checks.
- Rejects symlinks, submodules, LFS pointers, path traversal, case/Unicode collisions and mutable working-tree source reads.
- No parser, manifest, tests, dependencies or workflow changes.
- Next: Batch 271 — PR0 source manifest coverage, explicit path set and commit-to-report traceability matrix.


## Batch 271 — PR0 Source Manifest and Traceability Matrix

- [276 — PR0 Source Manifest Coverage, Explicit Path Set and Commit-to-Report Traceability Matrix](276-pr0-source-manifest-coverage-explicit-path-set-and-traceability-matrix-batch271.md) fixes the 33-file application input set and maps extractors to source records.
- All test modules are enumerated from the exact Git tree; the baseline test-file count remains unknown until preflight.
- Defines complete source-to-report traceability and keeps CI/test/oracle evidence distinct.
- No manifest, parser, tests or implementation created.
- Next: Batch 272 — PR0 static parser source-span semantics, Unicode columns and raw blob mapping.


## Batch 272 — PR0 Source-Span and Unicode Byte Mapping

- [277 — PR0 Static Parser Source-Span Semantics, Unicode Columns and Raw Blob Mapping](277-pr0-source-span-utf8-byte-column-and-raw-blob-mapping-batch272.md) specifies AST byte-column mapping to exact Git blob bytes.
- Separates AST UTF-8 byte columns from tokenize Unicode code-point columns; covers Bangla/emoji, tabs, line endings, multi-source provenance and span digests.
- No parser or tests created.
- Next: Batch 273 — PR0 parser runtime version pin, AST grammar compatibility and cross-version reproducibility.


## Batch 273 — PR0 Python Runtime and AST Grammar

- [278 — PR0 Parser Runtime Version Pin, AST Grammar Compatibility and Cross-Version Reproducibility](278-pr0-python-runtime-pin-ast-grammar-and-cross-version-reproducibility-batch273.md) binds the canonical parser to the verified CPython 3.12.16 baseline.
- Documents PEP 695/701, 3.13 AST field/API changes and 3.14 TemplateStr/Interpolation changes.
- Defines shadow-only cross-version comparison; no runtime upgrade or CI changes.
- Next: Batch 274 — PR0 AST extractor grammar: literal resolution, unsupported syntax and confidence classification.


## Batch 274 — PR0 AST Extractor Grammar

- [279 — PR0 AST Extractor Grammar: Literal Resolution, Unsupported Syntax and Confidence Classification](279-pr0-ast-extractor-grammar-literal-resolution-and-confidence-classification-batch274.md) defines exact patterns for EX01–EX18.
- Separates exact literal/symbol/pattern evidence from partial, dynamic and unsupported syntax; no arbitrary evaluation.
- No parser, tests or fixtures created.
- Next: Batch 275 — PR0 extractor scope control, unsupported syntax coverage and false-positive/negative evaluation plan.


## Batch 275 — PR0 Extractor Coverage and FP/FN Evaluation

- [280 — PR0 Extractor Scope Control, Unsupported Syntax Coverage and False-Positive/Negative Evaluation Plan](280-pr0-extractor-scope-control-coverage-and-fp-fn-evaluation-batch275.md) defines broad candidate discovery, classification coverage, gold precision/recall and mutation-based review.
- Requires every candidate node to be resolved, explicitly unresolved, unsupported or excluded with reason.
- No parser, tests or fixtures created.
- Next: Batch 276 — PR0 candidate discovery grammar and broad AST sweep: preventing silent omission.


## Batch 276 — PR0 Broad AST Candidate Discovery

- [281 — PR0 Candidate Discovery Grammar and Broad AST Sweep: Preventing Silent Omission](281-pr0-candidate-discovery-broad-ast-sweep-and-silent-omission-controls-batch276.md) defines broad candidate discovery before exact extraction.
- Adds candidate detector IDs, scope/binding inventory, shadowing/mutation/control-flow detection and a per-file coverage matrix.
- No parser, tests or fixtures created.
- Next: Batch 277 — PR0 scope/binding resolution proofs and interprocedural boundary for shared registrations and tests.


## Batch 277 — PR0 Binding Proofs and Interprocedural Boundary

- [282 — PR0 Scope/Binding Resolution Proofs and Interprocedural Boundary for Shared Registrations and Tests](282-pr0-binding-resolution-proofs-and-interprocedural-boundary-batch277.md) defines six exact static binding/forwarding proofs.
- Limits interprocedural analysis to the documented constructor, shared-registration, direct-handler, registry and one-level test-helper patterns.
- Adds mutation/alias invalidation and source-bound proof receipts; no parser or tests created.
- Next: Batch 278 — PR0 source-scope mutation and adversarial binding test catalogue.


## Batch 278 — PR0 Adversarial Binding Mutation Catalogue

- [283 — PR0 Source-Scope Mutation and Adversarial Binding Test Catalogue](283-pr0-binding-mutation-and-adversarial-scope-test-catalogue-batch278.md) defines 80 mutation cases and BND001–BND020 findings.
- Covers shadowing, closure capture, registration loops, constructor identity, helper forwarding, mutation, decorators and scope bindings.
- No parser or tests created.
- Next: Batch 279 — PR0 source-to-report proof graph, dependency ordering and incremental revalidation.


## Batch 279 — PR0 Proof Graph and Incremental Revalidation

- [284 — PR0 Source-to-Report Proof Graph, Dependency Ordering and Incremental Revalidation](284-pr0-source-to-report-proof-graph-and-incremental-revalidation-batch279.md) defines source-to-report evidence graph and invalidation dependencies.
- Requires topological proof resolution, cycle detection and no stale descendants; initial PR0 remains full-scan.
- No parser, cache or CI changes.
- Next: Batch 280 — PR0 error recovery, partial reports and failure-atomic artifact publication.


## Batch 280 — PR0 Error Recovery and Artifact Publication

- [285 — PR0 Error Recovery, Partial Reports and Failure-Atomic Artifact Publication](285-pr0-error-recovery-partial-reports-and-failure-atomic-publication-batch280.md) defines fatal/partial recovery, isolated workers and publishability gates.
- Requires one validated archive with report/receipt together, unique attempt names and no stale-success artifact after failure.
- No parser, artifact or workflow changes.
- Next: Batch 281 — PR0 CI workflow integration, permissions, action pinning and artifact retention design.


## Batch 281 — PR0 CI Workflow Security and Artifact Retention

- [286 — PR0 CI Workflow Integration, Permissions, Action Pinning and Artifact Retention Design](286-pr0-ci-workflow-permissions-action-pinning-and-artifact-retention-batch281.md) proposes a separate least-privilege report-only workflow.
- Existing workflow YAML path remains unverified; no guessed path edited. Historical action tags resolved to SHAs and emitted Node 20 deprecation warnings.
- Defines pull_request-only execution, read-only permissions, no secrets, full-SHA pins, exact Python runtime, artifact retention and hard egress limitation.
- No workflow or branch protection changes.
- Next: Batch 282 — PR0 required-check semantics, merge gate and CI evidence provenance.


## Batch 282 — PR0 Required-Check Semantics and CI Provenance

- [287 — PR0 Required-Check Semantics, Merge Gate and CI Evidence Provenance](287-pr0-required-check-semantics-merge-gate-and-ci-provenance-batch282.md) defines the exact pass/fail contract.
- Prevents skipped/neutral jobs from being interpreted as a valid audit; includes merge_group when merge queue is active.
- Binds native Actions check and post-upload artifact metadata to exact commit/run/attempt.
- No workflow or branch protection changes.
- Next: Batch 283 — PR0 merge queue, branch protection and required-check configuration audit.


## Batch 283 — PR0 Branch Protection and Merge Queue Audit

- [288 — PR0 Merge Queue, Branch Protection and Required-Check Configuration Audit](288-pr0-branch-protection-merge-queue-and-required-check-audit-batch283.md) verifies current CI job outcomes.
- migration-validation, web-build and unit-tests passed; topic-benchmark was skipped.
- Branch protection, rulesets, merge queue, required checks and expected GitHub App remain unknown; no settings changed.
- Next: Batch 284 — PR0 CI run evidence reconciliation, test-count discrepancy and artifact gap.


## Batch 284 — PR0 CI Test Count Reconciliation

- [289 — PR0 CI Run Evidence Reconciliation, Test Count Discrepancy and Artifact Gap](289-pr0-ci-run-test-count-reconciliation-and-artifact-gap-batch284.md) resolves the historical 655/654 discrepancy.
- 654 test lines plus one ONNX-warning-interleaved split test = 655 unique fully qualified tests; all passed.
- No workflow artifacts were attached; benchmark job was skipped.
- No tests rerun or CI changes.
- Next: Batch 285 — PR0 machine-readable test evidence receipt and test-result reconciliation schema.


## Batch 285 — PR0 Machine-Readable Test Evidence

- [290 — PR0 Machine-Readable Test Evidence Receipt and Test-Result Reconciliation Schema](290-pr0-machine-readable-test-evidence-receipt-and-result-schema-batch285.md) defines canonical JSON from unittest TestResult callbacks.
- Separates top-level tests, subtests, skips, expected failures, collection errors and execution receipt.
- No test runner, schema or workflow changes.
- Next: Batch 286 — PR0 historical CI evidence bundle reconstruction and provenance completeness matrix.


## Batch 286 — PR0 Historical CI Evidence Completeness

- [291 — PR0 Historical CI Evidence Bundle Reconstruction and Provenance Completeness Matrix](291-pr0-historical-ci-evidence-provenance-completeness-matrix-batch286.md) maps direct, reconstructed, missing and unknown fields.
- Captures three completed job logs and the skipped benchmark; no historical artifacts exist and none were fabricated.
- Records current checkout credential persistence and dependency-scope findings for a future separate PR0 workflow.
- No tests rerun or CI/source changes.
- Next: Batch 287 — PR0 audit-only dependency lock, wheel provenance and minimal SBOM.


## Batch 287 — PR0 Audit Dependencies and Minimal SBOM

- [292 — PR0 Audit-Only Dependency Lock, Wheel Provenance and Minimal SBOM](292-pr0-audit-only-dependency-lock-wheel-provenance-and-minimal-sbom-batch287.md) recommends JCS 0.3.0 and jsonschema 4.26.0 as CI-only candidates.
- Defines transitive hash locking, offline wheelhouse, no optional extras, and a minimal CycloneDX 1.6 SBOM path without adding a large generator to the parser runtime.
- No packages installed or lockfile changed.
- Next: Batch 288 — PR0 JCS canonicalization edge cases, RFC 8785 golden vectors and cross-language parity.


## Batch 288 — PR0 JCS Canonicalization and Cross-Language Parity

- [293 — PR0 JCS Canonicalization Edge Cases, RFC 8785 Golden Vectors and Cross-Language Parity](293-pr0-jcs-canonicalization-edge-cases-and-cross-language-parity-batch288.md) defines full RFC 8785 test coverage and Python/ECMAScript byte parity.
- Highlights UTF-16 key sorting, Unicode preservation, safe integers, float formatting, negative zero, duplicate keys and invalid surrogates.
- No package or code changes.
- Next: Batch 289 — PR0 strict JSON parsing, duplicate-key detection and I-JSON admission boundary.


## Batch 289 — PR0 Strict JSON Admission

- [294 — PR0 Strict JSON Parsing, Duplicate-Key Detection and I-JSON Admission Boundary](294-pr0-strict-json-parsing-duplicate-key-and-ijson-admission-batch289.md) defines the strict JSON boundary before schema validation/JCS.
- Adds byte/depth/type limits, duplicate-key and numeric hooks, Unicode checks, local schema refs and strict worker IPC.
- No parser, schema or tests created.
- Next: Batch 290 — PR0 JSON Schema contract architecture, structural vs semantic validation and local reference registry.


## Batch 290 — PR0 JSON Schema and Semantic Validation

- [295 — PR0 JSON Schema Contract Architecture, Structural vs Semantic Validation and Local Reference Registry](295-pr0-json-schema-contract-architecture-and-semantic-validation-batch290.md) defines versioned Draft 2020-12 schema modules.
- Uses local-only references, structural/semantic separation, deterministic error ordering and fail-closed COMPLETE/PARTIAL/FAILED variants.
- No schema or validator code created.
- Next: Batch 291 — PR0 semantic validator invariants, cross-record referential integrity and status derivation.


## Batch 291 — PR0 Semantic Validator and Status Derivation

- [296 — PR0 Semantic Validator Invariants, Cross-Record Referential Integrity and Status Derivation](296-pr0-semantic-validator-invariants-and-status-derivation-batch291.md) defines S0–S10 semantic invariants and SEM001–SEM025.
- Reconciles the 111 registration rows and retains the known six missing-validator/two-orphan parity findings.
- Separates baseline drift from source inconsistency and defines COMPLETE/PARTIAL/FAILED.
- No validator or tests created.
- Next: Batch 292 — PR0 semantic validator adversarial fixtures, mutation testing and false-status prevention.


## Batch 292 — PR0 Semantic Validator Adversarial Fixtures

- [297 — PR0 Semantic Validator Adversarial Fixtures, Mutation Testing and False-Status Prevention](297-pr0-semantic-validator-adversarial-fixtures-and-status-safety-batch292.md) defines positive/negative semantic fixtures for SEM001–SEM025.
- Establishes report-status derivation and false-COMPLETE prevention with FAILED > PARTIAL > COMPLETE precedence.
- No validator or tests created.
- Next: Batch 293 — PR0 canonical report field-level contract and record identity schema.


## Batch 293 — PR0 Canonical Report Fields and Record Identity

- [298 — PR0 Canonical Report Field-Level Contract and Record Identity Schema](298-pr0-canonical-report-field-contract-and-record-identity-schema-batch293.md) defines the report and every record family.
- Separates semantic IDs, source locators, candidate/proof/edge/finding IDs and the external execution receipt.
- No schemas or code created.
- Next: Batch 294 — PR0 stable ID hashing, canonical report projection and schema evolution compatibility.


## Batch 294 — PR0 Stable IDs and Schema Evolution

- [299 — PR0 Stable ID Hashing, Canonical Report Projection and Schema Evolution Compatibility](299-pr0-stable-id-hashing-canonical-projection-and-schema-evolution-batch294.md) defines stable semantic IDs and source-bound proof IDs.
- Specifies canonical array order, domain-separated digests, strict schema versioning and historical verification.
- No serializer or ID generator created.
- Next: Batch 295 — PR0 canonical serialization pipeline, deterministic ordering and digest golden-file protocol.


## Batch 295 — PR0 Canonical Serialization and Golden Vectors

- [300 — PR0 Canonical Serialization Pipeline, Deterministic Ordering and Digest Golden-File Protocol](300-pr0-canonical-serialization-ordering-and-digest-golden-file-protocol-batch295.md) specifies deterministic projection, array ordering and digest generation.
- Defines golden reports and cross-language/fresh-process parity requirements.
- No serializer or fixtures created.
- Next: Batch 296 — PR0 report/receipt/artifact integrity chain and post-upload verification protocol.


## Batch 296 — PR0 Artifact Integrity and Post-Upload Verification

- [301 — PR0 Report/Receipt/Artifact Integrity Chain and Post-Upload Verification Protocol](301-pr0-report-receipt-artifact-integrity-and-post-upload-verification-batch296.md) defines the complete hash chain and exact-ID artifact read-back.
- Requires immutable artifact, SHA-256 digest match, safe extraction, member verification and post-upload receipt.
- No workflow or artifact changes.
- Next: Batch 297 — PR0 artifact threat model, archive extraction safety and retention/deletion controls.


## Batch 297 — PR0 Artifact Threat Model and Retention

- [302 — PR0 Artifact Threat Model, Archive Extraction Safety and Retention/Deletion Controls](302-pr0-artifact-threat-model-safe-extraction-and-retention-controls-batch297.md) defines safe archive handling and artifact lifecycle controls.
- Covers path traversal, ZIP bombs, symlinks, duplicate names, immutable artifact IDs, deletion/expiry and hash-vs-signature boundaries.
- No workflow or storage changes.
- Next: Batch 298 — PR0 artifact attestation, OIDC permissions and provenance trust-policy decision.


## Batch 298 — PR0 Artifact Attestation and OIDC Trust Policy

- [303 — PR0 Artifact Attestation, OIDC Permissions and Provenance Trust-Policy Decision](303-pr0-artifact-attestation-oidc-and-provenance-trust-policy-batch298.md) confirms feature eligibility for the public repository.
- Recommends no attestation on each PR; optional isolated protected-main baseline attestation only after approval.
- Keeps id-token:write and attestations:write out of the untrusted parser job.
- No OIDC or workflow changes.
- Next: Batch 299 — PR0 architecture research closure, unresolved decisions and owner approval readiness.


## Batch 299 — PR0 Architecture Research Closure and Owner Approval Readiness

- [304 — PR0 Architecture Research Closure, Unresolved Decisions and Owner Approval Readiness](304-pr0-architecture-research-closure-unresolved-decisions-and-owner-approval-readiness-batch299.md) consolidates the PR0 research tranche and the outstanding owner decisions.
- D-01–D-14 remain pending; architecture freeze and implementation authorization are not granted.
- Reverification of the current source tree and exact CI workflow path is mandatory before any implementation.
- No parser, schema, tests, fixtures, CI, OIDC, attestation, source, merge or deployment changes.
- Next: owner review of the canonical decision register and explicit authorization packet; no automatic implementation transition.


## Batch 300 — PR0 Owner Decision Impact Brief

- [305 — PR0 Owner Decision Impact Brief: D-01–D-14 Dependencies, Trade-offs and Evidence Gaps](305-pr0-owner-decision-impact-brief-d01-d14-batch300.md) explains each pending decision, its recorded default, supporting evidence, trade-offs and implementation dependencies.
- Does not change Document 238 or approve any decision. D-01–D-14 remain pending; implementation, merge and deployment remain unauthorized.
- No parser, schema, tests, CI, OIDC, attestation or source changes.
- Next: owner review of the canonical decision register or a specifically identified research gap.


## Batch 301 — D-03 Canonical Capability ID Grammar Conflict Audit

- [306 — D-03 Canonical Capability ID Grammar Conflict Audit and Resolution Gate](306-d03-canonical-capability-id-grammar-conflict-audit-batch301.md) identifies inconsistent literal ID formats between the owner decision register and the detailed identity specification.
- Shows the effect on all contract/runtime/client/persistence layers and documents three resolution options without choosing for the owner.
- D-03 remains pending; no canonical ID/schema/code changes.
- Next: Batch 302 — D-01 canonical capability contract source audit: CapabilitySpec and Pydantic model coverage.


## Batch 301 — PR0 Workflow Action Pinning and Runner Reproducibility

- [306 — PR0 Workflow Dependency Lock, Action SHA Pinning and Runner Reproducibility Audit](306-pr0-workflow-dependency-lock-action-sha-and-runner-reproducibility-audit-batch301.md) verifies three historical action SHAs and checks the workflow dependency lock path.
- GitHub documents generated actions.lock via gh actions-lock; workflow source path remains unavailable and .github/workflows/actions.lock is absent on main.
- No workflow or action changes.
- Next: Batch 302 — PR0 implementation preflight evidence packet and final technical blocker matrix.


## Batch 302 — D-01 CapabilitySpec and Pydantic Model Coverage Audit

- [307 — D-01 Canonical Capability Contract Source Audit: CapabilitySpec and Pydantic Model Coverage](307-d01-capabilityspec-and-pydantic-model-coverage-audit-batch302.md) audits the current CapabilitySpec, catalog, API models, dependency declaration and all 25 subject engine modules.
- Finds no capability-specific Pydantic model references in CapabilitySpec or the 25 subject modules; catalog schema fields remain placeholders and the catalog is runtime-backed, not static.
- D-01 remains pending; no models, schemas, tests, dependencies or source changes.
- Next: Batch 303 — D-02 retrieval identity audit: domain_query and knowledge_search behavioral equivalence.


## Batch 303 — D-02 Retrieval Identity Audit

- [308 — D-02 Retrieval Identity Audit: domain_query and knowledge_search Behavioral Equivalence](308-d02-retrieval-identity-domain-query-knowledge-search-audit-batch303.md) confirms both declarations currently share one handler and identifies router/validator/test parity gaps.
- D-02 remains pending; no alias, route, validator or API changes.
- Next: Batch 304 — D-04 Subject Registry and alias normalization audit: canonical IDs, collisions and API/router drift.


## Batch 304 — D-04 Subject Registry and Alias Normalization Audit

- [309 — D-04 Subject Registry and Alias Normalization Audit: Canonical IDs, Collisions and API/Router Drift](309-d04-subject-registry-alias-normalization-and-api-router-drift-batch304.md) compares GlobalCore, QuestionRouter, LessonRequest, persistence and library_health.
- Finds alias-set drift and an unreachable geo normalization branch; D-04 remains pending.
- No SubjectRegistry, alias, API or persistence changes.
- Next: Batch 305 — D-05 schema dialect and validation compatibility audit: Pydantic v2, JSON Schema 2020-12 and OpenAPI 3.1.2.


## Batch 305 — D-05 Schema Dialect and Validation Compatibility Audit

- [310 — D-05 Schema Dialect and Validation Compatibility Audit: Pydantic v2, JSON Schema 2020-12 and OpenAPI 3.1.2](310-d05-schema-dialect-pydantic-openapi-compatibility-audit-batch305.md) compares repository pins and official framework/standard behavior.
- Identifies FastAPI's documented 3.1.0 default versus the proposed 3.1.2 contract, plus format-assertion and strict JSON/Python differences.
- D-05 remains pending; no schema or dependency changes.
- Next: Batch 306 — D-06 canonical digest audit: RFC 8785 JCS, Python json.dumps and cross-language numeric semantics.


## Batch 306 — D-06 Canonical Digest Audit

- [311 — D-06 Canonical Digest Audit: RFC 8785 JCS, Python json.dumps and Cross-Language Numeric Semantics](311-d06-canonical-digest-rfc8785-jcs-and-cross-language-semantics-batch306.md) distinguishes the current catalog fingerprint from a true cross-language canonical digest.
- Specifies JCS constraints, numeric/Unicode hazards, digest domain separation and the required golden vectors.
- D-06 remains pending; no serializer or code changes.
- Next: Batch 307 — D-07 raw JSON ingress audit: duplicate keys, body limits, non-finite numbers and parse-before-validation risks.


## Batch 307 — D-07 Raw JSON Ingress Audit

- [312 — D-07 Raw JSON Ingress Audit: Duplicate Keys, Body Limits, Non-Finite Numbers and Parse-Before-Validation Risks](312-d07-raw-json-ingress-duplicate-keys-body-limits-and-parse-order-audit-batch307.md) identifies missing application-level strict ingress guarantees and the parse-before-rate-limit ordering.
- Defines a bounded one-parser design while preserving guest/authenticated behavior.
- D-07 remains pending; no middleware or API changes.
- Next: Batch 308 — D-08 explicit subject selection and capability routing audit: subject ownership, grounding and retrieval fallback.


## Batch 308 — D-08 Explicit Subject Selection and Capability Routing Audit

- [313 — D-08 Explicit Subject Selection and Capability Routing Audit: Subject Ownership, Grounding and Retrieval Fallback](313-d08-explicit-subject-selection-and-capability-routing-audit-batch308.md) audits router grounding, planner membership, orchestrator plan binding and API subject override.
- Finds cross-subject guards, but explicit selection discards valid same-subject grounded capabilities in favor of domain_query; D-08 remains pending.
- No routing or source changes.
- Next: Batch 309 — D-09 capability routing disposition audit: LLM-selectable, structured-input-only, internal and blocked states.


## Batch 309 — D-09 Capability Routing Disposition Audit

- [314 — D-09 Capability Routing Disposition Audit: LLM-Selectable, Structured-Input-Only, Internal and Blocked States](314-d09-capability-routing-disposition-and-policy-enforcement-audit-batch309.md) compares the 58-row register with router/planner/validator enforcement.
- Finds a BLOCKED chemistry capability exposed in the model route, SIO free-text exposure without typed schemas, and missing LS/validator parity.
- D-09 remains pending; no runtime policy changes.
- Next: Batch 310 — D-10 validator policy source audit: structural validation, semantic checks and pre-execution authorization boundary.


## Batch 310 — D-10 Validator Policy Source Audit

- [315 — D-10 Validator Policy Source Audit: Structural Validation, Semantic Checks and Pre-Execution Authorization Boundary](315-d10-validator-structural-semantic-and-authorization-boundary-audit-batch310.md) distinguishes structural checks, recomputation, oracle assurance and pre-execution authorization.
- Finds 40/58 subject-specific rows missing validator allowlist coverage, late validation, and review outputs still display-allowed.
- D-10 remains pending; no validator changes.
- Next: Batch 311 — D-11 runtime admission and resource budget audit: dependency readiness, concurrency, timeouts and cancellation.


## Batch 311 — D-11 Runtime Admission and Resource Budget Audit

- [316 — D-11 Runtime Admission and Resource Budget Audit: Dependency Readiness, Concurrency, Timeouts and Cancellation](316-d11-runtime-admission-resource-budget-and-worker-audit-batch311.md) audits engine execution, dependency readiness, rate limits, Render topology and voice background jobs.
- Finds lazy loading without runtime admission, no per-capability timeout/resource isolation, and no separate worker service in the Render manifest.
- D-11 remains pending; no runtime or infrastructure changes.
- Next: Batch 312 — D-12 pilot capability selection audit: Physics linear_kinematics and ICT base_conversion.


## Batch 312 — D-12 Pilot Capability Selection Audit

- [317 — D-12 Pilot Capability Selection Audit: Physics linear_kinematics and ICT base_conversion](317-d12-pilot-capability-selection-and-evidence-audit-batch312.md) audits handler contracts, validator checks, test evidence and exact numeric interoperability.
- Identifies SIO/free-text mismatch for physics and a large-integer JSON/JCS risk for ICT; both pilots remain report-only and unauthorized.
- No schemas, tests, code or route changes.
- Next: Batch 313 — D-13 rollout sequence audit: report-only, shadow schema, shadow routing, canary and rollback gates.


## Batch 313 — D-13 Rollout Sequence Audit

- [318 — D-13 Rollout Sequence Audit: Report-Only, Shadow Schema, Shadow Routing, Canary and Rollback Gates](318-d13-staged-rollout-ci-trust-and-rollback-audit-batch313.md) audits current workflows, trust permissions, runtime versions and deployment uncertainty.
- Defines six staged rollout gates and rollback triggers; no report success automatically authorizes live routing or deployment.
- D-13 remains pending; no workflow or deployment changes.
- Next: Batch 314 — D-14 approval boundary audit: architecture freeze, implementation, merge and deployment as separate authorizations.


## Batch 314 — D-14 Approval Boundary Audit

- [319 — D-14 Approval Boundary Audit: Architecture Freeze, Implementation, Merge and Deployment as Separate Authorizations](319-d14-approval-boundary-architecture-implementation-merge-deployment-audit-batch314.md) formalizes non-transitive approval stages and exact commit/path/environment binding.
- Confirms main branch protected=false and no rulesets returned; external auto-deploy remains unverified.
- Clarifies research allow/next is documentation-only, not implementation/merge/deployment permission.
- D-14 remains pending; no settings or source changes.
- Next: Batch 315 — PR0 research-to-implementation handoff checklist: source refresh, owner decisions, scope freeze and safe first commit.


## Batch 315 — PR0 Research-to-Implementation Handoff Checklist

- [320 — PR0 Research-to-Implementation Handoff Checklist: Source Refresh, Owner Decisions, Scope Freeze and Safe First Commit](320-pr0-research-to-implementation-handoff-checklist-batch315.md) defines the preflight, isolated first slice, implementation gates and hard stops.
- Proposes a static-only parser package as a future option, not an approved implementation. D-01–D-14 remain pending.
- No source, tests, schemas, workflows, dependencies, merge or deployment changes.
- Next: Batch 316 — PR0 source manifest refresh and critical-file coverage audit.


## Batch 316 — PR0 Source Manifest Refresh and Critical-File Coverage Audit

- [321 — PR0 Source Manifest Refresh and Critical-File Coverage Audit](321-pr0-source-manifest-refresh-and-critical-file-coverage-audit-batch316.md) revalidates all 41 historical critical files at the unchanged main SHA and records 20 supplementary files.
- 41/41 historical SHAs match; expanded candidate scope is at least 61 files and remains non-exhaustive pending frontend/migration/deployment review.
- No parser, source, tests, schema, CI, dependency, merge or deployment changes.
- Next: Batch 317 — PR0 frontend, migration and deployment scope audit: closing remaining 61-file manifest gaps.


## Batch 317 — PR0 Frontend, Migration and Deployment Scope Audit

- [322 — PR0 Frontend, Migration and Deployment Scope Audit: Closing the Remaining 61-File Manifest Gaps](322-pr0-frontend-migration-and-deployment-scope-audit-batch317.md) records verified frontend, audio, Supabase client, API, package, CI and deployment paths.
- Confirms 11 canonical GlobalCore subjects are not selectable in the current frontend subject picker.
- Maps eight Supabase tables and two RPC references; the complete SQL schema, RLS/grants and RPC definitions remain unresolved.
- Inspects the voice-job owner migration and its synthetic-baseline CI validation; no full migration inventory is claimed.
- Repository tree could not be enumerated with the available connector path; manifest remains partial.
- No source, tests, dependencies, migrations, workflows, merge or deployment changes.
- Next: Batch 318 — PR0 full Git-tree enumeration strategy and database contract closure matrix.


## Batch 318 — PR0 Git-Tree Enumeration and Database Contract Closure

- [323 — PR0 Full Git-Tree Enumeration Strategy and Database Contract Closure Matrix](323-pr0-git-tree-enumeration-and-database-contract-closure-matrix-batch318.md) defines a pinned Git Trees API inventory, recursive truncation/subtree handling and exact source hash verification.
- Confirms current connector limitations; full repository tree remains NOT ENUMERATED and the source manifest remains partial.
- Defines eight-table/two-RPC schema, ownership, RLS/grant, function-security and transaction evidence requirements.
- Flags that service-role paths bypass RLS, assessment one-time submission requires atomic SQL enforcement, and rate limiting requires atomic counters.
- Includes official GitHub and Supabase documentation references. No remote DB access or SQL/migration change.
- Next: Batch 319 — PR0 database threat model, RLS policy matrix and RPC transactional invariant review.


## Batch 319 — PR0 Database Threat Model, RLS and RPC Invariants

- [324 — PR0 Database Threat Model, RLS Policy Matrix and RPC Transactional Invariant Review](324-pr0-database-threat-model-rls-policy-and-rpc-transactional-invariants-batch319.md) defines principal boundaries and 20 threat scenarios.
- Adds target CRUD/RLS/grants matrix for the eight known Supabase tables and privilege requirements for the two service-role RPCs.
- Defines atomic assessment submission, rate-limit and voice-job invariants; no live SQL or RLS state is claimed.
- No database access, SQL, migration, tests, source, workflow, merge or deployment changes.
- Next: Batch 320 — PR0 database evidence acquisition plan, read-only catalog queries and synthetic security test design.


## Batch 320 — PR0 Read-Only Database Evidence and Synthetic Security Tests

- [325 — PR0 Database Evidence Acquisition Plan, Read-Only Catalog Queries and Synthetic Security Test Design](325-pr0-database-readonly-catalog-query-and-synthetic-security-test-plan-batch320.md) specifies 15 catalog queries and a least-privilege read-only acquisition boundary.
- Defines redacted evidence receipts, two-user RLS tests, RPC privilege tests and concurrent schedules for assessment, rate limiting and voice jobs.
- Recommends pgTAP plus app-level testing; no remote database access or SQL/test changes.
- Next: Batch 321 — PR0 source manifest closure decision, database evidence blockers and safe handoff criteria.


## Batch 321 — PR0 Source Manifest Closure and Safe Handoff

- [326 — PR0 Source Manifest Closure Decision, Database Evidence Blockers and Safe Handoff Criteria](326-pr0-source-manifest-closure-decision-and-safe-handoff-gates-batch321.md) consolidates source, frontend, migration, live-schema, RLS, RPC and deployment evidence states.
- Defines independent COMPLETE/PARTIAL/FAILED rules and G0–G13 gates.
- Source manifest remains PARTIAL; database assurance remains unverified; PR0 implementation remains NO-GO and unauthorized.
- No source, tests, database, migrations, dependencies, CI, merge or deployment changes.
- Next: Batch 322 — PR0 source manifest handoff packet and owner decision dependency map.


## Batch 322 — PR0 Source Manifest Handoff and Owner Decision Map

- [327 — PR0 Source Manifest Handoff Packet and Owner Decision Dependency Map](327-pr0-source-manifest-handoff-and-owner-decision-dependency-map-batch322.md) consolidates the current evidence and maps D-01–D-14 to PR0 and later packages.
- Distinguishes raw source inventory from canonical identity/digest claims; explicitly identifies D-03/D-06 deferral limits.
- Defines separate approval packets for read-only Git tree access, read-only database evidence and PR0 implementation.
- No approval is inferred: D-01–D-14 remain pending; source manifest partial; database evidence unverified; PR0 unauthorized.
- No source, tests, database, migrations, CI, merge or deployment changes.
- Next: Batch 323 — PR0 evidence ledger normalization and cross-document consistency audit.


## Batch 323 — PR0 Evidence Ledger Normalization and Cross-Document Consistency

- [328 — PR0 Evidence Ledger Normalization and Cross-Document Consistency Audit](328-pr0-evidence-ledger-normalization-and-cross-document-consistency-audit-batch323.md) defines a normalized ledger for source snapshots, paths, artifacts, claims, findings, decisions and gates.
- Introduces E0–E5 evidence levels and rules that prevent source hashes, tests, runtime observations and authoritative reviews from being conflated.
- Corrects stale README status statements about main HEAD, exact workflow paths and the documentation-only research range.
- Preserves overlapping path counts without claiming a unique full-tree manifest.
- Source manifest remains partial; database evidence unverified; D-01–D-14 pending; PR0 unauthorized.
- No application source, tests, dependencies, database, migrations, CI workflows, merge or deployment changes.
- Next: Batch 324 — PR0 evidence ledger schema validation, provenance and status transition rules.


## Batch 324 — PR0 Evidence Ledger Validation and Provenance

- [329 — PR0 Evidence Ledger Schema Validation, Provenance and Status Transition Rules](329-pr0-evidence-ledger-schema-validation-provenance-and-status-transitions-batch324.md) defines record constraints, stable IDs and typed provenance edges.
- Separates evidence status from action authorization and prohibits unsupported status promotion.
- Adds 20 validation vectors and data-minimization rules; D-06/JCS remains pending.
- No parser, schema, tests, dependencies, source, database, CI, merge or deployment changes.
- Next: Batch 325 — PR0 evidence ledger threat model, tamper detection and reproducible acquisition receipts.


## Batch 325 — PR0 Evidence Integrity and Reproducible Acquisition Receipts

- [330 — PR0 Evidence Ledger Threat Model, Tamper Detection and Reproducible Acquisition Receipts](330-pr0-evidence-ledger-threat-model-tamper-detection-and-reproducible-receipts-batch325.md) separates content integrity, source identity, provenance, authenticity and freshness.
- Defines reproducible GitHub/local-checkout/database evidence receipts and cross-file stale-evidence invalidation.
- Adds 20 tamper/replay/reproducibility test vectors; no signing infrastructure or parser was created.
- No source, tests, dependencies, database, CI, merge or deployment changes.
- Next: Batch 326 — PR0 source snapshot diff, dependency invalidation and incremental re-audit rules.


## Batch 326 — PR0 Snapshot Diff and Incremental Re-Audit

- [331 — PR0 Source Snapshot Diff, Dependency Invalidation and Incremental Re-Audit Rules](331-pr0-source-snapshot-diff-dependency-invalidation-and-incremental-reaudit-batch326.md) defines exact path change classes and immutable commit/tree/content identities.
- Specifies reverse dependency invalidation across source paths, artifacts, claims, findings and gates.
- Defines safe reuse boundaries for unchanged blobs/ASTs and prohibits transferring commit-bound CI evidence across commits.
- Requires a full path inventory on every commit; incremental extraction is allowed only after complete tree comparison.
- No parser, cache, tests, source, database, CI, merge or deployment changes.
- Next: Batch 327 — PR0 evidence cache safety, deterministic replay and resource-bounded incremental processing.


## Batch 327 — PR0 Evidence Cache, Replay and Resource Bounds

- [332 — PR0 Evidence Cache Safety, Deterministic Replay and Resource-Bounded Incremental Processing](332-pr0-evidence-cache-deterministic-replay-and-resource-bounds-batch327.md) defines stage-specific cache identities and cache isolation.
- Specifies deterministic replay, source byte-offset handling, measured resource caps, process isolation and resumable checkpoints.
- Numeric limits remain uncalibrated until the full source tree and CI runner are measured.
- No cache, parser, tests, dependencies, source, CI, database, merge or deployment changes.
- Next: Batch 328 — PR0 static parser isolation boundary, threat model and CI execution policy.


## Batch 328 — PR0 Parser Isolation and CI Security Policy

- [333 — PR0 Static Parser Isolation Boundary, Threat Model and CI Execution Policy](333-pr0-static-parser-isolation-threat-model-and-ci-execution-policy-batch328.md) defines language-level and OS-level parser isolation.
- Audits the current test/dependency workflows and records their runtime imports, optional package installs, cache and manual Groq-secret benchmark boundaries.
- Recommends local-only PR0 first; any future CI requires separate approval, least privilege, no secrets/cache/OIDC and trusted-ref controls.
- No workflow, parser, source, tests, dependencies, permissions, database, merge or deployment changes.
- Next: Batch 329 — PR0 parser test strategy, adversarial corpus design and CI acceptance evidence.


## Batch 329 — PR0 Parser Test Strategy and Adversarial Corpus

- [334 — PR0 Parser Test Strategy, Adversarial Corpus Design and CI Acceptance Evidence](334-pr0-parser-test-strategy-adversarial-corpus-and-ci-acceptance-evidence-batch329.md) defines T0–T10 test layers and real-source/synthetic/resource fixture populations.
- Reconciles the 18 extractor IDs, 33 defined candidate detector rules, 80 adversarial mutations and ledger/replay/resource test catalogues.
- Corrects the Batch 276 detector count: 33 defined rules, not 48; reserved ID gaps are explicit.
- Requires independently reviewed source-span gold records, zero baseline FP/FN and no silent candidate omissions.
- No parser, tests, fixtures, workflow, dependencies, source, database, merge or deployment changes.
- Next: Batch 330 — PR0 gold fixture source-span register and manual review protocol.


## Batch 330 — PR0 Gold Fixture Source Spans and Manual Review

- [335 — PR0 Gold Fixture Source-Span Register and Manual Review Protocol](335-pr0-gold-fixture-source-span-register-and-manual-review-protocol-batch330.md) anchors real source spans for 15 extractor families and records the partial EX18 import scope.
- Locates 27 direct CapabilitySpec declarations, 31 shared registration tuples and 11 shared subject constructor call sites with exact blob SHAs/line spans.
- EX14 regression-template and EX16 metamorphic-test locators remain unresolved; no filenames are guessed.
- Defines independent source-first Reviewer A/B sign-off and dispute handling.
- No fixtures, tests, parser, source, workflow, dependencies, database, merge or deployment changes.
- Next: Batch 331 — PR0 missing gold locator investigation and full test-tree discovery recovery.


## Batch 331 — PR0 Missing Gold Locator Investigation and Test-Tree Discovery

- [336 — PR0 Missing Gold Locator Investigation and Full Test-Tree Discovery Recovery](336-pr0-missing-gold-locator-investigation-and-test-tree-discovery-recovery-batch331.md) recovers the two missing source locators from the pinned main commit.
- EX14: tests/test_engine_regression_200.py, eight static loop templates representing 200 dynamically installed test methods.
- EX16: tests/test_engine_metamorphic_properties.py, eight metamorphic method definitions.
- Corrected Document 335; EX14/EX16 are now LOCATED. The complete Git tree, full test manifest and EX18 remain PARTIAL.
- No parser, fixtures, tests, workflows, dependencies, source, database, merge or deployment changes.
- Next: Batch 332 — PR0 complete test-tree manifest recovery, path-set reconciliation and EX18 import inventory closure.


## Batch 332 — PR0 Test-Tree Manifest and Path-Set Reconciliation

- [337 — PR0 Complete Test-Tree Manifest Recovery, Path-Set Reconciliation and EX18 Import Inventory Closure](337-pr0-complete-test-tree-manifest-path-set-reconciliation-and-ex18-import-inventory-batch332.md) reconciles the 41 critical, 20 supplementary and 22 Batch 317 evidence sets.
- Ten exact overlaps yield 73 unique paths across those documented sets only; this is not a repository-wide file count.
- Recursive tree acquisition remains blocked by current connector/network limitations; complete test manifest and EX18 remain PARTIAL.
- No parser, fixtures, tests, workflow, dependencies, source, database, migrations, merge or deployment changes.
- Next: Batch 333 — PR0 known-path Python import inventory, import-target graph and test-source role reconciliation.


## Batch 333 — PR0 Known-Path Python Import Inventory

- [338 — PR0 Known-Path Python Import Inventory, Import-Target Graph and Test-Source Role Reconciliation](338-pr0-known-path-python-import-inventory-and-target-graph-batch333.md) screens 55 Python files in Batch 333; scripts/audit_engine_dependencies.py was separately fetched/inspected in Batch 336, correcting the 73-path set's Python count to 56.
- Twelve additional local import targets were fetched and SHA-bound; the known import closure now covers 85 paths / 68 Python files / 17 non-Python, not the whole repository.
- Records lazy/optional imports, dynamic imports, string-payload false-positive control and UTF-8 BOM decoding requirements.
- Manual source-text inventory only; full tree and EX18 remain PARTIAL. No parser/tests/source/dependency/CI/database/merge/deployment changes.
- Next: Batch 334 — PR0 import AST grammar, encoding-safe source decoding and local-target resolution rules.


## Batch 334 — PR0 Import AST Grammar and Encoding-Safe Resolution

- [339 — PR0 Import AST Grammar, Encoding-Safe Source Decoding and Local-Target Resolution Rules](339-pr0-import-ast-grammar-encoding-safe-decoding-and-local-target-resolution-batch334.md) defines import nodes, dynamic-import calls, scope/control-flow classification and local target resolution.
- Specifies BOM/encoding-cookie handling and UTF-8 byte-offset preservation; adds namespace-package and import-fallback constraints.
- Known closure is 86 paths / 69 Python / 17 non-Python; repository tree and EX18 remain PARTIAL.
- No parser, tests, fixtures, workflows, dependencies, source, database, migration, merge or deployment changes.
- Next: Batch 335 — PR0 import-target resolution audit, package-root assumptions and known-path closure reconciliation.


## Batch 335 — PR0 Import-Target Resolution and Dependency Manifest Audit

- [340 — PR0 Import-Target Resolution Audit, Package-Root Assumptions and Known-Path Closure Reconciliation](340-pr0-import-target-resolution-package-root-and-known-path-closure-batch335.md) reconciles local import edges, namespace-package candidates and conditional import fallbacks.
- Defines a bounded 25-target static proof for GlobalCore's dynamic engine factory import.
- Fetches and maps the three optional manifests; flags CI-only pypdf/python-docx installation and Python 3.12/3.13 test-matrix divergence.
- Known closure is 89 paths / 69 Python / 20 non-Python, not the complete repository tree; EX18 remains PARTIAL.
- No parser, tests, fixtures, workflows, dependencies, source, database, migration, merge or deployment changes.
- Next: Batch 336 — PR0 import graph integrity, duplicate module identity and source-root ambiguity audit.


## Batch 336 — PR0 Import Graph Identity and Source-Root Audit

- [341 — PR0 Import Graph Integrity, Duplicate Module Identity and Source-Root Ambiguity Audit](341-pr0-import-graph-identity-source-root-and-duplicate-module-audit-batch336.md) defines path/module identity and search-root ambiguity controls.
- Records package initializers and namespace-package candidates; separates Render and Vercel entrypoint contexts.
- Audits the runtime dependency script's sys.path mutation and forbids reusing it as the static parser.
- Known closure is 90 paths / 70 Python / 20 non-Python; full tree and EX18 remain PARTIAL.
- No parser, tests, fixtures, workflows, dependencies, source, database, migration, merge or deployment changes.
- Next: Batch 337 — PR0 import graph cycle, duplicate-name and unresolved-edge reconciliation across the known source closure.


## Batch 337 — PR0 Import Graph and Test-Path Reconciliation

- [342 — PR0 Import Graph Cycle, Duplicate-Name and Unresolved-Edge Reconciliation Across the Known Source Closure](342-pr0-import-graph-cycle-duplicate-name-and-unresolved-edge-reconciliation-batch337.md) adds 18 CI-named test files and the lesson_pipeline source target.
- Corrects the original 73-path set to 56 Python / 17 non-Python; current known closure is 109 paths / 89 Python / 20 non-Python.
- Separates test/tooling imports, dynamic factory edges, manual import-cycle review and proof-DAG cycle requirements.
- Full tree and EX18 remain PARTIAL; no parser, tests, fixtures, workflows, dependencies, source, database, migration, merge or deployment changes.
- Next: Batch 338 — PR0 known-path test-tree expansion, remaining CI test modules and source-manifest completeness gate.


## Batch 338 — PR0 Known Test-Tree and CI Discovery Audit

- [343 — PR0 Known-Path Test-Tree Expansion, Remaining CI Test Modules and Source-Manifest Completeness Gate](343-pr0-known-test-tree-expansion-ci-discovery-and-completeness-gate-batch338.md) adds the symbolic-math test, live benchmark script and checkpoint helper.
- Known closure is 112 paths / 92 Python / 20 non-Python; 36 known test_*.py modules, not an exhaustive test tree.
- Reconciles unittest's default test*.py recursive discovery with the runtime audit script's narrower test_*.py glob; separates benchmark scripts from test modules.
- No parser, tests, fixtures, workflows, dependencies, source, database, migration, merge or deployment changes.
- Next: Batch 339 — PR0 test module import identity, discovery collision and dynamic test-registration audit.


## Batch 339 — PR0 Test Discovery Identity and Dynamic Registration

- [344 — PR0 Test Module Import Identity, Discovery Collision and Dynamic Test-Registration Audit](344-pr0-test-module-import-identity-discovery-and-dynamic-registration-audit-batch339.md) screens the 36 known test modules.
- Confirms EX14's eight templates are the only known dynamic method registrar; EX16 subTest loops are not additional methods.
- Records unittest discovery versus explicit module-name contexts, test-hook scan and string-payload false-positive controls.
- No tests or benchmarks were run; full tree and EX18 remain PARTIAL.
- Next: Batch 340 — PR0 static test-discovery manifest schema, import-identity receipt and dynamic-template evidence contract.


## Batch 340 — PR0 Static Test-Discovery Manifest Schema

- [345 — PR0 Static Test-Discovery Manifest Schema, Import-Identity Receipt and Dynamic-Template Evidence Contract](345-pr0-static-test-discovery-manifest-schema-and-import-identity-receipt-batch340.md) defines canonical test path/module/method/template/subTest/runtime-outcome records.
- Separates unittest discovery and explicit module identities, dynamic EX14 templates, EX16 methods and benchmark/support scripts.
- No parser, tests or discovery were run; known closure remains 112 paths / 92 Python / 20 non-Python and full tree is PARTIAL.
- Next: Batch 341 — PR0 CI test-path reconciliation, historical run evidence and static manifest completeness decision.


## Batch 341 — PR0 Historical CI Test-Path Reconciliation

- [346 — PR0 CI Test-Path Reconciliation, Historical Run Evidence and Static Manifest Completeness Decision](346-pr0-ci-test-path-historical-evidence-and-manifest-completeness-batch341.md) verifies the remaining 27 historical CI test modules and nine local production import targets.
- All 63 historical CI-named test modules now have exact paths/SHAs; known closure is 148 paths / 128 Python / 20 non-Python.
- Records a same-source benchmark module alias risk and preserves the unresolved 655 summary / 654 named-result discrepancy.
- No CI/tests/benchmarks/parser/source/dependency/database/merge/deployment changes.
- Next: Batch 342 — PR0 known import graph expansion, namespace/package alias collision and test benchmark module de-duplication policy.


## Batch 342 — PR0 Known Import Graph and Benchmark Alias Audit

- [347 — PR0 Known Import Graph Expansion, Namespace/Package Alias Collision and Test Benchmark Module De-duplication Policy](347-pr0-known-import-graph-expansion-and-benchmark-module-alias-audit-batch342.md) adds the learning-science optional manifest and maps its lazy imports.
- Flags mocked dependency tests as distinct from real dependency readiness and records the benchmark module's package/bare alias collision.
- Known closure is 149 paths / 128 Python / 21 non-Python; all 63 historical CI-named test modules mapped, full tree remains PARTIAL.
- No parser, tests, fixtures, workflow, dependencies, source, database, migration, merge or deployment changes.
- Next: Batch 343 — PR0 module identity collision register, alias canonicalization and runtime-load risk classification.


## Batch 343 — PR0 Module Identity Collision Register

- [348 — PR0 Module Identity Collision Register, Alias Canonicalization and Runtime-Load Risk Classification](348-pr0-module-identity-collision-register-and-alias-canonicalization-batch343.md) separates source path identity from module/import identity.
- Registers 18 known aliases and context variants; flags a likely same-process duplicate load for tests/subject_topic_benchmark.py under package and bare names.
- Keeps __main__, explicit CI invocation, namespace-package and search-root candidates distinct.
- Known closure remains 149 paths / 128 Python / 21 non-Python; full tree remains PARTIAL.
- No parser, tests, fixtures, workflow, dependencies, source, database, migration, merge or deployment changes.
- Next: Batch 344 — PR0 import graph node/edge canonicalization, SCC computation contract and unresolved-edge report schema.


## Batch 344 — PR0 Import Graph and SCC Contract

- [349 — PR0 Import Graph Node/Edge Canonicalization, SCC Computation Contract and Unresolved-Edge Report Schema](349-pr0-import-graph-canonicalization-scc-and-unresolved-edge-report-contract-batch344.md) defines graph nodes/edges, projections, SCC outputs and unresolved-edge receipts.
- Separates source-import cycles, module aliases and proof-DAG cycles; no SCC computation was run.
- 128/128 known Python blobs are fetched, but AST import extraction is 0/128 parser-extracted; known closure remains 149 paths / 128 Python / 21 non-Python.
- No parser, tests, fixtures, workflows, dependencies, source, database, migration, merge or deployment changes.
- Next: Batch 355 — PR0 import event caller attribution, test discovery path mutations and runtime receipt integrity.


## Batch 345 — PR0 Full-Tree Import Edge Ledger

- [350 — PR0 Source-Import Graph Edge Ledger and Full-Tree Reconciliation](350-pr0-source-import-edge-ledger-and-full-tree-reconciliation-batch345.md) recovers the complete non-truncated pinned Git tree.
- Verified 226 tree entries, 208 blobs, 134 Python files, 74 non-Python files, 64 Python test-prefixed files and 25 GlobalCore subject engines.
- All 134 Python blobs were individually fetched and SHA-matched; source import screening is line-oriented, not AST-complete.
- Records the bounded 25-target GlobalCore dynamic import and a confirmed missing target from graph_topic.py to absent equation_lesson.py.
- The old 149-path partial closure is superseded for this pinned commit; historical CI test-file reconciliation remains open.
- No parser, tests, fixtures, workflow, dependencies, source, database, merge or deployment changes.
- Next: Batch 346 — PR0 full-tree test manifest reconciliation and Python/frontend discovery boundary.


## Batch 346 — PR0 Full-Tree Test Manifest and Discovery Boundary

- [351 — PR0 Full-Tree Test Manifest Reconciliation and Python/Frontend Discovery Boundary](351-pr0-full-tree-test-manifest-and-python-frontend-discovery-boundary-batch346.md) reconciles 64 Python test-prefixed files against 63 historical unittest result modules.
- Identifies five module-level test functions in `test_ai_engine_generation_retry.py` that are not collected by the workflow's unittest command; no pytest step exists.
- Confirms 654 visible verbose results against a 655 summary and leaves the one-result discrepancy unresolved.
- Historical run 51945077672: Python unit, migration-validation and web-build jobs succeeded; topic benchmark skipped. Node tests 10/10 and Playwright E2E 2/2 passed with deterministic mocks.
- No tests executed or source/workflow changes made.
- Next: Batch 347 — PR0 historical CI result-count anomaly and test collection semantics deep audit.


## Batch 347 — PR0 Historical CI Result Count Reconciliation

- [352 — PR0 Historical CI Result-Count Reconciliation and Test Collection Semantics](352-pr0-historical-ci-result-count-reconciliation-and-test-collection-semantics-batch347.md) resolves the 655/654 apparent discrepancy.
- One successful test's status was split across log lines by an ONNX Runtime warning; 655 test starts and 655 successful outcomes are confirmed.
- Static source count independently reconciles: 455 TestCase methods + 200 dynamically generated regression methods.
- The five free functions in `test_ai_engine_generation_retry.py` remain uncollected by unittest; no custom test loader or runner hooks were found.
- No tests or source changes made.
- Next: Batch 348 — PR0 test inventory oracle, collection-receipt schema and CI manifest completeness contract.


## Batch 348 — PR0 Test Inventory and Collection Receipt Contract

- [353 — PR0 Test Inventory Oracle, Collection-Receipt Schema and CI Manifest Completeness Contract](353-pr0-test-inventory-oracle-and-collection-receipt-contract-batch348.md) defines source inventory, collection receipt and execution receipt schemas.
- Separates source declarations, collection, execution, terminal outcomes and subTest families.
- Requires exact 8 × 25 dynamic template mapping and explicit NOT_COLLECTED status for five module-level functions under the current unittest workflow.
- No tests, harness, fixtures, workflow or source changes.
- Next: Batch 349 — PR0 test collection gap decision packet and CI receipt adoption plan.


## Batch 349 — PR0 Test Collection Decision and Receipt Adoption

- [354 — PR0 Test Collection Gap Decision Packet and CI Receipt Adoption Plan](354-pr0-test-collection-gap-decision-and-ci-receipt-adoption-plan-batch349.md) compares unittest conversion, FunctionTestCase/load_tests, isolated pytest and explicit exclusion.
- Recommends TestCase conversion as lowest complexity; no owner decision or code change made.
- Defines phased collection/execution receipt adoption with separate Python, Node, Playwright, migration and benchmark evidence.
- No tests, workflows, dependencies, harness or source changed.
- Next: Batch 350 — PR0 test inventory drift, duplicate execution and cross-runner identity threat model.


## Batch 350 — PR0 Test Identity, Drift and Duplicate Execution

- [355 — PR0 Test Inventory Drift, Duplicate Execution and Cross-Runner Identity Threat Model](355-pr0-test-inventory-drift-duplicate-execution-and-cross-runner-identity-threat-model-batch350.md) defines source/module/invocation/execution identities.
- Identifies a static alias collision candidate for `tests/subject_topic_benchmark.py` imported under bare and package-qualified names; runtime duplication is not yet proven.
- Defines test-file, method, dynamic-template, runner and dependency-profile drift findings.
- Separates intentional cross-workflow executions from same-process duplicate module/test identity.
- No tests, runtime probes, fixtures, workflow, dependencies or source changes.
- Next: Batch 351 — PR0 module alias runtime-proof design and import-mode-safe test manifest.


## Batch 351 — PR0 Module Alias Runtime Proof

- [356 — PR0 Module Alias Runtime-Proof Design and Import-Mode-Safe Test Manifest](356-pr0-module-alias-runtime-proof-and-import-mode-safe-test-manifest-batch351.md) defines a read-only `sys.modules` proof.
- Distinguishes same-object aliases from duplicate module objects with the same source path; records both `__file__` and `__spec__.origin`.
- Covers namespace packages, `__main__`, zip/custom origins and safe capture before/after test discovery.
- No runtime probe or code changes made.
- Next: Batch 352 — PR0 static-to-runtime import graph reconciliation, lazy import coverage and custom finder boundary.


## Batch 352 — PR0 Static/Runtime Import Graph and Custom Finder Boundary

- [357 — PR0 Static-to-Runtime Import Graph Reconciliation, Lazy Import Coverage and Custom Finder Boundary](357-pr0-static-runtime-import-graph-lazy-import-and-custom-finder-boundary-batch352.md) line-screens all 134 Python blobs for import hooks and dynamic loading.
- Finds two module-level sys.path mutations, five executable `__import__` sites, top-level find_spec checks and three test-scoped sys.modules patch groups.
- No direct repository custom meta-path finder or loader implementation found; external environment hooks remain unverified.
- Defines source/runtime edge states and lazy import observation limits.
- No runtime probes, tests or source changes.
- Next: Batch 353 — PR0 runtime import receipt event model, lazy activation evidence and failure attribution.


## Batch 353 — PR0 Runtime Import Receipt Event Model

- [358 — PR0 Runtime Import Receipt Event Model, Lazy Activation Evidence and Failure Attribution](358-pr0-runtime-import-receipt-event-model-lazy-activation-and-failure-attribution-batch353.md) defines import request, cache, execution and failure states.
- Specifies a non-blocking CPython audit-hook receipt in an isolated subprocess, with sentinel installation proof and pre/post module snapshots.
- Distinguishes lazy imports, find_spec checks, test sys.modules mocks and failed imports.
- No audit hook, runtime probe or code changes made.
- Next: Batch 354 — PR0 import telemetry strategy selection, audit-hook completeness and runtime probe acceptance plan.


## Batch 354 — PR0 Import Audit-Hook Coverage

- [359 — PR0 Import Telemetry Strategy Selection, Audit-Hook Completeness and Runtime Probe Acceptance Plan](359-pr0-import-audit-hook-coverage-and-runtime-probe-acceptance-plan-batch354.md) refines audit-hook coverage using CPython 3.12 and 3.13 source.
- Confirms the import audit event is cache-miss-only; cache hits, `importlib.import_module`, find_spec and manual loader paths are not fully represented.
- Separates static source, cache-miss audit events and module-cache snapshots; defines 10 acceptance vectors.
- Corrects Batch 353's earlier cache-hit overstatement.
- No audit hook or runtime probe installed.
- Next: Batch 355 — PR0 import event caller attribution, test discovery path mutations and runtime receipt integrity.




## Supplementary PR0 Research Addenda (Non-Batch)

These six documents deepen earlier PR0 design topics without changing the sequential research history or claiming implementation.

- [Addendum 001 — Error Recovery and Failure-Atomic Publication](addenda/001-pr0-error-recovery-and-atomic-publication.md)
- [Addendum 002 — Report Schema and Canonical Projection](addenda/002-pr0-report-schema-and-canonical-projection.md)
- [Addendum 003 — Schema Adversarial Validation and Canonicalization](addenda/003-pr0-schema-adversarial-validation-and-canonicalization.md)
- [Addendum 004 — Untrusted Source Threat Model and Trust Boundaries](addenda/004-pr0-untrusted-source-threat-model-and-trust-boundaries.md)
- [Addendum 005 — Resource Budget and Isolation Verification](addenda/005-pr0-resource-budget-and-isolation-verification.md)
- [Addendum 006 — Reproducibility and Independent Run Equivalence](addenda/006-pr0-reproducibility-and-independent-run-equivalence.md)

The next sequential batch is **Batch 357 — PR0 runtime probe harness bootstrap, audit-hook self-import control and non-invasive receipt capture**.


## Batch 355 — PR0 Import Event Caller Attribution and Runtime Receipt Integrity

- [360 — PR0 Import Event Caller Attribution, Test Discovery Path Mutations and Runtime Receipt Integrity](360-pr0-import-event-caller-attribution-test-discovery-path-mutations-and-runtime-receipt-integrity-batch355.md) defines best-effort caller capture, test discovery path snapshots and receipt integrity.
- Corrects the benchmark support module's unconditional sys.path insertion and distinguishes it from the conditional dependency-audit insertion.
- Defines 24 future runtime acceptance vectors; no audit hook or runtime probe executed.
- Next: Batch 356 — PR0 runtime import receipt end-to-end verification and test-discovery parity plan.


## Batch 356 — PR0 Runtime Import Receipt and Test-Discovery Parity

- [361 — PR0 Runtime Import Receipt End-to-End Verification and Test-Discovery Parity Plan](361-pr0-runtime-import-receipt-end-to-end-verification-and-test-discovery-parity-batch356.md) defines a TestProgram-compatible launcher, one-pass discovery, one suite execution and baseline parity requirements.
- Specifies phase snapshots, test/module identity, result reconciliation, parent-side receipt verification and explicit diagnostic-only trust limits.
- No runtime probe, test, parser or workflow was executed or created.
- Next: Batch 357 — PR0 runtime probe harness bootstrap, audit-hook self-import control and non-invasive receipt capture.


## Batch 357 — PR0 Runtime Probe Harness Bootstrap and Non-Invasive Receipt Capture

- [362 — PR0 Runtime Probe Harness Bootstrap, Audit-Hook Self-Import Control and Non-Invasive Receipt Capture](362-pr0-runtime-probe-harness-bootstrap-self-import-control-and-non-invasive-receipt-capture-batch357.md) specifies the minimal bootstrap, hook sentinel, callback reentrancy, bounded event buffer and deferred serialization.
- Defines one-pass TestLoader and TestResult integration, safe path/module snapshots, self-import classification and no-network/no-secret constraints.
- No runtime probe, hook, runner, tests or workflow created.
- Next: Batch 358 — PR0 runtime probe result schema, event-to-module join and alias confirmation decision rules.


## Batch 358 — PR0 Runtime Probe Result Schema and Alias Confirmation

- [363 — PR0 Runtime Probe Result Schema, Event-to-Module Join and Alias Confirmation Decision Rules](363-pr0-runtime-probe-result-schema-event-to-module-join-and-alias-confirmation-batch358.md) defines exact event-to-module joins and origin verification.
- Separates same-object aliases from distinct module objects sharing one verified source origin; explicitly avoids claiming duplicate code execution without loader evidence.
- Covers cache hits, importlib APIs, namespace/custom origins, failed imports and transient sys.modules patches.
- No runtime probe or test executed.
- Next: Batch 359 — PR0 runtime probe acceptance gate, evidence review checklist and stop/go decision.


## Batch 359 — PR0 Runtime Probe Acceptance Gate and Stop/Go Decision

- [364 — PR0 Runtime Probe Acceptance Gate, Evidence Review Checklist and Stop/Go Decision](364-pr0-runtime-probe-acceptance-gate-evidence-review-and-stop-go-decision-batch359.md) records the fresh source-tree and workflow preflight.
- Identifies the checkout v4 credential persistence, floating Python 3.12 selector and missing worker network/resource isolation.
- Records NO-GO for runtime execution until the credential/sandbox boundary, receipt verifier and owner authorization are in place.
- No workflow, runtime probe, test, parser or source changes.
- Next: Batch 360 — PR0 runtime probe read-only source snapshot, credential separation and sandbox architecture.


## Batch 360 — PR0 Read-Only Source Snapshot and Sandbox Architecture

- [365 — PR0 Runtime Probe Read-Only Source Snapshot, Credential Separation and Sandbox Architecture](365-pr0-runtime-probe-read-only-source-snapshot-credential-separation-and-sandbox-architecture-batch360.md) defines parent/child credential separation and a source-only immutable snapshot.
- Prefers parent materialization from verified Git blobs without .git; specifies a no-network, read-only, resource-bounded worker container and independent parent verification.
- Requires a test-suite dependency audit before selecting source-only materialization.
- No workflow, container, runtime probe or source changes.
- Next: Batch 361 — PR0 test-suite filesystem, Git-metadata, environment and network dependency audit.


## Batch 361 — PR0 Test-Suite Filesystem and Environment Dependency Audit

- [366 — PR0 Test-Suite Filesystem, Git-Metadata, Environment and Network Dependency Audit](366-pr0-test-suite-filesystem-git-metadata-environment-and-network-dependency-audit-batch361.md) audits all 67 Python test/support files.
- Confirms no direct .git/Git CLI, subprocess launch, direct network client or PostgreSQL driver use in test Python sources; identifies in-process TestClient and mocked external API paths.
- Identifies requirements/render manifests, temporary-file/local-SQLite usage and import-time dotenv loading in src.ai_engine.py.
- Recommends source-only snapshot without .git/.env, read-only source, bounded TMPDIR, no bytecode writes and minimal environment.
- No tests or runtime probe executed.
- Next: Batch 375 — PR0 final evidence report, consolidated Go/No-Go gate and research-to-implementation handoff.


## Batch 362 — PR0 Transitive Test Import Closure and Import-Time Side Effects

- [367 — PR0 Transitive Test Import Closure, Import-Time Side Effects and Environment-Loading Audit](367-pr0-transitive-test-import-closure-import-time-side-effects-and-environment-audit-batch362.md) traces the pinned test import closure and separates import-time, test-execution and benchmark/service behavior.
- Documents dotenv loading, eager NumPy/SymPy import attempt, API CORS configuration, sys.path mutations, lazy GlobalCore factories, RAG DB and voice-cache writes.
- Defines pre-start environment requirements for MINDLOOM_RAG_DB and MINDLOOM_AUDIO_CACHE_DIR, plus no-.env and network-denied worker controls.
- No runtime probe, tests, parser, workflow or application changes.
- Next: Batch 363 — PR0 runtime probe instrumentation design: import, filesystem, network, process and environment evidence.


## Batch 363 — PR0 Runtime Probe Instrumentation Design

- [368 — PR0 Runtime Probe Instrumentation Design: Import, Filesystem, Network, Process and Environment Evidence](368-pr0-runtime-probe-instrumentation-import-filesystem-network-process-environment-batch363.md) defines parent-side kernel enforcement, OS telemetry and Python audit-hook context.
- Specifies redacted event records, parent-owned hash-chained receipt, event-overflow failure, network/filesystem/process controls and negative tests.
- Establishes P0–P5 probe modes and instrumentation fidelity checks. Python audit hooks/seccomp are not treated as standalone sandbox guarantees.
- No runtime probe or implementation changes.
- Next: Batch 364 — PR0 runtime probe policy matrix, OCI profile and negative-control acceptance specification.


## Batch 364 — PR0 Runtime Probe Policy Matrix and OCI Profile

- [369 — PR0 Runtime Probe Policy Matrix, OCI Profile and Negative-Control Acceptance Specification](369-pr0-runtime-probe-policy-matrix-oci-profile-and-negative-control-acceptance-batch364.md) translates source/test findings into mount, environment, network, process, dependency and resource controls.
- Defines the full tracked read-only snapshot, TMP-only writes, pre-start RAG/audio paths, Python isolated launch, network/exec denial, cgroup placeholders and policy-to-event cross-checks.
- Adds NC01–NC12 negative controls, host preflight and POL001–POL016 findings. Unsupported hosts are NO-GO; no unsandboxed fallback.
- No OCI profile or runtime execution created.
- Next: Batch 365 — PR0 host capability preflight, runtime compatibility and unsupported-environment decision matrix.


## Batch 365 — PR0 Host Capability Preflight and Runtime Compatibility

- [370 — PR0 Host Capability Preflight, Runtime Compatibility and Unsupported-Environment Decision Matrix](370-pr0-host-capability-preflight-runtime-compatibility-and-unsupported-environment-decision-matrix-batch365.md) defines pre-child host/runtime checks and unsupported-platform behavior.
- Covers Linux kernel/runtime, namespaces, cgroup v2 controller delegation, seccomp, no-new-privileges, capability drop, read-only mounts and telemetry.
- Prefers rootless execution but requires direct evidence for UID/GID mapping, network isolation and delegated CPU/memory/PID/I/O controllers; no fallback if mandatory controls are unavailable.
- No host probe or container launch executed.
- Next: Batch 366 — PR0 host preflight evidence collection, rootless/rootful runtime decision and CI runner suitability audit.


## Batch 366 — PR0 Host Preflight and GitHub Runner Suitability

- [371 — PR0 Host Preflight Evidence Collection, Rootless/Rootful Runtime Decision and CI Runner Suitability Audit](371-pr0-host-preflight-evidence-rootless-runtime-and-github-actions-runner-suitability-batch366.md) inspects the actual CI workflow runner definitions and test job boundaries.
- Confirms standard GitHub-hosted Ubuntu VM is a candidate parent host, but actual namespaces, cgroups, seccomp, network denial and OS telemetry remain NOT_EVALUATED.
- Identifies current workflow gaps: direct host test execution, online package installation, floating Python patch, missing unit-job timeout, checkout@v4 credential persistence and no isolated child.
- Separates PostgreSQL migration, Groq live benchmark, frontend/Playwright and optional dependency smoke jobs.
- No host probe or workflow changes; overall remains NO_GO / NOT_RUN.
- Next: Batch 367 — PR0 parent supervisor lifecycle, source snapshot materialization and credential-separation protocol.


## Batch 367 — PR0 Parent Supervisor and Source Snapshot Materialization

- [372 — PR0 Parent Supervisor Lifecycle, Source Snapshot Materialization and Credential-Separation Protocol](372-pr0-parent-supervisor-lifecycle-source-snapshot-materialization-and-credential-separation-batch367.md) defines the parent-only source acquisition, child launch, telemetry, receipt, artifact and cleanup lifecycle.
- Verifies the pinned Git tree inventory (226 entries, 208 blobs, 18 directories; no symlinks/submodules/path collisions) and specifies blob/mode/hash validation.
- Clarifies the tracked .env.example handling: retain only after review; never create an active .env or pass credentials to child.
- Separates GitHub token and checkout workspace from immutable read-only child source snapshot.
- No snapshot, supervisor, runtime, workflow or test implementation created.
- Next: Batch 368 — PR0 source snapshot adversarial integrity catalogue and materializer acceptance tests.


## Batch 368 — PR0 Source Snapshot Adversarial Integrity Catalogue

- [373 — PR0 Source Snapshot Adversarial Integrity Catalogue and Materializer Acceptance Tests](373-pr0-source-snapshot-adversarial-integrity-catalogue-and-materializer-acceptance-tests-batch368.md) defines adversarial cases for tree responses, blobs, LFS, environment files, path races, atomic publication and recovery.
- Requires exact source path/mode/blob parity, raw-byte integrity, two-parent reproducibility and no-child-start on any failure.
- No materializer or tests created.
- Next: Batch 369 — PR0 parent supervisor fault-injection, crash consistency, cancellation and artifact publication protocol.


## Batch 369 — PR0 Supervisor Fault-Injection and Crash Consistency

- [374 — PR0 Parent Supervisor Fault-Injection, Crash Consistency, Cancellation and Artifact Publication Protocol](374-pr0-parent-supervisor-fault-injection-crash-consistency-cancellation-and-artifact-publication-batch369.md) defines write-ahead journaling, at-most-once child launch, crash recovery and parent-owned artifact publication.
- Adds whole-cgroup termination, concurrent bounded pipe draining, OOM/cancellation handling and FI01–FI24 fault-injection cases.
- Any ambiguous execution, event loss or cleanup failure becomes INCOMPLETE, never guessed PASS.
- No supervisor or runtime implementation created.
- Next: Batch 370 — PR0 end-to-end supervisor acceptance matrix, run identity, concurrency and reproducibility contract.


## Batch 370 — PR0 End-to-End Acceptance and Reproducibility

- [375 — PR0 End-to-End Supervisor Acceptance Matrix, Run Identity, Concurrency and Reproducibility Contract](375-pr0-end-to-end-supervisor-acceptance-run-identity-concurrency-and-reproducibility-contract-batch370.md) consolidates the full E00–E15 pipeline.
- Defines immutable request identity, unique run attempts, parent-side concurrency lease, exact test inventory/outcome taxonomy and R0–R5 reproducibility tiers.
- Establishes canonical report fields and strict NO-GO to GO gates; current status remains NO_GO / NOT_RUN.
- No supervisor or runtime implementation created.
- Next: Batch 371 — PR0 test nondeterminism inventory, hermetic fixture boundaries and deterministic execution contract.


## Batch 371 — PR0 Test Nondeterminism and Hermetic Fixture Audit

- [376 — PR0 Test Nondeterminism Inventory, Hermetic Fixture Boundaries and Deterministic Execution Contract](376-pr0-test-nondeterminism-inventory-hermetic-fixtures-and-deterministic-execution-contract-batch371.md) audits all 64 test modules.
- Identifies wall-clock, hash-order, optional dependency, dynamic 200-test generation, symlink skip, RAG SQLite and voice cache risks.
- Confirms no direct random/UUID/secrets/sleep/subprocess/network API use in test files in the static lexical sweep; no runtime tests executed.
- Defines deterministic runtime profile and exact controls for env, time, package inventory, TestClient threads and test discovery.
- No tests or source changes.
- Next: Batch 372 — PR0 hermetic test fixture and shared-state isolation matrix.


## Batch 372 — PR0 Hermetic Test Fixture and Shared-State Isolation

- [377 — PR0 Hermetic Test Fixture and Shared-State Isolation Matrix](377-pr0-hermetic-test-fixture-and-shared-state-isolation-matrix-batch372.md) audits temporary files, TestClient instances, environment/sys.modules patches, API caches, SQLite and voice caches.
- Records 13 TestClient constructions, 23 TemporaryDirectory constructions, four setUp-owned temporary fixtures and seven addCleanup calls.
- Defines immediate cleanup registration, per-run RAG/audio paths, serial execution and state-leak checks.
- Adds normative Python 3.12 unittest/mock/tempfile/sqlite3/import semantics and SQLite WAL / Starlette thread-pool evidence; clearly separates source observations from runtime facts.
- No tests or source modifications.
- Next: Batch 373 — PR0 test order-dependence, state-leak detection and serial-to-parallel readiness protocol.


## Batch 373 — PR0 Test Order-Dependence and State-Leak Protocol

- [378 — PR0 Test Order-Dependence, State-Leak Detection and Serial-to-Parallel Readiness Protocol](378-pr0-test-order-dependence-state-leak-detection-and-parallel-readiness-protocol-batch373.md) defines fresh-process order permutations and per-test state snapshots.
- Performs line-level source review of the main order/state hotspots and records exact blob SHAs; verifies RAG DEFAULT_DB import-time capture, WAL mode and connection-finally close, API global app/cached factories, environment/sys.modules patch scopes, TestClient construction patterns and support-module sys.path mutations.
- Distinguishes unordered subtest order from true state leakage; defines ORD001–ORD020 experiments and a strict serial-to-parallel gate.
- Keeps parallel execution NO-GO; source observations are not runtime leak claims.
- No tests or runtime execution.
- Next: Batch 374 — PR0 runtime test result schema, flaky-test triage and failure attribution protocol.


## Batch 374 — PR0 Test Result and Flaky Triage Protocol

- [379 — PR0 Runtime Test Result Schema, Flaky-Test Triage and Failure Attribution Protocol](379-pr0-runtime-test-result-schema-flaky-triage-and-failure-attribution-protocol-batch374.md) defines per-test outcomes, unittest callbacks, failure precedence and privacy-safe fingerprints.
- Prohibits automatic retries, rewriting failed runs and using quarantine to make required tests pass.
- No tests or implementation changes.
- Next: Batch 375 — PR0 final evidence report, consolidated Go/No-Go gate and research-to-implementation handoff.


## Batch 375 — PR0 Final Evidence Report and Go/No-Go Handoff

- [380 — PR0 Final Evidence Report, Consolidated Go/No-Go Gate and Research-to-Implementation Handoff](380-pr0-final-evidence-report-consolidated-go-no-go-gate-and-research-to-implementation-handoff-batch375.md) consolidates Documents 365–379.
- Separates architecture review, implementation approval, runtime execution authorization and production integration approval.
- Records the outstanding PR0 blockers and G0–G7 gates; current state remains NO_GO / NOT_RUN, with implementation, runtime test execution, merge and deployment unauthorized.
- Next: Batch 376 — PR0 owner decision register reconciliation and architecture approval readiness audit.


## Batch 375 — Current-Main Delta and Test Collection Gap

- [380 — PR0 Current-Main 36-Commit Delta Audit and Unittest Collection Gap](380-pr0-current-main-36-commit-delta-audit-and-unittest-collection-gap-batch375.md) re-pins current main and records the 36-commit delta.
- Current main has 65 test modules, but ten module-level test functions across two modules are not collected by the current unittest-only workflow.
- Previous 64-module inventories and the 58b2f tree remain historical facts, not current-main counts.
- No tests or implementation changes.
- Next: Batch 376 — PR0 current-main test collection reconciliation and source-baseline documentation refresh.


## Batch 376 — PR0 Owner Decision and Scope Reconciliation

- [381 — PR0 Owner Decision Register Reconciliation and Architecture Approval Readiness Audit](381-pr0-owner-decision-register-reconciliation-and-approval-readiness-audit-batch376.md) revalidates Documents 226, 238, 266, 306, 319, 320 and 327.
- Confirms D-01–D-14 remain pending and records the unresolved D-03 ID grammar conflict.
- Identifies the scope expansion from original report-only PR0-CCM to later sandbox/runtime PR0-VERIFY research; recommends separate workstreams and separate implementation approvals.
- Defines safe raw-inventory deferrals without canonical ID normalization, API changes or runtime activation.
- No owner decisions or implementation approvals recorded.
- Next: Batch 382 — D-05 JSON Schema 2020-12, OpenAPI dialect and Pydantic projection compatibility audit.


## Batch 377 — D-03 Capability Identity Grammar Compatibility

- [382 — D-03 Capability Identity Grammar: Cross-Layer Compatibility, Collision and Migration Proofs](382-d03-capability-identity-grammar-cross-layer-compatibility-collision-and-migration-proof-batch377.md) compares the three unresolved grammar options with current catalog, router, validator, API and frontend source.
- Confirms the catalog emits Document 226's two-segment form, but the execution path does not yet propagate a canonical CapabilityRef end-to-end.
- Defines collision vectors, structured identity, additive migration and rollback gates; D-03 remains PENDING.
- No ID migration, schema/API/TypeScript changes or tests.
- Next: Batch 378 — D-04 SubjectRegistry canonicalization, alias resolution and Unicode/case boundary proofs.


## Batch 378 — D-04 SubjectRegistry and Alias Boundary Audit

- [383 — D-04 SubjectRegistry Canonicalization, Alias Resolution and Unicode/Case Boundary Proofs](383-d04-subject-registry-canonicalization-alias-resolution-and-unicode-boundary-proofs-batch378.md) audits the 25 canonical IDs, two global-AI values and 19 aliases.
- Identifies GlobalCore/QuestionRouter/API/frontend parity gaps, including the unreachable geo alias branch and 11 engine subjects absent from the inspected picker.
- Defines exact alias, case, whitespace, Unicode and persistence policies for owner review; D-04 remains PENDING.
- No registry, API, UI, database or test changes.
- Next: Batch 379 — D-01 CapabilitySpec and Pydantic input/output contract coverage audit.


## Batch 379 — D-01 Capability Contract Coverage Audit

- [384 — D-01 CapabilitySpec and Pydantic Input/Output Contract Coverage Audit](384-d01-capabilityspec-pydantic-input-output-contract-coverage-audit-batch379.md) audits all 25 engine modules, 58 subject declarations and three global tools.
- Finds no explicit Pydantic input/output model references in capability declarations; required_fields/input_fields are name-only and catalogue schemas remain explicitly undeclared.
- Separates transport-level API models from capability contracts; defines strict model, schema projection and versioning gates.
- D-01 remains PENDING; no model, schema, test or dependency change.
- Next: Batch 380 — D-01 input/output schema design patterns and domain-specific validation boundaries.


## Batch 380 — D-01 Schema Patterns and Validation Boundaries

- [385 — D-01 Input/Output Schema Design Patterns and Domain-Specific Validation Boundaries](385-d01-input-output-schema-patterns-and-domain-validation-boundaries-batch380.md) defines the full validation pipeline and domain schema patterns.
- Separates structural Pydantic validation from semantic validators, runtime admission, independent oracle verification and display policy.
- Maps schema families across all 58 declarations and three shared tools; no models or tests created.
- D-01 remains PENDING.
- Next: Batch 381 — D-01 58-capability input/output model coverage blueprint and schema golden-vector strategy.


## Batch 381 — D-01 58-Capability Model Coverage Blueprint

- [386 — D-01 58-Capability Input/Output Model Coverage Blueprint and Schema Golden-Vector Strategy](386-d01-58-capability-input-output-model-coverage-blueprint-and-schema-golden-vectors-batch381.md) maps all 58 subject declarations and three shared tools.
- Defines required/optional/default semantics, typed input/output families, semantic validation boundaries, golden-vector requirements and cross-layer parity.
- Adds critical OHD001: ohms_law declares all three V/I/R fields required while its handler rejects any payload other than exactly two; the executor rejects two-field payloads before the handler. Also retains the known validator allowlist gap.
- No model code, test fixtures or dependencies created; D-01 remains PENDING.
- Next: Batch 382 — D-05 JSON Schema 2020-12, OpenAPI dialect and Pydantic projection compatibility audit.


## Batch 381 — D-01 58-Capability Model Coverage and Golden Vectors

- [386 — D-01 58-Capability Input/Output Model Coverage Blueprint and Schema Golden-Vector Strategy](386-d01-58-capability-input-output-model-coverage-and-schema-golden-vectors-batch381.md) maps all 58 subject capabilities and three global tools to input/output model families and semantic validation gates.
- Establishes 61 input + 61 output model references as the minimum coverage target, with G0–G9 golden-vector evidence classes and COV01–COV16 release gates.
- Exact handler fields are not guessed; D-01 remains PENDING owner approval. No models, schemas, fixtures or tests created.
- Next: Batch 382 — D-01 exact handler payload/output reconciliation for all 61 contract identities.


## Batch 382 — D-01 Exact Handler Contract Reconciliation

- [387 — D-01 Exact Handler Payload/Output Reconciliation for 58 Capabilities and Three Global Tools](387-d01-exact-handler-payload-output-reconciliation-batch382.md) inspects all 61 handlers/tools and their actual source payload reads, defaults, coercions, bounds and output variants.
- Captures all 31 shared handler contracts and key mismatches between required_fields and runtime branch semantics.
- Highlights discriminated unions needed for probability_distribution, hypothesis_test, English NLP fallback and Chemistry backend outputs.
- D-01 remains PENDING; no model/schema/test code created.
- Next: Batch 383 — D-01 distribution/hypothesis branch contracts and global graph input/output boundary audit.


## Batch 383 — D-01 Statistical Branch Contracts and Graph Boundary Audit

- [388 — D-01 Distribution/Hypothesis Branch Contracts and Global Graph Input/Output Boundary Audit](388-d01-distribution-hypothesis-branch-contracts-and-global-graph-boundary-audit-batch383.md) enumerates the 16 distribution families × 10 operations and all 12 hypothesis-test branches.
- Audits graph_spec/graph_lesson and identifies the SymPy parse_expr/lambdify eval/exec boundary as a security blocker for learner-controlled expressions.
- Defines graph input/output shape, sample bounds and missing resource caps; no parser/model/test changes.
- D-01 remains PENDING.
- Next: Batch 384 — D-01 schema compatibility, legacy coercion migration and runtime enforcement boundary.


## Batch 384 — D-01 Scope Correction and Runtime Enforcement Boundary

- [389 — D-01 Contract Scope Correction, Legacy-Coercion Migration and Runtime Enforcement Boundary](389-d01-contract-scope-correction-compatibility-migration-and-runtime-enforcement-boundary-batch384.md) corrects the complete contract universe to 111 identities (108 subject-scoped + 3 global), requiring 222 input/output model references.
- Audits the actual route → planner → orchestrator → GlobalCore/EngineRegistry → handler → OutputValidator path and identifies missing typed input/output enforcement.
- Records router/validator parity gaps, the unroutable Ohm's law payload, 36 custom identities absent from the static router map, and all 31 shared handlers absent from output validation.
- Defines V0/V1/V2 compatibility migration and a shadow-to-canary enforcement sequence. No source/model/test changes.
- Next: Batch 385 — D-01 full 111-identity contract inventory, shared-model reuse proof and router/validator parity closure plan.


## Batch 385 — D-01 111-Identity Inventory and Parity Closure

- [390 — D-01 Full 111-Identity Contract Inventory, Shared-Model Reuse Proof and Router/Validator Parity Closure Plan](390-d01-111-identity-contract-inventory-model-reuse-and-router-validator-parity-batch385.md) enumerates all 111 contract identities.
- Confirms 50 inherited + 58 custom subject-scoped + 3 global identities; 222 input/output model references.
- Documents exact router/validator mismatches and proposes one immutable contract registry as the source of truth.
- No code or models created.
- Next: Batch 386 — D-01 contract registry canonical record schema, immutable snapshot and digest design.


## Batch 386 — D-01 Canonical Registry Record and Snapshot

- [391 — D-01 Canonical Contract Record Schema, Immutable Snapshot and Digest Design](391-d01-canonical-contract-record-immutable-snapshot-and-digest-design-batch386.md) defines the full 111-identity registry record and digest layers.
- Separates legacy Python sorted-JSON hash from RFC 8785 JCS; D-06 remains pending.
- Specifies immutable snapshot activation, request pinning, stale-plan rejection and generation-aware cache rules.
- No code or registry implementation created.
- Next: Batch 387 — D-01 canonicalization test vectors, digest compatibility and snapshot failure/recovery state machine.


## Batch 387 — D-01 Canonicalization Vectors and Recovery State Machine

- [392 — D-01 Canonicalization Test Vectors, Digest Compatibility and Snapshot Failure/Recovery State Machine](392-d01-canonicalization-vectors-and-snapshot-recovery-state-machine-batch387.md) defines JCS/legacy compatibility vectors, rejection cases and 111-identity snapshot lifecycle.
- Specifies build/validate/stage/activate/supersede/revoke states, atomic promotion, worker digest consistency, stale-plan rejection and in-flight retention.
- No canonicalizer or tests created.
- Next: Batch 388 — D-01 registry static declaration format, model symbol resolution and lazy-import safety.


## Batch 388 — D-01 Static Declarations and Lazy-Import Safety

- [393 — D-01 Registry Static Declaration Format, Model Symbol Resolution and Lazy-Import Safety](393-d01-static-contract-declarations-model-symbol-resolution-and-lazy-import-safety-batch388.md) defines static model symbol resolution and schema package purity.
- Audits all 25 subject engine top-level imports and confirms the declaration path can remain lightweight; graph/SymPy/NumPy modules must stay behind lazy handler execution.
- Specifies isolated interpreter, import-graph, dependency and resource checks; no code created.
- Next: Batch 389 — D-01 static declaration source-of-truth mapping and 111-identity build-time reconciliation algorithm.


## Batch 389 — D-01 Static Source Mapping and 111-Identity Reconciliation

- [394 — D-01 Static Declaration Source Mapping and 111-Identity Build-Time Reconciliation Algorithm](394-d01-static-declaration-source-mapping-and-111-identity-build-reconciliation-batch389.md) defines how the 111 records derive from existing declaration owners.
- Adds per-subject counts, REG001–REG018 findings, static extraction phases and a separate runtime manifest smoke test.
- Avoids a fourth manually maintained identity list; no parser or registry code created.
- Next: Batch 390 — D-01 registry record schema validation, cross-reference integrity and model reuse equivalence rules.


## Batch 390 — D-01 Registry Record Integrity and Model Reuse

- [395 — D-01 Registry Record Validation, Cross-Reference Integrity and Model Reuse Equivalence Rules](395-d01-registry-record-validation-cross-reference-integrity-and-model-reuse-equivalence-batch390.md) defines record/reference integrity and model reuse proof levels.
- Adds R0–R9 validation layers, E0/E1/E2 equivalence and REF001–REF020 findings.
- Distinguishes source-complete inventory from release-ready runtime; no implementation created.
- Next: Batch 391 — D-01 contract registry validation error taxonomy, deterministic diagnostics and safe failure mapping.


## Batch 391 — D-01 Registry Diagnostics and Safe Failure Mapping

- [396 — D-01 Contract Registry Validation Error Taxonomy, Deterministic Diagnostics and Safe Failure Mapping](396-d01-registry-error-taxonomy-deterministic-diagnostics-and-safe-failure-mapping-batch391.md) defines stable error codes, severity, deterministic order and root-cause grouping.
- Separates internal diagnostics from public errors, with redaction, safe retryability and fail-closed partial inventory rules.
- No implementation or tests created.
- Next: Batch 392 — D-01 contract-specific semantic validator interface, pure validation rules and error-path contract.


## Batch 392 — D-01 Semantic Validator Interface

- [397 — D-01 Contract-Specific Semantic Validator Interface, Pure Validation Rules and Error-Path Contract](397-d01-semantic-validator-interface-pure-rules-and-error-path-contract-batch392.md) defines pure bounded validation separate from normalization, preflight, execution and oracle verification.
- Maps validator responsibilities across all 111 identities and defines deterministic issue/path behavior.
- Graph parser security blocker remains active; no validator/model/test code created.
- Next: Batch 393 — D-01 field-level numeric precision, units, coercion and default provenance matrix.


## Batch 393 — D-01 Numeric, Unit and Precision Contracts

- [398 — D-01 Field-Level Numeric Precision, Units, Coercion and Default Provenance Matrix](398-d01-field-level-numeric-precision-units-coercion-and-default-provenance-batch393.md) defines numeric type/precision categories, units, legacy coercion, defaults and rounding.
- Records DCF rate semantics, exact integer allocation, missing finance currency metadata, float precision limitations and default provenance.
- No code or tests created.
- Next: Batch 394 — D-01 field-level string, date, enum, array/matrix and parser-grammar contract matrix.


## Batch 394 — D-01 String, Date, Array and Parser Grammar Contracts

- [399 — D-01 Field-Level String, Date, Enum, Array/Matrix and Parser-Grammar Contract Matrix](399-d01-string-date-enum-array-matrix-and-parser-grammar-contract-matrix-batch394.md) maps nonnumeric field boundaries across 111 identities.
- Identifies Python date.fromisoformat version-dependent accepted formats, post-parse AST limits and expression grammar/resource gaps.
- Defines string/Unicode, date, enum, nested object, array/matrix and parser rules; no code created.
- Next: Batch 395 — D-01 output model union, error variant and serialization contract for all 111 identities.


## Batch 395 — D-01 Output Models and Serialization

- [400 — D-01 Output Model Union, Error Variant and Serialization Contract for All 111 Identities](400-d01-output-model-unions-error-variants-and-serialization-contract-batch395.md) maps success/failure unions and envelope layers for all 111 identities.
- Finds handler/validator output-limit mismatches: 100k Statistics result lists vs 10k validator cap, potential 100m-cell crosstab, multi-megabyte DNA/RAG output and uncapped total graph bytes.
- Defines typed output, strict bool, nullable/union and serialization gates; no code created.
- Next: Batch 396 — D-01 output complexity budgets, streaming/truncation semantics and bounded materialization design.


## Batch 396 — D-01 Output Budgets and Bounded Materialization

- [401 — D-01 Output Complexity Budgets, Streaming/Truncation Semantics and Bounded Materialization Design](401-d01-output-complexity-budgets-streaming-truncation-and-bounded-materialization-batch396.md) defines per-contract output budgets and completeness semantics.
- Quantifies crosstab/Statistics/DNA/RAG/Python/graph output risks and specifies sparse/paginated/chunked/streaming options.
- All numeric budgets remain unmeasured; no code or endpoint created.
- Next: Batch 397 — D-01 output verification receipt, evidence provenance and display-gate contract.


## Batch 397 — D-01 Verification Receipts and Display Gates

- [402 — D-01 Output Verification Receipt, Evidence Provenance and Display-Gate Contract](402-d01-output-verification-receipt-evidence-provenance-and-display-gate-contract-batch397.md) defines immutable verification receipts, provenance and display decisions.
- Separates A0–A3 assurance and I0–I5 independence; maps verification policy across all 111 identities.
- Confirms current validator never establishes independent truth; no verifier/UI code created.
- Next: Batch 398 — D-01 end-to-end contract enforcement placement, request/response sequence and bypass analysis.


## Batch 398 — D-01 End-to-End Enforcement and Bypass Audit

- [403 — D-01 End-to-End Contract Enforcement Placement, Request/Response Sequence and Bypass Analysis](403-d01-end-to-end-contract-enforcement-sequence-and-bypass-analysis-batch398.md) maps the main lesson API sequence and direct execution bypass surfaces.
- Documents subject-selection override, no-capability fallback, evidence-module non-integration, lexical-only local-note grounding and display_allowed trust.
- Corrects Batch 388: AIEngine imports graph_spec at API startup, which can load NumPy/SymPy before handler execution; Document 393 amended.
- No implementation or deployment changes.
- Next: Batch 399 — D-01 per-intent fallback policy, capability unavailability semantics and lesson evidence mode contract.


## Batch 399 — D-01 Intent-Aware Fallback and Evidence Modes

- [404 — D-01 Per-Intent Fallback Policy, Capability Unavailability Semantics and Lesson Evidence Mode Contract](404-d01-intent-aware-fallback-capability-unavailability-and-lesson-evidence-mode-contract-batch399.md) defines safe fallback per lesson intent and typed evidence modes.
- Prevents general AI final calculations when required capability is unavailable; distinguishes approved sources, local notes, user material, retrieval-only and unverified model knowledge.
- Records subject-override and unused source-required policy gaps; no code or prompt changes.
- Next: Batch 400 — D-01 111-identity readiness classification and safe enablement/blocklist matrix.


## Batch 400 — D-01 111-Identity Readiness

- [405 — D-01 111-Identity Readiness Classification and Safe Enablement/Blocklist Matrix](405-d01-111-identity-readiness-classification-and-safe-enablement-blocklist-matrix-batch400.md) classifies all 111 identities and preserves the existing 58 route dispositions.
- No identity is production-ready or canary-eligible; six remain explicitly blocked. Defines G0–G9 gates and per-contract fail-closed/kill-switch policy.
- No code or capability activation.

## Batch 401 — D-01 Shadow/Canary Candidate and Rollback Protocol

- [406 — D-01 Initial Shadow/Canary Candidate Selection, Risk Ordering and Rollback Drill Protocol](406-d01-initial-shadow-canary-candidate-selection-and-rollback-drill-protocol-batch401.md) separates static shadow, isolated synthetic execution and production canary.
- Shortlists base conversion and MIDI pitch frequency for future isolated testing only; no candidate has passed gates. Defines feature-flag constraints, observability, stop conditions and ten rollback drills.
- Canary thresholds remain unset pending measured baselines; no code, flags, activation or deployment.
- Next: Batch 429 — D-01 security test dependency graph, environment cost and CI runtime budget.


## Batch 402 — D-01 Evidence Ledger and Gate Lifecycle

- [407 — D-01 Per-Identity Evidence Ledger Schema, Gate State Machine and Expiry/Revocation Propagation](407-d01-per-identity-evidence-ledger-gate-state-machine-and-revocation-propagation-batch402.md) defines the append-only evidence record, G0–G9 proof map, gate transitions and activation decision receipt.
- Adds event-driven freshness, supersession and dependency-aware revocation propagation through readiness, workers, caches and display.
- Separates software build provenance from correctness evidence; no ledger/runtime implementation or activation.
- Next: Batch 403 — D-01 evidence independence, reviewer separation and contradictory-result adjudication protocol.


## Batch 403 — D-01 Evidence Independence and Conflict Adjudication

- [408 — D-01 Evidence Independence, Reviewer Separation and Contradictory-Result Adjudication Protocol](408-d01-evidence-independence-reviewer-separation-and-conflict-adjudication-batch403.md) defines multidimensional oracle independence and reviewer separation.
- Adds conflict states and adjudication workflow; failed/contradictory evidence cannot be silently promoted to PASS.
- No oracle, tests or runtime workflow created.
- Next: Batch 404 — D-01 capability-specific oracle evidence plan and cross-oracle coverage matrix.


## Batch 404 — D-01 Capability-Specific Oracle Evidence Matrix

- [409 — D-01 Capability-Specific Oracle Evidence Plan and Cross-Oracle Coverage Matrix](409-d01-capability-specific-oracle-evidence-plan-and-cross-oracle-coverage-matrix-batch404.md) maps independent oracle strategies across all 61 custom/global identities and retrieval provenance across 50 inherited identities.
- Separates test references from independent evidence and defines domain-specific fixtures, conventions, reviewer scope and priority work packages.
- Strategy-only; no oracle implementation, fixture or test created.
- Next: Batch 405 — D-01 oracle implementation independence audit and golden-vector provenance workflow.


## Batch 405 — D-01 Oracle Independence and Golden Vectors

- [410 — D-01 Oracle Implementation Independence Audit and Golden-Vector Provenance Workflow](410-d01-oracle-independence-and-golden-vector-provenance-workflow-batch405.md) defines independent oracle authorship, golden-vector derivation/review, property/metamorphic testing and anti-leakage.
- Provides detailed future evidence-package coverage for base conversion and MIDI frequency; no expected outputs fabricated and no oracle/tests created.
- Next: Batch 406 — D-01 oracle work-package execution order, coverage exit criteria and evidence-debt burn-down.


## Batch 406 — D-01 Oracle Work Packages and Evidence Debt

- [411 — D-01 Oracle Work-Package Execution Order, Coverage Exit Criteria and Evidence-Debt Burn-Down](411-d01-oracle-work-package-order-coverage-exit-criteria-and-evidence-debt-burn-down-batch406.md) defines WP00–WP14 and family-specific exit criteria.
- Adds multidimensional coverage, per-gate evidence-debt tracking and stop/escalation rules; confirms no oracle package has been executed.
- No code, fixtures, tests or activation.
- Next: Batch 407 — D-01 cross-capability shared dependency, oracle reuse and evidence scope isolation audit.


## Batch 407 — D-01 Shared Dependencies and Oracle Reuse

- [412 — D-01 Cross-Capability Shared Dependency, Oracle Reuse and Evidence Scope Isolation Audit](412-d01-cross-capability-shared-dependency-oracle-reuse-and-evidence-scope-isolation-batch407.md) maps dependency edge types, common blast-radius groups and evidence invalidation.
- Separates schema primitive reuse from semantic contract/oracle receipt reuse; highlights shared registration/retrieval and API cold-start dependencies.
- No dependency or code changes.
- Next: Batch 408 — D-01 runtime dependency graph closure, native/model artifact provenance and cold-start boundary audit.


## Batch 408 — D-01 Runtime Dependencies and Cold-Start Boundary

- [413 — D-01 Runtime Dependency Graph Closure, Native/Model Artifact Provenance and Cold-Start Boundary Audit](413-d01-runtime-dependency-graph-native-artifact-provenance-and-cold-start-boundary-audit-batch408.md) inspects base/optional requirements, Render, CI, API imports, lazy loaders and library_readiness.
- Finds Render/base vs CI dependency mismatch, API startup graph_spec NumPy/SymPy import attempt, only three optional CI smoke groups, and inventory-only package readiness.
- Maps native/system/model artifact provenance and three distinct runtime profiles.
- No dependency, code, test, CI or deployment changes.
- Next: Batch 409 — D-01 dependency lock/constraints strategy, reproducible build provenance and worker environment separation.


## Batch 409 — D-01 Dependency Locks and Reproducible Builds

- [414 — D-01 Dependency Lock/Constraints Strategy, Reproducible Build Provenance and Worker Environment Separation](414-d01-dependency-lock-constraints-reproducible-build-and-worker-environment-separation-batch409.md) proposes pip-tools as the least disruptive lock compiler for the existing pip/Render flow.
- Separates API and optional worker locks, hash verification, native/model artifact provenance and CI drift checks.
- No lockfiles or dependency changes created.
- Next: Batch 410 — D-01 runtime dependency readiness states, worker deployment truth and capability availability contract.


## Batch 410 — D-01 Runtime Dependency Readiness and Capability Availability

- [415 — D-01 Runtime Dependency Readiness States, Worker Deployment Truth and Capability Availability Contract](415-d01-runtime-dependency-readiness-worker-deployment-truth-and-capability-availability-contract-batch410.md) separates package presence, importability, adapter integration, worker health and release readiness.
- Audits current health endpoints and confirms worker deployment is not established by the inspected Render config.
- Defines typed availability and safe degradation; no source, worker or deployment changes.
- Next: Batch 411 — D-01 worker lifecycle, job admission, heartbeat expiry and safe shutdown contract.


## Batch 411 — D-01 Worker Lifecycle and Durable Jobs

- [416 — D-01 Worker Lifecycle, Job Admission, Heartbeat Expiry and Safe Shutdown Contract](416-d01-worker-lifecycle-job-admission-heartbeat-expiry-and-safe-shutdown-contract-batch411.md) defines durable queue states, leases/fencing, heartbeat, admission, retries, cancellation and drain.
- Audits current voice jobs as same-process BackgroundTasks with persisted status, not a durable distributed queue.
- Recommends a Postgres-backed queue candidate before adding a broker; no implementation or schema changes.
- Next: Batch 412 — D-01 job payload privacy, retention, idempotency and result-storage threat model.


## Batch 412 — D-01 Job Privacy, Retention and Idempotency

- [417 — D-01 Job Payload Privacy, Retention, Idempotency and Result-Storage Threat Model](417-d01-job-payload-privacy-retention-idempotency-and-result-storage-threat-model-batch412.md) defines job data classes, object-level authorization, payload/output storage, idempotency, deletion and privacy-safe logs.
- Audits current voice payload/result handling and defines 14 storage/job threats; RLS/schema/backup policy still requires source audit.
- No storage/database/API changes.
- Next: Batch 413 — D-01 job-type resource budgets, queue fairness and multi-tenant admission isolation.


## Batch 413 — D-01 Job Resource Budgets and Queue Fairness

- [418 — D-01 Job-Type Resource Budgets, Queue Fairness and Multi-Tenant Admission Isolation](418-d01-job-type-resource-budgets-queue-fairness-and-multi-tenant-admission-isolation-batch413.md) defines J0–J7 classes, resource budgets, admission scopes and fairness.
- Confirms existing rate limits do not bound queue depth/concurrency/resource use; numerical budgets remain unmeasured.
- No queue/worker implementation.
- Next: Batch 414 — D-01 job observability, SLO/error-budget model and queue/worker incident response.


## Batch 414 — D-01 Job Observability and Incident Response

- [419 — D-01 Job Observability, SLO/Error-Budget Model and Queue/Worker Incident Response](419-d01-job-observability-slo-error-budget-and-incident-response-batch414.md) defines job SLIs, per-class SLOs, error-budget principles and incident runbooks.
- No numeric thresholds invented; baseline measurement and owner approval required.
- No monitoring or runtime implementation.
- Next: Batch 415 — D-01 worker/queue failure-injection and recovery verification catalogue.


## Batch 415 — D-01 Worker/Queue Failure-Injection

- [420 — D-01 Worker/Queue Failure-Injection and Recovery Verification Catalogue](420-d01-worker-queue-failure-injection-and-recovery-verification-catalogue-batch415.md) defines QF01–QF60 with deterministic failure points, expected transitions and invariants.
- Covers claims, fencing, provider uncertainty, cancellation races, partial storage writes, shutdown, fairness, authorization and backup recovery.
- No fault injection or tests executed.
- Next: Batch 416 — D-01 worker/queue security boundary, database RPC authorization and job state mutation audit.


## Batch 416 — D-01 Database Queue Security and State Mutation

- [421 — D-01 Worker/Queue Security Boundary, Database RPC Authorization and Job State Mutation Audit](421-d01-worker-queue-security-boundary-database-rpc-authorization-and-job-state-mutation-audit-batch416.md) inspects the actual Supabase RLS, voice-job and rate-limit migrations.
- Confirms current service-role job flow, four-state schema and missing DB lease/claim/cancel/fencing enforcement; documents owner-filtering and Python-only immutability guard.
- No SQL, RLS, RPC or runtime changes.
- Next: Batch 417 — D-01 database queue transaction semantics, atomic claim RPC and lease-fencing contract.


## Batch 417 — D-01 Database Queue Transactions

- [422 — D-01 Database Queue Transaction Semantics, Atomic Claim RPC and Lease-Fencing Contract](422-d01-database-queue-transaction-semantics-atomic-claim-rpc-and-lease-fencing-batch417.md) defines atomic enqueue, claim, lease, fencing, completion, cancellation, retry and reconciliation semantics.
- Specifies Postgres/Supabase RPC boundaries and service-role trust limitations; no SQL or RPC implemented.
- Next: Batch 418 — D-01 database state-machine enforcement, RPC privilege matrix and Supabase RLS/service-role isolation design.


## Batch 418 — D-01 Database State-Machine and RLS Isolation

- [423 — D-01 Database State-Machine Enforcement, RPC Privilege Matrix and Supabase RLS/Service-Role Isolation Design](423-d01-database-state-machine-enforcement-rpc-privilege-matrix-and-supabase-rls-isolation-design-batch418.md) defines role boundaries, RLS/column access, narrow RPCs and DB-enforced state transitions.
- Uses current Supabase security guidance for service_role RLS bypass and safe SECURITY DEFINER ownership/search_path.
- No SQL, grants, RLS or runtime changes.
- Next: Batch 419 — D-01 Supabase live catalog verification checklist and safe migration/backfill plan.


## Batch 419 — D-01 Supabase Live Catalog and Migration Plan

- [424 — D-01 Supabase Live Catalog Verification Checklist and Safe Migration/Backfill Plan](424-d01-supabase-live-catalog-verification-and-safe-migration-backfill-plan-batch419.md) provides read-only catalog SQL and staged additive migration/backfill gates.
- Live Supabase was not queried; legacy NULL-owner rows must never be backfilled by inference.
- No database or schema changes.
- Next: Batch 420 — D-01 API/worker service identity, secret rotation and credential boundary audit.


## Batch 420 — D-01 API/Worker Credential Boundary

- [425 — D-01 API/Worker Service Identity, Secret Rotation and Credential Boundary Audit](425-d01-api-worker-service-identity-secret-rotation-and-credential-boundary-audit-batch420.md) audits Render, local examples, API request headers and CI secret use without accessing values.
- Documents legacy Supabase service_role use, the existing SUPABASE_SECRET_KEY fallback and staged rotation/least-privilege worker model.
- No credentials or environments changed.
- Next: Batch 421 — D-01 credential usage call-site closure, secret leakage scan scope and environment parity verification.


## Batch 421 — D-01 Credential Call-Site and Environment Parity

- [426 — D-01 Credential Usage Call-Site Closure, Secret Leakage Scan Scope and Environment Parity Verification](426-d01-credential-usage-callsite-closure-secret-leakage-scan-and-environment-parity-batch421.md) maps frontend/API/admin/scripts/voice/RAG/Render/CI credential use.
- Identifies the modern Supabase secret-key Bearer-header mismatch in grant_admin.py and the frontend publishable-key name mismatch in .env.example.
- Defines scoped secret scanning and runtime redaction; no secret values accessed.
- Next: Batch 422 — D-01 Supabase secret-key compatibility, admin script safety and credential rotation test plan.


## Batch 422 — D-01 Supabase Key Compatibility and Admin Script Safety

- [427 — D-01 Supabase Secret-Key Compatibility, Admin Script Safety and Credential Rotation Test Plan](427-d01-supabase-secret-key-compatibility-admin-script-safety-and-rotation-test-plan-batch422.md) defines legacy/new key header tests, admin script dry-run/confirmation, frontend bundle checks and rotation.
- Existing API header tests do not cover grant_admin.py; no credentials or code changed.
- Next: Batch 423 — D-01 secret-scanning coverage, Git-history/artifact exposure audit and runtime redaction verification plan.


## Batch 423 — D-01 Secret Scanning and Runtime Redaction

- [428 — D-01 Secret-Scanning Coverage, Git-History/Artifact Exposure Audit and Runtime Redaction Verification Plan](428-d01-secret-scanning-coverage-git-history-artifact-exposure-and-runtime-redaction-plan-batch423.md) records path-specific history checks and a bounded scan of three representative Actions artifacts.
- Common token patterns had zero matches in those artifacts; GitHub secret-scanning alert status remains UNKNOWN because the alerts endpoint was inaccessible.
- Defines full scan scope and runtime redaction acceptance tests; no credentials or artifacts modified.
- Next: Batch 424 — D-01 credential rotation readiness, secret inventory ownership and deployment rollback matrix.


## Batch 424 — D-01 Credential Rotation Readiness

- [429 — D-01 Credential Rotation Readiness, Secret Inventory Ownership and Deployment Rollback Matrix](429-d01-credential-rotation-readiness-secret-inventory-ownership-and-deployment-rollback-matrix-batch424.md) defines credential ownership/lifecycle, Supabase key migration and rollback.
- Rotation remains NOT_READY until admin-script compatibility and staging verification are complete.
- No credentials or environments changed.
- Next: Batch 425 — D-01 credential boundary threat model, compromise blast radius and least-privilege migration prioritization.


## Batch 425 — D-01 Credential Threat Model and Least Privilege

- [430 — D-01 Credential Boundary Threat Model, Compromise Blast Radius and Least-Privilege Migration Prioritization](430-d01-credential-boundary-threat-model-compromise-blast-radius-and-least-privilege-prioritization-batch425.md) maps credential compromise and prioritizes least-privilege remediation.
- Defines revocation propagation to active jobs, workers and caches; no credentials or policies changed.
- Next: Batch 426 — D-01 end-to-end credential and authorization test matrix across API, admin, queue and frontend.


## Batch 426 — D-01 End-to-End Credential and Authorization Matrix

- [431 — D-01 End-to-End Credential and Authorization Test Matrix Across API, Admin, Queue and Frontend](431-d01-end-to-end-credential-and-authorization-test-matrix-api-admin-queue-frontend-batch426.md) maps existing tests and defines AUTH426/KEY426/ROT426 release-blocking cases.
- Confirms fake-store voice tests do not prove live RLS/DB enforcement; admin script, worker and frontend bundle coverage remain incomplete.
- No tests or runtime changes.
- Next: Batch 427 — D-01 security evidence execution readiness, test ownership and release gate integration plan.


## Batch 427 — D-01 Security Evidence and CI Gate Integration

- [432 — D-01 Security Evidence Execution Readiness, Test Ownership and Release Gate Integration Plan](432-d01-security-evidence-execution-readiness-test-ownership-and-release-gate-integration-batch427.md) maps current CI and defines T0–T7 tiers and S0–S9 release gates.
- Confirms migration CI tests owner FK/index/cascade but not RLS/grants/RPC/state-machine/queue behavior.
- No tests or workflows changed.
- Next: Batch 428 — D-01 security gate coverage gap analysis and minimal test suite design.


## Batch 428 — D-01 Security Test Gap Analysis

- [433 — D-01 Security Gate Coverage Gap Analysis and Minimal Test Suite Design](433-d01-security-gate-coverage-gap-analysis-and-minimal-test-suite-design-batch428.md) maps S0–S9 and defines minimal focused test additions/extensions.
- Defers queue tests until real schema/RPC exists; no dummy fixtures or tests created.
- Next: Batch 429 — D-01 security test dependency graph, environment cost and CI runtime budget.


## Batch 429 — D-01 Security Test Dependency Graph and CI Runtime Budget

- [434 — D-01 Security Test Dependency Graph, Environment Cost and CI Runtime Budget](434-d01-security-test-dependency-graph-environment-cost-and-ci-runtime-budget-batch429.md) maps T0–T7 prerequisites, environment isolation and CI resource accounting.
- Notes the core unit job's extended dependency set versus Render's base requirements and the need to measure runtime rather than invent cost.
- No CI, test, source or deployment changes.

## Batch 430 — D-01 API Base-Only Runtime Verification and CI/Render Parity

- [435 — D-01 API Base-Only Runtime Verification and CI/Render Environment Parity](435-d01-api-base-only-runtime-verification-and-ci-render-parity-batch430.md) compares Render's exact base requirements with CI's extended API import environment.
- Identifies Python patch mismatch and graph validation fail-open behavior when optional NumPy/SymPy are unavailable.
- Defines base-only import/HTTP health smoke, optional adapter, voice/model and production readiness evidence lanes.
- No source, tests, workflows, dependencies, credentials, database, API, worker, merge or deployment changes.
- Next: Batch 431 — D-01 graph capability dependency contract, fail-closed validation and worker readiness evidence.


## Batch 431 — D-01 Graph Capability Dependency and Fail-Closed Readiness

- [436 — D-01 Graph Capability Dependency Contract, Fail-Closed Validation and Worker Readiness Evidence](436-d01-graph-capability-dependency-fail-closed-and-worker-readiness-batch431.md) traces graph execution through API, validation and the current Next.js renderer.
- Identifies the missing-validator fail-open condition, API continuation after graph failure, and structured graph payload disconnect from the active UI.
- Defines a single versioned graph contract, readiness states, strict output checks, independent correctness evidence and worker boundary.
- No source, frontend, tests, dependencies, CI, worker or deployment changes.
- Next: Batch 432 — D-01 graph payload canonicalization, API lesson schema integration and browser renderer contract.


## Batch 432 — D-01 Graph Payload Canonicalization and Browser Renderer

- [437 — D-01 Graph Payload Canonicalization, API Lesson Schema Integration and Browser Renderer Contract](437-d01-graph-payload-canonicalization-api-lesson-schema-and-browser-renderer-batch432.md) proposes GraphLesson v1 embedded in Lesson v2 with stable state references.
- Preserves engine-owned geometry, binds narration overlays to graph state IDs, and keeps graph payload in the persisted lesson object.
- Recommends native React SVG from validated numeric samples; no raw-expression evaluation or external CDN.
- Defines the 262,144-byte JSONB persistence limit, size checks, timeline alignment and legacy compatibility.
- No source, frontend, tests, dependencies, CI, worker, database or deployment changes.
- Next: Batch 433 — D-01 graph schema field-level limits, JSONB size budget and deterministic serialization.


## Batch 433 — D-01 Graph Field Limits and Deterministic Serialization

- [438 — D-01 Graph Schema Field-Level Limits, JSONB Size Budget and Deterministic Serialization](438-d01-graph-schema-field-limits-jsonb-size-budget-and-deterministic-serialization-batch433.md) consolidates graph expression, sample, feature and state limits from source.
- Identifies missing sample-count/exponent/depth bounds, silent axis fallback and permissive numeric type checks.
- Defines strict graph payload validation, canonical hash boundaries and measured size checks under the 262,144-byte JSONB constraint.
- Separates Python-local deterministic hashing from cross-language RFC 8785 canonicalization.
- No code, tests, dependencies, migrations, frontend, CI or deployment changes.
- Next: Batch 434 — D-01 graph correctness oracle, property-based boundary matrix and numerical tolerance protocol.


## Batch 434 — D-01 Graph Correctness Oracle and Numerical Tolerance

- [439 — D-01 Graph Correctness Oracle, Property-Based Boundary Matrix and Numerical Tolerance Protocol](439-d01-graph-correctness-oracle-property-boundary-and-numeric-tolerance-batch434.md) identifies precision collapse, unsegmented discontinuities and approximate root classification.
- Defines an independent scalar evaluator, exact-rational/Sturm root oracle, domain tests and measured cross-platform tolerances.
- Recommends full-precision float64 samples for GraphLesson v1 and strict continuous-domain behavior initially.
- No code, tests, dependencies, frontend, worker, CI, migration or deployment changes.
- Next: Batch 435 — D-01 graph domain analysis, discontinuity segmentation and safe expression grammar.


## Batch 435 — D-01 Graph Domain Analysis and Safe Expression Grammar

- [440 — D-01 Graph Domain Analysis, Discontinuity Segmentation and Safe Expression Grammar](440-d01-graph-domain-analysis-discontinuity-and-safe-expression-grammar-batch435.md) defines a bounded AST parser and conservative interval/domain checks.
- Recommends strict continuous-domain v1, rejecting tan/rational poles and partial sqrt/log domains instead of connecting across gaps.
- Preserves current expression length, numeric token and signed one-digit exponent limits; corrects the earlier exponent-bound interpretation.
- Avoids passing raw learner text to SymPy parse_expr/lambdify and defines explicit domain/error states.
- No parser, code, tests, dependencies, frontend, CI, worker, migration or deployment changes.
- Next: Batch 436 — D-01 graph interval arithmetic soundness, domain proof cases and discontinuity false-negative audit.


## Batch 436 — D-01 Graph Interval Arithmetic Soundness

- [441 — D-01 Graph Interval Arithmetic Soundness, Domain Proof Cases and Discontinuity False-Negative Audit](441-d01-graph-interval-arithmetic-soundness-and-domain-false-negative-audit-batch436.md) defines conservative interval proof outcomes and exact rational denominator analysis.
- Covers tan poles, division roots, sqrt/log domains, outward rounding, interval dependency and false-negative audit cases independent of the sample grid.
- Requires zero unsafe acceptance and explicit UNVERIFIED fallback; no code or tests created.
- No parser, dependencies, frontend, CI, worker, migration or deployment changes.
- Next: Batch 437 — D-01 graph domain proof corpus, independent differential oracle and release evidence receipt.


## Batch 437 — D-01 Graph Proof Corpus and Release Evidence

- [442 — D-01 Graph Domain Proof Corpus, Independent Differential Oracle and Release Evidence Receipt](442-d01-graph-domain-proof-corpus-independent-oracle-and-release-evidence-batch437.md) defines grammar/domain/numeric/root/delivery evidence layers.
- Adds 25 real mathematical/domain cases, independent scalar and exact polynomial root oracles, and a versioned release receipt.
- Requires zero unsafe domain acceptance and blocks READY when proof is missing.
- No code, tests, dependencies, frontend, CI, worker, migration or deployment changes.
- Next: Batch 438 — D-01 graph runtime resource bounds, adaptive sampling decision and free-tier execution isolation.


## Batch 438 — D-01 Graph Runtime Resource Bounds and Free-Tier Isolation

- [443 — D-01 Graph Runtime Resource Bounds, Adaptive Sampling Decision and Free-Tier Execution Isolation](443-d01-graph-runtime-resource-bounds-adaptive-sampling-and-free-tier-isolation-batch438.md) audits synchronous graph execution, rate limits and missing per-capability resource controls.
- Confirms Render Free has no separate background worker service, has 512 MB RAM/0.1 CPU and single-instance/idle-spin-down limitations.
- Compares stdlib graph, minimal NumPy/SymPy, browser-local AST and worker options; identifies 240-point under-sampling for high-frequency functions.
- No benchmark, code, tests, dependencies, worker, CI, Render service or deployment changes.
- Next: Batch 439 — D-01 graph performance benchmark protocol, cold/warm import cost and concurrency admission thresholds.


## Batch 439 — D-01 Graph Performance Benchmark and Concurrency Admission

- [444 — D-01 Graph Performance Benchmark Protocol, Cold/Warm Import Cost and Concurrency Admission Thresholds](444-d01-graph-performance-benchmark-cold-warm-import-and-concurrency-admission-batch439.md) defines cold/warm phases, dependency comparisons, CPU/RSS instrumentation and constrained-runtime tests.
- Defines concurrency 1/2/3 and evidence-based admission thresholds without inventing latency or memory budgets.
- Requires correctness and sampling adequacy for every benchmarked graph; no benchmark was executed.
- No source, tests, dependencies, worker, CI, Render service, database or deployment changes.
- Next: Batch 440 — D-01 graph benchmark artifact schema, reproducibility hashes and CI evidence integration.


## Batch 440 — D-01 Graph Benchmark Artifact and CI Evidence

- [445 — D-01 Graph Benchmark Artifact Schema, Reproducibility Hashes and CI Evidence Integration](445-d01-graph-benchmark-artifact-schema-reproducibility-and-ci-evidence-batch440.md) defines benchmark schema, source/environment fingerprints and separate hash boundaries.
- Separates PR correctness smoke, scheduled/manual performance runs and constrained Render simulation; keeps live provider benchmarks separate.
- Defines comparable-run and robust regression policy without arbitrary latency thresholds.
- No workflow, test, benchmark, dependency, source, worker, CI or deployment changes.
- Next: Batch 441 — D-01 graph benchmark harness source audit, instrumentation feasibility and safe execution plan.


## Batch 441 — D-01 Graph Benchmark Harness Audit

- [446 — D-01 Graph Benchmark Harness Source Audit, Instrumentation Feasibility and Safe Execution Plan](446-d01-graph-benchmark-harness-source-audit-and-safe-execution-plan-batch441.md) identifies reusable atomic artifact writing and CI artifact patterns.
- Keeps the live Groq lesson benchmark separate and specifies a standard-library graph harness with CPU/RSS/cold/warm measurements.
- Defines staged implementation and approval gates; no code or benchmark was run.
- No source, tests, workflow, dependencies, worker, CI or deployment changes.
- Next: Batch 442 — D-01 graph benchmark baseline risk review, benchmark gate sequencing and approval checklist.


## Batch 442 — D-01 Graph Risk Review and Approval Checklist

- [447 — D-01 Graph Benchmark Baseline Risk Review, Benchmark Gate Sequencing and Approval Checklist](447-d01-graph-benchmark-baseline-risk-gates-and-approval-checklist-batch442.md) consolidates the critical fail-open, domain, precision, oracle, API/UI, sampling and free-tier risks.
- Defines G0–G8 implementation gates and separate approvals for source/tests, parser, payload, frontend, runtime/CI and deployment.
- Recommends fail-closed safety as the first implementation batch; no implementation is authorized by the document.
- No source, tests, dependencies, benchmark, workflow, frontend, migration, worker or deployment changes.
- Next: Batch 443 — D-01 graph first-stage fail-closed test design and source change scope.


## Batch 443 — D-01 Graph First-Stage Fail-Closed Test Design

- [448 — D-01 Graph First-Stage Fail-Closed Test Design and Source Change Scope](448-d01-graph-first-stage-fail-closed-test-design-and-source-scope-batch443.md) maps the AIEngine fail-open condition and API continuation path.
- Defines default-deny graph visual authorization, a sanitized execution-route copy and explicit text-only degradation.
- Specifies G1-01–G1-20 tests and the narrow source/test boundary; no implementation is authorized.
- No source, tests, dependencies, frontend, CI, migration, worker or deployment changes.
- Next: Batch 444 — D-01 G1 fail-closed test dependency graph, isolation matrix and regression impact audit.


## Batch 444 — D-01 G1 Test Dependency and Isolation Audit

- [449 — D-01 G1 Fail-Closed Test Dependency Graph, Isolation Matrix and Regression Impact Audit](449-d01-g1-test-dependency-isolation-and-regression-impact-audit-batch444.md) maps the normalizer, optional graph imports, planner/orchestrator, API and persistence test paths.
- Records the four existing graph normalization tests that must be refactored under default-deny, without losing axis-bound coverage.
- Defines T0–T7 dependency tiers, subprocess import isolation, cache/environment cleanup and regression coverage.
- No source, tests, dependencies, CI, frontend, migration, worker or deployment changes.
- Next: Batch 445 — D-01 G1 route-copy contract, API response compatibility and persistence schema review.


## Batch 445 — D-01 G1 Response Compatibility and Persistence Review

- [450 — D-01 G1 Route-Copy Contract, API Response Compatibility and Persistence Schema Review](450-d01-g1-route-copy-response-compatibility-and-persistence-review-batch445.md) defines route-copy and nested status semantics.
- Recommends preserving the original route, using one sanitized copy for planner/orchestrator, and persisting text-only visual status inside the existing lesson_content JSONB object.
- No database migration or frontend change is required for G1; no visible status banner is claimed.
- No source, frontend, tests, migration, dependencies, CI or deployment changes.
- Next: Batch 446 — D-01 G1 full consumer/contract inventory and backward-compatibility test design.


## Batch 446 — D-01 G1 Consumer Inventory and Backward Compatibility

- [451 — D-01 G1 Full Consumer/Contract Inventory and Backward-Compatibility Test Design](451-d01-g1-full-consumer-inventory-and-backward-compatibility-test-design-batch446.md) maps the production browser consumer and all relevant in-repository API/test consumers.
- Records the non-graph route object-identity constraint, the unchanged internal planner/graph-handler contracts, and BC-01–BC-20 compatibility tests.
- No source, tests, frontend, schema, migration, CI or deployment changes.
- Next: Batch 447 — D-01 G1 response-state machine, error precedence and status transition invariants.


## Batch 447 — D-01 G1 Response-State Machine

- [452 — D-01 G1 Response-State Machine, Error Precedence and Status Transition Invariants](452-d01-g1-response-state-machine-and-status-transition-invariants-batch447.md) separates graph policy, non-graph execution, lesson generation and persistence states.
- Defines T01–T11 transitions, status invariants, error precedence, contradictory-state rejection and SM-01–SM-15 table-driven test cases.
- No source, tests, frontend, migration, dependencies, CI or deployment changes.
- Next: Batch 448 — D-01 G1 state-machine invariant coverage, test oracle and failure-injection matrix.


## Batch 448 — D-01 G1 Invariant Coverage and Failure Injection

- [453 — D-01 G1 State-Machine Invariant Coverage, Test Oracle and Failure-Injection Matrix](453-d01-g1-state-invariant-coverage-oracle-and-failure-injection-batch448.md) maps I-01–I-20 to independent test oracles and defines FI-01–FI-20 fault cases.
- Requires real planner/orchestrator consistency checks, graph-handler spy, actual AI normalizer path, guest/auth persistence assertions and CI collection evidence.
- No source, tests, fixtures, dependencies, CI, frontend, migration or deployment changes.
- Next: Batch 449 — D-01 G1 security/trust boundary review and graph authorization non-bypass analysis.


## Batch 449 — D-01 G1 Security and Non-Bypass Review

- [454 — D-01 G1 Security/Trust Boundary Review and Graph Authorization Non-Bypass Analysis](454-d01-g1-security-trust-boundary-and-authorization-non-bypass-review-batch449.md) separates route execution denial from model-output denial.
- Defines SEC-01–SEC-18 invariants and SEC-T01–SEC-T20 negative security tests for request injection, prompt influence, route split-brain, direct handler access, optional imports, shared state and metadata spoofing.
- Full call-site/alternate-route closure remains the next required research step.
- No source, tests, frontend, migration, dependencies, CI or deployment changes.
- Next: Batch 450 — D-01 G1 complete graph call-site inventory, API route enumeration and scope closure.


## Batch 450 — D-01 G1 Complete Call-Site and API Route Scope Closure

- [455 — D-01 G1 Complete Graph Call-Site Inventory, API Route Enumeration and Scope Closure](455-d01-g1-complete-graph-callsite-api-route-and-scope-closure-batch450.md) inventories all 11 FastAPI routes and the graph execution call chain.
- Confirms /api/lesson is the only public API route reaching the planner/orchestrator graph execution path at the pinned baseline; internal registry access remains outside the public API guarantee.
- Finds /api/assessment/generate consumes persisted lesson_content; adds a content-only prompt projection requirement to keep operational visual status out of assessment facts.
- Batch 445 and 446 docs were updated with this additional persisted-lesson consumer.
- No source, tests, frontend, migration, dependencies, CI or deployment changes.
- Next: Batch 451 — D-01 G1 implementation readiness gate, exact diff checklist and owner approval record.


## Batch 451 — D-01 G1 Implementation Readiness Gate

- [456 — D-01 G1 Implementation Readiness Gate, Exact Diff Checklist and Owner Approval Record](456-d01-g1-implementation-readiness-and-exact-diff-approval-gate-batch451.md) consolidates the proposed source/test diff and acceptance evidence.
- Splits future work into G1-A normalizer, G1-B API route gate and G1-C persistence/assessment metadata isolation.
- Readiness is **READY FOR OWNER REVIEW, NOT AUTHORIZED FOR IMPLEMENTATION**. Research permission does not grant code/test/dependency/CI/frontend/database/deployment permission.
- No source, tests, dependencies, CI, frontend, migration, PR, merge or deployment changes.
- Next: Batch 452 — D-01 G1 remaining risk register, rollback contract and operational monitoring requirements.


## Batch 452 — D-01 G1 Risk, Rollback and Monitoring

- [457 — D-01 G1 Remaining Risk Register, Rollback Contract and Operational Monitoring Requirements](457-d01-g1-risk-register-rollback-and-operational-monitoring-batch452.md) defines RSK-01–RSK-20, safe rollback, privacy-safe monitoring and post-deployment verification.
- Critical rule: never roll back to pre-G1 fail-open behavior. No new metrics service or dependency is required.
- Monitoring/rollback checklists are documented only; no deployment or rollback was performed.
- No source, tests, frontend, migration, CI, PR, merge or deployment changes.
- Next: Batch 453 — D-01 G1 cross-document consistency audit and final decision ledger.


## Batch 453 — D-01 G1 Cross-Document Consistency and Decision Ledger

- [458 — D-01 G1 Cross-Document Consistency Audit and Final Decision Ledger](458-d01-g1-cross-document-consistency-and-final-decision-ledger-batch453.md) reconciles Batches 443–452 and records 21 canonical decisions.
- Final proposed diff: two production files and three test files (including one new API test module); existing route-identity test remains unchanged.
- G1 design is **READY FOR OWNER REVIEW**, while implementation and deployment remain **NOT AUTHORIZED**.
- CI collection and baseline test evidence remain open.
- No source, tests, frontend, migration, dependencies, CI or deployment changes.
- Next: Batch 454 — D-01 G1 CI workflow collection audit and test execution command verification.


## Batch 454 — D-01 G1 CI Collection and Command Audit

- [459 — D-01 G1 CI Workflow Collection Audit and Test Execution Command Verification](459-d01-g1-ci-workflow-collection-and-command-audit-batch454.md) inspects both workflow files and their exact test commands.
- Confirms python -m unittest discover -s tests -v collects the proposed unittest module; G1-09 must simulate missing graph imports in a subprocess because the core job installs optional science-core.
- No workflow change, test run or source modification was made.
- Next: Batch 455 — D-01 G1 baseline test risk, optional-dependency environment matrix and CI gap closure plan.


## Batch 455 — D-01 G1 Dependency-Tier and CI Gap Closure

- [460 — D-01 G1 Baseline Test Risk, Optional-Dependency Environment Matrix and CI Gap Closure Plan](460-d01-g1-dependency-tier-and-ci-gap-closure-plan-batch455.md) defines root-only, partial dependency, science-core and validator failure tiers.
- Separates API fail-closed tests from direct internal graph-handler diagnostics and defines isolated root-only verification commands.
- No workflow change, test execution, source or dependency change was made.
- Next: Batch 456 — D-01 G1 test fixture design, real AIEngine normalization integration and safe API test harness.


## Batch 456 — D-01 G1 Real AIEngine Test Harness

- [461 — D-01 G1 Test Fixture Design, Real AIEngine Normalization Integration and Safe API Test Harness](461-d01-g1-real-ai-normalizer-test-harness-and-fixture-design-batch456.md) defines a fake completion client while keeping the real AIEngine generation/normalization path active.
- Defines real planner/orchestrator spies, a graph-handler non-invocation proof, deterministic retry fixtures and isolated persistence/assessment seams.
- No source, tests, fixtures, dependencies, CI, frontend, migration or deployment changes.
- Next: Batch 457 — D-01 G1 test fixture contract validation, retry/failure semantics and API threadpool isolation.


## Batch 457 — D-01 G1 Fixture, Retry and Threadpool Audit

- [462 — D-01 G1 Test Fixture Contract Validation, Retry/Failure Semantics and API Threadpool Isolation](462-d01-g1-test-fixture-contract-validation-retry-failure-and-threadpool-isolation-batch457.md) verifies the proposed test harness against pinned source.
- Corrects the prompt/normalizer mismatch (base schema 1–4 sequence units vs correction prompt 1–3), defines 12 retry/failure cases, and records truncation behavior.
- Documents cached singleton and rate-limit isolation, worker-thread identity, concurrent fake-response mapping and cancellation limitations.
- No source, tests, fixtures, dependencies, CI, database or deployment changes; no tests were run.
- Next: Batch 458 — D-01 G1 test-to-requirement traceability, exact case IDs and independent assertion oracles.


## Batch 458 — D-01 G1 Test Traceability and Independent Oracles

- [463 — D-01 G1 Test-to-Requirement Traceability, Exact Case IDs and Independent Assertion Oracles](463-d01-g1-test-to-requirement-traceability-and-independent-oracles-batch458.md) maps G1, state-machine, invariant, failure-injection, security and compatibility requirements to canonical cases.
- Defines O0–O9 oracle tiers and NRM/GEN/API/PERSIST/CONC/COMPAT test case families.
- Preserves the exact G1 file-change boundary and distinguishes existing regression evidence from tests that would need new assertions.
- No source, tests, fixtures, dependencies, CI or deployment changes; no tests were run.
- Next: Batch 459 — D-01 G1 test fixture inventory, deterministic payload goldens and test-data/oracle separation.


## Batch 459 — D-01 G1 Fixture Golden and Test-Data/Oracle Separation

- [464 — D-01 G1 Test Fixture Inventory, Deterministic Payload Goldens and Test-Data/Oracle Separation](464-d01-g1-test-fixture-inventory-and-deterministic-payload-goldens-batch459.md) defines one source-aligned four-step advanced lesson golden.
- Corrects the three-way sequence contract: base prompt exactly one, correction prompt 1–3, normalizer 1–4; canonical fixture uses exactly one.
- Records a deterministic SHA-256 for compact fixture JSON, with explicit canonicalization and no JCS claim.
- Separates input golden, expected normalized output, provider call oracle and API/persistence oracle.
- No fixture file, source, tests, dependencies, CI or deployment changes; no tests were run.
- Next: Batch 460 — D-01 G1 test harness architecture, patch topology and fixture execution order.


## Batch 460 — D-01 G1 Test Harness Patch Topology

- [465 — D-01 G1 Test Harness Architecture, Patch Topology and Fixture Execution Order](465-d01-g1-test-harness-patch-topology-and-fixture-execution-order-batch460.md) maps each test to the exact production lookup point it may patch.
- Keeps real generation, normalizer, planner/orchestrator and non-graph execution active; defines graph spy, persistence capture and threadpool observation.
- Documents LRU cold-miss duplication, warm-cache concurrency and correct LIFO cleanup order.
- No source, tests, fixtures, dependencies, CI or deployment changes; no tests were run.
- Next: Batch 461 — D-01 G1 source-to-test call graph, patch interaction audit and hidden bypass closure.


## Batch 461 — D-01 G1 Source-to-Test Call Graph and Bypass Closure

- [466 — D-01 G1 Source-to-Test Call Graph, Patch Interaction Audit and Hidden Bypass Closure](466-d01-g1-source-to-test-call-graph-patch-interaction-and-bypass-closure-batch461.md) traces the real API, router, planner, orchestrator, normalizer, persistence and assessment paths.
- Confirms the baseline missing-validator fail-open behavior and specifies the required default-deny fix.
- Clarifies post-selected-subject route snapshot timing and identifies assessment-prompt leakage of lesson metadata.
- Confirms frontend graph draws are currently rendered as text, not plotted graphs; records ten module-level tests across two files that are not collected by the unittest-only workflow.
- No source, tests, dependencies, CI, frontend, database or deployment changes; no tests were run.
- Next: Batch 462 — D-01 G1 exact source diff design, status placement and assessment projection contract.


## Batch 462 — D-01 G1 Exact Source Diff and Status Contract

- [467 — D-01 G1 Exact Source Diff Design, Status Placement and Assessment Projection Contract](467-d01-g1-exact-source-diff-status-placement-and-assessment-projection-batch462.md) defines the exact two-file production change and three staged test batches.
- Specifies strict default-deny normalization, route-copy ordering, fixed graph diagnostic, success-only lesson status and failure behavior.
- Defines assessment prompt projection to title/steps only, preserving the lesson while excluding operational metadata.
- No source, tests, fixtures, dependencies, CI, frontend, database or deployment changes; no tests were run.
- Next: Batch 463 — D-01 G1 adversarial source-diff review, error-precedence matrix and minimal regression blast radius.


## Batch 463 — D-01 G1 Adversarial Diff and Error Precedence

- [468 — D-01 G1 Adversarial Source-Diff Review, Error-Precedence Matrix and Minimal Regression Blast Radius](468-d01-g1-adversarial-source-diff-error-precedence-and-regression-blast-radius-batch463.md) reviews nested payload mutation, validator short-circuit behavior and all FI-01–20 stages.
- Requires deep-copying graph-request routes because nested engine_payload is passed by reference into subject handlers; non-graph route identity remains unchanged.
- Defines failure precedence through authentication, rate limit, routing, planning, execution, generation, persistence and later assessment.
- No source, tests, fixtures, dependencies, CI, frontend, database or deployment changes; no tests were run.
- Next: Batch 464 — D-01 G1 source patch pseudocode, exact function-level change order and review checklist.


## Batch 464 — D-01 G1 Function-Level Source Patch Design

- [469 — D-01 G1 Source Patch Pseudocode, Exact Function-Level Change Order and Review Checklist](469-d01-g1-source-patch-pseudocode-and-function-change-order-batch464.md) defines the exact function-level design for the two production files.
- Specifies strict normalizer validation, deep route copy, fixed graph diagnostic, success-only visual status and assessment title/steps projection.
- Defines G1-A/B/C test order and review checklist; no implementation was performed.
- No source, tests, fixtures, dependencies, CI or deployment changes; no tests were run.
- Next: Batch 465 — D-01 G1 code-review threat model, mutation matrix and negative-control completeness.


## Batch 465 — D-01 G1 Threat Model and Negative Controls

- [470 — D-01 G1 Code-Review Threat Model, Mutation Matrix and Negative-Control Completeness](470-d01-g1-code-review-threat-model-mutation-matrix-and-negative-controls-batch465.md) specifies adversarial controls across authorization, validator, request/model metadata, route mutation, plan injection, status, persistence and assessment.
- Requires deep-copy route isolation and negative tests for truthy non-boolean authorization, invalid validator returns and nested payload mutation.
- Records partial-write behavior when learning_sessions succeeds but activity_events fails; no rollback claim.
- No source, tests, fixtures, dependencies, CI, frontend, database or deployment changes; no tests were run.
- Next: Batch 466 — D-01 G1 owner-approval package, fixed safety invariants and unresolved decision register.


## Batch 466 — D-01 G1 Owner-Approval Package

- [471 — D-01 G1 Owner-Approval Package, Fixed Safety Invariants and Unresolved Decision Register](471-d01-g1-owner-approval-package-fixed-invariants-and-decision-register-batch466.md) consolidates the exact scope, fixed invariants, staged exit gates and owner decisions.
- Separates the fail-closed safety requirements from optional future work such as frontend graph UI, renderer, persistence transactions, provider timeouts and deployment.
- Status remains PENDING OWNER APPROVAL; no implementation was authorized or performed.
- No source, tests, fixtures, dependencies, CI, frontend, database or deployment changes; no tests were run.
- Next: Batch 553 — D-01 G1-A schema contract partitioning, shared definitions and provider-specific record union design.


## Batch 467 — D-01 G1 Approval-Package Consistency and Version Lock

- [472 — D-01 G1 Approval-Package Consistency Audit, Source/Document Version Lock and Final Evidence Index](472-d01-g1-approval-package-consistency-source-version-lock-and-evidence-index-batch467.md) revalidates current-main source blobs and documentation-branch divergence.
- Reconciles the 64 canonical scenarios and all G1/state/invariant/failure/security/compatibility ID families; separates fixed safety invariants (FSI) from traceability invariants (I).
- Confirms the five-file proposed diff and explicitly limits two browser compatibility cases to existing E2E evidence.
- No implementation, test, fixture, CI, dependency, frontend, database, merge or deployment changes; no tests were run.
- Next: Batch 468 — D-01 G1 owner-approval decision semantics, approval evidence and implementation-branch handoff gate.


## Batch 468 — D-01 G1 Approval Semantics and Branch Handoff

- [473 — D-01 G1 Owner-Approval Decision Semantics, Approval Evidence and Implementation-Branch Handoff Gate](473-d01-g1-owner-approval-decision-semantics-approval-evidence-and-branch-handoff-batch468.md) defines explicit stage-scoped approval and stale-baseline handling.
- Separates G1-A/B/C approval from dependency, CI, frontend, database, PR, merge and deployment permission.
- Requires a fresh implementation branch from the exact approved current-main SHA; the documentation branch is not an implementation base.
- No source/test changes or test execution; G1 remains PENDING OWNER APPROVAL.
- Next: Batch 469 — D-01 G1 implementation handoff preflight checklist and Stage-A baseline evidence receipt design.


## Batch 469 — D-01 G1 Implementation Preflight and Evidence Receipt

- [474 — D-01 G1 Implementation Handoff Preflight Checklist and Stage-A Baseline Evidence Receipt Design](474-d01-g1-implementation-handoff-preflight-and-stage-a-evidence-receipt-design-batch469.md) defines fail-fast preflight gates P0–P8 and stage path allowlists.
- Rechecks current CI triggers and separates G1 test isolation from unrelated package installation, disposable PostgreSQL migration validation and frontend build jobs.
- Defines exact test commands and immutable baseline/stage/workflow evidence receipts.
- No implementation branch, source/test edits or test execution; G1 remains PENDING OWNER APPROVAL.
- Next: Batch 470 — D-01 G1 evidence receipt semantic validation, reproducibility and tamper-detection rules.


## Batch 470 — D-01 G1 Evidence Receipt Validation and Tamper Detection

- [475 — D-01 G1 Evidence Receipt Semantic Validation, Reproducibility and Tamper-Detection Rules](475-d01-g1-evidence-receipt-semantic-validation-reproducibility-and-tamper-detection-batch470.md) defines strict source/approval/branch/test-count consistency.
- Adds immutable artifact/digest rules, duplicate/supersession semantics, reproducibility comparison and RCP001–RCP024 failure codes.
- Separates baseline observations from stage PASS and does not claim a hash proves authorship.
- No receipt, schema, test or implementation created; no tests were run.
- Next: Batch 471 — D-01 G1 evidence receipt adversarial mutation catalogue and golden-vector protocol.


## Batch 471 — D-01 G1 Receipt Adversarial Mutations and Golden Vectors

- [476 — D-01 G1 Evidence Receipt Adversarial Mutation Catalogue and Golden-Vector Protocol](476-d01-g1-evidence-receipt-adversarial-mutation-catalogue-and-golden-vector-protocol-batch471.md) defines the Python-only receipt canonicalization profile and exact digest vectors.
- Adds eight invalid canonicalization vectors and 46 adversarial receipt mutations mapped to RCP findings.
- Defines duplicate/superseded receipt state tests and reproducibility rules; all fixtures remain design-only.
- No receipt, schema, test, CI or implementation changes; no tests were run.
- Next: Batch 472 — D-01 G1 evidence receipt cross-run reconciliation and stage acceptance decision matrix.


## Batch 472 — D-01 G1 Cross-Run Evidence and Stage Acceptance

- [477 — D-01 G1 Evidence Receipt Cross-Run Reconciliation and Stage Acceptance Decision Matrix](477-d01-g1-evidence-receipt-cross-run-reconciliation-and-stage-acceptance-matrix-batch472.md) defines baseline/focused/full-suite/CI evidence reconciliation.
- Maps canonical test families and requirements to G1-A/B/C acceptance gates and defines local/CI disagreement handling.
- Separates evidence validation, review, stage acceptance, merge readiness and deployment readiness.
- No test or CI run, receipt, source edit or implementation branch; G1 remains PENDING OWNER APPROVAL.
- Next: Batch 473 — D-01 G1 Stage-A test/source traceability and minimal change review matrix.


## Batch 473 — D-01 G1 Stage-A Source/Test Traceability

- [478 — D-01 G1 Stage-A Test/Source Traceability and Minimal Change Review Matrix](478-d01-g1-stage-a-source-test-traceability-and-minimal-change-review-matrix-batch473.md) audits the exact normalizer and existing tests.
- Maps NRM-001–010 to source behavior, independent assertions and optional-import isolation; preserves the axis and teaching-sequence regression boundaries.
- Defines the minimal two-file G1-A diff and forbidden changes; no source/test edits or test execution.
- Next: Batch 474 — D-01 G1 Stage-A adversarial normalizer mutation matrix and validator-exception precedence.


## Batch 474 — D-01 G1 Stage-A Adversarial Normalizer

- [479 — D-01 G1 Stage-A Adversarial Normalizer Mutation Matrix and Validator-Exception Precedence](479-d01-g1-stage-a-adversarial-normalizer-mutation-and-validator-exception-precedence-batch474.md) defines strict authorization, expression, validator and exception matrices.
- Preserves existing graph-count/axis semantics and documents one existing sequence-ordering nuance as out of G1-A scope.
- No source/test edits, fixtures or test execution; G1-A remains PENDING OWNER APPROVAL.
- Next: Batch 475 — D-01 G1 Stage-A regression blast-radius and existing-test compatibility audit.


## Batch 475 — D-01 G1 Stage-A Regression Blast-Radius

- [480 — D-01 G1 Stage-A Regression Blast-Radius and Existing-Test Compatibility Audit](480-d01-g1-stage-a-regression-blast-radius-and-existing-test-compatibility-audit-batch475.md) scans all 65 test modules for normalizer call sites and proposed authorization/validator seams.
- Finds only one graph-dependent test file requiring refactor; teaching-sequence and generation-retry call sites are text/math-only.
- Corrects Document 471's unchanged regression inventory for two uncollected module-level test files.
- No source/test edits or test execution; G1-A remains PENDING OWNER APPROVAL.
- Next: Batch 476 — D-01 G1 Stage-A test collection, optional-import isolation and baseline regression evidence closure.


## Batch 476 — D-01 G1 Stage-A Collection and Import Isolation

- [481 — D-01 G1 Stage-A Test Collection, Optional-Import Isolation and Baseline Regression Evidence Closure](481-d01-g1-stage-a-test-collection-optional-import-isolation-and-baseline-evidence-closure-batch476.md) specifies the unittest and NRM-009 child-process proof.
- Defines exact baseline/focused/sequence/full-suite/CI evidence commands and separates uncollected module-level functions from CI coverage.
- No test, child process, fixture or implementation was run/created; G1-A remains PENDING OWNER APPROVAL.
- Next: Batch 477 — D-01 G1 Stage-A test oracle independence and fixture minimality audit.


## Batch 477 — D-01 G1 Stage-A Oracle Independence and Fixture Minimality

- [482 — D-01 G1 Stage-A Test Oracle Independence and Fixture Minimality Audit](482-d01-g1-stage-a-test-oracle-independence-and-fixture-minimality-audit-batch477.md) defines a minimal three-step graph/math/text fixture and separate literal expected outputs.
- Adds a versioned 736-byte Python-JSON fixture digest, NRM transformation map, validator-return subcases and oracle independence requirements.
- Keeps axis fixtures separate; no fixture file, source/test edit or test execution.
- Next: Batch 478 — D-01 G1 Stage-A test fixture mutation isolation and property-boundary review.


## Batch 478 — D-01 G1 Stage-A Fixture Isolation and Property Boundaries

- [483 — D-01 G1 Stage-A Test Fixture Mutation Isolation and Property-Boundary Review](483-d01-g1-stage-a-fixture-mutation-isolation-and-property-boundary-review-batch478.md) defines fixture isolation and deterministic authorization/expression/validator matrices.
- Adds graph-count boundary cases and explicitly avoids new property-testing dependencies.
- No fixtures, tests or implementation created; no tests were run.
- Next: Batch 479 — D-01 G1 Stage-A normalizer change pseudocode, review diff boundary and rollback safety.


## Batch 479 — D-01 G1 Stage-A Normalizer Pseudocode and Rollback Safety

- [484 — D-01 G1 Stage-A Normalizer Change Pseudocode, Review Diff Boundary and Rollback Safety](484-d01-g1-stage-a-normalizer-change-pseudocode-review-boundary-and-rollback-safety-batch479.md) defines the minimal function-level change and review gates.
- Preserves current output expression/axis/sequence semantics and the public default-deny call path.
- Defines fail-closed rollback; reverting to the original missing-cleaner fail-open behavior is prohibited.
- No source patch or test execution; G1-A remains PENDING OWNER APPROVAL.
- Next: Batch 480 — D-01 G1 Stage-A review-ready requirement-to-diff traceability and final owner decision brief.


## Batch 480 — D-01 G1-A Review-Ready Traceability and Owner Decision Brief

- [485 — D-01 G1 Stage-A Review-Ready Requirement-to-Diff Traceability and Final Owner Decision Brief](485-d01-g1-stage-a-review-ready-traceability-and-owner-decision-brief-batch480.md) consolidates the G1-A two-file scope and NRM-001–010.
- Confirms G1-A alone does not block public graph execution; G1-B is required before a complete public safety release.
- Defines exact approval boundaries and stage evidence/no-go conditions.
- No source/test edits, test execution or implementation branch; G1-A remains PENDING OWNER APPROVAL.
- Next: Batch 481 — D-01 G1-A owner decision record semantics, approval expiry and reconfirmation checklist.


## Batch 481 — D-01 G1-A Approval Record and Reconfirmation

- [486 — D-01 G1-A Owner Decision Record Semantics, Approval Expiry and Reconfirmation Checklist](486-d01-g1a-owner-decision-record-semantics-expiry-and-reconfirmation-batch481.md) defines exact stage-scoped approval, event-based staleness, revocation and reconfirmation.
- Confirms no "allow/next/research" wording can substitute for a G1-A approval and that approval cannot authorize G1-B/C or merge/deploy.
- No approval request, branch, source/test edit or test execution.
- Next: Batch 482 — D-01 G1-A owner approval preflight simulation and stale-baseline decision table.


## Batch 482 — D-01 G1-A Approval Preflight Simulation

- [487 — D-01 G1-A Owner Approval Preflight Simulation and Stale-Baseline Decision Table](487-d01-g1a-owner-approval-preflight-simulation-and-stale-baseline-decision-table-batch482.md) defines AP-01–20 approval and source-drift scenarios.
- Separates explicit G1-A approval from general research-continuation messages and simulates stage sequencing.
- No approval request, branch, source/test edit or test execution.
- Next: Batch 483 — D-01 G1-A final source-baseline revalidation and approval-package drift audit.


## Batch 483 — D-01 G1-A Source-Baseline Revalidation

- [488 — D-01 G1-A Final Source-Baseline Revalidation and Approval-Package Drift Audit](488-d01-g1a-final-source-baseline-revalidation-and-approval-package-drift-audit-batch483.md) re-fetches the main ref and all G1-A source/test/workflow/dependency blobs.
- Confirms the pinned baseline and call-site inventory remain unchanged; the package is still pending owner approval.
- No branch, source/test edit or test execution.
- Next: Batch 484 — D-01 G1-A approval-package cross-document consistency and final no-go audit.


## Batch 484 — D-01 G1-A Cross-Document Consistency and Final No-Go Audit

- [489 — D-01 G1-A Approval-Package Cross-Document Consistency and Final No-Go Audit](489-d01-g1a-approval-package-cross-document-consistency-and-final-no-go-audit-batch484.md) reconciles all G1-A requirements, tests, invariants, source scope and approval rules.
- Resolves the Document 486/487 approval-reference wording and confirms the two-file allowlist with no hidden scope expansion.
- No approval, implementation branch, source/test edit or test execution; G1-A remains PENDING OWNER APPROVAL.
- Next: Batch 485 — D-01 G1-A approval-package final integrity check and implementation handoff readiness.


## Batch 485 — D-01 G1-A Approval-Package Final Integrity

- [490 — D-01 G1-A Approval-Package Final Integrity Check and Implementation Handoff Readiness](490-d01-g1a-approval-package-final-integrity-and-handoff-readiness-batch485.md) rechecks current main/source/test/workflow IDs and cross-document consistency.
- Confirms the package is ready for owner decision and branch preflight only after explicit G1-A approval.
- No branch, source/test edit or test execution; G1-A remains PENDING OWNER APPROVAL.
- Next: Batch 486 — D-01 G1-A post-approval branch preflight receipt and source-diff review protocol.


## Batch 486 — D-01 G1-A Post-Approval Branch Preflight

- [491 — D-01 G1-A Post-Approval Branch Preflight Receipt and Source-Diff Review Protocol](491-d01-g1a-post-approval-branch-preflight-receipt-and-source-diff-review-protocol-batch486.md) defines the fresh branch/base, clean-tree, ancestry and blob checks.
- Adds PowerShell preflight commands and a receipt schema; separates branch creation, baseline test execution and source editing.
- No branch, test execution or source/test change; G1-A remains PENDING OWNER APPROVAL.
- Next: Batch 487 — D-01 G1-A source-diff review rubric and patch-impact evidence map.


## Batch 487 — D-01 G1-A Source-Diff Review Rubric

- [492 — D-01 G1-A Source-Diff Review Rubric and Patch-Impact Evidence Map](492-d01-g1a-source-diff-review-rubric-and-patch-impact-evidence-map-batch487.md) defines permitted/forbidden hunks and requirement-to-hunk-to-test traceability.
- Adds semantic diff review questions, mechanical checks and explicit rejection outcomes.
- No patch or test execution; G1-A remains PENDING OWNER APPROVAL.
- Next: Batch 488 — D-01 G1-A Stage-A test failure triage and baseline-delta classification protocol.


## Batch 488 — D-01 G1-A Failure Triage and Baseline Delta

- [493 — D-01 G1-A Stage-A Test Failure Triage and Baseline-Delta Classification Protocol](493-d01-g1a-test-failure-triage-and-baseline-delta-classification-protocol-batch488.md) defines failure categories, signatures and baseline comparisons.
- Prohibits retry-until-green and separates G1 test failures from unrelated CI job failures.
- No tests or failure receipts were run/created; G1-A remains PENDING OWNER APPROVAL.
- Next: Batch 489 — D-01 G1-A failure evidence redaction, log retention and privacy-safe review.


## Batch 489 — D-01 G1-A Privacy-Safe Evidence Review

- [494 — D-01 G1-A Failure Evidence Redaction, Log Retention and Privacy-Safe Review](494-d01-g1a-failure-evidence-redaction-log-retention-and-privacy-safe-review-batch489.md) defines safe log fields, redaction-before-hashing and child-process output controls.
- Avoids assuming an artifact retention period; access and retention require a confirmed repository policy.
- No logs, artifacts, tests or source changes; G1-A remains PENDING OWNER APPROVAL.
- Next: Batch 490 — D-01 G1-A Stage-A evidence retention, artifact access and review handoff decision matrix.


## Batch 490 — D-01 G1-A Evidence Retention and Reviewer Handoff

- [495 — D-01 G1-A Stage-A Evidence Retention, Artifact Access and Review Handoff Decision Matrix](495-d01-g1a-evidence-retention-artifact-access-and-review-handoff-matrix-batch490.md) defines evidence access, storage, retention and deletion boundaries.
- Separates public-safe metadata from restricted diagnostics and avoids assuming GitHub log retention or visibility.
- No artifact upload, test run, source/test or storage changes; G1-A remains PENDING OWNER APPROVAL.
- Next: Batch 491 — D-01 G1-A Stage-A evidence index and review handoff checklist.


## Batch 491 — D-01 G1-A Evidence Index and Review Handoff

- [496 — D-01 G1-A Stage-A Evidence Index and Review Handoff Checklist](496-d01-g1a-stage-a-evidence-index-and-review-handoff-checklist-batch491.md) defines the consolidated receipt index and reviewer handoff order.
- Defines missing, stale, expired, inaccessible and compromised artifact outcomes.
- No real receipt, artifact, branch, test run or source change; G1-A remains PENDING OWNER APPROVAL.
- Next: Batch 492 — D-01 G1-A review handoff dry-run and evidence completeness simulation.


## Batch 492 — D-01 G1-A Evidence Handoff Simulation

- [497 — D-01 G1-A Review Handoff Dry-Run and Evidence Completeness Simulation](497-d01-g1a-review-handoff-dry-run-and-evidence-completeness-simulation-batch492.md) defines 20 synthetic evidence-index scenarios.
- Missing/stale/corrupt evidence, missing NRM cases, CI disagreement and invalid approval all block stage acceptance.
- Synthetic examples are explicitly NOT RUN and cannot be represented as real test results.
- No real receipt, artifact, branch, test or CI run; G1-A remains PENDING OWNER APPROVAL.
- Next: Batch 493 — D-01 G1-A owner-facing approval summary and implementation stop/go gate.


## Batch 493 — D-01 G1-A Owner Decision Summary and Stop/Go Gate

- [498 — D-01 G1-A Owner-Facing Approval Summary and Implementation Stop/Go Gate](498-d01-g1a-owner-facing-approval-summary-and-implementation-stop-go-gate-batch493.md) consolidates the exact G1-A approval scope and test/evidence gates.
- Reiterates G1-A alone does not block public route execution; G1-B is required before a complete public safety release.
- Current status remains PENDING OWNER APPROVAL; no source/test edits or test execution.
- Next: Batch 494 — D-01 G1-A final owner-decision baseline refresh and documentation freeze protocol.


## Batch 494 — D-01 G1-A Final Baseline Refresh and Documentation Freeze

- [499 — D-01 G1-A Final Owner-Decision Baseline Refresh and Documentation Freeze Protocol](499-d01-g1a-final-owner-decision-baseline-refresh-and-documentation-freeze-batch494.md) revalidates current main/source/test/workflow blobs and freezes the G1-A package.
- Defines versioned corrections and reconfirmation without silently expanding approved scope.
- Package is ready for owner decision; approval, branch, test execution and source edits remain unauthorized.
- Next: Batch 495 — D-01 G1-A post-freeze scope-drift watch and main-branch revalidation protocol.


## Batch 495 — D-01 G1-A Post-Freeze Drift Watch

- [500 — D-01 G1-A Post-Freeze Scope-Drift Watch and Main-Branch Revalidation Protocol](500-d01-g1a-post-freeze-scope-drift-watch-and-main-revalidation-protocol-batch495.md) defines read-only revalidation triggers and drift classes.
- Keeps the frozen approval package stable and requires versioned addenda for scope corrections.
- No scheduled automation, branch, test execution or source edits; G1-A remains PENDING OWNER APPROVAL.
- Next: Batch 496 — D-01 G1-A final review scope and approval receipt field-level validation.


## Batch 496 — D-01 G1-A Approval Receipt Field Validation

- [501 — D-01 G1-A Final Review Scope and Approval Receipt Field-Level Validation](501-d01-g1a-final-review-scope-and-approval-receipt-field-validation-batch496.md) defines exact required approval fields and G1-A scope constraints.
- Adds APR001–APR020 rejection codes and cross-receipt linkage/expiry rules.
- No approval receipt, validator, fixture or implementation; G1-A remains PENDING OWNER APPROVAL.
- Next: Batch 497 — D-01 G1-A approval receipt adversarial mutation and scope-escalation test catalogue.


## Batch 497 — D-01 G1-A Approval Receipt Adversarial Mutations

- [502 — D-01 G1-A Approval Receipt Adversarial Mutation and Scope-Escalation Test Catalogue](502-d01-g1a-approval-receipt-adversarial-mutation-and-scope-escalation-catalogue-batch497.md) defines AM-001–035 and ST-01–10.
- Covers stage/file/action/baseline escalation, revocation and downstream receipt linkage.
- No approval receipt, validator, fixture or implementation; G1-A remains PENDING OWNER APPROVAL.
- Next: Batch 498 — D-01 G1-A approval receipt state-machine and revocation race-condition review.


## Batch 498 — D-01 G1-A Approval Lifecycle and Revocation Race Review

- [503 — D-01 G1-A Approval Receipt State-Machine and Revocation Race-Condition Review](503-d01-g1a-approval-receipt-state-machine-and-revocation-race-review-batch498.md) defines approval states, revocation precedence and 18 race scenarios.
- Requires process interruption and downstream receipt invalidation when approval becomes stale/revoked/expired.
- No state service, branch, source/test edit or test execution; G1-A remains PENDING OWNER APPROVAL.
- Next: Batch 499 — D-01 G1-A revocation/expiry adversarial event catalogue and transition invariants.


## Batch 499 — D-01 G1-A Revocation/Expiry Adversarial Events

- [504 — D-01 G1-A Revocation/Expiry Adversarial Event Catalogue and Transition Invariants](504-d01-g1a-revocation-expiry-adversarial-event-catalogue-and-transition-invariants-batch499.md) defines AI-01–15 and EV-01–18.
- Requires fail-closed state precedence, no approval resurrection, and invalidation of late results after revocation/staleness/expiry.
- No approval service, validator, branch or test execution; G1-A remains PENDING OWNER APPROVAL.
- Next: Batch 500 — D-01 G1-A approval/revocation model-checking coverage and invariant proof matrix.


## Batch 500 — D-01 G1-A Approval/Revocation Model-Checking Matrix

- [505 — D-01 G1-A Approval/Revocation Model-Checking Coverage and Invariant Proof Matrix](505-d01-g1a-approval-revocation-model-checking-coverage-invariant-proof-matrix-batch500.md) defines the finite authorization/operational state model.
- Maps all 15 AI invariants and 18 adversarial event sequences to exhaustive reachability, forbidden-state, event-order and coverage checks.
- No model checker or implementation was run; G1-A remains PENDING OWNER APPROVAL.
- Next: Batch 501 — D-01 G1-A model-checking test oracle, counterexample minimization and state-space bound.


## Batch 501 — D-01 G1-A Model-Checking Oracle and State-Space Bound

- [506 — D-01 G1-A Model-Checking Test Oracle, Counterexample Minimization and State-Space Bound](506-d01-g1a-model-checking-oracle-counterexample-and-state-space-bound-batch501.md) defines the pure oracle, canonical state key and deterministic BFS exploration contract.
- Derives explicit finite bounds: 1,088,640 abstract state keys and 21,772,800 coarse state/event evaluations; no model has been executed.
- Defines shortest reproducible counterexamples and independent transition-table review.
- G1-A remains PENDING OWNER APPROVAL; no implementation, branch or test execution.
- Next: Batch 502 — D-01 G1-A persistence/concurrency semantics for approval events and atomic action gates.


## Batch 502 — D-01 G1-A Persistence and Atomic Action Gates

- [507 — D-01 G1-A Persistence and Concurrency Semantics for Approval Events and Atomic Action Gates](507-d01-g1a-persistence-concurrency-atomic-action-gates-batch502.md) defines event-ledger, approval projection, action-outbox and receipt persistence contracts.
- Covers transaction/CAS boundaries, fencing epochs, worker leases, 20 concurrency races and remote UNKNOWN/HISTORICAL_ONLY outcomes.
- No persistence implementation, migration, worker, tests or approval created; G1-A remains PENDING OWNER APPROVAL.
- Next: Batch 503 — D-01 G1-A crash-recovery, remote-outcome reconciliation and cancellation semantics.


## Batch 503 — D-01 G1-A Crash Recovery and Remote Reconciliation

- [508 — D-01 G1-A Crash-Recovery, Remote-Outcome Reconciliation and Cancellation Semantics](508-d01-g1a-crash-recovery-remote-reconciliation-cancellation-batch503.md) defines the remote-operation recovery lifecycle.
- Separates local admission from remote dispatch/acceptance/completion and prevents blind retry after ambiguous outcomes.
- Covers branch, commit and test reconciliation plus 20 crash/race traces.
- No worker or external operation was executed; G1-A remains PENDING OWNER APPROVAL.
- Next: Batch 504 — D-01 G1-A recovery runbook, manual reconciliation authority and evidence closure protocol.


## Batch 504 — D-01 G1-A Recovery Runbook and Evidence Closure

- [509 — D-01 G1-A Recovery Runbook, Manual Reconciliation Authority and Evidence Closure Protocol](509-d01-g1a-recovery-runbook-manual-reconciliation-evidence-closure-batch504.md) defines RCV-01–RCV-15 operational recovery paths.
- Separates read-only diagnosis, recovery recommendations, owner decisions and separately authorized side effects.
- Adds incident-specific procedures, escalation rules, manual authority limits and closure requirements.
- No recovery operation or implementation occurred; G1-A remains PENDING OWNER APPROVAL.
- Next: Batch 505 — D-01 G1-A evidence package integrity, retention, redaction and audit-chain verification.


## Batch 505 — D-01 G1-A Evidence Integrity and Audit Chain

- [510 — D-01 G1-A Evidence Package Integrity, Retention, Redaction and Audit-Chain Verification](510-d01-g1a-evidence-integrity-retention-redaction-audit-chain-batch505.md) defines immutable evidence manifests and artifact integrity.
- Specifies canonical digests, append-only chain verification, optional external Merkle anchoring, redaction, retention/legal hold and least-privilege access.
- Explicitly avoids "tamper-proof" claims; no artifact store or policy was implemented.
- G1-A remains PENDING OWNER APPROVAL.
- Next: Batch 506 — D-01 G1-A evidence schema, canonical manifest and verification report contract.


## Batch 506 — D-01 G1-A Evidence Schema and Verification Contract

- [511 — D-01 G1-A Evidence Schema, Canonical Manifest and Verification Report Contract](511-d01-g1a-evidence-schema-canonical-manifest-verification-contract-batch506.md) defines ten logical schema families.
- Separates required/optional/nullable/unknown states and defines canonical manifest, provenance, report status and deterministic failure precedence.
- No schema or validator was implemented; G1-A remains PENDING OWNER APPROVAL.
- Next: Batch 507 — D-01 G1-A evidence verification test matrix, negative cases and independent reviewer protocol.


## Batch 507 — D-01 G1-A Evidence Verification Matrix

- [512 — D-01 G1-A Evidence Verification Test Matrix, Negative Cases and Independent Reviewer Protocol](512-d01-g1a-evidence-verification-test-matrix-negative-cases-independent-review-batch507.md) defines EVR001–EVR045, NEG01–NEG36 and CI-01–CI-14.
- Establishes independent reviewer roles and requires incomplete/unknown evidence to remain non-PASS.
- No validator, schema, fixtures or tests created; G1-A remains PENDING OWNER APPROVAL.
- Next: Batch 508 — D-01 G1-A evidence verification architecture, trust boundaries and validator threat model.


## Batch 508 — D-01 G1-A Evidence Verifier Threat Model

- [513 — D-01 G1-A Evidence Verification Architecture, Trust Boundaries and Validator Threat Model](513-d01-g1a-evidence-verifier-trust-boundaries-threat-model-batch508.md) defines TB01–TB08 and THR01–THR30.
- Establishes a read-only, isolated verifier pipeline and controls for hostile artifacts, resource exhaustion, SSRF, secret leakage and policy downgrade.
- Separates integrity, authenticity, provenance, authorization, truth and completeness claims.
- No verifier or sandbox implemented; G1-A remains PENDING OWNER APPROVAL.
- Next: Batch 509 — D-01 G1-A verifier isolation, resource-budget measurement plan and hostile-artifact corpus design.


## Batch 509 — D-01 G1-A Verifier Isolation and Resource Budget

- [514 — D-01 G1-A Verifier Isolation, Resource-Budget Measurement Plan and Hostile-Artifact Corpus Design](514-d01-g1a-verifier-isolation-resource-budget-hostile-corpus-batch509.md) defines the isolated verifier profile and hostile artifact coverage.
- Requires measured package/resource baselines before approving numeric limits; specifies network-deny proof and fail-closed timeout/OOM behavior.
- No sandbox, corpus, benchmark or validator created; G1-A remains PENDING OWNER APPROVAL.
- Next: Batch 510 — D-01 G1-A evidence acquisition adapter and read-only provider snapshot contract.


## Batch 510 — D-01 G1-A Read-Only Evidence Acquisition

- [515 — D-01 G1-A Evidence Acquisition Adapter and Read-Only Provider Snapshot Contract](515-d01-g1a-evidence-acquisition-read-only-provider-snapshot-contract-batch510.md) defines the acquisition/verifier separation.
- Specifies immutable repository snapshots, exact workflow evidence, pagination completeness, ETag caching and rate-limit behavior.
- No adapter, token or provider request created; G1-A remains PENDING OWNER APPROVAL.
- Next: Batch 511 — D-01 G1-A provider evidence snapshot adversarial tests and cross-source consistency rules.


## Batch 511 — D-01 G1-A Provider Snapshot Consistency

- [516 — D-01 G1-A Provider Evidence Snapshot Adversarial Tests and Cross-Source Consistency Rules](516-d01-g1a-provider-snapshot-adversarial-tests-cross-source-consistency-batch511.md) defines XS-01–XS-25 and XS-A01–XS-A30.
- Adds source-of-truth hierarchy, cross-source linkage checks, snapshot restart rules and XSC001–XSC018 findings.
- No provider request or test was executed; G1-A remains PENDING OWNER APPROVAL.
- Next: Batch 512 — D-01 G1-A evidence acquisition request schema, endpoint allowlist and permission proof.


## Batch 512 — D-01 G1-A Acquisition Request and Permission Proof

- [517 — D-01 G1-A Evidence Acquisition Request Schema, Endpoint Allowlist and Permission Proof](517-d01-g1a-acquisition-request-endpoint-allowlist-permission-proof-batch512.md) defines request fields, resource classes and GET-only endpoint families.
- Requires effective read-only credential permission evidence in addition to application-level endpoint allowlisting.
- No token inspection, permission change, adapter or provider request; G1-A remains PENDING OWNER APPROVAL.
- Next: Batch 513 — D-01 G1-A acquisition adapter error taxonomy, retry budget and snapshot completeness proof.


## Batch 513 — D-01 G1-A Acquisition Error and Completeness

- [518 — D-01 G1-A Acquisition Adapter Error Taxonomy, Retry Budget and Snapshot Completeness Proof](518-d01-g1a-acquisition-error-taxonomy-retry-completeness-batch513.md) defines provider error classes and bounded retry rules.
- Specifies resource-specific completeness proofs and prevents partial/truncated provider responses from being marked COMPLETE.
- No adapter, provider request or test was run; G1-A remains PENDING OWNER APPROVAL.
- Next: Batch 514 — D-01 G1-A acquisition snapshot reproducibility, cache integrity and revalidation protocol.


## Batch 514 — D-01 G1-A Acquisition Cache Integrity

- [519 — D-01 G1-A Acquisition Snapshot Reproducibility, Cache Integrity and Revalidation Protocol](519-d01-g1a-acquisition-snapshot-cache-integrity-revalidation-batch514.md) defines content-addressed cache identity and revalidation.
- Separates immutable Git objects from mutable refs/CI status and specifies ETag/304 verification, credential-scope binding and clean reacquisition.
- No cache or adapter implemented; G1-A remains PENDING OWNER APPROVAL.
- Next: Batch 515 — D-01 G1-A acquisition snapshot manifest, provenance graph and evidence-to-approval binding.


## Batch 515 — D-01 G1-A Provenance Graph and Approval Binding

- [520 — D-01 G1-A Acquisition Snapshot Manifest, Provenance Graph and Evidence-to-Approval Binding](520-d01-g1a-acquisition-manifest-provenance-graph-approval-binding-batch515.md) defines source, CI, approval/action and review provenance paths.
- Adds PG-01–PG-15 graph invariants, orphan detection and package supersession rules.
- No manifest, graph or test created; G1-A remains PENDING OWNER APPROVAL.
- Next: Batch 516 — D-01 G1-A evidence graph adversarial mutations, orphan detection and cross-package isolation tests.


## Batch 516 — D-01 G1-A Evidence Graph Adversarial Isolation

- [521 — D-01 G1-A Evidence Graph Adversarial Mutations, Orphan Detection and Cross-Package Isolation Tests](521-d01-g1a-evidence-graph-adversarial-orphan-cross-package-isolation-batch516.md) defines GAT01–GAT40 and ORP01–ORP12.
- Requires cross-package/cross-approval isolation and deterministic provenance graph identity; shared immutable blobs cannot transfer authorization.
- No graph implementation or tests created; G1-A remains PENDING OWNER APPROVAL.
- Next: Batch 517 — D-01 G1-A provenance graph verification report, coverage proof and release gate.


## Batch 517 — D-01 G1-A Provenance Graph Verification Report

- [522 — D-01 G1-A Provenance Graph Verification Report, Coverage Proof and Release Gate](522-d01-g1a-provenance-graph-verification-report-coverage-release-gate-batch517.md) defines strict node/edge/path reconciliation and GG01–GG15 gates.
- Requires every required path to pass; no percentage score can override missing evidence.
- Separates graph verification from owner approval; no verifier or tests created.
- Next: Batch 518 — D-01 G1-A end-to-end evidence package assembly, review handoff and approval readiness simulation.


## Batch 518 — D-01 G1-A Evidence Package Assembly and Approval Handoff

- [523 — D-01 G1-A End-to-End Evidence Package Assembly, Review Handoff and Approval Readiness Simulation](523-d01-g1a-end-to-end-package-review-handoff-readiness-simulation-batch518.md) defines the full assembly and review handoff.
- Distinguishes readiness from owner approval and defines SIM01–SIM15 abstract scenarios.
- No real package or approval created; G1-A remains PENDING OWNER APPROVAL.
- Next: Batch 519 — D-01 G1-A final approval package consistency audit, scope drift and preflight freeze protocol.


## Batch 519 — D-01 G1-A Final Package Consistency Audit

- [524 — D-01 G1-A Final Approval Package Consistency Audit, Scope Drift and Preflight Freeze Protocol](524-d01-g1a-final-package-consistency-scope-drift-preflight-freeze-batch519.md) audits Batches 500–518 and records C-01–C-15.
- Resolves cross-document design gaps and explicitly identifies the branch baseline race that cannot be made atomic with a local database transaction.
- Verdict: NOT READY FOR IMPLEMENTATION; no owner approval or implementation action.
- Next: Batch 520 — D-01 G1-A normative state-machine and evidence-integrity reconciliation addendum.


## Batch 520 — D-01 G1-A Normative State-Machine and Evidence-Integrity Addendum

- [525 — D-01 G1-A Normative State-Machine and Evidence-Integrity Reconciliation Addendum](525-d01-g1a-normative-state-machine-evidence-integrity-reconciliation-addendum-batch520.md) resolves C-01–C-15 from Batch 519.
- Defines monotonic authorization state order, bounded dedupe ledger, canonical event hash envelope and distinct lifecycle state domains.
- Explicitly documents the GitHub ref race and required stop rule; no implementation or approval.
- G1-A remains PENDING OWNER APPROVAL and NOT READY FOR IMPLEMENTATION.
- Next: Batch 521 — D-01 G1-A complete authorization transition table, event-deduplication model and counterexample catalogue.


## Batch 521 — D-01 G1-A Authorization Transition Table and Dedupe Model

- [526 — D-01 G1-A Complete Authorization Transition Table, Event-Deduplication Model and Counterexample Catalogue](526-d01-g1a-complete-authorization-transition-table-dedupe-counterexamples-batch521.md) defines complete authorization/delivery/operational transitions and CE01–CE16.
- Defines the bounded two-ID ledger (9 states) and composed upper bound (9,797,760 states); third ID is out-of-model/incomplete, never silently evicted.
- No model checker or tests executed; G1-A remains PENDING OWNER APPROVAL.
- Next: Batch 522 — D-01 G1-A transition model independent review, state-bound recalculation and formal verification readiness gate.


## Batch 522 — D-01 G1-A Transition Model Independent Review

- [527 — D-01 G1-A Transition Model Independent Review, State-Bound Recalculation and Formal Verification Readiness Gate](527-d01-g1a-transition-model-independent-review-state-bound-formal-readiness-batch522.md) independently recalculates the model bounds.
- Corrects the event taxonomy to exactly 20 input classes (5 authorization, 11 operational, 4 delivery/order); conflict/capacity are derived outcomes.
- No model checker or tests executed; G1-A remains PENDING OWNER APPROVAL and NOT READY FOR IMPLEMENTATION.
- Next: Batch 523 — D-01 G1-A transition oracle input schema, canonical state key and model explorer proof obligations.


## Batch 523 — D-01 G1-A Transition Oracle and Explorer Contract

- [528 — D-01 G1-A Transition Oracle Input Schema, Canonical State Key and Model Explorer Proof Obligations](528-d01-g1a-transition-oracle-schema-canonical-state-explorer-proof-obligations-batch523.md) defines the pure oracle and collision-safe canonical state key.
- Separates event-kind count from parameterized inputs and defines compositional verification; no model checker has run.
- G1-A remains PENDING OWNER APPROVAL and NOT READY FOR IMPLEMENTATION.
- Next: Batch 524 — D-01 G1-A compositional model proof obligations, event-partition completeness and state-space reduction review.


## Batch 524 — D-01 G1-A Compositional Model Proof and State Reduction

- [529 — D-01 G1-A Compositional Model Proof Obligations, Event-Partition Completeness and State-Space Reduction Review](529-d01-g1a-compositional-model-proof-event-partition-state-reduction-batch524.md) defines component contracts, glue invariants and event-partition proof requirements.
- Prohibits unsafe state reduction and requires a combined model when compositional proof is incomplete.
- No model checker or implementation run; G1-A remains PENDING OWNER APPROVAL.
- Next: Batch 525 — D-01 G1-A provider baseline conditionality, branch-creation race and external action safety decision.


## Batch 525 — D-01 G1-A Provider Conditionality and Branch Race

- [530 — D-01 G1-A Provider Baseline Conditionality, Branch-Creation Race and External Action Safety Decision](530-d01-g1a-provider-baseline-conditionality-branch-race-safety-decision-batch525.md) verifies the documented GitHub ref API contract.
- Strict atomic create-only-if-main-still-equals-SHA is NOT PROVEN; defines strict-block and bounded-race policies with explicit stop rules.
- No branch/API request or permission change performed; G1-A remains PENDING OWNER APPROVAL.
- Next: Batch 526 — D-01 G1-A branch-creation decision record, residual-race acceptance template and alternative workflow evaluation.


## Batch 526 — D-01 G1-A Branch-Creation Decision and Alternatives

- [531 — D-01 G1-A Branch-Creation Decision Record, Residual-Race Acceptance Template and Alternative Workflow Evaluation](531-d01-g1a-branch-creation-decision-residual-race-acceptance-alternatives-batch526.md) evaluates seven branch-creation alternatives.
- Defines explicit owner risk-acceptance wording and a strict no-branch fallback; no policy is selected by this document.
- No owner decision or branch operation performed; G1-A remains PENDING OWNER APPROVAL.
- Next: Batch 527 — D-01 G1-A full approval/execution threat model and abuse-case review.


## Batch 527 — D-01 G1-A Approval/Execution Threat Model

- [532 — D-01 G1-A Full Approval/Execution Threat Model and Abuse-Case Review](532-d01-g1a-full-approval-execution-threat-model-abuse-cases-batch527.md) defines AB01–AB40 and SEC001–SEC015.
- Assigns control ownership and records critical residual-risk blockers.
- No security test, token inspection or implementation performed; G1-A remains PENDING OWNER APPROVAL.
- Next: Batch 528 — D-01 G1-A security control verification matrix, evidence requirements and residual-risk acceptance gate.


## Batch 528 — D-01 G1-A Security Control Verification and Residual Risk

- [533 — D-01 G1-A Security Control Verification Matrix, Evidence Requirements and Residual-Risk Acceptance Gate](533-d01-g1a-security-control-verification-matrix-residual-risk-gate-batch528.md) maps threats to SCV01–SCV22.
- Defines non-waivable blockers and explicit residual-risk acceptance; no control is verified from documentation alone.
- No security test, token inspection or implementation performed; G1-A remains PENDING OWNER APPROVAL.
- Next: Batch 529 — D-01 G1-A implementation readiness dependency graph, critical path and evidence closure audit.


## Batch 529 — D-01 G1-A Readiness Dependencies and Evidence Closure

- [534 — D-01 G1-A Implementation Readiness Dependency Graph, Critical Path and Evidence Closure Audit](534-d01-g1a-implementation-readiness-dependency-critical-path-evidence-closure-batch529.md) defines G0–G15 dependencies and closure evidence.
- Confirms implementation blockers: owner identity, branch policy, credential permissions, actual DB/runtime configuration, verifier isolation, measured limits, formal verification and independent review.
- Verdict remains NOT READY FOR IMPLEMENTATION; no runtime action performed.
- Next: Batch 530 — D-01 G1-A actual repository/provider/database configuration evidence inventory plan.


## Batch 530 — D-01 Actual Provider/Repository/Database Evidence Inventory

- [535 — D-01 G1-A Actual Repository, Provider and Database Configuration Evidence Inventory Plan](535-d01-g1a-actual-repository-provider-database-configuration-evidence-inventory-plan-batch530.md) records observed repository/workflow facts and distinguishes them from unverified live Render/Supabase configuration.
- Defines evidence classes E0–E6, INV-01–INV-14, redaction, cross-provider linkage, read-only collection boundaries and critical findings.
- No secrets, Render workspace, Supabase project, production DB, workflow dispatch or provider mutation.
- Next: Batch 531 — D-01 G1-A evidence acquisition decision matrix and minimal-privilege read-only collection protocol.


## Batch 531 — D-01 Evidence Acquisition and Minimal Privilege

- [536 — D-01 G1-A Evidence Acquisition Decision Matrix and Minimal-Privilege Read-Only Collection Protocol](536-d01-g1a-evidence-acquisition-decision-matrix-minimal-privilege-protocol-batch531.md) defines separate scoped GitHub/Render/Supabase collection identities and an ordered INV-01–INV-15 runbook.
- Rejects broad Render secret-value read and Supabase read-only roles that bypass RLS/read all tables; separates source-reader, policy/CI-reader and metadata-only database access.
- Defines pagination, baseline drift, redaction, canonical package/signature boundaries and AR0–AR9 readiness gates.
- No credential, provider, database, workflow or repository mutation.
- Next: Batch 532 — D-01 G1-A provider evidence schema, canonical manifest and integrity verification protocol.


## Batch 532 — D-01 Evidence Schema and Integrity Protocol

- [537 — D-01 G1-A Provider Evidence Schema, Canonical Manifest and Integrity Verification Protocol](537-d01-g1a-provider-evidence-schema-canonical-manifest-integrity-protocol-batch532.md) defines provider-specific JSON Schema contracts and evidence-class semantics.
- Specifies JCS canonicalization, separate digest boundaries, DSSE exact-byte signatures, trust/authorization separation, redaction, provenance, semantic checks and EVD001–EVD020.
- No schema implementation, verifier, key creation, provider access or mutation.
- Next: Batch 533 — D-01 G1-A evidence claim registry, evidence-class entailment and contradiction resolution rules.


## Batch 533 — D-01 Evidence Claim Registry and Contradiction Rules

- [538 — D-01 G1-A Evidence Claim Registry, Evidence-Class Entailment and Contradiction Resolution Rules](538-d01-g1a-evidence-claim-registry-entailment-contradiction-rules-batch533.md) defines finite claims across GitHub, Render, Supabase, CI, linkage and evidence integrity.
- Defines minimum evidence classes, PI-001–PI-018 prohibited inferences, C0–C8 contradiction handling, claim-specific freshness and G0–G15 claim dependencies.
- No registry/verifier implementation or provider action.
- Next: Batch 534 — D-01 G1-A evidence freshness, snapshot coherence and cross-provider temporal consistency protocol.


## Batch 534 — D-01 Cross-Provider Temporal Consistency

- [539 — D-01 G1-A Evidence Freshness, Snapshot Coherence and Cross-Provider Temporal Consistency Protocol](539-d01-g1a-evidence-freshness-snapshot-coherence-cross-provider-temporal-consistency-batch534.md) defines provider snapshot windows, event/observation/ingestion times, clock uncertainty and strict ordering.
- Specifies before/after provider anchors, rolling deployment/migration overlap, pagination drift, stale dependency propagation and TMP001–TMP014.
- No provider access or implementation.
- Next: Batch 535 — D-01 G1-A cross-provider snapshot state machine, reconciliation and recovery matrix.


## Batch 535 — D-01 Cross-Provider Acquisition State Machine

- [540 — D-01 G1-A Cross-Provider Snapshot State Machine, Reconciliation and Recovery Matrix](540-d01-g1a-cross-provider-snapshot-state-machine-reconciliation-recovery-batch535.md) defines acquisition lifecycle, partial/drift/conflict/unknown/abort handling and safe retries.
- Specifies status/method retry matrix, Retry-After, exponential backoff with jitter, bounded retry budgets, circuit breaker, package supersession and recovery boundaries.
- No provider requests or mutations.
- Next: Batch 536 — D-01 G1-A acquisition resource budget, provider rate-limit envelope and safe concurrency plan.


## Batch 536 — D-01 Acquisition Resource and Rate-Limit Budget

- [541 — D-01 G1-A Acquisition Resource Budget, Provider Rate-Limit Envelope and Safe Concurrency Plan](541-d01-g1a-acquisition-resource-budget-provider-rate-limit-safe-concurrency-batch536.md) compares GitHub, Render and Supabase Management API limits and separates them from direct database constraints.
- Defines serial/one-in-flight collection, provider/global request budgets, response/pagination/package/runtime limits, header-driven cooldown and BUD001–BUD012.
- No provider request, benchmark, database query or implementation.
- Next: Batch 537 — D-01 G1-A evidence collection coverage matrix, completeness proof and independent audit sampling plan.


## Batch 537 — D-01 Evidence Coverage and Completeness Proof

- [542 — D-01 G1-A Evidence Collection Coverage Matrix, Completeness Proof and Independent Audit Sampling Plan](542-d01-g1a-evidence-coverage-completeness-proof-independent-audit-sampling-batch537.md) maps INV-01–INV-15 to expected universes and completeness proofs.
- Defines migration/catalog/RLS completeness, full-census security evidence, deterministic low-risk sampling, finding closure and G0–G15 gate evidence.
- Adds COV001–COV020; no provider collection, audit, database query or implementation.
- Next: Batch 538 — D-01 G1-A owner approval record, independent reviewer attestation and authority-boundary protocol.


## Batch 538 — D-01 Owner Approval and Authority Boundary

- [543 — D-01 G1-A Owner Approval Record, Independent Reviewer Attestation and Authority-Boundary Protocol](543-d01-g1a-owner-approval-reviewer-attestation-authority-boundary-batch538.md) defines provider-specific authority, S0–S9 approval scopes, AP0–AP12 lifecycle and exact digest-bound approval.
- Separates documentation continuation from G12 production/action approval; adds revocation, expiry, multi-owner conflict and AUTH001–AUTH020.
- No approval requested/recorded and no provider action.
- Next: Batch 539 — D-01 G1-A action-scope risk classification, approval granularity and preflight decision matrix.


## Batch 539 — D-01 Action Risk and Preflight Matrix

- [544 — D-01 G1-A Action-Scope Risk Classification, Approval Granularity and Preflight Decision Matrix](544-d01-g1a-action-scope-risk-approval-granularity-preflight-matrix-batch539.md) defines R0–R6, action-specific approval granularity and exact action envelopes.
- Defines fail-closed preflight states, deny/hold/unknown/abort conditions, two-person review and PRE001–PRE020.
- READY does not execute; no approval or action was requested/performed.
- Next: Batch 540 — D-01 G1-A action execution isolation, credential separation and non-repudiable operation receipt design.


## Batch 540 — D-01 Isolated Executor and Operation Receipts

- [545 — D-01 G1-A Action Execution Isolation, Credential Separation and Non-Repudiable Operation Receipt Design](545-d01-g1a-action-execution-isolation-credential-separation-operation-receipts-batch540.md) separates collector, verifier and action executor trust planes.
- Defines scoped credential lifecycle, provider-specific GitHub/Render/Supabase credential boundaries, isolated execution, secret-safe logging, operation receipts, hash-chain checkpoints and emergency stop.
- No credential or executor created; no provider action.
- Next: Batch 541 — D-01 G1-A action failure taxonomy, partial-commit recovery and post-execution reconciliation protocol.


## Batch 541 — D-01 Action Failure and Partial-Commit Recovery

- [546 — D-01 G1-A Action Failure Taxonomy, Partial-Commit Recovery and Post-Execution Reconciliation Protocol](546-d01-g1a-action-failure-taxonomy-partial-commit-recovery-post-execution-reconciliation-batch541.md) defines provider-specific unknown/partial/committed recovery.
- Covers GitHub refs, Render deploy/rollback semantics, Supabase migration history/schema drift, compensation vs forward recovery and REC001–REC020.
- No provider action, database query, recovery or implementation.
- Next: Batch 542 — D-01 G1-A recovery test matrix, failure-injection scenarios and provider-specific acceptance evidence.


## Batch 542 — D-01 Recovery Test Matrix and Failure Injection

- [547 — D-01 G1-A Recovery Test Matrix, Failure-Injection Scenarios and Provider-Specific Acceptance Evidence](547-d01-g1a-recovery-test-matrix-failure-injection-provider-acceptance-batch542.md) defines L0–L3 test layers and shared/GitHub/Render/Supabase failure scenarios.
- Specifies GH01–GH10, RN01–RN12, SB01–SB14, destructive production exclusions, receipts and RFT001–RFT016.
- No tests, fixtures, provider operations or implementation.
- Next: Batch 543 — D-01 G1-A recovery verification oracle, independent state comparison and evidence acceptance protocol.


## Batch 543 — D-01 Recovery Verification Oracle

- [548 — D-01 G1-A Recovery Verification Oracle, Independent State Comparison and Evidence Acceptance Protocol](548-d01-g1a-recovery-verification-oracle-independent-state-comparison-acceptance-batch543.md) defines O0–O5 oracle independence and post-action evidence acceptance.
- Covers GitHub ref/commit/tree, Render live deployment/health/build identity limitations, Supabase schema reconstruction and migration history/security checks.
- Adds no-side-effect verification, receipt closure and ORA001–ORA014; no provider query or action.
- Next: Batch 544 — D-01 G1-A full readiness dependency graph, critical-path closure and owner decision package.


## Batch 544 — D-01 Full Readiness Dependency Graph and Owner Decision Package

- [549 — D-01 G1-A Full Readiness Dependency Graph, Critical-Path Closure and Owner Decision Package](549-d01-g1a-full-readiness-dependency-graph-critical-path-owner-decision-package-batch544.md) consolidates Batches 530–543 into provider workstreams, critical path and G0–G15 readiness.
- Separates documentation, read-only evidence acquisition, implementation and production action; includes an informational owner brief without requesting approval.
- No provider access, approval or implementation.
- Next: Batch 545 — D-01 G1-A architecture consistency audit, cross-document contradiction register and design-freeze criteria.


## Batch 545 — D-01 Cross-Document Consistency and Design Freeze

- [550 — D-01 G1-A Architecture Consistency Audit, Cross-Document Contradiction Register and Design-Freeze Criteria](550-d01-g1a-architecture-consistency-audit-cross-document-contradiction-design-freeze-batch545.md) audits documents 535–549 and identifies remaining DF-001–DF-012 decisions.
- Corrects Supabase migration-history checksum overclaims in five downstream documents and clarifies global/per-provider request budget precedence.
- Defines D-01 design-freeze and implementation-entry criteria; no provider access or implementation.
- Next: Batch 546 — D-01 G1-A open decision resolution research: GitHub branch protection, Render environment-group visibility and Supabase migration provenance.


## Batch 546 — D-01 Open Decision Resolution Research

- [551 — D-01 G1-A Open Decision Resolution Research: GitHub Branch Protection, Render Environment-Group Visibility and Supabase Migration Provenance](551-d01-g1a-open-decision-research-github-branch-protection-render-envgroup-supabase-provenance-batch546.md) resolves DF-001/002/004/006 by specification and identifies the remaining owner decisions DF-003/005.
- Distinguishes active branch rules from classic protection, records the ruleset bypass-actor visibility limit, defines safe Render env-group handling and signed migration execution provenance.
- No provider resource, credential, environment group or database accessed.
- Next: Batch 547 — D-01 G1-A evidence gap closure plan, owner-supplied export contracts and safe resource identity confirmation.


## Batch 547 — D-01 Evidence Gap Closure and Sanitized Export Contracts

- [552 — D-01 G1-A Evidence Gap Closure Plan, Owner-Supplied Export Contracts and Safe Resource Identity Confirmation](552-d01-g1a-evidence-gap-closure-owner-supplied-export-contracts-safe-resource-identity-batch547.md) defines exact owner-confirmed resource IDs and sanitized Render/Supabase export formats.
- Excludes secret values, credentials, raw connection strings and application/student rows; includes provenance, schema, redaction, digest and completeness validation.
- No export requested or received; no provider/database access.
- Next: Batch 548 — D-01 G1-A evidence export validation threat model, secret-scanning rules and data-minimization assurance.


## Batch 548 — D-01 Export Validation Threat Model

- [553 — D-01 G1-A Evidence Export Validation Threat Model, Secret-Scanning Rules and Data-Minimization Assurance](553-d01-g1a-evidence-export-validation-threat-model-secret-scanning-data-minimization-batch548.md) defines untrusted export intake, secret/PII/student-data scanning, file/parser safety and quarantine.
- Defines V0–V4 redaction assurance, safe re-scan/digest and EXP001–EXP020.
- No export received/scanned, no credential/provider access or implementation.
- Next: Batch 549 — D-01 G1-A evidence schema implementation readiness audit and validator test specification.


## Batch 549 — D-01 Evidence Validator Readiness and Test Specification

- [554 — D-01 G1-A Evidence Schema Implementation Readiness Audit and Validator Test Specification](554-d01-g1a-evidence-schema-validator-readiness-audit-test-specification-batch549.md) defines the staged validator pipeline and implementation maturity.
- Specifies strict parser/schema/JCS/SHA-256/DSSE/provenance/claim/temporal/coverage/redaction tests and independent oracles.
- Defines isolated canary tests and lists remaining implementation blockers; no schemas, tests, dependencies or code created.
- Next: Batch 550 — D-01 G1-A evidence validator implementation sequencing, dependency lockfile policy and zero-secret test harness design.


## Batch 550 — D-01 Validator Dependency and Zero-Secret Harness Plan

- [555 — D-01 G1-A Evidence Validator Implementation Sequencing, Dependency Lockfile Policy and Zero-Secret Test Harness Design](555-d01-g1a-evidence-validator-implementation-sequencing-dependency-lockfile-zero-secret-harness-batch550.md) inspects current dependencies and evaluates standards-library candidates without installing them.
- Defines standard-library-first parsing, JSON Schema/JCS/DSSE candidate evaluation, exact dedicated locks, SBOM/license gates, offline canary harness and staged I0–I11 sequence.
- No dependency, lockfile, schema, test or code created.
- Next: Batch 551 — D-01 G1-A dependency candidate compatibility matrix, transitive footprint and standards-conformance gate.


## Batch 551 — D-01 Dependency Compatibility and Conformance

- [556 — D-01 G1-A Dependency Candidate Compatibility Matrix, Transitive Footprint and Standards-Conformance Gate](556-d01-g1a-dependency-candidate-compatibility-transitive-footprint-standards-conformance-batch551.md) compares JSON Schema, JCS, DSSE/crypto candidates and their footprint/provenance.
- Recommends a standard-library-first verifier, jsonschema, jcs candidate, securesystemslib verify-only profile and separate signing broker; rejects unnecessary in-toto runtime for envelope-only use.
- Defines lock/SBOM/conformance gates; no packages installed.
- Next: Batch 552 — D-01 G1-A JSON Schema/Pydantic source-of-truth decision, contract generation and runtime validation architecture.


## Batch 552 — D-01 Schema Source-of-Truth Decision

- [557 — D-01 G1-A JSON Schema/Pydantic Source-of-Truth Decision, Contract Generation and Runtime Validation Architecture](557-d01-g1a-jsonschema-pydantic-source-of-truth-contract-generation-runtime-validation-batch552.md) chooses hand-authored JSON Schema Draft 2020-12 as the sole evidence contract.
- Keeps Pydantic in existing app/API models; defines strict parser, local-only refs, object closure, oneOf/const records and separate semantic validation.
- No schema, model, dependency, validator or test created.
- Next: Batch 553 — D-01 G1-A schema contract partitioning, shared definitions and provider-specific record union design.


## Batch 553 — D-01 Schema Partition and Provider Record Unions

- [558 — D-01 G1-A Schema Contract Partitioning, Shared Definitions and Provider-Specific Record Union Design](558-d01-g1a-schema-contract-partition-shared-definitions-provider-record-unions-batch553.md) separates provider EvidenceRecord observations from authority/review/action ControlArtifacts.
- Defines common/provider/linkage schema partitions, finite tagged unions, local-only references, extension policy and claim mapping.
- No schema files, models, dependencies, tests, exports or provider resources created/accessed.

## Batch 554 — D-01 Common EvidenceRecord and ControlArtifact Field Contract

- [559 — D-01 G1-A Common EvidenceRecord and ControlArtifact Field-Level Contract, Requiredness and Conditional Invariants](559-d01-g1a-common-evidencerecord-controlartifact-field-contract-requiredness-conditional-invariants-batch554.md) defines field-level requiredness, timestamp/status semantics, provenance, redaction and provider/resource matching.
- Specifies owner/reviewer/verifier/action/recovery/export artifact conditions and separates structural schema validation from cross-record semantic validation.
- Records unresolved enum, bounds, authority, signature, timestamp and owner-approval gates. No schemas, code, tests or dependencies created.
- Next: Batch 555 — D-01 G1-A provider-specific EvidenceRecord field contracts and export-to-schema mapping.


## Batch 555 — D-01 Provider Evidence Field Contracts

- [560 — D-01 G1-A Provider-Specific EvidenceRecord Field Contracts and Export-to-Schema Mapping](560-d01-g1a-provider-specific-evidencerecord-field-contracts-export-to-schema-mapping-batch555.md) maps GitHub, Render and Supabase provider surfaces to typed evidence fields and claim usage.
- Separates GitHub classic protection/rulesets/active rules/CI; Render direct service env keys from linked group keys; Supabase migration version/name history from source SQL digests and metadata-only catalog/security exports.
- Defines pagination, permission visibility, snapshot consistency, no-secret/no-row data minimization and provider-specific findings.
- No provider account accessed, export requested, schema/code/dependency/test created or changed.
- Next: Batch 556 — D-01 G1-A provider export intake, pagination receipt and snapshot-consistency protocol.


## Batch 556 — D-01 Provider Export Pagination and Snapshot Consistency

- [561 — D-01 G1-A Provider Export Intake, Pagination Receipt and Snapshot-Consistency Protocol](561-d01-g1a-provider-export-intake-pagination-receipts-snapshot-consistency-batch556.md) defines acquisition run isolation, endpoint-specific pagination receipts and cursor/link validation.
- Specifies bounded retries/rate limits, immutable Git source pins, Render service/group/deploy anchor rechecks, Supabase read-only query intervals and failure-atomic publication.
- Separates pagination completion from snapshot coherence and evidence completeness; no provider access or export occurred.
- Next: Batch 557 — D-01 G1-A provider snapshot identity, freshness, drift and contradiction adjudication.


## Batch 557 — D-01 Snapshot Identity, Freshness and Contradiction

- [562 — D-01 G1-A Provider Snapshot Identity, Freshness, Drift and Contradiction Adjudication](562-d01-g1a-provider-snapshot-identity-freshness-drift-contradiction-adjudication-batch557.md) defines typed anchors, claim-specific freshness and contradiction handling.
- Separates immutable Git object identity from mutable refs/provider state; defines F0–F6 freshness classes and cross-provider coherence.
- Records a critical Supabase least-privilege finding: the built-in supabase_read_only_user reads all tables and bypasses RLS, so it is not suitable for no-application-row metadata collection.
- No provider/database access, exports, credentials or implementation changes.
- Next: Batch 558 — D-01 G1-A claim-specific freshness matrix, evidence entailment and gate evaluation rules.


## Batch 558 — D-01 Claim Freshness, Entailment and Gate Evaluation

- [563 — D-01 G1-A Claim-Specific Freshness Matrix, Evidence Entailment and Gate Evaluation Rules](563-d01-g1a-claim-specific-freshness-matrix-evidence-entailment-gate-evaluation-batch558.md) operationalizes all 54 claim IDs and G0–G15 gates.
- Maps minimum evidence, freshness class, anchors, dependencies, claim status and fail-closed gate rules; retains existing 60-second/5-minute/15-minute TTLs as unapproved proposals.
- Adds registered entailment rules, contradiction severity, stale propagation and ENT/FRS/GAT findings; no verifier or registry implementation created.
- Next: Batch 559 — D-01 G1-A claim registry consistency audit, gate coverage and contradiction/freshness rule validation.


## Batch 559 — D-01 Claim Registry and Gate Consistency Audit

- [564 — D-01 G1-A Claim Registry Consistency Audit, Gate Coverage and Contradiction/Freshness Rule Validation](564-d01-g1a-claim-registry-consistency-gate-coverage-contradiction-freshness-validation-batch559.md) reconciles 54 claims and G0–G15.
- Flags circular owner-identity/action-approval gates, missing Render permission and formal-verification claims, incomplete DB recovery mapping, DB-008/LINK-004 overclaims and status/availability overlap.
- Corrects Documents 560/561 so Render group key names require owner-sanitized export or remain PARTIAL; no unverified key-only API/pagination claim remains.
- Adds CC001–CC012 and CA-001–CA-012; no registry/schema/verifier/provider/implementation changes.
- Next: Batch 560 — D-01 G1-A owner identity, resource confirmation, scope approval and action approval separation protocol.


## Batch 560 — D-01 Owner Identity and Approval Separation

- [565 — D-01 G1-A Owner Identity, Resource Confirmation, Scope Approval and Action Approval Separation Protocol](565-d01-g1a-owner-identity-resource-confirmation-scope-approval-action-approval-separation-batch560.md) defines four separate authority artifacts.
- Separates principal identity, immutable provider target confirmation, read-only evidence scope approval and later action-specific owner approval.
- Removes circular G0/G1/G2/G12 dependencies; defines provider-specific authority, least-privilege boundaries, revocation/expiry, nonce replay controls and AUTH001–AUTH015.
- No approval requested/recorded, provider access or implementation changes.
- Next: Batch 561 — D-01 G1-A authority artifact schema, trust binding, revocation and anti-replay field-level contract.


## Batch 561 — D-01 Authority Artifact and Anti-Replay Contract

- [566 — D-01 G1-A Authority Artifact Schema, Trust Binding, Revocation and Anti-Replay Field-Level Contract](566-d01-g1a-authority-artifact-schema-trust-binding-revocation-antireplay-batch561.md) defines field-level identity, owner confirmation, scope approval and action approval artifacts.
- Separates OIDC identity assertions, provider-native principal identity, provider authority and signed artifact authorization.
- Defines append-only revocation/consumption events, expiry, anti-replay nonce, one-time action semantics and DSSE/JWT trust boundaries.
- No identity setup, keys, approvals, schemas, implementation or provider access.
- Next: Batch 562 — D-01 G1-A provider authority evidence mapping and least-privilege role proof matrix.


## Batch 562 — D-01 Provider Authority and Least-Privilege Role Proof

- [567 — D-01 G1-A Provider Authority Evidence Mapping and Least-Privilege Role Proof Matrix](567-d01-g1a-provider-authority-evidence-least-privilege-role-proof-matrix-batch562.md) maps principal roles, credential scopes, resource allowlists and endpoint permissions for GitHub, Render and Supabase.
- Rejects GitHub's current push-capable connector identity as a read-only collector; rejects Render's global Read only preset because it exposes environment/group secret values and Postgres credentials; separates Supabase Project/Migrations read from Database Read-only and arbitrary SQL.
- Defines provider permission receipts, G4/G13 proof, least-privilege constraints and PERM001–PERM022; no credentials or provider resources accessed.
- Next: Batch 563 — D-01 G1-A provider permission drift, credential rotation and point-of-use revalidation protocol.


## Batch 563 — D-01 Permission Drift and Credential Rotation

- [568 — D-01 G1-A Provider Permission Drift, Credential Rotation and Point-of-Use Revalidation Protocol](568-d01-g1a-provider-permission-drift-credential-rotation-point-of-use-revalidation-batch563.md) defines 18 drift events, provider-specific rotation and G4/G13 revalidation.
- Preserves historical evidence while invalidating current-use claims after expiry, revocation, role/scope change or resource transfer.
- Records GitHub token lifecycle, Render immediate key revocation/member-role cap and Supabase fixed scoped-PAT permissions/replacement behavior.
- No credential or provider resource accessed or changed; no implementation changes.
- Next: Batch 564 — D-01 G1-A permission drift threat model, rotation failure scenarios and recovery acceptance matrix.


## Batch 564 — D-01 Permission Drift Threat Model and Rotation Recovery

- [569 — D-01 G1-A Permission Drift Threat Model, Rotation Failure Scenarios and Recovery Acceptance Matrix](569-d01-g1a-permission-drift-threat-model-rotation-failure-recovery-acceptance-batch564.md) defines 24 threats, 16 rotation failure scenarios, provider-specific recovery acceptance and S0–S4 severity.
- Requires fail-closed handling for unknown credential create/revoke outcomes, overbroad replacement scopes, role drift, compromised credentials and provider outages.
- Defines old-credential revocation proof, replacement permission proof, new evidence run and independent review; no credentials or provider resources accessed.
- Next: Batch 565 — D-01 G1-A permission receipt canonicalization, digest binding and provider scope comparison rules.


## Batch 565 — D-01 Permission Receipt Canonicalization and Scope Comparison

- [570 — D-01 G1-A Permission Receipt Canonicalization, Digest Binding and Provider Scope Comparison Rules](570-d01-g1a-permission-receipt-canonicalization-digest-binding-provider-scope-comparison-batch565.md) defines source/normalized/effective/diff/gate-binding layers.
- Specifies JCS canonicalization, semantic set sorting, raw provider value preservation, domain-separated digests, provider mappings and effective permission proof.
- Defines deterministic scope-diff outcomes and G4/G13 consequences; no canonicalizer or verifier implemented.
- Next: Batch 566 — D-01 G1-A permission vocabulary registry, provider adapter conformance and semantic version migration rules.


## Batch 566 — D-01 Permission Vocabulary and Adapter Conformance

- [571 — D-01 G1-A Permission Vocabulary Registry, Provider Adapter Conformance and Semantic Version Migration Rules](571-d01-g1a-permission-vocabulary-registry-provider-adapter-conformance-version-migration-batch566.md) defines canonical capability atoms and provider-specific composite mappings.
- Maps GitHub, Render, Supabase and PostgreSQL permissions conservatively; unknown permission/API versions remain UNKNOWN and block least-privilege acceptance.
- Defines adapter conformance, version compatibility and migration rules; no vocabulary file, adapter, schema or fixtures implemented.
- Next: Batch 567 — D-01 G1-A permission vocabulary coverage audit, endpoint-to-atom exhaustiveness and unknown-scope adversarial catalogue.


## Batch 567 — D-01 Permission Endpoint Coverage Audit

- [572 — D-01 G1-A Permission Vocabulary Coverage Audit, Endpoint-to-Atom Exhaustiveness and Unknown-Scope Adversarial Catalogue](572-d01-g1a-permission-vocabulary-endpoint-atom-coverage-unknown-scope-adversarial-batch567.md) audits selected GitHub, Render, Supabase and PostgreSQL endpoints against the canonical vocabulary and 54 claims.
- Separates GitHub ruleset/active-rule/rule-suite/classic branch-protection permissions and records Actions read log/artifact residual capability.
- Corrects Render key-name collection: both direct and linked-group variable endpoints are value-bearing or omit fields without value permission; owner-sanitized exports are required for both.
- Maps Supabase Management API read scopes versus Database Read-only query capability; adds U01–U20 and CA-013–CA-020.
- No provider access, exports, credentials or implementation changes.
- Next: Batch 568 — D-01 G1-A evidence export sanitization, owner-supplied manifest and redaction receipt conformance protocol.


## Batch 568 — D-01 Owner-Sanitized Evidence Exports and Redaction Receipts

- [573 — D-01 G1-A Evidence Export Sanitization, Owner-Supplied Manifest and Redaction Receipt Conformance Protocol](573-d01-g1a-evidence-export-sanitization-owner-manifest-redaction-receipt-conformance-batch568.md) defines safe exports for GitHub policy/CI, Render direct/group key names and Supabase catalog/security metadata.
- Prohibits transfer of secret values, raw logs/artifacts, DB rows, credentials and value hashes; requires source projection before serialization and owner attestation.
- Corrects the redaction digest boundary in Document 559: do not persist raw digest for secret-bearing sources; digest only sanitized projections.
- No exports requested or received; no provider access or implementation changes.
- Next: Batch 569 — D-01 G1-A owner export authenticity, completeness attestation and independent reproduction protocol.


## Batch 569 — D-01 Owner Export Authenticity and Independent Reproduction

- [574 — D-01 G1-A Owner Export Authenticity, Completeness Attestation and Independent Reproduction Protocol](574-d01-g1a-owner-export-authenticity-completeness-independent-reproduction-batch569.md) defines reviewer checks without secret/data access.
- Separates export origin from E0–E6 evidence classes; adds X0–X5 export disposition, reproduction receipts, completeness checks and dispute/reissue rules.
- Owner attestation is not independent acceptance; reviewer acceptance binds exact export/package digest and cannot promote evidence class.
- No exports requested/received/reviewed; no provider access or implementation changes.
- Next: Batch 570 — D-01 G1-A evidence export conformance fixtures, independent reviewer test matrix and redaction failure injection plan.


## Batch 570 — D-01 Export Conformance and Redaction Failure Injection

- [575 — D-01 G1-A Evidence Export Conformance Fixtures, Independent Reviewer Test Matrix and Redaction Failure Injection Plan](575-d01-g1a-export-conformance-fixtures-reviewer-test-matrix-redaction-failure-injection-batch570.md) defines offline synthetic non-secret conformance cases for all export families.
- Adds independent reviewer test matrix, 16 redaction failure-injection cases, output-channel leak assertions and deterministic fixture/version rules.
- Requires no real credentials or application rows and zero canary leakage; no tests or fixtures were created.
- Next: Batch 571 — D-01 G1-A export retention, quarantine deletion, data minimization and privacy lifecycle rules.


## Batch 571 — D-01 Export Retention, Quarantine and Privacy Lifecycle

- [576 — D-01 G1-A Export Retention, Quarantine Deletion, Data Minimization and Privacy Lifecycle Rules](576-d01-g1a-export-retention-quarantine-deletion-data-minimization-privacy-lifecycle-batch571.md) defines D0–D7 data classes and artifact-specific retention/deletion controls.
- Specifies prohibited-content quarantine, logical deletion, conditional cryptographic erasure, backup/replica/cache/index handling, deletion receipts, legal hold and minimization of principal/key/database metadata.
- Numeric retention periods remain owner/privacy/legal decisions; no storage or deletion action performed.
- Next: Batch 572 — D-01 G1-A retention schedule decision matrix, legal hold boundaries and deletion proof requirements.


## Batch 572 — D-01 Retention Schedule, Legal Hold and Deletion Proof

- [577 — D-01 G1-A Retention Schedule Decision Matrix, Legal Hold Boundaries and Deletion Proof Requirements](577-d01-g1a-retention-schedule-decision-matrix-legal-hold-deletion-proof-requirements-batch572.md) defines D0–D7 retention schedules without inventing durations.
- Separates legal hold from ordinary retention and prohibits importing held secrets/application data into the evidence system.
- Defines DLV0–DLV6 proof levels for request, primary deletion, all known copies, backup expiry, crypto erasure and independent review.
- Adds SCH001–SCH020 and retention/deletion acceptance tests; no schedule, legal hold or deletion operation performed.
- Next: Batch 573 — D-01 G1-A privacy threat model, re-identification risk and metadata exposure review.


## Batch 573 — D-01 Metadata Privacy and Re-Identification

- [578 — D-01 G1-A Privacy Threat Model, Re-Identification Risk and Metadata Exposure Review](578-d01-g1a-privacy-threat-model-reidentification-metadata-exposure-review-batch573.md) defines P0–P4 privacy classes and 22 metadata disclosure threats.
- Covers linkability of repository/service/project IDs, timestamps, env key names, DB schema/role metadata, small counts and reviewer identity.
- Defines scoped pseudonyms, separate alias maps, exact restricted evidence, count suppression and no plain low-entropy ID hashes; pseudonymization is not anonymization.
- No real data, aliases, pseudonym keys or implementation created.
- Next: Batch 574 — D-01 G1-A metadata disclosure review matrix, report projection contract and safe UI output rules.


## Batch 574 — D-01 Metadata Disclosure and Safe Report Projection

- [579 — D-01 G1-A Metadata Disclosure Review Matrix, Report Projection Contract and Safe UI Output Rules](579-d01-g1a-metadata-disclosure-report-projection-safe-ui-output-rules-batch574.md) defines A0–A5 audience projections.
- Maps exact-vs-aliased disclosure for provider IDs, branch/workflow names, Render key names, Supabase schema/role metadata, principal IDs, timestamps and counts.
- Defines deterministic projection, pseudonymization boundaries, count/timestamp coarsening, safe UI/chat output, download controls and OUT001–OUT016.
- Canonical evidence remains exact and restricted; no report or public sharing created.
- Next: Batch 575 — D-01 G1-A privacy review governance, disclosure approval and external sharing decision protocol.


## Batch 575 — D-01 Privacy Disclosure and External Sharing Governance

- [580 — D-01 G1-A Privacy Review Governance, Disclosure Approval and External Sharing Decision Protocol](580-d01-g1a-privacy-review-governance-disclosure-approval-external-sharing-protocol-batch575.md) separates owner identity, evidence scope, privacy review and external release approval.
- Defines R0–R6 disclosure tiers, exact projection/recipient/channel/expiry-bound release approval, share and withdrawal receipts.
- Proposes G16 Disclosure/External Sharing Gate; G2 evidence scope cannot authorize external sharing; no release created.
- Adds DISC001–DISC016 and external release/withdrawal negative tests.
- Next: Batch 576 — D-01 G1-A disclosure review test catalogue, external release failure injection and withdrawal verification.


## Batch 576 — D-01 Disclosure and External Release Conformance Tests

- [581 — D-01 G1-A Disclosure Review Test Catalogue, External Release Failure Injection and Withdrawal Verification](581-d01-g1a-disclosure-review-test-catalogue-external-release-failure-withdrawal-verification-batch576.md) defines offline synthetic tests for audience escalation, digest/recipient/expiry mismatch, channel security, withdrawal and G16.
- Requires no external network, no real recipient/data, no open/public links by default, and fail-closed behavior for prohibited content.
- Separates link revocation from recipient-side copy deletion; no reports or shares created.
- Next: Batch 577 — D-01 G1-A external disclosure risk scoring, recipient trust and release tier calibration.


## Batch 577 — D-01 External Disclosure Risk and Recipient Trust

- [582 — D-01 G1-A External Disclosure Risk Scoring, Recipient Trust and Release Tier Calibration](582-d01-g1a-external-disclosure-risk-scoring-recipient-trust-release-tier-calibration-batch577.md) defines RT0–RT4 recipient trust and R0–R6 release tiers.
- Defines risk dimensions and hard denial conditions for secrets/application rows, identity/scope gaps, unresolved re-identification, recipient/retention/onward-sharing risk.
- Specifies R4/R5/R6 rules, recipient terms, residual risk acceptance and G16 decision; owner risk acceptance cannot waive hard prohibitions.
- No recipient, release or risk acceptance created.
- Next: Batch 578 — D-01 G1-A G16 disclosure gate dependency graph, risk acceptance state machine and release revocation semantics.


## Batch 578 — D-01 G16 Gate Dependencies and Release Revocation

- [583 — D-01 G1-A G16 Disclosure Gate Dependency Graph, Risk Acceptance State Machine and Release Revocation Semantics](583-d01-g1a-g16-disclosure-gate-dependency-risk-acceptance-release-revocation-batch578.md) defines G16 as a separate external disclosure/release gate.
- Separates G16 from G2 evidence scope and G12/G13/G14 action authorization; defines base/conditional gate dependencies, risk acceptance and release lifecycle.
- Defines revocation, recipient-copy deletion limits and post-release claim conflict propagation; G16 remains a proposal.
- No report, release, recipient or approval created.
- Next: Batch 579 — D-01 G1-A G16 gate coverage audit, cross-gate dependency cycle detection and release lifecycle consistency review.


## Batch 579 — D-01 G16 Cross-Gate Consistency Audit

- [584 — D-01 G1-A G16 Gate Coverage Audit, Cross-Gate Dependency Cycle Detection and Release Lifecycle Consistency Review](584-d01-g1a-g16-gate-coverage-crossgate-cycle-release-lifecycle-consistency-audit-batch579.md) audits G16 against G0–G15, existing claims and artifact types.
- Proposes DISC-001–DISC-005 and RISK_ACCEPTANCE; if adopted, claim count becomes 59 and gate count 17.
- Corrects G16 approval vs actual share lifecycle, action-claim conditional dependencies and self-referential digest risks.
- Separates platform access revocation from recipient-copy deletion; no registry/gate implementation or release created.
- Next: Batch 580 — D-01 G1-A DISC claim registry and disclosure ControlArtifact field-level contract.


## Batch 580 — D-01 DISC Claims and Disclosure ControlArtifacts

- [585 — D-01 G1-A DISC Claim Registry and Disclosure ControlArtifact Field-Level Contract](585-d01-g1a-disc-claim-registry-disclosure-controlartifact-field-contract-batch580.md) defines DISC-001–005 and disclosure/release/risk/share/withdrawal artifacts.
- Separates E0–E6 factual evidence from control authority; distinguishes shared, delivered, accessed and downloaded events; separates platform revocation from recipient-copy status.
- Defines digest binding, freshness, contradictions and G16 mapping; proposed claim count 54→59 pending approval.
- No registry/schema implementation or release created.
- Next: Batch 581 — D-01 G1-A DISC claim entailment, freshness, contradiction and evidence-class conformance matrix.


## Batch 581 — D-01 DISC Claim Entailment and Evidence-Class Conformance

- [586 — D-01 G1-A DISC Claim Entailment, Freshness, Contradiction and Evidence-Class Conformance Matrix](586-d01-g1a-disc-claim-entailment-freshness-contradiction-evidence-class-matrix-batch581.md) defines propositions and evidence/freshness/contradiction rules for DISC-001–005.
- Separates E0–E6 factual evidence from CONTROL_AUTHORITY, CHANNEL_EVENT and RECIPIENT_ATTESTATION; E6 does not substitute for owner release approval.
- Distinguishes shared/delivered/accessed/downloaded and platform revocation/recipient-copy deletion.
- Adds ENL001–ENL016; no registry/schema/verifier or release created.
- Next: Batch 582 — D-01 G1-A DISC claim freshness policy, trusted time, expiry and revocation race conditions.


## Batch 582 — D-01 DISC Freshness and Trusted Time

- [587 — D-01 G1-A DISC Claim Freshness Policy, Trusted Time, Expiry and Revocation Race Conditions](587-d01-g1a-disc-claim-freshness-trusted-time-expiry-revocation-race-conditions-batch582.md) defines trusted time and event ordering for DISC approvals/releases.
- Separates wall-clock/monotonic time, provider event time/receipt time and effective time; defines clock health and policy-owned freshness windows.
- Adds one-time release permit, revocation race handling, delayed event and unknown share reconciliation; no blind retries.
- No clock service or release permit created.
- Next: Batch 583 — D-01 G1-A trusted time threat model, clock failure injection and event-ordering conformance matrix.


## Batch 583 — D-01 Trusted Time and Event Ordering

- [588 — D-01 G1-A Trusted Time Threat Model, Clock Failure Injection and Event-Ordering Conformance Matrix](588-d01-g1a-trusted-time-threat-model-clock-failure-injection-event-ordering-batch583.md) defines 20 time threats and 24 offline failure-injection scenarios.
- Defines clock health receipts, trusted source requirements, event-ordering hierarchy and uncertainty intervals; ambiguous ordering blocks G16.
- Adds RFC 8915 NTS reference and fail-closed handling for clock failures, delayed revocation and unknown share outcomes.
- No clock service, release or provider integration created.
- Next: Batch 584 — D-01 G1-A release channel capability matrix, recipient authentication and revocation guarantees.


## Batch 584 — D-01 Release Channel Capabilities and Recipient Controls

- [589 — D-01 G1-A Release Channel Capability Matrix, Recipient Authentication and Revocation Guarantees](589-d01-g1a-release-channel-capability-recipient-authentication-revocation-guarantees-batch584.md) defines CH-A–CH-K channel capabilities and R4/R5/R6 requirements.
- Compares controlled portals, enterprise file storage, authenticated APIs, encrypted transfer, email/chat, bearer links and public sites; no product selected.
- R5 requires recipient binding/authentication, exact ACL, expiry, logs, revocation and safe reconciliation; R6 is treated as irreversible public release.
- Adds channel profile receipts and CHN001–CHN018; no channel integration or release.
- Next: Batch 585 — D-01 G1-A release channel threat model, access-control failure injection and recipient isolation test matrix.


## Batch 585 — D-01 Release Channel Threat Model and Recipient Isolation

- [590 — D-01 G1-A Release Channel Threat Model, Access-Control Failure Injection and Recipient Isolation Test Matrix](590-d01-g1a-release-channel-threat-model-access-control-failure-recipient-isolation-batch585.md) defines 24 channel threats and 40 offline failure-injection cases.
- Covers recipient impersonation/isolation, inherited ACLs, bearer-link leakage, expiry/revocation, cache/preview/download/forward, event integrity and access-log completeness.
- Defines R4/R5/R6 channel rejection criteria and requires R5 recipient-bound authentication, exact ACL, expiry, logs, revocation and safe reconciliation.
- No channel, recipient or release used.
- Next: Batch 586 — D-01 G1-A channel profile evidence, provider capability verification and R4/R5/R6 release decision matrix.
