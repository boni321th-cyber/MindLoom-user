# 28 — Linear Kinematics Independent Oracle, Numerical Tolerance & Test Vector Plan

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** Independent Numerical Verification Research  
**Document ID:** MINDLOOM-KINEMATICS-ORACLE-028  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — source-grounded research; no implementation or test run  
**Parent documents:** 00–27 architecture documents  
**Repository:** boni321th-cyber/MindLoom-user  
**Branch:** docs/mindloom-architecture-plan  
**Change type:** Documentation only. No application code, tests, dependencies, database, merge or deployment changed.

---

## 0. Executive decision

The current linear_kinematics capability is **not independently oracle-verified**, despite validator comments and test names implying independent recomputation.

The validator duplicates the same two formulas used by the production handler, uses the same Python float arithmetic family, and checks only final_velocity_m_s and displacement_m. It does not validate average velocity, echoed inputs, equations, assumption, exact output keys or complete output size/depth when the numerical branch succeeds.

The existing capability matrix proves one ordinary input executes. The validator tests prove one ordinary expected result and one deliberately wrong final velocity are handled. They do not establish a numerical correctness envelope.

**Recommendation:** maintain two separate oracle layers:

1. Exact mathematical oracle: Fraction/Decimal reference calculation independent of the handler's float expression sequence.
2. Implementation conformance oracle: compare binary-float outputs against exact rational values of the binary inputs actually received, using a mathematically justified forward-error bound.

Use hand-computed exact vectors, independent algebraic identities, metamorphic properties and boundary/invalid vectors. Keep release state at NEEDS_REVIEW until the oracle corpus is implemented, run, reviewed and bound to exact handler/schema digests.

---

## 1. Audited implementation facts

### 1.1 Production handler — src/engines/physics_engine.py

Audited blob SHA: 532ac1668edc4c65babfef0f270a6125536a85d2.

The _kinematics handler:
1. Reads exactly three required keys: initial velocity, acceleration and time.
2. Rejects Python booleans explicitly.
3. Converts every accepted value with float(value).
4. Rejects non-finite inputs and negative time.
5. Computes v = u + a*t.
6. Computes s = u*t + 0.5*a*t*t.
7. Rejects non-finite final velocity/displacement.
8. Computes average velocity as s/t for nonzero time, otherwise None.
9. Rejects non-finite average velocity.
10. Returns echoed normalized inputs, three numeric result fields, two equation strings and an assumption string.

Observed source gaps:
- Numeric strings such as "3" are accepted by float(); the handler does not require JSON numeric types.
- Decimal and other float-convertible objects may also be accepted depending on caller.
- There are no explicit magnitude or exponent bounds.
- Derived overflow is rejected, but there is no pre-admission limit on extreme magnitudes.
- Underflow and loss of significance are not assessed.
- No rounding/tolerance contract is documented.
- The returned average velocity has no contract enforcing zero-time semantics.

### 1.2 Output validator — src/engines/output_validator.py

Audited blob SHA: 8801dbb55406bb51b5f92f52933346db778960a6.

The validator recomputes the same expressions:
- u + a*t;
- u*t + 0.5*a*t*t.

It compares them using math.isclose(rel_tol=1e-9, abs_tol=1e-9), then sets:
- check label kinematics_recomputed;
- domain_checked = True;
- release decision ready_with_checks;
- display_allowed = True;
- independent_truth_verification = False.

The final flag is correctly false. However, the check name/comment and test name test_kinematics_is_independently_recomputed overstate independence. This is a second implementation of the same formula, not an independent mathematical oracle or separately sourced reference.

**Critical output-validation gap:** when domain_checked becomes true, the function returns early. The generic safe_structure validator is bypassed. Thus the kinematics branch can pass two checked numeric fields while carrying malformed, oversized, non-finite nested data, arbitrary extra keys, or incorrect values in other output fields. The Pydantic output model proposed in document 27 must validate the complete output before any display decision.

### 1.3 Orchestration

Audited blob SHA: 3a0463ab8c79d04616d205c5a1acbc8ff4bb1124.

ExecutionOrchestrator passes the subject-engine result and original engine_payload to EngineOutputValidator.validate(). If display_allowed is true, it does not block the result. The numerical validator is therefore on the actual subject execution path, but the current contract does not validate the complete learner-visible output.

### 1.4 Existing tests

- tests/test_subject_engine_capability_matrix.py, blob SHA cb4f2c9dfeade61b1159cb5dc80d9a144aadb279: one ordinary linear-kinematics fixture (u=2, a=3, t=4) in a 55-case execution matrix; it asserts successful execution, not independent numeric correctness for every case.
- tests/test_output_validator.py, blob SHA 449f9c7ca89a47b5302c89bcb9e1c796cbb5dd44: one missing-input-payload case marked needs_review, one NaN output case, one recomputation pass case (u=4, a=3, t=5), and one wrong-final-velocity block case.

No test was executed in this audit. These are source references, not evidence of current CI or Render runtime success.

---

## 2. Why the current tolerance is not a correctness specification

The validator currently uses:

~~~python
math.isclose(actual, expected, rel_tol=1e-9, abs_tol=1e-9)
~~~

Python's documented comparison combines relative tolerance and an absolute floor. Absolute tolerance matters near zero; if it is too large for the application's scale, materially wrong small results can pass. Binary floats approximate most decimal fractions, and each arithmetic operation can add rounding error.

For this capability:
- A fixed 1e-9 absolute tolerance has units: metres for displacement and m/s for velocity. It is not dimensionless.
- One absolute tolerance is not automatically appropriate for both fields.
- Relative tolerance alone is unsuitable near exact zero.
- A broad tolerance can conceal a bug; an extremely narrow tolerance can reject correctly rounded results.
- Tolerance must follow a documented numerical error model, not be chosen because a test happens to pass.

The final policy must distinguish:
1. Mathematical reference value.
2. Exact binary input value seen by the handler.
3. Correctly rounded binary64 result.
4. Implementation forward error.
5. Learner-facing display rounding.

Display rounding is not correctness tolerance.

---

## 3. Independent oracle design

### 3.1 Oracle A — exact rational reference

For finite binary64 inputs, Fraction.from_float(x) captures the exact rational value represented by the float. A reference implementation can compute:

\[
v^* = U + AT
\]

\[
s^* = UT + \frac{AT^2}{2}
\]

using rational arithmetic, without reusing the handler's sequence of float operations.

For T > 0:

\[
\bar v^* = \frac{s^*}{T}
          = U + \frac{AT}{2}
          = \frac{U + v^*}{2}
\]

For T = 0, displacement is exactly zero and average velocity is undefined under the current API convention; output must be null, while final velocity remains U.

This oracle answers: did the float implementation approximate the exact mathematical result for the actual binary input values?

### 3.2 Oracle B — decimal-intent reference

A second reference should preserve decimal values the learner/API client intended to send. Use source decimal strings in fixture definitions and construct Decimal("...") directly, not Decimal(float_value).

The decimal oracle should use an explicit local context:
- precision high enough for approved input digit/exponent limits;
- explicit rounding mode;
- traps for invalid operation and division by zero;
- explicit finite checks.

Convert the exact Decimal reference result to binary float once when comparing to the handler result. Keep original decimal lexemes in test evidence so a future JSON parser change does not silently change reference values.

This oracle answers: did the result match the decimal number the user intended to enter, within the documented conversion/rounding envelope?

Decimal does not automatically solve every precision issue: Decimal operations are still context-precision arithmetic and can round. Context and precision must be fixed and recorded.

### 3.3 Oracle independence rules

- Oracle implementation must not import or call _kinematics.
- It must not copy the handler's float expression sequence.
- It must use exact rational/decimal arithmetic.
- Expected values for core fixtures should be hand-derived and reviewed.
- Oracle code should be small, pure and deterministic.
- Test corpus must be versioned and hashed.
- Oracle version, Python version, handler blob SHA, input/output schema version and corpus digest must be recorded together.
- A second reviewer should inspect algebra and fixtures.
- Validator may consume the oracle only through a small deterministic adapter; it must not silently call the production handler again.

---

## 4. Floating-point error model

For normal finite binary64 operations under round-to-nearest, use the standard model:

\[
fl(x \circ y) = (x \circ y)(1+\delta), \quad |\delta| \leq \epsilon
\]

where epsilon is unit roundoff for the supported platform and the operation is a basic arithmetic operation, subject to normal-range assumptions. Subnormal results and overflow need separate treatment.

Define:

\[
\gamma_n = \frac{n\epsilon}{1-n\epsilon}
\]

The handler's expression evaluation has several rounded operations:
- v = u + at: one multiplication and one addition;
- s = ut + 0.5att: several multiplications and an addition;
- average velocity = s/t: one division after displacement.

Candidate conservative forward-error envelopes, to be derived and reviewed against the exact operation graph:

\[
E_v \leq \gamma_2 (|u| + |at|)
\]

\[
E_s \leq \gamma_5 (|ut| + |0.5at^2|)
\]

\[
E_{\bar v} \leq E_s/|t| + \gamma_1 |s/t| \quad (t>0)
\]

These are **candidate bounds**, not approved production constants. Final proof must account for:
- exact evaluation order of 0.5 * a * t * t;
- subnormal intermediate values;
- cancellation between displacement terms;
- overflow and underflow;
- actual Python/platform float format.

The error envelope should be calculated from magnitudes of contributing terms, not merely the magnitude of the final result. This matters when large terms nearly cancel and final displacement is close to zero.

For implementation conformance:
1. Compute exact rational result from binary input values.
2. Convert exact result to nearest supported float.
3. Compare handler output against a proven forward-error envelope.
4. Separately verify finite/overflow/underflow policy.
5. Include a small ULP-based diagnostic in test reports, not as the only correctness criterion.

Do not approve rel_tol=1e-9, abs_tol=1e-9 as a permanent policy without evidence.

---

## 5. Required exact test vectors

The following fixtures are analytically exact and should be included in the oracle corpus.

| ID | u (m/s) | a (m/s²) | t (s) | v (m/s) | s (m) | average v (m/s) |
|---|---:|---:|---:|---:|---:|---:|
| LK-001 | 4 | 3 | 5 | 19 | 57.5 | 11.5 |
| LK-002 | 7 | -2 | 0 | 7 | 0 | null |
| LK-003 | 0 | 0 | 10 | 0 | 0 | 0 |
| LK-004 | 0 | 2 | 3 | 6 | 9 | 3 |
| LK-005 | 10 | -5 | 4 | -10 | 0 | 0 |
| LK-006 | -4 | 2 | 4 | 4 | 0 | 0 |
| LK-007 | -3 | -2 | 2 | -7 | -10 | -5 |
| LK-008 | 0.1 | 0.2 | 0.3 | 0.16 | 0.039 | 0.13 |
| LK-009 | 1 | -2 | 1 | -1 | 0 | 0 |
| LK-010 | -10 | 0 | 2 | -10 | -20 | -10 |

LK-008 is decimal-intent evidence: v=0.1+0.2(0.3)=0.16, s=0.1(0.3)+0.5(0.2)(0.3)^2=0.039, and average velocity is 0.13. The binary handler may produce nearby rounded values; compare under the reviewed error model.

The corpus should additionally include:
- exact powers of two and fractions representable in binary;
- decimal fractions not exactly representable in binary;
- large/small exponent values near approved bounds;
- subnormal input and result candidates;
- exact zero and negative zero;
- near-cancellation cases where ut and 0.5at² nearly cancel;
- values adjacent to approved boundaries using math.nextafter;
- cases where intermediate arithmetic overflows;
- cases where results underflow to zero.

No upper bounds are approved here. Boundary vectors cannot be finalized until the input domain is agreed.

---

## 6. Metamorphic and invariant tests

### 6.1 Constant-acceleration identity

For t > 0:

\[
\bar v = \frac{s}{t} = \frac{u+v}{2}
\]

Check both independently computed sides against the oracle. This is a valuable cross-check because the handler computes average velocity from displacement/time, while the second expression uses initial and final velocity.

### 6.2 Time composition

For t1,t2 >= 0:

\[
v(t_1+t_2) = v(t_1) + at_2
\]

\[
s(t_1+t_2) = s(t_1) + v(t_1)t_2 + \frac{1}{2}at_2^2
\]

This catches inconsistent state transitions and incorrect polynomial terms.

### 6.3 Sign symmetry

For simultaneous sign reversal u'=-u, a'=-a:

\[
v'=-v,\qquad s'=-s
\]

Time remains unchanged. This tests negative-direction semantics.

### 6.4 Linearity

For the same time:

\[
v(u_1+u_2,a_1+a_2,t)
=v(u_1,a_1,t)+v(u_2,a_2,t)
\]

\[
s(u_1+u_2,a_1+a_2,t)
=s(u_1,a_1,t)+s(u_2,a_2,t)
\]

### 6.5 Zero-acceleration reduction

When a=0:
- v=u;
- s=ut;
- for t>0, average velocity=u.

### 6.6 Zero-time rule

When t=0:
- v=u;
- s=0;
- average velocity is null by API contract.
- Do not divide by zero or substitute zero for an undefined average.

Metamorphic tests must use bounded generated inputs and compare with the same independent oracle. They do not replace hand-reviewed fixtures.

---

## 7. Input and output adversarial test matrix

### 7.1 Input rejection

| Input case | Current handler behavior | Proposed contract |
|---|---|---|
| Missing key | Returns invalid_kinematics_inputs | Reject before handler with field-specific error |
| Boolean | Explicitly rejected | Reject |
| Numeric string | Currently float-coerced | Reject at public typed contract |
| Null | float conversion fails | Reject |
| NaN / ±Infinity | Rejected after conversion | Reject before handler |
| Negative time | Rejected | Reject with time_s minimum |
| Huge finite magnitude | May overflow derived values; no pre-bound | Reject outside approved domain/resource envelope |
| Tiny subnormal | May underflow in derived values | Explicitly test and document |
| Extra keys | Currently ignored by handler | Reject in typed public contract |
| Decimal instance | float-convertible | Public JSON contract accepts JSON number only |

### 7.2 Output validation

The complete output model must validate:
- ok is literal true;
- echoed input fields exactly match normalized validated input;
- final velocity finite and within oracle error envelope;
- displacement finite and within oracle error envelope;
- average velocity is null iff t=0, otherwise finite and correct;
- equation identifiers/text are exactly the approved pair;
- assumption identifier is the approved constant-acceleration assumption;
- no unrecognized fields unless output schema version explicitly allows them;
- output string lengths and array cardinality are bounded;
- all nested values are finite and bounded.

The current numerical validator does not enforce these requirements.

---

## 8. Numerical semantics and edge cases needing owner decision

1. Signed velocity/displacement: negative values are valid and represent direction; do not apply nonnegative constraints.
2. Time: current model requires t >= 0. Negative time is outside this capability unless reverse-time teaching is deliberately specified.
3. Average velocity at t=0: preserve null; do not define it as zero.
4. Constant acceleration: output assumption must remain explicit; this model does not infer air resistance or force.
5. Magnitude bounds: choose by curriculum/domain scope and safe numerical behavior, not arbitrary implementation convenience.
6. Integer precision: Python float conversion cannot represent every large integer exactly. A maximum significant input magnitude/digit policy must be specified before strict JSON number acceptance is final.
7. Decimal precision: if learner-entered decimal intent must be preserved exactly, preserve lexical decimal values through normalization or define accepted conversion semantics explicitly.
8. Signed zero: decide whether -0.0 is normalized to 0.0 in outputs and display.

---

## 9. Release-state correction

Current ready_with_checks must not be interpreted as independent verification. For the first typed slice, use explicit evidence states:

- INPUT_SCHEMA_VALID
- HANDLER_EXECUTED
- OUTPUT_SCHEMA_VALID
- INTERNAL_RECOMPUTATION_PASSED
- INDEPENDENT_ORACLE_PASSED
- METAMORPHIC_CHECKS_PASSED
- NEEDS_REVIEW
- BLOCKED

A runtime request cannot claim the entire oracle corpus ran on each request. The deployed handler/schema/oracle evidence tuple must be version-bound. Per-request validation checks relevant deterministic calculations; deployment eligibility relies on complete CI/benchmark evidence.

Until the oracle exists and passes, retain independent_truth_verification=false and do not describe the capability as independently verified. Consider renaming kinematics_recomputed to same_formula_recomputation_passed.

---

## 10. Acceptance gates before implementation

- [ ] Owner approves input magnitude and exponent bounds.
- [ ] Owner approves decimal input semantics and precision.
- [ ] Owner approves signed-zero normalization.
- [ ] Decimal and Fraction oracle implementations reviewed independently.
- [ ] Exact fixtures LK-001 through LK-010 added and reviewed.
- [ ] Metamorphic tests added with deterministic seeds and bounded cases.
- [ ] Boundary/overflow/underflow/cancellation vectors added.
- [ ] Full output model validates all fields and rejects extras.
- [ ] Tolerance/error-bound derivation independently reviewed.
- [ ] Existing 1e-9/1e-9 tolerance justified or replaced.
- [ ] Handler digest, schema version, oracle version and fixture digest recorded.
- [ ] CI run on supported Python/Pydantic version.
- [ ] Target runtime test confirms behavior matches CI environment.

No item is marked complete by this research document.

---

## 11. External technical references

- Python Floating-Point Arithmetic: https://docs.python.org/3/tutorial/floatingpoint.html
- Python Decimal: https://docs.python.org/3/library/decimal.html
- Python Fractions: https://docs.python.org/3/library/fractions.html
- Python math: isclose, ulp and nextafter: https://docs.python.org/3/library/math.html
- PEP 485: https://peps.python.org/pep-0485/

These sources explain numerical tools and floating-point behavior; they do not certify MindLoom's handler.

---

## 12. Next research batch

Audit the exact learner-facing result/lesson rendering path for linear_kinematics:
- determine whether every returned output field is displayed;
- determine whether ready_with_checks changes wording or badges;
- trace validator result through ExecutionOrchestrator and API serialization;
- verify whether original decimal lexeme survives routing;
- define how blocked/needs-review results are presented without falsely claiming correctness.

Then create a one-capability release contract connecting schema validation, numerical oracle evidence, teaching claims and user-visible status. No implementation should start until numerical domain and tolerance decisions are approved.

**Conclusion:** the handler is a useful formula implementation for ordinary inputs, but current evidence supports basic execution and same-formula recomputation only. Exact oracle, numerical envelope and full output contract remain unimplemented and unverified.
