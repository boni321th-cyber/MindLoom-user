# D-01 Capability-Specific Oracle Evidence Plan and Cross-Oracle Coverage Matrix — Batch 404

**Document ID:** MINDLOOM-ARCH-409  
**Research batch:** 404  
**Status:** IN_RESEARCH / DRAFT — oracle plan; no oracle implementations, fixtures or tests created  
**Application source baseline:** main 9fc8cbb210a758fcd88481487e007f64ad81f6ac (revalidate before execution)  
**Parent:** Documents 390, 397, 402, 403, 405 and 408  
**Decision:** D-01 remains PENDING owner approval

---

## 1. Executive result

This batch maps every one of the 58 custom subject identities and three global tools to a concrete independent-oracle strategy. It distinguishes:
- existing handler/test references from future independent correctness evidence;
- A0 structural checks from A1 computational correctness;
- A2 authoritative-source evidence from A3 qualified review;
- a viable oracle strategy from a completed oracle receipt.

**No capability receives A1/A2/A3 approval from this document.** The matrix is a plan, not a test result. Every oracle implementation, fixture, reference version, tolerance and reviewer must be produced and reviewed separately.

The 50 inherited retrieval identities are not part of the 61 executable/custom oracle rows. Their evidence plan remains source provenance, document/passage hashes, authority, freshness, access scope and claim-level alignment; retrieval overlap is not an oracle.

## 2. Oracle work-package model

| Work package | Output | Acceptance |
|---|---|---|
| OWP-0 Semantic freeze | canonical formula/grammar/units/edge semantics | owner/domain reviewer signs the definition before fixtures |
| OWP-1 Independent reference | separately authored algorithm or authoritative source | independence profile and shared dependency disclosure |
| OWP-2 Golden vectors | hand-calculated and independently sourced cases | provenance and expected values reviewed without using handler output |
| OWP-3 Differential/property tests | comparison, invariants and metamorphic properties | deterministic seeds, exact tolerances and edge coverage |
| OWP-4 Resource/security evidence | worst-case input/output and isolation results | measured budgets and no forbidden side effects |
| OWP-5 Review receipt | reviewer decision and limitations | reviewer independent from handler author and fixture producer |
| OWP-6 Gate receipt | immutable G5 evidence linked to contract/runtime snapshot | PASS only for exact pinned versions |

Each capability row below identifies the target OWP evidence, not evidence already completed.

## 3. Existing test evidence versus oracle evidence

The existing source inventory documents test references for the 58 custom capabilities, including 55 direct matrix cases and shared-handler test coverage. Those references establish that test code exists; they do not establish independent correctness.

Before a test can count as an oracle receipt, inspect whether:
- expected values were manually/independently derived;
- the test uses the same helper, library or formula as the handler;
- edge cases and invalid inputs are represented;
- conventions and tolerances are explicit;
- the test actually executes through the intended integrated route;
- the test's environment and dependency versions are pinned.

Do not convert "test exists", "handler returns ok", "validator accepted output" or "test passed" into A1 without this audit.

## 4. Direct custom capabilities — 27 oracle plans

| Identity | Required independent oracle | Golden/property coverage | Target assurance and special boundary |
|---|---|---|---|
| DIRECT-astronomy-kepler_orbital_period | independent Kepler-law implementation using pinned gravitational/astronomical constants; cross-check a separately maintained ephemeris/reference where scope requires | circular-orbit known cases, unit scaling, positive/zero/negative mass/radius, dimensional consistency | A1; disclose two-body/circular assumptions and units; A2 for observational claims |
| DIRECT-bangla-text_profile | independently implemented lexical counter matching a frozen tokenization/Unicode specification | Bengali combining marks, ZWJ, punctuation, whitespace, digits, mixed script, empty/long text | A0 for deterministic counts; A2 corpus review only for corpus-derived claims; no proficiency/meaning score |
| DIRECT-biology-dna_sequence_analysis | independent sequence parser/count/complement implementation; curated IUPAC alphabet reference | each IUPAC symbol, case, invalid symbols, empty sequence, reverse complement, GC denominator convention, max length | A1 for sequence arithmetic; A2/A3 before biological interpretation; no diagnosis |
| DIRECT-chemistry-molecule_analysis | independent formula/atom-count parser and pinned atomic-weight calculation; separate chemistry reference for stereochemistry/canonicalization | invalid SMILES, isotopes, charge, aromaticity, stereochemistry, atom/bond count, element mass conventions, parser complexity | A1 for bounded descriptors; A2 for chemical identity/convention; RDKit output alone is not its own oracle |
| DIRECT-chemistry-reaction_balance | independently built exact stoichiometric matrix/nullspace solver plus hand conservation checks | atom and charge conservation, underdetermined systems, zero/negative coefficients, polyatomic groups, malformed formula | A1; compare coefficients and verify conservation independently; solver bounds required |
| DIRECT-chemistry-chemical_equilibrium | authoritative thermodynamic/mechanism datasets + independently validated solver + qualified chemical-engineering review | mechanism species, reaction set, thermodynamic ranges, pressure/temperature/composition, convergence, conservation and failure cases | A2/A3; remains BLOCKED until mechanism/species/range/resource policy is approved |
| DIRECT-economics-market_equilibrium | independent exact algebraic solver for supported linear model; hand-derived equilibrium | unique/no-solution/multiple-solution, negative quantity/price, slope zero, sign and unit conventions | A1; no claim that simplified model describes a real market |
| DIRECT-economics-price_elasticity | independent midpoint/arc-elasticity formula implementation | increase/decrease symmetry, zero midpoint, zero quantity/price, sign and percent convention | A1; interpretation is context-dependent and not financial advice |
| DIRECT-electronics-ohms_law | independent dimensional equation solver using strict quantities | solve each unknown, exactly two known values, all/one/no values, zero resistance/current, sign and unit consistency | A1; typed two-of-three field rule; educational, not electrical safety certification |
| DIRECT-english-text_profile | independent lexical counter with frozen Unicode/tokenization contract; separate spaCy comparison only if model path is exposed | contractions, punctuation, apostrophes, Unicode, empty/long text, optional NLP package absent/present | A0 for lexical counts; A2 human-labelled corpus only for language-quality claims; not proficiency scoring |
| DIRECT-geography-great_circle_distance | independently implemented haversine/central-angle reference and pinned spherical radius; GeographicLib used only to quantify sphere-vs-ellipsoid difference | identical points, antipodes, poles, antimeridian, small distances, bearing wrap, invalid coordinates | A1; output is spherical approximation, not ellipsoidal geodesic |
| DIRECT-geography-spherical_polygon_area | independent spherical polygon algorithm/reference with explicit signed-area convention | antimeridian crossing, poles, orientation reversal, repeated/duplicate vertices, degenerate/self-intersecting polygons | A1; disclose coordinate order and spherical approximation |
| DIRECT-ict-base_conversion | independent arbitrary-precision integer/string reference; hand-derived vectors | bases 2–36 (or actual supported range), invalid digits, negative values, zero, leading zeros, very large inputs, round-trip | A1; strict digit/sign/canonical output policy |
| DIRECT-ict-truth_table | independent exhaustive boolean enumerator | every supported operator/arity, variable order, 0/1 variable boundary, row cap and deterministic ordering | A1; exact finite comparison |
| DIRECT-ict-boolean_expression_truth_table | independent grammar/parser plus separately implemented evaluator | precedence, associativity, parentheses, malformed tokens, nested depth, variable/row explosion, truth-table ordering | A1; grammar subset only; parser resource limits |
| DIRECT-mathematics-linear_equation | exact rational polynomial/linear solver independent from production SymPy path; root substitution and completeness check | unique/no/infinite roots, fractions, zero coefficients, repeated roots if supported, domain restrictions, huge coefficients | A1; substitution alone does not prove completeness for arbitrary polynomial degrees |
| DIRECT-music-midi_pitch_frequency | independent MIDI equal-temperament formula with pinned A4 tuning reference | A4, octave shifts, fractional/negative notes if supported, extreme note bounds, round-trip cents | A1; disclose A440 tuning convention |
| DIRECT-physics-projectile_motion | independent kinematic derivation using exact/rational fixtures then floating-point comparison | zero launch speed, vertical/horizontal launch, negative angle, zero/negative gravity, landing-height assumptions, unit consistency | A1; ideal no-drag model only |
| DIRECT-physics-linear_kinematics | independent equations with Fraction/Decimal fixtures and dimensional checks | solve every supported unknown, zero time, negative acceleration, sign convention, underdetermined inputs, overflow | A1; constant acceleration and reference frame must be explicit |
| DIRECT-physics-work_and_energy | independent dot-product/work-energy calculation | zero force/displacement, angle boundaries, negative work, unit conversion, kinetic-energy mass/speed edges | A1; state force/displacement angle and sign conventions |
| DIRECT-statistics-descriptive_statistics | independent pure reference plus R/hand-calculated fixtures where applicable | quartile interpolation, sample/population variance, mode ties, empty/singleton, constant, outliers, extreme finite values | A1; freeze interpolation and sample/population semantics |
| DIRECT-statistics-frequency_table | independent counter/sorter and exact bin-edge reference | duplicate values, category ordering, float equality, empty data, boundary inclusion, high cardinality and output caps | A1; avoid arbitrary bin semantics |
| DIRECT-statistics-pearson_correlation | independent centered-sum formula and R reference | perfect ±1, constant vectors, unequal length, near-constant, extreme scale, missing/nonfinite values | A1; correlation is not causation |
| DIRECT-statistics-probability_distribution | pinned SciPy plus independent R/hand reference per family/operation; do not treat a single family smoke test as coverage | all 16 families × every allowed operation/parameter combination, support/quantile boundaries, invalid parameters, tails, extreme values | A1/A2; BLOCKED pending complete family-specific schema, assumption and output audit |
| DIRECT-statistics-hypothesis_test | R/independent formula references plus exact small-sample fixtures; domain-statistical review | all 12 families, alternative hypotheses, paired/independent assumptions, ties, small samples, exact/asymptotic methods, multiplicity/effect sizes | A1/A2; BLOCKED pending assumption and family-specific contract review |
| DIRECT-statistics-one_sample_t_test | independent t-statistic/CI/effect-size formulas and R reference | n=2, constant data, alternative tails, confidence levels, extreme values, NaN/inf rejection, sample assumptions | A1; pin SciPy/R versions and disclose sampling assumptions |
| DIRECT-computer_science-python_static_analysis | independently reviewed AST structural properties and adversarial corpus; security review is separate from syntax analysis | deeply nested AST, byte vs character size, aliases, dynamic calls, parser timeout/memory, false-positive/negative cases | A0 for bounded static observations; A2 only for scoped security review; BLOCKED for security certification or code execution |

## 5. Shared custom capabilities — 31 oracle plans

| Identity | Required independent oracle | Golden/property coverage | Target assurance and special boundary |
|---|---|---|---|
| SHARED-accounting_finance-financial_ratios | independently derived ratio formulas with accounting-standard definitions | zero denominator, negative/equity edge, aligned periods, units/currency, missing accounts | A2; definitions and accounting basis required; educational only |
| SHARED-accounting_finance-straight_line_depreciation | hand-calculated depreciation schedule and independent formula | cost/salvage equality, salvage greater than cost, zero/negative life, partial-year convention | A2; no tax/accounting advice |
| SHARED-accounting_finance-cash_conversion_cycle | independent day-count and component formula | inventory/receivable/payable periods, negative components, period alignment, zero denominator | A2; day-count and sign convention |
| SHARED-arts_design-color_contrast | independent WCAG contrast-ratio implementation/reference | black/white, threshold boundaries, alpha/compositing, invalid hex, color-space conversion | A1; specify WCAG version and threshold; visual accessibility review remains separate |
| SHARED-arts_design-hsl_color_harmony | independent RGB↔HSL conversion and hue-wheel reference | hue wrap, achromatic colors, rounding, saturation/lightness boundaries | A0/A1; algorithmic palette relationship is not aesthetic quality |
| SHARED-arts_design-palette_contrast_audit | independent pairwise contrast implementation | palette cardinality, alpha, duplicate colors, threshold boundaries, worst-pair selection | A1; output pair count must be bounded |
| SHARED-business_management-break_even_analysis | independent contribution-margin algebra | zero/negative margin, fixed cost zero, fractional units, currency/period mismatch | A1; state assumptions; no financial advice |
| SHARED-business_management-unit_economics | independently derived contribution/LTV/CAC calculations | cohort window, churn, refunds, gross margin, denominator zero, currency/period alignment | A2; definitions and cohort assumptions required |
| SHARED-business_management-discounted_cash_flow | independent NPV/discount-factor calculation with hand fixtures | rate zero, negative rates, irregular periods if supported, terminal value, cash-flow sign/timing | A2; finance assumptions and currency/time alignment |
| SHARED-business_management-inventory_turnover | independent COGS/average-inventory formula | zero/negative inventory, beginning/ending balance, period alignment, unit mismatch | A2; accounting definition required |
| SHARED-engineering-axial_member_analysis | independent mechanics formula derivation with dimensional analysis | tension/compression, zero area, material properties, units, yield assumptions | A2; qualified engineering review before safety-critical use |
| SHARED-engineering-simply_supported_beam_center_load | independent beam-theory solution/reference | reaction forces, max moment/deflection, span/load boundaries, unit conversion, model assumptions | A2; ideal beam assumptions and qualified review; no design certification |
| SHARED-engineering-thermal_expansion | independent linear expansion formula and authoritative material coefficient table | coefficient units, temperature delta, contraction, material/range boundaries | A2; material-specific coefficient source required |
| SHARED-health_sports_science-session_training_load | independent arithmetic/aggregation reference | duration/intensity units, zero duration, missing values, scale bounds | A3 for individualized interpretation; descriptive units only |
| SHARED-health_sports_science-weekly_training_load_summary | independent weekly aggregation and safety review | missing days, rest days, monotony/strain formulas, abrupt load changes, invalid/zero totals | A3; remains BLOCKED pending safety review; no injury prediction/prescription |
| SHARED-history-chronology_audit | strict date/order reference plus authoritative historical sources for event claims | invalid dates, timezone/calendar conventions, overlapping intervals, source conflict | A0 for chronology structure; A2 for event truth; sorting does not verify history |
| SHARED-history-timeline_interval_analysis | independent calendar interval arithmetic | leap days, month/year boundaries, negative interval, timezone/date-only distinction | A1 for arithmetic; A2 for historical interpretation |
| SHARED-law-legal_citation_completeness | jurisdiction-specific citation standard corpus plus qualified legal reviewer | citation formats, missing elements, jurisdiction, source currency, invalid/withdrawn authority | A3; structure cannot establish legal validity/advice |
| SHARED-law-irac_structure_check | versioned rubric fixtures and independent legal educator/reviewer | issue/rule/application/conclusion boundaries, missing sections, contradictory application | A2/A3; structure is not legal correctness |
| SHARED-philosophy_ethics-argument_structure | independently reviewed structural rubric and annotated examples | premise/conclusion identification, implicit premise, counterargument, ambiguity | A0/A2; structure is not soundness or truth |
| SHARED-philosophy_ethics-propositional_truth_table | independent exhaustive truth-table evaluator | operator precedence, variable ordering, arity, maximum variables, malformed expressions | A1; exact finite oracle |
| SHARED-philosophy_ethics-propositional_argument_validity | independent counterexample search over all truth assignments | valid/invalid forms, counterexample extraction, tautology edge, variable cap | A1; logical validity does not prove premises true |
| SHARED-political_science-dhondt_seat_allocation | independent exact integer quotient allocator | tie-break order, zero votes, seats zero, party ordering, total seats conservation | A2; algorithm A1 but official-data use requires A2 |
| SHARED-political_science-largest_remainder_allocation | independent quota/floor/remainder implementation | tie breaks, exact ties, zero total, negative votes, seat conservation | A2; quota and tie policy frozen |
| SHARED-political_science-voter_turnout | independent percentage calculation plus official election data | eligible-voter denominator, invalid ballots, turnout >100%, missing official counts | A2; arithmetic does not verify input data |
| SHARED-psychology-likert_scale_score | independent scoring rubric and reverse-key fixtures | reverse-coded items, missing responses, scale endpoints, subscale aggregation | A2/A3; no diagnosis or clinical interpretation |
| SHARED-psychology-cronbach_alpha | independent covariance/correlation implementation and R reference | item count, constant item, missing values, negative alpha, standardized/raw alpha | A2/A3; reliability statistic is not validity or diagnosis |
| SHARED-psychology-z_score_standardization | independent mean/SD calculation | sample/population SD, zero variance, single value, extreme magnitudes, missing data | A1; standardization does not imply normality |
| SHARED-sociology_anthropology-categorical_crosstab | independent sparse contingency-table reference | high cardinality, empty categories, ordering, missing labels, cell count and memory caps | A1; sparse output required to prevent matrix amplification |
| SHARED-sociology_anthropology-shannon_diversity | independent entropy formula | log base, zero categories, normalization, sample weights, all-one-category boundary | A2; sampling and population interpretation required |
| SHARED-sociology_anthropology-gini_coefficient | independent sorted-sum/area formula and R reference | all equal, one nonzero, zero total, weights, finite-sample correction, negative values | A2; weighted/unweighted population definition required |

## 6. Global tools — 3 oracle plans

| Identity | Required independent oracle | Golden/property coverage | Current release boundary |
|---|---|---|---|
| GLOBAL-safe_arithmetic | separately implemented bounded expression parser/evaluator using exact Fraction/Decimal where possible; independent hand vectors | operator precedence, unary operators, parentheses, division by zero, exponent/resource bounds, large integers, exact decimal policy | Current I1 same-executor recomputation is not A1; no verified result until independent evaluator and parser-security review |
| GLOBAL-symbolic_math | independent exact substitution and polynomial identity/root-completeness checker; external CAS only as cross-check | roots, multiplicity, extraneous roots, domain constraints, unsolved/underdetermined equations, expression-size bounds | Current verification-string check is insufficient; WITHHOLD/HUMAN_REVIEW until independent validation |
| GLOBAL-graph_engine | independent graph schema/semantic oracle plus secure parser/evaluator boundary | graph type, expression grammar, domain/range, plot bounds, generated point cap, non-finite values, arbitrary code payload | Remains BLOCKED while parse_expr/lambdify eval/exec security issue is unresolved |

## 7. Inherited retrieval evidence plan — 50 identities

The 50 base identities are retrieval operations, not deterministic calculators. Their evidence plan is shared structurally but subject-scoped:
- immutable source_id and document/passage content digest;
- publisher/authority and source type;
- edition/version/publication/effective date;
- retrieval timestamp and exact page/section/passage locator;
- subject scope and permitted use;
- reviewer status, reviewer scope and review date;
- freshness/withdrawal policy;
- claim-to-passage mapping;
- separate semantic entailment/claim-alignment result;
- user-facing RETRIEVAL_ONLY or approved-source display policy.

All 25 subjects × (domain_query, knowledge_search) remain subject-scoped. A shared model class cannot collapse subject-specific authorization, source corpus or evidence policy. Retrieval overlap/coverage scores are not an independent truth oracle.

## 8. Oracle coverage states

| State | Meaning |
|---|---|
| NO_ORACLE_DESIGN | no concrete independent strategy |
| STRATEGY_DEFINED | strategy documented, no implementation |
| IMPLEMENTED_UNREVIEWED | oracle exists but independence/review incomplete |
| REVIEWED_NOT_RUN | oracle and vectors reviewed but no pinned execution receipt |
| RUN_PARTIAL | only part of the required input/operation/family matrix executed |
| PASS_CURRENT | all required cases passed for exact pinned versions |
| FAIL | comparison failed |
| INDETERMINATE | reference unavailable or assumptions conflict |
| EXPIRED | source/dependency/contract changed after receipt |
| REVOKED | oracle or evidence withdrawn |

This batch places each row at STRATEGY_DEFINED at most. It does not assert IMPLEMENTED_UNREVIEWED or PASS_CURRENT.

## 9. Prioritized evidence work packages

1. **OWP-0 — Semantic freeze and conventions:** base conversion, MIDI frequency, linear kinematics, then exact route/input/output contracts.
2. **OWP-1 — Small deterministic oracles:** base conversion, MIDI frequency, truth table, propositional truth table, z-score, simple financial/physics formulas.
3. **OWP-2 — Mathematics and Statistics:** exact rational roots, descriptive statistics, frequency table, Pearson, t-test; then family-by-family distribution/hypothesis tests.
4. **OWP-3 — Physics/Geography/Astronomy/Electronics:** dimensional analysis, coordinate/constant conventions and independent numerical references.
5. **OWP-4 — Chemistry/Biology:** formula/sequence independent parser, conservation checks, mechanism/reference provenance and domain review.
6. **OWP-5 — Shared professional/social domains:** finance, business, engineering, law, health, psychology and political science; reviewer scopes and authoritative-source requirements first.
7. **OWP-6 — Language/Arts/Music:** deterministic measures first; benchmark/human evaluation for subjective quality claims.
8. **OWP-7 — Global tools:** safe arithmetic independent parser/evaluator; symbolic root completeness; graph engine only after security remediation.
9. **OWP-8 — Retrieval evidence:** source provenance, freshness, claim alignment and withdrawal propagation across all 50 inherited identities.

Do not run the next work package until its semantics, source inputs, oracle independence and reviewer are identified. Parallelizing unrelated evidence packages is permitted only after their dependencies and ownership are independent.

## 10. Findings

| ID | Severity | Finding / decision |
|---|---|---|
| ORA404-01 | BLOCKER | no capability-specific independent oracle receipt has been established by this batch |
| ORA404-02 | HIGH | existing test references do not prove independent correctness |
| ORA404-03 | HIGH | probability_distribution and hypothesis_test need complete family/operation coverage, not a smoke test |
| ORA404-04 | HIGH | retrieval evidence needs claim-level alignment; overlap scores are not truth verification |
| ORA404-05 | HIGH | high-risk shared capabilities need qualified review in addition to formula fixtures |
| ORA404-06 | HIGH | global symbolic and graph tools lack required independent correctness/security proof |
| ORA404-07 | MEDIUM | language/arts quality claims require human-labelled evaluation, not deterministic lexical counters |

## 11. Acceptance gates

- [ ] All 27 direct, 31 shared and three global identities have a concrete oracle strategy.
- [ ] Each strategy specifies independent source/algorithm, fixtures, edge cases and reviewer scope.
- [ ] Existing tests are not counted as oracle evidence without provenance and independence review.
- [ ] Every tolerance, unit and convention is frozen before execution.
- [ ] A0 structural checks are not presented as A1 correctness.
- [ ] A2 source provenance is not presented as semantic truth verification.
- [ ] A3 review is scoped to a qualified reviewer and defined claim.
- [ ] The 50 inherited retrieval identities retain subject-specific provenance and claim-alignment requirements.
- [ ] Blocked capabilities remain blocked.
- [ ] No oracle implementation, fixture, test or capability activation is created by this batch.

## 12. Status and next batch

D-01 remains PENDING. Oracle strategies are now specified for all 61 direct/shared/global identities, with a separate provenance/claim-alignment evidence plan for all 50 inherited retrieval identities. All rows remain strategy-only; no A1/A2/A3 receipt is claimed.

No oracle code, fixtures, tests, dependencies, API, database, migration, PR, merge, capability activation or deployment changed.

**Next Batch 405 — D-01 Oracle Implementation Independence Audit and Golden-Vector Provenance Workflow.**

- Define how oracle code and fixtures are authored without copying production handler logic/results.
- Specify independent golden-vector creation, review, provenance and versioning.
- Define how differential/property tests are generated without self-confirming outputs.
- Add per-domain acceptance and anti-leakage checks for the initial evidence packages.
- Documentation-only; no oracle implementation or tests.
