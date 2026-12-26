# 25-Subject Scope, Taxonomy Boundary & Capability Inventory Freeze Proposal

**Document ID:** MINDLOOM-ARCH-SCOPE-198  
**Research batch:** 195  
**Status:** IN_RESEARCH / DRAFT — subject taxonomy and scope proposal; no taxonomy data/code/UI  
**Current source baseline:** main GlobalCore at 9837baf2bacd2a62941dbc33e211a4149b9768c4; active capability inventory reconciled in Documents 188–189  
**Parent documents:** 00-architecture-plan, 188–197  
**Scope:** Freeze the boundary of all 25 subject engines, separate topic taxonomy from engine implementation, and record the 58 active capabilities plus 19 historical candidates without inventing unverified topic content.

## 1. Executive decision

Keep all 25 dedicated subject engines. Keep them broad, sector-level and topic-independent.

The current GlobalCore declares 25 subject IDs and two additional global AI subjects (general and science). The 25 subject IDs are not a curriculum taxonomy. A subject engine is a domain capability executor; topics, subtopics, concepts, curriculum and learner objectives belong in a separate versioned taxonomy/knowledge layer.

**Scope proposal:**
- 58 current-main subject-specific capabilities remain ACTIVE_MAIN.
- 19 historical quality-branch capabilities remain visible as HISTORICAL_CANDIDATE.
- Four candidates remain required target-backlog gaps: Mathematics linear_algebra, numerical_ode, symbolic_calculus and Statistics ordinary_least_squares.
- The other 15 remain candidate/deferred until owner decisions and oracle/runtime review.
- Shared tools remain global and are not duplicated inside subject engines.
- No topic/chapter/subtopic list is embedded in engine code or capability manifests.

## 2. Canonical 25-subject registry and scope boundaries

| # | Canonical subject_id | Subject responsibility | Boundary / handoff rule | Active-main capability IDs | Historical candidates |
|---:|---|---|---|---|---|
| 1 | accounting_finance | Financial statements, accounting methods, ratios, depreciation, working capital and financial calculations | Business strategy belongs to Business Management; market behavior to Economics; no investment advice | financial_ratios; straight_line_depreciation; cash_conversion_cycle | — |
| 2 | arts_design | Visual communication, composition, color systems, contrast and design analysis | Music is separate; accessibility contrast is a measurable check, not full accessibility certification | color_contrast; hsl_color_harmony; palette_contrast_audit | — |
| 3 | astronomy | Celestial mechanics, coordinate systems, observation geometry, orbital data and sky interpretation | Spacecraft engineering belongs to Engineering; atmospheric science belongs to Geography/Physics | kepler_orbital_period | celestial_coordinate_transform; tle_satellite_observation |
| 4 | bangla | Bangla language, script, orthography, grammar, vocabulary, reading, writing and pronunciation | Bangla literature/history may cross to History; pronunciation requires locale/native-speaker references | text_profile | text_normalization_profile; word_pronunciation |
| 5 | biology | Living systems, cells, genetics, molecular biology, physiology, ecology and evolution | Clinical diagnosis/treatment belongs outside the educational engine; chemical mechanisms may call Chemistry | dna_sequence_analysis | dna_translation |
| 6 | business_management | Organizations, strategy, operations, entrepreneurship, projects, supply chains, marketing and management analysis | Accounting calculations use Accounting & Finance; market models use Economics | break_even_analysis; unit_economics; discounted_cash_flow; inventory_turnover | project_critical_path |
| 7 | chemistry | Matter, molecular structures, reactions, stoichiometry, equilibrium, thermodynamics and analytical/organic/inorganic chemistry | Physical laws may call Physics; biological pathways may call Biology; no safety/industrial approval | molecule_analysis; reaction_balance; chemical_equilibrium | — |
| 8 | computer_science | Programming, algorithms, data structures, databases, software engineering, systems, AI and static code analysis | Digital literacy/network usage belongs to ICT; SQL and Python require separate parsers/rule packs | python_static_analysis | sql_static_analysis |
| 9 | economics | Microeconomics, macroeconomics, markets, elasticity, public/development economics and economic models | Financial reporting belongs to Accounting; business operations belong to Business Management; statistics uses Statistics | market_equilibrium; price_elasticity | — |
| 10 | electronics | Electronic components, analog/digital circuits, signals, filters and circuit calculations | Large-scale electrical power systems belong to Engineering/Physics; no electrical installation approval | ohms_law | rc_low_pass_response |
| 11 | engineering | Applied mechanics, materials, structures, thermal systems, design calculations and engineering methods | Pure physical laws belong to Physics; circuit-specific work belongs to Electronics; no certification | axial_member_analysis; simply_supported_beam_center_load; thermal_expansion | — |
| 12 | english | English language, grammar, vocabulary, reading, writing, pronunciation and language-use analysis | Literature/history may cross to History; reading-level output is a heuristic, not learner diagnosis | text_profile | reading_level_estimate; word_pronunciation |
| 13 | geography | Physical/human geography, environment, spatial analysis, GIS, geodesy, mapping and area/distance calculations | Astronomy owns celestial coordinates; Biology owns organism/ecosystem mechanisms; spherical vs ellipsoidal models remain distinct | great_circle_distance; spherical_polygon_area | ellipsoidal_geodesic_distance; ellipsoidal_polygon_area; planar_polygon_topology |
| 14 | health_sports_science | Exercise science, sports performance concepts, training load, physical activity and health education | Not a clinical diagnosis/treatment engine; high-risk claims require qualified review | session_training_load; weekly_training_load_summary | — |
| 15 | history | Chronology, historical sources, timelines, historiography, historical context and source criticism | Current legal rules belong to Law; current political systems to Political Science; facts require primary-source provenance | chronology_audit; timeline_interval_analysis | — |
| 16 | ict | Digital literacy, information systems, basic computing, networks, data handling and cyber hygiene | Programming/static analysis belongs to Computer Science; electrical circuits to Electronics | base_conversion; truth_table; boolean_expression_truth_table | — |
| 17 | law | Legal concepts, jurisdiction, legal sources, citation completeness and legal writing structure | Not legal advice or representation; current law requires jurisdiction-specific official sources and qualified review | legal_citation_completeness; irac_structure_check | — |
| 18 | mathematics | General mathematical reasoning, algebra, geometry, calculus, discrete mathematics, linear algebra and differential equations | Statistical inference belongs to Statistics; applied physical models may call Physics/Engineering | linear_equation | linear_algebra; numerical_ode; symbolic_calculus |
| 19 | music | Music theory, rhythm, pitch, harmony, notation, MIDI and composition analysis | Does not reproduce copyrighted songs or judge artistic merit as objective truth | midi_pitch_frequency | music_chord_analysis |
| 20 | philosophy_ethics | Logic, argumentation, ethics, epistemology, metaphysics and normative reasoning | Empirical social/political facts route to relevant social science; normative judgements require transparent framework | argument_structure; propositional_truth_table; propositional_argument_validity | — |
| 21 | physics | Fundamental physical models: mechanics, energy, waves, thermodynamics, optics and modern physics | Engineering design approval is separate; unit conversion should be shared if implemented | projectile_motion; linear_kinematics; work_and_energy | unit_conversion |
| 22 | political_science | Political institutions, elections, governance, public policy, political systems and international relations | Legal enforceability belongs to Law; public opinion methods may call Statistics/Psychology | dhondt_seat_allocation; largest_remainder_allocation; voter_turnout | — |
| 23 | psychology | Cognition, learning, behavior, development, psychometrics and research methods | No diagnosis/treatment or personality inference; health risks require clinical boundary | likert_scale_score; cronbach_alpha; z_score_standardization | — |
| 24 | sociology_anthropology | Social structures, institutions, culture, communities, social change and anthropological methods | Individual cognition belongs to Psychology; governance/elections to Political Science | categorical_crosstab; shannon_diversity; gini_coefficient | — |
| 25 | statistics | Probability, descriptive/inferential statistics, distributions, correlation, hypothesis tests, sampling and regression | Mathematical derivations may call Mathematics; causal conclusions are not implied by statistical association | descriptive_statistics; frequency_table; pearson_correlation; probability_distribution; hypothesis_test; one_sample_t_test | ordinary_least_squares |

All 25 subjects have at least one active-main capability, but breadth is uneven:
- 8 subjects currently have only one subject-specific capability: Astronomy, Bangla, Biology, Computer Science, Electronics, English, Mathematics and Music.
- 5 subjects have two: Economics, Geography, Health/Sports Science, History and Law.
- 10 subjects have three.
- Business Management has four.
- Statistics has six.

This unevenness is a coverage risk, not a reason to duplicate code or hardcode topic lists. The historical candidates are the documented expansion path.

## 3. Taxonomy must be separate from engines

### 3.1 Hierarchy

Canonical taxonomy hierarchy:
1. Subject;
2. Domain;
3. Topic;
4. Subtopic;
5. Concept;
6. Learning objective.

A curriculum chapter/unit is a separate curriculum mapping layer. It must not become a capability ID or an engine branch.

Definitions:
- Domain: broad branch within a subject.
- Topic: coherent area of study.
- Subtopic: narrower grouping of related concepts.
- Concept: atomic learnable idea, rule, model, procedure or relationship.
- Learning objective: observable learner outcome, not a topic label.
- Curriculum mapping: external mapping from a jurisdiction/board/grade/course to taxonomy nodes.

### 3.2 TopicNode schema

Required fields:
- node_id (stable immutable ID);
- node_type (subject/domain/topic/subtopic/concept);
- parent_node_id;
- canonical_subject_id;
- labels by language/locale;
- aliases and spelling variants;
- definition/description;
- learning_objective_ids;
- prerequisite_node_ids;
- related_node_ids;
- cross_subject_links;
- taxonomy_version;
- source/provenance references;
- status (draft, active, deprecated, merged);
- owner/reviewer;
- created_at/updated_at.

Curriculum mappings are stored separately:
- country/jurisdiction;
- board/authority;
- curriculum name/version;
- grade/course/level;
- official unit/chapter reference;
- taxonomy node IDs;
- source and effective date.

Do not embed curriculum-specific chapter names in a universal subject engine.

### 3.3 Concept graph

Relationships:
- part_of;
- prerequisite_of;
- related_to;
- contrasts_with;
- applies_to;
- example_of;
- uses_capability;
- cross_subject_equivalent.

Prerequisite edges must be cycle-checked. A concept can have multiple prerequisites and multiple subject contexts.

## 4. Topic-to-capability mapping is external data

Create a separate mapping layer:
- taxonomy_node_id;
- capability_id/version;
- relationship type (supports_learning, computes, visualizes, checks, retrieves);
- required input fields;
- level/complexity range;
- evidence/oracle requirement;
- resource tier;
- mapping rationale and source.

A topic does not determine a capability by a hardcoded switch inside the engine. The planner receives the resolved topic context and selects a tool based on the task/input schema.

A capability can support many topics; a topic can use multiple capabilities. This is a many-to-many relationship.

## 5. Dynamic topic discovery

Unknown-topic handling:
1. normalize the learner query while preserving original language/script;
2. identify candidate subject(s) and cross-disciplinary tags;
3. search canonical labels and aliases;
4. resolve to an existing node if confidence and evidence are sufficient;
5. if no match, create a provisional discovery_candidate record;
6. capture proposed label, definition, subject, aliases, source/evidence and confidence;
7. pass the provisional topic context to the engine as an opaque input only if safe;
8. require curator/teacher review before promotion into the canonical taxonomy;
9. version the taxonomy and retain the prior mapping.

The LLM may propose candidate labels and relationships; it cannot mint canonical node IDs or silently mutate the taxonomy.

### $0-first discovery strategy

- First: Unicode normalization, alias dictionary, exact/substring search and simple lexical matching.
- Second: existing database full-text search.
- Third: optional embedding/vector search only if a free and measured store is available.
- Fourth: LLM fallback for ambiguity, batched and budget-limited.
- No always-on embedding pipeline or paid vector database is required for the initial architecture.

## 6. Engine input contract for topics

A subject engine may receive:
- subject_id;
- topic_node_id;
- topic_path labels;
- concept_ids;
- learning_objective_ids;
- learner level;
- language/locale;
- prerequisite context;
- curriculum mapping reference (optional);
- taxonomy_version;
- context digest.

The engine treats these as request/evaluation inputs. It does not persist a canonical topic catalogue, branch its code by chapter name or invent topic-specific handlers.

If topic_node_id is unknown, the engine can still operate on a plain topic description when the capability contract permits it; it must not silently add the topic to the taxonomy.

## 7. Cross-subject routing boundaries

A question may span multiple subjects. The router should:
- choose a primary subject based on the learner's intent;
- add secondary subject tags only when required;
- select capabilities by declared contract, not by topic name;
- use GlobalCore for subject-engine dispatch;
- use shared global tools for cross-subject utilities;
- preserve one plan/manifest hash and record every subject/capability execution;
- avoid duplicate execution when two subjects point to the same shared tool.

Examples:
- climate change: primary Geography; Physics/Chemistry/Economics as needed;
- compound interest: Accounting & Finance or Mathematics depending on whether the learner asks for financial interpretation or derivation;
- DNA translation: Biology; Chemistry may support molecular context;
- election seat allocation: Political Science; Statistics may support descriptive analysis;
- circuit frequency response: Electronics; Physics supplies wave/AC concepts.

## 8. Capability inventory decision proposal

### Active-main (58)
Retain all current-main capabilities and their present IDs/versions until a separately approved migration. Do not silently rename or delete.

### Required target backlog (4)
- Mathematics linear_algebra;
- Mathematics numerical_ode;
- Mathematics symbolic_calculus;
- Statistics ordinary_least_squares.

These remain required target capabilities but are not active until implementation, independent oracle tests and runtime admission pass.

### Historical candidate backlog (15)
- Astronomy celestial_coordinate_transform, tle_satellite_observation;
- Bangla text_normalization_profile, word_pronunciation;
- Biology dna_translation;
- Business Management project_critical_path;
- Computer Science sql_static_analysis;
- Electronics rc_low_pass_response;
- English reading_level_estimate, word_pronunciation;
- Geography ellipsoidal_geodesic_distance, ellipsoidal_polygon_area, planar_polygon_topology;
- Music music_chord_analysis;
- Physics unit_conversion (candidate for GlobalCore shared tool rather than Physics-specific implementation).

Keep all 15 visible until an owner explicitly defers/retires/replaces each one. Their old-branch oracle labels are not current-main verification.

## 9. Canonical taxonomy data ownership

- Taxonomy data owner: product/learning content governance.
- Subject reviewer: qualified subject expert.
- Language reviewer: native language expert for Bangla/English labels and definitions.
- Curriculum source owner: official board/authority source.
- Engine owner: capability contracts only; no taxonomy mutation rights.
- Discovery service: creates provisional candidates only.
- Promotion: reviewed, versioned and auditable.
- Retirement/merge: retain aliases and redirects; never silently reuse node IDs.

## 10. Freeze gates for Batch 195

The 25-subject scope and taxonomy boundary can be frozen when:
- all 25 subject IDs and scope boundaries are approved;
- all 58 active capabilities are mapped to one subject and contract;
- all 19 candidates have lifecycle state and owner decision;
- four P0 gaps are accepted as required backlog or explicitly changed by owner;
- shared tools and aliases are separated from subject-specific capability counts;
- taxonomy hierarchy and TopicNode schema are approved;
- curriculum mapping is separated from universal taxonomy;
- dynamic discovery creates provisional records, not automatic canonical topics;
- topic-to-capability mapping is external to engines;
- no engine contains topic/chapter lists.

This document proposes the structure and inventory; it does not fabricate a complete topic tree. The actual topic/subtopic/concept population must be researched and versioned by subject in a later taxonomy dataset batch.

## 11. Final status

**IN_RESEARCH / DRAFT.** The 25 subject engine boundary is explicit. The taxonomy is a separate versioned data layer; capabilities are reusable operations, not topic handlers. Current active capability distribution is uneven, and 19 historical candidates—including four explicit priority gaps—remain visible for owner decisions.

No taxonomy database, node, capability, code, API, UI, dependency, migration, account, worker, service, merge or deployment changed.

**Next:** Batch 196 — finalize the core runtime/provider architecture, including router/validator single source of truth, AI provider abstraction, B0–B4 admission and $0 operating limits.
