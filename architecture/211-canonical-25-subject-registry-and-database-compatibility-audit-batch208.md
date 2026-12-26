# Canonical 25-Subject Registry & Database Compatibility Audit

**Document ID:** MINDLOOM-ARCH-TAXONOMY-211  
**Research batch:** 208  
**Status:** IN_RESEARCH / DRAFT — taxonomy and migration design only  
**Source baseline:** main HEAD 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Companion:** 210 — learner persistence, assessment and diagnostic evidence audit.

## 1. Executive finding

GlobalCore defines exactly 25 dedicated subject engines. The API LessonRequest accepts those 25 plus general/science. However, database subject CHECK constraints inspected in migrations contain only 13 subject IDs plus general.

This is more severe than the prior Batch 207 wording implied: the learning_sessions table itself has the restricted subject constraint. Therefore, authenticated lessons for 12 newer subjects can be generated but fail when _create_lesson attempts to persist the learning session. The same 12 subjects are also unavailable to assessment/mastery persistence.

The 12 missing IDs are:
history, computer_science, business_management, accounting_finance, psychology, sociology_anthropology, political_science, philosophy_ethics, law, engineering, health_sports_science, arts_design.

This is a verified repository migration-definition mismatch. It is not proof that the live Supabase project has or has not applied those migrations; no live database was queried.

## 2. Canonical engine subject inventory

GlobalCore._ENGINE_MODULES is the source currently defining the 25 dedicated subject factories:

1. astronomy
2. bangla
3. biology
4. chemistry
5. economics
6. electronics
7. english
8. geography
9. ict
10. mathematics
11. music
12. physics
13. statistics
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

Global AI contexts general and science are not additional subject engines. Aliases such as math, geo, business, accounting, politics, health and arts resolve to canonical subject IDs and must not be stored as canonical values.

## 3. API taxonomy parity

api/index.py LessonRequest subject regex accepts:
- general;
- all 25 subject IDs;
- science.

The API therefore advertises a wider persistence-capable subject set than the SQL constraints in the checked-in migration history.

GlobalCore uses a Python dictionary. The API maintains a separate handwritten regex. Database migrations repeat another handwritten list. Frontend selection values are also application-level state. These are independent policy copies and can drift.

## 4. Database constraint inventory

Static scan of all 10 SQL migration files found the relevant subject CHECK constraints in:

| Migration | Table(s) | Subject set |
|---|---|---|
| 20261216043000_mindloom_general_subject_sessions.sql | learning_sessions | 13 subject IDs + general |
| 20261216050000_mindloom_assessment_mastery_pipeline.sql | assessment_attempts, skill_mastery, error_patterns, learning_recommendations | 13 subject IDs + general |
| 20261216050500_mindloom_adaptive_recommendations.sql | assessment_questions | 13 subject IDs + general |

The 13 IDs currently allowed are:
mathematics, physics, chemistry, biology, geography, ict, statistics, economics, bangla, english, electronics, astronomy, music.

The same 12 newer engine subjects are missing from all six table constraints:
- learning_sessions;
- assessment_questions;
- assessment_attempts;
- skill_mastery;
- error_patterns;
- learning_recommendations.

The RLS hardening migration also explicitly grants authenticated users access to selected learner tables and service_role access to all tables. New receipt/evidence tables must receive their own deliberate RLS/grant/policy review; do not assume existing table policies cover them.

## 5. End-to-end consequence

For an authenticated request with one of the 12 missing subjects:
1. API request validation accepts the subject.
2. GlobalCore recognizes the subject.
3. Lesson generation can proceed.
4. _create_lesson attempts to insert learning_sessions with that subject.
5. The checked-in learning_sessions_subject_check rejects the value if the migration is applied as written.
6. Session creation may fail after lesson generation; assessment cannot be reliably attached to a persisted session.
7. Even if session constraints are corrected alone, assessment_questions and mastery-related constraints still reject the subject.

The exact exception handling and transaction behavior should be tested in staging. Do not claim a user-facing failure message without a live or test reproduction.

Guest lesson generation is separate: it does not persist a student session in the normal _create_lesson path. Preserve this behavior.

## 6. Recommended single-source taxonomy contract

Do not make another manually maintained list. Define one version-controlled canonical subject registry artifact, for example a structured JSON/YAML contract, containing:
- canonical subject ID;
- display label and localized labels;
- engine module/factory reference;
- lifecycle state;
- aliases;
- taxonomy version;
- assessment-enabled flag;
- persistence-enabled flag;
- migration compatibility state;
- deprecation/alias sunset policy.

Generate or verify from that artifact:
1. GlobalCore factory-map parity;
2. API Pydantic validation;
3. QuestionRouter allowed-subject policy;
4. frontend subject selector options/types;
5. capability manifest subject binding;
6. SQL migration CHECK values or a normalized subject registry/FK;
7. tests and documentation.

The generated SQL must be committed as a versioned migration. Build-time parity tests should compare generated subject IDs against each code surface and fail if any set differs.

### CHECK constraint vs subject registry table

Option A — generated CHECK constraints:
- simple, explicit, fast and compatible with current schema;
- each taxonomy update requires a reviewed migration;
- all duplicated values are generated from the same artifact and checked in CI.

Option B — normalized subject_catalog table + foreign keys:
- database owns allowed values and metadata;
- all subject-bearing tables reference subject_catalog;
- adding a subject can be a controlled data migration;
- still requires a synchronized application contract and safeguards against unsupported engine IDs.

Recommendation: for the immediate correction, use generated CHECK constraints to minimize schema redesign. Evaluate a normalized subject_catalog only as a separate migration proposal after current schema inventory and RLS tests. Do not introduce runtime database lookups into every lesson request merely to avoid a small static registry.

## 7. Safe migration plan

### Stage 0 — verify live state
- inspect Supabase migration history and current constraint definitions through authorized read-only access;
- compare actual production/staging constraints to repository migrations;
- count existing subject values in each affected table;
- identify orphaned or unknown subject IDs;
- confirm migration order and any hotfixes.

This stage was not performed in this research batch.

### Stage 1 — additive taxonomy contract
- create canonical subject registry artifact on an implementation branch after approval;
- generate expected lists for Python/API/frontend/SQL;
- add parity tests before changing production constraints.

### Stage 2 — migration rehearsal
- create a new migration that replaces constraints on all six affected tables;
- use one consistent ordered list of 25 canonical subject IDs plus general where appropriate;
- decide explicitly whether science is allowed as a persisted subject; current engine context says science is global AI, not one of the 25 dedicated engines;
- run migration against a disposable database with current schema and realistic fixture rows;
- verify old rows remain valid and new subject IDs insert successfully;
- verify invalid subject IDs still fail;
- verify rollback/restore procedure and lock duration.

### Stage 3 — RLS and application integration
- run authenticated owner read/write tests for learning_sessions;
- verify assessment_questions remains service-role-only and cannot be read directly by anon/authenticated;
- verify service RPC can only update the caller-owned question/session pair;
- ensure service_role is not exposed to the browser;
- ensure frontend subject options are exactly the intended canonical values;
- verify guest lesson creates no persistent learner record.

### Stage 4 — rollout
- stage migration first;
- deploy compatible API after schema is ready, or use a carefully designed compatibility window;
- monitor insert errors grouped by subject;
- rollback API to old accepted set only if necessary, while retaining forward-compatible database values;
- do not run destructive rollback that deletes learner records.

## 8. Mastery data model correction

The current mastery_score is cumulative raw accuracy. Do not rename it silently or treat it as a calibrated estimate.

Proposed additive model:
- raw_accuracy = correct_count / attempts_count;
- evidence_count and effective_evidence_count;
- item_quality / answer_key assurance;
- skill mapping and skill definition version;
- calibrated_mastery_estimate (nullable until model is approved);
- uncertainty/confidence interval;
- model_id and model_version;
- last_observation_at;
- evidence_provenance references.

Keep legacy mastery_score as a compatibility alias for raw accuracy during a migration window, with clear API/UI labelling. Do not initialize a calibrated estimate to 100/0 after one answer.

### Evidence weighting
Only count an observation toward calibrated mastery when:
- assessment item answer key has passed its verification policy;
- the item is mapped to one stable skill;
- the learner response is associated with an authenticated learner or explicitly ephemeral guest context;
- no duplicate submission exists;
- item difficulty and scoring semantics are known;
- contradictory/ambiguous evidence is retained rather than overwritten.

BKT requires per-skill latent mastery, slip/guess parameters and learning transition assumptions. FSRS schedules review intervals and should not be described as a correctness model. Neither should be enabled merely because the database field is named mastery_score.

## 9. Required tests

Taxonomy:
- all 25 engine IDs appear exactly once;
- API accepts 25 plus intended global subjects;
- aliases normalize to canonical IDs;
- frontend selector options equal approved IDs;
- all six SQL constraints match the registry;
- unsupported subject is rejected consistently at every boundary.

Persistence:
- authenticated session creation for all 25 subjects;
- assessment question creation for all 25 subjects;
- assessment result/mastery/error/recommendation writes for all 25 subjects;
- guest flow does not write a learner session;
- RLS prevents cross-user access;
- no unsupported IDs can be written through service-role endpoints.

Migration:
- upgrade from actual current schema;
- preserve all existing rows and foreign keys;
- no destructive data rewrite;
- verify constraint names and validation status;
- staging load/lock test;
- rollback procedure rehearsed.

## 10. Correction to Batch 207

Batch 207 stated that lesson generation/session persistence could accept a subject while later assessment constraints rejected it. The fuller migration scan shows the learning_sessions constraint is also limited to 13 subjects plus general. Corrected statement: for the 12 newer subjects, the repository's checked-in migration definitions can block authenticated session persistence itself, before assessment generation. This correction supersedes the earlier implication that sessions were already unrestricted.

## 11. Current status

- Source inventory: complete for the 25 GlobalCore subject IDs and 10 checked-in migration files.
- Live Supabase state: not inspected.
- Existing production row distribution: unknown.
- Migration rehearsal: not run.
- Code/tests/migrations/database: unchanged.

No source code, SQL migration, database, tests, dependency, merge or deployment changed.

## 12. Next batch

Batch 209 — audit assessment item-quality and mastery-model design: reliable item evidence contract, deterministic answer-key verification classes, uncertainty-aware learner evidence model, staged migration from raw accuracy to calibrated mastery, and all 25 subject skill-mapping requirements. No code or database changes before explicit approval.
