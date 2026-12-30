# D-01 G1-A Full Readiness Dependency Graph, Critical-Path Closure and Owner Decision Package — Batch 544

**Document ID:** MINDLOOM-ARCH-549  
**Research batch:** 544  
**Status:** IN_RESEARCH / DRAFT — consolidated readiness and decision package; no approval request or provider action  
**Frozen application baseline:** `main` = `9fc8cbb210a758fcd88481487e007f64ad81f6ac`  
**Parent:** Documents 530–548  
**Current state:** G1-A PENDING OWNER APPROVAL; NOT READY FOR IMPLEMENTATION

---

## 1. Executive result

Batches 530–543 define the D-01 evidence inventory, least-privilege collection, schema, claim registry, temporal coherence, state machine, resource budgets, coverage, approval, execution, recovery and independent verification protocols.

This batch consolidates them into one dependency graph and identifies the true critical path.

**Current conclusion:** MindLoom's repository baseline is observable, but the connected GitHub principal is not a least-privilege read-only collector; branch protection detail is inaccessible through the current connector path; live Render workspace/service and Supabase project/database state have not been inspected. The evidence package and independent review do not exist. Therefore G1-A is not ready for implementation or production action.

The next meaningful milestone is not code. It is owner-confirmed resource identity and an approved, minimal read-only evidence acquisition path. Any source implementation, database migration, provider configuration, merge or deployment remains a later and separately approved stage.

## 2. Consolidated D-01 scope

D-01 covers:
- repository identity and source baseline;
- GitHub branch protection, rulesets, credential and Actions policy;
- Render workspace, service, environment key names, deploy state and repository linkage;
- Supabase project identity, migration history, schema, RLS, roles, grants and runtime connection state;
- cross-provider relationships;
- evidence provenance, schema, digests, signatures and claim semantics;
- freshness, snapshot coherence, pagination, completeness and review;
- action authorization, executor isolation, failure recovery and post-action acceptance.

D-01 does not itself implement a production executor, change a provider, run a migration, modify source code or authorize deployment.

## 3. Dependency graph

### 3.1 Core dependency chain

`Owner authority/resource identity`
→ `G0 target identity`
→ `G1 authority and G2 scope`
→ `G4 minimal read credentials`
→ `INV-01–INV-15 collection`
→ `G5 isolation/resource constraints`
→ `G6 database security/migration evidence`
→ `E0–E6 evidence package`
→ `claim entailment + temporal coherence + completeness`
→ `G9 package integrity`
→ `G11 independent review`
→ `G12 exact owner approval (only for a separately scoped action)`
→ `G13 fresh preflight`
→ `G14 action execution`
→ `G15 post-work acceptance`.

### 3.2 Provider workstreams

**GitHub**
- repo ID/default branch/main SHA/tree;
- branch protection/rulesets;
- read-only collector permission manifest;
- workflow token policy and run metadata;
- source tree and path-set digest.

**Render**
- owner-confirmed workspace;
- service ID and linked repo/ref;
- deploy history and live-serving commit;
- direct environment key names and linked environment groups;
- service config and health evidence.

**Supabase**
- owner-confirmed project ref/environment;
- migration history version/name/order and separate source blob digests;
- schema/catalog fingerprint;
- roles, memberships, grants, RLS/policies/functions;
- connection pool mode, backups and recovery metadata.

The workstreams are logically separable, but package closure requires a coherent cross-provider timeline and exact linkage evidence. Global collection concurrency remains one request at a time under Batch 536.

### 3.3 Critical path versus parallel work

Critical path:
1. owner identifies exact GitHub/Render/Supabase resource IDs and authority domains;
2. separate least-privilege credentials or sanitized exports are approved;
3. GitHub/Render/Supabase evidence is collected under a frozen scope;
4. before/after anchors and pagination completeness are verified;
5. migration/schema/role evidence is reconciled;
6. claim registry and contradiction rules evaluate the evidence;
7. evidence package is canonicalized, signed and independently reviewed;
8. unresolved critical findings are closed or the package remains PARTIAL.

Parallelizable planning tasks:
- GitHub endpoint permission mapping;
- Render environment-group evidence contract;
- Supabase schema-only export/query design;
- verifier schema and redaction policy;
- reviewer assignment and trust-root design.

Parallelizable planning does not imply parallel provider requests; the current collector budget remains serial.

## 4. Current observed baseline and unresolved facts

| Area | Observed | Not established | Status |
|---|---|---|---|
| GitHub repository | public repo, default branch main, commit `9fc8cbb210a758fcd88481487e007f64ad81f6ac`, tree `a14be715cb0614d1564bf00812a373df8ab0809e` | owner identity, exact token/app scopes | PARTIAL |
| Branch policy | branch metadata `protected=false`; accessible rulesets response empty | detailed branch protection (403), organization-level rules/policy | OPEN |
| Connected GitHub principal | connector metadata shows push=true | full effective permission manifest and token scopes | CRITICAL OPEN |
| Actions | two workflow files inspected; narrow YAML permission blocks | effective run token scopes and repo defaults | PARTIAL |
| Render | `render.yaml` declares Free service and Supabase/Groq env key names | live workspace, service ID, linked repo, deploy commit, env groups/values | NOT EVALUATED |
| Supabase | ten migration files in pinned source; project ref declared in source | live project identity, applied history, schema/RLS/roles/connection state | NOT EVALUATED |
| Cross-provider | source config declares expected links | provider-attested repo→service→deploy→DB chain | NOT EVALUATED |
| Evidence package | schemas/claims/protocols documented | actual evidence records, canonical package, signatures | NOT STARTED |
| Independent review | acceptance protocol documented | reviewer and signed acceptance | NOT STARTED |
| G12 approval | approval model documented | exact action/package approval | ABSENT |

### 4.1 Critical finding set
- D01-REPO-001: main branch metadata reports unprotected.
- D01-REPO-002: exact GitHub credential permissions not attested.
- D01-REPO-003: detailed branch protection endpoint returned 403.
- D01-CI-001: effective workflow job token permissions not measured.
- D01-CI-002: manual live Groq benchmark path exists; no dispatch occurred.
- D01-RENDER-001: live Render service/workspace linkage unknown.
- D01-DB-001: production migration state unknown.
- D01-DB-002: service-role key exposure/rotation status unknown; no value accessed.
- D01-LINK-001: cross-provider deployment chain unproven.
- D01-ACQ-001: current GitHub principal has connector-visible push permission.
- D01-ACQ-004: Render environment secret-value permission must remain excluded.
- D01-ACQ-005/006: broad Supabase read-only role and READ ONLY transaction are insufficient to guarantee no row-data access.

## 5. Gate readiness matrix

| Gate | Current status | Hard blocker | Evidence needed to close |
|---|---|---|---|
| G0 resource identity | PARTIAL | Render/Supabase target resources not confirmed | owner-confirmed IDs + provider metadata |
| G1 owner identity | OPEN | authority not independently attested | authenticated owner/authority record |
| G2 scope | DESIGN ONLY | exact provider resource allowlist not signed | scope digest + prohibited action list |
| G3 branch policy | OPEN | main protected=false; detail endpoint 403 | active protection/ruleset evidence and owner decision |
| G4 permissions | CRITICAL OPEN | GitHub push principal; Render/Supabase credential scopes unknown | separate scoped identities and permission manifests |
| G5 isolation/resources | DESIGN ONLY | no verifier/collector implementation or measured limits | isolated test receipt, redaction and resource evidence |
| G6 database | CRITICAL OPEN | live Supabase state unknown | project identity, migrations, schema, roles/RLS/grants |
| G7 executor/fencing | DESIGN ONLY | no executor or fencing proof | separate future action-executor evidence |
| G8 remote recovery | DESIGN ONLY | no sandbox recovery tests | provider-specific failure-injection receipts |
| G9 evidence package | NOT STARTED | no actual provider evidence package | canonical manifest, digests, signatures, completeness |
| G10 formal verification | NOT STARTED | no model/verification receipt | formal model and independent verification |
| G11 independent review | NOT STARTED | no reviewer/package | signed reviewer acceptance |
| G12 owner approval | ABSENT | no digest-bound action approval | exact authenticated approval record |
| G13 fresh preflight | NOT STARTED | no approved action envelope | fresh anchors/credentials/approval |
| G14 action execution | NOT AUTHORIZED | no approved action | exact one-time action envelope |
| G15 post-work acceptance | NOT STARTED | no action receipt | independent after-state evidence |

## 6. Readiness stages and what they authorize

### Stage A — Documentation readiness
Current state: documentation work may continue on the approved architecture branch.

Permitted:
- research;
- read-only public/source documentation inspection;
- architecture document creation/update;
- README/master-plan updates.

Not permitted:
- application source changes;
- new credentials;
- provider resource selection;
- database access;
- workflow dispatch;
- PR merge or deployment.

### Stage B — Read-only evidence acquisition readiness
Requires:
- G0 target identity confirmed;
- G1 authority verified for each provider;
- G2 exact read-only scope approved;
- G4 read-only credential/export path attested;
- G5 collection and redaction safeguards ready.

Stage B authorizes only the exact read endpoints/resources. It does not authorize secret values, application/student rows, source writes or any provider mutation.

### Stage C — Implementation readiness
Requires:
- all relevant source/architecture contracts accepted;
- evidence package and claim registry complete;
- G3 branch policy resolved;
- G4 least-privilege implementation credentials;
- G5 verifier/build/test isolation;
- G6 DB compatibility/security evidence;
- G9 package integrity;
- G11 independent review;
- exact S4/S5 approval where code/database changes are intended.

### Stage D — Production action readiness
Requires:
- all applicable G0–G13 gates;
- exact R5/R6 action envelope;
- owner/provider/DB approvals;
- two-person review;
- recovery/rollback evidence;
- fresh preflight;
- one-time action authorization.

G14/G15 remain separate execution and post-acceptance gates.

## 7. Owner decision package — informational, not an approval request

The current owner decision required before any live provider inventory is:

**Confirm the intended resource identities and authority domains.**
- GitHub repository: `boni321th-cyber/MindLoom-user`, main baseline above.
- Render: exact intended workspace and service are not yet selected.
- Supabase: exact intended project ref/environment must be confirmed against the source-declared ref.
- Database: confirm whether the owner will provide sanitized exports or separately authorize a metadata-only DB role.

**Confirm the read-only evidence path.**
- GitHub: separate read-only collector identity; current connector-visible push permission is not acceptable for a least-privilege acquisition identity.
- Render: one confirmed workspace, service/deploy metadata, key-name-only inventory; no secret values.
- Supabase: sanitized migration/schema/security exports preferred; no broad read-only role that bypasses RLS or reads all tables.

**Confirm exclusions.**
- no production SQL/migration;
- no Render deploy/rollback/config change;
- no GitHub branch/permission/PR/merge change;
- no workflow dispatch/benchmark;
- no secret value or student/application row access.

This section is a prepared decision brief only. It does not ask the owner to approve an action and does not record any approval.

## 8. Required closure sequence

1. Resolve G0/G1/G2 target and authority.
2. Resolve G3 branch policy and access limitations.
3. Establish G4 read-only credential/export path.
4. Validate G5 isolation, resource and redaction controls.
5. Acquire INV-01–INV-15 evidence under a new package ID.
6. Reconcile G6 migration/schema/RLS/role state.
7. Validate E0–E6 claim entailment and temporal coherence.
8. Complete G9 package digest/signature/provenance.
9. Close D01 findings only with exact closure artifacts.
10. Obtain G11 independent reviewer acceptance.
11. If and only if later implementation/action is requested, prepare a separate S4–S9 approval package and G12/G13 preflight.

No gate is closed by this roadmap itself.

## 9. Definition of D-01 evidence readiness

D-01 evidence readiness is achieved only when:
- all approved resource IDs are confirmed;
- all required evidence items have complete provenance and coverage;
- no critical item is NOT_EVALUATED, PARTIAL, STALE, CONFLICT or FAILED;
- migration history version/name/order and live schema are reconciled; source blob digests are independently verified against the frozen Git baseline.
- no prohibited secret or student data is present;
- cross-provider linkage is directly evidenced;
- canonical manifest, digests and signatures verify;
- independent reviewer accepts the exact package digest;
- all critical findings have closure artifacts.

Evidence readiness is not implementation readiness and is not deployment authorization.

## 10. Final D-01 blocker summary

**Critical blockers**
1. No independently attested owner/resource authority across all provider domains.
2. Current GitHub connector-visible principal has push permission; no separate read-only collector identity attested.
3. Main branch policy is unresolved and branch metadata reports `protected=false`.
4. Live Render workspace/service/deployment is not identified.
5. Live Supabase project/migration/schema/RLS/role state is not identified.
6. No complete cross-provider linkage evidence.
7. No canonical evidence package or independent reviewer receipt.

**High blockers**
- effective Actions job token scope unknown;
- Render linked environment-group names and secret-value boundary not inspected;
- no measured collector/verifier resource isolation;
- no provider sandbox failure-injection receipts;
- no formal verification package.

## 11. Acceptance criteria

- [ ] All D01 findings and INV-01–INV-15 are represented in the dependency graph.
- [ ] G0–G15 statuses are current and evidence-backed.
- [ ] Provider workstreams have exact identity, authority and least-privilege dependencies.
- [ ] Critical path is distinguished from parallel planning.
- [ ] Documentation readiness, evidence acquisition, implementation and production action are separate stages.
- [ ] Owner decision brief does not request or imply approval.
- [ ] No unresolved critical finding is marked closed.
- [ ] No source, credential, provider, database, workflow, PR, merge or deployment action occurs.

## 12. Current state

- Documentation-only D-01 readiness consolidation and owner decision brief.
- No approval requested or recorded.
- No Render workspace/service or Supabase project/database accessed.
- No GitHub token/secret inspected; no workflow dispatched.
- No credential, source code, tests, branch policy, PR, merge, database or deployment changed.
- G1-A remains PENDING OWNER APPROVAL and NOT READY FOR IMPLEMENTATION.

## 13. Next batch

**Batch 545 — D-01 G1-A Architecture Consistency Audit, Cross-Document Contradiction Register and Design-Freeze Criteria.**

- Audit all D-01 documents 530–544 for contradictory terms, duplicated controls, inconsistent gates, IDs, thresholds and status claims.
- Build a cross-document traceability matrix from findings/claims/inventory to acceptance criteria.
- Identify unresolved design choices and distinguish blocking from nonblocking.
- Define design-freeze criteria before any implementation.
- Documentation-only; no implementation, provider access or approval request.
