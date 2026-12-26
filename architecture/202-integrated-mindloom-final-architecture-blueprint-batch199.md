# MindLoom Integrated Final Architecture Blueprint

**Document ID:** MINDLOOM-ARCH-FINAL-202  
**Research batch:** 199  
**Plan version:** 8.43 draft target  
**Status:** IN_RESEARCH / DRAFT — integrated architecture reference; not approved for implementation  
**Code baseline:** main source tree at 56bb17cee4f6416a10aa33e1bd8664a921ac86aa  
**Supporting research:** architecture documents 166–201  
**Purpose:** Provide one coherent architecture across the 25 subject engines, capability contracts, providers, taxonomy, teaching, learner modeling, evidence, multimodal delivery, persistence, security, deployment, evaluation and release.

---

## 1. Architecture purpose and non-goals

MindLoom is a teacher-like, multimodal learning system. It should explain concepts step by step, show the reasoning on a clean teaching board, speak naturally, verify computational outputs independently, adapt to learner knowledge and preserve evidence/rights provenance.

The architecture must support:
- 25 sector-level, topic-independent subject engines;
- GlobalCore orchestration and shared capabilities;
- dynamic topic resolution from a separate versioned taxonomy;
- provider-neutral AI routing with strict budget and privacy policies;
- lesson generation as structured teaching beats, not a generic text dump;
- claim-level evidence, independent verification and channel-specific release;
- browser board/voice synchronization with word timestamps;
- explainable BKT skill acquisition plus FSRS memory scheduling;
- optional knowledge upload without making RAG mandatory;
- a measurable $0-first runtime profile.

Non-goals:
- no hardcoded topic/chapter handlers inside subject engines;
- no mandatory vector database or always-on embedding service;
- no arbitrary PDF/DOCX/OCR parsing on Render Free;
- no dummy implementations, fake test data presented as correctness evidence or fabricated oracle receipts;
- no automatic verified badge from LLM confidence or output shape;
- no promise of 10,000 simultaneous active AI/TTS requests on a single Render Free instance;
- no forced quiz, punitive hint delay or withholding a full explanation from the learner.

## 2. Core architectural principles

1. **One source of truth:** CapabilityContract drives catalogue, router, planner, validator and executor.
2. **Topic-independent engines:** topics are inputs and taxonomy data, never engine-specific code branches.
3. **Evidence before confidence:** capability execution, source citation and verification are distinct states.
4. **Fail closed:** unknown capability, missing validator, missing rights, oracle failure or resource budget failure cannot default to released/verified.
5. **Lazy and bounded:** optional libraries load only when needed; each capability has explicit input, dependency, resource and timeout policies.
6. **Pedagogy is structured:** each teaching beat has an objective, a reason, a written representation and a spoken explanation.
7. **Same revision everywhere:** board, voice, captions, save and export bind to one immutable lesson revision/content digest.
8. **Separate learning state:** BKT mastery and FSRS retrievability are different variables.
9. **User control:** practice/self-explanation is optional; direct explanation remains available.
10. **$0 honesty:** free quotas and single-instance compute are best-effort; capacity claims require measured evidence.
11. **Privacy by default:** no raw learner/source/audio data in logs; user ownership and rights are checked on every read/write.
12. **Evidence-backed completion:** every architecture claim has a test, oracle, source or explicit unresolved status.

## 3. Six-layer system architecture

```mermaid
flowchart TB
  L1["1. Learner Context & State"]
  L2["2. Curriculum & Concept Graph"]
  L3["3. Pedagogical Planner"]
  L4["4. Subject Intelligence & Tool Orchestration"]
  L5["5. Multimodal Teaching Runtime"]
  L6["6. Assessment, Memory & Adaptation"]
  GOV["Cross-cutting Governance: rights • evidence • safety • privacy • budgets • audit"]
  L1 <--> L2
  L1 --> L3
  L2 --> L3
  L3 --> L4
  L4 --> L3
  L3 --> L5
  L5 --> L6
  L6 --> L1
  GOV --- L1
  GOV --- L2
  GOV --- L3
  GOV --- L4
  GOV --- L5
  GOV --- L6
```

### Layer 1 — Learner Context & State
- learner level, language/locale, goals and accessibility preferences;
- concept-level BKT/FSRS state;
- prior lesson/assessment evidence;
- user-controlled personalization and privacy preferences.

### Layer 2 — Curriculum & Concept Graph
- 25-subject taxonomy: Subject → Domain → Topic → Subtopic → Concept → Learning Objective;
- curriculum mapping overlays by country/board/grade;
- prerequisite and cross-subject relationships;
- topic discovery candidates, not automatic canonical mutations.

### Layer 3 — Pedagogical Planner
- lesson objective and complexity;
- prior-knowledge activation when useful;
- worked examples, explanation, fading, analogy, practice and recap;
- optional self-explanation and misconception probes;
- adapt pacing/scaffolding from validated learner evidence.

### Layer 4 — Subject Intelligence & Tool Orchestration
- GlobalCore routes to one or more of the 25 subject engines;
- CapabilityContract describes exact inputs/outputs, dependencies, resource, rights and verification;
- shared tools (arithmetic, symbolic math, diagrams, graphing, OCR/document tools) remain global;
- all outputs pass validation and release policy.

### Layer 5 — Multimodal Teaching Runtime
- TeachingBeat objects contain say/write/draw/sequence and claim IDs;
- board is one clean workspace, not a set of generic cards;
- voice uses exact provider word boundaries where available;
- phrase/coarse fallback is visibly distinct from exact synchronization;
- captions, speed, pause, seek, accessible transcript and reduced motion.

### Layer 6 — Assessment, Memory & Adaptation
- assessment items are versioned and answer-key validated;
- LearningEvidenceEvent updates BKT only when scoring is trustworthy;
- FSRS schedules retrieval separately from skill acquisition;
- recommendations explain why a concept is due or ready;
- delayed retention and transfer are measured separately from engagement.

## 4. Subject engines and capability model

### 4.1 Canonical subject registry

The 25 subject IDs are:
1. accounting_finance
2. arts_design
3. astronomy
4. bangla
5. biology
6. business_management
7. chemistry
8. computer_science
9. economics
10. electronics
11. engineering
12. english
13. geography
14. health_sports_science
15. history
16. ict
17. law
18. mathematics
19. music
20. philosophy_ethics
21. physics
22. political_science
23. psychology
24. sociology_anthropology
25. statistics

Global general/science routes are global AI contexts, not additional subject engines.

### 4.2 Capability inventory

Current main inventory: 50 inherited subject-scoped capabilities (25 domain_query + 25 knowledge_search) plus 58 subject-specific capabilities = 108 effective subject-scoped declarations; with 3 shared callable registry capabilities this is 111 canonical capability identities. Historical quality-branch candidates: 19 assignments / 18 unique IDs. Four required target gaps:
- Mathematics: linear_algebra, numerical_ode, symbolic_calculus;
- Statistics: ordinary_least_squares.

The other 15 candidates remain visible until keep/defer/retire/replace decisions are signed. Full subject boundaries and capability IDs are in Document 198.

### 4.3 CapabilityContract

```text
CapabilityContract {
  capability_id, canonical_id, aliases,
  subject_id, version, lifecycle_state,
  input_schema, output_schema,
  dependency_profile, runtime_resource_class,
  rights_policy, risk_class, assurance_class,
  evidence_profile, verification_profile,
  timeout_policy, concurrency_policy,
  compatibility_policy, owner, contract_digest
}
```

Capability execution returns:
- execution_id;
- subject_id/capability_id/version;
- input/output digest;
- result/status;
- dependency/runtime profile;
- resource measurements;
- validation and verification receipt IDs;
- evidence references;
- failure category.

No handler self-issues a trusted verification receipt.

### 4.4 One canonical routing/validation flow

```mermaid
flowchart LR
  M["CapabilityContract manifest"]
  C["Capability catalogue"]
  Q["QuestionRouter allowed IDs + schemas"]
  P["TaskPlanner + manifest hash"]
  A["Execution admission"]
  G["GlobalCore / shared registry"]
  V["Output validator + independent oracle"]
  R["Released result / evidence receipt"]
  M --> C
  C --> Q
  C --> P
  Q --> P
  P --> A
  A --> G
  G --> V
  V --> R
```

Current drift must be removed before activation:
- QuestionRouter has a hardcoded subset and omits all 31 cross-discipline capabilities;
- EngineOutputValidator recognizes only 18 of 58 subject-specific IDs, leaving 40 without a validator policy;
- router and validator IDs disagree;
- structure-only needs_review can still have display_allowed=true;
- catalogue declarations and runtime GlobalCore instances are separate.

Target rule: a missing router or validator contract is blocked; all active IDs are generated from the same manifest.

## 5. Topic taxonomy and dynamic discovery

The taxonomy is an external versioned data layer. It contains:
- subject/domain/topic/subtopic/concept nodes;
- multilingual labels and aliases;
- definitions and learning objectives;
- prerequisite and cross-subject links;
- curriculum mappings as a separate overlay;
- source/provenance and taxonomy version.

Topic-to-capability mapping is a many-to-many external relation. Engines receive topic/concept IDs and descriptions as request inputs, but do not store topic lists or create topic-specific handlers.

Unknown topic flow:
1. normalize learner wording;
2. resolve subject candidates and aliases;
3. search canonical taxonomy;
4. create a provisional discovery candidate if unresolved;
5. pass the topic as an opaque input only if safe;
6. require review before canonical promotion.

Use lexical/alias search first; embeddings remain optional and budget-gated.

## 6. AI provider abstraction

### 6.1 Text provider layer

ProviderAdapter supports:
- text generation;
- structured generation with schema;
- streaming if available;
- health and usage;
- normalized errors and cancellation where supported.

ModelProfile records:
- provider/model/version;
- task capabilities;
- language and context limits;
- JSON schema/tool/streaming support;
- quota, cost, data retention and region;
- availability evidence and failure modes.

TaskPolicy chooses a compatible model for routing, lesson generation, assessment, claim extraction, entailment triage or translation. TTS has a separate SpeechProviderAdapter.

### 6.2 First implementation

Keep the current Groq model adapter first. Do not add providers simply for variety. Current three Groq models remain configured through a provider-neutral interface after migration.

Normalize:
- daily quota exhausted;
- minute token limit;
- rate limit;
- request rejected;
- provider timeout/5xx;
- truncated output;
- invalid structured output;
- rights denied.

Respect Retry-After with bounded backoff; use a circuit breaker and one total attempt budget across router/lesson/assessment. No synthetic lesson fallback.

### 6.3 Provider rights

Every external call checks the operation:
- EXTERNAL_MODEL_PROMPT;
- EMBEDDING;
- AUDIO_TTS;
- OCR/vision;
- CACHE/RETENTION.

A fallback provider requires a fresh rights check. A source allowed for internal retrieval is not automatically allowed for external prompting or TTS.

## 7. Runtime and $0 operating envelope

### 7.1 Separate compute and assurance

Compute:
- B0 scalar/light;
- B1 bounded input;
- B2 heavy dependency/large input;
- B3 long/untrusted parser/OCR/embedding/model work.

Assurance:
- A0 low-risk deterministic;
- A1 independent oracle/reference;
- A2 authoritative source + qualified review;
- A3 high-impact/regulated, blocked without approved review.

Assurance is orthogonal to CPU/RAM class.

### 7.2 Current deployment profiles

Observed repository configuration:
- Next.js 15 / React 19 frontend;
- FastAPI backend at api/index.py;
- Vercel config can route /api to a Python function with maxDuration 30 seconds;
- Render blueprint provides a separate Free Python web service;
- Supabase Auth/Postgres is used for sessions, progress and voice job rows;
- Groq is the text-generation provider;
- Edge-TTS/Piper are the synchronized voice paths; optional Gemini TTS has no word boundaries and may incur cloud charges.

**Canonical production recommendation:** Vercel frontend + Render API via NEXT_PUBLIC_API_BASE_URL, if Render remains the approved API host. Keep Vercel's FastAPI function as a separate preview/fallback profile, not a second uncoordinated production API. The API host must be explicit per environment.

### 7.3 Free-tier policy

Render Free is 0.1 CPU/512 MB, single instance, ephemeral storage and no separate free background worker. Therefore:
- B0: inline only after measurement;
- B1: small bounded input/low concurrency only after measurement;
- B2: deferred/offline until worker;
- B3: disabled until isolated worker;
- voice jobs are process-local BackgroundTasks, not a durable worker;
- arbitrary PDF/DOCX/OCR parsing is disabled;
- no 10,000 active AI/TTS concurrency claim.

Supabase RPC rate-limit counters are a useful $0 shared primitive, but create database dependency/contestion; measure and fail closed.

## 8. Optional knowledge upload and source ingestion

First safe scope, if approved:
- optional private TXT/Markdown only;
- strict UTF-8, size, line, control-character and content limits;
- private source ownership and explicit approval;
- keyword/Postgres FTS retrieval;
- no embeddings required.

PDF/DOCX/OCR remain deferred until a separate parser runtime provides:
- no network;
- bounded archive/decompression/page/object sizes;
- CPU/RAM/wall-time enforcement;
- non-root isolated execution;
- parser/version pinning and hostile-file tests.

Current RAGKnowledgeBase writes to local SQLite, which is not durable on Render Free. No production upload API/UI or Supabase Storage lifecycle exists. The two current PDF parsing paths must be reconciled before any parser implementation.

## 9. Evidence, claims and release

### 9.1 Claim pipeline

```mermaid
flowchart TD
  X["Capability result + source evidence"]
  C["Candidate claim extraction"]
  I["Server assigns claim IDs and digests"]
  E["Exact evidence span / oracle mapping"]
  V["Independent verification + rights check"]
  L["Lesson generation from permitted claim pack"]
  F["Final lesson claim audit"]
  R["Channel-specific release receipt"]
  B["Board / voice / save / export"]
  X --> C --> I --> E --> V --> L --> F --> R --> B
```

The final lesson is re-audited after generation. LLM extraction and NLI are triage only. The server assigns IDs; no LLM creates source IDs, oracle results, rights decisions or verified state.

### 9.2 Claim types

- calculation_result;
- source_derived_fact;
- definition_or_standard;
- statistical_result;
- historical/current fact;
- legal/health/engineering high-risk claim;
- structural feedback;
- illustrative example;
- analogy/metaphor;
- quotation;
- general explanation.

Each type has a different evidence and release policy. General explanations may be shown as unverified educational explanations; they do not receive verified badges.

### 9.3 LessonRevision sidecar

Target records:
- LessonRevision;
- LessonClaim;
- EvidenceItem and ClaimEvidenceLink;
- VerificationReceipt;
- RightsDecisionReceipt;
- LessonReleaseReceipt;
- LessonRevocationReceipt;
- LessonStepClaimMap.

Keep lesson_content compact and below the existing 262,144-byte limit. Store provenance separately.

## 10. Pedagogy and lesson schema

The lesson is a sequence of TeachingBeats, not an unstructured answer.

A TeachingBeat contains:
- step_id and beat_id;
- concept_ids and learning_objective_ids;
- claim_ids;
- say_text and write_text;
- draw/diagram references;
- write-to-speech alignment pairs;
- why/example/common_mistake;
- optional practice/self-explanation/misconception probe;
- voice segment and release references.

Teaching strategy:
1. orient the learner and explain why;
2. activate prior knowledge when useful;
3. teach one idea at a time;
4. show a worked example/analogy;
5. write and explain each important step;
6. address a common mistake;
7. summarize the transferable rule;
8. offer optional practice or self-explanation;
9. adapt next step from validated learner evidence.

The learner may ask for a complete explanation at any time. No forced quiz before topic progression.

## 11. Learner model: BKT + FSRS

Keep two state variables:
- BKT P(L): estimated skill acquisition/mastery probability;
- FSRS D/S/R: memory difficulty, stability and current retrievability.

Do not combine them into one percentage.

Only validated assessment items update learner state:
- MCQ answer keys require independent validation;
- numerical items use independent oracles;
- source facts use exact evidence;
- open response uses a validated rubric/human review where required.

LearnerConceptState stores concept ID, BKT parameters/version, FSRS state/version, independent/assisted evidence counts, due_at and explanation metadata.

Current defects to fix:
- raw accuracy is treated as mastery;
- one correct response can create 100% and next_topic;
- assessment constraints omit 12 subjects;
- no BKT/FSRS code or review schedule;
- LLM-generated answer keys lack validation receipts.

## 12. Board, voice and synchronization

Preserve the existing audio-clock timeline and real word-boundary work:
- Edge-TTS boundaries;
- Piper phoneme/sample alignment;
- UTF-16 source spans;
- pause/seek/speed/captions.

Add:
- TeachingBeat and stable IDs;
- lesson_revision/content digest;
- claim IDs and rights/release receipts;
- transform map for symbol-to-spoken-word expansion;
- explicit write-span ↔ speech-span mapping.

Alignment states:
- exact_word;
- mapped_phrase;
- phrase;
- segment;
- none.

If provider timestamps are missing, use phrase/segment fallback and label it coarse. Do not use estimated word timing as exact synchronization. TTS requires AUDIO_TTS permission. Voice is authenticated-only under the current product behavior; guest lessons remain text/board only.

## 13. Persistence, security and lifecycle

### 13.1 Separate records

- learning_sessions: learner progress/session;
- lesson_revisions: immutable lesson content revision metadata;
- claim/evidence/verification/release sidecars;
- voice_render_records and word/claim alignment;
- source documents and review events;
- learner concept state and evidence events.

Save Lesson persists an immutable revision/provenance graph. Save Progress updates session state only.

### 13.2 Atomic transitions

Use short Postgres RPC functions for:
- create_lesson_revision;
- finalize_lesson_release;
- attach_voice_render;
- save_session_progress;
- revoke_lesson_release;
- delete_lesson_data.

External LLM/TTS/parser work runs outside the transaction; a short idempotent transaction attaches the result.

### 13.3 Security invariants

- RLS owner isolation;
- service-role secrets server-only;
- clients cannot write verification/rights/release receipts;
- private Storage objects and short signed URLs;
- read-time revocation checks;
- no raw learner text/source/audio in logs;
- guest data remains ephemeral until explicit save;
- deletion propagates to sidecars/audio according to approved retention.

## 14. Observability and evaluation

Trace chain:
request_id → plan_id/manifest_hash → execution_id/capability_version → claim_id/evidence_item_id → verification_receipt_id/release_receipt_id → lesson_revision_id → voice_job_id/voice_render_id.

Metrics:
- request/provider latency and failure;
- capability execution and oracle outcomes;
- unsupported/verified/disputed claim counts;
- evidence/citation precision and recall;
- voice job latency and exact/partial/coarse alignment;
- transaction/RLS/revocation failures;
- CPU/RSS/input/output sizes and rate-limit contention.

Do not use user/lesson/claim IDs as metric labels. Keep logs privacy-safe and bounded.

Evaluation layers:
- 655 Python tests + browser E2E;
- all 58 capability execution tests;
- independent oracle matrix;
- all 25 subject lesson contexts in Bangla/English;
- claim/evidence gold set;
- native-speaker voice review;
- delayed retention and transfer study;
- isolated 100–10,000 concurrency tests with synthetic providers.

Current evidence: latest core CI passed 655 Python tests and 2 browser E2E tests; optional adapter smoke passed; the 215 live Groq prompt run generated only 54 lessons, with 447 rate-limit errors and no subject-engine execution/human review/learning gain. There are no load tests or dedicated distributed tracing/metrics implementation.

## 15. End-to-end request flow

```mermaid
sequenceDiagram
  participant U as Learner
  participant API as FastAPI API
  participant LM as Learner/Taxonomy Context
  participant R as Router/Planner
  participant G as GlobalCore
  participant V as Validator/Oracle
  participant E as Evidence/Release
  participant AI as AI Provider
  participant UI as Board/Voice
  participant DB as Supabase

  U->>API: LessonRequest
  API->>LM: Load learner + topic context
  LM-->>API: Context + taxonomy version
  API->>R: Route intent
  R-->>API: Plan + manifest hash
  API->>G: Execute admitted capabilities
  G-->>V: Typed result + version
  V-->>E: Validation/oracle receipt
  E-->>AI: Permitted claim/evidence pack
  AI-->>API: Candidate lesson
  API->>E: Final claim audit + release
  E-->>API: Released revision + receipts
  API->>DB: Atomic persist revision/sidecar
  API-->>U: Lesson + provenance
  U->>UI: Play/write/seek/captions
  UI->>API: Voice request bound to revision
  API->>DB: Check rights + create job
  API-->>UI: Audio + alignment metadata
```

## 16. Failure behavior

| Failure | Required behavior |
|---|---|
| Unknown capability/alias | Reject or resolve declared alias; never invent an ID |
| Missing validator policy | Block |
| Oracle mismatch | Do not mark verified; review or explain limitation |
| Provider quota/timeout | Bounded fallback or explicit provider_busy/generation_failed |
| Rights denied | Do not send source text to provider/TTS |
| B2/B3 on Render Free | deferred_worker_required |
| PDF/DOCX on current API | unsupported/deferred |
| No source evidence | general explanation marked unverified, or abstain |
| Contradictory/stale source | disputed/stale; no verified release |
| Voice alignment absent | phrase/segment coarse mode, no fake exact timestamps |
| Lesson content changed | new revision; invalidate voice/claim maps |
| Source revoked | block read immediately; invalidate audio/cache |
| Supabase transaction fails | rollback; do not claim saved |
| Guest lesson | ephemeral text/board; no account persistence |

## 17. Implementation roadmap after explicit approval

1. **Contract and duplicate cleanup:** freeze CapabilityContract, eliminate router/validator hardcoded lists, unify catalogue/runtime state.
2. **25-engine activation:** implement/repair active capabilities, resolve 19 candidates, build independent oracle tests and resource profiles.
3. **AI provider abstraction:** wrap Groq first, centralize routing/retry/budget/circuit breaker.
4. **Pedagogy and lesson schema:** add objective/concept/TeachingBeat/claim mapping and final lesson audit.
5. **Assessment integrity and learner model:** validate answer keys, fix 25-subject constraints, implement BKT then FSRS.
6. **Browser-native visual learning:** stable beat IDs, board reveal mapping and diagrams.
7. **Natural voice:** preserve Edge/Piper alignment, transform maps, claim-aware voice and native-speaker evaluation.
8. **Optional scientific libraries:** lazy adapters only where oracle/capability needs them.
9. **Optional knowledge upload:** TXT/Markdown first; PDF/DOCX only after parser isolation.
10. **Free-tier deployment and scaling:** measured B0/B1, bounded provider quotas, isolated load tests; no false 10k claim.
11. **Real learner evaluation:** delayed retention, transfer and educator-reviewed quality.

Each batch begins with source research, implements only the approved scope, runs independent tests, updates documentation and stops before merge/deploy unless explicitly authorized.

## 18. Architecture status

**IN_RESEARCH / DRAFT — not yet approved.**

This document integrates the current architecture decisions, but the following still require the final consistency audit and owner sign-off:
- active/candidate capability lifecycle decisions;
- exact canonical provider/runtime policy;
- taxonomy population and curriculum overlay;
- BKT/FSRS parameter and item-validation policy;
- final claim/release schema;
- optional upload and guest voice decisions;
- canonical API deployment profile;
- capacity/cost envelope;
- retention and deletion periods.

No code, API, database, migration, provider, model, dependency, worker, service, branch merge or deployment changed.

**Next:** Batch 200 — independent consistency audit across all architecture documents and current source tree; reconcile contradictions, stale statements and duplicated schemas before sign-off.
