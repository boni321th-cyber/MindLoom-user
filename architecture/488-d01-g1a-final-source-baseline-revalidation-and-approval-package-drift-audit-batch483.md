# D-01 G1-A Final Source-Baseline Revalidation and Approval-Package Drift Audit — Batch 483

**Document ID:** MINDLOOM-ARCH-488  
**Research batch:** 483  
**Status:** REVALIDATED — G1-A package current for review; PENDING OWNER APPROVAL  
**Current main:** 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Current main tree:** a14be715cb0614d1564bf00812a373df8ab0809e  
**Documentation branch head:** e8bd39a1533397c220c265638bdb296fa683cd9d  
**Parent:** Documents 471, 480, 485–487

---

## 1. Executive result

The G1-A approval package remains current against the current GitHub main ref.

The following were re-fetched:
- main branch ref and root tree;
- AIEngine source;
- G1-A normalizer test file;
- graph_spec optional cleaner;
- main test workflow;
- science-core dependency manifest.

All pinned source/workflow blob IDs match the prior G1-A evidence package. The main commit and root tree are unchanged. No new direct normalizer call or authorization API has been added to the G1-A source/test files.

**Decision:** no source-baseline drift found. The package remains READY FOR OWNER REVIEW, but G1-A remains PENDING OWNER APPROVAL. Revalidation is not approval.

## 2. Revalidated ref and blob ledger

| Artifact | Current ref/blob | Prior expected | Result |
|---|---|---|---|
| main HEAD | 9fc8cbb210a758fcd88481487e007f64ad81f6ac | same | MATCH |
| main tree | a14be715cb0614d1564bf00812a373df8ab0809e | same | MATCH |
| src/ai_engine.py | 70a6e7adb727831abadb1bfc74843815a259e15f | same | MATCH |
| tests/test_lesson_graph_normalization_safety.py | ec259c60cec9eca83d146ad358d742d26296c3f8 | same | MATCH |
| src/engines/graph_spec.py | 7c322402c12a6594478deed1413ca51a67626f49 | same | MATCH |
| .github/workflows/mindloom-tests.yml | 3e0199e343747893346564d20b847d38127bf20b | same | MATCH |
| requirements-optional/science-core.txt | eb9af00b4464e7396b50a297c024a1ab163f02bc | same | MATCH |

The documentation branch head is now e8bd39a1533397c220c265638bdb296fa683cd9d. It remains a documentation branch and is not an implementation base. Its movement does not change the main source baseline.

## 3. Source and call-site drift

Rechecked current source:
- AIEngine normalizer still begins at line 504;
- the public generation call remains at line 742 and invokes the normalizer with one argument;
- no allow_graph_draw parameter exists in current main;
- the current missing-cleaner branch remains fail-open as documented;
- no change to graph_spec cleaner signature/return contract was found;
- the G1-A test file remains the four-method graph-axis suite.

The all-65-test-module scan from Document 480 remains applicable because the main commit and root tree have not changed. The three files with direct normalizer calls and their treatment remain:
- graph normalization safety: four graph-dependent tests to refactor;
- teaching sequence contract: five math/text/sequence tests unchanged;
- AIEngine generation retry: four text-only call expressions in uncollected module-level functions, unchanged.

No new source/test call site was found in the revalidation scope.

## 4. Workflow/dependency drift

The main workflow SHA is unchanged. The Python 3.12 core job, unittest discovery command and work/** trigger remain as documented in Documents 474 and 481.

The science-core dependency manifest is unchanged. No new dependency or test-runner requirement is needed for G1-A.

No workflow_dispatch benchmark is authorized or required for G1-A. The ordinary work/** CI trigger still includes the existing unit-tests, disposable migration-validation and web-build jobs.

## 5. Approval-package drift decision

| Check | Result |
|---|---|
| Base main SHA | unchanged |
| AIEngine blob | unchanged |
| G1-A test blob | unchanged |
| graph_spec blob | unchanged |
| workflow blob | unchanged |
| science-core manifest | unchanged |
| direct normalizer call inventory | unchanged |
| test module count/inventory | unchanged at reviewed main tree |
| G1-A two-file allowlist | unchanged |
| public generation call | unchanged |
| approval status | still pending |

No refresh of the G1-A source/test design is required at this moment. If main changes before explicit approval or branch creation, the approval-staleness procedure in Document 486 still applies.

## 6. Current decision

- G1-A package: READY FOR OWNER REVIEW.
- Owner approval: PENDING.
- Implementation branch: not created.
- Source/test edits: none.
- Test execution: none.
- PR/merge/deploy: not approved.

No user-facing "allow" or research continuation message is interpreted as code approval.

## 7. Next batch

**Batch 484 — D-01 G1-A Approval-Package Cross-Document Consistency and Final No-Go Audit.**

- Verify every G1-A requirement, invariant, NRM case, source path and test command is consistent across Documents 463–488.
- Detect duplicate or contradictory approval language and stale references.
- Confirm the current package contains no hidden G1-B/C, CI, frontend, database or deployment permission.
- Publish the final no-go checklist before any implementation approval.
- Documentation-only; no approval request, branch, source/test edit or test execution.
