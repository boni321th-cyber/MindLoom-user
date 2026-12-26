# Capability-by-Capability Routing Disposition & Schema Assurance Gate

**Document ID:** MINDLOOM-ARCH-DISPOSITION-207  
**Research batch:** 204  
**Status:** IN_RESEARCH / DRAFT — proposed disposition, not implementation approval  
**Source baseline:** main HEAD 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Companion inventory:** 206 (58 declarations / 55 direct tests / 22 router IDs / 18 validator IDs)

## 1. Decision rule

Routing disposition is separate from implementation readiness:
- LLM_SELECTABLE: natural-language extraction may propose values only when every value is explicitly grounded in learner text or trusted cited context; server schema validates before execution.
- STRUCTURED_INPUT_ONLY: user must supply a typed form or explicit structured payload. LLM can explain fields but cannot fill unknowns.
- INTERNAL_ONLY: callable only from a trusted parent workflow; never directly selected by learner text.
- BLOCKED: no execution until correctness, safety, policy or resource evidence is resolved.

No capability is granted production-ready status by this classification. All 58 remain schema-incomplete until typed schemas and runtime/assurance evidence exist.

## 2. Proposed disposition for all 58 declarations

| Subject | Capability | Disposition | Reason / required contract |
|---|---|---|---|
| Mathematics | linear_equation | LLM_SELECTABLE | Explicit scalar coefficients/constant; exact numeric grammar, coefficient bounds, zero-coefficient and identity/inconsistent cases |
| Physics | projectile_motion | LLM_SELECTABLE | Explicit speed/angle; units, gravity, launch/landing height and air-resistance assumptions |
| Physics | linear_kinematics | LLM_SELECTABLE | Explicit known variables; units, sign convention, missing/overdetermined variable policy |
| Physics | work_and_energy | LLM_SELECTABLE | Explicit force/displacement or energy inputs; angle, units, sign and system-boundary assumptions |
| Chemistry | molecule_analysis | STRUCTURED_INPUT_ONLY | SMILES is a structured chemical language; parser version, atom/size limits, sanitization, stereochemistry and invalid-valence behavior |
| Chemistry | reaction_balance | STRUCTURED_INPUT_ONLY | Reactant/product formula arrays; parse grammar, isotope/charge handling, ambiguity and redox policy |
| Chemistry | chemical_equilibrium | BLOCKED | Cantera mechanism/species and thermodynamic assumptions must be explicit; mechanism provenance, runtime and scientific oracle evidence required |
| Biology | dna_sequence_analysis | STRUCTURED_INPUT_ONLY | Bounded nucleotide sequence; alphabet, ambiguity codes, strand/orientation, sequence length and interpretation boundaries |
| Geography | great_circle_distance | LLM_SELECTABLE | Explicit coordinate pairs; latitude/longitude order, degree units, datum and spherical Earth radius |
| Geography | spherical_polygon_area | STRUCTURED_INPUT_ONLY | Bounded coordinate ring; closure, winding, antimeridian, self-intersection and coordinate convention |
| ICT | base_conversion | LLM_SELECTABLE | Explicit value/source base/target base; radix, digit grammar, sign and precision |
| ICT | truth_table | LLM_SELECTABLE | Bounded operator/operand count; operator enum, truth semantics and max rows |
| ICT | boolean_expression_truth_table | STRUCTURED_INPUT_ONLY | Formal expression grammar, max variables/AST depth/rows; reject eval/code execution |
| Economics | market_equilibrium | LLM_SELECTABLE | Explicit linear demand/supply coefficients; slope sign, units, feasibility and negative-quantity policy |
| Economics | price_elasticity | LLM_SELECTABLE | Explicit initial/final price and quantity; midpoint formula, zero denominators and units |
| Statistics | descriptive_statistics | STRUCTURED_INPUT_ONLY | Numeric array; sample cap, finite values, missing-data policy, quantile convention and population/sample variance |
| Statistics | frequency_table | STRUCTURED_INPUT_ONLY | Numeric/categorical array; bin edges, category normalization, max categories and tie policy |
| Statistics | pearson_correlation | STRUCTURED_INPUT_ONLY | Paired arrays; equal lengths, minimum sample, constant arrays, missingness and confidence interval policy |
| Statistics | probability_distribution | STRUCTURED_INPUT_ONLY | Distribution family and parameters; support, normalization, parameter constraints and numerical tails |
| Statistics | hypothesis_test | STRUCTURED_INPUT_ONLY | Test family, observations/statistics, null/alternative, alpha and assumptions; distinguish p-value from practical significance |
| Statistics | one_sample_t_test | STRUCTURED_INPUT_ONLY | Sample array or sufficient statistics; alternative, null mean, alpha, degrees of freedom and assumptions |
| Electronics | ohms_law | LLM_SELECTABLE | Explicit two known electrical quantities; units, sign, valid zero and circuit assumptions |
| Astronomy | kepler_orbital_period | LLM_SELECTABLE | Explicit semi-major axis and central mass or compatible parameter; units, two-body assumption and mass ratio |
| English | text_profile | STRUCTURED_INPUT_ONLY | User-supplied text only; max length, Unicode normalization, language/encoding; no authorship or proficiency inference |
| Bangla | text_profile | STRUCTURED_INPUT_ONLY | User-supplied Bangla text; Unicode normalization, conjunct handling, punctuation/tokenization limits; no proficiency diagnosis |
| Music | midi_pitch_frequency | LLM_SELECTABLE | Explicit MIDI note and tuning reference; MIDI range, A4 reference and equal-temperament convention |
| Computer Science | python_static_analysis | STRUCTURED_INPUT_ONLY | Source text parsed as data only; AST grammar/version, byte/token/node/depth caps, no execution/import/network/filesystem; findings heuristic, not proof |
| Accounting & Finance | financial_ratios | STRUCTURED_INPUT_ONLY | Period-aligned statement fields, currency/unit, accounting basis and missing/zero denominator policy |
| Accounting & Finance | straight_line_depreciation | LLM_SELECTABLE | Explicit cost/salvage/useful life; currency consistency, positive life and residual-value bounds |
| Accounting & Finance | cash_conversion_cycle | STRUCTURED_INPUT_ONLY | Sales/COGS/average balances, period length and units; zero values and day-count convention |
| Arts & Design | color_contrast | LLM_SELECTABLE | Explicit foreground/background RGB; color space, channel range, alpha handling and WCAG version |
| Arts & Design | hsl_color_harmony | LLM_SELECTABLE | Explicit color input; accepted syntax, HSL normalization, gamut conversion and deterministic palette rules |
| Arts & Design | palette_contrast_audit | STRUCTURED_INPUT_ONLY | Bounded foreground palette/background; color parsing, contrast target/version and output limits |
| Business Management | break_even_analysis | LLM_SELECTABLE | Explicit fixed cost, unit price and variable cost; currency consistency, positive contribution and rounding |
| Business Management | unit_economics | STRUCTURED_INPUT_ONLY | CAC, churn, revenue and variable-cost assumptions; time periods and simplified LTV disclosure |
| Business Management | discounted_cash_flow | STRUCTURED_INPUT_ONLY | Bounded cash-flow series and discount rate; timing convention, sign, currency, terminal value and rate policy |
| Business Management | inventory_turnover | STRUCTURED_INPUT_ONLY | COGS and opening/closing inventory; same period/currency and zero average inventory policy |
| Engineering | axial_member_analysis | STRUCTURED_INPUT_ONLY | Force, area, length, modulus, yield strength; units, sign, linear-elastic/material assumptions and failure limits |
| Engineering | simply_supported_beam_center_load | STRUCTURED_INPUT_ONLY | Load/span/modulus/second moment; units, boundary conditions, beam assumptions and deflection validity |
| Engineering | thermal_expansion | LLM_SELECTABLE | Explicit length/expansion coefficient/temperature change; units and constant-coefficient assumption |
| Health & Sports Science | session_training_load | STRUCTURED_INPUT_ONLY | Session duration/RPE records; scale definition, missingness and descriptive-only policy; no medical advice |
| Health & Sports Science | weekly_training_load_summary | STRUCTURED_INPUT_ONLY | Bounded daily load series; date alignment and monotony/strain formula; not injury prediction |
| History | chronology_audit | STRUCTURED_INPUT_ONLY | Supplied event records/dates; calendar/timezone conventions; checks completeness/order only, not historical truth |
| History | timeline_interval_analysis | LLM_SELECTABLE | Explicit start/end dates; calendar, timezone, inclusive/exclusive interval convention |
| Law | legal_citation_completeness | STRUCTURED_INPUT_ONLY | Citation fields/jurisdiction; schema completeness only, not authority, currency or legal advice |
| Law | irac_structure_check | STRUCTURED_INPUT_ONLY | User-supplied IRAC sections; bounded text and word-count semantics; no legal correctness judgement |
| Philosophy & Ethics | argument_structure | STRUCTURED_INPUT_ONLY | Premises/conclusion/inferential link; bounded text/arrays; structure only, not truth or validity |
| Philosophy & Ethics | propositional_truth_table | STRUCTURED_INPUT_ONLY | Bounded formal expression grammar; max variables/rows/AST depth; no eval |
| Philosophy & Ethics | propositional_argument_validity | STRUCTURED_INPUT_ONLY | Premise list/conclusion; grammar, variable/row limits and counterexample semantics |
| Political Science | dhondt_seat_allocation | STRUCTURED_INPUT_ONLY | Party votes/seats; integer bounds, tie-break rule, nonnegative votes, no normative interpretation |
| Political Science | largest_remainder_allocation | STRUCTURED_INPUT_ONLY | Party counts/seats; quota definition, tie-break policy and integer bounds |
| Political Science | voter_turnout | LLM_SELECTABLE | Explicit eligible voters/ballots cast; count bounds, zero denominator and valid-ballot definition |
| Psychology | likert_scale_score | STRUCTURED_INPUT_ONLY | Item responses/reverse-key map; scale endpoints, missingness and reverse-key correctness; no diagnosis |
| Psychology | cronbach_alpha | STRUCTURED_INPUT_ONLY | Respondent-by-item matrix; minimum rows/items, missing-data policy and alpha limitations; not proof of unidimensionality |
| Psychology | z_score_standardization | STRUCTURED_INPUT_ONLY | Bounded numeric vector; population-vs-sample convention, zero variance and outlier semantics |
| Sociology & Anthropology | categorical_crosstab | STRUCTURED_INPUT_ONLY | Bounded records/field names; category cardinality, missing values and disclosure controls |
| Sociology & Anthropology | shannon_diversity | STRUCTURED_INPUT_ONLY | Nonnegative count vector; zero handling, logarithm base and sampling interpretation |
| Sociology & Anthropology | gini_coefficient | STRUCTURED_INPUT_ONLY | Nonnegative bounded observations; weighting, zero/negative policy and sample interpretation |

## 3. Disposition reconciliation

| Disposition | Count |
|---|---:|
| LLM_SELECTABLE | 18 |
| STRUCTURED_INPUT_ONLY | 39 |
| INTERNAL_ONLY | 0 |
| BLOCKED | 1 |
| Total | 58 |

These are proposed product-safety dispositions, not current source states. LLM_SELECTABLE means candidate extraction is allowed only with explicit grounding and schema validation; it does not mean the current router exposes the capability.

## 4. Schema design requirements

### 4.1 JSON Schema is structural validation, not semantic truth

Use Draft 2020-12 with an explicit $schema URI. JSON Schema can assert types, required properties, numeric/string/array/object bounds, enum/const and dependencies. It does not establish physical truth, scientific validity, legal authority or resource safety. The standard notes JSON numbers may be arbitrarily large and strings may contain NUL; therefore add implementation-level numeric magnitude, finite-value, byte-size and character policy rather than assuming JSON Schema alone supplies resource bounds. Sources: https://json-schema.org/specification and https://json-schema.org/draft/2020-12/json-schema-validation.

### 4.2 Universal schema conventions

- Root object declares type, required and explicit additionalProperties=false unless a specific extensibility contract says otherwise.
- Numeric fields specify minimum/maximum, integer-vs-number, finite conversion policy and unit.
- Arrays declare minItems/maxItems and item schema; nested arrays have bounded dimensions.
- Strings declare minLength/maxLength and accepted grammar; avoid untrusted catastrophic-backtracking regex.
- Distinguish absent, null, empty string, empty array, zero and false.
- Date/time fields specify exact format and timezone/calendar semantics.
- Enumerations are closed and versioned.
- Do not treat format as asserted validation unless the validator explicitly enables the relevant format-assertion vocabulary.
- Reject non-finite floats before serialization; reject excessive integer/decimal magnitude before numeric libraries.
- Bound total serialized payload bytes and schema recursion/depth independently of field-level limits.

### 4.3 Capability-specific semantic checks

A structural schema may accept a coordinate array while semantic validation must reject invalid latitude, impossible polygon geometry or ambiguous coordinate order. A syntactically valid SMILES is not necessarily chemically meaningful for the task; a legal citation shape does not prove the cited case exists.

## 5. Domain-specific assurance gates

Scientific/numerical: independent oracle or trusted reference for Mathematics, Statistics, Physics, Chemistry, Biology, Electronics, Engineering, Astronomy and Geography; differential tests with independent libraries; absolute/relative tolerances and units; boundary, metamorphic, dimensional-analysis and invalid-input tests; record library/version, algorithm, environment, input/output digests and tolerances.

Finance/business/social science: state formulas, assumptions, time basis and units; mark descriptive calculations as descriptive; avoid causal or predictive claims without evidence.

Law/health/psychology/politics: never infer diagnosis, legal authority, political intent or individual risk from calculator output; keep outputs descriptive and bounded to supplied inputs; require qualified review and authoritative sources before high-impact claims.

Source code analysis: parse source as untrusted data; never execute it. OWASP describes SAST as pattern/AST, dataflow/taint, control-flow and semantic analysis with false positives and false negatives. Findings should be labelled heuristic and scoped to supported Python version/rules. Sources: https://owasp.github.io/DevSecOpsGuideline/2-Process/2-3-Build/2-3-1-Static-Analysis/2-3-1-1-Static-Application-Security-Testing/ and https://devguide.owasp.org/en/05-implementation/05-static-analysis/.

## 6. Resource and admission profiles (proposed, not measured)

Do not assign arbitrary numeric production limits without workload evidence. Benchmark maximum input bytes and decoded object count; array rows/columns/categories; AST nodes/expression variables/depth; p50/p95/p99 wall/CPU time; peak RSS; concurrency and queue wait; cancellation/timeout enforcement; dependency cold-start/import cost; worst-case output bytes; reproducibility across runtimes.

Initial classes:
- R0: tiny bounded scalar math/text conversion; inline only after measured.
- R1: bounded arrays/medium computations; inline only with measured limits/admission.
- R2: heavy scientific parsers/large matrices/complex source analysis; isolated worker required.
- R3: external-data, network, high-impact or untrusted execution; blocked unless dedicated security and policy architecture approved.

Proposed prioritization: R0 linear_equation, base_conversion, truth_table, ohms_law, MIDI frequency, simple scalar ratios/conversions; R1 bounded statistics, polygon area, color palette, timeline arrays, seat allocation, argument truth tables; R2 RDKit molecule parsing, Cantera equilibrium, large sequence analysis, Python AST/static analysis, large financial matrices; R3 future code execution, arbitrary external URL retrieval and live legal/medical decisioning. These are workload hypotheses, not measurements. chemical_equilibrium remains BLOCKED pending mechanism provenance, dependency profile and scientific validation.

## 7. Required evidence receipt per capability

A release-ready capability record includes contract/schema version and immutable digest; handler source revision and dependency lock digest; deterministic fixture ID and input/output digest; positive/negative/boundary/adversarial coverage; independent oracle/reference identity/version or explicit none; numerical tolerance/units; resource benchmark hardware/runtime and p50/p95/p99/peak RSS; risk/rights/privacy classification; route disposition and grounding proof; validator outcome/display policy; owner/reviewer approval and revalidation trigger.

No test pass, schema validation or successful execution alone may create an independently-verified label.

## 8. Phase 1 exit gate

Before code changes: review/approve the 58 dispositions; produce full input/output schemas for selected capabilities; mark remaining capabilities declaration-only or blocked; map every capability to oracle, resource class and privacy/risk policy; reconcile router/validator policies against the canonical set; write golden response-shape fixtures; agree rollback and feature-flag defaults.

No code changes are authorized by this document. All decisions remain proposals pending owner approval.

## 9. Next research batch

Batch 205 — design the end-to-end contract test and shadow-routing harness: test matrix schema, independent-oracle separation, deterministic fixture provenance, compatibility snapshots, route parity, validator fail-closed behavior and safe canary/rollback. No source implementation before approval.
