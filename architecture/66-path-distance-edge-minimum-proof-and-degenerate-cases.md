# 66 — Path-Distance Edge-Minimum Proof & Degenerate Cases

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 63 — proof completion for independent rectangular path-distance intervals  
**Document ID:** MINDLOOM-KINEMATICS-PATHDIST-PROOF-066  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — analytic proof completed for stated domain; implementation and correlated-input support pending  
**Parent documents:** 00, 40, 55, 60, 63, 64, 65  
**Repository:** boni321th-cyber/MindLoom-user  
**Branch:** docs/mindloom-architecture-plan  
**Change type:** Documentation only. No application code, tests, dependencies, database, merge or deployment changed.

---

## 0. Executive result

This batch completes the analytic candidate proof for total path-distance bounds over independent rectangular input intervals for the constant-acceleration 1D model.

For:

D(u,a,T) = ∫₀ᵀ |u+at| dt

with U=[uL,uH], A=[aL,aH], T=[tL,tH] and 0≤tL≤tH:

- D is continuous and nondecreasing in T.
- For fixed T, D is convex in (u,a).
- The maximum over U×A occurs at one of the four corners.
- If (0,0) is inside U×A, the minimum is zero.
- Otherwise there is no nonzero smooth interior minimum; the minimum lies on the rectangle boundary.
- Each boundary edge is a one-dimensional convex function. Its minimum occurs at an endpoint or at a derived stationary point:
  - fixed u: a* = −√2u/T;
  - fixed a: u* = −aT/2.
- Degenerate intervals and zero boundaries are handled explicitly.
- The only irrational candidate value is |u|T(√2−1), which can be enclosed with exact rational bounds using integer square root.

This proof is limited to independent rectangular input intervals, nonnegative time and constant acceleration. Correlated inputs and non-rectangular feasible sets require a different optimization contract.

## 1. Domain and assumptions

Inputs:
- U = [uL,uH];
- A = [aL,aH];
- T = [tL,tH];
- 0 ≤ tL ≤ tH.

Assumptions:
- all endpoint values are finite and have validated units;
- every combination in the rectangular set is admissible;
- u, a and T are independent bounded inputs;
- acceleration is constant throughout the interval;
- one-dimensional signed velocity is used.

Path distance:

D(u,a,T) = ∫₀ᵀ |u+at|dt.

The integrand is continuous, so D is continuous. Since the input box is compact and connected, the range of D is a compact interval [D_min,D_max].

## 2. Time monotonicity

For fixed u and a:

D(u,a,T) = ∫₀ᵀ |u+at|dt.

For T≥0:

∂D/∂T = |u+aT| ≥ 0.

Therefore D is nondecreasing in T for every admissible (u,a).

Consequences:
- global minimum over T∈[tL,tH] occurs at tL;
- global maximum over T∈[tL,tH] occurs at tH;
- if tL=0, D_min=0;
- if tL>0, optimize over U×A at fixed T=tL;
- for D_max, optimize over U×A at fixed T=tH.

This reduction is exact.

## 3. Convexity in initial velocity and acceleration

For fixed t, |u+at| is convex in (u,a), because absolute value is convex and u+at is affine.

The integral of convex functions is convex. Therefore:

D(u,a,T) = ∫₀ᵀ |u+at|dt

is convex in (u,a) for fixed T.

### 3.1 Maximum at rectangle corners

A convex function on a compact polytope attains a maximum at an extreme point. A rectangle's extreme points are its four corners.

Therefore:

D_max = max{
D(uL,aL,tH),
D(uL,aH,tH),
D(uH,aL,tH),
D(uH,aH,tH)
}.

This remains true for degenerate rectangles; duplicate corners may be removed.

## 4. No nonzero smooth interior minimum

At a point where u+at is nonzero for almost all t, the gradient is:

∂D/∂u = ∫₀ᵀ sign(u+at)dt

∂D/∂a = ∫₀ᵀ t·sign(u+at)dt.

### 4.1 No reversal

If velocity keeps one strict sign on (0,T), then:

∂D/∂u = +T or −T.

For T>0 this is nonzero, so no smooth interior minimum exists.

### 4.2 One interior reversal

If velocity crosses zero at τ∈(0,T), it can cross only once because u+at is linear.

For a>0, velocity is negative before τ and positive after:
- ∂D/∂u = T−2τ;
- ∂D/∂a = T²/2−τ².

A stationary point would require:
- τ=T/2;
- τ=T/√2.

These cannot both hold for T>0.

For a<0, the signs reverse:
- ∂D/∂u = 2τ−T;
- ∂D/∂a = τ²−T²/2.

The same incompatible conditions result.

### 4.3 Boundary zero cases

- If u=0 and a≠0, velocity has one sign for all t>0 and ∂D/∂u is nonzero.
- If u+aT=0 and u≠0, the zero occurs at the endpoint; velocity has one strict sign on (0,T), so ∂D/∂u is nonzero.
- If a=0 and u≠0, D=|u|T and the gradient is nonzero.
- If u=a=0, D=0.

Therefore the only nonzero-dimensional interior minimum is excluded; the origin (u,a)=(0,0), if admissible, is the zero-valued minimum.

## 5. Minimum on a fixed-u boundary edge

Fix u=u₀ and vary a.

The edge function:

φ(a) = ∫₀ᵀ |u₀+at|dt

is convex in a.

If u₀=0:
- φ(a)=½|a|T²;
- minimum is at a=0 if 0∈A, otherwise at the endpoint of A nearest zero.

If u₀≠0:
- if velocity does not reverse, the derivative has a fixed nonzero sign;
- if velocity reverses at τ∈(0,T), then for u₀>0,a<0:

∂φ/∂a = τ²−T²/2.

For u₀<0,a>0 the sign is reversed but the zero is identical.

Set derivative to zero:

τ² = T²/2

τ = T/√2.

Since τ=−u₀/a:

a* = −√2u₀/T.

This is the only interior stationary point on a fixed-u edge. If it lies inside A, evaluate it; otherwise the edge minimum is at an endpoint.

At the stationary point:

D(u₀,a*,T) = |u₀|T(√2−1).

## 6. Minimum on a fixed-a boundary edge

Fix a=a₀ and vary u.

The edge function:

ψ(u) = ∫₀ᵀ |u+a₀t|dt

is convex in u.

If a₀=0:
- ψ(u)=|u|T;
- minimum is at u=0 if 0∈U, otherwise at the endpoint nearest zero.

If a₀≠0:
- if velocity does not reverse, derivative has a fixed nonzero sign;
- if velocity reverses at τ∈(0,T), then:

∂ψ/∂u = ±(2τ−T).

Set derivative to zero:

τ = T/2.

Since τ=−u/a₀:

u* = −a₀T/2.

This is the only interior stationary point on a fixed-a edge. If it lies inside U, evaluate it; otherwise the edge minimum is at an endpoint.

At the stationary point:

D(u*,a₀,T) = |a₀|T²/4.

## 7. Complete candidate set

For fixed T>0, define candidates:

### 7.1 Rectangle corners
Evaluate D at:
- (uL,aL);
- (uL,aH);
- (uH,aL);
- (uH,aH).

### 7.2 Origin
If uL≤0≤uH and aL≤0≤aH, include D(0,0,T)=0.

### 7.3 Fixed-u edge stationary candidates
For each u∈{uL,uH}:
- if u≠0, calculate a*=−√2u/T;
- if a*∈[aL,aH], include D(u,a*,T)=|u|T(√2−1);
- if u=0 and 0∈A, origin candidate already covers zero;
- otherwise edge endpoints are already included.

### 7.4 Fixed-a edge stationary candidates
For each a∈{aL,aH}:
- calculate u*=−aT/2;
- if u*∈[uL,uH], include D(u*,a,T)=|a|T²/4;
- otherwise edge endpoints are already included.

The minimum of this finite candidate set is the exact D_min for the stated rectangular model, except that the √2 candidate is algebraic and must be represented or enclosed appropriately.

For a time interval:
- use T=tL for D_min;
- use T=tH for D_max;
- if tL=0, D_min=0.

## 8. Degenerate interval and zero-boundary table

| Case | Required handling |
|---|---|
| T=0 | D=0 for every u,a |
| T interval begins at 0 | D_min=0 |
| U and A both contain zero | D_min=0 |
| U is a point, A is an interval | fixed-u edge proof applies |
| A is a point, U is an interval | fixed-a edge proof applies |
| U and A are both points | single exact trajectory |
| u=0, a≠0 | D=½|a|T²; starts from rest |
| a=0, u≠0 | D=|u|T; no reversal |
| u=0, a=0 | D=0 |
| v(T)=0, u≠0 | turn exactly at endpoint; D=|s(T)| |
| u and a same strict sign | no reversal |
| u and a opposite signs, turn outside interval | no reversal within the interval |
| interval crosses zero | use candidate set; never divide by an interval containing zero |
| correlated U/A/T | rectangular proof is not valid without a joint feasible-set model |

## 9. Exact membership test for a*

For u≠0 and T>0:

a* = −√2u/T.

A floating-point approximation to √2 must not decide whether a* is inside A.

Let X=√2|u|/T >0. Compare X to positive rational bounds by squaring:

X ≤ c  iff  2u² ≤ c²T².

X ≥ c  iff  2u² ≥ c²T².

Handle sign of a* separately:
- u>0 implies a*<0;
- u<0 implies a*>0.

All comparisons are exact rational comparisons if u,T and interval endpoints are rational.

## 10. Rational enclosure for the algebraic minimum

The stationary minimum value is:

D* = |u|T(√2−1).

For N=10^p, compute:

q = isqrt(2N²).

Then:

q/N ≤ √2 < (q+1)/N.

Therefore:

|u|T(q/N−1) ≤ D* < |u|T((q+1)/N−1).

Both endpoints are rational if u and T are rational.

This gives a certified enclosure without a floating-point approximation to √2. The precision p and maximum integer size must be bounded by the runtime resource policy.

If the interval endpoint or candidate membership remains ambiguous at the configured p, increase p within budget or return INTERVAL_NOT_CERTIFIED.

## 11. Degenerate examples

### Example A — acceleration interval collapses to a point

U=[10,10], A=[−2,−2], T=[5,7].

- D(5)=25 m;
- D(7)=29 m;
- D is nondecreasing in time.

Therefore path-distance interval = [25,29] m.

### Example B — initial-velocity interval collapses to a point

U=[10,10], A=[−3,−1], T=[10,10].

- stationary a*=−√2 ≈−1.41421356 lies inside A;
- minimum D=100(√2−1) ≈41.421356 m;
- maximum occurs at a corner, a=−3, giving 83.333… m.

### Example C — acceleration interval collapses to a point

U=[5,15], A=[−2,−2], T=[10,10].

- stationary u*=10 lies inside U;
- minimum D=|−2|×100/4=50 m;
- both velocity endpoints u=5 and u=15 give 62.5 m.

### Example D — zero lies inside both intervals

U=[−1,2], A=[−3,4], T=[1,5].

The admissible pair u=0,a=0 gives D=0 for every T. Therefore D_min=0.

### Example E — time begins at zero

T=[0,5].

D(0)=0 for every admissible u,a. Therefore D_min=0 even if U×A does not contain the origin.

## 12. Certified implementation outline

For independent rectangular inputs:

1. Validate units, finite endpoints and resource budgets.
2. If tL=0, set D_min=0; otherwise evaluate the minimum candidate set at tL.
3. Evaluate four rectangle corners at tH for D_max.
4. Evaluate exact rational candidates with Fraction.
5. Check a* membership using squared rational comparisons.
6. Enclose the algebraic √2 candidate with isqrt-based rational bounds.
7. Select the minimum/maximum candidate bounds with outward-safe comparison.
8. Preserve whether the exact bound is rational or algebraic-enclosed.
9. If input correlation, branch semantics or precision budget invalidates the proof, return INTERVAL_NOT_CERTIFIED.
10. Convert interval endpoints to binary64 only at the output boundary using outward rounding.

No third-party library is required for this low-dimensional model.

## 13. Acceptance matrix

No tests were added or run. These are future requirements.

| ID | Case | Expected |
|---|---|---|
| PM-01 | T=0 | D=0 |
| PM-02 | T interval [0,T] | D_min=0 |
| PM-03 | U×A contains origin | D_min=0 |
| PM-04 | U point, A interval | fixed-u edge candidate checked |
| PM-05 | A point, U interval | fixed-a edge candidate checked |
| PM-06 | both intervals points | nominal path-distance formula |
| PM-07 | u=0, a≠0 | ½|a|T² |
| PM-08 | a=0, u≠0 | |u|T |
| PM-09 | v(T)=0 | endpoint turn; no post-turn segment |
| PM-10 | fixed-u edge a*=−√2u/T | stationary minimum included |
| PM-11 | fixed-a edge u*=−aT/2 | stationary minimum included |
| PM-12 | stationary candidate outside interval | nearest endpoint selected |
| PM-13 | a* exactly at interval boundary | candidate included once; stable result |
| PM-14 | degenerate interval with signed zero | canonical zero and raw sign metadata separate |
| PM-15 | irrational minimum enclosure | rational lower/upper enclose exact value |
| PM-16 | resource cap on p | explicit not-certified state, no unbounded integer growth |
| PM-17 | correlated inputs | rectangular proof rejected |
| PM-18 | convex maximum | four corners at tH contain maximum |

## 14. Recommendation

1. Accept the candidate proof only for independent rectangular intervals and nonnegative time.
2. Use four corners for maximum path distance.
3. Use the complete edge candidate set for minimum path distance.
4. Handle zero and degenerate intervals explicitly.
5. Use squared rational comparisons for stationary-point membership.
6. Use integer-square-root rational enclosures for √2.
7. Keep exact nominal path distance separate from interval bounds.
8. Reject correlated input sets until a joint-feasible-set contract is designed.
9. Keep path distance, displacement, average speed and average velocity as separate fields.
10. Do not implement until the owner approves the output contract and resource limits.

**D01 and D09 remain OPEN.** The analytic proof is complete for the stated independent rectangular domain; implementation, runtime measurement and correlated-input support remain unapproved.

## 15. Next research sequence

1. Define the joint-feasible-set contract for correlated measurement inputs or explicitly prohibit them in v1.
2. Derive signed-zero, zero-time and endpoint-turn learner semantics.
3. Reconcile path-distance interval states with the canonical release state machine.
4. Set resource budgets for exact rational and algebraic enclosure work.
5. Prepare the owner decision brief for path-distance, reversal and precision behavior.

**Audit statement:** research/documentation only. No code, tests, dependencies, database, merge or deployment changed.


Correction addendum — Batch 64 (25 December 2026)

The edge-minimum proof is exact for the rectangular box U×A at fixed T. If the true joint feasible set is a correlated subset of that box, the box minimum and maximum still safely enclose the joint path-distance range, but may not be tight. Do not apply the rectangular candidate set as an exact optimizer for a non-rectangular joint feasible set. See document 67.
