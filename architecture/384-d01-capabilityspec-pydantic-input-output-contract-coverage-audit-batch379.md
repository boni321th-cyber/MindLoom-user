# D-01 CapabilitySpec and Pydantic Input/Output Contract Coverage Audit — Batch 379

**Document ID:** MINDLOOM-ARCH-384  
**Research batch:** 379  
**Status:** IN_RESEARCH / DRAFT — read-only schema coverage audit; no models or dependencies added  
**Application source baseline:** main 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Parent:** Documents 207, 226, 238, 266, 327 and 381

---

## 1. Executive result

D-01 remains PENDING. The current source contains capability declarations and hand-written runtime validation, but the 58 subject-specific declarations do not reference typed Pydantic input/output models.

Verified:
- CapabilitySpec is a frozen dataclass with five fields: capability_id, description, loader, required_fields and version.
- required_fields is only a tuple of names. It does not express field type, optionality, nullability, default, range, units, enum, cross-field constraints, input byte/array limits or output contract.
- Eleven subject engines register 31 capabilities through one shared literal mapping of tuples; the other 14 engines directly declare 27 capabilities.
- Three cross-domain callable tools use a separate EngineCapability dataclass with name/version/description/subjects/input_fields/output_fields/handler. Its field lists contain names only, not typed models.
- DemandDrivenSubjectEngine.execute and EngineRegistry.execute check payload object shape and required-field presence; handlers implement their own additional validation. Extra fields are not centrally rejected, and output validation is shallow at these execution boundaries.
- The catalogue emits placeholder schemas: input type object plus required field names and field_types=not_declared; output type is not_declared.
- Pydantic is already a dependency and API request models use it, but the inspected models are transport-level Lesson/Assessment requests, not capability-specific models.
- No Pydantic input_model/output_model reference was found in the 25 engine modules, shared registration mapping, EngineRegistry or CapabilityCatalog source inspected.

This confirms a contract-model coverage gap, not that every handler lacks useful manual validation. The handler source often validates numbers, bounds, enumerations and cross-field conditions, but those rules are distributed and are not represented in one typed, machine-readable contract.

## 2. Source evidence register

| Source | Blob SHA | Key evidence |
|---|---|---|
| src/engines/demand_driven_subject_engine.py | c7c86332a13e3eae19970c10f346ea555f179b51 | CapabilitySpec dataclass, field validation, manifest and execute behavior |
| src/engines/engine_registry.py | 92ffa773d1ffc447bb87d98f334a791b5337991c | EngineCapability dataclass, registry execute, three global tools |
| src/engines/cross_discipline_capabilities.py | b48e71213a02528628e29872dcb9fe585bd0d0ca | 31 shared subject registrations with required-field tuples and handler functions |
| src/engines/capability_catalog.py | fec7fbb5365bc224d9609f020cc9f830e32f90c7 | input_schema field_types=not_declared and output_schema type=not_declared |
| src/engines/output_validator.py | 8801dbb55406bb51b5f92f52933346db778960a6 | Handwritten capability-specific output validation, not model-generated schema |
| api/index.py | 418c4da1f63e35c30fdbff17db2b27f409cc2ca1 | Pydantic BaseModel transport requests; no capability model reference |
| requirements.txt | 90fda6a87ec984f543e9f3d4bb28be4e973110d3 | pydantic>=2.9.0; no exact pin/lock in this file |

### 2.1 All 25 engine module blobs inspected

| Subject | Source path | Blob SHA |
|---|---|---|
| astronomy | src/engines/astronomy_engine.py | f1b1b8790513eb5b6bbaa377e79547ca064c829b |
| bangla | src/engines/bangla_engine.py | 41193fcea8ee63c511a19688ff113d1fbbd75fc0 |
| biology | src/engines/biology_engine.py | adc6aa59fbb49af3367d29867ca3fa83155e0079 |
| chemistry | src/engines/chemistry_engine.py | 8afcae3d504298c1fec81ede450db8128a73f0b4 |
| economics | src/engines/economics_engine.py | c244114af66e44cfce0943791c7216c437ffbbfb |
| electronics | src/engines/electronics_engine.py | 35d01b8770ce057fa6168b5fa18d3d1a0ee0cbf1 |
| english | src/engines/english_engine.py | cf2879ed7835e134c40cc1efd4f0cb05bb800ce8 |
| geography | src/engines/geography_engine.py | 04b64cf1428fe8717abe48d4bff39229d14d6014 |
| ict | src/engines/ict_engine.py | 1beb39a7851f794cff321f6fb0410d99ac65f372 |
| mathematics | src/engines/mathematics_engine.py | 8db1df8394f735d7994bba70dbd30a19f9165dc5 |
| music | src/engines/music_engine.py | 2906f41fa5e44e53241b10306664c77aee50ecf3 |
| physics | src/engines/physics_engine.py | 532ac1668edc4c65babfef0f270a6125536a85d2 |
| statistics | src/engines/statistics_engine.py | 7525f6e4e1c2d0e57bd9becbf7346369449e2f5e |
| history | src/engines/history_engine.py | af35bcd4e80887f29f975afae1d15c7823c98b45 |
| computer_science | src/engines/computer_science_engine.py | 0f57e1e9f1076fb70486955cc912edf1387b95b6 |
| business_management | src/engines/business_management_engine.py | b44b86f5779aed4346a517fb4478320f84f6755c |
| accounting_finance | src/engines/accounting_finance_engine.py | a7eb75dbc40e4558dbf7a2c30b56e6ad50a82082 |
| psychology | src/engines/psychology_engine.py | ac2f7ac60c68b7ea81acfa517d1c8892df2ce80d |
| sociology_anthropology | src/engines/sociology_anthropology_engine.py | ef2135ee57de865a9a07baa873d76e0b6534415 |
| political_science | src/engines/political_science_engine.py | 73f5ceb2a338baa66e3e790b879d17ebc3fd5ec4 |
| philosophy_ethics | src/engines/philosophy_ethics_engine.py | 8afee32b3e01c76a590a92239f3a5f0d2e83482b |
| law | src/engines/law_engine.py | 9aa4c2616bafc59712a38daf4e465b9284099a3b |
| engineering | src/engines/engineering_engine.py | c4e6e7fd5a42eb9a59323446aabd216465ef8cfd |
| health_sports_science | src/engines/health_sports_science_engine.py | 1a5395f1c2b208769e1f4988f7dd5c65ca03af1e |
| arts_design | src/engines/arts_design_engine.py | cce08edf6cb8d9f2338d4f57befc0dbf6972ffcd |

The scan covered these 25 engine source files for CapabilitySpec, EngineCapability, BaseModel, Pydantic, input/output model/schema references and declaration calls. It is not a claim that no unrelated Pydantic model exists anywhere else in the repository.

## 3. Exact capability coverage

### 3.1 27 direct declarations in 14 subject engines

| Subject | Direct capabilities | Count |
|---|---|---:|
| astronomy | kepler_orbital_period | 1 |
| bangla | text_profile | 1 |
| biology | dna_sequence_analysis | 1 |
| chemistry | molecule_analysis, reaction_balance, chemical_equilibrium | 3 |
| economics | market_equilibrium, price_elasticity | 2 |
| electronics | ohms_law | 1 |
| english | text_profile | 1 |
| geography | great_circle_distance, spherical_polygon_area | 2 |
| ict | base_conversion, truth_table, boolean_expression_truth_table | 3 |
| mathematics | linear_equation | 1 |
| music | midi_pitch_frequency | 1 |
| physics | projectile_motion, linear_kinematics, work_and_energy | 3 |
| statistics | descriptive_statistics, frequency_table, pearson_correlation, probability_distribution, hypothesis_test, one_sample_t_test | 6 |
| computer_science | python_static_analysis | 1 |
| **Total** | | **27** |

### 3.2 31 shared-registration declarations in 11 subject engines

| Subject | Shared capabilities | Count |
|---|---|---:|
| accounting_finance | financial_ratios, straight_line_depreciation, cash_conversion_cycle | 3 |
| arts_design | color_contrast, hsl_color_harmony, palette_contrast_audit | 3 |
| business_management | break_even_analysis, unit_economics, discounted_cash_flow, inventory_turnover | 4 |
| engineering | axial_member_analysis, simply_supported_beam_center_load, thermal_expansion | 3 |
| health_sports_science | session_training_load, weekly_training_load_summary | 2 |
| history | chronology_audit, timeline_interval_analysis | 2 |
| law | legal_citation_completeness, irac_structure_check | 2 |
| philosophy_ethics | argument_structure, propositional_truth_table, propositional_argument_validity | 3 |
| political_science | dhondt_seat_allocation, largest_remainder_allocation, voter_turnout | 3 |
| psychology | likert_scale_score, cronbach_alpha, z_score_standardization | 3 |
| sociology_anthropology | categorical_crosstab, shannon_diversity, gini_coefficient | 3 |
| **Total** | | **31** |

### 3.3 Three global callable tools

EngineRegistry declares three separate EngineCapability records:
- safe_arithmetic;
- symbolic_math;
- graph_engine.

They have input_fields and output_fields tuples, but no referenced Pydantic models or field types in the inspected EngineCapability declaration.

## 4. Contract representation actually present

### 4.1 CapabilitySpec

The current frozen dataclass fields are:
- capability_id: str;
- description: str;
- loader: Callable[[], CapabilityHandler];
- required_fields: tuple[str, ...] = ();
- version: str = "1.0".

Its validation checks:
- capability ID is non-empty and normalized;
- description is non-empty;
- loader is callable;
- required_fields is a tuple of non-empty strings with no duplicates;
- version is non-empty.

Not represented:
- input model reference;
- output model reference;
- field types;
- optional field list;
- nullable vs omitted distinction;
- defaults and default provenance;
- numeric min/max/exclusive bounds;
- string encoding/byte limits/patterns;
- array item schema and cardinality;
- units and coordinate reference;
- enum/discriminator;
- cross-field constraints;
- output status/result variants;
- stable error codes;
- timeout, resource, assurance and verification policy.

### 4.2 Shared registration tuple

The 11-subject shared helper uses tuples:
(capability_id, description, handler, required_fields).

A loop creates CapabilitySpec with the handler captured by a default-bound lambda and version 1.0.0. No input/output model reference is supplied.

This helper preserves handler and required-field names, but it cannot declare optional fields or typed output shapes.

### 4.3 EngineCapability

The three global tools use a frozen dataclass with:
- name;
- version;
- description;
- subjects;
- input_fields;
- output_fields;
- handler.

This is a useful declaration inventory, but input_fields/output_fields are only tuples of names. EngineRegistry.execute checks required input names and verifies that the handler returns a dict with an ok key. It does not validate every declared output field's type/shape.

### 4.4 Execution validation

DemandDrivenSubjectEngine.execute:
- checks capability exists and is not disabled;
- requires payload to be a dict;
- checks missing required field names;
- lazily loads handler;
- invokes handler;
- checks result is a dict and result.ok is bool.

It does not centrally reject extra fields or validate their types/units/ranges. The handlers perform their own checks.

EngineRegistry.execute:
- checks required input fields are present;
- invokes the handler;
- checks only dict plus ok key before returning.

The separate EngineOutputValidator adds hand-written checks for selected capabilities, but that is not a shared typed input/output contract and the source lists have a known parity gap from Batch 204.

## 5. Optional input and output contract gap

required_fields cannot represent the full handler contract. Examples from inspected source:

| Capability | Declared required fields | Additional optional/default behavior in handler |
|---|---|---|
| projectile_motion | speed_m_s, angle_deg | gravity_m_s2 default and initial_height_m default |
| midi_pitch_frequency | midi_note | concert_a_hz defaults to 440 |
| cash_conversion_cycle | net_credit_sales, cost_of_goods_sold, average_receivables, average_inventory, average_payables | period_days defaults to 365 |
| voter_turnout | eligible_voters, ballots_cast | invalid_ballots defaults to 0 |
| inventory_turnover | cost_of_goods_sold, opening_inventory, closing_inventory | period_days defaults to 365 |
| weekly_training_load_summary | daily_loads | exact length 7 is enforced in handler |

This is only a sample of the schema gap. The handler may also impose bounds, reject booleans, parse dates/formulas, or enforce cross-field relationships. Those rules are not discoverable from required_fields alone.

Output contracts are also missing. For example, a handler may return model, assumptions, limitations, warnings and several numeric fields. The registry does not declare their types or guarantee they are present. The validator has a separate hand-written subset.

## 6. Catalogue projection is explicitly incomplete

CapabilityCatalog currently produces a structural placeholder:
- input_schema.type = object;
- input_schema.required = required_fields;
- input_schema.field_types = not_declared;
- output_schema.type = not_declared;
- resource_profile = unmeasured;
- timeout_policy = not_enforced.

This is honest as a report-only placeholder. It must not be promoted to a complete schema or runtime validation contract.

The catalogue's manifest_hash uses json.dumps(sort_keys=True, separators=(",", ":")) followed by SHA-256. This is not the approved RFC 8785 JCS process; D-06 remains separate and pending.

## 7. Pydantic coverage: transport models vs capability models

api/index.py imports pydantic.BaseModel and defines request models such as:
- LessonRequest;
- LessonVoiceRequest;
- AssessmentGenerateRequest;
- AssessmentSubmitRequest.

These models validate HTTP transport payloads. They do not define input/output contracts for the 58 subject capabilities or three EngineCapability shared tools.

The 25 engine files import CapabilitySpec or shared registration helpers; the inspected declarations do not reference BaseModel, Pydantic input/output models or model_json_schema.

Therefore the accurate coverage statement is:
- capability-level Pydantic input model references in audited declarations: 0/58;
- capability-level Pydantic output model references in audited declarations: 0/58;
- shared-tool Pydantic model references: 0/3;
- API transport BaseModels: present, but outside capability-level coverage.

This is a source audit count, not an assertion that there are no Pydantic models in other unrelated repository areas.

## 8. D-01 proposed contract model

The owner recommendation in Documents 238/266 is to use Pydantic v2 models as the canonical input/output contract source, referenced from CapabilitySpec.

A candidate declaration extension for owner review:

- input_model_ref: code-owned model reference;
- output_model_ref: code-owned model reference;
- contract_version: independent of engine implementation version;
- optional policy refs for assurance/resource/verification, governed by D-09/D-11 rather than embedded ad hoc.

The same model-reference concept should be available for EngineCapability global tools. Avoid maintaining two independent schema systems for subject capabilities and global tools.

### 8.1 Input model requirements

Each input model should specify:
- strict type and coercion policy;
- required vs optional fields;
- nullable vs omitted semantics;
- explicit defaults and whether they are domain-safe;
- numeric finite/range constraints;
- units, coordinate/date conventions and allowed enums;
- text byte/character bounds;
- collection item type and cardinality;
- cross-field validation;
- forbidden extra fields unless explicitly allowed;
- stable error codes that do not leak raw payloads.

Strict mode and extra-field policy are separate decisions. Pydantic's default coercion can convert values such as numeric strings; strict mode is available at model/field/validation levels. Extra fields should be explicitly configured, not left to defaults. A strict model must still have custom semantic validators for units, physical constraints and domain invariants.

### 8.2 Output model requirements

Each output model should specify:
- success/failure discriminated result shape;
- required result fields and exact types;
- finite-number and unit constraints;
- stable status/error code;
- assumptions and limitations;
- warnings and review state;
- provenance/oracle receipt references where applicable;
- no self-asserted "verified" status without a trusted verification receipt.

A typed output model proves structural conformance only. It does not prove the result is scientifically or factually correct.

### 8.3 JSON Schema projection

Pydantic v2 can generate JSON Schema Draft 2020-12 from BaseModel.model_json_schema and TypeAdapter.json_schema. It supports separate validation and serialization modes. This is suitable for a schema projection pipeline, provided:
- the Pydantic version is pinned;
- schema mode is explicitly selected;
- $schema/dialect is explicit;
- $defs/$ref output is deterministic and canonicalized separately;
- OpenAPI conversion is tested against the chosen OAS version;
- unsupported domain constraints remain enforced in runtime validators.

Pydantic-generated schema is not a substitute for an independent domain oracle.

## 9. Versioning and compatibility proposal

Keep these versions separate:
- subject_engine_version;
- capability_implementation_version (current CapabilitySpec.version);
- input_schema_version;
- output_schema_version;
- contract_version;
- policy_version;
- oracle/reference version.

A schema change is not automatically a handler version change; a handler change is not automatically a breaking schema change.

Compatibility policy to evaluate:
- additive optional field with safe default: minor contract version only if behavior is stable and default is explicit;
- new required field: breaking major contract version;
- changed unit, sign, statistical convention, nullability or output meaning: breaking major contract version;
- output field removal/rename/type change: breaking major contract version;
- stricter rejection of previously accepted inputs: review as behavior-breaking even if schema looks narrower.

Do not infer compatibility from field-name overlap alone.

## 10. Schema coverage and acceptance matrix

| Gate | Acceptance |
|---|---|
| S01 Declaration completeness | 58/58 subject declarations and 3/3 shared tools have one unique identity |
| S02 Input reference coverage | 58/58 subject capabilities and 3/3 shared tools reference an approved input model |
| S03 Output reference coverage | 58/58 subject capabilities and 3/3 shared tools reference an approved output model |
| S04 Model validity | all referenced models compile and validate under pinned Pydantic v2 |
| S05 Strictness | unknown extra fields and unintended coercions are rejected |
| S06 Required/optional semantics | missing, null, omitted and defaulted values are tested separately |
| S07 Domain constraints | units, ranges, enums, cross-field rules and parser grammar are covered |
| S08 Output structure | success, failure, warnings, assumptions and limitations validate |
| S09 Schema projection | validation and serialization JSON Schema modes are generated and compared |
| S10 Dialect | explicit JSON Schema 2020-12 dialect and OAS projection compatibility |
| S11 Determinism | stable model ordering, refs and canonical report digest |
| S12 Backward compatibility | versioned old/new payload compatibility and migration evidence |
| S13 Runtime enforcement | orchestrator validates input before handler and output after handler |
| S14 Independent correctness | oracle tests remain separate from schema validation tests |
| S15 Resource policy | timeout/resource/assurance fields are resolved through D-09/D-11 |
| S16 No eager scientific imports | model/catalogue import does not load RDKit, Cantera, SciPy or other heavy adapters |

## 11. No-new-dependency assessment

Pydantic is already listed in requirements.txt as pydantic>=2.9.0 and FastAPI depends on Pydantic. The proposed contract-model direction does not require adding another schema library for the first version.

However:
- requirements.txt does not pin an exact Pydantic build;
- no lock or resolved environment receipt was reviewed in this batch;
- the final Pydantic minor version must be selected against FastAPI/OpenAPI compatibility;
- JSON Schema validation tooling, if added, is a separate dependency decision and must not be added automatically.

Do not upgrade or pin dependencies as part of this research.

## 12. Owner decisions and dependencies

- D-01: remains PENDING. Confirm Pydantic v2 input/output models as canonical contract source or record an alternative.
- D-05: JSON Schema/OpenAPI dialect and projection policy remains PENDING.
- D-06: JCS canonical digest remains PENDING.
- D-09: routeability/assurance disposition remains PENDING.
- D-10: validator generation and parity remains PENDING.
- D-11: measured runtime admission/resource policy remains PENDING.
- D-14: separate implementation approval remains mandatory.

For raw PR0-CCM, only source-declared fields and explicit absence of models may be reported. Do not create schema classes or mark capabilities typed while D-01 remains pending.

## 13. Findings

- SCH001 — CAPABILITY_SPEC_HAS_NO_TYPED_INPUT_MODEL.
- SCH002 — CAPABILITY_SPEC_HAS_NO_TYPED_OUTPUT_MODEL.
- SCH003 — REQUIRED_FIELDS_ONLY_CANNOT_EXPRESS_OPTIONAL_FIELDS.
- SCH004 — ENGINE_CAPABILITY_FIELDS_ARE_NAMES_ONLY.
- SCH005 — EXECUTION_BOUNDARIES_ONLY_CHECK_REQUIRED_KEYS.
- SCH006 — EXTRA_INPUT_FIELDS_NOT_CENTRALLY_REJECTED.
- SCH007 — HANDLER_VALIDATION_IS_DISTRIBUTED.
- SCH008 — OUTPUT_SHAPE_VALIDATION_IS_SHALLOW_AT_REGISTRY_BOUNDARY.
- SCH009 — CATALOG_SCHEMA_FIELDS_EXPLICITLY_NOT_DECLARED.
- SCH010 — API_PYDANTIC_MODELS_ARE_TRANSPORT_NOT_CAPABILITY_CONTRACTS.
- SCH011 — NO_MODEL_REFERENCE_IN_58_AUDITED_DECLARATIONS.
- SCH012 — NO_MODEL_REFERENCE_IN_3_SHARED_TOOLS.
- SCH013 — Pydantic dependency is lower-bounded, not exactly pinned.
- SCH014 — Schema and implementation version dimensions are not separated.
- SCH015 — Catalogue digest is not JCS.
- SCH016 — D-01/D-05/D-06 owner decisions remain pending.

## 14. References

1. Pydantic JSON Schema generation: BaseModel.model_json_schema and TypeAdapter.json_schema; Draft 2020-12 support and validation/serialization modes: https://pydantic.dev/docs/validation/latest/concepts/json_schema/
2. Pydantic strict mode and coercion behavior: https://pydantic.dev/docs/validation/2.11/concepts/strict_mode/
3. Pydantic schema generation API and mode parameter: https://pydantic.dev/docs/validation/latest/api/pydantic/json_schema/
4. JSON Schema specification: https://json-schema.org/specification
5. OpenAPI 3.1.2: https://spec.openapis.org/oas/v3.1.2.html
6. Document 207 — 58 capability routing/schema/assurance register.

## 15. Current status and next batch

D-01 remains PENDING. No Pydantic models, schemas, source edits, tests, dependency changes, migrations, PRs, merges or deployments were made. The 58-capability inventory remains IN_RESEARCH / DRAFT and no capability is declared production-ready.

**Next Batch 380 — D-01 Input/Output Schema Design Patterns and Domain-Specific Validation Boundaries.**

- Compare Pydantic model patterns for numeric, text, array, scientific, statistical, date, financial, legal and structured-list capabilities.
- Separate structural model constraints from semantic/domain validators and independent oracle checks.
- Define safe field typing, optional/default/null semantics, units, bounded collections, discriminated outputs and stable error envelopes.
- Build a model coverage blueprint for all 58 declarations plus three shared tools without generating model code.
- Keep D-01 PENDING; documentation-only.
