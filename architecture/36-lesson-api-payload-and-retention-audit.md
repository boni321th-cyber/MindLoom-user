# 36 — Lesson API Payload Budgets, Persistence Size & Evidence Retention Audit

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** Lesson Payload and Evidence Retention  
**Document ID:** MINDLOOM-LESSON-PAYLOAD-036  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — source audit and budget proposal; no limits changed  
**Parent documents:** 00–35, especially 23, 27, 33 and 35  
**Repository:** boni321th-cyber/MindLoom-user  
**Branch:** docs/mindloom-architecture-plan  
**Scope:** request body limits, lesson response serialization, AI output bounds, Supabase JSONB size cap, evidence envelope size and privacy/retention behavior.  
**Change type:** Documentation only. No API, AI engine, frontend, database, dependency or deployment change.

---

## 0. Executive findings

1. LessonRequest limits question to 6,000 characters; the frontend textarea also sets maxLength=6,000.
2. LessonVoiceRequest limits text to 12,000 characters and the API has a 10 MiB decoded audio limit.
3. The current FastAPI application has CORS middleware but no configured request body byte limit.
4. Pydantic character limits apply after the request body has been received and parsed; they do not by themselves cap the raw HTTP body.
5. AIEngine model completion budget can be as high as 8,192 tokens for a lesson. This is a token cap, not a UTF-8 JSON byte cap.
6. AIEngine._normalize permits up to 14 lesson steps and up to 12 sequence units per step, while the prompt asks for 1–8 units. This is a prompt/validator mismatch.
7. Sequence write/pronounce/explain strings have individual caps (120/240/360 characters), but say, draw.content, title, kind and source do not have equivalent explicit length caps in the normalizer.
8. The theoretical sequence-only upper bound from those normalizer limits is 14 × 12 × (120+240+360) = 120,960 characters before JSON/UTF-8 overhead. This is not a claim about typical model output; it shows the structural validator alone does not prove the persisted object is under the database cap.
9. Supabase lesson_content has a database check limiting pg_column_size(lesson_content) to 262,144 bytes.
10. The API does not measure serialized lesson bytes before persistence. If the database rejects an oversized lesson, persistence can raise an HTTP error after generation and the learner may lose the otherwise generated lesson response.
11. The current persistence path stores lesson_content but not engine_execution, release status, manifest hash or evidence digest.
12. The current API response includes lesson, engine_execution, route and plan, although the frontend primarily renders lesson steps.
13. Raw learner question text is not stored as a dedicated field in the current learning_sessions row. A future QuantityEvidence receipt that stores only digest/spans will not be independently reconstructable unless the raw source text is retained under a reviewed policy.

---

## 1. Request-side limits

### 1.1 Current route contracts

| Route/model | Current field limit | Current byte limit |
|---|---|---|
| POST /api/lesson — LessonRequest | question max 6,000 characters; subject/topic/level/language have smaller field caps | No application body-byte limit configured |
| POST /api/lesson/voice — LessonVoiceRequest | text max 12,000 characters; decoded audio max 10 MiB | No explicit route body-byte limit configured |
| POST /api/chat — ChatRequest | question max 12,000 characters | No explicit application body-byte limit identified |

The frontend maxLength=6,000 is a usability constraint, not a security boundary. Direct API clients can bypass it.

### 1.2 Why field length is not enough

A JSON request may include:
- oversized extra fields;
- large whitespace or escaped strings;
- base64-encoded audio;
- multiple fields whose total size exceeds any one field limit.

Pydantic validates the model after the HTTP body has been read/parsed. A raw byte limit is required before expensive parsing.

### 1.3 Official framework capability

Current FastAPI documentation describes max_body_size at application, router and route levels. The default None means no body-size limit. It counts actual request body bytes, including chunked requests; Content-Length is only an early rejection hint, not the enforcement mechanism.

Official references:
- https://fastapi.tiangolo.com/advanced/request-body-limits/
- https://www.starlette.io/requests/
- https://www.starlette.io/routing/

The repository declares FastAPI >=0.115.0 without a lockfile in the inspected root. Before using max_body_size, verify that the exact resolved Render version supports the parameter. Do not assume every version admitted by the current lower bound has the latest API.

---

## 2. Candidate request budgets

These are proposed starting budgets, not currently enforced values.

### 2.1 Lesson JSON request

LessonRequest.question is capped at 6,000 Unicode code points. In the worst case, UTF-8 can use four bytes per code point, giving 24,000 bytes for the question text alone. JSON quoting/escaping and the other fields add overhead.

Candidate:
- /api/lesson raw body: 64 KiB.
- Keep question max 6,000 characters.
- Reject oversized body with HTTP 413 before Pydantic model validation.
- Also reject unexpected large fields rather than silently ignoring them.

The 64 KiB candidate gives room for JSON overhead and future small evidence metadata while remaining bounded. Validate with actual Bengali/English request fixtures before finalizing.

### 2.2 Voice request

The decoded audio cap is 10 MiB. Base64 encoding requires approximately 4/3 of the raw bytes, so a 10 MiB audio payload needs about 13.34 MiB before JSON overhead.

Candidate:
- /api/lesson/voice raw body: 16 MiB.
- Keep decoded audio cap at 10 MiB.
- Enforce both request-byte and decoded-audio-byte limits.
- Do not let a small application-wide cap accidentally block the voice route.

### 2.3 Chat request

The chat endpoint has a 12,000-character question limit. It needs its own measured request budget; do not automatically inherit the lesson endpoint's 64 KiB limit without checking any attachments/context fields.

---

## 3. Lesson output and normalizer bounds

Current AI generation:
- maximum completion budget may be 8,192 tokens;
- the prompt asks for 1–8 sequence units per step;
- the normalizer allows up to 12 sequence units;
- the normalizer permits up to 14 lesson steps;
- write/pronounce/explain lengths are bounded at 120/240/360 characters;
- say/draw.content/title/kind/source have no comparable explicit length caps in the inspected normalization path.

The model token budget limits generation, but it is not a reliable byte-level persistence contract:
- token-to-character ratio varies by language/script;
- UTF-8 byte length varies by character;
- JSON escaping adds bytes;
- the API may include metadata beyond the lesson object;
- model/provider behavior may change.

The prompt's 1–8 rule and normalizer's 12-unit limit must be reconciled. Prefer one canonical constant/schema used by prompt and validator.

---

## 4. Supabase persistence budget

The current migration enforces:
- lesson_content must be a JSON object;
- pg_column_size(lesson_content) <= 262144 bytes.

The current API serializes lesson and sends it to Supabase without a preflight byte-size check.

Consequences:
- oversized lesson can fail after AI generation;
- the API can return an error instead of the generated lesson;
- the learner may have to regenerate, consuming provider budget;
- evidence metadata added later competes with the same 262,144-byte cap.

### 4.1 Candidate persistence budget

Do not use the full database limit as the application target.

Candidate envelope:
- maximum serialized lesson_content: 200 KiB;
- release/evidence summary target: <= 8 KiB;
- reserve at least 56 KiB below the DB hard cap for JSONB overhead, future fields and operational safety.

These are provisional budgets. Measure real generated lessons across English and Bengali before adoption. If the measured p95/p99 is close to the cap, reduce output or revise storage rather than increasing the database limit blindly.

### 4.2 Preflight

Before Supabase insert:
1. serialize the exact object with the same JSON encoding path used by the request;
2. measure UTF-8 byte length;
3. reject/truncate only nonessential diagnostics according to a documented policy;
4. never truncate the actual teaching content or canonical calculation result silently;
5. if persistence still fails, preserve the generated lesson response with an explicit saved=false status where product semantics permit, rather than discarding the lesson.

The current route should be reviewed for whether activity_events failure also aborts the response after lesson persistence.

---

## 5. Release envelope storage

The LearnerReleaseEnvelope should be compact and privacy-minimized.

Persist:
- release schema version;
- capability ID/version;
- input/output schema versions;
- manifest hash;
- handler digest/reference;
- release state;
- independent oracle evidence ID/status;
- validation policy version;
- evidence digest;
- canonical result fields required to reproduce the learner-visible result.

Do not persist by default:
- raw provider/model name;
- raw prompt;
- full engine_execution trace;
- full request headers;
- access tokens;
- arbitrary model diagnostics.

QuantityEvidence may include:
- parser/conversion/semantic rule versions;
- field-to-mention mapping;
- source span offsets;
- canonical values/units;
- request digest.

If the raw question is not persisted, offsets alone cannot reconstruct the original evidence. Choose one explicit policy:
- retain the original question within lesson_content under a defined retention period and user-facing disclosure; or
- retain only digest/spans and accept that later audit can verify the receipt's internal consistency but cannot reconstruct the exact source text.

Do not invent a retention period. It requires product/privacy owner approval.

---

## 6. API response size

Current ordinary lesson response includes:
- lesson;
- engine_execution;
- route;
- plan;
- engine_architecture.

The frontend primarily needs:
- lesson;
- release envelope;
- session/save status.

Recommendation:
- return only learner-required data on the normal path;
- keep raw route/plan/execution in server-side logs or an authorized diagnostic endpoint;
- apply a serialized response-byte cap;
- ensure the canonical result/release state is never dropped to satisfy the cap;
- remove internal _model and generation diagnostics from learner payload.

The response cap should be based on measured UTF-8 payloads, not model token count alone.

---

## 7. Required measurements

Before finalizing budgets, capture:
- request body bytes for maximum English question;
- request body bytes for maximum Bengali question;
- voice request bytes at 10 MiB decoded audio;
- generated lesson JSON bytes by language and level;
- p50/p95/p99 and maximum observed lesson bytes;
- per-step say/draw/sequence bytes;
- canonical result and evidence envelope bytes;
- Supabase pg_column_size after JSONB insertion;
- response body bytes after adding release metadata;
- persistence failure behavior at 200 KiB, 256 KiB and just over the database cap.

Do not infer the JSONB stored size from Python UTF-8 length alone; measure actual pg_column_size in the target Supabase environment.

---

## 8. Required tests

- request under route body cap accepted;
- request over cap rejected with 413;
- missing Content-Length/chunked request still bounded;
- oversized extra JSON fields rejected;
- Bengali/English 6,000-character requests fit within chosen cap;
- 10 MiB decoded audio accepted only within voice route budget;
- base64 audio over cap rejected;
- lesson output respects canonical step and sequence limits;
- say/draw/title/source lengths are bounded;
- prompt and normalizer share one sequence-unit maximum;
- serialized lesson is checked before Supabase insert;
- persistence over cap does not silently discard the generated lesson;
- release envelope fits its budget;
- canonical result is never dropped;
- old saved lesson loads without a release envelope as legacy/unverified;
- raw model/provider metadata is absent from persisted lesson content;
- target Supabase pg_column_size is recorded.

---

## 9. Audit limitations and next batch

This audit inspected API models/middleware, AIEngine generation/normalization, frontend request/lesson handling and the Supabase migration. It did not:
- measure actual production payloads;
- test chunked requests;
- change FastAPI configuration;
- alter JSONB cap;
- establish retention policy;
- create a new persistence column/table.

**Next batch:** perform a final route-specific persistence failure audit, including Supabase insert, activity event insert, guest response and authenticated response. Define whether persistence failure should preserve the generated lesson and how save status is communicated. No code changes until owner approval.

**Current conclusion:** field character limits and model token budgets do not replace raw request/response byte limits. The 262,144-byte JSONB cap must be treated as a hard ceiling with preflight measurement and headroom. Evidence persistence must be compact and privacy-reviewed.
