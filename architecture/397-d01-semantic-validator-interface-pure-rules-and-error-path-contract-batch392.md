# D-01 Contract-Specific Semantic Validator Interface, Pure Validation Rules and Error-Path Contract — Batch 392

**Document ID:** MINDLOOM-ARCH-397  
**Research batch:** 392  
**Status:** IN_RESEARCH / DRAFT — validator interface and policy design; no validator code/tests created  
**Parent:** Documents 386–396  
**Decision:** D-01 remains PENDING owner approval

---

## 1. Executive result

Pydantic structural validation is necessary but not sufficient. MindLoom needs a separate semantic validation stage for units, domain ranges, branch-specific fields, formulas, matrix shapes, parser grammars and cross-field constraints.

The semantic validator must not be confused with:
- the handler itself;
- an independent numerical oracle;
- resource admission;
- professional review;
- output display policy.

Recommended contract:
- structural model validation returns a typed immutable input;
- a pure semantic validator evaluates that typed input and returns deterministic issues/warnings;
- an explicit normalizer may transform approved legacy inputs and records every transformation;
- admission policy checks resource budgets and dependency readiness;
- handler execution occurs only after all required gates;
- output model validation and independent verification run after the handler.

No validator code or tests were created.

## 2. Validator architecture

### 2.1 Pipeline stages

| Stage | Input | Responsibility | May call handler? |
|---|---|---|---:|
| V0 Transport | raw request bytes | content type, encoding, size, duplicate JSON keys, non-finite constants, nesting | no |
| V1 Structural | decoded object | Pydantic model, required/optional/null/type/field constraints | no |
| V1N Normalization | validated V0 compatibility input | explicit approved coercion/default/normalization adapter | no |
| V2 Semantic | typed immutable model | units, ranges, cross-field rules, grammar, domain invariants | no |
| V2P External preflight | typed model | bounded domain parser only where pure validation cannot establish syntax | no, separate worker only |
| V3 Admission | validation receipt | authorization, CPU/memory/time/concurrency/output/dependency budget | no |
| H Handler | normalized model dump | actual capability operation | yes |
| V4 Output structure | handler result | output Pydantic model, finite/size/union checks | handler already ran |
| V5 Verification | typed output + input receipt | independent oracle/reference/human review | no handler reuse as oracle |
| V6 Display | verified result | warnings, review/withhold decision | no |

A handler must not run before V0–V3 pass.

### 2.2 Pure validator callable contract

Each semantic validator is a code-owned callable with the logical signature:

    validate(input_model, immutable_validation_context) -> ValidationResult

It must:
- accept one approved input model type;
- be deterministic for identical model/context/version;
- not mutate the model;
- not read/write files, databases, network, environment variables, secrets or clocks;
- not call a handler, model provider, oracle or subprocess;
- not import optional scientific dependencies;
- use bounded loops/recursion/regex/parser work;
- return structured issue codes and field paths;
- never echo raw input values in diagnostic messages.

A validator that needs RDKit, Cantera, SciPy, SymPy, a source database or an external authority is not a pure semantic validator. It must be represented as a separate bounded preflight/oracle service with its own dependency and admission policy.

### 2.3 Validation context

Immutable context fields:
- contract_id;
- contract_version;
- canonical subject_id;
- registry_snapshot_digest;
- input_model_ref;
- input_schema_digest;
- validator_ref/version;
- normalization_profile/version;
- policy version references;
- locale only if the validation semantics explicitly depend on it.

Do not include current time, random seeds, user identity, raw question text, provider credentials or mutable global configuration in the pure validator context.

### 2.4 Validation result

| Field | Meaning |
|---|---|
| status | VALID, INVALID, REVIEW_REQUIRED or PREFLIGHT_REQUIRED |
| issues | ordered blocking findings |
| warnings | ordered non-blocking findings |
| normalized_input_ref | optional reference to a separately generated normalized model |
| assumptions | explicit assumptions/default provenance |
| validator_ref/version | exact validator identity |
| input_schema_digest | schema version validated |
| context_digest | immutable context binding |

No issue record contains the raw field value. It may contain actual_type, expected type/range, field path and a safe message key.

## 3. Structural vs semantic vs verification boundary

| Example | Structural schema | Semantic validator | Independent verification |
|---|---|---|---|
| Ohm's law | three required nullable fields | exactly two non-null; positive resistance; unit/sign rules | recompute missing value using independent equation implementation |
| Kepler period | positive numeric fields | AU/solar-mass convention and allowed magnitude | independent formula/oracle and hand fixtures |
| DNA sequence | bounded string | alphabet, normalization, U/T policy | independent sequence/composition reference |
| Molecule SMILES | bounded string | pure character/length checks; optional isolated RDKit parse preflight | authoritative chemistry/reference review as required |
| Reaction balance | reactant/product arrays | species count, formula grammar, duplicates, element validity | independent atom/charge conservation check |
| Probability distribution | discriminated family/operation model | family-specific parameter and x/q compatibility | pinned SciPy/R reference |
| Hypothesis test | discriminated test model | sample sizes, alternatives, contingency/group dimensions | pinned independent statistics implementation and assumptions review |
| Legal citation | required citation components | citation shape and at-least-one-identifier rule | authoritative law database/human review; not provided by structure |
| Chronology | event/date/source fields | ISO date and ordering/duplicate rules | source existence and historical truth require independent evidence |
| Likert scoring | typed item matrix | bounds, reverse keying and missing policy | scoring fixtures; not psychological diagnosis |
| Graph expression | bounded expression string | safe AST grammar and node/depth/operator limits | graph numerical comparison; current parse_expr/lambdify path is blocked |
| Knowledge retrieval | bounded query | nonempty/searchable query tokens | approved source passage provenance; retrieval hit does not prove answer truth |

Schema validity must never be reported as factual correctness.

## 4. Field-path and issue-code contract

Use JSON Pointer-like field paths:
- root: empty path;
- object field: /field_name;
- array item: /items/0;
- nested field: /items/0/value;
- escape ~ as ~0 and / as ~1.

Issue fields:
- code;
- path;
- severity;
- expected;
- actual_type;
- message_key;
- validator_ref/version;
- rule_id.

No raw value, exception text or learner-authored text is included.

Issue ordering:
1. structural field errors in schema order;
2. semantic field-local rules by stable rule_id;
3. cross-field rules by stable rule_id;
4. warnings sorted by path then code.

Deduplicate only identical (code, path, rule_id) findings. Distinct failed constraints on one field remain separate if they have different remediation.

## 5. Normalization contract

Normalization is not a hidden side effect of validation.

A normalization adapter must declare:
- source V0 contract version;
- target V1 model;
- exact field transformations;
- accepted legacy types;
- whitespace/case/unit transformations;
- null/default behavior;
- transformation receipt codes;
- whether original input is retained;
- compatibility expiry/deprecation window.

Examples from current handlers:
- numeric string converted to float;
- value stringified before integer parsing;
- text stripped;
- alternative upper/lower normalization;
- superscript ²/³ converted to exponent syntax;
- DNA whitespace removed and U normalized to T.

Each transformation is either:
- retained explicitly in V1;
- moved into a versioned compatibility adapter;
- removed as a breaking V2 change;
- blocked as unsafe/ambiguous.

The semantic validator receives the normalized typed model, not arbitrary raw legacy payload. The receipt preserves the original contract version and transformation list without storing raw values.

## 6. Bounded pure validation rules

### 6.1 Computational bounds

Every validator declares:
- max input bytes (enforced at transport);
- max string characters;
- max array elements;
- max matrix cells;
- max nesting depth;
- max parser/AST nodes;
- max recursion depth;
- maximum algorithmic complexity class;
- wall-time and cancellation expectation;
- max issue count/output bytes.

Avoid regex patterns with catastrophic backtracking. Prefer bounded tokenizers/iterative parsers for untrusted expressions. Avoid recursive traversal without explicit depth checks.

### 6.2 Numeric rules

- bool is never accepted as a measurement, count or probability merely because bool subclasses int.
- Reject NaN and +/-Infinity before arithmetic.
- Distinguish integer-valued numeric input from strict JSON integer.
- Define unit and sign convention.
- Define maximum magnitude before conversion/solver execution.
- Guard intermediate overflow, not only input finiteness.
- Record whether values are exact integers, IEEE-754 floats or decimal strings.
- Defaults and unit assumptions must be visible in result metadata.

### 6.3 Array and matrix rules

- enforce exact and maximum cardinality before allocating derived structures;
- enforce rectangular matrices before cell traversal;
- reject nested arrays where scalar vectors are required;
- define ordering and tie-break rules;
- preserve input order where it is semantically significant;
- bound Cartesian products and combinatorial expansion;
- do not allocate a full truth table beyond the approved variable count.

### 6.4 Parser/grammar rules

- use explicit allowlisted AST/token grammar;
- reject calls/attributes/imports/comprehensions/dunder names unless explicitly part of the grammar;
- enforce source length before parse and AST node/depth limits during parsing;
- do not use eval/exec/parse_expr/lambdify on learner-controlled input;
- parser failures map to stable codes rather than raw exceptions.

The graph expression path remains blocked until its SymPy eval/exec boundary is replaced or independently isolated and reviewed.

## 7. Validator coverage blueprint for all 111 identities

### 7.1 Inherited base (50 identities)

All 25 domain_query and 25 knowledge_search records reference a common query validator:
- query string, stripped, nonempty, max 4,096 characters;
- at least one searchable token longer than one character;
- no extra user-controlled source-scope or reviewer fields;
- subject-specific source scope is supplied by immutable execution context, not by payload.

Output validation:
- status is evidence_found or no_approved_evidence;
- matches/citations bounded to 30;
- source/review/retrieval metadata shape validated;
- shared_rag_status allowlist;
- no_approved_evidence remains a non-answer status and cannot be promoted to factual success.

The two capability IDs may reuse the same validator/model but keep distinct identity and policy records.

### 7.2 Direct custom (27 identities)

Each direct identity must bind a dedicated validator or a reviewed reusable validator profile:

| Subject | Capability | Semantic validator responsibility |
|---|---|---|
| astronomy | kepler_orbital_period | positive finite mass/axis; unit convention and magnitude cap |
| bangla | text_profile | text bounds and Bengali block counting contract |
| biology | dna_sequence_analysis | sequence alphabet, U/T normalization, ambiguity and length |
| chemistry | molecule_analysis | string/length gate; isolated RDKit preflight required for actual SMILES validity |
| chemistry | reaction_balance | formula grammar, species count, duplicate and conservation constraints |
| chemistry | chemical_equilibrium | mechanism whitelist/species/physical bounds; remains BLOCKED pending solver budget |
| economics | market_equilibrium | coefficient sign constraints and non-singular equilibrium |
| economics | price_elasticity | positive price/quantity and midpoint denominator |
| electronics | ohms_law | all keys present, exactly two non-null, resistance positive |
| english | text_profile | text/model bounds, spaCy fallback disclosure |
| geography | great_circle_distance | coordinate bounds and Earth-radius convention |
| geography | spherical_polygon_area | coordinate ring, closure, distinct vertices and polygon limits |
| ict | base_conversion | base enum, digit grammar and length |
| ict | truth_table | operator enum and arity |
| ict | boolean_expression_truth_table | bounded grammar, variable count and AST nodes |
| mathematics | linear_equation | one-variable polynomial grammar, degree/numeric bounds |
| music | midi_pitch_frequency | MIDI range, integer-valued note and tuning convention |
| physics | projectile_motion | nonnegative speed/height, angle/gravity bounds and assumptions |
| physics | linear_kinematics | finite values, nonnegative time and t=0 nullable average |
| physics | work_and_energy | mass/speed/displacement and angle/unit policy |
| statistics | descriptive_statistics | numeric vector bounds and quartile/sample-population conventions |
| statistics | frequency_table | numeric vector bounds and ordering |
| statistics | pearson_correlation | equal paired vectors, min size, constant-vector rejection |
| statistics | probability_distribution | 16-family × 10-operation discriminator, family parameters and x/q |
| statistics | hypothesis_test | 12 test discriminators, branch fields, alternatives and defaults |
| statistics | one_sample_t_test | sample bounds, null mean, alternative and confidence bounds |
| computer_science | python_static_analysis | source chars, parser isolation, AST and reporting limits |

### 7.3 Shared custom (31 identities)

Each shared identity receives its own contract record and may reference a shared pure validator only after exact model/semantic equivalence proof.

| Subject | Capabilities | Semantic validator responsibility |
|---|---|---|
| accounting_finance | financial_ratios, straight_line_depreciation, cash_conversion_cycle | denominator, residual value, period and ratio constraints |
| arts_design | color_contrast, hsl_color_harmony, palette_contrast_audit | strict hex colors, palette cardinality, WCAG math and alpha policy |
| business_management | break_even_analysis, unit_economics, discounted_cash_flow, inventory_turnover | contribution, churn, discount-period and average-inventory constraints |
| engineering | axial_member_analysis, simply_supported_beam_center_load, thermal_expansion | units, material assumptions, beam theory and nonnegative final length |
| health_sports_science | session_training_load, weekly_training_load_summary | RPE/duration and exactly seven daily loads; descriptive only |
| history | chronology_audit, timeline_interval_analysis | ISO dates, source field presence, interval/calendar conventions |
| law | legal_citation_completeness, irac_structure_check | citation component structure and IRAC text bounds; no legal correctness claim |
| philosophy_ethics | argument_structure, propositional_truth_table, propositional_argument_validity | premise/grammar/variable bounds and counterexample constraints |
| political_science | dhondt_seat_allocation, largest_remainder_allocation, voter_turnout | integer votes/seats, conservation, tie-break and turnout constraints |
| psychology | likert_scale_score, cronbach_alpha, z_score_standardization | scale/missing/reverse scoring, matrix dimensions, variance; no diagnosis |
| sociology_anthropology | categorical_crosstab, shannon_diversity, gini_coefficient | category cardinality, count/total constraints and estimator convention |

### 7.4 Global tools (3 identities)

| Tool | Semantic validator responsibility | Status |
|---|---|---|
| safe_arithmetic | safe AST grammar, literal/intermediate/exponent limits, no names/calls | separate handler still needs output/verification contract |
| symbolic_math | equation grammar, x-only, AST/degree/number bounds | static validator can be pure; SymPy solver remains lazy and output oracle is separate |
| graph_engine | safe AST grammar, function/operator allowlist, depth/node/output bounds | BLOCKED until parse_expr/lambdify eval/exec path is replaced or reviewed |

## 8. External preflight vs pure validation

Use a separate preflight only when pure structural/semantic rules cannot establish domain syntax:
- RDKit SMILES parse/sanitization;
- Cantera mechanism/species compatibility;
- optional NLP model availability;
- complex graph/symbolic parsing after safe parser replacement;
- authoritative citation/source lookup.

Preflight requirements:
- exact dependency version;
- isolated process/worker;
- CPU/wall/memory/output budget;
- no network unless explicitly approved;
- deterministic or versioned result;
- stable error codes;
- no silent fallback;
- result is not an independent correctness oracle unless separately proven.

If preflight is unavailable, return PREFLIGHT_REQUIRED or capability_unavailable; do not pretend pure validation proved the domain input valid.

## 9. Independent verification remains separate

Semantic validation answers: "Does this input satisfy the declared contract and domain constraints?"

Independent verification answers: "Is the handler result correct under an independently specified method/reference?"

Examples:
- Kepler: independent equation implementation and reference fixture.
- Statistics: SciPy vs independent R/SciPy version or hand calculation; correlated library versions must be documented.
- Chemistry: conservation plus authoritative chemistry reference; parser acceptance alone is not chemical correctness.
- Geometry: independent formula/oracle and antimeridian edge fixtures.
- Legal/history: authoritative source and qualified review; structural validation cannot prove factual correctness.
- Health/psychology: descriptive calculation checks do not provide diagnosis, injury prediction or professional advice.

A validator cannot set independent_truth_verification=true simply because it passed.

## 10. Acceptance gates

- [ ] All 111 identities have a validator_ref or an explicit approved no-op reason.
- [ ] Every validator binds an exact input model and version.
- [ ] Pure validators are deterministic, side-effect-free and bounded.
- [ ] Normalization is separate and fully receipted.
- [ ] Field paths and issue codes are stable.
- [ ] Boolean values are rejected for numeric measurements/counts where not explicitly valid.
- [ ] Cross-field and branch-specific constraints are checked before handler execution.
- [ ] External preflight is separately isolated/admitted.
- [ ] Validators never call the handler or claim independent oracle status.
- [ ] Output validation and display policy remain separate.
- [ ] Graph parser/evaluator blocker remains active until safe AST implementation/review.
- [ ] Professional-domain limitations remain explicit.

## 11. Status and next batch

D-01 remains PENDING. The validator callable, result structure, validation ordering, boundedness rules, field-path contract and coverage responsibilities for all 111 identities are specified. Pure validation is separated from normalization, external preflight, handler execution and independent verification.

**Next Batch 393 — D-01 Field-Level Numeric Precision, Units, Coercion and Default Provenance Matrix.**

- Build a field-level numeric policy across all 111 identities: integer/float/decimal, bool rejection, finite limits, precision and overflow.
- Reconcile units and dimensional conventions for scientific/engineering/finance fields.
- Define defaults, explicit null, omitted values and provenance disclosure.
- Identify precision-sensitive outputs that must use decimal strings or exact rational representation.
- Documentation-only; no models, validators or tests created.
