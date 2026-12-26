# Canonical Capability Contract, Versioning & Evidence Schema

**Document ID:** MINDLOOM-ARCH-VERIFY-190  
**Research batch:** 187  
**Status:** IN_RESEARCH / DRAFT — canonical contract design; no registry code or schema migration  
**Current baseline:** main at 56bb17cee4f6416a10aa33e1bd8664a921ac86aa  
**Parent documents:** 00-architecture-plan, 184–189  
**Scope:** Define one canonical, versioned capability contract for the active 58 capabilities, historical candidates, global shared tools and compatibility aliases. Include input/output schemas, dependencies, resource budgets, rights/evidence, oracle verification and deprecation lifecycle.

## 1. Executive decision

The current CapabilitySpec is too small to govern production execution:
- capability_id;
- description;
- loader;
- required_fields;
- version.

The current manifest exposes state/version/description/required_fields/adapter_binding, but no typed input/output schema, resource budget, dependency profile, rights policy, evidence locator requirements, oracle contract, side-effect declaration or deprecation mapping.

**Decision:** define a versioned CapabilityContract as the canonical contract for every subject-specific and shared capability. Keep the handler loader as an internal runtime field; all policy and budget fields must be declarative and inspectable before execution.

A capability is a bounded tool contract, not a topic, chapter, lesson or subject-specific hardcoded curriculum item. Topics remain runtime inputs and evaluation cases.

## 2. Canonical identity and inventory model

### 2.1 Stable identity

- capability_id: immutable lowercase snake_case identifier;
- capability_version: SemVer 2.0.0;
- subject_id: one of the 25 subject IDs, or global for shared tools;
- canonical_capability_id: the canonical implementation identity when the record is an alias;
- contract_schema_version: version of this CapabilityContract structure;
- input_schema_version and output_schema_version: independent schema versions;
- implementation_commit: immutable code commit;
- dependency_lock_digest: exact dependency set fingerprint;
- oracle_profile_version: version of the verification contract.

A capability ID is never silently repurposed to mean a different operation. Breaking semantics require a new major version or a new ID plus explicit compatibility mapping.

### 2.2 Inventory lifecycle states

- active_main;
- required_backlog;
- historical_candidate;
- deferred_worker;
- dependency_missing;
- rights_blocked;
- oracle_unverified;
- deprecated;
- compatibility_alias;
- retired.

Only canonical active_main entries count toward the active capability count. Historical candidates and aliases remain visible but are not counted as active implementations.

### 2.3 Shared/global tools

Global shared tools have one implementation and a global identity. Subject engines may bind to the tool through an explicit capability mapping, but must not copy its implementation into each engine.

Current separate registry tools:
- safe_arithmetic;
- symbolic_math;
- graph_engine.

Potential shared tools requiring owner decision:
- unit_conversion;
- source_search/knowledge_search;
- language normalization/pronunciation interface;
- common data/table utilities.

A shared tool must declare supported subjects and its own evidence/resource/oracle profile. Subject-specific policy context is passed at runtime; topics are not stored in the capability registry.

## 3. CapabilityContract — proposed fields

| Group | Required fields | Purpose |
|---|---|---|
| Identity | capability_id, version, subject_id, lifecycle_state, canonical_id/alias_of | Stable routing and inventory |
| Semantics | display_name, description, operation_kind, assumptions, forbidden_claims | Precise scope and limits |
| Input | input_schema_ref, input_schema_digest, required_fields, max_input_bytes, max_items, max_depth | Validate before handler load |
| Output | output_schema_ref, output_schema_digest, max_output_bytes, result_semantics, unit_fields | Stable API/lesson contract |
| Handler | internal_loader_ref, handler_fingerprint, side_effect_class | Bind exactly one reviewed implementation |
| Dependencies | dependency_profile_id, package/version constraints, native library requirements, import health | Runtime readiness |
| Execution | resource_tier, runtime_profiles, wall_ms, cpu_ms, memory_mb, concurrency, temp_bytes, worker_required | Admission control |
| Network | network_access, provider_profile_ids, egress policy, timeout/retry budget | SSRF and provider safety |
| Rights | required_rights_operations, source_types, locator_types, retention profile | Prevent unauthorized content operations |
| Evidence | evidence_mode, claim types, citation requirement, freshness rule, locator exactness | Claim/lesson provenance |
| Verification | oracle_class, oracle_refs, reference_data_version, tolerance, units, independent_count, verification_state | Correctness evidence |
| Risk/privacy | risk_class, privacy_class, human_review_required, release_policy | Safe learner release |
| Testing | contract_tests, execution_tests, oracle_tests, property_tests, reference_tests, last_passed_commit | Evidence of quality |
| Ownership | capability_owner, subject_reviewer, independent_reviewer, approval_event | Accountability |
| Deprecation | replacement_id, alias_of, deprecated_at, sunset_condition, migration_note | Safe evolution |

Runtime loader objects and secrets must not appear in a public manifest. The serialized manifest contains only safe contract metadata and references.

## 4. Input and output schema contract

### 4.1 Input schema

Use a machine-validatable schema (JSON Schema 2020-12 or a Pydantic model whose JSON Schema digest is stored). The schema must define:
- exact field names/types;
- required vs optional fields;
- units and accepted unit symbols;
- numeric minimum/maximum and finite-number rules;
- array length, nesting and string-byte limits;
- enum values and unknown-field policy;
- null/missing semantics;
- locale, script, time zone, jurisdiction and reference-frame fields where material;
- source/record/locator IDs when the operation is source-dependent;
- idempotency key for side-effecting operations.

Do not treat required_fields as a substitute for type/range validation. Required-field presence does not prove a value is semantically valid.

### 4.2 Output schema

Every result must specify:
- status enum (ok, invalid_input, dependency_missing, resource_budget_exceeded, source_unavailable, rights_denied, oracle_unverified, partial, failed);
- capability ID and version;
- normalized input digest and output digest;
- value(s), unit(s), precision and rounding policy;
- assumptions and limitation codes;
- warnings and missing data;
- evidence/claim references where applicable;
- oracle verification state and verification run ID;
- measured wall time, CPU time, peak memory and input/output sizes;
- no raw secret, stack trace or unbounded upstream error.

A handler cannot set verification_state=verified merely because its own calculation completed. Only the verification/release service may issue a verification record.

## 5. Dependency profile contract

Each capability names a dependency profile with:
- required packages and exact compatible version range;
- optional packages and fallback behavior;
- native OS libraries and wheel availability;
- import/initialization test;
- package/license review;
- runtime platform and architecture;
- cold import memory/time;
- warm execution memory/time;
- dependency lock digest.

Rules:
- missing required dependency returns dependency_missing, not a fake result or silent algorithm substitution;
- fallback algorithms must be declared, versioned and independently tested;
- a fallback cannot silently lower accuracy or change assumptions;
- optional enrichment may be skipped only when the base contract explicitly permits it;
- an installed package does not imply that the capability is verified.

## 6. ExecutionBudget contract

Every capability declares one or more runtime profiles:

| Field | Meaning |
|---|---|
| resource_tier | B0, B1, B2, B3 or B4 from Batch 184 |
| runtime_profile | render_free_api, dedicated_worker, offline_batch or external_service |
| max_input_bytes / max_items / max_depth | Admission boundary |
| max_output_bytes / max_result_rows | Response boundary |
| wall_time_ms | Hard wall-clock budget |
| cpu_time_ms | CPU budget where measurable |
| peak_memory_mb | Memory ceiling |
| max_concurrency | Per-capability in-flight limit |
| network_policy | none or allowlisted provider profiles |
| temp_storage_bytes | Temporary disk budget |
| cancellation_mode | cooperative, worker_kill, request_cancel |
| retry_policy | bounded attempts/backoff; no unbounded retry |
| fallback_status | explicit status when budget cannot be met |

Important:
- a Python thread timeout does not kill a CPU-bound thread;
- asyncio.wait_for does not guarantee termination of synchronous native code;
- hard wall-time/memory isolation requires a worker/process/container boundary;
- Render Free currently has no separate background worker and cannot be treated as that boundary;
- B2/B3 capabilities remain deferred until a suitable worker is deployed and tested.

## 7. Rights, evidence and provenance contract

CapabilityContract declares:
- evidence_mode: none, metadata_only, source_grounded, structured_reference, human_review;
- required_rights_operations (e.g. INTERNAL_RETRIEVAL, EXTERNAL_MODEL_PROMPT, EMBEDDING, LEARNER_QUOTE, AUDIO_TTS);
- accepted source/locator types;
- whether exact source version and content digest are mandatory;
- freshness/expiry policy;
- claim types supported;
- required citation and attribution behavior;
- whether external model/TTS providers may receive the input;
- whether results may be cached/exported;
- whether human review is mandatory.

Source-dependent capabilities must return typed evidence references, not free-form citation strings. Rights and source authority remain independent from mathematical correctness.

## 8. VerificationProfile contract

Required fields:
- oracle_class: deterministic, independent_software, authoritative_reference, human_adjudication;
- oracle_name/version/commit or reference source/version;
- independence rationale and correlated-dependency assessment;
- input test-vector set digest;
- expected-output set digest;
- exact-match or absolute/relative tolerance;
- unit and precision policy;
- assumptions and domain boundaries;
- property/metamorphic checks;
- negative/adversarial test references;
- reviewer and approval event;
- verification_state: declaration_only, execution_tested, known_answer_tested, property_tested, independent_oracle_tested, reference_checked, human_reviewed, verified_for_scope, failed, blocked.

A capability is verified only for the declared input domain and runtime profile. Do not generalize a few test vectors into an unlimited guarantee.

## 9. Alias and duplicate policy

### 9.1 domain_query and knowledge_search

Current behavior: both IDs point to the same _search_knowledge handler and query input.

Proposal:
- choose one canonical shared capability identity, likely knowledge_search/source_search;
- map domain_query as a compatibility_alias to the canonical ID;
- pass subject_id as runtime context;
- preserve alias resolution until all API/client call sites migrate;
- count only one canonical implementation per subject context.

### 9.2 hypothesis_test and one_sample_t_test

Current behavior: hypothesis_test supports a one-sample t-test branch; one_sample_t_test is a convenience capability with confidence interval/effect-size outputs, sharing the SciPy test implementation.

Proposal:
- preserve a canonical hypothesis_test operation with test_type=one_sample_t;
- keep one_sample_t_test as a typed wrapper/alias only if its additional outputs are explicit and independently tested;
- do not count the wrapper as an independent oracle;
- use the same R/independent statistical reference for both contracts.

### 9.3 linear_equation

Current handler supports polynomial equations up to degree four. Proposal:
- introduce a truthful canonical ID such as polynomial_equation_solver;
- preserve linear_equation as a compatibility alias only if external callers exist;
- version the input/output schema and document complex/rational root semantics.

No alias or ID changes are implemented by this document.

## 10. Versioning and deprecation policy

SemVer rules:
- MAJOR: incompatible input/output contract, changed mathematical meaning, changed units/assumptions, removed fields or changed result semantics;
- MINOR: backward-compatible optional field, additional result metadata, new supported input domain;
- PATCH: bug fix that preserves the contract and documented numerical tolerance.

Deprecation sequence:
1. mark deprecated with replacement ID/version and reason;
2. emit telemetry for alias/caller usage;
3. publish migration mapping and compatibility tests;
4. stop new internal use;
5. verify zero production call sites;
6. remove only in a separately approved release;
7. retain historical contract and verification records indefinitely as required by audit policy.

Never silently change a capability's meaning under the same ID/version. Never delete evidence/test history.

## 11. Registry validation and CI requirements

CI must validate:
- all 25 subject IDs are registered exactly once;
- all active capabilities have unique canonical IDs;
- all aliases resolve to an existing canonical ID/version;
- no two canonical IDs unexpectedly share the same handler fingerprint without an alias declaration;
- input/output schemas validate and have stable digests;
- every dependency profile is resolvable for its runtime profile;
- no B2/B3 capability is admitted to Render Free API;
- every active capability has a resource profile;
- every source-grounded capability has rights/evidence requirements;
- every numerical capability has units, tolerance and oracle metadata;
- every high-risk capability has human-review/release policy;
- deprecated capabilities have a replacement or explicit retirement reason;
- no topic/chapter list is embedded in the capability registry;
- manifest output is deterministic and diff-reviewed.

Static contract validation, import smoke, runtime benchmarks and independent-oracle tests must be separate CI jobs with separate result labels.

## 12. Canonical inventory reconciliation

The registry must represent:
- 58 active-main subject-specific capability records;
- 19 historical candidates with their source branch/commit and owner decision;
- four required-backlog capabilities: Mathematics linear_algebra, numerical_ode, symbolic_calculus and Statistics ordinary_least_squares;
- three separate global registry tools;
- generic source-search aliases;
- capability wrappers such as one_sample_t_test;
- deprecated/replaced entries without losing historical traceability.

No count should combine active, candidate, alias, shared and deprecated records into one headline number.

## 13. Final status

**IN_RESEARCH / DRAFT.** Batch 187 defines the canonical capability contract required to make the 25-engine inventory governable: schema, identity, dependency, execution budget, rights/evidence, oracle, risk, testing, ownership, alias and deprecation metadata. Current CapabilitySpec does not yet implement these fields.

No code, tests, schema, registry, aliases, dependencies, capability IDs, database, account, worker, service, merge or deployment changed.

**Next:** Batch 188 — capability contract migration and rollout plan: how to introduce the richer manifest incrementally without breaking existing GlobalCore routes, engine callers, API response shapes or historical capability versions.
