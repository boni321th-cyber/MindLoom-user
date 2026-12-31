# D-01 G1-A Release Channel Capability Matrix, Recipient Authentication and Revocation Guarantees — Batch 584

**Document ID:** MINDLOOM-ARCH-589  
**Research batch:** 584  
**Status:** IN_RESEARCH / DRAFT — release channel selection contract; no channel integration or release  
**Frozen application baseline:** main = 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Parent:** Documents 535–588  
**Current state:** D-01 NOT DESIGN-FROZEN; G1-A PENDING OWNER APPROVAL; G16/DISC-001–005 NOT APPROVED

---

## 1. Executive result

This batch defines channel capabilities required to share an approved projection with a named recipient or the public.

The channel must be evaluated on:
- recipient identity binding;
- authentication and authorization;
- exact audience/recipient allowlist;
- expiry;
- access/view/download logging;
- download/forwarding controls;
- revocation;
- idempotency and event ordering;
- copy/backup limitations;
- deletion evidence.

A channel is not safe merely because it encrypts transport or uses a password-protected link. Bearer links can be forwarded; email attachments cannot be recalled; public releases cannot be globally withdrawn; downloaded copies remain outside the channel's control.

No product/channel was selected, integrated or used.

## 2. Channel capability model

| Capability | Meaning | Required evidence |
|---|---|---|
| CH-A — Recipient binding | Access is bound to exact named recipient identities | Recipient allowlist and identity refs |
| CH-B — Authentication | Recipient must authenticate before access | Auth policy, issuer/audience, session assurance |
| CH-C — Authorization | Recipient can access only approved projection/resource | Access policy and negative tests |
| CH-D — Expiry | Access ends at explicit time | Expiry policy and time source |
| CH-E — Access logging | Views/downloads/denials are recorded | Event IDs, recipient, time and coverage |
| CH-F — Download control | Download can be disabled/restricted where required | Channel capability and test |
| CH-G — Revocation | Access can be revoked before/after expiry | Revocation API/control-plane receipt and rejection test |
| CH-H — Idempotency | Duplicate share request does not create duplicate release | Idempotency key or reconciliation procedure |
| CH-I — Event ordering | Share/access/revoke events have reliable IDs/sequence/time | Event sequence/cursor and clock receipt |
| CH-J — Copy limitation | Channel can state what it cannot control after download/forward | Terms, residual risk and recipient attestation |
| CH-K — Retention/deletion | Platform object and backup lifecycle are known | Retention/deletion documentation and receipts |

A channel profile must distinguish provider capability from the application's own policy. An endpoint allowlist cannot create a capability the channel does not provide.

## 3. Channel classes and default tier eligibility

| Channel class | Recipient binding | Expiry | Logs | Revocation | Default eligibility |
|---|---|---|---|---|---|
| Authenticated controlled portal/data room | Strong if identity/ACL configured | Yes, if configured | Usually available; verify | Usually available; verify | R4/R5 candidate |
| Enterprise file storage with named-recipient ACL | Depends on provider/tenant policy | Often configurable | Provider-dependent | Usually ACL/link revoke | R4/R5 candidate after tests |
| Recipient-authenticated API delivery | Strong with OAuth/OIDC audience and scopes | Token/policy expiry | API/access logs required | Token/scope revocation | R5 candidate |
| Encrypted file transfer with recipient key | Key recipient bound; access may be offline | File itself does not expire after download | Limited | Cannot recall decrypted copies | R5 only with explicit residual risk and recipient terms |
| Email attachment | Email recipient address only; forwarding possible | No reliable expiry after delivery | Delivery logs only | Cannot recall copies | R4 limited; not R5 for sensitive metadata |
| Bearer URL/presigned link | Link possession, not recipient identity | TTL possible | Access logs provider-dependent | May require object/key revocation; link can be copied | Not R5 by default; R6 only as public release |
| Chat/file attachment | Account/workspace ACL varies | Platform retention-dependent | Platform-dependent | Platform access may be revoked | R4 only after policy verification |
| Public website/repository | No recipient identity | No meaningful recipient expiry | Public access logs incomplete | Origin can be removed, copies cannot be recalled | R6 only |

"Candidate" does not mean approved. Exact product configuration and account capabilities must be inspected under a separate owner-approved process.

## 4. Minimum capabilities by release tier

### 4.1 R4 — general user
Minimum:
- authenticated access where recipient is known;
- exact projection only, not canonical package;
- safe aliased projection;
- expiry;
- no secret/application data;
- safe access log or explicit no-log limitation;
- revocation where the channel is account-controlled.

If R4 is genuinely public/anonymous, it must be reclassified as R6.

### 4.2 R5 — named external partner
Required:
- CH-A recipient binding;
- CH-B authentication;
- CH-C exact projection authorization;
- CH-D explicit expiry;
- CH-E access logging;
- CH-G revocation;
- CH-H idempotency or safe unknown-outcome reconciliation;
- CH-I event ordering adequate for release/revocation;
- CH-J explicit recipient-copy limitations/terms;
- CH-K retention/deletion terms.

If any required capability is unavailable:
- choose a different channel;
- use a controlled enclave;
- reduce the projection/tier;
- or do not release.

A bearer URL or email attachment is not accepted as a default R5 channel.

### 4.3 R6 — public
Required:
- explicit public release approval;
- privacy/security/legal review where applicable;
- no private resource IDs, key names, schema/role names, secrets, application rows or sensitive operational details;
- public irreversibility statement;
- no stable cross-release pseudonyms;
- small-count suppression and re-identification review;
- version/date and scope limitations.

Recipient authentication is not possible for anonymous public access. R6 therefore relies on the projection being safe for unrestricted distribution, not on access controls.

## 5. Recipient authentication and authorization

### 5.1 Identity binding
- authenticate recipient using a trusted identity provider;
- validate issuer, subject, audience, expiry and session assurance;
- bind recipient to the release approval's exact recipient ID;
- verify organization/role if the purpose requires organizational affiliation;
- do not rely solely on email domain or display name;
- do not treat a bearer URL as identity proof.

### 5.2 Authorization
- one release object/projection per approval scope;
- deny access to canonical package and unrelated evidence;
- restrict recipient to exact audience/recipient set;
- deny access after expiry/revocation;
- log access decisions;
- ensure the channel does not inherit broad folder/repository access beyond the projection.

### 5.3 Recipient changes
Adding/removing a recipient changes recipient_set_digest and invalidates the approval. Issue a new disclosure review/owner approval where the risk or audience changes.

## 6. Channel-specific guarantees and limits

### 6.1 Controlled portal/data room
Potential advantages:
- authenticated named recipients;
- fine-grained access;
- expiry and revocation;
- access logging;
- download restriction or watermarking.

Required verification:
- ensure links are not transferable;
- test direct object URL access without session;
- test recipient A cannot access recipient B's object;
- verify access log completeness and clock;
- verify backup/copy limitations;
- test revocation immediately.

Watermarking does not prevent screenshots or manual copying.

### 6.2 Enterprise file storage
Verify:
- named recipient vs organization-wide link;
- viewer/editor/download role;
- link expiry;
- revoke/disable behavior;
- inherited folder permissions;
- external sharing policy;
- audit log coverage;
- recycle bin/version/backup retention;
- whether download/sync clients create local copies.

A named-recipient share can still be copied by a recipient with download permission.

### 6.3 API delivery
Verify:
- OAuth/OIDC issuer/audience/scope;
- recipient identity binding;
- exact resource/object authorization;
- token expiry and revocation;
- idempotency behavior;
- delivery/access event IDs;
- response caching and proxy behavior;
- retry semantics and unknown outcome reconciliation.

A valid API response does not prove the recipient has not copied the payload.

### 6.4 Encrypted file transfer
Verify:
- encryption is performed before transfer;
- recipient public key identity is independently validated;
- key distribution and rotation are safe;
- file is not also stored unencrypted;
- transfer receipt binds exact file digest and recipient;
- deletion of the sender copy is separately verified.

After decryption, the recipient can copy the content. File expiry cannot erase an already decrypted copy.

### 6.5 Email and chat attachment
Limit to R4/general summaries or low-sensitivity content:
- no secrets, private IDs, key names or DB schema;
- no assumption that attachment can be recalled;
- no claim that message deletion deletes recipient copies;
- message retention/backup is platform-controlled;
- delivery/read receipts are not proof of comprehension or no onward sharing.

### 6.6 Bearer/presigned links
- treat link as a bearer credential;
- never embed it in logs or evidence;
- set shortest owner-approved TTL;
- use one object/projection per link;
- revoke object/access policy where supported;
- no recipient identity is inferred from link possession;
- if link cannot be revoked independently, it is not eligible for R5;
- public links are R6 and require explicit public release review.

### 6.7 Public website/repository
- once public, downstream copies/search caches/archives may persist;
- origin deletion is not global recall;
- public release must be treated as irreversible;
- withdrawal means removal from controlled origin and known mirrors/requests only;
- no claim of universal deletion.

## 7. Channel capability receipt

Required:
- channel_profile_id/version;
- provider/product/channel type;
- tenant/account identity;
- recipient authentication method;
- audience/recipient binding;
- access control policy;
- expiry capability and configured expiry;
- access log coverage;
- download/forward controls;
- revocation capability and result;
- idempotency/event ordering capability;
- backup/retention/copy limitations;
- API/UI version;
- conformance test digest;
- reviewer decision;
- residual risk.

Do not include bearer URL tokens, OAuth tokens, cookies or private keys.

## 8. Channel selection algorithm

1. Determine release tier R4/R5/R6.
2. Classify projection fields and residual privacy risk.
3. Define recipient identity/trust.
4. List mandatory channel capabilities for tier.
5. Inspect exact channel product/tenant configuration.
6. Run approved synthetic conformance tests.
7. Evaluate expiry/revocation/event logs and idempotency.
8. Evaluate download/forward/backup limitations.
9. Reject channels missing mandatory capabilities.
10. Bind selected channel profile digest into DISCLOSURE_REVIEW and EXTERNAL_RELEASE_APPROVAL.
11. Revalidate channel profile immediately before release.
12. Create SHARE_RECEIPT after channel confirmation.

No channel is selected by this architecture document.

## 9. Proposed findings

- CHN001 — channel cannot bind named recipient.
- CHN002 — recipient authentication not enforced.
- CHN003 — channel access exceeds approved projection.
- CHN004 — expiry missing or ineffective.
- CHN005 — access logging incomplete/unknown.
- CHN006 — revocation unavailable or untested.
- CHN007 — bearer link treated as recipient identity.
- CHN008 — email/chat attachment treated as recallable.
- CHN009 — download/forward capability omitted from risk.
- CHN010 — inherited folder/repository permissions broaden audience.
- CHN011 — idempotency absent and retry unsafe.
- CHN012 — event ordering/clock evidence insufficient.
- CHN013 — channel backup/copy retention unknown.
- CHN014 — public release treated as fully revocable.
- CHN015 — channel profile stale at release time.
- CHN016 — recipient set changed without new approval.
- CHN017 — share channel can expose canonical package.
- CHN018 — bearer URL/token leaked into logs or receipts.

## 10. Acceptance tests

Future tests only; no channel integration/tests created.

- R5 channel denies unlisted recipient;
- R5 channel requires authentication and correct audience;
- access after expiry denied;
- revocation blocks new access;
- access log records recipient/time/object ID;
- bearer URL cannot be treated as identity;
- direct object URL cannot bypass folder/session ACL;
- email/chat deletion does not claim recipient copy deletion;
- unknown share outcome reconciles without duplicate release;
- recipient change invalidates approval;
- public release requires R6 and irreversibility acknowledgment;
- channel profile digest changes when access/expiry/revocation settings change;
- no token/link secret appears in logs or receipts.

## 11. Open decisions and blockers

1. Select an actual channel only after owner approves R5/R6 purpose and recipient.
2. Define recipient identity provider and assurance level.
3. Define whether downloads are allowed for R5 and under what controls.
4. Define access log completeness and retention.
5. Define channel-specific revocation/idempotency semantics.
6. Define backup/recipient-copy deletion limitations.
7. No channel integration or release is authorized by this document.

## 12. Current state and change boundary

- Documentation-only release channel capability matrix.
- No product/channel selected, account inspected, integration connected or release performed.
- No recipient, report, share link, credential, personal data, secret, environment value, database row or log accessed.
- No schema, channel adapter, code, dependency, test, fixture, workflow, source, branch, PR, database, merge or deployment changed.
- D-01 remains NOT DESIGN-FROZEN; G1-A PENDING OWNER APPROVAL; G16/DISC-001–005 remain proposals.

## 13. Research references

- OpenID Connect Core 1.0 — ID Token and audience validation: https://openid.net/specs/openid-connect-core-1_0.html
- OAuth 2.0 Security Best Current Practice RFC 9700: https://www.rfc-editor.org/rfc/rfc9700.html
- NIST SP 800-188 — de-identification and release controls: https://csrc.nist.gov/pubs/sp/800/188/final
- D-01 Batch 582 freshness/revocation race protocol: architecture/587-d01-g1a-disc-claim-freshness-trusted-time-expiry-revocation-race-conditions-batch582.md

## 14. Next batch

**Batch 585 — D-01 G1-A Release Channel Threat Model, Access-Control Failure Injection and Recipient Isolation Test Matrix.**

- Threat-model bearer-link leakage, recipient impersonation, ACL inheritance, forwarding, download, caching and revocation failure.
- Define synthetic channel conformance/failure-injection cases.
- Specify cross-recipient isolation and access-log completeness.
- Define channel rejection criteria by release tier.
- Documentation-only; no channel integration, recipient or release.
