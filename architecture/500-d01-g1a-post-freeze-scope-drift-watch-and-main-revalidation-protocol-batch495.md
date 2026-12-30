# D-01 G1-A Post-Freeze Scope-Drift Watch and Main-Branch Revalidation Protocol — Batch 495

**Document ID:** MINDLOOM-ARCH-500  
**Research batch:** 495  
**Status:** IN_RESEARCH / DRAFT — read-only drift protocol; no scheduled monitor created  
**Frozen main baseline:** 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Parent:** Documents 486, 488–499  
**Approval:** G1-A remains PENDING OWNER APPROVAL

---

## 1. Executive result

The G1-A package is frozen against the main baseline in Document 499. A frozen package must not be silently edited whenever the repository changes.

Drift detection is event-triggered and must be performed immediately before any future approval/branch action. This batch does not create a scheduled automation, webhook, bot or recurring job.

## 2. Monitored source identities

| Artifact | Frozen identity |
|---|---|
| main HEAD | 9fc8cbb210a758fcd88481487e007f64ad81f6ac |
| main tree | a14be715cb0614d1564bf00812a373df8ab0809e |
| src/ai_engine.py | 70a6e7adb727831abadb1bfc74843815a259e15f |
| tests/test_lesson_graph_normalization_safety.py | ec259c60cec9eca83d146ad358d742d26296c3f8 |
| .github/workflows/mindloom-tests.yml | 3e0199e343747893346564d20b847d38127bf20b |
| src/engines/graph_spec.py | 7c322402c12a6594478deed1413ca51a67626f49 |
| requirements-optional/science-core.txt | eb9af00b4464e7396b50a297c024a1ab163f02bc |

These are source/document identities, not current guarantees after a future main update.

## 3. Drift watch triggers

Revalidation is required when:
- main HEAD changes;
- either G1-A target blob changes;
- graph_spec cleaner import/return behavior changes;
- workflow trigger, Python version or unittest command changes;
- science-core dependency manifest changes;
- a new direct normalizer call site appears;
- a test runner or collection pattern changes;
- a public route or graph-handler bypass is added/changed;
- owner changes scope or revokes approval.

Documentation-branch commits alone do not change the application source baseline. However, any edit to the frozen G1-A scope/decision documents requires a versioned addendum and review.

## 4. Read-only revalidation sequence

Immediately before an approval is acted on or a branch is created:

1. Fetch current main ref and root tree.
2. Fetch the two target source/test blobs.
3. Fetch graph_spec, workflow and dependency manifest blobs.
4. Recheck normalizer definition and generate_lesson call site.
5. Recheck all-65 test module inventory if the main tree changed.
6. Recheck direct normalizer call sites if source/test tree changed.
7. Compare current values with the frozen ledger.
8. Record NO_DRIFT or DRIFT_FOUND with exact paths/SHAs.
9. If drift exists, stop and mark approval stale.
10. If no drift, proceed only if explicit owner approval exists.

This is a read-only procedure. It does not create a branch, run tests or edit files.

## 5. Drift classification

| Class | Example | Action |
|---|---|---|
| DOC_ONLY | docs branch README/master plan advances | no application approval change |
| UNRELATED_MAIN | unrelated application file changes; main SHA advances | approval stale due base SHA; revalidate and reconfirm |
| TARGET_SOURCE | AIEngine blob changes | redo normalizer audit |
| TARGET_TEST | normalizer test blob changes | redo test inventory/fixture audit |
| CLEANER_CONTRACT | graph_spec cleaner changes | redo validator contract and NRM mapping |
| CI_CONTRACT | workflow/trigger/Python/test command changes | redo CI evidence plan |
| DEPENDENCY | science-core manifest changes | redo environment/import isolation review |
| CALLSITE | new normalizer call site | redo signature compatibility audit |
| SECURITY_BYPASS | route or handler bypass appears | stop; reopen G1 architecture scope |
| OWNER_SCOPE | owner changes allowed files/actions | new versioned approval package |

An unrelated main commit still makes an approval tied to the old main SHA stale. It may be reconfirmed after evidence shows no relevant behavior drift, but the old branch base must not be used.

## 6. Frozen-document change policy

Frozen documents:
- Document 485 owner decision brief;
- Document 486 approval semantics;
- Document 487 approval simulation;
- Documents 488–499 source/test/receipt/decision evidence.

If a correction is necessary:
- do not silently rewrite historical claims;
- add a versioned correction/addendum;
- identify the superseded statement and new evidence;
- update the master plan/README history;
- state whether approval becomes stale;
- preserve prior approval and receipt IDs.

A master-plan/README batch index update does not itself expand G1-A scope.

## 7. Monitoring cadence and automation

No periodic cadence is asserted because no owner-approved schedule exists. The mandatory check is event-based:
- immediately before owner approval is acted on;
- immediately before branch creation;
- immediately before first source edit if baseline changed since branch creation;
- before stage acceptance if source tree or workflow changed during the stage.

No scheduled GitHub Actions job, webhook, automation or external monitor is created by this research. A recurring drift watcher would require a separate owner decision and least-privilege review.

## 8. Current drift status

At Batch 494, the frozen main/source/test/workflow identities matched. This batch defines the future watch process; it does not claim a new main re-fetch occurred after the freeze.

Current decision remains:
- G1-A PENDING OWNER APPROVAL;
- no implementation branch;
- no source/test edits;
- no test execution;
- no PR, merge or deployment approval.

## 9. Next batch

**Batch 496 — D-01 G1-A Final Review Scope and Approval Receipt Field-Level Validation.**

- Validate every approval receipt field against the frozen G1-A package.
- Define field-level required/optional values and rejection conditions.
- Ensure approval cannot authorize unlisted files or downstream stages.
- Define how the approval receipt is linked to the branch preflight without exposing private data.
- Documentation-only; no approval request, branch, source/test edit or test execution.
