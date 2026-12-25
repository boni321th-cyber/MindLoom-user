# 143 — NCTB Official Textbook Page-Verification Protocol, Statutory Rights Correction & AI Licence Gate (Batch 140)

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 140 — NCTB rights correction and official page verification workflow  
**Document ID:** MINDLOOM-NCTB-PAGE-VERIFICATION-RIGHTS-GATE-143  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — legal/source workflow; no licence or permission obtained  
**Parents:** 97–99, 142  
**Research date:** 2026-12-25  
**Scope:** correct the NCTB Act 2018 section 16(2) reading; distinguish Board-published from Board-approved textbooks; assess the 2026 preliminary Copyright Rules draft; define rights-safe official PDF acquisition, page-image review, terminology adjudication and operation-specific licence evidence.  
**Change type:** Documentation only. No NCTB PDF was copied into the repository; no application code, tests, dependencies, database, merge or deployment changed.

---

## 0. Executive result

The legal/source audit found a material correction and a material limitation.

### 0.1 Corrected statutory ownership finding

The official NCTB Act 2018 section 16(2) states:

> সকল পাঠ্যপুস্তক এবং বোর্ড কর্তৃক প্রকাশিত অন্যান্য পুস্তকের গ্রন্থস্বত্ব বোর্ডের অধিকারে থাকিবে।

The official Bangladesh Gazette page image (22 October 2018, printed page 13186, PDF page index 7) visibly reads **গ্রন্থস্বত্ব** (copyright), not **প্রচ্ছদ** (cover). The official BDLaws consolidated text also reproduces this clause.

The earlier architecture conclusion that section 16(2) only covered textbook covers was wrong and is withdrawn. Documents 97, 98 and 99 now carry correction addenda.

### 0.2 Critical scope distinction: published by Board vs approved by Board

Section 16(1) concerns textbooks published or approved by the Board for school prescription (subject to its proviso). Section 16(2)'s copyright-vesting wording applies to textbooks and other books **published by the Board**.

Therefore the rights check for a particular edition must establish whether it was:
- published by NCTB/Board; or
- merely approved by NCTB but published by another entity.

Do not treat approval as proof of Board publication. Verify the exact title page, imprint, official listing and publication record.

### 0.3 Copyright Rules 2026 document is a preliminary draft

The official Copyright Office-hosted PDF is titled `কপিরাইট বিধিমালার প্রাথমিক খসড়া` (Preliminary Draft Copyright Rules). Its first page labels it a preliminary draft and compares existing 2006 rules with proposed 2026 provisions.

It is not a final Gazette notification in the evidence inspected here. Its proposed Rule 44 includes educational/personal-use/research/criticism provisions, but these are proposed text, not current permission. No general commercial AI textbook-ingestion, full-text RAG, embedding or model-training permission was established.

### 0.4 Current MindLoom rights status

For full-text NCTB ingestion, OCR, extraction, persistent storage, embeddings, RAG, translation, audio, public display, vendor processing or model training:

<badge>UNKNOWN / UNLICENSED</badge>

The statutory ownership basis is stronger than the previous audit stated, but MindLoom has not obtained a licence. The exact 2026 edition's publication/imprint and any separately owned third-party components still require documentary verification.

---

## 1. Corrected statutory chain

### 1.1 NCTB Act 2018 — section 16

The official Gazette page image shows:

- section 16(1): a textbook may not be prescribed in schools unless published or approved by the Board, subject to the Government proviso;
- section 16(2): copyright in all textbooks and other books published by the Board shall vest in the Board.

The word is **গ্রন্থস্বত্ব**. The earlier draft misread it as **প্রচ্ছদ**. This is a transcription/source-reading error, not a legal ambiguity.

### 1.2 NCTB Act 2018 — section 22

Section 22 repeals the 1983 Ordinance and includes transitional provisions. Section 22(2)(b) transfers the old Board's existing rights/intellectual property to the new Board.

The corrected legal chain is therefore:
1. the 1983 Ordinance provided a copyright-vesting basis for Board-published books;
2. the 2018 Act repealed the old Ordinance;
3. the 2018 Act itself expressly provides copyright vesting in section 16(2) for textbooks and other books published by the Board;
4. section 22(2)(b) separately addresses transfer of pre-existing rights/intellectual property.

The earlier claim that the 2018 Act omitted the copyright-vesting rule is withdrawn.

### 1.3 Copyright Act 2023 — interaction remains a legal-review item

The Copyright Act 2023 contains general first-ownership, government-work, infringement and exception provisions. The NCTB Act 2018 section 16(2) is a specific statutory ownership clause for Board-published textbooks and books.

This research does not give a final legal opinion on:
- the precise interaction between section 16(2) and Copyright Act 2023 section 15;
- the applicable copyright term for each category of Board-published work;
- separate rights in commissioned/third-party photographs, diagrams, maps, illustrations, translations or other embedded material;
- contributor contracts and rights reservations;
- whether a particular 2026 edition is a Board-published work or only Board-approved.

A Bangladesh IP lawyer should confirm these issues against the exact edition and contracts.

---

## 2. Copyright Rules 2026 — preliminary draft, not enacted permission

### 2.1 Source verification

The Copyright Office's official object storage hosts:

`কপিরাইট বিধিমালার প্রাথমিক খসড়া`

The first page is a comparison table:
- current provisions under the Copyright Rules 2006;
- proposed provisions under the draft Copyright Rules 2026.

The first page explicitly says preliminary draft. The file path includes 2026/8. No final Gazette number, effective date or promulgation instrument was identified in this audit.

### 2.2 Proposed Rule 44 content

The draft proposes provisions under Copyright Act 2023 section 70 for matters such as:
- personal study/research and personal use;
- criticism/review;
- reporting current events;
- certain short extracts in educational compilations, subject to conditions;
- reproduction/adaptation by teachers or students in teaching or examinations;
- limited performances within educational institutions;
- other specified library/educational uses.

These are draft proposals. They do not become current law merely because the Copyright Office hosts the PDF.

### 2.3 No automatic commercial-AI exception

Even if a final rule later includes an educational exception, it must be read for:
- eligible person/institution;
- educational purpose;
- quantity/portion limits;
- attribution;
- commercial/non-commercial restriction;
- permitted digital reproduction;
- storage duration;
- online access;
- third-party/vendor processing;
- embedding/RAG;
- prompt submission;
- translation/adaptation;
- text-to-speech;
- AI training/fine-tuning;
- derivative output and public display.

The draft text inspected here does not expressly create a general permission for a commercial AI tutor to ingest and persist the full textbook, build embeddings, submit full text to model providers or train models on it.

Do not rely on proposed Rule 44 until a final Gazette instrument is found and counsel confirms that the exact MindLoom operation falls within its final wording.

### 2.4 Rule-status check required before launch

The legal owner must obtain:
- final Gazette number and date, if rules have been made;
- certified final rule text;
- effective date;
- any amendment/corrigendum;
- official Copyright Office guidance on section 70.

If no final rules exist, record that response and continue with the licence route. Do not infer an exception from a preliminary draft.

---

## 3. Exact 2026 NCTB edition identity — verification protocol

The third-party NCTB metadata repository records a candidate 2026 Bangla Physics PDF and an official NCTB listing URL, but it labels all extracted items `verified:false` and says the Bangla PDF is scanned with no text layer. The official 2026 listing and PDF page images could not be directly opened/downloaded during this audit.

This metadata is a pointer, not primary proof.

### 3.1 Required acquisition steps

1. Navigate from the official NCTB website to the exact 2026 textbook listing.
2. Capture the official listing URL, retrieval time, page title and link target.
3. Follow only the official link to the PDF; record redirects and final host.
4. Download the exact Bangla edition and, separately, the English edition if needed.
5. Compute SHA-256 from the raw PDF bytes.
6. Record file size, PDF page count, creation/modification metadata and PDF parser version.
7. Verify title page, imprint, publisher, edition, class/subject, language, ISBN (if present), copyright notice and publisher identity.
8. Verify the printed page numbering against PDF page offsets.
9. Check whether the file has a text layer; if scanned, record that OCR is derived and untrusted until human review.
10. Store only in a rights-approved, access-controlled evidence area. Do not upload the PDF to the public architecture repository.

### 3.2 Required source identity record

```json
{
  "source_id": "NCTB-PHYSICS-9-10-BN-2026",
  "official_listing_url": "https://nctb.gov.bd/...",
  "official_pdf_url": "https://...",
  "retrieved_at_utc": "timestamp",
  "edition": "2026",
  "class": "9-10",
  "subject": "Physics",
  "language": "Bangla",
  "publisher_as_printed": "to be verified from title page",
  "isbn": null,
  "pdf_sha256": "sha256",
  "file_size_bytes": 0,
  "pdf_page_count": 0,
  "text_layer_present": false,
  "rights_notice_as_printed": "short transcription only",
  "source_status": "OFFICIAL_SOURCE_VERIFIED",
  "imprint_status": "PENDING_HUMAN_REVIEW",
  "rights_status": "PENDING"
}
```

This is a schema illustration, not actual NCTB metadata. Do not fill placeholder values from third-party OCR.

### 3.3 Edition and publisher proof

For section 16(2), the exact question is whether the specific edition was **published by the Board**.

Evidence should include:
- official NCTB listing entry;
- title/imprint page identifying publisher;
- publication/copyright page;
- official Board catalogue/record;
- any printing contractor identified separately from publisher/rightsholder;
- edition/language identifiers.

A printing contractor or distributor is not automatically the copyright owner. Conversely, Board approval alone is not proof that the Board published the book.

---

## 4. Rights-safe page-image and term verification

### 4.1 Page-image review protocol

For the relevant pages:
- unit and prefix pages (candidate printed pages 15–19);
- distance/displacement page (candidate printed page 39);
- speed/velocity page (candidate printed page 40);
- acceleration page (candidate printed page 43);

a human reviewer must inspect the official PDF page image.

The page pointers come from third-party OCR metadata and remain unverified until this step is completed.

### 4.2 Reviewer roles

Each term should be reviewed by:
1. Physics subject-matter reviewer — concept, scalar/vector, dimensions, sign and physical meaning.
2. Bangla language reviewer — spelling, morphology, usage and ambiguity.
3. Optional English-edition reviewer — correspondence with the English term.
4. A second adjudicator when the first two reviewers disagree.

No single LLM or OCR result can set `term_verified=true`.

### 4.3 Rights-safe evidence record

For each term:
- source ID and PDF SHA-256;
- printed page and PDF page;
- page-image hash if lawfully generated/stored;
- exact short term only;
- short source locator;
- reviewer-authored paraphrase (not copied textbook definition);
- semantic classification;
- reviewer IDs and timestamps;
- dispute status;
- rights basis for the review;
- status `CANDIDATE`, `HUMAN_REVIEWED`, `ADJUDICATED` or `VERIFIED`.

Do not store whole textbook pages, long definitions, worked examples or exercises in the public glossary.

### 4.4 Page-image retention

- Do not retain page images in the product corpus unless the licence or a documented legal basis permits it.
- If an internal review copy is necessary, use restricted access, short retention and deletion after adjudication unless a licence permits longer storage.
- Store page references and file hashes as evidence metadata.
- Do not use page images or OCR text for model training/fine-tuning without explicit rights.
- Do not submit the full textbook PDF to external model providers as a shortcut for terminology extraction unless the licence explicitly covers that processing.

---

## 5. Operation-specific NCTB licence matrix

A generic permission to “use textbooks for education” is not sufficient. The licence request must identify each operation.

| Operation | Permission must expressly cover | MindLoom status |
|---|---|---|
| Download/acquire source PDF | access and internal copy | NOT CONFIRMED |
| OCR/page image processing | scanning, OCR, extraction and derivative text | NOT LICENSED |
| Persistent source storage | server/cloud/database storage, backups | NOT LICENSED |
| Extracted text storage | text passages, metadata and derived records | NOT LICENSED |
| Embeddings | vectorization and persistent vector storage | NOT LICENSED |
| RAG retrieval | internal retrieval and prompt construction | NOT LICENSED |
| External model processing | sending text/extracts to named AI vendors and regions | NOT LICENSED |
| Translation | Bangla↔English or other language translation | NOT LICENSED |
| Adaptation | summaries, derivative lessons, transformed exercises | NOT LICENSED |
| Text-to-speech/audio | spoken rendering of protected text | NOT LICENSED |
| Accessibility | alternate formats, screen-reader or accessible copies | NOT LICENSED |
| Public display | showing pages, excerpts, diagrams or text to learners | NOT LICENSED |
| Commercial service | paid/free platform use and institutional subscriptions | NOT LICENSED |
| Subcontractors | OCR/cloud/AI vendors and onward processing | NOT LICENSED |
| AI training/fine-tuning | parameter updates, model training or dataset creation | NOT LICENSED |
| Evaluation/benchmarking | test corpus and stored outputs | NOT LICENSED unless explicitly covered |
| Retention/deletion | term, backup expiry, revocation and takedown | NOT LICENSED |

The licence should specify:
- exact editions and languages;
- covered components and excluded third-party works;
- territory and term;
- non-exclusive/exclusive status;
- commercial and non-commercial scope;
- users/institutions;
- permitted formats and operations;
- model-provider/vendor names and processing locations;
- attribution requirements;
- storage/retention/deletion;
- sublicensing;
- audit rights;
- termination and takedown;
- liability/indemnity;
- authorised signatory and evidence of delegation.

---

## 6. Rights status and decision gate

### 6.1 Statutory ownership vs MindLoom permission

These are separate facts:

- **Likely/conditional rightsholder:** NCTB/Board, if the exact edition is a textbook published by the Board within section 16(2).
- **MindLoom licence:** not obtained.
- **Third-party component rights:** unknown.
- **2026 final Rules status:** no final Gazette notification identified in this audit; preliminary draft only.
- **D20 textbook term verification:** pending official page-image review.

A public download link is not a licence. A statutory rightsholder identity is not a licence. A proposed educational exception is not current law.

### 6.2 Stop conditions

Do not enable full-text textbook ingestion if:
- exact edition/publisher is unverified;
- section 16(2) applicability is unclear;
- third-party components are not cleared;
- the licence omits OCR/storage/embedding/RAG/vendor processing;
- final rule status is assumed from a draft;
- licence term/territory/commercial scope is absent;
- revocation/deletion obligations cannot be met.

A limited glossary of short terms with source pointers and original paraphrases may be separately assessed by counsel; do not treat it as permission to ingest the book.

---

## 7. RTI and permission request package

### 7.1 Existing records to request

Ask the Board/Copyright Office for:
1. official publication record and title/imprint page for the exact 2026 Bangla/English edition;
2. official rights statement and confirmation of section 16(2) applicability;
3. any third-party component/translation agreements or redacted rights clauses;
4. Board resolution/delegation naming the officer authorised to license digital use;
5. any existing digital/OCR/online-learning/AI licences;
6. final Copyright Rules Gazette number/date/effective date, if made;
7. official guidance currently applied to section 70;
8. any existing permission templates for commercial educational platforms.

Request existing records, not a newly created legal opinion. Where commercial/confidential material is protected, request severable or redacted rights clauses and a certified summary.

### 7.2 Permission request

Separately ask NCTB for a signed licence that covers the exact operations in Section 5. An RTI response, public listing or confirmation of ownership is not itself a licence.

No request has been sent in this research batch.

---

## 8. Source-reading corrections made

| Earlier statement | Corrected statement |
|---|---|
| NCTB Act 2018 section 16(2) covers textbook covers | It vests copyright (`গ্রন্থস্বত্ব`) in Board-published textbooks and other books |
| The 2018 Act omitted the old copyright-vesting clause | Section 16(2) expressly repeats the copyright-vesting rule |
| Post-2018 NCTB textbook ownership must rely only on Copyright Act 2023 government-work rules/contracts | For Board-published books, section 16(2) is a direct statutory basis; exact edition and third-party components still need proof |
| Preliminary Copyright Rules 2026 may be treated as the section 70 rules | It is a preliminary draft, not a final gazetted rule in the evidence inspected |
| Free NCTB PDF download implies educational reuse permission | No; statutory ownership and MindLoom licence are separate |

---

## 9. Exit state

| Evidence | Status |
|---|---|
| NCTB Act 2018 section 16(2) | VERIFIED from official Gazette page image and BDLaws text |
| NCTB Act 2018 section 22 transition | VERIFIED from Gazette |
| 2026 exact edition Board-publication status | NOT YET HUMAN-VERIFIED |
| Third-party 2026 page metadata | POINTER ONLY; verified=false |
| Official NCTB PDF page-image review | NOT COMPLETED |
| Third-party component rights | UNKNOWN |
| Copyright Rules 2026 preliminary draft | VERIFIED AS DRAFT |
| Final Copyright Rules Gazette | NOT LOCATED in this audit |
| MindLoom operation-specific licence | NOT OBTAINED |
| D20 Bangla terminology | CANDIDATE; not verified |
| Public full-text ingestion | BLOCKED |
| Code/tests/dependencies/database/merge/deployment | UNCHANGED |

**Final status:** IN_RESEARCH / DRAFT. The statutory rights error is corrected and the official page/rights workflow is specified. The exact 2026 textbook edition still needs official source/imprint verification, human page-image review and an operation-specific licence before MindLoom may ingest or reuse its full content.

---

## 10. Primary references

### Official laws and Gazette

- National Curriculum and Text-Book Board Act 2018, section 16(1)–(2) and section 22: https://bdlaws.minlaw.gov.bd/act-print-1275.html
- Official Bangladesh Gazette, 22 October 2018, NCTB Act 2018: https://www.dpp.gov.bd/upload_file/gazettes/28310_73675.pdf
- Copyright Act 2023, section 70: https://bdlaws.minlaw.gov.bd/act-1452/act-chapter-print-2424.html

### Copyright Office draft

- Preliminary Draft Copyright Rules 2026 (official Copyright Office storage): https://objectstorage.ap-dcc-gazipur-1.oraclecloud15.com/n/axvjbnqprylg/b/V2Ministry/o/office-copyrightoffice/2026/8/de3e531d-f8e1-441f-a59e-2582a8b8671d.pdf

### NCTB source pointers

- Official NCTB 2025 secondary textbook listing/archive: https://nctb.portal.gov.bd/pages/static-pages/6922e0c0933eb65569e28767
- NCTB 2026 listing URL recorded by third-party metadata: https://nctb.gov.bd/pages/static-pages/695b99afc4774958d7b70612
- Third-party page-reference metadata (not authoritative; all terms unverified): https://github.com/Imnasir-X/nctb-mcp

**Legal note:** This is an evidence and product-compliance research record, not a legal opinion. Obtain Bangladesh IP counsel's review before relying on an exception or signing a commercial licence.


## Third-party PDF metadata clarification — Batch 142

The `nctb-mcp` repository records the following 2026 Physics PDF metadata:
- Bangla: 106,445,726 bytes, 366 pages, no text layer, SHA-256 `a07b3b39443031be268dce826592b69fbea61adffc52cf6d5bea800abcdd004d`.
- English: 52,876,931 bytes, 366 pages, partial text layer (~20 pages), SHA-256 `914ad6f4c87d8f136ce172b2e410e754b9faf7e2e8c15043254917b3b1b1dedb`.
- Both are claimed by the metadata maintainer to have been downloaded from NCTB's 2026 listing on 2026-11-07.

These are **third-party assertions only**. MindLoom did not acquire the PDF bytes, inspect the title/imprint page or recompute either hash in this audit. Do not populate an official source record with these values as independently verified. The exact edition's Board-publication status remains UNKNOWN until the official listing and source file are independently checked.
