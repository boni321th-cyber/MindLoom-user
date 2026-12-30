# D-01 G1-A Evidence Export Validation Threat Model, Secret-Scanning Rules and Data-Minimization Assurance — Batch 548

**Document ID:** MINDLOOM-ARCH-553  
**Research batch:** 548  
**Status:** IN_RESEARCH / DRAFT — export security and redaction assurance; no exports scanned or received  
**Frozen application baseline:** `main` = `9fc8cbb210a758fcd88481487e007f64ad81f6ac`  
**Parent:** Documents 535–552  
**Current state:** G1-A PENDING OWNER APPROVAL; NOT READY FOR IMPLEMENTATION

---

## 1. Executive result

Owner-supplied exports reduce the need for privileged provider credentials, but they introduce a new risk: the export itself may contain secrets, student data, hidden metadata or maliciously crafted content.

This batch defines a fail-closed validation pipeline:
1. receive only a predeclared export type and size;
2. quarantine the original outside the conversation-visible evidence package;
3. inspect file type, metadata, structure and content in an isolated scanner;
4. validate against an allowlisted schema;
5. detect secrets, personal data, student/application rows and hidden content;
6. reject or regenerate unsafe exports;
7. canonicalize and hash only the sanitized, accepted artifact;
8. retain a redaction receipt that states exactly what was inspected and what cannot be proven.

A clean scan does not prove that an owner export is truthful or complete. It proves only that the scanned artifact passed the defined checks within their detection limits.

## 2. Threat model

### 2.1 Protected assets
- GitHub tokens, app private keys and credentials;
- Render API keys, environment variable values and secret-file content;
- Supabase service-role/secret keys, JWT signing keys and DB passwords;
- student/learner records, lesson content, assessments and activity data;
- provider account/resource identifiers where disclosure is restricted;
- integrity of evidence, provenance, migration history and approval records.

### 2.2 Threat actors and failure sources
- accidental owner export of full secret values;
- compromised provider account or export workstation;
- malicious/modified export file;
- malicious insider or unauthorized resource owner;
- scanner/parser vulnerability;
- incomplete redaction or false-negative secret detection;
- hidden data in comments, metadata, attachments or screenshots;
- stale export from a different workspace/project;
- schema-valid but fabricated/incomplete export;
- accidental reintroduction of secrets through logs or error messages.

### 2.3 Trust boundaries
- owner workstation → exported file;
- exported file → quarantine/scanner;
- scanner → sanitized evidence package;
- sanitized package → verifier/reviewer;
- verifier → signed acceptance receipt.

The original export is untrusted input. It must not be rendered, executed, imported as code or opened in a privileged application before validation.

## 3. Export intake contract

Before accepting an export:
- expected export type and schema version are known;
- maximum file size and allowed MIME/file extension are defined;
- resource identity is known;
- export method and timestamp are declared;
- owner authority basis is recorded;
- expected fields are allowlisted;
- prohibited data classes are listed;
- redaction policy version is fixed.

Reject:
- unknown file types;
- archives unless explicitly required and safely bounded;
- macro-enabled office files;
- executable/script files;
- files with path traversal, symlinks or nested archive expansion risk;
- unbounded files or malformed encodings;
- screenshots containing visible secret values;
- database dumps containing data rows.

## 4. Secret detection rules

### 4.1 Provider-specific classes
Detect and classify, without echoing values:
- GitHub classic/fine-grained token patterns and GitHub App private key material;
- Render API keys and secret-file contents;
- Supabase secret/service-role key formats and JWT signing material;
- database connection strings and password-bearing URIs;
- OAuth access/refresh tokens;
- cloud provider credentials;
- private keys/certificates;
- webhook signing secrets;
- generic high-entropy credentials.

Supabase publishable keys are designed for client exposure and are not equivalent to secret/service-role keys. The scanner must classify key type rather than treating every project key name as a leaked secret. Conversely, a key named `SUPABASE_SERVICE_ROLE_KEY` is a secret-bearing variable name, but the name itself is not the key value.

### 4.2 Detection methods
- exact provider regex/prefix recognizers;
- PEM/private-key block detection;
- JWT structure detection and safe claim inspection without retaining the token;
- database URI/password recognizers;
- generic entropy and token-shape detection;
- key/value field-name heuristics;
- file metadata and embedded attachment scanning;
- OCR for screenshots/PDF pages where visible values may exist;
- manual review of all high-risk export categories.

Regex-only scanning is insufficient. Secret detectors have false positives and false negatives; the result must be combined with strict field allowlists and human review.

### 4.3 Secret handling on detection
- do not print the value or a substring;
- do not include it in a tool result, exception, filename or finding description;
- quarantine the export;
- emit only secret class, file path/field path and detection rule ID;
- require owner regeneration with values removed;
- if exposure may have occurred outside the quarantine boundary, notify the owner to assess rotation/revocation under a separate approval;
- never rotate/revoke automatically.

### 4.4 No secret hashing
Do not hash or store a digest of low-entropy secret values. Such digests can support offline guessing. The accepted evidence record stores only:
- key name;
- present=true/false;
- secret=true/false/unknown;
- value_captured=false.

## 5. Student/application data detection

Prohibited data:
- student/user rows;
- authentication user records;
- names, emails, phone numbers, addresses or account identifiers;
- lesson content, learner prompts, assessment answers, scores or progress;
- chat transcripts, recordings, uploaded documents or activity history;
- payment/billing identifiers.

Detection:
- inspect table/column metadata for expected schema-only exports;
- reject SQL INSERT/COPY/data blocks and CSV/JSON row exports;
- reject table dumps containing tuples/row values;
- inspect PDF/office attachments and screenshot OCR;
- run PII/student-data classifiers on sanitized text;
- require manual review of any ambiguous content.

Schema-only does not guarantee safe content: function bodies, comments, default expressions and view definitions can contain hardcoded secrets or personal literals. These must be scanned.

If a data row is detected, reject the entire export; do not attempt to keep a subset of the same untrusted file unless a separately specified deterministic redaction transform is reviewed and proven.

## 6. Malicious file and parser safety

### 6.1 Structural limits
Candidate limits:
- maximum individual file size: 10 MiB;
- maximum total export package: 25 MiB;
- maximum archive nesting: 1 level (archives otherwise rejected);
- maximum decompressed size: 25 MiB;
- maximum JSON nesting: 64;
- maximum JSON array/object members: 10,000;
- maximum string length: 256 KiB;
- reject duplicate JSON property names;
- reject invalid Unicode and non-finite numbers;
- parse with strict time/CPU/memory limits.

These are conservative design values and must be measured in isolated scanner tests.

### 6.2 Active content
- do not execute macros, scripts, SQL or shell;
- do not load remote images, fonts or linked content;
- do not follow external links during validation;
- do not resolve embedded file paths;
- do not render HTML/Markdown before sanitization;
- do not import provider SDKs based on file content;
- do not trust filename extension or MIME header alone.

### 6.3 Archive/path safety
- reject absolute paths, parent traversal and symlinks;
- reject duplicate normalized paths;
- reject zip bombs and excessive file counts;
- scan every member before extraction;
- extract only into isolated scratch space;
- delete scratch content after validation.

## 7. Screenshot/PDF/image export controls

If the owner provides screenshots or PDFs:
- inspect every page/image;
- OCR all visible text;
- detect secret-like strings and connection URLs;
- manually inspect pages with low OCR confidence;
- inspect embedded attachments and metadata;
- redact before adding to the evidence package;
- never assume a blurred/masked display is fully redacted;
- reject screenshots where a secret value is partially visible or recoverable.

A screenshot can prove a dashboard field was visible at an observation time, but it may not prove pagination completeness, hidden fields or full provider state. It is weaker than a structured provider export for many claims.

## 8. Redaction pipeline and assurance levels

Pipeline:
1. immutable quarantine copy;
2. file type/size validation;
3. parser safety checks;
4. schema validation;
5. secret scan;
6. student/PII scan;
7. allowlist field projection;
8. human review;
9. sanitized artifact generation;
10. re-scan sanitized artifact;
11. JCS canonicalization where applicable;
12. SHA-256 digest;
13. redaction receipt;
14. evidence manifest inclusion.

Redaction assurance:
- V0 — not scanned;
- V1 — structural/schema scan only;
- V2 — automated secret/data detectors passed;
- V3 — automated detectors + manual review;
- V4 — V3 plus independent reviewer and package digest acceptance.

Only V3/V4 may enter the accepted G1-A evidence package. V4 is required for high-risk exports containing DB schema/security metadata or provider configuration.

## 9. What validation can and cannot prove

Can prove:
- exact bytes scanned;
- accepted file structure and schema;
- no known secret pattern was detected by the configured detectors;
- no prohibited field/row pattern was found within scanner coverage;
- the sanitized package contains only allowlisted fields;
- the accepted artifact digest is stable.

Cannot prove:
- owner supplied every relevant resource;
- provider state is truthful/current;
- secret values were never accessed by the owner/exporter;
- no unknown secret format exists;
- OCR/classifier found every PII item;
- a migration was executed from the exact source bytes;
- the export was not fabricated before signing;
- no data was accessed outside the captured audit window.

These limitations must remain attached to the evidence claim.

## 10. Incident response for unsafe exports

If secret or student data is detected:
1. stop processing;
2. quarantine the original;
3. prevent the unsafe file from entering the evidence package;
4. do not repeat any detected value;
5. create a finding with file/field locator and detector rule ID only;
6. notify the authorized owner through the approved channel;
7. request a newly generated sanitized export;
8. assess whether exposure occurred outside quarantine;
9. if rotation/revocation is needed, require separate owner approval and provider-specific action envelope;
10. verify the regenerated export independently.

Never delete or alter provider credentials as an automatic reaction. Rotation/revocation is a separate high-risk operation.

## 11. Failure codes

- EXP001 — unsupported export type.
- EXP002 — export exceeds byte/entry/depth budget.
- EXP003 — malformed/duplicate-key JSON.
- EXP004 — secret pattern detected.
- EXP005 — private key/certificate material detected.
- EXP006 — password-bearing database URI detected.
- EXP007 — student/application row data detected.
- EXP008 — PII detector triggered.
- EXP009 — embedded active content or external reference.
- EXP010 — archive traversal/symlink/zip bomb.
- EXP011 — OCR confidence insufficient for high-risk screenshot.
- EXP012 — schema valid but resource identity mismatch.
- EXP013 — export timestamp/source revision missing.
- EXP014 — redaction policy absent.
- EXP015 — sanitized artifact still contains prohibited data.
- EXP016 — owner authority not established.
- EXP017 — manual review not independent.
- EXP018 — export completeness not proven.
- EXP019 — digest/signature mismatch.
- EXP020 — quarantined content leaked into logs/conversation.

## 12. Acceptance criteria

- [ ] All owner exports are treated as untrusted input.
- [ ] Export type, size, schema and identity are fixed before intake.
- [ ] Secret scanning covers provider tokens, private keys, JWTs, DB URIs and generic credentials.
- [ ] Supabase publishable vs secret/service-role keys are distinguished.
- [ ] No secret value is printed, hashed or retained.
- [ ] Student/application rows and PII are rejected.
- [ ] PDFs/screenshots receive OCR and manual review.
- [ ] Active content, path traversal, archive bombs and parser resource exhaustion are blocked.
- [ ] Sanitization is followed by a second scan and digest.
- [ ] High-risk exports receive V4 review.
- [ ] Export limitations are retained as claim limitations.
- [ ] No export is received/scanned and no credential/provider action occurs in this batch.

## 13. Current state

- Documentation-only export validation threat model and data-minimization controls.
- No owner export requested, received, scanned or stored.
- No secret, credential, student record, Render resource or Supabase project accessed.
- No scanner/verifier implementation, provider access, source, workflow, branch, PR, database, merge or deployment changed.
- G1-A remains PENDING OWNER APPROVAL and NOT READY FOR IMPLEMENTATION.

## 14. Next batch

**Batch 549 — D-01 G1-A Evidence Schema Implementation Readiness Audit and Validator Test Specification.**

- Map the documented common/provider schemas to a concrete validation implementation plan.
- Define strict parser/canonicalizer behavior, size limits, cross-field invariants and negative test cases.
- Specify independent test oracles for redaction, digest, DSSE and provenance validation.
- Identify which contracts are stable enough for implementation and which remain blocked.
- Documentation-only; no schema or validator implementation, tests or exports.
