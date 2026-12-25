# 37 — Lesson Persistence Failure Semantics, Idempotency & Response Recovery

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** Lesson Persistence Reliability  
**Document ID:** MINDLOOM-LESSON-PERSISTENCE-037  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — source audit and recovery contract; no persistence behavior changed  
**Parent documents:** 00–36, especially 35 and 36  
**Repository:** boni321th-cyber/MindLoom-user  
**Branch:** docs/mindloom-architecture-plan  
**Scope:** authenticated lesson save, Supabase session insert, activity-event insert, guest response, duplicate retry behavior and learner-visible save status.  
**Change type:** Documentation only. No API, database, migration, frontend, test or deployment change.

---

## 0. Executive findings

The current _create_lesson flow has a failure-ordering problem:

1. It generates the lesson before persistence.
2. For an authenticated user, it inserts learning_sessions with lesson_content.
3. It then inserts activity_events in a separate PostgREST request.
4. Either Supabase request can raise HTTPException from _sb_request.
5. The API route re-raises HTTPException, so a persistence error can replace a successful generated lesson with an HTTP error.
6. If the session insert succeeds but the activity event insert fails, the database has a saved session while the client receives an error and no session ID.
7. A client retry can create a duplicate session because no idempotency key is stored or enforced.
8. The session insert requests return=representation without a narrow select, so PostgREST may return the full inserted row including lesson_content, duplicating the lesson in the API response.
9. Guest lessons do not persist and currently do not receive an explicit saved=false/save_status value.
10. The API result includes raw route/plan/engine_execution details even though the learner frontend primarily needs the lesson and session identifier.

The system should not discard a completed lesson merely because optional telemetry or session persistence failed.

---

## 1. Current authenticated write sequence

Current sequence in _create_lesson:
1. generate route;
2. plan and execute;
3. generate AI lesson;
4. remove _generation_attempts;
5. create result with lesson, route, plan and engine_execution;
6. if token and user exist, POST learning_sessions with lesson_content;
7. if a session row is returned, attach saved[0] to result;
8. POST activity_events;
9. set saved=bool(session);
10. return result.

The two writes are separate HTTP requests and are not one database transaction.

### 1.1 Failure matrix

| Failure point | Database state | Current client result | Risk |
|---|---|---|---|
| Before session insert | No session | HTTP error | Generated lesson lost to client |
| Session insert rejected (RLS/size/DB unavailable) | No session | HTTP error | User must regenerate |
| Session insert succeeds | Session exists | Not yet returned | Client may not know save succeeded |
| Activity event insert fails | Session exists, event absent | HTTP error | Retry may create duplicate session |
| Response lost after both writes | Session and event exist | Network error | Retry may duplicate both |
| Guest request | No session/event | Lesson success, no explicit save status | UI cannot distinguish guest non-persistence from failed save |

---

## 2. Separate lesson generation from persistence outcome

Generation success and persistence success are independent states.

Proposed response semantics:

```json
{
  "ok": true,
  "lesson": {},
  "release": {},
  "persistence": {
    "status": "SAVED",
    "session_id": "<id>",
    "event_status": "RECORDED"
  }
}
```

Persistence status enum (canonical lowercase values):
- saved;
- not_requested_guest;
- save_failed_retryable;
- save_failed_auth;
- save_failed_too_large;
- save_failed_permanent;
- save_pending.

Activity telemetry has a separate event_status: recorded / pending / failed / not_applicable. A failed activity event must not change a confirmed session status from saved.

The lesson generation result remains available if persistence fails, unless the product explicitly requires persistence as a precondition for a particular operation.

The API must never claim SAVED unless it has a confirmed session identifier.

### 2.1 Activity event is secondary

For lesson_started telemetry:
- successful session persistence should not be rolled back merely because telemetry fails;
- activity event failure should be logged and marked pending/failed;
- it should not replace a successful lesson response with 5xx.

If product analytics requires guaranteed event delivery, use a transactional outbox/RPC design later. Do not make the learner-facing lesson depend on a best-effort analytics insert.

---

## 3. Idempotency contract

### 3.1 Problem

If a request is retried after a network failure, the API cannot currently determine whether it already created a session. Document 40 now reserves request_id for server-generated correlation; idempotency must use a separate client idempotency_key.

### 3.2 Proposed key

Client generates a cryptographically random idempotency_key before submitting the lesson request. The server separately generates request_id for correlation/evidence binding. The idempotency_key is reused only when retrying that same logical request.

Server stores:
- student_id;
- request_id (server-generated correlation ID);
- idempotency_key (separate client token);
- request_fingerprint;
- lesson_generation_id;
- resulting session_id;
- completion/persistence state.

Add a unique constraint on the approved idempotency scope + idempotency_key after schema/RLS review. Do not use request_id as the idempotency key.

### 3.3 Retry behavior

- First request: create one session and store request_id.
- Retry with the same idempotency_key in the same approved scope: return the existing session ID/status; do not create a second session.
- request_id remains a server-generated correlation ID and is not the deduplication key.
- New learner request: generate a new request_id.
- Different student with same request_id: no collision because student_id is part of the unique key.
- Guest request: no student-linked persistence; request_id may still be used for server-side idempotency/rate-limit diagnostics but must not create a student record.

Do not derive the idempotency key from raw question text alone; identical questions can be separate legitimate lesson requests.

---

## 4. Minimal persistence transaction design

### Preferred initial design

1. Generate lesson and LearnerReleaseEnvelope.
2. Compute exact serialized lesson_content bytes.
3. If authenticated, attempt one idempotent learning_sessions insert/upsert using request_id.
4. Return only a narrow representation such as session ID, created_at and status; do not return full lesson_content.
5. Attempt activity_events insert as best-effort telemetry.
6. Return lesson + release + persistence status regardless of telemetry outcome.
7. If session persistence fails, return persistence status and a retry action; do not silently mark it saved.

### Transactional alternative

A single Postgres RPC could create both the session and activity event in one database transaction. Use only if analytics event durability is a strict product requirement. It adds function/RLS/grant complexity and should not be required for the first calculation slice.

---

## 5. Supabase response minimization

The current learning_sessions POST uses return=representation without a narrow projection. This can return the full inserted lesson_content row.

Proposed response:
- session_id;
- started_at;
- status;
- save_status.

Do not echo:
- full lesson_content;
- student_id unless required;
- full evidence receipt;
- provider/model diagnostics.

The API already has the lesson object in memory and should not send the same JSONB content back again inside session.

---

## 6. Guest and authenticated behavior

### Guest
- lesson generation succeeds;
- release envelope is returned;
- persistence status is NOT_REQUESTED_GUEST;
- no student-linked session or activity event is created;
- if guest lesson access has a separate short-lived session concept, it must be explicitly distinguished from persisted learning_sessions.

### Authenticated
- valid token and successful session insert → SAVED;
- invalid/expired token → do not silently downgrade to guest; return lesson with SAVE_FAILED_AUTH or an explicit re-auth state;
- database/network error → lesson remains visible with SAVE_FAILED_RETRYABLE;
- oversized lesson → preserve lesson response where possible, mark SAVE_FAILED_TOO_LARGE and avoid infinite retries;
- activity event failure after session save → persistence remains SAVED, event_status indicates retry/failed.

---

## 7. Frontend contract

The frontend must distinguish:
- lesson ready;
- lesson ready but not saved;
- lesson saved;
- guest lesson not persisted;
- save retry available;
- authentication refresh required.

A save failure must not erase the lesson already generated. The board and voice remain usable; the persistence notice is separate from the calculation verification notice.

The UI must not display a “saved” indicator before the API confirms session_id.

Retrying save should reuse the same request_id and should not regenerate the lesson or consume another AI generation.

---

## 8. Required tests

- authenticated session insert success returns SAVED and narrow session metadata;
- guest lesson returns NOT_REQUESTED_GUEST;
- session insert failure returns lesson plus SAVE_FAILED_RETRYABLE;
- invalid token does not silently become guest;
- activity event failure does not erase lesson or change SAVED status;
- session insert success + lost response + retry with same request_id returns the same session;
- same request_id with different student is isolated;
- new request_id creates a new session;
- oversized lesson returns SAVE_FAILED_TOO_LARGE without silent content truncation;
- Supabase response does not include duplicate lesson_content;
- API response contains release envelope and persistence status;
- provider/model details are absent from learner response;
- save retry does not rerun QuestionRouter, engines or AI generation.

---

## 9. Migration and rollout risks

- Adding request_id requires a migration, unique index and RLS review.
- Existing rows have no request_id; it must be nullable for legacy records or backfilled safely.
- PostgREST upsert conflict target must match the unique constraint.
- Return projection must be verified against the installed PostgREST version.
- Activity event retry requires a bounded retry policy; do not add an unbounded background queue.
- Persistence status must not leak whether another user's session exists.
- Guest and authenticated access paths must remain separate.

No migration should be created until the user approves implementation.

---

## 10. Audit limitations and next batch

This audit traced the current _create_lesson, _sb_request and Supabase migration path. It did not:
- change persistence semantics;
- add idempotency keys;
- create an RPC/outbox;
- modify RLS or grants;
- run Supabase integration tests;
- measure save latency/failure rates.

**Next batch:** audit exact session table columns, unique constraints, RLS policies and activity_events schema to determine the smallest safe idempotency migration and whether a narrow return projection is compatible. No code or database changes until owner approval.

**Current conclusion:** a completed lesson must not be lost because a secondary persistence/telemetry write failed. Session save needs idempotency and a narrow response; activity telemetry must not be a hard dependency for learner delivery.


### Canonical identity correction

Document 40 defines request_id as a server-generated correlation/evidence ID. It is not an idempotency key. The optional client idempotency_key is a separate value whose scope, TTL, guest behavior and duplicate-response semantics require owner approval. Any earlier reference in this document to request_id as the deduplication key is superseded.
