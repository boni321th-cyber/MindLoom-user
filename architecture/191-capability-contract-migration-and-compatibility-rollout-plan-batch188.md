# Capability Contract Migration & Compatibility Rollout Plan

**Document ID:** MINDLOOM-ARCH-VERIFY-191  
**Research batch:** 188  
**Status:** IN_RESEARCH / DRAFT — compatibility rollout design; no source changes  
**Current baseline:** main at 56bb17cee4f6416a10aa33e1bd8664a921ac86aa  
**Parent documents:** 00-architecture-plan, 184–190  
**Scope:** Define a safe incremental migration from current CapabilitySpec/manifest to the full CapabilityContract without breaking GlobalCore routing, QuestionRouter, TaskPlanner, ExecutionOrchestrator, API response shapes, tests or historical versions.

## 1. Executive decision

Do not replace the current capability system in one rewrite. Extend it incrementally and preserve existing callers until the new contract has parity.

The current architecture already has useful foundations:
- CapabilitySpec carries a stable capability ID and version;
- DemandDrivenSubjectEngine lazy-loads handlers and returns capability_version in execution results;
- GlobalCore has 25 subject factories and lazy per-subject instances;
- capability_catalog aggregates declarations and produces a manifest hash;
- TaskPlanner binds plans to manifest_hash and schema_version;
- ExecutionOrchestrator validates plan identity and exact planned candidates;
- EngineOutputValidator performs independent recomputation for a small subset of numerical capabilities.

But the audit found critical contract drift:
- QuestionRouter._ENGINE_CONTRACTS is a separate hardcoded subset rather than generated from the capability catalogue; it omits all 31 cross-discipline capabilities and several direct capabilities.
- EngineOutputValidator._SUBJECT_ENGINE_CAPABILITIES recognizes only 18 of the 58 subject-specific capabilities; 40 current capability IDs are not covered and are blocked as unknown validator contracts if they reach the orchestrator.
- The router exposes some capabilities that the validator does not recognize (for example, ohms_law, kepler_orbital_period, text_profile, midi_pitch_frequency and one_sample_t_test).
- The catalogue currently emits input_schema.field_types=not_declared, output_schema.type=not_declared, resource_profile=unmeasured, timeout_policy=not_enforced and verification.status=not_assessed_by_catalog.
- capability_catalog builds declarations through a new GlobalCore instance and caches them separately from get_global_core() runtime instances; runtime disable state can therefore diverge from the planner catalogue.
- The catalogue's shared tools and subject capabilities are combined for planning; execution still has distinct shared EngineRegistry and subject GlobalCore dispatch paths. Their boundary must remain explicit.

**Rollout rule:** one canonical contract source must feed catalogue, router, planner, validator, execution admission and API metadata. No subsystem may maintain a separate hardcoded list of capability IDs.

## 2. Current execution flow and compatibility baseline

Current flow:
1. API receives LessonRequest.
2. QuestionRouter asks the LLM to classify subject/intent and select only IDs from hardcoded _ENGINE_CONTRACTS.
3. TaskPlanner loads capability_catalog(subject), derives declared IDs and creates a plan with manifest_hash/schema_version.
4. ExecutionOrchestrator checks plan subject/question/hash/action consistency.
5. Shared tools execute through EngineRegistry.
6. Subject-specific capability executes through get_global_core().route(subject, capability, payload).
7. EngineOutputValidator checks output; result is formatted into engine_context.
8. AIEngine generates the lesson; API may persist lesson_content.

Existing compatibility contracts to preserve:
- GlobalCore.route(subject, capability, payload) signature;
- DemandDrivenSubjectEngine.execute(capability_id, payload) signature;
- capability_manifest current keys: capability_id, state, version, description, required_fields, adapter_binding;
- capability_catalog current keys: ok/status/schema_version/subject/subject_engine_version/manifest_hash/capabilities;
- TaskPlanner plan fields: subject, intent, question, actions, capabilities, manifest_hash, manifest_schema_version;
- ExecutionOrchestrator result fields: ok/status/plan_status/subject/question/executions/available_capabilities;
- API lesson response fields: ok, route, plan, engine_execution, lesson, engine_architecture, optional session/saved.

Do not remove or rename any of these fields in the first migration stages.

## 3. Critical parity gaps to close before migration

### 3.1 Router coverage gap

QuestionRouter._ENGINE_CONTRACTS contains only a subset of current capabilities. The 31 cross-discipline capabilities are not represented there. Several other direct IDs are absent, including some Statistics capabilities and Computer Science static analysis.

Result: a capability may exist in GlobalCore and capability_catalog but the normal LLM-to-lesson route cannot select it. The UI subject override currently selects domain_query, so this does not mean the engine itself is absent; it means the tool-routing contract is incomplete.

**Required fix:** generate the router's allowed capability contract from the canonical capability catalogue and typed input schemas. The model may select only generated IDs and fields. Do not ask the LLM to invent field values.

### 3.2 Output validator coverage gap

EngineOutputValidator recognizes 18 subject-specific IDs plus generic domain_query. Forty of the 58 current subject-specific IDs are absent from its recognized set. An unrecognized subject capability is blocked with “No validation contract exists for this capability.”

The router and validator sets also disagree: some IDs can be selected by the router but are not accepted by the validator.

**Required fix:** every active capability must have one validator policy in the canonical contract:
- independent_recompute;
- independent_oracle_receipt_required;
- authoritative_reference_required;
- structure_only_review_required;
- human_review_required;
- blocked_until_verified.

A missing validator policy must default to blocked, not display_allowed.

### 3.3 Needs-review release ambiguity

For recognized capabilities that receive only bounded output-structure checks, EngineOutputValidator returns status=needs_review and display_allowed=true. This is a structural warning, not an independent correctness check.

**Required fix:** distinguish:
- safe_to_show_as_unverified_working_result;
- needs_human_review;
- verified_for_scope;
- blocked.

High-risk legal, health, psychology, engineering and source-dependent outputs must not become learner-facing factual conclusions merely because their JSON shape is valid.

### 3.4 Catalogue/runtime instance divergence

capability_catalog._subject_declarations constructs a new GlobalCore and caches declaration rows; API execution uses the cached singleton from get_global_core(). Runtime disable state and per-instance state are not necessarily reflected in the catalogue.

**Required fix:** canonical lifecycle state must live in an immutable contract/catalogue snapshot plus a shared runtime admission state. Do not use one engine instance's mutable loaded/disabled state as the only source of policy truth. A disabled capability must be rejected by planner and executor consistently.

## 4. Incremental rollout stages

### Stage 0 — Baseline snapshot

- Capture current manifest JSON for all 25 subjects and shared tools.
- Store exact manifest hash, engine versions, capability versions and source commit.
- Record current router IDs and validator IDs.
- Record API response fixtures and current tests.
- Do not modify execution behavior.

Exit: reproducible baseline snapshot and diff.

### Stage 1 — Backward-compatible CapabilitySpec extension

Add optional keyword-only contract fields at the end of CapabilitySpec. Preserve existing positional constructor arguments and defaults.

Initially optional fields:
- input_schema_ref/output_schema_ref;
- dependency_profile_id;
- execution_profile_id;
- rights_policy_id;
- evidence_profile_id;
- verification_profile_id;
- risk/privacy class;
- lifecycle_state;
- canonical_id/alias_of.

Existing capabilities without these fields are marked contract_incomplete, not silently promoted to production-ready.

Exit: all existing engine modules import and declare exactly the same IDs/versions as baseline.

### Stage 2 — Catalogue v1.1 additive extension

Keep all existing catalogue fields. Add:
- capability_version;
- typed input/output schema digests;
- dependency profile;
- resource profile and runtime availability;
- rights/evidence requirements;
- verification status and oracle profile;
- lifecycle/alias metadata.

Keep schema_version separate from each capability's version. The manifest hash must include all fields that affect planning/execution. Sort deterministically.

Exit: old consumers still parse existing fields; new tests validate every contract field.

### Stage 3 — One canonical router contract

Replace the separately maintained _ENGINE_CONTRACTS list with a generated safe subset from capability_catalog:
- only active, routable capabilities;
- exact input schema and allowed fields;
- no optional field inferred by the LLM;
- field values copied from the user's question or explicitly requested;
- source/rights-sensitive operations excluded from automatic selection until policy permits them.

Keep the old router mapping as a temporary parity fixture, not a second production source of truth.

Exit: every current routable capability has parity; all 25 subjects retain domain_query fallback; no model-generated unknown capability reaches planning.

### Stage 4 — Canonical output-validator policy registry

Replace _SUBJECT_ENGINE_CAPABILITIES with contract-derived validator policies:
- independent deterministic recomputation where possible;
- separate oracle service receipt where a second implementation is required;
- typed schema/finite-value checks for all outputs;
- explicit review/blocked status for non-computational or high-risk outputs;
- no default display_allowed=true for an unknown capability.

Preserve existing independent recomputation for linear_kinematics, projectile_motion, work_and_energy, market_equilibrium, price_elasticity, great_circle_distance and base_conversion until the new policies prove parity.

Exit: 58 active IDs each have a validator policy; 40 formerly missing policies are covered or intentionally disabled; router/validator sets cannot drift.

### Stage 5 — Execution admission wrapper

Wrap handler execution with:
- input schema validation;
- dependency readiness;
- rights/privacy checks;
- B0–B4 runtime admission;
- per-capability concurrency;
- wall-time/input/output limits;
- execution audit record;
- output schema validation.

Keep DemandDrivenSubjectEngine.execute signature; resolve current contract internally. If the capability is B2/B3 on Render Free, return deferred_worker_required instead of executing in-process.

Exit: no unbounded handler is run by the API and no unknown contract defaults to inline.

### Stage 6 — Version pinning and result metadata

- Continue returning capability_version (already present in DemandDrivenSubjectEngine.execute).
- Add contract_schema_version, contract_digest and requested_version when available.
- If a caller pins a version, never silently route to a newer version.
- If omitted, resolve the current active version and include it in the response.
- A breaking version mismatch returns version_not_supported or explicit compatibility mapping.

Exit: every execution result can be traced to exact code/contract/dependency versions.

### Stage 7 — Evidence and rights receipt propagation

- Capability output includes evidence item/locator references where source-grounded.
- Rights decision IDs accompany operations that use source text/data.
- Verification receipts are separate from handler output.
- Lesson context receives only evidence and outputs permitted for the intended model/vendor/display operation.
- Save and voice flows retain source/capability version references without embedding unbounded evidence into lesson_content.

Exit: API/lesson output has verifiable provenance and no false verified state.

### Stage 8 — Alias and deprecation compatibility

- Resolve domain_query/knowledge_search through one canonical search identity plus compatibility alias.
- Keep one_sample_t_test as a wrapper only if its confidence interval/effect-size contract remains distinct.
- Map linear_equation to a truthful polynomial-solver canonical ID while preserving old callers during migration.
- Emit alias usage telemetry; deprecate only after zero production call sites and passing compatibility tests.

Exit: no silent ID deletion or semantic repurposing.

### Stage 9 — Freeze and release

- Generate canonical manifests and compatibility report.
- Run full contract, route, validator, rights, resource and oracle test suites.
- Run API/UI E2E on old and new response shapes.
- Shadow mode first; compare decisions without enabling new execution.
- Enable B0, then measured B1 only.
- Keep B2/B3 disabled on the $0 topology.
- Roll back by switching to previous manifest/adapter version without deleting audit history.

Exit: explicit owner/security/research approval for the exact release.

## 5. API and frontend compatibility rules

- Existing /api/lesson request schema remains valid.
- Existing engine_execution response shape remains valid; new metadata is additive.
- Existing lesson_content persistence is not replaced by a capability contract blob.
- Provenance sidecars are stored separately from large lesson content.
- Frontend does not trust a model-provided capability ID/version or verification state.
- UI can display a capability status only when it comes from the server contract/release receipt.
- Voice and board output receive only released lesson text; they do not re-execute capabilities.
- Guest lesson access and authenticated lesson persistence remain unchanged.
- Supabase auth/session behavior is not modified by this rollout.

## 6. Rollback and failure handling

- New manifest parse failure: serve previous valid manifest; block new capabilities.
- Unknown contract schema version: reject new execution; preserve existing old routes only if the old contract is still safe.
- Dependency missing: return dependency_missing; no fallback unless declared.
- Resource budget exceeded: return resource_budget_exceeded; do not retry on the same constrained process.
- Rights/PDP unavailable: deny source-dependent operation.
- Oracle unavailable: return oracle_unverified; do not mark verified.
- Validator missing: block high-risk output; no permissive default.
- Alias target missing: reject alias and emit audit error.
- Runtime/catalogue hash mismatch: reject plan and regenerate from the current canonical manifest.

## 7. Required compatibility tests

1. All 25 subject engines keep the same subject IDs and legacy routes.
2. All current CapabilitySpec positional constructors still work.
3. Old manifest consumers ignore additive fields safely.
4. New manifest contains all active 58 subject-specific capabilities and the three shared registry tools.
5. Router contract is generated from the same manifest and cannot select undeclared IDs.
6. Validator policy exists for every active capability; unknown ID is blocked.
7. The current 40 validator gaps are either covered or intentionally disabled.
8. A runtime-disabled capability cannot be planned as active.
9. Manifest hash changes on any schema/rights/resource/oracle/version change.
10. Capability version pinning prevents silent semantic upgrades.
11. domain_query alias resolves to the canonical search handler.
12. one_sample_t_test and hypothesis_test preserve their documented distinct output contracts.
13. linear_equation compatibility alias maps to the truthful polynomial-solver contract.
14. Existing API request/response fields remain backward compatible.
15. Lesson persistence and guest/auth behavior remain unchanged.
16. B2/B3 capabilities never execute in Render Free API.
17. No source text is sent to an external model/TTS provider without operation-specific rights.
18. Every source-derived learner claim has a release receipt.
19. Rollback restores the previous manifest without losing audit events.
20. No topic/chapter catalogue is embedded in any engine or capability contract.

## 8. Final status

**IN_RESEARCH / DRAFT.** Batch 188 defines a staged, backward-compatible migration. The most urgent parity issues are the hardcoded router capability subset, the output validator's 40 missing subject capability policies, and the separate catalogue/runtime state. Existing foundations—manifest hashes, lazy handlers, versioned results and exact plan validation—should be preserved and extended rather than replaced.

No code, tests, schemas, API contracts, dependencies, database, account, worker, service, merge or deployment changed.

**Next:** Batch 189 — lesson-level evidence/release receipt schema and API integration boundary, ensuring capability outputs, claim verification, citations, board and voice use the same immutable provenance.
