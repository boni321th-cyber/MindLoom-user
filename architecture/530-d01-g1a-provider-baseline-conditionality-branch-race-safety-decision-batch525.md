# D-01 G1-A Provider Baseline Conditionality, Branch-Creation Race and External Action Safety Decision — Batch 525

**Document ID:** MINDLOOM-ARCH-530  
**Research batch:** 525  
**Status:** IN_RESEARCH / DRAFT — provider API capability decision; no API request or branch operation performed  
**Frozen main baseline:** 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Parent:** Documents 486, 496–529  
**Current state:** G1-A PENDING OWNER APPROVAL

---

## 1. Executive result

This batch verifies whether GitHub's documented Git References API provides an atomic condition equivalent to:

"Create this new branch only if the repository's main ref still points to the exact commit SHA that was just observed."

**Finding:** the documented REST Create a reference endpoint accepts the new fully qualified ref name and target commit SHA. Its documented response codes include Created, Conflict and Validation Failed. The endpoint documentation does not expose an expected-current-main-SHA precondition. GitHub's REST best-practices documentation says conditional requests for unsafe methods such as POST/PUT/PATCH/DELETE are not supported unless a specific endpoint documents otherwise. The Create a reference endpoint does not document such a conditional precondition.

The Update a reference endpoint accepts the new SHA and a force flag. It does not document an expected-old-SHA compare-and-swap parameter. Setting force=false prevents a non-fast-forward update; it does not prove that the old ref value is the one observed during preflight.

Therefore, a strict atomic "create only if main is still at SHA X" guarantee is **NOT PROVEN** using the documented REST Git References endpoints.

## 2. Verified provider facts

### 2.1 Get a reference

- GET endpoint returns one exact reference.
- Branch refs use the heads namespace.
- A 404 means the requested ref was not found, subject to private-resource permission ambiguity.
- Fine-grained token permission for private repository access is Contents: read.

### 2.2 Create a reference

- POST endpoint creates a reference.
- Required body fields are fully qualified ref name and target SHA.
- Documented response statuses include 201 Created, 409 Conflict and 422 Validation Failed.
- Fine-grained token permission requires Contents: write.
- No documented expected-main-SHA or If-Match precondition appears in the endpoint parameter contract.

### 2.3 Update a reference

- PATCH endpoint updates the reference to a supplied SHA.
- The force parameter defaults to false; false ensures the update is a fast-forward update rather than overwriting work.
- The endpoint documents no expected-old-SHA parameter.
- Fine-grained token permission requires Contents: write.

### 2.4 Conditional request limitation

GitHub REST API best practices describe ETag/Last-Modified conditional GET requests and state that conditional requests for unsafe methods are not supported unless specifically documented for an endpoint. The Create a reference endpoint does not document a conditional-create contract.

References:
- GitHub REST API endpoints for Git references: https://docs.github.com/en/rest/git/refs
- GitHub REST API best practices, conditional requests: https://docs.github.com/en/rest/using-the-rest-api/best-practices-for-using-the-rest-api

## 3. Race analysis

Let:
- M0 = expected main SHA frozen in approval;
- M1 = main SHA observed immediately before branch creation;
- B = newly created feature branch target SHA.

Desired precondition:
- M1 = M0 atomically at the exact remote create-ref operation.

Available documented behavior:
- GET main → observe M1;
- POST new ref with target SHA M0;
- GET new ref → observe B;
- GET main again → observe M2.

This detects many races but cannot prevent:
1. main moves from M0 to M1 after the last preflight GET;
2. branch creation succeeds at M0;
3. post-create GET observes M1;
4. the branch is now stale relative to current main.

A race can also occur after the post-create main read. The check is an observation, not a lock on the branch.

## 4. Normative safe protocol

### 4.1 Before branch creation

1. Re-read the exact full main ref.
2. Require observed SHA equals the frozen approval base_commit_sha.
3. Verify approval state, expiry, scope digest, state_version and fencing_epoch.
4. Verify branch name is unique and exactly bound to the approved package.
5. Commit an action intent with expected target SHA and immutable scope.
6. Recheck approval/fencing immediately before the provider request.
7. Create the new branch at the exact frozen commit SHA; never substitute a newer SHA automatically.

### 4.2 After branch creation

1. Read the exact new full ref.
2. Require its target SHA equals the frozen expected SHA.
3. Re-read main.
4. If main no longer equals the frozen expected SHA:
   - preserve the created branch and provider receipt;
   - mark the snapshot/action STALE or HISTORICAL_ONLY according to the action lifecycle;
   - do not edit files, commit, run tests or create a PR;
   - do not force-update or delete the branch;
   - prepare a recovery record and request owner decision for a new package/approval.
5. If main still equals the expected SHA:
   - record the observed stable window;
   - proceed only after a fresh authorization/action gate for the next operation.
6. Before every later source edit or test action, re-read main and verify approval freshness again.

This protocol reduces the race window and prevents follow-on work after detected drift. It does not make the remote branch creation atomic with main.

## 5. Strict-safety decision

Two policies are possible:

### Policy A — strict no-stale-branch creation

Requirement: branch creation must be atomically conditional on main still pointing to the approved SHA.

Status: NOT PROVEN with the documented GitHub REST Create a reference/Update a reference contract.

Consequence: if this is a hard requirement, G1-A branch creation remains blocked until a provider-supported atomic conditional mechanism is documented and independently verified.

### Policy B — bounded race with mandatory post-check and no-follow-on-work

Requirement:
- branch is created only at the exact frozen SHA;
- main is checked immediately before and after creation;
- any detected drift stops all follow-on edits/tests;
- residual race is disclosed to owner;
- no force update/delete is attempted;
- new approval is required to continue from a changed baseline.

Status: technically feasible as a documented best-effort protocol, but requires explicit owner/security acceptance of the residual race before implementation.

No policy is selected on the user's behalf. The strict policy remains default until the owner explicitly accepts Policy B.

## 6. Permission consequence

The acquisition adapter must remain read-only:
- Get reference requires Contents: read.
- Create reference requires Contents: write.
- Update reference requires Contents: write.

Therefore branch creation MUST NOT be performed by the evidence acquisition adapter. If a later separately approved action executor is created, it requires a distinct short-lived credential with only the required write scope and must not be mounted into the verifier/acquisition process.

The exact effective permission of any connected credential has not been inspected in this batch.

## 7. Branch ownership and provenance

A branch created for an action must record:
- exact full ref;
- repository ID;
- expected base commit SHA;
- observed main SHA before creation;
- created branch target SHA;
- observed main SHA after creation;
- action_id and approval_id;
- admission state_version/fencing_epoch;
- provider response/request ID;
- creation time and actor reference;
- stable-window result;
- residual race acceptance decision.

A branch with the expected name but unknown provenance is not automatically owned by the action. A branch at an unexpected SHA is a conflict. Never force-update or delete it during recovery.

## 8. Stop conditions

Stop before branch creation if:
- approval is absent/revoked/stale/expired/invalid;
- main SHA differs from frozen base;
- scope/branch name is ambiguous;
- credential write permission is not separately authorized;
- action intent is missing;
- provider endpoint semantics are not verified.

Stop after branch creation if:
- branch target SHA differs from expected SHA;
- main moved during the observed window;
- remote response is ambiguous;
- approval/fencing epoch changed;
- branch provenance cannot be established.

No source edit, test dispatch, PR, merge or deployment may follow a stop condition.

## 9. Findings

- BRR001 — strict conditional create-ref requirement not supported by documented endpoint contract.
- BRR002 — main ref moved between preflight and create-ref.
- BRR003 — created branch target SHA differs from approved base.
- BRR004 — main ref moved between pre- and post-create observations.
- BRR005 — branch exists but provenance/action ownership is unknown.
- BRR006 — create-ref attempted using read-only acquisition credential.
- BRR007 — write credential scope exceeds separately approved action.
- BRR008 — follow-on edit/test attempted after baseline drift.
- BRR009 — force update/delete proposed as race repair.
- BRR010 — residual race not disclosed to owner.

## 10. Acceptance criteria

- [ ] Provider endpoint parameter/permission behavior is rechecked against current official docs at implementation time.
- [ ] Strict atomic conditional-create claim is not made without documented provider support.
- [ ] Branch is created only at exact frozen SHA.
- [ ] Pre-create and post-create main observations are recorded.
- [ ] Any detected drift blocks follow-on edits/tests.
- [ ] No force update or deletion is used as recovery.
- [ ] Acquisition adapter remains read-only.
- [ ] Any write credential is separate and separately approved.
- [ ] Residual race is explicitly accepted by owner if Policy B is selected.
- [ ] No branch/API request/source edit/test/PR/merge/deploy is performed in this research batch.

## 11. Current state

- Documentation-only provider capability decision.
- No GitHub API request, branch creation, token inspection, permission change or source edit was performed.
- Strict conditional branch creation remains NOT PROVEN.
- G1-A remains PENDING OWNER APPROVAL and NOT READY FOR IMPLEMENTATION.

## 12. Next batch

**Batch 526 — D-01 G1-A Branch-Creation Decision Record, Residual-Race Acceptance Template and Alternative Workflow Evaluation.**

- Compare strict-block and bounded-race policies against product/security requirements.
- Define owner decision record fields and required disclosures.
- Evaluate whether any supported provider workflow offers a stronger conditional operation without assuming undocumented behavior.
- Define no-branch fallback if strict conditionality is mandatory.
- Documentation-only; no owner decision, branch, API request or implementation is created.
