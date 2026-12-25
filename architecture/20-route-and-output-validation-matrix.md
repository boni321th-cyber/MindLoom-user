# 20 — Canonical 58-Capability Route & Output-Validation Contract Matrix

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** Route Contract Coverage Reconciliation  
**Document ID:** MINDLOOM-ROUTE-CONTRACT-MATRIX-020  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — source-grounded matrix; no routes or validators changed  
**Parent documents:** 00–19 architecture documents  
**Repository:** boni321th-cyber/MindLoom-user  
**Branch:** docs/mindloom-architecture-plan  
**Scope:** all 58 domain capability IDs, their current required input keys, QuestionRouter reachability, TaskPlanner declaration handling, EngineOutputValidator acceptance, validation strength and test evidence. Also covers the 50 inherited retrieval declarations.  
**Change type:** Documentation only. No application code, dependency, test, database, merge or deployment changed.

---

## 0. Executive result

This matrix reconciles the current declarations and the learner-facing API route:

- 58 domain capability IDs = 27 direct + 31 shared helpers.
- QuestionRouter lists 22 direct domain-calculation capability IDs.
- EngineOutputValidator accepts 18 direct IDs plus domain_query.
- Only 16 of the 58 domain capability IDs are both routeable and output-allowlisted.
- Six direct IDs are routeable but blocked by EngineOutputValidator.
- Five direct IDs are absent from QuestionRouter.
- All 31 shared-helper IDs are absent from QuestionRouter and EngineOutputValidator.
- Of 50 inherited retrieval declarations, all 25 domain_query IDs are routeable/allowlisted; 22 knowledge_search IDs are routeable but not allowlisted; three knowledge_search IDs are absent from QuestionRouter.
- A user-selected subject currently causes api/index.py to replace the selected engine capability with domain_query.
- No full ExecutionOrchestrator integration test was found in the inspected tests tree.

These are current source-path classifications, not production-readiness scores.

---

## 1. Classification vocabulary

| Class | Meaning |
|---|---|
| ROUTE+VALIDATE | Capability name exists in QuestionRouter and EngineOutputValidator allowlist |
| ROUTE+BLOCKED | QuestionRouter can select it, but EngineOutputValidator blocks it as unsupported |
| NOT_ROUTED | Capability is declared in Subject Engine manifest but absent from QuestionRouter contract |
| SHARED_NOT_ROUTED | Shared helper exists in subject manifest but has no QuestionRouter route contract |
| RETRIEVAL_ROUTE+VALIDATE | Retrieval capability is routeable and accepted by validator |
| RETRIEVAL_ROUTE+BLOCKED | Retrieval capability is routeable but absent from validator |
| RETRIEVAL_NOT_ROUTED | Retrieval capability is declared in catalogue but absent from QuestionRouter contract |

Validation strength:
- RECOMPUTED_INTERNAL — validator independently recomputes a bounded result from original input in a separate code path; useful cross-check, not an external oracle.
- STRUCTURE_ONLY — checks bounded output structure/finite values; does not establish truth.
- SYMBOLIC_SHAPE — checks solution/verification-record structure; does not prove the solver result independently.
- BLOCKED — not accepted into lesson context.
- NO_VALIDATOR_ROUTE — no matching route contract exists.

---

## 2. All 27 direct capability rows

| # | Canonical capability | Required input keys from declaration/handler | QuestionRouter | EngineOutputValidator | Current validation strength | Existing test reference |
|---:|---|---|---|---|---|---|
| 1 | astronomy:kepler_orbital_period | semi_major_axis_au, central_mass_solar | ROUTE | BLOCKED | BLOCKED — missing validator allowlist entry | test_subject_engine_batch Kepler test; common matrix |
| 2 | bangla:text_profile | text | ROUTE | BLOCKED | BLOCKED — missing validator allowlist entry | test_subject_engine_batch Bangla test; common matrix |
| 3 | biology:dna_sequence_analysis | sequence | ROUTE | ACCEPT | STRUCTURE_ONLY | test_engine_edge_cases biology tests; common matrix |
| 4 | chemistry:molecule_analysis | smiles | ROUTE | ACCEPT | STRUCTURE_ONLY | No dedicated capability test in targeted audit; not in common 55 matrix |
| 5 | chemistry:reaction_balance | reactants, products | ROUTE | ACCEPT | STRUCTURE_ONLY | Common matrix smoke-only; no independent atom recount test mapped |
| 6 | chemistry:chemical_equilibrium | temperature_k, pressure_atm, composition; optional mechanism | ROUTE | ACCEPT | STRUCTURE_ONLY | No dedicated capability test in targeted audit; not in common 55 matrix |
| 7 | computer_science:python_static_analysis | code | NOT_ROUTED | BLOCKED | NO_VALIDATOR_ROUTE | test_python_static_analysis tests; direct common matrix reference |
| 8 | economics:market_equilibrium | demand_intercept, demand_slope, supply_intercept, supply_slope | ROUTE | ACCEPT | RECOMPUTED_INTERNAL | Common matrix; output-validator numeric recomputation test |
| 9 | economics:price_elasticity | quantity_initial, quantity_final, price_initial, price_final | ROUTE | ACCEPT | RECOMPUTED_INTERNAL | Common matrix; no dedicated end-to-end API route test |
| 10 | electronics:ohms_law | voltage_v, current_a, resistance_ohm | ROUTE | BLOCKED | BLOCKED — missing validator allowlist entry | test_subject_engine_batch Ohm's law; edge cases; common matrix |
| 11 | english:text_profile | text | ROUTE | BLOCKED | BLOCKED — missing validator allowlist entry | test_subject_engine_batch English test; edge case; common matrix |
| 12 | geography:great_circle_distance | lat1, lon1, lat2, lon2 | ROUTE | ACCEPT | RECOMPUTED_INTERNAL | test_geography_engine success-only; common matrix; output-validator recomputation |
| 13 | geography:spherical_polygon_area | coordinates | ROUTE | ACCEPT | STRUCTURE_ONLY | test_geography_engine success-only; common matrix |
| 14 | ict:base_conversion | value, source_base, target_base | ROUTE | ACCEPT | RECOMPUTED_INTERNAL | Common matrix; output-validator recomputation |
| 15 | ict:truth_table | operator | ROUTE | ACCEPT | STRUCTURE_ONLY | Common matrix smoke-only |
| 16 | ict:boolean_expression_truth_table | expression | ROUTE | ACCEPT | STRUCTURE_ONLY | test_engine_input_contracts; common matrix |
| 17 | mathematics:linear_equation | equation | ROUTE | ACCEPT | SYMBOLIC_SHAPE | test_engine_input_contracts; test_symbolic_math_executor; common matrix |
| 18 | music:midi_pitch_frequency | midi_note; optional concert_a_hz | ROUTE | BLOCKED | BLOCKED — missing validator allowlist entry | test_subject_engine_batch Music test; edge cases; common matrix |
| 19 | physics:projectile_motion | speed_m_s, angle_deg; optional gravity_m_s2, initial_height_m | ROUTE | ACCEPT | RECOMPUTED_INTERNAL | Common matrix; output-validator recomputation test |
| 20 | physics:linear_kinematics | initial_velocity_m_s, acceleration_m_s2, time_s | ROUTE | ACCEPT | RECOMPUTED_INTERNAL | Common matrix; output-validator recomputation test |
| 21 | physics:work_and_energy | force_n, displacement_m, mass_kg, speed_m_s; optional angle_deg | ROUTE | ACCEPT | RECOMPUTED_INTERNAL | Common matrix; output-validator recomputation test |
| 22 | statistics:descriptive_statistics | values | ROUTE | ACCEPT | STRUCTURE_ONLY | Common matrix smoke-only |
| 23 | statistics:frequency_table | values | NOT_ROUTED | ACCEPT | STRUCTURE_ONLY if called internally | Common matrix smoke-only |
| 24 | statistics:pearson_correlation | x, y | NOT_ROUTED | ACCEPT | STRUCTURE_ONLY if called internally | Common matrix smoke-only |
| 25 | statistics:probability_distribution | distribution; operation, parameters and operation-specific arguments | NOT_ROUTED | BLOCKED | BLOCKED — missing validator allowlist entry | test_statistics_probability; common matrix |
| 26 | statistics:hypothesis_test | test; test-specific samples/groups/counts | NOT_ROUTED | BLOCKED | BLOCKED — missing validator allowlist entry | test_statistics_probability; common matrix |
| 27 | statistics:one_sample_t_test | values, population_mean; optional alternative, confidence_level | ROUTE | BLOCKED | BLOCKED — missing validator allowlist entry | test_subject_engine_batch one-sample t-test |

### 2.1 Route/validator overlap

- ROUTE+VALIDATE: 16
- ROUTE+BLOCKED: 6
- NOT_ROUTED and validator blocked: python_static_analysis, probability_distribution, hypothesis_test (3)
- NOT_ROUTED but validator allowlisted: frequency_table, pearson_correlation (2)

The five NOT_ROUTED direct IDs are the same set listed in document 19.

---

## 3. All 31 shared-helper capability rows

All shared helpers are declared in subject manifests and mapped to functions in cross_discipline_capabilities.py. None is listed in QuestionRouter's current direct calculation contract map. None is listed in EngineOutputValidator's subject allowlist.

| # | Canonical capability | Required top-level input keys | QuestionRouter | EngineOutputValidator | Existing test reference |
|---:|---|---|---|---|---|
| 28 | accounting_finance:financial_ratios | current_assets, current_liabilities, total_liabilities, total_equity, revenue, cost_of_goods_sold, operating_income, net_income | SHARED_NOT_ROUTED | BLOCKED | test_cross_discipline_capabilities dedicated tests |
| 29 | accounting_finance:straight_line_depreciation | asset_cost, salvage_value, useful_life_years | SHARED_NOT_ROUTED | BLOCKED | test_straight_line_depreciation_reference_and_boundaries |
| 30 | accounting_finance:cash_conversion_cycle | net_credit_sales, cost_of_goods_sold, average_receivables, average_inventory, average_payables | SHARED_NOT_ROUTED | BLOCKED | test_cash_conversion_cycle_reference_and_invalid_denominators |
| 31 | arts_design:color_contrast | foreground, background | SHARED_NOT_ROUTED | BLOCKED | test_wcag_contrast_known_values_and_invalid_hex |
| 32 | arts_design:hsl_color_harmony | color | SHARED_NOT_ROUTED | BLOCKED | test_hsl_harmony_reference_and_wcag_large_text |
| 33 | arts_design:palette_contrast_audit | foregrounds, background | SHARED_NOT_ROUTED | BLOCKED | test_palette_contrast_audit_checks_each_foreground |
| 34 | business_management:break_even_analysis | fixed_cost, price_per_unit, variable_cost_per_unit | SHARED_NOT_ROUTED | BLOCKED | test_break_even_and_unit_economics |
| 35 | business_management:unit_economics | acquisition_spend, new_customers, monthly_revenue_per_customer, monthly_variable_cost_per_customer, monthly_customer_churn_rate | SHARED_NOT_ROUTED | BLOCKED | test_break_even_and_unit_economics; zero-churn test |
| 36 | business_management:discounted_cash_flow | initial_investment, cash_flows, discount_rate | SHARED_NOT_ROUTED | BLOCKED | test_discounted_cash_flow_reference_and_zero_rate |
| 37 | business_management:inventory_turnover | cost_of_goods_sold, opening_inventory, closing_inventory | SHARED_NOT_ROUTED | BLOCKED | test_inventory_turnover_reference_and_zero_average_boundary |
| 38 | engineering:axial_member_analysis | axial_force_n, cross_section_area_mm2, length_mm, youngs_modulus_gpa, yield_strength_mpa | SHARED_NOT_ROUTED | BLOCKED | axial member and non-finite-derived-safety-factor tests |
| 39 | engineering:simply_supported_beam_center_load | point_load_n, span_m, youngs_modulus_gpa, second_moment_mm4 | SHARED_NOT_ROUTED | BLOCKED | test_simply_supported_beam_reference_and_invalid_geometry |
| 40 | engineering:thermal_expansion | original_length_m, linear_expansion_per_c, temperature_change_c | SHARED_NOT_ROUTED | BLOCKED | test_thermal_expansion_reference_and_contraction |
| 41 | health_sports_science:session_training_load | sessions | SHARED_NOT_ROUTED | BLOCKED | test_session_rpe_training_load_is_descriptive_not_diagnostic |
| 42 | health_sports_science:weekly_training_load_summary | daily_loads | SHARED_NOT_ROUTED | BLOCKED | test_weekly_training_load_monotony_and_constant_load_boundary |
| 43 | history:chronology_audit | events | SHARED_NOT_ROUTED | BLOCKED | test_chronology_sort_and_strict_iso_date |
| 44 | history:timeline_interval_analysis | start_date, end_date | SHARED_NOT_ROUTED | BLOCKED | test_timeline_interval_handles_leap_day_and_reversed_dates |
| 45 | law:legal_citation_completeness | jurisdiction, court, year, case_name | SHARED_NOT_ROUTED | BLOCKED | test_legal_citation_completeness_requires_identifier |
| 46 | law:irac_structure_check | issue, rule, application, conclusion | SHARED_NOT_ROUTED | BLOCKED | test_irac_structure_checks_presence_without_claiming_legal_validity |
| 47 | philosophy_ethics:argument_structure | premises, conclusion, inferential_link | SHARED_NOT_ROUTED | BLOCKED | test_argument_structure_does_not_claim_validity |
| 48 | philosophy_ethics:propositional_truth_table | expression | SHARED_NOT_ROUTED | BLOCKED | test_propositional_logic_truth_table_and_code_rejection |
| 49 | philosophy_ethics:propositional_argument_validity | premises, conclusion | SHARED_NOT_ROUTED | BLOCKED | test_propositional_argument_validity_returns_counterexample |
| 50 | political_science:dhondt_seat_allocation | parties, seats | SHARED_NOT_ROUTED | BLOCKED | D'Hondt distribution/tie and exact-integer tests |
| 51 | political_science:largest_remainder_allocation | parties, seats | SHARED_NOT_ROUTED | BLOCKED | largest-remainder and exact-integer tests |
| 52 | political_science:voter_turnout | eligible_voters, ballots_cast | SHARED_NOT_ROUTED | BLOCKED | test_voter_turnout_counts_and_inconsistent_boundaries |
| 53 | psychology:likert_scale_score | items | SHARED_NOT_ROUTED | BLOCKED | test_likert_reverse_scoring_and_missing_values |
| 54 | psychology:cronbach_alpha | responses | SHARED_NOT_ROUTED | BLOCKED | test_cronbach_alpha_perfect_consistency_and_degenerate_matrix |
| 55 | psychology:z_score_standardization | values | SHARED_NOT_ROUTED | BLOCKED | test_z_score_standardization_reference_and_constant_boundary |
| 56 | sociology_anthropology:categorical_crosstab | records, row_field, column_field | SHARED_NOT_ROUTED | BLOCKED | test_categorical_crosstab_counts_and_percentages |
| 57 | sociology_anthropology:shannon_diversity | counts | SHARED_NOT_ROUTED | BLOCKED | test_shannon_diversity_balanced_and_single_category |
| 58 | sociology_anthropology:gini_coefficient | values | SHARED_NOT_ROUTED | BLOCKED | test_gini_coefficient_reference_and_zero_total_boundary |

The 31 rows are source-declared and directly testable through GlobalCore in the unit suite, but they are not currently selectable by QuestionRouter and not accepted by the output validator.

---

## 4. The 50 inherited retrieval declarations

| Retrieval capability | Declared count | QuestionRouter count | Validator count | Current result |
|---|---:|---:|---:|---|
| domain_query | 25 | 25 | 25 | Routeable and allowlisted; generic bounded structure, generally needs_review |
| knowledge_search | 25 | 22 | 0 | 22 routeable declarations are validator-blocked; 3 are not routeable |
| **Total** | **50** | **47** | **25** | Incomplete route/validator alignment |

The 3 subjects without a knowledge_search route contract are Mathematics, Physics and Chemistry. The 22 routeable knowledge_search contracts are absent from EngineOutputValidator's allowlist.

---

## 5. Explicit subject-selection behavior

In api/index.py:
- when payload.subject is not general and is a known Subject Engine, the route subject is set to that selection;
- engine_capability is overwritten with domain_query;
- engine_payload becomes the user's question.

Therefore explicit subject selection does not preserve a direct calculation capability even if QuestionRouter initially identified one. This may be intended retrieval-first behavior, but it conflicts with a user expectation that choosing a subject activates its actual tools.

Required product decision:
- if explicit subject means “scope the answer to this Subject Engine,” then route a safe, schema-valid direct capability when the user's request supports it;
- if explicit subject means “only run generic domain_query,” then make that limitation visible and do not claim the subject's 58 capabilities are available from that UI path.

Do not silently change this behavior without tests and product approval.

---

## 6. Validation-strength matrix for the 16 routeable/allowlisted direct capabilities

| Capability | Current validator branch | What it verifies | What it does not verify |
|---|---|---|---|
| linear_equation | SYMBOLIC_SHAPE | Result/solution shape and presence of substitution verification record | Independent re-solve or external CAS oracle |
| projectile_motion | RECOMPUTED_INTERNAL | Selected kinematic outputs from original inputs | Full physical scope, all edge semantics, external reference |
| linear_kinematics | RECOMPUTED_INTERNAL | Final velocity and displacement formulas | All units/assumptions and independent source |
| work_and_energy | RECOMPUTED_INTERNAL | Work and kinetic-energy calculations | Full model scope and external reference |
| molecule_analysis | STRUCTURE_ONLY | Bounded output and finite numbers | SMILES canonicalization/formula/mass correctness |
| reaction_balance | STRUCTURE_ONLY | Bounded output and finite numbers | Independent atom balance or solver correctness |
| chemical_equilibrium | STRUCTURE_ONLY | Bounded output and finite numbers | Thermodynamic equilibrium or element conservation |
| dna_sequence_analysis | STRUCTURE_ONLY | Bounded output and finite numbers | Sequence semantics/alphabet correctness at scale |
| great_circle_distance | RECOMPUTED_INTERNAL | Haversine distance from input coordinates | Geodesic accuracy outside the spherical model |
| spherical_polygon_area | STRUCTURE_ONLY | Bounded output structure | Geometric validity/topology and area correctness |
| base_conversion | RECOMPUTED_INTERNAL | Integer conversion from original input | Every malformed/huge input and output-size behavior |
| truth_table | STRUCTURE_ONLY | Bounded output structure | Truth semantics unless separate oracle test is added |
| boolean_expression_truth_table | STRUCTURE_ONLY | Bounded output structure | Parser semantics and exhaustive equivalence |
| market_equilibrium | RECOMPUTED_INTERNAL | Selected equilibrium values from linear model inputs | All surplus/model assumptions and external references |
| price_elasticity | RECOMPUTED_INTERNAL | Midpoint elasticity formula | Sign/classification conventions and external references |
| descriptive_statistics | STRUCTURE_ONLY | Bounded output and finite values | Quartile/mode/variance convention correctness |

The validator's own metadata explicitly states independent_truth_verification=false. Internal recomputation is a second implementation path inside the application, not a versioned external oracle suite.

---

## 7. Required route contract schema

A single reviewed per-capability contract should generate:
- canonical ID and subject;
- route aliases and supported intents;
- required/optional/null fields;
- typed JSON Schema;
- field units and default values;
- cross-field constraints;
- maximum bytes/items/nesting/numeric magnitude;
- output schema and maximum serialized bytes;
- validation policy (independent recomputation, structural-only, oracle-required, human review);
- warning/release policy;
- dependency readiness and execution class;
- test/oracle/benchmark evidence references.

QuestionRouter should not independently hard-code a second field schema. It should consume the reviewed contract but still enforce verbatim question grounding before setting values. The TaskPlanner should bind the route to the exact schema/manifest digest. The output validator should use the matching output schema and verification policy.

Do not generate a route contract automatically from required_fields alone; those declarations are currently presence-only and lack types, optional fields, units and bounds.

---

## 8. Required end-to-end integration test

For every capability approved for learner-facing exposure, one integration test must exercise:

1. question text and selected subject;
2. QuestionRouter result and extracted payload;
3. TaskPlanner action and manifest hash;
4. ExecutionOrchestrator plan validation;
5. runtime admission (once implemented);
6. actual handler invocation;
7. EngineOutputValidator result;
8. format_engine_context inclusion/exclusion and warning;
9. AIEngine lesson generation context;
10. final response release metadata.

Negative tests must prove:
- unsupported capability name is cleared/rejected;
- missing required field rejected before handler;
- wrong type/range/unit rejected before handler;
- output validator blocks malformed/unverified results according to policy;
- warning/review state is not silently removed;
- cancellation stops the actual worker;
- output bytes and concurrency limits are enforced.

The common 55-case GlobalCore matrix remains useful as a lower-level smoke suite, but it must not be used as a substitute for these integration tests.

---

## 9. Recommended implementation sequence after approval

1. Freeze canonical capability identity and typed input/output schema for the first intended user-facing subset.
2. Generate QuestionRouter and output-validator contracts from the same schema.
3. Integrate Runtime Admission before all handler calls.
4. Add end-to-end tests for one low-risk direct capability and one shared helper as a vertical slice.
5. Add independent oracle and resource evidence for that slice.
6. Extend route coverage by risk tier, not by bulk-enabling all 58.
7. Make explicit subject-selection semantics preserve safe calculation routes.
8. Add route/validator/manifest consistency checks to CI.
9. Expand to the next capability only after the prior one passes its gates.

This is a proposed sequence; no implementation is authorized by this document.

---

## 10. Audit limitations and next batch

This matrix is source-grounded, but it does not:
- run a live /api/lesson request for every route;
- prove every possible user question maps correctly;
- execute the 58 capabilities through ExecutionOrchestrator;
- implement typed schemas or runtime admission;
- establish factual correctness or resource bounds;
- change the UI subject-selection behavior.

**Next batch:** inspect the actual lesson prompt/context contract and final response release path to determine whether needs_review warnings, domain_query evidence and unverified engine results are preserved all the way to the learner-visible lesson. Then define the smallest safe vertical slice for a routeable shared-helper capability. No code changes until explicitly authorized.

**Current conclusion:** the 58-capability source inventory substantially overstates current learner-facing reachability. Route selection, output validation and Runtime Admission are separate incomplete gates. Do not claim 58 learner-usable capabilities until the actual API path is tested end-to-end.
