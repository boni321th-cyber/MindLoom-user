# D-01 G1-A Security Control Verification Matrix, Evidence Requirements and Residual-Risk Acceptance Gate — Batch 528

**Document ID:** MINDLOOM-ARCH-533  
**Research batch:** 528  
**Status:** IN_RESEARCH / DRAFT — control verification and risk gate; no security test or implementation performed  
**Frozen main baseline:** 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Parent:** Documents 486, 496–532  
**Current state:** G1-A PENDING OWNER APPROVAL

---

## 1. Executive result

This batch maps the consolidated threat model to evidence that can actually prove each control. It distinguishes:
- static source/configuration inspection;
- independent configuration attestation;
- dynamic adversarial tests;
- provider-side evidence;
- owner/security risk decisions.

A control cannot be marked VERIFIED merely because a design document says it should exist. Each verification result must point to an actual artifact and exact build/configuration version.

The gate is conjunctive: critical controls must be verified, high risks must be mitigated or explicitly accepted by an authorized owner/security authority, and no unresolved critical finding may remain.

## 2. Verification evidence classes

| Class | What it proves | Limitation |
|---|---|---|
| STATIC_REVIEW | code/configuration appears to implement a control | does not prove runtime configuration or behavior |
| CONFIG_ATTESTATION | deployed permission/policy/config values | depends on attestation authenticity and scope |
| DYNAMIC_TEST | behavior under controlled test conditions | only covers tested environment and cases |
| PROVIDER_EVIDENCE | provider-observed ref/run/permission state | does not prove local state or owner intent |
| CRYPTOGRAPHIC_PROOF | signature/checkpoint/digest validation | does not prove underlying statement truth |
| OWNER_DECISION | explicit risk/scope decision by authorized owner | does not prove technical control effectiveness |
| INDEPENDENT_REVIEW | separate reviewer checked exact artifacts | does not replace missing technical evidence |

Each control record must identify one or more required evidence classes, artifact IDs, verifier version, reviewer and result.

## 3. Security control verification matrix

| Control ID | Control | Threats | Required evidence | Verification method | Gate |
|---|---|---|---|---|---|
| SCV01 | authenticated owner decision bound to exact package/scope | AB01, AB02, AB04, AB40 | approval mechanism config, actor event, package digest | CONFIG_ATTESTATION + OWNER_DECISION + INDEPENDENT_REVIEW | critical |
| SCV02 | immutable approval ID, monotonic state and replay protection | AB01, AB13–AB15, AB37 | event ledger schema, uniqueness constraints, transition model receipt | STATIC_REVIEW + DYNAMIC_TEST | critical |
| SCV03 | exact file/action allowlist enforced server-side | AB03, AB05 | scope manifest, policy config, negative path/action tests | STATIC_REVIEW + CONFIG_ATTESTATION + DYNAMIC_TEST | critical |
| SCV04 | branch baseline race policy explicit | AB05–AB06, AB35 | provider API capability review, owner decision record, pre/post check evidence | PROVIDER_EVIDENCE + OWNER_DECISION | critical |
| SCV05 | read-only acquisition credential | AB07, AB08 | exact credential permission manifest and owner attestation | CONFIG_ATTESTATION + INDEPENDENT_REVIEW | critical |
| SCV06 | verifier has no network/provider/write credentials | AB08–AB12 | runtime sandbox config, secret mount inventory, network-deny evidence | CONFIG_ATTESTATION + DYNAMIC_TEST | critical |
| SCV07 | hostile artifact parser limits and safe failure | AB09–AB12 | parser tests, resource benchmark, hostile corpus results | DYNAMIC_TEST + STATIC_REVIEW | high |
| SCV08 | durable global event ID uniqueness and atomic projection update | AB13–AB15 | actual DB schema/constraints, transaction traces, failover/race tests | STATIC_REVIEW + DYNAMIC_TEST | critical |
| SCV09 | fencing and worker lease enforcement | AB18–AB20 | worker config, lease/fencing tests, stale-worker receipts | CONFIG_ATTESTATION + DYNAMIC_TEST | critical |
| SCV10 | outbox and remote operation states are separate | AB16–AB17, AB20–AB21 | state schema, transition tests, UNKNOWN recovery evidence | STATIC_REVIEW + DYNAMIC_TEST | high |
| SCV11 | no blind retry after remote UNKNOWN | AB17, AB21, AB24 | retry policy, remote reconciliation traces | STATIC_REVIEW + DYNAMIC_TEST | critical |
| SCV12 | exact CI run/ref/SHA/attempt binding | AB23–AB25 | workflow/run API receipts and mismatch tests | PROVIDER_EVIDENCE + DYNAMIC_TEST | high |
| SCV13 | pagination/cache/snapshot completeness | AB25–AB26 | acquisition session receipts, ETag/cache and partial-page tests | PROVIDER_EVIDENCE + DYNAMIC_TEST | high |
| SCV14 | provenance graph and cross-package isolation | AB27–AB28 | graph report, GAT/ORP test results | DYNAMIC_TEST + INDEPENDENT_REVIEW | critical |
| SCV15 | evidence chain and external trust anchor | AB29, AB34 | canonical event chain, checkpoint/signature verification | CRYPTOGRAPHIC_PROOF + INDEPENDENT_REVIEW | high |
| SCV16 | strict verification report completeness | AB30 | report schema/policy, negative tests for omitted checks | DYNAMIC_TEST + STATIC_REVIEW | critical |
| SCV17 | schema/policy downgrade resistance | AB31 | minimum-version config, compatibility/negative tests | CONFIG_ATTESTATION + DYNAMIC_TEST | high |
| SCV18 | secret exclusion/redaction and access controls | AB32 | secret scan, redaction manifest, access audit | DYNAMIC_TEST + CONFIG_ATTESTATION | critical |
| SCV19 | immutable event correction and retention purge governance | AB33–AB34 | retention policy, correction/tombstone/purge receipts | CONFIG_ATTESTATION + INDEPENDENT_REVIEW | high |
| SCV20 | manual recovery and review authority boundaries | AB21–AB22, AB28, AB33, AB40 | role matrix, runbook exercises, reviewer/owner event evidence | STATIC_REVIEW + DYNAMIC_TEST + OWNER_DECISION | high |
| SCV21 | model checker completeness and reduction correctness | AB38–AB39 | model digest, invariant results, frontier exhaustion, unreduced comparison | FORMAL_MODEL_RECEIPT + INDEPENDENT_REVIEW | high |
| SCV22 | no branch/PR/merge/deploy authority from G1-A | AB03, AB04, AB40 | action allowlist, endpoint permissions, denied-action tests | CONFIG_ATTESTATION + DYNAMIC_TEST | critical |

## 4. Evidence requirements per control result

Each control verification record contains:
- control_id;
- threat IDs addressed;
- control owner;
- environment/build/configuration identity;
- required evidence class;
- artifact references and digests;
- test or inspection procedure version;
- expected result;
- observed result;
- status;
- limitations;
- reviewer identity/role;
- verification timestamp and clock source;
- finding references.

Status:
- VERIFIED;
- FAILED;
- PARTIALLY_VERIFIED;
- NOT_EVALUATED;
- NOT_APPLICABLE.

NOT_APPLICABLE requires a documented rationale and independent review. NOT_EVALUATED is never treated as pass.

## 5. Non-waivable blockers

These block G1-A implementation until resolved:
1. owner identity and explicit approval mechanism cannot be proven;
2. exact repository, baseline, file allowlist or action allowlist is ambiguous;
3. acquisition credential has write/dispatch permissions or effective scope is unknown;
4. verifier can access provider tokens, write state or arbitrary network;
5. approval/event persistence cannot guarantee uniqueness and atomic projection updates;
6. stale workers can dispatch after fencing;
7. remote UNKNOWN can trigger a duplicate non-idempotent action;
8. evidence integrity/provenance can be bypassed or required checks omitted;
9. historical/stale evidence can satisfy current stage acceptance;
10. critical secret exposure or cross-package authorization borrowing exists;
11. a critical model invariant fails or model exploration is incomplete while claimed as PASS;
12. an action outside G1-A scope can be invoked.

A non-waivable blocker cannot be accepted through a generic risk waiver.

## 6. Residual-risk acceptance

A residual risk may be considered only when:
- the risk is not a direct authorization bypass, secret compromise or evidence-integrity failure;
- the limitation is technically unavoidable under the documented provider contract;
- compensating controls are implemented and dynamically tested;
- impact, likelihood, detection and recovery are documented;
- owner and security reviewer explicitly accept the exact risk and package digest;
- expiry/review date and stop conditions are defined;
- acceptance does not authorize G1-B/C, PR, merge or deployment.

### 6.1 Candidate residual risks

| Risk | Default | Possible disposition |
|---|---|---|
| branch create/main-ref race | BLOCK | only explicit owner/security acceptance of bounded-race Policy B, or immutable-commit policy |
| remote operation completes after revocation | ACCEPT AS IN-FLIGHT LIMITATION, not authorization | historical-only receipt, no follow-on work |
| provider rate limit/outage | WAIT/INCOMPLETE | bounded read-only retry and manual reconciliation |
| local hash chain without independent anchor | NOT AUTHENTICATED | accept only as tamper-evident under local trust boundary; do not claim independent tamper proof |
| unavailable old evidence due retention | INCOMPLETE | only if policy explicitly permits historical absence and stage does not require it |

### 6.2 Never acceptable as residual risk

- unknown owner identity;
- unbounded scope;
- credential with unapproved write authority;
- action admission after revoke;
- blind duplicate side effects;
- secret leakage;
- evidence chain rewrite without detection;
- missing required checks represented as PASS;
- stale receipt used for current stage acceptance.

## 7. Risk acceptance record

Required fields:
- risk_acceptance_id;
- package_id/manifest_digest;
- control_id/threat IDs;
- risk statement;
- technical reason it cannot be fully eliminated;
- affected actions/resources;
- compensating controls and test evidence;
- residual impact/likelihood;
- detection and recovery;
- accepted-by owner actor reference;
- security reviewer;
- expiry/review date;
- stop/revocation triggers;
- explicit scope exclusions;
- decision timestamp/sequence.

Risk acceptance is scoped to one package and expires when baseline, scope, provider behavior, control implementation or policy changes.

## 8. Final security review gate

G1-A may be considered security-ready only if:
- all critical SCV controls are VERIFIED;
- all high SCV controls are VERIFIED or have an explicit valid residual-risk acceptance;
- no critical finding remains;
- no required control is NOT_EVALUATED;
- exact branch-race policy is selected;
- provider/DB/credential configuration is evidenced;
- independent security reviewer signs the exact package digest;
- owner separately approves the exact G1-A scope.

A security-ready report does not itself create owner approval.

## 9. Findings

- RSK001 — control lacks required evidence.
- RSK002 — static review used where runtime attestation is required.
- RSK003 — owner decision not bound to exact package digest.
- RSK004 — non-waivable blocker submitted for generic risk acceptance.
- RSK005 — residual-risk acceptance lacks compensating controls.
- RSK006 — risk acceptance has no expiry/review trigger.
- RSK007 — control owner not assigned.
- RSK008 — NOT_EVALUATED treated as VERIFIED.
- RSK009 — high-risk control accepted without independent security review.
- RSK010 — G1-A security readiness misrepresented as owner approval.

## 10. Acceptance criteria

- [ ] SCV01–SCV22 map controls to threat IDs and concrete evidence classes.
- [ ] Every control result is artifact-bound and versioned.
- [ ] Non-waivable blockers are explicit.
- [ ] Residual risks have scoped acceptance records and compensating evidence.
- [ ] Critical security bypasses cannot be waived.
- [ ] G1-A security-ready and OWNER_APPROVED remain separate.
- [ ] No security test, token, branch, provider action or implementation is created/executed.

## 11. Current state

- Documentation-only security control verification matrix.
- No security test, token inspection, branch, provider operation or implementation performed.
- No owner approval exists.
- G1-A remains PENDING OWNER APPROVAL and NOT READY FOR IMPLEMENTATION.

## 12. Next batch

**Batch 529 — D-01 G1-A Implementation Readiness Dependency Graph, Critical Path and Evidence Closure Audit.**

- Convert all remaining design gates into a dependency graph.
- Identify critical path, parallelizable read-only work and hard blockers.
- Define evidence closure conditions for each gate.
- Prevent implementation from starting while a required dependency is unresolved.
- Documentation-only; no implementation, approval, branch or test is created.
