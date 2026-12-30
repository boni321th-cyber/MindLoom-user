# D-01 G1-A Provider Evidence Schema, Canonical Manifest and Integrity Verification Protocol — Batch 532

**Document ID:** MINDLOOM-ARCH-537  
**Research batch:** 532  
**Status:** IN_RESEARCH / DRAFT — evidence data-contract and integrity protocol; no schema files or verifier implementation created  
**Frozen application baseline:** `main` = `9fc8cbb210a758fcd88481487e007f64ad81f6ac`  
**Parent:** Documents 531–536  
**Current state:** G1-A PENDING OWNER APPROVAL; NOT READY FOR IMPLEMENTATION

---

## 1. Executive result

The evidence package requires a versioned machine-readable contract. A collection of screenshots, JSON responses and notes cannot be accepted as a coherent proof package unless every item has:
- a typed schema;
- a provider/resource identity;
- exact source revision or observation time;
- an evidence class and explicit claim boundary;
- redaction metadata;
- a cryptographic digest;
- a provenance edge to the package manifest.

This batch defines a layered format:
1. **EvidenceRecord:** one typed observation.
2. **ResourceSnapshot:** provider resource identity and revision.
3. **RelationshipEdge:** an independently supported cross-resource link.
4. **Finding:** unresolved, conflicting, stale or failed evidence.
5. **Manifest:** the canonical inventory of all records and package artifacts.
6. **Attestation envelope:** a detached signature over exact manifest bytes.

JSON Schema Draft 2020-12 is the structural contract. RFC 8785 JCS is used for deterministic manifest serialization/digesting, subject to its I-JSON number/string constraints. DSSE is recommended for detached signature envelopes because it binds the payload type to the exact payload bytes. An in-toto Statement can wrap the manifest digest and predicate metadata if downstream supply-chain tooling is needed.

A cryptographic digest proves byte identity, not truth. A signature proves possession/use of a signing key under a trust policy, not that the signer is the repository owner, that a provider response is genuine, or that G1-A is approved.

## 2. Schema package and versioning

Proposed schema directory for future implementation:
- `schemas/evidence/common-v1.schema.json`
- `schemas/evidence/repository-v1.schema.json`
- `schemas/evidence/github-policy-ci-v1.schema.json`
- `schemas/evidence/render-v1.schema.json`
- `schemas/evidence/supabase-v1.schema.json`
- `schemas/evidence/linkage-v1.schema.json`
- `schemas/evidence/finding-v1.schema.json`
- `schemas/evidence/manifest-v1.schema.json`
- `schemas/evidence/attestation-v1.schema.json`

These are planned names only; no files have been created.

### 2.1 Schema identity
Every schema has:
- `$schema`: exact Draft 2020-12 meta-schema URI;
- `$id`: immutable versioned schema URI;
- `title`, `description`;
- explicit `type`;
- explicit `required`;
- bounded string/array/object sizes;
- `additionalProperties: false` or `unevaluatedProperties: false` for closed objects;
- explicit extension points for reviewed forward compatibility.

The schema version is separate from the evidence record version and the provider API version. A GitHub API version change must not silently mutate the evidence schema.

### 2.2 Evolution policy
- Patch: editorial/description corrections with no validation behavior change.
- Minor: additive optional fields under a declared extension namespace; old verifiers may safely ignore only fields explicitly designated ignorable.
- Major: required-field, meaning, canonicalization, digest, or validation change.
- Never change the meaning of an existing field in place.
- Every package declares the exact schema IDs and verifier version used.
- Unknown critical fields or unknown schema major versions cause rejection, not best-effort acceptance.

JSON Schema Draft 2020-12 separates Core and Validation vocabularies; format can be annotation-only unless the Format-Assertion vocabulary is explicitly enabled. Therefore critical timestamp, digest, URI, enum and cross-field constraints must be enforced by explicit schema assertions and semantic verifier checks, not assumed from a generic `format` validator. [JSON Schema specification](https://json-schema.org/specification) [Validation vocabulary](https://json-schema.org/draft/2020-12/json-schema-validation).

## 3. Common evidence model

### 3.1 EvidenceRecord

Required fields:
- `evidence_id`: stable package-local identifier;
- `record_type`: one of REPOSITORY, GITHUB_POLICY, GITHUB_CI, RENDER_WORKSPACE, RENDER_SERVICE, RENDER_DEPLOY, RENDER_ENV_NAMES, SUPABASE_PROJECT, SUPABASE_MIGRATIONS, SUPABASE_CATALOG, SUPABASE_SECURITY, LINKAGE, REVIEW;
- `schema_version`;
- `evidence_class`: E0–E6 from Batch 530;
- `status`: OBSERVED, SOURCE_DECLARED, PARTIAL, NOT_EVALUATED, CONFLICT, STALE, REDACTED, FAILED;
- `provider`: GITHUB, RENDER, SUPABASE, LOCAL_VERIFIER, OWNER_EXPORT;
- `resource`: resource type, stable identifier and environment label;
- `observed_at`: RFC 3339 UTC timestamp with explicit offset;
- `method`: tool/API endpoint/UI export/catalog query identifier;
- `source_revision`: commit/blob/config revision when applicable;
- `claims`: finite list of claim IDs this record supports;
- `limitations`: explicit non-claims;
- `redaction`: policy ID and redacted field paths;
- `content_digest`: digest of the canonical sanitized record body;
- `provenance_refs`: zero or more source/parent evidence IDs.

The `claims` array is not free prose. Each claim ID must resolve to a typed claim definition in the package's claim registry. A record cannot support a claim outside its declared evidence class.

### 3.2 Evidence class constraints

| Class | Allowed record types | Minimum provenance |
|---|---|---|
| E0 | SOURCE_DECLARED | exact commit/tree/blob SHA and file path |
| E1 | PUBLIC_METADATA | provider endpoint, resource ID, observed time, response digest |
| E2 | AUTHENTICATED_READ | principal class, resource scope, endpoint, response digest |
| E3 | PERMISSION_ATTESTATION | permission manifest, credential class, scope and owner/admin evidence |
| E4 | RUNTIME_CONFIGURATION | deploy/config revision, service/project ID, environment, observation time |
| E5 | BEHAVIORAL_RESULT | controlled test protocol, input class, output digest, environment and reviewer |
| E6 | INDEPENDENT_ACCEPTANCE | exact package digest, reviewer identity, decision and signed receipt |

Schema validation cannot promote E0 to E4. Evidence class is constrained by the method and provenance fields; semantic verification checks that the claimed class is justified.

## 4. Provider-specific schemas

### 4.1 Repository evidence
Required:
- repository stable ID and canonical full name;
- visibility;
- default branch;
- commit SHA and tree SHA;
- source observation time;
- branch metadata status;
- file path/blob SHA list;
- pagination and completeness state.

Do not store personal access tokens, installation tokens, private keys, collaborator emails or unnecessary account identifiers.

### 4.2 GitHub policy/CI evidence
Required:
- endpoint identifier and HTTP status;
- API version;
- repository identity and branch/workflow/run ID;
- permission profile ID used;
- returned policy/permission fields;
- pagination state;
- whether response is complete or access-limited.

Secret values and secret contents are prohibited. Workflow log text is excluded by default. If a log is separately authorized, it becomes a different record type with a mandatory redaction receipt.

### 4.3 Render evidence
Required:
- workspace ID (redacted or tokenized if package distribution requires);
- service ID/type/name;
- linked repo/ref;
- runtime/region/plan;
- deploy ID/status/commit SHA/time;
- environment variable names only;
- source = direct or linked group;
- secret boolean and presence boolean;
- explicit `value_captured=false`.

Reject any record that contains an environment variable value, private secret file content or a connection string.

### 4.4 Supabase evidence
Required:
- project ref and environment label;
- region/status/version/plan if observed;
- migration version/checksum/status/applied timestamp;
- schema/table/view/function names;
- role attributes and memberships;
- grants/RLS/policy metadata;
- constraints/indexes/triggers/default privileges;
- catalog query or sanitized export provenance.

Prohibit:
- row data from student/application tables;
- auth user records;
- database password or connection URI;
- service-role/secret keys;
- raw JWTs or signing keys;
- function return values that may disclose application data.

### 4.5 Linkage evidence
A linkage edge must include:
- source evidence ID;
- target evidence ID;
- relationship type (DEPLOYED_FROM, CONNECTS_TO, MIGRATIONS_APPLIED_TO, BUILT_FROM, USES_ENV_GROUP);
- proof method;
- exact shared identifier/digest or provider-attested relationship;
- observation times for both endpoints;
- confidence class and limitations.

A matching service name or project name is not a valid linkage proof.

## 5. Findings schema

Each finding contains:
- finding_id;
- stable finding_code;
- severity;
- status OPEN, CLOSED, ACCEPTED_RISK, NOT_APPLICABLE;
- affected evidence IDs;
- affected gate IDs;
- source/provider locator;
- summary;
- required closure evidence;
- owner/reviewer;
- opened/closed timestamps;
- closure artifact digest.

A finding can be CLOSED only when its required closure artifact exists and validates. A text statement or a branch commit does not close a provider/runtime finding. ACCEPTED_RISK requires an explicit risk acceptance event, exact residual risk, owner identity and expiry; generic "allow" is not a risk acceptance record.

## 6. Canonical manifest

### 6.1 Manifest structure

Required top-level fields:
- `manifest_type`: fixed URI for MindLoom G1-A evidence package;
- `manifest_schema`: exact schema URI/version;
- `package_id`: unique, non-secret identifier;
- `created_at`, `collection_started_at`, `collection_completed_at`;
- `scope`: repository, provider accounts/resources and prohibited actions;
- `baseline`: main commit/tree and relevant provider revisions;
- `records`: evidence record IDs and content digests;
- `artifacts`: path, media type, byte size and digest for every package file;
- `relationships`: edge IDs;
- `findings`: finding IDs;
- `verifier`: verifier name/version/schema set;
- `redaction_policy`: exact policy ID/version;
- `completeness`: expected/observed counts and unresolved categories;
- `manifest_digest_algorithm`: SHA-256;
- `manifest_digest`: calculated outside the digest input to avoid self-reference.

### 6.2 Digest boundary
Define three different digests:
1. **Raw artifact digest:** SHA-256 of exact downloaded/exported bytes before redaction, only where the raw file is safe to retain; otherwise raw bytes are never persisted and only a source/provider-native digest is recorded.
2. **Sanitized record digest:** SHA-256 of canonical JSON bytes for one redacted evidence record.
3. **Package manifest digest:** SHA-256 over a domain-separated canonical manifest body containing every artifact digest and evidence record digest, excluding `manifest_digest` and signature fields.

Suggested digest notation:
`sha256:<lowercase-hex>`.

Do not use one digest field for multiple objects or confuse Git blob SHA-1/SHA-256 with the evidence package SHA-256. Record the Git object hash algorithm separately.

### 6.3 JCS canonicalization
Use RFC 8785 JSON Canonicalization Scheme for the canonical manifest and sanitized JSON records:
- reject duplicate object property names during parsing;
- reject invalid Unicode/lone surrogate values;
- preserve string code points exactly; do not normalize Unicode;
- use the specified ECMAScript-compatible IEEE-754 number serialization;
- represent high-precision integers, large IDs or counters as strings where IEEE-754 cannot represent them exactly;
- recursively sort object property names by UTF-16 code units;
- preserve array element order;
- reject NaN and Infinity;
- never rely on locale-dependent sorting or platform default serializers.

JCS produces deterministic JSON bytes for cryptographic operations; its I-JSON constraints are important for exact numeric and Unicode behavior. [RFC 8785](https://www.rfc-editor.org/rfc/rfc8785.html).

### 6.4 Domain separation
For the manifest digest, use a fixed, versioned domain prefix before the canonical manifest bytes, for example:
`MINDLOOM-G1A-MANIFEST-V1\0 || canonical_manifest_bytes`.

This prevents the same byte string from being confused with another object type. The exact prefix is part of the manifest schema version and cannot change without a major version.

## 7. Signature and attestation

### 7.1 DSSE envelope
Recommended detached signature format: DSSE JSON envelope:
- `payload`: base64-encoded exact canonical manifest bytes;
- `payloadType`: a unique media type identifying MindLoom G1-A manifest schema/version;
- `signatures`: one or more signatures, each with `sig` and optional `keyid`.

DSSE signs a pre-authentication encoding that binds the payload type and exact payload bytes. Verification must pass the exact verified bytes to the parser; do not verify one payload and then reparse a different representation. [DSSE protocol](https://github.com/dsse-lf/dsse/blob/master/protocol.md) [DSSE envelope](https://github.com/dsse-lf/dsse/blob/master/envelope.md).

### 7.2 Signature verification order
1. Parse the outer envelope with strict size/depth limits.
2. Validate required envelope fields and base64 encoding.
3. Select a trusted key/certificate from an independently configured trust store; `keyid` is only a hint, not trust proof.
4. Verify signature over DSSE PAE(type, exact payload bytes).
5. Verify payloadType is an allowed exact value.
6. Parse the exact verified payload bytes.
7. Validate JCS canonical byte equality if the payload type requires canonical JSON.
8. Validate JSON Schema.
9. Validate all semantic/provenance invariants.
10. Verify artifact digests and cross-record references.
11. Verify signer identity, authorization scope, key validity/revocation and signature time policy.
12. Emit immutable verification receipt.

The signature check does not itself authorize a G1-A action. Evidence reviewer acceptance and owner approval remain separate records.

### 7.3 Optional in-toto Statement
If downstream supply-chain tools are required, wrap the package digest as an in-toto Statement subject and place the MindLoom evidence predicate in `predicate`. The statement binds the package artifact digest to the predicate type; DSSE provides the signature envelope. [in-toto Attestation Framework](https://github.com/in-toto/attestation/blob/main/spec/README.md).

Do not introduce a SLSA provenance claim unless the evidence actually describes a build process and its materials/steps. A repository/provider inventory is not automatically build provenance.

### 7.4 Trust root and key lifecycle
Before signatures can close E6:
- define authorized signer identities and roles;
- bind public keys/certificates to verified identities;
- define issuance and expiration;
- define revocation and compromised-key response;
- define rotation overlap and historical verification;
- define trusted timestamp source or trusted provider event time;
- define whether one independent reviewer or a threshold of reviewers is required;
- retain public verification material with the evidence package.

Do not create or store signing keys in this documentation phase.

## 8. Semantic integrity checks

Structural JSON Schema validation is necessary but not sufficient. The verifier must also enforce:

- every evidence ID is unique;
- every record digest matches canonical record bytes;
- every manifest artifact path is unique and normalized;
- every artifact digest matches its bytes;
- every referenced evidence/edge/finding ID exists;
- no dangling relationship edge exists;
- no relationship has an unproven endpoint;
- each claim references a compatible evidence class;
- SOURCE_DECLARED records cannot satisfy runtime claims;
- provider observation times fall within the package collection interval;
- source commit/tree/blob provenance is consistent;
- all pages/cursors are complete;
- main baseline did not drift during collection;
- environment records assert `value_captured=false`;
- Supabase records assert `application_rows_captured=false`;
- no secret-bearing key names/values are present in prohibited fields;
- all redaction markers resolve to an approved redaction policy;
- all required findings are either OPEN or closed with closure evidence;
- no ACCEPTED_RISK is treated as VERIFIED;
- no G1-A approval is inferred from E6 evidence reviewer signature.

## 9. Redaction contract

Redaction occurs before package canonicalization and signing. The manifest records:
- redaction policy ID/version;
- field path;
- reason code;
- whether a value was omitted or replaced with a safe categorical marker;
- reviewer/automated detector status.

Rules:
- never retain raw secret values;
- do not hash low-entropy secrets;
- do not retain prefixes/suffixes of keys, JWTs, passwords or database URLs;
- replace secret values only with `present=true`, `secret=true`, `value_captured=false`;
- omit student/application rows entirely;
- do not include raw request headers/cookies/auth context;
- sanitize logs before they enter the package.

A package that fails the secret/data scan is rejected and must not be signed.

## 10. Duplicate, conflict and stale evidence handling

- Duplicate `evidence_id`: reject package.
- Same resource and observation time with different digests: CONFLICT; do not choose one automatically.
- Same evidence digest with different provider identity: conflict until resource identity is resolved.
- Evidence from different main commits: separate snapshots; never merge silently.
- Missing final page/cursor: PARTIAL.
- Provider response 403/unsupported: NOT_EVALUATED.
- 404: distinguish resource absence from insufficient scope/provider masking.
- Older-than-current configuration: STALE.
- Unknown schema major version: reject.
- Unknown optional extension: accept only if its namespace is explicitly declared ignorable by the schema.
- Invalid signature or revoked signer: reject package.
- Signature valid but signer not authorized for that decision: signature authentic but authorization NOT VALID.

## 11. Verification receipt

A verifier receipt must include:
- package_id and manifest digest;
- exact verifier binary/source version and build digest;
- schema IDs and versions;
- JCS implementation/version;
- signature algorithm and trust policy version;
- signer identity result and revocation result;
- artifact count/bytes and digest verification summary;
- schema errors;
- semantic invariant results;
- redaction scan result;
- pagination/baseline drift result;
- final package status COMPLETE, PARTIAL or REJECTED;
- verified_at timestamp.

A receipt must not echo secret values or raw provider payloads.

## 12. Failure codes

- EVD001 — invalid evidence schema/version.
- EVD002 — duplicate JSON property or non-I-JSON input.
- EVD003 — canonical serialization mismatch.
- EVD004 — digest mismatch.
- EVD005 — DSSE signature invalid.
- EVD006 — untrusted/expired/revoked signer.
- EVD007 — signer identity valid but not authorized for claim.
- EVD008 — unsupported payloadType/schema major.
- EVD009 — dangling provenance/reference.
- EVD010 — evidence class overclaims source method.
- EVD011 — incomplete pagination.
- EVD012 — source/provider baseline drift.
- EVD013 — prohibited secret or student data found.
- EVD014 — redaction policy missing/invalid.
- EVD015 — package artifact missing/extra.
- EVD016 — schema valid but semantic invariants fail.
- EVD017 — conflicting evidence for same resource snapshot.
- EVD018 — manifest digest self-reference or signature boundary error.
- EVD019 — noncanonical/high-precision number representation.
- EVD020 — verification used bytes different from signed payload bytes.

## 13. Acceptance criteria

- [ ] Every provider record type has a versioned JSON Schema Draft 2020-12 contract.
- [ ] Common evidence, resource, claim, finding and linkage models are defined.
- [ ] Schema versions and extension policy are explicit.
- [ ] JCS and I-JSON constraints are implemented and tested before use.
- [ ] Raw artifact, record and package digests are distinct.
- [ ] Digest boundary excludes self-reference/signature fields.
- [ ] DSSE payload type is authenticated with exact payload bytes.
- [ ] Signature verification uses the same bytes passed to the application parser.
- [ ] Trust roots, identity, expiry, revocation and authorization are separately verified.
- [ ] E0–E6 class constraints are enforced semantically.
- [ ] Redaction happens before signing; secret values are never hashed/persisted.
- [ ] Pagination, source drift and conflicting snapshots are explicit.
- [ ] Verification receipt is deterministic and non-secret.
- [ ] No schema files, verifier, signing key, provider action or implementation created in this batch.

## 14. Current state

- Documentation-only evidence schema and integrity protocol.
- No JSON Schema files or code created.
- No canonicalizer, digest verifier or signature verifier implemented or run.
- No signing key/certificate created.
- No provider credentials, Render workspace, Supabase project, database or workflow accessed.
- No repository source, branch, PR, merge, database or deployment changed.
- G1-A remains PENDING OWNER APPROVAL and NOT READY FOR IMPLEMENTATION.

## 15. Next batch

**Batch 533 — D-01 G1-A Evidence Claim Registry, Evidence-Class Entailment and Contradiction Resolution Rules.**

- Define the finite claim vocabulary for repository, GitHub, Render, Supabase, deployment and security evidence.
- Map each claim to minimum evidence class and required provenance.
- Define allowed/forbidden inference rules between source declarations, provider observations, runtime facts and behavioral tests.
- Define contradiction precedence and what happens when sources disagree or observations are stale.
- Documentation-only; no schema implementation, verifier code, provider access or signing keys.
