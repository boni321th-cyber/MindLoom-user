# Canonical Capability Identity Contract and Architecture Owner Approval Checklist

**Document ID:** MINDLOOM-ARCH-APPROVAL-210  
**Research batch:** 207  
**Status:** IN_RESEARCH / DRAFT — recommended decision record; no approval inferred  
**Source baseline:** main HEAD 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443

## 1. Recommended canonical identity

The identity of an executable capability must include its ownership scope. A bare capability name is not a safe global identifier.

Recommended immutable reference:

~~~json
{
  "canonical_id": "mathematics:linear_equation",
  "scope": "subject",
  "subject_id": "mathematics",
  "capability_id": "linear_equation",
  "contract_version": "1.0.0",
  "schema_version": "1.0.0"
}
~~~

For shared callable capabilities:

~~~json
{
  "canonical_id": "shared:safe_arithmetic",
  "scope": "shared",
  "subject_id": null,
  "capability_id": "safe_arithmetic",
  "contract_version": "1.0.0",
  "schema_version": "1.0.0"
}
~~~

Rules:
1. canonical_id is immutable once released.
2. Subject capability IDs are always canonical_subject_id:local_capability_id.
3. Shared IDs are always shared:local_capability_id.
4. The canonical subject ID is resolved before capability lookup.
5. Bare names may appear only inside a subject-scoped engine adapter after the canonical ID and subject have been validated.
6. Validator, planner, logs, traces, plan records, audit events and test fixtures must preserve canonical_id.
7. No user or LLM input may choose a handler reference, import path, module path or registry key outside the server-owned manifest.
8. A renamed capability receives a new canonical ID plus a time-bounded compatibility alias; never silently repurpose an old ID.
9. Capability IDs and aliases are case-normalized at the boundary; stored canonical IDs use lowercase snake_case.
10. Duplicate local names across different subjects are allowed only because canonical IDs remain distinct.

## 2. Alias contract

GlobalCore currently owns 19 subject aliases. That mapping should move to a versioned canonical SubjectRegistry shared by router, planner, GlobalCore and API.

Resolution algorithm:
1. accept a string only;
2. Unicode normalize using a documented normalization policy; trim whitespace and casefold;
3. exact-match canonical ID first;
4. otherwise exact-match a registered alias;
5. resolve to exactly one canonical subject;
6. reject ambiguous, unknown or shadowing aliases;
7. attach both original input and canonical subject to an internal audit record;
8. use canonical subject in all downstream route, manifest and policy checks.

Do not use fuzzy matching to silently select an engine. A learner-facing intent model may propose a subject, but the server resolver must accept only a canonical ID or exact registered alias.

Alias registry invariants:
- no alias collides with another canonical subject ID;
- no alias resolves to more than one subject;
- alias cycles are impossible because each alias points directly to a canonical subject;
- alias deprecation includes old/new mapping and expiry version;
- every alias has a test through the same resolver used by GlobalCore and QuestionRouter.

## 3. Contract envelope

Recommended versioned contract shape:

~~~json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "contract_schema_version": "1.0.0",
  "identity": {
    "canonical_id": "mathematics:linear_equation",
    "scope": "subject",
    "subject_id": "mathematics",
    "capability_id": "linear_equation"
  },
  "ownership": {
    "owner": "mathematics",
    "handler_ref": "server-owned-reference"
  },
  "versions": {
    "contract": "1.0.0",
    "input_schema": "1.0.0",
    "output_schema": "1.0.0",
    "implementation": "1.1.0"
  },
  "lifecycle": {
    "state": "implemented",
    "runtime_readiness": "declaration_only",
    "routing_disposition": "prompt_explicit_only",
    "assurance_level": "A1"
  },
  "schemas": {
    "input_ref": "schemas/mathematics/linear_equation.input.v1.json",
    "input_digest": "sha256:...",
    "output_ref": "schemas/mathematics/linear_equation.output.v1.json",
    "output_digest": "sha256:..."
  },
  "execution": {
    "resource_class": "bounded_cpu",
    "max_input_bytes": 8192,
    "max_wall_time_ms": null,
    "max_memory_bytes": null,
    "concurrency_class": "small_cpu",
    "side_effects": "none",
    "idempotent": true
  },
  "verification": {
    "policy_ref": "verification/mathematics/linear_equation.v1.json",
    "oracle_required": true
  },
  "policy": {
    "privacy_class": "learner_input",
    "rights_policy_ref": "policies/learner-input.v1.json",
    "retention_class": "ephemeral"
  },
  "contract_digest": "sha256:..."
}
~~~

This is a shape proposal, not a ready schema. max_wall_time_ms and max_memory_bytes must not remain null for an executable capability; null is acceptable only while runtime_readiness is declaration_only/blocked. The digest must cover canonicalized contract fields and immutable input/output schema digests, excluding the digest field itself. Approval/signature metadata must be stored separately from the content digest.

## 4. Separate lifecycle/readiness/assurance states

These state dimensions are independent.

### Lifecycle
proposed, specified, implemented, disabled, deprecated, retired.

### Runtime readiness
declaration_only, schema_incomplete, dependency_unavailable, adapter_unresolved, resource_unmeasured, resource_admitted, executable, blocked.

### Routing disposition
prompt_explicit_only, prompt_or_structured, structured_input_only, internal_only, blocked.

### Assurance
A0 deterministic structure, A1 independent oracle/reference, A2 authoritative source + qualified review, A3 high-impact/regulated blocked pending governance.

### Per-request execution
planned, admitted, loaded, executed, validated, needs_review, failed, cancelled, timed_out.

A single status field must not combine these dimensions. A capability may be implemented but schema-incomplete; a runtime may be executable but not safe for LLM selection; a valid output may remain needs_review.

## 5. Plan and trace binding

Every plan action must include:
- canonical_id;
- contract_version and contract_digest;
- input_schema_digest and output_schema_digest;
- selected subject and resolved alias (if any);
- input payload digest;
- question/source grounding references;
- router, planner, validator and admission policy digests;
- request ID, issued-at, expiry and idempotency key.

At execution time, re-check all digests and subject/scope binding before loading the handler. Store raw learner input separately under normal access controls; do not place secrets or full sensitive content in public logs or digests.

## 6. Validator interface recommendation

Replace bare-name policy dispatch with an interface conceptually equivalent to:

~~~python
validate(
    capability_ref=CapabilityRef(...),
    output=handler_output,
    input_payload=validated_input,
    verification_context=...
)
~~~

The validator must:
- resolve the canonical ID against the exact manifest version;
- assert subject/scope consistency;
- validate output against the declared output schema;
- run only the registered semantic verifier for that canonical ID;
- return an explicit assurance result and evidence receipt;
- fail closed if schema or policy is missing;
- preserve warnings, assumptions and verification level through API/UI.

Do not call a schema pass an independent oracle. Do not show a verified badge when only structural checks ran.

## 7. Owner approval checklist

The following are the recommended decisions to freeze before implementation. These are not approved until the project owner explicitly accepts them.

| Decision | Recommended default | Reason |
|---|---|---|
| Canonical IDs | subject:capability, shared:name | Avoid cross-subject name collision |
| Alias owner | One versioned SubjectRegistry | Prevent router/GlobalCore drift |
| Alias resolution | Exact match only; no fuzzy auto-routing | Avoid wrong-subject execution |
| Schema dialect | JSON Schema 2020-12 | Explicit interoperable contract |
| Unknown fields | Reject by default (additionalProperties: false) | Prevent hidden/unvalidated input |
| Input coercion | Reject; no bool-as-number, no arbitrary stringification | Stable typed contracts |
| Missing values | Ask clarification; never infer | Preserve user intent |
| Structured data | Schema-driven form/payload | Complex arrays, matrices and code need exact inputs |
| Output | Common envelope + capability-specific result schema | Consistent UI and validator behavior |
| Verification | Separate structural pass from independent oracle | Avoid false correctness claims |
| Runtime budgets | Measured/enforced before activation | Prevent unbounded work |
| Optional libraries | Lazy, pinned and dependency-qualified | Preserve low-weight/free deployment |
| High-impact scope | A3 blocked pending separate governance | Prevent unsupported professional advice |
| Rollout | Additive shadow → canary → parity → deprecate | Reversible migration |
| Merge/deploy | Separate explicit authorization | Research approval is not deployment approval |

## 8. Phase 1 entry criteria

Phase 1 implementation should not begin until:
1. owner approves canonical identity, alias and state model;
2. all 25 subjects and aliases are frozen;
3. 108 effective subject declarations are inventoried by source;
4. 3 shared callable registry capabilities are separated from the 5 additional health-list names;
5. all 58 domain-specific capabilities have verified schemas/dispositions;
6. router/validator parity report is reproducible;
7. direct and integrated test harness is agreed;
8. free-tier runtime resource admission policy is realistic;
9. rollback branch and canary/kill-switch design are documented.

## 9. Status and next batch

This document is a recommended decision record, not owner approval. No source code, test, dependency, API, database, migration, merge or deployment changed.

**Next:** Batch 208 — inspect the actual API/frontend route chain to determine whether QuestionRouter, TaskPlanner, ExecutionOrchestrator and EngineOutputValidator are used in the production learner request path, and whether any alternate route bypasses these gates.
