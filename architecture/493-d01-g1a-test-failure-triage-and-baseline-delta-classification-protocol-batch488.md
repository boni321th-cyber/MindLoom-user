# D-01 G1-A Stage-A Test Failure Triage and Baseline-Delta Classification Protocol — Batch 488

**Document ID:** MINDLOOM-ARCH-493  
**Research batch:** 488  
**Status:** IN_RESEARCH / DRAFT — failure classification design; no test run or failure receipt created  
**Application baseline:** main 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Parent:** Documents 474–492  
**Approval:** G1-A remains PENDING OWNER APPROVAL

---

## 1. Executive result

A failure observed after G1-A must not be labelled "pre-existing", "flaky" or "environmental" without a baseline-bound evidence comparison.

This batch defines a controlled classification process that preserves every attempt, distinguishes test-design defects from product regressions, and prevents retry-until-green behavior.

The baseline full-suite receipt is the reference. A failure is pre-existing only when the same test identity and materially identical failure signature were present before edits under a comparable runtime/dependency environment.

No tests were executed and no failure was observed by this research.

## 2. Failure categories

| Category | Definition | Stage impact |
|---|---|---|
| BASELINE_PREEXISTING | same test identity and materially same failure signature in pre-edit baseline | not a new regression; still blocks overall green CI |
| PRODUCT_REGRESSION | test passed at baseline and fails after G1-A due changed behavior | stage FAIL |
| G1_CONTRACT_FAILURE | NRM/required stage case fails its expected safety contract | stage FAIL |
| TEST_DESIGN_DEFECT | assertion/fixture/oracle is invalid, circular or inconsistent | evidence invalid; fix under approved scope |
| COLLECTION_FAILURE | required test/case not collected or loader error | stage BLOCKED |
| ENVIRONMENT_MISMATCH | runtime/dependency/OS configuration differs from receipt | evidence not comparable; rerun after matching environment |
| INFRASTRUCTURE_FAILURE | runner lost, job cancelled, artifact missing or process killed externally | incomplete evidence; retain attempt |
| NONDETERMINISTIC | same commit/environment/test produces different outcomes across attempts | stage BLOCKED until root cause understood |
| EXTERNAL_CI_FAILURE | unrelated workflow job fails outside G1 paths | classify against baseline; merge readiness blocked |
| ISOLATION_VIOLATION | G1 test reaches live provider/Supabase/external API or exposes secret | stage REJECTED; security review |
| SOURCE_DRIFT | source/blob/branch SHA differs from approved receipt | approval stale; no test result accepted for stage |
| UNKNOWN | insufficient evidence to classify | BLOCKED; do not guess |

## 3. Failure signature

A failure signature should contain:
- canonical case ID, if applicable;
- Python test method and module;
- result kind (failure/error/skip/loader error);
- exception class or assertion type;
- normalized, redacted message digest;
- first project-owned traceback frame (path and line);
- source commit/tree and relevant blob IDs;
- Python/runtime/dependency tier;
- exact command;
- fixture/version ID;
- run receipt ID.

Do not store raw provider tokens, learner data, Supabase payloads or full environment dumps. Preserve complete logs only after secret/learner-data redaction, then hash the retained bytes.

Two failures are materially identical only if test identity, assertion/exception class, relevant message and project-owned traceback context agree. A matching test name alone is insufficient.

## 4. Baseline-delta decision table

| Baseline | Post-change | Classification | Required response |
|---|---|---|---|
| pass | pass | no regression | continue evidence review |
| pass | fail | PRODUCT_REGRESSION or G1_CONTRACT_FAILURE | stop stage; inspect patch and assertion |
| fail | same fail | BASELINE_PREEXISTING | record exact match; do not call suite green |
| fail | different fail | new/changed failure | classify as regression or unknown; block |
| fail | pass | resolved failure | record improvement; do not claim G1 fixed it unless causally related |
| test absent | test collected and pass | new coverage | valid stage evidence |
| test absent | test collected and fail | new failure | stage FAIL |
| test required | not collected | COLLECTION_FAILURE | stage BLOCKED |
| test required | skipped | COLLECTION_FAILURE / required skip | stage FAIL |
| test pass then fail on identical rerun | NONDETERMINISTIC | stage BLOCKED |
| CI failure with local pass | discrepancy | stage BLOCKED pending triage |
| local failure with CI pass | discrepancy | stage BLOCKED pending triage |

The baseline and post-change receipts must share the approved source baseline and comparable runtime/dependency tier. If not, classify as ENVIRONMENT_MISMATCH or SOURCE_DRIFT, not as a product result.

## 5. Retry and nondeterminism policy

- Preserve the first failure.
- Do not rerun only because a test failed.
- A rerun is permitted for diagnosis only after recording the first receipt.
- Default diagnostic limit: two additional attempts (three total), same commit and environment.
- Retain all attempts and compare per-case outcomes.
- If outcomes differ, classify NONDETERMINISTIC; do not select the green run.
- More attempts require a separate documented investigation reason and owner approval.
- Do not randomize test order or change fixture values during diagnosis unless that is the explicitly named experiment.
- Any code/environment change between attempts creates a different run identity.

A test that passes after a retry does not erase the first failure.

## 6. Environment mismatch triage

Check, in order:
1. source commit/tree/blob IDs;
2. Python implementation and version;
3. OS/architecture;
4. dependency manifest hashes;
5. installed package versions;
6. environment variable presence flags (never values);
7. working directory and import path;
8. test command/runner;
9. optional-import state;
10. worker/thread environment.

If any relevant field differs, the runs are not directly comparable. Reproduce in the approved environment before classifying product behavior.

Do not add a dependency or alter the workflow to make a failing run pass without separate approval.

## 7. Test-design defect triage

Classify TEST_DESIGN_DEFECT when:
- expected output is generated by the production function under test;
- cleaner stub does not match the stated validator contract;
- a test checks only draw count but not exact graph keys/fallback;
- a test asserts graph handler non-invocation without a registry spy;
- NRM-009 uses parent monkeypatch instead of fresh process;
- fixture sequence write does not match board content;
- a test ID is not mapped to a collected method/subTest;
- a subTest label is unstable or missing;
- test shares mutable fixture state;
- a failure is caused by incorrect fixture serialization/digest rather than product behavior.

Correct the test design only within the approved test-file scope. If correction requires a new test file, dependency or runner change, stop for new approval.

## 8. External CI failure triage

The current work/** workflow triggers unit-tests, disposable PostgreSQL migration-validation and web-build.

- If unit-tests fails, G1-A stage is blocked until classified.
- If migration-validation or web-build fails, compare against pre-change workflow baseline and changed paths.
- An unchanged pre-existing external job failure may be recorded as an external blocker for stage evidence, but the overall workflow is not green and MERGE_READY remains blocked.
- A new/unexplained external job failure blocks STAGE_ACCEPTED.
- If the topic benchmark was manually dispatched and used live Groq, the run is not an acceptable no-live-provider G1 receipt.
- Do not edit workflow files or skip jobs as a workaround.

## 9. NRM-specific expected outcomes are not test failures

NRM-001–010 intentionally cause some graph draws to downgrade to text. The test passes when the expected safe downgrade occurs.

Examples:
- cleaner missing → expected text fallback, test PASS;
- cleaner returns None → expected text fallback, test PASS;
- cleaner raises ValueError → exception contained and text fallback, test PASS;
- authorization omitted → text fallback, cleaner not called, test PASS;
- malformed expression type → text fallback, cleaner not called, test PASS.

Do not classify the validator's controlled negative result as a test error if the normalizer correctly contains it.

## 10. Stage/rollback decision rules

| Finding | Stage decision | Safe action |
|---|---|---|
| G1 contract failure | FAIL | stop; fix under approved stage or request revised scope |
| product regression | FAIL | inspect/revert only to reviewed fail-closed state or forward-fix |
| baseline pre-existing | may proceed only if no new regression and all G1 cases pass | record; merge remains blocked if required CI check fails |
| test design defect | EVIDENCE_INVALID | correct test and issue new receipt |
| collection failure | BLOCKED | restore discovery without changing runner unless approved |
| environment mismatch | INCOMPLETE | rerun in exact approved environment |
| nondeterminism | BLOCKED | investigate; no retry-until-green |
| isolation violation | REJECTED | stop and security review |
| source drift | APPROVAL_STALE | refresh audit and reconfirm |

Never roll back to the pre-G1 fail-open cleaner-missing behavior.

## 11. Current state and next batch

- No baseline or post-change failure receipts exist.
- No test was run.
- No failure was classified.
- G1-A remains PENDING OWNER APPROVAL.

**Next Batch 489 — D-01 G1-A Failure Evidence Redaction, Log Retention and Privacy-Safe Review.**

- Define redaction boundaries for test logs, subprocess output and CI artifacts.
- Specify retention and access rules for receipts without storing secrets or learner data.
- Define how reviewers inspect failures while preserving source and test evidence.
- Add adversarial log-leak cases and safe diagnostic examples.
- Documentation-only; no test execution, artifact creation, source edit or CI change.
