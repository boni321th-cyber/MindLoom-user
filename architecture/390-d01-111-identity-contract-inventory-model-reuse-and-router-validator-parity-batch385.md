# D-01 Full 111-Identity Contract Inventory, Shared-Model Reuse Proof and Router/Validator Parity Closure Plan — Batch 385

**Document ID:** MINDLOOM-ARCH-390  
**Research batch:** 385  
**Status:** IN_RESEARCH / DRAFT — inventory and parity closure design; no models or code created  
**Application source baseline:** main 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Parent:** Documents 386–389  
**Decision:** D-01 remains PENDING owner approval

---

## 1. Executive result

The full inventory contains exactly 111 contract identities:
- 50 inherited subject contracts: 25 × domain_query + knowledge_search;
- 27 direct custom declarations;
- 31 shared-handler custom registrations;
- three global tools.

The subject-scoped subtotal is 108. The global subtotal is three. Every identity requires one input-model reference and one output-model reference, giving 222 references. The model class itself may be reused across identities only when exact structural and semantic equivalence is documented.

This batch provides:
- the 50 inherited identity rows;
- all 58 custom subject identity rows;
- all three global tool rows;
- model reuse rules;
- exact current QuestionRouter and EngineOutputValidator parity sets;
- one shared contract registry snapshot/digest proposal.

No models, fixtures, tests or runtime code were created.

## 2. Complete inherited base inventory (50)

All 25 subject engines inherit SourceGroundedSubjectEngine. Its constructor declares domain_query and knowledge_search, both requiring query and using the same _search_knowledge handler.

| Identity | Source type | Subject | Capability | Input / output model reference | Current route/validator parity |
|---|---|---|---|---|---|
| BASE-astronomy-DQ | inherited | astronomy | domain_query | KnowledgeQueryInputV1 / KnowledgeRetrievalOutputV1 | router yes; validator yes |
| BASE-bangla-DQ | inherited | bangla | domain_query | KnowledgeQueryInputV1 / KnowledgeRetrievalOutputV1 | router yes; validator yes |
| BASE-biology-DQ | inherited | biology | domain_query | KnowledgeQueryInputV1 / KnowledgeRetrievalOutputV1 | router yes; validator yes |
| BASE-chemistry-DQ | inherited | chemistry | domain_query | KnowledgeQueryInputV1 / KnowledgeRetrievalOutputV1 | router yes; validator yes |
| BASE-economics-DQ | inherited | economics | domain_query | KnowledgeQueryInputV1 / KnowledgeRetrievalOutputV1 | router yes; validator yes |
| BASE-electronics-DQ | inherited | electronics | domain_query | KnowledgeQueryInputV1 / KnowledgeRetrievalOutputV1 | router yes; validator yes |
| BASE-english-DQ | inherited | english | domain_query | KnowledgeQueryInputV1 / KnowledgeRetrievalOutputV1 | router yes; validator yes |
| BASE-geography-DQ | inherited | geography | domain_query | KnowledgeQueryInputV1 / KnowledgeRetrievalOutputV1 | router yes; validator yes |
| BASE-ict-DQ | inherited | ict | domain_query | KnowledgeQueryInputV1 / KnowledgeRetrievalOutputV1 | router yes; validator yes |
| BASE-mathematics-DQ | inherited | mathematics | domain_query | KnowledgeQueryInputV1 / KnowledgeRetrievalOutputV1 | router yes; validator yes |
| BASE-music-DQ | inherited | music | domain_query | KnowledgeQueryInputV1 / KnowledgeRetrievalOutputV1 | router yes; validator yes |
| BASE-physics-DQ | inherited | physics | domain_query | KnowledgeQueryInputV1 / KnowledgeRetrievalOutputV1 | router yes; validator yes |
| BASE-statistics-DQ | inherited | statistics | domain_query | KnowledgeQueryInputV1 / KnowledgeRetrievalOutputV1 | router yes; validator yes |
| BASE-history-DQ | inherited | history | domain_query | KnowledgeQueryInputV1 / KnowledgeRetrievalOutputV1 | router yes; validator yes |
| BASE-computer_science-DQ | inherited | computer_science | domain_query | KnowledgeQueryInputV1 / KnowledgeRetrievalOutputV1 | router yes; validator yes |
| BASE-business_management-DQ | inherited | business_management | domain_query | KnowledgeQueryInputV1 / KnowledgeRetrievalOutputV1 | router yes; validator yes |
| BASE-accounting_finance-DQ | inherited | accounting_finance | domain_query | KnowledgeQueryInputV1 / KnowledgeRetrievalOutputV1 | router yes; validator yes |
| BASE-psychology-DQ | inherited | psychology | domain_query | KnowledgeQueryInputV1 / KnowledgeRetrievalOutputV1 | router yes; validator yes |
| BASE-sociology_anthropology-DQ | inherited | sociology_anthropology | domain_query | KnowledgeQueryInputV1 / KnowledgeRetrievalOutputV1 | router yes; validator yes |
| BASE-political_science-DQ | inherited | political_science | domain_query | KnowledgeQueryInputV1 / KnowledgeRetrievalOutputV1 | router yes; validator yes |
| BASE-philosophy_ethics-DQ | inherited | philosophy_ethics | domain_query | KnowledgeQueryInputV1 / KnowledgeRetrievalOutputV1 | router yes; validator yes |
| BASE-law-DQ | inherited | law | domain_query | KnowledgeQueryInputV1 / KnowledgeRetrievalOutputV1 | router yes; validator yes |
| BASE-engineering-DQ | inherited | engineering | domain_query | KnowledgeQueryInputV1 / KnowledgeRetrievalOutputV1 | router yes; validator yes |
| BASE-health_sports_science-DQ | inherited | health_sports_science | domain_query | KnowledgeQueryInputV1 / KnowledgeRetrievalOutputV1 | router yes; validator yes |
| BASE-arts_design-DQ | inherited | arts_design | domain_query | KnowledgeQueryInputV1 / KnowledgeRetrievalOutputV1 | router yes; validator yes |
| BASE-astronomy-KS | inherited | astronomy | knowledge_search | KnowledgeQueryInputV1 / KnowledgeRetrievalOutputV1 | router yes; validator no |
| BASE-bangla-KS | inherited | bangla | knowledge_search | KnowledgeQueryInputV1 / KnowledgeRetrievalOutputV1 | router yes; validator no |
| BASE-biology-KS | inherited | biology | knowledge_search | KnowledgeQueryInputV1 / KnowledgeRetrievalOutputV1 | router yes; validator no |
| BASE-chemistry-KS | inherited | chemistry | knowledge_search | KnowledgeQueryInputV1 / KnowledgeRetrievalOutputV1 | router no; validator no |
| BASE-economics-KS | inherited | economics | knowledge_search | KnowledgeQueryInputV1 / KnowledgeRetrievalOutputV1 | router yes; validator no |
| BASE-electronics-KS | inherited | electronics | knowledge_search | KnowledgeQueryInputV1 / KnowledgeRetrievalOutputV1 | router yes; validator no |
| BASE-english-KS | inherited | english | knowledge_search | KnowledgeQueryInputV1 / KnowledgeRetrievalOutputV1 | router yes; validator no |
| BASE-geography-KS | inherited | geography | knowledge_search | KnowledgeQueryInputV1 / KnowledgeRetrievalOutputV1 | router yes; validator no |
| BASE-ict-KS | inherited | ict | knowledge_search | KnowledgeQueryInputV1 / KnowledgeRetrievalOutputV1 | router yes; validator no |
| BASE-mathematics-KS | inherited | mathematics | knowledge_search | KnowledgeQueryInputV1 / KnowledgeRetrievalOutputV1 | router no; validator no |
| BASE-music-KS | inherited | music | knowledge_search | KnowledgeQueryInputV1 / KnowledgeRetrievalOutputV1 | router yes; validator no |
| BASE-physics-KS | inherited | physics | knowledge_search | KnowledgeQueryInputV1 / KnowledgeRetrievalOutputV1 | router no; validator no |
| BASE-statistics-KS | inherited | statistics | knowledge_search | KnowledgeQueryInputV1 / KnowledgeRetrievalOutputV1 | router yes; validator no |
| BASE-history-KS | inherited | history | knowledge_search | KnowledgeQueryInputV1 / KnowledgeRetrievalOutputV1 | router yes; validator no |
| BASE-computer_science-KS | inherited | computer_science | knowledge_search | KnowledgeQueryInputV1 / KnowledgeRetrievalOutputV1 | router yes; validator no |
| BASE-business_management-KS | inherited | business_management | knowledge_search | KnowledgeQueryInputV1 / KnowledgeRetrievalOutputV1 | router yes; validator no |
| BASE-accounting_finance-KS | inherited | accounting_finance | knowledge_search | KnowledgeQueryInputV1 / KnowledgeRetrievalOutputV1 | router yes; validator no |
| BASE-psychology-KS | inherited | psychology | knowledge_search | KnowledgeQueryInputV1 / KnowledgeRetrievalOutputV1 | router yes; validator no |
| BASE-sociology_anthropology-KS | inherited | sociology_anthropology | knowledge_search | KnowledgeQueryInputV1 / KnowledgeRetrievalOutputV1 | router yes; validator no |
| BASE-political_science-KS | inherited | political_science | knowledge_search | KnowledgeQueryInputV1 / KnowledgeRetrievalOutputV1 | router yes; validator no |
| BASE-philosophy_ethics-KS | inherited | philosophy_ethics | knowledge_search | KnowledgeQueryInputV1 / KnowledgeRetrievalOutputV1 | router yes; validator no |
| BASE-law-KS | inherited | law | knowledge_search | KnowledgeQueryInputV1 / KnowledgeRetrievalOutputV1 | router yes; validator no |
| BASE-engineering-KS | inherited | engineering | knowledge_search | KnowledgeQueryInputV1 / KnowledgeRetrievalOutputV1 | router yes; validator no |
| BASE-health_sports_science-KS | inherited | health_sports_science | knowledge_search | KnowledgeQueryInputV1 / KnowledgeRetrievalOutputV1 | router yes; validator no |
| BASE-arts_design-KS | inherited | arts_design | knowledge_search | KnowledgeQueryInputV1 / KnowledgeRetrievalOutputV1 | router yes; validator no |

## 3. Complete custom subject inventory (58)

### 3.1 Direct declarations (27) and shared registrations (31)

| Identity | Source type | Subject | Capability | Proposed model reference | Current parity |
|---|---|---|---|---|---|
| DIRECT-astronomy-kepler_orbital_period | direct | astronomy | kepler_orbital_period | astronomyKeplerOrbitalPeriodInputV1 / astronomyKeplerOrbitalPeriodOutputV1 | router yes; validator no |
| DIRECT-bangla-text_profile | direct | bangla | text_profile | banglaTextProfileInputV1 / banglaTextProfileOutputV1 | router yes; validator no |
| DIRECT-biology-dna_sequence_analysis | direct | biology | dna_sequence_analysis | biologyDnaSequenceAnalysisInputV1 / biologyDnaSequenceAnalysisOutputV1 | router yes; validator yes |
| DIRECT-chemistry-molecule_analysis | direct | chemistry | molecule_analysis | chemistryMoleculeAnalysisInputV1 / chemistryMoleculeAnalysisOutputV1 | router yes; validator yes |
| DIRECT-chemistry-reaction_balance | direct | chemistry | reaction_balance | chemistryReactionBalanceInputV1 / chemistryReactionBalanceOutputV1 | router yes; validator yes |
| DIRECT-chemistry-chemical_equilibrium | direct | chemistry | chemical_equilibrium | chemistryChemicalEquilibriumInputV1 / chemistryChemicalEquilibriumOutputV1 | router yes; validator yes |
| DIRECT-economics-market_equilibrium | direct | economics | market_equilibrium | economicsMarketEquilibriumInputV1 / economicsMarketEquilibriumOutputV1 | router yes; validator yes |
| DIRECT-economics-price_elasticity | direct | economics | price_elasticity | economicsPriceElasticityInputV1 / economicsPriceElasticityOutputV1 | router yes; validator yes |
| DIRECT-electronics-ohms_law | direct | electronics | ohms_law | electronicsOhmsLawInputV1 / electronicsOhmsLawOutputV1 | router yes; validator no |
| DIRECT-english-text_profile | direct | english | text_profile | englishTextProfileInputV1 / englishTextProfileOutputV1 | router yes; validator no |
| DIRECT-geography-great_circle_distance | direct | geography | great_circle_distance | geographyGreatCircleDistanceInputV1 / geographyGreatCircleDistanceOutputV1 | router yes; validator yes |
| DIRECT-geography-spherical_polygon_area | direct | geography | spherical_polygon_area | geographySphericalPolygonAreaInputV1 / geographySphericalPolygonAreaOutputV1 | router yes; validator yes |
| DIRECT-ict-base_conversion | direct | ict | base_conversion | ictBaseConversionInputV1 / ictBaseConversionOutputV1 | router yes; validator yes |
| DIRECT-ict-truth_table | direct | ict | truth_table | ictTruthTableInputV1 / ictTruthTableOutputV1 | router yes; validator yes |
| DIRECT-ict-boolean_expression_truth_table | direct | ict | boolean_expression_truth_table | ictBooleanExpressionTruthTableInputV1 / ictBooleanExpressionTruthTableOutputV1 | router yes; validator yes |
| DIRECT-mathematics-linear_equation | direct | mathematics | linear_equation | mathematicsLinearEquationInputV1 / mathematicsLinearEquationOutputV1 | router yes; validator yes |
| DIRECT-music-midi_pitch_frequency | direct | music | midi_pitch_frequency | musicMidiPitchFrequencyInputV1 / musicMidiPitchFrequencyOutputV1 | router yes; validator no |
| DIRECT-physics-projectile_motion | direct | physics | projectile_motion | physicsProjectileMotionInputV1 / physicsProjectileMotionOutputV1 | router yes; validator yes |
| DIRECT-physics-linear_kinematics | direct | physics | linear_kinematics | physicsLinearKinematicsInputV1 / physicsLinearKinematicsOutputV1 | router yes; validator yes |
| DIRECT-physics-work_and_energy | direct | physics | work_and_energy | physicsWorkAndEnergyInputV1 / physicsWorkAndEnergyOutputV1 | router yes; validator yes |
| DIRECT-statistics-descriptive_statistics | direct | statistics | descriptive_statistics | statisticsDescriptiveStatisticsInputV1 / statisticsDescriptiveStatisticsOutputV1 | router yes; validator yes |
| DIRECT-statistics-frequency_table | direct | statistics | frequency_table | statisticsFrequencyTableInputV1 / statisticsFrequencyTableOutputV1 | router no; validator yes |
| DIRECT-statistics-pearson_correlation | direct | statistics | pearson_correlation | statisticsPearsonCorrelationInputV1 / statisticsPearsonCorrelationOutputV1 | router no; validator yes |
| DIRECT-statistics-probability_distribution | direct | statistics | probability_distribution | statisticsProbabilityDistributionInputV1 / statisticsProbabilityDistributionOutputV1 | router no; validator no |
| DIRECT-statistics-hypothesis_test | direct | statistics | hypothesis_test | statisticsHypothesisTestInputV1 / statisticsHypothesisTestOutputV1 | router no; validator no |
| DIRECT-statistics-one_sample_t_test | direct | statistics | one_sample_t_test | statisticsOneSampleTTestInputV1 / statisticsOneSampleTTestOutputV1 | router yes; validator no |
| DIRECT-computer_science-python_static_analysis | direct | computer_science | python_static_analysis | computer_sciencePythonStaticAnalysisInputV1 / computer_sciencePythonStaticAnalysisOutputV1 | router no; validator no |
| SHARED-accounting_finance-financial_ratios | shared | accounting_finance | financial_ratios | accounting_financeFinancialRatiosInputV1 / accounting_financeFinancialRatiosOutputV1 | router no; validator no |
| SHARED-accounting_finance-straight_line_depreciation | shared | accounting_finance | straight_line_depreciation | accounting_financeStraightLineDepreciationInputV1 / accounting_financeStraightLineDepreciationOutputV1 | router no; validator no |
| SHARED-accounting_finance-cash_conversion_cycle | shared | accounting_finance | cash_conversion_cycle | accounting_financeCashConversionCycleInputV1 / accounting_financeCashConversionCycleOutputV1 | router no; validator no |
| SHARED-arts_design-color_contrast | shared | arts_design | color_contrast | arts_designColorContrastInputV1 / arts_designColorContrastOutputV1 | router no; validator no |
| SHARED-arts_design-hsl_color_harmony | shared | arts_design | hsl_color_harmony | arts_designHslColorHarmonyInputV1 / arts_designHslColorHarmonyOutputV1 | router no; validator no |
| SHARED-arts_design-palette_contrast_audit | shared | arts_design | palette_contrast_audit | arts_designPaletteContrastAuditInputV1 / arts_designPaletteContrastAuditOutputV1 | router no; validator no |
| SHARED-business_management-break_even_analysis | shared | business_management | break_even_analysis | business_managementBreakEvenAnalysisInputV1 / business_managementBreakEvenAnalysisOutputV1 | router no; validator no |
| SHARED-business_management-unit_economics | shared | business_management | unit_economics | business_managementUnitEconomicsInputV1 / business_managementUnitEconomicsOutputV1 | router no; validator no |
| SHARED-business_management-discounted_cash_flow | shared | business_management | discounted_cash_flow | business_managementDiscountedCashFlowInputV1 / business_managementDiscountedCashFlowOutputV1 | router no; validator no |
| SHARED-business_management-inventory_turnover | shared | business_management | inventory_turnover | business_managementInventoryTurnoverInputV1 / business_managementInventoryTurnoverOutputV1 | router no; validator no |
| SHARED-engineering-axial_member_analysis | shared | engineering | axial_member_analysis | engineeringAxialMemberAnalysisInputV1 / engineeringAxialMemberAnalysisOutputV1 | router no; validator no |
| SHARED-engineering-simply_supported_beam_center_load | shared | engineering | simply_supported_beam_center_load | engineeringSimplySupportedBeamCenterLoadInputV1 / engineeringSimplySupportedBeamCenterLoadOutputV1 | router no; validator no |
| SHARED-engineering-thermal_expansion | shared | engineering | thermal_expansion | engineeringThermalExpansionInputV1 / engineeringThermalExpansionOutputV1 | router no; validator no |
| SHARED-health_sports_science-session_training_load | shared | health_sports_science | session_training_load | health_sports_scienceSessionTrainingLoadInputV1 / health_sports_scienceSessionTrainingLoadOutputV1 | router no; validator no |
| SHARED-health_sports_science-weekly_training_load_summary | shared | health_sports_science | weekly_training_load_summary | health_sports_scienceWeeklyTrainingLoadSummaryInputV1 / health_sports_scienceWeeklyTrainingLoadSummaryOutputV1 | router no; validator no |
| SHARED-history-chronology_audit | shared | history | chronology_audit | historyChronologyAuditInputV1 / historyChronologyAuditOutputV1 | router no; validator no |
| SHARED-history-timeline_interval_analysis | shared | history | timeline_interval_analysis | historyTimelineIntervalAnalysisInputV1 / historyTimelineIntervalAnalysisOutputV1 | router no; validator no |
| SHARED-law-legal_citation_completeness | shared | law | legal_citation_completeness | lawLegalCitationCompletenessInputV1 / lawLegalCitationCompletenessOutputV1 | router no; validator no |
| SHARED-law-irac_structure_check | shared | law | irac_structure_check | lawIracStructureCheckInputV1 / lawIracStructureCheckOutputV1 | router no; validator no |
| SHARED-philosophy_ethics-argument_structure | shared | philosophy_ethics | argument_structure | philosophy_ethicsArgumentStructureInputV1 / philosophy_ethicsArgumentStructureOutputV1 | router no; validator no |
| SHARED-philosophy_ethics-propositional_truth_table | shared | philosophy_ethics | propositional_truth_table | philosophy_ethicsPropositionalTruthTableInputV1 / philosophy_ethicsPropositionalTruthTableOutputV1 | router no; validator no |
| SHARED-philosophy_ethics-propositional_argument_validity | shared | philosophy_ethics | propositional_argument_validity | philosophy_ethicsPropositionalArgumentValidityInputV1 / philosophy_ethicsPropositionalArgumentValidityOutputV1 | router no; validator no |
| SHARED-political_science-dhondt_seat_allocation | shared | political_science | dhondt_seat_allocation | political_scienceDhondtSeatAllocationInputV1 / political_scienceDhondtSeatAllocationOutputV1 | router no; validator no |
| SHARED-political_science-largest_remainder_allocation | shared | political_science | largest_remainder_allocation | political_scienceLargestRemainderAllocationInputV1 / political_scienceLargestRemainderAllocationOutputV1 | router no; validator no |
| SHARED-political_science-voter_turnout | shared | political_science | voter_turnout | political_scienceVoterTurnoutInputV1 / political_scienceVoterTurnoutOutputV1 | router no; validator no |
| SHARED-psychology-likert_scale_score | shared | psychology | likert_scale_score | psychologyLikertScaleScoreInputV1 / psychologyLikertScaleScoreOutputV1 | router no; validator no |
| SHARED-psychology-cronbach_alpha | shared | psychology | cronbach_alpha | psychologyCronbachAlphaInputV1 / psychologyCronbachAlphaOutputV1 | router no; validator no |
| SHARED-psychology-z_score_standardization | shared | psychology | z_score_standardization | psychologyZScoreStandardizationInputV1 / psychologyZScoreStandardizationOutputV1 | router no; validator no |
| SHARED-sociology_anthropology-categorical_crosstab | shared | sociology_anthropology | categorical_crosstab | sociology_anthropologyCategoricalCrosstabInputV1 / sociology_anthropologyCategoricalCrosstabOutputV1 | router no; validator no |
| SHARED-sociology_anthropology-shannon_diversity | shared | sociology_anthropology | shannon_diversity | sociology_anthropologyShannonDiversityInputV1 / sociology_anthropologyShannonDiversityOutputV1 | router no; validator no |
| SHARED-sociology_anthropology-gini_coefficient | shared | sociology_anthropology | gini_coefficient | sociology_anthropologyGiniCoefficientInputV1 / sociology_anthropologyGiniCoefficientOutputV1 | router no; validator no |

The proposed class names are naming hints only. They are not approved Python symbols and no model code exists. Exact field contracts are in Documents 387 and 388. The model registry must reference the final reviewed symbols, not infer a class name from the string convention.

## 4. Global tools (3)

| Identity | Scope | Capability | Input model | Output model | Current validator path |
|---|---|---|---|---|---|
| GLOBAL-safe_arithmetic | global | safe_arithmetic | SafeArithmeticInputV1 | SafeArithmeticOutputV1 | same-executor recomputation; not independent |
| GLOBAL-symbolic_math | global | symbolic_math | SymbolicMathInputV1 | SymbolicMathOutputV1 | status/shape/verification-string check; not independent root recomputation |
| GLOBAL-graph_engine | global | graph_engine | GraphEngineInputV1 | GraphEngineOutputV1 | step/plot structure only; parse_expr/lambdify security blocker remains |

## 5. Exact router/validator parity

### 5.1 QuestionRouter custom subject map

QuestionRouter currently has 22 custom subject capability identity entries explicitly mapped:
- mathematics: linear_equation;
- physics: projectile_motion, linear_kinematics, work_and_energy;
- chemistry: molecule_analysis, reaction_balance, chemical_equilibrium;
- biology: dna_sequence_analysis;
- geography: great_circle_distance, spherical_polygon_area;
- ICT: base_conversion, truth_table, boolean_expression_truth_table;
- economics: market_equilibrium, price_elasticity;
- statistics: descriptive_statistics, one_sample_t_test;
- electronics: ohms_law;
- astronomy: kepler_orbital_period;
- English: text_profile;
- Bangla: text_profile;
- Music: midi_pitch_frequency.

Thus 22/58 custom identities are explicitly mapped and 36/58 are not. The 36 missing identities are:
- statistics: frequency_table, pearson_correlation, probability_distribution, hypothesis_test;
- computer_science: python_static_analysis;
- all 31 shared-handler custom identities.

Inherited routing:
- domain_query is mapped for all 25 subjects;
- knowledge_search is mapped for 22 subjects;
- knowledge_search is missing from mathematics, physics and chemistry despite being declared by the base class for all 25.

Current QuestionRouter subject-scoped map coverage is therefore 22 custom + 47 inherited = 69 of 108 identities. This is not proof that every route can execute: output validation and runtime contract gaps remain.

### 5.2 OutputValidator custom subject map

The current validator set has 19 capability IDs:
- domain_query;
- dna_sequence_analysis;
- great_circle_distance;
- spherical_polygon_area;
- molecule_analysis;
- reaction_balance;
- chemical_equilibrium;
- projectile_motion;
- linear_kinematics;
- work_and_energy;
- linear_equation;
- base_conversion;
- truth_table;
- boolean_expression_truth_table;
- descriptive_statistics;
- frequency_table;
- pearson_correlation;
- market_equilibrium;
- price_elasticity.

The 18 custom IDs in this set intersect the router's 22 custom IDs in 16 IDs. Exact difference:
- router-only (6): ohms_law, kepler_orbital_period, English text_profile, Bangla text_profile, midi_pitch_frequency, one_sample_t_test;
- validator-only (2): frequency_table, pearson_correlation.

All 31 shared-handler custom identities are absent from the validator allowlist. All 25 knowledge_search inherited identities are absent. domain_query is present and is shared by all 25 subjects.

### 5.3 Parity table

| Contract family | Total identities | Router mapped | Validator mapped | Current state |
|---|---:|---:|---:|---|
| inherited domain_query | 25 | 25 | 25 | ID-level parity, but no typed model |
| inherited knowledge_search | 25 | 22 | 0 | route/validator mismatch |
| direct custom | 27 | 22 | 16 overlapping IDs | 5 direct not router-mapped; 6 router-only and 2 validator-only ID differences across custom list |
| shared custom | 31 | 0 | 0 | unavailable through current static route/validator lists |
| global tools | 3 | route extraction for arithmetic/equation/graph | three separate validation branches | not bound to shared typed registry |
| **Total** | **111** | **69 subject identities + 3 global route paths** | **41 subject identities + 3 global validator paths** | incomplete contract enforcement |

The counts above describe current static maps, not actual user success rates. A mapped ID can still fail because of payload shape, handler dependencies, output status, evidence policy or other runtime constraints.

## 6. Model reuse proof policy

### 6.1 Safe initial reuse candidate

The 50 inherited base identities can reference:
- one KnowledgeQueryInputV1 model;
- one KnowledgeRetrievalOutputV1 model.

Evidence for reuse:
- all 25 engines inherit the same SourceGroundedSubjectEngine constructor;
- both base capability declarations use required_fields=("query",);
- both use the same _search_knowledge handler;
- output fields/status variants are identical;
- subject context is carried by the execution envelope and RAG query scope, not by a different payload field.

However, the contract identity must remain subject-scoped because subject, policy, approved source corpus, authorization and audit context differ. Reusing the model class must not merge subject-specific permissions or evidence boundaries.

### 6.2 Reuse rules for custom contracts

A custom model may be reused only when all of these are identical:
1. field names and aliases;
2. required/optional/null/default semantics;
3. primitive types and coercion behavior;
4. min/max/cardinality and string/byte limits;
5. nested object schemas;
6. cross-field validators;
7. normalization rules;
8. output union and error variants;
9. contract version and compatibility policy;
10. semantic meaning and units.

A visually similar set of fields is not enough. For example, numeric measurements in different engineering domains may share a finite-number primitive but not a whole input model. English and Bangla text_profile share a text input shape but have different output behavior; English has an optional spaCy model path. The input class may be reusable after exact validation equivalence proof, but the output class must remain capability-specific unless its variants are identical.

### 6.3 Primitive type reuse

Potential shared primitives:
- finite strict numeric value excluding bool;
- bounded nonempty text with raw and normalized representation;
- ISO calendar date;
- bounded numeric vector;
- bounded matrix with row/column constraints;
- RGB hex colour;
- coordinate pair;
- party/vote record;
- source citation metadata.

Primitive reuse does not replace capability-specific models or semantic validators.

## 7. Single contract registry proposal

One immutable registry snapshot should become the source of truth for all 111 identities.

Required fields per identity:
- contract_id;
- scope and canonical subject;
- capability_id;
- contract_version;
- engine_version;
- input_model_ref and input schema digest;
- output_model_ref and output schema digest;
- semantic_validator_ref/version;
- router policy (LLM-selectable, structured-input-only, internal-only, blocked);
- admission policy and resource budget;
- verification policy/assurance level;
- output/display policy;
- handler source locator/hash;
- dependency profile;
- compatibility adapter version;
- enabled/review status.

Registry consumers:
- QuestionRouter reads the allowed capability IDs and their typed input summaries; it does not maintain a separate required/optional dictionary.
- TaskPlanner binds plans to one immutable registry snapshot and hash.
- ExecutionOrchestrator verifies that the route, payload and plan all reference the same contract version/hash.
- GlobalCore validates the subject contract before calling engine.execute.
- EngineRegistry validates global tool input/output using the same registry service.
- EngineOutputValidator resolves the output model and verification policy from the same identity record.
- API and UI capability catalogue display the same schema version and availability status.

No layer may maintain a competing hand-written capability allowlist. Any capability absent from the registry fails closed for executable routing.

## 8. Registry digest and snapshot rules

The registry digest should cover:
- schema registry version;
- all 111 contract identity records sorted by canonical contract_id;
- input/output model symbols and schema digests;
- semantic validator and policy versions;
- handler source hash;
- resource/timeout/output budget;
- dependency profile;
- verification and display decisions.

The registry must be immutable for one execution request. The planner and orchestrator must not independently fetch different snapshots during the same run. If the registry changes between planning and execution, reject with a stale-contract status and re-plan; do not silently execute against a new contract.

Canonical JSON hashing is still subject to D-06 approval. Until then, do not label a digest JCS-canonical.

## 9. Parity closure sequence

1. Freeze the 111-row identity register and verify all 25 inherited subject constructors.
2. Assign model refs and policy for each identity; base model reuse gets explicit equivalence evidence.
3. Replace QuestionRouter's static contract map with a registry query, but only after every routed identity has an approved schema and policy.
4. Replace OutputValidator's ID allowlist with registry-resolved output model + verification policy.
5. Keep unapproved/blocked identities unavailable even if a handler exists.
6. Add a parity report generated from the same registry: declared, routable, input-validated, output-validated, independently verified, displayable.
7. Require exact 111/111 parity across contract identity and schema reference; route/display status may differ only by explicit policy.
8. Add tests only after actual models/validators are approved and source-backed vectors exist.

## 10. Acceptance gates

- [ ] Exactly 111 identities are present; no duplicates or omissions.
- [ ] 50 inherited base rows cover all 25 subjects × two capabilities.
- [ ] 58 custom rows cover 27 direct +31 shared registrations.
- [ ] Three global tools are included.
- [ ] Each identity has one input and one output model reference.
- [ ] Base model reuse is supported by exact source-equivalence proof.
- [ ] No custom model reuse occurs without full structural/semantic equivalence.
- [ ] Router and output validator no longer use independent static allowlists.
- [ ] Every route-only or validator-only mismatch has an explicit policy decision.
- [ ] Registry snapshot is immutable through plan and execution.
- [ ] Stale registry hash fails closed.
- [ ] No unapproved capability becomes executable merely because it appears in a manifest.

## 11. Status and next batch

D-01 remains PENDING. The complete 111-row contract inventory and current router/validator parity gaps are now explicit. The next work should close source evidence for model reuse and derive a field-by-field registry record, not implement model classes prematurely.

**Next Batch 386 — D-01 Contract Registry Canonical Record Schema, Immutable Snapshot and Digest Design.**

- Define the canonical machine-readable contract record for all 111 identities.
- Specify identity, model references, schema digests, validator, policy, resource and dependency metadata.
- Define immutable snapshot lifecycle, cache invalidation and stale-plan handling.
- Reconcile registry schema with the existing catalogue hash and future JCS approval.
- Documentation-only; no registry code or model files created.
