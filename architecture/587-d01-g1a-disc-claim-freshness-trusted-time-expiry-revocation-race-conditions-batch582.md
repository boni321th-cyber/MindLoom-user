# D-01 G1-A DISC Claim Freshness Policy, Trusted Time, Expiry and Revocation Race Conditions — Batch 582

**Document ID:** MINDLOOM-ARCH-587  
**Research batch:** 582  
**Status:** IN_RESEARCH / DRAFT — time/freshness and race-control specification; no clock service or release implementation  
**Frozen application baseline:** main = 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Parent:** Documents 535–586  
**Current state:** D-01 NOT DESIGN-FROZEN; G1-A PENDING OWNER APPROVAL; G16/DISC-001–005 NOT APPROVED

---

## 1. Executive result

This batch defines time semantics and revocation race handling for DISC approvals, share events and withdrawal.

The core rules:
- every timestamp carries a source and meaning; issue time, provider event time, collector observation time and receipt time are distinct;
- use UTC wall-clock timestamps for cross-system evidence and monotonic clocks for local elapsed durations;
- freshness/expiry values are policy inputs, not provider guarantees; no numeric windows are invented here;
- G16 approval is rechecked immediately before share and consumed as a one-time release authorization when the channel may have accepted the request;
- an unknown share outcome is reconciled, never blindly retried;
- if revocation effective time is before or ambiguous relative to share time, treat the release as potentially unauthorized and enter incident handling;
- if revocation occurs after a valid share, revoke future access and record the historical share as immutable;
- no timestamp comparison can prove event order when clock uncertainty overlaps; status becomes EVENT_ORDER_UNKNOWN.

No clock source, release channel or implementation was configured.

## 2. Time model

### 2.1 Required time fields

| Field | Meaning | Source |
|---|---|---|
| issued_at | Artifact creation/issuance time | Trusted issuer clock |
| not_before | Earliest valid use | Issuer policy |
| expires_at | Last valid instant | Issuer policy |
| authenticated_at | Identity authentication time | Identity provider |
| auth_time | Underlying user authentication time where OIDC provides it | Identity provider |
| provider_event_at | Time provider says event occurred | Provider event source |
| observed_at | Time collector/reviewer observed provider state | Trusted local clock |
| received_at | Time evidence system received response/export | Trusted local clock |
| signed_at | Time signer created signature | Signer clock/receipt |
| effective_at | Time a revocation/role change became effective, only if provider attests | Provider |
| monotonic_sequence | Local monotonic ordering within process/session | Monotonic clock/counter |
| clock_source_id | Trusted time source reference | Local trusted time service |
| clock_uncertainty | Estimated time uncertainty | Time synchronization monitor |

Never treat received_at as provider_event_at. If the provider does not expose effective_at, record it as UNKNOWN; do not infer it from when the collector noticed the change.

### 2.2 Timestamp representation
- serialize normalized timestamps as RFC 3339 UTC with explicit Z/offset;
- preserve original provider timestamp text in sanitized provenance;
- retain precision as supplied; do not invent milliseconds if provider returns only seconds;
- reject timezone-naive timestamps for cross-system ordering unless a documented provider rule resolves them;
- distinguish absent, null and unknown timestamps;
- do not sort events solely by lexical timestamp text;
- use provider event IDs/cursors/sequence numbers when available.

### 2.3 Wall clock and monotonic clock
- wall clock is used for artifact timestamps and cross-system validity;
- monotonic clock is used for elapsed timeouts, local processing duration and freshness age measured within one process;
- monotonic values are not portable across process restarts and cannot be compared between hosts;
- if wall-clock synchronization uncertainty exceeds the approved maximum, G16 cannot issue a new release authorization;
- if the time source is unavailable, time-sensitive claims become NOT_EVALUATED.

## 3. Trusted time policy

The implementation must select:
- approved time source(s);
- synchronization protocol and source trust;
- maximum clock offset;
- maximum uncertainty;
- resynchronization interval;
- failover behavior;
- time-source monitoring and audit receipt;
- leap-second handling policy;
- time rollback detection;
- maximum accepted provider/collector clock skew.

These values are OPEN and require security/operations approval. Do not copy a generic default or silently use workstation time.

Time receipt:
- clock_source_id;
- synchronized_at;
- last_successful_sync;
- estimated_offset;
- uncertainty;
- source health;
- monotonic counter/boot identity;
- policy version;
- result ACCEPTED/DEGRADED/UNTRUSTED.

If the local clock moves backwards, jumps beyond policy, or loses synchronization:
- stop issuing approvals;
- stop time-sensitive release operations;
- mark affected observations EVENT_ORDER_UNKNOWN;
- revalidate before resuming.

## 4. Freshness policy by DISC claim

| Claim/artifact | Freshness anchor | Expiry/invalidation |
|---|---|---|
| DISC-001 privacy review | reviewed_at, expires_at, projection/policy/recipient | projection, audience, recipient, purpose, source package or material risk changes |
| DISC-002 owner release approval | issued_at, not_before, expires_at, owner identity/authority | recipient, audience, projection, channel, purpose, owner authority or policy changes |
| DISC-003 share event | provider_event_at/shared_at + received_at | Historical event immutable; current access state has separate freshness |
| DISC-004 platform revocation | provider_event_at/revoked_at + observed_at | Current access status must be rechecked; recipient copy status has separate attestation time |
| DISC-005 risk acceptance | issued_at, review_due, expires_at, finding/risk state | finding severity, recipient, projection, purpose, compensating controls or policy changes |

Freshness windows are policy-defined. This document does not assign numeric durations. A missing expiry for an approval that should be time-bounded is invalid.

## 5. Point-of-share authorization sequence

Before creating a share:
1. verify trusted clock health and uncertainty;
2. verify canonical package digest and projection digest;
3. verify DISC-001 remains approved and unexpired;
4. verify DISC-002 owner approval remains valid and unrevoked;
5. verify DISC-005 if required and not expired;
6. verify recipient identity/trust and exact audience;
7. verify channel identity, access control, expiry and withdrawal capability;
8. verify source claims have not become stale/conflicted/refuted;
9. verify no new hard-stop privacy/security finding;
10. issue a one-time release permit bound to projection/recipient/channel/expiry;
11. atomically mark permit as consumed when the share request may have reached the channel;
12. submit the share request;
13. record channel event/response and receipt;
14. if response is unknown, reconcile channel state before any retry.

The permit is not a generic bearer token. It is an internal one-time authorization record with an unpredictable nonce and exact digest bindings.

## 6. Revocation race scenarios

| Scenario | Ordering evidence | Required result |
|---|---|---|
| Revocation observed before release permit | revocation event sequence/time precedes permit | BLOCK; do not share |
| Revocation occurs after permit but before channel request | trusted event ordering proves revocation first | cancel if possible; mark permit invalid; no share |
| Revocation occurs during channel request | order uncertain | SHARE_OUTCOME_UNKNOWN; revoke access if created; incident review |
| Channel confirms share before revocation effective_at | provider sequence/time proves share first | historical release was authorized; revoke future access |
| Revocation effective_at before share but received later | provider attests earlier effective time | potential unauthorized release; INCIDENT |
| Revocation event has no effective_at and receipt arrives late | ordering cannot be proven | EVENT_ORDER_UNKNOWN; block further access and investigate |
| Share request times out | channel outcome unknown | reconcile event/list state; never blind retry |
| Duplicate share request arrives | same one-time permit/nonce | reject duplicate; inspect channel for first result |
| Clock uncertainty overlaps both events | no total order | EVENT_ORDER_UNKNOWN; fail closed |
| Owner re-approves after revocation | new approval event | applies prospectively only; no retroactive authorization |

## 7. One-time permit and replay control

Permit fields:
- release_permit_id;
- G16 decision ID;
- DISC-001/002/005 digest refs;
- package/projection digest;
- recipient-set digest;
- audience/purpose/channel;
- not_before/expires_at;
- nonce/event ID;
- trusted time receipt;
- one_time_use=true;
- consumption state;
- channel request ID/idempotency key if supported.

Rules:
- one permit authorizes one release attempt for one exact recipient/channel/projection;
- permit is consumed if the request may have reached the channel, even if the response is lost;
- channel idempotency keys are separate from approval nonce;
- no retry with the same permit after unknown outcome;
- reconciliation must determine whether share exists; if unresolved, keep state unknown and block a second release;
- a new recipient/channel/projection requires a new approval and permit.

## 8. Event ordering and delayed evidence

Preferred ordering sources:
1. provider monotonic event sequence/cursor;
2. provider-signed event ID with documented ordering;
3. trusted timestamp with bounded clock uncertainty;
4. local receipt order only for local events, not provider event order.

When only timestamps exist:
- represent each event as an interval [timestamp − uncertainty, timestamp + uncertainty];
- if intervals do not overlap, order may be established under the approved clock policy;
- if intervals overlap, event order is UNKNOWN;
- do not use "last received wins" as a substitute for event ordering.

Delayed event delivery:
- event received after share may describe a change effective before share;
- if provider supplies effective_at, use it and assess incident;
- if provider supplies only observed event time, do not backdate;
- preserve provider event time, local receipt time and limitations separately.

## 9. Expiry and revocation status projection

Approval validity requires:
- current_time within [not_before, expires_at);
- issuer identity still valid;
- owner/resource authority still valid;
- projection/package digest unchanged;
- recipient/audience/purpose/channel unchanged;
- no revocation/supersession event;
- risk acceptance still valid if required;
- trusted time health acceptable.

Status outcomes:
- ACTIVE;
- NOT_YET_VALID;
- EXPIRED;
- REVOKED;
- SUPERSEDED;
- INVALIDATED;
- EVENT_ORDER_UNKNOWN;
- NOT_EVALUATED.

If a revocation event is missing or the provider cannot reveal current status, do not assume ACTIVE.

## 10. Proposed findings

- TIME001 — trusted time source unavailable/untrusted.
- TIME002 — clock offset/uncertainty exceeds policy.
- TIME003 — timezone-naive or ambiguous timestamp accepted.
- TIME004 — provider event time confused with receipt time.
- TIME005 — revocation effective time inferred without provider evidence.
- TIME006 — clock rollback/jump not detected.
- TIME007 — expired DISC approval reused.
- TIME008 — approval not rechecked immediately before share.
- TIME009 — revocation/share race order unknown but treated as safe.
- TIME010 — unknown share outcome blindly retried.
- TIME011 — one-time permit reused.
- TIME012 — permit not bound to exact recipient/channel/projection.
- TIME013 — delayed revocation event ignored.
- TIME014 — owner reapproval treated as retroactive authorization.
- TIME015 — current access state inferred from historical share receipt.
- TIME016 — time uncertainty omitted from event ordering.

## 11. Acceptance tests

Future tests only; no clock service/tests created.

- trusted clock healthy permits time-bound validation;
- clock unhealthy blocks new G16 permit;
- wall clock rollback detected;
- monotonic timer is not compared across process restarts;
- provider event time and received_at remain distinct;
- missing expires_at rejects approval;
- expired DISC-002 blocks share;
- revocation before permit blocks;
- revocation between permit and request cancels/blocks where ordering proves it;
- revocation during request enters unknown/incident state;
- delayed revocation effective before share triggers incident;
- overlapping time uncertainty yields EVENT_ORDER_UNKNOWN;
- share timeout consumes permit and requires reconciliation;
- duplicate request does not create duplicate share;
- new approval after revocation is prospective only;
- source claim freshness change invalidates G16 permit.

## 12. Open decisions and blockers

1. Select trusted time source/protocol and monitoring.
2. Define max offset/uncertainty and clock-skew policy.
3. Define policy-controlled freshness windows for each DISC artifact.
4. Confirm whether the selected share channel supports idempotency and event sequencing.
5. Define revocation event source and effective-time semantics.
6. Define behavior when recipient/owner revocation cannot be observed in real time.
7. No clock service, release permit, channel integration or approval is authorized.

## 13. Current state and change boundary

- Documentation-only trusted time, freshness, expiry and revocation race specification.
- No clock source/service configured, no approval or release permit created.
- No report/share channel/recipient, credential, provider account, personal data, secret, environment value, database row or log accessed.
- No schema, time service, gate engine, code, dependency, test, fixture, workflow, source, branch, PR, database, merge or deployment changed.
- D-01 remains NOT DESIGN-FROZEN; G1-A PENDING OWNER APPROVAL; G16/DISC-001–005 remain proposals.

## 14. Research references

- RFC 3339 — Date and Time on the Internet: Timestamps: https://www.rfc-editor.org/rfc/rfc3339.html
- RFC 5905 — Network Time Protocol Version 4: https://www.rfc-editor.org/rfc/rfc5905.html
- RFC 8633 — Network Time Protocol Best Current Practices: https://www.rfc-editor.org/rfc/rfc8633.html
- D-01 Batch 581 DISC claim entailment/freshness: architecture/586-d01-g1a-disc-claim-entailment-freshness-contradiction-evidence-class-matrix-batch581.md

## 15. Next batch

**Batch 583 — D-01 G1-A Trusted Time Threat Model, Clock Failure Injection and Event-Ordering Conformance Matrix.**

- Threat-model clock spoofing, rollback, leap seconds, NTP compromise, delayed provider events and timestamp ambiguity.
- Define offline failure-injection cases and expected gate/release outcomes.
- Specify event ordering evidence hierarchy and reviewer acceptance.
- Define clock health receipt and time uncertainty propagation.
- Documentation-only; no clock service, provider access or implementation changes.
