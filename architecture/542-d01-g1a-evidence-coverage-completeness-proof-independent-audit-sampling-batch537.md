# D-01 G1-A Evidence Collection Coverage Matrix, Completeness Proof and Independent Audit Sampling Plan — Batch 537

**Document ID:** MINDLOOM-ARCH-542  
**Research batch:** 537  
**Status:** IN_RESEARCH / DRAFT — evidence coverage and review protocol; no collection or audit executed  
**Frozen application baseline:** `main` = `9fc8cbb210a758fcd88481487e007f64ad81f6ac`  
**Parent:** Documents 530–541  
**Current state:** G1-A PENDING OWNER APPROVAL; NOT READY FOR IMPLEMENTATION

---

## 1. Executive result

The evidence plan now defines what to collect, how to validate it, how to preserve it and how to keep collection safe. This batch defines how to prove that the evidence set is complete enough to support each G1-A claim and gate.

Completeness is not "we collected many files". It is a proof that:
- the required source/resource universe was independently enumerated;
- each expected item has a disposition;
- each provider listing completed all pages or has a documented limitation;
- every item has provenance and an immutable digest;
- no required claim is supported by an incomplete or wrong-scope record;
- all high-risk evidence is reviewed 100%;
- any sampling is limited to repetitive, low-risk items and is reproducible.

The package must never claim complete provider inventory when the collector lacks permission to see all relevant resources. Permission-limited visibility is PARTIAL, not an empty set.

## 2. Coverage model

### 2.1 Coverage dimensions
1. **Scope coverage:** every approved resource and source path is included.
2. **Enumeration coverage:** every item in the target resource universe is enumerated.
3. **Field coverage:** every required field for each item is present or explicitly unavailable.
4. **Provenance coverage:** every record points to its source response, revision and observation time.
5. **Integrity coverage:** every stored artifact/record digest validates.
6. **Claim coverage:** every required claim has enough evidence of the correct class.
7. **Review coverage:** every critical claim is independently checked.
8. **Gate coverage:** every G0–G15 gate has a closure decision or explicit blocker.

### 2.2 Coverage status
- COMPLETE — expected universe independently defined and every required item reconciled.
- PARTIAL — some items/fields/pages unavailable or permission-limited.
- NOT_EVALUATED — no approved evidence path or not collected.
- CONFLICT — comparable evidence disagrees.
- STALE — dependency changed or freshness expired.
- EXCLUDED — explicitly outside approved scope, with reason and owner/reviewer.
- FAILED — integrity, safety or scope invariant violated.

No aggregate percentage may hide a required item that is NOT_EVALUATED, CONFLICT, STALE or FAILED.

## 3. Coverage matrix schema

Every matrix row contains:
- coverage_id;
- claim_id;
- gate_id;
- provider;
- target_resource_id;
- source_path/source_blob_sha (if E0);
- endpoint/query/export_id;
- expected_item_definition;
- expected_cardinality or expected_set_digest;
- observed_cardinality or observed_set_digest;
- page_count/cursor_terminal_state;
- required_fields;
- observed_fields;
- evidence_record_ids;
- minimum_evidence_class;
- actual_evidence_class;
- completeness_status;
- provenance_digest;
- reviewer_status;
- unresolved_reason.

Expected counts must come from an independent source or explicit inventory contract, not merely from the number of records emitted by the collector.

## 4. INV-01–INV-15 coverage matrix

| INV | Required universe | Completeness proof | Required review |
|---|---|---|---|
| INV-01 GitHub repository | one exact repository ID, default branch, main ref, commit, tree and all approved source paths | repo ID + ref/commit/tree + tree path-set digest | 100% |
| INV-02 branch policy | every active branch protection rule and applicable repository ruleset for main | branch protection endpoint + complete ruleset enumeration + scope attestation | 100% |
| INV-03 GitHub credential | all permissions on the one collector principal and repo allowlist | exact App/PAT permission manifest, expiry, installation scope and owner/admin attestation | 100% |
| INV-04 Actions policy/CI | repository Actions policy, workflows, relevant run attempts/jobs and conclusions | complete workflow/run/job pages for approved time window; no secret/log access by default | 100% critical; sampled noncritical metadata |
| INV-05 Render workspace | one owner-confirmed workspace | workspace ID and owner confirmation | 100% |
| INV-06 Render service | every service linked to the approved repository in the selected workspace | service list pages + exact repo linkage + stable service IDs | 100% |
| INV-07 Render env names | direct variables and all linked environment groups | service→group edges + complete key-name list for every group | 100% key names; values prohibited |
| INV-08 Render deployments | all deployments relevant to the current active/previous rollout window | deployment list pages + active deploy ID + commit SHA + time window | 100% relevant deploys |
| INV-09 Supabase project | one exact project ref/environment | project ref + owner confirmation + provider metadata | 100% |
| INV-10 migration history | all source migration files and all provider applied-history entries | Git tree version/name set vs provider migration-list timestamps/order; source blob digests are verified separately | 100% |
| INV-11 schema/catalog | all in-scope schemas/tables/views/functions/sequences/types/indexes/constraints/triggers | allowlisted catalog query set + catalog object counts/digests + role visibility proof | 100% security-relevant objects |
| INV-12 roles/grants/RLS | all roles, memberships, object/schema grants, RLS flags and policies in scope | catalog role/grant/policy inventory + privilege graph | 100% |
| INV-13 runtime/pooling/backup | all settings relevant to DB access, connection mode and recovery | provider configuration export + metrics/backup metadata where available | 100% required fields |
| INV-14 cross-provider links | every repo→service→deploy→database edge | both endpoint identities + provider-attested link + exact commit/project ref | 100% |
| INV-15 evidence package | all required evidence, findings, redaction, signatures and verification receipts | schema, digest, signature, provenance and completeness validation | 100% |

## 5. Source-to-evidence mapping

### 5.1 Repository and workflow source
The pinned Git tree is the authoritative expected set for E0 source claims:
- record exact commit and tree;
- enumerate all paths in scope;
- compute path-set digest over normalized paths and blob IDs;
- fetch every required source blob by exact SHA;
- compare returned blob SHA and raw bytes;
- distinguish deleted/renamed paths from missing retrieval;
- preserve path mode and symlink/submodule entries where relevant.

A GitHub API response that returns only the first tree page or a truncated tree cannot prove source completeness.

### 5.2 GitHub policy and CI
For each endpoint:
- record the exact permission profile;
- record response status and pagination;
- record endpoint-specific scope and API version;
- capture all active rulesets, branch protection details and bypass actors where available;
- capture workflow file paths and blob SHAs;
- capture run IDs/attempts/jobs only for the approved window;
- do not collect workflow secrets or raw logs.

A 403 from the branch protection endpoint is a missing evidence item. It is not evidence that branch protection is absent.

### 5.3 Render
The expected service universe is derived from:
- owner-confirmed workspace;
- all pages of service listing;
- service→repository linkage;
- service→environment-group linkage.

For each relevant service:
- collect immutable service ID;
- current config revision/update timestamp;
- deploy IDs and commit SHAs;
- direct key names;
- linked environment group IDs and key names;
- plan/runtime/region/health path.

If a group cannot be enumerated without reading secret values, mark the group inventory PARTIAL. Do not claim all environment keys are known.

### 5.4 Supabase migrations
Let:
- (S) = set of migration versions/names in the pinned Git tree, each bound to its Git blob digest;
- (A) = set of migration versions/names/timestamps reported by provider migration history. The standard Supabase CLI comparison documents timestamp comparison; do not assume the provider history stores or validates SQL file checksums.

Compute:
- (M = S \setminus A): source migrations not recorded as applied;
- (U = A \setminus S): provider migrations absent from the pinned source set;
- (D): source blob digest differs from the frozen approved source manifest, or the same migration version has conflicting source content across Git baselines;
- (O): migration order/sequence inconsistency;
- (P): provider history incomplete or inaccessible.

Interpretation:
- (M) is a missing/applied-state gap, not automatically a failure if the deployment intentionally has pending migrations.
- (U) may indicate historical migrations, manual migrations or wrong project identity; investigate.
- (D) is a high-severity integrity conflict.
- (O) requires explicit migration-system semantics; do not sort versions lexically if provider ordering differs.
- (P) prevents migration completeness.

No migration is applied, reverted or repaired during evidence collection.

### 5.5 Supabase catalog and security
Define an explicit object inventory contract:
- schemas;
- tables and partitioned tables;
- views/materialized views;
- functions/procedures and overload signatures;
- sequences;
- enum/domain/composite types;
- indexes;
- primary/unique/foreign/check constraints;
- triggers;
- RLS enabled/forced flags;
- policies with command/roles/USING/WITH CHECK;
- role attributes and memberships;
- schema/table/column/function grants;
- default privileges;
- extension names/versions.

Completeness proof requires:
- the query list is versioned and allowlisted;
- the database identity is verified;
- the audit role's catalog visibility is checked;
- object counts and canonical set digests reconcile;
- all pages/batches are accounted for;
- no application row data was selected.

A role that cannot see an object does not prove the object does not exist. If catalog visibility is limited, the result is PARTIAL.

## 6. Migration reconciliation examples

| Source set | Provider applied set | Status |
|---|---|---|
| exact same version/name/timestamp ordering, with source blob digests independently verified | exact match | COMPLETE for migration history and source integrity as separate claims |
| source has newer migration(s) | provider history stops earlier | PARTIAL / pending migration |
| provider has extra versions | source tree lacks them | CONFLICT pending provenance |
| same version/name but source blob differs from the approved frozen source digest | source integrity conflict; provider history alone cannot identify which SQL bytes were executed | CONFLICT; investigate deployment provenance and schema |
| migration history endpoint unavailable | unknown | NOT_EVALUATED |
| provider history complete, schema differs | manual drift or migration mismatch | CONFLICT |
| schema matches but history missing | cannot prove migration lineage | PARTIAL |

Schema equality does not prove migration lineage. Migration-history equality does not prove absence of manual DDL drift. Both are required for a strong DB-004/DB-005 claim.

## 7. Catalog completeness and privacy proof

The evidence collector must not read student/application rows.

Required safeguards:
- catalog query allowlist fixed before execution;
- query AST or static review confirms only metadata sources;
- direct table names outside approved catalog objects are rejected;
- no dynamic SQL;
- no function invocation;
- no Data API calls against application tables;
- no `pg_read_all_data` or RLS-bypass role;
- no `service_role`/postgres membership;
- statement and lock timeouts;
- max rows/bytes/query;
- query audit record with role, DB identity, query digest, row count and transaction read-only state.

The claim "no student rows were captured" is verified by package scanning and independent review. The stronger claim "no student rows were ever accessed by the collector" additionally requires query/audit coverage and role privilege evidence; do not claim it from redaction alone.

## 8. Independent audit sampling

### 8.1 Full-census categories
Sampling is not permitted for:
- repository identity, commit/tree and source path-set;
- main branch protection and rulesets;
- connected credential permissions;
- Render workspace/service identity and deployed commit;
- every direct/linked environment key name (values remain prohibited);
- all Supabase migration versions/names and separately verified source blob digests;
- all roles, memberships, grants, RLS flags/policies and SECURITY DEFINER functions;
- all cross-provider linkage edges;
- all secret/data redaction results;
- all gate closure claims.

These items are security-critical or have a small, explicitly enumerable universe.

### 8.2 Eligible sampling categories
Sampling may be considered only for large, repetitive, low-risk metadata sets such as:
- noncritical static file metadata after path-set digest verification;
- low-risk repeated descriptive labels;
- historical deployment metadata outside the active rollout window;
- large non-security catalog object attributes after the complete object set has been enumerated.

Sampling must not replace the complete inventory. It checks record interpretation/field correctness within an already complete enumerated set.

### 8.3 Deterministic sample selection
Seed sample selection from:
`SHA256(package_scope_digest || frozen_baseline_commit || coverage_id)`.

This makes the sample reproducible for the same scope/baseline. Do not use current time, process randomness or parser output ordering alone as a seed.

Record:
- population size;
- sample size;
- inclusion algorithm;
- seed digest;
- selected item IDs;
- reviewer;
- discrepancy count;
- confidence interpretation.

### 8.4 Statistical interpretation
For a large population and independent random sample, a rough zero-defect sample size can be estimated by:

[
n = \left\lceil \frac{\ln(1-C)}{\ln(1-p)} \right\rceil
]

Where:
- (C) is the desired probability of detecting at least one defect;
- (p) is the defect prevalence the sample is intended to detect.

Illustrative:
- to have about 95% probability of detecting a 5% defect rate, sample approximately 59 items;
- to have about 95% probability of detecting a 10% defect rate, sample approximately 29 items.

This approximation assumes a sufficiently large population and independent random sampling. For small finite populations, use a hypergeometric calculation. Sampling never proves zero defects and never replaces 100% review of critical evidence.

### 8.5 Reviewer independence
- Reviewer must not be the sole collector/author of the record.
- Reviewer checks source/provider identity, exact digest, claim mapping and limitations.
- For sampled records, reviewer selects/validates the sample using the recorded seed.
- Any sample defect expands review to 100% of the affected category.
- Any critical defect fails the package regardless of sample rate.

## 9. Finding closure matrix

| Finding | Required closure evidence | Gate impact |
|---|---|---|
| D01-REPO-001 main protection flag false | owner decision + active branch protection/ruleset evidence + bypass review | G3 |
| D01-REPO-002 credential scope unknown | separate read-only GitHub identity + exact permission attestation | G4 |
| D01-REPO-003 branch protection endpoint 403 | Administration read-only attestation or owner-supplied provider export | G3 |
| D01-CI-001 effective job token unknown | repository policy + run-specific permission evidence | G4/G5 |
| D01-CI-002 live benchmark path | owner decision on whether benchmark remains in scope + secret scope attestation; no dispatch in inventory | G5 |
| D01-RENDER-001 live service unknown | owner-confirmed workspace/service + linked repo/ref + deploy metadata | G0/G8 |
| D01-DB-001 migration state unknown | exact project + complete migration version/name/order reconciliation and separate source blob integrity | G6 |
| D01-DB-002 service-role exposure unknown | key-name/presence evidence + owner security attestation; no secret value | G4/G6 |
| D01-LINK-001 provider chain unproven | complete repo→service→deploy→Supabase linkage graph | G0/G6/G8 |
| D01-ACQ-001 current GitHub principal push=true | separate read-only collector permission manifest | G4 |
| D01-ACQ-002 branch protection read scope | isolated Administration read profile or sanitized export | G3 |
| D01-ACQ-003 Actions logs risk | metadata-only collection proof; no raw logs/artifacts | G5 |
| D01-ACQ-004 Render env secret read | key-name-only contract and linked-group completeness proof | G4 |
| D01-ACQ-005 Supabase broad read-only role | reject role; metadata-only role or sanitized exports | G6 |
| D01-ACQ-006 READ ONLY not confidentiality | privilege graph + query allowlist + negative permission test | G6 |
| D01-ACQ-007 account separation | owner-confirmed resource mapping for each provider | G0/G4 |

A finding may remain OPEN with an explicit blocker. It cannot be marked CLOSED without the listed closure evidence. A risk acceptance requires separate owner authorization and cannot bypass a critical confidentiality/permission gate.

## 10. G0–G15 closure checklist

| Gate | Closure evidence required |
|---|---|
| G0 Resource identity | exact repo/provider resource IDs, owner-confirmed workspace/project, cross-provider mapping |
| G1 Owner identity | authenticated owner identity/authority proof |
| G2 Scope | approved resource allowlist, prohibited operations and exact scope digest |
| G3 Branch policy | active protection/rulesets, bypass policy and enforcement evidence |
| G4 Permissions | all acquisition principals, exact scopes, expiries, no unintended write/secret access |
| G5 Isolation/resources | verifier isolation proof, bounded request/CPU/memory/disk/network and redaction tests |
| G6 Database | migration reconciliation, schema fingerprint, role/grant/RLS/function audit and no-row-data proof |
| G7 Action executor/fencing | separate executor design, idempotency/lease/fencing/recovery proofs; not part of this inventory |
| G8 Remote recovery | provider operation/deploy reconciliation and tested recovery evidence |
| G9 Evidence package | complete manifest, digest, DSSE verification, provenance and redaction |
| G10 Formal verification | model/checker inputs, assumptions, invariants and exhaustive result |
| G11 Independent review | signed reviewer receipt bound to exact package digest |
| G12 Owner approval | explicit authenticated approval bound to exact digest, action allowlist and expiry |
| G13 Fresh preflight | fresh provider anchors, credential scope, claim validity and approval revocation check |
| G14 Action execution | action-specific authorization and executor receipt; separate future phase |
| G15 Post-work acceptance | immutable after-state, tests, provider outcomes and independent acceptance |

This batch defines evidence needed for closure; it does not close any gate.

## 11. Coverage failure codes

- COV001 — expected source/resource universe undefined.
- COV002 — expected and observed cardinality mismatch.
- COV003 — pagination not complete.
- COV004 — permission-limited inventory presented as complete.
- COV005 — duplicate item ID or path.
- COV006 — missing source blob/digest.
- COV007 — provider resource identity ambiguous.
- COV008 — migration version/name/history mismatch or source blob digest conflict.
- COV009 — migration order/history incomplete.
- COV010 — catalog visibility insufficient.
- COV011 — RLS/grant/policy inventory incomplete.
- COV012 — environment group inventory missing.
- COV013 — cross-provider edge lacks endpoint evidence.
- COV014 — sample not reproducible.
- COV015 — sample discrepancy not expanded to full review.
- COV016 — critical evidence sampled instead of full census.
- COV017 — reviewer not independent.
- COV018 — finding closed without closure artifact.
- COV019 — gate closed with mandatory claim unresolved.
- COV020 — application/student row data included.

## 12. Acceptance criteria

- [ ] INV-01–INV-15 each have an expected universe and completeness proof.
- [ ] Expected counts/sets come from independent evidence, not collector output alone.
- [ ] Repository path-set, provider pagination and catalog visibility are proven.
- [ ] All migrations are reconciled by version/name/order; source file digests are verified separately and are not attributed to the provider history unless independently attested.
- [ ] All security-critical roles/grants/RLS/policies/functions are full-census reviewed.
- [ ] No application/student rows are read or retained.
- [ ] Sampling is deterministic and restricted to eligible low-risk categories.
- [ ] Sample defects trigger full review of affected category.
- [ ] Every D01 finding has explicit closure evidence and gate impact.
- [ ] G0–G15 closure requirements are enumerated.
- [ ] NOT_EVALUATED/PARTIAL/CONFLICT/STALE cannot be treated as COMPLETE.
- [ ] No provider collection or audit execution is performed in this batch.

## 13. Current state

- Documentation-only coverage, completeness and independent sampling protocol.
- No provider data collected, no sample selected, no database query, no benchmark or audit executed.
- No verifier/coverage implementation created.
- No credentials, secrets, source, branch, workflow, PR, database, merge or deployment changed.
- G1-A remains PENDING OWNER APPROVAL and NOT READY FOR IMPLEMENTATION.

## 14. Next batch

**Batch 538 — D-01 G1-A Owner Approval Record, Independent Reviewer Attestation and Authority-Boundary Protocol.**

- Define exact owner approval event fields and cryptographic binding to package digest, scope, action allowlist and expiry.
- Separate owner authority, repository admin authority, provider account owner, database owner and evidence reviewer.
- Define revocation, expiry, delegation and conflict-of-interest checks.
- Specify what "approve/allow/next" authorizes and what it does not.
- Documentation-only; no approval request, credential, provider access or action execution.
