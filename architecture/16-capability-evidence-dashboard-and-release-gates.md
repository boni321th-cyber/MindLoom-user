# 16 — Capability Evidence Dashboard Schema & Release-Gate State Machine

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** Evidence Governance and Production Eligibility  
**Document ID:** MINDLOOM-EVIDENCE-GATE-016  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — proposed governance contract; not implemented or approved  
**Parent documents:** 00 Architecture Plan; 03 Policy Runtime Claim Release Review; 04 Runtime Execution Contract; 05 Claim Verification & Lesson Release; 09 Capability Correctness/Dependency/Resource Evidence; 13 Oracle Tracker and Benchmark Protocol; 14 Test Reference and Oracle Gap Audit; 15 CI and Benchmark Checkpoint Audit  
**Repository:** boni321th-cyber/MindLoom-user  
**Branch:** docs/mindloom-architecture-plan  
**Scope:** one canonical evidence record per capability, append-only evidence runs, freshness/invalidation rules, aggregate dashboard semantics and production release-gate state machine.  
**Change type:** Documentation only. No application code, schema, database, tests, dependencies, merge or deployment changed.

> Capability readiness is multidimensional. A single green “ready” flag cannot represent correctness, dependencies, resources, security, cancellation and release approval without hiding missing evidence.

---

## 0. Design objective

Create one canonical view for all 58 capabilities and shared runtime components without conflating:
- declared vs registered;
- registered vs handler importable;
- importable vs dependency ready;
- executable vs independently correct;
- test reference vs test run;
- correctness vs resource boundedness;
- timeout response vs actual process termination;
- health label vs production service;
- technically eligible vs formally approved for release.

The dashboard is an evidence index and gate evaluator. It must not become a second capability registry, duplicate claim_evidence_auditor.py or a substitute for source manifests.

### 0.1 Primary design principles

1. Unknown is not pass and not fail.
2. Not applicable requires a reason and reviewer; it is not a shortcut around a gate.
3. Every pass references an immutable evidence artifact.
4. Evidence is bound to exact source, schema, dependency and target environment versions.
5. Shared helper changes invalidate evidence for every capability that uses that helper.
6. Production eligibility is computed from gate evidence; it is not manually toggled.
7. Release approval is separate from technical correctness.
8. The system must support a capability being shadow-only or disabled even when its code executes.
9. One capability's evidence cannot be inherited by another solely because they share a library or handler.
10. No numerical resource budget is defined until benchmark data exists.

---

## 1. Canonical identity and ownership

Every capability row uses a canonical ID:

- direct: subject_id:capability_id
- shared: subject_id:capability_id plus implementation_owner=shared.cross_discipline_capabilities

The canonical ID must remain stable across UI labels and aliases. Display names can change without changing identity; semantic changes require a schema/capability version bump.

Each row records:
- subject_id;
- capability_id;
- canonical_id;
- implementation_owner;
- handler_module;
- handler_symbol;
- handler_source_digest;
- capability_version;
- input_schema_version;
- output_schema_version;
- runtime_class (unassigned until measured);
- risk_tier;
- current_release_state;
- computed_eligibility_state.

---

## 2. Evidence dimensions and allowed states

Every evidence dimension has one of the following states:

| State | Meaning | Gate effect |
|---|---|---|
| UNKNOWN | No reliable evidence or mapping exists | Blocks production eligibility |
| NOT_STARTED | Work is planned but no evidence run exists | Blocks |
| IN_PROGRESS | Evidence collection is active | Blocks |
| PASS | Evidence passed for an exact version and environment | Satisfies this gate only |
| FAIL | Evidence demonstrates a requirement is not met | Blocks and requires remediation/disable |
| BLOCKED | Evidence cannot be collected due to missing asset/provider/access | Blocks |
| NOT_APPLICABLE | Gate genuinely does not apply, with written reason and reviewer | Satisfies only after approval |
| STALE | Previously passing evidence no longer matches current source/schema/dependency/environment | Blocks until rerun |
| WAIVED | Explicit risk acceptance for a non-critical gate, with owner and expiry | Does not satisfy critical gates; requires governance approval |

WAIVED is not permitted for:
- authorization/authentication;
- independent correctness where the capability makes factual claims;
- required schema validation;
- enforceable input/output bounds;
- resource limits for untrusted/native/long-running execution;
- hard cancellation where isolation is required;
- provenance for evidence-backed claims;
- source-rights/licence permission for any source-processing operation;
- mandatory domain/legal/safety review.

---

## 3. Evidence dimensions

Each capability has separate gate records:

| Gate ID | Evidence dimension | PASS requires |
|---|---|---|
| G01 | identity_and_source | Exact capability, handler symbol, source digest and version mapped |
| G02 | registration | Runtime registry confirms the capability is registered under the canonical ID |
| G03 | handler_import | Exact handler imports in the intended runtime image without hidden fallback |
| G04 | dependency_readiness | All required packages/native assets/models are installed, versioned and import/probe successfully on target |
| G05 | input_schema | Typed schema enforces required/optional/null fields, ranges, units, cross-field and nested constraints before execution |
| G06 | input_complexity | Every collection, nested dimension, parser input and numeric magnitude has an enforceable bound |
| G07 | output_contract | Versioned output schema, output cardinality and serialized byte cap are enforced |
| G08 | test_evidence | Boundary, invalid, regression and integration tests ran against exact source/environment |
| G09 | independent_oracle | Independent oracle or appropriate human-labelled/structural oracle passed with fixture digest and tolerance |
| G10 | resource_profile | Cold/warm, max-valid, pathological-valid and concurrency measurements exist on target-equivalent runtime |
| G11 | resource_enforcement | Admission budget, concurrency cap and output budget are enforced before/during execution |
| G12 | isolation | Required process/worker/container boundary exists for native/parser/untrusted/heavy work |
| G13 | cancellation | Deadline and actual work termination were verified; Future timeout alone is insufficient |
| G14 | authorization | Principal, scope, reviewer permissions and tenant boundaries are enforced |
| G15 | provenance_and_claims | User-visible factual claims preserve evidence source, confidence and limitation semantics |
| G16 | observability | Structured metrics/logs expose latency, CPU/RSS, queue wait, dependency errors, timeouts and output size |
| G17 | recovery_and_idempotency | Retry, duplicate execution, crash/restart, stale job and cache recovery are tested |
| G18 | domain_scope_review | Domain limitations and risk-tier-specific expert review are recorded |
| G19 | release_review | Technical gates pass and authorized owner approves shadow/canary/production promotion |
| G20 | source_rights_and_operation_permission | Every source-processing/use operation is covered by a valid licence or counsel-approved legal basis bound to the exact source/version and operation scope |

Some gates may be NOT_APPLICABLE for a pure deterministic local function, but the rationale must be explicit. For example, external-I/O retry may be N/A for a pure arithmetic handler; resource profile is not N/A for a public API capability.

---

## 4. Canonical evidence record schema

The dashboard should use an append-only evidence-run model. A current capability row points to the latest valid evidence for each gate; historical runs remain immutable.

### 4.1 Capability record

| Field | Type / rule | Purpose |
|---|---|---|
| canonical_id | Stable string, unique | Subject-scoped capability identity |
| subject_id | Enum from canonical 25 subjects | Ownership |
| capability_id | Stable ID | Manifest identity |
| implementation_owner | Module/handler owner | Direct vs shared helper |
| handler_module | Import path | Source mapping |
| handler_symbol | Function/callable name | Exact execution target |
| handler_digest | SHA-256 | Detect code drift |
| capability_version | Semver or explicit contract version | Semantic compatibility |
| input_schema_version | Version | Invalidation key |
| output_schema_version | Version | Invalidation key |
| dependency_set_digest | Lock/native/model digest | Runtime dependency identity |
| target_environment_id | Named deployment/worker profile | Runtime target |
| runtime_class | A/B/C/D/E or UNASSIGNED | Assigned only after measurement |
| risk_tier | Low/medium/high/critical with rationale | Review depth |
| release_state | State machine in section 7 | Operational release status |
| eligibility_state | Computed state in section 5 | Technical eligibility |

### 4.2 Evidence-run record

| Field | Type / rule | Purpose |
|---|---|---|
| evidence_run_id | Immutable UUID/ULID | Unique run |
| canonical_id | Foreign key | Capability |
| gate_id | G01..G20 | Which requirement was evaluated |
| state | Allowed evidence state | PASS/FAIL/UNKNOWN/etc. |
| source_commit | Exact Git commit SHA | Source provenance |
| handler_digest | Exact digest | Handler identity |
| schema_digest | Exact schema digest | Contract identity |
| dependency_digest | Exact lock/native/model digest | Dependency identity |
| environment_digest | Image + OS + Python + resource quota | Runtime identity |
| test_oracle_benchmark_id | Run identifier | Test/oracle/benchmark source |
| artifact_uri | Immutable artifact location | Raw logs/results |
| artifact_digest | SHA-256 | Tamper detection |
| started_at / completed_at | UTC timestamp | Timing |
| operator_or_ci_identity | CI workflow/job or authorized reviewer | Accountability |
| notes | Structured short note | Failure reason/limitations |
| expires_at | Explicit expiry or null | Evidence freshness policy |
| invalidated_by | Change event ID or null | Why stale |

No evidence record may be edited in place after creation. Corrections create a new record and mark the prior record superseded/stale.

### 4.3 Resource profile record

Resource profile references the benchmark protocol in doc 13 and captures:
- fixture/profile ID;
- input bytes and cardinality;
- wall time and CPU user/system;
- peak RSS;
- output bytes;
- cold/warm state;
- concurrency;
- queue wait;
- timeout;
- cancellation requested;
- process actually terminated;
- cache bytes before/after;
- raw sample artifact digest.

### 4.4 Source-rights and operation-permission record

This record is maintained by Shared Knowledge and approved/audited through the Governance Control Plane. It is separate from the factual claim evidence record.

Required fields:
- rights_case_id and source_id;
- work title, publisher/rightsholder and edition/language;
- exact source file SHA-256;
- asserted and confirmed rightsholder;
- licence document ID/hash or statutory exception/legal opinion ID;
- signatory identity and authority evidence;
- allowed_operations and prohibited_operations;
- operation scope: access, OCR/extraction, temporary processing, storage, indexing, embeddings, retrieval, prompt/provider transmission, quotation/display, translation/adaptation, audio/accessibility, training/fine-tuning;
- permitted vendors/subprocessors and processing locations;
- territory, effective date, expiry and revocation state;
- retention, backup, deletion and takedown terms;
- attribution requirements;
- legal reviewer/counsel approval reference;
- status: UNKNOWN, REQUESTED, EVIDENCE_RECEIVED, COUNSEL_REVIEW, LICENSED, EXCEPTION_APPROVED, RESTRICTED, EXPIRED, WITHDRAWN.

A licence for one operation does not imply permission for another. “Free to download”, a user upload, or an external dataset's metadata licence is not sufficient evidence. Unknown/expired/withdrawn permission blocks the affected operation. A NOT_APPLICABLE decision requires a written reason and authorized reviewer. Internal risk acceptance cannot waive missing legal permission.



---

## 5. Computed eligibility logic

Eligibility is a deterministic aggregation, not a human-authored badge.

### 5.1 State calculation

- INELIGIBLE: any critical gate is FAIL, or a required control is absent.
- BLOCKED: at least one required gate is BLOCKED and no critical FAIL is recorded.
- NEEDS_EVIDENCE: one or more required gates are UNKNOWN, NOT_STARTED or IN_PROGRESS.
- STALE: a required prior PASS is stale and no current matching PASS exists.
- TECHNICALLY_ELIGIBLE: all applicable critical and required gates G01–G18 and G20 are PASS or approved NOT_APPLICABLE, and all evidence is fresh.
- RELEASE_APPROVED: TECHNICALLY_ELIGIBLE plus G19 approval for a defined release stage.
- DISABLED: explicit operational kill switch/disable state; this overrides eligibility for execution.

The dashboard must expose the reason list and gate-by-gate status; it must never display only a single green state.

### 5.2 Required gate policy

Critical gates for all public capabilities:
- G01 identity/source;
- G02 registration;
- G03 handler import;
- G04 dependency readiness;
- G05 input schema;
- G06 input complexity;
- G07 output contract;
- G08 test evidence;
- G09 independent oracle or approved structural/human oracle;
- G10 resource profile;
- G11 resource enforcement;
- G14 authorization;
- G15 provenance/claim semantics where factual claims are returned;
- G16 observability;
- G18 domain scope review;
- G19 release review.

Conditional critical gates:
- G12 isolation and G13 cancellation are mandatory for native code, parser-heavy, untrusted, provider/network or long-running work.
- G17 recovery/idempotency is mandatory for queued jobs, external I/O and durable writes.
- G20 source rights and operation permission is mandatory whenever a capability ingests, stores, indexes, embeds, retrieves, transmits, translates/adapts, displays, narrates or trains on third-party or user-supplied protected material. It may be NOT_APPLICABLE only for independently authored/no-source operations with a written rationale.

No gate may be omitted solely because a handler currently executes quickly on a developer laptop.

---

## 6. Evidence freshness and invalidation

Evidence is valid only for the source/dependency/schema/environment tuple recorded in its run.

| Change event | Evidence to mark STALE |
|---|---|
| Handler source digest changes | G08, G09, G10, G11, G12, G13 as applicable |
| Shared helper implementation changes | Same gates for every capability using that helper |
| Input schema changes | G05, G06, G08, G09, G10, G11 |
| Output schema changes | G07, G08, G10, G11, G15 |
| Dependency lock/native library/model changes | G03, G04, G08, G09, G10, G11, G12 |
| Python/OS/container image changes | G03, G04, G08, G10, G11, G12, G13 |
| CPU/RAM quota or worker topology changes | G10, G11, G12, G13, G16, G17 |
| Parser/algorithm implementation changes | G08, G09, G10, G11, G12 |
| Prompt/teacher-delivery behavior changes | Human teaching review and relevant G15/G18; do not stale numeric oracle evidence unless handler semantics changed |
| New vulnerability or incident | Affected security/resource/authorization gates immediately stale or fail |
| Evidence reaches explicit expiry | Corresponding gate becomes STALE |

Evidence expiry must be risk-based and configured per gate. Do not invent a universal 30-day or 90-day expiry. A critical security incident invalidates relevant evidence immediately.

---

## 7. Operational release state machine

Technical eligibility and operational release state are separate.

### 7.1 Release states

- DRAFT — not ready for evaluation.
- IN_RESEARCH — source/research work ongoing.
- BLOCKED — known missing prerequisite.
- SHADOW_ONLY — executes only for observation; result not used to teach/answer.
- CANARY — limited authorized traffic with rollback trigger.
- PRODUCTION_APPROVED — explicit release approval with current evidence.
- DISABLED — kill switch prevents execution.
- ROLLED_BACK — previously promoted version withdrawn.

### 7.2 Allowed transitions

| From | To | Required condition |
|---|---|---|
| DRAFT | IN_RESEARCH | Source/owner identified |
| IN_RESEARCH | BLOCKED | Missing evidence or hard issue documented |
| IN_RESEARCH | SHADOW_ONLY | Technical gates for shadow use pass; output cannot affect learner answer |
| BLOCKED | IN_RESEARCH | Remediation evidence is available |
| SHADOW_ONLY | CANARY | G01–G18 required gates pass, shadow observations reviewed, canary owner approves |
| CANARY | PRODUCTION_APPROVED | Canary metrics and correctness review pass; rollback path verified; G19 approved |
| CANARY | ROLLED_BACK | Error/correctness/resource threshold breached |
| PRODUCTION_APPROVED | DISABLED | Kill switch or security/quality incident |
| PRODUCTION_APPROVED | ROLLED_BACK | Release withdrawn after regression/incident |
| ROLLED_BACK | IN_RESEARCH | Root cause and remediation plan approved |
| Any non-disabled state | DISABLED | Emergency stop or governance decision |

No transition may skip from DRAFT/IN_RESEARCH directly to PRODUCTION_APPROVED.

### 7.3 Canary rollback triggers

Each capability's canary plan must define measurable triggers before traffic is enabled:
- oracle mismatch or critical factual error;
- schema validation bypass;
- authorization violation;
- p95/p99 latency breach against measured budget;
- CPU/RSS/output cap breach;
- cancellation failure;
- provider/dependency failure rate;
- queue saturation or stale job growth;
- output provenance loss;
- human review critical-error flag.

Thresholds must be set from baseline/benchmark evidence and service SLO, not guessed here.

---

## 8. Dashboard presentation contract

A dashboard row should show:
- capability identity and handler;
- release state;
- computed eligibility;
- risk tier and runtime class;
- 19 gate statuses (compact summary + expandable evidence);
- source/dependency/environment digests;
- latest oracle/test/benchmark run IDs;
- evidence freshness and stale reasons;
- blocking issues;
- owner and next action.

Dashboard filters:
- subject;
- release state;
- computed eligibility;
- risk tier;
- runtime class;
- dependency group;
- missing oracle;
- stale evidence;
- resource profile missing;
- isolation/cancellation required;
- production-approved.

Do not use a single overall green badge when one or more gates are UNKNOWN. Display the highest-severity blocker and count of missing evidence.

### 8.1 Aggregated subject status

A Subject Engine is not production-ready merely because all its capability rows exist. Subject-level readiness is computed from:
- all capabilities intended for exposure;
- shared helper dependencies;
- GlobalCore routing;
- claim/lesson release behavior;
- subject-specific source/review boundaries.

A subject may be PARTIAL if only some capabilities are approved. Report the exact approved capability subset; never label the entire subject production-ready from one passing capability.

---

## 9. Relationship to existing architecture components

- Subject Engine Registry remains the source of declared capability identity and handler mapping.
- Capability Runtime remains the execution/admission enforcement layer.
- Domain Verification and Claim Evidence Auditor remain responsible for claim-level factual evidence.
- Independent Evaluation owns oracle fixtures and benchmark comparisons.
- Governance Control Plane owns gate policy, waivers, approvals, kill switches and audit history.
- Dashboard is a read model over these records; it does not become a second runtime registry or a new execution engine.

The evidence dashboard should initially be a generated report/artifact or read-only view. Do not add a new database solely to display statuses until retention, multi-user approvals and query requirements justify it.

---

## 10. Current 58-capability baseline

At the time of this document:
- 58 capability IDs are identified;
- 27 direct handlers and 31 shared-helper handlers have source-level contracts;
- test-reference mappings exist for 55 common matrix IDs plus separate one_sample_t_test;
- two direct capabilities lack dedicated tests in the targeted audit;
- independent oracle runs are not established;
- target resource profiles are unmeasured;
- optional dependency target readiness is incomplete;
- several high-risk isolation/cancellation gaps remain;
- no capability is technically eligible or production-approved based on the evidence currently collected.

Do not pre-populate PASS states from documentation references alone. Initial dashboard rows should show source mapping as PASS only after digest binding, while other gates remain UNKNOWN/NOT_STARTED until their evidence artifacts exist.

---

## 11. Implementation sequence (proposed, not authorized)

1. Define a versioned JSON Schema/data dictionary for capability, evidence-run and release-decision records.
2. Generate the 58 current capability rows from actual manifests, not copied hand-maintained lists.
3. Add a source-digest and dependency-digest collector.
4. Import existing test-reference and oracle tracker metadata as references, not PASS evidence.
5. Attach immutable CI/oracle/benchmark artifacts.
6. Implement pure eligibility aggregation with table-driven tests.
7. Implement stale-evidence invalidation on source/schema/dependency/environment changes.
8. Expose a read-only dashboard report.
9. Add governance approval workflow for shadow/canary/production.
10. Integrate runtime admission only after the dashboard's gate policy has been reviewed and approved.

The dashboard must not be allowed to mark a capability eligible if the runtime itself does not enforce the corresponding input/output/resource controls.

---

## 12. Audit limitations and next batch

This document defines a proposed evidence contract. It does not:
- create a JSON schema, DB table, dashboard or CI job;
- run eligibility calculations;
- mark any gate PASS;
- set numeric resource budgets or expiry periods;
- authorize shadow/canary/production;
- alter runtime admission code.

**Historical next-batch pointer:** the requested contradiction audit was completed as Batch 14 in doc 17. The Batch 98 follow-up is recorded in doc 101 and adds G20 source-rights/operation permission. The next work is owner review of D01–D14 and external rights evidence; no implementation is authorized by this document.

**Current conclusion:** the proposed dashboard makes unknown evidence visible and prevents registration/smoke tests from being confused with production readiness. It is a draft governance contract and has not been implemented or approved.


### Supplemental update — Batch 98: source-rights gate

G20 source_rights_and_operation_permission is added as a proposed evidence gate. It is separate from:
- G14 authorization (who may access/use a resource within MindLoom);
- G15 provenance/claim semantics (what evidence supports a factual claim);
- G20 legal permission (whether the source may be processed or used for this exact operation).

For NCTB source-backed operations, G20 remains UNKNOWN/BLOCKED until the rightsholder, legal basis and operation-specific permission are evidenced. This update is a draft; owner/counsel approval and implementation remain pending.
