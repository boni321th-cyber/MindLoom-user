# 52 — Bangladesh 2027 SSC Curriculum Version & Textbook Drift Audit

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 49 — 2027 SSC curriculum/version confirmation  
**Document ID:** MINDLOOM-BD-SSC-2027-052  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — official assessment notice confirmed; textbook edition discrepancy requires PDF verification  
**Parent documents:** 00, 46, 49, 50, 51  
**Repository:** boni321th-cyber/MindLoom-user  
**Branch:** docs/mindloom-architecture-plan  
**Change type:** Documentation only. No application code, tests, dependencies, database, merge or deployment changed.

---

## 0. Executive result

The official NCTB-hosted 2027 SSC/equivalent assessment-instruction PDF confirms:
- the instructions apply from the 2027 SSC/equivalent examination;
- the 2027 examination will be held on the full syllabus;
- Physics is 100 marks, split into 75 theory and 25 practical;
- Physics theory is 40 creative, 10 short-answer and 25 MCQ marks;
- practical assessment includes an experiment/procedure, report/result explanation and viva.

This confirms that the 2026 SSC regular cohort and 2027 SSC cohort must not share one examination-syllabus profile.

A separate edition discrepancy surfaced:
- an independent textbook index labels a 2026–2027 Class 9–10 Physics edition as 366 pages and lists 14 chapters, including a final chapter “Physics to Save Life”;
- the 2026 Class 9–10 guide lists 13 chapters, ending with “Radioactivity and Electronics”;
- a Government Cloud Drive mirror is linked from the 2026–2027 index, but its full PDF was not successfully retrieved or page-verified in this batch.

Therefore the 14-chapter claim is **unverified secondary-source evidence**, not an approved textbook fact. The official 2027 assessment PDF confirms full-syllabus assessment but does not by itself prove the exact contents of the 2026–2027 Physics textbook.

## 1. Official 2027 NCTB assessment evidence

### R1 — NCTB-hosted 2027 SSC/equivalent subject-wise assessment instructions

- Official Government Cloud Drive document:
  https://drive.egovcloud.gov.bd/index.php/s/gFsEkHX33WKLut2
- Direct PDF download:
  https://drive.egovcloud.gov.bd/index.php/s/gFsEkHX33WKLut2/download
- Retrieved PDF: 7 pages.
- Relevant source lines: page 1 lines 3–7 identify the instructions as effective from the 2027 SSC/equivalent examination; page 3 lines 179–199 describe Physics assessment; page 5 line 305 states the 2027 SSC/equivalent examination will be full syllabus.
- Findings:
  - The title states that subject-wise assessment instructions and mark distribution apply from the 2027 SSC/equivalent examination.
  - The closing note states the 2027 SSC/equivalent examination will be held on the full syllabus.
  - Physics is allocated 100 marks.
  - Theory: 75 marks (creative 40, short-answer 10, MCQ 25).
  - Practical: 25 marks, including experiment/procedure, report/result explanation and viva.
- Reliability: primary NCTB-hosted government document; strong evidence for examination structure and full-syllabus status.
- Limitation: the PDF is an assessment/mark-distribution document, not the complete Physics textbook or full chapter-by-chapter content.

## 2. 2026 vs 2027 cohort distinction

### 2.1 2026 SSC regular cohort

The official DSHE notice dated 5 October 2025 states that the 2026 SSC examination would use a rearranged syllabus for the 2025 academic-year Class 10 cohort, following the transition back from the scrapped curriculum. This was documented in Batch 48.

### 2.2 2027 SSC cohort

The NCTB-hosted assessment document now confirms full-syllabus assessment for the 2027 SSC/equivalent examination.

### 2.3 Architecture consequence

A learner profile must not infer the assessment scope solely from:
- current calendar year;
- class/grade label;
- textbook edition;
- “SSC” as a generic examination label.

At minimum, it needs an explicit examination cohort and syllabus version. If a learner is preparing for SSC 2026, SSC 2027 or a later examination, the curriculum profile must resolve the correct policy from its source record.

## 3. 2026–2027 textbook edition discrepancy

### R2 — Independent 2026–2027 textbook index

- URL: https://nctbbooks.com/book/physics-class-nine-ten/
- Retrieved page lines: 47–57 identify the edition and download/mirror links; lines 61–90 list 14 chapters; lines 97–115 describe page count and class/stream.
- Claims made by the page:
  - 2026–2027 academic edition;
  - 366 pages;
  - 14 chapters;
  - chapter 13 is “Modern Physics and Electronics”;
  - chapter 14 is “Physics to Save Life”;
  - Government Cloud Drive mirror is provided.
- Reliability: secondary independent textbook index; not an NCTB publication.
- Limitation: this page's claims have not been independently checked against every page of the official PDF in this batch.

### R3 — 2026 Class 9–10 Physics guide

- URL: https://rehmanahmad.com/textbooks/bangladesh/class-9/physics/
- Retrieved page lines 49–52 and 55–104 describe the 2026 academic-year edition as 13 chapters; chapter 13 is “Radioactivity and Electronics”.
- Reliability: secondary textbook guide linking to an official NCTB Google Drive file.
- Limitation: guide metadata is not a substitute for the full official PDF.

### 3.1 Discrepancy register

| Item | 2026 guide | 2026–2027 index | Status |
|---|---|---|---|
| Chapter count | 13 | 14 | Unresolved |
| Chapter 13 title | Radioactivity and Electronics | Modern Physics and Electronics | Unresolved |
| Chapter 14 | Not listed | Physics to Save Life | Unresolved |
| Page count | 366 | 366 | Consistent but not independently PDF-verified |
| Official file | Google Drive link | Government Cloud Drive mirror | File bytes not compared |

The NCTB 2026–2027 book is said to be available as a 104.9 MB Government Cloud Drive file:
https://drive.egovcloud.gov.bd/index.php/s/QciQ1yYNg2c6Jmf

The file link was opened, but its PDF bytes/content could not be retrieved for page-by-page verification in this research batch. Do not treat the 14-chapter list as confirmed until the official PDF is accessible and inspected.

## 4. Curriculum-reform horizon

### R4 — Reporting on 2027 textbook revisions and 2028 curriculum reform

- URL: https://www.tbsnews.net/bangladesh/education/nctb-revises-138-textbooks-ahead-major-curriculum-reform-2028-1624266
- Publication date: 6 December 2026.
- Reported findings:
  - NCTB revised 138 textbooks for the 2027 academic year.
  - Broader curriculum reforms are planned for the 2028 academic year.
  - Reported revisions include language/history/ICT-related content and other subject changes.
- Reliability: contemporary reporting citing NCTB sources; not the official curriculum order itself.
- Limitation: the report does not establish that the Physics numerical content or motion chapter changed.
- Architecture consequence: curriculum and textbook profiles need version/effective-date metadata and a revalidation workflow. Do not assume that a textbook edition update implies a change to the kinematics model, or that a curriculum reform has no effect until its official learning outcomes are checked.

## 5. Revised curriculum-profile requirements

Add the following required dimensions to the curriculum profile design:

| Field | Why it is needed |
|---|---|
| jurisdiction | Bangladesh/NCTB or another authority |
| curriculum_version | Distinguish National Curriculum 2012, 2022 and later reforms |
| academic_year | Identify the year in which the learner studies the textbook |
| exam_year | Identify the SSC/HSC examination cohort |
| exam_candidate_type | Regular, irregular, improvement/repeater when syllabus differs |
| grade_band | Class 9–10, HSC XI–XII, etc. |
| stream | Science, Humanities, Business Studies, Dakhil, etc. |
| subject_code | Resolve official subject identity |
| textbook_edition | Record the actual book edition/version |
| assessment_syllabus_version | Full/rearranged/short syllabus and its official notice |
| effective_from | Prevent use of future or expired syllabus |
| source_provenance | Official source URL, notice date, hash/retrieval timestamp |
| verification_status | Official-source verified vs secondary-source only |

These are proposed fields, not an approved schema. Store the profile as a versioned record rather than scattering year-specific branches through the engines.

## 6. Implications for D01 numeric policy

This batch does not create new physical bounds. It confirms a new requirement:

- Numeric limits must be attached to the capability/model profile, not directly to the examination year.
- Curriculum profile selects learning outcomes, examples and expected explanation depth.
- Capability/model profile determines whether the engine can execute the requested physical model.
- Verification policy establishes whether the result is independently verified.
- A curriculum may contain a problem beyond the current implemented model; the system should explain the boundary or route to a separately implemented capability.
- A new textbook chapter such as “Physics to Save Life”, if confirmed, must not automatically create a new engine or alter existing engine boundaries.

## 7. Decisions and evidence status

| Decision/evidence | Current state |
|---|---|
| 2027 SSC full-syllabus status | CONFIRMED from NCTB-hosted PDF |
| 2027 Physics marks distribution | CONFIRMED from NCTB-hosted PDF |
| 2026 vs 2027 SSC cohort difference | CONFIRMED by 2026 DSHE and 2027 NCTB documents |
| 2026–2027 textbook has 14 chapters | SECONDARY CLAIM; pending official PDF inspection |
| New “Physics to Save Life” chapter | SECONDARY CLAIM; pending official PDF inspection |
| 2028 curriculum reform | Reported plan; official implementation document still required |
| D01 numeric endpoints | OPEN; none approved |
| Application implementation | Not authorized and not performed |

## 8. Recommendation

1. Add explicit examination cohort, academic year, curriculum version and assessment syllabus version to the curriculum profile.
2. Keep curriculum metadata independent from capability/model execution contracts.
3. Use the NCTB-hosted 2027 assessment document as the primary source for 2027 examination structure.
4. Do not copy the 14-chapter claim into the canonical taxonomy until the official 2026–2027 Physics PDF is inspected.
5. Re-audit all curriculum profiles when NCTB issues the 2028 curriculum documents.
6. Continue D01 research without numeric endpoints until curriculum/model scope and physical-domain review are complete.

**D01 remains OPEN.** Batch 49 closes the 2027 SSC assessment-status uncertainty, but the 2026–2027 textbook chapter discrepancy and 2028 reform details remain unresolved.

## 9. Next research sequence

1. Locate an accessible copy of the official 2026–2027 Physics PDF and verify its SHA-256, page count, contents page and Motion chapter pages.
2. Compare the 2026 and 2026–2027 Motion chapter section-by-section, especially worked examples, notation, units and exercise types.
3. Extract a source-tagged motion corpus with printed page, PDF page, original number tokens, units, derived values, significant figures and model assumptions.
4. Separate the corpus into 1D constant acceleration, free fall, projectile, graph interpretation and circular motion.
5. Derive a capability-to-curriculum coverage map without introducing topic-specific engines.

**Audit statement:** research/documentation only. No code, tests, dependencies, database, merge or deployment changed.


## Correction addendum — Batch 58 (25 December 2026)

The NCTB-published Class 9–10 Physics textbook prescribed from the 2018 academic year was located in a hosted PDF copy. It states first publication September 2012, revised edition September 2017, and its contents table lists 14 chapters, including Chapter 14 “জীবন বাঁচাতে পদার্থবিজ্ঞান” (Physics to Save Life).

Source: https://www.sohopathi.com/wp-content/uploads/2018/07/Secondary-2018-Class-910-Physics-Class-9-10-BV-PDF-Web-.pdf

Therefore “Physics to Save Life” is not historically new in the 2026–2027 secondary index. The index's 14-chapter listing matches the 2018 book's chapter count, while the 2026 guide's 13-chapter listing conflicts with that historical NCTB-published edition. The exact 2026–2027 official PDF remains unverified, so the discrepancy remains OPEN; do not infer a newly added chapter or update the canonical taxonomy.

See Batch 58, document 61, for the complete source reconciliation and unit-vocabulary findings.
