# 116 — Lesson API Capability Reachability & Validator Parity Audit

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 113  
**Document ID:** MINDLOOM-LESSON-CAPABILITY-REACHABILITY-116  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — current main call-graph and static contract audit; no tests run  
**Repository:** boni321th-cyber/MindLoom-user  
**Source:** main 56bb17cee4f6416a10aa33e1bd8664a921ac86aa  
**Scope:** trace QuestionRouter contracts → API subject override → TaskPlanner → ExecutionOrchestrator → GlobalCore → EngineOutputValidator, and measure whether the 58 registered domain capabilities are actually reachable from lesson generation.  
**Change type:** Documentation only. No application code, tests, dependencies, database, merge or deployment changed.

---

## 0. Executive conclusion

The 25 subject engine registry is present, but current lesson generation does not expose or validate all registered domain capabilities consistently.

There are three independent hard-coded capability lists:
1. GlobalCore subject engine manifests (actual registered capabilities).
2. QuestionRouter._ENGINE_CONTRACTS (which capabilities the model may select).
3. EngineOutputValidator._SUBJECT_ENGINE_CAPABILITIES (which capabilities may pass output validation).

They are not synchronized.

Critical findings:
- QuestionRouter exposes only 22 of the 27 direct domain capability IDs and none of the 31 shared-helper IDs.
- EngineOutputValidator allows only 19 subject capability names, including domain_query, but excludes knowledge_search, all 31 shared-helper IDs and 9 direct IDs.
- The lesson API overwrites the router-selected capability with domain_query whenever the request contains an explicit non-general subject. This bypasses the selected subject's direct calculation capability.
- Some direct capabilities that QuestionRouter can select are blocked by EngineOutputValidator because they are absent from its allowlist.
- All 31 shared helper capabilities are registered and visible in the catalogue but are not reachable through QuestionRouter and have no output-validator contract.

Therefore registration and catalogue visibility do not mean a capability is reachable from the learner lesson route.

This is a high-priority integration gap between the 25-engine architecture and the actual lesson API.

---

## 1. Current lesson route call graph

Sources:
- api/index.py;
- src/engines/question_router.py;
- src/engines/task_planner.py;
- src/engines/execution_orchestrator.py;
- src/engines/global_core.py;
- src/engines/capability_catalog.py;
- src/engines/output_validator.py.

Observed flow:
1. API _create_lesson creates AIEngine.
2. QuestionRouter(ai).understand(question) asks the model to classify subject/intent and nominate an exact engine capability/payload from _ENGINE_CONTRACTS.
3. If the request explicitly selects a subject other than general, API overwrites route.subject and unconditionally sets engine_capability = domain_query and engine_payload = {query: original question}.
4. TaskPlanner loads capability_catalog(subject), checks the selected capability is registered, and builds a plan.
5. ExecutionOrchestrator validates the plan against the current catalogue and route.
6. GlobalCore executes the subject capability when it is in the validated plan.
7. EngineOutputValidator validates the result; unsupported capability names are blocked.
8. format_engine_context(execution) is passed to AIEngine.generate_lesson.
9. AIEngine generates the lesson from the question and engine context.

The lesson API does call GlobalCore through ExecutionOrchestrator. The issue is not total absence of integration; it is capability reachability and validator parity.

---

## 2. QuestionRouter contract coverage

Source: src/engines/question_router.py, _ENGINE_CONTRACTS.

The router currently lists direct capability contracts for:
- Mathematics: linear_equation.
- Physics: projectile_motion, linear_kinematics, work_and_energy.
- Chemistry: molecule_analysis, reaction_balance, chemical_equilibrium.
- Biology: dna_sequence_analysis.
- Geography: great_circle_distance, spherical_polygon_area.
- ICT: base_conversion, truth_table, boolean_expression_truth_table.
- Economics: market_equilibrium, price_elasticity.
- Statistics: descriptive_statistics, one_sample_t_test.
- Electronics: ohms_law.
- Astronomy: kepler_orbital_period.
- English: text_profile.
- Bangla: text_profile.
- Music: midi_pitch_frequency.

This is 22 direct IDs.

Missing from router contracts (5 direct IDs):
- computer_science: python_static_analysis;
- statistics: frequency_table;
- statistics: pearson_correlation;
- statistics: probability_distribution;
- statistics: hypothesis_test.

The 31 shared-helper IDs registered by the 11 wrapper engines are also absent:
- financial ratios/depreciation/cash cycle;
- color contrast/HSL/palette audit;
- break-even/unit economics/DCF/inventory turnover;
- engineering member/beam/thermal calculations;
- training load;
- chronology/timeline;
- legal citation/IRAC;
- argument/propositional logic;
- apportionment/turnout;
- Likert/Cronbach/z-score;
- crosstab/Shannon/Gini.

QuestionRouter's prompt says the model may select only an exact ID from these contracts. Therefore omitted IDs cannot be selected by normal lesson routing, even though they exist in GlobalCore manifests.

---

## 3. Explicit subject selection bypasses direct capabilities

Source: api/index.py, _create_lesson.

After QuestionRouter returns a route, the API contains:
- if selected_subject != general:
  - route.subject = selected_subject;
  - route.engine_capability = domain_query;
  - route.engine_payload = {query: original question}.

This unconditionally replaces any direct capability selected by the router.

Example:
- learner selects Physics;
- question contains all inputs for linear_kinematics;
- QuestionRouter may correctly select linear_kinematics;
- API overwrites it with domain_query;
- GlobalCore performs retrieval, not the kinematics calculation.

The same applies to Chemistry molecule_analysis, Biology DNA, Economics equilibrium, Statistics descriptive_statistics and other direct capabilities.

Global arithmetic/symbolic/graph actions may still run if independently extracted, but the subject-specific engine tool is bypassed.

**Required behavior:** explicit subject selection should constrain the allowed subject, not replace a valid router-selected capability. If the router-selected capability is not valid for the selected subject, fall back to domain_query or ask for clarification.

---

## 4. EngineOutputValidator coverage mismatch

Source: src/engines/output_validator.py, _SUBJECT_ENGINE_CAPABILITIES.

The allowlist contains 19 subject capability names:
- domain_query;
- dna_sequence_analysis;
- great_circle_distance;
- spherical_polygon_area;
- molecule_analysis;
- reaction_balance;
- chemical_equilibrium;
- projectile_motion;
- linear_kinematics;
- work_and_energy;
- linear_equation;
- base_conversion;
- truth_table;
- boolean_expression_truth_table;
- descriptive_statistics;
- frequency_table;
- pearson_correlation;
- market_equilibrium;
- price_elasticity.

Missing from this allowlist:
- knowledge_search;
- all 31 shared-helper IDs;
- kepler_orbital_period;
- text_profile;
- python_static_analysis;
- ohms_law;
- midi_pitch_frequency;
- probability_distribution;
- hypothesis_test;
- one_sample_t_test.

The exact API result for a successful subject capability is passed to EngineOutputValidator. If its name is absent from the allowlist, the validator returns blocked_invalid_output with "No validation contract exists for this capability."

Therefore some capabilities that are correctly registered and even routable by QuestionRouter are blocked before their result reaches the lesson generator.

### 4.1 Validation depth is uneven

The validator independently recomputes selected calculations:
- linear_kinematics;
- projectile_motion;
- work_and_energy;
- market_equilibrium;
- price_elasticity;
- great_circle_distance;
- base_conversion.

This is seven subject calculations.

Other allowlisted capabilities receive only bounded structure/finite-value checks and return needs_review with display_allowed=true.

This distinction is explicit in the validator's warning and should be preserved. Structural validation is not independent correctness.

---

## 5. Reachability matrix

| Capability group | Registered in GlobalCore | QuestionRouter | Explicit subject UI path | Output validator | Effective lesson-route state |
|---|---|---|---|---|---|
| 27 direct domain IDs | Yes | 22/27 | overwritten to domain_query when subject explicitly selected | 18/27 direct names supported | PARTIAL/INCONSISTENT |
| 31 shared-helper IDs | Yes | 0/31 | overwritten to domain_query | 0/31 | UNREACHABLE |
| domain_query | Yes, all 25 | Yes, all 25 | selected by explicit subject | Allowed | REACHABLE |
| knowledge_search | Yes, all 25 | Present for many subjects | overwritten by explicit subject | Not allowed | MAY BE BLOCKED |
| safe_arithmetic | separate global registry | route expression | independent of subject override | independent recompute | REACHABLE |
| symbolic_math | separate global registry | route equation | independent of subject override | substitution record | REACHABLE |
| graph_engine | separate global registry | route graph_expression | independent of subject override | structure/plot checks | REACHABLE |

Note: the output validator allowlist includes 18 direct IDs plus domain_query, while 9 direct IDs are missing.

---

## 6. Manifest drift and single-source-of-truth problem

The same capability contract is represented separately in:
- subject engine CapabilitySpec;
- capability_catalog;
- QuestionRouter._ENGINE_CONTRACTS;
- TaskPlanner capability plan;
- EngineOutputValidator._SUBJECT_ENGINE_CAPABILITIES;
- tests/test_engine_dependency_audit.py;
- tests/test_subject_engine_batch.py.

This duplication creates drift:
- a capability can be registered but not routable;
- a capability can be routable but blocked by validator;
- a helper can be in manifest but absent from route prompt;
- a new input schema can change without router contract update;
- output validation can remain stale after capability changes.

**Canonical direction:** one versioned capability manifest must declare:
- capability_id;
- subject;
- typed input schema;
- output schema;
- route intent/tags;
- payload grounding rules;
- validation strategy;
- oracle profile;
- execution class/resource policy;
- fallback behavior;
- release status.

QuestionRouter may propose a capability ID and input values, but deterministic code must select only from the manifest. TaskPlanner and EngineOutputValidator must consume the same manifest version/hash. No independent hard-coded lists.

---

## 7. Required correction sequence

### Stage A — reachability report
Generate a deterministic report for all 58 domain capabilities:
- registered;
- router reachable;
- explicit-subject route reachable;
- validator supported;
- oracle profile;
- tests;
- resource class;
- production status.

No implementation yet.

### Stage B — remove explicit-subject override bug
Preserve a valid router-selected direct capability when it belongs to the selected subject and its inputs are grounded. Fall back to domain_query only when no valid subject capability is selected.

### Stage C — add the 31 shared helper route contracts
For every helper, define exact required/optional fields, value provenance rules, intent and phrase tags, ambiguity/clarification conditions, validator profile and oracle profile.

Do not let the LLM invent missing values.

### Stage D — align output validation
Replace the hard-coded name allowlist with per-capability validation metadata:
- independently recomputed;
- independent oracle;
- structure-only needs_review;
- blocked/not-admitted.

Unknown validation profile must remain NOT_ADMITTED; it should not silently become display_allowed.

### Stage E — end-to-end tests
For every capability, test:
Question → route → selected subject → plan → GlobalCore execute → output validator → engine context → lesson response.

Test both automatic subject routing and explicit user-selected subject.

Verify the direct capability is not overwritten and unsupported helpers are not falsely reported as reachable.

---

## 8. Required tests

1. Explicit Physics selection plus a valid linear_kinematics question routes to linear_kinematics, not domain_query.
2. Explicit Chemistry selection plus a valid SMILES input routes to molecule_analysis.
3. Explicit Economics selection plus all market-equilibrium values routes to market_equilibrium.
4. Each of the 31 shared helper capabilities has an exact router contract and output-validation profile before being marked reachable.
5. All 27 direct IDs are represented in the router or explicitly marked non-routable.
6. All 58 capability IDs have a validator policy.
7. knowledge_search is either explicitly allowed with a source-output schema or removed as a duplicate alias.
8. Stale manifest hash rejects the plan.
9. Missing or ungrounded payload values cause clarification/fallback, never inference.
10. Unknown capability IDs cannot be planned or executed.
11. The test matrix proves every capability can reach its handler and validator.
12. needs_review results carry a learner-visible disclosure and cannot be described as independently verified.

---

## 9. Updated readiness state

| Area | Status |
|---|---|
| 25 subject engines registered | SOURCE_CONFIRMED |
| 58 domain capabilities registered | INVENTORY_CONFIRMED |
| 27 direct IDs in QuestionRouter | 22/27 |
| 31 shared helpers in QuestionRouter | 0/31 |
| Explicit subject selection preserves direct capability | NO — overwritten by domain_query |
| Output validator covers all 58 IDs | NO |
| Independent recomputation in output validator | 7 subject calculations + global arithmetic/symbolic |
| Capability catalogue hash bound into plan | IMPLEMENTED |
| Router/validator consume one canonical manifest | NO |
| All 58 reachable from lesson API | NOT ESTABLISHED |
| All 58 independently verified | NOT ESTABLISHED |
| Production admission | NOT APPROVED |

---

## 10. Batch exit decision

The lesson API is connected to GlobalCore through ExecutionOrchestrator, so the architecture is not completely disconnected. But the current routing and validation contracts prevent the full registered capability set from being reliably used.

The highest-priority issues are:
1. explicit subject selection overwrites direct engine capability with domain_query;
2. 31 shared helper capabilities are absent from QuestionRouter;
3. EngineOutputValidator blocks many direct and all shared helper capability names;
4. three separate hard-coded capability lists drift independently.

**Final status:** IN_RESEARCH / DRAFT. Before claiming that all 25 engines are operational for lesson generation, build one canonical capability contract and prove end-to-end reachability for every capability. No code, tests or deployment changes were made.
