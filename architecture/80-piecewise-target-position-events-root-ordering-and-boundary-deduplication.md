# 80 — Piecewise Target-Position Events, Root Ordering & Boundary Deduplication

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 77 — target-position event solving across piecewise segments  
**Document ID:** MINDLOOM-PIECEWISE-TARGET-EVENTS-080  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — event contract proposed; implementation and precision budgets pending  
**Parent documents:** 00, 40, 46, 71, 73, 75, 76, 77, 78, 79  
**Runtime target:** Python 3.12  
**Change type:** Documentation only. No application code, tests, dependencies, database, merge or deployment changed.

---

## 0. Executive result

A piecewise trajectory can reach the same target position multiple times:
- twice inside one constant-acceleration segment;
- once in several different segments;
- exactly at a shared segment boundary;
- or continuously throughout a stationary segment at the target.

A correct event solver must not simply collect floating-point roots and sort rounded times. It needs:
- exact or certified root construction;
- exact filtering against segment time bounds;
- stable global event times;
- boundary deduplication;
- root/turning direction classification;
- explicit handling of stationary intervals;
- resource limits on at most two roots per non-stationary constant-a segment.

**Core design:** solve each segment in local time, convert accepted roots to global time by adding the segment start time, and deduplicate only exact shared-boundary events. Use certified intervals for irrational roots, but do not use interval overlap alone to decide that two roots are equal.

No target-event resource or precision limit is approved.

## 1. Segment-local event equation

For segment i:
- start time (T_i);
- start position (x_i);
- start velocity (v_i);
- constant acceleration (a_i);
- duration (d_i>0);
- target position (x_*).

Define local target displacement:

[
delta_i=x_*-x_i
]

The segment position is:

[
x_i(	au)=x_i+v_i	au+rac12a_i	au^2
]

A target event satisfies:

[
rac12a_i	au^2+v_i	au-delta_i=0
]

and the global event time is:

[
t=T_i+	au
]

### 1.1 Nonzero acceleration

For (a_i
e0):

[
Delta_i=v_i^2+2a_idelta_i
]

If (Delta_i<0), no real event exists in this segment.

If (Delta_i=0), there is one repeated/tangent root:

[
	au=-v_i/a_i
]

If (Delta_i>0), there are two algebraic roots:

[
	au=rac{-v_ipmsqrt{Delta_i}}{a_i}
]

Construct both with the certified quadratic-root method from doc 75. Do not use float sqrt for root existence, ordering or interval filtering.

### 1.2 Zero acceleration

For (a_i=0):
- if (v_i
e0), the unique candidate is (	au=delta_i/v_i);
- if (v_i=0) and (delta_i
e0), no event exists;
- if (v_i=0) and (delta_i=0), the object remains at the target for the entire segment.

The final case is not an infinite list of point roots. It is one stationary interval event:

[
[T_i,T_i+d_i]
]

Adjacent stationary segments at the same target may be merged if their boundary state is continuous and their intervals touch.

## 2. Exact time-window filtering

A local root is admissible for segment i only if:

[
0le	aule d_i
]

Do not filter by rounded decimal approximations.

For rational roots, compare exact fractions.

For quadratic-surd roots:
- use exact algebraic sign comparison against 0;
- compare the root against rational (d_i) using exact surd/rational comparison;
- use a certified isolating interval only when needed for display or ordering;
- if a bounded interval still overlaps a segment boundary, refine it or classify the exact equality algebraically.

If a root equals (	au=0) or (	au=d_i), classify it as a boundary event, not an ordinary interior event.

## 3. Global event time and exact ordering

For an accepted local root (	au), global time is:

[
t=T_i+	au
]

where (T_i) is the exact cumulative segment start time.

Properties:
- segment start times are ordered and non-overlapping;
- interior events in an earlier segment precede interior events in later segments;
- within a segment, the two distinct quadratic branches can be ordered exactly;
- events at shared boundaries may be discovered by both adjacent segments and must be deduplicated.

Do not sort on display strings or rounded float times.

## 4. Boundary deduplication

### 4.1 Duplicate discovery

A target at the end of segment i is also at the start of segment i+1 when position continuity holds. Both segments may report a root at the same global time.

Canonicalization must:
1. detect exact (	au=d_i) or (	au=0);
2. map both to the exact shared global boundary time;
3. verify both segment boundary positions equal the target;
4. create one canonical event ID;
5. retain both adjacent segment IDs as evidence;
6. classify the event using left- and right-segment behavior.

### 4.2 Do not deduplicate merely overlapping intervals

Two distinct irrational roots can have overlapping coarse rational enclosures. That does not prove they are equal.

If two candidate event intervals overlap:
- refine their enclosures within the budget;
- if exact algebra proves equality (e.g. shared rational boundary), merge;
- if exact ordering proves distinctness, keep separate;
- if neither can be proved within budget, return NEEDS_REVIEW rather than merging or sorting by approximation.

### 4.3 Boundary ownership

A half-open ownership convention may prevent duplicate segment ownership:
- segments except the final segment own ([T_i,T_i+d_i));
- the final segment owns its closing endpoint.

However, ownership is an indexing convention, not permission to drop a physical boundary event. The canonical event still records the adjacent segment evidence and the exact boundary state.

## 5. Direction and event classification

At an interior root (	au), velocity is:

[
v(	au)=v_i+a_i	au
]

For a quadratic root, substitution simplifies the velocity at the two branches to the corresponding signed square-root term. Therefore, if (Delta_i>0), the two crossings have opposite velocity signs.

Candidate event classes:
- `CROSSING_POSITIVE_DIRECTION`;
- `CROSSING_NEGATIVE_DIRECTION`;
- `TURNING_TOUCH` (repeated root, velocity zero);
- `BOUNDARY_CROSSING`;
- `BOUNDARY_TURN`;
- `INITIAL_POSITION_EVENT`;
- `FINAL_POSITION_EVENT`;
- `STATIONARY_AT_TARGET_INTERVAL`.

### 5.1 Boundary with nonzero velocity

If boundary velocity is nonzero, position crosses the target in the direction of the velocity, and continuity means the direction is the same on both sides.

### 5.2 Boundary with zero velocity

If boundary velocity is zero, inspect both adjacent segment accelerations.

For small positive ε:
- just before the boundary, the leading position difference is approximately (rac12a_{left}epsilon^2);
- just after, it is approximately (rac12a_{right}epsilon^2).

Exact signs of the adjacent accelerations determine whether the object:
- touches and reverses at the boundary;
- passes through the target with zero instantaneous velocity but same velocity direction on both sides;
- starts/stops at the boundary with only one side defined.

The classification must be derived from exact signs, not from rounded values.

## 6. Event identity and evidence schema

Candidate event record:

| Field | Purpose |
|---|---|
| event_id | Stable canonical event ID |
| target_position_id | Exact target quantity/evidence reference |
| global_time | Exact rational or algebraic root expression |
| global_time_interval | Certified rational enclosure |
| local_time | Exact local root expression |
| segment_id | Owning segment |
| adjacent_segment_ids | Boundary evidence |
| event_class | Crossing, turning touch, stationary interval, etc. |
| velocity_at_event | Exact/certified signed velocity |
| left_direction | Sign immediately before event, if available |
| right_direction | Sign immediately after event, if available |
| root_branch | Plus/minus/linear/repeated |
| solver_version | Immutable event solver version |
| oracle_status | Exact/certified verification state |
| evidence_digest | Bound to trajectory and target |

A stationary-at-target interval has start/end times rather than one point time. Do not serialize it as many point events.

## 7. Event count and resource bound

For n constant-acceleration segments:
- each non-stationary segment has at most two point roots;
- therefore point candidates are at most 2n before boundary deduplication;
- stationary segments may contribute intervals, at most n before adjacent interval merging;
- each candidate requires root classification, interval filtering and possibly refinement;
- global time addition and event serialization are separate costs.

The event budget must include:
- segment count;
- root candidates;
- stationary intervals;
- maximum root-isolation precision;
- maximum refinement steps per root;
- maximum event record bytes;
- exact boundary comparisons;
- sorting/merging work;
- concurrent event solver count.

Do not set an arbitrary fixed root precision or segment count without target-runtime measurements.

## 8. Target-position semantic contract

The target must be typed:
- absolute position (x_*) in a declared frame; or
- signed displacement (Delta x) from the initial position.

Do not confuse:
- distance to target;
- path distance travelled;
- displacement from the start;
- absolute coordinate.

If the learner says “20 m away from the starting point” and the trajectory can reverse, clarify whether they mean signed position, displacement magnitude or total path distance.

The event solver solves position equality, not total path-distance equality. A separate path-distance target query requires a different monotonic/path-length solver.

## 9. Independent verification

For every point event:
- verify exact discriminant and root expression;
- verify the segment polynomial equals target at the root;
- verify root lies within segment time bounds;
- verify global time equals segment start plus local time;
- verify boundary duplicates map to the same exact time;
- verify event ordering is exact/certified;
- verify direction classification from exact velocity/adjacent segment signs.

For stationary intervals:
- verify v=0 and a=0 exactly;
- verify start position equals target;
- verify interval endpoints match segment boundaries;
- verify adjacent intervals merge only when time/position continuity holds.

No event can be marked verified from LLM prose or a rounded timestamp alone.

## 10. Required adversarial acceptance matrix

Future tests must include:
- no roots, one root, repeated root and two roots in one segment;
- linear segment crossing;
- stationary segment away from target;
- stationary segment at target;
- target at segment start;
- target at segment end;
- same boundary root discovered from both adjacent segments;
- two distinct roots with overlapping coarse intervals;
- irrational root near a boundary;
- exact equality to boundary;
- multiple crossings across many segments;
- turning point at an interior time;
- zero-velocity boundary with same-sign and opposite-sign adjacent accelerations;
- stationary intervals across multiple segments;
- initial/final position event;
- target position versus path-distance ambiguity;
- event budget and refinement budget exhaustion;
- reordered segments or altered boundary state invalidating evidence digest.

These are test designs, not executed tests.

## 11. Architecture recommendation

For a future piecewise target-event solver:
- solve locally per segment;
- construct exact/certified roots;
- add exact segment start time;
- filter roots against exact segment bounds;
- deduplicate only exact shared-boundary events;
- classify crossing/turning behavior using exact signs;
- represent stationary-at-target intervals explicitly;
- keep event roots distinct from path-distance target queries.

This is a design proposal, not implementation authorization.

## 12. Batch exit gate

This research pass:
- defines linear/quadratic/stationary event cases;
- defines exact segment-local root filtering;
- defines global time ordering and boundary deduplication;
- distinguishes overlapping intervals from proven equality;
- specifies event direction and stationary interval classes;
- establishes a maximum of two point roots per non-stationary constant-a segment.

It does **not** implement the event solver or approve precision/resource limits.

## 13. References

1. OpenStax, University Physics Volume 1, §3.4: https://openstax.org/books/university-physics-volume-1/pages/3-4-motion-with-constant-acceleration
2. OpenStax, University Physics Volume 1, §3.1: https://openstax.org/books/university-physics-volume-1/pages/3-1-position-displacement-and-average-velocity
3. Python 3.12 math.isqrt: https://docs.python.org/3.12/library/math.html#math.isqrt
4. MindLoom docs 75–79.

---

**Final status:** IN_RESEARCH / DRAFT. Piecewise event contract proposed; no code, tests, dependencies, database, merge or deployment changed.
