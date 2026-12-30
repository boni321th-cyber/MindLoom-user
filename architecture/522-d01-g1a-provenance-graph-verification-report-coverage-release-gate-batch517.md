# D-01 G1-A Provenance Graph Verification Report, Coverage Proof and Release Gate — Batch 517

**Document ID:** MINDLOOM-ARCH-522  
**Research batch:** 517  
**Status:** IN_RESEARCH / DRAFT — graph report/release gate specification; no verifier or tests created  
**Frozen main baseline:** 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Parent:** Documents 486, 496–521  
**Current state:** G1-A PENDING OWNER APPROVAL

---

## 1. Executive result

The provenance graph is useful only if its completeness is measurable and its failures cannot be hidden by aggregate percentages. This batch defines the final graph verification report, exact reconciliation equations, review requirements and release gate.

A package is eligible for PASS only when every required node, edge, provenance path, identity constraint and cross-source invariant is verified. One missing required approval/action/source/test path blocks PASS even if 99.9% of other graph items are valid.

The graph verifier reports structural graph completeness separately from semantic truth and owner authorization. It cannot transform a structurally valid package into an approval.

## 2. Verification report contract

Required top-level fields:
- graph_report_schema_id/version;
- graph_report_id;
- package_id and manifest_digest;
- graph_schema_version;
- graph_digest;
- provenance_policy_version;
- verifier_build/version;
- source_snapshot/session IDs;
- started_at/completed_at and clock source;
- overall_status;
- node_summary;
- edge_summary;
- path_summary;
- invariant_results;
- findings;
- unresolved_items;
- independent_review;
- report_digest.

### 2.1 Node summary

Per node type:
- expected_count;
- discovered_count;
- verified_count;
- failed_count;
- not_evaluated_count;
- orphan_count;
- duplicate_identity_count.

### 2.2 Edge summary

Per edge type:
- expected_count;
- discovered_count;
- verified_count;
- failed_count;
- unresolved_count;
- cross_package_count;
- cycle_count.

### 2.3 Path summary

Per required provenance path:
- path_id;
- root_node_id;
- terminal_node_id;
- expected_edge_types;
- verified_edge_count;
- missing_edge_count;
- mismatched_edge_count;
- path_status;
- evidence_refs.

## 3. Completeness equations

### 3.1 Node reconciliation

For each required node class:

`expected_nodes = verified_nodes + failed_nodes + not_evaluated_nodes + explicitly_absent_nodes`

Any count mismatch is a report-integrity failure.

### 3.2 Edge reconciliation

For each required edge class:

`expected_edges = verified_edges + failed_edges + unresolved_edges + explicitly_not_applicable_edges`

An edge cannot disappear from the denominator because it failed to resolve.

### 3.3 Path completeness

For each required provenance path:

`path_complete = (missing_edges = 0) AND (mismatched_edges = 0) AND (unresolved_edges = 0) AND (trusted_root_verified = true)`

All required paths must be complete.

### 3.4 Overall gate

`PASS = schema_valid AND graph_digest_valid AND all_required_nodes_verified AND all_required_edges_verified AND all_required_paths_complete AND all_required_invariants_pass AND no_orphans AND no_unresolved_required_items AND independent_review_accepted`

No weighted average, score or percentage can override this conjunction.

## 4. Graph status semantics

| Status | Meaning |
|---|---|
| PASS | every required graph check verified; independent review accepted |
| FAIL | identity, digest, schema, authorization-link or graph-integrity violation |
| INCOMPLETE | required evidence missing, inaccessible, unresolved or not evaluated |
| STALE | snapshot/package no longer represents the required current baseline |
| CONFLICT | two sources assert incompatible identities/content |
| NOT_EVALUATED | report generation did not evaluate a required domain |

Overall status precedence:
1. FAIL;
2. STALE;
3. CONFLICT;
4. INCOMPLETE;
5. NOT_EVALUATED;
6. PASS.

The report retains all findings. Precedence determines only the headline status.

## 5. Required graph gate matrix

| Gate | Requirement | PASS condition |
|---|---|---|
| GG01 Schema | supported graph/report schema | exact version validated |
| GG02 Manifest | package manifest digest | trusted digest matches |
| GG03 Node identity | no conflicting duplicate nodes | all IDs unique or identical immutable reuse |
| GG04 Edge identity | source/target/relation valid | all edges verified |
| GG05 Source path | repository→commit→tree→blob→artifact→package | every required source path complete |
| GG06 CI path | workflow→run/attempt→job/check→test receipt→package | exact run and SHA proven |
| GG07 Approval path | approval→event chain→projection | replay matches current projection |
| GG08 Action path | admission event→intent→remote receipt | exact state/epoch/baseline/scope bound |
| GG09 Review path | package/report→review decision | exact digest reviewed |
| GG10 Recovery path | incident→remote evidence→closure | no unresolved contradiction hidden |
| GG11 Cross-package | no unauthorized borrowing | zero cross-package authority edges |
| GG12 Orphans | required nodes all reachable | zero required orphans |
| GG13 Cycles | provenance DAG valid | zero required provenance cycles |
| GG14 Supersession | historical versions preserved | old packages immutable, new package explicit |
| GG15 Independent review | independent graph review | reviewer accepts exact graph/report digest |

## 6. Independent review protocol

Reviewer A:
- independently verifies node/edge identities;
- checks source and CI provenance paths;
- recomputes graph digest.

Reviewer B:
- independently verifies approval/action/review links;
- checks cross-package isolation and orphan detection;
- compares findings to the expected mutation catalogue.

Reviewer C or designated adjudicator:
- resolves disagreements;
- confirms unresolved items are represented accurately;
- signs/records acceptance against exact report digest.

The verifier author cannot be the sole reviewer. Reviewer disagreement yields INCOMPLETE until adjudicated.

## 7. Release gate behavior

The graph verifier may be used as a G1-A release gate only after:
- graph schema is implemented and version-pinned;
- all node/edge types are tested;
- GAT01–GAT40 and ORP01–ORP12 mutation cases pass;
- PG-01–PG-15 and XS-01–XS-25 invariants pass;
- all required paths are complete;
- cross-package isolation is proven;
- clean repeated runs produce identical semantic graph/report digests;
- independent reviewers accept the exact report;
- verifier trust model, isolation and resource controls are separately accepted.

Even then, a graph PASS means evidence relationships are verified under the declared trust model. It does not itself authorize branch creation, code edits, test execution, merge or deployment. Those actions require the separate owner approval gate and action-specific permissions.

## 8. Findings

- GVR001 — node reconciliation mismatch.
- GVR002 — edge reconciliation mismatch.
- GVR003 — required provenance path incomplete.
- GVR004 — graph digest mismatch.
- GVR005 — required invariant not evaluated.
- GVR006 — required orphan exists.
- GVR007 — unresolved cross-package edge.
- GVR008 — provenance cycle exists.
- GVR009 — independent reviewer disagreement.
- GVR010 — report status inconsistent with underlying findings.
- GVR011 — stale package presented as current.
- GVR012 — graph PASS attempted without independent review.
- GVR013 — percentage score used to override missing required path.
- GVR014 — semantic graph digest not reproducible.
- GVR015 — graph verification misrepresented as owner authorization.

## 9. Acceptance criteria

- [ ] Node/edge reconciliation equations are implemented exactly.
- [ ] Every required path has explicit path status and trusted root.
- [ ] Overall PASS is a strict conjunction, never a weighted score.
- [ ] Status precedence is deterministic.
- [ ] All required nodes/edges remain in denominators after failure.
- [ ] Independent review is bound to exact graph/report digest.
- [ ] Graph PASS is not represented as owner approval or deployment authorization.
- [ ] All required gates GG01–GG15 are independently checked.
- [ ] No graph verifier, schema, fixture or test is created/executed.

## 10. Current state

- Documentation-only graph verification/report gate.
- No graph verifier, report, schema, fixture or test was created/executed.
- No approval event exists.
- G1-A remains PENDING OWNER APPROVAL.
- No branch, source edit, PR, merge or deployment is authorized.

## 11. Next batch

**Batch 518 — D-01 G1-A End-to-End Evidence Package Assembly, Review Handoff and Approval Readiness Simulation.**

- Define end-to-end assembly order from acquisition through verification and review.
- Specify handoff artifact index and owner-facing review summary.
- Simulate missing/stale/conflicting evidence without creating real approval.
- Define readiness statuses that remain distinct from APPROVED.
- Documentation-only; no real package, approval, branch, tests or source changes.
