# 56 — Scaled Arithmetic, Fraction, Decimal & FMA Strategy Research

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 53 — arithmetic strategy and cost comparison  
**Document ID:** MINDLOOM-KINEMATICS-ARITHMETIC-056  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — candidate strategy comparison; no runtime strategy approved  
**Parent documents:** 00, 40, 50, 54, 55  
**Repository:** boni321th-cyber/MindLoom-user  
**Branch:** docs/mindloom-architecture-plan  
**Source inspected:** main/src/engines/physics_engine.py, SHA 532ac1668edc4c65babfef0f270a6125536a85d2  
**Change type:** Documentation only. No application code, tests, dependencies, database, merge or deployment changed.

---

## 0. Executive result

Batch 52 established that the current displacement expression can lose a nonzero term through intermediate underflow while still returning a finite result. This batch evaluates candidate arithmetic approaches.

Five options were examined:

1. ordinary binary64 expression order;
2. scaled binary64 multiplication using frexp/ldexp;
3. fused multiply-add (FMA);
4. Decimal arithmetic with explicit precision, exponent bounds and traps;
5. exact Fraction arithmetic from binary floats or original decimal tokens.

A small exploratory microbenchmark was run in the available Python 3.13.5 notebook runtime. It is not a Render benchmark and is not a production load test.

Observed median-like timings per 20,000 calculations:
- ordinary float: approximately 0.156 microseconds/call;
- scaled float: approximately 2.30 microseconds/call;
- FMA + scaled float: approximately 1.98 microseconds/call;
- Fraction from binary64 inputs: approximately 8.85 microseconds/call;
- Decimal with 50-digit context: approximately 3.0 microseconds/call;
- Fraction from decimal strings: approximately 10.24 microseconds/call.

These are single-process microbenchmark observations, not target production latency or CPU utilization. They show that exact arithmetic has a higher relative cost but a small absolute per-calculation cost in this environment. A Render concurrency benchmark is still required.

**Leading research direction:** bounded raw-token admission + exact Fraction reference arithmetic + a carefully bounded float/scaled-float fast path. Fraction can serve as a deterministic oracle for a three-scalar kinematics problem; the fast path can be retained only where its intermediate range and error envelope are certified. Do not approve this as production design until Render profiling and owner decisions are complete.

## 1. Source and numerical requirements

The current handler in main uses:
- float conversion for u, a and t;
- final velocity u + a*t;
- displacement u*t + 0.5*a*t*t;
- average velocity s/t.

The exact source order is recorded in Batch 52. The required strategy must:
- preserve the original numeric token or a lossless decimal representation;
- detect nonzero-to-zero input conversion;
- avoid premature intermediate underflow/overflow;
- produce a bounded absolute error near zero;
- detect cancellation before using a rounded sign to classify reversal;
- keep measurement uncertainty separate from numerical error;
- have a separate reference path;
- bound coefficient digits, exponent size and aggregate work before arbitrary-precision operations.

## 2. Authoritative implementation references

### R1 — Python Fraction documentation

- URL: https://docs.python.org/3/library/fractions.html
- Findings:
  - Fraction supports rational arithmetic.
  - Construction from float or Decimal preserves the exact represented value.
  - Fraction.from_float(0.3) is not the same rational as Fraction(3, 10).
  - Construction from a decimal string can represent that decimal exactly.
- Use: choose the reference semantics explicitly: exact binary float inputs or exact original decimal tokens.

### R2 — Python Decimal documentation

- URL: https://docs.python.org/3/library/decimal.html
- Findings:
  - Decimal can represent decimal tokens exactly.
  - Context controls precision, rounding, exponent limits and signal/trap behavior.
  - Signals include Inexact, Rounded, Subnormal, Overflow and Underflow.
  - Decimal construction from a string preserves the input decimal; construction from a float represents the exact binary float value.
- Use: Decimal is useful for preserving learner-entered decimal intent and controlled decimal arithmetic, but default precision 28 is not a universal exactness guarantee.

### R3 — Python math documentation: frexp, ldexp and fma

- URL: https://docs.python.org/3/library/math.html
- Findings:
  - frexp decomposes a finite nonzero float exactly into a mantissa m and integer exponent e, where x = m × 2^e and 0.5 ≤ |m| < 1.
  - ldexp scales a float by an integer power of two.
  - fma computes x*y+z as if with infinite precision and range followed by one rounding; available from Python 3.13.
- Use: scaled product evaluation can prevent intermediate exponent underflow/overflow; FMA can reduce one rounding in suitable expressions. Neither is a complete oracle.

### R4 — NIST DLMF §3.1

- URL: https://dlmf.nist.gov/3.1
- Findings: interval arithmetic bounds rounding effects with outward-rounded endpoints; rational arithmetic provides exact rational values; absolute error remains meaningful when relative error is undefined near zero.
- Use: exact reference and/or certified error intervals for sign classification.

## 3. Strategy A — Ordinary binary64 expression order

### Advantages
- Lowest per-call overhead.
- Native hardware arithmetic.
- Simple code.

### Weaknesses
- Current expression order can underflow intermediate terms.
- Numeric decimal tokens may be lost during float conversion.
- Finite-only checks do not detect all underflow.
- Cancellation can make a rounded sign unreliable.
- The current source does not produce an operation-specific error bound.

### Decision
Retain only as a baseline or a certified fast path after preconditions are established. It is not sufficient as the sole verification method.

## 4. Strategy B — Scaled binary64 products

### 4.1 Principle

For a finite nonzero float x, frexp gives:

x = m_x × 2^{e_x}

where 0.5 ≤ |m_x| < 1.

A product such as 0.5 × a × T × T can be computed by:
1. decomposing each factor into mantissa and exponent;
2. multiplying only bounded mantissas;
3. summing integer exponents;
4. normalizing the mantissa;
5. applying one final power-of-two scaling with ldexp.

This avoids losing a term merely because an early product such as 0.5*a underflows before later multiplication by a large T.

### 4.2 What it fixes

- Avoids premature underflow/overflow in intermediate multiplication when the final product is representable.
- Uses standard-library functions, not an added dependency.
- Preserves binary-float input semantics.

### 4.3 What it does not fix

- Mantissa multiplications still round.
- Final ldexp can still overflow or underflow if the true product is outside binary64 range.
- The sum of two products can still suffer cancellation.
- Decimal token conversion error remains.
- A scaled product is not an independent exact oracle.

### 4.4 Required controls

- check every input is finite before decomposition;
- define zero and signed-zero behavior;
- handle exponent sums safely;
- catch final overflow and detect nonzero-to-zero underflow;
- compute an error bound for mantissa multiplication and final scaling;
- use a stable sum and independent reference for the final addition.

## 5. Strategy C — Fused multiply-add

### Advantages
- One final rounding for x*y+z.
- Can reduce the rounding error of final velocity u+aT.
- Can avoid a separate rounded product before addition.

### Limitations
- Python math.fma requires Python 3.13 or newer.
- Deployed Render runtime was not verified in this batch.
- FMA does not preserve original decimal tokens.
- FMA does not fix the current displacement term's 0.5*a intermediate underflow if that product is computed before FMA.
- FMA does not remove problem conditioning or measurement uncertainty.
- FMA is not an independent oracle.

### Decision
Treat FMA as an optional fast-path primitive after runtime compatibility verification. Never make it the only correctness mechanism.

## 6. Strategy D — Decimal

### Advantages
- Exact construction from original decimal strings.
- Preserves trailing zeros and decimal exponent.
- Explicit precision, rounding and exponent bounds.
- Underflow, Subnormal, Overflow, Inexact and Rounded signals can be trapped or inspected.
- More natural representation for learner-entered decimal values.

### Limitations
- Arithmetic is governed by a context and may round unless precision is sufficient.
- Default precision 28 is not sufficient for arbitrary input token lengths or severe cancellation.
- Exponent bounds and coefficient digit limits are still required.
- Decimal values may be converted to binary float downstream, reintroducing conversion issues.
- Decimal arithmetic is slower than native float in the exploratory local benchmark.

### Required controls
- construct from the original string/decimal token, never from an already-rounded float when decimal intent matters;
- set an explicit local context;
- define precision from bounded input digits/exponent span and operation count;
- configure Emax/Emin;
- trap or record Inexact, Rounded, Subnormal, Underflow, Overflow and InvalidOperation as appropriate;
- do not silently mix Decimal and float;
- preserve the original token separately for significant-figure reporting.

### Decision
A strong decimal-input representation and candidate reference path, but not automatically the best universal runtime engine.

## 7. Strategy E — Exact Fraction arithmetic

### 7.1 Binary-float semantics

Fraction.from_float(u), Fraction.from_float(a) and Fraction.from_float(T) represent the exact binary64 values that the current handler received.

Then:
- exact final velocity = U + A×T;
- exact displacement = U×T + (1/2)×A×T×T;
- exact average velocity = exact displacement / T, for T ≠ 0.

The result is a rational number. It can be converted to float once at the output boundary, with explicit overflow and nonzero-to-zero underflow detection.

### 7.2 Decimal-token semantics

Fraction constructed from a bounded decimal string represents that decimal value exactly. This gives a different reference from Fraction.from_float when the decimal token was not exactly representable in binary.

The reference contract must state which semantics is authoritative:
- exact binary inputs: validates arithmetic from the handler's actual floats;
- exact decimal tokens: validates the intended decimal values before binary conversion.

Do not compare these as if they were the same mathematical input.

### 7.3 Advantages

- Exact rational arithmetic for the formulas.
- No intermediate binary64 underflow/overflow during the rational calculation.
- Exact sign determination for reversal classification.
- Independent reference path for the float handler.
- No extra third-party package.

### 7.4 Limitations

- Integer numerator/denominator sizes can grow with token digits and exponent.
- A huge decimal exponent can create very large integers.
- GCD normalization and big-integer arithmetic have variable cost.
- Resource limits must be enforced before parsing or constructing Fraction.
- Exact rational output still must be rounded to a display/float representation at the API boundary.

### Decision
Strongest simple oracle candidate for this small formula, provided lexical and exponent budgets are enforced. Whether it should run on every production request or only on the verification/fallback path depends on Render profiling.

## 8. Exploratory microbenchmark

### 8.1 Environment and method

- Runtime: available notebook Python 3.13.5.
- Workload: one kinematics calculation with u=16.67, a=0.278, T=60.
- Repetitions: 20,000 calls per run, 3 runs per strategy.
- Included: conversion/arithmetic and result tuple creation for each function.
- Not included: HTTP/API, Pydantic, model routing, database, logging, concurrent load or Render overhead.
- Purpose: compare rough relative implementation cost, not establish production latency.

### 8.2 Observed results

| Strategy | Approx. time/call | Relative to ordinary float |
|---|---:|---:|
| Ordinary float | 0.156 µs | 1.0× |
| Scaled float | 2.30 µs | 14.7× |
| FMA + scaled float | 1.98 µs | 12.7× |
| Fraction from binary64 | 8.85 µs | 56.7× |
| Decimal, precision 50 | 3.0 µs | 19.2× |
| Fraction from decimal strings | 10.24 µs | 65.6× |

These timings are approximate, from a single-process local microbenchmark. They are not statistically rigorous performance claims, and must not be used as Render capacity estimates.

### 8.3 Interpretation

- Native float is fastest but the current source's expression order has a confirmed intermediate-underflow failure.
- Scaled float is materially slower in relative terms but still only a few microseconds per call in this notebook.
- Fraction is the slowest tested approach but remains around 9–10 microseconds per call in this small benchmark.
- Decimal at precision 50 is between scaled float and Fraction in this workload, but precision 50 is not proven sufficient for arbitrary inputs.
- A small formula's exact oracle may be affordable, but concurrent request behavior and worst-case exponents must be measured on the actual backend.

## 9. Candidate hybrid architecture

Candidate, not approved:

1. Capture raw numeric tokens before lossy float conversion.
2. Enforce coefficient length, exponent and aggregate request budgets.
3. Parse exact decimal values into bounded rational/decimal representations.
4. Run a native/scaled binary64 fast path only when its operation range and error envelope are certified.
5. Run an exact Fraction reference on every request if Render profiling permits; otherwise use it for all boundary/ambiguous cases and a documented independent sampling/monitoring policy for the remainder.
6. Compare final velocity, displacement and average velocity identities.
7. If the exact result cannot be represented as finite binary64, classify overflow; if a nonzero result rounds to zero, classify underflow.
8. If sign/error intervals cross zero, do not guess a reversal branch.
9. Keep model uncertainty, measurement uncertainty, unit conversion and arithmetic roundoff separate.
10. Bind the evidence to the numeric-policy and capability-model version.

The policy must not silently downgrade an exact reference failure to a verified float answer.

## 10. Required target-runtime benchmark plan

Before selecting a production path, measure on the actual Render runtime:

- exact Python version and build;
- ordinary float, scaled float, FMA, Decimal and Fraction;
- normal educational values and high-magnitude textbook examples;
- smallest normal/subnormal and exponent-boundary cases;
- cancellation and exact-zero cases;
- decimal token lengths and exponent limits;
- p50/p95/p99 CPU time;
- per-request peak memory/RSS;
- throughput under concurrent requests;
- cancellation, timeout and resource exhaustion;
- cold-start/import cost;
- impact on API worker concurrency and request latency.

Do not infer Render capacity from this notebook benchmark.

## 11. Recommendation

1. Use Fraction as the leading independent arithmetic oracle candidate.
2. Preserve decimal tokens before any float conversion.
3. Evaluate scaled binary64 as a possible fast path to avoid intermediate exponent loss.
4. Use FMA only where runtime support is verified and the operation benefits from one-rounding semantics.
5. Treat Decimal as a useful decimal-input/reporting option, not an automatic replacement for all physics calculations.
6. Do not use a fixed Decimal precision without proving it covers the accepted input budget and cancellation envelope.
7. Benchmark all candidates on Render before deciding whether exact Fraction runs for every request or only as a fallback/reference.
8. Do not add dependencies for this arithmetic slice unless measured evidence demonstrates a need.

**D01 remains OPEN.** This batch identifies a practical exact-reference candidate and demonstrates that its local per-call cost is small, but no production arithmetic strategy is approved.

## 12. Next research sequence

1. Inspect the exact deployed Python runtime and Render resource profile before considering FMA.
2. Derive and prove a scaled-product error bound for the exact source expression.
3. Formalize JSON number-token preservation and schema parsing semantics.
4. Define output conversion behavior for exact rational values outside binary64 normal/subnormal ranges.
5. Prepare a benchmark harness design and adversarial corpus; do not run production tests or change code until explicitly authorized.

**Audit statement:** research/documentation only. No code, tests, dependencies, database, merge or deployment changed.
