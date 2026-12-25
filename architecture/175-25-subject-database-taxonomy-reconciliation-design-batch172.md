# 175 — 25-Subject Database Taxonomy Reconciliation Design (Batch 172)

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 172 — safe migration and taxonomy source-of-truth design  
**Document ID:** MINDLOOM-SUBJECT-DB-TAXONOMY-175  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — migration design only; no SQL authored/applied  
**Source baseline:** main at 56bb17cee4f6416a10aa33e1bd8664a921ac86aa  
**Parent:** architecture/174  
**Research date:** 2026-12-25  
**Change type:** Documentation only. No schema, SQL, migration, data or deployment changed.

---

## 0. Decision

The API and database must share the same 25 subject keys plus the reserved general subject. The current 14-value CHECK constraints are inconsistent with the API's 25-subject contract and block authenticated persistence for the 12 newer subjects.

The migration must update all subject-bearing tables in one reviewed schema change. Do not map new subjects to general and do not modify existing student records to hide the mismatch.

The original database schema is absent from this repository. Therefore, the migration cannot be safely written/applied until a read-only live schema and distinct-value audit is complete.

---

## 1. Canonical subject key set

### 1.1 Product subject keys (25)

1. mathematics
2. physics
3. chemistry
4. biology
5. geography
6. ict
7. statistics
8. economics
9. bangla
10. english
11. electronics
12. astronomy
13. music
14. history
15. computer_science
16. business_management
17. accounting_finance
18. psychology
19. sociology_anthropology
20. political_science
21. philosophy_ethics
22. law
23. engineering
24. health_sports_science
25. arts_design

Reserved non-engine context:
- general

Do not count general as a 26th Subject Engine. It is the automatic/general lesson context.

### 1.2 Current database set

The migrations permit 13 legacy subject keys plus general. They omit the 12 keys from history through arts_design listed above.

The same older list is repeated in six CHECK constraints, so drift can recur if only one table is updated.

---

## 2. Tables that must be reconciled

At minimum:
- public.learning_sessions;
- public.assessment_questions;
- public.assessment_attempts;
- public.skill_mastery;
- public.error_patterns;
- public.learning_recommendations.

Also inspect:
- public.activity_events;
- any curriculum/evidence tables added outside the repository;
- any other table with a subject column.

Do not assume the six known tables are the complete set until information_schema.columns and pg_constraint have been inspected live.

---

## 3. Read-only preflight before migration

Run only after connecting to the correct Supabase project. These are query designs, not executed SQL.

### 3.1 Inventory all subject columns

Inspect information_schema.columns for every public/private table with a column named subject.

Record:
- schema/table/column;
- data type;
- nullability;
- default;
- generated/identity state.

### 3.2 Read all subject constraints

Inspect pg_constraint and pg_get_constraintdef for every CHECK and FK involving subject. Record exact constraint names and definitions.

### 3.3 Distinct value scan

For every subject-bearing table, collect:
- distinct subject values;
- row count per subject;
- null count;
- unexpected casing/whitespace;
- values not in the approved 25 + general set.

The migration must stop if an unexpected value exists. Do not silently rewrite it.

### 3.4 Existing data compatibility

Verify:
- all current values are allowed;
- no table has orphaned/legacy subject values;
- all subject values use canonical lowercase keys;
- FK/index changes will not lock large tables beyond the accepted maintenance window.

---

## 4. Database source-of-truth options

### Option A — repeat generated CHECK constraints

Pros:
- smallest schema change;
- no extra table or RLS policy;
- direct validation on each row;
- easy to backport.

Cons:
- same 26-value list repeated across six constraints;
- future drift is likely;
- migration/code parity requires an automated test.

If chosen:
- generate all six CHECK constraints from one reviewed list in the migration source;
- add a test that parses the six constraint definitions and compares them with the API subject enum;
- never update only one table.

### Option B — subject_catalog table with foreign keys

Pros:
- one database subject-key source;
- adding a subject is a single controlled catalog migration;
- can store enabled/retired state and display metadata separately from engine readiness;
- all subject-bearing tables can reference the same key.

Cons:
- new table, grants, RLS and lifecycle must be secured;
- existing rows require FK validation;
- catalog administration must be controlled;
- app code still needs parity validation against GlobalCore.subjects.

If chosen:
- keep catalog access server-side or read-only to the intended role;
- no user-controlled subject creation;
- seed the approved 25 plus general;
- add FKs as NOT VALID, then validate after distinct-value preflight;
- prohibit deletion of keys referenced by historical learning data;
- model engine readiness separately from subject existence.

### Option C — shared SQL validation function

Pros:
- one reusable function for CHECK constraints;
- less repeated literal list.

Cons:
- changing function body does not automatically revalidate existing rows;
- function ACL/search_path and immutability become part of the integrity contract;
- more difficult to introspect than a simple table/FK.

This is not preferred unless the database team has a clear function-versioning discipline.

### Decision still required

Do not choose a schema pattern solely for convenience. If subject availability must be dynamically enabled/disabled, Option B may justify its complexity. If taxonomy is release-managed and changes rarely, Option A plus a drift test may be safer and simpler.

---

## 5. Migration safety sequence

After live read-only preflight and owner approval:

1. Freeze the exact 25+general key list and version.
2. Confirm all existing subject values are in that set; stop on any unexpected value.
3. Add/seed the subject registry if Option B is chosen.
4. Replace all six subject CHECK constraints or add all six FKs in one migration.
5. Keep historical rows unchanged.
6. Validate constraints explicitly.
7. Add an automated migration test that asserts all six tables accept all 26 values and reject one unknown value.
8. Add API integration tests for authenticated lesson persistence across all 25 subjects.
9. Add assessment generation/submission/mastery tests across all 25 subjects.
10. Verify activity_events subject values and any other subject-bearing tables.
11. Re-run RLS/grant/default-ACL tests; a taxonomy migration must not widen table access.
12. Deploy API and database in a compatible order with rollback strategy.

The migration must be additive and reversible where possible. Do not drop or recreate student data.

---

## 6. API/database parity tests

### 6.1 Subject key parity

At CI time:
- parse or import the API's allowed subject set;
- compare it to the expected canonical subject manifest;
- assert exactly 25 engine subject keys;
- assert general is the only reserved non-engine key;
- assert no aliases such as math are stored instead of mathematics.

### 6.2 Persistence tests

For each of the 25 subject keys:
- authenticated /api/lesson creates a session;
- session.subject equals the requested canonical key;
- lesson_content is persisted;
- activity event records the same subject;
- session is retrievable by its owner only.

### 6.3 Assessment tests

For each of the 25 subjects:
- generate_assessment reads the learner's own session;
- assessment_questions insert succeeds;
- submit_assessment writes attempt and mastery;
- error_patterns and recommendations use the same subject key;
- another user cannot read or submit that question.

### 6.4 Negative tests

- unknown subject rejected at API boundary;
- unknown subject rejected by database constraint/FK;
- reserved general context works;
- no fallback silently rewrites an unknown subject to general;
- null/uppercase/whitespace subject keys follow explicit policy.

---

## 7. Rollout and rollback

Recommended rollout:
1. Read-only live schema/value scan.
2. Approve subject taxonomy and table list.
3. Apply database migration in a controlled window.
4. Run direct PostgREST insert/read checks using test accounts.
5. Deploy/enable API paths only after schema is compatible.
6. Verify all 25 subjects and assessment persistence.
7. Monitor constraint failures and 4xx/5xx rates.

Rollback:
- do not roll back by deleting rows;
- if API rollback is needed, keep database constraints broad enough for existing rows;
- if a subject key is later retired, mark it unavailable for new lessons but preserve historical rows;
- never map historical subjects to general to satisfy a rollback.

---

## 8. Non-decisions

- No choice between CHECK constraints and subject_catalog is approved.
- No migration SQL is authored.
- No live subject values were read.
- No database mutation was performed.
- No API subject was remapped.
- No user data was changed.

**Final status: IN_RESEARCH / DRAFT.** The 25-vs-14 mismatch is clear in repository source, but the safe migration must wait for live read-only schema/value inspection and an owner decision on the database subject registry pattern.
