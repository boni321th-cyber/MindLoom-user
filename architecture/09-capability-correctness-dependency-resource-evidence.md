# 09 — Capability Correctness, Dependency & Resource Evidence Matrix

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** Capability Evidence Closure  
**Document ID:** MINDLOOM-CAPABILITY-EVIDENCE-009  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — source audit and evidence plan; not approved for implementation  
**Parent documents:** 00 Architecture Plan; 04 Runtime Execution Contract; 05 Claim Verification and Lesson Release; 07 Capability Runtime; 08 Capability Dependency and Readiness Matrix  
**Baseline repository:** `boni321th-cyber/MindLoom-user`  
**Baseline branch:** `docs/mindloom-architecture-plan`  
**Baseline commit:** `31f4ab660ee5e29687e2217ecb0140e87c10d1fc`  
**Change type:** Documentation only. No application code, dependency, test, database, merge or deployment changed.

> This document distinguishes declaration, execution, test presence, independent correctness, dependency readiness, bounded input, measured resources and production admission. A capability is not production-ready merely because it is registered or returns `ok=True`.

---

## 0. Executive decision

The repository inventory declares 58 domain-specific capability IDs across 25 Subject Engines. The source/test audit establishes the following:

| Evidence dimension | Current finding | Meaning |
|---|---|---|
| Declaration inventory | 58 IDs identified | Registration is established, not correctness |
| Common execution matrix | 55 distinct IDs represented in `test_subject_engine_capability_matrix.py` | A route/handler execution fixture exists for those IDs |
| Remaining IDs | `molecule_analysis`, `chemical_equilibrium`, `one_sample_t_test` | The first two were not found in the common matrix; the last has a separate direct-engine test |
| Shared-helper test references | All 31 IDs appear in `test_cross_discipline_capabilities.py` | Each is referenced by a domain-focused test module |
| Chemistry adapter evidence | RDKit and Cantera handlers exist; dedicated capability test evidence not established in this targeted audit | Dependency presence and real chemistry correctness remain unverified |
| Independent oracle registry | No canonical per-capability oracle registry or oracle-run record established | Existing expected-value assertions are not automatically independent evidence |
| Resource profiles | Existing input limits exist for some handlers; CPU, peak memory, latency and concurrency profiles are not established for all 58 | No numeric resource admission limits can be approved yet |
| Dependency readiness | Import edges are known for a small set; package discoverability metadata is inventory-only | `find_spec` is not a successful adapter health check |

**Current status: none of the 58 capabilities is certified production-ready by this evidence review.** This is not a statement that every handler is incorrect. It means the required evidence package has not been demonstrated.

### 0.1 Evidence states (normative)

Use independent fields; do not compress them into a single ambiguous `ready` boolean.

- `DECLARED`: stable capability ID and owner exist.
- `HANDLER_MAPPED`: exact callable and source path are known.
- `EXECUTION_TEST_PRESENT`: a test invokes the capability through a meaningful path.
- `CONTRACT_TESTED`: valid, invalid, boundary and malformed inputs are tested.
- `ORACLE_VERIFIED`: output agrees with a separately implemented or authoritative reference over a documented test set.
- `DEPENDENCY_READY`: exact pinned dependency imports and the actual adapter performs a health/smoke operation in the target environment.
- `BOUNDS_ENFORCED`: explicit limits exist for input shape, count, length, nesting, numeric magnitude and output size as relevant.
- `RESOURCE_MEASURED`: repeatable CPU, wall-time, peak-memory and concurrency measurements exist on the target runtime.
- `ISOLATION_APPROVED`: execution class and containment controls have been justified by the threat/resource model.
- `PRODUCTION_ELIGIBLE`: all mandatory evidence for the capability's risk tier has passed and is current.

A capability can be `EXECUTION_TEST_PRESENT` while `ORACLE_VERIFIED=NO`, or `DEPENDENCY_READY=NO`. Such a capability must not be promoted by inference.

### 0.2 Evidence record schema

Each capability's canonical manifest/evidence record should eventually include:

| Field | Required content |
|---|---|
| Identity | `capability_id`, subject owner, handler symbol, source path, implementation version |
| Input contract | JSON schema, required/optional fields, type rules, units, finite-number rules, defaults |
| Complexity contract | Max bytes/chars, item count, dimensions, AST nodes/depth, variable count, reaction species, output rows/points |
| Dependency graph | Direct/transitive packages, pinned versions, import mode, native assets, licence, startup/readiness check |
| Correctness | Oracle ID/version, reference fixtures, deterministic/property/metamorphic tests, tolerances, known limitations |
| Test evidence | Test path, test names, test-run commit, runtime/environment, result, coverage category |
| Resource evidence | CPU time, wall latency p50/p95/p99, peak RSS, output bytes, concurrency, cold/warm behaviour |
| Execution policy | A–E class, timeout, cancellation semantics, process boundary, concurrency slot, retry/idempotency |
| Governance | risk tier, evidence expiry/revalidation triggers, owner, approval state, disable state |

No resource number may be invented to fill an empty field. Use `UNMEASURED` until benchmark evidence is captured.

---

## 1. Repository-wide test-reference audit

### 1.1 Direct capability matrix

The common 55-case matrix contains one execution fixture for every direct capability except the two Chemistry adapters and the separately tested SciPy one-sample t-test. The separate direct-engine test for `one_sample_t_test` is in `tests/test_subject_engine_batch.py`.

| Subject | Capability | Test-reference status | Independent oracle status |
|---|---|---|---|
| Astronomy | `kepler_orbital_period` | Common execution fixture; additional subject-engine test | Not established as an oracle suite |
| Bangla | `text_profile` | Common execution fixture; additional subject-engine test | Not established |
| Biology | `dna_sequence_analysis` | Common execution fixture | Not established |
| Chemistry | `molecule_analysis` | No dedicated capability test established in targeted audit | Not established |
| Chemistry | `reaction_balance` | Common execution fixture | Not established; test should independently recount atoms |
| Chemistry | `chemical_equilibrium` | No dedicated capability test established in targeted audit | Not established |
| Computer Science | `python_static_analysis` | Common fixture plus dedicated `test_python_static_analysis.py` | Not established; security finding taxonomy needs independent fixtures |
| Economics | `market_equilibrium` | Common execution fixture | Not established |
| Economics | `price_elasticity` | Common execution fixture | Not established |
| Electronics | `ohms_law` | Common fixture plus subject-engine test | Not established |
| English | `text_profile` | Common fixture plus subject-engine test | Not established |
| Geography | `great_circle_distance` | Common fixture plus `test_geography_engine.py` | Not established as an independent geodesic oracle |
| Geography | `spherical_polygon_area` | Common fixture plus `test_geography_engine.py` | Not established as an independent geodesic oracle |
| ICT | `base_conversion` | Common execution fixture | Not established |
| ICT | `truth_table` | Common execution fixture | Not established |
| ICT | `boolean_expression_truth_table` | Common execution fixture | Not established |
| Mathematics | `linear_equation` | Common fixture; symbolic solver has dedicated tests | Solver checks are not yet a separately governed oracle suite |
| Music | `midi_pitch_frequency` | Common fixture plus subject-engine test | Not established |
| Physics | `projectile_motion` | Common execution fixture | Not established |
| Physics | `linear_kinematics` | Common execution fixture | Not established |
| Physics | `work_and_energy` | Common execution fixture | Not established |
| Statistics | `descriptive_statistics` | Common execution fixture | Not established |
| Statistics | `frequency_table` | Common execution fixture | Not established |
| Statistics | `pearson_correlation` | Common execution fixture | Not established |
| Statistics | `probability_distribution` | Common execution fixture | Not established |
| Statistics | `hypothesis_test` | Common execution fixture; statistical test-family tests also exist | Partial reference-library use; independent oracle governance not established |
| Statistics | `one_sample_t_test` | Separate direct-engine test in `test_subject_engine_batch.py`; not in common 55-case matrix | SciPy is the implementation dependency, not an independent oracle |

### 1.2 Shared-helper capability matrix

All 31 shared-helper capability IDs are referenced in `tests/test_cross_discipline_capabilities.py`. That file contains numerical expected-value checks and invalid-input cases for multiple capabilities. This is stronger than a route-only smoke test, but it does not by itself establish an independently maintained oracle suite for every domain.

| Subject | Capability IDs | Test-reference status | Oracle gap |
|---|---|---|---|
| Accounting & Finance | `financial_ratios`, `straight_line_depreciation`, `cash_conversion_cycle` | All three IDs referenced in cross-discipline tests; common matrix also covers all three | Independently calculated reference fixtures and accounting-definition variants not governed |
| Arts & Design | `color_contrast`, `hsl_color_harmony`, `palette_contrast_audit` | All three referenced; common matrix covers all three | WCAG reference vectors and colour-space edge fixtures need a versioned oracle set |
| Business Management | `break_even_analysis`, `unit_economics`, `discounted_cash_flow`, `inventory_turnover` | All four referenced; common matrix covers all four | Independently calculated finance fixtures, timing conventions and zero/negative edge semantics need formalization |
| Engineering | `axial_member_analysis`, `simply_supported_beam_center_load`, `thermal_expansion` | All three referenced; common matrix covers all three | Dimensional-analysis oracle, textbook/reference cases and assumption-boundary review required |
| Health & Sports Science | `session_training_load`, `weekly_training_load_summary` | Both referenced; common matrix covers both | Formula reference and non-diagnostic scope tests required; no clinical validation implied |
| History | `chronology_audit`, `timeline_interval_analysis` | Both referenced; common matrix covers both | Calendar edge cases and chronology invariants required; source truth is outside these calculations |
| Law | `legal_citation_completeness`, `irac_structure_check` | Both referenced; common matrix covers both | These are structural checks, not legal correctness; jurisdiction-specific legal oracle cannot be inferred |
| Philosophy & Ethics | `argument_structure`, `propositional_truth_table`, `propositional_argument_validity` | All three referenced; common matrix covers all three | Truth-table outputs need an independent truth-table evaluator/reference set; natural-language argument structure has no simple numeric oracle |
| Political Science | `dhondt_seat_allocation`, `largest_remainder_allocation`, `voter_turnout` | All three referenced; common matrix covers all three | Tie-break rules, apportionment reference fixtures and count invariants need formalized oracle cases |
| Psychology | `likert_scale_score`, `cronbach_alpha`, `z_score_standardization` | All three referenced; common matrix covers all three | Statistical formula oracle plus scale semantics, missing-data policy and interpretation boundaries required |
| Sociology & Anthropology | `categorical_crosstab`, `shannon_diversity`, `gini_coefficient` | All three referenced; common matrix covers all three | Independent reference calculations, normalization conventions and zero/empty population policy required |

### 1.3 What the current tests do and do not prove

**They do establish:**
- A broad set of 55 domain capability IDs can be invoked through the common route in test fixtures.
- The 31 shared-helper capabilities have a domain-specific test module with direct ID references.
- Several capabilities have input rejection and expected-value assertions.
- The Chemistry reaction balancer, Python static analyzer, Geography calculations, symbolic math executor and Statistics family have additional targeted test files.

**They do not establish:**
- Every handler was tested on the current target Python/runtime and dependency lock.
- Every expected value was generated independently from the implementation.
- Correctness across the full declared input domain or adversarial/pathological inputs.
- CPU, memory, output-size, concurrency, cold-start or tail-latency bounds.
- Native-library compatibility in the production deployment image.
- Safe hard cancellation of a running computation.
- That a passing unit test alone makes a capability safe for public multi-tenant execution.

No tests were run as part of this documentation audit. This is a source-reference audit, not a new CI result.

---

## 2. Input-complexity and resource evidence

### 2.1 Source-confirmed bounds and important gaps

The following are source-level observations, not production-approved resource limits.

| Capability / family | Source-confirmed input constraint | Resource interpretation / missing evidence |
|---|---|---|
| `biology:dna_sequence_analysis` | Sequence length capped at 2,000,000 bases; alphabet A/C/G/T/N after U→T normalization | Linear scans plus complement/reverse-complement allocations; benchmark peak memory and output bytes at max input before retaining this bound |
| `computer_science:python_static_analysis` | Source text capped at 100,000 characters in the dedicated test; AST-based analysis | Parse/tree size and pathological nesting need explicit node/depth caps; this is static analysis, not sandbox execution |
| `ict:boolean_expression_truth_table` | Expression length 160 chars; AST node count 128; 1–8 single-letter variables | Output rows grow exponentially; max 8 variables means 256 rows, but output serialization and parser depth still need measurement |
| `ict:base_conversion` | Input numeral length capped at 4,096 characters; bases limited to 2/8/10/16 | Big-integer conversion cost and response size need measurement; numeric digit length is the effective complexity control |
| `chemistry:molecule_analysis` | SMILES string length capped at 10,000 characters | RDKit native parsing cost and memory are not bounded by string length alone; needs native-library benchmark and process isolation assessment |
| `chemistry:reaction_balance` | Combined reactant/product count capped at 24; formula length capped at 120; nesting depth capped at 32; atom multiplier capped at 100,000 | SymPy nullspace complexity can grow sharply with matrix dimensions and coefficient structure; 24 species is not a demonstrated safe CPU bound |
| `chemistry:chemical_equilibrium` | Mechanism allowlist is restricted to `gri30.yaml`, `h2o2.yaml`, `air.yaml`; positive finite temperature/pressure required | Composition string and thermodynamic range need explicit limits; Cantera mechanism size and convergence cost need measured bounds |
| `statistics` numeric-list helper | Shared numeric-list helper accepts up to 100,000 values | This maximum is not automatically appropriate for every statistic; each operation needs output/algorithm-specific limits and memory tests |
| `cross_discipline_capabilities.py` text helper | Shared text helper defaults to 240 characters | This helper's text cap does not constrain numeric arrays or every capability's collection fields |
| `cross_discipline_capabilities.py` numeric helper | Rejects booleans and non-finite numbers; individual handlers set field-specific min/max/strict bounds | No single global numeric range exists; each handler needs explicit units, magnitude and derived-overflow tests |
| `shared:safe_arithmetic` | Existing executor rejects long expressions and excessive exponent in its own tests | Need AST node/depth, integer bit-length, exponentiation, numeric magnitude and evaluation-time budget evidence |
| `shared:symbolic_math` / `mathematics:linear_equation` | Symbolic solver limits equation grammar/degree and rejects unsupported forms | Degree limit alone does not bound parsing/solver cost; enforce expression length/node/depth and measure cold/warm SymPy execution |
| `shared:graph_engine` | NumPy/SymPy graph path is declared; exact universal input/output caps not established in this audit | Bound points, sample count, expression size, render payload and response bytes; benchmark memory and output amplification |
| Other direct formula capabilities | Numeric finite checks exist in multiple handlers; exact per-handler ranges vary | Do not inherit a generic numeric limit. Audit each handler's actual contract and derived arithmetic before admission |

### 2.2 Resource profile: all 58 remain unmeasured

No per-capability benchmark evidence was found in the inspected matrix sufficient to assign CPU/memory/concurrency admission values. Therefore:

- CPU profile: `UNMEASURED` for all 58.
- Peak RSS: `UNMEASURED` for all 58.
- p50/p95/p99 wall latency on target deployment: `UNMEASURED` for all 58.
- Cold-start and optional dependency import cost: `UNMEASURED` unless a separate benchmark record is attached.
- Concurrent throughput and contention: `UNMEASURED` for all 58.
- Output byte ceiling: `UNVERIFIED` where not explicitly enforced at the runtime boundary.
- Cancellation termination: not proven for in-process handlers; Python thread/future cancellation does not imply termination of already-running computation.

**Do not set numeric production limits from intuition.** Establish limits with representative normal, boundary, worst-valid and adversarial inputs on the actual target runtime. Limits must include safety headroom and output serialization.

### 2.3 Minimum benchmark protocol

For each capability, create a deterministic benchmark corpus with:
1. Small normal input.
2. Median representative input.
3. Maximum permitted valid input.
4. Pathological-but-valid input near the complexity boundary.
5. Invalid oversized input that must be rejected before expensive work.
6. Cold execution (including optional import) and warm execution.
7. Single execution and bounded concurrent execution.
8. Output-size measurement and cleanup verification.

Record machine/runtime/container image, Python version, dependency lock digest, CPU quota, memory limit, worker count, input fixture digest, repetitions, warm-up policy, p50/p95/p99, max wall time, CPU time and peak RSS. Do not compare results from different environments as if they were equivalent.

---

## 3. Independent oracle plan by capability

An oracle must be independent of the handler under test. Calling the same implementation through another route is not independent. The oracle may be a separate library, a separately implemented reference formula, an authoritative standard/reference vector, or a manually reviewed fixture set with reproducible derivation.

| Capability family | Required independent oracle strategy | Important correctness properties |
|---|---|---|
| Kepler orbital period | Independently evaluated Newtonian two-body equation with authoritative constants; compare against trusted astronomy reference vectors | Unit conversion, mass/axis scaling, finite output, limiting cases |
| Text profiles (Bangla/English) | Hand-labelled multilingual corpus and separately specified tokenization rules | Unicode normalization, punctuation, whitespace, script-specific counting, empty text |
| DNA sequence analysis | Independent sequence utility/reference implementation plus hand-derived short vectors | Complement involution, reverse-complement involution, counts sum to length, ambiguous-base handling |
| RDKit molecule analysis | Independently curated SMILES/formula/molar-mass fixtures; cross-check formula and mass using a second cheminformatics/reference source | Invalid SMILES, aromaticity, stereochemistry scope, atom/bond counts, unsupported elements |
| Chemical reaction balance | Independently count every element on both sides; cross-check coefficients with a second stoichiometry implementation/reference corpus | Atom conservation, positive integer coefficients, minimality, ambiguous/no solution, polyatomic groups |
| Cantera equilibrium | Versioned reference states for each allowed mechanism, compared with an independent thermochemical solver or authoritative Cantera validation dataset | Composition normalization, equilibrium convergence, species conservation, temperature/pressure boundaries |
| Python static analysis | Hand-labelled source corpus reviewed independently; compare selected metrics with established static-analysis tools where definitions align | No source execution, AST edge cases, false positive/negative tracking, syntax errors, deeply nested source |
| Economics formula tools | Independently calculated formula fixtures and dimensional/monotonicity properties | Sign/zero boundaries, denominator policy, units, assumption disclosure |
| Ohm's law | Independent algebraic reference fixtures plus V=IR invariant | Missing-variable solving, overdetermined inconsistency, zero/negative policy, units |
| Geography distance/area | Trusted geodesic reference vectors and independently implemented spherical formula | Coordinate boundaries, antimeridian, winding/order, degenerate/self-intersecting polygons, approximation disclosure |
| Base conversion | Python integer conversion or separately implemented radix converter | Round-trip property, leading zero policy, very long digits, invalid base/digit |
| Truth tables | Exhaustive independently written Boolean evaluator | All operators, row order, NOT arity, expression precedence and variable ordering |
| Polynomial equation solving | Independent exact root fixtures and substitution into original equation; compare with a separate CAS for selected cases | Root completeness, multiplicity, real/complex scope, identity/contradiction, coefficient scaling |
| MIDI pitch frequency | Independent equal-temperament equation and reference note table | A4=440 reference, octave ratio, fractional MIDI note policy, rounding |
| Physics formula tools | Independent dimensional-analysis and textbook reference fixtures | Unit consistency, boundary angles, conservation/kinematics identities, ideal-model assumptions |
| Descriptive statistics/frequency/correlation | Independent implementation (e.g. a separately configured statistics package) plus hand-calculated small datasets | Sample/population convention, ties, constant arrays, missing values, numerical stability |
| Probability distributions | Independently validated distribution library/reference tables and probability identities | Parameter domains, support, CDF/PMF/PDF semantics, normalization, tail accuracy |
| Hypothesis tests | Independent statistical package and published reference vectors for each test family | Alternative hypotheses, degrees of freedom, exact/asymptotic method, confidence interval and p-value |
| Accounting/finance | Independently derived spreadsheet/reference cases with explicit accounting definitions | Period alignment, zero denominators, sign convention, rounding, ratio interpretation |
| WCAG colour contrast | WCAG 2.x relative-luminance reference vectors and independently calculated RGB linearization | Threshold equality, gamma conversion, channel ordering, rounding |
| Business management | Independent spreadsheet/reference cases and dimensional checks | Contribution, churn assumptions, cash-flow timing, inventory average conventions |
| Engineering | Independent textbook/engineering reference cases plus dimensional analysis | Unit conversion, boundary conditions, sign conventions, elastic/linear assumptions, safety-factor interpretation |
| Training load | Independently calculated session-RPE fixtures | Duration units, RPE scale bounds, aggregation and explicit non-diagnostic semantics |
| History chronology/date intervals | Python date arithmetic plus independently hand-reviewed leap-year/calendar fixtures | ISO parsing, leap days, inclusive/exclusive interval policy, duplicate dates |
| Law structure/citation checks | Human-reviewed labelled fixtures for structure only; jurisdictional legal review is separate and must not be inferred | Completeness vs correctness distinction, false assurance prevention, jurisdiction label semantics |
| Propositional logic/argument validity | Independent truth-table evaluator or SAT solver with fixed truth assignments | Soundness of entailment, variable order, parser precedence, empty premise policy |
| Apportionment/turnout | Independently implemented allocation algorithm and published example fixtures | Seat conservation, quota rules, deterministic tie-breaks, integer constraints |
| Psychology statistics | Independent statistical package/reference vectors plus explicit scale specification | Reverse-coded items, missing values, variance convention, alpha limitations, z-score zero variance |
| Sociology diversity/inequality | Independent implementations and published/reference fixtures | Shannon log base, zero counts, Gini normalization, ordering invariance, population assumptions |

The table defines oracle strategies; it does not claim those oracle suites already exist.

---

## 4. Dependency readiness matrix

### 4.1 Confirmed source edges

| Capability | Actual package/import edge | Current evidence state | Required next proof |
|---|---|---|---|
| `mathematics:linear_equation` | SymPy imported at module import through `mathematics_engine.py` → `symbolic_math_executor.py` | Source edge confirmed; eager import violates intended demand-loading | Move import behind selected loader; test manifest/startup without SymPy; pin and smoke-test exact version |
| `chemistry:molecule_analysis` | RDKit imported inside handler | Lazy adapter exists; target package readiness not established | Import + molecule smoke test in deployment image; native dependency compatibility; bounded isolated benchmark |
| `chemistry:reaction_balance` | ChemPy first; internal fallback imports SymPy | Two possible execution paths | Expose which solver actually ran; test both paths; atom-count oracle; ensure fallback is not silently mistaken for ChemPy |
| `chemistry:chemical_equilibrium` | Cantera imported inside handler; allowlisted built-in mechanisms | Lazy adapter exists; target readiness not established | Import each allowed mechanism; known equilibrium fixtures; convergence/CPU/memory profile |
| `statistics:one_sample_t_test` | SciPy imported inside selected handler | Direct test asserts SciPy tool identity; production image readiness not established | Pin exact SciPy; reference-vector comparison; sample-size cap and benchmark |
| `shared:symbolic_math` | SymPy imported inside registry handler | Dependency edge established; runtime resource profile absent | Same SymPy version policy and symbolic complexity controls |
| `shared:graph_engine` | NumPy and SymPy imported through graph implementation | Import path established; execution currently in API process per runtime audit | Lazy import proof, point/expression limits, benchmark and execution class decision |

### 4.2 Package discoverability is not dependency readiness

The current `library_readiness.py` uses package discovery and labels its result `inventory_only`. This is useful inventory metadata, not a proof that:
- the package can import in the actual runtime image;
- native shared libraries load;
- the required model/data/mechanism files exist;
- the selected handler is wired to the package;
- the adapter accepts the real input contract;
- the output is correct;
- the resource profile is safe.

The 20 optional dependency groups must therefore be audited in two separate maps:
1. **Declared package inventory:** group, package, optionality, pinned version and intended owner.
2. **Actual integration graph:** exact source import, handler, execution path, health check, tests, target deployment availability and benchmark.

Do not promote an optional group merely because it appears in a requirements file or `find_spec` returns a module spec.

### 4.3 Specific dependency risk

- Chemistry adapters depend on native/scientific stacks whose compatibility cannot be inferred from Python import metadata alone.
- SymPy is an eager import defect in the Mathematics module path; it can affect capability discovery before Mathematics is selected.
- SciPy is required only for the one-sample t-test path; other standard-library statistics capabilities should remain usable without SciPy.
- RDKit, Cantera and SciPy require explicit deployment-image validation.
- No new package, queue, worker or paid service is authorized by this research document.

---

## 5. Provisional execution class and risk tier

These are **candidate classifications**, not approved resource limits. Final class depends on measured data and threat model.

| Capability group | Candidate class | Why | Admission prerequisite |
|---|---|---|---|
| Small bounded formula/conversion tools | A or B | Deterministic, standard-library, low-dimensional calculations | Explicit numeric/collection bounds, oracle fixtures, benchmark |
| Text profile and date checks | A or B | Linear scans with bounded input | Unicode/date edge corpus and max input/output bound |
| Boolean expression/truth-table tools | B | Exponential output in variable count, AST parsing | Variable/node/row/output cap; benchmark at max variables |
| Python static analysis | B initially; C if complexity or hostile-input risk demands | Parser/tree traversal over user-supplied source; no code execution | Source, AST node/depth, CPU and output caps; fuzz and adversarial corpus |
| SymPy polynomial solver | B only after benchmark; C if hard isolation required | Symbolic algorithms can have input-dependent cost | Expression grammar/size/node cap, hard wall-time strategy, oracle set |
| RDKit molecule analysis | C candidate | Native parser and native memory/runtime characteristics | Pinned native stack, supervised process boundary, molecule complexity caps |
| ChemPy/SymPy reaction balancing | B or C after benchmark | Matrix nullspace complexity depends on reaction dimensions | Independent atom-balance oracle, strict dimensions/coefficient growth cap |
| Cantera equilibrium | C candidate | Native thermochemical solver and mechanism-dependent runtime | Mechanism allowlist, input bounds, process memory/time limit and reference states |
| SciPy hypothesis testing | B initially | Native numerical library; sample-size dependent | Input cap, numerical reference vectors, environment validation and concurrency benchmark |
| NumPy/SymPy graph generation | B or C based on point/AST limits | Potential output amplification and numerical/symbolic work | Bound points, expression complexity, response bytes, benchmark and cancellation plan |
| Retrieval aliases | D or E only if external/shared-store work is involved; otherwise bounded local read class | Retrieval path may touch SQLite and shared knowledge store | Query/input caps, DB concurrency/lock analysis, output cap, source provenance and store availability |

A class label is not a guarantee. In-process execution cannot provide a hard kill for arbitrary stuck Python/native work. Class C must use a supervised isolation boundary whose process/container limits and termination semantics are demonstrated.

---

## 6. Correctness gates by risk tier

### Gate A — bounded deterministic computation

Required before production eligibility:
- Typed schema and finite/range validation.
- Maximum input size, collection size and output size.
- Independent reference fixtures for all supported branches.
- Boundary, malformed and metamorphic/property tests where applicable.
- Numeric tolerance and rounding policy.
- Repeatable benchmark for max-valid input and expected concurrency.
- Clear assumptions and limitations in returned output.

### Gate B — variable-cost computation

All Gate A requirements plus:
- Complexity estimate before execution (where feasible).
- AST/depth/dimension/iteration limits.
- CPU and wall-time budget.
- Admission concurrency slot.
- Cancellation/failure behaviour and output truncation/rejection policy.
- Adversarial complexity tests and p95/p99 resource benchmark.

### Gate C — native/heavy or hard-to-bound computation

All Gate B requirements plus:
- Pinned native dependencies and startup health check.
- Separate supervised process/worker or equivalent hard resource boundary.
- OS/container CPU and memory limits.
- Hard termination and worker replacement proof.
- Strict IPC schema and payload size.
- No secrets or live DB connections passed into untrusted/native computation.
- Crash/restart and cleanup tests.
- Native library/model/mechanism licensing and asset review.

### Gate D/E — external I/O or durable long-running work

All applicable earlier gates plus:
- Egress allowlist, DNS/redirect controls, connect/read timeout and response cap.
- Idempotency, bounded retries and rate limits.
- Durable job state, lease, heartbeat, fencing and recovery where asynchronous.
- No request transaction held during long execution.
- Proven cross-instance concurrency semantics.

---

## 7. Runtime Admission implementation sequence — evidence-driven proposal

Runtime Admission should not be implemented as a single large rewrite. Its dependency order should be:

1. **Canonical evidence schema (documentation + manifest contract):** define status fields and immutable identity; do not mark unknown fields as passing.
2. **Complete source/test mapping:** close the two Chemistry test gaps and record all direct/shared test names and current CI run identifiers.
3. **Independent oracle corpus:** prioritize Mathematics, Statistics, Chemistry, Physics, Geography, Engineering, ICT/logic and financial formulas; then complete the remaining capabilities.
4. **Input contract and complexity caps:** per-capability schema, units, numeric bounds, collection dimensions, AST/expression limits and output bytes.
5. **Dependency readiness probes:** pin actual packages; make Mathematics SymPy import demand-driven; validate RDKit/Cantera/SciPy on the exact deploy image.
6. **Benchmark harness and baseline:** measure cold/warm CPU, wall time, RSS, output bytes and concurrency on the target runtime; do not pre-fill arbitrary budgets.
7. **Execution-class assignment:** A–E based on measured cost, dependency/native risk and cancellation needs.
8. **Admission enforcement:** validate authorization receipt and evidence version, validate payload, resolve dependency readiness, reserve concurrency/resource budget, execute in approved boundary, validate output, release reservation.
9. **Operational controls:** cancellation, timeout, kill/replacement, idempotency, retries, kill switch and stale-manifest invalidation.
10. **Shadow mode and canary:** compare admission decisions with existing execution without allowing unapproved capabilities to become public; then promote only capability-by-capability.
11. **Production eligibility review:** require evidence freshness and sign-off per capability risk tier; never infer approval from a passing global test suite.

**Critical ordering:** do not build numeric resource admission limits before benchmark data. Do not build a worker fleet before identifying which capabilities require process isolation or durable execution.

---

## 8. Priority closure plan

| Priority | Work item | Completion evidence |
|---|---|---|
| P0 | Add dedicated RDKit and Cantera tests | Import/adapter success, invalid input, stable output, independent fixtures, target-image run |
| P0 | Establish canonical per-capability oracle IDs | 58/58 have oracle strategy, reference fixtures and verification state |
| P0 | Audit each handler's full input/output schema and complexity limits | 58/58 handler-specific bounds documented; no generic inherited limit assumption |
| P1 | Resolve Mathematics eager SymPy import | Manifest and non-Mathematics startup work without SymPy; selected execution loads it |
| P1 | Audit all 20 optional groups against repository-wide imports and real handlers | Each package classified integrated, inventory-only, unused, or planned; exact evidence attached |
| P1 | Build benchmark harness and profile all 58 | Reproducible target-runtime measurements; resource profile no longer unmeasured |
| P2 | Add property/metamorphic and adversarial test suites | Relevant invariants and pathological inputs covered |
| P2 | Assign A–E execution classes | Each classification linked to benchmark and risk evidence |
| P3 | Implement Runtime Admission in controlled stages | Bypass paths closed; admission receipts, budgets and isolation enforced |
| P3 | Capability-by-capability canary and release | Each promoted capability has a complete evidence bundle |

---

## 9. Non-negotiable release rule

A capability cannot be labelled `PRODUCTION_ELIGIBLE` unless:
1. The exact implementation and dependency versions are identified.
2. Its input and output contracts are explicit and enforced.
3. It has meaningful test coverage, including boundary and failure cases.
4. Its correctness is independently checked against an appropriate oracle or authoritative reference set.
5. Its complexity and resource envelope are measured on the target runtime.
6. Its execution class, concurrency, timeout and cancellation behaviour are appropriate and proven.
7. Its operational disable/revocation state is current and cannot be bypassed by stale manifest cache.
8. Its risk-tier release approval is recorded.

A capability that lacks one of these mandatory items remains `NOT_PRODUCTION_READY` with a specific missing-evidence reason. It may remain useful in development or restricted internal evaluation, but must not be represented as a verified production teaching tool.

---

## 11. Additional handler-level source findings (follow-up pass)

The following facts were confirmed by reading the handler implementations, not inferred from the capability names.

### 11.1 Confirmed complexity controls

| Capability | Confirmed source control | Remaining gap |
|---|---|---|
| `mathematics:linear_equation` / `shared:symbolic_math` | Symbolic parser: 160-character expression, combined AST node count 128, degree at most 4, numeric literal absolute value at most `10^9`; only a restricted AST grammar and variable `x` | `sympy` is imported at module load in `symbolic_math_executor.py`, so the eager dependency edge exists even beyond Mathematics manifest loading. No explicit AST depth limit; solver CPU/memory and adversarial symbolic expressions remain unmeasured |
| `computer_science:python_static_analysis` | 100,000 source characters, 20,000 AST nodes, at most 200 reported functions/classes | The traversal calculates maximum depth but does not enforce a fixed depth threshold; Python parser recursion/memory behaviour and maximum findings/output size need profiling |
| `geography:spherical_polygon_area` | 3–10,000 coordinate vertices; each coordinate is checked for finite latitude/longitude and legal ranges | Self-intersection, pole/antimeridian and large polygon semantics need oracle fixtures; 10,000 vertices needs CPU/memory/output benchmark |
| `english:text_profile` | Text length at most 20,000 characters; optional spaCy path uses a model name supplied in payload and attempts `spacy.load` | No model allowlist or preloaded model registry is established in the inspected handler. Model load may add large, request-triggered CPU/memory/latency cost; output entity count is not separately capped. Must not allow arbitrary per-request model loading in a public API |
| `bangla:text_profile` | Text length at most 20,000 characters; standard-library Unicode Bengali-block tokenization | Tokenization is a coarse script-block heuristic, not Bangla linguistic morphology/segmentation; Unicode normalization and mixed-script reference corpus required |
| `astronomy:kepler_orbital_period` | Positive finite semi-major axis and central mass | No upper magnitude cap; exponentiation and derived range must be stress-tested |
| `physics:projectile_motion` | Finite speed, angle 0–90°, positive gravity, nonnegative height | No upper magnitude cap for finite speed/height/gravity; overflow is rejected after calculation, but pre-execution magnitude policy and resource/semantic bounds need review |
| `physics:linear_kinematics` | Finite values; time nonnegative | No magnitude cap for velocity/acceleration/time; derived overflow is checked |
| `physics:work_and_energy` | Finite values; nonnegative displacement/speed; positive mass | Force and angle magnitude are not explicitly bounded; dimensional/sign conventions and extreme values need reference tests |
| `economics:market_equilibrium` | Finite numeric parameters; demand slope positive and supply slope nonnegative | No explicit magnitude bounds; model assumes linear demand/supply; derived surplus and negative-equilibrium cases need independently calculated vectors |
| `economics:price_elasticity` | Positive finite prices/quantities and unequal prices | No upper magnitude bound; midpoint method and sign convention require independent vectors |
| `electronics:ohms_law` | Exactly two finite supplied values; positive resistance where applicable | No explicit magnitude caps; negative voltage/current sign semantics and near-zero current need a documented contract |
| `music:midi_pitch_frequency` | Integer MIDI note 0–127; positive finite concert A tuning | Tuning has no upper/lower practical range beyond positivity; numerical overflow and conventional tuning range need explicit policy |
| `ict:truth_table` | Fixed operator allowlist; fixed 2- or 4-row output | Low computational risk; ensure NOT's single-input semantics and row ordering are canonical |
| `ict:boolean_expression_truth_table` | 160-character expression, 128 AST nodes, 1–8 single-letter variables | 256-row maximum follows from the 8-variable cap; output serialization and AST nesting still require explicit limits |
| `ict:base_conversion` | 4,096 input characters; bases restricted to 2, 8, 10, 16 | Large integer conversion/serialization still needs timing and output-size measurement |
| `biology:dna_sequence_analysis` | 2,000,000 bases, accepted alphabet A/C/G/T/N | Multiple full-length strings are allocated for normalized sequence, complement and reverse-complement; measure peak memory at max length |
| `chemistry:reaction_balance` | Formula length 120; nesting depth 32; atom count multiplier up to 100,000; total reactant/product count at most 24 | SymPy matrix nullspace and coefficient growth are not bounded by species count alone; test both ChemPy and fallback execution path |
| `chemistry:molecule_analysis` | SMILES length at most 10,000 characters | RDKit parsing complexity, atom/ring limits, sanitization and native memory need separate controls |
| `chemistry:chemical_equilibrium` | Mechanism allowlist of three built-in YAML files; positive finite temperature and pressure | No explicit thermodynamic magnitude range or composition string length limit in the inspected handler; Cantera convergence and mechanism resource costs unmeasured |
| `statistics` numeric list paths | Shared numeric-list helper accepts up to 100,000 values | Per-operation statistical limits, missing-value semantics and output-size policy still need to be defined |

### 11.2 Contract and runtime boundary gap

The inspected `CapabilitySpec` and `EngineRegistry` metadata currently record required field names and a callable loader/handler. The shared registry's input validation checks that the payload is a dictionary and required keys are present; it does not itself enforce a full JSON Schema, numeric ranges, units, collection sizes or resource budgets. Some handlers enforce their own validation, but this is not a uniform admission boundary.

Therefore:
- A future manifest must not treat `required_fields` as a complete input schema.
- Runtime Admission must validate the full typed contract before invoking a handler.
- Handler-level validation remains defence in depth; it is not a substitute for the outer budget/admission boundary.
- The runtime must also cap serialized output bytes, not merely trust a handler's returned dictionary.
- The capability-specific resource estimate must be derived from the actual handler path and payload shape, not from the Subject Engine name.

### 11.3 Optional NLP adapter risk

The English text-profile handler is a concrete example of why package readiness and runtime cost must be separated. It attempts to import spaCy during each call and, when a `spacy_model` string is supplied, loads that model dynamically through `spacy.load`. The source comment prevents implicit model downloads, but it does not establish a fixed model allowlist, model cache lifecycle, memory ceiling or per-request model-load budget.

**Required design correction (not implemented):** the handler should resolve only pre-approved, pre-provisioned model IDs from a controlled model registry; model load should occur through a bounded lazy cache/worker lifecycle; model identity/version and readiness must be part of the dependency receipt; and output entity count/bytes must be capped. No model download or arbitrary model path resolution should occur on a public request path.

## 13. Twenty optional dependency groups — integration classification

The optional requirement files and `library_readiness.py` define 20 named groups. The group name, requirements file and intended worker label are declarations. They do not establish a deployed worker, an active adapter, or package readiness. The following classification is about the inspected current capability/runtime source paths; it is not a claim that a package is unused everywhere in the repository.

| Optional group | Declared packages (summary) | Current capability/runtime integration evidence | Classification |
|---|---|---|---|
| `science-core` | SymPy, NumPy, SciPy, Pint, Pymunk, Z3 | SymPy in symbolic/reaction paths; NumPy/SymPy graph path; SciPy one-sample t-test. Pint/Pymunk/Z3 adapter edges not established in current 58 handlers | PARTIAL |
| `chemistry` | ChemPy, Cantera, RDKit | Three explicit Chemistry adapters; native target-image readiness and dedicated RDKit/Cantera tests remain open | ADAPTERS_EXIST / TARGET_NOT_VERIFIED |
| `biology` | Biopython, scikit-bio, Biotite | Current DNA capability uses standard-library string/Counter operations; no adapter edge established | INVENTORY_ONLY_FOR_CURRENT_CAPABILITIES |
| `data-analytics` | pandas, statsmodels, scikit-learn, NetworkX, Pingouin | Most current statistics/social/business capabilities use standard library; SciPy edge exists for one-sample t-test; remaining package edges not established | PARTIAL |
| `language-nlp` | spaCy, NLTK, RapidFuzz, LanguageTool | English text profile has optional spaCy model loading; Bangla profile uses regex/Unicode block; other package adapters not established. Model load is request-triggered in current handler | PARTIAL / MODEL_POLICY_GAP |
| `documents-ocr` | pypdf, python-docx, python-pptx, openpyxl, Pillow, pytesseract | Document ingestion/OCR is outside the 58 domain capability handlers; a complete repository-wide adapter/call-site map is not established by this matrix | REPOSITORY_PATH_AUDIT_REQUIRED |
| `visualization` | Matplotlib, Plotly, Altair, Seaborn, Schemdraw | Shared graph capability imports NumPy/SymPy; current backend capability edge to the full plotting package set is not established | PARTIAL |
| `audio-worker` | Edge-TTS, faster-whisper, SoundFile, Librosa | Voice subsystem exists separately from the 58 domain capability set; exact optional-group-to-worker deployment mapping and model/audio dependency readiness remain open | SEPARATE_SUBSYSTEM / DEPLOYMENT_UNVERIFIED |
| `astronomy` | Astropy, Skyfield | Current Kepler period handler uses standard-library math and constants; no Astropy/Skyfield adapter edge established | INVENTORY_ONLY_FOR_CURRENT_CAPABILITIES |
| `music` | music21, pretty_midi | Current MIDI pitch/frequency handler uses standard-library math; no music21/pretty_midi adapter edge established | INVENTORY_ONLY_FOR_CURRENT_CAPABILITIES |
| `embedding-worker` | sentence-transformers, Qdrant client, rank-bm25 | Current inspected retrieval uses reviewed passages and local SQLite/lexical fallback; no confirmed deployed embedding worker or Qdrant adapter | INVENTORY_ONLY / WORKER_NOT_ESTABLISHED |
| `engineering` | PySpice, PyBullet | Current Engineering handlers are bounded formulas in shared helper; no PySpice/PyBullet adapter edge established | INVENTORY_ONLY_FOR_CURRENT_CAPABILITIES |
| `geospatial` | GeoPandas, Shapely, Rasterio, Cartopy, xarray | Current Geography distance/area handlers use standard-library math; no GIS adapter edge established | INVENTORY_ONLY_FOR_CURRENT_CAPABILITIES |
| `computer-vision` | OpenCV, scikit-image, EasyOCR | No adapter edge established in the 58 capability handlers; worker image/native dependencies need separate proof | INVENTORY_ONLY / WORKER_NOT_ESTABLISHED |
| `accessible-content` | markdown-it-py, Bleach, BeautifulSoup | No confirmed capability adapter edge in the 58 handlers; renderer/API use and sanitization call sites require separate security review | REPOSITORY_PATH_AUDIT_REQUIRED |
| `learning-science` | pyBKT, River | Learner analytics exists, but no pyBKT/River adapter edge or worker deployment was established in this capability audit | INVENTORY_ONLY / WORKER_NOT_ESTABLISHED |
| `multimodal-models` | Transformers, Datasets, Evaluate, Accelerate, timm, Safetensors, HF Hub | Current provider-driven AI path is not proof of a local model worker; no integrated local-model adapter/worker was established | INVENTORY_ONLY / WORKER_NOT_ESTABLISHED |
| `animation-rendering` | Manim, CairoSVG, svgwrite | Browser animation contracts exist, but no server-side Manim animation worker is established by the inspected runtime tree | INVENTORY_ONLY / WORKER_NOT_ESTABLISHED |
| `notebook-sandbox` | JupyterLab, ipykernel, nbformat, jupyter-client | Python static analysis parses source without executing it; no isolated notebook execution service was established | INVENTORY_ONLY / SANDBOX_NOT_ESTABLISHED |
| `readability-accessibility` | textstat, regex, python-bidi, Unidecode | Current language handlers use standard-library regex; no adapter edge to these packages was established in the 58 capability paths | INVENTORY_ONLY_FOR_CURRENT_CAPABILITIES |

### 13.1 Deployment interpretation

The previous source scan found no general worker manager/service declaration in the inspected application tree; the Render blueprint declares the API web service, not all worker locations named in the optional-library inventory. This is a repository configuration observation, not a live account/deployment inspection.

Consequences:
- Do not describe `python_worker`, `audio_worker`, `retrieval_worker`, `engineering_worker`, `geospatial_worker`, `vision_worker`, `isolated_model_worker`, `animation_worker` or `isolated_ephemeral_sandbox` as deployed services until deployment evidence identifies them.
- A requirements file with worker-only comments is a packaging plan, not proof of a running worker.
- Do not install all 20 groups into the API process. Keep the base API lean and install a group only in a real, measured, owned execution boundary.
- Every group promoted from inventory-only must have a named handler, package lock, import/health check, test suite, licence/asset review, resource profile and deployment target.

## 14. Audit limitations and next source pass

This document is a source-level evidence plan and targeted test-reference audit. It does not claim:
- that the tests were executed in this session;
- that CI passed on this exact commit;
- that optional dependencies are installed in Render;
- that any CPU/memory/latency figures have been measured;
- that all 20 optional groups were exhaustively matched against every repository import;
- that the proposed oracle strategy has already been implemented.

The next research pass must close the repository-wide import/dependency graph for all 20 optional groups and produce the remaining handler-by-handler input/output schema inventory for all 58 IDs. Then benchmark representative and worst-valid inputs. Only after those evidence records exist should Runtime Admission implementation contracts be frozen.

**Current conclusion:** 58 declarations exist; the source test references cover 55 in the shared execution matrix, all 31 shared-helper IDs have a dedicated test module, and the remaining one-sample t-test has a separate test. Independent correctness, full per-handler bounds, dependency readiness and measured resource evidence remain incomplete. No capability is certified production-ready by this audit.
