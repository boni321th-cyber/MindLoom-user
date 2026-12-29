# D-01 Job Observability, SLO/Error-Budget Model and Queue/Worker Incident Response — Batch 414

**Document ID:** MINDLOOM-ARCH-419  
**Research batch:** 414  
**Status:** IN_RESEARCH / DRAFT — observability and incident policy; no monitoring implementation  
**Application source baseline:** main 9fc8cbb210a758fcd88481487e007f64ad81f6ac (revalidate before implementation)  
**Parent:** Documents 407, 410–418  
**Decision:** D-01 remains PENDING owner approval

---

## 1. Executive result

MindLoom must measure asynchronous job reliability end-to-end, not only API process health. A job can be accepted but never start, start but never finish, finish but fail verification, or finish successfully but fail owner-authorized result delivery.

This batch defines:
- job/worker service-level indicators (SLIs);
- per-job-class SLO and error-budget model;
- low-traffic alerting safeguards;
- trace/log/metric correlation;
- incident severity and response;
- queue, worker, provider, privacy and correctness incident runbooks.

No numeric SLO targets are set because there is no measured baseline in this batch. Google SRE guidance recommends choosing SLIs that represent user-relevant behavior, then setting stakeholder-approved objectives and an actionable error-budget policy; low-traffic systems require care because a single event can distort rates. [Google SRE: Service Level Objectives](https://sre.google/sre-book/service-level-objectives/), [Implementing SLOs](https://sre.google/workbook/implementing-slos/), [Low-traffic alerting](https://sre.google/workbook/alerting-on-slos/).

## 2. Observability model

Three layers must be measured separately:

1. **API service:** request acceptance, authentication, rate limits, response latency and base dependency health.
2. **Job system:** admission, queue wait, claims, leases, retries, execution, cancellation, output persistence and result retrieval.
3. **Capability quality:** schema/semantic verification, display decision, source freshness and learner-visible completion.

An API returning HTTP 202 means only that the request was accepted/queued; it is not job success. A worker reporting SUCCEEDED is not proof that the output passed verification or was delivered to the owner.

## 3. Core job SLIs

| SLI | Definition | Denominator/notes |
|---|---|---|
| accepted_job_completion | accepted eligible jobs reaching SUCCEEDED within their declared deadline | count only jobs accepted into queue; report class and contract |
| end_to_end_job_latency | accepted_at → result_ready_at | report distribution by job class; include queue wait + execution + persistence |
| queue_wait_latency | claimed_at − queued_at | only jobs that were admitted; also track jobs never claimed |
| job_start_success | admitted jobs that receive a valid worker claim before expiry | queue availability and worker capacity |
| execution_success | RUNNING attempts that reach valid terminal outcome | separate correctness/verification from execution success |
| result_delivery_success | owner-authorized result retrieval succeeds before expiry | include storage and authorization failures separately |
| verification_pass_rate | outputs passing required independent verification | denominator is all outputs requiring verification; INDETERMINATE is not PASS |
| false_verified_label | output shown as VERIFIED when evidence/policy does not support it | target is zero; any event is an incident |
| cancellation_ack_latency | cancellation request → worker-confirmed stop | distinguish request accepted from process termination |
| lease_recovery_rate | expired/lost leases safely recovered without duplicate side effects | track ambiguous outcomes separately |
| retry_amplification | attempts per accepted job | detects retry storms/provider instability |
| resource_budget_compliance | jobs remaining within approved CPU/memory/disk/wall/output budgets | unmeasured budgets cannot be counted compliant |
| queue_saturation | queued + claimed + running work against approved capacity | report by class and globally |
| worker_freshness | active workers with current heartbeat/build/lock/asset digest | stale worker is not ready |
| payload_retention_compliance | expired/deleted payloads removed from active stores/caches within policy | backups measured under separate schedule |

Do not combine all these into a single success percentage. A job can execute successfully but be withheld because verification is indeterminate; that is a correct safety outcome, not a system success for learner completion.

## 4. SLO scope and target-setting protocol

SLOs should be defined separately for:
- API request acceptance;
- J0 short CPU jobs;
- J1 numeric CPU jobs;
- J2 native science;
- J3 document/parser;
- J4 provider/network;
- J5 model inference;
- J6 notebook sandbox;
- J7 retrieval.

For each SLO:
- identify user-visible behavior;
- define eligible request/job population;
- define event and time window;
- specify exclusions (planned maintenance, user cancellation, invalid input) with reasons;
- set target only after baseline measurement;
- obtain product/operations/domain owner approval;
- publish a refinement/review cadence;
- bind SLO policy version to monitoring configuration.

A timeout caused by a worker overload is not excluded as "user cancellation". A capability intentionally BLOCKED by policy should be measured as availability/unavailability, not as a successful calculation.

### 4.1 Target calibration
1. Instrument a representative baseline period.
2. Validate event definitions against actual job state transitions.
3. Segment by job class, capability and environment.
4. Determine sufficient sample volume and confidence.
5. Review learner impact and risk class.
6. Propose latency/availability targets and allowed error budget.
7. Obtain owner approval.
8. Alert on budget burn and investigate trends.
9. Revisit targets after workload or architecture changes.

No default 99%, 99.9%, queue size, p95 latency or retry target is invented here.

## 5. Error-budget policy

Error budget is the allowed unreliability derived from the approved SLO. It must drive decisions, not become a vanity KPI.

Proposed policy:
- when error budget is healthy, planned feature work may proceed under ordinary release gates;
- when burn rate accelerates, freeze expansion of affected canaries and investigate;
- when the budget is exhausted, stop optional rollout/expansion for that service class and prioritize reliability remediation;
- critical security, privacy, correctness and false-verified incidents trigger immediate containment regardless of remaining budget;
- no error budget can override G0–G9 or owner approval;
- a capability's error budget is not shared with unrelated job classes if their failure modes are independent.

For low-traffic classes, use absolute critical-event alerts and longer evaluation windows rather than paging on one noisy percentage sample. Google SRE documents that a single failure in a low-volume service can create misleading burn-rate alerts. [Google SRE alerting on SLOs](https://sre.google/workbook/alerting-on-slos/), [Error budget policy](https://sre.google/workbook/error-budget-policy/).

## 6. Trace and metric correlation

### 6.1 Trace spans
Recommended span chain:
- API request;
- authentication/admission;
- job create;
- queue publish/commit;
- worker receive/claim;
- process attempt;
- provider/native operation;
- output persist;
- verification;
- display decision;
- owner result retrieval.

For asynchronous work, preserve trace context through a job trace link rather than pretending the worker operation is a synchronous child span of a request that has already ended. OpenTelemetry messaging conventions use links to correlate producer and consumer processing across message lifecycles. [OpenTelemetry messaging spans](https://opentelemetry.io/docs/specs/semconv/messaging/messaging-spans/).

### 6.2 Metric labels
Use low-cardinality labels:
- job_class;
- capability_family;
- stable reason_code;
- environment;
- worker_role;
- status class.

Do not use job_id, user_id, prompt text, source URL, model output or raw exception as metric labels. High-cardinality identifiers belong in access-controlled traces/logs when required.

### 6.3 Required event sequence
Every job emits structured state-transition events:
- job accepted/rejected;
- queued;
- claimed;
- running;
- heartbeat renewed/lost;
- retry scheduled;
- cancellation requested/acknowledged;
- output stored;
- verification completed;
- result delivered/withheld;
- expired/deleted.

Each event binds job_id, attempt_id, worker/build digest, contract/registry snapshot and timestamp, but excludes raw payload.

## 7. Dashboards

### 7.1 Service overview
- API request availability/latency;
- Supabase/provider connectivity state;
- current base service build;
- current registry snapshot;
- API memory/CPU/cold-start;
- rate-limit store failure mode.

### 7.2 Queue and worker
- queue depth and oldest age by class;
- enqueue-to-start latency;
- active/idle/stale workers;
- lease expiry and recovery;
- attempts per job;
- cancellation acknowledgement;
- worker resource utilization;
- queue admission rejection reasons;
- storage backlog/cleanup lag.

### 7.3 Capability quality
- accepted job completion;
- output schema failure;
- oracle PASS/FAIL/INDETERMINATE;
- WITHHOLD/HUMAN_REVIEW/RETRIEVAL_ONLY distribution;
- source freshness/withdrawal;
- false verified label (zero tolerance);
- capability unavailable reason codes.

### 7.4 Privacy/retention
- payload bytes by data class;
- oldest unexpired job;
- expired object deletion lag;
- cache invalidation lag;
- cross-tenant authorization denials;
- access to service-role worker operations;
- audit log integrity.

## 8. Incident severity model

| Severity | Example | Immediate response |
|---|---|---|
| SEV0 CRITICAL | cross-tenant data exposure, credential leak, false verified result for high-risk claim, unauthorized code execution | stop affected path, revoke credentials/flags, withhold outputs, preserve evidence, notify owner/security |
| SEV1 MAJOR | queue-wide outage, widespread worker loss, data loss, systemic stale lease/duplicate side effect | stop new admission for affected class, protect accepted jobs, restore known-good worker/registry |
| SEV2 DEGRADED | one job class unavailable, provider outage, sustained queue backlog, repeated timeouts | disable/degrade only affected class, communicate reason, monitor recovery |
| SEV3 MINOR | isolated retry, non-critical metric gap, one malformed job | record, investigate trend, no broad shutdown unless risk changes |

Correctness/security/privacy incidents are not downgraded because request volume is low.

## 9. Incident response runbooks

### IR01 — Queue backlog / global saturation
1. Freeze new optional job admission for affected classes.
2. Preserve accepted jobs and payload references.
3. Check worker freshness, queue depth, database latency and class budgets.
4. Identify hot tenant/class and apply fair-share admission.
5. Stop retry storms/circuit-open dependencies.
6. Restore capacity or reduce allowed job class.
7. Reconcile every queued/claimed/running job after recovery.

### IR02 — Worker heartbeat loss / stale lease
1. Mark worker STALE; stop new claims.
2. Determine whether the process may still be running.
3. Fence the old lease token.
4. Do not reassign non-idempotent work while side effects are ambiguous.
5. Recover idempotent work only after safe fencing.
6. Compare worker build/lock/asset digest and logs.
7. Reconcile outputs and attempts; preserve ambiguous jobs in DEAD_LETTER.

### IR03 — Provider outage / rate limit
1. Open provider circuit and stop retry amplification.
2. Preserve queued jobs within retention/capacity.
3. Apply Retry-After and bounded backoff where safe.
4. Do not silently switch provider/model if semantics or voice quality change.
5. Return typed provider-unavailable state.
6. Reopen circuit only after controlled probe and owner policy.

### IR04 — False verification / oracle conflict
1. Immediately WITHHOLD affected output and revoke display eligibility.
2. Freeze contract/oracle/fixture versions and receipts.
3. Quarantine the affected identity/version.
4. Determine shared dependency blast radius.
5. Re-run independent adjudication and issue new evidence.
6. Require owner approval before reactivation.

### IR05 — Payload/result privacy incident
1. Stop affected read/download/write path.
2. Revoke signed URLs/worker credentials where relevant.
3. Preserve access audit without copying raw content.
4. Identify affected owners/objects and scope.
5. Apply deletion/containment and required notification policy.
6. Verify cache, replica and backup implications.

### IR06 — Data loss / result persistence failure
1. Stop accepting jobs if durable payload/result storage is unavailable.
2. Identify last durable state and active leases.
3. Avoid duplicate execution of ambiguous jobs.
4. Restore only from verified backup/snapshot.
5. Reconcile job/payload/output digests and deletion tombstones.
6. Notify owners about jobs whose outputs cannot be recovered.

## 10. Post-incident review

Every SEV0/SEV1 and repeated SEV2 requires a blameless review:
- impact and affected contract/job classes;
- detection gap and time to detect;
- event timeline;
- source/runtime/registry/worker digests;
- cause and contributing conditions;
- why existing controls did not prevent or limit impact;
- data exposure/correctness/learner impact;
- rollback/recovery effectiveness;
- corrective actions with owner and evidence;
- updated threat model, SLO or resource budget if required.

Do not close an incident because service health returned to green; verify queued jobs, cached results, worker leases and learner-visible outputs are reconciled.

## 11. Current observability gap

The inspected API exposes a generic /api/health response with status=ok, GlobalCore health and library discoverability. The inspected voice job flow updates database status but no job-specific queue wait, worker heartbeat, lease, attempt, cancellation or SLO telemetry was found in that path.

This is a bounded source finding, not a claim that no external platform metrics exist. The current architecture documents do not provide an end-to-end job SLI/SLO baseline or an approved error-budget policy.

## 12. Findings

| ID | Severity | Finding |
|---|---|---|
| OBS414-01 | HIGH | HTTP 202 acceptance must not be counted as job success |
| OBS414-02 | HIGH | queue/worker lifecycle needs end-to-end state-transition metrics |
| OBS414-03 | HIGH | no measured SLO baseline exists; thresholds must not be invented |
| OBS414-04 | HIGH | low traffic requires absolute critical-event signals and careful burn-rate alerting |
| OBS414-05 | HIGH | correctness/false-verified and privacy incidents override error budget |
| OBS414-06 | MEDIUM | asynchronous trace correlation should use message/job links and low-cardinality metrics |
| OBS414-07 | MEDIUM | current generic health status does not represent job/capability readiness |

## 13. Acceptance gates

- [ ] SLIs distinguish API acceptance, queue wait, execution, verification and result delivery.
- [ ] SLOs are per job class and approved after baseline measurement.
- [ ] Error budget policy has explicit actions and cannot override safety gates.
- [ ] Low-traffic alerting avoids misleading single-event burn-rate pages.
- [ ] Trace context links API producer to worker consumer and job attempts.
- [ ] Metrics use low-cardinality labels and exclude learner content.
- [ ] Dashboards cover queue, worker, capability quality and retention.
- [ ] Incident runbooks cover queue saturation, worker loss, provider outage, false verification, privacy and data loss.
- [ ] Postmortems preserve evidence and verify downstream reconciliation.
- [ ] No monitoring, alerting, tracing or runtime implementation is created.

## 14. Status and next batch

D-01 remains PENDING. The job SLI/SLO model, error-budget principles, queue/worker dashboards, incident severities and response runbooks are specified. Numerical SLOs and alert thresholds remain unset pending baseline measurement and owner approval.

No monitoring, source, test, dependency, queue, worker, API, database, migration, PR, merge, activation or deployment changed.

**Next Batch 415 — D-01 Worker/Queue Failure-Injection and Recovery Verification Catalogue.**

- Define deterministic failure-injection scenarios for queue, worker, leases, provider and storage.
- Specify expected state transitions and evidence receipts.
- Cover duplicate execution, stale workers, cancellation races and data-loss boundaries.
- Define recovery acceptance and post-recovery reconciliation.
- Documentation-only; no fault injection or tests executed.
