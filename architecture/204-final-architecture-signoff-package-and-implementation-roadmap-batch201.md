# Final Architecture Sign-Off Package & Implementation Roadmap

**Document ID:** MINDLOOM-ARCH-SIGNOFF-204  
**Research batch:** 201  
**Candidate architecture version:** MindLoom Architecture 1.0 (proposed)  
**Master plan version:** 8.45 draft  
**Status:** SUPERSEDED — NOT READY FOR OWNER APPROVAL; later audits identified material blockers  
**Research branch:** docs/mindloom-architecture-plan  
**Code baseline:** main source tree at 56bb17cee4f6416a10aa33e1bd8664a921ac86aa  
**Primary reference:** Document 202 — Integrated MindLoom Final Architecture Blueprint  
**Audit reference:** Document 203 — Independent Architecture Consistency Audit & Correction Ledger

## 1. Sign-off decision

This was the earlier sign-off proposal. Later audits in Batches 208–211 found critical issues not represented in this package. It is retained as historical planning context, but must not be used as the current approval request.

The correct status is:

**SUPERSEDED — NOT READY FOR OWNER APPROVAL.** Re-issue a new sign-off package only after the current blockers and identity/routeability findings are reconciled.

The architecture package contains:
- 25 topic-independent subject engines;
- 50 inherited + 58 subject-specific = 108 effective subject-scoped declarations;
- 3 shared callable registry handlers; 111 canonical capability identities total;
- 19 historical subject-to-capability assignments / 18 unique candidate IDs;
- four required priority capability gaps;
- one canonical capability contract and routing/validation source;
- external taxonomy and dynamic topic discovery;
- provider-neutral AI abstraction with Groq as the first adapter;
- B0–B3 compute classes and A0–A3 assurance classes;
- teacher-style structured lessons and multimodal board/voice;
- claim/evidence/rights/release lifecycle;
- explainable BKT + FSRS learner model;
- optional safe knowledge upload;
- guest/auth/persistence/security/revocation;
- observability, testing and load gates;
- a phased implementation roadmap.

## 2. Recommended decisions for approval

The following defaults are recommended because they fit the documented code evidence, the $0-first constraint and the product requirements.

| Decision | Recommended default | Why |
|---|---|---|
| Subject engines | Keep all 25 sector-level engines | Preserves broad subject coverage without topic-specific engines |
| Active capabilities | Keep the current 58 active-main IDs unchanged until migration is approved | Avoids breaking existing callers |
| Historical candidates | Keep 19 assignments/18 unique IDs visible; do not auto-activate | Prevents fake breadth and preserves audit history |
| Priority gaps | Keep Math linear_algebra, numerical_ode, symbolic_calculus and Statistics ordinary_least_squares as required backlog | Matches the documented priority and correctness needs |
| Topic taxonomy | External versioned Subject→Domain→Topic→Subtopic→Concept→Learning Objective graph | Keeps engines topic-independent |
| Topic discovery | Create provisional candidates; require review before canonical promotion | Prevents hallucinated/duplicate canonical topics |
| Capability contracts | One CapabilityContract source generates catalogue, router, planner and validator | Removes duplicated hardcoded lists and drift |
| AI provider | Provider-neutral adapter/policy; Groq first and only current text provider until alternatives pass review | Avoids unnecessary dependencies and provider duplication |
| Runtime | B0/B1 inline only after measurement; B2/B3 deferred until isolated worker exists | Fits Render Free limitations |
| Assurance | A0–A3 overlay separate from compute class | Separates cost from trust/risk |
| Knowledge upload | Optional TXT/Markdown first; PDF/DOCX/OCR disabled until parser isolation | Keeps upload simple and safe on $0 |
| RAG | Optional, not mandatory for ordinary teaching | Avoids overengineering and unsupported citations |
| Lesson release | Immutable revision + claim/evidence/rights/release sidecars | Enables audit and revocation |
| Board/voice | Same lesson revision/digest; exact alignment only with exact mapping; otherwise labelled coarse | Prevents false synchronization claims |
| Guest behavior | Guest text/board remains ephemeral; voice remains authenticated-only | Preserves current access and abuse boundary |
| Learner model | BKT skill acquisition + FSRS memory retention as separate explainable state | Separates learning from forgetting/review scheduling |
| Assessment | No mastery update until answer key/rubric validation receipt exists | Prevents incorrect LLM answer keys corrupting mastery |
| Deployment | Vercel frontend + Render API through NEXT_PUBLIC_API_BASE_URL; Vercel FastAPI function separate preview/fallback | Selects one canonical API host per environment |
| Scale | Do not promise 10k active AI/TTS on Render Free; test 100–10k only in approved isolated scalable staging | Avoids unsupported capacity claims |
| Implementation control | One researched batch at a time; no dummy implementation; no merge/deploy without explicit approval | Preserves quality and safety |

## 3. Owner decisions that require explicit approval

No additional technical research is required to present these choices. The owner must approve or change the recommended defaults:

1. **Scope:** keep all 25 engines and the 58 active-main capabilities, while keeping 19 historical assignments/18 unique IDs as candidates.
2. **P0 backlog:** retain the four priority gaps (three Mathematics, one Statistics) as required targets.
3. **Taxonomy:** approve an external versioned taxonomy and provisional-only dynamic discovery.
4. **Provider/runtime:** approve Groq-first provider abstraction and B0/B1-only inline execution on current Render Free.
5. **Knowledge upload:** approve optional TXT/Markdown first and defer PDF/DOCX/OCR.
6. **Voice/guest:** keep guest lessons text-only and require authenticated sessions for TTS.
7. **Learner model:** approve BKT + FSRS as separate, explainable learner-state dimensions.
8. **Deployment:** approve Vercel frontend + Render API as the canonical production profile.
9. **Capacity:** accept that 10,000 active AI/TTS requests requires a different funded/isolated topology; it is not a Render Free target.
10. **Implementation gate:** do not start source changes until the architecture defaults are approved.

## 4. Implementation roadmap after approval

The order below respects dependencies and avoids implementing downstream UI before the engine/evidence contracts are stable.

### Phase 0 — Architecture freeze and source baseline
- tag the approved architecture version;
- record current main commit and dependency lock;
- establish branch protection and implementation branch;
- capture current test baseline and open risk list.

Exit: approved architecture, reproducible source baseline, no unresolved contract contradiction.

### Phase 1 — Canonical contracts and duplicate cleanup
- finalize CapabilityContract and version/digest semantics;
- consolidate router/planner/validator/executor policy;
- remove duplicated or dead capability lists;
- make unknown/missing validator policy fail closed;
- preserve compatibility aliases and migration mapping.

Exit: all 58 active IDs appear consistently in manifest/router/planner/validator or have explicit blocked/deferred state.

### Phase 2 — Real 25-engine capability activation
- implement/repair real handlers only where evidence shows gaps;
- resolve the 19 historical assignments;
- implement four P0 targets in dependency order;
- add independent oracle/property/reference tests;
- measure input limits, CPU/RSS, dependency readiness and runtime.

Exit: every active capability has real execution evidence, validation policy and resource profile; no dummy implementations.

### Phase 3 — AI provider abstraction and runtime admission
- wrap Groq in ProviderAdapter;
- centralize QuestionRouter, lesson and assessment calls;
- add Retry-After, bounded retries, circuit breaker and budget;
- implement B0/B1 admission and explicit B2/B3 deferral.

Exit: provider calls are policy-controlled, budgeted and observable; existing lesson behavior remains regression-tested.

### Phase 4 — Lesson, claim and evidence release
- freeze TeachingBeat and claim schemas;
- add server-assigned claim IDs and final lesson audit;
- add evidence/oracle/rights receipts;
- separate general unverified explanation from verified claims;
- atomically persist lesson revision and sidecar.

Exit: no released lesson claim is falsely labelled verified; provenance is tied to immutable revision digest.

### Phase 5 — Browser-native visual learning and voice
- stable beat/step/claim IDs;
- exact write-to-speech transformation maps;
- preserve Edge/Piper word alignment;
- label approximate fallbacks coarse;
- add Bangla prosody/native-speaker evaluation;
- maintain accessible captions, speed, pause and seek.

Exit: board and voice are synchronized to the same released revision, with no false exactness.

### Phase 6 — Assessment integrity and learner modeling
- validate answer keys/rubrics before scoring;
- align assessment persistence with all 25 subjects;
- replace raw accuracy with BKT baseline;
- add FSRS scheduler as separate memory state;
- implement optional hints, self-explanation and transfer tasks;
- add learner controls, explainability and deletion.

Exit: no one-question 100% mastery; recommendations cite validated evidence and model version.

### Phase 7 — Optional knowledge upload
- private TXT/Markdown upload;
- bounded decode and extraction;
- source ownership/approval and FTS;
- claim evidence integration;
- defer PDF/DOCX/OCR until isolated parser worker.

Exit: upload remains optional, safe and owner-scoped; no untrusted source reaches an external provider without rights.

### Phase 8 — Free-tier production hardening
- configure canonical Vercel→Render API path;
- test Supabase rate-limit contention/fail-closed behavior;
- instrument structured logs and bounded metrics;
- run low-concurrency real-provider smoke tests;
- run synthetic-provider load tests in isolated staging;
- publish measured capacity envelope and rollback runbook.

Exit: measured, reproducible operating envelope; no unsupported 10k claim.

### Phase 9 — Real learner evaluation
- educator/native-speaker review;
- validated pre/post and delayed-retention tests;
- near/far transfer tasks;
- BKT/FSRS calibration;
- fairness checks across 25 subjects and Bangla/English.

Exit: learning effectiveness claims supported by evaluation, not only activity metrics.

## 5. Release acceptance gates

A release cannot claim “production-ready” until:
- all 25 subjects have routing and lesson coverage;
- all 58 active capabilities have contract and validator parity;
- P0 capability backlog is implemented or visibly blocked;
- independent oracle coverage is published;
- no LLM-only answer key updates mastery;
- claim/evidence/rights checks pass;
- guest/auth and RLS isolation pass;
- source/rights revocation blocks reads immediately;
- board/voice binds to the same revision digest;
- exact alignment is not claimed for approximate fallback;
- provider retry/budget/circuit behavior passes;
- B2/B3 are not run in-process on Render Free;
- load tests run only in isolated staging;
- rollback and data deletion are verified.

## 6. Risk register

| Risk | Severity | Current evidence | Required mitigation |
|---|---|---|---|
| Router/validator drift | Critical | 58 manifest vs incomplete hardcoded lists | Single contract source |
| Unsupported correctness claims | Critical | 108 declarations are declaration_only; 58 independent oracle proofs absent | Oracle matrix and release policy |
| Provider quota exhaustion | High | 447 rate-limit errors in 215-case run | Budget, bounded retry, circuit breaker |
| Assessment answer-key error | Critical | LLM answer key has no independent receipt | Item validation before scoring |
| False mastery | Critical | One correct response can yield 100%/next_topic | BKT evidence and calibrated gates |
| Subject assessment exclusion | High | 12 subjects absent from constraints | Canonical 25-subject registry |
| Voice false precision | High | Approximate frontend timing for unmatched words | Exact mapping and coarse labels |
| Non-durable voice jobs | High | FastAPI BackgroundTasks process-local | Explicit ephemeral mode or approved worker |
| Unsafe document parsing | Critical | No parser isolation; missing base parser deps | TXT/MD first; PDF/DOCX deferred |
| Ephemeral RAG storage | High | Local SQLite on Render Free | Private durable source storage if approved |
| Free-tier capacity overclaim | Critical | 0.1 CPU/512 MB single instance | Isolated load tests and honest SLO |
| Taxonomy hallucination/duplication | Medium | Dynamic discovery not yet implemented | Provisional candidates and review |
| Learner privacy | High | BKT/FSRS state is personal learning data | RLS, consent, retention and deletion |

## 7. Required project rules during implementation

- Research the exact code path before every change.
- Work one batch at a time and complete its tests before moving on.
- No dummy code, placeholder handlers, fake data or fake passing tests.
- Topics are runtime inputs; never hardcode topic/chapter handlers inside engines.
- Do not introduce unnecessary libraries or paid services.
- Lazy-load optional dependencies only when the capability requires them.
- Keep all 25 subjects in the coverage matrix.
- Verify correctness with independent oracles, not only successful execution.
- Update architecture docs and README after every completed implementation batch.
- No merge or deployment without explicit authorization.

## 8. Final sign-off status

<badge color="warning">SUPERSEDED — NOT READY FOR OWNER APPROVAL</badge>

The architecture research package is assembled and internally corrected. It is not yet marked ARCHITECTURE_COMPLETE because the owner decisions in Section 3 have not been approved.

After approval:
- freeze Architecture 1.0;
- begin Phase 0/Phase 1 only;
- keep later phases gated by evidence and test results;
- do not start broad parallel implementation.

No code, test, database, API, provider, model, dependency, worker, service, merge or deployment changed.

**Next action:** owner approval of the recommended defaults in Section 2, or a targeted correction to any decision before architecture freeze.


## Supersession notice — later source audits

This Batch 201 approval package is superseded by later findings:
- 111 canonical capability identities, not only 58 subject-specific declarations;
- explicit subject selection in the API forces domain_query, bypassing custom subject capabilities;
- 11 subject engines are absent from the current learner picker;
- 12 subject IDs are absent from lesson/assessment persistence constraints;
- frontend does not surface engine/assurance status;
- no complete lesson claim/provenance/release chain exists.

Use the current Master Plan and Batches 208–211 documents before any owner approval. No implementation is authorized.
