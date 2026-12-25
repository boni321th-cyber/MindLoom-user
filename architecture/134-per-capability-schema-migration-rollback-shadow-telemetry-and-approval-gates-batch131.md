# 134 — Per-Capability Schema Migration, Rollback, Shadow Telemetry & Approval Gates (Batch 131)

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 131 — Safe schema rollout and owner approval contract  
**Document ID:** MINDLOOM-SCHEMA-MIGRATION-ROLLBACK-134  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — rollout/governance design only  
**Parents:** 118–133  
**Scope:** define per-capability schema rollout states, shadow telemetry without learner-content collection, enforcement/kill-switch behavior, compatibility and rollback rules, and a complete pre-implementation/production approval checklist for the two pilot capabilities.  
**Change type:** Documentation only. No feature flags, telemetry tables, logs, code, tests, dependencies, database, merge or deployment changed.

---

## 0. Executive decision

Schema migration must be **capability-by-capability**, never a global switch across 58 handlers.

The safe progression is:
1. source reconciliation;
2. report-only CCM projection;
3. shadow validation (no behavior change);
4. explicit approval for one capability;
5. authoritative schema enforcement at GlobalCore/EngineRegistry;
6. independent oracle and target-resource gates;
7. canary;
8. production admission.

Three statuses must remain independent:
- **schema mode:** legacy / shadow / enforce / disabled;
- **route state:** not reachable / routeable / shadowed / reachable;
- **production admission:** not admitted / candidate / admitted / kill-switched.

A schema failure must never trigger a fail-open bypass to the old handler. If a capability is disabled or fails schema enforcement, the learner receives clarification or a conceptual explanation that does not claim an unverified calculation.

---

## 1. Capability lifecycle state model

### 1.1 Schema mode

| Mode | Behavior | Handler may execute? |
|---|---|---:|
| LEGACY_TRANSITION | Existing behavior retained only during migration; explicitly marked untyped/unverified | Only under existing legacy route policy; never call it schema-admitted |
| REPORT_ONLY | Generate CCM/schema artifacts and compare declarations; no runtime payload validation | Existing route unchanged |
| SHADOW | Validate a copy of proposed payload and emit privacy-minimized telemetry; existing execution unchanged | Existing route unchanged; shadow never invokes handler |
| ENFORCE | Validate before handler; reject invalid payload; validate output before release | Yes, only after all required pre-execution checks pass |
| DISABLED | Capability is not executable; no legacy fallback | No |

### 1.2 Route state

- NOT_ROUTEABLE: not exposed by QuestionRouter/TaskPlanner.
- PROPOSAL_ONLY: model can propose, but capability cannot execute.
- SHADOW_REACHABLE: route reaches shadow validator but not a changed execution path.
- ROUTEABLE: route resolver can select capability under subject/intent policy.
- BLOCKED: route disabled or policy rejected.

### 1.3 Production admission state

- NOT_ADMITTED;
- SCHEMA_TESTED;
- ORACLE_PENDING;
- RESOURCE_PENDING;
- TARGET_READY;
- CANARY;
- PRODUCTION_ADMITTED;
- KILL_SWITCHED.

A capability can be ENFORCE in staging and still NOT_ADMITTED for production. Do not infer one dimension from another.

---

## 2. Per-capability feature flag design

Flags are server-owned configuration. The learner, LLM and frontend cannot set them.

Proposed per-capability configuration:
- `schema_mode`: LEGACY_TRANSITION / REPORT_ONLY / SHADOW / ENFORCE / DISABLED;
- `route_enabled`: boolean;
- `production_admission`: explicit state;
- `kill_switch`: boolean;
- `manifest_digest`: exact immutable manifest;
- `input_schema_version`;
- `output_schema_version`;
- `rollout_cohort`: staging / internal / canary / general.

Example logical keys:
- `capability.physics.linear_kinematics.schema_mode`;
- `capability.physics.linear_kinematics.kill_switch`;
- `capability.ict.base_conversion.schema_mode`;
- `capability.ict.base_conversion.kill_switch`.

Do not use one `ENABLE_CCM=true` flag to change all 58 capabilities at once.

### 2.1 Default policy

- New capability/schema version defaults to DISABLED or SHADOW until explicitly enabled.
- Existing 58 production routes remain in LEGACY_TRANSITION only during an approved migration window; they must not be reported as schema-admitted or production-certified.
- No new route or handler may be added without a typed contract.
- Once a capability enters ENFORCE, no fallback path may bypass its schema check.

---

## 3. Shadow telemetry — privacy-minimized contract

### 3.1 Purpose

Shadow telemetry measures:
- how often existing route payloads match the new schema;
- which fields fail;
- whether the schema is too strict or too permissive;
- whether the schema/handler contract has drifted;
- the CPU/latency overhead of validation.

It is not a learner analytics system and must not capture full question/payload content.

### 3.2 Event schema

Proposed event:

```json
{
  "event_version": "schema_shadow.v1",
  "event_id": "server-generated-id",
  "occurred_at_bucket": "coarse-time-bucket",
  "environment_id": "deployment-id",
  "source_commit": "git-sha",
  "manifest_digest_prefix": "digest-prefix",
  "capability_id": "physics:linear_kinematics",
  "schema_id": "mindloom.physics.linear_kinematics.input.v1",
  "schema_version": "1.0.0",
  "schema_mode": "shadow",
  "route_state": "shadow_reachable",
  "result": "fail_type",
  "error_code": "INPUT_TYPE_MISMATCH",
  "field_path": "/time_s",
  "input_size_bucket": "1k-4k",
  "validation_latency_bucket": "0-1ms",
  "correlation_id": "short-lived-random-id"
}
```

This is an event-shape example, not actual telemetry. Do not include raw question or payload.

### 3.3 Allowed telemetry fields

- schema/manifest versions and digest prefix;
- capability ID;
- route/subject policy state;
- schema pass/fail code;
- schema-owned field path;
- input/output size bucket;
- validation latency bucket;
- deployment/source image ID;
- random short-lived correlation ID.

### 3.4 Forbidden telemetry fields

Never include:
- raw learner question;
- raw capability input payload;
- numeric values or exact unit text from the learner;
- full text, code, document, audio or image;
- access token/JWT;
- provider prompt/response;
- user email/name/student ID;
- arbitrary exception text/stack trace;
- user-controlled object keys in field_path.

If troubleshooting needs a concrete value, use a synthetic fixture that reproduces the issue. Do not copy learner data into logs.

### 3.5 Storage choice

**First version recommendation: structured application logs + bounded aggregate metrics, not a new database table.**

Reasons:
- shadow validation is transient engineering telemetry, not learner progress;
- no new RLS/persistence schema is required;
- raw learner content is excluded;
- capability/error labels have bounded cardinality;
- metrics can show pass/fail distributions without retaining per-request history.

If a persistent event table becomes necessary later:
- create a separate security-reviewed telemetry schema;
- no foreign key to learner profile by default;
- no raw question/payload columns;
- strict RLS and service-only insert/read;
- retention/expiry policy and deletion mechanism;
- access audit;
- aggregation and export limits.

Do not add shadow events to learning_sessions or learner mastery tables.

### 3.6 Retention and access

Exact retention duration is a privacy/operations decision and remains OPEN. Before production shadow:
- define retention period;
- define which operators can read events;
- define aggregate export policy;
- ensure event logs do not contain secrets;
- verify provider/platform log retention settings;
- test redaction.

---

## 4. Rollout stages for the two pilots

### Stage 0 — source and compatibility freeze

Requirements:
- current main source commit identified;
- CapabilitySpec constructors and consumers reconciled;
- Pydantic model source aligned with documents 26/40;
- route/client field names and defaults reviewed;
- output consumers inventoried;
- exact base_conversion v1→v2 compatibility strategy approved;
- D01 physical magnitude bounds and QuantityEvidence semantics reviewed for kinematics.

No runtime changes.

### Stage 1 — report-only CCM

- CapabilityCatalog emits manifest with schema references from Pydantic model classes.
- Generated schema files are compared with expected fixtures.
- No route behavior changes.
- No handler input/output changes.
- CI produces parity report.
- Missing schemas remain NOT_ADMITTED_FOR_NEW_PATH.

### Stage 2 — shadow validation

- FakeAI tests first;
- then controlled staging requests;
- schema validates a copy of engine_payload;
- existing handler executes at most once;
- telemetry contains only bounded codes/metadata;
- no learner-visible result changes;
- route-overridden requests are labelled NOT_REACHED_BY_ROUTE, not pass.

### Stage 3 — explicit subject route correction

- preserve a direct capability only when CCM ownership matches the selected subject;
- reject cross-subject capability proposals;
- incomplete numeric input asks for clarification;
- global shared tools use their own contract;
- add full API end-to-end tests;
- owner approval required before behavior change.

### Stage 4 — enforcement in staging

- schema_mode=ENFORCE for one pilot only;
- invalid payload blocked before handler load;
- direct GlobalCore/EngineRegistry calls revalidate;
- output schema runs before release;
- stale manifest/payload digest rejected;
- test kill switch and rollback.

### Stage 5 — limited canary

- one capability at a time;
- small internal cohort first;
- no new claims of independent verification until oracle passes;
- monitor false rejects, schema errors, handler failures, latency and response size;
- stop on unexpected route or validation mismatch.

### Stage 6 — production admission

Requires all checklist gates in §8. Enabling one pilot does not approve the other pilot or any of the remaining 56 capabilities.

---

## 5. Rollback and kill-switch semantics

### 5.1 Kill switch

The kill switch is per capability and server-owned.

When activated:
- reject new admissions for that capability;
- cancel queued but not started jobs where safe;
- allow already running bounded jobs to complete or terminate according to cancellation policy;
- record reason and policy version;
- preserve existing evidence/receipts;
- route learner to clarification or conceptual explanation;
- never fall back to untyped legacy handler.

### 5.2 Rollback triggers

Trigger rollback/kill switch if:
- schema rejects valid payloads above approved false-reject threshold;
- invalid payload reaches handler;
- handler executes more than once;
- output schema accepts malformed/non-finite result;
- output adapter loses precision;
- cross-subject capability executes;
- manifest/payload digest mismatch is ignored;
- resource budget or cancellation guarantee fails;
- target dependency/version differs from tested lock;
- telemetry captures prohibited learner data;
- lesson claims verified without oracle evidence.

### 5.3 Rollback target

Rollback must restore a known immutable version:
- previous CapabilitySpec/model version;
- previous manifest digest;
- previous input/output schema versions;
- previous adapter digest;
- previous route policy;
- previous release policy.

Do not restore only the Python handler while keeping a mismatched schema/adapter. The entire contract bundle is versioned.

### 5.4 Base conversion v2 rollback

The v2 `decimal_text` output is a breaking schema change from v1 `decimal` integer.

Safe migration:
1. v1 handler output remains internal legacy shape;
2. v2 adapter converts exact integer to decimal_text;
3. shadow compare v1 integer vs v2 decimal_text using exact string conversion;
4. consumers are migrated to v2 schema;
5. only then switch contract version;
6. rollback requires a compatible adapter for old consumers.

Do not expose v1 and v2 outputs simultaneously without a clear versioned discriminator.

### 5.5 Kinematics rollback

The output field `average_velocity_m_s` must preserve nullable t=0 semantics. If a schema rollout breaks consumers:
- restore the prior schema/adapter bundle only if it preserves correct null behavior;
- otherwise block the calculation and return a clarification/no-result state;
- do not replace null with zero or omit the field silently.

---

## 6. Observability and rollout dashboard

Per capability, aggregate:
- total route proposals;
- route reached/not reached;
- schema pass/fail;
- failure codes by field path;
- handler invocation count;
- output schema pass/fail;
- output byte bucket;
- validation latency bucket;
- execution latency/resource metrics when available;
- oracle state;
- release state;
- kill-switch activations;
- rollback events.

No single green status is allowed. Dashboard must show schema, route, dependency, oracle, resource and production admission as separate dimensions.

---

## 7. Migration state table for the two pilots

| Gate | linear_kinematics | base_conversion |
|---|---|---|
| Source mapping | reviewed first pass | reviewed first pass |
| Pydantic input/output models | NOT IMPLEMENTED | NOT IMPLEMENTED |
| CapabilitySpec model refs | NOT IMPLEMENTED | NOT IMPLEMENTED |
| JSON Schema projection | DRAFT | DRAFT |
| Handler adapter mapping | direct handler | output v2 adapter required |
| Route contract | present; explicit subject override blocks UI | present; explicit subject override blocks UI |
| Subject-selection correction | NOT IMPLEMENTED | NOT IMPLEMENTED |
| Strict JSON/body parser | NOT IMPLEMENTED | NOT IMPLEMENTED |
| Input/output fixtures | specified, not run | specified, not run |
| JCS golden vectors | specified, not run | specified, not run |
| Independent oracle | NOT BUILT | NOT BUILT |
| Target Python 3.12 lock | ABSENT | ABSENT |
| Resource profile | UNMEASURED | UNMEASURED |
| Shadow telemetry | NOT IMPLEMENTED | NOT IMPLEMENTED |
| Kill switch | NOT IMPLEMENTED | NOT IMPLEMENTED |
| Production admission | NOT APPROVED | NOT APPROVED |

---

## 8. Implementation approval checklist

No implementation should begin until the owner explicitly approves the relevant scope.

### 8.1 Architecture/source approval

- [ ] CapabilitySpec remains the canonical capability declaration.
- [ ] Pydantic v2 model classes are the canonical typed input/output source.
- [ ] CapabilityCatalog generates the serialized CCM/JSON Schema.
- [ ] No second handwritten FieldContract/JSON schema source is introduced.
- [ ] Adapter resolution uses a code-owned static registry.
- [ ] All source mismatches are reconciled against current main and clients.
- [ ] No topic-specific engines or duplicate helper algorithms are added.

### 8.2 Pilot schema approval

- [ ] Kinematics field names/default/nullability confirmed.
- [ ] Kinematics output t=0 null semantics approved.
- [ ] D01 physical magnitude envelope approved or capability remains not production-admitted.
- [ ] QuantityEvidence doc 40 field names and rule IDs reused.
- [ ] Base conversion strict radix integer contract approved.
- [ ] Base whitespace/sign behavior approved.
- [ ] Base output v2 decimal_text migration approved.
- [ ] Output length ceilings (4,933 decimal / 16,384 binary) verified by exact test.

### 8.3 Transport/runtime approval

- [ ] Exact FastAPI/Pydantic/Starlette lock chosen.
- [ ] Raw body byte limiter installed and regression-tested.
- [ ] Strict JSON parser rejects duplicate keys and NaN/Infinity.
- [ ] GlobalCore and EngineRegistry authoritative schema checks exist.
- [ ] Manifest/schema/payload digest bound through execution.
- [ ] Output schema validates before release.
- [ ] Cancellation and kill-switch behavior tested.
- [ ] No legacy bypass after ENFORCE.

### 8.4 Correctness/operations approval

- [ ] Independent oracle implementation and fixture corpus pass.
- [ ] Target Python 3.12 dependency readiness verified.
- [ ] CPU/RSS/latency/output/cancellation profile measured.
- [ ] Route E2E tests pass with FakeAI.
- [ ] Explicit subject selection policy passes cross-subject tests.
- [ ] Shadow telemetry privacy review passes.
- [ ] Rollback tested.
- [ ] Production owner approval recorded.

### 8.5 Scope control

- [ ] No unrelated 25-engine refactor included.
- [ ] No new optional dependency unless a real capability handler uses it.
- [ ] No global enablement for all 58 capabilities.
- [ ] No merge/deploy without separate explicit approval.

---

## 9. Open decisions

- CCM-D82: shadow telemetry retention duration and operator access.
- CCM-D83: exact false-reject threshold and minimum shadow sample before enforcement.
- CCM-D84: canary cohort definition and rollout duration.
- CCM-D85: whether report-only CCM artifacts are committed or generated as CI artifacts.
- CCM-D86: whether the existing legacy transition window has an expiry date.
- CCM-D87: exact kill-switch behavior for already running in-process calculations.
- CCM-D88: base conversion v2 consumer migration and compatibility window.
- CCM-D89: final owner approval record format.

---

## 10. Exit state

| Area | Status |
|---|---|
| Per-capability lifecycle | SPECIFIED |
| Shadow mode | SPECIFIED |
| Telemetry schema | PROPOSED |
| Raw learner data in telemetry | PROHIBITED |
| Storage recommendation | Structured logs/aggregate metrics first |
| Per-capability kill switch | SPECIFIED |
| Rollback bundle | SPECIFIED |
| Pilot migration gates | SPECIFIED |
| Owner approval checklist | SPECIFIED |
| Implementation authorized | NO |
| Tests run | NO |
| Production admission | NOT APPROVED |

**Final status:** IN_RESEARCH / DRAFT. Per-capability migration, privacy-minimized telemetry, rollback and approval gates are documented. No implementation or production behavior changed.
