# D-01 G1-A Owner Export Authenticity, Completeness Attestation and Independent Reproduction Protocol — Batch 569

**Document ID:** MINDLOOM-ARCH-574  
**Research batch:** 569  
**Status:** IN_RESEARCH / DRAFT — export verification protocol; no exports received or independently reviewed  
**Frozen application baseline:** main = 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Parent:** Documents 535–573  
**Current state:** D-01 NOT DESIGN-FROZEN; G1-A PENDING OWNER APPROVAL; NOT READY FOR IMPLEMENTATION

---

## 1. Executive result

Batch 568 defined owner-sanitized export formats. This batch defines how an independent reviewer can validate those exports without receiving secret values, raw logs, credentials or application rows.

The reviewer must reproduce **identity, scope, completeness, field projection, count, digest and redaction guarantees**, not secret values.

The core distinction:
- owner attestation establishes who supplied the export and what process they claim to have used;
- source receipts establish the provider/resource/time/endpoint or UI view;
- sanitized projection establishes exactly which fields were transferred;
- independent reproduction establishes that the export is internally consistent and adequately supported;
- E6 reviewer acceptance is a separate signed decision bound to the exact package digest.

An export with valid JSON and a valid owner signature is not automatically complete or true. Missing source counts, hidden fields, incomplete pagination, unknown permissions or unverifiable manual transcription must lower the evidence/claim status.

No export was received or reviewed in this batch.

## 2. Evidence origin and grade

Use existing E0–E6 classes from Batch 533. Do not invent a new global evidence class for owner exports. Add an evidence-origin/method subtype:

| Origin subtype | Meaning | Maximum claim support |
|---|---|---|
| PROVIDER_API_DIRECT | Sanitized provider API projection collected under an authenticated scoped principal | E2 for returned fields; E3 only with permission manifest |
| OWNER_SANITIZED_API_EXPORT | Owner-side API projection with exact endpoint/query and pagination receipts | E2 for observed fields; E3 for permission attestation |
| OWNER_SANITIZED_UI_EXPORT | Owner-side dashboard projection with exact resource/view/time and sanitized export | E2 only if source identity and completeness are independently checked |
| OWNER_MANUAL_TRANSCRIPTION | Owner transcribes values from UI without machine-verifiable source artifact | PARTIAL/diagnostic only unless independent source reproduction is available |
| OWNER_SCREENSHOT | Sanitized screenshot of exact provider UI state | Corroboration only; not sole proof of pagination/completeness |
| VERIFIER_DERIVED | Derived count/digest/fingerprint from already accepted sanitized inputs | Same or lower class as its inputs; never self-promotes |
| REVIEWER_REPRODUCED | Independent reproduction of safe fields/counts/digests | E6 acceptance of exact package, not owner authority |

Evidence class remains claim-specific. An owner export cannot be E4 runtime configuration merely because it contains configuration-like fields; it must establish the exact active runtime revision/time and source method.

## 3. Independent reviewer responsibilities

The reviewer must independently verify:
1. owner identity attestation and authority domain;
2. exact provider/resource immutable IDs;
3. evidence scope approval and plan digest;
4. export type and schema version;
5. source surface/endpoint/UI/CLI version;
6. observation time and collection interval;
7. exact field allowlist and excluded-field list;
8. pagination/page/item counts or manual inventory total;
9. duplicate identity checks;
10. sanitized export digest and canonicalization version;
11. redaction receipt and prohibited-field absence;
12. claim-specific evidence class/freshness;
13. limitations and visibility gaps;
14. package and provenance closure.

The reviewer must not:
- request or receive secret values;
- ask for raw logs or raw database rows;
- request a broad provider token to independently inspect hidden fields;
- copy secret values into a comparison worksheet;
- use a screenshot that displays secret values;
- treat owner attestation as proof of independent source truth.

If a fact cannot be independently reproduced without violating the no-secret/no-row policy, record the limitation and keep the claim PARTIAL/NOT_EVALUATED.

## 4. Reproduction receipt

Required fields:
- reproduction_receipt_id;
- reviewer identity and authority;
- exact export_id and sanitized_export_digest;
- package_id and package_digest;
- source resource IDs;
- evidence scope approval digest;
- schema ID/version and canonicalizer version;
- reproduction method;
- fields/counts/digests independently checked;
- page/cursor/inventory completeness checks;
- prohibited-field scan result;
- findings and unresolved limitations;
- reviewer_started_at/completed_at;
- decision: ACCEPTED, ACCEPTED_WITH_LIMITATIONS, REJECTED or NOT_EVALUATED;
- reviewer signature.

The receipt binds to the exact sanitized export and package digest. Any byte change requires a new receipt.

## 5. Common reproduction checklist

### 5.1 Identity and authority
- provider/resource IDs match OWNER_CONFIRMATION;
- owner identity attestation is valid and not expired/revoked;
- owner authority domain covers the exact provider resource;
- exporter principal is the expected owner/authorized admin;
- export scope matches EVIDENCE_SCOPE_APPROVAL;
- no cross-provider authority inference.

### 5.2 Source authenticity
- endpoint/UI/CLI method is identified;
- provider API version or UI/source version is recorded where available;
- exact query/filter/branch/run/service/project/schema is present;
- observation time and collection interval are plausible;
- source event/request IDs are safe and non-secret;
- owner signature/attestation validates;
- if source artifact contained secrets, raw source digest is absent; only sanitized projection digest is present.

### 5.3 Completeness
- page count/item count/terminal cursor match receipt;
- duplicate resource IDs/key names are handled with source identity;
- all pages belong to one run and one source permission profile;
- manual inventory has displayed total and page count;
- inaccessible fields are marked NOT_VISIBLE/NOT_RETURNED, not empty;
- source limitations are reflected in claim status.

### 5.4 Sanitization
- only schema-allowlisted fields exist;
- no value, value hash, prefix, suffix, length or content field exists in environment-key exports;
- no raw GitHub log/artifact data;
- no Supabase application/auth/student/lesson/assessment rows;
- no password, API key, token, connection string or private key;
- no unapproved nested object/extension;
- no raw source artifact digest when secret-bearing data was present.

### 5.5 Digest and provenance
- sanitized export digest recomputes exactly;
- canonical JSON/JCS version matches;
- manifest links resolve;
- owner attestation references exact export digest;
- redaction receipt references exact sanitized export;
- all claim and gate references resolve;
- no old export is overwritten.

## 6. Provider-specific independent reproduction

### 6.1 GitHub branch policy export

Reviewer verifies:
- repository ID, full_name and exact branch;
- classic protection fields are a distinct subrecord;
- repository rulesets, organization rulesets and active branch rules are separate;
- ruleset source, target and enforcement are preserved;
- disabled/evaluate rulesets are included if completeness is claimed;
- parent inclusion is explicit;
- bypass actor visibility is explicit;
- API/UI source version and observation time are recorded.

If the reviewer lacks Administration read:
- reviewer may validate sanitized owner export provenance and digest;
- reviewer cannot claim independent API reproduction of classic branch protection;
- mark the method as OWNER_SANITIZED_UI_EXPORT and state the limitation.

### 6.2 GitHub CI metadata export

Reviewer verifies:
- run_id, run_attempt, head_sha and workflow blob SHA;
- status and conclusion remain separate;
- all jobs and skipped/cancelled states are present;
- pagination/page totals and terminal state;
- no logs/artifacts/job environment/secret values;
- source permission receipt records Actions read residual LOG_READ/ARTIFACT_READ capability.

If raw log access is prohibited, reviewer does not attempt to fetch logs. A green badge or workflow-run count alone cannot prove all jobs succeeded.

### 6.3 Render direct/group key-name exports

Reviewer verifies:
- service/workspace/group IDs;
- source_kind DIRECT_SERVICE vs LINKED_GROUP;
- key_name uniqueness within each source scope;
- presence and secret boolean only where source exposes them;
- total displayed count equals exported count;
- export timestamp and owner attestation;
- no value/hash/prefix/suffix/length/secret-file content;
- group metadata linkage does not get misrepresented as group key inventory.

Reviewer must not call Render env-var endpoints to reproduce names because they return values. Reviewer must not call group env-var endpoints to obtain values. If a safe UI source cannot be independently inspected without exposing values, reviewer verifies the sanitized owner export and attestation, marks the evidence origin accordingly, and retains any remaining uncertainty.

### 6.4 Supabase catalog/security export

Reviewer verifies:
- project_ref/database identity;
- query-set ID/version/digest;
- role identity and permission profile;
- transaction/read-only/isolation declaration;
- schema/object counts and object identity uniqueness;
- RLS, grants, memberships, PUBLIC, ownership and SECURITY DEFINER metadata coverage;
- application_rows_captured=false;
- no broad supabase_read_only_user role;
- no application rows/auth users/credentials/secrets;
- query output digest is for sanitized metadata projection only.

If reviewer cannot reproduce queries without broad Database Read-only or application-row access, they must not do so. Use an owner-sanitized export and mark the claim PARTIAL if privilege visibility/completeness cannot be established.

## 7. Completeness and confidence grading

This is a review disposition, not a new evidence class.

| Grade | Conditions | Claim effect |
|---|---|---|
| X0 — Unverified | Owner statement only; no source/resource/time proof | NOT_EVALUATED |
| X1 — Source identified | Exact resource/source/time, but incomplete counts/fields | PARTIAL |
| X2 — Sanitized and attested | Owner export schema/allowlist/digest/redaction valid | PARTIAL or SUPPORTED only for fields fully established |
| X3 — Independently reproduced | Reviewer independently confirms source scope, counts, digest and exclusions | eligible for SUPPORTED if claim's class/freshness also passes |
| X4 — Provider-direct corroborated | Independent safe provider read corroborates the same non-sensitive fields | strongest support within available visibility |
| X5 — Disputed/rejected | Source, count, digest, authority or redaction conflict | CONFLICT/REJECTED |

X3/X4 do not promote E2 to E4/E5. Evidence strength is still claim-specific.

## 8. Manual export rules

Manual export is permitted only when provider API cannot safely expose required fields.

Required:
- record source dashboard section/view and resource IDs;
- record date/time and owner identity;
- record displayed totals/page count;
- export only approved columns/fields;
- redact values before saving;
- inspect the saved export, not only the pre-export screen;
- compute digest after sanitization;
- owner attests to completeness and excluded fields;
- reviewer reproduces count and checks schema/digest.

If the UI masks values but still exposes key names, do not unmask/copy values. If the UI cannot hide values in a way that permits safe projection, do not take screenshots; transcribe only approved key names into a sanitized export and mark it manual.

## 9. Dispute and correction protocol

If reviewer finds a mismatch:
1. preserve the original export/package unchanged;
2. emit a finding with exact field/path and source reference, never secret value;
3. classify discrepancy as identity, scope, count, pagination, redaction, digest, time or semantic conflict;
4. set affected claim CONFLICT/PARTIAL/NOT_EVALUATED;
5. request a new owner export only if owner approves;
6. never patch the original export in place;
7. create a new export_id and digest;
8. re-run reproduction and sign a new receipt;
9. retain the original as superseded historical evidence.

If a secret or application row is found:
- stop review immediately;
- quarantine/delete under approved policy;
- do not quote or copy the sensitive value;
- issue redaction incident receipt;
- request a new sanitized export.

## 10. Proposed findings

- REP001 — owner identity/authority not independently validated.
- REP002 — resource identity mismatch.
- REP003 — export scope differs from approved scope.
- REP004 — source method/version missing.
- REP005 — observation interval or freshness unsupported.
- REP006 — page/item count mismatch.
- REP007 — pagination terminal state not proven.
- REP008 — manual inventory total unavailable.
- REP009 — duplicate/missing resource/key identity.
- REP010 — prohibited field or secret material detected.
- REP011 — raw secret-bearing source digest persisted.
- REP012 — owner attestation signature/digest mismatch.
- REP013 — redaction receipt does not bind exact sanitized export.
- REP014 — reviewer method cannot reproduce source without prohibited access.
- REP015 — owner attestation treated as independent acceptance.
- REP016 — screenshot used as sole proof of completeness.
- REP017 — evidence grade promoted beyond claim class.
- REP018 — export corrected in place instead of reissued.
- REP019 — hidden field treated as empty.
- REP020 — source/provider contradiction unresolved.

## 11. Acceptance tests

Future tests only; no tests or fixtures created.

- owner-signed export with correct resource IDs and scope passes identity checks;
- same export with wrong workspace/project/repository ID rejected;
- sanitized digest recomputes; raw secret-bearing digest rejected;
- owner export without page/item totals remains PARTIAL;
- manual screenshot without total count cannot close inventory claim;
- Render direct/group export with key names but no values passes schema;
- Render export with one value/hash/prefix/suffix/length field rejected without echoing it;
- GitHub CI export with logs/artifacts rejected;
- Supabase catalog export containing one application row quarantined;
- reviewer without database broad read can accept limited metadata export only within its proven scope;
- reviewer receipt binds exact export/package digest;
- new export does not overwrite old;
- disputed count creates CONFLICT and blocks gate;
- E2 owner export cannot be promoted to E4/E5 by reviewer signature alone.

## 12. Open decisions and blockers

1. Reviewer identity/independence and exact authority policy.
2. Source authenticity mechanisms for manual UI exports.
3. Exact total/page-count evidence available for each dashboard export.
4. Safe screenshot/transcription policy for Render key names.
5. Supabase metadata export query-set and role visibility.
6. Export quarantine/retention/deletion policy.
7. Evidence origin and X0–X5 disposition integration into the claim registry.
8. No export or independent review is authorized/requested by this document.

## 13. Current state and change boundary

- Documentation-only owner export authenticity and independent reproduction protocol.
- No owner export requested, received, generated or reviewed.
- No provider account, credential, DB role, secret, environment value, log or application row accessed.
- No schema, reviewer tool, code, dependency, test, fixture, workflow, source, branch, PR, database, merge or deployment changed.
- D-01 remains NOT DESIGN-FROZEN; G1-A remains PENDING OWNER APPROVAL and NOT READY FOR IMPLEMENTATION.

## 14. Research references

- D-01 Batch 568 owner-sanitized export protocol: architecture/573-d01-g1a-evidence-export-sanitization-owner-manifest-redaction-receipt-conformance-batch568.md
- D-01 Batch 533 E0–E6 evidence class definitions: architecture/538-d01-g1a-evidence-claim-registry-entailment-contradiction-rules-batch533.md
- Render direct env endpoint: https://api-docs.render.com/reference/get-env-vars-for-service
- Render environment-group list: https://api-docs.render.com/reference/list-env-groups
- GitHub workflow run/job API: https://docs.github.com/en/rest/actions/workflow-runs
- Supabase scoped PAT/permission matrix: https://supabase.com/docs/guides/platform/personal-access-tokens

## 15. Next batch

**Batch 570 — D-01 G1-A Evidence Export Conformance Fixtures, Independent Reviewer Test Matrix and Redaction Failure Injection Plan.**

- Define synthetic non-secret fixtures for each export type and evidence origin.
- Specify independent reviewer positive/negative tests for identity, scope, counts, pagination, digests and redaction.
- Define redaction failure injection without ever including real secrets or application rows.
- Establish deterministic fixture digests and claim/gate outcome expectations.
- Documentation-only; no real exports, provider access, secrets, code or implementation changes.
