# 123 — Complete Execution Call-Site, Bypass & Two-Pilot Contract Crosswalk

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 120 — Execution boundary and pilot schema crosswalk  
**Document ID:** MINDLOOM-EXECUTION-CALLSITE-CROSSWALK-123  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — read-only source/test call-site audit and schema examples  
**Audited main commit:** `56bb17cee4f6416a10aa33e1bd8664a921ac86aa`  
**Parents:** 118, 119, 120, 121, 122  
**Scope:** map all production execution boundaries for subject and shared capabilities; identify direct-call bypasses and test-only invocations; define pilot schema projections for linear kinematics and base conversion.  
**Change type:** Documentation only. No code, tests, dependencies, database, merge or deployment changed. No tests were run.

---

## 0. Executive result

The source call graph has two distinct production execution paths:

1. **Subject engine path:** `ExecutionOrchestrator.execute` → `GlobalCore.route` → `DemandDrivenSubjectEngine.execute` → capability handler.
2. **Shared tool path:** `ExecutionOrchestrator.execute` → `EngineRegistry.execute` → shared handler.

The public lesson endpoint calls only the orchestrator. However, the two lower-level execution methods remain callable directly from Python modules/tests, and neither has a central typed schema gate.

**Schema enforcement must exist at both lower-level boundaries, not only at QuestionRouter or API.** The orchestrator may perform an earlier validation for good clarification messages, but internal calls must not bypass admission.

The main source scan found no other production callsite invoking `GlobalCore.route`, `EngineRegistry.execute` or `DemandDrivenSubjectEngine.execute` outside the paths documented below. Tests intentionally invoke engine classes directly to isolate handler behavior; those are not end-to-end route proofs.

---

## 1. Production call-site map

### 1.1 API entry

Source: `api/index.py`.

Production call:
- `_create_lesson` calls `QuestionRouter(ai).understand(question)`;
- then `TaskPlanner().plan(route)`;
- then `_orchestrator().execute(route, plan=plan)`.

API also calls `get_global_core()` for subject enumeration/health checks. Those calls inspect supported subjects and do not execute a capability.

### 1.2 Subject execution

Source: `src/engines/execution_orchestrator.py`, `src/engines/global_core.py`, `src/engines/demand_driven_subject_engine.py`.

Call chain:
1. Orchestrator derives candidate actions from the validated route/plan.
2. If `engine_capability` is planned, it calls `get_global_core().route(subject, capability, payload)`.
3. GlobalCore resolves subject aliases and lazily creates the subject engine instance.
4. GlobalCore calls `engine.execute(capability, payload)`.
5. DemandDrivenSubjectEngine checks that payload is a dict and required keys are present.
6. It lazily loads the handler and invokes it.
7. It checks only that output is a dict with boolean `ok`.

**Missing central controls at the lowest execution boundary:**
- no typed input schema;
- no unknown-key rejection;
- no aggregate/numeric byte bound;
- no semantic unit/field validation;
- no resource reservation/admission state;
- no output schema;
- no schema digest/version in execution receipt.

### 1.3 Shared tool execution

Source: `src/engines/execution_orchestrator.py` and `src/engines/engine_registry.py`.

Call chain:
1. Orchestrator builds a shared-tool payload for safe_arithmetic, symbolic_math or graph_engine.
2. Calls `self.registry.execute(name, payload, subject=subject)`.
3. EngineRegistry checks tool exists, subject compatibility and presence of declared input keys.
4. Calls shared handler.
5. Accepts any dict with an `ok` key and coerces its value with `bool()`.

**Missing central controls:**
- no strict input schema;
- no unknown-field rejection;
- no typed output validation against `output_fields`;
- no resource budget or execution admission;
- no schema digest in action plan.

The shared registry's `input_fields`/`output_fields` remain name-only metadata.

### 1.4 Manifest-only code paths

Source: `src/engines/capability_catalog.py` and `src/engines/global_core.py`.

- `capability_catalog` constructs a GlobalCore to inspect one subject manifest and a shared registry to list callable tools.
- `GlobalCore.capability_manifest` constructs a temporary subject engine to read declarations but does not populate GlobalCore's live `_instances` cache or invoke capability handlers.
- The catalogue is a declaration/readiness description, not an execution route.

This separation is good: manifest inspection should remain side-effect-free and must not load optional capability dependencies.

---

## 2. Call-site inventory

| Call site | Production/test | Operation | Contract gap |
|---|---|---|---|
| `api/index.py::_create_lesson` | Production | orchestrator entry | API request body cap absent in inspected app construction; explicit subject overrides direct capability |
| `ExecutionOrchestrator.execute` | Production | plan validation + dispatch | no CCM input schema resolution |
| `ExecutionOrchestrator → EngineRegistry.execute` | Production | shared tool dispatch | required-key check only; output_fields not enforced |
| `ExecutionOrchestrator → GlobalCore.route` | Production | subject dispatch | no admission/schema check at GlobalCore boundary |
| `GlobalCore.route → engine.execute` | Production | subject handler call | required-key check only |
| `capability_catalog` | Production metadata | manifest inspection | schema type declarations are not present |
| `TaskPlanner` | Production planning | catalogue/declaration checks | does not validate nested payload |
| `tests/test_subject_engine_capability_matrix.py` | Test | direct GlobalCore.route | proves handler execution matrix, not API/LLM/client route |
| `tests/test_cross_discipline_capabilities.py` | Test | direct GlobalCore.route for shared helpers | proves shared helper execution, not lesson reachability |
| `tests/test_subject_engine_batch.py` | Test | direct GlobalCore.route and engine.execute | includes source-ingestion/reviewer lifecycle tests |
| `tests/test_engine_registry.py` | Test | direct EngineRegistry and orchestrator | proves registry/plan behavior, not all lesson API routes |
| `tests/test_engine_metamorphic_properties.py` | Test | direct GlobalCore.route | metamorphic handler properties |
| `tests/test_engine_regression_200.py` | Test | direct GlobalCore.route | regression fixtures |
| `tests/test_chemistry_optional_adapters.py` | Test | direct ChemistryEngine.execute | optional adapter behavior, not target deployment readiness |
| `tests/test_geography_engine.py` | Test | direct GeographyEngine.execute | geometry handler behavior |
| `tests/test_statistics_probability.py` | Test | direct StatisticsEngine.execute | distribution/hypothesis handlers |
| `tests/test_python_static_analysis.py` | Test | direct ComputerScienceEngine.execute | static-analysis handler |
| `tests/test_engine_edge_cases.py` | Test | direct subject engine execute | handler edge cases |

The source scan of the production modules found no independent API/admin/worker code path that invokes subject capability execution directly. If a future background worker, notebook, CLI or plugin calls these methods, it must use the same schema/admission service.

---

## 3. Bypass analysis

### 3.1 Router-only validation is insufficient

QuestionRouter is an LLM proposal boundary. It is not a trusted runtime security boundary. A future internal caller could call GlobalCore.route directly with a crafted payload.

### 3.2 Orchestrator-only validation is insufficient

A future test harness, admin action or worker may call GlobalCore.route or EngineRegistry.execute without the orchestrator. Therefore both methods must enforce schema and admission themselves.

### 3.3 Handler-only validation is insufficient

Handlers are inconsistent in strictness, field names, unknown-key behavior and output checks. They should remain defense-in-depth after the central contract is introduced.

### 3.4 Recommended layered enforcement

- **Layer A — proposal validation:** after LLM route; returns field-specific clarification.
- **Layer B — plan binding:** plan carries CCM digest, capability/schema version and normalized-payload digest.
- **Layer C — authoritative admission:** GlobalCore/EngineRegistry resolves the exact schema, revalidates payload, checks subject ownership, dependency and resource admission before handler load.
- **Layer D — output validation:** validates the result against the capability output schema before domain oracle/release policy.
- **Layer E — audit receipt:** immutable run receipt binds manifest, input schema, output schema, adapter digest, validation profile and resource profile.

The lower-level boundary must not trust a boolean such as `schema_validated=true` supplied by the caller. It should either revalidate or verify a server-signed, request-bound validation receipt whose digest matches the exact payload and manifest.

---

## 4. Pilot A — physics:linear_kinematics schema projection

The canonical field names are source-confirmed from `physics_engine.py` and the CapabilitySpec declaration.

### 4.1 Input schema proposal

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://mindloom.invalid/schemas/physics.linear_kinematics.input.v1.json",
  "title": "LinearKinematicsInputV1",
  "type": "object",
  "properties": {
    "initial_velocity_m_s": { "type": "number" },
    "acceleration_m_s2": { "type": "number" },
    "time_s": { "type": "number", "minimum": 0 }
  },
  "required": [
    "initial_velocity_m_s",
    "acceleration_m_s2",
    "time_s"
  ],
  "additionalProperties": false
}
```

This structural schema is incomplete until runtime rule IDs additionally enforce:
- bool is not accepted as a physical number;
- all values finite;
- no upper magnitude accepted until D01 and resource evidence;
- units are exactly normalized to m/s, m/s² and s;
- source sign and numeric lexeme remain bound in QuantityEvidence;
- input JSON bytes and numeric token length are bounded.

### 4.2 Output schema proposal

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://mindloom.invalid/schemas/physics.linear_kinematics.output.v1.json",
  "title": "LinearKinematicsOutputV1",
  "type": "object",
  "properties": {
    "ok": { "const": true },
    "initial_velocity_m_s": { "type": "number" },
    "acceleration_m_s2": { "type": "number" },
    "time_s": { "type": "number", "minimum": 0 },
    "final_velocity_m_s": { "type": "number" },
    "displacement_m": { "type": "number" },
    "average_velocity_m_s": { "type": ["number", "null"] },
    "equations": {
      "type": "array",
      "items": { "type": "string" },
      "maxItems": 2
    },
    "assumption": { "type": "string", "maxLength": 200 }
  },
  "required": [
    "ok",
    "initial_velocity_m_s",
    "acceleration_m_s2",
    "time_s",
    "final_velocity_m_s",
    "displacement_m",
    "average_velocity_m_s",
    "equations",
    "assumption"
  ],
  "additionalProperties": false
}
```

Cross-field rule:
- if `time_s == 0`, then `displacement_m == 0` and `average_velocity_m_s == null`;
- if `time_s > 0`, then average_velocity must be finite and consistent with displacement/time;
- all outputs must match the independent oracle and echoed inputs;
- fixed localized explanation strings should ultimately be rendered from stable formula/assumption IDs rather than treated as arbitrary output text.

This is a schema draft, not a generated or tested schema. Numeric magnitude limits remain UNKNOWN.

---

## 5. Pilot B — ict:base_conversion schema projection

Source: `ict_engine.py`.

Current handler:
- converts value/source_base/target_base to strings using `str()`;
- strips whitespace from value;
- allows bases 2, 8, 10, 16;
- uses a base-specific digit regex;
- parses into Python arbitrary-precision int;
- returns decimal as a Python int and result as canonical uppercase digit string.

### 5.1 Input schema proposal

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://mindloom.invalid/schemas/ict.base_conversion.input.v1.json",
  "title": "BaseConversionInputV1",
  "type": "object",
  "properties": {
    "value": {
      "type": "string",
      "minLength": 1,
      "maxLength": 4096
    },
    "source_base": {
      "type": "integer",
      "enum": [2, 8, 10, 16]
    },
    "target_base": {
      "type": "integer",
      "enum": [2, 8, 10, 16]
    }
  },
  "required": ["value", "source_base", "target_base"],
  "additionalProperties": false
}
```

Additional conditional digit rules:
- source_base=2 → value matches ^[01]+$;
- source_base=8 → value matches ^[0-7]+$;
- source_base=10 → value matches ^[0-9]+$;
- source_base=16 → value matches ^[0-9a-fA-F]+$.

Normalization must be explicit:
- either trim surrounding whitespace in a pre-validation normalizer and record it;
- or reject whitespace in the canonical schema;
- never let the schema and handler silently disagree.

### 5.2 Exact integer and cross-language output risk

The handler returns `decimal` as a Python integer. A 4,096-character source value can represent an integer far outside JavaScript's exact integer range. JSON's number syntax does not ensure every client runtime can preserve arbitrary-precision integer values exactly; RFC 8785/JCS explicitly bases number serialization on IEEE-754 double precision.

Therefore:
- the v1 handler's `decimal` numeric field is not a safe language-neutral exact output contract at the declared maximum input length;
- a future schema version should represent the decimal result as a canonical decimal string (e.g. `decimal_text`) or impose a proven interoperable numeric ceiling;
- any output field rename requires a versioned adapter and client compatibility plan;
- do not silently emit a huge JSON integer and assume the browser receives it exactly.

References:
- Python arbitrary-precision integer/JSON encoder behavior: https://docs.python.org/3.12/library/json.html
- RFC 8785 number serialization: https://www.rfc-editor.org/rfc/rfc8785.html

### 5.3 Output schema proposal

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://mindloom.invalid/schemas/ict.base_conversion.output.v2-proposal.json",
  "title": "BaseConversionOutputV2Proposal",
  "type": "object",
  "properties": {
    "ok": { "const": true },
    "decimal_text": {
      "type": "string",
      "pattern": "^(0|[1-9][0-9]*)$",
      "maxLength": 4096
    },
    "result": {
      "type": "string",
      "pattern": "^[0-9A-F]+$",
      "maxLength": 4096
    },
    "source_base": { "type": "integer", "enum": [2, 8, 10, 16] },
    "target_base": { "type": "integer", "enum": [2, 8, 10, 16] }
  },
  "required": [
    "ok",
    "decimal_text",
    "result",
    "source_base",
    "target_base"
  ],
  "additionalProperties": false
}
```

The v2 proposal is not backward-compatible with the current `decimal` integer field. It must not be implemented until the client/output-context consumers are inventoried and a versioned migration is approved.

---

## 6. Pilot-specific Pydantic v2 rules

Pydantic v2 should validate the Python runtime payload after JSON parsing. The model configuration should be explicit:
- strict mode;
- extra fields forbidden;
- allow_inf_nan false;
- no implicit bool-as-number;
- no arbitrary coercion of string digits to int;
- field validators for conditional base digit grammar;
- model validators for cross-field invariants;
- bounded strings/collections.

Pydantic strict mode does not replace raw-body byte limits or strict JSON decoding. The JSON decoder boundary must separately reject duplicate keys and non-standard NaN/Infinity constants.

No Pydantic model or JSON Schema was created in code; the schemas above are research artifacts.

---

## 7. CI and integration test plan

### Static contract linkage
- manifest ID ↔ subject engine declaration;
- manifest adapter ID ↔ actual loader/handler;
- schema required fields ↔ actual handler reads;
- optional/default policy ↔ actual handler defaults;
- output schema ↔ actual returned success object;
- unknown-field rejection;
- schema digest stable across builds.

### Direct-boundary tests
- direct GlobalCore.route with invalid payload must fail before handler load;
- direct EngineRegistry.execute with invalid shared-tool payload must fail before handler invocation;
- stale validation receipt/payload digest mismatch rejected;
- wrong subject/capability pair rejected;
- output schema mismatch blocked.

### Route tests
- fake router proposal with valid linear kinematics payload passes shadow validation;
- invalid bool, missing field, unknown field and non-finite values fail;
- explicit subject selection does not silently replace a valid same-subject capability after the approved route fix;
- cross-subject capability proposal is rejected;
- no handler is invoked on schema failure.

### API tests
- raw body over limit returns 413 before full JSON parsing;
- malformed JSON and duplicate keys fail closed;
- extra top-level request fields follow explicit API policy;
- end-to-end lesson endpoint reaches the planned capability and output validator;
- no new public capability-payload endpoint is introduced.

No tests were added or executed.

---

## 8. Open decisions

- CCM-D34: authoritative schema check at both GlobalCore.route and EngineRegistry.execute.
- CCM-D35: whether the two pilot schemas are generated from CCM or authored as source schemas and CCM references them.
- CCM-D36: base-conversion exact output v2 string migration vs approved safe integer limit.
- CCM-D37: whether schema failure triggers one bounded constrained router retry or immediate clarification.
- CCM-D38: whether a signed server-side validation receipt is needed or repeat validation at admission is sufficient (recommend repeat validation first; avoid complexity until measured).
- CCM-D29–CCM-D33 remain open from document 122.

---

## 9. Exit state

| Evidence | Status |
|---|---|
| Production subject execution call graph | SOURCE_CONFIRMED |
| Production shared-tool call graph | SOURCE_CONFIRMED |
| Manifest-only call sites | SOURCE_CONFIRMED |
| Test direct-call bypass inventory | FIRST PASS COMPLETE |
| Central input schema at GlobalCore boundary | MISSING |
| Central input schema at EngineRegistry boundary | MISSING |
| Output schema enforcement | MISSING / PARTIAL HANDLER CHECKS |
| Two pilot schema projections | DRAFT ONLY |
| Base-conversion arbitrary integer output interoperability | OPEN RISK |
| Full API end-to-end route tests | NOT ESTABLISHED |
| Tests run | NO |
| Production admission | NOT APPROVED |

**Final status:** IN_RESEARCH / DRAFT. The call-site map and two pilot schema projections are documented. No code, tests, dependencies, database, merge or deployment changed.

---

## References

1. MindLoom main commit `56bb17cee4f6416a10aa33e1bd8664a921ac86aa`.
2. `api/index.py`, `src/engines/global_core.py`, `src/engines/execution_orchestrator.py`, `src/engines/engine_registry.py`, `src/engines/demand_driven_subject_engine.py`, `src/engines/capability_catalog.py`, `src/engines/physics_engine.py`, `src/engines/ict_engine.py`.
3. `tests/test_subject_engine_capability_matrix.py`, `tests/test_cross_discipline_capabilities.py`, `tests/test_engine_registry.py`, `tests/test_execution_plan_binding.py`, `tests/test_output_validator.py`, `tests/test_vercel_api.py`.
4. JSON Schema 2020-12: https://json-schema.org/draft/2020-12/json-schema-core
5. Pydantic v2 strict mode: https://docs.pydantic.dev/2.9/concepts/strict_mode/
6. Python 3.12 JSON: https://docs.python.org/3.12/library/json.html
7. RFC 8785: https://www.rfc-editor.org/rfc/rfc8785.html
