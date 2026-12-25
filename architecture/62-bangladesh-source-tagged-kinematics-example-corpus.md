# 62 — Bangladesh Source-Tagged Kinematics Example Corpus

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 59 — source-tagged curriculum example corpus  
**Document ID:** MINDLOOM-BD-KINEMATICS-CORPUS-062  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — corpus candidates only; not a gold test set  
**Parent documents:** 00, 33, 40, 46, 50, 53, 54, 59, 60, 61  
**Repository:** boni321th-cyber/MindLoom-user  
**Branch:** docs/mindloom-architecture-plan  
**Change type:** Documentation only. No application code, tests, dependencies, database, merge or deployment changed.

---

## 0. Executive result

This batch assembles a first source-tagged Bangladesh kinematics corpus from:
- the NCTB-published Class 9–10 Physics textbook (2018 school-year copy);
- the current secondary transcription of the NCTB Motion chapter;
- Bangladesh Open University's HSC Physics 1st Paper, Unit 2;
- NIST exact unit-conversion tables.

The corpus contains examples of:
- one-dimensional constant acceleration;
- unit conversion;
- stopping/deceleration;
- high-magnitude idealized impact;
- vertical free fall;
- variable-gravity model limits;
- graph-derived motion;
- piecewise acceleration;
- 2D projectile motion;
- circular/angular motion;
- scientific notation and unit parsing.

**Important:** these are research fixtures, not a production gold set. Textbook arithmetic inconsistencies, OCR conflicts, rounded intermediate values, and curriculum approximations are explicitly flagged. Each example needs page-image review and independent oracle calculations before it becomes a release test.

## 1. Source register

### R1 — NCTB-published Class 9–10 Physics textbook, prescribed from 2018

- Hosted PDF copy: https://www.sohopathi.com/wp-content/uploads/2018/07/Secondary-2018-Class-910-Physics-Class-9-10-BV-PDF-Web-.pdf
- Publisher identified in book: National Curriculum and Textbook Board, Bangladesh.
- First edition September 2012; revised edition September 2017; prescribed from academic year 2018.
- Relevant extracted ranges:
  - unit symbol and formatting rules: lines 405–420;
  - 60 km/hour and 60 miles/hour examples: lines 1218–1278;
  - 1.5 km/s and 10 cm stopping example: lines 1280–1295;
  - vertical throw and orbital-speed model limit: lines 1344–1390;
  - distance-time table and graph: lines 1408–1487;
  - exercise table: lines 1768–1779.
- Limitation: the copy is hosted outside the NCTB domain and extracted text may contain OCR errors. It is a copy of an NCTB-published textbook, not an official NCTB-hosted file.

### R2 — Current NCTB Motion chapter transcription

- URL: https://zntext.com/learn/nctb/c9-10/physics/ch02
- Identifies NCTB Class 9–10 Physics, printed pages 32–61, updated 9 October 2026.
- Claims to reproduce exact printed textbook text.
- Relevant examples include the 60 mph/5-minute example and the bus braking problem on printed page 61.
- Limitation: secondary transcription; not a verified official PDF page image.

### R3 — Bangladesh Open University HSC Physics 1st Paper, Unit 2

- URL: https://www.ebookbou.edu.bd/Books/Text/OS/HSC/hsc_1871/Unit-02.pdf
- Relevant source ranges:
  - projectile examples: lines 2517–2556;
  - aircraft release at 5 km and 300 m/s: lines 2585–2631;
  - roof projectile: lines 2632–2687;
  - angular unit choices: lines 3155–3177;
  - 45 rotations/min and 40 cm radius: lines 3302–3345;
  - scientific notation/angular acceleration examples: lines 3373–3378.
- Reliability: official Bangladesh Open University learning resource.

### R4 — NIST Handbook 133 (2026), Appendix E

- URL: https://www.nist.gov/system/files/documents/2025/12/23/2026_NIST_HB133_AppendixE-20251222.pdf
- Relevant facts:
  - international mile = 1.609344 km exactly;
  - international foot = 0.3048 m exactly;
  - NIST explains that exact conversion factors should be retained through calculations and rounding should occur at the end.
- Use: canonical conversion evidence, separate from a textbook's approximate value.

## 2. Corpus schema proposal

Each future corpus fixture should store:

- fixture_id;
- source_id;
- source_edition;
- printed_page;
- PDF_page;
- source_text_span;
- raw_question_text;
- raw_numeric_tokens;
- raw_unit_tokens;
- semantic_field_mapping;
- exact_decimal_or_rational_inputs;
- canonical_SI_inputs;
- model_class;
- model_assumptions;
- exact_reference_outputs;
- textbook_reported_outputs;
- expected_display_precision;
- source_discrepancy_flags;
- oracle_method;
- teacher_review_status;
- evidence_status;
- corpus_version.

Do not store only normalized numeric values. Keep raw lexemes and source spans so a future parser can be evaluated without losing the original notation.

## 3. NCTB Class 9–10 examples

### NCTB-01 — Car from rest, 60 km/hour after one minute

**Source:** R1, printed page 47; R2, Motion chapter, worked example.

Raw source quantities:
- initial velocity: 0;
- final velocity: 60 km/hour;
- elapsed time: 1 minute = 60 seconds.

Exact conversion:
- 60 km/h × 5/18 = 50/3 m/s = 16.666… m/s.

Derived:
- acceleration = (50/3)/60 = 5/18 m/s² = 0.277777… m/s².
- textbook displays 16.67 m/s and 0.278 m/s².

Model:
- 1D straight-line constant acceleration from rest.

Disposition:
- current 1D capability is mathematically appropriate after exact unit conversion and an explicit uniform-acceleration assumption.
- preserve textbook rounding separately from exact reference value.

Evidence:
- source text and arithmetic agree to the displayed precision.

### NCTB-02 — Car at 60 miles/hour stops in five minutes

**Source:** R1, printed page 47; R2, current Motion transcription.

Raw quantities:
- initial speed: 60 miles/hour;
- final speed: 0;
- elapsed time: 5 minutes = 300 seconds.

Canonical international-mile conversion:
- 60 mi/h × 1397/3125 = 26.8224 m/s.

If the textbook's stated approximation 1 mile = 1.6 km is used:
- 60 × 1600/3600 = 26.666… m/s.

Textbook displays 26.8 m/s and −0.089 m/s².

Exact acceleration using international mile:
- −26.8224/300 = −0.089408 m/s².

Acceleration using 1600 m per mile:
- −26.666…/300 = −0.088888… m/s².

Flags:
- textbook's stated 1.6 km/1600 m approximation does not produce its reported 26.8 m/s;
- the reported 26.8 m/s agrees with exact international mile conversion;
- the extracted 2018 PDF text reads 60 s in the denominator, while the 2026 transcription reads 300 s. The question states 5 minutes, and −0.089 corresponds to 300 s. Page-image review is required before using the denominator as a gold fixture.

Disposition:
- 1D constant-deceleration model is appropriate;
- unit-conversion and source-text discrepancy prevent this from being a gold fixture yet.

### NCTB-03 — Object at 1.5 km/s penetrates 10 cm

**Source:** R1, printed page 48; R2, Motion transcription.

Raw quantities:
- initial velocity: 1.5 km/s = 1500 m/s;
- final velocity: 0;
- penetration distance: 10 cm = 0.1 m.

Using v² = u² + 2as:
- a = −u²/(2s);
- a = −1500²/(0.2);
- a = −11,250,000 m/s².

Textbook reports deceleration magnitude 11,250,000 m/s².

Model:
- 1D constant-deceleration idealization.

Disposition:
- mathematically in scope if the uniform-deceleration assumption is explicit;
- not a real material-impact force model;
- high magnitude must not be rejected solely by an arbitrary school-value cap; domain/resource bounds require separate approval.

### NCTB-04 — Vertical throw at 150 km/hour

**Source:** R1, printed page 50; R2, Motion transcription.

Raw quantities:
- initial upward speed: 150 km/hour;
- local gravitational acceleration: 9.8 m/s² downward;
- asked maximum height.

Exact conversion:
- 150 km/h × 5/18 = 125/3 m/s = 41.666… m/s.

Exact idealized maximum height:
- h = u²/(2g);
- h ≈ 88.5771 m.

Textbook first rounds u to 41.67 m/s, then obtains about 88.59 m.

Model:
- vertical free-fall/throw adapter;
- constant local g;
- negligible air resistance;
- upward-positive axis;
- at the top, final vertical velocity is zero.

Disposition:
- do not route directly as a generic one-axis request without free-fall assumptions;
- preserve textbook intermediate rounding as a separate reproduction mode.

### NCTB-05 — 10 km/s orbital-speed / constant-g model limit

**Source:** R1, printed page 50; R2, Motion transcription.

Raw quantity:
- initial upward speed: 10 km/s = 10,000 m/s;
- textbook applies constant g = 9.8 m/s².

Constant-g calculation:
- h = u²/(2g) ≈ 5,102,040.8 m ≈ 5,102 km.

The textbook explicitly says this result is not correct at large altitude because gravitational acceleration decreases with distance from Earth.

Model:
- variable-gravity / gravitation / orbital dynamics.

Disposition:
- use as a model-boundary rejection/routing fixture;
- current constant-a/free-fall handler must not return the 5,102 km result as physically verified.

### NCTB-06 — Distance-time table and graph

**Source:** R1, extracted lines 1408–1415 and graph description lines 1475–1487; current transcription R2.

Data:
- time (s): 0, 1, 2, 3, 4, 5;
- position/distance (m): 0, 1, 4, 9, 16, 25.

The table follows s = t² for this positive-direction example.

Derived model:
- u = 0;
- s = ½at²;
- a = 2 m/s²;
- v(5 s) = 10 m/s.

Model:
- graph/table interpretation followed by 1D constant-acceleration reasoning.

Disposition:
- graph extraction is a separate input capability;
- once the tabulated points and units are verified, the derived motion can be passed to the 1D kernel.

### NCTB-07 — Bus braking before a bus stand

**Source:** R2, printed page 61, current NCTB Motion transcription.

Raw quantities:
- bus starts from rest;
- first-phase acceleration: 0.05 m/s²;
- bus stand distance from start: 4.3 km = 4300 m;
- braking begins 300 m before the stand;
- time to stop after braking: 28 s.

Phase 1:
- distance before braking = 4300 − 300 = 4000 m.
- u₁ = 0, a₁ = 0.05 m/s².
- 4000 = ½ × 0.05 × t₁².
- t₁ = 400 s.
- v₁ = 0.05 × 400 = 20 m/s.

Phase 2:
- u₂ = 20 m/s;
- v₂ = 0;
- t₂ = 28 s.
- a₂ = (0 − 20)/28 = −5/7 ≈ −0.7142857 m/s².
- braking distance = (20 + 0)/2 × 28 = 280 m.

Safety margin:
- brake starts 300 m from the bus stand;
- bus stops after 280 m;
- remaining distance = 20 m.

Model:
- piecewise constant acceleration, two segments;
- position and velocity continuous at the phase boundary;
- acceleration changes at braking start.

Disposition:
- this is a high-value acceptance fixture for the future piecewise-motion composer;
- the current single-interval 1D handler cannot model the entire event with one acceleration.

### NCTB-08 — Second distance-time dataset

**Source:** R1, extracted lines 1419–1426.

Data:
- time (s): 0, 2, 4, 6, 8, 10;
- distance (m): 0, 6, 24, 54, 96, 150.

This follows s = 1.5t²:
- u = 0;
- a = 3 m/s²;
- v(10 s) = 30 m/s.

Model:
- table/graph-derived constant acceleration.

Disposition:
- useful independent dataset after printed page and graph are reviewed.

## 4. Bangladesh Open University HSC examples

### BOU-01 — Football at 40 m/s, 30 degrees, after 2 seconds

**Source:** R3, lines 2517–2556.

Raw quantities:
- initial speed: 40 m/s;
- launch angle: 30°;
- elapsed time: 2 s;
- ax = 0;
- ay = −9.8 m/s².

Components:
- vx = 40 cos 30° ≈ 34.6410 m/s.
- vy = 40 sin 30° − 9.8×2 = 0.4 m/s.
- speed magnitude ≈ 34.6433 m/s.

Model:
- 2D projectile, no air resistance, constant g.

Disposition:
- separate projectile capability; may internally reuse two 1D components;
- cannot be executed as one scalar 1D request.

### BOU-02 — Object released from aircraft at 5 km altitude

**Source:** R3, lines 2585–2631.

Raw quantities:
- altitude: 5 km = 5000 m;
- horizontal speed: 300 m/s;
- g = 9.8 m/s².

Textbook:
- t = √(2×5000/9.8) ≈ 31.94 s;
- x = 300×31.94 = 9582 m = 9.582 km.

Higher-precision calculation:
- t ≈ 31.9438 s;
- x ≈ 9583.15 m.

The difference is due to intermediate rounding of time.

Model:
- 2D projectile/falling-body components;
- constant-g and no-drag approximation.

Disposition:
- separate projectile capability;
- preserve source rounding path separately from exact reference.

### BOU-03 — Projectile lands on a roof 20 m away and 5 m high

**Source:** R3, lines 2632–2687.

Raw quantities:
- horizontal distance: 20 m;
- vertical displacement: 5 m;
- launch angle: 30°;
- g = 9.8 m/s².

Textbook result:
- v₀² ≈ 399.16;
- v₀ ≈ 19.97 m/s ≈ 20 m/s.

Model:
- 2D projectile, no air resistance.

Disposition:
- projectile capability; not current 1D handler.

### BOU-04 — Circular track, radius 8 m, speed 50 km/h

**Source:** R3, circular-motion example around lines 3081–3123.

Exact speed conversion:
- 50 km/h × 5/18 = 125/9 ≈ 13.8889 m/s.

Angular speed:
- ω = v/r = (125/9)/8 = 125/72 ≈ 1.73611 rad/s.
- Textbook reports approximately 1.74 rad/s.

Model:
- circular/angular motion.

Disposition:
- separate circular-motion capability; the scalar 1D handler is out of scope.

### BOU-05 — 45 rotations/minute, radius 40 cm

**Source:** R3, lines 3302–3345.

Raw quantities:
- 45 revolutions per minute;
- radius: 40 cm = 0.4 m;
- textbook uses π ≈ 3.14.

Textbook:
- ω = 2π×45/60 ≈ 4.71 rad/s using π=3.14;
- a_c = ω²r ≈ 8.87 m/s².

Using exact π:
- ω = 1.5π ≈ 4.712389 rad/s;
- a_c ≈ 8.882644 m/s², which rounds to 8.88 m/s² at three significant figures.

Model:
- circular motion with centripetal acceleration.

Disposition:
- keep textbook approximation π=3.14 as a source-specific reproduction profile;
- exact reference should use a high-precision π oracle and show the rounding difference.

### BOU-06 — Electron orbit / scientific notation

**Source:** R3, lines 3373–3378.

Raw quantities:
- radius: 5.2×10⁻¹¹ m;
- speed: 2.20×10⁶ m/s.

Centripetal acceleration:
- a = v²/r;
- a ≈ 9.3076923×10²² m/s²;
- textbook option displays 9.31×10²² m/s².

Model:
- circular motion and scientific notation.

Disposition:
- useful high-magnitude numerical and exponent-token fixture;
- significant-figure policy needs teacher review because input precision is not uniform.

### BOU-07 — Average speed, 5 m/s for one minute

**Source:** R3, lines 1365–1377.

Raw quantities:
- average speed: 5 m/s;
- time: 1 minute = 60 s.

Distance:
- 5×60 = 300 m = 0.3 km.

Model:
- constant average speed / scalar distance.

Disposition:
- parser must recognize m s⁻¹ even if OCR collapses whitespace to ms⁻¹;
- do not confuse this with inverse milliseconds.

## 5. Cross-example model coverage

| Model class | Corpus examples | Current 1D capability |
|---|---|---|
| 1D constant acceleration | NCTB-01, NCTB-06, NCTB-08, BOU-07 | In scope after validated units/input |
| 1D constant deceleration | NCTB-02, NCTB-03 | In scope as idealized constant-a intervals; source caveats |
| Vertical free fall | NCTB-04 | Conditional adapter required |
| Variable gravity | NCTB-05 | Out of scope; route to gravitation/orbital model |
| Piecewise acceleration | NCTB-07 | Out of scope for single interval; future segment composer |
| 2D projectile | BOU-01, BOU-02, BOU-03 | Out of scope; separate capability |
| Circular/angular motion | BOU-04, BOU-05, BOU-06 | Out of scope; separate capability |
| Graph/table interpretation | NCTB-06, NCTB-08 | Separate input/evidence capability |

## 6. Source-quality and discrepancy flags

### DQ-01 — Mile conversion mismatch
- Source states 1 mile = 1.6 km = 1600 m.
- Source reports 60 miles/hour = 26.8 m/s.
- Exact international mile gives 26.8224 m/s; written approximation gives 26.666… m/s.
- Status: CONFIRMED arithmetic inconsistency in extracted source text.
- Gold-fixture status: BLOCKED until source page image and intended approximation are reviewed.

### DQ-02 — Five-minute denominator OCR conflict
- Question: 5 minutes.
- 2018 PDF extracted text: denominator appears as 60 s.
- 2026 transcription: denominator is 300 s.
- Reported acceleration −0.089 m/s² matches 300 s.
- Status: likely OCR/text extraction issue, but not visually confirmed.
- Gold-fixture status: BLOCKED pending official page image.

### DQ-03 — π approximation in circular-motion example
- BOU uses π=3.14.
- Source result: 8.87 m/s².
- Exact π yields approximately 8.88 m/s² at three significant figures.
- Status: explicit approximation, not necessarily an error.
- Gold-fixture status: maintain two answer modes: textbook approximation and exact reference.

### DQ-04 — Intermediate rounding in projectile example
- BOU rounds t to 31.94 s before multiplying by 300 m/s.
- Textbook result 9582 m; higher precision gives about 9583.15 m.
- Status: source-specific rounding path.
- Gold-fixture status: preserve both source answer and exact answer with a rounding policy.

### DQ-05 — Significant-figure policy
- Several textbook examples report more digits than the least precise input would normally justify.
- The corpus must distinguish numerical accuracy from school-level display convention.
- Status: requires curriculum/teacher decision; do not silently impose one significant-figure policy.

### DQ-06 — Distance/displacement terminology
- The NCTB text sometimes uses “distance travelled” and s in signed kinematic equations.
- For motion with no reversal, distance and displacement magnitudes coincide.
- For a reversal, the equation s = ut + ½at² gives signed displacement, not total path distance.
- Status: semantic guard required in MindLoom teaching and output schema.

## 7. Recommended corpus record states

Each fixture should carry one of:
- SOURCE_TEXT_VERIFIED;
- SOURCE_PAGE_IMAGE_VERIFIED;
- SECONDARY_TRANSCRIPTION_ONLY;
- SOURCE_ARITHMETIC_DISCREPANCY;
- OCR_CONFLICT;
- CURRICULUM_APPROXIMATION;
- EXACT_ORACLE_VERIFIED;
- TEACHER_REVIEWED;
- GOLD_FIXTURE_APPROVED.

A fixture must not be promoted to GOLD_FIXTURE_APPROVED merely because a calculator reproduces the textbook answer. It requires:
- page-level source verification;
- exact input/unit parsing;
- independent mathematical oracle;
- explicit model assumptions;
- precision/rounding policy;
- teacher review for curriculum wording.

## 8. Recommendation

1. Use this corpus as a research map, not a production test set.
2. Preserve both source answer and exact oracle answer when the textbook rounds or approximates.
3. Do not use the mile example as a gold unit-conversion fixture until the source discrepancy is resolved.
4. Use the bus problem as a high-value piecewise-motion acceptance scenario.
5. Use the orbital-speed example to test model-boundary rejection.
6. Use the projectile/circular examples to test capability routing, not the current 1D handler.
7. Use the BOU notation as source evidence for m s⁻¹, km h⁻¹ and rad s⁻¹ aliases.
8. Keep distance, displacement, average speed and average velocity distinct.
9. Keep textbook approximation mode separate from exact mathematical verification.
10. Do not implement or add tests until the source corpus and owner decisions are approved.

**D01 and D04 remain OPEN.** This batch creates a curriculum-grounded corpus outline and identifies source-quality flags; it does not approve numeric limits, unit conversions or release tests.

## 9. Next research sequence

1. Verify the official 2026–2027 textbook PDF and page images for all candidate examples.
2. Formalize the source-tagged corpus schema and exact-oracle metadata.
3. Define curriculum rounding/significant-figure profiles separately from arithmetic correctness.
4. Derive teacher-reviewed semantic distinctions for distance/displacement and speed/velocity.
5. Convert the bus problem into a piecewise-model specification and adversarial acceptance matrix.
6. Reconcile the corpus with D01/D04 owner decision briefs.

**Audit statement:** research/documentation only. No code, tests, dependencies, database, merge or deployment changed.
