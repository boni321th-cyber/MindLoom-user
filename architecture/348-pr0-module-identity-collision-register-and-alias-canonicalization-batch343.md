# PR0 Module Identity Collision Register, Alias Canonicalization and Runtime-Load Risk Classification — Batch 343

**Document ID:** MINDLOOM-ARCH-348  
**Research batch:** 343  
**Status:** IN_RESEARCH / DRAFT — known-path alias register; full-tree identity remains partial  
**Pinned main commit:** 58b2f5a1897ab622d8bf21f4c9b89c44b5d8e443  
**Pinned root tree:** 60c7a46e0a10fffacf5b85f347ea25ff51f5c875  
**Parent:** Documents 337–347

---

## 1. Executive result

This batch defines a canonical alias register that keeps source-path identity separate from Python module identity.

Confirmed/likely cases:
- **Confirmed same-path, different-name risk:** tests/subject_topic_benchmark.py is imported as tests.subject_topic_benchmark and as subject_topic_benchmark by different known test modules in the main unittest discovery context.
- **Invocation-context identity differences:** test modules are imported as top-level test_* names by unittest discover -s tests, but selected modules are invoked as tests.test_* in explicit CI commands.
- **Entrypoint identity differences:** scripts/audit_engine_dependencies.py is executed as __main__ by CI and imported as scripts.audit_engine_dependencies by a test; tests/subject_topic_benchmark.py is executed as __main__ by the manual benchmark workflow and imported under package/bare names by tests.
- **Search-root-dependent potential aliases:** src.ai_engine/ai_engine, src.engines.global_core/engines.global_core and src.ai_provider_policy/ai_provider_policy.
- **Package-submodule binding:** from api import index and from api.index import ... refer to the api package/submodule relationship, not automatically to two distinct source files.

The known source closure remains 149 paths / 128 Python / 21 non-Python. No runtime module identities were observed by executing the tests; classifications are source/config-derived.

## 2. Canonical identity model

### 2.1 SourcePathIdentity

Canonical source identity:
(repository, commit SHA, normalized repository-relative path, blob SHA).

It identifies one source path at one immutable snapshot.

### 2.2 ModuleIdentity

A module identity is:
(SourcePathIdentity, import module name, invocation context, search-root assumptions).

Two module identities can point to the same SourcePathIdentity. They must remain separate records because Python caches modules by import name in sys.modules.

### 2.3 InvocationContext

Required fields:
- context_id;
- workflow/job;
- command;
- Python version;
- working directory;
- start_dir;
- top_level_dir;
- sys.path evidence;
- module import name;
- entrypoint mode (IMPORT, DISCOVERY, EXPLICIT_MODULE, SCRIPT_MAIN, MODULE_MAIN).

### 2.4 AliasRelation

A relation links two ModuleIdentity records without merging them:
- SAME_PATH_DIFFERENT_NAME;
- SAME_NAME_DIFFERENT_PATH;
- SAME_PATH_DIFFERENT_INVOCATION;
- PACKAGE_SUBMODULE_BINDING;
- CONDITIONAL_SEARCH_ROOT_ALIAS;
- DYNAMIC_BOUNDED_TARGET_SET;
- ENTRYPOINT_MAIN_ALIAS.

## 3. Canonical alias register

| ID | Source path | Identity A | Identity B | Status | Risk |
|---|---|---|---|---|---|
| AL001 | tests/subject_topic_benchmark.py | tests.subject_topic_benchmark | subject_topic_benchmark | CONFIRMED_PATH_ALIAS_CANDIDATE | likely same-process duplicate load during discovery |
| AL002 | tests/subject_topic_benchmark.py | __main__ (manual script) | tests.subject_topic_benchmark | ENTRYPOINT_MAIN_ALIAS | separate workflow/process |
| AL003 | tests/subject_topic_benchmark.py | __main__ (manual script) | subject_topic_benchmark | ENTRYPOINT_MAIN_ALIAS | separate workflow/process |
| AL004 | tests/benchmark_checkpoint.py | benchmark_checkpoint (script/helper context) | benchmark_checkpoint (unit-test context) | SAME_NAME_DIFFERENT_INVOCATION | separate processes; same name/path |
| AL005 | scripts/audit_engine_dependencies.py | __main__ (workflow script) | scripts.audit_engine_dependencies (test import) | ENTRYPOINT_MAIN_ALIAS | separate workflow/process |
| AL006 | tests/test_engine_dependency_audit.py | test_engine_dependency_audit | tests.test_engine_dependency_audit | SAME_PATH_DIFFERENT_INVOCATION | separate CI jobs/processes |
| AL007 | tests/test_engine_input_contracts.py | test_engine_input_contracts | tests.test_engine_input_contracts | SAME_PATH_DIFFERENT_INVOCATION | separate CI jobs/processes |
| AL008 | tests/test_symbolic_math_executor.py | test_symbolic_math_executor | tests.test_symbolic_math_executor | SAME_PATH_DIFFERENT_INVOCATION | separate CI jobs/processes |
| AL009 | tests/test_statistics_probability.py | test_statistics_probability | tests.test_statistics_probability | SAME_PATH_DIFFERENT_INVOCATION | separate CI jobs/processes |
| AL010 | tests/test_subject_engine_capability_matrix.py | test_subject_engine_capability_matrix | tests.test_subject_engine_capability_matrix | SAME_PATH_DIFFERENT_INVOCATION | separate CI jobs/processes |
| AL011 | tests/test_chemistry_optional_adapters.py | test_chemistry_optional_adapters | tests.test_chemistry_optional_adapters | SAME_PATH_DIFFERENT_INVOCATION | separate CI jobs/processes |
| AL012 | tests/test_engine_edge_cases.py | test_engine_edge_cases | tests.test_engine_edge_cases | SAME_PATH_DIFFERENT_INVOCATION | separate CI jobs/processes |
| AL013 | src/ai_engine.py | src.ai_engine | ai_engine | CONDITIONAL_SEARCH_ROOT_ALIAS | only if src is on sys.path |
| AL014 | src/ai_provider_policy.py | src.ai_provider_policy | ai_provider_policy | CONDITIONAL_SEARCH_ROOT_ALIAS | fallback import depends on src search root |
| AL015 | src/engines/global_core.py | src.engines.global_core | engines.global_core | CONDITIONAL_SEARCH_ROOT_ALIAS | only if src is on sys.path |
| AL016 | src/engines/graph_spec.py | src.engines.graph_spec | graph_spec | POTENTIAL_SEARCH_ROOT_ALIAS | root-level candidate absent at exact path; full tree partial |
| AL017 | src/engines/response_contract.py | src.engines.response_contract | response_contract | POTENTIAL_SEARCH_ROOT_ALIAS | root-level candidate absent at exact path; full tree partial |
| AL018 | api/index.py | api.index | index | CONDITIONAL_SEARCH_ROOT_ALIAS | requires api directory on sys.path; no bare index import observed |

AL001 is the only known likely same-process duplicate source load in the main discovery context. Other rows describe separate workflow invocations or search-root-dependent possibilities.

## 4. Confirmed benchmark alias evidence

Source imports:
- tests/test_learning_benchmark.py → tests.subject_topic_benchmark;
- tests/test_subject_topic_quality.py → tests.subject_topic_benchmark and from tests import subject_topic_benchmark;
- tests/test_subject_topic_benchmark.py → subject_topic_benchmark without the tests package prefix.

Main CI command:
python -m unittest discover -s tests -v

With tests as the top-level discovery directory, the tests directory is an import search root. Therefore both module spellings can resolve to tests/subject_topic_benchmark.py within one process.

The parser must report:
- one SourcePathIdentity;
- at least two ModuleIdentity records;
- one SAME_PATH_DIFFERENT_NAME relation;
- duplicate-load risk = POSSIBLE;
- runtime duplicate-load observed = false (not executed).

No code is changed. The alias register does not recommend or implement a fix.

## 5. Package-submodule binding: api.index

Known source spellings:
- from api.index import app / helper;
- from api import index.

The first explicitly names module api.index. The second imports name index from package api and may cause the import system to load submodule api.index when the package has no preexisting index attribute.

Because api/__init__.py is absent at the pinned path and api/index.py exists, the likely relationship is a package-submodule binding to the same api.index module. Preserve the original ImportFrom syntax and link it to a package/submodule candidate; do not create a fictitious top-level index.py module.

## 6. Runtime-load risk categories

- R0 — same source path, one module identity in all observed contexts.
- R1 — same path, different module names, separate processes only.
- R2 — same path, different module names, likely same-process load.
- R3 — entrypoint as __main__ versus imported module in separate contexts.
- R4 — alias depends on unproven sys.path/search-root condition.
- R5 — package/submodule binding, not a duplicate module identity.
- R6 — dynamic bounded import target set; no ordinary import identity until factory runs.
- R7 — unresolved because full tree/import hooks/search roots are unavailable.

Current classification:
- tests/subject_topic_benchmark.py: R2 likely;
- explicit test module identities: R1;
- benchmark/audit script entrypoints: R3;
- src-root aliases: R4;
- api package/submodule: R5;
- GlobalCore factory imports: R6;
- unresolved namespace portions: R7.

## 7. Canonicalization rules

- Canonicalize source path identity only by repository + pinned commit + normalized path + blob SHA.
- Preserve each module spelling and invocation context as a separate ModuleIdentity.
- Never merge two module names just because they resolve to the same file path.
- Never merge two file paths just because they share a basename or blob SHA.
- Use exact import binding evidence to create alias relations.
- Keep runtime search-path assumptions explicit.
- Treat namespace package portions as unresolved until the full tree and relevant sys.path context are known.
- Keep script execution as __main__ separate from import execution.
- Do not evaluate import hooks or inspect sys.modules by running application code.
- Do not repair import aliases or rewrite source in the documentation phase.

## 8. Production/test/benchmark role graph

Source-path role and module identity are separate:
- production modules: src/engines/*, src/ai_engine.py, src/ai_provider_policy.py, api/index.py;
- unit tests: 63 test_*.py modules;
- benchmark script: tests/subject_topic_benchmark.py;
- benchmark helper: tests/benchmark_checkpoint.py;
- runtime audit tool: scripts/audit_engine_dependencies.py;
- package markers: src/__init__.py and tests/__init__.py;
- namespace-package candidates: api, scripts and src.engines.

A test or benchmark may import production modules. That does not make the production module depend on the test or benchmark.

## 9. Findings

- MOD023 — same source path can be imported under multiple module names in one process.
- MOD024 — invocation-specific module identity must be preserved across unittest commands.
- MOD025 — __main__ and imported-module identity are separate.
- MOD026 — from api import index is a package-submodule binding candidate, not top-level index.
- MOD027 — source-root aliases remain conditional until sys.path evidence is complete.
- MOD028 — alias canonicalization must not merge module identities.
- MOD029 — the full Git tree is required to rule out additional path/module-name collisions.

## 10. Current status and authorization

- Canonical SourcePathIdentity and ModuleIdentity models are defined.
- Eighteen alias/identity relations are catalogued.
- One likely same-process duplicate load for tests/subject_topic_benchmark.py is identified.
- All 63 historical CI-named test modules remain mapped.
- Known closure remains 149 paths / 128 Python / 21 non-Python.
- Full tree and repository-wide module identity remain PARTIAL.
- No parser, tests, fixtures, workflow, dependencies, source, database, migration, merge or deployment changes.
- PR0 implementation remains NOT AUTHORIZED.

## 11. Next batch

**Batch 344 — PR0 Import Graph Node/Edge Canonicalization, SCC Computation Contract and Unresolved-Edge Report Schema.**

- Define canonical graph node/edge schemas for all 149 known paths and module identities.
- Specify SCC computation inputs and distinguish static, conditional, test, dynamic-bounded and search-path-dependent edges.
- Define how alias relations affect graph reporting without collapsing nodes.
- Add unresolved-edge summaries and completeness thresholds.
- Documentation-only; no parser, tests, fixtures, workflow, dependencies, source, database, merge or deployment changes.
