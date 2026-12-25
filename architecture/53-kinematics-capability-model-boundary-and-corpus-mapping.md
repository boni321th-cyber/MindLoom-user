# 53 — Kinematics Capability/Model Boundary & Source-Tagged Corpus Mapping

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 50 — kinematics model-boundary research  
**Document ID:** MINDLOOM-KINEMATICS-MODEL-BOUNDARY-053  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — proposed model boundaries; owner and domain review pending  
**Parent documents:** 00, 33, 38, 40, 41, 46, 50, 51, 52  
**Repository:** boni321th-cyber/MindLoom-user  
**Branch:** docs/mindloom-architecture-plan  
**Change type:** Documentation only. No application code, tests, dependencies, database, merge or deployment changed.

---

## 0. Executive result

The current linear-kinematics vertical slice must be treated as a **one-dimensional, straight-line, constant-acceleration interval model**. It is not a generic motion solver.

Authoritative physics references establish:
- the kinematic equations and average-velocity shortcut rely on constant acceleration over the interval;
- strongly changing acceleration can be handled as separate constant-acceleration segments, but not by applying one acceleration to the whole interval;
- ideal free fall is a one-dimensional constant-acceleration special case only when air resistance/friction are negligible and the local gravitational field can be approximated as constant;
- projectile motion requires two perpendicular components with a shared time variable and a recombination step;
- circular motion requires vector direction change and centripetal acceleration even at constant speed;
- average velocity and average speed are different quantities.

**Recommended architecture:** one shared, tested 1D constant-acceleration mathematical kernel; distinct capability contracts/adapters for free fall, piecewise motion, projectile motion, graph interpretation, and circular motion. No topic-specific engines. No silent widening of the current handler.

## 1. Primary physics references

### R1 — OpenStax College Physics, 2.5 Motion Equations for Constant Acceleration in One Dimension

- URL: https://openstax.org/books/college-physics/pages/2-5-motion-equations-for-constant-acceleration-in-one-dimension
- Retrieved source: https://openstax.org/books/college-physics/pages/2-5-motion-equations-for-constant-acceleration-in-one-dimension
- Relevant lines: 21–40 define one-dimensional constant-acceleration scope and explain piecewise segments when acceleration changes; 43–65 derive average velocity and the constant-acceleration arithmetic-mean relation.
- Findings:
  - The equations are derived under constant acceleration.
  - Average and instantaneous acceleration coincide only under that assumption.
  - A motion with distinct acceleration phases (e.g. accelerating, then braking) can be considered as separate constant-acceleration parts.
  - Average velocity equals (initial velocity + final velocity)/2 for a constant-acceleration interval.
- Use: exact boundary for the current handler and its average-velocity calculation.

### R2 — OpenStax University Physics Volume 1, 3.5 Free Fall

- URL: https://openstax.org/books/university-physics-volume-1/pages/3-5-free-fall
- Relevant lines: 30–47 describe one-dimensional vertical motion, negligible air resistance/friction, local constant g, coordinate direction and when free-fall equations stop applying at contact.
- Findings:
  - Free fall can be one-dimensional for straight up/down motion.
  - Air resistance/friction must be negligible for the idealized equations.
  - g is approximately constant at a given location; its value/direction depends on coordinate convention.
  - The equations apply to ascent and descent after release, but cease to describe free fall once contact changes the forces.
- Use: a specialized vertical-gravity model profile may reuse the 1D kernel but must state g, axis, air-resistance and interval assumptions.

### R3 — OpenStax University Physics Volume 1, 4.3 Projectile Motion

- URL: https://openstax.org/books/university-physics-volume-1/pages/4-3-projectile-motion
- Relevant lines: 22–40 describe 2D projectile motion, independent perpendicular components, air-resistance assumption and gravity-only acceleration.
- Findings:
  - Horizontal and vertical motions are independent when the idealized assumptions hold.
  - Horizontal acceleration is zero and vertical acceleration is −g for upward-positive coordinates.
  - The components share time and must be recombined to produce total displacement/velocity.
- Use: projectile motion is a separate 2D capability contract; it may internally reuse the 1D kernel for each component, but the current one-axis endpoint is not sufficient.

### R4 — OpenStax University Physics Volume 1, 4.4 Uniform and Nonuniform Circular Motion

- URL: https://openstax.org/books/university-physics-volume-1/pages/4-4-uniform-and-nonuniform-circular-motion
- Relevant lines: 22–42 explain that constant speed on a circular path still has acceleration because velocity direction changes; centripetal acceleration is v²/r.
- Findings:
  - Constant speed does not imply zero acceleration in curved motion.
  - Circular motion requires vector and radial/tangential acceleration semantics.
- Use: do not route circular-motion questions into scalar 1D constant-acceleration equations.

### R5 — OpenStax College Physics, 2.3 Time, Velocity, and Speed

- URL: https://openstax.org/books/college-physics/pages/2-3-time-velocity-and-speed
- Relevant lines: 43–71 define average velocity as displacement/elapsed time and average speed as total distance/elapsed time; they explain why a round trip can have zero average velocity but nonzero average speed.
- Use: output schema and teaching language must not interchange average velocity, average speed, displacement and distance.

### R6 — OpenStax University Physics Volume 1, 13.2 Gravitation Near Earth's Surface

- URL: https://openstax.org/books/university-physics-volume-1/pages/13-2-gravitation-near-earths-surface
- Relevant lines: 30–43 give g = GM/r² and explain why r can be approximated as Earth's radius for objects within a few kilometers of the surface.
- Use: the constant-g approximation has a spatial scope; it cannot be extended arbitrarily far from Earth's surface.

## 2. Canonical model boundary for the current vertical slice

### 2.1 Proposed supported mathematical problem

The current capability may claim support only for a request that can be reduced to:

- one spatial axis;
- a declared positive direction;
- a single interval with elapsed time t ≥ 0;
- constant acceleration a over that entire interval;
- initial velocity u and acceleration a in compatible units;
- no unmodelled force transition, impact, drag, curvature or variable field within the interval.

The mathematical outputs under the current proposed contract are:
- final velocity: v = u + at;
- displacement: s = ut + ½at²;
- average velocity for t > 0: v̄ = s/t = (u + v)/2;
- average velocity is undefined for t = 0 and should be represented as null/not-defined, not zero.

This is a mathematical contract, not a statement that all finite u, a and t values are physically realistic.

### 2.2 Explicitly excluded from this single-interval handler

- two-dimensional or three-dimensional trajectory;
- circular or curved trajectory;
- acceleration varying continuously during the interval;
- multiple phases with different acceleration, unless the request is split into validated segments;
- air resistance/drag model;
- collision/contact phase with changing forces;
- variable gravitational field across a large altitude/radial interval;
- relativistic effects;
- graph/image extraction as a primary input mode.

Out-of-scope is not synonymous with impossible. The router should identify a different model or explain that the current capability cannot establish the requested result.

## 3. Model/capability boundary matrix

| Model/problem class | Mathematical structure | Can reuse 1D kernel? | Current 1D handler status | Required treatment |
|---|---|---:|---|---|
| Straight-line constant acceleration | One axis; a constant | Yes, directly | IN SCOPE, subject to input/evidence validation | Current contract |
| Straight-line constant velocity | One axis; a = 0 | Yes | IN SCOPE as a special case | Explicitly support zero acceleration |
| Vertical free fall / vertical throw | One axis; a = ±g, idealized | Yes, with a specialized adapter | CONDITIONAL | Axis, g source, drag assumption, contact interval |
| Piecewise constant acceleration | Several adjacent segments, each with its own a | Yes, per segment | OUT OF CURRENT SINGLE-INTERVAL CONTRACT | Segment composition, continuity and event validation |
| Projectile motion | Independent x/y components; shared time; gravity vertical | Yes, twice internally | OUT OF SCOPE | 2D vector capability and recombination |
| Circular motion | Vector velocity direction changes; radial/tangential acceleration | No, not as a whole | OUT OF SCOPE | Circular-motion capability |
| Variable acceleration | a(t), integration/ODE | Not sufficient by itself | OUT OF SCOPE | Calculus/numerical ODE capability |
| Motion graph interpretation | Slope/area/segment semantics | Sometimes | OUT OF SCOPE as input parser | Graph-analysis capability with data extraction evidence |
| Orbital/variable-gravity motion | g(r)=GM/r²; orbital geometry/dynamics | Not as one constant-a interval | OUT OF SCOPE | Gravitation/orbital dynamics capability |

## 4. Source-tagged textbook example mapping

### 4.1 Bangladesh Class 9–10 textbook examples (secondary transcription; official PDF comparison pending)

| Source example | Values | Model classification | Current handler disposition |
|---|---|---|---|
| Car accelerates from rest | 60 km/h after 1 min; a ≈ 0.278 m/s² | 1D constant-a idealization | Accept only if source wording confirms uniform acceleration and units/sign are mapped |
| Car slows to stop | 60 mph; 5 min; a ≈ −0.089 m/s² | 1D constant-a idealization | Accept if uniform deceleration is an explicit model assumption |
| Bullet stops in wall | u = 1.5 km/s; stopping distance 0.1 m; derived a = −11,250,000 m/s² | 1D constant-a textbook idealization | Mathematically in scope, but must label simplified uniform-deceleration assumption; not a validated real material-impact model |
| Vertical throw | u = 150 km/h; g ≈ 9.8 m/s²; maximum height ≈ 88.59 m | 1D vertical free fall/throw | Requires free-fall adapter, explicit upward-positive convention and negligible-drag assumption |
| Orbital-speed discussion | 10 km/s; constant-g extrapolation to high altitude | Variable-gravity/orbital model-limit example | Do not accept under constant-g handler; use as an assumption-boundary test |

Evidence source: https://zntext.com/learn/nctb/c9-10/physics/ch02  
The page is a secondary transcription of the NCTB Class 9–10 Motion chapter. Exact official PDF page verification is still pending. Values above are retained as model-classification evidence, not as a gold numerical test corpus.

### 4.2 HSC Bangladesh Open University examples

| Source example | Values | Model classification | Current handler disposition |
|---|---|---|---|
| Football launched at angle | 40 m/s; 30°; 2 s | 2D projectile | Route to projectile capability; do not flatten to 1D |
| Object released from aircraft | altitude 5 km; horizontal speed 300 m/s | Projectile + falling-body components | Route to projectile capability; constant-g assumption must be visible |
| Car on circular track | radius 8 m; speed 50 km/h | Circular motion | Route to circular-motion capability |

Evidence source: https://www.ebookbou.edu.bd/Books/Text/OS/HSC/hsc_1871/Unit-02.pdf

## 5. Critical semantic distinctions for the current contract

### 5.1 Average velocity is not average speed

Average velocity is signed displacement divided by elapsed time. Average speed is total path distance divided by elapsed time.

If the object reverses direction during the interval:
- the displacement can be small or zero;
- the path distance can remain large;
- average velocity can be zero while average speed is positive.

The current output field must remain average_velocity. Do not rename or explain it as average_speed.

### 5.2 Reversal within a constant-acceleration interval

For constant acceleration, a direction reversal can occur when u and a have opposite signs and the stopping instant lies within the interval:

t* = −u/a, for a ≠ 0.

If 0 < t* < T, velocity crosses zero inside the interval. The displacement formula remains valid across the whole interval, but total distance requires splitting the path at t* and summing the absolute segment displacements.

Therefore:
- current displacement and average_velocity outputs can remain valid if signed-axis semantics are explicit;
- average_speed must not be inferred as the magnitude of average_velocity;
- a future average_speed capability needs a reversal-aware path-distance calculation.

### 5.3 Negative acceleration is not automatically “slowing down”

Acceleration is a signed vector component. Whether it increases or decreases speed depends on its relation to velocity:
- same sign: speed increases along the axis;
- opposite sign: speed decreases until a possible zero crossing, then can increase in the opposite direction.

The UI/teacher language should explain direction and speed change separately. Avoid translating every negative a as “deceleration”.

### 5.4 Piecewise motion and average-velocity shortcut

The shortcut (u + v)/2 is valid for a single constant-acceleration interval. It is not generally valid for a multi-phase interval whose acceleration changes.

For piecewise motion:
- calculate each segment under its own model;
- enforce position and velocity continuity where the physical event requires it;
- sum signed displacements and elapsed times;
- compute whole-event average velocity from total displacement / total elapsed time;
- compute total distance separately if average speed is requested.

## 6. Model assumption and routing policy

The Global Core should identify model assumptions before execution.

Proposed decision order:
1. Identify the requested quantity and units.
2. Determine the motion geometry: straight line, vertical, projectile, circular or unknown.
3. Determine acceleration behavior: constant, piecewise constant, variable or field-dependent.
4. Identify explicit sign/axis convention and initial conditions.
5. Identify environmental assumptions: drag, contact, gravity variation, terrain/height.
6. Select a capability only if its model contract covers all required dimensions.
7. Otherwise route to a distinct implemented capability or return a scoped limitation.
8. Bind result evidence to the exact model/profile version.

Do not use magnitude as a proxy for model classification. A high value can still fit an idealized 1D model; a low value can still be a projectile or circular problem.

## 7. Acceptance scenarios required before release

No tests were added or run. The following are future acceptance requirements.

| ID | Scenario | Expected behavior |
|---|---|---|
| MB-01 | Constant acceleration, positive u/a | Compute v and displacement |
| MB-02 | Constant acceleration, negative u/a | Preserve signed-axis semantics |
| MB-03 | Opposite-sign u/a, reversal inside interval | Displacement remains correct; no false average-speed output |
| MB-04 | Reversal exactly at interval endpoint | Handle zero final velocity without division/formatting errors |
| MB-05 | Zero elapsed time | Average velocity not-defined/null |
| MB-06 | Two acceleration phases in one natural-language problem | Do not apply one acceleration to the entire interval; split or route |
| MB-07 | Free fall with upward-positive axis | Use a = −g and disclose assumptions |
| MB-08 | Free fall with downward-positive axis | Use a = +g consistently |
| MB-09 | Drag or terminal velocity mentioned | Do not claim constant-g free-fall result without an explicit approximation |
| MB-10 | Projectile launch angle | Route to 2D projectile capability |
| MB-11 | Circular track with constant speed | Route to circular-motion capability |
| MB-12 | Orbital speed at large altitude under constant g | Flag invalid field approximation / route to gravitation |
| MB-13 | Motion graph with changing slope | Route to graph interpretation or piecewise segments |
| MB-14 | Same numeric values but different model wording | Model classification changes even though magnitudes do not |
| MB-15 | Textbook example with extreme acceleration but explicit uniform-deceleration assumption | Do not reject solely by a small school-value cap; apply domain profile and numerical/resource checks |

## 8. Proposed reusable architecture

Do not add one engine per topic. Use shared mathematical primitives with capability-specific contracts:

- Shared kernel: 1D constant-acceleration evaluation.
- Vertical free-fall adapter: injects g, axis, local-field and drag assumptions.
- Piecewise-motion composer: executes validated segments and continuity rules.
- Projectile capability: creates x/y component requests, shares time, recombines vector outputs.
- Circular-motion capability: vector/radial/tangential model.
- Variable-acceleration capability: integration or numerical ODE.
- Motion-graph capability: parses/validates graph evidence and computes slope/area-derived quantities.

The Subject Engine remains Physics. These are capabilities/model adapters, not topic-specific engines.

## 9. D01 implications and unresolved decisions

This batch narrows model scope but does not resolve numeric endpoints.

Still required:
- curriculum profile(s) for Class 9–10 SSC 2027 and HSC;
- reviewed textbook example corpus from official PDF pages;
- owner decision on initial release scope (strict 1D only vs vertical free-fall adapter);
- unit conversion allowlist and exact conversion evidence;
- field-specific magnitude/resource thresholds measured on target runtime;
- numerical stability/oracle acceptance;
- teacher review of simplified textbook assumptions.

**D01 remains OPEN.** The current 1D model boundary is now evidence-supported, but its numerical endpoints and owner-approved release envelope remain unset.

## 10. Next research sequence

1. Reconcile the official 2026–2027 textbook PDF and verify every extracted example's printed/PDF page.
2. Build a source-tagged corpus schema and classify all worked examples by geometry, acceleration profile, units, signs, assumptions and result types.
3. Derive exact interval semantics for reversal, piecewise motion and average-speed support.
4. Formalize the free-fall adapter assumptions, including local g and height envelope.
5. Derive the numeric-domain/resource profile only after the owner approves the first capability and curriculum scope.

**Audit statement:** research/documentation only. No code, tests, dependencies, database, merge or deployment changed.
