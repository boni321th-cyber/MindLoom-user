# D-01 G1-A Evidence Gap Closure Plan, Owner-Supplied Export Contracts and Safe Resource Identity Confirmation — Batch 547

**Document ID:** MINDLOOM-ARCH-552  
**Research batch:** 547  
**Status:** IN_RESEARCH / DRAFT — sanitized export contracts and identity confirmation design; no export requested or collected  
**Frozen application baseline:** `main` = `9fc8cbb210a758fcd88481487e007f64ad81f6ac`  
**Parent:** Documents 535–551  
**Current state:** G1-A PENDING OWNER APPROVAL; NOT READY FOR IMPLEMENTATION

---

## 1. Executive result

DF-003 and DF-005 require owner input. This batch defines the smallest safe evidence package the owner can supply without disclosing secrets or application/student rows.

Preferred evidence path:
- owner confirms exact Render workspace/service IDs and Supabase project ref/environment;
- owner exports Render environment-group key names only;
- owner exports Supabase project metadata, migration history, schema-only metadata and security catalog;
- every export is sanitized locally before it enters the conversation or evidence package;
- exports are bound to an observed time, resource ID, source baseline where relevant and SHA-256 digest.

No secret values, service-role keys, database passwords, JWTs, student rows, lesson content or raw connection strings are requested.

A user confirmation of a resource name is useful for scope, but it does not alone prove provider ownership or authorize an action. Resource identity, authority and action approval remain separate claims.

## 2. Owner resource identity confirmation contract

### 2.1 Render resource confirmation
Required fields:
- provider = RENDER;
- workspace ID;
- workspace display name;
- workspace/account ownership domain;
- service ID;
- service name;
- service type;
- expected repository full name;
- expected branch/ref;
- expected environment (development/staging/production);
- whether this is the intended MindLoom service;
- confirmer identity and authority basis;
- observed_at;
- confirmation digest/signature if available.

Do not provide:
- API key;
- environment variable values;
- secret-file contents;
- database URLs;
- deploy tokens.

### 2.2 Supabase resource confirmation
Required fields:
- provider = SUPABASE;
- organization/project ref;
- project display name;
- region;
- environment (development/staging/production);
- project status;
- database engine/version if shown;
- intended relationship to the MindLoom Render service;
- confirmer identity and authority basis;
- observed_at;
- confirmation digest/signature if available.

Do not provide:
- service-role/secret key;
- anon/publishable key unless explicitly needed for a separate public config check;
- JWT signing secret/private key;
- database password;
- full connection URI;
- auth users or application data.

### 2.3 Authority boundary
The owner confirmation establishes intended target selection only. Separate evidence is required for:
- GitHub repository administration authority;
- Render workspace ownership/permissions;
- Supabase organization/project ownership;
- PostgreSQL database role provisioning authority.

If the confirmer cannot attest the resource owner role, record the target as OWNER_IDENTIFIED / AUTHORITY_NOT_VERIFIED.

## 3. Sanitized Render environment-group export contract

### 3.1 Safe fields
For each linked environment group:
- workspace_id;
- env_group_id;
- env_group_name;
- environment_id (if scoped);
- service_links: service IDs and service types;
- created_at/updated_at;
- variables: key names only;
- secret_files: file names only;
- for each key: present=true, value_captured=false, secret=true|false|unknown;
- export source and observed_at.

Do not include:
- variable values;
- secret file content;
- masked values/prefixes/suffixes;
- hashes or lengths of secret values;
- copied dashboard text that includes values.

### 3.2 Export generation
Safe path:
1. owner opens the exact environment group in Render Dashboard;
2. owner records group ID/name and linked service IDs;
3. owner transcribes or exports key names only into the approved template;
4. owner classifies whether each key is secret without revealing its value;
5. owner reviews the export for accidental values before sharing;
6. export is hashed and accompanied by a source/observation attestation.

The current Render API list endpoint safely exposes group metadata and service links. The current connector's `list_environment_variables` tool returns direct service key names only; it does not provide linked group key names. The environment-group value API/permission model can return values and secret-file content. Therefore no API call with secret-value read permission is required or authorized for this export.

### 3.3 Template
Illustrative sanitized record:

```json
{
  "provider": "RENDER",
  "resource_type": "ENVIRONMENT_GROUP",
  "workspace_id": "owner-confirmed-workspace-id",
  "env_group_id": "owner-confirmed-group-id",
  "env_group_name": "mindloom-runtime",
  "environment_id": "owner-confirmed-environment-id",
  "service_links": [
    {
      "service_id": "owner-confirmed-service-id",
      "service_type": "web"
    }
  ],
  "variables": [
    {
      "key": "SUPABASE_URL",
      "present": true,
      "secret": false,
      "value_captured": false
    },
    {
      "key": "SUPABASE_SERVICE_ROLE_KEY",
      "present": true,
      "secret": true,
      "value_captured": false
    }
  ],
  "secret_files": [],
  "observed_at": "2026-12-30T00:00:00Z",
  "export_method": "OWNER_SANITIZED_DASHBOARD_EXPORT"
}
```

The IDs and key names above are illustrative placeholders, not observed live Render values.

## 4. Supabase project metadata export contract

### 4.1 Project identity fields
- project_ref;
- project_name;
- organization_ref/ID if safe;
- region;
- status;
- environment;
- database version;
- plan/compute tier if shown;
- created_at/updated_at if shown;
- owner/authority confirmer;
- observed_at.

Do not include project API keys, JWT secrets, database password or full connection string.

### 4.2 Migration history export
Fields:
- project_ref;
- migration_version;
- migration_name (if available);
- applied_at/timestamp (if available);
- source file path;
- source Git blob SHA and SHA-256 from the frozen Git commit;
- local/remote status;
- export method and timestamp.

Important:
- provider migration history is not assumed to store SQL file checksums;
- source Git digests are separately computed from the approved commit;
- do not add a `remote_checksum` field unless the provider explicitly exposes and attests one;
- a version/timestamp match is not proof that the exact source SQL bytes were executed.

### 4.3 Schema-only export
Preferred:
- schema-only dump from the exact project;
- no data rows;
- no auth user records;
- no large object data;
- no secret literals embedded in function bodies or comments;
- no connection credentials.

The owner must inspect and sanitize the dump before sharing. Schema-only dumps can still contain sensitive object names, function source, security-definer logic or hardcoded literals; "schema-only" does not automatically mean "safe to publish."

### 4.4 Security catalog export
Required metadata:
- schema/table/view/function/sequence/type names;
- table owner;
- RLS enabled/forced flags;
- policy names, commands, roles and USING/WITH CHECK expressions;
- role names and role attributes;
- role memberships;
- schema/table/function grants;
- default privileges;
- SECURITY DEFINER/INVOKER and function search_path;
- indexes/constraints/triggers/extensions.

Do not include:
- SELECT output from application/student tables;
- auth.users rows;
- lesson/student records;
- personal identifiers;
- database passwords or keys;
- function execution results.

### 4.5 Connection/pooling metadata
Safe fields:
- connection mode (direct/session pooler/transaction pooler);
- SSL requirement;
- port type (not full URI);
- pool size and timeout configuration;
- provider-reported max connections/compute tier;
- backup/PITR status and retention window.

Do not include host+username+password as a complete connection string. Host/project reference may be included only when required to bind the target and approved for the evidence package.

## 5. Export integrity and validation

Each export must include:
- export_id;
- provider/resource ID;
- export schema version;
- observed_at;
- export_method;
- exporter identity/authority basis;
- source_revision where applicable;
- redaction policy ID/version;
- SHA-256 digest;
- reviewer status.

Validation:
1. parse under strict size/depth/duplicate-key rules;
2. validate JSON Schema;
3. verify resource identity against owner confirmation;
4. verify timestamp and export method;
5. scan for secret patterns and prohibited data;
6. ensure `value_captured=false` for every environment key;
7. ensure no application/student row payloads;
8. verify migration versions against frozen Git source set;
9. verify source blob SHA/sha256 independently;
10. verify schema/catalog completeness and stated visibility limits;
11. hash sanitized export and add to evidence manifest.

If a secret value or application row is found:
- quarantine the export;
- do not repeat the value in chat/logs;
- notify owner to regenerate sanitized export;
- mark evidence REDACTED/FAILED as appropriate.

## 6. Export completeness matrix

| Export | Required completeness | Failure result |
|---|---|---|
| Render workspace/service identity | exact workspace ID + service ID + repo/ref link | NOT_EVALUATED |
| Render environment-group metadata | all linked group IDs and service links | PARTIAL if any group missing |
| Render group key names | every key name from owner-sanitized export | PARTIAL if not provided |
| Supabase project metadata | exact project ref + environment + status | NOT_EVALUATED |
| Supabase migration history | every provider migration version/name/timestamp | PARTIAL if pages/entries missing |
| Git migration source set | every migration path/version/name/blob digest at frozen commit | FAILED if source integrity mismatch |
| Supabase schema dump | all approved schemas/objects, no data | PARTIAL if excluded schemas/objects unexplained |
| Supabase security catalog | all roles/memberships/grants/RLS/policies/functions | PARTIAL if catalog visibility incomplete |
| Connection/pooling metadata | all required pool/SSL/connection settings | PARTIAL if unavailable |

## 7. Owner-supplied export decision

Preferred:
- Render: owner-sanitized environment-group key-name export;
- Supabase: owner-sanitized project/migration/schema/security export.

Alternative:
- dedicated metadata-only DB role only when owner decides exports are insufficient and the role's effective privileges are independently proven.

Rejected:
- sharing Render API key;
- sharing Supabase service-role key;
- sharing database password;
- broad Supabase read-only role with BYPASSRLS/pg_read_all_data;
- direct environment-group API access that returns secret values;
- unredacted schema or database dump;
- screenshots showing secret values.

## 8. Current gap closure state

| Decision | Required next evidence | Status |
|---|---|---|
| DF-003 Render target | owner-confirmed workspace/service IDs | OPEN |
| DF-004 Render group keys | owner-sanitized key names or accept PARTIAL | OPEN |
| DF-005 Supabase access method | owner decision: sanitized exports or metadata-only role | OPEN |
| DF-006 migration provenance | future signed executor receipt; design documented | DESIGN-RESOLVED, IMPLEMENTATION-OPEN |

No export has been requested or received in this batch.

## 9. Acceptance criteria

- [ ] Resource identity confirmations contain immutable provider IDs and environment.
- [ ] Owner authority is distinct from target selection.
- [ ] Render environment-group exports contain key names only and no values.
- [ ] Supabase exports contain schema/security metadata only and no application rows.
- [ ] Migration provider history and source blob digests remain separate.
- [ ] Every export has provenance, timestamp, redaction and digest.
- [ ] Exports are schema-validated and secret/data scanned before acceptance.
- [ ] Incomplete provider visibility is recorded as PARTIAL.
- [ ] No credential or raw database connection string is requested.
- [ ] No export, provider access, database query or implementation is performed in this batch.

## 10. Current state

- Documentation-only sanitized export and identity confirmation contracts.
- No export requested, received or validated.
- No Render workspace/service/environment group or Supabase project/database accessed.
- No credential, secret, application row, workflow, source, branch, PR, merge or deployment changed.
- G1-A remains PENDING OWNER APPROVAL and NOT READY FOR IMPLEMENTATION.

## 11. Next batch

**Batch 548 — D-01 G1-A Evidence Export Validation Threat Model, Secret-Scanning Rules and Data-Minimization Assurance.**

- Define threat model for owner-supplied exports and screenshots.
- Specify secret/PII/student-data scanning and false-negative controls.
- Define safe quarantine, regeneration and incident response.
- Define what export validation can and cannot prove.
- Documentation-only; no exports, credentials or production data.
