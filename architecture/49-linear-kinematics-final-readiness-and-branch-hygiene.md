# 49 — Final Pre-Implementation Readiness, Evidence Checklist & Branch Hygiene

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** Final Pre-Coding Readiness Review  
**Document ID:** MINDLOOM-KINEMATICS-READINESS-049  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — readiness review; implementation not authorized  
**Parent documents:** 00–48, canonical baseline: 40; latest integrated audits: 47–48  
**Repository:** boni321th-cyber/MindLoom-user  
**Branch:** docs/mindloom-architecture-plan  
**Scope:** consolidate all first-slice decisions, evidence, implementation blockers, branch hygiene and separate approval gates into one final readiness checklist.  
**Change type:** Documentation only. No application code, tests, dependencies, database, merge or deployment changed.

---

## 0. Final verdict

<badge color="warning">NOT READY FOR IMPLEMENTATION</badge>

The linear_kinematics first slice is now comprehensively researched and documented. It is ready for owner/domain decision review, but not for coding, merge or deployment.

Why implementation is still blocked:
- input magnitude/precision scope is not approved;
- accepted unit and semantic alias set is not approved;
- independent oracle and tolerance implementation do not exist;
- complete output validation is not wired;
- Runtime Admission is not integrated into the real handler path;
- learner-visible release and numeric claim binding are not enforced;
- payload limits and persistence budgets are provisional;
- idempotency and save-failure recovery are not implemented;
- target CI/Render dependency and resource evidence is missing.

No architecture document can substitute for these implementation/runtime facts.

---

## 1. Evidence status at this checkpoint

| Area | Current evidence | Status |
|---|---|---|
| 25 Subject Engine architecture | 25-engine ownership and registry contracts documented | DRAFT |
| 58 capability inventory | Capability/dependency/readiness matrix documented | Source inventory; not production readiness |
| 58 capability oracle plan | Oracle strategies and resource protocol documented | Not executed |
| linear_kinematics handler | Source-confirmed finite/bool/time checks and formula | Implemented source; correctness envelope incomplete |
| Input schema | Pydantic v2 contract proposal | Not implemented |
| Output schema | Full output contract proposal | Not enforced |
| Independent oracle | Fraction/Decimal design and fixtures | Not implemented or run |
| Runtime Admission | Design and lifecycle contract | Not integrated at this capability boundary |
| Quantity grounding | QuestionRouter source audit and gold-corpus design | Existing numeric-presence check only; no gold evaluation run |
| Unit normalization | Exact-rational unit table proposal | Owner approval pending; not implemented |
| Lesson release | Server envelope and numeric-claim binding design | Not implemented |
| Frontend release state | UI contract and E2E plan | Not implemented |
| Persistence reliability | Failure/idempotency contract | Not implemented |
| Payload budgets | Candidate byte limits and storage headroom | Unmeasured |
| FastAPI body cap | Native feature/version research | Runtime version unverified |
| Target resource profile | CPU/RSS/latency/concurrency | Unknown |
| Production eligibility | No complete evidence tuple | Not established |

---

## 2. Owner decisions still open

The following decisions must be explicitly approved or deferred with a safe interim behavior:

| ID | Decision | Recommended interim behavior |
|---|---|---|
| D01 | Educational numeric magnitude/exponent/significant-digit bounds | Do not release numerical capability until bounds are approved |
| D03 | Decimal-intent preservation | Preserve raw lexeme in evidence; do not claim exact decimal semantics until specified |
| D04 | Unit conversion scope | SI-only until rational conversion table is approved |
| D05 | One-dimensional sign/axis convention | Explicit signed values only; clarify semantic deceleration |
| D06 | English/Bangla semantic aliases | No unreviewed semantic zero/sign inference |
| D09 | Signed-zero display | Preserve evidence; defer display normalization decision |
| D10 | Runtime oracle frequency | CI corpus mandatory; no verified release until current oracle evidence exists |
| D11 | Provisional calculation display | Block until disclosure and post-generation checks are implemented and approved |
| D12 | Guest evidence retention | No raw guest evidence persistence by default |
| D13 | Persistence failure behavior | Never claim saved/auditable without confirmed evidence write |

These are owner/domain/product decisions. Engineering must not silently select values and present them as approved.

---

## 3. Mandatory engineering invariants

These are not optional:
- no guessed numeric values;
- no field assignment by number order or numeric multiset alone;
- no unsupported unit/dimension conversion;
- no unreviewed sign inference;
- no boolean/string/null/non-finite numeric inputs;
- no unknown input/output keys;
- full output schema before numerical verification;
- validate all three numeric outputs and all echoed/formula/assumption fields;
- independent oracle separate from production handler;
- version/digest-bound evidence;
- no stale oracle pass;
- no model-generated verification state;
- no frontend inference from HTTP success;
- no blocked result in lesson context;
- no unbounded request/response/storage payload;
- no telemetry failure turning a confirmed lesson save into a 5xx;
- no duplicate persisted lesson for a retried idempotency key;
- no provider/model diagnostic leakage;
- no merge or deployment without separate approval.

---

## 4. Required implementation exit criteria

### Gate A — Domain contract freeze
- [ ] Numeric scope and bounds approved.
- [ ] Decimal-intent policy approved.
- [ ] Unit table and aliases approved.
- [ ] Sign/axis and semantic rules approved.
- [ ] Zero-time and signed-zero display rules approved.
- [ ] Provisional release policy approved.
- [ ] Guest evidence retention and persistence failure policy approved.

### Gate B — Source and contract freeze
- [ ] Exact source SHAs refreshed on the implementation base.
- [ ] QuantityEvidence names/offsets frozen.
- [ ] Pydantic input/output schema generated using exact target version.
- [ ] CapabilitySpec compatibility and legacy manifests tested.
- [ ] Canonical release state/envelope and error codes frozen.
- [ ] FastAPI/Starlette resolved versions recorded.
- [ ] Request/response/persistence byte limits selected from measurements.

### Gate C — Implementation evidence
- [ ] Route preservation integration test.
- [ ] Quantity grounding gold corpus with zero false accepts on unsafe cases.
- [ ] Strict Pydantic input/output validation.
- [ ] Runtime Admission rejection tests prove handler is not called.
- [ ] Fraction/Decimal oracle and reviewed tolerance.
- [ ] Full output tampering/extra/size tests.
- [ ] Post-generation numeric claim and disclosure checks.
- [ ] API/UI release envelope tests.
- [ ] Persistence/idempotency/RLS/size tests.
- [ ] CI and target runtime parity.
- [ ] Resource benchmarks and rollback rehearsal.
- [ ] Independent reviewer sign-off.

No gate is marked complete by this document.

---

## 5. Controlled implementation order

After owner approval, use a new implementation branch from the latest main:

1. Route preservation and explicit-subject compatibility.
2. QuantityEvidence and deterministic SI normalization.
3. Pydantic input/output models for Physics linear_kinematics only.
4. Complete output validation before domain checks.
5. Independent Fraction/Decimal oracle and tolerance.
6. Runtime Admission at the actual orchestrator boundary.
7. Server-side release envelope and post-generation numeric/disclosure checks.
8. Frontend release notice and canonical result rendering.
9. Payload preflight, save failure recovery and idempotency.
10. Targeted CI, E2E, privacy, resource and rollback evidence.

Do not combine all ten into one large change. Keep each slice feature-gated and reversible.

---

## 6. Branch hygiene and merge risk

A GitHub compare of main against docs/mindloom-architecture-plan reports:
- status: diverged;
- branch ahead: 230 commits;
- branch behind: 53 commits;
- changed files in comparison: 51;
- non-architecture files in the diff: none.

The current difference is documentation-only, but the branch is substantially behind main and is not a safe base for the future implementation branch.

Recommendation:
- do not merge this architecture branch directly as part of implementation;
- after owner approval, create a fresh implementation branch from the current main;
- carry over only approved contract documents/decisions and the scoped code changes;
- run source-SHA refresh and conflict review before any PR;
- merge and deploy only with separate explicit approval.

No merge or deployment was performed.

---

## 7. Exact current project status

- Architecture documents indexed: 49 numbered documents plus the master plan and README.
- Research batches recorded: 0–45; batches 2–45 remain IN_RESEARCH / DRAFT.
- Canonical proposed contract: architecture/40.
- Adversarial acceptance plan: architecture/41.
- Owner approval brief: architecture/42, updated with payload/persistence and FastAPI version gates.
- Latest integrated payload/persistence audit: architecture/47.
- Latest framework compatibility audit: architecture/48.
- Latest readiness review: architecture/49.
- Application code changed: no.
- Tests changed: no.
- Tests run in these research batches: no.
- Dependencies changed: no.
- Database/migrations changed: no.
- Merge: no.
- Deployment: no.

---

## 8. Three separate approvals

1. **Implementation approval:** permits the scoped code/test work only.
2. **Merge approval:** permits merging the reviewed PR into the selected base branch.
3. **Deployment approval:** permits deploying the exact reviewed commit to the selected environment.

These approvals are independent. None is implied by another.

---

## 9. Final recommendation

The architecture work has reached a decision gate. More generic redesign is unlikely to remove the remaining blockers. The next meaningful progress requires owner approval of the finite domain/product decisions, then a tightly scoped implementation branch with independent tests and measured evidence.

Until that approval exists, continue only with research, documentation, contract review and test design. Do not begin application changes by assumption.

**Conclusion:** the first slice is well specified and traceable, but it is not proven correct, production-ready or approved. MindLoom should not claim otherwise.
