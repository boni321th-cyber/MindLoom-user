# 118 — Canonical Capability Manifest & Generated Routing/Validation Contract

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 115  
**Document ID:** MINDLOOM-CANONICAL-CAPABILITY-MANIFEST-118  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — architecture contract design; no code changes  
**Repository:** boni321th-cyber/MindLoom-user  
**Source:** main 56bb17cee4f6416a10aa33e1bd8664a921ac86aa  
**Parents:** 06, 07, 08, 09, 13, 103, 116, 117  
**Scope:** define one authoritative versioned capability contract that generates router allowlists, task planning, output validation, dependency evidence and test coverage without hard-coded list drift.  
**Change type:** Documentation only. No application code, tests, dependencies, database, merge or deployment changed.

---

## 0. Executive conclusion

The current lesson route has three independent capability lists:
- registered engine manifests;
- QuestionRouter._ENGINE_CONTRACTS;
- EngineOutputValidator._SUBJECT_ENGINE_CAPABILITIES.

The Batch 114 matrix shows the consequences:
- 16 direct IDs appear in both router and validator;
- 6 direct IDs are router-only;
- 2 direct IDs are validator-only;
- 3 direct IDs are missing from both;
- all 31 shared helper IDs are missing from both;
- explicit non-general subject selection overwrites direct capability with domain_query.

The correction is not to manually add 42 more strings to two lists. That would create another round of drift.

**Recommendation:** one canonical, versioned Capability Contract Manifest (CCM) should be the only authority for capability identity, subject ownership, route eligibility, input/output schemas, validation strategy, oracle evidence, dependency requirements, execution class and admission state. Router, planner, validator, audit and tests should consume or be generated from that manifest.

A capability can be registered but not routable, routable but not validated, validated but not independently correct, or correct but not resource-admitted. These are separate states.

---

## 1. Canonical manifest structure

Each manifest document should include:

### 1.1 Global metadata
- manifest_schema_version;
- manifest_version;
- generated_at excluded from deterministic digest;
- repository_commit;
- target_runtime_profile;
- canonicalization_version;
- manifest_digest.

### 1.2 Capability identity
- capability_id (namespaced, stable);
- subject_id;
- display_name;
- description;
- capability_version;
- aliases/deprecated_ids;
- capability_kind (retrieval, deterministic_calculation, parser, analysis, external_io, content_transform).

### 1.3 Routing contract
- route_enabled;
- intent_tags;
- semantic_task_tags;
- accepted_question_patterns (examples, not regex authority);
- required_payload_fields;
- optional_payload_fields;
- ambiguity_conditions;
- clarification_policy;
- subject_selection_policy;
- risk_tier;
- route_priority.

### 1.4 Input/output contract
- input_schema_ref;
- input_schema_version;
- output_schema_ref;
- output_schema_version;
- unit/locale policy refs;
- maximum input bytes/characters/items;
- output byte/row limits;
- error schema;
- idempotency behavior.

### 1.5 Implementation binding
- adapter_id;
- implementation_ref;
- adapter_version;
- handler_digest;
- lazy_loader_id;
- execution_target (api_process, supervised_process, worker, external_service);
- package_requirements_ref;
- fallback_policy_ref.

### 1.6 Correctness contract
- validation_profile_id;
- oracle_profile_id;
- test_suite_refs;
- source/reference requirements;
- known limitations;
- supported input domain;
- independent verification state.

### 1.7 Runtime admission
- execution_class A–E;
- resource_profile_id;
- timeout_policy_id;
- cancellation_policy_id;
- concurrency_limit_id;
- dependency_readiness_state;
- target_image_evidence_ref;
- production_admission_state.

---

## 2. Separate capability lifecycle states

Do not expose one boolean is_available.

Suggested lifecycle:

1. DECLARED — capability appears in a subject manifest.
2. IMPLEMENTED — handler binding resolves to reviewed code.
3. SCHEMA_VALIDATED — input/output schema is complete.
4. ROUTABLE — router may select it and payload can be validated.
5. OUTPUT_VALIDATED — result has an approved validator policy.
6. ORACLE_VERIFIED — independent correctness corpus passes, where required.
7. DEPENDENCY_READY — required packages/native files are ready on target.
8. RESOURCE_MEASURED — CPU/RSS/latency/output profile is measured.
9. ADMITTED — runtime policy permits execution under current budget.
10. PRODUCTION_APPROVED — owner/reviewer accepts the evidence and release policy.

A capability may remain at an earlier state while other capabilities are admitted. Do not delay all 25 engines until every tool is ready, but do not call all 25 production-ready because their factories exist.

---

## 3. Generated consumers

### 3.1 QuestionRouter

QuestionRouter should not maintain a separate handwritten capability list.

Generate its allowed capability summaries from:
- route_enabled=true;
- complete input schema;
- clarification policy;
- validation profile exists;
- admission policy allows at least the intended execution mode.

The LLM may propose:
- subject_id;
- capability_id;
- raw payload values;
- missing-field/ambiguity notes.

The LLM may not:
- invent capability IDs;
- invent input field names;
- infer missing required values;
- choose an unapproved fallback;
- set execution class or resource limits.

A deterministic resolver checks the proposed ID against the manifest and selected subject.

### 3.2 Explicit subject selection

An explicit subject is a constraint, not a replacement capability.

Policy:
1. preserve the selected subject;
2. keep the router's candidate capability if it belongs to that subject and passes schema/route policy;
3. if no valid candidate exists, use domain_query as retrieval fallback;
4. if required values are missing, ask a targeted clarification or produce a conceptual lesson without claiming a calculation;
5. never overwrite a valid capability unconditionally.

### 3.3 TaskPlanner

TaskPlanner should consume:
- the exact manifest digest;
- selected capability;
- schema-validated payload;
- required global tools;
- dependency/readiness constraints;
- resource reservation requirement.

It should reject:
- unknown capability;
- stale manifest digest;
- invalid payload;
- capability not route-enabled;
- capability lacking an output-validation policy;
- capability not admitted for the current execution target.

### 3.4 EngineOutputValidator

Remove the separate name allowlist. Dispatch by validation_profile_id from the same manifest.

Validation strategies:
- INDEPENDENT_RECOMPUTE;
- EXACT_INVARIANT;
- DIMENSIONAL_CHECK;
- STRUCTURAL_ONLY_NEEDS_REVIEW;
- SOURCE_SUPPORT_REQUIRED;
- HUMAN_REVIEW_REQUIRED;
- NOT_ADMITTED.

A structural-only result must never be relabelled as independently verified. A missing validation profile is NOT_ADMITTED, not a runtime guess.

### 3.5 Dependency audit and tests

Generate from the same manifest:
- dependency readiness inventory;
- package group matrix;
- handler binding report;
- route reachability matrix;
- validator coverage matrix;
- oracle coverage matrix;
- test-reference map;
- runtime resource status;
- production admission report.

Static test references and runtime pass results must remain separate fields.

---

## 4. Deterministic manifest digest

The manifest digest should be reproducible:
- canonical JSON serialization;
- UTF-8;
- stable key ordering;
- normalized strings;
- arrays sorted only when order is semantically irrelevant;
- explicit manifest schema version;
- exclude timestamps, environment secrets and measured runtime counters;
- include capability/schema/adapter/validation profile versions.

The route and plan must carry:
- manifest_version;
- manifest_digest;
- capability_id;
- capability_version;
- schema versions.

Execution rejects stale or mismatched digest/version.

Do not hash Python callable repr(), memory address or bytecode introspection as the canonical capability identity. Use explicit implementation_ref and reviewed source digest.

---

## 5. Mapping the current 58 capabilities

### 5.1 First 16 overlapping direct capabilities

These are the first candidates for a safe end-to-end slice because both router and validator already know their names:
- linear_equation;
- projectile_motion;
- linear_kinematics;
- work_and_energy;
- molecule_analysis;
- reaction_balance;
- chemical_equilibrium;
- dna_sequence_analysis;
- great_circle_distance;
- spherical_polygon_area;
- base_conversion;
- truth_table;
- boolean_expression_truth_table;
- descriptive_statistics;
- market_equilibrium;
- price_elasticity.

This does not mean they are all independently verified or production-admitted. Each needs schema/oracle/resource evidence.

### 5.2 Six router-only direct capabilities

Need validation profiles or explicit NOT_ADMITTED:
- kepler_orbital_period;
- Bangla text_profile;
- English text_profile;
- ohms_law;
- midi_pitch_frequency;
- one_sample_t_test.

### 5.3 Two validator-only direct capabilities

Need route contract or explicit non-routable classification:
- frequency_table;
- pearson_correlation.

### 5.4 Three missing from both

Need schema, route, validator and oracle design:
- python_static_analysis;
- probability_distribution;
- hypothesis_test.

### 5.5 Thirty-one shared helpers

Need route/validation metadata for every helper:
- financial ratios, depreciation, cash conversion cycle;
- color contrast, HSL harmony, palette audit;
- break-even, unit economics, discounted cash flow, inventory turnover;
- axial member, beam, thermal expansion;
- training load and weekly summary;
- chronology and timeline;
- legal citation and IRAC;
- argument structure and propositional logic;
- D'Hondt, largest remainder, turnout;
- Likert, Cronbach alpha, z-score;
- crosstab, Shannon diversity and Gini coefficient.

Do not enable all 31 just to fill the route table. Each capability must pass schema, semantic-input, validator and resource gates.

---

## 6. Retrieval alias policy

domain_query and knowledge_search currently use the same _search_knowledge handler within each subject engine.

Recommended:
- designate knowledge_search as the canonical retrieval capability;
- keep domain_query as a deprecated alias if external clients require it;
- or give domain_query genuinely different query-planning semantics.

Manifest should include:
- alias_of;
- deprecated_since;
- replacement_capability;
- compatibility_until.

Only the canonical implementation counts as one retrieval behavior. Do not count two names as two independent algorithms.

---

## 7. Safe staged migration

### Stage 0 — report-only
- build CCM from current CapabilitySpec manifests;
- cross-check against router and validator lists;
- emit differences;
- do not change runtime behavior.

### Stage 1 — metadata-only
- add explicit adapter_id/implementation_ref;
- add input/output schema refs;
- add route and validation profile IDs;
- keep existing routes unchanged.

### Stage 2 — generated contracts
- generate router capability list;
- generate validator dispatch table;
- remove duplicated handwritten lists only after parity tests pass.

### Stage 3 — fix explicit-subject override
- preserve valid subject-specific capability;
- test both explicit and automatic subject selection.

### Stage 4 — activate capability cohorts
- first 16 overlap group;
- six router-only;
- two validator-only;
- three neither;
- 31 shared helpers.

For each cohort:
- schema;
- independent oracle;
- dependency readiness;
- resource profile;
- end-to-end test;
- owner release approval.

### Stage 5 — remove legacy lists
Only after generated contract and rollback path are proven.

---

## 8. Required CI and acceptance tests

1. Manifest includes exactly 25 canonical subjects.
2. Every one of the 58 domain capability IDs appears exactly once in its owning subject manifest.
3. Alias declarations do not count as independent implementations.
4. Every route-enabled capability has complete input schema.
5. Every route-enabled capability has an output validation profile.
6. Every capability with a validation profile has a test strategy.
7. Required oracle profile exists for every deterministic correctness claim.
8. Router generated list equals manifest route-enabled set.
9. Validator generated list equals manifest validation-profile set.
10. Explicit subject selection preserves a valid router capability.
11. Missing required input triggers clarification/fallback.
12. LLM cannot select unregistered capability or unknown fields.
13. Manifest digest mismatch rejects stale plan.
14. Static test reference cannot set test_passed=true.
15. Oracle test pass cannot set resource_measured=true.
16. Dependency import pass cannot set production_approved=true.
17. Unknown validation profile is NOT_ADMITTED.
18. Rollback can restore the previous route behavior without changing capability IDs.

---

## 9. Risks and trade-offs

- A manifest that becomes a large hand-maintained YAML file can become another source of drift. Keep metadata close to CapabilitySpec and generate canonical serialized output.
- A schema registry can become too abstract. Use a small number of reusable primitives and domain-specific schemas only where necessary.
- LLM route suggestions can be nondeterministic. The final resolver must be deterministic and validate all payload values.
- Making every capability routable immediately can increase wrong tool calls. Enable only after input schema, validator and oracle policy exist.
- One manifest does not replace independent oracles; it only binds the evidence to the capability.
- One manifest does not replace resource measurements or runtime admission.
- Shared helper code should remain shared; do not duplicate 31 implementations into 11 engine files.

---

## 10. Readiness state

| Concern | Current main | Proposed CCM |
|---|---|---|
| Engine registration | manifests | manifest registration |
| Router allowlist | separate hard-coded dict | generated from route policy |
| Task plan | catalogue hash | same CCM digest |
| Output validator | separate hard-coded set | generated validation dispatch |
| Adapter identity | bytecode heuristic | explicit stable reference |
| Input schema | required field names | versioned typed schema |
| Output schema | partial handler checks | versioned schema |
| Oracle | partial hand-coded recompute | oracle profile reference |
| Dependency | static package map | adapter-scoped requirement contract |
| Resource | unmeasured/partial | resource profile + admission state |
| Tests | static references and separate suites | generated coverage map + real oracle suites |
| Production status | mixed/incomplete | explicit state machine |

**Final status:** IN_RESEARCH / DRAFT. A canonical capability manifest is the correct architectural response to the 58-capability reachability mismatch. It should be introduced report-only, then generate router/planner/validator contracts, and only then enable each capability cohort.
