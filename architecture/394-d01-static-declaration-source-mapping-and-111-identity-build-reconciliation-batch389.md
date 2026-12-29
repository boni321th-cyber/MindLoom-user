# D-01 Static Declaration Source Mapping and 111-Identity Build-Time Reconciliation Algorithm — Batch 389

**Document ID:** MINDLOOM-ARCH-394  
**Research batch:** 389  
**Status:** IN_RESEARCH / DRAFT — extraction/reconciliation algorithm; no parser or registry implementation created  
**Application source baseline:** main 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Parent:** Documents 207, 274–281 and 389–393  
**Decision:** D-01 remains PENDING owner approval

---

## 1. Executive result

The 111-identity registry must be derived from the existing declaration owners, not copied into a fourth manually maintained list.

The four declaration sources are:
1. 50 inherited base identities from SourceGroundedSubjectEngine: two capabilities × 25 subject engines.
2. 27 direct CapabilitySpec declarations across 14 subject engine modules.
3. 31 subject-scoped shared registration rows from register_discipline_capabilities across 11 subject engines.
4. Three global EngineCapability definitions in EngineRegistry.

A build-time static reconciliation process can prove that the source declarations yield exactly 111 canonical identities without importing or executing application modules. A separate isolated runtime-manifest smoke test then verifies that the actual instantiated engine manifests match the static result. The two proofs must remain separate.

## 2. Canonical inventory equation

| Declaration owner | Count | Proof source |
|---|---:|---|
| inherited domain_query | 25 | base CapabilitySpec + subject factory map |
| inherited knowledge_search | 25 | base CapabilitySpec + subject factory map |
| direct custom CapabilitySpec | 27 | 14 subject modules |
| shared registration tuple rows | 31 | shared capability dictionary + engine subject propagation |
| global EngineCapability | 3 | EngineRegistry literal definitions + register loop |
| **Total** | **111** | exact unique identity reconciliation |

Subject-scoped total: 50 + 27 + 31 = 108.  
Custom subject-specific subtotal: 27 + 31 = 58.  
Global subtotal: 3.  
No record may be omitted merely because its current route disposition is BLOCKED or INTERNAL_ONLY.

## 3. Source ownership map

### 3.1 Inherited base records

Source:
- src/engines/source_grounded_subject_engine.py
- src/engines/global_core.py

Static proof:
1. Identify all 25 subject IDs from the literal GlobalCore engine map.
2. Verify each mapped engine class inherits SourceGroundedSubjectEngine through the approved inheritance grammar.
3. Read the two base CapabilitySpec declarations in SourceGroundedSubjectEngine.__init__.
4. Propagate each base declaration to all 25 canonical subjects.
5. Emit one domain_query and one knowledge_search record per subject.
6. Preserve the shared handler binding to _search_knowledge.
7. Attach the same base input/output model refs only after model approval.

The static result is 50 distinct contract IDs, not two global IDs. Subject-specific policy, source scope and authorization remain separate even when model classes are reused.

### 3.2 Direct custom declarations

Direct source modules (14):
- astronomy_engine.py
- bangla_engine.py
- biology_engine.py
- chemistry_engine.py
- economics_engine.py
- electronics_engine.py
- english_engine.py
- geography_engine.py
- ict_engine.py
- mathematics_engine.py
- music_engine.py
- physics_engine.py
- statistics_engine.py
- computer_science_engine.py

Expected declaration count: 27.

Static proof:
1. Locate every CapabilitySpec constructor call in each listed module.
2. Bind positional/keyword arguments using the exact CapabilitySpec dataclass field schema.
3. Resolve capability_id and required_fields from literal values only.
4. Resolve the loader through the approved direct lambda pattern.
5. Bind the enclosing engine class to its literal subject_id via the constructor chain.
6. Confirm each declaration is in the expected class/constructor scope.
7. Emit one identity per (subject_id, capability_id, contract_version).
8. Preserve unresolved/unsupported syntax as a finding; never drop the declaration.

### 3.3 Shared registration rows

Source:
- src/engines/cross_discipline_capabilities.py
- 11 subject engine modules that call register_discipline_capabilities(self)

Expected rows: 31.

Static proof:
1. Parse the literal capabilities dictionary inside register_discipline_capabilities.
2. Extract each subject key and its literal list of four-element tuples.
3. Resolve each tuple to capability ID, description, handler name and required_fields.
4. Verify the engine constructor passes self to register_discipline_capabilities after base initialization.
5. Verify the subject ID propagation chain using the exact P2 proof from Batch 277.
6. Verify the exact loop target order and CapabilitySpec constructor argument mapping.
7. Verify the default-bound lambda captures the handler name.
8. Emit a subject-scoped record for each registration tuple.
9. Reject ambiguous subject propagation, tuple arity changes, aliasing, mutation or unsupported loop/control-flow.

The shared handler function is not a global capability identity. A shared handler registered under two subject IDs yields two contract identities.

### 3.4 Global tools

Source:
- src/engines/engine_registry.py

Expected definitions: 3.

Static proof:
1. Locate the literal EngineCapability definitions list in build_default_registry.
2. Bind all seven dataclass fields.
3. Resolve nested handler definitions through the exact local function binding proof.
4. Verify the single register loop receives the corresponding definition variable.
5. Emit global:safe_arithmetic, global:symbolic_math and global:graph_engine.
6. Do not call the handlers or import their scientific dependencies.

## 4. Build-time reconciliation algorithm

### Phase A — Source snapshot

- Pin Git commit and tree SHA.
- Read only the allowlisted source paths.
- Verify each Git blob ID and raw SHA-256.
- Reject path traversal, symlinks/submodules outside the approved source policy and missing blobs.
- Record parser/runtime version and extractor grammar version.
- Do not import the application package.

### Phase B — Static extraction

- Run the PR0 full AST inventory and candidate discovery.
- Apply exact EX01–EX18 extraction rules.
- Apply binding proofs P1–P7 from Batch 277.
- Preserve every candidate and terminal classification.
- Emit source locators, pattern IDs and binding proof receipts.
- Do not execute expressions, instantiate engines, invoke handlers or load dynamic imports.

### Phase C — Identity assembly

For each declaration owner, produce a normalized identity candidate:
- scope;
- canonical subject_id or null;
- capability_id;
- contract_version;
- declaration source kind;
- handler source reference;
- required_fields/input_fields;
- model refs (missing until D-01 model declarations are approved);
- policy refs (missing until approved);
- source evidence.

Identity key:
(scope, subject_id|null, capability_id, contract_version).

### Phase D — Duplicate and ownership checks

- Sort records by canonical identity key.
- Detect duplicate exact identity keys.
- Detect same capability ID under different subjects; retain as separate records if source proves different scope.
- Detect same subject/capability with conflicting versions.
- Detect a shared handler mapped to a subject without a verified registration tuple.
- Detect an identity with no unique handler source reference.
- Detect a model_ref reused across contracts without an approved equivalence record.
- Do not auto-merge duplicate records based on matching names or handler symbols.

### Phase E — Cross-layer reconciliation

Extract and compare:
- GlobalCore subject factory map;
- inherited base declarations;
- direct CapabilitySpec declarations;
- shared registration rows;
- global EngineCapability definitions;
- QuestionRouter static contract IDs;
- TaskPlanner capability catalogue IDs;
- EngineOutputValidator capability IDs;
- capability_catalog manifest IDs.

Produce explicit differences:
- source declared but router absent;
- router entry but no source declaration;
- source declared but validator absent;
- validator entry but no router entry;
- runtime manifest extra/missing;
- identity/model/policy reference unresolved.

### Phase F — Contract metadata binding

Only after owner-approved model and policy refs exist:
- resolve each model_ref from the static symbol map;
- generate validation and serialization schemas;
- compute schema digests;
- resolve semantic validator and policy refs;
- bind resource/dependency/verification/display metadata;
- create immutable contract records.

Until then, the static inventory may be COMPLETE as a source declaration inventory but the D-01 contract registry status remains INCOMPLETE/NOT_RELEASEABLE.

### Phase G — Registry output

Emit:
- 111-row identity table;
- per-source declaration count;
- per-subject capability count;
- per-layer parity report;
- unresolved candidate list;
- duplicate/ownership findings;
- model/policy missing refs;
- source and extractor receipts;
- registry digest only if canonicalization profile is approved.

## 5. Per-subject count matrix

Every subject must have exactly two inherited rows. The custom count varies by source:

| Subject | Inherited base rows | Direct custom rows | Shared custom rows | Total subject identities |
|---|---:|---:|---:|---:|
| astronomy | 2 | 1 | 0 | 3 |
| bangla | 2 | 1 | 0 | 3 |
| biology | 2 | 1 | 0 | 3 |
| chemistry | 2 | 3 | 0 | 5 |
| economics | 2 | 2 | 0 | 4 |
| electronics | 2 | 1 | 0 | 3 |
| english | 2 | 1 | 0 | 3 |
| geography | 2 | 2 | 0 | 4 |
| ict | 2 | 3 | 0 | 5 |
| mathematics | 2 | 1 | 0 | 3 |
| music | 2 | 1 | 0 | 3 |
| physics | 2 | 3 | 0 | 5 |
| statistics | 2 | 6 | 0 | 8 |
| computer_science | 2 | 1 | 0 | 3 |
| history | 2 | 0 | 2 | 4 |
| business_management | 2 | 0 | 4 | 6 |
| accounting_finance | 2 | 0 | 3 | 5 |
| psychology | 2 | 0 | 3 | 5 |
| sociology_anthropology | 2 | 0 | 3 | 5 |
| political_science | 2 | 0 | 3 | 5 |
| philosophy_ethics | 2 | 0 | 3 | 5 |
| law | 2 | 0 | 2 | 4 |
| engineering | 2 | 0 | 3 | 5 |
| health_sports_science | 2 | 0 | 2 | 4 |
| arts_design | 2 | 0 | 3 | 5 |
| **Total** | **50** | **27** | **31** | **108** |

The table is a source-derived count assertion. A future build must recompute it from pinned blobs and compare exact rows, not trust this static table.

## 6. Reconciliation finding registry

| Code | Finding | Severity | Required action |
|---|---|---|---|
| REG001 | SOURCE_IDENTITY_MISSING | blocker | add source declaration or remove stale expected record after review |
| REG002 | DUPLICATE_CONTRACT_ID | blocker | resolve duplicate owner/version |
| REG003 | SUBJECT_SCOPE_MISMATCH | blocker | correct subject propagation proof |
| REG004 | HANDLER_REF_UNRESOLVED | blocker | resolve direct/shared/global handler binding |
| REG005 | MODEL_REF_MISSING | blocker | assign approved model symbol |
| REG006 | MODEL_REF_UNRESOLVED | blocker | fix static symbol map |
| REG007 | POLICY_REF_MISSING | blocker | assign route/admission/verification/display policy |
| REG008 | ROUTER_ENTRY_WITHOUT_CONTRACT | blocker | remove stale router entry or add approved source contract |
| REG009 | CONTRACT_NOT_ROUTABLE | policy finding | preserve blocked/internal status explicitly |
| REG010 | VALIDATOR_ENTRY_WITHOUT_CONTRACT | blocker | remove stale validator entry or add approved contract |
| REG011 | OUTPUT_VALIDATION_MISSING | blocker for execution | provide output model or keep capability blocked |
| REG012 | RUNTIME_MANIFEST_MISMATCH | blocker | reconcile static and runtime declarations |
| REG013 | UNSUPPORTED_DECLARATION_SYNTAX | partial | add reviewed extractor grammar; no guessing |
| REG014 | INHERITED_BASE_EXPANSION_MISMATCH | blocker | verify all 25 subject constructors |
| REG015 | SHARED_REGISTRATION_PROPAGATION_UNPROVEN | blocker | resolve constructor/subject binding chain |
| REG016 | GLOBAL_REGISTRY_DEFINITION_MISMATCH | blocker | reconcile EngineCapability list and registration loop |
| REG017 | DUPLICATE_MODEL_REF_WITHOUT_EQUIVALENCE | blocker | add model reuse proof or split refs |
| REG018 | STALE_ROUTER_OR_VALIDATOR_SNAPSHOT | blocker | regenerate from same registry snapshot |

## 7. Static proof vs runtime smoke test

### 7.1 Static declaration proof

Static proof establishes:
- source declaration exists;
- identity and required fields are literal/resolvable under the approved grammar;
- handler symbol and subject ownership are statically bound;
- inheritance/shared registration patterns match;
- all candidates are classified;
- identity counts and source spans reconcile.

It does not establish:
- imports succeed;
- dependencies are installed;
- handlers execute;
- numerical results are correct;
- timeouts/resource budgets work;
- output validation passes;
- external references are authoritative.

### 7.2 Runtime manifest smoke test

In a fresh isolated process:
- instantiate one engine at a time through the approved GlobalCore factory;
- read capability_manifest only;
- do not invoke any loader/handler;
- compare returned identity, required_fields and version against static extraction;
- build the three global registry declarations and compare names/input/output fields;
- assert heavy scientific modules remain absent from sys.modules;
- close/discard the process.

A runtime mismatch does not rewrite the static registry automatically. It creates REG012 and blocks release.

### 7.3 Handler execution tests

Handler execution and independent correctness remain separate test layers:
- L1 direct handler behavior;
- L2 typed schema;
- L3 router grounding;
- L4 planner/plan integrity;
- L5 orchestrator integration;
- L6 output validation;
- L7 API/browser contract;
- L8 resource/security.

A static registry pass is not evidence that any handler is production-ready.

## 8. Source-of-truth policy

- CapabilitySpec is the source owner for inherited and direct subject capability declarations.
- The shared registration declaration is the source owner for 31 shared-handler identities.
- EngineCapability is the source owner for three global tools.
- ContractRegistry is a derived immutable aggregate, not a fourth manually edited identity list.
- QuestionRouter, TaskPlanner, ExecutionOrchestrator, GlobalCore, EngineRegistry, OutputValidator and capability_catalog are projections/consumers of the same snapshot.
- Any manual duplicate list is temporary migration data and must be deleted after parity closure.
- A handler without a complete contract record remains non-executable through the approved orchestrator path.

## 9. Acceptance gates

- [ ] Static source extraction yields 50 inherited + 27 direct + 31 shared + 3 global = 111.
- [ ] Per-subject counts match the table in Section 5.
- [ ] Every identity has source file/blob/span evidence.
- [ ] Every handler reference is unique and statically resolved.
- [ ] No candidate declaration is silently skipped.
- [ ] Duplicate identity and version conflicts are fatal.
- [ ] All 25 subject modules pass the base inheritance/subject ID proof.
- [ ] All 11 shared subject modules pass registration propagation proof.
- [ ] All three global tools pass EngineCapability binding proof.
- [ ] Router/validator/catalogue differences are emitted, not silently normalized.
- [ ] Runtime manifest smoke matches static extraction exactly.
- [ ] Runtime smoke does not invoke handlers or load heavy dependencies.
- [ ] Model/policy refs are mandatory before registry release.
- [ ] Registry generation is deterministic for the same source/config snapshot.

## 10. Status and next batch

D-01 remains PENDING. The source-of-truth algorithm is now defined across all 111 identities. It uses existing declaration owners, static AST extraction and a separate runtime manifest smoke test; it does not introduce a fourth manually maintained capability list.

**Next Batch 390 — D-01 Registry Record Schema Validation, Cross-Reference Integrity and Model Reuse Equivalence Rules.**

- Define validation of the canonical record itself, including required/nullable/conditional metadata.
- Specify referential integrity between model refs, validators, policies, resource profiles, dependencies and source handlers.
- Define formal equivalence evidence for reused model classes across multiple identities.
- Define how contract records are rejected when a referenced model/policy is missing or incompatible.
- Documentation-only; no registry implementation or tests created.
