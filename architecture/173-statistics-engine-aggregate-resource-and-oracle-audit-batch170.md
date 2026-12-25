# 173 — Statistics Engine Correctness, Aggregate Resource & Oracle Audit (Batch 170)

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 170 — six statistics declaration review  
**Document ID:** MINDLOOM-STATISTICS-RESOURCE-ORACLE-173  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — source/test audit, no benchmark run  
**Audited source:** main at 56bb17cee4f6416a10aa33e1bd8664a921ac86aa  
**Research date:** 2026-12-25  
**Change type:** Documentation only. No statistics code, test, dependency, schema or deployment changed.

---

## 0. Executive decision

The Statistics engine has six direct subject-capability declarations:
- descriptive_statistics;
- frequency_table;
- pearson_correlation;
- one_sample_t_test;
- probability_distribution;
- hypothesis_test.

The implementations use a mixture of Python standard library and SciPy. The current tests show useful domain and boundary coverage, but correctness evidence is uneven and aggregate resource limits are incomplete.

P0 findings:
1. one_way_anova and kruskal_wallis accept up to 100 groups, each up to 100,000 values. No aggregate sample limit exists; the theoretical input is 10 million values.
2. binomial_exact has no maximum trials count.
3. probability_distribution integer parameters n/M/N have no practical domain-specific maximum; float conversion can admit very large integral values.
4. descriptive_statistics can return up to 100,000 multimode values when all values are unique.
5. frequency_table can return up to 100,000 unique-value rows.
6. The hypothesis test suite mostly asserts successful execution and p-value range, not expected statistic/p-value against an independent reference.
7. one_sample_t_test exists both as its own capability and inside hypothesis_test, with overlapping but not identical output semantics.

---

## 1. Capability behavior and resource envelope

| Capability | Current input/algorithm bounds | Output/resource risk | Current test evidence |
|---|---|---|---|
| descriptive_statistics | Numeric list 1–100,000; sort O(n log n); mean/median/variance/quartiles/multimode | Multimode can contain all 100,000 values; no output-byte cap | General engine tests; no full independent oracle corpus found |
| frequency_table | Numeric list 1–100,000; Counter and sorted unique values | Up to 100,000 table rows; no distinct-value or output-byte cap | Primary 55-case matrix smoke |
| pearson_correlation | Two equal-length lists, each 2–100,000; O(n) two-pass mean/deviation | No magnitude cap; large-offset/small-variance precision risk | Primary matrix smoke; no complete independent oracle record |
| one_sample_t_test | Sample 2–100,000; SciPy ttest_1samp and confidence interval | SciPy calculation; effect size uses a separate naive sample-SD formula | Dedicated test checks SciPy selection, df and p-value range, not exact expected p-value |
| probability_distribution | 16 allowlisted distributions; argument list 1–10,000; supported operations include PDF/PMF/CDF/SF/PPF/ISF/stats/interval | Integer parameters can be very large; SciPy numerical edge behavior; no parameter magnitude profile | Tests cover all 16 names and selected analytic values |
| hypothesis_test | 12 test families; most samples 2–100,000; group count 2–100; Shapiro max5,000; contingency up to 100×100 | Grouped tests can reach 10m values; binomial trials unbounded; Fisher/chi-square counts lack digit caps | Tests exercise all 12 families but mostly assert p-value range and interpretation text |

The bounds above are source-level maxima, not recommended production limits.

---

## 2. Aggregate resource defects

### 2.1 Grouped ANOVA/Kruskal — 10 million-value path

The code checks:
- groups is a list;
- group count is between 2 and 100;
- each group is passed through _finite_sample(), whose maximum is 100,000.

It does not check the sum of sample lengths.

Worst-case valid shape:
- 100 groups;
- 100,000 values in each group;
- 10,000,000 total numeric values.

A Python list of ten million float objects plus JSON request bytes, SciPy conversion arrays, temporary arrays and the rest of the web worker can exhaust a constrained instance. The per-group limit is not an aggregate resource contract.

Required:
- total_observation_count preflight before converting all groups to floats;
- maximum group count;
- maximum observations per group;
- maximum total observations;
- output/serialization limit;
- measured p95/p99 CPU and peak RSS;
- concurrency admission shared with other heavy capabilities.

Do not choose the final aggregate cap without measuring on the target deployment memory/CPU envelope.

### 2.2 binomial_exact — unbounded trials

The branch validates:
- trials and successes are integers, not booleans;
- trials >=1;
- 0 <= successes <= trials.

There is no upper bound on trials. SciPy's exact binomial calculation should not receive arbitrary huge trial counts from a public request.

Required:
- maximum trials derived from benchmark and numerical behavior;
- exact integer input contract;
- reject before SciPy invocation;
- test boundary and timeout behavior.

### 2.3 probability_distribution — unbounded integer parameters

The distribution adapter validates integer-valued n/M/N by converting input to float and then int. It validates basic parameter relationships but has no useful maximum for these values.

Consequences:
- very large finite floating values can become enormous integers;
- SciPy distribution construction/evaluation may be expensive or numerically unstable;
- JSON clients may already have rounded integer parameters above 2^53−1;
- no per-distribution parameter envelope exists.

Required:
- per-distribution parameter bounds;
- exact string or bounded integer input policy;
- operation-specific input list limits;
- numerical boundary fixtures for tails, quantiles and extreme moments.

### 2.4 Output cardinality

descriptive_statistics uses statistics.multimode(). When every input value is unique, Python's multimode returns every value as a tied mode. With 100,000 unique values, the output modes list can be 100,000 items.

frequency_table returns one row per distinct numeric value, also up to 100,000 rows.

Required:
- distinct-value/mode output cap;
- explicit semantics when no repeated value exists (all unique, no mode vs all tied);
- output byte cap;
- optionally return top modes plus a truncation indicator, but do not silently truncate.

---

## 3. Numerical correctness review

### 3.1 Descriptive statistics

Positive:
- mean/median and population/sample variance are both returned;
- quartile method is explicitly linear interpolation at (n−1)×p;
- finite derived values are checked.

Risks:
- variance uses squared deviations and ordinary sum; large-offset/small-variance data can lose precision;
- multimode all-unique semantics may confuse learners;
- no explicit numeric magnitude bound.

Oracle:
- exact rational fixtures for small integer samples;
- independently computed two-pass and high-precision variance;
- reference quantile fixtures for odd/even lengths and repeated values;
- explicit all-unique mode policy.

### 3.2 Frequency table

Positive:
- numeric inputs are finite and bounded in count;
- Counter and sorted output make behavior deterministic.

Risks:
- output may be as large as input;
- no separate category cardinality or response-size cap;
- numeric equality semantics for values such as -0.0 and 0.0 should be explicit.

Oracle:
- independent Counter implementation and exact expected frequencies/relative frequencies;
- assert frequencies sum to n and relative frequencies sum approximately to 1.

### 3.3 Pearson correlation

Positive:
- equal pair counts required;
- constant variables rejected;
- covariance and correlation returned;
- coefficient clamped to [-1,1] for floating-point ulp drift;
- interpretation explicitly says correlation is not causation.

Risks:
- naive means/deviations can lose precision for large-offset/small-variance data;
- no magnitude cap;
- clamping may conceal a larger numerical instability if tolerances are not monitored.

Oracle:
- exact rational small fixtures;
- high-precision reference for near-constant and large-offset values;
- compare to R cor() or another separately implemented stable algorithm;
- include perfect positive/negative, no association, constant input, near-constant input and extreme magnitudes.

### 3.4 One-sample t-test and hypothesis tests

Positive:
- alternative hypotheses are constrained;
- confidence levels are checked;
- p-value is not described as probability that H0 is true;
- test family and sample sizes are returned;
- SciPy version is included.

Risks:
- SciPy is the calculation engine, not an independent oracle;
- test suite checks p-value range but usually not expected statistics;
- assumptions (independence, sampling, normality/large sample) cannot be inferred from the numeric list;
- multiplicity is mentioned but no correction is performed;
- one_sample_t_test exists in two capability paths with different output detail.

Oracle:
- exact t statistic from rational fixtures;
- high-precision Student-t survival probability reference or R stats vectors;
- confidence interval reference cases;
- test alternative direction, zero variance, near-zero p-values and extreme sample scale;
- compare one_sample_t_test and hypothesis_test(one_sample_t) on overlapping fields.

### 3.5 Probability distributions

Positive:
- allowlist of supported distributions;
- required/permitted parameter sets;
- positive scale and probability bounds;
- discrete CDF/SF floors fractional x;
- argument list cap 10,000;
- non-finite results map to null with an explicit note.

Risks:
- large integer parameters are not bounded;
- no per-distribution reference-vector matrix;
- tails can underflow/overflow;
- SciPy's numerical method/version matters.

Oracle:
- analytic closed-form fixtures for Bernoulli, Binomial, Normal, Poisson;
- high-precision reference values for tails and quantiles;
- cross-check selected vectors with R stats;
- store SciPy version but never use same SciPy call as sole oracle.

---

## 4. Existing test evidence — exact meaning

tests/test_statistics_probability.py:
- exercises all 16 supported distributions;
- checks that CDF values lie in [0,1] for the broad distribution list;
- checks selected analytic values: standard normal PDF/CDF/SF/median PPF, Binomial(4,0.5) PMF, Binomial moments and a Normal 95% interval;
- exercises all 12 hypothesis-test families;
- for hypothesis tests, mostly checks successful result, p-value in [0,1] and interpretation text;
- checks several invalid input families.

tests/test_subject_engine_batch.py:
- one_sample_t_test dedicated test checks SciPy tool, degrees of freedom and p-value range;
- does not assert an independently computed expected p-value.

Therefore:
- probability_distribution has selected analytic expected-value tests;
- hypothesis_test has broad family smoke tests but not full correctness vectors;
- one_sample_t_test has limited output sanity tests;
- there is no complete independent-oracle matrix for the six declarations.

---

## 5. Routing and validation status

- QuestionRouter does not include frequency_table, pearson_correlation, probability_distribution or hypothesis_test.
- It includes one_sample_t_test.
- EngineOutputValidator includes frequency_table and pearson_correlation but not probability_distribution, hypothesis_test or one_sample_t_test.
- Thus frequency_table/pearson_correlation are validator-allowlisted but not router-reachable; probability_distribution/hypothesis_test are neither router-reachable nor validator-allowlisted; one_sample_t_test can be proposed by router but is blocked by validator.
- Direct GlobalCore tests do not cover this end-to-end gap.

Do not fix by adding all six IDs to both allowlists. First define typed input/output schemas, independent correctness evidence, resource limits and learner release state.

---

## 6. Required P0 remediation order

1. Add aggregate sample count validation for grouped tests before list materialization.
2. Add a bounded trial count for binomial_exact.
3. Add per-distribution integer parameter bounds and exact input policy.
4. Add distinct-output and response-byte limits for multimode/frequency_table.
5. Build independent reference vectors for Pearson, t-tests and each supported distribution.
6. Reconcile one_sample_t_test and hypothesis_test(one_sample_t) output contracts.
7. Add a versioned resource profile: cold/warm time, CPU, peak RSS, temporary arrays, output bytes and concurrency.
8. Only after these pass, update canonical manifest/router/validator and API end-to-end tests.

---

## 7. Non-decisions

- No aggregate sample limit has been chosen without benchmark evidence.
- No SciPy version or distribution has been changed.
- No R oracle dependency has been added.
- No capability has been promoted to independent-oracle verified.
- No router or validator allowlist has been changed.

**Final status: IN_RESEARCH / DRAFT.** Statistics contains useful and partly tested deterministic tools, but grouped sample bounds and independent correctness evidence must be strengthened before learner-facing exposure.
