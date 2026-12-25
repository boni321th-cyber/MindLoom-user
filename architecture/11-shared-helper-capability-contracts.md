# 11 — Shared-Helper Capability Contracts & Complexity Audit

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** Shared-Helper Handler Audit  
**Document ID:** MINDLOOM-SHARED-HANDLER-AUDIT-011  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — source-grounded; not approved for implementation  
**Parent documents:** 00 Architecture Plan; 04 Runtime Execution Contract; 08 Capability Dependency & Readiness Matrix; 09 Capability Correctness, Dependency & Resource Evidence Matrix; 10 Direct Capability Handler Contracts  
**Repository:** boni321th-cyber/MindLoom-user  
**Branch:** docs/mindloom-architecture-plan  
**Scope:** All 31 domain capabilities registered by the shared cross-discipline helper across 11 Subject Engines.  
**Change type:** Documentation only. No application code, dependencies, tests, database, merge or deployment changed.

> Shared implementation reduces duplication, but does not make all 31 handlers one schema, one workload or one correctness domain. Each capability needs its own contract and workload bound.

---

## 0. Executive findings

This pass inspected all 31 helper functions, the shared numeric/text validators, the 11 Subject Engine registration modules and the canonical registration map.

### 0.1 Critical findings

1. **Categorical crosstab has a potentially explosive output matrix.** It accepts up to 10,000 records, derives row and column categories from those records, then emits every observed column category for every observed row category. With 10,000 distinct row categories and 10,000 distinct column categories, the constructed result can contain up to 100 million cells despite only 10,000 input records. There is no explicit row-category × column-category product cap before allocation. This is a P0 admission issue.
2. **Cronbach alpha allows up to 10,000 rows × 200 items = 2,000,000 input cells.** The handler creates column arrays and total-score data in addition to the input matrix. There is no explicit aggregate-cell cap or measured peak RSS.
3. **D'Hondt allocation allows 10,000 seats and 100 parties.** The source algorithm performs up to one million quotient comparisons and emits an allocation-order record per seat. Votes are Python integers without an explicit digit/magnitude cap; request size and big-integer arithmetic need a hard outer bound.
4. **Largest-remainder allocation also accepts up to 10,000 seats and 100 parties, with unbounded integer vote magnitudes.** Its loops are smaller, but large integers and output values still require input byte/bit-length limits.
5. **Gini accepts up to 100,000 values and sorts them.** Its CPU is O(n log n), with additional list/sort storage; no target-runtime profile exists.
6. **Argument/logic helpers are bounded by character, premise and variable counts, but output can still scale.** Propositional truth tables are capped at eight variables (256 rows); argument validity permits up to ten premises plus conclusion and checks a combined maximum of eight variables.
7. **Several helpers validate values but do not cap numeric magnitude.** The shared _number() rejects bool, non-numeric and non-finite values, then converts to float; it does not set a default upper/lower magnitude. A finite value may still be outside the domain's intended meaning or create intermediate overflow.
8. **The shared text helper's default is 240 characters, but each call can override it.** Some functions use 2,000 or 5,000 character limits, and nested record fields have their own limits. There is no single shared maximum payload size or aggregate text budget.

### 0.2 Evidence status

- 31/31 handler implementations inspected.
- 31/31 registrations found in one canonical register_discipline_capabilities() map.
- 11 Subject Engine modules delegate to that map; they do not duplicate the calculation code.
- Declared required-field names are known; they are still presence-only metadata.
- Independent oracle implementation/run: not established.
- CPU/RSS/latency/concurrency/output-byte measurements: unmeasured.
- No tests or benchmarks were run in this documentation pass.
- None of the 31 is certified production-ready by this audit.

---

## 1. Shared validators and registration contract

### 1.1 _number() semantics

The shared numeric validator:
- rejects booleans even though Python bool is an int subtype;
- accepts only Python int or float;
- converts to float;
- rejects non-finite float values;
- optionally applies a minimum, maximum and strict-minimum condition;
- has no default magnitude bound.

Implication: integer values outside float conversion range may raise OverflowError; callers generally catch it and return a failure object. The function does not validate domain units or a physical/economic plausibility range unless the handler explicitly supplies one.

### 1.2 _text() semantics

The shared text validator:
- requires a non-empty string;
- checks the original string length against a per-call maximum (default 240);
- returns the stripped string;
- does not normalize Unicode or validate language/content semantics.

The length check occurs before stripping, so leading/trailing whitespace counts toward the cap. Unicode normalization, grapheme count and encoded UTF-8 byte size are not enforced by this helper.

### 1.3 Registration map

The 31 handlers are registered through register_discipline_capabilities(engine) using a static mapping from subject ID to (capability ID, description, handler, required_fields). Each loader returns the already imported handler function. This is a single implementation source and should remain so unless a measured cohesion change justifies splitting the file.

The current CapabilitySpec.required_fields field only records names. It cannot express optional fields, nullable fields, conditional requirements, nested row schemas, list dimensions, per-field units or cross-field invariants. Runtime Admission must not treat this tuple as a complete schema.

---

## 2. Exact 31-capability registration and handler contract inventory

All handlers below live in src/engines/cross_discipline_capabilities.py. The “required keys” column reflects the actual canonical registration map. Optional fields and nested constraints are described separately.

| Subject / capability | Required top-level keys | Handler-specific input bounds and semantics | Successful output fields |
|---|---|---|---|
| Accounting / financial_ratios | current_assets, current_liabilities, total_liabilities, total_equity, revenue, cost_of_goods_sold, operating_income, net_income | All numeric finite; first six nonnegative; current liabilities, equity and revenue strictly positive; COGS <= revenue. No numeric magnitude cap. | ratios (current ratio, debt/equity, gross/operating/net margins), definitions, limitations |
| Accounting / straight_line_depreciation | asset_cost, salvage_value, useful_life_years | Cost/salvage >= 0; life > 0; salvage <= cost. No magnitude cap. | depreciable_amount, annual_depreciation, monthly_depreciation, method, limitations |
| Accounting / cash_conversion_cycle | net_credit_sales, cost_of_goods_sold, average_receivables, average_inventory, average_payables | Sales and COGS > 0; balances >= 0; optional period_days defaults 365 and is 1..366. | days_sales_outstanding, days_inventory_outstanding, days_payables_outstanding, cash_conversion_cycle_days, limitations |
| Arts / color_contrast | foreground, background | Both must be #RRGGBB strings, max 7 chars; computes WCAG relative luminance ratio. | contrast_ratio, AA/AAA normal/large text booleans, standard, limitations |
| Arts / hsl_color_harmony | color | #RRGGBB string, max 7 chars; RGB-to-HSL and hue rotations. | input, hsl, harmonies (complementary, analogous, triadic), limitations |
| Arts / palette_contrast_audit | foregrounds, background | Foregrounds list length 1..50; each colour validated by color_contrast; background #RRGGBB. | background, results, passing_aa_normal_text, limitations |
| Business / break_even_analysis | fixed_cost, price_per_unit, variable_cost_per_unit | Fixed/variable >= 0; price > 0 and strictly greater than variable cost. No magnitude cap. | contribution_per_unit, contribution_margin_ratio, exact/whole break-even units, whole-unit revenue, assumption, limitations |
| Business / unit_economics | acquisition_spend, new_customers, monthly_revenue_per_customer, monthly_variable_cost_per_customer, monthly_customer_churn_rate | Spend/revenue/cost >= 0; customer count > 0; churn 0..1; monthly contribution must be positive. Zero churn yields unbounded LTV status. | CAC, monthly contribution, simple LTV, LTV:CAC, LTV status, payback months, limitations |
| Business / discounted_cash_flow | initial_investment, cash_flows, discount_rate | Initial >= 0; rate 0..5; cash_flows list length 1..200; each flow finite numeric (may be negative). Uses end-of-period discounting. | net_present_value, present_value_by_period, decision_rule, limitations |
| Business / inventory_turnover | cost_of_goods_sold, opening_inventory, closing_inventory | Values >= 0; average inventory > 0; optional period_days defaults 365 and is 1..366. | average_inventory, inventory_turnover, days_inventory_outstanding, limitations |
| Engineering / axial_member_analysis | axial_force_n, cross_section_area_mm2, length_mm, youngs_modulus_gpa, yield_strength_mpa | Force may be signed; area, modulus, yield strength > 0; length >= 0. Linear elastic/centric assumptions; no magnitude cap. | axial_stress_mpa, engineering_strain, axial_extension_mm, yield_safety_factor, loading, assumptions, limitations |
| Engineering / simply_supported_beam_center_load | point_load_n, span_m, youngs_modulus_gpa, second_moment_mm4 | Load >= 0; span, modulus, second moment > 0. Euler-Bernoulli small-deflection model; no magnitude cap. | support_reaction_each_n, maximum_bending_moment_n_m, maximum_midspan_deflection_mm, model, limitations |
| Engineering / thermal_expansion | original_length_m, linear_expansion_per_c, temperature_change_c | Length and coefficient >= 0; temperature change signed; predicted final length cannot be negative. | length_change_m, final_length_m, length_change_mm, model, limitations |
| Health/Sports / session_training_load | sessions | List length 1..500; each item object with duration 0..1440 minutes (strictly >0) and RPE 0..10. Output row per session. | session_count, total_session_load_arbitrary_units, sessions, method, limitations |
| Health/Sports / weekly_training_load_summary | daily_loads | Exactly 7 numeric finite nonnegative daily loads; no magnitude cap. | daily_loads, weekly_load, mean_daily_load, population_standard_deviation, training_monotony, training_strain, method, limitations |
| History / chronology_audit | events | List length 1..500; each item object: label <=240 chars, date exactly ISO YYYY-MM-DD (<=10), source <=500 chars. Sorts supplied dates; duplicate date detection is quadratic in event count. | events, event_count, duplicate_dates, limitations |
| History / timeline_interval_analysis | start_date, end_date | Both ISO YYYY-MM-DD strings, max 10 chars; end must not precede start. | start_date, end_date, elapsed_days, elapsed_weeks, inclusive_calendar_days, limitations |
| Law / legal_citation_completeness | jurisdiction, court, year, case_name | Required text fields <=240; year regex permits 1500..2199; at least one optional identifier required: reporter, neutral citation or docket number. Optional reporter/volume/page/neutral citation/docket fields <=240. | citation_record, completeness, limitations |
| Law / irac_structure_check | issue, rule, application, conclusion | Each section non-empty text <=5,000 chars; no legal rule/citation validation. | structure, per-section word_counts, total_words, structure_complete, limitations |
| Philosophy / argument_structure | premises, conclusion, inferential_link | Premises list length 1..50; each premise, conclusion and link <=2,000 chars. Checks presence, not truth/validity. | premises, conclusion, inferential_link, premise_count, structure_complete, limitations |
| Philosophy / propositional_truth_table | expression | Expression <=500 chars; custom tokenizer/parser; 1..8 variables; output up to 256 rows. Operators: NOT, AND, XOR, OR, ->, <->. | variables, rows, classification, limitations |
| Philosophy / propositional_argument_validity | premises, conclusion | Premises list 1..10; each premise and conclusion <=500 chars; combined variable count 1..8; internally evaluates bounded truth tables. | valid, classification, variables, counterexamples, limitations |
| Politics / dhondt_seat_allocation | parties, seats | Parties list 1..100; seats integer 1..10,000; unique names <=120 chars; votes nonnegative integers with no digit/magnitude cap. Exact quotient comparison; input order wins ties. | method, results, allocation_order (one record per seat), tie_break, limitations |
| Politics / largest_remainder_allocation | parties, seats | Same parties and seat caps; unique names; nonnegative integer votes without explicit digit/magnitude cap. | method, total_votes, results, limitations |
| Politics / voter_turnout | eligible_voters, ballots_cast | Integer counts; optional invalid_ballots defaults 0; eligible > 0; cast <= eligible; invalid <= cast. Integer magnitude not capped. | turnout_percent, valid_ballots, invalid_ballots, valid_ballot_percent_of_cast, limitations |
| Psychology / likert_scale_score | items | Items list 1..200; label <=160; response integer or null; optional min/max integer scale bounds, max-min <=20; optional reverse boolean. Scale endpoints have no absolute magnitude cap. | scored_items, answered_items, missing_items, total_score, mean_score, scale min/max, limitations |
| Psychology / cronbach_alpha | responses | Rectangular list matrix: 2..10,000 rows × 2..200 columns; every cell numeric finite. Maximum Cartesian product is 2,000,000 cells. | cronbach_alpha, respondent_count, item_count, item_variances, total_score_variance, limitations |
| Psychology / z_score_standardization | values | List 2..10,000; finite numeric values; population standard deviation >0. | mean, population_standard_deviation, z_scores, method, limitations |
| Sociology / categorical_crosstab | records, row_field, column_field | Records list 1..10,000; distinct field names <=80 chars; each row/column category non-empty text <=120 chars. No row-category, column-category or matrix-cell product cap. | row_field, column_field, total_records, column_categories, rows with full cell maps and row percentages, limitations |
| Sociology / shannon_diversity | counts | Dict with 1..1,000 categories; category names <=120 chars; counts nonnegative integers. No count digit/magnitude cap. | total_observations, category_count, shannon_entropy_nats, effective_number_of_categories, proportions, limitations |
| Sociology / gini_coefficient | values | List 2..100,000; finite numeric values >=0; total must be positive. Sort-based calculation. | gini_coefficient, population_count, method, limitations |

---

## 3. High-priority workload and correctness review

### 3.1 Categorical crosstab — P0 matrix amplification

The implementation:
1. accepts at most 10,000 records;
2. builds observed row categories and column categories;
3. for every row category, constructs a cell dictionary containing every observed column category;
4. constructs row percentages for every cell.

Let R be the number of unique row categories and C the number of unique column categories. Output allocation is O(R × C), while R and C can each approach 10,000 under the current record limit. The theoretical upper bound is therefore 100,000,000 cell entries, even though the input list has only 10,000 records.

This is not a measured memory figure; it is a direct cardinality consequence of the implementation. A single request can amplify a sparse 10,000-record input into an extremely large dense result.

**Admission blocker:** enforce a pre-allocation maximum for R, C and R×C; preferably return sparse observed cells or reject high-cardinality combinations. Also cap serialized output bytes at the runtime boundary. A record-count cap alone is not sufficient.

### 3.2 Cronbach alpha — aggregate matrix size

The current limits allow 10,000 × 200 = 2 million numeric cells. The handler retains the original matrix, builds one list per item/column, computes total scores, and item variances. A target memory profile must include the request body, parsed Python objects, float conversions, columns, temporary sums and response serialization.

**Admission blocker:** define a total-cell cap independent of the per-dimension caps. Benchmark the largest valid rectangular matrix and reject before constructing columns when the aggregate budget is exceeded.

### 3.3 D'Hondt and Hamilton — integer magnitude and output

D'Hondt loops through each seat and compares every party's quotient by cross multiplication. With 10,000 seats and 100 parties, that is up to 999,000 candidate comparisons (approximately one million), plus a 10,000-row allocation history. Vote counts are arbitrary Python integers; no explicit maximum bit length is applied.

Hamilton computes exact integer quotas and remainders, sorts party remainders and emits one result per party. It is less iteration-heavy, but unbounded integer sizes still increase CPU/memory and can inflate input parsing.

**Admission requirements:** cap request bytes and vote integer bit length; measure D'Hondt worst-valid runtime; bound allocation-order output; define deterministic tie behavior as part of the public contract.

### 3.4 Gini and numeric collections

Gini accepts up to 100,000 values and sorts them. Its O(n log n) time and sorting allocation must be profiled. Z-score permits 10,000 values. Weekly training summary is fixed at seven values, but does not cap numeric magnitude. Cronbach's matrix has the much larger aggregate dimension.

No generic collection limit should be copied across these handlers. Each needs its own input and output budget.

### 3.5 Formal logic

The propositional parser uses a custom recursive-descent parser and does not execute Python. The expression cap is 500 characters and the variable cap is eight, so truth-table output is at most 256 rows. Argument validity permits at most ten premises plus a conclusion and a combined maximum of eight variables. This is a bounded logical evaluator, not natural-language argument analysis.

Required oracle: independently implement the truth-functional semantics, exhaustively compare every assignment for supported operators, and pin precedence/associativity, implication, biconditional and parenthesis behavior.

### 3.6 Domain interpretation safeguards

The handlers explicitly state that several outputs are structural or descriptive only:
- legal citation completeness is not citation verification or legal analysis;
- IRAC checks section presence, not legal correctness;
- argument structure does not prove validity or soundness;
- session/weekly training load does not diagnose or prescribe;
- Likert scoring and Cronbach alpha do not validate a psychological instrument or diagnose;
- turnout/apportionment arithmetic does not certify election data or apply jurisdiction-specific election law;
- financial ratios, NPV, break-even and unit economics are not investment recommendations;
- engineering formulas are simplified models, not design approval;
- WCAG colour contrast alone is not an accessibility conformance audit.

Teaching Delivery must preserve these scope statements and must not convert a calculator result into professional assurance.

---

## 4. Independent oracle plan for all 31 shared helpers

| Capability | Required independent reference |
|---|---|
| financial_ratios | Independently calculated accounting statements with zero/positive denominator cases and negative margins; pin each ratio definition |
| straight_line_depreciation | Hand-calculated asset cost/residual/life vectors; fractional useful life and salvage boundary |
| cash_conversion_cycle | Spreadsheet/reference calculations for DSO/DIO/DPO; period-day conventions and negative CCC cases |
| color_contrast | W3C WCAG relative-luminance reference vectors and threshold boundary tests |
| hsl_color_harmony | Independent RGB↔HSL conversion vectors; hue wrap, grayscale and rounding boundaries |
| palette_contrast_audit | Independent repeated WCAG contrast vectors and count invariants |
| break_even_analysis | Algebraic reference fixtures; zero fixed cost, exact integer break-even and ceiling behavior |
| unit_economics | Independent CAC, contribution, geometric-churn LTV and zero-churn semantics |
| discounted_cash_flow | Independent spreadsheet NPV vectors; period timing, zero/high rate, negative flows |
| inventory_turnover | Independent average inventory/turnover/day calculations; zero COGS and zero inventory cases |
| axial_member_analysis | Dimensional-analysis fixtures with unit conversion, tension/compression, zero force and safety factor |
| simply_supported_beam_center_load | Textbook Euler-Bernoulli beam vectors; verify N·mm/N·m and GPa/mm⁴ conversions |
| thermal_expansion | Independent ΔL = αLΔT vectors; contraction and zero-coefficient cases |
| session_training_load | Independent duration×RPE fixtures; max 500 sessions and total overflow |
| weekly_training_load_summary | Independently calculated population SD, monotony and strain; constant-load undefined case |
| chronology_audit | Date parser reference fixtures, stable same-date ordering, duplicate-date invariants |
| timeline_interval_analysis | Calendar library/reference cases including leap days and inclusive/exclusive day counts |
| legal_citation_completeness | Hand-labelled jurisdiction-specific field-presence cases; must not imply citation validity |
| irac_structure_check | Labelled structural corpus for missing/blank/overlong sections; no legal correctness claim |
| argument_structure | Labelled structural cases; negative controls where premises are present but invalid/unsound |
| propositional_truth_table | Independent Boolean evaluator with exhaustive assignments for all supported operators |
| propositional_argument_validity | Independent SAT/truth-table evaluator and exhaustive counterexample comparison |
| dhondt_seat_allocation | Independent quotient allocator and published reference fixtures; tie-breaking and seat conservation |
| largest_remainder_allocation | Independent Hamilton implementation; quota/remainder invariants and tie-breaking |
| voter_turnout | Exact integer arithmetic fixtures; zero turnout and invalid-ballot constraints |
| likert_scale_score | Independent reverse-scoring vectors, missing-data semantics and scale-boundary tests |
| cronbach_alpha | Independently computed sample variances and alpha reference matrices; constant-total-score and matrix-shape cases |
| z_score_standardization | Independent population mean/SD vectors; sum/mean and zero-variance invariants |
| categorical_crosstab | Independent sparse contingency table, row/column totals, percentages and high-cardinality adversarial cases |
| shannon_diversity | Independent entropy calculation with zero categories, normalization and effective-category invariants |
| gini_coefficient | Independent sorted-value Gini references; equal, single-dominant, zero-containing and scale-invariance cases |

These are required strategies, not evidence that an oracle suite already exists.

---

## 5. Runtime Admission policy derived from the helper audit

P0 requirements before public admission:
1. Add a maximum crosstab cell product and output-byte limit before dense matrix allocation.
2. Add an aggregate Cronbach matrix cell cap.
3. Bound party vote integer bit length and voter/count magnitudes by request bytes and domain-specific policy.
4. Benchmark D'Hondt at maximum parties/seats; bound allocation-order output.
5. Benchmark Gini at maximum accepted list length and set a measured resource budget.
6. Apply numeric magnitude policy to every unbounded scalar/list capability; do not infer safe ranges from float finiteness alone.
7. Validate nested schemas before invoking helpers, including item object keys and exact primitive types.
8. Preserve each handler's professional-scope limitations in user-facing teaching output.

P1 requirements:
- make output schemas explicit and versioned;
- pin formula conventions and tie-breaking semantics;
- add independent oracle fixtures and metamorphic invariants;
- define concurrency scope and thread-safety;
- capture CPU/wall/RSS/output-byte profiles on the target runtime.

No numeric CPU/RSS limit or execution class is assigned in this document because no benchmark was run.

---

## 6. Audit limitations and next batch

This pass did not:
- run tests or benchmarks;
- verify package readiness on Render;
- implement schema or resource controls;
- certify any formula as an independent oracle result;
- complete the non-capability import/call-site graph for documents/OCR, rendering, accessibility and audio.

**Next batch:** complete the repository-wide non-capability dependency and call-site audit, prioritizing document parsing/OCR, visualization/rendering, accessibility/sanitization and audio/voice. Identify actual imports, reachable API/worker entry points, file/model size limits, output amplification, native boundaries, and deployment targets. Then create the 58-row oracle implementation tracker and a benchmark data-capture protocol.

**Current conclusion:** all 31 shared-helper handlers have been inspected. The most serious newly identified source-level issue is the dense categorical-crosstab matrix amplification; Cronbach alpha, D'Hondt, Gini and other large collections also require aggregate resource budgets. None is resource-measured or production-certified.
