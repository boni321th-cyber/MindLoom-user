# 08 — Capability Dependency & Readiness Matrix

**Architecture:** MindLoom Universal Teaching Intelligence Architecture  
**Batch:** Capability Inventory and Dependency Evidence  
**Document ID:** MINDLOOM-CAPABILITY-DEPENDENCY-008  
**Version:** 0.1  
**Status:** IN_RESEARCH / DRAFT — source-grounded inventory; not approved for implementation  
**Parent documents:** 00 Architecture Plan; 04 Runtime Execution Contract; 06 Subject Engine Integration Architecture; 07 Capability Runtime Architecture  
**Scope:** Current capability declarations, actual source import/handler dependencies, optional-library mapping, and test evidence.  
**Change type:** Documentation only. No application code, dependency, test, database, merge or deployment changed.

> This matrix records what current source actually declares and imports. It is not a claim that all 25 Subjects are complete, that every optional library is integrated, or that every capability is independently verified. Resource classes remain unmeasured until benchmarks exist.

---

## 0. Executive findings

The inspected branch contains:
- 25 canonical Subject Engine modules;
- 14 modules with direct domain capability declarations;
- 11 modules that register through one shared cross-discipline helper;
- **58 domain-specific capability IDs** in those 25 engines (27 direct declarations + 31 shared-helper declarations);
- 2 inherited retrieval declarations per Subject Engine (50 subject-scoped declarations) that currently point to one shared retrieval handler;
- 3 callable shared registry tools: `safe_arithmetic`, `symbolic_math`, and `graph_engine`.

The declaration count is not the number of distinct implementations or verified subject skills. The 58 domain-specific IDs are bounded calculators, analyzers and checks; they do not amount to complete domain coverage.

Important source findings:
1. Most current Subject Engine handlers use the Python standard library. Only a small subset actually imports optional scientific libraries.
2. `library_readiness.py` lists 20 optional dependency groups and uses `find_spec`. It explicitly returns `inventory_only`; package discoverability is not adapter readiness.
3. The optional library group metadata names worker locations such as `python_worker`, `audio_worker` and `isolated_model_worker`, but the inspected source tree does not contain a general worker manager or those deployed worker services.
4. Mathematics manifest discovery has an eager SymPy import defect (document 07).
5. The 55-case execution matrix does not contain three declared domain capability IDs: `chemistry:molecule_analysis`, `chemistry:chemical_equilibrium`, and `statistics:one_sample_t_test`. The latter has a separate direct-engine test; targeted test inspection did not find a dedicated test for the two chemistry adapters. A complete repository-wide test-reference scan remains open.
6. The shared retrieval declarations `domain_query` and `knowledge_search` are not two independent algorithms: they call the same handler.

**Decision:** use this as an inventory and gap register. Do not add dependency metadata by guessing. Each capability needs a verified handler/dependency map, schema, resource profile, and appropriate correctness evidence before promotion.

## 1. Source baseline

Repository: `boni321th-cyber/MindLoom-user`  
Branch: `docs/mindloom-architecture-plan`  
Branch head at start of this inventory: `01c83f66635aa16442c852bc40a819a9b1a6039b`.

| Source | Blob SHA | Why inspected |
|---|---|---|
| `src/engines/global_core.py` | `9837baf2bacd2a62941dbc33e211a4149b9768c4` | Canonical 25-engine factory map and manifest/route behavior |
| `src/engines/demand_driven_subject_engine.py` | `8887c57a6fad5c82245c52cf30f7bf490d91f17d` | Capability declaration and loader contract |
| `src/engines/source_grounded_subject_engine.py` | `a6217f1daee10fbfa3767d2348fb65d12e329a9f` | Two inherited retrieval declarations and RAG call |
| `src/engines/cross_discipline_capabilities.py` | `b48e71213a02528628e29872dcb9fe585bd0d0ca` | 31 shared-helper capability registrations |
| `src/engines/capability_catalog.py` | `ade0ad4976e0719bdecc443a36ebc47c4e3078ac` | Current declaration catalogue and placeholder metadata |
| `src/engines/library_readiness.py` | `d29da4d1bb107e4bd206726f34aa0b720c93df76` | Optional package groups and discoverability semantics |
| `src/engines/engine_registry.py` | `92ffa773d1ffc447bb87d98f334a791b5337991c` | Three shared callable capabilities |
| `tests/test_subject_engine_capability_matrix.py` | `cb4f2c9dfeade61b1159cb5dc80d9a144aadb279` | 55 direct route execution cases |
| `tests/test_cross_discipline_capabilities.py` | `79a8b3ed68337082d5e5dd4d40ff1a335ccf3c98` | Shared helper capability regression coverage |
| `tests/test_subject_engine_batch.py` | `2b514ef7f35397510adc1f52669a340db9cb8e32` | Engine behavior and direct one-sample SciPy test |
| `tests/test_statistics_probability.py` | `b58480de444770135a6bdb62a794528ab9d13af5` | Statistical hypothesis-test families |
| `tests/test_optional_library_manifests.py` | `a39951306ec3c8612792a09c502339c59af38b0d` | Optional group and base-install policy |
| `requirements.txt` | `90fda6a87ec984f543e9f3d4bb28be4e973110d3` | API base dependencies |
| `render.yaml` | `02f46afd35cf1c6254127a2d6b5ea41846ce4f02` | Current deployment blueprint |

The module inventory is based on current source files in this branch. Live package presence, Render filesystem persistence and production deployment parity remain unverified.

## 2. Canonical 25 Subject Engine inventory

The first table shows where declarations live. The next tables enumerate the capability IDs.

| # | Subject ID | Declaration source | Module-level dependency profile |
|---:|---|---|---|
| 1 | `mathematics` | Direct | Imports `SymbolicMathExecutor` at module load; that imports SymPy |
| 2 | `physics` | Direct | Standard-library math |
| 3 | `chemistry` | Direct | Standard library at module load; RDKit/ChemPy/Cantera/SymPy used inside capability paths |
| 4 | `biology` | Direct | Standard-library sequence analysis |
| 5 | `statistics` | Direct | Standard library for most tools; SciPy used by `one_sample_t_test` |
| 6 | `geography` | Direct | Standard-library math |
| 7 | `history` | Shared helper | Imports common standard-library helper |
| 8 | `economics` | Direct | Standard-library math |
| 9 | `ict` | Direct | Standard-library AST/itertools/regex |
| 10 | `english` | Direct | Standard-library regex/text processing |
| 11 | `bangla` | Direct | Standard-library regex/text processing |
| 12 | `astronomy` | Direct | Standard-library math |
| 13 | `electronics` | Direct | Standard-library math |
| 14 | `music` | Direct | Standard-library math |
| 15 | `computer_science` | Direct | Standard-library AST analyzer |
| 16 | `business_management` | Shared helper | Common standard-library helper |
| 17 | `accounting_finance` | Shared helper | Common standard-library helper |
| 18 | `psychology` | Shared helper | Common standard-library helper |
| 19 | `sociology_anthropology` | Shared helper | Common standard-library helper |
| 20 | `political_science` | Shared helper | Common standard-library helper |
| 21 | `philosophy_ethics` | Shared helper | Common standard-library helper |
| 22 | `law` | Shared helper | Common standard-library helper |
| 23 | `engineering` | Shared helper | Common standard-library helper |
| 24 | `health_sports_science` | Shared helper | Common standard-library helper |
| 25 | `arts_design` | Shared helper | Common standard-library helper |

The 11 shared-helper Subject Engine modules are thin domain registration boundaries; the implementation functions live in `cross_discipline_capabilities.py`. This avoids copied formula implementations but currently concentrates unrelated domain functions in one large module.

## 3. Direct Subject capability inventory — 27 IDs

| Subject | Capability ID | Handler / implementation path | Dependency evidence | Current verification/readiness note |
|---|---|---|---|---|
| Astronomy | `kepler_orbital_period` | `_kepler_period` | Standard-library math | Deterministic formula; no Astropy/Skyfield adapter in this handler |
| Bangla | `text_profile` | `_text_profile` | Standard-library regex | Lexical profile only; not grammar/semantic assessment |
| Biology | `dna_sequence_analysis` | `_sequence_analysis` | Standard-library string operations | Sequence summary; no Biopython/scikit-bio adapter in this handler |
| Chemistry | `molecule_analysis` | `_rdkit` | RDKit native package imported inside call | Optional native adapter; targeted test audit did not find dedicated coverage |
| Chemistry | `reaction_balance` | `_chempy` plus internal stoichiometric helper | ChemPy adapter; internal helper imports SymPy | Cross-matrix has one execution fixture; verify exact fallback path and oracle coverage |
| Chemistry | `chemical_equilibrium` | `_cantera` | Cantera native package imported inside call | Optional native adapter; targeted test audit did not find dedicated coverage |
| Computer Science | `python_static_analysis` | `analyze_python_source` | Python AST/typing standard library | Static source analysis only; not sandboxed code execution |
| Economics | `market_equilibrium` | `_equilibrium` | Standard-library math | Simplified supplied linear demand/supply model |
| Economics | `price_elasticity` | `_elasticity` | Standard-library math | Midpoint elasticity under supplied assumptions |
| Electronics | `ohms_law` | `_ohms_law` | Standard-library math | Input-driven circuit relationship; not SPICE simulation |
| English | `text_profile` | `_text_profile` | Standard-library regex | Lexical profile; explicitly does not claim an uncomputed syllable estimate |
| Geography | `great_circle_distance` | `_distance` | Standard-library math | Spherical Earth approximation; no GIS dataset dependency |
| Geography | `spherical_polygon_area` | `_polygon_area` | Standard-library math | Spherical polygon calculation; validate geometry/edge assumptions |
| ICT | `base_conversion` | `_convert` | Standard-library integer/string operations | Bounded numeric conversion |
| ICT | `truth_table` | `_truth` | Standard-library itertools/Boolean logic | Bounded truth-table generation |
| ICT | `boolean_expression_truth_table` | `_expression_truth` | Standard-library AST/regex/itertools | Must retain variable-count and expression-size caps |
| Mathematics | `linear_equation` | `_solve` → `SymbolicMathExecutor` | SymPy; currently imported eagerly at module load | Optional dependency boundary defect; manifest can fail before selected execution |
| Music | `midi_pitch_frequency` | `_midi_pitch` | Standard-library math | MIDI pitch-frequency conversion; not notation/audio/music21 analysis |
| Physics | `projectile_motion` | `_projectile` | Standard-library math | Ideal projectile assumptions must remain visible |
| Physics | `linear_kinematics` | `_kinematics` | Standard-library math | Constant-acceleration model |
| Physics | `work_and_energy` | `_work_energy` | Standard-library math | Supplied force/displacement/mass/speed assumptions |
| Statistics | `descriptive_statistics` | `_describe` | Python `statistics`/math | Standard-library descriptive calculation |
| Statistics | `frequency_table` | `_frequency` | Standard-library collections/statistics | Input list size and category cardinality need explicit caps |
| Statistics | `pearson_correlation` | `_correlation` | Standard-library math | Numerical edge cases and interpretation limits |
| Statistics | `probability_distribution` | `_probability_distribution` | Standard-library math/distribution implementation | Distribution support must be checked against exact implementation |
| Statistics | `hypothesis_test` | `_hypothesis_test` | Standard-library implementation in current module | Multiple test families; sample/matrix size limits require profiling |
| Statistics | `one_sample_t_test` | `_one_sample_t_test` | SciPy imported for this adapter | Separate direct test exists in `test_subject_engine_batch.py`; not in 55-case matrix |

**Important distinction:** a capability's description may mention a domain task more broadly than its implementation. For example, a text profile is not a grammar tutor, a static analyzer is not a Python runtime sandbox, and an Ohm's law calculator is not an electronics simulator.

## 4. Shared-helper Subject capability inventory — 31 IDs

All handlers below are implemented in `src/engines/cross_discipline_capabilities.py`. Its module-level dependencies are standard-library `math`, `re`, `collections`, `datetime.date` and typing. No optional scientific package import was found at the helper's module level.

| Subject | Capability IDs | Intended bounded function |
|---|---|---|
| Accounting & Finance | `financial_ratios`, `straight_line_depreciation`, `cash_conversion_cycle` | Supplied-statement ratios, straight-line depreciation, working-capital cycle |
| Arts & Design | `color_contrast`, `hsl_color_harmony`, `palette_contrast_audit` | WCAG contrast calculations and HSL palette transforms |
| Business Management | `break_even_analysis`, `unit_economics`, `discounted_cash_flow`, `inventory_turnover` | Supplied-assumption operating and finance calculations |
| Engineering | `axial_member_analysis`, `simply_supported_beam_center_load`, `thermal_expansion` | Simplified linear-elastic member, beam and thermal calculations |
| Health & Sports Science | `session_training_load`, `weekly_training_load_summary` | Session-RPE training load summaries; not diagnosis or individualized medical advice |
| History | `chronology_audit`, `timeline_interval_analysis` | Sort supplied dates, check source-field completeness, compute calendar intervals |
| Law | `legal_citation_completeness`, `irac_structure_check` | Check supplied citation fields and IRAC structure; not legal validity or jurisdictional advice |
| Philosophy & Ethics | `argument_structure`, `propositional_truth_table`, `propositional_argument_validity` | Structure arguments and bounded formal propositional logic |
| Political Science | `dhondt_seat_allocation`, `largest_remainder_allocation`, `voter_turnout` | Election allocation and supplied-count calculations; not election certification |
| Psychology | `likert_scale_score`, `cronbach_alpha`, `z_score_standardization` | Descriptive scale/reliability/statistical calculations; not psychological diagnosis |
| Sociology & Anthropology | `categorical_crosstab`, `shannon_diversity`, `gini_coefficient` | Descriptive categorical/diversity/inequality calculations |

### 4.1 Helper ownership and duplication

The helper is a single implementation source, which is preferable to copying formulas into 11 Subject Engine files. However, it is a 1,026-line module spanning unrelated domains. Future file decomposition must preserve:
- one canonical handler per capability;
- stable fully qualified capability IDs;
- one source of schema/required-field metadata;
- import-time laziness;
- exact owner mapping;
- existing independent references and limitations.

Do not create a new per-Subject duplicate implementation merely to reduce file size.

## 5. Inherited retrieval and shared tools

### 5.1 Two declarations per Subject, one handler

Every `SourceGroundedSubjectEngine` registers:
- `domain_query`
- `knowledge_search`

Both use the same `_search_knowledge` function and require `query`. Thus 25 engines expose 50 subject-scoped declarations, but the current implementation has one retrieval algorithm in the base class, not 50 separate implementations.

The handler:
- searches the engine's process-local reviewed passage collection;
- constructs `RAGKnowledgeBase` and queries the SQLite-backed shared knowledge file;
- combines matches and emits provenance;
- explicitly states that retrieval overlap/review metadata is not factual truth verification.

The catalogue should model the alias/ownership semantics explicitly; do not count the two names as independent algorithmic coverage without evidence.

### 5.2 Three shared registry callables

| Fully qualified ID | Handler | Dependency | Current caveat |
|---|---|---|---|
| `shared:safe_arithmetic` | `SafeMathExecutor` | Standard library restricted AST/math | Input complexity and expression-depth caps remain runtime admission concerns |
| `shared:symbolic_math` | `SymbolicMathExecutor` | SymPy | Lazy import inside registry handler; no hard CPU/memory isolation |
| `shared:graph_engine` | `graph_lesson_steps` | NumPy and SymPy through graph modules | Heavy import is lazy relative to registry construction, but execution still occurs in the API process today |

The shared registry builds callable wrappers; it does not yet provide the canonical typed schema/resource/verification manifest required by documents 06 and 07.

## 6. Actual optional dependency edges

The following are the concrete optional package imports observed in the inspected capability implementations. These are narrower than the 20 optional groups listed in the library inventory.

| Capability / path | Optional dependency actually used | Import timing observed | Required runtime treatment |
|---|---|---|---|
| `mathematics:linear_equation` | SymPy | Currently eager via Subject module import | Move import behind selected capability loader; manifest must work without SymPy |
| `chemistry:molecule_analysis` | RDKit | Inside adapter call | Native import/readiness check; isolated execution profile to be measured |
| `chemistry:reaction_balance` | ChemPy and internal SymPy solver | Adapter/helper execution | Record which solver actually ran; verify atom balance independently |
| `chemistry:chemical_equilibrium` | Cantera | Inside adapter call | Model/mechanism/licence/resource profile required |
| `statistics:one_sample_t_test` | SciPy | Inside selected capability path | Keep all other standard-library statistics paths independent of SciPy |
| `shared:symbolic_math` | SymPy | Inside registry handler | Bounded expression grammar and measured solver profile |
| `shared:graph_engine` | NumPy and SymPy | Inside graph implementation import | Bound expression complexity, sample count and output points |

No direct adapter edge was established from the 25 Subject Engine implementation modules to the following package groups: Biopython/scikit-bio, pandas/statsmodels/scikit-learn, spaCy/NLTK, Astropy/Skyfield, music21/pretty_midi, PySpice/PyBullet, GeoPandas/Cartopy/Rasterio, OpenCV/EasyOCR, sentence-transformers/Qdrant, PyBKT/River, Transformers/Datasets, Manim/CairoSVG, JupyterLab/ipykernel or textstat/python-bidi. Some may be used in other parts of the application or future worker plans; this inventory does not establish their full repository-wide usage.

## 7. Twenty optional groups: inventory versus integration

`library_readiness.py` defines 20 groups and reports `find_spec` availability. It returns `status="inventory_only"` and an explicit warning that discoverability does not prove adapter integration, runtime compatibility, model/data availability, licence approval or production readiness.

| Optional group | Intended subjects/location from inventory | Current adapter evidence in inspected engine/runtime |
|---|---|---|
| `science-core` | Mathematics, Physics, Electronics / `python_worker` | SymPy used by Mathematics/shared symbolic and chemistry helper; NumPy/SciPy used by graph and one statistics adapter; Pint/Pymunk/Z3 not mapped to a current engine handler here |
| `chemistry` | Chemistry / `python_worker` | RDKit, ChemPy, Cantera adapters exist |
| `biology` | Biology, Health & Sports / `python_worker` | No Biopython/scikit-bio/Biotite adapter established in current Biology Engine |
| `data-analytics` | Statistics and social/business subjects / `python_worker` | Current direct capabilities mostly use standard library; package adapters not established |
| `language-nlp` | English, Bangla, History, Law, Philosophy / `python_worker` | Current text profiles use standard library; NLP package adapters not established |
| `documents-ocr` | History, Law, Arts / `python_worker` | PDF ingestion exists; exact package use and worker boundary need separate ingestion audit |
| `visualization` | Mathematics, Statistics, Economics, Engineering, Geography, Arts, Electronics / `python_worker` | Graph capability uses NumPy/SymPy; other listed render libraries not established in the 25 engine adapters |
| `audio-worker` | English, Bangla, Music / `audio_worker` | Voice Engine uses Edge-TTS/Piper paths; faster-whisper/librosa integration not established |
| `astronomy` | Astronomy, Physics / `python_worker` | Current Kepler capability uses standard-library math; Astropy/Skyfield adapter not established |
| `music` | Music, Arts / `python_worker` | Current MIDI pitch capability uses standard-library math; music21/pretty_midi adapter not established |
| `embedding-worker` | All / `retrieval_worker` | Current RAG implementation uses SQLite FTS/lexical retrieval; sentence-transformers/Qdrant/rank-bm25 adapter not established |
| `engineering` | Engineering, Electronics, Physics / `engineering_worker` | Current engineering calculators use standard-library math; PySpice/PyBullet adapter not established |
| `geospatial` | Geography, Biology, Environment / `geospatial_worker` | Current Geography calculations use standard-library math; GIS stack adapter not established |
| `computer-vision` | Biology, Arts, Geography / `vision_worker` | No current Subject Engine vision adapter established |
| `accessible-content` | All / `api_or_worker` | Package use not established by this capability inventory |
| `learning-science` | All / `learning_analytics_worker` | Learner analytics code exists; pyBKT/River adapter not established |
| `multimodal-models` | All / `isolated_model_worker` | No general isolated model worker established |
| `animation-rendering` | All / `animation_worker` | Browser/diagram rendering exists; Manim/CairoSVG worker adapter not established |
| `notebook-sandbox` | CS, ICT, Mathematics, Statistics / `isolated_ephemeral_sandbox` | Requirements group exists; no sandbox worker implementation/deployment established |
| `readability-accessibility` | All / `api_or_worker` | Package use not established by this capability inventory |

**Critical interpretation:** the `location` string is a planning label in the inventory, not proof that a worker with that name exists. The inspected Render blueprint declares one API web service and no dedicated worker services.

### 7.1 Base requirements mismatch to keep visible

The Render blueprint installs `requirements.txt`, not the optional groups. Base requirements include voice-related packages such as Edge-TTS and Piper, audio support and Google GenAI. SymPy, SciPy, RDKit and Cantera remain optional groups. This is why the eager Mathematics import is a real architecture defect even though the optional groups themselves are correctly excluded from the base install.

## 8. Test and evidence reconciliation

### 8.1 55-case matrix

`tests/test_subject_engine_capability_matrix.py` explicitly asserts `len(cases) == 55` and invokes each case through `GlobalCore.route`. It covers selected deterministic capabilities across all 25 Subjects.

It does not include:
- `chemistry:molecule_analysis`;
- `chemistry:chemical_equilibrium`;
- `statistics:one_sample_t_test`.

The one-sample test has a separate direct-engine test in `tests/test_subject_engine_batch.py`, including a SciPy tool assertion. Therefore, the missing matrix row is not proof that no test exists. The two Chemistry adapters were not found in the targeted test files inspected for this inventory; a complete test-reference search remains open.

### 8.2 Other existing evidence

- `tests/test_cross_discipline_capabilities.py` contains substantial functional, boundary and reference-value tests for the 11 shared-helper Subjects.
- `tests/test_engine_regression_200.py` describes 200 independent regression cases across a small number of deterministic capabilities. It does not mean 200 distinct capabilities or full coverage of 25 Subjects.
- `tests/test_statistics_probability.py` exercises multiple statistical test families through `hypothesis_test`; this does not replace a separate schema/resource/oracle contract for every Statistics capability.
- `tests/test_optional_library_manifests.py` verifies group files exist and the base Render requirements do not install every optional group. It does not import every package or prove native readiness.
- `tests/test_library_readiness.py` tests the inventory contract; `find_spec` remains a discovery signal, not a working adapter test.

### 8.3 Verification levels must remain separate

For each capability record:
- `DECLARED`: manifest/registration exists;
- `HANDLER_PRESENT`: trusted callable exists;
- `STRUCTURALLY_TESTED`: input/output contract and failures tested;
- `REFERENCE_TESTED`: test compares against a separately specified expected value;
- `INDEPENDENTLY_VERIFIED`: oracle/reference is sufficiently independent and scope-appropriate;
- `RESOURCE_PROFILED`: measured on stated target;
- `SECURITY_REVIEWED`: risk and isolation requirements reviewed;
- `APPROVED_FOR_TARGET`: deployment target meets all requirements.

A 55-case successful execution matrix mostly demonstrates handler execution. It does not set all these states to true.

## 9. Resource-profile candidates — not final assignments

No current capability catalogue entry has a measured resource profile. The following are only profiling priorities, not approved execution classes.

| Capability family | Candidate concern | Required benchmark evidence |
|---|---|---|
| Standard-library scalar formulas (e.g. Ohm's law, Kepler, simple kinematics) | Likely low resource but still needs finite/range limits | Input validation, worst-case time, output size, concurrency safety |
| List/matrix statistics (e.g. Cronbach alpha, crosstab, correlation, z-scores) | Input size and cardinality can dominate memory/CPU | Maximum rows × columns, category count, sort/scoring cost, memory |
| Boolean truth tables and expression evaluation | Combinatorial growth in variable count | Variable cap, expression depth, generated row count and output bytes |
| Chemistry RDKit/Cantera/ChemPy | Native library, model/mechanism initialization and possible high CPU/memory | Cold/warm import, native readiness, realistic molecule/reaction/mechanism sizes, process crash/kill |
| SymPy symbolic math and graph generation | Expression complexity, polynomial expansion, root solving and graph sampling | Grammar limits, degree/term limits, timeout, peak RSS, output point cap |
| RAG retrieval | SQLite contention and fallback scan | Corpus size, FTS vs fallback, busy timeout, memory, per-query CPU, multi-process behavior |
| Voice generation | External provider latency, local Piper memory, audio size/cache growth | Provider concurrency, inner-thread termination, audio bytes, cache eviction, cold model load |
| Document ingestion/OCR | File size, page count, OCR and archive decompression | Byte/page/pixel limits, decompression bombs, OCR process isolation and output size |

### 9.1 Why no numeric thresholds are proposed

A fixed value without a measured input distribution and deployment target would be invented. Establish thresholds from representative real fixtures and the actual Render CPU/memory/process limits. A capability must remain unavailable on a target that cannot enforce its minimum profile.

## 10. Required manifest additions

The current `CapabilitySpec` contains capability ID, description, loader, required-field names and version. It does not currently express the dependency graph or operational guarantees needed by the runtime.

Each capability should eventually declare or reference:
- fully qualified identity and owner;
- handler implementation ID and implementation/build digest;
- input/output schema versions;
- semantic constraints and units;
- direct and transitive dependency IDs;
- dependency group/lock digest and package/native/data readiness requirements;
- import phase (metadata, adapter load, execution);
- execution class and executor profile;
- input-complexity bounds and output limits;
- resource profile and enforcement strength;
- concurrency scope and thread-safety/reentrancy declaration;
- timeout/cancellation semantics;
- side effects and idempotency class;
- independent oracle/reference policy;
- test evidence references and status;
- target-platform compatibility and availability state.

Do not store package import strings from an untrusted manifest as dynamic import paths. Dependencies are resolved through a static, reviewed mapping from capability ID to trusted loader.

## 11. Priority gap register

| Priority | Gap | Evidence | Next action |
|---|---|---|---|
| P0 | Mathematics manifest imports optional SymPy | Direct module import chain and optional requirements split | Move SymPy import behind selected capability loader; prove manifest works without optional groups |
| P0 | Chemistry native adapters have insufficient targeted test evidence | RDKit/Cantera handlers exist; targeted test files did not show dedicated coverage | Add real import/adapter/reference tests in a compatible worker environment before enabling |
| P0 | Capability dependencies are not first-class manifest data | `CapabilitySpec` has no dependency field; catalogue marks resource/timeout placeholders | Design one typed dependency descriptor, not another package registry |
| P1 | 20 optional groups are not mapped to exact executable capabilities | Library inventory maps groups to Subjects, not capability IDs | Map only proven adapters; classify other packages as unintegrated/planned |
| P1 | Worker location labels can be mistaken for deployed workers | Inventory lists worker names; Render blueprint has only API service | Rename/report as intended target until real worker deployment is verified |
| P1 | 55-case matrix is not exhaustive | 58 domain-specific declarations; 55 matrix fixtures | Maintain per-capability test/evidence matrix; include missing matrix cases where appropriate |
| P1 | RAG aliases are duplicated declarations | Both use same handler | Resolve alias/deprecation semantics after caller audit |
| P1 | Resource and thread-safety metadata absent | Catalogue reports unmeasured/unverified | Benchmark and record per capability |
| P2 | Shared helper is too broad | 31 domain capabilities in one 1,026-line module | Split only by measured cohesion without duplicating handler ownership |
| P2 | Subject names overstate current coverage | Several Subjects have only 2–4 calculators/checks | Display precise capability coverage, not “complete subject expert” |
| P2 | Optional package inventory may age out of sync with requirements | Readiness map and requirement groups are separately maintained | Add a contract check tying declared package group files to inventory, without claiming adapter readiness |

## 12. Safe next research sequence

1. Complete a repository-wide exact test-reference search for the Chemistry RDKit/Cantera adapters and all 58 domain capability IDs.
2. Build a canonical 58-row capability inventory with handler, schema, dependency, input bound, output bound, test reference, independent oracle requirement and resource-profile status.
3. Audit all 20 optional groups against actual import statements and executable handlers; mark unused/planned packages explicitly.
4. Verify base-environment manifest discovery for all 25 Subjects without optional packages, especially Mathematics.
5. Build a capability-to-library-to-worker deployment graph that distinguishes code integration from intended worker location.
6. Measure representative high-risk input sizes before setting execution classes or concurrency limits.
7. Feed the verified dependency map into document 06's manifest contract and document 07's executor admission policy.

No dependency should be added or removed merely because it appears in this matrix.

## 13. Acceptance gate

This document may be marked REVIEWED only when:
- all 58 domain-specific capability IDs are reconciled with the actual declarations and tests;
- all 50 inherited retrieval declarations have explicit alias semantics;
- all three shared registry tools have typed schemas and dependency profiles;
- every optional package is classified as integrated, discoverability-only, planned or unused with evidence;
- Chemistry native adapters have appropriate compatible-environment tests;
- Mathematics metadata import no longer requires SymPy;
- each capability has an honest correctness and resource evidence state;
- a second reviewer checks the package/handler mapping.

It may be marked APPROVED only after explicit owner review. Approval does not claim all 25 Subjects are complete or all optional libraries are integrated.

---

**Current conclusion:** MindLoom has 58 declared domain-specific capability IDs and a much larger optional library inventory, but only a small subset of optional scientific packages are demonstrably wired into current Subject Engine handlers. The next engineering-quality gain is not to install all optional libraries; it is to make the real capability-to-handler-to-dependency relationship explicit, fix the Mathematics eager import, and verify each optional adapter before advertising it as available.
