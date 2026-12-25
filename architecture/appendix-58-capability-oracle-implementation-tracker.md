# Supplemental Appendix — 58-Capability Independent Oracle Implementation Tracker

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Document ID:** MINDLOOM-58-ORACLE-TRACKER  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — strategy tracker; no independent oracle implementation completed  
**Scope:** one row per registered domain/shared capability; records current test evidence, required independent oracle, priority and unresolved proof obligations.  
**Repository:** boni321th-cyber/MindLoom-user  
**Branch:** docs/mindloom-architecture-plan  
**Change type:** Documentation only. No tests, oracle code, dependencies, database, merge or deployment changed.

---

## 0. Status semantics

- **SMOKE_ONLY:** tests primarily assert successful execution or a generic output state.
- **PARTIAL_REFERENCE_FIXTURES:** one or more hand-authored expected values exist, but no complete independent oracle suite.
- **STRUCTURAL_TESTS:** tests check shape/guardrails but do not establish semantic correctness.
- **NOT_BUILT:** no dedicated independent oracle implementation or corpus was found in the inspected repository tests.

**Important:** all 58 capabilities remain NOT_INDEPENDENTLY_VERIFIED for production release. A hard-coded expected value is useful evidence, but does not by itself establish complete independent oracle coverage across the input domain.

Priority:
- **P0:** resource amplification, unsafe dependency path, output-schema instability or severe validation bypass.
- **P1:** numerical correctness/independent oracle missing.
- **P2:** corpus, interpretation, or lower-risk structural evidence.

---

## 1. Direct Subject Engine capabilities — 27 rows

| # | Capability ID | Existing test evidence | Oracle implementation required | Priority / blocker |
|---:|---|---|---|---|
| 1 | astronomy:kepler_orbital_period | SMOKE_ONLY | High-precision independent two-body formula; curated AU/solar-mass reference periods; extreme-magnitude and unit conversion fixtures | P1 — no magnitude bounds or known-vector tests |
| 2 | bangla:text_profile | SMOKE_ONLY | Human-adjudicated Bangla corpus with word/sentence/character spans; punctuation, combining marks, ZWJ/ZWNJ, code-switching and normalization cases | P2 — script-block tokenizer is not linguistic segmentation |
| 3 | biology:dna_sequence_analysis | SMOKE_ONLY | Independent sequence invariants and curated sequences; base-count conservation, complement/reverse-complement involution, GC%, ambiguous bases and U→T | P0 — 2M-base input produces several full-size output strings |
| 4 | chemistry:molecule_analysis | SMOKE_ONLY | Curated SMILES with PubChem/authoritative formula, atom/bond count and molar mass; salts, aromaticity, stereochemistry, invalid structures | P0 — native parser complexity not bounded by string length; RDKit target readiness unknown |
| 5 | chemistry:reaction_balance | SMOKE_ONLY | Independent atom-count conservation and integer nullspace checker; parity tests for ChemPy and SymPy paths; multiple-solution and large-coefficient fixtures | P0 — ChemPy path bypasses fallback formula limits; output shape changes by solver |
| 6 | chemistry:chemical_equilibrium | SMOKE_ONLY | Mechanism/version-pinned reference equilibrium states from curated thermochemical data; independent reference compositions and conservation checks | P0 — composition unbounded; native solver time/resource limits absent |
| 7 | computer_science:python_static_analysis | STRUCTURAL_TESTS | Hand-labelled Python AST corpus; compare aligned rules with Ruff/Bandit/Semgrep; false-positive/negative adjudication; nested/deep/large AST adversarial cases | P0 — findings unbounded to AST node count; depth measured but not enforced |
| 8 | economics:market_equilibrium | SMOKE_ONLY | Independent exact algebra/Decimal vectors for slopes/intercepts, zero supply slope, boundary and negative equilibrium | P1 — no expected-value suite or magnitude bounds |
| 9 | economics:price_elasticity | SMOKE_ONLY | Independent midpoint elasticity fixtures; price/quantity increase/decrease symmetry, unit elasticity and near-equal price boundaries | P1 — no expected-value suite or magnitude bounds |
| 10 | electronics:ohms_law | SMOKE_ONLY | Independent exact Ohm's-law vectors for each missing-variable permutation, signs, zero current and extreme magnitudes | P1 — exact-two input semantics not typed in schema |
| 11 | english:text_profile | SMOKE_ONLY | Human-annotated English token/sentence/entity corpus; punctuation, abbreviations, contractions, Unicode, empty and long text | P0 — request-supplied spaCy model name, no allowlist/cache, repeated model load |
| 12 | geography:great_circle_distance | SMOKE_ONLY | Trusted geodesic reference vectors; compare spherical result against independently computed spherical model and separately quantify WGS84 ellipsoid difference | P1 — current tests do not assert expected distance/bearing |
| 13 | geography:spherical_polygon_area | SMOKE_ONLY | Independent spherical polygon reference vectors: orientation, antimeridian, poles, degenerate rings, self-intersections and vertex limits | P1 — topology/pole/hole semantics not defined |
| 14 | ict:base_conversion | SMOKE_ONLY | Independent repeated-division/base-expansion implementation; round-trip and boundary vectors for bases 2/8/10/16 | P1 — 4,096-character values can amplify output; no byte cap |
| 15 | ict:truth_table | SMOKE_ONLY | Independent Boolean evaluator for all seven operators and truth assignments | P1 — no dedicated truth-table fixture suite |
| 16 | ict:boolean_expression_truth_table | SMOKE_ONLY | Independent parser/evaluator or SAT truth vectors; operator precedence, nested parentheses, 1–8 variables and invalid-token corpus | P1 — no explicit AST depth policy |
| 17 | mathematics:linear_equation | PARTIAL_REFERENCE_FIXTURES | Independent Fraction/rational polynomial oracle for degrees 1–4; exact root sets, multiplicity, no/identity roots, substitution and adversarial AST | P1 — existing tests are useful but SymPy solve/substitution share one CAS |
| 18 | music:midi_pitch_frequency | SMOKE_ONLY | Decimal equal-temperament formula and authoritative MIDI note/frequency reference vectors; tuning boundaries | P1 — positive tuning has no upper bound; output finiteness unchecked |
| 19 | physics:projectile_motion | SMOKE_ONLY | Independent high-precision kinematic vectors for angle/speed/height/gravity boundaries; dimensional checks and no-air-resistance assumptions | P1 — no dedicated expected outputs or magnitude bounds |
| 20 | physics:linear_kinematics | SMOKE_ONLY | Fraction/Decimal exact oracle; formula invariants, t=0, signed acceleration, cancellation, precision and magnitude boundaries | P1 — incomplete current output validation; see canonical contract baseline |
| 21 | physics:work_and_energy | SMOKE_ONLY | Independent formula vectors for positive/negative work, angle 0/90/180, kinetic energy and dimensional invariants | P1 — no dedicated expected outputs or magnitude bounds |
| 22 | statistics:descriptive_statistics | SMOKE_ONLY | Independent Decimal/reference implementation with declared quartile convention; mean/median/modes/range/IQR/population+sample variance | P1 — output may include 100K modes; no dedicated expected values |
| 23 | statistics:frequency_table | SMOKE_ONLY | Independent Counter/reference vectors including float grouping semantics, negative zero, high cardinality and relative-frequency sums | P0 — output can contain 100K rows |
| 24 | statistics:pearson_correlation | SMOKE_ONLY | Independent Decimal or R/SciPy reference vectors; constant variables, perfect/negative/zero correlation, high-offset low-variance conditioning | P1 — no dedicated expected vectors |
| 25 | statistics:probability_distribution | PARTIAL_REFERENCE_FIXTURES | Independent R/Boost/published reference table for every supported distribution × supported operation; tails, endpoints, discrete/continuous domains and parameter boundaries | P1 — existing fixtures cover only a subset; large integer parameters unbounded |
| 26 | statistics:hypothesis_test | STRUCTURAL_TESTS | Independent R/reference examples for statistic, df, p-value and CI for all 12 tests; alternative hypotheses, assumptions and edge cases | P0 — up to 10M group observations; bool coercion inconsistency; no independent p-value vectors |
| 27 | statistics:one_sample_t_test | PARTIAL_REFERENCE_FIXTURES | Independent t-distribution reference vectors for statistic, p-value, CI and Cohen's d; compare against generic hypothesis_test implementation | P1 — overlaps hypothesis_test(one_sample_t) |

---

## 2. Shared helper capabilities — 31 rows

| # | Capability ID | Existing test evidence | Oracle implementation required | Priority / blocker |
|---:|---|---|---|---|
| 28 | accounting_finance:financial_ratios | PARTIAL_REFERENCE_FIXTURES | Independent Decimal/spreadsheet ratios; negative profit, zero denominator, scale and accounting-period fixtures | P1 — no currency/period scope fields |
| 29 | accounting_finance:straight_line_depreciation | PARTIAL_REFERENCE_FIXTURES | Independent Decimal formula; zero depreciable base, fractional life and salvage boundaries | P1 — no partial-year/tax convention |
| 30 | accounting_finance:cash_conversion_cycle | PARTIAL_REFERENCE_FIXTURES | Independent DSO/DIO/DPO/CCC spreadsheet vectors; 360/365-day conventions and negative cycle | P1 — period alignment is assumed |
| 31 | arts_design:color_contrast | PARTIAL_REFERENCE_FIXTURES | Independent WCAG luminance/contrast implementation and W3C normative vectors | P1 — current implementation covers opaque RGB text contrast only |
| 32 | arts_design:hsl_color_harmony | PARTIAL_REFERENCE_FIXTURES | Independent RGB↔HSL reference vectors and hue-rotation fixtures | P2 — mathematical transform is not perceptual/accessibility proof |
| 33 | arts_design:palette_contrast_audit | PARTIAL_REFERENCE_FIXTURES | Independent WCAG oracle for all palette entries; mixed-validity and max-size cases | P1 — relies on color_contrast; purpose/text size not supplied |
| 34 | business_management:break_even_analysis | PARTIAL_REFERENCE_FIXTURES | Independent Decimal spreadsheet vectors; zero fixed cost, fractional units, ceiling, overflow and price=variable boundary | P1 — single-product assumptions |
| 35 | business_management:unit_economics | PARTIAL_REFERENCE_FIXTURES | Independent Decimal CAC/LTV/payback; churn=0/1, zero CAC, negative contribution and rounding | P1 — simplified LTV assumptions; not valuation |
| 36 | business_management:discounted_cash_flow | PARTIAL_REFERENCE_FIXTURES | Independent Decimal DCF; zero/negative flows, zero/high discount, end-period timing and long horizon | P1 — period/currency/terminal value omitted |
| 37 | business_management:inventory_turnover | PARTIAL_REFERENCE_FIXTURES | Independent accounting spreadsheet; zero average inventory, zero COGS and 360/365-day period | P1 — no period/currency alignment |
| 38 | engineering:axial_member_analysis | PARTIAL_REFERENCE_FIXTURES | Independent dimensional mechanics formula and unit-conversion vectors; tension/compression, zero stress and safety factor | P1 — no buckling/fatigue/design-code scope |
| 39 | engineering:simply_supported_beam_center_load | PARTIAL_REFERENCE_FIXTURES | Independent Euler-Bernoulli closed-form oracle; reactions, moment, deflection and unit conversion | P1 — one loading/support case only |
| 40 | engineering:thermal_expansion | PARTIAL_REFERENCE_FIXTURES | Independent Decimal dimensional formula; heating/cooling, zero length/coefficient and nonphysical final length | P1 — constant-coefficient 1D assumption |
| 41 | health_sports_science:session_training_load | PARTIAL_REFERENCE_FIXTURES | Independent hand-calculated duration×RPE vectors and boundary corpus | P2 — descriptive only; no individual calibration |
| 42 | health_sports_science:weekly_training_load_summary | PARTIAL_REFERENCE_FIXTURES | Independent seven-value population SD/monotony/strain calculation; zero and constant loads | P2 — seven-day assumption and interpretation limits |
| 43 | history:chronology_audit | PARTIAL_REFERENCE_FIXTURES | Deterministic date corpus with leap dates, duplicate dates, source completeness and stable tie order | P2 — does not verify historical truth/source reliability |
| 44 | history:timeline_interval_analysis | PARTIAL_REFERENCE_FIXTURES | Independent calendar arithmetic vectors for leap years, month/year boundaries and inclusive/exclusive days | P2 — date arithmetic only |
| 45 | law:legal_citation_completeness | PARTIAL_REFERENCE_FIXTURES | Jurisdiction-specific labelled citation corpus; structural completeness only, not legal validity | P2 — year range and field rules require jurisdiction review |
| 46 | law:irac_structure_check | PARTIAL_REFERENCE_FIXTURES | Labelled IRAC structural corpus and independent whitespace word counts | P2 — not legal reasoning/validity |
| 47 | philosophy_ethics:argument_structure | PARTIAL_REFERENCE_FIXTURES | Labelled structural corpus for premise/conclusion/inferential-link presence | P2 — not validity or soundness |
| 48 | philosophy_ethics:propositional_truth_table | PARTIAL_REFERENCE_FIXTURES | Independent Boolean evaluator/SAT truth vectors for all operators and precedence | P1 — recursive parser lacks explicit depth cap |
| 49 | philosophy_ethics:propositional_argument_validity | PARTIAL_REFERENCE_FIXTURES | Independent truth-table enumerator or SAT solver; compare all counterexamples and validity states | P1 — formal propositional logic only |
| 50 | political_science:dhondt_seat_allocation | PARTIAL_REFERENCE_FIXTURES | Separate exact-integer implementation plus published allocation fixtures and tie cases | P1 — input-order tie policy and up to10K output rows |
| 51 | political_science:largest_remainder_allocation | PARTIAL_REFERENCE_FIXTURES | Separate Hamilton exact-integer implementation plus published quota/tie fixtures | P1 — input-order tie policy; no vote magnitude cap |
| 52 | political_science:voter_turnout | PARTIAL_REFERENCE_FIXTURES | Independent integer arithmetic fixtures for zero cast, invalid ballots and huge counts | P1 — integer magnitude unbounded |
| 53 | psychology:likert_scale_score | PARTIAL_REFERENCE_FIXTURES | Independent score-key fixtures for reverse scoring, missing values and custom scale bounds | P2 — no instrument validation/norming |
| 54 | psychology:cronbach_alpha | PARTIAL_REFERENCE_FIXTURES | Independent sample-variance/alpha implementation; small matrices, negative alpha, zero variance and maximum dimensions | P1 — up to2M cells; no scale/missing-data policy |
| 55 | psychology:z_score_standardization | PARTIAL_REFERENCE_FIXTURES | Independent population z-score vectors; constant, high-offset, near-constant and overflow cases | P1 — numeric conditioning/magnitude bounds |
| 56 | sociology_anthropology:categorical_crosstab | PARTIAL_REFERENCE_FIXTURES | Independent sparse contingency counts and row percentages; category normalization collision cases | P0 — dense R×C allocation can amplify to 100M cells |
| 57 | sociology_anthropology:shannon_diversity | PARTIAL_REFERENCE_FIXTURES | Independent entropy/effective-category calculation; zero-count and normalized-label collision cases | P1 — normalized label collision can overwrite counts |
| 58 | sociology_anthropology:gini_coefficient | PARTIAL_REFERENCE_FIXTURES | Independent exact/rational Gini vectors; equal, one-dominant, zero-heavy and scale-invariant distributions | P1 — O(n log n), up to100K values, unbounded magnitudes |

---

## 3. Oracle implementation standard

Each oracle must be:
1. independent of the production handler implementation;
2. independent of the same library call used by the handler, unless the oracle is a separately validated reference dataset;
3. versioned and immutable;
4. deterministic and reproducible;
5. tied to exact capability version, schema version, handler digest and rule version;
6. tested on normal, boundary, adversarial and invalid inputs;
7. explicit about numerical tolerance, units, rounding and missing-value semantics;
8. capable of returning a structured comparison record.

A reference record should include:
- oracle_id/version;
- capability_id/version;
- case_id;
- input digest;
- expected output;
- tolerance policy;
- source/reference citation or derivation;
- reviewer/adjudication status;
- execution result and timestamp.

Do not label a test oracle-independent if it calls the same production handler or the same dependency path to calculate its expected result.

---

## 4. Suggested fixture families

These are planning targets, not completed evidence or approved final counts.

- Scalar deterministic formulas: normal, zero, sign, boundary, precision, overflow/underflow and dimensional-invariant cases.
- Statistical functions: independently calculated expected statistics, degrees of freedom, p-values and confidence intervals; each supported family/operation requires coverage.
- Text profiles: separate human-adjudicated Bangla and English corpora with exact spans and disagreement adjudication.
- Chemistry: curated molecules, balanced/unbalanced reactions and mechanism-pinned thermodynamic states.
- Geography: antimeridian, poles, coincident/antipodal points, polygon orientation and self-intersection cases.
- Static analysis: hand-labelled AST corpus plus comparisons only for rules whose semantics align with external analyzers.
- Logic: all operators, precedence, nested expressions, tautologies, contradictions, contingencies and counterexamples.
- Election algorithms: published/reference distributions, tie-breaks, zero votes and boundary seat counts.
- Engineering: dimensional analysis, sign conventions, geometry/load boundaries and independent closed-form mechanics vectors.
- Structural domains: labelled completeness/structure examples with explicit non-claims about truth or legal validity.

---

## 5. Release gate

A capability remains NOT_INDEPENDENTLY_VERIFIED until:
- its oracle exists and has a version;
- all required cases are adjudicated;
- expected outputs are checked independently;
- test runner executes the oracle suite on the exact handler/schema version;
- failures are blocking and traceable;
- output schema and numerical tolerance are approved;
- resource benchmark is separately completed.

The P0 items must be bounded or isolated before public execution:
1. categorical_crosstab dense output amplification;
2. hypothesis_test aggregate 10M observation possibility;
3. biology 2M-base multi-string output amplification;
4. chemistry ChemPy parser-bound bypass and solver-dependent output shape;
5. Cantera unbounded composition/native execution;
6. Python static-analysis unbounded findings and unenforced depth;
7. English request-supplied spaCy model loading without allowlist/cache;
8. frequency_table up to100K output rows.

No capability is marked production-ready by this tracker. It is a plan for independent evidence implementation, not evidence that those oracles already exist.
