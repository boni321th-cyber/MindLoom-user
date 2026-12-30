# D-01 G1-A Stage-A Evidence Index and Review Handoff Checklist — Batch 491

**Document ID:** MINDLOOM-ARCH-496  
**Research batch:** 491  
**Status:** IN_RESEARCH / DRAFT — evidence index design; no receipt/artifact exists  
**Application baseline:** main 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Parent:** Documents 470, 474, 476, 488–495  
**Approval:** G1-A remains PENDING OWNER APPROVAL

---

## 1. Executive result

A G1-A reviewer should receive one evidence index that points to all required receipts and safe artifacts without copying raw logs or expanding the code diff.

The index must make missing evidence obvious. It must distinguish:
- required and verified;
- required but missing;
- expired or inaccessible;
- not applicable;
- blocked by owner permission.

No evidence index is created for a real run because no implementation or test run exists.

## 2. Evidence index schema

| Field | Required | Description |
|---|---:|---|
| index_id | yes | stable stage evidence index ID |
| stage | yes | G1-A |
| approval_id | yes | exact owner approval receipt |
| approved_main_sha | yes | source baseline bound to approval |
| implementation_branch | yes | fresh branch from approved main |
| stage_commit_sha | yes | commit containing reviewed G1-A patch |
| source_tree_sha | yes | tree used for tests |
| source_blobs | yes | AIEngine and normalizer test blob IDs |
| preflight_receipt | yes | branch/clean-tree/source check |
| baseline_receipt | yes | pre-edit full unittest run |
| focused_receipt | yes | normalizer test run |
| sequence_receipt | yes | teaching-sequence regression run |
| full_suite_receipt | yes | post-change full unittest run |
| ci_receipt | yes | exact CI workflow run |
| diff_receipt | yes | changed path list, binary diff digest, reviewer |
| privacy_receipt | yes | redaction and artifact checks |
| canonical_case_map | yes | NRM-001–010 → collected test IDs |
| artifacts | yes | safe artifact refs/digests or explicit NOT_RETAINED |
| reviewer | yes | independent reviewer outcome |
| decision | yes | INCOMPLETE / REVIEWED / STAGE_ACCEPTED / REJECTED |
| open_blockers | yes | unresolved issues and external blockers |

An index must not contain raw logs, secrets, learner data or private request payloads.

## 3. Required evidence completeness matrix

| Evidence | Required for handoff? | If absent |
|---|---:|---|
| valid G1-A approval | yes | no implementation |
| fresh branch preflight | yes | no source edit |
| exact source/test blob lock | yes | stale/block |
| pre-change baseline receipt | yes | no post-change comparison |
| NRM-001–010 focused receipt | yes | no stage acceptance |
| strict validator-return negatives | yes | no stage acceptance |
| axis regression receipt | yes | no stage acceptance |
| teaching-sequence receipt | yes | no stage acceptance |
| NRM-009 child process receipt | yes | no stage acceptance |
| full unittest receipt | yes | no stage acceptance |
| exact CI workflow receipt | yes | no stage acceptance |
| diff/path review | yes | no stage acceptance |
| privacy/redaction review | yes | no reviewer handoff |
| independent reviewer outcome | yes | no stage acceptance |

A receipt may be NOT_APPLICABLE only when the stage matrix explicitly says so. None of the listed G1-A evidence items is optional.

## 4. Evidence reference rules

Each referenced receipt must include:
- receipt ID;
- source commit/tree;
- receipt digest;
- status;
- artifact references and digests;
- created timestamp;
- supersession/expiry state.

Do not link a mutable "latest run" page as the only evidence reference. Link the exact run ID/attempt and exact commit SHA.

If a sanitized log is retained, reference the restricted artifact ID and digest. If logs are not retained, state NOT_RETAINED with the approved reason and retain safe summary metadata. Do not claim artifact verification when the artifact was not available.

## 5. Review handoff order

1. Approval and source-baseline receipt.
2. Branch preflight and clean-tree proof.
3. Pre-change baseline receipt.
4. Exact diff and changed-path allowlist.
5. NRM-001–010 focused results.
6. Validator-return negatives and internal positive control.
7. Four axis regression results.
8. Five teaching-sequence regression results.
9. NRM-009 child-process receipt.
10. Full unittest result and baseline-delta comparison.
11. CI unit-tests job and unrelated workflow job status.
12. Privacy/redaction and artifact integrity.
13. Reviewer outcome and open blockers.

This order follows dependency: source/approval identity first, then implementation diff, then behavior, then regression and CI, then privacy/review.

## 6. Missing, expired and inaccessible artifact rules

| Condition | Index state | Stage decision |
|---|---|---|
| required receipt missing | INCOMPLETE | no acceptance |
| receipt stale | STALE | no acceptance; re-run/revalidate |
| receipt superseded | follow new receipt only | old receipt not used |
| artifact expired with safe receipt metadata | EXPIRED_ARTIFACT | reviewer decides whether re-run required; no digest re-verification claim |
| artifact inaccessible | ACCESS_BLOCKED | no review completion |
| artifact digest mismatch | COMPROMISED | reject evidence |
| raw log contains sensitive data | PRIVACY_BLOCKED | stop sharing; incident process |
| CI run missing | CI_MISSING | no stage acceptance |
| source commit differs across receipts | SOURCE_MISMATCH | reject index |

No missing item can be replaced by a narrative claim that a test "should pass".

## 7. Reviewer decision checklist

- [ ] Approval and base SHA match.
- [ ] Branch ancestry and source tree match.
- [ ] Only the two approved paths changed.
- [ ] Diff digest verifies.
- [ ] All NRM IDs map to collected tests.
- [ ] Every required NRM case passed.
- [ ] Validator negative/positive controls are distinct.
- [ ] Axis regressions passed.
- [ ] Teaching-sequence tests passed unchanged.
- [ ] Child-process import proof is genuine.
- [ ] Full suite has no unexplained new regression.
- [ ] CI unit-tests job ran on exact stage commit.
- [ ] External CI jobs are separately classified.
- [ ] No live provider/Supabase access from G1-A tests.
- [ ] No secrets/learner data in receipts/logs.
- [ ] Artifacts and digests are accessible and verified.
- [ ] No unresolved safety or scope issue remains.

## 8. Stage decision outcomes

- **INCOMPLETE:** required evidence missing.
- **REVIEWED:** receipt/diff evidence integrity accepted, but stage gates not all accepted.
- **STAGE_ACCEPTED:** every required G1-A case passes, no unexplained regression exists, diff scope is exact and independent review accepts.
- **STAGE_REJECTED:** safety contract, scope or required tests fail.
- **STALE:** source, approval or artifact identity no longer matches.

STAGE_ACCEPTED does not authorize G1-B, PR creation, merge or deployment. G1-B requires a separate owner approval. Merge and deployment remain independent gates.

## 9. Current state

- No evidence index or receipt exists.
- No branch or patch exists.
- No test or CI run was performed.
- G1-A remains PENDING OWNER APPROVAL.

## 10. Next batch

**Batch 492 — D-01 G1-A Review Handoff Dry-Run and Evidence Completeness Simulation.**

- Simulate a complete synthetic evidence index and several missing/stale-artifact cases.
- Verify the index catches missing NRM cases, mismatched commits and expired logs.
- Define exact reviewer handoff summary without fabricating a real test result.
- Confirm stage acceptance cannot be inferred from incomplete evidence.
- Documentation-only; no real receipt, artifact, branch, source/test edit or test execution.
