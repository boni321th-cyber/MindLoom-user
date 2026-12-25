
# 98 — NCTB Rights-Evidence Acquisition, Registry Verification & Permission Workflow

**Batch:** 95 — operational due-diligence route for NCTB 2026 Physics  
**Status:** IN_RESEARCH / DRAFT — public procedures identified; no request sent and no rights evidence obtained  
**Scope:** obtaining the actual rightsholder, chain-of-title evidence, Copyright Office registry information, and an operation-specific licence for MindLoom's intended use of the 2026 Bangla/English Physics textbook.  
**Change type:** Documentation only. No email/letter sent, no application submitted, no application code/tests/dependencies/database changed, no merge/deployment.

---

## 0. Executive result

The next step is not to guess whether NCTB or Government owns every right. It is to obtain a documented answer from the entities that hold the chain-of-title evidence.

Two official routes are available:

1. **NCTB / Member (Textbook):** request a written rights-owner statement, relevant author/publisher/illustrator contract evidence, and confirmation of who can sign a licence for the 2026 Bangla and English Physics books. A recent government e-procurement notice lists the Member (Textbook) contact at NCTB, Room 301, 69–70 Motijheel Commercial Area, Dhaka, with the email membertextbook@nctb.gov.bd.
2. **Bangladesh Copyright Office:** request registry/assignment information or a certified record where the relevant work/registration number is known. The Copyright Office says registration is not mandatory, but a registration certificate may be used as evidence in an ownership dispute. Its Citizen Charter describes an application-based service for register information, requiring the work title and registration number, BDT 300 fee and a 15-working-day service period.

**Important limitation:** no request has been sent, no NCTB contract has been received, and no Copyright Office register entry has been verified. The contact details and procedures below are a due-diligence route, not proof of ownership.

## 1. Verified official contact routes

### 1.1 NCTB — Member (Textbook)

A recent government e-procurement notice for NCTB textbook procurement identifies:
- Procuring entity: Member (Textbook), National Curriculum and Textbook Board;
- Address: Room 301, 2nd Floor, 69–70 Motijheel Commercial Area, Dhaka-1000;
- Email: membertextbook@nctb.gov.bd;
- Telephone: 2233-80805.

Source:
- https://www.eprocure.gov.bd/resources/common/ViewTender.jsp?h=t&id=1283728

A previous official NCTB notice also listed:
- Email: membertext@nctb.gov.bd;
- Telephone: 2233-60805.

Source:
- https://nctb.gov.bd/sites/default/files/files/nctb.portal.gov.bd/notices/6f911dae_34c4_4f31_91f7_53f181fe7525/2022-02-02-08-42-9b8c74d8c5ebbbb02619a5a8df4b8bc6.pdf#page=1

Use the newer e-procurement contact first, and verify the address/email from NCTB's current contact directory before sending. Do not assume the procurement contact is automatically the legal officer or authorised copyright licensor; ask for referral to the officer authorised to confirm rights and execute a licence.

### 1.2 Bangladesh Copyright Office — Registrar

Official officers page lists the Copyright Registrar:
- Email: registrar@copyrightoffice.gov.bd
- Office telephone: +880 2223314815

Source:
- https://copyrightoffice.portal.gov.bd/pages/officers

The Copyright Office short introduction lists:
- general email: info@copyrightoffice.gov.bd;
- telephone: +880 2223314815;
- help line: 01511-440044.

Source:
- https://copyrightoffice.portal.gov.bd/pages/static-pages/কপিরাইট-অফিসের-সংক্ষিপ্ত-পরিচিতি-e3bd3b-6922dc8b933eb65569e10e7b

### 1.3 Copyright Office — register information service

The Copyright Office Citizen Charter describes a service for information from the copyright register or register book:
- application to the Copyright Registrar;
- work title and copyright registration number;
- original BDT 300 treasury challan;
- information supplied after document review/approval;
- service period: 15 working days.

Source:
- https://copyrightoffice.portal.gov.bd/pages/charter-of-duties/6922de61dbfbab28ce06971c

The same official office explains that copyright registration is not mandatory, but a registration certificate may be used as evidence in ownership disputes:
- https://copyrightoffice.portal.gov.bd/pages/static-pages/কপিরাইট-অফিসের-সংক্ষিপ্ত-পরিচিতি-e3bd3b-6922dc8b933eb65569e10e7b

Consequences:
- no public registration result does not mean no copyright exists;
- a register extract is useful evidence but does not automatically establish every contributor's rights;
- if NCTB supplies a registration number, request the certified register details and relevant assignment/licence record;
- if no registration number is known, ask NCTB first and ask the Copyright Office whether a title/rightsholder-based search or inspection is available under section 58 and applicable rules.

## 2. Work identity packet to send

The request should identify the exact works and files, not simply say “NCTB Physics book”.

| Field | Bangla work | English work |
|---|---|---|
| Publisher shown | National Curriculum and Text-Book Board (NCTB) | National Curriculum and Text-Book Board (NCTB) |
| Title | পদার্থবিজ্ঞান, নবম ও দশম শ্রেণি | Physics, Classes 9–10 |
| Edition | 2026 revised edition | 2026 edition |
| Official file | Secondary (BV)-2026_Class 9-10_Physics_compressed.pdf | Physics 9, com _compressed.pdf |
| SHA-256 | a07b3b39443031be268dce826592b69fbea61adffc52cf6d5bea800abcdd004d | 914ad6f4c87d8f136ce172b2e410e754b9faf7e2e8c15043254917b3b1b1dedb |
| PDF pages | 366 | 366 |
| Official listing | https://nctb.gov.bd/pages/static-pages/695b99afc4774958d7b70612 | same listing |
| Official share | https://drive.egovcloud.gov.bd/index.php/s/KOdI1T0gyhPiFRz | https://drive.egovcloud.gov.bd/index.php/s/IFbKj1wuaOQgoSP |

Hashes and file identity are from the inspected NCTB metadata repository; verify the bytes/hash again if the official file is obtained locally before a licence is attached to it.

Dataset source:
- https://github.com/Imnasir-X/nctb-mcp/blob/main/data/manifest.json

## 3. Evidence request — ownership and authority

Ask NCTB to provide a written answer to each item:

### 3.1 First owner and current owner

1. Confirm that the exact 2026 Bangla Physics textbook edition was published by the Board within section 16(2) of the NCTB Act 2018.
2. Confirm that the Board claims copyright in the textbook under section 16(2), and identify the official publication/imprint record and edition-specific rights statement.
3. Identify any separately owned or licensed third-party components (text, diagrams, photographs, illustrations, maps, translations, tables or other embedded works) and provide the relevant rights/permission records or redacted clauses.
4. Identify the office-holder/legal representative authorised to grant an operation-specific licence on behalf of the Board, with evidence of that authority.
5. Confirm whether the same section 16(2) position applies to the 2026 English edition, and identify any separate translation/adaptation rights or translator agreements.
6. Confirm whether section 22(2)(b) transfer of pre-existing Board intellectual property is relevant to any legacy material used in the edition.
7. As a secondary legal characterization, state whether the Board also treats the edition as a government work under section 2(49) of the Copyright Act 2023 and how any contributor/commission contracts interact with section 16(2).

### 3.2 Contributors and components

For each edition, request:
- author(s);
- editor(s);
- compiler(s);
- reviewer(s);
- translator(s);
- illustrator(s);
- photographer(s);
- diagram/chart/table creators;
- cover designer;
- publisher/printer;
- any third-party source material.

Ask whether each contributor assigned rights, licensed rights or retained rights. Ask whether a separate licence is needed for illustrations, photographs, diagrams, translations or cover artwork.

### 3.3 Chain-of-title documents

Request certified copies or a written certified summary of:
- author/editor engagement contracts;
- manuscript development contracts;
- copyright assignment deeds;
- publisher/printing agreements;
- translation/adaptation agreements;
- image/diagram/photograph permissions;
- Board resolutions authorising the rights position;
- Copyright Office registration certificate/number;
- registered assignment/licence details;
- any existing digital or educational-platform licence.

If documents contain personal or confidential details, ask for redacted certified extracts showing the rights granted, parties, duration, territory and authority.

### 3.4 Licence authority

Ask the Board to identify the named office-holder or legal representative authorised to sign a licence. Request evidence of the signatory's authority and confirmation that the licence covers every rights layer needed by MindLoom.

A permission email from an employee who is not authorised to license the work is not sufficient evidence.

## 4. Operation-specific licence matrix

Do not ask only for “permission to use for educational purposes”. Ask for an explicit yes/no/conditions answer for each operation:

| Operation | Required permission detail |
|---|---|
| Download official PDF | Source, edition, language and permitted storage |
| OCR | Automated extraction, languages, page range, vendor and retention |
| Text extraction | Full text vs selected fields; temporary vs persistent copies |
| Search/index | Full-text index and internal search access |
| Embeddings | Vector creation, retention, deletion and provider |
| Private RAG | User-specific retrieval, prompt context, access controls and retention |
| AI provider processing | Which provider/subprocessor, location, training/retention terms |
| Translation | Bangla↔English translation and audio translation |
| Adaptation | Paraphrase, original lesson derivation, worked-example adaptation |
| Public display | User-visible text, images, diagrams, tables and excerpts |
| Audio | TTS narration, summaries, accessibility audio |
| Accessibility | Large print, screen reader, Braille or alternative format; eligible audience |
| Lesson saving | Persistent storage, learner notes and saved lesson history |
| Analytics/evaluation | Internal correctness evaluation and benchmark fixture storage |
| Model training | Pretraining, fine-tuning, distillation and synthetic-data generation |
| Commercial use | Free tier, paid tier, institutional licensing and advertising-supported use |
| Sublicensing | Vendors, contractors, schools and institutional customers |
| Term/territory | Duration, Bangladesh-only or worldwide, renewal and termination |
| Takedown | Notice, correction, deletion and archival handling |

A licence that permits only classroom display or non-commercial print distribution does not automatically permit the digital operations above.

## 5. Copyright Office evidence route

### 5.1 First request to NCTB

Ask NCTB for:
- registration number for each edition;
- name of registered owner;
- registration date and class of work;
- assignment/transfer/licence record numbers;
- identity of authorised licensor.

### 5.2 Then request certified register information

If registration details exist:
1. submit a written application to the Copyright Registrar;
2. identify the exact work title, language, edition and registration number;
3. pay the official BDT 300 fee using the current prescribed treasury process;
4. request a certified register extract and the details of any registered assignment/licence;
5. retain the receipt, application, response and certified copy in the rights evidence repository.

The Citizen Charter's 15-working-day period is a published service target, not a guarantee that the register contains the relevant record.

### 5.3 If no registration exists

Because registration is not mandatory:
- ask the Copyright Office whether an inspection or title-based search can be performed without a registration number;
- ask NCTB for the underlying contracts and Board resolution;
- do not interpret “no register entry” as public domain or as proof that NCTB does not own the work;
- obtain a direct licence from the proven owner/authorised representative.

## 6. Licence form and legal validation

The Copyright Act 2023:
- section 45 permits a copyright owner or authorised representative to grant a licence by a signed instrument;
- section 16 deals with assignment of rights;
- section 17 requires an assignment to be signed and to identify the work, assigned rights, duration and geographical scope;
- sections 53–58 govern registration, register information and inspection.

Official source:
- https://bdlaws.minlaw.gov.bd/act-details-1452.html?lang=en

Before accepting a licence:
1. verify signatory identity and authority;
2. verify the owner chain for every component;
3. identify each edition, language and file hash;
4. list permitted operations explicitly;
5. list prohibited operations explicitly;
6. specify whether vendors/AI providers may process the material;
7. specify whether model training is allowed;
8. specify territory, term, fees/royalty and attribution;
9. specify retention, backups, deletion, takedown and audit;
10. verify that the licence is consistent with sections 16–17 and any registration requirement counsel identifies;
11. obtain Bangladesh IP counsel's review before production activation.

Do not rely on a general statement such as “all educational uses are allowed” without the legal basis and operation scope.

## 7. Evidence repository record

Store one immutable rights case per book edition:
- rights_case_id;
- work_id;
- book_title;
- language;
- edition;
- official_pdf_sha256;
- publisher;
- asserted_rightsholder;
- confirmed_rightsholder;
- legal_basis;
- NCTB response reference;
- contract/document IDs and hashes;
- copyright registration number;
- register extract hash;
- signatory and authority evidence;
- licence document hash;
- permitted_operations[];
- prohibited_operations[];
- vendor/subprocessor permissions;
- model_training_allowed;
- territory;
- term;
- royalty/fee;
- attribution;
- retention/deletion conditions;
- counsel_review_id;
- effective_date;
- expiry/review_date;
- status (UNKNOWN, REQUESTED, EVIDENCE_RECEIVED, COUNSEL_REVIEW, LICENSED, RESTRICTED, REJECTED, EXPIRED, WITHDRAWN).

Default status is UNKNOWN. A book is not LICENSED because the PDF is on a government server or because the dataset says “free from NCTB”.

## 8. Decision gate

| Evidence state | Allowed MindLoom operation |
|---|---|
| UNKNOWN / REQUESTED | Do not ingest or expose full textbook content |
| NCTB says “we own it” without chain evidence | Continue due diligence; no full-text activation |
| Copyright registration certificate only | Treat as ownership evidence, not a licence for all operations |
| Signed licence but no author/illustrator rights coverage | Restrict to rights demonstrably covered |
| Signed operation-specific licence + authority + chain-of-title | Enable only the listed operations |
| Licence expired/withdrawn or source file changed | Disable affected operations and re-review |

A source-file hash change, edition change, language change, publisher change or licence amendment invalidates the previous rights approval unless the licence explicitly covers it.

## 9. Batch 95 exit gate

This batch:
- identifies current NCTB and Copyright Office contact routes;
- identifies the Copyright Office's register-information procedure;
- distinguishes voluntary registration from copyright existence;
- maps the official 2026 book identity fields and hashes;
- defines the chain-of-title and contributor evidence to request;
- defines an operation-specific licence matrix;
- defines a registry verification route;
- defines a rights evidence record and release gate.

It does not:
- send any email or application;
- obtain a response from NCTB or Copyright Office;
- verify a copyright register entry;
- obtain a signed licence;
- determine final ownership;
- enable any NCTB content ingestion.

**Final status:** IN_RESEARCH / DRAFT. The due-diligence workflow is ready to use, but no permission has been obtained. Full NCTB OCR, RAG, embeddings, translation, public display and model training remain blocked pending actual rights evidence and legal approval. No code, tests, dependencies, database, merge or deployment changed.

## 10. References

1. NCTB Member (Textbook) contact in current government procurement notice: https://www.eprocure.gov.bd/resources/common/ViewTender.jsp?h=t&id=1283728
2. Bangladesh Copyright Office officers: https://copyrightoffice.portal.gov.bd/pages/officers
3. Copyright Office Citizen Charter: https://copyrightoffice.portal.gov.bd/pages/charter-of-duties/6922de61dbfbab28ce06971c
4. Copyright Office registration/ownership information note: https://copyrightoffice.portal.gov.bd/pages/static-pages/কপিরাইট-অফিসের-সংক্ষিপ্ত-পরিচিতি-e3bd3b-6922dc8b933eb65569e10e7b
5. Copyright Act 2023, official: https://bdlaws.minlaw.gov.bd/act-details-1452.html?lang=en
6. NCTB official 2026 textbook listing: https://nctb.gov.bd/pages/static-pages/695b99afc4774958d7b70612
7. NCTB 2026 Physics metadata: https://github.com/Imnasir-X/nctb-mcp
8. MindLoom docs 95–97.


---

## Statutory ownership correction — Batch 140 / 2026-12-25

The earlier chain-of-title memo 97 has been corrected after direct inspection of the official 2018 Gazette page image and BDLaws consolidated text. Section 16(2) of the NCTB Act 2018 states that copyright (`গ্রন্থস্বত্ব`) in all textbooks and other books published by the Board vests in the Board. The previous reading of this word as `প্রচ্ছদ` (cover) was wrong.

For a 2026 edition, the first documentary question should therefore be whether that exact edition was published by the Board within section 16(2), not whether the 2018 Act omitted a copyright clause.

The due-diligence request still needs:
- official edition/imprint/publication evidence;
- Board confirmation of its section 16(2) claim;
- identification of third-party incorporated works and separate contributor rights;
- the authorised licence signatory;
- operation-specific licence terms;
- confirmation of the English translation's rights chain.

This statutory ownership basis does **not** grant MindLoom permission to reproduce, OCR, store, embed, translate, display or train on the book. No licence has been obtained; the rights case remains UNKNOWN/UNLICENSED. No request was sent and no code changed.


## Additional rights-workflow update — 2026 Copyright Rules preliminary draft

The official Copyright Office-hosted `কপিরাইট বিধিমালার প্রাথমিক খসড়া` (Preliminary Draft Copyright Rules 2026) has been located. It is explicitly a draft comparing existing 2006 rules with proposed 2026 rules. It is not evidence that the proposed Rule 44 or other proposed exceptions have been gazetted or come into force.

The proposed Rule 44 includes personal study/research, criticism/review, some limited educational compilation extracts, and teacher/student reproduction or adaptation in teaching/examinations. These are proposed terms only. They must not be treated as a general licence for MindLoom's commercial digital operations.

Add to the NCTB/Copyright Office request:
1. Has the Copyright Rules 2026 been finally made and gazetted? If yes, provide Gazette number, date, effective date and final text.
2. If not, what rules currently govern section 70 of the Copyright Act 2023?
3. Does any current rule expressly permit digital OCR, full-text storage, embeddings/RAG, AI prompt submission, translation/adaptation, vendor processing or model training for a commercial learning platform?
4. If an exception is relied upon, identify the exact rule, purpose, user class, quantity/portion limits, attribution requirements and commercial-use conditions.

Until a final rule and counsel interpretation are verified, the permission workflow continues to require a signed, operation-specific licence from NCTB/the proven rightsholder.
