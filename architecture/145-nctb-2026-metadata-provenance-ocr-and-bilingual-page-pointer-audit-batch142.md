# 145 — NCTB 2026 Metadata Provenance, OCR Claim-State & Bilingual Page-Pointer Audit (Batch 142)

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 142 — NCTB metadata provenance and term-claim status audit  
**Document ID:** MINDLOOM-NCTB-METADATA-PROVENANCE-145  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — third-party metadata audit; no official textbook page-image verification  
**Research date:** 2026-12-25  
**Scope:** inspect the NCTB 2026 metadata repository's README, DATA_LICENSE, manifest and Bangla/English Physics JSON; classify source provenance, hashes, OCR status, human review, page pointers, copied-text rights and the evidence state of candidate terms.  
**Change type:** Documentation only. No NCTB PDF downloaded or copied; no code, tests, dependencies, database, merge or deployment changed.

---

## 0. Executive result

The NCTB metadata project provides useful discovery pointers, but it is not an authoritative textbook transcription and has **zero human-verified items** in the audited manifest.

### Verified facts about the third-party metadata project

- Dataset version: `0.3.0`, tag `nctb-data@0.3.0`.
- Edition metadata: 2026, Class 9–10.
- Dataset scope: structure, IDs, chapter/section titles, learning objectives and page pointers; no textbook body text or exercise/worked-example text in the manifest policy.
- Books represented: 57.
- Total metadata counts: 656 chapters, 1,299 topics, 955 objectives, 218 worked examples and 1,610 exercise pointers.
- Total human-verified items: 0.
- The manifest status is explicitly draft/machine-extracted (OCR), not human-verified.
- Physics Bangla and English each have 190 topic records and 0 verified items.
- Bangla Physics has 52 `agent_checked` topic records, but `verified` remains false for all 190.
- English Physics has 3 `agent_checked` topic records, but `verified` remains false for all 190.
- Bangla Physics has review flags: 2 `ocr-digit-confusion`, 5 `number-from-en-pairing`, 8 `added-by-hand`.
- English Physics has 1 `ocr-uncertain` flag.
- The Bangla PDF is recorded as scanned images with no text layer; English has a partial text layer (~20/366 pages), and chapter 2 is not identified as text-searchable.
- The maintainer reports both 2026 PDFs were downloaded from NCTB's official listing on 2026-11-07. This audit did not independently download the PDFs or recompute their hashes.

**Conclusion:** OCR headings and page pointers may be used to prioritize human review. They must not be marked official, verified, or used as sole evidence for a curriculum term.

---

## 1. Repository and data provenance

### 1.1 Repository identity

Third-party repository: `Imnasir-X/nctb-mcp`, branch `main`.

Audited files:
- `README.md` — source/edition claims, page pointers, verification status and workflow;
- `DATA_LICENSE.md` — metadata/content rights distinction;
- `data/manifest.json` — dataset version, book list, counts and per-book hashes;
- `data/physics-9-10-bn.json` — Bangla Physics metadata;
- `data/physics-9-10-en.json` — English Physics metadata.

The repository is not NCTB and says it is not affiliated with NCTB.

### 1.2 Manifest evidence

| Field | Third-party manifest value | Evidence status |
|---|---|---|
| dataset | nctb-data | repository assertion |
| dataset_version | 0.3.0 | repository assertion |
| edition | 2026 | repository assertion; source listing pointer recorded |
| status | draft: machine-extracted (OCR), not human-verified | explicit project status |
| books | 57 | manifest count |
| total verified_items | 0 | manifest count |
| content_policy | structure/IDs/titles/objectives/page pointers only; no body/exercise/worked-example text | project policy statement |
| textbook rights | NCTB reserves all rights | project statement consistent with printed notice, not independent title-page review |

### 1.3 PDF provenance claims

The repository records:

| Edition | Filename | Bytes | PDF pages | Text layer | SHA-256 |
|---|---|---:|---:|---|---|
| Bangla Physics | `Secondary (BV)-2026_Class 9-10_Physics_compressed.pdf` | 106,445,726 | 366 | none; scanned page images | `a07b3b39443031be268dce826592b69fbea61adffc52cf6d5bea800abcdd004d` |
| English Physics | `Physics  9, com _compressed.pdf` | 52,876,931 | 366 | partial (~20 pages) | `914ad6f4c87d8f136ce172b2e410e754b9faf7e2e8c15043254917b3b1b1dedb` |

The metadata states both PDFs were downloaded from links on the official NCTB 2026 listing on 2026-11-07, and the Google Drive/egovcloud mirrors served files of identical size.

**Important:** the current audit did not retrieve the PDF bytes. The SHA-256 values and byte counts above are third-party assertions, not independently verified file evidence in MindLoom's chain-of-custody. The official 2026 listing page and page images were not opened successfully in this session.

Do not copy these hashes into a MindLoom `OFFICIAL_SOURCE_VERIFIED` record until the exact PDF is acquired from the official listing and its hash is independently computed.

---

## 2. Human review state — no term is verified

### 2.1 Manifest counts

| Metadata item | Bangla Physics | English Physics |
|---|---:|---:|
| Chapters | 13 | 13 |
| Topics | 190 | 190 |
| Objectives | 143 | 144 |
| Worked examples | 98 | 98 |
| Exercises | 146 | 146 |
| Verified items | 0 | 0 |
| Agent-checked topic rows | 52 | 3 |
| Human-verified topic rows | 0 | 0 |

`agent_checked=true` means the repository maintainer's agent corrected some OCR/structure against page images. It does not mean a named human reviewed or verified the item.

### 2.2 Bangla review flags

| Flag | Count | Meaning |
|---|---:|---|
| `ocr-digit-confusion` | 2 | OCR may have confused a digit/section number |
| `number-from-en-pairing` | 5 | a number may have been inferred/paired from English metadata |
| `added-by-hand` | 8 | item was manually added to the structure |
| `verified=true` | 0 | no item has completed human verification |

These flags are material to page-pointer accuracy. A page/section number with `number-from-en-pairing` or `added-by-hand` must be independently checked against the printed Bangla page.

### 2.3 English review flags

- 190 topic records;
- 0 human-verified;
- 3 agent-checked;
- 1 `ocr-uncertain` flag.

The English partial text layer does not prove that Chapter 2 is text-searchable. The repository explicitly says chapter 2 coverage is not identified and cannot be assumed searchable.

---

## 3. Bilingual Chapter 2 page-pointer comparison

The Bangla and English editions use different printed-page and PDF-page pointers. They must be reviewed independently.

| Concept/topic | Bangla printed/PDF page | English printed/PDF page | Current title evidence | Verification |
|---|---:|---:|---|---|
| Chapter 2 — Motion / গতি | 32–61 / 37–66 | 31–60 / 36–65 | OCR metadata | unverified |
| 2.4 — Distance and Displacement / দূরত্ব ও সরণ | 39 / 44 | 38 / 43 | OCR metadata | unverified |
| 2.5 — Speed and Velocity / দ্রুতি এবং বেগ | 40 / 45 | 39 / 44 | OCR metadata | unverified |
| 2.6 — Acceleration / ত্বরণ | 43 / 48 | 42 / 47 | Bangla `title_alt=null`; English title present | unverified |

### 3.1 Implications

1. Do not copy English printed page numbers into Bangla page references or vice versa.
2. Do not infer that Bangla 2.6 is titled “Acceleration” in the same exact way as English; the Bangla `title_alt` is null and must be checked against the image.
3. Do not assume the 2026 book has the same pagination as the 2025 edition or a third-party guide.
4. Page pointers are discovery hints only until the exact edition's PDF page image is checked.
5. OCR headings may be misspelled or normalized; store raw transcription and reviewer-corrected term separately.

### 3.2 Candidate term state

| Term | Candidate source pointer | What is currently known | Status |
|---|---|---|---|
| দূরত্ব / Distance | Bangla p39/PDF44; English p38/PDF43 | metadata title only | CANDIDATE |
| সরণ / Displacement | same 2.4 heading | metadata title only | CANDIDATE |
| দ্রুতি / Speed | Bangla p40/PDF45; English p39/PDF44 | metadata title only | CANDIDATE |
| বেগ / Velocity | same 2.5 heading | metadata title only | CANDIDATE |
| ত্বরণ / Acceleration | Bangla p43/PDF48; English p42/PDF47 | Bangla title_alt missing; English title only | CANDIDATE |
| মন্দন / Deceleration | no exact metadata pointer established | not found in reviewed metadata result | PENDING |
| আদিবেগ / Initial velocity | no exact metadata pointer established | not found in reviewed metadata result | PENDING |
| শেষবেগ / Final velocity | no exact metadata pointer established | not found in reviewed metadata result | PENDING |

No definitions, examples or textbook explanations have been verified. The titles alone do not establish the exact semantic definitions.

---

## 4. Dataset licence versus underlying NCTB content

### 4.1 What the metadata project says

The repository's `DATA_LICENSE.md` says:
- the textbooks belong to NCTB;
- the printed rights statement is “All rights reserved by the Publisher”;
- PDFs are freely distributed by Government;
- the metadata compilation is CC BY 4.0;
- textbook text and images are not covered by the metadata licence;
- headings and learning-objective sentences are copied from the books;
- the maintainer treats those as short factual quotations and tracks a permission letter to NCTB as follow-up;
- any NCTB removal request is to be honoured.

This is the maintainer's stated position, not a legal determination that every copied heading/objective is freely reusable.

### 4.2 What MindLoom may and may not infer

The third-party CC BY 4.0 licence does not give the maintainer rights it does not own. It cannot automatically license:
- the underlying NCTB textbook;
- full textbook page images;
- copied learning-objective sentences;
- copied textbook definitions/exercises;
- third-party illustrations or translations.

Potentially reusable project-created metadata (IDs, selection/arrangement, page pointers and review-state structure) must be separated from copied NCTB expression, and the exact licence scope must be reviewed. Do not ingest the entire JSON file under the assumption that every string is CC BY.

### 4.3 MindLoom policy

- Do not treat the dataset's CC BY licence as an NCTB content licence.
- Do not import its OCR headings/objectives into the production curriculum as verified text.
- Do not use the 2026 PDF or OCR output for full-text RAG, embeddings, prompt submission or training without a direct licence/counsel-approved basis.
- If using metadata as a discovery pointer, preserve attribution and `verified=false`, and do not republish copied textbook sentences.
- Build the learner-facing glossary from human-adjudicated short terms and original paraphrases after a rights review.

---

## 5. NCTB Act 2018 ownership condition and metadata status

The official NCTB Act 2018 section 16(2) vests copyright in textbooks and other books **published by the Board**. The metadata repository asserts that the publisher is NCTB and records a title/imprint address, but this audit did not inspect the official title page or retrieve the PDF bytes.

Therefore the exact edition's current MindLoom evidence state is:

| Field | Status |
|---|---|
| Official listing URL | recorded by third-party metadata; not directly opened |
| Publisher name in JSON | NCTB; third-party assertion |
| Title/imprint page | not independently reviewed |
| Raw PDF bytes | not acquired in this audit |
| SHA-256 | third-party value only |
| Rights statement | third-party transcription only |
| Section 16(2) applicability | CONDITIONAL on Board publication |
| Third-party components | UNKNOWN |
| MindLoom licence | NOT OBTAINED |

The statutory correction is verified; the exact book-specific application is not.

---

## 6. Required human verification workflow

### 6.1 Source acquisition

1. Start from the official NCTB listing.
2. Acquire the exact edition from the official link.
3. Record redirect chain and final host.
4. Compute SHA-256 locally.
5. Inspect title/imprint/copyright pages.
6. Record PDF page count and printed-page offset.
7. Preserve source file only under a rights-approved access policy.

### 6.2 Page review

For each candidate page:
1. Render the exact official PDF page.
2. Reviewer reads the image, not just OCR.
3. Record exact printed term and page locator.
4. Compare with English edition independently.
5. Physics reviewer determines semantic meaning/dimension/scalar-vector type.
6. Bangla reviewer confirms spelling and usage.
7. A second reviewer adjudicates ambiguity.
8. Only then may the record be marked human-reviewed.

### 6.3 Review status model

Use separate statuses:

- `SOURCE_POINTER_ONLY`;
- `OFFICIAL_FILE_ACQUIRED`;
- `IMPRINT_VERIFIED`;
- `PAGE_IMAGE_REVIEWED`;
- `TRANSCRIPTION_VERIFIED`;
- `SEMANTIC_ADJUDICATED`;
- `RIGHTS_BASIS_VERIFIED`;
- `PRODUCTION_ELIGIBLE`.

No one flag should collapse all these states into `verified=true`.

### 6.4 Minimum review record

Each term must bind:
- source ID;
- official listing URL;
- PDF SHA-256;
- edition/language;
- printed and PDF page;
- page-image hash if lawfully stored;
- raw OCR term;
- human-verified transcription;
- reviewer-authored paraphrase;
- semantic concept ID;
- dimension and quantity kind;
- Bangla/English pair evidence;
- review status and reviewer IDs;
- rights basis/licence ID.

---

## 7. Corrections to MindLoom's current term-review queue

Document 142's page pointers are retained as third-party review targets, with these additional constraints:

1. Bangla and English page numbers must be stored separately.
2. The Bangla 2.6 title has no English `title_alt` in the metadata; do not fill it from English without image review.
3. All 190 Physics topics in each edition remain unverified.
4. The 52 Bangla and 3 English `agent_checked` rows remain unverified.
5. OCR-digit-confusion, number-from-English-pairing and added-by-hand flags require priority review.
6. `মন্দন`, `আদিবেগ`, `শেষবেগ`, `সমদ্রুতি` and similar candidate terms have no verified NCTB page locator in this metadata snapshot; keep them pending.
7. No page image or full OCR text should be copied into the public architecture repo.

---

## 8. Exit state

| Area | Status |
|---|---|
| Third-party manifest inspected | YES |
| 57-book dataset count | VERIFIED as manifest value |
| Dataset human-verified items | 0 |
| Physics Bangla topics | 190; 0 verified |
| Physics English topics | 190; 0 verified |
| Agent-checked rows | 52 Bangla / 3 English; still unverified |
| Page-pointer comparison | COMPLETE as metadata comparison |
| Official PDF bytes/hash | NOT independently verified |
| Official title/imprint page | NOT reviewed |
| Bangla term definitions | NOT verified |
| CC BY scope | Metadata-only claim; copied textbook strings not automatically licensed |
| NCTB Act 2018 s16(2) | Verified statutory text; exact edition application conditional |
| MindLoom licence | NOT OBTAINED |
| Production curriculum term status | NONE VERIFIED |

**Final status:** IN_RESEARCH / DRAFT. The third-party NCTB metadata is useful for a human review queue, but none of the Physics terms or page pointers has passed human verification. The exact 2026 PDF provenance and Board-publication condition still require primary-source acquisition. No code, tests, dependencies, database, merge or deployment changed.

---

## 9. References

### Third-party metadata (discovery only)

- [nctb-mcp README](https://github.com/Imnasir-X/nctb-mcp/blob/main/README.md)
- [nctb-mcp DATA_LICENSE](https://github.com/Imnasir-X/nctb-mcp/blob/main/DATA_LICENSE.md)
- [manifest.json](https://github.com/Imnasir-X/nctb-mcp/blob/main/data/manifest.json)
- [Bangla Physics metadata](https://github.com/Imnasir-X/nctb-mcp/blob/main/data/physics-9-10-bn.json)
- [English Physics metadata](https://github.com/Imnasir-X/nctb-mcp/blob/main/data/physics-9-10-en.json)

### Primary legal/source references

- [NCTB Act 2018](https://bdlaws.minlaw.gov.bd/act-print-1275.html)
- [Official Bangladesh Gazette, 22 October 2018](https://www.dpp.gov.bd/upload_file/gazettes/28310_73675.pdf)
- [NCTB 2026 listing URL recorded by the metadata project](https://nctb.gov.bd/pages/static-pages/695b99afc4774958d7b70612)

The third-party repository is not NCTB and does not certify textbook text, publisher identity or copyright permissions.
