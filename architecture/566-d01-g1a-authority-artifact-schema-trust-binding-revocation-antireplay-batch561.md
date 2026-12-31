# D-01 G1-A Authority Artifact Schema, Trust Binding, Revocation and Anti-Replay Field-Level Contract — Batch 561

**Document ID:** MINDLOOM-ARCH-566  
**Research batch:** 561  
**Status:** IN_RESEARCH / DRAFT — authority artifact field contract; no schemas, identity setup or approvals created  
**Frozen application baseline:** main = 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Parent:** Documents 535–565  
**Current state:** D-01 NOT DESIGN-FROZEN; G1-A PENDING OWNER APPROVAL; NOT READY FOR IMPLEMENTATION

---

## 1. Executive result

Batch 560 separated four authority events. This batch defines their field-level payloads, trust binding, revocation and replay controls.

The design has three distinct proof layers:

1. **Authentication proof:** a trusted identity provider or provider-native principal endpoint establishes who authenticated.
2. **Provider authority proof:** a separate provider-specific observation establishes what that principal can administer/confirm for an exact resource.
3. **Signed authority artifact:** an immutable, digest-bound statement defines the exact resource confirmation, evidence scope or action approval.

No layer can substitute for another. A signed OWNER_APPROVAL is not proof of the human's identity until issuer identity is verified; a verified identity is not proof of Render/Supabase authority; provider role visibility is not permission to mutate; and a valid approval is not evidence that an action succeeded.

The contract uses OIDC/JWT only where the selected identity provider actually issues a valid OIDC ID Token. It does not assume GitHub, Render or Supabase access tokens are OIDC ID Tokens. Provider-native identity and role evidence require their own adapters.

No schema files, keys, trust roots, identities or approvals were created.

## 2. Authority artifact common envelope

Every authority-bearing ControlArtifact uses the Batch 554 common envelope and adds these required fields:

| Field | Type | Requiredness | Contract |
|---|---|---|---|
| artifact_id | ArtifactId | Always | Globally unique within evidence package namespace |
| artifact_type | finite enum | Always | OWNER_IDENTITY_ATTESTATION, OWNER_CONFIRMATION, EVIDENCE_SCOPE_APPROVAL, OWNER_APPROVAL, AUTHORITY_REVOCATION or AUTHORITY_CONSUMPTION |
| schema_id/schema_version | SchemaId/SchemaVersion | Always | Immutable local schema ID and exact version |
| issuer | issuer object | Always | Authenticated principal or authorized system identity |
| authority_domain | registered provider/account domain | Always | Explicit GitHub/Render/Supabase/organization/app scope |
| subject | tagged subject union | Always | Exact identity/resource/scope/action digest |
| issued_at | RFC 3339 timestamp | Always | Original and normalized UTC representation |
| expires_at | timestamp | Conditional | Required for session-bound identity, scope approval and action approval |
| nonce_id | opaque event identifier | Always for interactive approvals | Unique challenge/event ID; never reuse |
| nonce_digest | Digest | Always for interactive approvals | Digest of high-entropy challenge, not raw challenge |
| content_digest | Digest | Finalized artifact | Self-excluding digest of exact canonical payload |
| signature_refs | DSSE envelope refs | Required for authority-bearing artifacts | Verify exact payload type and bytes |
| provenance_refs | typed refs[] | Always | Identity/provider authority evidence |
| status_projection | derived state | Always in verifier output | Never mutable source of authority |

Do not put raw bearer tokens, OAuth access tokens, OIDC ID Tokens, API keys, passwords, private keys, recovery codes, session cookies or secret values in any artifact.

The immutable artifact body is never rewritten to change its state. Expiry, revocation, consumption and supersession are represented by separate append-only event artifacts; the verifier computes the current status projection.

## 3. Issuer identity and trust binding

### 3.1 Common issuer fields

- issuer_id: stable opaque principal/system ID.
- issuer_kind: HUMAN, PROVIDER_SERVICE, VERIFIER, REVIEWER or ORGANIZATION_AUTHORITY.
- identity_issuer: exact identity provider issuer identifier where applicable.
- subject_id: issuer-scoped stable subject ID; do not use display name as identity.
- audience/client_id: intended relying-party application identifier.
- authentication_method: OIDC_ID_TOKEN, PROVIDER_NATIVE_SESSION, PROVIDER_API_PRINCIPAL or APPROVED_MANUAL_EXPORT.
- authenticated_at: time of authentication event.
- assurance_level: registered assurance profile, not free-form self-assertion.
- authentication_event_ref: reference to a trusted authentication event.
- provider_principal_ref: provider-native account/user ID if separately observed.
- authority_evidence_refs: provider-specific role/permission evidence.
- trust_policy_id/version: exact policy used to accept identity/authority.
- identity_verified_at and authority_verified_at: separate timestamps.

A provider-native account name is descriptive context only. The immutable provider principal ID is preferred where exposed. If an endpoint does not expose a principal ID or role, the artifact records NOT_VISIBLE and does not infer authority.

### 3.2 OIDC ID Token profile (conditional)

If the selected identity provider uses OpenID Connect:
- validate signature against the configured issuer's trusted keys;
- exact-match iss to the configured issuer;
- require sub and treat it as issuer-scoped, case-sensitive identity;
- require aud to contain the registered relying-party client ID;
- validate azp when applicable and reject untrusted additional audiences;
- validate exp and iat; apply only bounded clock-skew allowance;
- validate nonce against the one-time authentication challenge;
- validate auth_time when recent authentication is required;
- record acr/amr only if issued and mapped to a registered assurance policy;
- enforce an explicit algorithm allowlist and key-to-algorithm binding;
- reject algorithm substitution, unsigned tokens, issuer/key mismatch and cross-JWT confusion.

Do not assume an ID Token is an access token. Do not use a provider access token as an identity assertion merely because it can call an API. Do not store the raw ID Token in the evidence package; retain safe claims and a digest/reference to a quarantined authentication receipt where retention is approved.

### 3.3 Provider-native identity profile

If OIDC is not used:
- identify the exact provider-native authenticated principal endpoint/receipt;
- record principal ID, account/org/workspace/project context and observation time;
- record exact endpoint/API version and permission profile;
- distinguish authenticated account identity from resource role;
- do not use a token's possession as evidence of account ownership;
- if the provider exposes no adequate principal/role information, require an owner-sanitized attestation or leave authority NOT_EVALUATED.

## 4. OWNER_IDENTITY_ATTESTATION field contract

Required payload:
- identity_attestation_id;
- issuer identity fields from Section 3;
- relying_party_id and audience;
- authentication_method;
- authenticated_at;
- auth_time where available/required;
- session_valid_until or identity evidence expiry where applicable;
- assurance_level and assurance_policy_ref;
- nonce_id and nonce verification result;
- identity provider key-set/trust metadata reference;
- provider principal refs where separately observed;
- identity limitations;
- issued_at, expires_at, content_digest and signature.

Invariants:
- identity attestation proves a principal identity only within the stated issuer/audience.
- identity is not a resource ownership grant.
- session freshness does not imply provider authority freshness.
- principal ID cannot be silently remapped to another account.
- a changed issuer, audience, subject or authentication event requires a new artifact.
- expired/revoked identity cannot be used for a new owner confirmation, scope approval or action approval.

## 5. Provider authority evidence contract

Each provider authority observation is a separate evidence record/receipt:

| Field | Type | Meaning |
|---|---|---|
| provider | enum | GITHUB, RENDER or SUPABASE |
| provider_principal_id | string | Provider-native principal identity |
| provider_account_id | string | Exact account/org/workspace/project domain |
| resource_type/resource_id | tagged ID | Repository, workspace, service, environment group, organization or project |
| role_or_permission_set | allowlisted structure | Exact observed role/permission names |
| authority_source | endpoint/export/manual attestation | Where role evidence came from |
| permission_profile_digest | Digest | Canonical allowlisted permission projection |
| observed_at | timestamp | Observation time |
| limitations | string[] | Hidden inherited role, missing admin visibility, etc. |
| method/provenance | typed refs | API version, query/export receipt and principal identity ref |

Rules:
- GitHub repo write/admin and organization owner roles are distinct.
- Render workspace owner/team role and service metadata visibility are distinct.
- Supabase organization/project roles and database SQL role privileges are distinct.
- A database SQL role does not establish Supabase organization ownership.
- A provider API token's permission scopes do not necessarily equal the human principal's administrative role.
- Authority must be sufficient for the exact confirmation/approval action; role names alone are not accepted without provider-specific mapping.

## 6. OWNER_CONFIRMATION field contract

Required fields:
- confirmation_id;
- identity_attestation_ref;
- provider authority evidence refs;
- exact resource list, each containing provider, account/org/workspace/project ID, resource type and immutable resource ID;
- environment_intent (DEVELOPMENT, STAGING, PRODUCTION or OTHER with bounded description);
- resource purpose/selection statement ID;
- confirmation scope;
- confirmed_at and expires_at/revalidation policy;
- nonce_id and nonce verification result;
- content_digest/signature.

Conditional rules:
- every resource in the confirmation must have a provider and immutable ID;
- resource display name is optional and descriptive only;
- owner may confirm target intent even if provider state is not yet inspected, but that is recorded as intent, not provider truth;
- if provider identity evidence conflicts with the owner-supplied ID, confirmation is invalid for that resource;
- a resource rename does not invalidate the binding if immutable ID remains stable;
- resource transfer/account move or changed provider identity requires re-confirmation;
- confirmation never grants API permission or action authority.

## 7. EVIDENCE_SCOPE_APPROVAL field contract

Required fields:
- scope_approval_id;
- identity_attestation_ref;
- owner_confirmation_refs;
- acquisition_plan_id/version/digest;
- exact provider/resource allowlist;
- endpoint/method allowlist;
- field allowlist and projection schema versions;
- permission profile expected for each provider;
- permitted evidence classes/record types;
- explicit prohibited fields/data/actions;
- pagination/retry/resource budgets;
- maximum collection interval;
- allowed export types and trusted export channel;
- start_not_before and expires_at;
- nonce_id, approval event ID and signature.

Mandatory no-go fields:
- secret values, secret-file contents, access tokens and private keys;
- application/student/lesson/assessment rows;
- database writes/migrations/functions that mutate state;
- GitHub branch/ruleset/PR/merge/workflow-dispatch writes;
- Render service/config/environment/deploy/rollback writes;
- Supabase project/config/migration/database writes;
- no broad Supabase read-only role that can read all tables and bypass RLS.

The scope approval may authorize metadata-only catalog/security queries only when an exact least-privilege role and query set have been approved. If a safe role cannot provide required visibility, the evidence remains PARTIAL.

Scope approval is invalid if:
- a target resource is absent from the allowlist;
- an endpoint/method is absent from the allowlist;
- a requested field is prohibited;
- the actual credential permissions exceed the approved profile;
- the plan digest changes;
- the validity window expires;
- the nonce has already been consumed or replayed.

If a provider endpoint returns sensitive fields unexpectedly, the collector must discard them before logging/hash/error handling and the scope policy may require aborting the run.

## 8. OWNER_APPROVAL field contract

Required fields:
- owner_approval_id;
- identity_attestation_ref;
- owner_confirmation_refs;
- evidence_package_id and exact package digest;
- action_plan_id/version/digest;
- exact target resource IDs;
- exact operation IDs and parameter digest;
- allowed_effects and prohibited_effects;
- preconditions and postconditions;
- risk class and action window;
- idempotency/reconciliation strategy;
- recovery_plan_digest;
- approval_not_before and expires_at;
- one_time_use policy;
- nonce_id and approval event ID;
- signature/trust receipt.

Invariants:
- approval binds to both package digest and action plan digest;
- approval is invalid if target IDs, operation IDs, parameters or recovery plan change;
- no wildcard targets or broad operation classes;
- action approval cannot authorize a missing G2 evidence scope;
- approval cannot waive G3/G4/G5/G6/G9/G11 prerequisites;
- approval is rechecked for expiry/revocation at G13 and immediately before G14;
- approval does not assert successful execution or postcondition satisfaction.

## 9. Revocation, expiry, consumption and supersession state machine

Authority artifacts are immutable. State changes are append-only events.

Proposed status projection:
- PENDING_VERIFICATION;
- ACTIVE;
- EXPIRED;
- REVOKED;
- CONSUMED;
- SUPERSEDED;
- INVALIDATED;
- NOT_EVALUATED.

Events:
- ISSUED;
- IDENTITY_REVOKED;
- PROVIDER_AUTHORITY_CHANGED;
- RESOURCE_TRANSFERRED;
- SCOPE_CHANGED;
- EXPIRED;
- ACTION_STARTED;
- ACTION_OUTCOME_UNKNOWN;
- ACTION_COMPLETED;
- CONSUMED;
- SUPERSEDED.

Rules:
- EXPIRED is computed from issued/expires times and trusted clock; no mutable status rewrite.
- REVOKED requires a revocation event from an authorized issuer or trusted provider/identity source.
- CONSUMED is recorded when a one-time action authorization is bound to a provider operation attempt, not only after success.
- ACTION_OUTCOME_UNKNOWN consumes the one-time approval; reconcile provider state rather than replaying.
- SUPERSEDED means a new artifact replaces the old one for future use; historical artifact remains verifiable.
- INVALIDATED is derived when a dependency changes (resource ID, action plan digest, scope plan digest, authority role, trust root).
- Revocation events themselves require issuer identity, authority domain, target artifact digest, event time, reason code, nonce and signature.

## 10. Anti-replay and idempotency contract

- Nonce values must be generated with a cryptographically secure random source and have a minimum entropy policy defined by the implementation security review.
- The verifier stores/compares nonce digests in a bounded replay registry; raw nonce values are not written to logs.
- Each interactive approval has a unique event ID and subject digest.
- The same nonce/event ID cannot authorize two distinct artifacts or action attempts.
- Approval payload includes a not-before and expiry window.
- An action idempotency key is distinct from the approval nonce; never reuse one as the other.
- Provider idempotency guarantees are endpoint-specific and must be documented; if absent, use before/after reconciliation and do not blindly retry.
- A timeout after a mutation request produces ACTION_OUTCOME_UNKNOWN, not failure/no-effect.
- A one-time approval is consumed when the operation may have reached the provider, even if the response was lost.
- Reconciliation must use a new read-only receipt and may not replay the old authorization.

## 11. DSSE/JWT trust boundaries

### 11.1 DSSE payload

- Sign exact serialized authority artifact bytes and a specific payload type that identifies both encoding and schema family/version.
- PAE authenticates payload type and payload bytes.
- keyid is an unauthenticated hint and cannot make identity/authorization decisions.
- Verify payload bytes before accepting transformed/normalized content.
- Signature algorithm and trust roots remain unselected until security review; use a strict allowlist and cryptographic agility policy.

### 11.2 OIDC/JWT identity token

- Verify issuer, subject, audience, expiration, issued-at, nonce and signature according to selected OIDC profile.
- Pin expected issuer and relying-party client ID; do not fetch arbitrary key URLs from untrusted token claims.
- Restrict algorithms and bind each key to exactly one permitted algorithm.
- Reject unsigned tokens, algorithm NONE, algorithm confusion, cross-issuer keys, untrusted extra audiences, stale auth_time where required and nonce replay.
- OIDC identity proof and DSSE artifact signature are separate checks; neither substitutes for provider role evidence.

## 12. Artifact-to-schema crosswalk

| Artifact | Required common envelope | Specific schema additions | State events |
|---|---|---|---|
| OWNER_IDENTITY_ATTESTATION | issuer, authority domain, subject, issued/expiry, digest, signature | identity provider, subject, audience, auth_time, nonce, assurance, session proof | revoke/expire/supersede |
| OWNER_CONFIRMATION | issuer, authority domain, subject, issued/expiry, digest, signature | provider resource list, provider authority refs, environment intent, confirmation statement | revoke/expire/invalidate |
| EVIDENCE_SCOPE_APPROVAL | issuer, authority domain, subject, issued/expiry, digest, signature | plan digest, resource/endpoint/field allowlists, budgets, prohibited actions/data | expire/revoke/consume/invalidate |
| OWNER_APPROVAL | issuer, authority domain, subject, issued/expiry, digest, signature | package/action digests, targets, operation allowlist, pre/postconditions, recovery digest | expire/revoke/consume/supersede |
| AUTHORITY_REVOCATION | issuer, authority domain, subject, issued_at, digest, signature | target artifact digest, reason, revocation source, effective time | append-only revocation |
| AUTHORITY_CONSUMPTION | issuer/system identity, subject, issued_at, digest, signature | approval digest, operation attempt ID, outcome state, consumed_at | append-only consumption |

## 13. Proposed findings

- TRU001 — identity issuer not pinned/trusted.
- TRU002 — issuer/subject/audience mismatch.
- TRU003 — authentication event expired or auth_time too old.
- TRU004 — nonce mismatch or replay.
- TRU005 — JWT algorithm not allowlisted or key/algorithm binding invalid.
- TRU006 — provider authority not established for exact resource.
- TRU007 — authority domain inferred across providers.
- TRU008 — OWNER_CONFIRMATION uses display name without immutable ID.
- TRU009 — EVIDENCE_SCOPE_APPROVAL plan/target/field digest mismatch.
- TRU010 — prohibited field/operation included in scope.
- TRU011 — OWNER_APPROVAL package/action/target digest mismatch.
- TRU012 — expired/revoked/consumed approval reused.
- TRU013 — action outcome unknown but approval replayed.
- TRU014 — revocation event lacks trusted issuer or target digest.
- TRU015 — DSSE keyid treated as authenticated identity.
- TRU016 — raw identity/access token or nonce written to evidence/log.
- TRU017 — action approval used as evidence scope approval or vice versa.
- TRU018 — mutable artifact state overwritten instead of append-only event.

## 14. Acceptance tests

Future tests only; no tests or fixtures created.

- valid OIDC identity token with correct issuer/subject/audience/signature/nonce/expiry accepted;
- wrong issuer, wrong audience, extra untrusted audience, expired token, stale auth_time and nonce replay rejected;
- NONE/unsupported JWT algorithm and key-algorithm mismatch rejected;
- provider principal authenticated but lacks workspace/project role cannot confirm that provider resource;
- same display name with different immutable IDs rejected;
- scope approval cannot include secret values, application rows or mutation endpoints;
- plan/field/endpoint/target change invalidates scope approval;
- action approval cannot exist before action plan/package digests are frozen;
- reviewer attestation cannot satisfy owner approval;
- expiry/revocation checked at G13 and G14;
- action timeout after possible provider acceptance consumes one-time approval and enters UNKNOWN reconciliation;
- replayed action approval rejected;
- revocation/consumption events do not mutate the original artifact;
- DSSE signature valid but signer unauthorized is rejected for authority use;
- no raw JWT, API token, session cookie, private key or nonce is present in stored evidence.

## 15. Open decisions and blockers

1. Select identity provider/channel and supported authentication assurance profile.
2. Confirm whether OIDC ID Token is actually available; otherwise define provider-native principal verification.
3. Select signature algorithm, key storage, trust root, rotation and revocation service.
4. Define nonce entropy, replay registry retention and one-time action consumption semantics.
5. Define exact provider role mapping for repository/org, Render workspace and Supabase project.
6. Define owner confirmation expiry/revalidation rules for resource transfer/rename.
7. Define evidence scope maximum lifetime and renewal policy.
8. Decide whether authority artifacts use separate schemas or tagged subtypes in the common ControlArtifact union.
9. Reconcile TRU001–TRU018 with the global finding registry.
10. Owner approval remains pending; this document does not request or record approval.

## 16. Current state and change boundary

- Documentation-only authority artifact field contract.
- No identity provider configured, account authenticated, key generated, trust root installed or approval issued.
- No schema file, verifier, signer, nonce store, revocation service, code, dependency, test, fixture or workflow created.
- No GitHub, Render or Supabase resource, credential, database role, environment value, secret or application row accessed.
- No source, branch, PR, merge, database or deployment changed.
- D-01 remains NOT DESIGN-FROZEN; G1-A remains PENDING OWNER APPROVAL and NOT READY FOR IMPLEMENTATION.

## 17. Research references

- OpenID Connect Core 1.0 — issuer, subject, audience, expiration and ID Token validation: https://openid.net/specs/openid-connect-core-1_0.html
- RFC 8725 — JWT Best Current Practices, algorithm/issuer/subject validation and substitution defenses: https://www.rfc-editor.org/rfc/rfc8725.html
- RFC 9700 — OAuth 2.0 Security Best Current Practice, least privilege and audience-restricted tokens: https://www.rfc-editor.org/rfc/rfc9700.html
- DSSE Protocol v1.0.2 — PAE, exact payload bytes/type and unauthenticated keyid: https://github.com/secure-systems-lab/dsse/blob/master/protocol.md
- D-01 Batch 560 authority separation protocol: architecture/565-d01-g1a-owner-identity-resource-confirmation-scope-approval-action-approval-separation-batch560.md

## 18. Next batch

**Batch 562 — D-01 G1-A Provider Authority Evidence Mapping and Least-Privilege Role Proof Matrix.**

- Define GitHub, Render and Supabase provider-specific authority/role evidence adapters.
- Map immutable principals, account/resource IDs, role inheritance and effective permissions.
- Specify safe permission proof without requesting write/admin or secret-value access.
- Define visibility gaps, owner-sanitized authority receipts and claim/gate effects.
- Documentation-only; no provider access, credentials, identity setup or implementation changes.
