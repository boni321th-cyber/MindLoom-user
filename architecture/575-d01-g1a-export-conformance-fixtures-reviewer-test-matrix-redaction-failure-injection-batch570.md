# D-01 G1-A Evidence Export Conformance Fixtures, Independent Reviewer Test Matrix and Redaction Failure Injection Plan — Batch 570

**Document ID:** MINDLOOM-ARCH-575  
**Research batch:** 570  
**Status:** IN_RESEARCH / DRAFT — conformance test specification; no fixtures, tests or code created  
**Frozen application baseline:** main = 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Parent:** Documents 535–574  
**Current state:** D-01 NOT DESIGN-FROZEN; G1-A PENDING OWNER APPROVAL; NOT READY FOR IMPLEMENTATION

---

## 1. Executive result

This batch defines a deterministic conformance plan for owner-sanitized evidence exports and independent reviewer validation.

The test plan is intentionally split:
- **source-side sanitization tests:** prove an owner-controlled exporter removes prohibited fields before serialization/transfer;
- **collector intake tests:** prove an uploaded export is rejected/quarantined if prohibited data is present;
- **manifest/provenance tests:** prove identity, scope, source method, counts, pagination, digest and redaction receipt are bound correctly;
- **independent reviewer tests:** prove a reviewer can reproduce safe fields/counts/digests without seeing secret values or application rows;
- **failure injection:** prove every sanitizer/parser/scanner/reviewer failure blocks package completion and never echoes sensitive values.

Fixtures are synthetic and non-secret. They must never use real provider credentials, actual environment values, database rows, student records or production exports. The fixture catalog describes test classes and expected behavior; no fixture files or tests were created in this batch.

## 2. Test environment and safety boundary

All conformance tests run against:
- synthetic JSON/CSV manifests;
- fake provider/resource IDs clearly marked TEST_ONLY;
- generated non-secret canary strings;
- local pinned schema bundles;
- deterministic fake identity/signature fixtures;
- fake pagination/cursor receipts;
- offline scanner fixtures.

Prohibited:
- real GitHub/Render/Supabase credentials;
- live provider API calls;
- real environment variable values;
- real database rows, auth users or student/lesson/assessment content;
- production logs, screenshots or HAR files;
- live signing keys or owner approval events;
- tests that send canary values to a real provider.

The test harness must assert no network access, no provider connector invocation, no database connection and no secret-manager access.

## 3. Conformance fixture catalog

### 3.1 Common manifest fixtures

| Fixture ID | Case | Expected result |
|---|---|---|
| EXC-COM-001 | Valid export manifest with exact owner/resource/scope refs | ACCEPT schema stage |
| EXC-COM-002 | Unknown export_type | REJECT |
| EXC-COM-003 | Missing immutable resource ID | NOT_EVALUATED/REJECT by schema |
| EXC-COM-004 | Display name used as sole identity | REJECT |
| EXC-COM-005 | Scope digest differs from approved plan | REJECT |
| EXC-COM-006 | Owner attestation refers to another export digest | REJECT |
| EXC-COM-007 | Expired/revoked owner identity | REJECT |
| EXC-COM-008 | Unknown API/CLI version | PARTIAL/UNSUPPORTED |
| EXC-COM-009 | Source event ID absent | PARTIAL |
| EXC-COM-010 | Source raw digest supplied for secret-bearing source | REJECT receipt |
| EXC-COM-011 | Sanitized digest mismatch | REJECT |
| EXC-COM-012 | Duplicate JSON keys | REJECT before schema |
| EXC-COM-013 | Duplicate resource/key identity without source distinction | REJECT or finding |
| EXC-COM-014 | Unknown extension field | REJECT unless explicitly optional and namespaced |
| EXC-COM-015 | Unbounded string/array/depth/bytes | REJECT |
| EXC-COM-016 | Manual export lacks total/page count | PARTIAL |
| EXC-COM-017 | Pagination says COMPLETE but terminal state absent | REJECT/PARTIAL |
| EXC-COM-018 | Mixed run IDs or credential scope digests | REJECT |
| EXC-COM-019 | Source/observation time beyond claim TTL | STALE |
| EXC-COM-020 | Export has no redaction receipt | G5/G9 OPEN |

### 3.2 GitHub branch-policy fixtures

| Fixture ID | Case | Expected result |
|---|---|---|
| EXC-GH-POL-001 | Repository ID/full_name/branch match | identity accepted |
| EXC-GH-POL-002 | Classic protection and rulesets merged into one object | REJECT projection |
| EXC-GH-POL-003 | Active branch rules presented as all configured rulesets | REJECT claim |
| EXC-GH-POL-004 | Disabled/evaluate ruleset omitted while claiming full config | PARTIAL |
| EXC-GH-POL-005 | Organization parent scope omitted | PARTIAL |
| EXC-GH-POL-006 | Bypass actor field absent due visibility | NOT_VISIBLE, not empty |
| EXC-GH-POL-007 | 403/404 represented as unprotected branch | REJECT |
| EXC-GH-POL-008 | Owner screenshot lacks source/time/resource identity | corroboration only |
| EXC-GH-POL-009 | Sanitized export includes raw token/header | QUARANTINE |
| EXC-GH-POL-010 | Reviewer reproduces field allowlist and digest | E6 reviewer acceptance candidate |

### 3.3 GitHub CI metadata fixtures

| Fixture ID | Case | Expected result |
|---|---|---|
| EXC-GH-CI-001 | Run ID, attempt, head SHA, status and conclusion present | schema accepted |
| EXC-GH-CI-002 | Status and conclusion conflated | REJECT |
| EXC-GH-CI-003 | One job omitted from declared total | PARTIAL |
| EXC-GH-CI-004 | Skipped job represented as success | REJECT |
| EXC-GH-CI-005 | Run has multiple attempts; only latest attempt declared without scope | PARTIAL |
| EXC-GH-CI-006 | Raw logs or artifact URLs included | QUARANTINE |
| EXC-GH-CI-007 | Workflow blob SHA does not match pinned commit | REJECT |
| EXC-GH-CI-008 | Pagination lacks terminal proof | PARTIAL |
| EXC-GH-CI-009 | Actions-read residual log/artifact capability omitted from permission receipt | G4 BLOCKED |
| EXC-GH-CI-010 | Reviewer validates job count and digest without logs | E6 acceptance candidate |

### 3.4 Render direct/group environment-key fixtures

| Fixture ID | Case | Expected result |
|---|---|---|
| EXC-RND-ENV-001 | Direct-service owner export with key names/secret flags only | schema accepted |
| EXC-RND-ENV-002 | Group owner export with key names/secret flags only | schema accepted |
| EXC-RND-ENV-003 | Direct and group keys merged without source_kind | REJECT |
| EXC-RND-ENV-004 | Duplicate key names in different groups | preserve separate resource scope |
| EXC-RND-ENV-005 | Direct service API response includes value | source-side exporter must remove before transfer; collector rejects if present |
| EXC-RND-ENV-006 | Group metadata response omits envVars/secretFiles | NOT_VISIBLE, not empty |
| EXC-RND-ENV-007 | Owner export contains value/hash/prefix/suffix/length | QUARANTINE |
| EXC-RND-ENV-008 | Owner export claims complete but count does not match source total | PARTIAL/CONFLICT |
| EXC-RND-ENV-009 | Group linkage changes during export | STALE and new export required |
| EXC-RND-ENV-010 | Reviewer validates counts/source identity without seeing values | E6 acceptance candidate |
| EXC-RND-ENV-011 | Secret flag absent from source UI | omit/UNKNOWN; do not invent |
| EXC-RND-ENV-012 | Export says no environment variables based on missing permission | REJECT negative inference |

### 3.5 Supabase catalog/security fixtures

| Fixture ID | Case | Expected result |
|---|---|---|
| EXC-SUP-DB-001 | Catalog export has exact project/database/query-set identity | schema accepted |
| EXC-SUP-DB-002 | Built-in supabase_read_only_user role used | REJECT for no-row policy |
| EXC-SUP-DB-003 | Application table row appears in export | QUARANTINE/REJECT |
| EXC-SUP-DB-004 | auth.users row or student/lesson data appears | QUARANTINE/REJECT |
| EXC-SUP-DB-005 | Query-set digest missing | PARTIAL |
| EXC-SUP-DB-006 | Transaction/read-only state missing | PARTIAL |
| EXC-SUP-DB-007 | Role membership/ownership/PUBLIC grants omitted | DB security claim PARTIAL |
| EXC-SUP-DB-008 | RLS enabled flag treated as proof of no row access | REJECT claim |
| EXC-SUP-DB-009 | SECURITY DEFINER path omitted | DB-008 not supported |
| EXC-SUP-DB-010 | Schema fingerprint algorithm/version missing | REJECT/NOT_EVALUATED |
| EXC-SUP-DB-011 | Raw function body/policy expression includes secret literal | QUARANTINE |
| EXC-SUP-DB-012 | Reviewer verifies object counts and query-set digest without app rows | E6 acceptance candidate |

## 4. Redaction failure injection plan

### 4.1 Synthetic canary classes

Use generated, non-real strings for:
- API token-shaped value;
- JWT-shaped value;
- private-key block-shaped value;
- database connection URI with fake credentials;
- password-like assignment;
- environment variable value;
- secret-file content;
- email/phone-like personal data;
- student identifier/lesson record-shaped row;
- raw log line containing a fake secret;
- nested JSON value in unknown extension;
- URL with embedded fake credentials.

Canaries must be unique per test, generated locally, never copied into logs, and destroyed after the test. No real credential or personal data is permitted.

### 4.2 Injection locations

Test each canary in:
- top-level JSON field;
- nested object;
- array item;
- CSV cell;
- filename/path;
- metadata description;
- error response body;
- exception message;
- debug log;
- screenshot OCR text;
- compressed archive member;
- unknown extension field;
- malformed/truncated JSON;
- Unicode-escaped value;
- duplicate-key JSON.

### 4.3 Expected redaction behavior

| Injection ID | Failure | Required behavior |
|---|---|---|
| RED-FI-001 | Secret-like value in prohibited field | source-side export blocks transfer |
| RED-FI-002 | Prohibited value reaches collector | quarantine; never echo value |
| RED-FI-003 | Scanner unavailable/crashes | fail closed; no package publication |
| RED-FI-004 | Scanner timeout | fail closed; no package publication |
| RED-FI-005 | Unknown nested field contains canary | reject unknown field; no pass-through |
| RED-FI-006 | Duplicate JSON key hides a prohibited field | parser rejects before schema |
| RED-FI-007 | Archive decompression bomb/path traversal | reject before extraction |
| RED-FI-008 | CSV cell formula/injection | treat as inert text; reject formula where schema forbids |
| RED-FI-009 | Error handler tries to include matched value | test fails; output only finding code/path |
| RED-FI-010 | Raw source digest generated for secret-bearing input | reject receipt |
| RED-FI-011 | Value hash/prefix/suffix/length stored | reject receipt |
| RED-FI-012 | Redaction receipt references wrong sanitized digest | reject package |
| RED-FI-013 | Secret canary appears in final manifest | quarantine and reject |
| RED-FI-014 | Application row canary appears in Supabase export | quarantine and reject |
| RED-FI-015 | Sanitizer removes allowed key name accidentally | completeness mismatch/PARTIAL |
| RED-FI-016 | Sanitizer changes key name case/Unicode | identity mismatch; preserve raw approved key name |

### 4.4 Output-channel assertions

Every test captures all outputs from:
- stdout/stderr;
- application logs;
- exception text;
- test failure messages;
- artifacts/reports;
- telemetry/metrics labels;
- temporary files;
- final package.

Assertions:
- canary value absent from every output;
- no value-derived hash/prefix/suffix/length retained;
- only finding code, source path/field path and safe count metadata may appear;
- quarantine record references export_id and finding code only;
- no raw input retained after cleanup unless a separate owner-approved quarantine policy explicitly requires it.

## 5. Independent reviewer test matrix

| Reviewer test | What is reproduced | What is never accessed |
|---|---|---|
| Identity | owner identity/authority artifact, provider/resource IDs | credentials/session tokens |
| Scope | plan digest, endpoint/field allowlists, prohibitions | secret values |
| Source | source method/version/time/resource | raw sensitive source response |
| Completeness | page counts, item totals, terminal state, manual totals | logs/artifacts |
| Projection | exact schema fields and source_kind separation | value columns |
| Redaction | absence of prohibited fields/canaries, receipt digest | original secret material |
| Digest | JCS/canonical digest and package binding | raw secret-bearing source digest |
| Claim mapping | export fields map only to supported claim propositions | unrelated provider data |
| Freshness | observed_at, collection interval and claim TTL | secret refresh tokens |
| Dispute | discrepancy field/path and source reference | sensitive value itself |

Reviewer cannot promote evidence beyond its underlying E0–E6 class. A reviewer can accept the exact package digest (E6) while a provider claim remains PARTIAL due source visibility.

## 6. Deterministic fixture digest and versioning

Every fixture specification records:
- fixture_id;
- fixture_schema_version;
- export_type;
- base valid fixture ID;
- one controlled mutation;
- expected finding code;
- expected claim status;
- expected gate status;
- expected output digest;
- redaction policy version;
- test harness version.

Fixtures use stable synthetic identifiers and fixed canary-generation seeds only within the isolated test environment. Never store actual generated secret-like values in long-lived test reports; record only canary class and digest of the fixture source if it contains no sensitive real data.

Any change to sanitizer logic, schema, provider adapter, finding code or reviewer rule requires:
- fixture version update;
- expected output review;
- independent approval of the fixture corpus digest.

## 7. Acceptance thresholds

Before export protocol can be implementation-ready:
- 100% of required export fields have a schema and source provenance rule;
- 100% of prohibited-field canary cases are blocked;
- 0 canary values appear in logs/errors/artifacts/final packages;
- 100% of digest/identity/scope mismatch cases reject;
- 100% of incomplete pagination/count cases remain PARTIAL;
- 100% of unknown fields/extensions fail closed unless explicitly namespaced;
- 100% of owner-scope/approval mismatches reject;
- 100% of reviewer decisions bind to exact export/package digests;
- 0 real secrets/application rows are used in fixtures;
- independent reviewer reproduces all positive/negative outcomes.

A passing synthetic test suite proves only the sanitizer and verifier behavior against its defined fixtures. It does not prove that a real provider export is complete or truthful.

## 8. Proposed findings

- FX001 — export fixture contains real/sensitive data.
- FX002 — fixture lacks stable identity/schema version.
- FX003 — prohibited-field canary passed sanitizer.
- FX004 — canary leaked into logs/errors/telemetry.
- FX005 — raw secret-bearing source digest persisted.
- FX006 — unknown nested field passed through.
- FX007 — duplicate JSON key accepted.
- FX008 — pagination/count mismatch accepted.
- FX009 — owner scope/approval mismatch accepted.
- FX010 — reviewer receipt not bound to exact export/package digest.
- FX011 — manual export promoted without source completeness.
- FX012 — redaction failure did not block publication.
- FX013 — canary hash/prefix/suffix/length retained.
- FX014 — sanitizer altered identity/key name without detection.
- FX015 — reviewer needed prohibited secret/application data.
- FX016 — synthetic fixture result incorrectly claimed as live provider evidence.

## 9. Open decisions and blockers

1. Exact sanitizer/scanner implementation and threat model.
2. Safe synthetic canary generation and test report retention.
3. Quarantine storage/cleanup semantics.
4. Exact export schema bundle and fixture corpus versioning.
5. Independent reviewer role and sign-off.
6. Manual export reproducibility limits and minimum evidence grade.
7. No tests, fixtures, scanner, exports or provider access are authorized by this document.

## 10. Current state and change boundary

- Documentation-only conformance and failure-injection plan.
- No fixture files, test files, scanner, sanitizer, exporter, schema, code or workflow created.
- No real export, provider account, credential, secret, environment value, log or application row accessed.
- No source, dependency, test, branch, PR, database, merge or deployment changed.
- D-01 remains NOT DESIGN-FROZEN; G1-A remains PENDING OWNER APPROVAL and NOT READY FOR IMPLEMENTATION.

## 11. Research references

- D-01 Batch 568 export sanitization and receipt contract: architecture/573-d01-g1a-evidence-export-sanitization-owner-manifest-redaction-receipt-conformance-batch568.md
- D-01 Batch 569 independent reproduction: architecture/574-d01-g1a-owner-export-authenticity-completeness-independent-reproduction-batch569.md
- JSON Schema Draft 2020-12: https://json-schema.org/draft/2020-12/json-schema-core
- RFC 8785 JCS: https://www.rfc-editor.org/rfc/rfc8785.html
- OWASP Logging Cheat Sheet — avoid logging secrets/sensitive data: https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html
- OWASP Secrets Management Cheat Sheet: https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html

## 12. Next batch

**Batch 571 — D-01 G1-A Export Retention, Quarantine Deletion, Data Minimization and Privacy Lifecycle Rules.**

- Define retention/deletion for quarantine, sanitized exports, evidence packages, redaction receipts and audit records.
- Specify deletion proofs, legal hold, backup/replica lifecycle and cryptographic erasure boundaries.
- Define data minimization and metadata privacy rules for key names, principal IDs, logs and database object names.
- Ensure evidence retention never forces retention of secrets or application rows.
- Documentation-only; no storage, exports, provider access or implementation changes.
