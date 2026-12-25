# 54 — Kinematics Interval, Reversal, Piecewise & Average-Speed Semantics

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 51 — interval and path-distance formalization  
**Document ID:** MINDLOOM-KINEMATICS-INTERVAL-054  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — mathematical contract proposal; owner approval pending  
**Parent documents:** 00, 40, 41, 46, 50, 53  
**Repository:** boni321th-cyber/MindLoom-user  
**Branch:** docs/mindloom-architecture-plan  
**Change type:** Documentation only. No application code, tests, dependencies, database, merge or deployment changed.

---

## 0. Executive result

This batch formalizes a critical distinction for the 1D constant-acceleration capability:

- **Displacement** is signed change in position.
- **Distance travelled** is the total length of the path.
- **Average velocity** is displacement divided by elapsed time.
- **Average speed** is total distance divided by elapsed time.

When velocity reverses sign during an interval, displacement and average velocity remain computable from the ordinary constant-acceleration equations, but average speed requires the path to be split at the zero-velocity turning point.

The batch also defines:
- elapsed-time semantics, including zero-time behavior;
- reversal detection conditions;
- exact path-distance formulas for a single constant-acceleration segment;
- piecewise-segment continuity rules;
- whole-interval aggregation rules;
- numerical classification risks when final velocity is close to zero;
- a source-backed acceptance matrix.

**Recommendation:** do not add average_speed to the current API/UI until reversal detection, path-distance calculation, independent oracle and numerical edge cases are specified and tested. Keep current average_velocity semantically distinct.

## 1. Authoritative references

### R1 — OpenStax College Physics, 2.3 Time, Velocity, and Speed

- URL: https://openstax.org/books/college-physics/pages/2-3-time-velocity-and-speed
- Relevant lines: 43–71 in the retrieved source.
- Findings:
  - Average velocity is displacement divided by elapsed time.
  - Velocity is directional and may be negative.
  - Average speed is total distance divided by elapsed time.
  - On a round trip, average velocity can be zero while average speed is positive.
- Use: the API must not equate average speed with the absolute value of average velocity.

### R2 — OpenStax College Physics, 2.5 Motion Equations for Constant Acceleration in One Dimension

- URL: https://openstax.org/books/college-physics/pages/2-5-motion-equations-for-constant-acceleration-in-one-dimension
- Relevant lines: 34–40 explain constant acceleration and splitting a motion into phases; lines 60–65 establish the average-velocity arithmetic mean for constant acceleration.
- Use: equations are valid over a single interval with constant acceleration; a multi-phase event requires segment-level evaluation.

### R3 — OpenStax University Physics Volume 1, 3.3 Average and Instantaneous Acceleration

- URL: https://openstax.org/books/university-physics-volume-1/pages/3-3-average-and-instantaneous-acceleration
- Findings:
  - Acceleration is a vector quantity.
  - A negative acceleration component is direction-dependent, not synonymous with slowing down.
  - An object under constant negative acceleration can stop and reverse direction.
- Use: do not infer “deceleration” from a negative numeric acceleration alone.

### R4 — Python official math documentation, math.fma

- URL: https://docs.python.org/3/library/math.html
- Python version note: math.fma was added in Python 3.13.
- Findings: fused multiply-add computes x*y+z as if with infinite precision and range followed by one rounding to float; it can be more accurate than separate multiply then add.
- Use: potential arithmetic primitive for selected operations if the exact deployed Python version supports it. It is not an independent oracle, does not remove conditioning issues, and does not replace overflow/resource checks.

## 2. Time-interval contract

Let T denote elapsed time over the requested motion interval, not an arbitrary clock timestamp.

Proposed semantics:
- T < 0: invalid elapsed-time input for this capability.
- T = 0: zero-duration interval; final velocity equals initial velocity and displacement is zero. Average velocity and average speed are undefined because both would require division by zero.
- T > 0: average velocity and average speed may be calculated if their respective model outputs are supported.

Do not return zero for average velocity at T = 0. Zero is a valid average-velocity result for a positive-duration interval with zero net displacement; it is not the correct representation for an undefined zero-duration quotient.

If a future capability accepts absolute timestamps, it must first compute a validated elapsed duration and retain the original time coordinate separately.

## 3. Single-segment 1D constant-acceleration model

Given:
- initial velocity u;
- constant acceleration a;
- elapsed duration T ≥ 0;
- chosen positive axis.

For any time t in [0,T]:

v(t) = u + at

s(t) = ut + ½at²

The final velocity and displacement are:
- v_T = u + aT
- s_T = uT + ½aT²

For T > 0:
- average velocity = s_T/T = (u + v_T)/2
- average speed = total path distance/T

The arithmetic mean (u + v_T)/2 is an average-velocity identity for a constant-acceleration interval. It is not an average-speed formula.

## 4. Reversal detection

For a ≠ 0, the velocity reaches zero at:

t* = −u/a

A strict interior reversal occurs exactly when:

0 < t* < T

Equivalent mathematical condition for T > 0:
- u and v_T have opposite signs.

Endpoint cases:
- t* = 0: velocity starts at zero; no interior reversal.
- t* = T: velocity reaches zero exactly at the end; no interior reversal within the open interval.
- u = 0 and a = 0: object remains stationary.
- a = 0 and u ≠ 0: velocity sign is constant; no reversal.

The implementation must not use the sign of acceleration alone to decide whether the object slows down or reverses.

### 4.1 Numerical hazard

Computing v_T = u + aT in binary64 can suffer cancellation when u and aT have opposite signs and nearly equal magnitudes. If the rounded v_T is zero or has the wrong sign, a naïve reversal classifier may choose the wrong path-distance formula.

Consequences can be much larger than a small numeric error:
- classifying a true reversal as no reversal undercounts path distance;
- classifying no reversal as a reversal overcounts path distance;
- average speed can be wrong while final velocity/displacement still appear plausible.

Required safeguards:
- preserve original decimal tokens where available;
- classify the sign of the exact/reference final-velocity expression under the declared numeric semantics;
- use an independent exact-rational reference for binary float inputs or a Decimal-from-lexeme reference for decimal-intent fixtures;
- if the sign cannot be established within the current error envelope, return NEEDS_REVIEW rather than guessing.

## 5. Total distance and average speed formulas

### 5.1 No interior reversal

If velocity does not change sign inside (0,T), motion is monotonic along the chosen axis and:

distance = |s_T|

average speed = |s_T|/T

This includes a zero velocity at exactly one endpoint.

### 5.2 Strict interior reversal

If 0 < t* < T, the path has two monotonic pieces:
1. initial motion from t=0 to t=t*;
2. reversed motion from t=t* to t=T.

At the turning point, velocity is zero. Under constant acceleration:
- first path length = u²/(2|a|)
- second path length = v_T²/(2|a|)

Therefore:

distance = (u² + v_T²)/(2|a|)

average speed = (u² + v_T²)/(2|a|T)

This formula is derived from the two triangular areas under the absolute velocity-time graph. It is a mathematical identity for the stated single-axis constant-acceleration model, not a new physical approximation.

### 5.3 Why |average velocity| is not average speed

For a reversal interval, average velocity may be close to zero due to cancellation of forward and backward displacement. Total path distance adds both legs and remains positive. Therefore:

average_speed ≥ |average_velocity|

Equality holds only when the motion does not reverse direction over the interval (or the object remains stationary).

### 5.4 Numerical implementation caution

The expression (u² + v_T²)/(2|a|) can overflow in intermediate squaring or division even when a scaled evaluation could represent the final distance. Conversely, a true final distance may exceed the representable output range.

Required:
- do not clamp;
- use a documented scaled evaluation or a higher-precision reference;
- inspect intermediate and final finiteness;
- use an operation-derived error envelope;
- retain the formula above as the independent mathematical specification.

A naïve computation of t* = −u/a can also overflow for very small |a|. The reversal decision should be based on a robust sign classification of the endpoint velocity rather than an unguarded division.

## 6. Piecewise constant-acceleration contract

A multi-phase motion consists of N adjacent segments. For segment i:
- duration Δt_i > 0;
- initial position x_i;
- initial velocity u_i;
- constant acceleration a_i;
- final velocity v_i = u_i + a_iΔt_i;
- displacement s_i = u_iΔt_i + ½a_iΔt_i².

### 6.1 Continuity invariants

At a normal phase boundary:
- next segment start position must equal previous segment end position;
- next segment initial velocity must equal previous segment final velocity;
- elapsed-time boundaries must be contiguous;
- acceleration may change at the boundary.

If a collision, impulse or contact event causes an instantaneous velocity change, the model must represent that event explicitly. Do not silently permit a velocity discontinuity between ordinary segments.

### 6.2 Whole-event aggregation

Total elapsed time:

T_total = Σ Δt_i

Total displacement:

S_total = Σ s_i

Whole-event average velocity for T_total > 0:

v̄_total = S_total/T_total

Total distance:

D_total = Σ D_i

where D_i is each segment's path distance, including an internal reversal if one occurs.

Whole-event average speed:

speed̄_total = D_total/T_total

Do not take the unweighted arithmetic mean of segment average velocities. The correct whole-event average is time-weighted, equivalently total displacement divided by total elapsed time.

### 6.3 Segment budget

A future piecewise request needs:
- maximum segment count;
- maximum aggregate serialized input size;
- maximum derived intermediate count;
- maximum runtime budget;
- explicit policy for zero-duration segments;
- cancellation and partial-result behavior.

No numeric segment-count threshold is approved in this batch; it requires target-runtime profiling and request-body budget reconciliation.

## 7. Graph semantics

For a velocity-time graph:
- signed area under v(t) gives displacement;
- area under |v(t)| gives total distance;
- slope gives acceleration.

If velocity crosses zero, the signed areas can cancel while absolute areas add. A graph parser must therefore preserve sign, axis, scale, units and zero-crossing locations.

Graph/image extraction confidence is a separate evidence dimension. The engine must not claim an oracle-verified graph result merely because a curve was visually interpreted.

## 8. Fused multiply-add and numerical policy

Python's math.fma is available from Python 3.13. It computes a multiply-add with one final rounding and can improve selected expressions such as u + aT when expressed as fma(a,T,u).

However:
- FMA does not cure an ill-conditioned problem;
- it does not provide exact decimal-input semantics;
- it does not replace Fraction/Decimal independent reference arithmetic;
- it does not make every intermediate/output representable;
- production use requires checking the deployed Python version and cross-platform behavior.

Do not make FMA a hard dependency until the Render runtime is verified. Keep a reference path that can validate the exact mathematical result independently.

## 9. Acceptance matrix

No tests were added or run. These are future release gates.

| ID | Input/condition | Expected result |
|---|---|---|
| IV-01 | T < 0 | Reject elapsed-time input |
| IV-02 | T = 0 | s = 0, v_T = u; average velocity/speed not-defined |
| IV-03 | a = 0, u > 0 | Monotonic positive motion |
| IV-04 | a = 0, u < 0 | Monotonic negative motion |
| IV-05 | a = 0, u = 0 | Stationary interval |
| IV-06 | u and a same sign | Speed increases; no reversal |
| IV-07 | u and a opposite sign; t* inside interval | Reversal; path distance is sum of two legs |
| IV-08 | t* exactly at T | No interior reversal; distance = |s_T| |
| IV-09 | u = 0 at start, a ≠ 0 | No interior reversal |
| IV-10 | v_T is near zero due cancellation | Exact/reference sign classification; no guess |
| IV-11 | true reversal but float v_T rounds to zero | Correct endpoint/interior classification from reference semantics |
| IV-12 | no reversal but naïve product sign test overflows | Robust classification |
| IV-13 | multi-segment constant accelerations | Position/velocity continuity enforced |
| IV-14 | segment acceleration changes | Segment calculations valid; no single-a shortcut across boundary |
| IV-15 | collision/impulse velocity jump without event | Reject or request explicit event model |
| IV-16 | piecewise overall average velocity | Sum displacements / sum durations |
| IV-17 | piecewise average speed | Sum path distances / sum durations |
| IV-18 | path reversal with zero net displacement | Average velocity zero; average speed positive |
| IV-19 | huge u/v in reversal distance formula | No intermediate overflow/clamp; bounded failure or safe result |
| IV-20 | tiny a leading to huge t* | No unguarded division; correct classification |
| IV-21 | FMA available/unavailable runtime | Deterministic documented fallback; independent oracle remains authoritative |

## 10. Canonical API/evidence implications

Do not overload the current single-interval result with fields that imply support for piecewise motion.

Proposed output distinctions:
- displacement;
- final_velocity;
- average_velocity;
- optional total_distance;
- optional average_speed;
- reversal_detected;
- reversal_time, only when established and supported;
- model_profile_id/version;
- interval semantics;
- numeric classification status;
- oracle/evidence status.

Average speed and total distance must be omitted or explicitly unsupported until the capability has passed the acceptance matrix. A null field must not be used interchangeably for “not applicable”, “not computed”, “failed” and “unsupported”; use explicit state metadata.

## 11. Decisions still open

- Whether the first learner release exposes only displacement/final velocity/average velocity or also total distance/average speed.
- Whether piecewise motion is a separate capability in the first release or a later extension.
- Which event types can cause discontinuous velocity and how they are represented.
- Whether raw decimal tokens are mandatory for all numeric values.
- Which numerical sign-classification oracle is authoritative for production.
- Exact segment/input budgets after runtime profiling.

**D01 remains OPEN.** This batch defines mathematical semantics and future acceptance conditions; it does not authorize implementation or select physical numeric endpoints.

## 12. Next research sequence

1. Derive operation-specific forward-error bounds for final velocity, displacement, reversal classification and path distance.
2. Compare Fraction-from-float, Decimal-from-lexeme and FMA semantics for the current handler's input/output contract.
3. Design a robust sign/cancellation classifier that cannot misclassify a reversal near zero.
4. Specify how the canonical release state should represent not-defined, unsupported, not-run and needs-review outputs.
5. Reconcile the proposed output schema with docs 34, 38, 40 and 47 before any code changes.

**Audit statement:** research/documentation only. No code, tests, dependencies, database, merge or deployment changed.
