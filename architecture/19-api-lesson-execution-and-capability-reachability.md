# 19 — API Lesson Execution Call Graph & Capability Reachability Audit

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** Production Lesson Path and Runtime Admission Reconciliation  
**Document ID:** MINDLOOM-API-REACHABILITY-019  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — source-grounded; not approved for implementation  
**Parent documents:** 00–18 architecture documents  
**Repository:** boni321th-cyber/MindLoom-user  
**Branch:** docs/mindloom-architecture-plan  
**Scope:** actual /api/lesson call graph, QuestionRouter contracts, TaskPlanner declaration checks, CapabilityCatalog, ExecutionOrchestrator, EngineRegistry, GlobalCore, EngineOutputValidator and the 58 capability IDs.  
**Change type:** Documentation only. No application code, dependency, test, database, merge or deployment changed.

> A capability being present in a manifest or directly callable in a unit test does not prove it is reachable through the learner-facing lesson API. This audit separates declaration, route selection, planning, execution and output release.

---

## 0. Executive findings

1. **The actual lesson API uses a multi-stage orchestration path.** /api/lesson calls _create_lesson, which invokes QuestionRouter, TaskPlanner, ExecutionOrchestrator and EngineOutputValidator before passing accepted engine context to AIEngine.generate_lesson.
2. **This is more than a raw GlobalCore call, but it is not the complete Runtime Admission contract from document 04.** The orchestrator binds the plan to the catalogue hash and validates output structure; it does not create or enforce AuthorizationReceipt, ResourceBudget, CancellationToken, process isolation, dependency-readiness receipt or measured capacity reservation.
3. **QuestionRouter has 25 subject contract blocks but only 22 direct domain-calculation capability names.** The other 25 Subject Engine identities expose domain_query; 22 also expose knowledge_search in the route contract map. The five direct domain capability IDs absent from its direct contract list are python_static_analysis, frequency_table, pearson_correlation, probability_distribution and hypothesis_test.
4. **None of the 31 shared-helper capabilities appears in QuestionRouter's direct contract map.** They exist in subject manifests and can be called by direct GlobalCore tests, but the inspected learner-facing QuestionRouter cannot select them by their canonical capability ID.
5. **EngineOutputValidator's subject allowlist contains 19 names: domain_query plus 18 direct capability IDs.** Of the 22 direct IDs QuestionRouter can select, six are missing from that allowlist and are rejected as unknown/unsupported by the validator: astronomy:kepler_orbital_period, bangla:text_profile, english:text_profile, electronics:ohms_law, music:midi_pitch_frequency and statistics:one_sample_t_test.
6. **The route/validator intersection is only 16 direct capability IDs.** This is not a production-ready count: most of those 16 receive bounded structural validation rather than independent numerical verification.
7. **The 22 knowledge_search route contracts are not in EngineOutputValidator's allowlist.** The current validator has no knowledge_search branch, so a planned knowledge_search result is not accepted for lesson context. Three subjects (mathematics, physics, chemistry) do not include knowledge_search in QuestionRouter's contract map at all.
8. **Explicit subject selection overwrites the selected engine capability with domain_query.** In api/index.py, when payload.subject is not general and is a known Subject Engine, the route's engine_capability is set to domain_query. This means the specific calculation capability is not preserved on that explicit-subject path.
9. **The common 55-case matrix calls GlobalCore directly.** It does not exercise the complete API → QuestionRouter → TaskPlanner → ExecutionOrchestrator → OutputValidator → AIEngine path. Therefore its 55 successful cases cannot establish 55 learner-facing capabilities.
10. **No dedicated ExecutionOrchestrator integration test file was found in the inspected tests tree.** There are separate tests for the catalogue, planner, router, GlobalCore manifest and output validator, but no test proves the complete orchestration path for all 58 capabilities.
11. **The output validator internally recomputes a limited set of calculations, but it explicitly reports independent_truth_verification=false.** Its own formula checks are useful cross-checks, not a separately versioned external oracle corpus.
12. **For accepted but not independently recomputed outputs, validation can return needs_review with display_allowed=true.** format_engine_context includes the release status, checks and warning with the result. This preserves warning metadata, but it is not a hard claim-release gate; downstream lesson generation still receives the result as context.

---

## 1. Actual /api/lesson call graph

Source paths:
- api/index.py
- src/engines/question_router.py
- src/engines/task_planner.py
- src/engines/capability_catalog.py
- src/engines/execution_orchestrator.py
- src/engines/engine_registry.py
- src/engines/global_core.py
- src/engines/output_validator.py
- src/ai_engine.py

Observed flow:

1. FastAPI /api/lesson authenticates or resolves guest access and applies lesson rate limits.
2. The handler calls _create_lesson in Starlette's run_in_threadpool.
3. _create_lesson calls QuestionRouter.understand to interpret the submitted question.
4. If payload.subject is explicitly selected (not general) and exists in GlobalCore.subjects, _create_lesson sets route.subject to that value and overwrites route.engine_capability with domain_query and engine_payload with the query.
5. TaskPlanner.plan obtains the subject CapabilityCatalog and creates a manifest-hash-bound action plan. It only adds a subject-engine action when route.engine_capability and a non-empty engine_payload are present.
6. ExecutionOrchestrator.execute validates the plan against the current catalogue hash and exact planned actions.
7. For shared tool names it calls EngineRegistry.execute; for subject-specific capabilities it calls GlobalCore.route.
8. The returned subject result is passed to EngineOutputValidator.validate.
9. Only execution items with ok=true, validation.display_allowed=true and dictionary results are accepted by format_engine_context.
10. format_engine_context includes capability name, subject, release status, checks, warning and result, bounded to a maximum context string length.
11. AIEngine.generate_lesson receives the original question, subject/topic and formatted engine context.
12. The lesson response is returned and may be persisted through the existing user/session path.

This is the actual current orchestration path. It is not equivalent to the proposed full admission lifecycle in document 04.

---

## 2. QuestionRouter contract inventory

The current QuestionRouter has 25 subject contract blocks:
- all 25 include domain_query;
- 22 include knowledge_search;
- 22 direct domain-calculation capability IDs are selectable;
- no shared-helper ID is listed as a direct calculation candidate.

The 22 direct capability names in the route contract are:

1. mathematics:linear_equation
2. physics:projectile_motion
3. physics:linear_kinematics
4. physics:work_and_energy
5. chemistry:molecule_analysis
6. chemistry:reaction_balance
7. chemistry:chemical_equilibrium
8. biology:dna_sequence_analysis
9. geography:great_circle_distance
10. geography:spherical_polygon_area
11. ict:base_conversion
12. ict:truth_table
13. ict:boolean_expression_truth_table
14. economics:market_equilibrium
15. economics:price_elasticity
16. statistics:descriptive_statistics
17. statistics:one_sample_t_test
18. electronics:ohms_law
19. astronomy:kepler_orbital_period
20. english:text_profile
21. bangla:text_profile
22. music:midi_pitch_frequency

The five direct capability IDs not present in the route contract are:
- computer_science:python_static_analysis
- statistics:frequency_table
- statistics:pearson_correlation
- statistics:probability_distribution
- statistics:hypothesis_test

All 31 shared-helper capabilities are absent from this direct route map. The model cannot select a capability that is not in the allowlisted contract; QuestionRouter clears unsupported capability names and payloads.

### 2.1 Explicit subject override

When a learner chooses a specific subject in the API payload, _create_lesson replaces the routed engine capability with domain_query. This may be a deliberate retrieval-first fallback, but it means the UI subject selector currently suppresses a more specific calculation route even if QuestionRouter had selected one.

The product behavior must be decided explicitly:
- subject selection can mean “use this Subject Engine, but still select a safe capability”; or
- subject selection can mean “only use the generic domain query”.

The current behavior implements the second interpretation.

---

## 3. TaskPlanner and catalogue behavior

TaskPlanner:
- obtains the canonical CapabilityCatalog for the requested subject;
- extracts declared capability IDs;
- rejects a requested capability not declared for that subject;
- plans response_generation plus the selected subject capability and optional shared arithmetic/symbolic/graph tool;
- binds the plan to manifest_hash and schema version;
- does not execute tools itself.

This is a good declaration-bound planning boundary, but it does not discover arbitrary capabilities from the full catalogue based on typed schemas. The QuestionRouter contract remains the practical route-selection ceiling.

The 31 shared-helper IDs are in the catalogue because they are declared by Subject Engine modules, but they are not in the QuestionRouter's allowed direct calculation contract. The current planner therefore does not make them learner-facing by merely listing them in the catalogue.

---

## 4. EngineOutputValidator allowlist reconciliation

The current subject allowlist contains:

- domain_query
- dna_sequence_analysis
- great_circle_distance
- spherical_polygon_area
- molecule_analysis
- reaction_balance
- chemical_equilibrium
- projectile_motion
- linear_kinematics
- work_and_energy
- linear_equation
- base_conversion
- truth_table
- boolean_expression_truth_table
- descriptive_statistics
- frequency_table
- pearson_correlation
- market_equilibrium
- price_elasticity

That is 19 names: one retrieval capability plus 18 direct calculation capability IDs.

### 4.1 Routeable direct IDs rejected by the validator

The following six names are in QuestionRouter but absent from the output allowlist:
- astronomy:kepler_orbital_period
- bangla:text_profile
- english:text_profile
- electronics:ohms_law
- music:midi_pitch_frequency
- statistics:one_sample_t_test

The validator's unknown-capability branch returns blocked/display_allowed=false. These capabilities may execute through GlobalCore in a direct unit test, but they cannot be passed through the inspected orchestrator's accepted lesson context with the current allowlist.

### 4.2 Direct IDs allowed by validator but not routeable

The output allowlist contains frequency_table and pearson_correlation, but QuestionRouter does not include them in its route contracts. This is a reverse mismatch: the validator can accept a result if called directly, but the current natural-language route cannot select the capability.

### 4.3 Shared helpers and knowledge_search

- None of the 31 shared-helper IDs appears in the output allowlist.
- knowledge_search appears in 22 QuestionRouter subject contracts but is absent from the output allowlist.
- domain_query appears in all 25 subject contracts and is included in the output allowlist.

Thus, the route/validator contract is not generated from one consistent per-capability output manifest.

---

## 5. Reachability matrix for the 58 domain capability IDs

The classification below is based on the intersection of QuestionRouter's current direct capability contracts and EngineOutputValidator's allowlist.

| Reachability class | Count | Capability IDs |
|---|---:|---|
| Routeable + allowlisted | 16 | linear_equation; projectile_motion; linear_kinematics; work_and_energy; molecule_analysis; reaction_balance; chemical_equilibrium; dna_sequence_analysis; great_circle_distance; spherical_polygon_area; base_conversion; truth_table; boolean_expression_truth_table; market_equilibrium; price_elasticity; descriptive_statistics |
| Routeable but validator-blocked | 6 | astronomy:kepler_orbital_period; bangla:text_profile; english:text_profile; electronics:ohms_law; music:midi_pitch_frequency; statistics:one_sample_t_test |
| Not routeable in QuestionRouter | 5 | computer_science:python_static_analysis; statistics:frequency_table; statistics:pearson_correlation; statistics:probability_distribution; statistics:hypothesis_test |
| Shared helper not routeable in QuestionRouter | 31 | all 31 shared-helper IDs in document 11 |
| **Total** | **58** | 16 + 6 + 5 + 31 |

Important qualification: “routeable + allowlisted” means only that the current routing and validation allowlists overlap. It does not mean the output is independently correct, resource-bounded or production-eligible.

### 5.1 Retrieval declarations (not part of the 58 domain capability IDs)

| Retrieval contract | QuestionRouter | OutputValidator | Current result |
|---|---|---|---|
| domain_query | 25 subjects | Included | Routeable and accepted, but generally marked needs_review unless separately checked |
| knowledge_search | 22 subjects | Not included | Routeable by planner but rejected by output validator |
| knowledge_search for Mathematics, Physics, Chemistry | Not declared in router map | Not included | Not routeable |

The 50 inherited retrieval declarations therefore do not all have a consistent learner-facing path either.

---

## 6. Output validation strength

The output validator has three broad behaviors:

1. **Specific internal recomputation:** it recalculates selected outputs from the original input for linear kinematics, projectile motion, work and energy, market equilibrium, price elasticity, great-circle distance and base conversion.
2. **Special structure checks:** symbolic math checks output/solution shape and presence of a substitution-verification record; graph engine checks lesson/plot structure.
3. **Generic bounded structure:** other allowlisted subject capabilities are checked for bounded output structure and finite numeric values.

The validator explicitly reports independent_truth_verification=false. Its internal formula recomputation is useful defense-in-depth, but it is not the external independent oracle suite required by documents 09 and 13.

For generic accepted results:
- validation status may be needs_review;
- display_allowed may still be true;
- format_engine_context passes release_status, checks and warning along with the result;
- AIEngine.generate_lesson receives the result as context.

This is warning-preserving context, not a hard factual claim-release gate. A model prompt may be instructed to respect the warning, but that is not equivalent to an enforced release decision.

For blocked results:
- display_allowed=false;
- format_engine_context excludes the result from accepted context.

---

## 7. Runtime Admission gap

ExecutionOrchestrator currently provides:
- manifest hash binding;
- plan shape/subject/question checks;
- exact planned-action checks;
- declared-capability check;
- execution through shared registry or GlobalCore;
- output validation.

It does not currently provide the full document 04 runtime admission contract:
- Principal and AuthorizationReceipt bound to the capability;
- typed JSON schema validation for every input;
- complete numeric/unit/nested complexity validation;
- ResourceBudget reservation and enforcement;
- dependency-readiness receipt;
- CancellationToken with proof of work termination;
- process isolation for parser/native work;
- per-capability concurrency admission;
- output-byte cap before serialization;
- durable job/idempotency/recovery contract;
- structured resource evidence attached to each execution.

The API's authentication and rate limiting are important outer controls, but they do not replace per-capability authorization, schema admission and resource reservation.

The API invokes _create_lesson through run_in_threadpool. This does not create a killable process boundary for the engine handlers called inside the orchestration path.

---

## 8. Test coverage of the actual path

Existing test files cover separate pieces:
- test_question_router.py — route extraction and input grounding;
- test_task_planner.py — manifest-bound action planning and capability declaration;
- test_capability_catalog.py — catalogue contents/hash/aliases;
- test_global_core_manifest.py — manifest discovery;
- test_output_validator.py — output validation branches;
- test_subject_engine_capability_matrix.py — direct GlobalCore execution smoke matrix.

No test_execution_orchestrator.py file exists in the inspected tests tree. The common 55-case matrix calls GlobalCore directly; it does not prove:
- QuestionRouter selects the intended capability;
- TaskPlanner creates the correct action;
- ExecutionOrchestrator accepts the plan;
- EngineOutputValidator allows the result;
- format_engine_context preserves required warning semantics;
- AIEngine lesson generation respects release_status;
- the final API returns the expected user-visible result.

A capability integration test must traverse the actual path, not call GlobalCore directly.

---

## 9. Required architecture corrections (not implemented)

P0:
1. Generate QuestionRouter contracts and EngineOutputValidator contracts from one versioned capability manifest or a single reviewed adapter map.
2. Add the missing 31 shared-helper route contracts only after each has typed input/output schema, intent extraction policy, oracle strategy and resource profile.
3. Resolve the six routeable-but-blocked direct capabilities.
4. Resolve the five direct capabilities absent from QuestionRouter.
5. Decide whether knowledge_search is a valid lesson-context capability; if yes, add an explicit output schema and validation branch; otherwise remove it from route contracts until ready.
6. Define selected-subject semantics so explicit subject selection does not accidentally suppress a valid calculation request.
7. Integrate Runtime Admission before handler execution.
8. Make unverified result policy explicit: needs_review must not silently become factual lesson content. Either block, mark as provisional in the lesson, or require the appropriate independent oracle.

P1:
1. Replace hand-maintained allowlists with generated schema/contract views from the canonical catalogue.
2. Add end-to-end API tests for all capabilities intended for learner-facing use.
3. Add a route coverage report with counts for declared, routeable, planned, executed, validator-accepted, independently verified and production-approved.
4. Test warning propagation through format_engine_context and final lesson generation.
5. Add tests proving unsupported/unknown capability names fail closed at every stage.

Do not simply add every capability ID to QuestionRouter and OutputValidator. A route contract without schema, oracle, output validation and resource limits would increase exposure without increasing trustworthiness.

---

## 10. Audit limitations and next batch

This pass inspected source code and test files; it did not:
- run the API or execute live lesson requests;
- call the connected Render account;
- run all 58 capabilities through the orchestrator;
- prove the final LLM always respects warnings;
- implement route maps, schemas or runtime admission;
- authorize any code change.

**Next batch:** produce the exact 58-row route-planning and output-validation contract matrix, including required/optional fields, intent/trigger examples, routeability, validator behavior, warning/release behavior and missing integration test. Then reconcile that matrix with the capability manifests and docs 10–16. Keep all rows marked research-only until the owner approves implementation.

**Current conclusion:** the current API path has a narrower reachability surface than the 58-capability manifest. Direct engine tests do not establish learner-facing integration. The next implementation should close routing, validation and Runtime Admission gaps together, not add isolated allowlist entries.
