# Capability Scope Reconciliation & Canonical Inventory Decision Matrix

**Document ID:** MINDLOOM-ARCH-VERIFY-189  
**Research batch:** 186  
**Status:** IN_RESEARCH / DRAFT — scope reconciliation proposal; no capability code restored or removed  
**Current baseline:** main at 56bb17cee4f6416a10aa33e1bd8664a921ac86aa  
**Historical comparison branch:** quality/align-25-engine-assessment-subjects at 266094b  
**Parent documents:** 00-architecture-plan, 184–188  
**Scope:** Reconcile the current 58 subject-specific capabilities with 19 additional capabilities in the historical quality branch, identify user-priority gaps, and define a canonical inventory policy without merging branches or implementing features.

## 1. Executive decision

Do not silently declare the current 58-capability inventory final while 19 capabilities from the prior quality branch remain unreconciled.

Maintain three explicit states:
1. **ACTIVE_MAIN — 58:** capabilities currently declared on main.
2. **HISTORICAL_CANDIDATE — 19:** capabilities present in the quality branch but absent from main.
3. **OWNER_DECISION_REQUIRED:** whether each candidate is required, deferred, replaced by a shared capability or retired.

The 19 historical candidates are not automatically approved for restoration. The prior branch contains meaningful independent-oracle tests for 12, external reference requirements for 2, and 5 that still need independent oracles. It also contains dependency/runtime costs that must be checked against the $0 profile.

**Four candidates are explicit user-priority gaps and should be retained in the target architecture backlog:**
- Mathematics: linear_algebra;
- Mathematics: numerical_ode;
- Mathematics: symbolic_calculus;
- Statistics: ordinary_least_squares.

These four have independent-oracle test sources in the historical branch. They are still not active on current main and must not be advertised as available.

## 2. Reconciliation inventory

### 2.1 P0 — required target-architecture gaps

| Subject | Candidate capability | Historical branch evidence | Current main | Decision proposal |
|---|---|---|---|---|
| Mathematics | linear_algebra | tests/test_math_statistics_independent_oracles.py; exact matrix/vector reference cases | Absent | Retain as required; restore only with bounded matrix sizes, exact rational policy and independent oracle |
| Mathematics | numerical_ode | tests/test_math_statistics_independent_oracles.py; closed-form ODE reference cases | Absent | Retain as required; restore with solver tolerance, stiffness and step-budget contract |
| Mathematics | symbolic_calculus | tests/test_math_statistics_independent_oracles.py; derivative/integral/limit/series known-answer cases | Absent | Retain as required; restore with domain/assumption and exact-vs-numeric result contract |
| Statistics | ordinary_least_squares | tests/test_math_statistics_independent_oracles.py; independent normal-equation/reference cases | Absent | Retain as required; restore with rank deficiency, intercept, missing data, diagnostics and residual checks |

All four are target-backlog requirements, not permission to run them on Render Free. They are B2/deferred until their dependency, input and isolated-runtime budgets are proven.

### 2.2 P1 — scientific and technical completeness candidates

| Subject | Candidate capability | Historical branch evidence | Current main | Decision proposal |
|---|---|---|---|---|
| Astronomy | celestial_coordinate_transform | Astropy published ICRS/Galactic reference example in test_scientific_reference_oracles.py | Absent | Keep candidate; use explicit frame/epoch/coordinate conventions |
| Astronomy | tle_satellite_observation | Skyfield archived ISS TLE and documented topocentric reference | Absent | Keep candidate; require TLE epoch, observer, time scale and source freshness |
| Biology | dna_translation | NCBI genetic-code reference and test_scientific_reference_oracles.py | Absent | Keep candidate; support genetic-code selection and ambiguous codons |
| Electronics | rc_low_pass_response | test_electronics_engine_oracles.py | Absent | Keep candidate; verify cutoff, gain and phase with independent transfer-function formulas |
| Geography | ellipsoidal_geodesic_distance | test_geography_engine.py | Absent | Keep alongside great_circle_distance; explicitly distinguish WGS84 ellipsoid from spherical approximation |
| Geography | ellipsoidal_polygon_area | test_geography_engine.py | Absent | Keep candidate; validate ring closure, winding, antimeridian and ellipsoid model |
| Geography | planar_polygon_topology | Shapely/GEOS reference cases required by historical matrix | Absent | Keep candidate only after topology reference corpus and validity semantics are approved |
| Physics | unit_conversion | SI identity tests in test_scientific_reference_oracles.py | Absent | Prefer a GlobalCore shared utility usable by all engines, not a Physics-only duplicate |

These are valuable but require dependency/runtime and source/units validation before activation.

### 2.3 P2 — language, software and applied-domain candidates

| Subject | Candidate capability | Historical branch evidence | Current main | Decision proposal |
|---|---|---|---|---|
| Bangla | text_normalization_profile | Historical implementation; independent oracle still required | Absent | Retain candidate; define Unicode NFC/NFD policy, ZWJ/ZWNJ and grapheme handling |
| Bangla | word_pronunciation | External Bangladesh Standard Bengali IPA reference required; Epitran alone is not proof | Absent | Retain candidate but block accuracy claims until expert IPA corpus/adjudication exists |
| Business Management | project_critical_path | Historical implementation; independent oracle still required | Absent | Retain candidate; verify CPM forward/backward pass, float and cycle detection |
| Computer Science | sql_static_analysis | Historical implementation; independent oracle still required | Absent | Retain candidate; parser dialects, unsafe statement rules and no database execution |
| English | reading_level_estimate | Historical Flesch heuristic; independent oracle/validated corpus required | Absent | Retain as a transparent heuristic only; do not claim grade-level diagnosis |
| English | word_pronunciation | CMU Pronouncing Dictionary reference test; General American scope | Absent | Retain candidate with dialect/lexicon/version metadata; no universal English pronunciation claim |
| Music | music_chord_analysis | Historical implementation; independent oracle still required | Absent | Retain candidate; verify spelling/inversion/quality with music-theory reference corpus |

## 3. Historical evidence strength

The historical quality branch's 77 subject-specific capabilities were classified as:
- 63 independent-oracle test present;
- 2 external-reference-required;
- 12 needing an independent oracle;
- 50 source-provenance-only entries were the two generic source-search aliases per subject across 25 engines.

For the 19 candidates absent from main, the historical matrix records:
- 12 with independent-oracle test sources;
- 2 with external-reference requirements still open;
- 5 needing an independent oracle.

This classification is historical branch evidence only. It must be revalidated against the exact old-branch implementation, test result, dependency versions and current main integration before reuse.

Historical test sources worth preserving/reviewing:
- tests/test_math_statistics_independent_oracles.py;
- tests/test_scientific_reference_oracles.py;
- tests/test_electronics_engine_oracles.py;
- tests/test_geography_engine.py;
- tests/test_language_pronunciation.py;
- tests/test_physics_input_contracts.py;
- tests/test_biology_engine.py.

Do not copy their PASS labels into current main without rerunning tests on the target commit and independently verifying the oracle setup.

## 4. Current 58 vs historical 77 — canonical inventory policy

### 4.1 Keep both inventories traceable

Canonical inventory fields:
- subject_id;
- capability_id;
- capability_version;
- source_branch/commit;
- status: active_main, historical_candidate, required_backlog, deferred_worker, replaced_shared, retired;
- owner decision and rationale;
- input/output schema version;
- dependency profile;
- resource tier;
- oracle class and verification level;
- test source and last passing commit;
- rights/source/privacy requirements;
- runtime availability profile.

Do not overwrite or delete the historical inventory. The current active manifest remains 58 until code is changed and tested. The target architecture backlog includes the four P0 capabilities and all other candidates with explicit status.

### 4.2 No blind branch merge

The old quality branch must not be merged wholesale:
- it has 5 candidate capabilities with missing independent-oracle evidence;
- Bangla pronunciation and planar polygon topology still require external reference validation;
- optional packages such as Astropy, Skyfield, Biopython, Shapely/GEOS, Pint, music21 and language adapters need wheel/runtime review;
- Render Free cannot safely host the heavy scientific, GIS or language dependencies as synchronous work;
- test pass status on a historical branch is not proof that current main's API, rights, source locator and resource admission contracts are satisfied.

### 4.3 Shared vs subject-specific placement

- unit_conversion is a cross-subject utility candidate; prefer a shared unit service/tool with domain-specific adapters rather than duplicating the same implementation in Physics, Chemistry and Engineering.
- Bangla/English word_pronunciation should share a versioned pronunciation interface with locale/dialect-specific lexicons and phonological rules; keep language-specific evidence and reviewers separate.
- Geography spherical and ellipsoidal calculations must remain separate models with explicit Earth model identifiers; do not silently replace one with the other.
- Python and SQL static analysis can share a static-analysis framework, but retain language-specific parsers/rule packs.
- Math linear_algebra, numerical_ode and symbolic_calculus are distinct capability families; do not collapse them into the current polynomial solver.
- Statistics ordinary_least_squares is distinct from Pearson correlation and one-sample t testing.

## 5. Duplicate and naming decisions

| Current or candidate overlap | Risk | Decision gate |
|---|---|---|
| domain_query vs knowledge_search | Both call the same _search_knowledge handler | One canonical ID plus compatibility alias, pending call-site audit |
| hypothesis_test one_sample_t vs one_sample_t_test | Overlapping one-sample t implementation; second adds CI/effect size | Keep both only if contracts differ and separate tests prove the additional outputs |
| mathematics.linear_equation | Current handler solves polynomials up to degree four | Rename to polynomial_equation_solver or narrow behavior; no silent mismatch |
| Physics unit_conversion vs shared GlobalCore tools | Unit conversion is useful across multiple subjects | Place as shared tool if approved, not a duplicate subject-specific implementation |
| spherical vs ellipsoidal geography | Different mathematical models and accuracy | Keep separate IDs and expose the model in every result |

## 6. Recommended freeze decision

**Do not freeze 58 as the final target architecture yet.**

Proposed scope freeze:
- 58 active-main capability records retained unchanged;
- 4 P0 capabilities added to the required target backlog;
- 15 remaining historical candidates retained as candidate/deferred/review records;
- 3 generic shared registry tools remain separately catalogued;
- 2 generic source-query aliases per engine are recorded as compatibility aliases, not independent domain capability counts.

This preserves current reality, the user's priority requirements and the historical work without falsely claiming that all 77 are active or verified.

## 7. Implementation gate

No capability restoration begins until:
1. the owner accepts the 4 P0 target requirements and decides the other 15;
2. each restored capability has a stable schema and version;
3. an independent oracle/reference and test vectors are defined;
4. resource tier and dependency profile are approved;
5. the runtime is available (worker for B2/B3);
6. API/GlobalCore routing and rights/provenance contracts are mapped;
7. test suite passes on the intended commit;
8. no topic or chapter catalogue is hardcoded inside the engine.

No branch merge, code restoration or deployment is authorized by this document.

## 8. Final status

**IN_RESEARCH / DRAFT.** The current 58 remain the active-main inventory. The 19 historical candidates remain visible, with four explicit P0 user-priority gaps. The old branch provides useful test/oracle work for many candidates, but it must be revalidated and must not be merged blindly. The canonical target inventory is not frozen until the owner decisions are explicit.

No code, tests, dependencies, capability registrations, branch merge, SQL, database, account, worker, service or deployment changed.

**Next:** Batch 187 — canonical capability schema/version and evidence contract for the approved inventory, including aliases, shared tools, resource profiles, oracle metadata and deprecation policy.
