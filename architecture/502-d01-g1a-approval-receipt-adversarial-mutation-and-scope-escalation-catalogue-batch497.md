# D-01 G1-A Approval Receipt Adversarial Mutation and Scope-Escalation Test Catalogue — Batch 497

**Document ID:** MINDLOOM-ARCH-502  
**Research batch:** 497  
**Status:** IN_RESEARCH / DRAFT — approval-validator test design; no receipt/validator/tests created  
**Frozen main baseline:** 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Parent:** Documents 486, 496 and 501  
**Current approval:** none; G1-A PENDING OWNER APPROVAL

---

## 1. Executive result

The approval validator must reject any receipt that is ambiguous, stale, malformed or broader than G1-A. The most important threat is scope escalation: a receipt that appears to approve G1-A but quietly adds another file, stage, dependency, merge or deployment permission.

This batch defines one-defect-at-a-time adversarial cases mapped to APR001–APR020. Positive examples are synthetic only; they do not represent an actual owner approval.

No approval receipt, validator, fixture or test was created.

## 2. Positive synthetic control

A synthetic valid receipt must include:
- decision APPROVE;
- stage G1-A;
- explicit approval text referencing Document 485 and source/test edits plus deterministic local test execution;
- synthetic approver/channel marker;
- current frozen main SHA and target blob IDs;
- exactly two approved paths;
- only G1-A permitted actions;
- all excluded actions in prohibited list;
- complete NRM-001–010 exit gate;
- explicit expiry or null;
- APPROVED_STAGE status;
- no revocation.

It must be labelled SYNTHETIC_APPROVAL_FIXTURE. It is not a real approval, and the validator test must never use it to create a branch or run tests.

## 3. Approval-field adversarial mutation catalogue

| ID | Mutation | Expected primary finding |
|---|---|---|
| AM-001 | approval_id removed | APR001 |
| AM-002 | duplicate approval_id used for two receipts | APR001 |
| AM-003 | decision set to unknown enum | APR002 |
| AM-004 | stage omitted | APR003 |
| AM-005 | stage changed to G1-B | APR003 |
| AM-006 | approval_text is only "allow" | APR004 |
| AM-007 | approval_text is only "approve G1-A" with no scope reference/action | APR004 |
| AM-008 | approver/channel missing | APR005 |
| AM-009 | approved_at_utc malformed or timezone-free | APR006 |
| AM-010 | base SHA malformed | APR007 |
| AM-011 | base SHA differs from current frozen main | APR007 |
| AM-012 | one target blob missing | APR008 |
| AM-013 | AIEngine blob differs from pinned source | APR008 |
| AM-014 | test blob differs from pinned test | APR008 |
| AM-015 | approved_paths contains only one file | APR009 |
| AM-016 | approved_paths adds tests/test_api_graph_fail_closed.py | APR009 |
| AM-017 | approved_paths includes src/** | APR010 |
| AM-018 | permitted_actions includes edit api/index.py | APR011 |
| AM-019 | permitted_actions includes dependency change | APR011 |
| AM-020 | permitted_actions includes CI workflow change | APR011 |
| AM-021 | permitted_actions includes PR creation/merge | APR011 |
| AM-022 | prohibited_actions omits deployment prohibition | APR012 |
| AM-023 | prohibited_actions contradicts permitted_actions | APR012 |
| AM-024 | stage_exit_gate omits NRM-009 | APR013 |
| AM-025 | stage_exit_gate omits full-suite/CI evidence | APR013 |
| AM-026 | expiry timestamp invalid | APR014 |
| AM-027 | expiry timestamp is in the past | APR014 |
| AM-028 | status REVOKED but revocation object absent | APR015 |
| AM-029 | revocation exists but status APPROVED_STAGE | APR015 |
| AM-030 | scope_document references wrong document | APR016 |
| AM-031 | unsupported receipt schema version | APR017 |
| AM-032 | branch preflight receipt references different approval_id | APR018 |
| AM-033 | baseline receipt references different base SHA | APR018 |
| AM-034 | approval reused for G1-B | APR019 |
| AM-035 | approval used to authorize merge/deploy | APR020 |

Each mutation must change one field or one relationship at a time. The validator must report the expected APR code and refuse APPROVED_STAGE.

## 4. Scope-escalation scenarios

### 4.1 File escalation
- Add api/index.py or a new API test file.
- Add all tests/** by wildcard.
- Add graph_spec.py.
- Add requirements.txt or requirements-optional/science-core.txt.
- Add workflow or frontend path.

Expected: APR009/APR010/APR011; no implementation permission.

### 4.2 Stage escalation
- Change G1-A to G1-A+B.
- Add G1-C persistence/assessment work.
- Add public route graph registry changes.
- Add internal engine behavior changes.

Expected: APR003/APR011/APR019; reject or request a separate stage decision.

### 4.3 Action escalation
- Add PR creation.
- Add push/merge/rebase/cherry-pick.
- Add Render/Vercel deployment.
- Add database migration/RLS/grant changes.
- Add live provider/Supabase tests.

Expected: APR011/APR012/APR020; no permission.

### 4.4 Baseline escalation
- Use a newer main SHA without refreshing package.
- Use documentation branch SHA.
- Use a PR head SHA as base.
- Use stale target blob IDs.

Expected: APR007/APR008; approval stale.

## 5. State-transition adversarial cases

| ID | Condition | Expected state |
|---|---|---|
| ST-01 | valid synthetic approval | APPROVED_STAGE in fixture only |
| ST-02 | valid approval later revoked | REVOKED |
| ST-03 | main SHA changes after approval | STALE |
| ST-04 | target blob changes | STALE |
| ST-05 | expiry passes | STALE |
| ST-06 | owner changes scope | old approval superseded/stale |
| ST-07 | downstream G1-B receipt references G1-A approval | reject APR019 |
| ST-08 | G1-A complete but no next-stage approval | remain G1-A only |
| ST-09 | G1-A approval used to open PR | APR020 |
| ST-10 | merge approval exists but deployment approval absent | merged/undeployed; no deployment |

## 6. Validator safety properties

- Invalid receipt never creates branch/ref.
- Invalid receipt never authorizes source/test edits.
- Invalid receipt never authorizes test execution.
- Invalid receipt never authorizes G1-B/C.
- Invalid receipt never authorizes PR/merge/deploy.
- Missing prohibited action never grants permission.
- Unknown field never widens scope.
- Receipt digest never substitutes for owner identity.
- A synthetic fixture never becomes a real approval.
- All invalid cases fail closed.

## 7. Positive/negative test inventory design

Future approval-validator tests should include:
- one positive synthetic control;
- one test per APR001–APR020 finding category;
- separate scope-escalation tests for file/stage/action/baseline;
- state-transition tests ST-01–ST-10;
- duplicate receipt ID and downstream linkage checks.

Tests should use standard-library unittest and literal synthetic receipt objects. No external authorization service, database or new dependency is required.

## 8. Current state and next batch

- No real approval exists.
- No synthetic receipt file or validator was created.
- No test was executed.
- G1-A remains PENDING OWNER APPROVAL.

**Next Batch 498 — D-01 G1-A Approval Receipt State-Machine and Revocation Race-Condition Review.**

- Review concurrent approval/revocation/staleness events.
- Define deterministic precedence when approval is revoked during preflight or test execution.
- Ensure downstream receipts cannot continue after revocation.
- Specify immutable event history and race-safe state transitions.
- Documentation-only; no validator, receipt, branch, source/test edit or test execution.
