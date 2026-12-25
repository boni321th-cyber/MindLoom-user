# 67 — Correlation Semantics & Conservative Interval Envelopes

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 64 — correlated measurement inputs and interval safety  
**Document ID:** MINDLOOM-CORRELATION-INTERVAL-067  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — v1 conservative contract proposed; covariance/joint-set runtime not approved  
**Parent documents:** 00, 40, 63, 64, 65, 66  
**Repository:** boni321th-cyber/MindLoom-user  
**Branch:** docs/mindloom-architecture-plan  
**Change type:** Documentation only. No application code, tests, dependencies, database, merge or deployment changed.

---

## 0. Executive result

A correction to the wording in Batches 61–63 is required:

**A rectangular interval calculation does not require the physical inputs to be statistically independent in order to provide a safe outer bound.**

If the true joint feasible set J is contained in the Cartesian product box B = U×A×T, then for any deterministic output f:

min_B f ≤ min_J f ≤ max_J f ≤ max_B f.

Therefore:
- the rectangular bounds derived in docs 64–66 remain safe conservative enclosures for correlated inputs, provided each marginal interval is a valid bound;
- they may be wider than necessary because the box includes combinations that the real correlated system cannot attain;
- they must not be described as tight joint bounds when correlation constraints are known but ignored.

This differs from statistical standard-uncertainty propagation. Assuming zero covariance when inputs are correlated can produce an incorrect combined standard uncertainty. GUM requires covariance terms or an explicit independence assumption.

**Recommended v1:** support exact values and explicit bounded intervals. Treat marginal intervals as a conservative outer box. If known correlation is not modeled, label the result CORRELATION_UNMODELED_OUTER_BOUND or return NEEDS_REVIEW when the wider interval prevents a useful conclusion. Do not silently assume statistical independence.

## 1. Two different meanings of correlation

### 1.1 Bounded intervals / feasible sets

Example:
- u ∈ [9,11] m/s;
- a ∈ [−2.2,−1.8] m/s²;
- T ∈ [4.9,5.1] s.

These marginal ranges define a rectangular outer box. The true inputs may be correlated, but if every possible physical input lies within each marginal interval, the box still contains the true joint set.

The box calculation is conservative:
- its minimum is no greater than the true joint minimum;
- its maximum is no less than the true joint maximum.

This can overestimate the range, but it cannot exclude a valid physical outcome.

### 1.2 Statistical standard uncertainty

A standard uncertainty u(x) is not a hard lower/upper bound. A covariance matrix describes statistical relationships between input quantities.

For statistical propagation, zero covariance must not be assumed unless independence/uncorrelatedness is justified.

GUM reference:
- JCGM 100:2008, Guide to the Expression of Uncertainty in Measurement;
- https://www.bipm.org/documents/20126/2071204/JCGM_100_2008_E.pdf/cb0ef43f-baa5-11cf-3f85-4dcd86f77bd6/

## 2. Safe rectangular outer-bound theorem

Let J be any nonempty joint feasible set and B=U×A×T a rectangular box such that J⊆B.

For a deterministic scalar function f:

- because J⊆B, every f(x) for x∈J is also in f(B);
- therefore inf f(B) ≤ inf f(J);
- and sup f(J) ≤ sup f(B).

Thus the output interval calculated over B is a safe outer enclosure of the output over J.

This holds even when:
- u and a share a calibration source;
- acceleration is derived from the same velocity measurements;
- time and velocity have a known dependency;
- the true input set is a line, curve or polytope inside the box.

It may be very conservative, but it remains safe if the marginal intervals are correct.

## 3. Effect on path-distance and reversal contracts

The mathematical derivations in docs 64–66 remain valid for the rectangular outer box.

### 3.1 Path distance

For the true correlated set J⊆B:

D_min(B) ≤ D_min(J)  
D_max(J) ≤ D_max(B).

The box minimum may be too low and box maximum too high. The resulting interval is safe but may not be tight.

### 3.2 Reversal classification

- If every point in the outer box reverses, every point in the true subset also reverses: REVERSAL_CERTAIN is safe.
- If no point in the outer box reverses, no point in the true subset reverses: NO_REVERSAL_CERTAIN is safe.
- If the box contains both reversing and non-reversing cases, the result is only POSSIBLE/INDETERMINATE. The actual correlated subset may have a definite outcome, but the box cannot certify it.

A conservative outer box must never be used to claim a tighter result than its evidence supports.

## 4. Statistical covariance propagation

Let x = [u,a,T]ᵀ and covariance matrix Σ.

For a scalar output y=f(x), the first-order GUM combined standard uncertainty is:

u_c²(y) = gᵀ Σ g

where g is the gradient (sensitivity-coefficient vector).

### 4.1 Final velocity

v = u+aT

Gradient:

g_v = [1, T, a]ᵀ

Therefore:

u_c²(v) = g_vᵀ Σ g_v.

If inputs are uncorrelated, this reduces to:

u_c²(v) = u_u² + T²u_a² + a²u_T².

### 4.2 Displacement

s = uT+½aT²

Gradient:

g_s = [T, ½T², u+aT]ᵀ

Therefore:

u_c²(s) = g_sᵀ Σ g_s.

If inputs are uncorrelated:

u_c²(s) = T²u_u² + ¼T⁴u_a² + (u+aT)²u_T².

### 4.3 Average velocity

v̄ = u+½aT

Gradient:

g_vbar = [1, ½T, ½a]ᵀ.

Use the full covariance matrix where relevant.

### 4.4 Path distance near reversal

Path distance includes an absolute-value integral and a branch change when velocity crosses zero. Near the reversal boundary, the output is not smoothly differentiable with respect to all inputs.

First-order GUM propagation may be unreliable near:
- u=0;
- v(T)=0;
- a=0;
- a turning time close to the interval endpoint.

Use bounded intervals, higher-order analysis or distribution propagation (e.g. JCGM 101 Monte Carlo) when the uncertainty model and required output justify it.

Do not run Monte Carlo by default for ordinary textbook questions.

## 5. Covariance schema and validation

A candidate covariance input must carry:
- ordered variable IDs;
- units for each variable;
- covariance entries with squared/mixed units;
- source/calibration provenance;
- matrix version;
- distribution/standard-uncertainty assumptions.

Validation:
- matrix is square and matches variable count;
- matrix is symmetric within a defined exact/precision rule;
- diagonal entries are nonnegative variances;
- matrix is positive semidefinite;
- correlations satisfy |ρij|≤1;
- units are dimensionally compatible;
- missing covariance is not silently treated as zero when correlation is known.

A correlation matrix has unitless entries and diagonal 1; a covariance matrix has units. They must not be confused.

A covariance matrix alone does not define a hard bounded feasible set. It cannot be converted into exact interval endpoints without an explicit distribution/coverage assumption.

## 6. Joint bounded constraints

For future support, a joint feasible set may be represented as:

- variable references: u, a, T;
- marginal interval bounds;
- linear equalities Cx=d;
- linear inequalities Ax≤b;
- source/evidence references;
- units and normalization version.

This can represent a correlated line or polytope inside the marginal box.

Nonlinear constraints require a separate solver/contract and are not in the first kinematics slice.

The exact path-distance objective is convex in (u,a) for fixed T, but optimizing it over a constrained polytope requires considering the feasible-set geometry, not just the rectangle's four corners and edge candidates. Do not reuse the rectangular candidate proof as if it were a proof for every joint polytope.

## 7. Versioned uncertainty model

Candidate top-level uncertainty types:

| Type | Meaning | v1 handling |
|---|---|---|
| EXACT_BY_PROBLEM_STATEMENT | Word problem treats values as exact | Supported |
| BOUNDED_INTERVAL | Explicit lower/upper measurement bounds | Supported |
| RECTANGULAR_OUTER_BOUND | Marginal intervals used as a conservative box; correlation may exist | Supported with explicit label |
| STANDARD_UNCERTAINTY | Standard uncertainty per input | Advanced; not default |
| COVARIANCE_MODEL | Statistical covariance between inputs | Advanced; requires validated Σ |
| JOINT_FEASIBLE_SET | Explicit equality/inequality constraints | Future |
| DISTRIBUTION_MODEL | Full probability distributions | Advanced; Monte Carlo only when justified |
| NOT_PROVIDED | No uncertainty evidence supplied | Do not invent uncertainty |

For v1:
- a textbook number with no uncertainty notation may be treated as exact by problem statement under the idealized model;
- explicit ± ranges use bounded intervals;
- if correlation is known but only marginal intervals are available, use a conservative rectangular outer bound and label it;
- if the learner expects a tight correlated result, ask for the joint relation or return NEEDS_REVIEW;
- do not assume zero covariance for statistical uncertainty.

## 8. Example: correlation can make the box much wider

Suppose:
- U=[9,11] m/s;
- A=[−2.2,−1.8] m/s²;
- T=5 s.

Assume the actual measured relationship is a=−0.2u.

Then for every admissible u:
- v(T)=u−0.2u×5=0;
- the object reaches zero velocity exactly at the endpoint.

The marginal rectangular box also includes combinations such as:
- u=9, a=−2.2 → v=−2 m/s;
- u=11, a=−1.8 → v=2 m/s.

The box therefore reports a possible sign change/ambiguous endpoint, while the true correlated relation gives v(T)=0 for all admissible u.

The box is safe but not tight. A joint relation is required to certify the exact endpoint behavior.

## 9. Corrections to Batches 61–63 wording

The prior documents use “independent rectangular intervals” as a scope assumption. The more precise statement is:

- The exact candidate extrema in docs 64–66 are the extrema over a rectangular box.
- If the box is the actual feasible set, the bounds are exact for that model.
- If the box is only the product of marginal ranges and the true inputs are correlated, the same bounds remain safe outer bounds but may be conservative.
- Statistical standard-uncertainty propagation is a separate model and requires covariance where relevant.

The proof is not valid for an arbitrary joint feasible set without additional optimization work.

## 10. Acceptance matrix

No tests were added or run. These are future requirements.

| ID | Scenario | Expected behavior |
|---|---|---|
| CR-01 | Joint set is a subset of marginal box | Box output interval encloses joint output |
| CR-02 | Correlation known, only marginals available | Mark RECTANGULAR_OUTER_BOUND |
| CR-03 | Box reversal certain | True subset reversal is also certain |
| CR-04 | Box reversal ambiguous, joint relation definite | Do not claim certainty without joint constraint |
| CR-05 | Correlated standard uncertainties | Include covariance terms |
| CR-06 | Covariance omitted but correlation known | Do not assume zero covariance |
| CR-07 | Covariance matrix not PSD | Reject invalid statistical model |
| CR-08 | Correlation matrix mistaken for covariance | Reject unit/schema mismatch |
| CR-09 | Covariance matrix supplied as hard bounds | Reject missing distribution/support semantics |
| CR-10 | Joint linear constraint supplied | Route to supported joint-set solver or NEEDS_REVIEW |
| CR-11 | Nonlinear joint constraint | Unsupported until a separate contract exists |
| CR-12 | Path distance under correlated inputs | Rectangular enclosure safe but marked potentially conservative |
| CR-13 | Exact textbook values, no uncertainty | Do not invent a measurement uncertainty |
| CR-14 | NCTB ± measurement range | Use bounded interval, not a standard deviation |

## 11. Recommendation

1. Correct the interval contract: rectangular boxes are safe outer enclosures even if the actual inputs are correlated.
2. Label tight rectangular results separately from conservative outer bounds.
3. Support exact values and bounded intervals first.
4. Never assume zero covariance when a statistical correlation is known.
5. Keep covariance matrices separate from bounded feasible sets.
6. Require a positive-semidefinite covariance matrix with dimensionally correct entries.
7. Defer joint polytope optimization and distribution propagation until a concrete capability requires them.
8. Use the rectangular outer box as a safe fallback when only marginal bounds are available.
9. Return NEEDS_REVIEW if the wider box prevents a useful learner-facing conclusion.
10. Do not install SciPy or another solver solely for this first kinematics slice.

**D01 and the uncertainty model remain OPEN.** This batch clarifies what the current rectangular proofs do and do not guarantee; it does not approve a covariance or joint-feasible-set runtime.

## 12. Next research sequence

1. Define signed-zero, zero-time and endpoint-turn learner semantics.
2. Reconcile conservative interval states with canonical release states.
3. Define exact rational/algebraic work budgets.
4. Decide whether standard uncertainty/covariance is v1 or advanced-only.
5. Prepare an owner decision brief for correlation, reversal and path-distance behavior.

**Audit statement:** research/documentation only. No code, tests, dependencies, database, merge or deployment changed.
