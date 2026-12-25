# 47 — Learner Release, API Payload & Persistence Reliability Integration Audit

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** Release/Payload/Persistence Contract Integration  
**Document ID:** MINDLOOM-RELEASE-PERSISTENCE-INTEGRATION-047  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — source audit and contract reconciliation; no code/tests/limits changed  
**Parent documents:** 00–46, especially 35–40  
**Repository:** boni321th-cyber/MindLoom-user  
**Branch:** docs/mindloom-architecture-plan  
**Scope:** independently reconcile the learner release envelope, raw API request/response limits, lesson generation bounds, Supabase storage cap, activity telemetry failures and retry idempotency.  
**Change type:** Documentation only. No application code, tests, dependencies, database, merge or deployment changed.

---

## 0. Executive findings

The additional release/payload/persistence audits contain material findings and have now been reconciled with the canonical contract baseline in document 40.

### Critical source-confirmed issues

1. **No application raw request-byte cap was found** on lesson/chat/voice routes. Pydantic character limits apply after the request body is read and parsed.
2. **Lesson output bounds are inconsistent:** the prompt asks for 1–8 sequence units per step, while the normalizer permits up to 12; the normalizer allows 14 steps and has no comparable explicit caps for say, draw.content, title and source.
3. **The API response includes more than the learner UI needs:** lesson, route, plan, engine_execution and engine_architecture.
4. **_model metadata remains in the lesson object:** API removes _generation_attempts but not _model.
5. **Authenticated persistence has a hard 262,144-byte lesson_content JSONB ceiling**, but the API does not preflight exact serialized bytes before insert.
6. **The session insert and activity-event insert are separate Supabase HTTP writes.** If the session succeeds and activity telemetry fails, the current API can return an error after the session exists.
7. **The session insert uses return=representation without a narrow projection**, so the returned session can include lesson_content again.
8. **No lesson idempotency key is currently present** in LessonRequest or the inspected route contract.

These findings affect the learner release contract directly. A calculation is not safely released if the API loses the lesson after a secondary write failure, reports saved incorrectly, leaks private metadata or silently accepts oversized payloads.

---

## 1. Exact source evidence

| Source | Blob SHA | Confirmed behavior |
|---|---|---|
| api/index.py | 808cb69f474dcd10e5d2ab587dcc5e01ec721833 | LessonRequest limits, _sb_request, _create_lesson, session/event writes, response |
| src/ai_engine.py | 3a77db24a5e464266b0c238ceb90d012ef24f27c | Prompt sequence instructions, lesson normalization, _model metadata |
| app/page.tsx | 983c3dc4b1a59227925fd49d77f3f2311cf7d7ba | Frontend lesson response handling and board rendering |
| Supabase lesson_content migration | dba42dc535c5634fda7f8316b573882dfc491f65 | JSONB object and 262,144-byte constraint |
| Supabase RLS/grant migration | 3346d5031a24e6805d978d49251cdba4384595a5 | Own-row policies and least-privilege column grants |

No tests or live Supabase requests were run in this audit. Source SHAs must be refreshed before implementation.

---

## 2. Request-side limits

Current request models:
- POST /api/lesson: question max 6,000 characters;
- POST /api/lesson/voice: text max 12,000 characters; decoded audio cap 10 MiB;
- POST /api/chat: question max 12,000 characters.

No explicit application body-byte limit was identified in the inspected FastAPI setup. The API adds CORS middleware but no raw body-size middleware or per-route body cap.

A Pydantic field length limit does not prevent the server from first receiving and parsing a much larger JSON body. Extra fields, whitespace, escaped strings and base64 payloads contribute to total bytes.

### 2.1 Candidate budgets (not approved or measured)

| Route | Candidate raw body limit | Existing field/data limit | Notes |
|---|---:|---|---|
| /api/lesson | 64 KiB | question <= 6,000 chars | Bengali/English fixtures must be measured |
| /api/lesson/voice | 16 MiB | decoded audio <= 10 MiB; text <= 12,000 chars | Base64 expansion ~4/3 |
| /api/chat | Separate measured budget | question <= 12,000 chars | Do not blindly inherit lesson cap |

These are candidate budgets only. Do not implement them until exact FastAPI/Starlette/Render versions and body-limit behavior are verified. A robust limit must also cover chunked requests; Content-Length alone is not enforcement.

---

## 3. Lesson output bounds and canonical calculation separation

Current AI generation and normalizer constraints:
- model prompt asks for 1–8 sequence items per step;
- normalizer accepts 1–12 sequence items;
- normalizer permits up to 14 lesson steps;
- write/pronounce/explain strings have explicit length limits;
- say, draw.content, title and source do not have comparable explicit length caps in the inspected normalizer.

This is a contract mismatch and output-amplification risk.

Required correction:
- one canonical sequence-item and step limit must be shared by prompt, normalizer, API response validation and tests;
- every public string/list/object must have explicit length/count/depth/byte limits;
- canonical calculation result must be stored separately from model prose;
- lesson generation may reference canonical result IDs but cannot mutate the result;
- exact serialized response size must be measured before persistence and bounded before returning.

Do not truncate the canonical result or teaching content silently to satisfy storage limits. If optional diagnostics exceed budget, remove only explicitly nonessential fields.

---

## 4. Supabase persistence constraints

The existing migration:
- adds lesson_content JSONB;
- requires JSON object;
- enforces pg_column_size(lesson_content) <= 262144 bytes;
- grants authenticated insert on lesson_content.

The API serializes the body in _sb_request using JSON encoding, but the lesson save path does not measure the exact serialized lesson_content size before the Supabase insert.

### 4.1 Candidate application budget

Candidate:
- total lesson_content target <= 200 KiB;
- evidence/release summary target <= 8 KiB;
- retain at least 56 KiB headroom under the 256 KiB database cap.

These values are provisional. Measure p50/p95/p99/max for real Bengali and English lessons before finalizing.

### 4.2 Preflight requirements

Before persistence:
1. Build the exact allowlisted lesson object.
2. Serialize using the same UTF-8 JSON path as _sb_request.
3. Measure byte length.
4. Validate the hard application budget.
5. Preserve canonical calculation and actual teaching content.
6. Remove only approved nonessential diagnostics.
7. If the write fails, return the generated lesson with an explicit persistence state when product policy permits.

---

## 5. Persistence partial-write and retry failure

The current authenticated flow:
1. generate lesson;
2. POST learning_sessions;
3. if a row is returned, attach it to response;
4. POST activity_events separately;
5. set saved based on session presence;
6. return response.

The two writes are not one database transaction.

Failure sequence:
- session insert succeeds;
- activity-event insert fails;
- _sb_request raises HTTPException;
- the learner receives an error despite the session existing;
- client does not receive session ID;
- retry can create another session and duplicate lesson_started telemetry.

**Recommendation:** lesson delivery and activity telemetry must be separate reliability domains. Once the session row is confirmed, activity event failure is best-effort/pending and must not convert the successful lesson into 5xx.

If guaranteed analytics is required, consider a transactional outbox/RPC later; it is not required for this calculation slice.

---

## 6. Idempotency and request identity

Canonical rule from document 40:
- request_id is server-generated correlation/evidence identity;
- idempotency_key is a separate client-generated token;
- retry reuses idempotency_key, not request_id;
- new logical learner request gets a new key.

The current LessonRequest has question, subject and level; no idempotency key is present. The CORS allow_headers list currently includes Content-Type and Authorization only.

If the key is transported in an Idempotency-Key header:
- add it to CORS allow_headers;
- validate length/character set;
- define authenticated scope (student_id + key);
- define guest scope without creating student-linked persistence;
- define TTL and conflict behavior;
- store a request fingerprint and session/result reference;
- use a unique constraint/upsert or narrow database RPC after RLS review.

Do not derive the key from question text. Two identical questions can be distinct intended lessons.

Retry semantics:
- same key + same request fingerprint → return existing lesson/session status without rerunning model/engine;
- same key + different request fingerprint → conflict;
- new key → new logical request;
- activity telemetry retry is separate from lesson-generation retry.

No idempotency migration or key was implemented.

---

## 7. Supabase response minimization

The learning_sessions insert currently requests return=representation without a narrow projection. This may return the inserted lesson_content row into the API response even though the API already has the lesson object in memory.

Preferred:
- use return=minimal where possible and retain a known generated/session reference;
- or request a narrow projection containing only session ID, started_at and status;
- never echo full lesson_content twice;
- never return full engine_execution, route, plan or provider diagnostics to the ordinary learner client.

The ordinary response should contain:
- lesson;
- canonical release envelope;
- canonical result or structured references;
- minimal session metadata;
- persistence status.

Protected server logs/diagnostic endpoints may retain additional fields under an explicit access/retention policy.

---

## 8. Canonical release and persistence contract

Document 40 now owns the unified learner release envelope:
- six release states;
- verification dimensions;
- canonical_result separate from generated lesson;
- structured numeric claim references;
- learner notice/disclosure code;
- persistence_status separate from activity event_status;
- server-owned release decision.

Persistence status:
- saved;
- not_requested_guest;
- save_failed_retryable;
- save_failed_auth;
- save_failed_too_large;
- save_failed_permanent;
- save_pending.

Activity event status:
- recorded;
- pending;
- failed;
- not_applicable.

Do not collapse calculation verification and persistence success into one green "success" indicator. A lesson may be mathematically verified but not saved; a lesson may be saved but only internally checked.

---

## 9. Privacy and data minimization

Persist only:
- canonical lesson content required for learner history;
- compact release/evidence summary;
- handler/schema/manifest/oracle identifiers and digests;
- canonical calculation values required to reproduce the displayed result;
- minimal session metadata.

Do not persist or return by default:
- provider/model name;
- raw prompt;
- full engine_execution trace;
- access token/request headers;
- raw internal exception;
- unrestricted diagnostic plan.

QuantityEvidence retention remains a separate owner/privacy decision. Source spans without the original question cannot reconstruct the full original context; retaining the raw question requires a defined purpose, disclosure and retention period.

Guest:
- receives same release status and learner notice;
- no student-linked session/event;
- no raw guest evidence retained long-term by default.

---

## 10. Required tests and measurements

- raw body cap rejects oversized JSON before Pydantic parsing;
- chunked request without Content-Length remains bounded;
- Bengali/English 6,000-character lesson requests fit selected budget;
- base64 voice request at/above decoded 10 MiB boundary;
- extra JSON fields cannot bypass total body cap;
- prompt and normalizer use one sequence-item maximum;
- say/draw/title/source length and output byte caps;
- serialized lesson preflight under 200 KiB candidate;
- 262,144-byte database cap respected with margin;
- persistence over cap preserves lesson with explicit save failure when policy permits;
- activity-event failure after session insert returns lesson/session success with event_status=failed/pending;
- session insert failure returns explicit save failure, not saved=true;
- duplicate idempotency key does not rerun generation or create another session;
- same key with different request fingerprint returns conflict;
- narrow Supabase response excludes lesson_content;
- _model/provider metadata absent from learner response and lesson_content;
- guest response has not_requested_guest and no student-linked persistence;
- old sessions without release envelope load as legacy/unverified.

Measurements:
- request UTF-8 bytes p50/p95/p99/max by route/language;
- lesson response bytes p50/p95/p99/max;
- lesson_content serialized bytes and pg_column_size;
- session save latency/failure rate;
- event failure rate;
- retry/duplicate rate;
- generation cost avoided by save-only retry.

No measurement was performed in this batch.

---

## 11. Implementation/rollout order

1. Freeze canonical release and persistence field names in doc 40.
2. Add exact serialized-byte preflight without changing DB schema.
3. Make activity telemetry best-effort after confirmed session save.
4. Minimize Supabase representation response.
5. Strip private provider/model metadata from public/persisted lesson.
6. Add idempotency key only after schema/RLS/unique constraint review.
7. Add raw request body limits after resolved framework version verification.
8. Reconcile prompt/normalizer sequence limits and all output field byte caps.
9. Add API/persistence integration tests and measure target behavior.
10. Only after these pass, consider merge/deployment separately.

---

## 12. Audit limitations and next batch

- No body limits were added.
- No output normalizer changed.
- No database schema or RLS changed.
- No idempotency key was implemented.
- No Supabase integration test or live request was run.
- No production payload/latency measurements were taken.

**Next batch:** perform a final canonical-contract integration review across docs 34–47, update the approval brief with payload/persistence/idempotency requirements, and verify the document index/batch history has no duplicate IDs or broken links. Then present the exact owner decision package. No code changes until explicit implementation approval.

**Conclusion:** a generated lesson must survive secondary telemetry failure, avoid duplicate retries, stay within measured request/response/storage limits and carry a truthful release state. Persistence reliability is part of learner safety and trust, not an optional backend detail.
