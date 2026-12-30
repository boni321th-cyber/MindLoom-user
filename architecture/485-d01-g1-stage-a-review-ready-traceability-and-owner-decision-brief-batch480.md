# D-01 G1 Stage-A Review-Ready Requirement-to-Diff Traceability and Final Owner Decision Brief — Batch 480

**Document ID:** MINDLOOM-ARCH-485  
**Research batch:** 480  
**Status:** READY FOR OWNER REVIEW — G1-A only; PENDING OWNER APPROVAL  
**Current main:** `9fc8cbb210a758fcd88481487e007f64ad81f6ac`  
**Current source tree:** `a14be715cb0614d1564bf00812a373df8ab0809e`  
**G1-A source blob:** `src/ai_engine.py` `70a6e7adb727831abadb1bfc74843815a259e15f`  
**G1-A test blob:** `tests/test_lesson_graph_normalization_safety.py` `ec259c60cec9eca83d146ad358d742d26296c3f8`  
**Parent:** Documents 471–484  
**Decision boundary:** This brief is a review package, not approval or authorization.

---

## 1. Executive decision

G1-A is sufficiently specified for a narrow owner decision on the normalizer's default-deny graph behavior.

**Recommended scope:** approve only G1-A:
- one function change in `src/ai_engine.py`;
- focused test refactoring/additions in `tests/test_lesson_graph_normalization_safety.py`;
- deterministic test execution and evidence capture for G1-A.

G1-A does not include API route sanitization, persistence, assessment prompt projection, frontend, dependencies, CI workflow changes, merge or deployment.

**Critical release qualification:** G1-A alone does not satisfy public graph-execution denial. The current API route can still pass graph request information into TaskPlanner/ExecutionOrchestrator before lesson normalization. G1-B is required to sanitize the public execution route. Therefore G1-A may be developed and reviewed as a stage, but it must not be treated as a complete public graph safety release or deployed alone.

No source/test edit, branch creation or test execution has occurred.

## 2. Exact G1-A requirement-to-diff matrix

| Requirement | Current source behavior | Proposed source change | Canonical test | Fixed invariant/security mapping |
|---|---|---|---|---|
| G1-01 | missing cleaner can be treated as valid | missing/non-callable cleaner denies | NRM-001 | I-02, FSI-03/04, SEC-09, SEC-T09 |
| G1-02 | cleaner None result denies | preserve deny and require strict result | NRM-002 | I-02 |
| G1-03 | cleaner exception may escape | catch ordinary Exception and deny | NRM-003 | I-02, SEC-T10 |
| G1-04 | no auth flag; graph may survive | default false | NRM-004 | I-01, FSI-02, SEC-08 |
| G1-05 | no explicit false control | false denies | NRM-005 | I-01, FSI-02, SEC-08 |
| G1-06 | math normalization | no change | NRM-006 | I-03, FSI-11, SEC-11 |
| G1-07 | text normalization | no change | NRM-007 | I-03, FSI-11, SEC-11 |
| G1-08 | mixed graph/math/text | graph downgraded only; other types preserved | NRM-008 | I-03, FSI-11 |
| G1-09 | optional import sets cleaner None | missing optional dependency denies in fresh process | NRM-009 | I-02, FSI-04, FI-04, SEC-T11/12 |
| G1-10 | malformed expression types rejected by type check | preserve strict type check; no coercion | NRM-010 | FSI-03 |

The exact requirement-to-case map remains defined in Document 463. This table narrows it to the two G1-A files.

## 3. Exact source change

**Current function:** `src/ai_engine.py:504–585`.

Proposed behavior:
- signature becomes `_normalize(lesson, *, allow_graph_draw: bool = False)`;
- graph acceptance requires `allow_graph_draw is True`;
- expression must be a string;
- graph count must remain below two;
- cleaner must be callable;
- ordinary cleaner exceptions are contained;
- cleaner result must be a non-empty string after stripping;
- all failed conditions downgrade to the current text fallback;
- original expression string is retained in accepted internal graph output;
- axis normalization, graph count and sequence logic remain unchanged.

**Public call remains unchanged:** `generate_lesson` calls `self._normalize(parsed)` at line 742. No authorization parameter is added to `generate_lesson`, API request models, environment configuration or mutable AIEngine state.

## 4. Exact test change

**Current test file:** four unittest methods in `tests/test_lesson_graph_normalization_safety.py`.

Required:
- refactor four existing graph-axis tests to use explicit internal true and a deterministic cleaner stub;
- add NRM-001–010;
- cover False, empty, whitespace-only and non-string cleaner results;
- add one separate internal positive control;
- prove NRM-009 in a fresh child interpreter with graph_spec import blocked;
- preserve literal axis expectations and the two-graph maximum.

Unchanged regression:
- five collected teaching-sequence tests;
- six module-level generation-retry functions (not unittest-collected; text-only normalizer use);
- four module-level model-output-budget functions (not unittest-collected; no normalizer call);
- all other test files.

No pytest or property-testing dependency is required.

## 5. Stage-A evidence required

Before editing:
- exact approved main SHA and both source/test blob IDs;
- clean fresh implementation branch from current main;
- pre-change full-suite baseline receipt;
- exact Python/dependency tier and package inventory.

After editing:
- focused normalizer receipt;
- NRM-001–010 all collected and passing;
- strict validator-return negatives passing;
- four axis regressions passing;
- five teaching-sequence tests passing unchanged;
- NRM-009 child-process receipt;
- full unittest suite receipt;
- exact CI unit-tests workflow receipt for the stage commit;
- diff/path allowlist review;
- independent code/evidence review.

No live provider, Supabase or external API access is permitted from G1-A test code. Existing CI package setup and unrelated workflow jobs must be recorded separately.

## 6. Fixed no-go conditions

Do not approve or accept G1-A if:
- a non-True authorization value can retain graph output;
- a missing/non-callable/raising/invalid-result cleaner can retain graph;
- an ordinary validator exception escapes;
- public `generate_lesson` receives an authorization channel;
- math/text/sequence behavior changes unexpectedly;
- graph count/axis policy changes without separate approval;
- NRM-009 is simulated only by parent-process monkeypatch;
- any required test is missing, skipped or failing;
- the diff changes any path outside the two-file allowlist;
- source/blob baseline changed after approval;
- no reliable rollback can preserve fail-closed behavior.

## 7. Approval boundaries

G1-A approval would authorize only:
- edits to `src/ai_engine.py` and `tests/test_lesson_graph_normalization_safety.py`;
- deterministic local test execution for G1-A;
- evidence receipt creation and stage diff review.

It would not authorize:
- G1-B or G1-C;
- API route changes;
- new API test file;
- dependencies or CI workflow changes;
- frontend or E2E changes;
- database, RLS, migration or persistence changes;
- PR creation, merge, rebase or cherry-pick;
- Render/Vercel/production deployment.

G1-B and G1-C require separate stage approvals after prior-stage acceptance. Merge and deployment require independent explicit approvals.

## 8. Current decision status

| Item | Status |
|---|---|
| G1-A architecture/test design | READY FOR OWNER REVIEW |
| G1-A source/test edit permission | PENDING OWNER APPROVAL |
| G1-A test execution permission | PENDING OWNER APPROVAL |
| G1-B | BLOCKED pending G1-A acceptance and separate approval |
| G1-C | BLOCKED pending G1-B acceptance and separate approval |
| Merge/deployment | NOT APPROVED |

The user's current research-continuation permission remains research/documentation permission only. No implementation approval is inferred.

## 9. Next batch

**Batch 481 — D-01 G1-A Owner Decision Record Semantics, Approval Expiry and Reconfirmation Checklist.**

- Define the exact owner decision record for approve, reject, defer or revise G1-A.
- Ensure approval is bound to current main SHA and the two-file allowlist.
- Define reconfirmation if source, tests, workflow or dependency baseline changes.
- Clarify that approval cannot be reused for G1-B/C or merge/deployment.
- Documentation-only; no source/test edits, test execution, implementation branch or deployment.
