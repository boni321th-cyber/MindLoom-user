# 58 — Scaled Product-Sum Error Analysis & Python 3.12 Options

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 55 — scaled arithmetic proof and Python 3.12-compatible strategy  
**Document ID:** MINDLOOM-KINEMATICS-SCALED-SUM-058  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — algorithm design only; proof and runtime benchmarks remain incomplete  
**Parent documents:** 00, 54, 55, 56, 57  
**Repository:** boni321th-cyber/MindLoom-user  
**Branch:** docs/mindloom-architecture-plan  
**Target declared by repo:** Python 3.12.0  
**Change type:** Documentation only. No code, tests, dependencies, runtime config, Render service, database, merge or deployment changed.

---

## 0. Executive result

The current source expression can be improved without relying on Python 3.13 FMA, but a naïve “scale each product then add” strategy is not sufficient for every case.

For displacement:

s = uT + ½aT²

the two terms should be represented as signed mantissa/exponent pairs and combined before the final binary64 scaling. This can avoid:
- premature underflow in ½a;
- overflow of an intermediate product when the final sum is representable due to cancellation;
- separate rounding of an unnecessarily large intermediate.

However, a scaled product-sum still has mantissa-rounding error and cancellation risk. It needs a certified error bound and an exact Fraction fallback/oracle.

**Candidate for Python 3.12:** bounded raw-token admission + scaled signed-product-sum fast path + Fraction reference/fallback. FMA is excluded from the default path because the repository targets Python 3.12.0.

No Python 3.12 interpreter was available in the current research runtime; no Python 3.12 benchmark was run. The actual Render service was also not visible in the connected Render workspace.

## 1. Mathematical target and current source expression

Current source (main branch, SHA 532ac1668edc4c65babfef0f270a6125536a85d2):

- final velocity: v = u + aT
- displacement: s = uT + 0.5aTT
- average velocity: s/T for T > 0

The expression order 0.5*a*T*T first computes 0.5*a. For the smallest positive subnormal a, this can round to zero even when multiplication by a very large T twice would produce a representable final term. Batch 52 demonstrated this failure.

## 2. Exact binary decomposition

Python's math.frexp returns a mantissa m and integer exponent e such that:

x = m × 2^e

For a finite nonzero float:
- 0.5 ≤ |m| < 1;
- the decomposition is exact;
- the exponent is an integer.

For a finite zero, frexp returns zero mantissa and zero exponent. Signed zero must be handled explicitly if sign is relevant.

math.ldexp(m,e) scales m by 2^e. Scaling by a power of two is exact when the final result is representable as a normal binary64 value; final subnormal/overflow behavior must be classified separately.

Official reference: https://docs.python.org/3/library/math.html

## 3. Scaled product for the acceleration term

Let:

a = m_a × 2^e_a  
T = m_T × 2^e_T

Then:

½aT² = (½ × m_a × m_T × m_T) × 2^(e_a + 2e_T)

The mantissa factors are bounded:
- ½ is exactly representable;
- each nonzero frexp mantissa lies in [0.5,1) in magnitude;
- their product remains far from binary64 overflow/underflow for this fixed four-factor expression.

The implementation can multiply the mantissas, accumulate exponents as Python integers, normalize the resulting mantissa with frexp, and defer ldexp until the final output conversion.

For the first displacement term:

uT = (m_u × m_T) × 2^(e_u + e_T)

This prevents an intermediate such as 0.5*a from underflowing before the time factors are applied.

## 4. Why each term should not be converted to float too early

A naïve scaled-product implementation might:
1. calculate uT as a float;
2. calculate ½aT² as a float;
3. call fsum on the two floats.

This fixes premature product underflow only when each individual term is representable. It still fails if:
- a term overflows individually but the sum of opposite-sign terms is representable;
- a term underflows to zero but its exact contribution matters;
- cancellation makes the final sum much smaller than either term.

Therefore the stronger candidate is to retain each term as a signed mantissa/exponent pair until the sum is formed.

## 5. Signed scaled-product-sum candidate

Represent each term as:

term_i = m_i × 2^e_i

with normalized signed mantissa m_i.

Candidate steps:
1. Decompose u, a and T using frexp.
2. Form the two product mantissas and integer exponents without applying ldexp.
3. Normalize both signed terms.
4. Choose a common exponent E = max(e_1,e_2).
5. Scale each mantissa relative to E.
6. Add the aligned mantissas using a documented summation strategy.
7. Normalize the sum.
8. Apply one final ldexp to produce the binary64 displacement.
9. Detect final overflow, subnormal output and nonzero-to-zero underflow.
10. If the aligned small term underflows, the terms nearly cancel, or the error interval crosses zero, use the exact reference path rather than guessing.

### 5.1 Important caveat about exponent alignment

Scaling a much smaller term to a much larger common exponent can underflow it to zero. When the exponents are very far apart, the smaller term cannot cancel the larger term materially, but it may still affect the correctly rounded final value at a boundary.

The implementation must:
- compute a bound for the omitted/aligned term;
- use a documented rounding decision;
- fall back to Fraction if the final rounding/sign cannot be certified.

Do not silently drop the smaller term merely because ldexp returned zero.

## 6. Error-bound derivation for scaled products

Let ε = 2^-53 be binary64 unit roundoff under round-to-nearest, and:

γ_n = nε/(1−nε)

For the scaled acceleration term, there are three nontrivial mantissa multiplications:
- m_a × m_T;
- result × m_T;
- normalization scaling by powers of two is exact while normal and representable.

A normal-range mantissa product therefore has a conservative relative bound of approximately γ_2 or γ_3 depending on whether the initial 0.5 scaling is included as a rounded multiplication. The implementation must count the exact operation DAG rather than assume the smaller count.

For the uT term, one mantissa multiplication contributes approximately ε relative error.

The signed sum introduces another rounding step. A conservative normal-range absolute bound can be expressed as:

E_s ≤ γ_k (|uT| + |½aT²|)

where k is derived from the exact mantissa multiplication and summation sequence. For the current ordinary expression, Batch 52 used γ_4 as a conservative bound. The scaled implementation must derive its own k and include any alignment rounding.

If the final result is subnormal or underflows to zero, the relative model no longer suffices. Use an absolute bound or exact reference comparison.

**No final k value is approved in this document.** The exact implementation and operation DAG must be specified before the proof is finalized.

## 7. Cancellation and signed-sum classification

The displacement condition indicator remains:

κ_s = (|uT| + |½aT²|)/|uT + ½aT²|

If the exact displacement is zero, relative error is undefined. If the computed interval includes zero, the sign cannot be certified.

The scaled sum should return:
- result estimate;
- absolute error bound;
- exponent/underflow/overflow status;
- cancellation indicator;
- sign-certainty state.

If sign certainty is false:
- use Fraction exact arithmetic on the declared input semantics;
- or return NEEDS_REVIEW if the exact fallback exceeds the resource budget.

Do not use an arbitrary fixed epsilon to decide whether the displacement is zero or whether the learner's motion reversed.

## 8. Python 3.12-compatible options

The repository declares Python 3.12.0. The following standard-library options are compatible with the declared version:

| Primitive | Python 3.12 availability | Role | Limitation |
|---|---|---|---|
| math.frexp | Yes | Exact binary decomposition | Does not itself sum products |
| math.ldexp | Yes | Final power-of-two scaling | Final overflow/subnormal behavior still needs handling |
| math.fsum | Yes | More accurate summation | Cannot recover a product already lost/overflowed |
| fractions.Fraction | Yes | Exact rational reference | Big-integer cost requires lexical/exponent budgets |
| decimal.Decimal | Yes | Exact decimal construction and context-controlled arithmetic | Arithmetic rounds to context precision unless sufficient; context/traps required |
| math.fma | No (added in 3.13) | Single-round multiply-add | Not available in declared target |

Do not add a third-party package solely for this formula before measuring the standard-library options.

## 9. Exact Fraction oracle strategy

For binary64 semantics:
- convert u, a and T to Fraction exactly;
- compute v, s and average velocity as exact rationals;
- compare the production float result with the correctly rounded float conversion of the exact rational result;
- detect nonzero exact result that converts to 0.0;
- detect exact result outside binary64 finite range.

For decimal-token semantics:
- construct Fraction from the bounded original decimal strings;
- compute exact rational outputs;
- preserve the raw strings separately for significant-figure reporting.

The two oracle modes must not be mixed. Fraction-from-float verifies arithmetic from the handler's received float values; Fraction-from-decimal verifies the learner's original decimal values.

## 10. Exploratory experiment

The Python 3.13.5 notebook experiment from Batch 53 showed that scaled product evaluation recovered the adversarial displacement term:

- a = 5e-324;
- T = 1e200;
- ordinary left-associated 0.5*a*T*T -> 0.0;
- scaled product via frexp/ldexp -> approximately 2.4703282292062326e76;
- exact Fraction/Decimal reference -> approximately the same representable result.

This validates the core idea for that specific case only. It is not a proof of all exponent/cancellation cases.

A local Python 3.12 interpreter was not available, so no 3.12 performance result is claimed.

## 11. Candidate runtime policy

For the declared Python 3.12 baseline:

1. Raw numeric token admission before float conversion.
2. Exact decimal or rational reference input construction under strict digit/exponent budgets.
3. Scaled product representation for the two displacement terms.
4. Signed scaled sum with a certified error interval.
5. Exact Fraction fallback for ambiguous sign, cancellation or range edge.
6. Single final conversion to binary64 with explicit overflow/underflow/subnormal state.
7. Independent check of v̄ = s/T = (u+v)/2 for T > 0.
8. Separate measurement uncertainty and model-approximation evidence.

This is a candidate design, not a production decision. A measured Render benchmark and owner approval are required.

## 12. Required proof and benchmark work

- Prove the exact mantissa multiplication count and γ_k bound for the selected operation DAG.
- Prove the exponent-alignment error bound, including a term that is too small to align to the common exponent.
- Prove sign classification around cancellation and exact zero.
- Test final subnormal/overflow conversion.
- Compare scaled sum against exact Fraction across exponent boundaries.
- Run microbenchmarks under Python 3.12, not the current Python 3.13.5 notebook.
- Measure p50/p95/p99 CPU, RSS and throughput on the actual Render service.
- Confirm whether exact Fraction should run for every request or only as an ambiguity/fallback oracle.

## 13. Recommendation

1. Continue with scaled signed-product-sum as the leading Python 3.12 fast-path candidate.
2. Keep Fraction as the leading exact oracle/fallback candidate.
3. Do not use separately rounded product floats as the only intermediate representation.
4. Do not claim the scaled algorithm is proven until its operation DAG, error bound and cancellation fallback are fully specified.
5. Keep FMA out of the Python 3.12 baseline.
6. Do not change runtime, dependencies or application code in this research batch.

**D01 remains OPEN.** The scaled algorithm resolves the known premature-product-underflow mechanism in a specific experiment, but its full proof, runtime performance and owner approval remain pending.

## 14. Next research sequence

1. Formalize exact JSON number-token capture and the Pydantic/API schema boundary.
2. Derive the complete signed scaled-sum error interval.
3. Determine exact Fraction input and output budgets from bounded coefficient/exponent sizes.
4. Design a Python 3.12 reproducible benchmark protocol.
5. Reconcile numeric error states with the canonical release-state machine.

**Audit statement:** research/documentation only. No code, tests, dependencies, runtime config, Render service, database, merge or deployment changed.
