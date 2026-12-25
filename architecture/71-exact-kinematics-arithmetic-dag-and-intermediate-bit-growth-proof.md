# 71 — Exact Kinematics Arithmetic DAG & Intermediate Bit-Growth Proof

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 68 — bounded exact arithmetic for the 1D kinematics kernel  
**Document ID:** MINDLOOM-KINEMATICS-ARITHMETIC-DAG-071  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — symbolic growth bounds derived; implementation and benchmark proof pending  
**Parent documents:** 00, 28, 40, 46, 55, 56, 58, 63, 64, 65, 66, 67, 68, 69, 70  
**Repository:** boni321th-cyber/MindLoom-user  
**Branch:** docs/mindloom-architecture-plan  
**Source inspected:** CPython 3.12 Lib/fractions.py, blob SHA e3a8bbcfb3ea5e016b218a69487983b97250433d  
**Change type:** Documentation only. No application code, tests, dependencies, database, merge or deployment changed.

---

## 0. Executive result

Batch 67 established how to bound each exact numeric token before constructing a Fraction. This batch derives the next bound: how numerator and denominator bit lengths grow through the current 1D constant-acceleration calculation.

The key result is that the kernel's fixed, low-dimensional arithmetic graph can be bounded symbolically. A single maximum input bit length B yields conservative intermediate bounds:

- final velocity: approximately 3B bits;
- displacement: approximately 5B bits;
- average velocity computed as s/T: approximately 6B bits;
- average velocity computed through the algebraically equivalent form u + aT/2: approximately 3B bits.

The coefficients above are conservative symbolic upper bounds for normalized rational inputs with numerator and denominator bit lengths no greater than B. They are not measured memory costs, and they do not include Python object overhead, temporary multiplication workspace, concurrency or serialization.

**Important implementation finding:** CPython 3.12 Fraction arithmetic performs cross-products, GCD reductions and integer multiplications internally. Those intermediate allocations occur before the Fraction result is returned. Therefore a post-operation check such as `if result.numerator.bit_length() > limit` is too late to guarantee pre-allocation safety.

**Recommended direction:** define a small budget-aware rational arithmetic layer for the fixed kinematics expression DAG. It should estimate every product/sum before allocation, preserve exact arithmetic for the oracle, and keep a separate independently written formula path for cross-checking. Do not assume that the smaller final result implies smaller intermediate work; cancellation can make the final value tiny after very large intermediate terms.

No numeric bit caps, memory budgets, CPU budgets or concurrency limits are approved here.

## 1. Source and arithmetic model

### 1.1 CPython Fraction implementation

Inspected:
- CPython ref: `3.12`
- File: `Lib/fractions.py`
- Blob SHA: `e3a8bbcfb3ea5e016b218a69487983b97250433d`

The source documents and implements rational arithmetic using GCD-based optimizations:
- addition/subtraction computes a GCD of denominators and may form cross-products;
- multiplication cross-cancels numerator/denominator factors before multiplying;
- division cross-cancels factors before multiplying;
- the constructor normalizes numerator/denominator with `math.gcd`;
- `_from_coprime_ints` bypasses normalization and assumes its arguments are already coprime.

These optimizations reduce common intermediate sizes but do not establish a caller-controlled maximum bit length. A caller cannot ask the standard Fraction operator to reject before every internal product.

### 1.2 Rational input representation

Represent each exact input as a normalized pair:

[
x = n_x/d_x
]

with:
- (d_x > 0);
- (gcd(|n_x|,d_x)=1);
- (B(n)=operatorname{bit_length}(|n|));
- (B(d)=operatorname{bit_length}(d)).

For the symbolic equal-bound derivation, assume:

[
B(n_x) le B,quad B(d_x) le B
]

for each of (u), (a) and (T).

The exact token preflight in doc 70 supplies these input bit bounds. Unit conversion factors must also be included in the relevant operand bounds.

## 2. Primitive integer growth rules

For nonnegative bit-length bounds p and q:

### 2.1 Multiplication

If (B(x)le p) and (B(y)le q), then:

[
B(xy) le p+q
]

This is a safe upper bound because (|x|<2^p) and (|y|<2^q).

### 2.2 Addition/subtraction

[
B(x+y) le max(B(x),B(y))+1
]

The extra bit accounts for carry. Cancellation may produce a much smaller result, but it cannot be relied on to reduce the pre-allocation bound.

### 2.3 Rational multiplication

For (x=n_x/d_x), (y=n_y/d_y), a conservative unreduced bound is:

[
B(n_{xy}) le B(n_x)+B(n_y)
]

[
B(d_{xy}) le B(d_x)+B(d_y)
]

GCD cross-cancellation may lower these bounds. Admission must not depend on cancellation being available.

### 2.4 Rational addition

A conservative common-denominator representation is:

[
x+y = rac{n_xd_y+n_yd_x}{d_xd_y}
]

Thus:

[
B(n_{x+y}) le max(B(n_x)+B(d_y),B(n_y)+B(d_x))+1
]

[
B(d_{x+y}) le B(d_x)+B(d_y)
]

CPython's implementation uses denominator GCD to reduce some intermediate sizes, but the simple bound remains safe for preflight.

### 2.5 Rational division

For (y
e0):

[
x/y = rac{n_xd_y}{d_xn_y}
]

A conservative bound is:

[
B(n_{x/y}) le B(n_x)+B(d_y)
]

[
B(d_{x/y}) le B(d_x)+B(n_y)
]

The denominator sign must be normalized after the operation, and zero division must be rejected before the reciprocal product.

## 3. Exact expression DAG for linear kinematics

Inputs:
- (u): initial velocity;
- (a): constant acceleration;
- (T): elapsed time, with (Tge0).

Equations:
- (v = u+aT);
- (s = uT+rac12aT^2);
- (ar v = s/T) for (T>0).

Let all six input numerator/denominator bit lengths be at most B.

### 3.1 Product aT

[
aT = rac{n_a n_T}{d_a d_T}
]

Bounds:
- numerator: (2B);
- denominator: (2B).

### 3.2 Final velocity v = u + aT

Using the conservative common-denominator form:

[
v = rac{n_u(d_a d_T)+(n_a n_T)d_u}{d_u d_a d_T}
]

Bounds:
- first numerator product: (3B);
- second numerator product: (3B);
- numerator sum: (3B+1);
- denominator: (3B).

Therefore:

[
B(n_v)le 3B+1,quad B(d_v)le 3B
]

### 3.3 First displacement term uT

[
uT=rac{n_u n_T}{d_u d_T}
]

Bounds:
- numerator: (2B);
- denominator: (2B).

### 3.4 Second displacement term one-half aT-squared

[
rac12aT^2 =
rac{n_a n_T^2}{2d_a d_T^2}
]

Bounds:
- numerator: (3B);
- denominator: (3B+1).

### 3.5 Displacement sum

Use the common denominator:

[
s =
rac{2n_u n_T d_a d_T^2+n_a n_T^2d_u d_T}
{2d_u d_a d_T^3}
]

Conservative bounds:
- first numerator term: (1+B+B+B+2B=5B+1);
- second numerator term: (B+2B+B+B=5B);
- numerator sum: at most (5B+2);
- denominator: at most (1+B+B+3B=5B+1).

Therefore:

[
B(n_s)le 5B+2,quad B(d_s)le 5B+1
]

This is a conservative expression-DAG bound before any common-factor reduction. It is not a claim that every real input reaches the bound.

## 4. Average velocity: avoid unnecessary rational growth

The obvious implementation computes:

[
ar v = s/T
]

Using the displacement bounds and division bounds:

[
B(n_{ar v})le (5B+2)+B=6B+2
]

[
B(d_{ar v})le (5B+1)+B=6B+1
]

However, for constant acceleration and (T>0):

[
ar v = rac{s}{T} = u+rac12aT
]

This second exact expression has a smaller conservative DAG:
- (aT) has numerator/denominator bounds (2B,2B);
- multiplication by one-half increases denominator bound by at most one bit;
- adding (u) yields numerator at most (3B+2), denominator at most (3B+1).

Therefore the oracle can compute average velocity using (u+aT/2) and separately cross-check (s/T) in a test/reference path. This reduces routine exact arithmetic growth without changing mathematical semantics.

Important:
- do not compute average velocity at (T=0);
- the exact value is undefined at zero duration under the existing contract;
- an optimization must not change the output status.

## 5. Cancellation and the false comfort of a small result

Displacement contains a sum of signed terms:

[
s = uT+rac12aT^2
]

If the two terms nearly cancel, the exact result can be small even when both products are large.

Consequences:
- budget the unreduced products and common-denominator sum, not just the final numerator/denominator;
- do not infer low computational cost from a small final displacement;
- do not use a rounded float sign when the exact result is near zero;
- preserve an exact sign or certified interval for reversal/endpoint classification.

A separate error-bound policy is still required for any binary64 fast path. The exact arithmetic DAG budget is not a floating-point forward-error proof.

## 6. Unit-conversion growth

An exact unit factor (r=p/q) changes the operand's bit budget.

For a value (x=n/d) converted by (p/q):

[
x' = rac{np}{dq}
]

Conservative bounds:
- numerator: (B(n)+B(p));
- denominator: (B(d)+B(q)).

The unit registry must therefore publish, for each exact conversion factor:
- numerator bit length;
- denominator bit length;
- source/standard identifier;
- dimension and direction;
- version.

Do not assume every conversion factor is a small integer or that a chained conversion has no growth. Normalize the conversion graph to a single canonical factor and avoid unnecessary conversion chains.

## 7. Budget-aware rational operations

### 7.1 Why post-operation checks are insufficient

This pattern is not a safe pre-allocation guard:

```python
result = left * right
if result.numerator.bit_length() > LIMIT:
    reject()
```

The potentially large multiplication has already happened. The same problem applies to Fraction addition's cross-products and exponentiation.

### 7.2 Required checked operation interface

Candidate internal operations:

- `checked_add(x, y, budget)`
- `checked_sub(x, y, budget)`
- `checked_mul(x, y, budget)`
- `checked_div(x, y, budget)`
- `checked_pow_small(x, exponent, budget)`
- `checked_scale10(x, exponent, budget)`

Each operation must:
1. inspect normalized operand bit lengths;
2. calculate a conservative upper bound for every intermediate;
3. reject before multiplication/addition/power if any bound exceeds budget;
4. use GCD cross-cancellation where it can safely reduce work;
5. perform the operation;
6. assert the actual result respects the derived bound;
7. account for temporary integers and cumulative operation budget;
8. return a typed budget-exceeded status, not MemoryError as ordinary control flow.

This layer should be small and specialized. Do not create a generic symbolic algebra framework for a three-variable kernel.

### 7.3 GCD ordering

CPython Fraction uses GCD to reduce some cross-products:
- addition: GCD of denominators before cross multiplication;
- multiplication: cross-cancel numerator/other-denominator pairs;
- division: cross-cancel numerator pairs and denominator pairs.

MindLoom may reuse the mathematical optimization, but the checked layer must preflight both:
- the GCD operands;
- the post-cancellation products.

Do not rely on a probabilistic expectation that random integers are coprime. Worst-case inputs may be intentionally constructed to avoid cancellation.

## 8. Memory and CPU accounting

A bit-length bound gives a lower-level size estimate, not a full Python process RSS estimate.

For an integer with B bits, raw magnitude storage is approximately B/8 bytes, plus object header and allocator overhead. Arithmetic may temporarily hold:
- both operands;
- one or more product buffers;
- sum/carry buffers;
- GCD division temporaries;
- normalized result integers;
- previous DAG nodes that remain live;
- serialization copies.

Therefore a conservative request memory model must be based on a measured peak-live-object profile, not simply the final numerator/denominator size.

Concurrency multiplies per-request peak usage. The admission controller must separately cap the number of simultaneous exact-oracle calculations.

CPU cost depends on:
- bit lengths;
- multiplication/division algorithms and thresholds in the target CPython build;
- GCD behavior;
- number of DAG nodes;
- interval candidate count;
- output formatting.

Do not hard-code assumptions about CPython's internal multiplication thresholds as stable API. Measure the actual Python 3.12 target image.

## 9. Separate budgets for nominal and interval calculations

The nominal kernel has a fixed, small arithmetic DAG. The interval/path-distance extension has additional work:
- corner evaluation;
- stationary-time computation;
- rational comparisons;
- squared algebraic-membership checks;
- integer square roots for (sqrt2) enclosures;
- multiple candidate comparisons;
- branch-aware reversal/path-distance logic.

Therefore:
- `KINEMATICS_NOMINAL_EXACT_V1` and `KINEMATICS_INTERVAL_EXACT_V1` require distinct operation budgets;
- interval calculations must count the maximum candidate set and all exact comparisons;
- a request must not silently escalate from nominal to interval mode without passing the second budget;
- if the interval proof exceeds budget, return NEEDS_REVIEW or an explicit unsupported-precision status.

## 10. Independent verification design

The same exact arithmetic library must not be treated as independent merely because two functions call it.

Candidate cross-checks:
1. Primary reference: exact rational DAG for v and s.
2. Alternate identity: (ar v=u+aT/2).
3. Independent formula check: (s/T=(u+v)/2) for (T>0).
4. Metamorphic checks:
   - (T=0Rightarrow s=0, v=u), average velocity undefined;
   - (a=0Rightarrow v=u, s=uT, ar v=u) for (T>0);
   - (u=0Rightarrow s=rac12aT^2);
   - (v=u+aT);
   - (s/T=(u+v)/2) for (T>0);
   - sign and reversal classification agrees with exact endpoints/turning time.

For genuinely independent oracle assurance, at least one reference path should be implemented separately or validated against a trusted external oracle in the evaluation suite. Shared helpers and shared input normalization must be accounted for as common-mode failure risk.

## 11. Required adversarial acceptance matrix

Future tests must include:
- numerator and denominator at each bit-budget boundary;
- all input denominators pairwise coprime (maximizes cross-product growth);
- shared factors that exercise GCD cross-cancellation;
- near-total cancellation in displacement;
- large same-sign terms that force a carry bit;
- exact zero from cancellation;
- large exact intermediate but small final result;
- average velocity through both formulas;
- zero time and positive near-zero time;
- unit conversion factors with nontrivial numerator/denominator;
- arithmetic budget exhaustion before multiplication;
- nominal budget pass but interval budget fail;
- output formatting capped after exact calculation;
- high concurrency with exact-oracle admission saturation.

Tests must assert that rejected operations do not allocate the oversized intermediate. Use an instrumented checked-arithmetic layer or explicit operation trace to verify this property.

## 12. Open evidence gates

- exact checked-arithmetic prototype;
- formal proof review of all bit-length formulas;
- proof that all operation nodes and temporary products are included;
- Python 3.12 target-runtime CPU/RSS benchmarks;
- peak-live-object measurement under concurrency;
- cancellation and adversarial GCD benchmark;
- separate nominal and interval budget measurements;
- serialization and output formatting budget verification;
- independent Physics/numerical-analysis reviewer sign-off.

No memory or CPU number is approved by this document.

## 13. Batch exit gate

This research pass establishes symbolic upper bounds for the nominal 1D constant-acceleration rational DAG and identifies why post-operation checks are insufficient. It also distinguishes the lower-cost exact average-velocity identity from the more expensive displacement-then-division path.

It does **not** establish a measured safe input size, production arithmetic implementation, deployment capacity or owner approval.

## 14. References

1. CPython 3.12 `Lib/fractions.py`: https://github.com/python/cpython/blob/3.12/Lib/fractions.py
2. Python 3.12 Fraction documentation: https://docs.python.org/3.12/library/fractions.html
3. Python 3.12 integer/string conversion limit: https://docs.python.org/3.12/library/stdtypes.html#integer-string-conversion-length-limitation
4. CVE-2020-10735: https://www.cve.org/CVERecord?id=CVE-2020-10735
5. NIST DLMF §3.1: https://dlmf.nist.gov/3.1
6. MindLoom docs 55, 56, 58, 62, 69 and 70.

---

**Final status:** IN_RESEARCH / DRAFT. Symbolic bit-growth bounds proposed; numeric budgets, implementation, tests and benchmarks remain pending. No application code, tests, dependencies, database, merge or deployment changed.
