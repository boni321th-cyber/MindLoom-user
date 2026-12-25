# Supplemental Appendix — 58-Capability Handler Contract Inventory

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Document ID:** MINDLOOM-58-HANDLER-INVENTORY-APPENDIX  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — source-grounded partial inventory  
**Scope:** exact handler-level input/output contracts, source bounds, dependencies, test evidence and unresolved resource/correctness gaps for the 58 domain/shared capabilities.  
**Progress:** 58/58 capability IDs audited in this appendix (27 direct Subject Engine + all 31 shared helpers).  
**Change type:** Documentation only. No application code, test, dependency, database, merge or deployment changed.

---

## 0. Inventory rules

This appendix distinguishes:
- declared required fields in CapabilitySpec;
- fields actually read by the handler, including optional/default fields;
- runtime type/range/complexity validation;
- output keys returned by the handler;
- test references vs tests with expected values;
- independent oracle evidence;
- source-level bounds vs measured CPU/RSS/latency.

A required-field declaration is not a typed schema. A test that asserts success is not an independent correctness oracle. A package import is not proof of target deployment readiness.

---

## 1. Mathematics, Physics and Statistics — 10/58

### 1.1 Mathematics — linear_equation

**Source**
- [mathematics_engine.py](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/src/engines/mathematics_engine.py#L11-L45)
- [symbolic_math_executor.py](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/src/engines/symbolic_math_executor.py#L1-L108)
- [test_symbolic_math_executor.py](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/tests/test_symbolic_math_executor.py#L1-L41)

**Handler mapping**
- Capability ID: mathematics:linear_equation.
- Handler: MathematicsEngine → _solve → SymbolicMathExecutor.solve.
- Required field: equation.
- Input must be text; exactly one equals sign.
- Bounds: 160 characters; 128 combined AST nodes; polynomial degree 1–4; absolute numeric literal <= 1e9; integer exponents only, absolute exponent <=4; variable x only; variable negative exponents rejected.
- No explicit AST depth bound; RecursionError is caught.
- No measured SymPy solve time/RSS bound.

**Output**
- ok, equation, degree, standard_form, solutions, verified_solutions, verification, method, solver_status, scope.
- Each verified solution contains exact and decimal strings.
- Root count is bounded by degree <=4.

**Dependency**
- SymPy is imported at module import through mathematics_engine.py → symbolic_math_executor.py.
- Importing MathematicsEngine eagerly imports SymPy; this is not demand-loaded at handler invocation.
- Substitution verification uses the same CAS that solved the equation.

**Tests**
- Six focused tests cover a quadratic with expected roots 1/2 and 2, Unicode superscript, a linear root -2, rejection of function calls/other variables, degree/identity rejection and equation-count validation.
- These are useful fixed fixtures, but no separate CAS or independent rational-root oracle is used.
- “Verified solutions” means internal substitution verification, not independent oracle verification.

**Gaps**
- No Pydantic input/output model.
- No explicit output schema.
- No AST depth limit.
- Eager SymPy import.
- No target-runtime resource measurements or hard execution boundary.

**Provisional runtime class:** B, pending benchmark and depth policy.

---

### 1.2 Physics — projectile_motion

**Source**
- [physics_engine.py](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/src/engines/physics_engine.py#L8-L26)
- [test_subject_engine_capability_matrix.py](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/tests/test_subject_engine_capability_matrix.py#L25-L75)

**Handler mapping**
- Capability ID: physics:projectile_motion.
- Handler: PhysicsEngine → _projectile.
- Required fields: speed_m_s, angle_deg.
- Optional defaults: gravity_m_s2=9.80665; initial_height_m=0.0.
- Rejects bool; converts to float; requires finite values.
- Bounds: speed >=0; gravity >0; height >=0; angle in [0,90] degrees.
- No upper magnitude limits.
- Model assumption: ideal projectile, no air resistance, flat landing surface.

**Output**
- ok, model, horizontal_velocity_m_s, vertical_velocity_m_s, flight_time_s, horizontal_range_m, maximum_height_m, gravity_m_s2.

**Dependency**
- Python standard-library math only.

**Tests**
- Common capability matrix includes one 20 m/s, 45° case and asserts successful execution.
- No dedicated expected-output or independent projectile oracle test was found in the inspected set.

**Gaps**
- No input/output schema or maximum magnitudes.
- No independent expected vectors for range, flight time, maximum height or angle boundaries.
- No measured CPU/RSS. Calculation is O(1), but extreme magnitudes can overflow.

**Provisional runtime class:** A only after bounds and independent fixtures.

---

### 1.3 Physics — linear_kinematics

**Source**
- [physics_engine.py](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/src/engines/physics_engine.py#L27-L50)
- [test_subject_engine_capability_matrix.py](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/tests/test_subject_engine_capability_matrix.py#L25-L75)
- Detailed vertical slice: [Runtime Validation Gap Audit](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/architecture/33-linear-kinematics-runtime-validation-gap-audit.md) and [Canonical Contract Baseline](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/architecture/40-linear-kinematics-canonical-contract-baseline.md).

**Handler mapping**
- Capability ID: physics:linear_kinematics.
- Handler: PhysicsEngine → _kinematics.
- Required fields: initial_velocity_m_s, acceleration_m_s2, time_s.
- Rejects bool; converts to float; requires finite values; time >=0.
- No upper magnitude or positive-time lower bounds.
- Derived final velocity, displacement and average velocity must be finite.
- Assumption: one-dimensional constant acceleration.

**Output**
- ok, initial_velocity_m_s, acceleration_m_s2, time_s, final_velocity_m_s, displacement_m, average_velocity_m_s, equations, assumption.
- average_velocity_m_s is null when time_s=0.

**Dependency**
- Python standard-library math only.

**Tests**
- Common matrix asserts successful execution for u=2, a=3, t=4.
- No dedicated physics expected-value suite was found in the inspected tests.
- The vertical-slice audit identified same-formula internal recomputation, incomplete output validation and fixed 1e-9 tolerance. The canonical baseline defines the required Fraction/Decimal oracle and release contract.

**Gaps**
- No current Pydantic input/output model in source.
- No approved magnitude bounds; underflow and large integer-to-float precision loss remain possible.
- Existing validator does not validate every output field before display.
- No repository independent oracle suite or target runtime benchmark.

**Provisional runtime class:** A only after bounds, full schema and oracle gates.

---

### 1.4 Physics — work_and_energy

**Source**
- [physics_engine.py](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/src/engines/physics_engine.py#L52-L72)
- [test_subject_engine_capability_matrix.py](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/tests/test_subject_engine_capability_matrix.py#L25-L75)

**Handler mapping**
- Capability ID: physics:work_and_energy.
- Handler: PhysicsEngine → _work_energy.
- Required fields: force_n, displacement_m, mass_kg, speed_m_s.
- Optional angle_deg defaults to 0.0.
- Rejects bool; converts to float; requires finite values.
- Bounds: displacement >=0; mass >0; speed >=0.
- Force may be signed; angle is any finite number; no upper magnitude limits.

**Output**
- ok, work_j, kinetic_energy_j, work_angle_deg, assumptions.

**Dependency**
- Python standard-library math only.

**Tests**
- Common matrix includes one example and checks only ok=true.
- No dedicated expected-value or independent work/energy oracle test was found.

**Gaps**
- No typed input/output schema.
- No upper magnitude limits or unit evidence receipt.
- No independent tests for negative work, 90° force angle, negative force or overflow.
- Assumption is free text, not a versioned assumption ID.

**Provisional runtime class:** A after bounds, dimensional checks and independent fixtures.

---

### 1.5 Statistics — shared numeric-list contract

**Source**
- [statistics_engine.py](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/src/engines/statistics_engine.py#L12-L30)
- [statistics_engine.py](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/src/engines/statistics_engine.py#L309-L311)

Shared helper:
- accepts list or tuple;
- minimum defaults to 1; maximum defaults to 100,000;
- rejects bool elements;
- converts each value to float;
- rejects non-finite values.

Gaps:
- numeric strings are accepted by float conversion;
- integer precision can be lost on float conversion;
- max=100,000 applies per list, not necessarily to aggregate multi-group payloads;
- no total request element count or output-byte cap is enforced here.

---

### 1.6 Statistics — descriptive_statistics

**Source**
- [statistics_engine.py](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/src/engines/statistics_engine.py#L32-L62)
- [test_subject_engine_capability_matrix.py](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/tests/test_subject_engine_capability_matrix.py#L25-L75)

**Handler mapping**
- Capability ID: statistics:descriptive_statistics.
- Handler: StatisticsEngine → _describe.
- Required field: values.
- Input: numeric list/tuple, 1–100,000 elements, finite after float conversion.

**Output**
- ok, n, mean, median, modes, minimum, maximum, range, first_quartile, third_quartile, interquartile_range, population_variance, population_stddev, sample_variance, sample_stddev, quartile_method.
- For n=1, sample variance/stddev are null.
- Quartiles use linear interpolation at (n-1)*p.

**Complexity**
- Sorting O(n log n), memory O(n).
- Builds a squared-deviation list and sorted copy.
- Modes may contain up to n unique values; output may grow O(n).

**Tests**
- Common matrix checks only successful execution.
- No dedicated expected mean/variance/quartile/mode oracle tests were found in the inspected set.

**Gaps**
- Quartile convention is hard-coded.
- No independent reference fixtures.
- No output-row or serialized-byte cap.
- Numeric string coercion remains accepted.

**Provisional runtime class:** B; total array/output-byte budget and oracle tests required.

---

### 1.7 Statistics — frequency_table

**Source**
- [statistics_engine.py](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/src/engines/statistics_engine.py#L64-L77)
- [test_subject_engine_capability_matrix.py](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/tests/test_subject_engine_capability_matrix.py#L25-L75)

**Handler mapping**
- Capability ID: statistics:frequency_table.
- Handler: StatisticsEngine → _frequency.
- Required field: values.
- Input: numeric list/tuple, 1–100,000 elements.

**Output**
- ok, total, table.
- Each row: value, frequency, relative_frequency.

**Complexity**
- Counter construction O(n) expected.
- Sorting distinct values O(k log k), k<=n.
- Output rows can reach 100,000; no distinct-value/output cap.

**Tests**
- Common matrix checks only ok=true.
- No dedicated frequency count/relative-frequency expected-value suite was found.

**Gaps**
- High-cardinality input can create a very large output.
- Float equality determines categories; no decimal precision/binning policy.
- No typed schema, output-byte cap or independent oracle.

**Provisional runtime class:** B; enforce category/output-size limits and define numeric grouping semantics.

---

### 1.8 Statistics — pearson_correlation

**Source**
- [statistics_engine.py](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/src/engines/statistics_engine.py#L79-L105)
- [test_subject_engine_capability_matrix.py](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/tests/test_subject_engine_capability_matrix.py#L25-L75)

**Handler mapping**
- Capability ID: statistics:pearson_correlation.
- Handler: StatisticsEngine → _correlation.
- Required fields: x, y.
- Each list: 2–100,000 elements; finite after float conversion.
- Requires equal lengths.
- Rejects constant x or y.
- Clamps coefficient to [-1,1] after calculation.

**Output**
- ok, n, pearson_r, population_covariance, interpretation_limit.

**Complexity**
- O(n) time and O(n) additional memory.

**Tests**
- Common matrix checks only ok=true.
- No dedicated expected correlation/covariance vectors or independent package comparison found.

**Gaps**
- No numeric conditioning tests for large offsets/small variance.
- No independent oracle suite.
- No magnitude bounds or typed schema.

**Provisional runtime class:** B; independent reference vectors and conditioning tests required.

---

### 1.9 Statistics — one_sample_t_test

**Source**
- [statistics_engine.py](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/src/engines/statistics_engine.py#L107-L157)
- [test_subject_engine_batch.py](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/tests/test_subject_engine_batch.py#L216-L229)

**Handler mapping**
- Capability ID: statistics:one_sample_t_test.
- Handler: StatisticsEngine → _one_sample_t_test.
- Required fields: values, population_mean.
- Values: 2–100,000 finite numbers; bool values rejected.
- population_mean rejects bool and must be finite after float conversion.
- alternative: two-sided, less or greater; default two-sided.
- confidence_level default 0.95; must satisfy 0.5 < level < 1.
- SciPy imported lazily.

**Output**
- ok, test, n, sample_mean, null_hypothesis_mean, t_statistic, degrees_of_freedom, p_value, alternative, confidence_level, confidence_interval, cohens_d, interpretation_limit, tool, tool_version.

**Tests**
- Dedicated test checks successful SciPy execution, tool label, df, p-value range and interpretation warning.
- It does not compare statistic/p-value/CI/effect size against an independent oracle.

**Gaps**
- Duplicates one_sample_t behavior inside hypothesis_test.
- No independent oracle fixture.
- Numeric strings are accepted for population_mean; bool is rejected.
- No upper sample magnitude or total input byte cap.

**Provisional runtime class:** B; independent t-distribution reference vectors and duplicate policy required.

---

### 1.10 Statistics — probability_distribution

**Source**
- [statistics_engine.py](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/src/engines/statistics_engine.py#L159-L307)
- [test_statistics_probability.py](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/tests/test_statistics_probability.py#L1-L75)

**Handler mapping**
- Capability ID: statistics:probability_distribution.
- Handler: StatisticsEngine → _probability_distribution.
- Required fields: distribution, parameters, operation.
- SciPy imported lazily.
- Distribution allowlist: bernoulli, binom, geom, poisson, hypergeom, nbinom, uniform, norm, expon, gamma, beta, lognorm, weibull_min, chi2, t, f.
- Operations: pdf, pmf, logpdf, logpmf, cdf, sf, ppf, isf, stats, interval.
- Parameters are allowlisted per distribution plus loc/scale.
- Numeric parameter bools rejected; values converted to float and finite checked.
- Integer parameters n/M/N must be integer-valued; lower bound varies by distribution.
- p range differs for Bernoulli/binomial vs geometric/negative-binomial.
- scale >0; hypergeometric population relationships checked.
- x/q scalar or list/tuple, 1–10,000 elements; q must be [0,1].
- Discrete CDF/SF floors fractional x.
- pdf/logpdf aliases to pmf/logpmf for discrete distributions.

**Output**
- Common: ok, distribution, kind, operation, input, value, parameters, tool, note.
- stats returns moments.
- interval returns confidence_level and low/high.
- Non-finite/infinite result values become null through _json_number.

**Complexity/resource**
- Vector argument count <=10,000.
- Distribution parameter magnitudes have no general upper bound.
- Integer parameters such as binomial n can be extremely large.
- No execution timeout, output-byte cap or CPU/RSS benchmark.

**Tests**
- Dedicated tests cover all 16 distribution names at least once.
- Tests cover PDF/PMF/CDF/SF/PPF, moments, interval, vector input, discrete pdf alias and several parameter/domain errors.
- Known expected values are asserted for normal PDF/CDF/SF/PPF, binomial PMF/mean and normal interval.
- Useful fixed fixtures, but not a full independent oracle matrix for every distribution/operation/boundary.

**Gaps**
- No upper bounds for integer distribution parameters.
- No parameter magnitude/conditioning limits.
- No independent oracle for all distribution/operation pairs.
- Nullable boundary semantics are not versioned.
- Numeric strings are accepted through float conversion.
- interval accepts 0<confidence_level<1, while t-test paths require 0.5<level<1.
- Target-image SciPy readiness is not proven by lazy import.

**Provisional runtime class:** B, pending strict bounds, per-distribution fixtures and target-image readiness.

---

### 1.11 Statistics — hypothesis_test

**Source**
- [statistics_engine.py](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/src/engines/statistics_engine.py#L313-L466)
- [test_statistics_probability.py](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/tests/test_statistics_probability.py#L77-L127)

**Handler mapping**
- Capability ID: statistics:hypothesis_test.
- Handler: StatisticsEngine → _hypothesis_test.
- Declared required field: test only; remaining fields are conditional by test family.
- SciPy imported lazily.
- Supported tests: one_sample_t, independent_t, paired_t, mann_whitney, wilcoxon, one_way_anova, kruskal_wallis, shapiro_wilk, chi_square_gof, chi_square_independence, fisher_exact, binomial_exact.
- Alternative: two-sided, less, greater; directional alternatives restricted to an explicit allowlist.
- Numeric samples generally 2–100,000.
- Shapiro-Wilk: 3–5,000.
- ANOVA/Kruskal: 2–100 groups, each independently up to 100,000 values. No aggregate element cap: source-level maximum is 10,000,000 observations.
- Chi-square independence: 2–100 rows, each 2–100 columns; nonnegative integer-valued counts.
- Fisher exact: 2x2 table; nonnegative integer-valued counts; no explicit upper count bound.
- Binomial exact: trials>=1 and 0<=successes<=trials; Python ints, not bool; no upper trials bound.
- Chi-square GOF: observed nonnegative integer counts, expected positive; totals match within fixed 1e-8 absolute/relative tolerance.
- equal_var and correction must be booleans.
- t-test confidence_level: 0.5<level<1.

**Output**
- Common: ok, test, statistic-specific key, p_value, alternative, sample_sizes, interpretation, tool, tool_version.
- Optional: degrees_of_freedom, confidence_level, confidence_interval.
- p_value must be finite and within [0,1].

**Tests**
- Dedicated tests exercise all 12 test families.
- Shared assertion checks success, p-value range and interpretation warning.
- Three alternatives are tested for one-sample t.
- Several invalid input cases are tested.
- No broad independent expected-statistic/p-value/CI oracle vectors were found in the inspected test file.

**Source-level risks**
- hypothesis_test(one_sample_t) converts population_mean with float() but does not explicitly reject bool; True can become 1.0. The separate one_sample_t_test handler rejects bool.
- binomial_exact null_probability converts with float() and does not explicitly reject bool; True can become 1.0.
- Group count/per-group maximum permit 10 million total values; no aggregate input bound.
- Fisher exact counts and binomial trials have no upper bounds.
- Numeric strings may be coerced in sample lists.
- one_sample_t is duplicated by one_sample_t_test with overlapping behavior and different output shape.
- No multiple-comparison adjustment or effect-size output for most tests; interpretation warns about multiplicity and practical significance.
- No CPU/RSS/timeout measurements.

**Provisional runtime class:** B/C pending aggregate caps, SciPy readiness, independent oracle coverage and measured resources.

---

## 2. Cross-capability findings from the first 10/58

### 2.1 No typed input/output contracts

CapabilitySpec declares required field names. Type, unit, optional/default, range and output constraints live inside handlers. These ten capabilities have no single machine-readable input/output schema in source.

### 2.2 Handler limits are not public API limits

Some handlers permit 100,000 numeric values, while the ordinary lesson request limits the question to 6,000 characters. These are different boundaries:
- handler maximum is an internal payload limit;
- public API request/route limit is separate;
- natural-language routing may not express a 100,000-value dataset in one lesson request.

Do not claim that a handler's 100,000-item limit is a public dataset-upload feature. Large datasets need a separate ingestion contract and byte budget.

### 2.3 Numeric coercion inconsistency

- Physics rejects bool but converts strings with float().
- Statistics numeric-list helpers reject bool but accept numeric strings.
- one_sample_t_test rejects bool population_mean.
- hypothesis_test(one_sample_t) does not explicitly reject bool population_mean.
- probability_distribution rejects bool parameters but accepts numeric strings.

Canonical Pydantic strict models should normalize these differences before handler execution.

### 2.4 Duplicate statistical capability surface

one_sample_t_test and hypothesis_test(test="one_sample_t") overlap. Choose one canonical implementation and retain a compatibility adapter only if necessary.

### 2.5 Correctness/test evidence

- Physics: only generic success tests found for the three direct capabilities.
- Mathematics: six fixed-root/invalid-input tests, but no independent CAS oracle.
- Statistics: probability tests include several fixed expected values; hypothesis tests mainly assert success and p-value range; descriptive/frequency/correlation lack dedicated expected-value tests in the inspected set.
- No tests were run during this source audit.

### 2.6 Resource admission gaps

No measured CPU/RSS/p50/p95/p99/cold/warm/concurrent/cancellation evidence was found for these ten capabilities.

Highest source-level risks:
1. Hypothesis group payload: up to 10 million observations by current nested maxima.
2. Frequency table/descriptive modes: output may grow to 100,000 rows/values.
3. Probability distribution: large integer parameters are unbounded.
4. Physics: no upper magnitude bounds; overflow checks exist, underflow/precision policy does not.
5. Symbolic math: no explicit AST depth bound and eager SymPy import.

---

## 3. First-slice priorities

1. Create canonical Pydantic input/output models for these ten capabilities.
2. Reconcile one_sample_t_test and hypothesis_test(one_sample_t).
3. Add aggregate item and output-byte caps to statistics handlers.
4. Add explicit integer/parameter magnitude bounds to probability/hypothesis capabilities.
5. Add Physics magnitude/time bounds and independent reference vectors.
6. Lazy-load SymPy only when linear_equation is admitted.
7. Add independent math root fixtures or a second exact rational solver for oracle checks.
8. Add independent statistical reference vectors for each supported family/operation/boundary.
9. Capture target-image readiness for SymPy/SciPy.
10. Benchmark only after bounds are approved.

Do not assign final A–E execution classes from source inspection alone. Provisional classes require measured resource evidence.

---

## 4. Remaining 48 capabilities

This appendix is incremental. Next audits should cover the remaining direct Subject Engine capabilities and all 31 shared-helper capabilities, with exact handler symbols, input/output keys, coercion, constraints, optional defaults, dependencies, tests and resource risks.

No capability is production-ready merely because it is registered, executes successfully or has a test reference.


---

## 5. Remaining direct Subject Engine capabilities — 17/58

### 5.1 Astronomy — kepler_orbital_period

**Source:** [astronomy_engine.py](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/src/engines/astronomy_engine.py#L8-L39)

- Handler: AstronomyEngine → _kepler_period.
- Required fields: semi_major_axis_au, central_mass_solar.
- Both reject bool; convert to float; must be finite and >0.
- No upper magnitude bounds.
- Formula: Newtonian two-body Kepler period using fixed AU, G and solar-mass constants.
- Output: ok, orbital_period_seconds, orbital_period_days, orbital_period_years, model.
- Overflow/non-finite period returns invalid input error.
- Dependency: standard-library math.
- Tests: only common capability-matrix success case found; no expected period vector.
- Oracle: independently calculate known two-body vectors using a separate high-precision formula/reference table.
- Risk: extreme values may overflow/underflow; no physical-domain upper bounds or explicit orbit-validity check beyond positive semi-major axis/mass.

### 5.2 Bangla — text_profile

**Source:** [bangla_engine.py](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/src/engines/bangla_engine.py#L7-L28)

- Handler: BanglaEngine → _text_profile.
- Required field: text.
- Input must be non-empty string, <=20,000 characters.
- Tokenization: contiguous characters in Unicode Bengali block U+0980–U+09FF.
- Sentence splitting: Bengali danda, exclamation and question punctuation.
- Output: ok, bangla_word_count, sentence_count, unique_word_count, bangla_character_count, method.
- Dependency: standard-library re only.
- Tests: only common capability-matrix success case found.
- Oracle: hand-labelled Bangla corpus with Unicode normalization, punctuation, combining marks, code-switching and token boundary labels.
- Risk: this is script-block tokenization, not morphology, grammatical analysis or robust lexical segmentation. Latin words in Bangla sentences are not counted as Bangla words. No Unicode normalization policy.

### 5.3 Biology — dna_sequence_analysis

**Source:** [biology_engine.py](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/src/engines/biology_engine.py#L11-L60)

- Handler: BiologyEngine → _sequence_analysis → _normalise_sequence.
- Required field: sequence.
- Input must be string; whitespace removed; uppercase; U is normalized to T.
- Maximum length: 2,000,000 bases after whitespace removal.
- Allowed alphabet: A, C, G, T, N only.
- Output: ok, length_bases, base_counts, known_bases, ambiguous_bases, gc_percent_of_known_bases, complement, reverse_complement, rna_transcript, assumptions.
- Dependency: standard library only.
- Tests: only common capability-matrix success case found; no sequence oracle suite.
- Oracle: independent sequence fixtures; assert complement involution, reverse-complement involution, base-count conservation, GC percentage and U→T behavior.
- Resource risk: up to 2M characters; implementation creates normalized sequence, complement, reverse complement and RNA transcript, so several full-size copies coexist. Output can be several MiB. This cannot be treated as a small lesson-response payload. Requires a separate dataset/sequence upload and result-delivery budget, or a much smaller inline limit.

### 5.4 Chemistry — molecule_analysis

**Source:** [chemistry_engine.py](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/src/engines/chemistry_engine.py#L8-L19)

- Handler: ChemistryEngine → _rdkit.
- Required field: smiles.
- Coerces input to string, strips whitespace; non-empty and <=10,000 characters.
- RDKit import occurs inside handler; MolFromSmiles parses native chemistry structure.
- Output: ok, canonical_smiles, formula, molar_mass_g_mol, atom_count, bond_count, tool.
- Dependency: RDKit, lazy import.
- Tests: only common capability-matrix success case found; no curated molecule reference tests.
- Oracle: curated SMILES fixtures with independently known molecular formula, atom count, bond count and molar mass; include stereochemistry, salts, aromaticity and invalid syntax.
- Risk: string-length cap does not bound molecular graph complexity, atom count or native parser resource usage. Target-image RDKit readiness is unverified. Broad exception handling returns only exception type, which may hide actionable readiness diagnostics.

### 5.5 Chemistry — reaction_balance

**Source:** [chemistry_engine.py](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/src/engines/chemistry_engine.py#L20-L133)

- Handler: ChemistryEngine → _chempy; fallback → _balance_internal.
- Required fields: reactants, products.
- Both must be list/tuple, non-empty, combined species count <=24, formulas non-empty and unique after string coercion.
- ChemPy path: if ChemPy imports, calls balance_stoichiometry directly. The fallback formula parser's 120-character, depth-32 and subscript<=100,000 limits are not applied on the ChemPy path.
- Fallback path: SymPy matrix nullspace; each formula <=120 chars; nesting depth <=32; integer multiplier 1..100,000; combined species <=24.
- Output shape differs by dependency path: ChemPy returns reactants/products/tool; fallback additionally returns coefficients/elements/verification. This violates one stable output contract.
- Dependencies: ChemPy preferred if importable; SymPy lazy fallback.
- Tests: only common capability-matrix success case found; no cross-solver parity tests.
- Oracle: curated balanced/unbalanced reactions, atom conservation independently counted, multiple valid nullspace solutions, ambiguous systems and large coefficients.
- Risks: ChemPy bypasses fallback formula bounds; element symbols are not checked against periodic table; no coefficient magnitude bound; SymPy nullspace cost not measured; dependency installation changes output schema and solver behavior. Must record solver provenance and normalize output shape.

### 5.6 Chemistry — chemical_equilibrium

**Source:** [chemistry_engine.py](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/src/engines/chemistry_engine.py#L135-L156)

- Handler: ChemistryEngine → _cantera.
- Required fields: temperature_k, pressure_atm, composition.
- Optional mechanism default: gri30.yaml.
- Mechanism allowlist: gri30.yaml, h2o2.yaml, air.yaml.
- Temperature/pressure reject bool, convert to float, finite and >0.
- Composition is string-coerced and must be non-empty; no length cap, species-count cap or concentration syntax bound.
- Output: ok, temperature_k, pressure_pa, mole_fractions for species with fraction >1e-10, tool.
- Dependency: Cantera lazy import; mechanism files must exist in target runtime.
- Tests: only common capability-matrix success case found; no thermodynamic reference fixtures.
- Oracle: curated equilibrium reference states with exact mechanism/version, temperature, pressure, initial composition and expected equilibrium composition; compare against independent published/reference data.
- Risks: no T/P upper bounds; arbitrary composition string length; native solver CPU not bounded; no hard worker kill; target Cantera/mechanism readiness unverified.

### 5.7 Computer Science — python_static_analysis

**Source**
- [computer_science_engine.py](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/src/engines/computer_science_engine.py#L1-L24)
- [python_static_analysis.py](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/src/engines/python_static_analysis.py#L1-L175)
- [test_python_static_analysis.py](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/tests/test_python_static_analysis.py#L1-L70)

- Handler: ComputerScienceEngine → analyze_python_source.
- Required field: code.
- Input must be non-empty string; max 100,000 characters.
- Parses AST only; never executes submitted code.
- AST node cap: 20,000.
- Function/class summaries capped separately at 200 each.
- Findings list is not capped separately; it can grow with AST call nodes, up to the AST-node limit.
- Maximum AST depth is measured and returned but not enforced.
- Output: ok, valid_syntax, syntax_error (when invalid), metrics, imports, functions, functions_truncated, classes, findings, risk_summary, analysis_scope (plus remaining summary fields).
- Dependencies: standard library ast only.
- Tests: six focused tests cover complexity metrics, sensitive API calls, syntax error reporting, non-text/oversized source, engine capability exposure and no fixed curriculum.
- Risks: findings output may be large; depth is telemetry, not a safety limit; source length/node count do not fully bound downstream response bytes. It is static indicator analysis, not a proof of code safety.

### 5.8 Economics — market_equilibrium

**Source:** [economics_engine.py](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/src/engines/economics_engine.py#L8-L39)

- Handler: EconomicsEngine → _equilibrium.
- Required fields: demand_intercept, demand_slope, supply_intercept, supply_slope.
- Rejects bool; converts to float; all finite; demand slope b>0; supply slope d>=0.
- Equilibrium price/quantity must be nonnegative.
- Derived choke price and surplus values must be finite; surplus tolerance uses fixed 1e-9.
- If supply slope is zero, supply_intercept_price and producer_surplus are null.
- Output: ok, equilibrium_price, equilibrium_quantity, demand_at_equilibrium, supply_at_equilibrium, consumer_surplus, producer_surplus, supply_intercept_price, demand_choke_price, model.
- Dependency: standard-library math.
- Tests: only common capability-matrix success case found.
- Oracle: independently calculated linear demand/supply fixtures, zero supply slope, boundary zero quantity/price, negative equilibrium and surplus conservation.
- Risk: no upper magnitude bounds; fixed absolute surplus tolerance may be scale-inappropriate.

### 5.9 Economics — price_elasticity

**Source:** [economics_engine.py](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/src/engines/economics_engine.py#L40-L55)

- Handler: EconomicsEngine → _elasticity.
- Required fields: quantity_initial, quantity_final, price_initial, price_final.
- Rejects bool; converts to float; all finite and >0; prices must differ.
- Uses midpoint/arc elasticity.
- Output: ok, arc_price_elasticity, classification (elastic/inelastic/unit_elastic), method.
- Dependency: standard-library math.
- Tests: only common capability-matrix success case found.
- Oracle: hand-calculated midpoint fixtures, price increase/decrease symmetry, quantity increase/decrease and unit-elastic boundary.
- Risk: no upper magnitude limits; near-equal prices may amplify numerical sensitivity; no uncertainty or data quality interpretation.

### 5.10 Electronics — ohms_law

**Source:** [electronics_engine.py](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/src/engines/electronics_engine.py#L8-L40)

- Handler: ElectronicsEngine → _ohms_law.
- Required field declaration lists voltage_v, current_a, resistance_ohm, but actual handler requires exactly two non-null values.
- Rejects bool; converts provided values to float; finite.
- Resistance must be positive if supplied.
- If deriving resistance, current must be nonzero and derived resistance >0.
- Output: ok, voltage_v, current_a, resistance_ohm, equation, model.
- Dependency: standard-library math.
- Tests: only common capability-matrix success case found.
- Oracle: independent Ohm's-law fixtures for all three missing-variable permutations, negative voltage/current sign convention, zero-current rejection and high/low magnitudes.
- Risks: no upper/lower magnitude bounds; exact-two semantics are not expressed in CapabilitySpec; negative sign conventions need documentation; no power/AC scope.

### 5.11 English — text_profile

**Source:** [english_engine.py](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/src/engines/english_engine.py#L7-L39)

- Handler: EnglishEngine → _text_profile.
- Required field: text.
- Input must be non-empty string, <=20,000 characters.
- Optional field: spacy_model; if a non-empty string <=80 characters is supplied, the handler calls spacy.load(model_name) on each request.
- spaCy import/model failure falls back to standard-library lexical profiling.
- spaCy success output: ok, word_count, sentence_count, token_count, entities, nlp_model.
- Fallback output: ok, word_count, sentence_count, average_words_per_sentence, unique_word_count, method.
- Output shape changes depending on optional dependency/model readiness.
- Dependencies: standard-library regex; optional spaCy and a locally installed model.
- Tests: only common capability-matrix success case found.
- Risks: request-supplied model name may be a package name or filesystem path; no allowlist; no cache; repeated spacy.load is expensive and may create memory churn; no per-model readiness state. Use a strict allowlist and process-level model cache, not arbitrary request paths.

### 5.12 Geography — great_circle_distance

**Source:** [geography_engine.py](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/src/engines/geography_engine.py#L14-L48)

- Handler: GeographyEngine → _distance.
- Required fields: lat1, lon1, lat2, lon2.
- Coordinates reject bool; convert to float; finite; latitude [-90,90], longitude [-180,180].
- Uses haversine on spherical mean Earth radius 6,371,008.8 m.
- Output: ok, great_circle_distance_m, great_circle_distance_km, initial_bearing_deg (null for coincident/nearly coincident points), model.
- Dependency: standard-library math.
- Tests: common matrix and geography test execute the capability but assert only ok=true, not expected distance/bearing.
- Oracle: trusted geodesic vectors from GeographicLib/PROJ or authoritative geodesic tables; compare spherical model separately from ellipsoidal WGS84 values.
- Risk: spherical model is not an ellipsoidal geodesic; output must state approximation. No dedicated antimeridian/pole/antipodal tests.

### 5.13 Geography — spherical_polygon_area

**Source:** [geography_engine.py](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/src/engines/geography_engine.py#L51-L83)

- Handler: GeographyEngine → _polygon_area.
- Required field: coordinates.
- List/tuple with 3–10,000 vertices; each vertex is [latitude, longitude].
- Uses same finite/range coordinate validation.
- Automatically closes ring if first/last differ.
- Requires at least 3 distinct vertices and no adjacent duplicates.
- Uses spherical ring-area formula with longitude delta normalized to [-π,π], then selects smaller of area/complement.
- Output: ok, area_m2, area_km2, model.
- Complexity: O(n) time and O(n) coordinate memory.
- Tests: only asserts successful execution for one unit square; no expected area.
- Risks: no self-intersection detection; no explicit hole/multi-ring support; no winding/pole-enclosure policy; antimeridian and polar semantics need independent fixtures.

### 5.14 ICT — base_conversion

**Source:** [ict_engine.py](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/src/engines/ict_engine.py#L8-L31)

- Handler: ICTEngine → _convert.
- Required fields: value, source_base, target_base.
- Values are string-coerced; source/target bases parse as int.
- Allowed bases: 2, 8, 10, 16.
- Value length 1–4,096 characters; digits must match source-base regex; no sign.
- Output: ok, decimal (Python int), result, source_base, target_base.
- Dependency: standard library int/divmod.
- Tests: only common capability-matrix success case found.
- Risk: 4,096 hex digits produce a very large integer/decimal output; no output-byte cap or explicit CPU benchmark. Numeric strings are the intended format, but source/target base types are not strict.

### 5.15 ICT — truth_table

**Source:** [ict_engine.py](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/src/engines/ict_engine.py#L33-L51)

- Handler: ICTEngine → _truth.
- Required field: operator.
- Operator is uppercased and allowlisted: AND, OR, NOT, XOR, NAND, NOR, XNOR.
- Output: ok, operator, rows.
- NOT emits 2 rows; all binary operators emit 4.
- Dependency: standard library only.
- Tests: only common capability-matrix success case found.
- Risk: output is tightly bounded; however, there are no expected truth-table fixtures in dedicated tests.

### 5.16 ICT — boolean_expression_truth_table

**Source:** [ict_engine.py](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/src/engines/ict_engine.py#L52-L105)

- Handler: ICTEngine → _expression_truth.
- Required field: expression.
- Input must be string; length 1–160.
- Rewrites AND/OR/XOR/NOT to Python AST operators.
- Character allowlist; AST node count <=128.
- Requires 1–8 single-letter variables A–Z.
- Allowed AST nodes are expression/name/unary invert/binary bitwise AND/OR/XOR/load.
- Generates 2^n rows, maximum 256.
- Output: ok, variables, rows, row_count, expression.
- Dependency: standard library ast/itertools/re.
- Tests: only common capability-matrix success case found.
- Risk: no explicit AST depth cap, though input length/node cap limits practical depth; recursive evaluator is not separately guarded for RecursionError. No independent truth-table oracle tests.

### 5.17 Music — midi_pitch_frequency

**Source:** [music_engine.py](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/src/engines/music_engine.py#L8-L34)

- Handler: MusicEngine → _midi_pitch.
- Required field: midi_note; optional concert_a_hz defaults to 440.0.
- Note rejects bool; converts to float; must be finite and integer-valued; range 0–127.
- Tuning rejects bool; converts to float; must be finite and >0; no upper bound.
- Frequency = tuning × 2^((note−69)/12).
- Output: ok, midi_note, note_name, frequency_hz, concert_a_hz, formula.
- Dependency: standard-library math.
- Tests: only common capability-matrix success case found.
- Risk: extremely large finite tuning may overflow frequency to infinity; there is no post-calculation finite check. Add an approved tuning range and output-finite check before release.

---

## 6. Test and oracle coverage across all 27 direct capabilities

### 6.1 Dedicated test evidence found

- Mathematics symbolic executor: six tests with fixed roots and invalid AST cases.
- Statistics probability: tests cover all 16 distribution names, several operations, selected fixed expected values, and all 12 hypothesis-test families with p-value range checks.
- One-sample t-test: direct engine test checks success, df, p-value range and interpretation.
- Python static analysis: six focused tests including sensitive API detection and 100,001-character rejection.
- Geography: test file exercises distance and polygon success but does not assert expected numeric values; most of the file tests knowledge ingestion/review behavior.

### 6.2 Common capability matrix

The common matrix references 55 capability IDs and generally asserts that each handler returns ok=true. This is smoke/execution evidence, not independent correctness proof.

### 6.3 Dedicated tests not found in inspected test tree

No dedicated expected-value test suite was found for:
- projectile_motion;
- linear_kinematics;
- work_and_energy;
- kepler_orbital_period;
- Bangla text_profile;
- dna_sequence_analysis;
- molecule_analysis;
- reaction_balance;
- chemical_equilibrium;
- market_equilibrium;
- price_elasticity;
- ohms_law;
- English text_profile;
- ICT base_conversion/truth_table/boolean_expression_truth_table;
- midi_pitch_frequency.

This statement is limited to the inspected repository test tree and current branch. It is not proof that no external test suite exists.

---

## 7. Cross-cutting high-priority findings from direct capability audit

1. **ChemPy path bypasses formula limits:** formula length/nesting/subscript limits are applied only in the SymPy fallback. The preferred ChemPy path bypasses them.
2. **Chemistry output shape is dependency-dependent:** reaction_balance returns different fields depending on whether ChemPy or SymPy fallback executes.
3. **Cantera composition is unbounded:** no string length/species-count bound despite a mechanism allowlist.
4. **Biology output amplification:** a 2M-base sequence returns several full-length derived sequences; response can be multi-megabyte.
5. **Python static findings are unbounded separately:** function/class summaries cap at 200, but findings can grow up to AST-node count; maximum depth is measured, not enforced.
6. **English spaCy loading:** model name comes from request payload, is not allowlisted, and spacy.load is invoked per request without a model cache.
7. **Statistics aggregate cap:** one_way_anova/kruskal can accept up to 100 groups × 100,000 observations = 10M values by independent per-group limits.
8. **ICT base conversion output amplification:** 4,096 hex digits can create thousands of decimal digits; no output-byte cap.
9. **Music frequency overflow:** positive finite concert tuning has no upper bound and result frequency is not checked for finiteness.
10. **Astronomy/economics/electronics/physics magnitude bounds:** several O(1) formulas accept arbitrary finite magnitudes without an explicit educational domain range.
11. **Geography polygon semantics:** self-intersections, holes, pole enclosure and winding behavior are not explicitly defined or tested.
12. **No target resource measurements:** no CPU/RSS/p50/p95/p99/cold/warm/concurrency/cancellation data for these 27 direct capabilities.

No tests were run during this audit.

---

## 8. Remaining 31 shared-helper capabilities

The next appendix pass should inventory all 31 shared helper IDs from cross_discipline_capabilities.py. It must record:
- exact helper function;
- input/output fields;
- numeric and structural bounds;
- type coercion;
- dependency and lazy-load behavior;
- output amplification;
- tests and independent oracle;
- overlap with direct subject capabilities.

No shared helper should be assumed production-ready merely because it is globally registered.


---

## 9. Shared helpers — Group A: Accounting, Arts, Business and Engineering (13/31 shared)

**Registration source:** [cross_discipline_capabilities.py](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/src/engines/cross_discipline_capabilities.py#L390-L484). Each shared helper is registered as CapabilitySpec version 1.0.0.

### 9.1 Shared validation primitives

Source: [cross_discipline_capabilities.py](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/src/engines/cross_discipline_capabilities.py#L15-L36)

- _number accepts only Python int/float, rejects bool, converts to float and requires finite.
- Optional min/max checks exist only where each helper supplies them; no global upper magnitude exists.
- Large integer conversion may lose precision or overflow.
- _text requires non-empty text; default maximum 240 chars, overridden by individual helpers.
- _failure returns ok=false with error text truncated to 120 chars.
- No global typed output schema or serialized-byte cap.

### 9.2 Accounting & Finance — financial_ratios

Source lines 39–70. Required: current_assets, current_liabilities, total_liabilities, total_equity, revenue, cost_of_goods_sold, operating_income, net_income. First six finite and >=0; current_liabilities, total_equity and revenue >0; COGS<=revenue; operating/net income may be negative. No upper magnitudes. Output: five ratios (current, debt/equity, gross, operating, net margin), definitions, limitations. Test asserts current_ratio=2, gross_margin=0.4, net_margin=-0.08; zero current liabilities rejected; overflow test exists. Oracle: independent statement fixtures and scale/negative-profit boundaries. Risk: no period/currency/accounting-policy alignment inputs.

### 9.3 Accounting & Finance — straight_line_depreciation

Source lines 485–501. Required: asset_cost, salvage_value, useful_life_years. Cost/salvage >=0; life>0; salvage<=cost; no upper bounds. Output: depreciable_amount, annual_depreciation, monthly_depreciation, method, limitations. Test: 10,000/1,000/3 years → 3,000 annual, 250 monthly; salvage>cost rejected. Oracle: exact arithmetic, fractional life, zero depreciable amount and partial-year convention fixtures. Risk: no currency, partial-year or tax convention.

### 9.4 Accounting & Finance — cash_conversion_cycle

Source lines 841–862. Required: net_credit_sales, cost_of_goods_sold, average_receivables, average_inventory, average_payables. Optional period_days defaults365 and must be 1–366. Sales/COGS>0; balances>=0. Output: DSO, DIO, DPO, cash_conversion_cycle_days, limitations. Negative cycle allowed. Test includes reference cycle and invalid denominators. Oracle: independent 360/365-day and zero-balance vectors. Risk: no period/currency alignment fields; no upper magnitude limits.

### 9.5 Arts & Design — color_contrast

Source lines 72–96. Required foreground/background, each exact #RRGGBB. Implements WCAG relative luminance and contrast ratio. Output: contrast_ratio rounded4, AA/AAA booleans for normal/large text, standard, limitations. Test black/white=21 and invalid hex. Oracle: WCAG normative vectors plus independent luminance implementation. Risk: no alpha/transparency, non-text contrast, focus, colour-only semantics or full accessibility assessment.

### 9.6 Arts & Design — hsl_color_harmony

Source lines 523–563. Required color, exact #RRGGBB. Converts RGB→HSL and returns complementary (+180°), analogous (±30°), triadic (+120°/+240°) rotations. Output: input, HSL values, harmonies, limitations. Test red→cyan complement and green/blue triadic. Oracle: independent RGB↔HSL and hue-rotation vectors. Risk: mathematical hue rotation only; not perceptual harmony, accessibility or cultural suitability.

### 9.7 Arts & Design — palette_contrast_audit

Source lines 864–884. Required foregrounds/background; foregrounds list1–50; each foreground is validated by color_contrast; one invalid entry fails the whole request. Output: background, results, passing_aa_normal_text, limitations. Test audits multiple foregrounds. Oracle: WCAG vectors plus mixed-validity and 50-entry boundary. Risk: no text size/weight/use metadata; returns thresholds but cannot decide which applies.

### 9.8 Business Management — break_even_analysis

Source lines 98–117. Required fixed_cost>=0, price_per_unit>0, variable_cost_per_unit>=0; price must exceed variable cost. Output: contribution_per_unit, contribution_margin_ratio, break_even_units_exact, break_even_units_whole (ceil), break_even_revenue_at_whole_units, assumption, limitations. Test: fixed=1,000, price=25, variable=15 → 100 units; zero contribution rejected. Oracle: exact/ceil and zero-fixed-cost fixtures. Risk: single product; no capacity, demand, tax, financing; not a forecast. Some derived fields lack an explicit final finite check.

### 9.9 Business Management — unit_economics

Source lines 119–147. Required acquisition_spend>=0, new_customers>0, monthly_revenue_per_customer>=0, monthly_variable_cost_per_customer>=0, churn in [0,1]; contribution>0. Output: CAC, monthly contribution, simple steady-state LTV, LTV/CAC, ltv_status, payback_months, limitations. Tests CAC=10, LTV=120; zero churn returns null/unbounded. Oracle: independent churn=0/1, zero CAC and fractional-input vectors. Risk: excludes discounting, cohort variation, expansion, refunds and uncertainty; not a valuation.

### 9.10 Business Management — discounted_cash_flow

Source lines 503–521. Required initial_investment>=0, discount_rate in [0,5], cash_flows list1–200; flows finite and may be negative. Assumes end-of-period cash flows. Output: net_present_value, present_value_by_period, decision_rule, limitations. Test: 100 initial, [60,60], 10% → NPV≈4.1322314049; zero-rate case=0. Oracle: independent Decimal/Fraction DCF vectors, negative/zero flows, rate boundaries and long-horizon overflow. Risk: 500% rate allowed; no currency, period frequency, terminal value, tax/inflation or uncertainty model.

### 9.11 Engineering — axial_member_analysis

Source lines 149–171. Required axial_force_n (signed), cross_section_area_mm2>0, length_mm>=0, youngs_modulus_gpa>0, yield_strength_mpa>0. Converts E GPa×1000 to N/mm². Output: axial_stress_mpa, engineering_strain, axial_extension_mm, yield_safety_factor (null at zero stress), loading, assumptions, limitations. Test: 10,000N/100mm²→100MPa, strain0.0005, safety factor2.5; invalid area and non-finite safety factor rejected. Oracle: independent dimensional formula vectors. Risk: linear-elastic prismatic member, small deformation, centric loading only; no buckling/fatigue/stress concentration/plasticity/fracture/code compliance.

### 9.12 Engineering — simply_supported_beam_center_load

Source lines 565–587. Required point_load_n>=0, span_m>0, youngs_modulus_gpa>0, second_moment_mm4>0. Converts span to mm and E to N/mm². Output: support_reaction_each_n, maximum_bending_moment_n_m, maximum_midspan_deflection_mm, model, limitations. Test: 1,000N, 2m, 200GPa, I=1,000,000mm⁴ → reactions500N, moment500N·m, deflection≈0.833333mm. Oracle: independent Euler-Bernoulli vectors. Risk: central point load/simple support/linear elastic small deflection only; no stress, shear deformation, stability, fatigue, connection or code design.

### 9.13 Engineering — thermal_expansion

Source lines 906–923. Required original_length_m>=0, linear_expansion_per_c>=0, temperature_change_c finite signed. Computes ΔL=αL₀ΔT and final length; rejects negative final length. Output: length_change_m, final_length_m, length_change_mm, model, limitations. Test includes expansion and contraction. Oracle: independent dimensional formula vectors. Risk: constant coefficient/uniform temperature/unconstrained 1D assumptions; no phase, anisotropy, restraint or nonlinear behavior.

### 9.14 Group A evidence and resource summary

- 13/13 helpers have dedicated tests in test_cross_discipline_capabilities.py.
- Tests include hand-authored expected values and invalid boundaries; examples include financial ratios, depreciation, DCF, CAC/LTV, WCAG contrast, HSL, axial member, beam, cash conversion, inventory and thermal expansion.
- These are fixed reference fixtures, not a separately executed oracle package.
- All helpers use standard-library math/re/date/collections only; no third-party dependencies.
- Most are O(1); DCF is O(n<=200), palette audit O(n<=50).
- No measured CPU/RSS/p50/p95/p99/cold/warm/concurrent/cancellation evidence.
- Numeric strings are rejected by shared _number, unlike several direct engines; normalize at canonical Pydantic boundary.
- Most numeric helpers have no upper magnitude bounds. Finite input does not guarantee every derived output is finite; all output fields need explicit schema/finite checks.
- Limitations are free text, not versioned assumption IDs.

**Progress:** 13/31 shared-helper capabilities audited; 18 shared helpers remain.


---

## 11. Shared helpers — Group B: Health, History, Law, Philosophy and Political Science (12/31 shared)

### 11.1 Health & Sports Science — session_training_load

**Source:** [cross_discipline_capabilities.py](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/src/engines/cross_discipline_capabilities.py#L173-L191)

- Required: sessions list1–500.
- Each session object requires duration_minutes finite in (0,1440] and session_rpe finite in [0,10].
- Output: session_count, total_session_load_arbitrary_units, sessions[] rows (session, duration_minutes, session_rpe, load_arbitrary_units), method, limitations.
- Formula: duration × session-RPE; total must be finite.
- Test: known session load and RPE boundary rejection.
- Oracle: hand-calculated session-RPE fixtures and zero/max duration/RPE boundaries.
- Risk: descriptive monitoring only, correctly disclaims diagnosis/prescription. No date, sport, age, injury, recovery or individual calibration; no upper aggregate load cap beyond 500 sessions.

### 11.2 History — chronology_audit

**Source:** [cross_discipline_capabilities.py](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/src/engines/cross_discipline_capabilities.py#L193-L224)

- Required: events list1–500.
- Each event: label non-empty <=240 chars; date exact YYYY-MM-DD and valid calendar date; source non-empty <=500 chars.
- Sorts by date and original input order; returns events, event_count, duplicate_dates, limitations.
- Duplicate date detection is O(n²), bounded by 500 entries (about 250,000 comparisons).
- Test: sort order and strict ISO date validation.
- Oracle: deterministic date sorting, leap dates, duplicate dates, invalid calendar dates and stable tie order.
- Risk: explicitly does not verify that an event occurred or that a source is reliable. No source URL/type/independence field; the source string is only a label.

### 11.3 Law — legal_citation_completeness

**Source:** [cross_discipline_capabilities.py](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/src/engines/cross_discipline_capabilities.py#L226-L252)

- Required text fields: jurisdiction, court, year, case_name; each <=240 chars.
- Year must match a four-digit plausible year 1500–2199.
- Optional text fields: reporter, volume, page, neutral_citation, docket_number; each <=240.
- At least one of reporter, neutral_citation or docket_number is required.
- Output: citation_record, completeness="minimum_fields_present", limitations.
- Test: missing citation identifier rejected.
- Oracle: jurisdiction-specific labelled citation-format corpus.
- Risk: checks field presence only. It does not resolve or verify citations, identify governing law, assess precedent or legal correctness. The fixed 1500–2199 range may not fit every jurisdiction/historical source.

### 11.4 Philosophy & Ethics — argument_structure

**Source:** [cross_discipline_capabilities.py](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/src/engines/cross_discipline_capabilities.py#L254-L270)

- Required: premises list1–50; each premise <=2,000 chars; conclusion <=2,000; inferential_link <=2,000.
- Output: premises, conclusion, inferential_link, premise_count, structure_complete, limitations.
- Test explicitly verifies that the handler does not claim argument validity.
- Oracle: labelled structural examples with missing premise/conclusion/link and max list/text boundaries.
- Risk: this is a structural completeness checker only. It does not assess truth, validity, soundness, relevance or moral correctness.

### 11.5 Political Science — dhondt_seat_allocation

**Source:** [cross_discipline_capabilities.py](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/src/engines/cross_discipline_capabilities.py#L272-L314)

- Required: parties list1–100; seats integer1–10,000.
- Each party: unique name <=120 chars; votes must be nonnegative Python int and not bool.
- At least one party must have positive votes.
- Uses exact rational quotient comparison by integer cross-multiplication; no float quotient comparison.
- Exact ties go to original input order.
- Output: method, results (party/votes/seats), allocation_order (one row per seat, up to10,000), tie_break, limitations.
- Complexity: O(seats × parties), max about 1,000,000 candidate comparisons; allocation_order output is O(seats).
- Test: known distribution and exact tie behavior.
- Oracle: independent exact-integer D'Hondt implementation and published allocation fixtures.
- Risk: tie-break policy is a declared implementation choice, not universally mandated. Actual election law may include thresholds, district rules, alliances, reserved seats or other rules. Output may become large at 10,000 seats.

### 11.6 Philosophy & Ethics — propositional_truth_table

**Source:** [cross_discipline_capabilities.py](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/src/engines/cross_discipline_capabilities.py#L589-L680)

- Required expression text <=500 chars.
- Operators: AND, OR, NOT, XOR, implication ->, biconditional <->; variables are single uppercase A–Z.
- Requires 1–8 variables.
- Uses a recursive-descent parser; no Python eval/exec.
- Precedence encoded by parser: NOT, AND, XOR, OR, implication (right associative), biconditional.
- Output: variables, rows (2^n, max256), classification tautology/contradiction/contingency, limitations.
- Test covers truth-table behavior and rejection of code-like expressions.
- Oracle: independent Boolean evaluator/SAT truth vectors for all operators and precedence combinations.
- Risk: no explicit parser AST-node/depth cap; expression length500 bounds input, but nested recursion remains a parser resource dimension. No dedicated proof output.

### 11.7 Political Science — largest_remainder_allocation

**Source:** [cross_discipline_capabilities.py](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/src/engines/cross_discipline_capabilities.py#L681-L707)

- Required: parties list1–100; seats integer1–10,000.
- Each party has unique name <=120 chars and nonnegative Python integer votes, bool rejected.
- Total votes must be positive.
- Uses integer divmod(votes × seats, total_votes), then assigns remaining seats by descending remainder; input order breaks ties.
- Output: method, total_votes, results with name/votes/seats/remainder numerator/denominator, limitations.
- Test: known allocation and integer-vote validation.
- Oracle: independent Hamilton/largest-remainder implementation and published fixtures, including equal remainders.
- Risk: tie-breaking is input-order policy; real election rules may differ. Big integers are exact but unbounded in magnitude.

### 11.8 Health & Sports Science — weekly_training_load_summary

**Source:** [cross_discipline_capabilities.py](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/src/engines/cross_discipline_capabilities.py#L782-L800)

- Required daily_loads list exactly7; each finite and >=0.
- Output: daily_loads, weekly_load, mean_daily_load, population_standard_deviation, training_monotony, training_strain, method, limitations.
- Monotony=mean/population SD; strain=weekly load×monotony. If SD=0, monotony and strain are null.
- Test: nonconstant monotony/strain and constant-load null boundary.
- Oracle: independent seven-value statistical fixtures and zero/constant/high-load cases.
- Risk: assumes exactly one seven-day week and already-normalized load values. Descriptive monitoring only, not diagnosis or prescription. No upper load magnitude.

### 11.9 History — timeline_interval_analysis

**Source:** [cross_discipline_capabilities.py](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/src/engines/cross_discipline_capabilities.py#L802-L827)

- Required start_date/end_date, each <=10 chars and exact YYYY-MM-DD valid dates.
- end_date must not precede start_date.
- Output: start_date, end_date, elapsed_days, elapsed_weeks, inclusive_calendar_days, limitations.
- Date range is bounded by Python date range (years 1–9999); no narrower domain bound.
- Test: leap-day and reversed-date behavior.
- Oracle: independent calendar arithmetic fixtures for leap years, month/year boundaries and inclusive/exclusive convention.
- Risk: arithmetic only; does not validate historical event accuracy or significance.

### 11.10 Law — irac_structure_check

**Source:** [cross_discipline_capabilities.py](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/src/engines/cross_discipline_capabilities.py#L829-L839)

- Required issue, rule, application, conclusion; each non-empty <=5,000 chars.
- Output: structure, word_counts per section, total_words, structure_complete, limitations.
- Test verifies all four sections are required and does not claim legal correctness.
- Oracle: labelled structural corpus with empty/missing/long sections and word-count references.
- Risk: word count is whitespace split, not linguistic tokenization; checks presence only, not law, jurisdiction, authority, reasoning or advice.

### 11.11 Philosophy & Ethics — propositional_argument_validity

**Source:** [cross_discipline_capabilities.py](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/src/engines/cross_discipline_capabilities.py#L925-L961)

- Required premises list1–10; each premise <=500 chars; conclusion <=500 chars.
- Each expression is parsed through propositional_truth_table.
- Combined variable set must be 1–8; enumerates at most256 valuations.
- Returns valid/classification, variables, counterexamples, limitations.
- A counterexample is an assignment where all premises are true and conclusion false.
- Test verifies an invalid argument returns a counterexample.
- Oracle: independent truth-table enumerator/SAT solver for all small variable combinations.
- Risk: verifies truth-functional validity only; no natural-language translation, premise truth or soundness. Each subexpression is parsed independently and then combined; total parsing work is bounded by 11 expressions ×500 chars.

### 11.12 Political Science — voter_turnout

**Source:** [cross_discipline_capabilities.py](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/src/engines/cross_discipline_capabilities.py#L964-L982)

- Required eligible_voters and ballots_cast; optional invalid_ballots defaults0.
- All must be nonnegative Python integers; bool rejected.
- eligible_voters>0; ballots_cast<=eligible_voters; invalid_ballots<=ballots_cast.
- Output: turnout_percent, valid_ballots, invalid_ballots, valid_ballot_percent_of_cast, limitations.
- Test: known turnout and inconsistent-count rejection.
- Oracle: independent exact integer-ratio fixtures and zero-cast/large-count boundaries.
- Risk: no upper integer bounds; percentages are floats and may overflow for extremely large Python integers; catches OverflowError but has no pre-admission magnitude cap. It does not verify source data or election legitimacy.

---

## 12. Shared-helper Group B — test and resource summary

- All 12 helpers have dedicated tests in test_cross_discipline_capabilities.py.
- Tests cover hand-calculated training loads, date sorting/leap days, legal citation completeness, IRAC/argument structure, exact D'Hondt/largest-remainder allocations, propositional truth tables/argument counterexamples and turnout arithmetic.
- All use standard-library date/math/re; no third-party dependencies.
- O(1) or bounded small loops except chronology duplicate detection O(n²) at max500, election allocation O(10,000×100), truth tables up to256 rows, and argument validity up to11 expressions×256 valuations.
- Output amplification: D'Hondt allocation_order can produce10,000 rows; truth tables/counterexamples max256; chronology max500 rows; session training max500 rows.
- Exact integer arithmetic is a strength in apportionment, but no upper vote-count bound exists.
- Legal/history/argument handlers correctly disclaim that completeness/structure is not truth or legal validity; keep these limitations visible in the release envelope.
- No measured CPU/RSS/p50/p95/p99/cold/warm/concurrency/cancellation data.
- No tests were run during this source audit.

**Progress:** 25/31 shared-helper capabilities audited; 6 remain.


---

## 13. Shared helpers — Group C: Psychology and Sociology & Anthropology (6/31 shared)

### 13.1 Psychology — likert_scale_score

**Source:** [cross_discipline_capabilities.py](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/src/engines/cross_discipline_capabilities.py#L316-L337)

- Required: items list1–200.
- Optional scale bounds default minimum=1, maximum=5; both must be integers, not bool; minimum<maximum and maximum−minimum<=20.
- Each item requires label<=160 chars; response may be null (missing) or an integer within scale bounds; reverse defaults false and must be bool.
- Reverse score = minimum+maximum−response.
- At least one non-missing response required.
- Output: scored_items, answered_items, missing_items, total_score, mean_score, scale_minimum, scale_maximum, limitations.
- Test: reverse scoring and missing values.
- Oracle: independent score fixtures for default/custom bounds, reverse scoring, all-missing and mixed missing patterns.
- Risks: absolute scale endpoints have no bound; very large integers can overflow mean conversion; this is mechanical scoring only, not a validated psychological instrument or diagnosis. No reliability/validity/norming evidence.

### 13.2 Sociology & Anthropology — categorical_crosstab

**Source:** [cross_discipline_capabilities.py](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/src/engines/cross_discipline_capabilities.py#L339-L353)

- Required: records, row_field, column_field.
- row_field/column_field non-empty <=80 chars and must differ.
- records list1–10,000; each record object must contain both category fields; each normalized category <=120 chars.
- Output: row_field, column_field, total_records, column_categories, rows; each row includes category, count, dense cells map and row_percentages map; limitations.
- Test: expected counts and row percentages.
- Oracle: independent contingency-table fixtures with missing/unknown categories and sparse/dense distributions.
- **Critical resource amplification:** with up to 10,000 distinct row categories and 10,000 distinct column categories, the implementation materializes both cells and row_percentages for every row×column pair. A 10,000-record sparse input can therefore trigger up to 100,000,000 cell entries in each map, despite only 10,000 observations. This is an output/memory amplification vulnerability.
- Required correction: impose a category-product cap before dense allocation or return sparse nonzero cells plus explicit row/column totals. Benchmark before selecting the cap.

### 13.3 Psychology — cronbach_alpha

**Source:** [cross_discipline_capabilities.py](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/src/engines/cross_discipline_capabilities.py#L721-L753)

- Required: responses matrix.
- Rows/respondents: 2–10,000; each row has 2–200 items; matrix must be rectangular.
- Each cell is passed through shared _number (int/float only, bool rejected, finite).
- Maximum source-level matrix size: 2,000,000 response cells.
- Computes sample variance per item and sample variance of respondent total scores; total-score variance must be >0.
- Output: cronbach_alpha, respondent_count, item_count, item_variances, total_score_variance, limitations.
- Test: perfect consistency and degenerate total-score variance.
- Oracle: independent small matrix fixtures and a second implementation of sample variance/alpha; test negative alpha, zero-variance items, minimum respondents and maximum dimensions.
- Risks: no response scale bounds or reverse-scoring step; missing data rejected by rectangular matrix; alpha may be negative; 2M-cell matrix can consume substantial memory because the implementation stores columns as well as the original matrix. This is internal-consistency only, not unidimensionality, validity, test-retest reliability or clinical suitability.

### 13.4 Sociology & Anthropology — shannon_diversity

**Source:** [cross_discipline_capabilities.py](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/src/engines/cross_discipline_capabilities.py#L754-L780)

- Required: counts object with 1–1,000 categories.
- Category label non-empty <=120 chars; count must be nonnegative Python int, bool rejected.
- Total count must be positive.
- Output: total_observations, category_count (positive-count categories), shannon_entropy_nats, effective_number_of_categories, proportions, limitations.
- Test: balanced and single-category cases.
- Oracle: independent entropy vectors for equal/unequal/zero-count categories and high-count boundaries.
- Correctness risk: labels are normalized through _text; if two distinct input keys normalize to the same label (e.g. surrounding whitespace), assignment into clean[label] can overwrite one count rather than aggregate/reject. Detect normalized-key collisions.
- Resource risk: up to1,000 categories; no upper count magnitude, though Python integer and float conversion can overflow.

### 13.5 Psychology — z_score_standardization

**Source:** [cross_discipline_capabilities.py](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/src/engines/cross_discipline_capabilities.py#L984-L1005)

- Required: values list2–10,000.
- Each value passed through _number; finite int/float, bool rejected.
- Uses population variance and population standard deviation.
- Constant values rejected.
- Output: mean, population_standard_deviation, z_scores, method, limitations.
- Test: expected z-scores and constant-input boundary.
- Oracle: independent Decimal/reference vectors for symmetric, skewed, high-offset and near-constant values.
- Risk: no magnitude bounds or numeric-conditioning checks; final code checks z-score finiteness but does not separately assert mean and standard deviation finite before returning. High-offset/small-spread and overflow/underflow cases need explicit tests.

### 13.6 Sociology & Anthropology — gini_coefficient

**Source:** [cross_discipline_capabilities.py](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/src/engines/cross_discipline_capabilities.py#L1007-L1026)

- Required: values list2–100,000.
- Values finite and nonnegative; converted to float; sorted.
- Total must be positive and finite.
- Computes standard sorted-value finite-population Gini formula and clamps result to [0,1].
- Output: gini_coefficient, population_count, method, limitations.
- Test: known reference and zero-total boundary.
- Oracle: independent exact/rational Gini fixtures for equal, one-dominant, zero-heavy and scale-invariant distributions.
- Complexity: O(n log n) sort and O(n) memory.
- Risk: no upper magnitude bound; large values can overflow weighted sum or n×total; finite checks catch some but no pre-admission magnitude policy. Clamping can hide small floating-point excursions; preserve raw pre-clamp value in diagnostics if needed.

---

## 14. Shared-helper Group C — test and resource summary

- All six helpers have dedicated tests in test_cross_discipline_capabilities.py.
- Tests include reverse/missing Likert items, crosstab counts/percentages, Cronbach alpha perfect/degenerate matrices, Shannon balanced/single-category, z-score expected values/constant boundary and Gini expected values/zero-total boundary.
- All use Python standard-library math/re/collections; no third-party dependencies.
- Largest resource risks are categorical_crosstab dense R×C allocation (up to 100M cells), Cronbach alpha up to 2M matrix cells and Gini sorting up to100k values.
- Likert and Shannon use exact integer inputs but later calculate floating-point means/proportions; define magnitude/precision limits.
- No measured CPU/RSS/p50/p95/p99/cold/warm/concurrency/cancellation data.
- No tests were run during this source audit.

**Progress:** 31/31 shared-helper capabilities audited. Together with 27/27 direct Subject Engine capabilities, all 58 capability IDs now have a first-pass handler-level source inventory.
