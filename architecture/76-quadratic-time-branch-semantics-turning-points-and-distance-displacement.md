# 76 — Quadratic Time-Branch Semantics, Turning Points & Distance/Displacement Separation

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 73 — physical branch selection and learner-intent semantics  
**Document ID:** MINDLOOM-KINEMATICS-BRANCH-SEMANTICS-076  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — D16 proposed; no branch-selection policy approved  
**Parent documents:** 00, 05, 40, 46, 62, 63, 73, 75  
**External reference:** OpenStax University Physics Volume 1, Chapter 3  
**Change type:** Documentation only. No application code, tests, dependencies, database, merge or deployment changed.

---

## 0. Executive result

A quadratic solver must not assume that two mathematical roots mean one is “obviously wrong.” In one-dimensional constant-acceleration motion, an object can pass the same displacement once while moving forward and again after turning around.

OpenStax explicitly notes that quadratic time equations can yield two solutions; a negative-time root may be discarded in one example, but in some problems both solutions are meaningful. It also distinguishes displacement (change in position, with direction) from distance travelled (total path length).

**Critical example:**

[
u=10 mathrm{m/s},quad a=-2 mathrm{m/s^2},quad s=20 mathrm{m}
]

[
20=10t-t^2
]

[
t=5pmsqrt5
]

Both roots are positive:
- (t_1=5-sqrt5approx2.764 mathrm{s});
- (t_2=5+sqrt5approx7.236 mathrm{s}).

The object reaches the same signed displacement of 20 m once before the turning point and again after it reverses direction. Choosing the smaller root by default would be wrong if the question asks when it returns to that position.

The same example shows why distance and displacement cannot be merged:
- first crossing: path distance = 20 m, displacement = +20 m;
- later crossing: path distance = 30 m, displacement = +20 m.

**Recommendation:** if the learner explicitly says “first”, “return”, “after turning back” or supplies a time interval, use that condition. If two admissible roots remain and the prompt does not disambiguate, show both and ask which event is intended. Never silently choose a root or treat path distance as signed displacement.

A new owner decision D16 is proposed for branch-selection UX.

## 1. Authoritative physics definitions

OpenStax University Physics Volume 1, Chapter 3.1 states:
- displacement is the change in position;
- displacement has direction and magnitude;
- distance travelled is the total length of the path;
- average velocity is displacement divided by elapsed time;
- average speed is total distance divided by elapsed time.

OpenStax Chapter 3.4:
- derives the constant-acceleration equations;
- explains that strongly changing acceleration should be modelled in separate parts, each with its own constant acceleration;
- notes that quadratic time equations can yield two roots;
- explicitly says some problems have two meaningful solutions, while others have only one reasonable solution.

References:
- https://openstax.org/books/university-physics-volume-1/pages/3-1-position-displacement-and-average-velocity
- https://openstax.org/books/university-physics-volume-1/pages/3-4-motion-with-constant-acceleration
- https://openstax.org/books/university-physics-volume-1/pages/3-key-equations

## 2. Exact two-root example

Use a signed axis in which the initial motion is positive.

Given:
- initial velocity (u=10 mathrm{m/s});
- constant acceleration (a=-2 mathrm{m/s^2});
- target displacement (s=20 mathrm{m}).

Position relative to the start:

[
s(t)=ut+rac12at^2=10t-t^2
]

Solve (s(t)=20):

[
t^2-10t+20=0
]

[
t=5pmsqrt5
]

The turning time is:

[
t_*=-u/a=5 mathrm{s}
]

At the turning point:

[
s(t_*)=25 mathrm{m},quad v(t_*)=0
]

Therefore:
- smaller root (5-sqrt5) is before the turning point;
- larger root (5+sqrt5) is after the turning point;
- both are physically admissible positive elapsed times under the idealized constant-acceleration model.

### 2.1 Path distance differs from displacement

At the first crossing:
- object has moved forward 20 m;
- path distance = 20 m;
- displacement = +20 m.

At the later crossing:
- object first moves forward 25 m to the turning point;
- then moves backward 5 m;
- path distance = 25+5 = 30 m;
- displacement remains +20 m.

A question that supplies “displacement 20 m” has two positive time solutions. A question that supplies “total distance travelled 20 m” has only the first crossing in this example.

The engine must preserve the semantic field:
- `displacement_m` means signed (Delta x);
- `path_distance_m` means nonnegative accumulated path length.

Do not alias both to `distance_m` internally.

## 3. Turning-point and path-distance model

For constant acceleration:

[
v(t)=u+at
]

[
s(t)=ut+rac12at^2
]

If (a
e0), the stationary/turning time is:

[
t_*=-u/a
]

A direction reversal occurs within an interval ([0,T]) only if:
- (t_*>0);
- (t_*<T);
- the velocity changes sign across the interval.

Boundary cases:
- (t_*=0): starts at zero velocity and accelerates away;
- (t_*=T): reaches zero velocity at the endpoint but does not reverse inside the open interval;
- (t_*
otin[0,T]): no reversal inside the interval;
- (a=0): no acceleration-induced turning point.

For a single constant-acceleration segment:
- if there is no sign reversal, path distance is (|s(T)|);
- if a reversal occurs at (t_*), path distance is (|s(t_*)|+|s(T)-s(t_*)|).

The formula must use exact or certified sign classification. A rounded float velocity near zero must not decide whether a reversal occurred.

This path-distance calculation is a separate derived quantity; it is not the same output as displacement.

## 4. Root branch classification contract

For a quadratic equation with two roots:
1. compute exact discriminant sign;
2. construct both algebraic root expressions;
3. classify each root's exact sign;
4. preserve root multiplicity;
5. apply the approved elapsed-time domain;
6. compare roots exactly or with certified intervals;
7. bind each root to its physical branch.

Candidate branch labels:

| Label | Meaning |
|---|---|
| FIRST_CROSSING | Earliest admissible time at the target displacement |
| LATER_CROSSING | Later admissible time at the same displacement |
| BEFORE_TURNING_POINT | Root strictly before (t_*) |
| AT_TURNING_POINT | Repeated/tangent root at (t_*) |
| AFTER_TURNING_POINT | Root strictly after (t_*) |
| ZERO_TIME_INITIAL_STATE | (t=0) root at the initial position |
| UNIQUE_ADMISSIBLE_ROOT | Exactly one root satisfies the constraints |
| MULTIPLE_ADMISSIBLE_ROOTS | More than one root remains valid |
| NO_ADMISSIBLE_ROOT | No root satisfies the time/model constraints |

The labels describe mathematics; they do not determine learner intent.

## 5. Learner-intent resolution

Natural-language cues may constrain the branch only when explicit and unambiguous.

Examples:
- “first reaches 20 m” → FIRST_CROSSING;
- “returns to 20 m after turning back” → LATER_CROSSING / AFTER_TURNING_POINT;
- “before it stops momentarily” → BEFORE_TURNING_POINT;
- “after the object reverses direction” → AFTER_TURNING_POINT;
- “between 6 s and 8 s” → filter by the explicit interval;
- “when is it at 20 m?” with two valid roots → MULTIPLE_ADMISSIBLE_ROOTS; ask the learner which event they mean.

Do not infer:
- first crossing from the order of formula roots;
- return time from the word “distance”;
- branch choice from a model-generated narrative not present in the learner's prompt;
- positive time merely because the formula solver prefers it.

If the prompt is ambiguous, the system may show both candidate times and a short explanation of why there are two. It must not force the learner to understand branch terminology before asking a plain-language clarification.

## 6. Distance versus displacement input classification

The question parser must distinguish:
- position (x);
- displacement (Delta x);
- distance travelled (D);
- distance to a target/object;
- stopping distance;
- path length.

These are not interchangeable.

Candidate rules:
- “displacement”, “change in position”, signed direction → (Delta x);
- “total distance travelled”, “path length”, “how far along the path” → (D);
- “distance from the starting point” may mean (|Delta x|), but can be ambiguous after reversal;
- “distance to the bus/cow/wall” may be separation between two objects, not the moving object's displacement;
- “stopping distance” is usually path distance to rest, and equals (|Delta x|) only if no reversal occurs before stopping.

If the prompt supplies an unsigned distance and the model could reverse direction, clarify whether the quantity is displacement magnitude or total path distance.

## 7. Piecewise motion boundary

A car accelerating and then braking cannot be represented by one constant acceleration over the full interval.

OpenStax Chapter 3.4 explicitly says motion with strongly changing acceleration can be treated in separate parts, each with its own constant acceleration.

A future piecewise engine must:
- represent ordered time segments;
- preserve continuity of position and velocity at segment boundaries;
- assign a separate acceleration to each segment;
- compute path distance segment-by-segment;
- detect turns at segment boundaries and inside segments;
- not average segment accelerations into one fake constant value.

The current first-slice constant-a handler must reject or route piecewise questions rather than silently collapse them.

## 8. Proposed owner decision D16 — Multiple-root and branch-selection policy

**Question:** when multiple physically admissible roots exist, how should MindLoom resolve them?

Options:

- **A. Always choose earliest nonnegative root.** Simple, but wrong for return-time questions.
- **B. Always display all roots without interpreting prompt intent.** Safe but can be unnecessarily confusing when the prompt clearly says “first” or “return”.
- **C. Use explicit learner constraints; if multiple roots remain, show both and ask.** Preserves intent and prevents silent assumptions.
- **D. Let the LLM choose the most plausible root.** Rejected; model prose must not determine a verified numerical branch.

Recommendation: C.

Engineering invariants:
- never silently discard an admissible root;
- never upgrade a root to verified without exact/certified evidence;
- never treat distance and displacement as the same input field;
- never infer branch intent from unstated assumptions;
- root IDs and branch labels must be stable within a solver result.

Owner approval required. D16 is OPEN.

## 9. Consequences for D01 and D15

D01 magnitude bounds must distinguish:
- signed displacement range;
- nonnegative path-distance range;
- root time range;
- turning-time range;
- derived maximum displacement;
- path-distance accumulation across segments.

D15 solver scope determines whether quadratic roots exist in the first slice. D16 determines how multiple roots are exposed and selected. Therefore:
- D01 cannot close before D15 fixes which root-producing branches are in scope;
- D15 cannot safely enable quadratic branches without a D16 policy;
- any path-distance capability needs separate evidence and resource budgets from signed displacement.

## 10. Required adversarial acceptance matrix

Future tests must include:
- two positive roots;
- one positive and one negative root;
- two negative roots;
- repeated root at the turning point;
- zero-time root plus a later return root;
- exact root interval ordering;
- first-crossing wording;
- return-after-turn wording;
- before/after turning point wording;
- ambiguous “when is it at x?” wording;
- displacement input versus path-distance input;
- distance and displacement equal when no reversal occurs;
- distance and displacement different after reversal;
- turning point exactly at interval start/end;
- piecewise acceleration with velocity/position continuity;
- model-generated text attempts to choose an unrequested root;
- display intervals that overlap and cannot yet order roots;
- resource budget reached during root refinement.

These are test designs, not executed tests.

## 11. Batch exit gate

This research pass:
- demonstrates a physically valid two-positive-root example;
- derives turning time and path-distance differences;
- formalizes root branch labels;
- distinguishes signed displacement from total path distance;
- identifies piecewise acceleration as a separate model;
- proposes D16.

It does **not** approve D16, implement branch selection or close D01/D15.

## 12. References

1. OpenStax, University Physics Volume 1, 3.1 Position, Displacement, and Average Velocity: https://openstax.org/books/university-physics-volume-1/pages/3-1-position-displacement-and-average-velocity
2. OpenStax, University Physics Volume 1, 3.4 Motion with Constant Acceleration: https://openstax.org/books/university-physics-volume-1/pages/3-4-motion-with-constant-acceleration
3. OpenStax, Chapter 3 Key Equations: https://openstax.org/books/university-physics-volume-1/pages/3-key-equations
4. MindLoom docs 46, 73 and 75.

---

**Final status:** IN_RESEARCH / DRAFT. D16 proposed and OPEN. No implementation, tests, dependencies, database, merge or deployment changed.
