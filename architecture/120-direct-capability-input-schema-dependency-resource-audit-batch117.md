# 120 — Direct 27 Capability Input Schema, Dependency & Resource Audit

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 117  
**Document ID:** MINDLOOM-DIRECT-CAPABILITY-SCHEMAS-120  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — source-level direct-handler audit; no benchmarks or tests run  
**Repository:** boni321th-cyber/MindLoom-user  
**Source:** main 56bb17cee4f6416a10aa33e1bd8664a921ac86aa  
**Parent:** Batch 116 / document 119  
**Scope:** 27 direct domain capability entries across 14 engines; input fields, source bounds, dependency path, complexity risks and handler/manifest mismatches.  
**Change type:** Documentation only. No code, tests, dependencies, database, merge or deployment changed.

---

## 0. Executive conclusion

The 27 direct capability entries have meaningful handler-level checks, but the current contracts remain inconsistent and several paths have unbounded or path-dependent resource behavior.

New high-priority findings in current main:

1. **Chemistry reaction_balance:** formula length/depth/multiplier bounds exist in the internal SymPy fallback parser, but the primary ChemPy path bypasses those parser bounds. The same capability therefore has different accepted input complexity depending on dependency availability.
2. **Statistics hypothesis_test:** each group may contain up to 100,000 values and there may be up to 100 groups. The combined valid matrix can reach 10 million values; there is no aggregate cell cap. binomial_exact has no upper trial count.
3. **Electronics ohms_law:** CapabilitySpec requires all three voltage/current/resistance keys, while the handler requires exactly two non-null values. The payload contract needs an explicit two-of-three schema rather than a misleading all-required list.
4. **Music midi_pitch_frequency:** tuning is checked as positive and finite but has no upper bound; a large finite tuning value can overflow the derived frequency.
5. **English text_profile:** request-supplied spacy_model is passed to spacy.load on each request without an allowlist or model cache; this is an uncontrolled model-load/resource policy.
6. **Mathematics linear_equation:** the SymPy-backed executor is imported from the mathematics engine module at import time, so this dependency is not fully lazy at the subject module boundary.
7. **Chemistry chemical_equilibrium:** mechanism is allowlisted, but composition input length/species count and practical thermodynamic magnitude bounds are not explicit.
8. **Geography spherical_polygon_area:** up to 10,000 vertices are accepted, but polygon self-intersection, pole and antimeridian semantics are not fully specified.

The 27 handlers are not all equally safe or verified. Registration and handler execution remain separate from oracle correctness and resource admission.

---

## 1. Direct capability matrix

### 1.1 Astronomy

| Capability | Input contract | Bounds/validation | Dependency/resource |
|---|---|---|---|
| kepler_orbital_period | semi_major_axis_au, central_mass_solar | both finite and >0; no upper magnitude cap | standard-library math; formula is bounded by input validation only; derived overflow is caught |

Assumption: two-body Kepler period around a central mass. Does not model multi-body perturbations, eccentricity effects on period, relativistic effects or orbital uncertainty.

### 1.2 Bangla and English

| Capability | Input contract | Bounds/validation | Dependency/resource |
|---|---|---|---|
| Bangla text_profile | text | string conversion then max 20,000 chars; Bengali-block tokenization | standard library; no full morphology, syntax or dialect analysis |
| English text_profile | text; optional spacy_model | text max 20,000 chars; spacy_model name/path accepted from payload | optional spaCy import; spacy.load called per request; no model allowlist/cache |

English NLP risk:
- spacy_model is request-controlled;
- arbitrary installed model names or local model paths may be passed;
- loading a large pipeline per request can consume substantial memory/CPU;
- there is no model registry, version pin, load timeout or shared bounded cache.

Required: server-owned model allowlist, preloaded/cache-managed models, fixed pipeline components, explicit memory profile and no request-time arbitrary path loading.

### 1.3 Biology

| Capability | Input contract | Bounds/validation | Dependency/resource |
|---|---|---|---|
| dna_sequence_analysis | sequence | max 2,000,000 characters; uppercase-normalized alphabet A/C/G/T/N | standard-library sequence counts; multiple full-length allocations can amplify memory |

The alphabet and length are bounded. There is no guarantee that the input is a biologically valid gene/contig, and ambiguous N bases reduce interpretation. The output is sequence analysis, not clinical interpretation.

### 1.4 Chemistry

| Capability | Input contract | Bounds/validation | Dependency/resource |
|---|---|---|---|
| molecule_analysis | smiles | string max 10,000 chars | RDKit imported inside handler; native parsing complexity/atom count not explicitly bounded |
| reaction_balance | reactants, products | species count max 24; internal formula parser max 120 chars, nesting depth 32, atom multiplier 100,000 | ChemPy primary path; SymPy internal fallback |
| chemical_equilibrium | temperature, pressure, composition, mechanism | positive finite T/P; mechanism allowlist: gri30.yaml, h2o2.yaml, air.yaml; composition string has no explicit length/species count cap | Cantera imported inside handler; native solver and mechanism memory/time |

Critical path inconsistency in reaction_balance:
- the internal parser applies formula length, nesting and multiplier bounds;
- the ChemPy primary path passes formula strings to ChemPy without those same parser bounds;
- installing ChemPy can therefore change the accepted input complexity and failure surface.

Required:
- one common pre-parser/normalizer with the same formula/species/multiplier bounds before either solver;
- explicit solver_used output;
- test ChemPy and SymPy paths against the same independent reaction corpus;
- enforce a maximum atom count and result matrix size.

Molecule analysis needs:
- maximum atom count/heavy atoms;
- maximum ring/branch complexity or measured native parser budget;
- output size cap;
- exact RDKit target-image readiness.

Chemical equilibrium needs:
- composition character/entry count bound;
- allowed species validation against the selected mechanism;
- concentration/mixture normalization rules;
- measured CPU/RSS/time;
- solver iteration/convergence output.

### 1.5 Computer Science

| Capability | Input contract | Bounds/validation | Dependency/resource |
|---|---|---|---|
| python_static_analysis | source_code | max 100,000 chars; max 20,000 AST nodes; max 200 findings | Python ast; no execution; depth is computed but no enforced maximum |

Positive: parses AST and does not execute user code.

Gaps:
- deeply nested syntax can stress parser/recursive traversal;
- maximum AST depth is not enforced;
- no total token/identifier/output byte cap;
- no explicit wall-time budget;
- source length and AST node count alone do not fully bound parser stack behavior.

Required: enforce depth before recursive visitors, cap findings and serialized output, add pathological-valid nested AST tests, and keep analysis-only behavior explicit.

### 1.6 Economics

| Capability | Input contract | Bounds/validation | Dependency/resource |
|---|---|---|---|
| market_equilibrium | demand_intercept, demand_slope, supply_intercept, supply_slope | finite; demand slope >0; supply slope >=0; no magnitude cap | standard library |
| price_elasticity | initial_price, final_price, initial_quantity, final_quantity | positive finite values; prices must differ | standard library; midpoint elasticity |

Assumptions:
- linear demand/supply model;
- price elasticity uses midpoint method;
- no currency/unit/time-period consistency check;
- very large finite values can overflow intermediate arithmetic; exception handling does not consistently normalize OverflowError.

### 1.7 Electronics

| Capability | Input contract | Bounds/validation | Dependency/resource |
|---|---|---|---|
| ohms_law | voltage_v, current_a, resistance_ohm | all three keys are declared required; handler requires exactly two non-null values; resistance must be positive when supplied | standard library |

Contract mismatch:
- registry required_fields says all three keys must exist;
- handler says exactly two values must be non-null;
- callers must send the third key as null to satisfy both.

Required schema: exactly two of the three values supplied; third omitted or null; if all three are supplied, validate V=IR within a documented tolerance. Do not express a two-of-three rule as three required fields.

### 1.8 Geography

| Capability | Input contract | Bounds/validation | Dependency/resource |
|---|---|---|---|
| great_circle_distance | lat1, lon1, lat2, lon2 | finite; latitude -90..90; longitude -180..180 | standard-library trigonometry |
| spherical_polygon_area | vertices | 3–10,000 vertices; each coordinate finite and within legal lat/lon ranges | spherical area formula; O(n) traversal |

Open semantic cases:
- self-intersecting polygons;
- repeated adjacent vertices;
- pole enclosure;
- antimeridian crossing;
- ring orientation;
- polygons covering more than a hemisphere;
- invalid geometry handling.

Do not claim geodesic accuracy for arbitrary polygons until semantics and trusted reference vectors are fixed.

### 1.9 ICT

| Capability | Input contract | Bounds/validation | Dependency/resource |
|---|---|---|---|
| base_conversion | value, source_base, target_base | value max 4,096 chars; bases in {2,8,10,16}; value digits validated for source base | integer conversion; Python big-int arithmetic |
| truth_table | operator/input expression | fixed operator allowlist and bounded truth table; output 2 or 4 rows | small deterministic Boolean evaluation |
| boolean_expression_truth_table | expression | max 160 chars; AST max 128 nodes; variables 1–8; output max 256 rows | safe AST parser/evaluator |

Base conversion:
- no negative sign support in the accepted digit grammar;
- 4,096 digits is bounded but can still create a large integer/output;
- no explicit serialized output-byte cap.

Boolean expression:
- bounded to at most 256 rows;
- operator allowlist avoids arbitrary evaluation;
- independent evaluator/oracle still required.

### 1.10 Mathematics

| Capability | Input contract | Bounds/validation | Dependency/resource |
|---|---|---|---|
| linear_equation | equation | expression max 160 chars; combined AST nodes max 128; polynomial degree max 4; numeric literal absolute value <=1e9 | SymPy-backed SymbolicMathExecutor |

The mathematical parser is restricted, but mathematics_engine imports the symbolic executor at module import time. This can eagerly import SymPy when the subject engine is loaded, contrary to the desired per-capability lazy dependency boundary.

Required:
- move import to the capability handler/loader boundary;
- verify SymPy absent does not break engine registry/manifest/other capabilities;
- use exact rational input where appropriate;
- verify roots by substitution and an independent solver.

### 1.11 Music

| Capability | Input contract | Bounds/validation | Dependency/resource |
|---|---|---|---|
| midi_pitch_frequency | midi_note, optional tuning_hz default 440 | MIDI note integer 0–127; tuning finite and >0; no upper tuning bound | standard-library exponentiation |

Critical numerical risk:
- finite tuning values can still be so large that multiplying by the MIDI pitch ratio overflows to infinity;
- the handler does not explicitly check the derived frequency is finite before returning success.

Required:
- add measured upper/lower tuning bounds;
- reject bool/non-integer MIDI values;
- check derived frequency finite;
- define A4 tuning range and supported reference standards.

### 1.12 Physics

| Capability | Input contract | Bounds/validation | Dependency/resource |
|---|---|---|---|
| projectile_motion | initial_speed, launch_angle_deg, gravity, initial_height | finite; speed >=0; angle 0–90°; gravity >0; height >=0 | standard-library trigonometry |
| linear_kinematics | initial_velocity, acceleration, time | finite; time >=0; no magnitude cap | standard library |
| work_and_energy | force, displacement, angle, mass, speed | finite; displacement >=0; mass >0; speed >=0; angle policy enforced | standard-library trigonometry |

These are bounded formula workloads but lack practical magnitude caps. Extreme finite values can overflow intermediate values; derived finite checks and error handling must be verified per handler.

### 1.13 Statistics

| Capability | Input contract | Bounds/validation | Dependency/resource |
|---|---|---|---|
| descriptive_statistics | values | 1–100,000 finite numeric values | standard library; sort O(n log n), extra deviation list |
| frequency_table | values | 1–100,000 finite numeric values | Counter; output up to 100,000 rows |
| pearson_correlation | x, y | each 2–100,000 finite numeric values; equal length; non-constant | standard library; several O(n) temporary arrays |
| one_sample_t_test | values, population_mean; optional alternative, confidence_level | 2–100,000 values; alternative two-sided/less/greater; confidence 0.5<level<1 | SciPy |
| probability_distribution | distribution, parameters; operation default cdf; x or q where required | 16-name allowlist; finite parameters; argument list 1–10,000; q 0–1; positive scale; distribution-specific required params | SciPy |
| hypothesis_test | test-specific fields | 12 test names; samples generally 2–100,000; Shapiro 3–5,000; groups 2–100; contingency table up to 100×100 | SciPy |

Critical aggregate resource risk in hypothesis_test:
- one_way_anova and kruskal_wallis allow up to 100 groups;
- each group independently allows up to 100,000 values;
- there is no aggregate total-sample cap;
- theoretical valid input reaches 10,000,000 values, before Python list/float/object overhead.

Additional risk:
- binomial_exact validates trials >=1 but does not impose an upper bound on trials;
- extremely large trial counts may create expensive SciPy work or numerical instability.

Required:
- add aggregate total-cell limit across all groups;
- add maximum binomial trials based on benchmark;
- enforce common payload bytes and output bytes;
- pin SciPy version and record method/version in output;
- use independent oracle reference vectors for each test type;
- distinguish one_sample_t_test direct capability from one_sample_t inside hypothesis_test.

---

## 2. Cross-capability input contract gaps

Across the 27 direct entries:
- no single typed JSON Schema/Pydantic model for every handler;
- some handlers accept values through str()/float()/int() coercion;
- bool can pass some numeric conversions unless explicitly rejected;
- optional/null semantics differ;
- field names do not always carry validated unit metadata;
- unknown extra fields are generally not rejected;
- output schemas are incomplete;
- common input payload byte cap is not established at handler level;
- common output byte cap is not enforced;
- capability required_fields can disagree with handler logic (Ohm's law);
- optional dependencies are not all imported at the capability boundary (SymPy is eager).

A central schema must be defense-in-depth, not a replacement for handler checks.

---

## 3. Priority resource risks

| Priority | Capability | Risk |
|---|---|---|
| Critical | hypothesis_test | up to 10M aggregate sample values; no total-cell cap |
| High | reaction_balance | ChemPy path bypasses internal parser complexity bounds |
| High | chemical_equilibrium | composition size/species bounds absent; native solver |
| High | molecule_analysis | RDKit SMILES length bound but no atom/graph complexity bound |
| High | English text_profile | user-selected spaCy model/path loaded per request |
| High | python_static_analysis | AST depth not capped |
| High | spherical_polygon_area | 10k vertices with incomplete geometry semantics |
| Medium | descriptive_statistics | 100k values + sorted/deviation copies |
| Medium | frequency_table | up to 100k output rows |
| Medium | pearson_correlation | two 100k arrays + temporary arrays |
| Medium | base_conversion | 4,096-digit integer/output |
| Medium | D'Hondt/shared helpers | covered in Batch 116 |

No CPU/RSS/p95 values are assigned without benchmarks.

---

## 4. Required next actions

1. Fix ChemPy/SymPy parser bound parity.
2. Add hypothesis_test aggregate sample cap and binomial trial cap.
3. Add crosstab dense-output cap (Batch 116).
4. Replace request-controlled spaCy model loading with a server allowlist and bounded cache.
5. Make SymPy lazy at capability handler boundary.
6. Correct Ohm's law two-of-three schema.
7. Bound MIDI tuning and validate derived finite output.
8. Add Cantera composition bounds.
9. Add Python AST depth bound.
10. Define polygon semantics and trusted geodesic tests.
11. Generate typed input/output schemas for all 27 direct entries.
12. Run independent oracles and target-runtime benchmarks only after safe bounds are declared.

---

## 5. Readiness state

| Area | Status |
|---|---|
| 27 direct capability handlers | SOURCE_CONFIRMED |
| Handler-level bounds | PARTIAL / UNEVEN |
| Typed central input schemas | NOT DECLARED |
| Typed output schemas | PARTIAL |
| Dependency laziness | PARTIAL; SymPy eager at Mathematics module boundary |
| ChemPy/SymPy input-bound parity | NOT ESTABLISHED |
| Hypothesis aggregate input cap | MISSING |
| spaCy model allowlist/cache | MISSING |
| MIDI derived finite check | MISSING |
| Ohm's law two-of-three schema | MISMATCH |
| Independent oracle pass | NOT ESTABLISHED FOR ALL 27 |
| CPU/RSS/latency benchmarks | NOT RUN |
| Production admission | NOT APPROVED |

**Final status:** IN_RESEARCH / DRAFT. The direct handlers have useful validation, but the input contracts are not centrally declared and several resource paths are not bounded. The 27 direct capabilities need typed schema, parity across dependency paths, independent oracle and measured resource gates before routing.
