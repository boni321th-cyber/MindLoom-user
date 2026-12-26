# Report-Only CCM Inventory and Two-Pilot Source-Impact / Compatibility Checklist

**Document ID:** MINDLOOM-ARCH-PILOTS-227  
**Research batch:** 222  
**Status:** IN_RESEARCH / DRAFT — report and source-impact design only; no code/schema artifact generated  
**Source baseline:** main HEAD 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Parent:** Document 226 — Batch 221 canonical identity and routeability remediation

## 1. Executive decision

The first implementation-adjacent deliverable should be a **report-only CCM inventory** generated from the current repository, not a live router switch and not a hand-maintained JSON file.

The first schema pilot pair remains:
- physics:linear_kinematics;
- ict:base_conversion.

These two already exist in the source and direct execution matrix. Earlier research (Documents 130, 121, 124 and 135) already defined conceptual input/output schemas, adapter mappings and strict transport requirements. Reuse those decisions; do not invent a second pilot architecture.

No Pydantic model, schema, generated CCM, adapter, dependency, test or source change is created by this batch.

## 2. Source inventory: exact first-slice files

### 2.1 Capability declaration and lazy execution

| File | Current role | First-slice impact | Compatibility requirement |
|---|---|---|---|
| src/engines/demand_driven_subject_engine.py | CapabilitySpec dataclass, lazy loading, required-field precheck, execution result | Add optional Pydantic input/output model references and policy metadata only after constructor compatibility review | Preserve current positional field order and defaults; append optional fields after version or use a separate keyword-only extension; old constructor tests must remain green |
| src/engines/source_grounded_subject_engine.py | Adds inherited domain_query and knowledge_search | Attach one typed retrieval schema and canonical alias metadata | Keep one retrieval implementation; do not duplicate _search_knowledge |
| src/engines/physics_engine.py | Physics declarations and _kinematics handler | Reference PhysicsLinearKinematicsInput/Output models; add a server-owned adapter mapping | Keep handler behavior and current legacy output until all consumers migrate |
| src/engines/ict_engine.py | ICT declarations and _convert handler | Reference BaseConversionInput and v2 output adapter models | Do not pass strings through int coercion in canonical input; preserve old response projection during compatibility window |
| src/engines/cross_discipline_capabilities.py | 31 shared-registration subject handlers | No pilot code change, but report inventory must include all 31 declarations | Do not clone handlers or put topics inside this shared module |
| src/engines/engine_registry.py | Three shared callable handlers | Future shared models must be referenced by each EngineCapability/adapter | Preserve callable-only registry and duplicate-name protection |

### 2.2 Manifest and execution consumers

| File | Current role | Required future responsibility |
|---|---|---|
| src/engines/capability_catalog.py | declarations_only catalogue; hand-builds field-name schemas; computes sorted JSON hash | Generate CCM from CapabilitySpec + Pydantic models; report missing schemas; preserve lazy manifest-only behavior |
| src/engines/global_core.py | 25 factories, aliases, manifest, route | Resolve canonical subject and scope-qualified CapabilityRef before local handler dispatch |
| src/engines/question_router.py | _ENGINE_CONTRACTS and _ALLOWED_SUBJECTS hardcoded | Consume generated selectable IDs and schemas; preserve field-level provenance; no independent list |
| src/engines/task_planner.py | builds plan from route and catalogue hash | Store canonical ID, schema refs/digests and policy digests; no bare-name-only actions |
| src/engines/execution_orchestrator.py | validates plan and executes candidates | Recheck CCM/schema/adapter digests; create ExecutionReceipt; pass canonical ref through |
| src/engines/output_validator.py | _SUBJECT_ENGINE_CAPABILITIES and special recomputation branches | Dispatch by generated validation_profile_id and canonical CapabilityRef; accept ExecutionReceipt |
| api/index.py | LessonRequest, /api/lesson, explicit subject override, persistence/fallback | Strict raw-body parser, canonical subject resolution, subject-constrained routing, explicit fallback policy and versioned assurance response |

### 2.3 Existing tests and CI consumers

| File | Existing proof | Required additions |
|---|---|---|
| tests/test_demand_driven_subject_engine.py | lazy load, required fields, constructor and invalid output behavior | model reference compatibility, input model validation before loader, output model validation, disabled/missing model behavior |
| tests/test_global_core_manifest.py | 25 engine manifest behavior | stable qualified IDs, no optional imports, alias resolution and manifest determinism |
| tests/test_capability_catalog.py | declarations_only, shared callables, alias and stable current hash | generated CCM, Pydantic/JSON Schema parity, duplicate scope report, immutable digest golden vectors |
| tests/test_question_router.py | router candidate and grounding behavior | generated route projection, explicit subject preservation, exact field provenance, structured-only rejection |
| tests/test_task_planner.py | plan shape and manifest hash | canonical ID/schema/policy digests, stale plan and alias behavior |
| tests/test_output_validator.py | selected allowlist/recompute paths | generated validation profiles, schema mismatch, receipt binding, independent oracle vs internal consistency |
| tests/test_subject_engine_capability_matrix.py | 55 direct execution cases | add molecule_analysis, chemical_equilibrium and one_sample_t_test; preserve all existing cases |
| tests/test_engine_registry.py | three shared callables | shared Pydantic input/output models and canonical shared IDs |
| GitHub Actions migration-validation job | focused voice ownership migration test | separate full migration-chain job; not part of pilot CCM report-only stage |

## 3. Two-pilot contract crosswalk

### 3.1 physics:linear_kinematics

**Current input fields**
- initial_velocity_m_s;
- acceleration_m_s2;
- time_s.

**Current handler behavior**
- rejects bool values;
- converts values to float;
- rejects non-finite values;
- requires time_s >= 0;
- constant one-dimensional acceleration;
- output includes final_velocity_m_s, displacement_m, average_velocity_m_s;
- average_velocity_m_s is null when time_s == 0;
- current output includes free-form equations and assumption strings.

**Existing target input model**
- strict finite numeric values;
- explicit units m/s, m/s² and s;
- time nonnegative;
- raw learner numeric lexeme and unit evidence remain in the separate QuantityEvidence path;
- no invented upper magnitude limit; operational bounds must come from a measured/approved resource and numerical-domain profile.

**Existing target output adapter**
- keep exact numeric result fields;
- replace free-form formula strings with stable formula IDs:
  - KINEMATICS_FINAL_VELOCITY_CONSTANT_ACCELERATION_V1;
  - KINEMATICS_DISPLACEMENT_CONSTANT_ACCELERATION_V1;
- replace free-form assumption with stable assumption ID:
  - KINEMATICS_ONE_DIMENSIONAL_CONSTANT_ACCELERATION_V1;
- t=0 requires displacement=0 and average velocity=null;
- t>0 requires finite average velocity equal to displacement/time under a fixed documented tolerance;
- echoed inputs must match normalized inputs.

**Compatibility risk**
The current output validator and AIEngine teaching-context formatter consume current field names and equation/assumption strings. Do not replace the handler output in-place until all consumers are mapped. Prefer an adapter that produces output v2 alongside a legacy projection; switch consumers behind a per-capability flag, then remove the legacy projection only after parity and rollback window.

**Correctness evidence**
- existing internal recomputation is not an independent oracle if it repeats the same formulas and float order;
- use the existing exact QuantityEvidence/formula contract (Document 40) and independently implemented rational/fraction golden vectors;
- test t=0, positive time, negative acceleration, sign combinations, extreme finite values and output overflow;
- verify formula IDs and assumptions cannot be model-authored.

### 3.2 ict:base_conversion

**Current input fields**
- value;
- source_base;
- target_base.

**Current handler behavior**
- stringifies value/source_base/target_base before parsing;
- value length 1..4096;
- bases 2, 8, 10, 16;
- digit grammar depends on source base;
- negative signs are rejected;
- leading zeros are accepted;
- output decimal is an arbitrary-precision Python int; result uses uppercase digits.

**Canonical input model**
- value is a string, maxLength 4096, non-empty;
- source_base and target_base are integers, enum [2,8,10,16];
- reject booleans and numeric-string bases;
- reject unknown fields;
- explicit policy for surrounding whitespace (either reject or one deterministic trim step);
- no Bengali digit conversion until a separately specified number-system/locale contract exists.

**Output adapter v2**
- decimal_text is a canonical decimal string (not JSON number);
- result is uppercase target-base string;
- source_base and target_base are integers;
- target-base output grammar is conditional on target_base;
- exact max lengths must be verified: 16^4096−1 yields up to 4,934 decimal digits and 16,384 binary digits;
- do not serialize the huge Python integer as a JSON number across language boundaries.

**Compatibility risk**
Existing handler output uses decimal:int; previous tests/validator/AIEngine may expect that key. Keep a v1 legacy adapter during migration and make v2 explicit by output schema version. Never silently change decimal's type.

**Correctness evidence**
Use an independent digit-by-digit reference algorithm, not the production handler or the same int()/divmod() code path. Test all 16 base pairs, zero, leading zeros, mixed-case hex, invalid digit, empty input, 4,096/4,097 boundary, maximum output lengths and round-trip conversion.

## 4. Report-only CCM inventory artifact

### 4.1 Purpose
The report is a deterministic read-only snapshot of what source declares today. It must not:
- modify QuestionRouter or validator;
- enable a capability;
- execute any handler;
- import optional scientific packages;
- invoke an AI model;
- infer a missing schema from a description;
- mark a capability production-ready.

### 4.2 Proposed artifact
A CI-generated JSON report, published as a build artifact rather than manually edited source. Proposed filename: ccm-inventory-report.json.

Required fields:
- report_schema_version;
- source_commit;
- generator_version;
- canonical_subjects[] and aliases[];
- subject_declaration_count;
- inherited_declaration_count;
- subject_specific_declaration_count;
- shared_callable_count;
- all capability records with canonical_id, scope, owner, local ID, declaration version, loader binding status, required_fields, input_model_ref, output_model_ref, route disposition, validation profile, assurance profile, dependency profile and resource profile;
- duplicate bare IDs with qualified scopes;
- aliases and alias_of mappings;
- router current-set and validator current-set snapshots;
- missing router/validator IDs;
- direct test case coverage IDs;
- integrated test coverage IDs;
- schema generation state;
- dependency readiness state;
- resource measurement state;
- explicit NOT_PRODUCTION_READY status for records without required evidence.

The report must derive counts from source and never embed expected counts as code constants. The known 25/108/3/111 counts are cross-check expectations, not hardcoded generator inputs.

### 4.3 Determinism and provenance
- source_commit is explicit;
- generated_at may be displayed but is excluded from the content digest;
- records sorted by canonical ID;
- schema/adapter refs are stable;
- digest uses the selected canonical JSON method and golden vectors;
- no secrets, personal data, raw learner questions or private source content;
- generation must not instantiate optional handlers or change runtime cache state.

### 4.4 Report acceptance
- two clean builds from same commit produce identical content digest;
- no optional dependency imports during report generation;
- exactly 25 canonical subject factories enumerated;
- all 108 current subject-scoped declarations represented, with retrieval alias status explicit;
- all 3 shared callable registry entries represented;
- all duplicate bare names show their qualified scopes;
- route/validator drift is visible and deterministic;
- missing schemas are reported as missing, never filled with placeholders;
- report output does not alter API/runtime behavior.

## 5. File-level compatibility checklist for the two pilots

### 5.1 Before adding Pydantic models
- [ ] Inventory every CapabilitySpec constructor call and confirm positional argument order.
- [ ] Inventory every capability_manifest consumer.
- [ ] Inventory capability_catalog consumers and tests.
- [ ] Inventory all reads of physics linear_kinematics output keys.
- [ ] Inventory all reads of ICT base_conversion decimal/result fields.
- [ ] Inventory output-validator branches and lesson-context formatting.
- [ ] Record current golden outputs and exact test fixtures.
- [ ] Confirm no optional library import is introduced by schema model imports.
- [ ] Decide contract/schema/implementation version numbers.

### 5.2 Before switching validation
- [ ] Validate Pydantic model against actual handler inputs.
- [ ] Validate generated JSON Schema against Draft 2020-12 meta-schema.
- [ ] Compare Pydantic and JSON Schema acceptance for the same golden corpus.
- [ ] Test Python strict validation path, including bool/int/float and null/missing.
- [ ] Test raw JSON duplicate keys, NaN/Infinity, invalid UTF-8 and oversized body at ASGI boundary.
- [ ] Test unknown fields and nested unexpected keys.
- [ ] Test output model against actual handler outputs.
- [ ] Verify old output adapter remains compatible.
- [ ] Verify adapter/contract digest changes invalidate old receipts.
- [ ] Verify manifest generation does not load handlers or optional packages.

### 5.3 Before routing canary
- [ ] Router candidate is canonical ID, not bare name.
- [ ] Explicit selected subject is preserved and only constrains subject.
- [ ] Required values are field-semantically grounded.
- [ ] Missing values produce clarification, not guessed defaults.
- [ ] Planner binds manifest/schema/policy digests.
- [ ] GlobalCore validates scope and Pydantic input before handler load.
- [ ] Validator receives canonical CapabilityRef and ExecutionReceipt.
- [ ] Independent oracle receipt is present where required.
- [ ] Lesson context and API response preserve assumptions/units/warnings.
- [ ] UI does not label internal consistency as independent verification.
- [ ] Per-capability kill switch and rollback path pass.

## 6. Pilot dependency and deployment considerations

- Python target is 3.12.
- Current requirements.txt has lower-bound FastAPI/Pydantic/Uvicorn/Groq versions; no exact lock file was found in the source tree.
- Pydantic is already a direct runtime dependency; avoid adding a second schema runtime unless a measured need exists.
- JSON Schema meta-schema validation can be a development/CI dependency, not a production runtime dependency.
- RFC 8785 implementation must be pinned and cross-language golden-tested before digest enforcement.
- Optional science libraries remain demand-loaded and are not imported by CCM inventory generation.
- Render Free resource limits remain a separate admission concern; a valid schema does not make a heavy handler safe for in-process execution.

## 7. Implementation branch gate

No implementation branch should be opened until the owner approves:
1. canonical source (CapabilitySpec + Pydantic v2 models);
2. exact two-pilot output compatibility policy;
3. retrieval canonicalization (knowledge_search vs domain_query);
4. strict JSON parser and ASGI body limiter;
5. exact dependency lock strategy;
6. report-only CCM output format and digest algorithm;
7. subject selection must constrain rather than force domain_query;
8. no fail-open after schema enforcement;
9. staged rollout and rollback.

The first implementation PR must be report-only: no runtime route switch, no schema enforcement switch, no output behavior change, no database migration.

## 8. Status and next work

This is a source-file impact and compatibility specification. The report-only CCM artifact has not been generated. The two Pydantic pilot models have not been created. No source, test, dependency, parser, API, database, migration, merge or deployment changed.

**Status remains IN_RESEARCH / DRAFT.**

**Next:** Batch 223 — produce the owner decision record and exact report-only CCM generation acceptance protocol; if owner approval is absent, continue with static evidence/consumer tracing and do not open an implementation branch.
