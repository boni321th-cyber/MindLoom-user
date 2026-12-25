# 73 — Kinematics Equation-Coverage Audit & D01 Input-Envelope Dependency

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 70 — first-slice equation coverage and numeric-envelope dependency  
**Document ID:** MINDLOOM-KINEMATICS-EQUATION-COVERAGE-073  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — source/schema mismatch confirmed; D15 owner decision proposed  
**Parent documents:** 00, 19, 20, 40, 46, 55, 62, 68, 69, 71, 72  
**Repository:** boni321th-cyber/MindLoom-user  
**Branch:** docs/mindloom-architecture-plan  
**Source inspected:** main/src/engines/physics_engine.py, blob SHA 532ac1668edc4c65babfef0f270a6125536a85d2  
**External source:** NCTB Boi 2027-labelled secondary transcription (edition unresolved); official NCTB 2026 Physics PDF metadata reconciled in doc 91  
**Change type:** Documentation only. No application code, tests, dependencies, database, merge or deployment changed.

---

## 0. Executive result

The numerical range work has exposed a more basic dependency: **the first-slice equation input/output contract is not yet agreed.**

The current Physics handler accepts exactly:
- `initial_velocity_m_s` (u);
- `acceleration_m_s2` (a);
- `time_s` (t).

It computes:
- final velocity v;
- displacement s;
- average velocity when t>0.

It does not accept v or s as input. It does not solve for missing t, a or u. It therefore supports one of the ten possible three-known-variable combinations from the five standard constant-acceleration quantities `u, v, a, t, s`.

A current NCTB Boi 2027 page transcription says the equation solver can be given “any three quantities” and the remaining quantities are worked out. It also says when time is not known, use (v^2=u^2+2as). This is a secondary page that identifies its source as NCTB, not a directly verified official NCTB PDF. It is nevertheless important evidence of learner-facing curriculum expectation.

**Critical correction to D01:** the NCTB example (u=1.5 mathrm{km/s}), (v=0), (s=10 mathrm{cm}) produces (a=-11{,}250{,}000 mathrm{m/s^2}), but those are not the current handler's three accepted input fields. It is a valid 1D constant-deceleration exercise in the wider equation family, but the current handler cannot accept that exact input triple. Therefore it is evidence against a simplistic “school acceleration must be small” assumption, not proof that the current `(u,a,t)` API must accept that acceleration as a direct input.

**Recommendation:** record a new owner decision D15 for first-slice equation coverage. Keep the current forward kernel scope explicit until the owner chooses whether the first slice remains `(u,a,t)ightarrow(v,s)` or expands toward a curriculum equation solver. Do not finalize D01 physical bounds until D15 is resolved.

### Edition-provenance correction (Batch 88 / doc 91)

The secondary page cited below carries a 2027 label, but this audit did not verify it against an official 2027 NCTB PDF. The available official NCTB source metadata inspected in doc 91 identifies the 2026 Class 9–10 Physics PDF. The secondary 2027 catalogue states that its 2027 page still uses 2026 files pending a new official list. Therefore the “any three quantities” statement and high-deceleration example below remain SECONDARY_TRANSCRIPTION evidence only, not verified 2027 NCTB curriculum requirements. See doc 91 for file SHA, OCR status and source limitations.

## 1. Source evidence

### R1 — Current MindLoom PhysicsEngine source

- File: `src/engines/physics_engine.py`
- Branch: `main`
- Blob SHA: `532ac1668edc4c65babfef0f270a6125536a85d2`

The current `_kinematics` handler:
1. reads `initial_velocity_m_s`, `acceleration_m_s2`, `time_s`;
2. rejects boolean values;
3. converts these values to float;
4. rejects non-finite values and negative time;
5. computes (v=u+at);
6. computes (s=ut+rac12at^2);
7. computes average velocity (s/t) for t>0;
8. returns the three inputs and derived outputs.

It does not read:
- `final_velocity_m_s`;
- `displacement_m`.

It does not solve an input-dependent equation branch. This source finding is limited to the handler; other API/planner layers may have their own route contracts, which must be reconciled before implementation.

### R2 — NCTB Boi Class 9–10 Physics (2027-labelled secondary page; edition unresolved)

Page: https://nctbboi.talukdaracademy.com.bd/book/class-9/physics/en/section-2/motion/lesson/equations-of-motion

Retrieved lines:
- 11: defines u, a, t, v and s for straight-line motion;
- 22: states the equation solver accepts any three quantities;
- 28: says convert units first and, when t is unknown, use (v^2=u^2+2as).

The page identifies its source as National Curriculum and Textbook Board (NCTB), Physics (English Version), Class Nine-Ten (2027). It is a secondary transcription and is not an official PDF page-image verification.

### R3 — NCTB Boi sample questions

Page: https://nctbboi.talukdaracademy.com.bd/book/class-9/physics/en/section-2/motion/lesson/mcq

Retrieved lines:
- 17–35: speed readings at five-minute intervals, acceleration from differences, zero acceleration during uniform velocity, and a piecewise acceleration/deceleration example;
- 36–52: bus problem with acceleration 0.05 m/s², 4000 m before braking, 400 s acceleration phase, 20 m/s at braking, 28 s stopping time and 280 m braking distance.

The bus question is piecewise motion. It cannot be represented by one acceleration value over the entire journey.

### R4 — NCTB source-tagged high-acceleration example

Doc 62 records:
- initial speed: 1.5 km/s = 1500 m/s;
- final speed: 0;
- stopping distance: 10 cm = 0.1 m;
- use (v^2=u^2+2as);
- derived acceleration: (-11{,}250{,}000 mathrm{m/s^2}).

This example uses (u,v,s) as the known triple. It does not provide t as an input. Its NCTB attribution remains unverified against the official page image; see doc 91.

## 2. The ten three-known-variable combinations

The five standard quantities are (u,v,a,t,s). There are (inom{5}{3}=10) possible sets of three known quantities.

| Known inputs | Candidate solution | Main branch/degeneracy |
|---|---|---|
| u, a, t | v=u+at; s=ut+½at² | Current handler's only direct input triple |
| u, v, t | a=(v−u)/t; s=½(u+v)t | t=0 makes acceleration undefined |
| u, v, a | t=(v−u)/a; s=½(u+v)t | a=0 and u=v makes t undetermined |
| u, a, s | Solve ½at²+ut−s=0; then v=u+at | Quadratic; zero, one or two nonnegative roots |
| u, v, s | t=2s/(u+v), then a=(v−u)/t | u+v=0 is singular/underdetermined |
| u, t, s | a=2(s−ut)/t²; v=u+at | t=0 is singular |
| v, a, t | u=v−at; s=½(u+v)t | Direct for t≥0 |
| v, a, s | Solve ½at²−vt+s=0; then u=v−at | Quadratic; zero, one or two nonnegative roots |
| v, t, s | u=2s/t−v; a=2(v−s/t)/t | t=0 is singular |
| a, t, s | u=(s−½at²)/t; v=u+at | t=0 is singular |

This table assumes constant acceleration in one dimension and a consistent signed-axis convention. It does not cover piecewise acceleration, variable acceleration, vector projectile motion or circular motion.

## 3. Quadratic branches are not ordinary rational arithmetic

For ((u,a,s)) known:

[
rac12at^2+ut-s=0
]

The discriminant is:

[
Delta=u^2+2as
]

For (a
e0):

[
t=rac{-upmsqrt{Delta}}{a}
]

For ((v,a,s)) known:

[
rac12at^2-vt+s=0
]

with discriminant:

[
Delta=v^2-2as
]

For (a
e0):

[
t=rac{vpmsqrt{Delta}}{a}
]

Consequences:
- (Delta<0): no real solution;
- (Delta=0): one repeated real root;
- (Delta>0): two algebraic roots before applying (tge0) and physical/model constraints;
- a positive discriminant may yield zero, one or two nonnegative admissible times;
- the two roots can represent different physical branches, so the system must not silently choose one.

If the discriminant is a rational perfect square, roots may remain rational. Otherwise the result is algebraic and cannot be represented exactly by Fraction alone.

Therefore a complete any-three solver requires:
- exact discriminant sign;
- exact perfect-square detection for rational inputs;
- algebraic root representation or certified rational interval enclosure;
- root ordering and nonnegative-time filtering;
- explicit ambiguity/branch selection;
- independently verified rounding and root residual bounds.

The Fraction-only reference strategy in docs 56, 58 and 71 is sufficient for the fixed forward kernel but not by itself for all ten combinations.

## 4. Degenerate and inconsistent cases

A solver must distinguish:
- unique solution;
- multiple valid solutions;
- no real solution;
- real solutions but no nonnegative time;
- underdetermined/infinite family;
- inconsistent inputs;
- zero-duration boundary;
- unsupported model.

Examples:

### 4.1 u, a, v with a=0

- If u=v, the acceleration is zero but elapsed time is not determined.
- If u≠v, the supplied values are inconsistent with a=0.

### 4.2 u, v, s with u+v=0

For positive duration, average velocity ((u+v)/2=0), so displacement must be zero.
- If s≠0, no solution.
- If s=0, time and acceleration are not uniquely determined from this triple alone.

### 4.3 u, a, s with a=0

The equation reduces to s=ut.
- If u≠0, t=s/u, subject to t≥0.
- If u=0 and s=0, t is not uniquely determined.
- If u=0 and s≠0, no solution.

### 4.4 t=0

At zero elapsed time:
- v=u;
- s=0;
- average velocity is undefined;
- a cannot be inferred from u and v alone;
- do not divide by t or report a fabricated value.

## 5. D01 numerical-envelope dependency

D01 currently lists maximum absolute initial velocity, acceleration and elapsed time. That list is incomplete if D15 expands the input schema.

The field envelope must include:
- initial velocity u;
- final velocity v;
- acceleration a;
- elapsed time t;
- displacement s;
- derived roots and discriminants if quadratic combinations are enabled.

The envelope must distinguish:
1. direct learner-supplied values;
2. exact canonical SI values after unit conversion;
3. derived values;
4. intermediate arithmetic values;
5. algebraic roots and certified intervals;
6. learner display values.

A maximum for the input field does not automatically bound a derived value or intermediate. The operation-DAG bounds in doc 71 must be extended for every newly supported equation branch.

### 5.1 Correct interpretation of the high-acceleration example

The NCTB 1.5 km/s / 10 cm example proves:
- the wider school-level 1D kinematics curriculum includes idealized high deceleration;
- a generic “school-level acceleration must be small” rule is unsound;
- a domain profile must preserve the constant-deceleration idealization and its assumptions.

It does **not** prove:
- that the current handler accepts displacement/final velocity as inputs;
- that the current ((u,a,t)) route already supports this exercise;
- that the value should be accepted by a future impact/material-dynamics model;
- that all high accelerations are physically valid.

### 5.2 Correct interpretation of the bus example

The NCTB bus example has two distinct acceleration segments:
- accelerate from rest at 0.05 m/s² over 4000 m;
- brake from 20 m/s at approximately -0.7142857 m/s² over 28 s.

It is not one constant-acceleration interval. The correct architecture needs a piecewise segment composer or two separately verified intervals with continuity checks. It must not average the accelerations into one fake constant value.

## 6. New owner decision D15 — First-slice equation coverage

**Question:** what input combinations must the first linear-kinematics slice support?

Options:

- **A. Fixed forward kernel:** only ((u,a,t)ightarrow(v,s)), matching current handler source. Clearly disclose that other known-variable combinations are not yet supported.
- **B. Full any-three equation solver:** support all ten combinations of ((u,v,a,t,s)), including algebraic roots, multiple branches, singular cases and exact/interval verification.
- **C. Staged solver:** first stabilize the current forward kernel; then add non-quadratic unique-solution combinations; finally add quadratic/algebraic branches after root-oracle and ambiguity policy are independently validated.

Recommendation: C. It preserves a narrow verifiable first release without making a false “any three” promise. The product must clearly show which known-variable combinations are supported in each release.

Owner approval required. No choice is recorded.

## 7. Implications for architecture and tests

If option A:
- D01 physical bounds apply only to u, a and t as direct inputs;
- v and s are derived outputs with separate derived-range/error checks;
- NCTB exercises with other input triples remain unsupported/routed to clarification;
- the high-acceleration example remains curriculum evidence, not direct handler coverage.

If option B or C:
- define canonical schema for all five quantities;
- add a deterministic equation planner;
- implement branch and singularity classification;
- add exact algebraic-root or certified-interval evidence;
- expand resource budgets for discriminant/root arithmetic;
- create independent oracle cases for all ten input combinations;
- add source-tagged NCTB/BOU fixtures with page-image and teacher review;
- preserve the same server-owned release envelope for every branch.

Do not add ten topic-specific engines. These are equation-solving modes inside the broad Physics Subject Engine.

## 8. Required acceptance matrix

Future tests must include:
- all ten known-variable triples;
- each triple with ordinary nonzero values;
- zero acceleration;
- zero time;
- zero initial/final velocity;
- negative signed velocity/acceleration;
- inconsistent triples;
- underdetermined triples;
- discriminant negative/zero/positive;
- one and two positive quadratic roots;
- two real roots with only one nonnegative;
- exact rational square discriminant;
- irrational square-root discriminant;
- near-zero discriminant with interval sign uncertainty;
- NCTB high-acceleration ((u,v,s)) example;
- NCTB piecewise bus example;
- unsupported input triple must not silently fall back to the LLM;
- schema, oracle and release status bound to the exact solver branch/version.

These are test designs, not executed tests.

## 9. Corrections to prior D01 evidence language

1. Doc 69 correctly identifies the high-acceleration textbook example but should be read as evidence about the wider curriculum domain, not the current handler's direct input schema.
2. Physical input bounds cannot be finalized before D15.
3. If only the current ((u,a,t)) kernel is in scope, the input bounds apply to those three fields; derived v/s need separate output bounds.
4. If any-three solver coverage is selected, D01 must include all five physical quantities and quadratic branch outputs.
5. Fraction-only exact arithmetic does not cover irrational roots; do not claim a complete exact oracle for option B without algebraic-root support.
6. Piecewise bus motion requires a segment model, not a single constant acceleration.

## 10. Batch exit gate

This research pass:
- reconciles current source input fields with curriculum equation-solver expectations;
- enumerates all ten three-known-variable combinations;
- derives singular and quadratic branches;
- identifies the Fraction-only oracle limitation;
- corrects how the high-acceleration source example is used in D01;
- introduces D15 as a prerequisite owner decision.

It does **not** approve D15, expand the current handler, implement an equation solver or finalize D01 numeric bounds.

## 11. References

1. MindLoom `src/engines/physics_engine.py`, main blob SHA `532ac1668edc4c65babfef0f270a6125536a85d2`.
2. NCTB Boi, equations of motion: https://nctbboi.talukdaracademy.com.bd/book/class-9/physics/en/section-2/motion/lesson/equations-of-motion
3. NCTB Boi, sample questions: https://nctbboi.talukdaracademy.com.bd/book/class-9/physics/en/section-2/motion/lesson/mcq
4. MindLoom doc 62, Bangladesh source-tagged kinematics example corpus.
5. MindLoom docs 69–72, numerical admission, exact parse, arithmetic DAG and unit-factor budgets.

---

**Final status:** IN_RESEARCH / DRAFT. D15 is proposed and OPEN. D01 remains OPEN. No code, tests, dependencies, database, merge or deployment changed.

## Addendum — Batch 71 source-provenance correction

The “Give any three quantities and the rest will be worked out” text cited in R2 appears inside NCTB Boi's website-added interactive checkpoint/Equation solver widget. It is **not established as printed NCTB textbook text or an official curriculum requirement**. The equation-coverage audit remains mathematically valid, but the any-three requirement is a MindLoom product decision, not an NCTB mandate.

The NCTB Boi sample-question page also states that the displayed answers are the site's own because the book does not print answers. Therefore:
- question stems remain candidate transcriptions pending official PDF page-image verification;
- displayed calculations are third-party solutions;
- neither is a GOLD fixture without page-image review, independent recalculation and teacher review.

The 2026 NCTB metadata audit in doc 74 identifies a third-party dataset pointing to the official 2026 PDF, but its Chapter 2 review status is `verified=false`; it is a page locator, not verified body text.

D15 is reframed as a MindLoom product/architecture decision: what solver coverage should MindLoom provide? The staged-solver recommendation is based on engineering verifiability and honest capability disclosure, not a curriculum compliance requirement.

See doc 74 for the source hierarchy, edition uncertainty and gold-corpus promotion gates.
