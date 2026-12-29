# D-01 Dependency Lock/Constraints Strategy, Reproducible Build Provenance and Worker Environment Separation — Batch 409

**Document ID:** MINDLOOM-ARCH-414  
**Research batch:** 409  
**Status:** IN_RESEARCH / DRAFT — lock and build strategy; no lockfile or dependency changes  
**Application source baseline:** main 9fc8cbb210a758fcd88481487e007f64ad81f6ac (revalidate before implementation)  
**Parent:** Documents 386, 408, 412 and 413  
**Decision:** D-01 remains PENDING owner approval

---

## 1. Executive result

MindLoom should preserve its current pip/Render deployment model and add reproducibility incrementally rather than introduce a new package manager or install every optional dependency into the API.

**Provisional direction:** use pip-tools as a build-time lock compiler, maintain separate input and hash-pinned resolved files per actually deployed environment, and keep optional worker groups isolated. pip-tools is compatible with the existing pip-based Render build flow and can generate fully pinned/hash-bearing requirements. The tool itself should be pinned in the dependency-maintenance environment.

This is a design recommendation only. No requirements input, lockfile, constraints file, CI workflow or Render configuration was changed.

## 2. Requirements, constraints and lockfiles are different

| Artifact | Role | Does it reproduce a full environment? |
|---|---|---:|
| requirements input (.in) | human-maintained direct dependencies and environment intent | no |
| constraints file | limits versions selected by a resolver; does not install packages by itself | no |
| resolved lock/requirements output | exact direct + transitive package versions, environment markers and hashes | yes, for its declared target environment and index/artifact policy |
| SBOM | inventory of resolved software components | no; useful for audit, not installation |
| build provenance | binds source/build inputs and output artifact | no; proves provenance, not runtime correctness |
| native/model artifact manifest | pins OS libraries, model weights, mechanism data, fonts, projection/ephemeris files | complements Python lock; not replaced by it |

A file with broad specifiers such as `numpy>=2,<3` is not a lock. A constraints file containing `numpy==2.x` is still not a complete environment lock if transitive dependencies remain unresolved.

pip's repeatable-install guidance distinguishes version pinning from hash-checking; pip hash-checking requires every dependency to be pinned and hashed. pip-tools can compile from requirements inputs and generate hashes. [pip repeatable installs](https://pip.pypa.io/en/stable/topics/repeatable-installs/), [pip secure installs](https://pip.pypa.io/en/stable/topics/secure-installs/), [pip-tools documentation](https://pip-tools.pypa.io/en/stable/).

## 3. Why pip-tools is the lowest-friction candidate

Advantages for current MindLoom:
- retains `pip install -r ...` deployment semantics;
- works from requirements.in files without requiring a new application packaging layout;
- can resolve direct and transitive packages;
- can emit hashes for pip's `--require-hashes` mode;
- supports separate outputs for different Python/OS environments;
- is a maintenance/build-time tool, not a runtime dependency;
- does not require a hosted service or paid package platform.

Caveats:
- lock output is environment-specific; compile on the target Python/platform or validate markers for each target;
- multiple wheel hashes may be needed for supported artifacts/platforms;
- source builds and native packages need a controlled build environment;
- a lock does not pin OS libraries, model weights or external data;
- generated locks must be tested in clean environments before deployment.

A move to uv/Poetry/PDM is not justified by the current evidence. It may be reconsidered only if a concrete workflow need outweighs the cost of changing Render, CI, developer setup and worker builds.

## 4. Proposed dependency file layout

The names below are a target layout, not files created by this batch.

### 4.1 API base

- `requirements-api.in`: direct dependencies needed by the FastAPI API process only.
- `requirements-api-py312-linux.lock`: fully resolved, pinned and hashed deployment environment for the Render target.
- optional `constraints-api-py312-linux.txt`: shared compatibility constraints if a group needs aligned package versions.

The current `requirements.txt` remains the deployed source until a separate approved migration updates Render's build command. Do not rename or replace it as part of this research.

### 4.2 Optional worker environments

Create a lock only when a worker is real, deployed and has an owner:
- `requirements-science-core-py312-linux.lock`;
- `requirements-chemistry-py312-linux.lock`;
- `requirements-biology-py312-linux.lock`;
- `requirements-data-analytics-py312-linux.lock`;
- `requirements-language-nlp-py312-linux.lock`;
- `requirements-documents-ocr-py312-linux.lock`;
- `requirements-visualization-py312-linux.lock`;
- `requirements-astronomy-py312-linux.lock`;
- additional audio, embedding, engineering, geospatial, vision, learning-science, multimodal, animation, notebook, accessibility and music groups only when their worker deployment is approved.

Do not create a single "all optional packages" lock and install it into the API. This would undermine the existing light-base/lazy-dependency goal and introduce native/model dependencies unrelated to most requests.

### 4.3 Developer and CI environments

- a dedicated development/test input and lock for tools needed only by CI;
- separate Python 3.12 and 3.13 locks only where both versions remain supported;
- test extras must not leak into Render production lock;
- benchmark and optional-adapter jobs install only the exact group they test.

## 5. Environment matrix and resolution policy

Each lock target must identify:

| Dimension | Required value |
|---|---|
| operating system | exact OS family/version or build image digest |
| architecture | x86_64, aarch64, etc. |
| Python | exact implementation and patch version |
| ABI | CPython ABI/wheel compatibility |
| pip | pinned bootstrap version |
| build backend | pinned build tools and build isolation policy |
| package index | approved index URL/source policy |
| binary policy | wheel-only or explicitly reviewed source-build exceptions |
| environment markers | resolved marker outcomes |
| hashes | SHA-256 for every distribution artifact |
| native libraries | OS package/version manifest |
| model/data assets | independent artifact manifest |

Render is configured for Python 3.12.0, while dependency CI currently tests 3.12 and 3.13. These are separate targets; a 3.13 test pass does not prove the 3.12 Render lock is valid.

## 6. Hash-checking and binary policy

### 6.1 Hashes
- Every direct and transitive package in a production lock should have exact version pins and SHA-256 hashes.
- Deploy with pip hash-checking mode only after the full dependency graph is pinned and all hashes are present.
- Partial hash coverage is invalid.
- A lock update must regenerate and review hashes, not manually copy them.
- Hashes protect artifact integrity; they do not establish package safety or correctness.

### 6.2 Wheels and source distributions
Pip supports a binary-only installation mode, but forcing `--only-binary=:all:` globally may make some native packages unavailable for a target platform.

Policy:
- prefer verified wheels for the API and worker targets;
- where no compatible wheel exists, use a controlled build image and reviewed source-build recipe;
- record compiler, system headers, native libraries and build backend;
- never silently fall back to an unreviewed source build in production;
- keep per-package exceptions explicit.

## 7. Constraints strategy

Use constraints only for genuine cross-group compatibility requirements, for example:
- one Pydantic major/version range across API and workers where model serialization compatibility is required;
- one shared NumPy/SciPy compatibility window for a scientific worker;
- one compatible protobuf/grpc set where transitive packages conflict.

Rules:
- constraints do not install packages;
- every lock remains self-contained and exact;
- a shared constraint must not force a heavy package into the base API;
- do not create a giant global constraints file with unused packages;
- record why each constraint exists and which groups consume it;
- remove stale constraints when the dependency graph no longer requires them.

## 8. Native, model and external artifact separation

Python lockfiles do not pin:
- ngspice for PySpice;
- GDAL/PROJ and projection datasets for geospatial packages;
- FFmpeg/Cairo/fonts for Manim;
- Tesseract executable and OCR language data;
- RDKit/Cantera native ABI and mechanism data;
- PyTorch/CUDA or CPU backend for model workers;
- spaCy language model packages;
- faster-whisper/EasyOCR/Transformers model weights;
- astronomy ephemerides/time-scale data;
- external RAG corpus/index/provider state.

Each worker requires a separate manifest with:
- OS/base-image digest;
- system package list and versions;
- Python lock digest;
- model/data IDs, revisions, hashes and licences;
- environment variables/secrets references (names only, never values);
- CPU/GPU/device requirements;
- startup health and dependency self-test;
- worker build provenance.

A package may be present while its model/data artifact is missing. Readiness must distinguish these states.

## 9. Reproducible build provenance

Each deployable artifact should record:
- source repository and commit;
- source tree digest;
- build workflow identity and workflow revision;
- builder image/toolchain digest;
- lockfile and dependency artifact digests;
- resolved SBOM reference;
- native/model artifact manifest digest;
- build parameters and relevant environment markers;
- output artifact/image digest;
- build timestamp and attestation reference.

SLSA provenance is an appropriate model for describing build inputs, builder and produced artifact; it does not prove capability correctness or runtime safety. The in-toto statement/predicate model can bind a typed evidence claim to immutable artifact digests. [SLSA provenance](https://slsa.dev/spec/v1.0/provenance), [in-toto attestation framework](https://github.com/in-toto/attestation).

## 10. CI dependency drift and integrity checks

Proposed checks after approval:

1. Regenerate lock from input in a pinned toolchain.
2. Fail if the committed lock differs from generated output.
3. Verify all packages are pinned and hash-covered.
4. Install from lock in a clean environment using hash-checking mode.
5. Run `pip check`.
6. Capture `pip inspect` or equivalent resolved environment report.
7. Compare actual package inventory with lock/SBOM.
8. Run import smoke for packages genuinely used by the worker.
9. Run adapter contract tests, not just import tests.
10. Verify native system library and model/data artifact digests.
11. Measure API cold-start and worker first-use profile.
12. Publish build provenance and dependency report as immutable CI artifacts.

A successful import smoke test proves importability in that runner only. It does not prove correct handler integration, production resource safety or worker deployment.

## 11. Migration sequence

### Stage 0 — Inventory only
- enumerate every requirements file, optional group, build file and workflow;
- map actual import sites and deployed services;
- no file changes.

### Stage 1 — Lock pilot in CI
- create an API-base input/lock in a separate reviewed branch after owner approval;
- install in clean Linux/Python 3.12 environment;
- compare behavior with current Render base;
- retain old deployment path.

### Stage 2 — Optional group locks
- lock only groups with a proven adapter and deployment target;
- test native wheels/system dependencies in the target worker image;
- leave unused catalogue groups as PLANNED/NOT_WIRED.

### Stage 3 — Build provenance
- publish lock/SBOM/build artifact digests;
- verify runtime reports the same build identity;
- reject stale registry/worker dependency digests.

### Stage 4 — Controlled deployment
- update Render build command only after base lock passes;
- deploy a single compatible artifact;
- verify health, import profile and capability availability;
- preserve rollback to the previous requirements/build pair.

No stage is authorized by this document.

## 12. Findings

| ID | Severity | Finding / decision |
|---|---|---|
| LOCK409-01 | HIGH | current base and optional requirements are ranges, not resolved reproducible locks |
| LOCK409-02 | HIGH | CI and Render install different dependency sets |
| LOCK409-03 | HIGH | Python lock cannot capture native libraries, models or external data artifacts |
| LOCK409-04 | HIGH | optional groups must remain separate to preserve the light API process |
| LOCK409-05 | MEDIUM | pip-tools is the least disruptive lock compiler candidate for the current pip-based build |
| LOCK409-06 | MEDIUM | lock targets must be environment-specific for Python/OS/ABI differences |

## 13. Acceptance gates

- [ ] Every deployed environment has a distinct source input and resolved lock.
- [ ] API base lock excludes unneeded optional packages.
- [ ] Every lock pins all direct/transitive versions and hashes.
- [ ] Constraints are documented and do not act as hidden dependency installation.
- [ ] Native/system/model/data artifacts have separate provenance manifests.
- [ ] CI verifies generated lock drift and hash-checking installation.
- [ ] Runtime build fingerprint matches lock and artifact digests.
- [ ] Render and CI environments are intentionally aligned or explicitly different.
- [ ] Optional worker lock exists only for a real, owned deployment target.
- [ ] No dependency installation, lockfile creation, workflow or deployment change is made by this batch.

## 14. Status and next batch

D-01 remains PENDING. The low-friction pip-tools lock strategy, separate API/worker environments, constraints boundaries, hash policy and build provenance are specified. No lockfile has been generated and no dependency has been installed or changed.

No dependency, lockfile, code, tests, CI, API, database, migration, PR, merge, activation or deployment changed.

**Next Batch 410 — D-01 Runtime Dependency Readiness States, Worker Deployment Truth and Capability Availability Contract.**

- Define package-present/importable/adapter-integrated/worker-deployed/operational states.
- Reconcile library_readiness inventory with actual worker services and capability handlers.
- Define how API reports unavailable optional capabilities without false readiness.
- Specify health/readiness probes and per-capability degradation behavior.
- Documentation-only; no runtime or deployment changes.
