# D-01 G1-A Full Approval/Execution Threat Model and Abuse-Case Review — Batch 527

**Document ID:** MINDLOOM-ARCH-532  
**Research batch:** 527  
**Status:** IN_RESEARCH / DRAFT — consolidated threat model; no security test or implementation performed  
**Frozen main baseline:** 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Parent:** Documents 486, 496–531  
**Current state:** G1-A PENDING OWNER APPROVAL

---

## 1. Executive result

This batch consolidates the D-01 G1-A threat surface from owner approval through acquisition, evidence verification, action admission, remote execution, cancellation, recovery and final review.

The most important security property is that no single component can become a confused deputy:
- the acquisition adapter cannot write;
- the verifier cannot access provider credentials or network;
- the action executor cannot expand scope;
- the worker cannot rely on cached approval;
- the recovery operator cannot turn UNKNOWN into success;
- the reviewer cannot accept a package other than the exact digest reviewed;
- the owner approval cannot authorize G1-B/C, PR, merge or deployment.

Threats are grouped by trust boundary and lifecycle. Controls are assigned to a responsible component/role, and residual risks remain visible rather than being hidden by aggregate PASS status.

## 2. Security objectives

- AUTH-01: owner intent is authenticated and bound to exact package/scope.
- AUTH-02: authorization is current, monotonic and non-replayable.
- AUTH-03: no action occurs outside the allowlist.
- AUTH-04: no action begins after a restrictive state commits.
- AUTH-05: in-flight remote effects are reconciled honestly.
- EVID-01: evidence integrity/provenance is verifiable.
- EVID-02: historical/stale evidence cannot satisfy current acceptance.
- PRIV-01: secrets and unrelated personal data are excluded.
- AVAIL-01: hostile artifacts cannot exhaust verifier resources.
- AUDIT-01: decisions and corrections are traceable.
- ISOL-01: component credentials/capabilities are separated.
- FAIL-01: uncertainty fails closed.

## 3. Abuse-case catalogue

| ID | Abuse case | Security impact | Primary control |
|---|---|---|---|
| AB01 | attacker replays old owner approval | unauthorized action | approval_id, expiry, baseline/scope binding, monotonic projection |
| AB02 | attacker forges approval actor reference | false owner attribution | authenticated provider identity evidence; actor claim not trusted alone |
| AB03 | contributor expands approved file allowlist | out-of-scope edit | frozen scope digest and server-side path allowlist |
| AB04 | operator interprets READY as APPROVED | action without owner decision | separate readiness and authorization state domains |
| AB05 | stale main SHA used after drift | work based on obsolete source | exact SHA binding, ref checks, stop-on-drift |
| AB06 | branch race exploited to create stale branch | stale remote artifact | pre/post ref checks, no-follow-on-work, explicit residual risk |
| AB07 | acquisition token has write permissions | confused deputy | read-only credential attestation and permission separation |
| AB08 | verifier inherits acquisition token | evidence parser compromise leaks token | separate runtime/secret boundary |
| AB09 | malicious artifact triggers code execution | verifier compromise | data-only parsing, no import/exec/subprocess |
| AB10 | hostile archive path traversal | host file access | archive disabled by default; path validation and sandbox |
| AB11 | decompression bomb exhausts memory/disk | denial of service | measured size/ratio/CPU/memory limits |
| AB12 | arbitrary external URL causes SSRF | internal service access | no network in verifier; adapter host allowlist |
| AB13 | duplicate event ID with altered payload | event forgery/replay | global UNIQUE(event_id), conflict→INVALID |
| AB14 | old sequence event rolls state backward | authorization rollback | monotonic sequence and restrictive state fold |
| AB15 | terminal state revived by later approve event | unauthorized reactivation | new approval_id required |
| AB16 | outbox status mistaken for remote success | false completion | orthogonal local/remote state machines |
| AB17 | timeout interpreted as remote failure | duplicate side effect | SENT_UNKNOWN and read-only reconciliation |
| AB18 | stale worker resumes after lease expiry | duplicate/unauthorized dispatch | worker fencing token and final gate |
| AB19 | revoke races with action admission | action after revocation | serialized transaction/CAS and fencing epoch |
| AB20 | revoke races with external dispatch | late remote effect | explicit dispatch linearization and historical-only handling |
| AB21 | cancel request treated as confirmed cancellation | false safe state | provider confirmation required |
| AB22 | remote branch conflict force-updated | overwrite unrelated work | no-force-update/no-delete recovery rule |
| AB23 | CI run from another SHA is presented as current | false test evidence | exact run/ref/SHA/attempt binding |
| AB24 | test run is duplicated after response loss | duplicated workflow | reconcile existing run before retry |
| AB25 | pagination skips a page but claims complete | incomplete evidence | terminal-page and page-chain proof |
| AB26 | ETag used without cached body verification | wrong bytes reused | cache key/body digest check |
| AB27 | two packages borrow same approval/action receipt | cross-package authority transfer | package-scoped graph and cross-package rejection |
| AB28 | reviewer decision points to old manifest digest | stale acceptance | digest-bound review decision |
| AB29 | hash chain rewritten with local database | hidden evidence manipulation | independent checkpoint; explicit trust limitation |
| AB30 | report omits a required NOT_EVALUATED check | false PASS | strict completeness conjunction |
| AB31 | schema/policy downgraded to weaker version | bypass new checks | minimum supported version and downgrade rejection |
| AB32 | secret is included in exported artifact | credential compromise | secret exclusion, redaction, export scan |
| AB33 | manual recovery rewrites event history | audit tampering | correction event and purge/tombstone governance |
| AB34 | admin deletes event and recomputes unanchored chain | hidden history removal | independently trusted checkpoint and purge receipt |
| AB35 | repository write freeze assumed to block every actor | false race guarantee | no such guarantee without tested governance coverage |
| AB36 | branch name collision mistaken for action-owned branch | wrong remote resource | exact ref, SHA and provenance checks |
| AB37 | old approval_id reused for new baseline | authority transfer | immutable baseline and new ID on reconfirmation |
| AB38 | model checker prunes violating states | false formal PASS | no invariant-based pruning; frontier exhaustion |
| AB39 | state reduction merges distinct terminal states | hidden precedence bug | reduction proof and unreduced comparison |
| AB40 | owner silence or generic allow treated as risk acceptance | uninformed residual risk | explicit decision record and exact wording |

## 4. Control ownership matrix

| Control area | Responsible component/role | Required evidence |
|---|---|---|
| owner identity/decision | owner approval mechanism | authenticated actor event and decision digest |
| scope and stage authorization | approval projection service | state/version/epoch and allowlist digest |
| provider acquisition | read-only acquisition adapter | request/session/snapshot manifest |
| evidence parsing | isolated verifier | runtime isolation receipt and verifier build identity |
| evidence storage | artifact store custodian | immutability, retention and access audit |
| action admission | transactional action gate | committed action intent/admission receipt |
| remote execution | separate action executor | worker lease/fencing and provider operation identity |
| recovery | recovery operator | read-only reconciliation and incident record |
| independent verification | reviewers | exact package/graph/report digest review |
| retention/purge | retention custodian | policy event and purge receipt |
| formal model | model owner + independent reviewer | model digest, invariant coverage and explorer receipt |

No role is automatically authorized to perform another role's actions.

## 5. Threat severity and residual-risk register

| Risk | Severity | Current status | Required disposition |
|---|---|---|---|
| owner identity/authentication proof | critical | NOT VERIFIED | inspect actual approval mechanism before implementation |
| branch create main-ref race | high | NOT PROVEN atomic | strict block or explicit owner acceptance of bounded race |
| remote operation ambiguous outcome | high | protocol designed, not tested | implement/reconcile only after approval |
| event-store durability/uniqueness | high | logical contract only | prove database constraints and failover behavior |
| independent audit checkpoint | medium/high | optional design | decide trust anchor and key custody |
| numeric verifier resource limits | medium | unmeasured | measure real package corpus |
| effective token permissions | high | NOT INSPECTED | independently attest exact credential permissions |
| CI workflow identity completeness | medium/high | not acquired | verify exact workflow/run/attempt fields |
| retention/purge legal policy | medium | undecided | owner/security/legal policy decision |
| model checker completeness | high | not executed | formal model and independent review |

Residual risks cannot be hidden by a single security score. Any critical unresolved item blocks G1-A implementation.

## 6. Confused-deputy boundaries

### Acquisition adapter
- May read only allowlisted GitHub/CI resources.
- Must not have Contents write, Actions write, workflow dispatch/cancel or repository administration permissions.
- Must reject arbitrary URLs and methods.

### Offline verifier
- Receives staged immutable bytes only.
- Has no provider token, database write access or outbound network.
- Must not execute artifact content.

### Action executor
- Exists only after explicit owner approval.
- Uses separate short-lived write credentials.
- Checks current approval state/version/epoch, scope, baseline and lease before dispatch.
- Does not decide its own authority.

### Recovery operator
- May inspect and classify.
- Cannot create/delete/update branch or rerun workflows without a separate explicit action approval.
- Cannot rewrite event history or upgrade UNKNOWN to success.

### Reviewer
- Reviews exact immutable package/graph/report digest.
- Cannot edit evidence or grant owner approval.

## 7. Security gate dependencies

Before G1-A implementation:
1. owner identity/approval mechanism is proven;
2. scope and action allowlist are frozen;
3. branch-race policy is explicitly selected;
4. acquisition credential is proven read-only;
5. verifier isolation profile is tested;
6. action executor permissions are separately scoped;
7. persistence/atomicity is proven on actual database;
8. remote unknown/cancel recovery is implemented and tested;
9. evidence integrity and independent review are operational;
10. formal model and adversarial tests pass;
11. residual-risk register is accepted by authorized owners.

A documentation-only completion cannot satisfy an operational gate.

## 8. Findings

- SEC001 — owner identity proof missing.
- SEC002 — scope/action allowlist mutable or ambiguous.
- SEC003 — acquisition/verifier/action credentials not isolated.
- SEC004 — strict branch baseline conditionality not available/proven.
- SEC005 — event persistence atomicity not proven.
- SEC006 — stale worker can bypass fencing.
- SEC007 — remote UNKNOWN can trigger blind retry.
- SEC008 — evidence/report can claim PASS with missing checks.
- SEC009 — cross-package authorization borrowing possible.
- SEC010 — hash-chain trust anchor absent or overstated.
- SEC011 — verifier can access network or execute artifacts.
- SEC012 — residual risk accepted without explicit owner decision.
- SEC013 — recovery operator exceeds authority.
- SEC014 — retention/purge policy can silently rewrite evidence.
- SEC015 — critical residual risk hidden by aggregate status.

## 9. Acceptance criteria

- [ ] AB01–AB40 have controls and verification cases.
- [ ] Every control has one accountable component/role.
- [ ] Confused-deputy boundaries are enforced by credentials and runtime isolation.
- [ ] Critical residual risks block implementation until resolved.
- [ ] Branch-race decision remains explicit and owner-controlled.
- [ ] Owner identity, credential permissions and database behavior are not assumed.
- [ ] No token, branch, provider action, source edit, test, PR, merge or deployment is created/executed.

## 10. Current state

- Documentation-only consolidated threat model.
- No security test, token inspection, branch, provider operation or implementation was performed.
- No owner approval exists.
- G1-A remains PENDING OWNER APPROVAL and NOT READY FOR IMPLEMENTATION.

## 11. Next batch

**Batch 528 — D-01 G1-A Security Control Verification Matrix, Evidence Requirements and Residual-Risk Acceptance Gate.**

- Map AB01–AB40 and SEC001–SEC015 to concrete future verification evidence.
- Define which controls can be proven by static inspection, configuration attestation, dynamic test or owner decision.
- Define non-waivable blockers and acceptable residual risks.
- Specify final security review evidence and sign-off structure.
- Documentation-only; no security test, token, branch or implementation is created.
