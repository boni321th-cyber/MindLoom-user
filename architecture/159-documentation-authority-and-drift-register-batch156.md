# 159 — Documentation Authority, Source-of-Truth & Drift Register (Batch 156)

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 156 — documentation authority and implementation-status reconciliation research  
**Document ID:** MINDLOOM-DOC-AUTHORITY-DRIFT-159  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — full docs-folder audit and source comparison  
**Repository baseline:** main at 56bb17cee4f6416a10aa33e1bd8664a921ac86aa  
**Architecture baseline:** docs/mindloom-architecture-plan at c96b047aff2b819ef766ec329ba689cc2837645c  
**Research branch:** research/learner-runtime-voice-audit-batch151  
**Research date:** 2026-12-25  
**Scope:** all 20 Markdown files in docs/, architecture/README.md, architecture/00-architecture-plan.md, and the implementation paths those documents describe.  
**Change type:** Documentation only. No implementation code or runtime behavior changed.

---

## 0. Executive decision

MindLoom's documentation contains strong architecture contracts, useful implementation evidence and honest limitations. However, the documents do not yet have a consistent authority model or synchronized implementation snapshots.

The most dangerous problem is not that documents disagree on design philosophy. It is that some files present old implementation facts as current:
- one document says only three dedicated subject engines exist;
- another says 25 are registered and lists newer capabilities;
- a later execution matrix records 55 deterministic calls;
- a separate capability contract counts 58 subject-capability declaration pairs (57 unique ID strings) and shows route/validator parity gaps;
- the live lesson benchmark document says 215 cases while the subject architecture document says 145;
- the voice reliability document describes an Edge-TTS-only, guest/user rate-limited path, while current code has multiple provider paths and account-only voice authorization;
- the teaching sequence document claims board units reveal at their corresponding spoken word boundaries, while current frontend tests prove only unit-level start at synthetic boundaries, not word-to-grapheme mapping;
- the master architecture plan header says research through Batch 99 while the architecture README now indexes research documents through Batch 155.

**Decision:** keep the six-layer/autonomous-teaching contracts as normative architecture; treat implementation inventories as commit-bound snapshots; add one evidence-status matrix and one canonical documentation index; never use an old implementation snapshot as the source of truth for current code.

This document is a drift register, not a claim that all 20 docs have already been rewritten.

---

## 1. Audit scope and authority model

### 1.1 Files inspected

All 20 files under docs/ were enumerated and reviewed:

1. ADAPTIVE_CAPABILITY_RUNTIME.md
2. ADVANCED_LEARNING_TOOLING.md
3. AUTONOMOUS_TEACHING_INTELLIGENCE_CONTRACT.md
4. AUTONOMOUS_TEACHING_SYSTEM_BLUEPRINT.md
5. BROWSER_ANIMATION_CONTRACTS.md
6. CANONICAL_CAPABILITY_CONTRACT_MIGRATION.md
7. CROSS_SUBJECT_DIAGNOSTIC_REASONING.md
8. LEARNING_LIBRARY_CATALOG.md
9. LIVE_LESSON_BENCHMARK.md
10. MINDLOOM_SYSTEM_FAILURE_AUDIT.md
11. OPTIONAL_LIBRARY_READINESS.md
12. PDF_OCR_INGESTION.md
13. RAG_KNOWLEDGE_BASE.md
14. SHARED_LEARNING_ANALYTICS.md
15. SUBJECT_ENGINE_BATCH_STATUS.md
16. SUBJECT_ENGINE_EXECUTION_MATRIX.md
17. SUBJECT_FIRST_ENGINE_ARCHITECTURE.md
18. TEACHING_SEQUENCE_ARCHITECTURE.md
19. UNIVERSAL_KNOWLEDGE_INGESTION.md
20. VOICE_ENGINE_RELIABILITY.md

The architecture workspace was also reviewed through documents 00 and 147–158, including the master plan and current index.

### 1.2 Authority tiers

| Tier | Document role | Authority | Examples |
|---|---|---|---|
| A | Normative architecture contract | Defines intended rules and boundaries; does not prove implementation | AUTONOMOUS_TEACHING_SYSTEM_BLUEPRINT, AUTONOMOUS_TEACHING_INTELLIGENCE_CONTRACT |
| B | Component/design contract | Defines schemas, algorithms, policy and acceptance criteria | CANONICAL_CAPABILITY_CONTRACT_MIGRATION, ADAPTIVE_CAPABILITY_RUNTIME, TEACHING_SEQUENCE_ARCHITECTURE, CROSS_SUBJECT_DIAGNOSTIC_REASONING, BROWSER_ANIMATION_CONTRACTS |
| C | Implementation snapshot | Describes code at a specific commit; must include audited SHA/date | SUBJECT_FIRST_ENGINE_ARCHITECTURE, SUBJECT_ENGINE_BATCH_STATUS, SUBJECT_ENGINE_EXECUTION_MATRIX, VOICE_ENGINE_RELIABILITY, LEARNING_LIBRARY_CATALOG, OPTIONAL_LIBRARY_READINESS, SHARED_LEARNING_ANALYTICS, ADVANCED_LEARNING_TOOLING, RAG_KNOWLEDGE_BASE, PDF_OCR_INGESTION, UNIVERSAL_KNOWLEDGE_INGESTION |
| D | Audit/evaluation artifact | Records what was inspected or measured and its limits | MINDLOOM_SYSTEM_FAILURE_AUDIT, LIVE_LESSON_BENCHMARK |
| E | Index/roadmap | Points to authoritative documents and ordered work; should not duplicate every implementation fact | architecture/README.md, architecture/00-architecture-plan.md |

A lower-tier snapshot must never override a higher-tier normative contract. A normative contract must never be presented as evidence that code exists.

### 1.3 Required header for future implementation snapshots

Every implementation-status document should include:

- document type: implementation snapshot;
- audited branch and full commit SHA;
- audit date;
- exact source paths inspected;
- tests/commands run and exact results;
- what is confirmed, inferred, unverified and not tested;
- supersedes/reconciles links;
- next required evidence.

Avoid phrases such as “current implementation” without a source commit. The main branch changes; the document must say which main SHA it describes.

---

## 2. Confirmed documentation drift

### D-01 — Three dedicated engines vs 25 registered engines

**Conflicting document:** docs/SUBJECT_ENGINE_BATCH_STATUS.md

It states:
- only Mathematics, Physics and Chemistry have dedicated subject engines;
- GlobalCore lazily instantiates only those three;
- every other domain uses the shared Global AI Engine.

**Current source evidence:** src/engines/global_core.py contains 25 entries in _ENGINE_MODULES. The current subject architecture document also states 25 registered engines. The execution matrix has direct GlobalCore.route calls across all 25.

**Classification:** STALE / HIGH RISK.

**Correction:** rewrite this file as an explicitly historical deployment snapshot or replace it with a current engine-registration and production-deployment matrix. Keep these separate:
- registered engine modules;
- dedicated domain capability handlers;
- shared source-grounded retrieval capabilities;
- production API route reachability;
- live deployment availability.

Do not say “25 production engines” unless live API routing proves it. Registration in source is not deployment evidence.

### D-02 — Subject capability inventory is behind the execution matrix

**Conflicting document:** docs/SUBJECT_FIRST_ENGINE_ARCHITECTURE.md

Its table says several subjects have no dedicated domain-specific capabilities, including Engineering, History, Law, Business & Management, Accounting & Finance, Psychology, Health & Sports Science and Arts & Design.

**Current source/test evidence:** docs/SUBJECT_ENGINE_EXECUTION_MATRIX.md describes later deterministic operations for previously source-only engines. It records 55 deterministic calls across 25 engines and includes capabilities such as engineering mechanics/thermal expansion, history timeline analysis, legal/statutory date handling, business/accounting calculations and other domain operations.

**Classification:** STALE INVENTORY / HIGH RISK.

**Correction:** regenerate the table from the actual capability_manifest() declarations and callable handler map. For every row show:
- capability ID;
- direct handler or shared helper;
- declared/executable/tested/oracle-verified status;
- exact source module;
- exact test module;
- current route/validator reachability;
- production deployment evidence.

Do not manually update the table by copying a prior document. It must be derived from the runtime inventory and checked against the execution matrix.

### D-03 — 145 vs 215 live benchmark prompts

**Conflicting documents:**
- docs/SUBJECT_FIRST_ENGINE_ARCHITECTURE.md says 145 ephemeral prompts;
- docs/LIVE_LESSON_BENCHMARK.md says 215 cases.

**Current source evidence:** tests/subject_topic_benchmark.py builds all_cases dynamically from TOPIC_CASES and ADDITIONAL_SUBJECT_CASES, adds one SEQUENCE_STRESS_CASE per included subject, and calculates expected_total from the data. The benchmark version is 5.0 and the report records prompt_count and sequence_stress_cases.

**Classification:** STALE COUNT / MEDIUM RISK.

**Correction:** do not hardcode a prompt count in multiple documents. Report:
- benchmark version;
- commit SHA;
- dynamic prompt_count from the actual run report;
- subject_count and subjects_with_prompt_coverage;
- whether the 25 subject engines were called or only AIEngine.generate_lesson was exercised;
- human review count;
- learning_gain_measured false unless a real learner study exists.

The benchmark is a shared lesson-generator evaluation, not 25 independent engine benchmarks.

### D-04 — Voice provider and authorization description is outdated

**Conflicting document:** docs/VOICE_ENGINE_RELIABILITY.md

It describes:
- Edge-TTS as the only API provider;
- a separate guest/user voice rate limit;
- an Edge-TTS-focused cache path.

**Current source evidence:**
- src/engines/voice_engine.py includes Edge-TTS, Piper and Gemini TTS paths.
- api/index.py constructs VoiceEngine with /tmp/mindloom-audio by default.
- _authenticated_voice_user() uses the same authenticated voice bucket for synchronous generation, job creation and job polling.
- Voice job creation/polling are account-only in the inspected API path; no guest voice route was found.
- The current code checks a 10 MiB audio limit after read_bytes() and stores audio_base64 in the job JSONB result.

**Classification:** STALE / HIGH RISK.

**Correction:** rewrite the provider table from actual dispatch conditions, including:
- exact provider selection precedence;
- required package/model/API credentials;
- locale and supported languages;
- timestamp availability;
- cache key/model revision;
- timeout/cancellation behavior;
- resource and license requirements;
- guest/authenticated eligibility;
- rate-limit bucket scope;
- test coverage and human voice evaluation.

Do not say “free” or “always available” for community endpoints or provider tiers.

### D-05 — Teaching sequence document overstates word-level board synchronization

**Conflicting document:** docs/TEACHING_SEQUENCE_ARCHITECTURE.md

It says each write unit is revealed at its corresponding spoken boundary and explanation text follows its own word boundaries.

**Current source evidence:**
- app/lesson-audio.mjs creates a narration segment that combines unit pronunciation and explanation.
- app/page.tsx reveals a write unit from the segment's overall first/last timing interval.
- app/tests/lesson-audio.test.mjs verifies a board unit begins at a synthetic first-word boundary.
- app/tests/e2e/lesson-playback.spec.ts uses mocked audio and synthetic boundaries.
- tests/test_voice_alignment.py verifies provider word-to-source mapping, not word-to-semantic-board-token mapping.

**Classification:** OVERSTATED IMPLEMENTATION CLAIM / HIGH RISK.

**Correction:** state precisely:
- implemented: provider word boundary to source-text span mapping;
- tested: synthetic unit-level reveal start and partial-alignment fallback;
- not proven: each spoken word maps to the intended Bangla grapheme, formula token or semantic board operation;
- pending: real provider timing corpus, grapheme-safe reveal, mixed-language expansion mapping and human-annotated alignment accuracy.

The target design can remain ambitious; the implementation snapshot must remain honest.

### D-06 — Master plan and README batch history diverge

**Conflicting documents:**
- architecture/00-architecture-plan.md header says research history through Batch 99;
- architecture/README.md now indexes documents 154–158, research Batches 151–155.

**Classification:** INDEX/ROADMAP DRIFT / MEDIUM RISK.

**Correction:** preserve the master plan's historical Batch 1–99 narrative, but add a clearly marked “Subsequent research documents” section linking documents 154–159. Do not silently rewrite the historical batch narrative. Set the latest status from the index and include the latest source SHA.

### D-07 — Old system failure audit needs a current disposition

**Document:** docs/MINDLOOM_SYSTEM_FAILURE_AUDIT.md

The initial audit calls the planner/executor mismatch Critical: the API created a plan but called the orchestrator without it. A later follow-up section records a narrow fix passing plan=plan.

**Current source evidence:** main api/index.py::_create_lesson now calls _orchestrator().execute(route, plan=plan). The orchestrator validates and executes the supplied plan.

**Classification:** HISTORICAL FINDING WITH FIXED STATUS / MEDIUM RISK.

**Correction:** preserve the original audit and append a disposition table:
- original finding;
- fixing commit;
- current code path;
- tests added;
- remaining limitations (manifest hash, budgets, timeout, cancellation, retry, etc.).

Do not delete historical findings; mark them fixed only when source and tests prove the fix.

### D-08 — Library catalogue's voice and domain coverage is stale

**Document:** docs/LEARNING_LIBRARY_CATALOG.md

It says voice is Edge TTS provider code and describes the 12 new domains as shared source-grounded query/knowledge-search foundation only.

**Current source evidence:** voice code includes Edge-TTS, Piper and Gemini TTS. The execution matrix records later deterministic capability handlers across the previously source-only disciplines.

**Classification:** STALE IMPLEMENTATION SUMMARY / MEDIUM RISK.

**Correction:** separate:
- optional package group exists;
- package installed in a named environment;
- adapter exists;
- handler is callable;
- tests pass;
- independent oracle passes;
- production deployment contains the dependency.

The library catalogue is a dependency and integration boundary, not a source of capability truth.

### D-09 — RAG persistence must be qualified by deployment topology

**Documents:** docs/RAG_KNOWLEDGE_BASE.md and docs/UNIVERSAL_KNOWLEDGE_INGESTION.md

RAG documentation describes one shared SQLite store, while universal ingestion says it indexes local Markdown/UTF-8 files and that lexical retrieval is not wired into the live answer path. RAG itself states the SQLite path must be placed on durable storage and that ephemeral container filesystems are not durable.

**Current source evidence:** SourceGroundedSubjectEngine uses an in-memory review-gated passage store and calls RAGKnowledgeBase for the shared store. The default SQLite path is local. The repository Render blueprint has a free web service and no persistent disk.

**Classification:** CONDITIONALLY TRUE / MEDIUM RISK.

**Correction:** describe “shared across subject engines in one running deployment” separately from “durable across restarts/redeploys” and “multi-tenant secure.” These are three different properties. Do not claim production persistence without a durable backing path and backup/restore test.

### D-10 — BKT/River documentation is appropriately cautious, but architecture contracts must not imply deployment

**Documents:** SHARED_LEARNING_ANALYTICS.md, CROSS_SUBJECT_DIAGNOSTIC_REASONING.md, AUTONOMOUS_TEACHING_INTELLIGENCE_CONTRACT.md.

The adapter documentation correctly says:
- pyBKT requires explicit consent and sufficient cohort data;
- River ADWIN is a drift signal, not a diagnosis;
- no Supabase persistence/API route is implemented in the adapter;
- one wrong answer is insufficient for a durable misconception.

The normative contract correctly calls for BKT and a separately evaluated FSRS-style scheduler. Current source inspection did not find FSRS production integration.

**Classification:** NO DIRECT CONTRADICTION; KEEP THE CAUTION.

**Correction:** add a one-line status cross-reference from the normative contract to the implementation snapshot. Never upgrade the status based on architecture prose alone.

---

## 3. Additional documentation hygiene findings

### 3.1 Historical baselines must remain historical

ADAPTIVE_CAPABILITY_RUNTIME.md and CANONICAL_CAPABILITY_CONTRACT_MIGRATION.md cite older branch/commit baselines. Their design recommendations remain useful, but their “current findings” are snapshots. Update the header with “historical baseline” and a link to the latest reconciliation document rather than rewriting their original evidence.

### 3.2 Distinguish metric types

These are not interchangeable:
- 25 registered subject engine modules;
- 58 subject-capability declaration pairs (57 unique ID strings);
- 55 deterministic execution calls in a test matrix;
- 215 live shared lesson-generator prompts;
- number of capabilities independently oracle-verified;
- number of learner-evaluated capabilities.

Each metric needs its own definition and source.

### 3.3 The README should be the navigational index, not a duplicate implementation table

Architecture/README.md should list:
- normative architecture contracts;
- current implementation audits;
- research batch documents;
- known stale/historical snapshots;
- open decisions and next batch.

It should not copy the entire 25-engine capability table or repeat benchmark totals. Those values should be generated from one evidence source or linked to the commit-bound report.

### 3.4 Batch numbering

Research document batch IDs 151–155 and proposed implementation batch IDs 156–163 are separate sequences. Document 154 defines the canonical implementation order. No other document should independently restart or renumber the implementation batches.

---

## 4. Canonical source-of-truth map

| Question | Authoritative evidence |
|---|---|
| Which subject engines are registered? | src/engines/global_core.py at a pinned commit |
| Which capabilities are declared? | capability_manifest() from each real engine at the same commit |
| Which capabilities have callable handlers? | Engine dispatch/registry and exact implementation paths |
| Which capabilities are routed? | QuestionRouter + TaskPlanner + API integration tests |
| Which outputs are accepted/released? | EngineOutputValidator and lesson release path |
| Which capabilities have independent correctness evidence? | Per-capability oracle/test evidence records |
| Which optional packages are installed? | Exact deployment image/build manifest, not requirements file alone |
| Which optional packages are wired? | Adapter/handler source and integration tests |
| Which lesson benchmark ran? | Machine-readable artifact from exact workflow run/commit |
| Which voice provider ran? | Runtime job/provider metadata and trace, not catalogue text |
| Is RAG durable? | Live storage configuration plus restart/restore test |
| Are Storage/DB policies secure? | Live Supabase catalog/grants/RLS/function ACL inspection |
| Is Render worker available? | Actual connected Render service inventory and plan, not architecture proposal |
| Has a learner gained mastery? | Consented learner study with delayed retention/transfer, not lesson generation score |

---

## 5. Prioritized document reconciliation plan

### Batch 157 — Correct high-risk implementation snapshots
1. Rewrite SUBJECT_ENGINE_BATCH_STATUS.md as a commit-bound registration/routing/deployment matrix.
2. Regenerate SUBJECT_FIRST_ENGINE_ARCHITECTURE.md capability table from current manifests and test evidence.
3. Update VOICE_ENGINE_RELIABILITY.md with provider selection, auth, quota, job, audio storage and alignment truth.
4. Correct TEACHING_SEQUENCE_ARCHITECTURE.md to distinguish unit-start synchronization from word-to-board-token alignment.
5. Keep benchmark counts dynamic and aligned with the actual report.

**Exit:** no stale high-risk claim remains; every status statement has a source SHA.

### Batch 158 — Reconcile audits and catalogues
1. Append dispositions to MINDLOOM_SYSTEM_FAILURE_AUDIT.md.
2. Update LEARNING_LIBRARY_CATALOG.md to separate candidate, installed, adapter, tested and verified.
3. Add the current implementation cross-reference to SHARED_LEARNING_ANALYTICS.md and the normative contract.
4. Clarify RAG persistence versus single-process shared scope and Render ephemeral storage.
5. Mark older branch snapshots as historical.

**Exit:** no design proposal is mistaken for deployed capability.

### Batch 159 — Master plan/index reconciliation
1. Preserve historical Batch 1–99 text in architecture/00-architecture-plan.md.
2. Add links to subsequent research documents 154–159 and current open decisions.
3. Make architecture/README.md the single navigation index.
4. Add a document register with type, status, audited SHA and supersedes links.

**Exit:** a new contributor can identify normative design, current source truth, historical evidence and open work without guessing.

### Batch 160 — Automated documentation drift check
Add a small real test/script only if it checks deterministic facts:
- documented subject count equals GlobalCore registration count;
- capability table IDs match manifest IDs if the table is machine-readable;
- benchmark count is not hardcoded in multiple docs;
- README links resolve;
- implementation snapshot SHA is explicit;
- no “production ready/verified” claim appears without an evidence reference.

Do not write brittle tests that merely search arbitrary prose or force a hardcoded count into code. Prefer generated Markdown tables from a versioned JSON evidence report only after the manifest contract is canonical.

---

## 6. Non-decisions and safety

- No docs file in main was changed.
- No source code, tests, dependencies, SQL or production configuration was changed.
- No claim that all 25 engines are production-ready.
- No claim that 55 test calls and 58 declaration pairs imply 55/58 independently oracle-verified capabilities.
- No claim that the live lesson benchmark has passed; its latest artifact was not run/reviewed in this batch.
- No claim that RAG is durable on Render Free.
- No claim that BKT/FSRS is a production learner model.
- No claim of exact word-to-handwriting synchronization.
- No Storage or Supabase live state is claimed.
- No merge or deployment was performed.

---

## 7. Final status

| Audit area | Result |
|---|---|
| docs/ files enumerated | 20 / 20 |
| Architecture master plan/index reviewed | YES |
| Current main source compared | YES, selected critical paths |
| High-risk stale docs identified | YES |
| Normative vs snapshot authority model | PROPOSED |
| High-risk docs rewritten | NOT YET |
| Automated drift check | NOT YET |
| Main docs folder changed | NO |
| Architecture research docs updated | Documents 154–158 only in review branch |
| Application code/database/deployment changed | NO |

**Final status: IN_RESEARCH / DRAFT.** This is the complete docs-folder drift register for the inspected scope. The next safe task is Batch 157: correct the five high-risk implementation snapshots before further architecture implementation.


---

## 8. Reconciliation progress — 2026-12-25

The following documentation-only corrections have now been applied on the research branch, against the pinned main snapshot:

### Batch 157 — high-risk implementation snapshots

**Status: COMPLETED — documentation only**

- SUBJECT_ENGINE_BATCH_STATUS.md now reports 25 registered factories and separates registration, declarations, direct execution calls, route reachability, oracle verification and live deployment.
- SUBJECT_FIRST_ENGINE_ARCHITECTURE.md now lists the 31 cross-discipline helper capabilities across the 11 additional engines and no longer labels them source-only.
- SUBJECT_ENGINE_EXECUTION_MATRIX.md distinguishes 58 subject-capability declaration pairs (57 unique ID strings) from 55 deterministic calls.
- VOICE_ENGINE_RELIABILITY.md now describes Edge-TTS, Piper and opt-in Gemini TTS, account-only voice routes, the shared rate-limit bucket and exact synchronization gaps.
- TEACHING_SEQUENCE_ARCHITECTURE.md now distinguishes unit-start-at-first-word behavior from the unimplemented word-to-grapheme/board-event target.
- LIVE_LESSON_BENCHMARK.md now pins the 215 expected prompts to the audited source commit and makes the generated report count authoritative.

### Batch 158 — audit and catalogue reconciliation

<badge>Completed as documentation work</badge>

- MINDLOOM_SYSTEM_FAILURE_AUDIT.md preserves the original findings and appends a current source disposition.
- LEARNING_LIBRARY_CATALOG.md now lists the three current TTS provider paths and the 31 cross-discipline helpers.
- OPTIONAL_LIBRARY_READINESS.md clarifies core voice packages versus optional audio-analysis worker packages.
- SHARED_LEARNING_ANALYTICS.md explicitly says no FSRS integration or production learner model was found.
- ADAPTIVE_CAPABILITY_RUNTIME.md and AUTONOMOUS_TEACHING_INTELLIGENCE_CONTRACT.md now append current source deltas without erasing historical baselines.
- RAG_KNOWLEDGE_BASE.md distinguishes same-process/shared retrieval from persistence across Render restarts.
- UNIVERSAL_KNOWLEDGE_INGESTION.md distinguishes its local Markdown/UTF-8 indexer from the separate SQLite RAG retrieval path.

### Batch 159 — master plan and index

**Status: COMPLETED — documentation only**

- architecture/00-architecture-plan.md preserves the historical Batch 1–99 narrative and links documents 154–160 plus the document register.
- architecture/README.md indexes documents 154–160 and the machine-readable register.
- architecture/document-register.json records 29 document entries with role, status, audited source SHA where applicable, authority rules and next evidence. Owner and explicit supersedes metadata remain optional follow-up fields.

### Validation boundary

- These are documentation corrections only.
- The repository source snapshot used for the statements is main at 56bb17cee4f6416a10aa33e1bd8664a921ac86aa.
- No source code, SQL, dependencies, tests, CI workflows, Render resources or Supabase resources were changed.
- No tests were run by these documentation edits.
- The research branch and PR #40 contain the changes; main remains at its original audited SHA.
- Batch 160 automated documentation-drift checks have not started.

The next task is to design the minimal, non-brittle document register and drift check. It must derive counts from source manifests/reports rather than hardcode prose metrics.


### Batch 160 — automated drift-check design

**Status: RESEARCH DESIGN COMPLETED; IMPLEMENTATION NOT STARTED**

- Document 160 defines an offline, standard-library AST checker.
- It covers document-register integrity, engine/capability declaration counts, test parity, router/validator drift, benchmark prompt count and Markdown links.
- It explicitly forbids importing application engines, optional packages or external services.
- It requires dynamic declarations to be reported as unknown rather than silently skipped.
- The checker must wait until the canonical capability declaration format is stable; it must not create another registry.

**Next:** freeze/verify the canonical capability manifest contract, then implement the parser and fixture tests in small independent steps.

### Batch 161 — canonical capability manifest source audit

**Status: RESEARCH AUDIT COMPLETED; IMPLEMENTATION BLOCKED BY PR-0**

- Document 161 compares the proposed CapabilitySpec + Pydantic CCM against the actual main source.
- Current CapabilitySpec is a frozen dataclass with ID, description, loader, required_fields and version only.
- capability_catalog.py returns declarations_only with field_types not_declared, output_schema not_declared, resource_profile unmeasured and timeout_policy not_enforced.
- Current catalogue digest uses Python sorted JSON, not RFC 8785 JCS.
- Router, planner catalogue, output validator and shared EngineRegistry remain separate contracts; planner/orchestrator manifest binding is a useful existing guard.
- The 58 domain-specific declaration pairs (57 unique ID strings) must be distinguished from inherited domain_query/knowledge_search and the three global EngineRegistry callables.
- Documents 134–139 record no owner approvals, PR-0 BLOCKED and implementation approval NOT GRANTED.

**Next:** complete source/handler/test parity for all declarations and resolve the PR-0 owner decision package. Do not create Pydantic models or alter learner routing before explicit approval.


### Batch 162 — curriculum evidence and learner-release integration audit

**Status: RESEARCH AUDIT COMPLETED; LIVE DATABASE STATE UNKNOWN**

- Document 162 traces PDF/OCR ingestion, local Markdown ingestion, SQLite RAG, ClaimEvidenceAuditor, EvidenceVerifier and the actual API path.
- No curriculum registry migrations or registry API routes were found in current main.
- ClaimEvidenceAuditor and EvidenceVerifier are lexical/source-integrity diagnostics, not truth verifiers, and are not integrated as mandatory lesson release gates.
- Current evidence utilities use a Wikipedia-only host allowlist; NCTB sources are not accepted by those utilities.
- RAGKnowledgeBase.review_document() accepts a caller-supplied reviewer string; no trusted reviewer identity is derived by that local method.
- Front-matter review metadata is not an authenticated approval.
- Reviewed NCTB architecture evidence does not establish a blanket AI-processing/redistribution licence; rights remain unresolved by source/action.
- Registry migrations, rights policies and live RLS changes remain blocked until read-only Supabase inspection and owner approval.

**Next:** inspect the curriculum registry data model and security acceptance documents 147–153 against current migrations, then produce a migration/readiness gap matrix without changing SQL.


### Batch 163 — curriculum registry migration/security gap matrix

**Status: REPOSITORY AUDIT COMPLETED; LIVE SUPABASE INSPECTION BLOCKED BY CONNECTION**

- Document 163 reconciles registry design documents 147–153 with the current ten Supabase migrations.
- No curriculum registry tables, rights records, reviewer grants, append-only ReviewEvents, transition functions, projection outbox or registry pgTAP tests were found in current main.
- The older documents 151–152 count nine migrations; current main has ten after the voice-job ownership migration. The older count is now explicitly treated as historical.
- No ALTER DEFAULT PRIVILEGES statement was found in the ten migrations; live pg_default_acl remains unknown.
- The design correctly requires table grants and RLS to be tested separately, and SECURITY DEFINER functions to use fixed/empty search_path, fully qualified names and narrow EXECUTE ACL.
- No production SQL or remote database test was run.

**Next:** obtain read-only access to the actual Supabase project and reconcile its schema, grants, RLS, default ACL, function ACL/search_path and Storage policies with these ten migrations. Do not write registry DDL until that reconciliation and owner approval are complete.


### Batch 164 — exact 58-declaration parity audit

**Status: SOURCE/TEST/ROUTER/VALIDATOR AUDIT COMPLETED; CORRECTNESS EVIDENCE PARTIAL**

- Document 164 enumerates 27 direct declarations and 31 helper declarations: 58 subject-capability pairs, 57 unique ID strings because text_profile is shared by English and Bangla.
- The primary execution matrix contains 55 pairs: 24 direct and all 31 helpers. The three remaining direct declarations have separate narrow tests.
- QuestionRouter contains 22 direct subject-capability pairs (21 unique strings); five direct pairs are absent and all 31 helper pairs are absent.
- EngineOutputValidator has 18 unique direct IDs; eight unique direct names are missing and all 31 helper declarations are absent.
- The 55-case matrix checks successful execution/result shape, not expected output correctness for every case.
- Eight helper capabilities have 200 regression fixtures; eight metamorphic tests cover a related set. The combined set is nine helper IDs. This is partial correctness evidence, not a complete independent-oracle matrix.
- The three direct capabilities outside the primary matrix have separate tests, but those tests are limited and do not establish independent oracle coverage.

**Next:** prioritize independent oracles and resource bounds for high-risk numerical/scientific capabilities; do not bulk-add all 58 declarations to router or validator.


### Batch 165 — independent oracle and resource profile matrix

**Status: RESEARCH MATRIX COMPLETED; BENCHMARKING NOT RUN**

- Document 165 defines independent-oracle, external-reference and human-review evidence for all 58 subject-capability declaration pairs (57 unique ID strings).
- It separates a handler's own dependency from an independent oracle; e.g. a handler using Cantera cannot use the same Cantera result as its only oracle.
- It defines algorithmic complexity classes and the input caps that must be enforced for O(n²), O(2^n), symbolic, iterative and native-library workloads.
- It records candidate independent references for Chemistry, Geography, Statistics, Astronomy, WCAG contrast, law, psychometrics and other domains.
- It identifies major breadth gaps: no linear algebra/ODE/symbolic calculus capability, no SQL static analysis, and narrow subject-specific coverage despite 25 engine registrations.
- No oracle library was installed, no benchmark was executed and no capability was promoted to verified.

**Next:** build a small independent oracle corpus for the highest-risk pilot capabilities and measure resource profiles on a constrained environment. Keep the canonical manifest and PR-0 approval gate intact.


### Batch 166 — two-pilot adversarial input/output review

**Status: SOURCE AUDIT COMPLETED; ISOLATED SERIALIZATION FAILURE REPRODUCED; API REPRODUCTION PENDING**

- Document 166 maps exact Physics linear_kinematics and ICT base_conversion input/output behavior.
- Linear kinematics uses float arithmetic with finite/time checks; validator recomputes final velocity/displacement but does not verify average velocity or all metadata, and the recomputation shares the same formulas.
- Base conversion accepts up to 4096 hexadecimal characters and returns a Python int in the decimal field.
- A 4096-hex-digit value has about 4933 decimal digits. Python 3.12's default integer-to-string limit is 4300; isolated Python reproduction showed JSON serialization raises ValueError.
- The same JSON numeric field can exceed JavaScript's exact integer range above 2^53−1, so clients may lose exact precision.
- The fix direction is a versioned exact-string output schema and an independent digit-array oracle; do not globally disable Python's integer conversion guard.
- No application code or tests were changed; PR-0 remains blocked.

**Next:** after explicit pilot approval, add strict typed schemas, independent reference fixtures, serialization tests and resource limits in a separate implementation PR.


### Batch 167 — pilot oracle vectors and serialization acceptance

**Status: TEST VECTOR DESIGN COMPLETED; TEST IMPLEMENTATION NOT STARTED**

- Document 167 defines eight exact/rational kinematics reference vectors, metamorphic invariants and invalid-input cases.
- It defines base-conversion fixtures around 2^53, all supported bases, leading zeros, invalid digit grammar and 4095/4096/4097 input boundaries.
- It includes the 4096-hex-digit JSON serialization failure and JavaScript exact-string round-trip as mandatory tests.
- It specifies an independent Fraction oracle for kinematics and a custom digit-array oracle for base conversion; neither may import the production handler or validator.
- No tests were implemented or run. PR-0 owner and subject-matter approval remains mandatory before implementation.


### Batch 168 — learner-facing route and disclosure audit

**Status: END-TO-END SOURCE PATH AUDITED; NO UI OR ROUTE CHANGE**

- Document 168 confirms the frontend defaults to general but always sends selectedSubject.
- Explicit non-general subject selection overwrites the router's specific capability with domain_query.
- QuestionRouter knows 22 direct pairs (21 unique ID strings); it knows none of the 31 helper declarations.
- EngineOutputValidator has 18 unique direct IDs, seven recomputation branches and eleven structure-only needs_review paths.
- All 31 helpers and eight direct IDs absent from the validator allowlist are blocked if attempted.
- needs_review is display_allowed=true and forwarded to the AI prompt with a warning instruction; there is no deterministic post-generation warning enforcement.
- The API returns engine_execution, but the frontend does not render a structured release status or blocked/fallback explanation.
- No route, prompt, validator or UI code was changed.

**Next:** freeze a typed learner release envelope and explicit-subject capability resolver in the architecture, then obtain PR-0 owner approval before implementation.


### Batch 169 — voice word alignment and Bangla board synchronization

**Status: SOURCE/TEST AUDIT COMPLETED; NO VOICE OR UI CHANGE**

- Corrected the earlier broad characterization: Edge TTS word boundaries, Piper phoneme/sample alignment, source-span mapping, UTF-16 offset conversion and word-timed captions already exist.
- The board write string is still revealed by proportional character progress across a combined pronounce+explain segment; no semantic spoken-token-to-board-fragment map exists.
- Bangla normalization strips combining marks and can collapse distinct words (e.g. কি/কে/কা/কী).
- Board reveal uses UTF-16 slicing and can split grapheme clusters/conjuncts.
- Mathematical symbol expansion is not language-aware; short Bengali Piper and Edge/Gemini paths use different normalization paths.
- Mixed-language narration uses one voice for the whole file; voice-unavailable fallback shows all write units immediately.
- Provider and browser tests are mostly mocked/synthetic; no live provider/browser/Bangla-grapheme acceptance run was found.
- Updated VOICE_ENGINE_RELIABILITY.md, TEACHING_SEQUENCE_ARCHITECTURE.md and AUTONOMOUS_TEACHING_INTELLIGENCE_CONTRACT.md with the corrected status.

**Next:** preserve the working word-boundary pipeline and design a grapheme-safe, language-aware board-fragment timeline; do not rewrite the player wholesale.


### Batch 170 — 31 cross-discipline helper implementation audit

**Status: STATIC SOURCE REVIEW COMPLETED; NO BENCHMARK OR CODE CHANGE**

- Document 170 reviews all 31 helper handlers, including formulas, input limits, complexity and domain limitations.
- Confirmed a cardinality risk in categorical_crosstab: 10,000 records can still produce up to 10,000×10,000 output cells because row/column cardinality is uncapped.
- Confirmed a normalization collision in shannon_diversity: distinct category keys that strip to the same label overwrite instead of aggregate/reject.
- D'Hondt and largest-remainder use exact integer comparisons, but vote integer size and tie-break policy are not bounded/explicit.
- Financial ratios reject COGS above revenue, excluding negative gross-margin periods; thermal expansion disallows negative coefficients.
- IRAC/argument structure fields can be labelled complete when merely non-empty; chronology duplicate-date detection is O(n²) at a 500-event cap.
- Other helper implementations have useful bounded inputs, assumptions and limitations that should be preserved.
- No tests were added/run and no helper was routed or promoted.

**Next:** design bounded fixes for crosstab/Shannon/vote allocation and independent formula fixtures before any of the 31 helpers enter learner-facing routing.


### Batch 171 — helper P0 remediation contract

**Status: DESIGN CONTRACT COMPLETED; POLICY VALUES REQUIRE OWNER APPROVAL**

- Document 171 defines preflight cell/category caps for crosstab before dense matrix allocation, including a sparse alternative without silent truncation.
- It defines explicit reject-vs-aggregate behavior for Shannon normalized-key collisions and requires count/total numeric bounds.
- It preserves exact D'Hondt/largest-remainder integer arithmetic while requiring explicit vote digit limits, exact output serialization and visible tie-break policy.
- It adds independent oracle and adversarial test-vector plans for all three areas.
- It deliberately does not choose max_dense_cells, category normalization policy, vote digit limits or jurisdiction tie rules without owner/domain approval.
- No implementation or test was added.

**Next:** review these policy choices, then implement each bounded fix in an isolated PR with oracle and resource tests before exposing helpers through the learner route.


### Batch 172 — 27 direct capability implementation audit

**Status: STATIC SOURCE REVIEW COMPLETED; NO BENCHMARK OR CODE CHANGE**

- Document 172 reviews all 27 direct subject-capability declaration pairs.
- Mathematics linear_equation is a restricted single-variable polynomial solver through degree four, not a linear-only solver.
- Statistics grouped tests can admit up to 10 million values across 100 groups; binomial trials and distribution integer parameters lack practical magnitude caps.
- MIDI pitch can return Infinity for a very large finite tuning value because the derived frequency is not checked.
- Astronomy's period equation uses central mass only despite a general two-body label.
- Chemistry equilibrium is limited to three Cantera gas mechanisms; reaction balancing is neutral-formula-only.
- Biology's two-million-base cap can produce multi-megabyte output; Geography polygon area lacks self-intersection validation.
- English spaCy model selection is caller-controlled and loaded per request; Python static analysis is a bounded heuristic, not a security or SQL analyzer.
- No direct engine was changed, benchmarked or promoted to oracle-verified.

**Next:** build bounded statistics tests, clarify scientific model scopes, and add independent oracle fixtures before broad learner-route exposure.


### Batch 173 — Statistics aggregate resource and oracle audit

**Status: SIX-CAPABILITY SOURCE/TEST AUDIT COMPLETED; NO BENCHMARK**

- Document 173 audits descriptive_statistics, frequency_table, pearson_correlation, one_sample_t_test, probability_distribution and hypothesis_test.
- Grouped ANOVA/Kruskal can accept up to 100 groups × 100,000 values each because only per-group caps exist; aggregate sample count is not bounded.
- binomial_exact trials and probability-distribution integer parameters have no practical maximum.
- Descriptive multimode and frequency_table can each emit up to 100,000 values/rows.
- Tests cover all 16 distribution names and selected analytic vectors, but hypothesis-test families mostly assert p-value range and execution success rather than independent expected statistics.
- one_sample_t_test is duplicated in the standalone capability and hypothesis_test path with overlapping but non-identical output semantics.
- No SciPy version, oracle dependency or numeric cap was changed.

**Next:** define aggregate sample and output bounds from measured RSS/CPU, then add R/high-precision reference fixtures before routing statistics capabilities to learners.


### Batch 174 — Supabase migration, RLS and subject taxonomy audit

**Status: REPOSITORY MIGRATION/API AUDIT COMPLETED; LIVE PROJECT NOT INSPECTED**

- Document 174 finds the API persists 25 subject keys while database CHECK constraints in the ten migrations allow only 13 original subjects plus general. The 12 newer subjects fail authenticated learning_sessions persistence and assessment/mastery writes.
- The core RLS hardening migration creates policies but does not explicitly ENABLE ROW LEVEL SECURITY on core student tables; it grants SELECT on six tables without defining SELECT-own policies in the visible migration set.
- The repository contains no initial schema baseline, no ALTER DEFAULT PRIVILEGES policy, no Storage bucket/policy migration and no pgTAP migration suite.
- The rate-limit RPC was moved from public.api_rate_limits to private.api_rate_limits, but the old public table remains and the private table has no retention cleanup.
- The lesson persistence path inserts learning_sessions then activity_events in separate requests; a second-step failure can return an error after the session has committed.
- Assessment API ownership checks are present; assessment_questions is service-role-only in the migrations. Live RLS/default ACL/grants still require read-only inspection.
- No SQL, migration, database, Storage or API code was changed.

**Next:** obtain read-only Supabase access, inspect live RLS/default ACL/grants/function ACL/Storage/migration history, then prepare a separate migration proposal for the 25-subject constraint mismatch.


### Batch 175 — 25-subject database taxonomy reconciliation design

**Status: MIGRATION DESIGN COMPLETED; LIVE PREFLIGHT AND OWNER DECISION PENDING**

- Document 175 defines the exact 25 product subject keys plus reserved general.
- It compares three database enforcement patterns: generated CHECK constraints, a subject_catalog table with foreign keys, and a shared SQL validation function.
- It specifies read-only preflight for all subject-bearing tables, existing values, CHECK constraints, nulls and unexpected legacy keys.
- It defines authenticated lesson persistence and assessment/mastery tests for all 25 subjects, plus negative and rollback tests.
- It does not choose a schema pattern or write migration SQL; live data and owner approval are required first.

**Next:** inspect the actual Supabase project read-only, then select the taxonomy source-of-truth pattern and write a separate migration proposal.


### Batch 176 — integrated P0 dependency graph and execution sequence

**Status: CROSS-SYSTEM PLAN COMPLETED; NO IMPLEMENTATION APPROVAL**

- Document 176 consolidates Batches 154–175 into a dependency graph and 12 ordered tasks.
- It makes docs PR review and live read-only Supabase inspection the first gates.
- It separates subject taxonomy, PR-0 capability schema, independent oracles, resource profiles, learner release contract, voice synchronization, voice job durability, curriculum evidence and load testing.
- Each task has prerequisites and acceptance criteria; unknown live state and missing owner approval are explicit stop conditions.
- No implementation, SQL or deployment is authorized by this planning document.

**Next:** review the documentation PR, then obtain read-only Supabase access and complete Task 1 before proposing any database migration.


### Batch 177 — official Supabase security guidance cross-check

**Status: PRIMARY DOCUMENTATION CROSS-CHECK COMPLETED**

- Cross-checked the RLS and default-ACL findings against current Supabase RLS/Securing your API/Database Functions documentation and PostgreSQL ALTER DEFAULT PRIVILEGES reference.
- Confirmed that grants and RLS are separate controls, policy creation does not enable RLS or revoke grants, and new public objects may receive default Data API privileges on existing projects.
- Confirmed SECURITY INVOKER is the preferred default and SECURITY DEFINER functions require a pinned search_path and schema-qualified references.
- Added the official source links and scope qualification to document 174.
- No live project state or SQL mutation is claimed.
