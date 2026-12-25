# 14 — Test Reference, Fixture Quality & Oracle Gap Reconciliation

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** Test Evidence Quality Audit  
**Document ID:** MINDLOOM-TEST-EVIDENCE-AUDIT-014  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — source-level audit only; no test execution in this batch  
**Parent documents:** 00 Architecture Plan; 09 Capability Correctness/Dependency/Resource Evidence; 10 Direct Capability Handler Contracts; 11 Shared-Helper Capability Contracts; 12 Subsystem Import/Call-Site/Runtime Audit; 13 Oracle Tracker and Benchmark Protocol  
**Repository:** boni321th-cyber/MindLoom-user  
**Branch:** docs/mindloom-architecture-plan  
**Scope:** exact test-function references, assertion strength, fixture realism, oracle independence and missing stress/integration evidence across 58 capabilities and selected subsystems.  
**Change type:** Documentation only. No application code, dependency, tests, database, merge or deployment changed.

> This document inspects test source. It does not report that tests passed. Every result is SOURCE-REFERENCED / NOT RUN unless a later immutable CI or local test-run artifact proves otherwise.

---

## 0. Executive findings

1. The 55-case common capability matrix is a smoke-execution test. It asserts that each listed capability returns success and the expected wrapper status; it does not compare most numerical outputs against expected answers. Its one-case-per-capability structure proves a route was callable in that test environment, not that its algorithm is correct.
2. The common matrix covers 55 of 58 capability IDs: all 31 shared-helper IDs and 24 direct IDs. The remaining three direct IDs are molecule_analysis, chemical_equilibrium and one_sample_t_test; one_sample_t_test has a separate test, while the other two have no dedicated test reference in the targeted audit.
3. The 31 shared helpers have dedicated test-function references in test_cross_discipline_capabilities.py. Many assert useful numeric values and boundaries, but the file does not cite independent reference datasets, oracle versions or fixture provenance. These are useful unit/regression tests, not yet an independent oracle suite.
4. Eight helpers have metamorphic property tests (cash conversion, colour contrast, inventory turnover, thermal expansion, propositional argument validity, voter turnout, z-scores and Gini). This is valuable but does not cover the other 50 capabilities.
5. Statistics tests exercise many distributions and hypothesis-test families, but most hypothesis-test cases only assert that p-values lie in [0,1]. The one-sample t-test test checks df and p-value range, not a trusted t-statistic/p-value/CI vector. Production uses SciPy, so SciPy-only expected-value generation would not be independent.
6. The Python static-analysis tests cover representative syntax, findings and the 100,001-character rejection, but do not test the post-parse AST node-limit boundary, deep parser stress, worker termination or process survival.
7. Geography tests verify that distance and polygon handlers return success but do not assert trusted numeric geodesic/area results. Source-ingestion tests in the same file are not numerical-oracle coverage.
8. Chemistry reaction_balance is only present in the common smoke matrix in the inspected targeted set; no dedicated test verifies exact coefficients by independently recounting each element. molecule_analysis and chemical_equilibrium have no dedicated test references in that set.
9. PDF tests use a fake PdfReader/page and a short fake PDF-signature file; they verify admission/status behavior, not real parser interoperability, decompression limits, OCR accuracy or hostile-document isolation.
10. Voice tests mock providers and audio boundaries. They validate alignment/cache logic, but do not prove real provider availability, concurrent model safety, hard cancellation, cache eviction, worker recovery or browser-level speech/handwriting synchronization.
11. Browser animation tests inspect generated HTML strings and event fragments. They are not browser automation, screen-reader, mobile or cross-browser tests.
12. No test execution or benchmark was performed in this audit. No passing CI run is inferred from the existence of test functions.

---

## 1. Exact coverage reconciliation

### 1.1 Common 55-case matrix

File: tests/test_subject_engine_capability_matrix.py  
Blob SHA: cb4f2c9dfeade61b1159cb5dc80d9a144aadb279

Test function:
- test_all_deterministic_subject_capabilities_execute

The function declares 55 input cases, asserts len(cases) == 55, then executes each through GlobalCore. The shared execute helper asserts wrapper ok/status/subject and inner result ok.

What it proves:
- each of the 55 listed route/capability/payload combinations returned a successful result when the test is run;
- the wrapper shape is present;
- unknown capability handling and lazy repeatability have separate assertions.

What it does not prove:
- numeric result correctness for most capabilities;
- independent reference agreement;
- max-valid or pathological-valid input safety;
- output schema completeness;
- target Render dependency readiness;
- latency, CPU, RSS, concurrency, output bytes or cancellation.

Fixture quality:
- small, deterministic in-memory examples;
- several use intentionally generic labels such as Temporary event, Temporary item, Example Court and temporary source locators;
- those are legitimate unit-test fixtures, not production learner data, but they are not realistic oracles and should not be counted as correctness evidence.

The matrix includes all 31 shared helper IDs and 24 direct capability IDs. It omits molecule_analysis, chemical_equilibrium and one_sample_t_test.

Other test functions in the same file:
- test_all_eleven_previously_source_only_engines_execute_real_tools
- test_unknown_subject_capability_is_never_silently_executed
- test_capability_execution_is_lazy_and_repeatable

The second “all eleven” list is an overlapping subset, not 11 additional independent capabilities.

### 1.2 Shared-helper dedicated tests

File: tests/test_cross_discipline_capabilities.py  
Blob SHA: 79a8b3ed68337082e5d5dd4d40ff1a335ccf3c98

All 31 shared-helper IDs are referenced. The following is the exact function map:

| Capability | Exact test function(s) | Assertion strength and gap |
|---|---|---|
| financial_ratios | test_financial_ratios_and_negative_profit_are_supported; test_financial_ratios_fail_closed_on_overflow | Numeric fixture and overflow boundary; no reference-source provenance |
| straight_line_depreciation | test_straight_line_depreciation_reference_and_boundaries | Numeric fixture/boundary; independent spreadsheet/source not recorded |
| cash_conversion_cycle | test_cash_conversion_cycle_reference_and_invalid_denominators | Numeric fixture/invalid denominator; metamorphic scale invariant also exists |
| color_contrast | test_wcag_contrast_known_values_and_invalid_hex | Known black/white ratio and invalid hex; WCAG fixture source not pinned |
| hsl_color_harmony | test_hsl_harmony_reference_and_wcag_large_text | Numeric/structural fixture; independent RGB↔HSL reference not pinned |
| palette_contrast_audit | test_palette_contrast_audit_checks_each_foreground | Per-foreground behavior; metamorphic contrast symmetry is in another file |
| break_even_analysis | test_break_even_and_unit_economics | Exact expected break-even; no separate break-even edge corpus |
| unit_economics | test_break_even_and_unit_economics; test_zero_churn_unit_economics_is_explicitly_unbounded | Numeric fixture and zero-churn semantics |
| discounted_cash_flow | test_discounted_cash_flow_reference_and_zero_rate | Numeric fixture and zero-rate boundary; timing convention provenance not pinned |
| inventory_turnover | test_inventory_turnover_reference_and_zero_average_boundary | Numeric fixture/boundary; metamorphic scale invariant also exists |
| axial_member_analysis | test_axial_member_analysis_and_invalid_area; test_axial_analysis_rejects_nonfinite_derived_safety_factor | Numeric fixture, invalid area and derived overflow |
| simply_supported_beam_center_load | test_simply_supported_beam_reference_and_invalid_geometry | Numeric fixture and geometry rejection; no cited textbook vector |
| thermal_expansion | test_thermal_expansion_reference_and_contraction | Numeric fixture and contraction; metamorphic linear scaling also exists |
| session_training_load | test_session_rpe_training_load_is_descriptive_not_diagnostic | Numeric fixture, invalid RPE and scope disclaimer |
| weekly_training_load_summary | test_weekly_training_load_monotony_and_constant_load_boundary | Numeric fixture and constant-load boundary |
| chronology_audit | test_chronology_sort_and_strict_iso_date | Sorting and strict date input; no broad calendar corpus |
| timeline_interval_analysis | test_timeline_interval_handles_leap_day_and_reversed_dates | Leap-day and reversed-date cases |
| legal_citation_completeness | test_legal_citation_completeness_requires_identifier | Structural completeness only; correctly does not verify legal authority |
| irac_structure_check | test_irac_structure_checks_presence_without_claiming_legal_validity | Structural presence only; no legal correctness claim |
| argument_structure | test_argument_structure_does_not_claim_validity | Structural presence only; not validity/soundness |
| propositional_truth_table | test_propositional_logic_truth_table_and_code_rejection | Logic fixture and code rejection; no exhaustive grammar corpus |
| propositional_argument_validity | test_propositional_argument_validity_returns_counterexample | Counterexample fixture; metamorphic order/duplication invariant also exists |
| dhondt_seat_allocation | test_dhondt_seat_allocation_known_distribution_and_tie; test_election_allocations_use_exact_integer_arithmetic | Distribution, tie and exact-integer fixtures |
| largest_remainder_allocation | test_largest_remainder_allocation_reference_and_integer_votes; test_election_allocations_use_exact_integer_arithmetic | Numeric allocation and exact-integer fixture |
| voter_turnout | test_voter_turnout_counts_and_inconsistent_boundaries | Numeric/count boundary; metamorphic scale invariant also exists |
| likert_scale_score | test_likert_reverse_scoring_and_missing_values | Reverse scoring and missing data |
| cronbach_alpha | test_cronbach_alpha_perfect_consistency_and_degenerate_matrix | Perfect-consistency and degenerate matrix; does not test 2M-cell resource boundary |
| z_score_standardization | test_z_score_standardization_reference_and_constant_boundary | Numeric fixture/constant boundary; metamorphic translation/scale invariant also exists |
| categorical_crosstab | test_categorical_crosstab_counts_and_percentages | Small-cardinality table; does not test row×column category explosion |
| shannon_diversity | test_shannon_diversity_balanced_and_single_category | Balanced and single-category fixtures |
| gini_coefficient | test_gini_coefficient_reference_and_zero_total_boundary | Numeric fixture/zero-total boundary; metamorphic permutation/scale invariant also exists |

Other shared-helper tests:
- test_all_eleven_source_only_engines_now_have_domain_capability checks that selected IDs appear in manifests. It does not prove every ID's numerical correctness.
- test_new_capabilities_are_lazy_and_unknown_tools_still_fail_closed checks loading/unknown capability behavior.

### 1.3 Metamorphic tests

File: tests/test_engine_metamorphic_properties.py  
Blob SHA: 95dfd43934b27bc9063c3ad5cf85fdcba05f8caa

Eight exact tests:
- test_cash_conversion_is_invariant_when_all_balances_and_flows_scale
- test_palette_contrast_is_symmetric_when_foreground_and_background_swap
- test_inventory_turnover_is_invariant_under_common_scale
- test_thermal_expansion_scales_linearly_with_original_length
- test_argument_validity_is_invariant_to_premise_order_and_duplication
- test_voter_turnout_is_invariant_when_all_counts_scale
- test_z_scores_are_invariant_to_translation_and_positive_scale
- test_gini_is_invariant_to_permutation_and_positive_scale

These tests are useful because they compare related inputs rather than only fixed outputs. They still share the same handler implementation on both sides of each comparison; they detect invariant violations, not every constant offset or shared algorithm error. Pair them with independently computed reference vectors.

---

## 2. Direct capability test references

| Capability | Exact targeted test references | Evidence classification |
|---|---|---|
| astronomy:kepler_orbital_period | test_subject_engine_batch.test_new_astronomy_engine_calculates_kepler_period; common matrix | One expected 1 AU/1 solar-mass period value plus smoke; independent source not pinned |
| bangla:text_profile | test_subject_engine_batch.test_new_bangla_engine_profiles_supplied_text; common matrix | Word-count fixture; no broad Bangla linguistic corpus |
| biology:dna_sequence_analysis | test_engine_edge_cases.test_biology_rejects_non_text_sequence_instead_of_stringifying; test_biology_normalizes_whitespace_and_rna_but_counts_ambiguity; common matrix | Type, normalization and GC fixture; no independent large sequence oracle |
| chemistry:molecule_analysis | No dedicated test reference found in targeted audit | MISSING — add parser/sanitization/formula/mass tests |
| chemistry:reaction_balance | Common matrix only | SMOKE_ONLY — no exact coefficient/independent element recount test found |
| chemistry:chemical_equilibrium | No dedicated test reference found in targeted audit | MISSING — add mechanism, equilibrium and element-conservation tests |
| computer_science:python_static_analysis | test_python_static_analysis.test_reports_structure_and_function_complexity; test_flags_sensitive_calls_without_executing_source; test_invalid_syntax_is_reported_as_analysis_result; test_rejects_non_text_and_oversized_source; test_subject_engine_exposes_static_analysis_capability | Rule fixtures and syntax/size checks; no AST stress or external tool oracle |
| economics:market_equilibrium | Common matrix only in targeted capability tests | SMOKE_ONLY — no numeric reference test mapped |
| economics:price_elasticity | Common matrix only in targeted capability tests | SMOKE_ONLY — no midpoint elasticity reference test mapped |
| electronics:ohms_law | test_subject_engine_batch.test_new_electronics_engine_solves_ohms_law; test_engine_edge_cases.test_electronics_rejects_nonpositive_derived_resistance; test_electronics_accepts_positive_derived_resistance; common matrix | Numeric fixture and sign/zero boundaries |
| english:text_profile | test_subject_engine_batch.test_new_english_engine_profiles_supplied_text; test_engine_edge_cases.test_english_text_profile_does_not_claim_uncomputed_syllable_estimate; common matrix | Word count and scope claim; no hand-labelled multilingual oracle |
| geography:great_circle_distance | test_geography_engine.test_coordinate_calculation_capabilities_do_not_seed_knowledge; common matrix | Success-only; no numeric trusted geodesic vector |
| geography:spherical_polygon_area | test_geography_engine.test_coordinate_calculation_capabilities_do_not_seed_knowledge; common matrix | Success-only; no numeric trusted polygon/geodesic vector |
| ict:base_conversion | Common matrix only in targeted capability tests | SMOKE_ONLY — no independent base conversion boundary corpus mapped |
| ict:truth_table | Common matrix only in targeted capability tests | SMOKE_ONLY — no direct ICT operator exhaustive test mapped |
| ict:boolean_expression_truth_table | test_engine_input_contracts.test_ict_rejects_non_text_boolean_expressions; test_ict_valid_expression_keeps_expected_truth_table; common matrix | Type and simple truth table; no exhaustive parser grammar test |
| mathematics:linear_equation | test_engine_input_contracts.test_mathematics_engine_rejects_non_text_equations; test_symbolic_executor_itself_enforces_text_contract; test_valid_equation_still_solves_and_verifies; test_symbolic_math_executor tests | Solver examples and type rejection; expected values use the same SymPy-based implementation path, no independent CAS corpus |
| music:midi_pitch_frequency | test_subject_engine_batch.test_new_music_engine_converts_midi_pitch; test_engine_edge_cases.test_music_rejects_fractional_midi_note_instead_of_truncating; test_music_accepts_integer_valued_note_and_nonstandard_tuning; common matrix | MIDI 69/A4 and type/range fixtures |
| physics:projectile_motion | Common matrix only in targeted capability tests | SMOKE_ONLY — no textbook numeric vector mapped |
| physics:linear_kinematics | Common matrix only in targeted capability tests | SMOKE_ONLY — no independent formula vector mapped |
| physics:work_and_energy | Common matrix only in targeted capability tests | SMOKE_ONLY — no independent work/energy vector mapped |
| statistics:descriptive_statistics | Common matrix only in targeted capability tests | SMOKE_ONLY — no quartile/variance convention corpus mapped |
| statistics:frequency_table | Common matrix only in targeted capability tests | SMOKE_ONLY — no independent frequency-table corpus mapped |
| statistics:pearson_correlation | Common matrix only in targeted capability tests | SMOKE_ONLY — no independent correlation vector mapped |
| statistics:probability_distribution | test_statistics_probability.test_all_supported_discrete_and_continuous_distributions; test_pdf_pmf_cdf_survival_quantile_and_moments; test_vector_inputs_and_discrete_density_alias; test_validation_and_domain_boundaries | Selected constants and broad support checks; many distributions only assert CDF range; SciPy dependency is shared with production |
| statistics:hypothesis_test | test_statistics_probability.test_all_hypothesis_test_families; test_three_alternative_hypotheses; test_rejects_invalid_samples_and_options | Broad family/option coverage; mostly p-value range and interpretation, not independent statistic/p-value reference vectors |
| statistics:one_sample_t_test | test_subject_engine_batch.test_statistics_engine_runs_scipy_one_sample_t_test | Checks tool label, df and p-value range; does not assert expected t-statistic, p-value or confidence interval |

### 2.1 Important coverage correction

The earlier “55 IDs in the common matrix” is a route-smoke count. It must not be reported as “55 independently tested correct capabilities”. The direct numeric correctness coverage is substantially narrower than the smoke coverage suggests.

---

## 3. Subsystem test quality observations

### 3.1 Python static analysis

File: tests/test_python_static_analysis.py  
Blob SHA: b3828ad974d4b9c7f302bf3898a75406567f7b19

Covered:
- one simple function complexity fixture;
- known sensitive-call findings (eval, os.system, subprocess.run);
- invalid syntax;
- non-text and 100,001-character rejection;
- capability exposure.

Missing:
- 20,000 AST node boundary;
- parser-depth/stack exhaustion;
- adversarial nested expression stress;
- memory/CPU profiling;
- timeout and worker termination;
- independent comparison to a labelled corpus/tool.

### 3.2 Statistics

File: tests/test_statistics_probability.py  
Blob SHA: b58480de444770135a6bdb62a794528ab9d13af5

Strengths:
- multiple discrete/continuous distributions are enumerated;
- PDF/PMF/CDF/SF/PPF/moments/interval paths are exercised;
- vector input is exercised;
- several invalid parameter and operation cases are covered;
- twelve hypothesis-test families and three alternative hypotheses are invoked.

Gaps:
- most hypothesis tests assert p-value is within [0,1] and interpretation text exists, not a reference statistic/p-value;
- distribution families without known expected values mostly assert a valid CDF range;
- production and tests both import StatisticsEngine and rely on SciPy, so a passing SciPy output is not an independent implementation oracle;
- maximum parameter magnitude, 10,000-vector output, max group aggregation and RSS are not tested.

### 3.3 Geography

File: tests/test_geography_engine.py  
Blob SHA: 6242bb7dfc145b5106b40a0462ce7687198e920a

The distance and polygon test asserts only that the result is successful and that no knowledge passage was seeded. It does not assert the distance or area. The other tests are source-ingestion/review tests. Therefore this file is not a geodesic correctness oracle.

### 3.4 Chemistry

In the targeted tests, reaction_balance appears in the 55-case matrix but no exact coefficients or independent atom recount are asserted. molecule_analysis and chemical_equilibrium have no dedicated test references. This is an explicit test gap, not proof that the handlers are incorrect.

### 3.5 PDF ingestion

File: tests/test_pdf_knowledge_ingestion.py  
Blob SHA: cf798dbfdac5e8aba7f68927a2ff1a8da3ba587b

The tests cover extension/signature rejection, page-limit clamp, missing dependency and OCR-required behavior. The scanned-page test substitutes a fake PdfReader and fake Page. No real generated PDF fixture, compressed stream, encrypted file, large object tree, parser timeout, OCR provider or hostile-document isolation is tested.

### 3.6 RAG knowledge base

File: tests/test_rag_knowledge_base.py  
Blob SHA: dbffb46a792ac76e81a32c167ff6fa9030693fda

Strengths:
- empty store;
- pending-review gate;
- explicit review;
- cross-subject sharing and subject scope;
- provenance/citations;
- duplicate upload idempotency;
- payload/query limits.

Gap:
- unit tests call review_document directly with a caller-supplied reviewer string. They do not prove authenticated reviewer identity or authorization. Production caller authorization must be tested separately.
- tests use temporary local SQLite, not Render persistent/shared storage or multi-instance access.

### 3.7 Voice

Files:
- tests/test_voice_engine_reliability.py — SHA 109cc5657dc885d3dc533ff8894a2f51a4266c07
- tests/test_voice_alignment.py — SHA ef1b29c1327df21e6247b3e1af8fb2cf7256b2f9
- tests/test_browser_animation_contracts.py — SHA 48b282b85cc013ada358a46f5f15699a983dfe56

Strengths:
- provider selection and fallback metadata;
- cache-key reuse;
- provider failure path;
- chunked Piper helper and timestamp ordering;
- fake decoded audio artifact check;
- Bangla source-span mapping and UTF-16 offset conversion;
- browser animation loop source contracts.

Gaps:
- provider methods are mocked; no target provider integration test;
- no concurrent same-text/different-text load test;
- no proof that a timed-out inner thread terminates;
- no lock/cache eviction test;
- no real model download checksum/readiness test;
- no process restart/stale job recovery test;
- browser tests inspect generated HTML strings, not actual browser playback, mobile, screen reader or synchronized word reveal.

---

## 4. Fixture and oracle quality classification

Use these distinct labels in future dashboards:

- SMOKE_ONLY — handler returns success; no expected value.
- EXPECTED_VALUE_UNSOURCED — a constant is asserted, but the independent source/provenance is not pinned.
- HAND_LABELLED — annotation corpus has versioned reviewer guide and adjudication.
- INDEPENDENT_REFERENCE — separate algorithm/library/source and pinned version.
- METAMORPHIC — property relation across transformed inputs; complements but does not replace an oracle.
- MOCKED_INTEGRATION — provider/worker is mocked; tests orchestration, not the real external service.
- REAL_INTEGRATION — exact external provider or deployed target was exercised and artifact retained.
- STRESS_PROFILE — boundary/pathological input with resource capture.
- NOT_PRESENT — no targeted test reference found.
- NOT_RUN — no test execution artifact available for the audited commit/environment.

A single test may carry multiple labels, e.g. EXPECTED_VALUE_UNSOURCED + METAMORPHIC. Never convert SMOKE_ONLY or MOCKED_INTEGRATION into INDEPENDENT_REFERENCE.

---

## 5. Prioritized test-evidence closure

P0 — correctness and security:
1. Add dedicated Chemistry tests for molecule_analysis and chemical_equilibrium.
2. Add reaction_balance exact-coefficient fixtures and independently recount each element on both sides.
3. Add Geography numeric reference vectors for great-circle distance and spherical polygon area.
4. Add independent reference vectors for the currently smoke-only Economics, Physics, Statistics descriptive/frequency/correlation, ICT base/truth and Astronomy families.
5. Add Python AST parser adversarial corpus and process termination tests.
6. Add crosstab high-cardinality product and pre-allocation rejection tests.
7. Add Cronbach aggregate-cell boundary tests and D'Hondt max-seats output tests.
8. Add voice timeout hard-kill, concurrency, cache quota and stale-job recovery tests.

P1 — oracle quality:
1. Record source, version, licence and expected-value derivation for every numeric fixture.
2. Add separate oracle modules that do not call production handlers.
3. Add tolerance policies and exact unit/rounding conventions.
4. Add hypothesis-test statistic/p-value/CI reference vectors for every supported family.
5. Add hand-labelled Bangla/English corpora and independent adjudication.
6. Add model/dependency version pinning for Chemistry, Statistics and graph calculations.

P2 — runtime/UX:
1. Run actual browser E2E for audio/word/board sync, pause/seek/cancel, mobile and keyboard use.
2. Run real PDF/DOCX/OCR fixtures in an isolated worker.
3. Run multi-instance persistent RAG tests.
4. Add output-byte, RSS, CPU, wall-time and concurrency capture to stress tests.

---

## 6. Test execution and change control

This audit did not run pytest/unittest. It inspected source files and test definitions only.

Before claiming tests pass:
- pin the exact repository commit;
- record Python/runtime and dependency lock;
- run the intended test command in a clean environment;
- preserve raw output and exit status;
- distinguish skipped, xfailed and unavailable-dependency tests;
- attach benchmark artifacts separately;
- do not infer production image parity from local success.

No test, benchmark or application code was changed by this batch.

---

## 7. Next batch

Next: define the exact per-capability test additions and oracle fixture specifications for the highest-risk gaps first (Chemistry, Geography, Statistics, Python AST, crosstab, Cronbach, voice cancellation). Then reconcile the existing test command/CI workflow and determine which tests can run on the base API image versus isolated optional workers. Do not implement until the user authorizes the test/harness implementation batch.

**Current conclusion:** source references exist for most of the 58 capabilities, but coverage quality is uneven. The common 55-case matrix is primarily smoke coverage; independent correctness evidence remains unimplemented and unrun. No capability is certified production-ready.
