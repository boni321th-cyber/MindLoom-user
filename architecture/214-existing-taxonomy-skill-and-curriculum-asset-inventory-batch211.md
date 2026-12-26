# Existing Taxonomy, Skill and Curriculum Asset Inventory

**Document ID:** MINDLOOM-ARCH-ASSET-214  
**Research batch:** 211  
**Status:** IN_RESEARCH / DRAFT — repository asset inventory only  
**Source baseline:** main HEAD 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Scope:** current main tree paths containing topic/taxonomy/skill/curriculum/concept/subject/assessment terms, plus source/docs/tests inspected directly.

## 1. Executive finding

The repository has meaningful subject metadata, teaching guidance and temporary evaluation prompts, but this audit did not find a published, versioned 25-subject learner skill graph or persistent topic/concept curriculum.

Existing assets fall into four distinct categories:
1. engine registry and capability declarations;
2. AI subject-specific teaching guides;
3. ephemeral benchmark prompt sets;
4. learner assessment/mastery persistence schema.

None is equivalent to a governed curriculum/skill ontology. The system should not claim that its 145 benchmark prompts, 55 deterministic execution cases or 25 teaching guides constitute a topic taxonomy.

## 2. Existing assets found

### 2.1 Subject registry and engine declarations

- src/engines/global_core.py: _ENGINE_MODULES maps 25 canonical subject IDs to lazy engine modules; aliases normalize user labels.
- src/engines/demand_driven_subject_engine.py: CapabilitySpec contains capability ID, description, loader, required field names and version. It does not define learner skills, topic hierarchies, prerequisites or assessment objectives.
- src/engines/cross_discipline_capabilities.py: shared registration map declares 31 deterministic capability handlers for 11 subject engines. These are computational capabilities, not curriculum topics.
- src/engines/capability_catalog.py: exposes declarations and manifest hash. It is not a skill graph.
- src/engines/concepts.py: a small legacy lesson-step data-shape helper; no concept ontology or taxonomy is present.
- src/engines/graph_topic.py: graph-topic lesson helper for equation-like input; not a curriculum topic graph.

### 2.2 Teaching guidance

- src/ai_engine.py contains _SUBJECT_GUIDE for every registered subject.
- tests/test_subject_teaching_guides.py asserts guide coverage equals all 25 GlobalCore subjects and checks that guidance is injected into Bengali and English lesson prompts.
- Guides are prompt-level domain constraints and teaching-method hints. They are not versioned learner competencies, skill IDs, assessment blueprints or prerequisite graphs.

### 2.3 Ephemeral topic/lesson benchmark

- tests/subject_topic_benchmark.py contains TOPIC_CASES and ADDITIONAL_SUBJECT_CASES for all 25 subject contexts, plus sequence stress cases.
- tests/test_subject_topic_quality.py requires at least six distinct prompts for every subject and checks that benchmark prompts are not ingested as persistent curriculum.
- The benchmark exercises AIEngine.generate_lesson; it explicitly records subject_engine_executed_for_lesson=false.
- The benchmark is an evaluation fixture, not a learner-facing curriculum, topic database, skill map or approved knowledge source.
- docs/SUBJECT_FIRST_ENGINE_ARCHITECTURE.md reports 145 ephemeral prompts across 25 subject contexts and describes the human expert rubric. It explicitly says this does not establish learning gain.

### 2.4 Execution matrix and engine documentation

- docs/SUBJECT_ENGINE_EXECUTION_MATRIX.md describes 55 deterministic capability calls across 25 engines, temporary fixtures and their limitations.
- docs/SUBJECT_FIRST_ENGINE_ARCHITECTURE.md contains a capability inventory and safety/assurance notes, but some entries are stale relative to current code.
- docs/CROSS_SUBJECT_DIAGNOSTIC_REASONING.md describes topic-independent evidence-gated diagnostic reasoning; it explicitly says no topic/chapter/misconception catalog should be embedded in engines.

### 2.5 Assessment and learner persistence

- Supabase migrations define learning_sessions, assessment_questions, assessment_attempts, skill_mastery, error_patterns and learning_recommendations.
- These tables store subject/topic_key/skill_key as string fields, but no canonical skill graph or skill-version registry was found in the inspected migrations.
- Current assessment skill_key is derived from a caller-provided value or topic_key; it is not validated against a governed skill registry.
- The assessment schema stores question-level error codes and raw correct/attempt aggregates; it does not persist a versioned skill definition or prerequisite graph.

## 3. Stale or conflicting documentation

### 3.1 docs/SUBJECT_ENGINE_BATCH_STATUS.md

Its opening production-engine section says only Mathematics, Physics and Chemistry are dedicated engines, and GlobalCore instantiates only those three. Later in the same document, an appended correction states that GlobalCore registers 25 dedicated modules.

The opening claims are stale and contradict current source. This document needs a coherent full rewrite or an explicit archival label; appending corrections is insufficient because readers can still rely on the incorrect opening section.

### 3.2 docs/SUBJECT_FIRST_ENGINE_ARCHITECTURE.md

The capability table correctly records 25 engine IDs, but its descriptions for the 11 later subjects say "None beyond shared source-grounded retrieval." Current source now registers 31 deterministic capabilities across those 11 subjects. The table is therefore stale in those rows.

The same doc's top-level architecture claims and later additions are not fully reconciled with current source. It should be updated from the 58-ID source inventory only after capability IDs, validation and routing status are separately represented.

### 3.3 Avoid documentation drift

Create a generated capability inventory from source manifests and keep:
- declared;
- directly tested;
- router-selectable;
- validator-covered;
- independently verified;
- resource-benchmarked;
- pedagogically evaluated
as separate columns.

Do not manually copy capability tables into multiple docs without an automated parity check.

## 4. What does not currently exist in the inspected tree

No evidence found for:
- canonical topic or chapter graph for 25 subjects;
- stable concept IDs;
- stable learner skill IDs with versioning;
- prerequisite_of graph or DAG validator;
- concept-to-skill mappings;
- skill-to-assessment objective registry;
- assessment rubric registry with versions;
- item-to-skill evidence mappings;
- Bangla/English skill equivalence registry;
- external curriculum/standard framework importer;
- skill graph governance/reviewer workflow;
- graph migration or historical skill-ID supersession map.

This is a bounded static tree/source inspection, not a proof that no relevant data exists in an external account or undocumented database. No live Supabase query or external curriculum import was performed.

## 5. Critical semantic distinctions

- Subject ID: broad domain identity (25 engines).
- Capability ID: callable operation such as linear_equation or financial_ratios.
- Concept ID: stable knowledge concept identity.
- Skill ID: observable learner competency.
- Topic key: current session label/string; not guaranteed to be a governed concept.
- Benchmark prompt: temporary evaluation input; not curriculum.
- Knowledge passage: reviewed source content; not necessarily a learning objective.
- Assessment item: a question artifact; not a skill definition.
- Mastery score: current raw accuracy aggregate; not a validated skill-state probability.

These identifiers must not be substituted for one another.

## 6. Recommended next artifact sequence

1. Fix stale docs from generated source inventory (documentation-only).
2. Define the external 25-subject framework envelope and stable ID/version rules.
3. Inventory existing session topic_key and skill_key values from an authorized read-only database snapshot before defining migration.
4. Design skill/concept nodes and typed relation schema.
5. Define prerequisite DAG validation and publish workflow.
6. Create per-subject assessment blueprint ownership and evidence criteria.
7. Map current benchmark prompts only as candidate evaluation stimuli; do not convert them automatically into curriculum.
8. Create item-to-skill mapping only after human review.
9. Build historical ID migration and deprecation rules.
10. Only then implement a learner-facing topic/skill browser.

## 7. No invented taxonomy rule

Do not generate a fake 25-subject curriculum to fill the gap. Do not seed sample topics as real curriculum. The first version of the graph must be evidence-backed by an approved curriculum framework or a reviewed subject expert. Unknown or unreviewed subject areas remain unpopulated/under development, not fabricated.

## 8. Required acceptance checks

- Source-derived 25 subject IDs and 58 capability IDs match docs.
- Benchmark fixtures remain clearly ephemeral and never persist as curriculum.
- No engine module imports a curriculum/topic tree.
- No benchmark prompt becomes a learner skill automatically.
- Stale docs are corrected or archived.
- Existing session topic_key and skill_key data is inventoried before any schema migration.
- A skill graph is not declared complete until all 25 frameworks have reviewed content, IDs, prerequisite checks, assessment mapping and governance owner.

## 9. Next batch

Batch 212 — reconcile the stale subject-engine documentation and produce a single source-generated documentation strategy; then audit all existing subject guide content for claims/safety coverage without turning prompt prose into curriculum. No source implementation or taxonomy data seeding before approval.

**No code, tests, prompts, benchmark fixtures, database, migration, merge or deployment changed.**
