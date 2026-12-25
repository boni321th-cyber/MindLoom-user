# 165 — Independent Oracle, External Reference & Resource Profile Matrix for 58 Declarations (Batch 162)

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 162 — correctness oracle and resource-bound research  
**Document ID:** MINDLOOM-58-ORACLE-RESOURCE-MATRIX-165  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — static algorithmic review and proposed evidence matrix; no benchmark run  
**Audited source:** main at 56bb17cee4f6416a10aa33e1bd8664a921ac86aa  
**Research date:** 2026-12-25  
**Change type:** Documentation only. No benchmark, code, test, dependency, model, migration or deployment changed.

---

## 0. Executive decision

The 58 subject-capability declarations (57 unique ID strings) need a per-capability correctness and resource evidence record. Current tests establish that handlers execute, and selected helpers have regression/metamorphic coverage, but there is no complete independent-oracle matrix and no measured per-capability resource profile.

This document proposes what independent evidence should look like. It does not claim that any candidate library is installed, available in Render, or already used as an oracle.

**Definitions**
- **Independent oracle:** a separate implementation or independently derived expected result that does not share the handler's core algorithm.
- **External reference:** a published standard, authoritative dataset, edition, or official source needed to establish factual/normative correctness.
- **Human reference:** native-speaker, educator, domain-expert or reviewer annotations where there is no sufficient numerical oracle.
- **Resource profile:** measured CPU time, peak RSS, wall time, output bytes, dependency/model cost and concurrency behavior.
- **Complexity cap:** an explicit maximum input size/algorithmic dimension enforced before expensive work begins.

Do not call a capability “verified” solely because it uses SciPy, SymPy, RDKit, Cantera, Pint or another library. If the same library performs the calculation and supplies the expected value, that is not an independent oracle.

---

## 1. Current evidence baseline

- 25 subject engines are registered.
- 27 direct subject-capability declarations + 31 cross-discipline helper declarations = 58 subject-capability declaration pairs.
- The unique ID-string count is 57 because English and Bangla both use text_profile.
- 55 primary matrix pairs execute; three direct declarations have separate narrow tests.
- Eight helper capabilities have 200 regression fixtures; eight metamorphic tests cover a related set; the union is nine helper IDs.
- The primary 55-case matrix checks execution/result shape, not expected numerical output for every case.
- The current capability catalogue reports field types not declared, output schema not declared, resource profile unmeasured and timeout not enforced.
- No systematic external-reference receipt, per-capability oracle status or measured resource profile is present in the current catalogue.

---

## 2. Oracle and reference design by capability

The following table proposes the evidence type and the main failure mode to guard against. Complexity descriptions are algorithmic expectations from the operation, not measured performance.

### 2.1 Direct capabilities — 27 declaration pairs

| Subject / capability | Independent oracle candidate | External/human reference | Expected complexity and cap to define | Priority |
|---|---|---|---|---|
| Mathematics — linear_equation | Exact rational substitution/residual check; a separately implemented linear solver | None for algebraic correctness; source only for word-problem assumptions | Bound expression length, variable count, coefficient size and degree; symbolic parser complexity must be bounded | P0 |
| Physics — projectile_motion | Independently derived kinematic equations using Decimal/rational fixtures | Explicit unit convention and stated assumptions; no hidden default constants | O(1); cap numeric magnitude, angle range and finite values | P0 |
| Physics — linear_kinematics | Independent closed-form equations and dimensional-analysis checks | Unit definitions; reference constants only when explicitly supplied | O(1); cap finite magnitudes and reject impossible/underspecified cases | P0 |
| Physics — work_and_energy | Independent work/kinetic-energy equations and conservation-property tests | Unit convention and explicit angle/force assumptions | O(1); cap finite values and prevent silent unit mismatch | P1 |
| Chemistry — molecule_analysis | Independent formula parser or second cheminformatics toolkit; compare formula, atom count and charge | PubChem PUG REST or curated reference fixtures for selected compounds; preserve source/version | O(V+E) in molecular graph size in ordinary cases; cap SMILES bytes, atoms, bonds, ring complexity and recursion | P1 |
| Chemistry — reaction_balance | Exact integer/rational null-space solver implemented separately from the handler | Curated balanced reaction fixtures; chemistry reviewer for ambiguous species/charges | Matrix construction plus rational elimination; cap species count, element count and coefficient magnitude | P0 |
| Chemistry — chemical_equilibrium | Independent equilibrium solver or published equilibrium reference cases | NIST/peer-reviewed equilibrium constants, mechanism version and temperature/pressure scope | Nonlinear iterative solve; cap species/reaction count, solver iterations, tolerance and wall time | P0 |
| Biology — dna_sequence_analysis | Separate sequence counter/parser with exact GC/count calculations | NCBI genetic-code table only if translation is added; no biological inference without source | O(n); cap sequence length and alphabet; stream or reject oversized inputs | P1 |
| Geography — great_circle_distance | GeographicLib/PROJ geodesic calculation as a distinct reference to the current spherical formula | WGS84/mean-radius convention must be explicit; reference coordinate fixtures | O(1); finite coordinate bounds, latitude/longitude normalization and antimeridian tests | P1 |
| Geography — spherical_polygon_area | GeographicLib geodesic polygon area or a separately implemented spherical polygon algorithm | Explicit sphere/ellipsoid model and known polygon fixtures | O(n); cap vertices, reject self-intersections/degenerate polygons and bound numeric precision | P1 |
| ICT — base_conversion | Independent digit-array conversion algorithm and arbitrary-precision integer fixtures | Base notation rules and leading-zero/sign semantics | Repeated division may be superlinear for very large inputs; cap digit count, base range and output bytes; test CPython integer string limits | P0 |
| ICT — truth_table | Independent exhaustive Boolean evaluator | Formal operator precedence and truth-value semantics | O(2^n); cap variable count before enumeration and cap output rows | P0 |
| ICT — boolean_expression_truth_table | Independent parser plus exhaustive evaluator; Z3/SymPy logic as a separate comparison | Explicit grammar, precedence and supported operator set | Parse O(L), evaluation O(2^n); cap expression length, nesting depth and variables | P0 |
| Economics — market_equilibrium | Exact algebraic solution of the supply/demand equations | Economic model assumptions must be supplied; no external dataset needed for pure algebra | O(1); validate slope/sign/denominator and finite outputs | P1 |
| Economics — price_elasticity | Independent midpoint/arc-elasticity formula calculation | Explicit elasticity convention and sign interpretation | O(1); reject zero denominators and ambiguous convention | P1 |
| Statistics — descriptive_statistics | Independently computed mean/variance/quantiles; NumPy/SciPy only as a separate comparison | Define sample vs population variance and quantile method | O(n), with sorting O(n log n); cap sample length and output quantile count | P0 |
| Statistics — frequency_table | Counter/pandas value_counts comparison with independently expected fixtures | Category normalization and missing-value policy | O(n) expected, sorting O(k log k); cap sample and distinct category count | P1 |
| Statistics — pearson_correlation | Independent two-pass covariance/correlation implementation; SciPy comparison as secondary check | Define missing values, constant arrays and sample semantics | O(n); cap sample length and guard overflow/near-constant variance | P0 |
| Statistics — probability_distribution | Analytic PMF/PDF/CDF values for selected distributions; independent high-precision reference | Distribution parameter definitions and SciPy/R reference vectors | Depends on distribution/operation; cap vector size and reject unsupported parameters/tails | P0 |
| Statistics — hypothesis_test | Independent reference vectors from R or published statistical test cases; analytically verify simple t-test cases | Test assumptions, alternative hypothesis and interpretation policy | O(n) to O(n log n), sometimes iterative; cap sample/group sizes and define convergence | P0 |
| Statistics — one_sample_t_test | Independent t statistic plus high-precision Student-t tail probability reference | Degrees-of-freedom and confidence interval conventions | O(n); cap sample size and reject non-finite/constant edge cases as specified | P0 |
| Electronics — ohms_law | Independent dimensional equation solver with Pint as unit-conversion check | SI units and explicit sign/polarity convention | O(1); cap magnitudes, reject inconsistent overdetermined inputs | P1 |
| Astronomy — kepler_orbital_period | Independent Kepler-law implementation using separately pinned constants | IAU constants and model assumptions; distinguish ideal two-body model from real orbit | O(1); cap mass/axis ranges and use explicit units/constants | P1 |
| English — text_profile | Human-labelled corpus and independent Unicode/tokenization implementation | English language expert review for morphology/readability claims | O(n); cap text bytes, token count and pathological Unicode cases | P2 |
| Bangla — text_profile | Native-speaker gold corpus, grapheme-aware tokenizer and independent Unicode segmentation | Bangla language reviewers; Bengali Unicode grapheme and punctuation policy | O(n); cap bytes/tokens and test combining marks, conjuncts, numerals and mixed script | P1 |
| Music — midi_pitch_frequency | Exact equal-temperament formula and standard MIDI note reference table | MIDI note numbering and tuning reference (A4=440 Hz default must be explicit) | O(1); cap MIDI note and tuning frequency ranges | P2 |
| Computer Science — python_static_analysis | Python AST + Ruff/Pyright/mypy or another separately configured analyzer | Python language/version grammar and explicit rule set | O(file size) for parsing plus rule-specific complexity; cap bytes, AST nodes, nesting and time | P0 |

### 2.2 Cross-discipline helper capabilities — 31 declaration pairs

| Subject / capability | Independent oracle candidate | External/human reference | Expected complexity and cap to define | Priority |
|---|---|---|---|---|
| Accounting & Finance — financial_ratios | Independently calculated ratio formulas from fixed statements | Accounting-standard/educational reference for ratio definitions; state denominator conventions | O(1); validate non-zero denominators and supplied-period consistency | P1 |
| Accounting & Finance — straight_line_depreciation | Exact arithmetic formula from independent fixture calculations | Accounting/tax treatment must not be inferred; define salvage and useful-life assumptions | O(1); positive life, non-negative values, currency precision | P1 |
| Accounting & Finance — cash_conversion_cycle | Independent DSO/DIO/DPO calculations; dimensional checks | Accounting source for day-count and balance conventions | O(1); zero/negative sales or COGS rules explicit | P1 |
| Arts & Design — color_contrast | Separate WCAG 2.2 relative-luminance implementation | W3C WCAG 2.2 normative thresholds and color-space definitions | O(1); strict color syntax and channel bounds | P0 |
| Arts & Design — hsl_color_harmony | Independent HSL conversion/hue-rotation implementation | Color-space convention and hue wrap rules | O(k) for palette size; cap colors and output count | P2 |
| Arts & Design — palette_contrast_audit | Independent WCAG reference implementation for every pair; do not use color_contrast handler as sole oracle | W3C WCAG 2.2; specify normal/large text and UI component thresholds | O(k) or O(k²) depending on pair audit; cap palette size and pair count | P1 |
| Business & Management — break_even_analysis | Independent contribution-margin/break-even formula | Accounting definition of fixed/variable costs and unit contribution | O(1); reject zero/negative contribution margin and inconsistent units | P1 |
| Business & Management — unit_economics | Independent arithmetic for revenue, variable cost, CAC/LTV if supported | Definitions for gross margin, contribution margin, CAC and LTV; do not imply forecast validity | O(1) per product/cohort; cap list sizes | P1 |
| Business & Management — discounted_cash_flow | Independent present-value sum with exact small fixtures | Discount-rate, period, terminal-value and cash-flow convention; no investment recommendation | O(n); cap periods, rates and growth assumptions | P1 |
| Business & Management — inventory_turnover | Independent COGS/average-inventory formula | Accounting source for inventory and period convention | O(1); validate average inventory and zero denominators | P1 |
| Engineering — axial_member_analysis | Independent axial stress/strain/deformation formula implementation | Material properties, boundary assumptions and units must be supplied or sourced | O(1); cap load, area, length and material parameter ranges | P0 |
| Engineering — simply_supported_beam_center_load | Independent beam-theory calculation and dimensional check | Structural mechanics reference, load/support assumptions and section properties | O(1); validate span/load/elastic modulus/inertia; not structural certification | P0 |
| Engineering — thermal_expansion | Independent alpha × length × temperature-change calculation | Material-specific expansion coefficient source/version; never invent a default | O(1); cap finite values and unit conversions | P1 |
| Health & Sports Science — session_training_load | Independent session-RPE × duration calculation | State the training-load model and source; not medical diagnosis | O(1); cap duration/RPE and reject impossible values | P1 |
| Health & Sports Science — weekly_training_load_summary | Independent aggregation of daily/session loads and monotony/strain formulas | Explicit definition of acute/chronic window, monotony and strain; avoid unsupported ACWR claims | O(n) over sessions; cap events and define missing-day policy | P1 |
| History — chronology_audit | Independent date parser/sorter | Every event requires source, edition/page and calendar system; no unsourced truth claim | O(n log n); cap events and date-string length | P1 |
| History — timeline_interval_analysis | Independent Gregorian date arithmetic | Time zone/calendar assumptions and inclusive/exclusive interval policy | O(1); strict date parsing and range validation | P2 |
| Law — legal_citation_completeness | Schema/rule checker with separate legal citation fixtures | Official legislation/court citation style and jurisdiction/version; completeness is not legal validity | O(k); cap citation count/length and rule set | P0 |
| Law — irac_structure_check | Human-labelled IRAC examples and independent structural parser | Legal educator review; not a determination that legal reasoning or outcome is correct | O(n); cap text length and nesting | P1 |
| Philosophy & Ethics — argument_structure | Independent proposition/argument parser and labelled examples | Philosophy educator review for ambiguous natural-language arguments | O(n) for structured syntax; cap premises and token length | P1 |
| Philosophy & Ethics — propositional_truth_table | Independent exhaustive truth-table enumerator | Formal propositional logic semantics | O(2^n); cap variable count and output rows | P0 |
| Philosophy & Ethics — propositional_argument_validity | Independent truth-table counterexample search or Z3 SAT query | Formal validity definition and proposition grammar | O(2^n) for enumeration; cap variables or use bounded SAT solver | P0 |
| Political Science — dhondt_seat_allocation | Independent exact integer quotient allocation implementation | Official election rule, tie-break and district scope | O(seats × parties) naïve or O(seats log parties) heap; cap seats/parties | P1 |
| Political Science — largest_remainder_allocation | Independent exact quota/remainder algorithm | Official quota and tie-break convention | O(parties log parties); cap parties and seat count | P1 |
| Political Science — voter_turnout | Independent arithmetic from eligible/cast/valid counts | Official denominator definitions and data source for factual election claims | O(1); integer bounds and zero-denominator handling | P1 |
| Psychology — likert_scale_score | Independent scoring from a supplied item-key and reverse-code map | Validated instrument manual, license and scoring key; not diagnosis | O(items); cap items and response range | P1 |
| Psychology — cronbach_alpha | Independent covariance/variance formula; compare with R psych package reference vectors | Psychometric interpretation and assumptions; alpha is not proof of unidimensionality | O(n × k) or O(k²) memory; cap respondents/items | P0 |
| Psychology — z_score_standardization | Independent mean/standard-deviation calculation | Define population/sample ddof and constant-vector behavior | O(n); cap vector length and finite values | P1 |
| Sociology & Anthropology — categorical_crosstab | Independent Counter/pandas crosstab calculation | Category/missing-value normalization; source needed for real-world data claims | O(n + r×c); cap rows and distinct categories | P1 |
| Sociology & Anthropology — shannon_diversity | Independent entropy formula with known distributions | Define log base, zero counts and normalization | O(k); cap category count | P1 |
| Sociology & Anthropology — gini_coefficient | Independent pairwise-difference or sorted-sum formula | Define sample/population correction, negative-value policy and weighting | O(n log n) sorted method or O(n²) pairwise; cap sample size | P1 |

---

## 3. External reference policy

External references are required when correctness depends on a normative or empirical source, not merely arithmetic:
- WCAG 2.2 for color contrast;
- SI/BIPM/NIST or IAU references for units/constants;
- NIST/peer-reviewed equilibrium references for Chemistry;
- NCBI genetic code/reference fixtures for sequence translation;
- WGS84/GeographicLib definitions for geodesic comparisons;
- official election rules and datasets for allocation/turnout claims;
- official legislation and jurisdiction-specific citation sources for legal content;
- instrument manuals and license records for psychometric scoring;
- edition-specific NCTB source/page evidence for curriculum claims.

A source URL alone is insufficient. Store publisher/owner, edition, page/span, retrieval date, content hash, rights state, and version. Rights approval and factual support are separate states.

---

## 4. Oracle independence rules

1. Never compare a handler to itself or another handler sharing the same implementation function and call that an independent oracle.
2. If a library is the handler implementation, use a different algorithm/reference for the oracle.
3. For exact integer/rational problems, prefer exact arithmetic and invariant/property tests over floating-point tolerance alone.
4. For floating-point algorithms, document absolute/relative tolerance, units, conditioning and expected failure near singularities.
5. For scientific models, distinguish equation correctness from model assumptions, parameter validity and source-data correctness.
6. For language/teaching outputs, use human-labelled gold examples and inter-rater agreement; lexical overlap is not a semantic oracle.
7. For source-dependent claims, require a rights-eligible, edition-specific evidence record and page anchor.
8. Record oracle version, dataset/version, fixture provenance, test SHA and reviewer.

---

## 5. Resource profiling protocol

The current catalogue has no measured resource profiles. Every capability must receive a bounded profile before public API admission.

Measure:
- cold and warm wall time;
- CPU time;
- peak RSS;
- temporary disk bytes;
- input and output bytes;
- optional dependency import/load time;
- iteration count/convergence;
- concurrent jobs;
- cancellation/timeout behavior;
- failure rate at boundary values.

Run at input sizes:
- small: normal classroom input;
- medium: upper common input;
- maximum: enforced contract boundary;
- adversarial: deeply nested, high-cardinality, near-singular, huge numeric, invalid Unicode or pathological parser inputs.

Run concurrency 1, 2, 3, 5 and 10 only where safe, then choose a limit from measured p95/p99 and memory margin. Do not set a limit based on a developer laptop.

### 5.1 Complexity-bound priorities

| Complexity class | Cap to enforce |
|---|---|
| O(1) arithmetic | numeric magnitude, finite values, denominator, unit range |
| O(n) sequence/text/vector | input bytes, item count, token count |
| O(n log n) sorting/aggregation | item count, distinct categories, output rows |
| O(n²) pairwise operations | strict sample/palette limit or replace with O(n log n) |
| O(2^n) truth tables | maximum variable count and output row count before execution |
| Iterative nonlinear solvers | iterations, tolerance, wall time, species/reaction count |
| Symbolic algebra/AST | expression bytes, depth, node count, polynomial degree |
| Native scientific libraries | process memory/time boundary, dependency version and crash isolation |

No global per-capability complexity limit is currently declared in CapabilitySpec.

---

## 6. Priority order for independent oracle work

### P0 — correctness and safety first
- Mathematics linear_equation;
- Physics linear_kinematics and projectile_motion;
- Chemistry reaction_balance and chemical_equilibrium;
- ICT base_conversion, truth_table and boolean_expression_truth_table;
- Statistics descriptive_statistics, pearson_correlation, probability_distribution, hypothesis_test and one_sample_t_test;
- Computer Science python_static_analysis;
- Engineering axial_member_analysis and simply_supported_beam_center_load;
- Philosophy propositional_truth_table and propositional_argument_validity;
- Arts color_contrast;
- Psychology cronbach_alpha;
- Law legal_citation_completeness.

### P1 — scientific/domain evidence and bounded calculations
- molecule_analysis, DNA analysis, geodesy, astronomy;
- finance/business calculations;
- training load, election allocation, sociology metrics;
- unit conversion and source-specific constants.

### P2 — human-labelled language/creative quality
- Bangla and English text_profile;
- music pitch semantics beyond the equal-temperament formula;
- natural teaching sequence, voice prosody and visual pedagogy.

These priorities do not mean P0 capabilities are already correct. They indicate where correctness, resource and release evidence should be built first.

---

## 7. Proposed evidence record per capability

Each capability evidence record should include:
- subject and capability ID;
- declaration kind: direct/helper/inherited/global;
- input/output schema version;
- handler path and adapter ID/version;
- required fields, types, units, bounds and complexity caps;
- test file/test IDs;
- independent oracle method/version;
- external reference IDs and rights state;
- expected values/tolerance;
- edge/adversarial fixtures;
- CPU/RSS/wall-time/output-size profile;
- dependency readiness and license;
- route/validator/release status;
- reviewer identity/date;
- evidence SHA and source commit;
- status: DECLARED, EXECUTABLE, TESTED, ORACLE_VERIFIED, RESOURCE_VERIFIED, ROUTED, RELEASED, DEPLOYED.

Do not compress these statuses into one verified boolean flag.

---

## 8. Non-decisions

- No new oracle library is approved for production.
- No optional dependency is added.
- No capability is promoted to verified or production-ready.
- No per-capability timeout or concurrency value is invented.
- No NCTB or external source is ingested.
- No API route, router map or validator allowlist is changed.
- No benchmark was executed in this batch.

**Final status: IN_RESEARCH / DRAFT.** This is a research matrix for the next correctness and resource evidence work. It is not an implementation or verification result.


---

## 9. Capability breadth gaps not represented by the 58 declarations

The 25 subject-engine names are an organizational taxonomy. They do not imply broad subject coverage.

Examples of major gaps in the current declaration inventory:
- Mathematics has linear_equation, but no declared linear_algebra, numerical_ode or symbolic_calculus capability.
- Physics has projectile motion, linear kinematics and work/energy, but no general numerical ODE solver or simulation capability in this inventory.
- Computer Science has python_static_analysis, but no SQL static-analysis capability.
- Biology has DNA sequence analysis, not a broad cell biology, genetics, ecology or physiology toolset.
- Chemistry has molecule analysis, reaction balancing and chemical equilibrium, not a general validated chemistry solver.
- English and Bangla each expose text_profile; this is not a complete language-teaching, grammar, writing-assessment or speech-prosody system.
- History capabilities sort/audit dates and intervals; they do not verify historical claims or establish source authority.
- Law capabilities check citation completeness and IRAC structure; they do not determine legal validity or provide legal advice.
- Health & Sports Science capabilities calculate training load; they do not diagnose, prescribe treatment or establish medical safety.
- Economics capabilities cover market equilibrium and price elasticity calculations; they do not validate empirical models or economic forecasts.

Any roadmap claim for these missing capabilities must remain a future target until new declarations, handlers, oracles, resource limits and learner-route tests exist.
