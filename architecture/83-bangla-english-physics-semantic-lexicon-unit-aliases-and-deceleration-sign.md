# 83 — Bangla/English Physics Semantic Lexicon, Unit Aliases & Deceleration Sign Semantics

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 80 — bilingual kinematics vocabulary and semantic binding  
**Document ID:** MINDLOOM-BN-EN-PHYSICS-LEXICON-083  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — candidate lexicon; D20 OPEN; D05 implications recorded  
**Parent documents:** 00, 46, 60, 61, 72, 81, 82  
**External sources:** Bangladesh Open University HSC Physics Unit 2; Bangladesh Teachers Portal; Unicode CLDR 49 Bangla unit data  
**Change type:** Documentation only. No application code, tests, dependencies, database, merge or deployment changed.

---

## 0. Executive result

The numeric parser cannot safely bind numbers to engine fields using unit tokens alone. Bangla Physics terminology carries important distinctions that must be represented explicitly.

The inspected sources establish:
- **দ্রুতি (speed)** is scalar and based on distance travelled;
- **বেগ (velocity)** is vector and based on displacement, so its one-dimensional component can be positive, negative or zero;
- **দূরত্ব (distance)** is scalar path length;
- **সরণ (displacement)** is a directed/vector change in position;
- **ত্বরণ (acceleration)** is the rate of change of velocity;
- **আদিবেগ / প্রাথমিক বেগ** are used for initial velocity;
- **শেষবেগ** is used for final velocity;
- **মন্দন / সমমন্দন** appears in textbook contexts for retardation/deceleration, often with a negative slope when the chosen positive direction is the direction of initial motion.

**Critical sign rule:** deceleration is not universally the same as negative acceleration. It means acceleration opposes the current velocity. If the object moves in the negative direction, deceleration may be a positive signed acceleration. The word “মন্দন” must not be converted to a<0 without a direction/axis convention.

CLDR 49 provides localized display names for:
- meter per second: মিটার প্রতি সেকেন্ড; narrow form মি/সেক;
- meter per second squared: মিটার প্রতি বর্গ সেকেন্ডে; symbol m/s²;
- kilometer per hour: কিলোমিটার প্রতি ঘণ্টা; symbol km/h;
- mile per hour: মাইল প্রতি ঘণ্টা; symbol mph;
- second: সেকেন্ড;
- minute: মিনিট;
- gram: গ্রাম (symbol g);
- g-force: জি-বল (symbol G).

These display names are strong candidate alias evidence, but CLDR display names are not automatically a complete or safe parser dictionary.

**Recommendation:** build a typed, versioned Bangla/English semantic lexicon. It should map terms to physical quantity concepts, preserve distinctions between scalar and vector quantities, and treat deceleration as a direction-relative relation. Ambiguous mappings must trigger clarification.

New owner decision D20 is proposed.

## 1. Source evidence

### 1.1 Bangladesh Open University — HSC Physics Unit 2

Source:
https://www.ebookbou.edu.bd/Books/Text/OS/HSC/hsc_1871/Unit-02.pdf

Relevant printed-page evidence:
- pp. 31–35: initial velocity is described as প্রাথমিক বেগ and আদিবেগ; velocity-time graph uses the signed slope as acceleration.
- p. 35: সম মন্দনে the velocity-time graph has negative slope; the text says the negative slope indicates retardation and the object eventually reaches zero velocity.
- pp. 35–36: uses আদিবেগ, শেষবেগ, time, displacement and the constant-acceleration equations.
- p. 55 onward: vector components are treated separately, including negative vertical acceleration due to gravity.

This is an official Bangladesh Open University educational source. It is HSC-level material, not proof of every NCTB SSC alias.

### 1.2 Bangladesh Teachers Portal — speed versus velocity

Source:
https://teachers.gov.bd/content/details/1735045

The page is a government education portal entry by an assistant teacher (dated 2 November 2026). It states:
- দ্রুতি is distance change per time and scalar;
- বেগ is displacement change per time in a specified direction and vector;
- speed cannot be negative;
- velocity can be positive, negative or zero.

This is teacher-authored educational material hosted on a government portal, not a textbook page. Use as supporting terminology evidence, not as a replacement for an official textbook.

### 1.3 Unicode CLDR 49 Bangla unit display data

Source:
https://unicode.org/cldr/charts/49/summary/bn.html

Observed entries:
- meter per second: মিটার প্রতি সেকেন্ড; narrow: মি/সেক; symbol m/s;
- meter per square second: মিটার প্রতি বর্গ সেকেন্ডে; symbol m/s²;
- kilometer per hour: কিলোমিটার প্রতি ঘণ্টা; short symbol km/h; narrow alias kph;
- mile per hour: মাইল প্রতি ঘণ্টা; symbol mph;
- second: সেকেন্ড; short sec; narrow সেঃ;
- minute: মিনিট; short min; narrow মিঃ;
- gram: গ্রাম; symbol g;
- g-force: জি-বল; symbol G.

CLDR names support localized display and candidate lexical matching. They do not prove that every short/narrow form is unambiguous in natural-language physics questions.

## 2. Canonical semantic distinctions

| Bangla term | English concept | Type | Canonical meaning |
|---|---|---|---|
| দ্রুতি | speed | Scalar | Distance travelled per time |
| বেগ | velocity | Vector | Displacement per time, with direction |
| দূরত্ব | distance/path length | Scalar | Total length of the path |
| সরণ | displacement | Vector | Change in position, with direction |
| ত্বরণ | acceleration | Vector | Change in velocity per time |
| মন্দন | deceleration/retardation | Direction relation | Acceleration opposing velocity; sign depends on axis |
| আদিবেগ | initial velocity | Vector | Velocity at start |
| প্রাথমিক বেগ | initial velocity | Vector | Velocity at start |
| শেষবেগ | final velocity | Vector | Velocity at end |
| চূড়ান্ত বেগ | final velocity | Vector | Velocity at end |
| অতিবাহিত সময় | elapsed time | Scalar | Time interval |
| সমবেগ | uniform velocity | Vector | Constant velocity, including direction |
| সমদ্রুতি | uniform speed | Scalar | Constant speed magnitude |
| সমত্বরণ | uniform acceleration | Vector | Constant acceleration component |
| সমমন্দন | uniform deceleration | Direction relation | Constant acceleration opposing velocity under the stated model |

Do not use a single generic "speed/velocity" field for all these concepts.

## 3. The deceleration sign problem

### 3.1 Signed acceleration

In one dimension, acceleration is a signed component relative to a chosen positive axis.

If the positive axis is the initial direction:
- (u=+10 mathrm{m/s});
- deceleration magnitude (r=2 mathrm{m/s^2});
- signed acceleration (a=-2 mathrm{m/s^2}).

If the object moves in the negative direction:
- (u=-10 mathrm{m/s});
- the same deceleration magnitude (r=2 mathrm{m/s^2});
- signed acceleration (a=+2 mathrm{m/s^2}).

Therefore:

[
	ext{deceleration magnitude } rge0
]

and, when the object is moving and slowing:

[
a=-r,operatorname{sign}(v)
]

This relation is relative to the current velocity and selected axis.

### 3.2 Negative acceleration is not always deceleration

Examples:
- (u=+10, a=-2): speed decreases initially;
- (u=-10, a=-2): speed increases initially;
- (u=-10, a=+2): speed decreases initially.

So:
- “negative acceleration” means a<0 in the chosen coordinate system;
- “deceleration” means acceleration opposes velocity;
- “মন্দন” must not be mapped to negative a without direction context.

### 3.3 Sign inference requirements

If the learner says:
- “মন্দন 2 m/s²”;
- “decelerates at 2 m/s²”;
- “retardation is 2 m/s²”;

the parser has a nonnegative magnitude and a direction relation, not yet a signed acceleration.

It may derive signed a only if:
- the direction of velocity is known;
- the axis convention is explicit or safely established by the problem;
- no reversal/branch ambiguity invalidates the assumed direction.

If the velocity direction is unknown, ask for the direction or clarify the sign convention.

Do not convert:
- “negative acceleration” into deceleration;
- “deceleration magnitude” into negative a unconditionally;
- “speed decreases” into a signed acceleration without the velocity direction.

## 4. Speed, velocity, distance and displacement binding

### 4.1 Scalar versus vector

- Speed is nonnegative.
- Velocity can be positive, negative or zero in a one-dimensional coordinate system.
- Distance travelled is nonnegative.
- Displacement can be positive, negative or zero.

The engine's one-dimensional signed scalar fields are components of vector quantities, not a claim that the full physical quantity is scalar.

### 4.2 Ambiguous Bangla use of বেগ

In everyday Bangla, “বেগ” may be used loosely to mean how fast something moves. In technical Physics:
- দ্রুতি corresponds to speed;
- বেগ corresponds to velocity.

A verified solver must not silently replace the technical meaning with colloquial usage.

Candidate handling:
- explicit “দ্রুতি” → speed magnitude;
- explicit “বেগ” plus direction/sign → velocity component;
- “বেগ” with no direction and a problem requiring a signed component → inspect context; clarify if ambiguous;
- a textbook formula using u/v and a stated positive direction can establish a coordinate convention only when the source context supports it.

### 4.3 Distance versus displacement

- “দূরত্ব অতিক্রম করেছে” generally signals path length;
- “সরণ” explicitly signals displacement;
- “অবস্থান থেকে অবস্থানে পরিবর্তন” may signal displacement;
- “কত দূরে” can mean separation, displacement magnitude or path distance.

If the motion may reverse, distance and displacement cannot be interchanged. Use doc 76's branch and path-distance rules.

## 5. Candidate Bangla/English field lexicon

These are candidate aliases. Each alias must be tagged with source, locale, confidence class and ambiguity behavior before being approved.

| Semantic field | Candidate Bangla phrases | Candidate English phrases | Binding rule |
|---|---|---|---|
| initial_velocity | আদিবেগ, প্রাথমিক বেগ, শুরুর বেগ | initial velocity, starting velocity | Vector; require sign/direction or explicit axis |
| final_velocity | শেষবেগ, শেষ বেগ, চূড়ান্ত বেগ | final velocity, final velocity component | Vector; do not treat final speed as signed without direction |
| initial_speed | প্রাথমিক দ্রুতি, শুরুর দ্রুতি | initial speed | Scalar nonnegative magnitude |
| final_speed | শেষ দ্রুতি, চূড়ান্ত দ্রুতি | final speed | Scalar nonnegative magnitude |
| acceleration | ত্বরণ, সুষম ত্বরণ, সমত্বরণ | acceleration, uniform acceleration | Signed component under axis convention |
| deceleration_magnitude | মন্দন, সমমন্দন, বেগ হ্রাসের হার | deceleration, retardation, rate of slowing | Nonnegative magnitude plus direction-opposes-velocity relation |
| elapsed_time | সময়, সময়, অতিবাহিত সময়, সময়ের ব্যবধান | time, elapsed time, duration, time interval | Nonnegative duration in this capability |
| displacement | সরণ, অবস্থান পরিবর্তন | displacement, change in position | Signed/vector quantity |
| path_distance | দূরত্ব, অতিক্রান্ত দূরত্ব, গতিপথের দৈর্ঘ্য | distance travelled, path length, total distance | Nonnegative accumulated path length |
| position | অবস্থান, স্থানাঙ্ক | position, coordinate | Absolute coordinate in a declared frame |
| average_speed | গড় দ্রুতি | average speed | Total path distance / elapsed time |
| average_velocity | গড় বেগ | average velocity | Displacement / elapsed time |

Do not use an untyped alias table where "distance", "displacement", "speed" and "velocity" all map to generic number fields.

## 6. Candidate unit alias inventory

CLDR display strings are candidate aliases. Canonical symbols and exact factors remain defined by the versioned unit registry.

| Canonical unit | Canonical symbol | CLDR Bangla display/candidate aliases |
|---|---|---|
| metre | m | মিটার |
| kilometre | km | কিলোমিটার, কিমি |
| centimetre | cm | সেন্টিমিটার, সেমি |
| millimetre | mm | মিলিমিটার, মিমি |
| second | s | সেকেন্ড, সেঃ |
| minute | min | মিনিট, মিঃ |
| hour | h | ঘণ্টা, ঘন্টা |
| metre per second | m/s | মিটার প্রতি সেকেন্ড, মি/সেক |
| metre per second squared | m/s² | মিটার প্রতি বর্গ সেকেন্ডে |
| kilometre per hour | km/h | কিলোমিটার প্রতি ঘণ্টা, কিমি/ঘণ্টা, kph |
| mile per hour | mph | মাইল প্রতি ঘণ্টা |
| gram | g | গ্রাম |
| standard gravity / g-force | distinct IDs | জি-বল / G only where the quantity is force ratio |

### 6.1 Symbol and alias ambiguity

- g and G are not interchangeable: gram uses g; CLDR g-force display uses G.
- m means metre in a unit expression, but can be a variable or abbreviation in prose.
- s means second in a unit expression, but can be displacement in a formula.
- h means hour in a unit expression, but can be a variable.
- km/hr, km/hour and kph are aliases only after exact dimension resolution.
- mph and mi/h require the international-mile convention from doc 72.
- knot/kn is a speed unit but is not automatically in the first-slice school-physics allowlist.

### 6.2 Compact textbook unit notation

The BOU PDF uses compact forms such as ms⁻¹ and ms⁻² in rendered textbook formulas. In strict SI typography, a space or slash should separate metre and second:
- m s⁻¹;
- m/s;
- m s⁻²;
- m/s².

The compact string ms can mean millisecond, so:
- canonical parser output must use unambiguous m/s and m/s²;
- compact ms⁻¹/ms⁻² may be accepted only as a source-profile-specific textbook alias after exact exponent parsing;
- bare ms must not be interpreted as metre-second;
- never strip superscript signs or digits before unit parsing.

## 7. Semantic binding pipeline

1. Numeric lexer identifies source number tokens (doc 82).
2. Unit lexer identifies source unit spans and candidate unit IDs.
3. Semantic lexicon identifies candidate field phrases and sign/direction cues.
4. LLM may propose token/phrase IDs for field roles, not numeric values.
5. Server validates:
   - source span;
   - semantic field;
   - unit dimension;
   - scalar/vector type;
   - sign relation;
   - axis/direction convention;
   - ambiguity.
6. Server constructs QuantityEvidence with exact SI rational value and conversion receipt.
7. Physics engine receives typed quantities.
8. Independent verifier checks the calculation and source evidence.
9. Lesson generation uses the canonical verified result.

If a phrase maps to multiple physical concepts, do not choose based only on LLM confidence.

## 8. Sign/axis policy implications

D05 must explicitly distinguish:
- signed acceleration component;
- deceleration magnitude;
- velocity direction;
- positive-axis direction;
- scalar speed;
- vector velocity.

Candidate canonical representation:
- velocity component: signed rational;
- acceleration component: signed rational;
- deceleration magnitude: nonnegative rational;
- direction relation: same_as_velocity or opposite_velocity;
- axis convention: explicit positive direction;
- source sign cue: exact token/span.

Do not store a single boolean is_decelerating inferred from acceleration<0.

## 9. New owner decision D20 — Bilingual Physics semantic lexicon and alias scope

**Question:** what level of Bangla/English semantic and unit alias support should the first numeric parser include?

Options:
- **A. Canonical vocabulary only:** strict English/Bangla technical terms and unambiguous SI symbols.
- **B. Reviewed bilingual lexicon:** canonical terms plus source-tagged aliases from CLDR, BOU/NCTB materials and teacher-reviewed variants; ambiguity rules are explicit.
- **C. Open-ended LLM interpretation:** rejected for verified calculations.

Recommendation: B, with D05's sign/axis rules and D04's exact unit registry. A model may propose a lexicon entry, but only reviewed entries can bind verified calculations.

Owner approval required. D20 is OPEN.

## 10. Required adversarial acceptance matrix

Future tests must include:
- দ্রুতি versus বেগ;
- দূরত্ব versus সরণ;
- গড় দ্রুতি versus গড় বেগ;
- আদিবেগ versus শেষবেগ;
- প্রাথমিক বেগ versus প্রাথমিক দ্রুতি;
- positive velocity with deceleration;
- negative velocity with deceleration;
- negative acceleration that increases speed;
- negative acceleration that decreases speed;
- deceleration magnitude without direction;
- “ঋণাত্মক ত্বরণ” versus “মন্দন”;
- “বেগ কমে” with positive and negative velocity;
- “দূরত্ব” in a reversal problem;
- “কত দূরে” ambiguous target;
- m/s versus ms⁻¹ versus ms;
- g versus G;
- hour h versus variable h;
- second s versus displacement variable s;
- km/h, km/hr, kph and Bengali long form;
- mph under international-mile profile;
- compact textbook aliases with superscripts;
- Bengali and English semantic terms mixed in one prompt;
- LLM proposes speed where source says velocity;
- LLM maps retardation magnitude directly to negative acceleration;
- ambiguous mapping triggers clarification.

These are test designs, not executed tests.

## 11. Batch exit gate

This research pass:
- grounds the main Bangla kinematics concepts in BOU/teacher-portal evidence;
- confirms scalar/vector distinctions;
- identifies deceleration sign as direction-relative;
- imports CLDR localized unit display candidates;
- separates semantic quantity aliases from unit aliases;
- identifies compact textbook unit notation ambiguity;
- proposes D20 and D05 refinements.

It does **not** approve the alias inventory, change D05, implement the parser or close D04/D18/D19.

## 12. References

1. Bangladesh Open University, HSC Physics 1st Paper, Unit 2: https://www.ebookbou.edu.bd/Books/Text/OS/HSC/hsc_1871/Unit-02.pdf
2. Bangladesh Teachers Portal, “দ্রুতি (Speed) ও বেগ (Velocity)” (2 Nov 2026): https://teachers.gov.bd/content/details/1735045
3. Unicode CLDR 49 Bangla unit summary: https://unicode.org/cldr/charts/49/summary/bn.html
4. CLDR number/unit specification: https://www.unicode.org/reports/tr35/tr35-79/tr35-numbers.html
5. MindLoom docs 46, 72, 76, 81 and 82.

---

**Final status:** IN_RESEARCH / DRAFT. D20 proposed and OPEN. No code, tests, dependencies, database, merge or deployment changed.


---

## Source-tier and CLDR alias clarification — Batch 142

The semantic evidence in this document comes from three different source classes and must not be collapsed:

1. Bangladesh Open University HSC Physics Unit 2 — official educational source, HSC-level; supports the speed/velocity/distance/displacement/acceleration/deceleration distinctions and terms such as আদিবেগ, প্রাথমিক বেগ, শেষবেগ and মন্দন in that source.
2. Bangladesh Teachers Portal — government-hosted teacher-authored explanation of দ্রুতি versus বেগ; supporting educational evidence, not an NCTB textbook definition.
3. CLDR 49 Bangla unit display data — locale display-name data, not a Physics textbook glossary or a safe parser alias allowlist.

None of these sources alone verifies the exact wording/definition in the 2026 NCTB SSC Physics textbook. The NCTB metadata repository has 0 human-verified Physics topics, so all NCTB page/title pointers remain provisional.

### CLDR short/narrow aliases are display candidates only

The CLDR chart includes display forms such as `mph`, `kph`, `sec`, `মি/সেক`, `সেঃ` and `মিঃ`. These are not automatically canonical SI symbols or safe parser aliases. Under D04:
- canonical symbols remain case-sensitive and standards-based;
- CLDR narrow forms may be stored as `DISPLAY_ONLY_CANDIDATE`;
- they stay disabled for verified calculation until alias class, ambiguity and exact unit expansion are reviewed;
- `mph` must not be confused with a generic “mile” or survey mile;
- `sec` is not the canonical SI symbol `s`;
- `kph` is not silently normalized without an approved explicit alias mapping.

The candidate semantic distinctions remain useful, but the source authority must be stored per term. D20 remains OPEN; no NCTB term is promoted to verified.
