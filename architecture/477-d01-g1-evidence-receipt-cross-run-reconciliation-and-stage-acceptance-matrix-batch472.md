# D-01 G1 Evidence Receipt Cross-Run Reconciliation and Stage Acceptance Decision Matrix — Batch 472

**Document ID:** MINDLOOM-ARCH-477  
**Research batch:** 472  
**Status:** IN_RESEARCH / DRAFT — cross-run acceptance design; no receipt or test execution  
**Application baseline:** main `9fc8cbb210a758fcd88481487e007f64ad81f6ac`  
**Parent:** Documents 463–476  
**Approval:** G1-A/B/C remain PENDING OWNER APPROVAL

---

## 1. Executive result

A single green focused test command is not enough to accept a G1 stage. Each stage needs a linked evidence set:
1. pre-change baseline receipt;
2. stage-focused receipt;
3. full unittest regression receipt;
4. CI workflow receipt;
5. source/diff integrity review;
6. independent evidence and code review.

These receipts answer different questions and cannot substitute for one another. Focused tests prove the new contract; full-suite tests check regression; CI proves the configured workflow executed on the exact commit; source/diff review proves the change stayed within the approved scope.

The acceptance model separates:
- **EVIDENCE_VALIDATED:** receipts are structurally and semantically valid;
- **STAGE_ACCEPTED:** stage-specific tests and diff review pass with no unexplained regression;
- **MERGE_READY:** all required CI checks and owner merge permission exist;
- **DEPLOY_READY:** separate production verification and deployment approval exist.

No stage is currently accepted. No test or CI run was performed by this research.

## 2. Evidence layers and what each proves

| Evidence layer | Required artifact | Proves | Does not prove |
|---|---|---|---|
| B0 baseline | pre-change full-suite receipt | existing test state before edits | G1 correctness |
| F focused | stage-specific test receipt | direct stage contract and canonical case results | unrelated regression safety |
| R regression | post-change full-suite receipt | full Python test suite result on stage commit | browser build or production behavior |
| C CI | exact Actions run receipt | configured workflow on exact commit | test semantics beyond reported jobs |
| D diff/source | blob map, binary diff digest, path allowlist | exact changed files and source provenance | runtime correctness |
| S safety | provider/Supabase isolation, registry spy, route snapshot, captured persistence | stage-specific trust boundaries | production capacity |
| V review | independent reviewer receipt | evidence and code review completed | owner approval/merge/deploy |

A layer marked unavailable is not silently replaced by another layer.

## 3. Cross-run identity and comparison

All receipts in one stage evidence set must bind to:
- one stage ID;
- one approval ID;
- one approved base-main SHA;
- one implementation branch;
- one stage result commit SHA;
- one exact source tree SHA;
- one set of changed path/blob IDs;
- one stage fixture/version set.

### 3.1 Baseline vs stage run

The baseline receipt is captured before editing. The stage receipt is captured after the approved diff exists.

Required comparisons:
- source base SHA is the same approved SHA;
- baseline and stage commands are identical where comparison is intended;
- Python/runtime and dependency tier are equivalent;
- test inventory differences are explained by the stage's newly added tests;
- pre-existing failures are separately identified;
- no baseline failure is reclassified as a new G1 failure without evidence;
- no new failure is dismissed as "pre-existing" unless it appears in the baseline receipt with the same test identity and materially same failure signature.

### 3.2 Focused vs full suite

- Focused run must collect every required canonical case for that stage.
- Full suite must run the exact CI core command.
- A focused PASS with a full-suite failure is not a stage PASS.
- A full-suite PASS with a missing focused canonical case is not a stage PASS.
- A test skipped in the full suite but required by the stage is a blocker, even if the focused command passed.
- If a full suite contains pre-existing failures, compare exact test IDs and failure signatures to baseline; unexplained changes block stage acceptance.

## 4. Stage-specific evidence matrix

### 4.1 G1-A — normalizer default-deny

| Evidence | Required |
|---|---|
| Baseline | full `python -m unittest discover -s tests -v` receipt before edits |
| Focused | `python -m unittest tests.test_lesson_graph_normalization_safety -v` |
| Canonical cases | NRM-001–010 |
| Requirement IDs | G1-01–10; related I-01–03; FI-04–06; applicable SEC/SEC-T; BC-20 sequence regression |
| Isolation | O3 real normalizer; O6 child process blocks optional graph import; no provider/Supabase access |
| Regression | full suite, including teaching-sequence and lesson-context tests |
| CI | exact unit-tests job on stage commit; record unrelated workflow jobs separately |
| Diff | only `src/ai_engine.py` and `tests/test_lesson_graph_normalization_safety.py` |
| Acceptance | all NRM cases pass; validator/default-deny outcomes correct; math/text/sequence unchanged; no unexplained new full-suite failures |

### 4.2 G1-B — public API route execution gate

| Evidence | Required |
|---|---|
| Baseline | baseline receipt from same approved main SHA |
| Focused | `python -m unittest tests.test_api_graph_fail_closed -v` |
| Canonical cases | API-001–009 and API-011–021; GEN-001–012; CONC-001–006; relevant COMPAT-002–007 |
| Requirement IDs | G1-11–19; related I-04–13 and I-17–20; applicable SM/FI/SEC/SEC-T/BC mappings |
| Isolation | O1 route snapshot; O2 real planner/orchestrator; graph registry spy; O3 real normalizer; O5 auth/rate limit; O6 subprocess; O7/O8 concurrency |
| Required behavior | deep route copy, same object to planner/orchestrator, original nested route immutable, non-graph route identity unchanged, graph handler zero calls, real safe arithmetic retained, fixed diagnostic and status precedence |
| Regression | full unittest suite, including existing non-graph route identity and direct internal graph handler regression |
| CI | exact unit-tests job on stage commit; no workflow_dispatch topic benchmark |
| Diff | only `api/index.py` and new `tests/test_api_graph_fail_closed.py` |
| Acceptance | all required API/GEN/CONC cases pass; no hidden bypass; no unexplained full-suite regression |

API-010 is reserved for the authenticated persistence equality requirement and is completed with G1-C. Do not treat API-010 as a G1-B pass merely because the API module already exists.

### 4.3 G1-C — persistence and assessment metadata isolation

| Evidence | Required |
|---|---|
| Baseline | same approved main baseline receipt and G1-B accepted-stage receipts |
| Focused | API/persistence module and assessment-generation module commands |
| Canonical cases | API-010; PERSIST-001–008; assessment prompt projection; applicable COMPAT cases |
| Requirement IDs | G1-20; I-14–16; applicable FI-13–15/FI-20, SEC-18/SEC-T, BC-15–17 |
| Isolation | O4 captured _sb_request; no live Supabase; exact response-vs-persisted lesson comparison; prompt capture |
| Required behavior | guest zero writes, exact authenticated lesson persistence, saved=false without returned session, safe persistence exception, title/steps-only assessment prompt |
| Regression | full suite and existing assessment quota/reuse/answer-secrecy tests |
| CI | exact unit-tests job on stage commit; record unrelated workflow jobs separately |
| Diff | only `api/index.py`, `tests/test_api_graph_fail_closed.py` and `tests/test_assessment_generation_limits.py` |
| Acceptance | all persistence cases and prompt projection pass; no false save or metadata leakage; no unexplained full-suite regression |

## 5. Compatibility and unchanged regression evidence

The following remain regression-only or existing-consumer evidence:
- `REG-VOICE-001`: voice failure isolation;
- `REG-ENGINE-001`: internal direct graph handler behavior;
- `REG-SEQUENCE-001`: teaching sequence contract;
- existing non-graph route identity test in `tests/test_engine_lesson_context.py`;
- COMPAT-001 and COMPAT-006/007 retain the existing browser/E2E-only limitation described in Document 463.

No new browser guarantee is claimed. The G1 diff does not modify frontend files or add E2E tests.

## 6. Local/CI disagreement decision matrix

| Local focused | Local full suite | CI unit-tests | Interpretation | Stage decision |
|---|---|---|---|---|
| pass | pass | pass | consistent green evidence | eligible for review |
| pass | pass | fail | environment/CI discrepancy or nondeterminism | BLOCKED; investigate |
| pass | fail | pass | local regression/environment mismatch | BLOCKED; investigate; do not discard local failure |
| fail | pass | pass | focused case failure masked by broad suite/collection issue | FAIL |
| pass | pass | not run/not triggered | CI evidence absent | INCOMPLETE; no stage acceptance |
| skipped required case | pass elsewhere | pass | required test not actually exercised in one run | FAIL |
| fail then pass on retry | any | any | possible flake or nondeterminism | BLOCKED until root cause is understood |
| pass with wrong source SHA | pass | pass | evidence belongs to another snapshot | REJECTED/STALE |
| pass with unapproved path | pass | pass | scope violation | REJECTED |

Do not retry until green. Every attempt is retained and linked. A rerun is diagnostic evidence, not permission to discard a prior failure.

## 7. Existing CI workflow job reconciliation

A normal push to `work/**` triggers the existing `mindloom-tests.yml` jobs:
- unit-tests;
- migration-validation with disposable PostgreSQL;
- web-build with npm/Playwright/Next.js.

The live topic benchmark is manual-dispatch-only. A G1 stage receipt must record that it was not run. If it was manually dispatched, the receipt cannot claim no live provider access.

### 7.1 Stage acceptance vs workflow health

- The G1 unit-tests job is the primary CI result for G1 Python cases.
- Migration-validation and web-build are existing repository-wide jobs, not G1 source changes. Their outcomes must still be recorded.
- If an unrelated job fails, classify it against the pre-change baseline and exact changed paths.
- An unchanged, reproducible pre-existing failure may be recorded as an external CI blocker for stage evidence review, but it prevents MERGE_READY until the required check is green or the owner explicitly resolves the policy.
- A new or unexplained failure in any job blocks STAGE_ACCEPTED.
- Never describe the overall workflow as green when any required job is failing.
- Do not change the workflow to bypass a failing job without separate approval.

The engine dependency audit workflow is not part of a normal `work/**` push. If a later PR triggers it, record its run separately; do not claim it ran without a receipt.

## 8. Stage decision states

| State | Entry conditions | Exit |
|---|---|---|
| INCOMPLETE | one or more required evidence layers absent | acquire missing evidence |
| EVIDENCE_INVALID | receipt/schema/source/count/artifact validation fails | reject and recreate receipt |
| EVIDENCE_VALIDATED | all receipts structurally/semantically valid and source-bound | independent review |
| REVIEWED | reviewer accepts receipt integrity and diff provenance | technical stage review |
| STAGE_ACCEPTED | required stage cases pass, full-suite comparison has no unexplained regression, exact diff reviewed, all stage gates met | owner may approve next stage |
| STAGE_REJECTED | safety invariant or required case fails | fix/revise under new approval |
| MERGE_READY | all required CI checks pass, review complete, no unresolved blocker, separate merge approval available | separate merge approval |
| DEPLOY_READY | merged commit and production verification plan approved | separate deployment approval |

A stage is not accepted merely because the receipt status is REVIEWED. A stage is not merge-ready merely because it is STAGE_ACCEPTED.

## 9. Failure precedence and evidence aggregation

If any of the following occurs, the stage cannot be STAGE_ACCEPTED:
1. invalid/stale approval or source SHA;
2. unapproved changed path;
3. required canonical case absent, skipped or failed;
4. graph handler spy observes a public call;
5. original route/nested payload mutated;
6. planner/orchestrator receive different route objects;
7. execution status overwritten by graph diagnostic;
8. failed lesson receives visual_status;
9. guest persistence occurs or saved=true is false;
10. assessment prompt includes operational metadata;
11. test code reaches live provider/Supabase/network;
12. unexplained full-suite or CI regression;
13. missing/corrupt log or receipt artifact;
14. independent diff review rejects the stage.

If multiple failures occur, retain all findings and report the highest-priority source/authorization/safety failure first. Do not average results or hide failed cases behind an aggregate percentage.

## 10. Evidence set and stage acceptance record

For each stage, the final evidence index must link:
- owner approval receipt;
- pre-change baseline receipt;
- stage-focused receipt;
- full-suite receipt;
- CI workflow receipt;
- exact source blob map and diff digest;
- canonical case → test method map;
- failure and skip inventory;
- reviewer outcome;
- stage decision and unresolved external blockers.

The stage decision record should state:
- accepted/rejected/incomplete;
- exact stage and commit SHA;
- every required canonical case status;
- baseline failure comparison;
- workflow job statuses;
- diff allowlist result;
- reviewer identity/outcome;
- next-stage approval status.

No stage decision record exists yet because no implementation or test run has occurred.

## 11. Current state and next batch

- No G1 receipt exists.
- No test or CI run has been performed by this research.
- No implementation branch or source diff exists.
- G1-A/B/C remain PENDING OWNER APPROVAL.

**Next Batch 473 — D-01 G1 Stage-A Test/Source Traceability and Minimal Change Review Matrix.**

- Build the G1-A-only requirement-to-source-edit-to-test-assertion matrix.
- Separate required assertions from unchanged regression checks and environment-only evidence.
- Define exact review questions for each normalizer behavior and failure path.
- Identify any test or assertion duplication and remove ambiguity from the Stage-A acceptance boundary.
- Documentation-only; no source/test edits, test execution, receipt artifact or CI changes.
