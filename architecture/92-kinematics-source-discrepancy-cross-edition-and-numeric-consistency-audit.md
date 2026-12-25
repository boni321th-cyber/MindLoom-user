
# 92 — Kinematics Source-Discrepancy, Cross-Edition & Numerical-Consistency Audit

**Batch:** 89 — source discrepancy reconciliation for the Bangladesh kinematics corpus  
**Status:** IN_RESEARCH / DRAFT — cross-transcription conflict found; official 2026 page-image review remains unavailable  
**Scope:** 2018 NCTB Physics legacy PDF, 2026 NCTB metadata, secondary 2026/2027 transcriptions, arithmetic consistency, and safe promotion rules for the kinematics corpus.  
**Change type:** Documentation only. No application code, tests, dependencies, database, merge or deployment changed.

## 0. Executive result

This audit found a reproducible source-transcription conflict in the car-braking example:

- The problem statement says the car stops in **5 minutes**.
- One searchable PDF transcription renders the acceleration equation denominator as **60 s**.
- Another transcription of the same example renders it as **300 s**.
- The displayed result, approximately -0.089 m/s², is consistent with about 300 s and inconsistent with 60 s.

The conflict cannot be resolved by arithmetic alone. It could be a PDF text-extraction/OCR error, a transcription error, or an error in the printed source. The relevant 2026 official NCTB PDF is scanned and has no embedded text layer; its page image has not been inspected in this audit. Therefore no statement is made about which reading is printed in the 2026 edition.

A second numerical inconsistency exists in the same legacy transcription:
- it states 1 mile = 1.6 km = 1600 m;
- applying that stated conversion to 60 miles/hour gives 26.666... m/s, not 26.8 m/s;
- 26.8 m/s is consistent with using the international mile (1609.344 m) and rounding to three significant digits.

**Release decision:** keep the car example and bullet example as SOURCE_CONFLICT / UNVERIFIED fixtures. Do not promote either to curriculum gold or use them to define production physical input limits.

## 1. Source chain and edition separation

### 1.1 Legacy 2018 NCTB textbook PDF

A publicly searchable PDF hosted by Sohopathi identifies itself as the NCTB Class 9–10 Physics textbook prescribed from the 2018 academic year, revised edition published September 2017:
- PDF: https://www.sohopathi.com/wp-content/uploads/2018/07/Secondary-2018-Class-910-Physics-Class-9-10-BV-PDF-Web-.pdf
- The PDF text identifies the publisher as NCTB and states the 2018 academic-year prescription and September 2017 revised edition.
- Its searchable extraction places the car and bullet examples on printed page 47.
- This is a third-party-hosted copy of a legacy edition, not the current official 2026 file.

The parsed PDF evidence is available at:
- https://www.sohopathi.com/wp-content/uploads/2018/07/Secondary-2018-Class-910-Physics-Class-9-10-BV-PDF-Web-.pdf#page=52

The searchable extraction shows:
- the problem statement says 5 minutes;
- the equation line shows denominator 60 s;
- the final value is -0.089 m/s²;
- the bullet example gives 1.5 km/s and 10 cm and reports 11,250,000 m/s².

The web PDF page-image screenshot was not successfully retrieved in this research session. Therefore this is searchable-PDF text evidence, not a visually verified printed-page reading.

### 1.2 Independent legacy transcription

A second publicly indexed PDF copy of the older textbook reports the same 5-minute problem but displays 300 s in the equation:
- https://elearning.shikkhangon.com/uploads/lesson_files/84cbb446d1ca0ca481da7f753d5d5db4.pdf#page=52

Its searchable extraction renders the equation as:
a = (0 - 26.8 m/s) / 300 s ≈ -0.089 m/s².

This agrees with the stated 5-minute duration and the reported result. It does not prove the official 2026 printed page has the same expression.

### 1.3 Current 2026 NCTB metadata

The independent NCTB curriculum dataset records:
- edition: 2026;
- title: পদার্থবিজ্ঞান, নবম ও দশম শ্রেণি (২০২৬ শিক্ষাবর্ষের জন্য পরিমার্জিত);
- edition history: September 2012, September 2017, October 2024, October 2025 revisions;
- official-listing URL: https://nctb.gov.bd/pages/static-pages/695b99afc4774958d7b70612;
- official-file name: Secondary (BV)-2026_Class 9-10_Physics_compressed.pdf;
- file size: 106,445,726 bytes;
- SHA-256: a07b3b39443031be268dce826592b69fbea61adffc52cf6d5bea800abcdd004d;
- 366 PDF pages;
- no embedded text layer; text was obtained by OCR.

Dataset sources:
- https://github.com/Imnasir-X/nctb-mcp
- https://github.com/Imnasir-X/nctb-mcp/blob/main/data/manifest.json
- https://github.com/Imnasir-X/nctb-mcp/blob/main/data/physics-9-10-bn.json

The dataset's chapter 2 record gives printed pages 32–61 and PDF pages 37–66. Topic 2.6 acceleration points to printed page 43 / PDF page 48. The dataset records eight worked-example pointers for chapter 2, but its body text is not shipped. All records remain verified=false; the repository README reports zero human-verified items.

**Important:** metadata/page pointers are useful navigation evidence, not verification of the actual equation or worked-example wording. The 2018 printed page number must not be assumed to be the same page in the 2026 edition.

### 1.4 Secondary 2026/2027-labelled pages

The 2027-labelled NCTB Boi page and other secondary teaching sites are discovery sources only. They may reproduce, revise, or paraphrase older content. They do not establish that a given expression appears in the official 2026 or 2027 textbook.

The phrase “any three quantities” also appears in a website-added interactive solver/checkpoint context in the secondary transcription. It must not be presented as an official NCTB curriculum requirement. See docs 73, 74 and 91.

## 2. Car braking example — exact numerical reconciliation

The legacy source states:
- initial speed: 60 miles/hour;
- final speed: 0;
- stopping time: 5 minutes;
- a stated conversion 1 mile = 1.6 km = 1600 m;
- intermediate initial speed: 26.8 m/s;
- reported acceleration: approximately -0.089 m/s².

### 2.1 Time conversion

5 min × 60 s/min = 300 s.

Using the source's intermediate value 26.8 m/s:
a = (v - u) / t = (0 - 26.8) / 300 = -0.089333... m/s².

Rounded to three significant digits: -0.0893 m/s².

This is consistent with the source's reported -0.089 m/s².

### 2.2 What a 60-second denominator would imply

a = (0 - 26.8) / 60 = -0.446666... m/s².

That is five times the magnitude of the 300-second result. It is not consistent with the reported -0.089 m/s².

### 2.3 Mile-conversion inconsistency

Applying the source's stated approximation:
60 mile/hour × 1600 m/mile ÷ 3600 s/hour = 26.666... m/s.

This rounds to 26.7 m/s at three significant figures, not 26.8 m/s.

Using the international mile exactly:
1 mile = 1609.344 m;
60 mph = 26.8224 m/s,
which rounds to 26.8 m/s.

Therefore the legacy worked example combines an approximate stated conversion (1600 m) with an intermediate result consistent with the exact international mile. That may be a textbook approximation inconsistency or a transcription issue; the current 2026 official page image is still required before assigning the error to the current edition.

### 2.4 Corpus treatment

Store separate values:
- source_stated_duration = 5 min;
- source_equation_denominator_legacy_copy_A = 60 s;
- source_equation_denominator_legacy_copy_B = 300 s;
- source_reported_acceleration = -0.089 m/s²;
- source_stated_mile_conversion = 1600 m;
- source_intermediate_speed = 26.8 m/s;
- oracle_from_stated_rounded_speed_and_5min = -0.089333… m/s²;
- oracle_from_stated_mile_conversion_and_5min = -0.088888… m/s²;
- oracle_from_60s_and_26.8mps = -0.446666… m/s².

Do not overwrite the source transcription with a normalized answer. Keep each transcription as an immutable evidence record with source URL, edition, retrieval date, extraction method, and confidence.

## 3. Bullet penetration example — mathematical oracle

Legacy example:
- initial speed u = 1.5 km/s = 1500 m/s;
- final speed v = 0;
- penetration displacement s = 10 cm = 0.1 m;
- assume one-dimensional constant acceleration over the penetration interval.

Using v² = u² + 2as:
a = (v² - u²) / (2s) = -1500² / 0.2 = -11,250,000 m/s².

The deceleration magnitude is 11,250,000 m/s².

The source reports the positive magnitude as “deceleration” and then gives the signed acceleration as negative. The teaching contract must distinguish:
- signed acceleration along the declared positive axis;
- deceleration as an informal magnitude/retardation label;
- speed decrease, which alone does not define a negative sign unless the axis and direction are specified.

This calculation is an exact algebraic oracle for the stated idealized constant-acceleration model. It is not proof that the physical penetration process actually has constant acceleration, nor proof that the example appears in the 2026 official edition.

## 4. Why cross-edition evidence cannot be merged

A corpus item needs at least:
- publisher;
- book title;
- language/version;
- academic edition;
- revision date;
- source file name;
- source file SHA-256;
- printed page;
- PDF page;
- extraction/transcription source;
- OCR engine/version or manual transcription method;
- raw text/image reference;
- reviewer identity and review timestamp;
- independent calculation record;
- source-confidence state.

The 2018 and 2026 versions are separate evidence entities, even if a paragraph or example appears unchanged. A 2018 page cannot set a 2026 page pointer or verify a 2026 curriculum claim.

A third-party website may update its text without updating its edition label. Retrieval date alone is not edition provenance.

## 5. Source confidence state machine refinement

Add explicit states:

| State | Meaning | May become gold? |
|---|---|---|
| SECONDARY_TRANSCRIPTION | Text copied/transcribed by third party | No |
| LEGACY_PDF_TEXT_EXTRACTION | Searchable extraction from older-edition PDF | No; historical comparison only |
| OFFICIAL_FILE_METADATA_VERIFIED | Official source file identity/hash/page count established | No; metadata only |
| OFFICIAL_PDF_OCR_UNVERIFIED | OCR from identified official file, page image not reviewed | No |
| OFFICIAL_PAGE_IMAGE_REVIEWED | Named reviewer inspected exact page image and recorded claim spans | Candidate only |
| ARITHMETIC_ORACLE_VERIFIED | Independent calculation and unit/sign checks pass | Necessary, not sufficient |
| TEACHER_REVIEWED | Qualified subject reviewer approves interpretation and model assumptions | Necessary for curriculum gold |
| GOLD_RELEASED | All provenance, oracle, interpretation, rights and owner gates pass | Yes |

Do not conflate a human reviewer confirming OCR text with a teacher approving the scientific model. These are separate reviews.

## 6. Human page-image review protocol

When the official 2026 PDF is accessible:

1. Verify downloaded bytes and SHA-256 against the official-file metadata.
2. Verify PDF page count and that the file is the Bangla or English version intended.
3. Use the dataset's page pointer only as a locator, not as proof.
4. Identify the printed page number from the image itself.
5. Review the complete page and the preceding/following page where equation context crosses a page boundary.
6. Capture exact source spans for duration, initial/final speed, conversion factor, equation denominator, reported answer and unit, acceleration sign convention, and stated assumptions.
7. Compare OCR text with the image; record every correction without replacing the raw OCR.
8. Have a second reviewer independently transcribe all numeric tokens and signs.
9. Run the independent arithmetic oracle.
10. Have a Physics teacher review the idealization and learner-facing interpretation.
11. Record reviewer IDs, UTC timestamps, file hash, page-image hash and claim hash.
12. Promote only the specific verified claim. Do not mark the entire chapter verified from one page.

For the current 2026 file, this protocol has not been completed. The official cloud download did not complete in this session; no image review is claimed.

## 7. Implications for D01, D15 and D26

### D01 — numerical input envelope
- Do not use the legacy bullet example as a verified 2026 curriculum maximum.
- It can be retained as a high-magnitude mathematical stress fixture, clearly marked legacy/unverified.
- Physical-domain limits must derive from declared model scope, checked arithmetic, resource budgets and reviewed evidence—not one textbook example.

### D15 — equation coverage
- The algebraic ten-combination analysis in doc 90 remains independent of the NCTB source dispute.
- Any-three support is a MindLoom product decision, not an established NCTB mandate.
- Keep staged-solver recommendation provisional pending owner decision.

### D26 — curriculum source acceptance
- Official PDF + human page-image review remains the recommended bar for a claim labelled “official NCTB curriculum requirement”.
- The 2018 PDF copy is historical corroboration only.
- OCR and multiple secondary transcriptions can identify a discrepancy but cannot resolve it.

## 8. Adversarial source and numeric acceptance matrix

Future source-governance tests must include:
- 5 minutes represented as 300 s;
- transcription A denominator 60 s versus transcription B denominator 300 s;
- result -0.089 m/s² paired with both denominators;
- stated 1600 m/mile versus 1609.344 m/mile;
- 26.8 m/s paired with the 1600 m conversion;
- 2018 legacy PDF versus 2026 official PDF;
- Bangla versus English version page offsets;
- OCR drops a leading digit from 300;
- OCR converts minus sign to hyphen or drops it;
- OCR reads 0.1 m as 0.01 m;
- printed page differs from PDF page;
- dataset locator is correct but page image is wrong;
- reviewer checks OCR but not the image;
- reviewer checks page image but not adjacent equation context;
- textbook result is rounded differently from exact oracle;
- teacher approves source text but model assumption is not stated;
- old edition is incorrectly promoted to current edition;
- hash mismatch after file replacement.

These are test designs, not executed tests.

## 9. Batch 89 exit gate

This batch:
- independently reconciles two legacy searchable PDF transcriptions;
- identifies the 60 s / 300 s denominator conflict;
- calculates the numerical effect of both readings;
- identifies the 1600 m / 26.8 m/s mile-conversion inconsistency;
- recalculates the bullet example under an explicit constant-acceleration model;
- distinguishes signed acceleration from deceleration magnitude;
- confirms the 2026 dataset's metadata and zero-human-verification caveat;
- strengthens edition-specific corpus provenance and human-review gates.

It does not:
- visually verify the 2026 official page;
- resolve the printed-source discrepancy;
- approve D01, D15 or D26;
- promote a corpus item to gold;
- change code or tests.

**Final status:** IN_RESEARCH / DRAFT. The car example remains SOURCE_CONFLICT. The bullet example remains LEGACY_SOURCE / UNVERIFIED for 2026 curriculum attribution. No application code, tests, dependencies, database, merge or deployment changed.

## 10. References

1. Legacy NCTB 2018 Bangla Physics PDF copy (Sohopathi): https://www.sohopathi.com/wp-content/uploads/2018/07/Secondary-2018-Class-910-Physics-Class-9-10-BV-PDF-Web-.pdf#page=52
2. Legacy NCTB 2018 Bangla Physics PDF copy (Shikkhangon): https://elearning.shikkhangon.com/uploads/lesson_files/84cbb446d1ca0ca481da7f753d5d5db4.pdf#page=52
3. NCTB official 2026 textbook listing: https://nctb.gov.bd/pages/static-pages/695b99afc4774958d7b70612
4. NCTB 2026 official file share: https://drive.egovcloud.gov.bd/index.php/s/KOdI1T0gyhPiFRz
5. NCTB curriculum dataset and provenance: https://github.com/Imnasir-X/nctb-mcp
6. Dataset manifest: https://github.com/Imnasir-X/nctb-mcp/blob/main/data/manifest.json
7. Physics metadata/page-pointer file: https://github.com/Imnasir-X/nctb-mcp/blob/main/data/physics-9-10-bn.json
8. MindLoom docs 62, 73, 74, 90 and 91.
