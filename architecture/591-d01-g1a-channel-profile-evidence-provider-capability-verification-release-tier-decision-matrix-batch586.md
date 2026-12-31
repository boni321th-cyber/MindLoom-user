# D-01 G1-A Channel Profile Evidence, Provider Capability Verification and R4/R5/R6 Release Decision Matrix — Batch 586

**Document ID:** MINDLOOM-ARCH-591  
**Research batch:** 586  
**Status:** IN_RESEARCH / DRAFT — channel evidence and decision matrix; no channel selected or inspected  
**Frozen application baseline:** main = 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Parent:** Documents 535–590  
**Current state:** D-01 NOT DESIGN-FROZEN; G1-A PENDING OWNER APPROVAL; G16/DISC-001–005 NOT APPROVED

---

## 1. Executive result

This batch defines how an actual release channel is evaluated against CH-A–CH-K before it can be approved for R4/R5/R6.

The evidence model separates:
- public provider documentation (E1) describing product capability;
- authenticated tenant/workspace configuration (E2) showing what is enabled in the actual account;
- permission/role attestation (E3) showing who can configure or access the channel;
- controlled synthetic behavior tests (E5) proving selected access/expiry/revocation behavior;
- independent reviewer acceptance (E6) of the exact channel profile digest.

Public documentation alone cannot prove the selected tenant's configuration. A successful test of one endpoint cannot prove every access surface is isolated. If a capability is hidden or not independently testable, it is UNKNOWN and the channel may be ineligible for the target release tier.

No product/channel was selected, connected, inspected or tested.

## 2. Channel profile evidence record

Required fields:
- channel_profile_id/version;
- provider/product/channel_type;
- provider_account/tenant/workspace ID;
- channel owner identity/authority;
- recipient identity model;
- audience/access policy;
- object/projection identity and digest;
- CH-A–CH-K capability results;
- source documentation URL/version/accessed_at;
- tenant configuration evidence refs;
- permission/role evidence refs;
- synthetic conformance test digest/results;
- access log coverage and retention;
- expiry/revocation behavior;
- download/forward/cache/backup limitations;
- API version/integration version;
- residual risk;
- evidence class per capability;
- reviewer acceptance;
- profile digest and expiry.

Do not store API tokens, OAuth tokens, cookies, private keys, bearer URLs or secret values.

## 3. CH-A–CH-K proof requirements

| Capability | Provider documentation (E1) | Tenant configuration (E2/E3) | Behavioral proof (E5) | Unknown/fail result |
|---|---|---|---|---|
| CH-A Recipient binding | Named recipient/group support | Exact recipient ACL/list | A/B/unlisted isolation test | R5 blocked |
| CH-B Authentication | OIDC/SAML/session support | Issuer, audience, MFA/session policy | Wrong issuer/subject denied | R5 blocked |
| CH-C Authorization | Object/folder/API ACL model | Effective permissions incl inherited roles | Cross-object access denied | R5 blocked |
| CH-D Expiry | Link/object/session expiry support | Exact configured expiry | Access after expiry denied | R5 blocked |
| CH-E Access logging | Event types/retention documented | Logging enabled, scope/retention | View/download/deny events observed | R5 blocked or limitation |
| CH-F Download control | Download/preview restrictions | Viewer/download policy | Download denied or allowed as approved | Residual risk |
| CH-G Revocation | Revocation mechanism/propagation | Exact object/recipient revoke settings | Revoked recipient denied | R5 blocked |
| CH-H Idempotency | Idempotency/event API semantics | Configured key/request policy | Duplicate request reconciled | R5 blocked if unsafe |
| CH-I Event ordering | Event IDs/cursor/sequence semantics | Webhook/audit configuration | Out-of-order/duplicate event tests | Unknown ordering |
| CH-J Copy limitation | Provider terms/copy behavior | Download/sync/forward settings | Test permitted surfaces | Residual risk disclosed |
| CH-K Retention/deletion | Version/backup/cache/retention docs | Tenant retention settings | Delete/revoke/cache tests | R5 blocked if unknown |

For each capability, record exact evidence source and its scope. A public help page is not evidence that a tenant enabled the feature.

## 4. Evidence class rules

- E1: provider documentation establishes a product feature exists, not that it is enabled or configured.
- E2: authenticated tenant read establishes current configuration within the request scope.
- E3: permission attestation establishes who can administer the channel and the access profile.
- E5: controlled test establishes observed behavior for tested recipient/object/version/time.
- E6: independent reviewer accepts the exact profile digest and limitations.

No evidence class entails untested paths:
- one successful recipient test does not prove all recipients are isolated;
- one revocation test does not prove cache invalidation everywhere;
- provider docs do not prove backup deletion;
- download disabled in UI does not prove copy/paste/screenshot prevention;
- access logs for downloads do not prove no offline copy exists.

## 5. Provider capability verification protocol

For a candidate channel:
1. identify exact provider/product/tenant/account;
2. obtain owner confirmation and authority to inspect settings;
3. collect current provider documentation/version;
4. collect tenant-level access/expiry/logging/retention settings using approved read scope;
5. map every setting to CH-A–CH-K;
6. run only synthetic non-sensitive conformance tests;
7. record unsupported/unobservable surfaces;
8. evaluate recipient and inherited ACL closure;
9. verify expiry/revocation and cache behavior;
10. verify share event idempotency and event ordering;
11. record copy/backup/retention limitations;
12. compute profile digest;
13. independent reviewer accepts/rejects profile;
14. bind profile digest to DISCLOSURE_REVIEW and EXTERNAL_RELEASE_APPROVAL.

If provider permissions required to inspect the channel expose prohibited secrets or broad tenant data, use an owner-sanitized configuration export or keep the profile PARTIAL.

## 6. R4/R5/R6 decision matrix

| Capability result | R4 | R5 | R6 |
|---|---|---|---|
| CH-A recipient binding unknown | Limited general summary only if no private recipient | BLOCKED | Not applicable |
| CH-B authentication absent | Only public-safe R4 summary; reclassify as R6 if anonymous | BLOCKED | Public release review |
| CH-C object ACL incomplete | BLOCKED for private metadata | BLOCKED | Content must be public-safe |
| CH-D expiry absent | BLOCKED for private access | BLOCKED | Public is inherently non-expiring |
| CH-E access logs incomplete | May proceed with explicit limitation for low-risk summary | BLOCKED unless policy-approved alternative | Log coverage limitation explicit |
| CH-F download allowed | Risk-dependent, safe summary only | Requires explicit approval/recipient terms | Public download inherent |
| CH-G revocation unavailable | Restricted to non-sensitive content; owner decision | BLOCKED | Public irreversibility accepted |
| CH-H idempotency unknown | Reconciliation protocol required | BLOCKED for automated share | Manual publish reconciliation |
| CH-I event ordering unknown | Historical event status limited | BLOCKED if race-sensitive | Public publish time source documented |
| CH-J copies uncontrolled | Low-risk summary only | Residual risk/recipient terms; reject if unacceptable | Irreversible public release |
| CH-K backup/retention unknown | PARTIAL/limited | BLOCKED | Public mirrors/caches limitation |

R5 requires CH-A/B/C/D/E/G/H/I/J/K to be supported or have an explicitly approved and non-prohibited residual risk. Unknown is not equivalent to supported.

R6 does not require recipient identity/expiry/revocation, but requires public-safe projection, explicit irreversibility and separate public release approval.

## 7. Channel profile state

- NOT_ASSESSED;
- DOCS_REVIEWED;
- TENANT_CONFIG_PENDING;
- PARTIALLY_VERIFIED;
- BEHAVIOR_TESTED;
- REVIEW_PENDING;
- ACCEPTED_R4;
- ACCEPTED_R5;
- ACCEPTED_R6;
- REJECTED;
- STALE;
- REVOKED.

A channel profile is tier-specific. ACCEPTED_R4 does not imply ACCEPTED_R5/R6. Any material channel setting, provider API version, ACL, expiry, logging, retention or revocation change invalidates the profile.

## 8. Proposed findings

- CHPROF001 — provider docs treated as tenant configuration proof.
- CHPROF002 — channel owner/admin authority not established.
- CHPROF003 — recipient ACL not fully enumerated.
- CHPROF004 — inherited access not included.
- CHPROF005 — expiry configured but not behavior-tested.
- CHPROF006 — access logs omit relevant surfaces.
- CHPROF007 — revocation not independently tested.
- CHPROF008 — idempotency/reconciliation semantics unknown.
- CHPROF009 — event ordering not documented/tested.
- CHPROF010 — backup/cache/retention behavior unknown.
- CHPROF011 — channel profile digest not bound to release approval.
- CHPROF012 — R4 acceptance incorrectly promoted to R5/R6.
- CHPROF013 — unknown capability treated as supported.
- CHPROF014 — test used real recipient or sensitive content.
- CHPROF015 — profile stale after tenant configuration change.
- CHPROF016 — access control cannot isolate exact projection.

## 9. Acceptance tests

Future tests only; no channel integration/tests created.

- public docs and tenant settings are stored as distinct evidence sources;
- every CH-A–CH-K capability has evidence class, scope and limitation;
- unknown capability blocks the target tier;
- cross-recipient isolation test passes;
- expiry and revocation are behavior-tested;
- access logs cover view/download/deny/revoke surfaces or limitation is explicit;
- channel idempotency/unknown outcome is tested;
- cache/preview/backup behavior is documented;
- R4 profile cannot satisfy R5/R6;
- any profile digest change invalidates release approval;
- no real recipient, credential or sensitive content is used in tests.

## 10. Open decisions and blockers

1. Candidate channel/provider/product selection.
2. Exact tenant configuration and owner authority required.
3. CH-A–CH-K evidence source for the selected channel.
4. R5 mandatory capability exceptions and residual-risk authority.
5. R6 public release policy and irreversibility acknowledgment.
6. No channel selection, connection or release is authorized.

## 11. Current state and change boundary

- Documentation-only channel profile evidence and tier decision matrix.
- No channel/product selected, account inspected, integration connected or test run.
- No recipient, report, share link, credential, personal data, secret, environment value, database row or log accessed.
- No profile registry, schema, adapter, code, dependency, test, fixture, workflow, source, branch, PR, database, merge or deployment changed.
- D-01 remains NOT DESIGN-FROZEN; G1-A PENDING OWNER APPROVAL; G16/DISC-001–005 remain proposals.

## 12. Research references

- OpenID Connect Core 1.0: https://openid.net/specs/openid-connect-core-1_0.html
- OAuth 2.0 Security Best Current Practice RFC 9700: https://www.rfc-editor.org/rfc/rfc9700.html
- NIST SP 800-188: https://csrc.nist.gov/pubs/sp/800/188/final
- D-01 Batch 584 channel capability matrix: architecture/589-d01-g1a-release-channel-capability-recipient-authentication-revocation-guarantees-batch584.md
- D-01 Batch 585 channel threat model: architecture/590-d01-g1a-release-channel-threat-model-access-control-failure-recipient-isolation-batch585.md

## 13. Next batch

**Batch 587 — D-01 G1-A Channel Profile Claim Entailment, Evidence Freshness and Change Detection Matrix.**

- Define channel profile claims and exact evidence entailment for CH-A–CH-K.
- Specify profile freshness and configuration change detection.
- Define invalidation of G16 approvals when channel settings change.
- Reconcile channel findings with DISC claims and global finding registry.
- Documentation-only; no channel selected or implementation changes.
