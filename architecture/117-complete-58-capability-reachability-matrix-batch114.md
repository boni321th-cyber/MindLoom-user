# 117 — Complete 58-Capability Lesson-Route Reachability Matrix

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 114  
**Document ID:** MINDLOOM-58-CAPABILITY-REACHABILITY-117  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — static source crosswalk; no route tests run  
**Repository:** boni321th-cyber/MindLoom-user  
**Source:** main 56bb17cee4f6416a10aa33e1bd8664a921ac86aa  
**Parent:** Batch 113 / document 116  
**Scope:** cross-reference every one of the 58 domain capability entries against GlobalCore registration, QuestionRouter contract presence, EngineOutputValidator allowlist presence, and explicit-subject API behavior.  
**Change type:** Documentation only. No code, tests, dependencies, database, merge or deployment changed.

---

## 0. Executive result

The 58-entry crosswalk produces these mutually exclusive states:

<|endoftext|>
| State | Count | Meaning |
|---|---:|---|
| Router + validator present | 16 | model can select and validator recognizes the name |
| Router present, validator missing | 6 | selection possible but output is blocked |
| Validator present, router missing | 2 | validator knows the name but model cannot select it through current router contract |
| Missing from both | 3 | neither route contract nor output validator supports it |
| Shared helper missing from both | 31 | registered in subject wrapper manifests, but no route or validator contract |
| **Total** | **58** | 27 direct + 31 shared helper IDs |

Even the 16 entries in the first row are not guaranteed to execute from an explicit subject-selection request: api/index.py overwrites every non-general selected subject's engine capability with domain_query.

The lesson route is therefore not a complete operational path for the 58 registered capabilities.

---

## 1. Crosswalk rules

Sources:
- GlobalCore subject engine manifests;
- QuestionRouter._ENGINE_CONTRACTS;
- EngineOutputValidator._SUBJECT_ENGINE_CAPABILITIES;
- api/index.py explicit subject override.

Labels:
- REG+ROUTE+VALIDATOR: declared, router selectable and validator name present.
- REG+ROUTE / VALIDATOR_MISSING: router can select but output validator blocks it.
- REG+VALIDATOR / ROUTER_MISSING: validator has a contract name but router cannot select it.
- REG_ONLY: registered but absent from both route and validator lists.
- SUBJECT_OVERRIDE_BYPASS: any direct route is replaced by domain_query when explicit non-general subject is supplied.

A validator name being present does not mean independent correctness. Several entries receive only structural/finite checks and remain needs_review.

---

## 2. Direct capabilities — 27 entries

| Subject | Capability | Router | Validator | Crosswalk state |
|---|---|---|---|---|
| Astronomy | kepler_orbital_period | Yes | No | REG+ROUTE / VALIDATOR_MISSING |
| Bangla | text_profile | Yes | No | REG+ROUTE / VALIDATOR_MISSING |
| Biology | dna_sequence_analysis | Yes | Yes | REG+ROUTE+VALIDATOR |
| Chemistry | molecule_analysis | Yes | Yes | REG+ROUTE+VALIDATOR |
| Chemistry | reaction_balance | Yes | Yes | REG+ROUTE+VALIDATOR |
| Chemistry | chemical_equilibrium | Yes | Yes | REG+ROUTE+VALIDATOR |
| Computer Science | python_static_analysis | No | No | REG_ONLY |
| Economics | market_equilibrium | Yes | Yes | REG+ROUTE+VALIDATOR |
| Economics | price_elasticity | Yes | Yes | REG+ROUTE+VALIDATOR |
| Electronics | ohms_law | Yes | No | REG+ROUTE / VALIDATOR_MISSING |
| English | text_profile | Yes | No | REG+ROUTE / VALIDATOR_MISSING |
| Geography | great_circle_distance | Yes | Yes | REG+ROUTE+VALIDATOR |
| Geography | spherical_polygon_area | Yes | Yes | REG+ROUTE+VALIDATOR |
| ICT | base_conversion | Yes | Yes | REG+ROUTE+VALIDATOR |
| ICT | truth_table | Yes | Yes | REG+ROUTE+VALIDATOR |
| ICT | boolean_expression_truth_table | Yes | Yes | REG+ROUTE+VALIDATOR |
| Mathematics | linear_equation | Yes | Yes | REG+ROUTE+VALIDATOR |
| Music | midi_pitch_frequency | Yes | No | REG+ROUTE / VALIDATOR_MISSING |
| Physics | projectile_motion | Yes | Yes | REG+ROUTE+VALIDATOR |
| Physics | linear_kinematics | Yes | Yes | REG+ROUTE+VALIDATOR |
| Physics | work_and_energy | Yes | Yes | REG+ROUTE+VALIDATOR |
| Statistics | descriptive_statistics | Yes | Yes | REG+ROUTE+VALIDATOR |
| Statistics | frequency_table | No | Yes | REG+VALIDATOR / ROUTER_MISSING |
| Statistics | pearson_correlation | No | Yes | REG+VALIDATOR / ROUTER_MISSING |
| Statistics | probability_distribution | No | No | REG_ONLY |
| Statistics | hypothesis_test | No | No | REG_ONLY |
| Statistics | one_sample_t_test | Yes | No | REG+ROUTE / VALIDATOR_MISSING |

Totals:
- router + validator: 16;
- router but validator missing: 6;
- validator but router missing: 2;
- neither: 3.

---

## 3. Shared helper capabilities — 31 entries

All 31 are registered through the 11 source-grounded wrapper engines and cross_discipline_capabilities. None appears in QuestionRouter._ENGINE_CONTRACTS or EngineOutputValidator._SUBJECT_ENGINE_CAPABILITIES.

| Subject | Capability | Router | Validator | State |
|---|---|---|---|---|
| Accounting & Finance | financial_ratios | No | No | REG_ONLY |
| Accounting & Finance | straight_line_depreciation | No | No | REG_ONLY |
| Accounting & Finance | cash_conversion_cycle | No | No | REG_ONLY |
| Arts & Design | color_contrast | No | No | REG_ONLY |
| Arts & Design | hsl_color_harmony | No | No | REG_ONLY |
| Arts & Design | palette_contrast_audit | No | No | REG_ONLY |
| Business Management | break_even_analysis | No | No | REG_ONLY |
| Business Management | unit_economics | No | No | REG_ONLY |
| Business Management | discounted_cash_flow | No | No | REG_ONLY |
| Business Management | inventory_turnover | No | No | REG_ONLY |
| Engineering | axial_member_analysis | No | No | REG_ONLY |
| Engineering | simply_supported_beam_center_load | No | No | REG_ONLY |
| Engineering | thermal_expansion | No | No | REG_ONLY |
| Health & Sports Science | session_training_load | No | No | REG_ONLY |
| Health & Sports Science | weekly_training_load_summary | No | No | REG_ONLY |
| History | chronology_audit | No | No | REG_ONLY |
| History | timeline_interval_analysis | No | No | REG_ONLY |
| Law | legal_citation_completeness | No | No | REG_ONLY |
| Law | irac_structure_check | No | No | REG_ONLY |
| Philosophy & Ethics | argument_structure | No | No | REG_ONLY |
| Philosophy & Ethics | propositional_truth_table | No | No | REG_ONLY |
| Philosophy & Ethics | propositional_argument_validity | No | No | REG_ONLY |
| Political Science | dhondt_seat_allocation | No | No | REG_ONLY |
| Political Science | largest_remainder_allocation | No | No | REG_ONLY |
| Political Science | voter_turnout | No | No | REG_ONLY |
| Psychology | likert_scale_score | No | No | REG_ONLY |
| Psychology | cronbach_alpha | No | No | REG_ONLY |
| Psychology | z_score_standardization | No | No | REG_ONLY |
| Sociology & Anthropology | categorical_crosstab | No | No | REG_ONLY |
| Sociology & Anthropology | shannon_diversity | No | No | REG_ONLY |
| Sociology & Anthropology | gini_coefficient | No | No | REG_ONLY |

Total shared-helper entries: 31, all REG_ONLY.

---

## 4. Base retrieval declarations (outside the 58)

Each of the 25 engines also registers:
- domain_query;
- knowledge_search.

Both currently load the same _search_knowledge handler for that subject.

Validator:
- domain_query is present;
- knowledge_search is absent.

QuestionRouter:
- domain_query appears in subject contracts;
- knowledge_search appears in several subject contracts.

Therefore knowledge_search may be selectable but blocked by output validation. The explicit subject override to domain_query masks this on the explicit-subject path.

These 50 declarations must remain separate from the 58 domain capability entries. They are retrieval aliases, not 50 additional deterministic domain algorithms.

---

## 5. Explicit subject selection changes the crosswalk

For every request where selected_subject != general, api/index.py overwrites:
- route.engine_capability = domain_query;
- route.engine_payload = {query: original question}.

This means the 16 entries classified REG+ROUTE+VALIDATOR are only potentially reachable when the request follows automatic subject routing and the router selects that capability. They are not reached through the explicit subject path as currently written.

Examples:
- explicit Physics → domain_query instead of linear_kinematics/projectile_motion/work_and_energy;
- explicit Chemistry → domain_query instead of molecule_analysis/reaction_balance/chemical_equilibrium;
- explicit Economics → domain_query instead of market_equilibrium/price_elasticity;
- explicit Mathematics → domain_query instead of linear_equation.

This is why the matrix reports metadata reachability, not guaranteed learner-route reachability.

---

## 6. Independent verification is a separate axis

The 18 direct IDs recognized by EngineOutputValidator do not all have independent recomputation.

Current subject-level independent recomputation paths:
- linear_kinematics;
- projectile_motion;
- work_and_energy;
- market_equilibrium;
- price_elasticity;
- great_circle_distance;
- base_conversion.

Other allowed IDs may only receive structure/finite-value checks and a needs_review state. The output validator itself warns that structure validation does not establish correctness.

The 31 shared helpers currently have no output-validator contract at all, so no capability-specific release state is established by this layer.

---

## 7. Required single-source-of-truth correction

One versioned manifest should be authoritative for:
- capability registration;
- subject ownership;
- router intent/tags;
- typed input schema;
- required/optional fields;
- output schema;
- output validator strategy;
- oracle profile;
- execution class/resource limits;
- fallback policy;
- production admission state.

Generate:
- QuestionRouter allowed capability contracts;
- TaskPlanner plan validation;
- EngineOutputValidator dispatch;
- dependency audit report;
- test coverage report;

from the same manifest version/hash.

The LLM must not be able to invent capability IDs or payload fields. Explicit subject selection narrows subject ownership but does not overwrite a valid capability selection.

---

## 8. Priority order

1. Fix explicit-subject override so a valid subject capability survives.
2. Add validator profiles for the 6 router-only capabilities or mark them NOT_ADMITTED.
3. Add route contracts for the 2 validator-only statistics capabilities.
4. Add explicit route/validator policy for the 3 direct capabilities missing from both.
5. Add route and validator contracts for all 31 shared helper capabilities.
6. Decide whether knowledge_search remains an alias or is removed from router contracts.
7. Add end-to-end tests for all 58 entries in both explicit and automatic subject modes.
8. Only then update the production readiness ledger.

No capability should be marked reachable just because it exists in the manifest.

---

## 9. Exit state

- 58-entry matrix completed from current source lists.
- 16 direct entries are named in both router and validator.
- 6 direct entries are router-only.
- 2 direct entries are validator-only.
- 3 direct entries are missing from both.
- 31 shared helpers are missing from both.
- Explicit subject path overwrites direct capability selection.
- Independent oracle coverage is a separate incomplete axis.
- No code/tests/dependencies/database/deployment changed.

**Final status:** IN_RESEARCH / DRAFT. This matrix provides the concrete per-capability reachability evidence needed before implementing a single-source-of-truth capability manifest.
