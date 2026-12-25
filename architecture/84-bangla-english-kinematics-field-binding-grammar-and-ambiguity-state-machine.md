# 84 — Bangla/English Kinematics Field-Binding Grammar & Ambiguity State Machine

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 81 — semantic field binding after numeric tokenization  
**Document ID:** MINDLOOM-KINEMATICS-FIELD-BINDING-084  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — deterministic binding contract proposed; D18/D20 review pending  
**Parent documents:** 00, 46, 81, 82, 83  
**Source base:** Bangladesh Open University HSC Physics Unit 2; Bangladesh Teachers Portal; CLDR 49  
**Change type:** Documentation only. No application code, tests, dependencies, database, merge or deployment changed.

---

## 0. Executive result

Docs 81–83 define:
- deterministic numeric tokenization;
- source-preserving token IDs;
- bilingual quantity vocabulary;
- scalar/vector and distance/displacement distinctions;
- direction-relative deceleration;
- exact unit aliases.

The remaining question is how a source number becomes a specific field such as initial velocity, final velocity, acceleration, elapsed time or displacement.

**Key rule:** unit dimension is necessary but not sufficient for semantic binding. Both initial and final velocity have dimension L/T. A value such as 10 m/s could be initial velocity, final velocity, instantaneous velocity or speed. A model cannot assign it to a field merely because the dimension matches.

Recommended field-binding contract:
1. deterministic lexer creates numeric, unit and semantic-cue token IDs;
2. a versioned bilingual grammar proposes candidate field roles;
3. the LLM may rank only server-issued candidates, never create a value or a new field;
4. the server validates exact source spans, role cues, units, dimension, sign and contradictions;
5. if two bindings remain valid, the system asks one concise clarification;
6. only server-created QuantityEvidence enters the Physics engine.

This batch formalizes the role grammar and ambiguity state machine. It does not require a heavyweight NLP dependency or a topic-specific engine.

## 1. Source-grounded vocabulary and role distinctions

### 1.1 Initial and final velocity

The BOU HSC Physics source uses:
- আদিবেগ;
- প্রাথমিক বেগ;
- শেষবেগ;
- the symbols u/v in the constant-acceleration equations.

These are strong candidate field aliases, subject to exact page/edition review.

### 1.2 Speed and velocity

The Bangladesh Teachers Portal distinguishes:
- দ্রুতি: distance per time, scalar;
- বেগ: displacement per time in a specified direction, vector.

Therefore a bare “বেগ” token cannot always be treated as scalar speed or as a signed component without context.

### 1.3 Acceleration and deceleration

The BOU source uses সমমন্দন and a negative velocity-time slope in a context where the initial motion is in the positive direction.

The parser must distinguish:
- signed acceleration;
- deceleration magnitude;
- “speed decreases” as a change in magnitude;
- negative acceleration as a coordinate-dependent sign.

## 2. Server-issued token types

The first deterministic scan produces distinct token classes:

| Token type | Example | Purpose |
|---|---|---|
| NUMERIC | ১০, 10.5, 1e-3 | Exact source numeric lexeme |
| UNIT | m/s, মিটার প্রতি সেকেন্ড | Candidate physical unit |
| FIELD_CUE | আদিবেগ, ত্বরণ, সময় | Candidate semantic role |
| SIGN_CUE | ঋণাত্মক, negative, − | Sign or direction relation |
| DIRECTION_CUE | পূর্ব দিকে, উত্তরমুখী, opposite | Axis/direction evidence |
| STATE_CUE | স্থির অবস্থা থেকে, থেমে যায় | Boundary/state condition |
| TEMPORAL_CUE | পরে, for, after, during | Time relationship |
| COMPARISON_CUE | থেকে…হয়, কমে, বাড়ে | Initial/final or trend relation |

Each token has a server-issued ID and exact original source span. The LLM receives these IDs and short contexts, not an invitation to invent numeric values.

## 3. Field-binding rules

### 3.1 Initial velocity

Strong cues:
- আদিবেগ;
- প্রাথমিক বেগ;
- শুরুর বেগ;
- initial velocity;
- starting velocity;
- initially moving at;
- begins with velocity.

Special state cue:
- স্থির অবস্থা থেকে;
- প্রথমে স্থির ছিল;
- starts from rest;
- initially at rest.

The state cue may bind initial velocity to exact zero only when it refers to the object's initial state and the reference frame is established.

Do not map:
- a bare “বেগ” to initial velocity without a role cue;
- “initial speed” to a signed velocity unless direction is known;
- “at rest” later in the story to initial velocity.

### 3.2 Final velocity

Strong cues:
- শেষবেগ;
- শেষ বেগ;
- চূড়ান্ত বেগ;
- final velocity;
- velocity at the end;
- reaches a velocity of;
- after the interval, velocity becomes.

State cue:
- থেমে যায়;
- comes to rest;
- stops;
- final velocity is zero.

“Stops” may bind final speed to zero; in a one-dimensional vector model, final velocity is zero at the instant of rest. The time/segment and reference frame must still be clear.

### 3.3 Acceleration

Strong cues:
- ত্বরণ;
- সুষম ত্বরণ;
- সমত্বরণ;
- acceleration;
- uniform acceleration;
- accelerates at.

If the phrase is “acceleration is −2 m/s²”, the minus sign is part of the signed acceleration component. It must be preserved exactly.

If the phrase is “acceleration magnitude 2 m/s²”, the value is nonnegative magnitude and a separate direction relation is needed.

### 3.4 Deceleration magnitude

Candidate cues:
- মন্দন;
- সমমন্দন;
- বেগ কমে;
- ধীরে চলে;
- slows down;
- decelerates;
- retardation;
- braking acceleration.

Binding result:
- deceleration magnitude is nonnegative;
- signed acceleration points opposite the velocity;
- direction/axis must be known before deriving signed a.

Do not directly map “মন্দন 2 m/s²” to signed acceleration −2 m/s².

### 3.5 Elapsed time

Strong cues:
- সময়;
- অতিবাহিত সময়;
- সময়ের ব্যবধান;
- কতক্ষণ;
- after;
- later;
- for;
- during;
- elapsed time;
- duration.

Time syntax must distinguish:
- elapsed duration (5 s);
- clock time (5:00 PM);
- time coordinate/instant;
- segment duration;
- time interval with two endpoints.

Only an elapsed duration maps to the current t field.

### 3.6 Displacement

Strong cues:
- সরণ;
- অবস্থান পরিবর্তন;
- displacement;
- change in position;
- signed change from start.

The value may be signed and requires an axis convention.

### 3.7 Path distance

Strong cues:
- দূরত্ব;
- অতিক্রান্ত দূরত্ব;
- মোট পথ;
- গতিপথের দৈর্ঘ্য;
- distance travelled;
- total distance;
- path length;
- stopping distance.

A path-distance value is nonnegative. If the model could reverse direction, it must not be bound to displacement.

### 3.8 Position and target position

Strong cues:
- অবস্থান;
- স্থানাঙ্ক;
- position;
- coordinate;
- reaches;
- returns to;
- at x metres from origin.

A target position must be distinguished from a displacement from the initial position. The coordinate frame and origin must be known.

## 4. Role grammar and relationship patterns

The following are candidate patterns, not a complete Bangla/English NLP grammar.

| Pattern | Candidate bindings | Validation |
|---|---|---|
| “আদিবেগ ১০ m/s, ত্বরণ ২ m/s², ৫ s” | u=10, a=2, t=5 | explicit role cues and dimensions |
| “প্রাথমিক বেগ ১০ থেকে শেষবেগ ২০ m/s” | u=10, v=20 | distinguish two velocity roles |
| “স্থির অবস্থা থেকে ৫ s পরে বেগ ২০ m/s” | u=0, t=5, v=20 | initial-state cue and final/after cue |
| “১০ m/s বেগে চলছিল, পরে ২০ m/s হলো” | candidate u=10, v=20 | temporal ordering must be explicit |
| “১০ m/s বেগে ৫ s চলে” | speed/velocity + duration | role of 10 may remain ambiguous |
| “২ m/s² মন্দনে থামে” | deceleration magnitude, final speed 0 | signed acceleration needs direction |
| “ঋণাত্মক ত্বরণ −২ m/s²” | signed a=-2 | do not reinterpret as deceleration |
| “১০ m/s থেকে ৫ m/s হয় ২ s-এ” | u=10, v=5, t=2 | “from/to” relation establishes roles |
| “১০ m/s বেগে ১০০ m অতিক্রম করে” | speed/velocity and path distance | may be insufficient for current kinematics capability |
| “সরণ ২০ m” | signed displacement | axis/direction may still be required |
| “২০ m দূরে” | separation/distance/position | ambiguous without reference context |

The model may propose a mapping among server-issued tokens, but the server must validate the pattern and all source spans.

## 5. Longest-match and cue precedence

Use a deterministic lexicon matcher:
1. longest specific phrase first (e.g. প্রাথমিক বেগ before বেগ);
2. explicit field labels outrank generic words;
3. explicit units validate dimension but do not determine semantic role alone;
4. explicit signed notation outranks inferred direction semantics;
5. a deceleration word maps to deceleration magnitude, not signed acceleration;
6. “দ্রুতি” maps to scalar speed; “বেগ” maps to velocity unless context explicitly indicates colloquial usage and the product policy permits it;
7. if two rules conflict, return ambiguity.

Do not use a raw word-frequency score as proof.

## 6. Conflict and ambiguity rules

### 6.1 Duplicate candidate field

If two different source tokens both appear to be initial velocity:
- do not select the closest token automatically;
- check whether one is an example, comparison value or derived output;
- if unresolved, ask which value is the initial velocity.

### 6.2 Same dimension, different role

Initial velocity and final velocity share L/T. Unit validation cannot distinguish them. Require temporal/role evidence.

### 6.3 Scalar/vector conflict

If the source says speed but the capability requires signed velocity:
- preserve the scalar magnitude;
- do not invent direction;
- ask for direction or use a capability that needs speed only.

### 6.4 Deceleration without direction

If the source gives deceleration magnitude but no velocity direction/axis:
- preserve nonnegative deceleration magnitude;
- do not synthesize signed a;
- ask for direction or signed acceleration.

### 6.5 Distance/displacement conflict

If the source says “distance” but the question's solution needs signed displacement and reversal is possible:
- ask whether it means total distance travelled or displacement from the starting point;
- never silently choose.

### 6.6 Derived value versus input

A value may be mentioned as:
- a known input;
- an intermediate calculation;
- a desired answer;
- a comparison/example;
- a value from another motion segment.

The field parser must identify the relation, not just match the number.

## 7. Binding evidence contract

Each bound quantity should include:
- numeric token ID;
- unit token ID;
- semantic cue token ID(s);
- candidate field ID;
- approved lexicon rule ID;
- locale and language profile;
- exact source spans;
- source sign and direction cues;
- dimension validation result;
- ambiguity status;
- exact source rational value;
- exact SI rational value;
- parser/lexicon/unit-registry versions.

Binding status:
- GROUNDED_BY_EXPLICIT_LABEL;
- GROUNDED_BY_APPROVED_PATTERN;
- PROPOSED_BUT_AMBIGUOUS;
- REJECTED_CONFLICT;
- UNSUPPORTED_PHRASE.

Only the first two statuses may enter a verified calculation. LLM confidence is not a binding status.

## 8. Clarification state machine

1. **SCAN:** create source token IDs.
2. **PROPOSE:** deterministic lexicon + optional LLM propose candidate field bindings.
3. **VALIDATE:** check source spans, role cues, units, dimensions, signs and relations.
4. **RESOLVE:** if one valid mapping remains, continue; if none, report unsupported; if multiple, ask one question.
5. **CONFIRM:** if user resolves ambiguity, bind the answer to the same request and revalidate.
6. **NORMALIZE:** construct exact QuantityEvidence and convert to SI.
7. **EXECUTE:** dispatch only the supported capability.
8. **VERIFY:** independent oracle and canonical release envelope.
9. **TEACH:** lesson generation receives only verified canonical result and evidence references.

A failed binding must not silently fall back to LLM-authored numeric engine values.

## 9. Required adversarial acceptance matrix

Future tests must include:
- “বেগ” with no initial/final cue;
- “দ্রুতি” with a velocity-only capability;
- “আদিবেগ” and “শেষবেগ” both present;
- two possible initial-velocity values;
- speed with no direction;
- velocity with explicit north/south direction;
- deceleration with positive initial velocity;
- deceleration with negative initial velocity;
- negative acceleration that increases speed;
- “বেগ কমে” with unknown direction;
- “থেমে যায়” as final state;
- “স্থির অবস্থা থেকে” as initial state;
- distance versus displacement in a reversal problem;
- “২০ m দূরে” with ambiguous reference point;
- same number used as input and as desired answer;
- a number in a quoted example not used as an input;
- unit dimension correct but semantic role wrong;
- duplicate field cues;
- negation (“মন্দন নয়, ত্বরণ”);
- mixed Bangla/English grammar;
- LLM returns token IDs in wrong temporal order;
- model proposes a non-existent semantic cue ID;
- ambiguity triggers exactly one concise clarification.

These are test designs, not executed tests.

## 10. Batch exit gate

This research pass:
- formalizes bilingual field roles;
- separates explicit labels from generic terms;
- defines direction-aware deceleration binding;
- defines scalar/vector and path/displacement field checks;
- establishes longest-match and conflict rules;
- specifies a fail-closed clarification state machine;
- links D18 and D20 to concrete binding evidence.

It does **not** implement NLP, approve every alias or close D18/D20.

## 11. References

1. Bangladesh Open University, HSC Physics 1st Paper, Unit 2: https://www.ebookbou.edu.bd/Books/Text/OS/HSC/hsc_1871/Unit-02.pdf
2. Bangladesh Teachers Portal, “দ্রুতি (Speed) ও বেগ (Velocity)”: https://teachers.gov.bd/content/details/1735045
3. Unicode CLDR 49 Bangla unit summary: https://unicode.org/cldr/charts/49/summary/bn.html
4. MindLoom docs 81–83.

---

**Final status:** IN_RESEARCH / DRAFT. Semantic field-binding contract proposed; D18/D20 remain OPEN. No code, tests, dependencies, database, merge or deployment changed.
