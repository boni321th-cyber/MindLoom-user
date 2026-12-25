# 119 — Shared Helper Input Schemas, Bounds & Resource Amplification Audit

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 116  
**Document ID:** MINDLOOM-SHARED-HELPER-SCHEMAS-119  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — source-level field/bounds inventory; no benchmarks or tests run  
**Repository:** boni321th-cyber/MindLoom-user  
**Source:** main 56bb17cee4f6416a10aa33e1bd8664a921ac86aa  
**Scope:** all 31 shared helper capabilities registered by cross_discipline_capabilities.py; required fields, types, bounds, semantic assumptions, complexity and output risks.  
**Change type:** Documentation only. No code, tests, dependencies, database, merge or deployment changed.

---

## 0. Executive conclusion

The 31 shared helper implementations have more real input validation than the generic CapabilitySpec required_fields list suggests. Most handlers validate types, finite numbers, array sizes and domain-specific constraints internally.

However, this validation is decentralized:
- CapabilitySpec records only required field names;
- nested object schemas, field types, optional fields, units and output schemas are not centrally declared;
- unknown extra fields are not rejected;
- most numeric fields have no upper magnitude bound;
- there is no common payload-byte limit at the handler boundary;
- output byte limits are not enforced by these functions.

A significant resource-amplification issue was found in categorical_crosstab:
- input is capped at 10,000 records;
- there is no cap on unique row/column categories;
- output construction creates a dense row-category × column-category matrix;
- 10,000 unique row categories and 10,000 unique column categories can request up to 100 million cells from only 10,000 records.

This needs a product-of-cardinalities admission guard before the capability can be considered safely bounded.

---

## 1. Shared validation primitives

Source: cross_discipline_capabilities.py.

### _number

- accepts Python int or float;
- explicitly rejects bool;
- converts to float;
- rejects non-finite values;
- optional minimum, maximum and strict_minimum;
- no default upper magnitude limit;
- large integer conversion may overflow or lose exact precision when represented as float.

Consequences:
- money/accounting values are binary floating-point, not exact decimal currency;
- very large finite inputs may overflow derived calculations, though most handlers check derived finiteness;
- numeric strings are rejected;
- units are encoded in field names, not normalized.

### _text

- requires non-empty string after strip;
- default maximum 240 characters;
- some fields override maximum;
- no Unicode normalization or domain grammar by default.

### Error contract

- handlers catch KeyError/TypeError/ValueError/OverflowError and selected ZeroDivisionError;
- failures return {ok:false,error}, with error text truncated to 120 characters;
- output keys/types are not declared in a central schema.

---

## 2. Full 31-capability input contract matrix

### 2.1 Accounting & Finance

| Capability | Required fields | Type/bounds | Semantic limits |
|---|---|---|---|
| financial_ratios | current_assets, current_liabilities, total_liabilities, total_equity, revenue, cost_of_goods_sold, operating_income, net_income | Numeric finite; first six >=0; current_liabilities, total_equity, revenue >0; COGS <= revenue | No currency/period consistency check; binary float; no upper magnitudes; ratio definitions/sector context matter |
| straight_line_depreciation | asset_cost, salvage_value, useful_life_years | Numeric finite; cost/salvage >=0; useful life >0; salvage <= cost | No partial-year, impairment, revaluation, tax or component-accounting rules |
| cash_conversion_cycle | net_credit_sales, cost_of_goods_sold, average_receivables, average_inventory, average_payables; optional period_days=365 | Numeric finite; sales and COGS >0; balances >=0; period 1–366 | Period totals and average balances must match; no period/currency/accounting convention check |

### 2.2 Arts & Design

| Capability | Required fields | Type/bounds | Semantic limits |
|---|---|---|---|
| color_contrast | foreground, background | Strings matching #RRGGBB exactly | WCAG relative luminance contrast only; no alpha, named colors, non-text contrast or full accessibility audit |
| hsl_color_harmony | color | String matching #RRGGBB | HSL rotations only; no palette suitability, cultural meaning or accessibility assessment |
| palette_contrast_audit | background, foregrounds | Background #RRGGBB; 1–50 foreground entries, each valid RGB hex | Dense output bounded by 50; text contrast only |

### 2.3 Business Management

| Capability | Required fields | Type/bounds | Semantic limits |
|---|---|---|---|
| break_even_analysis | fixed_cost, price_per_unit, variable_cost_per_unit | Numeric finite; fixed/variable >=0; price >0 and > variable cost | Single product, constant price/cost; no demand/capacity/tax/financing model |
| unit_economics | acquisition_spend, new_customers, monthly_revenue_per_customer, monthly_variable_cost_per_customer, monthly_customer_churn_rate | Numeric finite; spend/revenue/variable >=0; customers >0; churn 0–1 | Churn is a fraction, not percent; simplified constant-margin/geometric-churn LTV; not valuation |
| discounted_cash_flow | initial_investment, cash_flows, discount_rate | Initial >=0; 1–200 finite cash flows; rate 0–5 (0–500%) | End-of-period cash flows and constant rate; no inflation/risk/tax/forecast uncertainty |
| inventory_turnover | cost_of_goods_sold, opening_inventory, closing_inventory; optional period_days=365 | Numeric finite; COGS/opening/closing >=0; period 1–366; average inventory >0 | Inventory valuation/period/seasonality not validated |

### 2.4 Engineering

| Capability | Required fields | Type/bounds | Semantic limits |
|---|---|---|---|
| axial_member_analysis | axial_force_n, cross_section_area_mm2, length_mm, youngs_modulus_gpa, yield_strength_mpa | Numeric finite; force signed; area/E/yield >0; length >=0 | Linear elastic, prismatic, small deformation, centric axial load; no buckling/fatigue/stress concentration/code compliance |
| simply_supported_beam_center_load | point_load_n, span_m, youngs_modulus_gpa, second_moment_mm4 | Numeric finite; load >=0; span/E/I >0 | Central point load, simply supported Euler-Bernoulli beam; no shear deformation, stability, connection or design-code check |
| thermal_expansion | original_length_m, linear_expansion_per_c, temperature_change_c | Numeric finite; length/coefficient >=0; temperature change signed; final length >=0 | Constant coefficient, uniform temperature and unconstrained linear expansion |

### 2.5 Health & Sports Science

| Capability | Required fields | Type/bounds | Semantic limits |
|---|---|---|---|
| session_training_load | sessions | List of 1–500 objects; duration_minutes 0–1440 but strictly >0; session_rpe 0–10 | RPE-based monitoring only; no injury prediction or training prescription |
| weekly_training_load_summary | daily_loads | Exactly 7 finite nonnegative numeric values | Population SD; constant daily load produces undefined monotony/strain; not diagnosis or prescription |

### 2.6 History

| Capability | Required fields | Type/bounds | Semantic limits |
|---|---|---|---|
| chronology_audit | events | 1–500 objects; label <=240 chars; ISO date YYYY-MM-DD <=10 chars; source <=500 chars | Sorts supplied dates and checks source field presence; does not verify event/source truth; duplicate-date detection is O(n²), bounded by 500 |
| timeline_interval_analysis | start_date, end_date | ISO YYYY-MM-DD strings, <=10 chars; end >= start | Calendar arithmetic only; no event/historical verification |

### 2.7 Law

| Capability | Required fields | Type/bounds | Semantic limits |
|---|---|---|---|
| legal_citation_completeness | jurisdiction, court, year, case_name; optional reporter, volume, page, neutral_citation, docket_number | Required text <=240; year regex 1500–2199; at least one reporter/neutral citation/docket identifier | Completeness only; no jurisdiction-specific citation validation, law lookup or legal advice |
| irac_structure_check | issue, rule, application, conclusion | Four non-empty strings <=5,000 chars each; max total 20,000 chars | Structure/word counts only; no governing law, source or legal correctness validation |

### 2.8 Philosophy & Ethics

| Capability | Required fields | Type/bounds | Semantic limits |
|---|---|---|---|
| argument_structure | premises, conclusion, inferential_link | 1–50 premises, each <=2,000 chars; conclusion/link <=2,000 chars | Structure only; no premise truth, validity, soundness or moral correctness |
| propositional_truth_table | expression | Text <=500 chars; 1–8 variables; max 256 truth rows | Bounded truth-functional logic; no predicate/modal logic or natural-language truth |
| propositional_argument_validity | premises, conclusion | 1–10 premises, each <=500 chars; conclusion <=500; combined 1–8 variables | Formal truth-functional validity only; no premise truth or natural-language translation |

### 2.9 Political Science

| Capability | Required fields | Type/bounds | Semantic limits |
|---|---|---|---|
| dhondt_seat_allocation | parties, seats | 1–100 parties; seats integer 1–10,000; unique names <=120 chars; votes nonnegative integers; at least one positive vote | O(seats × parties), up to ~1,000,000 quotient comparisons; exact integer cross-multiplication; ties resolved by input order; no legal thresholds/district rules |
| largest_remainder_allocation | parties, seats | 1–100 parties; seats integer 1–10,000; unique names <=120 chars; votes nonnegative integers; total >0 | Exact integer quota arithmetic; ties resolved by input order; no jurisdiction-specific election rules |
| voter_turnout | eligible_voters, ballots_cast; optional invalid_ballots=0 | Nonnegative integers; eligible >0; cast <= eligible; invalid <= cast | No upper magnitude cap; arithmetic only; no election data/legitimacy verification |

### 2.10 Psychology

| Capability | Required fields | Type/bounds | Semantic limits |
|---|---|---|---|
| likert_scale_score | items; optional minimum=1, maximum=5 | 1–200 item objects; label <=160; response integer within scale or null; reverse boolean; scale bounds integer, min<max, width <=20 | No absolute min/max limit; mechanical scoring only; not validated instrument/diagnosis/norm |
| cronbach_alpha | responses | Rectangular matrix; 2–10,000 respondents; 2–200 items per row; all values finite numeric | Up to 2,000,000 numeric cells; complete matrix only; sample variance; alpha does not prove validity/unidimensionality |

### 2.11 Sociology & Anthropology

| Capability | Required fields | Type/bounds | Semantic limits |
|---|---|---|---|
| categorical_crosstab | records, row_field, column_field | 1–10,000 records; field names <=80; distinct fields; category strings <=120 | No row/column cardinality or dense-cell limit; possible 100M output cells; descriptive only |
| shannon_diversity | counts | Object of 1–1,000 categories; category label <=120; nonnegative integer counts; total >0 | Natural-log entropy in nats; descriptive only |
| gini_coefficient | values | 2–100,000 finite nonnegative numeric values; positive finite total | O(n log n) sorting; no upper value magnitude beyond float finite; descriptive only |

---

## 3. Resource amplification analysis

### 3.1 Critical: categorical_crosstab dense output

The input cap is 10,000 records, but the function:
- collects unique row categories;
- collects unique column categories;
- creates every row × every column cell for each row category.

Worst valid cardinality:
- 10,000 row categories;
- 10,000 column categories;
- 100,000,000 cell entries in output.

The input record cap does not bound the dense output matrix.

Required correction:
- count unique row and column categories while ingesting;
- enforce a product bound before building dense cells;
- consider sparse output with only observed cells;
- cap serialized output bytes/row count;
- add a pathological-valid test with mostly unique categories;
- benchmark memory before selecting exact cardinality limit.

This capability should be NOT_ADMITTED for untrusted public payloads until a cell/output bound exists.

### 3.2 Cronbach alpha matrix

Maximum declared shape:
- 10,000 rows × 200 columns = 2,000,000 values.

This is a substantial valid payload. Python JSON objects, lists, float conversions and duplicate references can use materially more memory than the raw numeric bytes.

Required:
- payload byte cap;
- total cell cap;
- measured peak RSS;
- bounded concurrency;
- reject sparse/ragged matrices (already rectangular validation);
- benchmark 2M-cell valid case on target runtime.

### 3.3 D'Hondt allocation

Maximum loop work:
- 10,000 seats × 100 parties = about 1,000,000 quotient comparisons.
- allocation_order returns up to 10,000 rows.

Integer vote counts have no magnitude limit. Very large JSON integers increase arithmetic cost and output size.

Required:
- maximum vote integer digits/bit length;
- output byte cap or compact quotient trace option;
- benchmark max parties/seats;
- tie-break policy is currently input order and must be visible in output.

### 3.4 Gini coefficient

Maximum 100,000 values and sort O(n log n). This can be a high-memory Python list plus sort. No output list of all values is returned, but input and sorted copy may coexist.

Required:
- measured RSS/time;
- input byte cap;
- consider in-place sort of a fresh list or streaming alternatives if useful;
- bounded concurrency.

### 3.5 Other bounded collections

- session_training_load: 500 records;
- chronology_audit: 500 events, but duplicate-date check is quadratic;
- crosstab: 10,000 records, but output product is unbounded as above;
- Likert: 200 items;
- DCF: 200 cash flows;
- palette audit: 50 colors;
- Shannon: 1,000 categories;
- argument structure: 50 premises;
- propositional truth table: 256 rows;
- propositional argument: 10 premises and 8 combined variables;
- largest remainder: 100 parties and 10,000 seats but output only 100 allocations.

No measured CPU/RSS/latency profile exists for these limits.

---

## 4. Numerical correctness and domain assumptions

### 4.1 Float precision

The common _number helper converts accepted integers/floats to binary float. This is not appropriate as a universal exact-money contract.

Recommendations:
- financial currency inputs should use decimal strings/Decimal or integer minor units;
- DCF and ratio calculations should preserve declared decimal semantics where exactness matters;
- retain input unit/currency/period metadata;
- avoid accepting arbitrary magnitude without a domain range.

### 4.2 Unit semantics

Field names encode units for Engineering tools, but there is no shared unit registry or conversion layer:
- axial_force_n;
- cross_section_area_mm2;
- length_mm;
- youngs_modulus_gpa;
- yield_strength_mpa;
- point_load_n;
- span_m;
- second_moment_mm4;
- original_length_m;
- linear_expansion_per_c.

The handlers assume callers supplied compatible units. Wrong-unit payloads can produce plausible but incorrect values.

### 4.3 Statistical method identity

- z_score_standardization uses population standard deviation.
- cronbach_alpha uses sample variance for item and total scores.
- shannon_diversity uses natural logarithms (nats).
- Gini uses sorted-value finite-population formula and clamps the result to [0,1].
- Likert scale supports missing null responses and reverse scoring.

These method choices should be declared in output schema/version and oracle fixtures.

### 4.4 Structural tools are not truth oracles

- chronology_audit sorts user dates; it does not verify events.
- legal_citation_completeness checks field presence; it does not verify legal citations.
- argument_structure checks components; it does not assess argument validity.
- IRAC checks text in four sections; it does not assess law.
- voter_turnout calculates from supplied counts; it does not verify election data.
- session/weekly training load are descriptive; they do not prescribe or diagnose.

The handler limitations are useful and should remain in learner-facing context when these tools are used.

---

## 5. Central schema gaps

The 31 helper functions have inline validation but no central typed schema for:
- field type;
- nested object structure;
- optional fields/defaults;
- enum values;
- unit;
- locale;
- magnitude bounds;
- cross-field invariants;
- maximum serialized input bytes;
- maximum output bytes;
- error enum;
- schema version.

DemandDrivenSubjectEngine required_fields checks key presence only. The handler then validates selected fields. Unknown extra keys are accepted.

Required manifest schema must describe all these fields and keep handler validation as defense in depth.

---

## 6. Oracle and test implications

Every helper requires its own correctness strategy:
- finance: independent Decimal spreadsheet/reference vectors;
- color contrast: independent WCAG reference vectors;
- break-even/DCF: exact spreadsheet fixtures and edge cases;
- engineering: independent textbook/unit-consistent calculations;
- training load: formula oracle plus explicit non-medical limitation;
- chronology/date: independent datetime edge fixtures;
- legal/IRAC/argument: labelled structural fixtures, not truth claims;
- apportionment: independent exact integer implementation and tie fixtures;
- Likert/Cronbach: independent statistics package and published vectors;
- crosstab: independent sparse reference implementation;
- Shannon/Gini/z-score: independent statistical library and reference data.

Test-reference presence is not oracle pass. No tests were run in this batch.

---

## 7. Required admission changes

Before any of these helpers is publicly routable:
1. add central input/output schema;
2. add payload-byte and nested-array limits;
3. add explicit units/currency/period metadata where relevant;
4. add cross-field invariants;
5. add output byte/cell limits;
6. add independent oracle profile;
7. add measured CPU/RSS/cold/warm/concurrent benchmarks;
8. assign execution class;
9. add learner-visible limitations;
10. pass end-to-end route/validator tests.

Immediate priority:
- categorical_crosstab dense output product cap;
- Cronbach 2M-cell memory profile;
- Gini 100k sorting profile;
- D'Hondt 1M-loop and 10k-row output profile;
- financial Decimal policy.

---

## 8. Readiness state

| Area | Status |
|---|---|
| 31 shared helper functions | SOURCE_CONFIRMED |
| Required field names | SOURCE_CONFIRMED |
| Basic type/range checks | HANDLER_LEVEL |
| Central typed input schemas | NOT DECLARED |
| Central output schemas | NOT DECLARED |
| Unknown-field rejection | NOT IMPLEMENTED |
| Common input byte cap | NOT ESTABLISHED AT HANDLER |
| Common output byte cap | NOT ESTABLISHED |
| Unit/currency metadata | PARTIAL/FIELD-NAME ASSUMPTION |
| Independent oracle pass | NOT ESTABLISHED |
| CPU/RSS benchmark | NOT RUN |
| Categorical crosstab dense output bound | CRITICAL GAP |
| Production admission | NOT APPROVED |

**Final status:** IN_RESEARCH / DRAFT. The 31 shared helpers have meaningful inline checks, but the manifest contract is incomplete and crosstab output cardinality is not bounded by its input-record cap. Complete schemas, output bounds and measured resource profiles are required before route enablement.
