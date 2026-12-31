# D-01 G1-A Trusted Time Threat Model, Clock Failure Injection and Event-Ordering Conformance Matrix — Batch 583

**Document ID:** MINDLOOM-ARCH-588  
**Research batch:** 583  
**Status:** IN_RESEARCH / DRAFT — clock trust and event-ordering test specification; no time service or tests created  
**Frozen application baseline:** main = 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Parent:** Documents 535–587  
**Current state:** D-01 NOT DESIGN-FROZEN; G1-A PENDING OWNER APPROVAL; G16/DISC-001–005 NOT APPROVED

---

## 1. Executive result

This batch threat-models time sources, clock failure and cross-provider event ordering for G16 approvals and release/withdrawal events.

The most important conclusions:
- a trusted wall clock is a security dependency for approval expiry and event ordering;
- NTP synchronization alone is not proof of trustworthy time; source authentication, monitoring, uncertainty and rollback detection matter;
- provider event timestamps may be delayed, rounded or absent; receipt time cannot replace event time;
- monotonic clocks are useful only within a boot/process domain and must not be compared across restarts/hosts;
- timestamp overlap under uncertainty means EVENT_ORDER_UNKNOWN, not a guessed ordering;
- a clock failure blocks new approvals/releases and may invalidate freshness checks;
- a delayed revocation event whose provider-attested effective time precedes share time triggers incident review.

All failure tests must use a fake clock/time provider. No host clock, production time source or provider event stream was manipulated.

## 2. Threat model

| Threat ID | Threat | Attack/failure | Impact | Required control |
|---|---|---|---|---|
| CLK01 | NTP source spoofing | Attacker or misconfigured source supplies false time | Expired approval appears active | Authenticated/trusted time source, source diversity and health monitoring |
| CLK02 | NTP path manipulation | Delay/replay/modify time packets | Clock offset and ordering uncertainty | NTS where supported, trusted network and offset bounds |
| CLK03 | Host clock rollback | Wall clock moves backwards | Replay/expiry bypass | Monotonic sequence, rollback detection, block approvals |
| CLK04 | Host clock jump forward | Clock jumps beyond expiry | Premature expiry/incorrect event order | Offset monitor and trusted resynchronization |
| CLK05 | Time-source outage | No trusted time available | Freshness cannot be proven | Fail closed for time-sensitive actions |
| CLK06 | Provider clock skew | Provider timestamp differs from trusted local time | False event order | Preserve provider time and local receipt separately; uncertainty intervals |
| CLK07 | Delayed revocation delivery | Revocation event arrives after share | Potentially unauthorized share | Effective_at vs observed_at; incident on pre-share effective time |
| CLK08 | Timestamp truncation | Provider rounds to seconds/minutes | Distinct events appear simultaneous | Precision metadata and EVENT_ORDER_UNKNOWN |
| CLK09 | Timezone ambiguity | Naive timestamp or DST conversion | Wrong expiry/order | RFC3339 offset and explicit UTC normalization |
| CLK10 | Leap-second handling mismatch | Parser/source handles leap second differently | Invalid or shifted time | Versioned leap-second policy and test vectors |
| CLK11 | Monotonic clock reset | Reboot/container migration resets counter | Invalid elapsed-time comparison | Boot/process identity and no cross-boot comparison |
| CLK12 | VM suspend/resume | Monotonic/wall time behavior changes | Freshness timer inaccurate | Resume detection and full revalidation |
| CLK13 | Split-brain time sources | Multiple nodes disagree | Different G16 decisions | Consensus/health policy and shared trusted time receipt |
| CLK14 | Replay of signed time event | Old event replayed with valid signature | Revocation/approval state confusion | Event ID, nonce, sequence/cursor and dedupe |
| CLK15 | Duplicate event delivery | Same provider event received twice | Double release/withdrawal processing | Idempotent event ingestion |
| CLK16 | Event reordering | Webhook arrives out of order | Incorrect lifecycle state | Provider sequence/cursor and state-machine guards |
| CLK17 | Forged effective_at | Event claims earlier/later effective time without provider proof | False authorization conclusion | Accept effective_at only from authenticated provider source |
| CLK18 | Stale clock health receipt | Old time status reused after outage | Invalid expiry check | Short-lived clock health receipt and point-of-use validation |
| CLK19 | Clock uncertainty omitted | Timestamp used as exact instant | Race falsely resolved | Interval arithmetic and explicit uncertainty |
| CLK20 | Event time confused with receipt time | Collector receive time used as provider event time | Wrong ordering | Distinct typed fields and validator rules |

## 3. Time source trust requirements

The time-source design must document:
- source identity and trust root;
- authentication/integrity protection;
- number/diversity of time sources;
- synchronization protocol/version;
- monitoring interval;
- offset/uncertainty calculation;
- holdover behavior during source outage;
- rollback/jump detection;
- leap-second policy;
- failover behavior;
- receipt signature and retention.

NTP stratum alone does not establish source trust. Where NTP is used, evaluate Network Time Security (NTS) support and the network path. If authenticated time is unavailable, document the residual risk and do not issue G16 permits during untrusted time state.

## 4. Event ordering evidence hierarchy

Use the strongest available source:

1. **Provider monotonic sequence/cursor:** strongest ordering when provider documents ordering scope and reset behavior.
2. **Provider-signed event with sequence/event ID:** reliable only within documented provider event domain.
3. **Provider timestamp plus bounded provider clock uncertainty:** usable if precision and clock source are known.
4. **Trusted local observation timestamp:** proves when the collector observed the state, not when provider event occurred.
5. **Local receipt order:** proves only local receipt order; not provider event order.
6. **Human recollection/manual time entry:** supporting context only; cannot resolve a race alone.

Never compare sequence numbers from different providers or unrelated resource domains.

## 5. Interval-based event ordering

For event E with timestamp t and uncertainty u, represent the possible event interval as:

`I(E) = [t-u, t+u]`

Ordering is proven only if intervals do not overlap and the source policy accepts both clocks:
- E1 before E2 if upper(I(E1)) is earlier than lower(I(E2));
- E2 before E1 if upper(I(E2)) is earlier than lower(I(E1));
- otherwise EVENT_ORDER_UNKNOWN.

If provider timestamp precision is only one second, uncertainty must include at least the documented precision granularity plus clock uncertainty. Do not assume the timestamp marks the exact nanosecond of event execution.

This interval model is a conservative comparison aid, not a substitute for provider event sequence semantics.

## 6. Clock health receipt

Required fields:
- clock_health_receipt_id;
- clock_source_id;
- source protocol/version;
- source authentication result;
- synchronized_at;
- last_successful_sync;
- measured_offset;
- uncertainty_bound;
- stratum/quality metadata where relevant;
- holdover state;
- wall_clock_health;
- monotonic_clock_id/boot_id;
- rollback/jump detection result;
- leap_second_policy_id/version;
- policy max offset/uncertainty;
- status: TRUSTED, DEGRADED, UNTRUSTED, NOT_EVALUATED;
- signature and observation time.

No exact max offset or uncertainty value is selected in this batch. Those require owner/security/operations approval.

## 7. Clock failure injection matrix

All cases use a fake time source and deterministic clock control.

| Fixture ID | Injected failure | Expected result |
|---|---|---|
| CLK-FI-001 | Trusted time source healthy | G16 time checks may proceed |
| CLK-FI-002 | NTP source unauthenticated | UNTRUSTED; block new permit |
| CLK-FI-003 | Two trusted sources exceed approved disagreement | DEGRADED/UNTRUSTED; block |
| CLK-FI-004 | Wall clock rollback | detect; invalidate current permit |
| CLK-FI-005 | Wall clock jump forward beyond policy | detect; expire/revalidate approvals |
| CLK-FI-006 | Time source outage exceeds holdover policy | UNTRUSTED; block |
| CLK-FI-007 | Clock health receipt stale | recheck; no release |
| CLK-FI-008 | Monotonic clock ID changes | discard elapsed-time comparison; revalidate |
| CLK-FI-009 | VM suspend/resume | clock health recheck and approval revalidation |
| CLK-FI-010 | Provider timestamp has no timezone | reject or NOT_EVALUATED |
| CLK-FI-011 | Provider timestamp precision truncated | widen uncertainty interval |
| CLK-FI-012 | Leap-second input | follow versioned parser policy; no silent shift |
| CLK-FI-013 | Provider event arrives out of order | state machine reconciles by sequence/cursor |
| CLK-FI-014 | Duplicate signed revocation event | idempotent dedupe; no double transition |
| CLK-FI-015 | Old signed event replayed | reject by event ID/nonce/sequence |
| CLK-FI-016 | effective_at is supplied by untrusted actor | ignore as authority; mark unknown |
| CLK-FI-017 | Event time and receipt time swapped | schema/semantic validator rejects |
| CLK-FI-018 | Event intervals overlap | EVENT_ORDER_UNKNOWN |
| CLK-FI-019 | Revocation effective before share but received after | INCIDENT; revoke access |
| CLK-FI-020 | Revocation occurs after share | preserve share event; revoke future access |
| CLK-FI-021 | Approval expires during pre-share processing | block before channel call |
| CLK-FI-022 | Revocation occurs after final check but before channel acceptance | unknown/race incident; reconcile and revoke |
| CLK-FI-023 | Share call times out and channel event is delayed | consume permit; no blind retry |
| CLK-FI-024 | Clock receipt signature invalid | reject clock health receipt |

## 8. State-machine conformance

- A clock failure cannot create a new APPROVED G16 decision.
- A previously approved but unshared release becomes NOT_EVALUATED/BLOCKED if its time validity cannot be checked.
- A release request with unknown channel outcome remains SHARE_OUTCOME_UNKNOWN.
- A revocation event cannot be ignored because it arrived after a share receipt.
- If event order is unknown, preserve both events and enter incident/reconciliation state.
- Duplicate/replayed events are idempotently rejected or deduplicated.
- No event can move the release lifecycle backwards to a state that erases a prior share/revocation.
- Time-source recovery requires fresh health receipt and revalidation; it does not retroactively make prior ordering certain.

## 9. Proposed findings

- CLKF001 — time source trust/authentication not established.
- CLKF002 — source disagreement beyond policy.
- CLKF003 — clock rollback/jump undetected.
- CLKF004 — stale clock receipt used.
- CLKF005 — monotonic clock compared across boot/process domains.
- CLKF006 — timezone/precision/leap-second ambiguity ignored.
- CLKF007 — provider event time replaced by receipt time.
- CLKF008 — event sequence/cursor ignored.
- CLKF009 — duplicate/replayed event accepted.
- CLKF010 — delayed revocation not reconciled.
- CLKF011 — event ordering claimed despite overlapping uncertainty intervals.
- CLKF012 — effective_at accepted without trusted provider provenance.
- CLKF013 — clock outage treated as valid time.
- CLKF014 — G16 permit issued under untrusted clock.
- CLKF015 — unknown share/revocation outcome blindly retried.
- CLKF016 — event lifecycle state overwritten or rolled back.

## 10. Acceptance criteria

- [ ] All time fields have explicit semantics and source.
- [ ] Trusted time health is checked before time-sensitive G16 actions.
- [ ] Max offset/uncertainty are owner-approved policy values.
- [ ] Wall and monotonic clock domains are not mixed.
- [ ] Provider event time and local receipt time remain distinct.
- [ ] Event ordering uses sequence/cursor where available.
- [ ] Overlapping uncertainty intervals produce EVENT_ORDER_UNKNOWN.
- [ ] Delayed revocation with earlier effective time triggers incident.
- [ ] Duplicate/replayed events are idempotently handled.
- [ ] No real clock or provider event is manipulated in tests.
- [ ] G16 cannot approve or share while time state is UNTRUSTED.

## 11. Open decisions and blockers

1. Trusted time source/protocol and NTS availability.
2. Max clock offset/uncertainty and holdover policy.
3. Provider timestamp precision/ordering guarantees for selected channels.
4. Leap-second parsing policy.
5. Time receipt signature/trust policy.
6. Clock health check interval and pre-share freshness.
7. Event sequence/cursor semantics for the selected share platform.
8. No clock service, event integration or implementation is authorized.

## 12. Current state and change boundary

- Documentation-only trusted time threat model and failure-injection matrix.
- No clock source/service configured or manipulated.
- No approval, release permit, share event, recipient or provider event accessed.
- No schema, test, fixture, code, dependency, workflow, source, branch, PR, database, merge or deployment changed.
- D-01 remains NOT DESIGN-FROZEN; G1-A PENDING OWNER APPROVAL; G16/DISC-001–005 remain proposals.

## 13. Research references

- RFC 3339 — Date and Time on the Internet: Timestamps: https://www.rfc-editor.org/rfc/rfc3339.html
- RFC 5905 — Network Time Protocol Version 4: https://www.rfc-editor.org/rfc/rfc5905.html
- RFC 8633 — NTP Best Current Practices: https://www.rfc-editor.org/rfc/rfc8633.html
- RFC 8915 — Network Time Security for NTP: https://www.rfc-editor.org/rfc/rfc8915.html
- D-01 Batch 582 trusted time/freshness protocol: architecture/587-d01-g1a-disc-claim-freshness-trusted-time-expiry-revocation-race-conditions-batch582.md

## 14. Next batch

**Batch 584 — D-01 G1-A Release Channel Capability Matrix, Recipient Authentication and Revocation Guarantees.**

- Compare candidate sharing channels by recipient binding, authentication, expiry, access logs, idempotency, revocation and copy controls.
- Define minimum channel capabilities for R4/R5/R6.
- Identify channels that cannot meet recipient/withdrawal requirements and must be rejected.
- Define channel-specific share/withdrawal receipts and residual risk.
- Documentation-only; no channel integration, report or release.
