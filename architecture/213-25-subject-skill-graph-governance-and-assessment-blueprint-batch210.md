# 25-Subject Skill Graph Governance & Assessment Blueprint Architecture

**Document ID:** MINDLOOM-ARCH-SKILL-GOV-213  
**Research batch:** 210  
**Status:** IN_RESEARCH / DRAFT — governance and model design only  
**Depends on:** 212 assessment/mastery design; 211 canonical subject registry.

## 1. Executive decision

MindLoom should use a versioned, subject-independent skill-graph data model with 25 separately governed subject frameworks. The graph is external to Subject Engine implementation. Engines expose reusable capabilities; they do not own or hardcode topic/chapter trees.

The skill graph must distinguish:
- concept identity;
- learner-observable competency;
- prerequisite relation;
- associative/cross-subject relation;
- assessment objective;
- evidence criterion;
- teaching-resource alignment;
- localized labels and explanations;
- version and governance status.

A graph edge is not automatically a prerequisite. A related concept, co-taught concept, analogy, or shared mathematical tool must not become a mastery dependency without explicit pedagogical justification.

## 2. Standards research

### 2.1 1EdTech CASE 1.1

CASE 1.1 is designed to exchange machine-readable academic standards, competencies and skills. It includes framework/document/item/association concepts, unique identifiers, hierarchical relationships, rubrics and cross-framework alignments. This is a strong interoperability reference for MindLoom's external skill framework and assessment metadata.

Sources:
- CASE overview: https://www.1edtech.org/standards/case
- CASE 1.1 specification: https://standards.1edtech.org/case/specifications/standards/v1p1
- CASE information model: https://standards.1edtech.org/case/specifications/standards/v1p1/im

Recommendation: align the external skill graph with CASE concepts where useful, but do not claim CASE conformance without implementing and validating the full required information model and REST/JSON binding.

### 2.2 W3C SKOS

SKOS is a W3C Recommendation for representing knowledge organization systems such as taxonomies, thesauri and classification schemes. It supports stable concept identifiers, multilingual preferred/alternative labels, notes, concept schemes, and broader/narrower/related relationships.

Sources:
- SKOS Reference: https://www.w3.org/TR/skos-reference/
- SKOS Primer: https://www.w3.org/TR/skos-primer/

Important graph semantics:
- broader/narrower are direct hierarchical links, not automatically transitive assertions;
- related is associative, not hierarchical;
- a concept may have multiple broader concepts in SKOS;
- preferred labels should be unique per language within a concept scheme as a recommended practice;
- labels are not identifiers; synonyms and translated labels must map to the same concept ID.

Recommendation: SKOS is suitable for concept identity, multilingual labels and taxonomy relations. CASE is more directly aligned to learning outcomes, assessment rubrics and cross-framework education interoperability. A MindLoom profile can use both concepts without claiming formal conformance.

## 3. Skill graph architecture

Maintain separate graph layers:

1. **Concept layer:** domain concepts and their semantic relationships.
2. **Competency layer:** observable learner abilities and performance criteria.
3. **Prerequisite layer:** directed dependencies required for a defined learning objective.
4. **Assessment layer:** items, objectives, rubrics and evidence criteria mapped to competencies.
5. **Instruction layer:** lesson segments, worked examples, practice and feedback mapped to concepts/competencies.
6. **Cross-framework layer:** mappings to external standards/frameworks, with provenance and mapping confidence.

Do not collapse concepts and skills into one node type. Knowing a term, explaining a mechanism, applying a method, evaluating evidence and designing an experiment are different learning outcomes even when they reference the same concept.

## 4. Stable identifiers and versioning

Use opaque stable IDs, not mutable display names or topic strings.

Suggested identity:
- framework_id;
- framework_version;
- subject_id;
- concept_id;
- skill_id;
- objective_id;
- rubric_id;
- evidence_criterion_id;
- relation_id.

Rules:
- IDs are immutable once published.
- A rename changes labels, not IDs.
- A concept split/merge creates new IDs and explicit supersedes/replacedBy mappings.
- Deprecated IDs remain resolvable for historical learner records.
- Every attempt references the exact skill/framework version used at assessment time.
- A new graph version does not rewrite old learner evidence.
- Mappings between versions carry mapping type (exact, narrower, broader, partial, related), reviewer and confidence.

## 5. Relation model and DAG integrity

Use distinct edge types:
- prerequisite_of;
- broader_than / narrower_than;
- part_of;
- related_to;
- supports;
- assessed_by;
- taught_by;
- aligned_to_framework;
- supersedes.

Only prerequisite_of participates in the learning prerequisite DAG.

Validation rules:
- prerequisite graph must be acyclic within a framework version;
- every prerequisite edge has a rationale and evidence source;
- prerequisite edges cannot cross subject boundaries by default; cross-subject prerequisites require explicit review;
- relation direction must be defined consistently;
- no self-edge;
- no duplicate edge with conflicting semantics;
- detect unreachable skills and orphaned assessment objectives;
- detect circular dependency after import or framework merge;
- topological order is computed, never manually stored as authoritative;
- concept graph broader/narrower cycles are also flagged, but associative cycles are allowed.

A cycle in prerequisite_of is a hard publish blocker. A cycle in related_to is not a prerequisite cycle.

## 6. Skill definition contract

Each skill record should include:
- stable skill_id;
- subject_id and framework version;
- canonical competency statement;
- localized labels/descriptions;
- observable action verb and performance context;
- concept references;
- prerequisite references;
- expected evidence type;
- rubric/performance criteria;
- cognitive demand;
- common misconceptions only when evidence-backed;
- assessment blueprint references;
- teaching activity/resource alignment;
- out-of-scope claims and safety constraints;
- owner/reviewer;
- lifecycle state;
- provenance and revision history.

Avoid vague skills such as "understands physics". Prefer observable performance statements such as "selects an appropriate kinematic model and justifies its assumptions for a stated motion scenario." This is an example of a competency style, not a hardcoded topic list.

## 7. Assessment blueprint governance

For each skill:
- define what counts as evidence of mastery;
- define evidence that is insufficient;
- map at least one assessment format to the skill;
- distinguish recall, explanation, application, transfer and critique;
- ensure item content samples the intended skill rather than irrelevant reading load;
- define scoring rubric and acceptable alternatives;
- define feedback that helps the learner improve;
- identify language/translation constraints;
- require reviewer approval before active use.

An item can map to multiple skills only when the scoring model can attribute evidence to each skill independently. Otherwise map it to a composite objective and do not update individual skill mastery from one undifferentiated score.

## 8. Cross-subject competencies

Cross-subject reuse should use shared competency IDs or explicit mappings, not duplicate local skills with accidental equivalence.

Examples of possible cross-subject competency families:
- quantitative reasoning;
- evidence evaluation;
- model selection and assumptions;
- data interpretation;
- argumentation and explanation;
- spatial reasoning;
- ethical and safety reasoning;
- communication and representation.

These are competency families, not a new subject or engine. Each subject framework must define its domain-specific manifestation and assessment evidence. A statistical graph interpretation skill in Biology is not automatically identical to a statistical inference skill in Statistics.

Cross-subject mappings must state:
- exact equivalence vs partial transfer;
- prerequisite relationship vs contextual reuse;
- assessment comparability;
- mapping evidence;
- reviewer approval.

## 9. Multilingual skill and item equivalence

Bangla and English labels should resolve to the same stable skill ID when they represent the same competency. Translation must not create a new skill unless the learning construct itself differs.

For each localized item:
- preserve the intended construct and difficulty;
- avoid language complexity unrelated to the target skill;
- check technical vocabulary and accepted synonyms;
- test fonts/Unicode normalization without destroying Bengali conjuncts or joiners;
- maintain language-specific item versions and source evidence;
- compare performance across language forms before claiming equivalence;
- record whether a translation is human-reviewed, model-assisted or unreviewed.

A translated item with the same skill ID is not automatically psychometrically equivalent. Differential item functioning, pilot response patterns and expert review are needed before cross-language score comparisons.

## 10. Governance roles and workflow

Recommended roles:
- Framework owner: accountable for scope, version and publication.
- Subject-matter reviewer: validates domain correctness and scope.
- Learning-science reviewer: validates observable competency and assessment alignment.
- Language reviewer: validates localized labels and item equivalence.
- Data steward: validates IDs, provenance, privacy and migration.
- Release approver: approves publication and rollback.

Workflow:
1. propose new/changed concept or skill;
2. check duplicate identity and existing mappings;
3. write competency and observable evidence;
4. define prerequisites and relations;
5. run graph integrity checks;
6. map teaching and assessment artifacts;
7. subject and pedagogy review;
8. localization review where applicable;
9. version and publish;
10. monitor item performance and learner outcomes;
11. deprecate/supersede through explicit mappings.

No LLM-generated skill should enter a published graph without deterministic validation and human review. LLMs may suggest candidate mappings; they cannot self-approve taxonomy changes.

## 11. Cold-start policy

When a learner has no evidence:
- state is unknown/insufficient, not zero mastery;
- use a short, low-stakes diagnostic sample;
- avoid inferring broad skill deficits from one item;
- allow learner choice and prerequisite checks;
- start with conservative prior distributions;
- separate prior assumptions from observed evidence.

When a skill has no validated items:
- show "not enough assessment evidence";
- do not generate a mastery percentage;
- recommend learning activity or human review rather than fake precision.

When a new framework version appears:
- retain historical evidence on old skill IDs/version;
- map forward only where reviewed mapping is valid;
- never silently transfer 100% mastery to a materially changed competency.

## 12. Longitudinal validation

Validate graph quality and learning-model impact using:
- prerequisite path completion and blockage rates;
- item-to-skill mapping agreement among reviewers;
- inter-rater agreement for rubric-scored tasks;
- item difficulty/discrimination by skill and language;
- mastery calibration and uncertainty;
- false mastery/false weakness rates;
- transfer performance on novel tasks;
- retention/review outcomes separately from immediate performance;
- learner outcomes across the 25 subjects;
- graph changes and their impact on historical recommendations.

Do not optimize graph structure solely for click-through, lesson completion or time-on-task. These are engagement signals, not proof of learning.

## 13. Repository implementation boundary

Before implementation, inventory existing taxonomy/topic/skill data and decide whether a graph store is actually required. For a $0 constrained product, a versioned relational representation or static JSON registry may be sufficient initially. Do not introduce Neo4j/graph database merely because the architecture contains a graph.

A lightweight relational model can store nodes and typed edges with:
- unique IDs;
- subject/framework version;
- relation type;
- source/target IDs;
- validation constraints;
- indexed adjacency lookups.

A DAG check can run at publish/CI time; runtime lesson generation need not load the entire graph. Query only the relevant skill/prerequisite neighborhood.

Subject engines remain topic-independent and do not import the taxonomy. The orchestration layer receives skill IDs as external evaluation/context metadata when needed; the engine computes the requested capability without embedding curriculum topics.

## 14. Acceptance criteria

- All 25 subject frameworks have an accountable owner and review plan.
- Concept and competency identities are separate.
- Stable IDs and version history exist.
- Prerequisite graph is acyclic and validated before publish.
- Associative relations are not mistaken for prerequisites.
- Assessment objectives have observable evidence criteria.
- Multi-skill item scoring is attributable or excluded from individual skill updates.
- Bangla/English labels share stable IDs where equivalent, with explicit language-version review.
- Cross-subject mappings state exact/partial relationship and provenance.
- Cold-start means unknown, not zero.
- Graph changes preserve historical learner evidence.
- No skill/topic taxonomy is hardcoded inside subject engines.
- Framework publication has human approval and rollback.

## 15. Research references

- 1EdTech CASE 1.1 overview and specification: https://www.1edtech.org/standards/case and https://standards.1edtech.org/case/specifications/standards/v1p1
- W3C SKOS Reference: https://www.w3.org/TR/skos-reference/
- W3C SKOS Primer: https://www.w3.org/TR/skos-primer/

## 16. Next batch

Batch 211 — audit existing repository taxonomy, topic, skill and assessment metadata sources to determine what already exists and where duplicates/conflicts are. Build an evidence-based mapping from current 25 subject IDs to existing data assets without inventing missing taxonomy. No code changes before approval.

**No source, database, tests, dependencies, merge or deployment changed.**
