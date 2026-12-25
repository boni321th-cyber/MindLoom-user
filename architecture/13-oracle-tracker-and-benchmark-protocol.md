# 13 — Canonical 58-Capability Oracle Tracker & Benchmark Protocol

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** Independent Oracle and Resource Evidence Plan  
**Document ID:** MINDLOOM-ORACLE-BENCHMARK-013  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — tracker defined; no oracle run or benchmark executed  
**Parent documents:** 00 Architecture Plan; 04 Runtime Execution Contract; 05 Claim Verification & Lesson Release; 08 Capability Dependency & Readiness Matrix; 09 Capability Correctness/Dependency/Resource Evidence; 10 Direct Capability Handler Contracts; 11 Shared-Helper Capability Contracts; 12 Subsystem Import/Call-Site/Runtime Audit  
**Repository:** boni321th-cyber/MindLoom-user  
**Branch:** docs/mindloom-architecture-plan  
**Scope:** All 58 declared domain capabilities (27 direct + 31 shared-helper), independent-oracle ownership, fixture requirements, benchmark design, data capture and production evidence gates.  
**Change type:** Documentation only. No application code, dependency, tests, database, merge or deployment changed.

> A test reference is not an oracle. An oracle strategy is not an implemented oracle. A benchmark plan is not a measured resource profile. Every state remains explicit.

---

## 0. Executive summary

This document establishes one canonical tracker for the 58 declared domain capabilities and one reproducible measurement protocol.

### Current evidence state

| Evidence dimension | Current state |
|---|---|
| Declared capability IDs | 58 identified (27 direct + 31 shared) |
| Existing test references | 55 IDs in common execution matrix; 31 shared IDs in cross-discipline test module; one_sample_t_test has a separate direct-engine test |
| Dedicated test gaps in targeted audit | molecule_analysis and chemical_equilibrium |
| Independent oracle implementations | Not established for any of the 58 |
| Independent oracle runs | None established by this audit |
| Target-image dependency probes | Incomplete |
| CPU / wall-time / peak RSS / output bytes | No measurements established for all 58 |
| Concurrency / saturation / cancellation termination | No measurements established |
| Production eligibility | No capability certified by this tracker |

The test-reference counts describe source references from the previous audit, not test execution. No tests or benchmarks were run in this batch.

---

## 1. Oracle evidence model

Every capability must have a durable evidence record with the following states:

- NOT_DESIGNED — no oracle method or reference selected.
- STRATEGY_DEFINED — independent method is documented, but no executable oracle exists.
- IMPLEMENTED_NOT_RUN — executable oracle and fixtures exist, but no reproducible run is recorded.
- RUN_FAILED — the oracle run failed or disagreed with the handler.
- RUN_PASSED — independent oracle comparison passed for a named fixture corpus, tolerance policy, source commit and environment.
- STALE — source handler, dependency version, schema, fixture or tolerance changed after the last passing run.
- BLOCKED — required reference data, licensed asset or independent implementation is unavailable.

A capability can only reach RUN_PASSED for the tested scope. It cannot inherit the status from another capability merely because both use the same helper or library.

### Required oracle record

Each run must capture:
1. capability ID and capability version;
2. handler source path, symbol and source digest;
3. input schema version and fixture corpus digest;
4. oracle implementation name, version, source digest and independent method;
5. reference dataset/source and licence/usage conditions;
6. comparison method and tolerance (exact, absolute, relative, statistical or structural);
7. result count, pass/fail count and mismatches;
8. Python/runtime/dependency versions and OS/container image digest;
9. test command, run timestamp, deterministic seed where applicable;
10. operator/CI identity and immutable artifact location.

The oracle must not call the handler under test to compute expected values. Shared library use is acceptable only when the oracle's algorithm, implementation path and reference source are independent enough to detect handler-specific errors.

---

## 2. Canonical 58-row oracle implementation tracker

All 58 rows begin at STRATEGY_DEFINED only where a concrete independent method is written below; none is IMPLEMENTED_NOT_RUN or RUN_PASSED. Reference URLs, fixture digests and oracle implementation identities remain TO_SELECT until verified and pinned.

| # | Subject | Capability ID | Independent oracle method and required fixtures | Existing test-reference state | Oracle state |
|---:|---|---|---|---|---|
| 1 | Astronomy | kepler_orbital_period | Independently calculate two-body period vectors from SI constants; verify AU/solar-mass conversions and Kepler scaling invariants | Common matrix reference | STRATEGY_DEFINED |
| 2 | Bangla | text_profile | Hand-labelled Bangla corpus covering Unicode normalization, punctuation, combining marks, whitespace, mixed script and token-count definitions | Common matrix reference | STRATEGY_DEFINED |
| 3 | Biology | dna_sequence_analysis | Separate sequence counter/complement implementation; curated DNA vectors; alphabet, complement involution, reverse-complement and GC invariants | Common matrix reference | STRATEGY_DEFINED |
| 4 | Chemistry | molecule_analysis | Curated SMILES/formula/molar-mass references from an independent chemistry source; atom/bond invariants and invalid/sanitization cases | No dedicated capability test found in targeted audit | STRATEGY_DEFINED |
| 5 | Chemistry | reaction_balance | Independent element recount on both sides; curated reactions with unique/multiple solutions; run ChemPy and SymPy fallback as separate solver paths | Common matrix smoke-only reference; no dedicated independent balancing test mapped in the targeted audit | STRATEGY_DEFINED |
| 6 | Chemistry | chemical_equilibrium | Versioned reference equilibrium states/mechanisms; independent element conservation, thermodynamic consistency and solver convergence checks | No dedicated capability test found in targeted audit | STRATEGY_DEFINED |
| 7 | Computer Science | python_static_analysis | Hand-labelled source corpus with rule-by-rule expected findings; compare established static-analysis tools only where rule semantics match; include parser stress corpus | Common matrix reference | STRATEGY_DEFINED |
| 8 | Economics | market_equilibrium | Independent algebraic vectors for linear demand/supply, equilibrium, surplus and limiting cases; dimensional and sign checks | Common matrix reference | STRATEGY_DEFINED |
| 9 | Economics | price_elasticity | Independently compute midpoint/arc elasticity; pin sign, classification thresholds and equal-price rejection | Common matrix reference | STRATEGY_DEFINED |
| 10 | Electronics | ohms_law | Independently solve V=IR for each missing variable; test zero current, negative sign convention and conditional null field schema | Common matrix reference | STRATEGY_DEFINED |
| 11 | English | text_profile | Hand-labelled English corpus for contractions, apostrophes, abbreviations, Unicode punctuation, sentence segmentation and named entities | Common matrix reference | STRATEGY_DEFINED |
| 12 | Geography | great_circle_distance | Trusted geodesic reference vectors (e.g. GeographicLib/PROJ reference calculations); poles, antimeridian, identical and antipodal points | Common matrix reference | STRATEGY_DEFINED |
| 13 | Geography | spherical_polygon_area | Trusted geodesic polygon vectors; orientation, closure, antimeridian, pole enclosure, self-intersection and degenerate ring fixtures | Common matrix reference | STRATEGY_DEFINED |
| 14 | ICT | base_conversion | Independent integer parser/formatter; exhaustive digit/base boundary vectors for bases 2, 8, 10 and 16 | Common matrix reference | STRATEGY_DEFINED |
| 15 | ICT | truth_table | Independent Boolean truth-table implementation; exhaustive operator truth vectors and fixed row count | Common matrix reference | STRATEGY_DEFINED |
| 16 | ICT | boolean_expression_truth_table | Independent parser/evaluator for the supported grammar; exhaustive assignments, precedence, associativity, malformed and nesting cases | Common matrix reference | STRATEGY_DEFINED |
| 17 | Mathematics | linear_equation | Exact rational polynomial fixtures; independent root references, substitution checks and separate CAS cross-check; repeated/complex/no-real-root semantics | Common matrix reference | STRATEGY_DEFINED |
| 18 | Music | midi_pitch_frequency | Independent equal-temperament formula and reference frequency table; MIDI 0/69/127, alternate A4 tuning and note-name boundaries | Common matrix reference | STRATEGY_DEFINED |
| 19 | Physics | projectile_motion | Textbook/reference vectors with unit checks, zero speed, vertical launch, zero height and limiting cases | Common matrix reference | STRATEGY_DEFINED |
| 20 | Physics | linear_kinematics | Independent constant-acceleration vectors; dimensional analysis, zero time, signed acceleration and displacement invariants | Common matrix reference | STRATEGY_DEFINED |
| 21 | Physics | work_and_energy | Independent work and kinetic-energy calculations; angle convention, negative force direction and energy unit fixtures | Common matrix reference | STRATEGY_DEFINED |
| 22 | Statistics | descriptive_statistics | Independent reference datasets and pinned quartile method; tie/mode, variance convention, empty/singleton and high-cardinality cases | Common matrix reference | STRATEGY_DEFINED |
| 23 | Statistics | frequency_table | Independent Counter/reference implementation; relative-frequency sum, stable value semantics and all-unique input | Common matrix reference | STRATEGY_DEFINED |
| 24 | Statistics | pearson_correlation | Independent covariance/correlation implementation and trusted reference vectors; perfect positive/negative, constant and near-constant cases | Common matrix reference | STRATEGY_DEFINED |
| 25 | Statistics | probability_distribution | Independent distribution reference vectors and version-pinned reference tables; parameter domains, tails, quantiles, CDF/PMF/PDF and extreme parameters | Common matrix reference | STRATEGY_DEFINED |
| 26 | Statistics | hypothesis_test | Independent formula/reference vectors and R or other independent statistical package; pin alternative, df, CI and test assumptions | Common matrix reference | STRATEGY_DEFINED |
| 27 | Statistics | one_sample_t_test | Independent one-sample t-test formula and R/reference vectors; sample SD, degrees of freedom, tails, CI and effect-size convention | Separate direct-engine test reference | STRATEGY_DEFINED |
| 28 | Accounting & Finance | financial_ratios | Independent spreadsheet/accounting reference statements; zero-denominator, negative-margin and denominator semantics | Cross-discipline test module reference | STRATEGY_DEFINED |
| 29 | Accounting & Finance | straight_line_depreciation | Hand-calculated cost/residual/useful-life fixtures; salvage boundary, fractional life and unit consistency | Cross-discipline test module reference | STRATEGY_DEFINED |
| 30 | Accounting & Finance | cash_conversion_cycle | Independent DSO/DIO/DPO spreadsheet vectors; period-day conventions, negative CCC and balance edge cases | Cross-discipline test module reference | STRATEGY_DEFINED |
| 31 | Arts & Design | color_contrast | W3C WCAG relative-luminance reference vectors and AA/AAA threshold-boundary tests | Cross-discipline test module reference | STRATEGY_DEFINED |
| 32 | Arts & Design | hsl_color_harmony | Independent RGB↔HSL conversion vectors; hue wrap, grayscale, rounding and hex output boundaries | Cross-discipline test module reference | STRATEGY_DEFINED |
| 33 | Arts & Design | palette_contrast_audit | Independent WCAG contrast calculations across palette fixtures; pass-count and maximum-list invariants | Cross-discipline test module reference | STRATEGY_DEFINED |
| 34 | Business Management | break_even_analysis | Independent algebraic fixtures; zero fixed cost, exact integer and ceiling behavior, contribution boundary | Cross-discipline test module reference | STRATEGY_DEFINED |
| 35 | Business Management | unit_economics | Independent CAC, contribution, geometric-churn LTV and payback calculations; zero churn and zero CAC semantics | Cross-discipline test module reference | STRATEGY_DEFINED |
| 36 | Business Management | discounted_cash_flow | Independent spreadsheet NPV vectors; end-period timing, zero/high discount rate, negative cash flow and 200-period boundary | Cross-discipline test module reference | STRATEGY_DEFINED |
| 37 | Business Management | inventory_turnover | Independent average inventory/turnover/days calculations; zero COGS, zero average inventory and period-day boundary | Cross-discipline test module reference | STRATEGY_DEFINED |
| 38 | Engineering | axial_member_analysis | Dimensional-analysis fixtures; N/mm²↔MPa, GPa conversion, tension/compression, zero force and safety factor | Cross-discipline test module reference | STRATEGY_DEFINED |
| 39 | Engineering | simply_supported_beam_center_load | Textbook Euler-Bernoulli beam reference vectors; N·mm/N·m and GPa/mm⁴ unit conversion; limiting cases | Cross-discipline test module reference | STRATEGY_DEFINED |
| 40 | Engineering | thermal_expansion | Independent ΔL=αLΔT vectors; contraction, zero coefficient, final-length boundary and unit conversion | Cross-discipline test module reference | STRATEGY_DEFINED |
| 41 | Health & Sports Science | session_training_load | Independent duration×RPE fixtures; maximum 500 sessions, boundary RPE/duration and total-overflow cases | Cross-discipline test module reference | STRATEGY_DEFINED |
| 42 | Health & Sports Science | weekly_training_load_summary | Independent seven-day population SD, monotony and strain calculations; constant-load undefined case | Cross-discipline test module reference | STRATEGY_DEFINED |
| 43 | History | chronology_audit | Independent ISO date parsing and stable sort fixtures; duplicate dates, leap days and same-date input order | Cross-discipline test module reference | STRATEGY_DEFINED |
| 44 | History | timeline_interval_analysis | Independent calendar/date library vectors; leap days, exclusive elapsed days and inclusive calendar days | Cross-discipline test module reference | STRATEGY_DEFINED |
| 45 | Law | legal_citation_completeness | Hand-labelled jurisdiction-specific field-presence corpus; negative controls where complete fields still do not establish citation validity | Cross-discipline test module reference | STRATEGY_DEFINED |
| 46 | Law | irac_structure_check | Labelled structural corpus for missing/blank/overlong sections and word counts; explicitly no legal correctness oracle | Cross-discipline test module reference | STRATEGY_DEFINED |
| 47 | Philosophy & Ethics | argument_structure | Labelled structural corpus; controls where premises/conclusion exist but inference is invalid or premises false | Cross-discipline test module reference | STRATEGY_DEFINED |
| 48 | Philosophy & Ethics | propositional_truth_table | Independent Boolean evaluator; exhaustive assignment comparison for every supported operator and grammar boundary | Cross-discipline test module reference | STRATEGY_DEFINED |
| 49 | Philosophy & Ethics | propositional_argument_validity | Independent SAT/truth-table evaluator; exhaustive counterexample and validity comparison for up to eight variables | Cross-discipline test module reference | STRATEGY_DEFINED |
| 50 | Political Science | dhondt_seat_allocation | Independent exact-rational quotient allocator and published fixtures; tie-breaking and total-seat conservation | Cross-discipline test module reference | STRATEGY_DEFINED |
| 51 | Political Science | largest_remainder_allocation | Independent Hamilton allocator; quota/remainder invariants, seat conservation and tie-breaking | Cross-discipline test module reference | STRATEGY_DEFINED |
| 52 | Political Science | voter_turnout | Exact integer arithmetic fixtures; zero turnout, invalid-ballot constraints and count conservation | Cross-discipline test module reference | STRATEGY_DEFINED |
| 53 | Psychology | likert_scale_score | Independent reverse-scoring and missing-data vectors; scale bounds and item-total invariants | Cross-discipline test module reference | STRATEGY_DEFINED |
| 54 | Psychology | cronbach_alpha | Independent sample-variance and alpha calculations; matrix shape, constant-total-score and high-cell-count cases | Cross-discipline test module reference | STRATEGY_DEFINED |
| 55 | Psychology | z_score_standardization | Independent population mean/SD vectors; mean-zero, SD-one and zero-variance invariants | Cross-discipline test module reference | STRATEGY_DEFINED |
| 56 | Sociology & Anthropology | categorical_crosstab | Independent sparse contingency-table implementation; row/column totals, percentages and high-cardinality product stress cases | Cross-discipline test module reference | STRATEGY_DEFINED |
| 57 | Sociology & Anthropology | shannon_diversity | Independent entropy calculation; zero categories, normalized proportions and effective-category invariants | Cross-discipline test module reference | STRATEGY_DEFINED |
| 58 | Sociology & Anthropology | gini_coefficient | Independent sorted-value Gini references; equal, zero-containing, single-dominant and scale-invariance cases | Cross-discipline test module reference | STRATEGY_DEFINED |

### 2.1 Oracle source-selection rules

- Do not use the same handler implementation as the expected-value generator.
- If the production handler uses SciPy, prefer independent formulas/reference vectors or R for core statistical checks; a second SciPy wrapper is not independent.
- If the production handler uses RDKit, do not use RDKit itself as the sole chemistry oracle.
- If the production handler uses SymPy, use exact hand-derived rational fixtures and an independent CAS/reference source for cross-checking.
- If the handler is structural (IRAC, legal citation completeness, argument structure), the oracle validates only the promised structural contract; it must not invent a factual correctness guarantee.
- Human-labelled language fixtures require reviewer identity, annotation guide, adjudication record and corpus version.
- All external datasets and model assets require licence, attribution and redistribution review.

---

## 3. Test-reference reconciliation

The previous source audit established:
- 55 distinct domain capability IDs are referenced in tests/test_subject_engine_capability_matrix.py;
- all 31 shared-helper IDs are referenced in tests/test_cross_discipline_capabilities.py;
- one_sample_t_test has a separate direct-engine test in tests/test_subject_engine_batch.py;
- molecule_analysis and chemical_equilibrium had no dedicated capability test in the targeted audit.

This does not establish:
- tests passed on the current branch;
- tests ran against the current Render image;
- tests use independent expected values;
- tests cover maximum-valid or pathological-valid inputs;
- tests validate output bytes, peak RSS or cancellation;
- tests establish a deployed dependency.

Every tracker row must later link to exact test function names and test source digests. The current reference state is a navigation hint only.

---

## 4. Benchmark protocol

### 4.1 Benchmark objectives

For each capability, determine:
- cold import and first-use cost;
- dependency initialization cost;
- warm handler wall time and process CPU;
- peak RSS and incremental memory;
- input bytes, item counts, nested cardinality and output bytes;
- throughput and latency under bounded concurrency;
- failure behavior for invalid/oversized inputs;
- cancellation request-to-process-termination latency;
- cache growth and cleanup behavior where caching exists.

Do not derive production limits from local laptop measurements. The final benchmark must run on the exact target runtime or a resource-equivalent, version-pinned container.

### 4.2 Required test profiles

| Profile | Purpose | Input selection |
|---|---|---|
| P0 smoke | Verify callable, valid output contract and basic oracle match | Small curated reference vector |
| P1 representative | Measure ordinary learner requests | Realistic, curated, non-placeholder inputs |
| P2 boundary-valid | Measure largest accepted input dimensions | Maximum schema-valid values for every dimension |
| P3 pathological-valid | Expose worst-case behavior inside current accepted schema | High cardinality, unique values, deep nesting, extreme-but-valid magnitudes |
| P4 invalid-near-boundary | Confirm fail-closed validation before expensive work | One-over-limit size, wrong types, nullability mismatch, malformed syntax |
| P5 cold-start | Measure import, model load and cache miss | Fresh process and empty cache |
| P6 warm | Measure steady-state path | Repeated identical and varied inputs |
| P7 concurrency | Find saturation and cross-request interference | Exploratory concurrency sweep, not a production limit |
| P8 cancellation | Prove deadline and hard termination | Deliberately slow native/parser/provider task |
| P9 recovery | Prove restart/retry/idempotency | Kill worker, restart process, duplicate request and stale job |
| P10 output-amplification | Bound serialization and response memory | Maximum unique categories, long arrays and generated audio/doc output |

All stress fixtures must be explicitly labelled as stress inputs. They must not be presented as educational examples or as factual test data.

### 4.3 Concurrency sweep

Run a staged sweep such as 1, 2, 4, 8 and 16 concurrent requests where the target environment permits it. These are measurement points only, not declared service limits.

At each point record:
- completed requests per second;
- p50/p95/p99 wall latency;
- CPU utilization and CPU seconds/request;
- peak and per-worker RSS;
- queue wait time;
- timeout/error rate;
- cancellation termination success;
- API health/latency while the workload is active.

Stop escalation if the environment becomes unstable; record the exact stop condition. Do not infer capacity beyond the highest tested stable point.

### 4.4 Repetition and statistical reporting

- Keep cold-start and warm-run results separate.
- Record at least 30 warm repetitions for exploratory median/p95 characterization.
- Use 100 or more observations before reporting a p99 percentile as meaningful.
- Preserve raw observations; do not report only averages.
- Report median, p50, p95, p99, minimum, maximum and sample count.
- Record outliers and GC/process restarts rather than silently dropping them.
- Pin random seeds for generated stress fixtures; preserve fixture digests.

### 4.5 Resource measurement

Capture at minimum:
- wall time: monotonic high-resolution timer;
- process CPU user/system time;
- peak RSS and current RSS;
- input bytes and decoded item/cell/token counts;
- output serialized bytes and base64 expansion where applicable;
- worker/process count and thread count;
- dependency import time and model-load time;
- cache bytes before/after;
- timeout and hard-kill confirmation.

Use OS/container-level memory and CPU controls as the authority. Python-level cancellation or a Future timeout is not proof that native code stopped.

### 4.6 Target environment record

Every benchmark must pin:
- Git commit SHA and handler source digest;
- Python version (Render blueprint currently requests Python 3.12.0);
- OS, architecture, container image digest;
- CPU quota and memory limit from the actual runtime;
- installed dependency lock and native library versions;
- environment variables relevant to limits;
- storage type, available disk and cache directory;
- worker/process topology;
- network/provider configuration for external I/O tests.

The current Render blueprint's plan label is not a complete CPU/RAM quota record. Read the actual deployed environment before setting budgets.

---

## 5. Canonical benchmark result schema

One result record per capability × fixture profile × concurrency level × repetition:

| Field | Meaning |
|---|---|
| run_id | Immutable benchmark run identifier |
| benchmark_suite_version | Version of the harness and protocol |
| repository_commit | Exact source commit |
| handler_source_sha256 | Exact handler implementation digest |
| capability_id / capability_version | Namespaced capability identity |
| schema_version | Input/output contract version |
| oracle_id / oracle_version | Independent expected-value source |
| fixture_id / fixture_sha256 | Exact input fixture |
| profile | P0..P10 profile label |
| runtime_image_digest | Exact container/image |
| python_version | Exact Python runtime |
| dependency_lock_digest | Exact dependency set |
| cpu_quota / memory_limit_bytes | Actual OS/container limits |
| concurrency | Simultaneous in-flight requests |
| repetition_index | Raw sample number |
| cold_or_warm | Import/cache/model state |
| input_bytes | Serialized input bytes |
| input_cardinality | Operation-specific counts (items, rows, groups, vertices, tokens, etc.) |
| output_bytes | Serialized response bytes |
| wall_time_ns | End-to-end handler time |
| cpu_user_ns / cpu_system_ns | Process CPU consumption |
| peak_rss_bytes | Process or worker peak RSS |
| queue_wait_ns | Queue/admission delay, if applicable |
| import_time_ns | Lazy import/dependency startup |
| model_load_time_ns | Model/mechanism load time, if applicable |
| cache_bytes_before / after | Cache growth |
| oracle_status | PASS / FAIL / NOT_APPLICABLE / BLOCKED |
| result_hash | Hash of normalized output |
| error_class | Stable error category |
| timed_out | Whether deadline was reached |
| process_terminated | Whether work actually stopped |
| notes | Outlier, platform or fixture annotations |

Raw samples must be stored as immutable artifacts with the run manifest. A summarized table without raw data is insufficient evidence.

---

## 6. Capability-specific benchmark dimensions

| Capability family | Normal/boundary dimensions | Pathological-valid dimensions | Output and special checks |
|---|---|---|---|
| Scalar formulas | min/typical/max domain values | extreme finite magnitudes, overflow-adjacent values | output finiteness, unit correctness |
| Text profiles | short, medium, 20k chars | repeated tokens, punctuation-heavy, mixed scripts | token/entity count and output bytes |
| DNA | short, medium, 2M bases | all-N, alternating bases, max length | multiple full-length output strings and peak RSS |
| RDKit molecule | simple, medium, max 10k-char SMILES | ring-heavy/branched structures and invalid syntax | atom/bond count, native crash and cancellation |
| Reaction balance | simple equations, 24 species | max nesting/multipliers, large nullspace matrices | coefficient growth, exact element recount |
| Cantera | each allowlisted mechanism and typical T/P | worst supported composition/mechanism states | cold load, equilibrium iterations, convergence, RSS |
| Python AST | small, 100k-char and 20k-node inputs | deep nesting, long chains, malformed parser stress | parser process kill, AST memory and output cap |
| Geography | ordinary routes/polygons | 10k vertices, near-degenerate and adversarial topology | latency, memory, antimeridian semantics |
| Statistics | ordinary and 100k lists where accepted | max groups × max samples, unique values, extreme distribution parameters | aggregate input/output bytes and SciPy version |
| Logic | small formulas | 500-char expression, 8 variables, max premises | <=256 rows per truth table and bounded counterexamples |
| Crosstab | low-cardinality and typical records | 10k records with high unique row/column categories | enforce R×C cap before allocation |
| Cronbach alpha | small matrix | 10k×200 maximum dimensions | aggregate cell cap, RSS, response item variances |
| D'Hondt | typical party/seat counts | 100 parties × 10k seats and large vote integers | about 1m quotient comparisons, 10k-row output |
| Gini | small and medium arrays | 100k sorted/reverse/random/duplicate values | sorting CPU and peak RSS |
| Documents | small/typical PDF/DOCX | 50MiB PDF, 1k pages, high decompression and XML cases | extracted chars, chunk count, output/database bytes |
| OCR | representative Bangla/English scanned pages | dense pages, large images, malformed image streams | per-page timeout, OCR worker RSS and output chars |
| Voice | short and 12k-char narration | cache miss, long chunking, provider delay, concurrent identical/different text | audio bytes before base64, base64 response size, orphaned thread count |
| Graph/diagram | simple function/topic | max expression, parser adversarial cases, max graph nodes/edges | SymPy parser isolation, output size, cold import |
| Rendering | small lesson and diagram | maximum step count/text/diagram payload | DOM node count, browser memory, frame latency and keyboard access |

---

## 7. Admission decisions after benchmarks

Do not assign classes A–E until the required measurements exist.

After the benchmark:
1. set a proposed per-capability input/output schema and resource envelope;
2. assign the execution class using observed CPU/RSS/latency and failure behavior;
3. choose in-process, bounded thread, killable process, isolated worker or external I/O boundary;
4. enforce admission before handler execution;
5. verify cancellation with process termination evidence;
6. set concurrency caps below the measured saturation point with documented safety margin;
7. add overload behavior, queue bounds, retry policy and kill switch;
8. run shadow/canary tests;
9. promote one capability at a time only after oracle, dependency and resource gates pass.

The benchmark protocol does not authorize implementation. Numeric budgets remain unset until the target environment is measured.

---

## 8. Immediate blockers carried forward

P0:
- crosstab dense matrix product cap;
- Python AST parser process isolation;
- English spaCy model allowlist/preload/memory policy;
- Chemistry native and solver process boundary;
- voice inner-thread termination and global concurrency cap;
- output-byte limits before expensive serialization;
- real registry-derived capability health.

P1:
- Cronbach aggregate-cell cap;
- D'Hondt/Gini/numeric collection budgets;
- document parser and OCR worker boundary;
- persistent shared knowledge storage;
- trusted review authorization and provenance;
- SymPy parse_expr adversarial review;
- cache quota/eviction for voice and diagram artifacts.

P2:
- full oracle corpus and human-labelled language data;
- reproducible target-image benchmark runs;
- browser/device accessibility and voice alignment validation;
- per-capability production eligibility review.

---

## 9. Audit limitations and next batch

This batch created a tracker and benchmark protocol only. It did not:
- implement any oracle;
- add or execute tests;
- run benchmarks;
- assign CPU/RSS/latency limits;
- modify runtime admission code;
- install dependencies or configure workers;
- approve any capability for production.

**Next batch:** perform a targeted second-pass reconciliation of all 58 rows against exact test function names, test fixture quality and independent-oracle status. Then turn the benchmark schema into a reviewable data dictionary and map each capability to the exact benchmark profiles it requires. Implementation of the harness remains a separate authorization gate.

**Current conclusion:** the 58-capability oracle and benchmark plan is now explicit, but all 58 oracle statuses remain unimplemented/unrun and all resource profiles remain unmeasured. No production eligibility claim is justified.
