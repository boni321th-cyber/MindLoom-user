# D-01 Per-Identity Evidence Ledger Schema, Gate State Machine and Expiry/Revocation Propagation — Batch 402

**Document ID:** MINDLOOM-ARCH-407  
**Research batch:** 402  
**Status:** IN_RESEARCH / DRAFT — evidence governance and gate lifecycle; no runtime or activation changes  
**Application source baseline:** main 9fc8cbb210a758fcd88481487e007f64ad81f6ac (revalidate before implementation)  
**Parent:** Documents 385–406  
**Decision:** D-01 remains PENDING owner approval

---

## 1. Executive result

A readiness label is trustworthy only when it can be traced to immutable evidence for the exact contract, schema, handler, runtime, dependency and policy version. A spreadsheet cell saying PASS is not sufficient.

This batch defines:
- one append-only evidence ledger for all 111 identities;
- evidence artifact and attestation fields;
- G0–G9 gate state and transition rules;
- evidence freshness, expiry, supersession and revocation;
- dependency-aware invalidation across contracts;
- owner approval records and activation decision receipts.

The ledger is an evidence system, not an activation switch. A gate can be PASS while a contract remains NOT_READY because another gate is unknown, failed, expired or revoked. The runtime must compute readiness from the current evidence graph; it must not trust a manually edited enabled boolean.

## 2. Evidence ledger design principles

1. **Identity-bound:** every evidence item names one canonical contract identity or an explicitly enumerated set of identities.
2. **Version-bound:** bind evidence to contract version, registry snapshot, source revision, runtime build, schema digest and dependency versions as applicable.
3. **Source-attributable:** every claim has a source locator, evidence producer and reviewer/authority identity.
4. **Append-only:** corrections create superseding records; they do not overwrite history.
5. **State-derived:** gate and readiness state are computed from evidence and policy, never typed in by an operator as the sole source of truth.
6. **Fail-closed:** missing, malformed, stale, unverifiable or contradictory evidence cannot yield PASS.
7. **Least data:** no raw learner prompt, private output, credentials or secret material in the ledger.
8. **Reproducible:** a reviewer can reconstruct which exact artifacts and policy produced a decision.
9. **Revocable:** source withdrawal, dependency vulnerability, schema change or reviewer revocation invalidates affected downstream eligibility.
10. **Separation of duties:** the person or automation that produces evidence cannot alone approve high-risk release decisions.

## 3. Canonical evidence record

Each evidence record is immutable and contains the following logical fields:

| Field | Required | Meaning |
|---|---:|---|
| evidence_id | yes | globally unique opaque ID |
| evidence_type | yes | SOURCE_INSPECTION, SCHEMA_VALIDATION, ORACLE_RUN, SECURITY_REVIEW, RESOURCE_PROFILE, DEPENDENCY_ATTESTATION, ROUTE_PARITY, DISPLAY_POLICY_REVIEW, ROLLBACK_DRILL, OWNER_APPROVAL, etc. |
| subject_ids | yes | exact canonical contract IDs; no wildcard |
| gate_ids | yes | G0–G9 gates this evidence supports |
| contract_version | conditional | exact contract version |
| registry_snapshot_digest | conditional | exact immutable registry snapshot |
| source_commit | conditional | exact application commit |
| source_tree_digest | conditional | root tree or canonical source manifest digest |
| source_locators | conditional | file path + symbol + line/span + blob digest |
| schema_refs | conditional | input/output model IDs and schema digests |
| handler_ref | conditional | qualified handler symbol and source digest |
| runtime_build | conditional | immutable build fingerprint/service version |
| dependency_lock_digest | conditional | exact dependency lock and environment |
| oracle_ref/version | conditional | independent oracle implementation/reference and version |
| fixture_set_digest | conditional | reviewed golden-vector corpus digest |
| evidence_payload_digest | yes | digest of normalized evidence payload |
| producer | yes | automation identity or human reviewer identity |
| reviewer | conditional | independent reviewer identity and scope |
| outcome | yes | PASS, FAIL, INDETERMINATE, NOT_APPLICABLE |
| rationale | yes | concise reason and limits |
| created_at | yes | UTC timestamp |
| expires_at | yes | timestamp or explicit NEVER with approved rationale |
| supersedes | no | prior evidence_id(s) replaced by this record |
| revokes | no | evidence_id(s) explicitly revoked |
| provenance_ref | conditional | signed build/test/source attestation |
| signature_ref | conditional | authenticated envelope/key identity where available |
| ledger_sequence | yes | monotonic append sequence |
| record_digest | yes | canonical digest after D-06 approval |

Do not store raw low-entropy learner input hashes as anonymization. If request correlation is necessary, use a keyed digest with a separate key-management policy; default is no learner input/output in the evidence ledger.

## 4. Evidence classes and authoritative owners

| Evidence class | Primary producer | Independent reviewer/approver | Authoritative source |
|---|---|---|---|
| Source identity/handler provenance | PR0 static inventory job | architecture/code reviewer | pinned Git tree and blob hashes |
| Input/output schema evidence | contract schema validation job | contract owner/reviewer | versioned model/schema source |
| Semantic invariant evidence | deterministic test job | domain-capability reviewer | versioned semantic validator and fixtures |
| Independent oracle | oracle test job or external reference | independent verification reviewer | separately implemented oracle/reference |
| Security/isolation | security test job | security reviewer | threat model, test results, source/runtime hashes |
| Resource profile | benchmark/load-test job | runtime owner | pinned runner environment and measured receipts |
| Dependency provenance | build pipeline | dependency/security reviewer | lockfile, package artifact metadata, build provenance |
| Route/auth/admission parity | static + integration test jobs | Global Core owner | canonical registry and API route graph |
| Display/evidence policy | policy test job | evidence/pedagogy/domain reviewer | approved evidence mode and display policy |
| Rollback/operations | drill automation | operations owner | drill log and worker convergence receipts |
| Owner approval | named product/system owner | governance process | signed or authenticated decision record |

An automation job may attest that a test passed; it cannot decide that the test is sufficient for A1/A2/A3. That is a policy/reviewer decision.

## 5. G0–G9 evidence mapping

| Gate | Required evidence artifacts | PASS condition | Typical FAIL/EXPIRED trigger |
|---|---|---|---|
| G0 Identity | source inventory, unique identity record, handler provenance, source spans, inheritance/registration proof | exactly one canonical owner and source-backed handler for the pinned revision | duplicate/missing identity, handler drift, unresolved dynamic registration |
| G1 Input | input schema digest, field constraints, coercion/normalization matrix, semantic cross-field tests | strict schema and semantic behavior match approved contract | schema drift, unexpected coercion, missing required field or invalid cross-field state |
| G2 Route | router/registry parity, authorization tests, direct-call bypass tests, subject/capability binding | every route and direct execution entry enforces the same identity/policy | static allowlist divergence, bypass, wrong subject, stale contract |
| G3 Admission | measured CPU/memory/wall/output profile, concurrency/cancellation tests, dependency load profile | measured limits and admission/cancellation behavior fit approved budget | budget unmeasured, resource overrun, cancellation failure, dependency unavailable |
| G4 Output | output schema digest, error union, semantic invariants, byte/cardinality/truncation tests | success and error outputs validate and are bounded; partial output is explicit | invalid output, oversized output, silent truncation, incomplete status |
| G5 Verification | A0/A1/A2/A3 receipt, independence class, oracle/reference version, fixture digest, tolerance | required assurance and independence level passed for exact version | oracle mismatch, same-implementation oracle mislabelled, stale reference, inconclusive comparison |
| G6 Display | evidence mode policy, display decision table, fallback tests, prompt non-escalation tests | display is deterministic and cannot be upgraded by LLM/handler status | WITHHOLD/HUMAN_REVIEW content displayed, false verified label, unsafe fallback |
| G7 Security | threat review, parser/native library isolation, dependency scan, no-egress/no-secret tests, adversarial fixtures | no unresolved blocker for the stated execution scope | arbitrary eval/exec, unbounded parse, unauthorized egress, vulnerable dependency |
| G8 Operations | telemetry schema, per-identity kill switch, rollback drill, cache invalidation, worker convergence | rollback/monitoring work within approved limits | stale worker, failed kill switch, missing telemetry, incompatible rollback pair |
| G9 Owner | approval record, scope, exact version, environment, expiry, approver | explicit approval for the exact identity/version and exposure stage | absent, expired, ambiguous or revoked approval |

A single evidence record may support more than one gate only when its scope and test assertions genuinely cover each gate. Do not copy one PASS result into multiple gates by label alone.

## 6. Gate state machine

Gate states:

| State | Meaning | Can satisfy release gate? |
|---|---|---:|
| UNKNOWN | no evidence record exists | no |
| PENDING | evidence is being produced or reviewed | no |
| PASS | all required evidence is current and approved | yes |
| FAIL | required check failed | no |
| INDETERMINATE | comparison/evidence inconclusive | no |
| EXPIRED | previously valid evidence passed its expiry boundary | no |
| REVOKED | evidence or approval explicitly withdrawn | no |
| NOT_APPLICABLE | policy says the gate does not apply, with rationale and approver | only after policy approval |

Allowed transitions:
- UNKNOWN → PENDING
- PENDING → PASS / FAIL / INDETERMINATE
- PASS → EXPIRED / REVOKED / superseded by a new evidence revision
- FAIL → PENDING only after a new attempt is linked to a corrective change or documented cause
- INDETERMINATE → PENDING after a new reference, fixture or review plan is supplied
- EXPIRED → PENDING after new evidence is scheduled; never auto-restore PASS
- REVOKED → PENDING only under a new evidence chain and explicit revocation-resolution record
- NOT_APPLICABLE → PENDING/PASS/REVOKED if policy scope changes

Disallowed:
- FAIL → PASS without a new evidence record;
- EXPIRED → PASS by changing the clock or extending expiry in place;
- REVOKED → PASS by deleting the revocation;
- UNKNOWN → PASS by manual toggle;
- any gate → PASS based only on an LLM-generated rationale.

A gate status is a derived view over immutable evidence records and policy version. The ledger retains every transition event.

## 7. Freshness and expiry policy

No universal TTL should be invented for all evidence. Freshness depends on what can change:

| Evidence type | Freshness trigger |
|---|---|
| Source/handler provenance | any relevant source blob, commit or symbol mapping change |
| Schema validation | schema/model version or validation tool version change |
| Semantic fixtures | handler, validator, convention, oracle or fixture set change |
| Independent oracle | oracle version/reference dataset/tolerance/convention change |
| Security review | source, dependency, threat surface, runtime isolation or vulnerability status change |
| Resource profile | hardware/container/runtime/dependency/input envelope/concurrency change |
| Dependency attestation | lockfile, artifact digest, package advisory or build image change |
| Route parity | registry, router, API, auth, planner, orchestrator or validator code change |
| Display policy | evidence mode, prompt, lesson schema, source authority or risk policy change |
| Rollback drill | deployment topology, worker model, cache, registry lifecycle or kill-switch implementation change |
| Owner approval | contract version, scope, audience, environment, duration or approver authority change |

Every evidence record must state either:
- explicit `expires_at`, derived from an approved freshness policy; or
- `NEVER` with a documented reason and named approver.

NEVER means no time-based expiry, not immunity from source/dependency/policy invalidation. Event-based invalidation always applies.

For dynamic sources (law, history/current affairs, election data, health guidance, external scientific mechanisms), a freshness policy must include an authoritative update signal or a bounded review interval. If no defensible interval exists, the source cannot support a current verified claim.

## 8. Supersession and revocation propagation

### 8.1 Dependency graph

Evidence dependencies form a directed graph:
- source blob → handler provenance;
- handler provenance → contract identity;
- schema source → input/output schema validation;
- oracle implementation + fixture set → verification receipt;
- dependency lock + build image → runtime build fingerprint;
- registry snapshot + route/auth code → route parity evidence;
- all gate evidence → readiness decision;
- readiness decision + owner approval → activation decision;
- activation decision → runtime flag/config snapshot;
- runtime receipt → display eligibility/cache entry.

When an upstream node changes, every descendant is re-evaluated. A changed handler source invalidates semantic/oracle evidence that was bound to the prior handler hash, but does not automatically invalidate unrelated source provenance.

### 8.2 Revocation events

Revocation reasons include:
- evidence producer key compromised;
- source reference withdrawn, corrected or superseded;
- oracle defect or fixture corruption discovered;
- dependency vulnerability or malicious package evidence;
- reviewer approval withdrawn or found outside reviewer scope;
- runtime build/registry mismatch;
- privacy/security incident;
- owner decision revoked.

Each revocation record includes:
- revocation_id;
- target evidence/approval/contract IDs;
- reason code and rationale;
- issuer identity and authority;
- timestamp;
- affected dependency descendants;
- required action (invalidate, disable, withhold, investigate);
- resolution evidence reference.

### 8.3 Propagation behavior

- Revoke the affected gate immediately.
- Recompute readiness for all descendant identities.
- Disable only identities whose dependency paths are affected; shared dependency defects may disable multiple subjects.
- Prevent new admission before asynchronous cache/worker convergence begins.
- At display time, check revocation generation so already-computed results cannot be shown after their evidence is revoked.
- Invalidate cached outputs bound to affected contract/registry/evidence generation.
- Preserve old receipts for audit, marked REVOKED; do not rewrite them as if they never passed.
- Require new evidence and approval before reactivation.

## 9. Evidence bundle and attestation interoperability

The ledger should not invent a proprietary build-provenance format when established attestation models can represent immutable subjects and their provenance.

Recommended compatibility:
- represent build/source/test evidence as a typed predicate bound to a subject digest;
- keep the predicate schema/version explicit;
- retain an authenticated envelope/signature reference when the build or evidence platform supports it;
- use SLSA provenance for build artifact inputs, builder and process provenance where practical;
- use in-toto Statement/Predicate concepts for other typed evidence claims;
- keep MindLoom-specific G0–G9 gate semantics in its own versioned predicate, rather than claiming generic SLSA provenance proves capability correctness.

SLSA provenance describes how an artifact was produced and identifies build inputs/dependencies; it does not establish the mathematical correctness of a MindLoom handler. in-toto separates the artifact subject, predicate type and predicate metadata, which is a useful evidence-ledger model. [SLSA provenance](https://slsa.dev/spec/v1.0/provenance), [in-toto Attestation Framework](https://github.com/in-toto/attestation), [NIST SSDF](https://csrc.nist.gov/Projects/ssdf).

## 10. Activation decision receipt

An activation decision is a separate immutable record, not a mutation of gate evidence:

| Field | Meaning |
|---|---|
| activation_decision_id | unique decision ID |
| contract_id/version | exact identity/version |
| registry_snapshot_digest | exact registry |
| runtime_build | exact build |
| gate_evidence_ids | all evidence records used |
| gate_state_vector | G0–G9 derived state at decision time |
| route_disposition | LS/SIO/INTERNAL_ONLY/BLOCKED |
| target_stage | STATIC_SHADOW, ISOLATED_TEST, CANARY or ACTIVE |
| environment/audience | exact exposure scope |
| owner_approval_ref | explicit approval record |
| start_at / expires_at | time window |
| rollback_plan_ref | tested rollback plan |
| decision | APPROVE, REJECT, HOLD, REVOKE |
| decision_reason | rationale |
| decided_by | authorized approver |
| created_at | UTC timestamp |
| decision_digest | canonical digest after D-06 approval |

The decision must be rejected if any required gate is not PASS (or approved NOT_APPLICABLE), the registry/runtime digest is stale, or owner approval is absent. An activation decision never changes the underlying evidence.

## 11. Ledger integrity, access and privacy

- Append-only storage with restricted writer roles.
- Producers may submit evidence only for their authorized evidence type.
- Reviewers may approve/reject but cannot silently rewrite source artifacts.
- Owner approval requires authenticated identity and exact scope.
- All updates are new events with monotonic sequence and predecessor digest.
- Exportable ledger snapshots include record digests and a verifiable chain/root digest.
- No raw learner prompt, source text, credential, API key or private personal data in the ledger by default.
- Access to reviewer identity and incident metadata is role-limited.
- Retention duration is an owner/privacy decision; do not retain raw execution payloads merely to make audits easier.
- Ledger outage or signature verification failure causes readiness/activation decisions to fail closed; existing approved runtime policy may continue only if its locally pinned, unexpired signed snapshot remains valid.

## 12. Findings

| ID | Severity | Finding / decision |
|---|---|---|
| LED402-01 | BLOCKER | a manually edited readiness boolean is not auditable evidence |
| LED402-02 | HIGH | all gates need exact artifact/version bindings and source attribution |
| LED402-03 | HIGH | time expiry alone is insufficient; event-driven invalidation is required |
| LED402-04 | HIGH | shared dependencies require graph-based revocation propagation |
| LED402-05 | HIGH | activation approval must be separate from test/evidence PASS |
| LED402-06 | HIGH | a build attestation does not prove mathematical/domain correctness |
| LED402-07 | HIGH | revocation must block display/cache reuse, not only future handler calls |
| LED402-08 | MEDIUM | privacy-safe evidence correlation must avoid plain hashes of low-entropy learner inputs |

## 13. Acceptance gates

- [ ] Every evidence record has unique ID, subject identity, evidence type, producer, outcome, provenance and digest.
- [ ] All G0–G9 gates map to explicit evidence artifacts and owners.
- [ ] Gate transitions are append-only and invalid transitions are rejected.
- [ ] PASS requires current evidence bound to exact contract/runtime/dependency versions.
- [ ] FAIL/EXPIRED/REVOKED never silently become PASS.
- [ ] Freshness includes event-based invalidation, not only TTL.
- [ ] Supersession preserves prior evidence history.
- [ ] Revocation propagates through the dependency graph to readiness, activation, caches and display.
- [ ] Owner approval is a separate scoped immutable decision.
- [ ] SLSA/in-toto provenance is used only for provenance claims, not correctness claims.
- [ ] Ledger outage or integrity failure cannot create a new activation approval.
- [ ] No source, test, dependency, runtime or activation change is made by this document.

## 14. Status and next batch

D-01 remains PENDING. The per-identity evidence ledger, G0–G9 gate states, expiry/supersession/revocation semantics and activation decision receipt are specified. No identity becomes enabled by this work.

No source, schema, tests, dependencies, API, database, migration, PR, merge, capability activation or deployment changed.

**Next Batch 403 — D-01 Evidence Independence, Reviewer Separation and Contradictory-Result Adjudication Protocol.**

- Define evidence producer vs reviewer vs approver separation.
- Specify oracle independence review and correlated-error risk.
- Define contradictory oracle/source results and escalation.
- Establish reviewer scope, expiry, revocation and conflict-of-interest handling.
- Documentation-only; no ledger or runtime implementation.
