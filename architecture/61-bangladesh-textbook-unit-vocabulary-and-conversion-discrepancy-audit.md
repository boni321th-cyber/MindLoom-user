# 61 — Bangladesh Textbook Unit Vocabulary & Conversion Discrepancy Audit

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 58 — textbook unit vocabulary, conversion examples and source reconciliation  
**Document ID:** MINDLOOM-BD-UNIT-VOCAB-061  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — candidate vocabulary from third-party copies/transcriptions; official page-image verification pending; D04 OPEN  
**Parent documents:** 00, 49, 50, 51, 52, 57, 59, 60  
**Repository:** boni321th-cyber/MindLoom-user  
**Branch:** docs/mindloom-architecture-plan  
**Change type:** Documentation only. No application code, tests, dependencies, database, merge or deployment changed.

---

## 0. Executive result

This batch compares candidate unit notation from:
- a third-party-hosted copy that identifies its publisher as NCTB and its edition as the 2018 Class 9–10 Physics textbook (first edition 2012, revised edition 2017); the exact file provenance/page images are not independently verified;
- a third-party 2026 Class 9–10 Motion chapter transcription that claims to reproduce exact printed textbook text; it is not an official NCTB PDF page image;
- Bangladesh Open University's HSC Physics 1st Paper, Unit 2;
- NIST's 2026 unit-conversion tables.

Three important findings:

1. **Bangladesh textbook notation is broader than the candidate registry's first list.** It includes km/hour, miles/hour, km/s, m/s, m/s², cm/s, km h⁻¹, m s⁻¹, rad s⁻¹, rad s⁻², rad/hr, cm², and scientific notation with superscript exponents.
2. **A third-party transcription contains an apparent arithmetic/source discrepancy.** The third-party-hosted 2018 copy's extracted text states 1 mile = 1.6 km = 1600 m, while a third-party 2026 transcription reports 60 miles/hour as 26.8 m/s. Using the written 1600 m factor gives 26.666… m/s (26.7 to three significant figures); the exact international mile gives 26.8224 m/s (26.8 to three significant figures). The result matches the exact international mile, not the written approximate conversion. MindLoom must not copy the approximate factor as an exact unit definition.
3. **The chapter-count evidence is not yet source-verified.** The third-party-hosted 2018 copy lists 14 chapters, including “জীবন বাঁচাতে পদার্থবিজ্ঞান”, while other 2026/2027 indexes/transcriptions differ. No official edition comparison has been completed.

An additional OCR/source conflict exists in the 60 mph stopping example: the extracted 2018 PDF text says 60 s in the acceleration denominator, while the 2026 chapter transcription says 300 s. The question says 5 minutes and the reported acceleration −0.089 m/s² corresponds to 300 s. The official page image still needs direct inspection before this can be attributed to the printed NCTB source or used as a gold fixture.

**D04 remains OPEN.** No unit conversion allowlist is approved.

## 1. Source provenance

### R1 — Third-party-hosted copy purporting to be the NCTB Class 9–10 Physics textbook (2018 school year)

- PDF copy: https://www.sohopathi.com/wp-content/uploads/2018/07/Secondary-2018-Class-910-Physics-Class-9-10-BV-PDF-Web-.pdf
- Publisher stated inside the book: National Curriculum and Textbook Board, Bangladesh.
- Book states:
  - prescribed as Class 9–10 textbook from academic year 2018;
  - first publication September 2012;
  - revised edition publication September 2017;
  - NCTB copyright and free distribution.
- Contents table lists 14 chapters; Chapter 14 is “জীবন বাঁচাতে পদার্থবিজ্ঞান”.
- Relevant extracted lines: 27–66 (publisher/edition), 97–118 (contents), 405–420 (unit symbol rules), 1218–1232 (km/hour to m/s), 1242–1278 (miles/hour conversion and deceleration), 1280–1295 (km/s and cm example), 1344–1390 (150 km/hour and 10 km/s).
- Reliability: candidate textbook content; the file is hosted on a third-party domain and this audit did not independently acquire the original official PDF, verify its hash or inspect the relevant page images. Publisher/imprint text is taken from the extracted copy. Treat all vocabulary/examples/page claims as provisional until official-source verification.

### R2 — Current Class 9–10 Motion chapter transcription

- URL: https://zntext.com/learn/nctb/c9-10/physics/ch02
- Retrieved source identifies:
  - NCTB Class 9–10 Physics;
  - printed pages 32–61;
  - last updated 9 October 2026;
  - claims to reproduce the exact printed textbook text.
- It reproduces:
  - 60 km/hour → 16.67 m/s;
  - 60 miles/hour and 5 minutes → 26.8 m/s and −0.089 m/s² using 300 s;
  - 1 mile = 1.6 km = 1600 m;
  - 1.5 km/s and 10 cm stopping distance → 11,250,000 m/s²;
  - 150 km/hour → 41.67 m/s;
  - 10 km/s orbital-speed discussion and the constant-g model warning.
- Reliability: secondary transcription, not a verified official PDF page image.
- Use: useful to identify textbook vocabulary and likely examples; not sufficient by itself for gold answer fixtures.

### R3 — Bangladesh Open University HSC Physics 1st Paper, Unit 2

- URL: https://www.ebookbou.edu.bd/Books/Text/OS/HSC/hsc_1871/Unit-02.pdf
- Publisher/host: Bangladesh Open University.
- Relevant extracted lines: 3062–3074 (angular acceleration units), 3081–3123 (50 km h⁻¹ to 13.89 m s⁻¹), 3149–3180 (rad/s, rad/hr options), 3318–3345 (1 min, 45 rotations, 40 cm and centripetal acceleration), 3373–3378 (scientific notation and angular acceleration).
- Reliability: official BOU learning resource; HSC regional evidence, not an NCTB textbook.

### R4 — NIST Handbook 133 (2026), Appendix E

- URL: https://www.nist.gov/system/files/documents/2025/12/23/2026_NIST_HB133_AppendixE-20251222.pdf
- Findings:
  - international mile = 1.609344 km exactly;
  - international foot = 0.3048 m exactly.
- Use: authoritative conversion definitions for the international mile and foot.

## 2. Textbook-confirmed unit vocabulary

### 2.1 NCTB Class 9–10 textbook

| Textbook form | Meaning | Candidate canonical unit | Notes |
|---|---|---|---|
| km/hour | kilometre per hour | km/h → m/s | Textbook's literal notation |
| miles/hour | international mile per hour only if explicitly defined | mi/h → m/s | Must distinguish international mile from nautical mile |
| km/s | kilometre per second | km/s → m/s | High-speed example |
| m/s | metre per second | m/s | Canonical SI velocity |
| m/s² | metre per second squared | m/s² | Canonical SI acceleration |
| m | metre | m | Length |
| cm | centimetre | cm → m | Stopping distance |
| km | kilometre | km → m | Length |
| s | second | s | Time |
| minutes | minute | min → s | Time |
| hour | hour | h → s | Time |
| gm / kg | gram / kilogram | g / kg | Mass, not part of kinematics input |

Bengali words used in the surrounding text include:
- কিলোমিটার;
- মাইল;
- মিটার;
- সেন্টিমিটার;
- সেকেন্ড;
- মিনিট;
- ঘণ্টা.

The textbook also teaches unit-symbol rules:
- unit symbols are written upright, not italic;
- symbols are lowercase except those derived from proper names;
- prefixes attach directly to unit symbols (km, not k m);
- unit symbols are not pluralized;
- quantity number and unit should remain together on one line where possible.

These rules are useful for canonical output formatting, but user input parsing may accept a bounded set of common variants.

### 2.2 BOU HSC notation

| Textbook form | Meaning | Model classification |
|---|---|---|
| km h⁻¹ | kilometre per hour | Linear velocity |
| m s⁻¹ | metre per second | Linear velocity |
| rad s⁻¹ | radian per second | Angular velocity |
| rad/s² or rad s⁻² | radian per second squared | Angular acceleration |
| rad/hr | radian per hour | Angular velocity |
| cm/s | centimetre per second | Linear speed |
| cm² | square centimetre | Area |
| cm, m, km | length | Length |
| min, s | time | Time |
| 5.2×10⁻¹¹ m | scientific notation for length | Numeric token + length unit |
| 2.20×10⁶ m s⁻¹ | scientific notation for speed | Numeric token + linear velocity unit |

The BOU HSC resource demonstrates that the parser needs both slash notation and product-with-negative-exponent notation. It must also distinguish angular quantities from linear quantities even though radians are dimensionless in SI dimensional algebra.

### 2.3 Ambiguous compact forms

The text extraction may render m s⁻¹ as ms⁻¹ when whitespace is lost. This is dangerous:
- m s⁻¹ means metre per second;
- ms⁻¹ could be read as inverse millisecond if the space/prefix boundary is not preserved.

Likewise:
- km h⁻¹ is a product with negative exponent;
- kmh⁻¹ without a separator is ambiguous;
- m/s² and m s⁻² are clear alternatives;
- m/s and ms are different.

Do not accept compact forms such as ms⁻¹ or kmh⁻¹ without a context-sensitive grammar and an explicit alias decision.

## 3. Conversion examples and source discrepancy

### 3.1 60 km/hour

NCTB example:
- 60 km/hour;
- convert 60 × 1000 / (60 × 60);
- result 16.67 m/s.

Exact factor:
- 1 km/h = 1000/3600 m/s = 5/18 m/s.
- 60 km/h = 100/6 m/s = 16.666… m/s.
- 16.67 m/s is a correct rounded result.

### 3.2 150 km/hour

NCTB example:
- 150 km/hour;
- result 41.67 m/s.
- Exact: 150 × 5/18 = 41.666… m/s.
- The reported 41.67 m/s is a correct rounded result.

### 3.3 50 km h⁻¹

BOU example:
- 50 km h⁻¹;
- conversion uses 50 × 1000 / (60 × 60);
- result 13.89 m s⁻¹.
- Exact: 50 × 5/18 = 13.888… m/s.
- The reported 13.89 m/s is a correct rounded result.

### 3.4 60 miles/hour discrepancy

NCTB text states:
- 1 mile = 1.6 km = 1600 m;
- 60 miles/hour;
- reported converted speed = 26.8 m/s.

Arithmetic:
- using the written approximation: 60 × 1600 / 3600 = 26.666… m/s, which rounds to 26.7 m/s at three significant figures;
- using the exact international mile: 60 × 1609.344 / 3600 = 26.8224 m/s, which rounds to 26.8 m/s at three significant figures.

Conclusion:
- the reported 26.8 m/s agrees with the exact international mile;
- it does not agree with the stated 1.6 km/1600 m approximation;
- this is a source inconsistency between the written approximation and the reported result.

MindLoom must:
- use the exact international mile conversion factor for canonical conversion;
- preserve a textbook's stated approximate factor if teaching the textbook's own method;
- label the source approximation and show the difference rather than silently treating 1.6 km as exact.

### 3.5 5-minute stopping example: OCR conflict

The question states 5 minutes. The extracted 2018 PDF text shows a denominator of 60 s in the acceleration formula, but the reported result is −0.089 m/s². The 2026 chapter transcription shows 300 s, which is consistent with 5 minutes and with the reported result.

- 26.8/60 = 0.4466… m/s², not 0.089.
- 26.8/300 = 0.0893… m/s², which rounds to 0.089.

The most likely explanation is OCR/text extraction error in the older PDF copy, but the original page image has not been visually confirmed. Do not use the denominator as a gold fixture until the official printed page is inspected.

## 4. Correction to Batch 49 textbook-edition interpretation

The NCTB-published 2018 Class 9–10 Physics book:
- states it was prescribed from academic year 2018;
- first published September 2012;
- revised edition published September 2017;
- lists 14 chapters;
- lists Chapter 14 as “জীবন বাঁচাতে পদার্থবিজ্ঞান”.

Therefore the 2026–2027 secondary index's Chapter 14 “Physics to Save Life” is not historically new. The 2026 guide's 13-chapter list conflicts with the NCTB-published 2018 book's 14-chapter contents.

What remains unknown:
- whether the official 2026–2027 textbook has the same 14 chapters;
- whether the 2026 guide omitted a chapter or describes a different edition;
- whether the 2026–2027 Motion chapter changed examples/notation;
- whether the new textbook's page count/content is the same as the 2018 book.

The official 2026–2027 PDF still needs page-by-page comparison. No canonical taxonomy change is justified yet.

## 5. Candidate kinematics unit registry refinement

Candidate aliases based on actual textbook usage:

### Linear velocity
- m/s
- km/hour
- km/h
- km h⁻¹
- miles/hour
- mi/h
- mph (only when international mile is explicit)
- km/s
- cm/s
- m s⁻¹ (only with a clear separator/grammar)

### Linear acceleration
- m/s²
- m/s^2
- m s⁻²
- km/h/s
- cm/s²

### Time
- s
- second
- sec (text alias only)
- min
- minute
- h
- hour
- ঘণ্টা
- মিনিট
- সেকেন্ড

### Length/displacement
- m
- cm
- km
- metre/meter
- centimetre/centimeter
- kilometre/kilometer
- মিটার
- সেন্টিমিটার
- কিলোমিটার

### Angular units (separate model scope)
- rad/s
- rad s⁻¹
- rad/hr
- rad/s²
- rad s⁻²

Do not pass angular units into the linear-kinematics capability. A separate angular/circular-motion capability must validate the angular semantic type.

## 6. Exact conversion factors supported by sources

| Source unit | Canonical unit | Exact factor | Evidence/notes |
|---|---|---:|---|
| km/h | m/s | 5/18 | Exact 1000 m / 3600 s |
| international mi/h | m/s | 1397/3125 | Exact 1609.344 m / 3600 s |
| km/s | m/s | 1000 | SI prefix |
| cm/s | m/s | 1/100 | SI prefix |
| cm/s² | m/s² | 1/100 | SI prefix |
| min | s | 60 | Exact |
| h | s | 3600 | Exact |
| km | m | 1000 | SI prefix |
| cm | m | 1/100 | SI prefix |
| rad/hr | rad/s | 1/3600 | Angular unit; separate capability |

The 2026 NIST Handbook 133 Appendix E lists the international mile as exactly 1.609344 km and the international foot as exactly 0.3048 m.

The factors are evidence-backed candidates. They are not an approved MindLoom conversion allowlist until D04 is accepted.

## 7. Model and routing consequences

- A value written in km/hour must not be passed directly to a field named initial_velocity_m_s.
- A value written in miles/hour must carry a specific mile definition or an explicit international-mile default approved by D04.
- km/s examples can be numerically converted to m/s, but the question may be an orbital/gravity model problem and must still be routed by model assumptions.
- cm/s and m/s are both linear-speed units; the physical dimension matches, but the field role still distinguishes speed from signed velocity.
- rad/s and rad/hr are angular-velocity units, not linear velocity.
- rad/s² is angular acceleration, not linear acceleration.
- cm² is area and should never be accepted as a length.
- The unit registry must validate dimension and semantic role, not just string similarity.

## 8. Required acceptance corpus additions

No tests were added or run. Add these as future source-tagged fixtures after official PDF review:

| ID | Textbook expression | Expected canonical evidence |
|---|---|---|
| TV-01 | 60 km/hour | 60 km/h; exact 5/18 conversion; 16.666… m/s |
| TV-02 | 150 km/hour | 150 km/h; 41.666… m/s |
| TV-03 | 50 km h⁻¹ | 50 km/h; 13.888… m/s |
| TV-04 | 60 miles/hour | International mile must be explicit; 26.8224 m/s |
| TV-05 | 1 mile = 1.6 km | Source approximation only; not canonical exact factor |
| TV-06 | 1.5 km/s | 1500 m/s; preserve source magnitude |
| TV-07 | 10 km/s | 10000 m/s, but route by orbital/gravity model semantics |
| TV-08 | 10 cm | 0.1 m |
| TV-09 | 40 cm | 0.4 m |
| TV-10 | 5 min | 300 s |
| TV-11 | 1 min | 60 s |
| TV-12 | 9.8 m/s² | Linear acceleration constant with source/assumption metadata |
| TV-13 | 13.89 m s⁻¹ | Parse whitespace/product exponent notation |
| TV-14 | 1.74 rad s⁻¹ | Angular velocity; reject from linear handler |
| TV-15 | rad/hr | Angular velocity; exact time conversion only in angular capability |
| TV-16 | 30 cm² | Area; reject from length/velocity/acceleration fields |
| TV-17 | 2.20×10⁶ m s⁻¹ | Scientific notation + compound unit; preserve three significant digits |
| TV-18 | ms⁻¹ with lost whitespace | Ambiguous; do not guess metre/second vs inverse millisecond |

## 9. Recommendation

1. Use the textbook vocabulary to expand candidate aliases, not to approve every alias.
2. Preserve the source's raw unit string and the exact canonical unit separately.
3. Store exact conversion factors as rational values.
4. Keep textbook approximations as source-specific teaching evidence, not canonical conversion definitions.
5. Flag the 60 mph example as a source arithmetic discrepancy until the official page image is inspected.
6. Treat the older PDF's 60 s vs current transcription's 300 s as an OCR/page-image conflict; do not make it a gold fixture yet.
7. Correct Batch 49's wording: “Physics to Save Life” is not historically new; the 2018 NCTB book already lists it as Chapter 14.
8. Keep angular units outside the linear-kinematics capability.
9. Do not install a general unit library for this narrow list; revisit only if measured coverage requires it.
10. Keep D04 OPEN until an owner approves the exact alias, unit, conversion and ambiguity policy.

**D04 remains OPEN.** This batch provides candidate vocabulary from third-party copies/transcriptions, official BOU material and NIST conversion references. The apparent textbook discrepancy is not yet confirmed against an official NCTB page image; no production registry is approved.

## 10. Next research sequence

1. Obtain and visually inspect the official 2026–2027 Physics PDF, especially the Motion chapter and mile conversion page.
2. Compare the 2018 and 2026–2027 textbook contents and Motion examples.
3. Reconcile the NCTB PDF's 60 s OCR extraction against the 300 s transcription.
4. Build the versioned unit-alias table with source IDs, exact rational factors and dimensions.
5. Prepare D04 owner decision brief after all ambiguity cases are reviewed.

**Audit statement:** research/documentation only. No code, tests, dependencies, database, merge or deployment changed.


---

## Source-provenance correction — Batch 142 / 2026-12-25

The term “textbook-confirmed” in the original status was too strong. The two textbook sources used in this document are:
- a third-party-hosted 2018 PDF copy that identifies NCTB as publisher;
- a third-party 2026 chapter transcription that claims exact printed text.

Neither source was acquired from the official NCTB listing and visually verified against the official PDF page images in this audit. The 2026 NCTB metadata repository separately reports zero human-verified items, so it cannot upgrade these transcriptions to official evidence.

Accordingly:
- all NCTB-derived unit vocabulary and examples in this document are CANDIDATE / THIRD_PARTY_SOURCE until official page-image review;
- the 60 mph conversion discrepancy is an apparent conflict between extracted/transcribed text, not a confirmed NCTB printing error;
- the 60 s vs 300 s conflict is a transcription/OCR conflict, not an established official source error;
- the 14-chapter comparison is a third-party-copy/index discrepancy, not a verified edition-history conclusion;
- the BOU HSC source remains official BOU educational evidence, not NCTB SSC evidence;
- NIST factors remain authoritative metrology evidence independent of textbook transcription.

No source-derived value from this document may be marked `NCTB_VERIFIED` until the exact official edition, PDF hash and page image have been checked by a human reviewer.
