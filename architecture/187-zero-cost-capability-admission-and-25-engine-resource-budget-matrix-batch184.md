# $0-Compatible Capability Admission & Resource-Budget Matrix — All 25 Subject Engines

**Document ID:** MINDLOOM-ARCH-VERIFY-187  
**Research batch:** 184  
**Status:** IN_RESEARCH / DRAFT — static capability inventory and resource admission design; no measured runtime benchmark or implementation  
**Source baseline:** main at 56bb17cee4f6416a10aa33e1bd8664a921ac86aa  
**Parent documents:** 00-architecture-plan, 147–152, 183–186  
**Scope:** Audit all 25 current subject-engine capability declarations, reconcile the 58 domain-specific capability inventory, identify duplicate generic capabilities, and define safe $0 runtime admission classes.

## 1. Executive finding

The current main branch contains **58 subject-specific deterministic capabilities across all 25 subject engines**. This matches the 58-capability inventory target.

The 58 break down as:
- 31 capabilities registered through cross_discipline_capabilities.py for 11 subjects;
- 27 capabilities declared directly by 14 subject engines;
- every subject engine also inherits two generic capability IDs, domain_query and knowledge_search, which both call the same _search_knowledge handler with the same query input. This creates 50 generic manifest entries but only one shared behavior per engine; treat them as duplicate aliases, not 50 distinct implementations.
- EngineRegistry separately defines three shared cross-subject capabilities: safe_arithmetic, symbolic_math and graph_engine. These are not included in the 58 subject-specific count.

The 58 are bounded tool capabilities, not 58 complete teaching engines, not a curriculum/topic catalogue, and not proof of factual or pedagogical correctness.

**Critical runtime gap:** CapabilitySpec currently stores only capability_id, description, loader, required_fields and version. DemandDrivenSubjectEngine executes the handler synchronously and has no per-capability CPU/RAM/wall-time/concurrency budget, process isolation, cancellation or dependency admission policy. Lazy loading reduces startup cost but does not make a heavy handler safe on a 0.1-CPU/512-MB instance.

## 2. Inventory method and scope

Read-only source audit:
- GlobalCore subject registry confirms 25 dedicated subject engine factories.
- Each of the 25 engine classes inherits SourceGroundedSubjectEngine.
- SourceGroundedSubjectEngine adds domain_query and knowledge_search, both bound to _search_knowledge.
- Eleven engines call register_discipline_capabilities; the registration map contains 31 deterministic input-driven handlers.
- Fourteen engines declare 27 subject-specific capabilities directly.
- DemandDrivenSubjectEngine.capability_manifest exposes state/version/description/required_fields/adapter_binding; it does not expose resource budgets.
- EngineRegistry.build_default_registry registers three additional shared tools.

Counts refer to current source declarations, not a runtime execution or independent correctness test.

## 3. All-25 capability coverage matrix

Tier meanings:
- **B0 — scalar/light:** constant-time or small scalar computation; candidate for synchronous API execution after measurement.
- **B1 — bounded input:** text/list/formula processing with explicit input caps; inline only after measured wall-time/memory and request-concurrency budgets.
- **B2 — dependency/heavy/large input:** native/scientific package, large input, nonlinear/exponential behavior or high memory; defer on Render Free until isolated worker and resource proof exist.

These are static risk classifications, not measured performance results.

| # | Subject engine | Domain-specific capability IDs | Count | Provisional tier |
|---:|---|---|---:|---|
| 1 | Accounting & Finance | financial_ratios; straight_line_depreciation; cash_conversion_cycle | 3 | B0 |
| 2 | Arts & Design | color_contrast; hsl_color_harmony; palette_contrast_audit | 3 | B0/B1 |
| 3 | Astronomy | kepler_orbital_period | 1 | B0 |
| 4 | Bangla | text_profile | 1 | B1 |
| 5 | Biology | dna_sequence_analysis | 1 | B2 for the current 2,000,000-base input ceiling |
| 6 | Business Management | break_even_analysis; unit_economics; discounted_cash_flow; inventory_turnover | 4 | B0/B1 |
| 7 | Chemistry | molecule_analysis; reaction_balance; chemical_equilibrium | 3 | B2 |
| 8 | Computer Science | python_static_analysis | 1 | B1 |
| 9 | Economics | market_equilibrium; price_elasticity | 2 | B0 |
| 10 | Electronics | ohms_law | 1 | B0 |
| 11 | Engineering | axial_member_analysis; simply_supported_beam_center_load; thermal_expansion | 3 | B0 |
| 12 | English | text_profile | 1 | B1 |
| 13 | Geography & Environment | great_circle_distance; spherical_polygon_area | 2 | B0/B1 |
| 14 | Health & Sports Science | session_training_load; weekly_training_load_summary | 2 | B0/B1 |
| 15 | History | chronology_audit; timeline_interval_analysis | 2 | B0/B1 |
| 16 | ICT | base_conversion; truth_table; boolean_expression_truth_table | 3 | B0/B1 |
| 17 | Law | legal_citation_completeness; irac_structure_check | 2 | B1 |
| 18 | Mathematics | linear_equation | 1 | B2 — SymPy dependency/solver bounds |
| 19 | Music | midi_pitch_frequency | 1 | B0 |
| 20 | Philosophy & Ethics | argument_structure; propositional_truth_table; propositional_argument_validity | 3 | B1 |
| 21 | Physics | projectile_motion; linear_kinematics; work_and_energy | 3 | B0 |
| 22 | Political Science | dhondt_seat_allocation; largest_remainder_allocation; voter_turnout | 3 | B0/B1 |
| 23 | Psychology | likert_scale_score; cronbach_alpha; z_score_standardization | 3 | B1/B2 |
| 24 | Sociology & Anthropology | categorical_crosstab; shannon_diversity; gini_coefficient | 3 | B1/B2 |
| 25 | Statistics | descriptive_statistics; frequency_table; pearson_correlation; probability_distribution; hypothesis_test; one_sample_t_test | 6 | B1/B2 |
| | **Total** | **58 subject-specific capabilities** | **58** | **Not runtime-benchmarked** |

### 3.1 Cross-discipline registration breakdown (31)

| Subject | Capability IDs | Count |
|---|---|---:|
| Accounting & Finance | financial_ratios; straight_line_depreciation; cash_conversion_cycle | 3 |
| Arts & Design | color_contrast; hsl_color_harmony; palette_contrast_audit | 3 |
| Business Management | break_even_analysis; unit_economics; discounted_cash_flow; inventory_turnover | 4 |
| Engineering | axial_member_analysis; simply_supported_beam_center_load; thermal_expansion | 3 |
| Health & Sports Science | session_training_load; weekly_training_load_summary | 2 |
| History | chronology_audit; timeline_interval_analysis | 2 |
| Law | legal_citation_completeness; irac_structure_check | 2 |
| Philosophy & Ethics | argument_structure; propositional_truth_table; propositional_argument_validity | 3 |
| Political Science | dhondt_seat_allocation; largest_remainder_allocation; voter_turnout | 3 |
| Psychology | likert_scale_score; cronbach_alpha; z_score_standardization | 3 |
| Sociology & Anthropology | categorical_crosstab; shannon_diversity; gini_coefficient | 3 |
| **Total** | | **31** |

### 3.2 Directly declared capability breakdown (27)

| Subject | Capability IDs | Count |
|---|---|---:|
| Astronomy | kepler_orbital_period | 1 |
| Bangla | text_profile | 1 |
| Biology | dna_sequence_analysis | 1 |
| Chemistry | molecule_analysis; reaction_balance; chemical_equilibrium | 3 |
| Computer Science | python_static_analysis | 1 |
| Economics | market_equilibrium; price_elasticity | 2 |
| Electronics | ohms_law | 1 |
| English | text_profile | 1 |
| Geography & Environment | great_circle_distance; spherical_polygon_area | 2 |
| ICT | base_conversion; truth_table; boolean_expression_truth_table | 3 |
| Mathematics | linear_equation | 1 |
| Music | midi_pitch_frequency | 1 |
| Physics | projectile_motion; linear_kinematics; work_and_energy | 3 |
| Statistics | descriptive_statistics; frequency_table; pearson_correlation; probability_distribution; hypothesis_test; one_sample_t_test | 6 |
| **Total** | | **27** |

## 4. Duplicate generic capability finding

SourceGroundedSubjectEngine declares:
- domain_query → loader self._search_knowledge, required_fields=(query);
- knowledge_search → loader self._search_knowledge, required_fields=(query).

Both use the same handler and input contract. The names and descriptions differ, but the implementation behavior is the same. Across 25 engines this creates 50 manifest rows for 25 subject-local instances of one shared retrieval behavior.

Recommendation:
- keep one canonical generic capability ID for new callers;
- retain the second ID only as a documented compatibility alias if API consumers already depend on it;
- do not count the alias as a second independent implementation;
- do not remove either ID until call sites and compatibility tests prove it is unused.

This is a documentation finding; no alias was removed.

## 5. Optional dependency profile vs current API image

Current requirements.txt installs the lightweight API dependencies plus Piper/Edge TTS/audio packages and Google/Groq clients. The following scientific/worker dependencies are intentionally separated into optional manifests and are not installed by render.yaml:

| Optional manifest | Key packages | Runtime implication |
|---|---|---|
| science-core.txt | SymPy, NumPy, SciPy, Pint, Pymunk, Z3 | Numerical/symbolic/proof tools; do not import all into API |
| chemistry.txt | ChemPy, Cantera, RDKit | Native scientific chemistry stack; worker-only |
| biology.txt | Biopython, scikit-bio, Biotite | Bioinformatics data structures/analysis; worker-only |
| geospatial.txt | GeoPandas, Shapely, Rasterio, Cartopy, xarray | Native GIS/data stack; worker-only |
| astronomy.txt | Astropy, Skyfield | Astronomy data/ephemeris libraries; worker-only |
| engineering.txt | PySpice, pybullet | Native/system library and simulation requirements |
| data-analytics.txt | pandas, statsmodels, scikit-learn, networkx, pingouin | Larger data/statistical workloads |
| language-nlp.txt | spaCy, NLTK, RapidFuzz, language-tool-python | NLP and external/model data requirements |
| music.txt | music21, pretty_midi | Score/MIDI analysis |
| documents-ocr.txt | pypdf, python-docx, python-pptx, openpyxl, Pillow, pytesseract | File parsers/OCR; isolated worker required |
| embedding-worker.txt | sentence-transformers, qdrant-client, rank-bm25 | Embedding/vector retrieval; worker only |
| multimodal-models.txt | transformers, datasets, evaluate, accelerate, timm, safetensors | Large model runtime and weights |
| computer-vision.txt | OpenCV, scikit-image, EasyOCR | Heavy native/ML runtime |
| animation-rendering.txt | Manim, CairoSVG, svgwrite | OS-level rendering/FFmpeg requirements |
| visualization.txt | Matplotlib, Plotly, Altair, Schemdraw | Server-side rendering and memory cost |

Important distinction:
- a dependency manifest existing in the repo does not mean a capability currently imports or uses it;
- a capability's declared loader may lazily import a package only at execution;
- an optional package is not production-ready until its version, wheel, OS dependency, license, memory, startup and execution time are verified in the target runtime;
- the current Chemistry engine explicitly loads RDKit/ChemPy/Cantera through its capabilities; Math loads SymPy in its solver; Statistics uses SciPy for specific tests; other optional packages may support future capabilities but are not automatically active.

## 6. CapabilitySpec and execution-budget gap

Current CapabilitySpec fields:
- capability_id;
- description;
- loader;
- required_fields;
- version.

Missing fields:
- dependency profile and minimum/maximum version;
- max input bytes/characters/rows/columns/items;
- max output bytes/rows;
- estimated and hard wall-clock budget;
- CPU-time budget;
- memory budget;
- concurrency class and per-capability semaphore;
- side-effect class and network permission;
- worker requirement/runtime profile;
- oracle/verification profile and independence class;
- source/rights requirement;
- privacy/data classification;
- allowed deployment profiles (free API, paid worker, offline only);
- graceful fallback and refusal status.

DemandDrivenSubjectEngine.execute:
- validates required fields;
- lazy-loads the handler;
- executes it synchronously in the API process;
- catches exceptions;
- returns a result.

It does not enforce a wall-time limit, memory quota, CPU budget, subprocess boundary, cooperative cancellation, per-capability concurrency or dependency health. A thread timeout would not safely terminate a CPU-bound Python/native handler. Hard isolation requires a process/container/worker boundary, which the current Render Free topology does not provide.

## 7. $0 admission classes

### 7.1 Admission states

- available_inline: capability passed measured input, wall-time, memory and correctness gates for the API process.
- available_worker: capability requires an isolated worker and has a deployed approved worker profile.
- deferred_worker_required: implementation exists but cannot run safely in the current free API topology.
- dependency_missing: required package or native library is not available/validated.
- resource_budget_exceeded: input or runtime budget exceeded.
- source_or_rights_blocked: source operation is not authorized.
- oracle_unverified: no adequate independent verification profile exists for the requested claim.
- human_review_required: high-risk or ambiguous claim needs qualified review.
- disabled: explicit owner/policy disable.

### 7.2 Provisional tier policy

| Tier | Definition | $0 API policy |
|---|---|---|
| B0 | Small scalar, deterministic, low allocation | Candidate inline; still requires measured timing and input validation |
| B1 | Bounded text/list/formula processing, predictable O(n) or O(n log n) | Inline only with strict caps, concurrency limits and load evidence |
| B2 | Native/scientific dependency, large inputs, potentially nonlinear/exponential or memory-heavy | Defer; no Render Free execution until isolated resource proof |
| B3 | OCR, bulk parsing, embeddings, model inference, large simulation or long job | Worker required; disabled until a worker exists |
| B4 | High-impact/regulated/ambiguous result needing independent human/source review | Block release pending qualified review, regardless of compute tier |

### 7.3 Per-request admission

Before handler execution:
1. resolve subject/capability/version;
2. validate schema, input size, cardinality and domain bounds;
3. confirm dependency profile is installed and healthy;
4. determine source/rights/privacy requirements;
5. check request deadline and per-capability concurrency budget;
6. select inline vs worker vs defer;
7. record admission decision and budget;
8. execute only within the assigned runtime;
9. validate output schema, digest and oracle checks;
10. release resource permits and record measured CPU/wall/memory/input/output sizes.

No capability may silently downgrade from worker-required to inline execution.

## 8. Static input-bound and correctness risks

The current code includes useful local bounds, for example:
- Biology DNA sequence analysis caps input at 2,000,000 bases and returns complement, reverse-complement and RNA sequence;
- Bangla text_profile caps text at 20,000 characters;
- Statistics Gini and Sociology Gini/crosstab paths include large-list limits;
- Business DCF caps cash-flow list length at 200;
- Computer Science static analysis parses code without executing it;
- ICT truth-table operations must keep variable counts bounded because output grows exponentially;
- Philosophy propositional truth tables likewise need explicit variable-count caps;
- Chemistry handlers depend on RDKit/ChemPy/Cantera;
- Math solver depends on SymPy;
- selected Statistics tests depend on SciPy.

A static cap does not prove safe execution. Measure peak memory and wall time on worst-case allowed inputs, including concurrent requests. For large outputs such as reverse-complement sequences or truth tables, output bytes can dominate input size.

## 9. Correctness and oracle admission

Execution success is not correctness.

For each of the 58 capabilities, the future coverage matrix must add:
- independent oracle or reference method;
- input-domain and boundary coverage;
- unit/precision/tolerance policy;
- reference dataset/standard version;
- dependency/version fingerprint;
- known correlated-oracle risk;
- property/invariant tests;
- negative/adversarial cases;
- owner and independent reviewer;
- evidence required for high-impact claims.

Examples:
- Physics/Engineering formulas need dimensional/unit checks and independent calculation;
- Chemistry molecule descriptors/reaction balance/equilibrium need reference datasets and independent package/method checks;
- Statistics tests need SciPy or independent formula/reference checks and assumptions;
- Biology sequence analysis needs known reference sequences and independent Biopython checks;
- Mathematics needs SymPy plus substitution/property checks, not only solver success;
- Legal/History/Politics/Philosophy tools that only check structure must not claim legal or historical truth.

## 10. $0 deployment decision

Under the current Render Free + Supabase Free topology:
- B0: candidate synchronous API capability after measurement;
- B1: only small inputs and bounded concurrency; no high-volume bulk arrays;
- B2: deferred from API;
- B3: disabled until a real isolated worker exists;
- B4: human/source review before learner-facing release.

No worker service is present in the accessible Render workspace. Optional worker dependency files are not a worker deployment. Therefore the safe policy is to defer B2/B3 capabilities rather than run them inside the API process.

## 11. Required benchmark plan

For each capability:
- test minimum, maximum, boundary and invalid inputs;
- measure wall time, CPU time, peak RSS, input bytes, output bytes and concurrency;
- test dependency cold import and warm execution separately;
- record Python/package/native library versions and container digest;
- verify independent oracle/reference results;
- test timeouts, cancellation and memory exhaustion in an isolated environment;
- run 1, 2, 5 and 10 concurrent calls per capability as a local pilot before selecting production limits;
- repeat on the exact target runtime; laptop performance does not establish Render performance;
- record unavailable/deferred status rather than claiming success.

No performance figures are invented in this batch. The current repo contains no per-capability runtime/resource manifest.

## 12. Final status

**IN_RESEARCH / DRAFT.** The source audit confirms 58 subject-specific capabilities across all 25 engines. It also identifies 50 generic manifest entries that alias one shared retrieval handler, three separate shared registry tools, and a major missing execution-budget contract. Lazy loading exists, but synchronous execution has no per-capability resource enforcement.

No code, tests, dependencies, capability registrations, migrations, database, account, worker, service, merge or deployment changed.

**Next:** Batch 185 — independent oracle and capability correctness coverage matrix for all 58 subject-specific capabilities, including required input bounds, reference sources, tolerance/units, correlated-oracle risks and what each capability must never claim.
