# D-01 Credential Usage Call-Site Closure, Secret Leakage Scan Scope and Environment Parity Verification — Batch 421

**Document ID:** MINDLOOM-ARCH-426  
**Research batch:** 421  
**Status:** IN_RESEARCH / DRAFT — scoped credential/config source audit; no secret values accessed  
**Application source baseline:** main 9fc8cbb210a758fcd88481487e007f64ad81f6ac (revalidate complete tree before implementation)  
**Parent:** Documents 420 and 425  
**Decision:** D-01 remains PENDING owner approval

---

## 1. Executive result

This batch extends the credential audit across frontend, API, scripts, voice, RAG, deployment and CI call sites.

Confirmed:
- frontend Supabase client uses only NEXT_PUBLIC_SUPABASE_URL and NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY;
- frontend sends the authenticated user's access token as Authorization: Bearer to the API;
- admin page checks app_metadata.role=admin and then calls the API with the user's JWT; it does not embed a service key;
- API separates publishable/user-JWT calls from service-role/secret calls;
- voice engine reads non-secret tuning/provider/model settings and uses Google Application Default Credentials when Gemini TTS is selected;
- Render declares legacy SUPABASE_SERVICE_ROLE_KEY, while API code supports SUPABASE_SECRET_KEY;
- scripts/grant_admin.py accepts either legacy or new Supabase secret key but sends the key in both apikey and Authorization: Bearer headers. This is incompatible with the API helper's documented handling of modern sb_secret_ keys, which must be sent as apikey only;
- .env.example has a frontend key-name mismatch: it declares NEXT_SUPABASE_PUBLISHABLE_KEY, while lib/supabase.ts reads NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY;
- .env.example describes the service secret as required only for admin queries, but the API also uses privileged access for rate-limit and voice-job operations.

The scan is scoped to the repository root/config, frontend Supabase/admin/API callers, API helper, provider/voice/RAG modules, scripts and two GitHub workflows. It is not a complete cryptographic secret scan of every blob, git history, artifact, deployment log or Render environment. No secret values were read.

## 2. Call-site inventory

| Call site | Credential/config | Use | Boundary |
|---|---|---|---|
| lib/supabase.ts | NEXT_PUBLIC_SUPABASE_URL, NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY | browser Supabase client | publishable only |
| app/page.tsx | Supabase session access_token | authenticated API calls | user JWT in Authorization header |
| app/admin/page.tsx | session access_token | admin overview API request | user JWT; server rechecks role |
| api/index.py _supabase_config | SUPABASE_URL/NEXT_PUBLIC_SUPABASE_URL and publishable aliases | normal user/auth PostgREST calls | public project config |
| api/index.py _sb_request(service=False) | publishable key + user JWT | user-scoped data operations | RLS under authenticated role |
| api/index.py _sb_request(service=True) | SUPABASE_SERVICE_ROLE_KEY or SUPABASE_SECRET_KEY | rate-limit, voice-job and admin data operations | elevated server-only |
| api/index.py _service_key | same elevated key aliases | privileged configuration presence | secret, boolean only in health |
| src/ai_engine.py | GROQ_API_KEY | Groq provider client | provider secret |
| src/ai_provider_policy.py | MINDLOOM_GROQ_MODEL_TOKEN_BUDGETS, MINDLOOM_GROQ_TPM_BUDGET, MINDLOOM_GROQ_TPM_RESERVE | provider budget policy | non-secret operational config |
| src/engines/voice_engine.py | MINDLOOM_VOICE_PROVIDER, GOOGLE_CLOUD_PROJECT, GOOGLE_CLOUD_LOCATION, GOOGLE_APPLICATION_CREDENTIALS, MINDLOOM_GEMINI_TTS_* | optional Gemini TTS and voice tuning | service-account file is secret; settings are config |
| src/engines/voice_engine.py | PIPER_MODEL_URL, PIPER_CONFIG_URL | model asset download source | supply-chain/config risk; not a credential |
| src/engines/rag_knowledge_base.py | MINDLOOM_RAG_DB | local knowledge DB path | filesystem/config boundary |
| scripts/grant_admin.py | SUPABASE_URL, SUPABASE_SERVICE_ROLE_KEY or SUPABASE_SECRET_KEY | privileged app_metadata role update | high-impact admin script |
| .github/workflows/mindloom-tests.yml | secrets.GROQ_API_KEY | live model benchmark | GitHub Actions secret |
| .github/workflows/mindloom-tests.yml | github.token | workflow repository API | short-lived workflow token |
| render.yaml | GROQ_API_KEY, SUPABASE_PUBLISHABLE_KEY, SUPABASE_SERVICE_ROLE_KEY | production API environment | Render server-side secrets |
| .env.example | blank placeholders and local config | developer setup | no actual secret value |
| .gitignore | .env and Streamlit secrets exclusions | local secret-file exclusion | source hygiene |

The frontend files inspected do not read SUPABASE_SERVICE_ROLE_KEY or SUPABASE_SECRET_KEY. No service-role key is declared in the inspected GitHub workflows.

## 3. Confirmed configuration mismatches

### 3.1 Admin script and new Supabase secret key

The API helper explicitly handles modern sb_secret_ keys as API keys:
- sends them in apikey;
- does not use them as Bearer JWTs.

scripts/grant_admin.py currently constructs:
- apikey: key;
- Authorization: Bearer key.

Because the script accepts SUPABASE_SECRET_KEY as a fallback, it may attempt to use a modern non-JWT secret key as a Bearer token and fail. This must be corrected and tested before migrating the admin script to the new key format. Do not change credentials until this compatibility is resolved.

### 3.2 Frontend publishable-key name

lib/supabase.ts reads NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY. .env.example currently lists NEXT_SUPABASE_PUBLISHABLE_KEY (without PUBLIC) for the frontend. This name mismatch can leave the browser Supabase client unconfigured when developers copy the example literally.

The API separately accepts SUPABASE_PUBLISHABLE_KEY, which does not fix the frontend variable name.

### 3.3 Service secret purpose comment

.env.example says the server-side secret is required only for admin queries, but the API uses privileged calls for rate-limit and voice-job operations as well. The documentation should describe the actual privileged consumer set; do not overstate or understate the secret's purpose.

### 3.4 Local rate-limit mode

.env.example sets MINDLOOM_RATE_LIMIT_MODE=off for local development. src/api_rate_limit.py defaults to enforce when the variable is absent. Render does not declare the off override in the inspected manifest. Production must retain enforce mode; do not copy the local example value into Render.

## 4. Environment parity matrix

| Environment | Supabase URL | Publishable key | Elevated key | Groq key | Google service account | Notes |
|---|---|---|---|---|---|---|
| Browser/Next.js | NEXT_PUBLIC_SUPABASE_URL | NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY | must be absent | must be absent | must be absent | user JWT only for authenticated API calls |
| Render API | SUPABASE_URL | SUPABASE_PUBLISHABLE_KEY | currently legacy SERVICE_ROLE variable; SECRET_KEY fallback supported in code | GROQ_API_KEY | not declared in inspected Render manifest | only server-side |
| GitHub unit/migration CI | no Supabase project secret in inspected workflow | none | none | no Groq except live benchmark job | none | disposable local Postgres for migration tests |
| GitHub live benchmark | no Supabase secret | none | none | GROQ_API_KEY | none | paid/provider use; requires explicit CI secret |
| Local developer | .env.example placeholders | local publishable key | optional local server secret | optional local key | optional private secret file | .env ignored; local rate limiting example is off |
| Future queue worker | project URL or DB endpoint | no browser key | dedicated narrow worker identity preferred; no broad service_role | only if job requires provider | only if job requires Google TTS | no secret inherited by native/parser child process |

Actual environment values were not inspected. This matrix describes declared/configured variable names and intended trust boundaries, not whether the values are present in each deployment.

## 5. Secret leakage scan scope

### 5.1 Covered
- repository root config: .env.example, .gitignore, render.yaml;
- frontend: lib/supabase.ts, app/page.tsx, app/admin/page.tsx, app/lesson-audio.mjs;
- backend: api/index.py, src/ai_engine.py, src/api_rate_limit.py, src/ai_provider_policy.py;
- selected engines: voice_engine.py, rag_knowledge_base.py, pdf_knowledge_ingestion.py, source_grounded_subject_engine.py, knowledge_retriever.py, learning_analytics.py;
- admin script: scripts/grant_admin.py;
- CI: mindloom-tests.yml and engine-dependency-audit.yml;
- Supabase migrations relevant to rate limit and voice jobs.

### 5.2 Not fully covered
- every source file in src/engines and all test files;
- complete git history and deleted blobs;
- GitHub secret-scanning alerts and repository security settings;
- Render dashboard secret values, access history and deployment logs;
- Vercel project environment variables and deployment artifacts;
- external provider credential dashboards;
- local developer machines, build caches and backups.

Therefore the result is a scoped call-site audit, not a clean secret-scan certification.

### 5.3 Future static scan rules
- high-entropy token/API key patterns with false-positive review;
- PEM/private-key headers;
- service-account JSON structures;
- bearer tokens in source/tests/log fixtures;
- NEXT_PUBLIC variables containing secret-like names;
- hardcoded Authorization/apikey headers;
- secrets passed as command-line arguments;
- environment values printed or included in exception bodies;
- secret values copied into Markdown, issue comments or CI artifacts.

Scan git history and generated artifacts separately from current working-tree files. A clean current tree does not prove a secret was never committed.

## 6. Runtime redaction and exposure checks

- API health returns booleans such as ai_provider_configured/admin_data_configured; it must never return the secret or its full prefix/value.
- Error responses must not include request headers or environment values.
- HTTP client debug logs must redact apikey and Authorization.
- Trace attributes must not contain user JWT, service key, Google credential path content or raw provider request.
- Admin endpoints must require authenticated user role checks and must not trust frontend role claims alone.
- CORS is not authorization; origin allowlisting does not protect a leaked service key.
- Service account JSON must be a private file/secret mount, not an environment variable containing multiline JSON if avoidable.
- The API must never forward its service-role credential to a worker subprocess or user-supplied code.

## 7. Credential remediation order

1. Correct the frontend publishable-key variable name in developer documentation (after approval).
2. Correct scripts/grant_admin.py to distinguish legacy JWT service_role from modern sb_secret_ key header behavior.
3. Complete the privileged Supabase call-site inventory before reducing service-role access.
4. Decide API/worker custom-role or narrow-RPC boundary.
5. Migrate Render from legacy SERVICE_ROLE key to new secret key before provider deprecation, after staging verification.
6. Rotate Groq key only if compromise or routine rotation policy requires; do not rotate without coordinating Render and GitHub Actions.
7. Add safe secret-scanning workflow and redaction tests.
8. Verify frontend build contains only publishable Supabase key and public API URL.
9. Verify no Google service-account secret is configured unless Gemini TTS is intentionally enabled.
10. Record key identifiers/rotation evidence without storing secret values.

## 8. Findings

| ID | Severity | Finding |
|---|---|---|
| CALL421-01 | HIGH | grant_admin.py sends SUPABASE_SECRET_KEY as Bearer; incompatible with modern secret-key API-key handling |
| CALL421-02 | MEDIUM | .env.example frontend key variable does not match lib/supabase.ts |
| CALL421-03 | MEDIUM | service secret comment understates current privileged consumers |
| CALL421-04 | MEDIUM | Render still declares legacy service_role key while code supports secret-key fallback |
| CALL421-05 | MEDIUM | local example disables rate limits; production must use default/enforce |
| CALL421-06 | MEDIUM | full repository/history/Render/Vercel secret scan has not been performed |
| CALL421-07 | LOW | Piper model URLs are environment-overridable and require asset provenance, not credential controls |

## 9. Acceptance gates

- [ ] Every credential and environment-variable call site is enumerated from a complete source-tree scan.
- [ ] Browser bundle contains only publishable keys and public API configuration.
- [ ] Frontend env example matches exact code variable names.
- [ ] Admin script supports legacy and new Supabase key formats safely.
- [ ] Service-role usage is mapped to narrow privileged operations.
- [ ] No secret is passed to untrusted worker/native/parser subprocesses.
- [ ] CI and production secrets are scoped to required jobs/services.
- [ ] Static scan includes current tree, git history and generated artifacts.
- [ ] Runtime logs/traces/errors redact Authorization/apikey/provider credentials.
- [ ] Render/Vercel actual environment parity is verified without displaying values.
- [ ] No secret value is accessed or changed by this batch.

## 10. Status and next batch

D-01 remains PENDING. The scoped credential call-site audit identifies two concrete configuration mismatches: the grant_admin.py header behavior for modern Supabase secret keys and the frontend publishable-key variable name in .env.example. A complete repository-history and deployment-secret scan remains outstanding.

No credential, source, config, workflow, environment, database, API, worker, test, dependency, PR, merge, activation or deployment changed.

**Next Batch 422 — D-01 Supabase Secret-Key Compatibility, Admin Script Safety and Credential Rotation Test Plan.**

- Specify compatibility tests for legacy service_role JWT and modern sb_secret_ API key.
- Define admin script least-privilege, dry-run, confirmation and audit requirements.
- Define secret-key rotation/rollback checks across Render and CI.
- Define frontend bundle leakage tests.
- Documentation-only; no credential or code change.
