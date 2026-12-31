# D-01 G1-A Claim Registry Consistency Audit, Gate Coverage and Contradiction/Freshness Rule Validation — Batch 559

**Document ID:** MINDLOOM-ARCH-564  
**Research batch:** 559  
**Status:** IN_RESEARCH / DRAFT — cross-document consistency audit; no registry/verifier implementation  
**Frozen application baseline:** main = 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Parent:** Documents 535–563  
**Current state:** D-01 NOT DESIGN-FROZEN; G1-A PENDING OWNER APPROVAL; NOT READY FOR IMPLEMENTATION

---

## 1. Executive result

This audit reconciles the 54 finite claims and G0–G15 gates against:
- Batch 553 provider EvidenceRecord/ControlArtifact partitions;
- Batch 554 common field/status/authority contract;
- Batch 555 provider field and export mappings;
- Batch 556 pagination/snapshot/publication protocol;
- Batch 557 snapshot identity, freshness and contradiction model;
- Batch 558 claim-specific evidence/freshness/gate matrix;
- earlier D-01 claims, evidence classes, provider permission boundaries and readiness graph.

**Result: the claim registry is not yet internally consistent enough to freeze or implement.** Most core provider claims are traceable, but several gate dependencies conflate owner identity with action approval, omit required claim families, or overstate what the current provider surface can establish.

This audit also identifies and corrects a material Render inconsistency in Documents 560 and 561: group metadata can be enumerated without values, but no verified key-name-only environment-group variable endpoint exists in the current connector/API evidence. Group key names must come from an owner-sanitized export or remain PARTIAL.

No application code, claim registry, schema, verifier, tests, credentials, provider resources or database were changed.

## 2. Registry inventory and coverage

The finite claim inventory currently contains:

| Family | Existing IDs | Count | Primary evidence domain |
|---|---|---:|---|
| REP | REP-001–REP-010 | 10 | GitHub repository/source/policy |
| CI | CI-001–CI-008 | 8 | GitHub Actions |
| RND | RND-001–RND-010 | 10 | Render service/deploy/environment |
| DB | DB-001–DB-012 | 12 | Supabase/database |
| LINK | LINK-001–LINK-006 | 6 | Cross-provider identity/coherence |
| EVI | EVI-001–EVI-008 | 8 | Package integrity/authority/review |
| **Total** |  | **54** |  |

The 54 count is correct for the current declared ranges. It is not evidence that all gate requirements are covered.

### 2.1 Record-type coverage

| EvidenceRecord type | Claim coverage | Audit result |
|---|---|---|
| REPOSITORY | REP-001–006, source support for REP-007–010 | Covered; policy fields need separate record type |
| GITHUB_POLICY | REP-007/008/010 | Covered; permission and bypass visibility remain explicit |
| GITHUB_CI | CI-002–008 | Covered; CI-003 requires provider-attested effective permission evidence |
| RENDER_WORKSPACE | RND-002, target identity | Covered |
| RENDER_SERVICE | RND-003, RND-010, LINK-001/003 | Covered except service permission attestation claim gap |
| RENDER_DEPLOY | RND-004/005, LINK-002 | Covered; runtime serving revision still needs independent confirmation |
| RENDER_ENV_NAMES | RND-006/007/008 | Direct inventory covered; group key names require owner export or PARTIAL |
| SUPABASE_PROJECT | DB-002, LINK-003 | Covered |
| SUPABASE_MIGRATIONS | DB-004, LINK-004 | Covered with endpoint/CLI source distinction; no remote SQL checksum |
| SUPABASE_CATALOG | DB-005/010 | Covered for declared metadata projection |
| SUPABASE_SECURITY | DB-006–009/011 | Covered conceptually; effective privilege/no-row proof needs exact role scope |
| LINKAGE | LINK-001–006 | Covered; some claims need narrower proposition and time coherence |

ControlArtifact types have fields and conditions in Batch 554 but not all have a one-to-one claim or gate mapping. In particular, OWNER_CONFIRMATION, ACTION_PLAN, PREFLIGHT_RECEIPT, ACTION_RECEIPT and RECOVERY_RECEIPT must be explicitly represented in gate prerequisites rather than treated as generic provenance references.

## 3. Critical consistency findings

### CC001 — G0/G1/G2 owner authority and resource identity are circularly coupled

**Evidence**
- G0 currently requires REP-001–004, RND-002, DB-002 and LINK-006.
- LINK-006 requires owner-confirmed resource mapping plus independent identity review (E3/E6).
- G1 currently maps to EVI-006 signer/owner identity proof.
- EVI-006 is defined as explicit owner approval of the exact action scope/package/baseline and expiry.
- G2 currently includes owner approval, while G12 separately represents exact owner action approval.

**Problem**
The same action-approval event is being used to establish owner identity/scope before G12. This creates a circular gate dependency and incorrectly makes action approval a prerequisite for basic resource identity.

**Proposed correction**
- G0: provider immutable resource IDs + OWNER_CONFIRMATION artifact that binds owner-intended targets; no action approval.
- G1: a distinct authenticated owner identity/authority-binding claim or OWNER_CONFIRMATION subtype, independent of a mutation approval.
- G2: exact read/evidence scope and prohibited-operation allowlist, approved as a scope artifact; it must not require G12 action approval.
- G12: EVI-006 remains the action-specific, digest-bound OWNER_APPROVAL.
- LINK-006 must reference G0 identity + G1 owner authority evidence, not G12.

**Disposition:** BLOCKING. Add a separate owner-identity claim/artifact type (candidate EVI-009 or a dedicated OWNER_IDENTITY claim family) and revise the gate graph before freeze.

### CC002 — G5 verifier isolation incorrectly includes action approval EVI-006

**Evidence**
G5 maps EVI-001–008 plus runtime sandbox evidence. EVI-006 is owner approval of an exact action scope/package.

**Problem**
Verifier isolation/resource readiness should not depend on a production mutation approval. This can make a verifier unable to validate an evidence package until an unrelated action is approved.

**Proposed correction**
G5 should require:
- verifier build/toolchain and sandbox receipt;
- resource budget and network/file/secret isolation evidence;
- EVI-001/002/003 integrity/canonicalization/signature checks as applicable;
- EVI-007 redaction receipt;
- EVI-008 no-mutation audit evidence where the acquisition claim requires it.

EVI-006 belongs to G12 and point-of-use G13 only.

**Disposition:** BLOCKING gate dependency correction.

### CC003 — G4 lacks an explicit Render credential-permission claim

**Evidence**
G4 references REP-009, CI-002/003, Render permission evidence and DB-007/008. The finite RND-001–010 list has no claim whose proposition is the exact Render API principal/key scope.

**Problem**
A gate cannot be machine-evaluated against an unregistered generic phrase "Render permission evidence". This is a claim registry coverage gap.

**Proposed correction**
Add a candidate RND-011 or provider-neutral PERM claim:
- exact principal/key identity class and owner scope;
- endpoint/resource scope and read/write permission manifest;
- issued/observed time, expiry and revocation;
- no token value or secret material;
- independent source/owner attestation.

It must distinguish permission to read service metadata, direct environment key names, group metadata and secret values. The last permission is excluded from this acquisition.

**Disposition:** BLOCKING for G4 completeness.

### CC004 — G8 remote recovery claim set is incomplete for Supabase/database recovery

**Evidence**
G8 maps RND-004/005, CI-004/005 and provider outcome/reconciliation claims. The database family DB-004–012 is not explicitly required by the G8 row, despite D-01 scope including database migration/recovery.

**Problem**
The current mapping can close G8 without proving the state of the Supabase migration history, schema or recovery after a database action.

**Proposed correction**
Define recovery claims/receipts for each provider domain:
- GitHub ref/tree/source recovery;
- Render deploy/live-state recovery;
- Supabase migration/catalog/security recovery;
- action receipt + recovery receipt + independent after-state verification.

Add a dedicated REC claim family or explicit DB recovery claims. G8 prerequisites must be action-scope dependent: if no database action was authorized, DB recovery is not applicable; if a database action occurred, DB recovery evidence is mandatory.

**Disposition:** BLOCKING for complete D-01 recovery gate coverage.

### CC005 — G10 formal verification has no finite claim IDs

**Evidence**
G10 references model input/output digests and an exhaustive verification receipt, but no existing claim family defines the proposition, minimum evidence class, scope, limitations or verifier identity.

**Problem**
The gate depends on free-form evidence semantics, so "formal verification complete" cannot be evaluated consistently.

**Proposed correction**
Add a formal verification claim/artifact family with:
- model/specification digest;
- property set and assumptions;
- model checker/tool/version/build digest;
- input/state-space bounds;
- result and counterexample set digest;
- independent reproduction or reviewer receipt;
- explicit proof scope and non-proven properties.

Do not use a generic EVI-001 digest receipt as proof that a model was correct or exhaustive.

**Disposition:** BLOCKING for G10 closure.

### CC006 — Render group key-name acquisition was overstated in Batch 555/556

**Evidence**
- Batch 546/547 established that Render group metadata can be listed safely, but current evidence did not establish a key-name-only group-variable API. Group variable endpoints may expose values and secret-file contents.
- Batch 555 initially described a linked environment-group variable endpoint and separate group-key pagination.
- Batch 556 initially described linked group key-name pagination receipts.

**Correction applied**
Documents 560 and 561 have been updated:
- direct service key names use the verified direct service endpoint;
- environment-group metadata has its own safe metadata pagination;
- group key names require an owner-sanitized export with key names/presence/secret booleans only;
- owner export receives an EXPORT_ATTESTATION receipt, not an API cursor receipt;
- if not supplied, RND-007 remains PARTIAL/NOT_VISIBLE.

**Disposition:** CORRECTED IN DOCUMENTATION; provider evidence still required. No secret-value permission escalation.

### CC007 — Supabase Management API migration history and CLI migration history are conflated

**Evidence**
- The documented Management API migration-history endpoint returns version and name; it does not establish applied_at or remote SQL checksum.
- Earlier Batch 545 notes the Supabase CLI can compare migration version/name/timestamp metadata.
- These are distinct acquisition methods and response contracts.

**Problem**
A generic SUPABASE_MIGRATIONS record may accidentally imply that Management API responses contain CLI-only timestamp data, or that a source Git blob digest is a provider-applied SQL checksum.

**Proposed correction**
Add method-specific provenance:
- MANAGEMENT_API_HISTORY: project ref + version/name + response digest + observed_at; no applied_at unless endpoint explicitly returns it.
- CLI_HISTORY: exact CLI version/command, local migration metadata, provider history fields and comparison output; timestamp semantics must be documented for the exact CLI version.
- SOURCE_GIT: migration file path/version/name/blob ID/raw SHA-256.
- LIVE_CATALOG: schema fingerprint/query-set digest.

No cross-method field is merged without a provenance edge. No remote SQL checksum is inferred.

**Disposition:** BLOCKING schema/method provenance refinement.

### CC008 — Record-level status and field-level availability duplicate concepts

**Evidence**
Batch 554 proposes record statuses COMPLETE, PARTIAL, NOT_EVALUATED, NOT_RETURNED, NOT_VISIBLE, REDACTED, CONFLICT, STALE and FAILED, while also proposing field availability values PRESENT, EMPTY, NOT_RETURNED, NOT_VISIBLE, NOT_APPLICABLE, REDACTED and NOT_EVALUATED.

**Problem**
NOT_RETURNED/NOT_VISIBLE/REDACTED are primarily field-level states. If they are also record-level statuses, a record containing 20 fields with one hidden field cannot express both its overall PARTIAL status and the exact field-level visibility state cleanly.

**Proposed correction**
- Record acquisition status: COMPLETE, PARTIAL, NOT_EVALUATED, CONFLICT, STALE, FAILED.
- Field availability: PRESENT, EMPTY, NOT_RETURNED, NOT_VISIBLE, NOT_APPLICABLE, REDACTED, NOT_EVALUATED.
- Claim evaluation status remains the Batch 533 claim state machine.
- Package decision remains COMPLETE/PARTIAL/REJECTED.

Keep the three layers independent.

**Disposition:** BLOCKING before schema authoring.

### CC009 — DB-008 proposition is broader than its testable scope

**Evidence**
DB-008 says the audit role cannot read application/student rows and requires a privilege graph plus negative permission tests.

**Problem**
A negative test on one table does not prove inability to read every application/student table. A read-only transaction does not establish confidentiality. A role may inherit privileges through membership, ownership, PUBLIC grants, SECURITY DEFINER functions or BYPASSRLS.

**Proposed correction**
Narrow DB-008 to an exact role + project + environment + enumerated protected relation set, and require:
- role membership/attribute closure;
- effective grants and ownership;
- PUBLIC and inherited privileges;
- RLS bypass attributes;
- view/function execution paths within scope;
- exhaustive relation inventory;
- negative read tests for every protected relation under the exact role;
- no use of built-in Supabase supabase_read_only_user for this policy.

A universal "cannot read any student data" claim requires a complete protected-data inventory and a broader proof; otherwise use PARTIALLY_SUPPORTED.

**Disposition:** BLOCKING for DB-008 acceptance criteria.

### CC010 — LINK-004 proposition may overstate migration equivalence

**Evidence**
LINK-004 states that live Supabase migration state corresponds to the frozen source migration set, using project identity, migration history and source digests. Provider history may expose only version/name; no remote SQL checksum is available.

**Problem**
Matching migration version/name plus a schema fingerprint cannot prove byte-for-byte equality of SQL applied remotely. Manual DDL, altered historical migration contents or failed/partial migration execution can produce divergence.

**Proposed correction**
Narrow the proposition to:
"The provider-reported migration version/name inventory matches the expected source migration inventory for the selected project, and the observed live schema fingerprint matches the approved metadata projection."

Explicitly state:
- this does not prove remote applied SQL bytes equal local migration files;
- the schema fingerprint covers only the versioned catalog projection;
- manual DDL/behavioral equivalence remains outside the claim unless separately tested.

**Disposition:** BLOCKING proposition refinement.

### CC011 — EVI-008 no-mutation claim has an unresolved audit-coverage prerequisite

**Evidence**
EVI-008 requires complete action/audit coverage and a signed reviewer receipt.

**Problem**
No single provider audit surface necessarily covers every action taken through every connected app, connector, CLI, UI or owner identity. Absence of an event in one provider log cannot establish global no-mutation.

**Proposed correction**
Scope the proposition to a named acquisition actor/tool set and interval. Require:
- complete collector tool-call/action receipt inventory;
- provider audit event coverage for the exact identities and resource domains where available;
- explicit coverage gaps;
- reviewer attestation that the claim is bounded to the audited surfaces.

Do not claim "no mutation anywhere" unless every action surface is covered.

**Disposition:** BLOCKING scope refinement; broad global claim remains NOT_EVALUATED.

### CC012 — G0/G1/G2 gate order needs a non-circular dependency graph

**Evidence**
The current gate table makes G0 depend on LINK-006 owner-confirmed mapping; G1 depends on EVI-006 owner approval; G2 depends on owner approval; G12 also depends on EVI-006.

**Problem**
Resource identity, owner identity, evidence scope and action authorization are separate prerequisites. The current dependency order may require action approval before it can establish the scope to be approved.

**Proposed correction**
Use this sequence:
1. G0: provider immutable target IDs observed (no mutation).
2. G1: owner identity/authority is authenticated for the relevant account/resource domain.
3. G2: exact evidence-acquisition scope and exclusions are confirmed.
4. G4: least-privilege read-only permissions are attested.
5. G5/G6/G9/G11: evidence, security and review gates.
6. G12: separate action-specific approval after exact action plan and package digest exist.
7. G13: fresh preflight and approval revocation check.
8. G14/G15: execution and independent post-work acceptance.

This ordering is proposed and requires owner approval; it does not authorize provider reads or actions.

**Disposition:** BLOCKING gate graph correction.

## 4. Freshness and contradiction consistency audit

| Rule | Existing source | Consistency result | Required action |
|---|---|---|---|
| Immutable Git artifact has no TTL | Batches 533/534/557/558 | CONSISTENT | retain F0 |
| Main ref preflight ≤60 sec | Batches 533/534/558 | CONSISTENT as unapproved proposal | keep point-of-use re-read |
| Credential permission ≤5 min | Batches 533/558 | CONSISTENT as unapproved proposal | recheck revocation at action |
| Mutable service/deploy ≤5 min | Batches 533/557/558 | CONSISTENT as unapproved proposal | re-read before action |
| DB project/schema/migration ≤15 min | Batches 533/558 | CONSISTENT as unapproved proposal | catalog/migration anchors separate |
| Freshness class alone sets TTL | Batches 557/558 | NOT PERMITTED | claim policy must set numeric bound |
| ETag proves global snapshot | Batches 556/557 | PROHIBITED | 304 is representation-scoped only |
| latest observation always wins | Batches 557/558 | PROHIBITED | reconcile identity/scope/time/authority first |
| NOT_RETURNED/NOT_VISIBLE as record and field states | Batch 554 | AMBIGUOUS | apply CC008 separation |
| Supabase migration version/name equals SQL checksum | Batches 545/555/557 | PROHIBITED | preserve method-specific provenance |

No TTL proposal is measured. The values remain candidate policy settings and cannot be used as guarantees in the owner decision package.

## 5. Gate coverage audit

| Gate | Current coverage | Main gap | Freeze status |
|---|---|---|---|
| G0 | REP-001–004, RND-002, DB-002, LINK-006 | LINK-006 depends on owner confirmation; separate target identity from owner authority | BLOCKED |
| G1 | EVI-006 | action approval conflated with identity proof | BLOCKED |
| G2 | scope manifest + owner approval | action approval dependency circular | BLOCKED |
| G3 | REP-007/008/010 | branch policy permissions/visibility | OPEN pending provider evidence |
| G4 | REP-009, CI-002/003, DB-007/008 | missing explicit Render permission claim | BLOCKED |
| G5 | EVI-001–008 + sandbox | includes unrelated EVI-006 action approval; resource receipt claim not registered | BLOCKED |
| G6 | DB-004–012 | DB-008 scope too broad; role and visibility proof | BLOCKED |
| G7 | EVI-006 + executor fencing | action-specific executor claims/receipts need typed contract | BLOCKED |
| G8 | RND-004/005, CI-004/005 | Supabase/database recovery branch missing | BLOCKED |
| G9 | EVI-001–005, EVI-007 + provenance | reviewer identity/authorization overlap with G11; package integrity vs acceptance should be separated | REVIEW |
| G10 | model/input/output digests | no finite formal-verification claim/receipt contract | BLOCKED |
| G11 | EVI-004/005 + package digest | reviewer independence and trust policy remain open | OPEN |
| G12 | EVI-006 | owner identity/authority and approval authentication unresolved | OPEN |
| G13 | fresh REP/RND/DB/permission claims + approval validity | exact point-of-use check set needs action-type profile | BLOCKED |
| G14 | G12 + G13 + action plan | typed action scope and executor receipt still draft | BLOCKED |
| G15 | new source/provider/test evidence + independent review | provider-specific recovery/postcondition coverage | BLOCKED |

### 5.1 Proposed gate dependency graph

G0 target identity → G1 authenticated owner identity/authority → G2 evidence scope/exclusions → G4 read-only permission attestation → G5 collector/verifier isolation and G6 database evidence → G9 package integrity → G11 independent review.

G12 exact action approval is a separate downstream branch, created only after the intended action plan and exact package digest exist. G13 fresh preflight depends on G12 plus current provider/resource/permission anchors. G14 action execution depends on G13. G15 post-work acceptance depends on new independent after-state evidence.

G3 branch policy, G6 database security, G7 executor fencing, G8 recovery and G10 formal verification remain parallel prerequisite gates where their scope applies. A gate is not closed by an unrelated gate's evidence.

## 6. Corrective action register

| ID | Correction | Affected documents | Status |
|---|---|---|---|
| CA-001 | Correct Render group-key visibility and receipt type | 560, 561, 563, README/master plan | DOCS 560/561 corrected; 563 aligned; summarize in this batch |
| CA-002 | Separate record status from field availability | 559, 563, future schema design | PROPOSED; not implemented |
| CA-003 | Split owner identity from action approval | 538, 549, 563, 564 | BLOCKING design correction |
| CA-004 | Remove EVI-006 from G5; keep it in G12/G13 | 538, 549, 563, 564 | BLOCKING design correction |
| CA-005 | Add explicit Render permission claim/artifact | 538, 549, 563, 564 | CLAIM GAP |
| CA-006 | Add DB recovery prerequisites to G8 when DB action is in scope | 538, 549, 563, 564 | CLAIM/GATE GAP |
| CA-007 | Add formal verification claim/receipt for G10 | 538, 549, 563, 564 | CLAIM GAP |
| CA-008 | Split Supabase Management API vs CLI migration history methods | 551, 552, 560, 563, 564 | METHOD CONTRACT REQUIRED |
| CA-009 | Narrow DB-008 to exact role/resource set and exhaustive effective privilege proof | 538, 551, 563, 564 | BLOCKING proposition refinement |
| CA-010 | Narrow LINK-004 to version/name + approved catalog projection; no remote SQL equality | 538, 550, 560, 563, 564 | BLOCKING proposition refinement |
| CA-011 | Bound EVI-008 no-mutation claim to audited identities/surfaces/interval | 538, 549, 563, 564 | BLOCKING scope refinement |
| CA-012 | Split package integrity, reviewer acceptance and owner approval gate semantics | 538, 549, 563, 564 | BLOCKING gate correction |

No corrective action above authorizes implementation. The affected source documents remain historical design drafts until the owner accepts the revised claim/gate model.

## 7. Acceptance requirements before D-01 design freeze

- [ ] Every claim has one narrow proposition, exact resource scope, evidence class, source method, freshness policy and contradiction group.
- [ ] Every record type has at least one explicit claim use or is documented as diagnostic-only.
- [ ] Every gate has a non-circular prerequisite graph and explicit terminal outcomes.
- [ ] Owner identity, owner confirmation, owner action approval and reviewer attestation are separate types and claims.
- [ ] Render group key names are owner-sanitized or remain PARTIAL.
- [ ] Supabase migration history methods distinguish Management API, CLI, Git source and live catalog evidence.
- [ ] DB-008 is bounded to an exhaustive protected relation set and exact role privilege graph.
- [ ] LINK-004 does not claim remote SQL byte equivalence.
- [ ] G8 covers database recovery when a database action is in scope.
- [ ] G10 has a finite model-verification receipt/claim contract.
- [ ] EVI-008 has explicit audit-surface coverage and does not claim global no-mutation without evidence.
- [ ] Record status, field availability, claim status and package decision are distinct.
- [ ] TTL values are owner/security approved and measured, or remain visibly provisional.
- [ ] All CC/CA items are resolved or formally accepted as nonblocking by the owner.
- [ ] Independent reviewer signs the exact final design/claim registry digest.

## 8. Current state and change boundary

- Documentation-only consistency audit and corrective action register.
- Corrected Documents 560 and 561 to remove the unsupported Render group key-name API/pagination claim.
- No machine-readable claim registry, schema, verifier, gate engine or provider collector created.
- No GitHub, Render or Supabase resource queried; no credential, environment value, database role, migration, application row or secret accessed.
- No source, dependency, test, fixture, workflow, branch protection, PR, merge, database, provider configuration or deployment changed.
- D-01 remains NOT DESIGN-FROZEN; G1-A remains PENDING OWNER APPROVAL and NOT READY FOR IMPLEMENTATION.

## 9. Research references

- D-01 Batch 533 claim registry: architecture/538-d01-g1a-evidence-claim-registry-entailment-contradiction-rules-batch533.md
- D-01 Batch 534 temporal consistency: architecture/539-d01-g1a-evidence-freshness-snapshot-coherence-cross-provider-temporal-consistency-batch534.md
- D-01 Batch 544 gate readiness graph: architecture/549-d01-g1a-full-readiness-dependency-graph-critical-path-owner-decision-package-batch544.md
- D-01 Batch 546 Render environment-group visibility and Supabase provenance: architecture/551-d01-g1a-open-decision-research-github-branch-protection-render-envgroup-supabase-provenance-batch546.md
- D-01 Batch 547 owner-sanitized export contracts: architecture/552-d01-g1a-evidence-gap-closure-owner-supplied-export-contracts-safe-resource-identity-batch547.md
- Render environment-group metadata: https://api-docs.render.com/reference/list-env-groups
- Render direct service environment variables (linked groups excluded): https://api-docs.render.com/reference/get-env-vars-for-service
- Supabase PostgreSQL roles: https://supabase.com/docs/guides/database/postgres/roles

## 10. Next batch

**Batch 560 — D-01 G1-A Owner Identity, Resource Confirmation, Scope Approval and Action Approval Separation Protocol.**

- Define separate owner identity, resource confirmation, evidence-scope approval and action-specific approval artifacts.
- Remove circular G0/G1/G2/G12 dependencies and establish a safe non-mutating sequence.
- Define authenticated issuer, authority domain, expiry/revocation, exact target IDs and scope digests.
- Specify claim/gate mapping and negative tests proving reviewer acceptance cannot authorize owner actions.
- Documentation-only; no approval requested, provider access, credentials, schema or implementation changes.
