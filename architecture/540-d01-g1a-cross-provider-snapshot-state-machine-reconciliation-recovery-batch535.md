# D-01 G1-A Cross-Provider Snapshot State Machine, Reconciliation and Recovery Matrix — Batch 535

**Document ID:** MINDLOOM-ARCH-540  
**Research batch:** 535  
**Status:** IN_RESEARCH / DRAFT — acquisition state machine and recovery protocol; no implementation or provider request  
**Frozen application baseline:** `main` = `9fc8cbb210a758fcd88481487e007f64ad81f6ac`  
**Parent:** Documents 530–539  
**Current state:** G1-A PENDING OWNER APPROVAL; NOT READY FOR IMPLEMENTATION

---

## 1. Executive result

The inventory protocol now has evidence schemas, claim semantics and temporal-coherence rules. The next risk is operational: a multi-provider scan can partially fail, drift midway, hit rate limits or receive an ambiguous network outcome. Without a state machine, an operator may mix old and new snapshots, retry an unsafe action or mark a partial package complete.

This batch defines a fail-closed read-only acquisition state machine.

Core rules:
- only explicitly classified safe/idempotent read operations may be retried automatically;
- retry decisions are based on method semantics, status, provider headers and remaining deadline;
- 401/403 permission failures are not retried as transient errors;
- 429 and rate-limit responses honor provider retry instructions;
- baseline drift invalidates dependent evidence rather than being patched into the same package;
- partial packages are diagnostic artifacts and never inherit COMPLETE;
- unknown action outcomes are never guessed as success;
- provider action execution remains outside this state machine.

HTTP defines safe methods as essentially read-only and idempotent methods as having the same intended server effect when repeated; clients should not automatically retry non-idempotent requests without proof the original operation was not applied. Google SRE recommends exponential backoff with jitter to avoid retry amplification. [RFC 9110](https://www.rfc-editor.org/rfc/rfc9110.html) [Google SRE — Addressing Cascading Failures](https://sre.google/sre-book/addressing-cascading-failures/).

## 2. Acquisition state machine

### 2.1 States

| State | Meaning | Permitted operation |
|---|---|---|
| A0 INIT | No package scope frozen | local planning only |
| A1 SCOPE_LOCKED | Target repo/providers/resources and prohibited actions frozen | validate scope |
| A2 BASELINE_CAPTURED | GitHub and owner-confirmed provider anchors captured | read-only GET |
| A3 PROVIDER_SCAN | One provider's allowlisted records are being collected | bounded read-only GET |
| A4 ANCHOR_RECHECK | Provider start/end anchors are compared | read-only GET |
| A5 RECONCILE | Compare claims, revisions, timestamps and cross-provider edges | offline computation |
| A6 EVIDENCE_VALIDATE | Validate schemas, hashes, redaction, completeness and claims | offline computation |
| A7 PACKAGE_SEALED | Canonical package and manifest digest produced | local immutable write |
| A8 REVIEW_PENDING | Await independent review | no provider action |
| A9 REVIEWED | Reviewer accepts/rejects exact digest | record review result |
| AP PARTIAL | Some evidence unavailable/incomplete | retain diagnostic package only |
| AD DRIFTED | A required anchor changed during collection | invalidate dependent evidence |
| AC CONFLICT | Same scoped claim has incompatible evidence | hold for adjudication |
| AR RETRY_WAIT | Safe read failed transiently; bounded retry scheduled | wait, then eligible GET |
| AU UNKNOWN | Outcome cannot be established | reconcile; no success assumption |
| AX ABORTED | Safety/scope/integrity gate failed | stop |
| ACLOSED CLOSED | Acquisition run ended without action authority | read-only terminal state |

### 2.2 Normal transitions

`A0 → A1 → A2 → A3 → A4 → A3(next provider) → A5 → A6 → A7 → A8 → A9 → ACLOSED`

The package may transition to A7 only when all required provider anchors are coherent and every required claim is supported or explicitly left unresolved with a PARTIAL status. A PARTIAL package can be sealed for diagnostics, but it cannot be marked COMPLETE or passed to G12.

### 2.3 Failure transitions

- transient eligible GET failure: `A3 → AR → A3`;
- permission failure: `A3 → AP` or `AX`, never automatic retry;
- baseline change: `A4 → AD`;
- comparable contradictory records: `A5 → AC`;
- unclassifiable response or lost outcome: `A3 → AU`;
- secret/student data leakage or unexpected write: any state → `AX`;
- evidence digest/signature/schema failure: `A6 → AX`;
- owner/resource identity mismatch: `A1/A2 → AX`.

No transition may convert AP, AD, AC or AU directly to A9. Reacquisition and validation are required.

## 3. Acquisition run identity and idempotency

Every acquisition run has:
- immutable `run_id`;
- package_id;
- scope_digest;
- baseline commit/tree;
- provider resource allowlist;
- state and transition sequence;
- per-provider sub-run IDs;
- retry counters and deadline;
- before/after anchor digests;
- evidence record IDs;
- failure/reconciliation references.

Read operation identity:
`read_id = H(provider, resource_id, method, canonical_request_path, query_digest, API_version, expected_anchor)`.

The read ID identifies the request intent for deduplication; it does not prove the provider returned the same snapshot.

Rules:
- do not repeat a completed read merely because downstream packaging failed; reuse only the exact response artifact whose digest and provenance are verified;
- do not reuse a response when its expected anchor changed;
- do not merge two different provider revisions into one record;
- do not persist authorization headers, cookies, tokens or secret-bearing request fields in request digests;
- GET/HEAD can be retried only after checking that the endpoint has safe semantics and no action-like query parameters.

## 4. Retry decision matrix

| Condition | Default action | Retry? | Reason |
|---|---|---:|---|
| HTTP 200 complete | accept response | no | validate schema and anchor |
| HTTP 200 truncated/partial | PARTIAL; continue only if provider pagination contract supplies cursor | conditional | do not silently accept truncation |
| HTTP 304 | accept only with verified cache validator and matching resource/anchor | no | conditional response |
| HTTP 400 | fail request/schema | no | invalid request |
| HTTP 401 | stop credential path | no | authentication failure |
| HTTP 403 permission denied | NOT_EVALUATED/stop | no | do not retry a permission boundary |
| HTTP 403 rate-limited with explicit rate-limit headers | honor provider reset/retry instructions | conditional | distinguish rate limit from authorization |
| HTTP 404 | identity/scope reconciliation | no blind retry | resource absent, masked or wrong target |
| HTTP 408 | bounded retry for safe GET | yes | request timeout |
| HTTP 409 | re-read anchor and reconcile | no blind retry | state conflict |
| HTTP 412 | mark baseline/precondition drift | no | precondition no longer holds |
| HTTP 429 | honor Retry-After/reset; bounded wait | yes, if deadline permits | provider rate limit |
| HTTP 500/502/503/504 | bounded retry for safe GET | yes | transient provider/gateway failure |
| connection reset/timeout | classify outcome UNKNOWN; retry only if safe/idempotent | conditional | request may have reached provider |
| invalid JSON/schema | quarantine response, no automatic retry | no | likely persistent contract issue |
| signature/digest mismatch | reject package | no | integrity failure |
| secret/data leak | abort and quarantine | no | security incident |

HTTP 503 may carry `Retry-After`; the header can be a delay in seconds or an HTTP date. Honor the provider's instruction rather than retrying earlier. [RFC 9110 Retry-After](https://www.rfc-editor.org/rfc/rfc9110.html).

## 5. Bounded backoff and retry budget

Candidate policy for future implementation:
- maximum attempts per read: 4 total (initial + up to 3 retries);
- base delay: 1 second;
- exponential factor: 2;
- cap: 30 seconds;
- full jitter for client-generated backoff;
- when Retry-After is present, do not retry before that minimum delay; add only bounded positive jitter;
- per-provider concurrency: 1 by default for evidence inventory;
- global retry budget: 10% of all requests in one acquisition run;
- absolute run deadline: 15 minutes, configurable after provider latency measurement.

These are conservative initial design values, not measured provider quotas. The actual implementation must reconcile provider-specific rate-limit headers and plan limits.

Formula for client backoff:
[
d_n = U(0,min(d_{max}, d_{base}cdot 2^n))
]

Where (U) is a uniform random delay. If Retry-After exists:
[
d = max(d_n, d_{retry-after}) + U(0,j_{max})
]

Never retry earlier than Retry-After. If the requested delay exceeds the remaining run deadline, suspend the run as PARTIAL; do not ignore the header.

### 5.1 Retry budget exhaustion
When exhausted:
- stop issuing provider requests;
- record provider, status, attempt count, headers allowed for retention and remaining deadline;
- mark affected records PARTIAL or NOT_EVALUATED;
- preserve verified immutable artifacts already collected;
- do not label the package COMPLETE.

### 5.2 Circuit breaker
A provider sub-run enters OPEN after:
- repeated 5xx/timeouts above the configured threshold;
- persistent 429 beyond the acquisition deadline;
- provider authentication/permission failures;
- repeated schema corruption.

OPEN blocks new calls to that provider in the current run. A later run may perform one half-open probe only after the cooldown and scope/credential revalidation. No cross-provider retry storm.

## 6. Unknown outcomes and safe reconciliation

An unknown outcome is a missing response where the collector cannot prove whether the provider completed the request or whether the returned payload corresponds to the expected anchor.

For read-only GET:
- retry may be allowed if the endpoint is documented safe and idempotent;
- compare returned resource ID/revision/ETag with the expected anchor;
- if results differ, treat as drift rather than choosing the newest silently.

For unsafe/action methods:
- no automatic retry;
- query the provider's operation/deployment/branch state using an independently authorized read path;
- match an operation ID/idempotency key and exact target resource;
- if outcome remains unknown, stop and require owner/reviewer adjudication.

This acquisition state machine does not execute unsafe methods at all. Future action execution requires its own state machine and approval gate.

## 7. Cross-provider reconciliation matrix

| GitHub | Render | Supabase | Interpretation | Required response |
|---|---|---|---|---|
| main SHA stable | deploy commit equals expected SHA | migration head stable | potentially coherent | verify all before/after anchors |
| main advances | deployment still old SHA | DB unchanged | normal deployment lag possible | mark deployment relation stale for "latest main" claim |
| main stable | Render deploy changes during scan | DB stable | Render drift | invalidate Render-dependent claims and reacquire |
| main stable | Render deploy stable | migration head advances | DB drift | invalidate DB-dependent claims and reacquire |
| main advances | Render deploy points to older commit | migration head newer | multi-stage rollout possible | construct timeline; do not call inconsistent without compatibility review |
| main stable | Render deploy references unknown commit | any | source/deployment linkage conflict | stop cross-provider closure |
| any | service points to unexpected Supabase project | project identity mismatch | target mismatch | abort |
| any | migration history missing source migration | migration drift | conflict | stop DB gate |
| any | provider returns 403/unsupported | unknown | access limitation | PARTIAL, no absence inference |
| any | provider anchors differ before/after | any | incoherent snapshot | AD state |

## 8. Package recovery and supersession

### 8.1 Recovery boundaries
- A provider sub-run may resume only from verified immutable response artifacts with the same run_id, scope_digest, expected anchor and schema version.
- If any provider anchor changes, start a new package_id for the new snapshot.
- Do not combine evidence from separate runs unless a specific claim permits historical comparison and both snapshots remain separately identified.
- Do not copy COMPLETE status from an earlier package to a new partial package.
- A sealed package is immutable; corrections create a new package and an explicit supersedes relationship.

### 8.2 Supersession record
Fields:
- old_package_id/digest;
- new_package_id/digest;
- supersession_reason;
- changed provider anchors;
- invalidated evidence IDs;
- retained immutable evidence IDs;
- reviewer;
- timestamp.

The old package remains verifiable and auditable. It is marked SUPERSEDED, not deleted.

### 8.3 Partial package
A PARTIAL package:
- lists missing evidence IDs;
- lists blocked providers and response status;
- records retry budget exhaustion or permission boundaries;
- includes only verified artifacts;
- cannot satisfy G9/G11/G12;
- may be used to plan the next read-only acquisition run.

## 9. No automatic mutation or action recovery

This protocol forbids:
- branch creation/update/delete;
- contents writes;
- pull request create/update/merge;
- workflow dispatch/rerun/cancel/approve;
- Render deploy/rollback/service update/environment update;
- Supabase migration/DDL/DML/function invocation;
- credential scope changes or rotation.

If a tool response unexpectedly indicates a mutation occurred:
1. stop immediately;
2. mark AX ABORTED;
3. preserve exact action receipt/response metadata without secret values;
4. do not issue a compensating mutation;
5. notify the owner and require separate recovery approval.

## 10. Failure codes

- ACQ001 — retry attempted on a non-idempotent/unsafe method.
- ACQ002 — retry attempted after 401/403 permission denial.
- ACQ003 — Retry-After not honored.
- ACQ004 — retry budget exhausted.
- ACQ005 — provider circuit breaker open.
- ACQ006 — request outcome unknown.
- ACQ007 — retry response returned a different resource anchor.
- ACQ008 — provider anchor drifted during pagination.
- ACQ009 — stale response reused after dependency change.
- ACQ010 — evidence from separate package snapshots mixed.
- ACQ011 — partial package marked COMPLETE.
- ACQ012 — prior COMPLETE status inherited by partial refresh.
- ACQ013 — provider identity mismatch.
- ACQ014 — unsafe action attempted during acquisition.
- ACQ015 — unapproved compensating action attempted.
- ACQ016 — retry/backoff exceeded absolute run deadline.
- ACQ017 — duplicate request storm exceeded concurrency/retry budget.
- ACQ018 — package supersession history missing or inconsistent.

## 11. Acceptance criteria

- [ ] All A0–A9 and AP/AD/AC/AR/AU/AX states are defined.
- [ ] Every transition has preconditions and allowed operations.
- [ ] Retry eligibility is method- and endpoint-specific.
- [ ] 401/403 permission failures are not retried.
- [ ] 429/503 Retry-After is honored.
- [ ] Backoff includes jitter and bounded retry budget.
- [ ] GET/HEAD retry does not bypass anchor verification.
- [ ] Unknown outcomes are reconciled, never guessed as success.
- [ ] Drift invalidates all dependent claims.
- [ ] Partial package cannot close G9/G11/G12.
- [ ] New package ID is created after anchor drift.
- [ ] Superseded packages remain immutable and verifiable.
- [ ] No provider mutation or action execution occurs.

## 12. Current state

- Documentation-only acquisition state machine, retry and recovery matrix.
- No provider requests, retries, workspace selection or credential inspection.
- No workflow dispatch, branch operation, source write, database query or deployment.
- No state-machine or retry implementation created.
- G1-A remains PENDING OWNER APPROVAL and NOT READY FOR IMPLEMENTATION.

## 13. Next batch

**Batch 536 — D-01 G1-A Acquisition Resource Budget, Provider Rate-Limit Envelope and Safe Concurrency Plan.**

- Define measured request, response-size, pagination, time and memory budgets per provider.
- Specify concurrency ceilings and backpressure across GitHub, Render and Supabase.
- Define bounded package size and artifact retention.
- Map provider quota/rate-limit headers into the retry state machine.
- Documentation-only; no provider requests or benchmarks.
