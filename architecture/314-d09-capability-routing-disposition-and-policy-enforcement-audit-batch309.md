# D-09 Capability Routing Disposition Audit: LLM-Selectable, Structured-Input-Only, Internal and Blocked States — Batch 309

**Document ID:** MINDLOOM-ARCH-314  
**Research batch:** 309  
**Status:** IN_RESEARCH / DRAFT — disposition/source parity audit; no policy enforcement changes  
**Application baseline:** main 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Parent:** Documents 207, 238, 266, 304–308

---

## 1. Executive result

The 58-row disposition register contains:
- 8 LLM_SELECTABLE (LS);
- 45 STRUCTURED_INPUT_ONLY (SIO);
- 5 BLOCKED;
- 0 INTERNAL_ONLY assignments.

The current runtime does not carry or enforce these dispositions as a canonical policy field.

Source findings:
1. QuestionRouter exposes 21 unique non-retrieval capability IDs (plus domain_query and knowledge_search) in its manually maintained _ENGINE_CONTRACTS.
2. It exposes 5 of the 8 LS subject-capability rows: Bangla text_profile, English text_profile, ICT base_conversion, Mathematics linear_equation and Music midi_pitch_frequency.
3. Three LS rows are not exposed in the router: Arts & Design color_contrast, Arts & Design hsl_color_harmony and History timeline_interval_analysis.
4. The router exposes 16 SIO capability IDs through free-text model extraction, despite the register defining SIO as requiring typed, validated structured input.
5. Most critically, chemical_equilibrium is BLOCKED in the register but is present in the chemistry router contract, present in the validator allowlist, and accepted by the planner because the planner checks declaration membership rather than disposition.
6. The output validator allowlist has 19 entries; it omits several router-exposed capabilities, including text_profile, midi_pitch_frequency and one_sample_t_test. A handler can execute before its successful output is rejected by the validator.
7. The 58-row disposition register does not explicitly classify the inherited domain_query/knowledge_search declarations identified in Batch 303, nor the three global shared tools.

**D-09 conclusion:** the proposed disposition model is not currently implemented as an enforceable policy. There is a direct route exposure for a BLOCKED capability and an untyped free-text path for SIO capabilities. D-09 remains PENDING.

## 2. Source and evidence baseline

Main branch verified at:
- commit 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443;
- tree 60c7a46e0a10fffacf5b85f347ea25ff51f5c875.

Inspected:
- Document 207 — 58-capability disposition register;
- src/engines/question_router.py — blob SHA 73ffaa5a51ca28481b00d205ad241b0b1187cf4b;
- src/engines/output_validator.py — blob SHA 8801dbb55406bb51b5f92f52933346db778960a6;
- src/engines/capability_catalog.py — blob SHA fec7fbb5365bc224d9609f020cc9f830e32f90c7;
- src/engines/task_planner.py — blob SHA c0eaedb5f42f33ab292735fbf6defce3f5169e42;
- src/engines/execution_orchestrator.py — fetched from main during this audit;
- src/engines/source_grounded_subject_engine.py — blob SHA a6217f1daee10fbfa3767d2348fb65d12e329a9f.

No handler, router, planner, orchestrator or test was executed.

## 3. Disposition register count

Document 207 classifies 58 subject-specific capability rows:

| Disposition | Count | Meaning |
|---|---:|---|
| LLM_SELECTABLE | 8 | Free-text selection only when all required values are explicitly grounded |
| STRUCTURED_INPUT_ONLY | 45 | Typed, validated structured payload/form required; model may explain fields but must not invent values |
| INTERNAL_ONLY | 0 | No public declaration was assigned this state |
| BLOCKED | 5 | No execution offer until schema, assurance, safety, rights or resource evidence exists |
| **Total** | **58** | Subject-specific rows in Document 207 |

The disposition table is a proposed policy register, not proof that runtime code implements it.

## 4. LLM_SELECTABLE parity

The 8 LS rows are:

| Subject | Capability | In QuestionRouter? | In output validator? |
|---|---|---:|---:|
| Bangla | text_profile | yes | no |
| English | text_profile | yes | no |
| ICT | base_conversion | yes | yes |
| Mathematics | linear_equation | yes | yes |
| Music | midi_pitch_frequency | yes | no |
| Arts & Design | color_contrast | no | no |
| Arts & Design | hsl_color_harmony | no | no |
| History | timeline_interval_analysis | no | no |

The router contains text_profile once in each subject contract but the unique capability string is shared. The subject-qualified identity must remain distinct after D-03 is resolved.

Three LS rows are not selectable through the current router contract. Three router-exposed LS rows are missing from the validator allowlist. Only base_conversion and linear_equation are present in both router and validator.

This is not a reason to add all eight to the allowlist automatically. Their input/output schemas, handler correctness and assurance gates must be reviewed first.

## 5. SIO capabilities currently exposed through the router

The current QuestionRouter contract exposes these 16 unique SIO capability IDs:
- projectile_motion;
- linear_kinematics;
- work_and_energy;
- molecule_analysis;
- reaction_balance;
- dna_sequence_analysis;
- great_circle_distance;
- spherical_polygon_area;
- truth_table;
- boolean_expression_truth_table;
- market_equilibrium;
- price_elasticity;
- descriptive_statistics;
- one_sample_t_test;
- ohms_law;
- kepler_orbital_period.

The router asks the LLM to extract these values from free-text questions. It verifies:
- required/optional field names;
- every payload value appears in the question;
- repeated numeric literals are not reused beyond their count;
- ungrounded values cause capability/payload clearing.

However, this is not the typed structured-input contract defined for SIO:
- CapabilitySpec.required_fields contains only field names;
- there are no capability-specific Pydantic input models (Batch 302);
- QuestionRouter's tuple contract stores only required and optional key sets, not types, units, ranges or cross-field constraints;
- payload is an ordinary dict produced by an LLM;
- handler validation is separate and inconsistent across capabilities.

A grounded dict is not automatically a typed, validated form. The current router path therefore exceeds the proposed SIO selection boundary unless D-09 is redefined to permit model extraction into a schema-validated payload.

## 6. BLOCKED capability exposure

The 5 BLOCKED rows in Document 207 are:
- chemical_equilibrium;
- probability_distribution;
- hypothesis_test;
- python_static_analysis;
- weekly_training_load_summary.

Current router contract comparison:
- chemical_equilibrium: present in chemistry _ENGINE_CONTRACTS;
- probability_distribution: absent;
- hypothesis_test: absent;
- python_static_analysis: absent;
- weekly_training_load_summary: absent.

Current output validator comparison:
- chemical_equilibrium: present in _SUBJECT_ENGINE_CAPABILITIES;
- the other four blocked IDs: absent.

Current planner behavior:
- TaskPlanner checks whether a capability name appears in capability_catalog for the requested subject;
- it does not read a route disposition field;
- capability_catalog does not expose LLM_SELECTABLE/SIO/INTERNAL_ONLY/BLOCKED disposition;
- no BLOCKED policy gate is enforced by TaskPlanner or ExecutionOrchestrator.

Consequently, chemical_equilibrium is the direct high-priority conflict: it is marked BLOCKED in the proposed register but can be selected by the LLM contract and accepted by the planner's declaration-membership check. The output validator also recognizes it, so the normal successful execution path can reach the handler before generic output validation.

This is not a claim that every learner request will trigger it. It is proof that the policy is not enforced at the route-selection boundary.

## 7. Output validator coverage

The current _SUBJECT_ENGINE_CAPABILITIES allowlist contains 19 entries:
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

It omits router-exposed:
- text_profile;
- midi_pitch_frequency;
- one_sample_t_test;
- ohms_law;
- kepler_orbital_period.

It also omits knowledge_search (Batch 303).

Validator-only subject-specific IDs not present as explicit router choices:
- frequency_table;
- pearson_correlation.

The validator is not a route authorization system. Its allowlist is checked after the handler returns success. A missing validator entry can block output release after computation has already occurred; it does not prevent handler execution. Conversely, being present in the validator allowlist does not authorize a capability marked BLOCKED.

## 8. Inherited retrieval and global shared tools are outside the 58-row register

Batch 303 found domain_query and knowledge_search registered through SourceGroundedSubjectEngine:
- both bind to the same _search_knowledge handler;
- both use required field query;
- the router has domain_query for all 25 subjects and knowledge_search for 22;
- validator includes domain_query but not knowledge_search.

The 58-row Document 207 disposition table does not explicitly classify these inherited retrieval declarations. The three global shared tools also need explicit scope/disposition in the canonical register.

Before D-09 approval, the owner must decide whether:
- the 58 rows intentionally exclude common retrieval/global tools and these receive a separate shared capability policy; or
- the canonical disposition inventory must expand to include every executable capability identity visible in the catalog.

No count or policy is silently changed here.

## 9. Policy enforcement architecture required

If D-09 is approved, disposition must be first-class, versioned and enforced before execution.

Recommended enforcement chain:
1. Canonical contract registry stores scope, identity, disposition, schema refs, assurance profile, resource profile and lifecycle state.
2. QuestionRouter receives only the subset of capabilities whose disposition permits LLM selection.
3. SIO capabilities are not free-text selectable unless a typed schema validation stage is explicitly part of the route contract and the owner revises the policy wording.
4. BLOCKED and INTERNAL_ONLY capabilities never appear in model-visible selection contracts.
5. TaskPlanner rejects any capability whose disposition is not executable for the current caller/route context.
6. Runtime admission checks dependencies, risk, resource budget and authorization separately.
7. ExecutionOrchestrator rechecks the same immutable policy snapshot before dispatch.
8. EngineOutputValidator validates outputs but does not grant execution permission.
9. Reports preserve separate booleans/statuses for declared, selectable, schema-valid, admitted, executed, output-valid and independently verified.

A single enum is insufficient to represent all states if lifecycle and runtime readiness are mixed. Keep:
- route_disposition;
- declaration_state;
- dependency_readiness;
- runtime_admission;
- output_validation;
- assurance_status;
as separate fields.

## 10. Required policy transition matrix

| Disposition | Model-visible? | User input path | Planner behavior | Runtime behavior |
|---|---:|---|---|---|
| LLM_SELECTABLE | yes, with exact contract | question-grounded fields; all required values explicit | accept only after schema/grounding checks | execute only after admission and output policy |
| STRUCTURED_INPUT_ONLY | no free-text tool choice by default | typed form or separately validated structured payload | accept only validated schema instance | execute only after admission |
| INTERNAL_ONLY | no | trusted internal caller only | reject learner/model route | require explicit internal authorization |
| BLOCKED | no | none | reject before plan | never dispatch |

If the owner wants SIO to permit LLM extraction from a natural-language question, define a distinct intermediate state (for example MODEL_EXTRACTED_THEN_SCHEMA_VALIDATED) and require an actual typed schema validation step. Do not silently redefine SIO.

## 11. Required tests and evidence

- one policy test per all 58 disposition rows;
- no BLOCKED ID appears in LLM-visible contracts;
- no INTERNAL_ONLY ID appears in learner routes;
- every LS ID has a typed input schema, explicit grounding rule and output validator;
- SIO IDs cannot be selected by free-text router unless the owner explicitly approves the alternative extraction/validation contract;
- chemical_equilibrium blocked route is rejected before handler invocation;
- knowledge_search/domain_query scope and disposition are explicitly registered;
- global shared tools cannot be dispatched as subject-engine capabilities;
- route disposition, runtime admission and output validation are tested independently;
- policy snapshot changes invalidate stale plans;
- tests prove rejection happens before handler call, not merely after output validation;
- no test marks execution success as correctness proof.

No tests were added or run.

## 12. Findings

- DISP001 — 58-row disposition register is not represented in current CapabilitySpec/catalogue.
- DISP002 — router exposes 5 of 8 LS rows; 3 LS rows are not route-selectable.
- DISP003 — 3 router-exposed LS rows are absent from the output validator allowlist.
- DISP004 — 16 SIO capability IDs are exposed through free-text LLM payload extraction without typed capability schemas.
- DISP005 — chemical_equilibrium is BLOCKED in Document 207 but exposed by QuestionRouter and present in output validator.
- DISP006 — TaskPlanner checks declaration membership, not route disposition.
- DISP007 — output validator runs after handler success and cannot act as a pre-execution BLOCKED gate.
- DISP008 — inherited domain_query/knowledge_search declarations and three global shared tools are not explicitly classified in the 58-row disposition register.
- DISP009 — validator contains frequency_table and pearson_correlation although they are not explicit router choices.
- DISP010 — no canonical policy snapshot currently binds planner/orchestrator execution to disposition and assurance state.

## 13. Current status

- D-09: PENDING — disposition policy is a design proposal; runtime enforcement is absent and one BLOCKED route is exposed.
- D-01–D-14: PENDING.
- Architecture freeze: NOT APPROVED.
- PR0 implementation: NOT AUTHORIZED.
- No allowlist, disposition field, planner, validator, schema, test, source, API, merge or deployment changes.

## 14. Next batch

**Batch 310 — D-10 Validator Policy Source Audit: Structural Validation, Semantic Checks and Pre-Execution Authorization Boundary.**

- Inspect all 19 validator entries and their actual branch logic.
- Compare output checks with declared handler outputs and the 58 disposition register.
- Determine which checks are structural, deterministic recomputation, domain verification or merely presence checks.
- Define the boundary between pre-execution authorization and post-execution output validation.
- Documentation-only; no validator, policy, tests or source changes.
