# 77 — Piecewise Constant-Acceleration Segments, Continuity & Event Composition

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 74 — piecewise motion model and bounded segment composition  
**Document ID:** MINDLOOM-PIECEWISE-KINEMATICS-077  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — segment contract proposed; D17 OPEN  
**Parent documents:** 00, 40, 46, 62, 73, 75, 76  
**External references:** OpenStax University Physics Volume 1, Chapter 3.4; NCTB Boi sample-question transcription  
**Change type:** Documentation only. No application code, tests, dependencies, database, merge or deployment changed.

---

## 0. Executive result

The NCTB bus sample-question transcription in doc 73 contains two distinct motion phases:
1. accelerate from rest at (0.05 mathrm{m/s^2}) over 4000 m;
2. brake from 20 m/s to rest over 28 s.

This is not one constant-acceleration interval. OpenStax explicitly states that when acceleration changes substantially, motion can be analysed in separate parts, each with its own constant acceleration.

A correct piecewise constant-acceleration model should therefore be a **segment composer**, not an expanded single-(a) handler.

For each segment:
- acceleration is constant within that segment;
- duration is positive and bounded;
- position and velocity are inherited from the previous segment;
- position and velocity remain continuous at boundaries;
- acceleration may jump at a boundary;
- each segment's displacement and path distance are computed separately;
- global displacement and path distance are different aggregates.

**Recommendation:** keep piecewise motion out of the current narrow forward kernel. Define a separate capability contract within the Physics Subject Engine. Do not add a topic-specific engine. The segment composer can use exact rational arithmetic and the certified root/path-distance methods already researched.

New owner decision D17 is proposed: whether piecewise constant-acceleration support belongs in the first release or a later staged capability.

## 1. Source evidence and provenance

### 1.1 OpenStax physics model

OpenStax University Physics Volume 1, §3.4:
- assumes constant acceleration for each analysed interval;
- explains that motion with strongly changing acceleration can be treated in separate parts, each with its own constant acceleration;
- defines displacement from position change;
- derives the constant-acceleration equations for each interval.

Reference: https://openstax.org/books/university-physics-volume-1/pages/3-4-motion-with-constant-acceleration

### 1.2 Bangladesh sample-question candidate

NCTB Boi sample-question page:
https://nctbboi.talukdaracademy.com.bd/book/class-9/physics/en/section-2/motion/lesson/mcq

The bus question describes:
- acceleration (0.05 mathrm{m/s^2}) from rest;
- braking begins 300 m before the bus stand;
- total starting-point-to-bus-stand distance 4.3 km;
- braking time 28 s.

The page itself states that the displayed answers are the website's own, not printed answers from the textbook. Therefore:
- the question stem is a candidate transcription;
- the worked calculation is third-party solution evidence;
- official NCTB page-image verification is still required before GOLD promotion.

## 2. Exact worked segment decomposition

Source values:
- initial velocity (u_0=0);
- first-segment acceleration (a_1=0.05=1/20 mathrm{m/s^2});
- distance before braking (s_1=4.3 mathrm{km}-300 mathrm{m}=4000 mathrm{m});
- braking duration (T_2=28 mathrm{s}).

### 2.1 Segment 1 — acceleration

Solve:

[
4000=0cdot T_1+rac12rac1{20}T_1^2
]

[
T_1^2=160000
]

[
T_1=400 mathrm{s}
]

End velocity:

[
v_1=0+rac1{20}cdot400=20 mathrm{m/s}
]

Segment 1 exact state:
- start time: 0 s;
- end time: 400 s;
- start velocity: 0 m/s;
- end velocity: 20 m/s;
- displacement: 4000 m.

### 2.2 Segment 2 — braking

Given:
- start velocity: 20 m/s;
- end velocity: 0 m/s;
- duration: 28 s.

Acceleration:

[
a_2=rac{0-20}{28}=-rac57 mathrm{m/s^2}
]

Displacement:

[
s_2=20cdot28+rac12left(-rac57ight)28^2
]

[
s_2=560-280=280 mathrm{m}
]

Segment 2 exact state:
- start time: 400 s;
- end time: 428 s;
- start velocity: 20 m/s;
- end velocity: 0 m/s;
- displacement: 280 m.

### 2.3 Global result

[
s_{total}=4000+280=4280 mathrm{m}
]

The bus stand is at 4300 m, so the bus stops 20 m short.

Total elapsed time:

[
T_{total}=400+28=428 mathrm{s}
]

This is an exact rational calculation. The decimal (-0.7142857ldots) should not replace the exact braking acceleration (-5/7) in internal evidence.

## 3. Canonical segment state model

Candidate request shape:

- initial position (x_0);
- initial velocity (v_0);
- ordered segments:
  - stable segment ID;
  - duration (Delta t_i);
  - constant acceleration (a_i);
  - approved unit/quantity evidence.

The engine derives segment start states recursively. Do not trust independent model-supplied start positions/velocities for every segment unless continuity is independently validated.

For segment i:

[
v_{i,end}=v_{i,start}+a_iDelta t_i
]

[
Delta x_i=v_{i,start}Delta t_i+rac12a_iDelta t_i^2
]

[
x_{i,end}=x_{i,start}+Delta x_i
]

Next segment initial state:

[
v_{i+1,start}=v_{i,end}
]

[
x_{i+1,start}=x_{i,end}
]

[
t_{i+1,start}=t_{i,start}+Delta t_i
]

The engine, not the LLM, constructs the canonical timeline and cumulative state.

## 4. Boundary continuity and discontinuity rules

### 4.1 Required continuity

At every ordinary segment boundary:
- position is continuous;
- velocity is continuous;
- elapsed time is continuous;
- acceleration may change discontinuously.

This represents a finite acceleration step, not an instantaneous velocity jump.

### 4.2 Reject or route unsupported discontinuities

If a request supplies:
- a jump in position;
- a jump in velocity;
- an instantaneous collision/reset;
- a discontinuity in velocity with no impulse/event model;

the piecewise constant-acceleration composer must not silently accept it. It should return UNSUPPORTED_EVENT_MODEL or route to a separate impulse/collision capability.

### 4.3 Segment coverage

The canonical timeline must have:
- ordered segments;
- positive durations;
- no overlap;
- no unmodelled gaps;
- exact cumulative boundary times.

A gap must not be filled with zero acceleration unless the learner/source explicitly states constant velocity during the gap. A zero-duration segment must be rejected or represented as a separate instantaneous event type; do not silently discard it.

## 5. Displacement, path distance and average quantities

Global displacement:

[
Delta x_{total}=sum_iDelta x_i
]

Global path distance:

[
D_{total}=sum_i D_i
]

For each segment:
- if velocity does not reverse within the segment, (D_i=|Delta x_i|);
- if velocity reverses at an interior turning time (	au_*=-v_{i,start}/a_i), split the segment at the turning point and sum the two absolute displacements.

Global average velocity for (T_{total}>0):

[
ar v=rac{Delta x_{total}}{T_{total}}
]

Global average speed:

[
ar s=rac{D_{total}}{T_{total}}
]

Do not average the segment average velocities without duration weighting. Do not substitute path distance for displacement.

At zero total duration, average velocity and average speed are undefined under the current proposed output contract.

## 6. Target-position event solving across segments

If the learner asks when the object reaches a target position:
1. convert the target to a signed displacement relative to the canonical initial position;
2. solve the local position equation in every segment;
3. translate local roots (	au) to global times (t_i+	au);
4. retain only roots inside the segment's time interval;
5. classify roots relative to the segment's turning point;
6. merge duplicate events at shared segment boundaries;
7. preserve distinct crossings at different times;
8. apply the D16 branch-selection policy.

A boundary event may be discovered by both adjacent segments. The canonical event registry must deduplicate the same exact global time/position while preserving which segment endpoints meet there.

Use a deterministic boundary ownership rule, for example:
- half-open intervals ([t_i,t_{i+1})) for all but the final segment;
- final segment includes its end point.

The rule must not remove the physical event; it only prevents duplicate ownership.

## 7. Resource and complexity model

For n segments:
- state propagation is O(n) arithmetic nodes;
- total displacement/path distance aggregation is O(n);
- turning-point checks are O(n);
- target-position root candidates are at most two per constant-acceleration segment, plus boundary deduplication;
- certified interval refinement cost depends on root count and requested precision.

The request budget must include:
- maximum segment count;
- maximum total duration token count/size;
- per-segment acceleration/units;
- total numerator/denominator bit lengths;
- cumulative position/velocity bit growth;
- root candidate count;
- total root-isolation iterations;
- output segment/event bytes;
- concurrent segment jobs.

Do not invent a maximum segment count. Derive it from target Python 3.12 CPU/RSS measurements and the required lesson output size.

A request with too many segments should receive a clear bounded error, not partial computation with omitted segments.

## 8. Independent verification plan

For each segment:
- exact start state matches prior segment end state;
- exact end velocity satisfies (v_i=v_{i,0}+a_iDelta t_i);
- exact displacement satisfies (Delta x_i=v_{i,0}Delta t_i+rac12a_iDelta t_i^2);
- exact boundary continuity holds;
- path distance is at least absolute displacement;
- path distance equals absolute displacement when no reversal occurs;
- path distance is strictly greater when an interior reversal causes retracing.

For the complete sequence:
- global displacement equals sum of segment displacements;
- global path distance equals sum of segment path distances;
- final position equals initial position plus global displacement;
- final velocity equals last segment end velocity;
- total elapsed time equals sum of segment durations;
- average velocity and average speed use their correct denominators.

For the bus example:
- segment 1 end velocity = 20 m/s;
- segment 1 displacement = 4000 m;
- segment 2 acceleration = -5/7 m/s²;
- segment 2 displacement = 280 m;
- final velocity = 0;
- total path distance = 4280 m;
- stopping point is 20 m short of the 4300 m bus stand.

These are test designs, not executed tests.

## 9. New owner decision D17 — Piecewise constant-acceleration support

**Question:** should the first release include multiple constant-acceleration segments?

Options:
- **A. No piecewise support in first slice:** current single-interval capability only; clearly clarify or route piecewise questions.
- **B. Add bounded piecewise constant-acceleration composer:** support ordered segments with continuity, path-distance and event handling.
- **C. Add arbitrary time-varying acceleration:** requires a separate ODE/numerical integration capability and is not a small extension of B.

Recommendation: A for the narrow first release, B as a separate staged Physics capability after segment/event contracts and budgets are verified, C as a separate future scientific runtime.

Owner approval required. D17 is OPEN.

## 10. Required adversarial acceptance matrix

Future tests must include:
- one segment and two segments;
- three or more segments with alternating acceleration;
- continuity at every boundary;
- deliberate position/velocity mismatch at a boundary;
- gap and overlap;
- zero/negative duration;
- acceleration jump with continuous velocity;
- velocity jump without impulse model;
- turning point inside a segment;
- turning point exactly at a boundary;
- target crossing duplicated at a boundary;
- multiple target crossings across segments;
- path distance versus displacement after reversal;
- total distance and average speed;
- zero total duration;
- NCTB bus candidate example;
- exact rational and unit-conversion variants;
- segment count/resource budget boundaries;
- partial-output prevention when a later segment fails.

These are test designs, not executed tests.

## 11. Batch exit gate

This research pass:
- decomposes a Bangladesh textbook-transcribed bus problem into exact motion segments;
- formalizes the piecewise state transition;
- defines continuity and discontinuity rules;
- distinguishes global displacement, path distance, average velocity and average speed;
- defines target-event solving across segments;
- establishes O(n) segment-level operation structure and resource dimensions;
- proposes D17.

It does **not** implement a segment composer, verify official NCTB page images, approve D17 or establish resource limits.

## 12. References

1. OpenStax, University Physics Volume 1, §3.4: https://openstax.org/books/university-physics-volume-1/pages/3-4-motion-with-constant-acceleration
2. OpenStax, University Physics Volume 1, §3.1: https://openstax.org/books/university-physics-volume-1/pages/3-1-position-displacement-and-average-velocity
3. NCTB Boi sample-question transcription (third-party answers): https://nctbboi.talukdaracademy.com.bd/book/class-9/physics/en/section-2/motion/lesson/mcq
4. MindLoom docs 46, 62, 73, 75 and 76.

---

**Final status:** IN_RESEARCH / DRAFT. D17 proposed and OPEN. No code, tests, dependencies, database, merge or deployment changed.
