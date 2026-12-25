# 28 — Linear Kinematics Decimal/Fraction Oracle & Floating-Point Tolerance Policy

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** Independent Oracle and Numerical Tolerance Research  
**Document ID:** MINDLOOM-KINEMATICS-ORACLE-028  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — mathematical test policy proposal; no tests added or run against repository code  
**Parent documents:** 00–27 architecture documents  
**Repository:** boni321th-cyber/MindLoom-user  
**Branch:** docs/mindloom-architecture-plan  
**Scope:** exact reference arithmetic, floating-point error tolerance, metamorphic properties, boundary vectors, underflow/overflow risks and acceptance criteria for physics:linear_kinematics.  
**Change type:** Documentation only. No application code, test, dependency, database, merge or deployment changed.

---

## 0. Executive conclusion

Use a two-oracle test strategy with no new dependencies:

1. **Fraction oracle:** exact rational arithmetic over the exact binary64 values passed to the handler. This gives an exact reference for the handler's actual floating-point inputs.
2. **Decimal oracle:** high-precision Decimal arithmetic for readable reference values, fixture reporting and independent cross-check.

Compare handler floats with an error bound derived from IEEE-754 operation count and term magnitudes, not a universal arbitrary tolerance such as 1e-9.

Proposed bounds under normal binary64 arithmetic:
- final velocity: gamma_2;
- displacement: gamma_5;
- average velocity: gamma_6.

The tolerance policy assumes no overflow, underflow or subnormal intermediate values. The current handler does not explicitly reject finite-but-underflowed intermediate calculations, so approved input magnitude and time bounds are still required.

---

## 1. Mathematical contract

For constant acceleration:
[
v = u + at
]
[
s = ut + rac{1}{2}at^2
]
[
ar v =
egin{cases}
	ext{null}, & t=0 \
s/t, & t>0
end{cases}
]

Where:
- u is initial velocity (m/s);
- a is constant acceleration (m/s²);
- t is elapsed time (s);
- v is final velocity (m/s);
- s is signed displacement (m);
- average velocity is signed displacement divided by elapsed time.

Physical assumptions:
- one-dimensional motion;
- constant acceleration over the interval;
- no claim about changing acceleration, drag, relativistic effects or multidimensional vector motion;
- negative velocity/acceleration are valid signed values;
- elapsed time is nonnegative.

The oracle verifies the arithmetic contract, not whether the problem statement's physical assumptions are true.

---

## 2. Oracle design

### 2.1 Preserve the actual handler inputs

The current handler converts input values to Python float. The oracle must compare against the exact values that the handler actually received after that conversion.

Use:
- Decimal.from_float(float_value) for a high-precision decimal representation of the exact binary64 input;
- Fraction.from_float(float_value) for exact rational representation of that same binary64 input.

Do not compute expected results by importing or calling the production handler or EngineOutputValidator.

This separates the calculation implementation from the oracle arithmetic.

### 2.2 Fraction oracle

For validated float inputs:
- U = Fraction.from_float(u)
- A = Fraction.from_float(a)
- T = Fraction.from_float(t)

Compute exactly:
- V = U + A*T
- S = U*T + A*T*T/2
- Vavg = None if T=0, else S/T

Convert exact Fraction results to float only for comparison with handler output. Keep the Fraction/Decimal reference in the test report for diagnostics.

### 2.3 Decimal oracle

Use a local Decimal context with precision at least 50 digits (100 for the exploratory prototype):
- U = Decimal.from_float(u)
- A = Decimal.from_float(a)
- T = Decimal.from_float(t)
- V = U + A*T
- S = U*T + Decimal("0.5")*A*T*T
- Vavg = None if T=0, else S/T

Decimal output is useful for readable fixtures and error reporting. Fraction remains the exact rational oracle for binary float inputs.

### 2.4 Oracle independence

The oracle must:
- live in test code separate from physics_engine.py;
- not import private handler functions;
- not call EngineOutputValidator;
- use a different arithmetic representation;
- be versioned with fixture digest and source commit;
- record exact input values, expected outputs, actual outputs and absolute error.

The oracle does not require a third-party package.

---

## 3. Floating-point tolerance derivation

Assumptions:
- IEEE-754 binary64;
- round-to-nearest, ties-to-even;
- no overflow;
- no underflow/subnormal intermediate values;
- input values are the exact validated float values;
- operation order matches the inspected handler.

Let unit roundoff:
[
u_f = 2^{-53}
]

For n rounded operations:
[
gamma_n = rac{n u_f}{1-n u_f}
]

### 3.1 Final velocity

Handler operation:
- multiply a*t;
- add u.

Use:
[
E_v = gamma_2 (|u| + |at|) + 2,ulp(v^*)
]

Where v* is the exact oracle value and ulp(v*) is the spacing of the nearest binary64 representation.

### 3.2 Displacement

Handler operation order:
- u*t;
- 0.5*a;
- multiply by t;
- multiply by t;
- add the two terms.

Use:
[
E_s = gamma_5 (|ut| + |0.5at^2|) + 2,ulp(s^*)
]

The scale term is important when the final result is near zero due to cancellation.

### 3.3 Average velocity

The handler divides the computed displacement by t after the displacement operations.

For t>0:
[
E_{ar v} =
gamma_6 left(rac{|ut|+|0.5at^2|}{|t|}ight)
+ 2,ulp(ar v^*)
]

For t=0, the only accepted result is null.

### 3.4 Why this is preferable to one global tolerance

A fixed relative tolerance alone behaves poorly near zero and during cancellation. A fixed absolute tolerance is inappropriate across values with very different scales.

The gamma_n bound scales with the magnitude of the terms that participate in the calculation. The ulp allowance accounts for conversion of the exact oracle result to binary64.

These are proposed bounds for the inspected operation sequence. If the handler changes its operation order, the operation count and tolerance policy must be re-reviewed.

---

## 4. Exploratory numerical check

A local mathematical prototype evaluated 100,000 random cases with:
- u sampled from [-10^4, 10^4];
- a sampled from [-10^3, 10^3];
- t log-uniformly sampled from [10^-8, 10^4];
- exact Decimal references from the float inputs;
- gamma_2/gamma_5/gamma_6 term-scaled tolerances.

No tolerance violations were observed in that exploratory sample.

Important limitations:
- these ranges are experiment inputs, not approved product limits;
- this was not a repository test;
- it was not run on the Render target image;
- it does not cover subnormal/underflow or overflow cases;
- it does not establish resource performance.

---

## 5. Required fixed reference fixtures

| Fixture | u | a | t | Expected final velocity | Expected displacement | Expected average velocity |
|---|---:|---:|---:|---:|---:|---:|
| F01 | 0 | 2 | 5 | 10 | 25 | 5 |
| F02 | 10 | -2 | 3 | 4 | 21 | 7 |
| F03 | -4 | 2 | 2 | 0 | -4 | -2 |
| F04 | 7 | 0 | 0 | 7 | 0 | null |
| F05 | 3.5 | -0.25 | 4 | 2.5 | 12 | 3 |
| F06 | 12 | 0 | 4 | 12 | 48 | 12 |
| F07 | -6 | -1.5 | 2 | -9 | -15 | -7.5 |
| F08 | 0 | 0 | 0 | 0 | 0 | null |

The fixtures should be stored in exact decimal text form and converted through the same API parsing path used by the handler. The test report should include both source decimal strings and post-parse binary64 values.

---

## 6. Metamorphic properties

These tests are independent of the fixed reference vectors and catch broad semantic defects.

### M01 — Zero acceleration
For a=0:
- final velocity equals u;
- displacement equals u*t;
- average velocity equals u for t>0.

### M02 — Zero elapsed time
For t=0:
- final velocity equals u;
- displacement equals zero;
- average velocity is null.

### M03 — Constant-acceleration composition
For t1,t2>=0:
- v(t1+t2) equals v(t1)+a*t2;
- s(t1+t2) equals s(t1)+v(t1)*t2+0.5*a*t2².

### M04 — Linearity in initial velocity and acceleration
For fixed t:
- v(u1+u2,a1+a2,t) equals v(u1,a1,t)+v(u2,a2,t);
- s(u1+u2,a1+a2,t) equals s(u1,a1,t)+s(u2,a2,t).

### M05 — Scaling
For scalar k:
- v(k*u,k*a,t) equals k*v(u,a,t);
- s(k*u,k*a,t) equals k*s(u,a,t).

### M06 — Average-velocity identity
For t>0:
- average_velocity equals displacement/t.

Use exact Fraction/Decimal oracles for expected values; do not compare two calls to the production handler and call that independent verification.

---

## 7. Boundary and adversarial input suite

### Valid semantic boundaries
- zero initial velocity;
- zero acceleration;
- zero time;
- negative initial velocity;
- negative acceleration;
- velocity crossing zero;
- acceleration causing reversal;
- decimal inputs;
- values at the approved lower/upper educational bounds;
- values just inside the approved bounds.

### Invalid inputs
- missing any required field;
- extra field;
- bool;
- string numeric;
- null;
- NaN;
- positive/negative infinity;
- negative time;
- value just outside the approved bound;
- extremely large integer that cannot be represented exactly by binary64;
- derived output overflow;
- finite but subnormal/underflow-sensitive intermediate result.

The current handler rejects bool/non-finite/negative time and non-finite final outputs. It does not have explicit magnitude bounds or an explicit underflow detector.

---

## 8. Underflow, overflow and exact integer concerns

### 8.1 Integer precision

The handler converts numeric inputs to float. Integers above 2^53 cannot all be represented exactly by binary64. A JSON integer such as 9007199254740993 can be rounded during float conversion.

The approved educational magnitude bounds should be far below this technical precision ceiling. The admission layer should still reject integers outside the exact safe range rather than silently accept precision loss.

### 8.2 Underflow

A very small positive time can cause:
- u*t to underflow;
- t*t to underflow before multiplication by acceleration;
- displacement to become zero while the exact result is nonzero;
- average velocity to become misleading after division.

The handler's finite-output check does not detect all underflow because zero is finite.

### 8.3 Overflow

Large acceleration/time products can overflow. The handler rejects non-finite derived results, but input admission should reject values outside the approved educational domain before execution.

### 8.4 Required action

Do not finalize numeric bounds from the IEEE-754 ceiling alone. The owner must approve the educational scope; then choose lower/upper bounds that:
- preserve meaningful physics examples;
- avoid overflow/underflow;
- avoid integer precision loss;
- keep derived outputs finite;
- are documented with units and boundary tests.

---

## 9. Acceptance criteria

The independent oracle suite passes only if:
- all fixed fixtures match within the derived error bounds;
- all metamorphic properties pass within derived bounds;
- zero-time average-velocity semantics are exact;
- invalid and out-of-range values fail before handler execution;
- underflow/overflow edge cases are either rejected or have explicitly reviewed semantics;
- the oracle is independent of handler and output validator imports;
- the fixture and tolerance policy versions are recorded;
- source/schema digests match the candidate release.

An oracle pass does not prove that the constant-acceleration assumption is appropriate for every natural-language problem. That requires route/assumption checks and domain-scope review.

---

## 10. Audit limitations and next batch

This is a numerical test-policy proposal. It did not:
- add a test file;
- execute the production handler;
- run tests in the repository;
- approve magnitude bounds;
- benchmark target CPU/RSS;
- prove Render Pydantic/runtime behavior.

**Next batch:** inspect the actual QuestionRouter input extraction and unit semantics for linear_kinematics. Determine whether the model preserves source units and values, silently converts non-SI units, or can invent/misassign numbers. Define the route's safe input-grounding policy before implementation.

**Current conclusion:** Fraction plus Decimal provides an independent, dependency-free oracle for the deterministic arithmetic. Tolerance should scale with operation count and term magnitudes. Magnitude/time bounds remain a required precondition because finite underflow and large-integer precision loss are not fully controlled by the current handler.
