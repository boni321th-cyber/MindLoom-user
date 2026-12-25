# 32 — Linear Kinematics Unit Conversion & Semantic Rule Catalogue

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** Unit and Semantic Rule Decision Research  
**Document ID:** MINDLOOM-KINEMATICS-UNITS-032  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — proposed initial rule set; owner/domain review pending  
**Parent documents:** 00–31 architecture documents  
**Repository:** boni321th-cyber/MindLoom-user  
**Branch:** docs/mindloom-architecture-plan  
**Scope:** minimal deterministic English/Bangla unit aliases, exact conversion factors, semantic zero/sign rules and unsupported inverse-kinematics cases for the first linear_kinematics slice.  
**Change type:** Documentation only. No parser, prompt, test, dependency, database, merge or deployment changed.

---

## 0. Executive recommendation

For the first learner-facing kinematics slice, recommend a small deterministic conversion set rather than SI-only or a full unit library:

- Velocity: m/s, km/h, cm/s.
- Acceleration: m/s², cm/s².
- Time: seconds, minutes, hours.

Use exact rational factors from the Python standard library. No Pint dependency is required.

Semantic rules should be deliberately narrower than natural-language possibilities:
- support “from rest” → initial velocity zero;
- support “constant velocity” → zero acceleration only when one-dimensional fixed direction is explicit;
- support “slowing down” only under a documented positive-axis convention;
- do not treat “constant speed” as zero acceleration;
- do not interpret “comes to rest” as initial velocity zero;
- do not solve inverse kinematics using this capability because its input schema does not include final velocity or solve-for mode.

This is a proposal. The unit aliases and Bangla phrases require domain/language review before they are enabled.

---

## 1. Recommended conversion table

| Dimension | Source unit | Canonical unit | Exact factor | Decision |
|---|---|---|---:|---|
| Velocity | m/s | m/s | 1 | SUPPORT |
| Velocity | km/h | m/s | 5/18 | SUPPORT |
| Velocity | cm/s | m/s | 1/100 | SUPPORT |
| Acceleration | m/s² | m/s² | 1 | SUPPORT |
| Acceleration | cm/s² | m/s² | 1/100 | SUPPORT |
| Time | s | s | 1 | SUPPORT |
| Time | minute/min | s | 60 | SUPPORT |
| Time | hour/h | s | 3600 | SUPPORT |
| Velocity | mph | m/s | 1397/3125 | DEFER |
| Acceleration | km/h² | m/s² | 1/12960 | DEFER |
| Any | ambiguous "m" | unknown | — | REJECT/CLARIFY |

Exact factors:
- 1 km/h = 1000/3600 m/s = 5/18 m/s.
- 1 cm/s = 1/100 m/s.
- 1 cm/s² = 1/100 m/s².
- 1 minute = 60 seconds.
- 1 hour = 3600 seconds.

Do not convert through binary float. Parse the raw numeric token as Decimal/Fraction, multiply by the exact rational factor, validate bounds, then convert to the handler's numeric type once.

### 1.1 Why not full Pint now?

The first capability uses three dimensions and a tiny closed unit set. A fixed rational conversion table:
- has no new dependency;
- is easy to audit;
- has exact factors;
- has a small test surface;
- avoids dynamic unit parsing.

Pint remains an optional future tool if many engines require broader unit coverage. It should be loaded only when a capability genuinely needs it.

---

## 2. English unit aliases

### Velocity
- m/s
- mps
- meter per second
- meters per second
- metre per second
- metres per second
- km/h
- kmph
- kph
- kilometer per hour
- kilometres per hour
- cm/s
- centimeter per second
- centimetres per second

### Acceleration
- m/s²
- m/s^2
- m s^-2
- meter per second squared
- metres per second squared
- cm/s²
- cm/s^2
- centimeter per second squared

### Time
- s
- sec
- second
- seconds
- min
- minute
- minutes
- h
- hr
- hour
- hours

Aliases must be token-boundary aware. Do not accept "m" as a complete unit by substring matching.

---

## 3. Bangla unit aliases for review

### Velocity
- মি/সে
- মিটার/সেকেন্ড
- মিটার প্রতি সেকেন্ড
- কিমি/ঘণ্টা
- কিলোমিটার/ঘণ্টা
- সেমি/সে
- সেন্টিমিটার/সেকেন্ড

### Acceleration
- মি/সে²
- মি/সে^2
- মিটার/সেকেন্ড²
- মিটার প্রতি সেকেন্ড বর্গ
- সেমি/সে²
- সেন্টিমিটার/সেকেন্ড²

### Time
- সেকেন্ড
- সে. (only if reviewed and tokenized unambiguously)
- মিনিট
- ঘণ্টা
- ঘন্টা

Avoid ambiguous short forms:
- "মি" alone;
- "ম" alone;
- "সে" outside a reviewed time/compound-unit context;
- unit abbreviations that overlap common words.

Bangla reviewers must confirm colloquial variants, Unicode normalization, superscript behavior and spelling variants before production use.

---

## 4. Exact normalization pipeline

1. Preserve original question and exact source span.
2. Normalize Unicode minus and Bengali digits without altering the stored raw text.
3. Parse raw numeric token into Decimal.
4. Resolve exact unit ID from the reviewed alias table.
5. Check dimension matches the target capability field.
6. Apply exact Fraction conversion factor.
7. Check approved educational magnitude bounds in canonical units.
8. Serialize canonical decimal text for evidence.
9. Convert to float only at the handler boundary.
10. Store raw value/unit, canonical value/unit and conversion_rule_id in QuantityEvidenceReceipt.

Example:
- raw: 36 km/h;
- raw decimal: 36;
- unit ID: velocity.km_per_h;
- conversion rule: VELOCITY_KMH_TO_MS_V1;
- exact factor: 5/18;
- canonical exact value: 10;
- canonical unit: m/s;
- handler float: 10.0.

---

## 5. Semantic rule catalogue

| Rule ID | Phrase pattern | Field/effect | Preconditions | Decision |
|---|---|---|---|---|
| FROM_REST_ZERO_V1 | from rest; starts at rest; initially at rest | initial_velocity_m_s = 0 | Phrase describes initial state | SUPPORT |
| FROM_REST_ZERO_BN_V1 | স্থির অবস্থা থেকে; প্রথমে স্থির ছিল | initial_velocity_m_s = 0 | Bangla reviewer confirms phrase | REVIEW |
| CONSTANT_VELOCITY_ZERO_ACCELERATION_V1 | constant velocity; uniform velocity | acceleration_m_s2 = 0 | One-dimensional, fixed direction explicitly established | SUPPORT WITH PRECONDITION |
| CONSTANT_SPEED_ZERO_ACCELERATION | constant speed | acceleration_m_s2 = 0 | Not safe without fixed direction | REJECT |
| DECELERATION_OPPOSES_INITIAL_VELOCITY_V1 | slowing down; decelerating; retarding | acceleration opposite initial velocity | Positive axis follows initial motion; initial direction known | SUPPORT WITH PRECONDITION |
| SPEED_UP_ALONG_INITIAL_DIRECTION_V1 | speeding up; accelerating in direction of motion | acceleration same direction as initial velocity | One-dimensional; initial direction known | SUPPORT WITH PRECONDITION |
| AT_REST_INITIAL_V1 | initially at rest; at rest at start | initial_velocity_m_s = 0 | Temporal reference clearly initial | SUPPORT |
| COMES_TO_REST_FINAL | comes to rest; stops | final velocity = 0 | Final-state phrase | NOT_SUPPORTED_BY_THIS_INPUT_SCHEMA |

### 5.1 Sign convention

For the first one-dimensional slice:
- positive axis follows the initial direction of motion unless the learner explicitly defines another axis;
- initial speed with no direction may be represented as positive velocity under this stated convention;
- slowing down means acceleration is negative relative to that positive axis;
- speeding up means acceleration is positive relative to that positive axis;
- explicit signed values in the question override semantic inference;
- if the question has conflicting directions or is multidimensional, ask for clarification.

This convention must be stated in the lesson when it affects the sign.

### 5.2 Inverse kinematics boundary

The current capability accepts only initial velocity, acceleration and elapsed time. It must not pretend to solve:
- time to stop;
- acceleration required to reach a target velocity;
- initial velocity from final velocity/displacement;
- displacement from final velocity only.

These require a different input/operation contract or a future reviewed capability. Do not overload linear_kinematics with hidden optional solve modes.

---

## 6. Unit and semantic rule IDs are versioned evidence

Every accepted conversion/semantic rule must include:
- rule ID;
- version;
- exact aliases/phrase patterns;
- source dimension and target dimension;
- exact rational factor or semantic effect;
- preconditions;
- test fixture IDs;
- reviewer/adjudication status.

Changing an alias or sign rule invalidates:
- route evaluation corpus results;
- parser test evidence;
- schema/manifest hash;
- affected oracle/evaluation reports.

---

## 7. Required conversion/semantic tests

- 36 km/h → 10 m/s exactly;
- 90 km/h → 25 m/s exactly;
- 250 cm/s → 2.5 m/s exactly;
- 200 cm/s² → 2 m/s² exactly;
- 5 minutes → 300 seconds exactly;
- 2 hours → 7200 seconds exactly;
- wrong dimension rejected;
- unsupported unit rejected;
- ambiguous "m" rejected;
- Bengali aliases map to correct unit IDs;
- Bengali digits preserve exact raw span and canonical numeric value;
- from-rest phrase sets initial velocity zero with semantic rule ID;
- constant speed alone does not set acceleration zero;
- constant velocity with fixed direction may set acceleration zero;
- slowing down applies sign only under documented axis convention;
- comes-to-rest does not map to initial velocity zero;
- explicit signed acceleration overrides semantic sign inference;
- source text and conversion receipt remain unchanged after normalization.

---

## 8. Proposed first-slice decision

Recommended default:
- enable SI units plus km/h, cm/s, cm/s², minutes and hours;
- defer mph and uncommon acceleration units;
- enable FROM_REST_ZERO_V1 after English/Physics review;
- enable Bangla from-rest and unit aliases only after Bangla reviewer approval;
- enable deceleration sign rule only after axis convention is visible in the lesson and covered by the gold corpus;
- do not enable constant-speed inference;
- do not support inverse kinematics through this capability.

This balances learner convenience with a small, deterministic implementation surface. It is not owner-approved yet.

---

## 9. Audit limitations and next batch

This document proposes a closed conversion/semantic catalogue. It did not:
- approve the conversion set;
- confirm Bangla aliases with a language reviewer;
- add parser rules;
- create the 200-case corpus;
- implement or test conversions.

**Next batch:** freeze the QuantityEvidence JSON schema and the first-slice rule IDs, then create the annotated 200-case corpus specification into machine-readable JSONL shape (without real learner data). Audit all alias collisions and Unicode normalization before implementation. No code changes until owner approval.

**Current conclusion:** a small rational conversion table is sufficient for the first Physics slice; a full unit library is unnecessary. Semantic aliases must be narrow, versioned and source-grounded, especially for sign and direction.
