# D-01 G1-A Evidence Export Sanitization, Owner-Supplied Manifest and Redaction Receipt Conformance Protocol — Batch 568

**Document ID:** MINDLOOM-ARCH-573  
**Research batch:** 568  
**Status:** IN_RESEARCH / DRAFT — owner-sanitized export protocol; no exports requested or received  
**Frozen application baseline:** main = 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Parent:** Documents 535–572  
**Current state:** D-01 NOT DESIGN-FROZEN; G1-A PENDING OWNER APPROVAL; NOT READY FOR IMPLEMENTATION

---

## 1. Executive result

This batch defines safe owner-supplied exports for evidence fields that cannot be acquired through a least-privilege provider endpoint without exposing prohibited values or requiring elevated permissions.

Export types:
1. GitHub branch-policy metadata where classic protection is not visible to the approved read principal.
2. GitHub Actions run/job metadata without raw logs or downloadable artifacts.
3. Render direct-service environment key names/presence/secret flags.
4. Render linked environment-group key names/presence/secret flags.
5. Supabase catalog/security metadata from an approved restricted role or sanitized owner export.

The export boundary must ensure **secret values never leave the owner-controlled environment**. If a source API returns values, an owner-side projection must remove them before the export is serialized, logged, hashed, uploaded or shared. The evidence collector must never call a value-bearing endpoint under the current no-secret-value scope.

This batch also corrects an unsafe implication in the earlier redaction contract: do not create or retain a digest of a raw secret-bearing source artifact merely to prove redaction. For such inputs, use a source event/receipt identifier and digest only the sanitized projection. Raw source digests are permitted only when the source artifact is confirmed not to contain secret or low-entropy sensitive values.

No export was requested, generated or received in this batch.

## 2. Export trust boundary

### 2.1 Owner-controlled boundary

Owner-sanitized export flow:
1. Owner confirms exact provider/resource IDs and export purpose.
2. Owner selects the exact approved source surface.
3. Owner-side process projects only the allowlisted fields.
4. Secret values, connection strings, logs, database rows and credentials are excluded before serialization.
5. The sanitized export is validated locally against the export schema.
6. The owner attests source scope, completeness and redaction state.
7. The sanitized export digest is computed.
8. The export is transferred through the approved channel.
9. The evidence collector verifies schema, digest, source metadata and attestation.
10. An independent reviewer checks field allowlist and completeness.

The owner-side process may inspect a source dashboard/API response to prepare the sanitized projection. The evidence collector must not receive or process the unredacted source response.

### 2.2 Prohibited transfer
Never transfer:
- Render environment variable values;
- Render secret-file contents;
- Render Postgres credentials/connection strings;
- GitHub Actions logs or downloadable artifacts;
- GitHub secret values or secret public-key material unless separately required and approved;
- Supabase API keys, JWT signing secrets, service-role keys or environment secrets;
- Supabase application table rows, auth user rows, student/lesson/assessment data;
- raw SQL result sets;
- unredacted screenshots, HAR files, browser exports or debug logs;
- credential-bearing URLs, headers, cookies or token strings.

If a prohibited value appears in an export, quarantine the file without echoing the value into a finding, error message, chat or log. Delete/quarantine under the approved retention policy and request a new sanitized export.

## 3. Common owner export manifest

### 3.1 Required fields

| Field | Requiredness | Contract |
|---|---|---|
| export_id | Always | Unique opaque export identity |
| export_type | Always | GITHUB_POLICY, GITHUB_CI_METADATA, RENDER_DIRECT_ENV_KEYS, RENDER_GROUP_ENV_KEYS, SUPABASE_CATALOG or SUPABASE_SECURITY |
| schema_id/version | Always | Pinned local export schema |
| exporter_principal_ref | Always | Owner identity attestation reference |
| owner_confirmation_ref | Always | Exact resource binding |
| scope_approval_ref | Always | Exact EVIDENCE_SCOPE_APPROVAL |
| provider/resource IDs | Always | Immutable target IDs |
| source_surface | Always | Dashboard/API/CLI/SQL query-set/manual inventory |
| source_endpoint_or_view | Conditional | Exact endpoint/page/query/view identifier |
| source_api_or_cli_version | Conditional | Exact version or NOT_VERSIONED |
| source_observed_at | Always | Time the source state was inspected |
| export_created_at | Always | Time sanitized projection was created |
| collection_interval | Always | Start/end time if multi-page/multi-step |
| source_filters | Always | Exact branch/run/service/project/schema/role filters |
| fields_included | Always | Allowlisted field list |
| fields_excluded | Always | Explicit sensitive fields omitted |
| completeness | Always | COMPLETE/PARTIAL/NOT_EVALUATED plus reason |
| pagination_or_inventory_receipt | Conditional | Source pagination/page/count proof |
| redaction_policy_id/version | Always | Exact sanitization policy |
| redaction_receipt_ref | Always | Proof of pre-transfer projection |
| sanitized_export_digest | Always | SHA-256/JCS digest of sanitized export |
| owner_attestation | Always | Signed statement of source/scope/completeness/redaction |
| limitations | Always | Hidden fields, permissions, manual steps and uncertainty |

### 3.2 Source artifact digest rule

- If the original source contains secret values, do not hash or retain the raw source artifact by default.
- Use source endpoint/request ID, resource ID, observation interval and owner export event ID as source provenance.
- Digest only the sanitized allowlisted projection.
- Do not compute per-secret hashes, low-entropy hashes, prefixes, suffixes, lengths or value fingerprints.
- If an unredacted artifact is required for a regulated process, it must remain in an isolated owner-controlled vault and must not be uploaded to the evidence collector. Any external reference is a non-secret vault receipt ID.
- The redaction receipt may state that a source surface contained sensitive fields and that those fields were excluded; it must not record the values or a digest that enables offline guessing.

## 4. GITHUB_POLICY owner export

Use only when the approved GitHub read profile cannot inspect classic branch protection or inherited organization rulesets.

Required:
- repository_id and canonical full_name;
- exact branch/ref;
- source dashboard/API view;
- classic branch protection fields from an allowlist;
- ruleset IDs, source scope, target, enforcement and conditions;
- includes_parents/organization inclusion declaration;
- bypass actor visibility state (VISIBLE/NOT_VISIBLE/NOT_EVALUATED);
- exported_at and observed_at;
- owner principal and authority reference;
- sanitized export digest.

Do not include:
- access tokens, private keys or app secrets;
- secret values;
- unrelated repository settings;
- full browser storage/session state;
- screenshots unless every visible value is reviewed and sanitized.

Completeness rules:
- classic branch protection and rulesets are separate subrecords;
- active branch rules are separate from all configured rulesets;
- disabled/evaluate rulesets must be represented if the export claims configured-ruleset completeness;
- bypass actor list may be absent due permission; do not represent absence as empty;
- owner attestation does not replace provider source metadata or independent review.

## 5. GITHUB_CI_METADATA owner export

Purpose: close CI-004/005 metadata when Actions read residual log/artifact capability is not acceptable.

Required fields:
- repository_id;
- workflow path and pinned workflow blob SHA;
- workflow_run_id and run_attempt;
- head_sha;
- event, status and conclusion as distinct fields;
- created/updated/started/completed timestamps only where provider exposes them;
- job IDs/names, status/conclusion and timestamps;
- skipped/cancelled jobs preserved;
- page count, total item count and terminal pagination proof;
- source API version and endpoint/filter set;
- owner/exporter identity and permission scope;
- sanitized export digest.

Prohibited:
- job/run logs;
- downloadable workflow artifacts;
- job environment;
- secrets, masked values or token output;
- raw annotations if they may contain secret-bearing command output;
- complete check-run output text unless separately reviewed.

If the owner cannot provide complete run/job pagination without exporting logs/artifacts, mark CI-004/005 PARTIAL. Do not accept a screenshot of a green summary badge as proof of every job.

## 6. RENDER_DIRECT_ENV_KEYS owner export

Purpose: establish direct-service environment key-name inventory without calling the value-bearing environment-variable API.

Required:
- workspace_id;
- service_id;
- service type/name as descriptive context;
- source surface and export method;
- key_name;
- present=true;
- secret=true/false only if provider UI/owner source exposes this classification;
- source_kind=DIRECT_SERVICE;
- source_observed_at and export_created_at;
- total key count and exported key count;
- completeness statement;
- fields_excluded includes value, value_hash, prefix, suffix, length and secret-file contents;
- owner attestation and sanitized digest.

Rules:
- owner manually or locally projects key names from the authorized dashboard/source before export;
- do not call the direct service environment-variable API because it returns values;
- no values, partial values, hashes, lengths or secret-file content;
- if the dashboard masks values, retain only names and secret flags;
- key names may themselves be sensitive; include only those needed by the approved claim;
- direct service inventory is not inherited group inventory.

## 7. RENDER_GROUP_ENV_KEYS owner export

Required:
- workspace_id;
- environment_group_id;
- linked service IDs where needed;
- key_name;
- present=true;
- secret flag only if explicitly exposed;
- source_kind=LINKED_GROUP;
- source_observed_at and export_created_at;
- total/exported counts;
- owner attestation and sanitized digest;
- explicit note that the group metadata API was used only for identity/linkage and not treated as key-name inventory.

Rules:
- group metadata list may omit envVars/secretFiles without value-read permission; omission is NOT_VISIBLE, not empty.
- do not grant Environment group variables/secret files Read merely to obtain names.
- do not call value-bearing group env endpoints.
- direct/group key inventories are separate and may contain duplicate key names; preserve source_kind and group ID.
- precedence/override behavior is a separate claim and cannot be inferred from duplicate names or list order.

## 8. SUPABASE_CATALOG and SUPABASE_SECURITY exports

### 8.1 Catalog metadata
Required:
- project_ref and database identity;
- schema names and object inventory by approved object class;
- object IDs/schema-qualified names/counts;
- query_set_id/version/digest;
- database role identity and privilege-profile receipt;
- transaction/read-only mode and isolation level where available;
- query start/end;
- schema fingerprint algorithm/version;
- object counts and completeness/visibility limitations;
- application_rows_captured=false;
- owner export attestation and sanitized digest.

### 8.2 Security metadata
Required:
- role names/IDs and safe role attributes;
- membership edges;
- object grants;
- RLS enabled/forced flags;
- policy names/commands/roles and approved safe metadata;
- SECURITY DEFINER/INVOKER metadata;
- default privileges;
- PUBLIC grants;
- query-set digest and role identity;
- visibility limitations;
- application_rows_captured=false.

### 8.3 Database safety rules
- Do not use built-in supabase_read_only_user for the no-row policy; it can read all tables through pg_read_all_data and bypass RLS.
- Do not use Database Read-only PAT scope for arbitrary SQL in this phase.
- Use a restricted custom role only after privilege closure is reviewed; otherwise use owner-sanitized metadata export.
- Do not include application table rows, auth.users rows, student/lesson/assessment data or raw SQL result sets.
- Do not include password hashes, service_role keys, JWT signing secrets, API keys or connection strings.
- Function bodies and policy expressions may contain literals; include only allowlisted metadata or separately redacted/approved digests.

A catalog/security export with incomplete role visibility cannot claim complete security posture. Keep DB-005/006/007/008/009 PARTIAL where required.

## 9. Redaction receipt conformance

### 9.1 Receipt fields
- redaction_receipt_id;
- export_id;
- source_surface/source_event_ref;
- source_sensitive_content_present (boolean or UNKNOWN);
- fields_removed;
- fields_retained;
- policy_id/version;
- exporter/scanner version;
- sanitized_export_digest;
- export byte length;
- detector counts by class only;
- manual review state and reviewer receipt;
- no raw source digest when the source contains secret/low-entropy values;
- no matched values/snippets or secret hashes.

### 9.2 Validation sequence
1. Confirm export identity and owner authority.
2. Validate file type, byte length, encoding and archive limits.
3. Parse with duplicate-key rejection and depth/item limits.
4. Reject any field outside the export schema.
5. Scan for credentials/secret patterns before displaying or logging values.
6. Validate field allowlist and prohibited fields.
7. Verify no value/hash/prefix/suffix/length fields exist in key inventory exports.
8. Validate counts, pagination or manual inventory completeness.
9. Validate owner attestation/signature and exact scope digest.
10. Compute sanitized export digest.
11. Independent reviewer confirms source, scope and redaction receipt.
12. Link export to EvidenceRecord and claims.

### 9.3 Failure behavior
- any secret value detected → quarantine, do not echo, do not accept, request sanitized replacement;
- any application row detected → quarantine and reject;
- missing owner identity/confirmation/scope approval → NOT_EVALUATED;
- source completeness unknown → PARTIAL;
- digest mismatch → REJECTED;
- export scope differs from approval → REJECTED;
- missing redaction receipt → G5/G9 OPEN;
- raw secret-bearing source digest present → reject receipt and require regenerated sanitized receipt.

## 10. Export authenticity and completeness

Owner attestation states:
- exporter principal identity and provider authority;
- exact resource ID and environment;
- source method and endpoint/UI version;
- exact collection interval;
- page/item counts or manual inventory scope;
- field allowlist and exclusions;
- whether values were visible to the owner/exporter;
- confirmation that values were removed before transfer;
- limitations and inaccessible fields.

Attestation does not prove source truth. It proves who supplied the projection and what process/scope they attest to. Independent reviewer verifies consistency with source metadata and available provider receipts.

For manual exports:
- record the UI path and date/time;
- include page count or displayed total;
- capture only sanitized table values;
- if a screenshot is used, crop/blur all value columns before upload and independently inspect the final image;
- prefer structured JSON/CSV over screenshots;
- never upload HAR/network capture or raw browser export.

## 11. Claim and gate mapping

| Export type | Claims | Gate |
|---|---|---|
| GITHUB_POLICY | REP-007/008/010 | G3 |
| GITHUB_CI_METADATA | CI-004/005 | G8/G9 |
| RENDER_DIRECT_ENV_KEYS | RND-006 | G5/G9 |
| RENDER_GROUP_ENV_KEYS | RND-007 | G5/G9 |
| SUPABASE_CATALOG | DB-005/010 | G6 |
| SUPABASE_SECURITY | DB-006–009/011 | G4/G6 |
| Redaction receipt | RND-008/DB-012/EVI-007 | G5/G9 |
| Export attestation | all owner-supplied evidence | G0/G2/G9/G11 |

No export closes a claim without its required provider identity, method, completeness, freshness and authority prerequisites.

## 12. Proposed findings

- EXP001 — owner export lacks identity/resource binding.
- EXP002 — export scope differs from approved scope.
- EXP003 — value-bearing Render endpoint used for key-name extraction.
- EXP004 — direct/group environment inventory conflated.
- EXP005 — secret value/hash/prefix/suffix/length transferred.
- EXP006 — raw secret-bearing source digest persisted.
- EXP007 — GitHub Actions logs/artifacts included in CI metadata export.
- EXP008 — GitHub branch policy screenshot lacks source/scope metadata.
- EXP009 — disabled/evaluate rulesets omitted while claiming full configuration.
- EXP010 — pagination/item count cannot be reconciled.
- EXP011 — Supabase export contains application/auth rows.
- EXP012 — Supabase broad read-only role used.
- EXP013 — catalog/security export lacks query-set/role provenance.
- EXP014 — owner attestation presented as independent verification.
- EXP015 — sanitized digest computed before redaction.
- EXP016 — prohibited field hidden in nested/unknown extension.
- EXP017 — duplicate JSON keys or malformed encoding.
- EXP018 — export freshness exceeds claim policy.
- EXP019 — redaction receipt missing or digest mismatch.
- EXP020 — manual export completeness unsupported.

## 13. Acceptance tests

Future tests only; no fixtures or tests created.

- Render direct service env endpoint returns values and is never called by collector;
- Render group metadata response omits envVars without secret-value permission and is classified NOT_VISIBLE;
- direct and group key names supplied through separate owner-sanitized exports;
- value/hash/prefix/suffix/length fields rejected;
- source raw digest omitted when raw artifact contains secrets;
- sanitized export digest changes if any allowed field changes;
- GitHub CI metadata export includes all run attempts/jobs but no logs/artifacts;
- GitHub branch policy export separates classic protection, repo rulesets and org rulesets;
- disabled/evaluate ruleset omission prevents completeness;
- Supabase catalog export contains metadata only;
- broad Supabase read-only role rejected;
- owner attestation without source scope/pagination evidence cannot close claim;
- export digest mismatch rejected;
- owner identity/scope approval mismatch rejected;
- scanner finding is not echoed into user-visible errors;
- independent reviewer can reproduce export completeness and digest.

## 14. Open decisions and blockers

1. Owner chooses the export channel and signs EVIDENCE_SCOPE_APPROVAL before any export is requested.
2. Exact Render dashboard/export method for direct and group key names.
3. Whether secret classification flags are visible without values for all Render entries.
4. Exact GitHub Actions run/job metadata export path and complete pagination evidence without logs.
5. Exact GitHub branch policy owner export path for classic protection and inherited organization rulesets.
6. Exact Supabase catalog/security query set and safe role/export method.
7. Export retention/quarantine policy and deletion receipt.
8. Independent reviewer identity/authority and export attestation format.
9. No export, provider access or credentials are authorized by this document.

## 15. Current state and change boundary

- Documentation-only owner-sanitized export and redaction receipt protocol.
- No export requested, received or generated.
- No provider account, credential, database role, secret, environment value, log or application row accessed.
- No schema, exporter, scanner, code, dependency, test, fixture, workflow, source, branch, PR, database, merge or deployment changed.
- D-01 remains NOT DESIGN-FROZEN; G1-A remains PENDING OWNER APPROVAL and NOT READY FOR IMPLEMENTATION.

## 16. Research references

- Render direct service env-var endpoint: values returned; linked group vars excluded: https://api-docs.render.com/reference/get-env-vars-for-service
- Render environment-group list: envVars/secretFiles omitted without secret-value permission: https://api-docs.render.com/reference/list-env-groups
- Render API key permissions: https://render.com/docs/api-keys
- GitHub workflow run/job metadata and log endpoint permission: https://docs.github.com/en/rest/actions/workflow-runs
- GitHub rulesets and active branch rules: https://docs.github.com/en/rest/repos/rules
- Supabase scoped PAT permission matrix: https://supabase.com/docs/guides/platform/personal-access-tokens
- Supabase PostgreSQL roles and broad read-only role: https://supabase.com/docs/guides/database/postgres/roles

## 17. Next batch

**Batch 569 — D-01 G1-A Owner Export Authenticity, Completeness Attestation and Independent Reproduction Protocol.**

- Define how an independent reviewer validates owner-supplied exports without access to secrets or source values.
- Specify reproducible digest, count, pagination, field-allowlist and resource identity checks.
- Define evidence grade and downgrade rules for manual exports versus API receipts.
- Establish reviewer independence and dispute resolution.
- Documentation-only; no exports, provider access, credentials or implementation changes.
