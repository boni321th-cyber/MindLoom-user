# D-01 G1-A Acquisition Snapshot Manifest, Provenance Graph and Evidence-to-Approval Binding — Batch 515

**Document ID:** MINDLOOM-ARCH-520  
**Research batch:** 515  
**Status:** IN_RESEARCH / DRAFT — provenance graph contract; no manifest or adapter implemented  
**Frozen main baseline:** 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Parent:** Documents 486, 496–519  
**Current state:** G1-A PENDING OWNER APPROVAL

---

## 1. Executive result

The acquisition adapter can retrieve individually valid repository and CI resources, but the evidence package still needs a proof that those resources belong together and are relevant to the exact approval being reviewed.

This batch defines a provenance graph from provider snapshot to approval package, action admission, remote receipt, test evidence and review decision. Every accepted evidence artifact must have a traceable path to the package and its declared approval/baseline. Orphaned, cross-package or mismatched evidence cannot contribute to a PASS.

The graph is explanatory and verifiable. It does not grant authority and must not infer missing links from filenames, timestamps or similar names.

## 2. Graph model

### 2.1 Node classes

| Node type | Identity |
|---|---|
| ACQUISITION_REQUEST | request_id + request_digest |
| SNAPSHOT_SESSION | session_id + session_digest |
| PROVIDER_RESOURCE | provider + resource_class + immutable provider ID |
| REPOSITORY | provider repository ID |
| REF_OBSERVATION | full ref + observed target SHA + observation ID |
| COMMIT | repository ID + commit SHA |
| TREE | repository ID + tree SHA |
| BLOB | repository ID + blob SHA + path/mode |
| WORKFLOW_DEFINITION | repository ID + workflow ID/path + workflow blob identity |
| WORKFLOW_RUN | repository ID + run ID + attempt |
| WORKFLOW_JOB/CHECK | provider job/check ID + run ID |
| EVIDENCE_ARTIFACT | artifact_id + content_digest |
| EVIDENCE_PACKAGE | package_id + manifest_digest |
| APPROVAL | approval_id + state version |
| APPROVAL_EVENT | event_id + stream sequence + event digest |
| ACTION_INTENT | action_id + admission event ID |
| REMOTE_RECEIPT | receipt_id + remote operation identity |
| TEST_RECEIPT | test_receipt_id + run ID/attempt |
| REVIEW_DECISION | review_id + package manifest digest |
| VERIFICATION_REPORT | report_id + report digest |

### 2.2 Edge classes

- REQUESTED_BY: request → actor reference;
- ACQUIRED_IN: provider resource → snapshot session;
- RESOLVED_FROM: ref observation → commit;
- CONTAINS: commit → tree, tree → blob;
- DEFINES: workflow file → workflow definition;
- EXECUTED_AS: workflow definition → workflow run;
- HAS_JOB: workflow run → job/check;
- CAPTURED_AS: provider resource → evidence artifact;
- INCLUDED_IN: artifact → evidence package;
- BINDS_TO: package → repository/commit/tree/scope;
- APPROVED_BY_EVENT: approval → approval event;
- ADMITTED_BY: action intent → approval event/state version;
- EXECUTED_AS_REMOTE: action intent → remote receipt;
- VERIFIED_BY: package → verification report;
- REVIEWED_BY: package → review decision;
- DERIVED_FROM: derived artifact → all source artifacts;
- SUPERSEDES: new snapshot/package → prior incomplete/stale package.

Every edge has a stable edge ID, relation type, source node ID, target node ID, source locator, rule version and proof status.

## 3. Required provenance paths

### 3.1 Source file evidence

A source artifact is accepted only with this path:

ACQUISITION_REQUEST → SNAPSHOT_SESSION → REPOSITORY → REF_OBSERVATION → COMMIT → TREE → BLOB → EVIDENCE_ARTIFACT → EVIDENCE_PACKAGE.

The package must record the exact blob SHA and raw content digest. A path string without the blob identity is insufficient.

### 3.2 CI evidence

A test receipt is accepted only with this path:

REPOSITORY → WORKFLOW_DEFINITION (pinned workflow blob) → WORKFLOW_RUN (exact run ID/attempt/head SHA) → WORKFLOW_JOB/CHECK → TEST_RECEIPT → EVIDENCE_ARTIFACT → EVIDENCE_PACKAGE.

The workflow run must point to the same repository and required source SHA. A run ID alone is insufficient if attempt or head SHA is unavailable.

### 3.3 Approval/action evidence

An action receipt is accepted only with this path:

EVIDENCE_PACKAGE → APPROVAL → APPROVAL_EVENT → ACTION_INTENT → REMOTE_RECEIPT → EVIDENCE_ARTIFACT → EVIDENCE_PACKAGE.

The admission event must bind the exact state version, fencing epoch, baseline digest and scope digest. A remote receipt without an action intent is orphaned and cannot authorize continuation.

### 3.4 Review evidence

A review decision must bind directly to the exact package manifest digest and verification report digest it reviewed. Reviewing a prior package version does not carry forward to a superseding snapshot.

## 4. Graph invariants

- PG-01: every accepted artifact belongs to exactly one package version, unless explicitly shared immutable source object is referenced by identity.
- PG-02: every package has one repository identity, stage and baseline.
- PG-03: every source blob has a path through one pinned tree/commit.
- PG-04: every workflow run has a path to one workflow definition and exact head SHA.
- PG-05: every action intent has exactly one admission event.
- PG-06: every remote receipt maps to one action intent.
- PG-07: every review decision references one exact manifest digest.
- PG-08: every derived artifact has all input edges.
- PG-09: no artifact can be attached to another approval by matching only its filename or timestamp.
- PG-10: no historical-only/unknown receipt is on an active acceptance path.
- PG-11: every edge has source evidence and rule version.
- PG-12: superseded snapshots remain historical and are not overwritten.
- PG-13: graph traversal is deterministic and cycle-free for the acyclic provenance edge subset.
- PG-14: cross-package shared artifacts are immutable and explicitly declared reusable.
- PG-15: no required evidence node is orphaned or has an unresolved required parent.

## 5. Orphan and mismatch detection

An orphan is:
- artifact without a package inclusion edge;
- blob without a pinned tree/commit edge;
- workflow run without workflow definition/repository identity;
- test receipt without run ID/attempt;
- action receipt without action intent;
- action intent without approval event;
- review decision without exact package digest;
- derived artifact without all source inputs.

A mismatch is:
- repository IDs differ;
- baseline SHA differs;
- scope digests differ;
- stage IDs differ;
- workflow/run head SHA differs;
- action/receipt IDs differ;
- approval state version/fencing epoch differs;
- package manifest digest differs from review/report reference.

An orphan/mismatch is never repaired by guessing an edge. It is a finding and the affected acceptance path is blocked.

## 6. Graph completeness and reachability

For every required evidence artifact:
1. confirm node identity is unique;
2. confirm required incoming/outgoing edge types;
3. verify each edge source locator;
4. traverse to its required root (snapshot, approval or package);
5. verify every intermediate node's identity constraints;
6. verify no prohibited historical/invalid state is crossed;
7. confirm path terminates at the exact package manifest digest.

Report:
- required node count;
- discovered node count;
- required edge count;
- verified edge count;
- orphan count;
- unresolved edge count;
- cross-package edge count;
- cycles in provenance subset;
- paths successfully traced;
- paths not evaluated.

No percentage score can turn an orphaned required artifact into PASS.

## 7. Graph versioning and supersession

- A new acquisition session creates a new snapshot node.
- A moved branch or changed workflow baseline creates a new package version.
- New package links to old package with SUPERSEDES but does not mutate it.
- A new approval_id is required if approval baseline/scope changed.
- Old review decisions remain bound to the old manifest digest.
- New review is required for the new package.
- Shared immutable blobs may be reused by digest, but each package must declare the inclusion edge and source provenance.

## 8. Failure findings

- PRV001 — accepted artifact has no package inclusion edge.
- PRV002 — source blob lacks pinned tree/commit provenance.
- PRV003 — workflow run lacks exact workflow definition or head SHA.
- PRV004 — test receipt lacks run attempt identity.
- PRV005 — action intent lacks admission event.
- PRV006 — remote receipt lacks matching action intent.
- PRV007 — review decision references stale manifest digest.
- PRV008 — derived artifact has missing source edge.
- PRV009 — cross-package or cross-approval evidence mix.
- PRV010 — repository/stage/baseline/scope identity mismatch.
- PRV011 — unresolved required graph edge.
- PRV012 — cycle in required provenance graph.
- PRV013 — historical-only receipt appears on active acceptance path.
- PRV014 — superseded package overwritten or mutated.
- PRV015 — graph path cannot be traced to trusted root.
- PRV016 — graph edge lacks source locator or rule version.

## 9. Acceptance criteria

- [ ] All node and edge classes have stable identity rules.
- [ ] Source, CI, approval/action and review paths are explicit.
- [ ] PG-01–PG-15 are checked independently.
- [ ] Orphans and mismatches block required acceptance paths.
- [ ] Graph completeness is count-reconciled, not percentage-averaged.
- [ ] Supersession creates new package identity and preserves old evidence.
- [ ] Shared immutable artifacts are reused only with explicit provenance.
- [ ] No graph edge is inferred from filename, timestamp or similar labels.
- [ ] No manifest, graph, adapter or test is created/executed.

## 10. Current state

- Documentation-only provenance graph specification.
- No manifest, graph, adapter, cache or test was created/executed.
- No approval event exists.
- G1-A remains PENDING OWNER APPROVAL.
- No branch, source edit, PR, merge or deployment is authorized.

## 11. Next batch

**Batch 516 — D-01 G1-A Evidence Graph Adversarial Mutations, Orphan Detection and Cross-Package Isolation Tests.**

- Define graph mutation catalogue for swapped IDs, cross-package edges, missing roots and cycle injection.
- Specify orphan detection and path-completeness tests.
- Define isolation tests proving one package cannot borrow authorization from another.
- Documentation-only; no graph implementation, fixtures or tests are created.
