# 161 — Canonical Capability Manifest: Source Reality, Parity Gaps & PR-0 Gate (Batch 158)

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 158 — canonical capability contract source-to-runtime reconciliation  
**Document ID:** MINDLOOM-CANONICAL-CAPABILITY-SOURCE-REALITY-161  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — read-only source audit and approval gate  
**Parents:** 24, 26, 40, 121, 128–139, 154, 159–160  
**Audited source:** main at 56bb17cee4f6416a10aa33e1bd8664a921ac86aa  
**Architecture baseline:** docs/mindloom-architecture-plan at c96b047aff2b819ef766ec329ba689cc2837645c  
**Research date:** 2026-12-25  
**Change type:** Documentation only. No schema, model, manifest, runtime, test, dependency, lockfile, migration, merge or deployment changed.

---

## 0. Executive decision

The canonical capability architecture is well specified in documents 24, 26, 40 and 121–139, but **the typed canonical contract is not implemented in the audited main source**.

Current reality:
- Subject capability identity and basic metadata are declared through a frozen dataclass named CapabilitySpec in demand_driven_subject_engine.py.
- CapabilitySpec currently has only capability_id, description, loader, required_fields and version.
- It does not reference Pydantic input/output models, JSON Schema IDs, validation rule IDs, output adapters, resource profiles, verification profiles or release policy.
- capability_catalog.py aggregates current declarations and computes a per-subject manifest hash, but it explicitly labels its result declarations_only.
- Its input schema contains required field names but field_types is not_declared; output schema is not_declared; resource_profile is unmeasured; timeout_policy is not_enforced.
- The manifest hash is produced with Python json.dumps(sort_keys=True, separators=(",", ":")), not RFC 8785 JCS.
- QuestionRouter and EngineOutputValidator still maintain separate hand-written contract/allowlist structures.
- EngineRegistry is a separate dataclass-based registry for three shared callable tools; it is not a typed schema registry for all 25 subject engines.
- TaskPlanner and ExecutionOrchestrator do bind plans to the current catalogue hash and reject stale/mismatched plans. This is a useful safety mechanism, but the hash currently binds declaration metadata, not complete typed schema/adapter/profile artifacts.

The two-pilot Pydantic work remains blocked by explicit owner and subject-matter approval gates in documents 134–139. The current owner-decision package records **no approvals** and PR-0 as BLOCKED. This user request authorizes deep research, not bypassing that approval gate.

**Do not implement Pydantic models, change subject routing, generate CCM artifacts or alter dependency locks until the owner explicitly approves PR-0 and the selected pilot scope.**

---

## 1. Exact current declaration model

### 1.1 CapabilitySpec

The current class in src/engines/demand_driven_subject_engine.py is a frozen dataclass with:

- capability_id: str
- description: str
- loader: zero-argument callable returning a handler
- required_fields: tuple[str, ...]
- version: str = "1.0"

The engine validates:
- normalized non-empty capability ID;
- non-empty description;
- callable loader;
- tuple of unique non-empty required field names;
- non-empty version.

It does not validate field types, nested structures, bounds, units, unknown fields, output shape, error taxonomy or resource budgets.

The current capability_manifest() returns:
- capability_id;
- state (available/loaded/disabled);
- version;
- description;
- required_fields;
- adapter_binding derived from loader code names.

The loader is not invoked during manifest generation, which is useful for lazy loading. However, GlobalCore.capability_manifest() still calls the subject factory to construct an engine for inspection; the engine instance is not inserted into GlobalCore._instances. Constructor/import cost and side effects have not been benchmarked.

### 1.2 Inherited subject capabilities

SourceGroundedSubjectEngine declares two capabilities for every subject engine:
- domain_query
- knowledge_search

These are shared retrieval operations inherited by all 25 subject engines. They are not the same as the 58 domain-specific subject-capability declarations (57 unique ID strings).

A count must distinguish:
- 25 subject engine factories;
- 27 direct subject-capability declarations across 14 engines (26 unique ID strings because text_profile is shared by English and Bangla);
- 31 cross-discipline helper declarations across 11 engines;
- 2 inherited shared retrieval IDs repeated in each subject engine;
- 3 global EngineRegistry tools (safe_arithmetic, symbolic_math, graph_engine).

Do not sum repeated inherited declarations as though they were unique domain-specific capabilities. The 58 figure is the 27 direct + 31 cross-discipline subject-capability declaration pairs. It contains 57 unique ID strings because text_profile is shared by English and Bangla. A per-subject catalogue response also includes inherited/shared declarations and can include the three global shared tools; its capability_count is not the global 58 metric.

---

## 2. Current CapabilityCatalog behavior

capability_catalog.py:
1. calls GlobalCore.capability_manifest(subject) for one explicit subject;
2. converts each engine declaration into a generic metadata row;
3. optionally adds callable entries from build_default_registry();
4. sorts rows by ID;
5. serializes a digest payload using Python json.dumps(sort_keys=True, separators=(",", ":"));
6. returns SHA-256 as manifest_hash;
7. returns status = declarations_only.

Important current placeholder fields:
- input_schema.field_types = "not_declared";
- output_schema.type = "not_declared" for subject capabilities;
- execution.resource_profile = "unmeasured";
- execution.timeout_policy = "not_enforced";
- verification.status = "not_assessed_by_catalog".

This is an honest declaration catalogue, not a CCM with enforceable typed contracts.

### 2.1 Good existing properties

- demand-driven, one subject at a time;
- no eager import of all 25 engine modules;
- subject declarations cached with bounded lru_cache(maxsize=25);
- shared callable registry entries are included only when executable;
- optional package readiness is kept separate from capability declaration;
- manifest hash is included in TaskPlanner plans;
- ExecutionOrchestrator recomputes the catalogue and rejects a stale manifest hash;
- plan subject, question, action list and candidate set are checked before execution.

These should be preserved during any migration.

### 2.2 Current limitations

- required field names are not typed input schemas;
- output schemas are not defined;
- field units, dimensions, exact numeric grammar and cross-field constraints are absent;
- adapter binding is inferred from callable code names, not a stable code-owned adapter ID;
- adapter version/digest is absent;
- dependency readiness is not included in a signed/runtime receipt;
- resource profile and hard timeout are explicitly unmeasured/unimplemented;
- oracle and source evidence are not represented per capability;
- release status is not bound to the manifest;
- hash is not RFC 8785 canonicalization;
- there are no generated JSON Schema artifacts or schema digests;
- no Pydantic/JSON Schema parity corpus is executed.

---

## 3. The three current registries/contracts are distinct

| Layer | Current type/source | What it currently owns | What it does not own |
|---|---|---|---|
| Subject engine declarations | CapabilitySpec in DemandDrivenSubjectEngine | ID, description, loader, required field names, version | Typed models, output adapters, oracle/resource/release metadata |
| Shared callable tools | EngineCapability dataclass in EngineRegistry | name/version/description/subjects/input_fields/output_fields/handler | Subject capability schema parity and all 25 engine declarations |
| Planner catalogue | capability_catalog() projection | per-subject aggregated declarations, placeholder schema shape, manifest hash | Authoritative runtime schema enforcement or independent correctness |

The architecture target is to unify discovery and contract ownership without duplicating these three sources. The migration must not introduce a second manually edited capability registry.

---

## 4. Router, planner, validator and API parity

### 4.1 QuestionRouter

QuestionRouter._ENGINE_CONTRACTS is a hand-maintained mapping of subject → capability → required/optional field names. It does not consume capability_catalog() directly. It covers a subset of direct capabilities and omits many cross-discipline helper declarations.

The router remains a proposal boundary. Its static field lists can drift from CapabilitySpec.required_fields.

### 4.2 TaskPlanner

TaskPlanner uses capability_catalog(subject) to:
- resolve declared capabilities;
- constrain planned actions to declared executable candidates;
- include manifest_hash and schema version in the plan.

This is a positive binding improvement. It still relies on incomplete declaration metadata and does not validate a typed input/output model.

### 4.3 ExecutionOrchestrator

ExecutionOrchestrator re-computes capability_catalog(subject) and checks:
- manifest hash equality;
- plan subject equality;
- question equality;
- action/capability shape;
- no duplicate action names;
- exact executable candidate set.

This protects against stale or manipulated plans. It does not enforce typed schema, resource budgets, cancellation, independent verification or final lesson release for all subject capabilities.

### 4.4 EngineOutputValidator

EngineOutputValidator._SUBJECT_ENGINE_CAPABILITIES is another hand-maintained set. It does not derive from the capability catalogue or output models. Some direct subject capabilities are absent, and the 31 cross-discipline helper capabilities are not represented in its allowlist.

A declaration can therefore exist and pass direct GlobalCore tests while remaining absent from the validator/learner release path.

### 4.5 Explicit subject selection

The current API lesson path sets domain_query for an explicitly selected registered subject. This means the UI-selected subject flow does not automatically select every deterministic direct capability. Do not change this behavior in the schema migration without resolving the explicit-subject owner decision in documents 134–139.

---

## 5. Canonical target — preserve the established decisions

The authoritative design across documents 24, 26, 40, 121 and 132 is:

1. CapabilitySpec owns capability identity/metadata and references reviewed typed model classes.
2. Static Pydantic v2 input/output models own Python runtime structural validation.
3. Code-owned rule IDs own semantic/unit/cross-field checks that Pydantic/JSON Schema cannot express alone.
4. CapabilityCatalog generates a versioned CCM manifest and JSON Schema 2020-12 projections from the declarations/models.
5. Generated JSON/JSON Schema are build artifacts, not manually edited sources.
6. Adapter IDs resolve only through a code-owned static allowlist; never import arbitrary manifest module paths.
7. RFC 8785 JCS is used for cross-language canonical manifest/payload digests; Python json.dumps(sort_keys=True) is not a substitute.
8. Runtime validates at authoritative GlobalCore/EngineRegistry boundaries, not only in the LLM router or orchestrator.
9. Existing QuantityEvidence, ExecutionResult and LearnerReleaseEnvelope contracts remain canonical for numeric provenance, execution and learner release.
10. Per-capability rollout remains report-only → shadow → enforce → canary → production admission.
11. Capability schema state, route state, dependency readiness, oracle state, resource readiness and production admission remain separate.
12. No fail-open path may bypass schema failure and silently call the legacy handler.

This target must not be confused with current implementation.

---

## 6. Pilot status and explicit approval gate

The two pilots are:
- physics:linear_kinematics;
- ict:base_conversion.

The architecture documents 134–139 explicitly state:
- pilot Pydantic input/output models: NOT IMPLEMENTED;
- CapabilitySpec model references: NOT IMPLEMENTED;
- exact dependency lock: ABSENT;
- independent pilot oracles: NOT BUILT;
- resource profiles: UNMEASURED;
- explicit-subject route correction: NOT APPROVED;
- PR-0 exit: BLOCKED;
- owner approvals: NONE RECORDED;
- implementation approval: NOT GRANTED;
- production admission: NONE.

No implementation should begin until:
1. owner decisions D01–D26 relevant to the pilots are resolved or explicitly deferred;
2. CCM-D32/61/62 and route decisions have approval records;
3. subject-matter reviewers sign off on Physics/ICT semantics;
4. exact schema/source/output parity is frozen;
5. Python 3.12 dependency lock strategy is approved;
6. independent oracle and resource evidence exist;
7. rollback and kill-switch behavior are tested;
8. implementation scope is approved separately from production admission.

The user asked for deep research in this turn; that does not override the explicit architecture approval gate.

---

## 7. Documentation and tooling implications

The Batch 157 drift checker must derive:
- engine factory count;
- direct CapabilitySpec IDs;
- cross-discipline helper IDs;
- inherited retrieval IDs;
- shared EngineRegistry IDs;
- router contracts;
- validator allowlist;
- test case pairs.

It must not assume the 58 domain-specific declaration pairs (57 unique ID strings) equal a per-subject capability_catalog().capability_count. It must not count repeated inherited capabilities as unique domain-specific capabilities.

The checker should report:
- direct declaration vs helper declaration;
- shared inherited capability;
- shared global registry tool;
- typed schema presence/absence;
- route/validator/test/oracle status.

It should wait until the canonical CapabilitySpec/Pydantic schema-reference format is implemented or frozen. A parser built against the current required_fields-only dataclass would need an explicit “typed schema absent” result.

---

## 8. CCM workstream stage sequence (not project batch IDs)

These stages belong to the capability-contract workstream. They do not create a second project batch numbering sequence. The project-level implementation order remains in document 154.

### Stage A — Finish manifest source audit
- inspect all CapabilitySpec constructors and positional compatibility;
- map each of the 58 domain-specific declaration pairs (57 unique ID strings) to exact handler, test and validator state;
- distinguish inherited shared and global registry capabilities;
- identify declaration IDs without a direct handler or with duplicate helper registration.

### Stage B — Owner decision freeze (PR-0)
- no code;
- record each required decision as APPROVED, DEFERRED or REJECTED with owner, date, scope and evidence;
- keep implementation blocked if mandatory decisions remain open.

### Stage C — Typed pilot schema design finalization
- only after PR-0 approval;
- exact Pydantic v2 model definitions and JSON Schema projections for the two pilots;
- field type, bounds, nullability, unknown fields, unit/rule IDs and output adapter;
- strict parity fixtures.

### Stage D — Report-only CCM artifact
- deterministic generated artifact;
- RFC 8785 digest vectors in Python and TypeScript;
- no runtime behavior change.

### Stage E — Shadow validation and rollback proof
- no handler behavior change in shadow mode;
- privacy-minimized telemetry;
- false-reject threshold and rollback evidence.

### Stage F — One pilot enforcement
- only one capability;
- authoritative validation before handler load;
- output validation and independent oracle;
- explicit route ownership and learner release disclosure.

Do not combine both pilots or all 58 subject-capability declarations into one migration.
---

## 9. Final evidence status

| Area | Status |
|---|---|
| 25 subject factories | CONFIRMED in GlobalCore source |
| CapabilitySpec class | PRESENT as frozen dataclass |
| Pydantic model references in CapabilitySpec | ABSENT |
| Direct domain-specific IDs | 27 documented across 14 engines |
| Cross-discipline helper IDs | 31 documented across 11 engines |
| Domain-specific inventory | 58 declaration pairs / 57 unique ID strings |
| Inherited retrieval capabilities | 2 shared IDs per subject engine |
| Global EngineRegistry callables | 3 |
| Catalogue output | declarations_only |
| Input field types | not_declared |
| Subject output schema | not_declared |
| Resource profile | unmeasured |
| Timeout policy | not_enforced |
| Manifest digest | Python sorted JSON; not JCS |
| Router static contracts | PRESENT; separate/partial |
| Validator static allowlist | PRESENT; separate/partial |
| Planner manifest binding | PRESENT |
| Orchestrator stale-plan rejection | PRESENT |
| Pydantic pilot models | NOT IMPLEMENTED |
| JSON Schema artifacts | NOT GENERATED |
| Python/TypeScript digest parity | NOT RUN |
| Owner approval | NONE RECORDED in PR-0 package |
| Implementation approval | NOT GRANTED |
| Production admission | NONE |

**Final status: IN_RESEARCH / DRAFT.** The current manifest is a useful declaration catalogue and stale-plan binding mechanism, not yet the canonical typed Capability Contract Manifest described by the architecture. The PR-0 owner gate remains blocked.
