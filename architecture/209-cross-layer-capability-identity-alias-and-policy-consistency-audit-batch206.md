# Cross-Layer Capability Identity, Alias and Policy Consistency Audit

**Document ID:** MINDLOOM-ARCH-CONSISTENCY-209  
**Research batch:** 206  
**Status:** IN_RESEARCH / DRAFT — static source audit; no runtime parity test executed  
**Source baseline:** main HEAD 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443

## 1. Executive finding

The earlier inventory counted 58 engine-specific declarations but did not include the two inherited capabilities registered by SourceGroundedSubjectEngine. The complete effective inventory is therefore:

- 25 dedicated subject engines;
- 50 inherited subject-scoped capabilities (25 × domain_query + 25 × knowledge_search);
- 58 subject-specific capabilities declared by the 25 engine modules;
- **108 effective subject-scoped declarations**;
- 3 callable shared EngineRegistry capabilities (safe_arithmetic, symbolic_math, graph_engine);
- **111 canonical capability identities** if each subject declaration is qualified by subject and each shared capability by shared scope.

This is a correction to the scope of the 58 count, not a claim that 111 routes are end-to-end working.

The catalogue already creates subject-qualified IDs such as `mathematics:linear_equation` and shared IDs such as `shared:safe_arithmetic`. This is the correct direction. However, the planner/orchestrator later split these IDs back to bare names, and EngineOutputValidator accepts only a bare capability string. That loses identity information at the validation boundary.

## 2. Verified subject registry and aliases

### 2.1 Canonical subject engines

GlobalCore contains exactly 25 canonical engine keys:
astronomy, bangla, biology, chemistry, economics, electronics, english, geography, ict, mathematics, music, physics, statistics, history, computer_science, business_management, accounting_finance, psychology, sociology_anthropology, political_science, philosophy_ethics, law, engineering, health_sports_science, arts_design.

It also defines two global AI subjects: general and science. These are not additional dedicated subject engines.

### 2.2 GlobalCore aliases

GlobalCore defines 19 aliases:
- math → mathematics
- geo → geography
- environment → geography
- computer/ict → ict
- song, songs → music
- business, management → business_management
- accounting, finance → accounting_finance
- sociology, anthropology → sociology_anthropology
- politics → political_science
- philosophy, ethics → philosophy_ethics
- health, sports science → health_sports_science
- arts, design → arts_design

### 2.3 Router alias drift

QuestionRouter's _ALLOWED_SUBJECTS includes `math`, but does not include the other 18 GlobalCore aliases. It later contains a `geo` normalization branch, but `geo` is not admitted by _ALLOWED_SUBJECTS first, so that normalization branch is unreachable for a `geo` result.

This means:
- direct GlobalCore calls can normalize all 19 aliases;
- QuestionRouter admits only the `math` alias among those 19;
- 18 aliases are not routable through the router's allowlist;
- `geo` is an especially clear dead normalization branch.

Required policy: one canonical subject registry must own aliases. Router validation should resolve aliases through that registry before allowlist rejection, and the canonical subject ID must be carried forward. Do not copy alias lists into another handwritten set.

## 3. Inherited capability declarations

SourceGroundedSubjectEngine registers two capabilities on every subject engine:
- `domain_query`, required field `query`;
- `knowledge_search`, required field `query`.

Therefore:
- 25 domain_query subject-scoped declarations;
- 25 knowledge_search subject-scoped declarations;
- 50 inherited declarations total.

Combined with the 58 subject-specific declarations, this gives 108 subject-scoped capability IDs. Subject-qualified examples:
- `bangla:text_profile`;
- `english:text_profile`;
- `mathematics:domain_query`;
- `chemistry:knowledge_search`.

The repeated bare names are intentional because scope is the subject. A bare `text_profile` is not globally unique.

## 4. Shared EngineRegistry inventory

EngineRegistry currently registers exactly three callable handlers:
- safe_arithmetic;
- symbolic_math;
- graph_engine.

The registry rejects duplicate names and requires callable handlers. These are globally shared and catalogue IDs are qualified as:
- `shared:safe_arithmetic`;
- `shared:symbolic_math`;
- `shared:graph_engine`.

GlobalCore.health() additionally reports diagram_lesson, pdf_knowledge_ingestion, voice, ocr and translation in its `shared_global_capabilities` list. Those five names are not registered as callable EngineCapability entries in build_default_registry(). Treat the health list as a broad capability description, not proof that these five have the same registry contract or are executable through this registry. Each must be mapped to its actual owning subsystem, API and lifecycle before inclusion in the canonical executable registry.

## 5. Exact cross-layer counts

### 5.1 Subject-specific 58

- 58 declared by the 25 domain-specific engine modules;
- 55 direct deterministic matrix cases;
- 3 missing direct cases: molecule_analysis, chemical_equilibrium, one_sample_t_test.

### 5.2 Router

QuestionRouter's _ENGINE_CONTRACTS has:
- 25 `domain_query` subject entries;
- 22 `knowledge_search` subject entries (missing mathematics, physics and chemistry);
- 22 subject-specific capability entries;
- **69 subject-scoped route entries total**.

It therefore omits:
- 3 inherited knowledge_search entries;
- 36 of the 58 subject-specific capability IDs.

The 22 custom route entries are not necessarily all safe to expose without structured forms; this is a contract-presence count, not a safety approval.

### 5.3 Validator

EngineOutputValidator's _SUBJECT_ENGINE_CAPABILITIES has 19 bare names:
- domain_query;
- 18 subject-specific names.

It does not list knowledge_search. The 18 subject-specific validator IDs overlap 16 of the 22 custom router IDs; two validator-only IDs are frequency_table and pearson_correlation.

Consequently:
- 40 of the 58 subject-specific IDs lack an explicit validator allowlist entry;
- all 25 knowledge_search scoped declarations lack a corresponding validator allowlist name;
- domain_query is represented once as a bare name, not as 25 subject-qualified policies;
- 16 custom names are present in both router and validator lists;
- validator coverage is not derived from the manifest.

The validator's generic structural branch may handle only explicitly allowlisted names; it is not a manifest-generated policy. Do not infer a validator policy for missing names.

## 6. Identity-loss defect at validation boundary

Current flow:
1. capability_catalog emits IDs as `subject:capability` and `shared:name`;
2. TaskPlanner binds the plan to manifest_hash;
3. ExecutionOrchestrator extracts catalogue IDs and splits on `:` to obtain bare names;
4. it dispatches subject execution using subject + bare engine_capability;
5. it calls EngineOutputValidator.validate(engine_capability, result, input_payload);
6. validator selects policy using a bare string set.

The subject is known in the orchestrator but is not passed into validator. Thus the validator cannot independently assert that `text_profile` belongs to the selected subject, and cannot distinguish identical capability names from different subjects if future policies differ.

Required correction:
- pass a canonical CapabilityRef object or immutable string ID into every layer;
- for subject capabilities use `subject_id:capability_id`;
- for shared capabilities use `shared:capability_id`;
- validator accepts canonical ID and verifies the subject/scope matches the route and manifest;
- handler lookup may still use local bare ID after the scope check;
- do not split and discard the canonical ID before validation;
- plan action records must store both canonical ID and compatibility/local handler name;
- old bare names may be accepted only through an explicit, scope-bound compatibility adapter with expiry.

## 7. Single-source-of-truth policy model

The manifest must become the single source for:
- canonical subject and aliases;
- subject/shared capability ID;
- version and lifecycle;
- typed input/output schema refs and digests;
- routing disposition (prompt explicit / structured / internal / blocked);
- required and optional fields;
- domain and cross-field validation;
- resource class, limits and timeout;
- authorization, privacy and rights policy;
- assurance level and verification policy;
- handler binding.

Deterministic projections should produce:
- router selectable IDs and payload schemas;
- planner action schemas;
- orchestrator admission and handler resolution;
- validator structural and semantic dispatch;
- API metadata and generated docs;
- per-capability test obligations.

No independent handwritten list should remain authoritative. During migration, old lists may exist only as shadow comparison/compatibility artifacts and must not silently diverge.

## 8. Machine-checkable consistency specification

The following invariants are required for a future CI check:

| Invariant | Expected condition | Failure behavior |
|---|---|---|
| Canonical subjects | 25 unique canonical subject IDs | Build fails |
| Alias resolution | Every alias resolves to exactly one canonical subject; no alias shadows a canonical ID | Build fails |
| Effective declarations | 50 inherited + 58 domain-specific = 108 subject-scoped IDs for current baseline | Inventory drift report; owner review |
| Canonical ID uniqueness | All subject IDs are subject-qualified; shared IDs use shared scope; no duplicate canonical IDs | Build fails |
| Local ID collisions | Duplicate bare names are allowed only across distinct qualified scopes and are reported | Report + scope-required validation |
| Shared registry | Every shared executable ID has one callable handler and schema | Build fails |
| Router coverage | Every active routeable capability is projected from manifest; structured-only/internal/blocked capabilities are not LLM-selectable | Build fails |
| Validator coverage | Every executable capability has explicit structural + assurance policy or an explicit blocked policy | Build fails |
| Planner integrity | Plan binds canonical ID, contract/schema digest, route and policy digests | Reject stale/altered plan |
| Orchestrator integrity | Selected handler's subject/scope/version matches canonical ref | Reject before handler load |
| Output integrity | Output schema validates and warnings/assurance survive to UI | Block or needs_review |
| Direct tests | All declared executable capabilities have direct tests | CI fail for release |
| Integrated tests | All LLM-selectable capabilities have router→planner→orchestrator→validator tests | CI fail for release |
| Resource profile | Every active handler has measured/enforced bounds or explicit low-cost synchronous class | Block activation |
| Alias tests | Every alias works through the same normalization function in router and GlobalCore | CI fail |

### 8.1 No automatic activation
A manifest entry with missing schema, unknown handler, unresolved dependency, absent resource budget or absent validator policy is `declaration_only` or `blocked`. It must not be inferred to be active merely because the engine returns it.

### 8.2 CI output
The consistency check should produce a deterministic machine-readable report:
- source commit;
- canonical subject count;
- inherited declaration count;
- custom declaration count;
- shared callable count;
- duplicate bare IDs with their qualified scopes;
- missing router entries by disposition;
- missing validator policies;
- schema/version mismatches;
- untested declarations;
- unresolved aliases;
- resource/assurance gaps.

The report must be generated from repository source and schema artifacts, not manually curated counts.

## 9. Corrected count ledger

| Measure | Count |
|---|---:|
| Dedicated subject engines | 25 |
| Global AI subjects | 2 |
| GlobalCore subject aliases | 19 |
| Inherited subject capabilities | 50 |
| Subject-specific capabilities | 58 |
| Effective subject-scoped declarations | 108 |
| Callable shared EngineRegistry capabilities | 3 |
| Total canonical identities at this baseline | 111 |
| Direct deterministic test cases | 55 |
| Missing direct test cases | 3 |
| Router subject-scoped entries | 69 |
| Router-missing effective subject declarations | 39 |
| Validator bare-name allowlist entries | 19 |
| Subject-specific validator names | 18 |
| Custom router/validator overlap | 16 |

The 111 count is a source inventory count, not a production availability claim. It does not include Global AI orchestration capabilities or the five extra names in GlobalCore.health() that are not EngineRegistry callables.

## 10. Required implementation order after approval

1. Introduce immutable CapabilityRef and subject alias registry in an isolated implementation branch.
2. Add manifest export and collision/alias validation without changing routing.
3. Generate shadow router/validator policy and compare against current handwritten lists.
4. Add qualified IDs to plan and orchestrator; preserve compatibility aliases.
5. Pass qualified ID and subject into validator.
6. Add end-to-end tests and structured-input adapters.
7. Enable only approved low-risk canary capabilities.
8. Retire duplicate handwritten lists only after parity gates and rollback drill.

No step should modify the main branch or production database until separately approved.

## 11. Status and next work

This is a static source cross-check; no Python test suite or live route was executed in this batch. It establishes source facts and design invariants, not runtime proof.

**Status remains IN_RESEARCH / DRAFT.** No source code, tests, dependencies, API, database, migrations, merge or deployment changed.

**Next:** Batch 207 — update the prior 58-capability count references, define the final canonical identity/alias contract and build the owner approval checklist. Then audit the learner-facing API boundary to prove which of the 69 router declarations can actually reach the orchestrator.
