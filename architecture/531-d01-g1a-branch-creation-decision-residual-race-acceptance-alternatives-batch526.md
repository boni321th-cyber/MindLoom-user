# D-01 G1-A Branch-Creation Decision Record, Residual-Race Acceptance Template and Alternative Workflow Evaluation — Batch 526

**Document ID:** MINDLOOM-ARCH-531  
**Research batch:** 526  
**Status:** IN_RESEARCH / DRAFT — decision framework; no owner decision or branch action created  
**Frozen main baseline:** 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Parent:** Documents 486, 496–530  
**Current state:** G1-A PENDING OWNER APPROVAL

---

## 1. Executive result

Batch 525 established that the documented GitHub REST Git References API does not expose a strict expected-current-main-SHA precondition for creating a new branch. This batch evaluates alternative workflows and defines the owner decision record needed before implementation.

No technical alternative currently proves strict atomic "main has not changed since preflight" semantics through the documented Create a reference endpoint. Some alternatives reduce exposure or change the policy meaning, but they do not remove the race.

The decision must therefore be explicit:
- keep strict conditionality as a hard requirement and block branch creation until a supported atomic mechanism is proven; or
- accept a bounded residual race with exact-SHA branch creation, pre/post checks, no-follow-on-work after drift and full evidence preservation; or
- redefine approval as pinning an immutable commit SHA rather than requiring main to remain at that SHA, if and only if the owner accepts that different product semantics.

No policy is selected by this document.

## 2. Alternatives evaluation

| Option | Mechanism | Eliminates main-ref race? | Main limitation | Status |
|---|---|---:|---|---|
| A — strict conditional create | provider create-ref with expected current main SHA | no documented support | endpoint lacks expected-old-main parameter | NOT PROVEN |
| B — REST pre/post check | GET main → POST new ref at pinned SHA → GET main | no | detects many races after the side effect | bounded-risk only |
| C — Git push with lease | push new branch with lease protecting target ref absence | no | lease protects new branch ref from overwrite, not main ref equality | does not solve |
| D — workflow serialization | serialize MindLoom's own branch actions in one queue/workflow | no | external main writers are not serialized by this queue | partial mitigation |
| E — repository write freeze | temporarily restrict main updates during operation | potentially reduces race | requires admin-level policy mutation and cannot assume all actors/integrations are covered | operationally costly; not proven |
| F — immutable commit approval | approve exact base SHA; branch from that SHA even if main later moves | changes policy semantics | work may proceed from an older snapshot; owner must accept this | possible policy alternative |
| G — stop-on-drift | pre/post checks and stop before any follow-on edit/test | no | branch side effect may still exist at stale base | strongest bounded-risk fallback |

### 2.1 Option A — strict conditional create

Not available in the documented REST endpoint contract reviewed in Batch 525. Do not invent an If-Match or expected-main-SHA parameter.

### 2.2 Option B — REST pre/post check

Provides evidence of the observed ref state before and after branch creation. It does not serialize main against the create-ref request. The created branch may exist before drift is detected.

### 2.3 Option C — Git push with lease

A lease can protect the destination ref from unexpected overwrite, but it does not prove the source main ref still equals the approved SHA. It is not a substitute for an atomic main-ref condition.

### 2.4 Option D — workflow serialization

A single-writer queue prevents two MindLoom workers from racing with each other. It does not prevent a human, external integration, GitHub App or another process from advancing main.

### 2.5 Option E — repository write freeze

Temporarily restricting writes to main could reduce the race window but:
- requires elevated permissions;
- changes repository governance state;
- may disrupt other users/automation;
- needs separate authorization and restoration proof;
- may not cover every administrator/integration path.

It is not approved or recommended without a separate repository governance design.

### 2.6 Option F — immutable commit approval

The owner may approve a precise immutable commit SHA rather than "whatever main points to at action time." Under this policy, creating a branch at the approved SHA is semantically compliant even if main advances, but the work is explicitly based on the approved snapshot, not current main.

This policy is only valid if:
- the approval summary says "based on exact commit SHA X";
- owner accepts that main may advance independently;
- no merge/rebase against current main is implied;
- any follow-on integration is separately approved;
- the branch is never silently rebased or force-updated.

### 2.7 Option G — stop-on-drift

This is the conservative operational fallback if Policy B is accepted:
- exact SHA is always used;
- preflight and post-create checks are mandatory;
- drift blocks all follow-on edits/tests;
- branch is preserved as evidence;
- no automatic deletion/force update;
- new package and approval are required for continuation.

## 3. Recommended decision hierarchy

1. If strict atomic conditionality is mandatory, select Option A as a hard blocker and do not create a branch.
2. If owner is willing to approve an immutable commit snapshot, evaluate Option F and state its semantics plainly.
3. If owner requires current-main freshness but accepts residual race, Option B + G may be considered only after explicit written risk acceptance.
4. Options C/D/E are mitigations, not proofs; they cannot be represented as eliminating the race.
5. No action proceeds while the policy is undecided.

## 4. Owner decision record template

This is a future decision schema, not a request for the owner to approve now.

Required fields:
- decision_record_id;
- repository_id and canonical repository name;
- stage_id (G1-A);
- approval_package_id and manifest_digest;
- frozen base_commit_sha and tree_sha;
- exact branch ref/name policy;
- selected policy (STRICT_BLOCK / BOUNDED_RACE / IMMUTABLE_COMMIT);
- explicit residual-risk statement;
- accepted and rejected alternatives;
- preflight requirements;
- post-create verification requirements;
- no-follow-on-work conditions;
- branch preservation/cleanup policy;
- separate write-credential scope;
- expiry and baseline drift conditions;
- owner actor reference and authentication evidence;
- decision timestamp and sequence;
- reviewer acknowledgement;
- decision schema/policy version.

If no selected policy is recorded, the result is UNDECIDED and branch creation is prohibited.

## 5. Residual-risk acceptance wording

If and only if the owner selects BOUNDED_RACE, the decision must explicitly state:

"I understand that the documented provider API does not atomically condition branch creation on main remaining at the previously observed SHA. A branch may be created at the exact approved SHA while main moves concurrently. MindLoom will verify main immediately before and after branch creation, preserve any resulting branch, stop all follow-on edits/tests when drift is detected, and require a new approval for continuation. This does not guarantee that no stale branch is created."

The owner must be able to reject this risk. Silence, a generic "allow", or readiness status is not this decision record.

## 6. No-branch fallback

If strict conditionality is required and no provider mechanism is proven:
- do not create a branch;
- keep the package in READY_FOR_OWNER_DECISION or BLOCKED_FOR_IMPLEMENTATION as appropriate;
- continue only read-only architecture review and evidence gathering;
- request provider capability clarification or a changed approval policy;
- do not create an alternate branch name to bypass the blocker;
- do not switch to local source editing outside the approved branch workflow.

## 7. Alternative workflow verification requirements

Before considering any alternative:
- inspect current official endpoint documentation;
- verify exact permission requirements;
- identify all external actors that can update main;
- prove whether the mechanism serializes those actors;
- model races and crash points;
- verify branch target SHA and ref state after the operation;
- test on a disposable repository only after separate explicit approval;
- do not use production branch operations as a test.

## 8. Findings

- ADR001 — branch race policy undecided.
- ADR002 — strict conditional create not documented.
- ADR003 — workflow serialization does not cover external writers.
- ADR004 — Git push lease protects destination ref, not main source ref.
- ADR005 — repository write freeze requires separate governance approval.
- ADR006 — immutable commit policy changes approval semantics.
- ADR007 — residual risk acceptance wording absent.
- ADR008 — no-branch fallback not acknowledged.
- ADR009 — branch creation attempted before policy decision.
- ADR010 — generic approval language misrepresented as residual-risk acceptance.

## 9. Acceptance criteria

- [ ] Options A–G are distinguished accurately.
- [ ] No mitigation is described as eliminating the race without proof.
- [ ] Owner decision record fields are complete.
- [ ] BOUNDED_RACE acceptance is explicit and informed.
- [ ] Immutable commit policy is distinguished from current-main policy.
- [ ] Strict-block no-branch fallback is defined.
- [ ] No branch or provider request is performed as a test.
- [ ] No owner decision is inferred from this document.

## 10. Current state

- Documentation-only alternative evaluation and decision framework.
- No owner decision was made.
- No API request, branch, write credential, repository policy change or source edit was performed.
- G1-A remains PENDING OWNER APPROVAL and NOT READY FOR IMPLEMENTATION.

## 11. Next batch

**Batch 527 — D-01 G1-A Full Approval/Execution Threat Model and Abuse-Case Review.**

- Consolidate threats across approval, acquisition, evidence, action execution and recovery.
- Analyze confused-deputy, replay, privilege escalation and operator-error scenarios.
- Define security control ownership and residual-risk register.
- Reconcile threat findings with the branch-race policy and no-branch fallback.
- Documentation-only; no token, branch, provider action or implementation is created.
