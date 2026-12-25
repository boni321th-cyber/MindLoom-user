# 89 — Reference Frames, Coordinate Axes, Dimensionality & Newtonian Validity Gate

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 86 — frame/axis and classical-regime validity  
**Document ID:** MINDLOOM-FRAME-AXIS-NEWTONIAN-GATE-089  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — validity contract proposed; D25 OPEN  
**Parent documents:** 00, 46, 76, 83, 85, 86, 88  
**External references:** OpenStax University Physics Volume 1, Chapters 3–5  
**Change type:** Documentation only. No application code, tests, dependencies, database, merge or deployment changed.

---

## 0. Executive result

A velocity or position value is incomplete without a reference frame; a signed one-dimensional component is incomplete without a fixed coordinate axis.

OpenStax establishes:
- position is described relative to a chosen frame of reference;
- velocity changes with the observer/frame;
- accelerations are equal in frames moving at constant relative velocity;
- accelerating/rotating frames are non-inertial;
- a one-dimensional coordinate system requires a chosen positive direction that remains consistent;
- Newtonian mechanics applies when speeds are much less than the speed of light, not arbitrarily close to c.

**Recommendation for the narrow first kinematics slice:**
- one-dimensional motion;
- one fixed axis;
- one declared reference frame;
- ground/Earth frame only under a reviewed educational assumption;
- classical/Newtonian regime only;
- explicit or reviewed axis/positive-direction policy;
- no relative-frame or non-inertial transformations in the first slice;
- no 2D/3D curved trajectories or rotational motion.

Relative motion in constant-velocity frames, projectile motion, circular motion, accelerating frames and relativistic motion must be separate capabilities, not silent extensions of the same scalar handler.

New owner decision D25 is proposed.

## 1. Authoritative source evidence

### 1.1 Position requires a reference frame

OpenStax §3.1:
https://openstax.org/books/university-physics-volume-1/pages/3-1-position-displacement-and-average-velocity

It defines a frame of reference as a set of axes from which position and motion are described. Earth is often used, but a moving frame (such as an airplane) can also be appropriate.

### 1.2 Positive axis must remain consistent

OpenStax College Physics for AP, §2.2:
https://openstax.org/books/college-physics-ap-courses/pages/2-2-vectors-scalars-and-coordinate-systems

For one-dimensional motion, a coordinate line is selected and a positive direction is assigned. Either direction may be chosen if it is clear and consistent; once selected, it must not be changed mid-problem.

### 1.3 Relative motion

OpenStax §4.5:
https://openstax.org/books/university-physics-volume-1/pages/4-5-relative-motion-in-one-and-two-dimensions

For frames S and S′:

\[
\vec v_{P/S}=\vec v_{P/S'}+\vec v_{S'/S}
\]

\[
\vec a_{P/S}=\vec a_{P/S'}+\vec a_{S'/S}
\]

If the frames move at constant relative velocity, their relative acceleration is zero and the observed acceleration components are equal. If the frame accelerates, relative acceleration differs.

### 1.4 Inertial and non-inertial frames

OpenStax §5.6:
https://openstax.org/books/university-physics-volume-1/pages/5-6-common-forces

An accelerating or rotating reference frame is non-inertial. The Earth frame is commonly approximated as inertial in introductory problems, but the assumption should be visible where relevant.

### 1.5 Newtonian regime

OpenStax §5.1:
https://openstax.org/books/university-physics-volume-1/pages/5-1-forces

Newtonian mechanics is a good description for speeds much less than the speed of light. At speeds comparable to c, relativistic mechanics is required.

This source does not define one universal numerical cutoff for every application. MindLoom must not invent a hard threshold without a declared error/curriculum policy.

## 2. Reference frame contract

Candidate FrameEvidence:
- frame_id;
- frame_description;
- origin_description;
- frame_motion_status;
- frame_velocity_relative_to_parent, if known;
- frame_acceleration_relative_to_parent, if known;
- inertial_status;
- source_evidence;
- frame_policy_version.

Candidate statuses:
- INERTIAL_FRAME_EXPLICIT;
- INERTIAL_FRAME_PROFILE_ASSUMED;
- CONSTANT_VELOCITY_RELATIVE_FRAME;
- ACCELERATING_FRAME;
- ROTATING_FRAME;
- FRAME_UNKNOWN;
- FRAME_CONFLICT.

For the first slice:
- accept an explicitly stated inertial frame;
- accept a ground/Earth approximation only under a reviewed educational profile;
- ask when the question compares motion relative to a vehicle/person/platform and the requested observer is unclear;
- reject/route accelerating or rotating frames to a separate capability.

Do not assume every velocity is ground-relative.

## 3. Coordinate axis contract

Candidate AxisEvidence:
- axis_id;
- frame_id;
- axis_direction;
- positive_direction;
- negative_direction;
- coordinate_origin;
- axis_source;
- convention_version.

Rules:
- one fixed axis per one-dimensional calculation;
- direction labels must map to that axis;
- all signed u, v, a and displacement values use the same axis;
- the positive direction cannot change between equations or segments;
- a vector quantity is represented as a signed component only after the axis is established;
- if no axis is specified, use only a reviewed convention or ask.

Candidate model assumptions:
- horizontal motion: positive right only if the problem/profile establishes it;
- vertical motion: positive upward is common, but downward-positive may be chosen;
- motion along a road: positive along the declared road direction;
- if initial direction is chosen as positive, record it explicitly and disclose it.

Do not silently infer sign from “slowing down” or “মন্দন” without velocity direction.

## 4. Relative-motion examples

### 4.1 Person inside a moving train

- train velocity relative to ground: +10 m/s;
- person velocity relative to train: +2 m/s;
- person velocity relative to ground: +12 m/s.

If the person walks backward relative to the train:
- person velocity relative to train: −2 m/s;
- person velocity relative to ground: +8 m/s.

The same numeric 2 m/s has different direction and frame meaning.

### 4.2 Constant-velocity frame shift

If S′ moves at constant +V relative to S:
- velocity components differ by V;
- acceleration components are equal.

This is a Galilean relative-frame capability, not a source-token unit conversion.

### 4.3 Accelerating frame

If S′ accelerates relative to S:
- relative acceleration includes the frame acceleration;
- the same object can have different measured acceleration components in the two frames.

Do not use a ground-frame acceleration as a vehicle-frame acceleration without transforming it.

## 5. Dimensionality gate

### 5.1 One-dimensional capability

Valid only when the trajectory can be represented on one fixed axis:
- straight-line motion;
- direction can be encoded by a signed component;
- acceleration component is along the same axis;
- no unmodelled lateral/normal acceleration.

### 5.2 Two-dimensional/three-dimensional motion

Examples:
- projectile motion;
- motion around a curve;
- motion with changing direction;
- motion in perpendicular components.

A scalar one-dimensional kinematics handler cannot solve these by discarding vector components.

Future capabilities may decompose a vector problem into axes when the model supports:
- vector input/output;
- per-axis acceleration;
- shared time;
- frame/axis consistency;
- vector magnitude and direction reconstruction.

### 5.3 Circular motion

Uniform speed in a circle still has changing velocity direction and centripetal acceleration. It is not zero acceleration and is not one-dimensional constant-velocity motion.

Route to rotational/curvilinear motion capability.

## 6. Newtonian regime gate

The first kinematics capability is classical and non-relativistic.

Candidate regime evidence:
- source-provided speed values;
- derived speed values;
- explicit mention of light speed/relativity;
- capability regime profile;
- allowed approximation error.

If the problem:
- explicitly mentions relativistic motion;
- gives speeds comparable to c;
- asks about time dilation/length contraction;
- involves particles at relativistic energies;

then the classical kinematics capability must not be labelled valid.

Do not hard-code “0.1c” or another cutoff without an owner-approved approximation tolerance. A future regime profile can derive a speed threshold from a documented maximum relativistic correction.

Candidate dimensionless speed ratio:

\[
\beta=|v|/c
\]

The gate may compare β or a declared correction metric with a versioned profile. This document does not choose the threshold.

## 7. Model-validity states

Candidate states:
- ONE_D_FIXED_AXIS_VALID;
- FRAME_EXPLICIT_VALID;
- FRAME_PROFILE_ASSUMED;
- AXIS_AMBIGUOUS;
- FRAME_AMBIGUOUS;
- RELATIVE_FRAME_TRANSFORM_REQUIRED;
- NONINERTIAL_FRAME_REQUIRED;
- MULTIDIMENSIONAL_CAPABILITY_REQUIRED;
- CURVED_PATH_CAPABILITY_REQUIRED;
- RELATIVISTIC_CAPABILITY_REQUIRED;
- CLASSICAL_REGIME_ASSUMPTION_REQUIRED;
- MODEL_CONTRADICTION;
- UNSUPPORTED_FRAME_OR_REGIME.

Only approved valid/assumed states may enter the first solver. Conditional assumptions must remain visible and cannot be upgraded by model prose.

## 8. Reference frame and axis evidence in Quantity

Doc 85's Quantity should require:
- frame_id for position, velocity and acceleration;
- axis_id for one-dimensional signed components;
- positive_direction;
- coordinate_origin for position;
- temporal interval for acceleration;
- frame/axis evidence reference.

Displacement does not depend on the coordinate origin, but its direction/component still depends on the chosen axis. Velocity and acceleration are frame-dependent.

## 9. New owner decision D25 — First-slice frame, axis and classical-regime policy

**Question:** what reference-frame, dimensionality and speed regime should the first verified kinematics capability support?

Options:
- **A. Narrow fixed-frame profile:** one-dimensional motion, one fixed axis, reviewed ground/inertial-frame assumption, classical speeds only; ask when frame/axis is unclear.
- **B. Add explicit Galilean constant-velocity relative frames:** requires relative-frame transforms and separate tests.
- **C. Add accelerating/rotating frames and relativistic motion:** requires separate mathematical models and capabilities.

Recommendation: A for the first slice. B is a separately validated future capability; C is outside the current narrow solver.

Owner approval required. D25 is OPEN.

## 10. Required adversarial acceptance matrix

Future tests must include:
- ground frame versus train frame;
- person walking forward/backward on train;
- constant-velocity relative frames;
- accelerating frame;
- rotating frame;
- explicit positive axis right/left;
- vertical axis positive up/down;
- direction sign consistency across all inputs;
- attempt to change axis midway;
- position with different origins;
- displacement between positions in same frame;
- velocity in different frames;
- acceleration equality only for constant-velocity frame shift;
- projectile motion rejected by 1D scalar capability;
- circular motion rejected by 1D scalar capability;
- constant speed but nonzero centripetal acceleration;
- speed near c;
- explicit relativistic prompt;
- stale frame/axis profile;
- ground-frame assumption visible in lesson;
- no silent frame default when question says “relative to the train”.

These are test designs, not executed tests.

## 11. Batch exit gate

This research pass:
- formalizes frame and axis evidence;
- establishes relative velocity/acceleration transformations;
- defines one-dimensional scope;
- separates curved/projectile/rotational motion;
- identifies non-inertial frame limitations;
- defines a non-relativistic validity gate without inventing a numerical cutoff;
- introduces D25.

It does not implement frame transformations or approve D25.

## 12. References

1. OpenStax University Physics Volume 1, §3.1: https://openstax.org/books/university-physics-volume-1/pages/3-1-position-displacement-and-average-velocity
2. OpenStax College Physics for AP, §2.2: https://openstax.org/books/college-physics-ap-courses/pages/2-2-vectors-scalars-and-coordinate-systems
3. OpenStax University Physics Volume 1, §4.5: https://openstax.org/books/university-physics-volume-1/pages/4-5-relative-motion-in-one-and-two-dimensions
4. OpenStax University Physics Volume 1, §5.6: https://openstax.org/books/university-physics-volume-1/pages/5-6-common-forces
5. OpenStax University Physics Volume 1, §5.1: https://openstax.org/books/university-physics-volume-1/pages/5-1-forces
6. MindLoom docs 46, 85 and 88.

---

**Final status:** IN_RESEARCH / DRAFT. D25 proposed and OPEN. No code, tests, dependencies, database, merge or deployment changed.
