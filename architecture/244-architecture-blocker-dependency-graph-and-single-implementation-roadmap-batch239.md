# Architecture Blocker Dependency Graph & Single Sequenced Implementation Roadmap

**Document ID:** MINDLOOM-ARCH-ROADMAP-244  
**Research batch:** 239  
**Status:** IN_RESEARCH / DRAFT — dependency consolidation only  
**Source baseline:** main HEAD 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Parents:** Documents 228, 236, 237, 239–243.

## 1. Executive decision

The architecture no longer needs another redesign. The remaining work is a dependency-ordered closure and implementation sequence.

The critical order is:
1. owner decisions;
2. report-only CCM and evidence integrity;
3. strict ingress/auth/provider admission;
4. canonical capability/subject identity and schema contracts;
5. router/planner/orchestrator/validator parity;
6. database subject compatibility and learner evidence persistence;
7. pilot correctness/resource proof;
8. learner-facing assurance release state;
9. assessment item verification and calibrated mastery;
10. reviewed skill graph;
11. optional knowledge ingestion/rights/parser isolation;
12. voice/board and learner-outcome validation;
13. deployment/load/release approval.

Do not start later phases while their prerequisites are unresolved. B2/B3 capabilities remain deferred if no isolated worker is available.

## 2. Dependency graph

```text
OWNER APPROVAL (D-01..D-14)
          |
          v
PR0 REPORT-ONLY CCM + IMPORT GUARD + JCS
          |
          v
PR1 CANONICAL SUBJECT/CAPABILITY CONTRACTS
          |
          +----------------------+
          |                      |
          v                      v
PR2 STRICT INGRESS          PR3 SUBJECT DB COMPATIBILITY
(body cap, strict JSON,     (live DB/RLS audit, migration
pre-auth IP admission,      rehearsal, 12 missing subjects)
provider budget)
          |                      |
          +-----------+----------+
                      |
                      v
PR4 ROUTER/PLANNER/ORCHESTRATOR/VALIDATOR PARITY
(explicit-subject preservation, alias normalization,
58 disposition states, integrated end-to-end tests)
                      |
                      v
PR5 PILOT CAPABILITIES + ORACLE + RESOURCE ADMISSION
(Physics linear_kinematics -> ICT base_conversion)
                      |
                      v
PR6 LESSON CLAIM/EXECUTION ASSURANCE ENVELOPE + FRONTEND
                      |
             +--------+---------+
             |                  |
             v                  v
PR7 ASSESSMENT INTEGRITY   PR8 SKILL/CONCEPT GRAPH
(answer key validation,    (25 subject frameworks,
evidence mapping, BKT)     prerequisites, versioning)
             |                  |
             +--------+---------+
                      |
                      v
PR9 RAG/KNOWLEDGE LIFECYCLE + RIGHTS + PARSER ISOLATION
                      |
                      v
PR10 VOICE/BOARD SYNC + PROVIDER/TTS BUDGET
                      |
                      v
PR11 LEARNER OUTCOME STUDY + LOAD/SECURITY/MIGRATION TEST
                      |
                      v
SEPARATE MERGE APPROVAL -> SEPARATE DEPLOYMENT APPROVAL
```

PR2 and PR3 can be developed in parallel after PR1's canonical subject/request boundary is fixed, but neither can be released until both are complete. PR7 and PR8 are related but separate: assessment item validity precedes calibrated mastery; a skill graph is required for stable skill mapping.

## 3. Owner decisions and dependencies

| Decision | Blocks | Required before |
|---|---|---|
| D-01 canonical schema source | PR0/PR1 | CCM and typed contracts |
| D-02 knowledge_search/domain_query alias | PR1/PR4 | canonical retrieval identity |
| D-03 scope-qualified capability IDs | PR0/PR1/PR4 | planner/validator parity |
| D-04 exact SubjectRegistry | PR1/PR3/PR4 | subject alias and DB parity |
| D-05 JSON Schema/OpenAPI dialects | PR1/PR2 | schema projection and API validation |
| D-06 JCS digest | PR0/PR1 | report/plan/receipt integrity |
| D-07 strict raw JSON boundary | PR2 | public API hardening |
| D-08 explicit subject behavior | PR4 | learner-facing route compatibility |
| D-09 per-capability route disposition | PR4/PR5 | safe LLM vs structured input |
| D-10 generated validator policy | PR4/PR6 | result release |
| D-11 runtime admission/target host | PR2/PR5/PR9/PR10 | provider/resource budgets |
| D-12 pilot order | PR5 | first canary |
| D-13 rollout/rollback | PR4–PR11 | release sequence |
| D-14 merge/deploy separation | all final releases | integration/release authority |

No decision is currently approved. D-11 must include the exact authoritative API host profile (Vercel or Render) before any production capacity claim. The repository defines both deployment options, but neither matching MindLoom service was visible in the connected accounts.

## 4. Phase-by-phase work packages

### PR0 — Report-only CCM
Prerequisites: D-01, D-03, D-04, D-06.
Deliverables:
- 25 manifest inventory;
- 19 subject aliases;
- 111 raw registration rows;
- router/validator snapshots;
- 55 direct test references and three missing direct cases;
- import guard, no-handler proof, JCS digest.
Acceptance: clean subprocess, deterministic report, no side effects, no fabricated test pass.
No runtime behavior changes.

### PR1 — Canonical contract and identity
Prerequisites: PR0 evidence and D-01..D-06.
Deliverables:
- canonical subject registry;
- scope-qualified capability IDs;
- retrieval alias metadata;
- Pydantic v2 input/output model references;
- JSON Schema 2020-12 and OpenAPI 3.1 projection;
- schema/contract/policy digest.
Acceptance: all 25 manifests resolve; no alias collision; legacy IDs remain mapped; no handler behavior change.

### PR2 — API ingress and admission
Prerequisites: PR1 request/subject contract; D-07, D-11.
Deliverables:
- 192 KiB proposed raw JSON cap validated against worst-case Unicode;
- duplicate-key/non-finite/invalid Unicode rejection;
- Content-Type policy and strict extra-field validation;
- pre-auth IP admission before Supabase Auth;
- existing post-auth per-user limits retained;
- production rate_limit_mode=enforce guard;
- global provider token/request/concurrency budget and bounded retries/circuit breaker.
Acceptance: body limit before parsing, invalid auth throttled, no provider call on invalid input, shared budgets work across all API instances.

### PR3 — Subject persistence compatibility
Prerequisites: PR1 SubjectRegistry; D-04, D-11.
Deliverables:
- read-only live Supabase migration/constraint/RLS/row audit;
- staging rehearsal;
- versioned migration for all six subject-constrained tables;
- 25-subject insert/read/update tests;
- guest no-persistence preserved.
Acceptance: all 25 canonical IDs accepted where appropriate; unsupported values rejected; no row loss; RLS and rollback pass.
Do not run against production until separately approved.

### PR4 — End-to-end capability route parity
Prerequisites: PR1, PR2, PR3; D-02, D-03, D-08, D-09, D-10.
Deliverables:
- canonical resolver and alias handling;
- generated router and validator policy;
- preserve grounded same-subject direct capability;
- reject cross-subject ownership;
- structured-input/clarification dispositions for all 58;
- integrated router→planner→orchestrator→validator tests.
Acceptance: every active capability has explicit disposition and validation profile; no hidden permissive fallback; alias executes once.

### PR5 — Two pilot capability canaries
Prerequisites: PR4; D-11, D-12, D-13.
Order:
1. Physics linear_kinematics;
2. ICT base_conversion.
Deliverables:
- typed schemas;
- independent oracle known-answer/boundary tests;
- measured cold/warm CPU/RSS/wall/output sizes;
- concurrency 1/2/5/10;
- timeout and failure injection;
- per-capability kill switch and rollback.
Acceptance: only measured B0/B1 profile; oracle passes; no resource overflow; no provider/model fallback can fabricate a verified result.

### PR6 — Lesson assurance and frontend release state
Prerequisites: PR1 and PR4.
Deliverables:
- lesson execution receipt and claim-level evidence envelope;
- distinction between lesson_generated and execution_verified;
- needs_review/unverified/blocked status retained in API response;
- frontend renders assurance state and source/evidence links;
- voice alignment state remains separate.
Acceptance: execution failure cannot be presented as verified computation; AI lesson generation success does not erase tool failure.

### PR7 — Assessment integrity and learner model
Prerequisites: PR3, PR6; verified skill map from PR8 before calibrated mastery.
Deliverables:
- versioned assessment item;
- lesson-step/source/oracle evidence refs;
- V0–V3 answer-key verification;
- item ambiguity/distractor checks;
- immutable attempt observations;
- raw accuracy label separated from calibrated mastery;
- BKT pilot only after skill/item calibration.
Acceptance: unverified answer key never updates mastery; one answer never creates 0/100 mastery claim; diagnostic remains provisional.

### PR8 — 25-subject skill/concept graph
Prerequisites: SubjectRegistry and owner-approved curriculum sources.
Deliverables:
- stable concept/skill/objective IDs;
- external versioned graph;
- prerequisite DAG validation;
- multilingual labels and reviewed Bangla/English equivalence;
- cross-subject mappings;
- per-subject assessment blueprints and reviewers.
Acceptance: all 25 frameworks have owner/review plan; no invented curriculum; no topics in engine code.

### PR9 — Knowledge/RAG lifecycle and parser safety
Prerequisites: PR1, PR2, PR3, PR6.
Deliverables:
- optional knowledge upload boundary;
- rights/source approval;
- durable shared storage decision;
- claim-to-source provenance;
- untrusted document validation and isolated parser;
- B2/B3 worker only if actual worker exists.
Acceptance: no arbitrary PDF/DOCX/OCR in current in-process free API; no source-backed claim without approved evidence.

### PR10 — Voice/board and provider budget
Prerequisites: PR2, PR6, target host profile.
Deliverables:
- bounded TTS attempts and explicit SDK retries/timeouts;
- global synthesis concurrency/audio budget;
- exact vs approximate word alignment state;
- Bengali pronunciation/prosody evaluation;
- board-writing/voice synchronization regression.
Acceptance: no background task treated as durable without worker; no approximate timestamps labelled exact.

### PR11 — Outcome, security and scale validation
Prerequisites: PR2–PR10 as relevant.
Deliverables:
- 25-subject factuality/pedagogy review;
- blind independent expert review;
- immediate/delayed/transfer learner study;
- load tests 100→500→1,000→5,000→10,000 only if target host and budget support;
- migration rollback, incident and observability review.
Acceptance: no learning-gain or scale claim without measured evidence.

## 5. Parallelization policy

Allowed parallel tracks after PR1:
- PR2 ingress/provider admission;
- PR3 database compatibility;
- PR4 contract generation only after canonical schema is stable.

Do not parallelize:
- assessment mastery before answer-key verification and skill mapping;
- voice optimization before claim/release envelope is stable;
- B2/B3 capability activation before worker/isolation;
- production migration with runtime release before staging and rollback;
- merge/deploy with architecture approval.

## 6. No-cost constraints

- One authoritative API host at a time.
- Shared Supabase state must remain small and measured.
- No Redis/paid queue unless measured need and owner approval.
- Render Free is prototype/preview, not durable worker.
- Vercel repo config currently caps API function at 30 seconds.
- Provider quotas are account-level and dynamic; per-user HTTP rate limits do not enforce global token budget.
- Heavy scientific/OCR/embedding/rendering tasks remain deferred.
- Local SQLite is not shared/durable across serverless instances.

## 7. Current blockers and readiness

| Blocker | Priority | Current state |
|---|---|---|
| Owner D-01..D-14 | P0 | pending |
| Report-only CCM + import guard | P0 | designed, not implemented/run |
| Strict raw JSON + pre-auth rate limit | P0 | absent in source |
| Provider budget/circuit/concurrency | P0 | absent in source |
| Canonical subject/capability identity | P0 | decision pending |
| Router/validator parity | P0 | incomplete |
| 12-subject SQL compatibility | P0 | migration mismatch; live DB unknown |
| Frontend assurance state | P0 | missing |
| Assessment key verification/mastery | P0 | incomplete |
| Skill graph | P1 | not implemented |
| Worker for B2/B3 | P1 | no free worker visible |
| Voice/board and learning gain | P1 | incomplete |
| Merge/deploy | P0 | not authorized |

## 8. Final status

This roadmap consolidates the existing architecture; it does not add a new architecture layer. The next action is owner approval of the decision record, then PR0. Until that occurs, only static research and documentation are authorized.

**Architecture freeze: NOT APPROVED.**  
**Implementation: NOT AUTHORIZED.**  
**Merge: NOT AUTHORIZED.**  
**Deployment: NOT AUTHORIZED.**

## 9. Next batch

Batch 240 — prepare a concise executive architecture freeze summary with only the decisions, P0 blockers, $0 deployment constraints and the exact first approved work package. No implementation before owner approval.

**No source, tests, dependencies, CI, API, database, migration, merge or deployment changed.**
