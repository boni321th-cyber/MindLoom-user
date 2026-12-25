# 172 — Direct Subject Capability Formula, Scope & Resource Audit (Batch 169)

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** 169 — 27 direct subject-capability declaration review  
**Document ID:** MINDLOOM-DIRECT-CAPABILITY-AUDIT-172  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — static source review; no runtime benchmark  
**Audited source:** main at 56bb17cee4f6416a10aa33e1bd8664a921ac86aa  
**Research date:** 2026-12-25  
**Change type:** Documentation only. No handler, test, schema, dependency, merge or deployment changed.

---

## 0. Executive decision

The 27 direct subject-capability declarations contain real deterministic work, but their names and the 25-engine taxonomy must not be interpreted as broad subject mastery.

Highest-priority findings:
1. Mathematics capability linear_equation actually solves single-variable polynomial equations of degree 1–4, not only linear equations.
2. Statistics hypothesis_test allows up to 100 groups, each with up to 100,000 values, with no aggregate sample cap; the theoretical payload can reach 10 million values.
3. Statistics binomial_exact has no maximum trial count; probability-distribution integer parameters have no domain-specific magnitude cap.
4. Music midi_pitch_frequency checks that tuning is finite and positive, but does not check the derived frequency is finite; very large finite tuning can return infinity.
5. Astronomy kepler_orbital_period calls itself two-body but uses central mass only, omitting orbiting-body mass. It is a central-mass-dominant approximation, not the general two-body equation.
6. Chemistry chemical_equilibrium is limited to three built-in Cantera gas mechanisms, not general aqueous/chemical equilibrium.
7. Chemistry reaction balancing parses neutral molecular formulas but does not model ionic charge conservation or validate element symbols against a periodic-table allowlist.
8. Biology accepts up to 2,000,000 DNA bases and returns the original, complement, reverse complement and RNA transcript; output can exceed 6 MB before JSON overhead.
9. Geography polygon area accepts up to 10,000 vertices but does not detect self-intersections or establish an ellipsoidal geodesic area.
10. English optional spaCy model names are user-selectable from installed models and loaded per call; no configured model allowlist/cache is visible.
11. The static Python analyzer is non-executing and bounded, but its sensitive-call list is a review heuristic, not a security analyzer or SQL analyzer.

---

## 1. Direct capability-by-capability audit — 27 declaration pairs

| Subject / capability | Actual implementation scope | Main correctness/resource boundary | Priority |
|---|---|---|---|
| Mathematics — linear_equation | Restricted AST parser for one variable x; solves real polynomial roots of degree 1–4 with SymPy; source <=160 chars, AST <=128 nodes, coefficient magnitude <=10^9 | Capability name is narrower than actual quartic scope; roots are verified by SymPy substitution, not an independent oracle | P0 |
| Physics — projectile_motion | Ideal projectile with speed, angle 0–90°, gravity default 9.80665 m/s², initial height >=0; flat landing, no air resistance | No explicit magnitude caps; assumptions are returned; downward launch/air resistance/out-of-plane motion unsupported | P1 |
| Physics — linear_kinematics | One-dimensional constant-acceleration forward calculation from u, a, t; t>=0 | SI units implied, no unit parser; no magnitude cap; only calculates v and s, does not solve arbitrary missing variables | P0 |
| Physics — work_and_energy | Constant-force work F·s·cos(theta) and translational non-relativistic kinetic energy | Reports two quantities independently; does not establish work-energy theorem equality; SI units implied | P1 |
| Chemistry — molecule_analysis | RDKit SMILES parse, canonical SMILES, formula, molar mass, atom/bond counts; SMILES <=10,000 chars | No atom/bond complexity cap; RDKit may be unavailable; formula/mass need curated reference fixtures | P1 |
| Chemistry — reaction_balance | ChemPy if installed, else SymPy stoichiometric matrix/nullspace; max 24 species; formula <=120 chars, group depth <=32 | Neutral formula parser only; no ionic charge balance; element symbols not checked against periodic table; nullspace selection can reject valid multi-dimensional solution spaces | P0 |
| Chemistry — chemical_equilibrium | Cantera TP equilibrium with gri30.yaml, h2o2.yaml or air.yaml only | Gas-phase mechanism-specific, not general chemical equilibrium; no composition length/species cap; nonlinear solver needs iteration/time limits and reference data | P0 |
| Biology — dna_sequence_analysis | DNA alphabet A/C/G/T/N; U normalized to T; max 2,000,000 bases; counts, GC%, complement, reverse complement and RNA transcript | Returns several full-length strings, >6 MB possible; no output byte cap; DNA/RNA input semantics must remain explicit | P1 |
| Geography — great_circle_distance | Haversine on spherical mean Earth radius 6,371,008.8 m; coordinates bounded to lat/lon ranges | Not WGS84 ellipsoidal geodesic; model is explicit in output; use GeographicLib/PROJ for independent reference | P1 |
| Geography — spherical_polygon_area | Spherical polygon area from longitude differences and latitude sine; 3–10,000 vertices; closes ring automatically | No self-intersection detection; spherical not ellipsoidal; orientation/large polygon/antimeridian fixtures needed | P1 |
| ICT — base_conversion | Exact integer conversion among bases 2,8,10,16; input <=4096 chars; returns Python int decimal field and target string | 4096 hex digits can exceed Python 3.12 4300 decimal digit serialization limit; JSON number loses JS exactness above 2^53−1 | P0 |
| ICT — truth_table | Fixed two-input A/B truth table for AND/OR/NOT/XOR/NAND/NOR/XNOR | Not a general truth-table engine; NOT uses only A; name/description should state two-input scope | P2 |
| ICT — boolean_expression_truth_table | Restricted Boolean AST/parser; max 8 variables, max 128 AST nodes | Exponential 2^n output is bounded at 256 rows; preserve grammar restrictions and test malformed nesting | P0 |
| Economics — market_equilibrium | Linear Qd=a−bP and Qs=c+dP; b>0, d>=0; nonnegative equilibrium; surplus outputs | No magnitude caps; model assumptions explicit; negative surplus is rejected as invalid for this model | P1 |
| Economics — price_elasticity | Midpoint/arc elasticity for positive initial/final price and quantity | Zero quantity/price not supported; classification around |E|=1 needs tolerance and sign interpretation | P1 |
| Statistics — descriptive_statistics | Numeric list max100,000; mean, median, multimode, quartiles, variance/stddev | multimode can return every value when all values are unique; output can be 100,000 entries; quartile method is explicitly linear interpolation | P1 |
| Statistics — frequency_table | Numeric list max100,000; returns sorted unique-value table | Up to 100,000 unique rows; response byte cap not declared | P1 |
| Statistics — pearson_correlation | Paired numeric lists max100,000; two-pass means, covariance and Pearson r | No magnitude cap; finite checks catch overflow, but large-offset/small-variance precision needs adversarial tests | P0 |
| Statistics — one_sample_t_test | SciPy one-sample t-test; sample max100,000; alternative and confidence interval | SciPy is implementation, not independent oracle; effect-size calculation uses a separate naive sample-SD calculation | P0 |
| Statistics — probability_distribution | Allowlisted SciPy distributions; operations PDF/PMF/log/CDF/SF/PPF/ISF/stats/interval; argument list max10,000 | Integer parameters n/M/N have no practical upper cap after float conversion; no external oracle/versioned reference vectors per distribution | P0 |
| Statistics — hypothesis_test | 12 test families; many samples max100,000; groups max100 | No aggregate group sample cap: theoretical 100×100,000 = 10 million observations; binomial_exact trials has no maximum; count digit bounds absent | P0 |
| Statistics — one_sample_t_test | Separate direct ID using SciPy ttest_1samp; values max100,000 | Duplicates one-sample functionality in hypothesis_test; reconcile semantics and independent oracle coverage | P0 |
| Electronics — ohms_law | Exactly two of voltage/current/resistance; resistance positive; ideal DC V=IR | No magnitude cap or unit conversion; AC impedance, temperature dependence and non-ohmic devices excluded | P1 |
| Astronomy — kepler_orbital_period | Newtonian period from semi-major axis AU and central mass solar units; constants hardcoded | Formula uses central mass only; general two-body period needs total mass M+m; constants need provenance/version | P1 |
| English — text_profile | ASCII-English lexical counts; optional spaCy model if installed; text <=20,000 chars | spacy_model is caller-selectable and loaded per request; no allowlist/cache; lexical count is not grammar/fluency assessment | P2 |
| Bangla — text_profile | Bengali Unicode block runs and sentence punctuation; text <=20,000 chars | No morphological/orthographic segmentation; NFC/NFD variants can differ; codepoint count is not grapheme count | P1 |
| Music — midi_pitch_frequency | MIDI note 0–127, equal temperament, configurable concert A | Derived frequency is not checked for finiteness; very large finite tuning can return Infinity; tuning magnitude must be bounded | P1 |
| Computer Science — python_static_analysis | Non-executing AST parser; source <=100,000 chars; <=20,000 AST nodes; reports structure, complexity and selected sensitive calls | Heuristic dangerous-call list can be bypassed by aliases/dynamic lookup; not a security certification, linter or SQL analyzer | P0 |

The table contains 27 subject-capability declaration pairs; text_profile is one unique ID string shared by English and Bangla.

---

## 2. Specific direct-engine risks

### 2.1 Mathematics capability naming

linear_equation delegates to SymbolicMathExecutor, which accepts:
- one variable x only;
- a single equals sign;
- basic arithmetic AST nodes;
- integer powers 0–4;
- expression length <=160;
- AST nodes <=128;
- numeric constants with absolute value <=10^9.

It returns real roots only. The output says polynomial degree 1–4. The capability should be renamed to a versioned polynomial_equation_solver or restricted to degree 1 if the current ID is meant literally. Do not silently broaden the public contract.

### 2.2 Chemistry formula and equilibrium scope

Reaction balancing:
- formula parser supports nested () and [] groups;
- multiplier range 1–100,000;
- nesting depth <=32;
- max 24 species;
- uses SymPy nullspace and chooses a basis vector whose coefficients are all positive or all negative.

It does not parse charge states, electrons, hydrate dot notation or validate element symbols against a canonical periodic table. A neutral atom-count-balanced reaction is not necessarily charge-balanced.

Cantera equilibrium:
- mechanisms restricted to three built-ins;
- mechanism selection is allowlisted, which is good;
- composition string has no explicit length/species-count cap;
- solver convergence/time behavior is not bounded by a capability-level policy;
- output only includes mole fractions above 1e-10.

Label this as a limited gas-phase equilibrium adapter, not a universal chemical equilibrium solver.

### 2.3 Statistics aggregate input bounds

The per-sample max of 100,000 is not enough for grouped tests:
- one_way_anova and kruskal_wallis accept 2–100 groups;
- each group uses _finite_sample() with max100,000;
- no aggregate sum-of-samples limit exists.

A valid shape can therefore request up to 10 million values. That is too large to admit without an aggregate cap and RSS benchmark.

Other missing bounds:
- binomial_exact trials has no maximum;
- distribution n/M/N have no meaningful domain-specific maximum;
- fisher_exact counts and chi-square totals have no digit bound;
- descriptive multimode and frequency table can emit up to 100,000 rows.

Use aggregate item limits, count digit limits, output byte caps and per-operation CPU/RSS benchmarks.

### 2.4 Astronomy two-body semantics

The current equation is:

T = 2π × sqrt(a³ / (G × Mcentral))

For the general Newtonian two-body relative orbit, the denominator uses G × (Mcentral + Morbiting). The current code does not accept orbiting mass.

Either:
- rename/model the current operation as central-mass-dominant Kepler approximation; or
- add orbiting mass under a versioned input contract and use total system mass.

Also pin and cite the source/version of G, AU, solar mass and year constants.

### 2.5 MIDI frequency finite output

The input check ensures:
- MIDI note is an integer 0–127;
- tuning is finite and positive.

But the derived frequency is not checked with math.isfinite(). For a very large finite tuning value, multiplication by the note ratio can overflow to Infinity while the handler still returns ok=true.

Add a derived-result finite check and a bounded tuning range. Test note 127 with tuning values near the finite-float boundary.

### 2.6 English NLP model loading

The optional spaCy path:
- accepts a caller-supplied model name up to 80 characters;
- calls spacy.load(model_name) for each request;
- does not download implicitly, which is good;
- does not use an explicit configured allowlist or visible cache.

Only allow pre-approved installed models, cache the loaded model by immutable package/model version, and measure memory before enabling this path in a constrained worker.

### 2.7 Geography polygon validity

The spherical area formula is bounded to 10,000 vertices and normalizes longitude deltas across the antimeridian. It does not detect:
- self-intersections;
- repeated non-adjacent vertices;
- holes/multiple rings;
- geodesic ellipsoid semantics;
- ambiguous polygons spanning more than a hemisphere.

A simple spherical area answer should not be treated as a GIS-grade polygon validity result. Use a topology validator and a separate GeographicLib/PROJ oracle for supported cases.

### 2.8 Python static analysis scope

Positive:
- AST only; submitted source is never executed or imported;
- source and AST node limits exist;
- parser errors are returned as analysis results;
- complexity and selected sensitive API calls are reported;
- tests verify the analyzer does not execute submitted source.

Limit:
- the sensitive API detector is a fixed name set;
- import aliases, attribute aliases, getattr, builtins indirection and dynamic call construction can bypass it;
- it does not perform data-flow, taint, dependency, type or SQL analysis;
- it is a learning review aid, not a security gate.

---

## 3. Positive patterns to preserve

- Symbolic math uses a restricted AST and never calls eval/exec or SymPy's string parser.
- Physics returns assumptions and checks finite derived values.
- Chemistry mechanisms are allowlisted and optional libraries are lazy-loaded.
- Biology validates alphabet and sequence length and explains U→T/N semantics.
- Geography reports the spherical model and bounds coordinates.
- ICT Boolean expression parsing is restricted and capped at eight variables.
- Economics models are explicit and reject non-finite or non-equilibrium outputs.
- Statistics rejects booleans/non-finite values and includes interpretation limitations.
- Python static analysis never executes submitted code.
- Music validates MIDI note range and positive tuning.

Do not discard these controls when expanding capabilities.

---

## 4. Required direct-engine P0 test work

1. Rename or narrow linear_equation semantics and build exact rational polynomial fixtures.
2. Add Chemistry ionic/charge rejection tests, formula-symbol validation and Cantera mechanism scope tests.
3. Add aggregate statistics sample limits and binomial/distribution parameter bounds.
4. Add independent oracle vectors for Pearson, probability distributions and supported hypothesis tests.
5. Correct or explicitly scope Kepler's central-mass approximation.
6. Add MIDI derived-frequency finite checks.
7. Add English spaCy model allowlist/cache tests.
8. Add geography self-intersection/large-polygon/antimeridian reference tests.
9. Add biology output-byte/resource tests at maximum sequence length.
10. Add static-analysis alias/dynamic-call false-negative tests and keep its scope non-certifying.

---

## 5. Non-decisions

- No new engine or capability has been added.
- No name or schema has been changed.
- No optional library has been installed.
- No statistics input cap or Cantera timeout has been chosen without profiling.
- No capability has been promoted to independent-oracle verified.
- No production route or validator change is approved.

**Final status: IN_RESEARCH / DRAFT.** The 27 direct declarations have meaningful implementations, but their mathematical scope, scientific assumptions, aggregate resource limits and independent verification need explicit contracts before broad learner exposure.
