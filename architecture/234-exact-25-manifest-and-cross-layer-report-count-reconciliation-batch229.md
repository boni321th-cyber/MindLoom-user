# Exact 25-Manifest CCM Inventory & Cross-Layer Record Count Reconciliation

**Document ID:** MINDLOOM-ARCH-COUNTS-234  
**Research batch:** 229  
**Status:** IN_RESEARCH / DRAFT — static count reconciliation only; report not generated  
**Source baseline:** main HEAD 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Parents:** Documents 205–208, 226–233.

## 1. Executive finding

The report-only CCM inventory has a stable expected source shape:
- 25 subject manifests;
- 19 GlobalCore subject aliases;
- 50 inherited retrieval-name registrations (two per subject);
- 58 subject-specific declarations;
- 108 raw subject-scoped registrations;
- 3 shared callable registrations;
- 111 raw registration records total;
- 55 unique direct deterministic test cases;
- 25 domain_query router entries;
- 22 knowledge_search router entries;
- 22 custom subject capability router entries;
- 69 total router capability entries;
- 28 allowed subject labels/IDs in _ALLOWED_SUBJECTS;
- 19 validator subject allowlist entries (domain_query + 18 subject-specific IDs);
- 3 separate shared validator branches.

If owner approval confirms domain_query as an alias of knowledge_search, candidate active behavior identities become 86 (25 retrieval + 58 subject-specific + 3 shared), with 25 legacy alias names. This 86 count is a proposal only; the current catalogue still reports 111 raw registration rows.

## 2. Exact 25-subject registration inventory

Each subject inherits domain_query and knowledge_search. The table shows the local subject-specific declarations and direct test cases.

| Subject | Local capability declarations | Local count | Direct matrix cases | Raw registrations incl. 2 inherited |
|---|---|---:|---:|---:|
| astronomy | kepler_orbital_period | 1 | 1 | 3 |
| bangla | text_profile | 1 | 1 | 3 |
| biology | dna_sequence_analysis | 1 | 1 | 3 |
| chemistry | molecule_analysis; reaction_balance; chemical_equilibrium | 3 | 1 | 5 |
| economics | market_equilibrium; price_elasticity | 2 | 2 | 4 |
| electronics | ohms_law | 1 | 1 | 3 |
| english | text_profile | 1 | 1 | 3 |
| geography | great_circle_distance; spherical_polygon_area | 2 | 2 | 4 |
| ict | base_conversion; truth_table; boolean_expression_truth_table | 3 | 3 | 5 |
| mathematics | linear_equation | 1 | 1 | 3 |
| music | midi_pitch_frequency | 1 | 1 | 3 |
| physics | projectile_motion; linear_kinematics; work_and_energy | 3 | 3 | 5 |
| statistics | descriptive_statistics; frequency_table; pearson_correlation; probability_distribution; hypothesis_test; one_sample_t_test | 6 | 5 | 8 |
| computer_science | python_static_analysis | 1 | 1 | 3 |
| accounting_finance | financial_ratios; straight_line_depreciation; cash_conversion_cycle | 3 | 3 | 5 |
| arts_design | color_contrast; hsl_color_harmony; palette_contrast_audit | 3 | 3 | 5 |
| business_management | break_even_analysis; unit_economics; discounted_cash_flow; inventory_turnover | 4 | 4 | 6 |
| engineering | axial_member_analysis; simply_supported_beam_center_load; thermal_expansion | 3 | 3 | 5 |
| health_sports_science | session_training_load; weekly_training_load_summary | 2 | 2 | 4 |
| history | chronology_audit; timeline_interval_analysis | 2 | 2 | 4 |
| law | legal_citation_completeness; irac_structure_check | 2 | 2 | 4 |
| philosophy_ethics | argument_structure; propositional_truth_table; propositional_argument_validity | 3 | 3 | 5 |
| political_science | dhondt_seat_allocation; largest_remainder_allocation; voter_turnout | 3 | 3 | 5 |
| psychology | likert_scale_score; cronbach_alpha; z_score_standardization | 3 | 3 | 5 |
| sociology_anthropology | categorical_crosstab; shannon_diversity; gini_coefficient | 3 | 3 | 5 |
| **Total** | **58 declarations** | **58** | **55** | **108** |

The 55-case test matrix contains 55 unique subject:capability pairs; there are no duplicate pairs in the cases block. Three declarations lack a direct matrix case:
- chemistry:molecule_analysis;
- chemistry:chemical_equilibrium;
- statistics:one_sample_t_test.

This is source/test-definition inventory. The test matrix was not executed in this batch.

## 3. Shared registry

EngineRegistry.build_default_registry defines exactly three shared callable entries:
- safe_arithmetic;
- symbolic_math;
- graph_engine.

They have shared scope and should appear once in the report, not once per subject. The report-only enumeration should call capability_catalog(subject, include_shared=False) for each subject and one general/shared call to avoid duplicated shared rows.

## 4. Alias inventory

GlobalCore._ALIASES contains 19 explicit aliases:
- math → mathematics;
- geo → geography;
- environment → geography;
- computer/ict → ict;
- song → music;
- songs → music;
- business → business_management;
- management → business_management;
- accounting → accounting_finance;
- finance → accounting_finance;
- sociology → sociology_anthropology;
- anthropology → sociology_anthropology;
- politics → political_science;
- philosophy → philosophy_ethics;
- ethics → philosophy_ethics;
- health → health_sports_science;
- sports science → health_sports_science;
- arts → arts_design;
- design → arts_design.

These are GlobalCore runtime aliases, not all router-accepted values. Do not assume an alias is accepted at every API boundary.

## 5. Router snapshot counts

Current QuestionRouter._ENGINE_CONTRACTS contains:
- 25 domain_query entries;
- 22 knowledge_search entries (mathematics, physics and chemistry are missing);
- 22 custom subject capability entries;
- total: 69 capability entries.

The 22 custom router entries are:
- mathematics: linear_equation;
- physics: projectile_motion, linear_kinematics, work_and_energy;
- chemistry: molecule_analysis, reaction_balance, chemical_equilibrium;
- biology: dna_sequence_analysis;
- geography: great_circle_distance, spherical_polygon_area;
- ict: base_conversion, truth_table, boolean_expression_truth_table;
- economics: market_equilibrium, price_elasticity;
- statistics: descriptive_statistics, one_sample_t_test;
- electronics: ohms_law;
- astronomy: kepler_orbital_period;
- english: text_profile;
- bangla: text_profile;
- music: midi_pitch_frequency.

The other 36 of 58 subject-specific declarations are not explicit custom router choices. They must not be auto-promoted to free-text LLM selection; use structured-input or clarification dispositions from the approved contract.

QuestionRouter._ALLOWED_SUBJECTS contains 28 entries: 25 canonical subject IDs plus math, science and general. It includes only one of the 19 GlobalCore aliases (math). Other aliases are not router-accepted in the current policy.

## 6. Validator snapshot counts

EngineOutputValidator._SUBJECT_ENGINE_CAPABILITIES contains 19 names:
- domain_query;
- 18 subject-specific IDs.

The 18 subject-specific entries are:
dna_sequence_analysis, great_circle_distance, spherical_polygon_area, molecule_analysis, reaction_balance, chemical_equilibrium, projectile_motion, linear_kinematics, work_and_energy, linear_equation, base_conversion, truth_table, boolean_expression_truth_table, descriptive_statistics, frequency_table, pearson_correlation, market_equilibrium, price_elasticity.

Overlap with the 22 router custom IDs is 16:
- linear_equation;
- three Physics IDs;
- three Chemistry IDs;
- dna_sequence_analysis;
- two Geography IDs;
- three ICT IDs;
- two Economics IDs;
- descriptive_statistics.

Six router-exposed custom IDs are absent from the validator allowlist:
ohms_law, kepler_orbital_period, text_profile (English), text_profile (Bangla), midi_pitch_frequency and one_sample_t_test.

Two validator-only subject IDs are not explicit router custom choices:
frequency_table and pearson_correlation.

The validator also has separate branches for shared arithmetic/symbolic/graph tools. These three must be represented in the report as shared validation branches, not counted as subject capability allowlist entries.

## 7. Cross-layer counts summary

| Inventory layer | Count | Status semantics |
|---|---:|---|
| Subject manifests | 25 | Source declarations |
| GlobalCore aliases | 19 | Source alias map |
| Inherited retrieval registrations | 50 | Two raw names per subject |
| Subject-specific declarations | 58 | Capability declarations |
| Raw subject-scoped registrations | 108 | 50 + 58 |
| Shared callable registrations | 3 | Shared scope |
| Raw registration rows | 111 | Current source/catalog projection |
| Candidate canonical behavior identities | 86 | Pending alias decision |
| Direct deterministic cases | 55 | Test definitions, not fresh pass evidence |
| Missing direct test cases | 3 | Explicitly identified |
| Router capability entries | 69 | Current handwritten contract map |
| Router allowed subject values | 28 | Current handwritten set |
| Validator subject allowlist entries | 19 | domain_query + 18 custom IDs |
| Shared validator branches | 3 | Separate shared path |

## 8. Report record requirements and count assertions

A generated report should include:
- 25 SubjectRecord objects;
- 19 AliasRecord objects;
- 111 raw RegistrationRecord objects;
- 3 SharedCallableRecord objects if shared entries are separated from registrations (otherwise they are a subset of the 111; do not double-count);
- 69 RouterPolicyRecord objects;
- 28 AllowedSubjectRecord values;
- 19 ValidatorAllowlistRecord values;
- 3 SharedValidatorBranch records;
- 55 direct test reference records;
- 3 missing direct-test findings;
- 6 router-validator mismatch findings;
- 2 validator-only route findings;
- 36 undeclared custom router choice findings;
- 3 missing knowledge_search router entries;
- 18 GlobalCore aliases absent from QuestionRouter allowed set.

Count definitions must be documented. If SharedCallableRecord is a typed view over the same 3 RegistrationRecord objects, the total raw registration count remains 111, not 114.

## 9. Report consistency checks

The report generator must fail or mark unresolved when:
- any of the 25 subject manifests cannot be loaded;
- manifest declaration count differs from the sum of raw rows;
- a raw registration has no scope-qualified identity;
- inherited declarations are misclassified as local;
- shared callable rows are duplicated;
- router/validator snapshot count does not match parsed source;
- direct test references include duplicates or unknown capability IDs;
- a test definition is incorrectly marked passed;
- alias normalization collides with a canonical subject ID;
- a report count is hardcoded rather than computed from records.

## 10. Status and next work

- Expected source counts reconciled statically.
- All 55 test pairs confirmed unique from the cases block.
- The report was not generated.
- The test matrix was not executed.
- No source/test/dependency/CI/API/database/migration/merge/deployment changed.

**Status remains IN_RESEARCH / DRAFT.**

**Next:** Batch 230 — inspect exact source manifest records for all 25 subjects and validate the count model against the live capability_catalog output shape in a safe, no-handler, no-optional-import process. If that process cannot be executed in the current environment, keep the output explicitly unverified and refine static parser acceptance criteria. No runtime policy changes.
