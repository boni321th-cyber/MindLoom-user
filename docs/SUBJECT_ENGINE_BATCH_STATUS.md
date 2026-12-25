# Subject Engine and Deployment Status

**Document type:** Commit-bound implementation snapshot  
**Audited branch:** main  
**Audited commit:** 56bb17cee4f6416a10aa33e1bd8664a921ac86aa  
**Audit date:** 2026-12-25  
**Status:** SOURCE-VERIFIED PARTIAL IMPLEMENTATION — production deployment not verified

> This file replaces the old “three dedicated engines only” summary. It distinguishes source registration, deterministic capability implementation, API reachability, correctness evidence and live deployment. None of these states may be substituted for another.

## 1. Subject engine registration

The current GlobalCore source registers 25 lazy subject-engine factories:

1. Astronomy
2. Bangla
3. Biology
4. Chemistry
5. Economics
6. Electronics
7. English
8. Geography
9. ICT
10. Mathematics
11. Music
12. Physics
13. Statistics
14. History
15. Computer Science
16. Business & Management
17. Accounting & Finance
18. Psychology
19. Sociology & Anthropology
20. Political Science
21. Philosophy & Ethics
22. Law
23. Engineering
24. Health & Sports Science
25. Arts & Design

The shared Global AI route separately handles general and science contexts. These are not two additional subject engines.

Registration is lazy. It does not mean all 25 engines are instantiated at startup, have broad domain expertise, are fully reachable from the learner-facing lesson API, or are deployed in production.

## 2. Capability evidence — keep separate metrics

| Evidence category | Current documented evidence | What it does not prove |
|---|---|---|
| Registered subject engines | 25 factories in src/engines/global_core.py | Complete capability coverage |
| Deterministic execution matrix | 55 direct calls recorded across 25 engines in docs/SUBJECT_ENGINE_EXECUTION_MATRIX.md | 55 independently verified capabilities or 25 expert systems |
| Capability ID inventory | 58 subject-capability declaration pairs (57 unique ID strings) in the source-derived manifest audit documented in architecture/128 | 58 end-to-end reachable or verified capabilities |
| Shared capabilities | domain_query and knowledge_search inherited from SourceGroundedSubjectEngine; additional shared helpers exist | Independent domain expertise |
| Independent oracle verification | Partial, capability-specific evidence only | Universal correctness |
| Learner outcome evidence | No learning gain is established by engine smoke tests or lesson-generation benchmarks | Mastery, retention or transfer |

The 55 execution pairs and 58 subject-capability declaration pairs (57 unique ID strings) are different measures. Their parity must be regenerated from the same current manifest and test inventory before reporting a definitive coverage percentage.

A deterministic call proves only that the handler returned a result for its test fixture. It does not prove legal validity, clinical interpretation, engineering design approval, historical truth, causal inference, or teaching quality.

## 3. Learner-facing API reachability

The current API lesson path is not equivalent to direct engine testing.

- GlobalCore.route(subject, capability, payload) can execute a registered capability and is used by direct subject-engine tests.
- QuestionRouter, TaskPlanner, ExecutionOrchestrator and EngineOutputValidator have separate contracts.
- In api/index.py, _create_lesson() applies the explicit selected subject and, for a registered subject, currently sets the capability to domain_query with the learner's question. This is a source-grounded retrieval route, not automatic selection of every deterministic calculation handler.
- The API passes plan=plan into the orchestrator in the audited main commit. The earlier planner/executor mismatch recorded in MINDLOOM_SYSTEM_FAILURE_AUDIT.md has a source-level correction; its full regression disposition should remain documented separately.
- An execution matrix that calls GlobalCore.route directly does not prove the full request → router → planner → orchestrator → validator → lesson → frontend release path.

The 58-capability parity audit in architecture documents 19–20 records gaps between declarations, router contracts, validator allowlists and learner-facing release. Do not report full API reachability until those gaps are reconciled and tested end to end.

## 4. Current runtime and deployment facts

| Area | Source-level status | Live status |
|---|---|---|
| GlobalCore | 25 lazy subject factories registered | Actual deployed module set not verified |
| Subject handlers | Deterministic handlers exist across the 25-engine inventory; see execution matrix | Exact production handler availability unknown |
| Lesson generation | Shared AIEngine lesson generation is used | Provider/model availability depends on live secrets and provider health |
| Lesson API orchestration | Router → planner → orchestrator path exists; plan is passed | Full live learner route not independently exercised |
| Render blueprint | render.yaml defines one Free web API service; no separate worker or persistent disk is declared | Connected Render workspace did not show a MindLoom-linked service; another workspace/account is not ruled out |
| RAG storage | Shared SQLite-backed store is used by subject engines; default local path requires durable configuration | Render Free filesystem is ephemeral; durable production RAG path not verified |
| Supabase | Repository migrations define selected application tables and security policies | Live project identity, schema drift, grants, RLS, Storage and function ACLs not inspected |
| Background work | Voice jobs use in-process BackgroundTasks in the current API | No independent durable worker is configured in render.yaml |

Do not claim production deployment of 25 engines from the source registry alone.

## 5. Current tests and what they establish

Relevant tests include:
- tests/test_subject_engine_capability_matrix.py — direct deterministic calls through GlobalCore.route;
- tests/test_engine_input_contracts.py — strict input behavior for selected handlers;
- tests/test_engine_regression_200.py — 200 regression methods across eight quantitative/reasoning tools;
- tests/test_engine_metamorphic_properties.py — 40 metamorphic checks across eight capabilities;
- tests/test_execution_plan_binding.py and router/orchestrator tests — selected planning/execution contracts;
- tests/test_output_validator.py — validator behavior.

These test modules are evidence of repository coverage, not a statement that they were executed successfully at the audited commit in this document. Use the exact GitHub Actions run SHA and artifact for current CI status.

## 6. Release and readiness vocabulary

Use the following terms consistently:

- **Registered:** a subject factory exists in GlobalCore.
- **Declared:** a capability appears in an engine manifest.
- **Implemented:** a callable handler exists and returns a typed result.
- **Unit-tested:** relevant tests cover normal and invalid boundaries.
- **Oracle-verified:** an independent implementation/reference agrees within a documented tolerance.
- **Routed:** the learner-facing API can select and execute the capability through its actual orchestration path.
- **Released:** the final lesson carries the correct server-side verification/release state and the UI displays it honestly.
- **Deployed:** the live production artifact is confirmed to contain the code and required dependencies.
- **Learner-evaluated:** real, consented learner data demonstrates learning gain/retention/transfer against a baseline.

A capability is not production-ready merely because it is registered, declared, or passes a direct route test.

## 7. Required next work

1. Generate a single current capability inventory from all 25 engine capability_manifest() outputs.
2. Reconcile the 58 declaration pairs with the 55 primary matrix pairs and identify any uncovered or duplicated capability.
3. Derive router and validator coverage from the same manifest rather than maintaining separate hand-written allowlists.
4. Add end-to-end tests for the actual learner-facing API route and release-state payload.
5. Verify independent oracles and resource limits per capability.
6. Inspect the actual live Render and Supabase resources read-only before making deployment claims.
7. Keep the free-tier resource budget explicit; do not assume a background worker or persistent local disk.

## 8. Source references

- src/engines/global_core.py
- src/engines/question_router.py
- src/engines/task_planner.py
- src/engines/execution_orchestrator.py
- src/engines/output_validator.py
- src/engines/capability_catalog.py
- src/engines/source_grounded_subject_engine.py
- api/index.py
- render.yaml
- docs/SUBJECT_FIRST_ENGINE_ARCHITECTURE.md
- docs/SUBJECT_ENGINE_EXECUTION_MATRIX.md
- docs/CANONICAL_CAPABILITY_CONTRACT_MIGRATION.md
- architecture/128–130 and 154

**Final status:** 25 subject engines are registered in the audited source. Deterministic coverage is partial; API route parity, independent correctness, live deployment and learner outcomes remain separate open gates.
