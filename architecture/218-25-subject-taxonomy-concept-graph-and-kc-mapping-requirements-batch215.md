# 25-Subject Taxonomy, Concept Graph & Knowledge-Component Mapping Requirements

**Document ID:** MINDLOOM-ARCH-TAXONOMY-218  
**Research batch:** 215  
**Status:** IN_RESEARCH / DRAFT — repository audit and taxonomy design requirements; no taxonomy content imported or implemented  
**Source baseline:** main HEAD 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443; application source unchanged from 56bb17cee4f6416a10aa33e1bd8664a921ac86aa.

## 1. Executive finding

The repository has 25 registered subject engines and 25 subject-specific teaching guides, but it does not currently contain a canonical curriculum taxonomy or concept/knowledge-component graph.

Verified:
- GlobalCore registers 25 subject engines.
- AIEngine has subject-specific teaching guidance for all 25.
- tests/subject_topic_benchmark.py contains ephemeral prompt fixtures for 25 subjects.
- tests/test_subject_topic_quality.py verifies at least six distinct prompts per subject and asserts they are not persisted as knowledge.
- src/engines/concepts.py is only a legacy lesson-step data-shape helper, not a concept model.
- src/engines/graph_topic.py recognizes mathematical graph-expression inputs; it is not a general topic taxonomy.
- learning_sessions.topic_key and assessment skill_key are normalized text slugs, not canonical concept IDs.
- No taxonomy table, versioned concept graph, prerequisite graph, curriculum overlay or dynamic topic discovery service was found.

Therefore 25 engines + 25 teaching guides + 25 benchmark prompt sets do not equal a complete 25-subject taxonomy.

## 2. Canonical 25 subject roots

The taxonomy must include exactly these stable subject IDs as its top-level roots:

1. accounting_finance
2. arts_design
3. astronomy
4. bangla
5. biology
6. business_management
7. chemistry
8. computer_science
9. economics
10. electronics
11. engineering
12. english
13. geography
14. health_sports_science
15. history
16. ict
17. law
18. mathematics
19. music
20. philosophy_ethics
21. physics
22. political_science
23. psychology
24. sociology_anthropology
25. statistics

General and science remain global AI contexts, not additional subject engines or taxonomy roots. A topic may have cross-subject relationships without duplicating its canonical identity.

## 3. Recommended conceptual model

Use an externally versioned knowledge organization system:

- Subject
- Domain
- Topic
- Subtopic
- Concept
- LearningObjective
- KnowledgeComponent (KC)
- AssessmentBlueprint

These are not required to form a single rigid tree. A concept can have multiple broader contexts and cross-disciplinary links.

### 3.1 Separate graph relations

- hierarchy: broader/narrower;
- prerequisite: concept A must be understood before concept B;
- related: associative/cross-disciplinary;
- teaches: lesson objective teaches concept/KC;
- assesses: assessment item measures objective/KC;
- uses_capability: concept/task can use one or more engine capabilities;
- curriculum_maps_to: concept/objective maps to a jurisdiction/board/grade syllabus node.

Prerequisite edges must be acyclic within a published taxonomy version. Related/cross-disciplinary edges may be cyclic.

### 3.2 Concept vs Knowledge Component

A Concept is a stable domain idea, such as conservation of momentum.

A KnowledgeComponent is a narrower learnable skill or rule that can be evidenced by a specific assessment, such as:
- identify the system boundary;
- apply momentum conservation to a one-dimensional collision;
- distinguish elastic from inelastic collision.

BKT should normally track a KC or tightly scoped skill, not an entire broad topic. A topic may contain many concepts and KCs. Do not infer one mastery state for the entire topic from one MCQ.

### 3.3 Capability mapping stays external

Topic/concept/KC to capability mapping is a versioned many-to-many relation. Subject engines receive:
- subject_id;
- concept_id/KC IDs;
- learner question;
- validated structured inputs;
- curriculum context when explicitly selected.

Engines do not contain topic lists, chapter trees, syllabus names or topic-specific handlers. Capability IDs remain topic-independent.

## 4. Taxonomy node schema

Recommended node fields:
- node_id (stable opaque ID);
- node_type;
- subject_id;
- canonical_code (optional stable code);
- status (draft, reviewed, published, deprecated, retired);
- labels by language tag;
- definition;
- scope_note;
- inclusion/exclusion notes;
- source references;
- created/updated version;
- owner/reviewer;
- effective_from/effective_to;
- node_digest.

Labels:
- one preferred label per language tag;
- alternative labels for synonyms/abbreviations;
- hidden labels for search-only spelling variants;
- transliterations and common romanized Bangla aliases;
- language tags such as en, en-GB, en-US, bn, bn-BD;
- script/locale distinctions must not be collapsed into one ambiguous string.

Stable IDs must not be derived from labels, because labels and translations can change.

## 5. External standards and crosswalks

### 5.1 SKOS as a semantic design reference
W3C SKOS provides a lightweight model for concept schemes, preferred/alternative/hidden labels, broader/narrower hierarchy and associative relations. MindLoom can implement the same semantics in relational tables/JSON without requiring an RDF triple store.

Use SKOS-inspired semantics:
- prefLabel per language;
- altLabel for synonyms/acronyms;
- hiddenLabel for misspellings/search variants;
- broader/narrower for taxonomy;
- related for associative concepts.

Do not assume SKOS alone defines curriculum or prerequisite logic; those are MindLoom-specific extensions.

### 5.2 UNESCO ISCED-F crosswalk
UNESCO ISCED-F 2013 is an international classification of education fields, with broad, narrow and detailed field levels. It can be used as an external crosswalk for reporting/interoperability, not as a replacement for MindLoom's 25 subject roots. The 25 MindLoom roots are product-specific and will not map one-to-one to ISCED fields.

Crosswalk records:
- mindloom_node_id;
- external_scheme;
- external_code;
- relation (exact, broader, narrower, related);
- source/version;
- mapping rationale;
- reviewer;
- confidence/status.

Do not hardcode a national curriculum into the canonical subject taxonomy. Curriculum overlays are separate and versioned.

## 6. Curriculum overlay model

A curriculum overlay should include:
- country/jurisdiction;
- board/authority;
- curriculum name and edition/year;
- grade/level;
- language;
- syllabus subject code;
- unit/chapter/section labels;
- mapped MindLoom concepts/KCs/objectives;
- inclusion/exclusion and assessment weight if authoritative;
- source document and exact locator;
- valid-from/valid-until;
- review and publication status.

Curriculum mapping is a relationship, not a property of the engine or the canonical concept. The same concept may map to different chapter sequences across boards and years.

## 7. Dynamic topic discovery

Unknown topic flow:
1. normalize user wording while preserving original text;
2. identify subject candidates;
3. search exact canonical labels and aliases;
4. search broader/narrower concept labels and curriculum aliases;
5. use optional embedding similarity only after lexical resolution and only within a budget;
6. return ranked candidates with evidence and ambiguity explanation;
7. ask one clarification when multiple concepts are plausible;
8. if unresolved, create a provisional discovery candidate, not a canonical node;
9. map candidate to potential KCs/capabilities for a temporary lesson only if policy permits;
10. curator/educator reviews candidate and sources before promotion;
11. publish a new immutable taxonomy version; never mutate a published version in place.

LLM output may suggest candidate labels/relationships, but cannot create canonical node IDs, approve a curriculum mapping or edit a published graph.

## 8. Topic-to-engine and assessment mapping

A topic may need:
- one subject engine;
- multiple subject engines for interdisciplinary reasoning;
- shared registry tools;
- no deterministic capability at all (global AI teaching only).

Mapping record fields:
- taxonomy_version;
- node_id/KC_id;
- subject_id;
- capability_id;
- mapping_type (required, optional, alternative, verification_only);
- input schema compatibility;
- assurance requirement;
- resource class;
- mapping evidence/reviewer.

AssessmentBlueprint fields:
- objective/KC IDs;
- allowed item types;
- cognitive demand;
- difficulty range;
- required independent oracle/review;
- item count/coverage;
- language;
- scoring rubric;
- evidence sufficiency rule.

Do not use the benchmark prompt fixtures as assessment blueprints. They are topic-prompt tests only.

## 9. BKT and learner-state integration

- LearnerConceptState references KC_id + taxonomy_version.
- A published taxonomy change creates a migration map for old KC IDs.
- Renamed labels preserve IDs; materially changed concept meaning requires a new ID or explicit versioned semantic migration.
- Split/merge of KCs must not blindly copy mastery probability; mark the new state as insufficient evidence until mapped/assessed.
- FSRS MemoryItem references a stable atomic recall target and its concept/KC.
- Prerequisite mastery recommendations use validated evidence, not topic slug matching.

## 10. Validation rules

For each taxonomy release:
- exactly 25 canonical subject roots;
- no duplicate node IDs;
- no duplicate preferred labels per language where ambiguous;
- all labels have valid BCP 47 language tags;
- every non-root node has at least one valid broader parent;
- no orphan or dangling relation;
- prerequisite graph has no cycles;
- related links are typed and not mistaken for prerequisites;
- capability mappings resolve to active capability contracts;
- curriculum mappings have source/version/authority;
- all published nodes have review provenance;
- all BKT KCs have measurable evidence criteria;
- all assessment blueprints have item-quality and oracle policy;
- taxonomy version is immutable and digest-addressed.

## 11. Coverage/evaluation matrix

Coverage must be measured per subject, domain and concept:
- taxonomy node coverage;
- Bangla/English label coverage;
- alias/romanization coverage;
- source coverage;
- learning-objective coverage;
- KC/BKT mapping;
- capability mapping;
- assessment blueprint coverage;
- prerequisite graph coverage;
- educator review coverage.

Do not report "100% topic coverage" from six benchmark prompts per subject. A prompt fixture is not a curriculum node or verified learning objective.

## 12. Implementation sequence after approval

1. Approve canonical 25 subject roots and taxonomy governance.
2. Define node/edge/curriculum/KC schemas and versioning.
3. Build one small reviewed pilot taxonomy across representative subjects to validate the model.
4. Validate multilingual labels and cross-subject relations.
5. Populate all 25 subjects in staged, reviewed batches.
6. Add dynamic topic resolution against published taxonomy.
7. Add provisional discovery workflow and curator review.
8. Map KCs to validated assessment blueprints.
9. Connect BKT to KC IDs and FSRS to atomic memory items.
10. Only then design the frontend subject/topic browser.

No engine receives embedded topic lists at any stage.

## 13. Status

**IN_RESEARCH / DRAFT.** The repository has no canonical taxonomy today. This document defines requirements and governance, not a populated taxonomy. No curriculum data, concept graph, taxonomy table or frontend was created.

No source code, tests, dependency, database, migration, API, branch merge or deployment changed.

**Next:** Batch 216 — taxonomy governance, source provenance, versioning, review workflow and dynamic-discovery evaluation design.
