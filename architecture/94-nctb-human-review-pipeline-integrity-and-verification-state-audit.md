
# 94 — NCTB Curriculum Human-Review Pipeline Integrity & Verification-State Audit

**Batch:** 91 — human review workflow safety and evidence integrity  
**Status:** IN_RESEARCH / DRAFT — static source audit; no pipeline code or tests executed  
**Scope:** nctb-mcp review.py, apply_review.py, JSON Schema, validation scripts and current test coverage; implications for MindLoom curriculum-source verification.  
**Change type:** Documentation only. No application code, tests, dependencies, database, merge or deployment changed.

---

## 0. Executive result

The external NCTB metadata repository clearly distinguishes agent_checked from verified in its documentation and data model. However, the inspected human-review scripts do not yet enforce the full verification contract described by the documentation.

**Critical findings:**

1. The review generator does not create individual CSV review rows for worked examples or exercise items. It lists worked-example pages and exercise counts on a chapter-level row instead. The eight Chapter 2 worked-example records in each language therefore cannot be individually verified through the generated review CSV.
2. apply_review.py does not validate the verdict against the documented allowlist (ok/fix/drop). Any non-empty unexpected verdict falls into the normal verification branch and can set verified=true.
3. A fix verdict with an unsupported field or empty corrected_value still marks the item verified and clears all flags, even though no correction was applied.
4. An unknown ID is silently ignored; the script still rewrites every loaded book file and exits after printing applied 0 rows.
5. Reviewer identity is an arbitrary non-empty string supplied in CSV; no authentication, role check, or signed review record is performed.
6. Review evidence is not bound to the exact PDF SHA, page-image hash, data snapshot hash, claim span or reviewer role.
7. The JSON Schema permits verified=true while verified_by and verified_at are null, and verified_at has no date/time format constraint.
8. Current tests assert that shipped data has verified=false and check structural invariants, but do not test the review/apply workflow or invalid CSV behavior.

**Decision:** do not treat the external dataset's verified flag as sufficient by itself for MindLoom's curriculum gold gate. Require a separate evidence record and independent verification state.

This is a static source finding, not a report that the external repository has been exploited or that its current dataset contains falsely verified rows.

## 1. Source files and inspected version

Repository: https://github.com/Imnasir-X/nctb-mcp  
Inspected commit: 5f2b12eddfa17ae6dc393426497c97edbbaf5d7e

Files:
- Review generator: https://github.com/Imnasir-X/nctb-mcp/blob/main/pipeline/review.py
- Review applier: https://github.com/Imnasir-X/nctb-mcp/blob/main/pipeline/apply_review.py
- Data schema: https://github.com/Imnasir-X/nctb-mcp/blob/main/data/schema/nctb-data.schema.json
- Data tests: https://github.com/Imnasir-X/nctb-mcp/blob/main/test/data.test.ts
- Data validator: https://github.com/Imnasir-X/nctb-mcp/blob/main/scripts/validate-data.mjs
- Data sync: https://github.com/Imnasir-X/nctb-mcp/blob/main/scripts/sync-data.mjs

No script was executed and no CSV was generated or modified in this audit.

## 2. Finding R1 — review generator omits item-level worked-example and exercise rows

### 2.1 What review.py actually emits

The generator:
- emits one CSV row for each chapter;
- emits one row for each topic;
- emits one row for each learning objective;
- emits one chapter-level counts row containing worked-example page numbers and exercise counts.

The code collects worked examples into a local list and writes only their count/page list into a chapter-level row. It does not append a CSV row for each worked-example ID. It similarly records exercise totals rather than individual exercise IDs.

Relevant source:
- https://github.com/Imnasir-X/nctb-mcp/blob/main/pipeline/review.py#L50-L78
- https://github.com/Imnasir-X/nctb-mcp/blob/main/pipeline/review.py#L79-L123

The script's introductory text says the review files contain every item, but the generated CSV does not contain one row per worked example or exercise.

### 2.2 Concrete Chapter 2 consequence

The 2026 Bangla and English datasets each contain eight Chapter 2 worked-example objects. Their IDs are distinct and have individual topic/page pointers. But review.py aggregates those eight records into a chapter counts row.

Therefore the normal generated CSV cannot identify a particular worked example for:
- source page pointer verification;
- printed-page number verification;
- exact numeric-token transcription;
- equation/sign verification;
- Bangla/English example equivalence;
- individual reviewer attribution.

The chapter-level counts row uses the chapter ID, not the worked-example IDs. Applying it verifies the chapter record, not the eight worked-example records.

**Impact:** the current generated workflow cannot complete the item-level human review queue created in doc 93.

### 2.3 Required correction

Generate one review record per item:
- chapter;
- topic/subtopic;
- objective;
- worked example;
- exercise item.

For each worked example/exercise, include the exact item ID, language, edition, PDF page, printed page, source file hash and review scope. A page can host multiple items; each item must receive its own verdict.

Do not use a chapter-level count row as a substitute for item-level verification.

## 3. Finding R2 — verdict allowlist is not enforced

The documented allowed values are:
- ok;
- fix;
- drop.

In apply_review.py the code checks only whether verdict equals drop, then whether it equals fix for a narrow correction path. Every other non-empty verdict enters the normal branch and sets:
- verified=true;
- verified_by=reviewer;
- verified_at=date.today();
- flags=[].

Relevant source:
- https://github.com/Imnasir-X/nctb-mcp/blob/main/pipeline/apply_review.py#L19-L43

Examples of invalid values that would follow the normal verification branch include:
- approve;
- verified;
- skip;
- typo;
- any arbitrary non-empty string.

No assertion in the script rejects these values.

**Required correction:** validate exact enum membership before loading or mutating data. Unknown verdicts must fail closed and must not change any file.

## 4. Finding R3 — fix can verify without applying a correction

The fix path only updates a field when:
- verdict is fix;
- field is title or text;
- corrected_value is non-empty.

If verdict is fix but field is page, counts, concept_key, or any other field, the code skips the update and still marks the item verified=true and clears flags. If corrected_value is empty, the same verification occurs without a correction.

Relevant source:
- https://github.com/Imnasir-X/nctb-mcp/blob/main/pipeline/apply_review.py#L31-L38

This creates a false-positive state transition: “fix requested” can become “verified” even though no fix was applied.

**Required correction:**
- define allowed correction fields per item type;
- require a non-empty corrected value for every fix verdict;
- validate the new value against the item schema and page constraints;
- preserve old value, new value, reason and reviewer in an immutable audit event;
- verify only after the correction is applied and revalidated.

## 5. Finding R4 — unmatched IDs silently succeed

The script scans every record in every loaded book for each CSV row. If no record matches the ID:
- no exception is raised;
- done is not incremented;
- every loaded JSON file is still written back;
- the script prints applied 0 rows and exits normally.

Relevant source:
- https://github.com/Imnasir-X/nctb-mcp/blob/main/pipeline/apply_review.py#L22-L43

A typo, stale ID or wrong dataset snapshot can therefore produce a no-op that looks like a successful command.

**Required correction:**
- every submitted row must match exactly one record;
- zero matches and multiple matches must fail;
- duplicate review rows must be rejected;
- no files should be written unless every row validates;
- print a non-zero exit status on any unmatched record.

## 6. Finding R5 — reviewer field is not identity authentication

The current applier requires only a non-empty reviewer string. It does not verify:
- that the reviewer is a real person;
- that the reviewer is authorized for this source;
- that the reviewer has a Physics qualification for scientific interpretation;
- that the reviewer actually viewed the source PDF page;
- that a second reviewer independently transcribed high-impact numeric content.

A name field is attribution text, not proof of identity.

**Required correction:** use an authenticated review system or a signed review manifest. Record reviewer identity from the authenticated session, role/qualification, organization, timestamp and signature. The review UI should not allow the reviewer to self-assign a trusted role in a CSV.

## 7. Finding R6 — review evidence is not bound to source artifacts

The current CSV header contains:
id, type, field, extracted_value, pdf_page, flags, agent_checked, verdict, corrected_value, reviewer.

It does not include:
- dataset repository commit;
- book JSON SHA-256;
- official PDF SHA-256;
- page-image hash;
- printed page number;
- claim/source-span identifier;
- raw OCR digest;
- corrected transcription digest;
- reviewer role;
- UTC timestamp;
- independent oracle ID;
- review schema version.

This allows a filled review CSV to be applied after source data or page mappings change without proving that the reviewer examined the same source artifact.

**Required correction:** export a review packet bound to a snapshot manifest. The applier must compare current file hashes, source PDF hash, item ID and page pointer against the snapshot before applying any verdict. Any mismatch invalidates the review packet.

## 8. Finding R7 — verified schema permits incomplete provenance

The JSON Schema requires only the boolean verified field. verified_by and verified_at are optional nullable strings. verified_at has no date-time format constraint.

Relevant source:
- https://github.com/Imnasir-X/nctb-mcp/blob/main/data/schema/nctb-data.schema.json#L92-L128

The schema therefore accepts states such as:
- verified=true;
- verified_by=null;
- verified_at=null.

It also does not distinguish transcriber verification from subject-teacher interpretation approval.

**Required correction:** represent review status explicitly and conditionally require provenance fields when a record is approved. At minimum:
- status;
- reviewer identity reference;
- reviewer role;
- reviewed_at_utc as strict RFC 3339 date-time;
- source file hash;
- page-image hash;
- item/claim digest;
- review scope;
- oracle/teacher review references where required.

Prefer an immutable evidence ledger over expanding a single boolean into a large mutable record.

## 9. Finding R8 — current tests do not cover the review workflow

The inspected test/data.test.ts includes:
- assertion that every bundled item is currently verified=false;
- page ranges within PDF/chapter;
- JSON schema validation;
- manifest checksum validation;
- ID uniqueness;
- no textbook body text in examples/exercises.

Relevant source:
- https://github.com/Imnasir-X/nctb-mcp/blob/main/test/data.test.ts#L47-L102
- https://github.com/Imnasir-X/nctb-mcp/blob/main/test/data.test.ts#L181-L193

The inspected test tree contains data.test.ts and server.test.ts. No test file for review.py or apply_review.py was found in the current repository tree.

This does not mean the tests are poor for their intended data invariants; it means the state-changing review pipeline has no visible test coverage in the inspected test directory.

### Required adversarial tests

1. valid ok verdict with matching source hash;
2. invalid verdict must fail;
3. fix with missing corrected_value must fail;
4. fix with unsupported field must fail;
5. fix with a valid correction must preserve old/new values;
6. unknown ID must fail and write no file;
7. duplicate ID row must fail;
8. duplicate IDs across files must fail;
9. stale dataset hash must fail;
10. stale PDF hash must fail;
11. page pointer changed after review must fail;
12. reviewer identity missing must fail;
13. reviewer role not authorized must fail;
14. verified=true with missing reviewer/time must fail schema validation;
15. timestamp must be UTC RFC 3339;
16. drop must create a tombstone and reason rather than erase provenance;
17. individual worked-example rows must be generated;
18. individual exercise rows must be generated;
19. a chapter counts row must never verify child records;
20. partial write failure must not leave some book files updated and others stale;
21. repeated application must be idempotent;
22. every correction must re-run schema, page-range and ID invariants.

These are test designs, not executed tests.

## 10. Data mutation and recovery risks

apply_review.py writes every loaded book file after processing rows, even when a row did not match. The writes are direct rather than staged as a validated all-or-nothing transaction.

Required safe mutation sequence:
1. read and hash all inputs;
2. validate the complete CSV;
3. resolve every ID exactly once;
4. build modified documents in memory;
5. validate every document against schema and semantic invariants;
6. write temporary files;
7. verify written temporary file hashes and parseability;
8. atomically replace target files using a controlled commit operation;
9. write a signed audit event and a snapshot manifest;
10. retain a recoverable prior snapshot.

For multi-file data, use a versioned dataset release or repository commit as the transaction boundary. Do not rely on sequential file writes as an atomic update.

## 11. Proposed review state machine

Do not overload one verified boolean with all review states.

| State | Meaning | Release effect |
|---|---|---|
| OCR_EXTRACTED | Machine-extracted; not reviewed | Discovery only |
| AGENT_PAGE_CHECKED | Extraction agent inspected page image | Not human-verified |
| HUMAN_TRANSCRIPTION_CHECKED | Named reviewer checked printed glyphs, page and raw transcription | Candidate |
| INDEPENDENT_TRANSCRIPTION_MATCHED | Second reviewer independently checked numeric tokens/signs | Candidate |
| SUBJECT_REVIEWED | Qualified subject reviewer approved model interpretation | Candidate |
| CURRICULUM_ATTRIBUTION_REVIEWED | Curriculum reviewer confirmed edition and attribution | Candidate |
| ORACLE_VERIFIED | Independent calculation/reference oracle passed | Candidate |
| GOLD_RELEASED | All required source, interpretation, oracle, rights and owner gates pass | Eligible for use |

Some claims do not need every review role. The release policy should specify the required evidence by claim type. For example, a chapter heading needs a transcription/source check, while a numerical worked example needs source transcription, independent arithmetic, unit/sign review and subject-teacher approval.

## 12. Recommended corrective sequence

1. Repair review.py to emit item-level rows for worked examples and exercises.
2. Add a versioned review packet manifest containing repository commit and all relevant hashes.
3. Harden apply_review.py with strict verdict/field/ID/duplicate validation and fail-closed behavior.
4. Separate correction from verification; fix must never silently verify without applying a valid correction.
5. Add authenticated reviewer identity and role-based approval.
6. Add source-page and page-image evidence binding.
7. Strengthen JSON Schema with conditional provenance requirements and UTC date-time format.
8. Add unit/integration tests for review.py and apply_review.py.
9. Use atomic, validated multi-file publication with a recoverable snapshot.
10. Keep MindLoom's own curriculum claim ledger separate from the external dataset's boolean until this evidence exists.

No corrective code has been implemented in this batch.

## 13. Batch 91 exit gate

This batch:
- audits the external review generator and applier;
- identifies the missing per-example/per-exercise review rows;
- identifies invalid-verdict acceptance;
- identifies false verification on incomplete fix requests;
- identifies silent unmatched-ID behavior;
- identifies unverified reviewer identity;
- identifies missing source snapshot/page-image binding;
- identifies weak schema requirements for verified provenance;
- identifies the lack of visible review-script tests;
- defines a safer evidence and mutation protocol.

It does not:
- run the external scripts;
- execute the external test suite;
- change the external repository;
- change MindLoom code;
- verify any NCTB page;
- promote any curriculum claim to gold.

**Final status:** IN_RESEARCH / DRAFT. External NCTB data remains useful as a locator/metadata source, but its verified boolean must not be treated as a complete independent evidence certificate for MindLoom. No code, tests, dependencies, database, merge or deployment changed.

## 14. References

1. Review generator: https://github.com/Imnasir-X/nctb-mcp/blob/main/pipeline/review.py
2. Review applier: https://github.com/Imnasir-X/nctb-mcp/blob/main/pipeline/apply_review.py
3. Data schema: https://github.com/Imnasir-X/nctb-mcp/blob/main/data/schema/nctb-data.schema.json
4. Data tests: https://github.com/Imnasir-X/nctb-mcp/blob/main/test/data.test.ts
5. Data validator: https://github.com/Imnasir-X/nctb-mcp/blob/main/scripts/validate-data.mjs
6. Repository README: https://github.com/Imnasir-X/nctb-mcp
7. MindLoom docs 91–93.
