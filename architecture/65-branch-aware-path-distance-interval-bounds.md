# 65 — Branch-Aware Path-Distance Interval Bounds

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 62 — total path distance under bounded 1D kinematics inputs  
**Document ID:** MINDLOOM-KINEMATICS-PATHDIST-065  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — analytic candidate derived; certified implementation pending  
**Parent documents:** 00, 40, 55, 59, 60, 62, 63, 64  
**Repository:** boni321th-cyber/MindLoom-user  
**Branch:** docs/mindloom-architecture-plan  
**Change type:** Documentation only. No application code, tests, dependencies, database, merge or deployment changed.

---

## 0. Executive result

Batch 61 established exact interval bounds for signed displacement and final velocity. This batch addresses a different quantity: **total path distance**.

For constant acceleration:

D(u,a,T) = ∫₀ᵀ |u+at| dt

For one exact trajectory:
- if velocity does not reverse, D = |s(T)|;
- if velocity reverses at τ = −u/a inside (0,T), D = |u|τ/2 + |v(T)|(T−τ)/2;
- equivalently, in the reversal branch, D = (u²+v(T)²)/(2|a|).

The path distance is nondecreasing in T. For fixed T it is convex in (u,a). Therefore:
- maximum over an independent rectangular U×A input region occurs at a corner;
- minimum is not guaranteed to occur at a corner;
- a minimum can occur at an interior point of a rectangle edge;
- the minimum may involve √2, so exact Fraction alone is not enough for every interval endpoint.

A safe first implementation should support exact nominal path distance and bounded path-distance intervals only where the analytic candidate set is proven. Ambiguous/correlated/unsupported cases must return NEEDS_REVIEW or a clearly conservative bound, not a fabricated narrow interval.

## 1. Definitions

Let:
- U = [uL,uH];
- A = [aL,aH];
- T = [tL,tH];
- 0 ≤ tL ≤ tH.

Assume:
- independent rectangular input intervals;
- constant acceleration within the interval;
- one-dimensional signed velocity;
- no discontinuity in position or velocity;
- all input values and units are already validated.

Total path distance is:

D(u,a,T) = ∫₀ᵀ |u+at| dt

It is always nonnegative and nondecreasing with T because:

∂D/∂T = |u+aT| ≥ 0.

Therefore:
- minimum over T∈[tL,tH] occurs at tL;
- maximum over T∈[tL,tH] occurs at tH.

This reduces the interval problem to optimizing over U×A at the two time endpoints.

## 2. Exact path distance for a single trajectory

Define:
- vT = u+aT;
- sT = uT+½aT².

### 2.1 No reversal

If u and vT have the same strict sign, or if a=0:

D = |sT|.

If u=0 or vT=0, this formula remains valid at the boundary.

### 2.2 Reversal

If u and vT have opposite signs:
- τ = −u/a, where 0 < τ < T;
- the turning-point displacement is sτ = −u²/(2a);
- total distance is |sτ| + |sT−sτ|.

Equivalent formula:

D = (u²+vT²)/(2|a|).

The formula is valid only in the reversal branch. Do not use it when a=0 or when the turning point lies outside the interval.

### 2.3 Example: distance differs from displacement

Inputs:
- u = 10 m/s;
- a = −2 m/s²;
- T = 6 s.

Then:
- turning time τ = 5 s;
- final velocity vT = −2 m/s;
- final displacement sT = 24 m;
- turning-point displacement = 25 m;
- total path distance D = 25 + |24−25| = 26 m;
- average velocity = 24/6 = 4 m/s;
- average speed = 26/6 = 13/3 ≈ 4.333 m/s.

A result schema must not label 24 m as total distance or 4 m/s as average speed.

## 3. Convexity and maximum over input intervals

For fixed T:

D(u,a,T) = ∫₀ᵀ |u+at| dt

For every fixed t, |u+at| is convex in (u,a). The integral of convex functions is convex. Therefore D is convex over the (u,a) plane.

A convex function on a compact rectangle reaches a maximum at an extreme point. Thus:

D_max = max D(u_i,a_j,tH)

where:
- u_i ∈ {uL,uH};
- a_j ∈ {aL,aH}.

Only four corner evaluations are required for the maximum, after time monotonicity has selected tH.

This is a safe maximum rule for independent rectangular intervals.

## 4. Why the minimum is not corner-only

A convex function can have an interior minimum. Two examples:

### 4.1 Interior minimum along an acceleration edge

Inputs:
- U = [10,10] m/s;
- A = [−3,−1] m/s²;
- T = 10 s.

The minimum along this fixed-u edge occurs at:

a* = −√2 u/T = −√2 ≈ −1.41421356 m/s².

This value lies inside A.

The minimum path distance is:

D_min = |u|T(√2−1) ≈ 41.421356 m.

Corner values are larger:
- a=−3: D≈83.3333 m;
- a=−1: D=50 m.

Therefore evaluating only rectangle corners misses the true minimum.

### 4.2 Interior minimum along a velocity edge

Inputs:
- U = [5,15] m/s;
- A = [−2,−2] m/s²;
- T = 10 s.

The minimum along the fixed-a edge occurs at:

u* = −aT/2 = 10 m/s.

This lies inside U.

At u=10:
- turning time = 5 s;
- path distance = 50 m.

At the corners u=5 and u=15, path distance is 62.5 m. Corner-only evaluation again misses the true minimum.

## 5. Analytic minimum candidates for fixed T

For T>0 and an independent rectangular U×A:

1. If (0,0) lies inside U×A, the minimum is zero.
2. Otherwise, no nonzero smooth interior stationary point exists.
3. The minimum must occur on one of the four rectangle edges.
4. Each edge is a one-dimensional convex function; its minimum occurs at an endpoint or at a stationary point.

### 5.1 Proof that no nonzero smooth interior minimum exists

In a no-reversal region, D is either:

D = uT + ½aT²

or its negative.

Its gradient is nonzero for T>0, so there is no smooth interior stationary point.

In the reversal region with u>0 and a=−b<0:

D = u²/b − uT + bT²/2.

Partial derivatives:

∂D/∂u = 2u/b − T

∂D/∂b = −u²/b² + T²/2.

Setting both to zero would require:
- u/b = T/2;
- u/b = T/√2.

These cannot both hold for T>0. The u<0,a>0 case is symmetric.

At branch boundaries u=0 or vT=0, the subgradient does not produce a nonzero interior minimum. The only zero-valued interior minimum is u=a=0, if that point is admissible.

### 5.2 Candidate stationary point on a fixed-u edge

For fixed u, differentiate D with respect to a:

∂D/∂a = ∫₀ᵀ t·sign(u+at) dt.

In the reversal branch, setting the derivative to zero gives turning time:

τ = T/√2.

Therefore:

a* = −√2 u/T.

This candidate is included only if it lies within [aL,aH] and the corresponding trajectory is in the reversal branch.

At this point:

D = |u|T(√2−1).

### 5.3 Candidate stationary point on a fixed-a edge

For fixed a, differentiate D with respect to u:

∂D/∂u = ∫₀ᵀ sign(u+at) dt.

In the reversal branch, setting the derivative to zero gives:

τ = T/2.

Therefore:

u* = −aT/2.

This candidate is included only if it lies within [uL,uH] and the corresponding trajectory is in the reversal branch.

At this point:

D = |a|T²/4.

### 5.4 Candidate set

For T=tL>0, candidate minimum values are:
- four rectangle corners;
- for each fixed u edge, a* = −√2u/T if inside A;
- for each fixed a edge, u* = −aT/2 if inside U;
- zero if (0,0) is in U×A.

If tL=0, D_min=0.

The maximum is evaluated at the four corners at tH.

This candidate set is analytically justified for the stated independent rectangular model. It does not automatically apply to correlated or constrained input sets.

## 6. Exact comparison and irrational stationary values

The candidate a* and minimum value can contain √2. They are algebraic, not rational, even when all input endpoints are rational.

A standard-library-compatible enclosure can be built with integer square root:

For precision scale N=10^p:

q = isqrt(2N²)

Then:

q/N ≤ √2 < (q+1)/N.

This yields an exact rational enclosure for √2. Multiplying by |u|T gives an exact rational enclosure for:

|u|T(√2−1).

Membership of a* in the acceleration interval can be checked without floating-point comparison. For positive X=√2|u|/T and positive c:

X ≤ c iff 2u² ≤ c²T².

These are rational comparisons when u,T,c are rational.

If the candidate lies close to an interval boundary, increase p or return NEEDS_REVIEW. Do not use an unbounded float comparison to decide whether a stationary point is inside the interval.

## 7. Safe fallback when the analytic interval cannot be certified

The system should not fabricate a tight path-distance interval if:
- input intervals are correlated;
- acceleration or velocity intervals cross zero and branch splitting is incomplete;
- the stationary-point membership is ambiguous at configured precision;
- unit conversion uncertainty is unresolved;
- the resource budget prevents a certified calculation.

Candidate safe behavior:
- retain the nominal exact path distance if it is certified;
- report a conservative path-distance enclosure when available;
- otherwise return NEEDS_REVIEW / INTERVAL_NOT_CERTIFIED;
- do not substitute |displacement interval| for path distance.

For a very conservative upper bound, velocity magnitude over the interval can be bounded by endpoint values because v(t) is linear. Then:

D ≤ T × max(|u|,|vT|)

with the maximum taken over the allowed input region. This bound is safe but may be loose. A future implementation should prefer the exact convex-corner maximum.

## 8. Reversal and path-distance state coupling

The result should carry separate fields:
- signed_displacement;
- total_path_distance;
- final_velocity;
- average_velocity;
- average_speed;
- reversal_status;
- turning_time, if defined;
- interval_certification_status.

Possible reversal states:
- REVERSAL_CERTAIN;
- NO_REVERSAL_CERTAIN;
- REVERSAL_POSSIBLE;
- TURN_AT_ENDPOINT_POSSIBLE;
- STARTS_FROM_REST;
- SIGN_INDETERMINATE.

Path-distance calculation must consume the same validated input/evidence tuple as the displacement and velocity calculations. The model cannot independently invent a reversal or distance label.

## 9. Acceptance matrix

No tests were added or run. These are future requirements.

| ID | Scenario | Expected result |
|---|---|---|
| PD-01 | u=10,a=−2,T=6 | displacement 24 m; path distance 26 m |
| PD-02 | u=10,a=−2,T=6 | average velocity 4 m/s; average speed 13/3 m/s |
| PD-03 | U=[10,10], A=[−3,−1], T=10 | minimum at a*=−√2, not a corner |
| PD-04 | U=[5,15], A=[−2,−2], T=10 | minimum at u*=10, not a corner |
| PD-05 | U=[10,10], A=[−2,−2], T=[5,7] | path distance interval [25,29] m |
| PD-06 | U=[10,10], A=[−2,−2], T=[0,10] | path distance interval [0,50] m |
| PD-07 | U×A contains origin | minimum path distance 0 if admissible |
| PD-08 | T interval includes zero | minimum distance 0 |
| PD-09 | maximum over U×A | four corners at tH contain maximum |
| PD-10 | stationary a* near interval boundary | exact/rational comparison or NEEDS_REVIEW |
| PD-11 | correlated U and A | do not apply rectangular proof without joint constraints |
| PD-12 | acceleration interval includes zero | split branches or use certified fallback |
| PD-13 | no reversal | D=|s| |
| PD-14 | reversal possible but not certain | path-distance interval must include both branches |
| PD-15 | unit conversion unresolved | no path-distance execution |

## 10. Recommendation

1. Keep signed displacement and total path distance as separate outputs.
2. For nominal inputs, use the exact piecewise path-distance formula.
3. For interval inputs, use time monotonicity and convexity.
4. Compute the maximum at four corners at tH.
5. Compute the minimum using corners plus the derived edge stationary candidates and origin test.
6. Use rational enclosures for √2; do not rely on a rounded float membership test.
7. Use NEEDS_REVIEW when correlation or branch uncertainty invalidates the proof.
8. Do not use |displacement| as a proxy for path distance when reversal is possible.
9. Keep average speed separate from average velocity.
10. Do not implement until the path-distance evidence is reconciled with the canonical result schema.

**D01 and D09 remain OPEN.** This batch derives a candidate exact interval method for independent rectangular inputs; correlated-input path-distance optimization remains out of scope.

## 11. Next research sequence

1. Prove the edge-minimum candidate set for all degenerate intervals and zero-boundary cases.
2. Define correlated-input support or explicitly prohibit it in v1.
3. Formalize exact algebraic interval representation and resource limits.
4. Reconcile path-distance and average-speed outputs with learner-visible lesson semantics.
5. Add the path-distance states to the canonical release/traceability matrix after owner approval.

**Audit statement:** research/documentation only. No code, tests, dependencies, database, merge or deployment changed.


Correction addendum — Batch 64 (25 December 2026)

The path-distance extrema derived here are exact for the rectangular box U×A×T. If the box is only the product of marginal intervals and the actual inputs are correlated, the result remains a safe outer bound for any true joint subset, but may be conservative. The word “independent” is not required for enclosure safety; it is required only if the box is claimed to be the actual feasible set. See document 67.
