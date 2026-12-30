# D-01 G1-A Owner-Facing Approval Summary and Implementation Stop/Go Gate — Batch 493

**Document ID:** MINDLOOM-ARCH-498  
**Research batch:** 493  
**Status:** READY FOR OWNER DECISION — G1-A PENDING OWNER APPROVAL  
**Current main:** 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Parent:** Documents 485–497

---

## 1. Decision summary

**Problem:** AIEngine._normalize currently allows graph retention when the optional graph cleaner is unavailable. That is a fail-open condition.

**Proposed G1-A correction:** make graph normalization default-deny and retain a graph only when an internal caller explicitly passes literal True and the cleaner is callable, completes without an ordinary exception and returns a non-empty string.

**Scope:** exactly two files:
1. src/ai_engine.py — AIEngine._normalize only.
2. tests/test_lesson_graph_normalization_safety.py — refactor four axis tests and add NRM-001–010 plus strict validator negatives and fresh-process optional-import proof.

**Baseline:** main 9fc8cbb210a758fcd88481487e007f64ad81f6ac. Both target blob IDs were revalidated in Batch 483 and again in Batch 485.

**No other scope:** no API, frontend, dependency, CI, database, migration, persistence, PR, merge or deployment changes.

## 2. What G1-A will and will not solve

G1-A will:
- deny graph output by default;
- deny when the optional cleaner is missing/non-callable;
- deny when the cleaner returns None, False, empty, whitespace or non-string;
- contain ordinary cleaner exceptions and downgrade to text;
- preserve math/text/sequence behavior;
- preserve existing graph axis/count behavior.

G1-A will not:
- stop TaskPlanner/ExecutionOrchestrator from receiving a graph route request through the public API;
- prevent the internal graph handler from being called by other internal routes;
- implement graph rendering or geometry;
- add frontend status handling;
- change persistence or assessment prompts.

**G1-B is required before claiming public graph execution is blocked. G1-A alone must not be deployed as the complete public safety fix.**

## 3. Required test/evidence gate

G1-A must not be accepted until:
- NRM-001–010 are collected and pass;
- strict validator-return negatives pass;
- four axis regression tests pass with explicit internal authorization and deterministic cleaner stub;
- five teaching-sequence tests pass unchanged;
- NRM-009 proves import failure in a fresh child process;
- full unittest suite has no unexplained regression;
- exact CI unit-tests job is recorded for the stage commit;
- diff is exactly the two approved files;
- receipts/digests verify and independent review accepts.

No live provider/Supabase access is permitted from G1-A test code.

## 4. Exact owner decision example

The following is an example only and is not an approval:

> Approve G1-A only as scoped in Document 485, including the listed source/test edits and deterministic local test execution, based on main commit 9fc8cbb210a758fcd88481487e007f64ad81f6ac. Do not include G1-B/C, dependencies, CI, frontend, database, PR, merge or deployment.

A different base SHA requires refreshed source revalidation and a new approval record.

## 5. Stop/go gate

<badge color="success">GO — only after all conditions pass</badge>

- explicit owner G1-A approval exists;
- current main SHA equals approved SHA;
- source/test blob IDs match;
- fresh implementation branch is based on approved main;
- working tree is clean and zero diff;
- baseline test receipt is captured;
- exact two-file allowlist is enforced.

<badge color="danger">NO-GO</badge>

- no approval or ambiguous approval;
- main/source/test/workflow drift;
- branch based on documentation branch;
- dirty tree or unapproved path;
- missing baseline receipt;
- any fail-open validator outcome;
- required NRM case missing/skipped/failing;
- unexplained regression or CI failure;
- privacy/isolation violation;
- rollback would restore fail-open behavior.

The badges describe the decision conditions, not a current GO status. Current status remains PENDING OWNER APPROVAL.

## 6. Current ledger

| Action | State |
|---|---|
| Read-only research/documentation | permitted |
| G1-A source/test edits | PENDING OWNER APPROVAL |
| G1-A test execution | PENDING OWNER APPROVAL |
| Implementation branch | not created |
| G1-B/C | blocked |
| PR/merge/deployment | not approved |

## 7. Next batch

**Batch 494 — D-01 G1-A Final Owner-Decision Baseline Refresh and Documentation Freeze Protocol.**

- Define when the approval package is frozen for a decision and what changes reopen it.
- Specify a final main/blob/workflow check immediately before any approval is acted on.
- Define the no-edit period between approval and fresh branch preflight.
- Ensure documentation updates cannot silently change the approved scope.
- Documentation-only; no approval request, branch, source/test edit or test execution.
