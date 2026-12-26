# Independent Oracle Selection & Golden-Vector Source Inventory — 58 Capabilities

**Document ID:** MINDLOOM-ARCH-APPX-ORACLE  
**Research appendix:** A — supporting evidence for capability and oracle audits  
**Status:** IN_RESEARCH / DRAFT — research plan and oracle map; no test vectors or code added  
**Source baseline:** main HEAD 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443; application source unchanged from 56bb17cee4f6416a10aa33e1bd8664a921ac86aa.

## 1. Executive result

The 58 capabilities do not all have the same oracle problem. The audit groups them into:
- deterministic arithmetic/transformations with independent calculation or exact reference;
- scientific algorithms requiring an independent library or published benchmark;
- data transformations requiring invariants and metamorphic checks;
- source-dependent capabilities where a numerical oracle cannot establish truth;
- high-impact contexts where educational calculations must not be promoted to professional advice.

**Critical rule:** the same handler or same library used twice is not an independent oracle. A second call to Cantera does not independently validate a Cantera-backed result; a second call to the same SymPy expression does not validate a SymPy result. Use a separate algorithm/reference or explicitly downgrade assurance.

## 2. Oracle assurance levels

| Level | Meaning | Release use |
|---|---|---|
| O0 | Same code path or copied formula | Never count as independent verification |
| O1 | Separate function, same algorithm/assumptions | Weak cross-check only |
| O2 | Independent implementation/library | A1 candidate after version/assumption review |
| O3 | Independently derived result or authoritative reference dataset | Strong deterministic evidence |
| O4 | Qualified human/domain review with traceable source | Required for certain factual/high-impact contexts |

An oracle receipt records oracle identity/version, input/output digests, algorithm, tolerance, units, assumptions, environment, reference locator and result.

## 3. Oracle map — 58 capabilities

### 3.1 Astronomy, language, biology, chemistry and geography

| Capability | Preferred independent oracle / golden source | Required caution |
|---|---|---|
| astronomy.kepler_orbital_period | Independently derive two-body Kepler period from Newtonian gravitation; NASA Kepler-law reference vectors | State two-body assumption, central mass, AU conversion and whether test is solar-mass normalization |
| bangla.text_profile | Unicode grapheme/word segmentation conformance vectors; Bangla native-speaker annotated corpus for language-specific segmentation | Counts are not language quality; punctuation/compound token conventions must be explicit |
| biology.dna_sequence_analysis | Independent base-count/GC calculation; Biopython SeqUtils as O2 if the engine does not use it | Ambiguous nucleotide handling must match declared semantics; no clinical/genomic interpretation |
| chemistry.molecule_analysis | Independent atom/formula/mass calculation from curated molecule fixtures; alternate toolkit such as Open Babel only if not used by engine | RDKit cannot be its own oracle; stereochemistry, salts, isotopes and implicit hydrogens need explicit rules |
| chemistry.reaction_balance | Independently construct stoichiometric matrix and solve integer nullspace; compare atom/charge conservation | Engine uses ChemPy and includes a SymPy fallback when ChemPy is unavailable; SymPy is therefore not independent for that fallback. Use a separately implemented exact integer stoichiometric-matrix solver or published balanced-reaction vectors. |
| chemistry.chemical_equilibrium | Published equilibrium benchmark cases with traceable thermodynamic data; NIST Chemistry WebBook for source data; qualified chemistry review | Engine uses Cantera; same Cantera mechanism rerun is not independent; data source, phase, species and mechanism must match |
| english.text_profile | Unicode segmentation conformance vectors; manually reviewed English tokenization examples | Word count conventions differ; readability is not established by counts |
| geography.great_circle_distance | Independent haversine/geodesic implementation plus known geodesic reference points | Define Earth radius/model, longitude wrap, coordinate order and poles |
| geography.spherical_polygon_area | Independently derived spherical polygon formula and authoritative geometry fixtures | Vertex order, antimeridian, poles, self-intersection and large polygon complement rules |

### 3.2 Economics, electronics, ICT, mathematics, music and physics

| Capability | Preferred independent oracle / golden source | Required caution |
|---|---|---|
| economics.market_equilibrium | Exact algebraic derivation with rational arithmetic; independently substitute price into demand and supply | Reject non-positive/parallel slopes or non-economic solution under declared model |
| economics.price_elasticity | Decimal/rational midpoint elasticity reference vectors; independently derive percent changes | Specify arc vs point elasticity, zero-change and sign conventions |
| electronics.ohms_law | Dimensional-analysis check plus independent V=IR recomputation; NIST SI unit references | Clarify which variable may be unknown; never accept inconsistent all-three values as a solve |
| ict.base_conversion | Independent arbitrary-precision integer conversion using a different digit algorithm; round-trip metamorphic tests | Validate bases 2–16, sign and digit alphabet; do not use same conversion helper twice |
| ict.truth_table | Exhaustive Boolean enumeration in a separate truth evaluator | Operator enum and precedence must be frozen |
| ict.boolean_expression_truth_table | Independent parser/AST evaluator or truth-table enumeration | No eval/exec; bounded token/variable count |
| mathematics.linear_equation | Hand-derived exact roots for gold vectors plus independent substitution/residual checks; optional SymPy oracle only if handler does not use SymPy | Existing test includes a quadratic under a capability named linear_equation; semantics must be resolved first |
| music.midi_pitch_frequency | MIDI note-to-frequency reference formula and independently tabulated A4=440 Hz vector | Concert-A setting and MIDI note range must be explicit |
| physics.projectile_motion | Independently derive components, flight time, range and maximum height; use published mechanics vectors | Explicit gravity, initial height, launch/landing elevation and no-drag assumption |
| physics.linear_kinematics | Independently derive v=u+at and s=ut+½at²; dimensional checks | Constant acceleration and one-dimensional sign convention |
| physics.work_and_energy | Independently derive W=Fd cosθ and K=½mv²; SI unit checks | Force/displacement angle and system assumptions explicit |

### 3.3 Statistics and Computer Science

| Capability | Preferred independent oracle / golden source | Required caution |
|---|---|---|
| statistics.descriptive_statistics | SciPy stats.describe/NumPy reference only if engine uses a separate implementation; hand-derived small exact vectors | Population/sample variance, quantile method, missing values and rounding must be explicit |
| statistics.frequency_table | Independent Counter/pandas value_counts cross-check | Category ordering, ties, missing values and numeric binning policy |
| statistics.pearson_correlation | scipy.stats.pearsonr O2 if not used by handler; exact vectors with known ±1 and 0 relationships | Constant inputs undefined; p-value assumptions are distinct from correlation coefficient |
| statistics.probability_distribution | scipy.stats distribution reference if handler is independent; official distribution parameter/support definitions | Distribution-specific schema; PMF/PDF/CDF/SF and discrete/continuous distinctions |
| statistics.hypothesis_test | Independent reference required: current implementation directly calls SciPy for probability_distribution and one_sample_t_test, so SciPy is a self-oracle for those two. Use independently derived exact vectors or a separate library/implementation for those capabilities. | Current manifest only requires test; blocked until each test's fields/assumptions are explicit |
| statistics.one_sample_t_test | Independent exact t-statistic/df calculation plus published critical-value vectors; current implementation calls scipy.stats.ttest_1samp, so SciPy itself is not independent. | Alternative hypothesis, NaN policy, confidence interval and assumptions must be explicit |
| computer_science.python_static_analysis | Python AST reference parser plus independent rule fixtures; CPython grammar/version conformance | Never execute submitted code; parser and resource limits are security gates, not correctness oracles |

### 3.4 Accounting, Arts, Business, Engineering and Health/Sports

| Capability | Preferred independent oracle / golden source | Required caution |
|---|---|---|
| accounting_finance.financial_ratios | Decimal/rational recomputation from explicit formula definitions | Period/currency consistency; ratio definitions vary; not investment/credit advice |
| accounting_finance.straight_line_depreciation | Exact arithmetic and accounting textbook/reference vectors | Convention, useful life and salvage assumptions explicit; tax rules excluded |
| accounting_finance.cash_conversion_cycle | Independent DSO+DIO−DPO recomputation | Day-count convention and average balance period must match |
| arts_design.color_contrast | W3C WCAG 2.2 relative luminance and contrast formula reference vectors | Do not round 4.499 up to 4.5; AA normal 4.5:1, large 3:1 |
| arts_design.hsl_color_harmony | Independent sRGB↔HSL implementation and hue-wrap vectors | Color-space conversion and rounding tolerances |
| arts_design.palette_contrast_audit | W3C WCAG vectors for every foreground/background pair | Same as color_contrast; overall accessibility is not established |
| business_management.break_even_analysis | Exact contribution/break-even arithmetic; independently derive whole-unit ceiling | Single-product/constant-price assumptions |
| business_management.unit_economics | Decimal recomputation of CAC, contribution, LTV and payback | Zero churn yields unbounded simplified LTV; no valuation inference |
| business_management.discounted_cash_flow | Independent Decimal NPV formula with period-indexed discounting | End-of-period assumption, rate/period consistency and cash-flow sign |
| business_management.inventory_turnover | Independent average inventory and COGS/average formula | Period-days and zero average inventory |
| engineering.axial_member_analysis | Independent mechanics derivation with SI unit conversion; reference cases | Linear-elastic prismatic axial member only; never certify real structures |
| engineering.simply_supported_beam_center_load | Independent Euler–Bernoulli beam derivation and textbook reference cases | Boundary conditions, units, deflection assumptions; A3 block for design approval |
| engineering.thermal_expansion | Independent ΔL=αL₀ΔT derivation and unit checks | Constant coefficient/uniform temperature assumption |
| health_sports_science.session_training_load | Independent sum(duration×RPE) reference vectors | Descriptive monitoring only; no injury or medical inference |
| health_sports_science.weekly_training_load_summary | Independent seven-day mean/SD/monotony/strain calculation | Population vs sample SD must be frozen; zero SD undefined |

### 3.5 History, Law, Philosophy, Politics, Psychology and Sociology

| Capability | Preferred independent oracle / golden source | Required caution |
|---|---|---|
| history.chronology_audit | ISO-8601 date parser and stable sort reference tests; historical fact source review separate | Sorting supplied dates does not prove event truth or source authority |
| history.timeline_interval_analysis | Independent Gregorian calendar arithmetic with leap-year vectors | Elapsed vs inclusive days must be separate |
| law.legal_citation_completeness | Official court/jurisdiction citation rules and official legal databases for verification | Current handler checks completeness only; never imply legal validity/advice |
| law.irac_structure_check | Deterministic section/word-count reference tests | Structure is not legal reasoning or legal correctness |
| philosophy_ethics.argument_structure | Structural invariants plus qualified philosophy educator review | Does not prove premise truth or validity |
| philosophy_ethics.propositional_truth_table | Independent Boolean parser/evaluator and exhaustive assignment oracle | Exact formal syntax, operator precedence and variable limits |
| philosophy_ethics.propositional_argument_validity | Independently enumerate all assignments and verify counterexample set | Formal validity only; does not translate natural language or prove soundness |
| political_science.dhondt_seat_allocation | Independent exact-rational highest-averages implementation; published method references | Tie-break policy and jurisdiction-specific electoral law excluded |
| political_science.largest_remainder_allocation | Independent integer quotient/remainder implementation | Tie-break policy and jurisdiction-specific thresholds excluded |
| political_science.voter_turnout | Exact integer arithmetic; official election datasets only for factual benchmark | User-supplied counts are not verified election data |
| psychology.likert_scale_score | Independent scoring/reverse-keying arithmetic | No validated instrument/diagnosis claim |
| psychology.cronbach_alpha | scipy.stats/numpy independent sample-variance calculation if handler is independent; published psychometrics vectors | Alpha does not establish unidimensionality or validity |
| psychology.z_score_standardization | scipy.stats/NumPy independent mean/SD/z-score vectors | Population vs sample SD; normality not implied |
| sociology_anthropology.categorical_crosstab | pandas crosstab/value_counts reference if handler is independent | Missing values, weights and denominator policy |
| sociology_anthropology.shannon_diversity | Independent entropy calculation with exact small vectors | Log base and zero-category policy |
| sociology_anthropology.gini_coefficient | Independent sorted-value finite-sample Gini implementation and published examples | Population definition, normalization and zero/negative value policy |

## 4. Reference library selection policy

Do not add a dependency solely to make the architecture appear more scientific. First inspect the actual engine implementation and optional dependency manifest. Then choose:
- existing dependency as implementation;
- a genuinely independent reference implementation for tests, preferably not loaded into production;
- an authoritative published benchmark where available;
- a manual derivation for small exact vectors.

Examples:
- SciPy is a strong candidate for test-only statistics reference functions if the implementation does not already call SciPy.
- Biopython is a candidate sequence reference for GC/content if the engine uses independent code.
- Pydantic already exists for schema validation and is not an oracle.
- RDKit/ChemPy/Cantera are existing chemistry implementation dependencies; do not count a second call to them as independent verification.
- NIST SI and Chemistry WebBook provide authoritative units/constants and thermochemical data, but each benchmark still needs exact compound/species/phase and locator metadata.
- W3C WCAG 2.2 provides a normative contrast formula and threshold reference.
- NASA Kepler's laws provide an educational physics reference, not a substitute for full perturbation/orbital mechanics.

## 5. Gold-vector sourcing and licensing

Each golden vector must be tagged:
- derived_exactly;
- standard_reference;
- published_benchmark;
- independently_computed;
- expert_reviewed.

Record source, exact locator, access date, version, license/terms, formula/assumptions and the exact expected fields. Do not scrape or redistribute proprietary textbook data. Prefer public standards, official datasets, public-domain material and independently derived exact values.

For source-dependent subjects (History, Law, parts of Biology/Chemistry), a formula-only golden set is insufficient. Add source provenance, jurisdiction/time validity, authority level, and expert review.

## 6. Priority sequence for oracle work

1. Mathematics linear_equation: resolve capability semantics; exact solution + substitution/residual.
2. Statistics: define all six capability schemas and use independent SciPy/reference vectors; test NaN, constant, sample/population and alternative hypotheses.
3. Physics: establish independent equation/units/assumption suite.
4. Chemistry: reaction balancing via independent stoichiometric matrix; molecule descriptors and equilibrium need distinct non-self oracle plans.
5. Eleven shared-registration subjects: validate every one of 31 formulas and limitations; separate arithmetic correctness from professional-domain advice.
6. Remaining 14 engines: complete direct matrix, then independent oracle and resource profile.

## 7. Important oracle limitations

- Independent libraries may share algorithms, constants or datasets. Record these shared assumptions.
- Agreement between two tools does not establish truth if both receive wrong units or wrong input interpretation.
- Metamorphic relations can detect internal inconsistency but cannot prove every output correct.
- Source retrieval and citation are not factual verification.
- Human review needs domain competence, review scope, source locators and reproducible records.
- A0 arithmetic results may be released as checked calculations only when the contract says so; do not promote them to verified domain facts.

## 8. External references

- NASA, Orbits and Kepler's Laws: https://science.nasa.gov/solar-system/orbits-and-keplers-laws/
- NIST, SI Units and constants: https://www.nist.gov/pml/owm/metric-si/si-units
- SciPy statistics reference: https://docs.scipy.org/doc/scipy/reference/stats.html
- SciPy Pearson correlation: https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.pearsonr.html
- SciPy one-sample t-test: https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.ttest_1samp.html
- Biopython SeqUtils: https://biopython.org/docs/latest/api/Bio.SeqUtils.html
- RDKit documentation: https://www.rdkit.org/docs/
- NIST Chemistry WebBook SRD 69: https://webbook.nist.gov/chemistry/
- W3C WCAG 2.2 Contrast Minimum: https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum
- Metamorphic testing survey: Segura et al., IEEE Transactions on Software Engineering 42(9), 2016: https://idus.us.es/items/a8835a99-987a-4841-8f14-a4a824507ebd

## 9. Status

**IN_RESEARCH / DRAFT.** This document maps oracle candidates and their limitations. It does not claim that any of the 58 capabilities has already passed these oracles. No golden-vector data, code or dependencies were added.

No source code, test, dependency, database, migration, API, branch merge or deployment changed. This appendix consolidates research findings; it does not authorize implementation.

**Next:** Batch 207 — resource/admission budgets and algorithmic complexity audit for all 58 capabilities, including payload size, CPU/RAM, worst-case complexity, timeout and cancellation.
