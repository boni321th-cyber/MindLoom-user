# Engine and deployment status

## Repository engine architecture

This section describes the repository code, not an assertion that every change is already running in production.

- `GlobalCore` registers 25 topic-independent subject engines and loads engine implementations lazily.
- The API lesson path uses `QuestionRouter`, `TaskPlanner` and `ExecutionOrchestrator`. `QuestionRouter` derives subject IDs/aliases from `GlobalCore`, classifies first, then sends only the selected subject's live manifest to a second low-token capability-selection call for structured tasks; conceptual questions skip that call and use `domain_query`. The orchestrator dispatches only manifest-declared capabilities through `GlobalCore.route`.
- `AIEngine` remains the shared lesson-generation model. Subject-engine execution and AI-generated teaching quality are separate evidence layers.
- `tests/test_subject_engine_capability_matrix.py` exercises 58 deterministic capability calls across all 25 registered subject engines.
- `tests/test_subject_engine_independent_oracles.py` contains 61 tests: independent expected-value/invariant checks cover all 58 capability-matrix entries plus the separate Statistics `one_sample_t_test`; two additional tests reject arbitrary code execution at expression-parser boundaries.
- The current Mathematics engine exposes polynomial equation solving, bounded exact linear algebra, AST-restricted one-variable symbolic calculus and bounded scalar first-order numerical ODE solving. SymPy/SciPy are optional and lazy-loaded.
- Computer Science has non-executing Python AST analysis plus optional SQLGlot SQL AST analysis. SQL input is bounded (10,000 characters, nesting 40, 2,000 lexical tokens, 10 statements, 3,000 AST nodes). The parser is intentionally lenient; parser acceptance is not database validation, no query is executed, and static findings are not a security guarantee.

## Live lesson benchmark: scope and status

- `tests/subject_topic_benchmark.py` contains 215 ephemeral lesson-generation prompts across 25 subject contexts.
- The live prompt loop calls `AIEngine.generate_lesson` with subject context. It does **not** invoke each subject engine directly for every prompt.
- Direct subject capability execution is tested separately by the 58-call matrix above.
- The updated benchmark script records valid/missing/invalid semantic spoken-word-to-board reveal-map coverage. The failed run used the earlier prompt that required verbose reveal maps on every unit; the revised prompt makes maps optional when they cannot be mapped without guessing, while preserving strict validation whenever supplied. Provider word-alignment remains a separate playback responsibility.
- Live benchmark run [52914126512](https://github.com/boni321th-cyber/MindLoom-user/actions/runs/52914126512), on the earlier PR #43 commit, completed incomplete/failed: 90/215 cases attempted, 0 valid lessons generated, 90/90 output-truncated, then paused after provider quota/retry limits. Only the first nine subject contexts were reached; the remaining 16 subjects had no live lesson attempts. The artifact was downloaded and reviewed. This is a blocker, not a pass.
- The later controlled five-subject pilot [52931084363](https://github.com/boni321th-cyber/MindLoom-user/actions/runs/52931084363) also stopped incomplete after 3/51 cases, with 0 valid lessons: GPT-OSS 120B truncated once, GPT-OSS 120B/20B then hit daily-token quota, and Qwen truncated twice. The report and checkpoint artifact were downloaded and inspected. A compact JSON output schema and the full 1,000-token Qwen ceiling at every level have since been added, while the normalized lesson schema and exact step/board/write-pronounce-explain constraints remain unchanged. Effectiveness is not yet established; a new controlled pilot is required.
- The older full-corpus run [52980973762](https://github.com/boni321th-cyber/MindLoom-user/actions/runs/52980973762) has now completed incomplete/failed after 10/215 attempts, with 0 valid lessons. GPT-OSS 120B and 20B repeatedly returned lessons rejected by the strict sequence contract; Qwen truncated twice; both GPT-OSS models later hit daily-token quota. Only Biology was reached. Its artifact was downloaded and inspected. This shows two distinct blockers—structural invalidity and output truncation/quota—so the next pilot must report bounded structural diagnostics as well as pass/fail counts.
- The first compact-output three-case pilot [52987964275](https://github.com/boni321th-cyber/MindLoom-user/actions/runs/52987964275) stopped after 2/15 cases, with 0 valid lessons. GPT-OSS 120B produced eight steps but failed two step-level invariants (one board reconstruction mismatch and one six-token single write unit); GPT-OSS 20B was quota-blocked and Qwen truncated twice at its 1,000-token cap. The artifact confirms compact keys were emitted and includes bounded structural diagnostics. This directly motivated the targeted invalid-step repair path; that new repair path still needs a fresh pilot.
- A completed voice-capture artifact exists from run 52913556732. It is a technical smoke sample, not human-reviewed. In that one sample Piper had 84 mapped boundaries for 130 spoken words and marked alignment incomplete; Edge TTS had 130/130 boundaries and marked alignment complete, with higher latency. This evidence supports an alignment fallback policy only; it is not a voice-naturalness score.

## Voice-writing work under review

- PR #44 adds grapheme-safe fallback, optional semantic reveal maps and paced text-only teaching when voice is unavailable.
- PR #45 gates Bengali Piper use on complete provider and source-word alignment, attempts Edge TTS when short Piper alignment is incomplete, and uses chunked Edge TTS for long Bengali narration.
- PR #46 adds the independent subject-engine correctness oracles and bounded Mathematics capabilities; PR #47 adds optional SQL static analysis; PR #48 adds semantic voice-to-board reveal maps, model-specific reasoning-budget controls, and compact model-facing lesson JSON that normalizes to the unchanged canonical teaching schema.
- These PRs are stacked on working branches. They have not been merged to `main`; no production deployment was performed.

## Deployment configuration

The repository contains both:
- `render.yaml`, defining a free Render web service named `mindloom-api`.
- `vercel.json` and `.github/DEPLOYMENT.md`, defining the Next.js/Vercel deployment path and API rewrite.

The presence of both configurations is not proof of which backend/frontend versions currently serve production. Confirm the active hosting project, deployed commit, environment variables, health endpoints, guest access, Supabase access and subject-engine routing before any promotion. Never infer live deployment state from repository configuration alone.

The browser Supabase client uses the publishable key with PKCE. Database migrations cover RLS hardening, student progress, assessment/mastery, recommendations, voice jobs and voice-job ownership. Migration files in the repository do not by themselves prove that the live database has applied them.

## Remaining evidence gates

1. Complete and review the existing full 25-subject run [52980973762](https://github.com/boni321th-cyber/MindLoom-user/actions/runs/52980973762), including its final artifact and provider attempts. It is not a pass until the artifact is reviewed.
2. Run the revised five-subject pilot with compact model-facing JSON and inspect whether valid lesson generation improves before spending quota on the full 215-case corpus. Resume only validated cases and preserve per-subject failures.
3. Obtain native Bangla-speaker and subject-expert review of voice naturalness, pronunciation, explanation quality and board timing. Automated timing coverage cannot replace human review.
4. Extend oracle depth beyond the current 58-capability matrix and add independently sourced factual oracles for science, history and other source-grounded subjects; current arithmetic/structural checks do not validate all domain claims.
5. Expand SQL dialect, adversarial-input and schema-aware static-analysis coverage; keep the explicit non-execution and no-security-proof limitations.
6. Verify the actual production deployment and run staged load tests before any production promotion.
