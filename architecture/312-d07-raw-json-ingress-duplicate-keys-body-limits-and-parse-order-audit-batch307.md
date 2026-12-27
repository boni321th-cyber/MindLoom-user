# D-07 Raw JSON Ingress Audit: Duplicate Keys, Body Limits, Non-Finite Numbers and Parse-Before-Validation Risks — Batch 307

**Document ID:** MINDLOOM-ARCH-312  
**Research batch:** 307  
**Status:** IN_RESEARCH / DRAFT — ingress source audit; no middleware or decoder changes  
**Application baseline:** main 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Parent:** Documents 238, 266, 304–306 and 310

---

## 1. Executive result

The current API defines useful Pydantic field constraints, but the inspected source does not establish a bounded strict raw-JSON ingress boundary.

Findings:
- LessonRequest.question is capped at 6,000 characters; LessonVoiceRequest.text at 12,000 characters; other fields have selected constraints.
- These are model-level limits applied after request-body parsing. They are not raw request byte limits.
- api/index.py defines only CORSMiddleware at application level; no raw-body size middleware, duplicate-key JSON decoder, non-finite token rejection or custom RequestValidationError handler was found in the inspected file.
- The endpoint rate-limit checks occur inside endpoint functions, after FastAPI has parsed/validated the request body.
- The public guest lesson route remains intentionally unauthenticated when no Authorization header is supplied; a supplied invalid token does not fall back to guest.
- Python's standard json parser accepts duplicate keys by retaining one value and accepts non-standard NaN/Infinity tokens by default unless configured otherwise. The API source does not install a strict parser policy.

**D-07 conclusion:** raw-byte caps and strict JSON parsing are not proven at the application boundary. This is a real ingress-hardening gap, but any fix must preserve guest access, existing authentication semantics, rate limiting and voice/assessment behavior. D-07 remains PENDING.

## 2. Source snapshot

Main branch verified at:
- commit 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443;
- tree 60c7a46e0a10fffacf5b85f347ea25ff51f5c875.

Inspected:
- api/index.py — blob SHA c288ab37654eb93cd88c575644b135dcce62fdee;
- requirements.txt — blob SHA 90fda6a87ec984f543e9f3d4bb28be4e973110d3;
- render.yaml — blob SHA 02f46afd35cf1c6254127a2d6b5ea41846ce4f02;
- src/api_rate_limit.py — fetched from main during this audit.

No API request was sent, no server was run, and no body-parser behavior was experimentally exercised. This is a source/configuration audit, not a live penetration test.

## 3. Existing request model constraints

| Model | Field constraints visible in source | Raw body limit? |
|---|---|---|
| LessonRequest | question min 1/max 6,000; subject regex; level regex | no |
| LessonVoiceRequest | text min 1/max 12,000; language regex | no |
| AssessmentGenerateRequest | UUID session_id; optional skill_key 1–120 chars | no |
| AssessmentSubmitRequest | UUID question_id; selected_option A–D; response_time_ms 0–3,600,000 | no |

These constraints describe selected parsed fields. They do not bound:
- total JSON bytes;
- number of unknown properties;
- size of ignored extra fields;
- nested object/array counts;
- JSON nesting depth;
- number of duplicate keys;
- bytes consumed before validation;
- decompression expansion if a content-encoding is accepted upstream.

The inspected model declarations do not define model_config with extra="forbid". Therefore the source does not explicitly require rejection of unknown properties; Pydantic's configured/default extra behavior applies.

## 4. Parse-before-endpoint ordering

FastAPI receives a route parameter annotated as a Pydantic model, such as payload: LessonRequest. The framework parses and validates the body before calling the endpoint function.

In the current lesson endpoint:
1. FastAPI parses/validates LessonRequest;
2. endpoint checks payload.question.strip();
3. endpoint resolves optional Authorization;
4. guest/authenticated rate-limit bucket is selected;
5. Supabase rate-limit check runs;
6. _create_lesson runs in a threadpool.

Thus the rate limit prevents repeated AI calls, but it is not a raw-body resource admission control. The body has already been received and parsed before the endpoint's rate-limit call.

The same parse-before-endpoint ordering applies to voice and assessment model parameters. The voice path authenticates/rate-limits before TTS work, but after request-model parsing.

## 5. Application middleware and raw-body evidence

The inspected api/index.py creates the FastAPI application and adds CORSMiddleware. No other application middleware is declared in that file.

No references were found in api/index.py to:
- request.body();
- request.json();
- Content-Length;
- raw body byte counters;
- maximum body size;
- duplicate-key detection;
- parse_constant or NaN/Infinity rejection;
- custom JSON decoder;
- RequestValidationError exception handler.

This establishes that the inspected application module does not implement these controls itself. It does not establish whether Render, Vercel, an upstream proxy or an external gateway applies additional request-size limits. Those limits must be verified separately and cannot be assumed.

## 6. Duplicate-key ambiguity

JSON objects should not contain duplicate member names. However, common JSON decoders may accept an input such as:

{"subject":"physics","subject":"chemistry"}

and produce a single dictionary value, typically retaining the later value. Once converted to a normal dict, the original duplicate-key evidence is lost.

Consequences:
- security review sees a different effective request from the raw wire representation;
- signature/digest computations may disagree with the caller;
- duplicate nested keys can create inconsistent interpretation across parsers;
- validation cannot determine that the original body was ambiguous.

Required control:
- detect duplicates while parsing each object, including nested objects;
- reject the request with a stable error code;
- do not silently choose first-wins or last-wins;
- ensure the parser runs before conversion into ordinary dicts or Pydantic models.

Python's json.loads supports object_pairs_hook, which can be used to detect duplicate pairs. This is a design option, not a recommendation to patch Starlette internals without version pinning.

## 7. Non-finite numeric tokens

RFC 8259 JSON number grammar does not include NaN, Infinity or -Infinity. Python's standard json module has permissive extensions that can accept these tokens unless parse_constant is configured to reject them.

Required control:
- reject NaN, Infinity and -Infinity at raw JSON parsing;
- reject overflow/invalid numeric representations under a documented numeric policy;
- after Pydantic validation, enforce finite numeric values again for scientific capability inputs;
- do not assume schema format/type constraints or a generic BaseModel automatically cover every domain numeric rule.

## 8. Raw body limit design

### 8.1 Enforce actual bytes, not only Content-Length

A safe body limiter must:
- enforce a configured maximum before JSON parsing;
- count actual ASGI body bytes as chunks arrive;
- not rely only on Content-Length, because it may be absent or untrusted;
- stop reading as soon as the limit is exceeded;
- avoid buffering the full oversized body;
- return HTTP 413 with a stable non-sensitive error envelope;
- handle disconnect/cancellation safely;
- reject unsupported content encodings or enforce separate compressed and decompressed limits.

The limit must apply consistently to requests with Content-Length and streaming/chunked bodies.

### 8.2 Provisional field-derived guardrails

The current maximum field lengths provide a starting point for estimating raw body size:
- lesson question: up to 6,000 characters;
- voice text: up to 12,000 characters;
- assessment requests: small UUID/enum/integer fields.

UTF-8 and JSON escaping can expand wire bytes beyond character counts. Unknown properties can also increase the request body even when model fields are bounded.

No production byte limit is recommended in this document because:
- deployed proxy/server limits have not been verified;
- current frontend payload sizes have not been measured;
- maximum legal Unicode/escaping cases have not been benchmarked;
- compressed-body behavior is not known.

A future implementation plan should measure representative and worst-case valid payloads, then set route-specific caps with a small documented envelope margin. A single global cap may be used as an outer ceiling, with tighter route-specific caps where justified.

## 9. Strict JSON boundary architecture

A future trusted ingress layer should perform the following before Pydantic model validation:

1. identify route and accepted content type;
2. enforce raw byte cap while streaming;
3. reject unsupported Content-Encoding or apply bounded decompression;
4. decode UTF-8 strictly;
5. parse JSON with duplicate-key rejection at every nesting level;
6. reject NaN/Infinity tokens;
7. enforce maximum nesting depth, object member count, array length and total node count;
8. pass the validated parsed object into the existing FastAPI/Pydantic route without parsing a second, inconsistent representation;
9. run Pydantic input validation;
10. run domain-specific semantic validation.

The exact integration point must be selected only after FastAPI/Starlette versions are pinned. Avoid undocumented private framework internals unless the version is locked and tests prove the integration.

### 9.1 Duplicate parsing hazard

Do not implement a middleware that validates a body using one JSON parser and then allows FastAPI to parse the same bytes with a different parser unless both parsers are proven to produce identical data for the accepted subset.

Preferred designs:
- one strict parser produces the parsed object used by route validation; or
- a version-pinned FastAPI APIRoute/Request integration replaces the framework's parsing step with the strict parser.

Do not buffer and parse twice without a reason; it increases memory/CPU and creates parser-differential risk.

## 10. Guest and authenticated flow preservation

The lesson endpoint intentionally supports:
- no Authorization header → guest lesson flow;
- valid Authorization header → authenticated user flow;
- invalid supplied Authorization header → authentication failure, not guest fallback.

A raw-body guard must be independent of authentication and apply to both guest and authenticated lesson requests. It must not require login just to enforce a byte limit.

Preserve:
- guest IP-based rate limiting;
- authenticated user-based rate limiting;
- invalid-token rejection;
- lesson generation after rate-limit approval;
- voice account-only behavior;
- assessment account/session ownership checks.

Body-size rejection should occur before expensive parse/model work, but it must not silently alter the authentication or guest policy.

## 11. Stable error behavior

Proposed error categories:
- BODY_TOO_LARGE — HTTP 413;
- INVALID_UTF8 — HTTP 400;
- INVALID_JSON — HTTP 400;
- DUPLICATE_JSON_KEY — HTTP 400;
- NONFINITE_JSON_NUMBER — HTTP 400;
- JSON_DEPTH_LIMIT — HTTP 413 or a documented 400 policy;
- JSON_NODE_LIMIT — HTTP 413;
- UNSUPPORTED_CONTENT_ENCODING — HTTP 415;
- UNSUPPORTED_CONTENT_TYPE — HTTP 415.

Do not echo raw request bodies, duplicate values, secrets or large parser exception messages to clients. Return a bounded error envelope with a stable code and correlation ID.

## 12. Adversarial ingress test catalogue

Future tests must include:
- valid guest lesson request without Authorization;
- valid authenticated lesson request;
- invalid Authorization header must not fall back to guest;
- body exactly at the cap and one byte above;
- absent Content-Length with streamed chunks;
- false/small Content-Length with actual oversized chunks;
- malformed UTF-8;
- malformed JSON;
- duplicate keys at top-level and nested objects;
- NaN, Infinity and -Infinity;
- deeply nested arrays/objects;
- huge unknown extra field;
- oversized array/object member counts;
- content-encoding gzip bomb or unsupported encoding;
- valid Bengali and other multibyte Unicode text;
- request cancellation while body is streaming;
- rate-limit behavior remains correct after successful parsing;
- no rate-limit or provider call occurs for rejected oversized bodies.

No tests were added or run in this batch.

## 13. Findings

- ING001 — no application-level raw request byte limit found in api/index.py.
- ING002 — Pydantic field max_length constraints apply after request parsing, not to total raw body bytes.
- ING003 — endpoint rate limiting occurs after request-body parsing/validation.
- ING004 — no duplicate-key JSON rejection policy found in the inspected API module.
- ING005 — no explicit non-finite JSON token rejection policy found.
- ING006 — no custom JSON decoder or RequestValidationError handler found in the inspected API module.
- ING007 — model declarations do not explicitly set extra="forbid".
- ING008 — actual Render/Vercel/proxy request-size limits remain unknown and must be verified.
- ING009 — any new ingress guard must preserve the existing public guest lesson path and invalid-token rejection behavior.
- ING010 — a double-parse middleware could create parser-differential and memory amplification; use one trusted parse result.

## 14. References

- RFC 8259 — JSON Data Interchange Format: https://www.rfc-editor.org/rfc/rfc8259.html
- Python json module: https://docs.python.org/3/library/json.html
- FastAPI request body documentation: https://fastapi.tiangolo.com/tutorial/body/
- Starlette requests implementation: https://github.com/encode/starlette/blob/master/starlette/requests.py
- Pydantic strict mode: https://pydantic.dev/docs/validation/latest/concepts/strict_mode/
- Pydantic model configuration: https://pydantic.dev/docs/validation/latest/api/pydantic/config/

## 15. Current status

- D-07: PENDING — application-level raw JSON ingress guarantees not established.
- D-01–D-14: PENDING.
- Architecture freeze: NOT APPROVED.
- PR0 implementation: NOT AUTHORIZED.
- No middleware, decoder, request model, tests, dependency, API, source, CI, merge or deployment changes.

## 16. Next batch

**Batch 308 — D-08 Explicit Subject Selection and Capability Routing Audit: Subject Ownership, Grounding and Retrieval Fallback.**

- Inspect API subject override, router normalization, planner candidate selection and orchestrator execution.
- Determine whether a learner-selected subject can cause a capability owned by another subject to execute.
- Audit fallback behavior when no grounded capability is present.
- Preserve guest access and subject-selection semantics; documentation-only, no route changes.
