# PR0 Full Git-Tree Recovery, Missing Gold Locators and Supabase Migration Discovery — Batch 331

**Document ID:** MINDLOOM-ARCH-336  
**Research batch:** 331  
**Status:** IN_RESEARCH / DRAFT — pinned tree complete; blob/DB evidence still partial  
**Repository:** boni321th-cyber/MindLoom-user  
**Pinned main commit:** 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Pinned root tree:** 60c7a46e0a10fffacf5b85f347ea25ff51f5c875  
**Parent:** Documents 318, 321–323, 329–335

---

## 1. Executive result

The missing repository-tree capability has been resolved using the GitHub REST Git Trees endpoint through the connected read-only GitHub fetch path.

Exact result:
- 226 tree entries;
- 208 blob entries;
- 18 tree/directory entries;
- recursive response truncated = false;
- root tree SHA = 60c7a46e0a10fffacf5b85f347ea25ff51f5c875.

The pinned test tree contains 67 Python test files. This directly resolves both missing gold fixture locators:
- EX14: tests/test_engine_regression_200.py;
- EX16: tests/test_engine_metamorphic_properties.py.

The repository contains 10 checked-in Supabase migrations, not one. This corrects the earlier limited Batch 317/318 migration discovery. The full migration filename/SHA inventory is included below.

A significant new source-contract mismatch is confirmed: the API persists all 25 canonical engine subject IDs, while the checked-in database subject constraints allow only 13 canonical IDs plus general. Twelve canonical subjects are therefore rejected by the checked-in learning-session and assessment/mastery subject constraints. The UI exposes history, which is among the rejected values; the other 11 canonical subjects are currently missing from the UI but accepted by the API.

This is a source-level contract incompatibility. The actual live Supabase schema has not been accessed, so the production database's current constraints remain unverified.

## 2. Pinned Git tree acquisition receipt

| Field | Value |
|---|---|
| Repository | boni321th-cyber/MindLoom-user |
| Commit | 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443 |
| Root tree SHA | 60c7a46e0a10fffacf5b85f347ea25ff51f5c875 |
| Endpoint | GET /repos/boni321th-cyber/MindLoom-user/git/trees/60c7a46e0a10fffacf5b85f347ea25ff51f5c875?recursive=1 |
| Total entries | 226 |
| Blob entries | 208 |
| Tree entries | 18 |
| Truncated | false |
| Result | COMPLETE recursive path/mode/object inventory for this pinned tree |

The response is bound to an immutable tree SHA. No mutable branch name was used for the tree request.

### 2.1 Path-group counts

| Path group | Count/result |
|---|---:|
| tests/*.py | 67 files |
| src/engines/*.py | 60 files |
| supabase/migrations/*.sql | 10 files |
| app/tests/e2e/* | 1 file |
| .github/workflows/* | 2 files |
| conventional package/Python lockfiles | 0 |
| root files | 11 |
| directory/tree entries | 18 |
| total blob entries | 208 |

The complete path inventory is now known for the pinned tree. The full source manifest is not yet COMPLETE because required blob contents, raw SHA-256 values and path-role assignments still need reconciliation.

### 2.2 Important discovered paths

- app/admin/page.tsx — separate admin UI page;
- app/tests/e2e/lesson-playback.spec.ts — Playwright browser E2E test;
- app/lesson-audio.d.mts — TypeScript declaration for the audio module;
- tests/test_engine_regression_200.py — EX14 regression generator;
- tests/test_engine_metamorphic_properties.py — EX16 metamorphic tests;
- tests/test_assessment_access.py;
- tests/test_student_access_boundaries.py;
- tests/test_rate_limiting.py;
- tests/test_voice_job_api.py;
- supabase/migrations/ — 10 migrations.

No package-lock.json, npm-shrinkwrap.json, yarn.lock, pnpm-lock.yaml, bun.lock, bun.lockb, poetry.lock, uv.lock or Pipfile.lock exists in this pinned tree. This is now a complete-tree absence result, not merely a set of guessed path probes.

No supabase/config.toml is present in the pinned tree. The checked-in Supabase project configuration therefore does not include that conventional CLI config file.

## 3. EX14 — Regression template generator located

| Field | Value |
|---|---|
| Source | tests/test_engine_regression_200.py |
| Blob SHA | 274753439b426dd227dc758f7b29ca58cb1c562c |
| File length | 240 lines |
| Registration helper | lines 38–46 |
| First template loop | lines 49–72 |
| Remaining template loops | lines 77–95, 100–117, 122–136, 141–164, 169–190, 195–212, 217–235 |
| Loop iterator | range(25) in all 8 templates |
| Generated cases | 8 × 25 = 200 |
| Dynamic registration | setattr(EngineRegression200Tests, method_name, ...) |
| Extractor | EX14 |
| Detector | CD033 |
| Status | LOCATED |

The eight template families are:
1. accounting_finance — cash_conversion_cycle;
2. arts_design — palette_contrast_audit;
3. business_management — inventory_turnover;
4. engineering — thermal_expansion;
5. philosophy_ethics — propositional_argument_validity;
6. political_science — voter_turnout;
7. psychology — z_score_standardization;
8. sociology_anthropology — gini_coefficient.

Parser requirements:
- record eight templates and literal expansion count 25 each;
- record exact subject/capability strings;
- preserve source spans and verifier function references;
- do not execute range, f-strings, setattr, closure functions or GlobalCore;
- do not materialize 200 fake generated tests in the parser report.

The test file imports GlobalCore and executes subject capabilities when the test suite runs. The static parser must only parse its source bytes.

## 4. EX16 — Metamorphic test references located

| Field | Value |
|---|---|
| Source | tests/test_engine_metamorphic_properties.py |
| Blob SHA | 95dfd43934b27bc9063c3ad5cf85fdcba05f8caa |
| File length | 149 lines |
| Test methods | lines 25, 41, 57, 71, 84, 104, 116, 127 |
| Count | 8 methods |
| Extractor | EX16 |
| Status | LOCATED |

The eight methods cover:
- cash-conversion scale invariance;
- palette contrast symmetry;
- inventory-turnover common-scale invariance;
- thermal-expansion linear scaling;
- argument-validity invariance under premise order/duplication;
- voter-turnout scale invariance;
- z-score translation/positive-scale invariance;
- Gini permutation/positive-scale invariance.

This test file also imports GlobalCore and executes tools. It is source evidence only for PR0; it is not safe to import or run inside the parser process.

## 5. Complete Supabase migration inventory

All 10 migration files are present in the pinned tree:

| Timestamp | Migration | Git blob SHA | Size |
|---|---|---|---:|
| 20261216041131 | mindloom_rls_access_hardening.sql | 3346d5031a24e6805d978d49251cdba4384595a5 | 2,207 |
| 20261216041230 | mindloom_admin_foreign_key_indexes.sql | 99913648e628a7111551ea6018db2ea98402a40d | 278 |
| 20261216043000 | mindloom_general_subject_sessions.sql | 28526183269e1d0dc7b29e3d68754b88348b6489 | 473 |
| 20261216043500 | mindloom_persist_lesson_content.sql | dba42dc535c5634fda7f8316b573882dfc491f65 | 479 |
| 20261216050000 | mindloom_assessment_mastery_pipeline.sql | 639244f4d8727fa5ccbb55276de0a35b0dae2ffd | 6,703 |
| 20261216050500 | mindloom_adaptive_recommendations.sql | 502616e7a11b7ef42bd6bb33eb4a906fbd4f7006 | 4,498 |
| 20261220000000 | mindloom_api_rate_limits.sql | a82d08fef05df212a4a87348961f032b7a661f46 | 2,179 |
| 20261222052619 | mindloom_voice_generation_jobs.sql | 54fb4b0bc6beae410fedbf0b2e7e4eb367f11618 | 867 |
| 20261222090000 | restore_private_api_rate_limit_rpc.sql | b4edb1f96dd8d1807693985e24f2469794d8ed6a | 2,452 |
| 20261223160045 | mindloom_voice_job_ownership.sql | be28259f7ac17ab4dddae929a5bb7b95263afefb | 421 |

This inventory supersedes the earlier limited observation that only the voice-job owner migration had been identified.

## 6. Static migration-chain findings

### 6.1 Existing baseline tables are external prerequisites

The checked-in migrations alter or reference these pre-existing tables without creating their full baseline definitions:
- student_profiles;
- learning_sessions;
- assessment_attempts;
- skill_mastery;
- error_patterns;
- learning_recommendations;
- activity_events;
- admin_audit_log;
- platform_settings.

The migration chain therefore depends on an externally provisioned baseline schema. The complete CREATE TABLE definitions for these objects are not in the ten checked-in migrations.

The CI migration test creates a synthetic voice_generation_jobs table and applies the owner migration. It does not replay all ten migrations from an empty baseline.

### 6.2 RLS hardening migration does not enable RLS on all existing tables

The RLS hardening migration:
- revokes table privileges from anon/authenticated;
- grants specific SELECT/INSERT/UPDATE column permissions to authenticated;
- grants service_role broad table/sequence permissions;
- creates policies for activity_events INSERT, student_profiles INSERT and learning_sessions INSERT/UPDATE.

It does not issue ENABLE ROW LEVEL SECURITY for the pre-existing student/profile/session/mastery/error/recommendation/activity tables in this migration. Their RLS-enabled state and existing SELECT policies must therefore come from the external baseline or another source not represented here.

This is a high-priority live catalog verification requirement. If a table has SELECT granted to authenticated but RLS is not enabled, row-level ownership is not established by the grants alone.

### 6.3 Database subject taxonomy is stale relative to GlobalCore/API

The checked-in migrations constrain learning_sessions.subject to 14 values:
- 13 canonical engine IDs: mathematics, physics, chemistry, biology, geography, ict, statistics, economics, bangla, english, electronics, astronomy, music;
- plus general.

The assessment/mastery migrations apply the same 14-value constraint to:
- assessment_questions;
- assessment_attempts;
- skill_mastery;
- error_patterns;
- learning_recommendations.

The API's LessonRequest accepts all 25 canonical subjects plus general and science. In _create_lesson, a selected canonical subject is preserved in route.subject and the persistence whitelist at api/index.py lines 324–330 includes all 25 canonical subjects.

Therefore, 12 canonical subjects are missing from the checked-in database subject constraints:
- history;
- computer_science;
- business_management;
- accounting_finance;
- psychology;
- sociology_anthropology;
- political_science;
- philosophy_ethics;
- law;
- engineering;
- health_sports_science;
- arts_design.

The frontend picker includes history, so this mismatch affects an existing UI option. The other 11 missing canonical subjects are API-supported but not currently selectable in the frontend.

For an authenticated lesson, the API attempts to insert the preserved subject into learning_sessions. If the live database still uses these checked-in constraints, the insert fails for the 12 subjects. The current API only attaches a session to the response when the insert returns a row; the lesson response can still be successful with saved=false. This can silently break roadmap/progress persistence.

This is a confirmed **checked-in source contract mismatch**. Actual production behavior remains conditional on the live database schema, which has not been accessed.

### 6.4 Assessment one-time submission — corrected concurrency assessment

The assessment migration adds:
- assessment_attempts.question_id as UNIQUE, with FK to assessment_questions;
- record_assessment_result inserts the attempt first;
- mastery/error/recommendation updates occur in the same PostgreSQL function transaction;
- the function updates assessment_questions.submitted_at at the end;
- EXECUTE is revoked from PUBLIC/anon/authenticated and granted to service_role.

The UNIQUE question_id constraint can serialize/reject duplicate attempt inserts before the second transaction reaches mastery updates. Therefore, the earlier assumption that the API pre-read alone is the only duplicate-submission guard was incomplete.

However, the SQL function itself does not:
- lock and validate the question row;
- verify the question's student_id matches p_student_id;
- verify p_session_id/subject/topic/skill match stored question fields;
- check expires_at or submitted_at before recording;
- reject NULL p_question_id explicitly;
- derive correctness and skill metadata from the stored question.

The one-time invariant is therefore conditionally protected by the unique constraint, but owner/session/expiry/field integrity remains an application-trust dependency. Verify the live unique constraint, because ADD COLUMN IF NOT EXISTS does not repair a pre-existing question_id column that lacks its UNIQUE constraint.

### 6.5 Rate-limit RPC — atomic implementation found

The initial public rate-limit migration creates public.api_rate_limits and an atomic UPSERT function.

The later restore migration:
- creates private.api_rate_limits;
- revokes schema/table access from PUBLIC/anon/authenticated;
- grants private schema/table access to service_role;
- replaces public.consume_rate_limit with a function using private.api_rate_limits;
- uses atomic INSERT ... ON CONFLICT DO UPDATE;
- bounds bucket length to 200, window to 1–86400 seconds and limit to 1–1,000,000;
- sets search_path to pg_catalog, pg_temp;
- revokes EXECUTE from PUBLIC/anon/authenticated and grants service_role.

The old public.api_rate_limits table is not dropped by the restore migration and appears unused by the replacement function. Confirm whether it is an intentionally retained legacy object or should be retired in a separately approved migration.

### 6.6 Voice-job migration chain

- The base migration creates voice_generation_jobs, enables RLS and denies anon/authenticated table access.
- The owner migration adds nullable user_id FK to auth.users with ON DELETE CASCADE and an owner/expiry index.
- Legacy rows intentionally remain ownerless.
- The table remains service-role-only from direct client access.

## 7. Corrected PR0 source/evidence status

| Area | Updated state |
|---|---|
| Pinned recursive Git tree | COMPLETE; 226 entries, not truncated |
| Full path/mode/object inventory | COMPLETE for pinned tree |
| Unique blob count | 208 |
| Required blob content/raw SHA-256 coverage | PARTIAL |
| Full tests path set | COMPLETE; 67 files |
| EX14 regression-template locator | LOCATED |
| EX16 metamorphic-test locator | LOCATED |
| App E2E path | LOCATED |
| Supabase migration path set | COMPLETE; 10 migrations |
| Full baseline schema | INCOMPLETE; external prerequisite |
| RLS state of existing tables | NOT ACCESSED |
| Remote migration history | NOT ACCESSED |
| Live schema/ACL/RPC verification | NOT ACCESSED |
| Source manifest | PARTIAL pending role classification and required blob verification |
| Database evidence | PARTIAL source inventory; live state UNVERIFIED |

## 8. Corrections required in earlier documents

- Batch 317/318 migration count must be updated from one discovered migration to ten in the pinned tree.
- Batch 318 Git-tree acquisition is no longer blocked; its method has been executed successfully.
- Batch 321 G0 tree gate is now satisfied for the pinned commit; G1/G2 remain partial until path roles and required blob content hashes are reconciled.
- Batch 322 owner packet must reflect that tree acquisition is complete and that 10 migration paths are known.
- Batch 335 EX14 and EX16 source locators are now known and must be updated.
- Batch 319 assessment duplicate-submission discussion must recognize the UNIQUE question_id attempt constraint, while preserving the missing owner/session/expiry checks as unresolved.

## 9. Current status

- Main commit/tree remain pinned and unchanged.
- Recursive tree: 226 entries, 208 blobs, 18 directories, not truncated.
- Tests: 67 Python files.
- Subject engine/runtime files: 60 Python files under src/engines.
- Supabase migrations: 10.
- Frontend E2E: one Playwright spec.
- Conventional lockfiles: none in the complete tree.
- EX14/EX16 locators: resolved.
- Database subject constraints: confirmed source-level mismatch with 25-subject API.
- RLS baseline and live schema: unverified.
- Source manifest: PARTIAL; path inventory complete, blob/role reconciliation pending.
- D-01–D-14: PENDING.
- PR0 implementation: NOT AUTHORIZED.
- No source, tests, migrations, database, dependencies, workflow, merge or deployment changes.

## 10. Next batch

**Batch 332 — Supabase Migration-by-Migration Object Dependency and Subject Contract Audit.**

- Map every table, index, constraint, policy, function and grant introduced/altered by all ten migrations.
- Build the external baseline prerequisite list and migration replay dependency graph.
- Reconcile all 25 GlobalCore subject IDs against API, frontend and every SQL subject constraint.
- Analyze silent persistence failure paths and assessment/mastery failure paths for unsupported subjects.
- Refine RLS and RPC findings using exact migration evidence without accessing production.
- Documentation-only; no database access, SQL, migration, source, tests, dependencies, CI, merge or deployment changes.
