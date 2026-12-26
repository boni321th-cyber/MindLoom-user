# Exact Handler Semantics, Integrated Test Harness and Safe Rollout Specification

**Document ID:** MINDLOOM-ARCH-HANDLER-208  
**Research batch:** 205  
**Status:** IN_RESEARCH / DRAFT — source semantics and test/rollout design only  
**Audited source baseline:** main HEAD 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Scope:** exact handler behavior where verified in source; missing schema semantics; 25-engine integrated test harness; rollout and rollback controls.

## 1. Executive finding

The Batch 204 route profiles are now supplemented by a line-by-line handler review of the key source files. This reveals several important differences between capability declarations and actual handler behavior:

1. Required fields in CapabilitySpec are not always the full runtime contract. Optional defaults, branch-specific fields and conditional requirements exist.
2. Some handlers currently coerce values to strings or accept dynamic fields; the future contract should be stricter and reject type coercion at the boundary.
3. Some domain algorithms use assumptions not represented as typed schema metadata (e.g. sphere radius, constant acceleration, population standard deviation).
4. Some calculations are bounded at the handler layer, but these bounds are not yet projected into capability_catalog JSON Schema.
5. A handler returning `ok: true` is not equivalent to independent verification or safe learner-facing exposure.
6. The current test matrix does not establish the full user-question-to-result path.

Do not freeze JSON Schemas until this exact behavior is either preserved intentionally or changed through an approved, separately tested compatibility migration.

## 2. Verified handler contracts and important caveats

### 2.1 Astronomy — kepler_orbital_period
- Required: `semi_major_axis_au`, `central_mass_solar`; both reject bool, convert to float, require finite positive values.
- Output: period in seconds, days and Julian years; model string says Newtonian two-body Kepler period.
- Formula uses fixed AU, solar mass, G and 365.25-day year constants.
- Schema: numeric, finite, exclusiveMinimum 0. Add explicit units and model assumption to output.
- Tests: SI recomputation, dimensional analysis, extreme overflow and values near zero.

### 2.2 Bangla — text_profile
- Required: `text`; nonempty string, maximum 20,000 characters.
- Tokenization counts Bengali Unicode block sequences, sentences split on danda/question/exclamation punctuation, unique words by exact token equality.
- It does not infer morphology.
- Tests: Bengali combining marks, punctuation variants, zero-width characters, mixed Bangla/Latin, whitespace-only and 20,000/20,001 boundaries.
- Do not market this as grammar, comprehension or dialect evaluation.

### 2.3 Biology — dna_sequence_analysis
- Required: `sequence`; string only; uppercase and whitespace removal; converts U to T; maximum 2,000,000 characters; alphabet A/C/G/T/N.
- Output counts bases, known/ambiguous bases, GC% over known bases (null if all N), complement, reverse complement and RNA transcript.
- Tests: empty/all-N, lowercase, embedded whitespace, U normalization, invalid symbols, 2M boundary, reverse-complement involution.
- Large 2M input needs request-level byte and CPU budget; schema maxLength alone is not enough.

### 2.4 Chemistry
**molecule_analysis**
- Required `smiles`; current handler stringifies the supplied value, strips it and caps at 10,000 characters; RDKit parses and returns canonical SMILES, formula, molar mass, atom and bond counts.
- ImportError is converted to rdkit_unavailable. Other runtime exceptions are converted to rdkit_runtime_error.
- Future API should require a string (do not retain arbitrary type coercion), pin RDKit and reject unapproved parser options.

**reaction_balance**
- Required `reactants`, `products`; both must be nonempty lists/tuples; combined species count ≤24.
- ChemPy is preferred. If ChemPy import fails, an internal formula parser + SymPy nullspace implementation is used.
- Formula length ≤120; nested group depth ≤32; atom multipliers 1..100,000; formula parser supports parentheses and square-bracket groups and element-like tokens.
- Duplicate/empty formulas rejected. Internal balancing checks atom composition only; it does not model charge, oxidation state, phase, reaction feasibility or conditions.
- The ChemPy and internal paths may have different output/error shapes. Add adapter normalization and oracle comparisons before treating them as interchangeable.

**chemical_equilibrium**
- Required: `temperature_k`, `pressure_atm`, `composition`; bool rejected for T/P; T/P finite and positive; composition is currently stringified.
- Mechanism is allowlisted to `gri30.yaml`, `h2o2.yaml`, `air.yaml`, defaulting to `gri30.yaml`.
- Converts atm to Pa, sets TPX and calls Cantera `equilibrate("TP")`; output includes temperature, pressure and nontrivial species mole fractions.
- Current code does not expose a max iteration/time policy or prove worst-case resource usage. Runtime gate remains BLOCKED until target image, mechanism versions, resource limits and convergence failure handling are measured.

### 2.5 Economics
**market_equilibrium**
- Four required finite non-bool numeric fields; demand slope >0, supply slope ≥0.
- Model: Qd=a-bP; Qs=c+dP. Rejects negative equilibrium price/quantity and invalid derived surplus values.
- Output includes price, quantity, consumer/producer surplus, choke price and model.
- Test denominator, zero supply slope, negative intercepts and no nonnegative equilibrium.

**price_elasticity**
- Four required finite positive numeric values; initial and final prices must differ.
- Uses midpoint/arc elasticity. Output classification is elastic/inelastic/unit_elastic by absolute value.
- Tests equal price rejection, symmetric midpoint behavior and sign convention.

### 2.6 Electronics — ohms_law
- Exactly two of voltage_v/current_a/resistance_ohm must be supplied; null/absent treated as unknown; bool rejected; values finite; resistance must be positive.
- If deriving resistance, current cannot be zero and derived resistance must be positive.
- Tests all three missing-variable branches, contradictory three-field input, zero current, negative resistance and extreme finite values.

### 2.7 English — text_profile
- Required nonempty text, maximum 20,000 characters.
- Standard-library word regex and sentence splitting always run.
- Optional `spacy_model` (≤80 chars) is passed to `spacy.load(model_name)` when supplied; ImportError/OSError/ValueError falls back to lexical profile.
- **Security/architecture finding:** the model name currently originates in request payload and is passed to a model loader. Future API must replace learner-controlled model/path selection with a server-owned allowlist of preinstalled model IDs; never accept arbitrary local paths or download models during a request.
- Output changes shape depending on whether a model loads (entities/token_count vs average words/unique words). Normalize output schema and expose NLP status explicitly.
- Tests must cover model absent, invalid ID, path-like values, no implicit download and identical stable lexical metrics.

### 2.8 Geography
**great_circle_distance**
- Required: lat1, lon1, lat2, lon2; bool rejected; finite numeric; latitude [-90,90], longitude [-180,180].
- Haversine with fixed spherical mean Earth radius 6,371,008.8 m; outputs meters, km and initial bearing (null for coincident points).
- This is not an ellipsoidal WGS84 geodesic or road distance.

**spherical_polygon_area**
- Required `coordinates`: array/list/tuple with 3..10,000 points; each point exactly [latitude, longitude]; coordinates validated as above.
- Auto-closes ring if first and last differ; rejects fewer than three distinct vertices, adjacent duplicate points and degenerate area.
- Uses a spherical area formula; does not explicitly detect self-intersections, holes, ring winding ambiguity or geodesic ellipsoid behavior.
- Add adversarial geometry fixtures and either explicitly reject unsupported topology or specify semantics.

### 2.9 ICT
**base_conversion**
- Required value/source_base/target_base. Bases restricted to 2,8,10,16; value text length 1..4,096 and digit grammar must match source base; current parser does not accept signs or separators.
- Output decimal integer and target-base string.

**truth_table**
- Required operator; allowlist AND, OR, NOT, XOR, NAND, NOR, XNOR; output is fixed two-variable truth table for binary ops and one-variable table for NOT.
- The current required_fields metadata lists only operator; operand labels A/B are fixed by implementation.

**boolean_expression_truth_table**
- Required expression string, length 1..160; translates AND/OR/XOR/NOT tokens; allows a limited Python AST node set; ≤128 AST nodes; 1..8 single-letter variables; outputs 2^n rows.
- Must retain AST allowlist, node cap and variable cap. Never use eval/exec. Add parser fuzzing and row-budget tests.

### 2.10 Mathematics — linear_equation
- Required equation string, then SymbolicMathExecutor normalizes operators and parses a restricted arithmetic AST.
- Current solver limits equation length 160, degree ≤4, numeric literal absolute value ≤10^9; only variable x; returns real roots and substitution verification.
- Despite the ID `linear_equation`, actual scope includes single-variable polynomial equations up to degree four. Rename only with a compatibility alias and owner approval; do not silently change public ID.
- Tests: degree 1–4, no real roots, repeated roots, identity/contradiction, malformed AST, exponent limits and numeric overflow.

### 2.11 Music — midi_pitch_frequency
- Required integer-like MIDI note 0..127; bool rejected; optional positive finite concert_a_hz defaults to 440.
- Uses equal temperament; output note name and frequency.
- Tests all boundary notes, tuning reference, octave ratio and noninteger/bool rejection.

### 2.12 Physics
**projectile_motion**
- Required speed_m_s, angle_deg; optional gravity_m_s2 defaults 9.80665 and initial_height_m defaults 0.
- Finite non-bool values; speed≥0, angle [0,90], gravity>0, height≥0. Assumes no air resistance and flat landing surface.
- Output flight time, horizontal range, max height and velocity components.

**linear_kinematics**
- Required initial_velocity_m_s, acceleration_m_s2, time_s; finite non-bool values; time≥0.
- Constant one-dimensional acceleration. At t=0 average velocity is null.

**work_and_energy**
- Required force_n, displacement_m, mass_kg, speed_m_s; optional angle_deg defaults 0.
- Finite non-bool values; displacement≥0, mass>0, speed≥0; force and angle may be signed; work is F·s·cosθ; kinetic energy translational/non-relativistic.
- Tests must verify units, signs, t=0 and default semantics.

### 2.13 Statistics
**shared numeric list helper**
- Accepts list/tuple; default size 1..100,000; bool rejected; values cast to float and must be finite.

**descriptive_statistics**
- Required values; outputs mean, median, multimode, min/max/range, linearly interpolated quartiles at (n-1)*p, population and sample variance/SD. For n=1 sample variance/SD are null.
- Independent oracle must match quartile convention and ddof.

**frequency_table**
- Required values; uses numeric list helper; counts sorted numeric values, outputs relative frequencies. This is not a general categorical frequency table.

**pearson_correlation**
- Required x,y; each finite numeric list with min 2, max 100,000; equal length; rejects constant x or y.
- Computes Pearson r and population covariance; does not compute p-value. Tests compare SciPy and edge conditions.

**one_sample_t_test**
- Required values (2..100,000) and population_mean; optional alternative defaults two-sided; optional confidence_level defaults 0.95 and must be in (0.5,1).
- Calls SciPy ttest_1samp, returns t, df, p, CI and Cohen's d (null for zero SD).
- Current code uses SciPy, so SciPy version must be present in output receipt and pinned in deployment.

**probability_distribution**
- Required distribution, parameters, operation. Allowlisted distributions: bernoulli, binom, geom, poisson, hypergeom, nbinom, uniform, norm, expon, gamma, beta, lognorm, weibull_min, chi2, t, f.
- Operations: pdf, pmf, logpdf, logpmf, cdf, sf, ppf, isf, stats, interval; default operation in handler is cdf but CapabilitySpec currently lists operation as required.
- Parameter schema varies by distribution; only allowed parameters are that distribution's required parameters plus loc/scale. Input x or q depends on operation; array length 1..10,000. Confidence level for interval 0..1 exclusive.
- This requires discriminated-union schemas, not one generic free-form parameters object.

**hypothesis_test**
- CapabilitySpec required field only test; 12 test variants dynamically require different arrays/objects: one_sample_t, independent_t, paired_t, mann_whitney, wilcoxon, one_way_anova, kruskal_wallis, shapiro_wilk, chi_square_gof, chi_square_independence, fisher_exact, binomial_exact.
- Shared alternatives two-sided/less/greater only for selected tests; some variants require equal-length paired samples, groups 2..100, Shapiro values 3..5,000, contingency dimensions and integer counts, binomial trial/success bounds.
- Confidence interval optional for t-tests; default 0.95.
- Contract should use one schema per test variant with discriminated `test`, not an unbounded object.
- The current one_sample_t_test is also separately declared. Do not assume it and hypothesis_test are aliases; test parity and define canonical ownership.

### 2.14 Computer Science — python_static_analysis
- Required code string; current analyzer limits source to 100,000 characters, AST nodes to 20,000, reported functions/classes to 200.
- Parses Python AST; does not import or execute submitted code; flags selected dangerous API patterns as review hints.
- Python AST parsing can still exhaust stack/resources for sufficiently complex input. Keep process/resource boundary and parser budgets even though code execution is absent.
- Test source encoding, huge nesting, deep AST, malformed syntax, alias/indirect calls, false positives and no execution side effects.

## 3. Shared 31 capability handlers: exact source constraints

The eleven engine classes call one shared registration function. Each gets the following source-defined required fields and version 1.0.0. Shared helper `_number` rejects bool/non-numeric/non-finite values and supports min/max bounds; `_text` requires nonempty text and defaults to 240 chars.

| Subject / capability | Exact required fields | Verified handler bounds / semantics |
|---|---|---|
| Accounting / financial_ratios | current_assets, current_liabilities, total_liabilities, total_equity, revenue, cost_of_goods_sold, operating_income, net_income | First six ≥0; current_liabilities, total_equity, revenue >0; COGS≤revenue; operating/net income signed; returns current ratio, debt/equity, gross/operating/net margin |
| Accounting / straight_line_depreciation | asset_cost, salvage_value, useful_life_years | Cost/salvage ≥0; life>0; salvage≤cost; straight-line only |
| Accounting / cash_conversion_cycle | net_credit_sales, cost_of_goods_sold, average_receivables, average_inventory, average_payables | period_days optional 1..366 default 365; net credit sales and COGS >0; balances ≥0; computes DSO+DIO−DPO |
| Arts / color_contrast | foreground, background | Both #RRGGBB hex strings; computes sRGB relative luminance and WCAG contrast thresholds |
| Arts / hsl_color_harmony | color | #RRGGBB; HSL hue rotations for complementary/analogous/triadic palette |
| Arts / palette_contrast_audit | foregrounds, background | foregrounds list 1..50; each color #RRGGBB; reports contrast per foreground |
| Business / break_even_analysis | fixed_cost, price_per_unit, variable_cost_per_unit | fixed≥0; price>0 and price>variable; one product, constant price and variable cost |
| Business / unit_economics | acquisition_spend, new_customers, monthly_revenue_per_customer, monthly_variable_cost_per_customer, monthly_customer_churn_rate | spend/revenue/variable cost≥0; customers>0; churn 0..1; contribution>0; zero churn returns unbounded/null LTV |
| Business / discounted_cash_flow | initial_investment, cash_flows, discount_rate | initial≥0; cash_flows list 1..200 signed finite values; discount rate 0..5; end-of-period cash flows; NPV |
| Business / inventory_turnover | cost_of_goods_sold, opening_inventory, closing_inventory | all≥0; period_days optional 1..366 default 365; average inventory>0 |
| Engineering / axial_member_analysis | axial_force_n, cross_section_area_mm2, length_mm, youngs_modulus_gpa, yield_strength_mpa | force signed; area/E/yield >0; length≥0; linear-elastic ideal axial model |
| Engineering / simply_supported_beam_center_load | point_load_n, span_m, youngs_modulus_gpa, second_moment_mm4 | load≥0; span/E/I>0; central point load; linear-elastic small-deflection |
| Engineering / thermal_expansion | original_length_m, linear_expansion_per_c, temperature_change_c | length≥0; coefficient≥0; signed ΔT; rejects negative predicted final length |
| Health / session_training_load | sessions | list 1..500; each object duration_minutes (0,1440] and session_rpe [0,10]; product in arbitrary units |
| Health / weekly_training_load_summary | daily_loads | exactly seven finite nonnegative values; monotony uses population SD; zero SD undefined |
| History / chronology_audit | events | list 1..500; each label nonempty≤240, ISO date≤10 chars, source nonempty≤500; sorts dates and flags duplicates; does not verify source truth |
| History / timeline_interval_analysis | start_date, end_date | ISO YYYY-MM-DD; end≥start; outputs elapsed and inclusive days |
| Law / legal_citation_completeness | jurisdiction, court, year, case_name | each nonempty≤240; year pattern 1500–2199; at least one reporter/neutral_citation/docket_number required; completeness only |
| Law / irac_structure_check | issue, rule, application, conclusion | each nonempty≤5,000; outputs section word counts; no legal correctness check |
| Philosophy / argument_structure | premises, conclusion, inferential_link | premises list 1..50, each and conclusion/link nonempty≤2,000; structure only |
| Philosophy / propositional_truth_table | expression | parser grammar; expression ≤500; 1..8 variables; evaluates finite truth table |
| Philosophy / propositional_argument_validity | premises, conclusion | premises 1..10; each and conclusion ≤500; 1..8 variables; truth-functional counterexample search |
| Politics / dhondt_seat_allocation | parties, seats | parties 1..100; seats integer 1..10,000; unique names≤120; votes nonnegative integers; all-zero rejected; exact quotient compare; input order wins ties |
| Politics / largest_remainder_allocation | parties, seats | structured party list; exact seat conservation; tie-breaking/output order must be recorded from handler; no jurisdiction rules |
| Politics / voter_turnout | eligible_voters, ballots_cast | nonnegative integer counts; optional invalid_ballots default 0; rejects inconsistent counts; zero eligible denominator rejected |
| Psychology / likert_scale_score | items | items 1..200; scale integer min<max, span≤20, default 1..5; label≤160; response integer or null; reverse boolean; missing skipped |
| Psychology / cronbach_alpha | responses | matrix rows 2..10,000; columns 2..200; rectangular; finite numeric; sample variance; total-score variance must be positive |
| Psychology / z_score_standardization | values | values 2..10,000; finite; population SD; rejects zero SD |
| Sociology / categorical_crosstab | records, row_field, column_field | records 1..10,000; fields distinct≤80; categories nonempty≤120; descriptive row counts and percentages |
| Sociology / shannon_diversity | counts | object 1..1,000 categories; labels≤120; nonnegative integer counts; positive total; entropy in nats |
| Sociology / gini_coefficient | values | values 2..100,000; finite nonnegative; positive total; sorted-value finite-population Gini |
 
**Verification note:** the above are current source-level rules, not yet centralized JSON Schemas. They must be locked by tests before contract generation. Any field omitted from a table's required fields must be explicitly marked optional/defaulted only when handler source proves it.

## 4. Exact contract gaps discovered

1. **CapabilitySpec required_fields is not a complete schema.** It does not express type, optional fields, defaults, nested arrays, bounds, units, cross-field constraints or output shape.
2. **Dynamic variants exist.** Statistics hypothesis_test and probability_distribution require per-variant schemas.
3. **Conditional input exists.** Ohm's law needs exactly two of three values; work/energy has optional angle; Chemistry mechanism has allowlisted default; several date/count/period options are optional.
4. **Output shape varies.** English text_profile returns different keys depending on spaCy path; Chemistry reaction_balance may return ChemPy or fallback results; error shapes are inconsistent.
5. **Coercion can hide wrong types.** Several handlers use str()/float() conversion. The API schema should reject booleans, strings-as-numbers and arbitrary objects before handler invocation.
6. **Resource limits differ.** 2M DNA characters, 100k code chars, 100k numeric arrays, 10k polygon vertices, 10k records, and 2^8 Boolean truth rows have different CPU/memory behavior. A single generic cap is inappropriate.
7. **Some algorithms lack topology/assumption handling.** Polygon self-intersections/holes, chemical charge balance, engineering design codes, financial period/currency alignment and statistical sampling assumptions require explicit limitations.
8. **Runtime policy is not enforceable in catalogue today.** The catalogue states timeout not enforced and resource unmeasured. A schema alone cannot solve that.
9. **Router and validator policy remain duplicated.** The router list and validator allowlist are not generated from one canonical registry.
10. **Direct test matrix has 55 cases, not 58 and not full pipeline.**

## 5. End-to-end test harness specification

Create a test harness only after owner approval. It should be a test-only integration layer with deterministic fixtures and no live AI provider calls.

### 5.1 Test dimensions
For each of 58 capability IDs:
- manifest existence and uniqueness;
- schema dialect/meta-schema validity;
- required/optional/null/default semantics;
- valid and invalid field type;
- boundary and one-beyond-boundary values;
- bool-as-number, NaN, Infinity, oversized integer and numeric overflow;
- nested object/array bounds and malformed child values;
- units/period/timezone/coordinate conventions;
- direct handler behavior;
- router selection with exact user utterance;
- missing-field clarification;
- ungrounded-value rejection;
- planner contract-digest binding;
- orchestrator admission and stale-plan rejection;
- validator structural and semantic outcome;
- output schema and warning/assumption preservation;
- independent oracle or authoritative-source review;
- timeout/resource-limit/cancellation and dependency-missing behavior.

### 5.2 Required test suites
- **T1 Manifest contract:** 25/25 subjects enumerate deterministically; 58/58 IDs unique within scope; manifest hash stable across process runs; manifest inspection must not import optional libraries.
- **T2 Direct execution parity:** preserve 55 existing cases; add molecule_analysis, chemical_equilibrium and one_sample_t_test; target 58/58 direct cases after runtime dependencies are available.
- **T3 Router parity:** every capability receives one disposition; all PROMPT_EXPLICIT_ONLY and PROMPT_OR_STRUCTURED routes have grounded extraction fixtures; STRUCTURED_INPUT_ONLY routes reject free-text auto-synthesis and accept only validated payloads.
- **T4 Planner integrity:** contract digest, schema digest, router policy digest, validator policy digest and runtime admission policy digest bind to plan; tampering and stale plan rejected.
- **T5 Orchestrator integration:** route→plan→admit→execute→validate; one handler call only; no duplicate execution; no fallback to another subject if selected capability fails.
- **T6 Validator correctness:** schema validation separate from independent oracle; unsupported IDs fail closed; needs_review cannot be rendered as verified; all warnings/assumptions propagate.
- **T7 Dependency matrix:** run with each optional library present, missing and incompatible; manifest generation must remain possible even when optional library absent.
- **T8 Resource and resilience:** bounded input; process deadline; cancellation; concurrency; memory; dependency failure; worker crash; queue retry; idempotency.
- **T9 Security:** hostile Unicode, nested objects, path-like spaCy model, parser fuzz, malicious expressions, code input never executed, data leakage in errors/logs.
- **T10 Pedagogical/learner UI contract:** structured result must be explainable step-by-step; tool result cannot be dumped as an opaque card; teacher explanation must preserve assumptions, units, uncertainty and verification status.

### 5.3 Oracle rules
- Do not use the same implementation twice and call it independent.
- Pin oracle package version and algorithm; record exact input/output digests and tolerances.
- Exact integer/Boolean results use exact equality.
- Floating-point tests use documented absolute/relative tolerance appropriate to units and scale.
- Scientific libraries are oracles only for the algorithm they independently implement; a library result is not authoritative evidence about real-world source data.
- A missing oracle produces `unverified`, not pass.
- Any disagreement blocks verified release until a human resolves the convention or implementation discrepancy.

### 5.4 No dummy-test rule
Every test must be linked to a real declared capability, real handler and a documented correctness property. No invented fake engine, fake provider, fake result, placeholder test or “assert True” coverage. Test doubles may isolate network boundaries, but they must not replace the actual mathematical/domain handler in correctness tests.

## 6. Rollout and rollback plan

### R0 — read-only inventory
- Export canonical 25 manifests and 58 declarations.
- Snapshot current router/validator lists, output shapes and all 55 direct fixtures.
- No runtime behavior change.

### R1 — additive contract shadow
- Add versioned schemas and generated manifest on a separate implementation branch only after approval.
- Do not alter handlers or learner-visible route.
- Compare old catalogue and new schema projection; unexplained mismatch blocks.

### R2 — router shadow
- Run new candidate selection without a second LLM request and without executing a second handler.
- Compare selected capability, extracted values, grounding and clarification result.
- Any policy mismatch is logged with redacted payload digest; old route remains only if known safe.

### R3 — canary
- Select low-risk, deterministic, dependency-light capabilities first (e.g. base conversion, text profile, MIDI pitch, simple arithmetic only after exact schema/validator).
- Enable per capability; keep global and per-capability kill switch.
- No double execution for stateful/expensive operations.
- Compare output schema and response compatibility.

### R4 — parity gate
- 58/58 direct tests (dependency-qualified);
- all active capabilities end-to-end covered;
- router and validator generated from canonical contract;
- no unexplained mismatch;
- all active IDs have assurance and resource policy;
- rollback drill performed.

### R5 — remove duplicate policy sources
- Only after R4 and an approved release window, deprecate handwritten _ENGINE_CONTRACTS, _ALLOWED_SUBJECTS and _SUBJECT_ENGINE_CAPABILITIES.
- Keep aliases and compatibility mappings with explicit sunset version.
- Do not remove the old route in the same commit that first enables the new one.

### Rollback triggers
- unknown/duplicate capability ID;
- schema validation regression;
- changed output keys/types or units without version bump;
- increased invalid extraction/clarification failure;
- stale plan accepted;
- validator failure or assurance downgraded silently;
- timeout/memory/worker crash above approved threshold;
- dependency import failure;
- unexpected double execution;
- learner-visible verified label without actual oracle receipt.

Rollback restores the last known-good generated policy snapshot and previous route version. It must not delete historical contract versions or learner result records. Rollback must be tested before canary.

## 7. Phase 1 acceptance gates

Phase 1 cannot be declared complete until:
1. Exact 58 declaration inventory is generated from source, not manually maintained.
2. All 58 have immutable input/output schemas or explicit declaration_only/blocked states.
3. All optional defaults, conditional requirements and dynamic variants are encoded.
4. 58 direct tests exist and all pass in the dependency-qualified CI matrix.
5. Every selectable capability has integrated routeability and a missing-field clarification test.
6. Every active capability has a validator policy; no permissive generic fall-through.
7. Every A1/A2 claim has a recorded independent receipt.
8. Resource budgets are enforced in the actual execution boundary.
9. Shadow parity is zero unexplained mismatches.
10. Kill switch and rollback drill pass.
11. No dummy test, dummy data or placeholder implementation is introduced.

## 8. Free-tier deployment reality

The design must not assume a separate always-on worker, durable local disk, Redis, unlimited CPU or 10,000 concurrent scientific tasks on a free Render instance. Heavy parser/scientific jobs require either:
- measured, tightly bounded in-process execution for low-cost tasks; or
- a separately approved execution environment with enforceable CPU/RAM/time/network isolation.

Until an execution environment is proven, mark heavy capabilities runtime_blocked and keep them out of production routing. A "queue" implemented with in-memory tasks does not survive process restart and is not durable job execution.

## 9. Research references

- JSON Schema 2020-12 Validation specification defines structural constraints; numeric magnitude and runtime resource ceilings still need application-level limits: https://json-schema.org/draft/2020-12/json-schema-validation
- OWASP Input Validation recommends syntax and semantic validation, allowlists, size/depth limits and safe parsing: https://cheatsheetseries.owasp.org/cheatsheets/Input_Validation_Cheat_Sheet.html
- Python AST documentation warns that complex input can exhaust interpreter stack and that literal evaluation can still consume excessive memory/CPU: https://docs.python.org/3/library/ast.html
- WCAG 2.2 1.4.3 sets contrast minimums at 4.5:1 normal text and 3:1 large text: https://www.w3.org/TR/WCAG22/

## 10. Status and next batch

**Status remains IN_RESEARCH / DRAFT.** This is source research and rollout design, not an implementation authorization.

No source code, tests, dependencies, API, database, migration, merge or deployment changed.

**Next:** Batch 206 — cross-check the exact 58 IDs against all 25 GlobalCore factories, shared EngineRegistry, router and validator; produce a machine-checkable policy consistency specification and identify capability-ID collisions, alias drift and missing route coverage. Then continue to Phase 1 owner-approval checklist.


## Correction — inherited declarations and qualified IDs (Batch 206)

The 58 domain-specific declarations documented above are not the complete effective manifests. `SourceGroundedSubjectEngine` adds two declarations to each of 25 subjects, making 108 subject-scoped declarations; EngineRegistry adds three shared callables. The catalogue already emits qualified IDs (`subject:capability` and `shared:name`), but planner/orchestrator/validator currently reduce some paths to bare names. The validator does not receive subject scope. See Document 209 for the identity-loss and alias-drift audit.
