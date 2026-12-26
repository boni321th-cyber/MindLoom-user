# MindLoom Subject Engine and Deployment Status

## Current source architecture (repository snapshot)

- GlobalCore registers **25 dedicated, lazily loaded subject engines**.
- The shared Global AI contexts are general and science; they are not additional subject engines.
- Subject engines expose reusable capability declarations. Registration does not imply broad subject expertise or complete learner-facing routing.
- Shared capabilities such as safe arithmetic, symbolic math, graph rendering, voice, document ingestion, retrieval and validation are tools, not extra subject engines.
- Subject selection changes the domain context. It does not automatically select a specific deterministic capability.
- No topic/chapter/curriculum hierarchy is hardcoded inside Subject Engine implementations.

## Capability and execution status

- Static source inventory: **58 subject-specific capability declarations** across 25 engines.
- Direct deterministic execution matrix: **55 test cases** through GlobalCore.route.
- Three declarations are absent from that matrix: Chemistry molecule_analysis, Chemistry chemical_equilibrium and Statistics one_sample_t_test.
- Direct execution does not establish QuestionRouter/TaskPlanner/ExecutionOrchestrator/Validator end-to-end routeability.
- QuestionRouter has a separate hardcoded policy list; EngineOutputValidator has a separate hardcoded allowlist. These are not yet generated from one canonical typed contract.
- Capability catalogue currently reports declarations_only; input/output schemas and resource profiles are not complete.
- See architecture/206 and architecture/207 for the exact inventory and proposed dispositions.

## Production application structure

- Next.js frontend in app/.
- FastAPI serverless entry point in api/index.py.
- Vercel routes /api/* to FastAPI.
- GlobalCore lazily creates subject engines.
- Supabase stores authenticated learner sessions, assessments and progress; guest lesson generation is not persisted as a student session through the normal lesson path.

## Persistence compatibility warning

The checked-in Supabase migrations constrain learning_sessions, assessment_questions, assessment_attempts, skill_mastery, error_patterns and learning_recommendations to 13 subject IDs plus general. Twelve newer subject IDs are absent from those migration definitions. Live Supabase constraints were not queried in this audit; do not claim production state from repository migration files alone.

## Automated validation and evidence limits

- GitHub Actions runs Python standard-library tests and a Next.js production build.
- tests/test_subject_engine_capability_matrix.py contains 55 direct execution cases.
- tests/subject_topic_benchmark.py contains 145 ephemeral prompts across 25 subject contexts and exercises the shared AIEngine.generate_lesson, not direct subject-engine lesson execution.
- The benchmark's automated score is structural only; human expert review and learner outcome studies are separate.
- Test-source inspection is not a fresh test run. Report test status only from an actual completed CI run and reviewed artifacts.

## Research and release gate

Architecture work remains IN_RESEARCH / DRAFT on docs/mindloom-architecture-plan. No source implementation, database migration, merge or deployment is authorized by this documentation branch. Do not merge or deploy until architecture approval, source parity and migration rehearsal are complete.
