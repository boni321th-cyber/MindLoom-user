# API Raw JSON Boundary, Request-Body Admission & Pre-Parse Rate-Limit Audit

**Document ID:** MINDLOOM-ARCH-REQUEST-239  
**Research batch:** 234  
**Status:** IN_RESEARCH / DRAFT — source and standards audit only  
**Source baseline:** main HEAD 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Scope:** api/index.py, requirements.txt, vercel.json, FastAPI/Pydantic/Starlette request parsing and Vercel function payload limits.

## 1. Executive finding

The current API declares Pydantic request models with useful per-field length/range/pattern constraints, and it has endpoint-level rate limiting. But the inspected FastAPI application has no application-level raw request-body limit, no explicit strict JSON duplicate-key/non-finite parser, and no request-model ConfigDict forbidding unknown fields.

The current sequence matters:
- FastAPI reads/parses the JSON body and validates the Pydantic model before entering the endpoint function.
- MindLoom rate limits are called inside the endpoint function.
- Therefore, endpoint-level rate limiting happens after the framework has already received and parsed the request body.

Vercel's default function request-body cap is 4.5 MB. This is a platform ceiling, not a suitable application admission policy for lesson/voice JSON requests. The current code should enforce a much smaller route-appropriate limit before JSON parsing.

## 2. Verified repository facts

### 2.1 FastAPI app/middleware
api/index.py:
- creates FastAPI(title="MindLoom API", version="1.2.0");
- installs CORSMiddleware only;
- no RequestBodyLimitMiddleware or custom ASGI body limiter was found;
- no custom JSON request parser or strict content-type middleware was found;
- no explicit application body limit was found;
- no duplicate-key JSON detection was found;
- no explicit parse_constant rejection for NaN/Infinity was found.

### 2.2 Pydantic request models
- LessonRequest: question string length 1–6000; subject regex includes general, science and 25 subject IDs; optional level enum.
- LessonVoiceRequest: text string length 1–12000; language enum.
- AssessmentGenerateRequest: UUID session_id and optional skill_key length 1–120.
- AssessmentSubmitRequest: UUID question_id, A-D selected option, response_time_ms 0–3,600,000.

No model-level ConfigDict(extra="forbid", strict=True) was found in these definitions. Pydantic defaults therefore remain relevant. Unknown extra fields are not explicitly rejected by the model contract; coercion behavior is not explicitly frozen at the API boundary.

### 2.3 Endpoint rate-limit ordering
The lesson endpoint calls _enforce_rate_limits after receiving a validated LessonRequest argument. Voice and assessment endpoints similarly enforce limits inside endpoint code. This is not a pre-parse body-abuse control.

### 2.4 Dependencies/deployment
- requirements.txt specifies fastapi>=0.115.0 and pydantic>=2.9.0 with no upper bounds or lock in the inspected file.
- Starlette is transitive and its exact runtime version is not pinned here.
- vercel.json sets api/index.py maxDuration=30 and rewrites /api/* to the FastAPI entry point.
- No request-body limit is configured in vercel.json.

## 3. External platform and framework evidence

FastAPI documents that Pydantic request-body models cause it to read the JSON body, convert values as needed and validate before passing the model to the endpoint. Source: https://fastapi.tiangolo.com/tutorial/body/.

Vercel documents a default request-body limit of 4.5 MB for Functions. Its 20 MiB Public Beta requires Fluid Compute, Performance (4 GB) memory, Pro/Enterprise eligibility and an environment flag. This larger limit should not be part of MindLoom's $0 baseline. Sources: https://vercel.com/docs/functions/limitations and https://vercel.com/docs/errors/function_payload_too_large.

Starlette documents RequestBodyLimitMiddleware, which counts raw request bytes, can reject from Content-Length early and also counts bytes when Content-Length is absent or understated. It returns 413 when the configured maximum is exceeded. Source: https://www.starlette.io/middleware/.

Starlette also documents that the application-level max_body_size default is None (unlimited) unless configured. Source: https://www.starlette.io/applications/.

Pydantic defaults to coercive validation in many cases; strict mode is available, but JSON-mode and Python-mode behavior can differ for types such as UUID/date. Sources: https://pydantic.dev/docs/validation/latest/get-started/why/ and https://pydantic.dev/docs/validation/latest/concepts/models/.

## 4. Risk analysis

### 4.1 Oversized JSON is parsed before endpoint rate limit
A guest can send a body near the Vercel platform cap even though the actual question field is limited to 6000 characters. Unknown extra fields may be ignored by the Pydantic model, but they still consume bytes and JSON parsing memory before the endpoint rate limiter executes.

### 4.2 Content-Length alone is insufficient
A client can omit Content-Length or send chunked transfer encoding. A safe body limiter must count actual ASGI body bytes, not only inspect the header.

### 4.3 Duplicate JSON keys
Standard JSON object parsers commonly accept duplicate keys and keep one value (often last wins). This can create ambiguity between proxies, middleware, logs, signatures and application parsing. The API currently has no explicit duplicate-key rejection.

### 4.4 Non-finite numeric tokens
Python's standard json parser can accept NaN/Infinity extensions unless parse_constant rejects them. Even if current request models contain few numeric fields, unknown extra fields or future nested payloads can create inconsistent validation behavior.

### 4.5 Unknown fields and coercion
Without explicit extra=forbid, a typo or unexpected client field may be silently ignored. Without a deliberate strictness policy, coercion can hide client/server schema drift. However, setting strict=True globally without testing JSON UUID and string behavior can break legitimate requests.

### 4.6 Rate limit is not an ingress limit
Rate limiting protects endpoint work after model validation. It does not prevent an oversized body from being received and parsed. Both controls are needed.

## 5. Recommended request-size policy

No file-upload route exists in the inspected API surface. The current JSON routes accept bounded text/UUID/enums only.

Proposed single application cap: **192 KiB raw request bytes** for the current JSON API surface, pending exact valid-payload tests.

Reasoning:
- LessonVoiceRequest permits up to 12,000 Unicode code points.
- In the worst common JSON escape representation, a non-BMP code point may occupy a 12-byte surrogate escape pair; 12,000 such characters are approximately 144,000 bytes before small JSON envelope overhead.
- 192 KiB (196,608 bytes) leaves bounded headroom while remaining far below Vercel's 4.5 MB platform ceiling.
- LessonRequest's 6,000-character field is smaller.
- Assessment requests are substantially smaller.

This is a proposed initial ceiling, not a measured production limit. Before adoption:
- construct worst-case valid Bangla/English/Unicode JSON bodies;
- include escaped control and supplementary-plane characters;
- verify the maximum accepted payload remains below the cap;
- reject NUL/control characters where not meaningful;
- measure parse CPU/RSS;
- document endpoint-specific lower limits if appropriate.

If future document upload is added, it must use a separate upload-intent/direct-storage path, not increase the JSON API body cap.

## 6. Required ingress sequence

The desired order is:

1. Vercel platform payload ceiling.
2. ASGI raw-byte body limit, counting actual chunks and rejecting oversize with 413.
3. Explicit Content-Type policy for JSON endpoints; reject unsupported content encodings.
4. Bounded raw JSON parser:
   - UTF-8 only;
   - duplicate object keys rejected;
   - NaN/Infinity/-Infinity rejected;
   - invalid Unicode/lone surrogates rejected;
   - maximum nesting depth/object members/array length/string length.
5. Pydantic validation with explicit extra-field and coercion policy.
6. Authentication/authorization.
7. Rate-limit consumption before AI/provider or database work.
8. Planner/capability schema validation and runtime admission.
9. Handler/provider execution.

Authentication can be extracted from headers before parsing if needed, but the ingress byte cap must always run first. Rate-limit policy should ideally reject unauthenticated abuse before expensive AI work, but it cannot replace the raw-byte cap.

## 7. Middleware/implementation compatibility

Do not immediately add Starlette RequestBodyLimitMiddleware based only on latest documentation. requirements.txt has only a lower FastAPI bound and no pinned Starlette version. First resolve the exact CI/runtime dependency graph and confirm that the installed Starlette version provides the middleware API.

If the pinned version supports RequestBodyLimitMiddleware, prefer the maintained implementation and test its handling of:
- Content-Length early rejection;
- missing Content-Length;
- understated Content-Length;
- chunked request bodies;
- streaming receive channel;
- middleware order with CORSMiddleware and Vercel ASGI adapter.

If not supported, implement a minimal ASGI receive-wrapper with equivalent byte-counting semantics and test it. Do not buffer unbounded bodies or trust Content-Length alone.

## 8. Pydantic model policy

Proposed:
- explicit ConfigDict(extra="forbid") for public request models;
- strictness configured field-by-field or model-by-model;
- validate UUID JSON strings using the JSON-mode behavior actually used by FastAPI;
- prohibit bool-as-int for numeric fields;
- bound all strings and numeric values;
- use typed enums/literals for subject/level/language;
- reject control characters and invalid Unicode where inappropriate;
- test unknown fields and typos fail with a bounded 422 response;
- avoid returning raw Pydantic input values in validation errors if they may contain sensitive learner content.

Do not apply global strict=True blindly. Verify the FastAPI/Pydantic integration path and preserve valid JSON string encodings for UUIDs and other structured types.

## 9. Required tests

### Raw ingress
- valid request below limit;
- exact limit;
- one byte over limit;
- missing Content-Length;
- understated Content-Length;
- chunked body;
- oversized nested/unknown field;
- unsupported Content-Type;
- unsupported Content-Encoding;
- malformed UTF-8;
- duplicate keys at top-level and nested levels;
- NaN/Infinity/-Infinity;
- deeply nested JSON;
- huge arrays and object member counts;
- escaped surrogate pair and lone surrogate;
- control characters.

### Pydantic
- unknown field rejected;
- wrong type rejected;
- numeric string behavior explicitly expected;
- bool rejected for integer fields;
- UUID JSON strings accepted;
- field length boundaries;
- subject/level/language enum boundaries.

### Ordering and resource
- body rejected before endpoint rate limiter and AI call;
- rate limiter still runs before provider execution;
- no provider/network/database call for invalid body;
- bounded CPU/RSS under adversarial payload;
- middleware behaves correctly behind Vercel ASGI adapter.

## 10. Acceptance criteria

- Application-level raw body cap is active and tested.
- Actual body bytes are counted, not only Content-Length.
- Duplicate keys and non-finite numbers are rejected.
- Request Content-Type policy is explicit.
- Unknown fields are rejected unless explicitly allowed.
- Coercion policy is frozen and tested.
- Rate limiting still occurs before expensive work.
- Vercel 4.5 MB platform ceiling is treated as fallback, not application policy.
- No increase to 20 MiB Vercel beta is assumed for free-tier operation.
- Current API request models remain backward compatible for valid frontend payloads.
- No upload route is smuggled into this JSON contract.

## 11. Status and next work

- Source audit: completed for api/index.py, requirements.txt and vercel.json.
- External standards: FastAPI, Starlette, Pydantic and Vercel documentation reviewed.
- Current API body limit: none found in application code.
- Current strict duplicate-key parser: none found.
- Runtime Starlette version: not pinned in requirements.txt; exact deployed version unknown.
- No code/test/dependency/CI/API/deployment change.

**Status remains IN_RESEARCH / DRAFT.**

**Next:** Batch 235 — inspect authentication/rate-limit ordering and proxy-derived client identity, then combine ingress size limits with existing Supabase shared rate limiting into one pre-parse/pre-provider admission model. No implementation before owner approval.
