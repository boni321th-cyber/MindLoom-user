# D-01 G1-A Acquisition Adapter Error Taxonomy, Retry Budget and Snapshot Completeness Proof — Batch 513

**Document ID:** MINDLOOM-ARCH-518  
**Research batch:** 513  
**Status:** IN_RESEARCH / DRAFT — provider error/retry contract; no adapter or requests executed  
**Frozen main baseline:** 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Parent:** Documents 486, 496–517  
**Current state:** G1-A PENDING OWNER APPROVAL

---

## 1. Executive result

The acquisition adapter must distinguish absence, permission denial, rate limiting, transient provider failure, malformed response and snapshot inconsistency. Treating every error as retryable can trigger rate-limit bans; treating every 404 as absence can create false evidence; treating a partial page/tree as complete can produce a false PASS.

This batch defines a typed error taxonomy, bounded retry policy and explicit completeness proofs for repository and CI evidence. Retry decisions are based on endpoint semantics and provider response metadata, not on a generic "retry on error" rule.

## 2. Error taxonomy

| Class | Typical signal | Retryable? | Required handling |
|---|---|---:|---|
| SUCCESS | 2xx with valid schema | no | verify body and identity |
| NOT_MODIFIED | 304 with verified cached body | no fetch | reuse cached bytes only after digest check |
| REDIRECT | 301/302/307/308 | conditional | follow only validated same-origin/allowlisted destination |
| AUTHENTICATION | 401 | no | stop; credential invalid/expired |
| PERMISSION | 403 or private-resource 404 | no automatic retry | verify permission evidence; do not infer absence |
| NOT_FOUND | 404 after permission confirmed | no | record absence for exact resource |
| RATE_LIMIT_PRIMARY | 403/429 and remaining=0 or reset metadata | yes, after provider reset | wait until reset; preserve request/session |
| RATE_LIMIT_SECONDARY | 403/429 with secondary-limit signal or Retry-After | yes, delayed | wait per Retry-After; exponential backoff with cap |
| VALIDATION | 400/422 | no | reject request/endpoint schema |
| CONFLICT | 409 | context-specific | inspect exact resource; never blindly repeat |
| TRANSIENT_SERVER | 500/502/503/504 | bounded | retry read-only request with backoff |
| NETWORK_TRANSIENT | connection reset/DNS timeout/TLS transient | bounded | retry same immutable request |
| RESPONSE_CORRUPT | truncated JSON/body/hash mismatch | bounded once only if transport truncation proven | reacquire same immutable object; retain failure evidence |
| RESPONSE_SCHEMA | valid transport but wrong response schema | no blind retry | fail/incomplete and update endpoint contract |
| SNAPSHOT_DRIFT | branch/tree/workflow identity changed | no within-session retry | invalidate session and start new snapshot |
| UNKNOWN | unclassified status/transport failure | no automatic retry | stop and escalate |

A 403 can mean permission denial or rate limiting; inspect provider headers and error body. A 404 for a private resource may hide lack of permission. Only after permission is independently established can 404 be classified as exact-resource absence.

## 3. Retry budget

### 3.1 General rules

- Every retry is a new recorded attempt within the same immutable request/session only if request identity and snapshot identity remain unchanged.
- GET retries may be safe at the HTTP operation level, but they do not guarantee that a mutable branch ref still represents the same snapshot.
- Do not retry after request expiry.
- Do not retry unknown error classes automatically.
- Every endpoint/resource class has a finite retry budget.
- The retry cap is configured after measurement and provider-policy review; it is not an arbitrary hardcoded value in this document.

### 3.2 Backoff

- If Retry-After exists, do not retry before it expires.
- If primary rate remaining is zero, wait until the provider reset timestamp.
- Otherwise use exponential backoff with bounded jitter and a maximum delay.
- Secondary rate-limit failures increase the delay; repeated failure opens a circuit breaker.
- A retry budget is exhausted when attempt count, elapsed time or request expiry is reached.
- Record all retry delays and reasons.

### 3.3 Circuit breaker

States:
- CLOSED: normal read acquisition;
- OPEN: requests temporarily blocked after repeated provider failures/rate limits;
- HALF_OPEN: one controlled probe after the cooldown.

Rules:
- breaker key includes provider, credential class and endpoint family;
- one endpoint family failure should not unnecessarily block unrelated provider metadata reads;
- auth/permission failures do not transition to HALF_OPEN retry;
- half-open probe is GET-only and scoped to an immutable resource;
- if the probe fails, return to OPEN;
- if it succeeds, close breaker and continue within remaining request budget.

## 4. Snapshot-session retry semantics

- The request_id and session_id bind repository, commit/tree, endpoint parameters, page filters and expected scope.
- A retry may repeat the same GET for the same immutable object.
- A retry must not change branch, commit, tree, workflow, run attempt, page size, filters or sort order.
- If the branch ref moves, the current session is invalidated; do not fetch remaining blobs from the new SHA.
- If a pagination query changes, start a new session.
- If an ETag returns 304 but the cached body is missing or digest-invalid, treat the resource as unavailable; do not synthesize content.
- If a 404/403 permission ambiguity is unresolved, snapshot completeness is NOT_EVALUATED.
- If a required resource remains unavailable after retry budget, package status is INCOMPLETE.

## 5. Completeness proofs by resource class

### 5.1 Repository/ref
Required evidence:
- exact repository ID/name;
- exact full ref name;
- target commit SHA;
- initial and final ref observations for stable-window claim;
- provider response status and request metadata.

Complete only when the exact ref is resolved and no contradictory observation exists. A stable-window claim requires equal initial/final SHA.

### 5.2 Commit/tree
Required:
- commit object retrieved by immutable SHA;
- commit tree SHA;
- parent commit identities;
- tree listing completeness flag;
- every required path resolved to one tree entry.

If recursive tree response is marked truncated, it is not complete. Use bounded non-recursive subtree traversal or an alternative provider-supported route, preserving the same root tree SHA. If all required paths cannot be enumerated, mark INCOMPLETE.

### 5.3 Blob/file
Required:
- path and mode from the pinned tree;
- blob SHA;
- complete raw bytes;
- byte length;
- Git object identity verification;
- evidence digest.

A file name/path match alone is insufficient. Symlink/submodule entries need explicit handling and must not be followed implicitly.

### 5.4 Workflow definition
Required:
- workflow ID and path;
- repository identity;
- workflow definition version/content identity at the relevant commit;
- provider response status and capture metadata.

A workflow name alone is not a unique identity.

### 5.5 Workflow run/attempt
Required:
- run ID and attempt;
- repository identity;
- workflow ID/path;
- head SHA/ref;
- status/conclusion;
- started/completed timestamps where available;
- job/check IDs and complete pagination.

A run summary without attempt identity or head SHA is incomplete for exact-baseline proof.

### 5.6 Pagination
Required:
- exact original query parameters;
- all response-provided next links followed;
- no repeated link/cursor;
- terminal page observed;
- all pages share repository/resource/filter/sort context;
- deduplication by immutable ID;
- count/page summary and all response digests.

If the result set can mutate during pagination, the adapter must use a stable query/snapshot facility where available or mark the result set as a best-effort observation rather than a consistent snapshot.

## 6. Completeness states

| State | Meaning |
|---|---|
| COMPLETE | all required resources acquired and identity-verified |
| COMPLETE_WITH_OPTIONAL_ABSENCE | all required resources complete; optional resource confirmed absent |
| INCOMPLETE | required page/blob/metadata missing or inaccessible |
| STALE | mutable ref/workflow baseline changed |
| CONFLICT | same identity returned contradictory data |
| NOT_EVALUATED | request never reached or check not performed |
| FAILED | integrity/schema/security violation |

Only COMPLETE or COMPLETE_WITH_OPTIONAL_ABSENCE can support downstream verification, and only when all cross-source invariants pass.

## 7. Error findings

- RET001 — retry budget exhausted.
- RET002 — Retry-After/reset policy violated.
- RET003 — unbounded retry or retry storm.
- RET004 — permission error misclassified as absence.
- RET005 — 404 misclassified without permission proof.
- RET006 — mutable ref changed during retry.
- RET007 — retry changed immutable request parameters.
- RET008 — 304 cache body missing or unverified.
- RET009 — recursive tree marked complete despite truncation.
- RET010 — required blob/path missing.
- RET011 — workflow run attempt identity missing.
- RET012 — pagination terminal page not reached.
- RET013 — duplicate page/cursor loop.
- RET014 — provider response schema mismatch.
- RET015 — circuit breaker bypassed.
- RET016 — session marked COMPLETE despite required NOT_EVALUATED resource.
- RET017 — provider conflict blindly retried.
- RET018 — request expired but retry continued.

## 8. Future adapter tests

- [ ] Each HTTP/status class maps to one typed outcome.
- [ ] 403 rate limit and 403 permission denial are distinguished.
- [ ] 404 private-resource ambiguity does not become absence.
- [ ] Retry-After and reset headers are respected.
- [ ] Backoff is bounded and finite.
- [ ] Circuit breaker blocks repeated failed calls.
- [ ] Retry never changes immutable request/session identity.
- [ ] Ref movement invalidates the session.
- [ ] Truncated tree cannot be COMPLETE.
- [ ] Pagination loop/partial page cannot be COMPLETE.
- [ ] ETag 304 without verified cached bytes is INCOMPLETE.
- [ ] Every required blob is verified by Git object identity and evidence digest.
- [ ] Workflow evidence includes run attempt and head SHA.
- [ ] Retry exhaustion produces INCOMPLETE, never PASS.

## 9. References

- GitHub REST API best practices: https://docs.github.com/en/rest/using-the-rest-api/best-practices-for-using-the-rest-api
- GitHub REST API pagination: https://docs.github.com/en/rest/using-the-rest-api/using-pagination-in-the-rest-api
- GitHub REST API rate limits: https://docs.github.com/en/rest/using-the-rest-api/rate-limits-for-the-rest-api
- GitHub Git trees and refs API: https://docs.github.com/en/rest/git/trees
- GitHub workflow runs API: https://docs.github.com/en/rest/actions/workflow-runs

## 10. Current state

- Documentation-only retry and completeness specification.
- No adapter, retry, circuit breaker, provider request, fixture or test was created/executed.
- No approval event exists.
- G1-A remains PENDING OWNER APPROVAL.
- No branch, source edit, PR, merge or deployment is authorized.

## 11. Next batch

**Batch 514 — D-01 G1-A Acquisition Snapshot Reproducibility, Cache Integrity and Revalidation Protocol.**

- Define content-addressed acquisition cache keys and invalidation.
- Specify ETag/body-cache trust and immutable object reuse.
- Define clean reacquisition comparison and snapshot reproducibility receipts.
- Prevent stale or cross-credential cache reuse.
- Documentation-only; no cache or adapter is implemented.
