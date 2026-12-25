# 88 — Constant, Average & Instantaneous Acceleration: Model-Validity Gate

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 85 — constant-acceleration assumptions and equation applicability  
**Document ID:** MINDLOOM-KINEMATICS-MODEL-VALIDITY-088  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — validity gate proposed; D24 OPEN  
**Parent documents:** 00, 40, 46, 73, 76, 77, 83, 85, 86  
**External references:** OpenStax University Physics Volume 1, Chapters 3.3–3.6  
**Change type:** Documentation only. No application code, tests, dependencies, database, merge or deployment changed.

---

## 0. Executive result

The constant-acceleration equations are not valid merely because a question contains a number with units m/s².

Three distinct acceleration meanings must be represented:

1. **Constant acceleration over an interval:** instantaneous acceleration is the same at every time in that interval.
2. **Average acceleration over an interval:** change in velocity divided by elapsed time.
3. **Instantaneous acceleration:** acceleration at one instant, or a time-dependent function a(t).

They share the same dimension but do not carry the same information.

OpenStax defines average acceleration as Δv/Δt and instantaneous acceleration as the derivative of velocity. Its constant-acceleration chapter states that average and instantaneous acceleration are equal only when acceleration is constant. The kinematic equations for displacement and velocity are explicitly conditioned on constant acceleration. When acceleration changes significantly, motion can be analysed in separate constant-acceleration segments; when a(t) is known, integration is required.

**Critical consequence:**
- Given u, average acceleration and elapsed time, final velocity can be computed from the definition of average acceleration.
- The same information does not uniquely determine displacement unless the acceleration-time profile or an additional assumption is known.
- Using s=ut+½at² with an average acceleration value is not generally valid.

**Recommendation:** make acceleration's temporal behavior part of the typed quantity and model-validity contract. Do not run the full constant-acceleration solver unless the problem establishes constant acceleration over the same interval. If only average acceleration is known, expose only the results that are mathematically determined. If the profile is unknown, ask or return a conditional explanation.

New owner decision D24 is proposed.

## 1. Authoritative source evidence

### 1.1 Average versus instantaneous acceleration

OpenStax University Physics Volume 1, §3.3:
https://openstax.org/books/university-physics-volume-1/pages/3-3-average-and-instantaneous-acceleration

Average acceleration:

\[
\bar a=\frac{\Delta v}{\Delta t}
\]

Instantaneous acceleration:

\[
a(t)=\frac{dv(t)}{dt}
\]

The average describes the net velocity change over an interval. It does not state that acceleration was constant at every instant.

### 1.2 Constant-acceleration equations

OpenStax §3.4:
https://openstax.org/books/university-physics-volume-1/pages/3-4-motion-with-constant-acceleration

The text states that when acceleration is constant, average and instantaneous acceleration are equal. The derived equations are therefore explicitly conditioned on constant acceleration.

It also explains that motion with substantial acceleration changes (e.g. accelerating and then braking) can be modelled in separate parts, each with its own constant acceleration.

### 1.3 General time-dependent acceleration

OpenStax §3.6:
https://openstax.org/books/university-physics-volume-1/pages/3-6-finding-velocity-and-displacement-from-acceleration

When a(t) is known, velocity and position are obtained by integration:

\[
v(t)=v_0+\int_{t_0}^{t}a(\tau)\,d\tau
\]

\[
x(t)=x_0+\int_{t_0}^{t}v(\tau)\,d\tau
\]

A single acceleration sample is not a complete a(t) function.

### 1.4 Free-fall assumption

OpenStax §3.5:
https://openstax.org/books/university-physics-volume-1/pages/3-5-free-fall

Near Earth's surface, free-fall motion is treated as constant acceleration when air resistance is negligible. This is a model assumption, not a universal statement that gravity is constant at every altitude or in every environment.

## 2. Acceleration semantic kinds

Add temporal behavior to the acceleration type:

| Kind | Definition | What it determines |
|---|---|---|
| constant_acceleration_component | Same signed acceleration component throughout a declared interval | Full constant-a kinematic equations |
| average_acceleration_component | Δv/Δt over a declared interval | Endpoint velocity relation; not displacement by itself |
| instantaneous_acceleration_component | a at a specific instant | Local rate only; not full interval trajectory |
| piecewise_constant_acceleration | Ordered segments, each with its own constant a | Segment composition if continuity/model contract passes |
| time_dependent_acceleration_function | Explicit a(t) | Integration/numerical ODE capability |
| acceleration_temporal_behavior_unknown | Value exists but interval behavior is unspecified | No full constant-a solve without clarification/assumption |

The semantic kind is separate from the SI dimension L T⁻².

## 3. Which equations remain valid?

| Given model/input | Final velocity | Displacement | Average velocity = (u+v)/2 |
|---|---|---|---|
| Constant acceleration a over interval | Valid: v=u+at | Valid: s=ut+½at² | Valid for constant a |
| Average acceleration ā over interval | Valid: v=u+ā t by definition | Not determined from u, ā, t alone | Not generally valid |
| Instantaneous acceleration at t₀ only | Not determined over full interval | Not determined | Not determined |
| Piecewise constant acceleration | Segment-by-segment | Segment-by-segment | Apply per segment, not across a mixed profile as one constant-a interval |
| Known a(t) | Integrate a(t) | Integrate v(t) | Compute from total displacement/time |

Important nuance:
- v=u+ā t is an endpoint identity when ā is defined as the average acceleration over the same interval.
- s=ut+½ā t² is not a general consequence of average acceleration.
- v²=u²+2as and s=ut+½at² require the constant-acceleration model in this solver contract.

## 4. Counterexample: same average acceleration, different displacement

Initial velocity:

\[
u=0\ \mathrm{m/s}
\]

Elapsed time:

\[
T=5\ \mathrm{s}
\]

Final velocity:

\[
v=10\ \mathrm{m/s}
\]

Average acceleration:

\[
\bar a=(10-0)/5=2\ \mathrm{m/s^2}
\]

### Motion A — constant acceleration

\[
a(t)=2\ \mathrm{m/s^2}
\]

Displacement:

\[
s_A=\frac12(2)(5^2)=25\ \mathrm{m}
\]

### Motion B — variable acceleration

- accelerate uniformly from 0 to 10 m/s during the first 1 second;
- then continue at 10 m/s for the remaining 4 seconds.

First-second displacement:

\[
s_1=\frac12(0+10)(1)=5\ \mathrm{m}
\]

Remaining displacement:

\[
s_2=10\cdot4=40\ \mathrm{m}
\]

Total:

\[
s_B=45\ \mathrm{m}
\]

Both motions have:
- same initial velocity;
- same final velocity;
- same elapsed time;
- same average acceleration.

But displacement differs: 25 m versus 45 m.

Therefore u, ā and T do not determine displacement unless acceleration behavior is specified.

## 5. Source-language model cues

### 5.1 Strong constant-acceleration cues

Bangla:
- সমত্বরণ;
- সুষম ত্বরণ;
- ধ্রুব ত্বরণ;
- সমমন্দন (only when the direction relation is clear);
- সমান হারে বেগ পরিবর্তন.

English:
- constant acceleration;
- uniform acceleration;
- constant rate of change of velocity;
- uniformly accelerated motion;
- constant retardation/deceleration (with direction resolved).

### 5.2 Average-acceleration cues

Bangla:
- গড় ত্বরণ;
- মোট বেগ পরিবর্তন / মোট সময়;
- সময়ের ব্যবধানে বেগের পরিবর্তনের হার.

English:
- average acceleration;
- change in velocity over the interval;
- net velocity change per elapsed time.

### 5.3 Instantaneous/time-varying cues

Bangla:
- ঐ মুহূর্তে ত্বরণ;
- সময়ের সঙ্গে ত্বরণ পরিবর্তিত হয়;
- ত্বরণ a(t);
- পরিবর্তনশীল ত্বরণ.

English:
- instantaneous acceleration;
- acceleration at t=...;
- time-varying acceleration;
- acceleration function a(t);
- non-uniform acceleration.

### 5.4 Ambiguous cues

A bare phrase such as:
- “acceleration is 2 m/s²”;
- “ত্বরণ ২ m/s²”;
- “accelerates at 2 m/s²”;

does not, by itself, explicitly distinguish constant, average or instantaneous acceleration.

A reviewed curriculum/problem-profile may establish that a particular exercise is a constant-acceleration exercise. Otherwise the solver must:
- ask whether the value is constant over the interval; or
- present a clearly conditional result, if the product policy permits it.

Do not use an LLM confidence score as proof of constant acceleration.

## 6. Capability dispatch policy

Candidate model-validity states:

- CONSTANT_A_VALID;
- AVERAGE_A_ONLY;
- INSTANTANEOUS_A_ONLY;
- PIECEWISE_A_REQUIRED;
- TIME_VARYING_A_REQUIRED;
- CONSTANT_A_ASSUMPTION_REQUIRED;
- MODEL_CONTRADICTION;
- UNSUPPORTED_MODEL.

Dispatch:

| State | Behavior |
|---|---|
| CONSTANT_A_VALID | Run constant-a capability |
| AVERAGE_A_ONLY | Compute only quantities determined by average-acceleration definition |
| INSTANTANEOUS_A_ONLY | Explain insufficient interval information; ask for a(t) or interval model |
| PIECEWISE_A_REQUIRED | Route to piecewise capability if approved; otherwise clarify/unsupported |
| TIME_VARYING_A_REQUIRED | Route to a(t) integration capability if approved |
| CONSTANT_A_ASSUMPTION_REQUIRED | Ask or show explicitly conditional result; never label unconditional |
| MODEL_CONTRADICTION | Block verified result |
| UNSUPPORTED_MODEL | Route to general teaching explanation without claiming calculation verification |

## 7. Model-assumption evidence contract

A constant-a calculation must record:
- interval start/end;
- acceleration semantic kind;
- source evidence for constancy;
- whether constancy is explicit, curriculum-profiled or user-confirmed;
- one-dimensional axis/frame;
- no unmodelled impulse/collision;
- piecewise/time-varying acceleration exclusion;
- model version.

Candidate assumption status:
- EXPLICIT_IN_PROMPT;
- ESTABLISHED_BY_REVIEWED_CURRICULUM_PROFILE;
- USER_CONFIRMED;
- CONDITIONAL_ASSUMPTION;
- NOT_ESTABLISHED;
- CONTRADICTED.

Only the first three may produce an unconditional constant-a verified result.

A conditional assumption may produce a conditional lesson calculation only if the server visibly labels the assumption and the release state is not upgraded to unconditional verification.

## 8. Free-fall and gravity profile

For near-Earth free fall:
- use a declared g value and source/version;
- record the positive-axis convention;
- state air resistance is neglected;
- record the near-surface approximation;
- do not silently choose 9.8 versus 9.81;
- do not assume constant g for orbital/high-altitude motion.

If the problem supplies a specific g value, preserve that exact source value and its precision metadata. If the product uses a default, record it as MODEL_ASSUMPTION.

## 9. D15 solver coverage dependency

The ten three-known-variable combinations must each declare their required acceleration model:

- (u,a,t) → v: valid for constant a; endpoint v also follows if a is explicitly the average over the same interval.
- (u,a,t) → s: requires constant a.
- (u,v,t) → average a: valid by definition.
- (u,v,t) → s: requires constant a to use average endpoint velocity.
- (u,v,s) → a: requires constant a.
- (u,a,s) → t: requires constant a.
- (v,a,s) → t: requires constant a.
- (u,s,t) → a: requires constant a.
- (v,s,t) → u: requires constant a for endpoint-average velocity relation.
- (a,s,t) → u: requires constant a.

The exact accepted input combinations and output claims must be tied to the model validity gate, not only to algebraic solvability.

## 10. New owner decision D24 — Constant-acceleration assumption policy

**Question:** when may MindLoom apply constant-acceleration equations if the prompt does not explicitly say “constant” or “uniform”?

Options:
- **A. Explicit-only:** require explicit constant/uniform evidence for every calculation.
- **B. Explicit or reviewed curriculum-profile assumption:** allow a versioned, reviewed educational profile to establish the assumption; otherwise ask or return a conditional result.
- **C. Assume every acceleration value is constant:** rejected.
- **D. Let the LLM infer the most plausible model:** rejected for verified results.

Recommendation: B. It preserves natural educational interaction without silently turning an average/instantaneous acceleration into a constant value. The assumption source must be visible and versioned.

Owner approval required. D24 is OPEN.

## 11. Required adversarial acceptance matrix

Future tests must include:
- constant acceleration explicitly stated;
- average acceleration explicitly stated;
- instantaneous acceleration at one time;
- acceleration value with no temporal behavior;
- same u, average a and T but different displacements;
- same endpoints with different velocity-time profiles;
- variable acceleration function a(t);
- accelerate-then-brake profile;
- piecewise profile with continuity;
- collision/impulse velocity jump;
- air resistance;
- free fall with air resistance neglected;
- free fall with air resistance included;
- near-surface g versus high-altitude varying g;
- constant-a formulas rejected when only average a is known;
- final velocity allowed from average acceleration definition;
- displacement blocked when profile is unknown;
- curriculum profile version stale;
- conditional result visibly labelled and not oracle-upgraded;
- D15 all-ten-combination assumption table.

These are test designs, not executed tests.

## 12. Batch exit gate

This research pass:
- separates constant, average, instantaneous, piecewise and time-varying acceleration;
- proves with a counterexample that average acceleration does not determine displacement;
- maps equation validity to the actual model assumptions;
- defines model-validity states and evidence;
- adds free-fall assumption requirements;
- introduces D24.

It does not implement model detection, approve D24 or close D15.

## 13. References

1. OpenStax University Physics Volume 1, §3.3 Average and Instantaneous Acceleration: https://openstax.org/books/university-physics-volume-1/pages/3-3-average-and-instantaneous-acceleration
2. OpenStax University Physics Volume 1, §3.4 Motion with Constant Acceleration: https://openstax.org/books/university-physics-volume-1/pages/3-4-motion-with-constant-acceleration
3. OpenStax University Physics Volume 1, §3.5 Free Fall: https://openstax.org/books/university-physics-volume-1/pages/3-5-free-fall
4. OpenStax University Physics Volume 1, §3.6 Finding Velocity and Displacement from Acceleration: https://openstax.org/books/university-physics-volume-1/pages/3-6-finding-velocity-and-displacement-from-acceleration
5. OpenStax University Physics Volume 1, Chapter 3 Key Equations: https://openstax.org/books/university-physics-volume-1/pages/3-key-equations
6. MindLoom docs 46, 73, 77, 85 and 86.

---

**Final status:** IN_RESEARCH / DRAFT. D24 proposed and OPEN. No code, tests, dependencies, database, merge or deployment changed.
