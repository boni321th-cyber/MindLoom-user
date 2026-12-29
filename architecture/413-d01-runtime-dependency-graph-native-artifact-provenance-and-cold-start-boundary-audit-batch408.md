# D-01 Runtime Dependency Graph Closure, Native/Model Artifact Provenance and Cold-Start Boundary Audit — Batch 408

**Document ID:** MINDLOOM-ARCH-413  
**Research batch:** 408  
**Status:** IN_RESEARCH / DRAFT — source/manifest audit; no dependency or code changes  
**Application source baseline:** main 9fc8cbb210a758fcd88481487e007f64ad81f6ac (source file hashes below; confirm root tree before implementation)  
**Parent:** Documents 385, 390, 396, 398, 405, 407 and 412  
**Decision:** D-01 remains PENDING owner approval

---

## 1. Executive result

The current repository has a deliberately small base `requirements.txt`, multiple optional dependency groups and a runtime package-discoverability inventory. These are not equivalent to a complete, reproducible runtime dependency graph.

The source audit confirms:
- base Render deployment installs only `requirements.txt`;
- scientific/chemistry/NLP and other heavy packages are declared in optional groups;
- optional group files use version ranges, not a fully resolved lock;
- the optional-adapter CI matrix exercises only science-core, chemistry and language-nlp groups;
- biology, astronomy, visualization, data-analytics, geospatial, engineering, document/OCR, audio, embedding, CV, learning-science, multimodal, animation, notebook and accessibility groups are not included in that optional smoke matrix;
- `library_readiness` uses `find_spec` and explicitly returns inventory-only / declared-only status; package discoverability does not prove importability, adapter integration, worker deployment, model availability or licence approval;
- API startup imports AIEngine, which attempts to import graph_spec; graph_spec imports NumPy and SymPy at module import. AIEngine catches failures and disables graph-expression cleaning, so the effect is environment-dependent: it may load those packages during API startup or silently disable that feature if imports fail;
- GlobalCore and EngineRegistry contain additional dynamic/lazy import boundaries; some are genuinely deferred until engine/tool creation or execution, but they must be measured separately.

No package installation, lockfile, dependency graph, code or deployment was changed.

## 2. Source evidence and exact file fingerprints

Inspected on `main`:

| Path | Blob SHA | Evidence |
|---|---|---|
| `requirements.txt` | `90fda6a87ec984f543e9f3d4bb28be4e973110d3` | 10 direct requirement lines; no explicit NumPy/SciPy/SymPy/RDKit/Cantera in this file |
| `render.yaml` | `02f46afd35cf1c6254127a2d6b5ea41846ce4f02` | Python 3.12.0; build installs only `requirements.txt` |
| `.python-version` | `e4fba2183587225f216eeada4c78dfab6b2e65f5` | Python 3.12 |
| `.github/workflows/engine-dependency-audit.yml` | `688c8f23cd1b8a0296d63dfbbb82e0487b03f478` | Python 3.12/3.13; optional smoke matrix has three groups |
| `.github/workflows/mindloom-tests.yml` | `3e0199e343747893346564d20b847d38127bf20b` | core test job installs base + science-core + pypdf/httpx |
| `src/ai_engine.py` | `70a6e7adb727831abadb1bfc74843815a259e15f` | imports graph_spec._clean inside try/except at line 37 |
| `src/engines/graph_spec.py` | `7c322402c12a6594478deed1413ca51a67626f49` | top-level NumPy and SymPy imports |
| `api/index.py` | `418c4da1f63e35c30fdbff17db2b27f409cc2ca1` | imports AIEngine at line 21 |
| `src/engines/global_core.py` | `9837baf2bacd2a62941dbc33e211a4149b9768c4` | dynamic subject module import at engine creation |
| `src/engines/engine_registry.py` | `92ffa773d1ffc447bb87d98f334a791b5337991c` | local imports for safe arithmetic, symbolic math and graph lesson |
| `src/engines/library_readiness.py` | `1195759baa87f83910d0eeabc77ed1c802360573` | find_spec inventory; explicit inventory_only status |
| `src/engines/chemistry_engine.py` | `8afcae3d504298c1fec81ede450db8128a73f0b4` | RDKit, SymPy, ChemPy and Cantera imports inside handler paths |
| `src/engines/statistics_engine.py` | `7525f6e4e1c2d0e57bd9becbf7346369449e2f5e` | SciPy imports inside selected handlers |
| `src/engines/rag_knowledge_base.py` | `744791a46bfcf80e1b333f552cb4c5c62e4240d0` | stdlib SQLite; pypdf/python-docx imported inside document parsing paths |

The blob fingerprints identify the inspected files, not the current branch head. A full Git-tree digest and commit verification remain mandatory before implementation.

## 3. Base runtime and deployment profile

### 3.1 Base requirements

The inspected base file declares:
- FastAPI;
- Pydantic;
- Groq;
- python-dotenv;
- Uvicorn standard extras;
- edge-tts;
- piper-tts with alignment extra;
- lameenc;
- miniaudio;
- Google GenAI.

It uses lower bounds and selected upper bounds, but is not a fully resolved environment lock. Transitive dependencies may change across builds unless a lock/constraints artifact is generated and verified.

### 3.2 Render deployment

`render.yaml` specifies:
- free web service;
- Python runtime;
- build command `pip install -r requirements.txt`;
- start command `uvicorn api.index:app`;
- `PYTHON_VERSION=3.12.0`.

It does not install any `requirements-optional/*.txt` group in the inspected configuration. Thus optional groups are not automatically part of the Render API environment. Whether a transitive base package installs a particular module must be measured from the resolved environment; it must not be assumed.

### 3.3 Reproducibility gap

The following candidate lock/manifest paths were not found in the inspected repository root: `pyproject.toml`, `uv.lock`, `poetry.lock`, `Pipfile`, `requirements-dev.txt`, `requirements-science.txt`, `requirements-render.txt`, `requirements-test.txt`, `runtime.txt`. This is not a claim that no other lock mechanism exists; full tree enumeration is still required.

Release evidence should include:
- resolved package lock with exact versions and hashes;
- Python implementation/version and platform/ABI;
- OS image/base image digest;
- native library/system package inventory;
- model/mechanism/data artifact digests;
- build provenance and artifact digest.

## 4. Cold-start import boundary

Observed path:
1. `api/index.py` imports `AIEngine` from `src.ai_engine` at module level.
2. `src/ai_engine.py` attempts `from src.engines.graph_spec import _clean` during module import.
3. `src/engines/graph_spec.py` imports `numpy` and `sympy` at top level.
4. AIEngine catches any exception and sets `_clean_expr=None`.

Consequences:
- if NumPy and SymPy are available, their import work can occur during API startup even for requests that do not use graph capabilities;
- if either import fails, the API may still start but graph expression cleaning is disabled;
- because the exception is caught, a health check may not reveal that the graph-related path is unavailable;
- import failure can therefore be a silent capability degradation rather than a process-start failure.

This is a confirmed source-level import edge, not a measurement of actual Render cold-start time or package presence. Measure separately in a clean base-only environment and in each optional worker environment.

## 5. Lazy and dynamic import boundaries

| Component | Import behavior | Risk / evidence requirement |
|---|---|---|
| GlobalCore | dynamically imports selected subject module with `__import__` when factory creates engine | measure per-subject first-use latency and module cache; validate module allowlist and failure behavior |
| EngineRegistry | imports SafeMathExecutor, SymbolicMathExecutor and graph lesson inside selected tool loader | confirm only selected tool path loads dependency; graph lesson imports NumPy/SymPy |
| ChemistryEngine | RDKit, SymPy, ChemPy and Cantera imported inside individual handler paths | package-specific import failure, native ABI, solver CPU/memory, model/mechanism availability |
| StatisticsEngine | SciPy imported inside probability/hypothesis/statistical handler paths | pin SciPy; first-use import cost; numerical version behavior |
| SourceGroundedSubjectEngine | imports RAGKnowledgeBase inside knowledge path | retrieval/store initialization, SQLite concurrency and document parser optional dependencies |
| RAGKnowledgeBase | pypdf and python-docx imported inside document parsing paths | upload parser may be unavailable on base Render service; no silent claim that all document formats work |
| AIEngine | graph_spec imported during module import under try/except | cold-start dependency leak and silent graph feature degradation |
| library_readiness | uses `find_spec` only | package discoverability is not actual import/adapter/worker verification |

A lazy import is not sufficient isolation for native or hostile parsers. High-risk packages may require a separate process/container with OS-level resource and permission boundaries.

## 6. Optional dependency group inventory

The following optional files were fetched and inspected:

| Group file | Direct packages | Declared purpose / special dependency |
|---|---|---|
| `science-core.txt` | SymPy, NumPy, SciPy, Pint, Pymunk, z3-solver | optional scientific computation worker |
| `chemistry.txt` | ChemPy, Cantera, RDKit | native chemistry packages and mechanism/licence review |
| `biology.txt` | Biopython, scikit-bio, biotite | bioinformatics worker; not API startup |
| `language-nlp.txt` | spaCy, NLTK, RapidFuzz, language-tool-python | spaCy language models installed separately |
| `data-analytics.txt` | pandas, statsmodels, scikit-learn, networkx, pingouin | data/statistics worker |
| `documents-ocr.txt` | pypdf, python-docx, python-pptx, openpyxl, Pillow, pytesseract | document/OCR worker; Tesseract binary required for OCR |
| `visualization.txt` | Matplotlib, Plotly, Altair, seaborn, Schemdraw | server-side visualization worker |
| `astronomy.txt` | Astropy, Skyfield | astronomy worker; native/data-download validation |
| `audio-worker.txt` | edge-tts, faster-whisper, soundfile, librosa | audio worker; large model/runtime dependencies |
| `embedding-worker.txt` | sentence-transformers, qdrant-client, rank-bm25 | dedicated embedding/retrieval worker |
| `engineering.txt` | PySpice, pybullet | PySpice requires compatible ngspice system library |
| `geospatial.txt` | GeoPandas, Shapely, Rasterio, Cartopy, xarray | native GIS wheels and projection data |
| `computer-vision.txt` | OpenCV headless, scikit-image, EasyOCR | EasyOCR may install large PyTorch runtime |
| `accessible-content.txt` | markdown-it-py, bleach, beautifulsoup4 | safe rendering/content helpers; output sanitization still required |
| `learning-science.txt` | pyBKT, river | consented learner interaction history required; never use fabricated learner records |
| `multimodal-models.txt` | Transformers, datasets, evaluate, accelerate, timm, safetensors, huggingface-hub | isolated model worker; compatible PyTorch installed separately |
| `animation-rendering.txt` | Manim, CairoSVG, svgwrite | Manim needs OS rendering dependencies including FFmpeg |
| `notebook-sandbox.txt` | JupyterLab, ipykernel, nbformat, jupyter-client | isolated ephemeral notebook worker; never execute notebooks in API process |
| `readability-accessibility.txt` | textstat, regex, python-bidi, Unidecode | heuristic readability/multilingual support |
| `music.txt` | music21, pretty_midi | music analysis/MIDI worker |

These files specify candidate packages, not proof that every package is used by a current handler or that the corresponding worker exists.

## 7. Optional CI coverage mismatch

The optional-adapter-smoke matrix in `.github/workflows/engine-dependency-audit.yml` contains only:
- science-core;
- chemistry;
- language-nlp;

for Python 3.12 and 3.13.

The following declared optional groups are not represented in that matrix:
- biology;
- data-analytics;
- documents-ocr;
- visualization;
- astronomy;
- audio-worker;
- embedding-worker;
- engineering;
- geospatial;
- computer-vision;
- accessible-content;
- learning-science;
- multimodal-models;
- animation-rendering;
- notebook-sandbox;
- readability-accessibility;
- music.

This is a CI coverage gap, not evidence that those groups are broken. The groups need one of three explicit statuses: actively used and tested; intentionally catalogue-only/not wired; or deferred with a reason. Do not add broad installation of every group to one CI job: several contain native, large or mutually expensive packages.

The main core test workflow also installs base + science-core + pypdf/httpx. This environment is broader than the Render base deployment. Passing core tests in that CI environment therefore does not prove base-only Render capability availability.

## 8. library_readiness semantic boundary

The source explicitly states:
- it checks package discoverability without importing heavy/native libraries;
- `_available` calls `find_spec`;
- response status is `inventory_only`;
- each group's execution location status is `declared_only_unverified`;
- package availability does not prove adapter integration, runtime compatibility, model/data availability, licence approval or deployed worker service.

Therefore:
- never present package count as usable capability count;
- never present `find_spec=True` as successful native import;
- never present a declared worker location as a deployed worker;
- never mark a subject engine "ready" because a library appears in the inventory;
- distinguish package installed, import succeeds, handler calls it, adapter test passes, resource profile passes and production worker is deployed.

## 9. Native, model and external artifact provenance

For each optional package group, record:
- wheel/package artifact name, version and digest;
- Python ABI/platform tag;
- native shared-library dependencies and versions;
- OS package/system binary versions;
- model weight ID, revision, digest, licence and source;
- tokenizer/config/vocabulary digests;
- mechanism/database/projection/ephemeris data versions;
- download URL/source and retrieval time;
- worker image/build digest;
- resource envelope and security boundary;
- whether data are bundled, downloaded at runtime or user-provided.

Specific requirements:
- RDKit/Cantera: native wheel compatibility, mechanism/data file version and licence;
- PySpice: ngspice library and simulator version;
- Rasterio/Cartopy/GeoPandas: GDAL/PROJ and projection data;
- spaCy: language model package/revision separate from the Python library;
- faster-whisper/EasyOCR/Transformers: model weights, tokenizer, runtime backend, device and licence;
- Manim: FFmpeg/Cairo/system fonts and renderer versions;
- astronomy: ephemeris/time-scale data provenance;
- OCR: Tesseract executable and language data;
- retrieval/embedding: corpus/model/index snapshot, provider/database and access policy.

A Python package version alone is not a sufficient runtime artifact fingerprint.

## 10. Required runtime profiles

Maintain three distinct dependency profiles:

1. **API cold-start profile:** all top-level imports triggered by `uvicorn api.index:app`, including AIEngine → graph_spec attempt.
2. **Per-capability first-use profile:** imports and initialization triggered by the selected engine/handler/loader.
3. **Isolated worker profile:** exact packages, native/system libraries, model/data files and service dependencies for a dedicated worker.

For each profile measure:
- import wall time;
- process RSS before/after import;
- peak memory;
- cold and warm first-call latency;
- package/module import success;
- native-library load errors;
- network/file access;
- CPU/wall timeout;
- cancellation behavior;
- output bytes.

Do not extrapolate handler-only measurements to API cold start or worker behavior.

## 11. Remediation and audit order

1. Enumerate the complete Git tree and every requirements/constraints/lock/build file.
2. Reconcile optional group files with `library_readiness` package maps and actual import sites.
3. Classify each package as current handler dependency, optional adapter, catalogue-only, planned, or unused.
4. Add CI smoke coverage only for groups with real integration and an appropriate runner; do not install every group in base CI.
5. Resolve AIEngine → graph_spec cold-start import attempt and report disabled graph capability explicitly.
6. Capture resolved package lock and build provenance for Render base and each approved worker.
7. Test native libraries and model/data artifacts in their target OS image.
8. Define package/security/resource owners and per-capability dependency references.
9. Update readiness only after successful import, adapter, correctness, resource and worker evidence.
10. Re-audit after each dependency lock or build image change.

## 12. Findings

| ID | Severity | Finding |
|---|---|---|
| RTDEP408-01 | BLOCKER | base Render build installs only requirements.txt; optional package groups are not part of the declared API build |
| RTDEP408-02 | HIGH | AIEngine import path attempts graph_spec and NumPy/SymPy imports during API startup; failure is swallowed and graph cleaning disabled |
| RTDEP408-03 | HIGH | no fully resolved lock/provenance artifact was found in the inspected manifest paths |
| RTDEP408-04 | HIGH | optional CI smoke matrix covers only three of twenty inspected optional groups |
| RTDEP408-05 | HIGH | core CI installs science-core and document packages not declared in Render base build |
| RTDEP408-06 | HIGH | library_readiness is discoverability-only and execution locations are explicitly unverified |
| RTDEP408-07 | HIGH | native/system/model/data dependencies are not represented by Python package version alone |
| RTDEP408-08 | MEDIUM | optional package groups include packages with no proven current handler integration; catalogue and active dependency state need separation |

## 13. Acceptance gates

- [ ] Complete Git tree and manifest/lock/build files are enumerated.
- [ ] All direct/transitive packages and native/system dependencies are pinned and attributable.
- [ ] API cold-start, handler first-use and isolated worker profiles are measured separately.
- [ ] AIEngine graph_spec import behavior is explicit and cannot silently misrepresent capability availability.
- [ ] Optional group files are reconciled with actual import sites and deployed worker topology.
- [ ] CI coverage gaps are classified per optional group.
- [ ] library_readiness remains labelled inventory-only until stronger checks exist.
- [ ] Model/mechanism/ephemeris/projection/OCR assets have provenance and licensing records.
- [ ] Render base and optional worker environments are reproducible.
- [ ] No package, lockfile, code, test, CI or deployment change is made by this batch.

## 14. Status and next batch

D-01 remains PENDING. The source audit establishes the API cold-start import attempt, Render/base-vs-CI environment divergence, optional dependency group inventory and three-group-only CI smoke coverage. The complete transitive dependency graph and runtime measurements remain outstanding; no package readiness is upgraded.

No dependency, lockfile, code, test, CI, API, database, migration, PR, merge, capability activation or deployment changed.

**Next Batch 409 — D-01 Dependency Lock/Constraints Strategy, Reproducible Build Provenance and Worker Environment Separation.**

- Compare lock/constraints approaches compatible with the current Python/Render deployment and optional workers.
- Define exact reproducible dependency artifacts without bloating the base API.
- Specify separate base API and worker lockfiles/constraints, native build image and model artifact manifests.
- Define CI checks for dependency drift, ABI/native compatibility and cold-start regressions.
- Documentation-only; no dependency installation or lockfile creation.
