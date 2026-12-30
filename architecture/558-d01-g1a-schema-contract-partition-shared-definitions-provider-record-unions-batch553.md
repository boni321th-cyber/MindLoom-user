# D-01 G1-A Schema Contract Partitioning, Shared Definitions and Provider-Specific Record Union Design — Batch 553

**Document ID:** MINDLOOM-ARCH-558  
**Research batch:** 553  
**Status:** IN_RESEARCH / DRAFT — schema partition and union design; no schema files created  
**Frozen application baseline:** main = 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Parent:** Documents 535–557  
**Current state:** D-01 NOT DESIGN-FROZEN; G1-A PENDING OWNER APPROVAL; NOT READY FOR IMPLEMENTATION

---

## 1. Executive result

This batch partitions the evidence contract into two distinct families:

1. **Evidence records:** observations about GitHub, Render, Supabase and cross-provider relationships.
2. **Control artifacts:** owner confirmations/approvals, review attestations, verifier receipts, action plans, preflight receipts, operation/recovery receipts and redaction/export attestations.

They must not be mixed into one overloaded record_type union. A provider observation and an approval event have different authority, provenance and lifecycle semantics.

The schema bundle uses:
- one shared common schema;
- one provider schema per evidence domain;
- one linkage schema;
- one claim registry schema;
- one control-artifact schema per artifact family;
- one manifest schema that references both evidence records and control artifacts.

This also resolves a gap found in Batch 532: owner approval, action receipts and verifier receipts were defined in later architecture documents but were not listed in the original EvidenceRecord record_type enumeration. They belong in the separate ControlArtifact/ManifestArtifact union, not as provider evidence records.

## 2. Schema package partition

Planned layout (not created):

**Common and registry**
- common-v1.schema.json
- resource-identifiers-v1.schema.json
- claim-registry-v1.schema.json
- finding-v1.schema.json
- evidence-record-v1.schema.json
- control-artifact-v1.schema.json
- manifest-v1.schema.json

**Provider evidence**
- github-repository-v1.schema.json
- github-policy-v1.schema.json
- github-ci-v1.schema.json
- render-workspace-v1.schema.json
- render-service-v1.schema.json
- render-deploy-v1.schema.json
- render-env-names-v1.schema.json
- supabase-project-v1.schema.json
- supabase-migrations-v1.schema.json
- supabase-catalog-v1.schema.json
- supabase-security-v1.schema.json
- linkage-v1.schema.json

**Control artifacts**
- owner-confirmation-v1.schema.json
- owner-approval-v1.schema.json
- reviewer-attestation-v1.schema.json
- verifier-receipt-v1.schema.json
- action-plan-v1.schema.json
- preflight-receipt-v1.schema.json
- action-receipt-v1.schema.json
- recovery-receipt-v1.schema.json
- redaction-receipt-v1.schema.json
- export-attestation-v1.schema.json

The bundle must be loaded as a pinned local schema registry. No schema may fetch remote references at runtime.

## 3. Common definitions

### 3.1 Identifier definitions
- EvidenceId: opaque package-local stable ID; non-empty; bounded length.
- ArtifactId: opaque package-local stable ID; separate namespace from EvidenceId.
- ClaimId: exact registered claim identifier.
- FindingId: exact registered finding identifier.
- ResourceId: provider-specific immutable ID; do not use display name as primary key.
- PackageId: unique immutable evidence package ID.
- RunId: acquisition/execution run identifier.
- Digest: algorithm-prefixed lower-case digest notation.
- SchemaId: immutable absolute schema identifier.

All IDs are strings. Numeric IDs are serialized as strings to avoid JSON number precision issues.

### 3.2 Digest definition
- sha256 digest: exactly 64 lowercase hexadecimal characters after the sha256: prefix.
- Git object SHA: preserve algorithm prefix and Git object type separately; do not treat Git SHA-1 as package SHA-256.
- digest fields are excluded from the bytes they digest.
- signature envelope fields are excluded from the manifest digest body.
- a record digest is computed over the sanitized record body without its own digest field.

### 3.3 Timestamp definition
- timestamp fields are RFC 3339 UTC strings with explicit offset;
- original provider timestamp text is preserved separately when available;
- time semantics are explicit (OBSERVED, CREATED, UPDATED, DEPLOY_STARTED, DEPLOY_COMPLETED, MIGRATION_APPLIED, REVIEWED, APPROVED, UNKNOWN);
- clock uncertainty is nullable and never inferred.

### 3.4 Resource definition
Resource identity is a discriminated union by provider:
- GitHub: repository_id + canonical full_name;
- Render: workspace_id + service_id/env_group_id/deploy_id as applicable;
- Supabase: project_ref + environment;
- Local verifier: verifier_id + build digest.

Display names are descriptive fields only.

## 4. EvidenceRecord union

### 4.1 Shared base
Every evidence record contains:
- evidence_id;
- schema_id and schema_version;
- record_type;
- evidence_class E0–E6;
- status;
- provider;
- resource;
- observed_at where status requires an observation;
- method;
- revision/snapshot metadata;
- claims[];
- limitations[];
- redaction;
- provenance_refs[];
- record_digest.

### 4.2 Record types
The provider evidence union is exactly:
- REPOSITORY;
- GITHUB_POLICY;
- GITHUB_CI;
- RENDER_WORKSPACE;
- RENDER_SERVICE;
- RENDER_DEPLOY;
- RENDER_ENV_NAMES;
- SUPABASE_PROJECT;
- SUPABASE_MIGRATIONS;
- SUPABASE_CATALOG;
- SUPABASE_SECURITY;
- LINKAGE.

REVIEW is removed from the provider EvidenceRecord union and represented as REVIEWER_ATTESTATION control artifact. This avoids treating reviewer authority as a provider observation.

### 4.3 Tagged union rule
The top-level schema uses oneOf branches. Each branch:
- requires record_type;
- fixes record_type using const;
- fixes provider using const;
- requires its resource discriminator;
- requires provider-specific fields;
- applies unevaluatedProperties=false after composition.

A record must match exactly one branch. A record that matches zero or multiple branches is rejected.

## 5. Provider record field ownership

### 5.1 GitHub repository record
Fields:
- repository_id;
- full_name;
- visibility;
- default_branch;
- observed_ref;
- commit_sha;
- tree_sha;
- path_set_digest;
- tree_truncated;
- pagination_complete;
- API version;
- observed_at.

Do not place workflow run details, branch protection rules or secret values in this record.

### 5.2 GitHub policy record
Fields:
- repository_id;
- branch;
- branch_metadata_protected;
- classic_protection_status;
- classic_protection_fields;
- active_rules;
- ruleset_ids;
- parent_rulesets_included;
- bypass_actor_visibility (VISIBLE, REDACTED, NOT_RETURNED, NOT_EVALUATED);
- pagination_complete;
- permission_profile;
- observed_at.

A missing bypass actor list is not an empty bypass list.

### 5.3 GitHub CI record
Fields:
- workflow_path/blob_sha;
- workflow_run_id;
- run_attempt;
- job_id/name;
- head_sha;
- event_type;
- conclusion/status;
- start/completion timestamps;
- workflow permission declaration digest;
- effective token permission evidence ref if available.

Do not include raw logs, secrets or token values.

### 5.4 Render workspace record
Fields:
- workspace_id;
- workspace_name;
- workspace_owner_domain;
- service_ids;
- environment_group_ids;
- pagination_complete;
- observed_at.

### 5.5 Render service record
Fields:
- workspace_id;
- service_id;
- service_name/type;
- linked_repo_full_name;
- branch/ref;
- runtime;
- region;
- plan;
- config_revision/updated_at;
- direct_env_key_inventory_ref;
- linked_environment_group_ids;
- health_path;
- observed_at.

### 5.6 Render deploy record
Fields:
- workspace_id;
- service_id;
- deploy_id;
- commit_sha;
- status;
- live_marker;
- created/started/completed timestamps;
- instance_rollout_state;
- previous_live_deploy_id;
- observed_at.

### 5.7 Render environment-name record
Fields:
- service_id;
- source_kind DIRECT_SERVICE or LINKED_GROUP;
- environment_group_id when linked;
- key_names[];
- secret_files_names[];
- each key: present, secret, value_captured=false;
- export_method;
- completeness status;
- observed_at.

No value or value digest field exists in this schema.

### 5.8 Supabase project record
Fields:
- project_ref;
- organization_ref if approved;
- project_name;
- region;
- status;
- environment;
- database_version;
- plan/compute tier;
- observed_at.

### 5.9 Supabase migration record
Fields:
- project_ref;
- source_commit_sha/tree_sha;
- source_migration_files[] with version/name/path/Git blob SHA/SHA-256;
- provider_history_entries[] with version/name/timestamp only where exposed;
- source_vs_remote_status;
- missing/extra/conflict sets;
- migration_history_visibility;
- observed_at.

No remote_checksum field is allowed unless a future provider contract explicitly attests it.

### 5.10 Supabase catalog record
Fields:
- project_ref;
- database_identity;
- schema_names[];
- object inventory;
- object counts;
- catalog_query_set_id;
- query digests;
- visibility attestation;
- schema_fingerprint;
- application_rows_captured=false;
- observed_at.

### 5.11 Supabase security record
Fields:
- project_ref;
- roles/attributes;
- role memberships;
- schema/table/function grants;
- RLS enabled/forced flags;
- policy metadata;
- SECURITY DEFINER/INVOKER function metadata;
- default privileges;
- visibility limitations;
- application_rows_captured=false;
- observed_at.

### 5.12 Linkage record
Fields:
- source_evidence_id;
- target_evidence_id;
- relationship_type;
- exact shared identifier/digest;
- proof_method;
- confidence/evidence class;
- observation intervals;
- limitations.

Both endpoint evidence records must exist and match the same package snapshot constraints.

## 6. ControlArtifact union

Control artifacts are not provider observations. They use:
- artifact_id;
- artifact_type;
- schema_id/version;
- issuer identity;
- authority domain;
- issued_at;
- subject package/action digest;
- provenance refs;
- content_digest;
- signature/attestation ref where required.

Artifact types:
- OWNER_CONFIRMATION;
- OWNER_APPROVAL;
- REVIEWER_ATTESTATION;
- VERIFIER_RECEIPT;
- ACTION_PLAN;
- PREFLIGHT_RECEIPT;
- ACTION_RECEIPT;
- RECOVERY_RECEIPT;
- REDACTION_RECEIPT;
- EXPORT_ATTESTATION.

Each type has its own schema and state machine. For example:
- OWNER_APPROVAL requires approver authority, exact package/action digest, scope, allowed actions and expiry.
- REVIEWER_ATTESTATION requires independence and exact package digest.
- ACTION_RECEIPT requires provider operation ID, before/after anchors and status.
- REDACTION_RECEIPT requires scanner version, policy version, file digest and detection summary.

A control artifact must never be accepted as a provider EvidenceRecord or vice versa.

## 7. Manifest composition

The manifest contains separate arrays:
- evidence_records[] → EvidenceId + record digest;
- control_artifacts[] → ArtifactId + content digest;
- files[] → path/media type/size/digest;
- relationships[] → linkage IDs;
- findings[] → finding IDs;
- claims[] → claim IDs and evaluated status;
- schema_bundle[] → exact schema IDs/digests.

Manifest completeness rules:
- all referenced IDs exist;
- no duplicate IDs within their namespace;
- all artifact/file digests validate;
- evidence and control artifact namespaces cannot collide;
- every signature refers to an exact payload digest;
- package digest excludes its own digest/signature fields;
- schema bundle digest is pinned to the verifier receipt.

## 8. Extension policy

- extension fields live under a dedicated extensions object;
- extension namespace is a stable URI or reverse-domain identifier;
- every extension declares owner, schema ID, criticality and compatibility behavior;
- unknown critical extension causes rejection;
- unknown optional extension is ignored only if declared ignorable;
- no arbitrary top-level extension properties;
- no provider-specific secret field can be added by extension without major schema/security review.

## 9. Reference resolution

- only bundled local schemas are resolvable;
- remote HTTP/HTTPS references are rejected;
- unresolved $ref is a schema release failure;
- circular references are allowed only where the schema draft semantics and bounded validator behavior are proven;
- reference depth and schema bundle size are capped;
- schema IDs and digests are pinned in verifier build;
- no network access occurs during validation.

## 10. Claim mapping

| Claim family | Primary evidence record types | Additional control artifacts |
|---|---|---|
| REP | REPOSITORY, GITHUB_POLICY | OWNER_CONFIRMATION, EXPORT_ATTESTATION |
| CI | GITHUB_CI | VERIFIER_RECEIPT |
| RND | RENDER_WORKSPACE, RENDER_SERVICE, RENDER_DEPLOY, RENDER_ENV_NAMES | OWNER_CONFIRMATION, EXPORT_ATTESTATION |
| DB | SUPABASE_PROJECT, SUPABASE_MIGRATIONS, SUPABASE_CATALOG, SUPABASE_SECURITY | OWNER_CONFIRMATION, EXPORT_ATTESTATION |
| LINK | LINKAGE plus provider endpoint records | VERIFIER_RECEIPT |
| EVI | all evidence records | REDACTION_RECEIPT, REVIEWER_ATTESTATION, VERIFIER_RECEIPT, OWNER_APPROVAL |

A claim may require multiple records and control artifacts. No record type can self-authorize its own acceptance.

## 11. Schema release invariants

- [ ] EvidenceRecord and ControlArtifact are separate unions.
- [ ] REVIEW is represented as reviewer attestation, not provider evidence.
- [ ] Provider record types are finite and tagged by record_type/provider const.
- [ ] Every provider record has exact immutable resource identity.
- [ ] Render env-name schema has no value/value-hash property.
- [ ] Supabase migration schema has no assumed remote SQL checksum.
- [ ] Supabase catalog/security schemas prohibit application row capture.
- [ ] Manifest keeps evidence IDs and artifact IDs in separate namespaces.
- [ ] All refs resolve from a pinned local registry only.
- [ ] Extensions are namespaced and criticality-aware.
- [ ] Claim families map to explicit evidence/control artifact types.
- [ ] No schema files or validator code created in this batch.

## 12. Current state

- Documentation-only schema partition and union design.
- Identifies and resolves the earlier gap between provider evidence records and owner/reviewer/action control artifacts.
- No JSON Schema files, models, dependencies, tests or validator created.
- No provider, export, credential, source, branch, workflow, PR, database, merge or deployment accessed/changed.
- D-01 remains NOT DESIGN-FROZEN.
- G1-A remains PENDING OWNER APPROVAL and NOT READY FOR IMPLEMENTATION.

## 13. Next batch

**Batch 554 — D-01 G1-A Common EvidenceRecord and ControlArtifact Field-Level Contract, Requiredness and Conditional Invariants.**

- Specify exact field types, bounds, enums and conditional requiredness for common records.
- Define status-dependent timestamps, provider/resource matching and redaction constraints.
- Define artifact-specific required fields and signature/authority conditions.
- Produce field-level traceability to claim and gate requirements.
- Documentation-only; no schema files or code.
