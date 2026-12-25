# 146 — NCTB Source-Tier, Rights-State & Bangla Physics Lexicon Claim Audit (Batch 143)

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 143 — final provenance and lexical claim-state audit  
**Document ID:** MINDLOOM-NCTB-CLAIM-STATE-AUDIT-146  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — evidence classification and documentation correction  
**Research date:** 2026-12-25  
**Scope:** audit the source authority of every NCTB/Physics term and unit claim across documents 61, 83, 141, 142, 143 and 145; distinguish official NCTB evidence from BOU, Teachers Portal, CLDR, NIST, third-party transcriptions and OCR; set a canonical claim-status model.  
**Change type:** Documentation only. No code, tests, dependencies, database, merge or deployment changed.

---

## 0. Executive result

The source hierarchy is now explicit. **No Bangla Physics term in the current candidate lexicon is verified against an official 2026 NCTB page image.**

This does not mean the candidate terms are necessarily wrong. It means their authority is different:
- BOU HSC Physics and the Bangladesh Teachers Portal can corroborate Physics usage, but are not NCTB SSC textbooks.
- CLDR 49 provides localized display names, not curriculum definitions or a safe parser alias list.
- BIPM/NIST provide normative measurement and conversion evidence, not Bangla school terminology.
- Third-party NCTB PDF copies/transcriptions and the nctb-mcp OCR metadata are discovery sources only until official file/page-image review.
- LLM/OCR output is never primary evidence.

The candidate terms must remain `CANDIDATE`, `CORROBORATED_NON_NCTB`, `THIRD_PARTY_TRANSCRIPTION` or `OCR_POINTER_ONLY`. None may be marked `NCTB_VERIFIED`.

---

## 1. Canonical source tiers

| Tier | Source class | Example | Permitted claim |
|---|---|---|---|
| P0 | Primary legislation/standards | NCTB Act 2018 Gazette, BIPM, NIST, Unicode CLDR | statutory ownership, standard unit notation, locale patterns and exact conversion evidence |
| P1 | Official NCTB edition source | exact NCTB listing, official PDF bytes, title/imprint page, human-reviewed page image | official edition identity and NCTB textbook terminology |
| P2 | Other official educational source | Bangladesh Open University HSC Physics, Bangladesh Teachers Portal | educational corroboration, not NCTB-specific claims |
| P3 | Third-party copy/transcription | third-party-hosted 2018 PDF, 2026 chapter transcription | candidate terminology/page hints only |
| P4 | Third-party OCR/metadata | nctb-mcp manifest/JSON with `verified=false` | discovery and review queue only |
| P5 | Model-generated/OCR-only suggestion | LLM term mapping, OCR extraction without human check | hypothesis only; never evidence |

A lower tier cannot upgrade itself to a higher tier. An OCR record with `agent_checked=true` is still P4 until human review of a primary page image.

---

## 2. Canonical claim-state model

Each claim must have separate fields:

- `source_tier`;
- `source_id`;
- `source_file_sha256`;
- `source_url`;
- `edition`;
- `language`;
- `printed_page`;
- `pdf_page`;
- `page_image_human_reviewed`;
- `raw_transcription`;
- `human_verified_transcription`;
- `semantic_adjudication`;
- `reviewer_ids`;
- `rights_state`;
- `claim_state`.

Allowed claim states:

| State | Meaning |
|---|---|
| `HYPOTHESIS` | suggested by model or researcher; no reliable source |
| `OCR_POINTER_ONLY` | extracted heading/page pointer; no human page-image review |
| `THIRD_PARTY_TRANSCRIPTION` | appears in a third-party copy/transcription; exact official page not verified |
| `CORROBORATED_NON_NCTB` | supported by BOU/Teachers Portal or another official educational source, but not NCTB |
| `STANDARD_VERIFIED` | supported by an applicable normative standard (BIPM/NIST/CLDR) |
| `NCTB_PAGE_REVIEWED` | exact official NCTB PDF/page image reviewed by a human; transcription verified |
| `NCTB_SEMANTIC_ADJUDICATED` | Physics and Bangla reviewers agree on the term's meaning in context |
| `NCTB_VERIFIED` | source identity, page image, exact transcription, semantics and rights basis all approved |

Do not use one boolean `verified` for all these stages.

---

## 3. Current term claim audit

| Candidate term | Current source evidence | Correct claim state | NCTB verified? |
|---|---|---|---|
| দ্রুতি / speed | NCTB third-party OCR title pointer; BOU/Teachers Portal educational corroboration | CORROBORATED_NON_NCTB + OCR_POINTER_ONLY | NO |
| বেগ / velocity | NCTB third-party OCR title pointer; BOU/Teachers Portal educational corroboration | CORROBORATED_NON_NCTB + OCR_POINTER_ONLY | NO |
| দূরত্ব / distance | NCTB third-party OCR title pointer; BOU educational material | CORROBORATED_NON_NCTB + OCR_POINTER_ONLY | NO |
| সরণ / displacement | NCTB third-party OCR title pointer; BOU educational material | CORROBORATED_NON_NCTB + OCR_POINTER_ONLY | NO |
| ত্বরণ / acceleration | NCTB third-party OCR title pointer; BOU/Teachers Portal material | CORROBORATED_NON_NCTB + OCR_POINTER_ONLY | NO |
| মন্দন / deceleration | BOU HSC source; no verified NCTB page locator | CORROBORATED_NON_NCTB | NO |
| আদিবেগ / initial velocity | BOU HSC source; NCTB page not verified | CORROBORATED_NON_NCTB | NO |
| প্রাথমিক বেগ / initial velocity | candidate translation; exact NCTB occurrence not verified | HYPOTHESIS | NO |
| শেষবেগ / final velocity | BOU HSC source; NCTB page not verified | CORROBORATED_NON_NCTB | NO |
| অন্তিম বেগ / final velocity | candidate translation; exact NCTB occurrence not verified | HYPOTHESIS | NO |
| সমবেগ / uniform velocity | candidate term; official page not verified | HYPOTHESIS | NO |
| সমদ্রুতি / uniform speed | candidate term; official page not verified | HYPOTHESIS | NO |
| সমত্বরণ / uniform acceleration | candidate term; official page not verified | HYPOTHESIS | NO |
| ধনাত্মক/ঋণাত্মক দিক | candidate language for coordinate direction | HYPOTHESIS | NO |

### 3.1 Semantic facts vs textbook wording

Physics distinctions can be independently established from authoritative scientific sources:
- speed is scalar; velocity is vector;
- distance is scalar path length; displacement is vector change in position;
- acceleration is rate of change of velocity;
- deceleration is acceleration opposite the velocity direction, not simply negative acceleration.

These are valid general Physics concepts. They do not prove the exact Bangla term, definition or wording used by NCTB in a specific edition.

### 3.2 Required D20 decision

D20 must approve two things separately:
1. the semantic model MindLoom uses (speed/velocity, distance/displacement, acceleration/deceleration);
2. the exact Bangla aliases/terms admitted from the selected curriculum edition.

The first may be supported by general Physics evidence. The second requires the exact official textbook page and human review.

---

## 4. Current unit alias claim audit

### 4.1 Normative unit facts

| Claim | Source tier | State |
|---|---|---|
| `m`, `s`, SI prefix case rules | BIPM | STANDARD_VERIFIED |
| One solidus maximum unless parentheses remove ambiguity | BIPM | STANDARD_VERIFIED |
| Exact km/h factor 5/18 m/s | exact SI definitions; NIST table is rounded | STANDARD_VERIFIED after exact derivation |
| International mi/h factor 1397/3125 m/s | NIST/international mile definition | STANDARD_VERIFIED |
| International ft/s factor 381/1250 m/s | NIST/international foot definition | STANDARD_VERIFIED |
| km/h² factor 1/12960 m/s² | exact SI definitions | STANDARD_VERIFIED |
| km/(h·s) factor 5/18 m/s² | exact SI definitions | STANDARD_VERIFIED |
| `km/h/s` is an approved canonical symbol | BIPM says repeated solidus is ambiguous | REJECTED |
| `mph`, `kph`, `sec`, `মি/সেক` are canonical SI symbols | CLDR display data only | REJECTED as canonical; DISPLAY_ONLY_CANDIDATE |

### 4.2 Textbook/localized aliases

Bangla names such as:
- মিটার;
- কিলোমিটার;
- সেন্টিমিটার;
- সেকেন্ড;
- মিনিট;
- ঘণ্টা/ঘন্টা;
- মিটার প্রতি সেকেন্ড;
- কিলোমিটার প্রতি ঘণ্টা;
- মিটার প্রতি বর্গ সেকেন্ডে;

remain `CANDIDATE` until the official NCTB page image and a Bangla reviewer confirm spelling and usage. CLDR localized display names may be stored as display candidates but are not automatically parser aliases.

---

## 5. Current source/edition evidence audit

### 5.1 2026 NCTB metadata repository

- third-party nctb-mcp manifest v0.3.0;
- 57 books;
- 0 human-verified items;
- Physics Bangla and English each 190 topics, 0 verified;
- Bangla 52 agent-checked rows, English 3; all remain `verified=false`;
- Bangla flags include OCR-digit confusion, English-number pairing and added-by-hand;
- page pointers differ between Bangla and English;
- 2026 PDF hashes and byte counts are maintainer assertions; MindLoom did not independently acquire PDF bytes or recompute hashes.

### 5.2 2018 NCTB copy and 2026 transcription

Document 61 uses:
- a third-party-hosted 2018 PDF copy that identifies NCTB as publisher;
- a third-party 2026 chapter transcription claiming exact printed text.

Neither was acquired from the official NCTB listing and human-verified against the official page image in this audit. The apparent 60 mph conversion discrepancy and 60 s/300 s conflict must not be called confirmed NCTB source errors.

### 5.3 Official NCTB edition gate

For the exact 2026 Bangla and English books, require:
- official listing URL;
- direct official PDF link;
- title/imprint page;
- exact publisher;
- edition/language;
- SHA-256 computed from acquired bytes;
- PDF page count;
- printed/PDF page offset;
- rights statement;
- third-party component status.

Until then:
- `edition_identity=CANDIDATE`;
- `publisher_status=UNKNOWN`;
- `section16_2_applicability=CONDITIONAL`;
- `term_claim_state=OCR_POINTER_ONLY`.

---

## 6. Rights and content-use state

### 6.1 Statutory ownership

NCTB Act 2018 section 16(2) states that copyright (`গ্রন্থস্বত্ব`) in all textbooks and other books **published by the Board** vests in the Board. This is verified from the official Gazette page image and BDLaws text.

The exact 2026 edition must still be proven to be Board-published, not merely Board-approved. Third-party components may have separate rights.

### 6.2 Copyright Rules 2026

The official Copyright Office-hosted 2026 PDF is explicitly a preliminary draft. Proposed educational Rule 44 provisions are not current law. No final Gazette rule was identified in this audit.

### 6.3 MindLoom status

No operation-specific licence has been obtained. Full-text OCR, persistent text storage, embeddings/RAG, external prompt processing, translation/adaptation, audio, public display, commercial use and model training remain `NOT_LICENSED`.

A third-party metadata project's CC BY 4.0 licence does not automatically cover copied NCTB headings/objectives or underlying textbook content.

---

## 7. Corrections required in downstream consumers

1. Do not display any term with `OCR_POINTER_ONLY` as “NCTB verified”.
2. Do not use a BOU/Teachers Portal term as proof of NCTB terminology.
3. Do not treat CLDR `mph/kph/sec` as canonical unit symbols.
4. Do not ingest the third-party NCTB metadata JSON wholesale under CC BY without separating copied textbook expression.
5. Do not generate textbook-derived lesson content from the scanned PDF until the rights gate is passed.
6. Do not use the apparent 60 mph discrepancy as a benchmark fixture until the official page image is verified.
7. Do not merge Bangla and English page numbers into one field.
8. Do not set `verified=true` from `agent_checked=true`.

---

## 8. Final claim-state decision

| Claim | Current state |
|---|---|
| General Physics semantics speed/velocity/distance/displacement/acceleration | STANDARD/EDUCATIONAL CORROBORATION |
| Exact Bangla NCTB term wording | NOT VERIFIED |
| Exact 2026 NCTB page pointers | THIRD-PARTY OCR POINTERS |
| Exact 2026 PDF hash | THIRD-PARTY ASSERTION |
| Exact 2026 publisher | UNKNOWN pending official imprint |
| NCTB Act 2018 section 16(2) | STATUTE VERIFIED |
| Section 16(2) application to 2026 edition | CONDITIONAL |
| CLDR bn default/native profiles | STANDARD VERIFIED |
| BIPM unit syntax and NIST conversion factors | STANDARD VERIFIED |
| Bangla unit aliases | CANDIDATE |
| MindLoom NCTB licence | NOT OBTAINED |
| Full-text ingestion | BLOCKED |

**Final status:** IN_RESEARCH / DRAFT. The evidence tiers and claim states are now explicit. No Bangla NCTB term is promoted to verified, and no rights or source gap is hidden by an OCR/model confidence score. No code, tests, dependencies, database, merge or deployment changed.

---

## 9. References

- [61 — Bangladesh Textbook Unit Vocabulary & Conversion Discrepancy Audit](61-bangladesh-textbook-unit-vocabulary-and-conversion-discrepancy-audit.md)
- [83 — Bangla/English Physics Semantic Lexicon](83-bangla-english-physics-semantic-lexicon-unit-aliases-and-deceleration-sign.md)
- [141 — D04/D19/D20 CLDR/BIPM/NIST Locale & Unit Profile](141-d04-d19-d20-cldr-bipm-nist-locale-and-unit-profile-batch138.md)
- [142 — Kinematics Unit/Alias Collision Register & NCTB Term-Review Queue](142-collision-tested-kinematics-unit-alias-table-and-nctb-term-review-queue-batch139.md)
- [143 — NCTB Official Page Verification & Rights Gate](143-nctb-official-page-verification-statutory-rights-correction-and-ai-licence-gate-batch140.md)
- [145 — NCTB Metadata Provenance Audit](145-nctb-2026-metadata-provenance-ocr-and-bilingual-page-pointer-audit-batch142.md)
