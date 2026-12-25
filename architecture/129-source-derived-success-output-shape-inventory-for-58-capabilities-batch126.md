# 129 — Source-Derived Success Output Shape Inventory for All 58 Capabilities (Batch 126)

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 126 — Handler output-shape extraction and schema risk audit  
**Document ID:** MINDLOOM-58-OUTPUT-SHAPE-INVENTORY-129  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — static source-derived candidate inventory; no output schemas generated  
**Audited main commit:** `56bb17cee4f6416a10aa33e1bd8664a921ac86aa`  
**Parents:** 119–128  
**Scope:** extract success-output keys and shape variability from all 27 direct and 31 shared-helper handlers; identify output unions, nullable fields, unbounded collections, raw-input echo and serialization risks.  
**Change type:** Documentation only. No application code, tests, dependencies, database, merge or deployment changed. No tests were run.

---

## 0. Executive result

The 58 handlers return substantially more than a generic `{ok: bool}` object. Output shape is domain-specific and several handlers return nested arrays/maps or path-dependent variants.

Current central state:
- no complete typed output schema for any of the 58;
- EngineCapability.output_fields exist only as name lists for the three global shared tools, not as complete typed output schemas;
- subject CapabilitySpec does not declare output fields;
- EngineOutputValidator checks only selected names and selected structural/domain rules;
- output byte caps are not declared per capability.

The output inventory below is source-derived. It records success-path keys and important nested shapes. It is not a JSON Schema: exact optionality, nullability, numeric bounds, ordering, truncation and error unions still require test fixtures and domain review.

## 1. Output schema principles

Every capability output contract must define:
1. success and failure as separate tagged variants;
2. exact required/optional keys;
3. JSON types and nullability;
4. nested array/object schemas;
5. max items, max string length and max serialized bytes;
6. stable error codes rather than arbitrary exception text;
7. provenance/tool/version where a dependency performs the calculation;
8. assumptions and limitations as stable IDs or bounded text;
9. whether user-supplied content is echoed;
10. whether any output field depends on selected solver/model/method.

Do not use one generic `dict[str, Any]` output schema for all 58.

---

## 2. Direct 27 success-output inventory

| Capability ID | Success output keys / nested shape | Important schema risk |
|---|---|---|
| astronomy:kepler_orbital_period | orbital_period_seconds, orbital_period_days, orbital_period_years, model | finite derived values; model/assumption ID |
| bangla:text_profile | bangla_word_count, sentence_count, unique_word_count, bangla_character_count, method | no raw text echo; counts are nonnegative integers |
| biology:dna_sequence_analysis | length_bases, base_counts, known_bases, ambiguous_bases, gc_percent_of_known_bases, complement, reverse_complement, rna_transcript, assumptions | three full-length output strings; output bytes several times input |
| chemistry:molecule_analysis | canonical_smiles, formula, molar_mass_g_mol, atom_count, bond_count, tool | graph atom count vs implicit hydrogen ambiguity; RDKit version/provenance |
| chemistry:reaction_balance | ChemPy path: reactants, products, tool; SymPy path: reactants, products, coefficients, elements, tool, verification | **solver-dependent success shape**; must normalize under one versioned output contract |
| chemistry:chemical_equilibrium | temperature_k, pressure_pa, mole_fractions, tool | map cardinality depends on mechanism; trace species filtered; sum may be <1 |
| computer_science:python_static_analysis | metrics{source_lines,non_empty_lines,ast_node_count,maximum_ast_depth,import_count,function_count,class_count,decision_point_count}, imports, functions, functions_truncated, classes, findings, risk_summary, finding_count, highest_severity | findings/classes/functions arrays; output truncation and max bytes absent |
| economics:market_equilibrium | equilibrium_price, equilibrium_quantity, demand_at_equilibrium, supply_at_equilibrium, consumer_surplus, producer_surplus, supply_intercept_price, demand_choke_price, model | assumptions and derived finite checks; model label |
| economics:price_elasticity | arc_price_elasticity, classification, method | sign/classification enum and midpoint method |
| electronics:ohms_law | exactly two of voltage_v/current_a/resistance_ohm plus equation, model | dynamic output keys depend on which input is missing; needs discriminated output variants |
| english:text_profile | word_count, sentence_count, token_count, entities, average_words_per_sentence, unique_word_count, method; optional text, label, nlp_model | spaCy/no-spaCy paths differ; possible raw text echo; entity list shape |
| geography:great_circle_distance | great_circle_distance_m, great_circle_distance_km, initial_bearing_deg, model | finite numeric output and Earth-radius/model provenance |
| geography:spherical_polygon_area | area_m2, area_km2, model | geometry semantic validity not fully defined |
| ict:base_conversion | decimal, result, source_base, target_base | decimal is Python arbitrary-precision int; unsafe as a language-neutral exact JSON number at max input |
| ict:truth_table | operator, rows | fixed row schema; operator enum |
| ict:boolean_expression_truth_table | variables, rows, row_count, expression | expression echo; rows up to 256; each row has variable assignments and result |
| mathematics:linear_equation | status, equation, degree, standard_form, solutions, verified_solutions, verification, method, solver_status, scope | solutions/verification structures; SymPy method/provenance; solver status enum |
| music:midi_pitch_frequency | midi_note, note_name, frequency_hz, concert_a_hz, formula | finite derived frequency; concert_a_hz echoes effective tuning |
| physics:projectile_motion | model, horizontal_velocity_m_s, vertical_velocity_m_s, flight_time_s, horizontal_range_m, maximum_height_m, gravity_m_s2 | assumptions; optional input defaults must be echoed |
| physics:linear_kinematics | initial_velocity_m_s, acceleration_m_s2, time_s, final_velocity_m_s, displacement_m, average_velocity_m_s, equations, assumption | average_velocity_m_s nullable at t=0 |
| physics:work_and_energy | work_j, kinetic_energy_j, work_angle_deg, assumptions | optional angle default and energy assumptions |
| statistics:descriptive_statistics | n, mean, median, modes, minimum, maximum, range, first_quartile, third_quartile, interquartile_range, population_variance, population_stddev, sample_variance, sample_stddev, quartile_method | modes array up to 100,000; sample variance nullable for n=1 |
| statistics:frequency_table | total, table[{value,frequency,relative_frequency}] | up to 100,000 output rows |
| statistics:pearson_correlation | n, pearson_r, population_covariance, interpretation_limit | finite coefficient and fixed interpretation warning |
| statistics:one_sample_t_test | test, n, sample_mean, null_hypothesis_mean, t_statistic, degrees_of_freedom, p_value, alternative, confidence_level, confidence_interval{low,high}, cohens_d, interpretation_limit, tool, tool_version | SciPy provenance; CI and effect size; null/undefined handling |
| statistics:probability_distribution | operation-dependent union: stats→moments; interval→interval{low,high}; cdf/pdf/pmf→kind,operation,input,value; parameters,tool,note | **discriminated output union required**; distribution-specific moments differ |
| statistics:hypothesis_test | test, test-specific statistic key, p_value, alternative, sample_sizes, interpretation, tool, tool_version; optional confidence interval | **12 test-dependent statistic fields/structures**; confidence interval only for supported tests |

### 2.1 Direct output conflicts and unresolved semantics

**Chemistry reaction balance**
- ChemPy returns `reactants`, `products`, `tool`.
- internal SymPy returns `reactants`, `products`, `coefficients`, `elements`, `tool`, `verification`.
- Both cannot be treated as one stable output schema without a normalization adapter.
- The result must also distinguish unique, non-unique/underdetermined and no-solution states.

**Ohm's law**
- success output dynamically includes the two solved/known electrical quantities;
- an output schema should use explicit variants or a stable object with nullable fields and a supplied/derived marker for each value;
- do not allow ambiguous missing-vs-null semantics.

**English text profile**
- lightweight path returns text statistics;
- spaCy path may return text/label/nlp_model/entities in addition;
- request-supplied model selection is not acceptable as a public output provenance source;
- avoid echoing full learner text in the output unless a separate explicit need exists.

**Statistics distribution and hypothesis tests**
- one flat schema with every possible statistic optional is too permissive;
- use a discriminator on operation/test and a separate output model per branch;
- nulls for undefined mathematical values must be explicit and distinguished from missing.

---

## 3. Shared helper 31 success-output inventory

Source: `src/engines/cross_discipline_capabilities.py`.

| Capability ID | Success output keys / nested shape | Important schema risk |
|---|---|---|
| accounting_finance:financial_ratios | ratios{current_ratio,debt_to_equity,gross_margin,operating_margin,net_margin}, definitions, limitations | nested fixed maps; currency/period context absent |
| arts_design:color_contrast | contrast_ratio, wcag_aa_normal_text, wcag_aa_large_text, wcag_aaa_normal_text, wcag_aaa_large_text, standard, limitations | boolean thresholds plus numeric ratio |
| business_management:break_even_analysis | contribution_per_unit, contribution_margin_ratio, break_even_units_exact, break_even_units_whole, break_even_revenue_at_whole_units, assumption, limitations | exact units may be fractional; whole units integer |
| business_management:unit_economics | customer_acquisition_cost, monthly_contribution_per_customer, simple_steady_state_ltv, ltv_to_cac_ratio, ltv_status, payback_months, limitations | ltv_to_cac_ratio nullable; ltv_status enum |
| engineering:axial_member_analysis | axial_stress_mpa, engineering_strain, axial_extension_mm, yield_safety_factor, loading, assumptions[], limitations | loading enum tension/compression/zero |
| health_sports_science:session_training_load | session_count, total_session_load_arbitrary_units, sessions[{session_rpe,duration_minutes,load_arbitrary_units}], method, limitations | nested output up to 500 rows |
| history:chronology_audit | events[{label,date,source,...}], event_count, duplicate_dates, limitations | output event list up to 500; remove internal _ordinal from public schema if not needed |
| law:legal_citation_completeness | citation_record, completeness, limitations | citation_record optional fields vary; completeness enum |
| philosophy_ethics:argument_structure | premises[], conclusion, inferential_link, premise_count, structure_complete, limitations | echoes learner-authored text; bound output strings |
| political_science:dhondt_seat_allocation | method, total_votes, results[], allocation_order[], tie_break, limitations; quotient{numerator,denominator} | allocation_order up to 10,000; integer exactness/tie semantics |
| psychology:likert_scale_score | scored_items[{label,raw_response,reverse_scored,score}], answered_items, missing_items, total_score, mean_score, scale_minimum, scale_maximum, limitations | echoes labels and raw response; up to 200 rows |
| sociology_anthropology:categorical_crosstab | row_field, column_field, total_records, column_categories[], rows[{category,cells{},row_percentages{}}], limitations | dense cells can amplify to 100M; output schema must be sparse or capped |
| accounting_finance:straight_line_depreciation | depreciable_amount, annual_depreciation, monthly_depreciation, method, limitations | numeric decimal semantics |
| business_management:discounted_cash_flow | net_present_value, present_value_by_period[], decision_rule, limitations | period array up to 200; decimal/currency policy |
| arts_design:hsl_color_harmony | input, hsl{hue_degrees,saturation_percent,lightness_percent}, harmonies{complementary[],analogous[],triadic[]}, limitations | fixed palette array sizes; hex format |
| engineering:simply_supported_beam_center_load | support_reaction_each_n, maximum_bending_moment_n_m, maximum_midspan_deflection_mm, model, limitations | unit-labelled outputs; design disclaimer |
| philosophy_ethics:propositional_truth_table | variables[], rows[], classification, limitations | rows up to 256; nested variable assignment/result |
| political_science:largest_remainder_allocation | method, total_votes, results[], limitations; each result has remainder_numerator/remainder_denominator | integer exactness and tie policy |
| psychology:cronbach_alpha | cronbach_alpha, respondent_count, item_count, item_variances[], total_score_variance, limitations | item_variances up to 200; numeric precision |
| sociology_anthropology:shannon_diversity | total_observations, category_count, shannon_entropy_nats, effective_number_of_categories, proportions{}, limitations | map up to 1,000 categories |
| health_sports_science:weekly_training_load_summary | daily_loads[7], weekly_load, mean_daily_load, population_standard_deviation, training_monotony, training_strain, method, limitations | monotony/strain can be null when SD=0 |
| history:timeline_interval_analysis | start_date, end_date, elapsed_days, elapsed_weeks, inclusive_calendar_days, limitations | ISO date strings and integer days |
| law:irac_structure_check | structure{issue,rule,application,conclusion}, word_counts{}, total_words, structure_complete, limitations | echoes up to 20,000 chars |
| accounting_finance:cash_conversion_cycle | days_sales_outstanding, days_inventory_outstanding, days_payables_outstanding, cash_conversion_cycle_days, limitations | can return negative cycle; no positivity assumption |
| arts_design:palette_contrast_audit | background, results[{foreground,contrast_ratio,wcag_aa_normal_text,wcag_aa_large_text,wcag_aaa_normal_text}], passing_aa_normal_text, limitations | up to 50 results |
| business_management:inventory_turnover | average_inventory, inventory_turnover, days_inventory_outstanding, limitations | zero/undefined handling |
| engineering:thermal_expansion | length_change_m, final_length_m, length_change_mm, model, limitations | final length domain; signed delta |
| philosophy_ethics:propositional_argument_validity | valid, classification, variables[], counterexamples[], limitations | up to 256 counterexamples? actual bound depends on max 8 variables and should be confirmed |
| political_science:voter_turnout | turnout_percent, valid_ballots, invalid_ballots, valid_ballot_percent_of_cast, limitations | valid_ballot_percent_of_cast nullable when cast=0 |
| psychology:z_score_standardization | mean, population_standard_deviation, z_scores[], method, limitations | z_scores length equals input 2–10,000; fixed population SD |
| sociology_anthropology:gini_coefficient | gini_coefficient, population_count, method, limitations | finite [0,1] expectation needs oracle/domain proof |

### 3.1 Shared helper output details still needing exact schema review

- Several nested outputs contain labels, citations, assumptions or limitations strings copied from input or code.
- Some helper output fields can be nullable at mathematical boundaries.
- Output arrays/maps are bounded by input limits except categorical_crosstab's dense product.
- A few output field semantics (e.g. quotient numerator/denominator, item_variances, event duplicate representation) need direct fixture-based schema verification.
- The success-key inventory does not list error outputs; all helpers use a shared failure helper returning `ok=false` and bounded error text, but a stable error-code union is still absent.

---

## 4. Common output contract issues

### 4.1 Success/failure union

Many handlers return:
- success: `{ok: true, ...}`;
- failure: `{ok: false, error: "..."}`;
- some native adapters additionally return `detail` with exception class name;
- some handlers return status or metadata only in certain branches.

Replace arbitrary error strings with stable code enum + safe message ID. Preserve a separate internal diagnostic ID; never expose stack traces.

### 4.2 Null vs missing

Known nullable or conditional fields:
- physics:linear_kinematics.average_velocity_m_s at t=0;
- statistics:descriptive_statistics.sample_variance/sample_stddev for n=1;
- statistics:probability_distribution values at infinite/undefined boundaries;
- statistics:hypothesis_test confidence interval only for supported tests;
- business_management:unit_economics.ltv_to_cac_ratio when CAC=0; LTV status separately;
- health_sports_science:weekly_training_load_summary training_monotony/strain when SD=0;
- political_science:voter_turnout.valid_ballot_percent_of_cast when ballots_cast=0;
- other fields require branch-specific source confirmation.

The output schema must distinguish explicit null, omitted field and unavailable result.

### 4.3 Arbitrary precision and JavaScript

`ict:base_conversion.decimal` is an arbitrary-precision Python integer. At the 4,096-character input maximum, it is not safely representable as a JavaScript Number. The exact decimal result should be serialized as a canonical string in a versioned output schema or the accepted input bound must be reduced to a proven interoperable range.

D'Hondt and largest-remainder integer numerators/denominators also need exactness policy if they can exceed JavaScript's safe integer range.

### 4.4 Raw input echo and privacy

Outputs that echo user-supplied data:
- English text profile may include original text;
- Boolean expression output includes expression;
- chronology and IRAC echo labels/source/text;
- argument structures echo premises/conclusion;
- Likert results echo labels and raw response;
- categorical crosstab echoes category labels and field names.

The output contract should define whether raw echo is necessary. Prefer references/digests or bounded excerpts where the learner does not need the full input repeated.

### 4.5 Output amplification

High-risk:
- DNA sequence: three derived strings;
- crosstab: dense matrix;
- frequency table: 100,000 rows;
- descriptive modes: up to 100,000 values;
- Python static findings/functions/classes;
- D'Hondt allocation_order: up to 10,000 rows;
- cronbach item_variances: up to 200;
- voice/lesson output is outside the 58 but also needs response-byte caps.

A per-capability max_output_bytes and max_output_items must be enforced before persistence/HTTP serialization.

---

## 5. Required output-schema derivation process

For each of the 58:
1. inspect every success return path;
2. inspect every failure return path;
3. inspect all conditional branches and dependency-specific variants;
4. extract nested arrays/maps and their item types;
5. identify nullability and default echoes;
6. build fixtures for every branch;
7. compare actual handler output to candidate schema;
8. independently validate numerical invariants;
9. add output byte/item limits;
10. version and freeze the schema.

Do not infer schema from one successful unit test. Do not infer nested object fields from a name. If output keys vary by solver/test/operation, use discriminated unions.

---

## 6. Immediate schema priorities

1. Pilot A linear_kinematics: nullable average_velocity at t=0.
2. Pilot B base_conversion: exact arbitrary-precision decimal output migration.
3. Chemistry reaction_balance: normalize ChemPy/SymPy output variants.
4. Statistics probability_distribution: operation-discriminated union.
5. Statistics hypothesis_test: test-discriminated union.
6. Electronics ohms_law: two-of-three output union.
7. English text_profile: spaCy/no-spaCy variant and remove unnecessary raw text echo.
8. Biology DNA: output streaming/summary mode.
9. Sociology crosstab: sparse output before schema freeze.
10. Psychology and political science helper outputs: nested matrix/integer exactness.

---

## 7. Exit state

| Evidence | Status |
|---|---|
| 58 success-output key inventory | FIRST PASS COMPLETE |
| 58 typed output schemas | 0/58 |
| 58 failure-code unions | NOT CENTRALIZED |
| Nested array/map schemas | SOURCE-DERIVED, NOT VALIDATED |
| Nullable output rules | PARTIAL SOURCE INVENTORY |
| Solver/operation discriminated unions | REQUIRED, NOT IMPLEMENTED |
| Output byte/item limits | NOT APPROVED |
| Independent output oracle coverage | INCOMPLETE |
| Tests run | NO |
| Production admission | NOT APPROVED |

**Final status:** IN_RESEARCH / DRAFT. This output inventory is the source baseline for generating capability-specific output schemas; it is not a certification of correctness or serialization safety.

---

## References

1. `src/engines/cross_discipline_capabilities.py` — all 31 shared helper success/failure paths.
2. `src/engines/astronomy_engine.py`, `bangla_engine.py`, `biology_engine.py`, `chemistry_engine.py`, `economics_engine.py`, `electronics_engine.py`, `english_engine.py`, `geography_engine.py`, `ict_engine.py`, `mathematics_engine.py`, `music_engine.py`, `physics_engine.py`, `statistics_engine.py`, `python_static_analysis.py`.
3. Main source commit `56bb17cee4f6416a10aa33e1bd8664a921ac86aa`.
4. [128 — Complete 58-Capability Contract Parity & Schema Migration Baseline](128-complete-58-capability-contract-parity-and-schema-migration-baseline-batch125.md).
