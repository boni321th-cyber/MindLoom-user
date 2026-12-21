# MindLoom Teaching Intelligence — Engineering Specification and Repository Gap Audit

**Audit date:** 2026-12-21  
**Audited repository:** boni321th-cyber/MindLoom-user  
**Audited source branch:** quality/optional-diagnostic-and-topic-cleanup  
**Audited source commit:** 1fea5c172da50cd7e62a87c21b144fb0aeab337e  
**Document branch:** research/teaching-intelligence-spec  
**Scope:** Teaching Strategy Selection, Misconception Detection, Lesson Quality Evaluation, Long-Term Learning, and Autonomous Self-Improvement.

This document records a code-level inspection of the GitHub repository and defines the target engineering contract. It does not claim that the proposed capabilities have been implemented. The audit used repository source, migrations, tests, documentation and the latest GitHub Actions evidence available for the audited branch. No production database, learner records, live provider account or deployed runtime was accessed.

## 1. First-principles decisions

1. MindLoom's goal is demonstrated learner capability, not merely fluent lesson generation or successful UI rendering.
2. A teaching strategy is selected from the task, prerequisite structure, learner evidence and constraints. No single method is universally optimal.
3. A wrong answer is evidence to investigate, not proof of a misconception.
4. Lesson structure, factual correctness, pedagogical quality and learning gain are separate claims and require different evidence.
5. Recall, understanding, retention and transfer are separate outcomes.
6. An AI-generated explanation or self-score cannot independently certify its own correctness or effectiveness.
7. Shared teaching intelligence belongs above the 25 subject engines. Subject engines remain topic-independent and expose reusable domain capabilities; topics are runtime inputs and evaluation cases only.
8. Learner modelling must be consent-aware, owner-scoped, data-minimized and explainable. A probability estimate is not a diagnosis or a fixed learner label.
9. No new dependency or external service is justified until a measured requirement cannot be met safely by existing code.
10. First-Principles Thinking and Iterative Thinking are mandatory: research → identify → hypothesis → smallest safe change → execute → independently verify → evaluate → document → next iteration.

## 2. Repository audit summary

### 2.1 Capability status

| Capability | Status | Evidence and limitation |
|---|---|---|
| Teaching Strategy Selection | Partially implemented | Question intent, subject practice guidance and learner-context signals influence the generated prompt. There is no explicit strategy candidate evaluation, strategy decision record or feedback-driven selector. |
| Misconception Detection | Partially implemented | Assessment error codes and recurring error counts are stored and summarized. The system does not yet establish a root cause from learner reasoning or run a discriminating diagnostic sequence. |
| Lesson Quality Evaluation | Partially implemented | A deterministic lesson-shape gate and a mechanical benchmark exist. A 16-dimension human rubric is available but unscored by automation. Factual accuracy and actual learning gain are not established by the structure score. |
| Long-Term Learning | Partially implemented | Cumulative assessment accuracy/mastery and threshold-based recommendations exist. There is no end-to-end delayed retrieval schedule, retention event lifecycle or transfer measurement. |
| Autonomous Self-Improvement | Missing as an end-to-end workflow | River ADWIN can report response-distribution drift, but there is no verified teaching-failure attribution, controlled strategy experiment, independent promotion gate or approved release/rollback loop. |

“Partially implemented” means a real supporting component exists, not that the complete capability is production-integrated or validated.

### 2.2 Evidence inspected

- **Learner context:** src/learner_context.py summarizes same-subject low mastery, confident skills and recurring error labels. api/index.py loads these signals for authenticated learners and passes them into lesson generation. src/ai_engine.py instructs the model to adapt explanations to those signals. This is prompt-level personalization, not a measured strategy-selection algorithm.
- **Task planning and execution:** src/engines/question_router.py defines subject/capability input contracts; src/engines/task_planner.py creates an advisory plan; src/engines/execution_orchestrator.py executes registered capabilities and validates their outputs. These are distinct responsibilities and should not be collapsed into one module.
- **Misconception signals:** the assessment pipeline stores categorized error codes and cumulative occurrences. build_learner_context summarizes repeated codes. A count such as “concept” or “calculation” does not by itself reveal the learner's underlying mental model.
- **Lesson gate:** src/engines/lesson_quality_gate.py validates payload shape, spoken text, board content, line limits and graph-expression presence. It does not verify the truth of natural-language claims or whether a learner learned.
- **Benchmark:** tests/subject_topic_benchmark.py checks lesson structure mechanically and provides a 16-dimension human-review template. Its own documentation explicitly distinguishes structure from factual accuracy and learning gain.
- **Assessment and mastery:** Supabase migrations 20261216050000_mindloom_assessment_mastery_pipeline.sql and 20261216050500_mindloom_adaptive_recommendations.sql store questions, attempts, skill mastery, error patterns and recommendations. The current mastery score is cumulative correctness percentage, with threshold-based practice/advance recommendations. It is not a delayed-retention estimate.
- **Learning-science adapters:** src/engines/learning_analytics.py contains consent-gated pyBKT cohort estimation, River ADWIN response-shift monitoring and held-out probability calibration metrics. docs/SHARED_LEARNING_ANALYTICS.md correctly states that these adapters do not read Supabase, persist events, expose an API route or change a learner path. They are designed for isolated workers.
- **Optional dependencies:** requirements-optional/learning-science.txt lists pyBKT and River. These are not part of the lightweight API requirements. The adapter tests use test doubles for pyBKT and River; this proves adapter contracts, not real-package execution or production integration.
- **Privacy:** the learning analytics adapter requires explicit consent and pseudonymous/opaque identifiers. The caller still owns authorization, retention, deletion and permitted persistence.

### 2.3 Duplicate, hardcoding and architecture observations

- No evidence was found that the five new capabilities should become five more subject engines. They should be shared services orchestrated around GlobalCore.
- QuestionRouter, TaskPlanner and ExecutionOrchestrator have different contracts; their existence is not, by itself, duplication.
- The English/Bangla vocabulary task detector is a narrow task-specific branch in the lesson generator. It is not a curriculum bank, but future task-specific branches must not grow into topic-specific engine logic. Prefer explicit task/capability metadata when extending it.
- Existing learning-science documentation is split by purpose: SHARED_LEARNING_ANALYTICS documents adapter contracts; ADVANCED_LEARNING_TOOLING gives a broader optional-worker overview. Keep these complementary rather than copying the same implementation details into multiple files.
- Do not delete code based on naming similarity. Trace imports, runtime call sites, tests, dynamic references and deployment entry points first.
- The current 25-engine routing and capability contracts are topic-independent in the inspected architecture. Continue to keep topic examples in ephemeral evaluation fixtures, not engine state or manifests.

## 3. Target architecture

The five capabilities are shared cross-subject services. They are not subject engines and must not contain topic/chapter/curriculum registries.

Student request + current interaction
→ Question understanding and task/capability routing
→ Learner evidence and prerequisite context
→ Teaching Strategy Selector
→ GlobalCore + relevant subject capability execution
→ Lesson generation and multimodal presentation
→ Structural, factual and pedagogical quality gates
→ Learner response and misconception diagnosis
→ Immediate understanding and independent transfer checks
→ Delayed retrieval and retention events
→ Teaching failure analysis
→ Controlled improvement experiment
→ independent evaluation and human approval
→ updated strategy policy, with rollback available.

The selector may choose among general teaching approaches such as concept-first explanation, worked example, guided practice, inquiry/prediction, visual representation, analogy with explicit limits, compare/contrast, procedural demonstration, retrieval practice or cumulative review. These are strategy families, not topic templates. Selection must be based on task features and observed evidence.

## 4. Engineering contracts

### 4.1 Teaching Strategy Selection

**Inputs**
- Validated task intent and route.
- Subject capability metadata and task type.
- Required prerequisite identifiers, if known from verified knowledge/capability metadata.
- Learner's declared level and relevant, consented learning evidence.
- Recent response evidence and the current device/language/accessibility constraints.

**Output**
- strategy identifier and version;
- selection rationale codes and evidence references;
- target learning objective;
- prerequisite bridge, if required;
- chosen representations and scaffolding level;
- checkpoint type and expected evidence;
- fallback strategy if the learner remains confused;
- calibrated confidence and explicit limitations.

**Rules**
- Start with a small deterministic policy using transparent features; do not introduce reinforcement learning or a complex bandit before sufficient real outcome data exists.
- A language model may propose candidates, but policy constraints and evidence decide what can be selected.
- Adapt after meaningful learner evidence, not merely because the learner clicked “next”.
- Never assume a fixed learning style or infer ability from one response.
- Preserve the user's current question and requested depth.

**Acceptance**
- The same task with different relevant prerequisite evidence can yield a justified strategy change.
- The selector records why it selected the strategy.
- Unsupported or missing learner signals result in a safe general strategy, not fabricated personalization.
- Tests cover all 25 subject contexts through generic task/capability descriptors without embedding topic lists in engines.

### 4.2 Misconception Detection

**Inputs**
- Question, learner answer and available reasoning/work steps.
- Expected result, deterministic oracle output or reviewed reference when available.
- Relevant prerequisite and prior attempt evidence.
- Assessment item provenance and rubric.

**Candidate classifications**
- conceptual model error;
- prerequisite gap;
- procedural/sequence error;
- calculation or transcription slip;
- unit/notation error;
- incomplete reasoning;
- ambiguous question or insufficient evidence;
- correct answer with invalid reasoning.

**Output**
- candidate cause(s), not an absolute diagnosis;
- supporting and contradicting evidence;
- confidence and alternative hypotheses;
- next discriminating question or small diagnostic task;
- targeted correction strategy;
- evidence needed to confirm improvement.

**Rules**
- One wrong answer is insufficient for a stable misconception label.
- Distinguish a slip from a conceptual error.
- If the reasoning is unavailable or the item is ambiguous, ask for clarification rather than infer a cause.
- Do not expose stigmatizing labels to the learner.
- Preserve the original answer and diagnosis provenance for audit, subject to privacy/retention policy.

**Acceptance**
- A diagnostic case suite includes near-miss answers, slips, missing prerequisites, ambiguous prompts and correct answers with faulty reasoning.
- Each diagnosis is checked against independently authored expert labels or an adjudicated rubric.
- Confidence calibration and false-positive rates are reported; “unknown” is a valid outcome.

### 4.3 Lesson Quality Evaluation

Use separate gates; do not collapse all dimensions into one opaque score.

1. **Structural gate:** valid schema, bounded steps, meaningful board content, voice/board alignment and safe rendering.
2. **Domain correctness gate:** deterministic calculations against independent oracles; scientific claims against trusted references; source support where the lesson depends on supplied material.
3. **Pedagogical review:** correctness, completeness, clarity, prerequisite coverage, reasoning validity, cognitive load, misconception handling, active retrieval, transfer prompt, language naturalness and multimodal alignment.
4. **Learner outcome:** independent assessment before/after teaching, delayed recall and novel transfer tasks.

A critical factual or safety error blocks release even if other scores are high. Human rubric scores must be recorded with reviewer identity/role, rubric version, evidence and adjudication state. LLM-as-judge may triage or provide a secondary signal but cannot be the sole correctness oracle.

**Acceptance**
- Structural score is explicitly labelled structural-only.
- Every factual claim requiring verification has a reference/oracle status or is marked unverified.
- Human rubric has completed scores for sampled lessons before a quality claim is made.
- Learning gain is reported separately from lesson quality and includes sample size, comparison design and uncertainty.

### 4.4 Long-Term Learning

**Event contract**
- pseudonymous learner reference;
- opaque skill identifier;
- event type: initial check, practice, retrieval, delayed recall, transfer;
- event time and sequence;
- item/version provenance;
- response and correctness evidence;
- hint/scaffold exposure;
- elapsed response time only where justified;
- consent and retention metadata.

**Learning states**
- immediate performance;
- current estimated mastery with uncertainty;
- delayed recall performance;
- transfer performance;
- last evidence time and next review due time.

**Rules**
- Keep recall, understanding, retention and transfer separate.
- Use retrieval practice and spaced scheduling only when appropriate for the skill and assessment type.
- Schedule from actual performance and uncertainty; do not hardcode a universal day-1/day-3/day-7 timetable.
- Respect the existing product rule: no forced diagnostic before a lesson; the assessment gate remains after lesson completion.
- pyBKT is an optional cohort knowledge-tracing candidate, not a requirement for every learner or request. Validate data volume, calibration and subgroup performance before use.
- River ADWIN is a response-distribution shift alert, not a forgetting detector.
- A lightweight deterministic scheduler may be sufficient initially; add a package only after comparative evaluation demonstrates a benefit.

**Acceptance**
- A learner can complete a lesson, return after a delay, perform a retrieval task and attempt a genuinely new transfer task.
- Review scheduling is persisted and idempotent.
- No synthetic learner histories are used to create model confidence.
- Learners can access, correct where applicable, and delete retained learning data according to the privacy policy.

### 4.5 Autonomous Self-Improvement

**Loop**
1. Detect a verified failure signal.
2. Gather relevant session, lesson, strategy and assessment provenance.
3. Separate content failure, strategy mismatch, prerequisite gap, ambiguous assessment and provider/runtime failure.
4. Form a falsifiable improvement hypothesis.
5. Create a versioned candidate strategy/prompt/configuration.
6. Evaluate on held-out cases and independent oracles.
7. Compare against a fixed baseline and check regressions across subjects, levels and languages.
8. Obtain human approval.
9. Release gradually with monitoring and rollback.
10. Re-evaluate real learner outcomes after deployment.

**Hard safety boundaries**
- The system must not rewrite subject-engine code, modify production prompts or deploy a policy automatically.
- The system cannot use its own unverified judge score as the only success criterion.
- No experiment may train and evaluate on the same learner outcome.
- Preserve baseline, candidate, dataset split, model/prompt version, metrics, reviewer and decision.
- Stop/rollback on critical correctness regressions, privacy failures or material subgroup harm.

**Acceptance**
- Every improvement has a reproducible experiment record.
- Held-out evaluation and independent evidence are mandatory.
- Human approval is required for production promotion.
- Rollback is tested before the first autonomous improvement experiment is enabled.

## 5. Data ownership and service boundaries

Proposed logical records (not yet database migrations):
- StrategyDecision
- LearnerAttemptEvidence
- MisconceptionHypothesis
- LessonQualityEvaluation
- RetrievalSchedule
- LearningOutcome
- TeachingFailure
- ImprovementExperiment
- ImprovementApproval

Reuse the existing Supabase assessment/session/mastery/error/recommendation tables where their semantics genuinely match. Do not overload cumulative correctness percentage as delayed retention. Add new tables only after event ownership, RLS, consent, retention, idempotency and deletion semantics are specified.

The public FastAPI request path should remain lightweight. pyBKT fitting, stream monitoring, cohort evaluation and improvement experiments belong in bounded workers. Existing Redis/job infrastructure may be reused if the task is asynchronous; no additional managed service is required by this specification.

## 6. Dependency decision

**No new package is approved by this audit.**

| Existing package/tool | Decision |
|---|---|
| pyBKT | Keep optional; evaluate only in isolated worker with real-package integration and representative consented sequences. |
| River ADWIN | Keep optional; use only as a response-shift signal with context review. |
| pandas | Required by the current pyBKT adapter import path; verify dependency closure and pinning in the learning-science worker profile. |
| Supabase/Postgres | Reuse for owner-scoped durable learning records and scheduled review metadata after schema/RLS design. |
| Redis/job queue | Reuse existing infrastructure for asynchronous worker coordination where needed; not a new learning-science dependency. |
| LLM provider | Existing provider abstraction may generate candidate strategies/diagnostic hypotheses; it is not an independent correctness oracle. |

Do not install pyBKT, River, pandas, model weights or other heavy libraries in the default API runtime. Package discoverability is not execution proof. A real worker job must import and execute the package, record version/runtime and validate output.

## 7. Verification plan

### Unit and property tests
- Input validation, consent, pseudonymization and data limits.
- Strategy decisions are deterministic for fixed policy/version/input.
- No topic/chapter data is registered in subject engines.
- Misconception hypotheses retain evidence and allow unknown/ambiguous outcomes.
- Quality gates distinguish structure from correctness and outcome.
- Schedulers handle missing, delayed, repeated and out-of-order events.
- Improvement experiments enforce train/validation/held-out separation.

### Integration tests
- Authenticated learner evidence is owner-scoped.
- Guest lessons do not persist learner profiles or progress.
- Completed-lesson assessment rules remain enforced.
- Supabase RLS and server-only write boundaries remain intact.
- Worker queue retry/idempotency and bounded resource behavior are verified.
- Real pyBKT and River packages execute in the isolated worker CI job.

### Independent evaluation
- Math/science results use independent libraries or trusted reference values where applicable.
- Conceptual misconception labels use independently authored/adjudicated cases.
- Human reviewers assess sampled lessons with a versioned rubric.
- Learner outcome studies use independent pre/post, delayed and transfer measures; report sample size, attrition, confidence intervals and subgroup results.

### Browser and learner experience
- The board remains a clean writing surface.
- Spoken narration adds explanation rather than reading board text.
- Strategy changes do not interrupt voice/board synchronization.
- The learner can ask for clarification at a specific lesson step.
- No forced pre-lesson quiz is introduced.
- The test action remains unavailable until the lesson is complete.

## 8. Implementation sequence

1. **Baseline and contracts:** freeze current behavior, document event semantics, define strategy and diagnosis schemas, preserve current authentication/guest behavior.
2. **Strategy selection v1:** build a shared, explainable deterministic selector using task intent and verified learner context; do not yet train an adaptive policy.
3. **Misconception diagnosis v1:** collect reasoning evidence, classify candidate error causes, ask discriminating follow-up questions and measure false positives.
4. **Quality evaluation v1:** connect structural gate, domain oracles and completed human rubric; keep outcome metrics separate.
5. **Retention and transfer v1:** persist delayed retrieval and novel transfer events, then evaluate a simple adaptive schedule.
6. **Improvement experiment framework:** version hypotheses and candidates, run held-out/regression evaluation, require approval and test rollback.
7. **Controlled pilot:** only after the above gates pass, enable for a small consenting cohort and monitor real outcomes.

Each phase must be a small reviewable batch with tests, evidence and README/doc updates. Do not begin later phases by assuming earlier ones passed.

## 9. Current CI evidence and blocking issue

For audited commit 1fea5c172da50cd7e62a87c21b144fb0aeab337e, GitHub Actions run 50732482127 completed with overall failure:
- scientific-reference-oracles: success;
- language-pronunciation: success;
- web-build: success;
- unit-tests: failure; 12,814 tests ran, 3 failures and 13 skipped;
- topic-benchmark: skipped.

The three reported unit-test failures were:
1. tests/test_assessment_generation_reuse.py — two cases received HTTP 409 instead of the expected success/provider-unavailable status because the fixture lesson contains a spoken step but no required board/draw payload; the lesson quality gate rejects it before the test reaches the intended reuse/provider path.
2. tests/test_teacher_board_rhythm.py — the test expects an exact prompt sentence that is not present in the actual prompt generated by the audited commit. Reconcile the test with the intended contract or restore the required wording; do not weaken the pronunciation correctness requirement.

These are existing branch CI failures, not caused by this documentation change. They must be fixed and rerun before any implementation PR is considered ready. A passing web build or scientific oracle job does not override the failing unit-test job.

## 10. Immediate next engineering batch

Before implementing a new model:
1. Repair the three CI failures with valid fixtures and an explicit prompt contract.
2. Add a real-package isolated CI job for pyBKT/River (the current adapter tests use doubles).
3. Define versioned StrategyDecision and MisconceptionHypothesis contracts.
4. Build strategy selection v1 and diagnostic test cases with independent expected labels.
5. Only then connect learner events and quality evaluation to production flows.

**No production deployment, merge, schema migration or automatic learner-data collection is authorized by this document.**
