# 124 — Raw HTTP/JSON Parser Boundary & Manifest Digest Propagation Audit (Batch 121)

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 121 — Transport parsing and immutable contract identity  
**Document ID:** MINDLOOM-RAW-JSON-MANIFEST-PROPAGATION-124  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — read-only source and official-runtime-documentation audit  
**Audited main commit:** `56bb17cee4f6416a10aa33e1bd8664a921ac86aa`  
**Parents:** 118–123  
**Scope:** raw request-body limits, FastAPI/Starlette JSON decoding behavior, duplicate-key/non-finite-number policy, Vercel and Render ingress constraints, and the full lifecycle of the capability manifest digest.  
**Change type:** Documentation only. No code, tests, dependencies, database, merge or deployment changed. No tests were run.

---

## 0. Executive result

Two critical boundary issues are now source-confirmed.

### Transport / JSON

- `api/index.py` constructs `FastAPI(title=..., version=...)` without a body-size limit or strict JSON request parser.
- The public LessonRequest limits `question` to 6,000 characters, but that validation happens after the request body is read and JSON-decoded.
- The current Starlette Request.json implementation calls Python's default `json.loads(body)`.
- Python's default JSON decoder accepts NaN, Infinity and -Infinity (non-standard JSON numbers); duplicate object keys are not rejected by default.
- No custom `parse_constant`, `object_pairs_hook`, duplicate-key rejection or raw body byte counter is configured in the MindLoom API source.
- Vercel Functions have a platform default 4.5 MB request-body limit and 4.5 MB non-streamed response limit. This is a platform ceiling, not an application-level resource policy.
- Render's `render.yaml` has no application/proxy body cap configured. Exact live Render ingress limits were not inspected.

### Manifest identity

- TaskPlanner includes `manifest_hash` and `manifest_schema_version` in the plan.
- ExecutionOrchestrator recomputes the catalogue and checks `manifest_hash`.
- It does not explicitly compare `manifest_schema_version`.
- Neither `manifest_hash`, schema IDs/versions nor a normalized-payload digest is passed to `GlobalCore.route` or `EngineRegistry.execute`.
- Execution results and EngineOutputValidator do not receive the manifest/schema identity.
- Current manifest hash only covers declarations whose field types and output schemas are explicitly marked not declared. It is therefore not yet a complete typed-contract digest.

The next implementation should not begin until the exact request parser/middleware behavior is regression-tested and a single immutable CCM digest is carried through planning, admission, execution and release.

---

## 1. Source evidence: FastAPI and request model

### 1.1 App construction

Source: `api/index.py`, main blob `c288ab37654eb93cd88c575644b135dcce62fdee`.

The app is created as:
- `FastAPI(title="MindLoom API", version="1.2.0")`;
- CORS middleware is registered;
- no `max_body_size`, `RequestBodyLimitMiddleware`, strict JSON decoder or custom request class is configured in the inspected file.

The `LessonRequest` fields are:
- question: string, min 1, max 6,000 characters;
- subject: allowlisted string;
- level: optional allowlisted string.

No explicit `model_config = ConfigDict(strict=True, extra="forbid")` exists on LessonRequest. Pydantic's default extra policy is ignore, so unknown top-level keys are not explicitly rejected by this model.

The frontend currently sends only question and subject. This reduces the normal client payload, but it does not replace a server-side byte cap or schema.

### 1.2 Pydantic field length is not raw-body size

The question's `max_length=6000` applies after JSON has been decoded into a Python object. It does not prevent:
- a very large JSON object with extra keys;
- huge whitespace/escape overhead;
- a large body with an otherwise short question;
- excessive nested JSON before model validation;
- duplicate JSON keys;
- non-standard JSON numeric constants in other JSON fields/routes.

The raw transport boundary must reject oversized bytes before full JSON materialization. Model validation then applies field-level constraints.

### 1.3 All API JSON endpoints

The same app contains request models/routes for:
- lesson generation;
- voice generation;
- voice job creation;
- assessment generation;
- assessment submission.

Their per-field character/item constraints are not a replacement for a global small-JSON body cap. If future document uploads are added, they must use a separate endpoint with its own body/streaming/storage policy rather than increasing the lesson JSON cap.

---

## 2. Starlette JSON parser behavior

### 2.1 Default parser path

Starlette's current `Request.json()` implementation:
1. calls `await self.body()`;
2. stores the complete body in memory;
3. calls `json.loads(body)`;
4. caches the parsed object.

Source implementation:
https://github.com/Kludex/starlette/blob/main/starlette/requests.py

This means FastAPI's ordinary Pydantic request-body route does not automatically use a custom decoder with duplicate-key or non-finite-number rejection. FastAPI/Starlette behavior is version-dependent; the deployed versions must be pinned and tested.

### 2.2 Python default JSON behavior

Python 3.12's standard decoder explicitly accepts:
- `NaN`;
- `Infinity`;
- `-Infinity`.

These are outside the JSON specification. The decoder offers:
- `parse_constant` to reject those tokens;
- `object_pairs_hook` to inspect key/value pairs and reject duplicate keys;
- `parse_int` and `parse_float` to enforce numeric-token length/exponent policy or use Decimal.

Reference:
https://docs.python.org/3.12/library/json.html

### 2.3 Required parser policy

The canonical MindLoom JSON parser must:
- reject duplicate keys at every object depth;
- reject NaN/Infinity/-Infinity;
- reject invalid UTF-8;
- bound raw body bytes before JSON parse;
- bound numeric token digit count and exponent before arbitrary precision construction;
- bound total JSON nodes and nesting depth;
- reject top-level values other than the expected object;
- never silently accept a malformed/ambiguous payload by coercing it.

Error categories:
- INVALID_UTF8;
- INVALID_JSON;
- DUPLICATE_JSON_KEY;
- NONSTANDARD_JSON_NUMBER;
- JSON_NUMERIC_TOKEN_TOO_LONG;
- JSON_EXPONENT_OUT_OF_RANGE;
- JSON_NESTING_LIMIT;
- JSON_NODE_LIMIT;
- TRANSPORT_BODY_TOO_LARGE.

### 2.4 Parser implementation options

**Option A — FastAPI-supported request-size configuration**
- FastAPI release notes record configurable request-body size limits beginning in 0.164.0.
- The repository only declares `fastapi>=0.115.0`, so the minimum supported dependency version does not guarantee this API.
- Starlette 1.6.0 added its native body-size option/middleware.
- A 2026 FastAPI issue documented a version where `FastAPI(max_body_size=...)` could be accepted as an extra but not actually install the middleware. Therefore a constructor argument alone is not proof of enforcement.
- Use this path only after exact FastAPI/Starlette versions are pinned and a TestClient/ASGI test confirms oversized bodies are rejected before route parsing.

References:
- FastAPI release notes: https://fastapi.tiangolo.com/release-notes/
- Starlette release notes: https://www.starlette.io/release-notes/
- Starlette RequestBodyLimitMiddleware: https://www.starlette.io/middleware/#requestbodylimitmiddleware
- FastAPI issue/discussion: https://github.com/fastapi/fastapi/discussions/16339

**Option B — Explicit pure-ASGI byte-counting middleware**
- Wrap the application at the ASGI boundary.
- Count actual `http.request` body chunks; do not trust Content-Length alone.
- Stop forwarding once the configured cap is exceeded and return 413.
- Avoid concatenating the entire body in the middleware.
- Add route policy for small JSON endpoints vs any future upload routes.
- This is independent of Pydantic and does not require FastAPI to expose a constructor argument.
- Still requires a strict JSON decoder integration to reject duplicate keys and non-finite numbers.

**Option C — strict request/route parser**
- Implement one version-pinned request parsing integration that uses a single strict decoder.
- Avoid parsing the same body twice (middleware strict pre-parse + FastAPI default parse), because double parsing adds CPU and peak memory.
- A custom APIRoute/request parser can validate and hand the parsed object to Pydantic, but must be tested against the exact FastAPI version and dependency injection/body parsing lifecycle.
- Do not patch Starlette internals at runtime.

**Recommendation:** separate concerns:
1. pure-ASGI raw-byte limiter before request parsing;
2. one strict JSON decoding layer;
3. Pydantic typed request validation;
4. capability schema validation later in the route pipeline.

Do not assume one FastAPI setting solves all four.

---

## 3. Dependency reproducibility and version gate

Current root dependencies:
- `fastapi>=0.115.0`;
- `pydantic>=2.9.0`.

No `uv.lock`, `poetry.lock`, `Pipfile.lock` or requirements lock file was found in the main tree scan. `.python-version` is `3.12`.

Implications:
- the FastAPI/Starlette runtime pair can drift between deployments;
- Starlette is transitive and not pinned directly;
- parser/middleware behavior may change without application source changes;
- schema generation and strict-validation behavior can drift with Pydantic minor/major updates.

Required:
- select a tested FastAPI/Pydantic/Starlette compatibility set;
- lock exact versions and hashes in the chosen dependency lock mechanism;
- record versions in deployment diagnostics;
- run request parser regression tests against the same lock used in Vercel and Render;
- update lock only with a reviewed compatibility test.

Do not pin Starlette independently without checking FastAPI's supported version range.

---

## 4. Platform ingress/egress boundaries

### 4.1 Vercel

Repository `vercel.json`:
- Python function `api/index.py`;
- `maxDuration: 30`;
- no app-level request body size policy in this config.

Current Vercel documentation:
- default Function request body limit: 4.5 MB;
- non-streamed Function response body limit: 4.5 MB;
- 20 MiB request-body beta requires eligible Pro/Enterprise setup, Fluid compute, Performance (4 GB) memory and `VERCEL_SUPPORT_LARGE_REQUEST_BODY=1`;
- this opt-in is project/environment scoped;
- large uploads should generally use direct browser-to-object-storage upload rather than proxying through the function.

References:
- https://vercel.com/docs/functions/limitations
- https://vercel.com/docs/errors/function_payload_too_large
- https://vercel.com/docs/errors/function_response_payload_too_large

These are platform ceilings. MindLoom should set a much smaller application policy for normal lesson JSON based on its actual maximum request contract, not simply accept the platform maximum.

### 4.2 Render

Repository `render.yaml`:
- free web service;
- `pip install -r requirements.txt`;
- `uvicorn api.index:app`;
- no body-size middleware/config or reverse-proxy limit declared in the repository.

The exact live Render service configuration and edge/proxy request-body behavior were not inspected. Do not claim a specific Render limit. The app must enforce its own byte cap regardless of external proxy limits.

### 4.3 Separate request and response budgets

Request and response limits are independent:
- inbound body bytes;
- parsed Python object size;
- capability input bytes/items;
- handler output bytes;
- lesson context bytes;
- final HTTP response bytes.

Vercel's 4.5 MB response ceiling does not become safe merely because the input is small. A small request may produce a large lesson, graph, DNA sequence or audio payload.

---

## 5. Manifest digest lifecycle: current behavior

### 5.1 Current digest construction

Source: `src/engines/capability_catalog.py`.

Catalogue digest payload currently contains:
- catalog schema version;
- canonical subject;
- engine version;
- capability declaration rows.

Subject capability rows include:
- namespaced ID;
- capability name/scope/subject;
- version and description;
- state;
- input required key names;
- `field_types: "not_declared"`;
- output `type: "not_declared"`;
- execution labels;
- verification status.

Shared capability rows include:
- input_fields/output_fields names;
- `field_types: "not_declared"`;
- executable flag and descriptive metadata.

It then uses:
`json.dumps(payload, sort_keys=True, separators=(",", ":"))`
and SHA-256.

This is deterministic for the current Python structure, but it is not formally RFC 8785 JCS and does not yet cover typed schemas, adapter digests, normalization rules, oracle profile or resource/admission policy.

### 5.2 Current digest propagation

| Stage | Current behavior | Gap |
|---|---|---|
| capability_catalog | emits manifest_hash + schema_version | hash covers declarations, not full typed contracts |
| TaskPlanner | copies manifest_hash + manifest_schema_version into plan | no capability-specific input/output schema IDs or payload digest |
| ExecutionOrchestrator._validate_plan | recomputes catalogue and checks manifest_hash | does not explicitly compare manifest_schema_version |
| ExecutionOrchestrator dispatch | passes subject/capability/payload only | digest and schema version stop here |
| GlobalCore.route | accepts subject/capability/payload | no manifest digest/schema version/receipt |
| DemandDrivenSubjectEngine.execute | accepts capability/payload | no schema identity or admission receipt |
| EngineRegistry.execute | accepts name/payload/subject | no manifest/schema identity |
| EngineOutputValidator.validate | receives capability/output/input | no contract digest or output schema version |
| result envelope | returns execution/validation | no manifest, schema, adapter or payload digest provenance |

### 5.3 Cache behavior

- `_subject_declarations` is cached by subject (maxsize 25).
- `_shared_declarations` is cached once (maxsize 1).
- A process therefore uses cached catalogue rows until restart/cache invalidation.
- This is acceptable for immutable deployment metadata, but a runtime hot-reload or feature flag cannot safely change schema without explicit cache invalidation/versioning.
- Schema/manifest updates should be deployment-immutable initially; do not add live mutable schema editing without a stronger governance design.

---

## 6. Proposed end-to-end contract identity

The immutable CCM digest must be bound to the exact execution.

### 6.1 Manifest digest coverage

Include:
- manifest schema version;
- canonical subject and capability ID;
- capability and contract version;
- input schema ID/version/digest;
- output schema ID/version/digest;
- field aliases/defaults/nullability/units/constraints;
- normalization/semantic rule versions;
- adapter ID/version/source digest;
- dependency requirement/compatibility profile;
- oracle/validation profile ID/version;
- resource profile ID/version;
- execution class/target policy;
- admission/release policy version.

Exclude:
- runtime state/counters;
- timestamps;
- environment secrets;
- user content;
- mutable readiness status unless it is represented by a separately versioned signed runtime receipt.

### 6.2 Request and plan binding

The route/plan must carry server-generated:
- manifest_digest;
- manifest_schema_version;
- capability_id;
- capability_version;
- input_schema_id/version;
- output_schema_id/version;
- adapter_digest;
- normalized_payload_digest;
- validation_profile_id;
- resource_profile_id;
- policy_version.

The payload digest must be computed after deterministic semantic normalization, using a specified canonical representation. Preserve raw learner text/quantity lexemes separately; do not replace original evidence with normalized JSON.

### 6.3 Execution boundary receipt

Before the handler:
- resolve the exact CCM entry by capability ID;
- verify manifest digest and schema versions;
- verify subject ownership and enabled state;
- revalidate payload (do not trust an LLM flag);
- recompute/verify normalized payload digest;
- check dependency readiness;
- reserve the approved resource profile;
- create an immutable execution receipt/run ID.

The receipt must be server-owned. A client cannot set `schema_validated`, `oracle_passed`, `resource_reserved` or `production_admitted`.

### 6.4 Output and release binding

The output validator must receive:
- execution receipt;
- capability/output schema version;
- adapter digest;
- original normalized input (or protected digest/reference);
- output object.

The release record must state:
- schema validation result;
- domain check/oracle status;
- dependency target readiness;
- resource/cancellation status;
- display/release decision;
- warnings/assumptions/limitations.

Do not mark a lesson verified merely because its execution receipt has a matching manifest hash.

### 6.5 Digest algorithm

RFC 8785 JSON Canonicalization Scheme is a candidate for language-neutral JSON hashing/signing. The manifest must use JSON-compatible values and stable canonicalization. Exact decimal/rational values should be strings or structured numerator/denominator data, not binary floating-point manifest numbers.

Reference:
https://www.rfc-editor.org/rfc/rfc8785.html

The current Python `json.dumps(sort_keys=True)` hash may remain a temporary declaration-only digest but must not be mislabeled as the final CCM digest.

---

## 7. Required tests before any implementation rollout

### 7.1 Raw body boundary

- body exactly at configured cap accepted;
- one byte above cap rejected with 413;
- absent Content-Length but oversized chunked body rejected;
- understated Content-Length rejected by actual byte count;
- huge whitespace body rejected;
- body limit applied before JSON parsing/Pydantic validation;
- no body buffer is retained twice unnecessarily;
- correct behavior for disconnect mid-body;
- separate limits for lesson JSON, voice JSON and future uploads;
- ASGI middleware is actually present in the runtime stack.

### 7.2 Strict JSON

- duplicate key at root rejected;
- duplicate key in nested object rejected;
- NaN/Infinity/-Infinity rejected;
- huge integer token rejected before expensive arbitrary precision conversion;
- exponent overflow/oversized exponent rejected;
- invalid UTF-8 rejected;
- malformed/trailing JSON rejected;
- deeply nested arrays/objects rejected within a measured parser limit;
- valid Bengali UTF-8 and ordinary JSON remain accepted.

### 7.3 Pydantic/API model

- unknown LessonRequest key policy is explicit;
- strictness and coercion behavior are regression-tested;
- question max 6,000 and empty question cases remain correct;
- subject and level allowlists remain stable;
- legacy frontend payload still works;
- no capability payload is accepted from the public client.

### 7.4 Manifest propagation

- plan digest equals current CCM digest;
- stale manifest digest rejected;
- schema version mismatch rejected;
- input schema ID/version mismatch rejected;
- payload changed after validation → digest mismatch;
- GlobalCore direct caller cannot bypass schema/admission;
- EngineRegistry direct caller cannot bypass schema/admission;
- output schema mismatch blocked;
- result receipt contains exact manifest/schema/adapter IDs;
- manifest digest stable across clean builds and independent of runtime counters;
- code/adapter/schema change invalidates the correct evidence profile.

---

## 8. Proposed staged implementation sequence (not approved)

1. Pin the exact FastAPI/Pydantic/Starlette compatibility set.
2. Implement/test raw body byte limiting at ASGI boundary.
3. Implement one strict JSON decoder path and prove it is used by FastAPI request models.
4. Set explicit LessonRequest extra/strict policy after compatibility telemetry.
5. Define CCM and canonical digest algorithm.
6. Add manifest/schema/payload digest to TaskPlanner plan.
7. Add authoritative CCM resolver/admission checks at GlobalCore and EngineRegistry.
8. Carry execution receipt into EngineOutputValidator.
9. Add output schema validation before release.
10. Run two-pilot shadow validation without changing learner-visible output.
11. Enable only after route/client compatibility and owner approval.

No body-size number, worker capacity or production policy is selected in this document.

---

## 9. Open decisions

- CCM-D39: exact FastAPI/Pydantic/Starlette lock versions.
- CCM-D40: raw lesson/voice JSON body cap derived from maximum accepted UTF-8 and serialized JSON payload.
- CCM-D41: use Starlette native RequestBodyLimitMiddleware vs a custom pure-ASGI limiter; verify exact stack behavior.
- CCM-D42: strict JSON decoder integration point that avoids double parsing.
- CCM-D43: duplicate-key and non-finite-number rejection for every JSON endpoint or only engine-related endpoints (recommend every JSON endpoint).
- CCM-D44: unknown top-level API fields reject immediately or observe in shadow before forbidding.
- CCM-D45: RFC 8785/JCS adoption for CCM and normalized payload digest.
- CCM-D46: whether runtime readiness is excluded from immutable manifest and represented only in per-run admission receipt (recommend yes).
- CCM-D47: digest propagation and cache invalidation protocol for deployment-immutable schemas.
- CCM-D29–CCM-D38 remain open from previous batches.

---

## 10. Exit state

| Evidence | Status |
|---|---|
| API app body limit config | ABSENT IN SOURCE |
| LessonRequest field length | SOURCE_CONFIRMED |
| Pydantic extra/strict config | NOT EXPLICIT |
| Starlette Request.json parser | DEFAULT json.loads |
| Duplicate-key rejection | ABSENT |
| NaN/Infinity rejection | ABSENT |
| Exact FastAPI/Starlette versions | NOT LOCKED |
| Vercel request/response ceiling | DOCUMENTED PLATFORM DEFAULT 4.5 MB |
| Render ingress cap | UNKNOWN |
| Plan manifest hash | PRESENT |
| Plan manifest schema version | PRESENT |
| Orchestrator hash check | PRESENT |
| Explicit schema-version check | ABSENT |
| Digest passed to execution boundary | ABSENT |
| Digest passed to output validator/result receipt | ABSENT |
| Final CCM digest | NOT IMPLEMENTED |
| Tests run | NO |
| Production admission | NOT APPROVED |

**Final status:** IN_RESEARCH / DRAFT. Transport parsing and digest propagation gaps are documented. No code, tests, dependencies, database, merge or deployment changed.

---

## References

1. FastAPI release notes (request-body limit added in 0.164.0): https://fastapi.tiangolo.com/release-notes/
2. FastAPI request body limits: https://fastapi.tiangolo.com/advanced/request-body-limits/
3. Starlette release notes: https://www.starlette.io/release-notes/
4. Starlette RequestBodyLimitMiddleware: https://www.starlette.io/middleware/#requestbodylimitmiddleware
5. Starlette Request.json implementation: https://github.com/Kludex/starlette/blob/main/starlette/requests.py
6. Python 3.12 JSON decoder: https://docs.python.org/3.12/library/json.html
7. Pydantic extra fields: https://docs.pydantic.dev/latest/concepts/models/#extra-data
8. Vercel Functions limits: https://vercel.com/docs/functions/limitations
9. RFC 8785: https://www.rfc-editor.org/rfc/rfc8785.html
