# PR0 Frontend, Migration and Deployment Scope Audit: Closing the Remaining 61-File Manifest Gaps — Batch 317

**Document ID:** MINDLOOM-ARCH-322  
**Research batch:** 317  
**Status:** IN_RESEARCH / DRAFT — partial source-scope closure; full tree enumeration still blocked  
**Repository:** boni321th-cyber/MindLoom-user  
**Verified main HEAD:** 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443 (latest commit search result)  
**Verified main tree:** 60c7a46e0a10fffacf5b85f347ea25ff51f5c875 (Batch 316)  
**Parent:** Documents 315, 316 and 321

---

## 1. Executive result

This batch inspected the actual Next.js browser surface, Supabase client boundary, browser audio/timeline implementation, package/deployment manifests, CI migration validation, the known SQL migration, and API persistence/RPC references.

It establishes the following source-derived findings:

1. **The current browser experience is concentrated in one 35,485-byte client component** at `app/page.tsx`. It owns auth state, profile bootstrap, progress loading, lesson generation, voice-job polling/audio playback, timeline synchronization, board rendering and assessment interaction. The file imports the lesson timeline helper, KaTeX and the Supabase client; no separately named lesson-player/teaching-board component path was found among the paths probed.
2. **The frontend subject picker exposes only 14 of the 25 GlobalCore subject-engine IDs.** It exposes 16 choices total: `general`, 14 canonical engine subjects, and `science`. Eleven canonical engine subjects are not selectable in the current UI.
3. **The browser/API subject contracts are separately hardcoded.** FastAPI `LessonRequest.subject` accepts 27 values: the 25 GlobalCore subjects plus `general` and `science`. GlobalCore has 25 factory keys and defines `general` and `science` as global-AI subjects. No generated shared TypeScript/Python contract was found in the inspected paths.
4. **The application calls seven API paths** for progress, lesson creation, voice jobs, session completion and assessments. Matching FastAPI routes were found in `api/index.py`; this confirms route-name correspondence, not full browser-to-database end-to-end correctness.
5. **Supabase persistence spans at least seven learner tables plus voice jobs and two RPCs.** The frontend directly bootstraps `student_profiles`; the API references `student_profiles`, `learning_sessions`, `skill_mastery`, `error_patterns`, `learning_recommendations`, `activity_events`, `assessment_questions`, `voice_generation_jobs`, and RPCs `consume_rate_limit` and `record_assessment_result`.
6. **Only one migration path was directly discovered through the checked-in workflow:** `supabase/migrations/20261223160045_mindloom_voice_job_ownership.sql`. It adds a nullable Auth-owner FK and owner/expiry index to a pre-existing voice-job table. The workflow creates a synthetic baseline table before applying it; it does not establish the complete production schema, RLS policies or the two RPC definitions.
7. **No package lockfile was found** among `package-lock.json`, `npm-shrinkwrap.json`, `yarn.lock`, `pnpm-lock.yaml`, `bun.lock` and `bun.lockb`. `package.json` pins Next/React/Supabase versions but uses ranges for KaTeX and Playwright; CI uses `npm install`.
8. **Deployment is split across Vercel and Render configuration.** Vercel rewrites `/api/*` to `api/index.py` and sets a 30-second function limit; Render declares one free Python web service. These files describe intended deployment configuration, not actual external project settings.
9. **The complete frontend, migration and deployment path inventory is still not proven exhaustive.** The available GitHub connector path used here can fetch known files but did not provide a repository-tree/directory listing. Code search returned no indexed results for the migration/RPC probes. Therefore, absence of an unprobed path is not evidence that it does not exist.

No source, test, package, migration, CI, deployment, merge or runtime changes were made.

## 2. Source identity and exact file evidence

The latest commit search result for `main` is still `58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443`, matching the Batch 316 baseline. The following paths were fetched directly from `main` in this batch:

| Path | Git blob SHA | Role |
|---|---|---|
| `app/page.tsx` | `f7d68ad56c91dab01ecaef646b1252cc7ca33fc1` | Main browser workspace, auth, lesson, voice, board, quiz and progress |
| `app/layout.tsx` | `d634c4ea47e04925f2a480c2c814953191f9ae3b` | Root layout and metadata |
| `app/globals.css` | `7ff6d91f3a22356763fd7e95de96e5c2650e59df` | Global workspace styling and Bengali fonts |
| `app/lesson-audio.mjs` | `0ce9c6f40ad236ec82e5ef579eb2d2973c8e5a29` | Timeline, text/audio boundary indexing and progressive board reveal |
| `app/tests/lesson-audio.test.mjs` | `a54ea72dfca9bc0803b8c87f7642b6caffd34eb5` | Browser timeline unit tests |
| `lib/supabase.ts` | `5a5827b3fdd2d6b99dd7a8536661d03d854058c5` | Browser Supabase client and PKCE auth configuration |
| `package.json` | `ea61ad850e14ec9a7b28f0be4a4b6fcb5c8792bc` | Frontend runtime/development dependencies |
| `next.config.ts` | `92f25b70455dd8fda495e5dac566514cf5ae95a7` | Next standalone output and public Supabase env injection |
| `vercel.json` | `e404ce49ea6716301c8e60d210ee8ac75aaf16c2` | Vercel framework/build/function/rewrite contract |
| `render.yaml` | `02f46afd35cf1c6254127a2d6b5ea41846ce4f02` | Render Python service manifest |
| `.env.example` | `7b8d4ec4b5e01f1ea3e43c68acebd4549df34bed` | Environment-variable names and local defaults |
| `playwright.config.ts` | `e175517c18cf307b6b1d4ec98deaa73c6c18fac3` | Browser E2E test directory and local web server |
| `.github/workflows/mindloom-tests.yml` | `3e0199e343747893346564d20b847d38127bf20b` | Unit, migration, benchmark, browser and build jobs |
| `.github/workflows/engine-dependency-audit.yml` | `66bc04ce510439552b019767b6e59fade8de734b` | Dependency inventory and optional adapter jobs |
| `api/index.py` | `c288ab37654eb93cd88c575644b135dcce62fdee` | FastAPI schemas/routes, auth, Supabase REST/RPC integration |
| `src/engines/global_core.py` | `9837baf2bacd2a62941dbc33e211a4149b9768c4` | Canonical 25-engine factory map and global-AI subjects |
| `supabase/migrations/20261223160045_mindloom_voice_job_ownership.sql` | `be28259f7ac17ab4dddae929a5bb7b95263afefb` | Voice-job owner foreign key and index |
| `tests/test_vercel_api.py` | `b998a84850a28334ef4d3602b19860d061382d97` | FastAPI smoke/validation tests |
| `tests/test_output_validator.py` | `449f9c7ca89a47b5302c89bcb9e1c796cbb5dd44` | Validator and orchestrator tests |
| `tests/test_question_router.py` | `758bf37f610225b7748d20e751b7f22721d224d1` | Router tests |
| `tests/test_task_planner.py` | `0a4b299d9dfa61bbd13aa635b7385c9a1f866eb1` | Planner tests |
| `tests/test_execution_plan_binding.py` | `819248f95906ab3df9ad45ef254e1936bda227ca` | Plan-to-execution binding tests |

This is an **additional confirmed source list**, not a new count to add blindly to the prior 61-file manifest: several files overlap the earlier 61. A canonical merged manifest must deduplicate by normalized path and pin every blob SHA.

## 3. Frontend architecture and API contract

### 3.1 Browser application boundary

`app/page.tsx` is a client component and directly owns:
- Supabase session initialization and auth-state subscription;
- email/password sign-up, sign-in and sign-out;
- initial `student_profiles` lookup and profile insertion;
- progress fetch and display;
- lesson request and response normalization;
- voice-job creation, polling, audio Blob/object URL playback and cleanup;
- word-boundary-driven caption/board reveal and playback speed;
- lesson completion;
- assessment generation, answer submission and feedback;
- board notation rendering through KaTeX.

The timeline helper `app/lesson-audio.mjs` separates pure timing/reveal calculations from the React page. Its tests cover progressive board units, captions, provider timestamps and legacy narration. This is meaningful local unit evidence, but it is not a full cross-browser, real-provider or API integration proof.

### 3.2 Current browser subject choices

The exact 16 select options in `app/page.tsx` are:

`general`, `mathematics`, `physics`, `chemistry`, `biology`, `english`, `bangla`, `geography`, `ict`, `electronics`, `astronomy`, `statistics`, `economics`, `history`, `science`, `music`.

GlobalCore's `_ENGINE_MODULES` contains 25 canonical engine keys. The picker currently includes 14 of those keys plus `general` and `science`.

The 11 canonical engine keys not selectable in the current page are:

- `computer_science`
- `business_management`
- `accounting_finance`
- `psychology`
- `sociology_anthropology`
- `political_science`
- `philosophy_ethics`
- `law`
- `engineering`
- `health_sports_science`
- `arts_design`

This is a confirmed **frontend discoverability/selection gap**, not proof that those engines are absent from backend GlobalCore.

### 3.3 API subject contract mismatch risk

FastAPI `LessonRequest.subject` has a separate regex allowlist containing 27 values: all 25 canonical engine keys plus `general` and `science`. GlobalCore exposes 25 engine subjects and separately declares `general` and `science` as global-AI subjects.

In `_create_lesson`, an explicit selected subject other than `general` replaces the detected route subject. If it is in `GlobalCore.subjects`, the backend sets `domain_query`; otherwise it clears the engine capability/payload. This makes the distinction between canonical subject engines and global-AI subjects operationally important.

No generated contract or shared subject manifest was found among the inspected frontend/backend paths. The browser list, FastAPI regex and GlobalCore map can drift independently. The parser manifest should include all three as separate source records and compare them; it must not silently rewrite one list from another.

### 3.4 Browser/API route correspondence

The page calls these seven paths:

| Browser path | Method | Purpose |
|---|---|---|
| `/api/progress` | GET | Learner progress |
| `/api/lesson/voice/jobs` | POST | Create authenticated voice job |
| `/api/lesson/voice/jobs/{job_id}` | GET | Poll owner-scoped voice job |
| `/api/lesson` | POST | Guest or authenticated lesson generation |
| `/api/sessions/{session_id}/complete` | PATCH | Complete own session |
| `/api/assessment/generate` | POST | Generate/reuse assessment questions |
| `/api/assessment/submit` | POST | Submit an answer |

All seven matching route definitions were found in `api/index.py`. The backend also has routes not called directly by this page, including health, library health and synchronous voice endpoints. Route-name matching does not prove request/response field parity, auth behavior, CORS, retry semantics or full end-to-end correctness.

## 4. Supabase client, tables and RPC scope

### 4.1 Browser client

`lib/supabase.ts` creates a singleton browser Supabase client only when the public URL and publishable key exist. It enables persistent sessions, token refresh, URL session detection and PKCE.

The page directly reads/inserts `student_profiles` using the browser client. This relies on correct Supabase Auth and Row Level Security policy configuration; the inspected migration does not define those policies.

### 4.2 Backend table inventory

Static references in `api/index.py` and `app/page.tsx` identify these tables:

- `student_profiles`
- `learning_sessions`
- `skill_mastery`
- `error_patterns`
- `learning_recommendations`
- `activity_events`
- `assessment_questions`
- `voice_generation_jobs`

The API uses two RPC names:
- `consume_rate_limit` — shared rate-limit counter;
- `record_assessment_result` — records a submitted assessment outcome.

The API's authenticated user path validates the bearer token through Supabase Auth. Ordinary learner-table access forwards the student's JWT; service-role access is used for selected admin-side operations such as voice job lifecycle and assessment storage/RPC.

This table/RPC inventory is a source-reference inventory, not a complete schema definition. The exact SQL definitions, constraints, indexes, grants and RLS policies remain to be located and reviewed.

### 4.3 Known migration

The workflow references and the repository path fetch confirms:

`supabase/migrations/20261223160045_mindloom_voice_job_ownership.sql`

It:
- adds nullable `user_id uuid references auth.users(id) on delete cascade` to `public.voice_generation_jobs`;
- adds index `voice_generation_jobs_owner_expiry_idx` on `(user_id, expires_at)`;
- leaves legacy rows ownerless.

The CI migration job creates a synthetic `auth.users` and `public.voice_generation_jobs` baseline table before applying this migration. It asserts the legacy row remains NULL, the index exists, the foreign key rejects an unknown user and user deletion cascades to owned jobs.

**Important limitation:** this validates the additive ownership migration against a hand-built test baseline. It does not prove that the real Supabase project has the same pre-migration schema, correct RLS policies, grants, RPC functions, or all tables listed above.

### 4.4 Migration/RPC source gap

The only SQL migration directly identified by the workflow and fetched in this batch is the voice-job ownership migration. The two RPCs and the learner tables are referenced by Python but their SQL definitions were not found in the fetched files.

This must be treated as **UNRESOLVED**, not as proof that the SQL definitions do not exist. The repository tree could not be enumerated with the available connector, and GitHub code search returned no indexed matches for the RPC/function probes. A full Supabase directory and database schema inventory is still required before the source manifest can be marked complete.

## 5. Package, build and deployment scope

### 5.1 Frontend package manifest

`package.json` defines Next.js 15, React 19, Supabase JS and KaTeX. It also declares TypeScript and Playwright development dependencies and scripts for:
- Next dev/build/start;
- Node lesson-audio unit tests;
- Playwright E2E tests.

The inspected root has no `package-lock.json`, `npm-shrinkwrap.json`, `yarn.lock`, `pnpm-lock.yaml`, `bun.lock` or `bun.lockb`. The package manifest pins Next/React/Supabase exact versions but leaves KaTeX and Playwright as semver ranges. CI uses `npm install`.

Finding: the frontend dependency graph is not reproducibly locked by a checked-in package lock in the inspected root paths. Do not add a lockfile as part of this documentation audit; dependency-policy approval is separate.

### 5.2 Vercel configuration

`vercel.json` declares:
- Next.js framework;
- `npm install` and `npm run build`;
- Python function `api/index.py` with `maxDuration: 30`;
- rewrite of `/api/(.*)` to `/api/index.py`.

`next.config.ts` uses standalone output, disables the powered-by header, limits experimental CPUs to one, and exposes only public Supabase configuration to the Next.js build. The public URL fallback is hardcoded; the publishable key remains an environment value.

### 5.3 Render configuration

`render.yaml` declares one free Python web service named `mindloom-api`, installing `requirements.txt`, running Uvicorn against `api.index:app`, and checking `/api/health`. It declares Groq, Supabase publishable/service-role and allowed-origin environment variables.

This manifest contains no separate worker service. The background voice job path is implemented using FastAPI `BackgroundTasks` in the web process (also audited in Batch 311); this is not a durable queue/worker topology. External Render/Vercel dashboard configuration remains unverified.

### 5.4 Environment contract

`.env.example` includes frontend API base URL, public Supabase URL/publishable key, server-side Supabase keys, Groq key, allowed origins, rate-limit settings and optional Gemini TTS configuration. The file explicitly distinguishes browser-safe public configuration from server-only secrets.

`playwright.config.ts` points to `app/tests/e2e`, starts the local Next dev server and injects placeholder Supabase public values for browser tests. Exact E2E filenames were not enumerated in this batch.

## 6. Source-scope classification

| Area | Batch result | Required manifest treatment |
|---|---|---|
| Next.js page/layout/styles | Directly fetched | Include in frontend contract scope |
| Audio timeline and Node tests | Directly fetched | Include in browser/audio contract scope |
| Supabase browser client | Directly fetched | Include in auth/data-access scope |
| Browser E2E directory | Directory declared; filenames not enumerated | Required path-set discovery |
| Package manifest | Directly fetched | Include in toolchain scope |
| Lockfiles | Six conventional root candidates not found | Record no lockfile observed; confirm by full tree |
| Vercel/Render config | Directly fetched | Include in deployment compatibility scope |
| Environment example | Directly fetched | Include in configuration-name scope; never treat as secrets |
| Supabase ownership migration | Directly fetched | Include in migration scope |
| Other migrations/schema/RPC SQL | Not exhaustively enumerated | REQUIRED unresolved source-set gap |
| FastAPI routes and table/RPC references | Directly fetched | Include in API/database dependency scope |
| GlobalCore subject factory map | Directly fetched | Include as canonical backend subject source |
| Main CI workflows | Directly fetched | Include in CI/trust scope |
| External deployment dashboards | Not accessible from source files | External evidence, not Git manifest |

## 7. Findings

- FE001 — main browser workspace logic is concentrated in `app/page.tsx`; this increases UI/API/auth/audio/assessment coupling and should be considered in future component-boundary design.
- FE002 — the subject picker exposes 14 of 25 canonical GlobalCore engine subjects; 11 canonical engines are not directly selectable in the current UI.
- FE003 — frontend subject options, FastAPI regex and GlobalCore canonical/global-AI subject sets are separate declarations with no shared generated contract in the inspected paths.
- FE004 — seven frontend API paths match seven FastAPI routes by path and method; this is not an end-to-end contract proof.
- DB001 — eight Supabase tables and two RPC names are referenced by current API/frontend source.
- DB002 — the known voice-job ownership migration is additive and preserves NULL legacy owners; CI tests it against a synthetic baseline.
- DB003 — SQL definitions for the learner schema and two RPCs were not located in this fetched source set; full migration/schema inventory is unresolved.
- DB004 — RLS policy and grant coverage cannot be established from the inspected migration.
- PKG001 — no conventional npm/yarn/pnpm/bun lockfile was found among the six exact root paths probed; full tree confirmation remains pending.
- DEP001 — Vercel and Render manifests describe a split deployment; external dashboard settings are unverified.
- DEP002 — Render manifest declares one web service and no separate worker; voice background work is not a durable worker deployment.
- SCOPE001 — the repository tree and migration directory could not be enumerated through the available GitHub connector path; no exhaustive absence claims are permitted.
- SCOPE002 — the PR0 source manifest must add frontend, package, SQL, workflow and deployment roles without conflating source extraction with compatibility-only evidence.

## 8. Required follow-up

Before PR0 source manifest can be marked COMPLETE:
1. Obtain a full recursive Git tree for the exact main commit, including file modes and blob SHAs.
2. Enumerate every path under `app/`, `lib/`, `public/`, `supabase/`, `tests/`, `scripts/`, `.github/workflows/` and root build/deployment configuration.
3. Fetch every Supabase migration and schema/RPC SQL file; map every API table/RPC reference to a checked-in definition or an explicitly approved external-schema dependency.
4. Enumerate all Playwright E2E files under `app/tests/e2e` and link them to browser routes and UI contracts.
5. Confirm lockfile absence from the full tree rather than from conventional path probes alone.
6. Merge the resulting file list with the existing 61-file manifest by normalized path and exact blob SHA; do not add counts arithmetically.
7. Preserve exclusions with explicit rationale and owner approval.

## 9. Current status

- Main HEAD: latest commit search still matches Batch 316 baseline.
- Frontend/API subject mismatch: confirmed at source level.
- Browser/API path matching: confirmed, end-to-end behavior not proven.
- Supabase table/RPC references: identified; schema/RLS/RPC definitions unresolved.
- Known migration: one additive voice-job ownership migration inspected.
- Deployment source configuration: Vercel and Render manifests inspected; external settings unverified.
- Full recursive source tree: NOT ENUMERATED.
- PR0 source manifest: PARTIAL.
- D-01–D-14: PENDING.
- Architecture freeze: NOT APPROVED.
- PR0 implementation: NOT AUTHORIZED.
- No source, tests, dependencies, migrations, workflows, merge or deployment changes.

## 10. Next batch

**Batch 318 — PR0 Full Git-Tree Enumeration Strategy and Database Contract Closure Matrix.**

- Determine a supported way to retrieve the exact recursive Git tree for the pinned commit and capture file modes/blob IDs.
- Define the complete path inventory for frontend, migrations, API, tests, deployment and CI.
- Build a table/RPC-to-SQL definition matrix with RLS/grant evidence requirements.
- Distinguish checked-in schema, externally managed Supabase schema and genuinely missing definitions.
- Documentation-only; no source, tests, migrations, package, workflow, merge or deployment changes.
