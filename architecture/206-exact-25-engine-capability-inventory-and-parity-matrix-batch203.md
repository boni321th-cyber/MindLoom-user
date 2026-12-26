# Exact 25-Engine Capability Inventory & Parity Matrix

**Document ID:** MINDLOOM-ARCH-INVENTORY-206  
**Research batch:** 203  
**Status:** IN_RESEARCH / DRAFT — source inventory and coverage analysis only  
**Source baseline:** main HEAD 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443; source files unchanged from 56bb17cee4f6416a10aa33e1bd8664a921ac86aa.

## 1. Executive summary

The source inventory confirms:
- 25 dedicated subject engines;
- 50 inherited subject-scoped declarations (25 domain_query + 25 knowledge_search);
- 58 subject-specific declared capabilities;
- 108 effective subject-scoped declarations;
- 3 callable shared registry capabilities;
- 111 canonical capability identities total;
- 55 direct deterministic test cases;
- 3 declared capabilities absent from the 55-case direct execution matrix;
- 22 subject-specific capabilities explicitly listed in QuestionRouter contracts;
- 18 subject-specific IDs in EngineOutputValidator's allowlist;
- only 16 capability IDs are in both the explicit router set and validator allowlist.

These counts measure different layers and must not be conflated. The direct test matrix bypasses the router/planner/orchestrator/validator pipeline. The 58 declarations do not mean 58 are end-to-end callable from a learner question.

## 2. Exact 58-capability inventory

### 2.1 Existing 14 engine modules — 27 declarations

| Subject | Declared capabilities | Count |
|---|---|---:|
| Astronomy | kepler_orbital_period | 1 |
| Bangla | text_profile | 1 |
| Biology | dna_sequence_analysis | 1 |
| Chemistry | molecule_analysis; reaction_balance; chemical_equilibrium | 3 |
| Economics | market_equilibrium; price_elasticity | 2 |
| Electronics | ohms_law | 1 |
| English | text_profile | 1 |
| Geography | great_circle_distance; spherical_polygon_area | 2 |
| ICT | base_conversion; truth_table; boolean_expression_truth_table | 3 |
| Mathematics | linear_equation | 1 |
| Music | midi_pitch_frequency | 1 |
| Physics | projectile_motion; linear_kinematics; work_and_energy | 3 |
| Statistics | descriptive_statistics; frequency_table; pearson_correlation; probability_distribution; hypothesis_test; one_sample_t_test | 6 |
| Computer Science | python_static_analysis | 1 |
| **Subtotal** | | **27** |

### 2.2 Eleven shared-registration subject modules — 31 declarations

These 11 engines inherit SourceGroundedSubjectEngine and call register_discipline_capabilities. The registration function defines the following actual callable handlers:

| Subject | Declared capabilities | Count |
|---|---|---:|
| Accounting & Finance | financial_ratios; straight_line_depreciation; cash_conversion_cycle | 3 |
| Arts & Design | color_contrast; hsl_color_harmony; palette_contrast_audit | 3 |
| Business Management | break_even_analysis; unit_economics; discounted_cash_flow; inventory_turnover | 4 |
| Engineering | axial_member_analysis; simply_supported_beam_center_load; thermal_expansion | 3 |
| Health & Sports Science | session_training_load; weekly_training_load_summary | 2 |
| History | chronology_audit; timeline_interval_analysis | 2 |
| Law | legal_citation_completeness; irac_structure_check | 2 |
| Philosophy & Ethics | argument_structure; propositional_truth_table; propositional_argument_validity | 3 |
| Political Science | dhondt_seat_allocation; largest_remainder_allocation; voter_turnout | 3 |
| Psychology | likert_scale_score; cronbach_alpha; z_score_standardization | 3 |
| Sociology & Anthropology | categorical_crosstab; shannon_diversity; gini_coefficient | 3 |
| **Subtotal** | | **31** |

### 2.3 Total
27 + 31 = **58 subject-specific capability declarations**.

The three shared registry callables safe_arithmetic, symbolic_math and graph_engine are not included in this 58 count. Global AI contexts general/science are not extra subject engines.

## 3. Direct execution matrix: 55/58

tests/test_subject_engine_capability_matrix.py explicitly asserts 55 cases and calls GlobalCore.route directly.

The three declarations missing from that matrix are:
1. Chemistry molecule_analysis;
2. Chemistry chemical_equilibrium;
3. Statistics one_sample_t_test.

The test matrix includes Statistics hypothesis_test, which is a separate capability ID from one_sample_t_test. Do not treat those names as aliases without a documented compatibility decision.

Coverage status:
- 55/58 declarations have at least one direct deterministic execution case in this matrix;
- 3/58 declarations lack a direct case;
- none of the 55 cases by itself proves independent correctness, full boundary coverage or integrated routeability.

## 4. QuestionRouter parity

QuestionRouter maintains _ENGINE_CONTRACTS separately from engine manifests.

The current explicit subject-specific capability set contains 22 IDs:
- Mathematics: linear_equation;
- Physics: projectile_motion, linear_kinematics, work_and_energy;
- Chemistry: molecule_analysis, reaction_balance, chemical_equilibrium;
- Biology: dna_sequence_analysis;
- Geography: great_circle_distance, spherical_polygon_area;
- ICT: base_conversion, truth_table, boolean_expression_truth_table;
- Economics: market_equilibrium, price_elasticity;
- Statistics: descriptive_statistics, one_sample_t_test;
- Electronics: ohms_law;
- Astronomy: kepler_orbital_period;
- English: text_profile;
- Bangla: text_profile;
- Music: midi_pitch_frequency.

The following 36 of 58 declared IDs are not exposed as explicit subject capability choices:
- Computer Science: python_static_analysis;
- Statistics: frequency_table, pearson_correlation, probability_distribution, hypothesis_test;
- all 31 capabilities registered for the eleven shared-registration subject modules.

This is not a recommendation to make all 36 LLM-selectable. Some structured-input operations should use a validated form or clarification flow, not unreliable free-text extraction. Each capability must be explicitly classified as LLM-selectable, structured-input-only, internal-only, or blocked.

The router does include domain_query and knowledge_search routes for many/all domains. Those are general source/lesson paths, not equivalent to the 58 deterministic calculation/tool capabilities.

## 5. Validator parity

EngineOutputValidator's _SUBJECT_ENGINE_CAPABILITIES contains 19 entries:
- domain_query;
- 18 subject-specific capability IDs.

The 18 subject-specific IDs overlap the explicit QuestionRouter capability set in 16 IDs. The validator allowlist omits six router-exposed IDs:
- Electronics ohms_law;
- Astronomy kepler_orbital_period;
- English text_profile;
- Bangla text_profile;
- Music midi_pitch_frequency;
- Statistics one_sample_t_test.

The exact 16-ID intersection is:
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

The two validator-only subject IDs are:
- frequency_table;
- pearson_correlation.

Validator allowlist entries that are not subject-specific (domain_query) must not be counted toward the 58.

The remaining 40 subject declarations have no explicit entry in this subject validator allowlist. Some may be validated by future generic schema or specialist policy, but no such complete manifest-derived policy exists today. They must not silently inherit a permissive policy.

## 6. Integrated parity table

| Layer | Count | Meaning |
|---|---:|---|
| Subject engines | 25 | Dedicated engine factories |
| Subject capability declarations | 58 | Manifest declarations |
| Direct deterministic test cases | 55 | Sample execution through GlobalCore.route |
| Missing direct matrix cases | 3 | Two Chemistry + one Statistics |
| Explicit router capability IDs | 22 | LLM-selectable subject capability entries |
| Validator subject allowlist IDs | 18 | Explicit subject allowlist entries |
| Router-validator intersection | 16 | IDs present in both |
| Router not explicit | 36 | 58 declarations minus 22 router entries |
| Validator not explicit | 40 | 58 declarations minus 18 validator entries |

Do not use these counts as release pass rates. A capability can be declared and directly tested but still not be available through the learner-facing orchestrator.

## 7. Required capability disposition for all 58

Before implementation, assign each ID exactly one initial routing disposition:
- **LLM_SELECTABLE:** fields can be safely extracted from a natural-language prompt and checked against source text;
- **STRUCTURED_INPUT_ONLY:** requires an explicit schema-driven form or structured payload; LLM may explain fields but may not invent values;
- **INTERNAL_ONLY:** used by another trusted capability or orchestration path, not selected directly by learner text;
- **BLOCKED:** incomplete schema, missing assurance, resource risk or policy gap.

Do not auto-classify all capabilities as LLM_SELECTABLE. Examples:
- molecule_analysis requires a chemical SMILES input and syntax/domain validation;
- chemical_equilibrium needs a structured composition/mechanism and thermodynamic assumptions;
- python_static_analysis accepts code and needs a secure parser/resource envelope;
- financial ratios require period-aligned financial values and unit/currency metadata;
- legal citation completeness needs jurisdiction-specific fields but does not verify legal authority;
- health/sports metrics are descriptive only and must not become diagnosis or individualized prescriptions;
- chronology_audit sorts supplied dates but does not verify historical truth.

## 8. Immediate parity blockers

1. Router policy is duplicated and stale relative to engine declarations.
2. Validator policy is duplicated and incomplete.
3. Capability schemas are field-name lists, not typed JSON Schemas.
4. Subject output schemas are undeclared.
5. Resource profiles are unmeasured and timeouts are not enforced by the catalogue.
6. The 55-case test matrix does not exercise the complete orchestration pipeline.
7. The 3 missing direct tests have no coverage proof.
8. The 11 shared-registration engines use one common registration function, so an accidental change to that function can affect all 31 declarations; require per-subject manifest snapshot tests.
9. Capability IDs are currently unqualified strings at execution time; subject scope must be bound and checked to prevent cross-subject ambiguity.
10. The catalogue's manifest hash does not include separate router/validator policy versions because those remain hardcoded elsewhere.

## 9. Required next work

Batch 204 should define and document the exact routing disposition for each of the 58 IDs, including:
- full input fields, types, units, bounds and structured nested-object schemas;
- output schema and result invariants;
- LLM extraction safety vs structured-form-only decision;
- validator/oracle requirements;
- resource class and hard limits;
- rights/privacy and risk/assurance class;
- direct test and integrated orchestration test status.

Then Batch 205 should design the end-to-end test harness and migration order. No source changes before explicit owner approval.

## 10. Evidence and limitations

Source evidence:
- GlobalCore defines the 25 engine factories and manifest-only path.
- Each of the 14 earlier engine modules declares its own capability specs.
- Eleven later engine modules call register_discipline_capabilities; the shared registration map contains 31 handlers.
- tests/test_subject_engine_capability_matrix.py asserts 55 direct cases.
- QuestionRouter's _ENGINE_CONTRACTS and _ALLOWED_SUBJECTS are handwritten.
- EngineOutputValidator's _SUBJECT_ENGINE_CAPABILITIES is handwritten.

This is a static source inventory plus existing test-source inspection. The matrix was not executed in this research batch. Do not claim a fresh test run or live production behavior.

**Status remains IN_RESEARCH / DRAFT.** No source code, test, dependency, database, migration, merge or deployment changed.

**Next:** Batch 204 — capability-by-capability routing disposition and schema/assurance requirements for all 58 declarations.


## Correction — complete effective manifest scope (Batch 206)

This document's 58 count is the **58 domain-specific declarations only**. Every one of the 25 engines inherits `domain_query` and `knowledge_search` from `SourceGroundedSubjectEngine`, adding 50 subject-scoped declarations. The complete effective subject manifest therefore contains 108 declarations (50 inherited + 58 domain-specific). The 55 direct test cases still cover only 55 of the 58 domain-specific capabilities; they do not cover the 50 inherited generic capabilities. The catalogue qualifies subject IDs as `subject:capability`, and shared IDs as `shared:name`. See Document 209 for the full correction and cross-layer counts.
