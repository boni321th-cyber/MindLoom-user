# 170 — Cross-Discipline Helper Formula, Input-Bound & Adversarial Audit (Batch 167)

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 167 — 31 cross-discipline helper source review  
**Document ID:** MINDLOOM-HELPER-IMPLEMENTATION-AUDIT-170  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — static source review; no runtime benchmark  
**Audited source:** main at 56bb17cee4f6416a10aa33e1bd8664a921ac86aa  
**Research date:** 2026-12-25  
**Change type:** Documentation only. No handler, test, schema, dependency, merge or deployment changed.

---

## 0. Executive decision

The 31 cross-discipline helpers are real deterministic handlers, not empty placeholders. Many include explicit bounds, finite-number checks, assumptions and limitations. However, the source review found several correctness/resource gaps that need attention before these handlers are exposed through the learner route.

Highest-priority findings:
1. categorical_crosstab permits up to 10,000 records but has no independent cap on row/column cardinality or row×column output cells. In the worst case it can attempt to build a 10,000 × 10,000 matrix (100 million cells).
2. shannon_diversity strips category labels, then assigns clean[label] = count. Two distinct raw keys that normalize to the same label overwrite rather than aggregate or reject, changing the total and entropy.
3. D'Hondt and largest-remainder accept arbitrarily large Python integer vote counts with no digit/magnitude cap. Their result objects include integer totals/quotients/remainders; large values can create expensive big-integer work or exceed JSON integer serialization/interoperability limits.
4. financial_ratios rejects cost_of_goods_sold > revenue, even though negative gross margin/loss-making periods are mathematically possible; the current rule is a policy restriction, not a mathematical necessity.
5. thermal_expansion requires a nonnegative coefficient, excluding negative-thermal-expansion materials unless that limitation is explicitly intended.
6. chronology_audit calculates duplicate dates with a nested repeated count, O(n²), although the input cap is 500.
7. IRAC and argument_structure set structure_complete=true when required text fields are merely non-empty. The limitations explain the narrow meaning, but the field name can be misread as validated reasoning.
8. palette_contrast_audit calls color_contrast directly; its regression comparison is not an independent accessibility oracle.

The remaining helpers generally have explicit input-count bounds and useful limitations, but still lack a complete independent-oracle/resource profile.

---

## 1. Helper-by-helper findings

| Subject / capability | Current implementation evidence | Main risk / review finding | Required next check |
|---|---|---|---|
| Accounting — financial_ratios | Current ratio, liabilities/equity, gross/operating/net margins; finite checks and denominator checks | Rejects COGS > revenue, excluding legitimate gross-loss periods; total liabilities vs interest-bearing debt definition must remain explicit | Add negative gross-margin fixtures or document a strict operating policy; compare each ratio with exact independent formula |
| Accounting — straight_line_depreciation | Cost, salvage, life; annual/monthly depreciation; salvage cannot exceed cost | No partial-year convention, impairment, tax rules or component accounting; limitations already disclose most | Test zero salvage, salvage=cost, fractional life and currency precision; do not imply tax treatment |
| Accounting — cash_conversion_cycle | DSO + DIO − DPO using supplied averages and period days | Formula is coherent; input definitions and period consistency are user-supplied | Independent formula fixtures; clarify credit sales, COGS and average-balance period |
| Arts — color_contrast | sRGB relative luminance and WCAG contrast thresholds | Core formula is plausible; only six-digit opaque RGB is accepted; no alpha blending | Compare against W3C normative test vectors and independent implementation |
| Arts — hsl_color_harmony | RGB→HSL conversion and complementary/analogous/triadic rotations | No explicit output validation or independent colour-space fixture set | Test grayscale, primaries, hue wrap, rounding and round-trip RGB |
| Arts — palette_contrast_audit | Iterates up to 50 foregrounds and calls color_contrast | Same handler is used for every pair; not independent oracle; checks text contrast only | Build a separate WCAG 2.2 reference implementation and include non-text-contrast limitation |
| Business — break_even_analysis | Contribution margin, exact break-even units and ceiling whole units | Formula assumes one product, constant price/cost and no capacity/demand effects; limitations are present | Test zero fixed cost, contribution <=0, fractional unit threshold and large magnitudes |
| Business — unit_economics | CAC, contribution, simple LTV, payback; churn in [0,1] | Churn=0 returns null LTV and labels it unbounded; this is an assumption, not observed infinite lifetime | Test churn=0, churn=1, CAC=0, negative contribution and extreme ratios; retain model limitations |
| Engineering — axial_member_analysis | Stress, strain, extension and yield safety factor with unit conversions | Does not assess buckling, fatigue, stress concentrations or code compliance; stated limitations are good | Exact dimensional/unit oracle; test tension/compression/zero force and near-overflow |
| Health — session_training_load | Up to 500 sessions, duration 1–1440 min, RPE 0–10 | Formula is session-RPE × duration; not a medical or injury model | Independent arithmetic fixtures; ensure UI labels arbitrary units and does not infer injury risk |
| History — chronology_audit | Up to 500 ISO dates, requires source text, sorts by date | Duplicate-date detection is O(n²); source field is not source verification | Replace repeated counting with Counter; require registry evidence before factual-history claims |
| Law — legal_citation_completeness | Required jurisdiction/court/year/case name and one citation identifier | Completeness only; year range 1500–2199 is a broad syntax rule, not jurisdiction-specific validation | Jurisdiction-specific citation fixtures and explicit source/edition verification; never label citation legally valid |
| Philosophy — argument_structure | 1–50 premises, conclusion and inferential link required | structure_complete=true means fields exist, not that argument is logically complete/valid | Rename status to fields_present or add explicit structural rubric; human-labelled examples |
| Political Science — dhondt_seat_allocation | Exact quotient comparison by integer cross-multiplication; max 100 parties/10,000 seats | Tie-breaking follows input order but is not surfaced; vote integers have no digit cap; O(seats×parties) | Define jurisdiction/tie policy, cap integer digits and test exact ties/large integers |
| Psychology — likert_scale_score | 1–200 items, scale width <=20, reverse coding and missing responses | Mechanical scoring only; no validated instrument identity/scoring key/license | Require instrument version and scoring key when used for a real instrument |
| Sociology — categorical_crosstab | Up to 10,000 records; builds all row×column cells and percentages | No cardinality/cell cap; worst case 100m cells, large output/memory exhaustion | Enforce row-category, column-category and product-cell caps before matrix construction |
| Business — discounted_cash_flow | Up to 200 cash-flow periods; discount rate 0–5; NPV | No negative discount rates; finite checks; no explicit bound on cash-flow magnitude; model assumptions matter | Independent exact fixture, extreme rates/flows, output-size and precision tests |
| Chemistry/visual — palette_contrast_audit | Up to 50 foreground colours; reports AA/AAA flags | Uses color_contrast handler as its calculation; no independent WCAG oracle | Compare to W3C fixtures and ensure thresholds use unrounded ratio |
| Engineering — simply_supported_beam_center_load | Euler–Bernoulli central point load; explicit unit conversions; finite checks | Only nonnegative downward load; assumes linear elastic small deflection; not design approval | Exact formula and dimensional tests; boundary checks for E, I, span and deflection |
| Philosophy — propositional_truth_table | Safe recursive-descent parser; max 8 variables; output at most 256 rows | Formal syntax only; recursive parser depth bounded indirectly by 500-char input | Exhaustive grammar/property tests and malformed nesting tests |
| Political Science — largest_remainder_allocation | Exact integer divmod quotas; max 100 parties/10,000 seats | Tie-breaking follows input order but is not explicit; no vote integer digit cap; summed totals can exceed input digit length | Define tie policy, cap integer digits and test exact remainder ties |
| Psychology — cronbach_alpha | Rectangular matrix, 2–10,000 respondents, 2–200 items; sample variance | Up to 2m cells; no numeric magnitude cap; alpha does not prove unidimensionality | Independent R psych/reference fixtures, memory benchmark, constant/negative-covariance cases |
| Sociology — shannon_diversity | Up to 1,000 categories, integer counts, natural-log entropy | Normalized category keys overwrite when raw labels differ only by surrounding whitespace | Reject duplicate normalized labels or aggregate them; add adversarial whitespace/case policy tests |
| Health — weekly_training_load_summary | Exactly seven daily loads; population SD, monotony and strain | Explicitly returns null monotony for constant load; metrics are not injury predictions | Independent formula fixtures and tests for all-zero/constant/one-spike loads |
| History — timeline_interval_analysis | ISO dates, nonnegative elapsed interval, inclusive calendar days | Clear calendar arithmetic; no timezone/time-of-day semantics | Leap-year, same-day, century and reversed-date fixtures |
| Law — irac_structure_check | Requires non-empty issue/rule/application/conclusion and counts words | structure_complete=true means four fields are non-empty, not that IRAC reasoning is correct | Rename to fields_present or add a human-reviewed rubric; never claim legal correctness |
| Accounting — cash_conversion_cycle | DSO/DIO/DPO and cycle with 1–366 period days | Same direct helper as above; negative cycle is allowed and explained | Validate accounting definitions and independent formulas |
| Arts — palette_contrast_audit | Up to 50 colors and contrast flags | Common-mode dependency on color_contrast; no pairwise palette or non-text audit | Separate oracle and explicit supported WCAG scope |
| Business — inventory_turnover | COGS / average inventory; days inventory from period days | COGS=0 yields turnover 0 and days_inventory null; average inventory must be positive | Test zero COGS, inventory values, period length and exact expected ratio |
| Engineering — thermal_expansion | ΔL=αL₀ΔT; final length must be nonnegative | Rejects α<0, excluding negative-thermal-expansion materials; no material source/version | Decide whether α may be signed; require material-specific coefficient provenance |
| Philosophy — propositional_argument_validity | Max 10 premises/8 variables; truth-table counterexample search | Reuses propositional_truth_table helper; no independent solver oracle; truth-functional only | Independent truth-table oracle or Z3 SAT comparison; test variable alignment and counterexamples |
| Political Science — voter_turnout | Integer counts; rejects cast>eligible and invalid>cast | Arithmetic is bounded logically, but no digit/magnitude cap and official data are not verified | Add digit cap and official-data source separation |
| Psychology — z_score_standardization | 2–10,000 values; population SD; constant vector rejected | Population vs sample choice is explicit; no magnitude cap and naive summation can lose precision | Compare to independent stable two-pass/online algorithm; test large-offset small-variance values |
| Sociology — gini_coefficient | 2–100,000 nonnegative values; sorted O(n log n) formula | Large input and float precision need profiling; clamp may hide tiny numerical drift | Independent pairwise formula on small samples and high-precision reference on boundary cases |

---

## 2. Confirmed resource/correctness defects

### 2.1 categorical_crosstab — output cardinality explosion

Input cap is 10,000 records. The implementation creates:
- one row for every unique row category;
- one column for every unique column category;
- a cell dictionary for every row×column pair;
- row percentages for every cell.

If every record has a unique row category and unique column category, the output attempts 10,000 × 10,000 = 100,000,000 cells despite only 10,000 input records.

This is not bounded by the record-count cap. The implementation must calculate category cardinalities and reject when the product exceeds a small explicit cell cap before building the matrix. The exact cap must be chosen from measured memory/response limits, not guessed.

### 2.2 shannon_diversity — normalized category overwrite

The implementation applies _text() to each category and assigns clean[label] = raw_count.

Example:
- input category "A": 2;
- input category " A ": 3;
- both normalize to "A";
- the second assignment overwrites the first, yielding 3 rather than 5 observations.

The function should either reject normalized-key collisions or sum the counts under an explicitly documented normalization policy. Silent overwrite is incorrect.

### 2.3 Vote allocation — unbounded integer sizes and implicit tie rules

D'Hondt and largest-remainder correctly use integer arithmetic for quotient/remainder comparisons, which is preferable to floating-point ranking.

However:
- vote values have no digit cap;
- totals and remainders can exceed input integer length;
- large-integer multiplication is repeated during D'Hondt seat allocation;
- JSON serialization/interoperability for very large integers is not specified;
- equal quotient/remainder ties are resolved by input order without an explicit returned tie-policy field.

Add bounded integer digit lengths, stable tie policy and exact string representation if values can exceed interoperable JSON integer range.

---

## 3. Correctness semantics that need clearer labels

- financial_ratios: gross margin may legitimately be negative; rejecting COGS > revenue should be a named policy, not described as mathematical invalidity.
- IRAC/argument_structure: non-empty fields do not mean reasoning is complete. Rename structure_complete to fields_present unless a real rubric is evaluated.
- palette_contrast_audit: it is a batch wrapper around color_contrast, not an independent accessibility check.
- thermal_expansion: negative alpha is physically possible for some materials; require an explicit supported-material scope or allow signed coefficients with validation.
- dhondt/largest remainder: tie resolution is a policy input, not an implementation detail.
- chronology_audit: source strings are provenance placeholders; the function does not verify the event or source.
- session/weekly training load: arbitrary units and monitoring metrics must not become injury prediction or medical advice.
- likert/cronbach: mechanical scores and internal consistency do not validate an instrument or establish a psychological construct.

---

## 4. Positive implementation patterns to preserve

- Shared _number() rejects booleans, non-numeric values and non-finite floats.
- Many helpers have explicit list-size limits and finite-result checks.
- Engineering helpers state model assumptions and avoid design approval claims.
- Legal and history helpers explicitly disclaim source/legal truth verification.
- D'Hondt and largest-remainder use exact integer comparisons rather than floating quotient sorting.
- Truth-table parser uses a bounded grammar and does not evaluate arbitrary Python.
- Gini uses an O(n log n) sorted formula rather than O(n²) pairwise comparisons.
- The helper registry is declarative and each helper has a handler and required-field list.

These are worth preserving; the next step is bounded fixes and independent tests, not rewriting all 31 helpers.

---

## 5. Required tests before learner-route exposure

P0:
1. crosstab high-cardinality 10k records; assert preflight rejects before cell allocation.
2. Shannon normalized-key collision; reject or aggregate explicitly.
3. D'Hondt and largest-remainder exact ties, input-order permutation, huge vote integers and serialization.
4. WCAG color contrast reference vectors independent from production function.
5. propositional truth-table and argument-validity exhaustive oracle.
6. engineering unit conversion and formula references.
7. Cronbach alpha comparison against independent statistical reference.

P1:
- accounting negative gross margin and period consistency;
- signed thermal expansion coefficient policy;
- training-load edge cases and model definitions;
- chronology date duplicates with Counter-based complexity;
- DCF extreme rates/flows;
- Likert instrument version and reverse-code mapping;
- Gini, Shannon and crosstab numerical reference fixtures.

All 31 helpers still require:
- typed input/output schema;
- maximum input complexity;
- timeout and output byte cap;
- CPU/RSS profile;
- dependency/license readiness;
- router and validator contract;
- independent correctness status.

---

## 6. Non-decisions

- No handler has been modified.
- No test was added or executed.
- No numeric cap has been chosen without measurement.
- No helper has been promoted to independently verified or learner-route ready.
- No professional, legal, health, financial or election claim is authorized by these deterministic calculations.

**Final status: IN_RESEARCH / DRAFT.** The 31 helpers are meaningful implementations, but crosstab cardinality, Shannon category normalization, vote integer bounds and several domain-semantics labels require fixes/tests before learner exposure.
