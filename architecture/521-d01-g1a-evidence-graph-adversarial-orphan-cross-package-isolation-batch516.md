# D-01 G1-A Evidence Graph Adversarial Mutations, Orphan Detection and Cross-Package Isolation Tests — Batch 516

**Document ID:** MINDLOOM-ARCH-521  
**Research batch:** 516  
**Status:** IN_RESEARCH / DRAFT — graph adversarial verification design; no graph implementation or tests created  
**Frozen main baseline:** 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Parent:** Documents 486, 496–520  
**Current state:** G1-A PENDING OWNER APPROVAL

---

## 1. Executive result

A provenance graph can appear complete while containing a wrong edge, a reused identifier or evidence borrowed from another package. This batch defines adversarial mutations to prove that graph verification checks identities and edge semantics rather than merely counting nodes and edges.

The key acceptance property is isolation: a package must never borrow an approval event, action receipt, CI result or reviewer decision from another package unless the artifact is explicitly declared immutable and shareable, and the exact provenance edge is independently verified.

## 2. Adversarial mutation catalogue

| ID | Mutation | Expected finding |
|---|---|---|
| GAT01 | source blob connected to wrong commit | PRV002/PRV010 |
| GAT02 | tree node has wrong repository ID | PRV010 |
| GAT03 | blob path matches but blob SHA differs | PRV002 |
| GAT04 | workflow run connected to wrong workflow definition | PRV003 |
| GAT05 | workflow run head SHA differs from test receipt | PRV003/XSC006 |
| GAT06 | check-run belongs to another attempt | provenance failure |
| GAT07 | test receipt connected to another package | PRV009 |
| GAT08 | action receipt connected to another action intent | PRV006 |
| GAT09 | action intent references event from another approval_id | PRV005/PRV010 |
| GAT10 | approval event has same filename but wrong digest | PRV010 |
| GAT11 | review decision points to previous manifest digest | PRV007 |
| GAT12 | verification report points to another package | package identity failure |
| GAT13 | derived artifact omits one source input edge | PRV008 |
| GAT14 | artifact has no INCLUDED_IN edge | PRV001 |
| GAT15 | required source artifact has no path to commit root | PRV015 |
| GAT16 | graph contains cycle in provenance-only edges | PRV012 |
| GAT17 | edge source locator absent | PRV016 |
| GAT18 | edge rule version missing | PRV016 |
| GAT19 | package stage_id differs from approval stage_id | PRV010 |
| GAT20 | scope digest differs across package and action | PRV010 |
| GAT21 | historical receipt linked to active acceptance node | PRV013 |
| GAT22 | old incomplete snapshot overwritten by new snapshot | PRV014 |
| GAT23 | new package reuses old review decision without exact digest match | PRV007 |
| GAT24 | one artifact included in two packages without shared immutable declaration | PRV009 |
| GAT25 | shared blob has same label but different content digest | PRV009 |
| GAT26 | same provider run ID represented with conflicting attempt metadata | PRV003 |
| GAT27 | orphan event inserted but projection does not reference it | event/projection mismatch |
| GAT28 | projection references event absent from immutable ledger | event/projection mismatch |
| GAT29 | approval event graph path skips state-version transition | PRV005 |
| GAT30 | action intent lacks baseline digest edge | PRV010 |
| GAT31 | remote receipt has no provider read-back evidence | PRV006/PRV015 |
| GAT32 | review decision references report digest but not package digest | PRV007 |
| GAT33 | supersedes edge points from older package to newer package | graph temporal failure |
| GAT34 | package graph uses mutable branch name as sole root | PRV015 |
| GAT35 | graph node identity collision after path normalization | graph identity failure |
| GAT36 | evidence from another repository with same branch name is imported | PRV010 |
| GAT37 | one approval_id is reused for changed baseline | authorization failure |
| GAT38 | new approval_id incorrectly inherits old approval event | PRV010 |
| GAT39 | reviewer role is not authorized for package scope | review authorization failure |
| GAT40 | orphan artifact is silently dropped from report | completeness failure |

## 3. Orphan detection matrix

| Orphan class | Detection query/invariant | Required effect |
|---|---|---|
| ORP01 artifact without package | every accepted artifact has INCLUDED_IN edge | block package PASS |
| ORP02 blob without tree/commit | source provenance path must reach COMMIT | block source verification |
| ORP03 run without workflow | run must reach workflow definition and repository | test evidence INCOMPLETE |
| ORP04 job/check without run | provider job/check parent must exist | test evidence INCOMPLETE |
| ORP05 test receipt without run attempt | exact run ID/attempt edge required | test evidence INCOMPLETE |
| ORP06 action intent without admission | ADMITTED_BY edge required | action invalid |
| ORP07 remote receipt without intent | EXECUTED_AS_REMOTE edge required | receipt invalid |
| ORP08 review without package digest | REVIEWED_BY edge required | review invalid |
| ORP09 derived artifact without inputs | DERIVED_FROM edges required | derived artifact invalid |
| ORP10 approval projection without event path | replayable event path required | integrity incident |
| ORP11 report without package | report must bind package_id and manifest digest | report invalid |
| ORP12 superseded package without successor | explicit status; not necessarily error | retain historical state |

ORP12 is not automatically a failure: a package may be superseded and retained without a successor yet. It must not be mistaken for current evidence.

## 4. Cross-package isolation tests

The verifier must create a package-scoped graph view and reject implicit cross-package borrowing.

Required tests:
- Package A cannot use Package B's approval event even if both have the same stage.
- Package A cannot use Package B's successful test receipt even if both reference the same branch name.
- Package A cannot use Package B's action receipt when action IDs differ.
- Package A cannot use Package B's reviewer decision if manifest digest differs.
- Package A cannot use Package B's baseline digest because the commit SHA happens to match unless shared-object policy explicitly permits it.
- A shared immutable blob may be referenced by multiple packages only when repository ID, blob SHA, content digest and shareable artifact policy all match.
- Shared source object reuse does not transfer approval, action, CI or review authority.
- A superseding package cannot inherit acceptance status from its predecessor.
- Cross-package edge must be typed SHARED_IMMUTABLE_OBJECT or be rejected.
- Cross-approval edges are always rejected for authorization events and action receipts.

## 5. Graph mutation fixture protocol

Each future fixture records:
- fixture_id and graph schema version;
- baseline graph descriptor;
- one mutation only;
- expected node/edge delta;
- expected finding code;
- expected package status;
- source locator/provenance impact;
- reason the mutation violates identity or authority.

The fixture corpus must use synthetic symbolic IDs and nonfunctional digests. It must not include real approval evidence or tokens.

## 6. Deterministic graph algorithms

- Node identity derives from type + canonical immutable identity fields.
- Edge identity derives from relation type + source node ID + target node ID + rule version.
- Duplicate nodes with identical identity merge only if all immutable attributes match.
- Duplicate identity with conflicting attributes is a collision finding.
- Provenance-only edges form a directed acyclic graph; cycles fail.
- Cross-reference edges such as SUPERSEDES are modeled separately so historical version chains do not create false cycles.
- Traversal order is deterministic by node type, node ID, relation type and edge ID.
- Graph digest includes sorted nodes and edges, schema version and policy version.

## 7. Coverage requirements

- all node classes have positive and negative fixtures;
- all edge classes have positive and negative fixtures;
- every orphan class ORP01–ORP12 is tested;
- every mutation GAT01–GAT40 is tested;
- cross-package isolation tests cover same-stage, same-branch, same-SHA and same-filename collisions;
- graph cycle detection has both valid acyclic and invalid cyclic controls;
- graph digest is stable across insertion order;
- conflicting duplicate node IDs fail;
- no required path may be accepted solely from labels or timestamps.

## 8. Failure findings

- GAT001 — node identity collision.
- GAT002 — edge identity collision.
- GAT003 — orphan node in required evidence set.
- GAT004 — cross-package evidence borrowing.
- GAT005 — cross-approval authorization edge.
- GAT006 — graph cycle in provenance subgraph.
- GAT007 — missing source locator.
- GAT008 — shared immutable object declaration invalid.
- GAT009 — graph digest nondeterministic.
- GAT010 — required path accepted without trusted root.
- GAT011 — superseded package treated as current.
- GAT012 — report omitted graph finding.

## 9. Acceptance criteria

- [ ] GAT01–GAT40 have expected outcomes.
- [ ] ORP01–ORP12 have explicit detection rules.
- [ ] Cross-package and cross-approval isolation is proven.
- [ ] Shared immutable object reuse does not transfer authority.
- [ ] Provenance cycles fail; supersession chains are modeled separately.
- [ ] Node/edge identity and graph digest are deterministic.
- [ ] Every accepted required artifact reaches the correct package and trusted root.
- [ ] No orphan or mismatch is silently discarded.
- [ ] No graph implementation, fixture or test is created/executed.

## 10. Current state

- Documentation-only graph adversarial catalogue.
- No graph, fixture, adapter or test was created/executed.
- No approval event exists.
- G1-A remains PENDING OWNER APPROVAL.
- No branch, source edit, PR, merge or deployment is authorized.

## 11. Next batch

**Batch 517 — D-01 G1-A Provenance Graph Verification Report, Coverage Proof and Release Gate.**

- Define the final graph verification report and completeness equations.
- Specify how unresolved nodes/edges affect package status.
- Define independent review and graph-digest verification.
- Prevent a high percentage score from masking one missing required path.
- Documentation-only; no graph verifier or tests are created.
