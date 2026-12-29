# D-01 Output Model Union, Error Variant and Serialization Contract for All 111 Identities — Batch 395

**Document ID:** MINDLOOM-ARCH-400  
**Research batch:** 395  
**Status:** IN_RESEARCH / DRAFT — output schema and serialization audit; no output models/tests created  
**Application source baseline:** main 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Parent:** Documents 382–399  
**Decision:** D-01 remains PENDING owner approval

---

## 1. Executive result

The output contract has multiple distinct layers:
1. handler result;
2. subject-engine or global-tool execution envelope;
3. OutputValidator receipt;
4. ExecutionOrchestrator result;
5. API/lesson display projection.

These must not be collapsed into one generic result object.

The 111 identities require 111 output-model references, but the current code does not have typed output models. Several handlers return output unions or nullable fields. Current output limits also conflict with handler input limits:
- descriptive_statistics can return up to 100,000 modes;
- frequency_table can return up to 100,000 table rows;
- OutputValidator generic lists are capped at 10,000;
- categorical_crosstab can produce a 10,000 × 10,000 cell matrix from 10,000 records in the worst cardinality case;
- DNA sequence output can contain three separate strings of up to two million characters each;
- knowledge retrieval can return up to 30 matches with passage text up to 200,000 characters each.

A total serialized output-byte budget is not defined in the inspected path. These are release blockers for the affected output models until measured caps and admission rules exist.

## 2. Output envelope layers

### 2.1 Subject capability handler result

Direct/shared handlers return a dict with an ok boolean plus capability-specific fields. Failure variants commonly return ok=false and error, sometimes detail. The handler result is the inner domain result, not the subject execution envelope.

### 2.2 Subject execution envelope

DemandDrivenSubjectEngine.execute returns:
- ok;
- status: executed or execution_failed, or an earlier failure status;
- subject;
- subject_version;
- capability;
- capability_version;
- result: inner handler result.

GlobalCore.route adds canonical subject and engine_version around the engine result. It must preserve the exact inner result and must not reinterpret its domain fields.

### 2.3 Global tool execution envelope

EngineRegistry.execute returns:
- ok;
- status;
- capability;
- result: inner global handler result.

Current EngineRegistry checks that result is a dict containing an ok key, but then coerces result.ok with bool(). This is weaker than DemandDrivenSubjectEngine, which requires an actual bool. The output model must require strict boolean ok and the registry implementation must not turn a string such as "false" into success.

### 2.4 OutputValidator receipt

OutputValidator returns a separate receipt:
- ok;
- status;
- release_decision;
- display_allowed;
- checks;
- independent_truth_verification;
- warning;
- error for blocked cases.

The current receipt always sets independent_truth_verification=false. A ready_with_checks or needs_review result is not proof of factual correctness.

### 2.5 ExecutionOrchestrator result

ExecutionOrchestrator returns:
- ok;
- status: no_matching_capability, partially_executed, executed or execution_failed;
- plan_status;
- subject;
- question;
- executions array;
- available_capabilities.

Each execution may contain its global/subject envelope, validation receipt and release_status. This orchestration object is not the handler output model and should not be reused as the capability-specific output schema.

## 3. Complete output model identity scope

| Output family | Identity count | Model strategy |
|---|---:|---|
| inherited domain_query | 25 | shared KnowledgeRetrievalOutputV1 model |
| inherited knowledge_search | 25 | same shared output model, separate contract identity/policy |
| direct custom | 27 | capability-specific output models or proven reusable union |
| shared custom | 31 | capability-specific output models; reusable only with E2 equivalence proof |
| global tools | 3 | three global tool output models |
| **Total** | **111** | **111 output model references** |

## 4. Inherited base output — 50 identities

Both domain_query and knowledge_search use the same _search_knowledge handler and output shape.

Success result:
- ok=true;
- status: evidence_found or no_approved_evidence;
- matches: up to 30;
- citations: up to 30;
- coverage;
- approved_passage_count;
- matched_passage_count;
- shared_rag_status;
- warning: null when evidence exists, explanatory string when no approved evidence;
- verification_scope.

Nested match:
- id;
- text;
- source;
- review;
- retrieval;
- content_sha256 for in-memory passage matches.

Nested citation:
- passage_id;
- title;
- filename;
- locator;
- document_sha256;
- reviewer;
- reviewed_at.

Important variants:
- in-memory retrieval metadata uses matched_terms, query_terms and coverage;
- shared RAG retrieval metadata uses method and rank;
- shared store may report shared_store_unavailable or shared_store_error;
- no_approved_evidence still returns ok=true.

The output model must discriminate status and allow the two retrieval metadata variants. No approved evidence must be rendered as an evidence-unavailable state, not as a subject answer.

## 5. Direct custom outputs — 27

| Subject | Capability | Success output model fields / nested shape | Nullability / variant |
|---|---|---|---|
| astronomy | kepler_orbital_period | orbital_period_seconds, orbital_period_days, orbital_period_years, model | numeric finite |
| bangla | text_profile | bangla_word_count, sentence_count, unique_word_count, bangla_character_count, method | numeric counts |
| biology | dna_sequence_analysis | length_bases, base_counts{A,C,G,T,N}, known_bases, ambiguous_bases, gc_percent_of_known_bases, complement, reverse_complement, rna_transcript, assumptions[] | gc_percent nullable when all bases are N |
| chemistry | molecule_analysis | canonical_smiles, formula, molar_mass_g_mol, atom_count, bond_count, tool | tool/dependency variant; failure may include detail |
| chemistry | reaction_balance | reactants[], products[], tool; fallback may add coefficients[], elements[], verification | ChemPy vs SymPy fallback union |
| chemistry | chemical_equilibrium | temperature_k, pressure_pa, mole_fractions, tool | solver/dependency variant |
| economics | market_equilibrium | equilibrium_price, equilibrium_quantity, demand_at_equilibrium, supply_at_equilibrium, consumer_surplus, producer_surplus, supply_intercept_price, demand_choke_price, model | producer_surplus/supply_intercept_price may be null |
| economics | price_elasticity | arc_price_elasticity, classification, method | numeric finite |
| electronics | ohms_law | voltage_v, current_a, resistance_ohm, equation, model | input has exactly two known values; result has all three derived/known values |
| english | text_profile | word_count, sentence_count, token_count, entities[], nlp_model OR word_count, sentence_count, average_words_per_sentence, unique_word_count, method | spaCy vs standard-library fallback union |
| geography | great_circle_distance | great_circle_distance_m, great_circle_distance_km, initial_bearing_deg, model | bearing nullable for coincident points |
| geography | spherical_polygon_area | area_m2, area_km2, model | numeric finite |
| ict | base_conversion | decimal, result, source_base, target_base | result string |
| ict | truth_table | operator, rows[{A, optional B, Y}] | unary NOT vs binary operators produce different row shape |
| ict | boolean_expression_truth_table | variables[], rows[{variable values, Y}], row_count, expression | row object keys depend on variable set |
| mathematics | linear_equation | equation, degree, standard_form, solutions[], verified_solutions, verification, method, solver_status, scope | solved/unsolved/error variants; roots may have exact and decimal forms |
| music | midi_pitch_frequency | midi_note, note_name, frequency_hz, concert_a_hz, formula | numeric frequency |
| physics | projectile_motion | model, horizontal_velocity_m_s, vertical_velocity_m_s, flight_time_s, horizontal_range_m, maximum_height_m, gravity_m_s2 | numeric finite |
| physics | linear_kinematics | initial_velocity_m_s, acceleration_m_s2, time_s, final_velocity_m_s, displacement_m, average_velocity_m_s, equations, assumption | average_velocity nullable at t=0 |
| physics | work_and_energy | work_j, kinetic_energy_j, work_angle_deg, assumptions | numeric finite |
| statistics | descriptive_statistics | n, mean, median, modes[], minimum, maximum, range, quartiles, IQR, population/sample variance and stddev, quartile_method | sample variance/stddev nullable when n=1; modes can be very large |
| statistics | frequency_table | total, table[{value,frequency,relative_frequency}] | table can have up to 100,000 rows |
| statistics | pearson_correlation | n, pearson_r, population_covariance, interpretation_limit | numeric finite |
| statistics | probability_distribution | stats moments OR interval{low,high} OR value scalar/vector with input/operation/kind/parameters/tool/note | operation-discriminated output; values/endpoints may be null for non-finite/infinite cases |
| statistics | hypothesis_test | test, statistic field by test family, p_value, alternative, sample_sizes, interpretation, tool/tool_version, optional df/CI | 12 test-specific statistic names and sample-size structures |
| statistics | one_sample_t_test | test, n, sample_mean, null_hypothesis_mean, t_statistic, degrees_of_freedom, p_value, alternative, confidence_level, confidence_interval{low,high}, cohens_d, interpretation_limit, tool, tool_version | cohens_d may be null for zero sample SD |
| computer_science | python_static_analysis | valid_syntax, metrics, imports[], functions[], functions_truncated, classes[], findings[], risk_summary, analysis_scope | syntax-error branch has ok=true/valid_syntax=false; parser/resource errors are separate failures |

## 6. Shared custom outputs — 31

| Subject | Capability | Success output structure |
|---|---|---|
| accounting_finance | financial_ratios | ratios object + definitions object + limitations |
| accounting_finance | straight_line_depreciation | depreciable_amount, annual_depreciation, monthly_depreciation, method, limitations |
| accounting_finance | cash_conversion_cycle | days_sales_outstanding, days_inventory_outstanding, days_payables_outstanding, cash_conversion_cycle_days, limitations |
| arts_design | color_contrast | contrast_ratio, WCAG AA/AAA pass booleans, standard, limitations |
| arts_design | hsl_color_harmony | input, hsl{hue_degrees,saturation_percent,lightness_percent}, harmonies{complementary,analogous,triadic}, limitations |
| arts_design | palette_contrast_audit | background, results[{foreground,contrast_ratio,WCAG booleans}], passing_aa_normal_text, limitations |
| business_management | break_even_analysis | contribution_per_unit, contribution_margin_ratio, break_even_units_exact, break_even_units_whole, break_even_revenue_at_whole_units, assumption, limitations |
| business_management | unit_economics | customer_acquisition_cost, monthly_contribution_per_customer, simple_steady_state_ltv, ltv_to_cac_ratio, ltv_status, payback_months, limitations |
| business_management | discounted_cash_flow | net_present_value, present_value_by_period[{period,cash_flow,discount_factor,present_value}], decision_rule, limitations |
| business_management | inventory_turnover | average_inventory, inventory_turnover, days_inventory_outstanding, limitations |
| engineering | axial_member_analysis | axial_stress_mpa, engineering_strain, axial_extension_mm, yield_safety_factor, loading, assumptions, limitations |
| engineering | simply_supported_beam_center_load | support_reaction_each_n, maximum_bending_moment_n_m, maximum_midspan_deflection_mm, model, limitations |
| engineering | thermal_expansion | length_change_m, final_length_m, length_change_mm, model, limitations |
| health_sports_science | session_training_load | session_count, total_session_load_arbitrary_units, sessions[{session,duration_minutes,session_rpe,load_arbitrary_units}], method, limitations |
| health_sports_science | weekly_training_load_summary | daily_loads, weekly_load, mean_daily_load, population_standard_deviation, training_monotony, training_strain, method, limitations |
| history | chronology_audit | events[] sorted by date, event_count, duplicate_dates[], limitations |
| history | timeline_interval_analysis | start_date, end_date, elapsed_days, elapsed_weeks, inclusive_calendar_days, limitations |
| law | legal_citation_completeness | citation_record object, completeness object, limitations |
| law | irac_structure_check | structure object, word_counts object, total_words, structure_complete, limitations |
| philosophy_ethics | argument_structure | premises[], conclusion, inferential_link, premise_count, structure_complete, limitations |
| philosophy_ethics | propositional_truth_table | variables[], rows[], classification, limitations |
| philosophy_ethics | propositional_argument_validity | valid, classification, variables[], counterexamples[], limitations |
| political_science | dhondt_seat_allocation | method, results[{party,votes,seats}], allocation_order[], tie_break, limitations |
| political_science | largest_remainder_allocation | method, total_votes, results[{party,votes,quota,base_seats,remainder,seats}], limitations |
| political_science | voter_turnout | turnout_percent, valid_ballots, invalid_ballots, valid_ballot_percent_of_cast, limitations |
| psychology | likert_scale_score | scored_items[], answered_items, missing_items, total_score, mean_score, scale_minimum, scale_maximum, limitations |
| psychology | cronbach_alpha | cronbach_alpha, respondent_count, item_count, item_variances[], total_score_variance, limitations |
| psychology | z_score_standardization | mean, population_standard_deviation, z_scores[], method, limitations |
| sociology_anthropology | categorical_crosstab | row_field, column_field, total_records, column_categories[], rows[{category,count,cells{},row_percentages{}}], limitations |
| sociology_anthropology | shannon_diversity | total_observations, category_count, shannon_entropy_nats, effective_number_of_categories, proportions[], limitations |
| sociology_anthropology | gini_coefficient | gini_coefficient, population_count, method, limitations |

Nullable shared outputs:
- unit_economics simple_steady_state_ltv and ltv_to_cac_ratio may be null at zero churn;
- axial_member_analysis yield_safety_factor may be null at zero stress;
- weekly_training_load_summary monotony/strain may be null when daily-load standard deviation is zero;
- any explicit nullable fields must be represented as null in the output model, not silently omitted.

## 7. Global tool output contracts — 3

| Tool | Inner handler result | Registry envelope |
|---|---|---|
| safe_arithmetic | ok, expression, value OR ok=false/error | ok, status, capability, result |
| symbolic_math | equation, degree, standard_form, solutions[{exact,decimal}], verified_solutions, verification, method, solver_status, scope OR failure variant | ok, status, capability, result |
| graph_engine | ok, steps[], engine; graph steps contain say/text/graph/hold; graph contains xs/ys/bounds/points/expression/state | ok, status, capability, result |

The outer EngineRegistry result must not be flattened into the inner output model. Its current ok coercion is weaker than the subject engine output check and must be corrected under the approved output contract.

## 8. Failure and status unions

### 8.1 Handler failure variants

Common handler failure:
- ok=false;
- error string;
- optional detail for selected Chemistry paths.

Engine execution failure:
- ok=false;
- status such as invalid_input, capability_disabled, load_failed, execution_error, execution_failed or invalid_engine_output;
- optional missing_fields;
- error category/type.

Global EngineRegistry failure:
- ok=false;
- status such as capability_unavailable, subject_not_supported, invalid_input, execution_error or execution_failed;
- optional capability/missing_fields/error/result.

These are not interchangeable. The output schema must model the layer where the failure occurred.

### 8.2 Special ok/status cases

- python_static_analysis may return ok=true with valid_syntax=false. Syntax validity is a separate discriminator from handler success.
- domain_query/knowledge_search may return ok=true with status=no_approved_evidence. This is not a factual answer.
- graph_engine may return ok=false with empty steps when graph generation fails.
- shared handlers return ok=false/error through _failure.
- OutputValidator can return ok=true with release_decision=needs_review and display_allowed=true; this is not independent truth verification.
- ExecutionOrchestrator can return ok=true/status=partially_executed if some executions succeeded and others failed.

## 9. Current output-validator bounds and contradictions

OutputValidator.safe_structure currently permits:
- nesting depth up to 8;
- dictionaries up to 256 keys;
- keys up to 128 characters;
- strings up to 2,000,000 characters;
- lists/tuples up to 10,000 items;
- finite floats only.

These bounds conflict with some handler output maxima:

| Capability/output | Handler possible size | Validator behavior |
|---|---|---|
| descriptive_statistics.modes | up to 100,000 modes when every value is tied | generic list cap 10,000 blocks output |
| frequency_table.table | up to 100,000 unique values | generic list cap 10,000 blocks output |
| categorical_crosstab.rows × cells | up to 10,000 × 10,000 cells in worst distinct-category case | not allowlisted; if later enabled, potential output explosion |
| biology DNA strings | three strings each up to 2,000,000 chars | per-string limit permits each; total serialized response can exceed 6 MB |
| knowledge retrieval matches | up to 30 × 200,000-character passage text | per-string limit permits each; total output may be around 6 MB before metadata/JSON overhead |
| graph steps | multiple repeated 240-point xs/ys arrays | no total serialized byte cap; step validation checks equal lengths/finite values but no array max |
| python static analysis findings | AST up to 20,000 nodes; output list caps not uniformly aligned to AST size | generic 10,000 list cap may reject large result |

The output contract needs independent limits for:
- per-field character count;
- array length;
- nested matrix cells;
- total serialized UTF-8 bytes;
- output generation memory;
- lesson/display projection bytes.

A per-string cap does not imply a total response cap.

## 10. Categorical cross-tabulation output expansion

Input records are capped at 10,000, but the handler derives unique row and column categories from the records. In the worst case, every record has a unique row category and unique column category. The returned structure creates a full cell mapping for every row across every column category.

This permits a theoretical 10,000 × 10,000 = 100,000,000 cell structure from only 10,000 input records. The input cardinality cap is therefore not a safe output complexity cap.

Required future correction:
- impose explicit max distinct row categories;
- impose explicit max distinct column categories;
- impose max total cells before constructing the matrix;
- support sparse output if approved;
- include zero-count cell behavior explicitly;
- enforce total output bytes and memory before materialization.

No implementation was made.

## 11. Serialization rules

Every output model must define:
- exact success/failure discriminator;
- strict boolean ok;
- required/optional/nullable fields;
- nested object schemas;
- array cardinality and ordering;
- maximum string/array/matrix/total bytes;
- finite-number policy;
- unit and precision metadata;
- default/assumption provenance;
- unknown output key behavior;
- serialization alias and version;
- safe error-code mapping.

Recommended:
- forbid undeclared output fields in V1;
- preserve nulls where semantically meaningful;
- do not omit nullable fields silently;
- use stable enum values, not free-form exception messages;
- serialize large exact integers as JSON integers only within approved interoperable range, otherwise decimal strings;
- use decimal strings for exact currency values in a future versioned finance contract;
- avoid embedding raw source text/learner code in outputs beyond approved bounded display.

## 12. Output size/admission policy

The output model must not be the only resource control. Admission policy must reserve worst-case output size before handler execution.

Required:
- max output bytes per capability;
- max nested elements/cells;
- maximum string bytes;
- maximum serialized graph points/steps;
- max retrieval passage text/total citations;
- max DNA output length and whether all three sequence strings are returned;
- truncation/streaming policy where permitted;
- stable truncation metadata and omitted count;
- no silent truncation that changes mathematical results.

If the full output cannot be safely serialized, return a bounded capability_limit_exceeded or output_unavailable status, not a partial unmarked result.

## 13. Findings

| ID | Severity | Finding |
|---|---|---|
| OUT395-01 | BLOCKER | no typed output models for the 111 identities |
| OUT395-02 | HIGH | handler result, engine envelope, validator receipt and orchestrator result are distinct but not governed by one contract |
| OUT395-03 | HIGH | EngineRegistry coerces handler ok with bool() instead of requiring strict bool |
| OUT395-04 | BLOCKER | frequency_table/descriptive_statistics handler outputs can exceed OutputValidator's 10,000 list cap |
| OUT395-05 | BLOCKER | categorical_crosstab may materialize up to 100 million cells |
| OUT395-06 | HIGH | DNA and knowledge retrieval can produce multi-megabyte results without total byte caps |
| OUT395-07 | HIGH | graph output has repeated arrays and no total output byte cap |
| OUT395-08 | HIGH | Chemistry, English, Statistics and Python analysis have output unions requiring discriminators |
| OUT395-09 | HIGH | failure errors may include raw exception text and inconsistent fields |
| OUT395-10 | HIGH | no_evidence and syntax-invalid outputs can have ok=true with non-answer/non-validity status |
| OUT395-11 | HIGH | nullable fields and optional fields are not uniformly distinguished |
| OUT395-12 | HIGH | OutputValidator only validates successful outputs; failure union is not typed |

## 14. Acceptance gates

- [ ] All 111 identities have output model refs.
- [ ] Inner handler output is distinct from execution/registry envelope.
- [ ] OutputValidator receipt is distinct from handler output.
- [ ] ExecutionOrchestrator result is distinct from lesson display payload.
- [ ] Strict boolean ok is required at all layers.
- [ ] Every dynamic output variant has a discriminator.
- [ ] Every nullable field is explicit.
- [ ] Failure unions cover actual handler/loader/registry errors.
- [ ] All output arrays/matrices have safe cardinality limits.
- [ ] Total UTF-8 output byte cap is enforced.
- [ ] frequency_table and descriptive_statistics output bounds reconcile with validator limits.
- [ ] categorical_crosstab output expansion is bounded before allocation.
- [ ] DNA and knowledge retrieval have total output budgets.
- [ ] Graph output points/steps/bytes are bounded.
- [ ] No raw exception text is exposed publicly.
- [ ] No-evidence and syntax-invalid variants cannot be mistaken for factual/valid results.

## 15. Status and next batch

D-01 remains PENDING. Output unions and envelope layers are mapped across all 111 identities. The current output validator's generic list cap conflicts with two statistics handlers, and categorical_crosstab has a potentially explosive dense output. Total serialized output byte budgets are absent. No output models, serializers, validators, source, tests, dependencies, API, database, migration, PR, merge or deployment changed.

**Next Batch 396 — D-01 Output Complexity Budgets, Streaming/Truncation Semantics and Bounded Materialization Design.**

- Derive output complexity bounds for every large-output capability.
- Define max serialized bytes, arrays, matrices, strings and nested depth per identity.
- Design safe sparse/streaming/truncation variants without changing mathematical semantics.
- Reconcile handler limits with OutputValidator and lesson/API response limits.
- Documentation-only; no implementation or tests created.
