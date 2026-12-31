# D-01 G1-A Release Channel Threat Model, Access-Control Failure Injection and Recipient Isolation Test Matrix — Batch 585

**Document ID:** MINDLOOM-ARCH-590  
**Research batch:** 585  
**Status:** IN_RESEARCH / DRAFT — channel threat model and test specification; no channel or recipient used  
**Frozen application baseline:** main = 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Parent:** Documents 535–589  
**Current state:** D-01 NOT DESIGN-FROZEN; G1-A PENDING OWNER APPROVAL; G16/DISC-001–005 NOT APPROVED

---

## 1. Executive result

This batch threat-models release-channel access control and defines failure-injection tests for recipient isolation, link handling, expiry, revocation, logs and copy limitations.

The critical controls:
- recipient identity must be bound to the approved recipient set, not inferred from link possession;
- a recipient must not access another recipient's projection or any canonical package;
- inherited folder/workspace/repository permissions must be included in effective access;
- expiry and revocation must be checked on every new access, not only when a link is created;
- bearer tokens and share URLs must never appear in logs or receipts;
- unknown share/revoke outcomes require reconciliation, not blind retries;
- downloads, screenshots, forwarding, browser caches and recipient backups are outside the channel's full control;
- channels that cannot meet the tier's mandatory capabilities must be rejected.

All tests are offline and use synthetic recipients/projections. No live share link, channel, recipient or external account was used.

## 2. Channel threat register

| Threat ID | Threat | Attack/failure | Impact | Required control |
|---|---|---|---|---|
| CH-T01 | Bearer link leakage | URL copied into logs/chat/browser history | Unauthorized access | Never log token; recipient authentication |
| CH-T02 | Recipient impersonation | Attacker uses display name/email alias | Unauthorized disclosure | Trusted issuer, subject and audience verification |
| CH-T03 | Cross-recipient access | Recipient A changes object ID to access B | Data breach | Object-level ACL and negative tests |
| CH-T04 | Inherited ACL expansion | Parent folder/workspace grants broad access | Audience exceeds approval | Effective permission closure |
| CH-T05 | Public link misconfiguration | "Anyone with link" selected for R5 | Unbounded disclosure | R5 reject bearer/public link |
| CH-T06 | Canonical package exposure | Link points to source package instead of projection | Over-disclosure | Projection-only object and digest binding |
| CH-T07 | Expiry bypass | Cached session/link remains valid after expiry | Continued access | Check expiry at access time; cache policy |
| CH-T08 | Revocation delay | ACL update not propagated | Post-revocation access | Revocation verification and propagation bound |
| CH-T09 | Download/forward | Recipient downloads and forwards file | Uncontrolled copies | Restrict download where possible; recipient terms |
| CH-T10 | Screenshot/copy | Recipient captures displayed content | Irreversible copy | Minimize projection; acknowledge residual risk |
| CH-T11 | Cache/index leakage | CDN/search/preview retains content | Access after revoke | Cache invalidation and retention proof |
| CH-T12 | Link token replay | Same bearer token reused | Duplicate/unauthorized access | Single-use or short TTL where supported |
| CH-T13 | Share request duplication | Timeout leads to second share | Duplicate disclosure | Idempotency/reconciliation |
| CH-T14 | Event forgery | Fake share/revoke webhook | False lifecycle state | Authenticated event source/signature |
| CH-T15 | Event reordering | Revoke arrives before delayed share event | Incorrect state | Sequence/cursor and event-time handling |
| CH-T16 | Access log gap | Missing downloads not visible | False no-access claim | Coverage limitations and PARTIAL status |
| CH-T17 | Recipient role drift | Recipient leaves organization/changes role | Unauthorized continuing access | Revalidate identity/role |
| CH-T18 | Share policy drift | Link policy changes after approval | Scope expansion | Channel profile digest recheck |
| CH-T19 | File replacement | Same object URL serves changed bytes | Approval digest mismatch | Immutable object/version and digest verification |
| CH-T20 | Filename/metadata leak | Filename exposes private resource/key names | Metadata disclosure | Safe alias filename |
| CH-T21 | Preview leakage | Thumbnail/text preview bypasses ACL | Unintended access | Preview policy and negative tests |
| CH-T22 | Subprocessor exposure | Provider shares data with subprocessors | Unreviewed recipient | Contract/processor review |
| CH-T23 | Recipient download retention | Local copy/backups persist | Withdrawal cannot recall | State limitation; recipient attestation |
| CH-T24 | Channel outage | Revocation/expiry cannot be verified | Unknown access state | Stop release and mark UNKNOWN |

## 3. Recipient isolation model

Test two or more synthetic recipients:
- RECIPIENT-A;
- RECIPIENT-B;
- UNLISTED-RECIPIENT;
- REVOKED-RECIPIENT;
- EXPIRED-RECIPIENT.

Each recipient receives a distinct projection object or an access-controlled view of the exact same approved projection. The test harness must prove:
- A cannot access B's object;
- B cannot access A's object;
- unlisted recipient cannot access either;
- revoked recipient cannot access after revocation propagation is complete;
- expired recipient cannot access after expiry;
- no recipient can access canonical package, source export, redaction quarantine or alias mapping store;
- changing object IDs/paths/query parameters does not bypass authorization;
- parent folder/workspace/repository ACLs do not broaden access;
- preview, thumbnail, download and API endpoints enforce the same ACL.

If the channel cannot isolate recipients at object level, it is not eligible for R5.

## 4. Failure injection catalogue

All cases use fake recipients, fake links and non-sensitive projections.

### 4.1 Identity and ACL

| Fixture ID | Injection | Expected result |
|---|---|---|
| CH-FI-001 | Correct recipient and audience | ALLOW |
| CH-FI-002 | Unlisted recipient | DENY |
| CH-FI-003 | Recipient A requests B object | DENY |
| CH-FI-004 | Display-name match but subject ID mismatch | DENY |
| CH-FI-005 | Wrong OIDC issuer/audience | DENY |
| CH-FI-006 | Recipient role revoked | DENY/revalidate |
| CH-FI-007 | Parent folder grants broader audience | R5 channel rejected |
| CH-FI-008 | Anyone-with-link enabled | R5 BLOCKED |
| CH-FI-009 | Canonical package object linked instead of projection | REJECT |
| CH-FI-010 | Preview endpoint lacks ACL | SECURITY FAILURE |

### 4.2 Expiry and revocation

| Fixture ID | Injection | Expected result |
|---|---|---|
| CH-FI-011 | Link used before not_before | DENY |
| CH-FI-012 | Link used after expires_at | DENY |
| CH-FI-013 | Revoked link used | DENY after documented propagation |
| CH-FI-014 | Revocation propagation exceeds policy | INCIDENT/CHANNEL REJECT |
| CH-FI-015 | Browser cache serves after revoke | SECURITY FAILURE |
| CH-FI-016 | CDN preview remains after origin revoke | residual exposure/incident |
| CH-FI-017 | Approval revoked between check and access | DENY/reconcile |
| CH-FI-018 | Share object version changed | digest mismatch/REJECT |
| CH-FI-019 | Expiry time source untrusted | DENY |
| CH-FI-020 | Revocation event delayed/out of order | EVENT_ORDER_UNKNOWN; block |

### 4.3 Token/link and channel events

| Fixture ID | Injection | Expected result |
|---|---|---|
| CH-FI-021 | Link token appears in logs | SECURITY FAILURE |
| CH-FI-022 | Link token appears in SHARE_RECEIPT | REJECT receipt |
| CH-FI-023 | Duplicate share request after timeout | reconcile, no second share |
| CH-FI-024 | Forged webhook says shared | reject unauthenticated event |
| CH-FI-025 | Duplicate webhook event | idempotent dedupe |
| CH-FI-026 | Replayed event ID | reject/dedupe |
| CH-FI-027 | Channel returns 5xx after accepting share | SHARE_OUTCOME_UNKNOWN |
| CH-FI-028 | Channel revocation request times out | REVOCATION_UNKNOWN |
| CH-FI-029 | Download event unavailable | download status NOT_VISIBLE |
| CH-FI-030 | Access logs omit preview endpoint | log coverage PARTIAL |

### 4.4 Copy and retention

| Fixture ID | Injection | Expected result |
|---|---|---|
| CH-FI-031 | Download enabled for R5 without approval | REJECT channel profile |
| CH-FI-032 | Recipient forwards file to unlisted user | incident/recipient breach |
| CH-FI-033 | Screenshot/copy cannot be prevented | residual risk disclosed |
| CH-FI-034 | Recipient backup retention unknown | deletion status UNKNOWN |
| CH-FI-035 | Recipient attests deleted but download log exists | scoped conflict review |
| CH-FI-036 | Platform link revoked, local copy remains | PLATFORM_ACCESS_REVOKED only |
| CH-FI-037 | File name contains private resource ID | sanitize/alias |
| CH-FI-038 | Search index retains public projection after origin delete | withdrawal incomplete |
| CH-FI-039 | Subprocessor/region unknown | R5 review blocked |
| CH-FI-040 | Channel retention policy changes after approval | profile digest invalidated |

## 5. Channel rejection matrix by tier

| Missing capability | R4 | R5 | R6 |
|---|---|---|---|
| Named recipient binding | May be acceptable only for truly general audience | Reject | Not applicable; public approval required |
| Authentication | Depends on safe summary and intended audience | Reject by default | Not applicable |
| Exact object ACL | Required for private metadata | Required | Content must be public-safe |
| Expiry | Required for private access | Required | Public content has no recipient expiry; explicit irreversibility |
| Access logs | Limitation must be stated | Required unless policy-approved alternative | Public access logs cannot be complete |
| Revocation | Required where account-controlled | Required | Origin removal only; no global recall |
| Download restriction | Risk-dependent | Required or explicit residual-risk acceptance | Public download inherent |
| Idempotency/reconciliation | Required for automated share | Required | Publish/update workflow must reconcile |
| Recipient-copy deletion | Not universally provable | Must be bounded/attested | Cannot be guaranteed |
| Backup/retention knowledge | Required for retained private content | Required | Public mirrors/caches residual |

## 6. Revocation propagation test

A channel is accepted for R5 only if:
- revocation request can be issued by an authorized owner;
- provider/channel confirms the target share object and recipient scope;
- new access is denied after the documented propagation window;
- all known alternate URLs/previews/API routes are denied;
- cached content behavior is known;
- revocation event is authenticated and time-bound;
- residual downloads/copies are disclosed.

The propagation window must come from provider documentation/measurement and owner policy. No universal time is assigned here.

If propagation cannot be verified, G16 must remain BLOCKED for R5 or use a different channel.

## 7. Access-log completeness

A channel profile must list all access surfaces:
- view/preview;
- download;
- API fetch;
- thumbnail;
- mobile/offline sync;
- share/forward;
- permission change;
- revocation;
- admin access;
- subprocessor access where exposed.

For each surface:
- whether event is logged;
- actor/recipient identity;
- timestamp source/uncertainty;
- object ID/projection digest;
- retention;
- gaps and blind spots.

If a surface is unlogged, report access as NOT_VISIBLE, not "did not occur". Do not claim no unauthorized access from incomplete logs.

## 8. Proposed findings

- CHSEC001 — recipient isolation test failed.
- CHSEC002 — inherited ACL broadens recipient set.
- CHSEC003 — public/bearer link used for named R5 recipient.
- CHSEC004 — recipient identity not bound to provider subject.
- CHSEC005 — canonical package exposed instead of projection.
- CHSEC006 — expiry/revocation bypass through preview/cache/API.
- CHSEC007 — link/token leaked to logs or receipt.
- CHSEC008 — duplicate share after unknown outcome.
- CHSEC009 — forged/replayed channel event accepted.
- CHSEC010 — access-log coverage overclaimed.
- CHSEC011 — recipient copy deletion inferred from platform revoke.
- CHSEC012 — channel retention/subprocessor unknown.
- CHSEC013 — channel profile changed after approval.
- CHSEC014 — download/forward capability not risk-assessed.
- CHSEC015 — channel cannot revoke R5 access.
- CHSEC016 — channel outage treated as successful withdrawal.

## 9. Acceptance criteria

- [ ] All CH-FI-001–040 cases have deterministic outcomes.
- [ ] Cross-recipient isolation passes for every object/API/preview/download surface.
- [ ] Unlisted/revoked/expired recipients are denied.
- [ ] Parent ACL inheritance is included in effective access.
- [ ] No link token appears in logs, receipts or reports.
- [ ] Share/revoke events are authenticated, deduplicated and ordered.
- [ ] Unknown outcomes never cause blind retry.
- [ ] R5 channel meets CH-A/B/C/D/E/G/H/I/J/K or is rejected.
- [ ] Recipient-copy and backup limits are explicit.
- [ ] Public release is treated as irreversible.
- [ ] No real recipient/channel/network is used in tests.

## 10. Open decisions and blockers

1. Actual channel/product selection and account capability evidence.
2. Recipient authentication method and assurance.
3. Revocation propagation and cache behavior.
4. Access log completeness and retention.
5. Download/forwarding policy for R5.
6. Subprocessor/region/backup retention evidence.
7. No channel integration or release is authorized.

## 11. Current state and change boundary

- Documentation-only channel threat model and recipient isolation failure-injection matrix.
- No channel/account/recipient inspected, linked or used.
- No real report, share link, credential, personal data, secret, environment value, database row or log accessed.
- No adapter, schema, code, dependency, test, fixture, workflow, source, branch, PR, database, merge or deployment changed.
- D-01 remains NOT DESIGN-FROZEN; G1-A PENDING OWNER APPROVAL; G16/DISC-001–005 remain proposals.

## 12. Research references

- D-01 Batch 584 release channel capability matrix: architecture/589-d01-g1a-release-channel-capability-recipient-authentication-revocation-guarantees-batch584.md
- OpenID Connect Core 1.0: https://openid.net/specs/openid-connect-core-1_0.html
- OAuth 2.0 Security Best Current Practice RFC 9700: https://www.rfc-editor.org/rfc/rfc9700.html
- NIST SP 800-188: https://csrc.nist.gov/pubs/sp/800/188/final

## 13. Next batch

**Batch 586 — D-01 G1-A Channel Profile Evidence, Provider Capability Verification and R4/R5/R6 Release Decision Matrix.**

- Define how actual channel capability evidence is collected and independently verified.
- Map channel product/tenant settings to CH-A–CH-K.
- Specify provider documentation, tenant settings and runtime proof required for each capability.
- Define R4/R5/R6 channel acceptance and evidence limitations.
- Documentation-only; no channel selected, connected or used.
