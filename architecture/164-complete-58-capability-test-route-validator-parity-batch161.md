# 164 — Complete Subject Capability Declaration, Test, Router & Validator Parity (Batch 161)

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 161 — source-derived 58-declaration parity audit  
**Document ID:** MINDLOOM-58-CAPABILITY-PARITY-164  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — source/test inventory, no runtime changes  
**Audited source:** main at 56bb17cee4f6416a10aa33e1bd8664a921ac86aa  
**Research date:** 2026-12-25  
**Change type:** Documentation only. No code, test, schema, migration, dependency, merge or deployment changed.

---

## 0. Executive decision

The 25-engine source inventory can now be reconciled to exact declarations and test pairs.

**Do not call this “58 unique capability IDs.”** The accurate counts are:

| Measure | Count | Definition |
|---|---:|---|
| Registered subject engines | 25 | GlobalCore lazy factory entries |
| Direct domain-specific declarations | 27 | CapabilitySpec declarations across 14 engines |
| Cross-discipline helper declarations | 31 | Entries in cross_discipline_capabilities.py across 11 engines |
| Total subject-capability declarations | 58 | 27 direct + 31 helper subject/capability pairs |
| Unique domain-specific capability ID strings | 57 | text_profile is reused by English and Bangla |
| Primary deterministic matrix pairs | 55 | 24 direct + all 31 helper declarations |
| Direct declarations tested outside the primary matrix | 3 | chemistry molecule_analysis, chemistry chemical_equilibrium, statistics one_sample_t_test |
| Router direct contract pairs | 22 | 21 unique IDs; text_profile occurs for two subjects |
| Validator direct capability IDs | 18 | static allowlist; no per-subject map |
| Helper declarations in router | 0 | all 31 absent from _ENGINE_CONTRACTS |
| Helper declarations in validator | 0 | all 31 absent from _SUBJECT_ENGINE_CAPABILITIES |

The 55 primary matrix test cases plus three dedicated direct tests give at least one identified test path for all 58 subject-capability declarations. That is **test presence**, not correctness proof. The primary matrix asserts successful execution and result shape; it does not assert expected numerical output for every case.

---

## 1. Direct capability declarations — 27 subject/capability pairs

Legend:
- Matrix: present in tests/test_subject_engine_capability_matrix.py primary 55-case list.
- Router: present in QuestionRouter._ENGINE_CONTRACTS.
- Validator: present in EngineOutputValidator._SUBJECT_ENGINE_CAPABILITIES.
- Dedicated: separate test evidence outside the primary matrix.

| Subject | Capability ID | Matrix | Router | Validator | Additional identified evidence |
|---|---|---:|---:|---:|---|
| Mathematics | linear_equation | Yes | Yes | Yes | Input-contract and equation tests; no systematic independent-oracle record |
| Physics | projectile_motion | Yes | Yes | Yes | Primary execution matrix |
| Physics | linear_kinematics | Yes | Yes | Yes | Primary execution matrix; proposed CCM pilot |
| Physics | work_and_energy | Yes | Yes | Yes | Primary execution matrix |
| Chemistry | molecule_analysis | No | Yes | Yes | test_chemistry_optional_adapters.py; RDKit output sanity checks |
| Chemistry | reaction_balance | Yes | Yes | Yes | ChemPy/SymPy adapter test |
| Chemistry | chemical_equilibrium | No | Yes | Yes | test_chemistry_optional_adapters.py; Cantera mole-fraction sum check |
| Biology | dna_sequence_analysis | Yes | Yes | Yes | Edge/input behavior tests |
| Geography | great_circle_distance | Yes | Yes | Yes | Geography engine tests |
| Geography | spherical_polygon_area | Yes | Yes | Yes | Geography engine tests |
| ICT | base_conversion | Yes | Yes | Yes | Primary matrix; proposed CCM pilot |
| ICT | truth_table | Yes | Yes | Yes | Input-contract tests |
| ICT | boolean_expression_truth_table | Yes | Yes | Yes | Input-contract tests |
| Economics | market_equilibrium | Yes | Yes | Yes | Primary matrix |
| Economics | price_elasticity | Yes | Yes | Yes | Primary matrix |
| Statistics | descriptive_statistics | Yes | Yes | Yes | Primary matrix |
| Statistics | frequency_table | Yes | No | Yes | Primary matrix |
| Statistics | pearson_correlation | Yes | No | Yes | Primary matrix |
| Statistics | probability_distribution | Yes | No | No | test_statistics_probability.py includes analytic expected-value cases |
| Statistics | hypothesis_test | Yes | No | No | test_statistics_probability.py checks supported test families and input boundaries |
| Statistics | one_sample_t_test | No | Yes | No | test_subject_engine_batch.py checks SciPy tool, degrees of freedom and p-value range |
| Electronics | ohms_law | Yes | Yes | No | test_subject_engine_batch.py and edge-case tests |
| Astronomy | kepler_orbital_period | Yes | Yes | No | test_subject_engine_batch.py |
| English | text_profile | Yes | Yes | No | Same capability ID string also used by Bangla |
| Bangla | text_profile | Yes | Yes | No | Same capability ID string also used by English |
| Music | midi_pitch_frequency | Yes | Yes | No | test_subject_engine_batch.py and edge-case tests |
| Computer Science | python_static_analysis | Yes | No | No | tests/test_python_static_analysis.py |

### 1.1 Direct declaration gaps

Router is missing five direct subject-capability pairs:
- statistics.frequency_table;
- statistics.pearson_correlation;
- statistics.probability_distribution;
- statistics.hypothesis_test;
- computer_science.python_static_analysis.

The router includes 22 subject/capability pairs across 21 unique ID strings because English and Bangla both use text_profile.

The validator contains 18 unique direct ID strings. It does not include:
- statistics.probability_distribution;
- statistics.hypothesis_test;
- statistics.one_sample_t_test;
- electronics.ohms_law;
- astronomy.kepler_orbital_period;
- english.text_profile / bangla.text_profile;
- music.midi_pitch_frequency;
- computer_science.python_static_analysis.

The validator's static set is not subject-scoped; text_profile is one ID shared by two subject engines.

---

## 2. Cross-discipline helper declarations — 31 subject/capability pairs

All 31 helper declarations are present in the primary 55-case execution matrix. None appears in QuestionRouter._ENGINE_CONTRACTS or EngineOutputValidator._SUBJECT_ENGINE_CAPABILITIES.

| Subject | Capability ID | Matrix | Router | Validator | Stronger identified tests |
|---|---|---:|---:|---:|---|
| Accounting & Finance | financial_ratios | Yes | No | No | Smoke only in primary matrix |
| Accounting & Finance | straight_line_depreciation | Yes | No | No | Smoke only in primary matrix |
| Accounting & Finance | cash_conversion_cycle | Yes | No | No | 25 regression cases + metamorphic invariance |
| Arts & Design | color_contrast | Yes | No | No | Metamorphic symmetry test |
| Arts & Design | hsl_color_harmony | Yes | No | No | Smoke only in primary matrix |
| Arts & Design | palette_contrast_audit | Yes | No | No | 25 regression cases; comparison uses color_contrast handler as a reference |
| Business & Management | break_even_analysis | Yes | No | No | Smoke only in primary matrix |
| Business & Management | unit_economics | Yes | No | No | Smoke only in primary matrix |
| Business & Management | discounted_cash_flow | Yes | No | No | Smoke only in primary matrix |
| Business & Management | inventory_turnover | Yes | No | No | 25 regression cases + metamorphic scaling test |
| Engineering | axial_member_analysis | Yes | No | No | Smoke only in primary matrix |
| Engineering | simply_supported_beam_center_load | Yes | No | No | Smoke only in primary matrix |
| Engineering | thermal_expansion | Yes | No | No | 25 regression cases + metamorphic scaling test |
| Health & Sports Science | session_training_load | Yes | No | No | Smoke only in primary matrix |
| Health & Sports Science | weekly_training_load_summary | Yes | No | No | Smoke only in primary matrix |
| History | chronology_audit | Yes | No | No | Smoke only in primary matrix |
| History | timeline_interval_analysis | Yes | No | No | Smoke only in primary matrix |
| Law | legal_citation_completeness | Yes | No | No | Smoke only in primary matrix |
| Law | irac_structure_check | Yes | No | No | Smoke only in primary matrix |
| Philosophy & Ethics | argument_structure | Yes | No | No | Smoke only in primary matrix |
| Philosophy & Ethics | propositional_truth_table | Yes | No | No | Smoke only in primary matrix |
| Philosophy & Ethics | propositional_argument_validity | Yes | No | No | 25 regression cases + metamorphic invariance |
| Political Science | dhondt_seat_allocation | Yes | No | No | Smoke only in primary matrix |
| Political Science | largest_remainder_allocation | Yes | No | No | Smoke only in primary matrix |
| Political Science | voter_turnout | Yes | No | No | 25 regression cases + metamorphic scaling test |
| Psychology | likert_scale_score | Yes | No | No | Smoke only in primary matrix |
| Psychology | cronbach_alpha | Yes | No | No | Smoke only in primary matrix |
| Psychology | z_score_standardization | Yes | No | No | 25 regression cases + metamorphic invariance |
| Sociology & Anthropology | categorical_crosstab | Yes | No | No | Smoke only in primary matrix |
| Sociology & Anthropology | shannon_diversity | Yes | No | No | Smoke only in primary matrix |
| Sociology & Anthropology | gini_coefficient | Yes | No | No | 25 regression cases + metamorphic invariance |

### 2.1 Helper test strength

The current 200-case regression suite registers eight helper capabilities, with 25 fixtures each:
- cash_conversion_cycle;
- palette_contrast_audit;
- inventory_turnover;
- thermal_expansion;
- propositional_argument_validity;
- voter_turnout;
- z_score_standardization;
- gini_coefficient.

The metamorphic suite has eight invariant tests:
- cash_conversion_cycle;
- color_contrast;
- inventory_turnover;
- thermal_expansion;
- propositional_argument_validity;
- voter_turnout;
- z_score_standardization;
- gini_coefficient.

The union is nine helper IDs with either regression or metamorphic evidence. The other 22 helper IDs are only shown in the primary execution matrix within the inspected test inventory.

The palette_contrast_audit regression compares its aggregate result with the color_contrast engine handler. This is useful cross-checking but is a common-mode comparison, not an independent external oracle.

---

## 3. What the primary 55-case matrix proves

tests/test_subject_engine_capability_matrix.py contains 55 unique subject/capability pairs:
- 24 direct declarations;
- all 31 cross-discipline helper declarations.

The test asserts:
- GlobalCore.route response is successful;
- status is executed;
- result is a dictionary;
- result.ok is true.

It does not assert expected numerical output for every case. Therefore it is a deterministic execution smoke matrix, not a correctness oracle matrix.

The three direct declarations outside this matrix have separate test paths:
- chemistry.molecule_analysis and chemistry.chemical_equilibrium in test_chemistry_optional_adapters.py;
- statistics.one_sample_t_test in test_subject_engine_batch.py.

Those separate tests are narrow:
- molecule_analysis checks RDKit-derived formula/atom count;
- chemical_equilibrium checks successful Cantera execution and that mole fractions sum approximately to one;
- one_sample_t_test checks that SciPy is selected, degrees of freedom are correct and p-value is in [0,1], but does not compare to an independently calculated expected p-value.

---

## 4. Independent correctness evidence

No complete 58-declaration independent-oracle matrix was found.

Current evidence types:
1. **Execution smoke:** primary 55-case matrix. Proves handlers execute, not mathematical correctness.
2. **Expected-value regression:** 200 cases over eight helper capabilities. Several expected values are calculated in test code from input formulas. These are useful independent test-side calculations but are not a vetted external library/reference corpus.
3. **Metamorphic properties:** eight invariants. These detect inconsistency but do not prove the baseline result is correct.
4. **Optional library checks:** RDKit, ChemPy, Cantera and SciPy are used in selected paths. A library used by the handler is not automatically an independent oracle for that same handler.
5. **Validator recomputation:** selected direct capabilities are recomputed in EngineOutputValidator. Shared formula assumptions can still create common-mode errors.
6. **External references:** no per-capability source/version/edition citation matrix is present for Chemistry, Biology, Physics, Astronomy or other scientific domains.

The correct label is **partial correctness evidence**, not “58 verified capabilities”.

---

## 5. Learner API reachability is narrower than direct engine tests

Direct tests call GlobalCore.route(subject, capability, payload). This bypasses:
- AI question understanding;
- QuestionRouter contract selection;
- TaskPlanner candidate selection;
- ExecutionOrchestrator plan binding;
- EngineOutputValidator acceptance;
- final lesson generation/release envelope;
- frontend rendering and disclosure.

Current route facts:
- QuestionRouter knows 22 direct subject-capability pairs and omits the five listed in section 1.1.
- It knows none of the 31 cross-discipline helper IDs.
- EngineOutputValidator allows 18 unique direct IDs and none of the 31 helper IDs.
- Explicit subject selection in api/index.py currently sets domain_query for registered subjects. It does not automatically select all direct deterministic handlers.
- The TaskPlanner/catalogue and orchestrator have a manifest-hash binding, but this does not fill router/validator gaps.

Therefore “55 direct execution cases pass” must not be restated as “55 capabilities are available through the learner-facing lesson route”.

---

## 6. Resource and verification metadata

The current capability_catalog output explicitly reports:
- input field types: not_declared;
- subject output schema: not_declared;
- resource profile: unmeasured;
- timeout policy: not_enforced;
- verification status: not_assessed_by_catalog.

There is no source-derived per-capability CPU/memory/wall-time benchmark in the current catalogue.

Before any capability is admitted to production, record:
- maximum input size and complexity;
- worst-case algorithmic behavior;
- CPU and peak RSS;
- optional dependency/model size;
- timeout and cancellation behavior;
- output-size cap;
- oracle/reference and tolerance;
- failure taxonomy;
- release state.

---

## 7. Correct priority order

1. **Route/validator parity:** derive both contracts from the canonical capability declaration source; do not add every ID blindly.
2. **Correctness:** build independent oracle fixtures for the high-risk numeric/scientific capabilities.
3. **Resource limits:** measure CPU, RSS, input complexity and timeout before public admission.
4. **API end-to-end:** test natural question → route → plan → execute → validate → lesson release → UI.
5. **Domain review:** Chemistry/Biology/Astronomy/Physics and legal/health-related claims need appropriate references and review boundaries.
6. **Learner evaluation:** only after correctness and release safety, measure learning gain, retention and transfer.

Suggested first oracle pilots remain Physics linear_kinematics and ICT base_conversion, subject to the PR-0 approval gate in document 161.

---

## 8. Evidence status

| Question | Current answer |
|---|---|
| Are 25 engines registered? | YES, source-verified |
| Are 58 subject-capability declarations present? | YES, 27 direct + 31 helper |
| Are there 58 unique ID strings? | NO, 57 unique strings because text_profile is shared by two subjects |
| Are 55 matrix pairs present? | YES, 24 direct + 31 helper |
| Are the other three direct declarations tested elsewhere? | YES, narrow dedicated tests identified |
| Does every declaration have a robust correctness oracle? | NO |
| Are 31 helpers routed by QuestionRouter? | NO |
| Are 31 helpers allowed by EngineOutputValidator? | NO |
| Does the learner UI directly select every deterministic capability? | NO |
| Are typed schemas complete? | NO |
| Are resource profiles measured? | NO |
| Is live production deployment verified? | NO |

**Final status: IN_RESEARCH / DRAFT.** The inventory is source-derived and identifies the exact declaration/test/route/validator gaps. It does not authorize changing routing, validator allowlists or production admission.
