# 91 — NCTB Physics Edition Provenance, OCR Status & Curriculum-Claim Confidence Audit

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 88 — authoritative curriculum source reconciliation  
**Document ID:** MINDLOOM-NCTB-PHYSICS-EDITION-PROVENANCE-091  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — source correction recorded; D26 OPEN  
**Parent documents:** 00, 46, 62, 73, 90  
**Audit date:** 2026-12-25  
**Change type:** Documentation only. No application code, tests, dependencies, database, merge or deployment changed.

---

## 0. Executive result

Doc 73 used a secondary page labelled as NCTB Class 9–10 Physics 2027. The source chain has now been reconciled against the official NCTB listing metadata and an independently maintained curriculum dataset that records the underlying official PDF.

**Confirmed source facts:**
- The available official NCTB Class 9–10 Physics file in the inspected source dataset is the **2026 edition**, titled for the 2026 academic year.
- Its official-listing URL is the NCTB textbook page:
  https://nctb.gov.bd/pages/static-pages/695b99afc4774958d7b70612
- The official file name is Secondary (BV)-2026_Class 9-10_Physics_compressed.pdf.
- The recorded file SHA-256 is a07b3b39443031be268dce826592b69fbea61adffc52cf6d5bea800abcdd004d.
- The file is 106,445,726 bytes, 366 PDF pages, and has no embedded text layer; the dataset says its text was obtained by OCR.
- The NCTB curriculum dataset states it is draft/machine-extracted and that all items remain verified=false; verified human-reviewed items = 0.
- A third-party 2027 textbook catalogue page states that NCTB had not yet published a separate 2027 Class 9–10 list and that its linked files were still the 2026 files. This is secondary evidence, not an official NCTB announcement.

**Correction:** the “2027” label on the secondary NCTB Boi page is not sufficient evidence that its equations/examples come from a distinct official 2027 textbook edition. Until an official 2027 PDF is located and page-verified, the page must be described as a **2027-labelled secondary transcription with unresolved edition provenance**, not as a verified 2027 NCTB source.

The “any three quantities” statement and the high-deceleration example from that page remain **secondary-transcription evidence only**. They must not be used as an approved NCTB curriculum requirement until checked against official PDF page images by a human reviewer.

New owner decision D26 is proposed.

## 1. Source chain

### 1.1 Official NCTB listing

Official listing URL recorded in the source dataset:
https://nctb.gov.bd/pages/static-pages/695b99afc4774958d7b70612

The listing page itself was not directly retrievable by the web reader in this audit. The file identity and metadata below are taken from a source dataset that records the official listing URL and the linked official file. This distinction is preserved.

### 1.2 Official PDF metadata recorded by the NCTB curriculum dataset

Source repository:
https://github.com/Imnasir-X/nctb-mcp

Files inspected:
- README.md;
- data/manifest.json;
- data/physics-9-10-bn.json.

The dataset describes its scope as Class 9–10, 2026 edition, Bangla and English versions. It explicitly states:
- machine-extracted OCR;
- human verification not complete;
- each item remains verified=false until checked against the PDF page;
- the NCTB textbook body text is not redistributed.

Bangla Physics book metadata:
- edition: 2026;
- title: পদার্থবিজ্ঞান, নবম ও দশম শ্রেণি (২০২৬ শিক্ষাবর্ষের জন্য পরিমার্জিত);
- publisher: National Curriculum and Textbook Board;
- official file name: Secondary (BV)-2026_Class 9-10_Physics_compressed.pdf;
- SHA-256: a07b3b39443031be268dce826592b69fbea61adffc52cf6d5bea800abcdd004d;
- bytes: 106,445,726;
- PDF pages: 366;
- text layer: none (scanned page images);
- retrieved by that project: 2026-11-07.

The dataset manifest reports:
- edition=2026;
- status=draft: machine-extracted (OCR), review flags per item, not human-verified;
- verified_items=0.

The dataset is useful for file provenance and page pointers. Its extracted structure/text is not a human-verified curriculum oracle.

### 1.3 Government Cloud Drive file page

Official file share page:
https://drive.egovcloud.gov.bd/index.php/s/KOdI1T0gyhPiFRz

The page exposes a download link for:
Secondary (BV)-2026_Class 9-10_Physics_compressed.pdf (101.5 MB).

The PDF download was not completed in this audit environment, so the scanned page images were not directly inspected here. No claim is made that the relevant NCTB page images were visually verified.

### 1.4 Secondary 2027-labelled catalogue

Source:
https://www.shikkhaweb.com/en/book/class-9-10/2027

This page states:
- its heading/catalogue is for 2027;
- NCTB had not yet published a separate 2027 Class 9–10 list;
- the latest NCTB catalogue available to that page was 2026;
- its linked files were the 2026 files pending a new edition.

This is a secondary site. It supports caution about the 2027 label but is not an official NCTB publication.

### 1.5 Secondary NCTB Boi equations page

Source previously used in doc 73:
https://nctbboi.talukdaracademy.com.bd/book/class-9/physics/en/section-2/motion/lesson/equations-of-motion

It is labelled as a 2027 page and contains a transcription of:
- u, v, a, t and s;
- “any three quantities” solving expectation;
- a high-deceleration example;
- unit-conversion guidance.

The page is not an official NCTB-hosted PDF, its 2027 edition mapping is unresolved, and its transcription has not been checked against official page images in this audit.

Use it only as:
- a secondary curriculum lead;
- a hypothesis for a later source-verification task;
- a test-case discovery source clearly labelled unverified.

Do not use it as a verified NCTB requirement or as proof that the 2027 textbook contains the example.

## 2. Correction to doc 73

Doc 73's source description is retained for traceability but must be read with this correction:

1. “NCTB Boi 2027 page transcription” means a secondary page carrying a 2027 label, not a verified official 2027 textbook.
2. The available official NCTB file metadata inspected here identifies the 2026 edition.
3. The secondary catalogue says the 2027 listing was not yet separately published and still pointed to 2026 files.
4. The “any three quantities” claim remains unverified against the official 2026/2027 PDF page image.
5. The high-deceleration example remains unverified against the official page image.
6. The standard constant-acceleration mathematics remains supported by independent general Physics sources (OpenStax), but its exact NCTB curriculum placement/wording remains unverified.

No formula in doc 90 depends on the NCTB Boi page being authoritative. The ten combinations are an algebraic analysis of the standard constant-a model, not a claim that NCTB officially mandates full any-three solver support.

## 3. Curriculum-source confidence classes

Introduce source confidence metadata:

| Status | Meaning | Permitted use |
|---|---|---|
| OFFICIAL_PDF_HUMAN_VERIFIED | Official publisher PDF page image reviewed by a named reviewer | Curriculum claim may be labelled verified |
| OFFICIAL_PDF_OCR_UNVERIFIED | Official PDF identified; extracted text is OCR and not human-reviewed | Discovery and draft mapping only |
| OFFICIAL_LISTING_METADATA | Official publisher listing/file metadata | Edition/file provenance, not content claims |
| SECONDARY_TRANSCRIPTION | Third-party text copied/transcribed from an alleged official source | Research lead and provisional test discovery only |
| GENERAL_REFERENCE_VERIFIED | Authoritative general-science reference independently checked | Scientific model/equation support, not NCTB curriculum attribution |
| CURRICULUM_PROFILE_PENDING | Exact grade/edition/curriculum placement unresolved | Must not be shown as an approved curriculum requirement |

Every curriculum-specific claim should store:
- publisher;
- subject;
- grade/class;
- language/version;
- edition/year;
- chapter/section;
- printed page;
- PDF page;
- official PDF URL;
- file SHA-256;
- extraction method;
- review status;
- reviewer ID/date;
- claim text hash;
- source-confidence class.

A third-party OCR row with verified=false cannot be upgraded to OFFICIAL_PDF_HUMAN_VERIFIED by an LLM or by matching an English heading.

## 4. Source-verification procedure

Before a curriculum-specific claim is used in MindLoom:

1. locate the official NCTB listing;
2. resolve the exact Bangla or English PDF file;
3. record the official file URL, edition, size and SHA-256;
4. identify the printed and PDF page from the source dataset;
5. open the exact PDF page image;
6. compare the title, equation, example and wording against OCR/transcription;
7. record OCR corrections without overwriting the raw OCR;
8. have a named human reviewer verify the claim;
9. preserve the page image reference and claim hash;
10. mark the claim verified only after the review record is complete.

If the official PDF is scanned, page-image review is mandatory. OCR alone is not a source verification.

## 5. Copyright and content handling

The NCTB source dataset states that the textbooks are copyrighted by NCTB and that the PDFs are freely distributed for educational use with all rights reserved by the publisher.

Architecture/research records should:
- store bibliographic metadata and page pointers;
- summarize short factual concepts in original language;
- avoid copying full textbook paragraphs, worked examples or exercise banks;
- keep any OCR corpus under a separately reviewed legal/content policy;
- never treat public availability as permission to reproduce full textbook content.

## 6. Impact on D15 and D01

### D15

The algebraic ten-combination solver matrix in doc 90 is mathematically scoped to constant acceleration. Its correctness does not depend on NCTB adopting “any three quantities.”

However:
- the learner-facing curriculum requirement “any three quantities” remains unverified;
- staged capability coverage remains an architecture/product decision;
- do not claim “NCTB requires any-three solver support” until official page verification is complete.

### D01

The high-deceleration example in doc 62/73 is not yet an official-page-verified NCTB input-bound source.

Therefore:
- retain the example as a secondary candidate;
- do not use it alone to set production magnitude bounds;
- derive numeric limits from the declared mathematical model, checked-arithmetic/resource budgets and verified curriculum evidence;
- mark curriculum-driven range claims as pending until the official page is reviewed.

## 7. New owner decision D26 — Curriculum source acceptance policy

**Question:** what source evidence is sufficient for a curriculum-specific MindLoom claim?

Options:
- **A. Official PDF + human page-image verification:** recommended for claims labelled as official curriculum requirements.
- **B. Official PDF OCR plus independent secondary corroboration:** acceptable only as provisional/draft, never as verified curriculum evidence.
- **C. Secondary transcription alone:** rejected for verified claims.
- **D. LLM confidence or cross-source text similarity:** rejected as source verification.

Recommendation: A for verified curriculum claims. B may be used for research discovery with explicit provisional status. C and D cannot promote a claim to verified.

Owner approval required. D26 is OPEN.

## 8. Required adversarial acceptance matrix

Future source-governance tests must include:
- 2027-labelled page points to 2026 PDF;
- official listing has new edition while secondary page remains stale;
- Bangla and English PDFs have different page offsets;
- PDF scanned with no text layer;
- OCR misreads a minus sign or exponent;
- OCR drops a Bengali conjunct;
- English/Bangla equation differs;
- page pointer wrong by one PDF page;
- source PDF hash changes;
- source file is removed or replaced;
- secondary source quotes a different edition;
- item remains verified=false;
- LLM attempts to promote unverified OCR to verified;
- human reviewer record missing;
- curriculum claim uses an old edition;
- official source is unavailable;
- NCTB content reproduction exceeds permitted summary scope.

These are test designs, not executed tests.

## 9. Batch exit gate

This research pass:
- reconciles the 2027-labelled secondary page against official NCTB 2026 file metadata;
- confirms the available official Physics PDF identity and SHA-256 as recorded by the source dataset;
- identifies OCR and human-verification limitations;
- corrects the provenance confidence of doc 73's curriculum claims;
- refines D15/D01 evidence status;
- introduces D26.

It does not verify the textbook page images, approve curriculum claims or implement source governance.

## 10. References

1. NCTB official textbook listing: https://nctb.gov.bd/pages/static-pages/695b99afc4774958d7b70612
2. NCTB 2026 Bangla Physics official file share: https://drive.egovcloud.gov.bd/index.php/s/KOdI1T0gyhPiFRz
3. NCTB curriculum dataset README and provenance: https://github.com/Imnasir-X/nctb-mcp
4. NCTB dataset manifest: https://github.com/Imnasir-X/nctb-mcp/blob/main/data/manifest.json
5. NCTB 2026 Bangla Physics metadata: https://github.com/Imnasir-X/nctb-mcp/blob/main/data/physics-9-10-bn.json
6. Secondary 2027 catalogue note: https://www.shikkhaweb.com/en/book/class-9-10/2027
7. MindLoom docs 62, 73 and 90.

---

**Final status:** IN_RESEARCH / DRAFT. D26 OPEN. The 2027-labelled NCTB Boi transcription is not verified as an official 2027 edition; the source-backed official file metadata inspected here identifies the 2026 edition. No code, tests, dependencies, database, merge or deployment changed.
