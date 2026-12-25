
# 93 — NCTB 2026 Physics Chapter 2 Bilingual Page-Pointer Reconciliation & Human Review Queue

**Batch:** 90 — 2026 Bangla/English motion-chapter evidence mapping  
**Status:** IN_RESEARCH / DRAFT — metadata reconciliation complete; official page-image review not completed  
**Scope:** Bangla and English 2026 Physics chapter 2 records, page offsets, worked-example pointers, cross-language concept mapping, review flags, and a reproducible human review queue.  
**Change type:** Documentation only. No application code, tests, dependencies, database, merge or deployment changed.

---

## 0. Executive result

The NCTB curriculum metadata repository contains separate 2026 Bangla and English Physics datasets. Both identify chapter 2 as Motion/গতি and record eight worked-example pointers, but their printed page numbers differ by one page through the chapter.

Key findings:
- Bangla chapter 2: printed pages 32–61; PDF pages 37–66.
- English chapter 2: printed pages 31–60; PDF pages 36–65.
- Both books use a five-page PDF-to-printed-page offset.
- Both datasets record eight worked examples and the same high-level chapter counts.
- Every chapter 2 worked-example record has verified=false and agent_checked=false.
- All chapter 2 objectives also remain verified=false.
- The 2.6 Acceleration concept pairing is not cross-language checked in either dataset.
- Some other headings were agent-checked after page-image inspection, but agent_checked is not human verification.
- The current Bangla PDF is reported as scanned with no text layer. The English PDF has a partial text layer (~20/366 pages); the chapter 2 page coverage is not identified by the metadata and cannot be assumed to be text-searchable.
- The metadata repository says zero items across its dataset are human-verified.

Therefore the datasets are useful as a page-review index, not as a verified curriculum corpus.

## 1. Source snapshot and reproducibility

Repository: https://github.com/Imnasir-X/nctb-mcp  
Current inspected repository commit: 5f2b12eddfa17ae6dc393426497c97edbbaf5d7e  
Dataset manifest: https://github.com/Imnasir-X/nctb-mcp/blob/main/data/manifest.json  
Bangla book data: https://github.com/Imnasir-X/nctb-mcp/blob/main/data/physics-9-10-bn.json  
English book data: https://github.com/Imnasir-X/nctb-mcp/blob/main/data/physics-9-10-en.json  
Bangla correction log: https://github.com/Imnasir-X/nctb-mcp/blob/main/pipeline/books/physics-9-10-bn.corrections.json  
English correction log: https://github.com/Imnasir-X/nctb-mcp/blob/main/pipeline/books/physics-9-10-en.corrections.json  
Bilingual pairing log: https://github.com/Imnasir-X/nctb-mcp/blob/main/pipeline/books/physics-9-10.pairing.json

Manifest book-file SHA-256:
- Bangla: 61f0be573cdbeecc8979c84ab0c20450d20bbd6f25c19013f4a0c3562cc8930b
- English: 23ca51ed46558376ddb44583a8a9b1564c21c8273147b70bfdff608cf686968d

Official file identity recorded in the book data:
- Bangla: Secondary (BV)-2026_Class 9-10_Physics_compressed.pdf; SHA-256 a07b3b39443031be268dce826592b69fbea61adffc52cf6d5bea800abcdd004d; 106,445,726 bytes; 366 pages; no text layer.
- English: Physics 9, com _compressed.pdf; SHA-256 914ad6f4c87d8f136ce172b2e410e754b9faf7e2e8c15043254917b3b1b1dedb; 52,876,931 bytes; 366 pages; partial text layer reported on about 20 pages.

The manifest's overall dataset version is 0.3.0, while the two book JSON files report dataset_version 0.1.0 and generated_at timestamps on 2026-11-07. This may reflect separate global and per-book version semantics, but the versioning contract is not explicit in the inspected data. A consumer must pin both the repository commit and each file's SHA-256; the global manifest version alone is insufficient to identify a particular book-data snapshot.

## 2. Chapter 2 page-offset reconciliation

| Record | Bangla 2026 | English 2026 |
|---|---:|---:|
| Chapter start (printed / PDF) | 32 / 37 | 31 / 36 |
| Chapter end (printed / PDF) | 61 / 66 | 60 / 65 |
| Topics | 8 | 8 |
| Objectives | 7 | 7 |
| Worked-example pointers | 8 | 8 |
| MCQ pointers | 5 | 5 |
| Creative-question pointers | 2 | 2 |
| Short-question pointers | 4 | 4 |
| Numerical-exercise pointers | 0 | 0 |
| Human-verified records | 0 | 0 |

The PDF page pointer is five greater than the printed page in both books. The Bangla printed-page offset relative to English is +1 across the chapter. This is a real version-specific page mapping: never reuse Bangla printed/PDF page numbers for the English book or vice versa.

The count of zero numerical-exercise pointers is a property of the dataset's extracted record categories. It does not prove that the textbook has no numerical material; worked examples are separately indexed, and exercise categorization may not encode every numerical item.

## 3. Eight worked-example review pointers

The table below is a locator map from the dataset. It does not contain or reproduce the textbook's example text.

| Example ID suffix | Dataset topic mapping | Bangla printed / PDF page | English printed / PDF page | Current review state |
|---|---|---:|---:|---|
| we01 | 2.5 Speed and Velocity | 42 / 47 | 41 / 46 | UNVERIFIED |
| we02 | 2.5 Speed and Velocity | 42 / 47 | 41 / 46 | UNVERIFIED |
| we03 | 2.6 Acceleration | 43 / 48 | 42 / 47 | UNVERIFIED |
| we04 | 2.7 Equations of Motion | 47 / 52 | 46 / 51 | UNVERIFIED |
| we05 | 2.7 Equations of Motion | 47 / 52 | 46 / 51 | UNVERIFIED |
| we06 | 2.7 Equations of Motion | 48 / 53 | 47 / 52 | UNVERIFIED |
| we07 | 2.8 Laws of Falling Bodies | 49 / 54 | 48 / 53 | UNVERIFIED |
| we08 | 2.8 Laws of Falling Bodies | 50 / 55 | 49 / 54 | UNVERIFIED |

Every row has verified=false and agent_checked=false in the inspected datasets. The topic_id relationship is a machine-generated locator; it does not prove the exact semantic content of an example. The reviewer must inspect the page and confirm that the example is actually on that page and belongs to the mapped topic.

### 3.1 Priority page-review queue

Deduplicated pages to inspect:

| Priority | Bangla PDF pages | English PDF pages | Review purpose |
|---|---|---|---|
| P0 | 47–48 | 46–47 | Speed/velocity examples and acceleration example; resolve source conflicts in the legacy car/bullet examples only if those items are present in this edition |
| P1 | 52–53 | 51–52 | Equations-of-motion examples; identify known-variable sets, model assumptions and equation derivations |
| P2 | 54–55 | 53–54 | Falling-body examples; identify free-fall assumptions, axis/sign convention and g usage |
| P3 | 48 | 47 | Acceleration section heading and page context; confirm Bangla/English semantic alignment |

Page 48 (Bangla) / 47 (English) is deliberately included in both P0 and P3 because it contains the acceleration topic pointer and the worked-example pointer. One page can support multiple distinct claims, which must be reviewed separately.

## 4. Cross-language concept mapping findings

The dataset uses a shared concept_key for Bangla/English concepts. Chapter 2 shows:
- 2.1 through 2.5: concept_key_checked=true in both datasets.
- 2.6 Acceleration: concept_key_checked=false in both datasets.
- 2.7 Equations of Motion: concept_key_checked=true in both datasets.
- 2.8 Laws of Falling Bodies: concept_key_checked=true in both datasets.

The Bangla 2.6 record has title_alt=null, while the English title is “Acceleration”. This is an obvious metadata gap for bilingual discovery and should be reviewed against the page images, but the English title must not simply be copied into Bangla title_alt without checking the printed bilingual heading.

The correction log contains agent-checked title corrections for Bangla 2.3 and 2.8 and an objective correction on chapter 2. Those records still have verified=false. The correction log explicitly says the changes were made by an extraction agent after looking at page images and are not human-verified.

The English correction log has no chapter 2 correction entry. Absence of a correction is not proof that the English OCR or page pointers are correct.

## 5. What the metadata proves and does not prove

### Proves at metadata level
- Separate 2026 Bangla and English book identities are declared.
- Each book has its own PDF file hash, size, page count and source URLs.
- The chapter 2 page ranges and eight worked-example pointers are recorded.
- The Bangla/English concept mapping has explicit checked/not-checked flags.
- The records expose human review state separately from agent correction state.
- The dataset README says zero records are human-verified.

### Does not prove
- The official NCTB page image contains the exact OCR/transcribed wording.
- The worked example is correctly associated with the mapped topic.
- A page pointer has not shifted because of a cover/insert/page-number discrepancy.
- The Bangla and English example text is mathematically equivalent.
- All numeric tokens, signs, units, exponents and decimal points are correct.
- The example's idealized model assumptions are scientifically adequate.
- The page is from a 2027 edition.
- The dataset's chapter-level “agent_checked” status applies to each individual example.

## 6. Proposed human review record

One review record per claim, not one checkbox per chapter:

- review_id;
- dataset_repo_commit;
- dataset_file_sha256;
- book_id and language;
- edition and revision;
- official_pdf_sha256;
- official_pdf_page;
- printed_page_visible_in_image;
- record_id (topic/objective/worked-example/exercise);
- claim_type (heading, page pointer, numeric token, equation, unit, answer, model assumption);
- raw_ocr_text_digest;
- corrected_transcription;
- page_image_digest;
- reviewer_id;
- reviewer_role (transcriber, Physics teacher, curriculum reviewer);
- reviewed_at_utc;
- independent_oracle_record_id;
- status;
- discrepancy_ids;
- notes.

Separate roles:
1. Transcriber confirms exact printed glyphs, signs, digits and page pointer.
2. Physics reviewer confirms interpretation, model assumptions and dimensional correctness.
3. Curriculum reviewer confirms edition/grade/curriculum attribution.

A single reviewer may not be sufficient for a high-impact numeric example. At minimum, numeric tokens and equation signs should receive a second independent transcription.

## 7. Required review and test sequence

1. Acquire the exact official 2026 Bangla PDF and verify its SHA-256.
2. Acquire the exact official 2026 English PDF and verify its SHA-256.
3. Verify 366 pages for each file.
4. Render the exact review-queue pages from each PDF.
5. Confirm visible printed page numbers and PDF page pointers.
6. Independently transcribe each worked-example title and numeric token.
7. Compare Bangla and English versions item-by-item; record actual differences rather than assuming translation equivalence.
8. Run dimensional, unit-conversion, sign and equation oracles.
9. Have a Physics teacher review the model and explanation.
10. Only then set the specific claim to human-reviewed; never set the whole chapter verified from a sample.

The current audit did not download the 2026 official PDFs or inspect their page images. No review state was changed.

## 8. Batch 90 exit gate

This batch:
- reconciles the two 2026 language datasets;
- identifies their distinct printed page maps;
- extracts all eight chapter 2 worked-example locators;
- identifies the exact page review queue;
- confirms the 2.6 bilingual concept mapping gap;
- separates agent_checked from verified;
- records the dataset version/hash pinning requirement;
- defines a claim-level human review record and release sequence.

It does not:
- verify any official page image;
- certify any example or learning objective;
- resolve the 2018/2026 source discrepancy;
- promote any corpus item to GOLD;
- approve D01, D15 or D26;
- implement tests or alter the NCTB dataset.

**Final status:** IN_RESEARCH / DRAFT. Eight worked-example pointers are mapped for each language; zero of these pointers is human-verified. No application code, tests, dependencies, database, merge or deployment changed.

## 9. References

1. NCTB official 2026 textbook listing: https://nctb.gov.bd/pages/static-pages/695b99afc4774958d7b70612
2. NCTB 2026 Bangla Physics official file: https://drive.egovcloud.gov.bd/index.php/s/KOdI1T0gyhPiFRz
3. NCTB 2026 English Physics official file: https://drive.egovcloud.gov.bd/index.php/s/IFbKj1wuaOQgoSP
4. NCTB curriculum metadata repository: https://github.com/Imnasir-X/nctb-mcp
5. Manifest: https://github.com/Imnasir-X/nctb-mcp/blob/main/data/manifest.json
6. Bangla Physics data: https://github.com/Imnasir-X/nctb-mcp/blob/main/data/physics-9-10-bn.json
7. English Physics data: https://github.com/Imnasir-X/nctb-mcp/blob/main/data/physics-9-10-en.json
8. Bangla correction log: https://github.com/Imnasir-X/nctb-mcp/blob/main/pipeline/books/physics-9-10-bn.corrections.json
9. English correction log: https://github.com/Imnasir-X/nctb-mcp/blob/main/pipeline/books/physics-9-10-en.corrections.json
10. Bilingual pairing log: https://github.com/Imnasir-X/nctb-mcp/blob/main/pipeline/books/physics-9-10.pairing.json
11. MindLoom docs 62, 73, 74, 91 and 92.
