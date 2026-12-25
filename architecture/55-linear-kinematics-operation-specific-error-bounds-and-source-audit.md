# 55 — Linear Kinematics Operation-Specific Error Bounds & Source Audit

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 52 — operation-specific numerical error and implementation audit  
**Document ID:** MINDLOOM-KINEMATICS-ERROR-BOUNDS-055  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — source finding confirmed; no code/test changes  
**Parent documents:** 00, 09, 33, 40, 50, 54  
**Repository:** boni321th-cyber/MindLoom-user  
**Inspected source branch:** main  
**Inspected source file:** src/engines/physics_engine.py  
**Source blob SHA:** 532ac1668edc4c65babfef0f270a6125536a85d2  
**Change type:** Documentation only. No application code, tests, dependencies, database, merge or deployment changed.

---

## 0. Executive result

The current production-branch source expression order has now been inspected directly. This makes it possible to derive operation-specific bounds rather than using an arbitrary tolerance.

Current source behavior:
- converts the three inputs with float(value);
- explicitly rejects bool;
- accepts other float-convertible values at handler level, including numeric strings;
- checks finite values and nonnegative time;
- computes final velocity as u + a*t;
- computes displacement as u*t + 0.5*a*t*t;
- checks only the final v and displacement for finiteness;
- computes average velocity as displacement/time, or None when the converted time is zero.

Two important defects/risks are demonstrated by exact arithmetic:

1. **Decimal-to-float underflow is silently accepted.** The token "1e-10000" converts to 0.0. Since zero is finite, a later finite-only check cannot distinguish it from an actual user-entered zero.
2. **Intermediate underflow can produce a finite but catastrophically wrong displacement.** With u=0, a equal to the smallest positive binary64 subnormal (5e-324), and t=1e200, the expression 0.5*a*t*t evaluates to 0.0 because 0.5*a rounds to zero. Yet exact arithmetic on the same binary float inputs gives approximately 2.4703282292062326e76. The current average-velocity calculation then returns zero even though final velocity is approximately 4.940656458412465e-124 and the constant-acceleration identity gives approximately 2.4703282292062326e-124.

These extreme values are not curriculum examples; they are adversarial numerical evidence showing why the input domain and representation policy must be explicit. A finite final result is not proof that intermediate arithmetic was safe.

## 1. Source audit

### 1.1 Inspected handler

Source: src/engines/physics_engine.py  
Branch: main  
Blob SHA: 532ac1668edc4c65babfef0f270a6125536a85d2

The inspected _kinematics handler performs the following operations:

1. Reads initial_velocity_m_s, acceleration_m_s2 and time_s.
2. Rejects bool values.
3. Converts each value using float(value).
4. Rejects non-finite converted values and negative time.
5. Computes v = u + a*t.
6. Computes s = u*t + 0.5*a*t*t.
7. Rejects non-finite final v or s.
8. Computes average_velocity = s/t if t else None.
9. Returns input echoes, v, s, average velocity, equations and a constant-acceleration/one-dimensional assumption.

### 1.2 What the source does not currently establish

This source-level handler does not itself:
- preserve the original numeric token;
- distinguish an actual zero token from a nonzero token that underflowed to zero during float conversion;
- impose coefficient-digit or exponent-digit budgets;
- impose per-field physical magnitude limits;
- detect subnormal inputs/intermediates;
- check every intermediate result for underflow;
- compute a forward-error bound;
- detect cancellation/conditioning risk;
- classify whether final velocity's sign is numerically certain;
- independently verify the average-velocity identity;
- expose a numerical evidence interval.

Upstream API schema validation may add constraints, but that is a separate boundary and must be inspected independently before making end-to-end claims. This document only reports the handler's direct behavior.

## 2. Authoritative numerical analysis references

### R1 — NIST Digital Library of Mathematical Functions, §3.1

- URL: https://dlmf.nist.gov/3.1
- Relevant lines in retrieved source: 79–108, 161–199, 254–280.
- Findings:
  - binary64 uses 53 significant binary bits;
  - machine precision is approximately 1.11 × 10^-16, while unit roundoff for round-to-nearest is 2^-53;
  - the normal-number range is finite and underflow/overflow are distinct representation events;
  - interval arithmetic bounds rounding effects when endpoints are rounded outward;
  - relative error is defined only when the exact reference value is nonzero.
- Use: distinguish normal-range relative-error analysis from subnormal/underflow behavior; use absolute bounds near zero.

### R2 — David Goldberg, What Every Computer Scientist Should Know About Floating-Point Arithmetic

- URL: https://docs.oracle.com/cd/E19059-01/stud.8/817-5073/ncg_goldberg.html
- Original publication: ACM Computing Surveys, 23(1), March 1991, pp. 5–48.
- Relevant lines: 38–55 explain representation/rounding; 83–130 discuss guard digits and catastrophic cancellation; 339–375 discuss IEEE special values and overflow.
- Findings:
  - floating-point arithmetic rounds exact real results into finite representations;
  - cancellation can destroy relative accuracy when opposite-sign quantities nearly cancel;
  - overflow/underflow must be handled explicitly; a finite-looking or clamped result can be misleading.
- Use: explain why a small relative tolerance is not sufficient for cancellation and why intermediate representation events matter.

### R3 — Nicholas Higham, standard floating-point model and gamma_n bounds

- URL: https://nhigham.com/wp-content/uploads/2023/10/high99n.pdf
- Relevant source excerpt: Chapter 2, standard model and Lemma 2.1.
- Findings:
  - for an operation whose exact result is in the normal representable range, the standard model is fl(x op y) = (x op y)(1+δ), |δ| ≤ ε;
  - for n accumulated rounding factors, γ_n = nε/(1−nε), provided nε < 1.
- Use: derive a bound for the exact source expression order. The model does not cover arbitrary overflow/underflow without additional absolute-error treatment.

### R4 — Python official math documentation

- URL: https://docs.python.org/3/library/math.html
- Python version: math.fma was added in 3.13.
- Findings: math.fma(x,y,z) computes x*y+z as if with infinite precision and range followed by one rounding to float.
- Use: potential final-velocity implementation alternative, but only after deployed runtime verification. It is not an independent oracle and does not fix all intermediate underflow in displacement.

## 3. Unit roundoff and gamma values

For binary64 round-to-nearest:

ε = 2^-53 ≈ 1.1102230246251565 × 10^-16

γ_n = nε/(1−nε), for nε < 1.

For the current expression paths:
- γ_2 ≈ 2.2204460492503136 × 10^-16
- γ_4 ≈ 4.440892098500628 × 10^-16

These are worst-case rounding bounds under the standard model and with no overflow/underflow in the relevant operations. They are not universal tolerances and must not be applied when the model assumptions fail.

## 4. Final-velocity forward-error bound

The source evaluates:

v = u + aT

as a multiplication followed by an addition:

p̂ = fl(aT) = aT(1+δ1)

v̂ = fl(u+p̂) = (u+p̂)(1+δ2)

with |δ1|, |δ2| ≤ ε, assuming normal-range operations.

A conservative absolute forward-error bound is:

|v̂ − (u+aT)| ≤ γ_2 (|u| + |aT|)

This is operation-specific and scales with the magnitudes of the terms, not the final result alone.

For nonzero exact v, define the cancellation/conditioning indicator:

κ_v = (|u| + |aT|)/|u+aT|

Then the corresponding relative-error bound is approximately:

relative_error(v̂) ≤ γ_2 κ_v

When u and aT have opposite signs and nearly equal magnitudes, κ_v becomes large. When the exact result is zero, relative error is undefined; use the absolute bound.

### 4.1 FMA alternative

If the deployed Python runtime supports math.fma, computing fma(a,T,u) performs one fused operation and one final rounding. Under the normal-range model, the bound can be reduced to approximately ε|u+aT|.

However:
- FMA is not available before Python 3.13;
- production runtime version must be checked;
- FMA does not restore decimal lexemes already lost during float conversion;
- FMA does not remove input/model uncertainty;
- FMA does not replace an independent oracle;
- FMA does not solve every underflow/subnormal case.

## 5. Displacement forward-error bound for the exact source order

The source expression is:

s = u*T + 0.5*a*T*T

Python evaluates multiplication left-to-right. The effective operation paths are:

Term 1:
- p1 = fl(u*T)

Term 2:
- p2 = fl(0.5*a)
- p3 = fl(p2*T)
- p4 = fl(p3*T)

Final sum:
- ŝ = fl(p1+p4)

The longest path contains four rounded operations (three multiplications and the final addition). A conservative bound, under the standard model and with no overflow/underflow in any intermediate, is:

|ŝ − s| ≤ γ_4 (|uT| + |0.5aT²|)

Define the displacement condition indicator for nonzero exact s:

κ_s = (|uT| + |0.5aT²|)/|uT + 0.5aT²|

When the two displacement terms nearly cancel, κ_s can become very large. If exact s is zero, use the absolute error bound, not relative error.

### 5.1 Important limitation

The γ_4 bound is invalid when an intermediate underflows or overflows. The current source checks only the final result's finiteness. It does not detect every case where an intermediate underflows to zero and the final result remains finite.

## 6. Average-velocity error propagation

The source computes average velocity as:

v̄_hat = fl(ŝ/T), for T > 0.

Let E_s be a certified absolute bound on the displacement error. If the division is normal-range and T is treated as exact:

|v̄_hat − s/T| ≤ E_s/|T| + ε(|s|+E_s)/|T|

This bound grows as T becomes small. If T itself has input-conversion or measurement uncertainty, that contribution must be propagated separately.

The constant-acceleration identity is:

v̄ = (u+v_T)/2

This provides an independent algebraic cross-check. It does not mean the production implementation should blindly replace s/T with (u+v_T)/2; each evaluation order has different overflow/underflow/cancellation behavior. A robust implementation should use a documented stable evaluation strategy and compare against an independent oracle.

## 7. Demonstrated source-level underflow cases

### 7.1 Numeric token underflow during float conversion

Python float conversion:

float("1e-10000") = 0.0

The original token is nonzero, but the resulting float is zero. A later math.isfinite(0.0) check passes. The current handler does not preserve the token or distinguish this underflow from a learner-entered zero.

Required future behavior:
- preserve the original numeric token;
- parse it under a bounded decimal policy;
- detect nonzero-to-zero conversion;
- reject, classify or explicitly report underflow rather than silently treating the value as zero.

### 7.2 Intermediate underflow in displacement

Inputs:
- u = 0.0
- a = 5e-324 (smallest positive binary64 subnormal)
- T = 1e200

Current expression order:
- 0.5*a rounds to 0.0;
- subsequent multiplications remain zero;
- computed displacement = 0.0;
- computed final velocity ≈ 4.940656458412465e-124;
- computed average velocity = 0.0 because it uses displacement/T.

Exact arithmetic on the same binary64 inputs:
- displacement ≈ 2.4703282292062326e76;
- average velocity ≈ 2.4703282292062326e-124;
- average velocity also equals (u+v_T)/2.

This demonstrates:
- final finiteness does not prove correct intermediate arithmetic;
- the current displacement and average-velocity outputs can contradict the constant-acceleration identity;
- the issue is caused by the operation order and subnormal rounding, not by a wrong physical formula.

The example is deliberately outside realistic curriculum values. It is a numerical adversarial fixture, not a recommended physical input.

## 8. Robust reversal-sign classification

A reversal decision depends on whether the final velocity has the opposite sign to the initial velocity.

A naïve implementation checks the sign of a rounded v̂. This is unsafe near cancellation.

Proposed classification using a certified error bound E_v:
- if v̂ − E_v > 0, final velocity is definitely positive;
- if v̂ + E_v < 0, final velocity is definitely negative;
- if the interval [v̂ − E_v, v̂ + E_v] includes zero, the sign is not certified.

When the sign interval includes zero:
1. use exact rational arithmetic for the exact binary float inputs, or
2. use Decimal constructed from the original decimal lexemes for decimal-intent semantics, or
3. return NEEDS_REVIEW if the declared reference path cannot establish the sign within its resource budget.

Do not choose a reversal/no-reversal branch based only on an arbitrary epsilon such as 1e-9.

### 8.1 Measurement uncertainty is a different interval

A numerical error interval bounds computation error. A measurement interval represents uncertainty in the actual physical input. They must remain separate.

If the measurement interval for final velocity crosses zero, the physical motion may or may not reverse even when the nominal mathematical value has a definite sign. This should be explained as input uncertainty, not as a floating-point failure.

## 9. Error-budget decomposition

Do not combine all error sources into one unexplained tolerance.

Keep separate:
1. **Input conversion error:** original decimal token to binary float.
2. **Arithmetic roundoff:** operations performed after conversion.
3. **Unit-conversion error:** exact or rounded conversion factors and their source.
4. **Measurement uncertainty:** uncertainty in measured u, a and T.
5. **Model approximation:** constant-acceleration, drag-free, constant-g or other idealizations.
6. **Oracle discrepancy:** difference between production output and independent reference.

Only compatible uncertainty components should be statistically combined. Deterministic numerical bounds, measurement standard uncertainties and model limitations are not interchangeable.

## 10. Recommended implementation-independent acceptance gates

No tests were added or run. These are future gates:

| ID | Test | Required result |
|---|---|---|
| EB-01 | decimal token 1e-10000 | Nonzero-to-zero conversion is detected |
| EB-02 | smallest subnormal a with large T | Intermediate underflow cannot silently produce a finite wrong displacement |
| EB-03 | final velocity near zero | Sign classification uses certified interval/reference |
| EB-04 | cancellation in displacement terms | Absolute error bound and condition indicator are reported |
| EB-05 | exact zero displacement | Relative error is not computed against zero |
| EB-06 | T extremely small | Average-velocity division is checked with propagated error |
| EB-07 | FMA supported/unavailable | Deterministic runtime-compatible path; oracle unchanged |
| EB-08 | numeric string inputs | Public schema and handler agree on whether strings are permitted |
| EB-09 | intermediate overflow | No clamping or finite-looking fabricated result |
| EB-10 | subnormal output | Explicitly classified and not mislabeled as verified |
| EB-11 | displacement and average velocity identity | Independent reference checks v̄ = (u+v_T)/2 |
| EB-12 | Decimal-vs-Fraction references | Semantic differences are explicit and reproducible |

## 11. Recommendation

1. Keep the current handler's formulas as the mathematical specification, but do not treat its finite-only checks as a complete numerical safety policy.
2. Preserve original numeric tokens and detect nonzero-to-zero conversion.
3. Derive runtime error bounds from the exact operation DAG; do not use arbitrary global tolerances.
4. Detect or avoid intermediate underflow/overflow, not only non-finite final outputs.
5. Use a reference-based sign classifier for reversal decisions.
6. Keep absolute error for near-zero results; relative error is undefined at exact zero.
7. Consider FMA for final velocity only after deployed Python version verification; do not treat it as a complete solution.
8. Keep roundoff, measurement uncertainty and model approximation separate.
9. Add the demonstrated subnormal cases to the independent adversarial acceptance corpus only after confirming their expected semantics and resource limits.
10. Do not implement until D01 owner decisions and the canonical contract are approved.

**D01 remains OPEN.** The source audit found a concrete underflow pathway and now supplies operation-specific normal-range error bounds, but no numeric domain endpoints are approved.

## 12. Next research sequence

1. Derive a scaled evaluation strategy for the displacement product term that avoids premature underflow/overflow while preserving the current mathematical semantics.
2. Compare Fraction, Decimal and interval arithmetic costs for the 1D kernel under realistic and adversarial inputs.
3. Specify the exact reference semantics for JSON numeric tokens, numeric strings and unit conversion.
4. Define a certified error interval for final velocity and displacement, including subnormal/underflow handling.
5. Reconcile these results with the API payload/schema and canonical release state before any implementation.

**Audit statement:** research/documentation only. Source inspected on main; no application code, tests, dependencies, database, merge or deployment changed.
