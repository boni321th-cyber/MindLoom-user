# D-01 Graph Interval Arithmetic Soundness, Domain Proof Cases and Discontinuity False-Negative Audit — Batch 436

**Document ID:** MINDLOOM-ARCH-441  
**Research batch:** 436  
**Status:** IN_RESEARCH / DRAFT — interval proof and adversarial audit specification; no implementation/tests created  
**Application source baseline:** main 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Documentation branch:** docs/mindloom-architecture-plan  
**Parent:** Documents 435–440  
**Decision:** Interval implementation and proof policy PENDING owner approval

---

## 1. Executive result

Batch 435 defined a conservative interval/domain analyzer. This batch examines whether that analyzer can actually be sound, where it may falsely accept a singularity, and where interval over-approximation may reject a valid function.

The core rule is:

**A domain analyzer may reject a valid graph when it cannot prove safety, but it must never mark an unsafe interval as proven continuous.**

A finite 240-point sample grid cannot prove that no pole exists between adjacent samples. The graph's domain proof must happen before sampling and must not depend on whether the singularity happens to coincide with a sample.

Recommended first implementation:
- exact rational interval arithmetic for decimal literals and algebraic operations;
- parity-aware power intervals;
- exact polynomial denominator root isolation for supported rational polynomials;
- conservative range checks for transcendental functions;
- explicit unverified status whenever the analyzer cannot prove a safe domain;
- no use of a sample grid as a substitute for domain proof;
- full proof receipt recording each AST node's interval and proof method.

The mpmath interval module is not recommended as the sole production proof engine at this stage: its documentation describes rigorous interval enclosures but also says interval support is experimental and many functions are not fully supported. It may be evaluated as an optional oracle/reference, not assumed safe without version-specific tests.

## 2. Soundness model

Let the requested input interval be X = [a,b]. For every AST node n, the analyzer computes an enclosure I(n) such that all real values of n(x), for x in X and where defined, are contained in I(n).

Three outcomes are required:

| Outcome | Meaning |
|---|---|
| PROVEN_SAFE | The analyzer proves the expression is real, defined and continuous over the entire requested interval and remains within the output bound. |
| PROVEN_UNSAFE | The analyzer proves a domain violation, pole, discontinuity or output-bound violation exists in the interval. |
| UNVERIFIED | The analyzer cannot prove either safety or a specific violation. |

Only PROVEN_SAFE may proceed to graph sampling. PROVEN_UNSAFE and UNVERIFIED both block GraphLesson v1 rendering, but their error codes remain distinct.

A numerical sample that happens to be finite is not evidence of PROVEN_SAFE.

## 3. Arithmetic interval primitives

### 3.1 Exact rational endpoints

Parse decimal literals as exact rational numbers, not binary floats:
- "0.1" becomes 1/10;
- "2.50" becomes 5/2;
- the original literal is preserved for display/audit;
- normalization of trailing zeros does not change the represented rational value.

Use Python standard-library Fraction or a reviewed rational type for exact algebraic interval operations. This avoids early binary rounding in domain checks.

### 3.2 Basic operations

For intervals A=[a1,a2], B=[b1,b2]:

- addition: [a1+b1, a2+b2];
- subtraction: [a1-b2, a2-b1];
- multiplication: min/max of the four endpoint products;
- division: allowed only if 0 is not in B; multiply by the reciprocal interval;
- unary minus: [-a2,-a1].

If an endpoint calculation exceeds configured integer/rational complexity limits, return UNVERIFIED or RESOURCE_LIMIT. Do not coerce to float and continue silently.

### 3.3 Powers

For integer exponent k:
- k=0: interval [1,1], subject to the explicit 0^0 policy;
- positive odd k: endpoint transform preserves ordering;
- positive even k: lower bound is zero if the base interval contains zero; otherwise use the smaller absolute endpoint power; upper bound is the larger absolute endpoint power;
- negative k: require base interval to exclude zero, then apply reciprocal to the positive-power enclosure.

A naive generic interval multiplication A×A for a square can produce [-1,1] for A=[-1,1], although x² is in [0,1]. Use parity-aware powers to avoid unnecessary false rejection.

### 3.4 Outward rounding

When converting exact rational bounds to binary64 for a numerical library:
- lower bounds must be rounded outward/down;
- upper bounds must be rounded outward/up;
- Python math.nextafter can move a float to the adjacent representable value;
- record the conversion policy and precision in the proof receipt.

math.nextafter is a directed step to an adjacent representable float; it does not by itself prove that an arbitrary platform transcendental function returned a correctly rounded value. Do not claim rigorous transcendental enclosures merely by applying nextafter once to math.sin or math.tan.

Python reference:
https://docs.python.org/3.12/library/math.html

## 4. Transcendental interval operations

### 4.1 sin and cos

A universal [-1,1] enclosure is always conservative for real sin/cos, but can be too pessimistic for nested expressions.

Examples:
- log(1+sin(x)) on [0,1] is defined, but a universal sin range [-1,1] yields [0,2] and cannot prove the log argument is strictly positive.
- sqrt(1+cos(x)) on a small interval may be safe, but a broad interval may include zero.

Two levels are proposed:
1. **v1 safe coarse mode:** use conservative ranges and reject if the result is UNVERIFIED.
2. **tighter mode:** evaluate endpoints and include all interior extrema using a certified interval for pi and conservative transcendental bounds.

Do not use a sampled grid to infer sin/cos extrema.

### 4.2 tan

For tan(g(x)), tan is undefined when g(x) equals pi/2 + k*pi for integer k.

The analyzer must:
- derive a conservative enclosure for g(X);
- determine whether any pole value can lie in that enclosure;
- if yes, return PROVEN_UNSAFE;
- if the enclosure is too broad to decide, return UNVERIFIED;
- only proceed when the pole-free interval is proven.

The test must include poles between sample points and poles exactly at endpoints. A pole missed by NumPy sampling still blocks the graph.

### 4.3 sqrt and log

- sqrt(g(X)) requires the lower bound of g(X) to be >=0.
- log(g(X)) requires the lower bound of g(X) to be strictly >0.
- Equality at zero is permitted for sqrt because sqrt is defined and continuous at zero.
- Equality at zero is not permitted for log.

If an interval enclosure crosses zero but the analyzer cannot prove the actual function remains non-negative/positive, return UNVERIFIED rather than guessing.

### 4.4 exp

exp is continuous for all real inputs, but the output must remain within the graph magnitude bound. The analyzer must conservatively prove exp(g(X)) <= 1,000,000 for v1.

If the upper bound cannot be proven within the limit, return OUTPUT_BOUND_UNVERIFIED or PROVEN_UNSAFE.

## 5. Exact polynomial denominator proof

### 5.1 Why interval bounds alone can be insufficient

For denominator x²+1 on [-5,5], parity-aware interval arithmetic gives x² in [0,25], so denominator is in [1,26] and is clearly non-zero.

For denominator x²-1 on [-5,5], the enclosure [-1,24] contains zero. This could be a real pole; exact root analysis confirms roots -1 and 1.

For more complex polynomial denominators, interval arithmetic may include zero even when the polynomial never reaches zero. This is a dependency/over-approximation issue, not proof of a pole.

### 5.2 Exact rational polynomial path

If the denominator AST is a polynomial with rational coefficients:
1. convert AST to an exact rational coefficient list;
2. normalize polynomial degree and leading coefficient;
3. enforce a maximum polynomial degree and coefficient bit-length budget;
4. use a reviewed exact real-root isolation method (e.g. Sturm sequence);
5. count/isolate all real roots in [xmin,xmax];
6. if any root lies in the closed interval, return PROVEN_UNSAFE;
7. if no root lies in the interval and all resource gates pass, denominator non-zero is proven;
8. if degree/coefficients exceed the budget, return UNVERIFIED.

A root exactly at either endpoint is inside the closed domain and must be rejected for division.

Repeated roots require square-free factorization or an equivalent method that correctly counts distinct real root locations. Multiplicity metadata can be separate from the non-zero proof.

### 5.3 Degree and complexity limit

The current expression syntax can create a polynomial degree much larger than the single exponent limit by multiplying or nesting powers. Do not assume exponent <=9 implies polynomial degree <=9.

The exact root-isolation implementation must have:
- maximum polynomial degree;
- maximum coefficient numerator/denominator bit length;
- maximum Sturm sequence size;
- maximum rational-operation budget;
- wall-clock budget.

The exact limits must be selected by benchmark and adversarial tests. Exceeding a limit returns UNVERIFIED/RESOURCE_LIMIT, not "no roots".

## 6. Interval dependency and false-rejection behavior

Interval arithmetic can over-approximate because the same variable appears more than once.

Examples:
- x-x over [-5,5] naively gives [-10,10], although the exact expression is zero.
- x² with a naive interval product can include negative values, although a square is non-negative.
- x²+1 can be proven positive with parity-aware powers.
- (x-2)²+1 can be proven positive with parity-aware powers.

Mitigations:
- special-case integer powers by parity;
- simplify only with safe, exact AST transformations;
- use exact rational polynomial analysis for denominators when interval bounds are inconclusive;
- avoid broad symbolic simplification that changes the expression's domain;
- prefer conservative rejection over an unsafe pass.

Every simplification rule must preserve domain semantics. For example, cancelling a common factor can remove a hole at a point; do not simplify (x²-1)/(x-1) to x+1 over an interval containing x=1 without preserving the excluded point.

## 7. Discontinuity false-negative audit

The audit must specifically prove that the analyzer does not miss singularities because they fall between the 240 sample points.

### 7.1 Required adversarial placements

For each test domain:
- singularity exactly at a sample point;
- singularity exactly halfway between two adjacent sample points;
- singularity very close to a sample point but not equal;
- singularity at xmin;
- singularity at xmax;
- singularity just outside xmin/xmax;
- repeated denominator root;
- near-zero but nonzero denominator minimum.

### 7.2 Required expressions

| Case | Expression/domain | Expected domain proof |
|---|---|---|
| P01 | tan(x), [-5,5] | PROVEN_UNSAFE: pole inside interval |
| P02 | tan(x), [0,1] | PROVEN_SAFE if tan range proof passes |
| P03 | 1/(x-0.1), [-5,5] | PROVEN_UNSAFE: denominator root between samples |
| P04 | 1/(x-0.1), [0.2,5] | PROVEN_SAFE if denominator interval excludes zero |
| P05 | 1/(x²-1), [-5,5] | PROVEN_UNSAFE: two denominator roots |
| P06 | 1/(x²+1), [-5,5] | PROVEN_SAFE: exact denominator positive |
| P07 | 1/(x-5), [-5,5] | PROVEN_UNSAFE: root at closed endpoint |
| P08 | 1/(x-5.0001), [-5,5] | PROVEN_SAFE if output bound also passes |
| P09 | x**-1, [-5,5] | PROVEN_UNSAFE: zero in base interval |
| P10 | x**-1, [1,5] | PROVEN_SAFE |
| P11 | sqrt(x), [-5,5] | PROVEN_UNSAFE/PARTIAL: negative domain |
| P12 | sqrt(x), [0,5] | PROVEN_SAFE |
| P13 | log(x), [0,5] | PROVEN_UNSAFE: zero endpoint and negative values |
| P14 | log(x), [0.1,5] | PROVEN_SAFE |
| P15 | tan(2*x), [0,1] | PROVEN_UNSAFE: transformed argument crosses pole |
| P16 | tan(x²), [-1,1] | PROVEN_SAFE if argument enclosure is [0,1] |
| P17 | tan(x²), [-5,5] | PROVEN_UNSAFE: transformed argument crosses pole |
| P18 | (x²-1)/(x-1), [-5,5] | PROVEN_UNSAFE: removable hole at x=1 remains excluded |
| P19 | 1/(x²+0.0001), [-5,5] | PROVEN_SAFE if exact positive lower bound and output limit pass |
| P20 | 1/(x²-0.0001), [-5,5] | PROVEN_UNSAFE: close roots at ±0.01 |

The P18 case is important: algebraic cancellation must not erase the original denominator's excluded point.

## 8. Proof receipt

Every PROVEN_SAFE result should include a bounded proof receipt:

- grammar_version;
- AST hash;
- requested/effective domain;
- domain analyzer version;
- per-node interval enclosure or proof method;
- denominator polynomial degree and coefficient budget result;
- root-isolation receipt when used;
- transcendental pole-check receipt;
- output-bound proof;
- interval precision/outward-rounding policy;
- proof outcome;
- explicit list of conservative assumptions;
- dependency/runtime identity only where a numerical library was used.

Do not expose internal source text, secrets or arbitrary stack traces in public API errors. Keep the detailed receipt in privacy-safe server diagnostics; return a compact reason code to the learner.

## 9. Mpmath interval arithmetic evaluation

mpmath documents interval arithmetic as providing enclosing intervals for mathematical results, but its current documentation also warns that interval support is experimental and that many functions do not fully support intervals.

Reference:
https://mpmath.readthedocs.io/en/stable/contexts.html

Therefore:
- do not make mpmath.iv the only production proof boundary without a dedicated compatibility audit;
- if evaluated, pin its version and test every function used by the graph grammar;
- compare interval enclosures against exact rational/algebraic fixtures;
- verify trig pole checks and endpoints;
- ensure interval operations remain conservative under the exact Render Python/runtime;
- retain an UNVERIFIED outcome for unsupported functions.

The standard-library math.nextafter function can expand floating-point endpoints to adjacent representable values, but it is not by itself a rigorous enclosure for every platform transcendental function.

## 10. Proof soundness test strategy

### 10.1 Positive proof tests

- exact rational polynomial denominator with no roots;
- denominator x²+1;
- denominator x²+0.0001;
- sqrt(x) on [0,5];
- log(x) on [0.1,5];
- tan(x) on [0,1];
- tan(x²) on [-1,1];
- exp(x) on [-5,5].

For each, compare the proof receipt with independent exact/interval calculations.

### 10.2 Negative proof tests

- tan pole inside interval;
- denominator root at a non-grid point;
- denominator root exactly at a sample;
- denominator root at an endpoint;
- sqrt/log partial domain;
- negative power with zero in base interval;
- output range exceeds magnitude bound;
- root isolation exceeds resource budget;
- transcendental interval cannot be proven.

### 10.3 Metamorphic tests

- shifting the interval so a pole moves from just outside to just inside must change PROVEN_SAFE to PROVEN_UNSAFE;
- scaling x bounds without changing a function's domain validity must preserve domain status;
- equivalent canonical spellings must produce the same AST/domain proof;
- whitespace and approved Unicode operator aliases must not change AST semantics;
- algebraic cancellation must not erase excluded points;
- a sample-grid size change must not alter domain proof status;
- changing the number of samples must not turn an unsafe domain into a safe one.

## 11. False-negative and false-positive accounting

| Metric | Definition | Acceptance |
|---|---|---|
| unsafe_acceptance | known unsafe interval marked PROVEN_SAFE | 0 |
| safe_rejection | known safe interval marked PROVEN_UNSAFE/UNVERIFIED | measured and minimized, not hidden |
| proof_coverage | supported AST/domain cases with PROVEN_SAFE/UNSAFE result | 100% of declared v1 grammar corpus |
| unverified_rate | declared v1 cases that remain UNVERIFIED | reported by function family |
| resource_abort_rate | cases that exceed proof budget | measured, no success fallback |
| sample_grid_independence | domain result changes when sample count changes | 0 |

The most important release metric is unsafe_acceptance=0. A low false-positive rate is desirable, but never at the cost of certifying an unsafe domain.

## 12. Priority findings

| ID | Severity | Finding |
|---|---|---|
| IV436-01 | CRITICAL | Domain proof must precede sampling; finite samples cannot detect every pole between points. |
| IV436-02 | HIGH | Floating-point interval endpoints require outward rounding; nextafter alone does not certify transcendental accuracy. |
| IV436-03 | HIGH | mpmath interval support is documented as experimental and cannot be assumed complete for all graph functions. |
| IV436-04 | HIGH | Polynomial denominator proof requires exact root isolation and explicit degree/coefficient budgets. |
| IV436-05 | HIGH | Algebraic cancellation must preserve holes in the original function domain. |
| IV436-06 | MEDIUM | Interval dependency can falsely reject valid functions; use parity-aware powers and exact polynomial fallbacks. |
| IV436-07 | MEDIUM | Domain proof receipt and unsafe_acceptance accounting are not implemented. |

## 13. Recommended decisions

1. Use exact rational arithmetic for decimal literals and polynomial denominator analysis.
2. Use parity-aware interval powers and conservative operation bounds.
3. Reject or mark UNVERIFIED when transcendental range proof cannot establish domain safety.
4. Keep tan poles, denominator roots and closed-interval endpoints inside the domain check.
5. Preserve removable holes; do not cancel away domain exclusions.
6. Keep sample-grid size completely separate from domain proof.
7. Do not adopt experimental interval dependencies as sole safety gates.
8. Require zero unsafe acceptance on the declared v1 grammar corpus before graph capability can be READY.

## 14. Acceptance gates

- [ ] Every AST operation has a conservative interval extension.
- [ ] Rational endpoints are exact before conversion to float.
- [ ] Float conversion is outward-rounded and recorded.
- [ ] Transcendental functions have a proven conservative enclosure or return UNVERIFIED.
- [ ] tan poles are checked over the full argument range.
- [ ] denominator roots are isolated exactly within declared polynomial budgets.
- [ ] repeated roots and endpoint roots are handled.
- [ ] removable singularities retain excluded domain points.
- [ ] interval dependency false rejections are measured and documented.
- [ ] domain proof is independent of the number and placement of sample points.
- [ ] no known unsafe case is marked PROVEN_SAFE.
- [ ] mpmath.iv is not used as sole production proof without its own audit.
- [ ] no source, parser, tests, dependencies, frontend, CI, worker, migration, PR, merge or deployment changed.

## 15. Status and next batch

The interval proof design is conservative by intent. Exact rational arithmetic is preferred for algebraic domains; transcendental cases must use proven enclosures or remain UNVERIFIED. A sample-grid check is never accepted as a domain proof.

**Next Batch 437 — D-01 Graph Domain Proof Corpus, Independent Differential Oracle and Release Evidence Receipt.**

- Build a source-derived finite proof corpus for all grammar functions and domain boundaries.
- Define differential comparison between the domain analyzer, independent scalar evaluator and exact polynomial root oracle.
- Specify proof-corpus provenance, versioning and review requirements.
- Define release evidence receipt and block READY status on any unsafe acceptance.
- Documentation-only; no parser, code, tests, dependencies, frontend, CI, worker or deployment changes.
