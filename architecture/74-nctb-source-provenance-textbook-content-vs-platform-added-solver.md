# 74 — NCTB Source Provenance Audit: Textbook Content vs Platform-Added Solver

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 71 — curriculum-source provenance and equation-solver claim correction  
**Document ID:** MINDLOOM-NCTB-SOURCE-PROVENANCE-074  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — source hierarchy clarified; official page-image verification pending  
**Parent documents:** 00, 46, 62, 69, 73  
**Repository:** boni321th-cyber/MindLoom-user  
**Branch:** docs/mindloom-architecture-plan  
**External source inspected:** Imnasir-X/nctb-mcp, main, data/physics-9-10-en.json, blob SHA f81eabb3955b3c0bfb9cc6643af75bb846f72f02  
**Change type:** Documentation only. No application code, tests, dependencies, database, merge or deployment changed.

---

## 0. Executive result

Batch 70 used a secondary NCTB Boi page to identify a possible “any three quantities” equation-solver expectation. A deeper source audit changes the evidence classification:

**The “Give any three quantities and the rest will be worked out” text appears inside a website-added interactive checkpoint/solver on NCTB Boi. It is not established as text from the NCTB textbook.** The page also includes interactive checkpoint labels and Solve/Clear controls. Therefore it is evidence of a third-party learning-site feature, not an NCTB curriculum requirement.

The NCTB Boi sample-question page separately states that the textbook does not print the displayed answers and that the answers are the site's own. Its question stems may be transcribed from the textbook, but the worked solutions must not be attributed to NCTB without page-level verification.

A separate metadata repository, Imnasir-X/nctb-mcp, identifies an official NCTB 2026 English Physics PDF by filename, official listing URL, file size, SHA-256 and page count. Its dataset records Chapter 2 Motion as printed pages 31–60 with eight worked examples, but marks the chapter review `verified=false`. The dataset is a third-party metadata/index project, not an official NCTB publication, and it does not contain the textbook body text.

**Correction:** D15 remains a legitimate MindLoom product/architecture decision, but the evidence does not show that NCTB mandates an any-three solver. The staged-solver recommendation is based on MindLoom's verification and scope risk, not an official curriculum requirement.

## 1. Source hierarchy

For MindLoom curriculum evidence, use this order:

1. Official NCTB PDF and printed page image, edition identified.
2. Official NCTB publication/catalog page and file metadata.
3. Official Bangladesh Open University material for BOU-specific curriculum.
4. Third-party structured metadata with explicit provenance and review status.
5. Third-party textbook transcriptions.
6. Third-party interactive widgets, answer explanations and study aids.

A lower-level source may help locate a candidate example or identify a learner expectation, but it must not be upgraded into official textbook evidence.

## 2. NCTB Boi page: interactive feature is not textbook text

### R1 — Equations of Motion page

URL:
https://nctbboi.talukdaracademy.com.bd/book/class-9/physics/en/section-2/motion/lesson/equations-of-motion

The page contains:
- textbook-style prose defining u, a, t, v and s;
- a “Checkpoint” section;
- a “Where do the equations come from?” interactive checkpoint;
- a “Checkpoint — Equation solver” section;
- the text “Give any three quantities and the rest will be worked out”;
- Solve and Clear controls;
- an “Exam tip” section.

The layout and controls show that the any-three statement belongs to the website's interactive solver feature. It is not presented as a quotation from the textbook or as a printed learning objective. The page's footer identifies NCTB as the source for the chapter, but that attribution does not make the site's added interactive widget part of the textbook.

**Disposition:** classify “any-three equation solver” as a third-party product-feature benchmark. Do not use it as proof of an NCTB requirement.

### R2 — Sample Questions page

URL:
https://nctbboi.talukdaracademy.com.bd/book/class-9/physics/en/section-2/motion/lesson/mcq

The page includes:
- a microbus speed-recording question;
- a piecewise acceleration/deceleration question;
- a bus braking question;
- displayed calculations and answers.

At the end, the page explicitly states that the book does not print answers to the sample questions and that the displayed answers are the site's own, advising learners to check with their teacher.

**Disposition:**
- question stems are candidate textbook-transcription evidence;
- worked calculations are third-party solution evidence;
- neither becomes a gold test fixture until compared with the official printed page image and independently recalculated.

## 3. NCTB 2026 official PDF metadata audit

### R3 — Imnasir-X/nctb-mcp structured metadata

Repository:
https://github.com/Imnasir-X/nctb-mcp

File:
https://github.com/Imnasir-X/nctb-mcp/blob/main/data/physics-9-10-en.json

Observed file metadata:
- blob SHA: `f81eabb3955b3c0bfb9cc6643af75bb846f72f02`;
- dataset generated: 2026-11-07;
- book edition: 2026 academic year;
- publisher: National Curriculum and Textbook Board (NCTB);
- official listing URL: https://nctb.gov.bd/pages/static-pages/695b99afc4774958d7b70612;
- source PDF filename: `Physics  9, com _compressed.pdf`;
- official mirror URLs are listed in the JSON;
- PDF size: 52,876,931 bytes;
- SHA-256: `914ad6f4c87d8f136ce172b2e410e754b9faf7e2e8c15043254917b3b1b1dedb`;
- PDF pages: 366;
- text layer: partial (about 20 of 366 pages); other content was obtained by OCR.

Chapter 2 metadata:
- title: Motion;
- printed pages 31–60;
- PDF pages 36–65;
- 8 worked examples;
- 5 MCQs, 2 creative questions and 4 short-answer items;
- review status: `verified=false`;
- `agent_checked=true`.

Important limitations:
- this is a third-party metadata dataset, not an official NCTB source;
- `verified=false` means the chapter data is not marked as human-verified;
- the JSON does not include textbook body text or worked-example solutions;
- the repository README says the PDFs are scanned images with only partial text layers;
- the source PDF page images still require direct inspection for any gold fixture.

**Disposition:** use this dataset as a useful edition/page locator and provenance pointer, not as a final authority for question text or solution correctness.

## 4. Official download attempt and limitation

The metadata repository lists an NCTB government-cloud mirror for the 2026 English Physics PDF. The public landing page opened, but the download endpoint returned a server-side database connection-limit error during this audit.

This is an access limitation in this research pass. It does not mean the PDF is missing or invalid. No page image was verified from that endpoint in this batch.

A future source-verification task should:
1. retrieve the official PDF through a working NCTB mirror;
2. verify SHA-256 against the recorded metadata;
3. inspect the printed Motion pages and relevant worked-example pages as images;
4. record printed and PDF page numbers separately;
5. transcribe only the exact question stem;
6. independently calculate the answer;
7. obtain Physics teacher review before promoting any fixture to GOLD.

## 5. Edition and chapter-count discrepancy

The current sources do not support a simple claim that a 2027 textbook edition has been verified.

Observed:
- NCTB-MCP metadata identifies the official PDF as the 2026 academic edition and records 13 chapters;
- some third-party book pages label a 2026–2027 / 2027 Physics edition and list 14 chapters;
- NCTB Boi's page title says 2027 but the source PDF edition and exact official publication status were not established from its page;
- the official NCTB catalog page could not be retrieved through this web audit.

Therefore:
- do not claim the 2027 edition is verified from the NCTB Boi title alone;
- do not use the 14-chapter claim as settled;
- use the NCTB 2026 PDF's recorded 13-chapter metadata as a provisional locator only;
- reconcile the official catalog, PDF cover, contents page and edition history before changing MindLoom's curriculum taxonomy.

The 2018 NCTB textbook copy in doc 62 remains a distinct historical edition. Its 14-chapter contents must not be merged with 2026 metadata without edition-aware reconciliation.

## 6. Correction to doc 73 and D15

Doc 73 remains valid in its source-code audit and mathematical analysis:
- current MindLoom handler accepts `(u,a,t)ightarrow(v,s)`;
- ten combinations exist among `u,v,a,t,s`;
- some combinations have singular/underdetermined cases;
- two combinations require quadratic root handling;
- Fraction-only exact arithmetic does not represent irrational roots exactly.

Correction to its evidence wording:
- NCTB Boi's any-three solver is a third-party website feature, not proven NCTB textbook content;
- the recommendation to stage the solver is an engineering/product recommendation, not a curriculum compliance requirement;
- the NCTB bus and microbus question stems remain candidates for page-image verification;
- displayed solutions are explicitly the site's own, not NCTB-published answers.

D15 should therefore be framed as:
**What solver capability does MindLoom choose to offer in its first release?**
It is not:
**What does NCTB require MindLoom to implement?**

## 7. D15 options after source correction

Options remain:

- **A. Fixed forward kernel:** `(u,a,t)ightarrow(v,s)`, matching current source.
- **B. Full any-three solver:** all ten combinations, including quadratic/algebraic roots and branch classification.
- **C. Staged solver:** stabilize the current forward kernel; add unique non-quadratic combinations; then add quadratic/algebraic branches.

Recommendation C remains, based on verifiability, implementation risk and honest learner-facing capability disclosure. It is not supported by an official NCTB mandate.

Owner approval remains required. No option is selected.

## 8. Gold-corpus promotion rules

A candidate curriculum item must not be marked GOLD unless all are true:
- edition and publisher are known;
- official PDF source is identified;
- page image was inspected;
- exact printed question text and page are recorded;
- OCR differences are resolved against the image;
- textbook-provided answer is distinguished from third-party solution;
- independent oracle calculation exists;
- model assumptions and unit conventions are explicit;
- Physics teacher review is recorded;
- corpus fixture hash/version is immutable.

Use statuses:
- `CANDIDATE_TRANSCRIPTION`;
- `PAGE_IMAGE_VERIFIED`;
- `INDEPENDENTLY_RECALCULATED`;
- `TEACHER_REVIEWED`;
- `GOLD`;
- `REJECTED_SOURCE`.

No fixture in this audit is promoted to GOLD.

## 9. Required next research

1. Obtain the official NCTB 2026 English and Bangla PDFs from a stable mirror.
2. Verify SHA-256 and edition/contents page.
3. Inspect Motion chapter page images for equations, examples and question stems.
4. Reconcile 2018 versus 2026 chapter counts and Motion examples.
5. Determine whether the 2026 printed textbook itself includes any equation-solver algorithm instructions beyond the standard equations.
6. Keep third-party interactive tools in a separate product benchmark catalogue.
7. Promote only page-verified, independently recalculated and teacher-reviewed fixtures.

## 10. References

1. NCTB Boi equations page (third-party transcription + site widget): https://nctbboi.talukdaracademy.com.bd/book/class-9/physics/en/section-2/motion/lesson/equations-of-motion
2. NCTB Boi sample questions page (third-party solutions): https://nctbboi.talukdaracademy.com.bd/book/class-9/physics/en/section-2/motion/lesson/mcq
3. NCTB official listing URL recorded in third-party metadata: https://nctb.gov.bd/pages/static-pages/695b99afc4774958d7b70612
4. Third-party NCTB metadata repository: https://github.com/Imnasir-X/nctb-mcp
5. Dataset file: https://github.com/Imnasir-X/nctb-mcp/blob/main/data/physics-9-10-en.json
6. MindLoom docs 62 and 73.

---

**Final status:** IN_RESEARCH / DRAFT. D15 remains OPEN as a MindLoom product decision. No official NCTB any-three solver requirement is established. No code, tests, dependencies, database, merge or deployment changed.
