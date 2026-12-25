# Supplemental Appendix — 58-Capability Handler Contract Inventory

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Document ID:** MINDLOOM-58-HANDLER-INVENTORY-APPENDIX  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — source-grounded partial inventory  
**Scope:** exact handler-level input/output contracts, source bounds, dependencies, test evidence and unresolved resource/correctness gaps for the 58 domain/shared capabilities.  
**Progress:** 10/58 capability IDs audited in this appendix.  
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
