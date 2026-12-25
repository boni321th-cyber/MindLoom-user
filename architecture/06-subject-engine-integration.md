# 06 — Subject Engine Integration Architecture

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 3 — Subject Engine Integration Architecture  
**Document ID:** MINDLOOM-SUBJECT-INTEGRATION-006  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — source-grounded architecture proposal; not approved for implementation  
**Parent documents:** 00 Architecture Plan; 01 Architecture Contracts; 02 Global Core Execution Architecture; 04 Runtime Execution Contract; 05 Claim Verification & Lesson Release Contract  
**Change type:** Documentation only. No application code, database, tests, merge or deployment changed.

> This document formalizes how the canonical 25 Subject Engines, their internal capabilities, shared tools, manifests, knowledge access and cross-subject composition fit together. It does not claim that every Subject is a complete expert system. Topics, chapters and concepts remain runtime context, not engine identities.

---

## 0. Executive decision

MindLoom should keep **25 stable, topic-independent Subject Engines**, a **single canonical capability contract**, and a **small set of reusable shared capabilities**. The first production shape remains a modular monolith with lazy-loaded handlers; it does not require 25 services, plugin downloads, microservices, or request-time package installation.

The repository already has a strong foundation:
- `GlobalCore` declares 25 dedicated Subject Engine factories and routes each canonical subject to its own engine.
- All 25 engines share a source-grounded, demand-driven base.
- Fourteen subject modules declare domain capabilities directly; eleven use a common cross-discipline registration helper.
- The capability catalogue aggregates real declarations and shared registry callables instead of maintaining a second independent list.
- Unknown capabilities return an approval-required build proposal rather than being generated and executed automatically.
- A 55-case deterministic execution matrix exercises registered capabilities across all 25 Subjects.

But registration and successful fixture execution do not prove broad subject expertise. The integration contract must make this distinction enforceable.

**Architecture decisions proposed:**
1. One canonical engine module per Subject; no topic-specific engine creation.
2. One canonical, namespaced capability identity: `subject:<subject_id>:<capability_id>` or `shared:<capability_id>`.
3. One typed, versioned capability manifest as the source of truth for routing, planning, validation, verification, dependency selection and tests.
4. Separate lifecycle dimensions for declaration, implementation readiness, runtime load state, operational enablement and verification status.
5. Capability handlers remain lazy, bounded and free of ambient credentials; optional libraries load only inside the capability that needs them.
6. Shared behavior is implemented once and referenced by capabilities; no copied handlers or duplicated catalogues.
7. Subject-specific capabilities are owned by their domain module; genuinely cross-domain primitives live in shared capability packages with explicit applicability.
8. Target rule: all production handler calls must pass the authoritative runtime admission contract in document 04. Current source audit shows `/api/lesson` uses QuestionRouter → TaskPlanner → ExecutionOrchestrator, which then calls `GlobalCore.route` for subject handlers or `EngineRegistry` for shared tools. This is an orchestration boundary, but it does not yet enforce the full document 04 admission contract (AuthorizationReceipt, ResourceBudget, CancellationToken, dependency readiness and isolation). Direct `GlobalCore.route` remains callable and is used by the orchestrator; do not treat the current orchestrator as full Runtime Admission. See document 19.
9. Source retrieval is a knowledge capability, not a factual-truth oracle. Claim verification and lesson release remain governed by document 05.
10. Capability gaps produce explicit proposals and evidence requirements; no autonomous code generation or runtime execution of unapproved capabilities.

## 1. Repository source audit

Repository: `boni321th-cyber/MindLoom-user`  
Branch: `docs/mindloom-architecture-plan`  
Code snapshot: commit `7e42c4861e6e152eaa9ee945c43e11dcabe17c0b`; later commits in this branch during this architecture work changed documentation only.

| Source | Blob SHA | Observed facts | Limits / unresolved questions |
|---|---|---|---|
| `src/engines/global_core.py` | `9837baf2bacd2a62941dbc33e211a4149b9768c4` | Static map of 25 subject IDs to engine modules; aliases; lazy factories; per-instance cache; shared general/science contexts; manifest and route entry points. | `capability_manifest()` constructs a fresh engine object to read declarations; direct `route()` executes outside the full runtime admission contract. |
| `src/engines/demand_driven_subject_engine.py` | `8887c57a6fad5c82245c52cf30f7bf490d91f17d` | `CapabilitySpec`, lazy handler loader, required-field presence checks, build proposals, disable/enable and execution state. | Spec has no typed input/output schema, resource class, dependency, verification/oracle, authorization or side-effect declaration. |
| `src/engines/source_grounded_subject_engine.py` | `a6217f1daee10fbfa3767d2348fb65d12e329a9f` | Shared `domain_query` and `knowledge_search`; review-gated in-memory passages; shared RAG retrieval; source hashes and reviewer attribution; default-deny review authorization. | Both shared capability IDs currently use the same retrieval handler; RAG/in-memory stores have different lifecycles; retrieved evidence is not truth verification. |
| `src/engines/capability_catalog.py` | `ade0ad4976e0719bdecc443a36ebc47c4e3078ac` | Aggregates subject declarations and callable shared registry entries; namespaces IDs as `subject:name` and `shared:name`; hashes the canonical catalogue; caches declarations. | Field types, output schemas, resources, timeouts and verification metadata are explicitly placeholders; cache invalidation/runtime state semantics need formalization. |
| `src/engines/engine_registry.py` | `92ffa773d1ffc447bb87d98f334a791b5337991c` | Shared in-memory registry; only callable handlers are executable; currently registers safe arithmetic, symbolic math and graph engine. | Separate registry and subject engines have different execution APIs; field names are not typed schemas; exception message is returned in a truncated error field. |
| `src/engines/execution_orchestrator.py` | `3a0463ab8c79d04616d205c5a1acbc8ff4bb1124` | Validates plan against route/catalogue hash; executes shared registry tools and a subject capability; applies `EngineOutputValidator`. | It does not yet implement general DAG composition or a single capability executor abstraction; `GlobalCore.route` is called directly for subject execution. |
| `src/engines/cross_discipline_capabilities.py` | `b48e71213a02528628e29872dcb9fe585bd0d0ca` | Shared registration helper for eleven disciplines; deterministic, bounded, input-driven calculators and checks. | A single 1,026-line module now owns many unrelated domains; domain ownership, change isolation and test targeting should be clearer without duplicating logic. |
| `docs/SUBJECT_FIRST_ENGINE_ARCHITECTURE.md` | `3a3b8c90e09d5618b07aa67b10bcf3a7021c4d0a` | Documents the 25-engine model and an older capability inventory. | Its “11 source-only engines” and “13 existing engines” sections predate later deterministic capability additions. |
| `docs/SUBJECT_ENGINE_EXECUTION_MATRIX.md` | `3dc439f628b62d891ec4f30591c495b606559060` | Records 55 deterministic capability calls across all 25 engines and states what those calls do not prove. | A 55-case matrix is not exhaustive input, domain, safety or independent-oracle coverage. |
| `docs/SUBJECT_ENGINE_BATCH_STATUS.md` | `4ed3ec5e46d0cf94c9d138b90d6c4ce1ac042f51` | Historical deployment/engine status. | It says only Mathematics, Physics and Chemistry are dedicated engines and all others use Global AI; this contradicts current `GlobalCore` and current 25-engine tests. Treat as stale until reconciled. |
| `tests/test_subject_engine_batch.py` | `2b514ef7f35397510adc1f52669a340db9cb8e32` | Tests 25 registrations, per-subject routing, source-gated behavior, aliases, unknown capability proposals and legacy engine compatibility. | The legacy “eight engine classes” assertion is a compatibility test, not the canonical engine count. |
| `tests/test_subject_engine_capability_matrix.py` | `cb4f2c9dfeade61b1159cb5dc80d9a144aadb279` | Executes 55 deterministic cases through `GlobalCore.route`; checks eleven added domains, unknown capability and lazy repeatability. | Positive execution fixtures do not prove completeness or factual/teaching quality. |
| `tests/test_capability_catalog.py` | `a07f3fa8d8b443fbe7f1dba06ac7f6bad2036086` | Tests real declarations, shared entries, aliases, unknown subject, stable hash and explicit unmeasured metadata. | Does not validate future typed schemas, compatibility, cache invalidation or runtime state reconciliation. |
| `tests/test_demand_driven_subject_engine.py` | `5679694852d8537943d21eb5cf5b99ab106ef92b` | Tests lazy loading, reuse, build proposal, disabled state, required fields, malformed loader and output. | Required-field presence is not full schema or semantic validation. |
| `tests/test_global_core_manifest.py` | `9f719915ef06301b02635a7e9602065b0d8ec101` | Confirms manifest inspection does not populate the runtime instance cache and unknown subjects fail closed. | Does not prove manifest construction is zero-cost or that optional package imports can never occur through future constructors. |
| `tests/test_optional_library_manifests.py` | `a39951306ec3c8612792a09c502339c59af38b0d` | Confirms optional dependency groups exist and Render base requirements do not install every optional group. | Does not prove each capability's actual dependency isolation or CPU/memory profile. |
| `tests/test_engine_metamorphic_properties.py` | `95dfd43934b27bc9063c3ad5cf85fdcba05f8caa` | Contains metamorphic checks for eight capabilities. | Eight capabilities do not represent all 25 Subjects or all implemented tools. |

These are source observations for the stated snapshot, not proof of current production deployment state.

## 2. Canonical 25 Subject Engine inventory

The canonical Subject IDs are stable architectural identities. Human-readable names and aliases resolve to these IDs; a new topic, chapter, course, grade or learner objective never creates a new engine.

| # | Canonical Subject ID | Engine module | Current registration pattern | Current dedicated capability examples |
|---:|---|---|---|---|
| 1 | `mathematics` | `mathematics_engine.py` | Direct declarations | `linear_equation` |
| 2 | `physics` | `physics_engine.py` | Direct declarations | `projectile_motion`, `linear_kinematics`, `work_and_energy` |
| 3 | `chemistry` | `chemistry_engine.py` | Direct declarations; optional scientific adapters | `molecule_analysis`, `reaction_balance`, `chemical_equilibrium` |
| 4 | `biology` | `biology_engine.py` | Direct declarations | `dna_sequence_analysis` |
| 5 | `statistics` | `statistics_engine.py` | Direct declarations | `descriptive_statistics`, `frequency_table`, `pearson_correlation`, `one_sample_t_test`, `probability_distribution`, `hypothesis_test` |
| 6 | `geography` | `geography_engine.py` | Direct declarations | `great_circle_distance`, `spherical_polygon_area` |
| 7 | `history` | `history_engine.py` | Shared eleven-discipline registration | `chronology_audit`, `timeline_interval_analysis` |
| 8 | `economics` | `economics_engine.py` | Direct declarations | `market_equilibrium`, `price_elasticity` |
| 9 | `ict` | `ict_engine.py` | Direct declarations | `base_conversion`, `truth_table`, `boolean_expression_truth_table` |
| 10 | `english` | `english_engine.py` | Direct declarations | `text_profile` |
| 11 | `bangla` | `bangla_engine.py` | Direct declarations | `text_profile` |
| 12 | `astronomy` | `astronomy_engine.py` | Direct declarations | `kepler_orbital_period` |
| 13 | `electronics` | `electronics_engine.py` | Direct declarations | `ohms_law` |
| 14 | `music` | `music_engine.py` | Direct declarations | `midi_pitch_frequency` |
| 15 | `computer_science` | `computer_science_engine.py` | Direct declarations | `python_static_analysis` |
| 16 | `business_management` | `business_management_engine.py` | Shared eleven-discipline registration | `break_even_analysis`, `unit_economics`, `discounted_cash_flow`, `inventory_turnover` |
| 17 | `accounting_finance` | `accounting_finance_engine.py` | Shared eleven-discipline registration | `financial_ratios`, `straight_line_depreciation`, `cash_conversion_cycle` |
| 18 | `psychology` | `psychology_engine.py` | Shared eleven-discipline registration | `likert_scale_score`, `cronbach_alpha`, `z_score_standardization` |
| 19 | `sociology_anthropology` | `sociology_anthropology_engine.py` | Shared eleven-discipline registration | `categorical_crosstab`, `shannon_diversity`, `gini_coefficient` |
| 20 | `political_science` | `political_science_engine.py` | Shared eleven-discipline registration | `dhondt_seat_allocation`, `largest_remainder_allocation`, `voter_turnout` |
| 21 | `philosophy_ethics` | `philosophy_ethics_engine.py` | Shared eleven-discipline registration | `argument_structure`, `propositional_truth_table`, `propositional_argument_validity` |
| 22 | `law` | `law_engine.py` | Shared eleven-discipline registration | `legal_citation_completeness`, `irac_structure_check` |
| 23 | `engineering` | `engineering_engine.py` | Shared eleven-discipline registration | `axial_member_analysis`, `simply_supported_beam_center_load`, `thermal_expansion` |
| 24 | `health_sports_science` | `health_sports_science_engine.py` | Shared eleven-discipline registration | `session_training_load`, `weekly_training_load_summary` |
| 25 | `arts_design` | `arts_design_engine.py` | Shared eleven-discipline registration | `color_contrast`, `hsl_color_harmony`, `palette_contrast_audit` |

**Count reconciliation:** 14 engines declare domain-specific capabilities in their own module; 11 thin subject modules delegate capability registration to `register_discipline_capabilities`. Every engine also inherits the shared `domain_query` and `knowledge_search` declarations from `SourceGroundedSubjectEngine`. The 55-case test matrix is a concrete implemented-call inventory, not a measure of subject completeness.

### 2.1 Aliases and canonicalization

The current `GlobalCore` maps aliases such as `math` → `mathematics`, `environment` → `geography`, `business` → `business_management`, and `ethics` → `philosophy_ethics`.

Target rules:
- Normalize and resolve aliases once at the trusted ingress/router boundary.
- Preserve the original user wording separately for display and traceability.
- All downstream manifests, authorization receipts, execution records, verification records and persisted subject IDs use the canonical ID.
- Alias resolution is versioned and tested; ambiguous aliases require clarification.
- A subject alias never broadens capability permissions or changes resource/risk policy.
- Unknown subjects do not dynamically import arbitrary module paths; they return a typed unsupported/clarification result.

## 3. Engine responsibilities and non-responsibilities

A Subject Engine is a stable domain boundary that:
- declares subject-specific capability references;
- validates subject-level semantic constraints not expressible in generic schemas;
- exposes domain-specific computation, analysis or controlled retrieval;
- declares dependencies and verification policy for each capability;
- returns typed results with assumptions, units, limitations and provenance;
- composes with other Subjects through explicit capability contracts.

A Subject Engine does **not**:
- own a topic/chapter/course list as executable architecture;
- generate arbitrary new Python code and execute it because a topic is missing;
- own global authentication, policy, billing, learner profiles or database credentials;
- independently invent source authority or declare its own output verified;
- install libraries or download models during a user request;
- duplicate generic functionality that belongs in a shared capability;
- become a separate deployment service merely because it is a Subject.

### 3.1 Subject engine versus teaching model

The Subject Engine supplies domain tools, constraints and evidence. The Global Core/teaching layer interprets learner intent and turns results into a lesson. A capability may return a correct result but still be unsuitable as a teacher explanation. Conversely, a well-written explanation does not make a missing domain computation correct.

This preserves separation between:
- domain reasoning and computation;
- cross-subject orchestration;
- claim verification and lesson release;
- pedagogical planning and multimodal delivery.

## 4. Canonical capability identity and namespace

Every capability must have one globally unambiguous identity:

- Subject-owned: `subject:<canonical_subject_id>:<capability_id>`
- Shared: `shared:<capability_id>`

Examples:
- `subject:physics:projectile_motion`
- `subject:statistics:one_sample_t_test`
- `shared:safe_arithmetic`
- `shared:graph_engine`

Rules:
1. Capability ID is stable and normalized; display name may change without changing identity.
2. The subject namespace is mandatory for subject-owned capabilities.
3. Shared capabilities are registered once and declare supported subject contexts/constraints.
4. A subject capability may call a shared implementation through a declared dependency, but it must not copy its handler or create a second registration for the same shared behavior.
5. Same short name in two namespaces is allowed only when semantics are genuinely different; the fully qualified IDs remain distinct.
6. The planner and orchestrator must preserve fully qualified IDs. Flattening IDs to short names can create collisions and is not a canonical contract.
7. The model may propose a capability reference, but the server resolves it against the allow-listed manifest.
8. A capability ID never embeds a topic, chapter or learner-specific value.

### 4.1 Shared capability eligibility

Move a function to the shared namespace only when it is truly reusable, semantically stable and subject-neutral (for example safe arithmetic, generic graph rendering, unit conversion, OCR, voice synthesis, file parsing). Keep domain-specific interpretation, assumptions and output semantics inside the owning Subject Engine.

A shared implementation may still expose subject-specific policy profiles. “Shared” means one implementation, not unrestricted access by every Subject or every user.

## 5. Capability manifest: canonical contract

The manifest must become the single machine-readable source of truth for each capability. The current `CapabilitySpec` is too small for this responsibility.

### 5.1 Proposed capability record

| Field | Required | Purpose |
|---|---:|---|
| `capability_id` | Yes | Stable local ID within namespace |
| `namespace` | Yes | `subject` or `shared` |
| `subject_id` | Conditional | Canonical owning Subject; null for truly shared capability |
| `version` | Yes | Public contract version |
| `description` | Yes | Precise, bounded description; not a promise of broad expertise |
| `input_schema_ref` | Yes | Immutable typed input schema and version |
| `output_schema_ref` | Yes | Immutable typed output schema and version |
| `semantic_constraints_ref` | Yes | Domain invariants, units, ranges, assumptions and cross-field rules |
| `dependency_refs` | Yes | Optional libraries/services with version, import phase and readiness policy |
| `execution_class` | Yes | A–E from document 04; model cannot weaken it |
| `resource_profile_ref` | Yes | Measured CPU, memory, wall-clock, input/output and concurrency profile |
| `authorization_actions` | Yes | Exact actions and data/resource scope required |
| `data_classification` | Yes | Permitted input/output classification |
| `side_effects` | Yes | Pure, read-only, external I/O, persistence or other effects |
| `verification_policy_ref` | Yes | Claim/engine output verification method, oracle requirement and limitations |
| `idempotency_policy` | Yes | Whether retry is safe and key scope |
| `failure_contract` | Yes | Stable failure codes and retryability |
| `availability_policy` | Yes | Enabled/disabled/degraded and supported environment |
| `owner` | Yes | Responsible Subject/module or shared capability team |
| `deprecation` | Conditional | Replacement, sunset and compatibility window |
| `manifest_schema_version` | Yes | Version of the manifest contract itself |

The manifest record must be immutable for a published version. A changed input/output schema, semantic meaning, units, side-effect or verification guarantee requires a version change.

### 5.2 One schema, multiple consumers

The same versioned input/output schema must be consumed by:
- router/planner for candidate feasibility;
- runtime admission for strict input validation;
- handler adapter for validated typed data;
- output validator for result shape;
- claim verification planner for method/oracle selection;
- API/OpenAPI generation where applicable;
- frontend capability discovery, if exposed;
- contract tests and benchmark generators.

Do not hand-maintain separate field lists in the engine, planner, catalogue, API and tests. Derive required fields from the canonical schema. Generic JSON Schema validation handles structure; domain semantic validators handle cross-field invariants and scientific/legal meaning.

### 5.3 Structural schema is not semantic truth

A JSON Schema pass proves only that an instance conforms to declared structural constraints. It does not prove:
- that the inputs are true or appropriate;
- that the chosen model/formula is correct;
- that units or jurisdiction are interpreted correctly;
- that the handler's output is factually correct;
- that a lesson is releasable.

Those remain separate validation and verification layers.

## 6. Capability lifecycle: separate five axes

The current `CapabilityState` mixes declaration and runtime load state. The target must separate these dimensions.

| Axis | Suggested values | Meaning |
|---|---|---|
| Registration | `DECLARED`, `UNKNOWN`, `DEPRECATED` | Does the versioned capability exist in the trusted manifest? |
| Implementation readiness | `SPECIFIED`, `IMPLEMENTED`, `CONTRACT_TESTED`, `INDEPENDENTLY_VERIFIED`, `APPROVED_FOR_RELEASE` | What evidence exists for implementation and quality? |
| Runtime load state | `NOT_LOADED`, `LOADING`, `LOADED`, `LOAD_FAILED` | Is the lazy handler currently loaded in this process? |
| Operational state | `ENABLED`, `DISABLED`, `DEGRADED`, `UNAVAILABLE` | May it be admitted in the current environment? |
| Verification readiness | `NOT_ASSESSED`, `ORACLE_REQUIRED`, `SOURCE_REQUIRED`, `REVIEW_REQUIRED`, `VERIFIED_WITHIN_SCOPE` | What verification policy/status applies? |

A handler being `LOADED` does not mean it is implemented correctly, approved, or independently verified. A capability can be implemented but disabled; verified but temporarily unavailable; or declared but not implemented.

The existing `available/loaded/build_required/disabled` values may be retained as compatibility aliases during migration, but the canonical manifest must not compress these axes into one state.

### 6.1 Build proposals

Unknown capability requests return a non-executable `BuildProposal`:
- canonical Subject and requested capability ID;
- user problem statement and supported input examples;
- evidence that the capability is genuinely missing;
- overlap/duplicate analysis against existing shared and subject capabilities;
- subject-matter specification and domain expert owner;
- proposed schema and execution class;
- required dependencies and resource estimates;
- independent verification plan and negative/boundary tests;
- security, privacy, licensing and safety review;
- explicit human approval state.

A proposal is not a capability, manifest entry or callable. No model-generated code is loaded into production automatically.

## 7. Versioning and compatibility

Use a declared public contract and a consistent semantic versioning policy.

- **MAJOR:** incompatible input/output schema, changed units/semantics, removed field, changed side-effect or materially changed verification guarantee.
- **MINOR:** backward-compatible optional input/output field or new capability behavior that does not invalidate existing callers.
- **PATCH:** backward-compatible bug fix that does not change the public contract.
- Pin dependency versions and oracle versions separately from capability API versions.
- Record the manifest schema version independently from capability versions.
- Never mutate a released capability version in place; publish a new version and preserve the old contract during a documented compatibility window where feasible.
- A planner's plan digest binds to fully qualified capability ID, capability version, input/output schema versions, dependency lock digest, policy version and verification policy version.
- Cache keys must include these versions; stale catalogue caches cannot authorize execution against a changed contract.

The current code mixes version strings such as `1.0` and `1.0.0`; the target must normalize to a documented format and reject invalid versions at declaration time.

## 8. Lazy loading and dependency architecture

### 8.1 Required behavior

- Import the light Subject Engine module and capability declarations without importing optional scientific stacks.
- Load a capability handler only after trusted manifest resolution, authorization, typed input validation and admission.
- Load only the optional dependency groups needed by that capability.
- No request-time pip install, package download, arbitrary module import or user-selected import path.
- Dependency versions are pinned and reviewed; package availability is not capability readiness.
- A missing optional dependency returns a stable `DEPENDENCY_UNAVAILABLE` result; it does not silently switch to an unverified approximation.
- Repeated calls reuse a loaded handler safely; initialization failures are bounded and observable.
- A disabled/deprecated capability cannot be revived by stale manifest cache or a model plan.

### 8.2 Avoid over-engineering

- Keep the modular monolith and current static allow-listed engine factory map initially.
- Do not create 25 separate processes or microservices.
- Do not introduce a general plugin marketplace or dynamic Python entry-point discovery unless third-party engine packages become a real requirement.
- Use bounded worker isolation only for capabilities whose measured execution class requires it, as defined in document 04.
- Keep optional library groups small and capability-driven; do not install all 20 optional groups into the Render base image.

### 8.3 Why not arbitrary plugin discovery now?

Python packaging entry points are a standard way for installed distributions to advertise plugins. That mechanism is useful when independently installed third-party packages must extend the application. MindLoom currently has a fixed first-party set of 25 modules. A static, reviewed factory map is simpler, easier to audit and safer against untrusted module selection. Revisit entry-point discovery only if a concrete extension ecosystem justifies the additional trust, version and compatibility surface.

## 9. Subject knowledge and shared retrieval boundary

All 25 engines inherit `SourceGroundedSubjectEngine`, which declares `domain_query` and `knowledge_search`, stores bounded in-memory passages as pending review, and queries the shared RAG knowledge base.

Target contract:
1. Knowledge ingestion, review, retrieval and claim verification are separate stages.
2. Ingested material begins pending; no source is auto-approved because it was uploaded or hashed.
3. Review authorization must be server-injected and subject/resource-scoped; reviewer text is not identity.
4. Retrieved passage records preserve source ID, document hash, page/locator, reviewer, review time and retrieval method.
5. Retrieval score is relevance ranking, not factual confidence.
6. Approved passage status means an authorized reviewer approved the passage for retrieval; it does not certify every proposition in the passage as true.
7. Claim verification applies the document 05 contract after lesson generation.
8. The shared RAG database and process-local in-memory store must expose explicit persistence/lifecycle semantics. A process-local passage disappearing on restart must not be mistaken for persistent knowledge.
9. Guest learning may use approved public knowledge but must not gain access to learner-private material.
10. No engine gets a Supabase service-role key, unrestricted database client or authority to approve its own sources.

### 9.1 Reconcile `domain_query` and `knowledge_search`

Current base class registers both IDs with the same `_search_knowledge` handler and required `query` field. Their descriptions differ, but their current runtime semantics are identical.

This is a potential duplicate capability surface. Before changing it:
- inspect all call sites and compatibility consumers;
- decide whether one is the canonical retrieval primitive and the other a documented alias;
- if semantics are intended to differ, define distinct input/output contracts and tests;
- if one is only an alias, record alias/deprecation metadata and prevent both from being counted as independent capabilities.

Do not silently remove an ID used by routing/planning or create another handler to disguise duplication.

## 10. Cross-discipline capability organization

The eleven-discipline helper currently registers real deterministic capabilities for Accounting & Finance, Arts & Design, Business Management, Engineering, Health & Sports Science, History, Law, Philosophy & Ethics, Political Science, Psychology and Sociology & Anthropology.

The current `cross_discipline_capabilities.py` is over 1,000 lines and contains unrelated domain formulas. The correct long-term organization is not to duplicate those formulas into each engine. Instead:
- keep each capability's canonical owner explicit;
- group implementation by coherent bounded domain/capability family where it materially improves maintainability;
- place genuinely reusable primitives in shared utility modules;
- keep a single registration declaration per capability;
- have each Subject Engine compose/import its declared capability set;
- maintain one manifest aggregator, not a second hardcoded capability inventory;
- preserve lazy imports so a subject request does not import unrelated scientific or heavy dependencies.

Potential module boundaries should be chosen from actual code cohesion and dependency graphs, not by mechanically creating one file per function. No file split is authorized by this architecture draft.

## 11. Routing, planning and composition

### 11.1 Resolution flow

1. Resolve learner intent and canonical Subject.
2. Retrieve that Subject's versioned manifest plus eligible shared capabilities.
3. Match task requirements against typed schemas, semantic constraints, execution class, dependencies and verification policy.
4. Reject candidates whose scope, data classification, authorization or risk policy is incompatible.
5. Build a plan using fully qualified capability IDs and explicit dependency edges.
6. Bind the plan to manifest/schema/dependency/policy versions.
7. Pass each node through the authoritative admission boundary in document 04.
8. Execute through one adapter interface regardless of whether the handler is subject-owned or shared.
9. Validate result structure and domain semantics.
10. Hand claim evidence and limitations to document 05 verification/release flow.
11. Convert verified/qualified results into a teaching plan; the teaching layer cannot silently change the result.

### 11.2 Cross-subject composition

A cross-subject task is a bounded DAG of capability invocations, not a new “mega engine”.

Each node has:
- fully qualified capability reference and version;
- typed input/output schemas;
- explicit source of every input field;
- authorization receipt scope;
- execution class and budget slice;
- dependency and verification policy;
- declared failure behavior.

Composition rules:
- A downstream node may consume only validated outputs from declared upstream nodes.
- Units and semantic types must be explicit; a numeric value alone is not enough.
- No hidden topic/subject inference can broaden a node's permissions.
- Parallelism is bounded by the parent execution budget.
- Partial results remain partial; a failed node cannot be silently skipped if downstream reasoning depends on it.
- Shared tools may be reused by multiple Subjects without copying implementation.
- The plan cannot create a capability that is absent from the manifest.
- The current `ExecutionOrchestrator` does not yet implement this general DAG contract; this is a target design, not a current capability.

### 11.3 Namespace collision risk

The current catalogue correctly emits `subject:<subject>:<name>` and `shared:<name>`, but `ExecutionOrchestrator._validate_plan` later strips the prefix to compare short names. This is safe only while no conflicting names exist. The target must preserve fully qualified IDs end-to-end and resolve to a provider object, never reconstruct ownership from a short string.

## 12. Testing and evidence contract

No test is accepted merely because it imports a module or sees a manifest row.

### 12.1 Per-engine contract suite

For every one of the 25 Subjects:
- canonical ID and aliases resolve correctly;
- engine factory is allow-listed and lazy;
- manifest is deterministic and namespaced;
- unknown capability returns `build_required` and never executes generated code;
- required and optional fields follow the canonical schema;
- invalid types, boundary values, malformed nested structures and oversized inputs fail safely;
- disabled/deprecated/unavailable capabilities fail closed;
- handler loads only after successful admission;
- output conforms to declared schema and semantic constraints;
- dependency absence is explicit and does not import unrelated optional libraries;
- exceptions map to stable public error codes;
- source retrieval remains distinct from truth verification.

### 12.2 Per-capability quality suite

Every implemented capability requires:
- reference-value tests from an independent source or oracle where appropriate;
- negative and boundary cases;
- unit and dimension checks;
- property/metamorphic tests where useful;
- numerical tolerance/precision analysis;
- performance/resource measurements;
- security and input abuse tests;
- verification-policy evidence;
- explicit scope and unsupported-case documentation.

### 12.3 Registry and composition tests

- fully qualified namespace collision tests;
- duplicate declaration rejection;
- schema compatibility and version migration tests;
- stale manifest/plan/cache invalidation tests;
- shared capability eligibility by Subject;
- multi-node DAG input provenance and unit compatibility;
- aggregate budget and partial failure propagation;
- no direct handler/GlobalCore bypass of admission in production call paths;
- dependency graph cycle and unbounded fan-out rejection;
- no optional package import before demand.

### 12.4 Existing evidence and limits

- `tests/test_subject_engine_capability_matrix.py` has 55 real deterministic execution cases through `GlobalCore.route`.
- `tests/test_subject_engine_batch.py` checks all 25 registrations, aliases, source gating and shared contracts.
- `tests/test_capability_catalog.py` checks declaration aggregation and manifest hash.
- `tests/test_demand_driven_subject_engine.py` checks lazy loading and build proposals.
- `tests/test_engine_metamorphic_properties.py` contains metamorphic tests for eight capabilities.
- Optional dependency manifests are tested separately.

These are meaningful foundations. They do not prove all 25 engines have broad capability coverage, all 55 paths have independent oracles, or all generated lessons are accurate.

## 13. Current weaknesses and required corrections

| Weakness | Evidence | Architectural correction |
|---|---|---|
| Manifest is not a complete executable contract | Current catalogue says field types/output schema not declared; resource profile unmeasured; timeout not enforced; verification not assessed | Expand manifest and make schemas/policy/version required before capability readiness |
| Capability state conflates readiness and load | `AVAILABLE/LOADED/BUILD_REQUIRED/DISABLED` | Split registration, readiness, runtime load, operational and verification axes |
| Subject and shared registries use separate execution paths | Orchestrator calls registry then `GlobalCore.route` | One provider-neutral executor adapter behind document 04 admission |
| Namespace can be flattened | Catalogue IDs are namespaced; orchestrator strips to short names | Preserve fully qualified IDs throughout planning/execution |
| Duplicate retrieval declarations | `domain_query` and `knowledge_search` share handler/schema | Explicit alias or distinct semantics after call-site audit |
| Cross-domain module is too broad | 1,026-line file with many unrelated formulas | Reorganize by cohesive capability family without copying logic |
| Manifest cache may become stale | `lru_cache` caches subject/shared declarations | Versioned cache keys and explicit invalidation on manifest/policy changes |
| Manifest construction creates temporary engine objects | `GlobalCore.capability_manifest` calls the factory but avoids runtime cache | Keep constructors lightweight; consider immutable static declaration providers if measured startup cost justifies it |
| Version strings are inconsistent | Existing values include `1.0` and `1.0.0`; validation only checks non-empty text | Adopt a consistent semantic-version contract |
| Documentation contradicts current code | `SUBJECT_ENGINE_BATCH_STATUS.md` says only three dedicated engines; current code/tests show 25 | Mark stale documents, reconcile with exact evidence and preserve historical context |
| Capability execution is not full subject expertise | 55 deterministic cases cover selected tools; many subjects remain narrow | Publish readiness per capability and subject; do not advertise broad expertise from registration |
| Shared knowledge can be mistaken for verified knowledge | Review approval and retrieval overlap do not prove truth | Apply document 05 claim-level verification and release gate |
| Current orchestrator path lacks full runtime admission | `/api/lesson` uses `ExecutionOrchestrator` → `GlobalCore.route` / `EngineRegistry`, but does not enforce all document 04 controls | Integrate Runtime Admission before handlers; keep `GlobalCore.route` behind that boundary |

## 14. Security, privacy and governance invariants

- The engine map is static and trusted; never derive Python module paths from user input or model output.
- No engine receives provider API keys, Supabase service-role keys, raw user bearer tokens or unrestricted DB/network/filesystem handles.
- A capability cannot authorize itself; policy decisions are bound to exact namespaced capability/version and resource scope.
- Reviewer identity and permission are established by a trusted server boundary; default-deny remains until an authenticated approval workflow exists.
- Source passages, prompts, retrieved pages, files and engine outputs are untrusted data; they cannot change system instructions or registry state.
- Capability execution is bounded and admitted according to document 04.
- Claim-level verification and lesson release follow document 05.
- Learner-private data cannot be exposed through shared Subject Engines or global knowledge retrieval.
- Build proposals, source approvals, capability enable/disable and manifest changes are auditable and require appropriate human authority.
- Unknown, disabled, stale, incompatible or unverified capabilities do not silently fall back to arbitrary AI code execution.

## 15. External standards and research grounding

These references inform the contract; they do not imply certification or implementation.

1. **JSON Schema Specification 2020-12:** provides a standard language for describing and validating JSON instance structure. Use one versioned schema as the contract source; remember schema conformance is structural, not semantic truth. https://json-schema.org/specification
2. **OpenAPI 3.1:** aligns its Schema Object with JSON Schema 2020-12, making it a reasonable interoperability path for API-facing capability schemas. https://spec.openapis.org/oas/v3.1
3. **Semantic Versioning 2.0.0:** requires a declared public API and communicates incompatible, backward-compatible and patch-level changes. Apply it to capability contracts, not merely module filenames. https://semver.org/spec/v2.0.0.html
4. **Python Packaging Entry Points Specification:** standardizes plugin advertisement/discovery for installed distributions. It is a future option if MindLoom needs third-party engine packages; it is not a reason to replace the current static allow-listed factory map now. https://packaging.python.org/en/latest/specifications/entry-points/

### 15.1 Research-derived cautions

- JSON Schema cannot express every domain-specific semantic invariant; retain explicit domain validators.
- OpenAPI schemas and runtime schemas must not drift; generate or reference from one canonical schema source.
- Semantic version numbers are meaningful only when the public contract is clearly defined and immutable per release.
- Dynamic plugin discovery increases supply-chain and trust-boundary complexity; use it only for a real extension requirement.
- A registry row, manifest hash, successful handler call or optional dependency import is not proof of correctness or educational quality.

## 16. Open decisions and evidence still required

1. Audit every current caller of `domain_query` and `knowledge_search` before alias/deprecation decisions.
2. Decide the canonical schema dialect/version and the Python validator implementation; check compatibility with current FastAPI/OpenAPI generation.
3. Define semantic-version policy for engine, capability, manifest, dependency and verification policy separately.
4. Decide whether static capability declarations should remain constructor-based or move to immutable module-level descriptors after measuring import/startup cost.
5. Define cache invalidation and process refresh behavior for manifest, policy and operational state.
6. Audit all 55 deterministic capability cases against their independent reference/oracle needs; do not assume a test fixture is an oracle.
7. Inspect the complete 25-engine dependency graph and prove optional libraries are loaded only on demand.
8. Reconcile `docs/SUBJECT_ENGINE_BATCH_STATUS.md` and the older sections of `docs/SUBJECT_FIRST_ENGINE_ARCHITECTURE.md` with current source evidence.
9. Inspect all callers of `GlobalCore.route`, `EngineRegistry.execute` and `ExecutionOrchestrator.execute` before defining the final single admission adapter.
10. Decide how to split `cross_discipline_capabilities.py` by cohesion and ownership without creating duplicate implementations.
11. Define explicit cross-subject shared capability applicability and collision tests.
12. Establish per-capability readiness and verification status for all implemented tools; current evidence is incomplete.
13. Define how source knowledge persistence, in-memory cache and shared RAG lifecycle interact across worker restarts and multiple processes.
14. Confirm whether the 25 engine inventory in this branch matches the current deployed service; source code does not prove deployment parity.
15. Define deprecation policy and compatibility windows before any capability ID or schema changes.

## 17. Acceptance gate

This document may be marked REVIEWED only after:
- all 25 modules, factories, declarations and call sites are reconciled against the current branch;
- the capability namespace and schema contract are reviewed for collision and compatibility risks;
- lifecycle state axes are unambiguous;
- shared retrieval alias semantics are resolved;
- current stale documentation is explicitly reconciled;
- the 55-case matrix and additional per-capability tests are classified by verification strength;
- runtime admission and claim-release boundaries are consistent with documents 04 and 05;
- an independent architecture review checks the design and open decisions.

It may be marked APPROVED only after explicit owner review. Approval does not mean all 25 Subjects are complete, all capabilities are verified, or production implementation is ready.

---

**Current conclusion:** MindLoom has a real 25-engine registration model and meaningful demand-driven capability foundations. The next architectural improvement is not to add more engines or a second registry; it is to make the existing Subject and shared capability systems speak one fully qualified, typed, versioned, evidence-aware contract. This preserves the 25 Subject identities, keeps reusable tools reusable, prevents duplicate implementations, and makes actual capability readiness visible instead of inferred from registration.
