# 115 — 25-Subject Engine Topology, Shared Base & Capability Coverage Audit

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 112  
**Document ID:** MINDLOOM-25-ENGINE-TOPOLOGY-115  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — current main source topology audit; no tests run  
**Repository:** boni321th-cyber/MindLoom-user  
**Source:** main 56bb17cee4f6416a10aa33e1bd8664a921ac86aa  
**Scope:** verify how 25 dedicated subject engine classes are composed, distinguish subject-owned capabilities from shared helpers, and reconcile the 58 domain capability inventory with inherited retrieval declarations and tests.  
**Change type:** Documentation only. No code, tests, dependencies, database, merge or deployment changed.

---

## 0. Executive conclusion

Current main does register 25 separate subject engine factories and creates subject-specific engine instances lazily. The architecture is not 25 unrelated codebases, and it should not become that.

All 25 engines share a common SourceGroundedSubjectEngine base that provides:
- domain_query;
- knowledge_search;
- approved-source retrieval/review lifecycle;
- subject-scoped access to the shared RAG knowledge base.

Subject-specific capabilities are then added in two patterns:
1. **14 direct domain engines** declare their own deterministic handlers in their subject engine modules.
2. **11 source-grounded wrapper engines** register 31 subject-specific deterministic helper capabilities from one shared cross_discipline_capabilities module.

This is a sensible modular design: shared lifecycle code is reused, while each engine receives its own subject ID, display name, capability manifest and subject-specific tool subset. It does not create topic-specific engines.

The 58 domain capability inventory is:
- 27 direct capability IDs;
- 31 shared-helper capability IDs.

The 50 inherited retrieval declarations (two per subject) are a separate base capability layer and are not included in the 58 domain-specific IDs.

Important nuance: within each engine, domain_query and knowledge_search currently load the exact same _search_knowledge handler. They are two public capability IDs with one implementation/behavior, not two independent retrieval algorithms. Keep this explicit in the inventory to avoid overstating capability count.

---

## 1. 25 subject engine factories

Source: src/engines/global_core.py.

GlobalCore maps 25 canonical subject IDs to 25 factory functions:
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

GlobalCore:
- lazily imports the subject module through a factory;
- caches one engine instance per subject in _instances on first route;
- does not instantiate all 25 engines during GlobalCore construction;
- exposes subject-specific capability_manifest;
- normalizes aliases to canonical subject IDs;
- keeps general/science in a separate shared global-AI path.

This is consistent with the desired one-engine-per-domain architecture.

---

## 2. Shared inheritance model

All 25 current subject engine classes inherit SourceGroundedSubjectEngine, which inherits DemandDrivenSubjectEngine.

DemandDrivenSubjectEngine provides:
- CapabilitySpec registry;
- lazy capability loader;
- capability state;
- planning/build-required behavior;
- input required-field presence checks;
- execution result envelope.

SourceGroundedSubjectEngine provides:
- domain_query;
- knowledge_search;
- source passage ingestion;
- pending-review state;
- reviewer-authorizer gate;
- subject-scoped shared RAG retrieval;
- in-memory review-gated passage support for controlled tests.

Each subject instance has its own subject_id/display_name/version and its own in-memory passage dictionary. The shared RAGKnowledgeBase provides the cross-process/database knowledge retrieval path.

The common base is not itself a reason to call the 25 engines duplicates. It is shared infrastructure. The relevant measure is whether each subject has meaningful subject-specific capability and evidence coverage.

---

## 3. Base retrieval declarations: 50 declarations, one behavior per engine

Source: SourceGroundedSubjectEngine.__init__.

Each subject registers:
- domain_query → loader lambda returns self._search_knowledge;
- knowledge_search → loader lambda returns self._search_knowledge.

Both have:
- required_fields=("query",);
- same handler;
- same subject-scoped retrieval path.

Therefore:
- 25 × 2 = 50 inherited capability declarations;
- only 25 distinct subject-bound retrieval handler instances at runtime;
- within each engine, the two IDs are aliases to the same implementation.

Recommendation:
- decide whether domain_query and knowledge_search are intentional compatibility aliases;
- if they are aliases, represent that explicitly in capability metadata (alias_of) and avoid counting them as two independent algorithms;
- if they are intended to differ, implement distinct semantics rather than retaining two names for one function.

Do not remove a public ID without checking API/client compatibility.

---

## 4. Fourteen direct domain engines

These engines declare direct subject-specific handler functions in their own module:

| Subject engine | Direct capability IDs |
|---|---|
| Astronomy | kepler_orbital_period |
| Bangla | text_profile |
| Biology | dna_sequence_analysis |
| Chemistry | molecule_analysis, reaction_balance, chemical_equilibrium |
| Computer Science | python_static_analysis |
| Economics | market_equilibrium, price_elasticity |
| Electronics | ohms_law |
| English | text_profile |
| Geography | great_circle_distance, spherical_polygon_area |
| ICT | base_conversion, truth_table, boolean_expression_truth_table |
| Mathematics | linear_equation |
| Music | midi_pitch_frequency |
| Physics | projectile_motion, linear_kinematics, work_and_energy |
| Statistics | descriptive_statistics, frequency_table, pearson_correlation, probability_distribution, hypothesis_test, one_sample_t_test |

Total direct IDs: 27.

These modules use the common SourceGroundedSubjectEngine base and register their own direct capabilities. Optional scientific dependencies are imported lazily within the handler path where applicable.

---

## 5. Eleven source-grounded wrapper engines and 31 shared helper IDs

These classes are separate subject engine types with their own subject IDs, display names and versions. They reuse one shared implementation module for bounded deterministic calculations.

| Subject | Registered shared helper capability IDs |
|---|---|
| Accounting & Finance | financial_ratios, straight_line_depreciation, cash_conversion_cycle |
| Arts & Design | color_contrast, hsl_color_harmony, palette_contrast_audit |
| Business Management | break_even_analysis, unit_economics, discounted_cash_flow, inventory_turnover |
| Engineering | axial_member_analysis, simply_supported_beam_center_load, thermal_expansion |
| Health & Sports Science | session_training_load, weekly_training_load_summary |
| History | chronology_audit, timeline_interval_analysis |
| Law | legal_citation_completeness, irac_structure_check |
| Philosophy & Ethics | argument_structure, propositional_truth_table, propositional_argument_validity |
| Political Science | dhondt_seat_allocation, largest_remainder_allocation, voter_turnout |
| Psychology | likert_scale_score, cronbach_alpha, z_score_standardization |
| Sociology & Anthropology | categorical_crosstab, shannon_diversity, gini_coefficient |

Total shared helper IDs: 31.

These are not topic engines. They are subject-level capabilities that accept user-supplied values/records and do not bundle a curriculum/topic catalogue.

The shared module is a code-reuse strategy, not evidence that all 11 subjects have identical capabilities. Each wrapper registers only its own subject-specific subset.

---

## 6. Capability count reconciliation

| Layer | Count | Meaning |
|---|---:|---|
| Dedicated subject engine factories | 25 | one canonical factory per subject |
| Direct domain capability IDs | 27 | handlers declared in 14 direct engine modules |
| Shared-helper domain capability IDs | 31 | subject-specific subsets registered by 11 wrappers |
| Total domain capability IDs | 58 | 27 + 31 |
| Inherited retrieval declarations | 50 | two names per subject |
| Unique base retrieval behavior per engine | 25 | both IDs currently point to _search_knowledge |
| Shared global tools | separate | safe math, symbolic math, graph, diagrams, PDF, voice, OCR, translation |

Do not add 58 + 50 and claim 108 independent domain capabilities. The 50 are inherited retrieval declarations, and pairs are aliases to the same handler behavior within each subject.

---

## 7. What the 25-engine tests prove

Source: tests/test_subject_engine_batch.py.

The test:
- iterates through all 25 subjects;
- requests each engine's domain_query;
- requests each engine's knowledge_search;
- mocks RAGKnowledgeBase.retrieve to return an empty isolated store;
- asserts the result is no_approved_evidence.

This proves:
- 25 subject factories can be routed in the test environment;
- the common retrieval methods return a safe empty-evidence state;
- the GlobalCore subject registry and basic base-engine path are connected.

It does not prove:
- 25 subject-specific lesson engines are pedagogically complete;
- 58 domain capabilities are all correct;
- source ingestion/review is available in production;
- any approved knowledge corpus exists;
- the 31 helper functions are independently verified;
- each direct capability has full input/output schema;
- production API routes every learner lesson through GlobalCore.

The 58-capability matrix and independent oracle tests remain separate.

---

## 8. Architecture quality assessment

### Positive

- 25 canonical subject IDs and lazy factories are explicit.
- One engine instance is cached per subject.
- Shared base logic avoids duplicated source-review/RAG code.
- Direct domain handlers stay in subject-specific modules.
- Shared helper functions are grouped once and registered selectively.
- No topic/chapter-specific engines are created.
- Optional scientific dependencies are lazy in several direct handlers.
- Shared global tools are separate from subject engines.

### Risks/gaps

1. domain_query and knowledge_search are duplicate IDs pointing to one handler.
2. required_fields checks presence only; full typed input schemas remain absent.
3. 11 wrapper engines share SourceGroundedSubjectEngine and cross_discipline_capabilities; meaningful quality depends on their 31 domain tools and evidence, not class names.
4. Some helper tools are calculators/structural checks, not complete subject teaching capabilities.
5. The 25-engine retrieval test can be misread as 25-engine capability correctness.
6. Subject-specific source ingestion/reviewer authorization is not proven to be exposed in a production API path.
7. The 58 capabilities still lack complete independent oracle and measured resource evidence.
8. GlobalCore lesson routing is separate from the AIEngine lesson generation path; current lesson API source must be audited before claiming all lesson generation uses these engines.

---

## 9. Required next evidence

1. Create a subject-by-subject matrix of registered domain capabilities, handler IDs, test cases, oracle profiles and readiness states.
2. Explicitly label domain_query as an alias if it remains identical to knowledge_search.
3. Prove source ingestion/review API call sites and reviewer authorization wiring.
4. Audit the lesson API route against GlobalCore routing; do not infer integration from registry presence.
5. Measure capability coverage by real domain task, not by subject factory count.
6. Verify every direct/shared capability with independent oracle fixtures.
7. Add input/output schemas and resource admission to each capability.
8. Keep subject-level engine architecture broad and topic-independent.

---

## 10. Readiness state

| Claim | Status |
|---|---|
| 25 dedicated subject factories exist in current main | SOURCE_CONFIRMED |
| Lazy per-subject engine instance cache | SOURCE_CONFIRMED |
| 14 direct engine modules | SOURCE_CONFIRMED |
| 11 shared-helper wrapper engines | SOURCE_CONFIRMED |
| 27 direct domain capability IDs | INVENTORY_CONFIRMED |
| 31 shared helper IDs | INVENTORY_CONFIRMED |
| 58 total domain capability IDs | INVENTORY_CONFIRMED |
| 50 inherited retrieval declarations | SOURCE_CONFIRMED |
| domain_query and knowledge_search are separate algorithms | FALSE — same handler |
| All 25 subject engines are fully pedagogically complete | NOT ESTABLISHED |
| All 58 capabilities independently verified | NOT ESTABLISHED |
| All lesson generation routed through GlobalCore | NOT ESTABLISHED |
| Production readiness | NOT APPROVED |

**Final status:** IN_RESEARCH / DRAFT. The current 25-engine topology is a legitimate shared-base/dedicated-domain pattern, not 25 duplicate codebases. The next proof must focus on each subject's actual domain capabilities, their independent correctness, and the lesson API integration—not merely engine registration or retrieval smoke tests.
