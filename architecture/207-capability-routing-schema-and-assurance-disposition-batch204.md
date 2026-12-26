# Capability-by-Capability Routing, Schema and Assurance Disposition

**Document ID:** MINDLOOM-ARCH-DISPOSITION-207  
**Research batch:** 204  
**Status:** IN_RESEARCH / DRAFT — proposed policy, not owner-approved  
**Source baseline:** main HEAD 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Inventory source:** 25 engine modules, 58 declarations, 55 direct test cases; exact inventory in Document 206.

## 1. Purpose and governing rule

This document classifies all 58 declared capabilities by input shape, safe routing mode, domain constraints, verification and release gates. It does not convert a declaration into a production-ready feature. The current engine source exposes required field names, descriptions and handler functions, but does not yet expose complete typed input/output JSON Schemas for all capabilities.

**Evidence distinction:** field names below are source-declared required fields. Types, units, ranges, array bounds and routing modes are a proposed contract profile derived from handler intent and domain semantics; they must be verified against the full handler implementation and boundary tests before becoming executable schemas. Where the code accepts multiple forms or defaults, preserve that exact behavior only after it is specified. Never infer missing learner values.

Routing dispositions:
- **PROMPT_EXPLICIT_ONLY:** LLM may extract literal values already stated in the user's request; every required field must be traceable to source text; otherwise ask clarification.
- **STRUCTURED_INPUT_ONLY:** require schema-driven structured payload for nested, high-dimensional, domain-coded or long data; LLM may explain the fields but must not synthesize data.
- **PROMPT_OR_STRUCTURED:** simple, low-ambiguity text or scalar values may be extracted from a prompt, but must pass server-side typed validation.
- **BLOCKED_PENDING_EVIDENCE:** no execution until dependency, resource, semantic or policy gate is proven.
- No capability is automatically LLM-selectable solely because it exists in a manifest.

Assurance levels:
- **A0:** deterministic structure/algorithm result; independently test against exact mathematical fixtures and boundary properties.
- **A1:** independent implementation/library oracle or metamorphic verification with recorded versions/tolerances.
- **A2:** authoritative external reference plus qualified review for contextual claims; calculator output alone cannot establish real-world truth.
- **A3:** high-impact/regulated use; no advice or decision support without separate approved governance. Current architecture should block such use.

## 2. Per-capability disposition — all 58

### 2.1 Astronomy (1)

| Capability | Source-required fields | Proposed typed constraints / units | Route | Assurance and verification | Release caveat |
|---|---|---|---|---|---|
| kepler_orbital_period | semi_major_axis_au, central_mass_solar | finite positive numbers; AU and solar masses; explicit two-body/point-mass assumption | PROMPT_EXPLICIT_ONLY | A1; compare against independent Kepler/SI calculation, dimensional analysis and extreme-value tests | No ephemeris, perturbation, multi-body or real-object factual claim; state idealized assumptions |

### 2.2 Bangla (1)

| Capability | Source-required fields | Proposed typed constraints / units | Route | Assurance and verification | Release caveat |
|---|---|---|---|---|---|
| text_profile | text | Unicode string, non-empty, source currently caps at 20,000 characters | PROMPT_OR_STRUCTURED | A0; fixtures for Bengali combining marks, punctuation, numerals, mixed script and whitespace | Word/sentence counts are heuristic; do not claim linguistic quality, grammar correctness or dialect recognition |

### 2.3 Biology (1)

| Capability | Source-required fields | Proposed typed constraints / units | Route | Assurance and verification | Release caveat |
|---|---|---|---|---|---|
| dna_sequence_analysis | sequence | bounded string; explicit DNA alphabet and normalization policy; clarify whether U→T conversion is allowed | STRUCTURED_INPUT_ONLY | A1; independent sequence statistics and known reference fixtures | Sequence statistics do not identify organism, diagnose disease or establish biological function; never infer missing sequence |

### 2.4 Chemistry (3)

| Capability | Source-required fields | Proposed typed constraints / units | Route | Assurance and verification | Release caveat |
|---|---|---|---|---|---|
| molecule_analysis | smiles | bounded SMILES string; explicit parser/version, stereochemistry, salts and sanitization policy | STRUCTURED_INPUT_ONLY | A1; RDKit version pinned, compare formula/descriptors with independent curated fixtures | RDKit is optional/lazy; runtime readiness must be proven. Source currently stringifies smiles before parsing; schema should reject non-string payloads rather than rely on coercion |
| reaction_balance | reactants, products | reactants and products are separate nonempty string arrays; combined species count ≤24; formula length ≤120, group nesting ≤32, atom multiplier 1..100000; current parser balances atoms but no explicit charge handling | STRUCTURED_INPUT_ONLY | A1; independent atom conservation oracle and randomized balanced/unbalanced fixtures; charge conservation is not currently represented in formula parser | Do not infer species, phase, reaction mechanism or conditions; balancing does not establish chemical feasibility |
| chemical_equilibrium | temperature_k, pressure_atm, composition | finite T>0 K, P>0 atm; composition is currently a string parsed by Cantera (e.g. species-composition grammar); allowlisted mechanism defaults to gri30.yaml and may be h2o2.yaml or air.yaml | STRUCTURED_INPUT_ONLY + BLOCKED_PENDING_EVIDENCE | A1; compare against pinned Cantera mechanism/reference cases; convergence and conservation checks | Mechanism, thermodynamic database, units, basis and convergence must be explicit; block until Cantera/runtime/resource profile is measured |

### 2.5 Economics (2)

| Capability | Source-required fields | Proposed typed constraints / units | Route | Assurance and verification | Release caveat |
|---|---|---|---|---|---|
| market_equilibrium | demand_intercept, demand_slope, supply_intercept, supply_slope | finite numeric coefficients; units and demand/supply sign convention; denominator nonzero | PROMPT_EXPLICIT_ONLY | A1; independent algebraic solution, nonnegative quantity checks and boundary cases | Linear model assumptions; reject unsupported curve or market claims |
| price_elasticity | quantity_initial, quantity_final, price_initial, price_final | finite positive prices/quantities; period labels and units; midpoint formula fixed | PROMPT_EXPLICIT_ONLY | A1; independent recomputation and sign/zero-change tests | State formula and sign convention; not a causal demand estimate |

### 2.6 Electronics (1)

| Capability | Source-required fields | Proposed typed constraints / units | Route | Assurance and verification | Release caveat |
|---|---|---|---|---|---|
| ohms_law | at least two of voltage_v, current_a, resistance_ohm | finite numeric values; V, A, Ω; exactly two independent known values; R>0 | PROMPT_EXPLICIT_ONLY | A1; independent V=IR recomputation and dimensional checks | Reject contradictory three-value inputs or clarify; ideal DC resistor model only |

### 2.7 English (1)

| Capability | Source-required fields | Proposed typed constraints / units | Route | Assurance and verification | Release caveat |
|---|---|---|---|---|---|
| text_profile | text | Unicode string, non-empty, source cap 20,000 characters; optional spaCy model must be preinstalled and named by allowlist | PROMPT_OR_STRUCTURED | A0/A1; language-specific annotated corpus and deterministic tokenization fixtures | Token/sentence metrics are not grammar, reading level or writing-quality certification; never download NLP model at request time |

### 2.8 Geography (2)

| Capability | Source-required fields | Proposed typed constraints / units | Route | Assurance and verification | Release caveat |
|---|---|---|---|---|---|
| great_circle_distance | source and destination coordinates (exact names confirmed in handler) | lat1/lon1/lat2/lon2 finite; latitude [-90,90], longitude [-180,180], decimal degrees; current model is sphere radius 6,371,008.8 m, not WGS84 ellipsoidal geodesic | PROMPT_EXPLICIT_ONLY | A1; geodesic reference fixtures, antimeridian, poles, identical points | Distance on fixed sphere is not road/travel distance; require coordinate provenance |
| spherical_polygon_area | polygon coordinate sequence (exact name confirmed in handler) | coordinates is an ordered array of [latitude, longitude] pairs; 3..10,000 vertices; auto-closes if first != last; duplicate/adjacent and degenerate polygon checks; spherical area model | STRUCTURED_INPUT_ONLY | A1; independent spherical geometry reference and orientation/antimeridian fixtures | Reject malformed/self-intersecting polygons unless algorithm explicitly supports them; state area model |

### 2.9 ICT (3)

| Capability | Source-required fields | Proposed typed constraints / units | Route | Assurance and verification | Release caveat |
|---|---|---|---|---|---|
| base_conversion | value, source_base, target_base | string digit sequence; bases allowlist 2,8,10,16; max input length source 4,096 | PROMPT_EXPLICIT_ONLY | A1; Python integer oracle plus leading-zero, sign and invalid-digit fixtures | Preserve input notation and reject unsupported base; no arbitrary precision resource exhaustion |
| truth_table | operator | enum of explicitly supported Boolean operators; input variable count and truth-row cap | PROMPT_EXPLICIT_ONLY | A1; exhaustive truth-table oracle for every supported operator | Require explicit operand/variable semantics; cap exponential row count |
| boolean_expression_truth_table | expression | bounded expression grammar, variable count cap, parser AST allowlist; no eval/exec | PROMPT_EXPLICIT_ONLY | A1; independent truth evaluator, parser fuzzing and exhaustive small expressions | Treat expression as untrusted code-like input; reject calls, attributes, subscripts and unsupported AST nodes |

### 2.10 Mathematics (1)

| Capability | Source-required fields | Proposed typed constraints / units | Route | Assurance and verification | Release caveat |
|---|---|---|---|---|---|
| linear_equation | equation | bounded equation string; grammar, variable count and degree constraints explicit; no arbitrary eval | PROMPT_EXPLICIT_ONLY | A1; SymPy independent solve/substitution and unsatisfiable/identity/complex-root fixtures | Current one capability does not establish broader linear algebra/calculus/ODE coverage; show domain and assumptions |

### 2.11 Music (1)

| Capability | Source-required fields | Proposed typed constraints / units | Route | Assurance and verification | Release caveat |
|---|---|---|---|---|---|
| midi_pitch_frequency | midi_note, optional concert_a_hz | MIDI note integer with explicit accepted range; concert A finite positive Hz, default 440 Hz only if disclosed | PROMPT_EXPLICIT_ONLY | A1; independent equal-temperament formula and octave/reference tuning tests | Output is equal-temperament frequency, not instrument tuning or acoustic pitch detection |

### 2.12 Physics (3)

| Capability | Source-required fields | Proposed typed constraints / units | Route | Assurance and verification | Release caveat |
|---|---|---|---|---|---|
| projectile_motion | speed_m_s, angle_deg; optional gravity_m_s2, initial_height_m | finite SI values; speed≥0, angle [0,90] per current implementation, g>0, height≥0 | PROMPT_EXPLICIT_ONLY | A1; independent analytic equations, dimensional and zero-speed/vertical-launch tests | Ideal no-drag model; disclose assumptions and distinguish range/time/height definitions |
| linear_kinematics | source-required fields from handler; confirm exact field names before schema freeze | finite SI quantities; sign convention and exactly-known-variable rule | PROMPT_EXPLICIT_ONLY | A1; independent kinematics equations and dimensional consistency | Do not extrapolate outside constant-acceleration model |
| work_and_energy | source-required fields from handler; confirm exact field names before schema freeze | finite SI quantities; force/displacement/angle or energy fields according to exact handler contract | PROMPT_EXPLICIT_ONLY | A1; independent work-energy recomputation, sign and unit tests | State system boundary and assumptions; no inferred physical measurements |

### 2.13 Statistics (6)

| Capability | Source-required fields | Proposed typed constraints / units | Route | Assurance and verification | Release caveat |
|---|---|---|---|---|---|
| descriptive_statistics | values | numeric array; source helper accepts 1–100,000 values; reject booleans, NaN and infinity | STRUCTURED_INPUT_ONLY | A1; SciPy/NumPy independent oracle, empty/singleton/large and numerical-stability tests | Clarify sample vs population variance and quantile convention |
| frequency_table | values | current implementation accepts a finite numeric list (1..100,000); frequency values are sorted numerically | STRUCTURED_INPUT_ONLY | A1; Counter/pandas independent comparison | Do not silently coerce text/numeric categories or merge distinct representations |
| pearson_correlation | paired x/y arrays | equal-length numeric arrays; minimum sample size; finite values; constant-vector handling explicit | STRUCTURED_INPUT_ONLY | A1; SciPy oracle, perfect/zero/near-perfect and constant vector tests | Correlation is not causation; disclose n and p-value only if actually computed |
| probability_distribution | distribution parameters or sample values (exact handler schema must be confirmed) | explicit distribution enum, parameter schema and support; no implicit prior/distribution selection | STRUCTURED_INPUT_ONLY | A1; SciPy distribution functions and normalization/quantile fixtures | State whether theoretical distribution or empirical data is used |
| hypothesis_test | required manifest field is only test; handler branches dynamically require different fields for 12 allowlisted tests (one_sample_t, independent_t, paired_t, mann_whitney, wilcoxon, one_way_anova, kruskal_wallis, shapiro_wilk, chi_square_gof, chi_square_independence, fisher_exact, binomial_exact) | structured sample/statistic, null value, alternative, alpha and test assumptions; no automatic test selection | STRUCTURED_INPUT_ONLY | A1; SciPy oracle and reference p-values; type-I/type-II and tail-direction fixtures | No conclusion without assumptions, sample design and alpha; avoid overstated significance |
| one_sample_t_test | values (2..100,000 finite numbers), population_mean finite; alternative ∈ {two-sided, less, greater}, default two-sided; confidence_level in (0.5,1), default 0.95; not present in 55-case matrix | bounded finite numeric sample; hypothesized mean, tail and alpha enum/range | STRUCTURED_INPUT_ONLY | A1; SciPy one-sample t-test, df/statistic/p-value/CI cross-check | Missing direct test case; separate capability ID from hypothesis_test until alias policy decided |

### 2.14 Computer Science (1)

| Capability | Source-required fields | Proposed typed constraints / units | Route | Assurance and verification | Release caveat |
|---|---|---|---|---|---|
| python_static_analysis | code | source string; current limits are 100,000 characters, 20,000 AST nodes and 200 reported functions/classes; non-executing AST parser | STRUCTURED_INPUT_ONLY | A1; corpus with syntax/security/complexity fixtures and independent parser comparisons | Never execute user code; parsing itself needs resource bounds and process isolation for hostile large inputs |

### 2.15 Accounting & Finance (3)

| Capability | Source-required fields | Proposed typed constraints / units | Route | Assurance and verification | Release caveat |
|---|---|---|---|---|---|
| financial_ratios | current_assets, current_liabilities, total_liabilities, total_equity, revenue, cost_of_goods_sold, operating_income, net_income | finite monetary values; same currency, period and entity; current liabilities/equity/denominators validated | PROMPT_EXPLICIT_ONLY | A1; independently recompute each ratio; zero/negative denominator policy and financial statement fixtures | No investment recommendation; ratios are descriptive and accounting-policy dependent |
| straight_line_depreciation | asset_cost, salvage_value, useful_life_years | same currency; cost≥salvage≥0; useful life>0 years | PROMPT_EXPLICIT_ONLY | A1; hand-calculated schedules, zero residual and fractional-year boundaries | Assumes straight-line method and no impairment/tax conventions |
| cash_conversion_cycle | net_credit_sales, cost_of_goods_sold, average_receivables, average_inventory, average_payables | monetary values aligned to same period/currency; days denominator convention explicit; positive sales/COGS | PROMPT_EXPLICIT_ONLY | A1; independent day-count and ratio fixtures | Financial metrics are approximate; no company health/investment conclusion |

### 2.16 Arts & Design (3)

| Capability | Source-required fields | Proposed typed constraints / units | Route | Assurance and verification | Release caveat |
|---|---|---|---|---|---|
| color_contrast | foreground, background | foreground and background are #RRGGBB strings; parser uses 8-bit sRGB channels and WCAG relative luminance | PROMPT_OR_STRUCTURED | A1; independent WCAG relative luminance implementation; known black/white and boundary colors | For WCAG text AA use 4.5:1 normal text and 3:1 large text; do not conflate computed ratio with full accessibility audit |
| hsl_color_harmony | color | color is #RRGGBB string; current implementation parses hex and rotates HSL hue | PROMPT_OR_STRUCTURED | A1; independent color conversion and hue-rotation fixtures | Color harmony is a mathematical palette suggestion, not a subjective design quality score |
| palette_contrast_audit | foregrounds, background | foregrounds is a list of 1..50 #RRGGBB strings; background is one #RRGGBB string | STRUCTURED_INPUT_ONLY | A1; compare every foreground/background pair against independent WCAG implementation | Distinguish WCAG AA/AAA thresholds and text size; no blanket “accessible” certification |

### 2.17 Business & Management (4)

| Capability | Source-required fields | Proposed typed constraints / units | Route | Assurance and verification | Release caveat |
|---|---|---|---|---|---|
| break_even_analysis | fixed_cost, price_per_unit, variable_cost_per_unit | same currency/unit basis; fixed cost≥0; price>variable cost for finite break-even | PROMPT_EXPLICIT_ONLY | A1; independent contribution and ceiling-unit checks | Single-product constant-price model; no demand or capacity forecast |
| unit_economics | acquisition_spend, new_customers, monthly_revenue_per_customer, monthly_variable_cost_per_customer, monthly_customer_churn_rate | monetary values same currency; customer count integer>0; churn rate [0,1]; period monthly | PROMPT_EXPLICIT_ONLY | A1; independent CAC/contribution/LTV/payback recomputation and zero-churn boundary | LTV model depends strongly on churn/retention assumptions; disclose formula and avoid forecasts |
| discounted_cash_flow | initial_investment, cash_flows, discount_rate | initial investment monetary; cash flows bounded ordered array; rate finite and >-1; period timing/currency explicit | STRUCTURED_INPUT_ONLY | A1; NumPy-financial/independent NPV oracle and timing convention tests | NPV calculator only; not a valuation or investment recommendation |
| inventory_turnover | cost_of_goods_sold, opening_inventory, closing_inventory | same currency and period; inventories nonnegative; average inventory>0 | PROMPT_EXPLICIT_ONLY | A1; independent ratio and days-inventory calculation | Inventory valuation and period length must be disclosed |

### 2.18 Engineering (3)

| Capability | Source-required fields | Proposed typed constraints / units | Route | Assurance and verification | Release caveat |
|---|---|---|---|---|---|
| axial_member_analysis | axial_force_n, cross_section_area_mm2, length_mm, youngs_modulus_gpa, yield_strength_mpa | finite SI-compatible values; area/length/modulus/yield positive; sign convention and elastic range | PROMPT_EXPLICIT_ONLY | A1; independent mechanics calculation and unit-conversion fixtures | Educational ideal linear-elastic model only; not certified structural design or safety approval |
| simply_supported_beam_center_load | point_load_n, span_m, youngs_modulus_gpa, second_moment_mm4 | finite values; span/E/I positive; central point-load and support assumptions explicit | PROMPT_EXPLICIT_ONLY | A1; independent beam-theory formula and dimensional analysis | Ideal beam assumptions; no distributed load, shear, buckling, fatigue or code compliance |
| thermal_expansion | original_length_m, linear_expansion_per_c, temperature_change_c | finite values; length≥0; coefficient per °C; ΔT signed; material/temperature range | PROMPT_EXPLICIT_ONLY | A1; independent ΔL=αLΔT tests | One-dimensional linear approximation; phase changes/nonlinear properties excluded |

### 2.19 Health & Sports Science (2)

| Capability | Source-required fields | Proposed typed constraints / units | Route | Assurance and verification | Release caveat |
|---|---|---|---|---|---|
| session_training_load | sessions | bounded array of session objects with duration and session-RPE; units/minutes and scale range fixed | STRUCTURED_INPUT_ONLY | A1; independent session-RPE arithmetic and aggregation fixtures | Descriptive workload only; no injury prediction, diagnosis or individualized training prescription |
| weekly_training_load_summary | daily_loads | exactly seven bounded finite nonnegative daily values; week boundary/timezone semantics explicit | STRUCTURED_INPUT_ONLY | A1; independent sum/mean/monotony/strain fixtures including zero variance | Descriptive metrics only; do not label safe/unsafe or prescribe load changes |

### 2.20 History (2)

| Capability | Source-required fields | Proposed typed constraints / units | Route | Assurance and verification | Release caveat |
|---|---|---|---|---|---|
| chronology_audit | events | bounded array of objects with date, event label and source fields; date format/calendar and unknown dates explicit | STRUCTURED_INPUT_ONLY | A0 for sorting; A2 for historical claims only with authoritative sources | Current handler checks/sorts supplied data; it does not authenticate historical truth or source reliability |
| timeline_interval_analysis | start_date, end_date | ISO date/date-time; timezone required for instants; calendar day count vs inclusive count explicit | PROMPT_EXPLICIT_ONLY | A1; independent date arithmetic, leap-year and timezone boundary fixtures | No historical significance inference; state interval convention |

### 2.21 Law (2)

| Capability | Source-required fields | Proposed typed constraints / units | Route | Assurance and verification | Release caveat |
|---|---|---|---|---|---|
| legal_citation_completeness | jurisdiction, court, year, case_name | bounded strings and integer year; citation style/jurisdiction enum or controlled profile | STRUCTURED_INPUT_ONLY | A0 for field completeness; A2 for authority verification only via official case law source | Completeness is not validity, precedential status or legal advice; no jurisdiction guessing |
| irac_structure_check | issue, rule, application, conclusion | four bounded Unicode text sections; maximum total words/chars; no auto-filled missing legal reasoning | STRUCTURED_INPUT_ONLY | A0 for section presence/word counts; A2 for legal correctness via qualified review | Structure checker does not assess whether rule is current or application is legally sound |

### 2.22 Philosophy & Ethics (3)

| Capability | Source-required fields | Proposed typed constraints / units | Route | Assurance and verification | Release caveat |
|---|---|---|---|---|---|
| argument_structure | premises, conclusion, inferential_link | bounded premise array and text fields; preserve original text and premise order | STRUCTURED_INPUT_ONLY | A0 for structure; A2 for interpretation/argument quality with transparent rubric | Does not decide premise truth or moral correctness |
| propositional_truth_table | expression | bounded grammar; allowlisted operators/variables; maximum variable count to cap 2^n rows | PROMPT_EXPLICIT_ONLY | A1; independent truth-table oracle and exhaustive small-expression fixtures | No general programming expression or eval; unsupported syntax must fail closed |
| propositional_argument_validity | premises, conclusion | bounded arrays/expressions; same parser grammar and variable cap; explicit semantics | STRUCTURED_INPUT_ONLY | A1; exhaustive counterexample search for bounded propositions | Formal validity only under declared propositional semantics; not real-world soundness |

### 2.23 Political Science (3)

| Capability | Source-required fields | Proposed typed constraints / units | Route | Assurance and verification | Release caveat |
|---|---|---|---|---|---|
| dhondt_seat_allocation | parties, seats | bounded party list with unique IDs and nonnegative integer votes; seats positive integer; tie-break policy explicit | STRUCTURED_INPUT_ONLY | A1; independent divisor allocation oracle and tie fixtures | Pure hypothetical allocation; no claims about legal election rules unless jurisdiction is specified |
| largest_remainder_allocation | parties, seats | same structured party list; nonnegative votes; seats positive integer; remainder tie-break policy | STRUCTURED_INPUT_ONLY | A1; independent Hamilton quota oracle and conservation tests | State rounding and tie-breaking rules; method is not universally used by every jurisdiction |
| voter_turnout | eligible_voters, ballots_cast | nonnegative integers; ballots_cast≤eligible_voters; valid ballots separate optional field if supported | PROMPT_EXPLICIT_ONLY | A1; independent percentage arithmetic and zero-denominator tests | Descriptive arithmetic only; no voter behavior or legitimacy inference |

### 2.24 Psychology (3)

| Capability | Source-required fields | Proposed typed constraints / units | Route | Assurance and verification | Release caveat |
|---|---|---|---|---|---|
| likert_scale_score | items | bounded structured item/response array; scale min/max, reverse-key map, missing-value policy explicit | STRUCTURED_INPUT_ONLY | A1; independent scoring fixtures and reverse-key/missingness tests | Score calculation only; no diagnosis, trait inference or validated scale claim absent instrument provenance |
| cronbach_alpha | responses | bounded respondent×item numeric matrix; complete-case/missing policy; minimum respondents/items | STRUCTURED_INPUT_ONLY | A1; SciPy/pingouin independent comparison, degenerate variance fixtures | Alpha is not unidimensionality or validity proof; no psychometric certification |
| z_score_standardization | values | bounded finite numeric array; population vs sample SD fixed; zero-SD behavior explicit | STRUCTURED_INPUT_ONLY | A1; SciPy/NumPy oracle and translation/scaling invariance | Standardization does not identify outliers or diagnose a person |

### 2.25 Sociology & Anthropology (3)

| Capability | Source-required fields | Proposed typed constraints / units | Route | Assurance and verification | Release caveat |
|---|---|---|---|---|---|
| categorical_crosstab | records, row_field, column_field | bounded records array; allowlisted field keys; categorical values and missing policy explicit | STRUCTURED_INPUT_ONLY | A1; pandas crosstab oracle and sparse/missing category fixtures | Descriptive association only; no causal inference or sensitive group profiling |
| shannon_diversity | counts | bounded nonnegative finite count array; sum>0; category identity optional but order preserved | STRUCTURED_INPUT_ONLY | A1; independent entropy/effective-number calculation | Interpretation depends on sampling and category definition; not an ecological conclusion by itself |
| gini_coefficient | values | bounded nonnegative finite numeric array; sample/population convention and zero-sum behavior explicit | STRUCTURED_INPUT_ONLY | A1; independent sorted-sum formula and permutation/scale invariance tests | Descriptive inequality metric; no causal explanation or moral judgment |

## 3. Count and route disposition

Proposed initial classification (pending full handler/schema review):
- PROMPT_EXPLICIT_ONLY: 25 capabilities;
- PROMPT_OR_STRUCTURED: 4 capabilities;
- STRUCTURED_INPUT_ONLY: 29 capabilities;
- BLOCKED_PENDING_EVIDENCE overlay: chemical_equilibrium and any optional-dependency/resource path until target runtime proof.

The route categories are not mutually exclusive with dependency/resource blocks. A capability may be structurally eligible for a route but still runtime-blocked.

The LLM's role is limited to candidate extraction and intent classification. It must not:
- invent missing numeric values, units, datasets, coordinates, species, legal authorities or financial assumptions;
- silently apply defaults unless the contract exposes and labels that default;
- decide a missing-data imputation strategy;
- author schemas, capability IDs, handlers or validation rules;
- claim independent verification from a schema-valid response.

If prompt extraction fails a required-field or provenance check, ask the learner for missing information. Do not call the handler.

## 4. Cross-cutting schema requirements

Every capability's immutable JSON Schema must specify:
- `$schema` dialect and immutable `$id`;
- `type`, `required`, `properties`, and `additionalProperties: false` unless explicitly justified;
- finite numeric bounds (JSON Schema alone does not guarantee runtime finiteness or computational safety);
- `minLength`/`maxLength`, `minItems`/`maxItems`, nested item schemas and maximum object properties;
- units, coordinate reference system, time zone, period and measurement basis as explicit fields or fixed schema metadata;
- optional vs nullable distinction;
- enum and format semantics with server-side format assertion where required;
- canonical numeric serialization and explicit NaN/Infinity rejection;
- domain cross-field constraints implemented as semantic validators (JSON Schema shape checks alone are insufficient);
- versioned output schema with status, result, assumptions, warnings and provenance/verification receipt.

JSON Schema 2020-12 provides structural assertions such as type, required, minimum/maximum, string length, array item count and object-property constraints. It does not itself supply domain truth or all application resource limits. OWASP recommends both syntax and semantic validation, server-side enforcement, allowlisted types, and explicit bounds for strings, arrays and nested objects. See references below.

## 5. Capability output and assurance receipt

All 58 handlers should converge on a common envelope while preserving capability-specific result payloads:

```json
{
  "status": "ok | invalid_input | needs_review | blocked | failed",
  "capability_id": "canonical_id",
  "capability_version": "pinned_version",
  "result_schema_version": "1.0.0",
  "result": {},
  "assumptions": [],
  "warnings": [],
  "input_provenance": [],
  "verification": {
    "level": "A0 | A1 | A2 | A3",
    "method": "schema | deterministic_fixture | independent_oracle | authoritative_reference | qualified_review",
    "oracle": null,
    "oracle_version": null,
    "input_digest": "...",
    "output_digest": "...",
    "tolerance": null,
    "verified_at": null
  }
}
```

Do not emit a verification receipt as verified unless that verification method actually ran. Structural validation, handler success, source retrieval and independent correctness are separate signals. Do not claim A2/A3 for any of these calculators merely because a citation or model-generated explanation is present.

## 6. Dependency, runtime and resource gates

- Chemistry molecule_analysis: pin and test RDKit import + parser behavior in the actual deployment image; no lazy import success claim from local developer machine.
- Chemistry chemical_equilibrium: pin Cantera version/mechanism and measure CPU/RAM/latency for representative and worst-case composition inputs; until then blocked.
- English NLP: no runtime model downloads; allow only preinstalled, checksummed model IDs and cap text length.
- Mathematics symbolic solver: enforce expression length, AST/token complexity, symbol count, operation count and wall-clock/memory budget.
- Computer Science Python static analysis: no code execution; parser input length, nesting and AST-node caps. Python documentation warns that sufficiently complex AST inputs can exhaust interpreter stack and that even literal evaluation can consume excessive resources.
- Statistics arrays and social-science matrices: cap rows, columns, total cells and numeric magnitude before allocating; do not use JSON Schema array bounds as the only memory guard.
- All capabilities: admission control before loading optional libraries; request deadline, concurrency budget and cancellation must be enforceable in the actual execution boundary.

## 7. Mandatory independent verification by capability family

| Family | Minimum independent verification |
|---|---|
| Algebra, logic, base conversion | SymPy/Python integer or separate truth evaluator; exact equality where possible |
| Physics, astronomy, electronics, engineering | Independent formula implementation + dimensional analysis + SI/unit conversion + boundary/property tests |
| Statistics, psychology, sociology | SciPy/NumPy/pandas or another independent implementation; explicit ddof, tail, missingness and convention checks |
| Chemistry, biology | Pinned domain library plus curated authoritative/reference fixtures; conservation and domain invariants |
| Geography | Geodesic/spherical geometry reference; coordinate-system and antimeridian fixtures |
| Finance/economics/business | Independent spreadsheet/library calculation; currency, period, denominator, timing and assumption checks |
| Language/text | Annotated corpus and known-count fixtures; no generic accuracy claim from counts alone |
| History/law/politics | Calculator checks only structural arithmetic; claims of truth/authority require jurisdiction/date-aware primary sources and review |
| Arts/design | Independent color-science implementation and WCAG threshold fixtures; not subjective design-quality claims |
| Health/sports | Formula verification and provenance; no diagnosis, injury prediction or individualized prescription |

## 8. Test obligations

For each capability, build a test bundle:
1. schema valid/invalid cases;
2. required-field omission and wrong-type cases;
3. boundary, overflow, NaN/Infinity, bool-as-number and malformed nested object cases;
4. unit, period, timezone, coordinate or convention cases where relevant;
5. direct handler case;
6. integrated QuestionRouter → Planner → Orchestrator → Validator case;
7. independent oracle or reference case;
8. resource-limit/cancellation case;
9. output envelope and warning/assurance propagation case.

The existing 55 direct cases remain the baseline but cannot be relabeled as end-to-end. Add direct cases for molecule_analysis, chemical_equilibrium and one_sample_t_test. For every capability classified STRUCTURED_INPUT_ONLY, test the structured adapter/form schema independently of the LLM router.

## 9. Standards and research references

- JSON Schema 2020-12 Validation vocabulary defines structural validation assertions including numeric minimum/maximum, string min/max length, array min/max items and object required fields. It explicitly notes JSON numbers may have arbitrary precision; application-level numeric/resource bounds remain necessary. https://json-schema.org/draft/2020-12/json-schema-validation
- JSON Schema Core defines object-property evaluation including additionalProperties; the dialect must be pinned. https://json-schema.org/draft/2020-12/json-schema-core
- OWASP Input Validation Cheat Sheet recommends syntax + semantic validation, allowlisted types, per-field bounds, nested object/array validation, and safe parsing with size/depth limits. https://cheatsheetseries.owasp.org/cheatsheets/Input_Validation_Cheat_Sheet.html
- Python AST documentation warns that parsing highly complex source can hit interpreter stack limits; ast.literal_eval is not a general-purpose safe evaluator and can still cause memory/stack exhaustion or CPU denial of service. https://docs.python.org/3/library/ast.html
- WCAG 2.2 Success Criterion 1.4.3 specifies 4.5:1 for normal text and 3:1 for large text. https://www.w3.org/TR/WCAG22/

## 10. Decisions still requiring owner approval

1. Approve the route-disposition vocabulary and initial per-capability assignments.
2. Approve whether every structured-input capability gets a learner-facing form, or some remain internal-only until a form exists.
3. Approve the common output envelope and verification receipt.
4. Approve strict `additionalProperties: false` as default.
5. Approve A3 blocking for regulated/high-impact use.
6. Approve the initial dependency policy for RDKit, Cantera, spaCy and symbolic execution on the free-tier deployment target.

## 11. Status and next work

**Status remains IN_RESEARCH / DRAFT.** This document is a detailed proposed disposition, not final schemas and not owner approval. Some source signatures (notably selected Statistics, Physics and Geography handlers) still need a focused line-by-line extraction before the schema files can be frozen.

No source code, tests, dependencies, API, database, migrations, merge or deployment changed.

**Next:** Batch 205 — extract every handler's exact input/output semantics and numeric bounds, then build the end-to-end test harness specification and rollout/rollback matrix.


## Correction — complete effective manifest scope (Batch 206)

The 58 capability rows in this document are the 58 domain-specific declarations. Each subject engine also inherits `domain_query` and `knowledge_search`, so the effective subject-scoped inventory is 108, not 58. The router contains 25 `domain_query`, 22 `knowledge_search` and 22 domain-specific route entries (69 total); the validator's 19 bare-name entries do not represent a subject-qualified policy for all effective declarations. The complete identity and coverage correction is recorded in Document 209.
