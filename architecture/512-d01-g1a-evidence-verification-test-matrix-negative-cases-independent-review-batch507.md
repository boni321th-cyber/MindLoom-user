# D-01 G1-A Evidence Verification Test Matrix, Negative Cases and Independent Reviewer Protocol — Batch 507

**Document ID:** MINDLOOM-ARCH-512  
**Research batch:** 507  
**Status:** IN_RESEARCH / DRAFT — verification coverage specification; no validator or tests created  
**Frozen main baseline:** 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Parent:** Documents 486, 496–511  
**Current state:** G1-A PENDING OWNER APPROVAL

---

## 1. Executive result

Batch 506 defines ten evidence schema families and a deterministic verification report contract. This batch converts those requirements into an evidence-verification matrix, negative/adversarial mutation catalogue and independent reviewer protocol.

The verifier must establish four different properties independently:
1. **Structural validity:** each artifact matches its declared schema.
2. **Integrity:** canonical bytes, digests and chain links match.
3. **Provenance and authorization:** artifacts refer to the correct approval, baseline, scope and action.
4. **Completeness and reviewability:** every required artifact is present or explicitly unavailable with a reason, and the final report does not hide unexecuted checks.

Passing schema validation is not proof of authenticity. Matching a digest is not proof that the evidence is truthful. A valid receipt is not automatically an active authorization.

## 2. Verification domains and coverage matrix

| Domain | Required verification | Primary schemas |
|---|---|---|
| V01 Package identity | schema ID/version, package ID, stage, repository, approval linkage | approval-package, manifest |
| V02 Manifest integrity | canonicalization, manifest digest, artifact count/order | manifest |
| V03 Artifact integrity | byte length, content digest, availability and unique identity | artifact |
| V04 Provenance | source blob, producer, inputs and transformation chain | artifact, all derived |
| V05 Approval events | unique event IDs, sequence, payload digest, previous hash | approval-event |
| V06 Authorization | stage, scope, expiry, state version and permitted action set | approval-package, event |
| V07 Action intent | admission event, fencing epoch, baseline and scope binding | action-intent |
| V08 Action receipt | remote state, current/historical status, action identity | action-receipt |
| V09 Test receipt | exact workflow/ref/SHA/run attempt and provider conclusion | test-receipt |
| V10 Review decision | reviewer scope, decision, findings and referenced evidence | review-decision |
| V11 Recovery incident | incident chronology, unknown outcomes and closure decision | recovery-incident |
| V12 Redaction | original link, transformation version and independent digest | artifact |
| V13 Retention/access | sensitivity, retention class, legal hold and access metadata | manifest, artifact |
| V14 Report correctness | per-check states, finding precedence and report digest | verification-report |
| V15 Cross-artifact consistency | referential integrity across all package records | all schemas |

Each required domain must have an explicit check result. A domain with zero checks is NOT_EVALUATED, not PASS.

## 3. Verification matrix

| Check ID | Check | Expected result |
|---|---|---|
| EVR001 | package schema ID and major version supported | PASS only for declared supported version |
| EVR002 | required manifest fields present | otherwise FAIL |
| EVR003 | absent optional field accepted without default synthesis | PASS |
| EVR004 | explicit null accepted only for nullable fields | otherwise FAIL |
| EVR005 | UNKNOWN distinct from null and NOT_EVALUATED | PASS only if status semantics preserved |
| EVR006 | unknown enum value | FAIL closed |
| EVR007 | unknown top-level property | FAIL unless namespaced extension allowed |
| EVR008 | duplicate artifact_id | FAIL |
| EVR009 | artifact_count equals actual descriptor count | otherwise FAIL |
| EVR010 | deterministic artifact ordering | PASS only if canonical order matches |
| EVR011 | manifest canonicalization matches declared version | otherwise FAIL |
| EVR012 | manifest digest recomputes | otherwise FAIL |
| EVR013 | artifact byte_length matches bytes | otherwise FAIL |
| EVR014 | artifact content digest recomputes | otherwise FAIL |
| EVR015 | source artifact matches repository blob at frozen SHA | otherwise FAIL |
| EVR016 | external reference is resolvable and digest matches | otherwise INCOMPLETE/FAIL |
| EVR017 | provenance lists all required inputs | otherwise FAIL |
| EVR018 | derived artifact transformation/version recorded | otherwise FAIL |
| EVR019 | event IDs unique in declared scope | otherwise FAIL |
| EVR020 | stream sequence strictly monotonic | otherwise FAIL |
| EVR021 | previous event digest links to exact predecessor | otherwise FAIL |
| EVR022 | event payload digest recomputes | otherwise FAIL |
| EVR023 | approval event scope equals frozen allowlist | otherwise FAIL |
| EVR024 | approval expiry and current state are valid | otherwise authorization failure |
| EVR025 | action intent references a committed admission event | otherwise FAIL |
| EVR026 | action intent state_version/fencing_epoch matches admission | otherwise FAIL |
| EVR027 | action baseline/scope digest matches approval | otherwise FAIL |
| EVR028 | action type is permitted | otherwise FAIL |
| EVR029 | remote receipt identifies the same action and operation | otherwise FAIL |
| EVR030 | historical-only receipt cannot satisfy current stage gate | otherwise FAIL |
| EVR031 | test receipt source SHA equals required baseline | otherwise historical-only |
| EVR032 | test workflow/run identity is attributable | otherwise INCOMPLETE |
| EVR033 | review decision references exact evidence package digest | otherwise FAIL |
| EVR034 | recovery record retains unresolved UNKNOWN outcomes | otherwise FAIL |
| EVR035 | redacted view links to original and transformation | otherwise FAIL |
| EVR036 | redaction preserves required verification fields | otherwise NOT_REVIEWABLE |
| EVR037 | secret scanner finds no prohibited credential material | otherwise FAIL and contain |
| EVR038 | retention/legal-hold metadata is valid | otherwise INCOMPLETE |
| EVR039 | restricted artifact access is role/scope authorized | otherwise FAIL |
| EVR040 | every required artifact has one terminal verification status | otherwise INCOMPLETE |
| EVR041 | report check_count equals emitted check count | otherwise FAIL |
| EVR042 | overall status follows deterministic precedence | otherwise FAIL |
| EVR043 | report digest recomputes | otherwise FAIL |
| EVR044 | verifier policy/schema/canonicalization versions are declared | otherwise FAIL |
| EVR045 | no required check was skipped or silently omitted | otherwise FAIL |

## 4. Negative and adversarial package mutations

Each mutation changes one property at a time. The validator must fail closed and emit the expected finding.

| ID | Mutation | Expected finding |
|---|---|---|
| NEG01 | alter one artifact byte without updating digest | EVD002 |
| NEG02 | alter manifest artifact_count | EVD001/EVD019 |
| NEG03 | reorder artifacts but preserve noncanonical digest | EVD005 |
| NEG04 | duplicate artifact ID | schema failure |
| NEG05 | replace missing artifact with empty content | EVD003/EVD002 |
| NEG06 | change source SHA while keeping old blob digest | EVD010 |
| NEG07 | replace explicit UNKNOWN with null | schema/semantic failure |
| NEG08 | omit required artifact and reduce count | completeness failure if policy requires it |
| NEG09 | include unsupported schema major version | EVD004 |
| NEG10 | add unrecognized authorization field | schema failure |
| NEG11 | duplicate event ID with different payload | PST002 |
| NEG12 | change previous-event digest | EVD007 |
| NEG13 | reorder event sequence | EVD006 |
| NEG14 | recompute hash chain after removing an event but retain old trusted head | EVD007/chain anchor mismatch |
| NEG15 | change approval scope digest | EVD011 |
| NEG16 | change approval_id on action receipt | EVD011 |
| NEG17 | change action fencing epoch | PST006 |
| NEG18 | mark revoked approval as active | authorization failure |
| NEG19 | present expired approval as current | authorization failure |
| NEG20 | mark historical-only receipt current | EVD018 |
| NEG21 | test receipt points to obsolete SHA | historical-only |
| NEG22 | workflow run ID belongs to another ref | provenance failure |
| NEG23 | redacted artifact has no original link | EVD012 |
| NEG24 | redaction removes baseline or approval ID | EVD013 |
| NEG25 | insert token-like secret into export | EVD014 |
| NEG26 | remove legal-hold flag while hold remains active | retention failure |
| NEG27 | grant reviewer access to unrelated repository scope | EVD016/access failure |
| NEG28 | report says PASS with required check NOT_EVALUATED | EVD019 |
| NEG29 | report digest mismatch | report integrity failure |
| NEG30 | change verifier policy version to unknown value | policy version failure |
| NEG31 | external reference URL resolves to different bytes | EVD017/EVD002 |
| NEG32 | duplicate review decision with conflicting outcome | conflict finding |
| NEG33 | closure record omits unresolved remote UNKNOWN | completeness failure |
| NEG34 | timestamp offset changes but canonical UTC instant is same | semantic equality; canonical bytes normalized |
| NEG35 | timestamp is malformed or ambiguous | schema failure |
| NEG36 | attacker replaces artifact and local digest together without external anchor | verifier must state trust limitation; cannot claim authenticity |

NEG36 is a deliberate limitation test: a local-only verifier cannot detect coordinated replacement of both artifact and expected digest if no independently trusted checkpoint/signature exists. The correct result is a limitation finding, not a false PASS claim.

## 5. Cross-artifact consistency invariants

- CI-01: all artifacts in one package resolve to the same repository identity.
- CI-02: approval package, events, action intents and receipts use one approval_id unless a new approval is explicitly represented.
- CI-03: stage_id is G1-A for every G1-A authorization artifact.
- CI-04: all source/test/workflow evidence binds to the same frozen baseline or is marked historical.
- CI-05: scope_digest is identical across approval, action admission and receipt.
- CI-06: state_version and fencing_epoch never decrease.
- CI-07: every action intent has exactly one admission proof.
- CI-08: every remote completion receipt maps to one action intent.
- CI-09: a historical-only receipt cannot be referenced by stage acceptance.
- CI-10: every review decision references the exact manifest digest it reviewed.
- CI-11: every redacted view references its source artifact and transformation.
- CI-12: no purged artifact is silently treated as available.
- CI-13: no unresolved incident is described as fully reconciled.
- CI-14: package digest and event-chain head are verified against the trusted values supplied independently to the verifier.

## 6. Independent reviewer protocol

### Reviewer A — structural/integrity review
- Validate schema versions and required fields.
- Recompute canonical manifest and artifact digests.
- Verify event chain and artifact counts.
- Record all missing/inaccessible artifacts.

### Reviewer B — provenance/authorization review
- Verify repository, commit, blob, approval and scope relationships.
- Check approval lifecycle and fencing epochs.
- Confirm action and test receipts belong to the exact baseline.
- Check historical-only and UNKNOWN handling.

### Reviewer C — privacy/access/recovery review
- Inspect redaction manifest and secret-scan findings.
- Verify retention/legal-hold state.
- Review incident and manual recovery closure.
- Confirm no unauthorized side effect is being treated as approved.

For a small package, roles may be combined only under an explicit separation-of-duties policy. The same validator author cannot be the sole independent reviewer of the validator's own output.

### Disagreement handling
- Preserve both reviewer findings.
- Do not auto-resolve disagreement by majority vote.
- Classify unresolved disagreement as INCOMPLETE.
- Require an adjudicator with authority over the relevant evidence domain.
- Append the decision and rationale; do not rewrite prior reviews.

## 7. Verification reproducibility

A verification run is reproducible only if it records:
- exact package manifest digest;
- exact artifact digests;
- verifier binary/source version;
- schema bundle digest;
- canonicalization implementation/version;
- verification policy version;
- rule-set digest;
- runtime/toolchain version;
- trusted expected chain head/checkpoint;
- start/end timestamps and clock source;
- complete check and finding list.

Two independent runs with the same package and verifier inputs must produce identical semantic reports. Volatile run timestamps and host metadata are excluded from the semantic report digest and stored in the execution receipt.

## 8. Coverage and release gates

A future validator cannot be used as a release gate until:
- all EVR001–EVR045 checks have positive and negative test cases;
- all NEG01–NEG36 mutations have expected outcomes;
- all CI-01–CI-14 invariants are checked;
- independent reviewer protocol has been exercised;
- no required check is NOT_EVALUATED;
- no unexplained finding remains;
- clean-run and repeated-run semantic reports match;
- schema and policy version compatibility is demonstrated;
- storage access and retention controls are separately verified.

A 100% test count does not prove correctness if the tests share the validator's own mistaken assumptions. At least one independent manually constructed evidence package and one independently reviewed expected report are required before implementation acceptance.

## 9. Failure precedence and report behavior

The verifier retains all findings and uses Batch 506 precedence:
1. integrity;
2. schema;
3. provenance;
4. authorization;
5. completeness;
6. redaction/access;
7. policy version;
8. PASS.

A failure in one artifact must not cause the verifier to skip remaining safe read-only checks, unless continued parsing would expose secrets or create a safety risk. Skipped checks are marked NOT_EVALUATED and overall status cannot be PASS.

## 10. Acceptance criteria

- [ ] EVR001–EVR045 are represented in the verification matrix.
- [ ] NEG01–NEG36 have explicit expected findings.
- [ ] CI-01–CI-14 are independently checked.
- [ ] Local hash/digest verification limitations are stated accurately.
- [ ] All reviewer roles and disagreement paths are documented.
- [ ] Repeated verification yields identical semantic reports.
- [ ] Missing/unknown evidence cannot be silently treated as PASS.
- [ ] Historical-only receipts cannot satisfy current stage acceptance.
- [ ] No validator, schema, fixtures, test or evidence package is created in this batch.

## 11. Current state

- Documentation-only verification matrix.
- No validator, test, fixture or evidence package was created or run.
- No approval event exists.
- G1-A remains PENDING OWNER APPROVAL.
- No branch, source edit, PR, merge or deployment is authorized.

## 12. Next batch

**Batch 508 — D-01 G1-A Evidence Verification Architecture, Trust Boundaries and Validator Threat Model.**

- Threat-model malicious, compromised and mistaken evidence producers/consumers.
- Define trust anchors, verifier isolation, secret boundaries and downgrade resistance.
- Specify parser/resource limits and safe handling of hostile artifacts.
- Separate integrity, authenticity, authorization and truth claims.
- Documentation-only; no validator, sandbox, schema or policy is implemented.
