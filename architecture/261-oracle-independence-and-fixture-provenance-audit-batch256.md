# Oracle Independence Audit for Existing 58 Capabilities and Test Fixture Provenance — Batch 256

**Document ID:** MINDLOOM-ARCH-261  
**Research batch:** 256  
**Status:** IN_RESEARCH / DRAFT — source/test-fixture audit; no tests executed  
**Source commit:** 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**CI evidence:** run 51945077672, unit job 160604096997

---

## 1. Executive result

The current tests provide meaningful regression, boundary, contract, and selected recomputation coverage. However, the inspected fixtures do not carry a systematic source/version/digest receipt proving independent expected-value provenance.

Confirmed:
- the 55-case matrix checks direct execution and result shape/success, not expected numerical values;
- the 36 shared-capability tests contain fixed expected values and boundary checks, but the test file does not cite an external standard, dataset, independently computed fixture file or oracle version for those values;
- the 200 generated regression cases derive expected values from formulas in the test module; these are formula-regression cases, not a separate external implementation;
- the eight metamorphic tests validate invariants, not absolute expected outputs;
- validator tests call secondary in-repository recomputation; the validator itself explicitly marks independent_truth_verification=false for safe arithmetic and symbolic math, and subject-engine results are not given an external oracle receipt;
- some subject tests hardcode useful known-answer values (Ohm's law, Kepler period, MIDI A4, text counts, SciPy p-value bounds), but no fixture provenance record accompanies them;
- optional Chemistry tests accept dependency-unavailable results; successful RDKit/Cantera/ChemPy execution is not proven in the recorded CI run.

**Conclusion:** the existing test suite has broad A0 regression evidence and several A1 candidates, but no capability among the 58 has a complete A1 independent-oracle receipt or A2 authoritative-reference/human-review receipt in the inspected evidence.

## 2. Test fixture provenance findings

### 2.1 55-case direct capability matrix

File: tests/test_subject_engine_capability_matrix.py.

Each case supplies a literal subject, capability and payload. The test calls GlobalCore.route and asserts:
- top-level success;
- matching subject;
- executed status;
- dictionary result;
- result.ok.

It does not assert:
- exact expected numerical output;
- independent reference value;
- unit/convention;
- expected error classification for all boundary cases;
- independent oracle identity/version;
- output digest.

Therefore MATRIX_DIRECT means “handler executed successfully in this CI run,” not “the answer was correct.”

### 2.2 36 shared-capability tests

File: tests/test_cross_discipline_capabilities.py.

The tests use hard-coded expected values and meaningful domain boundaries. Examples:
- financial ratios: current ratio 2, gross margin 0.4, net margin -0.08;
- WCAG contrast: black/white ratio 21;
- break-even: 100 units and contribution 10;
- axial stress: 100 MPa;
- session RPE load: 540 arbitrary units;
- D'Hondt and largest-remainder known distributions;
- cash conversion cycle: DSO 36.5, DIO 73, DPO 36.5, CCC 73;
- DCF NPV: 4.1322314049;
- beam center-load deflection: 0.8333333333 mm;
- Shannon entropy: ln(2) for balanced two-category input;
- Gini coefficient: 0.5 for a known fixture;
- Cronbach alpha: 1.0 for perfectly consistent responses.

These are useful fixed-reference fixtures, but the test file does not bind them to:
- a named textbook/standard edition;
- an independent calculator or second implementation;
- a public dataset/version;
- an independently prepared fixture digest;
- reviewer/derivation notes.

Classification: FIXED_REFERENCE_UNRECEIPTED. Do not automatically call these A1/A2.

### 2.3 200 generated regression tests

File: tests/test_engine_regression_200.py.

The tests generate 200 named cases in memory, 25 each for eight capabilities:
- cash_conversion_cycle;
- palette_contrast_audit;
- inventory_turnover;
- thermal_expansion;
- propositional_argument_validity;
- voter_turnout;
- z_score_standardization;
- gini_coefficient.

The expected result is derived from test-side formula code. This is useful for catching implementation regressions and broad input variation, but the test-side formula can share the handler's assumptions or transcription error.

Classification: GENERATED_REGRESSION / FORMULA_CORRELATED. Not an independent external oracle.

### 2.4 Eight metamorphic tests

File: tests/test_engine_metamorphic_properties.py.

The tests exercise scale, translation, permutation, order and equivalent-input properties across the same eight regression capabilities.

These relations are useful only within their documented domains. The current test file does not include a provenance record for why each relation is valid, a domain reviewer or a separate absolute-value oracle.

Classification: METAMORPHIC / RELATION_UNRECEIPTED. Not an absolute correctness oracle.

### 2.5 OutputValidator secondary recomputation

File: tests/test_output_validator.py.

Observed:
- safe_arithmetic is recomputed and test explicitly asserts independent_truth_verification=false;
- symbolic_math passes structural checks but test explicitly asserts independent_truth_verification=false;
- subject-engine output is bounded and often marked needs_review;
- kinematics, projectile motion, market equilibrium, geographic distance and base conversion have secondary checks;
- several tests create output with the handler and then pass it to the validator.

The name “independently recomputed” means a separate validation code path, not an independent implementation or external truth source. When handler output is fed into validator, both may share the same input assumptions, constants and formula convention.

Classification: SECONDARY_VALIDATOR / CORRELATED. It may detect accidental mismatch but cannot be counted as A1 external oracle.

## 3. Capability-by-capability evidence classification

### 3.1 Direct 27 declarations

| Capability | Current fixture/test provenance | Current oracle classification |
|---|---|---|
| astronomy:kepler_orbital_period | known-answer one-year case in subject_engine_batch plus matrix | fixed formula fixture; no JPL/ephemeris receipt |
| bangla:text_profile | hard-coded Bangla word count and matrix | tiny hand fixture; no corpus/human annotation |
| biology:dna_sequence_analysis | matrix plus whitespace/RNA/ambiguity tests | hand fixture; no NCBI/EMBOSS/Biopython comparison |
| chemistry:molecule_analysis | optional adapter success-or-unavailable test | dependency unavailable in CI; oracle unknown |
| chemistry:reaction_balance | matrix plus optional ChemPy/SymPy fallback test | formula fixture/fallback; no independent stoichiometric receipt |
| chemistry:chemical_equilibrium | optional adapter success-or-unavailable test | dependency unavailable in CI; oracle unknown |
| economics:market_equilibrium | matrix plus validator secondary check | formula/secondary path; no independent solver receipt |
| economics:price_elasticity | matrix | direct success only; no sourced expected-value receipt |
| electronics:ohms_law | 6-ohm known answer, edge tests and matrix | hand fixture; no ngspice/Xyce receipt; route contract impossible |
| english:text_profile | five-word sentence fixture and matrix | hand fixture; no annotated corpus/linguistic reviewer |
| geography:great_circle_distance | matrix plus secondary validator recomputation | same-repository formula check; no PROJ/GeographicLib receipt |
| geography:spherical_polygon_area | matrix | direct success only; no antimeridian/polar reference corpus |
| ict:base_conversion | matrix plus exact 45 → 2D validator fixture | exact hand fixture; no Python/JavaScript cross-runtime receipt |
| ict:truth_table | matrix plus input grammar tests | small truth-table fixtures; no Z3 cross-check receipt |
| ict:boolean_expression_truth_table | matrix plus input grammar tests | small parser fixtures; no Z3/depth-bound oracle |
| mathematics:linear_equation | matrix, input contract and symbolic tests | exact/simple fixtures; no Z3/CAS comparison receipt |
| music:midi_pitch_frequency | A4=440 Hz and nonstandard 442 Hz fixtures plus matrix | standard-like fixture; no MIDI.org spec/version receipt |
| physics:projectile_motion | matrix plus validator secondary check | correlated formula check; no independent numerical/analytic receipt |
| physics:linear_kinematics | matrix, edge and validator secondary checks | correlated formula check; no SciPy integration receipt |
| physics:work_and_energy | matrix | direct success; no independent mechanics reference receipt |
| statistics:descriptive_statistics | matrix | output success; no R/SciPy convention-aligned fixture receipt |
| statistics:frequency_table | matrix plus validator allowlist | fixed counts likely; no pandas/R comparison receipt |
| statistics:pearson_correlation | matrix plus validator allowlist | no independent R/SciPy comparison; router contract absent |
| statistics:probability_distribution | 16-family/operation tests with selected analytic constants | useful fixed fixtures; SciPy is implementation dependency; no independent R/reference receipt |
| statistics:hypothesis_test | family/options tests with selected expected properties | test family smoke/shape; no independent R/Statsmodels oracle receipt |
| statistics:one_sample_t_test | dedicated SciPy test checks tool, df and p-value range | execution evidence; no exact R t.test comparison receipt |
| computer_science:python_static_analysis | AST parser fixtures and matrix | implementation-specific tests; no independent analyzer comparison or security certification |

### 3.2 Shared 31 declarations

| Capability group | Current fixture/test provenance | Oracle classification |
|---|---|---|
| accounting_finance: financial_ratios, straight_line_depreciation, cash_conversion_cycle | fixed expected ratios/depreciation/CCC values; cash conversion also generated regressions | hand fixtures; no IAS/IFRS/audited-statement receipt |
| arts_design: color_contrast, hsl_color_harmony, palette_contrast_audit | WCAG-like black/white 21 ratio; exact color harmony outputs; palette pass counts; 25 regressions | standards-like fixtures without pinned WCAG source in test; no independent color library receipt |
| business_management: break_even_analysis, unit_economics, discounted_cash_flow, inventory_turnover | fixed break-even/LTV/NPV/turnover cases; inventory also generated regressions | formula fixtures; no independent spreadsheet/model receipt |
| engineering: axial_member_analysis, simply_supported_beam_center_load, thermal_expansion | fixed stress/beam/thermal values; thermal also generated regressions | formula fixtures; no independent FEA/material-data receipt |
| health_sports_science: session_training_load, weekly_training_load_summary | RPE load and weekly monotony/constant-load cases | descriptive fixtures; no qualified coach/sports-science review receipt |
| history: chronology_audit, timeline_interval_analysis | sort/ISO date/leap-day fixtures | software date correctness only; no primary-source chronology evidence |
| law: legal_citation_completeness, irac_structure_check | minimum fields and structural completeness cases | structure-only; no jurisdiction/citation-manual or lawyer review |
| philosophy_ethics: argument_structure, propositional_truth_table, propositional_argument_validity | structure-not-validity test, truth-table cases, counterexample fixture; argument validity also generated regressions | formal logic hand fixtures; no Z3 receipt; argument structure needs expert review |
| political_science: dhondt_seat_allocation, largest_remainder_allocation, voter_turnout | fixed seat distributions/tie fixtures and turnout percentages; voter turnout also generated regressions | hand-calculated; no official election data/tie-rule source receipt |
| psychology: likert_scale_score, cronbach_alpha, z_score_standardization | reverse scoring, alpha=1, z-score reference; z-score also generated regressions | fixed fixtures; no validated instrument or independent R psych receipt |
| sociology_anthropology: categorical_crosstab, shannon_diversity, gini_coefficient | small count table, ln(2) entropy, Gini=0.5; Gini also generated regressions | fixed fixtures; no R vegan/ineq receipt; collision/cardinality gaps remain |

## 4. Existing A1/A2 candidate assessment

### Candidate A1 — not yet receipted

Potential candidates:
- exact base conversion fixtures;
- small Boolean truth tables;
- exact rational linear equations;
- MIDI A4=440 fixture;
- WCAG contrast reference values;
- fixed financial/physics formula examples;
- SciPy probability distribution known values.

Why not yet A1:
- no fixture source or independent derivation record;
- no pinned oracle/reference version;
- no independent implementation receipt;
- no expected-output digest;
- no tolerance/convention metadata;
- no reviewer evidence.

A mathematically exact expected value can qualify as an oracle if its derivation is independently established and recorded. The current test source alone does not establish that provenance.

### Candidate A2 — not yet receipted

Potential sources:
- WCAG 2.2;
- NIST CODATA/Chemistry WebBook;
- JPL Horizons;
- MIDI 1.0;
- IFRS/IAS;
- NCBI/curated sequence databases;
- official election commission records;
- Bangla corpora/benchmarks;
- qualified legal, psychology, history, engineering and sports-science review.

Current tests do not bind their expected values to those sources/versions or include a qualified-review receipt.

### A3 — not evidenced

No blind teacher rubric, qualified legal/psychometrician/engineer review record, inter-rater agreement report or controlled learner outcome study is attached to this exact-commit CI evidence.

## 5. Fixture provenance schema required

Every expected-value fixture should record:

- fixture_id;
- subject_id and capability_id;
- fixture_type: known_answer | boundary | property | metamorphic | authoritative_reference | expert_review;
- input payload and units;
- expected output and units;
- derivation_method;
- source_type: hand_calculated | standard | published_dataset | independent_package | qualified_reviewer;
- source title/URI/edition/version;
- oracle package/version and algorithm where applicable;
- source data/license;
- fixture file path and SHA-256;
- creation script/version;
- independent reviewer;
- convention/tolerance;
- exact source commit tested;
- test command/CI run;
- evidence status.

Do not require a URL for a pure algebraic derivation, but require a derivation note and an independent check. Do not allow a test to label itself independent without this record.

## 6. Capability oracle acceptance rules

1. **Deterministic arithmetic:** exact rational or independently implemented calculation; include unit and rounding conventions.
2. **Scientific calculations:** independent numerical library or authoritative dataset; include model assumptions and error tolerance.
3. **Optional scientific adapters:** test the installed success path in a pinned optional-dependency job and the missing-dependency path separately.
4. **Statistics:** compare across independent packages only after aligning statistical assumptions and conventions.
5. **Text/language:** annotated corpus, task-specific metric and expert human review; word counts alone are not language quality.
6. **Formal logic:** independent SAT/SMT solver plus bounded exhaustive enumeration.
7. **Humanities/law:** source provenance and expert rubric; do not claim automatic truth validation.
8. **Education:** teacher rubric, inter-rater reliability and learner transfer/retention evidence; LLM judge is supplementary only.
9. **Resource-sensitive tools:** boundary tests plus measured CPU/RSS/output/concurrency and enforced timeout.
10. **No evidence:** retain UNKNOWN; never lower the assurance level to make the matrix appear complete.

## 7. Specific corrections to current architecture records

- “Independently recomputed” in output-validator test names must be described as a secondary in-repository check, not an external independent oracle.
- The 200 regression tests are generated formula fixtures; they are not dummy tests, but they are not independent oracle receipts or topic/learner evaluation.
- The 55-case matrix is a direct execution smoke matrix, not a correctness benchmark.
- The 36 shared tests are fixed-reference and boundary tests without source/version receipts.
- The exact CI run proves these tests passed, not that the expected values were independently sourced.
- Optional Chemistry tests prove success-or-unavailable behavior, not successful execution of missing packages.

## 8. Priority provenance work

| Priority | Area | Required provenance |
|---|---|---|
| P0 | Physics/Math/ICT exact calculations | rational/SMT/SciPy independent receipts and units |
| P0 | Chemistry/Biology | RDKit/Cantera/NCBI reference snapshots and successful adapter job |
| P0 | Geography/Astronomy | PROJ/GeographicLib/JPL exact datum/epoch receipts |
| P0 | Statistics | R/SciPy convention matrix and independent fixtures |
| P1 | Accounting/Business/Political Science | standard/jurisdiction/source statement and tie-rule receipts |
| P1 | Engineering/Electronics | independent FEA/SPICE and material/circuit conventions |
| P1 | Psychology/Health | validated instruments, qualified review and non-diagnostic scope |
| P1 | Bangla/English | curated corpus, annotation protocol and human agreement |
| P1 | History/Law/Philosophy | primary sources and expert review rubric |
| P1 | Arts/Music | W3C/MIDI versioned reference receipts; subjective design review |

## 9. Next batch

**Batch 257 — 58-Capability Oracle Fixture Backlog, Dataset Licensing and Offline Reference Snapshot Plan.**

- Define exact fixture acquisition/creation backlog per capability.
- Check open data and standards licenses before fixture adoption.
- Specify offline snapshots, update cadence, source digests and reproducible refresh.
- Prioritize no-network deterministic CI and free/local oracle tools.
- Documentation-only; no fixtures, dependencies or tests added.

## 10. Source evidence

- tests/test_subject_engine_capability_matrix.py — SHA cb4f2c9dfeade61b1159cb5dc80d9a144aadb279.
- tests/test_cross_discipline_capabilities.py — SHA 79a8b3ed68337082d5e5dd4d40ff1a335ccf3c98.
- tests/test_engine_regression_200.py — SHA 274753439b426dd227dc758f7b29ca58cb1c562c.
- tests/test_engine_metamorphic_properties.py — SHA 95dfd43934b27bc9063c3ad5cf85fdcba05f8caa.
- tests/test_output_validator.py — SHA 449f9c7ca89a47b5302c89bcb9e1c796cbb5dd44.
- tests/test_subject_engine_batch.py — SHA 14be86edcba901e4d551e66210152cdebda64efa.
- tests/test_engine_edge_cases.py — SHA 7fabf9c2abe20ea3f7beef9aa09314d70f868488.
- tests/test_statistics_probability.py — SHA b58480de444770135a6bdb62a794528ab9d13af5.
- CI run 51945077672, unit job 160604096997.

No tests were run. No source, test, dependency, CI, API, database, migration, merge or deployment changes were made.
