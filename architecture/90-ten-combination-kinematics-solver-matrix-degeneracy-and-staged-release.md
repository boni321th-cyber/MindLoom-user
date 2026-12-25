# 90 — Ten-Combination Kinematics Solver Matrix, Degeneracy & Staged Capability Release

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 87 — complete equation-combination contract under D15/D24  
**Document ID:** MINDLOOM-TEN-COMBINATION-SOLVER-MATRIX-090  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — matrix refined; D15 remains OPEN  
**Parent documents:** 00, 40, 46, 73, 75, 76, 77, 85, 86, 88, 89  
**External curriculum evidence:** NCTB Boi 2027-labelled secondary transcription (edition unresolved); official NCTB 2026 PDF metadata and OCR limitations in doc 91  
**Change type:** Documentation only. No application code, tests, dependencies, database, merge or deployment changed.

---

## 0. Executive result

### Curriculum-source provenance correction

The algebraic ten-combination matrix is a mathematical analysis of the constant-a model and does not depend on NCTB's adoption of “any three quantities”. The secondary page cited in doc 73 is 2027-labelled but not verified against an official 2027 PDF; the available official file metadata inspected in doc 91 identifies the 2026 edition. Do not claim NCTB requires any-three support until an official page image is human-verified.



Doc 73 correctly identifies the ten three-known-variable combinations of the five constant-acceleration quantities:

\[
u,\ v,\ a,\ t,\ s
\]

This batch re-evaluates all ten combinations against the new constraints from docs 81–89:
- exact source binding;
- semantic quantity types;
- constant/average/instantaneous acceleration distinction;
- frame and axis evidence;
- exact rational/algebraic arithmetic;
- independent oracle requirements;
- branch/degeneracy handling;
- resource and release-state policy.

**Critical refinement:** the ten-combination algebraic table is valid only under a one-dimensional constant-acceleration model with consistent frame and axis. It is not a universal solver for any three numbers that happen to have compatible units.

Also, when acceleration is only an interval-average:
- \(u,\bar a,t\) determine final velocity;
- \(u,v,t\) determine average acceleration;
- displacement is not determined without a velocity-time profile.

Therefore capability contracts must specify both the known-variable combination and the semantic kind of acceleration.

## 1. Five canonical quantities

| Symbol | Semantic kind | Dimension | Sign |
|---|---|---|---|
| u | initial velocity component | L/T | signed |
| v | final velocity component | L/T | signed |
| a | constant acceleration component | L/T² | signed |
| t | elapsed duration | T | nonnegative |
| s | displacement component | L | signed |

All quantities must share:
- one reference frame;
- one fixed axis;
- one interval;
- one consistent SI conversion contract.

Distance, speed magnitude, time instant and deceleration magnitude are not interchangeable with these five typed quantities.

## 2. Ten combinations — complete constant-a matrix

The following formulas assume:
- constant signed acceleration over the full interval;
- t>0 unless a boundary case is explicitly stated;
- one-dimensional motion;
- consistent frame and axis;
- exact canonical SI values.

| Known inputs | Unknown outputs | Formula | Main condition |
|---|---|---|---|
| u, a, t | v, s | v=u+at; s=ut+½at² | Current handler's input triple |
| u, v, t | a, s | a=(v−u)/t; s=½(u+v)t | t>0 |
| u, v, a | t, s | t=(v−u)/a; s=½(u+v)t | a≠0; t≥0 |
| u, a, s | t, v | ½at²+ut−s=0; v=u+at | Quadratic roots and t≥0 |
| u, v, s | a, t | t=2s/(u+v); a=(v−u)/t | u+v≠0; t>0 |
| u, t, s | a, v | a=2(s−ut)/t²; v=u+at | t>0 |
| v, a, t | u, s | u=v−at; s=½(u+v)t | t≥0 |
| v, a, s | u, t | ½at²−vt+s=0; u=v−at | Quadratic roots and t≥0 |
| v, t, s | u, a | u=2s/t−v; a=2(v−s/t)/t | t>0 |
| a, t, s | u, v | u=s/t−½at; v=s/t+½at | t>0 |

This table is an equation-coverage specification, not an assertion that all ten are currently implemented.

## 3. Acceleration semantic split changes the matrix

### 3.1 Constant acceleration

All ten combinations may be algebraically solvable subject to:
- model validity;
- nonzero denominators;
- nonnegative elapsed time;
- exact branch filtering;
- semantic/frame/axis checks.

### 3.2 Average acceleration

By definition:

\[
\bar a=(v-u)/t
\]

For t>0:
- u, ā, t → v;
- u, v, t → ā;
- u, v, ā → t if ā≠0.

But average acceleration does not specify the velocity-time curve. Therefore:
- s cannot generally be derived from u, ā, t;
- s=½(u+v)t cannot be used without constant acceleration;
- v²−u²=2as cannot be used with average acceleration as if it were constant.

### 3.3 Instantaneous acceleration

A single instantaneous a(t₀) does not determine endpoint v or displacement over a nonzero interval. The time function or a valid interval model is needed.

### 3.4 Piecewise acceleration

Each segment must have:
- its own constant acceleration;
- positive duration;
- shared boundary time;
- position/velocity continuity unless an explicit impulse/collision model says otherwise;
- exact segment order and resource budgets.

Do not average all segment accelerations into one fictitious constant value.

## 4. Degeneracy and branch matrix

### 4.1 Zero duration

For t=0:
- v=u;
- s=0;
- average acceleration is undefined;
- average velocity is undefined;
- acceleration cannot be inferred from u and v at a single instant.

Do not divide by t.

### 4.2 Zero acceleration in u,v,a

If a=0:
- if u≠v, inputs are inconsistent with the constant-a model;
- if u=v, elapsed time is not determined by this triple;
- displacement still depends on elapsed time.

### 4.3 Zero acceleration in u,a,s

If a=0:
- if u≠0, t=s/u and v=u, subject to t≥0;
- if u=0 and s=0, time is underdetermined;
- if u=0 and s≠0, no solution.

### 4.4 Singular u,v,s case

From:

\[
s=\frac{u+v}{2}t
\]

If u+v=0:
- if s≠0, no finite positive-time constant-a solution;
- if s=0, t is not uniquely determined from the triple;
- if u=v=0 and s=0, a=0 for any positive t under the constant-a model;
- if u=−v≠0 and s=0, t can vary and a changes with t.

If u+v≠0:
- calculate t=2s/(u+v);
- require t>0;
- then derive a=(v−u)/t.

### 4.5 Quadratic branches

For (u,a,s):

\[
\Delta_u=u^2+2as
\]

\[
t=\frac{-u\pm\sqrt{\Delta_u}}{a},\quad a\ne0
\]

For (v,a,s):

\[
\Delta_v=v^2-2as
\]

\[
t=\frac{v\pm\sqrt{\Delta_v}}{a},\quad a\ne0
\]

Classify:
- negative discriminant: no real root;
- zero discriminant: one repeated root;
- positive discriminant: two algebraic candidates before filtering;
- no nonnegative roots: no physical elapsed-time solution;
- one nonnegative root: unique admissible time;
- two nonnegative roots: two valid branches; do not silently choose one.

If both roots are valid, the learner's wording must establish whether they want the first/earliest event, later event, or all solutions. Otherwise return both or ask.

## 5. Output truthfulness by input set

A capability must not promise every unknown output simply because three fields are present.

| Known set | Guaranteed outputs under constant-a | Conditional/undefined outputs |
|---|---|---|
| u,a,t | v,s | average velocity undefined at t=0 |
| u,v,t | a,s | t=0 boundary |
| u,v,a | t,s | a=0 singular |
| u,a,s | t,v | 0/1/2 roots |
| u,v,s | a,t | u+v=0 singular |
| u,t,s | a,v | t=0 singular |
| v,a,t | u,s | t=0 boundary |
| v,a,s | u,t | 0/1/2 roots |
| v,t,s | u,a | t=0 singular |
| a,t,s | u,v | t=0 singular |

For average-a-only inputs, only definitionally determined endpoint/average quantities may be returned. Do not claim displacement without a profile.

## 6. Exact solver and oracle requirements

### 6.1 Rational branches

Use exact rational arithmetic for:
- linear solutions;
- unit conversion;
- denominator checks;
- exact zero/sign comparisons;
- singularity classification.

### 6.2 Quadratic branches

Require:
- exact discriminant;
- exact sign;
- perfect-square detection for rational discriminants;
- rational root when the square root is rational;
- algebraic root representation or certified interval otherwise;
- exact nonnegative-time filtering;
- branch identity and root ordering;
- root residual verification;
- rounding certification.

Fraction alone is not sufficient for irrational roots.

### 6.3 Independent verification

Each branch needs:
- source QuantityEvidence;
- typed schema and frame/axis checks;
- model-validity status;
- independent algebraic oracle;
- branch/degeneracy verification;
- lesson claim references;
- resource budget evidence.

Do not let the LLM choose a quadratic root or upgrade the result's release state.

## 7. Capability staging recommendation

### Stage 0 — Verified forward kernel

Capability:
- inputs: u, constant a, t;
- outputs: v, s, average velocity when t>0;
- exact rational arithmetic;
- independent oracle;
- strict frame/axis/model gates.

This is the current source-supported input shape, but the current float implementation does not yet meet the proposed verification contract.

### Stage 1 — Definition-only endpoint capabilities

Separate narrow capabilities:
- endpoint velocity from u + average acceleration + t;
- average acceleration from u + v + t.

These can be mathematically valid without assuming constant acceleration. They must not output displacement unless a constant/piecewise profile is established.

### Stage 2 — Unique non-quadratic constant-a combinations

Potential additions:
- u,v,t;
- u,v,a;
- u,t,s;
- v,a,t;
- v,t,s;
- a,t,s.

Each needs explicit zero/negative-time/singular handling and independent tests.

### Stage 3 — Singular and algebraic branches

Add:
- u,v,s singularity handling;
- u,a,s quadratic roots;
- v,a,s quadratic roots;
- multiple valid roots;
- exact/interval root representation;
- explicit first/later/all branch semantics.

Do not claim full “any three” support until all ten contracts and edge cases are independently validated.

## 8. D15 decision refinement

D15 options remain:
- A. Fixed forward kernel only;
- B. Full any-three solver;
- C. Staged solver.

Recommendation remains C.

The staging must now distinguish:
- constant-a capability;
- average-a definition-only capability;
- instantaneous-a insufficient-data state;
- piecewise capability;
- time-varying acceleration capability.

The ten-combination table must be treated as a family of typed capability contracts, not one permissive handler that accepts arbitrary dictionaries.

## 9. Required adversarial acceptance matrix

Future tests must include:
- all ten known-variable sets;
- every zero denominator;
- t=0;
- a=0;
- u+v=0;
- zero displacement;
- negative elapsed-time candidate;
- no real quadratic roots;
- repeated quadratic root;
- two positive quadratic roots;
- one positive and one negative root;
- exact perfect-square discriminant;
- irrational discriminant;
- average-a input with displacement requested;
- instantaneous-a input with interval output requested;
- piecewise acceleration misrepresented as one constant;
- mismatched frame/axis;
- speed used in place of velocity;
- distance used in place of displacement;
- source token mapped to wrong field;
- branch selected without learner intent;
- exact oracle disagreement;
- resource budget exceeded during root isolation.

These are test designs, not executed tests.

## 10. Batch exit gate

This research pass:
- revalidates all ten combinations under D15/D24;
- distinguishes constant/average/instantaneous acceleration;
- records singular and degenerate cases;
- identifies exactly two quadratic combinations;
- defines a staged capability rollout;
- prevents a false “any three” product promise.

It does not implement the solver or close D15.

## 11. References

1. MindLoom doc 73 — original equation coverage and D15.
2. MindLoom doc 88 — constant/average/instantaneous acceleration validity.
3. MindLoom docs 81–86 — source binding, types, oracle and frame contracts.
4. OpenStax University Physics Volume 1, §§3.3–3.6:
   - https://openstax.org/books/university-physics-volume-1/pages/3-3-average-and-instantaneous-acceleration
   - https://openstax.org/books/university-physics-volume-1/pages/3-4-motion-with-constant-acceleration
   - https://openstax.org/books/university-physics-volume-1/pages/3-6-finding-velocity-and-displacement-from-acceleration

---

**Final status:** IN_RESEARCH / DRAFT. D15 remains OPEN; staged solver recommendation refined. No code, tests, dependencies, database, merge or deployment changed.
