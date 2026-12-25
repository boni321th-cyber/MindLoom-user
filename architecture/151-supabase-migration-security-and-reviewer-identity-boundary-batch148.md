# 151 — Supabase Migration Security, Default Privileges & Reviewer Identity Boundary Audit (Batch 148)

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 148 — repository migration security and human-review identity boundary  
**Document ID:** MINDLOOM-SUPABASE-REGISTRY-SECURITY-151  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — repository migration audit + platform security design  
**Parent documents:** 147–150, 03, appendix-session-schema-rls-idempotency-audit  
**Change type:** Documentation only. No live Supabase query, SQL migration, database, function, policy, test, dependency, merge or deployment changed.

---

## 0. Executive result

A complete read of all nine SQL migration files in the architecture branch reveals a useful existing security pattern and several gaps that matter before adding the Curriculum Evidence Registry.

**Confirmed repository facts**
- The repository contains nine Supabase SQL migration files in the inspected branch.
- The RLS hardening migration revokes privileges on all tables that existed in public at that migration's execution time, then grants selected user operations and broad server-side service_role privileges.
- Later migrations explicitly harden newly created assessment_questions, api_rate_limits and voice_generation_jobs tables.
- The rate-limit restoration migration creates a private schema, revokes schema access from PUBLIC/anon/authenticated, grants private schema usage only to service_role, and keeps its table out of public.
- No ALTER DEFAULT PRIVILEGES statement was found in the nine committed migrations.
- No supabase/tests directory or pgTAP/RLS database test file was found in the inspected repository tree.
- Existing privileged RPC functions are granted to service_role only. The assessment and rate-limit functions are SECURITY INVOKER, not SECURITY DEFINER.

**Critical boundary**
The repository migration files do not reveal the live project's default privileges, exposed schemas, function ACLs, roles, Storage buckets or deployed schema drift. Those require a read-only live Supabase inspection. A Supabase connection is not currently available in this session.

**Decision:** use the private-schema + explicit-grant pattern as a starting point, but do not copy the service_role-only rate-limit pattern blindly for human reviewer workflows. A service_role caller bypasses RLS and is not a human reviewer identity. Reviewer identity must be derived from an authenticated user and checked against a role-grant record inside the authoritative transition boundary.

---

## 1. Migration inventory and security evidence

All nine migration files were inspected:

| Migration | Tables/functions affected | Security observations |
|---|---|---|
| 20261216041131_mindloom_rls_access_hardening.sql | existing public student/admin tables | revokes current public table privileges from anon/authenticated; grants selected columns/operations; service_role gets broad current-table CRUD |
| 20261216041230_mindloom_admin_foreign_key_indexes.sql | indexes only | no new access policy |
| 20261216043000_mindloom_general_subject_sessions.sql | learning_sessions constraint | no new privilege or RLS changes |
| 20261216043500_mindloom_persist_lesson_content.sql | learning_sessions.lesson_content | adds 256 KiB JSONB object constraint and authenticated INSERT column grant |
| 20261216050000_mindloom_assessment_mastery_pipeline.sql | assessment_questions, record_assessment_result | enables RLS; revokes anon/auth; grants service_role; function is SECURITY INVOKER and EXECUTE is restricted to service_role |
| 20261216050500_mindloom_adaptive_recommendations.sql | assessment constraints/function | replaces SECURITY INVOKER function; again grants EXECUTE to service_role only |
| 20261220000000_mindloom_api_rate_limits.sql | public.api_rate_limits, consume_rate_limit | RLS enabled; anon/auth revoked; service_role only; SECURITY INVOKER function |
| 20261222052619_mindloom_voice_generation_jobs.sql | public.voice_generation_jobs | RLS enabled; anon/auth revoked; service_role only |
| 20261222090000_restore_private_api_rate_limit_rpc.sql | private.api_rate_limits, public.consume_rate_limit | private schema denied to public/anon/auth; service_role only; SECURITY INVOKER function uses a constrained search_path and fully qualified private table |

### 1.1 Default-privilege gap

No committed migration contains ALTER DEFAULT PRIVILEGES.

This does **not** prove the live project grants unsafe defaults. Supabase project defaults can vary by project and configuration. Supabase's current RLS documentation warns that existing projects may automatically grant privileges on new public tables to anon, authenticated and service_role; enabling RLS alone does not revoke those grants.

Therefore:
- do not infer live defaults from repository migrations;
- inspect pg_default_acl and effective table/function privileges in the live project;
- every future registry migration must explicitly revoke privileges from PUBLIC, anon and authenticated before adding only required grants;
- do not create registry tables in public merely because existing application tables live there.

References:
- Supabase RLS and default grants: https://supabase.com/docs/guides/database/postgres/row-level-security
- Supabase securing data: https://supabase.com/docs/guides/database/secure-data

### 1.2 Existing hardening migration is point-in-time

REVOKE ALL PRIVILEGES ON ALL TABLES IN SCHEMA public applies to tables that exist when the statement runs. It is not a future-object policy.

The migration does not establish:
- default privileges for future tables;
- default function EXECUTE restrictions for future functions;
- default sequence privileges;
- schema-level restrictions for all future objects.

Later migrations explicitly revoke privileges on new tables/functions, which is the correct safer habit. Registry migrations must repeat explicit object-level ACL hardening and verify the live default ACL configuration.

---

## 2. Existing private-schema pattern

Migration 20261222090000_restore_private_api_rate_limit_rpc.sql provides a useful repository precedent:

1. create schema private;
2. revoke all schema privileges from PUBLIC, anon and authenticated;
3. grant USAGE on private to service_role;
4. create private table;
5. enable RLS;
6. revoke all table privileges from PUBLIC, anon and authenticated;
7. grant CRUD only to service_role;
8. expose one public RPC function;
9. constrain the function search_path;
10. grant EXECUTE only to service_role.

This is appropriate for the current internal rate-limit operation because the API server authenticates the user/request and the RPC is a server-only operation.

**Do not copy this as the reviewer workflow.** If the registry review function is executable only by service_role, Postgres sees a privileged service caller rather than a human reviewer. The server must then carry all actor-authentication and role-enforcement responsibility, and the database function must not trust a caller-supplied reviewer string or actor UUID.

---

## 3. Service-role versus human-review identity

### 3.1 Current API behavior

api/index.py:
- verifies a supplied bearer token by calling Supabase Auth /auth/v1/user;
- uses the publishable key + user JWT for user-scoped REST operations;
- uses SUPABASE_SERVICE_ROLE_KEY or SUPABASE_SECRET_KEY for server-side privileged operations;
- service calls are made without the user's Authorization JWT.

The API currently uses service-role operations for assessment creation/result recording and voice job state. It first authenticates the learner where needed and passes the validated user ID to the server-only RPC.

That pattern is suitable only when the API server is the trusted authorization boundary. It is not evidence that a future registry can trust an arbitrary actor_id argument.

### 3.2 Why service_role cannot be treated as a reviewer

Supabase service_role/secret credentials bypass RLS. RLS policies therefore do not constrain a request executed under service_role.

A registry review transition must establish:
- which human user authenticated;
- which role that user currently holds;
- whether the role applies to this subject/source/edition;
- whether the reviewer is independent from prior reviewers/authors;
- whether the source/page hash and entity version are current;
- whether required evidence and rights state exist.

The database must not infer these properties from a string field in the JSON request.

### 3.3 Three possible identity-boundary designs

**Option A — user-JWT RPC with a tightly scoped function**

- API verifies the Supabase Auth JWT.
- The database request carries the user's JWT, so auth.uid() represents the user.
- A narrowly scoped RPC checks reviewer_role_grants and transition prerequisites.
- If the function must access private tables beyond the caller's direct grants, a carefully designed SECURITY DEFINER function may be needed.
- Any SECURITY DEFINER function must use an empty/fixed safe search_path, fully qualify every relation, explicitly revoke EXECUTE from PUBLIC/anon and grant only to the intended role.
- Function body must derive actor from auth.uid(), never from a caller-supplied reviewer_id.

**Option B — server-authorized service RPC**

- API validates the JWT with Supabase Auth.
- API checks actor and role.
- API calls a service_role-only private RPC with the validated actor ID and request digest.
- RPC independently checks role-grant rows and state prerequisites.
- This is still a trusted-server model: service_role bypasses RLS, so the API process and secret are part of the security boundary.
- Audit must record both authenticated actor and service caller context.

**Option C — dedicated database/worker identity**

- Use a dedicated least-privilege database role or a narrowly scoped worker service for extraction/projection.
- Keep human reviewer requests separate from extraction worker requests.
- Do not give the extraction worker a human role or rights-promotion capability.
- Confirm platform connection-pooling and credential management before choosing this route.

No option is selected in this document. The actual project connection and deployment architecture must be inspected first.

---

## 4. SECURITY DEFINER hazards and requirements

Supabase documentation recommends SECURITY INVOKER by default. SECURITY DEFINER runs with the function owner's privileges; on Supabase the owner may be postgres and can bypass RLS.

A SECURITY DEFINER function can therefore read or mutate rows the caller could not access directly. In an exposed schema it can be callable through the Data API if EXECUTE privileges permit it.

Required controls if any registry SECURITY DEFINER function is proposed:
- prefer SECURITY INVOKER where possible;
- use SET search_path = '';
- schema-qualify all custom relations, functions and types;
- revoke EXECUTE from PUBLIC, anon and authenticated by default;
- grant EXECUTE only to the specific required role;
- verify the function's owner and exposed-schema status;
- derive caller identity from auth.uid() where using a user JWT;
- check reviewer role grants and source scope inside the function;
- do not accept actor identity as a trusted free parameter;
- never let OCR/LLM/worker identities invoke human-promotion functions;
- include direct RPC tests for anon, authenticated non-reviewer, reviewer, stale reviewer and service_role.

Supabase references:
- Database functions / SECURITY DEFINER: https://supabase.com/docs/guides/database/functions
- RLS security-definer patterns: https://supabase.com/docs/guides/database/postgres/row-level-security
- Securing the Data API: https://supabase.com/docs/guides/api/securing-your-api

---

## 5. Registry schema exposure recommendation

### 5.1 Private data schema

Candidate: private.curriculum_* tables, or a dedicated curriculum_private schema.

Keep out of exposed Data API schemas:
- source byte metadata and private object keys;
- rights/license records and legal documents;
- reviewer role grants;
- review event history;
- extraction proposals and unreviewed OCR;
- private page/transcription content.

Do not expose a private schema merely to make REST queries convenient.

### 5.2 Narrow API surface

If the current application remains PostgREST-only:
- choose a reviewed RPC boundary;
- expose only required functions;
- deny direct table CRUD;
- explicitly review function ACLs and search paths;
- test role behavior using the actual JWT/role context.

If the application uses a direct PostgreSQL connection or Edge Function:
- use a dedicated connection/role where feasible;
- keep credentials server-side;
- use least privilege;
- preserve the same state-transition invariants;
- do not create a second competing business-logic implementation.

### 5.3 RLS and grants must be tested separately

For every table and operation:
1. table/schema grant allows or denies the operation;
2. RLS policy allows or denies the target rows;
3. function EXECUTE ACL allows or denies the RPC call;
4. function security mode determines invoker/owner privileges;
5. API authentication determines the identity passed to the database.

A passing RLS policy test does not prove function ACL safety. A denied table grant does not prove a SECURITY DEFINER function is safe.

---

## 6. Existing migration observations that affect the registry

### 6.1 Assessment RPC pattern

record_assessment_result is SECURITY INVOKER, search_path is public, pg_temp, and EXECUTE is granted only to service_role. api/index.py authenticates the learner before the service call and passes the user ID to the RPC.

For the registry, do not blindly reuse the public, pg_temp search_path. The new private-schema functions should prefer an empty search_path and fully qualified references, especially if SECURITY DEFINER is considered.

### 6.2 Rate-limit RPC pattern

The restored consume_rate_limit function:
- is SECURITY INVOKER;
- uses search_path pg_catalog, pg_temp;
- fully qualifies private.api_rate_limits;
- revokes EXECUTE from PUBLIC, anon and authenticated;
- grants EXECUTE to service_role only.

This is a clean server-only function pattern. It is not a human-review authorization pattern.

### 6.3 Current service_role breadth

The initial RLS hardening migration grants SELECT, INSERT, UPDATE and DELETE on all then-existing public tables to service_role. This is broad but server-side. New registry tables should not rely on that broad historical grant as the intended authorization contract. Explicitly grant only what the selected server/RPC path requires.

---

## 7. Required live read-only Supabase inspection

The following queries are a proposed read-only inspection pack. They have not been run. Execute only after the Supabase connection is confirmed and the correct MindLoom project is selected.

### 7.1 Project identity

Capture the project reference and database identity using the connector's project metadata tools. Do not print API secrets, JWTs, connection strings or service-role keys.

### 7.2 Schemas and exposed surfaces

Inspect:
- schemas and schema USAGE grants;
- Supabase Data API exposed schemas configuration;
- tables, views, materialized views and foreign tables;
- functions, language, owner, security mode, search_path and EXECUTE ACL;
- extensions that affect RLS, storage or GraphQL exposure.

### 7.3 Table security

For every table:
- relrowsecurity and relforcerowsecurity;
- owner;
- grants for PUBLIC, anon, authenticated and service_role;
- RLS policies and roles/commands;
- indexes, constraints and foreign keys.

### 7.4 Default privileges

Inspect pg_default_acl for:
- tables;
- sequences;
- functions;
- each object-creating role and schema.

This is mandatory because no ALTER DEFAULT PRIVILEGES statement appears in the repository migration set.

### 7.5 Storage

Inspect:
- bucket IDs and public/private flags;
- storage.objects grants and policies;
- bucket-specific object policies;
- upload/download/list/update/delete policy scope;
- existing object path conventions;
- signed URL usage if observable.

Do not list or download private source content as part of the first inventory.

### 7.6 Drift reconciliation

Compare live table/function/policy inventory against all nine repository migrations. Report:
- applied migration versions;
- missing migrations;
- out-of-band schema changes;
- policies/grants not represented in Git;
- database objects not represented in migrations.

Do not apply, repair, drop or alter any object during this audit.

---

## 8. Database security test matrix required before implementation

| Actor | Read private registry | Submit extraction | Submit review event | Promote claim | Change rights |
|---|---:|---:|---:|---:|---:|
| anon | deny | deny | deny | deny | deny |
| authenticated learner | deny | deny | deny | deny | deny |
| source custodian | scoped | no direct promotion | source review only | no | no |
| extraction worker | scoped input/output only | allow proposal | deny | deny | deny |
| Physics SME | assigned evidence | deny | semantic review | only with other required roles | no |
| Bangla reviewer | assigned evidence | deny | language review | only with other required roles | no |
| metrology reviewer | assigned unit evidence | deny | unit review | only with required roles | no |
| rights reviewer | scoped rights evidence | deny | rights review | rights activation only with second actor | no self-grant |
| registry admin | audited operational metadata | no implicit approval | no bypass | no bypass | no bypass |
| service_role | bypasses RLS by design | server-only | server-only RPC only | server authorization required | server authorization required |

The matrix is a proposed policy. The exact role model and least-privilege grants need owner/security approval.

Required adversarial tests:
- function callable by PUBLIC/anon unexpectedly;
- authenticated user calls RPC with another actor UUID;
- reviewer uses revoked role grant;
- source custodian attempts final source promotion;
- same actor claims two reviewer roles;
- service_role call has no verified human actor;
- stale entity version races a second reviewer;
- duplicate idempotency key with same/different payload;
- search_path object-shadowing attempt;
- table grant exists but RLS denies;
- RLS policy exists but table grant denies;
- view/function exposes rows through owner privileges;
- default privileges unexpectedly grant a new table/function;
- private schema accidentally appears in exposed schemas.

No tests were written or run.

---

## 9. P0 findings and remediation order

1. **Live default privileges unknown:** inspect pg_default_acl before creating any registry table/function.
2. **No database RLS test suite found in repository:** design pgTAP/role-impersonation tests before migrations.
3. **Service-role identity ambiguity:** never treat service_role as the human reviewer.
4. **Function ACL risk:** revoke default PUBLIC EXECUTE for privileged registry functions and grant narrowly.
5. **SECURITY DEFINER risk:** fixed empty search_path, fully qualified references, explicit execute ACL, actor/role checks.
6. **Private schema exposure unknown:** inspect actual Data API exposed schemas and function reachability.
7. **Storage policies unknown:** inspect private/public bucket configuration and storage.objects policies before source upload.
8. **Migration drift unknown:** reconcile live schema with the nine committed migrations before planning DDL.

---

## 10. Current evidence state

| Item | State |
|---|---|
| Nine committed migration files inspected | COMPLETE |
| ALTER DEFAULT PRIVILEGES in repository migrations | NOT FOUND |
| Private schema precedent | FOUND in rate-limit restoration migration |
| Existing server-only RPC grants | FOUND |
| Existing SECURITY DEFINER in inspected migrations | NONE |
| Existing RLS test directory in repository tree | NOT FOUND |
| Live pg_default_acl | NOT INSPECTED |
| Live schema/table grants/RLS | NOT INSPECTED |
| Live function ACL/search_path | NOT INSPECTED |
| Live exposed schemas | NOT INSPECTED |
| Live Storage buckets/policies | NOT INSPECTED |
| Registry role/RPC design | PROPOSED, NOT APPROVED |
| SQL migration | NOT AUTHORED |
| Database mutation | NONE |

---

## 11. Next research sequence

1. Connect the Supabase plugin to the exact MindLoom project so the live inventory can be read without guessing.
2. Run only read-only project identity, schema, grants, RLS, policy, function ACL/search_path, default ACL and Storage metadata queries.
3. Reconcile actual state with the nine committed migrations and report drift.
4. Select the human reviewer identity model: user-JWT RPC, server-authorized service RPC, or dedicated DB role.
5. Formalize private schema and narrow function exposure.
6. Design pgTAP tests and migration preflight assertions.
7. Only after owner approval, write additive migration files and test them in a non-production branch/database.

**No production SQL or migration should be written before the live schema and default privileges are inspected.**

---

## 12. References

### Repository migrations

- [RLS hardening](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/supabase/migrations/20261216041131_mindloom_rls_access_hardening.sql)
- [Assessment pipeline](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/supabase/migrations/20261216050000_mindloom_assessment_mastery_pipeline.sql)
- [Adaptive recommendations](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/supabase/migrations/20261216050500_mindloom_adaptive_recommendations.sql)
- [Rate limit migration](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/supabase/migrations/20261220000000_mindloom_api_rate_limits.sql)
- [Voice jobs](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/supabase/migrations/20261222052619_mindloom_voice_generation_jobs.sql)
- [Private rate-limit RPC](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/supabase/migrations/20261222090000_restore_private_api_rate_limit_rpc.sql)
- [API authentication and service calls](https://github.com/boni321th-cyber/MindLoom-user/blob/docs/mindloom-architecture-plan/api/index.py)

### Official platform documentation

- Supabase RLS: https://supabase.com/docs/guides/database/postgres/row-level-security
- Supabase database functions: https://supabase.com/docs/guides/database/functions
- Supabase securing the Data API: https://supabase.com/docs/guides/api/securing-your-api
- Supabase securing data: https://supabase.com/docs/guides/database/secure-data
- Supabase Storage access control: https://supabase.com/docs/guides/storage/security/access-control
- PostgreSQL row security: https://www.postgresql.org/docs/current/ddl-rowsecurity.html

**Final status:** IN_RESEARCH / DRAFT. The repository's migration security patterns and gaps are documented. The actual Supabase project configuration remains unknown until a read-only connector inspection is possible. No code, database, tests, dependencies, merge or deployment changed.
