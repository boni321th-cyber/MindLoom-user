# D-01 Canonical Contract Record Schema, Immutable Snapshot and Digest Design — Batch 386

**Document ID:** MINDLOOM-ARCH-391  
**Research batch:** 386  
**Status:** IN_RESEARCH / DRAFT — canonical record and snapshot design; no registry code created  
**Application source baseline:** main 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Parent:** Documents 386–390  
**Decision:** D-01 and D-06 remain PENDING owner approval

---

## 1. Executive result

The contract registry must be the single source of truth for all 111 identities. It must bind identity, input/output models, schema projections, handler source, semantic validation, admission/resource policy, verification, display policy and compatibility adapter into one immutable snapshot.

The existing capability catalogue digest is not JCS. It currently uses Python json.dumps with sort_keys=True and compact separators. This produces a deterministic representation for the current limited payload under the current Python serializer, but it does not establish RFC 8785 compliance or cross-language canonical bytes. The catalogue's Bengali descriptions are escaped by the Python default ensure_ascii behavior; JCS has its own string serialization and UTF-16 property sorting rules. The two digest formats must be separately named and versioned.

Recommended digest layers:
1. schema digest per model and projection;
2. contract-record digest per identity;
3. subject-manifest digest per subject;
4. complete registry-snapshot digest;
5. runtime build fingerprint;
6. per-execution receipt digest.

Do not collapse all of these into one opaque hash.

## 2. Canonical identity grammar

### 2.1 Identity keys

Use immutable, canonical IDs:
- subject-scoped: subject:{canonical_subject_id}:{capability_id}
- global: global:{capability_id}

Examples:
- subject:mathematics:linear_equation
- subject:mathematics:domain_query
- subject:mathematics:knowledge_search
- subject:accounting_finance:financial_ratios
- global:safe_arithmetic
- global:symbolic_math
- global:graph_engine

The canonical subject is resolved after alias normalization. The original user-supplied subject alias is retained in the request/audit record, but it is not part of the contract identity. Capability IDs remain lowercase snake_case as in the source declarations.

### 2.2 Identity invariants

- Exactly 111 active identity rows in the current scope: 108 subject-scoped + 3 global.
- No duplicate contract_id.
- Each identity has a non-empty contract_version and scope.
- Every subject-scoped identity references one of the 25 canonical subject IDs.
- Global identities have subject_id=null and global scope.
- A contract ID is never reassigned to a different semantic capability.
- Renaming a capability creates a migration/alias decision; it does not silently overwrite an existing ID.
- A disabled or blocked identity remains in the registry with an explicit status and reason; it is not deleted from the evidence record.

## 3. Canonical contract record

The following field groups define the logical record. The final serialized property names and required/optional choices require D-01 approval.

| Group | Required fields | Purpose |
|---|---|---|
| identity | contract_id, scope, subject_id, capability_id, contract_version | stable identity and version |
| ownership | owner_role, review_status, reviewed_at, approval_reference | accountable ownership and approval |
| engine | engine_module_ref, engine_factory_ref, engine_version | subject/global execution binding |
| handler | handler_symbol_ref, handler_source_path, handler_source_blob_sha256, handler_source_span | source provenance |
| input | input_model_ref, input_schema_validation_digest, input_schema_serialization_digest | typed input contract |
| output | output_model_ref, output_schema_validation_digest, output_schema_serialization_digest | typed output contract |
| semantic | semantic_validator_ref, semantic_validator_version, semantic_policy_digest | domain-specific validation |
| routing | route_disposition, allowed_intents, router_policy_ref | LS/SIO/internal/blocked route policy |
| authorization | authorization_policy_ref, learner_data_policy_ref | permission and privacy boundary |
| admission | resource_profile_ref, timeout_profile_ref, concurrency_class, cancellation_policy | bounded execution |
| verification | assurance_level, verification_policy_ref, oracle_profile_ref | correctness evidence |
| display | display_policy_ref, warning_profile_ref, review_requirement | learner-facing release policy |
| compatibility | legacy_contract_version, compatibility_adapter_ref, migration_status | V0/V1 transition |
| dependencies | dependency_profile_ref, required_package_lock_digest | reproducible handler environment |
| evidence | source_evidence_refs, golden_vector_set_ref, audit_status | traceable review evidence |
| lifecycle | enabled, blocked_reason, deprecated_by, supersedes | safe lifecycle transitions |

No record may contain secret values, learner data, API tokens or environment variable contents. A reference to a secret manager key name may be allowed only if it does not expose the secret itself and is needed for runtime configuration.

### 3.1 Model references

Model references must be static code-owned symbols, for example:
- src.schemas.capabilities.statistics.DescriptiveStatisticsInputV1
- src.schemas.capabilities.statistics.DescriptiveStatisticsOutputV1
- src.schemas.base.KnowledgeQueryInputV1
- src.schemas.base.KnowledgeRetrievalOutputV1

The examples are naming illustrations only. Do not dynamically import a model class from a request, LLM output, catalogue string or database field. The registry loader must resolve only a pre-approved symbol map generated from code-owned declarations.

### 3.2 Version dimensions

Keep these versions distinct:
- contract_version: public input/output and semantic behavior;
- model_schema_version: Pydantic model structure/projection;
- validator_version: domain validation logic;
- admission_policy_version: resource/timeout/concurrency rules;
- verification_policy_version: oracle/assurance rules;
- display_policy_version: what the learner may see;
- engine_version: subject engine implementation;
- registry_schema_version: record format;
- canonicalization_version: digest byte-generation algorithm.

Changing one dimension must not silently mutate the others. The contract record digest changes whenever a referenced dimension changes.

## 4. Schema digest rules

For each input and output model, store two separate schema digests:
- validation_schema_digest;
- serialization_schema_digest.

Also store:
- model qualified symbol;
- Pydantic version;
- pydantic-core version;
- schema dialect URI;
- generated schema raw-byte digest;
- canonical digest algorithm/version;
- resolved $defs/$ref inventory;
- schema generation warnings;
- external JSON Schema validator name/version/result.

The schema digest is a hash of the schema projection, not a hash of Python source alone. The runtime build fingerprint separately includes the model source blob and dependency lock.

A model class reused by multiple identities may share schema digests, but every identity still carries its own contract record and policy references.

## 5. Digest layers

| Digest | Input | Purpose | Changes when |
|---|---|---|---|
| model_schema_digest | validation or serialization schema projection | detect model schema changes | field/type/default/constraint/schema generation changes |
| contract_record_digest | canonical identity record excluding its own digest | detect contract/policy/source reference changes | identity/version/model/validator/policy/resource/evidence reference changes |
| subject_manifest_digest | sorted subject-scoped contract record digests | bind one subject's contract set | any contract in subject changes |
| registry_snapshot_digest | registry schema version + all 111 sorted contract records + subject manifests | bind one immutable registry generation | any included contract or manifest changes |
| runtime_build_fingerprint | source commit/tree, lockfile digest, Python runtime, Pydantic pair, relevant package versions | identify executable build | code/dependency/runtime changes |
| execution_receipt_digest | registry digest + build fingerprint + contract ID/version + validated input/output digests + policy/verification decisions | reconstruct one execution decision | each request/execution |

Do not include volatile fields such as created_at, cache hits, worker PID, deployment URL, request ID, learner text, runtime health counters or current availability in the semantic registry digest. Store them in snapshot metadata or execution telemetry.

Do include stable policy defaults, model refs, source hashes, dependency lock digest and all contract version identifiers.

## 6. Canonicalization decision

### 6.1 Existing catalogue digest

Current capability_catalog builds a digest payload and calls Python json.dumps with sort_keys=True and compact separators. It does not explicitly set ensure_ascii, allow_nan or strict duplicate-key behavior. It is not labelled with a canonicalization version.

The current payload mostly contains strings, booleans, lists and dictionaries. The current hash is useful for same-runtime stale-plan detection, but it must be called something like PYTHON_JSON_SORTED_V1, not JCS.

### 6.2 Proposed JCS profile

RFC 8785 JSON Canonicalization Scheme is a suitable candidate for a cross-language digest format because it defines deterministic primitive serialization, constrains inputs to I-JSON and recursively sorts object properties. It is an Informational RFC, not an Internet Standards Track specification. [1]

If D-06 approves JCS:
- use a reviewed RFC 8785 implementation;
- reject NaN and Infinity before canonicalization;
- reject invalid Unicode/lone surrogate values;
- enforce the I-JSON constraints;
- use ECMAScript-compatible number serialization;
- recursively sort property names using UTF-16 code-unit order;
- preserve array order;
- encode final canonical bytes as UTF-8;
- pin the canonicalizer package/version and test against RFC Appendix B and Appendix G vectors;
- publish canonicalization_version=JCS_RFC8785_V1.

Do not implement JCS as merely json.dumps(sort_keys=True). Python's default float representation, ensure_ascii behavior, property ordering and acceptance of non-finite values are not a compliant substitute.

### 6.3 Migration from current digest

- Preserve existing catalog schema version 1.0 and its current hash as legacy manifest hash.
- Introduce contract_registry_schema_version 2.0 with an explicit canonicalization_version.
- During transition, emit both legacy_manifest_hash and new registry_snapshot_digest.
- Do not compare one digest type with another.
- TaskPlanner and ExecutionOrchestrator must switch together to the same new digest version.
- Remove legacy hash only after all plans/clients/workers have migrated and the compatibility window closes.

## 7. Immutable snapshot lifecycle

### 7.1 Build phase

1. Pin source commit and full Git tree.
2. Pin dependency lock and runtime fingerprint.
3. Resolve all 111 identity records.
4. Resolve all model symbols from the static code-owned map.
5. Generate validation and serialization schemas.
6. Validate schemas against the declared dialect.
7. Verify all 111 input/output references and all policy/validator refs.
8. Run static parity checks for router, planner, orchestrator, GlobalCore, EngineRegistry and OutputValidator.
9. Generate all digest layers.
10. Run golden-vector and registry consistency checks.
11. Produce a candidate snapshot artifact and machine-readable report.

A candidate snapshot is not active until every mandatory gate passes.

### 7.2 Activation phase

- Keep the previous snapshot immutable and readable for in-flight requests.
- Publish the new snapshot as a complete immutable object.
- Atomically switch the active snapshot pointer/generation.
- New requests pin the new generation at entry.
- In-flight requests continue with their pinned generation.
- No request may read part of an old snapshot and part of a new snapshot.
- If activation fails, the old snapshot remains active.

### 7.3 Request pinning

At request entry, create an immutable execution context containing:
- registry_snapshot_digest;
- runtime_build_fingerprint;
- canonical subject;
- contract_id and contract_version;
- input/output model refs and digests;
- policy refs/versions.

Pass this context through QuestionRouter, TaskPlanner, ExecutionOrchestrator, GlobalCore/EngineRegistry and OutputValidator. Do not re-fetch the active registry independently at each layer.

If a new generation activates mid-request, the request remains bound to its original snapshot. This prevents a plan validated against one registry from executing against another.

### 7.4 Stale plan handling

A plan carries:
- registry_snapshot_digest;
- contract_id(s);
- contract_version(s);
- subject_manifest_digest;
- route/payload binding digest.

At execution:
- exact digest match: continue;
- digest mismatch: return stale_contract_snapshot, do not call handler, re-plan only in a new explicit planning step;
- missing snapshot: fail closed for capability execution;
- unknown contract ID: reject;
- model/schema digest mismatch: reject;
- policy/resource/verification version mismatch: reject.

Never silently auto-upgrade a plan to the current contract version.

## 8. Cache and invalidation design

Current source:
- capability_catalog._subject_declarations uses lru_cache(maxsize=25);
- capability_catalog._shared_declarations uses lru_cache(maxsize=1);
- GlobalCore.get_global_core uses lru_cache(maxsize=1).

Python documents that lru_cache is thread-safe for cache coherence, but the wrapped function may run more than once concurrently before the first result is cached; cache_clear is available for invalidation. It is not a distributed invalidation protocol or a call-once guarantee. [2]

Recommended approach:
- cache immutable registry snapshots by registry_snapshot_digest;
- cache model adapters by (model_ref, schema_digest, Pydantic version);
- cache contract records by (registry_snapshot_digest, contract_id);
- never key a schema/model cache only by capability name;
- use generation-keyed caches to prevent stale objects being returned after a snapshot change;
- retain the prior snapshot while in-flight requests reference it;
- clear old generations only after no request/worker can reference them;
- use an explicit lock/single-flight builder if snapshot construction must happen once per process;
- in multi-worker deployments, compare each worker's active digest with the deployment's expected digest and drain workers that disagree.

The current lru_cache decorators are acceptable for immutable code declarations inside a process, but they cannot support hot-updated contract metadata without an explicit generation mechanism.

## 9. Existing capability catalogue migration

Current catalogue hash covers:
- schema_version;
- subject;
- engine_version;
- capability rows.

It does not cover:
- typed input/output model refs;
- schema digests;
- semantic validators;
- route disposition;
- authorization and learner-data policy;
- resource profile and enforced timeout;
- oracle/verification policy;
- display policy;
- compatibility adapter;
- dependency lock fingerprint.

The new registry digest must include these fields. A declaration-only catalogue may remain as a public projection, but it must be generated from the full registry and labelled as a projection rather than an independent source of truth.

## 10. Conditional update and concurrency

If a future administrative API permits contract registry updates, use versioned conditional writes. HTTP If-Match with strong entity-tag comparison is designed to prevent a state-changing request from overwriting a newer representation based on a stale read. [3]

No registry mutation endpoint currently exists in the inspected API. This is a future control, not a reason to add one now.

## 11. Acceptance gates

- [ ] Exactly 111 contract records are present in the snapshot.
- [ ] All contract IDs are canonical, unique and scope-correct.
- [ ] Every input/output model ref resolves to a code-owned symbol.
- [ ] Every schema has validation and serialization digests.
- [ ] All policy/validator/resource/verification refs are versioned.
- [ ] Source and dependency fingerprints are captured.
- [ ] Canonicalization algorithm is explicit; no JCS claim before RFC test vectors pass.
- [ ] Current legacy catalogue digest remains separately labelled.
- [ ] Registry snapshot is immutable after publication.
- [ ] Each request pins one snapshot generation.
- [ ] Planner and executor require exact digest equality.
- [ ] Stale plan cannot execute a handler.
- [ ] Cache keys include snapshot/model version.
- [ ] Multi-worker active digest mismatch is detected.
- [ ] No partial snapshot activation is possible.
- [ ] Registry failure fails closed for capability execution without disabling safe non-computational lesson generation.

## 12. Research references

1. RFC 8785, JSON Canonicalization Scheme: deterministic primitive serialization, I-JSON constraints, recursive property sorting and UTF-8 canonical output. It is Informational: https://www.rfc-editor.org/rfc/rfc8785.html
2. Python functools documentation: lru_cache thread-safety, possible duplicate concurrent computation and cache_clear: https://docs.python.org/3/library/functools.html
3. RFC 9110, HTTP Semantics, If-Match strong comparison for conditional state changes: https://www.rfc-editor.org/rfc/rfc9110.html

## 13. Status and next batch

D-01 and D-06 remain PENDING owner approval. The canonical record, digest layers, immutable snapshot lifecycle, request pinning, stale-plan rejection and cache-generation rules are specified. Existing Python sorted-JSON digest remains a legacy same-runtime manifest hash and is not labelled JCS. No code, registry files, models, tests, dependencies, API, database, migrations, PR, merge or deployment changed.

**Next Batch 387 — D-01 Canonicalization Test Vectors, Digest Compatibility and Snapshot Failure/Recovery State Machine.**

- Define JCS-vs-legacy hash golden vectors and rejection cases.
- Specify model/contract/subject/registry digest dependency graph.
- Define snapshot build, activate, abort, rollback and in-flight retention state machine.
- Specify cache generation, worker digest mismatch and stale-plan error receipts.
- Documentation-only; no canonicalizer or registry implementation created.
