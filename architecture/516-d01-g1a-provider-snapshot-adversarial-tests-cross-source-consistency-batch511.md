# D-01 G1-A Provider Evidence Snapshot Adversarial Tests and Cross-Source Consistency Rules — Batch 511

**Document ID:** MINDLOOM-ARCH-516  
**Research batch:** 511  
**Status:** IN_RESEARCH / DRAFT — adversarial acquisition verification design; no adapter/tests executed  
**Frozen main baseline:** 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Parent:** Documents 486, 496–515  
**Current state:** G1-A PENDING OWNER APPROVAL

---

## 1. Executive result

Batch 510 defines how read-only provider evidence is acquired and pinned. This batch specifies how to detect inconsistencies between independent sources: repository refs/objects, CI workflow runs, the local approval/event ledger, action receipts and the evidence package.

The verifier must not assume that two individually valid records describe the same operation. Cross-source identity is the critical proof:
- same repository;
- same immutable commit/tree/blob;
- same workflow definition and run attempt;
- same approval_id, state version and scope;
- same action intent and remote operation;
- same package manifest and trusted expected digest.

A mismatch is not repaired by selecting whichever source appears more convenient. It becomes an explicit conflict or incomplete evidence state.

## 2. Source-of-truth hierarchy

Different sources are authoritative for different facts; no single source is authoritative for everything.

| Fact | Primary source | Cross-check |
|---|---|---|
| Git branch currently points to SHA | GitHub exact ref read | initial/final snapshot observations |
| Commit/tree/blob content | Git object API/raw object identity | local Git object hash |
| Workflow run status/conclusion | CI provider run API | check/job metadata and exact SHA |
| Approval decision | immutable approval event ledger | authenticated actor evidence and package |
| Current authorization state | derived approval projection | replay of immutable events |
| Action admission | committed action-intent transaction | admission event/state version/fencing epoch |
| Remote action outcome | provider read-back | worker dispatch and receipt evidence |
| Evidence package bytes | immutable artifact store | manifest digest and trusted checkpoint |
| Review decision | authenticated reviewer event | exact package manifest digest |

A GitHub commit SHA cannot prove owner approval. A local approval event cannot prove a GitHub branch was created. A green CI run cannot prove it ran against the current approved source. These facts must remain separate.

## 3. Cross-source consistency invariants

- XS-01: repository ID and canonical repository name agree across all provider records.
- XS-02: requested branch ref resolves to the exact captured commit SHA.
- XS-03: every source file blob is reachable from the captured tree SHA.
- XS-04: source blob bytes reproduce the provider's Git blob identity.
- XS-05: initial and final branch observations are equal when claiming STABLE_REF_WINDOW.
- XS-06: all files in a package use one immutable commit/tree snapshot.
- XS-07: workflow run repository identity matches source repository.
- XS-08: workflow path/ID and workflow definition identity match the declared test workflow.
- XS-09: workflow head SHA equals the test receipt's declared source SHA.
- XS-10: workflow run attempt and check/job IDs belong to the same run.
- XS-11: provider run conclusion matches the evidence receipt's status.
- XS-12: approval event references the same stage, repository, baseline and scope digest.
- XS-13: event ledger replay reproduces the stored approval projection and state_version.
- XS-14: action intent references the exact accepted admission event and fencing epoch.
- XS-15: remote action receipt references the same action_id and provider operation.
- XS-16: remote branch/ref target SHA matches the action's expected base/target semantics.
- XS-17: test receipt source SHA and workflow SHA are current for stage acceptance.
- XS-18: review decision references the exact manifest digest that was verified.
- XS-19: recovery closure references all relevant event/action/remote evidence.
- XS-20: no HISTORICAL_ONLY/UNKNOWN/INVALID receipt is used as current acceptance evidence.
- XS-21: ETag cache entry is bound to exact URL, auth context class, API version and response digest.
- XS-22: pagination pages belong to the same query/filter/sort/snapshot acquisition session.
- XS-23: all required provider pages were collected or package is INCOMPLETE.
- XS-24: provider request IDs and response timestamps are preserved where available.
- XS-25: artifact package manifest digest matches the separately trusted expected value.

## 4. Adversarial snapshot cases

| ID | Mutation/race | Expected result |
|---|---|---|
| XS-A01 | main ref advances between first and final read | MOVED_DURING_ACQUISITION |
| XS-A02 | one file fetched from a newer commit than other files | FAIL XS-06 |
| XS-A03 | branch name matches but commit SHA differs | stale snapshot |
| XS-A04 | tree response truncated but marked complete | FAIL XS-03/ACQ005 |
| XS-A05 | file path resolves to symlink and adapter follows target | fail unless explicit symlink policy |
| XS-A06 | blob content differs from Git object SHA | CONTENT_MISMATCH |
| XS-A07 | repository renamed but numeric repository ID differs | repository mismatch |
| XS-A08 | workflow run belongs to fork repository | fail unless fork is explicitly in scope |
| XS-A09 | workflow path matches but workflow definition changed | stale workflow evidence |
| XS-A10 | workflow run SHA differs from source baseline | HISTORICAL_ONLY |
| XS-A11 | check run ID attached to a different run attempt | provenance failure |
| XS-A12 | same run has rerun attempt; old attempt used as current | attempt mismatch |
| XS-A13 | CI API says success but job/check metadata is incomplete | INCOMPLETE |
| XS-A14 | local event ledger projection differs from event replay | integrity incident |
| XS-A15 | approval event scope digest differs from frozen package | authorization failure |
| XS-A16 | action intent has old fencing epoch | reject dispatch/receipt |
| XS-A17 | provider branch exists but points to unexpected SHA | remote conflict |
| XS-A18 | remote receipt points to another action_id | provenance failure |
| XS-A19 | test pass after approval revocation | HISTORICAL_ONLY |
| XS-A20 | ETag 304 returned but cached body digest is absent | INCOMPLETE; do not synthesize body |
| XS-A21 | pagination query parameters differ across pages | pagination consistency failure |
| XS-A22 | records shift between pages due mutable sort | restart or mark incomplete |
| XS-A23 | one page is rate-limited and skipped | INCOMPLETE |
| XS-A24 | 404 from private resource interpreted as absent without permission check | permission ambiguity |
| XS-A25 | provider request ID missing from a required response | metadata incomplete |
| XS-A26 | provider returns duplicate object ID with different content | conflict |
| XS-A27 | package combines CI evidence from another repository | repository mismatch |
| XS-A28 | review references prior manifest digest | review stale |
| XS-A29 | closure says reconciled while remote state remains UNKNOWN | closure invalid |
| XS-A30 | current main moves after stable acquisition window | snapshot remains historical observation; action-time freshness check required |

## 5. Snapshot acquisition session protocol

A snapshot session is a finite evidence collection attempt with:
- session_id;
- request scope digest;
- repository identity;
- pinned commit/tree SHA;
- stable query parameters;
- API version;
- start/end timestamps;
- initial/final ref observations;
- page cursor/Link chain;
- ETag/cache metadata;
- resource acquisition statuses;
- terminal completeness class.

The session is immutable once closed. A restart creates a new session_id and package version. It must not append new pages to a session after the underlying branch/query identity changes.

## 6. Restart and invalidation rules

Restart acquisition when:
- branch ref moved during a current-baseline snapshot;
- required pagination page is missing or query changed;
- provider returned inconsistent object identity;
- workflow run attempt or SHA is ambiguous;
- cache body cannot be verified;
- repository identity changes;
- response body is truncated or corrupt.

On restart:
1. preserve the incomplete session and findings;
2. resolve a fresh immutable commit/tree;
3. start a new session_id;
4. reacquire every required file from the new pinned tree;
5. reacquire workflow evidence tied to the new SHA;
6. recompute all package/manifest digests;
7. invalidate all dependent test/review/approval evidence that was tied to the previous baseline;
8. require a new owner decision if approval baseline or scope changed.

Do not patch only the missing file into an old package.

## 7. Consistency report

The report should contain:
- invariant_id;
- source artifact IDs;
- expected identity tuple;
- observed identity tuple;
- result (PASS/FAIL/INCOMPLETE/NOT_EVALUATED);
- finding code;
- exact provider/local evidence references;
- snapshot session IDs;
- verifier rule version.

A mismatch should show which two facts disagree. Avoid vague messages such as "evidence invalid" without the source relationship.

## 8. Failure findings

- XSC001 — repository identity mismatch.
- XSC002 — branch ref movement during snapshot.
- XSC003 — mixed commit/tree snapshot.
- XSC004 — source blob identity mismatch.
- XSC005 — workflow definition/run mismatch.
- XSC006 — test run head SHA mismatch.
- XSC007 — run attempt/check identity mismatch.
- XSC008 — approval event/projection mismatch.
- XSC009 — action intent/admission mismatch.
- XSC010 — remote receipt/action identity mismatch.
- XSC011 — baseline/scope digest mismatch.
- XSC012 — stale/historical evidence presented as current.
- XSC013 — ETag cache body unverified.
- XSC014 — pagination session/query inconsistency.
- XSC015 — provider snapshot incomplete.
- XSC016 — external reference or provider evidence unavailable.
- XSC017 — reviewer decision bound to stale package digest.
- XSC018 — recovery closure contradicts unresolved remote evidence.

## 9. Acceptance criteria

- [ ] XS-01–XS-25 have explicit checks.
- [ ] XS-A01–XS-A30 have expected results.
- [ ] Every source and workflow artifact is bound to immutable identity.
- [ ] Branch movement and pagination inconsistency invalidate the correct snapshot.
- [ ] CI success is accepted only for exact workflow/run/ref/SHA identity.
- [ ] Event replay and approval projection must agree.
- [ ] Action admission and remote receipt must share approval/action identities.
- [ ] Restart creates a new session and package; old incomplete evidence remains historical.
- [ ] No mismatch is silently resolved by source preference.
- [ ] No adapter, network request, fixture or test was created/executed.

## 10. Current state

- Documentation-only cross-source consistency specification.
- No adapter, provider snapshot, network request, fixture or test was created/executed.
- No approval event exists.
- G1-A remains PENDING OWNER APPROVAL.
- No branch, source edit, PR, merge or deployment is authorized.

## 11. Next batch

**Batch 512 — D-01 G1-A Evidence Acquisition Request Schema, Endpoint Allowlist and Permission Proof.**

- Define the typed acquisition request and endpoint capability matrix.
- Specify exact read permissions required for each resource class.
- Define how to prove the connected credential cannot perform write/dispatch actions.
- Define request validation, URL allowlisting and credential redaction.
- Documentation-only; no token inspection, permission change, adapter or provider request is performed.
