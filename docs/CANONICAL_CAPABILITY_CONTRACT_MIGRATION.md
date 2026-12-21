# Canonical Capability Contract — Research and Migration Audit

**Status:** evidence-based design and code audit. This document does not claim that the canonical typed contract is implemented.

## Executive decision

MindLoom should converge on **one versioned, typed capability contract generated from the actual runtime declarations**. The router, planner, orchestrator, output validator, readiness report, tests, and telemetry should consume the same capability identity and compatible schema version.

Do not solve this by creating another registry or by immediately deleting the router map. The existing router map contains required and optional input fields that the current subject-engine manifest does not yet express. A blind replacement would silently reject valid inputs or accept malformed ones. First reconcile declarations; then migrate consumers in small, testable steps.

## Why this direction is stronger

### 1. Education needs more than a fluent answer

The 2026 component-centric survey of LLM and agentic tutoring systems identifies four enduring tutoring functions: pedagogical policy, domain grounding, learner state, and interaction/interface, coordinated by orchestration. It also warns that response-level proxies are not the same as measured learning gains. MindLoom's architecture therefore must connect capability execution to learner state and teaching decisions, but evaluate those layers separately.

### 2. Autonomy without contracts is uncontrolled tool access

OWASP's 2026 agentic security guidance emphasizes least agency, scoped permissions, explicit authorization, and protection against tool misuse and privilege abuse. A model-generated tool name must never be treated as permission. The runtime must resolve an exact capability ID, validate the payload, check subject/risk/policy, and revalidate immediately before execution.

### 3. Contracts make the system testable and portable

JSON Schema 2020-12 provides a standard vocabulary for structural input/output validation: types, required properties, bounds, enumerations, arrays, and object constraints. It is a suitable structural foundation, but it does not express all domain semantics. Units, preconditions, resource budgets, safety class, dependencies, and oracle evidence should be explicit MindLoom metadata alongside the JSON Schema rather than hidden inside prompt text.

### 4. Observability must follow the actual execution path

OpenTelemetry's GenAI conventions distinguish agent invocation and tool execution spans. MindLoom should record plan creation, policy decision, tool invocation, validation, and teaching response as traceable events. Do not record raw student content or secrets by default; use redacted identifiers and bounded metadata.

## Current repository findings (inspected at PR head `5e59a3161e068989a546314c58f1797e5875ae16`)

| Component | Current evidence | Consequence |
|---|---|---|
| `src/engines/question_router.py` | Contains a large static `_ENGINE_CONTRACTS` map with required and optional field sets, plus a separate `_ALLOWED_SUBJECTS` set. | Routing knowledge is duplicated and can drift from engine declarations. |
| Subject engine manifests | `GlobalCore.capability_manifest(subject)` reads one subject on demand. Existing declarations expose capability ID, state, version, description, and required field names. | There is no authoritative typed schema or declared optional-field contract yet. |
| `src/engines/capability_catalog.py` | Produces subject-scoped records and a stable hash. It labels missing field types as `not_declared`, output types as `not_declared`, resource profiles as `unmeasured`, and the result as `declarations_only`. | This is an honest discovery layer, not yet a complete executable contract. |
| `src/engines/engine_registry.py` | Shared callable capabilities expose input/output field names, subjects, version, description, and handler. | Shared and subject capability declarations are not yet represented by one common schema. |
| `src/engines/output_validator.py` | Maintains a separate `_SUBJECT_ENGINE_CAPABILITIES` allowlist and capability-specific deterministic checks. | Output release policy is another source of capability identity and must be reconciled, not casually deleted. |
| `src/engines/task_planner.py` | Uses the catalogue to discover candidates, rejects undeclared requested capabilities, and binds plans to the catalogue hash/schema version. | Planning is now manifest-aware, but candidate selection and intent interpretation remain partly route-driven. |
| `src/engines/execution_orchestrator.py` | Rechecks the current catalogue hash and route/plan identity; executes only the planned candidate set. | Plan binding exists, but budget, deadline, cancellation, retry, and durable-run contracts remain incomplete. |

### Critical design constraint

The router's optional fields cannot be reconstructed from the current manifest because the manifest exposes required fields only. Likewise, the validator allowlist represents output-policy coverage, not merely whether a capability exists. Treating these lists as interchangeable would conflate:

- capability existence;
- input admissibility;
- executable handler availability;
- output structural validity;
- independent domain verification;
- permission to display a result.

These are separate questions and should remain separate fields/evidence states in the canonical contract.

## Proposed canonical capability record

Use JSON-compatible data, stable identifiers, and a versioned schema. The following is a design shape, not a claim about current code:

```json
{
  "contract_schema_version": "2.0",
  "capability_id": "physics:projectile_motion",
  "capability_version": "1.0.0",
  "owner": {
    "kind": "subject",
    "subject_id": "physics"
  },
  "lifecycle": {
    "state": "declared",
    "handler_status": "not_assessed",
    "verification_status": "not_assessed"
  },
  "input_schema": {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "type": "object",
    "properties": {
      "speed_m_s": {"type": "number", "minimum": 0},
      "angle_deg": {"type": "number", "minimum": 0, "maximum": 90},
      "gravity_m_s2": {"type": "number", "exclusiveMinimum": 0},
      "initial_height_m": {"type": "number", "minimum": 0}
    },
    "required": ["speed_m_s", "angle_deg"],
    "additionalProperties": false
  },
  "semantics": {
    "units": {
      "speed_m_s": "m/s",
      "angle_deg": "degree",
      "gravity_m_s2": "m/s^2",
      "initial_height_m": "m"
    },
    "preconditions": ["All supplied values are finite real numbers."]
  },
  "output_schema": {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "type": "object",
    "required": ["ok"],
    "properties": {
      "ok": {"type": "boolean"}
    }
  },
  "execution": {
    "target": "python_worker",
    "dependencies": [],
    "timeout_ms": null,
    "memory_limit_mb": null,
    "max_input_bytes": null,
    "idempotent": true
  },
  "governance": {
    "risk": "low",
    "approval": "not_required_for_local_calculation",
    "data_classification": "student_question"
  },
  "verification": {
    "structural_tests": "not_assessed",
    "independent_oracle": "not_assessed",
    "metamorphic_tests": "not_assessed",
    "human_review": "not_assessed",
    "learner_outcome": "not_assessed"
  },
  "limitations": []
}
```

Implementation rules:

- JSON Schema is for structural validation; domain preconditions and units need explicit semantic validation.
- Use a controlled unit vocabulary and conversions. Never silently assume a unit when it changes the result.
- No arbitrary Python expressions, imports, or executable callbacks in manifest data.
- Never place secrets, student records, or raw prompt content in the manifest.
- Do not claim a handler is available because a dependency is importable. Resolve actual handler readiness separately.
- Hash a canonical serialization of all execution-relevant contract fields. Keep verification evidence/version in the hash when it affects release eligibility.
- A handler implementation change must bump a declared implementation/capability version; document and test that rule. A manifest hash alone does not magically detect source-code changes if the version was not bumped.

## Migration plan — safe order

### Stage 0: Freeze the evidence baseline (no behavior change)

1. Enumerate every subject manifest capability.
2. Enumerate every router capability and its required/optional fields.
3. Enumerate every validator allowlist entry and the exact checks implemented for it.
4. Enumerate every shared registry capability and its handler contract.
5. Produce a discrepancy report: router-only, manifest-only, validator-only, shared-only, duplicate IDs, subject mismatch, and field mismatch.

**Gate:** no consumer is changed until every discrepancy is explained by code evidence or explicitly marked unresolved.

### Stage 1: Extend the existing declarations

Add typed input/output schemas and optional fields to the existing capability declaration source. Do not create a parallel registry. Migrate only capabilities whose schemas can be proven from their current implementation and tests.

**Gate:** existing valid routes still pass; missing, extra, wrong-type, non-finite, out-of-range, and wrong-unit values fail safely.

### Stage 2: Make router resolution manifest-driven

The model may propose a capability ID and candidate values, but deterministic code must:
1. resolve the exact ID in the selected subject's manifest;
2. validate every field against its schema;
3. verify that values are grounded in the question or explicitly supplied context;
4. reject unknown fields and missing required values;
5. ask one concise clarification when a required value is absent;
6. retain the existing extraction/grounding checks until equivalent tests prove the replacement.

**Gate:** router tests prove no unsupported capability, invented value, or subject mismatch can pass.

### Stage 3: Make the planner emit an auditable bounded plan

Each action should include exact capability ID/version, validated input reference, dependency edges, expected output contract, risk, resource budget, idempotency, and stop conditions. Planning must not execute tools.

**Gate:** plan is rejected if the manifest version changes, input schema fails, dependency is unavailable, or the total budget is insufficient.

### Stage 4: Enforce at the execution boundary

Immediately before each call, re-resolve capability and validate authorization, subject ownership, schema, resource budget, timeout, cancellation state, and retry classification. A plan is not a permission token. Never retry non-idempotent side effects automatically.

**Gate:** stale-plan, TOCTOU, malicious-extra-field, timeout, cancellation, exhausted-budget, and non-idempotent-retry tests pass.

### Stage 5: Separate output release from correctness evidence

The validator should resolve output schema and verification policy from the canonical contract, but keep the evidence classes distinct:
- structural/schema validation;
- deterministic independent oracle;
- metamorphic properties;
- source support;
- human/domain review;
- learner-outcome evidence.

A capability may be executable while still unverified. The user-facing response must disclose the actual evidence level.

**Gate:** no capability is marked verified solely because it is registered, returns `ok=true`, or passes schema validation.

### Stage 6: Instrument the lifecycle

Trace route resolution, plan creation, policy decision, capability execution, output validation, and learner-facing explanation. Record capability/version, schema hash, outcome, duration, retry count, and redacted error category. Avoid default capture of raw student inputs.

**Gate:** a failed lesson can be replayed from safe structured metadata, with sensitive content excluded or separately access-controlled.

## Why MindLoom could become unusually strong

The proposed advantage is not "more agents" or "more libraries." It is the combination of:

1. **Open-ended questions + bounded execution:** the model interprets a broad request, but only typed, declared capabilities can execute.
2. **Cross-subject reuse without topic hardcoding:** shared tools can be selected when their contract fits the task, while subject ownership remains explicit.
3. **Independent correctness evidence:** a capability's release status reflects its own evidence, not a system-wide smoke test.
4. **Pedagogical feedback loop:** verified results are converted into an explanation suited to the learner, then optional practice or a learner-initiated "I didn't understand this part" path can guide reteaching.
5. **Low-resource execution:** capability-level lazy loading and measured resource profiles avoid importing every scientific package for every question.
6. **Auditable autonomy:** every decision has a capability, policy, budget, result, and validation trail.

This is a credible path to a leading system, not proof that MindLoom is already the best. The claim must be earned through reproducible comparisons on correctness, teaching quality, delayed retention, transfer, Bangla/English parity, latency, cost, reliability, and security.

## Research references

- Létourneau et al. (2025), *A systematic review of AI-driven intelligent tutoring systems (ITS) in K-12 education*, npj Science of Learning. https://www.nature.com/articles/s41539-025-00320-7
- *What makes an LLM a tutor? A component-centric survey of LLM-based and agentic tutoring systems* (2026). https://link.springer.com/article/10.1007/s44336-026-00047-y
- JSON Schema, Draft 2020-12 specification. https://json-schema.org/specification
- OWASP, *Top 10 for Agentic Applications 2026* and least-agency guidance. https://genai.owasp.org/agentic-applications-2026/
- OpenTelemetry, GenAI agent and tool-execution semantic conventions. https://github.com/open-telemetry/semantic-conventions-genai

## Verification and scope

- This batch is a research and code-inspection artifact.
- No runtime code, dependencies, database schema, or production configuration was changed by this document.
- CI run #2355 on PR head `5e59a3161e068989a546314c58f1797e5875ae16` passed `unit-tests` and `web-build`; `topic-benchmark` was skipped.
- The PR remains Draft and unmerged. No production migration or deployment was performed.
