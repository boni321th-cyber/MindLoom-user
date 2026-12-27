# Capability Routing, Schema and Assurance Register

Document ID: MINDLOOM-ARCH-DISPOSITION-207
Research batch: 204
Status: IN_RESEARCH / DRAFT — no implementation authorization
Source baseline: main HEAD 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443.
Prior evidence: Documents 205 and 206.

## 1. Decision

The 58 declarations are not 58 safe natural-language routes. Use four dispositions:
- LLM_SELECTABLE (LS): only when every required value is explicitly present and grounded in the learner's exact question.
- STRUCTURED_INPUT_ONLY (SIO): require a typed, validated payload/form. The LLM may explain fields but cannot invent data.
- INTERNAL_ONLY: only for trusted internal subroutines; do not assign this to a public declaration without source evidence.
- BLOCKED: no execution offer until schema, assurance, safety, rights or resource evidence exists.

No capability in this register is declared production-ready. CapabilitySpec currently has only ID, description, loader, required field names and version. It has no typed input/output schema, resource budget, timeout, risk or verification policy. QuestionRouter and EngineOutputValidator retain separate handwritten lists. The catalogue reports resource_profile=unmeasured and timeout_policy=not_enforced.

## 2. Disposition of all 58 declared capabilities

Assurance targets: A0 bounded deterministic checks; A1 independent computational oracle; A2 authoritative domain evidence and qualified review; A3 elevated human review and restricted scope. Resource labels R0-R3 are relative planning classes only, not measured budgets.

| Subject | Capability | Route | Assurance | Schema and verification gate |
|---|---|---|---|---|
| Astronomy | kepler_orbital_period | SIO | A1 | positive semi-major axis/mass, AU and solar-mass units; independent orbital-period oracle |
| Bangla | text_profile | LS | A2 | UTF-8 bounds, normalization and tokenizer version; Bangla-specific evaluation; descriptive only |
| Biology | dna_sequence_analysis | SIO | A1/A2 | alphabet/ambiguity symbols, strand, length bounds; independent sequence fixtures; no clinical inference |
| Chemistry | molecule_analysis | SIO | A1/A2 | SMILES grammar, stereochemistry, charge, atom limits and parser version; chemistry reference checks |
| Chemistry | reaction_balance | SIO | A1 | species/coefficient schema; atom and charge conservation; independent stoichiometric oracle |
| Chemistry | chemical_equilibrium | BLOCKED | A2 | mechanism/species schema, thermodynamic model, units, normalization, convergence and domain validity |
| Economics | market_equilibrium | SIO | A1 | demand/supply convention, slope sign, singular/negative solutions; independent algebra |
| Economics | price_elasticity | SIO | A1 | positive price/quantity, midpoint convention and zero denominator policy |
| Electronics | ohms_law | SIO | A1 | specify which two of V/I/R are known; units, sign convention and independent recomputation |
| English | text_profile | LS | A2 | UTF-8 bounds, locale/tokenization policy; benchmarked metrics, not unsupported quality judgement |
| Geography | great_circle_distance | SIO | A1 | latitude/longitude bounds, datum and Earth-radius convention; independent geodesic reference |
| Geography | spherical_polygon_area | SIO | A1 | coordinate order/closure, antimeridian and pole handling, polygon validity |
| ICT | base_conversion | LS | A1 | integer representation, base range, sign and digit alphabet; independent big-integer oracle |
| ICT | truth_table | SIO | A1 | operator enum and operand count; explicit truth semantics; exhaustive bounded oracle |
| ICT | boolean_expression_truth_table | SIO | A1 | bounded grammar/AST, variable count; parser, never eval; independent truth table |
| Mathematics | linear_equation | LS | A1 | supported grammar and single-variable scope; identity/no-solution cases; substitution oracle |
| Music | midi_pitch_frequency | LS | A1 | MIDI range, concert-A tuning and temperament; independent frequency calculation |
| Physics | projectile_motion | SIO | A1 | units, angle, gravity, initial height; explicit no-drag assumption; independent recomputation |
| Physics | linear_kinematics | SIO | A1 | units, time sign and constant-acceleration assumption; independent recomputation |
| Physics | work_and_energy | SIO | A1 | force/displacement/mass/speed units, angle convention; independent recomputation |
| Statistics | descriptive_statistics | SIO | A1 | array bounds, finite values, sample/population and quantile conventions; SciPy/R oracle |
| Statistics | frequency_table | SIO | A1 | categorical/numeric mode, bin edges, missing values, ordering; reference fixtures |
| Statistics | pearson_correlation | SIO | A1 | paired lengths, minimum n, constant vectors and missing values; SciPy/R oracle |
| Statistics | probability_distribution | BLOCKED pending exact handler review | A1/A2 | distribution family, parameters, support, PMF/PDF/CDF convention; independent library |
| Statistics | hypothesis_test | BLOCKED pending exact handler review | A1/A2 | test family, null/alternative, tails, assumptions, alpha and multiple-testing policy |
| Statistics | one_sample_t_test | SIO | A1 | sample, population mean, alternative and confidence bounds; SciPy/R oracle |
| Computer Science | python_static_analysis | BLOCKED pending secure parser boundary | A1/A2 | source/AST limits and import policy; static analysis only; never execute learner code in API process |
| Accounting & Finance | financial_ratios | SIO | A2 | period alignment, currency/units, denominator-zero rules and accounting definition variants |
| Accounting & Finance | straight_line_depreciation | SIO | A2 | cost/residual/useful-life units; partial-year and tax convention exclusions |
| Accounting & Finance | cash_conversion_cycle | SIO | A2 | aligned period and average balances; day-count convention |
| Arts & Design | color_contrast | LS | A1 | RGB encoding/range, alpha compositing and WCAG version; independent reference |
| Arts & Design | hsl_color_harmony | LS | A0/A1 | strict hex RGB schema and HSL conversion; palette generation is not aesthetic judgement |
| Arts & Design | palette_contrast_audit | SIO | A1 | bounded foreground array, background and alpha policy; WCAG oracle |
| Business Management | break_even_analysis | SIO | A1 | currency/unit consistency, contribution margin and fixed-cost convention |
| Business Management | unit_economics | SIO | A2 | cohort/period alignment, churn units and LTV assumptions; no investment recommendation |
| Business Management | discounted_cash_flow | SIO | A2 | cash-flow timing/horizon, rate period and currency; independent NPV oracle; no recommendation |
| Business Management | inventory_turnover | SIO | A2 | COGS and inventory period/currency alignment; day-count convention |
| Engineering | axial_member_analysis | SIO | A2 | force/area/length/material units and linear-elastic assumptions; engineering review |
| Engineering | simply_supported_beam_center_load | SIO | A2 | load/support/section/material units and beam-theory assumptions; independent reference |
| Engineering | thermal_expansion | SIO | A2 | coefficient unit, temperature delta and material range; authoritative material reference |
| Health & Sports Science | session_training_load | SIO | A3 | duration/RPE scales and aggregation semantics; descriptive only, no diagnosis/prescription |
| Health & Sports Science | weekly_training_load_summary | BLOCKED pending safety review | A3 | daily array, missing days, monotony/strain definition; no injury-risk claims |
| History | chronology_audit | SIO | A2 | date precision/calendar/timezone and source references; sorting is not historical verification |
| History | timeline_interval_analysis | LS | A1 | date format and inclusive/exclusive convention; independent date arithmetic |
| Law | legal_citation_completeness | SIO | A3 | jurisdiction/court/year/case schema; current source validation; completeness is not legal authority |
| Law | irac_structure_check | SIO | A2/A3 | section text, word-count schema and rubric version; no legal correctness conclusion |
| Philosophy & Ethics | argument_structure | SIO | A2 | premises/conclusion/inferential-link schema; structure is not truth or validity |
| Philosophy & Ethics | propositional_truth_table | SIO | A1 | formal grammar/AST and bounded variables; independent logic evaluator |
| Philosophy & Ethics | propositional_argument_validity | SIO | A1 | premise/conclusion grammar; bounded counterexample oracle |
| Political Science | dhondt_seat_allocation | SIO | A2 | party vote counts, seats and tie-break policy; independent allocation fixtures |
| Political Science | largest_remainder_allocation | SIO | A2 | quota method, seats, tie-break and remainder convention |
| Political Science | voter_turnout | SIO | A2 | eligible/ballots/valid/invalid count relationships; authoritative definitions |
| Psychology | likert_scale_score | SIO | A2/A3 | item ranges, reverse-key map and missing-data policy; not diagnosis |
| Psychology | cronbach_alpha | SIO | A2 | respondent/item matrix, missingness and zero-variance policy; independent stats library |
| Psychology | z_score_standardization | SIO | A1 | sample/population SD, zero variance and finite array; independent stats oracle |
| Sociology & Anthropology | categorical_crosstab | SIO | A1 | record schema, null/missing semantics and cardinality bounds |
| Sociology & Anthropology | shannon_diversity | SIO | A2 | nonnegative counts, zero handling, log base and sampling interpretation |
| Sociology & Anthropology | gini_coefficient | SIO | A2 | nonnegative values, zero-total and finite-sample correction |

This table covers 58 declarations: 27 in 14 original engine modules and 31 in 11 shared-registration subject modules. It is a routing/assurance proposal, not an implementation claim.

## 3. Strict LS policy

LS never permits the model to fill missing values from common knowledge. The exact capability ID must be registered; all required values must be explicit in the question or separately confirmed; units and conventions must be grounded; ambiguity triggers clarification or conceptual explanation. A route selection is not authorization or a correctness proof. SIO capabilities may still be executed by trusted orchestration after schema validation.

## 4. Schema contract requirements

Use standalone JSON Schema Draft 2020-12 with explicit $schema and immutable versioned schema references. OpenAPI 3.1.2 is a suitable API description dialect only where framework tooling supports it; pin the OAS dialect explicitly. OpenAPI states format behavior varies and may be annotation-only, so domain-critical validation must be explicit.

Every input schema must define:
- exact types, required/optional/null distinctions and additionalProperties policy;
- numeric bounds, finite-number rules, array length, nesting and string-byte limits;
- units, coordinate reference, date/calendar/timezone and estimator conventions;
- enum values, parser grammar and semantic validation;
- safe defaults only where the contract explicitly defines them.

Every output schema must define:
- stable status and error codes;
- exact result keys, types, units and numeric finiteness;
- assumptions, limitations and warnings;
- provenance/verification receipt references;
- validation state distinct from visibility;
- no self-asserted independent verification without a trusted receipt.

JSON Schema format alone is insufficient for SMILES, legal jurisdiction, coordinate ranges, source-code safety, units and domain semantics.

## 5. Assurance model

A1 computational oracle receipt: oracle name/version, independent implementation, algorithm/configuration, input/output digests, tolerances, environment and result. A second code path that duplicates the same formula is not automatically independent.

A2 evidence review: source identity/version/date, jurisdiction/population, access date, exact claim scope, conflict handling, freshness and qualified review.

A3 elevated human gate: health/sports and legal outputs remain descriptive/educational, scoped and reviewable; numerical correctness does not authorize diagnosis or legal advice.

Structural validation must never be represented as truth verification. The current validator itself explicitly warns that bounded structure does not prove domain truth; keep needs_review separate from display_allowed.

## 6. Resource admission

R0-R3 are qualitative planning labels only. Do not invent numeric budgets. Measure cold/warm latency, CPU time, wall time, peak memory, input/output bytes, dependency import cost, concurrency, cancellation, pathological inputs, p50/p95/p99 and timeout rate on the actual target runtime. Admission must precede expensive handler loading. Reject/defer over-budget work; do not retry non-idempotent work automatically.

## 7. Exact policy parity finding

EngineOutputValidator has 19 entries total: 18 subject-specific IDs plus domain_query. Its subject-specific intersection with the 22 explicit router IDs is 16. Six router-exposed IDs are missing from that validator allowlist: ohms_law, kepler_orbital_period, Bangla text_profile, English text_profile, midi_pitch_frequency and one_sample_t_test. Two IDs, frequency_table and pearson_correlation, are validator-listed but not explicit router choices. This is a static source-list comparison, not proof every API path fails; it proves the policy sources are not in parity.

## 8. Acceptance gates

Before implementation:
1. Owner approves routing dispositions and schema ownership for all 58 IDs.
2. Typed input/output schemas validate against the pinned dialect.
3. All 25 manifests export deterministically without loading optional handlers.
4. Router, planner, orchestrator and validator policy is generated from one canonical source or verified generated artifacts.
5. Every active capability has structural and semantic verification disposition.
6. Keep all 55 direct tests green; add the three missing direct cases only after handler/schema review.
7. Integrated tests cover allowed/blocked routes, clarification, stale contract, invalid payload/output, timeout and rollback.
8. Independent oracle tests remain separate from implementation self-tests.
9. Python static analysis and chemistry parsing receive security review.
10. Measure resource budgets on actual infrastructure before enabling execution.

## 9. Research sources

- JSON Schema 2020-12 is the current published specification and separates Core from Validation: https://json-schema.org/specification
- OpenAPI 3.1.2 Schema Object is based on JSON Schema 2020-12 plus OAS vocabulary; its format behavior may be optional/annotation-only: https://spec.openapis.org/oas/v3.1.2.html
- OpenAPI 3.2.1 is now also published. Choose based on framework/tool compatibility, not novelty: https://spec.openapis.org/oas/v3.2.1.html

## 10. Status and next batch

IN_RESEARCH / DRAFT. No source code, tests, dependencies, database, migrations, PR, merge or deployment changed. This is not an approved runtime policy.

Next Batch 205: design the integrated parity test harness, oracle test protocol, migration/canary/rollback plan and evidence template. Do not implement until the architecture is reviewed and approved.
