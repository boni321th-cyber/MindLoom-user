# 10 — Direct Capability Handler Contracts & Execution Risks

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** Direct Handler Contract Audit  
**Document ID:** MINDLOOM-DIRECT-HANDLER-AUDIT-010  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — source-grounded; not approved for implementation  
**Parent documents:** 00 Architecture Plan; 04 Runtime Execution Contract; 07 Capability Runtime Architecture; 08 Capability Dependency & Readiness Matrix; 09 Capability Correctness, Dependency & Resource Evidence Matrix  
**Repository:** `boni321th-cyber/MindLoom-user`  
**Branch:** `docs/mindloom-architecture-plan`  
**Scope:** 27 directly implemented domain capabilities across the direct-declaration Subject Engine modules, their shared engine contract, exact source-level input/output behavior, and execution risks.  
**Change type:** Documentation only. No application code, dependency, test, database, merge or deployment changed.

> This document records what the inspected source actually accepts and returns. A `required_fields` tuple is not a complete schema, and a successful handler result is not independent correctness evidence.

---

## 0. Executive findings

This pass inspected the direct-declaration engine implementations, `CapabilitySpec`, the common execution boundary, and the relevant third-party library documentation. It covers the 27 direct capability IDs; the 31 shared-helper IDs require a separate handler-by-handler pass.

### 0.1 High-impact source findings

1. **The current outer capability contract checks presence, not type or semantics.** `DemandDrivenSubjectEngine.execute()` verifies that the payload is a dictionary and that every name in `required_fields` exists. It does not enforce JSON types, nullability, numeric ranges, units, list dimensions, nested object schemas, input bytes or output bytes. Handler-level checks are inconsistent.
2. **The Computer Science AST limit is applied after parsing.** `analyze_python_source()` checks the 100,000-character limit before `ast.parse()`, but the 20,000-node limit is applied only after the parser has built the AST. Python's own documentation warns that sufficiently large/complex AST input can exhaust stack depth and crash the interpreter; the post-parse node cap does not protect the parse phase.
3. **English text profiling permits request-selected spaCy model loading.** The handler imports spaCy during execution and calls `spacy.load(model_name)` for a caller-supplied model string. No fixed model allowlist, preloaded registry, bounded cache, model-memory budget or per-request load policy is present in this handler.
4. **Chemistry native/solver adapters have distinct resource risks.** RDKit parses and sanitizes SMILES in native code; Cantera constructs a mechanism-backed `Solution` and invokes equilibrium solving; reaction balancing may invoke ChemPy or a SymPy nullspace solver. The source caps some string/list dimensions but does not establish CPU/RSS ceilings or hard cancellation.
5. **Statistics permits large aggregate workloads.** Shared numeric lists may contain up to 100,000 values. In hypothesis testing, a group count cap of 100 exists in one-way tests while each group uses the same 100,000-value helper; no aggregate total across groups is evident in the inspected path. This is a potential aggregate input amplification, not a measured exploit or benchmark result.
6. **Some output collections scale with input cardinality.** DNA returns multiple full-length sequence strings; frequency tables may return one row per unique value; statistics distribution operations accept up to 10,000 evaluation arguments; geography polygons accept up to 10,000 vertices. Runtime output-byte enforcement is not established.
7. **The source-level capability descriptors are incomplete for UX and admission.** For example, Ohm's law declares all three fields as required even though the handler expects exactly two non-null values. The handler can still be called if the third key is explicitly present with null, but a client that omits the unknown value will be rejected before reaching the handler. The descriptor does not express this conditional schema.

### 0.2 Evidence state

- Exact source handler mapping: established for the direct capabilities listed below.
- Declared required-field names: established from engine declarations.
- Handler-level validation: partially established; recorded below.
- Full typed JSON Schema: not present in `CapabilitySpec`.
- Independent oracle implementation/run: not established by this pass.
- Target dependency readiness: not established.
- CPU, wall-time, RSS, concurrency and output-byte profiles: unmeasured.
- Test execution: no tests were run in this documentation pass.
- Production eligibility: none of the 27 is certified by this audit.

---

## 1. Shared execution contract — source-confirmed behavior

### 1.1 Declaration

`CapabilitySpec` currently contains:
- `capability_id`
- `description`
- `loader`
- `required_fields` (tuple of field names)
- `version`

It does not contain typed input/output schema, nullability, defaults, units, value bounds, dependency IDs, import phase, complexity limits, output limits, resource profile, executor class, concurrency policy, cancellation policy, idempotency, oracle identity or test-evidence references.

### 1.2 Execution order

The inspected `execute()` path:
1. Validates capability ID is non-empty text.
2. Validates payload is a dictionary.
3. Checks disabled state and resolves the declared spec.
4. Checks only whether required field names are present.
5. Loads and caches the handler callable on first use.
6. Calls the handler synchronously in the current process.
7. Catches handler exceptions and returns only the exception type.
8. Requires the handler result to be a dictionary with boolean `ok`.
9. Wraps the result with subject/capability IDs and versions.

This is a useful local capability lifecycle, but it is not a complete runtime admission boundary. It does not reserve measured resources, enforce a deadline, isolate native code, hard-kill execution, cap serialized output, or attach a dependency/oracle receipt.

### 1.3 Concurrency and failure implications

The engine uses an `RLock` around declaration/loading/state changes, then calls the handler after leaving the lock. This avoids holding the engine lock throughout a computation, but it does not itself bound concurrent calls to the same handler. The handler cache is process-local. A timeout in an outer request layer cannot be assumed to terminate a synchronous handler already executing in the same process.

---

## 2. Direct capability inventory — exact handler contracts

The table distinguishes the descriptor's required keys from the handler's actual behavior. “Output” lists the stable top-level fields visible in the successful return path; error shapes are summarized separately.

| Subject / capability | Handler | Declared required keys | Source-confirmed input behavior | Successful output contract |
|---|---|---|---|---|
| Astronomy / `kepler_orbital_period` | `_kepler_period` | `semi_major_axis_au`, `central_mass_solar` | Converts both to float; rejects booleans, non-finite values and values <= 0. No explicit upper magnitude bound. | `orbital_period_seconds`, `orbital_period_days`, `orbital_period_years`, `model` |
| Bangla / `text_profile` | `_text_profile` | `text` | Non-empty string, max 20,000 Python characters. Counts Bengali Unicode-block runs and sentence delimiters; not linguistic morphology. | `bangla_word_count`, `sentence_count`, `unique_word_count`, `bangla_character_count`, `method` |
| Biology / `dna_sequence_analysis` | `_sequence_analysis` | `sequence` | Requires string; uppercases, removes whitespace, maps U to T; max 2,000,000 normalized characters; alphabet A/C/G/T/N only. | `length_bases`, `base_counts`, `known_bases`, `ambiguous_bases`, `gc_percent_of_known_bases`, `complement`, `reverse_complement`, `rna_transcript`, `assumptions` |
| Chemistry / `molecule_analysis` | `_rdkit` | `smiles` | Coerces supplied value to string, strips it, then checks non-empty and max 10,000 characters; calls RDKit `MolFromSmiles`; default parser sanitization applies. | `canonical_smiles`, `formula`, `molar_mass_g_mol`, `atom_count`, `bond_count`, `tool` |
| Chemistry / `reaction_balance` | `_chempy` → `_balance_internal` fallback | `reactants`, `products` | Lists/tuples, each side non-empty, total species <= 24; ChemPy path stringifies and deduplicates formulas. Internal path parses formula strings <= 120 chars, nested-group depth <= 32 and atom multiplier 1..100,000. | `reactants`, `products`, `coefficients`, `elements`, `tool`, `verification` (internal fallback); ChemPy success returns reactants/products/tool |
| Chemistry / `chemical_equilibrium` | `_cantera` | `temperature_k`, `pressure_atm`, `composition` | Mechanism allowlist: `gri30.yaml`, `h2o2.yaml`, `air.yaml`; positive finite T/P; composition string must be non-empty. No explicit composition length or magnitude bounds in handler. | `temperature_k`, `pressure_pa`, `mole_fractions`, `tool` |
| Computer Science / `python_static_analysis` | `analyze_python_source` | `code` | Non-empty source string <= 100,000 chars. Calls `ast.parse`; afterwards iterative walk caps AST nodes at 20,000; reports at most 200 functions/classes. | `valid_syntax`, `syntax_error` (invalid syntax path), `metrics`, `imports`, `functions`, `functions_truncated`, `classes`, `findings`, `risk_summary`, `analysis_scope` |
| Economics / `market_equilibrium` | `_equilibrium` | `demand_intercept`, `demand_slope`, `supply_intercept`, `supply_slope` | Rejects booleans/non-finite values; demand slope > 0, supply slope >= 0. No explicit magnitude limits. Rejects negative equilibrium price/quantity and invalid derived surplus. | `equilibrium_price`, `equilibrium_quantity`, `demand_at_equilibrium`, `supply_at_equilibrium`, `consumer_surplus`, `producer_surplus`, `supply_intercept_price`, `demand_choke_price`, `model` |
| Economics / `price_elasticity` | `_elasticity` | `quantity_initial`, `quantity_final`, `price_initial`, `price_final` | Positive finite values; prices must differ; uses midpoint/arc elasticity. No explicit magnitude limits. | `arc_price_elasticity`, `classification`, `method` |
| Electronics / `ohms_law` | `_ohms_law` | `voltage_v`, `current_a`, `resistance_ohm` | Exactly two values must be non-null; rejects booleans/non-finite values; supplied resistance must be positive; derived resistance must also be positive. Descriptor currently requires all three keys to be present, so omitted unknown fields fail before handler. | `voltage_v`, `current_a`, `resistance_ohm`, `equation`, `model` |
| English / `text_profile` | `_text_profile` | `text` | Non-empty string <= 20,000 chars. Lexical regex counts words/sentences. If spaCy imports and caller supplies a model name <= 80 chars, calls `spacy.load(model_name)` for that request. | spaCy path: `word_count`, `sentence_count`, `token_count`, `entities`, `nlp_model`; fallback: `word_count`, `sentence_count`, `average_words_per_sentence`, `unique_word_count`, `method` |
| Geography / `great_circle_distance` | `_distance` | `lat1`, `lon1`, `lat2`, `lon2` | Coordinates converted to float; booleans/non-finite/out-of-range values rejected; latitude [-90,90], longitude [-180,180]. Uses spherical haversine and mean Earth radius. | `great_circle_distance_m`, `great_circle_distance_km`, `initial_bearing_deg`, `model` |
| Geography / `spherical_polygon_area` | `_polygon_area` | `coordinates` | List/tuple of 3..10,000 [lat,lon] pairs; validates coordinates; closes ring if needed; rejects fewer than 3 distinct vertices and adjacent duplicates. No self-intersection/topology validation. | `area_m2`, `area_km2`, `model` |
| ICT / `base_conversion` | `_convert` | `value`, `source_base`, `target_base` | Stringifies and strips all three values; numeral <= 4,096 chars; bases only 2,8,10,16; digit regex must match source base; nonnegative integer only. | `decimal`, `result`, `source_base`, `target_base` |
| ICT / `truth_table` | `_truth` | `operator` | Uppercases operator and permits AND/OR/NOT/XOR/NAND/NOR/XNOR; fixed 2 or 4 rows. | `operator`, `rows` |
| ICT / `boolean_expression_truth_table` | `_expression_truth` | `expression` | String length <= 160; operator words translated; restricted character set; AST parsed in eval mode; implementation applies node and variable caps (recorded in Batch 6). | `variables`, `rows`, `expression` (exact response fields should be pinned in the next test/schema reconciliation) |
| Mathematics / `linear_equation` | `_solve` → `SymbolicMathExecutor.solve` | `equation` | Handler requires text; executor normalizes symbols and accepts restricted arithmetic AST; 160-char expression, combined AST node cap 128, degree <= 4, numeric literal magnitude <= 10^9. SymPy imported eagerly by executor module. | `equation`, `degree`, `standard_form`, `solutions`, `verified_solutions`, `verification`, `method`, `solver_status`, `scope` |
| Music / `midi_pitch_frequency` | `_midi_pitch` | `midi_note` | MIDI note must be integer 0..127; tuning `concert_a_hz` defaults to 440 and must be positive finite. No practical tuning upper/lower range. | `midi_note`, `note_name`, `frequency_hz`, `concert_a_hz`, `formula` |
| Physics / `projectile_motion` | `_projectile` | `speed_m_s`, `angle_deg` | Optional gravity defaults 9.80665 and initial height 0; rejects bool/non-finite; speed >= 0, gravity > 0, height >= 0, angle 0..90. No magnitude caps. | `model`, `horizontal_velocity_m_s`, `vertical_velocity_m_s`, `flight_time_s`, `horizontal_range_m`, `maximum_height_m`, `gravity_m_s2` |
| Physics / `linear_kinematics` | `_kinematics` | `initial_velocity_m_s`, `acceleration_m_s2`, `time_s` | Rejects bool/non-finite; time >= 0; no magnitude caps. Derived non-finite values rejected. | `initial_velocity_m_s`, `acceleration_m_s2`, `time_s`, `final_velocity_m_s`, `displacement_m`, `average_velocity_m_s`, `equations`, `assumption` |
| Physics / `work_and_energy` | `_work_energy` | `force_n`, `displacement_m`, `mass_kg`, `speed_m_s` | Optional angle defaults 0; rejects bool/non-finite; displacement >= 0, mass > 0, speed >= 0. Force and angle magnitude/range are not bounded. | `work_j`, `kinetic_energy_j`, `work_angle_deg`, `assumptions` |
| Statistics / `descriptive_statistics` | `_describe` | `values` | List/tuple of 1..100,000; rejects bool and non-finite; float conversion; sorts values; calculates mean/median/modes/quartiles/variance/stddev. | `n`, `mean`, `median`, `modes`, `minimum`, `maximum`, `range`, `first_quartile`, `third_quartile`, `interquartile_range`, population/sample variance and stddev, `quartile_method` |
| Statistics / `frequency_table` | `_frequency` | `values` | Same 1..100,000 finite numeric list; output cardinality can reach the number of unique values. | `total`, `table` (value, frequency, relative_frequency rows) |
| Statistics / `pearson_correlation` | `_correlation` | `x`, `y` | Two finite numeric lists, each 2..100,000; equal length; rejects constant variables. | `n`, `pearson_r`, `population_covariance`, `interpretation_limit` |
| Statistics / `probability_distribution` | `_probability_distribution` | Engine declaration requires `distribution`; handler also consumes `operation`, `parameters`, optional `x`/`q`, optional `confidence_level` | SciPy allowlist of distributions/operations; parameter names are allowlisted; scalar/list evaluation arguments 1..10,000; finite checks and distribution-specific positivity/integer/probability checks. No uniform magnitude cap for integer/shape parameters is established. | Depending on operation: `moments`, `interval`, or `input` + `value`, plus `distribution`, `kind`, `operation` where relevant, `parameters`, `tool` |
| Statistics / `hypothesis_test` | `_hypothesis_test` | Engine declaration requires `test`; handler consumes test-specific fields, optional `alternative`, optional `confidence_level` | SciPy test allowlist. Numeric samples use 2..100,000 helper; group tests allow 2..100 groups but per-group limits are applied independently; exact aggregate cap is not established. Some count-table branches use integer/nonnegative checks. | `test`, test statistic field, `p_value`, `alternative`, `sample_sizes`, `interpretation`, `tool`, `tool_version`; optional df/CI |
| Statistics / `one_sample_t_test` | `_one_sample_t_test` | Engine declaration requires `values`, `population_mean`; handler accepts optional `alternative`, `confidence_level` | 2..100,000 finite values; rejects bool population mean; alternative is two-sided/less/greater; confidence 0.5..1; SciPy imported on call. | `test`, `n`, `sample_mean`, `null_hypothesis_mean`, `t_statistic`, `degrees_of_freedom`, `p_value`, `alternative`, `confidence_level`, `confidence_interval`, `cohens_d`, `interpretation_limit`, `tool`, `tool_version` |

**Output-schema note:** where the table marks operation-dependent or “pin exact response fields”, the source return branches are not one single fixed shape. The future schema must use a discriminated union or operation-specific result schema; do not flatten branch variants into an inaccurate universal output type.

---

## 3. Critical validation and correctness gaps

### 3.1 Parse-before-node-cap in Python static analysis

Source order:
- reject source longer than 100,000 characters;
- call `ast.parse()`;
- walk the resulting AST and reject after 20,000 nodes;
- catch parser `ValueError`, `MemoryError`, `RecursionError`.

The node cap cannot prevent parser allocation/recursion because it runs after parsing. Python's AST documentation explicitly warns that sufficiently large or complex input may exhaust stack depth and crash the interpreter; it also notes memory exhaustion and excessive CPU risks for untrusted input. Therefore a character cap and post-parse node cap are not a complete hostile-input boundary.

**Required evidence/design response (not implemented):**
- run untrusted AST parsing inside a killable process with OS/container memory and CPU limits;
- reject request bytes before decoding/parsing and apply a conservative nesting/structure preflight where safe;
- test deeply nested expressions, nested brackets, long chains, huge literals, many declarations and malformed inputs against the exact Python version;
- prove the worker is terminated after timeout and does not share the API process failure domain;
- keep the product claim precise: static source inspection, not safe-code certification or code execution.

### 3.2 English spaCy model selection and load amplification

The caller controls `spacy_model` (string <= 80 chars). The handler invokes `spacy.load(model_name)` for each request path that includes it. The source comment prohibits implicit downloads, but does not prove that the model is pre-approved, preloaded, cached, memory-bounded or available in the target image.

**Required response (not implemented):**
- map public model IDs to a static allowlist of provisioned artifacts;
- resolve only through a trusted model registry, never arbitrary paths/package names;
- warm and load in a bounded worker lifecycle, not on every API request;
- record model package/version/artifact digest and readiness;
- cap input bytes, token count, entity count and serialized output bytes;
- use a model-specific concurrency limit based on measured RSS;
- ensure lexical fallback is explicit in the result so consumers do not confuse it with NLP analysis.

### 3.3 Chemistry native execution

**RDKit:** source checks SMILES length only after string coercion and then invokes `Chem.MolFromSmiles`. RDKit's parser performs sanitization by default, including chemical-structure checks and computed-property generation. Therefore parser complexity is not represented by raw input length alone. Need max atoms/bonds/rings after parse, parser/sanitization timing, output bytes, native crash containment and target-image import evidence.

**ChemPy/SymPy reaction balancing:** the ChemPy branch and SymPy fallback are separate implementations. The response must preserve solver identity. The fallback bounds formula text, nesting and species count but creates a symbolic matrix and computes its nullspace; matrix dimensions and integer coefficient growth need profiling. A post-solve independent atom recount should be an explicit test/oracle, not inferred from the returned `verification` string. The current code's internal solver constructs coefficients from the nullspace but does not visibly perform a separate post-return atom recount.

**Cantera:** the handler restricts mechanism filenames, which is a useful path-control boundary. It still accepts caller-provided composition text without an explicit length cap, constructs `ct.Solution(mechanism)`, sets TPX, and calls `equilibrate("TP")` with library defaults. Cantera's documented equilibrium method is iterative and exposes controls such as solver, relative tolerance, max steps and max iterations. The handler does not explicitly set those controls or a wall deadline. Validate mechanism-specific species, composition syntax/length, T/P physical range, convergence status, returned species count and output bytes; measure cold mechanism load and equilibrium solve separately.

### 3.4 Statistics aggregate complexity

- `_numeric_list` converts each element to float and allows up to 100,000 values.
- Descriptive statistics sorts the list and creates a squared-deviation list.
- Correlation materializes x, y, dx and dy arrays.
- Frequency table output may contain one row per unique numeric value.
- Distribution evaluation permits up to 10,000 arguments but does not establish a general bound on every SciPy shape/integer parameter.
- Group-based hypothesis tests may multiply the per-group maximum by the number of groups.

The correct control is not one generic “100k” limit. Add operation-specific maximum total elements, maximum groups, maximum rows/columns, output rows/bytes, numeric magnitude and parameter range. Measure memory on aggregate worst-valid input. For SciPy, validate every parameter against a distribution-specific safe domain and test extreme integer values before production admission.

### 3.5 Numeric magnitude and physical semantics

Several scalar engines reject non-finite values and check derived outputs, but accept very large finite inputs. This is insufficient as a domain contract:
- finite input can cause expensive big-integer/native operations or overflow during intermediate arithmetic;
- a finite result can still be physically meaningless because units, model assumptions or plausible domain ranges are absent;
- post-computation finiteness checks do not prevent CPU/RSS amplification before the check.

Each field needs a documented unit, sign policy, physical/economic range where justified, derived-range policy and independent reference vectors. Do not invent “realistic” universal ranges; derive them from the educational scope and explicit model assumptions.

### 3.6 Geography polygon semantics

The polygon implementation is O(n) in supplied vertices and caps the list at 10,000. It validates coordinates and adjacent duplicates but does not visibly check self-intersection, ring topology, orientation, holes, antimeridian interpretation or pole-enclosing semantics. The spherical area formula is not a general GIS polygon validity engine. Tests need authoritative geodesic vectors plus invalid-topology cases; the API must state whether only simple, single-ring polygons are supported.

### 3.7 DNA output amplification

At the 2,000,000-base input cap, the handler normalizes a sequence and returns complement, reverse-complement and RNA transcript strings. These outputs are each proportional to input length, and the implementation calls `sequence.translate(complement)` more than once. A 2 MB input therefore produces several MB of response strings before JSON overhead. Benchmark peak RSS and output bytes at max input; consider whether the product needs all derived full sequences in every response or should make them selectable. No change is authorized by this audit.

---

## 4. Source-level complexity classification (not resource measurement)

| Capability family | Algorithmic work visible in source | Dominant unresolved bound |
|---|---|---|
| Scalar formula tools (Kepler, Physics, Economics, Ohm, MIDI) | Constant-time arithmetic | Numeric magnitude, intermediate overflow and semantic range |
| Text profiles | Linear scans plus token/list/set construction | Input chars, token cardinality, model load, entity output |
| DNA sequence | Linear scans/transforms; multiple full-length allocations | Peak RSS and output amplification |
| Chemistry molecule parse | Native parser/sanitizer | Atoms/bonds/rings, native memory/time, process termination |
| Chemistry reaction balance | Formula parsing + matrix construction + nullspace | Element/species matrix, coefficient growth, solver timeout |
| Cantera equilibrium | Mechanism load + iterative solver | Mechanism complexity, convergence, max iterations, native RSS |
| Python AST analysis | Parse + AST traversal + per-function traversal | Parser pre-allocation/stack, nested structure, total findings |
| Geography polygon | Linear vertex validation and area accumulation | 10k-vertex latency and geometric validity semantics |
| ICT Boolean expression | Parse + truth-table enumeration | AST nesting, variable count, row count/output bytes |
| Statistics | Sorting/hash counting/vectorized SciPy calls | Aggregate input elements, unique values, groups, parameter magnitude |

These are source-level complexity observations. They do not provide CPU-time or memory measurements and do not assign execution class A–E.

---

## 5. Independent oracle requirements for direct capabilities

The oracle implementation must be separately versioned and must not call the handler under test as its own expected-value generator.

| Capability family | Minimum oracle evidence |
|---|---|
| Kepler | Independently calculated two-body reference vectors with unit-conversion checks and scaling invariants |
| Bangla / English text profile | Hand-labelled mixed-script corpus; Unicode normalization, punctuation, combining marks, apostrophes, abbreviations and empty-token cases |
| DNA | Independent sequence counter/complement implementation; IUPAC alphabet policy; reverse-complement and GC invariants |
| RDKit molecule analysis | Curated canonical SMILES/formula/molar-mass references from an independent chemistry source; atom/bond invariants; invalid and sanitization edge cases |
| Reaction balancing | Independently recount every element on both sides; curated reactions with multiple valid solutions and ambiguous/nullspace cases; run both ChemPy and fallback separately |
| Cantera equilibrium | Versioned reference states/mechanisms and independent thermodynamic invariants; verify element conservation and near-zero net reversible reaction rates where applicable |
| Python static analysis | Hand-labelled source corpus with rule-specific expected findings; compare to established tools only where rule definitions match; include parser stress cases |
| Economics | Independently calculated linear equilibrium, surplus and midpoint elasticity fixtures; explicit units and sign conventions |
| Ohm's law | Algebraic reference vectors for each missing variable; negative current/voltage convention and zero-current rejection |
| Geography | Trusted geodesic vectors; antimeridian, pole, orientation, self-intersection and degenerate polygon cases |
| ICT | Separately implemented Boolean evaluator and truth-table truth vectors; exhaustive equivalence over all supported variables |
| Mathematics | Exact rational polynomial fixtures; independent substitution and separate CAS cross-check; repeated/complex/no-real-root semantics |
| Music | Independent equal-temperament reference vectors at MIDI 0, 69, 127 and non-default A4 tuning |
| Physics | Textbook/reference vectors with dimensional analysis and limiting cases (zero speed, vertical launch, zero height, zero time) |
| Statistics | Independently computed reference datasets plus SciPy version-pinned comparisons; quartile convention, tie/mode behavior, variance convention, constant vectors, tails and multiple-test assumptions |

Oracle strategies are specified, not yet implemented or run.

---

## 6. Runtime Admission requirements derived from this pass

Before any direct capability is admitted to public production execution, its evidence record must contain:
1. Fully qualified capability identity and exact handler symbol/source digest.
2. Typed input schema including nullable/conditional fields, units, defaults, enum sets and cross-field constraints.
3. Output schema, including operation-specific variants, max rows/items and max serialized bytes.
4. Per-operation complexity bounds, including aggregate limits for nested groups/arrays.
5. Static reviewed dependency map, exact lock/native asset digest, import timing and target readiness probe.
6. Independent oracle ID, fixture digest, tolerance policy and latest successful oracle run.
7. Test run commit/environment and boundary, invalid, malformed, property/metamorphic and stress test evidence.
8. Benchmark data for normal, max-valid and pathological-valid inputs: wall time, CPU, peak RSS, output bytes, cold/warm, concurrency.
9. Execution placement and enforceable deadline/cancellation semantics; native or parser-risk paths require a killable process boundary.
10. Risk owner, kill switch, evidence expiry/revalidation triggers and release approval.

### Prioritized closure

- **P0:** isolate untrusted Python AST parsing; close spaCy model allowlist/load policy; establish native Chemistry process boundary and test plan; add aggregate Statistics limits; cap output bytes.
- **P1:** define full typed schema and conditional-field semantics; resolve Ohm's law descriptor mismatch; define geography polygon topology policy; add domain magnitude/unit bounds.
- **P1:** independently verify reaction balance and Cantera equilibrium invariants; split RDKit/ChemPy/Cantera readiness from package discoverability.
- **P2:** run target-image benchmarks and assign A–E execution classes from evidence, not intuition.

---

## 7. External technical references

- OWASP API Security Top 10, API4:2023 — unrestricted resource consumption; recommends limits on CPU, memory, processes, request dimensions and interaction frequency: https://api-security.owasp.org/editions/2023/en/0xa4-unrestricted-resource-consumption/
- Python `ast` documentation — parser/AST caveats, including stack-depth, memory and CPU exhaustion risks for complex untrusted input: https://docs.python.org/3/library/ast.html
- RDKit Book — molecule parsing performs sanitization by default and derives structural properties: https://www.rdkit.org/new_docs/RDKit_Book.html
- Cantera 3.2 Python tutorial — equilibrium operation and checking near-zero net rates of progress: https://cantera.org/stable/userguide/python-tutorial.html
- Cantera 3.2 thermodynamic API — equilibrium solver options and iteration controls: https://cantera.org/stable/python/thermo.html

External references support the risk model; they do not prove MindLoom's installed package versions or target deployment readiness.

---

## 8. Audit limitations and next batch

This pass inspected direct engine handlers and their declarations. It did not:
- execute tests or benchmarks;
- verify target image imports or native library compatibility;
- exhaustively inspect all 31 shared-helper functions;
- complete the repository-wide document/OCR, rendering, accessibility and audio import/call-site graph;
- implement a schema, process worker, resource limiter or any code fix;
- approve a capability for production.

**Next batch:** audit all 31 shared-helper handlers individually for exact required/optional keys, nullability, units, formula conventions, edge behavior, output cardinality and aggregate complexity. After that, complete non-capability subsystem import/call-site mapping (documents/OCR, rendering, accessibility and audio), then build the 58-row oracle implementation tracker.

**Current conclusion:** the 27 direct capability declarations are not equivalent to 27 complete typed contracts. Several have significant source-level gaps that must be closed before Runtime Admission can be finalized. All remain unmeasured for target CPU/RSS/latency and uncertified for production.
