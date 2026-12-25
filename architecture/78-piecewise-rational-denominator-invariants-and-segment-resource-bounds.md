# 78 — Piecewise Rational Denominator Invariants & Segment-Count Resource Bounds

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 75 — exact resource-growth proof for piecewise motion  
**Document ID:** MINDLOOM-PIECEWISE-RATIONAL-RESOURCE-078  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — denominator invariant proposed; proof review and benchmarks pending  
**Parent documents:** 00, 46, 69, 70, 71, 72, 73, 75, 76, 77  
**Runtime target:** Python 3.12  
**Change type:** Documentation only. No application code, tests, dependencies, database, merge or deployment changed.

---

## 0. Executive result

A naïve recurrence analysis of piecewise rational motion can make denominator growth appear quadratic in segment count. The current numeric grammar and candidate unit registry permit a stronger invariant.

If:
- learner numeric values are finite decimal/scientific-notation lexemes (not arbitrary slash fractions);
- all accepted unit-conversion denominators contain only prime factors 2, 3 and 5;
- the only rational constants introduced by the kinematics formulas are also 2/3/5-smooth (notably 1/2);
- every rational operation is reduced exactly;

then the denominators of **nominal time, velocity and displacement** remain 2/3/5-smooth. Addition takes the least common multiple of these smooth denominators, so the maximum prime exponents—not the product of all denominators—control denominator size.

For n segments with bounded per-input coefficient/exponent budgets:
- total elapsed-time denominator size is bounded independently of n by the maximum input denominator exponents;
- velocity/displacement denominator exponents are bounded by the maximum expression degree (roughly 2E and 3E plus the half factor), not by nE;
- numerator bit length grows with the number of summed segment terms by at most an additive (O(log n)), after fixed per-term product bounds.

This gives a potentially strong low-memory path for nominal piecewise displacement and velocity.

**Important exception:** path distance across reversals introduces turning times (	au_*=-v/a), whose denominators may contain prime factors from acceleration numerators. Across many segments these arbitrary primes can accumulate in the exact sum. Path-distance and target-event budgets must therefore remain separate from the nominal displacement budget.

The invariant fails if arbitrary rational input syntax (e.g. 1/7) or new unit factors with non-2/3/5 denominator primes are enabled. The input grammar and unit registry are therefore part of the resource-safety proof, not independent convenience features.

No segment count, token budget or bit limit is approved here.

## 1. Source constraints that enable the invariant

### 1.1 Decimal lexemes

A finite decimal value can be written:

[
x=C	imes10^e
]

for integer coefficient C and integer exponent e.

- If e≥0, the value is an integer multiple of a power of ten.
- If e<0, its reduced denominator divides (10^{-e}=2^{-e}5^{-e}).
- Decimal input therefore introduces no denominator prime other than 2 or 5.

This relies on parsing a decimal lexeme, not accepting an arbitrary rational string such as `1/7`.

### 1.2 Candidate unit registry

Doc 72's candidate exact factors use denominators such as:
- 18 = 2×3²;
- 3125 = 5⁵;
- 1250 = 2×5⁴;
- 100, 1000 = powers of 2 and 5;
- 12960 = 2⁵×3⁴×5.

All candidate denominators are 2/3/5-smooth. The factor numerators may contain other primes, but numerator primes do not break the denominator invariant.

### 1.3 Formula constants

The constant-acceleration equations introduce 1/2. This adds one factor of 2 to a denominator, still within the same prime set.

The invariant requires:
- no π, irrational unit factor or arbitrary symbolic constant;
- no user-supplied arbitrary denominator;
- exact rational normalization after each operation;
- a versioned unit registry that rejects any factor outside the approved denominator-prime set.

## 2. Smooth-denominator definition

A positive integer d is 2/3/5-smooth if:

[
d=2^{e_2}3^{e_3}5^{e_5}
]

for nonnegative integers (e_2,e_3,e_5).

For a rational number n/d in reduced form, define its denominator-exponent vector:

[
mathbf e(d)=(e_2,e_3,e_5)
]

Operations:
- multiplication adds exponent vectors;
- division subtracts numerator factors and may add denominator factors from the divisor numerator;
- addition uses the LCM of denominators, which takes the componentwise maximum of exponent vectors;
- multiplication by 1/2 adds one to the 2 exponent;
- reduction can only decrease exponents.

The denominator size in bits is bounded by:

[
B_d le e_2 + lceil e_3log_2 3ceil+lceil e_5log_2 5ceil
]

Use integer upper approximations in code, not floating-point logarithms at a security boundary.

## 3. Nominal piecewise state equations

For segment i:
- duration (Delta t_i);
- constant acceleration (a_i);
- start velocity (v_i);
- start position (x_i).

[
v_{i+1}=v_i+a_iDelta t_i
]

[
x_{i+1}=x_i+v_iDelta t_i+rac12a_iDelta t_i^2
]

Cumulative elapsed time:

[
T_n=sum_{i=1}^nDelta t_i
]

Velocity can also be written:

[
v_n=v_0+sum_{i=1}^n a_iDelta t_i
]

Position can be written as:

[
x_n=x_0+v_0T_n+
sum_{i=1}^n a_iDelta t_i
left(T_n-t_{i,start}-rac12Delta t_iight)
]

These expanded expressions show that every term is a product of a bounded number of input rationals and a cumulative-time rational. They do not multiply all segment denominators together.

## 4. Denominator exponent bound

Assume every input rational (initial state, each acceleration, each duration, and each unit factor) has denominator exponents bounded by:

[
e_2le E_2,quad e_3le E_3,quad e_5le E_5
]

### 4.1 Cumulative time

A sum of smooth-denominator durations has a denominator equal to the LCM of their denominators after reduction.

Therefore:

[
mathbf e(T_n)le(E_2,E_3,E_5)
]

independent of n.

### 4.2 Velocity

Each product (a_iDelta t_i) has denominator exponent vector at most:

[
(2E_2,2E_3,2E_5)
]

Adding any number of such products uses LCM, so:

[
mathbf e(v_n)le(2E_2,2E_3,2E_5)
]

plus any separately declared initial-velocity bound, which is already included in E.

This bound is independent of n.

### 4.3 Displacement

Each term:
- (v_0T_n) has denominator exponent vector at most 2E;
- (a_iDelta t_iT_n) has denominator exponent vector at most 3E;
- the factor 1/2 adds one to the 2 exponent.

The addition of all segment terms again uses componentwise maximum, not a product of all term denominators.

A conservative bound is:

[
mathbf e(x_n)le(3E_2+1,3E_3,3E_5)
]

subject to the initial-position denominator being included in E.

This is a symbolic bound for the restricted grammar/registry, not a measured implementation result.

### 4.4 What would break it

The proof does not apply if:
- a learner can enter `1/7`;
- a unit factor introduces denominator prime 7 or another unsupported prime;
- a dynamic conversion factor is generated from arbitrary user text;
- an irrational conversion constant is treated as rational;
- a new formula introduces arbitrary division by a user-controlled rational numerator;
- a code path skips Fraction normalization.

Any such feature requires a new denominator budget proof.

## 5. Numerator growth with segment count

Denominator smoothness alone does not bound numerator size.

Assume:
- each input coefficient numerator has at most B bits;
- each input denominator exponent vector is bounded by E;
- each segment contributes a fixed number of products;
- the segment count is n.

Each velocity term (a_iDelta t_i) has a numerator bit bound O(B+E). Summing n such terms adds at most (lceillog_2 nceil) bits beyond the maximum aligned term bound.

Each displacement term has a fixed-degree product involving (a_i), (Delta t_i) and cumulative time. The number of terms is n, so summing them again adds logarithmic growth in n after alignment to the common smooth denominator.

Thus, for nominal velocity/displacement under the restricted denominator invariant:

[
B_{numerator}=O(B+E+log n)
]

with fixed constants determined by the expression degree and unit-factor bounds.

This is a symbolic asymptotic statement. The exact coefficient constants must be derived from the concrete checked-arithmetic DAG and formally reviewed before implementation.

## 6. Why generic Fraction recurrence can obscure the tighter bound

A generic upper-bound recurrence that treats every denominator as unrelated may estimate:

[
B(d_{x,new})le B(d_x)+B(d_{Delta x})
]

at every segment, producing a quadratic-looking worst-case sum.

That bound is safe for arbitrary unrelated rational denominators, but it ignores the restricted 2/3/5-smooth denominator structure.

The implementation should not blindly rely on the tighter bound unless it enforces the invariant. Two acceptable approaches:

1. **Enforced smooth-denominator mode:** every input/unit denominator is checked to contain only primes 2,3,5; operations use exact reduced rationals; the specialized proof is tied to a registry/parser version.
2. **Generic rational mode:** permit arbitrary denominators, but use a more conservative cumulative bit budget and benchmark worst-case coprime denominators.

Do not mix the assumptions of mode 1 with the input freedom of mode 2.

## 7. Path-distance exception

Path distance may require a turning time:

[
	au_*=-v_i/a_i
]

Even if v and a have 2/3/5-smooth denominators, the denominator of this ratio can contain prime factors from the numerator of (a_i).

Example:
- acceleration numerator may be a large prime p;
- turning time denominator may include p;
- different segments can introduce distinct prime factors;
- summing path-distance contributions may accumulate an LCM containing many such primes.

Therefore:
- nominal displacement/velocity and path distance need separate arithmetic profiles;
- path-distance exact sums require a generic rational denominator budget;
- if path-distance budget is exceeded, do not silently substitute (|Delta x|);
- use NEEDS_REVIEW/BLOCKED or a separately bounded interval path.

An alternative formula for distance to the turning point may reduce some intermediate work, but it does not remove the denominator-prime issue.

## 8. Target-event roots are a third budget class

Solving a target position inside each segment may produce up to two quadratic roots per segment.

For n segments:
- candidate root count is at most 2n before boundary deduplication;
- each root may be rational or quadratic irrational;
- global event time adds the segment start time;
- certified interval precision adds its own integer bit cost.

Keep distinct:
- `PIECEWISE_NOMINAL_STATE_BUDGET`;
- `PIECEWISE_PATH_DISTANCE_BUDGET`;
- `PIECEWISE_TARGET_EVENT_ROOT_BUDGET`.

The first may exploit smooth denominators. The second and third require their own proof and measurement.

## 9. Proposed preflight architecture

Before executing any segment:
1. validate segment count and request bytes;
2. parse all numeric tokens with doc 70 preflight;
3. resolve all units using doc 72's closed registry;
4. verify every denominator is 2/3/5-smooth if using specialized mode;
5. compute denominator-exponent vectors;
6. preflight each segment's exact arithmetic DAG;
7. preflight cumulative time/velocity/displacement numerator bounds;
8. separately preflight possible turning-point/path-distance operations;
9. preflight target-root candidate count and interval precision if requested;
10. compare cumulative CPU/RSS/output budgets;
11. execute only after the complete request passes.

A late failure must not return a partial lesson that looks complete. If partial progress is useful, it must be explicitly labelled partial and cannot carry a verified final result.

## 10. Required adversarial acceptance matrix

Future tests must include:
- all decimal denominator forms at maximum exponent;
- unit factors with 2/3/5 denominators;
- reject a candidate factor with denominator prime 7 in smooth mode;
- reject slash-rational `1/7` in the decimal-only grammar;
- many segments with identical denominators;
- many segments with different powers of 2/3/5;
- many segments with coprime acceleration numerators;
- verify denominator-exponent vectors do not exceed the derived nominal bound;
- verify numerator growth against B/E/log(n) bound;
- compare generic Fraction and specialized smooth-denominator budget estimates;
- path-distance reversals with distinct prime acceleration numerators;
- target-event roots in every segment;
- segment boundary duplicate roots;
- exact budget exhaustion before oversized arithmetic;
- segment-count and output-byte limit boundaries;
- concurrency saturation.

These are test designs, not executed tests.

## 11. Open evidence gates

- formal proof review of the 2/3/5-smooth denominator invariant;
- review of every accepted numeric grammar form;
- review of every unit conversion denominator;
- exact operation-DAG constants for v/x/path/event modes;
- checked-arithmetic prototype;
- Python 3.12 CPU/RSS benchmark across segment counts and denominator patterns;
- memory peak under concurrent segment requests;
- independent Physics/numerical-analysis reviewer sign-off.

No numeric segment limit or bit budget is approved.

## 12. Batch exit gate

This research pass identifies a potentially strong resource optimization for nominal piecewise motion, proves its preconditions symbolically, and separates the path-distance/root exceptions that cannot inherit the same bound.

It does **not** establish measured capacity or authorize implementation.

## 13. References

1. Python 3.12 Fraction: https://docs.python.org/3.12/library/fractions.html
2. Python 3.12 Decimal: https://docs.python.org/3.12/library/decimal.html
3. Python 3.12 integer/string conversion limit: https://docs.python.org/3.12/library/stdtypes.html#integer-string-conversion-length-limitation
4. NIST Guide to the SI, Appendix B: https://www.nist.gov/pml/special-publication-811/nist-guide-si-appendix-b-conversion-factors
5. MindLoom docs 69–72 and 77.

---

**Final status:** IN_RESEARCH / DRAFT. Smooth-denominator invariant proposed for nominal piecewise state only; path-distance and target-event budgets remain separate. No code, tests, dependencies, database, merge or deployment changed.
