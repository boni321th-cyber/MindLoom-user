# D-01 G1-A Review Handoff Dry-Run and Evidence Completeness Simulation — Batch 492

**Document ID:** MINDLOOM-ARCH-497  
**Research batch:** 492  
**Status:** IN_RESEARCH / DRAFT — synthetic evidence-index simulation; no real receipt or artifact  
**Application baseline reference:** main 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Parent:** Documents 470, 476, 488–496  
**Approval:** G1-A remains PENDING OWNER APPROVAL

---

## 1. Executive result

This batch dry-runs the evidence index logic using clearly labelled synthetic states. The purpose is to prove that missing cases, mismatched commits, expired artifacts, invalid approval and incomplete CI evidence cannot be promoted to stage acceptance.

Every example below is synthetic. It does not describe an actual test run, branch, receipt, CI result or owner approval.

## 2. Synthetic complete-index shape

A synthetic complete index contains placeholders for:
- approval receipt;
- preflight receipt;
- baseline receipt;
- focused NRM receipt;
- teaching-sequence receipt;
- full-suite receipt;
- CI workflow receipt;
- diff receipt;
- privacy receipt;
- canonical case map;
- reviewer receipt.

All IDs are prefixed SYNTHETIC. No real Git SHA, run ID, receipt ID or digest is invented as evidence.

A synthetic index can demonstrate schema completeness but cannot become STAGE_ACCEPTED. Only real receipts bound to the approved implementation commit can support that decision.

## 3. Completeness simulation matrix

| ID | Synthetic condition | Expected index state | Stage decision |
|---|---|---|---|
| SIM-01 | all required receipt placeholders present and internally consistent | STRUCTURALLY_COMPLETE | not a real stage result |
| SIM-02 | NRM-009 case missing | INCOMPLETE | no acceptance |
| SIM-03 | NRM-001–010 present but one canonical ID maps to no collected method | INCOMPLETE | no acceptance |
| SIM-04 | baseline receipt missing | INCOMPLETE | no baseline comparison |
| SIM-05 | focused receipt missing | INCOMPLETE | no acceptance |
| SIM-06 | full-suite receipt missing | INCOMPLETE | no acceptance |
| SIM-07 | CI receipt missing | CI_MISSING | no acceptance |
| SIM-08 | diff receipt includes api/index.py | SCOPE_REJECTED | no acceptance |
| SIM-09 | branch is docs/mindloom-architecture-plan | SOURCE_REJECTED | no acceptance |
| SIM-10 | source tree SHA differs across focused and full-suite receipts | SOURCE_MISMATCH | reject index |
| SIM-11 | one target blob differs from approved blob | STALE | reconfirm approval |
| SIM-12 | sanitized artifact expired | EXPIRED_ARTIFACT | reviewer decides re-run; no digest re-verification claim |
| SIM-13 | artifact digest mismatch | COMPROMISED | reject evidence |
| SIM-14 | receipt is reviewed but one required case is skipped | REVIEWED / BLOCKED | no stage acceptance |
| SIM-15 | local focused run passes but CI unit-tests fails | CI_DISAGREEMENT | blocked |
| SIM-16 | first run fails and later rerun passes | NONDETERMINISTIC | blocked; retain all attempts |
| SIM-17 | baseline failure repeats with identical signature | BASELINE_PREEXISTING | record; no green-suite claim |
| SIM-18 | provider/Supabase access flag is true | ISOLATION_VIOLATION | reject stage evidence |
| SIM-19 | owner approval missing but all synthetic receipts are marked pass | APPROVAL_MISSING | no implementation/stage acceptance |
| SIM-20 | all required real evidence passes on exact commit and diff review accepts | ELIGIBLE_FOR_STAGE_ACCEPTANCE | reviewer/owner decision required |

## 4. Reviewer handoff simulation

### 4.1 Synthetic handoff summary

```text
Stage: G1-A
Approval: SYNTHETIC_APPROVAL — not real
Base SHA: SYNTHETIC_BASE — not real
Implementation branch: SYNTHETIC_BRANCH — not created
Stage commit: SYNTHETIC_COMMIT — not created
Changed paths: [src/ai_engine.py, tests/test_lesson_graph_normalization_safety.py]
NRM-001–010: NOT RUN
Axis regression: NOT RUN
Teaching-sequence regression: NOT RUN
Optional-import child process: NOT RUN
Full unittest suite: NOT RUN
CI workflow: NOT RUN
Diff review: NOT RUN
Privacy review: NOT RUN
Stage decision: INCOMPLETE
```

The handoff summary must never use PASS or STAGE_ACCEPTED while results are NOT RUN.

### 4.2 Actual handoff after a future approved run

The real handoff must replace every placeholder with:
- exact receipt IDs;
- exact commit/tree/blob IDs;
- exact test collection and result counts;
- verified digests;
- exact Actions run ID/attempt;
- reviewer outcome.

Do not copy synthetic example values into a real receipt.

## 5. Expired and missing artifact handling

- An expired artifact is not treated as a digest mismatch; it is unavailable and must be marked expired.
- A digest mismatch is a compromise/integrity failure.
- Missing artifact metadata is incomplete evidence.
- A receipt can remain historically valid even when its artifact expires, but it cannot be re-verified from unavailable bytes.
- If an artifact is required to resolve a stage failure, rerun the relevant test under a valid approval and create a new receipt.
- Do not edit the old receipt to point at a new artifact.

## 6. Approval and stage-state simulation

| Evidence | Approval | Expected state |
|---|---|---|
| complete synthetic index | missing | APPROVAL_MISSING |
| complete real receipts | stale | STALE |
| complete real receipts | valid | EVIDENCE_VALIDATED |
| evidence validated, no reviewer | pending review | REVIEW_REQUIRED |
| reviewer accepts integrity only | valid | REVIEWED |
| required cases pass, diff and full-suite/CI gates pass | valid | eligible for STAGE_ACCEPTED |
| stage accepted, no G1-B approval | G1-B blocked | stop at G1-A |
| G1-A accepted, merge permission absent | merge not approved | remain unmerged |

## 7. Handoff completeness checklist

- [ ] Real approval exists and matches the stage.
- [ ] Real branch preflight exists.
- [ ] Baseline receipt is linked.
- [ ] NRM-001–010 all have collected test identities.
- [ ] Additional validator-return negatives are mapped.
- [ ] Four axis tests are included.
- [ ] Five teaching-sequence tests are included.
- [ ] NRM-009 child process is proven.
- [ ] Full suite receipt exists.
- [ ] CI unit-tests run matches stage commit.
- [ ] External CI jobs are classified.
- [ ] Diff path allowlist passes.
- [ ] All artifacts are accessible or explicitly expired/not retained.
- [ ] Digests verify.
- [ ] Privacy scan passes.
- [ ] Independent reviewer outcome exists.
- [ ] No unresolved safety blocker remains.

## 8. Current real-world state

The real evidence index remains uncreated because:
- no G1-A approval exists;
- no implementation branch exists;
- no source/test patch exists;
- no tests or CI run have been performed;
- no evidence artifacts exist.

## 9. Next batch

**Batch 493 — D-01 G1-A Owner-Facing Approval Summary and Implementation Stop/Go Gate.**

- Consolidate the current G1-A approval package into a concise owner-facing summary.
- Ensure the decision is only G1-A and does not imply G1-B/C or merge/deploy permission.
- Define the exact go/no-go response transition.
- Recheck the current main/source baseline before any future decision.
- Documentation-only; no approval request, branch, source/test edit or test execution.
