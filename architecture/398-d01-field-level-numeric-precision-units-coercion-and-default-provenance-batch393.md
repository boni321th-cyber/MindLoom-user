# D-01 Field-Level Numeric Precision, Units, Coercion and Default Provenance Matrix — Batch 393

**Document ID:** MINDLOOM-ARCH-398  
**Research batch:** 393  
**Status:** IN_RESEARCH / DRAFT — numeric/unit policy; no model or handler changes  
**Application source baseline:** main 9fc8cbb210a758fcd88481487e007f64ad81f6ac  
**Parent:** Documents 382, 386–397  
**Decision:** D-01 remains PENDING owner approval

---

## 1. Executive result

The current 111-contract source inventory contains several distinct numeric semantics. A generic float field is not a complete contract.

This batch defines:
- exact integer vs floating measurement vs probability vs ratio vs decimal-money policy;
- unit and dimensional conventions;
- current source coercions and bool rejection gaps;
- defaults, omitted/null distinction and provenance;
- rounding/precision disclosures;
- fields that require a versioned strictness or decimal-precision change.

The most important source findings:
- shared _number handlers accept int/float, reject bool and non-finite values;
- many direct handlers call float(), allowing numeric strings; a few handlers stringify arbitrary values before parsing;
- exact integer counters/seats/votes/MIDI/scale responses reject bool explicitly in most, but not every branch;
- finance handlers currently use binary float and omit currency identifiers;
- DCF discount_rate is interpreted as a decimal fraction per period, not a percentage value divided by 100;
- D'Hondt uses exact integer cross-multiplication and input-order tie-break; largest remainder uses exact integer quotient/remainder and input-order remainder tie-break;
- unit suffixes are embedded in many field names, but the system has no general quantity/dimensional model.

## 2. Numeric type policy

### 2.1 Proposed canonical field categories

| Category | Canonical input type | Bool allowed? | Precision policy | Examples |
|---|---|---:|---|---|
| N0_EXACT_INTEGER | JSON integer | no | exact integer; enforce safe range or decimal-string encoding | seats, votes, count, MIDI note, Likert response |
| N1_FINITE_MEASUREMENT | finite JSON number | no | IEEE-754 binary64; finite/range/intermediate checks | speed, mass, force, temperature, vectors |
| N2_PROBABILITY | finite number in [0,1] or documented open interval | no | binary64; exact boundary tests | churn, distribution p, null probability |
| N3_DIMENSIONLESS_RATIO | finite number with explicit range/meaning | no | binary64; output precision disclosed | correlation, elasticity, ratios, Gini |
| N4_DECIMAL_MONEY | decimal string or fixed minor-unit integer | no | fixed precision/rounding profile | costs, revenues, cash flows, asset values |
| N5_EXACT_RATIONAL | integer numerator/denominator pair | no | exact arithmetic | D'Hondt quotient/remainder, symbolic exact roots where represented |
| N6_OPAQUE_NUMERIC_VECTOR | bounded finite vector with caller-declared common unit | no | binary64; preserve order | statistics samples, z-score values |
| N7_DERIVED_DISPLAY_NUMBER | output number plus unit/rounding metadata | n/a | explicit display rounding only | graph points, contrast ratio, HSL percentages |

### 2.2 Strictness rules

- A bool is never a measurement or count unless the capability explicitly models a boolean.
- A JSON integer and JSON decimal number are different source types; whether integer-to-float coercion is accepted must be explicit.
- Numeric strings are not accepted by default in V1 strict contracts.
- Legacy numeric-string acceptance is retained only through a named compatibility adapter and a contract version.
- NaN, positive infinity and negative infinity are rejected before handler execution.
- Intermediate results must be checked for overflow/non-finite values.
- Exact counters and vote totals must not be converted to float.
- If a quantity is exact money or exact integer, binary float is not a substitute.
- If the source handler currently accepts numeric strings, strict rejection is a behavior change and cannot be silently enabled.

## 3. Current source coercion map

| Source behavior | Current examples | V1 contract decision |
|---|---|---|
| strict int/float, bool rejected | shared _number; statistics _numeric_list | preserve strict numeric categories |
| float(value), bool rejected explicitly | astronomy, electronics, some physics/economics paths | legacy adapter may accept numeric strings; strict V1 must state whether they are rejected |
| float(value), bool not explicitly rejected | hypothesis_test population_mean; binomial null_probability | flag as source defect; V1 rejects bool |
| str(value) then parse | chemistry reaction species, chemistry composition, ICT base conversion, global safe_arithmetic wrapper | remove arbitrary object stringification; preserve only explicitly approved scalar legacy forms |
| integer-valued float accepted | Fisher contingency values, MIDI note | decide whether V1 accepts integer-valued decimal number or requires JSON integer |
| exact JSON integer | D'Hondt/largest remainder votes/seats, voter turnout, Likert response | strict integer; bool rejected |
| text normalization | query strip, color uppercase, test alternative lowercase, DNA U→T | preserve raw and normalized values separately in receipt |
| optional default | physics, music, statistics, finance, chemistry mechanism | explicit default provenance; explicit null distinct from omitted |

## 4. Unit and dimensional policy

### 4.1 General rules

- Each numeric field must declare a unit code or explicitly declare dimensionless/opaque units.
- Input field suffixes are useful documentation but do not replace machine-readable unit metadata.
- No implicit unit conversion is permitted in V1.
- If units are fixed by the contract, the input is a bare number in that exact unit; the result must return the unit explicitly.
- If user-selectable units are introduced later, use a typed quantity object with value + unit code and a reviewed conversion table.
- Never compare/add quantities with incompatible dimensions.
- Preserve signedness conventions (tension/compression, positive/negative temperature change, directional force).
- Unit conversion factors and constants must be versioned and source-backed.

NIST's SI guidance defines base units and derived units such as m, kg, s, A, K, m/s, m/s², N, Pa, J, Hz and Ω. The contract should use stable unit symbols and dimensions rather than free-form prose wherever possible. [1][2]

### 4.2 Direct scientific capabilities

| Capability | Input units / dimensions | Output units | Current source gaps |
|---|---|---|---|
| astronomy.kepler_orbital_period | semi_major_axis_au (AU), central_mass_solar (solar masses) | seconds, days, Julian years as currently defined in handler | no general quantity model; unit assumptions live in field names/source |
| chemistry.molecule_analysis | SMILES string; no numeric unit input | molar_mass_g_mol, atom/bond counts | molar mass unit explicit; atom/resource cap not explicit |
| chemistry.chemical_equilibrium | temperature K, pressure atm, composition string | pressure Pa, mole fractions | mechanism-specific species and composition units not typed |
| electronics.ohms_law | voltage V, current A, resistance Ω | V/A/Ω | all three keys present; exactly two non-null; dimensional relation is semantic rule |
| geography.great_circle_distance | latitude/longitude degrees | metres, kilometres, bearing degrees | fixed spherical Earth radius convention; no selectable datum |
| geography.spherical_polygon_area | [latitude, longitude] degrees | m², km² | spherical polygon convention, antimeridian/pole behavior |
| physics.projectile_motion | speed m/s, angle degrees, gravity m/s², height m | velocity m/s, time s, range/height m | default gravity/height provenance |
| physics.linear_kinematics | velocity m/s, acceleration m/s², time s | velocity m/s, displacement m, average velocity m/s | average velocity null at t=0 |
| physics.work_and_energy | force N, displacement m, mass kg, speed m/s, angle degrees | work/kinetic energy J | angle default 0; sign convention for force/angle |
| music.midi_pitch_frequency | MIDI note integer, tuning Hz | frequency Hz | concert A default 440 Hz |
| engineering.axial_member_analysis | force N, area mm², length mm, modulus GPa, yield MPa | stress MPa, strain dimensionless, extension mm, safety factor | explicit GPa→MPa conversion; force sign convention |
| engineering.simply_supported_beam_center_load | load N, span m, modulus GPa, second moment mm⁴ | reaction N, moment N·m, deflection mm | E converted GPa→N/mm²; span m→mm |
| engineering.thermal_expansion | length m, coefficient per °C, temperature delta °C | length change/final length m and mm | assumes constant coefficient and unconstrained linear expansion |

### 4.3 Shared engineering and science

- axial stress: N/mm² is numerically MPa; keep conversion explicit.
- Young's modulus input is GPa; handler multiplies by 1,000 to obtain N/mm².
- beam span input is metres; handler converts to millimetres before using second moment in mm⁴.
- thermal coefficient is per degree Celsius; temperature difference is equivalent in kelvin increments, but the contract must state this.
- session training load is duration_minutes × session_rpe and explicitly uses arbitrary units; do not label it as a physiological energy unit.
- weekly training load values are arbitrary load units; monotony uses population standard deviation; constant daily load yields null monotony/strain.
- Cronbach alpha uses sample variance; z-score standardization uses population standard deviation.
- Shannon entropy uses natural logarithms and returns nats.
- Gini is dimensionless and depends on the supplied nonnegative values and population coverage.

## 5. Finance and business numeric contracts

### 5.1 Currency omissions

Current finance/business handlers do not accept a currency code. Their monetary fields therefore mean values in one consistent, unspecified currency unit. The schema must not assume USD, BDT or any other currency.

For every finance/business contract:
- all monetary fields in one request must share currency;
- values must share compatible accounting periods;
- output inherits the input currency unit but cannot label it;
- currency conversion is not performed;
- no investment, tax, credit or accounting advice is implied.

A future currency-aware contract must add currency_code and period metadata under a new contract version.

### 5.2 Finance field semantics

| Capability | Numeric fields | Exact source convention | Required V1 metadata |
|---|---|---|---|
| financial_ratios | assets/liabilities/equity/revenue/COGS/income | same currency and aligned period assumed; ratios dimensionless | currency unspecified, period alignment assumption, definitions |
| straight_line_depreciation | asset_cost, salvage_value | same currency; useful_life_years >0; monthly=annual/12 | currency unspecified, year/month convention |
| cash_conversion_cycle | sales/COGS/average balances | period_days defaults 365, range 1..366; days = balance/flow × period_days | period_days default provenance; currency unspecified |
| break_even_analysis | fixed cost, price/unit, variable cost/unit | price > variable; contribution/unit; exact break-even units then ceil | currency unspecified; unit-of-sale definition |
| unit_economics | acquisition spend, monthly revenue/cost, new customers, churn | monthly_customer_churn_rate is a fraction 0..1, not percent; LTV = monthly contribution/churn | monthly period, currency unspecified, zero-churn unbounded assumption |
| discounted_cash_flow | initial investment, cash_flows, discount_rate | discount_rate is a decimal fraction per period; formula uses (1+rate)^(period); 0..5; end-of-period flows | rate unit = fraction/period, not percent; cash-flow periodicity and currency unspecified |
| inventory_turnover | COGS, opening/closing inventory | period_days defaults 365; average inventory=(opening+closing)/2 | period default provenance; currency unspecified |

Important DCF distinction: 0.10 means 10% per period in the current formula. The handler does not divide by 100. A value of 10 to mean 10% would be interpreted as 1,000% and rejected because maximum is 5. This must be made explicit in the schema and UI.

### 5.3 Monetary precision

Current finance/business handlers use Python float through the shared _number helper. They do not use Decimal or integer minor units.

For a future contract:
- use decimal strings or integer minor units when exact monetary rounding is required;
- define currency scale and rounding mode;
- define calculation precision and when rounding occurs;
- do not convert Decimal to float before calculation if exactness is the goal;
- if keeping float for educational estimates, label results approximate and do not claim accounting-grade precision.

Python Decimal provides exact decimal representation and configurable precision/rounding contexts; it is especially useful where decimal equality and currency-scale rounding matter. However, context precision and rounding must be explicitly fixed, and Decimal('NaN')/Infinity must still be rejected. [3]

## 6. Statistics and probability numeric semantics

| Capability | Numeric semantics | Unit/precision policy |
|---|---|---|
| descriptive_statistics | finite numeric vector, n 1..100,000; linear interpolation at (n-1)*p; sample variance null at n=1 | caller must use one consistent measurement unit; output units inherit vector |
| frequency_table | numeric vector; exact float values used as Counter keys | equality is binary-float equality; no tolerance binning or categorical mode |
| pearson_correlation | paired finite vectors, equal length; population covariance | r dimensionless; covariance has x-unit × y-unit; units not supplied |
| probability_distribution | family parameters, x/q; q probability [0,1]; x finite; vector max 10,000 | loc/scale have x's unit; shape parameters follow family definitions; discrete CDF/SF floors x |
| hypothesis_test | numeric samples/counts; branch-specific integer/finite constraints | samples within a branch must share measurement scale; counts exact integers where required; assumptions not inferred |
| one_sample_t_test | values finite; population_mean finite; confidence 0.5<level<1 | sample and null mean same unit; t statistic/p-value dimensionless |

Current source precision:
- descriptive_statistics uses Python float and rejects non-finite derived results.
- Pearson correlation clamps tiny floating error to [-1,1].
- one_sample_t_test uses SciPy and returns float values plus tool version.
- probability_distribution maps non-finite result values to null with note.
- hypothesis_test may return null df/CI endpoints when not finite/available.
- no unit metadata exists for sample vectors.

## 7. Exact integer and rational capabilities

| Capability | Fields | Exactness requirement |
|---|---|---|
| ict.base_conversion | value digits, source_base, target_base | digit parsing and integer conversion; current source stringifies base/value |
| ict.truth_table | operator | Boolean outputs |
| ict.boolean_expression_truth_table | expression | Boolean truth values; maximum eight variables |
| philosophy_ethics.propositional_truth_table | expression | Boolean truth values; maximum eight variables |
| philosophy_ethics.propositional_argument_validity | premises/conclusion | Boolean counterexample search; at most 2^8 assignments |
| political_science.dhondt_seat_allocation | votes, seats | exact integer votes/seats and quotient comparison by cross multiplication; input order wins exact ties |
| political_science.largest_remainder_allocation | votes, seats | exact integer quotas using divmod; remainder numerator/denominator preserved; input order wins equal remainders |
| political_science.voter_turnout | eligible, cast, invalid | exact integer counts; invalid_ballots defaults to 0 |
| psychology.likert_scale_score | min/max/responses | integer scale bounds/responses; reverse score uses min+max-response |
| sociology_anthropology.shannon_diversity | category counts | integer counts; entropy is floating result in nats |
| sociology_anthropology.categorical_crosstab | records/counts | integer counts; percentages rounded to four decimals |
| sociology_anthropology.gini_coefficient | nonnegative values | float values; sorted finite-population formula, coefficient clamped [0,1] |

Exact rational allocation results must not be converted to float before tie-break decisions. The D'Hondt handler compares quotients by cross multiplication; largest remainder uses integer divmod and stable input-order tie-break.

## 8. Defaults and provenance matrix

Defaults are part of the contract, not invisible implementation trivia.

| Contract/field | Current default | Effective meaning | Required provenance/display |
|---|---:|---|---|
| physics.projectile_motion.gravity_m_s2 | 9.80665 | standard gravity used by handler | show value and unit |
| physics.projectile_motion.initial_height_m | 0.0 | launch from ground level | show assumption |
| physics.work_and_energy.angle_deg | 0.0 | force aligned with displacement | show angle |
| music.midi_pitch_frequency.concert_a_hz | 440.0 | concert A tuning reference | show tuning |
| chemistry.chemical_equilibrium.mechanism | gri30.yaml | default Cantera mechanism | show mechanism and species scope |
| statistics.probability_distribution.operation | cdf in handler | CDF operation if handler receives omitted operation | declaration currently requires operation, so API model must still require or adapter materialize |
| statistics.probability_distribution.confidence_level | 0.95 | interval confidence | show level |
| statistics.hypothesis_test.alternative | two-sided | non-directional default | show alternative |
| statistics.hypothesis_test.equal_var | false | Welch independent t-test | disclose Welch default |
| statistics.hypothesis_test.correction | true | continuity correction for chi-square independence | show setting |
| statistics.hypothesis_test.null_probability | 0.5 | binomial null proportion | show null probability |
| statistics.hypothesis_test.confidence_level | 0.95 | t-test CI where supported | show level |
| statistics.one_sample_t_test.alternative | two-sided | two-sided test | show alternative |
| statistics.one_sample_t_test.confidence_level | 0.95 | CI level | show level |
| accounting_finance.cash_conversion_cycle.period_days | 365 | annual period length | show period |
| business_management.inventory_turnover.period_days | 365 | annual period length | show period |
| psychology.likert_scale_score.minimum/maximum | 1/5 | default response scale | show scale |
| psychology.likert_scale_score.item.reverse | false | no reverse scoring | show per-item reverse status |
| political_science.voter_turnout.invalid_ballots | 0 | assume no invalid ballots if omitted | show default assumption |
| graph_engine.xmin/xmax/n | -5/5/240 | internal graph domain and sample count | show domain/sample count in output metadata |
| source query normalization | strip whitespace | matching query normalization | retain raw/normalized distinction |

Explicit null is not equivalent to omission. If a defaulted field is omitted, the adapter may apply the default. If it is explicitly null, the input model must reject it unless null has a separate meaning.

## 9. Rounding and significant-figure policy

Current source has no universal precision/rounding policy:
- Python round() is used for several geometry, color and table outputs;
- HSL values and contrast ratio are rounded to four decimals;
- geometry roots/points may be rounded to four decimals;
- categorical percentages are rounded to four decimals;
- many scientific outputs return full Python float representations;
- finance/business outputs do not apply currency-scale rounding;
- distribution outputs may map non-finite values to null;
- symbolic math may return exact rational strings/decimal representations.

V1 must declare per output field:
- internal numeric type;
- display precision/significant figures;
- rounding mode;
- whether rounding occurs before or after verification;
- whether a rounded value is display-only;
- exactness/approximation label;
- unit.

Verification must compare unrounded internal values when possible. Display rounding must not alter the value used for oracle comparison.

## 10. Numeric overflow and magnitude policy

Every numeric field requires:
- minimum/maximum or explicit unbounded rationale;
- maximum absolute magnitude;
- finite input rule;
- intermediate overflow behavior;
- output finite rule;
- maximum vector/matrix size;
- unit and scale convention.

Specific source risks:
- shared _number rejects non-finite input but derived arithmetic can still overflow; each handler has some finite-output checks.
- DCF allows rate up to 5 and cash flows up to 200; extreme exponentiation can overflow and is caught as failure.
- very large integer votes/seats are exact Python integers but no byte/digit cap is declared for vote counts; a transport integer-digit limit is required.
- large monetary floats can lose cent-level precision; no currency rounding policy exists.
- statistics vectors permit up to 100,000 values; input bytes and total memory still require a transport/admission limit.
- graph and symbolic numeric literals have separate character/magnitude limits; graph eval/exec blocker remains.
- chemistry formula multipliers permit values up to 100,000; reaction solver complexity still needs measured budget.

## 11. Model and serialization consequences

- Use strict integer fields for exact counts/seats/votes/scale responses.
- Use finite-number types excluding bool for measurements and statistical vectors.
- Use decimal strings or minor-unit integers only for new versioned monetary contracts where exact currency precision is required.
- Use rational numerator/denominator output for exact allocation traces.
- Include unit metadata in output models; do not rely only on field names.
- Include default provenance/assumptions in output models.
- For JCS, Decimal values must have an explicit interoperable representation; exact monetary decimals should be serialized as strings if binary64 would lose precision.
- Never silently convert a Decimal to float and claim decimal exactness.

## 12. Findings

| ID | Severity | Finding |
|---|---|---|
| NUM393-01 | BLOCKER | 111 contracts do not yet have approved numeric type/precision profiles |
| NUM393-02 | HIGH | direct handlers vary in numeric-string coercion and bool rejection |
| NUM393-03 | HIGH | hypothesis_test bool can pass as population_mean or null_probability |
| NUM393-04 | HIGH | finance/business contracts omit currency and period alignment identifiers |
| NUM393-05 | HIGH | DCF discount_rate is decimal fraction per period but field name does not state this |
| NUM393-06 | HIGH | finance handlers use float without currency-scale rounding |
| NUM393-07 | HIGH | scientific inputs often use field-name unit suffixes but no typed quantity metadata |
| NUM393-08 | HIGH | default values are not consistently surfaced in output provenance |
| NUM393-09 | MEDIUM | output rounding differs by handler and no shared display policy exists |
| NUM393-10 | MEDIUM | exact integer vote/seat fields need transport digit limits despite Python arbitrary-precision integers |

## 13. Research references

1. NIST definitions of SI base units and derived units: https://www.nist.gov/si-redefinition/definitions-si
2. NIST Guide to the SI, base and derived unit symbols and examples: https://www.nist.gov/pml/special-publication-811/nist-guide-si-chapter-4-two-classes-si-units-and-si-prefixes
3. Python Decimal documentation: exact decimal representation, configurable precision/rounding contexts, and why binary float conversion may not preserve intended decimal input: https://docs.python.org/3/library/decimal.html
4. RFC 8785 / I-JSON numeric constraints and IEEE-754 interoperable number representation: https://www.rfc-editor.org/rfc/rfc8785.html

## 14. Status and next batch

D-01 remains PENDING. Numeric types, units, coercion, defaults, precision and rounding responsibilities are now explicit. The current finance/business implementations are illustrative float calculators with unspecified currency, not accounting-grade decimal systems. No models, validators, source, tests, dependencies, API, database, migration, PR, merge or deployment changed.

**Next Batch 394 — D-01 Field-Level String, Date, Enum, Array/Matrix and Parser-Grammar Contract Matrix.**

- Reconcile nonnumeric field types, normalization, whitespace and Unicode behavior.
- Define exact date/calendar/locale policies for history, citations and timelines.
- Define array/matrix cardinality, nested object and category ordering contracts.
- Define expression grammar versioning and parser limits for ICT, philosophy, symbolic math and graph.
- Documentation-only; no models or tests created.
