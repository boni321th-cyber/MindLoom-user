# Autonomous Universal Teaching Intelligence — Architecture Crosswalk & Gap Audit

**Audit branch:** `quality/fix-lesson-fixture-board-rhythm-ci`  
**Audit basis:** repository source at the branch head inspected for this report.  
**Purpose:** map the six-layer blueprint to existing implementation, identify evidence-backed gaps, and sequence the next work without duplicating existing components.

## Executive finding

MindLoom already contains meaningful components across all six layers, but the six-layer architecture is **not yet an integrated, validated end-to-end teaching system**. Existing modules must not be mistaken for completed capabilities merely because a class, adapter, optional dependency, or prompt exists.

This is a code-structure audit, not a learning-outcome study. It does not establish that learners retain more, transfer knowledge, or outperform an alternative tutor.

## Six-layer implementation crosswalk

| Blueprint layer | Existing evidence | Current assessment | Main gap to close |
|---|---|---|---|
| 1. Presentation & Multimodal Canvas | `web/src/app/lesson-voice.mjs` implements lesson speech configuration, text-unit progression, speech progress mapping, and a speech controller. `src/engines/voice_engine.py` prepares and generates voice output. | **Partially implemented** | Browser speech progress is not proof of robust word-level neural timestamps across devices. Validate Bangla prosody, interruption/resume, caption behavior, board synchronization, low-bandwidth and mobile WebView cases. Math speech needs an explicit semantic pipeline and tested Bangla verbalizer; do not claim SRE integration without code evidence. |
| 2. Pedagogical Control & Dialogue Orchestrator | `src/teaching_strategy.py` selects topic-independent strategy families. `src/learner_context.py` summarizes learner signals. `src/ai_engine.py` injects the strategy decision into lesson generation. | **Partially implemented** | Strategy selection is not yet a complete pedagogical state machine. Dynamic example fading, ICAP engagement state, anti-crutch policy enforcement, misconception diagnosis, learner-paced dialogue, and evidence-backed mastery transitions need explicit contracts and tests. |
| 3. Adaptive Student Modeling | `src/engines/learning_analytics.py` contains consent-gated cohort mastery estimation through optional pyBKT, drift monitoring through River, and calibration evaluation. Existing assessment/mastery migrations and learner context provide additional signals. | **Partially implemented; isolated analytics** | Cohort estimation is not a validated per-learner hierarchical BKT with forgetting. FSRS scheduling, prerequisite-aware skill graph, calibration by learner/skill, cold-start policy and a production-safe consented event pipeline are not established by the inspected modules. Keep pyBKT/River optional and worker-isolated until real-data and package execution evidence exists. |
| 4. 25 Subject Engines & Tool Orchestrator | Subject engine modules exist under `src/engines/`. `engine_registry.py` registers named capabilities; `question_router.py`, `task_planner.py`, and `execution_orchestrator.py` have distinct routing, planning, and execution responsibilities. Mathematics, Physics, Chemistry and Biology modules contain concrete operation handlers. | **Substantial foundations; coverage and integration unproven** | A module count is not proof of 25 complete engines. Build a generated capability inventory from each real `capability_manifest()`, map capabilities to executable handlers and independent oracles, then test cross-subject routing and failure paths. WASM/Pyodide and server sandbox routing need measured device, security, memory and cost evidence before adoption. |
| 5. Independent Quality Verification Layer | `src/engines/lesson_quality_gate.py` checks generated lesson structure and board-backed steps. `execution_orchestrator.py` uses an output validator. CI includes scientific-reference oracle and pronunciation workflows. | **Partially implemented** | Structural lesson validation is not truth verification or pedagogical verification. Each capability needs an independent oracle where feasible, provenance and tolerance contracts, a fail-closed mismatch path, anti-crutch checks, accessibility/math-speech QA, and calibration/equity monitoring. LLM self-critique must never be treated as independent verification. |
| 6. Knowledge Graph & Telemetry Store | Existing Supabase assessment/mastery/recommendation migrations, learner-context summaries and learning analytics provide partial foundations. | **Partially implemented** | No evidence in this audit establishes a complete curriculum dependency graph, pseudonymous event schema, retention/transfer outcome store, student-level leakage-safe benchmark pipeline, or subgroup audit pipeline. Consent, data minimization, deletion/retention policy and age-appropriate protections must be specified before collecting additional data. |

## Existing component boundaries to preserve

- `QuestionRouter`: validate and route the learner request.
- `TaskPlanner`: form a constrained execution plan from a successful route.
- `ExecutionOrchestrator`: execute registered capabilities and validate their outputs.
- `TeachingStrategySelector`: choose a pedagogical strategy from intent and bounded learner evidence.
- `LearnerContext`: provide a compact, privacy-conscious summary of learner history.
- `LessonQualityGate`: reject structurally unusable generated lesson payloads.

Do not collapse these into one large engine or create parallel replacements. Add orchestration contracts only where the existing boundaries demonstrably do not cover a requirement.

## Evidence and non-claims

The inspected code supports the existence of the components and responsibilities named above. It does **not** by itself support the following claims:

1. All 25 subject engines have complete, production-grade coverage.
2. Every scientific operation is independently verified.
3. MindLoom has a production-ready hybrid BKT + FSRS student model.
4. Voice-to-board synchronization is word-timestamp accurate on all supported mobile browsers.
5. The system reliably detects misconceptions rather than merely recording wrong answers or error labels.
6. MindLoom improves delayed retention, independent mastery, transfer, motivation, or equity.

These require capability-level tests, real package execution, device testing, independent reference data, and learner studies.

## Prioritized implementation sequence

### P0 — Finish current CI verification
- Wait for all jobs on the latest branch head to finish.
- Inspect and fix any failing job using its actual logs.
- Do not treat skipped topic benchmarks as passing benchmark evidence.
- Keep merge and deployment blocked until explicitly approved.

### P1 — Capability coverage and oracle inventory
- Read each registered subject engine's actual `capability_manifest()`.
- Generate a capability matrix with: subject, capability, handler, required inputs, output schema, optional dependency, independent oracle, reference requirement, and test status.
- Distinguish implemented, partially implemented, unavailable, and unverified capabilities.
- Use runtime topics only as evaluation inputs; never add topic presets to engines.

### P2 — Pedagogical control contracts
- Specify an explicit learner-session state machine and allowed transitions.
- Add anti-crutch policy checks for answer withholding, graduated hints, and independent attempt opportunities.
- Implement dynamic example fading from verified learner evidence, with novice-safe fallback.
- Build misconception diagnosis as a hypothesis-and-discriminating-question process; do not infer a misconception from one wrong answer.

### P3 — Student model correctness
- Audit the existing assessment event schema and skill tagging first.
- Define per-skill BKT parameters, forgetting assumptions, cold-start priors and calibration requirements.
- Evaluate FSRS as a separate review scheduler, not as a replacement for knowledge tracing.
- Do not train or tune on fabricated learner histories. Require consented, appropriately governed data.

### P4 — Voice and multimodal reliability
- Measure actual browser/device support and failure modes.
- Define a provider-neutral audio response contract with word/segment timestamps, cancellation, resume and fallback semantics.
- Test Bangla normalization and prosody with human-reviewed reference utterances across bn-BD/bn-IN where supported.
- Treat MathJax/SRE language support and multi-letter identifier pronunciation as explicit capability gates, not assumptions.

### P5 — Independent learning-outcome benchmark
- Pre-register outcome definitions and comparison conditions.
- Use student-level splits and leakage audits.
- Measure unassisted mastery, delayed retention (at least 1 day and 1 week initially), near/far transfer, time-on-task and cognitive load.
- Report subgroup results only when sample sizes and privacy protections make them responsible.
- Keep immediate AI-assisted task completion separate from independent learning gain.

## Definition of done

A blueprint layer is not “complete” because code exists. Completion requires:
1. A documented contract and bounded failure behavior.
2. Real implementation connected to the intended user path.
3. Tests exercising actual integration paths.
4. Independent oracle or human-reviewed evidence appropriate to the capability.
5. Resource, privacy and security review.
6. No unsupported claims about learner outcomes.

**No new dependency is approved by this audit.** Prefer existing libraries and lazy optional integrations. All new work must remain within the free-tier/$0 operating constraint unless the user explicitly changes that constraint.
