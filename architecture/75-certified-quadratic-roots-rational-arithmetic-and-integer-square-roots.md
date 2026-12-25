# 75 — Certified Quadratic Roots with Rational Arithmetic & Integer Square Roots

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 72 — exact/interval root handling for the kinematics equation solver  
**Document ID:** MINDLOOM-QUADRATIC-ROOT-CERTIFICATION-075  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — mathematical method proposed; implementation and performance evidence pending  
**Parent documents:** 00, 40, 46, 69, 70, 71, 73, 74  
**Runtime target:** Python 3.12  
**Change type:** Documentation only. No application code, tests, dependencies, database, merge or deployment changed.

---

## 0. Executive result

Doc 73 established that two of the ten three-known-variable combinations require quadratic roots:
- known ((u,a,s));
- known ((v,a,s)).

The roots can be irrational. A Fraction-only oracle cannot represent them exactly, but this does **not** automatically require a symbolic-algebra dependency.

Python 3.12 provides `math.isqrt(n)`, which returns the floor of the exact square root of a nonnegative integer. Combined with bounded rational arithmetic, it is sufficient to:
1. determine the exact discriminant sign;
2. detect whether a rational square root exists;
3. classify each root's sign exactly;
4. construct certified rational intervals around irrational roots;
5. refine the interval until a requested display rounding is unambiguous or a resource budget is reached.

**Recommendation:** for a narrowly scoped quadratic kinematics solver, represent an irrational root as a quadratic algebraic expression and provide a certified rational interval. Do not convert the discriminant to float before deciding whether roots exist or which time branches are admissible. No SymPy dependency is required for this specific degree-2 method.

This does not prove full any-three solver readiness. Branch ambiguity, model semantics, checked arithmetic, output rounding, and target-runtime budgets remain open.

## 1. Mathematical scope

Assume exact rational inputs and one-dimensional constant acceleration.

### 1.1 Known u, a, s

[
s=ut+rac12at^2
]

Rearrange:

[
rac12at^2+ut-s=0
]

For (a
e0):

[
Delta_1=u^2+2as
]

[
t=rac{-upmsqrt{Delta_1}}{a}
]

### 1.2 Known v, a, s

Using (u=v-at):

[
s=vt-rac12at^2
]

Rearrange:

[
rac12at^2-vt+s=0
]

For (a
e0):

[
Delta_2=v^2-2as
]

[
t=rac{vpmsqrt{Delta_2}}{a}
]

### 1.3 Degenerate a=0 cases

Do not divide by a:
- for known ((u,a,s)) with a=0, solve (s=ut);
- for known ((v,a,s)) with a=0, solve (s=vt).

If the corresponding velocity is nonzero, there may be one time (t=s/u) or (s/v), subject to (tge0). If velocity and displacement are both zero, time is underdetermined. If velocity is zero but displacement is nonzero, the input is inconsistent.

## 2. Exact discriminant classification

Represent the discriminant as a reduced rational:

[
Delta=N/D,quad D>0
]

Before any square root:
- check the exact sign of N;
- if N<0, return NO_REAL_SOLUTION;
- if N=0, there is one repeated root;
- if N>0, there are two algebraic branches before physical filtering.

Never use `math.sqrt(float(Delta))` for existence or branch decisions. A tiny negative exact discriminant must not become zero after float rounding, and a tiny positive exact discriminant must not be lost to underflow.

## 3. Detect whether the rational square root is exact

For reduced (Delta=N/D) with N≥0 and D>0:

1. (r_N=operatorname{isqrt}(N))
2. (r_D=operatorname{isqrt}(D))
3. if (r_N^2=N) and (r_D^2=D), then (sqrt{Delta}=r_N/r_D) exactly;
4. otherwise the square root is irrational.

Why this works: a reduced rational number has a rational square root only when both its reduced numerator and denominator are perfect squares.

Python's `math.isqrt` returns the greatest integer r such that (r^2le N), with no floating-point approximation. It was added in Python 3.8 and is available in the MindLoom Python 3.12 target.

Reference: https://docs.python.org/3.12/library/math.html#math.isqrt

## 4. Canonical algebraic-root representation

Represent a root as:

[
x=alpha+sigmaetasqrt{Delta}
]

where:
- (alphainmathbb Q);
- (etainmathbb Q), (etage0);
- (Deltainmathbb Q), (Deltage0);
- (sigmain{-1,+1}).

The quadratic formula is normalized into this form by making the divisor positive and switching the branch sign if necessary.

Candidate evidence object:

| Field | Purpose |
|---|---|
| root_kind | rational or quadratic_surd |
| rational_part | exact (alpha), if surd |
| radical_coefficient | exact (eta) |
| radicand | reduced (Delta=N/D) |
| branch | plus or minus |
| minimal_polynomial | exact quadratic equation |
| isolating_interval | rational lower/upper bounds |
| interval_precision | scale or denominator used |
| branch_status | admissible, inadmissible, ambiguous |
| source_inputs | IDs of u/v/a/s values |
| solver_version | immutable solver contract |
| arithmetic_budget | budget ID and consumption |

The expression plus its minimal polynomial and input provenance is the exact mathematical evidence. The interval is a certified display/ordering aid, not a replacement for the exact expression.

## 5. Exact root sign classification

Root selection must not rely on a rounded decimal approximation.

For (x=alpha+sigmaetasqrt{Delta}), with (etage0):

- If (sigma=+1):
  - (alphage0) implies (xge0), with equality only if (alpha=0) and (Delta=0);
  - if (alpha<0), compare (eta^2Delta) with (alpha^2):
    - greater ⇒ x>0;
    - equal ⇒ x=0;
    - smaller ⇒ x<0.
- If (sigma=-1):
  - (alphale0) implies (xle0), with equality only in the zero case;
  - if (alpha>0), compare (alpha^2) with (eta^2Delta):
    - greater ⇒ x>0;
    - equal ⇒ x=0;
    - smaller ⇒ x<0.

All comparisons are rational/integer comparisons. They do not require a floating-point square root.

This permits exact classification of:
- negative time;
- positive time;
- zero-time root;
- repeated root;
- two nonnegative roots;
- no admissible nonnegative root.

A domain rule must still decide whether t=0 is a valid solution for the selected question. Do not silently discard it or treat it as an ordinary positive-duration interval.

## 6. Certified rational square-root enclosure

For irrational (sqrt{N/D}), choose a positive integer scale S, for example (S=10^p) for p decimal places.

Compute:

[
Q=leftlfloorrac{N S^2}{D}ightfloor
]

[
L=operatorname{isqrt}(Q)
]

Then:

[
rac{L}{S}lesqrt{N/D}<rac{L+1}{S}
]

The enclosure is exact because:
- Q is the floor of the exact rational (NS^2/D);
- integer square root returns the exact floor of (sqrt Q);
- therefore L is the floor of (Ssqrt{N/D}).

Exactness check:
- if (L^2D=NS^2), the square root is exactly L/S;
- otherwise the upper endpoint is strict.

This uses only bounded integer arithmetic. The scale S must itself be capped by the precision and bit budget.

### 6.1 Enclose the root expression

For:

[
x=alpha+etasqrt{Delta}
]

with (etage0), if (sqrtDeltain[L/S,(L+1)/S]), then:

[
xin[alpha+eta L/S, alpha+eta(L+1)/S]
]

For the minus branch:

[
xin[alpha-eta(L+1)/S, alpha-eta L/S]
]

All endpoints are exact rational values. If (eta=0), the root is rational.

## 7. Certified rounding and learner display

A decimal display must not be generated from an uncertified float root.

Proposed algorithm:
1. build the exact algebraic root expression;
2. classify its sign exactly;
3. choose an initial bounded scale S;
4. compute a certified rational interval;
5. apply the selected rounding rule to both interval endpoints;
6. if both endpoints round to the same display value and the interval does not cross a tie boundary, accept that display;
7. otherwise increase S within the configured precision/bit budget;
8. if no unambiguous display is reached within budget, return NEEDS_REVIEW rather than guessing.

The exact root evidence remains available even when the display is rounded.

Half-even or other display rounding is an owner/pedagogy decision already tracked by D03/D09 and doc 63. This document does not select the display rule.

## 8. Root multiplicity and branch policy

For positive discriminant, the quadratic formula yields two algebraic branches. The system must:
- classify both branches exactly;
- remove roots outside the allowed time domain;
- preserve root multiplicity;
- detect repeated roots when the discriminant is zero;
- return MULTIPLE_VALID_SOLUTIONS if two nonnegative branches remain;
- ask for a branch-defining condition instead of selecting the “first” root;
- distinguish NO_REAL_SOLUTION from REAL_BUT_NO_NONNEGATIVE_TIME;
- never choose a root based only on model prose.

Potential branch-defining conditions:
- first time the object reaches a position;
- later return time;
- before/after a turning point;
- time interval constraints supplied by the learner.

Do not infer these conditions from a textbook story unless the source clearly states them.

## 9. Independent verification

For each quadratic branch:
- verify the discriminant from exact rational inputs;
- verify the root expression satisfies the polynomial algebraically;
- verify the isolating interval contains exactly the intended branch;
- verify the interval endpoints bracket the root;
- verify nonnegative-time classification independently;
- verify the displayed rounded value is shared by both interval endpoints;
- verify the branch result against a separately implemented rational bisection or exact algebraic reference in the evaluation suite.

The exact closed-form expression and interval refinement should not share all helper code with the primary solver. Common-mode input normalization and unit parsing must be included in the risk analysis.

## 10. Resource budget

Root isolation is not unbounded:
- discriminant numerator/denominator bit lengths are bounded by doc 71's checked arithmetic;
- (S^2) adds a scale-dependent bit cost;
- (NS^2) must be preflighted before multiplication;
- integer square-root input bit length is bounded;
- interval endpoint arithmetic is checked;
- refinement count and maximum S are capped;
- output precision and JSON bytes are capped.

Before calculating (NS^2), verify the predicted bit length against the root-isolation budget. A large requested number of display digits must not force unbounded integer growth.

Python's docs define `isqrt`'s exact result but do not promise a particular CPU/RSS cost for all integer sizes. Measure the chosen bit limits on the actual Python 3.12 deployment image.

## 11. Why a symbolic algebra dependency is not required yet

For a quadratic equation with rational coefficients:
- discriminant sign is a rational comparison;
- rational-square detection uses integer square roots;
- root sign is decidable by rational comparisons;
- an irrational root has a compact quadratic-surd representation;
- rational interval enclosures can be computed with `math.isqrt`.

This is a narrow standard-library solution. It does not generalize automatically to cubic/quartic equations, ODEs, symbolic simplification or arbitrary algebraic expressions.

Do not add SymPy solely to solve these two quadratic branches unless a measured future requirement justifies the dependency. If future solver scope grows beyond degree 2, perform a separate symbolic/algebraic-library audit.

## 12. Required adversarial acceptance matrix

Future tests must include:
- negative, zero and positive discriminants;
- perfect-square and non-square rational discriminants;
- rational roots with nontrivial denominators;
- irrational roots near zero;
- exact zero roots;
- repeated roots;
- two positive roots;
- one positive and one negative root;
- two negative roots;
- near-tangent discriminant around zero;
- huge but admitted numerator/denominator bit lengths;
- scale S at budget−1, budget, budget+1;
- interval crossing a decimal rounding tie;
- interval entirely on one side of a rounding tie;
- no display agreement before budget exhaustion;
- no root branch silently chosen when two are admissible;
- exact root expression and minimal polynomial remain linked to input evidence;
- output serialization does not stringify unbounded integers.

These are test designs, not executed tests.

## 13. D15 implications

D15 option B/C becomes mathematically more feasible without a symbolic algebra package for the two quadratic combinations, but it still requires:
- algebraic-root schema;
- branch/ambiguity policy;
- exact interval certification;
- bounded root-isolation resource budget;
- independent root oracle;
- learner-visible multiple-solution behavior.

The recommendation for staged support remains. No any-three claim is approved.

## 14. Batch exit gate

This research pass establishes a standard-library route to exact quadratic-root classification and certified display intervals. It closes the specific “Fraction cannot represent irrational roots” gap at the design level, but it does not close D15 or prove production performance.

## 15. References

1. Python 3.12 `math.isqrt`: https://docs.python.org/3.12/library/math.html#math.isqrt
2. Python 3.12 `fractions`: https://docs.python.org/3.12/library/fractions.html
3. Bill Casselman, University of British Columbia, *Essays on the arithmetic of quadratic fields* (integer square roots and quadratic irrationals): https://personal.math.ubc.ca/~cass/research/pdf/intsqrt.pdf
4. MindLoom docs 63, 69–74.

---

**Final status:** IN_RESEARCH / DRAFT. Quadratic root method proposed; no code, tests, dependencies, benchmarks or owner approvals. D15 and D01 remain OPEN.
