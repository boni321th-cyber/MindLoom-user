# MindLoom User

MindLoom User uses a Next.js frontend and FastAPI backend. The FastAPI entry point remains Vercel-compatible, and a Render web-service Blueprint is provided for a dedicated backend deployment.

## Application architecture

- **Frontend:** Next.js 15 / React 19, rooted at `app/`.
- **Backend:** FastAPI entry point at `api/index.py`.
- **API routing:** Vercel rewrites `/api/*` to the FastAPI function.
- **Student workspace:** A full-screen Next.js teaching workspace provides the left-side chat/composer and a large step-by-step teaching board.
- **Legacy runtime:** Streamlit entry points, UI modules and the separate Streamlit dependency file have been removed. Next.js is the only supported frontend.
- **Deployment source:** `main` is now the Next.js + FastAPI deployment branch.

## Vercel project configuration

Use these settings for this repository:

- Repository: `boni321th-cyber/MindLoom-user`
- Production branch: `main`
- Root directory: `./`
- Framework preset: Next.js
- Install command: `npm install`
- Build command: `npm run build`
- Output directory: leave the Next.js default.

The deployment uses the explicit Next.js framework preset and the FastAPI function rewrite. No Streamlit entry point or runtime dependency is included.

## Environment variables

Configure secrets in the Vercel project settings; never commit them to Git:

- `GROQ_API_KEY` — required when using the Groq-backed AI provider.
- `MINDLOOM_ALLOWED_ORIGINS` — comma-separated allowed frontend origins for the API. Set this to the deployed site origin.

## Local development

Install dependencies and run the frontend:

```bash
npm install
npm run dev
```

Run the FastAPI application separately when developing the backend:

```bash
pip install -r requirements.txt
uvicorn api.index:app --host 0.0.0.0 --port 8000
```

## Migration safety

Before replacing the old `main` branch, its previous head was preserved in:

`backup/main-before-nextjs-replacement-2026-12-16`

This backup is retained for recovery and historical reference.

## Engine architecture policy

MindLoom has **25 dedicated subject engines**: Mathematics, Physics, Chemistry,
Biology, Geography/Environment, Computer/ICT, Economics, Statistics, Electronics,
Astronomy, English, Bangla, Music, History, Computer Science, Business & Management,
Accounting & Finance, Psychology, Sociology & Anthropology, Political Science,
Philosophy & Ethics, Law, Engineering, Health & Sports Science, and Arts & Design.
The shared Global AI Engine handles general and cross-domain science requests.

Each subject engine owns its domain-specific capabilities and reviewed source
knowledge lifecycle. Shared arithmetic, symbolic mathematics, graphing,
diagrams, document parsing and OCR remain global reusable capabilities; a
diagram or visualization tool is never a separate subject engine. Engines are
loaded lazily, and optional scientific packages must not be imported or
installed during API startup.

Computer Science includes bounded Python AST inspection and optional SQL AST
analysis via SQLGlot (`requirements-optional/computer-science.txt`). SQL is
parsed but never executed or sent to a database. SQL read-only classification
uses a strict allowlist of SELECT-family statement types; known writes,
nested write nodes (such as data-modifying CTEs), locking clauses, SELECT INTO
and unclassified commands are not labeled read-only. This is a structural
review output, not a query-safety certification.
Python AST review also resolves straightforward import aliases before checking
sensitive API indicators. Its bounded process-execution indicators include
shell/process APIs from `os`, `subprocess`, `asyncio` and `pty`. To reduce
false positives, aliases whose names are rebound or used as parameters anywhere
in the module are conservatively excluded from alias resolution; this may miss a
valid alias call elsewhere in that file. Dynamic/reflection-based calls may
still evade static analysis, so this is not a sandbox or security certification.



### Provider Usage Telemetry

Provider-reported prompt/completion token usage and model-operation counts are recorded for lesson and assessment requests. Redis enables shared daily/monthly counters; local fallback is not global. Token counts are not dollar spend. See [docs/SCALING_AND_CAPACITY.md](docs/SCALING_AND_CAPACITY.md).

## Scaling Reliability Updates

Asynchronous lesson submission accepts an optional owner-scoped `Idempotency-Key`; retries with the same request reuse the original queued job and do not spend another Free Tier lesson quota unit. Reusing the key with different lesson content is rejected. See the exact pending/expiry behavior in [docs/SCALING_AND_CAPACITY.md](docs/SCALING_AND_CAPACITY.md).

Every lesson model attempt now passes through the shared provider RPM/concurrency gate individually, including model fallbacks. Provider admission errors are propagated instead of being swallowed as ordinary model failures. Async queue readiness is checked before quota consumption, owner metadata is attached during job creation, and optional activity-event telemetry cannot invalidate an already persisted lesson session. A Redis outage between preflight and enqueue can still consume a quota unit because Redis and Supabase do not share a transaction.

## Asynchronous Lesson Jobs

Authenticated clients can submit lessons through `POST /api/jobs/lesson` and poll `GET /api/jobs/{job_id}`. This path requires a configured Redis instance and a separately running `python -m src.job_worker` process. Existing synchronous lesson requests remain supported. See [docs/SCALING_AND_CAPACITY.md](docs/SCALING_AND_CAPACITY.md) for operational requirements.

## Scaling and Capacity Controls

See [docs/SCALING_AND_CAPACITY.md](docs/SCALING_AND_CAPACITY.md) for the Redis-backed shared provider admission gate, deployment requirements, and the staged capacity-validation protocol. The gate reports process-local fallback explicitly until Redis is configured; no concurrent-user capacity is claimed without load-test evidence.

## Free Tier product limits

MindLoom's initial product plan is a real $0 Free tier: all 25 subject engines,
browser-native voice and visuals remain available. Authenticated accounts get
5 AI lessons/day (50/month) and 3 AI assessments/day (30/month). Guest mode
remains public with a best-effort 2-lessons/hour process-local throttle.
Authenticated usage is enforced atomically through Supabase and can be read
from /api/usage. Apply
supabase/migrations/20261219090000_mindloom_free_tier_quotas.sql to Supabase
before deploying the API changes. See docs/FREE_TIER_POLICY.md for UTC reset
behavior, limitations and rollout verification. These are MindLoom product
quotas, not a promise that third-party AI or hosting free tiers are unlimited
or always available.


### On-demand execution and $0-first portability

MindLoom selects work by **subject + capability**, not by loading every
available package. Subject engines are constructed lazily; optional libraries
must be imported only inside the capability that needs them. A conceptual
lesson must not initialize scientific solvers, native graphics, large model
weights or GIS stacks. The library health endpoint is an inventory check only;
it must not import or download optional dependencies.

Keep three deployment tiers: (1) a small base API for routing and ordinary
lessons, (2) optional CPU/lightweight workers for common scientific and
document tasks, and (3) isolated heavyweight workers for VTK/PyVista, GIS,
GPU/ML, OCR, simulation and long-running solvers. Browser-native SVG, Canvas
and WebGL should handle common visualizations where possible. Each worker
needs a bounded, versioned input/output contract, resource limits, graceful
unavailable responses and deployment-specific runtime validation.

Prefer free/open-source packages and free tiers, but do not treat free tiers as
unlimited or permanent. Keep provider and worker choices replaceable, avoid
mandatory paid services, and do not install the aggregate optional dependency
profiles in the base API. Package discoverability is not proof of integration
or cross-platform runtime compatibility.

The API also preserves a structured capability selected by QuestionRouter when
the student's explicit subject selection matches it. It uses the text-only
`domain_query` fallback only when the detected subject differs or the
capability payload is unusable, so a valid calculation is not silently
downgraded to a generic domain query.

## Subject accuracy, visual review and core resilience (2026-12-20)

A cross-layer audit found two fail-open behaviors and one orchestration boundary defect:

- Diagram review exceptions were treated as an empty problem list. The diagram could therefore look review-clean even when the automatic reviewer had not run. Reviewer failures now produce an explicit Bengali verification warning.
- Cached diagram specs were revalidated but their original warnings were discarded. Cache reads now preserve only bounded, sanitized warning strings, so a review warning remains visible on later requests.
- A subject engine exception or malformed return value could escape `GlobalCore.route` and fail the whole request. The core now returns a structured execution failure, validates the engine result contract, and keeps core-owned subject/version identity fields authoritative.
- Graph generation previously replaced reversed, zero-width or excessively wide requested axes with default axes. It now rejects those invalid windows rather than silently plotting a different range; new properties check sampled quadratic values, roots and requested bounds.
- Statistical domain properties now check that a Binomial(20, 0.3) PMF sums to one, its CDF is monotonic and bounded, and fractional discrete CDF inputs follow floor-event semantics.

The repository's existing 200-case regression suite is concentrated in a subset of deterministic capabilities; the separate subject capability matrix checks representative execution across all 25 subject engines. These are complementary checks, not proof that every capability in every subject is factually correct.

Regression tests cover warning persistence through the diagram cache and core behavior for exceptions, malformed outputs and attempted identity overrides. Structural checks and deterministic calculations still do not establish general factual accuracy; capabilities without an independent domain oracle remain marked `needs_review` by the output validator.

## Assessment submission concurrency safety (2026-12-20)

Assessment grading is now claimed atomically inside the database RPC before an attempt, mastery update, or error-pattern write. The claim is an `UPDATE ... WHERE submitted_at IS NULL`; PostgreSQL serializes concurrent updates to the same row and rechecks the predicate after waiting. A losing duplicate receives an explicit already-submitted result, which the API maps to HTTP 409 and does not record as a second attempt. This closes the race left by the API's earlier read-before-write check. The migration is `supabase/migrations/20261220230000_assessment_submission_atomic_claim.sql`. This change requires applying the migration before deploying the matching API code. See the [PostgreSQL concurrency-control documentation](https://www.postgresql.org/docs/current/transaction-iso.html).

## Student data and security

Student data is stored in Supabase with Row Level Security. Use only publishable
keys in browser code; service-role/secret keys must remain server-side. Admin
authorization must use trusted server-side roles, never user-editable metadata.

## Benchmarking

The balanced subject-engine stress benchmark creates **1,000 unique topic-task prompts** (40 for each of 25 registered subject engines) at runtime from the existing 190 ephemeral topic seeds. Ten evaluation lenses probe prerequisites, mechanisms, comparisons, worked examples, edge cases, transfer, misconception correction, evidence, derivation and cross-domain connections. These are test inputs only: no prompt is stored as engine knowledge, lesson content, curriculum or a new capability.

Every pull-request unit-test run executes the 1,000 prompts through each subject engine's `domain_query` route and uploads a JSON stress report. This verifies routing, execution, evidence availability, shared-RAG status and latency; retrieval execution is not a factuality or teaching-quality score.

The manual GitHub Actions workflow can additionally generate 1,000 live lessons by enabling `live_lessons`; this requires the repository secret `GROQ_API_KEY`, sufficient provider quota and may take substantial time. It records lesson-generation failures, fallback use, five structural checks, latency and up to three weak lesson samples per subject for human review. The automated structure score does not certify factual correctness, natural audio quality, visual correctness or measured learning gain. The 1,000 prompts are 1,000 distinct topic-task prompts derived from 190 underlying seed concepts, not 1,000 unrelated base concepts.

## Supabase migration and environment

The student-data access hardening migration is tracked at
`supabase/migrations/20261216041131_mindloom_rls_access_hardening.sql`.
It removes anonymous table privileges, limits authenticated student writes to
their own profile/session/activity rows, and reserves assessment, mastery,
weakness, recommendation and admin-table writes for trusted server-side code.

Copy `.env.example` to `.env` for local configuration. Configure production
values in the hosting provider's environment settings. Never commit real
provider keys. The browser must never receive a Supabase service-role or secret
key.

A second database migration, `supabase/migrations/20261216041230_mindloom_admin_foreign_key_indexes.sql`, adds indexes to the admin audit and platform-settings foreign keys.

## Supabase authentication and student progress

The Next.js frontend uses the pinned `@supabase/supabase-js` package for
email/password sign-up, sign-in, session refresh and sign-out. It uses only the
browser-safe publishable key. The API validates each bearer access token with
Supabase Auth before using the student's JWT against PostgREST; RLS remains the
row-ownership boundary.

Authenticated lesson requests save a `learning_sessions` row and a
`lesson_started` event. The student dashboard reads the student's own profile,
sessions, skill mastery, error patterns and recommendations. Students can mark
their own sessions complete. Assessment and mastery records remain trusted
server-only; this implementation does not invent scores from lesson generation.

## Admin authorization

The admin API requires a verified Auth user with server-managed
`app_metadata.role = "admin"`. It never trusts user-editable `user_metadata`.
Admin overview queries additionally require the server-only
`SUPABASE_SECRET_KEY` (or legacy `SUPABASE_SERVICE_ROLE_KEY`) on the backend
host only. Grant the app_metadata role only through a trusted Supabase
administrator workflow; refresh the user's session after the change. Missing
role or server key fails closed.

## Environment variables

- Next.js/Vercel: `NEXT_PUBLIC_SUPABASE_URL`,
  `NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY`.
- FastAPI: `SUPABASE_URL`, `SUPABASE_PUBLISHABLE_KEY`.
- Admin-only FastAPI secret: `SUPABASE_SERVICE_ROLE_KEY`.
- Existing AI/CORS: `GROQ_API_KEY`, `MINDLOOM_ALLOWED_ORIGINS`.

Configure Auth email confirmation and production redirect URLs in the Supabase
Auth dashboard. Never commit secrets or expose service-role keys in browser
code. The 1,000-prompt live AI lesson benchmark remains a separate manual workflow and requires the GROQ_API_KEY repository secret.

A follow-up migration, `supabase/migrations/20261216043000_mindloom_general_subject_sessions.sql`,
allows the shared Global AI Engine's general-topic lessons to be stored without
mislabeling them as a specific subject.

The learning-session record also stores the generated lesson body as bounded
JSONB (`lesson_content`, maximum 256 KiB) so a student's actual lesson—not
only its title and timestamp—persists with their session. The student owns
and can read that row under the existing RLS policy.

The lesson-content migration is tracked at
`supabase/migrations/20261216043500_mindloom_persist_lesson_content.sql`.
It adds bounded JSONB storage for the actual generated lesson in each student
session and grants authenticated users insert access only to that additional
session column, with row ownership still enforced by RLS.

For the existing Render backend, the API accepts either
`SUPABASE_SERVICE_ROLE_KEY` or the existing server-only
`SUPABASE_SECRET_KEY` name for privileged admin queries. Neither belongs in
the browser.

## Assessment, mastery and adaptive roadmap

Authenticated students can generate a five-question multiple-choice assessment
from the lesson they just completed. Questions are derived only from that saved
lesson. Correct answers and explanations stay in the server-only
`assessment_questions` table and are never sent to the browser before
submission. The API checks question ownership, expiry and one-time submission.

The `record_assessment_result` database function runs as SECURITY INVOKER and
is executable only by `service_role`. In one transaction it records the
attempt, updates cumulative skill mastery, increments categorized error
patterns for incorrect answers, and creates a pending practice/next-topic
recommendation based on mastery thresholds. Students cannot call this function
or read the answer-key table directly. A generated AI quiz is still subject to
human subject review; a correct format is not a guarantee of factual accuracy.

Migration: `supabase/migrations/20261216050000_mindloom_assessment_mastery_pipeline.sql`.

## Granting the first administrator

After the intended account has completed Supabase email verification, an
operator can grant the role using the local-only script:

```bash
SUPABASE_URL="https://<project-ref>.supabase.co" \SUPABASE_SERVICE_ROLE_KEY="<server-only-secret>" \
python scripts/grant_admin.py "the-admin-account@example.com"
```

The script updates server-managed `app_metadata.role`, matches the exact
email, and never exposes the key to the browser. Sign out and sign in again
after the role change so the JWT includes the refreshed claim. Do not commit
the secret or run this script in a public web endpoint.

The follow-up migration `supabase/migrations/20261216050500_mindloom_adaptive_recommendations.sql`
keeps roadmap recommendations aligned with changing mastery: low mastery prompts
practice; once the learner improves, the low-mastery recommendation is completed;
and sustained mastery can produce a next-topic recommendation.

## Vercel deployment preflight

The GitHub Actions workflow now installs the exact API requirements and imports
`api.index:app` before running the unit tests. It verifies that the FastAPI
entry point exports the health, lesson, progress and assessment routes, so
Python import or missing-route failures are caught before relying on a Vercel
deployment. The Next.js production build runs as a separate CI job.

A successful CI build is not the same as a live Vercel deployment. The Vercel
project must be linked to this repository with `main` as its production branch,
and production environment variables must be configured in Vercel. The Vercel
account currently has no visible project for this repository; project creation
was denied by the connected Vercel account's permissions. Do not mark production
deployment complete until a Vercel deployment reaches READY and the live
`/api/health` endpoint confirms the configured AI and Supabase services.


## Teaching workspace

The production frontend is a responsive, full-screen learning workspace. The left
sidebar contains the student question composer, Supabase authentication and
learning progress. The remaining screen is the teaching board. Lesson steps are
revealed progressively from top to bottom; playback can be paused, resumed,
stepped manually or adjusted for writing speed. Browser speech synthesis reads
the current step when playback is active. Lesson generation continues to use
the authenticated FastAPI `/api/lesson` route, and the existing progress,
completion and assessment APIs remain connected.

The Streamlit runtime has been removed from the active repository: there is no
`streamlit_app.py`, `requirements-streamlit.txt` or `src/ui/` Streamlit
adapter. Install only `requirements.txt` for the Python API. Do not add a
second frontend runtime to the Vercel deployment.


## Blank board and chat controls

The teaching canvas is intentionally blank before a lesson starts: the empty-state
title, onboarding copy, sample-topic chips and decorative math symbol are not
rendered on the board. The board expands to the full available viewport when the
chat panel is closed. Sending a non-empty lesson request closes the chat panel
automatically; the board's accessible menu button lets the learner open or close
the chat manually at any time. The chat panel can be reopened even after a lesson
has started.

Guest AI lesson generation works without a Supabase session. Only signed-in students can save lesson history, progress, completion and assessment data. The browser client
uses the public publishable key and PKCE session flow; sign-up, sign-in, email
verification handling, session refresh and sign-out are provided by Supabase Auth.
The API receives the user's access token for protected progress, completion and
assessment operations. Configure `NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY` in the hosting environment. The
current public Supabase project URL is supplied by `next.config.ts` by default;
`NEXT_PUBLIC_SUPABASE_URL` remains available as an optional override. Configure
email confirmation plus the production redirect URL in Supabase Auth settings.


## Minimal chat sidebar

The chat panel uses a minimal, Google-inspired layout: the decorative “M” tile,
workspace subtitle, onboarding headline/instructions, question label, example
prompt, long send-button copy, Supabase setup warning and privacy footer have
been removed from the visible workspace. The composer is a compact rounded
message field with a send-arrow control. Sidebar visibility is controlled by a
hamburger menu in the sidebar header and by the same hamburger control on the
board when the sidebar is closed; no cross-shaped close icon is used.

Supabase authentication logic remains in place. If the browser-safe Supabase
URL or publishable key is missing, the sidebar now displays a visible setup
notice instead of silently hiding the account area. This notice is not a working
sign-up form: account creation and sign-in become available only after the
deployment receives NEXT_PUBLIC_SUPABASE_URL and
NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY and is rebuilt. The connected Supabase
project exists and is healthy, but the currently connected Vercel team exposes
no project linked to this repository, so its production environment variables
could not be configured from the available Vercel connection. Do not claim
production authentication is live until the correct Vercel project is linked,
the publishable key is configured, and a real email-verification/sign-in test
passes. The Supabase service-role key must remain server-side and must
never be placed in a NEXT_PUBLIC variable.


## Footer chat composer and compact subject menu

The chat sidebar header contains only the MindLoom brand and menu control. The message
composer is anchored at the bottom of the sidebar, while the account and learning-progress
area scrolls independently between the header and footer. A small subject dropdown sits
below the composer at the bottom-left; clicking it opens the complete subject list.
The visible subject names contain no engine or implementation labels. The selected
subject is submitted to the FastAPI lesson endpoint and takes precedence over automatic
subject detection. All registered dedicated subjects are dispatched to their matching engines; the shared Global AI handles general and cross-domain science questions.


## Supabase API key header compatibility

The browser uses the publishable key as its `apikey` value and sends the
signed-in student's Auth access token as `Authorization: Bearer <user-jwt>`.
The FastAPI backend uses the server-only `SUPABASE_SECRET_KEY` only in the
`apikey` header for privileged PostgREST requests. A modern `sb_secret_...`
key is not a JWT and must never be sent as a Bearer token. This keeps the
student JWT and server privilege boundary separate.

The current Supabase project URL has a public build-time fallback in
`next.config.ts`; `NEXT_PUBLIC_SUPABASE_URL` can still override it. The
publishable key remains configured using the existing
`NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY` variable name. Never put the secret key in a
`NEXT_PUBLIC_*` variable.


## API authentication boundary hardening

The `/api/lesson` endpoint allows requests with no Authorization header as guest lessons; these are never saved to student records. If an Authorization header is supplied, the API validates the Supabase Auth bearer token and rejects malformed or invalid credentials rather than falling back to guest mode. Bearer scheme matching is case-insensitive, and token values containing whitespace or exceeding the configured length bound are rejected. Empty questions continue to fail request validation.

Regression tests cover unauthenticated access, non-Bearer credentials,
case-insensitive Bearer handling, and passing the verified student identity to
the lesson handler. This aligns the API implementation with the existing
authenticated-workspace and student-data security policy.


## Subject engines and optional scientific toolchain

The twenty-five subject engines are registered in `src/engines/global_core.py`.
The original thirteen engine implementations remain intact; twelve broad academic domains are added as independent source-gated domain engines.
The selected subject in the workspace is dispatched to its matching engine. The shared Global AI remains available for general and cross-domain science questions.

The following integrations are optional and must be enabled only behind lazy,
capability-specific adapters after platform, version, licence and runtime tests:
- Mathematics: SymPy, mathjs, Z3, NumPy, SciPy; Matplotlib, Plotly, JSXGraph,
  GeoGebra and Manim.
- Physics: Pint, Pymunk; Matter.js, PhET and VPython.
- Electronics: PySpice and Schemdraw.
- Chemistry: RDKit, ChemPy and Cantera; 3Dmol.js and PubChem API.
- Biology: Biopython and scikit-bio; Mol* and Three.js.
- Geography/Environment: GeoPandas, Cartopy and Open-Meteo API; Folium,
  Leaflet and OpenStreetMap.
- Astronomy: Astropy and Skyfield; Stellarium Web.
- English: spaCy, NLTK and LanguageTool; CMUdict and espeak-ng.
- Bangla: BNLP and Bangla Academy resources; Bengali Tesseract/EasyOCR,
  MMS-TTS and Whisper.
- Economics: pandas, statsmodels and World Bank API; Plotly and Vega-Lite.
- Statistics: SciPy.stats and scikit-learn; Altair and Seaborn.
- Computer/ICT: Pyodide/JupyterLite sandbox; Python Tutor and Blockly.
- Music: music21 and pretty_midi; Tone.js.

A library name in this catalogue is an integration target, not a claim that the
package is installed, licensed for every use, or already used in production.
Browser JavaScript tools, external APIs and local Python packages need separate
adapters and runtime policies. Diagrams are global shared tools.

### Voice provider direction

Edge TTS remains the current voice provider. Piper is a candidate optional
self-hosted/local provider for lower-latency or offline narration, not an
automatic replacement. Piper's engine is GPL-3.0-or-later; each voice model
has its own training-data licence and provenance chain. Check the exact
Bengali/English voice model card, commercial rights, pronunciation quality,
latency, memory and CPU usage before deployment. A separate worker/service is
preferred over loading large ONNX voice models inside the Vercel API function.


## Twenty-five subject engines and Render backend

Twelve new broad academic engines have been added while preserving the original
thirteen: History, Computer Science, Business & Management, Accounting & Finance,
Psychology, Sociology & Anthropology, Political Science, Philosophy & Ethics,
Law & Legal Studies, Engineering, Health & Sports Science, and Arts & Design.

All 25 engines are registered lazily and exposed through the FastAPI request
schema and student-session subject allowlist. Each new engine currently hassource-gated `domain_query` and `knowledge_search` capabilities. No fixed
curriculum, chapter list, topic seed or dummy knowledge has been added. New
source passages remain pending until a reviewer, rationale and approval decision
are explicitly recorded. This is a foundational routing/retrieval layer, not
a claim that these twelve domains are already complete expert systems.

For Render, start with one FastAPI web service. Move long-running CPU/memory
work such as document processing, offline TTS or scientific simulations to
separate background workers when measured workload requires it. Keep secrets
in environment variables and install optional scientific packages only in the
runtime or worker image that needs them.


## Render FastAPI deployment

A Render Blueprint is provided in `render.yaml`. It creates one Python 3.12
FastAPI web service, installs the API requirements, starts Uvicorn on Render's
assigned `PORT`, and checks `/api/health`. Configure `GROQ_API_KEY`,
`SUPABASE_PUBLISHABLE_KEY`, `SUPABASE_SERVICE_ROLE_KEY` (only if admin
operations are needed), and `MINDLOOM_ALLOWED_ORIGINS` as Render environment
variables. Never commit their values.

After the Render service is deployed, set
`NEXT_PUBLIC_API_BASE_URL=https://YOUR-RENDER-SERVICE.onrender.com` in the
frontend's build environment and set `MINDLOOM_ALLOWED_ORIGINS` on Render to
the exact deployed frontend origin(s), then redeploy both services. The
frontend keeps relative API routing when this variable is empty, preserving
the existing Vercel API fallback. Render's free web service can sleep when
idle, so expect cold-start delay; use an always-on plan for production latency
requirements. Background workers are intentionally not provisioned until
there are measured long-running jobs and a queue contract.


## Detailed implementation record — 16 December 2026

This section records the repository work completed in the current engine and
Render preparation batches. It distinguishes registered architecture from
fully implemented subject expertise.

### Dedicated-subject routing fallback (2026-12-19)

The question router now enforces a safe routing invariant: when a request resolves
to one of the 25 dedicated subject engines but the model omits or returns an
invalid capability, the router falls back to that subject's text-only
`domain_query` contract with the complete original question. This prevents
conceptual lessons from silently bypassing GlobalCore and going directly to the
shared lesson generator. Structured calculation capabilities still require
grounded inputs; the fallback does not invent numeric or scientific parameters.
Only `general` and cross-domain `science` remain shared-Global-AI routes.

### Subject engine registry and routing

- Preserved the original thirteen engine modules:
  `mathematics_engine.py`, `physics_engine.py`, `chemistry_engine.py`,
  `biology_engine.py`, `geography_engine.py`, `ict_engine.py`,
  `economics_engine.py`, `statistics_engine.py`, `electronics_engine.py`,
  `astronomy_engine.py`, `english_engine.py`, `bangla_engine.py`,
  and `music_engine.py`.
- Added twelve independent modules:
  `history_engine.py`, `computer_science_engine.py`,
  `business_management_engine.py`, `accounting_finance_engine.py`,
  `psychology_engine.py`, `sociology_anthropology_engine.py`,
  `political_science_engine.py`, `philosophy_ethics_engine.py`,
  `law_engine.py`, `engineering_engine.py`,
  `health_sports_science_engine.py`, and `arts_design_engine.py`.
- Updated `src/engines/global_core.py` to register all 25 engines through
  lazy factories. Optional science packages are not imported during registry
  creation or API startup.
- Updated `src/engines/question_router.py` so all 25 subjects are accepted and
  described in the routing contract. Conceptual questions route to the selected
  domain's `domain_query`; missing calculation inputs are not invented.
- Updated `api/index.py` request validation, selected-subject dispatch and
  student-session subject allowlist for the 25 domains.
- Kept general and cross-domain science on the shared Global AI path.
  Diagram/graph/OCR/document/voice capabilities remain shared tools, not
  separate subject engines.
- Fixed the shared RAG subject normalization so Computer Science documents
  remain in the `computer_science` scope rather than being silently mapped
  into the separate Computer/ICT scope.

### Evidence and knowledge handling

- Every new domain engine inherits the shared source-grounded capability
  contract: `domain_query` and `knowledge_search`.
- Imported source passages start pending; a passage is not retrieved until a
  reviewer, decision and rationale are recorded.
- Source title, locator, content digest and review metadata are preserved for
  citation. Retrieval overlap is not treated as proof of factual truth.
- The repository contains no preloaded subject chapters, fixed topic banks or
  dummy curriculum added by these batches. Test-only text is temporary and
  isolated in unit tests.
- The twelve newly added domains are currently routing/retrieval foundations.
  They are not yet complete subject expert systems and do not yet have all
  domain-specific scientific adapters or evaluated teaching capabilities.

### Library and dependency work in this batch

Added separate optional dependency manifests under `requirements-optional/`:

- `science-core.txt`: SymPy, NumPy, SciPy, Pint, Pymunk, Z3 Solver.
- `chemistry.txt`: ChemPy, Cantera, RDKit.
- `biology.txt`: Biopython, scikit-bio, Biotite.
- `data-analytics.txt`: pandas, statsmodels, scikit-learn, NetworkX, Pingouin.
- `language-nlp.txt`: spaCy, NLTK, RapidFuzz, LanguageTool.
- `documents-ocr.txt`: pypdf, python-docx, python-pptx, openpyxl, Pillow,
  pytesseract.
- `visualization.txt`: Matplotlib, Plotly, Altair, Seaborn, Schemdraw.
- `audio-worker.txt`: edge-tts, faster-whisper, soundfile, librosa.
- `astronomy.txt`: Astropy, Skyfield.
- `music.txt`: music21, pretty_midi.
- `embedding-worker.txt`: sentence-transformers, qdrant-client, rank-bm25.
- `engineering.txt`: PySpice, PyBullet.
- `geospatial.txt`: GeoPandas, Shapely, Rasterio, Cartopy, xarray.
- `computer-vision.txt`: OpenCV, scikit-image, EasyOCR.
- `accessible-content.txt`: markdown-it-py, Bleach, Beautiful Soup.

These manifests are optional dependency groups, not automatic installations.
The base `requirements.txt` remains deliberately small for Render. Native
packages, speech models, OCR binaries, ngspice and embedding models need their
own compatible worker image, licence checks and resource measurements.

See [docs/LEARNING_LIBRARY_CATALOG.md](docs/LEARNING_LIBRARY_CATALOG.md) for
the complete subject-by-subject library catalogue, learning outcomes,
implementation status, guardrails and acceptance criteria. The catalogue also
covers browser-only tools such as Pyodide, JupyterLite, Blockly, math.js,
Three.js, Leaflet, Tone.js and interactive science visualizers; these do not
belong in Python requirements files.

### Commands for optional groups

From the repository root on Windows PowerShell, install only the group needed
for the local worker being developed:

```powershell
python -m pip install -r requirements-optional/science-core.txt
python -m pip install -r requirements-optional/documents-ocr.txt
```

Do not install every group into the Render API service. After an adapter is
implemented, add a locked, tested worker image and CI job for that specific
group. The manifests added in this batch have not been collectively installed
or runtime-benchmarked, so they are not labelled production-ready. The CI unit-test
job installs the science-core group to exercise the new SciPy inferential-statistics
adapter; the remaining groups still require their own worker-image validation.

### Render backend preparation

- Added `render.yaml` for a Python 3.12 FastAPI web service with Uvicorn,
  Render's assigned `PORT`, and `/api/health` health check.
- Added Uvicorn to the base API `requirements.txt`.
- Added configurable `NEXT_PUBLIC_API_BASE_URL` support to the Next.js
  frontend. When set, API requests can target the Render service; when empty,
  existing relative API routing remains available.
- Documented `GROQ_API_KEY`, Supabase server-side keys and
  `MINDLOOM_ALLOWED_ORIGINS` as host environment variables.
- Render has **not** been deployed or connected to the live frontend by this
  repository change. Create the Render service from the Blueprint, configure
  secrets and CORS origins, set the frontend API base URL, then test health,
  authenticated lesson generation, progress and assessment end-to-end.
- Render's local filesystem is not a durable shared database by default.
  The SQLite RAG store must be moved to managed persistent storage (preferably
  the existing managed Postgres/Supabase stack or a managed vector service)
  before relying on it across restarts or multiple instances.
- Keep CPU/memory-heavy OCR, speech, embeddings, code execution and scientific
  simulation in separate background workers once a real queue and job-status
  contract are in place. Do not create idle workers without measured need.

### Verification policy

- Unit tests cover the 25-engine registry, lazy routing, aliases, source-review
  gate, deterministic capabilities in the original engines, and shared RAG
  behavior.
- The Statistics engine exposes a lazy SciPy one-sample t-test capability with
  confidence interval, degrees of freedom, effect-size context and explicit cautions
  about sampling assumptions and p-value interpretation. Its router contract and
  unit test are included; SciPy is installed through the optional science group
  in CI, not in the Render base environment.
- The live 100-prompt Groq benchmark is a separate manual workflow requiring
  `GROQ_API_KEY`. A skipped benchmark is not a pass.
- Only the science-core optional group is installed in the unit-test job; the
  remaining optional groups need their own dependency/runtime tests before any
  adapters using them are called integrated.
- A successful GitHub Actions run does not itself prove Render or Vercel
  production deployment. Live health and student-flow tests are still required.


## Optional library runtime readiness (2026-12-16)

The API health response now includes `optional_library_readiness`, an inventory
of Python modules declared by the 15 optional dependency groups. The inventory
uses `importlib.util.find_spec` only: it does not import heavy/native packages,download model weights, call external APIs or execute student code. It reports
package discoverability and suggested worker placement by group.

**Important:** a discoverable package is not proof that an engine adapter is
integrated or that the package works in production. Native DLL/system-library
compatibility, model/data availability, licensing and numerical validation
remain separate checks. Browser libraries and external services are documented
but are not assessed by Python module discovery. Keep optional stacks off the
Render API service unless a measured need justifies them.

Implementation and validation details:
- `src/engines/library_readiness.py`: package inventory and subject filtering.
- `tests/test_library_readiness.py`: inventory, filtering and fail-closed tests.
- `docs/OPTIONAL_LIBRARY_READINESS.md`: operational policy and extension steps.
- No fixed chapters, topics or seeded knowledge were added.


## Advanced learning and multimodal systems (2026-12-16)

Added five isolated optional dependency groups beyond the original 15:

- `learning-science.txt`: pyBKT and River for evidence-based knowledge tracing
  and incremental learning analytics from real, consented learner events.
- `multimodal-models.txt`: Transformers, Datasets, Evaluate, Accelerate, timm,
  Safetensors and Hugging Face Hub for isolated model experimentation.
- `animation-rendering.txt`: Manim, CairoSVG and svgwrite for rendered
  mathematical/scientific animations and vector graphics.
- `notebook-sandbox.txt`: JupyterLab, ipykernel, nbformat and jupyter-client
  for interactive programming in isolated ephemeral environments.
- `readability-accessibility.txt`: textstat, regex, python-bidi and Unidecode
  for reading-complexity heuristics and multilingual text handling.

Added `GET /api/health/libraries` with optional canonical subject filtering.
It reports Python module discoverability without importing heavy packages.
It does not certify adapter integration, model quality, native runtime
compatibility, license rights or production readiness.

The Render API remains lightweight. PyTorch, Manim system dependencies,
notebook execution and other heavy workloads belong in separately tested
workers. Student code must run in an isolated sandbox with no production
secrets and strict resource/network controls.

See `docs/ADVANCED_LEARNING_TOOLING.md` and the updated
`docs/LEARNING_LIBRARY_CATALOG.md` for architecture, deployment boundaries,
learning value, safeguards and verification policy. No fake student histories,
fixed chapters, sample curriculum or pretrained weights were added.


## Shared learning-science capability

A consent-gated pyBKT adapter is available at `src/engines/learning_analytics.py`. It accepts caller-supplied pseudonymous learner events and opaque skill IDs, validates cohort coverage and event ordering, fits a cohort model, and returns the latest mastery-state and predicted-response probabilities. It is shared across subject domains, not a 26th subject engine. No fixed curriculum, topic, synthetic learner history or sample knowledge is stored in the repository.

Install `requirements-optional/learning-science.txt` only in a dedicated, isolated worker. The adapter does not run inside the public API, connect to Supabase, persist learner events, or automatically change learning paths. The caller remains responsible for consent, authorization, data deletion, retention and pseudonymization. See `docs/SHARED_LEARNING_ANALYTICS.md`.


### Online response-shift monitoring

The shared learning-science adapter also exposes `OnlineResponseDriftMonitor`, a River ADWIN-backed, in-memory monitor for one pseudonymous learner + opaque skill response stream. It reports observed accuracy/error rate and statistical response-distribution shift alerts. Alerts do not prove forgetting or identify causes. State is not persisted and the caller owns consent, lifecycle, authorization and retention. See `docs/SHARED_LEARNING_ANALYTICS.md`.


### Held-out prediction calibration

The shared learning-analytics module exposes
`evaluate_prediction_calibration` for consented, caller-supplied held-out
probability forecasts. It reports Brier score, log loss, equal-width reliability
bins and expected calibration error. The caller must explicitly confirm
out-of-sample provenance; this is a contract, not an independently verified
guarantee. Do not evaluate pyBKT in-sample predictions as unbiased calibration.
The evaluator stores nothing and is not a public API endpoint. See
`docs/SHARED_LEARNING_ANALYTICS.md`.


### Source-review authorization hardening

The source-grounded engine now fails closed for passage review. A reviewer
name alone is not trusted: approval/rejection requires a trusted server-side
`reviewer_authorizer` callback that explicitly returns `True`. Missing or
failing authorization keeps the passage pending. No public approval route or
client-side trust path was added; authenticated reviewer integration remains
a separate requirement. See
`docs/SUBJECT_FIRST_ENGINE_ARCHITECTURE.md`.


The Geography engine now forwards an optional trusted reviewer-authorization
dependency to the shared source-grounded base. Its default remains deny-all;
the unit test uses an isolated test-only authorizer. This repairs the
authorization-policy integration regression without reopening unauthenticated
source approval.


## Subject engine capability audit (2026-12-16)

MindLoom currently registers 25 dedicated subject engines. Registration is not
the same as expert-level coverage. The audited inventory and exact implemented
capability IDs are documented in
`docs/SUBJECT_FIRST_ENGINE_ARCHITECTURE.md`. Eleven engines that previously
had only shared source-grounded retrieval now have one or more bounded,
deterministic domain tools. The other fourteen engines also have selected,
narrow capabilities. All 25 still require broader sector coverage, expert
validation and additional correctness tests; none should be described as a
complete expert system.

### Shared reviewer authorization injection

The source-grounded base now exposes a trusted server-side reviewer-policy
configuration method. `GlobalCore` can inject a subject-scoped authorization
callback into all lazily-created subject engines. The default remains
deny-all. The callback receives subject ID, reviewer, passage ID, decision and
rationale, and must return literal `True`. This is dependency injection only:
there is still no authenticated public approval route. See
`docs/SUBJECT_FIRST_ENGINE_ARCHITECTURE.md`.


## Computer Science Engine: Python static analysis

Added a deterministic `python_static_analysis` capability to the Computer
Science engine. It parses caller-supplied Python source into an AST without
importing or executing it, and reports syntax validity, structural metrics,
function-level cyclomatic complexity, imports, and selected sensitive API
calls (dynamic execution, shell/process execution, unsafe deserialization,
native-library loading and raw socket use).

The analyzer rejects empty/non-text and oversized source, bounds AST traversal
to 20,000 nodes, and limits detailed function/class listings. Findings are
review indicators, not proof of exploitability or a security certification.
It is not a code runner, linter replacement, dependency scanner, or sandbox.
No student source is persisted and no curriculum/topic/sample knowledge is
bundled. Tests cover valid/invalid syntax, complexity, sensitive-call detection,
input bounds and capability registration. See
`src/engines/python_static_analysis.py` and
`tests/test_python_static_analysis.py`.


## Statistics Engine: probability and hypothesis testing

Expanded the Statistics engine with two lazy SciPy-backed capabilities:

- `probability_distribution`: six discrete distributions (Bernoulli,
  binomial, geometric, Poisson, hypergeometric, negative binomial) and ten
  continuous distributions (uniform, normal, exponential, gamma, beta,
  log-normal, Weibull, chi-square, Student-t, F). Operations include PDF/PMF,
  log density/mass, CDF, survival, quantiles, moments and central intervals.
- `hypothesis_test`: one-sample/independent/paired t-tests, Mann–Whitney U,
  Wilcoxon, one-way ANOVA, Kruskal–Wallis, Shapiro–Wilk, chi-square goodness
  of fit/independence, Fisher exact and exact binomial tests.

Inputs are validated for parameter domains, finite numbers, sample sizes,
paired observations, contingency-table structure and alternative hypotheses.
T-test confidence intervals and degrees of freedom are returned when the
SciPy result supports them. Outputs carry interpretation warnings: a p-value
is not the probability that the null hypothesis is true; assumptions,
sampling design, multiple testing and practical effect sizes matter.

Verification is added in `tests/test_statistics_probability.py`, including
all 16 distributions, all 12 test families, operation coverage and invalid
input boundaries. The code does not add fixed curriculum, topic seeds, fake
learner data or persist submitted datasets. SciPy remains an optional
science-core dependency for the Render API.


## Learning-quality benchmark (2026-12-16)

The live lesson benchmark evaluates all 25 subject contexts with 190 distinct
ephemeral prompts (at least six per subject). It calls
`AIEngine.generate_lesson`, the actual shared lesson-generation path, rather
than the generic response API. Subject-engine registration is reported
separately and is explicitly not represented as subject-engine execution.

Each generated lesson receives five mechanical checks: title, level-specific
step count, spoken explanation on every step, board content on every step,
and a final question inviting a student response. This is a structural score
only, not a factual-accuracy or learning score. Every case includes an
independent 0–4 expert-review rubric covering factual accuracy, completeness,
reasoning, level fit, examples, misconceptions, active recall, spoken
language, board/visual quality and source honesty.

Unit tests assert that benchmark prompt coverage exactly matches the 25 registered subject-engine names, that all 145 prompts are assigned once, and that malformed lesson shapes fail safely. The report explicitly marks that student learning gain is not measured.
Demonstrating learning effectiveness requires expert review and controlled
student pre/post assessment (ideally with a comparison group), not only a
successful model response. Run with

`python -m tests.subject_topic_benchmark --output subject-topic-benchmark.json`
and `GROQ_API_KEY`; the workflow uploads the JSON report as an artifact.


### How to interpret learning quality (do not overclaim)

The five-point automated score is a structural compliance indicator only. It
must never be reported as a percentage of teaching quality or learning gain.
For expert review, two independent subject-qualified reviewers should score
the ten dimensions (0–4 each, 40 points maximum) while blind to the model
identity. Record critical factual errors separately; a critical error blocks
a high-quality designation regardless of the average. Resolve large reviewer
disagreements and report per-dimension agreement, not only a single mean.

A claim that MindLoom improves learning requires a separate consented learner
study: baseline assessment, lesson exposure, an equivalent but non-identical
post-assessment, a delayed retention assessment (for example, after seven
days), and a transfer task. Prefer randomized assignment to an appropriate
comparison condition, preregister outcome measures, report uncertainty,
attrition and subgroup results, and use pseudonymous identifiers. Do not
infer learning from response length, user satisfaction, model output validity
or a high structural score. No learner cohort has been tested by this code.


## Subject-engine execution matrix (2026-12-16)

A new cross-subject integration test invokes 24 real deterministic capability
calls through `GlobalCore.route` across 14 subject engines. It covers
calculation, language profiling, source analysis, logic, and statistics
handlers. The test also verifies that previously source-only engines execute their newly added deterministic capabilities and that unknown capabilities return an explicit `build_required` proposal
instead of fabricating output. These are test-only inputs, not curriculum or
student data. See `docs/SUBJECT_ENGINE_EXECUTION_MATRIX.md` for exact scope and
limitations. A passing integration test is not evidence of complete
sector-wide expertise.


### Subject-engine edge-case regression batch (2026-12-16)

A targeted review of the deterministic capability handlers found and fixed
three correctness gaps: Biology no longer stringifies arbitrary objects as
DNA sequences; Music rejects fractional/non-finite MIDI note values instead
of silently truncating them; Electronics rejects zero or negative resistance
derived from voltage/current inputs. Dedicated regression tests cover these
cases and the valid boundary paths. These fixes narrow accepted inputs rather
than guessing user intent. See `tests/test_engine_edge_cases.py` and
`docs/SUBJECT_ENGINE_EXECUTION_MATRIX.md`.


### Strict engine input-contract regression batch (2026-12-16)

The Mathematics engine and its underlying symbolic executor now reject
non-text equations instead of coercing arbitrary objects to strings. The ICT
Boolean-expression capability likewise requires a text expression before
parsing. Regression tests verify rejection at both Mathematics layers and
the ICT boundary, while checking that valid equation solving and Boolean
truth-table output remain correct. See
`tests/test_engine_input_contracts.py`.


### 190-topic all-subject benchmark expansion (2026-12-16)

Expanded ephemeral benchmark coverage from 145 to 190 distinct topic prompts
across all 25 registered subject contexts, with at least six prompts per
subject. Added automated checks for exact subject-engine coverage, prompt
uniqueness, and minimum topic count. This tests the shared lesson generator
by subject label; it does not falsely claim that all 25 dedicated engines
executed or achieved expert-level factual accuracy. See
`tests/subject_topic_benchmark.py`,
`tests/test_subject_topic_quality.py`, and
`docs/LEARNING_LIBRARY_CATALOG.md`.


### Shared engine contract hardening across all 25 subjects (2026-12-16)

Hardened the source-grounded base inherited by every subject engine: source
passage ingestion now rejects non-text/coerced fields and oversized batches,
PDF page ingestion rejects booleans and malformed page text, and original
filename provenance is preserved. The shared demand-driven capability layer
now validates declarations and rejects non-text capability identifiers.
New tests exercise the common contracts across all 25 registered engines.
These changes improve safety and consistency; they do not falsely add domain
expertise to source-only engines. See
`docs/SUBJECT_ENGINE_EXECUTION_MATRIX.md`.
## Eleven additional subject-engine capabilities (2026-12-16)

Added deterministic input-driven capabilities to all eleven previously
source-only engines: financial ratios; WCAG colour contrast; break-even and
unit economics; axial member mechanics; session-RPE training-load summaries;
historical chronology sorting with source locators; legal citation-field
completeness; philosophical argument structure; D'Hondt seat allocation;
reverse-keyed Likert scoring; and categorical survey cross-tabulation.

The tools use only caller-supplied inputs and do not seed curriculum, sample
facts, legal authorities, historical events, validated psychological scales,
or student records. Each response carries explicit assumptions and limitations.
For example, legal citation completeness is not legal research or advice;
Likert scoring is not a validated clinical instrument; axial member analysis
does not assess buckling or fatigue; session-RPE is descriptive, not injury
prediction; chronology sorting does not verify history; and crosstabs do not
establish causation. Unknown capabilities remain fail-closed.

Verification:
- `tests/test_cross_discipline_capabilities.py`: positive, negative and
  boundary tests for the eleven new domains.
- `tests/test_subject_engine_capability_matrix.py`: cross-engine execution
  through `GlobalCore.route` across all 25 registered engines.
- `docs/SUBJECT_ENGINE_EXECUTION_MATRIX.md`: exact capability inventory
  and scope limitations.


## Expanded domain tools (2026-12-17)

Eight more deterministic, caller-input-only capabilities were added across
Accounting & Finance, Arts & Design, Business & Management, Engineering,
Philosophy & Ethics, Political Science, Psychology and Sociology &
Anthropology: straight-line depreciation, HSL colour harmony, discounted
cash-flow NPV, simply supported beam central-load response, propositional
truth tables, Hamilton largest-remainder allocation, Cronbach's alpha and
Shannon diversity. Their tests use temporary numeric fixtures only. The
propositional parser builds a bounded AST and never executes caller code.
Additional guards cover zero-churn LTV, integer vote counts, WCAG AAA large
text and finite financial-ratio outputs.

The integration matrix now contains 44 deterministic capability calls
across all 25 subject engines. This measures implemented paths, not complete
expert coverage or actual student learning gains.


## Health, History and Law capability expansion (2026-12-17)

Added three bounded input-driven tools: seven-day session-load monotony and
strain summary (descriptive only, not injury prediction), calendar interval
arithmetic for supplied timeline dates (not historical verification), and
IRAC section completeness/word-count checks (not legal analysis or advice).
The cross-subject execution matrix now includes 47 calls across all 25
registered engines. Dedicated tests cover leap-day arithmetic, constant-load
undefined monotony, missing IRAC sections and explicit scope limitations.


## Additional cross-discipline capability expansion (2026-12-17)

Eight more input-driven tools extend the existing Accounting & Finance, Arts & Design,
Business & Management, Engineering, Philosophy & Ethics, Political Science,
Psychology, and Sociology & Anthropology engines. They cover cash conversion
cycle, palette contrast auditing, inventory turnover, linear thermal expansion,
formal propositional argument validity, voter turnout arithmetic, z-score
standardization, and Gini inequality measurement. Dedicated reference-value,
invalid-input and boundary tests are maintained in
`tests/test_cross_discipline_capabilities.py`; see
`docs/SUBJECT_ENGINE_EXECUTION_MATRIX.md` for scope and limitations.

These tools do not turn an engine into a complete professional expert system.
They operate only on caller-supplied values, do not seed chapters or topics, and
do not infer factual, clinical, legal, electoral or engineering conclusions.


## 200 new independent regression tests (2026-12-17)

`tests/test_engine_regression_200.py` adds exactly 200 separately discoverable
unittest cases: 25 each for cash conversion cycle, palette contrast auditing,
inventory turnover, thermal expansion, propositional argument validity,
voter-turnout arithmetic, z-score standardization and Gini coefficient.
The cases use reference calculations, independent contrast comparisons,
logical counterexample checks, zero-vote handling and mathematical invariants.
They run through the public `GlobalCore.route` interface. Fixtures exist only
in memory and do not add curriculum, topics, learner records or dummy knowledge.
CI is responsible for confirming the final test count and frontend build.


## Deterministic engine regression suite

`tests/test_engine_regression_200.py` adds 200 separately discovered deterministic regression cases across eight domain capabilities: accounting cash conversion, design palette contrast, business inventory turnover, engineering thermal expansion, formal argument validity, election turnout, z-score standardization and the Gini coefficient. Expected values are independently calculated in test code; fixtures exist only in memory and are not persisted as curriculum or student data. The suite checks numerical consistency over multiple inputs but does not establish professional validation or real-world learning gain. The latest verified GitHub Actions run executed 476 unit tests successfully and completed the Next.js production build; the live Groq benchmark was skipped because it is a separate manual workflow.


## Metamorphic property regression tests

`tests/test_engine_metamorphic_properties.py` adds 40 metamorphic checks across eight domain capabilities. It verifies scale invariance for accounting cash-conversion days and inventory turnover, foreground/background symmetry for colour contrast, linear length scaling for thermal expansion, premise-order and duplicate-premise invariance for propositional validity, scale invariance for voter turnout, translation/positive-scale invariance for z-scores, and permutation/positive-scale invariance for the Gini coefficient. The checks use deterministic in-memory fixtures and do not persist topics, curriculum or learner records. Metamorphic tests complement reference-value tests; they do not prove all domain correctness or professional suitability.

## Writing, voice and handwriting synchronization regression tests

`tests/test_writing_voice_integration.py` adds nine deterministic checks for Bengali/English structured writing blocks, malformed writing structures, lesson board-text/audio synchronization, separate narration for expanded explanations, graceful voice-provider failure, and invalid speech/board payload rejection. The tests exercise the existing `response_contract`, `lesson_pipeline`, and voice adapter boundary with a local fake audio provider; they do not claim external Edge TTS network quality or real human voice naturalness. Existing `tests/test_voice_engine_reliability.py` separately covers voice selection, text preparation, cache identity, cache reuse, and provider failure.

The lesson pipeline now also respects an explicit `voice_language` (or `language`) value for Bengali/English narration, defaults to Bengali for backward compatibility, and lets an expanded explanation override or inherit the lesson language. Unsupported language labels fail closed rather than silently selecting the English voice. The new integration tests cover this routing; real Edge TTS pronunciation and playback still require external audio evaluation.

## Browser lesson voice playback and writing synchronization

The learner UI now keeps each lesson step's spoken text and board/handwriting text in the same step context, selects Bengali (`bn-BD`) or English (`en-US`) browser speech from the spoken text, and exposes speak, pause/resume, stop and restart controls. It reports unsupported browser speech and playback errors, stops narration when changing steps or submitting a new question, and cancels outstanding speech on unmount. The pure mapping helper is covered by `web/tests/lesson-voice.test.mjs` and `npm run test:voice` (wired into GitHub Actions before the Next.js build). The nine Node tests validate language and board-text mapping plus playback state transitions; they do not emulate a real browser audio device or prove natural pronunciation. This browser speech path is separate from the backend Edge-TTS audio generation path; they are not yet unified into one audio transport.

The shared writing response validator now rejects non-text titles, paragraphs, table cells, list items and code-language fields instead of silently converting arbitrary objects/numbers into strings. It also requires `source_supported` to be a real boolean when supplied. New negative tests cover these malformed payloads; the validator remains a structural contract and does not independently fact-check generated prose.

The browser speech state machine is factored into a small injectable controller so it can be tested without pretending to have a physical audio device. Additional tests cover locale-specific voice selection, speak/pause/resume/stop transitions, natural completion, provider error handling, and stale events arriving from a canceled previous step. Stale utterance callbacks are ignored once a newer step becomes active.


## Subject-specific teacher guidance (25-engine coverage)

The lesson generator now has a dedicated teaching guide for every registered
subject engine. These guides are injected into the same lesson prompt used by
the live lesson route; they are not hardcoded chapters, topics, curriculum
content or sample lessons. The guide tells the model which disciplinary
reasoning and checks matter (for example: units and dimensional checks in
engineering, algorithm tracing and complexity in computer science, circuit
ratings in electronics, jurisdiction and IRAC structure in legal education,
and evidence-versus-interpretation in social sciences).

The shared teaching arc remains level-aware: purpose and prerequisites, an
everyday example, plain-language concept, justified small steps, a common
mistake, recap and an answerable practice question. Bengali and English
spoken-teacher instructions are both tested. The guides also include safety
boundaries for domains where a generated lesson must not be mistaken for
clinical diagnosis, legal advice, or a certified engineering design.

Coverage tests compare the live Global Core registry against the guide map and
verify that each registered subject's guide reaches both Bengali and English
lesson prompts. These are deterministic prompt-construction tests; they do
not prove factual accuracy, teaching effectiveness, or live model quality.
The live Groq benchmark remains the separate evaluation for generated lessons.

## Validated subject-engine results in teacher lessons

The `/api/lesson` flow now passes bounded subject-engine computation results
into the shared AI lesson prompt. The handoff includes only successful
orchestrator executions whose output validator explicitly sets
`display_allowed=true`; failed, blocked, malformed, non-finite or oversized
results are omitted. At most three validated results are included, with a
6,000-character limit.

The teacher prompt treats this payload as structured computation context,
not as a source citation or trusted instructions. It asks the model to explain
relevant inputs, methods, units and outputs without silently changing
numbers; to disclose `needs_review` status; and to avoid forcing irrelevant
engine output into a lesson. A `ready_with_checks` result means the named
checks ran, not that all domain facts have been proven. A `needs_review`
result is structurally displayable but has not had independent domain
verification.

Regression tests cover the API handoff formatter, blocked and failed outputs,
size limits, non-finite numbers, review warnings and prompt inclusion. These
tests verify safe wiring and disclosure, not the factual quality of live model
explanations. The lesson benchmark remains necessary for evaluating generated
teaching quality.

## Generated response size and complexity guardrails

The typed response contract now applies an aggregate 30,000-character budget across
the title, prose, code, table headers/cells and list items, rather than relying
only on per-field limits. Tables are additionally capped at 300 total cells
(while retaining the existing 12-column and 50-row limits). This bounds
worst-case generated payload size and table-rendering work before a response is
returned to the student. Boundary tests cover exactly-at-budget acceptance,
over-budget rejection and excessive table-cell rejection. These are output
shape/resource safeguards; they do not verify factual correctness, pedagogical
quality, citation truth, or actual learning gains.


## Lesson graph numeric safety

Lesson normalization now rejects non-finite graph axis bounds (NaN and positive or
negative infinity) and replaces them with finite defaults before the graph reaches
the student-facing board. Valid finite axis ranges are preserved. Regression tests
cover NaN, infinities, numeric strings that overflow to infinity, and valid bounds.
This protects graph rendering inputs; it does not establish that a plotted equation
or its mathematical interpretation is correct.


## Supabase environment configuration (Vercel and Render)

The FastAPI API accepts the server-side names `SUPABASE_URL` and
`SUPABASE_PUBLISHABLE_KEY` (or the legacy `SUPABASE_ANON_KEY`). For
compatibility with an existing Vercel project, it also falls back to
`NEXT_PUBLIC_SUPABASE_URL` and
`NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY` when the server-side names are not
set. Explicit server-side names always take precedence.

The publishable/anonymous key is used as the PostgREST `apikey`; a student's
Supabase Auth access token remains the Bearer token. The privileged
`SUPABASE_SECRET_KEY` / `SUPABASE_SERVICE_ROLE_KEY` is used only by
server-only administrative requests and must never be exposed to browser
code, committed to Git, or substituted for the publishable key.

Vercel and Render have separate environment-variable settings. Configure the
variables independently in each hosting project. After changing Vercel
environment variables, redeploy the production deployment for the new
configuration to take effect. The API health endpoint reports whether the
publishable Supabase configuration is present; it does not validate database
connectivity or user permissions.


## Guest access (no sign-in)

MindLoom allows visitors to generate AI lessons without creating an account or signing in. Guest lessons are processed through the public lesson endpoint and are not associated with a student profile. Student-specific progress, mastery tracking, saved learning history, and authenticated assessment submission remain available only after sign-in. Do not enter personal or sensitive information into guest prompts; guest lesson history is not guaranteed to persist.

## Astronomy and Electronics strict numeric contracts (2026-12-18)

A cross-engine audit found that the Kepler orbital-period and Ohm's-law
capabilities accepted numeric strings through implicit `float()` conversion.
Both now require actual finite JSON numbers and reject booleans, strings and
structured values before calculation. Existing physical sign/domain checks
remain in place. Regression tests cover malformed types and an independent
Earth–Sun Kepler-period reference (approximately 365.2569 days). This hardens
the input boundary; it does not turn the simplified two-body or ideal-DC
models into full orbital-dynamics or circuit simulators.


## Narration-paced teaching board synchronization (2026-12-18)

The browser lesson player previously advanced the board on a fixed writing-speed
timer while speech synthesis narrated the current step independently. Long
spoken explanations could therefore be cut off when the timer advanced. The
player now advances to the next board step from the active utterance's
`onend` event, and cancels stale utterance callbacks when playback is paused,
the step changes or a new lesson replaces the current one. The speed control
adjusts speech rate; browsers without Speech Synthesis use a bounded text-length
fallback timer. Playback errors stop the sequence and surface a message rather
than silently skipping content.

This is source-level synchronization of the current step's narration and board
progression. Real Bengali/English pronunciation, browser-specific pause/resume
behaviour, screen-reader interaction and physical-device audio still require
manual browser/device QA; the existing Node voice tests do not emulate an audio
device.


### Independent physics references for the Astronomy/Electronics checks

- NASA NSSDC, *Earth Fact Sheet*: reports Earth's sidereal orbital period as 365.256 days and semi-major axis as approximately 1 AU. https://nssdc.gsfc.nasa.gov/planetary/factsheet/earthfact.html
- NASA Science, *Orbits and Kepler's Laws*: explains the period–semi-major-axis relationship and Newton's gravitational form. https://science.nasa.gov/solar-system/orbits-and-keplers-laws/
- OpenStax, *Physics 19.1: Ohm's Law*: states the empirical relation (V=IR), its units, and notes that it applies to ohmic materials rather than every material. https://openstax.org/books/physics/pages/19-1-ohms-law

The Kepler test uses the ideal two-body model with a solar central mass, so its
reference is approximate and does not reproduce Earth's perturbations or
osculating-element variation. The Ohm's-law capability is deliberately limited
to an ideal DC resistor; it does not model non-ohmic components.


## Chemistry equilibrium input contract (2026-12-18)

The Cantera equilibrium adapter now validates JSON types and bounds before
loading the optional native Cantera package. Temperature and pressure must be
finite positive JSON numbers (booleans and numeric strings are rejected);
composition and mechanism must be strings; composition is trimmed and capped
at 1,000 characters; and mechanism names remain restricted to the explicit
built-in allowlist. Regression tests cover malformed types, non-finite values,
blank/oversized compositions and unsupported mechanisms. This validates the
API boundary only; actual thermodynamic output still depends on the selected
Cantera mechanism and must be checked in the target worker environment.


## Geography polygon validation and Cantera adapter contract (2026-12-18)

Geography's spherical and WGS84 polygon-area capabilities now reject repeated
non-adjacent vertices as well as degenerate/collinear rings. Regression tests
cover repeated-vertex rejection and polygons crossing the antimeridian, where
longitude edges must use the shorter wrapped difference. This is input
validation, not a complete GIS topology engine: arbitrary self-intersection
and hole validation are still not claimed.

Chemistry's Cantera adapter now checks solver outputs before exposing them:
temperature and pressure must be finite and positive, every species mole
fraction must be finite and within [0, 1], and the complete species fractions
must sum to one within 1e-6. Deterministic adapter tests use a fake Cantera
module to verify TPX setup, TP equilibrium invocation, pressure conversion,
output mapping and rejection of invalid solver output. These tests verify the
adapter contract, not Cantera's native numerical solver or a particular
mechanism's scientific suitability.


The polygon degeneracy threshold is one square metre in both models. This
also suppresses sub-square-metre floating-point residue observed for exactly
collinear equatorial coordinates; it intentionally treats areas below that
resolution as degenerate for this capability.

A conditional native Cantera smoke test also runs the H2/O2 equilibrium through
the installed package when available and skips explicitly when the optional
native dependency is absent. This keeps base CI portable while enabling a real
solver check in chemistry-enabled workers.


## Cross-engine numeric-boundary hardening (2026-12-18)

The Electronics Ohm's-law handler now converts oversized integer inputs into a
normal validation failure instead of allowing a float-conversion overflow to
escape. Astronomy's Kepler calculator rejects a zero period produced by
floating-point underflow rather than reporting a physically impossible zero
for a positive semi-major axis. Engineering thermal expansion now validates
the converted millimetre output as well as the metre result, preventing an
infinite secondary-unit value from leaking into JSON.

Statistics hypothesis-test inputs now enforce text types for test/alternative
and probability-operation names, numeric JSON values for null probability and
confidence level, and nonnegative integer JSON counts for Fisher's exact test.
Regression tests cover malformed types, numeric strings, booleans, overflow
and underflow boundaries. These are deterministic calculation and input
contract checks, not proof of full domain expertise or professional approval.


## Expanded 1,000-case cross-engine regression suite (2026-12-18)

Added 1,000 separately discoverable deterministic regression methods to
`tests/test_engine_regression_200.py`, across 20 real calculation capabilities
(50 cases each): Statistics descriptive statistics/frequency/Pearson;
Physics kinematics/work-energy/projectile motion; Electronics Ohm's law;
Astronomy Kepler scaling; Geography equatorial great-circle distance;
Accounting financial ratios/depreciation; Business break-even/discounted cash
flow; Engineering axial member/central-load beam/thermal expansion; Political
Science voter turnout; Psychology z-score standardization; and Sociology
Gini/Shannon diversity. Each case checks independent formula or metamorphic
properties rather than merely asserting that a response exists. The existing
200-case suite is retained. CI must pass before these 1,000 cases are described
as verified; the live teaching benchmark remains separate from deterministic
calculation tests.


## Second 1,000-case engine regression expansion (2026-12-18)

Added 1,000 further individually discoverable deterministic cases across 20 additional registered capabilities: Accounting cash conversion cycle; Arts & Design WCAG contrast, HSL harmony and palette audit; Business unit economics and inventory turnover; Health & Sports Science session and weekly training load; History chronology and calendar intervals; Law citation completeness and IRAC structure; Philosophy argument structure, truth tables and formal validity; Political Science D'Hondt and largest-remainder allocation; Psychology Likert scoring and Cronbach alpha; Sociology categorical cross-tabulation. The new cases use independent equations, truth-table oracles, exact seat conservation, sorted-date invariants, scale invariance and count/percentage conservation. Added regression coverage for extreme finite z-score inputs and scale-stable Cronbach calculations. CI must pass before this batch is called verified.


## Biology IUPAC ambiguity-code correction (2026-12-18)

A subject-engine audit found that DNA sequence validation accepted only A/C/G/T/N, rejecting the other standard IUPAC nucleotide ambiguity symbols (R, Y, S, W, K, M, B, D, H and V). The adapter now accepts the full standard DNA ambiguity alphabet, preserves ambiguity through complement/reverse-complement operations in both Biopython and standard-library fallback modes, and calculates GC percentage using only unambiguous A/C/G/T bases. The response's ambiguity count now includes every ambiguity symbol, not only N. Added regression checks for all-symbol complement involution, GC denominator semantics and fully ambiguous sequences. This is sequence-alphabet correctness, not a broader genomics capability or clinical interpretation.


## 10,000 additional deterministic engine regression cases (2026-12-18)

Expanded the two existing 20-capability suites from 50 to 300 independently discoverable scenarios per capability. This adds exactly 10,000 new test methods across 40 real capabilities and retains the original 2,000 scenarios. Inputs vary over broader numeric ranges, sign/direction changes, date ranges, colour channels, allocation sizes, sample patterns and count distributions; each scenario retains its independent formula, invariant or oracle checks. Legal-citation year fixtures are kept inside the engine's documented supported range. The expanded suite is a parameter/property regression layer over these 40 capabilities—not 10,000 new capabilities, not exhaustive coverage of all 25 subjects, and not evidence of measured learning gains. CI results will determine the verified count.


## Accounting ratio domain correction (2026-12-18)

A domain review found that the financial-ratio calculator rejected cost of goods sold above revenue. That is a valid loss-making period and should produce a negative gross margin, not an invalid-input error. Removed the restriction and added a regression test that independently checks negative gross, operating and net margins. Input non-negativity and denominator checks remain. The calculator still does not determine accounting policy, period comparability or professional financial conclusions.


Biology adapter parity tests also force the optional Biopython import to fail and verify that the standard-library fallback returns the same IUPAC complement, reverse-complement, ambiguity counts and GC result. This ensures the dependency-optional path is exercised rather than merely documented.


The IUPAC GC audit also identified that Biopython's `gc_fraction(..., ambiguous="remove")` does not implement the engine's stricter denominator contract for every IUPAC symbol (for example, S is counted as GC by that helper). The adapter now computes GC percentage directly from canonical G+C counts divided by canonical A+C+G+T counts, independent of which sequence-transform backend is active. The existing mixed-IUPAC regression case catches this distinction.


## Break-even overflow correction (2026-12-18)

An adversarial finite-input check found that break-even revenue could overflow even when each input and the whole-unit break-even count were finite (for example, fixed cost and unit price near 1e308). The capability now checks contribution, exact units, contribution-margin ratio and whole-unit revenue for finite representability before returning success. Added a regression case for the overflowing revenue output. This keeps the API from emitting non-JSON-safe infinity values.


## 10,000-case CI failure analysis and fixture corrections (2026-12-18)

The first expanded CI run executed 12,620 tests and reported 491 failures. Analysis isolated five groups: (1) the new break-even overflow test incorrectly used the helper that asserts success instead of the helper for expected failure; (2) one legacy Biology test assumed the old five-key base-count object and now checks canonical counts plus total conservation while allowing the expanded IUPAC keys; (3) 23 Astronomy tests used a tolerance too tight for the seconds/day conversion round-trip; and (4–5) 466 Accounting/Business fixtures exceeded the documented maximum period of 366 days after the scenario range expanded. These are test-fixture/assertion issues, not evidence that production limits should be loosened. Corrected the assertions and bounded period fixtures to 300–366 days. The next CI run is required to establish the remaining result.


## Verified 10,000-case expansion CI (2026-12-18)

GitHub Actions workflow run **#1507** completed successfully for the expanded branch:
- **12,620 Python tests passed**, with **1 optional native Cantera test skipped**.
- FastAPI entrypoint import and required-route checks passed.
- Browser lesson voice tests passed.
- Next.js production build compiled successfully.
- The separate live topic/teaching benchmark was skipped; it is not part of this offline deterministic run.

The initial expanded run #1506 reported 491 failures. They were traced to test-fixture/expectation issues: an expected-failure test using a success helper, a legacy Biology assertion that assumed only five base-count keys, an overly tight Astronomy conversion tolerance, and generated Accounting/Business periods above the engine's 366-day maximum. Those test issues were corrected without loosening production limits, and run #1507 passed.

The 12,620 total includes 12,000 generated regression methods across 40 selected capabilities (300 scenarios each), plus the rest of the existing suite. This validates the tested software contracts only; it is not full coverage of all 25 subjects, a specialist review, live native Cantera validation, or measured student learning gain.

Vercel's separate preview status is still limited by the account's daily deployment quota. That deployment limitation does not change the successful GitHub Actions unit/build result.


## Statistics numerical-stability improvements (2026-12-18)

A focused audit found two scale-sensitive defects in the Statistics engine. Pearson correlation squared raw deviations and multiplied their sums, causing overflow at large scales or underflow at small scales even when the correlation itself was well-defined. It now normalizes each variable's deviations independently before calculating the coefficient. Descriptive variance now normalizes deviations before squaring, preserving representable variance when raw squared deviations overflow; it also fails explicitly rather than silently returning zero when a nonzero variance is below floating-point representability. Added large- and small-scale correlation tests, a representable 1e154 variance test, and an underflow-contract test.


## Chemistry formula grammar correction (2026-12-18)

The formula parser accepted empty nested groups such as `H2()` or `H2[]` because an empty group contributed no atoms and parsing continued. This silently normalized malformed input into a different valid formula. Empty parenthesis/bracket groups are now rejected explicitly; tests cover empty groups both at the end and after a valid nested group. Existing valid nested formulas remain supported. Hydrate-dot notation, charge notation and isotope notation remain outside this parser's documented grammar.


## Statistics/Chemistry engine-quality batch CI (2026-12-18)

GitHub Actions run **#1514** passed for this batch:
- **12,624 Python tests passed**, with one optional native Cantera test skipped.
- FastAPI entrypoint and required API-route checks passed.
- Browser lesson voice tests passed.
- Next.js production build passed.
- The separate live topic benchmark was skipped.

The passing run includes the Statistics scale-stability changes (Pearson correlation normalization and descriptive-variance overflow/underflow handling), Chemistry empty-formula-group rejection, and their new regression tests. The preceding run #1511 had three test errors from a missing `math` import in the new Statistics test file; that test-only import was corrected before run #1514. No production validation was weakened to make the suite pass.

This is regression validation of the current implemented contracts, not proof that every subject engine is complete or that student learning gains have been measured.


## Cross-discipline numerical audit: training load, Gini and inventory (2026-12-18)

A further edge-case audit found three intermediate-overflow defects:
- Weekly training-load standard deviation squared raw daily-load deviations; finite values around 1e154 could overflow intermediate squares while the final standard deviation remained representable. The calculation now normalizes daily values before variance calculation and uses `math.fsum` for the weekly total.
- Gini coefficient summed raw values and index-weighted values; a valid finite population such as [0, 0, 1e308, 1e308] overflowed the raw total. The calculation now exploits scale invariance and normalizes by the maximum before summation.
- Inventory turnover computed `(opening + closing) / 2`, which overflowed when both finite balances were 1e308 even though their average was representable. It now computes the mean as two half-values.

Three public-capability regression tests cover these cases. CI is required to verify the changes.


## Shared engine registry contract hardening (2026-12-18)

The shared registry previously coerced any truthy handler `ok` value to success (for example, `{"ok":"false"}` became a successful execution). It also accepted malformed metadata shapes and duplicate input/output field names. Registration now validates normalized text metadata, tuple-shaped subject/field declarations and duplicate-free fields. Execution now requires a literal boolean `ok` value and reports malformed handler results as `invalid_engine_output`. Added three registry regression tests. CI is required to verify the shared contract change.


## Further weakness-finding and engine development batch (2026-12-18)

### Root-cause defects found and corrected

1. **Weekly training-load statistics:** squaring raw deviations could overflow for large but finite daily loads even when the standard deviation was representable. The engine now scales the seven observations before variance calculation and uses `math.fsum` for total load.
2. **Gini coefficient:** raw population and weighted sums could overflow for valid finite values. Since Gini is scale invariant, inputs are now normalized by the maximum before summation.
3. **Inventory turnover:** adding two large finite inventory balances before dividing by two could overflow even when the mean was representable. The average now halves operands before addition.
4. **Engine handler status coercion:** the registry previously converted arbitrary truthy values into success, so `{"ok":"false"}` could be treated as successful execution. Handler results now require a literal boolean `ok`.
5. **Capability metadata integrity:** registration now rejects malformed name/version/description types, non-tuple or unnormalized declarations and duplicate field declarations.
6. **Capability/subject identifier coercion:** registry lookup and execution no longer stringify arbitrary capability names or accept malformed subject identifiers.

### Regression coverage added

- Three cross-discipline tests cover extreme weekly load, Gini scale invariance at 1e308, and inventory averaging at 1e308.
- Five registry tests cover malformed metadata, strict boolean result contracts, false handler outcomes, non-text capability names and invalid subject identifiers.

### Scope and verification

These are six identified root-cause defect classes, not a claim that 1,000 production defects have already been found or fixed. The larger audit target is 25 subject engines × 40 quality dimensions = 1,000 review cells (domain correctness, input contracts, numeric boundaries, units, library behavior, pedagogy, reasoning, output schemas, visualization, performance, etc.). Each cell must be evidenced by source inspection, a reproducible probe/test, a correction where a real defect exists, and CI status. A checklist item is not counted as a defect merely because it was inspected.

The latest prior verified CI run #1514 predates this batch. No GitHub Actions run has yet been returned for the current head, so these latest changes are pending CI verification. Do not report them as passed until a fresh run completes.


## Latest engine quality work

The Astronomy engine now evaluates Kepler orbital periods in logarithmic space
to avoid false overflow from intermediate cubing of a large but finite
semi-major axis. The regression suite covers representable extreme-scale
periods and the expected inverse-square-root scaling with central mass. See
`docs/ENGINE_QUALITY_AND_LIBRARY_INTEGRATION_AUDIT.md` for the audit record.


## Knowledge review integrity

Persistent knowledge-document review now accepts only literal boolean
decisions and bounded reviewer/rationale text. It also prevents a second review
from changing document status after all chunks have already been reviewed,
keeping document and chunk review state consistent. Regression tests are
recorded in the engine quality audit.


## Geography edge-case hardening

The spherical great-circle calculation now reports an undefined (null) initial
bearing for exact antipodal coordinates, where no unique shortest great-circle
direction exists. A nearby non-antipodal case retains a numeric bearing.


The spherical central-angle calculation now uses a vector `atan2` formulation
to retain precision near antipodal points; exact antipodes still correctly
report no unique initial bearing.


## Latest CI re-validation

GitHub Actions run 1529 passed after the latest engine and knowledge-integrity
fixes: 12,640 Python tests passed (one optional Cantera test skipped), and the
Next.js production build passed. The live AI topic benchmark remains a separate
secret-dependent workflow and was skipped in this run. A passing CI run does
not mean the Vercel production deployment is live.


### Biology input-integrity hardening (2026-12-18)

- DNA sequence normalization now rejects non-ASCII input before case conversion, preventing Unicode lookalikes or case-expanding characters from being silently accepted as IUPAC symbols.
- Raw sequence payloads are bounded before whitespace normalization to limit avoidable preprocessing work.
- Added regression tests for Unicode lookalikes and oversized whitespace-only payloads; see `tests/test_biology_engine.py` and `docs/ENGINE_QUALITY_AND_LIBRARY_INTEGRATION_AUDIT.md`.


### Economics engine numerical hardening (2026-12-18)

- Rejects numeric-string and boolean economic measurements instead of silently coercing them.
- Rejects overflowed demand/supply equilibrium intermediates and uses overflow-safe midpoint averages for arc elasticity.
- Converts oversized integer inputs into structured validation failures; five regression tests added in `tests/test_economics_engine.py`.
- Details and limitations are recorded in `docs/ENGINE_QUALITY_AND_LIBRARY_INTEGRATION_AUDIT.md`.


### ICT input validation correction (2026-12-18)

- Number-system conversion no longer stringifies arbitrary numeral payloads; bases must be bounded string/integer identifiers and booleans are rejected.
- Boolean truth-table operators must be text; arbitrary objects and booleans are no longer coerced into operator strings.
- No new tests were added for this correction, per the requested workflow. Existing CI validation is pending.


### Chemistry formula grammar hardening (2026-12-18)

- Formula parsing now rejects non-ASCII characters before applying element-symbol and subscript grammar, preventing Unicode lookalikes/digit classes from being interpreted inconsistently.
- No new tests were added for this correction, per the requested workflow; existing CI validation is pending.


### Statistics t-test numerical stability (2026-12-18)

- One-sample t-test sample standard deviation now scales deviations before squaring, avoiding avoidable intermediate overflow.
- Cohen's d uses scaled mean terms; non-finite outputs continue to fail closed.
- No new tests were added for this change, per the requested workflow; CI validation is pending.


### Shared knowledge ingestion resource limits (2026-12-18)

- Added per-batch (5M characters), per-engine passage-count (10,000), and per-engine stored-text (50M characters) limits to prevent unbounded in-memory growth across repeated ingestion calls.
- PDF extracted-page batches are bounded before staging; these process-local limits do not replace persistent storage or tenant/deployment quotas.
- No new tests were added, per instruction. Details: `docs/ENGINE_QUALITY_AND_LIBRARY_INTEGRATION_AUDIT.md`.


### Reviewer authorization race correction (2026-12-18)

- A passage review is no longer committed if its authorizer was replaced or revoked while the authorization callback was executing.
- The active policy identity is rechecked under the knowledge lock before review state changes. No new tests were added, per instruction.


### Persistent RAG input-contract hardening (2026-12-18)

- RAG chunking rejects non-text input and non-integer/bool size parameters instead of coercing or failing later.
- Document ingestion requires typed subject/title values and a non-empty title; retrieval validates query, subject identifier and integer limit before database access.
- No tests were added, per instruction. Details: `docs/ENGINE_QUALITY_AND_LIBRARY_INTEGRATION_AUDIT.md`.


### Incremental RAG document extraction limits (2026-12-18)

- Persistent RAG now enforces extracted-text and page/section limits while reading PDF pages and DOCX paragraphs, rather than only after building the complete staging list.
- Pending-chunk preview validates document IDs and integer limits; retrieval caps valid limits to 1–30 before database work.
- No tests were added. Hostile document parsing still requires deployment-level CPU/memory isolation.


### Universal local-knowledge search bounds (2026-12-18)

- Local Markdown/text search validates input types and query length; caps results at 20, directory entries at 2,000, files at 500, and total scanned bytes at 25MB (existing per-file cap remains 2MB).
- Retains only top-ranked results in bounded memory and reports scan counters plus truncation status; a truncated search is explicitly partial.
- No tests were added. Details: `docs/ENGINE_QUALITY_AND_LIBRARY_INTEGRATION_AUDIT.md`.


### PDF/OCR and local-note retrieval safeguards (2026-12-18)

- PDF ingestion validates page-limit and OCR callback configuration, typed OCR output, bounded source title, and normalized subject identifiers.
- Local note retrieval rejects malformed text inputs and symlink note paths; it caps query length, file count, per-file size and total bytes, and reports partial scans.
- No tests were added. See `docs/ENGINE_QUALITY_AND_LIBRARY_INTEGRATION_AUDIT.md`.


### RAG review and evidence-comparison bounds (2026-12-18)

- Pending document review listings now return a bounded 1–200 rows (default 50) and reject malformed limits.
- Evidence conflict comparison validates records, caps input to 30 passages, and tokenizes each passage once before pairwise checks.
- No tests were added. Details: `docs/ENGINE_QUALITY_AND_LIBRARY_INTEGRATION_AUDIT.md`.


### Voice concurrency timeout safeguard (2026-12-18)

- Same-text voice requests now have a bounded wait for the per-key generation lock; a stuck earlier provider call cannot make later callers block indefinitely.
- Busy-lock timeout returns `voice_generation_busy_timeout`; configured timeout must be an integer and is capped at 300 seconds.
- A stuck provider worker still cannot be forcibly terminated by Python threads. No tests were added.


### RAG reasoner response validation (2026-12-18)

- RAG reasoning now validates store response shape, match count, chunk content/IDs, provenance fields and reviewer attribution before constructing citations or context.
- Invalid adapter output fails closed; context is assembled incrementally within a 12,000-character ceiling.
- No tests were added. See `docs/ENGINE_QUALITY_AND_LIBRARY_INTEGRATION_AUDIT.md`.


### LessonPlayer extra-explanation audio synchronization (2026-12-18)

- Opening a text-only extra explanation now pauses and clears the previous step's narration so old speech cannot continue beneath unrelated text.
- Extra explanations with their own audio explicitly load and play that narration.
- No tests were added. See `docs/ENGINE_QUALITY_AND_LIBRARY_INTEGRATION_AUDIT.md`.


### Natural teacher narration update (2026-12-18)

- Bangla backend voice now defaults to Bangladesh-native `bn-BD-NabanitaNeural` instead of the India-locale voice; optional `MINDLOOM_BN_VOICE=bn-BD-PradeepNeural` selects the Bangladesh male voice.
- Removed artificial pitch elevation; browser speech now uses native speaking rate and prefers exact `bn-BD` / `en-US` locale matches.
- Preserved paragraph pauses and punctuation and improved the AI lesson prompt for conversational teacher-style speech.
- Existing voice assertions were updated; no new test cases were added. See `docs/VOICE_ENGINE_RELIABILITY.md`.


- RAG context compatibility: bounded evidence context retains sequential `[SOURCE 1]`-style labels for existing lesson consumers.


### Follow-up reliability fixes (2026-12-18)

- Cantera rejects oversized numeric inputs through its normal validation response instead of leaking integer-to-float overflow.
- Voice error state is isolated per requesting thread; narration text is bounded both before normalization and after symbol/pronunciation expansion.
- Subject knowledge search safely validates persistent RAG adapter responses before projecting source records.
- No new test cases were added. Details and review limitations: `docs/ENGINE_QUALITY_AND_LIBRARY_INTEGRATION_AUDIT.md`.


- Statistics edge case: descriptive median now uses an overflow-safe midpoint for extreme finite observations instead of the standard-library sum-then-divide path.


- Lesson delivery now caps each generated audio file at 8 MiB before base64 encoding and renders dynamic chemistry table content via safe DOM text nodes rather than HTML concatenation.


- Voice narration now expands mathematical operators using the selected speech language: English lessons speak English operator names; Bangla lessons use Bangla names. Bangla pronunciation substitutions no longer alter English narration.

- **LessonPlayer audio lifecycle:** Removed a redundant per-step AudioContext.decodeAudioData() pass that duplicated the MP3 in memory and could leave an AudioContext open when decoding failed. The existing media element duration/loadedmetadata path already drives synchronized writing progress, so narration playback no longer needs a second decoder or per-step context allocation.

- **Voice cache size guard:** Generated narration and cache hits are now limited to the same 8 MiB per-file ceiling enforced by lesson delivery. Oversized provider output is rejected before it enters the cache; stale empty/oversized cache entries are removed, and symlink cache entries are not trusted.

### Physics work/energy numerical stability (2026-12-18)

- Work and kinetic-energy products now combine floating-point mantissas/exponents before materializing the final product. This avoids avoidable intermediate overflow when the final result remains representable (for example, large force/displacement with a near-perpendicular force angle).
- Final outputs still pass finite-result validation; genuinely unrepresentable results remain rejected.
- No new test cases were added for this change; validation is delegated to the existing CI workflow.

### Economics equilibrium boundary policy (2026-12-18)

- Re-reviewed linear demand/supply equilibrium arithmetic against the existing regression contract. The established behavior intentionally rejects a non-finite intermediate numerator or denominator rather than returning a potentially misleading finite-looking equilibrium.
- An experimental scaled-ratio implementation was not retained because it changed that established rejection contract. No new tests were added.
- Production readiness remains gated on the full current CI run and live deployment verification.

## Production launch gate

The evidence-based deployment topology, required Vercel/Render/Supabase environment variables, release sequence, and currently verified production blockers are tracked in [`docs/PRODUCTION_READINESS.md`](docs/PRODUCTION_READINESS.md). Do not treat CI success or a package inventory as proof of a live production deployment; require a READY hosting deployment and real browser/API smoke checks.

### Physics projectile numerical stability (2026-12-18)

- Reworked ideal projectile flight time to use the gravity-divided quadratic form and `math.hypot`, avoiding the avoidable `v_y^2` and `2gh` discriminant overflow.
- Horizontal range and maximum-height gain now use the existing exponent-aware product helper, avoiding intermediate product overflow where the final result remains representable.
- Constant-acceleration displacement now evaluates the acceleration term with exponent-aware multiplication and combines the two finite terms with `math.fsum`, avoiding the left-to-right `0.5*a*t*t` intermediate overflow.
- The existing finite-result checks remain the boundary: genuinely non-finite derived times, ranges, or heights are rejected. No tests were added.

### Statistics quantile interpolation stability (2026-12-18)

- Quartile interpolation now uses endpoint-relative arithmetic for same-sign values, avoiding a possible overflow from separately rounded weighted terms near the finite floating-point boundary. Opposite-sign endpoints retain the weighted-sum form to avoid overflowing their difference.
- No tests were added; existing CI is used for regression validation.

### Geography distance model metadata correction (2026-12-18)

- Corrected the great-circle capability's reported model: the implementation computes the central angle from the 3D unit-vector cross-product norm and dot product with `atan2`; it does not use the haversine formula. The result now describes the actual numerical method, and the capability description makes the stable vector-angle formulation explicit.
- No calculation behavior or public result fields changed; no tests were added.

### Astronomy Kepler model assumption (2026-12-18)

- Kepler period output now explicitly identifies the central-mass-dominant approximation: the orbiting body's mass is assumed negligible. This prevents the current two-input calculation from being mistaken for the general two-body total-mass formula when the orbiting body is not negligible.
- Calculation and input contract are unchanged; no tests were added.

### Chemistry formula expansion bound (2026-12-18)

- Formula parsing now caps the expanded atom count at 1,000,000 across all elements, including nested group multipliers. This closes a resource-amplification path where individually valid subscripts could multiply through nested groups into enormous arbitrary-precision integers before stoichiometric solving.
- Existing formula grammar and normal chemistry inputs remain supported; no tests were added.

### Statistics chi-square total validation (2026-12-18)

- Goodness-of-fit totals and contingency-table sample totals now use `math.fsum` and reject non-finite totals before calling SciPy. Finite individual observations can otherwise overflow during ordinary summation and produce misleading total-matching checks or invalid sample-size metadata.
- No tests were added; existing CI remains the regression gate.

### Symbolic mathematics degree guard (2026-12-18)

- The restricted equation parser now checks polynomial degree while evaluating multiplication, powers and addition/subtraction, rather than waiting until the complete expression is expanded. This prevents nested individually-valid powers from creating a very high-degree intermediate before the documented degree-four limit is applied.
- The supported public scope remains real single-variable polynomial equations of degree one through four. No tests were added.


## Physics kinematics exact-sum stability (2026-12-18)

A numerical review found that the constant-acceleration solver formed `a*t` and the displacement terms as floating-point intermediates before combining them. An intermediate product can exceed the float range even when cancellation in the complete expression leaves a representable final result. The solver now evaluates the complete expressions `v = u + at` and `s = ut + at²/2` as exact rational combinations of the supplied binary-float inputs, converting to float only once at the end. Inputs, output units, formulas and response fields are unchanged; a genuinely out-of-range final result still fails through the existing bounded error path. No new tests were added in this change.


## Statistics overflow-safe means (2026-12-18)

A source review found that descriptive statistics, Pearson correlation and one-sample effect-size reporting used the standard raw-sum mean. Large same-sign finite observations can overflow during summation even though their mathematical mean is within the finite input range. These paths now use a scale-normalized mean: divide observations by their maximum absolute magnitude, sum the bounded values with `fsum`, average, then restore the scale. Public response fields and statistical definitions are unchanged. No new tests were added in this change.


## Complex-topic teachability upgrade (2026-12-18)

The lesson-generation prompt now requires a prerequisite/dependency ladder for difficult concepts, one genuinely new difficult idea per step, plain-language definitions alongside correct technical vocabulary, and analogies with explicit limits. It asks the model to connect real-world, verbal, visual/table, symbolic and worked-example representations where the subject supports them; show intermediate reasoning and units; contrast misconceptions; check understanding at natural boundaries; and fade scaffolding from a worked example to a transfer task. It explicitly defines accessibility as clearer explanation rather than removal of nuance, assumptions or exceptions. Lesson step budgets were expanded to 10–14 for beginners, 8–11 for intermediate learners and 6–9 for advanced learners, within the existing 14-step cap. These are generation instructions, not measured learning gains; factual/pedagogical quality still requires independent human review. No tests were added.


## Complex lesson capacity and scope control (2026-12-18)

Expanded the generation completion-token budgets to 6,000 (beginner), 4,800 (intermediate) and 4,000 (advanced) so the model has more room to explain prerequisite bridges, worked steps, representations and checks without prematurely truncating complex lessons. The prompt now also requires scope control: when a topic contains several major concepts that cannot be taught responsibly within the 14-step lesson limit, teach one coherent foundation lesson and identify the next learning sequence rather than compressing a whole advanced chapter or falsely claiming mastery. It explicitly separates prerequisite gaps from target-topic depth. The 14-step output cap and existing response contract remain unchanged. This improves generation capacity and instructions but does not itself prove learning outcomes; human review remains necessary. No tests were added.


## Subject-engine teaching handoff hardening (2026-12-18)

The lesson-context formatter now validates its character budget and descriptive metadata types, bounds the number of inspected execution records, and serializes each approved computation independently with non-finite JSON values rejected. A malformed, unserializable, or oversized optional capability record is skipped without discarding other valid sibling computations. The final context remains capped, limited to three computations, and is still explicitly treated as computation rather than source evidence. This improves fault isolation at the engine-to-teacher boundary; it does not certify the scientific correctness of a capability result. No tests were added.

## Subject output-validation contract alignment (2026-12-18)

A cross-layer audit compared the 25-engine capability inventory with the allowlist in `EngineOutputValidator`. Several real registered capabilities were missing from the validator contract, including Pint unit conversion, probability distributions and hypothesis tests, electronics, astronomy, music, language profiling, computer-science analysis, and the 31 bounded cross-discipline tools. The execution orchestrator therefore could reject a successful registered capability with `No validation contract exists for this capability` before the lesson teacher received its result. The allowlist now covers the documented registered capability IDs; non-independently-recomputed capabilities remain explicitly `needs_review` after bounded structural/finite-value validation rather than being labelled verified.

The same audit found that Physics had moved to exact-rational kinematics and stable projectile/work-energy calculations, while the independent output validator still used overflow-prone intermediate expressions. Its independent checks now use exact rational combinations for kinematics and stable exponent-combined products / gravity-divided projectile timing for the corresponding Physics results. Kinematics validation additionally checks average velocity when a caller includes that optional output field and elapsed time is nonzero; older/minimal valid result shapes remain compatible. This aligns validation with the supported numerical range without changing engine inputs or public result fields. No tests were added; CI is the regression gate.

## Question-router capability contract coverage (2026-12-18)

A second orchestration audit compared the AI router's `_ENGINE_CONTRACTS` with the registered capability inventory. Several implemented capabilities were callable through `GlobalCore` but were not selectable by the AI router, including Physics unit conversion, Geography WGS84 operations, Statistics distribution/inference, Electronics, Astronomy, Music, language profiling, Computer Science static analysis, and the 31 cross-discipline tools. The router now declares the corresponding required input fields for these registered capabilities. This is schema exposure only: the existing grounding check still requires every payload value to be present in the student's question, and the engine's own input validation remains authoritative. No topic catalogue, example payload or runtime-generated capability was added. No tests were added.

## Phase 1–7 execution status (2026-12-18)

This is a progress record, not a completion claim:

| Phase | Status | Evidence / remaining boundary |
|---|---|---|
| 1. Baseline audit | Baseline checked | PR #22 is open/unmerged; CI #1616 passed before this batch. Current batch CI is pending. |
| 2. 1,000-cell weakness review | In progress | The first cross-layer review found router-contract and output-validator coverage gaps. The 1,000-cell review is not complete and no completion percentage is claimed. |
| 3. Engine strengthening | In progress | Registered capability IDs are now represented in the output-validation contract, and previously missing registered capabilities have router input contracts. Numerical validation was aligned with stable Physics calculations. |
| 4. Teaching intelligence | Existing improvements reviewed | The complex-topic prerequisite ladder, worked-example, misconception, transfer and scope-control instructions are already in the lesson prompt. Independent subject-expert review and learner-outcome evidence remain outstanding. |
| 5. Voice and synchronization | Existing improvements reviewed | Bangladesh-locale voice selection, neutral prosody, language-aware math pronunciation, bounded audio and writing/voice synchronization are present. Human listening QA on target devices remains outstanding. |
| 6. Scientific libraries | Integration boundary audited | Existing adapters and optional manifests are documented. Render installs only base requirements; optional scientific/native packages are not installed by the current Render manifest. Runtime-specific validation and additional adapters remain outstanding. |
| 7. Verification and documentation | In progress | README and audit log were updated for this batch. CI for the latest source and documentation commits must finish before the batch can be marked verified. |

No new tests, topic fixtures, dummy engines or seeded learning data were added in this batch. Existing CI is the regression gate. The 1,000-cell audit, independent pedagogical review, perceptual voice QA and optional-worker runtime verification remain open work.

## Phase 8–14 execution batch: router and domain-output integrity (2026-12-18)

### Phase 8 — cross-engine contract audit

Reviewed the 25 subject-engine modules, shared 31-capability registration map, GlobalCore, AI router contracts, output validator, runtime library inventory and Render service manifest. The documented architecture remains 14 engines with subject-local deterministic capabilities and 11 engines sharing 31 bounded cross-discipline handlers. The execution matrix documents 55 deterministic capability calls across all 25 engines; this is not exhaustive input-boundary coverage and is not evidence of broad sector-wide expertise. A router-contract gap was identified for Statistics frequency tables and Pearson correlation, and the hypothesis-test schema did not expose the engine's actual contingency, equal_var and null_probability inputs.

### Phase 9 — independent result verification

EngineOutputValidator now independently recounts Statistics frequency-table rows and verifies Pearson's coefficient with Python's standard-library correlation implementation. The Geography validator now independently computes distance and initial bearing using the same stable 3D unit-vector cross/dot angle model as the engine, including undefined bearing at coincident and antipodal points. Statistics count metadata must be literal integers, not booleans that compare equal to integers in Python. These checks remain narrow and explicitly do not establish general scientific truth.

### Phase 10–11 — teaching and visual learning

The existing teaching prompt and visual output contracts were inspected. The current prompt already requires prerequisite decomposition, one difficult idea per step, worked reasoning, misconceptions and transfer. This batch did not claim learning-gain evidence or invent new visual capabilities. The subject execution matrix explicitly states that deterministic handler success does not measure generated explanation accuracy or learner learning gain.

### Phase 12 — voice

Existing language-aware Bangla/English TTS, Bangladesh-locale voice selection, neutral prosody, audio bounds and writing synchronization were reviewed. No voice change was made in this batch; real listening QA on Android/desktop/browser devices remains unverified.

### Phase 13 — libraries and Render boundary

The runtime library inventory and Render manifest were reviewed. The base Render build installs requirements.txt only; optional scientific/native groups are not installed by that manifest. Package discoverability is not adapter integration. No heavy package was moved into the public API dependency set and no unverified runtime readiness claim was made. GeographicLib, Cantera, RDKit and other native/optional adapters still need their intended worker-runtime checks.

### Phase 14 — verification and outstanding scope

The question router now rejects non-text student input and malformed model response field types instead of stringifying arbitrary JSON values. It now exposes the missing Statistics frequency/correlation contracts, uses the engine's actual hypothesis-test payload field names, and grounds common test/distribution/operation labels against natural student wording without accepting unmentioned numeric inputs. No new tests, dummy engines, fake benchmark results or seeded topic data were added. Existing CI is required to verify the latest commits. The full 1,000-cell review, target-device voice QA, learner-outcome evaluation and optional worker-runtime verification remain incomplete.

## Additional Phase 8–14 hardening batch (2026-12-18)

### Diagram specification boundary

The AI-generated diagram validator no longer converts arbitrary JSON values to strings or truncates fractional/boolean edge-step values into integers. Node identifiers, edge endpoints, icon/text fields and all narration fields now require their expected types. Narration IDs must be unique literal integers and must match the edge step IDs exactly; summary must be an object with 2–4 Bengali board lines and Bengali narration. Diagram topic, level and cache-toggle inputs are checked before cache-key generation. This reduces acceptance of malformed AI JSON; it does not independently prove that every diagram's scientific content is correct.

### Graph sampling boundary

The shared SymPy/NumPy graph builder now rejects non-text expressions, boolean/string axis values and non-integer or out-of-range sample counts. Sampling is bounded to 2–2,000 points and finite numeric axis values are required before expression parsing and vectorized evaluation. This closes an avoidable resource-exhaustion/coercion path in callers that use the shared graph builder directly.

### Global Core routing boundary

GlobalCore now validates subject, capability and payload types before normalizing aliases or instantiating a subject engine. Non-text subjects/capabilities and non-object payloads return structured invalid-input responses instead of being coerced through `str()`.

No new tests, dummy engines, topic banks or fake benchmark scores were added. Existing CI is the regression gate; target-device voice listening and real learner-outcome evidence remain outstanding.

### Diagram cache integrity

Cached diagram specifications are no longer trusted as prevalidated output. Cache reads are capped at 128 KiB and every decoded cache entry passes the same strict diagram schema validator as newly generated model output. Symlinked cache files are not followed, and cache writes use a temporary file followed by replacement. Cache failures degrade to fresh generation rather than returning unchecked cached structures. This is a local cache integrity boundary, not a substitute for factual review of generated diagrams.

## Further cross-discipline and output-boundary hardening (2026-12-18)

### Cross-discipline numerical stability and scaling

- Discounted cash-flow NPV now uses `math.fsum` across the initial outflow and discounted periods to reduce cancellation error when positive and negative cash flows differ greatly in magnitude.
- Chronology duplicate-date reporting now uses a single `Counter` pass after sorting rather than rescanning all events for every date. This makes duplicate detection linear in event count after ordering.

### Universal engine-output resource boundary

A weakness was found in the output validator: bounded structure validation was applied only to the generic fallback branch, so capabilities with custom checks (including graph lessons) could bypass the common payload limits. The validator now applies a shared recursive boundary before any capability-specific verification. It caps nesting, total nodes, aggregate text/key size, per-string size, collection lengths and integer bit length, and rejects non-finite floats and unsupported object types. Graph lesson steps also require bounded narration/text; optional x/y series must be matching numeric arrays of 2–2,000 finite non-boolean values. Domain-specific checks still run after the common structural gate.

These changes improve numeric reliability and payload/resource safety; they do not turn structurally accepted outputs into independently verified facts. No new tests, fixtures, dummy engines or fabricated benchmark scores were added. CI remains the regression gate.

### Independent verification coverage: Economics and Electronics

The validator previously checked only equilibrium price/quantity and the numeric elasticity coefficient. It now independently verifies the Economics engine's demand/supply quantities, demand choke price, consumer surplus, producer surplus and horizontal-supply null fields, as well as the elasticity classification. Its midpoint recomputation uses half-sums to avoid overflow in the sum of two large finite positive inputs. The Electronics Ohm's-law capability now receives independent recomputation of the missing voltage/current/resistance value and checks every returned electrical quantity. These checks reduce the gap between a successful engine return and an independently checked result; they do not validate the economic model assumptions or real-world market data.


### Market-equilibrium validator compatibility

The independent market-equilibrium validator now preserves the established minimal output contract (equilibrium price and quantity) while validating every extended field whenever it is present. This avoids rejecting older/minimal valid callers but still independently checks demand/supply quantities, choke price and surplus fields returned by the current Economics engine. A missing optional field is not treated as proof that the omitted metric was computed; the check record therefore describes equilibrium recomputation, not complete surplus verification. Existing CI is used; no tests were added.


### Biology output verification

The output validator now independently normalizes the submitted DNA sequence and recomputes IUPAC base counts, canonical-base GC percentage, ambiguity count, complement, reverse complement and RNA transcript. The check uses bounded ASCII input and the standard-library translation/counting operations, so a successful Biopython adapter response is not trusted solely because it returned `ok: true`. This verifies sequence transformations, not biological interpretation or organism-specific claims. No tests were added.


### Chemistry reaction-balance verification

The output validator now independently parses the submitted reactant/product formulas and verifies that the returned balanced species exactly match the submitted sides, all coefficients are positive integers, every element is conserved, and the coefficient set is reduced to its lowest whole-number ratio. This checks the deterministic stoichiometric result independently of whether ChemPy or the internal SymPy matrix solver produced it. It does not validate reaction feasibility, kinetics, thermodynamic favorability or reaction mechanism. No tests were added.


### Chemistry equilibrium and Physics unit-output validation (2026-12-19)

The output validator now checks successful Cantera TP-equilibrium responses against the submitted state: temperature must remain unchanged, pressure must match the submitted atmosphere value converted to pascals, all returned mole fractions must be finite and within [0, 1], and their sum must remain within 1e-6 of unity. The tool provenance must identify Cantera. This verifies TP-state and composition invariants only; it does not independently solve the equilibrium chemistry, validate reaction mechanisms, or prove thermodynamic correctness.

Physics unit-conversion responses now receive a separate input/output contract check: the submitted finite value and source unit must be echoed exactly, the converted result must be finite numeric data, and target-unit, dimensionality and Pint-version metadata must be non-empty and correctly typed. The validator does not independently recompute Pint's conversion factor or prove dimensional compatibility, so this capability remains marked for review rather than independently verified. No new tests were added; existing CI is the regression gate.


### Execution orchestration contract hardening (2026-12-19)

A direct-call audit found that the execution orchestrator trusted a truthy route flag and converted arbitrary route values to text with string coercion before dispatch. That meant malformed JSON/model output could be transformed into a subject, question or executable expression instead of being rejected at the orchestration boundary. The orchestrator now requires a literal successful boolean route, non-empty text subject/question, text-only optional expression fields and a text capability name. Selecting a subject capability now requires an object payload. Candidate calculations are dispatched only for non-empty text expressions, and success aggregation requires literal boolean success. The shared graph registry handler also rejects non-text or blank expressions rather than stringifying them. Public valid route fields and normal execution behavior remain unchanged. No new tests were added; existing CI is the regression gate.


### Capability registry output-contract enforcement (2026-12-19)

The capability registry already declared output field names for each registered handler, but successful execution checked only that the handler returned an object with a boolean ok field. The registry now also requires every declared output field to be present before reporting a successful execution. Failure responses remain free to use their existing error fields. This makes the registry's published capability contract enforceable for direct registry callers instead of treating output_fields as descriptive metadata only. It checks field presence, not the scientific correctness or detailed type/shape of every field; the downstream output validator remains responsible for its separate checks. No new tests were added.


### Subject capability manifest completeness (2026-12-19)

The lazy subject-engine manifest exposed capability IDs, state, version and description, but omitted each capability's required input fields. This made the runtime manifest insufficient for introspection and contract-aware tooling even though the engine already stored those fields. The manifest now includes required_fields and its return annotation reflects the mixed string/list value types. This is metadata exposure only; it does not create new capabilities or change execution requirements. No tests were added.


### Subject capability declaration normalization (2026-12-19)

CapabilitySpec required input fields now must be exact trimmed, non-empty strings no longer than 128 characters. The previous declaration check accepted padded field names, which could make manifest metadata and runtime payload lookup disagree with the intended field identifier. Duplicate detection and execution lookup now operate on normalized declarations. No public valid capability contract changes and no tests were added.


### Physics domain verification hardening (2026-12-19)

The Physics output validator now applies the same finite-number and supported-domain checks as the projectile, constant-acceleration kinematics, and work/energy handlers before independently recomputing results. Projectile verification now checks nonnegative launch speed and initial height, angle in [0°, 90°], positive gravity, and the reported gravity field in addition to the trajectory values. Kinematics verification rejects negative time and malformed/non-finite inputs, checks the zero-time average-velocity contract, and blocks recomputations outside the finite range. Work/energy verification rejects invalid mass, speed and displacement inputs, checks the reported work angle, and guards recomputed values against overflow. This prevents a direct validator caller from treating out-of-domain input/output pairs as verified merely because the arithmetic happens to match. No tests were added.


### Capability declaration error-contract correction (2026-12-19)

Existing CI exposed an error-classification regression in the required_fields hardening: non-text field names were being rejected as ValueError, while the established declaration contract and existing caller checks require TypeError for wrong types. The declaration validator now separates type validation from normalized-value validation: non-text names raise TypeError; empty, padded or overlong text names raise ValueError. This preserves strict normalization without changing the established type-error contract. No tests were added.


### Physics Pint conversion independent recomputation (2026-12-19)

Unit conversion is no longer only an echo/metadata check. The output validator now creates a fresh Pint UnitRegistry and recomputes the conversion directly from the original numeric value, source unit and target unit. It compares the converted magnitude, canonical target-unit string, dimensionality and Pint version with the engine response; malformed/incompatible units and mismatches are blocked. This is an independent execution of the conversion from the original inputs, but it uses the same Pint library as the producing engine, so it is not an independent scientific implementation or cross-library proof. Successful conversions can now receive ready_with_checks when all checks pass. No tests were added.


### Kinematics optional-output compatibility (2026-12-19)

The existing public validator contract permits callers to provide only final velocity and displacement for independent kinematics verification. The new domain checks initially treated average velocity as mandatory whenever time was nonzero, causing an existing CI regression. The validator now recomputes average velocity when the engine includes that optional field, and validates its null contract at zero time when present, without requiring older/minimal callers to add it. No tests were added.


### Chemistry output verification upgrade (2026-12-19)

Molecule analysis now independently reruns RDKit parsing from the original SMILES and checks canonical SMILES, molecular formula, average molar mass, atom count, bond count and RDKit provenance against the engine result. Cantera equilibrium validation now creates a fresh Solution for the submitted allowlisted mechanism, repeats TP equilibrium from the original temperature, pressure and composition, and compares the resulting temperature, pressure and retained species mole fractions. This upgrades both successful paths from structural/invariant checks to recomputed library results. The second execution uses the same scientific library as the producing adapter, so it is a reproducibility check, not an independent implementation or experimental validation. Chemistry dependencies remain in the optional chemistry worker requirements, not the base API requirements. No tests or dummy chemistry data were added.


The validator module description now accurately distinguishes structural safety from the selected deterministic domain recomputations already implemented. Cantera mole-fraction normalization uses `math.fsum` to reduce accumulation error across mechanism species. These are documentation/numerical-stability corrections to the Chemistry verification batch.


### SymPy calculus capability expansion (2026-12-19)

The Mathematics subject engine now exposes a real `symbolic_calculus` capability backed by SymPy. It supports bounded single-variable differentiation (including higher derivatives), indefinite integration, one-sided/two-sided limits, and Taylor-series expansion. Expressions are parsed through a restricted Python AST; arbitrary Python evaluation and SymPy string evaluation are not used. The parser limits expression length, AST size, symbolic operation count, exponent magnitude and requested order, and only permits the variable `x`, selected mathematical functions and constants. Unsupported or unevaluated integrals fail explicitly rather than being presented as solved.

The output validator reruns the same SymPy operation from the original input and checks the returned symbolic result and operation metadata. This is a deterministic reproducibility check using the same library, not a proof of every mathematical identity or a second independent computer algebra system. The capability is available through the Mathematics engine and the question-router contract; it does not imply that all university-level mathematics is covered. No new tests or fabricated examples were added.


The canonical `mathematics` subject label is now explicitly mapped to the Mathematics-specific teaching guidance that previously existed only under the legacy `math` key. This prevents advanced Mathematics lessons from silently falling back to the generic subject guide; the shared disciplinary-practice guidance remains active as well.

The Mathematics engine version is now `1.2.0` to reflect the added calculus capability; the existing polynomial-solving capability retains its own `1.1.0` contract version.


### SciPy numerical integration (2026-12-19)

The Mathematics `symbolic_calculus` capability now also supports bounded definite integrals through SciPy's adaptive QUADPACK `quad` routine. It uses the same restricted AST expression parser as the symbolic operations, requires finite numeric bounds within the configured limit, and reports the numerical value, estimated absolute error, evaluation count and SciPy version. The output validator independently reruns the quadrature from the original input and checks the returned value and error estimate. This is reproducibility using the same numerical method/library, not a rigorous proof of convergence or a certified interval bound. SciPy is already declared in the optional `science-core` worker requirements and is not added to the base API dependencies. No tests or fabricated data were added.


### SciPy first-order differential-equation solver (2026-12-19)

The Mathematics engine now exposes `numerical_ode` for scalar first-order initial-value problems `dy/dt = f(t,y)`. A restricted AST parser accepts only `t`, `y`, selected elementary functions/constants and bounded arithmetic; the expression is compiled with SymPy `lambdify` and integrated by SciPy `solve_ivp`. The API bounds the time span, initial value, solver family and output sample count, rejects non-finite trajectories, and returns solver method/version, tolerances and evaluation count. The output validator reruns the same SciPy solver from the original input and compares the sampled trajectory. This is same-solver reproducibility, not a proof of global existence, uniqueness, stiffness handling or numerical error bounds. The required NumPy/SciPy/SymPy packages already exist in the optional `science-core` worker set and remain absent from base API startup.


### Numerical ODE resource-budget hardening (2026-12-19)

The adaptive SciPy ODE solver now enforces a hard limit of 20,000 right-hand-side evaluations. This bounds pathological or extremely stiff inputs that could otherwise consume disproportionate worker time. Requests that exceed the limit stop with an explicit `ode_evaluation_budget_exceeded` result instead of returning a partial trajectory as a successful solution. The evaluation budget is included in the result contract and checked by the output validator during same-solver recomputation. This is a compute guard, not a guarantee that every stiff problem can be solved within the budget; users may need a better model, solver choice or worker-level isolation. No new tests, dummy data or mandatory dependencies were added.


### Exact Mathematics linear-algebra capability (2026-12-19)

The unified Mathematics engine now exposes `linear_algebra`, backed by SymPy exact matrix arithmetic. Supported operations are determinant, rank, inverse, eigenvalues with algebraic multiplicities, and solving a square linear system when it has a unique solution. Matrix dimensions are bounded to at most 6 by 6; entries and right-hand-side values must be finite numeric inputs within the configured magnitude limit. Singular inverse and non-unique/singular system cases fail explicitly. Matrix data is accepted as numeric arrays, not executable expression strings. The output validator recomputes the selected operation from the original input and compares the exact result and operation metadata. This is same-library reproducibility, not an independent algebra-system proof or a substitute for checking model assumptions. SymPy is already part of the optional `science-core` worker dependencies and is not added to base API startup. No tests, dummy matrices or hardcoded topic examples were added.


The question-router operation vocabulary also recognizes determinant, matrix rank, inverse, eigenvalues and solving simultaneous linear equations, so the structured capability can be selected from natural-language requests without introducing a topic-specific engine.

### Optional 3D scientific visualization stack (2026-12-19)

The optional `requirements-optional/visualization.txt` worker set now includes PyVista and meshio. PyVista provides a NumPy-friendly interface for VTK-backed surface/volume datasets, mesh filters and scientific 3D rendering; meshio provides interchange with common finite-element and simulation mesh formats. These packages are deliberately not part of the base FastAPI/Render API requirements. This is dependency declaration and architecture enablement, not a claim that MindLoom already has a complete PyVista renderer or browser 3D scene pipeline.

Deploy PyVista in an isolated visualization worker with bounded input file size, point/cell counts, memory, render time and output dimensions. For headless Linux rendering, validate the VTK/EGL runtime (including the system EGL/OpenGL libraries) in the actual deployment image. Return a browser-consumable artifact or scene representation; do not expose a server desktop window or accept arbitrary VTK/Python pipeline code from learners. Browser interactivity should be implemented with a supported web renderer such as vtk.js or Three.js, not assumed from a server-side PyVista plot.

Additional candidate libraries and their readiness are tracked in `docs/SCIENTIFIC_LIBRARY_ROADMAP.md`. Candidates are not installed merely because they appear in the roadmap; each needs a concrete engine use case, worker boundary, licence/dependency review and runtime evidence. No tests or fabricated data were added.

### Scientific library weight profiles (2026-12-19)

Visualization dependencies are split into explicit worker profiles:

- `requirements-optional/visualization-light.txt`: Matplotlib, Plotly, Altair, Seaborn, Schemdraw, meshio and trimesh. This avoids the VTK runtime.
- `requirements-optional/visualization-heavy.txt`: PyVista, which brings the native VTK visualization stack.
- `requirements-optional/visualization.txt`: aggregate profile including both groups.
- `requirements-optional/data-analytics.txt`: now also includes optional Dask Array and Zarr for chunked/out-of-core datasets.

The terms lightweight/heavyweight describe deployment footprint, not educational quality. All remain optional worker dependencies; do not install the aggregate visualization or scientific worker sets in the base API. See `docs/SCIENTIFIC_LIBRARY_ROADMAP.md` for the subject-by-subject library tiers, candidates and integration gates.

### Production engine package and routing audit (2026-12-19)

The inspected `main` snapshot (`ae7e574858de61db92c6d32aa2a31455abb678a5`) already contains all 25 subject modules, `GlobalCore`, and `cross_discipline_capabilities.py`. The production `api/index.py` lesson route uses `QuestionRouter` → `TaskPlanner` → `ExecutionOrchestrator`; the orchestrator dispatches subject capabilities through `get_global_core().route()`. The inspected API does not call `get_lesson_engine()`.

Guest requests without an Authorization header remain allowed; a supplied Bearer token is validated with Supabase and invalid supplied credentials do not fall back to guest mode. Authenticated lesson persistence remains on the existing Supabase path. No API replacement or auth/schema change was made.

The audit branch adds a deployment guard: `GlobalCore.health()` checks discoverability of all 25 mapped engine modules plus the shared cross-discipline module without eagerly importing heavy scientific packages. `GET /api/health` reports `degraded` if any required module is missing. This checks packaged module presence, not complete capability execution. The audit branch also retains its earlier Supabase publishable-key environment fallback and distinct 401/403 handling. See `docs/PRODUCTION_ENGINE_ROUTING_AUDIT.md` for exact inspected blob SHAs and limitations.

The public `/api/health/libraries` inventory now reports each optional package's `light`, `medium`, `heavy` or `mixed` deployment tier and execution location. It includes discoverability checks for PyVista/VTK, meshio, trimesh, Dask and Zarr. Availability remains inventory-only and is not represented as engine integration.


### Durable assessment worker (2026-12-19)

Authenticated clients can submit `POST /api/jobs/assessment` and poll `GET /api/jobs/assessment/{job_id}`. Assessment generation runs on the dedicated `mindloom-assessments` RQ queue, shares the existing Redis worker process, revalidates that the lesson session belongs to the requesting student, and persists the validated question set before returning a finished job result. The original synchronous `POST /api/assessment/generate` remains supported. Configure Redis and run `python -m src.job_worker` as a separate worker process. Assessment jobs consume quota at enqueue time and currently have no idempotency-key replay or automatic retry policy; see `docs/SCALING_AND_CAPACITY.md`.


Queue observability is exposed through the aggregate job_queues field in GET /api/health: per-queue depth, started/failed counts, worker count and heartbeat staleness, without exposing student or job payload data. Failed jobs remain in RQ's failed registry for 24 hours; automatic retries and public requeue endpoints remain disabled until side-effect idempotency is stronger. See docs/SCALING_AND_CAPACITY.md.


Assessment enqueue now accepts the optional owner-scoped Idempotency-Key header. Same key + same session/skill returns the existing job without consuming quota again; key reuse with different input returns 409. The completed mapping is retained for 24 hours. Crash windows across Supabase quota consumption and Redis enqueue are still not transactional; see docs/SCALING_AND_CAPACITY.md.

Assessment idempotency also assigns a deterministic owner/key-derived RQ job ID, allowing retries to recover a job that was enqueued even if the Redis mapping write did not complete. Quota reservation and Redis enqueue still are not a cross-system transaction.

The shared worker uses RQ round-robin dequeue scheduling across lesson and assessment queues to avoid strict-priority starvation. Each worker still runs one job at a time; see docs/SCALING_AND_CAPACITY.md.

Lesson enqueue now mirrors assessment recovery: pending idempotency keys store the canonical payload fingerprint and use a deterministic owner/key-derived job ID, so a same-payload retry can recover an already-enqueued job after a mapping-write interruption. Different payloads are rejected while the reservation is pending.

### Astronomy scientific-library integration

The Astronomy engine uses Astropy on demand for static ICRS equatorial ↔
Galactic coordinate transformations through `celestial_coordinate_transform`.
Install `requirements-optional/astronomy.txt` only on the worker that runs this
capability. The same optional profile now includes Skyfield-backed TLE satellite
observation using user-supplied orbital elements; no ephemeris download is automatic.
See `docs/SCIENTIFIC_LIBRARY_ROADMAP.md`.


### Astronomy library integration

The Astronomy engine now has an optional Skyfield-backed
`tle_satellite_observation` capability for user-supplied TLE satellite
observations. It returns topocentric altitude, azimuth and range for a
timezone-aware timestamp and observer location. Install the isolated optional
profile with `pip install -r requirements-optional/astronomy.txt`; the base
API does not download ephemerides or install astronomy packages. TLE age and
source accuracy remain the caller's responsibility.


## Subject engines and scientific-library coverage

The 25-engine implementation and its verified-vs-planned library status are
tracked in [docs/ENGINE_QUALITY_AND_LIBRARY_INTEGRATION_AUDIT.md](docs/ENGINE_QUALITY_AND_LIBRARY_INTEGRATION_AUDIT.md#full-25-subject-engine-and-library-coverage-map-2026-12-19).
That matrix deliberately separates working adapters (for example SymPy,
SciPy, Pint, RDKit, ChemPy, Cantera, Biopython, GeographicLib, Astropy and
Skyfield) from optional packages that are only inventoried or planned. A
registered engine or discoverable package is not proof of complete subject
expertise or production integration.


### Additional subject-engine capabilities

The latest engine batch adds NetworkX-based project critical-path analysis
(Business & Management), statsmodels OLS regression (Statistics), Shapely
planar polygon topology validation (Geography), and music21 chord analysis
(Music). Each library is imported only when its named capability runs and is
already in its optional worker profile; none is required by the base API.
These are bounded specialist tools, not claims that every topic in those
subjects is fully covered. See the engine quality audit and scientific library
roadmap for assumptions, remaining gaps and validation limits.


### Biology and Electronics capability updates

Biology now supports bounded Biopython DNA translation with an explicit
reading frame and genetic-code table. Electronics now supports SciPy frequency
response analysis for an ideal first-order RC low-pass filter. Both
capabilities are exposed through the question router and bounded output
validator; assumptions and limitations are documented in the engine audit.


### Ephemeral subject-engine topic evaluation (2026-12-19)

The existing 190-prompt / 25-subject live benchmark now executes each registered subject engine domain_query capability with each topic prompt before generating the corresponding lesson. Its report separates engine-query execution, approved-evidence matches, shared-RAG status and lesson-generation results. Prompts are transient test inputs only: they are not ingested into engine knowledge, saved as lessons or registered as capabilities. This tests the current source-retrieval path, not every specialist calculator and not complete subject expertise. Automated structure scores are not factuality or learning-gain scores; the 16-dimension expert review remains unscored until humans review the generated lessons. Run manually with GROQ_API_KEY using python tests/subject_topic_benchmark.py --output subject-topic-benchmark.json.


### 1,000-prompt stress run results (GitHub Actions run #1799)

The CI retrieval/routing stress run completed all 1,000 prompts across all
25 engines: 1,000/1,000 routes executed successfully, with no route failures.
The test environment returned no approved evidence for all 1,000 prompts.
The capability inventory contained 122 declared capabilities: 50 shared
retrieval entries (two aliases per engine) and 72 specialist capabilities.
Bangla, English and Computer Science each declared one specialist capability.
This is a measurable coverage/evidence gap, not proof that production Supabase
contains no approved sources. The run did not generate live lessons; therefore
it does not establish factual or teaching quality. See the
[GitHub Actions run and JSON artifact](https://github.com/boni321th-cyber/MindLoom-user/actions/runs/50505485520).


### Bangla and English language analysis

Bangla adds Unicode NFC/whitespace normalization and script-aware text
diagnostics without pretending to correct spelling or morphology. English adds
a transparent Flesch Reading Ease estimate with heuristic syllable counting;
it is a rough prose-screening metric, not a grade diagnosis. Optional spaCy
model selection is restricted to canonical installed English model packages,
not arbitrary paths. See the engine quality audit for limitations.


### Python static-analysis coverage expansion

The non-executing Python AST review now also flags straightforward calls through
the `builtins` module for dynamic evaluation/compilation/import, plus common
filesystem deletion APIs (`os.remove/unlink/rmdir`, `shutil.rmtree` and
`pathlib.Path.unlink/rmdir`). Imported aliases are covered where the
existing conservative alias resolver can safely resolve them. These findings
are review indicators only: they do not establish malicious intent, perform
data-flow/path analysis, or replace sandboxing and filesystem permissions.


### Independent specialist-calculation validation

The output validator now recomputes selected deterministic capabilities from
their original inputs for Accounting & Finance (financial ratios, straight-line
depreciation and discounted cash flow), Engineering (axial-member response,
central-load simply supported beam and linear thermal expansion), History
(chronology ordering and duplicate dates), and Health & Sports Science
(session-RPE load). Timeline interval arithmetic is also checked independently.
Incorrect numeric fields or chronology output are blocked rather than released
as checked results. These are model-specific calculations with stated
assumptions, not professional financial, engineering, historical-source,
medical or training approval.


### Political and statistical result verification

The validator additionally recomputes D'Hondt seat allocation using exact integer
quotient comparisons (including the documented input-order tie break), voter
turnout percentages, population z-score standardization and the finite-sample
Gini coefficient from supplied inputs. These checks verify arithmetic and
allocation mechanics only; they do not validate election data, survey design,
population representativeness or policy interpretation.


### Additional psychology, finance, design and law output checks

The output validator now recomputes reverse-coded Likert item scores and
missing-response counts, Cronbach's alpha from the supplied response matrix
using sample variances, cash-conversion-cycle components, WCAG relative-
luminance contrast classifications, legal citation field completeness and
IRAC section/word-count structure. These checks validate the declared
mechanical calculations or supplied-field structure only. They do not
establish psychometric validity, legal authority or correctness, accessibility
of a complete interface, or financial performance.


### Sociology and design verification expansion

Sociology outputs now receive independent recomputation for categorical
cross-tabulation counts, sorted categories, row percentages, and Shannon
diversity from raw category counts. Arts & Design outputs receive independent
HSL hue-rotation and multi-color WCAG text-contrast verification. These
calculations remain descriptive/mechanical: cross-tabs do not establish
causation, diversity indices do not measure social fairness, and color
contrast alone does not certify a complete interface as accessible.


### Philosophy & Ethics verification

The validator now independently evaluates bounded propositional truth tables
and propositional argument validity over truth assignments, and verifies
argument-structure field integrity. This is formal truth-functional logic
only; it does not translate natural language, prove real-world premise truth,
cover predicate/modal logic, or establish soundness.


### Additional health and finance checks

Weekly training-load summaries are now checked against all seven daily inputs,
including population standard deviation, monotony and strain. Inventory
turnover and days-in-inventory are recomputed from supplied COGS and opening/
closing balances. These are descriptive monitoring/accounting calculations,
not medical advice or a standalone business-performance assessment.


### Astronomy and music calculation verification

Kepler orbital periods are independently recomputed from the supplied semi-major
axis and central mass using the same documented Newtonian two-body approximation
and fixed SI/IAU constants. MIDI note frequencies, note names and alternate
concert-A tuning are independently checked against equal temperament. This
does not verify TLE freshness, observational coordinates, or music21 chord
interpretations.


### Business management calculations

Break-even contribution, exact and rounded unit thresholds, and revenue at
whole-unit break-even are independently recomputed. Unit-economics CAC,
monthly contribution, simplified constant-churn LTV, LTV:CAC ratio and
payback are also checked, including zero-churn / zero-CAC edge cases.
These simplified metrics are not forecasts, valuations or investment advice.


### Astronomy coordinate-frame verification

Static ICRS/Galactic coordinate transformations are independently checked
against the standard fixed rotation matrix using vector angular separation,
including reverse transforms and identity transforms. This validates the
frame-rotation arithmetic only; it does not account for epoch, proper motion,
parallax, aberration or solar-system effects.


### Political science: Hamilton allocation verification

Largest-remainder (Hamilton) seat allocations are independently recomputed from
integer vote counts and seat totals, including exact quota remainders and
deterministic input-order tie breaking. Tampered allocations are rejected.
This arithmetic does not apply legal thresholds, district rules or
jurisdiction-specific electoral law.


#### Shared browser speech controller (2026-12-20)

- The teaching workspace now uses the shared `createLessonSpeechController` module instead of duplicating browser SpeechSynthesis setup inside the page.
- Bengali/English locale detection, preferred installed voice selection, safe speech-rate clamping, utterance lifecycle, pause/resume, cancellation filtering, and late-event protection are centralized in that module.
- Step completion is passed as a per-utterance callback, so the board scheduler still controls when the next teaching step begins.
- Added strict TypeScript declarations and module alias wiring while retaining the Node.js testable `.mjs` implementation.
- Added regression tests for rate bounds, step completion, and stale utterance callbacks. The existing pause/resume tests remain.
- CI/browser validation is still pending; source changes and unit-test definitions are not evidence that the production browser behaves correctly.

### Playback synchronization follow-up (2026-12-20)

- Pause now pauses the active browser speech utterance instead of canceling it, and Resume continues that same utterance.
- The board's character reveal pauses with narration and retains its current character position; it resets only when the lesson step changes.
- If narration finishes while the board is still writing, step advancement waits until writing is complete. Pausing during that final writing interval defers advancement until Resume.
- The delayed step-advance timer is cleaned up when a step is interrupted or the component effect is replaced.
- Changing the board writing speed during an active utterance no longer cancels and restarts that utterance. The new speed is applied to the next narration step.
- Validation is pending: this repository update has not yet been confirmed by a successful GitHub Actions run or browser/device playback test.

## Continuous bilingual Teaching Board (2026-12-20)

- Removed the separate Teaching Board toolbar and lesson-heading strip from the lesson presentation; the generated lesson body is rendered as one continuous, full-width board rather than stacked lesson cards or metadata panels.
- Kept the board's sequential reveal: only completed/current teaching steps appear, and the next step waits for the current narration and writing reveal to finish.
- Made the default delivery slower, added a very-slow option, and lowered the browser speech-rate floor so the selected slow pace affects both spoken delivery and board writing.
- Added Inter for English and Noto Sans Bengali with Hind Siliguri fallback for Bengali glyphs; equations retain a readable monospaced/numeric presentation.
- Strengthened the shared Bengali/English lesson prompt: each teaching step develops one connected idea, explains why before how, and uses patient, complete spoken sentences rather than rushed concept labels. This changes generation guidance, not the subject or topic catalogue.
- Validation status for this batch: pending fresh GitHub Actions run; no live device/browser visual or human voice-listening QA is claimed.

### Natural human-teacher delivery (2026-12-20)

The bilingual lesson-generation prompt now distinguishes teaching from reading aloud. Spoken narration must add meaning, reasoning, interpretation and connections beyond the concise board notes; it must not repeat the board line as a transcript. The teacher voice is learner-facing, calm, attentive and naturally conversational, with idiomatic Bangladeshi Bengali using the familiar "তুমি" form and clear spoken English. Warmth is expressed through patience and clarity rather than forced excitement, repeated fillers or exaggerated praise. The prompt also discourages asking a question in every step and requires meaningful thinking space at genuine checkpoints. Board entries are treated as a quiet visual thinking surface containing key ideas, formulas, evidence or intermediate working. Added prompt regression tests for both languages and board/narration separation. These tests validate prompt construction only; they do not establish generated lesson quality, voice naturalness or learning gains.


### Adaptive teaching from learner progress (2026-12-20)

Authenticated lesson generation now reads a bounded, same-student, same-subject summary from the existing `skill_mastery` and `error_patterns` tables. Only skills with at least two attempts and mastery below 65/100, demonstrated strengths with at least three attempts and mastery at or above 85/100, plus error patterns repeated at least twice, are eligible. A small JSON summary (maximum five signals per category) is passed to the lesson prompt as private adaptation metadata; it contains no account identifier or free-form personal notes. The prompt instructs the teacher to revisit relevant prerequisites gently, use demonstrated strengths as a bridge without skipping essential reasoning, avoid repeating already-mastered basics, and never label the learner or let history override the current question, requested level, or source constraints. Guests and students without qualifying history receive the normal lesson. If progress lookup is unavailable, lesson generation continues without personalization. Unit tests cover subject isolation, thresholds, invalid/non-finite values, output bounds and prompt safeguards. This is history-informed lesson adaptation, not yet a real-time mastery model or proof of improved learning outcomes.

### Dummy and fallback behavior audit (2026-12-20)

Removed the static, prewritten assessment coaching module because it did not actually adapt the lesson, board or narration to the learner's response. Assessment feedback now shows only the verified correctness result and the explanation stored with that real question. Removed the unused legacy `src/lesson_service.py`, the single-topic `src/engines/concepts.py` photosynthesis lesson, and the orphaned `src/engines/graph_topic.py` wrapper (which imported a missing legacy module). The generic AI diagram builder remains as reusable code and now owns its small step-formatting helper, rather than importing it from the deleted topic-specific concepts file; it is not yet wired into the current `/api/lesson` request path.

The AI engine now returns an empty, explicit failure payload when no provider-backed lesson can be generated; it no longer packages generic status messages as three lesson steps. The lesson API rejects `_model="fallback"` and any payload with a failure reason. A dedicated quality gate checks the actual lesson shape before it can be saved or shown. This is a fail-closed safeguard, not a claim that generated factual content is independently verified. No demo topic, fake learner history, or canned answer is substituted when generation fails.


## Assessment-driven reteaching

After an authenticated student submits an assessment answer, the quiz feedback now offers a direct reteaching action. It uses the actual submitted question, selected option and server-returned correctness/explanation to request a fresh lesson through the existing lesson API. A correct answer requests a deeper explanation and a new transfer example; an incorrect answer requests a gentler explanation from the foundations with a different analogy and worked example. The learner's selected option is treated as untrusted student content, not as instructions.

This flow does not invent mastery values, misconception labels, learner confidence or answer reasoning. It does not add a topic bank or a separate topic engine. The existing assessment endpoint remains the authority for correctness and the existing lesson generator creates the new board and narration. It is available only where the authenticated assessment workflow already exists. Browser/build and live-provider behavior must still be verified in CI and a real session before production rollout.


## Learner-controlled clarification and optional reflection (2026-12-20)

- Each fully revealed (or previously revealed) teaching-board passage offers an inline **“এই অংশটা বুঝিনি · আবার বুঝিয়ে দাও”** action. It opens the existing chat composer with that passage's spoken explanation and board notation as bounded context. The learner can edit the request before sending. The existing lesson endpoint generates the follow-up explanation; the prompt explicitly asks it to address the selected concept rather than replay the whole class.
- A learner may optionally open **নিজের ভাষায় বলি** and submit a short explanation for a supportive review. The request asks the teacher to identify correct reasoning and gently repair gaps, without assigning a score or grade. The learner can dismiss it without submitting.
- Assessment remains optional, but the **টেস্ট** action is available only after the current lesson status is `completed`. The API independently enforces the same completion gate and rejects early assessment generation. The quiz is generated from the completed lesson content; it is not a pre-lesson diagnostic and is never required to continue learning. Reflection remains learner-controlled.
- These are UI-level workflows using the existing authenticated/guest lesson path. No fabricated learner assessment, hidden score, or hardcoded topic example is added. The currently available board content is passed as context; the backend still generates the follow-up through the existing subject routing and teaching engine.

## Mandatory research-before-change policy

**No implementation work may begin until the relevant existing code, API contracts, data model, tests, dependencies, and current behavior have been inspected.** For changes involving browser APIs, AI providers, external libraries, scientific computation, privacy, security, or deployment, consult the authoritative upstream documentation and applicable standards before selecting an implementation. Record the findings, evidence, decisions, compatibility constraints, and unresolved risks in this README (or a linked document) before or alongside the code change. Then implement the smallest change that fits the existing architecture, add regression tests for real behavior and failure cases, and run the available checks. Never add placeholder engines, fake data, hardcoded teaching topics, simulated success, or tests that merely assert their own implementation. Clearly distinguish verified results from checks that could not be run. Do not merge or deploy without explicit approval.


### Voice-to-board synchronization research (2026-12-20)

The browser speech controller now forwards the Web Speech API utterance boundary position to the board player. The board uses that event as a progressive reveal cue while retaining its existing character-timer fallback, because boundary events are not guaranteed to be emitted uniformly by every speech engine. The active utterance ownership check prevents stale/canceled utterances from moving the current board. This follows the MDN Web Speech API guidance that utterances expose boundary events and that voice lists can load asynchronously via `voiceschanged`:
- [MDN: SpeechSynthesisUtterance events and properties](https://developer.mozilla.org/en-US/docs/Web/API/SpeechSynthesisUtterance)
- [MDN: SpeechSynthesis voiceschanged event](https://developer.mozilla.org/en-US/docs/Web/API/SpeechSynthesis/voiceschanged_event)
- [MDN: SpeechSynthesis getVoices()](https://developer.mozilla.org/en-US/docs/Web/API/SpeechSynthesis/getVoices)

The controller still sets the utterance language and prefers a matching installed voice; the browser/OS supplies the actual speech voice. Voice quality and Bengali voice availability vary by device and must be checked on target browsers with real listening tests. The repository does not bundle or claim a premium Bengali TTS voice.

## Zero-dummy implementation rule (2026-12-20)

This rule is mandatory for every future MindLoom change and overrides convenience or delivery-speed goals.

1. **No dummy code:** do not add placeholder engines, mock providers in production paths, canned lessons, hardcoded topic/chapter banks, fake learner progress, fabricated scores, simulated API success, decorative controls with no real action, or fallback content that pretends a real operation succeeded.
2. **No self-validating tests:** tests must exercise production functions or a real adapter contract and assert independently derived outcomes, invariants, failure behavior, and security boundaries. A test that only checks that a mocked function returns the value configured by that same test is not evidence of capability.
3. **Remove proven dead or misleading code:** when an audit proves that code is unused, unreachable, duplicate, broken, or falsely represents a capability, inspect imports, callers, tests, migrations, and runtime contracts first; then delete it and repair every dependent reference. Do not delete useful code merely because it is not currently called.
4. **Fail honestly:** if a provider, library, database, browser feature, or engine is unavailable, report the real unavailable/error state. Never silently substitute a canned answer or label an unverified operation as successful.
5. **Evidence before edits:** inspect the exact implementation, callers, data model, access policies, dependencies, test fixtures, and current runtime behavior. For external APIs and platform behavior, consult primary documentation. Record evidence, chosen design, rejected shortcuts, risks, and validation results in this README or a linked audit.
6. **Real validation only:** run the relevant tests/builds and inspect the resulting CI run for the exact commit. If a check cannot be run, mark it pending/unverified. Static source inspection is not a runtime test; mocked integration is not a live-provider test; a passing build is not proof of teaching quality.
7. **Delete dummy work:** if a review discovers that a change violates this rule, stop extending it. Determine its dependants, remove the misleading implementation safely, add regression coverage for the corrected behavior, and document the deletion. Do not preserve it just because it has already been committed.
8. **No false completion claims:** never describe a feature as complete, persistent, synchronized, adaptive, secure, scalable, or production-ready unless the corresponding behavior has been implemented and verified at the stated level.
9. **No merge or deployment** without the user's explicit approval.

### Conversation-history architecture audit (2026-12-20)

The current learner clarification flow is a one-shot lesson-generation request, not a persistent chat:

- `app/page.tsx` sends a selected passage and the learner's next question to `POST /api/lesson`. It clears the current lesson before the request and replaces it with the returned lesson.
- `api/index.py` defines `LessonRequest` with `question`, `subject`, and `level`; there is no conversation identifier, message-history field, or conversation-message endpoint.
- `_create_lesson()` persists authenticated generated lesson JSON to `learning_sessions.lesson_content`. The existing migrations add that lesson-content JSON column, but do not define a conversation or message-history table.
- Guest lessons are intentionally not associated with a student profile and are not persisted as learning sessions.
- The current UI does not retain a multi-turn transcript that is sent back to the model. Therefore it cannot guarantee continuity across multiple follow-up questions or reloads.

**Required implementation contract for the next conversation feature:** keep the original lesson/board available while clarification messages are exchanged; associate each conversation with its authenticated owner and original lesson session; persist ordered user/assistant messages with strict size limits; enforce owner checks and database RLS; treat learner messages and retrieved history as untrusted content; bound history sent to the provider; make guest behavior explicitly session-only unless a secure guest identity/persistence design is separately approved; and allow the learner to close the conversation, skip reflection/practice, return to the board, or start a new topic at any time. A new migration and API contract must be tested before the UI is represented as persistent chat.

No conversation-history implementation is claimed by this audit. The existing clarification feature remains a contextual one-shot reteaching request until the above contract is implemented and verified.

### Preserve the active board during lesson requests (2026-12-20)

The lesson composer no longer clears the active lesson before requesting a clarification or a new lesson. The current board remains visible and playback is stopped while the request is pending. The previous board is replaced, and its step/optional assessment state is reset, only after the API returns a usable lesson. If the request fails, the learner keeps the board they were studying and can retry without losing their place. This is a UI resilience fix; it does not add persistent conversation history or claim that the old and new explanations form a multi-turn chat. Browser interaction and production build validation remain pending for this commit.

## Persistent lesson-conversation backend (2026-12-20)

### Research and design evidence

- Supabase's current Row Level Security guide requires RLS on exposed tables and explicitly warns that grants and policies are separate controls. It recommends least-privilege grants, per-operation policies, and database policy tests: https://supabase.com/docs/guides/database/postgres/row-level-security
- Supabase's production checklist reiterates that tables exposed through the Data API need RLS and appropriate policies: https://supabase.com/docs/guides/security/production-checklist
- Existing MindLoom evidence: `learning_sessions` is already owner-scoped by `student_id`, generated lesson JSON is persisted in `lesson_content`, the API validates Supabase bearer tokens through `/auth/v1/user`, and `_sb_request` already supports server-only service credentials. The existing authenticated table policy grants did not include any conversation/message tables.

### Implemented backend contract

- Added `supabase/migrations/20261220100000_mindloom_lesson_conversations.sql` with `lesson_conversations` and `lesson_conversation_messages`, both linked to the authenticated owner and the original learning session.
- Both tables enable RLS. Anonymous access is revoked. Authenticated users can read their own rows and insert learner messages only. They cannot update/delete message history or forge assistant messages. Assistant turns are inserted server-side using the existing service credential path; that key is never sent to the browser.
- Composite foreign keys keep each message and reply inside the same conversation and owner scope. Database constraints bound message/context/lesson payload sizes. Client message IDs and reply IDs have unique indexes to support safe retry/replay handling.
- Added `POST /api/sessions/{session_id}/conversations`, `GET /api/conversations/{conversation_id}`, and `POST /api/conversations/{conversation_id}/messages`. Every route validates the bearer identity and filters both conversation/session IDs and owner ID. Guest users cannot call these persistent endpoints.
- A follow-up uses the original lesson content, selected passage context, and a bounded recent transcript (up to 12 messages / bounded prompt text) as data for the existing subject-engine lesson path. It does not create a second learning session for each assistant reply. Follow-up messages consume the existing authenticated lesson quota.
- User messages accept a client-generated UUID. Replaying the same ID with different content/context returns HTTP 409; an already-saved assistant reply is returned rather than generated again. If generation fails after the learner message was saved, retrying that same message ID can resume generation without inserting another learner message.
- Conversation retrieval is capped at the latest 30 messages. Provider output is saved as both readable assistant text and the structured lesson JSON used by the teaching board.

### Validation added and remaining

- Added `tests/test_lesson_conversation_api.py` for authentication boundaries, input limits, and owner-scoped lookup behavior. The owner-query tests mock only the PostgREST adapter; they do not claim to prove live database isolation.
- Added `supabase/tests/lesson_conversations_rls_test.sql` with pgTAP checks for table existence, RLS flags, grants, key policies, and required indexes. These are database metadata/policy-definition checks, not a substitute for cross-user live CRUD tests.
- Not yet verified in a live Supabase project: migration application, cross-user read/write denial, concurrent duplicate message submission, service-role assistant persistence, and end-to-end provider generation. Run `supabase test db` and authenticated integration tests against a disposable Supabase project before enabling the frontend flow.
- The frontend has not yet been switched to these endpoints. Until that integration and browser validation are complete, this is a backend capability under development, not a user-visible completed chat feature. Guest clarification remains non-persistent.

### Frontend connection and session recovery (2026-12-20)

- The teaching workspace now creates or resumes the authenticated conversation for the current saved lesson, posts clarification messages through the conversation API, and renders the learner/teacher transcript in the sidebar.
- The generated clarification remains available on the teaching board. A separate **মূল বোর্ডে ফিরুন** action restores the original lesson board without deleting the transcript. **নতুন বিষয়** closes the active chat view locally and lets the learner start another lesson; the stored conversation remains attached to the original session.
- The sidebar now lists recent saved lessons. Selecting one calls `GET /api/sessions/{session_id}`, restores the original board, and restores the latest saved assistant board plus conversation transcript when present. This makes persisted chats reachable again after a page reload for authenticated users.
- Own-language reflection and quiz-related reteaching use the same conversation when the current lesson is saved. Guest clarification still uses the one-shot lesson endpoint and is not persisted.
- A client-generated message UUID is retained across a failed retry of the same text/context. The UI clears private transcript state when the authentication identity changes.
- Follow-up board generation does not create a new `learning_sessions` row for every message; the conversation stays attached to the original lesson session. The existing lesson quota is consumed for each new learner message.
- The RLS migration uses a narrowly scoped `private.owns_lesson_session(uuid)` security-definer function with an empty `search_path` to verify cross-table ownership without relying on recursive RLS or a client-supplied owner ID. Client roles cannot insert assistant-role rows; the backend writes those rows using the server-only service credential after validating the authenticated owner.

**Still unverified:** Next.js build/type-check, browser/mobile interaction, live Supabase migration and pgTAP run, real two-user isolation, service-role assistant writes, provider response generation, retry races, and voice/board listening quality. The frontend and API changes are committed source changes, not a claim of production verification. No deployment or merge was performed.

### Reopen saved lessons and their conversations (2026-12-20)

- Added authenticated `GET /api/sessions/{session_id}`. It returns only an owner-scoped saved lesson, its session metadata, the associated conversation if present, and a bounded transcript.
- The workspace's recent-lessons list now opens saved lessons. If a conversation exists, the board restores the most recent assistant teaching board while keeping the original lesson available through the return-to-original-board action.
- Conversation history endpoints now request the newest 30 messages in descending database order and reverse them before returning, avoiding an oldest-30 truncation bug.
- The core GitHub Actions workflow now listens to pushes on `quality/**` branches and its FastAPI route smoke check includes the new conversation and lesson-restore endpoints. A run for the current commit has not yet appeared in GitHub Actions; no test/build result is claimed.

### Conversation creation and replay safeguards (2026-12-20)

- A database uniqueness constraint now permits only one persistent clarification thread per `(lesson_session_id, student_id)`. Conversation creation uses PostgREST conflict-ignore and reloads the existing thread, preventing ordinary duplicate clicks from creating parallel threads for the same lesson.
- User message IDs are unique per conversation; assistant replies have a unique `reply_to_message_id`. The API compares a replay's message text and selected context before treating it as the same request.
- The API restores only the latest 30 messages and sends at most 12 recent messages through a bounded prompt. This is a bounded context window, not unlimited memory.
- Concurrent provider-generation races for the same message have not yet been load-tested; database uniqueness prevents duplicate persisted replies, but it does not prove duplicate provider calls cannot occur under simultaneous requests.

### CI findings and invalid-test corrections (2026-12-20)

- The first CI attempt exposed a missing closing bracket in the lesson persistence guard. It was fixed; the next run's FastAPI import/route smoke check passed.
- The Next.js production build, TypeScript validation, and browser voice unit tests completed successfully on commit `68a5056298a511d57d6526e22138324e3731cd0b`.
- The Python suite executed 12,683 tests and reported three failures. Inspection showed all three were invalid/stale assertions rather than a regression in the changed conversation code: (1) a task-planner test expected a canned fallback lesson even though the current engine intentionally returns an explicit empty failure marker; (2) a learner-context test expected no confident skill despite a 90% mastery / 8-attempt row and a separate test already requiring confident skills to be recognized; (3) a Hamilton allocation test changed a seat count from 3 to 3, so its supposed tampering did not change the payload.
- Corrected those tests to assert the actual no-placeholder failure contract, the existing high-mastery threshold, and a genuinely incorrect seat count (4 instead of 3). The new conversation API tests themselves all passed in the same 12,683-test run.
- A fresh CI run for these corrected tests is pending. The pgTAP migration test still requires execution against a disposable Supabase database; CI does not yet provision that database. No production database migration has been applied.

### Conversation payload and retrieval bounds

- Clarification messages are limited to 3,000 characters at both the API and active-chat composer. Guest one-shot lesson requests retain their separate 6,000-character limit.
- The generation prompt retains a compact original lesson outline, the selected passage, bounded recent chat history, and the complete allowed current message. It stays within the existing 6,000-character lesson-question contract.
- Conversation history responses contain at most 30 recent messages and fetch the structured board JSON only for the latest assistant reply, avoiding repeated transfer of every historical board.
- The conversation message ordering index covers `(conversation_id, student_id, created_at, id)`. Redundant indexes duplicating the lesson-owner unique constraint or unused student-only scans were removed after reviewing the actual API query predicates.

### Verified CI result for persistent lesson conversations (2026-12-20)

For code commit `98849ad8cac5e7d892eabeb100f8a6d75e819004`:

- FastAPI entrypoint import and required conversation/session routes: passed.
- Python standard-library suite: **12,683 tests passed, 1 skipped** (`python -m unittest discover -s tests -v`).
- Browser lesson voice mapping tests: passed.
- Next.js production build and TypeScript validation: passed.
- Optional 1,000-prompt topic benchmark: skipped by workflow configuration; no benchmark result is claimed for this run.
- Supabase pgTAP test and real two-account RLS checks: not run; migration remains unapplied to production.

The first CI attempt caught a Python syntax error and a later run exposed three stale/invalid tests. Those were corrected based on the actual failure contract and independently checked behavior; the successful run above is the evidence for the current code commit. This CI result does not verify a live Supabase deployment, live Groq generation, mobile browser interaction, or human voice/teaching quality.

## Supabase schema reproducibility audit (2026-12-20)

A repository inspection found that the lesson-conversation RLS test is **not yet runnable from a clean checkout**. This is a reproducibility blocker, not a passing database test.

Evidence from the tracked Supabase files:

- The repository has `supabase/migrations/` and `supabase/tests/`, but no tracked `supabase/config.toml` or `supabase/config.jsonc`.
- The earliest tracked migration, `20261216041131_mindloom_rls_access_hardening.sql`, grants privileges and creates policies on pre-existing tables including `public.learning_sessions`; it does not create the baseline schema. Its header says it was applied to a hosted Supabase project on 2026-12-16.
- The subsequent session and lesson-content migrations alter `public.learning_sessions`; they also do not create that table or the rest of its source schema.
- `supabase/tests/lesson_conversations_rls_test.sql` currently checks catalog metadata, grants, policies, indexes and constraints. It does not yet exercise two authenticated identities against seeded rows, so it is not proof of cross-student row isolation.

The official Supabase CLI workflow requires a local project configuration and a complete ordered migration set before `supabase start` / `supabase db reset`; `supabase test db` then runs pgTAP against that local database. References: [CLI setup](https://supabase.com/docs/guides/local-development/cli/getting-started), [database reset](https://supabase.com/docs/reference/cli/supabase-db-reset), and [database tests](https://supabase.com/docs/reference/cli/supabase-postgres-config-update).

**Decision:** no fake `learning_sessions` baseline, placeholder seed users, or inert CI job was added. Do not run a reset against the linked/production project. Before database integration tests can be made authoritative, the actual hosted schema (including table definitions, constraints, triggers, grants, RLS policies and required auth setup) must be captured into a reviewed baseline migration, then the local stack can be recreated and two-user isolation tests can run against disposable data. The current conversation migration remains unapplied to production; its database security is not yet integration-verified.

## Atomic lesson-chat quota submission (2026-12-20)

A code review found a race in the original two-request sequence: two simultaneous retries with the same client message ID could both observe no row and both debit the Free Tier quota before one insert won the unique constraint.

The new migration `20261220110000_atomic_lesson_conversation_submission.sql` adds `public.submit_lesson_conversation_message(...)`:

- Verifies the caller using `auth.uid()` and checks ownership of the target conversation inside the database.
- Acquires a transaction-scoped advisory lock keyed by conversation ID and client message ID, so simultaneous retries serialize.
- Returns the existing row for an exact replay, and returns a conflict for reuse of the same ID with different text/context.
- Consumes the existing UTC lesson quota and inserts the learner message in the same PostgreSQL transaction. If the insert fails, the quota debit rolls back with it.
- Returns a quota-denied result without inserting a message when the account has reached its limit.
- Revokes execution from `PUBLIC` and `anon`; grants the RPC only to `authenticated`. The function pins an empty search path and schema-qualifies referenced objects.

The API now calls this single RPC rather than performing a separate quota request and learner-message insert. Added unit tests cover RPC payload construction, replay handling, quota-denied handling and conflicting reuse of a message ID. The pgTAP metadata test now also checks the RPC's security attributes, grants and presence of transaction serialization/quota logic.

**Unverified database behavior:** the migration and pgTAP test have not been executed against PostgreSQL/Supabase because the repository still lacks a reproducible baseline schema and local Supabase configuration (see the preceding schema audit). Unit tests mock the RPC response; they do not prove PostgreSQL compilation, lock behavior, transaction rollback or RLS isolation.

**Remaining concurrency limit:** this change prevents duplicate quota debits and duplicate learner-message inserts for a retried client ID. It does not yet claim exactly-once AI generation: two requests can still both pass the post-insert assistant-reply check before either provider response is stored. A separate durable generation-claim/lease protocol is needed before claiming duplicate provider calls are prevented. No live provider or load test was run.

### Follow-up CI correction (2026-12-20)

The first CI run after the atomic-RPC test addition failed because two tests still called `_submit_lesson_conversation_message` with the previous four-argument signature. Both test calls were corrected to the current three-argument helper contract. The subsequent GitHub Actions run `50647045459` completed successfully: unit tests and the Next.js production build passed. The optional topic benchmark remained skipped. This validates the Python/frontend changes only; it does not execute the PostgreSQL migration or establish database-level concurrency guarantees.


## Fenced lesson-generation leases (2026-12-20)

A follow-up concurrency review found that an idempotent learner-message insert alone does not serialize the AI generation that follows it. The API previously checked for an assistant reply and then called the provider; two concurrent requests could both pass that check.

### Database protocol

Migration `20261220120000_lesson_generation_leases.sql` adds the private `lesson_generation_claims` table and owner-checked RPCs:

- `claim_lesson_conversation_generation`: serializes claims by learner-message ID with a transaction-scoped advisory lock. A new or expired claim receives a random fencing token and a 180-second lease; a live claim returns `busy`; a completed claim returns `completed`.
- `renew_lesson_conversation_generation`: extends only the still-live claim with the exact current token. It cannot revive an expired or superseded claim.
- `complete_lesson_conversation_generation`: verifies owner, current token and unexpired lease, then inserts the assistant text plus structured board and marks the claim completed in the same transaction. A stale worker receives `stale_claim` and cannot persist its response.
- `release_lesson_conversation_generation`: expires only the caller's own active claim after a failed attempt; the next retry can acquire a new token.

The claim table has RLS enabled and no direct client table privileges. The four RPCs use `SECURITY DEFINER`, an empty pinned search path, explicit object qualification, and authenticated-only execute grants. The assistant reply is no longer written through a separate PostgREST insert; its persistence and claim completion are atomic.

### API and browser behavior

- The API returns a processing status rather than starting a second provider call when another request owns the live lease.
- An async heartbeat renews the 180-second lease every 30 seconds while the lesson engine selects/falls back between models. Each lesson provider attempt has a 120-second request timeout.
- On provider/validation/storage failure, the API attempts to release the matching claim. If the process disappears, the lease naturally expires and a later retry can take over.
- The browser retries the exact same message ID and payload while processing, so retries do not debit quota again or create another learner-message row. The UI waits up to 10 minutes before asking the learner to retry.
- Added unit tests cover claim acquisition, busy responses, fenced completion, stale-worker rejection, renewal, release, and the API's no-provider-call path when another worker owns the lease.
- The pgTAP metadata/security suite now has 31 planned assertions for the lease table, RLS/privileges, function grants, pinned security-definer functions, advisory locking, fencing and renewal.

### Validation boundaries

The latest completed CI run before this change passed the Python suite and Next.js production build. A new CI run is required for this lease implementation. The new Python tests mock PostgREST RPC responses; they do not execute the SQL functions. The migration and pgTAP suite remain unexecuted against PostgreSQL because the repository still lacks a complete reproducible baseline schema and local Supabase configuration (see the schema reproducibility audit above).

This is a **database-backed single-active-lease protocol**, not a guarantee that the external provider receives exactly one HTTP request under every network partition or provider retry scenario. A worker whose lease is lost cannot commit a stale reply, but a provider request already in flight may continue after the database becomes unreachable. The lesson engine may also try more than one configured model sequentially within the same valid claim. No live-provider or distributed load test is claimed.


## Shared API rate limits and assessment reuse (ported from latest main, 2026-12-20)

The feature branch was found to be five commits behind `main`. Before treating the conversation work as merge-ready, the newer main-branch API protection was reviewed and ported into this branch rather than allowing the older API implementation to replace it.

- Added `src/api_rate_limit.py` for bounded configurable limits, trusted-proxy IP normalization, and bucket identifiers.
- Added `supabase/migrations/20261220000000_mindloom_api_rate_limits.sql`: fixed-window counters are stored in Supabase and updated atomically with one upsert, so counters are shared across serverless instances. The table is RLS-enabled, inaccessible to anon/authenticated clients, and writable only by `service_role`; its RPC is executable only by that role.
- The public lesson endpoint now applies per-minute and per-day limits before guest quota or lesson generation. Authenticated requests use the verified user ID; guest requests use a SHA-256 hash of the trusted client IP, not the raw address.
- The assessment generator reuses unsubmitted, unexpired questions for the same owner/session/skill before charging quota or calling the AI provider. New generation uses an account cooldown and daily limit. Reuse does not debit the assessment quota and does not select answer keys.
- Default mode is `enforce` (fail closed if the shared counter store is unavailable). `fail_open` and `off` are explicit operational overrides. Configure `MINDLOOM_TRUSTED_PROXY_HOPS` to match the actual hosting proxy chain; use `0` when no trusted proxy is present.
- Added regression tests for guest and authenticated buckets, spoofed X-Forwarded-For handling, fail-closed behavior, and assessment-question reuse. Existing guest/student access tests now mock the rate-limit gate explicitly.

**Deployment prerequisite:** apply the rate-limit migration before enabling the default `enforce` mode in a live environment. The feature branch's Supabase migration set is still not independently reproducible from a clean checkout, and no live database migration was applied as part of this work.


## Incremental lesson generation, board writing and voice (2026-12-20)

### Root cause

The previous `POST /api/lesson` path waited for `AIEngine.generate_lesson()` to return the complete JSON lesson before the browser could begin playback. The board player then revealed those already-generated steps. That was progressive *playback*, not progressive *generation*.

### Implemented path

- Added `POST /api/lesson/stream` using Server-Sent Events (SSE). The existing JSON endpoint remains available for backward compatibility.
- The Groq chat-completion request now uses its supported `stream=True` mode and JSON-object output. A streaming parser identifies each complete JSON step object as soon as the provider emits it; it does not split partial sentences or expose malformed JSON fragments.
- Each step passes the same field normalization and optional source-note verification as the complete lesson before it is sent to the browser.
- The API emits `meta`, then one `step` event per validated step, and finally `done` with lesson/session metadata. The full validated lesson is persisted once after generation completes; the final event does not resend the complete step array.
- The provider concurrency lease is held for the entire streamed response, not merely until the HTTP stream object is created. Provider-reported usage is recorded from the final usage chunk.
- The Next.js lesson player consumes the stream. It starts after the first complete step arrives, writes only the active step progressively, and speaks that same step through the lesson speech controller. It waits at the end of an available step if the next step has not arrived yet, then resumes when the next validated step is received. It stops after the final step.
- If the browser disconnects, the stream stops accepting/persisting further generated steps when the worker reaches its next step boundary. Already completed provider work cannot be forcibly recalled.

### Validation and limitations

- Added tests for JSON step parsing across arbitrary token boundaries, braces/quotes inside narration strings, step delivery before the provider stream finishes, no fallback duplication after a visible step, SSE event ordering, and provider-capacity/usage accounting.
- CI must still run against this commit. These tests use controlled mock provider chunks; they do not claim a live Groq request or real-device audio test.
- This changes the initial lesson-generation route. Saved conversation follow-up replies still use the existing complete-response endpoint and have not yet been converted to incremental SSE delivery.
- The provider generates one structured JSON stream; the application releases complete validated teaching steps progressively. It does not generate a new model request for every step, which avoids multiplying provider calls and quota consumption.


### CI result for incremental generation

Workflow run [#1976](https://github.com/boni321th-cyber/MindLoom-user/actions/runs/50649277265), on code commit `542ee422fc7d`, completed successfully:

- Python unit tests: **12,712 passed, 1 skipped**.
- Incremental parser, SSE event ordering, provider-lease and stream-failure tests passed.
- Browser voice mapping tests passed.
- Next.js production build passed.
- The 1,000 ephemeral subject-engine prompt benchmark passed.
- The optional live-provider lesson benchmark was skipped; no live Groq generation or human listening test is claimed.

A playback review also removed the streamed-step count from the speech effect's restart dependencies. The active voice now continues uninterrupted as later steps arrive; the current step/stream state is read through refs, and the waiting/advance effect handles the next step.

## Voice-led board writing synchronization (2026-12-20)

The lesson player now uses the browser speech utterance's word-boundary events as the primary writing clock while narration is active:

- Board narration text advances through the word currently being spoken, using the browser-reported character index and length. When a browser omits the word length, the player safely reveals through the next whitespace boundary.
- A separate character timer no longer races ahead while speech is active. This prevents the board from completing its narration text before the teacher has spoken it.
- After the utterance ends, any remaining board text and the associated formula are revealed gradually before the player advances to the next teaching step.
- Pause/resume continues to control the same active utterance; the writing fallback pauses with playback and resumes from its current character position.
- Browsers without Speech Synthesis retain the existing timed writing fallback.

The helper `spokenTextProgress` clamps progress to the utterance, never moves backwards, and has unit coverage for Bengali and English boundary metadata, omitted character lengths, invalid positions, and missing events.

This improves synchronization within each validated lesson step. It does not yet provide phoneme-perfect timing, guarantee identical voices across browsers/devices, or convert saved conversation follow-up generation to incremental SSE. Browser word-boundary support and available Bengali voices remain platform-dependent; real-device listening QA is still required.


## Neural Bengali narration, captions and playback controls (2026-12-20)

- The initial lesson SSE route now attaches audio from the existing Edge TTS VoiceEngine to each validated step. Bengali uses the configured bn-BD-NabanitaNeural voice by default; English uses en-US-AriaNeural. The existing allow-list still constrains voice overrides.
- The browser prefers the returned MP3 audio and falls back to its native Speech Synthesis voice if the audio provider is unavailable or playback fails. The MP3 is carried with the individual SSE step; this avoids introducing a separate audio storage service or public audio URL.
- During MP3 playback, board caption progress is estimated from audio duration and elapsed playback time. Browser Speech Synthesis continues to use its native word-boundary events. The two timing modes are not phoneme-aligned.
- Added a board Caption On/Off control. Turning captions off hides spoken narration text while preserving formulas and board content. Removed the underlined “এই অংশটা বুঝিনি · আবার বুঝিয়ে দাও” prompt from the board.
- Playback speed now uses a direct, bounded rate (0.8×–1.1×) instead of the previous inverted mapping that made the normal setting substantially slower than normal. The selected rate also applies to active MP3 playback.
- edge-tts is included in the API runtime dependencies; the heavier Whisper/audio-worker stack remains optional and is not installed for this feature.
- Regression coverage checks audio-first selection, pause/resume, progress callbacks, and the SSE audio payload. CI does not prove live Edge TTS availability, naturalness, or pronunciation quality on every device; listening QA is still required.

 
## Follow-up lesson narration parity (2026-12-20)

- Authenticated conversation follow-up lessons now receive the same Edge TTS neural audio as the initial streamed lesson before they are returned to the teaching board. The existing client already uses the shared audio-first speech controller for every lesson step.
- Audio is attached only to the API response; the saved assistant message and lesson JSON remain text/board data, avoiding MP3 base64 payload growth in persistent conversation storage. Idempotent replays regenerate narration through the existing content-addressed voice cache.
- TTS preparation runs in the thread pool so synchronous provider/cache work does not block the FastAPI event loop. If neural audio is unavailable, the existing browser speech fallback remains available.
- Added a regression test for transient audio attachment and immutability of the saved lesson. This does not measure Bengali pronunciation quality; real-device listening QA is still required.

 
## Bengali mathematical speech normalization (2026-12-20)

- Research confirmed that the current Microsoft voice table lists Bangla (Bangladesh) neural voices but marks the locale as unsupported for TTS custom lexicon/phoneme targets. The edge-tts project also documents that custom SSML is not supported. We therefore do not pretend phoneme markup can fix the Bangladesh voice.
- Added a conservative, Bengali-only math speech normalizer inside VoiceEngine. It verbalizes common notation (inverse trigonometric functions, square roots, powers, variables, arithmetic and comparison symbols, and Bengali digits) only when the narration contains clear mathematical notation. Plain prose and English narration retain their existing text path.
- Normalization applies only to the text sent to TTS. The original lesson speech/caption and board formula are not mutated. The audio cache identity is versioned so old, differently normalized audio is not reused.
- Added regression tests for algebra, inverse trigonometry/radicals, plain Bengali prose preservation, and English isolation.
- Research also reviewed Kingfisher/BanglaTextNorm (2026). It uses a Groq/LLM-dependent pipeline and is licensed CC BY-NC 4.0, so it is not copied or installed in this commercial-capable product. It remains a research reference, not a runtime dependency.
- This is notation verbalization, not a claim of perfect Bengali phoneme-level pronunciation. Human listening evaluation remains necessary before expanding the lexicon.
- Research references: [Microsoft Speech language/voice support](https://learn.microsoft.com/en-us/azure/ai-services/Speech-Service/language-support), [Microsoft SSML pronunciation guidance](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/speech-synthesis-markup-pronunciation), and [edge-tts SSML limitation](https://github.com/rany2/edge-tts#custom-ssml). [Kingfisher/BanglaTextNorm](https://github.com/Rajan-sust/BanglaTextNorm) was reviewed but not adopted because its published CC BY-NC 4.0 license is incompatible with unrestricted commercial use and its documented pipeline requires Groq inference.


## Shared lesson and board quality contract (2026-12-20)

Research basis: multimedia-learning guidance emphasizes coherent, concise visuals,
avoiding unnecessary duplicated on-screen text, and presenting narration with
its corresponding visual at the same time. The Education Endowment Foundation's
feedback evidence also emphasizes actionable, task-focused feedback rather than
generic praise. These principles inform the product contract; they do not by
themselves prove that a particular generated lesson is factually correct or
improves learning.

The shared lesson normalizer and API quality gate now reject a teaching step
when its board content is missing or whitespace-only. The normalizer also rejects
the complete lesson when any narration/board pair is malformed instead of silently
dropping that step and allowing the remaining steps to pass. Board content is limited
to four non-empty lines, with at most 240 characters per line, matching the
existing prompt's four-short-line instruction. Graph steps must include both a
validated expression and a visible caption. The same contract applies across
all subject contexts because they share the lesson generator and API gate.

This is a structural quality check, not a factuality score, pedagogical review,
or measured learning-gain result. It deliberately does not require board text
to duplicate narration: the spoken explanation and board should complement
one another. Regression coverage includes empty/missing content, line-count
and line-length boundaries, graph captions, and the AI normalizer path.

Research:
- Cambridge Handbook of Multimedia Learning, coherence/signaling/redundancy/
  spatial and temporal contiguity principles:
  https://www.cambridge.org/core/books/abs/cambridge-handbook-of-multimedia-learning/principles-for-reducing-extraneous-processing-in-multimedia-learning/F29A19FCD34C542806F736E0661C05F5
- National Academies, *How People Learn II*, Mayer's multimedia learning
  principles: https://www.nationalacademies.org/read/24783/chapter/10
- Education Endowment Foundation, Feedback evidence summary:
  https://educationendowmentfoundation.org.uk/education-evidence/teaching-learning-toolkit/Feedback


## Assessment grading and feedback reliability (2026-12-20)

A focused audit of `POST /api/assessment/submit` found that the server first committed the graded attempt, mastery score, error-pattern update, recommendation update, and question submission through the database function `record_assessment_result`, then wrote a separate `activity_events` analytics record. If that second, non-essential write failed, the API returned an error even though grading was already committed. A learner retry then encountered the already-submitted guard, making a successful grade appear to have failed.

The submit path now treats activity analytics as best-effort after the authoritative grading transaction. A successful grade and its explanation/mastery feedback are still returned if analytics logging is temporarily unavailable; the response exposes `activity_recorded: false` in that case. The grading transaction remains authoritative and unchanged.

Regression coverage: `tests/test_assessment_submission_feedback.py` simulates a successful grading RPC followed by an analytics outage and verifies that the learner still receives the saved result, explanation, and mastery score.

Scope and limitation: this change does not claim to improve generated question correctness or prove learning gains. Question-generation quality, misconception-specific feedback, and frontend assessment presentation remain separate audit areas.


## Independent subject-domain invariants and audio-board regression (2026-12-20)

The new `tests/test_independent_domain_invariants.py` checks deterministic engine outputs against independent mathematical/domain relationships without adding preset production topics or seeded subject facts:

- Biology: reverse-complement involution and base-count/sequence-length conservation across IUPAC ambiguity symbols.
- Chemistry: ethane combustion stoichiometry checked against a separate test-side atom ledger for C, H and O, including lowest-integer coefficient normalization.
- Economics: demand and supply quantities independently evaluated at the reported equilibrium; midpoint arc elasticity is invariant when the initial/final observations are reversed.
- Geography: great-circle distance symmetry and invariance under a common longitude rotation.
- Physics: constant-acceleration time-composition property (one interval equals two consecutive intervals).
- Electronics: solved Ohm's-law values satisfy the independent voltage-current-resistance identity.
- Astronomy: Kepler period scales as the semi-major axis to the 3/2 power and central mass to the -1/2 power.

The web voice test command now runs both the existing SpeechSynthesis tests and new audio-element tests for MP3 caption progress, completion, pause/resume, rate changes and stop behavior.

### Verification boundary

These are deterministic property tests of selected computational capabilities, not full factual validation of all capabilities in all 25 subject engines. Optional scientific paths that require native libraries or external ephemeris/TLE data remain separately gated. CI's Next.js production build checks frontend compilation and packaging; the repository does not currently include Playwright or another real-browser automation runtime, so no actual Chromium/Firefox/WebKit rendering, mobile viewport, device audio, or human Bengali listening test is claimed. Such browser/device checks must be reported separately from unit tests and build results.


### Electronics capability-contract defect found by the independent suite

The first CI execution exposed a real execution-path mismatch: `ohms_law` correctly calculates one missing value from the other two inside its handler, but its declared `required_fields` listed all three values. The shared engine rejected the request before the handler could run. The capability declaration now leaves the field list empty and delegates the exact-two-values rule to the existing handler validation. The independent Ohm's-law identity test exercises the public engine path, so it will catch this regression. The first failing CI run is retained as evidence; only a subsequent successful run can validate the correction.


## Independent subject oracles and real-browser lesson verification (2026-12-20)

### Additional independent domain properties

Expanded tests/test_independent_domain_invariants.py beyond the first Biology/Chemistry/Economics/Geography/Physics/Electronics/Astronomy batch. Additional checks independently verify:

- Accounting & Finance: annual and monthly straight-line depreciation conserve the depreciable amount across the asset life.
- Arts & Design: WCAG contrast symmetry, identical-colour ratio and the black/white 21:1 reference.
- Business & Management: NPV and each discounted period cash flow against an independently calculated present-value sum.
- Engineering: simply supported central-load reaction balance, bending-moment formula, linear load/deflection scaling, and thermal-expansion linearity.
- History: elapsed versus inclusive calendar-day arithmetic across a leap-year boundary.
- Law: citation field completeness rejects a record with no citation identifier, without asserting legal validity.
- Political Science: D'Hondt and Hamilton seat allocations conserve the specified total seats.
- Psychology: population z-scores have zero mean and unit population variance, and remain invariant under positive affine transformation.
- Sociology & Anthropology: uniform Shannon entropy/effective category count, zero-entropy concentration, known Gini value and scale invariance.
- ICT: base-conversion round trip preserves the exact integer.
- Music: a 12-semitone MIDI interval doubles frequency and preserves octave note names.

These tests call the public subject-engine capability path and compare results to separate formulas/known mathematical properties. They do not seed production topics or prove source-grounded factual knowledge.

### Production browser and narration synchronization

The production frontend is the root Next.js app under app/, not the legacy web/src/app copy. The production app already subscribes to speech-controller onBoundary events and uses spokenTextProgress to reveal the spoken text and formula on the teaching board. The first Playwright attempt targeted the legacy web/ copy, so those tests and the unnecessary legacy UI edits were removed. No duplicate caption implementation was retained.

Playwright Chromium tests now target the root production app through e2e/production-lesson.spec.ts:
- empty initial board and SSE-streamed lesson rendering;
- narrow 360px mobile viewport with no horizontal document overflow;
- browser SpeechSynthesis boundary events advancing the production board text;
- audio-element timeupdate events advancing the same visible writing position.

CI installs Chromium and runs npm run test:e2e before the Next.js production build. Browser tests stub the speech/audio provider boundary while running the actual production React app in Chromium. This validates browser event wiring, rendering and responsive layout, not the availability or naturalness of a physical device's Bengali voice. Human listening, real provider MP3 playback, tablet/phone hardware and broader cross-browser coverage remain separate QA.


### CI fixture correction

The first run of the expanded invariant module reported 12 NameError failures because the new subject classes had not been imported into the test module. This was a test-module wiring error, not a domain-engine failure. The missing imports were added; subsequent CI run 50656953443 executed 12,760 Python tests successfully (one optional native Cantera test skipped).


### Further subject coverage and TypeScript contract

Additional independent checks now cover Health & Sports Science weekly-load arithmetic, Philosophy's propositional tautology classification, Bangla Unicode-normalization idempotence/token preservation, English Flesch calculation for a controlled monosyllabic reference sentence, and Computer Science static-AST function counts. The Python static-analysis test submits source containing a runtime exception statement and verifies analysis returns without executing the source.

The production root app's existing TypeScript declaration explicitly describes the spoken-progress helper and optional MP3 lesson fields, keeping the browser caption feature aligned with the controller's module contract.


### Latest cross-domain and production-browser CI verification (2026-12-20)

GitHub Actions run [50656953443](https://github.com/boni321th-cyber/MindLoom-user/actions/runs/50656953443) passed on application/test commit 8d741af0d9ffe6afacc2fda74af2b7d9014ea664:

- **12,760 Python tests passed; 1 optional native Cantera test skipped.**
- FastAPI entrypoint and required-route checks passed.
- The 1,000 ephemeral subject-engine prompt stress run passed and its report was uploaded as a workflow artifact. This is routing/execution stress evidence, not a live lesson-quality or learning-gain benchmark.
- All **4 Playwright Chromium tests passed** against the production root app: empty-board/SSE lesson rendering and step navigation, 360px responsive layout, SpeechSynthesis boundary-to-board writing, and audio timeupdate-to-board writing.
- Existing browser voice unit tests passed.
- Next.js 15.5.29 production build compiled successfully.
- The separate live topic benchmark was skipped because it is a manual workflow requiring the live provider secret/quota.

The SSE fixture intentionally contains at least three steps because the production stream rejects a shorter lesson as incomplete. Browser tests run the actual production React page in Chromium and stub the external speech/audio provider boundary to deliver deterministic events; this is not a real-device Bengali voice listening test. Cross-browser Safari/Firefox and physical phone/tablet QA remain outstanding.

The voice test command now references only the existing shared voice-controller test file; a temporary duplicate audio test file was removed after confirming that the shared file already covers audio timeupdate, pause/resume and progress. PR #22 remains open and unmerged; no production deployment was performed.


### Capability-by-capability verification inventory and real-device voice QA

The audit utility `scripts/report_subject_capability_coverage.py` instantiates the actual `capability_manifest()` for all 25 subject engines and emits one row per declared capability. It distinguishes four states: independent oracle present, external reference required, needs independent oracle, and source provenance only. The inherited `domain_query` and `knowledge_search` capabilities are deliberately not counted as factual accuracy oracles: reviewed-source attribution and retrieval integrity do not prove source truth. The inventory fails if a mapped capability no longer exists or a mapped oracle test file is missing.

CI generates and uploads `mindloom-subject-capability-verification-matrix` on every unit-test run. The matrix is evidence inventory, not a claim that every capability is accurate. Any row marked external-reference-required or needs-independent-oracle remains open until an independent reference/property test is implemented and run.

Physical-device Bengali voice naturalness cannot be established by mocked Chromium automation. `docs/real-device-bengali-voice-qa.md` now records the Android phone/tablet, SpeechSynthesis and MP3 playback, seeking, pause/resume, background audio focus, caption synchronization, naturalness scoring and acceptance protocol. All device cases remain Not run until a human tester records real-device evidence; no device QA pass is claimed from CI.


The Electronics accuracy inventory now includes independent closed-form oracles: Ohm's law solves each missing quantity and rechecks V = I × R; the ideal RC low-pass response is compared against its analytic gain and phase at DC-near, cutoff and high-frequency samples. Mathematics polynomial solving is linked to its existing known-root/substitution tests. These entries count only because the referenced test files contain independent expected-value or invariant assertions.


### Independent scientific reference verification

The first priority group from the manifest audit now has real-library regression oracles: Biology DNA translation against NCBI standard and vertebrate mitochondrial codon tables; Chemistry ethanol formula/molecular mass and canonical SMILES against NIST/PubChem plus RDKit, and Cantera TP equilibrium checked for elemental conservation and reversible-reaction residuals; Astronomy ICRS/Galactic coordinates against Astropy's published numeric example, a frozen ISS TLE against Skyfield's documented topocentric result, and Kepler SI/scaling invariants; Physics Pint km/h-to-m/s conversion against the SI identity. Detailed source links, fixtures, assumptions and limitations are recorded in `docs/scientific-reference-oracles.md`.

These checks run in a dedicated `scientific-reference-oracles` CI job that installs the actual optional packages (Astropy, Skyfield, Biopython, RDKit, Cantera and Pint). The normal API test environment remains free of these heavy optional astronomy/chemistry packages. The test suite skips an optional check when its library is missing locally; the dedicated CI job is responsible for executing the real adapters. The Cantera check verifies conservation and solver equilibrium residuals for the selected illustrative `h2o2.yaml` mechanism; it does not validate that mechanism against laboratory measurements. TLE checks use an archived published fixture, not a current ISS location.


The latest generated matrix snapshot (CI run 50658521301, source commit 8c365727bc09c310fefe735990270bb31ef3314b) reports 125 manifest capabilities: 54 with mapped independent oracle tests, 2 still requiring external reference work, 19 still needing an independent oracle, and 50 source-provenance-only retrieval entries. All six priority scientific capabilities in Astronomy, Biology, Chemistry and Physics now have passing real-library oracle tests; the broader engine audit remains incomplete.


### Mathematics and Statistics independent oracle expansion

Added `tests/test_math_statistics_independent_oracles.py` with independent expected values for all eight priority capabilities: Mathematics `linear_algebra`, `numerical_ode`, `symbolic_calculus`; Statistics `descriptive_statistics`, `frequency_table`, `pearson_correlation`, `one_sample_t_test`, and `ordinary_least_squares`. The fixtures use closed-form matrix identities, direct substitution, the analytic exponential ODE solution, elementary calculus identities, hand-calculated descriptive measures, count conservation, Pearson centered-product identities, the exact df=1 Student-t tail, and OLS normal equations. The coverage reporter now maps these exact capability IDs to this evidence rather than counting execution-only tests.

The dedicated scientific-reference CI job now installs `requirements-optional/science-core.txt` and statsmodels, so numerical ODE/calculus and OLS checks run against the actual SciPy/SymPy/statsmodels implementations. The OLS test skips only in local environments without the optional statsmodels dependency; CI installs it. Detailed oracle assumptions, tolerances and unverified boundaries are recorded in `docs/math-statistics-independent-oracles.md`. Passing these fixtures does not certify every matrix, differential equation, statistical test, data distribution or modeling assumption.


Independent Mathematics/Statistics oracle development also exposed and fixed two production defects: an invalid regular-expression character range made the symbolic-calculus expression parser raise on normal expressions; and OLS referenced a nonexistent `_number` validator, causing predictor conversion to fail. The parser now explicitly escapes the minus sign (covered by a subtraction expression), and OLS now validates predictor rows with the engine's existing finite numeric-list validator. These were behavior fixes justified by failing capability-level oracle tests, not test-only changes.

The independent OLS fixture also found a second runtime defect in the residual-standard-error diagnostic: it called `math.sqrt` although the module had imported `sqrt` directly. This was corrected to use the existing import and is covered by the hand-derived (√(10/3)) reference.

The same OLS oracle further identified an undefined `math.isfinite` reference in output validation; it now uses the existing `isfinite` import. Thus the OLS path's independent verification found three distinct undefined-name failures before the capability passed its reference test.

The linear-algebra solution is also independently cross-checked with Z3: the exact real solution is found, then the solver proves that excluding that solution makes the constraints unsatisfiable. Z3 is used only where SMT adds independent value; other math/statistics capabilities use closed-form identities and distribution references rather than forcing an unrelated solver into the path.


The refreshed 25-engine capability matrix (CI run 50659693502) now classifies 125 manifest entries as: 62 with mapped independent oracle evidence, 1 still requiring an external reference, 12 still needing an independent oracle, and 50 source-provenance-only retrieval capabilities. Eight Mathematics/Statistics capability IDs are mapped to the new independent test file; the previous one-sample t-test external-reference gap is now covered by a closed-form df=1 Student-t oracle. Source-only retrieval remains explicitly separate from factual verification.


## Capability-driven libraries and teacher-style board sequence (2026-12-20)

The library health endpoint now distinguishes package inventory from actual capability adapters. A reviewed capability-to-library policy maps the verified package imports (for example SymPy for symbolic mathematics, SciPy for numerical ODE/statistics, RDKit/ChemPy/Cantera for Chemistry, Biopython for sequence work, Pint for unit conversion, Astropy/Skyfield for Astronomy, Shapely for planar polygon topology, music21 for chord analysis, and SQLGlot for SQL AST parsing). The execution result records which adapter is selected, whether its dependency is present, why it is used and the intended worker. The mapping intentionally does not force a package into standard-library capabilities, and package discovery is not an accuracy claim. No package is installed automatically.

Lesson prompts now require a teacher-like board rhythm: one meaningful term or calculation move is written and explained before moving on. For English/Bangla vocabulary-pronunciation requests, each step must teach exactly one target word; the board order is word → pronunciation → meaning → optional example, and the voice must say and pronounce that word before the next step. A deterministic validator rejects multiple headwords or missing pronunciation/meaning lines in both streamed and non-streamed lesson generation. IPA must not be invented. Human review is still needed for actual accent and pronunciation quality.

See [docs/CAPABILITY_LIBRARY_SELECTION_AND_TEACHER_BOARD.md](docs/CAPABILITY_LIBRARY_SELECTION_AND_TEACHER_BOARD.md) for the exact mapping, fallback rules, runtime metadata and verification scope.

Package selection metadata and failed adapter status now pass through to the bounded lesson context. If a required library is absent or an installed adapter fails to import/execute, the lesson prompt is explicitly told not to invent a numerical result or substitute model memory for the failed computation.

The production board now renders the teacher's `draw.content` / `draw.expression` separately from the spoken `say` narration. Optional voice captions appear outside the writing surface. Speech word-boundary events progressively reveal matching board tokens; when browser speech is unavailable, fallback handwriting advances complete words/tokens rather than individual characters. MP3 timing is approximate and is not represented as phoneme-level alignment.

Vocabulary board formatting is explicit and validated: each step's first line is one headword, followed by a `উচ্চারণ:` / `Pronunciation:` line and an `অর্থ:` / `Meaning:` line. The target word must also appear in the spoken explanation; malformed steps are rejected instead of silently rendered.

The capability library map was extended after inspecting the remaining engine handlers: GeographicLib is selected for WGS84 ellipsoidal geodesics/polygon area, SciPy for RC low-pass frequency response, and spaCy only when an explicit supported English NLP model is requested. Ordinary English text profiling stays on the standard-library path when no model is requested; Python AST, ICT truth tables/base conversion, MIDI frequency, Kepler period and the cross-discipline calculators do not load an unrelated package.


### Actual word-pronunciation libraries

English and Bangla now expose a real `word_pronunciation` capability. English uses `pronouncing` / CMUdict and returns dictionary variants in IPA; Bangla uses Epitran's `ben-Beng-east` Bengali-to-IPA mapping by default. The libraries are installed only through the optional `requirements-optional/language-pronunciation.txt` profile and are selected only when an ordered word-pronunciation request is routed; the engine returns one pronunciation entry per requested word in the original order. The router and Global Core both have tests for the new capability.

The English pronunciation fixture is checked against a known CMUdict entry. Bangla Epitran output is explicitly marked rule-based and not audio-verified; its capability remains `external_reference_required` until a word-by-word independent comparison against Bangladesh Standard Bengali IPA references is completed. See [the library and board integration notes](docs/CAPABILITY_LIBRARY_SELECTION_AND_TEACHER_BOARD.md).

The language-teaching board contract is now stricter: every vocabulary step must write exactly one headword, then its pronunciation line, then its meaning line (with one optional example), and the spoken narration must explicitly teach that same word's pronunciation and meaning. Streamed malformed steps are rejected before reaching the learner. This validates sequence and structure only; pronunciation accuracy still depends on the actual CMUdict/Epitran adapter result and human audio review.

The real CMUdict integration also had a pronunciation defect: IPA stress was placed before the stressed vowel instead of before the complete stressed syllable onset. The adapter now buffers onset consonants and places stress correctly (for example, `HH AH0 L OW1` → `həˈloʊ`). The isolated language-pronunciation dependency manifest is now included in the manifest-policy test. These fixes were driven by real-package CI failures, not mocked package discovery.

## Permanent requirement: topic-independent engines, code hygiene and evidence-based library use

MindLoom must accept learner topics as runtime input and teach them through reusable subject capabilities. Do not embed fixed topics, chapters, lesson scripts, sample answers, curriculum banks or topic-specific teaching content inside production engines, routers, prompts or runtime defaults. Test topics and benchmark prompts are permitted only as isolated evaluation inputs; they must not become production knowledge. Generic capability identifiers and operation contracts (for example, a solver or analysis capability) are not hardcoded lesson topics and must not be removed merely because their names resemble topics.

Continuously audit the full active repository for hardcoded learning content, duplicate logic, dead or unreachable code, obsolete wrappers and unnecessary dependencies. Before removing anything, trace imports, callers, dynamic references, route registration, tests, migrations and deployment configuration. Preserve compatibility contracts. Record file/line evidence and add regression coverage for approved removals; never delete code based on keyword matches or assumptions alone.

Use additional libraries whenever research demonstrates that they are needed to deliver a real capability more accurately or reliably—not simply to increase the dependency list. Prefer maintained free/open-source packages and browser-native or standard-library solutions when they are sufficient. Research licence, maintenance, platform compatibility, dependency weight, native binaries, security, resource use and free-tier deployment constraints. Load optional libraries lazily at the capability boundary and keep heavyweight workloads out of the base API. A package being installed or importable is not proof that it is integrated: execute the real adapter and verify its output independently. If a required dependency is missing or fails, report the limitation honestly; never fabricate a result or use a dummy fallback.

All work must follow a research-first sequence: inspect the repository and runtime path, consult authoritative upstream documentation, map capabilities to implementations and independent oracles, document evidence and risks, then make the smallest safe change. Test the public engine/API path and failure modes. Report exact CI and browser/device verification status without overstating it. No merge or production deployment without explicit approval.

The detailed research checklist, audit method, deliverables and acceptance criteria are maintained in [docs/RESEARCH_PROMPT_TOPIC_INDEPENDENCE_AND_LIBRARY_AUDIT.md](docs/RESEARCH_PROMPT_TOPIC_INDEPENDENCE_AND_LIBRARY_AUDIT.md).

## Teaching Strategy Selector v1

The lesson-generation path now uses a shared, topic-independent deterministic strategy selector. It chooses a strategy family from the task intent and bounded learner-context evidence, and supplies a versioned decision, rationale codes, teaching sequence, checkpoint and fallback to the lesson prompt.

Current strategy families include concept-first explanation, worked example, guided inquiry, contrastive comparison, retrieval summary, meaning-preserving language support, guided creation, prerequisite bridge, misconception repair and challenge transfer.

The selector is a strategy suggestion, not a learner diagnosis or mastery claim. Recurring error signals trigger a reasoning check rather than an asserted misconception. Missing or malformed learner history falls back to a general strategy. No topic or chapter presets are stored in the selector, and no new dependency is required.

Implementation and tests are on `quality/fix-lesson-fixture-board-rhythm-ci`. CI validation is pending; this is not a claim of production deployment or completed learning-outcome validation.


## Autonomous Universal Teaching Intelligence Blueprint

Cross-subject assessment diagnosis contract: [Evidence-gated diagnostic reasoning](docs/CROSS_SUBJECT_DIAGNOSTIC_REASONING.md). The assessment API treats a single incorrect answer as unresolved and requests a discriminating probe; it does not persist a misconception label from one response.

Research claims and learning-science decisions are tracked in [Learning Science Research Evidence Ledger](docs/LEARNING_SCIENCE_RESEARCH_EVIDENCE_LEDGER.md). It distinguishes primary studies from reviews/meta-analyses and records limits before turning published findings into product requirements.

The current implementation status and evidence-backed gaps across the six architecture layers are tracked in [Autonomous Teaching Architecture Crosswalk & Gap Audit](docs/AUTONOMOUS_TEACHING_ARCHITECTURE_CROSSWALK_AND_GAP_AUDIT.md). The audit distinguishes code presence from verified end-to-end capability and learner-outcome evidence.

The architecture, research-validation, orchestration and benchmarking roadmap is documented in [docs/AUTONOMOUS_UNIVERSAL_TEACHING_INTELLIGENCE_BLUEPRINT.md](docs/AUTONOMOUS_UNIVERSAL_TEACHING_INTELLIGENCE_BLUEPRINT.md). It is a staged target blueprint, not a claim that all capabilities are implemented. Research claims must be verified against primary sources; existing modules must be audited before adding parallel systems.
