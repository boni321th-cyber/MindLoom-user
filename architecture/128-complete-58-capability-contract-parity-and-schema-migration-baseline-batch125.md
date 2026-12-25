# 128 — Complete 58-Capability Contract Parity & Schema Migration Baseline (Batch 125)

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 125 — Complete capability contract parity baseline  
**Document ID:** MINDLOOM-58-CAPABILITY-CONTRACT-PARITY-128  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — consolidated source-grounded matrix; no schema generated  
**Audited main commit:** `56bb17cee4f6416a10aa33e1bd8664a921ac86aa`  
**Parents:** 117–127  
**Scope:** consolidate all 27 direct and 31 shared-helper capability IDs into one parity baseline covering source input semantics, typed-schema declaration, router reachability, output-validator presence, tests and migration priority.  
**Change type:** Documentation only. No application code, tests, dependencies, database, merge or deployment changed. No tests were run.

---

## 0. Executive conclusion

This document consolidates the 58 capability entries from the direct-handler audit, shared-helper audit and route reachability matrix.

### Current central contract status

| Contract dimension | Current evidence |
|---|---|
| Capability IDs / subject ownership | Declared in subject engine manifests |
| Required field names | Present in CapabilitySpec |
| Optional fields/defaults | Distributed in handler code; often absent from manifest |
| Field JSON types | Not declared centrally |
| Nullability | Not declared centrally |
| Nested object/array schemas | Not declared centrally |
| Numeric min/max / units | Distributed across handlers |
| Cross-field constraints | Distributed in handler code; several conflicts |
| Unknown-field rejection | Not enforced centrally |
| Output fields/types | Not declared centrally for subject capabilities |
| Output size bounds | Generic structural checks only; not full per-capability byte caps |
| Router contract | 22/27 direct capabilities; 0/31 helper capabilities |
| Output-validator name coverage | 18/27 direct; 0/31 helpers |
| Independent recomputation | 7 direct capabilities |
| Independent oracle coverage | Incomplete; source strategy is not oracle implementation |
| Resource profile | Unmeasured for all 58 |
| Production admission | None established by this matrix |

**0/58** have a complete central typed input schema and **0/58** have a complete central typed output schema in the current source snapshot. Handler-local validation exists for many entries, but it is not a single, versioned, machine-readable contract.

### Route parity counts

- 16 direct capabilities are present in both QuestionRouter and EngineOutputValidator.
- 6 direct capabilities are present in QuestionRouter but absent from EngineOutputValidator.
- 2 direct capabilities are present in EngineOutputValidator but absent from QuestionRouter.
- 3 direct capabilities are absent from both.
- 31 shared-helper capabilities are absent from both.
- Explicit subject selection currently overrides direct capability proposals for all non-general selections.

These are declaration/name-presence counts, not production reachability or correctness evidence.

---

## 1. Direct 27 capability parity matrix

Legend:
- **R+V** = router contract and output-validator name both present.
- **R only** = router present, validator missing.
- **V only** = validator present, router missing.
- **Neither** = missing from both.
- **Input schema** = source-grounded candidate summary, not a generated JSON Schema.
- **Output schema** = NOT_DECLARED centrally for all 27.

| # | Capability ID | Required/current input keys and source bounds | Route parity | Main schema issue |
|---:|---|---|---|---|
| 1 | astronomy:kepler_orbital_period | semi_major_axis_au, central_mass_solar; finite positive | R only | no upper magnitude/derived-result range |
| 2 | bangla:text_profile | text; max 20,000 chars | R only | tokenization is Unicode-block based, not full Bangla morphology; output schema absent |
| 3 | biology:dna_sequence_analysis | sequence; max 2,000,000 chars; A/C/G/T/N after normalization | R+V | multi-string output amplification; output byte cap absent |
| 4 | chemistry:molecule_analysis | smiles; max 10,000 chars | R+V | no atom/bond/fragment parser complexity bound; native resource unmeasured |
| 5 | chemistry:reaction_balance | reactants, products; <=24 total species; fallback formula <=120 chars, nesting <=32, multiplier <=100,000 | R+V | ChemPy path bypasses fallback parser bounds; solver-dependent output shape |
| 6 | chemistry:chemical_equilibrium | temperature_k, pressure_atm, composition; mechanism allowlist gri30/h2o2/air | R+V | composition length/species cap missing; solver settings/provenance incomplete |
| 7 | computer_science:python_static_analysis | code; <=100,000 chars; <=20,000 AST nodes; functions/classes summaries <=200 | Neither | AST depth measured but not capped; findings/output count not capped |
| 8 | economics:market_equilibrium | demand_intercept, demand_slope, supply_intercept, supply_slope; finite; demand slope >0, supply slope >=0 | R+V | no magnitude caps; model assumptions/output fields need typed contract |
| 9 | economics:price_elasticity | quantity_initial, quantity_final, price_initial, price_final; positive finite; prices differ | R+V | old research aliases conflict with current handler keys |
| 10 | electronics:ohms_law | voltage_v, current_a, resistance_ohm; exactly two non-null values | R only | CapabilitySpec declares all three required; must be a two-of-three union |
| 11 | english:text_profile | text <=20,000; optional spacy_model | R only | request-supplied model/path and per-request model load; model allowlist/cache missing |
| 12 | geography:great_circle_distance | lat1, lon1, lat2, lon2; finite; lat [-90,90], lon [-180,180] | R+V | spherical Earth approximation; radius/model provenance |
| 13 | geography:spherical_polygon_area | coordinates; 3–10,000 vertices; legal finite coordinates | R+V | self-intersection/pole/antimeridian/large-polygon semantics incomplete |
| 14 | ict:base_conversion | value <=4,096 chars; source_base/target_base in 2/8/10/16 | R+V | Python arbitrary-precision int returned as JSON number; cross-language exactness risk |
| 15 | ict:truth_table | operator allowlist AND/OR/NOT/XOR/NAND/NOR/XNOR | R+V | current handler ignores optional operands; output schema missing |
| 16 | ict:boolean_expression_truth_table | expression <=160 chars; AST <=128 nodes; 1–8 single-letter variables | R+V | precedence/grammar semantics and independent evaluator needed |
| 17 | mathematics:linear_equation | equation <=160 chars; AST <=128; degree <=4; numeric literal abs <=1e9 | R+V | SymPy import eager at module boundary; exact rational/output schema not centralized |
| 18 | music:midi_pitch_frequency | midi_note 0–127; optional concert_a_hz default 440 | R only | tuning has no practical upper bound; derived frequency finite check missing |
| 19 | physics:projectile_motion | speed_m_s, angle_deg; optional gravity_m_s2=9.80665, initial_height_m=0 | R+V | optional/default semantics absent from required-only manifest; magnitude caps missing |
| 20 | physics:linear_kinematics | initial_velocity_m_s, acceleration_m_s2, time_s; finite; time >=0 | R+V | no practical magnitude limits; average_velocity nullable at t=0 |
| 21 | physics:work_and_energy | force_n, displacement_m, mass_kg, speed_m_s; optional angle_deg=0 | R+V | optional/default semantics absent; force/angle magnitude policy incomplete |
| 22 | statistics:descriptive_statistics | values; 1–100,000 finite numeric values | R+V | up to 100,000 modes; sorting/temporary lists; output rows/bytes not capped |
| 23 | statistics:frequency_table | values; 1–100,000 finite numeric values | V only | output up to 100,000 unique rows; router does not expose it |
| 24 | statistics:pearson_correlation | x,y; each 2–100,000; equal length; non-constant | V only | router does not expose; output schema and independent oracle incomplete |
| 25 | statistics:probability_distribution | distribution, parameters, operation; 16-name allowlist; operation has handler default but declaration requires it | Neither | default/declaration mismatch; nested distribution-specific schema required |
| 26 | statistics:hypothesis_test | test discriminator; test-specific groups/samples/tables | Neither | discriminated union missing; up to 10M aggregate values theoretically; binomial trials unbounded |
| 27 | statistics:one_sample_t_test | values, population_mean; 2–100,000; optional alternative/confidence_level | R only | direct test exists but output validator lacks dedicated name/profile |

### 1.1 Direct route parity details

The 16 R+V entries are:
- biology:dna_sequence_analysis;
- chemistry:molecule_analysis;
- chemistry:reaction_balance;
- chemistry:chemical_equilibrium;
- economics:market_equilibrium;
- economics:price_elasticity;
- geography:great_circle_distance;
- geography:spherical_polygon_area;
- ict:base_conversion;
- ict:truth_table;
- ict:boolean_expression_truth_table;
- mathematics:linear_equation;
- physics:projectile_motion;
- physics:linear_kinematics;
- physics:work_and_energy;
- statistics:descriptive_statistics.

Router-only six:
- astronomy:kepler_orbital_period;
- bangla:text_profile;
- electronics:ohms_law;
- english:text_profile;
- music:midi_pitch_frequency;
- statistics:one_sample_t_test.

Validator-only two:
- statistics:frequency_table;
- statistics:pearson_correlation.

Neither three:
- computer_science:python_static_analysis;
- statistics:probability_distribution;
- statistics:hypothesis_test.

---

## 2. Shared helper 31 capability parity matrix

All 31 are implemented in `cross_discipline_capabilities.py` and exposed through 11 subject wrapper engines. Their detailed handler field/type/bound matrix is in document 119.

All 31 have:
- subject declaration/wrapper entry;
- handler-local validation;
- no QuestionRouter direct contract;
- no EngineOutputValidator capability name;
- no central typed input schema;
- no central typed output schema;
- no production route/release proof through the lesson pipeline.

| # | Capability ID | Required/current input contract summary | Route parity | Main schema/semantic issue |
|---:|---|---|---|---|
| 28 | accounting_finance:financial_ratios | current_assets, current_liabilities, total_liabilities, total_equity, revenue, cost_of_goods_sold, operating_income, net_income; finite numbers, positive denominator constraints | Neither | currency/period consistency absent; float precision for money |
| 29 | accounting_finance:straight_line_depreciation | asset_cost, salvage_value, useful_life_years; nonnegative values, life >0, salvage <= cost | Neither | no partial-year/tax/impairment/accounting convention |
| 30 | accounting_finance:cash_conversion_cycle | net_credit_sales, cost_of_goods_sold, average_receivables, average_inventory, average_payables; optional period_days=365 | Neither | period/currency/balance consistency |
| 31 | arts_design:color_contrast | foreground, background; #RRGGBB strings | Neither | WCAG text contrast only; alpha/named colors unsupported |
| 32 | arts_design:hsl_color_harmony | color; #RRGGBB string | Neither | HSL rotation only; no design/accessibility semantics |
| 33 | arts_design:palette_contrast_audit | background, foregrounds; 1–50 RGB hex colors | Neither | text contrast only; output schema absent |
| 34 | business_management:break_even_analysis | fixed_cost, price_per_unit, variable_cost_per_unit; finite; price > variable cost | Neither | single-product constant-price model only |
| 35 | business_management:unit_economics | acquisition_spend, new_customers, monthly_revenue_per_customer, monthly_variable_cost_per_customer, monthly_customer_churn_rate; churn 0–1 | Neither | simplified LTV assumptions; churn fraction not percent |
| 36 | business_management:discounted_cash_flow | initial_investment, cash_flows (1–200), discount_rate 0–5 | Neither | end-period constant-rate model; no risk/inflation/tax |
| 37 | business_management:inventory_turnover | cost_of_goods_sold, opening_inventory, closing_inventory; optional period_days=365 | Neither | inventory valuation/period consistency |
| 38 | engineering:axial_member_analysis | axial_force_n, cross_section_area_mm2, length_mm, youngs_modulus_gpa, yield_strength_mpa | Neither | linear elastic centric axial assumptions; no buckling/fatigue/design-code |
| 39 | engineering:simply_supported_beam_center_load | point_load_n, span_m, youngs_modulus_gpa, second_moment_mm4 | Neither | ideal Euler-Bernoulli beam only |
| 40 | engineering:thermal_expansion | original_length_m, linear_expansion_per_c, temperature_change_c | Neither | constant coefficient/unconstrained linear model |
| 41 | health_sports_science:session_training_load | sessions; 1–500 records; duration and RPE bounds | Neither | RPE load only; no clinical/injury prediction |
| 42 | health_sports_science:weekly_training_load_summary | daily_loads; exactly 7 finite nonnegative values | Neither | constant-load monotony/strain semantics need explicit status |
| 43 | history:chronology_audit | events; 1–500; label/date/source bounds | Neither | source presence not historical truth; duplicate-date O(n²) |
| 44 | history:timeline_interval_analysis | start_date, end_date; ISO dates; end >= start | Neither | calendar arithmetic only; no event verification |
| 45 | law:legal_citation_completeness | jurisdiction, court, year, case_name; optional reporter/volume/page/neutral_citation/docket_number | Neither | completeness only; no legal citation verification/advice |
| 46 | law:irac_structure_check | issue, rule, application, conclusion; each <=5,000, total <=20,000 chars | Neither | structure only; no legal source or correctness |
| 47 | philosophy_ethics:argument_structure | premises (1–50), conclusion, inferential_link; text <=2,000 each | Neither | no premise truth, validity or soundness verification |
| 48 | philosophy_ethics:propositional_truth_table | expression <=500 chars; 1–8 variables | Neither | truth-functional subset only |
| 49 | philosophy_ethics:propositional_argument_validity | premises (1–10), conclusion; combined <=8 variables | Neither | formal validity only; natural-language translation not verified |
| 50 | political_science:dhondt_seat_allocation | parties (1–100), seats (1–10,000), nonnegative integer votes | Neither | ~1M comparisons, integer bit length unbounded, input-order ties |
| 51 | political_science:largest_remainder_allocation | parties (1–100), seats (1–10,000), nonnegative integer votes | Neither | tie policy and jurisdictional rules not modeled |
| 52 | political_science:voter_turnout | eligible_voters, ballots_cast; optional invalid_ballots=0 | Neither | integer magnitude unbounded; arithmetic only |
| 53 | psychology:likert_scale_score | items (1–200); label, response, reverse; optional min/max | Neither | scoring only; instrument validity/diagnosis not established |
| 54 | psychology:cronbach_alpha | responses; 2–10,000 respondents × 2–200 items | Neither | up to 2M cells; output/resource profile missing |
| 55 | psychology:z_score_standardization | values; list length 2–10,000; finite numeric values; population SD must be >0 | Neither | fixed population-standardization method; output z_scores length equals input; no output byte cap |
| 56 | sociology_anthropology:categorical_crosstab | records (1–10,000), row_field, column_field | Neither | up to 100M dense cells; P0 output amplification |
| 57 | sociology_anthropology:shannon_diversity | counts map (1–1,000 categories) | Neither | category labels/zero-count semantics/output schema |
| 58 | sociology_anthropology:gini_coefficient | values (2–100,000 finite nonnegative values) | Neither | O(n log n) sorting; output/resource profile missing |

### 2.1 Verified psychology:z_score_standardization contract

Source: `src/engines/cross_discipline_capabilities.py`, `z_score_standardization`.
- required input: `values` only;
- type: list of 2–10,000 finite numeric values; bool rejected by `_number`;
- rejects zero population standard deviation;
- success output: `ok`, `mean`, `population_standard_deviation`, `z_scores`, `method`, `limitations`;
- `z_scores` has exactly the same length/order as `values`;
- method is fixed to population-standard-deviation standardization; no sample `ddof` option.

The source schema is now reconciled; output-byte and magnitude bounds remain open.

---

## 3. Cross-cutting contract conflicts

These are not cosmetic metadata differences; they can cause false rejection, false acceptance or different behavior depending on installed dependencies.

| Capability | Current conflict | Required CCM representation |
|---|---|---|
| electronics:ohms_law | declaration lists all three required, handler requires exactly two non-null | oneOf three two-field combinations; optional/null semantics explicit |
| economics:price_elasticity | older research aliases differ from current handler keys | exact canonical current keys; legacy aliases only through versioned adapter |
| computer_science:python_static_analysis | older matrix calls source_code; handler uses code | exact handler key code |
| statistics:probability_distribution | operation default exists in handler but declaration requires it | resolve public contract from all callers; default explicitly declared or removed |
| physics:projectile_motion | optional gravity/height defaults absent from required-only manifest | optional fields + exact default values and provenance |
| physics:work_and_energy | optional angle default absent from required-only manifest | optional angle=0 with explicit semantics |
| music:midi_pitch_frequency | handler key concert_a_hz; older matrix uses tuning_hz | exact key plus alias migration policy |
| chemistry:reaction_balance | ChemPy and SymPy paths enforce different formula grammar/bounds | canonical pre-parser and one solver-independent schema |
| english:text_profile | request-controlled spaCy model/path | server-owned allowlist/model profile; no arbitrary path |
| statistics:hypothesis_test | test-specific shapes under one generic test field | discriminated union for each supported test |

---

## 4. Output schema baseline

For all 58:
- handler success outputs exist, but no complete typed output schema is centrally declared;
- optional/null output fields are not versioned in CCM;
- output key sets are not consistently checked against a capability-specific schema;
- output byte/item caps are not per capability;
- output validator may accept a bounded generic structure or block an unknown name;
- the 7 independent recomputation paths are not equivalent to complete output schemas.

The schema generator must derive candidate outputs from source handlers and fixtures, then require owner/domain review. Do not infer output schema from one happy-path fixture.

---

## 5. Test evidence baseline

Current source/test inventory:
- 55 distinct capability IDs are referenced in `tests/test_subject_engine_capability_matrix.py`;
- all 31 shared helper IDs have references in `tests/test_cross_discipline_capabilities.py`;
- `one_sample_t_test` has a separate direct-engine test in `tests/test_subject_engine_batch.py`;
- Chemistry optional adapter tests include direct adapter smoke cases;
- test-reference presence does not prove tests ran on the target deployment image or use independent expected values;
- tests generally call GlobalCore/engine handlers directly, not full API route.

Test coverage is a separate axis:
1. source handler reference;
2. unit test reference;
3. boundary test;
4. metamorphic/property test;
5. independent oracle test;
6. route integration test;
7. target image test;
8. resource/cancellation test.

A capability must not be labelled "tested" without stating which level is covered.

---

## 6. CCM schema migration states

Each capability should have one of these migration states:

- `SOURCE_INVENTORIED`: handler/declaration/input keys inspected.
- `CANDIDATE_SCHEMA_DRAFTED`: candidate input/output schemas authored.
- `SOURCE_PARITY_REVIEWED`: field names/defaults/nullability match handler and callers.
- `DOMAIN_REVIEWED`: domain owner approves semantics/units/assumptions.
- `SCHEMA_TESTED`: positive, negative, boundary and output fixtures pass.
- `ROUTE_SHADOWED`: shadow validator observes real route payload without changing behavior.
- `ADMISSION_ENFORCED`: authoritative validation exists at lower execution boundary.
- `ORACLE_VERIFIED`: independent correctness evidence passes.
- `RESOURCE_MEASURED`: target runtime CPU/RSS/latency/output/cancellation profile exists.
- `PRODUCTION_ADMITTED`: every required gate passes and owner approves.

A state transition requires evidence IDs; no state is inferred from registration.

---

## 7. Priority remediation order

### P0 — correctness of contract boundary
1. Create CCM records for all 58 IDs with current handler field names.
2. Resolve the 10 conflicts in §3.
3. Add strict schemas for pilot A/B.
4. Add schema checks at GlobalCore and EngineRegistry.
5. Add output schemas for the two pilots.
6. Keep all other 56 capabilities in report-only/unverified state.

### P0 — resource safety
1. categorical_crosstab: sparse output or pre-allocation cardinality cap.
2. hypothesis_test: aggregate observation cap and binomial trial cap.
3. DNA sequence: separate summary/full-sequence output.
4. frequency_table/descriptive_statistics: output row/byte cap.
5. English text profile: model allowlist/cache.
6. Chemistry native handlers: process isolation and dependency readiness.

### P1 — reachability
1. explicit subject selection preserves valid same-subject capability;
2. add route/validator coverage for missing six/two/three direct IDs;
3. add route/validator policy for 31 shared helpers;
4. complete API integration tests.

### P1 — correctness evidence
1. implement independent oracle corpus per family;
2. attach oracle profile to CCM;
3. verify 58 handler outputs against independent references;
4. do not reuse the production handler as its own oracle.

---

## 8. Required schema registry artifact

The initial CCM schema registry must be machine-readable and contain exactly 58 domain capability records, plus separate records for 3 shared global tools and 50 retrieval declarations. Do not merge those categories into one ambiguous count.

Each 58 record:
- capability_id and subject_id;
- handler source path + symbol;
- declaration version;
- input schema ID/version;
- output schema ID/version;
- source-bound rules;
- field defaults/nullability;
- cross-field rules;
- unit/dimension semantics;
- route parity state;
- output validator profile;
- test coverage references;
- oracle profile state;
- dependency profile;
- resource profile state;
- migration state.

Generated route/validator lists must derive from this registry. The LLM sees only a restricted subset allowed for the current question/subject.

---

## 9. Exit state

| Evidence | Status |
|---|---|
| 27 direct source inventory | COMPLETE FIRST PASS |
| 31 shared helper source inventory | COMPLETE FIRST PASS |
| 58 capability ID parity | CONSOLIDATED |
| 58 central typed input schemas | 0/58 |
| 58 central typed output schemas | 0/58 |
| Router direct coverage | 22/27 |
| Validator direct name coverage | 18/27 |
| Shared helper route/validator coverage | 0/31 |
| Independent recomputation | 7 direct capabilities |
| Oracle implementations | INCOMPLETE |
| Target resource profiles | 0/58 |
| Production admission | NONE |
| Schema generation/tests | NOT RUN |

**Final status:** IN_RESEARCH / DRAFT. The 58-capability contract parity baseline is consolidated. No schema has been generated and no capability is production-admitted by this document.

---

## References

1. [119 — Shared Helper Input Schemas, Bounds & Resource Audit](119-shared-helper-input-schemas-bounds-and-resource-audit-batch116.md).
2. [120 — Direct 27 Capability Input Schema, Dependency & Resource Audit](120-direct-capability-input-schema-dependency-resource-audit-batch117.md).
3. [117 — Complete 58-Capability Lesson-Route Reachability Matrix](117-complete-58-capability-reachability-matrix-batch114.md).
4. Main source commit `56bb17cee4f6416a10aa33e1bd8664a921ac86aa`.
