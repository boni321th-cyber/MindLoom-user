
# 95 — Bangladesh NCTB Content Rights, Educational Exceptions & AI Ingestion Risk Audit

**Batch:** 92 — curriculum content licensing and digital-use policy  
**Status:** IN_RESEARCH / DRAFT — statutory and secondary-source research; no legal opinion or licence obtained  
**Scope:** Bangladesh Copyright Act 2023, Copyright Rules 2006 as listed by WIPO Lex, NCTB rights statements, digital education, OCR/RAG, translation/adaptation, AI training, accessibility and MindLoom source-ingestion policy.  
**Change type:** Documentation only. No application code, tests, dependencies, database, merge or deployment changed.

---

## 0. Executive decision

MindLoom must not treat an NCTB textbook PDF being freely downloadable as permission to copy, OCR, store, translate, adapt, train on, or publicly redistribute the textbook's expressive content.

The official NCTB listing makes the textbook available for free distribution, but the NCTB dataset's book metadata and its DATA_LICENSE.md record the printed rights statement:
- Bangla: “প্রকাশক কর্তৃক সর্বস্বত্ব সংরক্ষিত”
- English: “All rights reserved by the Publisher”

Free access/distribution and a reuse licence are different questions.

The Bangladesh Copyright Act 2023:
- defines copyright to include reproduction and material storage of literary works in electronic/digital form, as well as translation and adaptation;
- defines publication of literary works to include making them available to the public through a retrievable digital/electronic medium;
- gives the government first ownership of a government work unless a different contract applies, and provides a 60-year post-publication term for government works;
- makes section 70 exceptions subject to purposes and conditions specified in rules;
- provides a specific accessible-format exception for blind readers subject to non-profit, production-cost and anti-commercialisation safeguards;
- does not itself provide a simple blanket “educational use” or AI text-and-data-mining permission.

A 2026 DFDL regional AI-law report states that Bangladesh has no dedicated TDM exception and no express statutory permission for AI training/fine-tuning; it characterises the available exceptions as limited and says no Bangladeshi court has yet ruled on AI training. This is secondary legal analysis, not a court ruling.

**Recommended MindLoom policy until a Bangladesh IP lawyer confirms the exact rule/licence position:**
1. Do not ingest and retain full NCTB PDF page images or full-page OCR as a general-purpose production knowledge corpus.
2. Do not fine-tune/train any model on NCTB textbook text or images without written permission or a documented legal basis approved by counsel.
3. Do not expose full textbook text, worked-example statements, diagrams, or page images in the MindLoom UI without permission.
4. Prefer original teaching explanations built from independently expressed scientific/mathematical facts, formulas and methods, with source attribution/page references and without copying textbook expression.
5. Keep only the minimum bibliographic/locator metadata necessary, while separately reviewing copied headings and learning-objective lines.
6. Seek a written NCTB/actual-rightsholder licence covering OCR, storage, internal search/RAG, transformation, translation, public display, excerpts, accessibility, vendor processing, retention and AI training as distinct rights.

This is a risk-control recommendation, not a legal conclusion that every limited quotation or internal educational use is prohibited.

## 1. Primary legal source and current-law boundary

### 1.1 Copyright Act 2023 is the current statute

The official Laws of Bangladesh page identifies the Copyright Act 2023 (Act No. 34 of 2023), dated 18 September 2023, as repealing and re-enacting the Copyright Act 2000:
- https://bdlaws.minlaw.gov.bd/act-details-1452.html?lang=en
- WIPO Lex record: https://www.wipo.int/wipolex/en/legislation/details/23028

Do not rely on the repealed 2000 Act's section 72 “fair use” list as if it were the current statutory text. Older papers and websites may still quote the 2000 Act; they must be labelled historical.

### 1.2 Copyright scope includes electronic reproduction, storage, translation and adaptation

Section 2(7) defines copyright in literary works to include:
- reproduction and material storage of a work by handwritten, electronic, digital or other means;
- issuing copies to the public;
- producing, reproducing, performing or publishing translations;
- making adaptations.

Official source:
- https://bdlaws.minlaw.gov.bd/act-details-1452.html?lang=en#section-2

This matters to OCR/RAG because creating OCR text, extracted page images, chunk files, embedding inputs, caches or backups may involve copies or electronic storage. Whether a particular temporary or technical copy falls within a limitation depends on the full facts and applicable rules; do not assume all pipeline copies are automatically exempt.

### 1.3 Retrievable digital availability is included in publication

Section 3(1)(b) includes making literary works available to the public in a retrievable digital/electronic medium within the definition of publication. Section 3(4)(a) excludes certain classroom recitations, performances and lectures from “publication”; it does not itself grant a general right to reproduce textbook pages or place full OCR in a public app.

Official source:
- https://bdlaws.minlaw.gov.bd/act-1452/section-52629.html

Do not confuse:
- giving a teacher permission to lecture in a classroom;
- reproducing a textbook page in a database;
- storing OCR in an internal retrieval index;
- making a copy retrievable by app users.

These are different acts and may have different legal treatment.

### 1.4 First ownership and government-work duration

Section 15(1) generally makes the author the first copyright owner. Section 15(2)(ঙ) states that, unless a different contract applies, the government is first owner of a government work. Section 2(49) defines government work to include work performed or issued under the order, direction or control of government departments, agencies, institutions or statutory public authorities.

Section 28 states that copyright in a government work lasts for 60 years after the year of first publication.

Official sources:
- https://bdlaws.minlaw.gov.bd/act-details-1452.html?lang=en
- https://bdlaws.minlaw.gov.bd/act-details-1452.html?lang=en#section-15

Do not infer from government authorship that a textbook is public domain. The statute provides a term for government-work copyright; NCTB's printed rights statement also reserves rights. The exact rights chain for a given textbook edition (NCTB, government, commissioning agreement, contributors, publisher/typographical rights) must be confirmed from the relevant contracts or an authoritative NCTB statement.

### 1.5 Publisher's typographical arrangement

Section 32 provides a separate publisher right concerning the typographical arrangement of a book edition for commercial publication, lasting 25 years after first publication of that edition.

Official source:
- https://bdlaws.minlaw.gov.bd/act-details-1452.html?lang=en

This is distinct from copyright in the underlying text and illustrations. A scan or page-image distribution can implicate multiple rights; do not treat the page layout as free merely because the underlying scientific formula is a fact.

## 2. Section 70 and the educational-exception ambiguity

### 2.1 What section 70 says

Section 70(1) provides that reproduction, adaptation, recording, dissemination, broadcast, display, publication, exploitation or translation of literary, dramatic, musical or artistic works does not infringe copyright when carried out for the purposes and under the conditions specified in rules.

Section 70(2) separately provides an accessible-format exception for blind readers:
- special formats such as Braille may be created/imported by a person or organisation working for the benefit of visually impaired people;
- copies must be distributed to visually impaired people on a completely non-profit basis, excluding production cost;
- safeguards must ensure use only by visually impaired people and prevent commercialisation.

Official source:
- https://bdlaws.minlaw.gov.bd/act-print-1452/section-print-52696.html

Section 70(1) is not a self-contained, unrestricted fair-use clause. Its wording makes the purposes and conditions in the applicable rules material.

### 2.2 Rules status

WIPO Lex lists the Copyright Rules 2006 as implementing both the Copyright Act 2000 and Copyright Act 2023:
- https://www.wipo.int/wipolex/en/legislation/details/11174

The full operative text and exact application of those Rules to NCTB textbook digitisation, commercial digital education, OCR/RAG and model training were not conclusively verified in this audit. Do not assume that a rule allowing one educational activity automatically authorises persistent digital copies, public retrieval, commercial platform use or AI training.

**Required legal follow-up:** obtain the authoritative Bengali text of the Copyright Rules 2006 and any amendments/current rules, then have Bangladesh counsel map each rule to section 70 and the actual proposed MindLoom use.

### 2.3 Teaching/research exceptions must not be overgeneralised

Section 73 concerns broadcast reproduction rights and performers' rights. Its teaching/research/review language must not be automatically imported as a broad exception to the underlying literary copyright in a textbook.

Section 3(4)(a)'s classroom-lecture/publication exclusion is also not a general reproduction licence.

The 2026 DFDL report describes potentially relevant limited exceptions for personal use, teaching, research, reporting, criticism, review and bona fide educational/research activities, but states they are narrowly framed and do not expressly extend to large-scale commercial AI training.

Source:
- https://www.dfdl.com/wp-content/uploads/dlm_uploads/2026/10/SERIES-II-AI-Related-Disputes-in-Asia.pdf#page=8

No safe general rule should be inferred without reading the operative rules and reviewing the exact use.

## 3. AI training and text-and-data mining

The DFDL 2026 report's Bangladesh analysis states:
- the Act does not specifically address AI training;
- there is no dedicated text-and-data-mining exception;
- it does not expressly permit copyrighted works to be used for training or fine-tuning AI models;
- copying, ingestion and electronic storage for training without authorisation may create infringement risk;
- no Bangladesh court had ruled on AI training at the time of the report.

This is a law-firm comparative analysis, not binding authority. It is nevertheless a strong reason not to assume that a general education or research purpose automatically permits training.

**MindLoom rule:** set NCTB source material to model_training_allowed=false unless a written licence or a counsel-approved statutory basis explicitly says otherwise.

Separate these activities in the rights ledger:
1. model pretraining;
2. supervised fine-tuning;
3. embedding/vector indexing;
4. internal RAG retrieval;
5. per-request prompt context sent to a model provider;
6. user-visible quotation;
7. generated paraphrase/translation;
8. persistent lesson storage;
9. analytics/evaluation corpus.

A licence or exception for one activity does not automatically cover the others.

## 4. NCTB and dataset licence statements

### 4.1 NCTB textbook rights statement

The NCTB metadata repository's DATA_LICENSE.md records that textbooks belong to NCTB, cites the “All rights reserved by the Publisher” line and distinguishes the textbook content from the metadata compilation:
- https://github.com/Imnasir-X/nctb-mcp/blob/main/DATA_LICENSE.md

The official NCTB textbook listing is:
- https://nctb.gov.bd/pages/static-pages/695b99afc4774958d7b70612

“Free distribution” describes access/distribution of the PDF through the government programme. It is not, by itself, an open licence for commercial copying, translation, OCR storage or model training.

### 4.2 External dataset's CC BY 4.0 claim

The nctb-mcp project states that its metadata compilation is CC BY 4.0, but also says its headings and learning-objective sentences are copied from the books and treats them as short factual quotation; it tracks a permission letter to NCTB as a follow-up.

The project's licence cannot grant rights that the project itself does not own. The metadata compilation's CC BY grant should be treated as covering the project's original structure/selection/arrangement and its own metadata only to the extent it has rights to grant. It does not automatically license the underlying NCTB text or images.

The package's own DATA_LICENSE.md makes this distinction; MindLoom should preserve it and not relabel NCTB-derived expressive text as CC BY content.

### 4.3 Dataset accuracy and rights are separate gates

Even a human-verified page pointer does not prove permission to reproduce the content. Conversely, a licence does not prove OCR correctness.

Maintain two independent gates:
- source/correctness evidence;
- rights/permission evidence.

Neither gate can substitute for the other.

## 5. MindLoom use-case risk matrix

This matrix is a conservative engineering classification, not a judicial determination.

| Proposed use | Risk before written permission | Recommended handling |
|---|---|---|
| Store NCTB book title, edition, ISBN/metadata, page locator and file hash | Lower, but database/contract terms still need review | Store minimal bibliographic metadata; cite official source |
| Store chapter/section headings | Medium; wording may be expressive and copied | Keep only if counsel approves; otherwise use independent labels/IDs |
| Store learning-objective sentences verbatim | Medium–high; complete sentences are copied expression | Prefer original objective summaries; get permission for verbatim text |
| Store full OCR of each PDF page | High | Do not ingest/retain in production without permission or a counsel-approved exception |
| Store full page images, diagrams, tables or scans | High | Do not expose/store as product content without licence |
| Index full text into embeddings/vector DB | High/uncertain | Treat as copying/processing; require permission or legal approval |
| Use full text in request-time RAG context | Medium–high/uncertain | Do not assume temporary context is exempt; document processor, retention and provider terms |
| Translate textbook paragraphs | High/uncertain; translation/adaptation rights are expressly relevant | Use original explanations; licence required for textbook translation/adaptation |
| Paraphrase worked examples closely | Medium–high | Derive from underlying math/science independently; do not reproduce narrative/structure closely |
| Recreate diagrams from scans | High | Build original diagrams from underlying scientific facts; do not trace/replicate protected artwork |
| Train/fine-tune on NCTB text/images | High | Disabled absent explicit licence/counsel approval |
| Display short quotation with attribution | Fact-specific | No fixed safe word count; use only when counsel approves the purpose/amount |
| Generate accessible alternative text/audio | Fact-specific | Section 70(2) is narrow; confirm eligibility, non-profit, cost recovery and user restrictions |
| Use classroom teacher-style narration without reproducing text | Lower if genuinely original | Generate independently expressed teaching content; keep source citations and avoid copied wording |

## 6. Recommended rights-aware source ingestion architecture

Every source item should carry a rights manifest independent from its content-quality manifest.

### 6.1 Rights manifest fields

- source_id;
- publisher/rightsholder;
- work_title;
- edition/language;
- source_file_sha256;
- source_url;
- acquisition_date;
- rights_statement_raw;
- licence_id and licence_document_hash;
- permitted_operations[];
- prohibited_operations[];
- model_training_allowed;
- fine_tuning_allowed;
- embedding_allowed;
- internal_storage_allowed;
- prompt_context_allowed;
- translation_allowed;
- adaptation_allowed;
- public_display_allowed;
- quotation_policy;
- accessible_format_scope;
- vendor/subprocessor_allowed;
- retention_limit;
- territory;
- expiry/review_date;
- attribution_text;
- takedown_contact;
- legal_approval_id;
- status (UNKNOWN, RESTRICTED, LICENSED, EXCEPTION_APPROVED, EXPIRED, WITHDRAWN).

Default all permissions to UNKNOWN/DENY until evidence is attached. Do not infer permissions from a PDF URL, free download, government ownership, dataset package licence or educational mission.

### 6.2 Rights-aware ingestion gate

Before parsing or persisting a document:
1. identify the actual source/rightsholder and edition;
2. hash the exact source file;
3. capture the rights statement and licence/exception evidence;
4. classify the intended operation (OCR, extraction, storage, embeddings, RAG, training, public display);
5. verify that the specific operation is permitted;
6. enforce retention, provider and territory restrictions;
7. log the legal approval and evidence version;
8. deny unsupported operations.

The same PDF can be allowed for private manual reference but not for public full-text distribution or model training. Permission is operation-specific.

### 6.3 Rights separation in lesson generation

- Use formulas, laws, mathematical relationships and scientific facts as conceptual inputs.
- Generate a fresh explanation, example and visualisation using MindLoom's own instructional structure.
- Avoid reproducing the source's wording, diagram composition, example narrative or unique arrangement.
- Store a source citation and page locator, not the original page text, unless permitted.
- Keep a provenance note explaining which facts were used and which expressive source material was not copied.
- Run similarity/copying checks as a supplementary safeguard, not as a substitute for permission.

## 7. Permission request scope

A request to NCTB or the verified rights holder should ask separately for:
1. access to and download of official PDF files;
2. automated OCR and extraction;
3. temporary and persistent digital storage;
4. full-text search and indexing;
5. embedding/vector storage;
6. retrieval in a private learning session;
7. use of excerpts in user-visible explanations;
8. translation between Bangla and English;
9. adaptation/paraphrase and original worked examples based on source content;
10. diagram recreation or reuse;
11. audio narration and accessible-format conversion;
12. model provider/subprocessor processing;
13. model training/fine-tuning (if desired);
14. lesson saving and learner history retention;
15. commercial use, free-tier use and paid-tier use;
16. attribution, territory, term, revocation, takedown and audit obligations.

A vague “educational use permission” may not cover all these digital operations. Ask for a written licence specifying scope and permitted technical processing.

## 8. Legal research limitations and unresolved questions

1. The precise applicable provisions of the Copyright Rules 2006 under the 2023 Act require direct review of the authoritative full text.
2. Whether a particular NCTB textbook is a government work, and whether rights have been assigned or contracted differently, requires the edition's rights chain/contract.
3. The exact scope of a “bona fide educational/research” exception for a freemium or commercial digital platform is not resolved by the sources reviewed.
4. The boundary between short factual quotation, headings, learning-objective sentences and protected literary expression is fact-specific.
5. Whether private OCR, internal embeddings, request-time RAG and third-party model processing qualify for any exception is not conclusively determined here.
6. There is no located Bangladesh judicial decision in the reviewed sources that resolves AI model training on copyrighted textbook content.
7. International fair use/TDM doctrines from the US, UK or EU must not be imported into Bangladesh as if they were local statutory exceptions.

A Bangladesh-qualified IP lawyer should review the intended operations, the actual NCTB PDF rights notice, and any licence before production ingestion.

## 9. Immediate decisions for MindLoom

| Decision | Recommendation | Status |
|---|---|---|
| Full NCTB OCR ingestion | Block until written permission/legal approval | PROPOSED |
| NCTB page-image storage/display | Block until written permission/legal approval | PROPOSED |
| NCTB model training/fine-tuning | Block unless explicit permission | PROPOSED |
| Full-text embeddings/RAG | Block until operation-specific approval | PROPOSED |
| Verbatim learning objectives | Prefer original summaries; permission/legal review for verbatim | PROPOSED |
| Book/edition/page/hash metadata | Allow minimal bibliographic/locator use subject to counsel review | PROPOSED |
| Original scientific explanations | Preferred approach; no close paraphrase/copying | PROPOSED |
| Accessibility formats | Obtain specialist legal review; section 70(2) is narrow | PROPOSED |
| Written NCTB permission | Request operation-specific licence | OPEN |

These are proposed product guardrails, not implemented code controls or legal approvals.

## 10. Batch 92 exit gate

This batch:
- distinguishes free distribution from reuse licensing;
- reviews the current Copyright Act 2023 rather than relying on repealed Act 2000 wording;
- identifies reproduction, electronic storage, translation, adaptation and retrievable digital publication rights;
- distinguishes classroom lecture treatment from a general copying permission;
- identifies government-work ownership and term provisions without assuming public-domain status;
- records the section 70 rule-delegation issue and narrow accessible-format conditions;
- incorporates 2026 legal commentary on AI training and the absence of a dedicated TDM exception;
- audits the external NCTB dataset's rights notice and CC BY scope;
- defines a rights-aware source-ingestion gate and permission request checklist.

It does not:
- provide a legal opinion;
- determine the final owner of every NCTB textbook right;
- verify the full Copyright Rules 2006 text;
- obtain a licence or permission;
- change MindLoom code or content;
- enable NCTB OCR/RAG/model training.

**Final status:** IN_RESEARCH / DRAFT. Until counsel or a written licence resolves the open questions, MindLoom should not persist or expose full NCTB textbook content or use it for model training. No code, tests, dependencies, database, merge or deployment changed.

## 11. References

### Primary law and official material
1. Bangladesh Copyright Act 2023, official Laws of Bangladesh: https://bdlaws.minlaw.gov.bd/act-details-1452.html?lang=en
2. Copyright Act 2023, section 70: https://bdlaws.minlaw.gov.bd/act-print-1452/section-print-52696.html
3. Copyright Act 2023, section 69–74: https://bdlaws.minlaw.gov.bd/act-1452/act-chapter-print-2424.html
4. Copyright Act 2023, section 45–49 licensing: https://bdlaws.minlaw.gov.bd/act-1452/chapter-details-2419.html
5. WIPO Lex, Copyright Act 2023: https://www.wipo.int/wipolex/en/legislation/details/23028
6. WIPO Lex, Copyright Rules 2006 (listed as implementing both the 2000 and 2023 Acts): https://www.wipo.int/wipolex/en/legislation/details/11174
7. NCTB official 2026 textbook listing: https://nctb.gov.bd/pages/static-pages/695b99afc4774958d7b70612

### Legal analysis
8. DFDL, AI-Related Disputes in Asia, Series II, 2026, Bangladesh analysis of AI training and copyright: https://www.dfdl.com/wp-content/uploads/dlm_uploads/2026/10/SERIES-II-AI-Related-Disputes-in-Asia.pdf#page=8
9. Ramadhan & Abid, “Gray Zone Copyright: Generative AI Images Modified by Human Creativity”, Kertha Patrika, Vol. 48 No. 2 (August 2026): https://doi.org/10.24843/KP.2026.v48.i02.p03
10. Islam & Zaman, “Protection of Copyright and Accessing Education Materials at Low Prices: Finding a Sustainable Solution for Bangladesh”, Dhaka University Law Journal 32(2) (2021), DOI: https://doi.org/10.2139/ssrn.3976252 — pre-2023 Act; background only, not authority on the current Act.

### NCTB dataset rights statements
11. nctb-mcp DATA_LICENSE.md: https://github.com/Imnasir-X/nctb-mcp/blob/main/DATA_LICENSE.md
12. nctb-mcp README: https://github.com/Imnasir-X/nctb-mcp

## Supplemental update — 2026-12-25: section 70 and 2006 Rules crosswalk

A follow-up review inspected the full searchable text of the 28-page Copyright Rules 2006 Gazette PDF. The Rules were made under section 103 of the Copyright Act 2000; rule 2(a) defines “the Act” as the 2000 Act. Their main chapters concern registration, translation licensing, record preparation, copyright societies, relinquishment, import, Board and procedure. Text search did not locate an express education/research/TDM exception or a section 70 reference.

This creates a specific unresolved cross-reference issue: section 70(1) of the 2023 Act delegates permitted purposes/conditions to rules, while the publicly available Rules remain old-Act text. WIPO Lex and the Copyright Office continue to list/use the 2006 Rules, and the 2026 Chambers guide says no new rules have been enacted. That does not explain how the old-Act provisions map to section 70(1).

See [96 — Section 70 & Copyright Rules 2006 Implementing-Rule Crosswalk](96-section70-copyright-rules-2006-implementing-rule-crosswalk.md). Until Bangladesh IP counsel or the Copyright Office identifies the exact operative rule, section 70(1) must not be treated as a blanket educational permission.

## Supplemental update — 2026-12-25: NCTB chain-of-title finding

A separate statutory comparison has now been corrected: section 16(2) of the NCTB Act 2018 expressly states that copyright (গ্রন্থস্বত্ব) in all textbooks and other books published by the Board vests in the Board. The earlier reading as **covers** (প্রচ্ছদ) was wrong. Section 22(2)(b) separately transfers the former Board's existing rights/intellectual property to the new Board. For a specific 2026 edition, verify that it was published by the Board (not merely approved), identify any separately owned third-party components, and confirm the authorised licensing signatory. The Copyright Act 2023 and contributor contracts still require counsel review for the interaction and term.

See [97 — NCTB Textbook Copyright Chain-of-Title: 1983 Ordinance, 2018 Act & 2023 Copyright Act](97-nctb-textbook-copyright-chain-of-title-1983-2018-2023-audit.md). For the 2026 Physics textbook, require a documented chain of title and an operation-specific licence from the actual owner; do not assume the old 1983 vesting clause settles post-2018 ownership.

## Correction — NCTB Act 2018 section 16(2) (Batch 140)

The official Gazette page image and BDLaws consolidated text confirm the word is `গ্রন্থস্বত্ব` (copyright), not `প্রচ্ছদ` (cover). Section 16(2) expressly vests copyright in all textbooks and other books published by the Board. The prior paragraph in this document asserting a cover-only clause is withdrawn.

Section 16(1)'s “published or approved” wording must not be conflated with section 16(2)'s narrower “published by the Board” copyright-vesting condition. The exact 2026 edition's imprint/publication record and any third-party components remain to be verified.

The operation-specific MindLoom rights gate remains unchanged: no full-text OCR, storage, embeddings/RAG, translation, public display, vendor processing or model training without a signed licence or counsel-approved legal basis.
