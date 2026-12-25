# 142 — Collision-Tested Kinematics Unit/Alias Table & NCTB Term-Adjudication Review Queue (Batch 139)

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 139 — Unit registry collision matrix and bilingual term review packet  
**Document ID:** MINDLOOM-UNIT-ALIAS-ADJUDICATION-142  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — candidate registry only; Bangla textbook terms not human-verified  
**Parents:** 60, 72, 82, 83, 138, 140, 141  
**Scope:** create a collision-tested first-slice kinematics unit/alias table with exact rational factors, alias classes, source provenance and reviewer fields; prepare a page-targeted NCTB bilingual term-adjudication queue without treating OCR/third-party data as authoritative.  
**Change type:** Documentation only. No code, tests, dependencies, database, merge or deployment changed.

---

## 0. Executive conclusion

This batch creates a concrete candidate registry, but it does **not** approve any unit alias or Bangla semantic term.

Three evidence tiers are kept separate:

1. **Normative measurement evidence:** BIPM/NIST rules and exact SI relationships establish unit symbols, notation and conversion factors.
2. **Locale evidence:** CLDR 49 establishes Bangla default/native numbering profiles; it does not establish Bangla Physics terminology.
3. **Textbook terminology evidence:** NCTB 2026 metadata gives likely printed/PDF page pointers for relevant terms, but the metadata is OCR-derived and every item remains `verified:false`. The official scanned PDF could not be downloaded/opened for page-image review in this audit. No NCTB term is therefore marked human-verified.

A privately published 2025 “Parallel Text” was encountered during research but excluded from the authoritative term corpus because it is a third-party copyrighted guide, not the NCTB textbook. It may not be used as proof of official NCTB wording.

---

## 1. Evidence provenance and review status

### 1.1 Standards sources

| Source | Use | Evidence status |
|---|---|---|
| BIPM SI Brochure 9th edition, V3.02 | SI symbols, case, prefixes, number/unit spacing, solidus syntax | Normative standards source |
| NIST SP 811 Appendix B | International foot/mile distinctions and conversion-rounding principles | Government metrology guide |
| CLDR 49 Bangla locale | `latn` default, `beng` native, decimal/group symbols and grouping patterns | Locale data source |
| Unicode UAX #15 | NFC/NFKC and compatibility-normalization behavior | Unicode standard |

### 1.2 NCTB source state

The NCTB website's official 2025 secondary textbook listing confirms the Board publishes annual textbook listings and archives. The 2026 Physics PDF was located through a third-party metadata repository that records:
- 2026 edition;
- Bangla and English PDFs;
- source listing URL on NCTB;
- 366 pages;
- Bangla PDF with no text layer (scanned images);
- retrieval date 2026-11-07;
- SHA-256 metadata;
- all extracted structure items `verified:false`.

The third-party metadata repository explicitly states that the book text belongs to NCTB and its data contains structure/page pointers, not textbook body text. It also reports zero human-verified items.

The official NCTB 2026 listing and PDF page images could not be directly opened/downloaded in this audit. Therefore:
- the page numbers below are review targets only;
- OCR titles are not authoritative proof of terminology;
- no definition is quoted or certified;
- D20 remains OPEN until a named human reviews the official PDF page image.

### 1.3 Candidate review queue from NCTB metadata

The metadata points to these likely pages in the 2026 Bangla Physics book:

| Candidate item | Printed page | PDF page | Metadata status | Review target |
|---|---:|---:|---|---|
| 1.5.1 পরিমাপের একক | 15 | 20 | verified=false | unit symbols/names |
| 1.5.2 উপসর্গ বা গুণিতক | 17 | 22 | verified=false | prefix spelling/case |
| 1.5.3 মাত্রা | 18 | 23 | verified=false | dimension terminology |
| 1.5.4 বৈজ্ঞানিক প্রতীক ও সংকেত | 19 | 24 | verified=false | exponent/scientific notation |
| 2.4 দূরত্ব ও সরণ | 39 | 44 | verified=false | distance/displacement distinction |
| 2.5 দ্রুতি এবং বেগ | 40 | 45 | verified=false | speed/velocity distinction |
| 2.6 ত্বরণ | 43 | 48 | verified=false | acceleration definition and sign |
| Chapter 2 opening | 32 | 37 | verified=false | motion/reference frame context |

The English edition has different printed/PDF offsets and must be reviewed separately. Do not copy Bangla page numbers to English edition records.

---

## 2. Canonical unit registry candidate

### 2.1 Registry fields

Every unit record must contain:

- `unit_id`;
- `canonical_symbol`;
- `dimension_vector`;
- `quantity_kind_constraints`;
- exact factor numerator/denominator to canonical SI;
- canonical SI unit ID;
- alias IDs (never one untyped string list);
- alias class;
- locale/script;
- case-sensitivity;
- normalization profile;
- source reference;
- exact source revision/URL;
- approval state;
- reviewer IDs and dates;
- collision set;
- ambiguity/error policy;
- registry version and digest.

### 2.2 Candidate canonical units and factors

| Unit ID | Canonical symbol | Dimension | Exact SI factor | Scope recommendation | Evidence |
|---|---|---|---:|---|---|
| `TIME_SECOND` | s | T | 1 | include | SI base unit |
| `TIME_MINUTE` | min | T | 60 | include | accepted non-SI time unit |
| `TIME_HOUR` | h | T | 3600 | include | accepted non-SI time unit |
| `TIME_MILLISECOND` | ms | T | 1/1000 | optional | SI prefix + second |
| `LENGTH_METRE` | m | L | 1 | include for unit reference | SI base unit |
| `LENGTH_KILOMETRE` | km | L | 1000 | include for conversion | SI prefix + metre |
| `LENGTH_CENTIMETRE` | cm | L | 1/100 | optional | SI prefix + metre |
| `VELOCITY_METRE_PER_SECOND` | m/s | L·T⁻¹ | 1 | include | derived SI unit |
| `VELOCITY_KILOMETRE_PER_HOUR` | km/h | L·T⁻¹ | 5/18 | include | exact 1000/3600 |
| `VELOCITY_CENTIMETRE_PER_SECOND` | cm/s | L·T⁻¹ | 1/100 | optional | exact prefix factor |
| `VELOCITY_FOOT_PER_SECOND_INTL` | ft/s | L·T⁻¹ | 381/1250 | optional | international foot |
| `VELOCITY_MILE_PER_HOUR_INTL` | mi/h | L·T⁻¹ | 1397/3125 | optional | international mile |
| `ACCELERATION_METRE_PER_SECOND_SQUARED` | m/s² | L·T⁻² | 1 | include | derived SI unit |
| `ACCELERATION_CENTIMETRE_PER_SECOND_SQUARED` | cm/s² | L·T⁻² | 1/100 | optional | exact prefix factor |
| `ACCELERATION_FOOT_PER_SECOND_SQUARED_INTL` | ft/s² | L·T⁻² | 381/1250 | optional | international foot |
| `ACCELERATION_KILOMETRE_PER_HOUR_SQUARED` | km/h² | L·T⁻² | 1/12960 | optional | exact 1000/3600² |
| `ACCELERATION_KILOMETRE_PER_HOUR_SECOND` | km/(h·s) | L·T⁻² | 5/18 | optional | explicit denominator grouping |

All factors are exact rational candidates. They must be stored as numerator/denominator, not rounded binary floats. The exact factor is not the same as the displayed measurement precision.

### 2.3 Alias register — candidate, not approved

The table separates symbols from names and colloquial forms. Alias class is part of the match result.

| Alias ID | Unit ID | Candidate alias | Alias class | Locale | Case | Status |
|---|---|---|---|---|---|---|
| A-S-001 | TIME_SECOND | `s` | SI_SYMBOL | und | sensitive | candidate |
| A-S-002 | TIME_SECOND | second | ENGLISH_NAME | en | insensitive | candidate |
| A-S-003 | TIME_SECOND | seconds | ENGLISH_NAME | en | insensitive | candidate |
| A-S-004 | TIME_SECOND | সেকেন্ড | BANGLA_NAME | bn | exact/NFC | candidate |
| A-M-001 | TIME_MINUTE | `min` | ACCEPTED_UNIT_SYMBOL | und | sensitive | candidate |
| A-M-002 | TIME_MINUTE | minute/minutes | ENGLISH_NAME | en | insensitive | candidate |
| A-M-003 | TIME_MINUTE | মিনিট | BANGLA_NAME | bn | exact/NFC | candidate |
| A-H-001 | TIME_HOUR | `h` | ACCEPTED_UNIT_SYMBOL | und | sensitive | candidate |
| A-H-002 | TIME_HOUR | hour/hours | ENGLISH_NAME | en | insensitive | candidate |
| A-H-003 | TIME_HOUR | ঘণ্টা/ঘন্টা | BANGLA_NAME | bn | exact/NFC | candidate |
| A-MS-001 | TIME_MILLISECOND | `ms` | SI_PREFIX_SYMBOL | und | sensitive | optional |
| A-MS-002 | TIME_MILLISECOND | millisecond(s) | ENGLISH_NAME | en | insensitive | optional |
| A-MET-001 | LENGTH_METRE | `m` | SI_SYMBOL | und | sensitive | candidate |
| A-MET-002 | LENGTH_METRE | metre/meter | ENGLISH_NAME | en | insensitive | candidate |
| A-MET-003 | LENGTH_METRE | মিটার | BANGLA_NAME | bn | exact/NFC | candidate |
| A-KM-001 | LENGTH_KILOMETRE | `km` | SI_PREFIX_SYMBOL | und | sensitive | candidate |
| A-KM-002 | LENGTH_KILOMETRE | kilometre/kilometer | ENGLISH_NAME | en | insensitive | candidate |
| A-KM-003 | LENGTH_KILOMETRE | কিলোমিটার | BANGLA_NAME | bn | exact/NFC | candidate |
| A-KM-004 | LENGTH_KILOMETRE | কিমি | LOCALIZED_ABBREVIATION | bn | exact/NFC | pending |
| A-CM-001 | LENGTH_CENTIMETRE | `cm` | SI_PREFIX_SYMBOL | und | sensitive | optional |
| A-CM-002 | LENGTH_CENTIMETRE | centimetre/centimeter | ENGLISH_NAME | en | insensitive | optional |
| A-CM-003 | LENGTH_CENTIMETRE | সেন্টিমিটার | BANGLA_NAME | bn | exact/NFC | optional |
| A-V-001 | VELOCITY_METRE_PER_SECOND | `m/s` | DERIVED_UNIT_SYMBOL | und | sensitive | candidate |
| A-V-002 | VELOCITY_METRE_PER_SECOND | metre per second / meter per second | ENGLISH_NAME | en | insensitive | candidate |
| A-V-003 | VELOCITY_METRE_PER_SECOND | মিটার প্রতি সেকেন্ড | BANGLA_NAME | bn | exact/NFC | pending |
| A-V-004 | VELOCITY_METRE_PER_SECOND | মিটার/সেকেন্ড | BANGLA_SYMBOL_ALIAS | bn | exact/NFC | pending |
| A-VK-001 | VELOCITY_KILOMETRE_PER_HOUR | `km/h` | DERIVED_UNIT_SYMBOL | und | sensitive | candidate |
| A-VK-002 | VELOCITY_KILOMETRE_PER_HOUR | kilometre per hour / kilometer per hour | ENGLISH_NAME | en | insensitive | candidate |
| A-VK-003 | VELOCITY_KILOMETRE_PER_HOUR | কিলোমিটার প্রতি ঘণ্টা | BANGLA_NAME | bn | exact/NFC | pending |
| A-VK-004 | VELOCITY_KILOMETRE_PER_HOUR | কিমি/ঘণ্টা | BANGLA_SYMBOL_ALIAS | bn | exact/NFC | pending |
| A-A-001 | ACCELERATION_METRE_PER_SECOND_SQUARED | `m/s²` | DERIVED_UNIT_SYMBOL | und | sensitive | candidate |
| A-A-002 | ACCELERATION_METRE_PER_SECOND_SQUARED | `m/s^2` | ASCII_TYPED_SYMBOL | und | sensitive | candidate |
| A-A-003 | ACCELERATION_METRE_PER_SECOND_SQUARED | metre per second squared / meter per second squared | ENGLISH_NAME | en | insensitive | candidate |
| A-A-004 | ACCELERATION_METRE_PER_SECOND_SQUARED | মিটার প্রতি সেকেন্ড বর্গ | BANGLA_NAME | bn | exact/NFC | pending |
| A-AK-001 | ACCELERATION_KILOMETRE_PER_HOUR_SQUARED | `km/h²` | DERIVED_UNIT_SYMBOL | und | sensitive | optional |
| A-AKS-001 | ACCELERATION_KILOMETRE_PER_HOUR_SECOND | `km/(h·s)` | EXPLICIT_COMPOUND_SYMBOL | und | sensitive | optional |

This table is a review inventory. No Bangla abbreviation or word alias is approved merely because it appears here.

### 2.4 Explicitly disabled aliases in v1

| Alias | Why disabled |
|---|---|
| `sec` | common shorthand but not canonical SI symbol; only enable as a reviewed natural-language alias if needed |
| `hr` | noncanonical shorthand; use `h` or word “hour” |
| `mps` | noncanonical/ambiguous shorthand for m/s |
| `kmph` | colloquial shorthand; use `km/h` |
| `mph` | colloquial shorthand; use `mi/h` only if international mile is explicit |
| `km/h/s` | repeated solidus without brackets; ambiguous |
| `mph/s` | colloquial compound plus repeated solidus; ambiguous |
| `g` | gram vs standard gravity vs variable; exclude from first kinematics profile |
| `gₙ` | standard gravity constant; not a unit alias in this profile |
| `mi_survey` | U.S. survey mile; separate unit, not international mile |
| `ft_survey` | U.S. survey foot; separate unit, not international foot |
| `মি` | short Bangla abbreviation can be ambiguous; pending textbook review |
| `সে` | short Bangla abbreviation can be ambiguous; pending textbook review |

---

## 3. Collision matrix and deterministic outcomes

| Collision | Example | Risk | Required parser behavior |
|---|---|---|---|
| metre vs variable | `m = 5` / `5 m` | variable token mistaken for unit | require number-unit adjacency/field context |
| milli vs metre product | `ms` / `m s` | factor 1/1000 vs product of metre and second | preserve whitespace/product operator |
| milli vs mega | `m` / `M` | 10⁻³ vs 10⁶ prefix | case-sensitive symbol parsing |
| second vs siemens | `s` / `S` | different dimensions | case-sensitive symbol parsing |
| hour vs hecto prefix | `h` / `hPa` | standalone hour vs attached prefix | prefix only as part of a unit token |
| international vs survey foot | `ft` vs survey foot | different exact lengths | international default only if source context permits; survey requires explicit alias |
| international vs survey mile | `mi` vs survey mile | different exact lengths | international default only if explicit/approved |
| speed vs velocity | `m/s` | same dimension, different semantic type | unit cannot decide scalar/vector role |
| distance vs displacement | `m` | same dimension, different semantic type | semantic assignment required |
| acceleration slash collision | `km/h/s` | repeated solidus | reject/clarify |
| hour-squared vs per-hour-per-second | `km/h²` vs `km/(h·s)` | exact factor differs by 3,600 | never normalize one to the other |
| colloquial mph | `mph` | could mean international mi/h or unspecified mile | disabled unless explicit mapping approved |
| standard gravity vs gram | `g` | unit/constant/variable ambiguity | disabled |
| prefix/case | `Km/h` vs `km/h` | invalid case changes meaning | reject invalid symbol case |
| exponent syntax | `m/s²` vs `m/s^2` | Unicode vs ASCII typed exponent | accept only two explicit grammar productions |
| Bangla grouping | `১,২৩,৪৫৬` | 3-2 vs 3-3 grouping | explicit CLDR native profile |
| Latin grouping | `1,234,567` | 3-3 vs 3-2 grouping | explicit CLDR default profile |

### 3.1 Unit parser must not fuzzy-match

- No edit-distance matching for symbols.
- No casefolding canonical symbols.
- No dropping punctuation or superscripts.
- No “remove all spaces/slashes then match”.
- No arbitrary SI-prefix expansion at runtime.
- No implicit conversion from `mph` to `mi/h`.
- No conversion from `g` to 9.80665 m/s².
- Unknown aliases must return UNIT_ALIAS_UNKNOWN/AMBIGUOUS, not nearest-match silently.

---

## 4. Bilingual Physics term adjudication corpus

This is a candidate review corpus. The OCR metadata identifies the chapter headings/pages but all items remain unverified. A reviewer must inspect the official PDF image, not the OCR output or a private guide.

| Term ID | Candidate Bangla term | Candidate English concept | Semantic distinction to review | NCTB page target | Status |
|---|---|---|---|---|---|
| TERM-001 | দ্রুতি | speed | scalar magnitude; distance/time | Ch2, 2.5, printed 40 / PDF 45 | OCR pointer only |
| TERM-002 | বেগ | velocity | vector; displacement/time; direction | Ch2, 2.5, printed 40 / PDF 45 | OCR pointer only |
| TERM-003 | দূরত্ব | distance | scalar path length | Ch2, 2.4, printed 39 / PDF 44 | OCR pointer only |
| TERM-004 | সরণ | displacement | vector change from initial to final position | Ch2, 2.4, printed 39 / PDF 44 | OCR pointer only |
| TERM-005 | ত্বরণ | acceleration | vector rate of velocity change | Ch2, 2.6, printed 43 / PDF 48 | OCR pointer only |
| TERM-006 | মন্দন | deceleration/retardation | acceleration relative to velocity direction; not simply a<0 | exact page not established | pending |
| TERM-007 | আদিবেগ / প্রাথমিক বেগ | initial velocity | signed vector component at initial time | exact page not established | pending |
| TERM-008 | শেষবেগ / অন্তিম বেগ | final velocity | signed vector component at final time | exact page not established | pending |
| TERM-009 | গড় দ্রুতি | average speed | total distance / elapsed time | Ch2, 2.5, printed 40 / PDF 45 | OCR pointer only |
| TERM-010 | গড় বেগ | average velocity | displacement / elapsed time | Ch2, 2.5, printed 40 / PDF 45 | OCR pointer only |
| TERM-011 | সমবেগ | uniform velocity | constant vector, not merely constant speed | chapter 2 relevant pages | pending |
| TERM-012 | সমদ্রুতি | uniform speed | constant scalar speed; direction may change | chapter 2 relevant pages | pending |
| TERM-013 | সমত্বরণ | uniform acceleration | constant acceleration vector | chapter 2 relevant pages | pending |
| TERM-014 | প্রসঙ্গ কাঠামো | reference frame | position/velocity are frame-relative | Ch2 opening, printed 32 / PDF 37 | OCR pointer only |
| TERM-015 | ধনাত্মক/ঋণাত্মক দিক | positive/negative direction | coordinate-axis convention | relevant motion pages | pending |

### 4.1 Important review warning

The candidate table intentionally does not assert that every candidate phrase is printed exactly in the 2026 NCTB book. Some entries are semantic concepts needed by MindLoom, but the exact Bangla textbook form/page has not been confirmed.

For example:
- `মন্দন` may be used in teaching material, but this audit has not verified its exact occurrence or official definition in the current NCTB edition.
- `আদিবেগ`, `প্রাথমিক বেগ`, `শেষবেগ` and `অন্তিম বেগ` must be verified against the actual textbook page.
- `সমদ্রুতি` must not be introduced as an official term unless found on a reviewed source page.

### 4.2 Human-review record

For each term, a reviewer must record:
- official PDF source URL;
- book edition and language;
- file SHA-256;
- printed page and PDF page;
- page-image hash;
- exact short term occurrence;
- surrounding context sufficient to resolve meaning;
- matching English-edition term/page;
- scalar/vector classification;
- dimension;
- sign/direction requirement;
- reviewer name/role/date;
- second reviewer adjudication if ambiguous;
- verified=true only after human page-image review.

OCR output can propose candidate terms and page pointers; it cannot set verified=true.

### 4.3 Copyright handling

- Keep only short terminology labels, source page pointers and semantic metadata in the registry.
- Do not copy textbook definitions, examples, exercises or body text into the MindLoom unit registry.
- Link the learner to the official page for the full text.
- The source book's rights statement remains in force even if the PDF is freely downloadable.

---

## 5. Unit/term registry review workflow

1. Create the static candidate rows with status `CANDIDATE`.
2. Verify symbols and exact factors against BIPM/NIST.
3. Review alias class and collision behavior.
4. Retrieve the exact NCTB PDF edition and compute SHA-256.
5. Inspect page images for each term; do not rely on OCR-only metadata.
6. Compare Bangla and English edition page meanings.
7. Have a Physics reviewer classify quantity semantics and a Bangla reviewer adjudicate terminology.
8. Have a metrology reviewer approve unit symbols/factors and a separate reviewer approve locale grammar.
9. Mark each alias/term independently; do not set a whole registry to verified because one row passed.
10. Generate registry digest and bind it to QuantityEvidence and CCM.
11. Any change to alias mapping creates a new registry version and invalidates stale evidence receipts.

---

## 6. Proposed first-slice policy

Recommended D04/D19/D20 policy for owner review:

- Use a strict static allowlist; no general-purpose arbitrary unit expression parser.
- Start with s, min, h, m/s, km/h, m/s² and a small optional set only after review.
- Keep English/Bangla word aliases separate from symbols.
- Disable sec/hr/mps/kmph/mph/g/gₙ and ambiguous local abbreviations initially.
- Reject repeated-solidus unit expressions.
- Preserve exact rational conversion factors.
- Use CLDR `bn-latn`, `bn-beng` and `en-latn` profiles explicitly.
- No broad NFKC; token-aware digit/sign normalization only.
- Do not hard-map speed/velocity, distance/displacement or deceleration signs from units alone.
- Require official NCTB page-image review before claiming any candidate term is curriculum-authentic.

Owner decisions D04, D19 and D20 remain OPEN.

---

## 7. Exit state

| Area | Status |
|---|---|
| Candidate unit table | COMPLETE as draft |
| Alias class separation | SPECIFIED |
| Exact rational factors | DERIVED from standards; not owner-approved |
| Unit collision matrix | COMPLETE |
| Repeated-solidus aliases | DISABLED in candidate profile |
| CLDR locale profiles | SPECIFIED; D19 OPEN |
| NCTB 2026 page pointers | THIRD-PARTY OCR metadata only; verified=false |
| Official NCTB page-image review | NOT COMPLETED |
| Bangla term adjudication | PENDING |
| Private guide source | EXCLUDED from authoritative evidence |
| D04/D19/D20 approval | NONE |
| Code/tests/dependencies/database/merge/deployment | UNCHANGED |

**Final status:** IN_RESEARCH / DRAFT. This batch creates the first collision-tested unit/alias register and a page-targeted bilingual term-review queue. It does not certify the Bangla glossary or authorize runtime parsing.

---

## 8. References

### Standards and official sources

- BIPM SI Brochure: https://www.bipm.org/documents/20126/41483022/SI-Brochure-9-EN.pdf
- NIST SP 811 Appendix B: https://www.nist.gov/pml/special-publication-811/nist-guide-si-appendix-b-conversion-factors
- CLDR 49 Bangla locale: https://unicode.org/cldr/charts/49/summary/bn.html
- CLDR 49 Numbers specification: https://www.unicode.org/reports/tr35/tr35-79/tr35-numbers.html
- NCTB official 2025 secondary textbook listing/archive: https://nctb.portal.gov.bd/pages/static-pages/6922e0c0933eb65569e28767
- NCTB 2026 listing URL recorded by source metadata: https://nctb.gov.bd/pages/static-pages/695b99afc4774958d7b70612

### Third-party metadata used only for page pointers (not authority)

- [NCTB 2026 page-reference metadata repository](https://github.com/Imnasir-X/nctb-mcp) — its README/manifest states all extracted items remain `verified:false`, and that the Bangla PDF is scanned with no text layer.
- [NCTB metadata source manifest](https://github.com/Imnasir-X/nctb-mcp/blob/main/data/manifest.json)
- [NCTB Bangla Physics structural metadata](https://github.com/Imnasir-X/nctb-mcp/blob/main/data/physics-9-10-bn.json)

The metadata repository is not NCTB and is not used as proof of textbook definitions.


---

## Copyright/rights gate update — Batch 140

The NCTB Act 2018 section 16(2) has now been verified in the official BDLaws text and Gazette page image: copyright (`গ্রন্থস্বত্ব`) in all textbooks and other books published by the Board vests in the Board. The earlier contrary reading is corrected in document 97.

For the specific 2026 Physics edition, the remaining documentary check is whether the exact Bangla/English edition was published by the Board and whether any embedded third-party materials/translation rights are separately owned or licensed.

A preliminary Draft Copyright Rules 2026 is also available on the official Copyright Office storage. It is expressly a draft, not a final gazetted rule. Proposed educational exceptions in that draft are not permission for MindLoom's commercial OCR/RAG/embedding/model-training workflow.

Therefore:
- NCTB's statutory copyright ownership claim is strong if section 16(2)'s Board-publication condition is met;
- MindLoom remains UNLICENSED for full-text operations until a signed operation-specific licence is verified;
- official textbook page-image review may be conducted only under a rights-approved internal review basis;
- the current term-review queue must not store page images or textbook body text in a public corpus;
- OCR metadata remains a pointer only, not a verified term source.


---

## Metadata provenance addendum — Batch 142

The full third-party `nctb-mcp` manifest and Bangla/English Physics JSON were inspected in document 145.

- Both Physics editions contain 190 topic rows and 0 human-verified items.
- Bangla has 52 `agent_checked` rows, still `verified=false`; review flags include 2 OCR-digit-confusion, 5 number-from-English-pairing and 8 added-by-hand.
- English has 3 `agent_checked` rows, still `verified=false`; one OCR-uncertain flag.
- Bangla Chapter 2: printed 32–61 / PDF 37–66; English Chapter 2: printed 31–60 / PDF 36–65.
- Bangla 2.4/2.5/2.6: 39/44, 40/45, 43/48; English 2.4/2.5/2.6: 38/43, 39/44, 42/47.
- Bangla 2.6 `title_alt` is null; do not fill it from English without page-image review.
- The dataset's PDF hashes/file sizes are third-party assertions; MindLoom did not retrieve the PDF bytes or independently recompute the hashes.
- The metadata project states that textbook headings/objectives are copied and that its CC BY 4.0 metadata licence does not cover NCTB textbook content.

All candidate terms remain CANDIDATE/PENDING. No NCTB term is verified.


## CLDR display-alias separation — Batch 142

CLDR narrow/display forms `mph`, `kph`, `sec`, `মি/সেক`, `সেঃ` and `মিঃ` must not be treated as approved parser aliases. They may be recorded as `DISPLAY_ONLY_CANDIDATE` with the CLDR source and locale, but D04 approval is required before they can map to a unit ID.

Add `kph`, `hr`, `মি/সেক`, `সেঃ` and `মিঃ` to the disabled/pending alias inventory. Canonical unit symbols remain case-sensitive and distinct.
