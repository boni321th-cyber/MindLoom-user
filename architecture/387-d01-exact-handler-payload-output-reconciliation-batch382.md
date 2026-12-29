# D-01 Exact Handler Payload/Output Reconciliation for 58 Capabilities and Three Global Tools — Batch 382

**Document ID:** MINDLOOM-ARCH-387  
**Research batch:** 382  
**Status:** IN_RESEARCH / DRAFT — source-span reconciliation; no model/schema/test changes  
**Application source baseline:** current main HEAD 9fc8cbb210a758fcd88481487e007f64ad81f6ac (Batch 375 reverified)  
**Parent:** Documents 384–386  
**Decision:** D-01 remains PENDING owner approval

---

## 1. Executive result

This batch reconciles the model blueprint with actual handler payload reads, declaration-level required fields, branch-dependent inputs, defaults and output keys for all 58 subject capabilities and three global tools.

### Reconciliation result

- 58/58 custom subject capability IDs (27 direct + 31 shared) were located in source declarations; 50 inherited base capability identities are separately declared by SourceGroundedSubjectEngine for every subject engine.
- 3/3 global EngineCapability records were located.
- 61 custom/global handler contracts were inspected at source level; the 50 inherited base identities share two source handlers and are documented in Batch 384.
- 61 custom/global success/error output shapes were inspected at source level; inherited query output variants are documented in Batch 384.
- The source has no capability-level Pydantic input/output model refs (Batch 379).
- No schema classes or fixtures were created.

The key result is that required_fields is not a complete input schema. It is only an execution-boundary key-presence list. Actual handlers add optional/default fields, conditional branch fields, nullable values, type coercions, array limits and cross-field conditions. Several handler outputs are unions or differ by backend. A single flat model inferred from required_fields would be incorrect.

## 2. Source evidence register

| Source file | Current main blob SHA | Contract coverage |
|---|---|---|
| src/engines/astronomy_engine.py | f1b1b8790513eb5b6bbaa377e79547ca064c829b | kepler_orbital_period |
| src/engines/bangla_engine.py | 41193fcea8ee63c511a19688ff113d1fbbd75fc0 | text_profile |
| src/engines/biology_engine.py | adc6aa59fbb49af3367d29867ca3fa83155e0079 | dna_sequence_analysis |
| src/engines/chemistry_engine.py | 8afcae3d504298c1fec81ede450db8128a73f0b4 | molecule_analysis, reaction_balance, chemical_equilibrium |
| src/engines/economics_engine.py | c244114af66e44cfce0943791c7216c437ffbbfb | market_equilibrium, price_elasticity |
| src/engines/electronics_engine.py | 35d01b8770ce057fa6168b5fa18d3d1a0ee0cbf1 | ohms_law |
| src/engines/english_engine.py | cf2879ed7835e134c40cc1efd4f0cb05bb800ce8 | text_profile |
| src/engines/geography_engine.py | 04b64cf1428fe8717abe48d4bff39229d14d6014 | great_circle_distance, spherical_polygon_area |
| src/engines/ict_engine.py | 1beb39a7851f794cff321f6fb0410d99ac65f372 | base_conversion, truth_table, boolean_expression_truth_table |
| src/engines/mathematics_engine.py | 8db1df8394f735d7994bba70dbd30a19f9165dc5 | linear_equation |
| src/engines/music_engine.py | 2906f41fa5e44e53241b10306664c77aee50ecf3 | midi_pitch_frequency |
| src/engines/physics_engine.py | 532ac1668edc4c65babfef0f270a6125536a85d2 | projectile_motion, linear_kinematics, work_and_energy |
| src/engines/statistics_engine.py | 7525f6e4e1c2d0e57bd9becbf7346369449e2f5 | descriptive_statistics, frequency_table, pearson_correlation, probability_distribution, hypothesis_test, one_sample_t_test |
| src/engines/computer_science_engine.py | 0f57e1e9f1076fb70486955cc912edf1387b95b6 | python_static_analysis |
| src/engines/cross_discipline_capabilities.py | b48e71213a02528628e29872dcb9fe585bd0d0ca | all 31 shared registrations |
| src/engines/engine_registry.py | 92ffa773d1ffc447bb87d98f334a791b5337991c | three global tools and registry envelope |
| src/engines/demand_driven_subject_engine.py | c7c86332a13e3eae19970c10f346ea555f179b51 | CapabilitySpec and generic execution boundary |
| src/engines/symbolic_math_executor.py | 6cba8ffed963c5134c9d8c03b8c9e17ea94d87ac | linear_equation delegated solver |
| src/engines/safe_math_executor.py | c275d6f0c2dd99cac64f2d49cca0ed4ccb8600b0 | safe_arithmetic |
| src/engines/graph_lesson.py | 0c1d71ee0215b7ec10c6439358c74de4de6a14a8 | graph_engine output builder |
| src/engines/python_static_analysis.py | cc71b626f86024f83e3b505a447641d3a74f903f | python_static_analysis |

Blob IDs identify the fetched source snapshot. They are not a substitute for exact source line ranges in the eventual machine-readable field ledger.

## 3. Direct declarations — exact input and output reconciliation (27)

### 3.1 Astronomy, language, Biology and Chemistry

| Capability | Required fields in declaration | Additional accepted/default behavior | Success output keys / variants |
|---|---|---|---|
| astronomy.kepler_orbital_period | semi_major_axis_au, central_mass_solar | bool rejected; values converted to float; both finite and >0 | orbital_period_seconds, orbital_period_days, orbital_period_years, model |
| bangla.text_profile | text | text must be nonempty str, <=20,000 characters; Unicode Bengali block tokenization | bangla_word_count, sentence_count, unique_word_count, bangla_character_count, method |
| biology.dna_sequence_analysis | sequence | string only; whitespace removed, uppercased, U normalized to T; 1..2,000,000 chars; alphabet A/C/G/T/N | length_bases, base_counts, known_bases, ambiguous_bases, gc_percent_of_known_bases (nullable), complement, reverse_complement, rna_transcript, assumptions |
| chemistry.molecule_analysis | smiles | handler stringifies input then strips; 1..10,000 characters; RDKit parse; no explicit atom cap in inspected handler | canonical_smiles, formula, molar_mass_g_mol, atom_count, bond_count, tool; failure may include detail |
| chemistry.reaction_balance | reactants, products | both list/tuple, nonempty, combined <=24; formula values stringified; duplicates/empty rejected. Internal formula parser max 120 chars, nested depth 32, subscript <=100,000; ChemPy path and SymPy fallback have different output fields | ChemPy: reactants, products, tool. Internal fallback additionally coefficients, elements, verification. Failure: error/detail |
| chemistry.chemical_equilibrium | temperature_k, pressure_atm, composition | mechanism optional default gri30.yaml; mechanism allowlist gri30.yaml/h2o2.yaml/air.yaml; composition stringified; finite positive T/P; pressure atm converted to Pa; Cantera runtime validates species | temperature_k, pressure_pa, mole_fractions, tool; failure may include detail |

Chemistry contract blockers:
- molecule_analysis has no pre-descriptor atom/bond cap and catches broad exceptions.
- reaction_balance backend-specific success shapes are not identical; output must be a discriminated backend union or be normalized in a future versioned handler change.
- reaction_balance converts arbitrary list members with str(), so a future strict model that rejects non-string species changes current behavior. That change needs explicit contract versioning.
- chemical_equilibrium has no reviewed physical T/P upper bounds, mechanism-specific composition schema or measured solver budget. It remains BLOCKED from learner-facing numeric execution until those gates are resolved.

### 3.2 Economics, Electronics, English and Geography

| Capability | Required fields | Additional accepted/default behavior | Success output keys / variants |
|---|---|---|---|
| economics.market_equilibrium | demand_intercept, demand_slope, supply_intercept, supply_slope | bool rejected; values converted to float; all finite; demand slope >0; supply slope >=0; Qd=a-bP, Qs=c+dP | equilibrium_price, equilibrium_quantity, demand_at_equilibrium, supply_at_equilibrium, consumer_surplus, producer_surplus (nullable), supply_intercept_price (nullable), demand_choke_price, model |
| economics.price_elasticity | quantity_initial, quantity_final, price_initial, price_final | bool rejected; all finite and positive; price_initial != price_final; midpoint/arc method | arc_price_elasticity, classification, method |
| electronics.ohms_law | voltage_v, current_a, resistance_ohm | all three keys must be present at the engine boundary; exactly two values must be non-null; bool rejected; resistance positive if supplied; derived resistance must be positive | voltage_v, current_a, resistance_ohm, equation, model |
| english.text_profile | text | text nonempty str <=20,000 chars; optional spacy_model if nonempty str <=80 chars; only installed spaCy model is loaded; import/model errors fall back to standard-library lexical profile | Variant A: word_count, sentence_count, token_count, entities, nlp_model. Variant B: word_count, sentence_count, average_words_per_sentence, unique_word_count, method |
| geography.great_circle_distance | lat1, lon1, lat2, lon2 | numeric conversion via float; bool rejected; finite; latitude [-90,90], longitude [-180,180] | great_circle_distance_m, great_circle_distance_km, initial_bearing_deg (nullable for coincident points), model |
| geography.spherical_polygon_area | coordinates | list/tuple 3..10,000; each point is [latitude, longitude]; range checks; automatically closes ring if first != last; rejects fewer than 3 distinct vertices and adjacent duplicates | area_m2, area_km2, model |

Important Ohm's law finding: the declaration required_fields tuple contains all three keys, while handler semantics require exactly two non-null values. The correct input model is not a conventional optional-field model with omitted keys. At the execution boundary, it must preserve required key presence and nullable values, then enforce exactly two non-null. Any API adapter that omits the unknown key must explicitly materialize null before calling the engine or the request will fail the current required-field check.

English output is a union, not one fixed shape. The optional spacy_model changes the response shape, and missing/unavailable model silently falls back to standard-library output. The contract must disclose which branch was used.

### 3.3 ICT, Mathematics and Music

| Capability | Required fields | Additional accepted/default behavior | Success output keys / variants |
|---|---|---|---|
| ict.base_conversion | value, source_base, target_base | value/base inputs are stringified; source/target parsed as ints; bases limited to 2/8/10/16; value 1..4,096 chars; sign/unsupported digits rejected | decimal, result, source_base, target_base |
| ict.truth_table | operator | uppercased; AND/OR/NOT/XOR/NAND/NOR/XNOR; rows generated internally | operator, rows; row fields A, optional B, Y |
| ict.boolean_expression_truth_table | expression | string only, trimmed, 1..160 chars; restricted grammar; AST <=128 nodes; 1..8 single-letter variables | variables, rows, row_count, expression; row fields are variable names + Y |
| mathematics.linear_equation | equation | string only; delegated solver accepts one '='; max 160 chars; restricted arithmetic and variable x; AST <=128; numeric literal magnitude <=1e9; degree 1..4; real roots only; SymPy imported lazily by handler | equation, degree, standard_form, solutions, verified_solutions, verification, method, solver_status, scope; delegated failures may return different status/error shapes |
| music.midi_pitch_frequency | midi_note | note must be integer-valued numeric 0..127; bool rejected; concert_a_hz optional default 440.0, finite and >0 | midi_note, note_name, frequency_hz, concert_a_hz, formula |

base_conversion currently coerces values and bases through str() before parsing. A future strict schema may intentionally remove that coercion, but doing so is a behavior change and must be versioned/tested. linear_equation is a polynomial solver for one variable up to degree four, despite the capability name suggesting a narrower linear-only scope; naming and declared scope should be reconciled in a separate owner decision.

### 3.4 Physics

| Capability | Required fields | Optional/default fields | Success output keys |
|---|---|---|---|
| physics.projectile_motion | speed_m_s, angle_deg | gravity_m_s2 default 9.80665; initial_height_m default 0.0 | model, horizontal_velocity_m_s, vertical_velocity_m_s, flight_time_s, horizontal_range_m, maximum_height_m, gravity_m_s2 |
| physics.linear_kinematics | initial_velocity_m_s, acceleration_m_s2, time_s | none | initial_velocity_m_s, acceleration_m_s2, time_s, final_velocity_m_s, displacement_m, average_velocity_m_s (nullable at t=0), equations, assumption |
| physics.work_and_energy | force_n, displacement_m, mass_kg, speed_m_s | angle_deg default 0.0 | work_j, kinetic_energy_j, work_angle_deg, assumptions |

All three reject booleans and non-finite values after numeric conversion. Projectile requires speed >=0, gravity >0, height >=0, angle 0..90. Kinematics requires time >=0. Work/energy requires displacement >=0, mass >0 and speed >=0; force and angle may be signed/unrestricted by the inspected handler. Units are embedded in field names, not represented as a quantity object.

### 3.5 Statistics

| Capability | Required fields | Optional/branch-specific behavior | Success output keys / variants |
|---|---|---|---|
| statistics.descriptive_statistics | values | list/tuple, 1..100,000; bool rejected; values float-converted and finite; sample variance/stddev null when n=1 | n, mean, median, modes, minimum, maximum, range, first_quartile, third_quartile, interquartile_range, population_variance, population_stddev, sample_variance, sample_stddev, quartile_method |
| statistics.frequency_table | values | same numeric list helper; despite generic name, current handler is numeric-only | total, table[{value,frequency,relative_frequency}] |
| statistics.pearson_correlation | x, y | each list/tuple min 2 max 100,000; equal lengths; bool rejected; finite; constant vector rejected | n, pearson_r, population_covariance, interpretation_limit |
| statistics.probability_distribution | distribution, parameters, operation | 16 allowlisted families; operation defaults to cdf in handler but is required by CapabilitySpec; family-specific required params; optional loc/scale; x or q is branch-dependent; interval accepts confidence_level default 0.95; argument vector 1..10,000 | stats: moments; interval: interval; other operations: value scalar or list, input, operation, kind, parameters, tool, note. Failure branches vary |
| statistics.hypothesis_test | test | branch-specific values/sample_a/sample_b/groups/observed/expected/contingency/trials/successes; alternative default two-sided; equal_var default false; correction default true; null_probability default 0.5; confidence_level default 0.95 for CI-capable tests | test-dependent statistic key (statistic/f_statistic/h_statistic/w_statistic/chi_square_statistic/odds_ratio/observed_proportion), p_value, alternative, sample_sizes, interpretation, tool/tool_version; optional df and confidence interval |
| statistics.one_sample_t_test | values, population_mean | values 2..100,000; alternative default two-sided; confidence_level default 0.95; SciPy lazy import | test, n, sample_mean, null_hypothesis_mean, t_statistic, degrees_of_freedom, p_value, alternative, confidence_level, confidence_interval, cohens_d (nullable), interpretation_limit, tool, tool_version |

Statistics contract findings:
- probability_distribution must be a discriminated family × operation union. One generic parameters: dict[str, Any] is not sufficient. x vs q, interval and stats have different input/output shapes.
- hypothesis_test must be a discriminated test-family union. Its test string controls different required input fields, statistic names, sample-size shapes and optional confidence intervals.
- one_sample_t_test and hypothesis_test both import SciPy, but their schema/verification receipts must pin the exact installed version.
- descriptive_statistics uses linear interpolation at (n-1)*p; Pearson covariance is population covariance. These conventions belong in output metadata and independent fixtures.
- Current _numeric_list converts numeric strings to float while rejecting bool; strict model design must explicitly decide whether this coercion is retained or removed under a new contract version.

### 3.6 Computer Science

| Capability | Required fields | Additional limits | Success output keys / variants |
|---|---|---|---|
| computer_science.python_static_analysis | code | nonempty string; <=100,000 characters; AST node cap 20,000 is checked after parse; reported functions/classes cap 200; no source import/execution | valid_syntax, syntax_error variant OR metrics/imports/functions/functions_truncated/classes/findings/risk_summary/analysis_scope |

The syntax-error branch currently returns ok=true with valid_syntax=false, whereas oversized/unparseable/AST-too-large branches return ok=false. This is an output union, not an ordinary success/failure boolean. The handler's source-character cap is not a UTF-8 byte cap; V0 transport limits remain separately necessary. Parser resource isolation remains a blocker for security claims and for any learner-code execution (which is prohibited).

## 4. Shared registration — exact 31 capability contracts

All 31 records are declared in cross_discipline_capabilities.py lines 394–482. Their required_fields values are listed below. The shared _number helper accepts only Python int/float (not bool), finite, with explicit min/max; _text accepts nonempty strings, strips whitespace and applies a character cap. _failure returns {ok:false,error} with error text truncated to 120 characters.

| Subject | Capability | Required fields | Additional fields/defaults and principal validation | Success output keys |
|---|---|---|---|---|
| accounting_finance | financial_ratios | current_assets, current_liabilities, total_liabilities, total_equity, revenue, cost_of_goods_sold, operating_income, net_income | All 8 required. First six >=0; current_liabilities, total_equity, revenue >0; COGS <= revenue; operating/net income may be signed | ratios, definitions, limitations |
| accounting_finance | straight_line_depreciation | asset_cost, salvage_value, useful_life_years | cost/salvage >=0; useful life >0; salvage <= cost | depreciable_amount, annual_depreciation, monthly_depreciation, method, limitations |
| accounting_finance | cash_conversion_cycle | net_credit_sales, cost_of_goods_sold, average_receivables, average_inventory, average_payables | period_days optional default 365, range 1..366; sales and COGS >0; balances >=0 | days_sales_outstanding, days_inventory_outstanding, days_payables_outstanding, cash_conversion_cycle_days, limitations |
| arts_design | color_contrast | foreground, background | both trimmed hex #RRGGBB strings | contrast_ratio, WCAG AA/AAA boolean thresholds, standard, limitations |
| arts_design | hsl_color_harmony | color | trimmed #RRGGBB, max 7 chars | input, hsl{hue_degrees,saturation_percent,lightness_percent}, harmonies{complementary,analogous,triadic}, limitations |
| arts_design | palette_contrast_audit | foregrounds, background | foregrounds list 1..50; each color parsed as hex; background hex | background, results, passing_aa_normal_text, limitations; each result includes foreground and contrast/WCAG booleans |
| business_management | break_even_analysis | fixed_cost, price_per_unit, variable_cost_per_unit | fixed/variable >=0; price >0 and price > variable; single-product model | contribution_per_unit, contribution_margin_ratio, break_even_units_exact, break_even_units_whole, break_even_revenue_at_whole_units, assumption, limitations |
| business_management | unit_economics | acquisition_spend, new_customers, monthly_revenue_per_customer, monthly_variable_cost_per_customer, monthly_customer_churn_rate | spend/revenue/cost >=0; customers >0; churn 0..1; contribution >0 | customer_acquisition_cost, monthly_contribution_per_customer, simple_steady_state_ltv (nullable at zero churn), ltv_to_cac_ratio (nullable), ltv_status, payback_months, limitations |
| business_management | discounted_cash_flow | initial_investment, cash_flows, discount_rate | initial >=0; discount_rate 0..5; cash_flows list 1..200; values finite | net_present_value, present_value_by_period, decision_rule, limitations |
| business_management | inventory_turnover | cost_of_goods_sold, opening_inventory, closing_inventory | all >=0; period_days optional default 365, range 1..366; average inventory must >0 | average_inventory, inventory_turnover, days_inventory_outstanding, limitations |
| engineering | axial_member_analysis | axial_force_n, cross_section_area_mm2, length_mm, youngs_modulus_gpa, yield_strength_mpa | force signed; area/modulus/yield >0; length >=0; linear-elastic assumptions | axial_stress_mpa, engineering_strain, axial_extension_mm, yield_safety_factor (nullable at zero stress), loading, assumptions, limitations |
| engineering | simply_supported_beam_center_load | point_load_n, span_m, youngs_modulus_gpa, second_moment_mm4 | load >=0; span/modulus/inertia >0; GPa→N/mm² and m→mm conversions | support_reaction_each_n, maximum_bending_moment_n_m, maximum_midspan_deflection_mm, model, limitations |
| engineering | thermal_expansion | original_length_m, linear_expansion_per_c, temperature_change_c | length/coefficient >=0; delta temperature signed; final length must not be negative | length_change_m, final_length_m, length_change_mm, model, limitations |
| health_sports_science | session_training_load | sessions | list 1..500; each object has duration_minutes (0,1440] and session_rpe [0,10] | session_count, total_session_load_arbitrary_units, sessions[{session,duration_minutes,session_rpe,load_arbitrary_units}], method, limitations |
| health_sports_science | weekly_training_load_summary | daily_loads | exactly 7 values; numeric finite/nonnegative rules in handler | daily_loads, weekly_load, mean_daily_load, population_standard_deviation, training_monotony, training_strain, method, limitations |
| history | chronology_audit | events | list 1..500; each event has label (<=240), ISO date, source (<=500); sorts by date and reports duplicates | events, event_count, duplicate_dates, limitations |
| history | timeline_interval_analysis | start_date, end_date | strings <=10, ISO YYYY-MM-DD; end >= start | start_date, end_date, elapsed_days, elapsed_weeks, inclusive_calendar_days, limitations |
| law | legal_citation_completeness | jurisdiction, court, year, case_name | each required text <=240; year pattern 1500–2199; optional reporter, volume, page, neutral_citation, docket_number; at least one of reporter/neutral_citation/docket_number required | citation_record, completeness, limitations |
| law | irac_structure_check | issue, rule, application, conclusion | all required nonempty text <=5000 | structure, word_counts, total_words, structure_complete, limitations |
| philosophy_ethics | argument_structure | premises, conclusion, inferential_link | premises list 1..50; each text <=2000; conclusion/link <=2000 | premises, conclusion, inferential_link, premise_count, structure_complete, limitations |
| philosophy_ethics | propositional_truth_table | expression | text <=500; 1..8 variables; restricted recursive-descent grammar; no Python eval | variables, rows, classification, limitations |
| philosophy_ethics | propositional_argument_validity | premises, conclusion | premises list 1..10; each expression <=500; conclusion <=500; combined variables 1..8 | valid, classification, variables, counterexamples, limitations |
| political_science | dhondt_seat_allocation | parties, seats | parties list 1..100; each has unique name <=120 and nonnegative integer votes; seats integer 1..10,000; input order breaks exact quotient ties | method, results, allocation_order, tie_break, limitations |
| political_science | largest_remainder_allocation | parties, seats | parties list 1..100; unique name <=120; nonnegative integer votes; seats 1..10,000; total votes >0 | method, total_votes, results (quotients/remainders/seats), limitations |
| political_science | voter_turnout | eligible_voters, ballots_cast | nonnegative integers; invalid_ballots optional default 0; cast <= eligible; invalid <= cast; eligible must be positive | turnout_percent, valid_ballots, invalid_ballots, valid_ballot_percent_of_cast, limitations |
| psychology | likert_scale_score | items | items list 1..200; minimum/maximum optional defaults 1/5; item label <=160; response may be null/missing; reverse optional default false; at least one answered item | scored_items, answered_items, missing_items, total_score, mean_score, scale_minimum, scale_maximum, limitations |
| psychology | cronbach_alpha | responses | matrix 2..10,000 rows × 2..200 items; rectangular; numeric finite cells; sample variance used | cronbach_alpha, respondent_count, item_count, item_variances, total_score_variance, limitations |
| psychology | z_score_standardization | values | list 2..10,000; finite numeric values; population standard deviation must >0 | mean, population_standard_deviation, z_scores, method, limitations |
| sociology_anthropology | categorical_crosstab | records, row_field, column_field | records list 1..10,000; row/column field names <=80 and differ; each record must contain nonempty categories <=120 | row_field, column_field, total_records, column_categories, rows[{category,count,cells,row_percentages}], limitations |
| sociology_anthropology | shannon_diversity | counts | object 1..1,000 categories; values nonnegative integers; total >0 | total_observations, category_count, shannon_entropy_nats, effective_number_of_categories, proportions, limitations |
| sociology_anthropology | gini_coefficient | values | list 2..100,000; finite nonnegative values; positive total required | gini_coefficient, population_count, method, limitations |

### 4.1 Shared contract details requiring special care

- _number does not accept numeric strings; direct engines vary and often call float(). A shared primitive alias must not silently erase this difference.
- _text strips whitespace before returning. If original learner text must be preserved, retain raw and normalized values separately.
- legal_citation_completeness has four required fields but at least one citation identifier among three optional fields; a model with all optional fields nullable/omittable still needs a cross-field validator.
- likert_scale_score item response can be missing/null, but item label remains required; reverse scoring is a boolean per item.
- weekly_training_load_summary requires exactly seven days. This is a domain cardinality rule, not just a generic list cap.
- chronology_audit requires source text for every event but does not verify that the source exists or supports the event.
- D'Hondt exact quotient ties are broken by input order; this is part of deterministic output semantics and must be disclosed.
- largest_remainder_allocation tie-break policy must be verified from its complete function body before freezing the contract.
- The common failure helper exposes exception-derived error text truncated to 120 characters. Stable error codes should replace free-form errors only in a separately versioned handler contract change.

## 5. Three global EngineCapability contracts

| Global tool | Declaration-level input fields | Handler-level details | Success output |
|---|---|---|---|
| safe_arithmetic | expression | str() coercion; nonempty <=160 chars; restricted numeric AST; constants/intermediates <=10^15; exponent magnitude <=12 and base magnitude <=10^6; no names/calls/attributes/indexing | ok, expression, value |
| symbolic_math | equation | registry helper stringifies input; delegated solver requires one '='; <=160 chars; variable x only; AST <=128; numeric literal <=1e9; degree 1..4; real roots; substitution residual checked | wrapper returns equation, degree, standard_form, solutions, verified_solutions, verification, method, solver_status, scope; failure shapes may pass through |
| graph_engine | graph_expression | helper stringifies expression, replaces ²/³ with exponent syntax; graph_lesson_steps currently uses graph defaults xmin=-5, xmax=5; output may be None/falsy if graph construction/parse fails; graph dependencies imported lazily by registry helper | registry handler returns ok, steps, engine; steps is a staged teaching sequence with say/text/graph/hold |

Registry-level envelope:
- input must be dict;
- declared input field names must be present;
- subject is unrestricted for these tools because subjects=();
- handler result must be dict with ok;
- registry returns {ok,status,capability,result} or structured registry failure.

The typed output contract must distinguish the inner tool result from the outer registry envelope. Do not model the outer envelope as if it were the handler's own return value.

graph_engine requires a follow-up source audit of graph_spec.py and all graph input bounds before the final schema can be frozen. graph_lesson_steps defaults alone do not prove the underlying build_graph limits.

## 6. Field-level behavior matrix: coercion, optionality and nullability

| Handler group | Current source behavior | Schema consequence |
|---|---|---|
| shared _number handlers | int/float only; bool rejected; finite | strict numeric primitive; do not accept numeric strings |
| direct float-conversion handlers | call float(value), but reject bool in inspected paths | source-specific policy: numeric strings may currently pass; either preserve or version a stricter contract |
| stringified handlers | str() before parse in Chemistry reaction, Chemistry equilibrium, ICT base conversion and global tool wrappers | do not assume strict string-only behavior is backward-compatible |
| required fields | engine boundary checks key presence before handler | every required_fields item must be present, even if handler uses .get() later |
| optional handler defaults | p.get(key, default) | omitted allowed; explicit null is not necessarily equivalent to omitted and often fails conversion |
| nullable values | explicit None branches such as Ohm's law, optional statistic outputs, average_velocity at t=0 | distinguish nullable input from nullable output; use required nullable keys when boundary requires key presence |
| conditional fields | statistics family/operation/test branches | use discriminated unions or typed branch models, not a single broad map |
| dynamic outputs | Chemistry backend, English NLP fallback, statistics operation/test | model as output union or normalize in a future versioned handler change |
| error branches | handler returns different ok/status/error/detail shapes | output model must validate failure variants; never assume all failures have same keys |

## 7. Exact mismatches between declaration and handler contract

1. **Ohm's law:** declaration requires all three field names, while handler requires exactly two non-null values. The model must require all keys and allow null per key, then enforce exactly two non-null.
2. **Probability distribution:** declaration requires operation, though handler has a default cdf; operation-specific x/q is not declared as required but is required for most operations. stats and interval bypass x/q.
3. **Hypothesis test:** only test is declaration-required, while each of 12 branches requires a different input field set.
4. **English text profile:** optional spacy_model creates a second output variant and may silently fall back if unavailable.
5. **Chemistry reaction balance:** ChemPy and internal fallback produce different success keys.
6. **Chemistry equilibrium:** optional mechanism is a runtime whitelist with no static species list per mechanism in this declaration.
7. **Physics projectile/work-energy:** optional fields with defaults are not in required_fields and must be included in schema as explicit defaults with assumption provenance.
8. **Music pitch:** optional concert_a_hz default 440.0 is a domain convention, not an invisible generic default.
9. **Finance periods:** cash_conversion_cycle and inventory_turnover default period_days to 365 (bounded 1..366); default must be output-visible.
10. **Voter turnout:** invalid_ballots defaults to zero; output should identify that assumption.
11. **Likert:** missing response is skipped, but a label remains required; default scale is 1–5.
12. **Global graph:** declared field list only names graph_expression; actual expression grammar/range/size bounds are in graph_spec and have not been audited here.

## 8. Required contract model shape after owner approval

For each identity, define:
- Input model with exact fields, strictness/coercion policy, required/optional/null/default semantics and branch discriminators.
- Output success union with all actual keys and nullable values.
- Output failure union with stable error code, field path, safe message and retryability policy.
- Separate semantic validator for units, formulas, statistical assumptions, grammar and cross-field rules.
- Separate admission policy for blocked/allowed route, authorization, resource budget and timeout.
- Separate verification receipt for A0–A3 evidence.
- Separate display policy for educational scope, warnings, review and withheld output.

Do not simply add input_model/output_model fields to CapabilitySpec before identity, model ownership, version and compatibility decisions (D-01/D-03/D-04) are approved.

## 9. Golden-vector obligations from this source reconciliation

The following source-grounded cases must be represented in future vectors:
- all declared required keys present vs missing at engine boundary;
- optional default omitted vs explicit value vs explicit null;
- Ohm's law: all three keys present, exactly two non-null, fewer/more than two non-null, omitted key;
- probability distribution: every family and operation compatibility, x vs q, stats/interval special branches, empty/default parameters, vector argument bounds;
- hypothesis test: all 12 branches with branch-specific fields and unsupported alternatives;
- English text: spaCy installed/model valid, unavailable model and standard-library fallback;
- Chemistry reaction: ChemPy backend and SymPy fallback outputs; unsupported/ambiguous reaction;
- numeric coercion: numeric string, bool, int, float, NaN/infinity, huge finite input;
- parser bounds: formula depth/length, Boolean AST nodes/variables, symbolic AST nodes/degree, Python source chars/AST count;
- seven-day weekly load and matrix dimensions for Cronbach alpha;
- all output variants including None fields and backend-specific fields.

Golden vectors must be sourced from actual reviewed input/output behavior or independent reference fixtures. Do not generate fake sample payloads simply to fill a test count.

## 10. Open findings / next evidence required

| Finding | Severity | Required next evidence |
|---|---|---|
| D01-382-01 | BLOCKER | graph_spec.py input grammar, domain, output size and resource limits |
| D01-382-02 | BLOCKER | Full exact largest_remainder_allocation tie-break and result order proof |
| D01-382-03 | HIGH | Normalize or explicitly union Chemistry reaction backend outputs |
| D01-382-04 | HIGH | Decide policy for legacy coercions vs strict typed model behavior |
| D01-382-05 | HIGH | Stable error codes and safe messages for shared _failure helper |
| D01-382-06 | HIGH | Pydantic v2 and pydantic-core exact lock/version, JSON Schema projection reproducibility |
| D01-382-07 | BLOCKER | Complete branch schema for all 16 distribution families × supported operations and all 12 hypothesis tests |
| D01-382-08 | HIGH | Current API/orchestrator payload adapter proof for Ohm's law all-key presence/null convention |
| D01-382-09 | HIGH | Explicitly disclose all silent fallback/default behaviors (English NLP, chemistry mechanism, music tuning, finance period, voter invalid ballots) |

## 11. Status and next batch

D-01 remains PENDING. This is a source reconciliation document, not approved model code or a release authorization. All 61 identities have a documented source-level input/output responsibility, but some branch-specific schemas and two edge details remain unresolved. No source code, models, schema files, fixtures, tests, dependencies, database, migration, PR, merge or deployment changed.

**Next Batch 383 — D-01 Distribution/Hypothesis Branch Contracts and Global Graph Input/Output Boundary Audit.**

- Fully enumerate the 16 SciPy distribution families × 10 allowed operations, operation compatibility and per-family parameter bounds.
- Enumerate all 12 hypothesis-test branches, exact field sets, output statistic names and optional result fields.
- Inspect graph_spec.py and graph builder limits to freeze graph_engine input/output shape and resource envelope.
- Convert every unresolved branch into explicit schema decision rows; do not author model classes until owner review.
- Documentation-only; no models, schemas, fixtures, tests or runtime changes.


## Scope correction — Batch 384

The earlier 61-row subtotal covered only 58 custom subject capabilities plus three global tools. Every one of the 25 subject engines also inherits domain_query and knowledge_search from SourceGroundedSubjectEngine, adding 50 subject-scoped identities. The complete D-01 inventory is therefore 111 identities (108 subject-scoped + 3 global), requiring 111 input and 111 output model references. See [389 — D-01 Contract Scope Correction, Legacy-Coercion Migration and Runtime Enforcement Boundary](389-d01-contract-scope-correction-compatibility-migration-and-runtime-enforcement-boundary-batch384.md).
