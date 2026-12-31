# D-01 G1-A Common EvidenceRecord and ControlArtifact Field-Level Contract, Requiredness and Conditional Invariants — Batch 554

**Document ID:** MINDLOOM-ARCH-559  
**Research batch:** 554  
**Status:** IN_RESEARCH / DRAFT — field-level contract proposal; no schema files created  
**Frozen application baseline:** main = 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Parent:** Documents 535–558  
**Current state:** D-01 NOT DESIGN-FROZEN; G1-A PENDING OWNER APPROVAL; NOT READY FOR IMPLEMENTATION

---

## 1. Executive result

Batch 553 separated provider observations (EvidenceRecord) from authority, review and operation records (ControlArtifact). This batch defines a field-level contract proposal for the common envelope and control-artifact families.

The central design rule is that **field presence, evidence status, authority and truth are separate dimensions**:
- a field being present does not prove its value is authoritative;
- a provider returning no value is not equivalent to an empty value;
- a valid signature proves integrity and signer control under a trust policy, not factual truth;
- a reviewer attestation is not owner approval;
- a successful action receipt is not proof that the desired application state persisted;
- null, absent, empty, false, zero and NOT_RETURNED must remain distinguishable.

This is a design proposal for review, not a frozen contract. Exact enums, bounds, timestamp policy, schema IDs and authority registry still require owner and independent security review.

## 2. Normative vocabulary and status separation

In this draft:
- MUST means a proposed hard contract requirement.
- SHOULD means a recommended default with a documented exception.
- OPEN means a decision remains unresolved and cannot be silently implemented.

Three separate state dimensions are required.

### 2.1 Record acquisition status (proposed enum)

| Value | Meaning | Evidence interpretation |
|---|---|---|
| COMPLETE | All fields required for this record's declared acquisition scope were obtained | Does not mean the whole package is complete or the claim is true |
| PARTIAL | Some scoped fields/pages/objects were obtained, but known gaps remain | Cannot satisfy a complete-coverage claim |
| NOT_EVALUATED | No acquisition or validation was performed for this record | Must not be represented as an empty result |
| NOT_RETURNED | Provider/API did not return a requested field/object | Does not prove non-existence |
| NOT_VISIBLE | Authenticated permission/endpoint cannot expose requested information | Visibility limitation |
| REDACTED | Value intentionally withheld under approved policy | Must retain field name, reason class and redaction receipt |
| CONFLICT | Observations disagree for the same resource/snapshot claim | Preserve conflicts; do not choose silently |
| STALE | Observation exceeded freshness rule or anchor changed | Historical evidence only |
| FAILED | Acquisition or validation failed with classified failure | Retain safe failure metadata only |

OPEN: confirm whether NOT_RETURNED and NOT_VISIBLE are record-level statuses or field-level availability states. Preferred design: record status describes the whole acquisition; each field's availability uses a separate typed observation wrapper. Do not overload null for either.

### 2.2 Claim evaluation status

Proposed values: SUPPORTED, PARTIALLY_SUPPORTED, CONTRADICTED, NOT_EVALUATED, STALE, REJECTED.

A claim can be partially supported by complete records; a complete record can be irrelevant to a particular claim. Record status must never be copied mechanically into claim status.

### 2.3 Package decision

Proposed values: COMPLETE, PARTIAL, REJECTED.

COMPLETE requires all mandatory claims supported, no unresolved critical contradiction, complete expected-source coverage, valid provenance, valid trust/authority and accepted redaction. No single EvidenceRecord or ControlArtifact may self-assert package completion.

## 3. Common scalar types and bounds

The following are proposed schema-level limits. They are conservative starting bounds, not measured provider limits. They must be tested against sanitized owner-approved exports before freeze.

| Type | Proposed constraint | Notes |
|---|---|---|
| EvidenceId / ArtifactId / ClaimId / FindingId / PackageId / RunId | ASCII identifier, 1–128 chars | Distinct namespaces; opaque and stable within package |
| SchemaId | Absolute URI, max 512 chars | Must match pinned local schema registry; no runtime network fetch |
| SchemaVersion | major.minor.patch, max 32 chars | Exact semantic version syntax; no coercion |
| Provider resource ID | 1–256 chars unless provider contract has narrower bound | Preserve provider-native case |
| Git commit/tree/blob object ID | Algorithm-tagged exact format | Git object ID distinct from package SHA-256 |
| Digest | sha256: + 64 lowercase hex chars | Other algorithms require explicit registry entry |
| RFC3339 timestamp | Bounded 35 chars in initial profile | Explicit UTC offset required; normalized field emits Z |
| Short display name | 1–256 UTF-8 bytes after normalization policy | Descriptive only, never primary identity |
| URI | Max 2048 chars | Scheme/host allowlist by field context |
| Enum | Exact registered ASCII token | Unknown critical values reject |
| Limitations[] | Max 128 entries; each 1–1024 chars | No secret or learner data |
| provenance_refs[] | Max 256 IDs | Unique within one record |
| claims[] | Max 128 claim IDs | Unique; all resolve in pinned registry |
| Extension entries | Max 32 namespaces | Separate extension policy; unknown critical extension rejects |

All limits require byte-level enforcement before parsing, plus schema-level item/string bounds. JSON Schema maxLength is not a substitute for raw UTF-8 byte limits.

Do not use floating-point numbers for identifiers, timestamps, counters, version values or byte sizes. Use bounded non-negative JSON integers only where the range is explicit; otherwise serialize provider-native large IDs as strings.

## 4. Timestamp contract

### 4.1 Timestamp fields

| Field | Requiredness | Semantics |
|---|---|---|
| observed_at | Required for COMPLETE observations; conditional for PARTIAL | When verifier/provider snapshot was observed |
| provider_timestamp_raw | Optional | Exact provider-returned timestamp text, unchanged |
| provider_event_at | Conditional | Provider event instant, only where source exposes it |
| created_at | Conditional | Provider resource creation time; not acquisition time |
| updated_at | Conditional | Provider resource update time |
| started_at / completed_at | Conditional pair | Operation/deployment lifecycle instants |
| issued_at | Required for every ControlArtifact | When issuer created artifact |
| expires_at | Conditional for approvals/temporary authority | Exclusive expiry instant |
| reviewed_at / approved_at | Required for corresponding artifact types | Event time, not verifier execution time |
| verifier_started_at / verifier_completed_at | Execution receipt only | Verifier process interval |

Never use created_at as a substitute for observed_at. Never infer completed_at from a terminal status if the provider did not expose a timestamp.

### 4.2 Normalized representation

- Normalized event fields use strict RFC 3339 timestamps with explicit UTC offset.
- Producer SHOULD emit UTC with uppercase Z and a fixed fractional precision policy (OPEN: zero or three fractional digits).
- Preserve provider's original timestamp string in provider_timestamp_raw where available.
- Normalize only after parsing the original timestamp and recording the conversion rule.
- Timezone-free local datetime is invalid.
- Leap-second handling is OPEN. RFC 3339 defines a :60 leap-second form, but many runtimes cannot represent it consistently. Until a tested leap-second-aware parser is selected, reject :60 with a specific finding rather than silently normalize or clamp it.
- Do not store local timezone names as if they were offsets.

### 4.3 Temporal conditional invariants

- COMPLETE observation ⇒ observed_at present.
- PARTIAL observation ⇒ observed_at present if any provider observation was captured; otherwise use NOT_EVALUATED/FAILED without inventing a timestamp.
- NOT_EVALUATED ⇒ no provider observed_at.
- started_at present ⇒ completed_at may be absent only while status is non-terminal or provider did not expose completion.
- completed_at present ⇒ started_at SHOULD be present; otherwise add a limitation.
- expires_at present ⇒ expires_at strictly later than issued_at.
- approved_at present ⇒ approval artifact has issuer authority and exact subject digest.
- Provider timestamp future beyond allowed clock uncertainty ⇒ temporal finding, not automatic rewrite.
- Compare timestamps from different providers only after parsing to instants and accounting for clock uncertainty.

## 5. EvidenceRecord common envelope

### 5.1 Field-level contract

| Field | Type | Requiredness | Constraints / conditional rule |
|---|---|---|---|
| evidence_id | EvidenceId | Always | Unique within package; immutable once referenced |
| schema_id and schema_version | SchemaId / SchemaVersion | Always | Exact immutable local schema ID and registry version |
| record_type | Finite enum | Always | One of Batch 553 provider record types |
| evidence_class | E0–E6 enum | Always | Must match evidence method/authority; cannot be self-promoted |
| status | Acquisition enum | Always | Record status; package state is separate |
| provider | Finite enum | Always | GITHUB, RENDER, SUPABASE, LOCAL_VERIFIER or LINKAGE as applicable |
| resource | Tagged union | Always | Discriminator agrees with provider and record_type |
| observed_at | Timestamp | Conditional | Required for COMPLETE and captured PARTIAL observations |
| method | Object | Always | Exact acquisition method, API/tool version and scope |
| revision | Object | Conditional | Git/provider snapshot anchor; required where record_type needs it |
| claims | ClaimId[] | Always | May be empty only if diagnostic-only evidence is explicitly permitted |
| limitations | String[] | Always | Empty means none known; visibility gaps must be explicit |
| redaction | Object | Always | NONE or approved redaction state with receipt reference |
| provenance_refs | Typed EvidenceId/ArtifactId refs[] | Always | Empty only for root source evidence; nonempty refs must resolve |
| record_digest | Digest | Finalized package | Computed over sanitized record body with record_digest omitted |

### 5.2 method object

Proposed fields:
- method_id: stable registered method identifier, required.
- method_kind: PROVIDER_API, GIT_OBJECT, OWNER_EXPORT, LOCAL_SCAN, DATABASE_CATALOG_QUERY, MANUAL_REVIEW or VERIFIER_DERIVED, required.
- tool_name and tool_version: required for automated acquisition; exact pinned version where available.
- api_version: required when provider exposes/version-controls API behavior; otherwise absent with limitation.
- permission_profile_ref: required when visibility depends on credentials/permissions; reference only, never token material.
- query_set_id and query_digest: required for database catalog/security query evidence.
- scope: exact resource IDs, fields and pagination window acquired; required.
- pagination: required for paginated inventories; includes pages_expected/pages_seen, terminal_cursor_seen and completeness.
- request_id/correlation_id: optional provider-safe IDs; exclude authorization headers and secret-bearing request bodies.

method MUST NOT contain credentials, access tokens, private URLs with embedded credentials, raw SQL result rows, learner records or unrestricted logs.

### 5.3 revision object

Use a tagged union:
- Git source: commit SHA, tree SHA, path, Git blob object ID and raw SHA-256.
- Provider resource: immutable provider resource ID, provider revision/update token if exposed, observed interval and anchor stability.
- Database catalog: project ref, database identity, schema fingerprint, query-set digest and migration history snapshot.
- Verifier-derived: parent evidence IDs, verifier build digest and ruleset version.

A Git blob SHA-1 is a Git object identifier, not a substitute for package SHA-256. A Supabase migration history version/timestamp is not a remote SQL checksum. Do not synthesize fields absent from provider contracts.

## 6. Availability wrapper: missing vs empty vs redacted

For fields where absence is meaningful, use a typed observation wrapper rather than overloading null.

Proposed shape:
- availability: PRESENT, EMPTY, NOT_RETURNED, NOT_VISIBLE, NOT_APPLICABLE, REDACTED or NOT_EVALUATED.
- value: present only for PRESENT/EMPTY where the value type permits empty.
- reason_code: required for NOT_RETURNED/NOT_VISIBLE/NOT_APPLICABLE/REDACTED/NOT_EVALUATED.
- redaction_ref: required for REDACTED.
- source_field: exact provider/API field name.

Invariants:
- PRESENT requires a value; EMPTY requires a value whose collection/string cardinality is zero.
- NOT_RETURNED and NOT_VISIBLE must not include value.
- REDACTED must not include original value, value hash, preview or reversible encoding.
- NOT_APPLICABLE requires a registered reason code.
- NOT_EVALUATED means no observation was attempted; it is not a negative result.
- null is prohibited unless the field schema explicitly gives it a semantic meaning.

OPEN: wrapper overhead versus per-record field-state maps. Preferred: apply wrappers only to fields whose absence/visibility materially affects a claim; ordinary optional descriptive fields may be absent with a limitations entry.

## 7. Redaction object

Required fields:
- state: NONE, REDACTED, REDACTION_FAILED or NOT_SCANNED.
- policy_id and policy_version.
- scanner_id and scanner_version when scanning was performed.
- redaction_receipt_ref when state is REDACTED.
- sanitized_artifact_digest when artifact transformation occurred.
- source_artifact_digest only when the source contains no secret, low-entropy sensitive value or prohibited data; otherwise use a non-secret source_event_ref and do not hash the raw source.
- finding_summary: counts by detector class only; never include matched values or snippets.
- manual_review: NOT_REQUIRED, PENDING, PASSED or FAILED, plus reviewer receipt when required.

Rules:
- REDACTION_FAILED or NOT_SCANNED blocks package COMPLETE when redaction is mandatory.
- Never hash or log secret values as a substitute for redaction.
- Do not persist a digest of a raw secret-bearing source artifact; a whole-file digest can become a low-entropy guessing oracle when the artifact is small or predictable. Use a source event/reference and digest only the sanitized projection.
- Do not include low-entropy secret hashes, raw matched snippets, student names, emails, phones or lesson/assessment rows.
- Render environment evidence contains only key names, presence and secret boolean; no values/value hashes.
- Supabase catalog/security evidence contains metadata only; no application rows.

## 8. ControlArtifact common envelope

### 8.1 Common fields

| Field | Type | Requiredness | Constraints |
|---|---|---|---|
| artifact_id | ArtifactId | Always | Unique artifact namespace; immutable |
| schema_id / schema_version | SchemaId / SchemaVersion | Always | Exact pinned local schema |
| artifact_type | Finite enum | Always | One of Batch 553 types |
| issuer | Identity object | Always | Stable issuer identity; not a free-form display name |
| authority_domain | Registered enum/URI | Always | Scope of authority; matches artifact type |
| issued_at | Timestamp | Always | RFC 3339 explicit offset; UTC normalized |
| subject | Tagged union | Always | Exact package, evidence, claim, action or operation digest |
| content_digest | Digest | Finalized artifact | Self-excluding digest boundary |
| provenance_refs | Typed refs[] | Always | Issuance evidence/parent artifact refs |
| signature_refs | Envelope refs[] | Conditional | Required for authority-bearing artifacts under trust policy |
| expires_at | Timestamp | Conditional | Required for time-bounded approvals/temporary grants |
| status | Lifecycle enum | Always | Draft/issued/expired/revoked/consumed as type permits; exact enum OPEN |

issuer contains issuer_id, issuer_kind, organization/owner scope and key_id or authenticated account reference where applicable. key_id is an unauthenticated lookup hint until cryptographically verified; it does not itself prove identity or authorization.

subject MUST bind to an exact immutable digest and scope. Display names, branch names, service names and mutable URLs are insufficient approval/action subjects.

### 8.2 Signature and authority invariants

- DSSE signs exact serialized payload bytes and payload type through PAE; keyid is an unauthenticated hint and must not be trusted as identity by itself.
- Verify signature over original payload bytes before accepting any parse/normalization transformation as signed content.
- Valid signature, verified identity, authorized role, valid approval scope and factual support are separate checks.
- OWNER_APPROVAL requires owner authority; reviewer authority cannot substitute.
- REVIEWER_ATTESTATION requires reviewer identity, independence evidence and exact package digest.
- VERIFIER_RECEIPT identifies verifier build/ruleset, inputs and outputs; it cannot self-authorize the verifier's trust root.
- Signature algorithm, key type, trust root, revocation and rotation remain OPEN; no algorithm is selected by this field contract.

## 9. Artifact-specific conditional contract

### 9.1 OWNER_CONFIRMATION
Required: exact resource identity (provider + immutable resource ID); authorized confirmer identity; confirmation scope and statement ID; evidence package/run digest; confirmation time and expiry/revalidation rule; authentication/authority proof reference.

It confirms the intended target or supplied fact. It does not authorize mutation unless a separate OWNER_APPROVAL grants that action.

### 9.2 OWNER_APPROVAL
Required: approver identity and authority domain; exact action-plan digest and target resource IDs; allowed operation set; explicit prohibited operations; issued_at and expires_at; one-time/bounded-use policy; signature reference and trust result; approval nonce/unique event ID.

Invariants:
- no wildcard target or unrestricted action;
- approval invalid if action-plan digest changes;
- expired/revoked/consumed approval cannot be reused;
- approval cannot authorize actions outside its stated scope;
- approval does not imply action succeeded.

### 9.3 REVIEWER_ATTESTATION
Required: reviewer identity; independence declaration and conflict-of-interest status; exact package digest and review scope; reviewed claim/finding IDs; decision and rationale code; reviewed_at; reviewer authorization proof.

Reviewer acceptance is not owner approval, production release or factual certainty.

### 9.4 VERIFIER_RECEIPT
Required: verifier_id and build digest; schema bundle digest; policy/ruleset digest; input package digest; stage receipts/outcomes; toolchain/runtime identity; start/completion timestamps; resource budget and measured usage where available; findings digest and final package decision.

A receipt distinguishes execution failure from evidence rejection. No secret values or environment dumps.

### 9.5 ACTION_PLAN
Required: exact action ID and plan version; target resource IDs; requested operation and parameters digest; expected preconditions/postconditions; risk classification; idempotency strategy; rollback/recovery plan; cancellation/timeout behavior; required approval scope and expiry; no-go conditions.

A plan is not authorization and not evidence of execution.

### 9.6 PREFLIGHT_RECEIPT
Required: exact action-plan digest; target identity reverified; current-state/before anchors; permission/role check; approval validity check; dependency/maintenance-window check if relevant; backup/recovery readiness if applicable; dry-run/no-op result where available; preflight timestamp and expiry.

Any target drift or plan change invalidates the receipt.

### 9.7 ACTION_RECEIPT
Required: action-plan and approval digests; exact provider operation ID; target immutable resource ID; request/idempotency key reference (not secret); before-state anchor; operation status; after-state anchor or explicit NOT_RETURNED/NOT_VISIBLE; started/completed timestamps where exposed; safe provider response code/class; retry/duplicate status; verifier follow-up reference.

A provider accepted/queued response is not proof of completed state. Postcondition verification is a separate evidence record or verifier receipt.

### 9.8 RECOVERY_RECEIPT
Required: failed action receipt reference; recovery plan digest; exact target resource; recovery operation ID; before/after anchors; recovery status and timestamp; residual risk/unresolved findings; independent post-recovery verification reference.

Recovery success cannot be asserted without a verified after-state.

### 9.9 REDACTION_RECEIPT
Required: source artifact digest; sanitized artifact digest; policy/scanner versions; detector class counts; quarantine/review states; reviewer reference if required; no matched secret values or snippets.

### 9.10 EXPORT_ATTESTATION
Required: exporter identity and authority; exact export scope/resource IDs; export method/version; source snapshot anchor; completeness/pagination declaration; redaction policy and receipt; exported artifact digest; exported_at; known visibility limitations.

An export attestation establishes what was exported, by whom, from which scope and under what process. It does not independently prove provider truth.

## 10. Provider/resource matching invariants

| Record type | Required provider | Required resource identity |
|---|---|---|
| REPOSITORY / GITHUB_POLICY / GITHUB_CI | GITHUB | repository_id + canonical full_name; CI additionally workflow/run/job IDs |
| RENDER_WORKSPACE | RENDER | workspace_id |
| RENDER_SERVICE | RENDER | workspace_id + service_id |
| RENDER_DEPLOY | RENDER | workspace_id + service_id + deploy_id |
| RENDER_ENV_NAMES | RENDER | service_id + direct/group source identity |
| SUPABASE_PROJECT | SUPABASE | project_ref |
| SUPABASE_MIGRATIONS / CATALOG / SECURITY | SUPABASE | project_ref + environment/database identity |
| LINKAGE | LINKAGE | source and target EvidenceIds plus exact relationship proof |

Provider must agree with record_type. Display name cannot replace immutable ID. Resource IDs are not assumed globally unique across providers.

## 11. JSON Schema mapping and semantic validation boundary

Use Draft 2020-12 structural keywords for:
- type, required, enum, const;
- minLength/maxLength, minItems/maxItems;
- pattern and numeric bounds;
- tagged oneOf;
- dependentRequired, dependentSchemas and if/then/else;
- local $ref;
- unevaluatedProperties=false at the final composition boundary.

Do not encode cross-record uniqueness, digest self-exclusion, signer authorization, freshness windows, provider anchor coherence or claim entailment as JSON Schema. Those belong in explicit named semantic validators with stable finding codes.

Critical implementation details:
- format is not guaranteed to assert validity unless the selected validator is configured accordingly; critical timestamps/digests require explicit tested validation.
- Duplicate JSON keys must be rejected by the byte parser before schema validation.
- No remote $ref resolution.
- Unknown critical extensions reject; optional extensions require explicit namespace and compatibility policy.

## 12. Claim and gate traceability

| Claim/gate area | Required common fields | Required specialized artifact/evidence |
|---|---|---|
| Source identity | resource, revision, method, observed_at, digest | REPOSITORY + Git blob/tree anchors |
| Branch policy | provider/resource, method, status, limitations | GITHUB_POLICY + visibility evidence |
| CI result | workflow/run/job, head SHA, timestamps, conclusion | GITHUB_CI + verifier receipt |
| Render live state | workspace/service/deploy IDs, status, observed_at | RENDER_WORKSPACE/SERVICE/DEPLOY |
| Environment inventory | source kind, key names, present/secret flags, no values | RENDER_ENV_NAMES + redaction receipt |
| Supabase migrations | project_ref, source migration digests, provider version/time history | SUPABASE_MIGRATIONS |
| Supabase schema/security | project/database identity, query-set digest, visibility, schema fingerprint | CATALOG/SECURITY |
| Cross-provider linkage | both endpoint IDs, exact shared identifier, proof method, interval | LINKAGE + verifier receipt |
| Owner-selected target | exact immutable resource ID and scope | OWNER_CONFIRMATION |
| Privileged mutation | plan/action/target/expiry/allowed operations | OWNER_APPROVAL + PREFLIGHT + ACTION_RECEIPT |
| Recovery | failed action, recovery plan, before/after anchors | RECOVERY_RECEIPT |
| Evidence package acceptance | referenced records/artifacts, claims, redaction, trust | VERIFIER_RECEIPT + REVIEWER_ATTESTATION + OWNER_APPROVAL where applicable |

No claim is satisfied by field presence alone. Claim registry must state evidence class, required methods, accepted record types, freshness and contradiction policy.

## 13. Required field-level test matrix

These are future contract tests, not tests created in this batch.

| Area | Positive cases | Negative/adversarial cases |
|---|---|---|
| Status/requiredness | complete observation with timestamp; not-evaluated without timestamp | complete without observed_at; NOT_EVALUATED with fabricated observed_at |
| Availability | present value; empty list | NOT_VISIBLE with empty list; REDACTED with value/hash |
| Timestamp | UTC Z; valid numeric offset; provider raw string preserved | timezone-free; invalid date; offset overflow; unsupported leap second |
| Resource | correct provider/discriminator/IDs | RENDER record with GitHub resource; name-only identity |
| Digest | exact sha256 notation | uppercase/malformed digest; Git SHA-1 used as package SHA-256 |
| Redaction | sanitized receipt with source/sanitized digests | secret snippet in findings; value hash; missing receipt |
| OWNER_APPROVAL | exact plan digest, target and operation scope | wildcard target; expired/revoked/reused approval; changed plan |
| REVIEWER_ATTESTATION | independent reviewer and exact package digest | reviewer treated as owner; digest mismatch |
| ACTION_RECEIPT | completed operation with before/after anchors | queued response claimed as success; no postcondition verification |
| RECOVERY_RECEIPT | verified restored after-state | recovery claimed successful with no after anchor |
| EXPORT_ATTESTATION | exact scope, completeness and redaction receipt | missing pagination terminal state; untrusted exporter |
| Manifest references | all IDs resolve in correct namespace | evidence/artifact namespace collision; dangling reference |

Every test must assert exact finding code and whether package becomes COMPLETE, PARTIAL or REJECTED. Fixtures use synthetic non-secret values and must not masquerade as real provider evidence.

## 14. Proposed finding families

Proposed stable finding codes, to be reconciled with the existing global registry:
- CTR001 — required field absent for record status.
- CTR002 — forbidden field present for availability state.
- CTR003 — provider/resource discriminator mismatch.
- CTR004 — timestamp semantic/offset invalid.
- CTR005 — timestamp ordering or expiry invariant violated.
- CTR006 — digest syntax or digest boundary invalid.
- CTR007 — redaction state/receipt mismatch.
- CTR008 — evidence/artifact namespace or reference mismatch.
- CTR009 — signature valid but issuer identity/authority not established.
- CTR010 — owner approval scope/digest/expiry invalid.
- CTR011 — reviewer attestation presented as owner approval.
- CTR012 — action receipt lacks verified postcondition.
- CTR013 — recovery receipt lacks verified after-state.
- CTR014 — export completeness/pagination claim unsupported.
- CTR015 — unsupported enum/schema version/critical extension.

## 15. Open decisions and freeze blockers

1. Confirm acquisition status enum and whether field availability wrappers are used selectively.
2. Confirm exact provider/method/resource enums and API version semantics.
3. Confirm string/array/byte limits against actual sanitized exports.
4. Confirm UTC normalization and fractional precision.
5. Decide leap-second support or explicit rejection profile.
6. Decide whether claims[] may be empty for diagnostic-only records.
7. Freeze redaction detector registry, policy versions and reviewer gates.
8. Define issuer identity binding and authority registry.
9. Define signature algorithm, trust root, revocation and key rotation.
10. Define lifecycle enums for each ControlArtifact type.
11. Define exact digest domain prefixes and self-exclusion rules.
12. Reconcile CTR codes with the existing finding registry.
13. Obtain owner approval for G1-A scope and authority boundary.
14. Obtain independent security review of final field contract.

Until these close, D-01 remains NOT DESIGN-FROZEN and G1-A remains NOT READY FOR IMPLEMENTATION.

## 16. Current state and change boundary

- This batch adds only a field-level design proposal.
- No JSON Schema files, Pydantic models, parser, canonicalizer, verifier, signer, scanner, tests, fixtures, dependency, lockfile or CI workflow created/changed.
- No provider export, credential, Render workspace, Supabase project/database or GitHub secret accessed.
- No application source, branch protection, workflow, PR, merge or deployment changed.
- The document does not grant implementation or production-action authority.

## 17. Research references

- RFC 3339 — timestamp syntax, explicit UTC relationship and numeric offsets: https://www.rfc-editor.org/rfc/rfc3339.html
- RFC 8785 — JSON Canonicalization Scheme and deterministic serialization for cryptographic use: https://www.rfc-editor.org/rfc/rfc8785.html
- JSON Schema Draft 2020-12 Core — conditional subschema application and validation semantics: https://json-schema.org/draft/2020-12/json-schema-core
- DSSE Protocol v1.0.2 — PAE signature binds payload type and exact serialized payload bytes; keyid is not authenticated: https://github.com/secure-systems-lab/dsse/blob/master/protocol.md
- DSSE Envelope v1.0.2 — recommended envelope structure: https://github.com/secure-systems-lab/dsse/blob/master/envelope.md

## 18. Next batch

**Batch 555 — D-01 G1-A Provider-Specific EvidenceRecord Field Contracts and Export-to-Schema Mapping.**

- Define GitHub repository/policy/CI fields and visibility semantics.
- Define Render workspace/service/deploy/environment-name contracts with strict no-secret-value guarantees.
- Define Supabase project/migration/catalog/security contracts with no application-row capture and no assumed remote SQL checksum.
- Map each provider field to exact API/export provenance, completeness and claim usage.
- Documentation-only; no schemas, exports, credentials, provider access or implementation changes.
