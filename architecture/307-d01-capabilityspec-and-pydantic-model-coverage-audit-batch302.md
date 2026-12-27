# D-01 Canonical Capability Contract Source Audit: CapabilitySpec and Pydantic Model Coverage — Batch 302

**Document ID:** MINDLOOM-ARCH-307  
**Research batch:** 302  
**Status:** IN_RESEARCH / DRAFT — source audit only; no models or schemas created  
**Application baseline:** main 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443 (branch ref checked during this audit)  
**Parent:** Documents 226, 238, 266, 304 and 305

---

## 1. Executive result

The D-01 recommended target is not the current implementation.

The current source has:
- a frozen five-field CapabilitySpec dataclass: capability_id, description, loader, required_fields and version;
- no Pydantic input/output model references in CapabilitySpec;
- no typed capability input/output schemas in the 25 subject engine modules inspected;
- a runtime-backed capability_catalog that emits generic placeholder schema metadata;
- four Pydantic API request models, but these describe lesson, voice and assessment HTTP requests, not the 58 engine capability contracts.

Pydantic v2 is present in requirements.txt as pydantic>=2.9.0, but package presence does not mean capability contracts use Pydantic.

**D-01 conclusion:** CapabilitySpec plus referenced Pydantic v2 input/output models is a plausible future canonical source, but it is not an existing source-of-truth implementation. The migration is a contract redesign, not merely a serializer addition. D-01 remains PENDING.

## 2. Source snapshot and audit method

The main branch endpoint returned:
- commit: 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443;
- tree: 60c7a46e0a10fffacf5b85f347ea25ff51f5c875.

The following files were fetched directly from that main ref. The audit was static: file contents were inspected; application modules, engine constructors and handlers were not imported or executed by this research step.

## 3. CapabilitySpec source contract

Source: src/engines/demand_driven_subject_engine.py  
Blob SHA: c7c86332a13e3eae19970c10f346ea555f179b51

The actual declaration is:

- capability_id: str
- description: str
- loader: CapabilityLoader
- required_fields: tuple[str, ...] = ()
- version: str = "1.0"

It is a frozen dataclass. There are no input_model_ref, output_model_ref, schema IDs, schema versions, unit definitions, field constraints, validation profile, assurance profile or resource profile fields.

declare_capability validates:
- object is a CapabilitySpec;
- capability ID is normalized non-empty text;
- description is non-empty text;
- loader is callable;
- required_fields is a tuple of non-empty strings without duplicates;
- version is non-empty text;
- duplicate capability IDs are rejected.

It does not validate typed payload values, output values, units, numeric bounds, cross-field constraints or JSON Schema compatibility.

The required_fields tuple is a presence-only field-name contract. It is not an input schema.

## 4. Capability catalog source contract

Source: src/engines/capability_catalog.py  
Blob SHA: fec7fbb5365bc224d9609f020cc9f830e32f90c7

The catalog builds generic placeholders:
- input_schema.type = object;
- input_schema.required = list of required_fields;
- input_schema.field_types = not_declared;
- output_schema.type = not_declared.

It also records:
- execution.current_target = in_process;
- execution.lazy_handler = true;
- execution.resource_profile = unmeasured;
- execution.timeout_policy = not_enforced;
- verification.status = not_assessed_by_catalog for subject declarations.

The catalog computes manifest_hash using json.dumps(sort_keys=True, separators=(",", ":")) and SHA-256. This is not an RFC 8785 JCS implementation.

Important architectural boundary: this module is not a pure static source extractor. It imports GlobalCore and build_default_registry. _subject_declarations calls GlobalCore().capability_manifest(subject), which obtains a factory and constructs the subject engine for manifest inspection. _shared_declarations calls build_default_registry().list_capabilities(). Therefore it is runtime-backed and must not be reused as the future no-import PR0 parser.

Its docstring describes demand-driven aggregation and no optional scientific package loading, but this does not make the catalog static or non-executing.

## 5. Pydantic usage found in API models

Source: api/index.py  
Blob SHA: c288ab37654eb93cd88c575644b135dcce62fdee

The module imports BaseModel and Field and defines four request models:

| Model | Contract purpose | Capability input/output schema? |
|---|---|---|
| LessonRequest | question, subject, level | no |
| LessonVoiceRequest | text, language | no |
| AssessmentGenerateRequest | session_id, optional skill_key | no |
| AssessmentSubmitRequest | question_id, selected_option, response_time_ms | no |

These models validate API transport requests. They do not reference CapabilitySpec, a capability ID, a capability-specific handler, or a typed output contract.

The requirements.txt file contains pydantic>=2.9.0 (blob SHA 90fda6a87ec984f543e9f3d4bb28be4e973110d3). This is a lower-bound dependency declaration, not an exact reproducible lock. No claim is made here about the exact version installed in a deployed environment.

## 6. 25-subject source-file scan

All 25 module paths were derived from the literal _ENGINE_MODULES mapping in src/engines/global_core.py (blob SHA 9837baf2bacd2a62941dbc33e211a4149b9768c4).

The 25 subject module files were fetched from main and searched for Pydantic imports/usages, BaseModel subclasses, model_validate, TypeAdapter and model_json_schema references. None of the 25 subject module files contained these Pydantic capability-schema constructs.

| Subject module | Blob SHA (abbreviated) | CapabilitySpec calls | Pydantic capability models |
|---|---|---:|---:|
| astronomy_engine.py | f1b1b879 | 1 | 0 |
| bangla_engine.py | 41193fce | 1 | 0 |
| biology_engine.py | adc6aa59 | 1 | 0 |
| chemistry_engine.py | 8afcae3d | 3 | 0 |
| economics_engine.py | c244114a | 2 | 0 |
| electronics_engine.py | 35d01b87 | 1 | 0 |
| english_engine.py | cf2879ed | 1 | 0 |
| geography_engine.py | 04b64cf1 | 2 | 0 |
| ict_engine.py | 1beb39a7 | 3 | 0 |
| mathematics_engine.py | 8db1df83 | 1 | 0 |
| music_engine.py | 2906f41f | 1 | 0 |
| physics_engine.py | 532ac166 | 3 | 0 |
| statistics_engine.py | 7525f6e4 | 6 | 0 |
| history_engine.py | af35bcd4 | 0 | 0 |
| computer_science_engine.py | 0f57e1e9 | 1 | 0 |
| business_management_engine.py | b44b86f5 | 0 | 0 |
| accounting_finance_engine.py | a7eb75db | 0 | 0 |
| psychology_engine.py | ac2f7ac6 | 0 | 0 |
| sociology_anthropology_engine.py | ef2135ee | 0 | 0 |
| political_science_engine.py | 73f5ceb2 | 0 | 0 |
| philosophy_ethics_engine.py | 8afee32b | 0 | 0 |
| law_engine.py | 9aa4c261 | 0 | 0 |
| engineering_engine.py | c4e6e7fd | 0 | 0 |
| health_sports_science_engine.py | 1a5395f1 | 0 | 0 |
| arts_design_engine.py | cce08edf | 0 | 0 |
| **Total** | 25 modules | **27** | **0** |

The 27 direct CapabilitySpec calls match the earlier source inventory count for direct declarations. Nine subject modules have no direct CapabilitySpec call in their module file; they rely on shared/inherited declarations or other registration structure. This is not a claim that those nine subjects have no capabilities.

The scan is a targeted text/static-source check of the 25 declared engine module files, not a proof that no Pydantic model exists anywhere else in the repository. It is sufficient to establish that the 25 engine modules do not currently declare the capability-specific Pydantic models proposed by D-01.

## 7. Pilot capability implications

### Physics linear_kinematics

Source: src/engines/physics_engine.py  
Blob SHA: 532ac1668edc4c65babfef0f270a6125536a85d2

The declaration uses:
- capability ID linear_kinematics;
- loader lambda returning _kinematics;
- required fields initial_velocity_m_s, acceleration_m_s2, time_s.

The handler itself checks bool rejection, finite numeric values and non-negative time, then computes final velocity and displacement. These rules exist inside handler code, not in a reusable typed input model. Output keys and assumptions are returned in a dict; no output model is referenced.

### ICT base_conversion

Source: src/engines/ict_engine.py  
Blob SHA: 1beb39a7851f794cff321f6fb0410d99ac65f372

The declaration uses:
- capability ID base_conversion;
- loader lambda returning _convert;
- required fields value, source_base, target_base.

The handler converts value/source_base/target_base to strings, then parses bases with int(), validates a bounded string and allowed bases, and returns a dict. There is no Pydantic model, explicit JSON schema, typed field metadata or output model. In particular, the current handler's coercion behavior must be considered before a future strict model is introduced; model strictness can change accepted inputs and must be compatibility-tested.

These two examples show that the recommended pilot contracts require deliberate extraction of current handler constraints, not just a generated schema from required_fields.

## 8. Contract coverage status

| Contract dimension | Current source evidence | Status |
|---|---|---|
| Capability identity | capability_id string in CapabilitySpec | present |
| Description/version | text fields | present |
| Handler binding | zero-arg loader callable | present, runtime callable |
| Required field names | tuple[str, ...] | present |
| Field types | not declared by CapabilitySpec/catalog | absent |
| Numeric/string bounds | embedded in handler bodies, inconsistent per handler | partial and not centralized |
| Units/dimensions | often expressed in field names and output labels | not schema-owned |
| Cross-field constraints | embedded in handlers | not centralized |
| Input model reference | no field in CapabilitySpec | absent |
| Output model reference | no field in CapabilitySpec | absent |
| Output schema validation | general dict/ok checks in runtime paths | not capability-typed |
| Schema versioning | CapabilitySpec version only | partial; no separate input/output versions |
| Routing disposition | separate router/validator lists | not canonicalized in CapabilitySpec |
| Assurance profile | catalog says not assessed | absent from CapabilitySpec |
| Resource profile | catalog marks unmeasured | absent from CapabilitySpec |
| Dependency profile | separate readiness mechanisms | not referenced by CapabilitySpec |
| Canonical JCS digest | catalog uses json.dumps | absent |

## 9. D-01 technical options

### Option A — Extend CapabilitySpec with code-owned model references

- preserve existing positional fields and constructor behavior;
- append optional input_model_ref/output_model_ref as keyword-only fields or a versioned extension;
- require strict Pydantic v2 models for newly migrated executable capabilities;
- model references remain code-owned and are never serialized as Python objects;
- generate Draft 2020-12 JSON Schema as a projection;
- absent models mean declaration_only or BLOCKED, never a permissive generic object.

This most closely matches the recorded D-01 default.

### Option B — Separate versioned contract registry

- keep CapabilitySpec minimal and backwards compatible;
- add a separate immutable contract registry keyed by canonical capability identity;
- generate the CCM by joining declaration and contract records;
- require exact one-to-one relationship and digest binding.

This avoids expanding a heavily used dataclass but creates a second source that must be generated or strictly governed. It is safe only if no independently edited duplicate fields exist.

### Option C — JSON Schema as editable source

- maintain JSON Schema files as the primary contract;
- generate Python validators/types and TypeScript types from them;
- use a strict schema registry with explicit dialect and meta-schema validation.

This is language-neutral but differs from the recorded D-01 default. It requires a toolchain decision and compatibility tests for Python/TypeScript validators.

No option is approved by this document.

## 10. Compatibility and migration hazards

- CapabilitySpec is frozen and likely has positional constructor consumers; adding required positional fields would break declarations.
- Existing handlers often accept Python dicts and perform their own coercion. Pydantic strict validation may reject previously accepted strings/integers or alter error surfaces.
- Existing required_fields only checks presence in execute; it does not reject extra keys.
- Output handlers return heterogeneous dicts. One generic output model would be too weak; a generic object schema would falsely imply typed validation.
- Optional/null/default semantics must be recovered from actual handler code and tests.
- Unit names in keys are not enough to validate dimensional correctness.
- Pydantic validation of Python objects and JSON input may differ; the exact validation entry point must be pinned and tested.
- Generated JSON Schema can be incomplete for domain-specific cross-field constraints unless those are expressed and verified separately.
- Existing API Pydantic models should not be reused as capability models merely because they already exist.

## 11. Required next evidence

Before D-01 can be approved:
1. produce a per-capability matrix for all 58 declarations: input field/type/bounds/unit/default/nullability, output fields/types, cross-field constraints and source spans;
2. inspect all 58 handler bodies and all direct/integrated tests;
3. distinguish field constraints encoded in handlers from constraints actually enforced at ingress;
4. compare Pydantic model references in CapabilitySpec versus a separate generated registry, including compatibility impact;
5. specify exact strict JSON/Python validation entry point and duplicate-key/non-finite boundary;
6. define schema versioning, backward compatibility and error-envelope behavior;
7. demonstrate schema generation and meta-schema validation for the two proposed pilots without changing runtime routes;
8. prove generated schema digest determinism across Python and TypeScript;
9. keep oracle correctness, resource admission and route eligibility as separate evidence dimensions.

## 12. Findings

- D01-001 — CapabilitySpec has no input/output model references.
- D01-002 — 25/25 subject module files have no capability-specific Pydantic model declarations/usages in the inspected source.
- D01-003 — capability_catalog emits placeholder field_types=not_declared and output_schema.type=not_declared.
- D01-004 — capability_catalog is runtime-backed; it constructs subject engines and the shared registry, so it cannot be used as the future static-only PR0 parser.
- D01-005 — four API BaseModel request classes exist, but none is a capability input/output contract.
- D01-006 — Pydantic is declared in requirements.txt as a lower bound, not an exact lock.
- D01-007 — the two proposed pilots contain meaningful validation inside handlers that is not expressed as reusable typed model contracts.

## 13. Current status

- D-01: PENDING — recommended architecture is future target, not current implementation.
- D-01–D-14: PENDING.
- Architecture freeze: NOT APPROVED.
- PR0 implementation: NOT AUTHORIZED.
- No Pydantic models, JSON Schemas, dependencies, tests, source or CI changes.

## 14. Next batch

**Batch 303 — D-02 Retrieval Identity Audit: domain_query and knowledge_search Behavioral Equivalence.**

- Compare both declarations, handler bindings, call paths, router semantics, validator behavior and tests.
- Determine whether they are true aliases or distinct behaviors under current source.
- Separate source evidence from the owner choice to deprecate/alias one identity.
- Documentation-only; no ID removal, routing change, code, tests or migration.
