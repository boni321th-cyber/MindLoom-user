# D-01 Graph Correctness Oracle, Property-Based Boundary Matrix and Numerical Tolerance Protocol — Batch 434

**Document ID:** MINDLOOM-ARCH-439  
**Research batch:** 434  
**Status:** IN_RESEARCH / DRAFT — independent correctness protocol; no tests or code created  
**Application source baseline:** main 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Documentation branch:** docs/mindloom-architecture-plan  
**Parent:** Documents 431–438  
**Decision:** Graph numerical precision, oracle implementation and domain-continuity behavior remain PENDING owner approval

---

## 1. Executive result

The graph implementation has a correctness risk that ordinary "the handler returned steps" tests do not expose.

The source rounds every x and y sample to four decimal places. Because the x-domain may be any positive width, a narrow interval can produce repeated x values after rounding. A very small-amplitude function can have every y sample rounded to zero while the axis bounds still reflect the unrounded function. The standalone graph renderer interpolates between adjacent x values, so repeated x coordinates can create a zero-width interpolation interval. This is a concrete numerical representation mismatch, not merely a theoretical precision preference.

The current graph builder also allows tan and division expressions but produces one continuous sample curve without a domain-segmentation contract. A pole between sample points can be missed by the finite grid, so a line may bridge a discontinuity. The current y-magnitude guard does not prove that the function is continuous between samples.

Root/vertex evidence is also weaker than it first appears: graph_spec calls SymPy Poly.nroots() with defaults, then classifies roots as real when the imaginary component is below 1e-9. SymPy documents nroots as approximate and notes numerical noise can appear as a small imaginary component for a true real root. This threshold must not be treated as a universal root-correctness guarantee.

**Recommended direction:**
- preserve full-precision float64 x/y samples in the canonical graph payload; round only display labels;
- keep 240 samples fixed for the first contract version until profiling justifies a change;
- add a dependency-independent scalar reference evaluator and exact/interval-based polynomial checks;
- verify samples, roots, vertices, intercepts, axes and discontinuity handling separately;
- never draw a continuous curve across an unverified domain discontinuity;
- define tolerance from the current serialization precision and measured cross-platform numeric differences, not from arbitrary constants.

No code, test, dependency, frontend, worker or deployment changes are authorized by this document.

## 2. Source facts and correctness boundary

### 2.1 Current graph computation

- graph_spec uses SymPy to parse and analyze the expression.
- It uses lambdify with the NumPy backend to evaluate 240 samples by default.
- It returns x/y samples rounded to four decimal places.
- It computes axis bounds from the unrounded NumPy y array.
- It derives roots for polynomial degree 1–4 using Poly.nroots().
- It derives a quadratic vertex using -b/(2a).
- It adds a y-intercept when the x-domain includes zero.
- graph_lesson_steps independently computes a small teaching table using SymPy substitution.
- The graph state currently stores the full sample arrays and staged point/curve state.

The production correctness claim must be limited to the actual supported expression grammar and bounded x-domain. It must not claim general symbolic graph correctness.

### 2.2 Current numerical root behavior

The graph source calls Poly.nroots() without explicit precision or maxsteps. SymPy's documented defaults are 15 digits and 50 iterations. The code accepts a candidate as real only when abs(imaginary_part) < 1e-9.

SymPy's documentation explicitly notes that nroots can return small imaginary numerical noise for roots that are mathematically real. It recommends real_roots() when exact real-root classification is required, followed by numerical evaluation if coordinates are needed.

References:
- SymPy polynomial root guide: https://docs.sympy.org/latest/guides/solving/find-roots-polynomial.html
- SymPy nroots reference: https://docs.sympy.org/latest/modules/polys/reference.html

The current 1e-9 imaginary threshold is an implementation heuristic. It is not an independently verified tolerance for every supported polynomial or coefficient condition.

## 3. Four-decimal rounding failure modes

### 3.1 Narrow x-domain

The current x-domain accepts any xmin < xmax unless its span exceeds 200. It then creates 240 samples and rounds each x to four decimal places.

The nominal sample spacing is:

[
\Delta x = \frac{x_{max}-x_{min}}{239}
]

Four-decimal rounding has a 0.0001 display quantum. If the nominal spacing is smaller than that quantum, adjacent serialized x values can collapse to the same value. A sufficient span threshold to avoid this particular collision under ideal rounding is greater than 239 × 0.0001 = 0.0239, but imposing that as a domain restriction would unnecessarily reject valid narrow mathematical intervals.

The better contract is to preserve full-precision x samples and keep display formatting separate.

### 3.2 Small-amplitude functions

A function whose y-values lie within approximately ±0.00005 can have every returned y sample rounded to zero, while ymin/ymax are calculated from the unrounded values.

The result can contain:
- a non-zero y-axis range;
- a flat zero sample array;
- a graph that no longer represents the function.

This is not repaired by a more tolerant output validator. The precision loss happens before validation.

### 3.3 Required precision decision

For the not-yet-implemented GraphLesson v1:
- serialize x/y samples as full-precision finite binary64 values;
- do not round samples before verification or storage;
- keep two-decimal labels as display-only text;
- define a numeric policy version in the graph contract;
- if compatibility with an existing consumer requires four-decimal arrays, expose a separate display/legacy projection, not the authoritative sample data.

This is a deliberate new contract, not a silent in-place change to existing persisted lessons. Legacy lessons remain unchanged.

## 4. Independent sample oracle

### 4.1 Required separation

The current engine uses:
- SymPy parse_expr for parsing;
- SymPy transformations for implicit multiplication and caret conversion;
- SymPy lambdify for code generation;
- NumPy for vector evaluation.

The independent sample oracle must not reuse:
- SymPy parse_expr;
- SymPy lambdify;
- NumPy evaluation;
- graph_spec's _clean function as its only parser;
- the same generated function object.

### 4.2 Recommended reference evaluator

Create a separately reviewed, bounded expression grammar that produces a small typed AST. A scalar evaluator then interprets that AST using only approved standard-library math operations.

Supported grammar should match the graph contract:
- numeric constants;
- variable x;
- constants pi and e;
- unary plus/minus;
- addition, subtraction, multiplication, division;
- bounded integer exponentiation;
- sin, cos, tan, sqrt, exp, log and abs.

The parser and evaluator must:
- reject unknown names and functions;
- reject attributes, indexing, comprehensions, imports, strings, booleans and arbitrary calls;
- enforce expression length, token, AST-node, depth and exponent limits;
- never call eval, exec, compile, parse_expr or lambdify;
- return an explicit domain/overflow result instead of NaN/Infinity.

The engine and oracle may share the written grammar specification, but the oracle's parser/evaluation path must be separately implemented and tested. Otherwise a shared parser bug could make both implementations agree incorrectly.

### 4.3 Sample comparison

For each serialized x_i:
1. evaluate the expression independently using the scalar evaluator;
2. compare the expected y_i to the engine's y_i;
3. reject any non-finite value;
4. record the maximum absolute and relative error;
5. compare every sample, not only a subset;
6. preserve the exact input digest and runtime/dependency receipt.

The reference evaluator must use the exact serialized x values, not reconstruct x values from rounded display labels.

## 5. Numerical tolerance protocol

### 5.1 Separate error sources

Tolerance must distinguish:
- floating-point evaluation difference between NumPy and the independent scalar math implementation;
- binary64 serialization round-trip;
- any intentional sample rounding;
- root solver error;
- display label rounding.

Display label precision is not a numerical correctness tolerance.

### 5.2 Sample tolerance

For the current four-decimal output, the rounding quantization alone can contribute up to 0.00005 absolute error, before implementation differences. That is one reason to stop rounding authoritative samples.

For full-precision GraphLesson v1, define a mixed comparison:

[
|y_{engine}-y_{oracle}| \leq \max(\mathrm{atol},\mathrm{rtol}\cdot|y_{oracle}|, k\cdot\mathrm{ulp}(y_{oracle}))
]

where:
- atol is measured for near-zero values and the supported function set;
- rtol is measured across the supported magnitude range;
- k is selected from cross-platform test results;
- all three values are versioned with the numeric policy.

Do not select arbitrary atol/rtol values and call them proven. The first implementation review should collect observed errors across Windows CI and Render's Linux runtime, then set a conservative bound that remains much smaller than the visual error budget.

### 5.3 Root/vertex tolerances

Root correctness has two distinct tests:
1. **Residual:** the independent evaluator at a returned root must satisfy a scale-aware |f(r)| bound.
2. **Location/completeness:** the returned root set must match independently known/isolateable real roots in the requested interval.

A small residual alone does not prove that all roots were found. A near-real complex root can have a small residual, and repeated roots may be ill-conditioned.

For vertex:
- compare x_v with the independent quadratic formula;
- compare y_v with independent scalar evaluation at x_v;
- verify derivative/turning-point behavior where applicable;
- distinguish local vertex from global extrema for non-quadratic functions.

For intercept:
- compare y(0) with the independent scalar evaluator only when zero is in-domain and the expression is defined there.

### 5.4 Root solver source limitation

SymPy nroots is approximate. The current 1e-9 imaginary-part filter can:
- accept a numerically near-real complex root;
- reject a true real root whose computed imaginary noise exceeds the threshold;
- produce unstable classification for ill-conditioned/repeated roots.

Use a separately implemented polynomial oracle:
- parse bounded polynomial coefficients into exact rational values where possible;
- use exact rational polynomial arithmetic and a Sturm-sequence/root-isolation method for real-root count and intervals;
- refine each isolated interval with a bounded scalar method;
- compare the engine's reported roots to those independent intervals.

For non-polynomial roots, use bounded interval/bracketing checks and explicitly limit the claim to the roots detected under the documented method. Do not claim global root completeness for arbitrary transcendental functions.

## 6. Domain and discontinuity correctness

### 6.1 Current risk

The allowed graph grammar includes division and tan. The current output is a single xs/ys sequence, and no explicit curve-segment or discontinuity representation exists.

A finite sample grid can miss a singularity between adjacent samples. For example:
- tan(x) has vertical asymptotes inside common intervals such as [-5,5];
- a rational denominator may have a pole between grid points even when no sample equals the pole;
- connecting adjacent finite values across a pole creates a false continuous curve.

The y-magnitude threshold catches some extreme values, but cannot prove continuity between samples.

### 6.2 Domain policy options

Option A — Strict continuous-domain v1:
- prove the function is defined and continuous over the entire requested closed interval;
- reject expressions with an in-domain pole or unsupported domain boundary;
- simplest initial contract and safest graph semantics.

Option B — Segmented graph v2:
- analyze domain boundaries and singularities;
- emit multiple disjoint curve segments;
- represent each segment as an inclusive sample-index range;
- never connect across a singularity;
- label excluded intervals/holes;
- test the segmentation against an independent domain oracle.

Recommendation: start with Option A for the first verified graph capability. Add segmented discontinuous graphs only after the domain-analysis contract is complete.

### 6.3 Function-specific cases

| Function family | Example | Required behavior |
|---|---|---|
| Polynomial | x^2, x^3-2x | full interval if numeric bounds are valid |
| Trigonometric continuous | sin(x), cos(x) | sample and compare |
| Trigonometric with poles | tan(x) over interval containing pi/2+k*pi | reject or segment; never connect across pole |
| Rational with pole | 1/(x-0.1) over interval containing 0.1 | reject or segment |
| Rational defined on domain | 1/(x^2+1) | sample and compare |
| Square root | sqrt(x) on interval including negative x | explicit domain result; do not silently omit invalid samples |
| Logarithm | log(x) on interval including non-positive x | explicit domain result |
| Exponential overflow | exp(x) over large positive domain | bounded overflow result |
| Small amplitude | 0.00001*x | preserve non-zero sample values |
| Narrow domain | x^2 over [-0.001,0.001] | preserve strictly increasing x values |
| Constant | 2 | finite non-degenerate y-axis bounds |

A graph can be mathematically defined but not continuous on the full requested interval. The API must distinguish invalid expression, partial domain and discontinuity, rather than return a generic graph failure.

## 7. Property-based and boundary matrix

Use a deterministic bounded grammar generator with fixed seeds. A new Hypothesis dependency is not required for the first evidence suite; if Hypothesis is later selected, it must be a test-only dependency and the generated cases must remain reproducible.

### 7.1 Valid expression families

- constants and x;
- linear and quadratic polynomials;
- cubic and quartic polynomials with known roots;
- products with repeated roots;
- rational functions with denominator non-zero on the interval;
- sin/cos;
- sqrt/log on domains where defined;
- exp within bounded output;
- abs and mixed arithmetic;
- implicit multiplication and caret normalization.

### 7.2 Boundary and adversarial expression families

- empty expression and whitespace;
- maximum length and one character above;
- unknown identifiers/functions;
- excessive exponent;
- deep nesting and high AST node count;
- division by zero at a sample and between samples;
- tan pole exactly on and between sample points;
- sqrt/log domain boundary;
- high growth and overflow;
- very small y amplitude;
- narrow x interval;
- x interval exactly at and just beyond the 200-unit span;
- reversed, NaN and infinite bounds;
- constant function and near-constant function;
- near-real complex polynomial roots;
- repeated and closely spaced roots.

### 7.3 Required deterministic properties

For every successful graph:
- xs and ys have exactly 240 entries in v1;
- every x/y value is a strict finite JSON number;
- xs are strictly increasing;
- x endpoints equal the effective x bounds within the declared numeric policy;
- all x values lie within the effective domain;
- y samples remain within the declared magnitude bound;
- axis bounds enclose every sample;
- graph feature references are valid;
- no curve segment crosses a detected domain discontinuity;
- graph state indexes remain within sample/feature arrays;
- repeated execution under pinned inputs and dependencies produces the same canonical graph hash.

For every rejected graph:
- failure code identifies the exact class (syntax, bounds, domain, overflow, resource, dependency or verification);
- no partial graph is labelled READY;
- no model-generated graph draw is accepted as a substitute;
- the API returns a safe, explicit text-only alternative where permitted.

## 8. Recommended real correctness corpus

Use a compact, reviewed corpus of mathematically meaningful expressions:

| Group | Expression | Independent expected property |
|---|---|---|
| Linear | 2*x+1 | slope, y-intercept and one root |
| Quadratic | x^2-4 | roots -2 and 2; vertex (0,-4) |
| Repeated root | (x-1)^2 | one distinct root at 1; multiplicity tracked separately if supported |
| No real roots | x^2+1 | no real roots |
| Close roots | (x-1)^2-0.0001 | roots near 0.99 and 1.01 |
| Cubic | (x+1)*(x-1)*(x-2) | three known real roots |
| Quartic | (x^2-1)*(x^2-4) | four known real roots |
| Trigonometric | sin(x) | pointwise scalar oracle |
| Pole | tan(x) | discontinuity detection on a domain containing pi/2 |
| Rational pole | 1/(x-0.1) | pole detection at 0.1 |
| Rational continuous | 1/(x^2+1) | finite pointwise oracle |
| Small magnitude | 0.00001*x | non-zero samples preserved |
| Narrow interval | x^2 on [-0.001,0.001] | strictly increasing x samples |
| Domain error | sqrt(x) on [-5,5] | explicit partial/invalid domain |
| Log domain | log(x) on [-5,5] | explicit domain rejection or segmentation |

These are real mathematical cases, not dummy outputs. Expected values must be independently computed and manually reviewed before the corpus becomes a release oracle.

## 9. Independent-oracle design for roots and features

### 9.1 Polynomial root oracle

For polynomial expressions:
- parse the bounded AST into rational coefficients;
- normalize coefficient order;
- construct exact rational polynomial representation;
- use an independent real-root isolation algorithm (e.g. Sturm sequence);
- isolate all real roots in the requested interval;
- refine root intervals to the approved tolerance;
- compare the graph engine root list with the isolated intervals;
- test multiplicity separately from distinct root positions.

This avoids using SymPy nroots as both implementation and oracle.

### 9.2 Vertex and intercept oracle

For a quadratic ax^2+bx+c:
- vertex x = -b/(2a);
- vertex y = a*x^2+b*x+c using exact/rational arithmetic where possible;
- y-intercept = c;
- verify all points are in the requested domain before inclusion.

For other polynomial degrees, do not label a stationary point as a quadratic vertex. A future general extrema feature requires a separate derivative/root contract.

### 9.3 Transcendental function oracle

Use the independent scalar evaluator with Python math for pointwise checks. For root completeness, use bounded bracketing/interval methods and only claim roots that are proven by the declared algorithm. Do not infer no roots from a coarse sample grid.

## 10. Platform and dependency reproducibility

The current graph execution uses SymPy and NumPy, while Render production is Linux and developer/CI environments may include Windows. Numerical libraries and platform math implementations can differ slightly.

Required evidence:
- exact Python patch version;
- exact SymPy/NumPy versions;
- OS and architecture;
- wheel/build identity;
- numeric policy version;
- sample/oracle maximum error;
- root/feature error;
- canonical graph hash.

Run the same deterministic corpus on:
- Render-equivalent Linux/Python runtime;
- Windows developer environment if supported;
- the CI compatibility matrix.

A cross-platform hash may be too strict for raw floating-point samples if platform results differ by a few ULP. In that case:
- use a deterministic canonical quantization policy only after accuracy review; or
- keep the numeric output hash platform-specific and compare within the declared tolerance.

Do not weaken correctness checks merely to force identical hashes across platforms.

## 11. Current test coverage gap

Existing tests cover:
- graph-engine orchestration success with a real graph request;
- rejection of unequal x/y array lengths;
- finite/default axis normalization in AIEngine.

They do not establish:
- independent sample correctness;
- narrow-domain x uniqueness after four-decimal rounding;
- small-amplitude preservation;
- root completeness or multiplicity;
- tan/rational pole detection;
- sqrt/log partial-domain behavior;
- exact cross-platform tolerances;
- full graph output digest stability;
- browser curve correctness across discontinuities.

The future test suite must use the real graph implementation and independent expected results. Do not replace missing coverage with mocked graph arrays.

## 12. Priority findings

| ID | Severity | Finding |
|---|---|---|
| ORACLE434-01 | CRITICAL | Four-decimal x rounding can collapse samples in narrow but currently accepted domains. |
| ORACLE434-02 | HIGH | Four-decimal y rounding can erase small-amplitude functions while axis bounds still use unrounded values. |
| ORACLE434-03 | HIGH | tan/rational poles between samples can be missed; a single continuous curve can bridge a discontinuity. |
| ORACLE434-04 | HIGH | SymPy nroots is approximate; the fixed 1e-9 imaginary threshold is not a universal real-root proof. |
| ORACLE434-05 | HIGH | Current tests lack an independent scalar sample oracle and polynomial root completeness oracle. |
| ORACLE434-06 | MEDIUM | Current x/y arrays and axis bounds are derived from different precision representations. |
| ORACLE434-07 | MEDIUM | Platform/dependency versions and numeric tolerance are not part of a graph correctness receipt. |
| ORACLE434-08 | MEDIUM | Current graph test proves successful execution, not mathematical or visual correctness. |

## 13. Recommended decisions

1. Use full-precision float64 samples for GraphLesson v1; keep display labels separately rounded.
2. Keep sample count fixed at 240 for v1 until resource and visual profiling supports a different count.
3. Start with a strict continuous-domain contract; reject/label unsupported discontinuities rather than draw across them.
4. Use a separately implemented scalar reference evaluator for every sample.
5. Use exact rational/Sturm root isolation for polynomial root completeness fixtures.
6. Define tolerance only after measuring cross-platform error; record the measured maximum and chosen margin.
7. Keep SymPy/NumPy as the execution engine only behind mandatory input validation and bounded runtime controls.
8. Do not call a graph READY until sample, feature, domain and output-schema verification all pass.

## 14. Acceptance gates

- [ ] Full-precision samples preserve strictly increasing x values for valid narrow intervals.
- [ ] Small-amplitude functions do not collapse to a false flat line.
- [ ] Every graph sample is checked by an independent scalar evaluator.
- [ ] Polynomial roots are checked against an independent real-root isolation oracle.
- [ ] Vertex and intercept coordinates are independently recomputed.
- [ ] Repeated/near-real roots have explicit classification and tolerance.
- [ ] tan and rational discontinuities are rejected or represented as separate segments.
- [ ] sqrt/log domain errors are explicit.
- [ ] Numeric tolerances are measured on the exact Render Python/OS/dependency stack.
- [ ] Graph correctness receipt includes source input, runtime, dependency, oracle and output digests.
- [ ] Existing legacy four-decimal graph data is not silently reinterpreted.
- [ ] No source, tests, dependencies, frontend, CI, worker, migration, PR, merge or deployment changed.

## 15. Status and next batch

The current graph pipeline cannot yet claim independently verified mathematical correctness. The strongest issues are four-decimal sample collapse, unsegmented discontinuities and the lack of an independent root/sample oracle.

**Next Batch 435 — D-01 Graph Domain Analysis, Discontinuity Segmentation and Safe Expression Grammar.**

- Define a dependency-independent expression AST and domain-analysis contract.
- Specify safe handling for tan poles, rational denominator roots, sqrt/log domain boundaries and division by zero.
- Decide whether v1 rejects non-continuous domains or emits segmented curves.
- Define the exact relationship between domain analysis, SymPy parsing, NumPy sampling and the independent oracle.
- Documentation-only; no parser, code, tests, dependencies, frontend, CI or deployment changes.
