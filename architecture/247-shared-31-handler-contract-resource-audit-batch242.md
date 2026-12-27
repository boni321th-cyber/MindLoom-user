# Complete Shared 31-Handler Contract and Resource Audit — Batch 242

**Document ID:** MINDLOOM-ARCH-247  
**Research batch:** 242  
**Status:** IN_RESEARCH / DRAFT — source inspection; no tests executed  
**Application source:** `main`, `src/engines/cross_discipline_capabilities.py`  
**Scope:** All 31 handlers registered by `register_discipline_capabilities` across eleven broad subject engines.

---

## 1. Executive summary

The registration map contains exactly **31 capability registrations across 11 subject IDs**:

| Subject ID | Count | Registered capability IDs |
|---|---:|---|
| accounting_finance | 3 | financial_ratios, straight_line_depreciation, cash_conversion_cycle |
| arts_design | 3 | color_contrast, hsl_color_harmony, palette_contrast_audit |
| business_management | 4 | break_even_analysis, unit_economics, discounted_cash_flow, inventory_turnover |
| engineering | 3 | axial_member_analysis, simply_supported_beam_center_load, thermal_expansion |
| health_sports_science | 2 | session_training_load, weekly_training_load_summary |
| history | 2 | chronology_audit, timeline_interval_analysis |
| law | 2 | legal_citation_completeness, irac_structure_check |
| philosophy_ethics | 3 | argument_structure, propositional_truth_table, propositional_argument_validity |
| political_science | 3 | dhondt_seat_allocation, largest_remainder_allocation, voter_turnout |
| psychology | 3 | likert_scale_score, cronbach_alpha, z_score_standardization |
| sociology_anthropology | 3 | categorical_crosstab, shannon_diversity, gini_coefficient |
| **Total** | **31** | |

The tools are generally input-driven calculators and structural analyzers rather than topic-specific curriculum engines. Several explicitly disclaim professional or causal conclusions. This is consistent with the topic-independent engine boundary.

**One concrete correctness defect was identified in source:** `shannon_diversity` normalizes category labels by trimming whitespace and writes them into a new dictionary without checking whether two original keys collapse to the same normalized label. For example, distinct input keys `"cat"` and `" cat "` normalize to the same key; one count overwrites the other. This is a reproducible code-path defect, not a claim about a production incident. No test was run or added.

Other material issues are contract/resource gaps rather than confirmed wrong results: recursive parser depth, large response matrices, dense crosstab output, numerical stability, float overflow and missing aggregate payload/output budgets.

## 2. Audit methodology and limits

Every registration was matched to its exact handler function, required field tuple and implementation body. Review covered:
- type/range and collection validation;
- formula and statistical convention;
- output shape and rounding;
- worst-case algorithmic growth;
- domain assumptions and disclaimers;
- independent oracle or authoritative evidence needs.

No runtime execution, test suite, benchmark, dependency installation or production call was performed. Any risk requiring measurement is labelled as a required follow-up, not as a proven runtime exploit.

## 3. Shared helper contract

### `_number`
- Rejects booleans and values outside int/float; converts to float; rejects NaN/Infinity; applies optional min/max and strict-minimum constraints.
- A very large Python integer may raise `OverflowError` during float conversion. Callers generally catch `OverflowError`, but every handler must retain a tested, stable error envelope.
- Converting all numeric values to binary float loses integer precision above the exact-integer range and may underflow small magnitudes. Exact counts and vote totals should remain integers.
- This helper does not express units, measurement uncertainty, significant figures or domain-specific constraints.

### `_text`
- Requires nonempty text and a character ceiling, then returns stripped text.
- Stripping can merge distinct raw labels. Callers using normalized strings as dictionary keys must detect collisions where overwriting would lose data.
- Character count is not a byte-size budget; Unicode payload bytes and aggregate nested input sizes still need request-level limits.

### `_failure`
- Returns `ok: false` and truncates the exception message to 120 characters.
- Error messages are not a stable machine-readable error taxonomy. Prefer canonical error codes with safe field metadata, while retaining private trace/correlation IDs outside learner-facing payloads.

## 4. Per-handler findings

### A. Accounting & Finance

#### 4.1 `financial_ratios`
- Requires eight financial inputs. Current assets, current liabilities, total liabilities, equity, revenue and COGS are nonnegative; current liabilities, equity and revenue must be positive; COGS cannot exceed revenue. Operating and net income may be signed.
- Returns current ratio, debt/equity, gross margin, operating margin and net margin with definitions.
- Gaps: no currency/period/statement basis metadata; no validation that balance-sheet and income-statement periods align; no sector/accounting-policy comparability; ratios may be mathematically valid but economically misleading. Float conversion can lose precision for large monetary values.
- Oracle: independent decimal/rational fixtures; domain review for accounting definitions, sign conventions and period alignment.
- Status: structured input only; descriptive, not credit/investment advice.

#### 4.2 `straight_line_depreciation`
- Requires nonnegative asset cost and salvage value, positive useful life, and salvage not greater than cost.
- Computes depreciable amount, annual and monthly depreciation.
- Gaps: partial-year conventions, component accounting, residual-value changes, impairment, revaluation, tax rules and useful-life units are outside scope; no explicit currency or reporting-period contract.
- Oracle: independent formula fixtures including zero depreciable amount, fractional life, large magnitudes and boundary equality.
- Status: structured input only; accounting/tax limitations must remain visible.

#### 4.3 `cash_conversion_cycle`
- Period days defaults to 365 and is bounded 1–366. Net credit sales and COGS must be positive; average receivables/inventory/payables nonnegative.
- Computes DSO, DIO, DPO and DSO + DIO − DPO. Negative cycle is explicitly permitted.
- Gaps: average balance calculation and period matching are caller responsibilities; COGS-based inventory/payables days and net-credit-sales DSO depend on consistent accounting definitions; no currency/period provenance.
- Oracle: independently derived day-count fixtures, negative/zero balances, 366-day period and seasonal interpretation review.
- Status: structured input only; not a standalone performance judgment.

### B. Arts & Design

#### 4.4 `color_contrast`
- Accepts two six-digit hexadecimal RGB strings. Converts sRGB channels to linear values and computes relative luminance and contrast ratio.
- Rounds the displayed ratio to four decimals but computes WCAG pass/fail thresholds using the unrounded ratio.
- Thresholds are 4.5:1/3:1 for AA normal/large text and 7:1/4.5:1 for AAA normal/large text.
- Gaps: this is text-to-background contrast only, not a complete accessibility audit; alpha/transparency, gradients, images, non-text UI components and actual rendered backgrounds are outside scope.
- Oracle: independent implementation against W3C WCAG 2.2 sRGB relative-luminance and contrast definitions; test threshold-adjacent colours and rounding display.
- Status: structured input only; never imply whole-interface WCAG conformance.

#### 4.5 `hsl_color_harmony`
- Parses six-digit RGB hex, converts to HSL and returns complementary, analogous and triadic hue rotations.
- Gaps: achromatic colours force hue to zero, so generated harmonies are arbitrary hue rotations from a neutral input; rounding to 8-bit RGB can create duplicate outputs; no gamut/contrast/accessibility evaluation or perceptual uniformity guarantee.
- Oracle: independent RGB↔HSL reference fixtures, grayscale and primary/secondary boundary colours; define rounding convention.
- Status: deterministic design aid, not a palette-quality judgment.

#### 4.6 `palette_contrast_audit`
- Accepts 1–50 foreground colours and one background, delegates each comparison to `color_contrast`, and returns per-colour AA/AAA results and AA-normal pass count.
- Gaps: list size is bounded but output size and aggregate request bytes are not centrally budgeted; one invalid foreground fails the whole batch; output omits the AAA-large flag although the underlying helper computes it.
- Oracle: same W3C-derived independent fixtures as `color_contrast`; verify batch aggregation and failure semantics.
- Status: structured input only; partial-success policy must be explicit.

### C. Business Management

#### 4.7 `break_even_analysis`
- Fixed cost and variable cost are nonnegative; price is positive and must exceed variable cost. Computes unit contribution, contribution margin, exact break-even units, ceiling whole units and revenue at whole units.
- Gaps: one product, constant price/cost, no capacity, demand, tax or financing; zero fixed cost returns zero break-even units. No currency/time-period metadata.
- Oracle: independent algebraic fixtures, fixed cost zero, price approaching variable cost, fractional unit thresholds and extreme magnitudes.
- Status: structured input only; not a forecast.

#### 4.8 `unit_economics`
- Requires nonnegative acquisition spend, positive new-customer count, nonnegative monthly revenue/cost, and churn in [0,1]. Monthly contribution must be positive.
- Computes CAC, contribution, simplified LTV = contribution/churn for positive churn, LTV:CAC where CAC > 0, and payback months.
- At zero churn, LTV is null and status says unbounded under the model; at zero acquisition spend, LTV:CAC is null.
- Gaps: constant margin and geometric churn assumptions; no discounting, cohort retention, expansion, contraction, refunds, overhead, acquisition attribution, time-varying churn or uncertainty. Infinite-LTV wording can be misread as a real forecast.
- Oracle: independent algebraic fixtures plus sensitivity/limit tests around churn→0 and CAC→0; domain review of model assumptions.
- Status: structured input only; never a valuation or investment recommendation.

#### 4.9 `discounted_cash_flow`
- Initial investment nonnegative; discount rate [0,5]; 1–200 cash flows, each finite numeric. Discounts end-of-period flows at a constant rate and returns NPV and each period PV.
- Gaps: no explicit period/currency/inflation basis; no terminal value, mid-period convention, taxes, risk adjustment or uncertainty; rate up to 500% is mathematically accepted but may be nonsensical in context. A rate of zero is permitted.
- Oracle: independent high-precision decimal fixtures and known NPV cases; test negative cash flows, zero rate and large flow magnitudes.
- Status: structured input only; output is not an investment recommendation.

#### 4.10 `inventory_turnover`
- COGS, opening inventory and closing inventory are nonnegative; period days 1–366. Average inventory must be positive. Zero COGS produces zero turnover and null days inventory.
- Gaps: period and inventory valuation consistency are caller-provided; no product/sector/seasonality context; no explicit unit/currency validation.
- Oracle: independent ratio fixtures and zero-COGS/zero-average-inventory boundaries.
- Status: structured input only.

### D. Engineering

#### 4.11 `axial_member_analysis`
- Accepts signed axial force; positive area, length ≥0, positive Young's modulus and yield strength. Converts GPa to N/mm² and calculates stress, strain, extension and yield safety factor.
- Zero force returns null safety factor; force sign labels tension/compression.
- Gaps: linear-elastic, small-strain, prismatic, centric assumptions only; compression buckling, fatigue, stress concentration, plasticity, fracture, connections and codes excluded. No geometry/material provenance. Very small positive area/modulus may amplify results.
- Oracle: independent dimensional derivation and mechanics reference cases; test tension/compression, zero force, small area, extreme values and unit conversions.
- Status: elevated domain review; explicitly not engineering design approval.

#### 4.12 `simply_supported_beam_center_load`
- Nonnegative point load, positive span, modulus and second moment. Converts span m→mm and modulus GPa→N/mm²; computes equal reactions, central-load maximum moment and Euler–Bernoulli midspan deflection.
- Gaps: no section modulus, bending stress, shear, load combinations, stability, connection behavior or design code; deflection formula assumes prismatic linear-elastic beam and small deflection. Intermediate `span_mm ** 3` can overflow for extreme finite inputs.
- Oracle: independent beam-theory derivation and published textbook benchmark cases; dimensional checks and overflow boundaries.
- Status: elevated domain review; no design approval.

#### 4.13 `thermal_expansion`
- Nonnegative original length and coefficient; signed temperature change. Computes ΔL = αL₀ΔT and final length; rejects negative final length.
- Gaps: restricting coefficient to nonnegative excludes materials with negative thermal expansion; constant coefficient, uniform temperature, unconstrained 1-D expansion only; phase change, anisotropy and restraints excluded.
- Oracle: independent unit-aware fixtures; negative ΔT, zero length/coefficient, extreme magnitude and material-scope review.
- Status: structured input only for explicitly nonnegative-coefficient model.

### E. Health & Sports Science

#### 4.14 `session_training_load`
- 1–500 sessions; each duration >0 and ≤1,440 minutes; session RPE in [0,10]. Returns duration×RPE for each session and total.
- Gaps: no session date, sport, athlete context, measurement reliability or missing-session semantics. A 0 RPE session is accepted. The output is monitoring arithmetic, not injury/fitness diagnosis or training prescription.
- Oracle: independent arithmetic fixtures; boundary and aggregate-session tests.
- Status: descriptive only; never personalized medical/training advice.

#### 4.15 `weekly_training_load_summary`
- Requires exactly seven finite nonnegative daily loads. Computes total, mean, population SD, monotony = mean/SD and strain = total×monotony. Constant load returns null monotony/strain.
- Gaps: population SD is a deliberate convention but must be distinguished from sample SD; daily aggregation and session-RPE provenance are absent; no evidence that these metrics predict injury or overtraining.
- Oracle: independent statistics fixtures and zero-variance, all-zero, single-spike and high-magnitude tests.
- Status: descriptive monitoring only; no diagnosis or prescription.

### F. History

#### 4.16 `chronology_audit`
- 1–500 events; each requires label, ISO date and source text. Sorts by date and reports duplicate dates.
- Gaps: source string is not verified evidence; date-only ISO semantics ignore calendars/time zones and uncertain historical dates; duplicate-date detection is a nested count over the ordered list (bounded at 500 but quadratic).
- Oracle: standard-library date fixtures and independent stable-sort/duplicate checks.
- Status: structural chronology only, not historical fact verification.

#### 4.17 `timeline_interval_analysis`
- Requires ISO YYYY-MM-DD dates and end ≥ start. Returns elapsed days, elapsed weeks and inclusive calendar days.
- Gaps: date-only calendar arithmetic, no timezone/time-of-day or historical calendar system; inclusive/exclusive semantics must remain explicit.
- Oracle: independent date arithmetic across leap days, year boundaries, same-day interval and maximum supported date.
- Status: deterministic date arithmetic only.

### G. Law

#### 4.18 `legal_citation_completeness`
- Requires jurisdiction, court, year and case name; year is restricted to a four-digit range from 1500 to 2199; at least one reporter, neutral citation or docket identifier is required.
- Gaps: citation formats and year ranges vary by jurisdiction; it does not resolve or verify a case, court, reporter, precedent status or applicable law. Required fields may reject valid citation styles.
- Oracle: jurisdiction-specific citation-format corpus and qualified legal review; do not use generic string completeness as legal validity.
- Status: metadata completeness only; not legal advice.

#### 4.19 `irac_structure_check`
- Requires nonempty Issue, Rule, Application and Conclusion sections, each at most 5,000 characters; counts whitespace-separated words.
- Gaps: no legal correctness, authority, jurisdiction, reasoning quality or argument coherence is evaluated. Whitespace split is a simple count convention, not linguistic tokenization.
- Oracle: deterministic section/word-count fixtures; legal expert review only if a substantive correctness claim is introduced.
- Status: structural writing aid only.

### H. Philosophy & Ethics

#### 4.20 `argument_structure`
- Requires 1–50 premises, conclusion and inferential-link text; each field is bounded at 2,000 characters.
- Gaps: no formal validity, premise truth, soundness, ambiguity or moral correctness analysis. Aggregate text length can approach roughly 104 KB before serialization overhead.
- Oracle: schema/structure fixtures only; substantive reasoning requires formal logic or human review.
- Status: structural only.

#### 4.21 `propositional_truth_table`
- Input expression max 500 characters; lexer recognizes variables A–Z, parentheses, NOT/AND/XOR/OR, implication and biconditional. Recursive-descent parser builds a small AST; 1–8 variables produce at most 256 rows.
- Gaps: nested parentheses and unary NOT recurse without an explicit parser-depth cap; a sufficiently nested 500-character expression may reach Python recursion limits. Recursive evaluation depth is also input-shaped. Operator precedence and associativity are encoded in parser functions and need a published grammar.
- Oracle: independently implemented truth-table evaluator; complete grammar/precedence fixtures, nested depth boundaries and all 8-variable assignments.
- Status: structured input only; parser depth remains a release gate.

#### 4.22 `propositional_argument_validity`
- Accepts 1–10 premise expressions and one conclusion, each max 500 characters. It builds individual truth tables, unions variables (1–8), then enumerates assignments and returns counterexamples.
- Gaps: total combined expression bytes are not separately bounded beyond per-expression limits; parser recursion risk is inherited; no natural-language translation or premise-truth checking.
- Oracle: independent SAT/brute-force truth-table oracle and known valid/invalid argument fixtures; verify variable remapping and counterexample completeness.
- Status: formal truth-functional validity only.

### I. Political Science

#### 4.23 `dhondt_seat_allocation`
- 1–100 parties, 1–10,000 seats, nonnegative integer votes, unique trimmed party names and at least one positive vote.
- Uses exact integer cross-multiplication for quotient comparisons; exact ties go to earlier input order; emits one allocation row per seat.
- Gaps: up to approximately 1,000,000 comparisons plus 10,000 output records; output amplification and latency need measurement. Input-order tie-break is deterministic but must be explicit in public contract. Real election thresholds/district rules are not modelled.
- Oracle: independent rational quotient implementation and published small fixtures; tie, zero-vote, huge-vote and max-seat cases.
- Status: illustrative allocation only; not an election-law determination.

#### 4.24 `largest_remainder_allocation`
- Same 1–100 party and 1–10,000 seat bounds; nonnegative integer votes, unique trimmed names and positive total votes.
- Computes exact integer quota quotient/remainder and distributes remaining seats by descending remainder; ties follow input order.
- Gaps: no thresholds, district rules or alliances; total vote sum and vote×seat products can become very large Python integers, but remain exact and may have CPU/memory cost. Input-order tie-break is material.
- Oracle: independent integer quota implementation; conservation of seats, zero-vote party, exact ties and large integers.
- Status: illustrative mathematical allocation only.

#### 4.25 `voter_turnout`
- Requires nonnegative integer eligible voters, ballots cast and invalid ballots; eligible >0, cast ≤ eligible, invalid ≤ cast.
- Returns turnout and valid-ballot percentage; zero ballots yields null valid-ballot percentage.
- Gaps: supplied counts are not verified; denominator semantics (registered/eligible population) vary; no election data provenance.
- Oracle: integer arithmetic and boundary fixtures.
- Status: descriptive arithmetic only.

### J. Psychology

#### 4.26 `likert_scale_score`
- 1–200 items; integer scale bounds with maximum-minimum ≤20; each item has label, optional integer response and boolean reverse flag. Missing responses are skipped; reverse score is min+max−response.
- Gaps: no instrument version, item polarity provenance, missingness policy, subscale definitions, norming or validation. Summed/mean score is not a validated psychological construct or diagnosis.
- Oracle: exact scoring fixtures; reverse-key, min/max, all-missing, missing-item and scale-bound tests. Instrument-specific expert review required for interpretation.
- Status: mechanical scoring only.

#### 4.27 `cronbach_alpha`
- Accepts 2–10,000 respondent rows and 2–200 items per row; matrix must be rectangular; numeric values are checked by `_number`; sample item and total-score variances use denominator n−1. Zero total-score variance is rejected.
- Computes α = k/(k−1) × (1 − sum(item variances)/total-score variance).
- Gaps: maximum declared matrix is 2,000,000 values, before Python object overhead and intermediate column copies. Naive variance calculations can lose numerical stability for large-offset/small-variance data or overflow for extreme finite inputs. No missing-data policy; nonnumeric/missing values are rejected. Alpha assumptions and interpretation require strong restrictions.
- Methodological evidence: coefficient alpha does not establish unidimensionality or validity; interpretation depends on measurement assumptions. Review the cited methodological literature before presenting alpha as a reliability claim.
- Oracle: independent covariance-matrix formulation and trusted statistics library comparison; fixtures for constant items, zero total variance, negative alpha, perfect item covariance, large offsets, and row/column orientation.
- Status: numerical calculator only; never call it a validated reliability/validity result without measurement-model review.

#### 4.28 `z_score_standardization`
- 2–10,000 finite values; computes mean and population variance/SD, rejects zero SD, returns standardized scores.
- Gaps: naive sum/mean and sum-of-squared-deviations can overflow or lose precision for extreme values or large offsets; no stable online/compensated algorithm; population SD is a chosen convention.
- Oracle: independent high-precision and stable-variance implementation; compare with tolerances and test constant, near-constant, large-offset and extreme-magnitude vectors.
- Status: structured input only; population convention must be explicit.

### K. Sociology & Anthropology

#### 4.29 `categorical_crosstab`
- 1–10,000 records; distinct row/column field names; each normalized category string max 120 characters.
- Counts categories and emits dense cells plus row percentages.
- Gaps: no explicit maximum unique row categories, unique column categories or total cells. Worst-case unique category count can approach record count on both axes, so dense output can approach O(n²) cells despite only 10,000 records. This is the highest-priority output-amplification issue in this file.
- Oracle: independent Counter/crosstab implementation, conservation of total counts, row percentage sums and missing/whitespace normalization.
- Status: structured input only; enforce category and cell-product limits before materializing dense output.

#### 4.30 `shannon_diversity`
- Accepts a dictionary with 1–1,000 category keys; each category key is stripped/validated and counts must be nonnegative integers. Computes proportions, Shannon entropy in nats and effective category count.
- **Confirmed source defect:** normalized category collisions overwrite earlier counts. Example: raw keys `"cat"` and `" cat "` are distinct dictionary keys but both normalize to `"cat"`; assignment to `clean[label]` overwrites one count. The resulting total and proportions no longer represent the supplied data.
- Additional gaps: no explicit total-count ceiling; extremely large integer totals may be costly; floating-point proportion/entropy computation needs precision and zero-count fixtures.
- Oracle: independent entropy implementation and fixtures with zero counts, one category, equal proportions, skewed counts, whitespace collisions and large totals.
- Status: not safe to release until normalized-key collision semantics are fixed and tested.

#### 4.31 `gini_coefficient`
- 2–100,000 nonnegative finite values; sorts all values, computes weighted sum and coefficient, then clamps result to [0,1].
- Gaps: O(n log n) sort and list allocation; no byte-based input cap; weighted integer-index × float multiplication and total summation can overflow for extreme finite values; clamping can hide small numerical excursions and must not mask major formula errors.
- Oracle: independent pairwise-difference definition for small n and high-precision sorted formula for larger cases; fixtures for equal values, one positive value, zeros, scaling invariance and permutation invariance.
- Status: structured input only; population coverage/weighting semantics must be explicit.

## 5. Cross-handler risk ranking

| Priority | Handler(s) | Risk | Required control |
|---|---|---|---|
| P0 correctness | shannon_diversity | normalized category-key overwrite | collision rejection or explicit aggregation; regression test |
| P0 resource | categorical_crosstab | dense row×column output amplification | row/column/cardinality/cell-product cap before allocation |
| P1 parser | propositional_truth_table, propositional_argument_validity | recursive descent/evaluation depth | explicit nesting/token/depth budget and controlled error |
| P1 memory | cronbach_alpha | up to 2M matrix cells plus copied columns | byte cap, concurrency cap, measured memory envelope |
| P1 resource | dhondt_seat_allocation | up to 1M comparisons + 10k rows | measured execution class and output cap |
| P1 numerical | z_score_standardization, cronbach_alpha, gini_coefficient | unstable/overflow-prone naive sums and variance | stable algorithms, high-precision oracle and tolerance contract |
| P2 semantic | financial_ratios, cash_conversion_cycle, DCF, unit_economics, inventory_turnover | period/currency/accounting assumptions | typed units, periods and explicit model metadata |
| P2 domain | engineering/health/law/psychology tools | calculator outputs can be mistaken for professional conclusions | release labels, claim restrictions and qualified review |
| P2 normalization | all handlers using _text for keys | stripped-label collisions | collision policy per domain |

## 6. Cross-cutting architecture conclusions

1. The 31 handlers are registered as simple callable functions through `CapabilitySpec`; the registry carries required field names but not typed nested schemas, output schemas, units, risk class or resource budget.
2. Collection limits are handler-specific and do not form an aggregate request-body or concurrency budget.
3. Output size is not bounded independently of input count in several handlers; dense crosstab is the clearest example.
4. Domain disclaimer strings are valuable but do not enforce UI behavior or prevent an LLM from overstating results. Claim verification/release policy must consume machine-readable capability risk and scope metadata.
5. Exact integer arithmetic is correctly used in D'Hondt and Hamilton allocation; do not convert vote counts to float.
6. W3C WCAG contrast formulas are represented in the colour helper, but passing two colours does not establish whole-interface accessibility.
7. Cronbach alpha requires careful interpretation; methodological sources caution that alpha alone does not establish unidimensionality or validity. It must not become a learner mastery or assessment-quality proxy.
8. Topic independence remains intact: shared tools accept structured user data and do not embed a fixed curriculum or chapter catalogue.

## 7. Verification plan before any implementation

- Create a registration-to-handler manifest for all 31 entries and assert uniqueness, exact required fields and callable binding.
- Define typed schemas for every input and output, including nested list/map bounds, unknown-field policy, units, periods, category normalization and output size.
- Add a regression test for the Shannon normalized-key collision; first agree whether duplicate normalized labels are rejected or aggregated.
- Add crosstab limits based on maximum rows, columns and total cells, with a deterministic rejection before dense allocation.
- Specify a formal grammar, precedence and maximum nesting depth for propositional logic; verify controlled failure on deeply nested expressions.
- Benchmark Cronbach alpha at realistic and maximum supported shapes in the target runtime, including peak RSS under concurrency.
- Use independent formula oracles and property tests for all deterministic numerical handlers; do not rely only on successful execution or self-comparison.
- Require domain review for engineering, health/sports, legal and psychometric interpretation.
- Produce a capability evidence receipt: source SHA, schema version, dependency/runtime version, fixture digest, oracle identity/version, tolerances, measured CPU/RSS/latency, and release disposition.

No tests or benchmarks were run in this batch. No code, test, dependency, database, migration, CI, merge or deployment changes were made.

## 8. Next batch

**Batch 243 — 58-Capability Declaration-to-Handler-to-Router/Validator Reconciliation.**

- Reconcile the 31 shared registrations with the complete 58 subject-specific capability register.
- Identify exact handler binding for each declared capability, including aliases, inherited `domain_query`/`knowledge_search`, shared tools and unimplemented declarations.
- Compare declarations against router choices, planner acceptance, output validator allowlist and direct/integrated test inventory.
- Resolve counts without double-counting aliases or inherited shared retrieval capabilities.
- Produce a single source-of-truth coverage table and identify unreachable, unvalidated, duplicate or ambiguous capability paths.
- Documentation-only; no implementation, test, dependency, database, migration, CI, merge or deployment changes.

## 9. References

- W3C, Web Content Accessibility Guidelines (WCAG) 2.2, Success Criterion 1.4.3 and relative luminance/contrast definition: https://www.w3.org/TR/WCAG22/
- Cho & Kim, “Cronbach’s Coefficient Alpha: Well Known but Poorly Understood” (2015): https://doi.org/10.1177/1094428114555994
- Sijtsma, “On the Use, the Misuse, and the Very Limited Usefulness of Cronbach’s Alpha” (2009): https://doi.org/10.1007/s11336-008-9101-0
- UVA Library, “Using and Interpreting Cronbach’s Alpha”: https://library.virginia.edu/data/articles/using-and-interpreting-cronbachs-alpha

