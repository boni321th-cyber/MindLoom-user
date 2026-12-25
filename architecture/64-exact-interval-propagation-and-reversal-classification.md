# 64 — Exact Interval Propagation & Reversal Classification

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 61 — exact bounded-input analysis for 1D kinematics  
**Document ID:** MINDLOOM-KINEMATICS-INTERVAL-064  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — mathematical contract proposed; implementation proof pending  
**Parent documents:** 00, 40, 55, 56, 59, 60, 62, 63  
**Repository:** boni321th-cyber/MindLoom-user  
**Branch:** docs/mindloom-architecture-plan  
**Change type:** Documentation only. No application code, tests, dependencies, database, merge or deployment changed.

---

## 0. Executive result

The NCTB measurement examples use bounded input ranges and worst-case output intervals. For the 1D constant-acceleration equations, a useful exact interval method can be derived without naïvely applying interval arithmetic to every repeated occurrence of the same variable.

Let:
- U = [uL,uH] be initial-velocity interval;
- A = [aL,aH] be acceleration interval;
- T = [tL,tH] be elapsed-time interval;
- 0 ≤ tL ≤ tH.

For independent rectangular input intervals:

1. **Final velocity** v = u+aT is bilinear; its extrema occur at interval corners.
2. **Displacement** s = uT+½aT² is monotone in u and a for T≥0, but quadratic in T. Its global minimum and maximum can occur at an interior stationary time T* = −u/a. Endpoint-only propagation is unsafe.
3. **Average velocity** for T>0 is exactly u+½aT; its interval extrema occur at corners. At T=0 it is undefined under the current contract.
4. **Reversal** must be classified from the signs of initial and final velocity, with interval-aware statuses. A rounded nominal sign is not enough.
5. **Total path distance** differs from signed displacement when a reversal occurs; it requires a separate piecewise calculation.

Exact Fraction interval endpoints provide a practical low-dimensional reference. Conversion to binary64 can be outward-rounded by comparing the exact Fraction with Fraction.from_float and using math.nextafter when necessary.

## 1. Input contract

Use bounded intervals:
- U = [uL,uH];
- A = [aL,aH];
- T = [tL,tH], with tL ≥ 0.

All endpoints must have:
- exact source lexeme or exact rational reference;
- unit/dimension validation;
- finite coefficient/exponent budget;
- source and uncertainty provenance.

This derivation assumes:
- the intervals form an independent rectangular set;
- all combinations of endpoints are physically admissible;
- time is nonnegative;
- acceleration is constant during the modeled interval.

If inputs are correlated or constrained by a joint measurement model, the rectangular interval may be too wide or invalid. Use a joint feasible region instead.

## 2. Final-velocity interval

Formula:

v(u,a,t) = u + at

For t ≥ 0, v is nondecreasing in u and a. For fixed u and a it is linear in t.

Therefore:
- v_min = min(uL + aL tL, uL + aL tH);
- v_max = max(uH + aH tL, uH + aH tH).

Equivalently, evaluating all eight corners is safe but redundant for this independent rectangular model.

Use exact rational arithmetic on interval endpoints when possible. Do not use an arbitrary epsilon to decide whether the interval crosses zero.

## 3. Displacement interval — interior stationary point

Formula:

s(u,a,t) = ut + ½at²

For fixed t ≥ 0:
- ∂s/∂u = t ≥ 0;
- ∂s/∂a = ½t² ≥ 0.

Thus the minimum over U and A at each fixed t occurs at (uL,aL), and the maximum occurs at (uH,aH).

Define:
- f_min(t) = uL t + ½aL t²;
- f_max(t) = uH t + ½aH t².

Each is quadratic in t. The derivative is:

f'(t) = u + at

If a ≠ 0, the stationary time is:

t* = −u/a

For the minimum:
1. evaluate f_min at tL and tH;
2. if aL ≠ 0 and −uL/aL lies in [tL,tH], also evaluate f_min(t*);
3. choose the minimum of all candidates.

For the maximum:
1. evaluate f_max at tL and tH;
2. if aH ≠ 0 and −uH/aH lies in [tL,tH], also evaluate f_max(t*);
3. choose the maximum of all candidates.

This is exact for independent rectangular intervals and t ≥ 0. If correlations or additional constraints exist, the endpoint monotonicity argument must be revisited.

### 3.1 Why endpoint-only propagation fails

Example:
- u = 10 m/s;
- a = −2 m/s²;
- T ∈ [0,10] s.

Then:

s(t) = 10t − t²

Endpoint values:
- s(0)=0;
- s(10)=0.

But the stationary point is:
- t* = 5 s;
- s(5)=25 m.

The true interval is not [0,0]; the maximum is 25 m. An endpoint-only method would be catastrophically wrong.

This example should be a mandatory future interval-acceptance scenario.

## 4. Average-velocity interval

For T > 0:

v̄ = s/T = u + ½aT

This algebraic identity is exact for constant acceleration. Since it is bilinear in a and T and linear in u, extrema over independent rectangular intervals occur at corners:

- v̄_min = min(u_i + ½a_j t_k);
- v̄_max = max(u_i + ½a_j t_k);

for u_i ∈ {uL,uH}, a_j ∈ {aL,aH}, t_k ∈ {tL,tH}.

If T includes zero:
- average velocity is undefined at exactly T=0 under the current contract;
- for positive times approaching zero, the limiting value is u;
- report a separate undefined-at-zero state and, if needed, the closure of the positive-time interval.

Do not silently divide by zero or report a fabricated average.

## 5. Reversal classification

For one exact trajectory with constant acceleration, velocity is:

v(t) = u + at

If u ≠ 0:
- reversal occurs within (0,T) exactly when u and v(T) have opposite signs;
- if u and v(T) have the same strict sign, no reversal occurs;
- if v(T)=0, the object reaches zero velocity at the endpoint;
- if u=0, the object starts from rest; there is no initial direction to reverse.

### 5.1 Interval-aware result states

Candidate statuses:
- REVERSAL_CERTAIN;
- NO_REVERSAL_CERTAIN;
- REVERSAL_POSSIBLE;
- TURN_AT_ENDPOINT_POSSIBLE;
- STARTS_FROM_REST;
- SIGN_INDETERMINATE;
- NOT_APPLICABLE.

Simple sufficient conditions:
- if U is strictly positive and V is strictly negative, reversal is certain;
- if U is strictly negative and V is strictly positive, reversal is certain;
- if U and V are both strictly positive, no reversal is certain;
- if U and V are both strictly negative, no reversal is certain;
- if either interval crosses/includes zero, use a more detailed joint interval analysis.

### 5.2 Turning-time bounds for sign-fixed U and A

If U is strictly positive and A is strictly negative:

τ = −u/a = u/|a|

For U=[uL,uH], A=[aL,aH] with 0<uL≤uH and aL≤aH<0:

τ_min = uL/(-aL)  
τ_max = uH/(-aH)

Then:
- if tH < τ_min: NO_REVERSAL_CERTAIN;
- if tL > τ_max: REVERSAL_CERTAIN;
- if the time interval overlaps [τ_min,τ_max]: REVERSAL_POSSIBLE or TURN_AT_ENDPOINT_POSSIBLE.

For U strictly negative and A strictly positive:

τ = |u|/a

The bounds are:

τ_min = (-uH)/aH  
τ_max = (-uL)/aL

Intervals that cross zero must be split into sign-consistent subintervals or reported indeterminate. Never divide by an interval containing zero without a separate branch.

### 5.3 Exact sign oracle

If the final-velocity error interval crosses zero:
- use exact Fraction arithmetic on the declared input semantics;
- or return NEEDS_REVIEW if the exact reference is outside the resource budget.

The engine must not choose a reversal branch from a rounded float sign alone.

## 6. Displacement versus total path distance

Signed displacement:

s(T) = uT + ½aT²

Total path distance is not always |s(T)|.

If there is no reversal:
- path distance = |s(T)|.

If a reversal occurs at τ = −u/a with 0 < τ < T:
- turning-point displacement s(τ) = −u²/(2a);
- total path distance = |s(τ)| + |s(T)−s(τ)|.

Example:
- u=10 m/s;
- a=−2 m/s²;
- T=6 s;
- τ=5 s;
- final velocity = −2 m/s;
- final displacement = 24 m;
- turning-point displacement = 25 m;
- total path distance = 25 + |24−25| = 26 m;
- average velocity = 24/6 = 4 m/s;
- average speed = 26/6 ≈ 4.333 m/s.

The output schema must not label signed displacement as total distance or average velocity as average speed.

For uncertain inputs, path-distance bounds are piecewise and depend on whether each admissible trajectory reverses. They require branch-aware interval optimization; they are not obtained by simply taking absolute values of the displacement interval.

## 7. Exact Fraction interval endpoints and outward float conversion

For exact decimal/rational inputs:
- parse interval endpoints as Fraction;
- compute exact lower and upper results;
- retain exact rational endpoints as canonical evidence.

If a binary64 display is required, convert each exact endpoint outward.

For exact rational x:
1. f = float(x);
2. f_exact = Fraction.from_float(f);
3. for a lower endpoint, if f_exact > x, replace f with math.nextafter(f, −infinity);
4. for an upper endpoint, if f_exact < x, replace f with math.nextafter(f, +infinity);
5. classify overflow and nonzero-to-zero underflow explicitly.

This produces a binary64 enclosure of the exact rational endpoint, subject to explicit overflow handling. Preserve signed-zero source metadata separately because Fraction does not distinguish +0 and −0.

Do not round both interval endpoints to nearest and then claim the result is a guaranteed enclosure.

## 8. Numerical error and measurement uncertainty remain separate

There are two different interval-like objects:

1. **Measurement interval:** the allowed physical input values, e.g. u ∈ [9.9,10.1] m/s.
2. **Numerical error interval:** a bound around a computed result due to finite precision.

If exact Fraction propagation is used on the measurement interval, the resulting output interval already reflects the input range. Do not add a floating-point error interval a second time unless the final computation itself used a rounded fast path.

For a float fast path:
- retain measurement interval;
- retain arithmetic error bound;
- show whether the fast-path result is enclosed by the exact reference interval.

Standard uncertainty is not a bounded interval and must remain a separate evidence type.

## 9. Signed-zero and zero-boundary behavior

IEEE signed zero may appear in:
- parsed -0 or -0.0;
- multiplication by a negative value;
- cancellation;
- underflow.

Candidate policy:
- preserve the original raw token and sign code point;
- preserve a signed_zero_present metadata flag;
- use exact mathematical zero for the canonical rational value;
- do not infer physical direction from IEEE −0.0;
- do not show “−0 m/s” unless a curriculum/display decision explicitly requires it;
- for time, normalize −0 to mathematical zero while preserving the source lexeme.

D09 remains OPEN; this document does not approve the learner display rule.

## 10. Acceptance matrix

No tests were added or run. These are future requirements.

| ID | Scenario | Expected behavior |
|---|---|---|
| IV-01 | u=10, a=−2, T=[0,10] | Displacement max includes interior value 25 m at 5 s |
| IV-02 | u=−10, a=2, T=[0,10] | Displacement min includes −25 m at 5 s |
| IV-03 | u interval positive, final velocity interval negative | REVERSAL_CERTAIN |
| IV-04 | u=10, a=−2, T=[4,6] | REVERSAL_POSSIBLE; velocity interval crosses zero |
| IV-05 | u=10, a=−2, T=[6,7] | REVERSAL_CERTAIN |
| IV-06 | u=10, a=−2, T=[0,4] | NO_REVERSAL_CERTAIN |
| IV-07 | u=0, a>0 | STARTS_FROM_REST; no initial direction reversal |
| IV-08 | final velocity interval touches zero | TURN_AT_ENDPOINT_POSSIBLE or indeterminate |
| IV-09 | time interval includes zero | Average velocity undefined at zero; positive-time closure separate |
| IV-10 | path reversal | Distance 26 m and displacement 24 m for u=10,a=−2,T=6 |
| IV-11 | average speed vs average velocity | 4.333… m/s vs 4 m/s in IV-10 |
| IV-12 | input intervals correlated | Rectangular interval assumption not silently applied |
| IV-13 | exact rational endpoint not representable | Float display is outward-rounded |
| IV-14 | exact nonzero endpoint below binary64 range | Nonzero-to-zero underflow is explicitly classified |
| IV-15 | negative zero input | Raw sign preserved; no physical direction inferred |
| IV-16 | a interval crosses zero | Split branches or report uncertainty; no unsafe division |
| IV-17 | t interval spans a turning point | Stationary point included in displacement range |
| IV-18 | model assumption not constant acceleration | Block this interval formula or route to another model |

## 11. Recommendation

1. Use exact rational interval propagation for the first low-dimensional 1D kernel reference.
2. Use endpoint extrema for final velocity and average velocity.
3. Include interior stationary time for displacement.
4. Classify reversal using exact sign/turning-time evidence.
5. Keep path distance separate from signed displacement.
6. Keep average speed separate from average velocity.
7. Preserve measurement intervals separately from floating-point error bounds.
8. Use outward rounding when converting exact interval endpoints to binary64.
9. Keep signed-zero presentation behind D09 approval.
10. Do not implement until this mathematical contract is reconciled with the canonical result and QuantityEvidence schemas.

**D01, D09 and the interval policy remain OPEN.** This batch provides a derivation for independent rectangular intervals; correlated-input and total-path-distance interval optimization remain future research.

## 12. Next research sequence

1. Derive branch-aware path-distance bounds under interval inputs.
2. Define the exact signed-zero and zero-time semantics.
3. Reconcile interval statuses with the canonical release state machine.
4. Define whether interval arithmetic runs for every request or only when uncertainty is provided.
5. Build a teacher-reviewed measurement corpus and exact rational oracle corpus.

**Audit statement:** research/documentation only. No code, tests, dependencies, database, merge or deployment changed.


Correction addendum — Batch 64 (25 December 2026)

The interval formulas in this document compute extrema over the rectangular box U×A×T. Statistical independence is not required for the resulting interval to be a safe outer enclosure if the true joint feasible set is a subset of that box. If correlations are known but not modeled, the result may be conservative rather than tight. Use the status RECTANGULAR_OUTER_BOUND; do not claim exact joint extrema. See document 67.
