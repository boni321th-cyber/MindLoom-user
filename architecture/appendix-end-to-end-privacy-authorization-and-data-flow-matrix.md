# End-to-End Privacy, Authorization & Data-Flow Matrix — 25 Subjects

**Document ID:** MINDLOOM-ARCH-APPX-PRIVACY  
**Research appendix:** E — supporting authorization and data-flow evidence  
**Status:** IN_RESEARCH / DRAFT — source audit and target security policy only  
**Source baseline:** main HEAD 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443; application source unchanged from 56bb17cee4f6416a10aa33e1bd8664a921ac86aa.

## 1. Executive finding

The same API authorization boundary is used for all 25 subject engines. Subject selection does not create a separate tenant or permission boundary. Current protections are strongest for Supabase-owned learner records and weakest for source knowledge, provider data processing, voice worker lifecycle and deletion.

Key findings:
- guest lesson generation is intentionally public and rate-limited by hashed client IP;
- authenticated lesson generation is rate-limited by user ID and saves session content;
- voice generation, voice job creation/polling, progress and assessment routes require authentication;
- assessment question answer keys are service-role only and the API filters by student owner;
- voice job polling filters job_id + user_id and the migration adds an auth.users FK with ON DELETE CASCADE;
- all 25 subject engines share the same GlobalCore and source retrieval path;
- SourceGroundedSubjectEngine in-memory passages have no owner/visibility field and retrieval is subject-based;
- RAGKnowledgeBase SQLite documents/chunks have no owner_id/user_id and retrieval is approved + subject-based;
- there is no production upload API/UI, but any programmatic ingestion into the shared store is globally retrievable by subject once approved;
- questions and lesson content are sent to Groq; assessment prompts include saved lesson JSON; Edge/Gemini voice providers may receive narration text;
- no complete provider data-rights, data-minimization or learner deletion workflow is present in the inspected source.

## 2. Endpoint authorization matrix

| Endpoint | Authentication | Rate limit | Data access/write | Current boundary |
|---|---|---|---|---|
| GET /api/health | Public | None | Health/config/library metadata | Do not expose secrets or private deployment details |
| GET /api/health/libraries | Public | None | Optional dependency readiness | Subject ID validation only |
| POST /api/lesson | Guest or authenticated | Guest IP hash; authenticated user ID | Routes question, calls AI, authenticated session save | Guest is intentionally allowed; request text sent to model provider |
| POST /api/lesson/voice | Authenticated | Voice user limits | TTS provider, returns audio/alignment | Account-only |
| POST /api/lesson/voice/jobs | Authenticated | Voice user limits | Creates job, process-local BackgroundTasks | DB job owner-bound, execution not durable |
| GET /api/lesson/voice/jobs/{id} | Authenticated | Voice user limits | Polls owner-filtered job | Checks job ID + user ID + expiry |
| GET /api/progress | Authenticated | No separate limit found | Reads own sessions/mastery/recommendations | Supabase owner/RLS path |
| POST /api/assessment/generate | Authenticated | Per-user cooldown/day | Reads own lesson, sends lesson excerpt to Groq, writes answer-key rows service-role | Correct answer is not returned to client; answer key not independently validated |
| POST /api/assessment/submit | Authenticated | Assessment limit applied at generation path; no separate submit limit found | Reads owner question, calls service-role grading RPC, writes activity event | Unique question_id attempt prevents duplicate row, but concurrent retry semantics need hardening |
| GET /api/admin/overview | Authenticated/admin | No specific limit found | Reads admin/platform records | Admin authorization must be separately tested |

The current API has no learner-facing data export/delete route in the inspected route list.

## 3. Subject engine authorization matrix

All 25 subjects use the same request boundary; subject is not an authorization scope.

| Subject | Engine | Guest lesson | Authenticated lesson | Capability tool | Source retrieval |
|---|---|---|---|---|---|
| Accounting & Finance | accounting_finance | Allowed | Allowed | Same orchestrator | Shared subject scope |
| Arts & Design | arts_design | Allowed | Allowed | Same orchestrator | Shared subject scope |
| Astronomy | astronomy | Allowed | Allowed | Same orchestrator | Shared subject scope |
| Bangla | bangla | Allowed | Allowed | Same orchestrator | Shared subject scope |
| Biology | biology | Allowed | Allowed | Same orchestrator | Shared subject scope |
| Business Management | business_management | Allowed | Allowed | Same orchestrator | Shared subject scope |
| Chemistry | chemistry | Allowed | Allowed | Same orchestrator | Shared subject scope |
| Computer Science | computer_science | Allowed | Allowed | Same orchestrator | Shared subject scope |
| Economics | economics | Allowed | Allowed | Same orchestrator | Shared subject scope |
| Electronics | electronics | Allowed | Allowed | Same orchestrator | Shared subject scope |
| Engineering | engineering | Allowed | Allowed | Same orchestrator | Shared subject scope |
| English | english | Allowed | Allowed | Same orchestrator | Shared subject scope |
| Geography | geography | Allowed | Allowed | Same orchestrator | Shared subject scope |
| Health & Sports Science | health_sports_science | Allowed | Allowed | Same orchestrator | Shared subject scope |
| History | history | Allowed | Allowed | Same orchestrator | Shared subject scope |
| ICT | ict | Allowed | Allowed | Same orchestrator | Shared subject scope |
| Law | law | Allowed | Allowed | Same orchestrator | Shared subject scope |
| Mathematics | mathematics | Allowed | Allowed | Same orchestrator | Shared subject scope |
| Music | music | Allowed | Allowed | Same orchestrator | Shared subject scope |
| Philosophy & Ethics | philosophy_ethics | Allowed | Allowed | Same orchestrator | Shared subject scope |
| Physics | physics | Allowed | Allowed | Same orchestrator | Shared subject scope |
| Political Science | political_science | Allowed | Allowed | Same orchestrator | Shared subject scope |
| Psychology | psychology | Allowed | Allowed | Same orchestrator | Shared subject scope |
| Sociology & Anthropology | sociology_anthropology | Allowed | Allowed | Same orchestrator | Shared subject scope |
| Statistics | statistics | Allowed | Allowed | Same orchestrator | Shared subject scope |

This matrix describes current route access, not whether every capability is end-to-end executable or independently verified.

## 4. Data-flow diagram

```mermaid
flowchart TD
  U["Learner / Guest"]
  API["FastAPI API"]
  AUTH["Auth + owner resolution"]
  RL["Shared Supabase rate-limit RPC"]
  ROUTE["QuestionRouter / TaskPlanner"]
  CORE["GlobalCore: 25 subject engines"]
  SRC["SourceGroundedSubjectEngine memory"]
  RAG["Shared SQLite RAG store"]
  AI["Groq lesson/assessment provider"]
  LESSON["Lesson response"]
  DB["Supabase learning_sessions"]
  VOICE["VoiceEngine"]
  TTS["Edge / Piper / Gemini TTS"]
  JOB["Supabase voice job row"]
  U --> API
  API --> AUTH
  AUTH --> RL
  RL --> ROUTE
  ROUTE --> CORE
  CORE --> SRC
  SRC --> RAG
  CORE --> AI
  AI --> LESSON
  LESSON --> DB
  LESSON --> VOICE
  VOICE --> TTS
  TTS --> JOB
  JOB --> U
```

Privacy boundaries:
- guest lesson does not persist session data, but question text still reaches the configured text provider;
- authenticated lesson persists lesson_content under user ownership;
- source retrieval currently filters subject/approval, not user ownership;
- assessment generation sends a serialized excerpt of saved lesson_content to the text provider;
- voice provider may receive lesson narration text; local Piper and external Edge/Gemini have different data-flow/retention implications;
- voice job result stores audio bytes as base64 JSONB for a short expiry window.

## 5. Cross-user isolation findings

### 5.1 Supabase learner records
Positive:
- owner RLS exists for learning_sessions and student_profiles;
- assessment_questions is service-role only;
- voice job owner is attached to auth.users and polling filters owner.

Required proof:
- every new table must have RLS enabled and explicit policies;
- owner_id must be derived from auth.uid() or verified server identity, never accepted from client payload;
- service-role operations must apply owner filters explicitly even though they bypass RLS;
- cross-user negative tests must run for GET, PATCH, POST, RPC and signed-object access.

### 5.2 Source knowledge
Critical:
- SourceGroundedSubjectEngine stores passages in per-subject in-memory dictionaries shared by the GlobalCore singleton;
- the passage record has no user/tenant owner;
- RAGKnowledgeBase SQLite schema has no owner/tenant column;
- retrieval is by approved status and subject/general;
- review_document accepts a caller-provided reviewer string and does not itself verify authorization;
- no production upload API/UI exists today.

Before exposing uploads:
- define visibility: private_user, teacher_class, institution, public_curriculum, platform_curated;
- bind private_user to immutable owner_id;
- class/institution scope requires membership/role authorization;
- public/platform scope requires trusted moderation and rights provenance;
- retrieval must filter by owner + visibility + subject + approved status;
- no private document may become global merely because one reviewer approves it.

### 5.3 Provider boundaries
- lesson questions, lesson prompts and engine context are sent to Groq;
- assessment generation sends lesson JSON excerpt to Groq;
- Edge TTS and Gemini TTS can send narration text to external services;
- no per-field PII minimization/redaction or explicit provider rights receipt was found;
- provider fallback must re-check data rights before sending content to a different service.

Policy:
- minimize prompts to required fields;
- never send access tokens, user IDs, private source credentials or unrelated learner profile data;
- distinguish source retrieval permission from external_model_prompt permission and audio_tts permission;
- user-facing privacy notice must describe external providers and retention limits;
- keep raw prompts/audio out of logs.

## 6. RLS and service-role threat model

| Asset | Threat | Current mitigation | Remaining requirement |
|---|---|---|---|
| learning_sessions | Cross-user read/write | RLS owner checks; column grants | Verify every policy and deletion cascade |
| lesson_content | Client-supplied forged content | Owner-only insert; 256KiB DB limit | Provenance/author type and server-generated release state |
| assessment_questions | Answer-key disclosure | RLS, service-role-only grants | Ensure no admin/debug route leaks correct_option |
| assessment_attempts/mastery | Forged mastery update | service-role RPC | Validate item receipt and subject registry |
| voice_generation_jobs | Job ID enumeration | owner-filtered polling; UUID | Keep owner filter; add transition/lease constraints |
| service-role key | Privilege escalation | server-side environment variable | Secret rotation, least privilege, no client build exposure |
| RAG SQLite | Cross-user evidence disclosure | No learner upload API/UI | Owner/visibility scope before exposure |
| provider requests | External disclosure | Limited diagnostics redaction | Rights/consent/data-minimization policy |
| local cache | Stale private audio/source remains | /tmp/ephemeral by default | Cache TTL, per-owner access and deletion |

## 7. Required negative authorization tests

1. User A cannot read User B learning_session by ID.
2. User A cannot update User B session status or content.
3. Guest cannot read any saved lesson, progress or assessment record.
4. User A cannot retrieve User B assessment question or answer key.
5. User A cannot submit User B question.
6. User A cannot poll User B voice job, including expired/stale job IDs.
7. Client cannot set voice job owner_id to another user.
8. Client cannot write mastery, error patterns, recommendations or answer keys.
9. Service-role code cannot update a job after owner mismatch.
10. Private RAG source from User A is never returned to User B or a guest.
11. Class/institution source is not retrievable after membership revocation.
12. Revoked source is not retrievable through cached or newly created lesson context.
13. Account deletion removes owned source, chunks, voice objects/jobs and learning records.
14. External provider call is denied when rights/consent policy denies the operation.
15. User-provided lesson_content is not labelled as verified platform-generated content.

## 8. Retention and deletion requirements

- Define retention separately for lessons, activity events, assessments, mastery, voice, logs and uploaded sources.
- Implement export and delete endpoints with owner authorization and idempotent job tracking.
- Cascade delete derived claim/evidence/voice/cache records.
- Add scheduled cleanup for expired assessment questions and voice jobs.
- Ensure deletion also invalidates signed URLs and retrieval caches.
- For local SQLite on ephemeral storage, do not call it durable; if sources are user-owned, move to private durable storage with owner metadata and delete semantics.
- Document provider-side retention limits; MindLoom cannot promise deletion from an external provider without verified provider controls.

## 9. Status

**IN_RESEARCH / DRAFT.** This is a source-level endpoint/RLS/data-flow audit. No production access test, cross-user test or deletion test was run.

No source code, test, dependency, database, migration, policy, storage bucket, worker, merge or deployment changed.

**Use:** Supports the existing Batch 209–210 security audit and output-provenance work; it is not a separately numbered batch.
