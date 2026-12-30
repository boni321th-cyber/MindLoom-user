# D-01 G1-A Final Owner-Decision Baseline Refresh and Documentation Freeze Protocol — Batch 494

**Document ID:** MINDLOOM-ARCH-499  
**Research batch:** 494  
**Status:** FINAL BASELINE REFRESH — G1-A package frozen for owner decision; PENDING OWNER APPROVAL  
**Current main:** 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Current main tree:** a14be715cb0614d1564bf00812a373df8ab0809e  
**Documentation branch head at refresh:** d56ee162ca3b59b051b4cd6434c88bead1a1f987  
**Parent:** Documents 485–498

---

## 1. Executive result

A final main/source/test/workflow refresh was performed before the G1-A package freeze.

All key source IDs remain unchanged:
- main HEAD and tree;
- AIEngine source blob;
- G1-A normalizer test blob;
- core test workflow blob.

The G1-A package can therefore be frozen for an owner decision against this exact baseline. This is not approval and does not authorize a branch or test execution.

## 2. Final baseline ledger

| Item | Re-fetched value | Result |
|---|---|---|
| main HEAD | 9fc8cbb210a758fcd88481487e007f64ad81f6ac | MATCH |
| main tree | a14be715cb0614d1564bf00812a373df8ab0809e | MATCH |
| src/ai_engine.py | 70a6e7adb727831abadb1bfc74843815a259e15f | MATCH |
| tests/test_lesson_graph_normalization_safety.py | ec259c60cec9eca83d146ad358d742d26296c3f8 | MATCH |
| .github/workflows/mindloom-tests.yml | 3e0199e343747893346564d20b847d38127bf20b | MATCH |

The documentation branch head is d56ee162ca3b59b051b4cd6434c88bead1a1f987. It remains a documentation-only branch and must not be used as an implementation base.

## 3. Frozen G1-A decision package

The following documents form the frozen G1-A approval package:

- Document 485 — owner-facing stage scope and decision brief;
- Document 486 — approval record semantics, expiry and reconfirmation;
- Document 487 — approval/preflight simulation;
- Document 488 — source-baseline revalidation;
- Document 489 — cross-document consistency and no-go audit;
- Document 490 — final integrity and implementation handoff readiness;
- Document 491 — branch preflight receipt protocol;
- Document 492 — source-diff review rubric;
- Document 493 — failure triage and baseline-delta classification;
- Document 494 — evidence redaction and privacy-safe review;
- Document 495 — evidence retention and reviewer handoff;
- Document 496 — evidence index;
- Document 497 — synthetic handoff completeness simulation;
- Document 498 — owner-facing approval summary and stop/go gate.

The master plan and README continue to record later research batches. They do not silently expand the frozen G1-A scope.

## 4. Freeze rules

After an owner decision is recorded:
- do not change G1-A source/test scope in place;
- do not add a file, dependency, workflow job or external service;
- do not rewrite the approved base SHA;
- do not edit approval evidence to make it appear broader;
- do not silently alter NRM IDs or expected outcomes.

If a genuine correction is required:
1. create a new versioned addendum;
2. state exactly what changed and why;
3. compare old/new source and test baselines;
4. determine whether approval is stale;
5. obtain owner reconfirmation if scope/baseline/behavior changed.

README/master-plan history updates may continue, but they must not alter the frozen stage scope without an explicit versioned decision.

## 5. Decision and branch handoff

A valid owner decision must explicitly approve G1-A as scoped in Document 485, including source/test edits and deterministic local test execution, tied to the exact main SHA above.

After approval:
1. re-fetch main immediately before branch creation;
2. compare main SHA and both target blobs;
3. if any differ, mark approval stale and reconfirm;
4. create a fresh branch from current approved main;
5. run branch preflight;
6. capture baseline before editing;
7. proceed only within the two-file allowlist.

No branch is created by this batch.

## 6. Current stop/go state

| Gate | State |
|---|---|
| Package consistency | PASS |
| Source baseline refresh | PASS |
| Documentation freeze | READY |
| Owner approval | PENDING |
| Branch creation | NOT AUTHORIZED |
| Baseline test execution | NOT AUTHORIZED |
| Source/test edits | NOT AUTHORIZED |
| G1-B/C | BLOCKED |
| PR/merge/deployment | NOT APPROVED |

## 7. Conclusion

The G1-A package is frozen and ready for an owner decision against main 9fc8cbb210a758fcd88481487e007f64ad81f6ac. The only current authorization remains read-only research and architecture documentation. Do not begin implementation until an explicit G1-A approval exists and the fresh-branch preflight passes.

## 8. Next batch

**Batch 495 — D-01 G1-A Post-Freeze Scope-Drift Watch and Main-Branch Revalidation Protocol.**

- Define the read-only monitoring checks for changes to main, target blobs, workflow and call-site inventory.
- Specify how to report a changed baseline without modifying the frozen approval package.
- Define when a new approval package version is required.
- Keep the documentation freeze intact unless a concrete drift event is found.
- Documentation-only; no approval request, branch, source/test edit or test execution.
