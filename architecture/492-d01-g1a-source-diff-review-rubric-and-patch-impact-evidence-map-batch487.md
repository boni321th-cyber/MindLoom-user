# D-01 G1-A Source-Diff Review Rubric and Patch-Impact Evidence Map — Batch 487

**Document ID:** MINDLOOM-ARCH-492  
**Research batch:** 487  
**Status:** IN_RESEARCH / DRAFT — source-diff review specification; no patch exists  
**Application baseline:** main 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Parent:** Documents 467, 478–491  
**Approval:** G1-A remains PENDING OWNER APPROVAL

---

## 1. Executive result

The G1-A patch must be reviewed as a narrow behavior change, not as a general normalizer rewrite.

The allowed production hunk is confined to:
- the static normalizer signature;
- the graph acceptance predicate;
- the cleaner exception/result handling.

The existing graph output object, axis normalization, graph counter, math/text branches, sequence validation, step bounds and title handling must remain unchanged. The public generate_lesson call must remain one-argument/default-deny.

The test hunk is confined to the existing graph normalization safety file. The four axis tests are adapted to explicit internal opt-in; NRM-001–010 and strict validator-return negatives are added. No other test file is edited.

No patch exists and no tests were run.

## 2. Production hunk allowlist

| Hunk | Permitted change | Evidence |
|---|---|---|
| H1 | signature adds keyword-only allow_graph_draw default false | G1-04/05; NRM-004/005 |
| H2 | graph validity starts false and is gated by literal True | G1-04/05; FSI-02 |
| H3 | expression string, graph count and callable cleaner checks | G1-01/10; NRM-001/010 |
| H4 | cleaner call inside ordinary Exception containment | G1-03; NRM-003 |
| H5 | cleaner result must be non-empty string after strip | G1-02/03; validator-return negatives |
| H6 | invalid branch uses existing exact text fallback | G1-01–05/08/09/10 |
| H7 | accepted branch retains current graph output/axis code | axis regression; internal positive control |

No additional production hunk is permitted without separate review and approval.

## 3. Forbidden production hunks

Reject the patch if it changes:
- graph_spec imports or exception fallback at module import;
- graph cleaner implementation;
- generate_lesson signature;
- generate_lesson normalizer call at line 742;
- prompt or correction prompt;
- step filtering, sequence limits or board-write equality;
- graph count maximum of two;
- axis conversion/defaults or axis range;
- graph expression output value/canonicalization;
- title handling;
- _verify_grounded or source evidence;
- provider retry, completion budget or diagnostics;
- any API/route, planner, orchestrator, engine registry or frontend code;
- any dependency/requirements/CI/database/migration file.

Reformatting unrelated portions of the normalizer is also prohibited. If an unrelated cleanup is required for the patch to work, stop and propose it as a separate change.

## 4. Test hunk allowlist

Allowed in tests/test_lesson_graph_normalization_safety.py:
- update helper to support explicit internal authorization;
- deterministic cleaner stub for graph-positive axis tests;
- refactor four existing axis tests without changing their numeric intent;
- add one test for each NRM-001–010;
- add strict return-type subcases;
- add one separate internal positive control;
- add fresh child-process import blocker for NRM-009;
- add local helper methods/fixtures only if they are used by this test class.

Forbidden:
- edits to teaching-sequence tests;
- conversion of module-level legacy tests;
- pytest/Hypothesis/Faker dependencies;
- shared mutable global fixtures;
- generated expected outputs from production normalizer/cleaner;
- API/persistence/concurrency/route tests;
- new test files or workflow changes.

## 5. Requirement-to-hunk-to-test evidence map

| Requirement | Production hunk | Canonical test | Review assertion |
|---|---|---|---|
| G1-01 | H3/H6 | NRM-001 | missing cleaner cannot retain graph |
| G1-02 | H5/H6 | NRM-002 | None result denies |
| G1-03 | H4/H6 | NRM-003 | ordinary exception contained and denies |
| G1-04 | H1/H2 | NRM-004 | omitted auth defaults false |
| G1-05 | H1/H2 | NRM-005 | explicit false denies |
| G1-06 | no change to math branch | NRM-006 | exact math draw preserved |
| G1-07 | no change to text branch | NRM-007 | exact text draw preserved |
| G1-08 | H6 | NRM-008 | only graph step downgraded |
| G1-09 | H3/H6 | NRM-009 | fresh process import failure denies |
| G1-10 | H3/H6 | NRM-010 | non-string expression not coerced |

Related invariants:
- I-01/I-02/I-03;
- FSI-02/FSI-03/FSI-04/FSI-11;
- FI-04/FI-05/FI-06;
- SEC-08/SEC-09/SEC-11;
- SEC-T09–12.

Do not map FSI-01 as completed by G1-A. Public route execution denial remains a G1-B requirement.

## 6. Semantic diff review questions

### Authorization
- Is the default false?
- Is authorization checked with identity against literal True?
- Can any truthy non-boolean pass?
- Is there any module, instance or cached authorization state?

### Cleaner
- Is callable availability checked?
- Is cleaner invoked only after authorization, string and graph-count gates?
- Is only ordinary Exception caught?
- Is the result required to be a string with non-empty stripped content?
- Can a missing or broken optional dependency retain a graph?
- Is the original expression retained after validation?

### Existing behavior
- Does graph count remain two?
- Are axes still normalized exactly as before?
- Are math/text branches unchanged?
- Is sequence validation unchanged?
- Is the graph-count-before-sequence-validation ordering unchanged?
- Does generate_lesson still call the default-deny normalizer with one argument?

### Test quality
- Are expected values literals and independent?
- Are cleaner call counts asserted for earlier gate failures?
- Is NRM-009 truly a fresh interpreter?
- Are all canonical NRM IDs collected?
- Are four axis regressions retained?
- Are teaching-sequence tests untouched?

## 7. Mechanical diff checks

Before reviewer acceptance:
- inspect full diff, not only summary/stat;
- verify exact changed path list;
- verify source blob base and resulting blob IDs;
- verify binary diff SHA-256;
- run whitespace/error check;
- inspect staged and unstaged diffs separately;
- ensure no generated file or environment secret is included;
- compare the normalizer outside the permitted hunk to baseline;
- compare test file and ensure no unrelated test deletion/skip;
- verify no dependency or workflow file changed.

A clean diff check is not proof of semantic correctness; it is one evidence layer.

## 8. Review outcome rules

| Outcome | Meaning | Next action |
|---|---|---|
| ACCEPT | all allowed hunks only; semantic gates pass | continue test/evidence review |
| REQUEST_CHANGE | patch is within scope but a specific contract detail is wrong | revise only under same approval if scope remains unchanged |
| REJECT_SCOPE | forbidden file/hunk or hidden behavior change | stop; new approval needed for scope expansion |
| REJECT_SAFETY | fail-open path or validator bypass remains | do not accept; fail-closed correction required |
| INCOMPLETE | tests/receipts/source hashes missing | no stage acceptance |

Any change to the public route, graph registry, API response or persistence is a G1-B/C scope expansion and cannot be accepted as G1-A.

## 9. Current state and next batch

- No production/test patch exists.
- No diff has been generated or reviewed.
- No test was executed.
- G1-A remains PENDING OWNER APPROVAL.

**Next Batch 488 — D-01 G1-A Stage-A Test Failure Triage and Baseline-Delta Classification Protocol.**

- Define how failures are classified as baseline, introduced, flaky, environment or test-design defects.
- Specify evidence needed before a failure can be marked pre-existing.
- Define stop/retry behavior without retry-until-green.
- Map failure categories to stage acceptance and rollback decisions.
- Documentation-only; no patch, test execution or implementation.
