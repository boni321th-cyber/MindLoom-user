# 25 — CapabilitySpec Constructor & Manifest Consumer Compatibility Audit

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** Canonical Contract Compatibility Audit  
**Document ID:** MINDLOOM-CAPABILITYSPEC-COMPAT-025  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — source audit only; no metadata types added  
**Parent documents:** 00–24 architecture documents  
**Repository:** boni321th-cyber/MindLoom-user  
**Branch:** docs/mindloom-architecture-plan  
**Scope:** all 25 Subject Engine module patterns, CapabilitySpec construction sites, shared helper registration, inherited retrieval declarations, catalogue consumers, manifest hash/cache behavior and tests that depend on current manifest shape.  
**Change type:** Documentation only. No application code, tests, schema, dependency, database, merge or deployment changed.

---

## 0. Executive findings

The compatibility audit confirms the proposed canonical-contract direction can be additive, but the contract surface is larger than the 58 domain capability IDs:

- 25 Subject Engine identities.
- 27 direct domain capability definitions across 14 direct-declaration modules.
- 31 shared-helper definitions registered centrally and delegated by 11 Subject Engine modules.
- 50 inherited retrieval capability instances (domain_query + knowledge_search, two per Subject Engine).
- 108 Subject Engine CapabilitySpec instances in total (27 + 31 + 50).
- 3 additional callable shared tools in EngineRegistry, defined outside CapabilitySpec.

CapabilitySpec can be extended without changing the existing positional field order if new optional fields are appended after version. In the inspected direct-engine, base-class and shared-helper constructor sites, required_fields is passed by keyword or as the fourth argument, and version is passed by keyword/default. No fifth positional version argument was observed in those inspected source sites. A repository-wide automated grep is still required immediately before implementation.

The most important architectural issue is not constructor compatibility. It is that CapabilityCatalog consumes CapabilitySpec manifests, while QuestionRouter and EngineOutputValidator maintain separate static lists and do not consume the catalogue.

---

## 1. Complete declaration ownership

### 1.1 Fourteen direct-declaration modules (27 domain capabilities)

1. astronomy_engine.py
2. bangla_engine.py
3. biology_engine.py
4. chemistry_engine.py
5. computer_science_engine.py
6. economics_engine.py
7. electronics_engine.py
8. english_engine.py
9. geography_engine.py
10. ict_engine.py
11. mathematics_engine.py
12. music_engine.py
13. physics_engine.py
14. statistics_engine.py

These modules declare domain-specific CapabilitySpec entries. Existing construction patterns use the original four positional fields or required_fields keyword and pass version by keyword/default.

### 1.2 Eleven shared-helper delegating modules (31 domain capabilities)

1. accounting_finance_engine.py
2. arts_design_engine.py
3. business_management_engine.py
4. engineering_engine.py
5. health_sports_science_engine.py
6. history_engine.py
7. law_engine.py
8. philosophy_ethics_engine.py
9. political_science_engine.py
10. psychology_engine.py
11. sociology_anthropology_engine.py

These modules call register_discipline_capabilities(self). They do not declare their 31 calculator/analysis functions independently in each subject module. The shared registration function in cross_discipline_capabilities.py creates the CapabilitySpec instances from one central handler/required-field mapping.

This is a useful central ownership boundary. Add schema metadata there rather than duplicating helper definitions across 11 Subject Engines.

### 1.3 Inherited retrieval declarations (50 instances)

SourceGroundedSubjectEngine.__init__ declares:
- domain_query;
- knowledge_search.

Every one of the 25 Subject Engines inherits these two declarations, yielding 50 subject-scoped instances. The two capabilities use required_fields=("query",) and version="1.0".

They are separate from the 58 domain-specific capability IDs and must not be double-counted as additional subject engines.

### 1.4 Separate EngineRegistry tools (3)

EngineRegistry builds three callable shared tools:
- safe_arithmetic;
- symbolic_math;
- graph_engine.

These are not declared through the Subject Engine CapabilitySpec path. CapabilityCatalog imports them through a separate adapter. A future common contract model should be reusable by these tools, but the first linear-kinematics slice should not refactor EngineRegistry unnecessarily.

---

## 2. CapabilitySpec compatibility

Current dataclass field order:
1. capability_id
2. description
3. loader
4. required_fields
5. version

### 2.1 Safe additive rule

If approved, append optional metadata after version. Do not insert new fields before required_fields or version.

Proposed optional fields:
- input_contract;
- output_contract;
- route_contract;
- verification_policy;
- resource_profile_ref;
- risk_tier.

Default for absent metadata must be explicit and fail-closed for public admission. Existing handler execution in tests may continue through the legacy path until migration, but the production API must not infer a complete schema from required_fields.

### 2.2 Type/immutability concern

CapabilitySpec is frozen, but a frozen dataclass containing ordinary nested dicts is not deeply immutable. Do not put mutable schema dicts directly into the spec without a defensive-copy/canonicalization policy.

Preferred approach:
- frozen FieldContract/InputContract/OutputContract/RouteContract/VerificationPolicy dataclasses;
- tuples for ordered fields and constraints;
- deterministic conversion to plain JSON-compatible dictionaries in capability_manifest();
- canonical sorted serialization before hashing.

### 2.3 Manifest return annotation

CapabilitySpec.capability_manifest is annotated as returning list[dict[str, str]], but required_fields is serialized as a list. The annotation is already inaccurate. When adding nested schema metadata, update it to a suitable JSON-value type such as dict[str, Any] or a dedicated manifest TypedDict.

Do not rely on static type annotation alone for runtime validation.

---

## 3. Manifest consumers and independent contract surfaces

| Component | Current behavior | Consumes canonical manifest? | Compatibility requirement |
|---|---|---:|---|
| Subject Engine CapabilitySpec | Owns id, description, loader, required_fields, version | Source | Add optional fields without shifting existing positional arguments |
| GlobalCore.capability_manifest | Instantiates Subject Engines and collects their manifests | Yes | Preserve legacy manifest entries and deterministic ordering |
| CapabilityCatalog | Builds subject declarations, adds shared registry tools, hashes catalogue | Yes | Include typed metadata and schema versions in canonical hash |
| TaskPlanner | Reads CapabilityCatalog and binds plan to manifest hash | Yes | Reject incomplete/stale schema versions |
| ExecutionOrchestrator | Revalidates plan against catalogue and executes handlers | Yes | Add Runtime Admission without changing plan identity silently |
| QuestionRouter | Uses hard-coded _ENGINE_CONTRACTS | No | Replace/projection-generate from approved route contracts |
| EngineOutputValidator | Uses hard-coded _SUBJECT_ENGINE_CAPABILITIES | No | Replace/projection-generate from output contracts and verification policy |
| EngineRegistry | Defines three global tools separately | Separate adapter | Keep current behavior; do not force a broad refactor into first slice |
| API library health | Reads catalogue/registry summary | Yes, read model | Do not treat catalogue presence as live readiness |

This is the core compatibility defect: planner and orchestrator consult the catalogue, but router and output validator independently maintain allowlists.

---

## 4. Cache and manifest-hash behavior

CapabilityCatalog uses cached declaration builders for subject and shared declarations. The resulting catalogue includes:
- schema version;
- declarations;
- aliases;
- dependency/readiness metadata;
- manifest hash.

Implications:
- new contract fields must be included in deterministic manifest serialization and hash;
- cached declarations will not observe in-process mutation after first build;
- deployment restart clears process-local caches, but tests need explicit cache isolation/clear behavior;
- schema changes must invalidate prior plans and evidence;
- do not use Python object identity or unordered nested mappings in the manifest hash.

No public cache invalidation API was identified in the inspected catalogue module. Add a narrow test-only or controlled invalidation function if dynamic registry mutation is required; otherwise treat the catalogue as immutable for the process lifetime.

---

## 5. Existing test compatibility

### 5.1 tests/test_capability_catalog.py

Current assertions cover:
- all 25 Subject Engine declarations;
- 58 domain-specific capability count;
- inherited retrieval declarations;
- 3 shared registry tools;
- alias/canonical identity;
- resource profile remaining unmeasured;
- verification status remaining not verified;
- deterministic manifest hash.

If only Physics linear_kinematics receives typed metadata, existing Chemistry unmeasured assertions should remain valid. Add new assertions for the one migrated capability; do not weaken existing tests to accommodate missing evidence.

### 5.2 tests/test_global_core_manifest.py

The fake engine returns a legacy manifest shape with required_fields and version. The catalogue should remain able to read this legacy shape during migration. Missing optional metadata must become explicit NOT_DEFINED/NOT_ADMITTED state, not a guessed schema.

### 5.3 tests/test_subject_engine_batch.py

Tests all 25 engines expose the inherited shared source capabilities and their expected manifest behavior. Preserve these tests and extend them to prove the new optional contract metadata does not break legacy engines.

### 5.4 tests/test_cross_discipline_capabilities.py

Tests the shared helper registry/handlers. The 31 helper definitions are centrally constructed in register_discipline_capabilities. When helper schemas are migrated, add schema/manifest tests there rather than duplicating tests in all 11 subject modules.

### 5.5 Router and validator tests

- test_question_router.py tests the static QuestionRouter contract and value grounding.
- test_output_validator.py tests the static output allowlist and selected validation branches.
- test_task_planner.py tests catalogue-bound planning.
- test_engine_lesson_context.py tests prompt/context propagation.

These tests currently prove separate surfaces, not that router and validator derive from the same CapabilitySpec metadata.

---

## 6. First-slice compatibility design

For physics:linear_kinematics only:

1. Add optional immutable input/output/route/verification metadata to CapabilitySpec after the existing version field.
2. Add the metadata to the existing PhysicsEngine CapabilitySpec declaration.
3. Keep all other 107 Subject Engine CapabilitySpec instances unchanged and explicitly legacy/non-admitted for the new contract path.
4. Have CapabilityCatalog serialize the typed fields and include them in manifest_hash.
5. Generate only the linear_kinematics QuestionRouter projection from the catalogue; preserve legacy contracts for other current routes during the transition.
6. Generate only the matching EngineOutputValidator projection from the same manifest/schema version.
7. Add Runtime Admission before the handler call.
8. Add tests for old constructors, old fake manifests, manifest hash changes and route/validator parity.

Do not automatically route all 31 shared helpers or 50 retrieval declarations through the new validator just because the schema model exists.

---

## 7. Required repository-wide pre-implementation check

Immediately before implementation, run an exact source search for:
- CapabilitySpec(
- capability_manifest(
- required_fields
- _ENGINE_CONTRACTS
- _SUBJECT_ENGINE_CAPABILITIES
- CATALOG_SCHEMA_VERSION
- manifest_hash

Review every hit in:
- all source modules;
- API code;
- tests;
- scripts/benchmarks;
- any serialized JSON fixtures or docs that compare exact manifests.

This audit has reviewed the 14 direct-declaration modules, 11 helper-delegating modules, SourceGroundedSubjectEngine, cross_discipline_capabilities, CapabilityCatalog, GlobalCore, TaskPlanner, ExecutionOrchestrator, QuestionRouter, EngineOutputValidator and selected manifest tests. It is not a substitute for the final automated repository-wide grep before a code change.

---

## 8. Open compatibility risks

| Risk | Severity | Required treatment |
|---|---|---|
| Existing constructor positional compatibility | Medium | Append optional fields after version; add compatibility test |
| Legacy fake manifests omit new fields | Medium | Normalize to explicit legacy/non-admitted state |
| CapabilityCatalog cache masks changed metadata | Medium | Immutable process-lifetime catalogue or explicit invalidation |
| Static router/validator lists drift from metadata | Critical | Generate both from the same canonical manifest |
| 50 inherited retrieval specs also need route/output policy | High | Migrate separately; do not assume query-only required_fields is sufficient |
| 31 helper schemas live in one central registration map | High | Add metadata there once; preserve subject-scoped IDs |
| 3 EngineRegistry tools use separate declarations | Medium | Reuse common contract type later; no forced first-slice refactor |
| Manifest hash changes invalidate planner/test fixtures | Medium | Version and regenerate fixtures deliberately |
| Deeply mutable nested schema objects | Medium | Frozen types and canonical serialization |

---

## 9. Conclusions

- CapabilitySpec is a suitable canonical source for Subject Engine capabilities.
- CapabilityCatalog is the correct serialization/hash layer.
- QuestionRouter and EngineOutputValidator should become projections of the same capability contract, not independent allowlists.
- The schema model must account for 108 Subject Engine capability instances (58 domain + 50 inherited retrieval) and recognize the three separate EngineRegistry tools.
- Additive optional fields after version preserve the observed constructor patterns.
- The first slice should migrate only linear_kinematics and leave all other capability execution behavior unchanged until individually approved.

No code, test, schema or dependency change was made.
