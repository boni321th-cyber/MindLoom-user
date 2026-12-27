# Capability-by-Capability Test Adequacy, Oracle Independence and Missing Boundary Matrix — Batch 254

**Document ID:** MINDLOOM-ARCH-259  
**Research batch:** 254  
**Status:** IN_RESEARCH / DRAFT — test source/log analysis; no tests executed  
**Source commit:** 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**CI evidence:** Workflow run 51945077672, unit job 160604096997

---

## 1. Executive result

All 58 subject-specific declarations have at least one test reference in the inspected test suite, but the quality and meaning of those references differ materially.

- 55 subject/capability pairs are in the direct capability matrix and were executed in CI.
- Three are absent from that matrix but have separate tests:
  - chemistry:molecule_analysis;
  - chemistry:chemical_equilibrium;
  - statistics:one_sample_t_test.
- one_sample_t_test has a dedicated SciPy success-path test and passed.
- molecule_analysis and chemical_equilibrium tests accept either successful execution or an explicit dependency-unavailable result. The CI environment did not install RDKit or Cantera, so their successful execution paths remain unproven.
- All 31 shared discipline handlers appear in the 55-case matrix and are also covered by 36 tests in test_cross_discipline_capabilities.py.
- 200 generated formula-regression cases cover eight shared tools; eight metamorphic tests cover eight related invariants.
- No independent external oracle receipt was found for any of the 58 capabilities.
- Resource measurements (CPU, peak RSS, output size, concurrency, cancellation and enforced timeout) were not produced.
- The exact-commit unit run passed 655 tests; 654 named verbose result lines were parseable. The one-line count discrepancy remains unresolved.

This is meaningful test coverage, but not a production correctness certification.

## 2. Evidence vocabulary

| Evidence label | Meaning | Does not mean |
|---|---|---|
| MATRIX_DIRECT | direct GlobalCore.route call in 55-case matrix | full learner route or independent correctness |
| SHARED_HANDLER_TEST | direct/shared handler test in 36-test module | router/validator/API reachability |
| OPTIONAL_ADAPTER | dependency-aware test accepts success or unavailable | optional package successfully executed |
| SECONDARY_VALIDATOR | second code path recomputes/checks result | independent external oracle |
| FIXED_REFERENCE | hard-coded expected value/reference fixture | independently sourced/qualified oracle unless provenance is recorded |
| GENERATED_REGRESSION | deterministic input generated in memory with expected formula | topic benchmark or learner outcome |
| METAMORPHIC | invariant across transformed inputs | absolute correctness |
| INTEGRATED_COMPONENT | selected planner/orchestrator/validator composition | full FastAPI-to-frontend path |
| EXTERNAL_ORACLE | independently implemented/versioned algorithm or authoritative source | currently not evidenced for these 58 |
| RESOURCE_MEASURED | target-host CPU/RSS/latency/concurrency and enforced limits | currently not evidenced for these 58 |

## 3. Direct 27 capability matrix

| Subject | Capability | Test evidence in exact-commit suite | Main remaining adequacy gap |
|---|---|---|---|
| astronomy | kepler_orbital_period | MATRIX_DIRECT; subject_engine_batch | extreme exponent/overflow, constants provenance, independent orbital oracle |
| bangla | text_profile | MATRIX_DIRECT; subject_engine_batch | linguistic accuracy corpus, tokenizer/phonetic oracle and quality review |
| biology | dna_sequence_analysis | MATRIX_DIRECT; engine_edge_cases | 2M-base memory/concurrency, IUPAC ambiguity, aggregate output bound |
| chemistry | molecule_analysis | OPTIONAL_ADAPTER; no matrix case | RDKit success path unproven in CI; atom-count/parser resource and stereochemistry policy |
| chemistry | reaction_balance | MATRIX_DIRECT; OPTIONAL_ADAPTER | ChemPy adapter success unproven; SymPy fallback tested; independent stoichiometric oracle needed |
| chemistry | chemical_equilibrium | OPTIONAL_ADAPTER; no matrix case | Cantera success path unproven; mechanism/species/temperature/resource bounds |
| economics | market_equilibrium | MATRIX_DIRECT; SECONDARY_VALIDATOR | independent algebraic oracle, intercept/model assumptions and extreme values |
| economics | price_elasticity | MATRIX_DIRECT | midpoint convention, near-unit tolerance and independent reference fixtures |
| electronics | ohms_law | MATRIX_DIRECT; subject_engine_batch; engine_edge_cases | impossible router contract; sign/unit/near-zero semantics; validator allowlist absent |
| english | text_profile | MATRIX_DIRECT; subject_engine_batch; engine_edge_cases | language-quality oracle; syllable estimate explicitly not computed; validator allowlist absent |
| geography | great_circle_distance | MATRIX_DIRECT; SECONDARY_VALIDATOR | spherical-vs-ellipsoidal model distinction, antipodal/near-zero/antimeridian cases |
| geography | spherical_polygon_area | MATRIX_DIRECT | antimeridian, polar, self-intersection, hemisphere and topology fixtures |
| ict | base_conversion | MATRIX_DIRECT; SECONDARY_VALIDATOR | parser boundary, numeric coercion and all base/digit edge combinations |
| ict | truth_table | MATRIX_DIRECT; engine_input_contracts | independent Boolean oracle and grammar/precedence coverage |
| ict | boolean_expression_truth_table | MATRIX_DIRECT; engine_input_contracts | nested recursion depth and parser resource boundary |
| mathematics | linear_equation | MATRIX_DIRECT; engine_input_contracts; symbolic_math_executor | expression/solver resource limits and exact-root oracle |
| music | midi_pitch_frequency | MATRIX_DIRECT; subject_engine_batch; engine_edge_cases | extreme tuning overflow and octave convention; validator allowlist absent |
| physics | projectile_motion | MATRIX_DIRECT; SECONDARY_VALIDATOR | vertical/zero-height/extreme values and model-boundary oracle |
| physics | linear_kinematics | MATRIX_DIRECT; SECONDARY_VALIDATOR | sign/time/zero-time edge cases and external numerical oracle |
| physics | work_and_energy | MATRIX_DIRECT | signed force/angle/unit convention and extreme derived values |
| statistics | descriptive_statistics | MATRIX_DIRECT | quantile/interpolation convention, constant/extreme values and independent SciPy/SymPy-style oracle |
| statistics | frequency_table | MATRIX_DIRECT; validator allowlist | router contract absent; category normalization and output-size boundary |
| statistics | pearson_correlation | MATRIX_DIRECT; validator allowlist | router contract absent; constant vectors, near-perfect correlation and independent oracle |
| statistics | probability_distribution | MATRIX_DIRECT; statistics_probability | router contract absent; all 16 families/operation compatibility and parameter-boundary coverage |
| statistics | hypothesis_test | MATRIX_DIRECT; statistics_probability | router contract absent; assumptions, effect sizes, multiple comparisons and per-family oracle |
| statistics | one_sample_t_test | subject_engine_batch dedicated SciPy test; no matrix case | router contract exists but validator allowlist absent; assumptions and independent reference receipt |
| computer_science | python_static_analysis | MATRIX_DIRECT; python_static_analysis tests | AST parser depth/isolation, byte limits, false-positive/negative evaluation; no security certification |

### 3.1 Chemistry-specific qualification

The exact CI run installed requirements.txt and science-core extras but not RDKit, Cantera or ChemPy.

- molecule_analysis test passes if RDKit calculation succeeds or the handler reports dependency unavailable.
- chemical_equilibrium test passes if Cantera calculation succeeds or the handler reports dependency unavailable.
- reaction_balance test is named for ChemPy adapter behavior, but ChemPy was absent; SymPy fallback was available.

Therefore:
- explicit optional-dependency failure behavior has evidence;
- successful RDKit and Cantera execution does not;
- successful ChemPy adapter execution does not;
- SymPy reaction-balance fallback has evidence.

## 4. Shared 31 capability matrix

All 31 are in the direct 55-case matrix and in the shared handler test module. Eight also receive 25-case generated regression groups; the same eight receive metamorphic properties.

| Subject | Capability | Test evidence | Missing boundary/oracle priority |
|---|---|---|---|
| accounting_finance | financial_ratios | MATRIX_DIRECT; shared test incl. negative profit and overflow | period/currency consistency; independent accounting fixtures |
| accounting_finance | straight_line_depreciation | MATRIX_DIRECT; reference and boundary test | partial-year/salvage/useful-life conventions |
| accounting_finance | cash_conversion_cycle | MATRIX_DIRECT; shared test; 25 regression; metamorphic | seasonality/period consistency; independent accounting reference |
| arts_design | color_contrast | MATRIX_DIRECT; WCAG known values and invalid hex | standard version pin; test threshold-adjacent colours |
| arts_design | hsl_color_harmony | MATRIX_DIRECT; reference and grayscale-related test | hue rounding, achromatic input and duplicate output |
| arts_design | palette_contrast_audit | MATRIX_DIRECT; shared test; 25 regression; metamorphic | 50-colour/aggregate bytes and WCAG whole-interface scope |
| business_management | break_even_analysis | MATRIX_DIRECT; break-even/unit economics test | price→variable-cost boundary, zero fixed cost and model scope |
| business_management | unit_economics | MATRIX_DIRECT; zero-churn boundary | CAC=0, discounting, cohort/churn assumptions and sensitivity |
| business_management | discounted_cash_flow | MATRIX_DIRECT; reference and zero-rate test | negative flows, period/currency convention and large magnitudes |
| business_management | inventory_turnover | MATRIX_DIRECT; reference/zero-average test; 25 regression; metamorphic | period/valuation consistency and seasonal interpretation |
| engineering | axial_member_analysis | MATRIX_DIRECT; reference/invalid-area/nonfinite-derived tests | compression buckling, units, tiny area/modulus and professional boundary |
| engineering | simply_supported_beam_center_load | MATRIX_DIRECT; reference/invalid-geometry test | span-cube overflow, shear/buckling/design-code scope |
| engineering | thermal_expansion | MATRIX_DIRECT; reference/contraction; 25 regression; metamorphic | negative expansion coefficient currently excluded; phase/anisotropy scope |
| health_sports_science | session_training_load | MATRIX_DIRECT; descriptive-not-diagnostic test | athlete/sport/date context and aggregate load bounds |
| health_sports_science | weekly_training_load_summary | MATRIX_DIRECT; monotony/constant-load boundary | population-vs-sample SD, zero variance and no injury-prediction claim |
| history | chronology_audit | MATRIX_DIRECT; sorting/strict ISO date test | uncertain dates, source authenticity, duplicate-date semantics |
| history | timeline_interval_analysis | MATRIX_DIRECT; leap-day/reversed-date test | calendar/time-zone semantics and inclusive/exclusive convention |
| law | legal_citation_completeness | MATRIX_DIRECT; identifier-required test | jurisdiction-specific citation authority; not legal validity |
| law | irac_structure_check | MATRIX_DIRECT; structural-only test | word-count semantics; no legal correctness or jurisdiction validation |
| philosophy_ethics | argument_structure | MATRIX_DIRECT; does-not-claim-validity test | premise truth, ambiguity and soundness not assessed |
| philosophy_ethics | propositional_truth_table | MATRIX_DIRECT; parser/truth-table test | recursion-depth and operator precedence grammar |
| philosophy_ethics | propositional_argument_validity | MATRIX_DIRECT; counterexample test; 25 regression; metamorphic | deep parser nesting and independent SAT/brute-force oracle |
| political_science | dhondt_seat_allocation | MATRIX_DIRECT; known distribution/tie; exact integer test | 100-party/10k-seat resource profile and electoral-law assumptions |
| political_science | largest_remainder_allocation | MATRIX_DIRECT; reference/integer-vote test | large integer/resource bounds and threshold rules |
| political_science | voter_turnout | MATRIX_DIRECT; inconsistent-boundary test; 25 regression; metamorphic | source-data provenance and denominator semantics |
| psychology | likert_scale_score | MATRIX_DIRECT; reverse-scoring/missing test | instrument version, missingness and construct validity |
| psychology | cronbach_alpha | MATRIX_DIRECT; perfect-consistency/degenerate test | 2M-cell memory, stable variance, dimensionality and alpha interpretation |
| psychology | z_score_standardization | MATRIX_DIRECT; reference/constant boundary; 25 regression; metamorphic | large-offset precision, extreme values and SD convention |
| sociology_anthropology | categorical_crosstab | MATRIX_DIRECT; counts/percentages test | unique-category and dense row×column output cap |
| sociology_anthropology | shannon_diversity | MATRIX_DIRECT; balanced/single-category test | normalized-key collision is not tested; large totals and entropy precision |
| sociology_anthropology | gini_coefficient | MATRIX_DIRECT; reference/zero-total; 25 regression; metamorphic | extreme magnitude/weighted-sum overflow and population semantics |

## 5. Shared test module adequacy

File: tests/test_cross_discipline_capabilities.py, SHA 79a8b3ed68337082d5e5dd4d40ff1a335ccf3c98.

It contains 36 named test methods:
- 31 capability-focused functional/reference tests;
- additional lazy registration, exact integer allocation, overflow, boundary and non-diagnostic assertions.

It is meaningful coverage for the shared tools. It does not include:
- Shannon whitespace-normalization collision;
- crosstab cardinality/output amplification;
- deep recursive propositional input;
- maximum Cronbach matrix resource;
- z-score extreme offset/precision;
- Gini overflow boundaries;
- measured concurrency/timeout/cancellation.

The 200 regression and 8 metamorphic tests add breadth but do not replace these missing boundaries.

## 6. Oracle independence assessment

### 6.1 What exists

- Fixed expected-value tests for selected formulas.
- Generated 200 regression cases across eight shared tools.
- Eight metamorphic invariance tests.
- Validator secondary recomputation for selected capabilities.
- SciPy-based one-sample t-test execution.
- W3C WCAG known contrast fixtures.

### 6.2 What does not exist in the inspected CI evidence

No per-capability independent-oracle receipt containing:
- independently maintained implementation identity;
- pinned oracle package/version or authoritative reference edition;
- independently generated fixture digest;
- exact conventions/units;
- relative/absolute tolerance;
- known-answer and boundary corpus;
- exact source commit;
- independent reviewer where needed.

### 6.3 Correlation risks

- Regression tests compute expected values from the same mathematical formula as the handler; formula transcription errors can be shared.
- Metamorphic tests verify invariants, not the absolute answer.
- OutputValidator recomputation is a second in-repository code path; tests explicitly assert independent_truth_verification=false for safe arithmetic and symbolic math.
- SciPy is both the Statistics implementation dependency and the tested runtime; a passing execution test does not provide an independent comparison unless a separate oracle/fixture path is recorded.
- WCAG known-value fixtures are a stronger standards-based check, but the test does not prove whole-interface accessibility.

**Conclusion:** no A1 independent oracle is established for the 58 capability set by this CI run. A0 structural/deterministic test evidence exists for many tools.

## 7. Highest-priority missing boundaries

| Priority | Capability(s) | Missing test/evidence |
|---|---|---|
| P0 correctness | shannon_diversity | normalized label collision regression |
| P0 resource | categorical_crosstab | unique row/column cardinality and cell-product rejection before allocation |
| P0 parser | propositional_truth_table, propositional_argument_validity | maximum nesting/depth and controlled failure |
| P1 numerical | cronbach_alpha, z_score_standardization, gini_coefficient | large-offset/near-constant/extreme magnitude oracle and stability |
| P1 memory | cronbach_alpha, dna_sequence_analysis | peak RSS at maximum input and concurrency |
| P1 geometry | great_circle_distance, spherical_polygon_area | antipodal, antimeridian, polar, self-intersecting and hemisphere cases |
| P1 physics | projectile_motion, linear_kinematics, work_and_energy | signed values, zero-time, vertical launch and extreme finite boundaries |
| P1 astronomy | kepler_orbital_period | extreme exponent/overflow and versioned constants provenance |
| P1 electronics | ohms_law | router-compatible exactly-two-input schema, signed conventions and near-zero behavior |
| P1 music | midi_pitch_frequency | extreme tuning overflow and octave convention |
| P1 Chemistry | molecule_analysis, chemical_equilibrium | successful RDKit/Cantera adapter runs in a pinned environment |
| P1 Chemistry | reaction_balance | successful ChemPy adapter run and independent stoichiometric oracle |
| P1 ICT | boolean_expression_truth_table | parser recursion/depth, precedence and AST node limits |
| P1 Python | python_static_analysis | parser isolation, byte limit, deep nesting and false-positive/negative corpus |
| P1 all | all 58 | CPU/RSS/latency/output/concurrency/deadline/cancellation evidence |

## 8. Topic/learner evaluation distinction

The CI suite includes:
- 4 subject_topic_benchmark unit tests;
- 7 learning_benchmark unit tests;
- 2 subject_topic_quality unit tests;
- 15 learning_analytics tests.

These test mechanical contracts, quality metadata and analytics calculations. The separate GitHub Actions topic-benchmark job was skipped. No human-scored learner outcome evaluation or full 25-subject topic correctness benchmark is evidenced by this run.

The 200 generated formula cases are deterministic engineering regression fixtures, not curriculum topics or learner data. They should not be treated as the user's requested topic-based evaluation program.

## 9. Integrated test requirement

The minimum integrated learner path remains:
- API request validation;
- internal QuestionRouter grounding;
- explicit subject behavior;
- canonical route/capability selection;
- TaskPlanner manifest binding;
- ExecutionOrchestrator admission and execution;
- EngineOutputValidator release decision;
- separate computation/source-evidence/failure context;
- AIEngine lesson generation;
- final frontend release/citation rendering;
- persistence/replay.

Current tests cover many components and selected component integrations, but no single test demonstrates the entire path. The next implementation plan must add integrated tests only after D-01–D-14 approval and canonical schemas.

## 10. Test adequacy status per capability

For each of the 58 capabilities:
- test_reference_exists = true in the inspected suite;
- exact-commit_ci = pass for the suite;
- direct_matrix = true for 55 pairs, false for 3;
- optional_success_path = unknown for RDKit/Cantera/ChemPy;
- independent_external_oracle = unknown;
- resource_admission = unmeasured;
- integrated_learner_path = not established.

This is the current high-level status. Do not collapse it into a single "tested" badge.

## 11. Next batch

**Batch 255 — Oracle Candidate Selection and Domain Reference Protocol for All 25 Subjects.**

- Select appropriate independent oracle/reference strategies for every capability across all 25 subjects.
- Separate deterministic math/science oracles, standards-based references, empirical language/education benchmarks and qualified professional review.
- Define independence/correlation criteria, tolerances, source authority, version pinning and fixture provenance.
- Avoid introducing paid APIs or dependencies; identify free/local candidates and where no adequate free oracle exists.
- Documentation-only; no tests or dependency changes until owner approval.

## 12. Source evidence

- tests/test_subject_engine_capability_matrix.py — SHA cb4f2c9dfeade61b1159cb5dc80d9a144aadb279.
- tests/test_cross_discipline_capabilities.py — SHA 79a8b3ed68337082d5e5dd4d40ff1a335ccf3c98.
- tests/test_engine_regression_200.py — SHA 274753439b426dd227dc758f7b29ca58cb1c562c.
- tests/test_engine_metamorphic_properties.py — SHA 95dfd43934b27bc9063c3ad5cf85fdcba05f8caa.
- tests/test_chemistry_optional_adapters.py — SHA 15ea9ae2bfd22a85d0596bc597076739f8a1408f.
- tests/test_statistics_probability.py — SHA b58480de444770135a6bdb62a794528ab9d13af5.
- tests/test_engine_edge_cases.py — SHA 7fabf9c2abe20ea3f7beef9aa09314d70f868488.
- tests/test_engine_input_contracts.py — SHA 59bf7500421d4434290d91cb80926208cf1ce2ac.
- tests/test_output_validator.py — SHA 449f9c7ca89a47b5302c89bcb9e1c796cbb5dd44.
- CI run 51945077672, unit job 160604096997.

No tests were run in this batch. No source, test, dependency, CI, API, database, migration, merge or deployment changes were made.
