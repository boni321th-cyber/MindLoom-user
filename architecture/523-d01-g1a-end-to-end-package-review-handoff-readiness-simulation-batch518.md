# D-01 G1-A End-to-End Evidence Package Assembly, Review Handoff and Approval Readiness Simulation — Batch 518

**Document ID:** MINDLOOM-ARCH-523  
**Research batch:** 518  
**Status:** IN_RESEARCH / DRAFT — end-to-end assembly and handoff design; no real package or approval created  
**Frozen main baseline:** 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Parent:** Documents 486, 496–522  
**Current state:** G1-A PENDING OWNER APPROVAL

---

## 1. Executive result

Batches 500–517 define the finite approval model, persistence/recovery rules, evidence schema, acquisition contract and provenance verification. This batch specifies the end-to-end order in which these pieces form a reviewable package and how that package is handed to the owner without implying approval.

The readiness process has four distinct outcomes:
- NOT_READY;
- READY_FOR_INDEPENDENT_REVIEW;
- READY_FOR_OWNER_DECISION;
- APPROVED_STAGE (only after a real explicit owner decision event).

The first three are evidence/process readiness states. None authorizes branch creation, source edits, test execution, PR, merge or deployment.

## 2. End-to-end assembly sequence

1. **Freeze request scope:** stage, repository, base SHA, exact files, permitted action set and expiry policy.
2. **Acquire immutable repository snapshot:** resolve ref→commit→tree→blob; verify raw object identities.
3. **Acquire CI evidence:** exact workflow definition, run ID/attempt, head SHA and job/check records.
4. **Build acquisition manifest:** request/session IDs, response metadata, page completeness and body digests.
5. **Build evidence package:** add approval, source, CI, action, review and recovery artifacts as available.
6. **Build provenance graph:** create nodes/edges and required root-to-package paths.
7. **Run offline verifier:** schema, canonicalization, digests, chain, cross-source invariants, trust and privacy checks.
8. **Run graph verifier:** node/edge reconciliation, path completeness, orphan/cycle and cross-package isolation.
9. **Run independent review:** separate structural/integrity and provenance/authorization review.
10. **Prepare owner summary:** exact scope, changes proposed, risks, evidence links, unresolved items and explicit requested decision.
11. **Wait for owner decision:** no action begins merely because the package is ready.
12. **If approved:** create a real approval event bound to the exact package digest and a fresh preflight; if rejected or expired, preserve package as historical.

## 3. Package assembly index

Owner-facing index should include:

| Section | Required content |
|---|---|
| A. Decision summary | exact requested stage/action and decision options in plain language |
| B. Scope | repository, base SHA, exact paths, permitted/prohibited actions |
| C. Baseline | main commit/tree and target blob identities |
| D. Architecture | G1-A gate summary and limitations |
| E. Approval evidence | current approval state or explicit NOT_YET_APPROVED |
| F. Acquisition | provider request/session and completeness status |
| G. CI/test | workflow/run/attempt/SHA and conclusion |
| H. Provenance graph | graph digest, path summary, orphan/cycle counts |
| I. Verification | schema/digest/cross-source/trust/privacy results |
| J. Recovery | unknown outcomes, stale receipts and incident state |
| K. Independent review | reviewer identities/roles, findings and decisions |
| L. Risks | unresolved assumptions, external limitations and residual risk |
| M. Requested decision | exact approval wording, expiry and permitted action list |

The index must distinguish verified evidence from explanatory narrative.

## 4. Readiness state machine

| State | Entry condition | Permitted next step | Authority granted |
|---|---|---|---|
| NOT_READY | required package/evidence missing or failed | gather/repair evidence under existing read-only scope | none |
| READY_FOR_INDEPENDENT_REVIEW | all required evidence structurally complete; no unresolved integrity failure | independent review | none |
| REVIEW_IN_PROGRESS | reviewers are checking exact package digest | complete review or return findings | none |
| REVIEW_BLOCKED | reviewer disagreement or required evidence unresolved | adjudicate/reacquire | none |
| READY_FOR_OWNER_DECISION | independent review accepted exact package digest; all required gates pass | owner decision | none |
| OWNER_REJECTED | owner rejects exact package | preserve and close/revise under new package | none |
| OWNER_APPROVED | explicit approval event bound to package digest and scope | fresh preflight, then permitted action gate | exact G1-A scope only |
| EXPIRED/STALE/REVOKED | validity/baseline/authority invalidated | new package and new approval ID | none |

No readiness state may be treated as an alias for OWNER_APPROVED.

## 5. Owner-facing decision summary requirements

The summary must answer:
- What exactly is being approved?
- Which repository and base commit does it apply to?
- Which exact files may be changed?
- Which exact actions are permitted?
- Which actions are explicitly not permitted?
- What tests are required before any source edit is considered complete?
- What is the expiry condition?
- What baseline drift invalidates the decision?
- What evidence is still missing?
- What are the known limitations of the evidence?
- What is the rollback/stop procedure?
- What happens if the owner rejects or does not respond?

The summary must not say "safe to merge" or "ready to deploy" unless those separate gates have independently been authorized and verified. G1-A alone does not authorize them.

## 6. Approval binding

A real approval event must bind:
- package_id;
- manifest_digest;
- graph_digest;
- verification_report_digest;
- repository ID;
- base commit SHA;
- scope digest;
- exact permitted action set;
- expiry;
- approval_id;
- authenticated owner actor reference;
- event timestamp/sequence;
- approval schema and policy version.

If any bound field changes, the approval is stale or invalid. A new package version and new approval_id are required.

No approval event is created by generating this document or by reaching READY_FOR_OWNER_DECISION.

## 7. Readiness simulation scenarios

These are abstract design scenarios, not real packages or test data.

| Scenario | Condition | Expected readiness |
|---|---|---|
| SIM01 | all source, CI, manifest and graph evidence complete; review not started | READY_FOR_INDEPENDENT_REVIEW |
| SIM02 | all evidence complete; independent review accepted exact digest | READY_FOR_OWNER_DECISION |
| SIM03 | one required source blob inaccessible | NOT_READY |
| SIM04 | main ref moved during acquisition | NOT_READY; restart snapshot |
| SIM05 | CI pass uses old SHA | NOT_READY for current baseline |
| SIM06 | action receipt is HISTORICAL_ONLY | NOT_READY for current acceptance |
| SIM07 | event chain digest mismatch | NOT_READY/FAIL |
| SIM08 | orphan action receipt | NOT_READY |
| SIM09 | cross-package approval event borrowed | NOT_READY |
| SIM10 | reviewer disagrees with provenance finding | REVIEW_BLOCKED |
| SIM11 | reviewer accepted old manifest digest | REVIEW_BLOCKED |
| SIM12 | owner rejects package | OWNER_REJECTED |
| SIM13 | owner approval exists but expires before preflight | EXPIRED; new approval required |
| SIM14 | approval is revoked before action admission | REVOKED; no action |
| SIM15 | package reaches owner decision-ready but no owner response | READY_FOR_OWNER_DECISION; no action |

## 8. Handoff protocol

The owner handoff contains:
- immutable package manifest and digest;
- owner-facing summary;
- verification and graph reports;
- independent review decisions;
- unresolved findings and residual risk;
- exact approval text requested;
- statement of prohibited actions;
- expiry and drift conditions;
- link to frozen architecture documentation.

The handoff must not include access tokens, secrets or public links to restricted evidence. The owner should be able to review the package without granting the reviewer write credentials.

## 9. Stop/go decision

GO to the next stage only if:
- readiness state is READY_FOR_OWNER_DECISION;
- independent reviewers accepted the exact package digest;
- no required evidence is missing or NOT_EVALUATED;
- no integrity/provenance/authorization finding remains;
- owner explicitly approves exact scope;
- approval event is committed and re-read;
- fresh preflight confirms baseline and scope unchanged.

Otherwise STOP. "GO" after owner approval still applies only to the exact G1-A actions listed in the approval event.

## 10. Findings

- HOF001 — owner summary omits exact scope.
- HOF002 — readiness status misrepresented as approval.
- HOF003 — owner decision not bound to manifest/graph/report digests.
- HOF004 — reviewer accepted stale package digest.
- HOF005 — required evidence not included in handoff index.
- HOF006 — unresolved issue hidden from owner summary.
- HOF007 — G1-A scope implies PR/merge/deploy authority.
- HOF008 — approval expiry/drift conditions omitted.
- HOF009 — owner actor evidence insufficient.
- HOF010 — readiness simulation presented as real approval evidence.

## 11. Acceptance criteria

- [ ] End-to-end assembly order is explicit.
- [ ] Owner handoff index includes all required sections.
- [ ] Readiness states are distinct from approval authority.
- [ ] All SIM01–SIM15 scenarios have expected states.
- [ ] Approval binds exact package/graph/report digests and scope.
- [ ] Independent review is exact-digest-bound.
- [ ] No source edit/test/PR/merge/deploy action is implied by readiness.
- [ ] No real approval or evidence package is created.

## 12. Current state

- Documentation-only end-to-end assembly and handoff design.
- No real package, approval event, branch, test, source edit, PR, merge or deployment created.
- G1-A remains PENDING OWNER APPROVAL.

## 13. Next batch

**Batch 519 — D-01 G1-A Final Approval Package Consistency Audit, Scope Drift and Preflight Freeze Protocol.**

- Cross-audit all G1-A documents for conflicting rules, duplicate definitions and missing links.
- Reconcile approval scope, event, evidence, graph, persistence and recovery contracts.
- Define a final preflight freeze package and change-control rules.
- Do not declare owner approval or implement G1-A.
- Documentation-only; no branch, test, source edit or approval is created.
