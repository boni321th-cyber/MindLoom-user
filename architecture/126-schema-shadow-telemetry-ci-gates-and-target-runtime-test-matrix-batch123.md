# 126 — Shadow Schema Telemetry, CI Gates & Target-Runtime Test Matrix (Batch 123)

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 123 — Schema shadow validation and CI release evidence  
**Document ID:** MINDLOOM-SCHEMA-SHADOW-CI-126  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — workflow/test inventory and proposed CI design  
**Audited main commit:** `56bb17cee4f6416a10aa33e1bd8664a921ac86aa`  
**Parents:** 118–125  
**Scope:** inspect existing GitHub Actions/test coverage and define privacy-minimized shadow validation, deterministic tests, CI jobs, target-runtime parity and release gates for the two schema pilots.  
**Change type:** Documentation only. No workflow, code, tests, dependencies, database, merge or deployment changed. No tests were run.

---

## 0. Executive result

The current CI already has useful foundations:
- standard-library unittest discovery on Python 3.12;
- route-import smoke checks;
- a separate optional dependency audit;
- optional adapter smoke tests;
- PostgreSQL migration validation;
- browser voice and playback tests.

But it does not yet prove:
- raw request-body limit is installed and effective;
- duplicate JSON keys/non-finite constants are rejected;
- typed CCM schemas are generated and consumed by the runtime;
- schema validation is enforced at both GlobalCore and EngineRegistry boundaries;
- plan schema version and normalized payload digest are bound through execution;
- full successful `POST /api/lesson` route reaches an approved direct capability;
- schema shadow validation never executes a handler twice;
- Vercel and Render use the same locked FastAPI/Pydantic/Starlette behavior.

**The first schema CI should be deterministic, offline and provider-free.** It must not use Groq/Gemini or install every optional dependency. The two pilots should be tested through internal fake-route/orchestrator fixtures until the explicit-subject override is separately resolved.

---

## 1. Existing GitHub Actions audit

### 1.1 Core workflow

Source: `.github/workflows/mindloom-tests.yml`, main blob `3e0199e343747893346564d20b847d38127bf20b`.

Current jobs:
- `unit-tests`: Ubuntu, Python 3.12; installs requirements.txt, science-core optional group, pypdf and httpx; checks required FastAPI routes; runs `python -m unittest discover -s tests -v`.
- `migration-validation`: PostgreSQL 17 service; validates voice ownership migration on disposable schema.
- `topic-benchmark`: workflow_dispatch only; requires Groq API key and runs model-aware benchmark across 25 subjects.
- `web-build`: Node 22; voice mapping tests, Playwright Chromium E2E, Next.js build.

Good:
- normal unit suite does not require a live AI provider;
- API route registration is checked;
- DB migration is isolated;
- browser voice/board tests are separate;
- expensive live AI benchmark is manual, not part of every PR.

Missing for CCM:
- no schema generation/validation job;
- no JSON Schema draft/version conformance check;
- no strict JSON parser tests;
- no raw-body limit tests;
- no duplicate-key/non-finite numeric tests;
- no schema digest cross-language golden vectors;
- no input/output schema parity test against all registered handlers;
- no direct GlobalCore/EngineRegistry schema-boundary test;
- no end-to-end successful lesson route test with deterministic fake AI and a direct capability.

### 1.2 Engine dependency workflow

Source: `.github/workflows/engine-dependency-audit.yml`, main blob `66bc04ce510439552b019767b6e59fade8de734b`.

Current jobs:
- dependency contract audit on Python 3.13;
- optional adapter smoke matrix for science-core, chemistry and language-NLP on Python 3.13;
- pip check and import probes;
- mapped unit tests.

Parity issue:
- main core workflow uses Python 3.12;
- optional adapter workflow uses Python 3.13;
- `.python-version` and Render blueprint specify Python 3.12;
- requirements do not lock exact FastAPI/Pydantic/Starlette versions.

Python 3.13 optional smoke results do not prove the target Python 3.12 runtime is ready. The required production-parity job must run on Python 3.12 with the exact dependency lock.

### 1.3 No dependency lock

Main tree has:
- requirements.txt;
- optional requirements groups;
- .python-version = 3.12;
- no uv.lock, poetry.lock, Pipfile.lock or fully pinned requirements lock found.

Therefore the same workflow may resolve different transitive Starlette versions at different dates. A schema parser test is not reproducible until the runtime dependency set is locked.

---

## 2. Existing test coverage relevant to schema rollout

| Test file | Current value | Missing coverage |
|---|---|---|
| test_vercel_api.py | health, empty question, 6,001-character question rejection | raw bytes, duplicate keys, NaN, extra fields, successful lesson route |
| test_question_router.py | FakeAI proposal, value grounding and invalid value discard | typed field schema, nested limits, unknown key at schema layer, all 58 routes |
| test_task_planner.py | declaration membership, plan construction, manifest hash exists | schema refs, schema version mismatch, payload digest |
| test_execution_plan_binding.py | stale manifest hash and action/question binding | schema digest, payload digest, adapter digest, direct-boundary revalidation |
| test_capability_catalog.py | declaration catalogue and stable same-process hash | generated typed schema, cross-language canonical digest, schema coverage |
| test_demand_driven_subject_engine.py | lazy load, required-key presence, bad handler result | unknown keys, typed input, resource admission, schema receipt |
| test_engine_registry.py | shared registry membership and required-key presence | strict input/output schema and resource receipt |
| test_output_validator.py | selected recomputations and bounded structure | generated output schema and all 58 schema contracts |
| test_subject_engine_capability_matrix.py | direct execution of 55 capability IDs | public route reachability, schema validation, learner quality |
| test_cross_discipline_capabilities.py | shared helper execution | lesson-route reachability and typed shared schemas |

These tests are valuable but do not collectively prove the full API request path. Unit test presence is not production route coverage.

---

## 3. Shadow mode contract

### 3.1 Purpose

Shadow mode answers one question: "Would the new CCM schema accept the payload that the current system is about to execute?"

It must not:
- change route choice;
- change handler inputs;
- block/release a lesson;
- call the handler a second time;
- load optional dependencies;
- send raw learner text or values to telemetry;
- write new learner records;
- mutate current manifest state.

### 3.2 Exact execution order

1. Existing QuestionRouter returns a proposal.
2. Existing route policy is applied.
3. Shadow resolver selects CCM entry by exact namespaced capability ID.
4. It validates a copy of engine_payload.
5. It records a minimal shadow result.
6. Existing TaskPlanner/ExecutionOrchestrator proceeds unchanged.
7. Handler is invoked at most once by the existing execution path.
8. Shadow result is compared with handler's existing local validation result for analysis only.

If the capability is not currently routed (including when explicit subject selection overwrites it), no fake shadow proposal should be created. Record `not_reached_by_route`, not a schema pass.

### 3.3 Shadow result states

Use separate states:
- `pass`: CCM input schema accepted;
- `fail_missing_field`;
- `fail_unknown_field`;
- `fail_type`;
- `fail_nullability`;
- `fail_range`;
- `fail_nested_shape`;
- `fail_cross_field`;
- `fail_unit`;
- `fail_semantic_normalization`;
- `manifest_missing`;
- `schema_version_mismatch`;
- `not_reached_by_route`;
- `not_shadow_eligible`;
- `internal_validator_error`.

Do not collapse every failure into `invalid_input`; the mismatch category is needed to migrate safely.

### 3.4 Privacy-minimized telemetry

Allowed fields:
- timestamp bucket (not precise per-learner history unless needed);
- deployment/image ID;
- manifest digest prefix or full immutable digest;
- schema ID/version;
- capability ID;
- route class;
- shadow state/error code;
- field path (schema field names only);
- body-size bucket;
- validation latency bucket;
- correlation ID with short retention.

Do not record:
- raw learner question;
- raw numeric values;
- submitted source text;
- full engine payload;
- access token/JWT;
- audio/document content;
- provider response or prompt.

Field path values must be bounded and must not include arbitrary user-controlled map keys. Use a whitelist or schema pointer.

### 3.5 Retention and cardinality

- keep telemetry only long enough to compare shadow failures and resolve migration issues;
- aggregate by capability/schema/error class;
- avoid per-question high-cardinality labels;
- do not store telemetry in the learner progress tables;
- use a bounded log sampling policy;
- document retention and access permissions before production shadow mode.

Exact retention duration remains an owner/privacy decision.

---

## 4. Two-pilot schema test harness

The pilot pair remains:
- `physics:linear_kinematics`;
- `ict:base_conversion`.

Both have current route contracts and validator recomputation branches, but explicit subject selection currently replaces direct capability routing with domain_query. Until that route issue is corrected and approved, pilot tests should use a synthetic internal route fixture, not claim normal UI reachability.

### 4.1 Test harness layers

**Layer A — CCM unit**
- load exact manifest fixture;
- resolve capability/schema;
- validate JSON-like payload;
- assert stable error code/field path;
- assert no dependency import or handler load.

**Layer B — route proposal shadow**
- FakeAI returns a deterministic route proposal;
- QuestionRouter validates its existing grounding behavior;
- shadow validator checks schema;
- assert original route/payload unchanged.

**Layer C — authoritative boundary**
- direct GlobalCore.route or EngineRegistry.execute receives a deliberately invalid payload;
- schema admission rejects before handler load/call;
- valid payload is admitted and invoked once;
- test a forged `schema_validated=true` flag has no effect.

**Layer D — output contract**
- valid output passes output schema;
- missing/extra/wrong-type/non-finite output fails;
- kinematics t=0 permits null average velocity only;
- base conversion exact decimal result remains string in the proposed v2 adapter schema (current v1 compatibility must be separately tested).

**Layer E — plan and digest**
- plan includes exact CCM digest/schema refs;
- stale digest fails before execution;
- changed payload digest fails;
- same request/manifest is deterministic.

### 4.2 No live provider

Use FakeAI fixtures for routing. Schema tests must not require:
- GROQ_API_KEY;
- Gemini API key;
- network access;
- external scientific packages;
- Render or Vercel credentials.

This keeps the contract CI deterministic, cheap and suitable for every pull request.

---

## 5. Proposed CI jobs

### Job 1 — schema static validation (required PR check)

- Python 3.12;
- install locked runtime + schema validation dependency;
- validate every CCM entry;
- verify all referenced input/output schemas exist;
- verify all schema IDs are unique and versioned;
- ensure unknown fields are closed;
- validate example fixtures;
- fail if a registered callable lacks exactly one CCM entry;
- fail if manifest refers to missing handler/adapter.

### Job 2 — route/schema parity (required PR check)

- compare QuestionRouter's legacy contract mapping with CCM during migration;
- compare CapabilitySpec required fields with CCM required fields;
- compare EngineRegistry input_fields/output_fields with CCM;
- compare handler source reads/defaults with explicit adapter mapping;
- produce a machine-readable mismatch report;
- initially allow known mismatches only via an explicit baseline file with owner-approved expiry;
- after migration, remove the duplicate router/registry lists and fail on any second source of truth.

### Job 3 — strict transport/parser tests (required PR check)

- ASGI body limit at boundary;
- actual byte count without Content-Length;
- duplicate key root/nested;
- NaN/Infinity;
- UTF-8 malformed bytes;
- numeric token budget;
- nesting/node cap;
- unknown API fields policy;
- verify parser rejects before endpoint invocation.

### Job 4 — authoritative execution boundary tests (required PR check)

- GlobalCore schema revalidation;
- EngineRegistry schema revalidation;
- invalid payload never loads handler;
- valid payload executes once;
- output schema runs before release;
- stale manifest/schema/payload digest rejected.

### Job 5 — Python 3.12 target parity (required PR check)

- exact locked FastAPI/Pydantic/Starlette;
- same Python 3.12 as `.python-version` and Render;
- import API app;
- assert body-limit middleware is actually in stack;
- run API parser tests;
- run both pilot contract suites.

### Job 6 — Python 3.13 compatibility (optional non-blocking initially)

Keep the existing dependency audit matrix if 3.13 compatibility is a goal, but do not use it as the production-readiness signal for the Python 3.12 deployment.

### Job 7 — shadow artifact (PR artifact, no enforcement)

Produce:
- CCM JSON manifest;
- generated input/output JSON Schemas;
- route/schema parity matrix;
- stable digest golden vector report;
- schema coverage summary;
- no raw user payload.

### Job 8 — release/canary gate (manual approval)

Only after PR gates pass:
- deploy to staging/preview;
- enable shadow mode for the two pilots;
- compare failure categories;
- inspect false rejects and schema drift;
- preserve rollback switch;
- require explicit owner approval before enforcement.

---

## 6. CI acceptance rules

A green pipeline means:
- schema files parse;
- every declared callable has a schema reference;
- known field mappings match;
- transport parser rejects malformed/oversized requests;
- lower execution boundaries revalidate;
- output schema checks execute;
- digest binding is deterministic;
- all tests pass on the target Python 3.12 dependency lock.

A green pipeline does **not** mean:
- independent domain correctness is proven;
- scientific oracles are complete;
- CPU/RSS budgets are measured;
- optional native dependencies are ready on Render;
- voice/teaching quality is evaluated;
- 25 subject engines are production-ready;
- capacity for 10,000 concurrent learners is established.

Keep those as separate release gates.

---

## 7. Current CI gaps ranked

| Priority | Gap | Why it matters | Required evidence |
|---|---|---|---|
| P0 | no raw-body/parser regression tests | parse-time memory and ambiguous JSON | ASGI tests before FastAPI validation |
| P0 | no CCM schemas/generated validators | no typed contract | all 58 schema references |
| P0 | no lower-boundary schema enforcement | internal bypass | GlobalCore + EngineRegistry direct-call tests |
| P0 | no schema/payload digest propagation | plan can be stale or payload changed | receipt binding tests |
| P1 | no successful /api/lesson end-to-end test | seam tests don't prove learner route | deterministic TestClient route test |
| P1 | Python 3.13 dependency smoke vs 3.12 target | environment parity gap | Python 3.12 adapter readiness |
| P1 | no exact dependency lock | non-reproducible parser stack | lock and hash validation |
| P1 | no route/schema parity CI | duplicate metadata drift | generated parity artifact |
| P2 | no shadow telemetry report | migration failures hard to quantify | privacy-safe aggregated artifact |
| P2 | no cross-language JCS golden tests | Python/JS digest mismatch | Python+TypeScript vectors |

---

## 8. Explicit subject-selection issue remains separate

The current API replaces direct engine capability with `domain_query` when the learner explicitly selects a non-general subject.

Do not "fix" this implicitly as part of schema middleware. It requires a separately reviewed behavior change:
- selected subject must match the direct capability's subject;
- direct capability must pass CCM schema;
- route must preserve the explicit subject;
- if capability is absent/invalid, ask clarification or use a conceptual route;
- never execute a different subject's capability;
- tests must verify the UI payload and API result.

The shadow harness must label these cases `not_reached_by_route` until that fix is implemented.

---

## 9. Next research sequence

1. Specify deterministic end-to-end API route tests using FakeAI without network/provider credentials.
2. Design the explicit-subject override correction and backwards-compatibility test matrix (documentation only).
3. Complete the CCM schema parity baseline for 27 direct + 31 shared IDs.
4. Define lock-file strategy for Python 3.12 target and optional dependency groups.
5. Define generated schema artifact format and digest golden vectors.
6. Only after owner approval, implement report-only CCM generation and shadow mode.

---

## 10. Exit state

| Evidence | Status |
|---|---|
| Existing core CI workflow | SOURCE_CONFIRMED |
| Existing dependency workflow | SOURCE_CONFIRMED |
| Existing API smoke tests | SOURCE_CONFIRMED |
| Schema generation CI | ABSENT |
| Raw body/strict JSON CI | ABSENT |
| Lower-boundary schema CI | ABSENT |
| CCM digest/payload binding CI | ABSENT |
| Successful lesson route E2E | NOT ESTABLISHED |
| Python 3.12 target parity for optional adapters | NOT ESTABLISHED |
| Exact dependency lock | ABSENT |
| Shadow telemetry | NOT IMPLEMENTED |
| Tests run in this batch | NO |
| Production enforcement | NOT APPROVED |

**Final status:** IN_RESEARCH / DRAFT. The CI baseline and shadow-mode gates are documented; no workflow or test was changed.

---

## References

1. MindLoom main workflow: `.github/workflows/mindloom-tests.yml`.
2. MindLoom dependency workflow: `.github/workflows/engine-dependency-audit.yml`.
3. GitHub Actions unittest and artifact steps as currently declared.
4. FastAPI request body limits: https://fastapi.tiangolo.com/advanced/request-body-limits/
5. Starlette RequestBodyLimitMiddleware: https://www.starlette.io/middleware/#requestbodylimitmiddleware
6. Python JSON decoder: https://docs.python.org/3.12/library/json.html
7. Pydantic extra data: https://docs.pydantic.dev/latest/concepts/models/#extra-data
8. RFC 8785: https://www.rfc-editor.org/rfc/rfc8785.html
