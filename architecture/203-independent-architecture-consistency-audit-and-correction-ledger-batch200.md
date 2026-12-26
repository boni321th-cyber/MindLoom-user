# Independent Architecture Consistency Audit & Correction Ledger

**Document ID:** MINDLOOM-ARCH-AUDIT-203  
**Research batch:** 200  
**Status:** IN_RESEARCH / DRAFT — cross-document and source consistency audit; documentation corrections only  
**Research branch:** docs/mindloom-architecture-plan  
**Source baseline:** main source tree at 56bb17cee4f6416a10aa33e1bd8664a921ac86aa; later main commits in this audit window were documentation-only cleanup  
**Audited documents:** architecture/166–202, architecture/00-architecture-plan.md, architecture/README.md, root README.md, docs/LIVE_LESSON_BENCHMARK.md, docs/VOICE_ENGINE_RELIABILITY.md, and current source/test/workflow files.

## 1. Executive result

The integrated architecture is broadly coherent, but the audit found several statements that needed correction or sharper qualification. The most important corrections are:
- the 19 historical candidate count means 19 subject-to-capability assignments but 18 unique capability IDs because word_pronunciation is shared by Bangla and English;
- B0–B4 previously mixed compute cost and assurance risk; the canonical model is B0–B3 runtime classes plus A0–A3 assurance classes;
- a ClaimEvidenceAuditor prototype exists, but it is lexical overlap/source-integrity code, not semantic claim verification and is not integrated into the current lesson path;
- the voice backend does not fabricate provider source spans, but the frontend does create approximate proportional timing for unmatched words; previous reliability documentation denied this fallback and was inaccurate;
- the 215-case benchmark attempted 215 prompts, but generated only 54 lessons; the phrase “215 real Groq-generated lesson prompts” in root README was misleading;
- the current AIEngine source_supported flag means a local reference object was supplied, not that every lesson claim has been verified; _grounded remains false in the current lesson path;
- current assessment mastery is raw accuracy, a single correct answer can trigger 100%/next_topic, and 12 subject IDs are missing from assessment persistence constraints;
- the repository supports both a Vercel FastAPI function and a Render API service; the production API host must be explicit through NEXT_PUBLIC_API_BASE_URL to avoid unintentional dual API execution.

The corrections are recorded below and should be treated as canonical over older wording. Historical documents remain intact as a research history; they are not rewritten to erase earlier findings.

## 2. Canonical source-of-truth decisions

### 2.1 Subject and capability counts

Canonical:
- 25 subject engines in GlobalCore;
- general and science are global AI contexts, not extra subject engines;
- 50 inherited subject-scoped capabilities (25 domain_query + 25 knowledge_search);
- 58 subject-specific capabilities;
- 108 effective subject-scoped declarations;
- 3 callable shared registry tools;
- 111 canonical capability identities total.
- 19 historical subject-to-capability candidate assignments;
- 18 unique candidate IDs because word_pronunciation appears for both Bangla and English;
- four priority target gaps: Mathematics linear_algebra, numerical_ode, symbolic_calculus and Statistics ordinary_least_squares.

The 19 candidates must not be counted as 19 unique IDs in code/registry metrics. Use two explicit counts:
- candidate_assignments=19;
- unique_candidate_ids=18.

### 2.2 Capability contract

One canonical CapabilityContract must feed:
- capability_catalog;
- QuestionRouter;
- TaskPlanner;
- ExecutionOrchestrator;
- EngineOutputValidator;
- API result metadata.

The catalogue is a deterministic projection, not a second source. Router and validator must not maintain hand-authored production capability lists.

Existing version metadata is already returned by DemandDrivenSubjectEngine.execute as capability_version. The migration must preserve it and add contract schema/digest metadata; it must not claim capability versioning is wholly absent.

### 2.3 Runtime and assurance

Canonical:
- B0 scalar/light;
- B1 bounded input;
- B2 heavy dependency/large input;
- B3 long/untrusted parser/OCR/embedding/model work.

Separate assurance overlay:
- A0 low-risk deterministic;
- A1 independent oracle/reference;
- A2 authoritative source + qualified review;
- A3 high-impact/regulated and blocked without approved review.

B4 is not a compute class. Earlier B0–B4 wording is superseded by this separation.

### 2.4 Voice alignment

Canonical alignment statuses:
- exact_word;
- mapped_phrase;
- phrase;
- segment;
- none.

The backend maps provider events to source spans and leaves unmatched spans null. The current frontend may generate approximate proportional boundaries for unmatched words via estimateTeachingBoundaries/mergeTeachingBoundaries. These are client estimates, not provider timestamps, not exact synchronization and not evidence. The UI/documentation must label them approximate/coarse.

### 2.5 Source and claim verification

Canonical:
- source_supported/reference supplied is not verified_for_scope;
- _grounded=false remains the current lesson output state in the inspected AIEngine path;
- ClaimEvidenceAuditor is a narrow prototype using sentence candidates, Wikipedia allowlist, SHA-256 source integrity, lexical token overlap and number presence;
- it explicitly sets independent_truth_verification=false;
- it is not integrated into the current API/AIEngine lesson generation path;
- current lesson output uses steps/say/draw/sequence, while the prototype expects response.blocks.

Do not claim semantic entailment, source authority, freshness, rights or complete claim coverage from the current prototype.

### 2.6 Deployment

Current repository has:
- Next.js frontend;
- FastAPI API;
- Vercel FastAPI function with maxDuration=30;
- Render Free web-service Blueprint;
- NEXT_PUBLIC_API_BASE_URL override in the frontend;
- Supabase Auth/Postgres;
- Groq text generation.

Canonical deployment rule:
- choose one API host per environment;
- recommended current production profile: Vercel frontend + Render API with NEXT_PUBLIC_API_BASE_URL set to the Render origin;
- leave the Vercel FastAPI function as a separate preview/fallback profile, not an uncoordinated second production API.

## 3. Correction ledger

| Earlier wording/finding | Current source evidence | Canonical correction |
|---|---|---|
| Batch 161 described PDF ingestion as local-path only | Batch 165 found RAGKnowledgeBase also accepts PDF/DOCX/TXT/Markdown byte payloads into SQLite | Both ingestion paths exist; no production browser upload API/UI |
| 19 historical capabilities | Bangla and English both declare word_pronunciation | 19 engine assignments, 18 unique candidate IDs |
| B0–B4 all described as runtime/resource tiers | B4 is high-risk/human-review assurance, not CPU/RAM cost | Use B0–B3 compute + A0–A3 assurance |
| No claim auditor exists | src/engines/claim_evidence_auditor.py and tests exist | A limited lexical/source-integrity prototype exists; not a semantic verifier and not integrated |
| Voice docs said no guessed timer is used | app/page.tsx merges exact boundaries with estimated proportional boundaries for unmatched words | Frontend currently has approximate fallback; it must not be described as exact |
| 215 live Groq-generated lessons | Benchmark artifact shows 215 prompts attempted, only 54 generated | Say 215 prompt attempts; 54 generated; 53 passed; 161 unavailable/failed |
| Source-supported lesson flag | AIEngine sets source_supported from reference presence; _grounded=false | Reference presence is not claim support/verification |
| Assessment/mastery covers all 25 subjects | SQL check allows 13 subject IDs plus general; 12 engine IDs excluded | Assessment persistence is not yet 25-subject complete |
| Mastery score indicates learner mastery | SQL stores raw accuracy and first correct response can set 100% | It is a raw accuracy indicator, not calibrated mastery |
| Voice job table is a durable worker queue | FastAPI BackgroundTasks executes in the same API process | DB job record is persisted; worker execution is process-local/non-durable |
| Single backend topology | vercel.json and render.yaml both expose FastAPI; frontend API_BASE_URL is configurable | One canonical API host must be configured per environment |

## 4. Cross-document conflict checks

### 4.1 Capability IDs and schemas
- Document 187 is the canonical contract schema proposal.
- Document 191 defines the compatibility rollout.
- Document 196 defines provider/runtime admission and corrects B0–B4.
- Document 202 is the integrated summary.
- Older hand-maintained lists remain historical evidence, not production truth.

### 4.2 Claims and evidence
- Documents 192 and 193 define the sidecar and final lesson audit.
- Document 201 defines upload/rights/revocation boundaries.
- Document 202 summarizes these interfaces.
- ClaimEvidenceAuditor must remain marked prototype-only until a gold set, semantic/authoritative checks and integration exist.

### 4.3 Voice and board
- Document 194 is the canonical claim-aware alignment target.
- docs/VOICE_ENGINE_RELIABILITY.md describes backend provider boundary mapping but previously omitted the frontend approximate fallback.
- The frontend fallback is approximate and must be labelled; exact provider timestamps remain separate from estimates.

### 4.4 Learning model
- Document 200 is the canonical BKT+FSRS target.
- Current SQL remains raw accuracy; no BKT/FSRS module exists.
- The 12-subject assessment persistence gap and unvalidated answer keys block adaptive mastery claims.

### 4.5 Tests and benchmark
- The 655-test/2-E2E green run proves current regression tests pass, not factual accuracy.
- The 215-case live benchmark is shared lesson-generator sequence evaluation, not 25-engine execution.
- The 190-prompt offline benchmark is lesson structure, not truth or learning gain.
- The 108-declaration artifact is static declaration/test-source mapping, not independent oracle verification.

## 5. Source baseline and evidence status

Current source facts used:
- GlobalCore declares 25 subject factories;
- capability catalogue includes 108 effective subject-scoped declarations (50 inherited + 58 subject-specific) and 3 shared registry tools;
- QuestionRouter hardcodes a subset;
- EngineOutputValidator recognizes 18 of 58 subject-specific IDs;
- AIEngine uses Groq directly and does not implement a provider-neutral adapter;
- rate limiting uses shared Supabase RPC counters;
- RAGKnowledgeBase uses local SQLite;
- lesson generation persists lesson_content for authenticated learners and leaves guest output ephemeral;
- voice job rows are stored in Supabase but processing is FastAPI BackgroundTasks;
- skill_mastery is raw accuracy and assessment constraints omit 12 subjects;
- no BKT/FSRS implementation found;
- no load-test suite or dedicated OpenTelemetry/Prometheus/Sentry layer found in the current repository tree/code search.

Latest evidence:
- core CI run 51943820199: 655 Python tests, migration validation, browser voice mapping, 2 Chromium E2E and Next.js build passed; manual live benchmark skipped;
- optional dependency audit run 51396157445: contract audit and science-core/Chemistry/language-NLP smoke groups passed;
- live benchmark run 50836246532: 54 generated, 53 sequence passes, 161 failed/unavailable, 447 rate limits, 59 bad requests, 34 truncations, 1 invalid output; no subject engine execution, human review or learning-gain measurement.

These are dated artifacts, not guarantees about a later deployment or current provider quotas.

## 6. Documentation corrections to apply

1. Root README: change “215 real Groq-generated lesson prompts” to “215 prompt attempts; the recorded run generated 54 lessons, 53 passed the sequence contract and 161 were unavailable/failed.”
2. Root README: explain NEXT_PUBLIC_API_BASE_URL selects Render API; empty value uses Vercel FastAPI rewrite.
3. Root README: explain Gemini provider has no word boundaries and the current UI may use approximate visual fallback; do not claim exact word synchronization.
4. Root README: state assessment answer keys are not independently validated and current mastery is raw accuracy, not BKT/FSRS.
5. Root README: clarify 190-prompt offline structure benchmark vs 215-case live benchmark.
6. docs/VOICE_ENGINE_RELIABILITY.md: replace the blanket “no guessed timer” claim with the exact backend/client distinction.
7. docs/VOICE_ENGINE_RELIABILITY.md: state guest voice is not currently enabled in the frontend despite separate guest limit configuration.
8. docs/LIVE_LESSON_BENCHMARK.md: add the observed run results and state clearly that prompts attempted are not lessons generated.
9. architecture/README.md and master plan: record the canonical corrections above and point to this ledger.

## 7. Main-branch hygiene

One architecture document was briefly created on main because a create-file call omitted the research-branch argument. It was copied to docs/mindloom-architecture-plan and the misplaced file was deleted from main. The source code tree was not changed, no PR was merged and no deployment was triggered by that correction. Future document writes must always specify branch=docs/mindloom-architecture-plan and verify the resulting branch head.

## 8. Final consistency result

<badge color="warning">CONSISTENCY AUDIT: CORRECTIONS REQUIRED</badge>

The integrated blueprint is directionally consistent but later audits (Batches 208–211) identified additional critical routeability, persistence and provenance blockers. The earlier Batch 201 sign-off package is superseded and must not be treated as ready for owner approval. The architecture itself is still IN_RESEARCH / DRAFT. No unresolved issue may be silently converted into “implemented” or “verified.”

No source code, tests, prompts, models, database, migration, dependency, account, worker, service, merge or deployment changed.

**Next:** Batch 201 — final architecture sign-off package: apply the documentation corrections, verify branch/index/plan consistency, and produce the exact user-approval decisions and implementation roadmap.
