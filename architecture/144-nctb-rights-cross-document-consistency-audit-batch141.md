# 144 — NCTB Rights Cross-Document Consistency Audit & Corrected Legal Decision State (Batch 141)

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 141 — NCTB rights cross-document consistency and citation audit  
**Document ID:** MINDLOOM-NCTB-RIGHTS-CROSSDOC-AUDIT-144  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — read-only legal/source consistency review  
**Research date:** 2026-12-25  
**Scope:** verify all NCTB/copyright/rights architecture documents after the section 16(2) correction; ensure no cover-only ownership claim remains; reconcile Copyright Rules 2006, the preliminary 2026 draft and section 70; restate the conditional rights/permission state for MindLoom.  
**Change type:** Documentation only. No code, tests, dependencies, database, merge or deployment changed.

---

## 0. Executive result

The NCTB statutory correction has been propagated through the identified rights documents. The cross-document scan found and corrected:
- the earlier section 16(2) misreading in documents 97, 95 and downstream rights workflows;
- the stale “2018 Act cover-only” conclusion in document 95's supplemental section;
- the stale 2026 Rules status in document 96/95/97/98/99;
- the page-review rights assumptions in document 142.

The current consistent legal/evidence position is:

1. NCTB Act 2018 section 16(2) expressly vests copyright (`গ্রন্থস্বত্ব`) in all textbooks and other books **published by the Board**.
2. Section 16(1)'s “published or approved” language must not be confused with section 16(2)'s “published by the Board” copyright-vesting condition.
3. The exact 2026 Physics edition's Board-publication/imprint record is still not human-verified in this audit.
4. Third-party illustrations, photographs, maps, translations and other embedded works may have separate rights.
5. The Copyright Rules 2026 PDF found on the official Copyright Office storage is expressly a preliminary draft, not a final Gazette rule.
6. Section 70 of the Copyright Act 2023 depends on purposes/conditions in rules; the old 2006 Rules are still referenced administratively but do not clearly resolve the new section 70(1) educational/TDM exception mapping.
7. MindLoom has no operation-specific NCTB licence. Full-text ingestion and reuse remain blocked.

This is a research consistency result, not a legal opinion.

---

## 1. Primary-source hierarchy

| Source | Authority | Correct use |
|---|---|---|
| NCTB Act 2018 official Gazette page image | Primary legislation | Read section 16(1)–(2), section 22 and exact Bengali term |
| BDLaws consolidated NCTB Act 2018 | Official consolidated legal text | Cross-check the Gazette wording |
| Copyright Act 2023 official text | Primary legislation | First ownership, infringement, assignment and section 70 exception framework |
| Copyright Rules 2006 Gazette | Existing rules text | Identify current legacy rules and old-Act references |
| Copyright Office preliminary Draft Rules 2026 | Official-hosted draft only | Track proposed changes; not a current permission |
| NCTB official listing/title/imprint | Primary publication evidence | Establish whether the exact edition was published by the Board |
| Third-party NCTB metadata repository | Secondary metadata | Page pointers and discovery only; never ownership or term-verification authority |
| Private guide/parallel text | Third-party copyrighted work | Excluded from NCTB official term evidence |

---

## 2. Cross-document consistency matrix

| Document | Previous risk | Current correction/status |
|---|---|---|
| 91 — Edition provenance/OCR confidence | Third-party OCR rights statement could be mistaken for primary title-page proof | Retains OCR as unverified metadata; no ownership conclusion from OCR alone |
| 93 — Chapter 2 page-pointer review | OCR/page offsets could be treated as verified | Retains page pointers as review queue only |
| 94 — Human review integrity | Review pipeline can mutate metadata without proof | Retains reviewer-state and validation gaps |
| 95 — Content rights/educational exceptions | Supplemental section 379 incorrectly said 2018 s16(2) covered “covers” | Corrected to copyright vesting; 2026 draft status addendum added |
| 96 — Section 70/2006 Rules crosswalk | Did not mention the newly located 2026 preliminary draft | Added draft-only status; current rule mapping remains unresolved |
| 97 — Chain of title | Main source-reading error said “cover”, not copyright | Corrected throughout; section 16(2) now stated accurately |
| 98 — Rights evidence workflow | Initial rights questions assumed 2018 ownership gap | Reframed around Board-publication proof, section 16(2), third-party components and licence authority |
| 99 — RTI chain-of-title | RTI questions could ask the wrong ownership issue | Corrected to request publication records, section 16(2) evidence, third-party contracts and final Rules status |
| 100 — Clean-room authoring | Could be mistaken as a licence workaround | Remains explicit that clean-room authoring does not legalize unlicensed ingestion |
| 142 — Unit/term review queue | Page review could proceed without rights gate | Added statutory ownership and draft-rule gate; no page image retained or term verified |
| 143 — Page verification/rights gate | New consolidated workflow | Correct primary-source position and operation-specific licence matrix |

### 2.1 Search result

The only remaining use of `প্রচ্ছদ` in the corrected rights documents is in explicit correction statements saying the earlier reading was wrong. No operative conclusion continues to claim that section 16(2) is cover-only.

---

## 3. Corrected statutory ownership logic

### 3.1 Section 16(1) vs section 16(2)

Do not collapse the two provisions:

- **16(1):** controls whether a textbook may be prescribed/treated as a school textbook based on Board publication or approval, subject to the statutory proviso.
- **16(2):** says copyright in all textbooks and other books published by the Board vests in the Board.

Therefore the evidence record must include an exact `publication_status`:
- `BOARD_PUBLISHED`;
- `BOARD_APPROVED_THIRD_PARTY_PUBLISHED`;
- `UNKNOWN`.

Only `BOARD_PUBLISHED` supports the direct section 16(2) conclusion. A Board approval stamp alone is not enough.

### 3.2 1983→2018 transition

- Old 1983 Ordinance section 15(2) vested copyright in Board-published textbooks/books.
- NCTB Act 2018 repealed the old Ordinance.
- NCTB Act 2018 section 16(2) independently provides the same core copyright-vesting rule for Board-published textbooks/books.
- Section 22(2)(b) transfers pre-existing Board rights/intellectual property.

The previous claimed post-2018 omission is withdrawn.

### 3.3 Third-party components

The Board's copyright in the book does not prove that it can license every third-party embedded component without restriction. Each component may be:
- authored by a Board employee;
- commissioned under a contract;
- licensed from a third party;
- sourced from a public domain/open licence;
- created by a photographer/illustrator/translator under separate terms.

The exact licence must identify excluded or separately licensed components.

---

## 4. Section 70 and Rules status

### 4.1 Current legal issue

Copyright Act 2023 section 70(1) ties certain non-infringing acts to purposes and conditions specified in rules. The publicly available Copyright Rules 2006 text was made under the Copyright Act 2000 and defines “the Act” by reference to that old Act. Text search did not identify an express general educational/TDM exception or a section 70 reference.

The mapping from the old rules to section 70(1) of the 2023 Act remains unresolved.

### 4.2 Preliminary Draft Copyright Rules 2026

The official Copyright Office-hosted PDF:
- is titled `কপিরাইট বিধিমালার প্রাথমিক খসড়া`;
- explicitly labels itself a preliminary draft on page 1;
- compares the existing 2006 Rules with proposed 2026 provisions;
- proposes a Rule 44 with personal study/research, criticism/review and certain educational reproduction/adaptation conditions.

It is not a final Gazette instrument in the evidence inspected here. Its proposed Rule 44 must not be treated as current law.

### 4.3 Product conclusion

Do not infer permission for:
- full textbook OCR;
- persistent extracted-text storage;
- embeddings/vector databases;
- RAG;
- prompt submission to external model vendors;
- translation/adaptation;
- public display;
- text-to-speech;
- commercial platform use;
- model training/fine-tuning.

A final rule or licence must expressly cover the exact operation and user/usage class.

---

## 5. Exact 2026 edition — remaining primary evidence

The 2026 Bangla Physics metadata is still a third-party pointer, not primary publication proof. The official NCTB 2026 listing and exact PDF title/imprint page were not directly opened in this audit.

Required:
1. official NCTB listing entry;
2. official PDF link/redirect chain;
3. title/imprint page showing publisher;
4. copyright/rights notice;
5. edition/language/page-count metadata;
6. SHA-256 of exact downloaded PDF;
7. confirmation whether the English edition is separately translated/commissioned;
8. third-party component list or a statement identifying any separate rights.

Until this exists, record:
- `edition_identity = CANDIDATE`;
- `publisher_status = UNKNOWN`;
- `section16_2_applicability = CONDITIONAL`;
- `mindloom_licence_status = NOT_LICENSED`.

---

## 6. Rights-safe terminology workflow

The term-review process may proceed only within a documented lawful review basis.

- OCR metadata may generate page pointers but cannot verify terms.
- Human reviewers inspect the official page image.
- Store short terminology labels, source page locator, own paraphrase and reviewer metadata.
- Do not copy full definitions, worked examples or exercises into the public glossary.
- Do not retain page images or full OCR text in the product corpus without permission.
- Do not submit the full PDF to an external model provider without a licence covering that processing.
- Record a term's source-verification state separately from its semantic-review state and rights state.

Required status fields:
- `source_verified`;
- `page_image_human_reviewed`;
- `term_transcription_verified`;
- `semantic_adjudicated`;
- `rights_basis_verified`;
- `licence_id`;
- `reviewer_ids`;
- `source_sha256`;
- `page_locator`.

---

## 7. Corrections and change log

| Date | Correction |
|---|---|
| 2026-12-25 | Direct Gazette image review confirmed `গ্রন্থস্বত্ব`, not `প্রচ্ছদ`, in NCTB Act 2018 s16(2) |
| 2026-12-25 | Documents 97, 98, 99 corrected; document 95 supplemental claim corrected |
| 2026-12-25 | Document 96 updated to classify Copyright Rules 2026 as preliminary draft |
| 2026-12-25 | Document 142 updated with statutory ownership and rights gate |
| 2026-12-25 | Document 143 created as consolidated page-verification and licence workflow |

---

## 8. Final decision state

| Decision/evidence | Status |
|---|---|
| NCTB Act 2018 s16(2) meaning | VERIFIED: Board-published books' copyright vests in Board |
| Board-published status of exact 2026 Bangla Physics edition | UNKNOWN pending official imprint/listing |
| Board-published status of exact 2026 English edition | UNKNOWN pending official imprint/listing |
| Third-party component rights | UNKNOWN |
| Copyright Rules 2006 compatibility with 2023 s70(1) | UNRESOLVED |
| Copyright Rules 2026 | PRELIMINARY DRAFT ONLY in inspected source |
| Final Rules Gazette/effective date | NOT LOCATED in this audit |
| MindLoom licence | NOT OBTAINED |
| Full-text OCR/storage/RAG/translation/public display/training | BLOCKED |
| D20 textbook term verification | NOT COMPLETED |
| Legal opinion | NOT OBTAINED |

**Final status:** IN_RESEARCH / DRAFT. The previous section 16(2) legal error is corrected and no operative cover-only claim remains. The Board's statutory copyright position is conditional on exact Board publication; MindLoom remains unlicensed for the listed digital operations. No code, tests, dependencies, database, merge or deployment changed.

---

## 9. Primary references

1. NCTB Act 2018, section 16 and 22: https://bdlaws.minlaw.gov.bd/act-print-1275.html
2. Official Bangladesh Gazette, 22 October 2018: https://www.dpp.gov.bd/upload_file/gazettes/28310_73675.pdf
3. Copyright Act 2023, section 70: https://bdlaws.minlaw.gov.bd/act-1452/act-chapter-print-2424.html
4. Official Copyright Office preliminary Draft Rules 2026: https://objectstorage.ap-dcc-gazipur-1.oraclecloud15.com/n/axvjbnqprylg/b/V2Ministry/o/office-copyrightoffice/2026/8/de3e531d-f8e1-441f-a59e-2582a8b8671d.pdf
5. NCTB 2026 metadata pointer (third-party, not authoritative): https://github.com/Imnasir-X/nctb-mcp
