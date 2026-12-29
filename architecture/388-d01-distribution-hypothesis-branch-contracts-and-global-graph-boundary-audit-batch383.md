# D-01 Distribution/Hypothesis Branch Contracts and Global Graph Input/Output Boundary Audit — Batch 383

**Document ID:** MINDLOOM-ARCH-388  
**Research batch:** 383  
**Status:** IN_RESEARCH / DRAFT — branch contract and parser-boundary audit; no models/tests/code created  
**Application source baseline:** current main HEAD 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Parent:** Documents 384–387  
**Decision:** D-01 remains PENDING owner approval

---

## 1. Executive result

This batch resolves the branch-level structure left open in Batch 382 for:
- 16 allowlisted SciPy probability distributions;
- 10 handler operations and their compatibility rules;
- 12 hypothesis-test branches;
- global graph_engine input, output, expression grammar and computational limits.

The review found two important design facts:

1. Probability distribution and hypothesis test are not single flat object contracts. They require discriminated input branches and operation/test-specific output unions.
2. graph_engine's current parser/evaluator is not a non-executing AST interpreter. Its path uses SymPy parse_expr and lambdify. SymPy's official documentation explicitly warns that parse_expr uses eval and lambdify uses exec and should not be used on unsanitized input. The current lexical filter is a restriction layer, not a proof of sandboxing. Treat the graph path as a security boundary blocker until reviewed and replaced or isolated.

No models, fixtures, tests, parser changes or runtime changes were made.

## 2. Probability distribution — exact family registry

Source: src/engines/statistics_engine.py, current main blob SHA 7525f6e4e1c2d0e57bd9becbf7346369449e2f5e.

### 2.1 Family parameter contract

| Family | Kind | Required shape parameters | Current bounds | Additional accepted parameters |
|---|---|---|---|---|
| bernoulli | discrete | p | 0 <= p <= 1 | loc; scale is accepted by local allowlist but unsupported by SciPy discrete distribution semantics |
| binom | discrete | n, p | n integer >=0; 0 <= p <=1 | loc; scale locally accepted but should be rejected for discrete families |
| geom | discrete | p | 0 < p <=1 | loc; scale locally accepted but unsupported |
| poisson | discrete | mu | mu >=0 | loc; scale locally accepted but unsupported |
| hypergeom | discrete | M, n, N | M integer >=1; n and N integers >=0; n <= M; N <= M | loc; scale locally accepted but unsupported |
| nbinom | discrete | n, p | n integer >=1; 0 < p <=1 | loc; scale locally accepted but unsupported |
| uniform | continuous | none | loc/scale finite; scale >0 if supplied/defaulted | loc, scale |
| norm | continuous | none | loc/scale finite; scale >0 if supplied/defaulted | loc, scale |
| expon | continuous | none | loc/scale finite; scale >0 if supplied/defaulted | loc, scale |
| gamma | continuous | a | a >0 | loc, scale |
| beta | continuous | a, b | a>0, b>0 | loc, scale |
| lognorm | continuous | s | s>0 | loc, scale |
| weibull_min | continuous | c | c>0 | loc, scale |
| chi2 | continuous | df | df>0 | loc, scale |
| t | continuous | df | df>0 | loc, scale |
| f | continuous | dfn, dfd | dfn>0, dfd>0 | loc, scale |

Parameter behavior:
- The handler rejects booleans, converts each parameter with float(), and rejects non-finite values.
- Integer parameters n/M/N must be integer-valued; current minima differ by family as shown.
- p has lower bound 0 for bernoulli/binom and strict lower bound 0 for geom/nbinom; all cap at 1.
- mu is nonnegative.
- a/b/s/c/df/dfn/dfd are strictly positive.
- loc is not range-restricted by the inspected handler.
- scale must be positive if present.
- Unknown parameter names are rejected; the handler permits only the family-required set plus loc/scale.
- Empty parameters are valid for uniform/norm/expon, but the declaration still requires the parameters key to exist.
- A scale field on a discrete distribution is locally accepted by the allowlist and then likely rejected by the SciPy call. This should be rejected by the schema before invoking SciPy; do not treat the handler's late TypeError as a satisfactory schema rule.

### 2.2 Ten operations and compatibility

| Operation | Continuous families | Discrete families | Input key | Output form |
|---|---|---|---|---|
| pdf | allowed | remapped to pmf | x | scalar or vector value |
| pmf | rejected | allowed | x | scalar or vector value |
| logpdf | allowed | remapped to logpmf | x | scalar or vector value |
| logpmf | rejected | allowed | x | scalar or vector value |
| cdf | allowed | allowed | x | scalar or vector value |
| sf | allowed | allowed | x | scalar or vector value |
| ppf | allowed | allowed | q | scalar or vector value |
| isf | allowed | allowed | q | scalar or vector value |
| stats | allowed | allowed | none | moments object |
| interval | allowed | allowed | confidence_level | low/high interval object |

Additional exact behavior:
- operation is converted to string, stripped and lowercased; supported set is exactly pdf, pmf, logpdf, logpmf, cdf, sf, ppf, isf, stats, interval.
- The handler maps discrete pdf to pmf and discrete logpdf to logpmf. It rejects pmf/logpmf for continuous distributions.
- For ppf/isf, the handler reads q and requires each q value in [0,1].
- For pdf/pmf/logpdf/logpmf/cdf/sf, the handler reads x; x must be finite but has no explicit numerical domain bound.
- x/q may be scalar or list/tuple; sequence length is 1..10,000. Nested arrays are not supported by the current conversion loop.
- For discrete cdf/sf, fractional x values are floored before evaluation. This convention must be explicit in output metadata and tests.
- stats returns mean, variance, skewness and excess_kurtosis. Each may be null when SciPy returns a non-finite or unconvertible value.
- interval uses confidence_level default 0.95 and requires 0 < level < 1. Endpoints may be null when infinite/undefined.
- Other operations return a scalar if scalar input was supplied and a list if list/tuple input was supplied. A non-finite/unconvertible result is represented as null with a note.
- The result includes distribution, kind, operation, input, value, parameters, tool and a note for null boundary values.
- There is no logcdf/logsf/rvs/sample operation in this handler. Do not expose additional SciPy methods merely because SciPy supports them.

### 2.3 Required schema branch model

The input contract should have:
- top-level distribution discriminator;
- top-level operation discriminator;
- family-specific parameter object;
- operation-specific argument union: x, q, none, or confidence_level;
- explicit scalar-vs-vector input shape;
- explicit output union for moments, interval, and scalar/vector function result.

Do not make a single parameters object with arbitrary keys. The family-specific schemas must reject both missing required shape parameters and parameters belonging to another family.

The operation × family matrix above is the authoritative current handler matrix. The model must encode the handler's current remapping behavior or a future versioned behavior change must be explicitly approved.

## 3. Hypothesis test — exact 12 branch contracts

Source: src/engines/statistics_engine.py, current main blob SHA 7525f6e4e1c2d0e57bd9becbf7346369449e2f5e.

Shared preamble:
- test is stringified, stripped and lowercased.
- alternative defaults to two-sided and is normalized to lowercase.
- accepted alternatives: two-sided, less, greater.
- directional alternatives are supported only for one_sample_t, independent_t, paired_t, mann_whitney, wilcoxon, fisher_exact and binomial_exact.
- all other tests reject less/greater.
- sample vectors use _finite_sample: list/tuple, default 2..100,000, booleans rejected, float conversion, finite values.
- SciPy is imported lazily by the handler.

| Test discriminator | Required branch fields | Optional/default fields | Extra branch constraints | Statistic output key |
|---|---|---|---|---|
| one_sample_t | values, population_mean | alternative=two-sided; confidence_level=0.95 | values 2..100,000; population_mean finite after float conversion; current handler does not explicitly reject bool for population_mean | statistic |
| independent_t | sample_a, sample_b | equal_var=false; alternative=two-sided; confidence_level=0.95 when CI supported | both samples 2..100,000; equal_var must be bool | statistic |
| paired_t | sample_a, sample_b | alternative=two-sided; confidence_level=0.95 when CI supported | equal lengths; each 2..100,000 | statistic |
| mann_whitney | sample_a, sample_b | alternative=two-sided | each sample 2..100,000 | statistic |
| wilcoxon | sample_a, sample_b | alternative=two-sided | equal lengths; each 2..100,000 | statistic |
| one_way_anova | groups | alternative must be two-sided | groups must be list of 2..100 samples; each sample 2..100,000 | f_statistic |
| kruskal_wallis | groups | alternative must be two-sided | groups must be list of 2..100 samples; each sample 2..100,000 | h_statistic |
| shapiro_wilk | values | alternative must be two-sided | values 3..5,000 | w_statistic |
| chi_square_gof | observed, expected | alternative must be two-sided | each length >=2; equal lengths; observed finite nonnegative integer values; expected finite positive values; totals equal within max(1e-8, 1e-8*sum(observed)) | chi_square_statistic |
| chi_square_independence | contingency | correction=true; alternative must be two-sided | list 2..100 rows; each row 2..100; rectangular; counts finite nonnegative integers; correction must be bool | chi_square_statistic |
| fisher_exact | contingency | alternative=two-sided | exact 2x2 list; values must be integer-valued and nonnegative; bool rejected | odds_ratio |
| binomial_exact | trials, successes | null_probability=0.5; alternative=two-sided | trials integer >=1; successes integer 0..trials; null_probability finite 0..1 | observed_proportion |

### 3.1 Shared output union

Every successful branch returns:
- test;
- branch-specific statistic key;
- p_value in [0,1];
- alternative;
- sample_sizes;
- interpretation limitation;
- tool="SciPy";
- tool_version.

Optional output:
- degrees_of_freedom where SciPy result exposes a finite df;
- confidence_level and confidence_interval only for one_sample_t, independent_t and paired_t when result supports confidence_interval;
- interval endpoints are converted through _json_number and may be null.

The output model must be a discriminated union because statistic field name and sample_sizes semantics vary by test. Do not flatten all statistics into one generic statistic field without a versioned normalization change.

### 3.2 Contract defects and policy gaps

1. one_sample_t inside hypothesis_test converts population_mean with float() but does not explicitly reject bool. True can become 1.0. This differs from the separate one_sample_t_test handler, which rejects bool.
2. binomial_exact converts null_probability with float() and does not explicitly reject bool; boolean values can become 0.0/1.0 and pass the range check.
3. Fisher exact rejects bool explicitly but accepts integer-valued floats because it checks float(value).is_integer().
4. one_way_anova, kruskal_wallis, shapiro_wilk and chi-square tests are two-sided only in this implementation.
5. Equal-variance behavior defaults to Welch's test (equal_var=false) for independent_t. The default is statistically meaningful and must be surfaced.
6. correction defaults true for chi-square independence; the schema/receipt must preserve this setting.
7. The handler does not prove sampling independence, normality, equal-variance assumptions, expected-cell adequacy, random sampling or multiplicity control. Those remain assumption disclosures and evidence/review gates.
8. No multiple-comparison correction is applied by this handler. Do not imply otherwise.
9. No effect size is returned by this generic hypothesis_test path; the separate one_sample_t_test has Cohen's d.

## 4. Global graph_engine — exact source boundary

Source evidence:
- engine_registry.py SHA 92ffa773d1ffc447bb87d98f334a791b5337991c
- graph_lesson.py SHA 0c1d71ee0215b7ec10c6439358c74de4de6a14a8
- graph_spec.py SHA 7c322402c12a6594478deed1413ca51a67626f49

### 4.1 Input contract and normalization

Registry declaration:
- name graph_engine;
- input_fields contains graph_expression;
- output_fields contains steps;
- version 1.0;
- no subject restriction.

Registry wrapper:
- reads graph_expression;
- applies string conversion to data.get(...) or empty string;
- replaces superscript ² and ³ with exponent syntax;
- calls graph_lesson_steps(expression);
- returns ok=bool(steps), steps=steps or [], engine="SymPy graph engine".

The current public tool therefore accepts one expression string; it does not expose xmin/xmax/n even though lower-level build_graph supports them. Current graph_lesson_steps defaults xmin=-5 and xmax=5; build_graph defaults n=240.

### 4.2 Graph expression filter

graph_spec._clean currently:
- stringifies input and normalizes ^, minus, multiplication and division glyphs;
- if '=' appears, keeps only the text after the first equals sign;
- strips whitespace;
- requires 1..80 characters;
- permits only digits, letters, arithmetic operators, parentheses, dot and whitespace;
- rejects double underscore;
- permits only words x, sin, cos, tan, sqrt, exp, log, abs, pi and e;
- limits each digit run to six digits;
- rejects some exponent patterns, including negative integer exponent forms and more than two parenthesized exponent patterns;
- requires exponent values to match a narrow integer literal pattern.

These rules define a constrained expression language, but they do not prove the downstream parser/evaluator is non-executing.

### 4.3 Critical parser/evaluator finding

The graph path calls:
1. SymPy parse_expr in graph_spec.py;
2. SymPy lambdify in graph_spec.py to create a NumPy evaluation function;
3. SymPy parse_expr again in graph_lesson.py.

The official SymPy documentation states that parse_expr uses eval and should not be used on unsanitized input. The official lambdify documentation states that lambdify uses exec and should not be used on unsanitized input. [1][2]

This is a blocker for any claim that graph_engine is a non-executing or inherently safe parser. The lexical allowlist reduces the accepted language but is not a sandbox and has not been proven against parser/evaluator attack cases. Do not claim an exploit has been demonstrated by this audit; the documented eval/exec behavior is sufficient to require security review.

Required next action after owner approval:
- replace parse_expr with a hand-written bounded AST grammar and explicit node interpreter, or another parser whose semantics do not use eval/exec;
- avoid lambdify for learner-controlled expressions unless the security review explicitly accepts and isolates its code-generation boundary;
- execute in a constrained worker with CPU, memory, wall-time and output-byte limits until a safe implementation is independently verified;
- add source-grounded negative tests for identifiers, function calls, attributes, imports, comprehensions, dunder names, nested structures and malformed expressions;
- do not reuse the Python static-analysis capability as proof that graph expressions are safe.

### 4.4 Graph output and resource shape

build_graph:
- samples exactly 240 x positions by default using NumPy linspace;
- current public path uses x range [-5,5];
- invalid range or width >200 resets to [-5,5] in the lower-level helper;
- requires all sampled y values finite and max absolute y <=1e6;
- may emit root points for polynomials degree 1..4, a vertex for degree 2 and an intercept when x=0 lies in the domain;
- returns xs, ys, xmin, xmax, ymin, ymax, points and normalized expression, or None.

graph_lesson_steps:
- derives a table of at most six integer x values, or four sampled values when fewer than two integers are in the domain;
- emits an initial board step, one step per table point, a curve step, optional root step, optional vertex step and final exploration step;
- each step contains say, text, graph and hold;
- each graph state repeats the base xs/ys arrays and includes plotted points, curve state, marks and explore state;
- may return None if graph construction fails, fewer than two table points exist or any downstream exception occurs.

The registry converts None/falsy steps into ok=false and an empty steps list. The declaration output_fields list only says steps; the actual result also contains ok and engine. The final output schema must model the registry envelope separately from the inner graph step schema.

Unresolved resource facts:
- no explicit maximum serialized output bytes;
- no graph AST node/depth cap;
- no measured CPU or memory profile for nested expressions;
- no explicit cap on repeated graph arrays in step payload beyond the fixed 240 samples and generated step count;
- no explicit timeout/cancellation path in the inspected graph helper;
- current parse/evaluation path catches broad Exception and returns None, hiding failure classes.

## 5. Combined contract schema blueprint

### 5.1 Probability distribution
- Discriminator 1: distribution family (16 variants).
- Discriminator 2: operation (10 variants).
- Family-specific parameters object.
- Operation-specific argument branch (x, q, none or confidence_level).
- Scalar/vector argument union.
- Output union: moment summary, interval, or scalar/vector value.
- Explicit nullable numeric semantics for mathematical infinities/undefined values.
- Continuous/discrete family compatibility enforced before SciPy import/call.

### 5.2 Hypothesis test
- Discriminator: test (12 variants).
- Branch-specific sample/count fields and bounds.
- Explicit shared alternative enum with test-specific allowed values.
- Explicit optional defaults equal_var, correction, null_probability and confidence_level.
- Output union with exact statistic key, sample_sizes, optional df and optional CI.
- Assumption disclosure and independent verification remain separate from structural schema.

### 5.3 Graph tool
- Input: bounded graph_expression string only at current public registry boundary.
- Output: registry envelope + list of typed teaching steps + typed graph state.
- Each graph state: x/y sample arrays, domain/range bounds, plotted points, current index, curve state, marks and explore flag.
- Require strict output byte cap and stable failure status.
- Do not expose arbitrary x-range or sample count until those are explicitly typed and resource-admitted.

## 6. Findings

| ID | Severity | Finding | Required gate |
|---|---|---|---|
| D01-383-01 | BLOCKER | graph parser calls parse_expr, which uses eval | replace parser or isolate and complete security review |
| D01-383-02 | BLOCKER | graph evaluator calls lambdify, which uses exec | remove/replace or isolate and approve execution boundary |
| D01-383-03 | BLOCKER | graph AST depth/node and output byte caps are not declared | explicit bounds and isolated measurements |
| D01-383-04 | HIGH | 16 × 10 distribution branch matrix is not represented by current flat declaration | discriminated model union |
| D01-383-05 | HIGH | discrete families permit scale in local allowlist though SciPy discrete semantics do not support scale | family-specific parameter schema |
| D01-383-06 | HIGH | hypothesis_test has 12 distinct branches and dynamic statistic keys | discriminated input/output union |
| D01-383-07 | HIGH | bool can pass as population_mean or null_probability in hypothesis_test | strict field validators / versioned handler correction |
| D01-383-08 | HIGH | statistical assumptions and multiple-testing policy are not enforced by handler | separate verification/display policy |
| D01-383-09 | MEDIUM | graph step output repeats 240-point arrays in multiple steps | serialized size measurement and output cap |
| D01-383-10 | MEDIUM | graph registry output_fields lists steps but handler also returns ok and engine | reconcile declaration and result envelope |

## 7. Golden-vector plan for the branch contracts

Probability distribution:
- every family must have at least one reviewed valid parameter vector and each invalid bound;
- each family must test each compatible operation;
- explicitly test pdf/logpdf remapping for discrete families and pmf/logpmf rejection for continuous;
- test x/q scalar and vector behavior, vector length 1 and 10,000, reject 0 and 10,001;
- test q=0/1 and just outside; x finite boundaries and fractional discrete CDF/SF floor behavior;
- test scale invalid for discrete and positive scale for continuous;
- test infinite moments/interval endpoints mapping to null;
- independent SciPy/R reference vectors are separate from schema tests and require pinned versions.

Hypothesis test:
- one vector per all 12 branches;
- missing each branch-specific required field;
- sample length boundaries and paired-length mismatch;
- unsupported directional alternative for each non-directional test;
- boolean population_mean and null_probability;
- confidence interval branches and non-CI branches;
- exact statistic output key per test;
- SciPy unavailable and non-finite output variants;
- assumption disclosures and multiplicity limitations.

Graph:
- empty/oversized input, every allowed function/operator, disallowed identifier/call/attribute/dunder, deeply nested parentheses, long digit runs, exponent edge cases, malformed equality, divide-by-zero, poles/discontinuities, non-finite output, y magnitude cap, and maximum output size;
- explicit security tests must run in an isolated worker and must not be treated as a normal unit test of parser output alone.

No golden vector values are fabricated in this document. Expected values must come from source-grounded or independent reviewed references.

## 8. Research references

1. SymPy parse_expr documentation warns that parse_expr uses eval and should not be used on unsanitized input: https://docs.sympy.org/latest/modules/parsing.html
2. SymPy lambdify documentation warns that lambdify uses exec and should not be used on unsanitized input: https://docs.sympy.org/latest/modules/utilities/lambdify.html
3. SciPy continuous distribution reference documents the common continuous methods and parameter semantics: https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.rv_continuous.html
4. SciPy discrete distribution reference documents pmf/logpmf, cdf/sf, ppf/isf, stats and interval methods: https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.rv_discrete.html

## 9. Status and next batch

D-01 remains PENDING. The probability distribution and hypothesis-test branch contracts are now enumerated at source level. The graph path has a documented eval/exec security blocker and cannot be described as a non-executing parser. No code, models, schemas, fixtures, tests, dependencies, database, migration, PR, merge or deployment changed.

**Next Batch 384 — D-01 Schema Compatibility, Legacy Coercion Migration and Runtime Enforcement Boundary.**

- Define a compatibility matrix for current handler coercions vs strict typed input models.
- Separate transport JSON parsing, Pydantic validation, semantic validation and handler execution for all 61 contracts.
- Define a versioned transition plan that avoids silently breaking existing clients.
- Specify output normalization/versioning for Chemistry, English, Statistics and graph tool unions.
- Documentation-only; no models, schemas, tests or runtime changes.
