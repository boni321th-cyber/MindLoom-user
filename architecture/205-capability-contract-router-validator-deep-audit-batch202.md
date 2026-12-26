# Capability Contract, Router and Validator Deep Audit

**Document ID:** MINDLOOM-ARCH-CAP-AUDIT-205  
**Research batch:** 202  
**Status:** IN_RESEARCH / DRAFT — source audit and architecture proposal only  
**Research branch:** docs/mindloom-architecture-plan  
**Current main HEAD:** 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Source comparison:** main is 2 commits ahead of 56bb17cee4f6416a10aa33e1bd8664a921ac86aa; GitHub compare reports zero changed files, so the application source tree remains identical to that audited baseline.

## 1. Executive finding

The repository has made meaningful progress: 25 dedicated subject-engine factories, 50 inherited subject-scoped declarations, 58 subject-specific declarations (108 effective subject-scoped declarations), 3 shared callable registry handlers (111 canonical identities total), lazy per-subject execution, capability versions, a manifest hash, a read-only capability catalogue and a plan-bound execution orchestrator already exist.

However, the capability contract is not yet canonical end-to-end. The current catalogue is a declaration projection, not a complete typed executable contract. The router and validator still maintain separate hardcoded policy lists. The direct subject execution matrix covers 55 deterministic cases across the 25 subjects, but direct engine execution is not equivalent to QuestionRouter → TaskPlanner → ExecutionOrchestrator → Validator reachability.

This is a Phase 1 blocker. Do not start a broad capability implementation sprint before contract/route/validator parity is measurable.

## 2. Verified source facts

### 2.1 GlobalCore and lazy subject execution
- GlobalCore has exactly 25 subject factories and two global AI contexts (general, science).
- capability_manifest(subject) creates a manifest-only engine object and does not populate the runtime instance cache.
- route(subject, capability, payload) lazily creates and caches one subject engine and invokes its execute method.
- DemandDrivenSubjectEngine has AVAILABLE/LOADED/BUILD_REQUIRED/DISABLED states and lazy capability loaders.
- CapabilitySpec has capability_id, description, loader, required_fields and version. The default version is a string, not a semantic compatibility policy.
- Successful execute results carry subject_version and capability_version.
- Missing capabilities return a build_required proposal; they are not generated or executed automatically.

### 2.2 Catalogue
Current capability_catalog:
- dynamically obtains one subject's capability_manifest;
- includes callable shared EngineRegistry entries;
- sorts rows and hashes canonical JSON;
- returns status=declarations_only;
- represents subject input as object + required field names + field_types=not_declared;
- represents subject output as type=not_declared;
- hardcodes execution current_target=in_process, lazy_handler=true, resource_profile=unmeasured, timeout_policy=not_enforced;
- does not supply a typed input schema, typed output schema, compatibility window, risk class, rights policy, resource limits or verification receipt contract.

Important distinction: manifest_hash is useful for stale-plan detection. It does not prove schema completeness, executable reachability, output correctness, resource safety or trust.

### 2.3 Router
QuestionRouter maintains _ENGINE_CONTRACTS and _ALLOWED_SUBJECTS inside question_router.py.
- The subject list includes all 25 engine IDs plus global contexts and aliases.
- Capability input requirements are separately handwritten.
- Many of the newer subject engines expose real deterministic capabilities, but the router contracts for those subjects still expose only domain_query and knowledge_search.
- Examples in the deterministic execution matrix include python_static_analysis, financial_ratios, break_even_analysis, axial_member_analysis, session_training_load, chronology_audit, legal_citation_completeness, argument_structure, dhondt_seat_allocation and color_contrast. These are not represented as executable choices in corresponding router contract entries.
- The router verifies extracted payload values against the original question. Preserve this grounding property when replacing the hardcoded map.
- The LLM must never author a new capability schema or invent missing values.

### 2.4 Planner and orchestrator
- TaskPlanner reads capability_catalog and binds the plan to manifest_hash and manifest_schema_version.
- ExecutionOrchestrator re-fetches the catalogue and rejects plans with a mismatched manifest hash, subject or question.
- It derives executable candidates from the validated route and registered shared callables.
- It validates shared results and subject-engine results through EngineOutputValidator.
- This is a valuable trust boundary, but the catalogue is declarations_only and the router's independent contract map still gates what can reach the plan.
- Manifest freshness is not the same as policy freshness. The plan should also bind to router-policy, validator-policy and runtime-admission contract digests until these are generated from one manifest.

### 2.5 Validator
EngineOutputValidator currently has a hardcoded _SUBJECT_ENGINE_CAPABILITIES allowlist containing 19 subject IDs, plus special branches for shared arithmetic/symbolic/graph capabilities and selected subject recomputations.
- It independently recomputes a limited set of physics/economics/geography/ICT calculations.
- Other listed subject capabilities receive bounded-structure checks, not independent correctness verification.
- Unknown IDs are blocked.
- A successful structure-only check can return needs_review with display_allowed=true. Visible is not equivalent to verified; downstream UI/release must preserve warning and assurance state.
- The validator list is not generated from the 25 engine manifests.
- Some direct deterministic test cases cannot be routed through the orchestrator unless router and validator policies are extended.

### 2.6 Tests and coverage
- tests/test_subject_engine_capability_matrix.py contains 55 explicit deterministic execution cases and asserts len(cases)==55.
- The cases span all 25 registered subject engines.
- The matrix calls GlobalCore.route directly; it does not exercise QuestionRouter, TaskPlanner, ExecutionOrchestrator or EngineOutputValidator as an integrated pipeline.
- Existing individual tests cover useful invariants, but do not prove 55/55 end-to-end routeability.
- Correct statement: 55 direct deterministic subject capability cases are tested across 25 engines; full router/planner/orchestrator/validator parity is not established.

## 3. Separate capability dimensions

The current AVAILABLE/LOADED state is runtime loader state, not a complete release/readiness state. Keep it for loader lifecycle, but do not overload it.

Implementation lifecycle:
- proposed;
- specified;
- implemented;
- disabled;
- deprecated;
- retired.

Runtime readiness:
- declaration_only;
- adapter_unresolved;
- dependency_unavailable;
- schema_incomplete;
- executable;
- resource_unmeasured;
- resource_admitted;
- blocked.

Assurance:
- A0 deterministic low risk;
- A1 independent oracle/reference;
- A2 authoritative source + qualified review;
- A3 high-impact/regulated, blocked pending approved review.

Per-request execution state:
- planned;
- admitted;
- loaded;
- executed;
- validated;
- needs_review;
- failed;
- cancelled;
- timed_out.

These dimensions must not be collapsed into one status string. A capability can be implemented, runtime-executable, assurance A1, while a particular request times out.

## 4. Proposed canonical CapabilityContract v1

Use JSON Schema Draft 2020-12 as the schema language for standalone capability contracts. OpenAPI 3.1 is appropriate for HTTP API descriptions if/when the API schema is updated; do not assume OpenAPI 3.0's Schema Object dialect is identical. Pin the dialect explicitly and validate with a compatible validator. The official JSON Schema specification separates Core and Validation and identifies 2020-12 as the current published version. OpenAPI 3.1 aligns its Schema Object with JSON Schema 2020-12 while defining an OAS dialect.

Required contract fields:
- contract_schema_version;
- capability_id, canonical_id, aliases;
- subject_id, owner, description;
- implementation_version, compatibility_policy;
- lifecycle_state, runtime_readiness;
- input_schema_ref, output_schema_ref;
- input_schema_digest, output_schema_digest;
- dependency_profile_ref;
- resource_class, resource_limits;
- timeout_ms, concurrency_class;
- side_effect_class, idempotency_policy;
- assurance_class, verification_profile_ref;
- evidence_policy_ref, rights_policy_ref;
- privacy_class, data_retention_class;
- adapter_binding, handler_ref;
- deprecation_policy;
- contract_digest.

Contract constraints:
- canonical IDs are globally unique within declared scope; subject and shared scopes cannot collide;
- aliases resolve to one canonical ID and cannot shadow a canonical ID;
- input/output schemas are versioned immutable artifacts;
- object schemas declare required fields, field types, bounds, enum/range/format constraints and additionalProperties policy;
- optional and nullable fields are distinct;
- units and coordinate conventions are explicit where relevant;
- resource limits and timeout are measured and enforced, not descriptive labels;
- no handler_ref is accepted from learner/LLM payloads;
- contract_digest is computed from canonicalized contract plus schema digests, not self-included;
- signatures/approvals are stored separately from content digest.

Do not put every schema body in the manifest response. Store stable schema references/digests with a bounded read path for the selected capability. This avoids loading all 25 large schemas or optional dependencies for one catalogue request.

## 5. Canonical policy derivation

One canonical manifest should generate or deterministically project:
1. capability catalogue;
2. QuestionRouter allowed subject/capability IDs and input schemas;
3. TaskPlanner candidates and plan schema;
4. ExecutionOrchestrator admission;
5. EngineOutputValidator schema/semantic policy dispatch;
6. API metadata and capability documentation;
7. test coverage obligations.

The router may use an LLM for intent interpretation, but the LLM only selects server-generated capability IDs and supplies candidate field values. A deterministic grounding validator checks values against the original question. If a field cannot be grounded or parsed under a declared policy, drop the candidate or request clarification.

Do not have the LLM generate JSON Schema or required fields. Do not use regex/string extraction as the sole validation for complex structured fields such as coordinate arrays, chemical formulas, code ASTs, statistical datasets or legal citations.

## 6. Plan integrity and stale-plan prevention

A plan should bind to:
- canonical subject ID;
- canonical capability IDs and order;
- capability contract digests;
- input payload digest;
- original question digest;
- router policy version/digest;
- planner version/digest;
- validator policy version/digest;
- runtime admission policy version/digest;
- expiry/issued-at;
- unique request/plan ID.

Execution rechecks contract digest, active status, schema validation, authorization/rights, resource admission, idempotency key, plan expiry and request binding.

Do not bind secrets, raw learner data or full original question into public digests. Hash canonical values with privacy-safe handling and store source payload separately under access control.

## 7. Validator architecture

Stage A — universal structural/schema validation:
- validate input before handler;
- validate output after handler;
- enforce bounded depth, item count, string length and finite numeric values;
- reject unknown keys unless explicitly permitted;
- normalize units only through declared conversion rules;
- reject NaN/Infinity and unsafe serialization;
- cap error messages and avoid leaking internal exceptions.

Stage B — capability-specific semantic verification:
- deterministic recomputation for selected numerical algorithms;
- independent library/oracle for symbolic/numerical/statistical capabilities;
- property/metamorphic checks where exact expected values are unavailable;
- authoritative reference + qualified review for factual/legal/health/education claims;
- abstain or label unverified when assurance evidence is absent.

A structural validator must never set independent_truth_verification=true. An oracle receipt should include oracle name/version, algorithm/configuration, input digest, output digest, tolerances, environment and result. A validator code path is not an independent oracle if it duplicates the same implementation/formula bug.

## 8. Migration strategy

Stage 0 — inventory and compatibility snapshot:
- export exact 25 manifests;
- record all 55 direct execution matrix cases;
- extract every router contract and validator branch;
- build a machine-readable parity report;
- freeze current response shapes and public IDs.

Stage 1 — additive contract representation:
- add schema files and contract registry in a separate implementation branch only after approval;
- do not change handler execution yet;
- preserve old capability IDs and response fields;
- generate a shadow manifest and compare it against current catalogue.

Stage 2 — shadow routing and validation:
- run new router/schema selection alongside old router without executing twice;
- compare candidate IDs, payloads, rejection reasons and digests;
- use deterministic fixtures and original-question grounding;
- do not send additional model requests merely to compare shadow policy.

Stage 3 — canary execution:
- enable only selected low-risk capabilities;
- validate old/new response compatibility;
- add per-capability kill switch and rollback to old route;
- do not dual-execute non-idempotent or expensive operations.

Stage 4 — complete parity:
- achieve 55/55 direct matrix coverage plus end-to-end routeability for every capability intended to be LLM-selectable;
- explicitly mark capabilities that require structured user forms/clarification rather than LLM extraction;
- validator policy covers every active ID;
- no active ID silently falls through to a permissive generic validator.

Stage 5 — deprecate duplicate lists:
- only after parity is green for the approved release window;
- remove _ENGINE_CONTRACTS, _ALLOWED_SUBJECTS and _SUBJECT_ENGINE_CAPABILITIES as independent policy sources;
- keep compatibility aliases in a generated mapping with sunset version.

## 9. Failure and rollback requirements

| Failure | Required behavior |
|---|---|
| Unknown capability | Reject; never route to a guessed handler |
| Missing schema | Block activation |
| Unsupported schema dialect | Block activation; no coercion fallback |
| Alias collision | Fail manifest build |
| Manifest digest mismatch | Reject stale plan |
| Router/validator policy digest mismatch | Reject plan and refresh |
| Required field absent | Ask clarification or reject before execution |
| Untrusted field not grounded | Drop candidate; never infer |
| Resource budget exceeded | Defer/reject before handler load |
| Handler output invalid | Block output |
| Validator unavailable | Fail closed for execution requiring validation |
| Oracle unavailable | Keep result unverified; no verified badge |
| Shadow mismatch | Continue old path only if safe; record mismatch |
| Rollback | Restore previous generated policy snapshot; do not mutate historical contracts |

## 10. Acceptance criteria for Phase 1

Phase 1 is complete only when:
- 25 subject manifests export deterministically without loading optional handlers;
- exact declaration count is derived from manifests, not copied from docs;
- all 55 current direct deterministic tests remain green;
- every declared active capability has typed input/output schema or explicit declaration_only state;
- router allowed IDs equal the approved selectable set;
- validator policy covers every active executable capability;
- all 25 subjects have explicit route policy, including clarification-only routes;
- manifest, router, validator and admission digests are bound into plans;
- shadow comparison has no unexplained mismatch;
- legacy aliases have compatibility tests;
- no duplicate hand-maintained policy remains authoritative;
- direct execution, integrated orchestration and independent correctness evidence are reported separately.

## 11. 55 tests are not 55 correctness proofs

The 55-case matrix proves those sample inputs execute and return successful objects through direct GlobalCore.route. It does not prove exhaustive domain correctness, boundary/overflow/numerical stability, units, security/resource limits, router discoverability, orchestrator compatibility, independent correctness, teaching quality or learning gain.

The matrix is a valuable smoke/contract baseline. Extend it with independent oracles, boundary/property tests and end-to-end orchestration only after each capability's actual schema and assurance profile are defined.

## 12. Standards and external research

- JSON Schema 2020-12 is the current published schema specification; Core and Validation are distinct specification documents. https://json-schema.org/specification
- OpenAPI 3.1.2 defines a language-agnostic HTTP API interface and its Schema Object dialect includes JSON Schema Draft 2020-12 plus OAS vocabulary. Explicit dialect pinning avoids ambiguous interpretation. https://spec.openapis.org/oas/v3.1.2.html
- Supabase recommends version-controlled migrations and, for production, local→staging→production workflows with approvals for migration execution; production schema changes should not be made ad hoc in the Dashboard. https://supabase.com/docs/guides/deployment/database-migrations and https://supabase.com/docs/guides/deployment/maturity-model

## 13. Corrected baseline and status

The current main HEAD is 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443. GitHub comparison against 56bb17cee4f6416a10aa33e1bd8664a921ac86aa reports two commits ahead and zero changed files. Therefore the source code tree audited for this batch is unchanged from the 56bb baseline, although main HEAD metadata is newer. The master plan's earlier phrase "current main HEAD at Batch 98 audit" is stale and should be replaced with this verified comparison.

**Status remains IN_RESEARCH / DRAFT.** This batch is not architecture approval and does not authorize implementation.

No source code, test, dependency, prompt, database, migration, API, branch merge or deployment changed.

**Next:** Batch 203 — generate the exact 25-engine capability manifest inventory and 55-case routeability/validator parity matrix, then determine which capabilities are direct-only, LLM-selectable, clarification-required or blocked.
