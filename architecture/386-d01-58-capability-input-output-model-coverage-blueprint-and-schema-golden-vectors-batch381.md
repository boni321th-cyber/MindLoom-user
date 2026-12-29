# D-01 58-Capability Input/Output Model Coverage Blueprint and Schema Golden-Vector Strategy — Batch 381

**Document ID:** MINDLOOM-ARCH-386  
**Research batch:** 381  
**Status:** IN_RESEARCH / DRAFT — per-capability schema blueprint; no model code or fixtures created  
**Application source baseline:** main 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Parent:** Documents 207, 231, 384 and 385

---

## 1. Executive result

This batch maps the current 58 subject capability declarations and three global tools to future input/output model patterns. It uses the literal required-field declarations and reviewed handler contracts; it does not invent a typed model where source evidence is missing.

For all 58 subject capabilities:
- input model reference: NOT_DEFINED;
- output model reference: NOT_DEFINED;
- contract schema version: NOT_DEFINED;
- handler-specific semantic validation: PARTIAL / SOURCE-DISTRIBUTED;
- independent verification: governed by the Batch 204 assurance register, not by model validity.

For the three shared EngineCapability tools, input_fields/output_fields exist as names only; model references remain NOT_DEFINED.

The blueprint separates:
- field names directly declared in CapabilitySpec/shared registration;
- additional optional/default fields observed in handlers;
- domain-specific validation that cannot be represented by field names alone;
- output model family and oracle requirement.

## 2. Coverage totals

| Group | Count | Registration path | Input model refs | Output model refs |
|---|---:|---|---:|---:|
| Direct subject declarations | 27 | 14 subject engine modules | 0/27 | 0/27 |
| Shared subject declarations | 31 | cross_discipline_capabilities.py | 0/31 | 0/31 |
| **Subject declarations** | **58** | 25 subject engines | **0/58** | **0/58** |
| Global callable tools | 3 | EngineRegistry / EngineCapability | 0/3 | 0/3 |
| **Total contract targets** | **61** | subject + shared tools | **0/61** | **0/61** |

A zero reference count means the audited declaration does not point to a Pydantic model. It does not mean the handler contains no manual checks.

## 3. Direct subject capability model blueprint (27)

| Subject | Capability | Declared required fields | Input model pattern | Additional semantic gates | Output model pattern | Assurance dependency |
|---|---|---|---|---|---|---|
| astronomy | kepler_orbital_period | semi_major_axis_au, central_mass_solar | Positive finite physical scalars with explicit units | positive axis/mass, Newtonian two-body assumption | period seconds/days/years + model assumptions | A1 independent orbital calculation |
| bangla | text_profile | text | bounded UTF-8 text | Bengali-script/tokenization policy, no morphology claims | word/sentence/character metrics + method | A2 Bangla evaluation/reference |
| biology | dna_sequence_analysis | sequence | bounded sequence string | A/C/G/T/N alphabet, U→T policy, 2M character cap, strand/ambiguity semantics | sequence counts/composition + method | A1/A2 biological reference |
| chemistry | molecule_analysis | smiles | bounded SMILES text | RDKit parser, atom/bond caps, charge/stereo/sanitization and resource bounds | formula/descriptors + parser/tool version | A1/A2 chemistry reference |
| chemistry | reaction_balance | reactants, products | bounded species/coefficient structures | formula grammar, element validity, atom/charge conservation, solver ambiguity | balanced coefficients + conservation receipt | A1 independent stoichiometric oracle |
| chemistry | chemical_equilibrium | temperature_k, pressure_atm, composition | positive finite temperature/pressure + composition object/string | mechanism/species compatibility, composition normalization, solver convergence and temperature/pressure domain | equilibrium state + mechanism/assumptions | A2 authoritative chemistry review; currently BLOCKED |
| economics | market_equilibrium | demand_intercept, demand_slope, supply_intercept, supply_slope | finite numeric scalar model | sign convention, denominator, negative/singular equilibrium | price/quantity/surplus + model convention | A1 algebraic oracle |
| economics | price_elasticity | quantity_initial, quantity_final, price_initial, price_final | finite numeric scalar model | positive quantities/prices, midpoint formula, zero denominator | elasticity + midpoint convention | A1 independent calculation |
| electronics | ohms_law | voltage_v, current_a, resistance_ohm | optional-field model with XOR constraint | exactly two of three values supplied, positivity/sign and units | completed V/I/R + equation | A1 independent recomputation |
| english | text_profile | text | bounded UTF-8 text | tokenizer/version, optional installed spaCy model only, no implicit download | lexical metrics + method/model provenance | A2 language evaluation |
| geography | great_circle_distance | lat1, lon1, lat2, lon2 | coordinate pair fields + CRS enum | latitude/longitude bounds, Earth radius/datum, antimeridian | distance/bearing + coordinate convention | A1 geodesic reference |
| geography | spherical_polygon_area | coordinates | bounded list of coordinate pairs | ring closure/order, polygon validity, antimeridian/pole behavior | area + spherical-model convention | A1 independent geodesic reference |
| ict | base_conversion | value, source_base, target_base | bounded digit string + base enums | digit alphabet must match base, sign/range and big-integer limit | converted value + source/target bases | A1 independent big-integer oracle |
| ict | truth_table | operator | enum + bounded operand structure | operand count and operator semantics | truth rows + variable order | A1 exhaustive truth-table oracle |
| ict | boolean_expression_truth_table | expression | bounded formal expression text | AST grammar, variable count and no eval | truth rows + variable ordering | A1 independent logic evaluator |
| mathematics | linear_equation | equation | bounded equation text | single variable, polynomial degree ≤4, identity/no-solution cases | solution set + substitution verification | A1 symbolic/numeric oracle |
| music | midi_pitch_frequency | midi_note | strict integer + optional tuning scalar | MIDI range, integral note, tuning >0, equal temperament | frequency/note metadata + tuning assumption | A1 independent frequency calculation |
| physics | projectile_motion | speed_m_s, angle_deg | physical scalars + optional gravity_m_s2 and initial_height_m | angle 0–90, gravity positive, height nonnegative, no-drag assumption | range/time/height + assumptions | A1 independent mechanics calculation |
| physics | linear_kinematics | initial_velocity_m_s, acceleration_m_s2, time_s | signed finite physical scalars | constant acceleration, sign/time convention | displacement/final velocity + equations | A1 independent recomputation |
| physics | work_and_energy | force_n, displacement_m, mass_kg, speed_m_s | finite physical scalar model | force/displacement angle and unit convention; mass/speed domains | work/kinetic energy + method | A1 independent recomputation |
| statistics | descriptive_statistics | values | bounded finite numeric vector | sample/population variance and quantile interpolation | typed descriptive-statistics record | A1 SciPy/R reference |
| statistics | frequency_table | values | bounded categorical/numeric vector union | numeric vs categorical mode, bins/edges/missing/order | frequency rows + bin/category metadata | A1 reference fixtures |
| statistics | pearson_correlation | x, y | two bounded numeric vectors | equal length, minimum n, constant vectors, population/sample covariance convention | correlation/covariance + limitations | A1 SciPy/R oracle |
| statistics | probability_distribution | distribution, parameters, operation | discriminated union by family and operation | family-specific parameters/support/operation compatibility | family-specific PDF/PMF/CDF/quantile/moment output | A1/A2 independent library; currently BLOCKED |
| statistics | hypothesis_test | test | discriminated union by test family | family-specific samples/contingency/assumptions/tail/alpha/multiple testing | typed test statistic/p-value/CI/effect-size record | A1/A2 reference; currently BLOCKED |
| statistics | one_sample_t_test | values, population_mean | bounded numeric vector + finite mean | n≥2, alternative/confidence, sampling assumptions, extreme-value policy | t/p/df/CI/effect-size record | A1 SciPy/R oracle |
| computer_science | python_static_analysis | code | bounded source text | UTF-8 bytes, AST nodes/depth/recursion, worker isolation, no execution | static findings/metrics + scope limitations | A1/A2 parser fixtures; security certification BLOCKED |

### 3.1 Additional input fields that must not be lost

The required_fields tuple is not the complete input schema. Examples:
- projectile_motion: gravity_m_s2 and initial_height_m have handler defaults;
- midi_pitch_frequency: concert_a_hz has a handler default;
- chemistry chemical_equilibrium: mechanism selection may have a default/allowlist in handler;
- statistics distribution/test families contain nested family-specific fields not represented by one flat required_fields tuple;
- several handlers accept optional operation-specific fields.

Every optional/default field must be extracted from handler behavior and then explicitly reviewed. Do not infer that absence from required_fields means "extra fields forbidden" or "no optional fields exist".

## 4. Shared subject capability model blueprint (31)

| Subject | Capability | Declared required fields | Input model pattern | Additional semantic gates | Output model pattern | Assurance |
|---|---|---|---|---|---|---|
| accounting_finance | financial_ratios | current_assets, current_liabilities, total_liabilities, total_equity, revenue, cost_of_goods_sold, operating_income, net_income | strict monetary/financial scalar model | nonnegative/positive denominators, period/currency alignment, accounting definitions | ratio record + definitions/limitations | A2 |
| accounting_finance | straight_line_depreciation | asset_cost, salvage_value, useful_life_years | monetary scalars + positive life | salvage≤cost, life convention, partial-year policy | depreciation per period + assumptions | A2 |
| accounting_finance | cash_conversion_cycle | net_credit_sales, cost_of_goods_sold, average_receivables, average_inventory, average_payables | monetary/balance scalars + optional period_days | aligned period, positive sales/COGS, day count 1–366 | DSO/DIO/DPO/CCC record | A2 |
| arts_design | color_contrast | foreground, background | strict hex RGB strings | exact #RRGGBB, color space, alpha policy, WCAG version | contrast ratios/pass flags | A1 |
| arts_design | hsl_color_harmony | color | strict hex RGB string | HSL conversion/hue rotation and output gamut | color palette list + method | A0/A1 |
| arts_design | palette_contrast_audit | foregrounds, background | bounded array of RGB strings + background | array 1–50, each color valid, WCAG policy | per-color contrast results + counts | A1 |
| business_management | break_even_analysis | fixed_cost, price_per_unit, variable_cost_per_unit | finite monetary/unit scalar model | price>variable cost, contribution and unit consistency | break-even units/revenue + assumptions | A1 |
| business_management | unit_economics | acquisition_spend, new_customers, monthly_revenue_per_customer, monthly_variable_cost_per_customer, monthly_customer_churn_rate | monetary/count/ratio model | churn 0–1, contribution>0, cohort/period alignment, zero churn policy | CAC/LTV/payback record + limitations | A2 |
| business_management | discounted_cash_flow | initial_investment, cash_flows, discount_rate | decimal scalar + bounded cash-flow array | rate/horizon/period timing, NPV convention, currency | NPV/discounted cash-flow series + assumptions | A2 |
| business_management | inventory_turnover | cost_of_goods_sold, opening_inventory, closing_inventory | monetary scalar model + optional period_days | average inventory>0, period 1–366, COGS/inventory alignment | turnover/days-inventory record | A2 |
| engineering | axial_member_analysis | axial_force_n, cross_section_area_mm2, length_mm, youngs_modulus_gpa, yield_strength_mpa | finite physical scalar model | area/modulus/yield positive, linear-elastic/small-deformation assumptions | stress/strain/extension/safety factor | A2 qualified engineering review |
| engineering | simply_supported_beam_center_load | point_load_n, span_m, youngs_modulus_gpa, second_moment_mm4 | physical scalar model | positive span/modulus/second moment, beam-theory assumptions | reactions/moment/deflection + limitations | A2 qualified engineering review |
| engineering | thermal_expansion | original_length_m, linear_expansion_per_c, temperature_change_c | physical scalar model | coefficient/length nonnegative, material range, final length domain | length change/final length + model | A2 authoritative material evidence |
| health_sports_science | session_training_load | sessions | bounded list of session objects | duration 1–1440, RPE 0–10, no clinical interpretation | session load rows + total + limitation | A3 human review |
| health_sports_science | weekly_training_load_summary | daily_loads | exact seven-value numeric vector | nonnegative finite, population SD/zero variance policy | weekly load/monotony/strain + limitation | A3; blocked pending safety review |
| history | chronology_audit | events | bounded event list with label/date/source | ISO date, date validity, source completeness; sorting ≠ verification | sorted events + source fields | A2 authoritative source review |
| history | timeline_interval_analysis | start_date, end_date | ISO date pair | valid calendar dates, end≥start, inclusive/exclusive convention | elapsed days/weeks + convention | A1 date arithmetic |
| law | legal_citation_completeness | jurisdiction, court, year, case_name | strict citation record | jurisdiction/court/year consistency; source currency | completeness flags only | A3 legal review |
| law | irac_structure_check | issue, rule, application, conclusion | four bounded text fields | nonempty sections, word-count policy; no legal correctness claim | section/word-count record | A2/A3 legal review |
| philosophy_ethics | argument_structure | premises, conclusion, inferential_link | bounded premise list + text fields | premise count, text limits, structural-only semantics | argument structure + word counts | A2 |
| philosophy_ethics | propositional_truth_table | expression | bounded formal expression text | grammar/AST, variables≤8, no eval | truth rows + variable list | A1 independent logic oracle |
| philosophy_ethics | propositional_argument_validity | premises, conclusion | bounded premise list + conclusion | 1–10 premises, grammar, shared variable set≤8 | validity/counterexample rows | A1 independent logic oracle |
| political_science | dhondt_seat_allocation | parties, seats | party list + strict seat integer | nonnegative integer votes, seats cap, tie-break policy | allocation table + divisor sequence | A2 independent allocation fixtures |
| political_science | largest_remainder_allocation | parties, seats | party list + strict seat integer | quota/tie-break/remainder rules | allocation table + quotas/remainders | A2 independent allocation fixtures |
| political_science | voter_turnout | eligible_voters, ballots_cast | strict integer counts + optional invalid_ballots | eligible>0, cast≤eligible, invalid≤cast | turnout/valid-ballot percentages | A2 authoritative definitions |
| psychology | likert_scale_score | items | bounded item/response structure | scale range, reverse-key map, missing-data policy | score/item breakdown + limitations | A2/A3 psychometric review |
| psychology | cronbach_alpha | responses | bounded respondent×item matrix | matrix rectangularity, missingness, item variance and sample policy | alpha/item statistics + assumptions | A2 independent statistics oracle |
| psychology | z_score_standardization | values | bounded numeric vector | population SD convention, zero variance, finite output | mean/SD/z-score vector | A1 independent stats oracle |
| sociology_anthropology | categorical_crosstab | records, row_field, column_field | bounded record list + field identifiers | field existence, null/missing categories, cardinality | cross-tab rows/percentages | A1 |
| sociology_anthropology | shannon_diversity | counts | bounded category→count map | nonnegative integer counts, positive total, log base | entropy/effective categories | A2 sampling/context review |
| sociology_anthropology | gini_coefficient | values | bounded nonnegative numeric vector | zero-total policy, finite-sample convention, sort bounds | Gini value + method | A2 |

The 31-row table reflects the literal shared-registration map in cross_discipline_capabilities.py. The output patterns are blueprint categories; exact output field models still require handler-by-handler review.

## 5. Three global tool model blueprint (3)

| Tool | Declared input_fields | Declared output_fields | Input model pattern | Output model pattern | Additional gates |
|---|---|---|---|---|---|
| safe_arithmetic | expression | value | bounded arithmetic-expression string | numeric result + stable error envelope | AST grammar, node/depth/operation budget, no eval |
| symbolic_math | equation | solutions, verification | bounded single-variable equation string | solution list + substitution receipt | degree/variable/complexity limits, exact verification policy |
| graph_engine | graph_expression | steps | bounded single-variable graph expression | bounded step/point sequence | domain/range sampling cap, output-size cap, no unbounded graph points |

## 6. Golden-vector strategy

A golden vector is a manually reviewed, source/contract-bound test case. It is not synthetic filler and must never be fabricated to make coverage counts look complete.

For every input model:
- one minimal valid input;
- one representative valid input covering optional/default fields;
- one boundary valid input for each numeric/string/array constraint family;
- one missing required field;
- one extra field;
- one null-vs-omitted distinction;
- one wrong primitive type (especially bool-as-number);
- one malformed enum/identifier/grammar input;
- one non-finite/overflow/oversized input where applicable;
- one cross-field inconsistency;
- one adversarial complexity case.

For every output model:
- one valid success result;
- one valid failure result;
- missing required output field;
- wrong output primitive type;
- extra output field;
- non-finite numeric;
- invalid status/discriminator combination;
- untrusted verification claim;
- oversized output collection.

For high-risk/BLOCKED capabilities add family-specific vectors:
- chemical_equilibrium: incompatible species/mechanism, composition parse failure, solver non-convergence, temperature/pressure extremes;
- probability_distribution: each supported family × operation compatibility, parameter boundary, support edge and scalar/vector output shape;
- hypothesis_test: each test family, sample/paired/contingency shape, assumptions, alternative/tail, multiple-testing and degenerate inputs;
- python_static_analysis: source bytes, deep nesting, AST node count, alias-based sensitive calls, timeout and worker kill.

## 7. Golden-vector identity and schema comparison

Each vector record must contain:
- vector_id;
- capability identity and source blob SHA;
- input_model_ref/output_model_ref;
- contract/schema version;
- input payload bytes digest;
- expected validation result and stable error code;
- expected semantic-validator result;
- expected output-model result;
- oracle/reference receipt ID where applicable;
- environment/dependency identity;
- reviewer and approval status.

Schema golden comparison:
1. Generate Pydantic validation schema for input model.
2. Generate Pydantic serialization schema for output model.
3. Capture explicit Pydantic version and schema-generator settings.
4. Compare structural schema trees against reviewed golden schema.
5. Validate $defs/$ref resolution and field aliases.
6. Normalize only through the separately approved canonicalization rule (D-06).
7. Do not regenerate/update golden files automatically after a dependency upgrade.
8. Require a human-reviewed schema diff for any contract change.

D-06 remains pending, so current schema digests are provisional and must not be called canonical JCS digests.

## 8. Cross-layer test matrix

| Layer | Required parity |
|---|---|
| CapabilitySpec | input/output model refs match capability identity and contract version |
| Shared registration helper | tuple row, handler and model refs resolve to the correct subject |
| EngineCapability | same input/output model contract used by global registry |
| QuestionRouter | model-selected capability is checked against the same contract identity |
| TaskPlanner | plan retains exact contract/model version |
| ExecutionOrchestrator | input validation occurs before handler load/execute |
| EngineOutputValidator | output model is the source of structural truth, not a parallel handwritten allowlist |
| API | request schema and capability schema remain distinct; only approved fields exposed |
| Frontend | generated/API response types match approved public projection, not internal handler schema |
| Catalogue/CCM | report model refs and generated schema match code-owned model symbols |
| Persistence | stored contract/schema version is explicit if persistence is approved |
| Oracle harness | independent verification receipt is separate from Pydantic success |

## 9. Prioritization without changing routing

Priority for model-design review should be based on schema complexity and risk, not a change to route dispositions:

1. Chemistry chemical_equilibrium, Statistics probability_distribution and hypothesis_test, Computer Science python_static_analysis — BLOCKED; design the restrictive model/semantic boundaries first.
2. Numeric/unit-sensitive Physics, Astronomy, Electronics, Geography, Engineering, Economics — model units and cross-field rules.
3. Statistics, Psychology, Sociology — arrays, estimator conventions, matrix/missingness rules.
4. History, Law, Political Science — structured records and provenance limitations.
5. Bangla/English, Biology, ICT, Mathematics, Music, Arts — text/grammar/sequence/enum and bounded output types.
6. Shared tools — ensure the same contract standard applies to all three.

This order is a research review order only. It does not promote or demote any capability.

## 10. Acceptance gates

- [ ] 58/58 capability input model references resolved.
- [ ] 58/58 capability output model references resolved.
- [ ] 3/3 global tools input/output model references resolved.
- [ ] All 61 model pairs have owner-approved contract versions.
- [ ] Every optional/default/null field is documented.
- [ ] Every unit and convention is explicit.
- [ ] Every output field is typed and bounded.
- [ ] Every high-risk parser/array has resource bounds.
- [ ] Every schema family has reviewed golden vectors.
- [ ] Schema generation is pinned and deterministic.
- [ ] Validation and serialization schemas are separately reviewed.
- [ ] Semantic/domain tests are separate from structural schema tests.
- [ ] Oracle receipts are separate from model validation.
- [ ] No heavy engine dependency is imported by contract modules.
- [ ] No capability disposition changes as a side effect of model coverage.

## 11. Owner decisions and status

- D-01: PENDING.
- D-05: PENDING.
- D-06: PENDING.
- D-09/D-10/D-11: PENDING.
- D-14: PENDING; separate implementation approval required.

No models, golden fixtures, tests, dependencies, source changes, migrations, PRs, merges or deployments were created.

## 12. References

- Pydantic JSON Schema generation: https://pydantic.dev/docs/validation/latest/concepts/json_schema/
- Pydantic strict mode: https://pydantic.dev/docs/validation/2.11/concepts/strict_mode/
- JSON Schema 2020-12: https://json-schema.org/specification
- OpenAPI 3.1.2: https://spec.openapis.org/oas/v3.1.2.html
- Document 207 — 58 capability routing/schema/assurance register.
- Document 384 — D-01 CapabilitySpec and Pydantic input/output coverage audit.


## 14. Critical source-contract contradiction: ohms_law

A targeted cross-check between the declaration and handler reveals a concrete incompatibility that must be treated as a blocker, not merely a missing schema.

Source evidence:
- src/engines/electronics_engine.py declares required_fields as (voltage_v, current_a, resistance_ohm) at the CapabilitySpec constructor.
- The same module's _ohms_law handler computes the supplied non-null keys and rejects unless exactly two are present.
- DemandDrivenSubjectEngine.execute checks every required_fields name is present before invoking the handler.

Therefore:
1. If the payload supplies only two values, the executor rejects it as missing the third before _ohms_law runs.
2. If the payload supplies all three values, the handler rejects it because len(known) is three rather than two.
3. Under the normal DemandDrivenSubjectEngine execution path, no payload can satisfy both contracts.

This makes the declared capability unsatisfiable through its standard execution path in the pinned source. It is a static logical proof from the declaration, executor and handler; no test was executed.

The future input contract should model exactly two known values. A clear schema design is a discriminated union of three variants:
- voltage_v + current_a;
- voltage_v + resistance_ohm;
- current_a + resistance_ohm.

Each variant should forbid the omitted third field, reject booleans/non-finite values, and enforce the relevant positive-resistance/zero-current rules. The handler may then derive the third value. Do not simply remove one field from required_fields without a reviewed model/handler contract and output-validator parity review.

Additional parity issue: Document 207 already recorded ohms_law as router-exposed but missing from the EngineOutputValidator subject-specific allowlist. The declaration/handler contradiction and validator allowlist gap are independent blockers.

Finding:
- OHD001 — REQUIRED_FIELDS_CONTRADICT_HANDLER_XOR_CONTRACT.
- OHD002 — OHMS_LAW_MISSING_FROM_OUTPUT_VALIDATOR_ALLOWLIST.

This finding raises the priority of the electronics schema review. It does not authorize a source edit.

## 15. Next batch

**Batch 382 — D-05 JSON Schema 2020-12, OpenAPI Dialect and Pydantic Projection Compatibility Audit.**

- Compare JSON Schema Draft 2020-12, OpenAPI 3.1.2 and the current published OpenAPI dialect/tooling support.
- Audit Pydantic-generated validation/serialization schema features, $defs/$ref, formats, unions, aliases, Decimal and custom validators.
- Define what is portable across backend Python, API OpenAPI, TypeScript and the CCM report.
- Identify unsupported or lossy schema constructs and require explicit rejection or extension metadata.
- Keep D-05 PENDING; documentation-only, no model code, schema files or dependencies.
