# D-03 Capability Identity Grammar: Cross-Layer Compatibility, Collision and Migration Proofs — Batch 377

**Document ID:** MINDLOOM-ARCH-382  
**Research batch:** 377  
**Status:** IN_RESEARCH / DRAFT — identity compatibility analysis; no owner choice or migration  
**Application source baseline:** main 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Parent:** Documents 226, 231, 238, 266, 306, 327 and 381

---

## 1. Executive result

D-03 is still PENDING. This batch verifies the conflict against current source and evaluates Options A/B/C without choosing one.

A key implementation fact: current src/engines/capability_catalog.py already emits the two-segment forms from Document 226:
- subject: canonical_subject:capability_id, e.g. physics:linear_kinematics;
- shared: shared:name, e.g. shared:safe_arithmetic.

However, the rest of the execution path does not yet use one canonical CapabilityRef end-to-end:
- GlobalCore.route accepts subject and bare capability as separate arguments;
- QuestionRouter's contract map is nested by subject, then bare capability;
- EngineOutputValidator.validate receives a bare capability string and uses a flat allowlist;
- API LessonRequest accepts subject but no canonical capability reference; the AI route returns a bare engine_capability;
- the frontend sends question and selected subject; its Lesson route type contains subject/level/language but no CapabilityRef.

Therefore Option A is present in the catalogue projection, not established as the approved system-wide identity contract. D-03 cannot be considered resolved merely because one current source file emits Option A strings.

## 2. Source evidence

| Source | Blob SHA | Relevant lines | Observed identity shape |
|---|---|---:|---|
| Document 226 — canonical identity spec | 84963b0c1c8c2b231d601fb41c63a690e150b710 | 25–55 | subject physics:linear_kinematics; shared shared:safe_arithmetic |
| Document 238 — owner decision register | e8a35e49d93acfe0df0ff4a887bf870079ff1929 | D-03 row | subject:subject_id:capability_id; shared:shared:capability_id |
| Document 266 — final decision pack | b75d24a1e86d6e590295058adab5ff06c95e56a1 | D-03 row | repeats three-segment proposal |
| Document 306 — D-03 conflict audit | 1eaef334bff7d6c512f4089228fb8b036b4afcb9 | 1–9 | Options A/B/C; unresolved |
| src/engines/capability_catalog.py | fec7fbb5365bc224d9609f020cc9f830e32f90c7 | 33–39, 72–77, 105–150 | emits subject:capability and shared:capability |
| src/engines/global_core.py | 9837baf2bacd2a62941dbc33e211a4149b9768c4 | 93–124, 127 onward | subject alias normalized separately; route(subject, capability, payload) |
| src/engines/question_router.py | 73ffaa5a51ca28481b00d205ad241b0b1187cf4b | 4–55, 105–112 | nested subject→bare-capability contract map |
| src/engines/output_validator.py | 8801dbb55406bb51b5f92f52933346db778960a6 | 12 onward and validate method | flat set of bare capability IDs; validate(capability, payload, input_payload) |
| api/index.py | 418c4da1f63e35c30fdbff17db2b27f409cc2ca1 | 61–64, 248–275 | LessonRequest.subject; router output engine_capability remains a bare ID |
| app/page.tsx | f7d68ad56c91dab01ecaef646b1252cc7ca33fc1 | 12–26, 348, 538–555 | route type has subject/level/language; request sends question + subject |

Line references are tied to these blob identities. Any changed source requires a fresh comparison.

## 3. Three identity layers that must not be conflated

### 3.1 Raw declaration identity

The current engine declaration stores a local capability_id such as linear_kinematics, plus a subject context in the engine manifest. This is source evidence, not a globally unique ID by itself.

### 3.2 Semantic identity

The semantic identity should be a structured tuple:
- scope: subject | shared;
- subject_id: canonical subject ID or null;
- capability_id: bare local ID;
- contract_version: version of the capability contract.

This tuple is unambiguous when scope and subject_id are validated. It is the most reliable internal identity representation for collision detection and authorization.

### 3.3 Canonical string serialization

canonical_id is a deterministic serialization of the structured tuple. Its grammar must be selected by the owner and versioned. Consumers must not independently reconstruct it from different combinations of fields.

The structured tuple can be used as the comparison key in research while D-03 remains pending. The canonical string remains unresolved.

## 4. Option comparison

| Criterion | Option A — Document 226 two-segment | Option B — explicit scope-prefixed | Option C — structured tuple first |
|---|---|---|---|
| Subject example | physics:linear_kinematics | subject:physics:linear_kinematics | tuple (subject, physics, linear_kinematics), serialization pending |
| Shared example | shared:safe_arithmetic | shared:shared:safe_arithmetic as currently written, or a revised form | tuple (shared, null, safe_arithmetic), serialization pending |
| Matches current catalog output | Yes | No | Semantic fields can match; string still unresolved |
| Matches Document 238/266 literal recommendation | No | Yes, subject form; shared form is redundant | Neither until serialization chosen |
| Parses without external context | Needs reserved shared namespace or structured scope | Explicit subject marker; shared form still needs cleanup | Structured object does not depend on string parsing |
| String-only consumer simplicity | Moderate | Moderate; more segments to parse | Depends on serialization |
| Structured API safety | Good if scope fields always travel with ID | Good if scope fields always travel with ID | Strongest semantic contract |
| Migration effort | Lowest catalogue delta; other layers still need structured ref | More string rewrites and schema/test vectors | Requires consumers to accept structured reference and one approved serializer |
| Main risk | Subject ID "shared" collides with reserved shared prefix unless forbidden/disambiguated | Redundant shared prefix and divergence from current catalog | Clients may reconstruct strings differently unless serializer is centralized |

No option is selected in this document.

## 5. Collision and namespace analysis

### 5.1 Duplicate local capability names across subjects

Example:
- bangla:text_profile;
- english:text_profile.

These are distinct if subject_id is part of the semantic tuple. A flat validator keyed only by text_profile cannot independently express the owning subject. Current router maps are subject-nested, but validator allowlist is flat. D-03 should therefore require structured identity at validator boundaries even if the public string remains Option A or B.

### 5.2 Shared namespace collision

Option A uses shared as the first segment for shared tools. If a subject named shared were ever admitted, a string such as shared:safe_arithmetic could be ambiguous without the structured scope field.

Safe rules under Option A would require one of:
- reserve shared as a forbidden canonical subject ID; or
- make scope authoritative and treat canonical_id as a display/serialization value that is never parsed alone.

The owner must choose and record the rule. No current canonical subject is named shared in the pinned 25-subject registry, but future subject creation must preserve the namespace reservation if adopted.

### 5.3 Subject aliases

Inputs such as math may resolve to mathematics through the subject alias table. The canonical capability ID must use the canonical subject ID, not the incoming alias. Preserve the raw alias in audit metadata; do not create separate capability identities for aliases.

This is a D-04 dependency. D-03 grammar cannot define subject normalization on its own.

### 5.4 Retrieval compatibility aliases

domain_query and knowledge_search are currently separate raw declaration IDs in several subject manifests, and earlier source review found they call the same retrieval handler. D-02 recommends knowledge_search as canonical and domain_query as a compatibility alias, but this remains pending.

D-03 must not collapse these IDs itself. A capability alias requires:
- explicit alias_of target;
- source declaration identity;
- deprecation/version policy;
- compatibility expiry;
- route/validator parity;
- owner-approved behavior semantics.

### 5.5 Malformed and adversarial identities

Any future grammar must define:
- empty scope/subject/capability segments;
- too few or too many separators;
- uppercase and whitespace;
- Unicode normalization and confusable characters;
- reserved words;
- alias IDs versus canonical IDs;
- duplicate tuple with different string;
- same string with different structured scope;
- subject ID containing separator characters;
- shared scope with non-null subject_id;
- subject scope with null subject_id;
- unknown subject/capability;
- stale contract version.

Do not normalize malformed IDs into valid ones silently. Reject or preserve as unresolved according to an explicitly approved policy.

## 6. Cross-layer compatibility findings

### 6.1 Capability catalogue

Current source emits:
- subject ID: f"{canonical_subject}:{capability_id}";
- shared ID: f"shared:{name}";
- explicit scope and subject fields beside the string;
- a subject-local manifest hash computed with json.dumps(sort_keys=True), not RFC 8785 JCS.

Implication:
- Option A is already represented in this projection;
- the projection is not a canonical owner approval;
- D-06 remains separate and pending;
- do not treat manifest_hash as the approved cross-language canonical digest.

### 6.2 GlobalCore and registry

GlobalCore.route receives subject and capability separately. Subject aliases are normalized through _ALIASES; capability IDs remain local names. This is compatible with a structured CapabilityRef internally but not with passing a canonical string directly to route today.

Future contract should resolve:
1. validated scope;
2. canonical subject_id when scope=subject;
3. exact capability_id;
4. exact code-owned adapter mapping;
5. contract version.

Do not use client/model-provided module paths or handler names.

### 6.3 QuestionRouter and TaskPlanner

QuestionRouter stores required/optional fields in _ENGINE_CONTRACTS keyed by subject and bare capability ID. Its output includes engine_capability, not a canonical CapabilityRef. TaskPlanner consumes the route representation.

Future routing should produce a server-validated structured ref after subject normalization. A model-proposed bare ID is only a candidate; it is not an authorization token.

### 6.4 Output validator

EngineOutputValidator currently receives a bare capability string and checks a flat set plus capability-specific branches. This cannot distinguish same-name capabilities across subject scopes without a subject parameter or structured ref.

Future validator contract must receive the same structured ref used by the planner and verify subject ownership. The canonical string may be logged and returned, but authorization should use the structured identity.

### 6.5 API and frontend

The current API request accepts question and subject; it does not accept a capability reference. The AI router produces a bare engine_capability. The frontend sends only question and selected subject and its typed Lesson route does not carry a capability ID.

This means canonical ID adoption should be additive and server-owned:
- retain the existing request subject field for compatibility;
- do not let the browser select arbitrary handlers;
- resolve capability identity on the server;
- expose a canonical/structured reference in the response only after policy approval;
- version the response shape and preserve older clients during a defined compatibility period.

### 6.6 Persistence

The inspected API/TypeScript paths do not show a canonical capability ID being persisted. This is not proof that the full remote database schema has no related column. SQL migrations, live schema and persisted lesson records require a separate read-only database/schema audit before any migration claim.

Until then:
- do not rewrite historical lesson rows;
- do not assume a capability ID column exists;
- do not store guessed canonical strings;
- use source-bound raw declaration references in the research report.

## 7. Proposed structured CapabilityRef contract (design only)

The semantic shape to evaluate is:

~~~json
{
  "scope": "subject",
  "subject_id": "physics",
  "capability_id": "linear_kinematics",
  "contract_version": "1.0.0",
  "canonical_id": "UNRESOLVED_PENDING_D03"
}
~~~

For a shared tool:
- scope = shared;
- subject_id = null;
- capability_id = safe_arithmetic;
- contract_version = source-declared or unresolved;
- canonical_id remains unresolved until D-03 approval.

This is a review shape, not a generated schema. It must not be copied into production source before approval.

## 8. Migration and rollback proof requirements

After owner approval only:

1. Freeze one grammar version and reserved namespace policy.
2. Generate positive/negative grammar vectors.
3. Produce a complete source inventory mapping each raw declaration to one structured tuple.
4. Detect duplicate semantic tuples and canonical string collisions.
5. Map legacy request pairs (subject, capability) to the structured tuple server-side.
6. Add new canonical fields in a versioned, additive report/API contract; do not remove legacy fields immediately.
7. Run shadow identity resolution and compare with current subject-nested route selection.
8. Audit all persisted data and SQL constraints before proposing a migration.
9. If persistence is required, use an additive migration with explicit backfill evidence and rollback plan; no destructive rewrite.
10. Preserve legacy aliases with sunset metadata and compatibility tests.
11. Only retire old bare-name dispatch after router, planner, validator, API, TypeScript and persistence parity is proven.
12. Merge/deploy only after separate D-14 approvals bound to exact commits and environments.

Rollback requirements:
- old request shape remains accepted during the compatibility window;
- canonical field can be omitted or ignored by old clients;
- no saved record becomes unreadable;
- no handler is executed twice to compare identities;
- per-capability kill switch and policy snapshot remain available;
- rollback does not require reconstructing identity from ambiguous strings.

## 9. Grammar test catalogue (design only)

| ID | Case | Option A expectation | Option B expectation | Option C expectation |
|---|---|---|---|---|
| ID001 | physics + linear_kinematics | candidate physics:linear_kinematics | candidate subject:physics:linear_kinematics | tuple uniquely identified; serializer pending |
| ID002 | shared + safe_arithmetic | candidate shared:safe_arithmetic | candidate shared:shared:safe_arithmetic or revised form | tuple uniquely identified; serializer pending |
| ID003 | same local name in bangla/english | two distinct strings | two distinct strings | two distinct tuples |
| ID004 | subject alias math | canonical subject only after D-04 resolution | same | same |
| ID005 | subject named shared | reject/reserve or structured disambiguation required | explicit subject marker separates it | tuple scope separates it |
| ID006 | extra segment | reject | accept only exact three-segment form | reject invalid tuple/serialization |
| ID007 | empty segment | reject | reject | reject |
| ID008 | uppercase ID | reject or approved normalization | reject or approved normalization | structured fields validated |
| ID009 | domain_query alias | raw ID retained; D-02 unresolved | same | same |
| ID010 | capability ID with colon | reject unless escaped grammar approved | reject unless escaped grammar approved | tuple remains unambiguous; serializer still needs escaping rule |
| ID011 | subject scope with null subject_id | reject | reject | reject |
| ID012 | shared scope with non-null subject_id | reject | reject | reject |
| ID013 | same string, different structured scope | reject collision | reject collision | distinct tuples may serialize differently |
| ID014 | duplicate tuple, different canonical string | reject inconsistency | reject inconsistency | reject serializer non-determinism |
| ID015 | stale contract version | resolve identity but reject incompatible contract | same | same |

These vectors are not approved IDs and no test file was created.

## 10. Owner decision required

D-03 remains PENDING. The owner must select:
- Option A;
- Option B with an exact revised shared form;
- Option C with a complete canonical string serialization;
- or another explicitly written grammar.

The approval must also state:
- whether shared is a reserved subject namespace;
- whether structured CapabilityRef is authoritative at runtime;
- whether canonical_id is parsed or treated only as a serialization;
- alias handling and compatibility window;
- exact case/Unicode/segment validation rules.

No default is selected in this research.

## 11. Findings and status

- IDG001 — OWNER_GRAMMAR_CONFLICT.
- IDG002 — CATALOG_GRAMMAR_DIFFERS_FROM_OWNER_DEFAULT.
- IDG003 — ROUTER_USES_SUBJECT_PLUS_BARE_CAPABILITY.
- IDG004 — VALIDATOR_USES_BARE_CAPABILITY_ALLOWLIST.
- IDG005 — API_REQUEST_HAS_NO_CAPABILITY_REF.
- IDG006 — FRONTEND_RESPONSE_TYPE_HAS_NO_CAPABILITY_REF.
- IDG007 — SHARED_NAMESPACE_RESERVATION_UNDECIDED.
- IDG008 — SUBJECT_ALIAS_CANONICALIZATION_DEPENDENCY.
- IDG009 — RETRIEVAL_ALIAS_SEMANTICS_UNRESOLVED.
- IDG010 — PERSISTENCE_SCHEMA_NOT_VERIFIED.
- IDG011 — CATALOG_HASH_IS_NOT_JCS.
- IDG012 — CANONICAL_ID_NOT_PROPAGATED_END_TO_END.

Current status:
- D-03: PENDING / CONFLICT UNRESOLVED.
- D-04: PENDING / SUBJECT ALIAS POLICY DEPENDENCY.
- D-02: PENDING / RETRIEVAL ALIAS SEMANTICS UNRESOLVED.
- D-06: PENDING / CATALOG DIGEST NOT CANONICAL.
- No ID migration, schema change, API change, TypeScript change, test, dependency, database, merge or deployment occurred.

## 12. References

- [Document 226 — Canonical Capability Identity and Routeability Remediation](226-canonical-capability-identity-router-validator-and-25-subject-routeability-remediation-batch221.md)
- [Document 231 — Report-Only CCM Artifact Schema](231-report-only-ccm-schema-static-inventory-and-jcs-digest-protocol-batch226.md)
- [Document 238 — Owner Architecture Approval Record](238-owner-architecture-approval-record-and-decision-revision-protocol-batch233.md)
- [Document 266 — Final Architecture Decision Pack](266-final-architecture-decision-pack-and-approval-boundary-batch261.md)
- [Document 306 — D-03 Canonical Capability ID Grammar Conflict Audit](306-d03-canonical-capability-id-grammar-conflict-audit-batch301.md)
- [Document 327 — PR0 Source Manifest Handoff and Decision Dependency Map](327-pr0-source-manifest-handoff-and-owner-decision-dependency-map-batch322.md)

## 13. Next batch

**Batch 378 — D-04 SubjectRegistry Canonicalization, Alias Resolution and Unicode/Case Boundary Proofs.**

- Audit the 25 canonical subject IDs and 19 aliases against GlobalCore, QuestionRouter, API validation, frontend options and persistence.
- Define exact alias collision, reserved-word, case-folding, Unicode normalization and whitespace policies.
- Separate accepted input aliases from canonical persisted subject IDs.
- Prove that all layers resolve the same input to one canonical subject without fuzzy matching.
- Keep D-04 PENDING; documentation-only, no registry or UI changes.
