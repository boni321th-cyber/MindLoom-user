# D-01 G1-A Permission Receipt Canonicalization, Digest Binding and Provider Scope Comparison Rules — Batch 565

**Document ID:** MINDLOOM-ARCH-570  
**Research batch:** 565  
**Status:** IN_RESEARCH / DRAFT — canonical permission-manifest contract; no schema/canonicalizer/verifier implementation  
**Frozen application baseline:** main = 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Parent:** Documents 535–569  
**Current state:** D-01 NOT DESIGN-FROZEN; G1-A PENDING OWNER APPROVAL; NOT READY FOR IMPLEMENTATION

---

## 1. Executive result

This batch defines deterministic representation and comparison for provider permission receipts.

The contract separates:
1. **Raw source evidence:** provider/API/export values exactly as observed, sanitized before persistence.
2. **Normalized permission projection:** provider-specific values mapped into a versioned canonical permission vocabulary while preserving raw source tokens.
3. **Effective permission result:** evaluated permissions for a specific principal, credential, resource and endpoint.
4. **Comparison result:** deterministic difference between two permission snapshots.
5. **Authority binding:** receipt digest bound to identity, resource confirmation, evidence scope/action plan, run and gate decision.

A permission digest must never be a digest of the credential secret. It is a digest of a sanitized permission manifest and its scope/identity metadata.

JCS canonicalization is required for deterministic JSON bytes, but JCS alone does not define semantic set ordering, provider normalization, digest domain separation or effective permission evaluation. Those must be explicit and versioned.

## 2. Five-layer permission evidence model

| Layer | Name | Content | Digest |
|---|---|---|---|
| L0 | Source receipt | Sanitized provider permission export/API projection with source provenance | source_receipt_digest |
| L1 | Normalized manifest | Canonical permission atoms, principal/resource/credential metadata and policy versions | permission_manifest_digest |
| L2 | Effective permission evaluation | Per endpoint/action ALLOW, DENY or UNKNOWN with proof edges | effective_permission_digest |
| L3 | Scope comparison | Added/removed/changed/unknown permission atoms between snapshots | permission_diff_digest |
| L4 | Gate binding | L1/L2/L3 + identity/scope/package/action/run references | permission_binding_digest |

A provider API response does not directly become L2. It must be mapped by a versioned provider adapter and evaluated against the principal role, credential scope, resource allowlist, endpoint requirement and organization policy.

## 3. Canonical permission manifest

### 3.1 Top-level fields

| Field | Type | Requiredness | Rules |
|---|---|---|---|
| manifest_schema_id/version | URI/version | Always | Pinned local schema |
| provider | enum | Always | GITHUB, RENDER, SUPABASE or POSTGRESQL |
| provider_api_version | string | Conditional | Exact provider API version or explicit NOT_VERSIONED |
| adapter_id/version | string | Always | Provider mapping implementation identity |
| permission_vocabulary_id/version | string | Always | Versioned normalized permission model |
| principal | object | Always | Immutable provider principal/account IDs |
| credential | object | Always | Credential type and non-secret provider/local reference |
| resource_scope | object | Always | Exact provider resource allowlist |
| permission_atoms | array | Always | Normalized declared permissions |
| principal_role_atoms | array | Always | Normalized role-derived grants |
| organization_policy_atoms | array | Always | Allow/deny/conditional policy projection |
| endpoint_requirements | array | Always | Required permission for each endpoint in scope |
| prohibited_capabilities | array | Always | Explicit deny list for secret read/write/run/mutation |
| observed_at | timestamp | Always | Snapshot observation time |
| expires_at | timestamp | Conditional | Credential/permission evidence expiry |
| limitations | array | Always | Unknown/inaccessible role/scope fields |
| source_receipt_refs | typed refs[] | Always | Exact provider source evidence |
| manifest_digest | Digest | Finalized | Self-excluding digest of canonical manifest |

Credential object contains:
- credential_kind;
- provider credential ID or owner-generated opaque local reference;
- credential owner/principal ID;
- creation/expiry/revocation state if exposed;
- permission profile reference;
- secret_material_present=false.

Never include token prefix, token suffix, key value, hash of secret value, JWT, private key or credential-bearing URL.

### 3.2 Permission atom

Each normalized permission atom contains:
- provider;
- permission_domain (repository, organization, workspace, service, deployment, environment group, project, database, schema, relation, function);
- resource_type;
- resource_id or explicit wildcard scope (wildcards prohibited for approved collection);
- action (READ_METADATA, READ_CONTENT, READ_POLICY, READ_RUN_METADATA, READ_ENV_KEY_NAMES, READ_SECRET_VALUE, READ_LOGS, WRITE_CONTENT, WRITE_POLICY, DEPLOY, ROLLBACK, RUN_TASK, SQL_READ, SQL_WRITE, ROLE_ADMIN or provider-specific mapped action);
- effect (ALLOW, DENY, CONDITIONAL, UNKNOWN);
- source_kind (PRINCIPAL_ROLE, CREDENTIAL_SCOPE, RESOURCE_ACL, ORG_POLICY, ENDPOINT_REQUIREMENT);
- raw_provider_permission;
- canonical_permission_code;
- mapping_rule_id/version;
- condition digest where a condition exists.

Unknown provider permission values are preserved as raw sanitized enum strings and mapped to UNKNOWN; never dropped or mapped to the nearest known permission.

### 3.3 Permission atoms as sets

Permission atoms are semantic sets, not ordered lists. Before JCS serialization:
- sort atoms by provider, permission_domain, resource_type, resource_id, action, effect, source_kind, canonical_permission_code and raw_provider_permission;
- reject exact duplicates unless provider semantics explicitly define multiplicity;
- preserve distinct source_kind entries for the same action;
- sort resource IDs using exact provider-native string comparison;
- sort limitations and endpoint IDs by stable canonical code;
- never sort free-form explanatory text to infer semantic equivalence.

JCS preserves array order; therefore semantic set sorting must happen before canonicalization.

## 4. Provider normalization rules

### 4.1 Shared normalization
- Enum codes use uppercase ASCII canonical tokens.
- Preserve original provider spelling/case in raw_provider_permission.
- Resource IDs, repository IDs, project refs, workspace IDs, service IDs, commit SHAs and branch names preserve provider-native exact case.
- Do not lowercase opaque IDs.
- Display names remain descriptive and are excluded from identity comparison.
- Provider timestamps are parsed to normalized instants but raw timestamp text remains in source evidence.
- Absent, null, empty and unknown remain distinct.
- Unknown permission/action is UNKNOWN and blocks least-privilege acceptance.

### 4.2 GitHub mapping
Normalize:
- fine-grained PAT/App permission names and access levels;
- selected repository/installation IDs;
- principal collaborator/organization role;
- endpoint permission requirement;
- token expiry and approval state;
- ruleset/branch-protection endpoint visibility.

Do not collapse:
- Metadata read and Contents read;
- Actions read and workflow write;
- Administration read and Administration write;
- repository role and organization role;
- active branch rules and all configured rulesets;
- workflow run metadata and workflow logs/artifacts.

Actions read carries potential log/artifact read capability; represent it as a separate residual capability even if the collector endpoint allowlist does not call those endpoints.

### 4.3 Render mapping
Normalize:
- workspace-scoped key identity;
- member role ceiling;
- per-resource key permission matrix;
- services/deploys/project/environment-group metadata;
- environment-variable/secret-file value read capability;
- group-variable/secret-file value read capability;
- Postgres credential read capability;
- write/run/deploy/rollback capabilities;
- key revocation and role-change state.

Do not collapse service metadata Read with environment variable Read. Do not represent group metadata visibility as group key-name visibility. Owner-sanitized group key export is a separate source receipt.

### 4.4 Supabase Management API mapping
Normalize:
- PAT type (SCOPED/LEGACY);
- organization/project allowlist;
- Project settings, Migrations, Database, API keys, API key secrets, Auth signing keys, Environment secrets, Edge function secrets and Logs scopes;
- read-only vs read-write;
- principal organization/project role;
- token expiry/revocation.

Database Read-only maps to the explicit capability set documented by the selected Supabase PAT version, including read-only query/execute_sql where present. It is not mapped to metadata-only catalog access. Legacy/full-access PAT maps to broad wildcard scope and fails least-privilege.

### 4.5 PostgreSQL mapping
Normalize role attributes and grants separately:
- LOGIN/SUPERUSER/CREATEDB/CREATEROLE/REPLICATION/BYPASSRLS;
- role membership edges and inheritance;
- schema/table/view/sequence/function privileges;
- ownership;
- PUBLIC grants;
- default privileges;
- SECURITY DEFINER execution paths;
- RLS enabled/forced and policy roles.

Role membership graph must be traversed to a fixed point with cycle detection. A privilege not directly granted but inherited remains effective. An unknown membership edge makes the result UNKNOWN.

## 5. Effective permission evaluation

### 5.1 Evaluation inputs

For each endpoint/action tuple:
- principal role/authority atoms;
- credential scope atoms;
- resource allowlist;
- organization/enterprise policy atoms;
- endpoint-required permission;
- provider-specific inheritance/deny semantics;
- observation time and revocation state.

### 5.2 Evaluation output

One row per endpoint/action:
- endpoint_id;
- resource_id;
- requested_action;
- required_permission_atoms;
- principal_permission_result;
- credential_scope_result;
- resource_acl_result;
- org_policy_result;
- effective_result: ALLOW, DENY or UNKNOWN;
- proof_edges;
- residual_capabilities;
- finding_codes.

A permission is ALLOW only if every required component allows it and no applicable deny/condition blocks it. DENY requires an explicit provider denial or missing required grant under a complete permission inventory. UNKNOWN is used when any relevant role/policy/scope/visibility component is incomplete.

Do not convert UNKNOWN to DENY or ALLOW.

### 5.3 Prohibited capability checks

The least-privilege profile must explicitly test absence/deny for:
- secret/env value reads;
- secret-file content reads;
- database application-row reads;
- raw logs/artifact downloads where prohibited;
- repository/content writes;
- branch/ruleset/PR/merge writes;
- workflow dispatch/run;
- Render service/env/deploy/rollback writes;
- Supabase migration apply/rollback, SQL writes and project writes;
- database role grants, BYPASSRLS, superuser and broad predefined role membership.

If provider permissions do not permit proving a capability is absent, the result is UNKNOWN and G4 remains OPEN.

## 6. Permission scope comparison

Compare two manifests only when:
- provider is identical;
- principal/account identity is identical or an explicit identity migration is declared;
- resource identity and scope are comparable;
- provider API version and permission adapter are compatible;
- permission vocabulary version is identical or a reviewed migration exists;
- source visibility/completeness is adequate.

Diff classes:
- ADDED_ALLOW;
- REMOVED_ALLOW;
- ADDED_DENY;
- REMOVED_DENY;
- CONDITION_CHANGED;
- RESOURCE_SCOPE_BROADENED;
- RESOURCE_SCOPE_NARROWED;
- PRINCIPAL_ROLE_CHANGED;
- CREDENTIAL_ROTATED;
- CREDENTIAL_EXPIRED;
- CREDENTIAL_REVOKED;
- UNKNOWN_CHANGED;
- INCOMPARABLE.

Rules:
- any added allow, broadened resource scope or removed deny is a privilege expansion and fails the existing least-privilege approval;
- removed allow may make evidence PARTIAL but is not a privilege escalation;
- unknown/incomparable differences block automatic acceptance;
- credential rotation creates a new credential identity; do not compare as if it were the same key;
- role change must be evaluated separately from token scope;
- an unchanged permission digest does not prove the provider credential remains valid or unrevoked.

## 7. Digest and canonicalization contract

### 7.1 Canonicalization

- Use RFC 8785 JSON Canonicalization Scheme for JSON serialization.
- Reject duplicate JSON object keys before canonicalization.
- Reject NaN/Infinity and unsupported number representations.
- Avoid floating-point values in permission manifests.
- Restrict integer values to safe, explicitly bounded integers; serialize large provider IDs as strings.
- Preserve Unicode exactly; JCS does not perform Unicode normalization.
- Sort semantic set arrays before canonicalization.
- Do not use locale-dependent sorting.
- Canonicalize only sanitized allowlisted fields.

### 7.2 Domain separation

Digest domains must be distinct:
- permission-source-receipt;
- permission-manifest;
- effective-permission-evaluation;
- permission-diff;
- permission-gate-binding.

The exact domain-prefix strings and version registry remain OPEN. A digest must not be reusable across record types or schema versions.

### 7.3 Self-exclusion and binding

For each digest:
- omit only its own digest field;
- include schema ID/version, provider, principal/resource IDs, credential reference, permission vocabulary, adapter version, observation time and provenance refs;
- include limitations and unknown states;
- include all residual/prohibited capability results;
- include policy version and exact endpoint list;
- do not include secret material or secret-derived hashes.

DSSE signatures bind exact canonical payload bytes and payload type after digest calculation. Signature verification does not replace semantic permission evaluation.

## 8. Permission receipt binding graph

| Binding | Must include |
|---|---|
| Identity binding | identity_attestation_ref + issuer/sub/audience identity |
| Resource binding | OWNER_CONFIRMATION digest + immutable provider IDs |
| Scope binding | EVIDENCE_SCOPE_APPROVAL digest + acquisition plan digest |
| Credential binding | non-secret credential reference + credential kind + scope digest |
| Provider evidence binding | source receipt IDs + endpoint/API version + observed interval |
| Effective permission binding | L2 digest + evaluator/policy version + proof edges |
| Run binding | run_id + all page receipts + credential/role digest |
| Package binding | evidence package digest + verifier receipt |
| Gate binding | G4/G13 decision ID + exact permission receipt digest |

Any change to a binding invalidates the downstream permission binding. A new run/package is required after credential rotation or permission drift.

## 9. Comparison and gate outcomes

| Comparison result | G4 | G13 | Package |
|---|---|---|---|
| Exact same manifest, fresh, complete | eligible to close | still requires point-of-use re-read | may remain COMPLETE |
| Added allow/permission broadened | BLOCKED | BLOCKED | prior package historical; current use invalid |
| Removed required read permission | PARTIAL | BLOCKED if action needs it | PARTIAL |
| Credential rotated | new receipt required | re-evaluate new credential | new run/package |
| Credential expired/revoked | BLOCKED | BLOCKED | historical only |
| Principal role changed | recompute effective permissions | fresh preflight required | affected claims stale |
| Unknown/hidden permission | OPEN | BLOCKED | PARTIAL |
| API/vocabulary version changed | adapter review required | BLOCKED until comparable | INCOMPARABLE |
| Source receipt incomplete | OPEN | BLOCKED | PARTIAL |
| Digest mismatch | REJECTED | BLOCKED | REJECTED |

## 10. Proposed findings

- CAN001 — duplicate JSON key in permission source/manifest.
- CAN002 — semantic set array not deterministically sorted.
- CAN003 — raw provider permission token lost during normalization.
- CAN004 — opaque provider ID case changed.
- CAN005 — unknown provider permission mapped to known allow.
- CAN006 — secret-derived hash/value included.
- CAN007 — permission digest omits identity/resource/scope binding.
- CAN008 — credential secret included in manifest.
- CAN009 — JCS canonicalization/version mismatch.
- CAN010 — digest domain reused across artifact types.
- CAN011 — principal role/credential scope unioned instead of intersected.
- CAN012 — role inheritance/deny condition omitted.
- CAN013 — permission manifest comparison across incompatible API/vocabulary versions.
- CAN014 — privilege expansion accepted without new owner scope approval.
- CAN015 — credential rotation compared as same credential identity.
- CAN016 — UNKNOWN effective permission treated as ALLOW/DENY.
- CAN017 — endpoint residual capability omitted.
- CAN018 — run pages bound to different credential/role digests.
- CAN019 — permission receipt not bound to exact acquisition plan.
- CAN020 — G4/G13 decision uses stale or mismatched permission digest.

## 11. Acceptance tests

Future tests only; no tests or fixtures created.

- same semantic permission set with different source ordering produces same canonical manifest digest;
- same manifest with different raw provider spelling preserves raw values and yields reviewed mapping;
- resource ID case change causes mismatch, not silent normalization;
- duplicate permission atom rejected;
- unknown permission value yields UNKNOWN and blocks G4;
- adding READ_SECRET_VALUE produces ADDED_ALLOW and fails least privilege;
- removing WRITE/DEPLOY permission is a narrowing change but still requires claim reevaluation;
- credential ID change produces CREDENTIAL_ROTATED even if scopes match;
- same scope digest but expired credential blocks G4/G13;
- role membership change alters effective permission digest;
- inherited pg_read_all_data or BYPASSRLS creates prohibited capability finding;
- Database Read-only maps to arbitrary query capability, not metadata-only;
- Render global Read only maps to secret-value residual capabilities and fails;
- GitHub Actions read maps logs/artifacts residual capability;
- JCS official test vectors pass;
- digest self-exclusion and domain separation verified;
- DSSE payload type mismatch rejected;
- permission receipt bound to different plan/run/package rejected;
- unknown permission or incomplete visibility never produces ALLOW.

## 12. Open decisions and blockers

1. Freeze permission vocabulary and provider adapter versions.
2. Freeze exact domain-separation prefixes and digest schema.
3. Select JCS implementation and verify official test vectors.
4. Define provider-specific deny/inheritance semantics and completeness evidence.
5. Decide whether Actions read log residual capability is acceptable.
6. Confirm exact Render permission matrix at owner-authorized key creation.
7. Confirm Supabase PAT permission table version and role mapping.
8. Define PostgreSQL privilege closure query set and supported object classes.
9. Reconcile CAN001–CAN020 with global finding registry.
10. No permission profile, credential or provider access is authorized by this document.

## 13. Current state and change boundary

- Documentation-only canonical permission-manifest and comparison contract.
- No canonicalizer, schema, digest service, signer, verifier or permission evaluator created.
- No credential, provider account/resource, database role, secret or application row accessed.
- No source, dependency, test, fixture, workflow, branch, PR, database, merge or deployment changed.
- D-01 remains NOT DESIGN-FROZEN; G1-A remains PENDING OWNER APPROVAL and NOT READY FOR IMPLEMENTATION.

## 14. Research references

- RFC 8785 — JSON Canonicalization Scheme: https://www.rfc-editor.org/rfc/rfc8785.html
- DSSE Protocol — payload type and exact payload byte signing: https://github.com/secure-systems-lab/dsse/blob/master/protocol.md
- GitHub fine-grained PAT permission matrix: https://docs.github.com/en/rest/authentication/permissions-required-for-fine-grained-personal-access-tokens
- Render API key permissions: https://render.com/docs/api-keys
- Supabase scoped PAT permission matrix: https://supabase.com/docs/guides/platform/personal-access-tokens
- PostgreSQL predefined roles: https://www.postgresql.org/docs/current/predefined-roles.html

## 15. Next batch

**Batch 566 — D-01 G1-A Permission Vocabulary Registry, Provider Adapter Conformance and Semantic Version Migration Rules.**

- Define the canonical permission vocabulary and provider-specific mappings.
- Specify adapter conformance fixtures and unknown/unsupported permission handling.
- Define compatibility rules for provider API and vocabulary version changes.
- Ensure permission manifest diffs are semantically comparable only under reviewed mappings.
- Documentation-only; no schema, canonicalizer, provider access or implementation changes.
