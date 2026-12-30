# D-01 G1-A Implementation Readiness Dependency Graph, Critical Path and Evidence Closure Audit — Batch 529

**Document ID:** MINDLOOM-ARCH-534  
**Research batch:** 529  
**Status:** IN_RESEARCH / DRAFT — readiness dependency audit; no implementation or approval created  
**Frozen main baseline:** 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Parent:** Documents 486, 496–533  
**Current state:** G1-A PENDING OWNER APPROVAL

---

## 1. Executive result

This batch consolidates the remaining G1-A gates into a dependency graph and identifies the critical path. The work is not ready for implementation because several prerequisites are not merely unfinished documents: they require actual provider/database configuration evidence, owner decisions, measured resource budgets, and independently verified runtime controls.

The correct next move is not to begin coding in parallel with unresolved authority/security gates. Read-only research and documentation can continue, but implementation must remain blocked until all critical dependencies close.

## 2. Dependency graph

### 2.1 Gate nodes

| Gate | Name | Output/evidence |
|---|---|---|
| G0 | Repository/baseline freeze | exact repository ID, commit/tree/blob manifest |
| G1 | Owner identity and approval mechanism | authenticated owner decision evidence |
| G2 | Exact scope/action allowlist | package digest, paths, actions, prohibited actions |
| G3 | Branch baseline policy | STRICT_BLOCK / BOUNDED_RACE / IMMUTABLE_COMMIT decision |
| G4 | Acquisition credential and adapter permissions | actual read-only permission attestation |
| G5 | Verifier isolation and resource budget | sandbox/network-deny receipt and measured budgets |
| G6 | Event persistence and concurrency | actual database constraints, transaction/race/failover evidence |
| G7 | Action executor and fencing | separate write credential, action gate, lease/fencing tests |
| G8 | Remote outcome/recovery | branch/edit/test reconciliation and UNKNOWN handling tests |
| G9 | Evidence package and provenance graph | complete manifest, artifact digests, graph report |
| G10 | Formal model verification | model digest, invariant results, full frontier exhaustion |
| G11 | Independent security/reviewer acceptance | exact package/graph/report digest sign-off |
| G12 | Owner approval event | approval_id, scope, baseline, expiry, package digest |
| G13 | Fresh preflight | current main/ref, scope, permissions, expiry and fencing recheck |
| G14 | G1-A action execution | only explicitly approved actions and receipts |
| G15 | Post-work stage acceptance | exact test/evidence/review package; no next-stage authority |

### 2.2 Dependency edges

G0 → G2  
G0 → G3  
G0 → G4  
G0 → G9  
G2 → G3  
G2 → G7  
G4 → G9  
G5 → G9  
G6 → G7  
G6 → G8  
G7 → G8  
G8 → G9  
G9 → G10  
G9 → G11  
G10 → G11  
G11 → G12  
G1 → G12  
G2 → G12  
G3 → G12  
G12 → G13  
G0 → G13  
G13 → G14  
G14 → G8  
G14 → G9  
G9 → G15  
G10 → G15  
G11 → G15

No edge permits skipping G1, G2, G3 or G12.

## 3. Critical path

The conservative critical path is:

G0 baseline freeze  
→ G2 scope/action allowlist  
→ G3 branch policy decision  
→ G4/G5 acquisition and verifier controls  
→ G6 persistence/concurrency proof  
→ G7 action executor/fencing  
→ G8 remote recovery  
→ G9 evidence package/provenance graph  
→ G10 formal verification  
→ G11 independent review/security acceptance  
→ G1 owner identity proof + G12 explicit owner approval  
→ G13 fresh preflight  
→ G14 bounded G1-A execution  
→ G15 post-work acceptance.

G1 owner identity and G3 branch policy are hard gates; neither can be inferred from a technically complete package.

## 4. Parallelizable read-only work

The following can proceed in parallel without implementation:
- official provider documentation review;
- exact repository baseline inspection;
- permission-model documentation review;
- evidence schema consistency audit;
- threat/control mapping;
- independent model transition-table review;
- source/test/workflow inventory from immutable repository snapshot;
- retention/legal policy research;
- measured package inventory using sanitized, authorized evidence.

The following cannot proceed before their prerequisites:
- branch creation before G12/G13;
- source edits before G14 action admission;
- test dispatch before approved action gate;
- credential permission change before explicit authority;
- database migration before G6/G7 approval;
- PR/merge/deployment before separate later-stage approval.

## 5. Evidence closure matrix

| Gate | Closure condition | Current evidence status |
|---|---|---|
| G0 | exact live baseline and blob manifest independently verified | DOCUMENTED BASELINE ONLY; revalidate before action |
| G1 | actual owner identity/authentication mechanism verified | NOT EVALUATED |
| G2 | exact approved file/action list frozen and hashed | DESIGN ONLY |
| G3 | owner selects branch policy and accepts/no-accepts residual race | UNDECIDED |
| G4 | exact connected credential permission manifest proves read-only | NOT INSPECTED |
| G5 | verifier network/secret isolation and resource budgets measured | NOT IMPLEMENTED/NOT MEASURED |
| G6 | actual DB transaction/unique constraints/failover tests pass | NOT INSPECTED/NOT TESTED |
| G7 | separate action executor and fencing tested | NOT IMPLEMENTED |
| G8 | remote branch/edit/test recovery tests pass | NOT IMPLEMENTED |
| G9 | actual evidence package and provenance graph verify | NOT CREATED |
| G10 | formal model checked to fixed point | NOT EXECUTED |
| G11 | independent security/reviewer sign-off | NOT STARTED |
| G12 | explicit owner approval event exists | ABSENT |
| G13 | fresh preflight passes | NOT STARTED |
| G14 | authorized action receipts exist | NOT STARTED |
| G15 | post-work review accepted | NOT STARTED |

## 6. Implementation stop gates

Implementation remains blocked while any of these hold:
- G1 owner identity proof is missing;
- G2 scope/action allowlist is not frozen;
- G3 branch policy is undecided;
- G4 effective credential permission is unknown or write scope is unapproved;
- G5 verifier can access network/secrets or resource limits are unmeasured;
- G6 event persistence atomicity/uniqueness is unproven;
- G7 stale workers can dispatch;
- G8 remote UNKNOWN can trigger blind retry;
- G9 evidence graph has missing/orphaned required paths;
- G10 model is incomplete or a required invariant fails;
- G11 independent review is incomplete;
- G12 owner approval is absent/expired/revoked/stale.

A documentation branch commit does not close any runtime gate.

## 7. Dependency change control

Any change to:
- repository baseline;
- scope/action allowlist;
- branch policy;
- credential permission;
- database/provider semantics;
- verifier/schema/policy version;
- resource limits;
- event transition/hash rules;
- remote recovery behavior;
- retention/redaction policy;

must invalidate or re-evaluate downstream dependent gates. The dependency graph is versioned and its digest is included in the readiness report.

A gate may be marked CLOSED only with artifact references, digest, reviewer and closure timestamp. A narrative statement is insufficient.

## 8. Critical path blockers and disposition

| Blocker | Severity | Required next evidence |
|---|---|---|
| Owner identity proof | critical | inspect actual approval mechanism/config; authenticated event evidence |
| Branch race policy | critical | owner decision; strict block or explicit bounded-risk acceptance |
| Effective credential scope | critical | exact connected credential permission attestation |
| Actual database transaction semantics | critical | inspect connected DB and run authorized isolated race/failover tests |
| Verifier isolation | critical | actual runtime sandbox/network-deny evidence |
| Numeric resource limits | high | real sanitized package inventory and benchmark receipt |
| Remote reconciliation | high | action-specific provider recovery tests |
| Formal model | high | complete model and independent exhaustive run |
| Evidence package | high | actual snapshot and verification graph |
| Independent review | high | exact-digest sign-off |

## 9. Readiness status

<badge color="warning">NOT READY FOR IMPLEMENTATION</badge>

Reason:
- owner identity and approval are absent;
- branch-race policy is undecided;
- effective token permissions have not been inspected;
- actual database/runtime configuration has not been revalidated;
- verifier resource limits have not been measured;
- formal model has not been executed;
- actual evidence package and independent review do not exist.

This is a precise evidence-based stop decision, not a request for the owner to repeat previously supplied information.

## 10. Acceptance criteria

- [ ] G0–G15 nodes and dependency edges are versioned.
- [ ] Every gate has a concrete closure artifact.
- [ ] Critical path and parallelizable read-only work are separated.
- [ ] No implementation begins while a hard dependency is open.
- [ ] Downstream gates invalidate when upstream evidence changes.
- [ ] Owner identity, branch policy and explicit approval remain separate gates.
- [ ] No implementation, branch, test, permission change or approval is created.

## 11. Current state

- Documentation-only dependency and evidence closure audit.
- No implementation, branch, test, token inspection, permission change or approval event performed.
- G1-A remains PENDING OWNER APPROVAL and NOT READY FOR IMPLEMENTATION.

## 12. Next batch

**Batch 530 — D-01 G1-A Actual Repository/Provider/Database Configuration Evidence Inventory Plan.**

- Define a read-only inventory plan for actual connected repository, GitHub credential permissions, CI configuration and database provider.
- Separate observed facts from assumptions and documentation-only design.
- Specify safe inspection methods and exact evidence to capture.
- Identify what cannot be verified without explicit access/approval.
- Documentation-only; no token, database, branch or provider mutation is performed.
