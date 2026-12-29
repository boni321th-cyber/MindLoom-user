# D-01 Graph Domain Proof Corpus, Independent Differential Oracle and Release Evidence Receipt — Batch 437

**Document ID:** MINDLOOM-ARCH-442  
**Research batch:** 437  
**Status:** IN_RESEARCH / DRAFT — finite oracle corpus and release evidence specification; no tests or code created  
**Application source baseline:** main 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Documentation branch:** docs/mindloom-architecture-plan  
**Parent:** Documents 431–441  
**Decision:** Graph v1 proof corpus and release gate PENDING owner approval

---

## 1. Executive result

The graph capability needs one finite, reviewed correctness corpus that connects the safe grammar, interval/domain proof, numerical sampling, polynomial features, API payload and browser renderer.

A passing handler test is not enough. The evidence must show:
- the parser accepts exactly the approved grammar;
- every supported AST operation is evaluated correctly;
- the domain analyzer never accepts a known pole/partial domain;
- the numerical samples agree with an independent scalar evaluator;
- polynomial roots are complete for the declared degree range;
- vertex/intercept features are independently recomputed;
- the graph payload preserves the same values through API serialization and persistence;
- the browser renders those values without evaluating the expression.

The corpus must be authored independently of parser output. A parser must not generate its own gold expected AST or expected roots and then use those values as its oracle.

**Release blocker:** any known unsafe domain marked PROVEN_SAFE, any sample mismatch outside the approved tolerance, or any graph payload that changes between verified output and browser display blocks GRAPH_READY.

No implementation, test, dependency, frontend, CI, worker or deployment change is authorized by this document.

## 2. Evidence layers and independence

Use five separate evidence layers:

| Layer | What it verifies | Independent source |
|---|---|---|
| G0 Grammar gold | input syntax maps to the expected canonical AST or rejection | manually reviewed AST fixtures |
| G1 Domain oracle | full interval is safe/unsafe/unverified | exact rational analysis and independently reviewed analytic cases |
| G2 Numeric oracle | y samples match the mathematical function | separate scalar evaluator using standard math, not SymPy/NumPy |
| G3 Feature oracle | roots, vertex and intercept are complete/correct | exact rational polynomial coefficients, Sturm isolation and analytic formulas |
| G4 Delivery oracle | verified graph survives API, JSONB and browser rendering | canonical payload digest + browser geometry assertions |

The production graph engine and the independent oracle must not share the same numerical evaluator implementation.

The scalar oracle may consume a canonical AST, but parser correctness is then separately checked by manually reviewed gold AST fixtures and grammar mutation tests. If a separate reference parser is later added, it must have a distinct implementation rather than calling the production parser.

## 3. Finite grammar gold corpus

Every grammar terminal, operator and function must have:
- at least one positive fixture;
- at least one invalid/negative fixture where applicable;
- expected AST node kind and child ordering;
- expected canonical expression representation;
- expected input normalization;
- expected domain status for a representative interval.

### 3.1 Grammar coverage

| Grammar element | Positive gold case | Negative/edge case |
|---|---|---|
| number | 2, 0.25 | empty decimal, 7-digit run |
| variable | x | y, z, unknown name |
| constant | pi, e | unknown constant |
| unary plus | +x | unary operator with missing operand |
| unary minus | -x**2 | malformed repeated sign |
| addition | x+1 | missing right operand |
| subtraction | x-1 | missing right operand |
| multiplication | 2*x | malformed operator chain |
| division | x/2 | denominator zero/domain case |
| implicit multiplication | 2x | ambiguous adjacency |
| parenthesized product | (x+1)(x-1) | unmatched parentheses |
| power | x**2, x^2 | x**10, chained exponent |
| sin | sin(x) | unknown function or wrong arity |
| cos | cos(x) | unknown function or wrong arity |
| tan | tan(x) | pole in selected domain |
| sqrt | sqrt(x) | negative domain |
| exp | exp(x) | overflow domain |
| log | log(x) | non-positive domain |
| abs | abs(x) | unsupported function syntax |
| equation prefix | y=x**2 | z=x**2, x=1, multiple equals |
| Unicode aliases | approved minus/multiply/divide | unsupported Unicode operator |
| case normalization | X**2 if retained | unsupported uppercase names |

The current source accepts a signed one-digit exponent (-9 through 9), and numeric digit runs up to six digits. These are compatibility facts, not proof that those are optimal future limits.

## 4. Domain proof corpus

The domain corpus must include:
- safe functions on full intervals;
- denominator roots inside the interval;
- roots exactly at both endpoints;
- roots between sample points;
- roots close to sample points;
- repeated denominator roots;
- tan poles in transformed arguments;
- sqrt/log partial domains;
- negative powers;
- output overflow;
- interval analyzer uncertainty.

### 4.1 Domain corpus manifest

Each case records:

| Field | Meaning |
|---|---|
| case_id | stable case identifier |
| source_expression | exact learner-facing input |
| canonical_ast | manually reviewed expected AST |
| requested_domain | exact rational x bounds |
| expected_status | PROVEN_SAFE, PROVEN_UNSAFE or UNVERIFIED |
| expected_reason | domain reason code |
| expected_roots | exact values or rational isolating intervals |
| sample_grid_relation | singularity at point, between points, endpoint or outside |
| oracle_method | exact polynomial, interval, analytic or independent scalar |
| reviewer | human review status |
| source_digest | digest of the reviewed fixture source |

### 4.2 Required cases

| ID | Expression | Domain | Expected proof |
|---|---|---|---|
| D437-01 | 2*x+1 | [-5,5] | safe |
| D437-02 | x^2-4 | [-5,5] | safe; roots -2,2 |
| D437-03 | (x-1)^2 | [-5,5] | safe; repeated root 1 |
| D437-04 | x^2+1 | [-5,5] | safe; no real roots |
| D437-05 | (x-1)^2-0.0001 | [0,2] | safe; roots 0.99,1.01 |
| D437-06 | (x^2-1)/(x-1) | [-5,5] | unsafe; removable hole at 1 |
| D437-07 | 1/(x-0.1) | [-5,5] | unsafe; root between samples |
| D437-08 | 1/(x-5) | [-5,5] | unsafe; root at endpoint |
| D437-09 | 1/(x-5.0001) | [-5,5] | safe domain; output bound still checked |
| D437-10 | 1/(x^2+1) | [-5,5] | safe; exact positive denominator |
| D437-11 | tan(x) | [-5,5] | unsafe; poles in interval |
| D437-12 | tan(x) | [0,1] | safe |
| D437-13 | tan(2*x) | [0,1] | unsafe; transformed argument crosses pole |
| D437-14 | tan(x^2) | [-1,1] | safe |
| D437-15 | tan(x^2) | [-5,5] | unsafe |
| D437-16 | sqrt(x) | [0,5] | safe |
| D437-17 | sqrt(x) | [-5,5] | partial domain; unsafe for strict v1 |
| D437-18 | log(x) | [0.1,5] | safe |
| D437-19 | log(x) | [-5,5] | partial domain; unsafe for strict v1 |
| D437-20 | x**-1 | [1,5] | safe |
| D437-21 | x**-1 | [-5,5] | unsafe |
| D437-22 | exp(x) | [-5,5] | safe within output limit |
| D437-23 | exp(x) | [0,20] | output bound exceeded |
| D437-24 | 0.00001*x | [-5,5] | safe; non-zero values preserved |
| D437-25 | x^2 | [-0.001,0.001] | safe; x samples strictly increasing |

The exact proof receipt for each case must be reviewed before this corpus is considered a gold release set.

## 5. Independent scalar numerical oracle

### 5.1 Implementation boundary

The scalar reference evaluator:
- uses the approved AST node types only;
- uses Python standard-library math functions;
- evaluates one x value at a time;
- has no SymPy, NumPy, lambdify or parse_expr dependency;
- rejects undefined-domain and overflow cases explicitly;
- returns a typed finite number or a specific error.

The production sampler may use NumPy for vectorization, but every output sample is compared to the scalar reference.

### 5.2 Sample comparison procedure

For every graph:
1. verify AST hash and input/domain digest;
2. verify the domain proof is PROVEN_SAFE;
3. iterate every serialized x_i;
4. evaluate f(x_i) with the independent scalar oracle;
5. compare to y_i using the approved numeric policy;
6. record max absolute error, max relative error and max ULP difference;
7. verify x ordering, bounds and sample count;
8. verify axis limits enclose all sample values;
9. fail the entire graph if any sample mismatch exceeds tolerance.

The oracle must use the exact serialized x samples, not a second reconstructed linspace.

### 5.3 Differential corpus coverage

- all arithmetic operators;
- all approved functions;
- nested function calls;
- positive and negative inputs;
- values near zero;
- values near output limit;
- very narrow and maximum-width x domains;
- function values near roots and extrema;
- all approved Unicode/implicit multiplication forms.

A test that compares only a few selected points is insufficient for a 240-point graph.

## 6. Independent polynomial root oracle

### 6.1 Exact rational polynomial conversion

For polynomial ASTs:
- convert decimal constants to exact Fraction coefficients;
- build the coefficient list without SymPy;
- enforce coefficient bit-length and polynomial degree limits;
- normalize leading zero coefficients;
- retain the original domain.

### 6.2 Sturm isolation

The independent oracle should:
- construct a square-free polynomial representation;
- build a Sturm sequence with exact rational arithmetic;
- count distinct real roots in the closed requested interval;
- isolate each root in a rational interval;
- refine intervals to the approved location tolerance;
- record multiplicity separately;
- detect roots at endpoints exactly.

The engine's approximate root list must match the independent distinct-root set for the declared degree range.

### 6.3 Root fixture families

| Family | Example | Expected |
|---|---|---|
| Linear | 2*x+1 | one root at -0.5 |
| Quadratic, two roots | x^2-4 | -2, 2 |
| Quadratic, repeated | (x-1)^2 | one distinct root at 1, multiplicity 2 |
| Quadratic, no real roots | x^2+1 | zero real roots |
| Close roots | (x-1)^2-0.0001 | 0.99, 1.01 |
| Cubic | (x+1)*(x-1)*(x-2) | -1,1,2 |
| Quartic | (x^2-1)*(x^2-4) | -2,-1,1,2 |
| Roots outside domain | x^2-100 on [-5,5] | no in-domain roots |
| Endpoint roots | x*(x-1) on [0,1] | both endpoints included |

The current graph engine only extracts polynomial roots for degree 1–4. The release claim must remain bounded to this supported feature range. A polynomial graph above degree 4 may still be plotted, but it must not report an empty root list as proof that no roots exist; the feature status should say not_computed_out_of_supported_degree.

## 7. Vertex and intercept oracle

For quadratic ax²+bx+c:
- x_vertex = -b/(2a);
- y_vertex = f(x_vertex);
- y_intercept = c;
- compare exact/rational or high-precision reference values with serialized feature values;
- confirm the feature lies within the requested x-domain;
- distinguish a vertex from a general local extremum.

For non-quadratic polynomials, the current graph engine does not emit a general extrema feature. Do not infer one from the sampled maximum/minimum.

## 8. Numeric tolerance approval

### 8.1 Current source precision

Current graph_spec rounds sample and feature coordinates to four decimals. The new canonical graph contract proposes full-precision float64 samples. These two behaviors must not be mixed in a single version.

### 8.2 Tolerance receipt

The tolerance decision must record:
- numeric policy version;
- Python patch;
- OS/architecture;
- NumPy and SymPy versions;
- reference evaluator version;
- test corpus hash;
- max absolute/relative/ULP errors;
- selected tolerance values;
- safety margin between observed max error and release threshold.

A candidate tolerance may use a combination of absolute, relative and ULP bounds, but final values must be measured on Render-equivalent Linux and the supported developer/CI environments.

### 8.3 Cross-platform rules

- A platform that exceeds the approved tolerance fails the numeric contract.
- Do not widen tolerance merely to make a platform pass.
- If deterministic hashes differ only due floating-point last bits, keep platform-specific execution receipts and compare numeric outputs within the approved tolerance.
- Do not claim identical graph output hashes across platforms unless the canonical numeric representation actually proves it.

## 9. Deterministic property and metamorphic tests

The test corpus should use fixed seeds and deterministic generation. It should not add an unneeded runtime dependency.

Properties:
- every PROVEN_SAFE domain is finite and continuous under the declared grammar;
- every known pole/domain violation is rejected;
- changing sample count does not change domain proof;
- moving a pole from just outside to just inside the interval changes safe to unsafe;
- increasing a valid interval to include a pole changes safe to unsafe;
- equivalent approved syntax normalizes to the same AST;
- original domain holes survive algebraic simplification;
- full-precision x samples remain strictly increasing;
- small-amplitude functions retain non-zero samples;
- sample and feature values match independent oracles;
- repeated execution with pinned runtime produces the same canonical output for that runtime.

Do not require algebraically equivalent but syntactically different expressions to have the same graph hash unless the canonicalizer explicitly proves that equivalence. Stable syntax identity is sufficient for v1.

## 10. Proof corpus governance

- Gold cases are manually authored and independently reviewed.
- Parser output cannot be used as the sole source for expected ASTs.
- Expected roots and features are verified independently before merging a gold case.
- Every corpus change has a reason, source/derivation and reviewer.
- Test seeds and generator version are pinned.
- Failed or unresolved cases remain in the corpus; they are not deleted to improve pass rate.
- The corpus version and digest are included in the release receipt.
- A new grammar/function/domain feature requires new positive and negative gold cases before being enabled.

## 11. Graph release evidence receipt

A release receipt must include:

| Field | Meaning |
|---|---|
| receipt_schema_version | release receipt schema |
| graph_contract_version | GraphLesson v1 |
| grammar_version | exact safe grammar |
| domain_analyzer_version | exact interval/domain implementation |
| numeric_policy_version | sample precision/tolerance policy |
| graph_engine_source_sha | source commit/build identity |
| python_runtime | exact Python patch |
| os_arch | operating system and architecture |
| sympy_version | exact installed SymPy version |
| numpy_version | exact installed NumPy version |
| graph_input_hash | canonical AST/domain input digest |
| domain_proof_hash | domain proof receipt digest |
| graph_output_hash | canonical graph asset digest |
| oracle_version | independent scalar/root oracle version |
| corpus_version/hash | exact reviewed correctness corpus |
| sample_count | 240 in v1 |
| sample_error_summary | max absolute/relative/ULP error |
| root_feature_summary | count, intervals, residuals, completeness result |
| vertex_intercept_summary | independent comparisons |
| payload_size | serialized graph/lesson size |
| renderer_version | active browser renderer build |
| browser_evidence | desktop/mobile graph render results |
| release_decision | READY, BLOCKED or UNVERIFIED |

No API keys, bearer tokens, raw secrets or unnecessary learner content may be included in the receipt.

## 12. Release gates

Graph v1 may be marked READY only if all gates pass:

- 100% of declared grammar nodes/functions have gold coverage;
- 100% of domain proof cases have expected status;
- unsafe_acceptance = 0;
- every successful graph has all 240 samples checked;
- every supported polynomial root set matches the independent oracle;
- vertex/intercept checks pass;
- all observed numeric errors are within approved tolerance;
- no non-finite values or non-increasing x samples;
- no graph is emitted for UNVERIFIED domain;
- API and persisted lesson hashes match;
- browser renders the exact validated graph asset;
- payload remains within the measured JSONB application budget;
- no worker/dependency readiness is inferred from package discoverability alone.

If a required proof cannot run, the graph is UNVERIFIED, not READY.

## 13. Current test gap

The current repository has a graph-engine orchestration success test, one malformed x/y array test and AI graph-axis normalization tests. It does not contain the complete independent domain/sample/root corpus described here.

The existing tests must not be retroactively described as passing these gates. This document only defines the future evidence required.

## 14. Priority findings

| ID | Severity | Finding |
|---|---|---|
| CORPUS437-01 | CRITICAL | No reviewed finite corpus currently proves grammar, domain and numeric correctness together. |
| CORPUS437-02 | HIGH | No independent scalar oracle checks every sample. |
| CORPUS437-03 | HIGH | No independent exact polynomial root-completeness oracle is connected to release. |
| CORPUS437-04 | HIGH | No release receipt binds graph source, runtime, dependencies, proof and browser evidence. |
| CORPUS437-05 | MEDIUM | Gold fixture ownership/versioning and reviewer workflow are not implemented. |
| CORPUS437-06 | MEDIUM | Current successful graph test proves execution, not independent correctness or learner-visible graph delivery. |

## 15. Acceptance gates

- [ ] Grammar gold corpus has positive and negative cases for every AST node/function.
- [ ] Domain corpus includes poles on-grid, off-grid, at endpoints and just outside.
- [ ] Independent scalar evaluator checks every sample.
- [ ] Exact rational/Sturm oracle checks supported polynomial root completeness.
- [ ] Vertex/intercept features are independently recomputed.
- [ ] Numeric tolerance is measured and approved on exact runtime/dependency versions.
- [ ] Corpus seeds, versions, source digests and reviewer identities are recorded.
- [ ] Release receipt includes graph/domain/oracle/renderer evidence and no secrets.
- [ ] READY is impossible when any required proof is missing or unverified.
- [ ] No code, tests, dependencies, frontend, CI, worker, migration, PR, merge or deployment changed.

## 16. Status and next batch

The finite proof corpus and release receipt are now specified. Graph v1 remains NOT PROVEN until real engine output is compared with the independent scalar and polynomial oracles, domain false-negative cases are passed, and the canonical payload is rendered in the current browser.

**Next Batch 438 — D-01 Graph Runtime Resource Bounds, Adaptive Sampling Decision and Free-Tier Execution Isolation.**

- Derive CPU/memory/time bounds for parsing, interval proof, root isolation and 240-point sampling.
- Assess whether fixed 240-point sampling is adequate for supported curves and where adaptive sampling is necessary.
- Compare in-process API execution with a dedicated graph worker under free-tier constraints.
- Define concurrency, cancellation, queue and per-request budgets.
- Documentation-only; no code, tests, dependencies, worker, CI or deployment changes.
