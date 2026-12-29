# D-01 58-Capability Input/Output Model Coverage Blueprint and Schema Golden-Vector Strategy — Batch 381

**Document ID:** MINDLOOM-ARCH-386  
**Research batch:** 381  
**Status:** IN_RESEARCH / DRAFT — coverage and verification design only; no models, schemas, fixtures or code created  
**Application source baseline:** current main HEAD reverified at Batch 375: 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Parent:** Documents 207, 384 and 385  
**Decision:** D-01 remains PENDING owner approval

---

## 1. Executive result

The source audit found 58 custom subject capability declarations (27 direct + 31 shared), three global callable tools, and 50 inherited base contracts (domain_query + knowledge_search across 25 subject engines). The complete scope is 111 identities: 108 subject-scoped + 3 global. None of those declarations currently references a typed Pydantic input model or output model. The shared registration stores required field names only; EngineCapability stores input/output field-name tuples only. The catalogue explicitly emits undeclared input/output schema metadata. This is a contract-coverage gap, not evidence that handlers do no validation.

The proposed minimum coverage is:
- 111/111 unique capability/tool identities (50 inherited + 58 custom + 3 global);
- 111/111 code-owned input model references;
- 111/111 code-owned output model references;
- 222 model references in total (111 input + 111 output); identical model classes may be reused only where exact schema equivalence is proven;
- separate structural, semantic, admission, execution, output, oracle and display decisions;
- validation and serialization schema projections;
- source-grounded golden vectors and independent oracle fixtures kept as different evidence classes.

No model names, field shapes or defaults may be treated as approved until mapped to actual handler inputs/outputs and reviewed by the owner. This document proposes a coverage blueprint, not generated model implementations.

## 2. Evidence and contract gap

Document 384 inspected all 25 subject engine modules, CapabilitySpec, EngineCapability, the 31 shared registrations, capability catalogue, output validator, API transport models and dependency declaration.

Evidence summary:
- CapabilitySpec has capability_id, description, loader, required_fields and version; no typed input/output model references.
- Shared registration rows contain (capability_id, description, handler, required_fields); no optional field, output shape, unit or domain model.
- EngineCapability has name/version/description/subjects/input_fields/output_fields/handler; field tuples are names, not types.
- DemandDrivenSubjectEngine checks payload dict, missing required names, handler result dict and boolean ok; it does not centrally validate all types, extra fields, units or domain constraints.
- EngineRegistry checks required names and a minimal result shape.
- OutputValidator uses a separate hand-maintained capability list; Batch 204 identified a static parity gap.
- capability_catalog.py reports input field types and output schema as not declared.
- requirements.txt uses a lower bound pydantic>=2.9.0 rather than an exact reproducible lock in the inspected file.

Therefore, the model contract must be introduced as a separately versioned declaration layer and then integrated into the execution boundary only after approval. Do not claim that API transport BaseModels are capability contracts.

## 3. Canonical coverage unit

A contract is identified by the tuple:

(scope, subject_id|null, capability_id, contract_version)

For each identity define:
- input_model_ref;
- output_model_ref;
- semantic_validator_ref (may be an explicit no-op only where reviewed);
- admission_policy_ref;
- verification_policy_ref;
- display_policy_ref;
- schema dialect/version;
- owner/review state.

The model references are static code-owned symbols, not import paths supplied by a request or LLM. Do not dynamically import a model class from payload metadata.

Suggested naming convention only:
- Subject input: {Subject}{Capability}InputV1
- Subject output: {Subject}{Capability}OutputV1
- Shared tool input/output: {ToolName}InputV1 / {ToolName}OutputV1

Naming is illustrative and not an approval to create these classes. Names must not encode a mutable dependency version; contract_version is explicit metadata.

## 4. Complete 58-capability coverage blueprint

The table lists one input and output model responsibility for every declaration. The "field contract source" column is deliberately conservative: exact field names must be copied from the pinned handler and existing payload contract, not guessed from the capability name. Where Batch 384 recorded a known optional/default field, it is called out explicitly.

| Subject | Capability | Input model family / field contract source | Output model family | Additional semantic validator / gate |
|---|---|---|---|---|
| Astronomy | kepler_orbital_period | strict positive physical scalars; confirm actual field names and AU/solar-mass units from handler | period quantity + units, assumptions, method | orbital convention, positive mass/axis, independent Kepler oracle |
| Bangla | text_profile | bounded UTF-8 text; exact handler options only | token/character/script metrics + method/limitations | Unicode/script policy, tokenizer version, descriptive-only output |
| Biology | dna_sequence_analysis | bounded sequence string and explicit supported options | sequence/composition metrics + parser provenance | alphabet/ambiguity/strand policy, sequence complexity and limits |
| Chemistry | molecule_analysis | bounded SMILES string and explicit parser options | formula/descriptors/counts + RDKit provenance | sanitization/stereochemistry, atom/bond/resource caps, chemistry reference |
| Chemistry | reaction_balance | bounded reactant/product species representation; confirm exact current payload | coefficients/species/conservation receipt | formula grammar, known elements, atom/charge conservation, solver bound |
| Chemistry | chemical_equilibrium | mechanism, temperature, pressure and composition as distinct typed fields | equilibrium state + mechanism/solver/assumptions | mechanism species compatibility, units, physical bounds, convergence and resource gate; remains BLOCKED pending review |
| Economics | market_equilibrium | demand/supply model coefficients and declared convention | equilibrium quantity/price + status | slope/sign/singularity and negative-solution convention |
| Economics | price_elasticity | price/quantity pairs and explicit convention | elasticity + midpoint/method metadata | positivity, zero denominator, midpoint convention |
| Electronics | ohms_law | discriminated known-value variants for exactly two of V/I/R | completed V/I/R + equation/unit receipt | reject fewer/more than two known values; unit and sign policy |
| English | text_profile | bounded UTF-8 text and explicitly supported options | token/character metrics + method/limitations | tokenizer/version and benchmarked descriptive claims |
| Geography | great_circle_distance | two coordinate pairs, datum/reference explicit | distance + unit/radius/datum | lat/lon bounds, longitude convention and Earth-radius policy |
| Geography | spherical_polygon_area | bounded ordered coordinate ring(s) | area + spherical convention | ring closure, orientation, antimeridian/pole and geometry validity |
| ICT | base_conversion | integer/string representation, source and target base | converted representation + exactness | base range, sign, digit alphabet, large integer bounds |
| ICT | truth_table | explicit operator/operand representation | bounded truth rows + variable order | operator arity and truth semantics |
| ICT | boolean_expression_truth_table | bounded expression text and grammar version | truth rows + parsed variable order | grammar/AST/node/variable caps; never eval |
| Mathematics | linear_equation | bounded equation text + grammar version | solution status/value(s) + substitution receipt | one-variable grammar, identity/no-solution cases |
| Music | midi_pitch_frequency | MIDI note and optional tuning input | frequency + note/tuning metadata | MIDI range, concert-A default provenance, temperament |
| Physics | projectile_motion | strict speed/angle and optional gravity/initial height | trajectory/range/time/height quantities + assumptions | units, angle domain, no-drag assumption; gravity_m_s2 and initial_height_m defaults require provenance |
| Physics | linear_kinematics | explicit known kinematic values and units | derived quantities + equation/assumptions | constant-acceleration and time/sign conventions |
| Physics | work_and_energy | force/displacement/mass/speed inputs and angle convention | work/energy quantities + equation | units, angle and model assumptions |
| Statistics | descriptive_statistics | bounded finite numeric vector + requested statistic options | typed descriptive summary + estimator metadata | sample/population, quantile convention, overflow and constant vector |
| Statistics | frequency_table | bounded categorical or numeric observations + mode/bin options | ordered frequency rows + bin metadata | bin edges, missing values, category ordering and tie policy |
| Statistics | pearson_correlation | paired bounded finite vectors | coefficient + sample metadata/warnings | equal lengths, minimum n, constant vectors, population/sample covariance convention |
| Statistics | probability_distribution | discriminated family/operation union with family-specific parameters | family/operation-specific scalar or vector output | full family × operation × parameter matrix; remains BLOCKED pending handler review |
| Statistics | hypothesis_test | discriminated test-family input union | test-family output + assumptions/effect-size/limitations | assumptions, tails, alpha, multiple testing and per-test semantics; remains BLOCKED |
| Statistics | one_sample_t_test | bounded sample, population mean, alternative and confidence | t/df/p/CI/effect-size typed result | sample assumptions, extreme-value handling, SciPy receipt and independent oracle |
| Computer Science | python_static_analysis | bounded source bytes/text and analysis options | static findings/metrics + parser receipt | isolated parser resource limits; no execution/security certification; remains BLOCKED for secure boundary |
| Accounting & Finance | financial_ratios | typed financial statement values, periods and currency | ratio set + definitions/limitations | accounting definition, period/currency alignment and denominator-zero |
| Accounting & Finance | straight_line_depreciation | cost, residual value, useful life and period inputs | depreciation schedule/result + convention | nonnegative useful life, residual/cost relation, partial-year/tax scope |
| Accounting & Finance | cash_conversion_cycle | sales/COGS and average balance inputs with period | component days + cycle result | period alignment, day-count and denominator conventions |
| Arts & Design | color_contrast | strict foreground/background color representation | contrast ratio + WCAG version | color encoding, alpha compositing and WCAG method |
| Arts & Design | hsl_color_harmony | strict color input and harmony selection | palette colors + color-space metadata | hex/RGB/HSL conversions; no aesthetic-quality assertion |
| Arts & Design | palette_contrast_audit | bounded foreground palette + background | per-pair contrast results + aggregate status | alpha, color-space and WCAG policy |
| Business Management | break_even_analysis | fixed cost, price, variable cost and units/currency | break-even quantity/revenue + assumptions | contribution margin, units and denominator conditions |
| Business Management | unit_economics | cohort/period/revenue/cost/churn fields | unit metrics + assumptions/limitations | cohort alignment, churn units, LTV horizon; no investment recommendation |
| Business Management | discounted_cash_flow | dated/periodic cash flows, discount rate and currency | PV/NPV + schedule and convention | timing, rate-period match, currency and day-count; no recommendation |
| Business Management | inventory_turnover | COGS, opening/closing inventory, optional period | turnover/days + period convention | period/currency alignment; period_days default 365 requires provenance |
| Engineering | axial_member_analysis | force/area/length/material inputs with units | stress/deformation quantities + assumptions | unit consistency, material model and linear-elastic scope |
| Engineering | simply_supported_beam_center_load | load/span/section/material parameters | reactions/moment/deflection/stress + assumptions | beam theory, support and material assumptions; engineering review |
| Engineering | thermal_expansion | length/coefficient/temperature delta/material range | expansion/final length + units | coefficient units and material temperature validity |
| Health & Sports Science | session_training_load | duration and RPE scale inputs | session load + scale metadata | scale definition, duration units; descriptive only |
| Health & Sports Science | weekly_training_load_summary | bounded daily load sequence | weekly aggregate/monotony/strain + method | exactly seven daily values per current audit, missing-day and formula policy; no injury-risk claim |
| History | chronology_audit | bounded event/date/source records | ordered timeline + date precision/source status | calendar/timezone and source verification; ordering is not factual verification |
| History | timeline_interval_analysis | start/end dates and interval convention | duration/interval result + convention | calendar, inclusive/exclusive boundary |
| Law | legal_citation_completeness | jurisdiction/citation components and bounded text | structural completeness findings + rubric | current authority validation and qualified review; no legal conclusion |
| Law | irac_structure_check | bounded IRAC section text and rubric version | structural findings + word counts | section/rubric version; no legal correctness conclusion |
| Philosophy & Ethics | argument_structure | premise/conclusion/inference records | argument structure + missing-link findings | distinguish structural representation from truth/validity |
| Philosophy & Ethics | propositional_truth_table | bounded formal expression/variable grammar | truth rows + variable order | parser grammar, variable cap and independent logic oracle |
| Philosophy & Ethics | propositional_argument_validity | bounded premises/conclusion grammar | validity status + counterexample if any | bounded counterexample search and independent evaluator |
| Political Science | dhondt_seat_allocation | party vote counts, seat count and tie policy | seat allocation + quotient trace | nonnegative integer votes, seat bounds and tie-break |
| Political Science | largest_remainder_allocation | counts/population/seat total and quota method | allocation + remainder trace | exact quota/tie policy and conservation of seats |
| Political Science | voter_turnout | eligible voters, ballots cast and optional invalid count | turnout/valid ballots + denominator metadata | count relationships; invalid_ballots default 0 requires explicit disclosure |
| Psychology | likert_scale_score | bounded item responses, keying and missing policy | score/subscale + scoring provenance | reverse-key, range and missing-data policy; not diagnosis |
| Psychology | cronbach_alpha | bounded respondent × item matrix | alpha/item statistics + missingness metadata | zero variance, missingness and dimensionality limits |
| Psychology | z_score_standardization | bounded finite numeric vector + SD convention | standardized values + mean/SD metadata | sample/population SD and zero-variance policy |
| Sociology & Anthropology | categorical_crosstab | bounded typed categorical records | crosstab counts + category ordering | null/missing and cardinality bounds |
| Sociology & Anthropology | shannon_diversity | nonnegative category counts | diversity index + log-base metadata | zero handling, log base and sampling interpretation |
| Sociology & Anthropology | gini_coefficient | bounded nonnegative numeric values | coefficient + estimator convention | zero-total, sorting and finite-sample correction |

The table is a responsibility blueprint, not a source of guessed field names. Before model authoring, each row must be reconciled against the exact handler signature, payload reads, required_fields, defaults, output keys and current tests. Where current source differs from the table, the source evidence wins and the discrepancy becomes a review finding.

## 5. Three global tool contracts

| Global tool | Input contract family | Output contract family | Required special controls |
|---|---|---|---|
| safe_arithmetic | bounded expression + explicit grammar/version | typed exact/decimal result + parse/evaluation metadata | no eval; AST/node/depth/operation bounds; numeric overflow policy |
| symbolic_math | bounded symbolic expression/equation + operation enum | typed symbolic expression/solution set + conditions | grammar, symbol/degree/complexity limits, explicit solution semantics |
| graph_engine | bounded single-variable expression + x-domain/sample controls | bounded points/series + domain/gap metadata | no eval; sample count and output byte caps; discontinuity/domain policy |

The global tools use the same contract governance as subject capabilities. They do not count as additional subject declarations; they raise the total contract identity count from 58 to 61.

## 6. Source-to-model reconciliation sheet

For every one of the 61 identities, collect the following before authoring a model:
1. exact subject/scope/capability identity and version;
2. CapabilitySpec or EngineCapability source span;
3. handler function source span and loader resolution;
4. every payload key read by the handler;
5. every required_fields/input_fields entry;
6. optional/default behavior, including default value and source location;
7. all accepted types/coercions and explicit bool rejection;
8. numeric/string/array bounds and units;
9. cross-field conditions and branch-specific requirements;
10. every returned key and its possible types/statuses;
11. error branches and stable error code proposal;
12. lazy dependency import and dependency version requirement;
13. resource-sensitive parser/solver/vector operations;
14. current direct/integration tests that exercise the contract;
15. independent oracle/reference requirement;
16. unresolved/ambiguous source facts.

Do not infer optional fields by reading only required_fields. Do not infer output schema from a successful example. Do not use type annotations in a handler as the complete contract without checking runtime behavior and tests.

## 7. Golden-vector taxonomy

Golden vectors are versioned evidence records. They must not be generated from the model under test and then treated as independent truth.

| Vector class | Purpose | Source of expected result | Counts as independent correctness? |
|---|---|---|---|
| G0 Schema identity | schema ID, dialect, version, model refs | approved declaration | no |
| G1 Required/optional/null | presence-state behavior | approved field contract | no |
| G2 Type/coercion | accepted/rejected primitive types | explicit model policy | no |
| G3 Boundary | min/max/length/cardinality | handler contract + reviewed bounds | no |
| G4 Semantic | cross-field/unit/grammar constraints | domain rule and reviewed specification | no |
| G5 Output shape | success/failure/warning envelope | approved output contract | no |
| G6 Serialization | validation vs serialization representation | generated schemas and serializer behavior | no |
| G7 Oracle | mathematical/scientific result | independent implementation/reference/hand calculation | yes, only if independence criteria are met |
| G8 Resource | time/memory/bytes/complexity | measured isolated execution | no; resource evidence |
| G9 Compatibility | old/new version payload and schema | explicit migration policy | no |

Each vector stores:
- vector_id and class;
- contract identity/version;
- exact input bytes or canonical JSON value;
- expected accept/reject result;
- expected stable error code and field path (not brittle full error prose);
- expected normalized output or output schema projection where applicable;
- provenance URI/document/source span;
- reference implementation/version for G7;
- tolerance and numeric comparison rule for G7;
- creation/review state and reviewer;
- input/output digest and canonicalization version.

No learner personal data, secrets, production payloads or copied real user work should be embedded in fixtures.

## 8. Minimum golden-vector matrix per contract

Every one of 61 contracts must have a reviewed vector plan. The minimum structural plan is:

| Dimension | Required cases |
|---|---|
| Presence | required present; required missing; optional omitted; optional explicit null; nullable present null |
| Primitive | correct type; bool-vs-number; integer-vs-float; numeric string; wrong container |
| Extra fields | unknown key; misspelled key; duplicate JSON key at V0 boundary |
| Boundaries | below min; exact min; exact max; above max; empty and maximum cardinality |
| Finite numeric | NaN; +infinity; -infinity; huge magnitude/overflow path |
| Cross-field | valid combination; each invalid combination; mutually exclusive/required-together fields |
| Defaults | omitted default; explicit same value; explicit override; default provenance appears in output assumptions |
| Output | valid success; valid domain failure; malformed handler output; extra/missing output; non-finite output |
| Projection | validation schema; serialization schema; $defs/$ref resolution; deterministic canonical digest |
| Compatibility | current version valid; previous version compatibility decision; unknown version rejected |

Not every row applies to every contract. A nonnumeric text contract does not need a numeric min/max fixture; it still needs an explicit NOT_APPLICABLE reason. The plan must not inflate test counts by duplicating irrelevant cases.

For G7 oracle evidence, the exact cases depend on assurance level:
- A0: deterministic structural/algorithm checks with no claim of independent truth;
- A1: independent computational oracle, hand-checked fixtures, edge cases and justified tolerance;
- A2: authoritative domain reference plus scoped evidence and review;
- A3: restricted descriptive output and qualified human review; numerical oracle does not remove professional-policy limits.

## 9. Pydantic and JSON Schema projection rules

Pydantic v2 can emit JSON Schema in validation and serialization modes; these are not interchangeable. Decimal is an important example: validation may accept JSON number or string while serialization can emit a string. Both projections must be frozen and tested for every model where representations differ. [1]

Strict mode reduces coercion, but strict behavior differs between Python and JSON validation paths for some types. Therefore:
- validate actual API JSON bytes using the chosen JSON validation path;
- test direct Python orchestrator payloads separately;
- explicitly reject booleans for numeric measurement fields;
- document any intentional JSON string representation for dates/decimals;
- do not assume strict=True alone captures all domain semantics. [2]

JSON Schema Draft 2020-12 separates Core and Validation and defines structural assertions; it cannot express all application-level domain rules. The schema dialect must be declared and validated with the intended vocabulary. [3]

Recommended projection receipt:
- pydantic_version and pydantic_core_version;
- model qualified symbol and contract version;
- generation mode (validation or serialization);
- schema dialect URI;
- schema bytes and SHA-256;
- canonicalization algorithm/version;
- resolved $ref/$defs inventory;
- warnings emitted by schema generation;
- external schema validator name/version/result;
- semantic validator references kept separately.

Pydantic-generated schema must not be edited manually after generation without a tracked override and a round-trip conformance test. Any custom JSON Schema metadata that describes runtime validation must be backed by a runtime semantic validator; schema annotations alone do not enforce behavior.

## 10. Schema golden-vector generation protocol

1. Freeze source commit, dependency lock and contract identity.
2. Resolve one code-owned input and output model for each contract.
3. Generate validation and serialization projections separately.
4. Validate each projection against the pinned Draft 2020-12 meta-schema.
5. Resolve all local $refs/$defs; external references must be immutable and allowlisted.
6. Canonicalize schemas using the approved JCS implementation only after D-06 approval; until then, store raw schema bytes and a provisional digest clearly marked non-canonical.
7. Run structural vectors against the actual Pydantic runtime.
8. Run independent JSON Schema validator cross-checks where compatible.
9. Run domain semantic vectors through the semantic validator independently of the model.
10. Run G7 oracle vectors through an independently selected oracle; do not reuse the handler's function or library path.
11. Compare generated schemas with reviewed golden schemas; any diff requires explicit review.
12. Verify no heavy subject dependency is imported merely by importing model declarations or generating the catalogue.
13. Produce a machine-readable coverage receipt listing 61 identities and all model refs.
14. Reject publication if any identity is missing, duplicated, unresolved or references an unapproved model.

The parser/model generation step must not import handler implementations to obtain runtime values. The catalogue should use static, lightweight declarations.

## 11. Stable error contract

Separate:
- transport errors (malformed JSON, duplicate keys, body too large);
- structural errors (missing field, wrong type, extra field);
- semantic errors (unit mismatch, invalid formula, inconsistent dimensions);
- admission errors (blocked capability, budget exceeded, unauthorized);
- execution errors (timeout, dependency unavailable, handler failure);
- output contract errors (malformed result, missing field, non-finite result);
- verification errors (oracle mismatch, evidence unavailable);
- display restrictions (review required, output withheld).

Use stable error_code and field path. Never expose raw exception traces, filesystem paths, internal provider tokens or secret values. Do not collapse all failures into ok=false without a typed error class.

## 12. Model coverage and release gates

| Gate | Required proof |
|---|---|
| COV01 | 108/108 subject-scoped identities enumerated once, including 50 inherited base contracts and 58 custom declarations |
| COV02 | 3/3 global tools enumerated once |
| COV03 | 111/111 input model refs are code-owned and resolvable |
| COV04 | 111/111 output model refs are code-owned and resolvable |
| COV05 | no generic dict[str, Any] capability payload without an approved typed wrapper |
| COV06 | exact handler payload reads and return keys reconciled for all 61 |
| COV07 | optional/null/default semantics explicitly reviewed for all fields |
| COV08 | validation and serialization schema generated and validated |
| COV09 | schema golden vectors exist for all applicable dimensions |
| COV10 | semantic validators are separately referenced and tested |
| COV11 | oracle evidence remains independent of handler implementation |
| COV12 | no eager scientific imports from model/catalogue loading |
| COV13 | contract versions and compatibility decisions are explicit |
| COV14 | runtime orchestrator enforces input before handler and output after handler |
| COV15 | route/assurance/resource/display gates remain independent from schema validity |
| COV16 | all blocked capabilities remain blocked until separate owner/security/domain review |

Passing COV01–COV13 does not prove COV14–COV16. Model completeness is not execution authorization or production readiness.

## 13. Dependencies and unresolved decisions

- D-01: owner approval of the 61 contract identities, model ownership and contract version policy.
- D-03: canonical capability identity grammar must be approved before model refs are keyed by a public ID.
- D-04: canonical subject identity/alias policy must be approved.
- D-06: JCS canonicalization approval is required before claiming canonical schema digests.
- D-07: raw JSON parsing, duplicate-key rejection, non-finite policy and body limits must be enforced before Pydantic.
- D-09/D-11: risk, resource admission and verification policies remain separate references.
- Dependency governance: pin a tested Pydantic v2 and pydantic-core pair in the lockfile; a lower bound alone is not a reproducible contract.
- Exact fields for every model remain source-reconciliation work; this document deliberately does not invent them.
- Existing handler behavior may be inconsistent across capabilities; contract authoring must record discrepancies rather than silently normalize them.

## 14. Research references

1. Pydantic JSON Schema generation documents Draft 2020-12 output and separate validation/serialization modes: https://pydantic.dev/docs/validation/latest/concepts/json_schema/
2. Pydantic strict mode documents coercion behavior and the difference between strict Python and JSON validation for some types: https://pydantic.dev/docs/validation/latest/concepts/strict_mode/
3. JSON Schema specification identifies 2020-12 as the current published version and separates Core and Validation: https://json-schema.org/specification
4. JSON Schema Validation defines structural instance assertions; it does not replace application domain validators: https://json-schema.org/draft/2020-12/json-schema-validation

## 15. Status and next batch

D-01 remains PENDING. This is a coverage blueprint and golden-vector design, not approved models or runtime enforcement. No source code, model code, schema files, tests, fixtures, dependencies, database, migration, PR, merge or deployment changed.

**Next Batch 382 — D-01 Exact Handler Payload/Output Reconciliation for the 58 Capabilities and Three Global Tools.**

- Inspect each handler's actual payload reads, branch-dependent required fields, optional defaults, output keys and error paths against the 61-row model blueprint.
- Produce a source-span-backed field ledger; mark every unknown rather than infer it.
- Prioritize direct declarations and all shared registration handlers without narrowing scope to one subject.
- Reconcile exact contract field names before proposing Pydantic model class bodies.
- Documentation-only; no model, schema, fixture, test or runtime changes.


## Scope correction — Batch 384

The earlier 61-row subtotal covered only 58 custom subject capabilities plus three global tools. Every one of the 25 subject engines also inherits domain_query and knowledge_search from SourceGroundedSubjectEngine, adding 50 subject-scoped identities. The complete D-01 inventory is therefore 111 identities (108 subject-scoped + 3 global), requiring 111 input and 111 output model references. See [389 — D-01 Contract Scope Correction, Legacy-Coercion Migration and Runtime Enforcement Boundary](389-d01-contract-scope-correction-compatibility-migration-and-runtime-enforcement-boundary-batch384.md).
