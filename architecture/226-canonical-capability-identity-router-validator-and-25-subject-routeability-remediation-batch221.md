# Canonical Capability Identity, Router/Validator Parity and 25-Subject Routeability Remediation Specification

**Document ID:** MINDLOOM-ARCH-REMEDIATION-226  
**Research batch:** 221  
**Status:** IN_RESEARCH / DRAFT — remediation specification only; no implementation authorized  
**Source baseline:** main HEAD 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Parent readiness decision:** Document 225 (Batch 220) — NOT READY FOR OWNER APPROVAL

## 1. Executive decision

The next implementation phase must not begin by adding more independent lists to QuestionRouter or EngineOutputValidator. It must introduce a generated, versioned Capability Contract Manifest (CCM) from the existing source-of-truth model:

1. CapabilitySpec remains the canonical capability identity/metadata declaration.
2. Pydantic v2 input/output models referenced by CapabilitySpec are the canonical typed schema source.
3. CapabilityCatalog serializes CapabilitySpec + Pydantic models into a deterministic CCM.
4. JSON Schema Draft 2020-12 is a generated language-neutral projection, not a second editable source of truth.
5. OpenAPI 3.1.2 describes the HTTP API using its explicitly identified OAS schema dialect.
6. Static code-owned adapter registries bind canonical IDs to handlers; no dynamic import or handler path comes from the manifest or model.
7. Router, planner, orchestrator, validator, API metadata and tests consume projections of the same CCM digest.
8. GlobalCore and EngineRegistry remain execution/admission boundaries; orchestrator-only validation is insufficient.

The source inventory currently contains 111 registered IDs (108 subject-scoped declarations + 3 shared callable handlers). However, SourceGroundedSubjectEngine's domain_query and knowledge_search declarations currently call the same handler. Earlier canonical-manifest research recommends knowledge_search as the canonical retrieval capability and domain_query as a deprecated compatibility alias unless it is given genuinely different semantics. If that recommendation is approved, the current 111 source IDs represent 86 unique active behavior identities (25 retrieval + 58 domain-specific + 3 shared), with 25 legacy alias IDs. Preserve the historical 111 registration count for audit; do not count two names as two independent retrieval algorithms.

## 2. Canonical identity model

### 2.1 CapabilityRef

Subject-scoped reference:

~~~json
{
  "canonical_id": "physics:linear_kinematics",
  "scope": "subject",
  "subject_id": "physics",
  "capability_id": "linear_kinematics",
  "contract_version": "1.0.0",
  "input_schema_version": "1.0.0",
  "output_schema_version": "1.0.0"
}
~~~

Shared reference:

~~~json
{
  "canonical_id": "shared:safe_arithmetic",
  "scope": "shared",
  "subject_id": null,
  "capability_id": "safe_arithmetic",
  "contract_version": "1.0.0",
  "input_schema_version": "1.0.0",
  "output_schema_version": "1.0.0"
}
~~~

Rules:
- canonical IDs are lowercase and scope-qualified;
- canonical ID never changes after release;
- aliases map to one canonical ID and have a sunset policy;
- a duplicate bare local name is allowed only across distinct subject scopes;
- no client/model-supplied handler_ref, import path, module name or dynamic registry key;
- every plan, receipt, validator call, trace and saved lesson preserves canonical_id;
- the local bare capability name may be used only inside a scope-checked adapter.

### 2.2 SubjectRegistry and aliases

One versioned SubjectRegistry owns the 25 canonical subject IDs and 19 existing aliases. GlobalCore, QuestionRouter, TaskPlanner, API validation, persistence mapping and UI metadata must use the same resolver.

Resolution:
1. accept string only;
2. normalize whitespace and Unicode under one documented policy;
3. exact canonical ID match first;
4. exact alias match second;
5. resolve to exactly one canonical subject;
6. reject unknown/ambiguous/shadowing values; no fuzzy auto-route;
7. preserve original alias for audit while downstream uses canonical subject.

This fixes the current defect where QuestionRouter's allowlist rejects 18 GlobalCore aliases before normalization and makes the geo normalization branch unreachable.

### 2.3 Retrieval alias reconciliation

Current source registers domain_query and knowledge_search on all 25 subjects, but both call the same _search_knowledge implementation. The existing canonical-manifest recommendation is:
- canonical retrieval ID: subject:knowledge_search;
- legacy alias: subject:domain_query;
- alias metadata: alias_of, deprecated_since, replacement_capability, compatibility_until;
- router maps both old/new inputs to the canonical retrieval ID before planning;
- validator validates only the canonical ID;
- keep domain_query as a separate capability only if it is deliberately redesigned with materially different query-planning semantics and its own schema/handler/tests.

Until this decision is owner-approved, preserve both declarations in report-only inventory and do not silently remove either route.

## 3. Canonical source model and generated artifacts

### 3.1 CapabilitySpec compatibility
CapabilitySpec currently owns capability_id, description, loader, required_fields and version. Add Pydantic model references and policy metadata without breaking positional constructor consumers:
- append optional fields or introduce a keyword-only extension;
- preserve the current positional signature;
- update every constructor/caller/test before making new references mandatory;
- do not store Python callable objects or model class objects in serialized CCM;
- model class references are code-owned objects used to generate schemas at build/runtime.

Recommended additional metadata:
- input_model_ref and output_model_ref (code-owned Pydantic v2 model references);
- adapter_id and adapter_version;
- lifecycle_state;
- routing_disposition;
- validation_profile_id;
- assurance_profile_id;
- dependency_profile_id;
- resource_profile_id;
- compatibility_policy;
- alias_of/deprecation metadata.

Missing model references mean declaration_only, not a permissive generic object.

### 3.2 Pydantic v2 models
For each executable capability:
- one strict input model;
- one output model;
- discriminated unions for dynamic variants (e.g. Statistics hypothesis_test and probability_distribution);
- field-level types, bounds, units and descriptions;
- explicit defaults and optional/null distinctions;
- code-owned validators with stable rule IDs for cross-field/domain constraints;
- ConfigDict(strict=True, extra="forbid") or an equivalent tested strict policy;
- bool rejected for numeric measurement fields;
- no numeric strings, implicit truncation, NaN or Infinity;
- input and output schemas are independently versioned.

Pydantic v2 model_json_schema/TypeAdapter.json_schema generates JSON Schema 2020-12 projections. JSON Schema is not manually edited as a second source of truth. The exact Pydantic JSON/Python validation entry path must be pinned and regression-tested; strict=True alone does not settle all JSON parsing semantics.

### 3.3 JSON Schema and OpenAPI dialect
- Standalone generated schema artifacts explicitly set $schema to https://json-schema.org/draft/2020-12/schema.
- OpenAPI document uses 3.1.2 and explicitly records the OAS base dialect where appropriate.
- Do not assume pure JSON Schema and OpenAPI Schema Object are identical in every vocabulary/extension.
- Schema refs are immutable and content-addressed.
- Every generated artifact is deterministic and checked against the Pydantic model schema.

### 3.4 Manifest shape

~~~json
{
  "manifest_schema_version": "ccm.v1",
  "canonical_id": "physics:linear_kinematics",
  "scope": "subject",
  "subject_id": "physics",
  "capability_id": "linear_kinematics",
  "contract_version": "1.0.0",
  "input_schema": {
    "schema_id": "physics.linear_kinematics.input",
    "version": "1.0.0",
    "digest": "sha256:generated"
  },
  "output_schema": {
    "schema_id": "physics.linear_kinematics.output",
    "version": "1.0.0",
    "digest": "sha256:generated"
  },
  "adapter": {
    "adapter_id": "physics.linear_kinematics.adapter",
    "version": "1.0.0",
    "source_digest": "sha256:generated"
  },
  "lifecycle_state": "implemented",
  "runtime_readiness": "declaration_only",
  "routing_disposition": "prompt_explicit_only",
  "validation_profile_id": "physics.linear_kinematics.validation.v1",
  "assurance_profile_id": "physics.linear_kinematics.assurance.v1",
  "dependency_profile_id": "physics.linear_kinematics.dependencies.v1",
  "resource_profile_id": "physics.linear_kinematics.resources.v1",
  "compatibility_policy": {
    "minimum_client_contract": "1.0.0",
    "deprecated": false,
    "compatibility_until": null
  }
}
~~~

This is an illustrative shape, not a generated production artifact. Mutable runtime readiness must not be included in the immutable contract digest; it is a separate signed/recorded admission state.

## 4. Manifest digest and execution binding

### 4.1 Canonicalization
Use a formally specified canonical JSON algorithm. RFC 8785 JSON Canonicalization Scheme is the leading candidate for cross-language hashing/signing:
- canonical property ordering and deterministic primitive serialization;
- same canonicalization implementation/version in Python and TypeScript;
- cross-language golden digest vectors;
- no timestamps, secrets, environment tokens or mutable runtime counters in immutable CCM;
- exact decimals/rationals represented as strings or numerator/denominator objects, not binary floats, because JCS follows IEEE-754 number serialization rules.

Do not treat Python json.dumps(sort_keys=True) as equivalent to RFC 8785 without proof.

### 4.2 CCM digest dependencies
The immutable contract digest covers:
- manifest schema version;
- canonical identity and contract version;
- input/output schema IDs, versions and digests;
- defaults, aliases and compatibility policy;
- adapter ID/version/source digest;
- validation/assurance profile references;
- dependency profile ID/version;
- resource profile ID/version;
- static route eligibility policy.

It excludes:
- generated_at;
- mutable runtime readiness;
- live queue/concurrency counters;
- secrets and environment-specific configuration.

### 4.3 ExecutionReceipt
Before handler load, server creates an immutable receipt containing:
- request_id and execution_id;
- canonical_id and exact manifest digest;
- input/output schema versions/digests;
- normalized payload digest;
- adapter digest;
- selected dependency versions/target image digest;
- resource reservation ID/profile and deadline;
- principal/authorization scope;
- idempotency key;
- issued_at/expiry.

The receipt is server-owned. Client/model cannot set schema_validated, oracle_passed, resource_reserved or production_admitted.

### 4.4 Digest propagation
The exact same canonical ID/digest chain must reach:
QuestionRouter → TaskPlanner → ExecutionOrchestrator → GlobalCore/EngineRegistry → EngineOutputValidator → lesson context → API response → persisted revision.

The validator receives CapabilityRef + ExecutionReceipt + validated input + output + output schema digest. It must reject a mismatched subject, manifest, schema, adapter or payload digest.

## 5. Generated router, planner and validator policy

### 5.1 Router
QuestionRouter may classify intent and propose a canonical capability ID from server-generated route metadata. It may not invent IDs, schemas, field names, defaults or handler refs.

For every proposed field:
- retain exact source span(s);
- retain numeric lexeme, unit and semantic role;
- bind value to the correct schema field, not merely to any number appearing in the question;
- validate nested arrays/objects with Pydantic;
- ask clarification if mapping is ambiguous;
- never synthesize missing values.

The current global numeric multiset/string-substring grounding is not enough for coordinates, financial values, temperature, dates, statistical matrices or other multi-field payloads.

### 5.2 Subject selection
Explicit subject selection constrains the allowed subject; it must not force domain_query and erase a valid calculation capability.

New route rule:
1. canonicalize explicit subject;
2. route intent within that subject;
3. if an eligible capability is identified and all required values are grounded, propose it;
4. if required values are missing, ask a targeted clarification;
5. if no direct capability applies, use canonical knowledge_search retrieval alias;
6. if a selected subject has no approved route, explain that rather than silently changing subjects.

This fixes the current API behavior where selecting a subject overwrites the route with domain_query.

### 5.3 Routing disposition
Every domain-specific capability gets exactly one initial disposition:
- PROMPT_EXPLICIT_ONLY;
- PROMPT_OR_STRUCTURED;
- STRUCTURED_INPUT_ONLY;
- INTERNAL_ONLY;
- BLOCKED_PENDING_EVIDENCE.

The Batch 204 proposed totals (25 prompt-explicit, 4 prompt-or-structured, 29 structured-input-only) are research defaults, not final schema approval. They must be reconciled with exact handler schemas and the canonical knowledge_search alias decision.

### 5.4 Planner
Planner consumes only canonical CCM projections:
- selected canonical ID;
- typed normalized payload;
- input/output schema digests;
- contract version;
- route policy;
- execution/verification/resource profile IDs.

Plan binds:
- CCM digest;
- selected subject and canonical capability IDs/order;
- normalized payload digest;
- router/planner/validator/admission policy digests;
- request ID, issued_at, expiry and idempotency key.

No independent capability allowlist remains in TaskPlanner.

### 5.5 Validator
Replace bare-name _SUBJECT_ENGINE_CAPABILITIES dispatch with manifest-derived validation_profile_id:
- structural Pydantic output validation;
- capability-specific semantic rule IDs;
- independent oracle profile where required;
- resource and dependency status;
- release decision with warnings/assumptions;
- explicit verification receipt.

Unknown/missing policy fails closed. A structural pass cannot claim independent_truth_verification. A same-formula duplicate implementation is internal consistency, not an independent oracle.

## 6. Current parity and required target

### 6.1 Current source parity
- 58 domain-specific declarations;
- 55 direct deterministic test cases; missing direct cases: molecule_analysis, chemical_equilibrium, one_sample_t_test;
- 22 custom router entries;
- 18 custom validator names;
- 16 custom router/validator overlap;
- 6 router-only custom entries;
- 2 validator-only custom entries;
- 36 custom declarations absent from router;
- 40 custom declarations absent from explicit validator allowlist;
- 25 inherited domain_query + 25 inherited knowledge_search registrations use one retrieval handler; the existing canonical-manifest proposal recommends one canonical retrieval ID plus alias;
- 3 shared callable handlers.

### 6.2 Target parity
- every executable capability has one manifest entry and one adapter;
- every selectable capability is in the generated router projection;
- every executable capability has a validator policy;
- structured-only/internal/blocked capabilities cannot be selected by free-text LLM route;
- all 25 subjects have explicit canonical route policy;
- all subject and shared IDs remain qualified;
- direct, integrated and independent-correctness evidence are separate metrics;
- no unknown capability reaches a handler;
- no plan is executed under a changed manifest/schema/policy digest.

## 7. Staged migration plan

### Stage 0 — report-only source inventory
- export all 25 subject manifests without loading optional handlers;
- export the 58 domain-specific declarations and inherited retrieval entries;
- export the 3 shared callable handlers;
- list every duplicate bare name and alias;
- compare router/validator policies;
- do not change runtime behavior.

### Stage 1 — two Pydantic pilots
Use the two already selected pilot candidates from prior research:
- physics:linear_kinematics;
- ict:base_conversion.

Do not introduce new pilots before completing their existing source/consumer compatibility review. Preserve current CapabilitySpec positional constructor compatibility. Create input/output Pydantic models, generated schemas, adapter mappings, canonical manifest entries and golden digest vectors. No route switch.

### Stage 2 — strict transport and shadow validation
- exact Python 3.12/FastAPI/Pydantic/Starlette dependency lock;
- ASGI raw-body byte limiter;
- one strict JSON decoder rejecting duplicate keys, non-finite numbers, invalid UTF-8, oversized numeric tokens, excessive depth/nodes;
- Pydantic strict validation;
- shadow schema validation of existing requests;
- compare old/new results without duplicate handler execution.

### Stage 3 — generated pilot routing
- generate route metadata from CCM;
- preserve explicit subject and direct capability intent;
- run shadow routing and compare selected IDs, payloads, field provenance and clarification;
- generate validator dispatch from the same CCM;
- block if unexplained mismatches remain.

### Stage 4 — retrieval canonicalization
- confirm owner decision: knowledge_search canonical, domain_query compatibility alias or distinct semantics;
- update router, planner, validator and API consistently;
- retain compatibility tests for old IDs;
- do not execute retrieval twice.

### Stage 5 — complete 58 capability contract migration
- add Pydantic input/output models in small domain batches;
- include dynamic variants as discriminated unions;
- add schema fixtures and actual handler output validation;
- measure dependencies/resources;
- no capability becomes executable solely because its schema exists.

### Stage 6 — cohort activation
- only capabilities passing direct, integrated, oracle, resource and security gates;
- one capability at a time or one tightly related low-risk cohort;
- per-capability kill switch;
- no dual execution for expensive/non-idempotent work;
- maintain old route for rollback window.

### Stage 7 — remove duplicated lists
Only after production parity and rollback drill:
- retire _ENGINE_CONTRACTS;
- retire _ALLOWED_SUBJECTS;
- retire _SUBJECT_ENGINE_CAPABILITIES;
- retain generated compatibility aliases with sunset version.

## 8. Acceptance criteria

### Identity and inventory
- 25 canonical subjects and all approved aliases resolve deterministically;
- 108 current subject-scoped registrations are accounted for, with retrieval alias status explicit;
- 3 shared callables have one shared-scope identity each;
- duplicate bare names cannot cross scope;
- no unqualified ID reaches validator or release.

### Schema and transport
- every executable capability has Pydantic input/output models;
- all generated JSON Schemas validate against the declared 2020-12 meta-schema;
- OpenAPI 3.1.2 document declares the OAS schema dialect;
- strict JSON parser rejects duplicate keys, NaN/Infinity, invalid UTF-8, oversized body/numeric tokens, excessive nesting and node count;
- unknown keys rejected unless a schema explicitly allows an extension object;
- model/schema/adapter digests are deterministic across Python and TypeScript.

### Routing and execution
- router candidate set equals generated selectable set;
- selected subject never gets silently replaced;
- every required field has source provenance or comes from a validated structured form;
- planner binds all required digests and policy versions;
- GlobalCore/EngineRegistry validate before handler load;
- validator receives qualified CapabilityRef and ExecutionReceipt;
- unknown/stale/mismatched refs fail closed.

### Coverage and correctness
- 58/58 direct domain-specific tests;
- integrated router→planner→orchestrator→validator test for every LLM-selectable capability;
- structured-form contract test for every structured-only capability;
- independent oracle tests for numerical/statistical/scientific capabilities;
- 25-subject retrieval and alias compatibility tests;
- no dummy test/data/handler;
- no claim of production-ready 111 IDs until route, validator and resource parity pass.

### Rollout and rollback
- report-only snapshot;
- shadow mismatch report;
- canary;
- per-capability kill switch;
- rollback drill;
- legacy alias expiry;
- no main merge/deployment until separately approved.

## 9. Owner decisions required

1. Approve CapabilitySpec + referenced Pydantic v2 models as canonical source (this is already the established architecture decision in prior documents; reconfirm only if changing it).
2. Approve knowledge_search as canonical retrieval ID and domain_query as deprecated alias, or fund distinct semantics.
3. Approve strict JSON parser and ASGI raw-body limit implementation strategy.
4. Approve exact Python 3.12/FastAPI/Pydantic/Starlette lock.
5. Approve subject-selection behavior: constrain subject, do not force domain_query.
6. Approve routing dispositions and structured-form policy for all 58 domain capabilities.
7. Approve canonical digest method (RFC 8785 JCS or a proven cross-language equivalent).
8. Approve no fail-open after schema enforcement is enabled.
9. Approve per-capability staged rollout and rollback.
10. Keep production merge/deployment as separate explicit authorization.

## 10. Standards and research references

- JSON Schema specification: Draft 2020-12 is the current published version; Core and Validation are separate documents. https://json-schema.org/specification
- OpenAPI 3.1.2: Schema Object is a superset of JSON Schema Draft 2020-12 and defines an OAS base dialect; explicit dialect selection avoids ambiguity. https://spec.openapis.org/oas/v3.1.2.html
- Pydantic v2: model_json_schema and TypeAdapter.json_schema generate JSON Schema Draft 2020-12/OpenAPI 3.1-compatible schemas. https://pydantic.dev/docs/validation/latest/concepts/json_schema/
- RFC 8785 JCS: deterministic JSON representation for repeatable hashing/signing; exact decimal values require careful representation. https://www.rfc-editor.org/rfc/rfc8785.html
- Semantic Versioning 2.0.0: MAJOR for incompatible changes, MINOR for backward-compatible features, PATCH for backward-compatible fixes. https://semver.org/

## 11. Status and next work

This document is a remediation specification, not implementation approval. It deliberately reuses prior decisions from Documents 118, 121, 124, 125, 130 and 135 rather than creating a second schema/manifest architecture.

No source code, Pydantic model, JSON Schema, dependency lock, parser, test, API, database, migration, merge or deployment changed.

**Status remains IN_RESEARCH / DRAFT.**

**Next:** Batch 222 — resolve the open owner decisions, define the first report-only CCM inventory artifact and write the exact source-file impact/compatibility checklist for the two existing pilots before any implementation branch is opened.
