# D-01 API Base-Only Runtime Verification and CI/Render Environment Parity — Batch 430

**Document ID:** MINDLOOM-ARCH-435  
**Research batch:** 430  
**Status:** IN_RESEARCH / DRAFT — source audit and verification design; no tests or CI changes  
**Application source baseline:** main `9fc8cbb210a758fcd88481487e007f64ad81f6ac`  
**Documentation branch:** `docs/mindloom-architecture-plan`  
**Parent:** Documents 427–434  
**Decision:** D-01 remains PENDING owner approval

---

## 1. Executive result

The production build contract and CI currently do not prove the same thing.

The Render Blueprint installs only `requirements.txt`, starts `uvicorn api.index:app`, and declares Python `3.12.0`. The main API unit-test job installs `requirements.txt` plus `requirements-optional/science-core.txt`, `pypdf` and `httpx` before importing `api.index` and checking routes. That import check therefore runs in a broader environment than the deployed API.

A separate engine dependency-contract workflow does install only `requirements.txt` and audits all 25 subject manifests on Python 3.12 and 3.13. This is useful base-dependency evidence, but it does not import the FastAPI entrypoint or call the HTTP health route.

The audit identifies a material conditional-dependency failure mode: `src.ai_engine` tries to import `src.engines.graph_spec`, which imports NumPy and SymPy, then catches any exception and sets `_clean_expr = None`. Lesson validation subsequently accepts graph steps when `_clean_expr` is None. The graph executor itself imports NumPy/SymPy and therefore cannot run if those dependencies are absent. A base-only deployment can consequently be API-live while graph execution is unavailable and the graph-expression validation guard is bypassed. This is not proof of arbitrary code execution; it is a fail-open validation/degradation defect that must be explicitly resolved before graph capability is advertised as ready.

**Recommended next evidence step:** add a dedicated Render-parity smoke lane using only the exact Render base requirements and the same exact Python patch version. Keep science-core, optional adapters, live providers and voice-model execution in separate evidence tiers.

No implementation or deployment change is authorized by this document.

## 2. Source snapshot and inspected evidence

All repository findings below are tied to the application source baseline in the header. Relevant source blob identities:

| Path | Blob SHA | Evidence inspected |
|---|---|---|
| `render.yaml` | `02f46afd35cf1c6254127a2d6b5ea41846ce4f02` | Python runtime, build/start commands, health path |
| `.python-version` | `e4fba2183587225f216eeada4c78dfab6b2e65f5` | Minor-only version value |
| `requirements.txt` | `90fda6a87ec984f543e9f3d4bb28be4e973110d3` | Render base distribution requirements |
| `requirements-optional/science-core.txt` | `eb9af00b4464e7396b50a297c024a1ab163f02bc` | Optional scientific stack |
| `.github/workflows/mindloom-tests.yml` | `3e0199e343747893346564d20b847d38127bf20b` | API route smoke and core unit environment |
| `.github/workflows/engine-dependency-audit.yml` | `688c8f23cd1b8a0296d63dfbbb82e0487b03f478` | Base-only manifest audit and optional-adapter matrix |
| `api/index.py` | `418c4da1f63e35c30fdbff17db2b27f409cc2ca1` | API imports, health routes and route registration |
| `src/ai_engine.py` | `70a6e7adb727831abadb1bfc74843815a259e15f` | Optional graph validator import and fallback |
| `src/engines/graph_spec.py` | `7c322402c12a6594478deed1413ca51a67626f49` | NumPy/SymPy graph validation |
| `src/engines/graph_lesson.py` | `0c1d71ee0215b7ec10c6439358c74de4de6a14a8` | NumPy/SymPy graph lesson execution |
| `src/engines/voice_engine.py` | `ada0c44d7062641706e5cf52d28359a551a91105` | Lazy voice provider imports and first-use model download |
| `src/engines/library_readiness.py` | `1195759baa87f83910d0eeabc77ed1c802360573` | Package discoverability inventory |
| `scripts/audit_engine_dependencies.py` | `fa2576f3b801b96ca4852fd3dfc4eb55410f5ade` | 25-subject capability/package/test inventory |

Latest main commit was independently rechecked through the connected GitHub repository history; it is `9fc8cbb210a758fcd88481487e007f64ad81f6ac` (2026-12-28). The source audit does not assume the documentation branch is the deployment branch.

## 3. Exact deployment/CI dependency comparison

### 3.1 Render production build contract

Current `render.yaml` declares:
- `runtime: python`;
- `plan: free`;
- `buildCommand: pip install -r requirements.txt`;
- `startCommand: uvicorn api.index:app --host 0.0.0.0 --port $PORT`;
- `healthCheckPath: /api/health`;
- `PYTHON_VERSION=3.12.0`.

The root `.python-version` contains only `3.12`. Render's documented precedence gives the fully qualified `PYTHON_VERSION` environment variable precedence over the version file. Therefore the currently declared production interpreter is 3.12.0, not an unspecified latest 3.12 patch.

### 3.2 Main API unit-test job

The `unit-tests` job in `.github/workflows/mindloom-tests.yml` currently:
1. selects Python `3.12`;
2. installs `requirements.txt`;
3. additionally installs `requirements-optional/science-core.txt`, `pypdf` and `httpx`;
4. imports `api.index` and checks required route strings;
5. runs all unittest discovery.

Consequences:
- the route import check does not run in the same dependency set as Render;
- it does not prove that the base-only install is sufficient;
- a passing route-set assertion does not prove the health endpoint responds;
- the full suite may legitimately need optional test packages, but that is not a reason to contaminate the production-parity smoke environment.

The job uses Python `3.12`, which is not an exact interpreter pin matching the Blueprint's `3.12.0`.

### 3.3 Engine dependency-contract workflow

The `contract-audit` job in `.github/workflows/engine-dependency-audit.yml` installs only `requirements.txt` on Python 3.12 and 3.13, then runs:
- `scripts/audit_engine_dependencies.py`;
- `tests.test_engine_dependency_audit`.

The audit constructs the GlobalCore inventory and calls the capability catalogue for all 25 subjects. This is meaningful evidence that the 25 declarations can be inventoried in the base requirements environment. It is not evidence that every optional capability executes, that every engine's heavy dependency is present, or that the FastAPI entrypoint and health route run.

The separate optional-adapter matrix installs a selected group after base requirements:
- science-core: SymPy, NumPy, SciPy, Pint, Pymunk, Z3;
- chemistry: ChemPy, Cantera, RDKit;
- language-NLP: spaCy, NLTK, RapidFuzz, LanguageTool.

The matrix appropriately keeps optional adapters separate from the base contract audit. It currently does not constitute a complete worker deployment or native-runtime verification.

### 3.4 Requirement file semantics

The current `requirements.txt` is not a minimal framework-only file. It directly declares FastAPI, Pydantic, Groq, python-dotenv, Uvicorn, Edge TTS, Piper TTS with alignment, lameenc, miniaudio and Google GenAI. These support current API/provider/voice paths and are part of the Render build as written.

Scientific libraries are separated into optional requirement groups. The optional groups use version ranges, not an exact fully resolved lock. No root `pyproject.toml`, `uv.lock` or `constraints.txt` was found in this source snapshot.

Do not silently remove voice or provider dependencies from the base file during a parity fix. A dependency may be lazily imported and still be required by a production feature. Any future split must first identify the feature's service boundary, fallback contract and deployment owner.

## 4. Python version parity gap

| Surface | Current value | Exactness |
|---|---|---|
| Render Blueprint | `PYTHON_VERSION=3.12.0` | exact patch |
| Repository `.python-version` | `3.12` | minor only |
| Main API unit job | `3.12` | minor selector |
| Dependency audit matrix | `3.12`, `3.13` | minor selectors |

Render documentation requires a fully qualified version when `PYTHON_VERSION` is used; the repository version file may omit the patch, in which case the latest patch for that minor is selected. The main API CI job's `3.12` selection is therefore not guaranteed to match Render's explicit 3.12.0.

**Design decision:** choose one reviewed exact patch version as the repository source of truth. Prefer an exact `.python-version` value and configure GitHub Actions to read that file. Ensure the Render environment does not override it with a different value; if an explicit Blueprint variable remains, add a drift check that proves equality. Do not choose a newer patch by assumption: select and verify a supported patch against all native wheels and Render's runtime first.

A Python 3.13 optional-adapter job remains a compatibility lane, not production parity evidence.

## 5. API import and health behavior in base-only conditions

### 5.1 Top-level API import chain

`api/index.py` imports FastAPI/Pydantic/Starlette and local API, orchestration, routing, GlobalCore, readiness, AI and voice modules. The inspected local import chain does not eagerly import the optional scientific package set through GlobalCore:
- GlobalCore holds subject module names and factories as lazy imports.
- EngineRegistry's shared handlers import SafeMathExecutor, SymbolicMathExecutor and graph lesson modules inside handler functions.
- VoiceEngine imports Edge TTS, Piper, lameenc, miniaudio and Google GenAI inside execution methods, not at module top-level.
- AIEngine conditionally attempts to import graph_spec at module import, and catches any exception.

This supports a base-only API startup design, but it does not establish that every capability can execute in that environment.

### 5.2 Health endpoint semantics

The current `/api/health` handler:
- obtains the cached GlobalCore object;
- returns `status: ok` and API version;
- reports whether AI/Supabase/admin environment variables are configured;
- includes `core.health()`, which lists registered subjects without instantiating all 25 engines;
- includes `library_readiness()`, which runs package discoverability checks.

The current health route does not call Groq, Google, Supabase or a worker. It does not execute a subject capability, download a voice model, or prove that a native extension can be imported. Therefore `status: ok` means the API health handler completed; it must not be interpreted as "all optional capabilities are production-ready."

### 5.3 Package discoverability is not runtime readiness

`library_readiness.py` uses `importlib.util.find_spec` and explicitly labels the result `inventory_only` and `current_process_only`. It also labels execution locations `declared_only_unverified`.

A discoverable module does not prove:
- its import succeeds with all native dependencies;
- the installed distribution version matches a tested version;
- a model, dataset or external mechanism exists;
- the adapter is connected to a capability;
- the capability is correct or bounded;
- a worker process exists at the declared location.

The health response must preserve this distinction. Do not rename package discoverability to adapter readiness or worker readiness.

## 6. Confirmed conditional graph degradation and fail-open validation

This is the highest-priority source finding in this batch.

1. `requirements-optional/science-core.txt` declares NumPy and SymPy; neither is a direct requirement in the Render base `requirements.txt`.
2. `src/engines/graph_spec.py` imports both NumPy and SymPy at module top-level.
3. `src/ai_engine.py` imports `_clean` from graph_spec inside a broad `try/except Exception`. On any failure it assigns `_clean_expr = None`.
4. In lesson response validation, a graph draw is accepted when `_clean_expr is None OR _clean_expr(expr) is not None`.
5. The actual `src/engines/graph_lesson.py` imports NumPy and SymPy at module top-level.
6. EngineRegistry's graph handler imports graph_lesson lazily when graph execution is requested.

Thus, in a clean base environment where SymPy is unavailable:
- API import may still succeed because the failed graph_spec import is swallowed;
- graph draw validation accepts an expression without applying the graph_spec cleaner;
- graph_lesson execution cannot import successfully;
- API liveness can remain green while the graph capability is unavailable.

The source does not prove that the expression is executed unsafely by the frontend, so this document does not label it arbitrary-code execution. It is nevertheless a fail-open validator and a mismatch between declared capability and actual runtime readiness.

**Required design correction before graph capability is advertised as ready:**
- validator unavailable must not mean expression valid;
- return an explicit `graph_validation_unavailable` / degraded status or disable graph draw output;
- ensure the same dependency contract governs both validation and execution;
- add base-only and science-core-enabled tests for both branches;
- expose graph capability readiness separately from general API liveness.

Do not solve this by adding all science-core packages to Render without resource, wheel, and cost review. The target may be a dedicated worker, but worker deployment is not yet verified.

## 7. Voice and AI provider boundary

VoiceEngine's module import is light, but execution paths import optional runtime packages:
- Edge TTS for remote speech generation;
- Piper TTS for local Bengali synthesis;
- lameenc and miniaudio for audio processing;
- Google GenAI for the explicitly selected Gemini TTS path.

The Piper path downloads the Bengali ONNX model and JSON configuration on first use if they are not already present in the cache. A successful API import or `/api/health` response does not verify those model assets, external network access, model integrity, native runtime compatibility, or actual word alignment.

Similarly, AIEngine constructs the Groq client only when the AI engine is instantiated with a configured key. API import and health checks only report whether a key is configured; they do not make a provider request or prove quota/model availability.

Keep these evidence classes separate:
- base API startup/health;
- local optional dependency import;
- model asset availability and checksum;
- provider connectivity and quota;
- voice timing/alignment correctness;
- actual lesson/learner quality.

Live provider calls remain in the approved staging/manual lane, not ordinary pull-request CI.

## 8. Proposed verification lanes

| Lane | Environment | Exact scope | Pass means | Does not prove |
|---|---|---|---|---|
| P0 config parity | source checkout | compare Render command, `.python-version`, workflow Python and requirements path | configuration is internally consistent | packages install |
| P1 Render-base install | clean Python env | exact production Python + `pip install -r requirements.txt` + `pip check` | base dependency resolution succeeds | API starts |
| P2 API import/routes | same P1 environment | import `api.index`, assert FastAPI object and required route set | entrypoint import and route registration work | HTTP health or optional feature works |
| P3 HTTP liveness | same P1 environment, no secrets | start exact Uvicorn entrypoint and GET `/api/health` | process starts and health handler responds | provider, DB, worker or all capabilities ready |
| P4 readiness inventory | same P1 environment | GET `/api/health/libraries` and compare reported values with local discoverability | inventory endpoint contract works | native import/adapter correctness |
| P5 base capability safety | base env | graph validation unavailable path, core arithmetic and base-safe capabilities | no false-positive graph acceptance; safe base capabilities remain usable | optional science capabilities work |
| P6 optional adapter | separate selected-group env | install one approved optional group and run mapped import/adapter tests | that adapter's tested contract works on that Python/OS | worker deployment or production scale |
| P7 voice integration | isolated staging-like runtime | voice provider, model assets, alignment, timeout and resource checks | voice runtime evidence for the exact build | all other subject capabilities |
| P8 production readiness | production release process | exact source/build/lock identity plus provider/DB/worker evidence | approved release gates satisfied | learner outcomes unless separately evaluated |

P1–P5 should be deterministic and use no production secrets. P6–P7 must not be folded into the API base smoke. P8 requires explicit owner approval.

## 9. Base-only API smoke implementation specification

The future CI job should:
1. check out the exact commit under test;
2. set the exact Python patch version selected by the source-of-truth policy;
3. install only the Render build command's dependency file;
4. run `python -m pip check`;
5. import `api.index` and verify the required route set;
6. launch `uvicorn api.index:app` on loopback using a test port;
7. call `/api/health` with the standard-library HTTP client and no API keys;
8. assert the response schema, `status=ok`, expected service identity and 25 registered subject IDs;
9. call `/api/health/libraries` and assert `inventory_only`, `current_process_only` and `declared_only_unverified` semantics;
10. terminate the server in a `finally` block and fail if it exits unexpectedly;
11. capture sanitized Python version, pip version and installed distribution inventory as a small artifact.

Do not:
- install science-core, pypdf, httpx or test-only packages in the Render-parity environment;
- set production secrets;
- make external provider/database requests;
- download Piper models;
- execute every subject capability;
- treat missing optional packages as a base API failure unless the base API contract explicitly requires them;
- allow the graph validator's missing-dependency branch to pass as valid graph input.

Use a bounded startup deadline and process cleanup. Do not use arbitrary long sleeps. The job timeout should be selected from measured clean-run duration and include installation/startup overhead; do not copy an invented target.

The existing full unit job may continue to install science-core and test-only packages for tests that genuinely need them. Label that environment accurately as extended/core-test, not production parity.

## 10. Configuration and dependency reproducibility gates

### 10.1 Version source of truth
- select one exact Python patch;
- use the same value for Render and CI;
- make the workflow read the repository version file where supported;
- fail CI on conflicting Blueprint and version-file values;
- keep Python 3.13 as a separate compatibility matrix, not as evidence for Render's Python 3.12 runtime.

### 10.2 Dependency source of truth
Current requirements contain version ranges, and no fully resolved lock/constraints file was found. Two installs of the same requirements file at different times can resolve different transitive versions.

Future options:
- retain requirements files as human-maintained dependency groups and generate a reviewed, hash-locked production requirements file;
- or adopt a single lock-capable package manager supported by Render and CI.

Do not migrate package managers solely for fashion. Compare native wheel support, Python version, OS compatibility, build time, artifact size, update workflow and free-tier resource cost first.

### 10.3 Installed package provenance
A package visible through `find_spec` may be present as a transitive dependency of another base package. Do not assume it is a stable direct dependency merely because the health inventory says available.

Evidence should distinguish:
- direct base requirement;
- transitive base dependency;
- optional-group dependency;
- absent;
- unresolved distribution-to-import mapping.

A transitive dependency must not silently become a contract for a subject engine. The optional group remains the explicit dependency owner unless the project deliberately promotes it to base.

## 11. Findings and priority

| ID | Severity | Finding |
|---|---|---|
| PAR430-01 | HIGH | API import/route smoke in the main unit job installs science-core and test-only packages beyond Render's base requirements. |
| PAR430-02 | HIGH | Render pins Python 3.12.0 while CI and `.python-version` specify only 3.12; exact patch parity is not established. |
| PAR430-03 | HIGH | Missing graph_spec dependency sets `_clean_expr=None`, and lesson validation treats that as permission to accept graph expressions; graph executor still requires NumPy/SymPy. |
| PAR430-04 | MEDIUM | Existing base-only dependency audit covers 25 subject manifests but does not import the FastAPI entrypoint or exercise HTTP health. |
| PAR430-05 | MEDIUM | `/api/health` reports process status and package discoverability, not actual provider, model, native adapter or worker readiness. |
| PAR430-06 | MEDIUM | VoiceEngine imports provider/native packages lazily and may download Piper model assets at first use; API health cannot prove voice availability. |
| PAR430-07 | MEDIUM | Requirements use ranges without a fully resolved lock, so CI and Render can resolve different transitive versions over time. |
| PAR430-08 | LOW | Existing dependency-audit workflow correctly separates base inventory from selected optional adapter smoke groups; preserve this separation. |

## 12. Acceptance gates

- [ ] Exact production Python patch is one source-controlled value and CI/Render agree.
- [ ] A clean environment installs only the Render base requirements successfully.
- [ ] API import and route registration pass in that base-only environment.
- [ ] A real local Uvicorn process serves `/api/health` without secrets or external calls.
- [ ] Health inventory is described as discoverability, not runtime/worker readiness.
- [ ] Base API liveness and optional capability readiness are separate claims.
- [ ] Missing graph validation dependency fails closed; it cannot make graph input valid.
- [ ] Graph execution readiness is tested in both base and approved science-core environments.
- [ ] Voice provider/model/alignment evidence is separate from API import and health.
- [ ] Base and optional dependency provenance is explicit; transitive presence is not a contract.
- [ ] A reproducible dependency-lock decision is made before claiming long-term CI/Render package parity.
- [ ] No production credentials, provider requests, model downloads or deployment actions are used in P0–P5.
- [ ] No application code, tests, workflows, dependencies, database, PR, merge or deployment changed by this batch.

## 13. Status and next batch

D-01 remains PENDING. This batch establishes the exact difference between the Render base environment and the current CI API import environment, identifies the Python patch mismatch, confirms the base-only 25-manifest audit's limits, and surfaces the graph-validation fail-open condition.

**Next Batch 431 — D-01 Graph Capability Dependency Contract, Fail-Closed Validation and Worker Readiness Evidence.**

- Trace graph generation from lesson schema through AI validation, API response, browser renderer and shared graph tool.
- Define one dependency/readiness contract for validation and execution.
- Specify fail-closed behavior when SymPy/NumPy or the graph worker is unavailable.
- Separate text-only lesson degradation from graph capability success.
- Define source-level and runtime tests for base-only and science-core-enabled environments.
- Documentation-only; no parser, tests, source, CI, worker or deployment changes.
