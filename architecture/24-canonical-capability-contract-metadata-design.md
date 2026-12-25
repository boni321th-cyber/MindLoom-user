# 24 — Canonical Capability Contract Metadata & Generated Route/Validation Design

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** Canonical Capability Contract Design  
**Document ID:** MINDLOOM-CAPABILITY-CONTRACT-SCHEMA-024  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — proposed contract design; not implemented or approved  
**Parent documents:** 00–23 architecture documents  
**Repository:** boni321th-cyber/MindLoom-user  
**Branch:** docs/mindloom-architecture-plan  
**Scope:** evolve CapabilitySpec/CapabilityCatalog into the single source for typed input/output contracts, route eligibility, verification policy and resource-profile references, then generate QuestionRouter, TaskPlanner and EngineOutputValidator views from that source.  
**Change type:** Documentation only. No application code, schema, tests, dependencies, database, merge or deployment changed.

---

## 0. Executive recommendation

Use the existing CapabilitySpec as the canonical Subject Engine capability declaration and CapabilityCatalog as its serialized, versioned manifest. The full Subject Engine declaration surface is 108 instances: 58 domain-specific capabilities plus 50 inherited retrieval declarations. The three EngineRegistry shared tools remain a separate adapter until a later reviewed migration.

Do not add a second route registry, a separate output allowlist registry, a topic/chapter-specific engine map, a new schema package solely for this slice, or a new database/worker service.

Instead:
1. add backward-compatible optional typed metadata to CapabilitySpec;
2. expose that metadata through CapabilityCatalog;
3. generate QuestionRouter's allowed route contract from the manifest;
4. generate TaskPlanner admission checks from the same schema version;
5. generate EngineOutputValidator output checks from the same output contract and verification policy;
6. have Runtime Admission consume the same input/resource contract;
7. attach oracle and benchmark evidence by canonical capability ID/version.

This resolves the current route/validator drift without creating another source of truth.

---

## 1. Current state and root cause

### 1.1 Current CapabilitySpec

Current dataclass fields:
- capability_id;
- description;
- loader;
- required_fields;
- version.

The current manifest exposes required_fields and capability version, but not field types, nullable/optional semantics, numeric ranges, units, nested collection bounds, output schema, route eligibility/intents, verification policy or resource profile.

CapabilityCatalog currently fills these gaps with placeholder declarations such as field_types=not_declared, output_schema=not_declared and resource_profile=unmeasured.

### 1.2 Duplicate contract surfaces

The same capability information is maintained separately in:
- CapabilitySpec declarations;
- CapabilityCatalog metadata;
- QuestionRouter._ENGINE_CONTRACTS;
- EngineOutputValidator._SUBJECT_ENGINE_CAPABILITIES;
- handler-local validation;
- test fixture input dictionaries.

This duplication caused the observed 58-domain-capability mismatch:
- 22 direct capability names in QuestionRouter;
- 18 direct IDs in EngineOutputValidator;
- only 16 direct IDs in their intersection;
- 31 shared helpers in neither route list;
- 22 knowledge_search routes absent from output validation.

The solution is not to bulk-expand the two lists. The solution is one versioned capability contract.

---

## 2. Proposed contract model

### 2.1 CapabilitySpec extension

Retain the existing fields and add optional metadata after the existing positional fields to preserve constructor compatibility:

- input_contract;
- output_contract;
- route_contract;
- verification_policy;
- resource_profile_ref;
- risk_tier.

Existing capabilities may omit these fields during migration. An omitted contract means NOT_ADMITTED_FOR_PUBLIC_EXECUTION, not “infer the schema from required_fields”.

The exact Python type/serialization representation requires implementation review. Prefer frozen dataclasses/tuples and deterministic serialization over mutable nested dictionaries inside a frozen dataclass.

### 2.2 FieldContract

A reusable field descriptor should contain only enforceable, serializable information:

| Field | Meaning |
|---|---|
| name | Canonical JSON field name |
| value_type | number, integer, string, boolean, object, array or enum |
| required | Whether the field must be present |
| nullable | Whether explicit null is valid |
| unit | Canonical unit string where relevant |
| finite | Whether NaN/Infinity are rejected |
| minimum / maximum | Inclusive/exclusive numeric boundary, when justified |
| max_length | Maximum string/byte length |
| max_items | Maximum array items |
| max_depth | Maximum nested object/array depth |
| enum_values | Allowed enum values |
| allow_boolean_as_number | Default false |
| child_fields | Typed object fields or array item schema |
| custom_constraint_id | Named reviewed cross-field constraint, not arbitrary code supplied by data |

Constraints must be enforceable before handler execution. Do not place prose-only limits in the manifest and claim they are enforced.

### 2.3 InputContract

Contains:
- schema_version;
- ordered FieldContract tuple;
- cross_field_constraints;
- max_request_bytes;
- unknown_field_policy (reject by default);
- normalization_policy;
- unit_conversion_policy.

For linear_kinematics:
- initial_velocity_m_s: required finite number, signed, m/s;
- acceleration_m_s2: required finite number, signed, m/s²;
- time_s: required finite number, nonnegative, seconds;
- booleans rejected as numbers;
- numeric upper/lower bounds remain pending the approved educational domain;
- no implicit unit conversion unless the API explicitly supports and validates it.

### 2.4 OutputContract

Contains:
- schema_version;
- required output fields;
- optional/nullable fields;
- units;
- allowed enums/statuses;
- max collection items;
- max serialized bytes;
- finite numeric requirements;
- provenance/assumption fields.

For linear_kinematics:
- final_velocity_m_s: finite number;
- displacement_m: finite number;
- average_velocity_m_s: finite number or null when t=0;
- equations: bounded list of approved formula strings;
- assumption: bounded string;
- ok: boolean.

The output validator must check every promised output field. The current check of only final velocity and displacement is incomplete.

### 2.5 RouteContract

Contains:
- routeable: boolean;
- supported intents;
- required fields to extract;
- optional fields;
- extraction grounding policy;
- subject identity;
- route_contract_version.

It must not contain topic/chapter names. The learner's topic/question remains runtime context, not a new engine or route identity.

For linear_kinematics:
- routeable=true after schema/oracle/resource review;
- intents include calculate/solve where appropriate;
- all required values must be found in the original question;
- missing values cause clarification or generic explanation, never model-invented defaults.

QuestionRouter should receive only the current subject's capabilities whose route contract is approved and whose input schema is complete.

### 2.6 VerificationPolicy

Contains:
- verification_kind: internal_cross_check, independent_oracle, structural_only, human_review or none;
- oracle_id/reference;
- tolerance_policy_id;
- required_before_display;
- required_before_production;
- claim_scope;
- human-review requirement where applicable.

The verification policy must distinguish handler success, internal formula recomputation, independent oracle pass, source support and domain expert review. These are not interchangeable.

### 2.7 ResourceProfileRef

Contains:
- execution_class: UNASSIGNED until measured;
- benchmark_profile_ids;
- required_isolation;
- cancellation_mode;
- resource_budget_evidence_ref.

Do not put guessed CPU milliseconds, memory megabytes or concurrency numbers in the contract. Numeric budgets are derived from benchmark evidence and then referenced by version.

---

## 3. Single-source data flow

Proposed flow:

1. Subject Engine declares CapabilitySpec with typed metadata.
2. CapabilityCatalog serializes the spec, canonicalizes ordering and computes manifest_hash.
3. QuestionRouter projects only approved route contracts for the selected subject.
4. TaskPlanner checks routeability, schema version, required fields and manifest hash.
5. Runtime Admission validates input against InputContract and reserves the referenced resource profile.
6. Handler executes through the approved adapter.
7. EngineOutputValidator validates output against OutputContract and applies VerificationPolicy.
8. Teaching Delivery receives result plus machine-readable release status.
9. Evidence Dashboard joins the run with oracle, dependency and resource artifacts.

The catalogue is the declaration source. Router/validator/runtime are projections and enforcement adapters; they must not maintain independent allowlists.

---

## 4. Migration and backward compatibility

### 4.1 Additive rollout

- Append optional fields to CapabilitySpec after existing fields so existing constructors remain compatible.
- Keep required_fields as a legacy convenience during migration, but derive it from InputContract once the contract is complete.
- Keep existing manifest fields for compatibility; add schema_version and typed metadata only when present.
- Use a manifest schema version bump when serialized semantics change.
- Include the typed contract in manifest_hash so plans become stale when a schema changes.
- Do not silently infer a typed schema from required_fields.

Before implementation, inspect all CapabilitySpec constructor calls for positional version arguments and exact manifest equality tests.

### 4.2 Migration states

Each capability migrates through:
- LEGACY_REQUIRED_FIELDS_ONLY;
- INPUT_CONTRACT_DEFINED;
- OUTPUT_CONTRACT_DEFINED;
- ROUTE_CONTRACT_DEFINED;
- VERIFICATION_POLICY_DEFINED;
- RESOURCE_PROFILE_MEASURED;
- ADMISSION_ENABLED;
- PRODUCTION_ELIGIBLE.

A capability remains non-admitted until its required states are complete.

### 4.3 First-slice migration

Only physics:linear_kinematics receives the full typed contract initially. Other capabilities remain unchanged and keep their current route behavior until migrated and reviewed.

Do not automatically expose the other 57 capabilities as soon as the router begins reading CapabilityCatalog.

---

## 5. QuestionRouter generation rules

- Build the model-visible contract from the selected subject's approved routeable capabilities.
- Include field names, types, units, required/optional status and concise descriptions.
- Do not include a capability with incomplete InputContract.
- Preserve the current question-grounding check: numeric values must appear in the original question or be explicitly supplied by the learner.
- Reject extra fields, invented values and unsupported capabilities.
- Explicit subject selection scopes routing but does not force domain_query if a matching approved direct capability exists.
- If no direct capability matches, use domain_query or clarification according to the intent.
- Do not use topic/chapter-specific engine maps.

---

## 6. TaskPlanner and Runtime Admission

TaskPlanner:
- binds plan to manifest_hash and schema_version;
- rejects stale or mismatched route contracts;
- does not treat declaration presence as readiness;
- emits a planned action only if the input contract is complete.

Runtime Admission:
- validates principal/authorization;
- validates InputContract;
- enforces request bytes and complexity;
- checks dependency readiness;
- reserves concurrency/resource budget;
- enforces cancellation and execution placement;
- validates output bytes/schema;
- returns a structured AdmissionReceipt/ExecutionResult.

The existing TaskPlanner/ExecutionOrchestrator should be extended; do not create a second planner or execution registry.

---

## 7. EngineOutputValidator generation rules

- Remove the need for a separate static subject allowlist.
- Resolve OutputContract from the same manifest version used by TaskPlanner.
- Reject unknown capability or schema version.
- Validate every output field and numeric finite constraint.
- Apply the VerificationPolicy to produce a machine-readable release status.
- Internal recomputation may add a check but cannot upgrade to ORACLE_VERIFIED.
- A structural-only result cannot be described as independently correct.
- needs_review and ready_with_checks must carry explicit learner disclosure if independent_truth_verification=false.
- A capability not yet migrated remains blocked from the new public execution path rather than being auto-accepted.

---

## 8. Versioning and evidence invalidation

Any change to input field name/type/unit/range, output field/type/unit/nullability, route intents or extraction rules, verification policy, resource profile reference or handler implementation must change the relevant schema/capability version and invalidate affected evidence:
- route tests;
- planner tests;
- handler tests;
- oracle fixtures/tolerances;
- resource benchmarks;
- release decisions.

Manifest hash must cover the deterministic serialized contract, not Python function object identity or nondeterministic dictionary order.

---

## 9. Required contract tests

- deterministic serialization produces stable manifest hash;
- optional metadata absent leaves legacy specs readable;
- old positional CapabilitySpec construction remains compatible;
- typed schema rejects bool-as-number, wrong type, null, missing and extra keys;
- unit labels and conversion policy are stable;
- nested bounds are enforced before handler;
- route projection includes only complete/approved contracts;
- QuestionRouter never invents values;
- TaskPlanner rejects stale schema/manifest hash;
- OutputValidator rejects missing/extra/non-finite output fields;
- verification policy cannot promote internal check to independent oracle pass;
- resource profile remains UNASSIGNED until benchmark evidence exists;
- changing any schema field invalidates evidence.

---

## 10. Risks and trade-offs

| Risk | Mitigation |
|---|---|
| CapabilitySpec becomes a large metadata object | Use small composable immutable contracts; keep implementation-specific code out |
| Manifest grows too large for router prompt | Project only selected subject and approved routeable capabilities |
| Static allowlists migrate incompletely | Fail closed for unmigrated capability; report exact state |
| Contract version drift | Include versions in manifest hash and evidence records |
| Mutable nested dict inside frozen dataclass | Prefer frozen nested dataclasses/tuples and canonical serialization |
| New generic schema engine becomes complex | Implement only required schema primitives; use custom validators for genuinely complex domain rules |
| All 58 exposed accidentally | Route only routeable=true and evidence-gated capability rows |
| Unit conversion ambiguity | Canonical SI units first; explicit conversions only with separate tests |

---

## 11. Recommended implementation order after approval

1. Audit all CapabilitySpec constructor calls and manifest consumers.
2. Define frozen FieldContract/InputContract/OutputContract/RouteContract/VerificationPolicy types.
3. Add optional backward-compatible metadata to CapabilitySpec.
4. Expose the contract through CapabilityCatalog and stable manifest hashing.
5. Add the linear_kinematics contract only.
6. Generate its QuestionRouter projection.
7. Generate its output validator projection.
8. Add Runtime Admission before handler execution.
9. Add independent Decimal oracle and full API integration tests.
10. Add final lesson release status and UI/persistence.
11. Keep all other capability contracts in legacy/non-admitted state until individually migrated.

No application code or tests are authorized by this design document.

---

## 12. Audit limitations and next batch

This document defines a proposed schema architecture. It did not:
- inspect every CapabilitySpec constructor across all 25 engine files;
- implement FieldContract or any JSON schema;
- alter CapabilityCatalog, QuestionRouter or EngineOutputValidator;
- run tests or benchmarks;
- approve the linear_kinematics slice.

**Next batch:** perform a compatibility audit of every CapabilitySpec constructor and every manifest consumer, including tests and any serialized manifest fixtures. Then finalize the exact minimal type design and determine whether existing Pydantic models can be reused without introducing a second validation system. No code changes until owner approval.

**Current conclusion:** CapabilitySpec → CapabilityCatalog should become the one canonical contract source. Router, planner, validator and Runtime Admission should consume projections of that contract. This prevents the current 58-capability route/validator drift without creating another registry.


### Supplemental declaration-count reconciliation

The contract model applies to 108 Subject Engine CapabilitySpec instances (27 direct + 31 shared helper + 50 inherited retrieval). The three EngineRegistry tools are separate definitions today. The first vertical slice should migrate only physics:linear_kinematics; it must not automatically expose the remaining 107 Subject Engine declarations or refactor EngineRegistry.


---

## Supersession note — Pydantic model source

This document's early `FieldContract` / `InputContract` dataclass sketch in §2.2–2.4 is historical design exploration. The later decisions in document 26 and canonical baseline document 40 select **Pydantic v2 input/output model classes referenced by CapabilitySpec** as the typed schema source. Do not implement a second hand-maintained FieldContract or JSON field registry from this early sketch.

Current canonical direction:
- CapabilitySpec owns capability identity/metadata and references `input_model` / `output_model`;
- Pydantic models own typed field/null/default/nested/cross-field validation;
- CapabilityCatalog serializes the CCM and generated JSON Schema;
- route/planner/validator consume projections of that single declaration source.
