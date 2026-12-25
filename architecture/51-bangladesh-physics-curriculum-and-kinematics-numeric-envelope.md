# 51 — Bangladesh Physics Curriculum & Kinematics Numeric-Envelope Research

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 48 — D01 curriculum and worked-example evidence  
**Document ID:** MINDLOOM-KINEMATICS-CURRICULUM-051  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — source reconciliation; no numeric bounds or curriculum profile approved  
**Parent documents:** 00, 46, 49, 50  
**Repository:** boni321th-cyber/MindLoom-user  
**Branch:** docs/mindloom-architecture-plan  
**Change type:** Documentation only. No application code, tests, dependencies, database, merge or deployment changed.

---

## 0. Executive result

The Bangladesh curriculum evidence confirms that a single label such as “school Physics” is too coarse for a safe numeric profile.

At least three distinct educational contexts must be kept separate:

1. **Secondary Class 9–10 Physics:** the 2026 SSC cohort has a revised/rearranged syllabus under the National Curriculum 2022; its motion outcomes include speed/velocity, acceleration, equations of motion, free fall and graphs.
2. **HSC Physics:** the 2026 regular HSC examination is officially designated for the full NCTB syllabus, while irregular/improvement candidates use the previously rearranged 2025 syllabus. HSC motion content is broader and includes calculus concepts, motion graphs, projectile motion, falling bodies and circular motion.
3. **Capability/model scope:** MindLoom's current vertical slice is one-dimensional constant-acceleration linear kinematics. It must not accept a projectile, circular-orbit or variable-gravity problem merely by widening numeric bounds.

The inspected Class 9–10 textbook chapter contains examples with:
- 60 km/h and 1 minute;
- 60 miles/hour and 5 minutes;
- 1.5 km/s projectile/bullet speed and a derived deceleration of 11,250,000 m/s²;
- 150 km/h vertical throw;
- a 10 km/s orbital-speed discussion that explicitly warns against extending constant near-Earth gravity to large altitude.

The HSC Open School Physics 1st Paper examples include 40 m/s at 30 degrees, 5 km altitude, and 300 m/s horizontal aircraft speed. These are observed curriculum/textbook examples, not statistical distributions and not proposed min/max endpoints.

**Main conclusion:** a school-level numeric maximum such as 100 m/s or 1,000 m/s would exclude examples appearing in the inspected Class 9–10 textbook. However, accepting all these values in the current one-dimensional handler would be equally wrong because some belong to projectile or orbital/gravity models. The profile must be keyed by curriculum version AND capability/model scope.

## 1. Current curriculum and cohort evidence

### R1 — Official NCTB/education-board 2026 SSC notice

- URL: https://file-khulna.portal.gov.bd/uploads/bc3bbd2f-c389-479b-b44b-605121db832b/677/a0c/b83/677a0cb8302e6056127751.pdf
- Issuer: Directorate of Secondary and Higher Education, Bangladesh.
- Date: 5 October 2025.
- Findings:
  - The 2026 SSC/equivalent examination syllabus was rearranged for the 2025 academic-year Class 10 cohort.
  - The revised Class 9–10 subject structure and evaluation guidance under National Curriculum 2022 was to apply from the 2025 academic year.
  - The notice explicitly distinguishes examination syllabus from ongoing teaching structure.
- Implication: a learner's exam cohort, academic year and current syllabus must be recorded; do not infer curriculum from grade label alone.

### R2 — 2026 SSC Physics revised syllabus (official education-board-hosted NCTB attachment)

- URL: https://bmeb.gov.bd/sites/default/files/files/bmeb.portal.gov.bd/notices/4eb58090_04bb_44f8_8091_a5ed4bd72c76/-%20%E0%A7%A8%E0%A০২৬%20%E0%A6%B8%E0%A6%BE%E0%A6%B2%E0%A7%87%E0%A6%B0%20%E0%A6%8F%E0%A6%B8%E0%A6%8F%E0%A6%B8%E0%A6%B8%E0%A6%B8%E0%A6%BF%20%E0%A6%93%20%E0%A6%B8%E0%A6%AE%E0%A6%AE%E0%A6%BE%E0%A6%A8%20%E0%A6%AA%E0%A6%B0%E0%A7%80%E0%A6%95%E0%A7%8D%E0%A6%B7%E0%A6%BE%E0%A6%B0%20%E0%A6%9C%E0%A6%A8%E0%A7%8D%E0%A6%AF%20%E0%A6%AA%E0%A7%81%E0%A6%A8%E0%A6%B0%E0%A7%8D%E0%A6%AC%E0%A6%BF%E0%A6%A8%E0%A7%8D%E0%A6%AF%E0%A6%BE%E0%A6%95%E0%A7%83%E0%A6%A4%20%E0%A6%AA%E0%A6%BE%E0%A6%A0%E0%A্যসূচি%20%28%E0%Aসংযুক্তিসহ%29--.pdf
- Relevant pages/lines in retrieved source: physics section starts around source lines 2206–2213; Measurement and Motion chapter rows at lines 2224–2337.
- Findings:
  - Physics code 136, total 100 marks; theory 75 (written 50 + MCQ 25) and practical 25.
  - Measurement learning outcomes include units, prefixes, dimensions, scientific notation, measurement accuracy/error.
  - Motion outcomes include rest/motion, scalar/vector, relationships among motion quantities, free fall and motion graphs.
  - The listed motion content includes distance/displacement, speed/velocity, acceleration, equations of motion and falling-body laws.
- Implication: measurement/notation and the motion capability are explicit curriculum content; free-fall and graph interpretation should not be silently conflated with the first 1D constant-acceleration handler unless its model covers them.

### R3 — 2025 Class 9–10 subject framework under National Curriculum 2022

- URL: https://file-mymensingh.portal.gov.bd/uploads/0a44928f-7881-4ac0-99ef-9ba1ec8bf079/677/b73/61c/677b7361c4087086748875.pdf
- Findings: Physics is listed as a compulsory subject for the Science stream, with 100 marks and three weekly periods, and practical plus written assessment. Humanities and Business streams have a general Science subject instead of the separate Physics subject.
- Implication: the phrase “Bangladesh Class 9–10 learner” does not guarantee that the learner follows the separate Physics syllabus. Store stream/subject profile where relevant.

### R4 — Official NCTB 2026 HSC examination notice

- URL: https://rajshahiboard.gov.bd/wp-content/uploads/2025/12/%E0%A7%A8%E0%A০২৬-%E0%A6%B8%E0%A6%BE%E0%A6%B2%E0%A7%87%E0%A6%B0-%E0%A6%8F%E0%A6%87%E0%A6%9A%E0%A6%8F%E0%A6%B8%E0%A6%B8%E0%A6%BF-%E0%A6%AA%E0%A6%B0%E0%A7%80%E0%A6%95%E0%A7%8D%E0%A6%B7%E0%A6%BE%E0%A6%B0-%E0%A6%AA%E0%A6%BE%E0%Aঠ্যসূচি-%E0%A6%B8%E0%A6%82%E0%A6%95%E0%A7%8D%E0%A6%B0%E0%A6%BE%E0%A6%A8%E0%A୍ତ.pdf
- Issuer: Rajshahi Education Board, reproducing NCTB's 4 December 2025 memorandum.
- Findings:
  - Regular 2026 HSC/equivalent examinations are to use the full NCTB-prescribed syllabus, full time and full marks.
  - Irregular/improvement candidates use the rearranged 2025 syllabus.
- Implication: even within one exam year, regular and irregular candidates can have different curriculum profiles.

### R5 — NCTB Class 9–10 Physics textbook 2026 edition link and chapter guide

- Official Google Drive download link surfaced from the textbook guide: https://drive.google.com/file/d/13P5E08HcNbpALj8-aC-RUCy0d3iwodet/view?usp=sharing
- Guide page: https://rehmanahmad.com/textbooks/bangladesh/class-9/physics/
- The guide identifies the NCTB 2026 academic-year edition and the Motion chapter as pages 32–61.
- Chapter text mirror: https://zntext.com/learn/nctb/c9-10/physics/ch02
- Evidence limitation: the numeric examples below were extracted from a secondary online transcription identifying itself as the exact printed textbook text. The official Drive file was identified, but its full PDF content was not independently extracted in this research batch. Before using individual examples as formal gold fixtures, compare them against the official PDF pages.

### R6 — Bangladesh Open University HSC Physics 1st Paper, Unit 2

- URL: https://www.ebookbou.edu.bd/Books/Text/OS/HSC/hsc_1871/Unit-02.pdf
- Issuer/host: Bangladesh Open University.
- Scope: HSC Open School learning material; useful regional educational evidence, but not the sole authoritative NCTB syllabus.
- Findings: unit covers reference frames, kinematics quantities, motion graphs, equations of motion, vector form, falling bodies, projectile motion and circular motion.

## 2. Observed Class 9–10 textbook numerical examples

The following are observed examples in the secondary textbook transcription, not a statistical input distribution.

| Example | Values observed | Model implication |
|---|---|---|
| Car accelerating from rest | 60 km/h after 1 minute; converted to 16.67 m/s; acceleration 0.278 m/s² | Ordinary constant-acceleration example |
| Car coasting to stop | 60 miles/hour; 5 minutes; acceleration −0.089 m/s² | Non-SI input and negative acceleration; sign/axis semantics matter |
| Bullet stopping in wall | 1.5 km/s; penetration 10 cm; derived deceleration 11,250,000 m/s² | High speed and very high acceleration occur in the textbook; a small school-only acceleration cap would reject it |
| Vertical throw | 150 km/h converted to 41.67 m/s; g = 9.8 m/s²; maximum height 88.59 m | Vertical 1D constant-g segment, but sign convention and turning point need care |
| Orbital-speed discussion | 10 km/s; calculation using constant g yields an implausible extension to 5,102 km altitude; text explains g changes with altitude | Explicit model-limit lesson: do not accept solely by magnitude; detect invalid model assumptions |

Source locations in the extracted chapter:
- Car accelerating from rest: printed page 47; source lines 396–409.
- Coasting car and bullet: printed page 48; source lines 412–441.
- 150 km/h vertical throw and 10 km/s orbital-speed discussion: printed page 50; source lines 459–486.
- Bus problem: 0.05 m/s², 300 m remaining distance, 28 s stopping time and 4.3 km route distance; source lines 741–750.

### 2.1 What these examples do and do not prove

They prove that:
- a narrow “normal car speed” upper bound is not faithful to the printed examples;
- non-SI units appear in the book and are converted to SI;
- negative acceleration is used;
- very large derived acceleration values can appear in textbook calculations;
- the textbook explicitly teaches that a mathematical result can fail when the physical model's assumptions are extrapolated too far.

They do not prove:
- that every learner is expected to solve every advanced example in the same grade;
- that the values form a statistically representative distribution;
- that the bullet example's simplified constant-deceleration model should be treated as a realistic material-impact model;
- that all such examples belong to MindLoom's current linear_kinematics capability.

## 3. Observed HSC examples and capability boundaries

The Bangladesh Open University HSC Physics 1st Paper examples include:

| Example | Values observed | Scope |
|---|---|---|
| Kicked football | 40 m/s, 30° launch angle, 2 s; component calculation and resultant speed | Two-dimensional projectile motion |
| Aircraft dropping object | 5 km altitude, 300 m/s horizontal speed; fall time 31.94 s and horizontal range 9.582 km | Projectile/falling-body model |
| Ball reaching a roof | 20 m horizontal distance, 5 m height, 30°; inferred launch speed about 20 m/s | Inverse projectile calculation |
| Car on circular track | radius 8 m, speed 50 km/h; angular velocity 1.74 rad/s | Circular motion |

These examples demonstrate that HSC scope is materially broader than one-dimensional constant-acceleration kinematics.

The NCTB 2022 HSC curriculum copy inspected in this research describes kinematics learning outcomes including differentiation/integration concepts, position-time and velocity-time graphs, projectile motion, falling bodies and uniform circular motion. The 2026 official examination notice confirms full syllabus for regular candidates, but does not itself enumerate each physics learning outcome.

## 4. Curriculum-profile implications

### 4.1 Do not use one country/grade label

A curriculum profile should include at least:
- country/authority;
- curriculum version;
- academic year and examination cohort;
- grade/class;
- stream/subject;
- regular vs irregular/improvement candidate where examination scope differs;
- textbook edition/revision;
- assessment syllabus version;
- source provenance and effective date.

### 4.2 Keep curriculum profile separate from capability/model profile

The curriculum tells MindLoom what the learner is expected to study. The capability profile tells the runtime what mathematical/physical model it can execute safely.

Proposed separation:

| Profile | Example identifier | Responsibility |
|---|---|---|
| Curriculum | BD_NCTB_SSC_2026_REGULAR | Curriculum outcomes and exam scope |
| Textbook | BD_NCTB_PHYSICS_9_10_2026 | Textbook chapter/example provenance |
| Capability model | PHYSICS_LINEAR_CONSTANT_ACCELERATION_1D_V1 | Mathematical assumptions and supported inputs |
| Verification policy | KINEMATICS_ORACLE_POLICY_V1 | Oracle, error and release evidence |

These are illustrative identifiers only; no schema is approved.

### 4.3 Route by model, not by numeric magnitude alone

- A 1.5 km/s value can be valid in a textbook calculation under a simplified constant-deceleration model, but the problem's physical assumptions still require review.
- A 10 km/s orbital-speed question cannot be answered safely by the near-Earth constant-g model over thousands of kilometres.
- A 300 m/s horizontal component and 5 km altitude belong to projectile/falling-body modelling, not the current 1D linear slice.
- A negative acceleration can be valid when axis direction is explicit; it is not automatically synonymous with slowing down.

The Global Core must route an unsupported model to another implemented capability or return a scoped limitation. It must not silently widen a handler's scope.

## 5. Evidence-backed numeric envelope — what can be stated now

### 5.1 Observed lower/upper examples are not policy endpoints

For the inspected textbook examples:
- observed initial/launch speed examples include 16.67 m/s, 26.8 m/s, 41.67 m/s, 1,500 m/s, 10,000 m/s and 300 m/s in the HSC Open School resource;
- observed acceleration examples include 0.05 m/s², 0.278 m/s², −0.089 m/s², 9.8 m/s² and 11,250,000 m/s²;
- observed times include 1 minute, 5 minutes, 28 seconds and 2 seconds;
- observed distances/heights include 0.1 m, 300 m, 4.3 km and 5 km.

These values must not be turned into a single minimum or maximum:
- the sources cover different grade levels, curricula, editions and models;
- some values are components, some are derived outputs, and some are illustrative boundary/model-limit examples;
- the current handler's model is narrower than the full curriculum.

### 5.2 Safe decisions supported by the evidence

1. Do not cap school-level velocity at 100 m/s without excluding a printed textbook example.
2. Do not cap acceleration at 10^3 or 10^4 m/s² without excluding the textbook's bullet calculation.
3. Do not accept arbitrary 10 km/s orbital questions under a constant-g model simply because the input is finite.
4. Do not infer the model from magnitude; use question semantics, units, field mapping and capability routing.
5. Keep time, velocity and acceleration limits separate.
6. For any profile, distinguish “outside curriculum scope” from “physically impossible” and “computationally unsafe”.

## 6. Recommended next policy structure

The D01 profile should become a two-key decision:
- curriculum/learner scope profile;
- capability/model scope profile.

The numeric policy should be versioned per capability/model and include:
- per-quantity domain bounds with source;
- allowed units and exact conversion factors;
- sign/axis preconditions;
- model assumptions and valid spatial/temporal domain;
- lexical/resource caps;
- representation and arithmetic policy;
- numerical result-quality and oracle policy;
- explicit out-of-profile behavior.

A textbook example is evidence that a value may occur in learning material; it is not sufficient evidence that the current handler can safely calculate it.

## 7. Remaining questions and evidence gaps

- The official 2026 textbook PDF was linked but not fully parsed/compared page by page in this batch.
- The exact 2027 Class 9–10 curriculum and assessment transition need a fresh official NCTB notice before the next academic-year profile is frozen.
- The 2026 SSC cohort has a rearranged syllabus; do not assume it matches the 2026 textbook's full chapter coverage.
- The 2026 regular HSC cohort uses full syllabus; irregular/improvement candidates use a different syllabus.
- BOU HSC examples are valuable regional education evidence, but must not be silently represented as exact NCTB textbook examples.
- No teacher/domain expert has reviewed whether the bullet and orbital examples should be in the first learner-facing capability's accepted problem set.
- No learner input distribution, runtime benchmark or numeric endpoint was measured.

## 8. Recommendation

Do not finalize numeric bounds yet. First approve the curriculum target(s) and supported capability/model set.

For the first implementation candidate:
1. Keep the current linear kinematics handler strictly one-dimensional and constant-acceleration.
2. Build a curriculum-aware evaluation corpus from verified textbook pages, with source edition/page and model tags.
3. Include high-magnitude textbook examples as tests of routing/model boundaries, not automatically as accepted linear-handler fixtures.
4. Use the textbook's model-limit examples to test whether MindLoom explains when a formula's assumptions stop applying.
5. Set per-field numeric bounds only after domain review and target-runtime measurement.
6. Support future projectile/falling-body/circular-motion capabilities separately; do not turn one handler into a topic-specific collection.

**D01 remains OPEN.** This batch materially narrows curriculum context and establishes observed example magnitudes, but does not approve physical endpoints, lexical budgets or implementation.

## 9. Next research sequence

1. Retrieve and compare the full official 2026 Class 9–10 Physics PDF against the online transcription; capture exact page references for all motion numerical examples.
2. Inspect the complete 2026 SSC rearranged Physics syllabus and the current 2027 academic-year NCTB transition notice.
3. Extract a structured source-tagged numeric corpus for Class 9–10 and HSC, separating 1D, projectile, free-fall, graph and circular-motion models.
4. Derive a model-assumption matrix for the 1D handler, especially sign reversal, stopping, vertical throw and gravity variation.
5. Only then prepare a finite owner decision brief for curriculum scope and numeric endpoints.

**Audit statement:** research/documentation only. No code, tests, dependencies, database, merge or deployment changed.
